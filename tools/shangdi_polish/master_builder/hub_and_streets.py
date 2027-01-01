"""Layers 3 & 4 of Greater Shangdi — Qinghe HSR Tech Hub (`BeijingShangdi`) 5-Layer Reconstruction:
Continuous `2.3 x 3.2 km` GIS & Surveyed Road Network, Continuous G7 Jingxin Expressway Viaduct &
Line 13 / HSR Rail Corridor, PBR V2 + Non-Nanite Translucent Curtain-Glass Material Pipeline,
Streetview-Calibrated Corridor Streetscapes (Beijing White U-Arch Guardrails, Central Planted
Evergreen Medians, Shangdi 10th St Frost-Cloth Hedge Dividers, Markings, Signal Gantries, Blue
Directional Signs, Dual-Arm Streetlights with Red Lanterns, Winter Street Trees & Evergreen
Cypresses), and 100% Fenestrated ~800 Urban Fabric Buildings (`hub_and_streets.py`).
"""

from __future__ import annotations

import math
from math import cos, hypot, pi, radians, sin, tau
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette

from .bev_plan import MASTER_BOUNDS


def make_street_and_fabric_palette(ir: Any) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.72, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.8) -> int:
        return ir.mat(name, color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        # Roads, red bike lanes, permeable brick walks, granite sidewalks, plazas & parks
        "asphalt_main": m("市政·上地主干路沥青_asphalt_road", "#44484f", "asphalt", rough=0.80, tile_m=4.5),
        "asphalt_branch": m("市政·园区支路沥青_asphalt_road", "#4c5058", "asphalt", rough=0.82, tile_m=4.0),
        "bikelane_red": m("市政·信息路暗红非机动车道", "#723c36", "paint", rough=0.76, tile_m=3.2),
        "sidewalk_paver": m("市政·步道浅灰花岗岩方砖_sidewalk_paver", "#a6a29a", "square_pavers", rough=0.76, tile_m=1.8),
        "brick_walk": m("市政·上地红褐透水步道砖_brick", "#9b6b60", "brick", rough=0.78, tile_m=1.4),
        "plaza_granite": m("市政·清河西广场花岗岩_granite", "#b6b2aa", "granite_02", rough=0.60, tile_m=2.0),
        "curb_granite": m("市政·花岗岩路缘石_curb", "#908d86", "cast", rough=0.70, tile_m=1.6),
        "curb_yellow": m("市政·上地站禁停黄缘石_paint", "#dba628", "paint", rough=0.46, tile_m=1.6),
        "tactile_yellow": m("市政·黄色盲道砖_paint", "#d4a232", "paint", rough=0.62, tile_m=0.8),
        "subgrade": m("市政·全域基底封底_concrete", "#3f3d39", "concrete", rough=0.90, tile_m=8.0),
        "park_grass": m("景观·园区绿地草坪_grass", "#536d3e", "grass", rough=0.86, tile_m=4.5),
        "hedge_dark": m("景观·中央绿岛冬青绿篱_hedge0", "#2d4624", "leaf", rough=0.80),
        "wrap_green": m("景观·十街墨绿防寒布绿篱罩", "#204232", "plain", rough=0.76),
        # Viaducts, railways, guardrails, poles & signage
        "viaduct_conc": m("桥梁·京新高速高架箱梁_concrete", "#949590", "concrete", rough=0.76, tile_m=3.4),
        "viaduct_pier": m("桥梁·京新高速桥墩_concrete", "#838580", "concrete", rough=0.78, tile_m=3.0),
        "amber_barrier": m("桥梁·京新高速声屏障透光板_clear_glass", "#d4b04a", "clear_glass", rough=0.14, metal=0.10),
        "rail_ballast": m("铁路·京张城铁道砟_stone", "#666560", "stone", rough=0.88, tile_m=2.4),
        "rail_steel": m("铁路·钢轨接触网_alu", "#6c727a", "metal", rough=0.38, metal=0.70),
        "paint_white": m("市政·热熔白标线_paint_white", "#ece9e0", "paint", rough=0.42),
        "paint_yellow": m("市政·双黄中心线_paint_yellow", "#e2a82c", "paint", rough=0.44),
        "haz_yellow": m("市政·警示明黄_haz", "#eab422", "paint", rough=0.38),
        "bar_red": m("市政·灯笼禁令中国红_sign", "#cc2622", "paint", rough=0.34, emit=0.36),
        "guard_white": m("市政·京式U形白护栏", "#efeee8", "paint", rough=0.30, metal=0.16),
        "guard_foot": m("市政·护栏铸铁黑底座_alu", "#23262b", "metal", rough=0.56, metal=0.38),
        "pole_galv": m("市政·热镀锌银灰灯杆_alu", "#aeb4bc", "metal", rough=0.32, metal=0.70),
        "pole_dark": m("市政·信号跨路牌深灰杆_alu", "#333840", "metal", rough=0.40, metal=0.58),
        "pole_white": m("市政·白涂装灯杆监控杆", "#e7e8e3", "paint", rough=0.34, metal=0.18),
        "shelter_glass": m("市政·公交亭清玻_storefront_glass", "#96b6c0", "storefront_glass", rough=0.04, metal=0.08),
        "sign_blue": m("市政·交通指路蓝牌_sign", "#16509c", "paint", rough=0.32),
        "sign_green": m("市政·高速绿底指路牌_sign", "#186b44", "paint", rough=0.34),
        "sign_white": m("市政·反光白字_sign", "#faf9f4", "paint", rough=0.26, emit=0.22),
        "lamp_emit": m("照明·路灯暖白LED", "#fff2d8", "plain", rough=0.20, emit=2.4),
        # Foliage (`winter_street_tree` & `evergreen_cypress`)
        "bark": m("树木·国槐杨树深褐树皮_bark", "#564c41", "plain", rough=0.88),
        "bark_white": m("树木·冬季涂白树干_bark", "#e6e4dc", "paint", rough=0.78),
        "twig": m("树木·冬季细枝_twig", "#706355", "plain", rough=0.84),
        "pine0": m("树木·常绿雪松桧柏深绿_pine0", "#223824", "leaf", rough=0.78),
        "pine1": m("树木·常绿雪松桧柏翠绿_pine1", "#314f30", "leaf", rough=0.75),
        # Tier-2 & Tier-3 Architectural Fabric Materials (100% Fenestrated + Daytime Blinds!)
        "plinth_stone": m("街坊·首层花岗岩基座_stone", "#565960", "stone", rough=0.66, tile_m=2.2),
        "roof_dark": m("街坊·平屋面防水卷材_roof", "#484c52", "roof", rough=0.84, tile_m=4.0),
        "interior_blinds": [
            m("街坊·室内日间百叶浅暖灰_plaster", "#c7cdd3", "plaster", rough=0.72),
            m("街坊·室内日间百叶米白_plaster", "#d3ccc0", "plaster", rough=0.74),
            m("街坊·室内日间办公中蓝灰_plaster", "#8393a1", "plaster", rough=0.70),
        ],
        "cbd_alu": m("街坊·现代银灰铝板_alu", "#c8d0d8", "metal", rough=0.30, metal=0.58),
        "cbd_charcoal": m("街坊·深炭灰金属框_alu", "#38414c", "metal", rough=0.38, metal=0.50),
        "stone_warm": m("街坊·研发干挂暖米石材_stone", "#d4c7b3", "stone", rough=0.54, tile_m=2.4),
        "stone_tan": m("街坊·研发浅褐石材_stone", "#bdb098", "stone", rough=0.58, tile_m=2.4),
        "soho_white": m("街坊·科创纯白铝石板", "#efeee8", "paint", rough=0.34, metal=0.14),
        "res_beige": m("街坊·居住区暖米涂料_plaster", "#d9c9b2", "plaster", rough=0.74, tile_m=2.6),
        "res_beige_dk": m("街坊·居住区深米腰线_plaster", "#b4a288", "plaster", rough=0.76, tile_m=2.4),
        "res_pink": m("街坊·砖红研发住宅墙_brick", "#ab6052", "brick", rough=0.76, tile_m=1.5),
        "res_brown": m("街坊·褐石公寓墙_stone", "#704d42", "stone", rough=0.72, tile_m=2.2),
        "school_cream": m("街坊·校园浅米墙_plaster", "#ebe2ce", "plaster", rough=0.70, tile_m=2.4),
        "sign_gold": m("街坊·楼顶立体暖金字", "#eac25e", "paint", rough=0.28, metal=0.28, emit=0.48),
    }
    p["glass_silver"] = [
        m(f"街坊·银蓝幕墙玻_{i}_curtain_glass", c, "curtain_glass", rough=0.07 + 0.01 * i, metal=0.44)
        for i, c in enumerate(("#7298b3", "#84abc5", "#6388a2", "#96bad2"))
    ]
    p["glass_dark"] = [
        m(f"街坊·深蓝灰幕墙玻_{i}_curtain_glass", c, "curtain_glass", rough=0.08 + 0.01 * i, metal=0.42)
        for i, c in enumerate(("#455f74", "#536f85", "#394f61", "#617d93"))
    ]
    p["glass_apt"] = [
        m(f"街坊·住宅立体窗玻_{i}_curtain_glass", c, "curtain_glass", rough=0.10 + 0.01 * i, metal=0.30)
        for i, c in enumerate(("#4b5f6f", "#5a7081", "#3e4f5d", "#687f91"))
    ]
    cyc_pal = traffic_palette(ir, prefix="SD_CYC_")
    cyc_pal["yellow_bike"] = m("单车·美团黄", "#efb822", "paint", rough=0.28, metal=0.15)
    cyc_pal["cyan_bike"] = m("单车·青桔青", "#1fa69a", "paint", rough=0.28, metal=0.15)
    cyc_pal["blue_bike"] = m("单车·哈啰蓝", "#1d78d8", "paint", rough=0.28, metal=0.15)
    cyc_pal["scooter_dark"] = m("电驴·深灰车壳", "#282d34", "paint", rough=0.30, metal=0.22)
    cyc_pal["scooter_white"] = m("电驴·纯白车壳", "#e6e5df", "paint", rough=0.28, metal=0.16)
    p["cycle_pal"] = cyc_pal
    return p


