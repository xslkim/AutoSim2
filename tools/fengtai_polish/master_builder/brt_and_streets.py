"""Layers 3 & 4 of South & West Beijing (`BeijingFengtai`) 5-Layer Reconstruction:
Continuous GIS Road Networks, Surveyed Arterial Corridors, BRT1 White Arch Guardrails,
Fengke Black Wrought-Iron Median Fences, Red-Knot Double-Arm Streetlights, Traffic Signal
& Directional Blue Gantries, Whitewashed Winter & Sophora Street Trees, and 100% Fenestrated
Tier-2 / Tier-3 Urban Fabric Buildings (`brt_and_streets.py`).

Supports both unified packages:
  - `fengtai-abp-master` (`ABP_BOUNDS = [-16100.0, -10350.0, -13750.0, -8850.0]`)
  - `nanyuan-xingong-master` (`NY_XG_BOUNDS = [-8900.0, -11600.0, -4700.0, -9100.0]`)
"""

from __future__ import annotations

import math
from math import hypot, pi, radians
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, summer_sophora, winter_street_tree
from beijing_assets.storefront import display as storefront_display
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette

from .bev_plan import ABP_BOUNDS, NY_XG_BOUNDS
from .landmarks_fengtai import _NY_EM, _NY_ES, _NY_WM, _NY_WS, ny_interp


def make_street_and_fabric_palette(ir: Any) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.72, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.8) -> int:
        return ir.mat(name, color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        "asphalt_main": m("市政·主干路沥青_asphalt_road", "#484b52", "asphalt", rough=0.80, tile_m=4.5),
        "asphalt_service": m("市政·辅路沥青_asphalt_road", "#51555c", "asphalt", rough=0.82, tile_m=4.0),
        "brt_lane_red": m("市政·BRT专用道赭红铺装", "#6d3a34", "asphalt", rough=0.78, tile_m=3.6),
        "bikelane_red": m("市政·非机动车道暗红彩铺", "#863f37", "paint", rough=0.76, tile_m=3.2),
        "sidewalk_paver": m("市政·步道花岗岩方砖_sidewalk_paver", "#a4a098", "square_pavers", rough=0.76, tile_m=1.8),
        "curb_granite": m("市政·花岗岩路缘石_curb", "#908d86", "cast", rough=0.70, tile_m=1.6),
        "curb_orange": m("市政·南苑橙黄警示路缘_concrete", "#d68438", "concrete", rough=0.64, tile_m=2.0),
        "subgrade": m("市政·全域基底封底_concrete", "#413f3b", "concrete", rough=0.90, tile_m=8.0),
        "park_grass": m("景观·公园草坪绿地", "#546e3f", "grass", rough=0.86, tile_m=4.5),
        "winter_turf": m("景观·早春暖黄植栽土带", "#8c7b5c", "grass", rough=0.88, tile_m=3.2),
        "hedge_dark": m("景观·修剪黄杨绿篱_hedge0", "#2f4b26", "leaf", rough=0.78),
        "hedge_purple": m("景观·丰科紫叶小檗灌木_leaf", "#54323c", "leaf", rough=0.80),
        # Markings, Guardrails, Streetlights & Gantries
        "paint_white": m("市政·热熔白标线_paint_white", "#eae7de", "paint", rough=0.42),
        "paint_yellow": m("市政·热熔黄标线_paint_yellow", "#e4aa2e", "paint", rough=0.44),
        "paint_bike_orange": m("市政·机非橙黄边线", "#da9b2c", "paint", rough=0.46),
        "haz_yellow": m("市政·防撞桶警示黄_haz", "#eab422", "paint", rough=0.38),
        "knot_red": m("市政·灯杆中国结喜庆红_sign", "#cc2226", "paint", rough=0.30, emit=0.35),
        "guard_white": m("市政·京式圆拱白护栏", "#eeede6", "paint", rough=0.30, metal=0.16),
        "fence_black": m("市政·丰科中央黑铁艺栏_alu", "#202429", "metal", rough=0.42, metal=0.58),
        "fence_green": m("市政·槐房西路绿铁网栏_alu", "#2b5b3a", "metal", rough=0.46, metal=0.40),
        "bollard_dark": m("市政·深灰反光方阻车桩_alu", "#30343a", "metal", rough=0.44, metal=0.48),
        "pole_galv": m("市政·热镀锌灯杆龙门杆_alu", "#a9afb6", "metal", rough=0.34, metal=0.72),
        "shelter_dark": m("市政·信号灯黑灰壳_alu", "#2e333a", "metal", rough=0.38, metal=0.60),
        "sign_blue": m("市政·交通指路蓝牌_sign", "#154e98", "paint", rough=0.32),
        "sign_cyan": m("市政·辅路天青蓝牌_sign", "#2a84ca", "paint", rough=0.34),
        "sign_green": m("市政·街名绿牌_sign", "#186b45", "paint", rough=0.34),
        "sign_white": m("市政·反光白字_sign", "#faf9f4", "paint", rough=0.26, emit=0.22),
        "lamp_emit": m("照明·路灯暖白LED", "#fff2d8", "plain", rough=0.20, emit=2.4),
        # Foliage (`summer_sophora`, `winter_street_tree`, `evergreen_cypress`)
        "bark": m("树木·国槐深褐树皮_bark", "#574d42", "plain", rough=0.88),
        "bark_white": m("树木·冬季涂白树干_bark", "#e7e5dd", "paint", rough=0.76),
        "twig": m("树木·国槐枝条_twig", "#726557", "plain", rough=0.84),
        "sophora_l0": m("树木·国槐夏叶深翠_leaf", "#2f5227", "leaf", rough=0.74),
        "sophora_l1": m("树木·国槐夏叶中绿_leaf", "#3f6a32", "leaf", rough=0.72),
        "sophora_l2": m("树木·国槐夏叶嫩绿_leaf", "#55823f", "leaf", rough=0.70),
        "sophora_l3": m("树木·国槐夏叶亮绿_leaf", "#6b984c", "leaf", rough=0.68),
        "pine0": m("树木·常绿桧柏深绿_pine0", "#223924", "leaf", rough=0.78),
        "pine1": m("树木·常绿桧柏青绿_pine1", "#314f30", "leaf", rough=0.75),
        # 100% Fenestrated Tier-2 & Tier-3 Architectural Fabric Materials
        "plinth_stone": m("街坊·首层花岗岩基座_stone", "#52555b", "stone", rough=0.64, tile_m=2.2),
        "roof_dark": m("街坊·平屋面防水卷材_roof", "#484c52", "roof", rough=0.84, tile_m=4.0),
        "floor_slab": m("街坊·混凝土层间楼板_concrete", "#747c84", "concrete", rough=0.74, tile_m=2.8),
        "interior_blinds": [
            m("街坊·室内日间百叶浅暖灰_plaster", "#c8ced4", "plaster", rough=0.72),
            m("街坊·室内日间百叶米白_plaster", "#d4cdc2", "plaster", rough=0.74),
            m("街坊·室内日间办公中蓝灰_plaster", "#8292a0", "plaster", rough=0.70),
        ],
        "cbd_alu": m("街坊·现代银灰铝板_alu", "#cad2da", "metal", rough=0.30, metal=0.60),
        "cbd_charcoal": m("街坊·深炭灰幕墙龙骨_alu", "#363f4a", "metal", rough=0.38, metal=0.52),
        "abp_brown": m("街坊·总部基地深褐干挂石铝_stone", "#5a4940", "stone", rough=0.52, tile_m=2.2),
        "abp_taupe": m("街坊·总部基地暖棕灰石材_stone", "#7c6a5e", "stone", rough=0.56, tile_m=2.2),
        "stone_warm": m("街坊·公建干挂暖米石材_stone", "#d6cab6", "stone", rough=0.54, tile_m=2.4),
        "stone_tan": m("街坊·公建浅褐石材_stone", "#bfb098", "stone", rough=0.58, tile_m=2.4),
        "soho_white": m("街坊·SOHO象牙白铝板", "#efeee8", "paint", rough=0.32, metal=0.14),
        "res_white": m("街坊·和义住宅封闭白墙_plaster", "#e4e1d8", "plaster", rough=0.70, tile_m=2.4),
        "res_coral": m("街坊·和义住宅珊瑚红砖_brick", "#be705e", "brick", rough=0.74, tile_m=1.5),
        "res_terracotta": m("街坊·新宫高层陶红墙_brick", "#9e5446", "brick", rough=0.72, tile_m=1.8),
        "res_beige": m("街坊·丰台居住暖米涂料_plaster", "#d8c8b0", "plaster", rough=0.74, tile_m=2.6),
        "res_beige_dk": m("街坊·丰台居住深米腰线_plaster", "#b4a288", "plaster", rough=0.76, tile_m=2.4),
        "shed_silver": m("街坊·车辆段银灰压型钢板_alu", "#aeb6be", "metal", rough=0.44, metal=0.48),
        "shop_glass": m("街坊·底商超白橱窗_storefront_glass", "#94b6c2", "storefront_glass", rough=0.05, metal=0.06),
        "shop_warm": m("街坊·底商室内暖光", "#ffefd2", "plain", rough=0.24, emit=2.6),
        "shop_counter": m("街坊·底商柜台", "#7b5d44", "plaster", rough=0.62),
        "ac_white": m("街坊·空调外机白盒", "#dad8d0", "paint", rough=0.44),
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
    cyc_pal = traffic_palette(ir, prefix="FT_CYC_")
    cyc_pal["yellow_bike"] = m("单车·美团黄", "#efb822", "paint", rough=0.28, metal=0.15)
    cyc_pal["red_bike"] = m("单车·摩拜橙红", "#d94e34", "paint", rough=0.28, metal=0.15)
    cyc_pal["blue_bike"] = m("单车·哈啰蓝", "#1d78d8", "paint", rough=0.28, metal=0.15)
    p["cycle_pal"] = cyc_pal
    return p


# ============================================================================
# 1. CONTINUOUS GROUND ROADS, RAISED SIDEWALK BLOCKS & URBAN PARKS
# ============================================================================

def build_continuous_ground_roads_and_parks(
    ir: Any,
    hub_key: str,
    p: Dict[str, Any],
    roads: Sequence[Dict[str, Any]],
    buildings: Sequence[Dict[str, Any]],
    clip_box: Any,
) -> s.Polygon:
    sc = ir.batch(f"{hub_key}_roads_sidewalks_parks", category="core")
    bounds = ABP_BOUNDS if hub_key == "abp" else NY_XG_BOUNDS
    x0, y0, x1, y1 = bounds
    pad = 40.0

    # Solid subgrade seal (`Z = -1.6m .. -0.02m`)
    sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -0.82), (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad, 1.60), p["subgrade"])

    surface_bufs = []
    for r in roads:
        if not r.get("bridge"):
            surface_bufs.append(r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1))

    if hub_key == "abp":
        corridor_overrides = [
            # 丰科路 (Main Dual 3-Lane + Main/Service Dividers + East/West Service & Bike Lanes: total half-width ~29.5m)
            (LineString([(-14102.0, -10380.0), (-14106.0, -9900.0), (-14121.0, -9705.0), (-14119.5, -9520.0), (-14117.5, -9348.0), (-14112.0, -8820.0)]), 29.8),
            # 五圈路 / 中环西路 (`N ≈ -9608`)
            (LineString([(-15500.0, -9622.0), (-14120.0, -9608.0), (-13720.0, -9606.0)]), 17.5),
            # 汽车博物馆南路 / 内环西路 (`N ≈ -9348`)
            (LineString([(-15350.0, -9352.0), (-14117.0, -9348.0), (-13720.0, -9346.0)]), 15.5),
            # 外环西路 (`Waihuan West Rd`: NW ABP through `(-15176.8, -9827.0)` & `(-15000, -9861.7)` to Fengke SB `(-14115, -9886.3)`)
            (LineString([(-15562.6, -9613.5), (-15369.5, -9723.1), (-15232.3, -9803.2), (-15176.8, -9827.0), (-15000.0, -9861.7), (-14897.1, -9881.7), (-14573.0, -9888.3), (-14120.0, -9886.3)]), 9.2),
            # 广场南二路 (`Guangchang South 2nd Rd`)
            (LineString([(-15218.7, -10360.0), (-15218.4, -9928.9), (-15176.8, -9827.0), (-15131.8, -9742.4), (-15068.8, -9635.6), (-15012.4, -9534.8)]), 9.6),
            # 广场南三路
            (LineString([(-15460.0, -10250.0), (-15369.5, -9723.1), (-15220.0, -9440.0)]), 8.5),
        ]
        park_zones = [
            s.box(-15185.0, -9745.0, -15075.0, -9615.0),
            s.box(-14560.0, -9580.0, -14360.0, -9380.0),
        ]
    else:
        corridor_overrides = [
            # 槐房西路 (`Huaifang West Rd` Dual Carriageway + 11m Central Greenbelt: total half-width ~26.5m)
            (LineString([(-8275.0, -11620.0), (-8287.6, -11084.0), (-8298.5, -10985.0), (-8314.0, -10865.0), (-8330.6, -10722.0), (-8352.0, -10436.0)]), 26.8),
            # 槐房南路 (`Huaifang South Rd`, `N ≈ -10716`, `S17_facade`, `F05-XG`, `F05-DM`)
            (LineString([(-8622.0, -10725.5), (-8330.0, -10721.8), (-8168.0, -10717.5), (-7970.0, -10711.5), (-7600.0, -10709.0)]), 10.5),
            # 新宫商业二街 (`Xingong Commercial 2nd St`, `N ≈ -11088`, `F05-NK-F/R`)
            (LineString([(-8690.0, -11102.0), (-8287.0, -11088.5), (-8085.0, -11084.5)]), 9.5),
            # 任家庄路 (`E ≈ -7914`)
            (LineString([(-7916.0, -11120.0), (-7912.0, -10436.0)]), 10.5),
            # 南苑路 / 南中轴路 (`Nanyuan Rd` 4-Carriageway + Central BRT1 Corridor: total half-width ~31.5m south of -9525, ~26m north)
            (LineString([(-5146.0, -11620.0), (-5162.0, -11000.0), (-5177.5, -10600.0), (-5186.5, -10368.0), (-5197.0, -10085.0), (-5206.5, -9850.0), (-5219.5, -9525.0)]), 31.8),
            (LineString([(-5221.0, -9525.0), (-5223.0, -9100.0)]), 25.8),
            # 通久路 (`Tongjiu Rd` West & East up to construction hoarding at `E = -5195`, `N ≈ -9846`)
            (LineString([(-6880.0, -9960.0), (-5600.0, -9868.0), (-5202.0, -9846.0)]), 16.0),
            # 久敬庄路 (`Jiujingzhuang Rd` SE diagonal branch `F06-DK-F/R`)
            (LineString([(-5208.0, -9845.0), (-5145.0, -9851.5), (-4820.0, -9938.0)]), 9.2),
            # 大红门南路 (`Dahongmen South Rd` NW fork at `N ≈ -9525`, `F06-BF-F/R`)
            (LineString([(-5235.0, -9526.0), (-5500.0, -9451.0), (-5860.0, -11480.0)]), 9.5),
            # 和义东里 / 和义西里 (`N ≈ -10909`)
            (LineString([(-5850.0, -10908.0), (-5145.0, -10909.0), (-4700.0, -10898.0)]), 6.5),
        ]
        park_zones = [
            s.box(-6950.0, -10850.0, -6150.0, -10050.0),
            s.box(-5185.0, -9620.0, -4960.0, -9440.0),
        ]

    for ln, hw_ov in corridor_overrides:
        surface_bufs.append(ln.buffer(hw_ov, cap_style=1, join_style=1))

    road_union = s.union_all(surface_bufs).intersection(clip_box).simplify(0.24, preserve_topology=True)
    sc.paint_shapely(road_union, z=0.0, mat=p["asphalt_main"])

    sidewalk_blocks = clip_box.difference(road_union).simplify(0.28, preserve_topology=True)
    sc.paint_shapely(sidewalk_blocks, z=0.15, mat=p["sidewalk_paver"], skirt_z=0.0, skirt_mat=p["curb_granite"])

    bldg_keep = s.union_all([b["poly"].buffer(2.5, join_style=2) for b in buildings]) if buildings else s.Polygon()
    parks_clean = s.union_all(park_zones).intersection(clip_box).difference(road_union.buffer(2.5)).difference(bldg_keep).simplify(0.40, preserve_topology=True)
    sc.paint_shapely(parks_clean, z=0.158, mat=p["park_grass"])

    return road_union