# ============================================================================
# SURVEYED CORRIDOR POLYLINES (1:1 MATCH WITH CALIBRATED BAIDU PANOIDS)
# ============================================================================

INFO_WEST_LINE = LineString([
    (-13001.00, 13885.0),
    (-13055.055, 14000.0),
    (-13074.42, 14042.99),
    (-13163.61, 14242.13),
    (-13196.17, 14314.82),
    (-13257.95, 14453.40),
    (-13315.70, 14585.90),
    (-13435.30, 14843.50),
    (-13502.868, 15000.0),
    (-13521.23, 15040.72),
])

INFO_EAST_LINE = LineString([
    (-12979.00, 13828.0),
    (-12987.50, 13888.7),
    (-13035.745, 14000.0),
    (-13057.21, 14049.50),
    (-13133.56, 14219.77),
    (-13179.42, 14322.06),
    (-13241.66, 14460.00),
    (-13301.50, 14592.70),
    (-13425.50, 14859.50),
    (-13486.822, 15000.0),
    (-13506.72, 15047.40),
])

SDE_WEST_SB = LineString([
    (-13028.79, 14702.08),
    (-12991.54, 14626.31),
    (-12948.39, 14538.53),
    (-12911.06, 14464.01),
    (-12901.20, 14447.05),
    (-12891.94, 14431.15),
    (-12860.09, 14374.40),
    (-12826.10, 14310.84),
    (-12814.76, 14289.66),
    (-12765.29, 14205.76),
    (-12753.29, 14186.04),
    (-12703.96, 14105.20),
    (-12636.00, 13988.50),
])

SDE_EAST_NB = LineString([
    (-12621.00, 13988.50),
    (-12685.45, 14099.90),
    (-12739.11, 14184.29),
    (-12753.69, 14206.44),
    (-12786.23, 14261.20),
    (-12836.84, 14346.50),
    (-12863.56, 14397.21),
    (-12884.32, 14435.44),
    (-12892.87, 14450.30),
    (-12903.16, 14468.21),
    (-12955.83, 14570.18),
    (-13008.00, 14678.00),
])


def _x_at_y(line: LineString, wy: float) -> float:
    pts = list(line.coords)
    if pts[0][1] > pts[-1][1]:
        pts = list(reversed(pts))
    if wy <= pts[0][1]:
        return float(pts[0][0])
    if wy >= pts[-1][1]:
        return float(pts[-1][0])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        if lo <= wy <= hi:
            t = (wy - y0) / (y1 - y0) if abs(y1 - y0) > 1e-6 else 0.0
            return float(x0 + t * (x1 - x0))
    return float(pts[-1][0])


def _info_mid_x(wy: float) -> float:
    return 0.5 * (_x_at_y(INFO_WEST_LINE, wy) + _x_at_y(INFO_EAST_LINE, wy))


def _sde_mid_x(wy: float) -> float:
    return 0.5 * (_x_at_y(SDE_WEST_SB, wy) + _x_at_y(SDE_EAST_NB, wy))


# ============================================================================
# 1. CONTINUOUS 2.3x3.2km ROADS, SIDEWALKS, PARKS, G7 VIADUCT & HSR/L13 CORRIDOR
# ============================================================================

def build_continuous_ground_roads_and_viaducts(
    ir: Any,
    p: Dict[str, Any],
    roads: Sequence[Dict[str, Any]],
    railways: Sequence[Any],
    buildings: Sequence[Dict[str, Any]],
    clip_box: Any,
) -> s.Polygon:
    sc = ir.batch("shangdi_unified_roads_sidewalks_parks", category="core")
    x0, y0, x1, y1 = MASTER_BOUNDS
    pad = 50.0

    # Deep subgrade seal across full 2.3 x 3.2 km domain
    sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -1.60), (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad, 3.16), p["subgrade"])

    surface_bufs = []
    for r in roads:
        if not r.get("bridge"):
            surface_bufs.append(r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1))

    # Exact calibrated arterial & collector road envelopes matching all 44 Baidu streetviews
    sd10_line = LineString([(-14022.0, 15548.9), (-13866.44, 15596.41), (-13688.50, 15651.28), (-13493.12, 15708.51)])
    sd9_line = LineString([(-13937.2, 15221.6), (-13605.0, 15322.5), (-13495.0, 15356.0), (-13360.0, 15398.0), (-13100.0, 15527.0)])
    sd8_line = LineString([(-13660.0, 14979.4), (-13521.23, 15040.72), (-13371.05, 15108.61), (-13256.35, 15160.30)])
    sd7_line = LineString([(-13704.0, 14723.1), (-13435.3, 14843.5), (-13282.6, 14908.3), (-13152.4, 14947.9)])
    sd6_line = LineString([(-13590.8, 14462.1), (-13456.6, 14524.7), (-13308.0, 14589.5), (-13165.2, 14654.6), (-13024.6, 14714.1)])
    sd5_line = LineString([(-13467.0, 14191.6), (-13187.8, 14318.4), (-13045.19, 14383.07), (-12901.20, 14447.05)])
    sd4_line = LineString([(-13368.4, 13952.5), (-13220.9, 13995.3), (-13065.8, 14046.2), (-12919.99, 14107.93), (-12753.29, 14186.04)])
    sd3_line = LineString([(-13293.0, 13722.4), (-13030.5, 13804.2), (-12972.0, 13822.0), (-12776.0, 13881.0)])
    cy_line = LineString([(-13282.6, 14908.3), (-13045.19, 14383.07), (-12919.99, 14107.93), (-12848.0, 13965.0)])
    cyn_line = LineString([(-13630.0, 15669.0), (-13555.0, 15505.0), (-13497.0, 15357.0)])  # Stops cleanly at 9th St T-junction!
    hub_bus_loop = LineString([(-12896.5, 14453.5), (-12852.0, 14463.2), (-12798.0, 14475.5), (-12827.0, 14540.1), (-12852.2, 14590.4), (-12915.0, 14555.0)])

    # Rotated Shangdi East 2nd Rd (`上地东二路` at Line 13 Shangdi Station, heading 343.58°)
    rad_sd = radians(16.42)
    ca_sd, sa_sd = cos(rad_sd), sin(rad_sd)
    def _sd_w(lx: float, ly: float) -> Tuple[float, float]:
        return (-12205.6 + lx * ca_sd - ly * sa_sd, 13423.0 + lx * sa_sd + ly * ca_sd)
    sde2_line = LineString([_sd_w(0.0, -90.0), _sd_w(0.0, 275.0)])

    corridor_overrides = [
        (INFO_WEST_LINE, 8.2),
        (INFO_EAST_LINE, 8.2),
        # Unified Information Rd single wide corridor between 3rd St (`13818`) and 4th St (`13962`)
        (LineString([(-12972.0, 13820.0), (-13008.0, 13920.0), (-13026.0, 13962.0)]), 17.5),
        # Information Rd South V-Splay carriageways south of 3rd St (`H01-SJ-F` / `H01-SJ-R`)
        (LineString([(-12975.5, 13818.0), (-12973.5, 13758.0), (-12952.0, 13520.0), (-12835.0, 13025.0)]), 6.2),
        (LineString([(-12960.0, 13820.0), (-12942.3, 13768.0), (-12895.0, 13520.0), (-12760.0, 13025.0)]), 6.2),
        (SDE_WEST_SB, 7.2),
        (SDE_EAST_NB, 7.2),
        (LineString([(-12898.0, 14440.0), (-12753.5, 14195.0)]), 13.8),
        (sd10_line, 13.2),
        (sd9_line, 10.5),
        (sd8_line, 7.2),
        (sd7_line, 9.2),
        (sd6_line, 7.5),
        (sd5_line, 7.6),
        (sd4_line, 5.4),
        (sd3_line, 11.0),
        (cy_line, 5.6),
        (cyn_line, 6.8),
        (hub_bus_loop, 4.5),
        (sde2_line, 7.4),
    ]
    for ln, hw_ov in corridor_overrides:
        surface_bufs.append(ln.buffer(hw_ov, cap_style=1, join_style=1))

    # Carve out true landscaped median islands so curbs & hedges sit proudly above Z=0.0 asphalt!
    info_median_islands = []
    for my0, my1 in ((13960.8, 14034.0), (14056.5, 14303.0), (14333.0, 14575.0), (14603.5, 14835.0), (14876.0, 15032.0)):
        pts_w = [(_x_at_y(INFO_WEST_LINE, yy) + 5.35, yy) for yy in np.linspace(my0, my1, 8)]
        pts_e = [(_x_at_y(INFO_EAST_LINE, yy) - 5.35, yy) for yy in np.linspace(my1, my0, 8)]
        mp = Polygon(pts_w + pts_e).buffer(0)
        if my1 == 14575.0:
            # Recessed 6th St south U-turn pocket (`中央绿带鼻端内凹掉头湾`, `H02-LJ-F/R`!)
            mp = mp.difference(sbox(-13312.0, 14552.0, -13301.5, 14576.0))
        if not mp.is_empty and mp.area > 8.0:
            info_median_islands.append(mp)

    ne_3rd_tri_island = Polygon([(-12985.5, 13885.0), (-12961.5, 13836.0), (-12926.0, 13848.0)]).buffer(-1.2)
    south_3rd_v_garden = Polygon([
        (-12967.5, 13808.0), (-12961.5, 13810.0), (-12948.0, 13764.0),
        (-12904.0, 13530.0), (-12945.0, 13525.0), (-12967.2, 13756.0),
    ]).buffer(-0.8)
    hub_sep_island = Polygon([(-12881.5, 14434.5), (-12824.0, 14448.0), (-12820.0, 14456.5), (-12883.5, 14445.0)])

    all_median_cutouts = unary_union([*info_median_islands, ne_3rd_tri_island, south_3rd_v_garden, hub_sep_island])
    # Also ensure closed `融科融智` south curb of Shangdi 9th St (`H03-JJ-F`) has ZERO stray asphalt cut south of `N = 15342`
    rongke_closed_yard = Polygon([(-13585.0, 15220.0), (-13420.0, 15275.0), (-13432.0, 15338.0), (-13602.0, 15285.0)])

    road_union = (
        unary_union(surface_bufs)
        .intersection(clip_box)
        .difference(all_median_cutouts)
        .difference(rongke_closed_yard)
        .simplify(0.20, preserve_topology=True)
    )
    sc.paint_shapely(road_union, z=0.0, mat=p["asphalt_main"])

    # Raised urban block sidewalk/plaza base (`Z = 0.15 m`) with granite curb skirts
    sidewalk_blocks = clip_box.difference(road_union).simplify(0.24, preserve_topology=True)
    sc.paint_shapely(sidewalk_blocks, z=0.15, mat=p["sidewalk_paver"], skirt_z=0.0, skirt_mat=p["curb_granite"])

    # Red-brown permeable brick pedestrian ribbons (`透水红砖人行道`) along Shangdi 4th, 5th, 6th St, Chuangye Rd & Shangdi East Rd!
    brick_corridors = unary_union([
        sd4_line.buffer(9.0).difference(sd4_line.buffer(5.5)),
        sd5_line.buffer(11.4).difference(sd5_line.buffer(7.7)),
        sd6_line.buffer(11.2).difference(sd6_line.buffer(7.6)),
        cy_line.buffer(9.2).difference(cy_line.buffer(5.7)),
        SDE_WEST_SB.buffer(11.0).difference(SDE_WEST_SB.buffer(7.3)),
    ]).intersection(sidewalk_blocks).simplify(0.25, preserve_topology=True)
    sc.paint_shapely(brick_corridors, z=0.153, mat=p["brick_walk"])

    # Planted median islands & campus parks (`Z = 0.18 m` granite curb + clipped dark-green hedges / grass!)
    for mp in info_median_islands:
        sc.extrude_shapely(orient(mp, sign=1.0), 0.0, 0.18, wall_mat=p["curb_granite"], top_mat=p["curb_granite"])
        inner_h = mp.buffer(-0.38)
        if not inner_h.is_empty:
            sc.extrude_shapely(orient(inner_h, sign=1.0), 0.18, 0.86, wall_mat=p["hedge_dark"], top_mat=p["hedge_dark"])

    for g_isl in (ne_3rd_tri_island, south_3rd_v_garden):
        if not g_isl.is_empty:
            sc.extrude_shapely(orient(g_isl, sign=1.0), 0.0, 0.17, wall_mat=p["curb_granite"], top_mat=p["park_grass"])
            ring_h = g_isl.buffer(-0.8).difference(g_isl.buffer(-1.55))
            if not ring_h.is_empty:
                sc.paint_shapely(ring_h, z=0.68, mat=p["hedge_dark"], skirt_z=0.17, skirt_mat=p["hedge_dark"])

    bldg_keep = unary_union([b["poly"].buffer(2.5, join_style=2) for b in buildings]) if buildings else Polygon()
    park_zones = unary_union([
        sbox(-14200.0, 15240.0, -13970.0, 15690.0),
        sbox(-13730.0, 14330.0, -13550.0, 14515.0),
        sbox(-12560.0, 12900.0, -12180.0, 13080.0),
    ]).intersection(clip_box).difference(road_union.buffer(2.5)).difference(bldg_keep).simplify(0.35, preserve_topology=True)
    sc.paint_shapely(park_zones, z=0.156, mat=p["park_grass"])

    # ------------------------------------------------------------------
    # CONTINUOUS ELEVATED G7 JINGXIN EXPRESSWAY VIADUCT & BEIJING-ZHANGJIAKOU HSR / LINE 13 CORRIDOR
    # Seamlessly bridges south/north of the bespoke G7 Cable-Stayed Pylon (`N≈13565..13715`) & Qinghe Station Portal (`N≈14288..14458`)!
    # ------------------------------------------------------------------
    vd = ir.batch("shangdi_g7_viaduct_and_rail_corridor", category="core")
    hero_g7_skip = unary_union([
        sbox(-12310.0, 13565.0, -12170.0, 13715.0),  # Built 1:1 in Node 5 Cable-Stayed Bridge
        sbox(-12785.0, 14288.0, -12585.0, 14458.0),  # Built 1:1 in Node 4 Qinghe Station G7 Portal
    ])
    g7_spine = [
        (-11960.0, 12860.0, 8.2),
        (-12065.0, 13180.0, 9.6),
        (-12206.0, 13566.0, 12.1),
        (-12266.0, 13714.0, 12.1),
        (-12455.0, 14045.0, 8.4),
        (-12606.0, 14290.0, 6.72),
        (-12702.0, 14456.0, 6.72),
        (-12995.0, 14980.0, 7.6),
        (-13365.0, 15660.0, 8.2),
        (-13595.0, 16140.0, 8.2),
    ]
    for (xa, ya, za), (xb, yb, zb) in zip(g7_spine, g7_spine[1:]):
        mid_pt = Point(0.5 * (xa + xb), 0.5 * (ya + yb))
        if hero_g7_skip.contains(mid_pt):
            continue
        L = hypot(xb - xa, yb - ya)
        n_sub = max(1, int(round(L / 34.0)))
        nx, ny = -(yb - ya) / L, (xb - xa) / L
        for k in range(n_sub):
            t0, t1 = k / n_sub, (k + 1) / n_sub
            pa = (xa + (xb - xa) * t0, ya + (yb - ya) * t0, za + (zb - za) * t0)
            pb = (xa + (xb - xa) * t1, ya + (yb - ya) * t1, za + (zb - za) * t1)
            if hero_g7_skip.contains(Point(0.5 * (pa[0] + pb[0]), 0.5 * (pa[1] + pb[1]))):
                continue
            vd.beam(pa, pb, 16.5, 1.45, p["viaduct_conc"])
            for sgn in (-1.0, 1.0):
                ox_b, oy_b = nx * sgn * 8.1, ny * sgn * 8.1
                vd.beam((pa[0] + ox_b, pa[1] + oy_b, pa[2] + 0.95), (pb[0] + ox_b, pb[1] + oy_b, pb[2] + 0.95), 0.36, 0.85, p["viaduct_conc"])
                vd.beam((pa[0] + ox_b, pa[1] + oy_b, pa[2] + 1.85), (pb[0] + ox_b, pb[1] + oy_b, pb[2] + 1.85), 0.14, 1.05, p["amber_barrier"])
            if k > 0 and not road_union.contains(Point(pa[0], pa[1])):
                for sgn_p in (-4.2, 4.2):
                    px_p, py_p = pa[0] + nx * sgn_p, pa[1] + ny * sgn_p
                    vd.box((px_p, py_p, 0.5 * (pa[2] - 0.55)), (1.6, 1.6, max(1.0, pa[2] - 0.55)), p["viaduct_pier"])

    # Beijing-Zhangjiakou HSR & Metro Line 13 Parallel Ballast Track Corridor (`E` east of G7 Viaduct)
    rail_spine = [
        (-11995.0, 12860.0), (-12142.0, 13380.0), (-12195.0, 13545.0),
        (-12405.0, 13965.0), (-12625.0, 14375.0), (-12945.0, 14995.0),
        (-13318.0, 15675.0), (-13542.0, 16140.0),
    ]
    hero_rail_skip = sbox(-12740.0, 14250.0, -12530.0, 14510.0)
    for (xa, ya), (xb, yb) in zip(rail_spine, rail_spine[1:]):
        L = hypot(xb - xa, yb - ya)
        n_sub = max(1, int(round(L / 48.0)))
        nx, ny = -(yb - ya) / L, (xb - xa) / L
        for k in range(n_sub):
            t0, t1 = k / n_sub, (k + 1) / n_sub
            pa_xy = (xa + (xb - xa) * t0, ya + (yb - ya) * t0)
            pb_xy = (xa + (xb - xa) * t1, ya + (yb - ya) * t1)
            mx_r, my_r = 0.5 * (pa_xy[0] + pb_xy[0]), 0.5 * (pa_xy[1] + pb_xy[1])
            if hero_rail_skip.contains(Point(mx_r, my_r)) or road_union.contains(Point(mx_r, my_r)):
                continue
            vd.beam((pa_xy[0], pa_xy[1], 0.26), (pb_xy[0], pb_xy[1], 0.26), 14.0, 0.24, p["rail_ballast"])
            for tr_off in (-4.2, -2.8, 2.8, 4.2):
                vd.beam((pa_xy[0] + nx * tr_off, pa_xy[1] + ny * tr_off, 0.42), (pb_xy[0] + nx * tr_off, pb_xy[1] + ny * tr_off, 0.42), 0.10, 0.12, p["rail_steel"])

    return road_union


# ============================================================================
# 2. CORRIDOR STREETSCAPES: GUARDRAILS, FROST-CLOTH PLANTERS, SIGNS, LAMPS & TREES
# ============================================================================

def _beijing_arch_guardrail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], *, z0: float = 0.0, prominent_start_foot: bool = False, u_end_cap: bool = False) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 1.2:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    scope.box((cx, cy, z0 + 0.86), (L, 0.048, 0.048), p["guard_white"], local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.19), (L, 0.042, 0.042), p["guard_white"], local_yaw=yaw)
    n_posts = max(2, int(round(L / 1.45)))
    for i in range(n_posts + 1):
        t = i / n_posts
        px, py = p0[0] + dx * t, p0[1] + dy * t
        is_foot = prominent_start_foot and (i == 0)
        maj = is_foot or (i % 2 == 0)
        scope.box((px, py, z0 + 0.50), (0.085 if is_foot else (0.065 if maj else 0.032), 0.085 if is_foot else (0.065 if maj else 0.032), 0.92 if maj else 0.72), p["guard_white"], local_yaw=yaw)
        if maj:
            scope.box((px, py, z0 + (0.05 if is_foot else 0.035)), (0.36 if is_foot else 0.24, 0.48 if is_foot else 0.34, 0.10 if is_foot else 0.07), p["guard_foot"], local_yaw=yaw)
    if u_end_cap:
        ec = scope.child((p1[0], p1[1], z0), yaw)
        for sy_u in (-0.42, 0.42):
            ec.box((0.35, sy_u, 0.50), (0.72, 0.048, 0.76), p["guard_white"])
        ec.box((0.70, 0.0, 0.50), (0.05, 0.88, 0.76), p["guard_white"])