# ============================================================================
# 2. REUSABLE BEIJING MUNICIPAL STREET FURNITURE HELPERS
# ============================================================================

def _beijing_arch_guardrail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], z0: float = 0.0) -> None:
    """Standard Beijing white U-arch median guardrail (`白色圆拱隔离护栏`)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 1.5:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    scope.box((cx, cy, z0 + 0.94), (L, 0.05, 0.05), p["guard_white"], local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.20), (L, 0.045, 0.045), p["guard_white"], local_yaw=yaw)
    n_posts = max(2, int(round(L / 1.45)))
    for i in range(n_posts + 1):
        t = i / n_posts
        px, py = p0[0] + dx * t, p0[1] + dy * t
        maj = i % 2 == 0
        scope.box((px, py, z0 + 0.53), (0.075 if maj else 0.035, 0.075 if maj else 0.035, 1.00 if maj else 0.75), p["guard_white"], local_yaw=yaw)
        if maj:
            scope.box((px, py, z0 + 0.045), (0.24, 0.36, 0.09), p["curb_granite"], local_yaw=yaw)


def _planted_divider_strip(
    scope: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    width: float,
    p: Dict[str, Any],
    *,
    with_hedge: bool = True,
    black_iron_fence: bool = False,
    green_mesh_fence: bool = False,
    round_noses: bool = True,
) -> None:
    """Granite-curbed raised divider island with rounded noses, boxwood hedges, and optional center fence."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 2.0:
        return
    scope.beam((p0[0], p0[1], 0.085), (p1[0], p1[1], 0.085), width, 0.17, p["curb_granite"])
    scope.beam((p0[0], p0[1], 0.175), (p1[0], p1[1], 0.175), max(0.4, width - 0.38), 0.03, p["winter_turf"])
    if round_noses:
        for px, py in (p0, p1):
            scope.cylinder((px, py, 0.0), (px, py, 0.172), 0.5 * width, p["curb_granite"], segments=12)
    if with_hedge and L > 3.5:
        ux, uy = dx / L, dy / L
        ha = (p0[0] + ux * 0.8, p0[1] + uy * 0.8)
        hb = (p1[0] - ux * 0.8, p1[1] - uy * 0.8)
        if black_iron_fence:
            # Fengke Rd signature central median: black wrought-iron picket fence down center flanked by dual hedges (`F03-ZD-F`, `F03-FK-F`!)
            nx, ny = -uy, ux
            off = min(0.62, 0.24 * width)
            for sgn, hmat in ((-1.0, p["hedge_dark"]), (1.0, p["hedge_purple"])):
                scope.beam((ha[0] + nx * sgn * off, ha[1] + ny * sgn * off, 0.44), (hb[0] + nx * sgn * off, hb[1] + ny * sgn * off, 0.44), 0.65, 0.56, hmat)
            yaw = math.atan2(dy, dx)
            cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
            scope.box((cx, cy, 1.24), (L - 0.6, 0.04, 0.04), p["fence_black"], local_yaw=yaw)
            scope.box((cx, cy, 0.38), (L - 0.6, 0.035, 0.035), p["fence_black"], local_yaw=yaw)
            n_fp = max(2, int(round((L - 0.8) / 2.2)))
            for kf in range(n_fp + 1):
                tf = kf / n_fp
                scope.box((ha[0] + (hb[0] - ha[0]) * tf, ha[1] + (hb[1] - ha[1]) * tf, 0.76), (0.045, 0.045, 1.16), p["fence_black"], local_yaw=yaw)
        else:
            scope.beam((ha[0], ha[1], 0.46), (hb[0], hb[1], 0.46), min(1.5, max(0.55, width - 0.65)), 0.58, p["hedge_dark"])

    if green_mesh_fence:
        yaw = math.atan2(dy, dx)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        for sgn in (-1.0, 1.0):
            fx0, fy0 = p0[0] + nx * sgn * (0.5 * width - 0.35), p0[1] + ny * sgn * (0.5 * width - 0.35)
            fx1, fy1 = p1[0] + nx * sgn * (0.5 * width - 0.35), p1[1] + ny * sgn * (0.5 * width - 0.35)
            scope.beam((fx0, fy0, 1.38), (fx1, fy1, 1.38), 0.035, 0.035, p["fence_green"])
            scope.beam((fx0, fy0, 0.36), (fx1, fy1, 0.36), 0.030, 0.030, p["fence_green"])
            n_gp = max(2, int(round(L / 4.2)))
            for kg in range(n_gp + 1):
                tg = kg / n_gp
                scope.cylinder((fx0 + (fx1 - fx0) * tg, fy0 + (fy1 - fy0) * tg, 0.17), (fx0 + (fx1 - fx0) * tg, fy0 + (fy1 - fy0) * tg, 1.44), 0.03, p["fence_green"], segments=6)


def _street_lamp(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], double_arm: bool = True, h: float = 10.8, red_knot: bool = False) -> None:
    lp = scope.child((x, y, 0.12), yaw)
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, h), 0.14, p["pole_galv"], segments=8, r2=0.08)
    for sgn in (-1.0, 1.0) if double_arm else (-1.0,):
        lp.beam((0.0, 0.0, h - 0.38), (0.0, sgn * 2.45, h + 0.42), 0.08, 0.08, p["pole_galv"])
        lp.box((0.0, sgn * 2.60, h + 0.38), (0.28, 0.62, 0.08), p["lamp_emit"])
    if red_knot:
        for sgn_k in (-0.52, 0.52):
            lp.box((0.0, sgn_k, 4.45), (0.08, 0.42, 0.68), p["knot_red"])


def _blue_gantry_sign(scope: Any, x: float, y: float, yaw: float, top_txt: str, bot_txt: str, p: Dict[str, Any], arm_len: float = 6.2) -> None:
    gs = scope.child((x, y, 0.12), yaw)
    gs.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.85), 0.19, p["pole_galv"], segments=10)
    gs.beam((0.0, 0.0, 6.15), (-arm_len, 0.0, 6.15), 0.20, 0.52, p["pole_galv"])
    gs.box((-0.54 * arm_len, -0.14, 5.90), (min(5.2, arm_len * 0.80), 0.12, 2.50), p["sign_blue"])
    gs.text_3d(top_txt, (-0.54 * arm_len, -0.23, 6.48), 0.42, p["sign_white"], max_width=min(4.8, arm_len * 0.74), depth=0.035)
    gs.text_3d(bot_txt, (-0.54 * arm_len, -0.23, 5.40), 0.34, p["sign_white"], max_width=min(4.8, arm_len * 0.74), depth=0.03)


def _traffic_signal_gantry(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], arm_len: float = 8.2) -> None:
    sg = scope.child((x, y, 0.12), yaw)
    sg.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.60), 0.16, p["pole_galv"], segments=8, r2=0.13)
    sg.beam((0.0, 0.0, 6.22), (-arm_len, 0.0, 6.26), 0.15, 0.20, p["pole_galv"])
    for hx in (-0.38 * arm_len, -0.78 * arm_len):
        sg.box((hx, -0.14, 6.22), (1.16, 0.24, 0.38), p["shelter_dark"])
        sg.box((hx - 0.35, -0.27, 6.22), (0.22, 0.04, 0.22), p["knot_red"])
        sg.box((hx, -0.27, 6.22), (0.22, 0.04, 0.22), p["haz_yellow"])


# ============================================================================
# 3A. PACKAGE 1 (`fengtai-abp-master`) CORRIDOR STREETSCAPES
# ============================================================================

_FK_Y = (-10350.0, -9900.0, -9705.0, -9608.0, -9520.0, -9396.0, -9348.0, -8850.0)
_FK_SB = (-14102.0, -14113.5, -14127.8, -14130.5, -14127.8, -14125.0, -14125.8, -14118.0)
_FK_NB = (-14086.0, -14097.5, -14112.5, -14113.8, -14110.0, -14108.5, -14108.8, -14101.5)


def fk_interp(table: Sequence[float], wy: float) -> float:
    return float(np.interp(wy, _FK_Y, table))