def _frost_cloth_hedge_divider(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any]) -> None:
    """Builds Shangdi 10th St & East 2nd Rd dark-green winter frost-cloth hedge boxes (`墨绿防寒布绿篱护栏`)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 2.2:
        return
    yaw = math.atan2(dy, dx)
    ux, uy = dx / L, dy / L
    s_cur = 0.0
    while s_cur + 2.4 <= L:
        cx = p0[0] + ux * (s_cur + 1.2)
        cy = p0[1] + uy * (s_cur + 1.2)
        scope.box((cx, cy, 0.12), (2.28, 0.66, 0.24), p["pole_dark"], local_yaw=yaw)
        scope.box((cx, cy, 0.58), (2.22, 0.62, 0.68), p["wrap_green"], local_yaw=yaw)
        s_cur += 2.52


def _street_lamp(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], *, double_arm: bool = False, h: float = 10.2, red_lanterns: bool = False, white_pole: bool = False) -> None:
    lp = scope.child((x, y, 0.08), yaw)
    pmat = p["pole_white"] if white_pole else p["pole_galv"]
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, h), 0.135, pmat, segments=10, r2=0.078)
    for idx_a, sgn in enumerate((-1.0, 1.0) if double_arm else (-1.0,)):
        zh = h - (0.0 if idx_a == 0 else 1.15)
        lp.beam((0.0, 0.0, zh - 0.35), (0.0, sgn * 2.35, zh + 0.38), 0.075, 0.075, pmat)
        lp.box((0.0, sgn * 2.50, zh + 0.35), (0.26, 0.58, 0.08), p["lamp_emit"])
    if red_lanterns:
        lp.beam((0.0, -0.85, 4.85), (0.0, 0.85, 4.85), 0.045, 0.045, p["haz_yellow"])
        for ly_l in (-0.65, 0.65):
            for dz_l in (0.0, -0.36, -0.72):
                lp.cylinder((0.0, ly_l, 4.65 + dz_l - 0.13), (0.0, ly_l, 4.65 + dz_l + 0.13), 0.16, p["bar_red"], segments=10)


def _blue_gantry_sign(scope: Any, x: float, y: float, yaw: float, top_txt: str, bot_txt: str, p: Dict[str, Any], *, dark_post: bool = False) -> None:
    gs = scope.child((x, y, 0.12), yaw)
    pm = p["pole_dark"] if dark_post else p["pole_galv"]
    gs.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.6), 0.18, pm, segments=10)
    gs.beam((0.0, 0.0, 5.95), (-5.5, 0.0, 5.95), 0.18, 0.48, pm)
    gs.box((-3.0, -0.14, 5.75), (4.6, 0.12, 2.35), p["sign_blue"])
    gs.text_3d(top_txt, (-3.0, -0.23, 6.30), 0.40, p["sign_white"], max_width=4.1, depth=0.03)
    gs.text_3d(bot_txt, (-3.0, -0.23, 5.28), 0.31, p["sign_white"], max_width=4.1, depth=0.025)


def _traffic_signal_gantry(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], *, arm_len: float = 7.6, road_name: str = "") -> None:
    sg = scope.child((x, y, 0.12), yaw)
    sg.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.50), 0.155, p["pole_galv"], segments=10, r2=0.125)
    sg.box((0.0, 0.0, 0.22), (0.46, 0.46, 0.44), p["curb_granite"])
    sg.beam((0.0, 0.0, 6.14), (-arm_len, 0.0, 6.20), 0.14, 0.20, p["pole_galv"])
    for hx in (-0.40 * arm_len, -0.78 * arm_len):
        sg.box((hx, -0.14, 6.14), (1.14, 0.22, 0.36), p["pole_dark"])
        sg.box((hx - 0.34, -0.26, 6.14), (0.22, 0.04, 0.22), p["bar_red"])
        sg.box((hx, -0.26, 6.14), (0.22, 0.04, 0.22), p["haz_yellow"])
        sg.box((hx + 0.34, -0.26, 6.14), (0.22, 0.04, 0.22), p["sign_green"])
    if road_name:
        sg.box((-1.95, -0.14, 5.55), (2.25, 0.08, 0.62), p["sign_blue"])
        sg.text_3d(road_name, (-1.95, -0.20, 5.56), 0.26, p["sign_white"], max_width=2.0, depth=0.02)


def _zebra_crosswalk(mk: Any, cx: float, cy: float, width_m: float, yaw_rad: float, p: Dict[str, Any], stripe_len: float = 3.8) -> None:
    zsc = mk.child((cx, cy, 0.008), yaw_rad)
    n_st = max(3, int(round(width_m / 1.08)))
    for k in range(n_st):
        ux = -0.5 * width_m + (k + 0.5) * (width_m / n_st)
        zsc.box((ux, 0.0, 0.0), (0.50, stripe_len, 0.005), p["paint_white"])


def _dashed_line(mk: Any, p0: Tuple[float, float], p1: Tuple[float, float], offsets: Sequence[float], p: Dict[str, Any], mat_key: str = "paint_white") -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 8.0:
        return
    yaw = math.atan2(dy, dx)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    for off in offsets:
        for sd in np.arange(4.0, L - 5.0, 9.0):
            mk.box((p0[0] + ux * (sd + 1.8) + nx * off, p0[1] + uy * (sd + 1.8) + ny * off, 0.007), (3.6, 0.14, 0.005), p[mat_key], local_yaw=yaw)


def _double_yellow(mk: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any]) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 3.0:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    nx, ny = -dy / L, dx / L
    for sgn in (-0.18, 0.18):
        mk.box((cx + nx * sgn, cy + ny * sgn, 0.007), (L, 0.13, 0.005), p["paint_yellow"], local_yaw=yaw)


def _compound_arrow(mk: Any, wx: float, wy: float, heading_deg: float, kind: str, p: Dict[str, Any]) -> None:
    yaw = 0.5 * pi - radians(heading_deg)
    sc = mk.child((wx, wy, 0.008), yaw)
    mat = p["paint_white"]
    if "straight" in kind:
        sc.box((-0.5, 0.0, 0.0), (2.8, 0.26, 0.005), mat)
        sc.poly3d(((0.9, -0.44, 0.003), (2.25, 0.0, 0.003), (0.9, 0.44, 0.003)), mat)
    elif "left" in kind or "right" in kind:
        sc.box((-0.8, 0.0, 0.0), (2.2, 0.26, 0.005), mat)
    if "left" in kind:
        sc.box((0.2, 0.52, 0.0), (0.36, 0.80, 0.005), mat)
        sc.poly3d(((-0.22, 0.90, 0.003), (0.20, 1.52, 0.003), (0.64, 0.90, 0.003)), mat)
    if "uturn" in kind:
        sc.box((-0.75, 0.55, 0.0), (0.32, 0.85, 0.005), mat)
        sc.poly3d(((-1.12, 0.92, 0.003), (-0.75, 1.45, 0.003), (-0.38, 0.92, 0.003)), mat)
    if "right" in kind:
        sc.box((0.2, -0.52, 0.0), (0.36, 0.80, 0.005), mat)
        sc.poly3d(((-0.22, -0.90, 0.003), (0.64, -0.90, 0.003), (0.20, -1.52, 0.003)), mat)


def build_hero_corridor_streetscapes(ir: Any, p: Dict[str, Any]) -> None:
    st = ir.batch("shangdi_hero_corridor_streetscapes", category="core")
    mk = ir.batch("shangdi_road_markings", category="core")
    cyc_pal = p["cycle_pal"]
    pine_mats = (p["pine0"], p["pine1"])

    # ------------------------------------------------------------------
    # A. INFORMATION RD (`信息路`, `N in [13650..15045]`):
    #    - Central White U-Arch Guardrail `13835.2 -> 13960.5` with closed U-end cap meeting planted median (`N01-SC-F/R`!)
    #    - South V-Splay White Guardrail & Bus Shelter (`H01-SJ-F` / `H01-SJ-R`)
    #    - Red Outer Non-Motorized Bike Bands + 6th St Compound Arrows + Festive Red-Lantern Streetlights + Winter Trees!
    # ------------------------------------------------------------------
    _beijing_arch_guardrail(
        st,
        (_info_mid_x(13835.2) + 1.8, 13835.2),
        (_info_mid_x(13960.2), 13960.2),
        p,
        u_end_cap=True,
    )
    _beijing_arch_guardrail(st, (-12969.2, 13808.0), (-12954.0, 13540.0), p)

    # South of 3rd St West Curb Stainless & Glass Bus Shelter (`信息路南站`)
    bs_s3 = st.child((-12981.2, 13756.0, 0.15), radians(-82.0))
    for sx_p in (-1.6, 1.6):
        bs_s3.cylinder((sx_p, 0.0, 0.0), (sx_p, 0.0, 2.55), 0.08, p["pole_galv"], segments=10)
    bs_s3.box((0.0, 0.0, 2.62), (3.8, 1.45, 0.10), p["pole_dark"])
    bs_s3.box((0.0, 0.25, 1.42), (3.1, 0.18, 1.65), p["sign_blue"])
    bs_s3.box((0.0, 0.14, 1.42), (2.85, 0.04, 1.45), p["shelter_glass"])

    # Outer Dark-Red Non-Motorized Bike Ribbons (`#723c36`) along Information Rd segments
    info_yaw = radians(113.8)
    for ny_seg0, ny_seg1 in ((13836.0, 14032.0), (14058.0, 14302.0), (14334.0, 14572.0), (14606.0, 14834.0), (14878.0, 15030.0)):
        ym = 0.5 * (ny_seg0 + ny_seg1)
        seg_l = (ny_seg1 - ny_seg0) / sin(info_yaw)
        xw_m = _x_at_y(INFO_WEST_LINE, ym)
        xe_m = _x_at_y(INFO_EAST_LINE, ym)
        st.box((xw_m - 6.6, ym, 0.003), (seg_l, 2.65, 0.004), p["bikelane_red"], local_yaw=info_yaw)
        st.box((xe_m + 6.6, ym, 0.003), (seg_l, 2.65, 0.004), p["bikelane_red"], local_yaw=info_yaw)
        _dashed_line(mk, (_x_at_y(INFO_WEST_LINE, ny_seg0), ny_seg0), (_x_at_y(INFO_WEST_LINE, ny_seg1), ny_seg1), (-1.75, 1.75), p)
        _dashed_line(mk, (_x_at_y(INFO_EAST_LINE, ny_seg0), ny_seg0), (_x_at_y(INFO_EAST_LINE, ny_seg1), ny_seg1), (-1.75, 1.75), p)

    # Shangdi 6th St South Approach 3-Lane Compound Arrows (`一左兼掉头 + 一直 + 一直右`, `H02-LJ-F/R`!)
    for ya_6 in (14536.0, 14555.5):
        xc_e6 = _x_at_y(INFO_EAST_LINE, ya_6)
        _compound_arrow(mk, xc_e6 - 3.3, ya_6, 336.5, "left_uturn", p)
        _compound_arrow(mk, xc_e6 + 0.1, ya_6, 336.5, "straight", p)
        _compound_arrow(mk, xc_e6 + 3.4, ya_6, 336.5, "straight_right", p)

    # Evergreen Cypresses inside Information Rd Central Median Islands + Streetlights (with Red Lanterns) + Winter Trees!
    for idx_im, ym_c in enumerate(list(range(13968, 14030, 11)) + list(range(14066, 14298, 16)) + list(range(14342, 14568, 16)) + list(range(14612, 14828, 18)) + list(range(14886, 15024, 18))):
        evergreen_cypress(st.child((_info_mid_x(float(ym_c)), float(ym_c), 0.20)), Random(1100 + idx_im), p["bark"], pine_mats, height=5.8, radius=1.35)

    hero_info_ys = (13880, 14075, 14285, 14655)
    for idx_it, ny_t in enumerate(range(13845, 15025, 15)):
        if any(lo <= ny_t <= hi for lo, hi in ((14030, 14062), (14300, 14338), (14570, 14608), (14832, 14878))):
            continue
        xw_c = _x_at_y(INFO_WEST_LINE, float(ny_t)) - 9.6
        xe_c = _x_at_y(INFO_EAST_LINE, float(ny_t)) + 9.6
        is_hero_t = (hero_info_ys[0] <= ny_t <= hero_info_ys[1]) or (hero_info_ys[2] <= ny_t <= hero_info_ys[3] and abs(ny_t - 14460) > 75)
        winter_street_tree(st.child((xw_c, float(ny_t), 0.15)), Random(1300 + idx_it), p["bark"], p["twig"], scale=0.98, fine_branches=is_hero_t, lime=p["bark_white"])
        winter_street_tree(st.child((xe_c, float(ny_t), 0.15)), Random(1500 + idx_it), p["bark"], p["twig"], scale=0.98, fine_branches=is_hero_t, lime=p["bark_white"])
        if idx_it % 2 == 0:
            _street_lamp(st, xw_c + 1.1, float(ny_t), radians(24.0), p, double_arm=False, h=9.8, red_lanterns=True)
            _street_lamp(st, xe_c - 1.1, float(ny_t), radians(-156.0), p, double_arm=False, h=9.8, red_lanterns=True, white_pole=(14025 <= ny_t <= 14075))

    _blue_gantry_sign(st, _x_at_y(INFO_EAST_LINE, 13946.0) + 8.8, 13946.0, radians(-156.0), "信息路", "上地四街  上地五街", p)
    _traffic_signal_gantry(st, -12954.5, 13836.5, radians(-156.0), p, arm_len=8.4, road_name="上地三街")
    _traffic_signal_gantry(st, _x_at_y(INFO_EAST_LINE, 14033.5) + 8.6, 14033.5, radians(-156.0), p, arm_len=7.8, road_name="上地四街")
    _traffic_signal_gantry(st, -13169.5, 14338.2, radians(-156.0), p, arm_len=7.8, road_name="上地五街")
    _traffic_signal_gantry(st, _x_at_y(INFO_EAST_LINE, 14572.0) + 8.8, 14572.0, radians(-156.0), p, arm_len=8.0, road_name="上地六街")

    # ------------------------------------------------------------------
    # B. SHANGDI 4TH ST, 5TH ST & CHUANGYE RD (`H02-CX-F/R`, `H02-TC-F/R`, `H06-CY-F/R`, `SD_03`, `N02-GL-F/R`)
    # ------------------------------------------------------------------
    # 4th St Parallel Curbside White Parking Stalls + Yellow No-Parking Hatch Box at South Tech Complex Gate + Overhead Blue Sign!
    sd4_yaw = math.atan2(14107.93 - 14049.50, -12919.99 - (-13057.21))
    s4_mk = mk.child((-13057.21, 14049.50, 0.007), sd4_yaw)
    for ds_4 in range(18, 118, 6):
        # North curb parallel parking stalls (`H02-CX-F/R`, `H02-TC-R`!)
        s4_mk.box((float(ds_4 + 3), 3.95, 0.0), (5.8, 0.12, 0.005), p["paint_white"])
        s4_mk.box((float(ds_4), 3.00, 0.0), (0.12, 1.95, 0.005), p["paint_white"])
        s4_mk.box((float(ds_4 + 3), 2.05, 0.0), (5.8, 0.12, 0.005), p["paint_white"])
        # South curb parallel parking stalls, interrupted at `ds_4 in [28..44]` by yellow hatch box (`H02-TC-F/R`!)
        if not (28 <= ds_4 <= 44):
            s4_mk.box((float(ds_4 + 3), -3.95, 0.0), (5.8, 0.12, 0.005), p["paint_white"])
            s4_mk.box((float(ds_4), -3.00, 0.0), (0.12, 1.95, 0.005), p["paint_white"])
            s4_mk.box((float(ds_4 + 3), -2.05, 0.0), (5.8, 0.12, 0.005), p["paint_white"])
    # Yellow hatched no-parking box in front of `上地科技综合楼` gate (`d = 29..42`)
    for ys_y in (-4.1, -2.0):
        s4_mk.box((35.5, ys_y, 0.001), (12.4, 0.14, 0.005), p["paint_yellow"])
    s4_mk.beam((29.5, -4.05, 0.001), (41.5, -2.05, 0.001), 0.13, 0.005, p["paint_yellow"])
    s4_mk.beam((29.5, -2.05, 0.001), (41.5, -4.05, 0.001), 0.13, 0.005, p["paint_yellow"])

    # Overhead Dark-Grey Cantilever Blue Sign on 4th St North Sidewalk (`H02-CX-F/R`, `H02-TC-R`!)
    _blue_gantry_sign(st, -12982.5, 14087.2, sd4_yaw - pi * 0.5, "上地四街", "← 信息路     创业路 →", p, dark_post=True)

    # 4th St x Chuangye Rd NE Red-Circle No-Entry Sign (`禁止驶入`) & NW Blue One-Way Sign (`H06-CY-F/R`!)
    ne_no = st.child((-12915.2, 14121.0, 0.15), radians(-66.0))
    ne_no.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.75), 0.048, p["pole_galv"], segments=8)
    ne_no.cylinder((0.0, -0.04, 2.55), (0.0, -0.08, 2.55), 0.34, p["bar_red"], segments=16)
    ne_no.box((0.0, -0.09, 2.55), (0.46, 0.02, 0.12), p["sign_white"])
    nw_ow = st.child((-12933.5, 14111.5, 0.15), sd4_yaw)
    nw_ow.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.65), 0.048, p["pole_galv"], segments=8)
    nw_ow.box((0.0, -0.05, 2.48), (0.85, 0.06, 0.42), p["sign_blue"])
    nw_ow.text_3d("← 单行", (0.0, -0.10, 2.48), 0.18, p["sign_white"], max_width=0.75, depth=0.015)

    for idx_4t, d4_t in enumerate(range(14, 126, 13)):
        for sgn_4 in (-6.8, 6.8):
            if sgn_4 < 0 and 28 <= d4_t <= 42:
                continue
            tx4 = -13057.21 + cos(sd4_yaw) * d4_t - sin(sd4_yaw) * sgn_4
            ty4 = 14049.50 + sin(sd4_yaw) * d4_t + cos(sd4_yaw) * sgn_4
            winter_street_tree(st.child((tx4, ty4, 0.15)), Random(2100 + idx_4t * 2 + int(sgn_4 > 0)), p["bark"], p["twig"], scale=0.92, fine_branches=True)
            if sgn_4 < 0:
                st.cylinder((tx4, ty4, 0.65), (tx4, ty4, 0.98), 0.18, p["haz_yellow"], segments=8)

    # Shangdi 5th St Curbside White Parking Stalls (interrupted at Gaoli 2000 Gate `d in [46..64]`, `N02-GL-F/R`!) + Trees
    sd5_yaw = math.atan2(14383.07 - 14322.06, -13045.19 - (-13179.42))
    s5_mk = mk.child((-13179.42, 14322.06, 0.007), sd5_yaw)
    _dashed_line(mk, (-13175.0, 14324.0), (-13048.0, 14381.8), (0.0,), p)
    for ds_5 in range(18, 126, 6):
        if not (45 <= ds_5 <= 70):
            s5_mk.box((float(ds_5 + 3), 5.65, 0.0), (5.8, 0.12, 0.005), p["paint_white"])
            s5_mk.box((float(ds_5), 4.65, 0.0), (0.12, 2.0, 0.005), p["paint_white"])
            s5_mk.box((float(ds_5 + 3), 3.65, 0.0), (5.8, 0.12, 0.005), p["paint_white"])
    # Yellow hatched zone immediately east of Gaoli 2000 driveway (`d = 64..72`, `N02-GL-R`!)
    s5_mk.box((68.0, 5.65, 0.001), (8.2, 0.13, 0.005), p["paint_yellow"])
    s5_mk.box((68.0, 3.65, 0.001), (8.2, 0.13, 0.005), p["paint_yellow"])
    s5_mk.beam((64.0, 5.60, 0.001), (72.0, 3.70, 0.001), 0.12, 0.005, p["paint_yellow"])
    s5_mk.beam((64.0, 3.70, 0.001), (72.0, 5.60, 0.001), 0.12, 0.005, p["paint_yellow"])
    _blue_gantry_sign(st, -13148.5, 14344.8, sd5_yaw - pi * 0.5, "上地五街", "信息路       创业路", p)

    for idx_5t, d5_t in enumerate(range(14, 134, 12)):
        for sgn_5 in (-8.2, 8.2):
            if sgn_5 > 0 and 45 <= d5_t <= 66:
                continue
            tx5 = -13179.42 + cos(sd5_yaw) * d5_t - sin(sd5_yaw) * sgn_5
            ty5 = 14322.06 + sin(sd5_yaw) * d5_t + cos(sd5_yaw) * sgn_5
            winter_street_tree(st.child((tx5, ty5, 0.15)), Random(2300 + idx_5t * 2 + int(sgn_5 > 0)), p["bark"], p["twig"], scale=0.96, fine_branches=True, lime=p["bark_white"])
        if idx_5t % 2 == 0:
            lx5 = -13179.42 + cos(sd5_yaw) * d5_t - sin(sd5_yaw) * 7.6
            ly5 = 14322.06 + sin(sd5_yaw) * d5_t + cos(sd5_yaw) * 7.6
            _street_lamp(st, lx5, ly5, sd5_yaw, p, double_arm=False, h=9.4)

    # Chuangye Rd (`创业路`, `N in [13980..14900]`) trees & lamps
    _dashed_line(mk, (-13044.0, 14380.0), (-12922.0, 14114.0), (-1.6, 1.6), p)
    for idx_cy, t_cy in enumerate(np.linspace(0.05, 0.95, 22)):
        cx_y = -13045.19 + (-12919.99 - (-13045.19)) * float(t_cy)
        cy_y = 14383.07 + (14107.93 - 14383.07) * float(t_cy)
        winter_street_tree(st.child((cx_y + 7.2, cy_y + 3.2, 0.15)), Random(2500 + idx_cy), p["bark"], p["twig"], scale=0.94, fine_branches=(t_cy > 0.72))
        winter_street_tree(st.child((cx_y - 7.2, cy_y - 3.2, 0.15)), Random(2550 + idx_cy), p["bark"], p["twig"], scale=0.94, fine_branches=(t_cy > 0.72))

    # ------------------------------------------------------------------
    # C. SHANGDI 10TH ST (`辉煌国际广场`) & SHANGDI 9TH ST T-JUNCTION (`SD_02`, `H03-SJ-F/R`, `H03-JJ-F/R`)
    # ------------------------------------------------------------------
    sd10_yaw = math.atan2(15651.28 - 15596.41, -13688.50 - (-13866.44))
    _double_yellow(mk, (-13910.0, 15583.0), (-13550.0, 15693.8), p)
    _dashed_line(mk, (-13910.0, 15583.0), (-13550.0, 15693.8), (-3.5, 3.5), p)

    def _pt10(s_u: float, v_l: float) -> Tuple[float, float]:
        return (-13866.44 + cos(sd10_yaw) * s_u - sin(sd10_yaw) * v_l, 15596.41 + sin(sd10_yaw) * s_u + cos(sd10_yaw) * v_l)

    # Signature Dark-Green Winter Frost-Cloth Hedge Dividers (`墨绿防寒布绿篱护栏`) breaking cleanly at South Gate 1 Crosswalk (`s in [57..77]`)!
    _frost_cloth_hedge_divider(st, _pt10(-30.0, 7.3), _pt10(56.5, 7.3), p)
    _frost_cloth_hedge_divider(st, _pt10(77.5, 7.3), _pt10(245.0, 7.3), p)
    _frost_cloth_hedge_divider(st, _pt10(-30.0, -7.3), _pt10(56.5, -7.3), p)
    _frost_cloth_hedge_divider(st, _pt10(77.5, -7.3), _pt10(245.0, -7.3), p)

    # South Gate 1 Zebra Crosswalk across Shangdi 10th St (`s = 61.5`, `H03-SJ-F/R`!)
    zx10, zy10 = _pt10(61.5, 0.0)
    _zebra_crosswalk(mk, zx10, zy10, 21.0, sd10_yaw + pi * 0.5, p, stripe_len=4.0)
    _blue_gantry_sign(st, *_pt10(138.0, -11.2), sd10_yaw - pi * 0.5, "上地十街", "上地东路   京新高速 G7", p)

    for idx_10t, s10_t in enumerate(range(-24, 240, 13)):
        if 56 <= s10_t <= 78:
            continue
        winter_street_tree(st.child((*_pt10(float(s10_t), 12.6), 0.15)), Random(3100 + idx_10t), p["bark"], p["twig"], scale=1.00, fine_branches=(-10 <= s10_t <= 185), lime=p["bark_white"])
        winter_street_tree(st.child((*_pt10(float(s10_t), -12.6), 0.15)), Random(3200 + idx_10t), p["bark"], p["twig"], scale=0.98, fine_branches=(-10 <= s10_t <= 185), lime=p["bark_white"])
        if idx_10t % 2 == 0:
            _street_lamp(st, *_pt10(float(s10_t), 11.4), sd10_yaw, p, double_arm=False, h=10.2)
            _street_lamp(st, *_pt10(float(s10_t), -11.4), sd10_yaw + pi, p, double_arm=False, h=10.2)

    # Shangdi 9th St x Chuangye North Rd T-Junction (`H03-JJ-F/R`, `(-13495, 15356)`):
    # Central white guardrail breaking at T-junction + 3 zebra crosswalks + south conifer belt + NE blue shared bikes!
    sd9_yaw = math.atan2(15398.0 - 15322.5, -13360.0 - (-13605.0))
    _beijing_arch_guardrail(st, (-13615.0, 15319.4), (-13514.0, 15350.2), p)
    _beijing_arch_guardrail(st, (-13478.0, 15361.2), (-13375.0, 15393.0), p)
    _zebra_crosswalk(mk, -13511.0, 15351.2, 16.5, sd9_yaw + pi * 0.5, p)
    _zebra_crosswalk(mk, -13481.0, 15360.3, 16.5, sd9_yaw + pi * 0.5, p)
    _zebra_crosswalk(mk, -13498.5, 15367.5, 12.0, sd9_yaw, p)

    # NW Vertical 3-Lamp Signal Pole & NE Utility-Box Lamp Pole (`H03-JJ-F/R`!)
    nw9_sig = st.child((-13515.5, 15362.5, 0.15), sd9_yaw)
    nw9_sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.45), 0.10, p["pole_dark"], segments=8)
    nw9_sig.box((0.0, -0.14, 3.85), (0.34, 0.24, 1.05), p["pole_dark"])
    nw9_sig.box((0.0, -0.27, 4.15), (0.20, 0.04, 0.20), p["bar_red"])
    nw9_sig.box((0.0, -0.27, 3.85), (0.20, 0.04, 0.20), p["haz_yellow"])
    nw9_sig.box((0.0, -0.27, 3.55), (0.20, 0.04, 0.20), p["sign_green"])
    _street_lamp(st, -13482.5, 15371.2, sd9_yaw, p, double_arm=False, h=9.6)
    st.box((-13481.6, 15371.8, 0.85), (0.68, 0.42, 1.35), p["pole_galv"], local_yaw=sd9_yaw)

    for bi_9 in range(10):
        bx_9 = -13479.5 + bi_9 * 0.95 * cos(sd9_yaw)
        by_9 = 15370.2 + bi_9 * 0.95 * sin(sd9_yaw)
        shared_cycle(st.child((bx_9, by_9, 0.15), sd9_yaw + pi * 0.5), cyc_pal, cyc_pal["blue_bike"])

    for idx_9p, x9_p in enumerate(range(-13575, -13415, 10)):
        y9_p = 15356.0 + (x9_p - (-13495.0)) * math.tan(sd9_yaw) - 15.8
        evergreen_cypress(st.child((float(x9_p), y9_p, 0.16)), Random(3400 + idx_9p), p["bark"], pine_mats, height=7.8, radius=1.60)
        if idx_9p % 2 == 0:
            winter_street_tree(st.child((float(x9_p), y9_p + 3.2, 0.15)), Random(3450 + idx_9p), p["bark"], p["twig"], scale=1.02, fine_branches=True)

    # ------------------------------------------------------------------
    # D. SHANGDI EAST RD (`上地东路` — QINGHE WEST SQUARE & NORTH HUB, `H06-QH`, `H06-GJ`, `H06-ZY`, `H06-SN`)
    # ------------------------------------------------------------------
    # Central Double-Yellow Line + White U-Arch Guardrail with Prominent Cast-Iron South Base (`栏脚`, `H06-ZY-F/R`!)
    for idx_sg, (ya_g, yb_g) in enumerate(((14203.4, 14273.5), (14289.5, 14432.5))):
        p_s = (_sde_mid_x(ya_g), ya_g)
        p_n = (_sde_mid_x(yb_g), yb_g)
        _double_yellow(mk, p_s, p_n, p)
        _beijing_arch_guardrail(st, p_s, p_n, p, prominent_start_foot=(idx_sg == 0))

    # 3 Southbound Motor Lanes + Outer West Bike Lane + Yellow `礼让行人` Stencils (`H06-ZY-F/R`!)
    sde_yaw = math.atan2(14205.76 - 14431.15, -12765.29 - (-12891.94))
    _dashed_line(mk, (_x_at_y(SDE_WEST_SB, 14430.0), 14430.0), (_x_at_y(SDE_WEST_SB, 14205.0), 14205.0), (-1.9, 1.3), p)
    _dashed_line(mk, (_x_at_y(SDE_EAST_NB, 14205.0), 14205.0), (_x_at_y(SDE_EAST_NB, 14430.0), 14430.0), (-2.2, 2.2), p)
    # Continuous solid white bike-lane line on west side of Shangdi East Rd
    mk.beam((_x_at_y(SDE_WEST_SB, 14428.0) - 4.4, 14428.0, 0.006), (_x_at_y(SDE_WEST_SB, 14204.0) - 4.4, 14204.0, 0.006), 0.14, 0.005, p["paint_white"])

    _zebra_crosswalk(mk, _sde_mid_x(14197.5), 14197.5, 22.0, sde_yaw + pi * 0.5, p)
    _zebra_crosswalk(mk, _sde_mid_x(14281.5), 14281.5, 22.0, sde_yaw + pi * 0.5, p)
    _zebra_crosswalk(mk, -12881.2, 14456.8, 8.6, radians(14.0), p)
    _zebra_crosswalk(mk, -12904.0, 14462.5, 21.0, sde_yaw + pi * 0.5, p)

    lr_sc = mk.child((_x_at_y(SDE_WEST_SB, 14203.2), 14203.2, 0.008), sde_yaw)
    for vy_lr in (-2.6, 0.4, 3.2):
        lr_sc.text_3d("礼让行人", (-1.4, vy_lr, 0.0), 0.44, p["paint_yellow"], local_yaw=pi * 0.5, max_width=2.5, depth=0.004)

    # Northbound `公交专用 17-19` Yellow Bus-Lane Markings north of 5th St (`H06-SN-R`!)
    _dashed_line(mk, (_x_at_y(SDE_EAST_NB, 14470.0), 14470.0), (_x_at_y(SDE_EAST_NB, 14660.0), 14660.0), (-0.2,), p, mat_key="paint_yellow")
    bus_sc = mk.child((_x_at_y(SDE_EAST_NB, 14502.0) - 1.6, 14502.0, 0.008), sde_yaw + pi)
    bus_sc.text_3d("公交专用", (0.0, 0.0, 0.0), 0.70, p["paint_yellow"], local_yaw=pi * 0.5, max_width=2.6, depth=0.004)
    bus_sc.text_3d("17-19", (-2.6, 0.0, 0.0), 0.62, p["paint_white"], local_yaw=pi * 0.5, max_width=2.3, depth=0.004)

    for idx_se, ny_se in enumerate(range(14198, 14625, 22)):
        xe_lp = _x_at_y(SDE_EAST_NB, float(ny_se)) + 7.6
        xw_lp = _x_at_y(SDE_WEST_SB, float(ny_se)) - 8.2
        _street_lamp(st, xe_lp, float(ny_se), sde_yaw + pi * 0.5, p, double_arm=True, h=11.0, red_lanterns=(ny_se <= 14440))
        winter_street_tree(st.child((xw_lp, float(ny_se), 0.15)), Random(4100 + idx_se), p["bark"], p["twig"], scale=0.98, fine_branches=(14195 <= ny_se <= 14510))
    _traffic_signal_gantry(st, _x_at_y(SDE_EAST_NB, 14201.5) + 7.4, 14201.5, sde_yaw + pi * 0.5, p, arm_len=8.2, road_name="上地东路")

    # ------------------------------------------------------------------
    # E. SHANGDI EAST 2ND RD (`上地东二路` — LINE 13 SHANGDI STATION, `SD_04`, `SD_detail_01`, `A08-F/R/D`)
    # ------------------------------------------------------------------
    sde2 = st.child((-12205.6, 13423.0, 0.0), radians(16.42))
    mke2 = mk.child((-12205.6, 13423.0, 0.0), radians(16.42))

    # Double-Yellow Centerline, Exit A Zebra Crosswalk, Golden-Yellow Station Curb & Herringbone Scooter Stalls!
    for sgn_dy in (-0.16, 0.16):
        mke2.box((sgn_dy, 95.0, 0.007), (0.12, 310.0, 0.005), p["paint_yellow"])
    for ky_z in range(-5, 6):
        mke2.box((ky_z * 1.15, 18.8, 0.008), (0.52, 3.6, 0.005), p["paint_white"])
    # Golden-yellow painted station curb (`x = 7.42, y in [-38..+52]`, `A08-D`, `A08-R`, `SD_04_facade`!)
    sde2.box((7.42, 7.0, 0.09), (0.28, 92.0, 0.18), p["curb_yellow"])
    # White comb/herringbone scooter parking stall lines (`x in [4.5..7.2], y in [5..62]`) + bicycle stencil
    mke2.box((4.42, 26.0, 0.007), (0.12, 86.0, 0.005), p["paint_white"])
    for ys_c in np.arange(5.5, 58.0, 1.85):
        if 16.5 <= ys_c <= 21.2:
            continue
        mke2.beam((4.48, float(ys_c), 0.007), (7.25, float(ys_c) + 0.75, 0.007), 0.09, 0.004, p["paint_white"])

    # White bicycle pavement stencil (`(+5.8, -1.6)`, `SD_04_facade` bottom-right!)
    for wy_b in (-2.04, -1.16):
        for ki_b in range(10):
            a0, a1 = ki_b * tau / 10, (ki_b + 1) * tau / 10
            mke2.beam((5.85 + 0.28 * cos(a0), wy_b + 0.28 * sin(a0), 0.008), (5.85 + 0.28 * cos(a1), wy_b + 0.28 * sin(a1), 0.008), 0.055, 0.004, p["paint_white"])
    mke2.box((5.72, -0.45, 0.008), (0.12, 0.95, 0.004), p["paint_white"])

    # Hero Solar-Panel Streetlight (`(+7.55, +4.2)`), Yellow Warning Triangle Sign (`(+7.62, +5.4)`), & White CCTV Dome Pole (`(+7.60, +0.2)`)!
    _street_lamp(sde2, 7.55, 4.20, pi * 0.5, p, double_arm=False, h=8.8)
    sde2.box((7.42, 4.18, 3.35), (0.24, 0.28, 0.36), p["pole_galv"])
    sde2.beam((7.18, 4.06, 3.68), (7.52, 4.26, 3.98), 0.50, 0.04, p["pole_dark"])
    sde2.cylinder((7.62, 5.45, 0.15), (7.62, 5.45, 2.52), 0.035, p["pole_galv"], segments=8)
    sde2.poly3d(((7.58, 5.45, 2.78), (7.40, 5.18, 2.22), (7.76, 5.72, 2.22)), p["haz_yellow"])
    sde2.cylinder((7.60, 0.20, 0.15), (7.60, 0.20, 5.18), 0.09, p["pole_white"], segments=10, r2=0.065)
    sde2.box((7.66, 0.16, 3.25), (0.22, 0.34, 0.56), p["pole_white"])
    sde2.cylinder((7.82, -0.24, 5.02), (7.82, -0.24, 5.24), 0.13, p["pole_white"], segments=12)

    for yl_e2 in (-24.0, 32.0, 62.0, 94.0, 128.0, 162.0, 196.0):
        _street_lamp(sde2, 7.55, yl_e2, pi * 0.5, p, double_arm=False, h=8.8)
        _street_lamp(sde2, -7.55, yl_e2 + 14.0, -pi * 0.5, p, double_arm=False, h=8.8)

    # West Curb Dark-Green Frost-Cloth Hedge Divider Boxes (`SD_04_axis` left!)
    _frost_cloth_hedge_divider(sde2, (-7.15, -38.0), (-7.15, 195.0), p)

    # Dense Curbside Commuter Scooter & Shared-Bike Hub (`x in [5.6..6.4], y in [6.5..58.0]`, leaving Exit A `16.4..20.8` open!)
    rng_sc = Random(80108)
    sc_cols = (cyc_pal["scooter_white"], cyc_pal["scooter_dark"], cyc_pal["blue_bike"], cyc_pal["yellow_bike"], cyc_pal["cyan_bike"])
    for i_sc in range(44):
        y_sc = 6.4 + i_sc * 1.18
        if 8.5 < y_sc < 10.1 or 16.3 < y_sc < 20.9:
            continue
        shared_cycle(
            sde2.child((5.98 + rng_sc.uniform(-0.08, 0.08), y_sc, 0.01), 0.42 + (pi if i_sc % 5 == 3 else 0.0)),
            cyc_pal,
            sc_cols[i_sc % len(sc_cols)],
            electric=(i_sc % 4 != 2),
        )

    # Winter Street Trees with Yellow/Dark Painted Trunk Bands (`SD_04_axis` & `SD_04_facade`!)
    winter_street_tree(sde2.child((9.62, 7.42, 0.15), 0.0), Random(5100), p["bark"], p["twig"], scale=1.20, fine_branches=True)
    for idx_e2, y_tr in enumerate((28.5, 39.0, 49.5, 60.5, 72.0, 84.0, 96.5, 109.5, 123.0, 138.0, 154.0)):
        winter_street_tree(sde2.child((9.18, y_tr, 0.15), 0.0), Random(5110 + idx_e2), p["bark"], p["twig"], scale=1.02 if y_tr < 52 else 0.88, fine_branches=(y_tr < 75))
        if y_tr < 55:
            sde2.cylinder((9.18, y_tr, 0.65), (9.18, y_tr, 0.95), 0.18, p["haz_yellow"], segments=8)
    for idx_w2 in range(18):
        yw_tr = -24.0 + 11.0 * idx_w2
        winter_street_tree(sde2.child((-7.90, yw_tr, 0.15), 0.0), Random(5200 + idx_w2), p["bark"], p["twig"], scale=1.00, fine_branches=(idx_w2 < 12))
        sde2.cylinder((-7.90, yw_tr, 0.65), (-7.90, yw_tr, 0.95), 0.18, p["haz_yellow"], segments=8)

    # ------------------------------------------------------------------
    # F. PERIPHERAL ARTERIAL TREES & CAMPUS GROVES (SHANGDI WEST RD, 3RD/6TH/7TH/8TH ST & SOFTWARE PARK)
    # ------------------------------------------------------------------
    # Shangdi 3rd St, 6th St, 7th St, 8th St & Shangdi West Rd winter trees & evergreens for rich BEV & horizon depth
    for idx_p3, tx_3 in enumerate(range(-13270, -12785, 22)):
        if -12995 <= tx_3 <= -12945:
            continue
        ty_3 = 13804.0 + (tx_3 - (-13030.5)) * 0.31
        winter_street_tree(st.child((float(tx_3), ty_3 + 13.5, 0.15)), Random(6100 + idx_p3), p["bark"], p["twig"], scale=0.96, fine_branches=(-13060 <= tx_3 <= -12890), lime=p["bark_white"])
        winter_street_tree(st.child((float(tx_3), ty_3 - 13.5, 0.15)), Random(6150 + idx_p3), p["bark"], p["twig"], scale=0.96, fine_branches=(-13060 <= tx_3 <= -12890), lime=p["bark_white"])

    for idx_p6, tx_6 in enumerate(range(-13560, -13040, 20)):
        if -13328 <= tx_6 <= -13288:
            continue
        ty_6 = 14589.5 + (tx_6 - (-13308.0)) * 0.44
        winter_street_tree(st.child((float(tx_6), ty_6 + 9.6, 0.15)), Random(6200 + idx_p6), p["bark"], p["twig"], scale=0.94, fine_branches=(-13390 <= tx_6 <= -13230), lime=p["bark_white"])
        winter_street_tree(st.child((float(tx_6), ty_6 - 9.6, 0.15)), Random(6250 + idx_p6), p["bark"], p["twig"], scale=0.94, fine_branches=(-13390 <= tx_6 <= -13230), lime=p["bark_white"])

    for idx_sw, ny_sw in enumerate(range(13100, 15550, 48)):
        xw_sw = -13280.0 - (ny_sw - 13700.0) * 0.39
        if MASTER_BOUNDS[0] + 20 <= xw_sw <= MASTER_BOUNDS[2] - 20:
            winter_street_tree(st.child((xw_sw - 14.0, float(ny_sw), 0.15)), Random(6400 + idx_sw), p["bark"], p["twig"], scale=1.00, fine_branches=False, lime=p["bark_white"])
            winter_street_tree(st.child((xw_sw + 14.0, float(ny_sw), 0.15)), Random(6500 + idx_sw), p["bark"], p["twig"], scale=1.00, fine_branches=False, lime=p["bark_white"])

    grove_seeds = [
        (-12952.0, 13772.0), (-12946.0, 13740.0), (-12942.0, 13708.0), (-12936.0, 13672.0),
        (-14060.0, 15340.0), (-14030.0, 15460.0), (-14080.0, 15560.0), (-13640.0, 14420.0),
        (-13610.0, 14380.0), (-12795.0, 14345.0), (-12775.0, 14295.0), (-12825.0, 14405.0),
    ]
    for idx_gr, (gx_t, gy_t) in enumerate(grove_seeds):
        evergreen_cypress(st.child((gx_t, gy_t, 0.17)), Random(7100 + idx_gr), p["bark"], pine_mats, height=8.2, radius=1.65)
        winter_street_tree(st.child((gx_t + 8.5, gy_t - 6.0, 0.16)), Random(7200 + idx_gr), p["bark"], p["twig"], scale=1.02, fine_branches=False)


# ============================================================================
# 3. 100% FENESTRATED TIER-2 & TIER-3 URBAN FABRIC BUILDINGS (ZERO GREY BOXES)
# ============================================================================

def build_all_urban_fabric_buildings(ir: Any, p: Dict[str, Any], buildings: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    corr_sc = ir.batch("shangdi_tier2_corridor_buildings", category="core")
    fab_sc = ir.batch("shangdi_tier3_fabric_buildings", category="core")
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
    h = max(4.5, float(b["height_m"]))
    style = b["style"]
    nm = (b.get("name") or "").strip()
    rng = Random(b["id"])

    parts = [orient(pt, sign=1.0) for pt in s.get_parts(poly) if isinstance(pt, Polygon) and pt.area >= 22.0]
    if not parts:
        return
    main_part = max(parts, key=lambda g: g.area)
    is_curtain = style in ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass", "soho_white_grid")
    is_mall = style == "mall_warm_stone"

    if style == "cbd_glass_silver":
        wall_m, trim_m, gls_bank = p["cbd_alu"], p["cbd_alu"], p["glass_silver"]
    elif style == "cbd_glass_dark":
        wall_m, trim_m, gls_bank = p["cbd_charcoal"], p["cbd_alu"], p["glass_dark"]
    elif style == "soho_white_grid":
        wall_m, trim_m, gls_bank = p["soho_white"], p["soho_white"], p["glass_silver"]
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
        simp = part.simplify(0.28, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon):
            simp = part

        if is_curtain:
            # Multi-band daytime interior blind core & floor slabs behind translucent Non-Nanite `curtain_glass`!
            core_p = simp.buffer(-0.44, join_style=2)
            if not core_p.is_empty:
                n_b = max(2, min(8, int(round(h / 4.2))))
                dz_b = (h - 0.45) / n_b
                for bi in range(n_b):
                    zb0 = 0.20 + bi * dz_b
                    scope.extrude_shapely(orient(core_p, sign=1.0), zb0, zb0 + dz_b - 0.14, wall_mat=blinds_list[(bi + rng.randrange(2)) % len(blinds_list)], top_mat=p["roof_dark"] if bi == n_b - 1 else None)
            scope.extrude_shapely(simp, 0.0, 0.90, wall_mat=p["plinth_stone"], top_mat=None)
            scope.extrude_shapely(simp, 0.90, h - 0.40, wall_mat=gls_bank[rng.randrange(len(gls_bank))], top_mat=p["roof_dark"])

            fl_h = 3.90
            band_step = 1 if detailed else 2
            sp_ring = orient(simp.buffer(0.06, join_style=2), sign=1.0)
            zf, fi = 4.3, 0
            while zf < h - 1.0:
                if fi % band_step == 0:
                    scope.extrude_shapely(sp_ring, zf - 0.22, zf + 0.22, wall_mat=wall_m, top_mat=None)
                zf += fl_h
                fi += 1
            scope.extrude_shapely(sp_ring, h - 0.55, h + 0.22, wall_mat=trim_m, top_mat=trim_m)

            coords = list(simp.exterior.coords)
            mull_pitch = 3.4 if detailed else 5.4
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = hypot(x1 - x0, y1 - y0)
                if el < 4.8:
                    continue
                nx, ny = (y1 - y0) / el, -(x1 - x0) / el
                eyaw = math.atan2(y1 - y0, x1 - x0)
                nm_cnt = max(2, int(round(el / mull_pitch)))
                for km in range(nm_cnt + 1):
                    t = km / nm_cnt
                    scope.box((x0 + (x1 - x0) * t + 0.08 * nx, y0 + (y1 - y0) * t + 0.08 * ny, 0.5 * h), (0.16, 0.18, h), trim_m, local_yaw=eyaw)
                # Ground-floor projecting entrance canopy on primary street-facing edge of named/detailed buildings
                if detailed and i == 0 and el >= 12.0:
                    mx_e, my_e = 0.5 * (x0 + x1) + 0.95 * nx, 0.5 * (y0 + y1) + 0.95 * ny
                    scope.box((mx_e, my_e, 3.65), (min(7.5, el * 0.35), 1.9, 0.20), p["cbd_charcoal"], local_yaw=eyaw)
        else:
            plinth_h = min(3.6, h * 0.20)
            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plinth_stone"] if not is_mall else trim_m, top_mat=None)
            scope.extrude_shapely(simp, plinth_h, h, wall_mat=wall_m, top_mat=p["roof_dark"])
            trim_ring = orient(simp.buffer(0.08, join_style=2), sign=1.0)
            fl_h = 3.08 if not is_mall else 4.5
            step_fl = 2 if detailed else 3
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
                nb = max(1, int(round((el - 1.0) / 3.8)))
                win_w = min(2.05, (el - 0.9) / nb * 0.56)
                for kb in range(nb):
                    tc = (kb + 0.5) / nb
                    cx_w = x0 + (x1 - x0) * tc + 0.05 * nx
                    cy_w = y0 + (y1 - y0) * tc + 0.05 * ny
                    ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                    bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                    gm = gls_bank[(kb + i) % len(gls_bank)]
                    nfl = max(1, int((h - plinth_h - 0.65) // fl_h))
                    for fl in range(nfl):
                        wz0 = plinth_h + 0.45 + fl * fl_h
                        wz1 = min(h - 0.55, wz0 + fl_h * 0.58)
                        if wz1 > wz0 + 0.25:
                            scope.quad((ax, ay, wz0), (bx, by, wz0), (bx, by, wz1), (ax, ay, wz1), gm)

    c = main_part.centroid
    mrr = orient(main_part.minimum_rotated_rectangle, sign=1.0)
    mc = list(mrr.exterior.coords)[:-1]
    if len(mc) >= 4 and h >= 22.0:
        e0x, e0y = mc[1][0] - mc[0][0], mc[1][1] - mc[0][1]
        e1x, e1y = mc[2][0] - mc[1][0], mc[2][1] - mc[1][1]
        lw, ld = hypot(e0x, e0y), hypot(e1x, e1y)
        yaw = math.atan2(e0y, e0x)
        if lw < ld:
            lw, ld = ld, lw
            yaw = math.atan2(e1y, e1x)
        scope.box((c.x, c.y, h + 1.25), (min(12.5, lw * 0.34), min(8.8, ld * 0.34), 2.5), p["cbd_charcoal"] if is_curtain else trim_m, local_yaw=yaw)
        if detailed and nm and len(nm) <= 9 and any(k in nm for k in ("大厦", "中心", "广场", "酒店", "软件", "华为", "百度", "汉王", "得实")):
            scope.child((c.x, c.y, h - 2.1), yaw).text_3d(nm.split("(")[0].strip(), (0.0, -0.5 * ld - 0.18, 0.0), min(2.0, max(1.15, h * 0.03)), p["sign_gold"], max_width=lw * 0.72, depth=0.10)