def build_abp_corridor_streetscapes(ir: Any, p: Dict[str, Any]) -> None:
    st = ir.batch("abp_corridor_streetscapes", category="core")
    mk = ir.batch("abp_road_markings", category="core")
    cyc_pal = p["cycle_pal"]
    sophora_leaves = (p["sophora_l0"], p["sophora_l1"], p["sophora_l2"], p["sophora_l3"])

    # 1. FENGKE RD CENTRAL MEDIAN (Black Wrought-Iron Fence + Dual Boxwood/Purple Hedges, UNBROKEN at Waihuan -9886!)
    for y_a, y_b in ((-10320.0, -9628.0), (-9590.0, -9359.0), (-9335.0, -8880.0)):
        n_sub = max(2, int(round((y_b - y_a) / 65.0)))
        ys = np.linspace(y_a, y_b, n_sub + 1)
        for i in range(n_sub):
            ya, yb = float(ys[i]), float(ys[i + 1])
            mxa = 0.5 * (fk_interp(_FK_SB, ya) + fk_interp(_FK_NB, ya))
            mxb = 0.5 * (fk_interp(_FK_SB, yb) + fk_interp(_FK_NB, yb))
            _planted_divider_strip(st, (mxa, ya), (mxb, yb), 3.6, p, with_hedge=True, black_iron_fence=True, round_noses=(i in (0, n_sub - 1)))

    # 2. FENGKE RD WEST & EAST MAIN-SERVICE DIVIDERS, SILVER DOUBLE-ARM STREETLIGHTS & RED BIKE LANES
    west_div_segs = [(-10320.0, -9900.5), (-9873.5, -9628.0), (-9590.0, -9359.0), (-9335.0, -8880.0)]
    east_div_segs = [(-10320.0, -9665.0), (-9590.0, -9359.0), (-9335.0, -8880.0)]  # East divider opens early south of -9665 into Wanda right-turn (`F03-FK-F`!)

    for segs, is_west in ((west_div_segs, True), (east_div_segs, False)):
        for y_a, y_b in segs:
            n_sub = max(1, int(round((y_b - y_a) / 65.0)))
            ys = np.linspace(y_a, y_b, n_sub + 1)
            for i in range(n_sub):
                ya, yb = float(ys[i]), float(ys[i + 1])
                xa = (fk_interp(_FK_SB, ya) - 7.1) if is_west else (fk_interp(_FK_NB, ya) + 7.1)
                xb = (fk_interp(_FK_SB, yb) - 7.1) if is_west else (fk_interp(_FK_NB, yb) + 7.1)
                _planted_divider_strip(st, (xa, ya), (xb, yb), 2.5, p, with_hedge=(ya < -9620 or ya > -9415), round_noses=(i in (0, n_sub - 1)))
            # Symmetrical Silver Double-Arm Streetlights strictly on Main/Service Divider Islands (`S18_axis`, `F03-FK-F/R`, `F03-WH-R`, `F03-YZ-R`, `F03-ZD-F`!)
            for ly in np.arange(y_a + 2.2, y_b - 1.5, 34.0):
                lx = (fk_interp(_FK_SB, float(ly)) - 7.1) if is_west else (fk_interp(_FK_NB, float(ly)) + 7.1)
                _street_lamp(st, lx, float(ly), pi * 0.5, p, double_arm=True, h=11.2)
            # Also ensure exact nose streetlights at Waihuan West Rd south nose (`-9901.5`, `F03-WH-R` & `F03-YZ-R`!) and Wuquan NE nose (`-9588.0`, `F03-FK-F/R`!)
        if is_west:
            _street_lamp(st, fk_interp(_FK_SB, -9901.5) - 7.1, -9901.5, pi * 0.5, p, double_arm=True, h=11.2)
            # `↗辅路` cyan sign on West main/service nose south of Auto Museum S Rd (`-9360.5`, `F03-ZD-F`!)
            st.box((fk_interp(_FK_SB, -9360.5) - 7.1, -9360.5, 2.2), (1.1, 0.08, 1.4), p["sign_cyan"])
        else:
            _street_lamp(st, fk_interp(_FK_NB, -9588.2) + 7.1, -9588.2, pi * 0.5, p, double_arm=True, h=11.2)

    # Red Non-Motorized Bike Lanes along Fengke West & East Outer Edges (`F03-WH-F/R`, `F03-YZ-F/R`!)
    for wy_bk in range(-10280, -8920, 40):
        if -9628 <= wy_bk <= -9590 or -9360 <= wy_bk <= -9334:
            continue
        ym = float(wy_bk + 20)
        mk.box((fk_interp(_FK_SB, ym) - 13.5, ym, 0.005), (3.4, 39.6, 0.005), p["bikelane_red"])
        mk.box((fk_interp(_FK_NB, ym) + 13.5, ym, 0.005), (3.4, 39.6, 0.005), p["bikelane_red"])

    # Waihuan West Rd x Fengke Rd Right-In/Right-Out White V-Chevron Gore Markings & No-Stopping Sign (`F03-WH-F/R`, `F03-YZ-F/R`!)
    for kv in range(5):
        vy = -9898.5 + kv * 2.1
        vx = fk_interp(_FK_SB, vy) - 6.8
        mk.beam((vx, vy, 0.008), (vx - 1.6, vy + 1.4, 0.008), 0.28, 0.006, p["paint_white"])
        mk.beam((vx, vy, 0.008), (vx + 1.1, vy + 1.4, 0.008), 0.28, 0.006, p["paint_white"])
    # SW Corner No-Stopping Sign Pole (`F03-YZ-F/R`!)
    st.cylinder((-14132.5, -9897.5, 0.15), (-14132.5, -9897.5, 2.55), 0.05, p["pole_galv"], segments=6)
    st.cylinder((-14132.4, -9897.5, 2.35), (-14132.3, -9897.5, 2.35), 0.30, p["sign_blue"], segments=12)

    # Overhead Blue 5-Lane Directional Gantry South of Wuquan Rd (`F03-FK-F` center-right!) & Traffic Signal Gantries
    _blue_gantry_sign(st, fk_interp(_FK_NB, -9646.0) + 7.2, -9646.0, 0.0, "↰  ↑  ↑  ↑  ↱", "五圈路  汽车博物馆南路  南四环", p, arm_len=8.5)
    _blue_gantry_sign(st, fk_interp(_FK_SB, -9312.0) - 7.2, -9312.0, pi, "丰科路  五圈路", "万达广场   总部基地", p, arm_len=7.5)
    _traffic_signal_gantry(st, fk_interp(_FK_NB, -9592.0) + 7.2, -9592.0, 0.0, p, arm_len=9.2)
    _traffic_signal_gantry(st, fk_interp(_FK_SB, -9624.0) - 7.2, -9624.0, pi, p, arm_len=9.2)
    _traffic_signal_gantry(st, fk_interp(_FK_NB, -9335.0) + 7.2, -9335.0, 0.0, p, arm_len=9.0)
    _traffic_signal_gantry(st, fk_interp(_FK_SB, -9359.0) - 7.2, -9359.0, pi, p, arm_len=9.0)

    # Shared-Bike Rows along Jinfeng Energy Center East Sidewalk (`S18_axis` right foreground!)
    for bi_f, by_f in enumerate(np.arange(-9512.0, -9472.0, 1.15)):
        bx_f = fk_interp(_FK_NB, float(by_f)) + 15.6
        shared_cycle(st.child((bx_f, float(by_f), 0.15), 0.0), cyc_pal, cyc_pal["red_bike" if bi_f % 2 == 0 else "yellow_bike"])

    # Fengke Rd Street Trees (Spring Sophora around `-9950..-9750` & `-9420..-9280`, Winter Saplings around `-9560..-9430` matching `S18_axis`!)
    for idx_t, wy_t in enumerate(range(-10240, -8940, 22)):
        if any(abs(wy_t - yc) < 20 for yc in (-9886, -9608, -9348)):
            continue
        xw_t = fk_interp(_FK_SB, float(wy_t)) - 16.2
        xe_t = fk_interp(_FK_NB, float(wy_t)) + 16.2
        if -9565 <= wy_t <= -9435:
            winter_street_tree(st.child((xw_t, float(wy_t), 0.15)), Random(1100 + idx_t), p["bark"], p["twig"], scale=0.88, fine_branches=True, lime=p["bark_white"])
            winter_street_tree(st.child((xe_t, float(wy_t), 0.15)), Random(1200 + idx_t), p["bark"], p["twig"], scale=0.88, fine_branches=True, lime=p["bark_white"])
        else:
            dist_flag = not (-9940 <= wy_t <= -9660 or -9435 <= wy_t <= -9300)
            summer_sophora(st.child((xw_t, float(wy_t), 0.15)), Random(1300 + idx_t), p["bark"], p["twig"], sophora_leaves, scale=0.92, distant=dist_flag)
            summer_sophora(st.child((xe_t, float(wy_t), 0.15)), Random(1400 + idx_t), p["bark"], p["twig"], sophora_leaves, scale=0.92, distant=dist_flag)

    # Fengke 3-Lane White Boulevard Markings & Edge Lines (`S18_axis`, `F03-FK-F/R`, `F03-ZD-F`!)
    for wy_m in range(-10280, -8920, 9):
        if any(abs(wy_m - yc) < 16 for yc in (-9608, -9348)):
            continue
        ym = float(wy_m + 1.8)
        sbc, nbc = fk_interp(_FK_SB, ym), fk_interp(_FK_NB, ym)
        for off in (-1.85, 1.85):
            mk.box((sbc + off, ym, 0.008), (0.14, 3.6, 0.006), p["paint_white"])
            mk.box((nbc + off, ym, 0.008), (0.14, 3.6, 0.006), p["paint_white"])
        for off_e in (-5.30, 5.30):
            mk.box((sbc + off_e, float(wy_m + 4.5), 0.008), (0.14, 8.9, 0.006), p["paint_white"])
            mk.box((nbc + off_e, float(wy_m + 4.5), 0.008), (0.14, 8.9, 0.006), p["paint_white"])

    # 3. FENGTAI ABP STREETSCAPES (`Waihuan West Rd` & `Guangchang South 2nd Rd`, `S18_facade`, `F04-AB`, `F04-MG`, `F04-QT`)
    # Topiary Conical Evergreen Tree on Green Gift-Box Plinth at NW Plaza (`(-15182.5, -9805.2)`, `S18_facade` right-center!)
    st.box((-15182.5, -9805.2, 0.55), (4.2, 4.2, 0.78), p["sign_green"], local_yaw=0.28)
    evergreen_cypress(st.child((-15182.5, -9805.2, 0.92)), Random(2016), p["bark"], (p["pine0"], p["pine1"]), height=7.4, radius=1.65)

    # Dark-Grey Square Reflective Bollards at ABP Intersection Corners (`F04-AB-F` & `F04-AB-R`!)
    for k_b in range(8):
        ang = radians(200.0 + k_b * 13.0)
        bx = -15179.5 + 11.5 * math.cos(ang)
        by = -9812.5 + 9.5 * math.sin(ang)
        st.box((bx, by, 0.45), (0.20, 0.20, 0.62), p["bollard_dark"])
        st.box((bx, by, 0.62), (0.21, 0.21, 0.08), p["paint_white"])

    # Traffic Signal Gantries & Red-Lantern Streetlights at `Waihuan West Rd x Guangchang S 2nd Rd` (`S18_facade`, `F04-AB-F`, `F04-QT-F`)
    _traffic_signal_gantry(st, -15153.5, -9838.5, -pi * 0.5 + radians(-11.0), p, arm_len=7.6)
    _traffic_signal_gantry(st, -15195.0, -9815.0, pi * 0.5 + radians(-11.0), p, arm_len=7.4)
    _blue_gantry_sign(st, -15085.0, -9852.0, -pi * 0.5 + radians(-11.0), "总部基地  丰科路", "广场南二路   外环西路", p, arm_len=5.8)

    # Waihuan West Rd (`(-15360, -9728) -> (-15177, -9827) -> (-15000, -9861.7) -> (-14757, -9887)`) Trees, Lamps & Parking Stalls
    wh_pts = [(-15369.5, -9723.1), (-15232.3, -9803.2), (-15176.8, -9827.0), (-15000.0, -9861.7), (-14897.1, -9881.7), (-14573.0, -9888.3), (-14140.0, -9886.4)]
    wh_line = LineString(wh_pts)
    for idx_w, s_d in enumerate(np.arange(15.0, wh_line.length - 15.0, 20.0)):
        pt = wh_line.interpolate(float(s_d))
        pt2 = wh_line.interpolate(min(wh_line.length, float(s_d) + 2.0))
        if hypot(pt.x - (-15176.8), pt.y - (-9827.0)) < 24.0:
            continue
        yaw_w = math.atan2(pt2.y - pt.y, pt2.x - pt.x)
        nx, ny = -math.sin(yaw_w), math.cos(yaw_w)
        fine_fl = -15240.0 <= pt.x <= -14950.0
        for sgn_s in (-1.0, 1.0):
            tx, ty = pt.x + nx * sgn_s * 9.6, pt.y + ny * sgn_s * 9.6
            if abs(tx - (-15001.5)) < 8.5 and ty < -9865.0:
                continue  # Keep Zone 9 North Gate throat clear (`F04-MG-F/R`!)
            winter_street_tree(st.child((tx, ty, 0.15)), Random(2200 + idx_w * 2 + (1 if sgn_s > 0 else 0)), p["bark"], p["twig"], scale=1.02, fine_branches=fine_fl)
        if idx_w % 2 == 0:
            _street_lamp(st, pt.x + nx * 8.2, pt.y + ny * 8.2, yaw_w, p, double_arm=False, h=9.6, red_knot=fine_fl)
        # White parallel roadside parking stall outlines (`F04-MG-F/R`!)
        if -15120.0 <= pt.x <= -14920.0:
            for sgn_p in (-1.0, 1.0):
                if sgn_p < 0 and abs(pt.x - (-15001.5)) < 11.0:
                    continue
                mk.box((pt.x + nx * sgn_p * 5.6, pt.y + ny * sgn_p * 5.6, 0.008), (5.6, 2.1, 0.005), p["paint_white"], local_yaw=yaw_w)

    # Guangchang South 2nd Rd (`广场南二路`, `F04-AB-F/R`, `F04-QT-F/R`) Trees, Lamps & Parallel Parking Stalls
    gc_line = LineString([(-15218.4, -9960.0), (-15176.8, -9827.0), (-15131.8, -9742.4), (-15068.8, -9635.6)])
    for idx_g, s_g in enumerate(np.arange(14.0, gc_line.length - 14.0, 18.0)):
        pt = gc_line.interpolate(float(s_g))
        pt2 = gc_line.interpolate(min(gc_line.length, float(s_g) + 2.0))
        if hypot(pt.x - (-15176.8), pt.y - (-9827.0)) < 24.0:
            continue
        yaw_g = math.atan2(pt2.y - pt.y, pt2.x - pt.x)
        nx, ny = -math.sin(yaw_g), math.cos(yaw_g)
        for sgn_s in (-1.0, 1.0):
            tx, ty = pt.x + nx * sgn_s * 9.8, pt.y + ny * sgn_s * 9.8
            if abs(ty - (-9762.5)) < 9.0 and sgn_s < 0:
                continue  # Keep `F04-QT` east driveway apron clear!
            winter_street_tree(st.child((tx, ty, 0.15)), Random(2600 + idx_g * 2 + (1 if sgn_s > 0 else 0)), p["bark"], p["twig"], scale=1.04, fine_branches=(-9860 <= pt.y <= -9700), lime=p["bark_white"])
        if idx_g % 2 == 0:
            _street_lamp(st, pt.x - nx * 8.4, pt.y - ny * 8.4, yaw_g + pi, p, double_arm=False, h=9.6, red_knot=True)
        if -9805.0 <= pt.y <= -9705.0:
            mk.box((pt.x - nx * 5.8, pt.y - ny * 5.8, 0.008), (5.6, 2.1, 0.005), p["paint_white"], local_yaw=yaw_g)

    # Zebra Crosswalks at Key Intersections (`S18_facade`, `F04-AB-F`, `F03-FK-F`, `F03-WH-F`)
    zebras = [
        (-15159.0, -9830.5, 13.0, radians(-11.0) + pi * 0.5),
        (-15193.5, -9819.5, 13.0, radians(-22.0) + pi * 0.5),
        (-15170.0, -9811.0, 14.0, radians(62.0) + pi * 0.5),
        (-15185.0, -9843.0, 14.0, radians(68.0) + pi * 0.5),
        (-14122.0, -9624.5, 28.0, 0.0),
        (-14120.0, -9591.5, 28.0, 0.0),
        (-14126.5, -9886.3, 13.0, pi * 0.5),
    ]
    for zx, zy, zw, zyaw in zebras:
        zsc = mk.child((zx, zy, 0.009), zyaw)
        n_st_z = int(zw / 1.15)
        for k in range(n_st_z):
            ux = -0.5 * zw + (k + 0.5) * (zw / n_st_z)
            zsc.box((ux, 0.0, 0.0), (0.52, 3.8, 0.006), p["paint_white"])


# ============================================================================
# 3B. PACKAGE 2 (`nanyuan-xingong-master`) CORRIDOR STREETSCAPES
# ============================================================================

_HF_Y = (-11600.0, -11088.0, -10985.0, -10865.0, -10720.0, -10436.0)
_HF_W = (-8278.0, -8297.8, -8310.5, -8324.6, -8341.2, -8364.0)
_HF_E = (-8256.0, -8276.4, -8287.6, -8303.5, -8319.9, -8341.0)


def hf_interp(table: Sequence[float], wy: float) -> float:
    return float(np.interp(wy, _HF_Y, table))


def build_nyxg_corridor_streetscapes(ir: Any, p: Dict[str, Any]) -> None:
    st = ir.batch("nyxg_corridor_streetscapes", category="core")
    mk = ir.batch("nyxg_road_markings", category="core")
    sophora_leaves = (p["sophora_l0"], p["sophora_l1"], p["sophora_l2"], p["sophora_l3"])

    # ------------------------------------------------------------------
    # A. XINGONG HUB: HUAIFANG WEST RD (`槐房西路`) & HUAIFANG SOUTH RD (`槐房南路`)
    # ------------------------------------------------------------------
    # 11m Central Planted Median with Green Wire-Mesh Fence (`S17_axis`, `F05-XL-R`, breaking cleanly at `新宫商业二街 -11088` & `槐房南路 -10720`!)
    for y_a, y_b in ((-11550.0, -11102.0), (-11072.0, -10874.0), (-10856.0, -10730.0), (-10710.0, -10445.0)):
        n_sub = max(1, int(round((y_b - y_a) / 80.0)))
        ys = np.linspace(y_a, y_b, n_sub + 1)
        for i in range(n_sub):
            ya, yb = float(ys[i]), float(ys[i + 1])
            mxa = 0.5 * (hf_interp(_HF_W, ya) + hf_interp(_HF_E, ya))
            mxb = 0.5 * (hf_interp(_HF_W, yb) + hf_interp(_HF_E, yb))
            _planted_divider_strip(st, (mxa, ya), (mxb, yb), 9.6, p, with_hedge=True, green_mesh_fence=True, round_noses=(i in (0, n_sub - 1)))

    # White Outer Sidewalk Pedestrian Guardrails (`S17_axis` right!), Red-Lantern Streetlights (`F05-NK-F/R`) & Winter Trees
    _beijing_arch_guardrail(st, (hf_interp(_HF_E, -10935.0) + 8.5, -10935.0), (hf_interp(_HF_E, -10735.0) + 8.5, -10735.0), p, z0=0.15)
    for idx_h, wy_h in enumerate(range(-11450, -10460, 24)):
        if any(abs(wy_h - yc) < 18 for yc in (-11088, -10865, -10720)):
            continue
        xw_h = hf_interp(_HF_W, float(wy_h)) - 9.2
        xe_h = hf_interp(_HF_E, float(wy_h)) + 9.2
        fine_h = -11120 <= wy_h <= -10700
        winter_street_tree(st.child((xw_h, float(wy_h), 0.15)), Random(3100 + idx_h), p["bark"], p["twig"], scale=1.02, fine_branches=fine_h, lime=p["bark_white"])
        winter_street_tree(st.child((xe_h, float(wy_h), 0.15)), Random(3200 + idx_h), p["bark"], p["twig"], scale=1.02, fine_branches=fine_h, lime=p["bark_white"])
        if idx_h % 2 == 0:
            _street_lamp(st, xe_h - 1.4, float(wy_h), -pi * 0.5 + radians(7.0), p, double_arm=False, h=10.4, red_knot=fine_h)
            _street_lamp(st, xw_h + 1.4, float(wy_h), pi * 0.5 + radians(7.0), p, double_arm=False, h=10.4, red_knot=fine_h)

    # Huaifang West Rd White Dashes & Single Orange Bike-Lane Stripes (`S17_axis`, `F05-XL-F`) + Zebra at `新宫商业二街` (`F05-NK-F/R`!)
    for wy_hm in range(-11450, -10460, 10):
        if any(abs(wy_hm - yc) < 16 for yc in (-11088, -10865, -10720)):
            continue
        ym = float(wy_hm + 2.0)
        wc, ec = hf_interp(_HF_W, ym), hf_interp(_HF_E, ym)
        mk.box((wc + 1.8, ym, 0.008), (0.14, 3.6, 0.006), p["paint_white"])
        mk.box((ec - 1.8, ym, 0.008), (0.14, 3.6, 0.006), p["paint_white"])
        mk.box((wc - 2.6, float(wy_hm + 5.0), 0.008), (0.14, 9.8, 0.006), p["paint_bike_orange"])
        mk.box((ec + 2.6, float(wy_hm + 5.0), 0.008), (0.14, 9.8, 0.006), p["paint_bike_orange"])
    for zx_nk, zy_nk, zw_nk, zyaw_nk in ((-8287.0, -11074.0, 34.0, radians(7.0)), (-8285.0, -11101.0, 34.0, radians(7.0)), (-8269.0, -11086.5, 14.0, pi * 0.5)):
        zsc = mk.child((zx_nk, zy_nk, 0.009), zyaw_nk)
        for k in range(int(zw_nk / 1.2)):
            zsc.box((-0.5 * zw_nk + (k + 0.5) * 1.2, 0.0, 0.0), (0.52, 3.8, 0.006), p["paint_white"])

    # Huaifang South Rd (`槐房南路`, `N ≈ -10715`): Directional Blue Sign (`F05-DM-F`), White Guardrails (`F05-DM-R`) & Winter Street Trees!
    _blue_gantry_sign(st, -7996.0, -10720.5, -pi * 0.5, "槐房南路  任家庄", "槐房西路   新宫大街", p, arm_len=5.8)
    _blue_gantry_sign(st, -8276.0, -10935.0, 0.0, "槐房西路  南四环", "新宫大街   万达广场", p, arm_len=6.6)
    _traffic_signal_gantry(st, -8267.5, -11075.0, 0.0, p, arm_len=8.2)
    _traffic_signal_gantry(st, -8308.0, -11101.0, pi, p, arm_len=8.2)
    _beijing_arch_guardrail(st, (-7995.0, -10712.2), (-7918.0, -10710.2), p, z0=0.0)
    for idx_hs, wx_hs in enumerate(range(-8295, -7925, 18)):
        if -8016 <= wx_hs <= -8000:
            continue
        wy_c = -10721.5 + (wx_hs - (-8320.0)) * (10.5 / 400.0)
        winter_street_tree(st.child((float(wx_hs), wy_c - 6.8, 0.15)), Random(3400 + idx_hs), p["bark"], p["twig"], scale=0.95, fine_branches=True, lime=p["bark_white"])
        winter_street_tree(st.child((float(wx_hs), wy_c + 8.5, 0.15)), Random(3500 + idx_hs), p["bark"], p["twig"], scale=0.95, fine_branches=False, lime=p["bark_white"])

    # ------------------------------------------------------------------
    # B. SOUTH CENTRAL AXIS NANYUAN RD BRT1 CORRIDOR (`南苑路`, `N in [-11450..-9160]`)
    # ------------------------------------------------------------------
    # 1) Dedicated Central BRT1 Red-Ochre Bus Corridor + Dual Beijing White U-Arch Median Guardrails!
    #    Breaks cleanly at: Heyi lane `-10909`, Rail crossing `-10368` (`F01-TL-F`!), Tongjiu Rd `-9848` (`F06-JJ-F/R`), Dahongmen S Rd `-9526` (`F06-BF-F/R`)!
    brt_segments = [
        (-11450.0, -10918.0),
        (-10900.0, -10376.5),
        (-10360.5, -9865.0),
        (-9830.0, -9536.0),
        (-9518.0, -9180.0),
    ]
    for y_a, y_b in brt_segments:
        n_sub = max(2, int(round((y_b - y_a) / 55.0)))
        ys = np.linspace(y_a, y_b, n_sub + 1)
        for i in range(n_sub):
            ya, yb = float(ys[i]), float(ys[i + 1])
            ym = 0.5 * (ya + yb)
            wma, ema = ny_interp(_NY_WM, ya), ny_interp(_NY_EM, ya)
            wmb, emb = ny_interp(_NY_WM, yb), ny_interp(_NY_EM, yb)
            # Red-ochre BRT bus-only lane ribbon (`快速公交专用道`)
            st.beam((0.5 * (wma + ema), ya, 0.004), (0.5 * (wmb + emb), yb, 0.004), max(8.0, (ema - wma) - 10.6), 0.005, p["brt_lane_red"])
            # East & West White U-Arch Guardrails separating BRT1 from social lanes (`S16_axis`, `F01-BR`, `F01-TL-F`, `F06-JJ`, `F06-BF`!)
            _beijing_arch_guardrail(st, (ema - 5.55, ya), (emb - 5.55, yb), p, z0=0.0)
            _beijing_arch_guardrail(st, (wma + 5.55, ya), (wmb + 5.55, yb), p, z0=0.0)
            if i % 2 == 0:
                mk.child((ema - 8.2, ym, 0.01), pi * 0.5).text_3d("快速公交专用 BRT", (0.0, 0.0, 0.0), 0.85, p["paint_yellow"], max_width=7.5, depth=0.006)

    # Red-white warning end bollards flanking the BRT guardrail opening at the `N = -10368.5` railway crossing (`F01-TL-F`!)
    for wy_rb in (-10376.2, -10360.8):
        for wx_rb in (ny_interp(_NY_WM, wy_rb) + 5.55, ny_interp(_NY_EM, wy_rb) - 5.55):
            st.cylinder((wx_rb, wy_rb, 0.0), (wx_rb, wy_rb, 1.05), 0.09, p["knot_red"], segments=8)
            st.cylinder((wx_rb, wy_rb, 0.35), (wx_rb, wy_rb, 0.70), 0.095, p["sign_white"], segments=8)

    # 2) Nanyuan Rd West & East Main/Service Planted Dividers + Spherical Boxwood Bushes + Red-Knot Double-Arm Streetlights!
    #    CRITICAL (`F06-BF-F/R`): West main/service divider TERMINATES at `N = -9532.0` (north of `-9525` there is NO west service road!)
    ny_west_divs = [(-11420.0, -10918.0), (-10900.0, -10375.5), (-10361.5, -9863.5), (-9828.0, -9532.0)]
    ny_east_divs = [
        (-11420.0, -10916.0),  # Rounded nose at `-10916` in `F02-HY-F` & `F02-HY-R`!
        (-10900.0, -10738.0),
        (-10566.0, -10376.5),  # Diverge nose at `-10566` with yellow crash barrel in `S16_axis` & `F01-BR`!
        (-10361.5, -10114.0),
        (-10088.0, -9864.0),   # Rounded south nose at `-10088` with `南苑路 入口` blue sign & lamp in `F01-BK-F/R`!
        (-9830.0, -9536.0),
        (-9518.0, -9180.0),
    ]
    for segs, is_west in ((ny_west_divs, True), (ny_east_divs, False)):
        for y_a, y_b in segs:
            n_sub = max(1, int(round((y_b - y_a) / 60.0)))
            ys = np.linspace(y_a, y_b, n_sub + 1)
            for i in range(n_sub):
                ya, yb = float(ys[i]), float(ys[i + 1])
                xa = 0.5 * (ny_interp(_NY_WS, ya) + 3.5 + ny_interp(_NY_WM, ya) - 5.5) if is_west else 0.5 * (ny_interp(_NY_EM, ya) + 5.5 + ny_interp(_NY_ES, ya) - 3.0)
                xb = 0.5 * (ny_interp(_NY_WS, yb) + 3.5 + ny_interp(_NY_WM, yb) - 5.5) if is_west else 0.5 * (ny_interp(_NY_EM, yb) + 5.5 + ny_interp(_NY_ES, yb) - 3.0)
                _planted_divider_strip(st, (xa, ya), (xb, yb), 2.1, p, with_hedge=True, round_noses=(i in (0, n_sub - 1)))
            for ly in np.arange(y_a + 3.0, y_b - 2.0, 36.0):
                lx = 0.5 * (ny_interp(_NY_WS, float(ly)) + 3.5 + ny_interp(_NY_WM, float(ly)) - 5.5) if is_west else 0.5 * (ny_interp(_NY_EM, float(ly)) + 5.5 + ny_interp(_NY_ES, float(ly)) - 3.0)
                _street_lamp(st, lx, float(ly), pi * 0.5, p, double_arm=True, h=11.0, red_knot=True)

    # Signature Spherical Boxwood Bushes (`圆球冬青灌木`) + Red-Knot Lamps + Signal Gantries at Exact Surveyed Divider Noses!
    for ny_nose, is_w_nose in ((-9863.5, True), (-9532.0, True), (-10088.0, False), (-10916.0, False)):
        nx_c = 0.5 * (ny_interp(_NY_WS, ny_nose) + 3.5 + ny_interp(_NY_WM, ny_nose) - 5.5) if is_w_nose else 0.5 * (ny_interp(_NY_EM, ny_nose) + 5.5 + ny_interp(_NY_ES, ny_nose) - 3.0)
        for dy_b in (-1.2, 1.2):
            st.cylinder((nx_c, ny_nose + dy_b, 0.22), (nx_c, ny_nose + dy_b, 1.15), 0.78, p["hedge_dark"], segments=10, r2=0.52)
        _street_lamp(st, nx_c, ny_nose + (2.6 if ny_nose == -10088.0 else -2.6), pi * 0.5, p, double_arm=True, h=11.2, red_knot=True)

    # Yellow Crash Barrel + `辅路 ↱` Sign + White V-Gore at `N = -10566.5` (`S16_axis` & `F01-BR-F/R`!)
    bx_cr = 0.5 * (ny_interp(_NY_EM, -10566.5) + 5.5 + ny_interp(_NY_ES, -10566.5) - 3.0)
    st.cylinder((bx_cr, -10566.8, 0.0), (bx_cr, -10566.8, 0.92), 0.44, p["haz_yellow"], segments=12)
    st.box((bx_cr, -10564.2, 2.85), (1.25, 0.08, 1.60), p["sign_cyan"])
    st.text_3d("辅路 ↱", (bx_cr, -10564.28, 2.88), 0.36, p["sign_white"], max_width=1.05, depth=0.03)
    mk.beam((bx_cr - 0.8, -10582.0, 0.008), (bx_cr - 0.8, -10567.0, 0.008), 0.18, 0.006, p["paint_white"])
    mk.beam((bx_cr - 0.8, -10582.0, 0.008), (bx_cr + 1.4, -10567.0, 0.008), 0.18, 0.006, p["paint_white"])

    # `南苑路 入口` Motor/Bike Blue Cantilever Sign + Yellow Keep-Clear Grid at `N = -10088.0` (`F01-BK-F/R`!)
    bk_nx = 0.5 * (ny_interp(_NY_EM, -10088.0) + 5.5 + ny_interp(_NY_ES, -10088.0) - 3.0)
    _blue_gantry_sign(st, bk_nx, -10087.5, pi, "机动车道  |  非机动车道", "南苑路 入口", p, arm_len=4.6)
    es_bk = ny_interp(_NY_ES, -10084.0)
    for gy_k in (-10089.0, -10084.0, -10079.0):
        mk.box((es_bk + 1.2, gy_k, 0.008), (4.6, 0.14, 0.006), p["paint_yellow"])

    # Overhead Blue Directional Signs & Traffic Signal Gantries along Nanyuan Rd (`F01-BR-F`, `F02-HY-F`, `F06-JJ-F/R`, `F06-DK-F/R`, `F06-BF-F/R`)
    _blue_gantry_sign(st, ny_interp(_NY_EM, -10945.0) + 5.6, -10945.0, 0.0, "↰   ↑   ↑   ↑", "南苑路   南四环   木樨园", p, arm_len=7.6)
    _blue_gantry_sign(st, ny_interp(_NY_EM, -10598.0) + 5.6, -10598.0, 0.0, "南苑路   大红门", "快速公交专用   辅路 ↱", p, arm_len=7.4)
    _blue_gantry_sign(st, ny_interp(_NY_EM, -9875.0) + 5.6, -9875.0, 0.0, "快速公交专用道", "通久路   久敬庄路", p, arm_len=7.2)
    _traffic_signal_gantry(st, ny_interp(_NY_WM, -9863.0) - 5.8, -9863.0, pi, p, arm_len=9.6)
    _traffic_signal_gantry(st, ny_interp(_NY_WM, -9830.0) - 5.8, -9830.0, pi, p, arm_len=9.4)
    _traffic_signal_gantry(st, -5188.0, -9837.5, -pi * 0.5, p, arm_len=7.8)  # Jiujingzhuang East mouth signal (`F06-DK-F/R`)
    _traffic_signal_gantry(st, ny_interp(_NY_WM, -9531.5) - 5.6, -9531.5, pi, p, arm_len=9.5)  # Dahongmen S Rd fork signal (`F06-BF-F/R`)

    # Jiujingzhuang Rd East Mouth (`F06-DK-F/R`): Triangular White-Guardrail Guide Island, Double-Yellow Line & Red Bike Lanes!
    _beijing_arch_guardrail(st, (-5192.0, -9838.2), (-5165.0, -9838.8), p, z0=0.0)
    mk.beam((-5188.0, -9846.8, 0.008), (-5130.0, -9854.0, 0.008), 0.36, 0.006, p["paint_yellow"])
    mk.beam((-5188.0, -9841.2, 0.005), (-5130.0, -9848.4, 0.005), 2.6, 0.005, p["bikelane_red"])
    mk.beam((-5188.0, -9852.4, 0.005), (-5130.0, -9859.6, 0.005), 2.6, 0.005, p["bikelane_red"])
    z_dk = mk.child((-5192.5, -9846.5, 0.009), pi * 0.5)
    for k in range(14):
        z_dk.box((-7.8 + k * 1.2, 0.0, 0.0), (0.52, 3.8, 0.006), p["paint_white"])

    # 3) Orange-Yellow Roadside Curbs, Square Stone Tree Pits & Whitewashed Winter Street Trees along Nanyuan Rd (`F01-JM`, `F01-BK`, `F06-BF`!)
    for idx_n, wy_n in enumerate(range(-11380, -9200, 18)):
        if any(abs(wy_n - yc) < 16 for yc in (-10909, -10521, -10368, -10085, -9848, -9526)):
            continue
        xe_n = ny_interp(_NY_ES, float(wy_n)) + 4.4
        xw_n = (ny_interp(_NY_WM, float(wy_n)) - 7.2) if wy_n > -9522 else (ny_interp(_NY_WS, float(wy_n)) - 4.8)
        fine_n = (-11020 <= wy_n <= -10040) or (-9895 <= wy_n <= -9460)
        # Square stone tree-pit frames + whitewashed winter street trees
        st.box((xe_n, float(wy_n), 0.16), (1.35, 1.35, 0.05), p["curb_granite"])
        st.box((xe_n - 1.3, float(wy_n), 0.08), (0.22, 17.6, 0.16), p["curb_orange"])
        winter_street_tree(st.child((xe_n, float(wy_n), 0.15)), Random(4100 + idx_n), p["bark"], p["twig"], scale=1.04, fine_branches=fine_n, lime=p["bark_white"])
        winter_street_tree(st.child((xw_n, float(wy_n), 0.15)), Random(4300 + idx_n), p["bark"], p["twig"], scale=1.02, fine_branches=fine_n, lime=p["bark_white"])

    # Nanyuan Rd White Lane Dashes & East Service Motor/Bike Solid White Line (`F01-JM-F/R`, `F01-BK-F/R`!)
    for wy_nm in range(-11380, -9200, 9):
        if any(abs(wy_nm - yc) < 15 for yc in (-10909, -10368, -9848, -9526)):
            continue
        ym = float(wy_nm + 1.8)
        wmc, emc, esc = ny_interp(_NY_WM, ym), ny_interp(_NY_EM, ym), ny_interp(_NY_ES, ym)
        for off in (-1.85, 1.85):
            mk.box((wmc + off, ym, 0.008), (0.14, 3.6, 0.006), p["paint_white"])
            mk.box((emc + off, ym, 0.008), (0.14, 3.6, 0.006), p["paint_white"])
        mk.box((esc + 0.85, float(wy_nm + 4.5), 0.008), (0.13, 8.9, 0.006), p["paint_white"])

    # Park Tree Groves (`久敬庄公园` & `南苑森林湿地绿芯`)
    for idx_pk, (px_t, py_t) in enumerate([(-5145.0, -9560.0), (-5135.0, -9510.0), (-5110.0, -9535.0), (-6520.0, -10420.0), (-6420.0, -10520.0), (-6640.0, -10360.0)]):
        summer_sophora(st.child((px_t, py_t, 0.16)), Random(4800 + idx_pk), p["bark"], p["twig"], sophora_leaves, scale=1.08, distant=True)
        evergreen_cypress(st.child((px_t + 8.5, py_t - 6.0, 0.16)), Random(4900 + idx_pk), p["bark"], (p["pine0"], p["pine1"]), height=8.2, radius=1.55)


# ============================================================================
# 4. 100% FENESTRATED TIER-2 & TIER-3 URBAN FABRIC BUILDINGS (ZERO GREY BOXES!)
# ============================================================================

def build_all_urban_fabric_buildings(ir: Any, hub_key: str, p: Dict[str, Any], buildings: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    corr_sc = ir.batch(f"{hub_key}_tier2_corridor_buildings", category="core")
    fab_sc = ir.batch(f"{hub_key}_tier3_fabric_buildings", category="core")
    n_corr, n_fab = 0, 0

    for b in buildings:
        if b.get("tier") == "hero":
            continue
        is_corr = b.get("tier") == "corridor"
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
    h = max(4.5, float(b["height_m"]))
    style = b["style"]
    nm = (b.get("name") or "").strip()
    rng = Random(str(b["id"]))

    parts = [orient(pt, sign=1.0) for pt in s.get_parts(poly) if isinstance(pt, Polygon) and pt.area >= 20.0]
    if not parts:
        return
    main_part = max(parts, key=lambda g: g.area)

    is_curtain = style in ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass", "abp_stone_cube", "soho_white_grid")
    is_mall = style == "mall_warm_stone"
    is_shed = style == "industrial_shed"

    if style == "cbd_glass_silver":
        wall_m, trim_m, gls_bank = p["cbd_alu"], p["cbd_alu"], p["glass_silver"]
    elif style == "cbd_glass_dark":
        wall_m, trim_m, gls_bank = p["cbd_charcoal"], p["cbd_alu"], p["glass_dark"]
    elif style == "abp_stone_cube":
        wall_m, trim_m, gls_bank = p["abp_brown"], p["abp_taupe"], p["glass_dark"]
    elif style == "soho_white_grid":
        wall_m, trim_m, gls_bank = p["soho_white"], p["cbd_alu"], p["glass_silver"]
    elif style in ("office_stone_glass", "mall_warm_stone"):
        wall_m, trim_m, gls_bank = p["stone_warm"], p["stone_tan"], p["glass_silver"]
    elif style == "res_heyi_red_white":
        wall_m, trim_m, gls_bank = p["res_white"], p["res_coral"], p["glass_apt"]
    elif style == "res_terracotta_highrise":
        wall_m, trim_m, gls_bank = p["res_beige"], p["res_terracotta"], p["glass_apt"]
    elif is_shed:
        wall_m, trim_m, gls_bank = p["shed_silver"], p["cbd_charcoal"], p["glass_dark"]
    else:
        wall_m, trim_m, gls_bank = p["res_beige"], p["res_beige_dk"], p["glass_apt"]

    blinds_list = p["interior_blinds"]

    for part in parts:
        simp = part.simplify(0.28, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon):
            simp = part

        if is_curtain:
            plinth_h = 6.8 if style == "abp_stone_cube" and h >= 18.0 else 1.15
            core_p = simp.buffer(-0.45, join_style=2)
            slab_p = simp.buffer(-0.14, join_style=2)
            fl_h = 3.75 if style == "abp_stone_cube" else 4.0
            if not core_p.is_empty:
                # Multi-band daytime office blinds & floor slabs behind Non-Nanite curtain glass
                n_bands = max(2, int(round((h - plinth_h) / fl_h)))
                dz = max(1.0, (h - 0.35 - plinth_h) / n_bands)
                for bi in range(n_bands):
                    zb0 = plinth_h + bi * dz
                    zb1 = zb0 + dz
                    scope.extrude_shapely(core_p, zb0, zb1 - 0.18, wall_mat=blinds_list[(bi + rng.randrange(2)) % len(blinds_list)], top_mat=p["roof_dark"] if bi == n_bands - 1 else None)
                    if detailed and not slab_p.is_empty:
                        scope.extrude_shapely(slab_p, zb1 - 0.18, zb1, wall_mat=p["floor_slab"], top_mat=None)

            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=wall_m if style == "abp_stone_cube" else p["plinth_stone"], top_mat=None)
            scope.extrude_shapely(simp, plinth_h, h - 0.35, wall_mat=gls_bank[rng.randrange(len(gls_bank))], top_mat=p["roof_dark"])

            sp_ring = simp.buffer(0.07, join_style=2)
            zf = max(4.2, plinth_h)
            while zf < h - 1.0:
                scope.extrude_shapely(sp_ring, zf - 0.18, zf + 0.18, wall_mat=wall_m, top_mat=None)
                zf += fl_h
            scope.extrude_shapely(simp.buffer(0.18, join_style=2), h - 0.55, h + 0.22, wall_mat=trim_m, top_mat=trim_m)

            coords = list(simp.exterior.coords)
            mull_pitch = 2.8 if detailed else 4.8
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = hypot(x1 - x0, y1 - y0)
                if el < 3.6:
                    continue
                nx, ny = (y1 - y0) / el, -(x1 - x0) / el
                eyaw = math.atan2(y1 - y0, x1 - x0)
                nm_cnt = max(2, int(round(el / mull_pitch)))
                for km in range(nm_cnt + 1):
                    t = km / nm_cnt
                    scope.box((x0 + (x1 - x0) * t + 0.09 * nx, y0 + (y1 - y0) * t + 0.09 * ny, 0.5 * h), (0.18, 0.20, h), wall_m if km % 3 == 0 else trim_m, local_yaw=eyaw)
        else:
            plinth_h = min(4.2 if is_mall else 3.4, h * 0.22)
            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plinth_stone"] if not is_mall else trim_m, top_mat=None)
            scope.extrude_shapely(simp, plinth_h, h, wall_mat=wall_m, top_mat=p["roof_dark"])
            trim_ring = simp.buffer(0.08, join_style=2)
            fl_h = 4.5 if (is_mall or is_shed) else 3.05
            step_fl = 1 if (detailed and h <= 24.0) else 2
            zf = plinth_h + fl_h * step_fl
            while zf < h - 1.0:
                scope.extrude_shapely(trim_ring, zf - 0.10, zf + 0.10, wall_mat=trim_m, top_mat=None)
                zf += fl_h * step_fl
            scope.extrude_shapely(trim_ring, h - 0.36, h + 0.18, wall_mat=trim_m, top_mat=trim_m)

            coords = list(simp.exterior.coords)
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = hypot(x1 - x0, y1 - y0)
                if el < 4.2:
                    continue
                ux, uy = (x1 - x0) / el, (y1 - y0) / el
                nx, ny = uy, -ux
                eyaw = math.atan2(y1 - y0, x1 - x0)
                # Coral/terracotta end-gable accent pier on Heyi & Xingong residential slabs!
                if style in ("res_heyi_red_white", "res_terracotta_highrise") and el < 22.0:
                    scope.box((0.5 * (x0 + x1) + 0.06 * nx, 0.5 * (y0 + y1) + 0.06 * ny, 0.5 * (plinth_h + h)), (el * 0.55, 0.16, h - plinth_h), trim_m, local_yaw=eyaw)
                # Ground-floor 3D storefront glazing on detailed corridor commercial/residential edges
                if detailed and not is_shed and el >= 12.0 and plinth_h >= 3.0 and i == 0:
                    cx_s, cy_s = 0.5 * (x0 + x1) + 0.06 * nx, 0.5 * (y0 + y1) + 0.06 * ny
                    sw = min(14.0, el * 0.65)
                    scope.quad(
                        (cx_s - 0.5 * sw * ux, cy_s - 0.5 * sw * uy, 0.22),
                        (cx_s + 0.5 * sw * ux, cy_s + 0.5 * sw * uy, 0.22),
                        (cx_s + 0.5 * sw * ux, cy_s + 0.5 * sw * uy, plinth_h - 0.45),
                        (cx_s - 0.5 * sw * ux, cy_s - 0.5 * sw * uy, plinth_h - 0.45),
                        p["shop_glass"],
                    )
                    if is_mall:
                        storefront_display(
                            scope.child((cx_s - 0.35 * nx, cy_s - 0.35 * ny, 0.18), eyaw),
                            min(4.2, sw * 0.45),
                            (abs(hash(b["id"])) % 20) + 1,
                            p["cbd_charcoal"],
                            p["shop_warm"],
                            p["shop_counter"],
                            (p["knot_red"], p["sign_blue"], p["sign_green"], p["soho_white"]),
                        )

                nb = max(1, int(round((el - 1.2) / (5.5 if is_shed else 3.9))))
                win_w = min(2.2, (el - 1.0) / nb * 0.58)
                for kb in range(nb):
                    tc = (kb + 0.5) / nb
                    cx_w = x0 + (x1 - x0) * tc + 0.05 * nx
                    cy_w = y0 + (y1 - y0) * tc + 0.05 * ny
                    ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                    bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                    gm = gls_bank[(kb + i) % len(gls_bank)]
                    nfl = max(1, int((h - plinth_h - 0.60) // fl_h))
                    for fl in range(nfl):
                        wz0 = plinth_h + 0.45 + fl * fl_h
                        wz1 = min(h - 0.50, wz0 + fl_h * 0.58)
                        if wz1 > wz0 + 0.25:
                            scope.quad((ax, ay, wz0), (bx, by, wz0), (bx, by, wz1), (ax, ay, wz1), gm)
                            if detailed and style == "res_heyi_red_white" and (fl + kb) % 3 == 0:
                                scope.box((cx_w + 0.18 * nx, cy_w + 0.18 * ny, wz0 + 0.25), (0.72, 0.34, 0.48), p["ac_white"], local_yaw=eyaw)

    c = main_part.centroid
    mrr = orient(main_part.minimum_rotated_rectangle, sign=1.0)
    mc = list(mrr.exterior.coords)[:-1]
    if len(mc) >= 4 and h >= 22.0 and not is_shed:
        e0x, e0y = mc[1][0] - mc[0][0], mc[1][1] - mc[0][1]
        e1x, e1y = mc[2][0] - mc[1][0], mc[2][1] - mc[1][1]
        lw, ld = hypot(e0x, e0y), hypot(e1x, e1y)
        yaw = math.atan2(e0y, e0x)
        if lw < ld:
            lw, ld = ld, lw
            yaw = math.atan2(e1y, e1x)
        scope.box((c.x, c.y, h + 1.30), (min(13.0, lw * 0.38), min(9.5, ld * 0.38), 2.6), p["cbd_charcoal"] if is_curtain else trim_m, local_yaw=yaw)
        if detailed and nm and len(nm) <= 9 and any(k in nm for k in ("大厦", "中心", "广场", "购物", "春风里", "商贸")):
            scope.child((c.x, c.y, h - 2.0), yaw).text_3d(nm.split("(")[0].strip(), (0.0, -0.5 * ld - 0.18, 0.0), min(2.0, max(1.1, h * 0.025)), p["sign_gold"], max_width=lw * 0.75, depth=0.10)
