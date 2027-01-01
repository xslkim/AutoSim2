"""Unified 3.2 x 2.5 km Wangjing Continuous Road Network, Parks, Beixiaohe River,
Corridor Streetscapes & 815 Fenestrated Tier-2/Tier-3 Architectural Buildings.

Eliminates:
  - 1 km parcel seams & artificial road-blocker walls
  - Blank white unwindowed OSM boxes (100% of buildings have architectural facades, glazing, plinths & crowns)
  - Missing summer foliage on Futong West Ave & missing curbside parked cars in UE 5.9
"""

from __future__ import annotations

import math
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, summer_sophora, winter_street_tree
from beijing_assets.traffic import bus as shared_bus, car as shared_car, cycle as shared_cycle, palette as traffic_palette

from .bev_plan import MASTER_BOUNDS


def make_fabric_palette(ir: Any) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.74, metal: float = 0.0, emit: float = 0.0, tile_m: float = 3.0) -> int:
        return ir.mat(f"WJM_F_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        # Continuous roads, sidewalks, curbs, parks & Beixiaohe river
        "asphalt_main": m("asphalt_road_main", "#383c42", "asphalt", rough=0.82, tile_m=6.0),
        "asphalt_wear": m("asphalt_road_wear", "#2e3238", "asphalt", rough=0.72, tile_m=4.0),
        "bikelane_red": m("bikelane_red", "#6b3832", "asphalt", rough=0.80, tile_m=3.0),
        "sidewalk_paver": m("sidewalk_paver", "#96938c", "plain", rough=0.80, tile_m=2.0),
        "curb_granite": m("curb_granite", "#89867f", "plain", rough=0.76, tile_m=1.5),
        "subgrade": m("subgrade", "#413f3b", "plain", rough=0.92, tile_m=8.0),
        "park_grass": m("park_grass", "#4d6b3c", "plain", rough=0.86, tile_m=6.0),
        "courtyard_lawn": m("courtyard_lawn", "#567044", "plain", rough=0.86, tile_m=5.0),
        "park_winter_lawn": m("park_winter_lawn", "#5e6849", "plain", rough=0.86, tile_m=6.0),
        "river_water": m("river_water", "#2b5263", "facade_glass", rough=0.08, metal=0.35),
        "river_bank": m("river_bank", "#747672", "plain", rough=0.80),
        # Markings, medians, guardrails & gantries
        "paint_white": m("paint_white", "#e6e4dc", "paint", rough=0.45),
        "paint_yellow": m("paint_double_yellow", "#dca434", "paint", rough=0.44),
        "median_teal": m("median_teal", "#1e3b46", "paint", rough=0.56),
        "median_teal_dk": m("median_teal_dk", "#152c35", "paint", rough=0.60),
        "rubber_base": m("rail_rubber_base", "#22262b", "plain", rough=0.84),
        "white_rail": m("white_rail", "#eceff2", "paint", rough=0.32, metal=0.16),
        "galv_steel": m("galv_steel", "#b5bcc3", "metal", rough=0.34, metal=0.68),
        "dark_steel": m("dark_steel", "#2a3037", "metal", rough=0.44, metal=0.50),
        "sign_blue": m("sign_blue", "#1954a6", "paint", rough=0.30),
        "sign_white": m("sign_white", "#f4f5f2", "paint", rough=0.32),
        "lamp_emit": m("lamp_emit", "#f8f0d8", "plain", rough=0.25, emit=0.80),
        "amber_emit": m("amber_emit", "#f5a623", "plain", rough=0.24, emit=1.05),
        "red_emit": m("red_emit", "#d62828", "plain", rough=0.24, emit=0.85),
        "green_emit": m("green_emit", "#26a64b", "plain", rough=0.24, emit=0.85),
        "dd_bus_blue": m("dd_bus_blue", "#1f66a4", "paint", rough=0.28, metal=0.18),
        "dd_bus_white": m("dd_bus_white", "#eceef0", "paint", rough=0.30, metal=0.10),
        "bus_glass": m("bus_glass", "#344956", "glass", rough=0.08, metal=0.22),
        "ad_crimson": m("ad_crimson", "#9c2828", "paint", rough=0.38, emit=0.24),
        "ad_cream": m("ad_cream", "#eae2ce", "plain", rough=0.38, emit=0.28),
        # Trees & hedges (`leaf` names match `_LEAF_RE` in mesh_exporter; `foliage_lod_radius_m=4500` preserves all!)
        "bark": m("tree_bark", "#564c41", "plain", rough=0.88),
        "lime_wash": m("tree_lime_wash", "#e2dfd6", "plain", rough=0.84),
        "twig_winter": m("winter_branch_wood", "#6e6152", "plain", rough=0.84),
        "twig_ochre": m("ochre_branch_wood", "#a8885c", "plain", rough=0.80),
        "hedge0": m("hedge0_leaf", "#1d301e", "leaf", rough=0.85),
        "hedge1": m("hedge1_leaf", "#233824", "leaf", rough=0.84),
        "pine0": m("pine0_leaf", "#233924", "leaf", rough=0.77),
        "pine1": m("pine1_leaf", "#314c2f", "leaf", rough=0.74),
        "sum_leaf0": m("summer_leaf0", "#325625", "leaf", rough=0.72),
        "sum_leaf1": m("summer_leaf1", "#456e30", "leaf", rough=0.70),
        "sum_leaf2": m("summer_leaf2", "#58853a", "leaf", rough=0.69),
        "sum_leaf3": m("summer_leaf3", "#6b9946", "leaf", rough=0.68),
        # Architectural Fabric Cladding Styles (Tier-2 & Tier-3)
        "plinth_stone": m("plinth_stone", "#53565b", "plain", rough=0.78),
        "roof_dark": m("roof_dark", "#44484e", "plain", rough=0.84),
        "interior_dark": m("interior_office_blinds", "#8694a2", "plain", rough=0.66),
        "cbd_alu": m("cbd_alu", "#cfd7e0", "metal", rough=0.30, metal=0.52),
        "cbd_charcoal": m("cbd_charcoal", "#3a4450", "metal", rough=0.40, metal=0.42),
        "poly_taupe": m("poly_taupe_wall", "#655f59", "plain", rough=0.74),
        "poly_ledge": m("poly_balcony_ledge", "#c2bcb2", "plain", rough=0.70),
        "poly_frame": m("poly_portal_white", "#ebe8e1", "plain", rough=0.68),
        "brick_1950s": m("ind_red_brick_1950s", "#8c4a3d", "plain", rough=0.80, tile_m=1.35),
        "brick_trim": m("ind_brick_trim", "#b3aba0", "plain", rough=0.76),
        "stone_warm": m("stone_warm", "#ddd2be", "plain", rough=0.68),
        "stone_tan": m("stone_tan", "#c4b49b", "plain", rough=0.72),
        "res_white": m("res_white", "#e3e1d9", "plain", rough=0.72),
        "res_white_trim": m("res_white_trim", "#c2bfb5", "plain", rough=0.75),
        "res_brown": m("res_brown", "#6b4339", "plain", rough=0.76),
        "res_brown_tan": m("res_brown_tan", "#a89683", "plain", rough=0.70),
        "res_beige": m("res_beige", "#dacbb4", "plain", rough=0.72),
        "res_beige_dk": m("res_beige_dk", "#b5a38a", "plain", rough=0.76),
        "res_espresso": m("res_espresso", "#5c433b", "plain", rough=0.76),
        "stake_wood": m("stake_wood", "#b7986c", "plain", rough=0.82),
        "school_cream": m("school_cream", "#eae0cc", "plain", rough=0.70),
        "school_red": m("school_red", "#9e4338", "plain", rough=0.74),
        "sign_gold": m("bldg_sign_gold", "#e6be58", "paint", rough=0.34, metal=0.25, emit=0.25),
    }
    p["glass_silver"] = [
        m(f"f_silv_gls_{i}", c, "facade_glass", rough=0.07 + 0.010 * i, metal=0.48)
        for i, c in enumerate(("#789fba", "#8cb1cb", "#688fa9", "#9ec0d8"))
    ]
    p["glass_dark"] = [
        m(f"f_dark_gls_{i}", c, "facade_glass", rough=0.09 + 0.012 * i, metal=0.44)
        for i, c in enumerate(("#4a6378", "#577288", "#3d5365", "#658096"))
    ]
    p["glass_apt"] = [
        m(f"f_apt_gls_{i}", c, "facade_glass", rough=0.11 + 0.012 * i, metal=0.34)
        for i, c in enumerate(("#495c6c", "#586e7f", "#3d4e5c", "#677d8f"))
    ]

    # Curbside Parked Vehicle & Transit Bus Palette (intentionally NO `_T_` in prefix so UE keeps parked cars & static corridor buses visible!)
    pk_pal = traffic_palette(ir, prefix="WJM_PK_")
    pk_pal["ev_green"] = ir.mat("WJM_PK_ev_green", "#1e8a4c", kind="paint", rough=0.28, metal=0.18)
    pk_pal["bike_cyan"] = ir.mat("WJM_PK_bike_cyan", "#1d94c6", kind="paint", rough=0.30, metal=0.14)
    pk_pal["body_list"] = [
        pk_pal["pearl"],
        pk_pal["charcoal_car"],
        pk_pal["silver_warm"],
        pk_pal["slate"],
        pk_pal["blue"],
        pk_pal["bone"],
        pk_pal["maroon"],
    ]
    p["parked_car_pal"] = pk_pal
    return p


# ---------------------------------------------------------------------------
# 1. Unified Continuous Road Network, Parks, Beixiaohe River & Markings
# ---------------------------------------------------------------------------

def build_continuous_ground_and_roads(
    ir: Any,
    p: Dict[str, Any],
    roads: Sequence[Dict[str, Any]],
    buildings: Sequence[Dict[str, Any]] = (),
) -> s.Polygon:
    """Build seamless 3.2x2.5km asphalt carriageway, granite curbs, parks, residential courtyard gardens & Beixiaohe river."""
    scope = ir.batch("wangjing_unified_roads_and_ground", category="core")
    x0, y0, x1, y1 = MASTER_BOUNDS
    pad = 85.0
    # Flush south border at y0=8850.0 so wangjing-north-core & wangjing-south-hub meet seamlessly without overlap!
    world_box = s.box(x0 - pad, y0, x1 + pad, y1 + pad)

    # Subgrade seal preventing any under-horizon void
    scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1 + pad), -0.22), (x1 - x0 + 2 * pad + 20.0, (y1 + pad) - y0, 0.42), p["subgrade"])

    # Beixiaohe River channel (`北小河`)
    river_line = LineString([(-200.0, 10515.0), (450.0, 10525.0), (1200.0, 10545.0), (1950.0, 10420.0), (2650.0, 10210.0), (3200.0, 10045.0)])
    river_water_poly = river_line.buffer(14.5, cap_style=2, join_style=2).intersection(world_box)
    river_bank_poly = river_line.buffer(22.0, cap_style=2, join_style=2).intersection(world_box)

    # Buffer and union all 722 OSM non-bridge surface road segments into one seamless Z=0.0 asphalt mesh
    surface_buffers = []
    bridge_roads = []
    for r in roads:
        hw = float(r["half_width_m"])
        if r.get("bridge"):
            bridge_roads.append(r)
        else:
            surface_buffers.append(r["geom"].buffer(hw, cap_style=1, join_style=1))

    # Ensure key avenue corridors have generous real-world carriageway widths
    corridor_overrides = [
        # 广顺北大街 (main + median + auxiliary service lanes)
        (LineString([(407.0, 8850.0), (407.0, 11420.0)]), 27.5),
        # 望京北路
        (LineString([(-120.0, 11075.0), (1550.0, 11075.0)]), 18.0),
        # 阜通东大街 (SOHO corridor)
        (LineString([(1915.0, 9062.0), (1675.0, 9648.0)]), 17.5),
        # 宏泰东街 (Greenland corridor)
        (LineString([(1930.0, 9828.0), (2330.0, 9455.0)]), 15.5),
        # 望京街 (Xiyuan-4 / Koreatown corridor)
        (LineString([(1185.0, 9402.0), (745.0, 9785.0)]), 14.2),
        # 阜通西大街 (including summer bike-lane auxiliary section)
        (LineString([(520.0, 8890.0), (1420.0, 9680.0)]), 22.0),
    ]
    for ln, hw_ov in corridor_overrides:
        surface_buffers.append(ln.buffer(hw_ov, cap_style=1, join_style=1))

    road_union = s.union_all(surface_buffers).intersection(world_box).simplify(0.22, preserve_topology=True)
    # Paint continuous asphalt carriageway at Z = 0.000 m
    scope.paint_shapely(road_union, z=0.0, mat=p["asphalt_main"])

    # River water (`Z = -0.85 m`) & green banks (`Z = 0.08 m`), keeping bridges across Guangshun North / Hongchang / Jingmi intact!
    water_cut = river_water_poly.difference(road_union)
    bank_cut = river_bank_poly.difference(river_water_poly).difference(road_union)
    scope.paint_shapely(water_cut, z=-0.85, mat=p["river_water"])
    scope.paint_shapely(bank_cut, z=0.08, mat=p["park_grass"], skirt_z=-0.85, skirt_mat=p["river_bank"])

    # Major urban parks (`大望京公园`, `首开望京体育园`, `望京SOHO南公园`, `大西洋新城中心湖`)
    park_polys = [
        Polygon([(2285, 9485), (2680, 9485), (2875, 9880), (2550, 10245), (2320, 9950)]),
        Polygon([(545, 9810), (775, 9810), (795, 9965), (545, 9975)]),
        Polygon([(1715, 9160), (1825, 9160), (1785, 9325), (1685, 9295)]),
        Polygon([(165, 10140), (248, 10140), (255, 10435), (172, 10435)]),
    ]
    parks_union = s.union_all(park_polys).difference(road_union).difference(river_bank_poly)
    lake_poly = Polygon([(182, 10195), (232, 10195), (236, 10375), (186, 10375)]).difference(road_union)

    # Raised urban block sidewalk & plaza base (`Z = 0.145 m`) with continuous granite curb skirts (`0.0 -> 0.145 m`)!
    sidewalk_blocks = world_box.difference(road_union).difference(river_bank_poly).simplify(0.25, preserve_topology=True)
    scope.paint_shapely(sidewalk_blocks, z=0.145, mat=p["sidewalk_paver"], skirt_z=0.0, skirt_mat=p["curb_granite"])
    scope.paint_shapely(parks_union.difference(lake_poly), z=0.152, mat=p["park_grass"])
    scope.paint_shapely(lake_poly, z=0.06, mat=p["river_water"])

    # Residential Compound Courtyard Gardens & Tree Clusters (eliminates bare grey concrete pads across BEV views!)
    if buildings:
        compound_zones = [
            Polygon([(485, 9190), (1025, 9190), (1025, 9820), (485, 9820)]),     # 望京西园四区
            Polygon([(890, 9540), (1380, 9540), (1380, 10020), (890, 10020)]),   # 望京西园三区
            Polygon([(880, 9120), (1270, 9120), (1270, 9470), (880, 9470)]),     # 华鼎世家 / 望京西园二区
            Polygon([(1460, 9620), (1920, 9620), (1920, 10020), (1460, 10020)]), # 宝星园
            Polygon([(1805, 9180), (2060, 9180), (2060, 9520), (1805, 9520)]),   # 宝星国际 / 宝星华庭
            Polygon([(1790, 9560), (2220, 9560), (2220, 10120), (1790, 10120)]), # 融科橄榄城 / 远洋万和公馆
            Polygon([(2180, 9430), (2550, 9430), (2550, 9660), (2180, 9660)]),   # 保利中央公园
            Polygon([(430, 10560), (720, 10560), (720, 10935), (430, 10935)]),   # 华彩国际公寓 & 利泽中街南
            Polygon([(-30, 10545), (390, 10545), (390, 10775), (-30, 10775)]),   # 东湖湾
            Polygon([(110, 10795), (385, 10795), (385, 11055), (110, 11055)]),   # 上海新航线
            Polygon([(110, 11095), (385, 11095), (385, 11320), (110, 11320)]),   # 利泽西园
            Polygon([(70, 10120), (395, 10120), (395, 10505), (70, 10505)]),     # 大西洋新城
            Polygon([(45, 9320), (490, 9320), (490, 10050), (45, 10050)]),       # 望京新城西区 / 南湖东园
        ]
        bldg_keepout = s.union_all([b["poly"].buffer(4.2, join_style=2) for b in buildings])
        cbd_plaza_keepout = Polygon([(1945, 9625), (2640, 9625), (2640, 9945), (1945, 9945)])
        courtyard_lawns = (
            s.union_all(compound_zones)
            .difference(cbd_plaza_keepout)
            .difference(road_union.buffer(3.8))
            .difference(bldg_keepout)
            .difference(river_bank_poly)
            .difference(parks_union)
            .difference(lake_poly)
            .simplify(0.45, preserve_topology=True)
        )
        if not courtyard_lawns.is_empty:
            scope.paint_shapely(courtyard_lawns, z=0.153, mat=p["courtyard_lawn"])
            # Scatter lightweight courtyard conifers & winter trees inside green lawns for 3D BEV depth
            pines = (p["pine0"], p["pine1"])
            ct_rng = Random(20260808)
            tree_idx = 0
            for part in s.get_parts(courtyard_lawns):
                if not isinstance(part, Polygon) or part.area < 450.0:
                    continue
                bx0, by0, bx1, by1 = part.bounds
                step_g = 64.0 if part.area > 6000.0 else 52.0
                placed_in_part = 0
                gx = bx0 + 16.0
                while gx < bx1 - 10.0 and placed_in_part < 24:
                    gy = by0 + 16.0
                    while gy < by1 - 10.0 and placed_in_part < 24:
                        px_t = gx + ct_rng.uniform(-8.0, 8.0)
                        py_t = gy + ct_rng.uniform(-8.0, 8.0)
                        if part.contains(Point(px_t, py_t)):
                            if tree_idx % 2 == 0:
                                evergreen_cypress(
                                    scope.child((px_t, py_t, 0.153)),
                                    Random(88000 + tree_idx),
                                    p["bark"],
                                    pines,
                                    height=ct_rng.uniform(6.2, 8.8),
                                    radius=1.75,
                                )
                            else:
                                winter_street_tree(
                                    scope.child((px_t, py_t, 0.153)),
                                    Random(89000 + tree_idx),
                                    p["bark"],
                                    p["twig_winter"],
                                    scale=ct_rng.uniform(0.88, 1.08),
                                    fine_branches=False,
                                )
                            tree_idx += 1
                            placed_in_part += 1
                        gy += step_g
                    gx += step_g

    # Automated arterial centerline markings & dashed lane lines along major roads
    _paint_arterial_markings(scope, p, roads)
    return road_union


def _paint_arterial_markings(scope: Any, p: Dict[str, Any], roads: Sequence[Dict[str, Any]]) -> None:
    """Paint crisp double-yellow centerlines & dashed white lane dividers along primary/secondary arterials,
    excluding custom-calibrated hero streetscape segments so centerlines never double up.
    """
    z_m = 0.004
    custom_zones = s.union_all(
        [
            LineString([(1930.0, 9828.0), (2330.0, 9455.0)]).buffer(18.0),  # 宏泰东街 custom 4-stripe corridor
            LineString([(1915.0, 9062.0), (1675.0, 9648.0)]).buffer(20.0),  # 阜通东大街 custom 6-lane corridor
            LineString([(1020.0, 9545.0), (745.0, 9785.0)]).buffer(16.0),   # 望京街 custom Koreatown corridor
        ]
    )
    for r in roads:
        if r.get("bridge") or r["subtype"] not in ("primary", "secondary"):
            continue
        hw = float(r["half_width_m"])
        clipped_geom = r["geom"].difference(custom_zones)
        if clipped_geom.is_empty:
            continue
        for line in getattr(clipped_geom, "geoms", [clipped_geom]):
            if not hasattr(line, "length") or line.length < 24.0:
                continue
            L = line.length
            # Sample every 12 m for smooth curved road following
            n_seg = max(2, int(round(L / 12.0)))
            pts = [line.interpolate((i / n_seg) * L).coords[0] for i in range(n_seg + 1)]
            for i in range(n_seg):
                x0, y0 = pts[i]
                x1, y1 = pts[i + 1]
                dx, dy = x1 - x0, y1 - y0
                sl = math.hypot(dx, dy)
                if sl < 1.0:
                    continue
                nx, ny = -dy / sl, dx / sl
                # Centerline yellow strip
                for off in (-0.16, 0.16):
                    w_half = 0.065
                    scope.quad(
                        (x0 + (off - w_half) * nx, y0 + (off - w_half) * ny, z_m),
                        (x1 + (off - w_half) * nx, y1 + (off - w_half) * ny, z_m),
                        (x1 + (off + w_half) * nx, y1 + (off + w_half) * ny, z_m),
                        (x0 + (off + w_half) * nx, y0 + (off + w_half) * ny, z_m),
                        p["paint_yellow"],
                    )
                # Dashed white lane divider at +-3.5 m on even segments
                if i % 2 == 0 and hw >= 8.5:
                    d1x, d1y = x0 + 0.42 * dx, y0 + 0.42 * dy
                    for l_off in (-3.5, 3.5):
                        wh = 0.065
                        scope.quad(
                            (x0 + (l_off - wh) * nx, y0 + (l_off - wh) * ny, z_m),
                            (d1x + (l_off - wh) * nx, d1y + (l_off - wh) * ny, z_m),
                            (d1x + (l_off + wh) * nx, d1y + (l_off + wh) * ny, z_m),
                            (x0 + (l_off + wh) * nx, y0 + (l_off + wh) * ny, z_m),
                            p["paint_white"],
                        )


# ---------------------------------------------------------------------------
# 2. Calibrated Multi-Angle Corridor Streetscapes, Gantries, Foliage & Parked Cars
# ---------------------------------------------------------------------------

def _white_guardrail_line(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], h_top: float = 0.78, central_median: bool = False) -> None:
    """Beijing municipal white tubular steel guardrail (`京式白护栏`) with dark rubber sleeper bases & reflectors."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.0:
        return
    yaw = math.atan2(dy, dx)
    n_bays = max(1, int(round(L / (2.95 if central_median else 2.6))))
    n_pickets = 7 if central_median else 5
    for i in range(n_bays + 1):
        tf = i / n_bays
        xp, yp = p0[0] + dx * tf, p0[1] + dy * tf
        scope.box((xp, yp, 0.032), (0.20, 0.56 if central_median else 0.36, 0.056), p["rubber_base"], local_yaw=yaw)
        scope.box((xp, yp, 0.5 * h_top + 0.04), (0.064, 0.064, h_top), p["white_rail"], local_yaw=yaw)
        if i % 3 == 0:
            scope.box((xp, yp, h_top - 0.09), (0.070, 0.070, 0.052), p["amber_emit" if central_median else "red_emit"], local_yaw=yaw)
    for i in range(n_bays):
        t0, t1 = i / n_bays, (i + 1) / n_bays
        xa, ya = p0[0] + dx * t0, p0[1] + dy * t0
        xb, yb = p0[0] + dx * t1, p0[1] + dy * t1
        scope.beam((xa, ya, 0.17), (xb, yb, 0.17), 0.038, 0.038, p["white_rail"])
        scope.beam((xa, ya, h_top), (xb, yb, h_top), 0.046, 0.046, p["white_rail"])
        if central_median:
            scope.beam((xa, ya, h_top - 0.14), (xb, yb, h_top - 0.14), 0.030, 0.030, p["white_rail"])
        for pk in range(1, n_pickets):
            tp = t0 + (t1 - t0) * (pk / float(n_pickets))
            px, py = p0[0] + dx * tp, p0[1] + dy * tp
            scope.cylinder((px, py, 0.17), (px, py, h_top - 0.01), 0.016, p["white_rail"], segments=6)


def _paint_lane_arrow(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], turn: int = 0) -> None:
    """Paint crisp white Beijing carriageway directional arrow (`turn=0` straight, `+1` left, `-1` right)."""
    asc = scope.child((x, y, 0.0045), yaw)
    asc.quad((-1.9, -0.15, 0.0), (0.9, -0.15, 0.0), (0.9, 0.15, 0.0), (-1.9, 0.15, 0.0), p["paint_white"])
    asc.poly3d([(0.9, -0.44, 0.0), (2.25, 0.0, 0.0), (0.9, 0.44, 0.0)], p["paint_white"])
    if turn != 0:
        sgn = 1.0 if turn > 0 else -1.0
        asc.quad((-0.2, 0.0, 0.0), (0.2, 0.0, 0.0), (0.2, sgn * 0.72, 0.0), (-0.2, sgn * 0.72, 0.0), p["paint_white"])
        asc.poly3d([(-0.42, sgn * 0.72, 0.0), (0.0, sgn * 1.32, 0.0), (0.42, sgn * 0.72, 0.0)], p["paint_white"])


def _double_decker_bus(scope: Any, p: Dict[str, Any], pos: Tuple[float, float, float], yaw: float) -> None:
    """Iconic Beijing blue-and-white double-decker transit bus (`双层公交车`, `WJ_03_facade` center-right foreground!)."""
    pal = p["parked_car_pal"]
    bsc = scope.child(pos, yaw)  # faces +X (`12.2m` long x `2.54m` wide x `4.16m` tall)
    L, W = 12.20, 2.54
    for ax_x in (-3.65, 2.15, 3.65):
        for sy_w in (-1.0, 1.0):
            y_out = sy_w * (0.5 * W - 0.02)
            y_in = sy_w * (0.5 * W - 0.28)
            bsc.cylinder((ax_x, y_in, 0.50), (ax_x, y_out, 0.50), 0.50, pal["rubber"], segments=18)
            bsc.cylinder((ax_x, y_out, 0.50), (ax_x, y_out + sy_w * 0.015, 0.50), 0.30, pal["alloy"], segments=14)
    # Lower royal-blue skirt (`Z = 0.28..1.18`), white mid-belt (`1.18..2.52`), upper white/blue deck (`2.52..4.16`)
    bsc.box((0.0, 0.0, 0.73), (L, W, 0.90), p["dd_bus_blue"])
    bsc.box((0.0, 0.0, 1.86), (L - 0.04, W - 0.02, 1.36), p["dd_bus_white"])
    bsc.box((0.0, 0.0, 2.58), (L, W + 0.02, 0.22), p["dd_bus_blue"])
    bsc.box((0.0, 0.0, 3.38), (L - 0.12, W - 0.06, 1.42), p["dd_bus_white"])
    bsc.box((0.0, 0.0, 4.10), (L - 0.28, W - 0.14, 0.14), p["dd_bus_blue"])
    # Lower & upper dark tinted continuous glass window bands + pillars
    bsc.box((0.15, 0.0, 1.88), (L - 0.95, W + 0.01, 1.06), p["bus_glass"])
    bsc.box((0.10, 0.0, 3.42), (L - 0.65, W - 0.03, 1.02), p["bus_glass"])
    # Front & rear windshields + LED destination display + headlamps/taillamps
    bsc.box((0.5 * L - 0.04, 0.0, 1.86), (0.12, W - 0.22, 1.12), p["bus_glass"])
    bsc.box((0.5 * L - 0.08, 0.0, 3.42), (0.12, W - 0.24, 0.98), p["bus_glass"])
    bsc.box((0.5 * L - 0.02, 0.0, 2.56), (0.06, 1.45, 0.24), p["dark_steel"])
    bsc.box((0.5 * L + 0.01, 0.0, 2.56), (0.02, 1.25, 0.16), p["amber_emit"])
    for sy_l in (-0.95, 0.95):
        bsc.box((0.5 * L + 0.01, sy_l, 0.62), (0.04, 0.34, 0.18), p["lamp_emit"])
        bsc.box((-0.5 * L - 0.01, sy_l, 0.72), (0.04, 0.26, 0.38), p["red_emit"])
    for px_m in np.linspace(-4.6, 4.6, 8):
        bsc.box((float(px_m), 0.0, 1.88), (0.14, W + 0.03, 1.08), p["dark_steel"])
        bsc.box((float(px_m), 0.0, 3.42), (0.14, W - 0.01, 1.04), p["dark_steel"])


def _bus_shelter(scope: Any, p: Dict[str, Any], pos: Tuple[float, float, float], yaw: float) -> None:
    b = scope.child(pos, yaw)
    b.box((0.0, 0.12, 2.86), (7.2, 1.60, 0.10), p["dark_steel"])
    b.box((0.0, 0.08, 2.93), (7.0, 1.50, 0.04), p["bus_glass"])
    for sx in (-3.25, -1.05, 1.10, 3.25):
        b.cylinder((sx, 0.52, 0.0), (sx, 0.52, 2.84), 0.06, p["dark_steel"], segments=8)
    for bx, ck in ((-2.15, "ad_cream"), (0.02, "ad_crimson"), (2.18, "ad_cream")):
        b.box((bx, 0.52, 1.42), (1.76, 0.12, 1.90), p["dark_steel"])
        b.box((bx, 0.44, 1.42), (1.60, 0.03, 1.72), p[ck])
    b.box((0.0, 0.20, 0.45), (3.4, 0.36, 0.06), p["galv_steel"])


def _tree_with_wooden_tripod(
    scope: Any,
    p: Dict[str, Any],
    pos: Tuple[float, float, float],
    seed: int,
    scale: float = 0.98,
    fine: bool = True,
) -> None:
    """Winter street tree with authentic Beijing 3-pole wooden staking tripod (`护树三脚木撑`, `SV_04`!)."""
    tsc = scope.child(pos)
    winter_street_tree(tsc, Random(seed), p["bark"], p["twig_winter"], scale=scale, fine_branches=fine)
    for k_leg in range(3):
        ang = math.radians(30.0 + k_leg * 120.0)
        bx_l, by_l = 0.64 * math.cos(ang), 0.64 * math.sin(ang)
        tx_l, ty_l = 0.11 * math.cos(ang), 0.11 * math.sin(ang)
        tsc.cylinder((bx_l, by_l, 0.0), (tx_l, ty_l, 1.38), 0.026, p["stake_wood"], segments=6)
    tsc.cylinder((0.0, 0.0, 1.28), (0.0, 0.0, 1.36), 0.17, p["dark_steel"], segments=10)


def _spawn_perpendicular_parking_bay(
    scope: Any,
    p: Dict[str, Any],
    x_center: float,
    y0: float,
    y1: float,
    z0: float,
    car_yaw: float,
    stall_pitch: float = 2.95,
    seed: int = 801,
    skip_y: Sequence[Tuple[float, float]] = (),
) -> None:
    """Spawn non-overlapping perpendicular parked cars + white stall lines on elevated or surface lots (`C08-D`!)."""
    rng = Random(seed)
    pal = p["parked_car_pal"]
    bodies = pal["body_list"]
    yc = y0
    idx = 0
    while yc <= y1:
        # White stall divider stripe
        scope.quad(
            (x_center - 2.45, yc - 0.5 * stall_pitch, z0 + 0.004),
            (x_center + 2.45, yc - 0.5 * stall_pitch, z0 + 0.004),
            (x_center + 2.45, yc - 0.5 * stall_pitch + 0.10, z0 + 0.004),
            (x_center - 2.45, yc - 0.5 * stall_pitch + 0.10, z0 + 0.004),
            p["paint_white"],
        )
        if not any(ya <= yc <= yb for ya, yb in skip_y):
            if rng.random() < 0.82:
                bmat = bodies[(idx + rng.randrange(3)) % len(bodies)]
                shared_car(
                    scope.child((x_center, yc, z0), car_yaw),
                    pal,
                    bmat,
                    tall=(idx % 3 == 0),
                )
        yc += stall_pitch
        idx += 1


def _avenue_lamp(scope: Any, p: Dict[str, Any], x: float, y: float, z0: float, yaw: float, white_pole: bool = False) -> None:
    pm = p["white_rail"] if white_pole else p["galv_steel"]
    sc = scope.child((x, y, z0), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.6), 0.13, pm, segments=10, r2=0.072)
    for s_dir in (-1.0, 1.0):
        sc.beam((0.0, 0.0, 10.1), (s_dir * 2.1, 0.0, 11.1), 0.06, 0.06, pm)
        sc.box((s_dir * 2.25, 0.0, 11.08), (0.48, 0.20, 0.08), p["lamp_emit"])


def _spawn_parked_car_row(
    scope: Any,
    p: Dict[str, Any],
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    z0: float,
    spacing: float = 6.8,
    seed: int = 101,
    skip_ranges: Sequence[Tuple[float, float]] = (),
) -> None:
    rng = Random(seed)
    pal = p["parked_car_pal"]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 5.0:
        return
    # Public `shared_car` faces local `+X` -> `car_yaw = atan2(dy, dx)`
    car_yaw = math.atan2(dy, dx)
    bodies = pal["body_list"]
    dist = 2.5
    idx = 0
    while dist + 4.5 <= L:
        if not any(r0 <= dist <= r1 for r0, r1 in skip_ranges):
            if rng.random() < 0.84:
                cx = p0[0] + (dx / L) * dist
                cy = p0[1] + (dy / L) * dist
                bmat = bodies[(idx + rng.randrange(3)) % len(bodies)]
                shared_car(
                    scope.child((cx, cy, z0), car_yaw),
                    pal,
                    bmat,
                    tall=(idx % 3 == 0),
                )
        dist += spacing
        idx += 1


def build_corridor_streetscapes(ir: Any, p: Dict[str, Any]) -> None:
    """Build exact multi-view verified street furniture, medians, trees & curbside parked cars across all key Wangjing corridors."""
    scope = ir.batch("wangjing_corridor_streetscapes", category="core")
    hedges = (p["hedge0"], p["hedge1"])
    pines = (p["pine0"], p["pine1"])
    sum_leaves = (p["sum_leaf0"], p["sum_leaf1"], p["sum_leaf2"], p["sum_leaf3"])

    # -----------------------------------------------------------------------
    # A. GUANGSHUN NORTH ST & WANGJING NORTH RD INTERSECTION (`wj-huacai`, `WJ_03_facade`, `C08-F/R`, `WJ_03_axis`)
    # -----------------------------------------------------------------------
    # Ribbed teal-blue median planter + dark manicured winter evergreen hedge (`E_center = 408.15`, >= 4.8m clear of all cameras!)
    gs_segments = ((10545.0, 10736.0), (10768.0, 11056.0), (11094.0, 11355.0))
    for idx_g, (n0, n1) in enumerate(gs_segments):
        span = n1 - n0
        mid_n = 0.5 * (n0 + n1)
        # Ribbed dark teal-blue median barrier box (`Z = 0.0..0.54 m`) + dark winter evergreen hedge (`Z = 0.54..1.08 m`)
        scope.box((408.15, mid_n, 0.27), (1.84, span, 0.54), p["median_teal"])
        scope.box((408.15, mid_n, 0.53), (1.92, span + 0.08, 0.05), p["median_teal_dk"])
        for rn in np.arange(n0 + 1.0, n1 - 0.5, 2.4):
            scope.box((408.15, float(rn), 0.27), (1.90, 0.14, 0.52), p["median_teal_dk"])
        scope.box((408.15, mid_n, 0.80), (1.68, span - 0.3, 0.52), p["hedge0"])
        if 10840.0 <= n1 and n0 <= 11120.0:
            hf_n0 = max(n0 + 1.0, 10855.0)
            hf_n1 = min(n1 - 1.0, 11055.0)
            if hf_n1 > hf_n0 + 4.0:
                hedge_fringe(scope.child((408.15, hf_n0, 0.54), 0.5 * math.pi), Random(71900 + idx_g), p["twig_winter"], hedges, hf_n1 - hf_n0, 1.72, 0.56)

        # Outer east (`E = 423.65`) & west (`E = 386.50`) granite-curbed dark winter evergreen hedge blocks (replacing neon-green strip!)
        east_subsegs = [(n0 + 3.0, n1 - 3.0)]
        if n0 < 10980.0 < n1:
            # Leave clean plaza/crosswalk driveway opening in front of `Est_C08_D (417.5, 10980.7)`
            east_subsegs = [(n0 + 3.0, 10973.5), (10987.5, n1 - 3.0)]
        for es_i, (en0, en1) in enumerate(east_subsegs):
            if en1 <= en0 + 3.0:
                continue
            espan = en1 - en0
            emid = 0.5 * (en0 + en1)
            scope.box((423.65, emid, 0.12), (1.72, espan, 0.24), p["curb_granite"])
            scope.box((423.65, emid, 0.56), (1.46, espan - 0.3, 0.66), p["hedge1"])
            if en1 >= 10860.0 and en0 <= 11060.0:
                h0 = max(en0 + 0.5, 10865.0)
                h1 = min(en1 - 0.5, 11054.0)
                if h1 > h0 + 3.0:
                    hedge_fringe(scope.child((423.65, h0, 0.24), 0.5 * math.pi), Random(71930 + idx_g * 10 + es_i), p["twig_winter"], hedges, h1 - h0, 1.50, 0.68)

        wspan = span - 6.0
        scope.box((386.50, mid_n, 0.12), (1.72, wspan, 0.24), p["curb_granite"])
        scope.box((386.50, mid_n, 0.56), (1.46, wspan - 0.4, 0.66), p["hedge1"])
        if n1 >= 10860.0 and n0 <= 11060.0:
            wh0 = max(n0 + 3.5, 10865.0)
            wh1 = min(n1 - 3.5, 11053.0)
            if wh1 > wh0 + 3.0:
                hedge_fringe(scope.child((386.50, wh0, 0.24), 0.5 * math.pi), Random(71960 + idx_g), p["twig_winter"], hedges, wh1 - wh0, 1.50, 0.68)

        # Dense 8.5–12m bare winter street trees with whitewashed lower trunks (`C08-F`, `C08-R`, `WJ_03_facade`)
        t_rng = Random(71050 + idx_g)
        for k_t, tn in enumerate(np.arange(n0 + 7.5, n1 - 6.0, 8.4)):
            fine = 10860.0 <= float(tn) <= 11145.0
            sc_e = t_rng.uniform(1.08, 1.26)
            sc_w = t_rng.uniform(1.08, 1.26)
            if not (10973.0 <= float(tn) <= 10987.5):
                winter_street_tree(
                    scope.child((423.65, float(tn), 0.22)),
                    Random(71000 + idx_g * 200 + k_t),
                    p["bark"],
                    p["twig_winter"],
                    scale=sc_e,
                    fine_branches=fine,
                    trunk_sides=12 if fine else 8,
                    lime=p["lime_wash"],
                )
            winter_street_tree(
                scope.child((386.50, float(tn), 0.22)),
                Random(71500 + idx_g * 200 + k_t),
                p["bark"],
                p["twig_winter"],
                scale=sc_w,
                fine_branches=fine,
                trunk_sides=12 if fine else 8,
                lime=p["lime_wash"],
            )
            if k_t % 2 == 0:
                winter_street_tree(
                    scope.child((379.20, float(tn) + 2.5, 0.15)),
                    Random(71750 + idx_g * 200 + k_t),
                    p["bark"],
                    p["twig_winter"],
                    scale=1.04,
                    fine_branches=False,
                    lime=p["lime_wash"],
                )

        # Crisp white main-carriageway & service-road lane markings + worn tire tracks (`C08-F`, `C08-R`)
        for solid_e in (387.55, 406.95, 409.35, 422.55, 424.75, 429.65):
            scope.quad((solid_e - 0.065, n0 + 2.0, 0.0038), (solid_e + 0.065, n0 + 2.0, 0.0038), (solid_e + 0.065, n1 - 2.0, 0.0038), (solid_e - 0.065, n1 - 2.0, 0.0038), p["paint_white"])
        for wear_e in (390.0, 394.8, 399.6, 404.4, 411.5, 415.8, 420.1):
            scope.quad((wear_e - 0.42, n0 + 3.0, 0.0018), (wear_e + 0.42, n0 + 3.0, 0.0018), (wear_e + 0.42, n1 - 3.0, 0.0018), (wear_e - 0.42, n1 - 3.0, 0.0018), p["asphalt_wear"])
        for dn in np.arange(n0 + 4.0, n1 - 6.0, 10.0):
            for dash_e in (392.4, 397.2, 402.0, 413.7, 418.1):
                scope.quad((dash_e - 0.065, float(dn), 0.004), (dash_e + 0.065, float(dn), 0.004), (dash_e + 0.065, float(dn + 4.2), 0.004), (dash_e - 0.065, float(dn + 4.2), 0.004), p["paint_white"])
        for an in np.arange(n0 + 24.0, n1 - 18.0, 46.0):
            _paint_lane_arrow(scope, 415.9, float(an), 0.5 * math.pi, p, turn=0)
            _paint_lane_arrow(scope, 411.5, float(an), 0.5 * math.pi, p, turn=1 if an > n1 - 45.0 else 0)
            _paint_lane_arrow(scope, 399.6, float(an), -0.5 * math.pi, p, turn=0)
            _paint_lane_arrow(scope, 394.8, float(an), -0.5 * math.pi, p, turn=0)

        for ln in np.arange(n0 + 14.0, n1 - 10.0, 28.0):
            _avenue_lamp(scope, p, 423.4, float(ln), 0.22, 0.0, white_pole=True)
            _avenue_lamp(scope, p, 386.7, float(ln), 0.22, 0.0, white_pole=True)

    # Iconic Beijing blue-and-white double-decker bus on northbound Guangshun North St (`WJ_03_facade` center-right foreground!)
    _double_decker_bus(scope, p, (418.6, 10943.5, 0.0), 0.5 * math.pi)
    # Auxiliary service-road (`辅路`, `E = 425..432`) curbside parked cars (`C08-F` & `C08-R`!)
    _spawn_parked_car_row(scope, p, (431.0, 10870.0), (431.0, 10936.0), z0=0.0, spacing=7.0, seed=811)
    _spawn_parked_car_row(scope, p, (431.0, 10996.0), (431.0, 11050.0), z0=0.0, spacing=7.2, seed=812)
    _spawn_parked_car_row(scope, p, (381.8, 11048.0), (381.8, 10872.0), z0=0.0, spacing=7.8, seed=813)

    # Lush Evergreen Conifer Grove (`松柏林`):
    # Multi-station triangulated between `Ref_WJ_03_facade (E=399.2)` and `Est_C08_D (E=417.5, N=10980.7 -> 98 deg)`:
    huacai_pines = (
        (408.15, 10953.5, 6.8),
        (408.30, 10957.8, 7.6),
        (407.95, 10962.2, 7.4),
        (408.20, 10966.8, 6.6),
        (425.8, 10989.5, 8.6),
        (426.4, 10995.0, 9.2),
        (427.0, 11000.8, 8.4),
        (431.2, 10992.0, 8.8),
        (432.0, 10998.2, 8.0),
    )
    for kp, (pe, pn, ph) in enumerate(huacai_pines):
        evergreen_cypress(scope.child((pe, pn, 0.15)), Random(71800 + kp), p["bark"], pines, height=ph, radius=2.05)
    scope.box((427.2, 10995.0, 0.72), (3.2, 15.0, 1.15), p["hedge0"])
    _bus_shelter(scope, p, (423.8, 10912.0, 0.18), -0.5 * math.pi)
    _bus_shelter(scope, p, (385.4, 10925.0, 0.18), 0.5 * math.pi)

    # Zebra crosswalks & overhead signal/sign gantries at 广顺北大街 × 望京北路 intersection (`Est_WJ_03_axis` & `C08-GB-R`)
    for cw_n in (11058.5, 11090.5):
        for ce in np.arange(389.0, 421.5, 1.35):
            scope.quad((float(ce), cw_n, 0.004), (float(ce) + 0.62, cw_n, 0.004), (float(ce) + 0.62, cw_n + 3.8, 0.004), (float(ce), cw_n + 3.8, 0.004), p["paint_white"])
    for cw_e in (386.5, 424.5):
        for cn in np.arange(11064.0, 11086.0, 1.35):
            scope.quad((cw_e, float(cn), 0.004), (cw_e + 3.8, float(cn), 0.004), (cw_e + 3.8, float(cn) + 0.62, 0.004), (cw_e, float(cn) + 0.62, 0.004), p["paint_white"])
    # Signal gantry facing `Est_WJ_03_axis` (northbound approaching Wangjing North Rd)
    sg = scope.child((422.2, 11096.0, 0.15))
    sg.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.2), 0.17, p["galv_steel"], segments=10)
    sg.cylinder((0.0, 0.0, 6.4), (-11.5, 0.0, 6.4), 0.09, p["galv_steel"], segments=8)
    sg.box((-5.8, -0.12, 6.4), (3.8, 0.08, 1.85), p["sign_blue"])
    sg.text_3d("广顺北大街  北五环", (-5.8, -0.18, 6.75), 0.28, p["sign_white"], local_yaw=0.0, max_width=3.4, depth=0.02)
    sg.text_3d("望京北路", (-5.8, -0.18, 6.05), 0.28, p["sign_white"], local_yaw=0.0, max_width=2.6, depth=0.02)
    for sx_l in (-9.2, -2.4):
        sg.box((sx_l, -0.15, 6.4), (0.34, 0.24, 0.86), p["dark_steel"])
        sg.cylinder((sx_l, -0.28, 6.62), (sx_l, -0.31, 6.62), 0.09, p["red_emit"], segments=10)

    # Paint crisp white stall lines on Huacai `Z = 1.05 m` terrace (actual high-poly wheeled GLB cars & bus spawn via `pinned_traffic.json`!)
    for x_bay in (442.6, 455.6):
        yc_s = 10944.0
        while yc_s <= 10986.0:
            scope.quad(
                (x_bay - 2.45, yc_s, 1.054),
                (x_bay + 2.45, yc_s, 1.054),
                (x_bay + 2.45, yc_s + 0.10, 1.054),
                (x_bay - 2.45, yc_s + 0.10, 1.054),
                p["paint_white"],
            )
            yc_s += 2.98
    pk_pal = p["parked_car_pal"]

    # -----------------------------------------------------------------------
    # B. WANGJING ST (`wj` Koreatown winter corridor), INTERSECTION (`SV_02`) & FUTONG WEST AVE (`Ref_WJ_04_bikelane`)
    # -----------------------------------------------------------------------
    wjst = scope.child((908.5, 9661.8, 0.0), math.radians(50.57))  # +Y = 309.43 deg NW down Wangjing St
    # Central white Beijing median guardrail (`京式白护栏`, `WJ_04_axis` & `Est_C05_F`!) pausing across Hongchang Rd T-junction
    _white_guardrail_line(wjst, (-1.20, -92.0), (-1.20, -14.0), p, h_top=0.88, central_median=True)
    _white_guardrail_line(wjst, (-1.20, 8.5), (-1.20, 145.0), p, h_top=0.88, central_median=True)
    # NE (`lx = +5.42`) & SW (`lx = -10.55`) white bike-lane separation guardrails (`WJ_04_facade`, `WJ_04_axis`, `C05-F`)
    _white_guardrail_line(wjst, (5.42, -95.0), (5.42, -13.0), p, h_top=0.78)
    _white_guardrail_line(wjst, (5.42, 13.5), (5.42, 148.0), p, h_top=0.78)
    _white_guardrail_line(wjst, (-10.55, -92.0), (-10.55, 146.0), p, h_top=0.76)

    # Clean flat red bike-lane surface strictly outside `lx = 5.42` guardrail so guardrail base has zero red bleeding
    wjst.quad((5.72, -95.0, 0.0025), (8.32, -95.0, 0.0025), (8.32, 148.0, 0.0025), (5.72, 148.0, 0.0025), p["bikelane_red"])
    # Custom double-yellow centerline, white lane dashes, zebra crosswalk & directional lane arrows along Wangjing St
    for x_off in (-1.36, -1.04):
        wjst.quad((x_off - 0.06, -95.0, 0.004), (x_off + 0.06, -95.0, 0.004), (x_off + 0.06, 148.0, 0.004), (x_off - 0.06, 148.0, 0.004), p["paint_yellow"])
    for solid_x in (-10.25, 5.15):
        wjst.quad((solid_x - 0.06, -95.0, 0.0038), (solid_x + 0.06, -95.0, 0.0038), (solid_x + 0.06, 148.0, 0.0038), (solid_x - 0.06, 148.0, 0.0038), p["paint_white"])
    for ly_d in range(-90, 144, 10):
        for lx_d in (-5.65, 2.05):
            wjst.quad((lx_d - 0.06, float(ly_d), 0.004), (lx_d + 0.06, float(ly_d), 0.004), (lx_d + 0.06, float(ly_d + 4.2), 0.004), (lx_d - 0.06, float(ly_d + 4.2), 0.004), p["paint_white"])
    for ay_w in (-38.0, 4.5, 44.0, 86.0):
        _paint_lane_arrow(wjst, 0.45, ay_w, 0.5 * math.pi, p, turn=0)
        _paint_lane_arrow(wjst, 3.65, ay_w, 0.5 * math.pi, p, turn=-1 if abs(ay_w - 4.5) < 1.0 else 0)
        _paint_lane_arrow(wjst, -3.45, ay_w + 10.0, -0.5 * math.pi, p, turn=0)
        _paint_lane_arrow(wjst, -7.85, ay_w + 10.0, -0.5 * math.pi, p, turn=0)

    # Bus shelters & traffic camera pole calibrated to sdata positions (`Ref_WJ_04_facade` @ ly=37.05, `C05-R` @ ly=12.4, `C05-F` @ ly=69.45!)
    _bus_shelter(wjst, p, (-15.6, 26.5, 0.15), 0.5 * math.pi)
    _bus_shelter(wjst, p, (-15.6, 16.2, 0.15), 0.5 * math.pi)

    # SW white traffic enforcement camera pole (`Ref_WJ_detail_03` right foreground!)
    cam_p = wjst.child((-14.6, 31.8, 0.15))
    cam_p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.2), 0.12, p["white_rail"], segments=10)
    cam_p.cylinder((0.0, 0.0, 5.85), (4.6, 0.0, 5.85), 0.065, p["white_rail"], segments=8)
    for cx_m in (2.4, 4.2):
        cam_p.box((cx_m, 0.18, 5.68), (0.24, 0.36, 0.22), p["white_rail"])

    # Exact 3-ray sdata triangulated SW dual-column galvanized-truss directional signboard (`ly = 49.5`):
    #   +Y face = Blue 3-lane directional panel (`广顺北大街 / 望京街 / 宏泰西街`) facing `Est_C05_F` (`ly=69.45` looking 175 deg SSE!)
    #   -Y face = Exposed grey steel truss back-frame at `u_img ≈ 0.70` in `Ref_WJ_detail_03` & center-right of `Ref_WJ_04_facade`!
    tr = wjst.child((-14.95, 49.5, 0.15))
    tr.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.45), 0.18, p["galv_steel"], segments=12)
    tr.cylinder((6.35, 0.0, 0.0), (6.35, 0.0, 7.45), 0.17, p["galv_steel"], segments=12)
    for za in (5.30, 6.80):
        tr.cylinder((0.0, -0.15, za), (6.5, -0.15, za), 0.088, p["galv_steel"], segments=10)
        tr.cylinder((0.0, 0.13, za), (6.5, 0.13, za), 0.088, p["galv_steel"], segments=10)
    for k_b in range(5):
        xa = 0.35 + k_b * 1.18
        tr.beam((xa, -0.15, 5.30), (xa + 1.18, -0.15, 6.80), 0.055, 0.055, p["galv_steel"])
        tr.beam((xa, -0.15, 6.80), (xa, 0.13, 6.80), 0.05, 0.05, p["galv_steel"])
        tr.beam((xa, -0.15, 5.30), (xa, 0.13, 5.30), 0.05, 0.05, p["galv_steel"])
    tr.box((3.75, 0.17, 6.08), (4.85, 0.04, 2.48), p["galv_steel"])
    tr.box((3.75, 0.21, 6.08), (4.74, 0.025, 2.38), p["sign_blue"])
    for xr in (1.55, 2.65, 3.75, 4.85, 5.95):
        tr.box((xr, 0.02, 6.08), (0.078, 0.25, 2.54), p["galv_steel"])
    tr.text_3d("广顺北大街   望京街   宏泰西街", (3.75, 0.24, 6.62), 0.26, p["sign_white"], local_yaw=math.pi, max_width=4.45, bold=True, depth=0.02)
    tr.text_3d("↰        ↑        ↱", (3.75, 0.24, 5.65), 0.42, p["sign_white"], local_yaw=math.pi, max_width=4.0, bold=True, depth=0.02)

    # NE '宏昌路 HONGCHANG Rd / (广顺北大街) (宏泰西街) / 宏昌路口' signal & sign gantry (`WJ_04_axis` upper-right, >= 5.0m clear of `Est_C05_R`!)
    hc_g = wjst.child((9.1, 16.8, 0.15))
    hc_g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.55), 0.19, p["galv_steel"], segments=10)
    for za in (5.45, 6.85):
        hc_g.cylinder((0.0, 0.0, za), (-8.1, 0.0, za), 0.088, p["galv_steel"], segments=8)
    hc_g.box((-3.35, -0.14, 6.15), (4.05, 0.05, 2.36), p["sign_blue"])
    hc_g.box((-3.35, -0.175, 6.12), (0.15, 0.02, 1.02), p["sign_white"])
    hc_g.box((-2.85, -0.175, 6.26), (1.02, 0.02, 0.14), p["sign_white"])
    hc_g.text_3d("宏昌路  HONGCHANG Rd", (-3.35, -0.18, 6.92), 0.24, p["sign_white"], local_yaw=0.0, max_width=3.8, bold=True, depth=0.02)
    hc_g.text_3d("(广顺北大街)      (宏泰西街)", (-3.35, -0.18, 6.52), 0.19, p["sign_white"], local_yaw=0.0, max_width=3.85, depth=0.02)
    hc_g.text_3d("宏昌路口", (-3.35, -0.18, 5.32), 0.24, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.02)
    for sx_h in (-6.25, -7.40):
        hc_g.box((sx_h, -0.18, 6.12), (0.38, 0.26, 1.02), p["dark_steel"])
        hc_g.cylinder((sx_h, -0.32, 6.40), (sx_h, -0.35, 6.40), 0.10, p["red_emit"], segments=10)
        hc_g.cylinder((sx_h, -0.32, 6.12), (sx_h, -0.35, 6.12), 0.09, p["amber_emit"], segments=10)
        hc_g.cylinder((sx_h, -0.32, 5.84), (sx_h, -0.35, 5.84), 0.09, p["dark_steel"], segments=10)

    # Wangjing St x Futong West Ave South Gateway Intersection (`SV_02` & `SV_02b` @ `(1175.4, 9409.8)`)
    sv2 = scope.child((1166.0, 9428.0, 0.0), math.radians(50.57))
    sv2.box((0.0, 62.0, 0.42), (1.35, 92.0, 0.72), p["hedge0"])
    _white_guardrail_line(sv2, (-0.75, 16.0), (-0.75, 108.0), p, h_top=0.78)
    _white_guardrail_line(sv2, (0.75, 16.0), (0.75, 108.0), p, h_top=0.78)
    for zx in np.arange(-11.5, 12.0, 1.35):
        sv2.quad((float(zx), 8.5, 0.004), (float(zx) + 0.62, 8.5, 0.004), (float(zx) + 0.62, 12.5, 0.004), (float(zx), 12.5, 0.004), p["paint_white"])
    for zy in np.arange(-14.0, 6.0, 1.35):
        sv2.quad((-17.5, float(zy), 0.004), (-13.5, float(zy), 0.004), (-13.5, float(zy) + 0.62, 0.004), (-17.5, float(zy) + 0.62, 0.004), p["paint_white"])
        sv2.quad((13.5, float(zy), 0.004), (17.5, float(zy), 0.004), (17.5, float(zy) + 0.62, 0.004), (13.5, float(zy) + 0.62, 0.004), p["paint_white"])
    for kt_s, ty_s in enumerate(range(16, 118, 10)):
        winter_street_tree(sv2.child((-14.8, float(ty_s), 0.15)), Random(72600 + kt_s), p["bark"], p["twig_winter"], scale=1.04, fine_branches=(ty_s < 56), lime=p["lime_wash"])
        winter_street_tree(sv2.child((14.8, float(ty_s), 0.15)), Random(72700 + kt_s), p["bark"], p["twig_winter"], scale=1.04, fine_branches=(ty_s < 56), lime=p["lime_wash"])
    _spawn_parked_car_row(sv2, p, (-12.2, 18.0), (-12.2, 95.0), z0=0.0, spacing=7.2, seed=512)
    _spawn_parked_car_row(sv2, p, (12.2, 18.0), (12.2, 95.0), z0=0.0, spacing=7.5, seed=513)

    # Denser 9.5–12m winter street trees with whitewashed trunks along Wangjing St (`WJ_04_facade`, `WJ_04_axis`, `C05-F`)
    wj_trng = Random(72099)
    for kt, ty in enumerate(np.arange(-88.0, 146.0, 6.8)):
        fine = -30.0 <= float(ty) <= 84.0
        winter_street_tree(
            wjst.child((-15.7, float(ty), 0.15)),
            Random(72000 + kt),
            p["bark"],
            p["twig_winter"],
            scale=wj_trng.uniform(1.06, 1.24),
            fine_branches=fine,
            trunk_sides=12 if fine else 8,
            lime=p["lime_wash"],
        )
        if not (4.0 <= float(ty) <= 13.5):
            winter_street_tree(
                wjst.child((9.6, float(ty), 0.15)),
                Random(72300 + kt),
                p["bark"],
                p["twig_winter"],
                scale=wj_trng.uniform(1.05, 1.22),
                fine_branches=fine,
                trunk_sides=12 if fine else 8,
                lime=p["lime_wash"],
            )
    for ly_wl in (-68.0, -34.0, 2.0, 36.0, 72.0, 108.0):
        _avenue_lamp(wjst, p, -15.2, ly_wl, 0.15, 0.0, white_pole=True)
        _avenue_lamp(wjst, p, 9.2, ly_wl + 14.0, 0.15, 0.0, white_pole=True)

    # Low community wall & winter courtyard trees NW of 2F retail strip (`ly = 46 .. 138`)
    wjst.box((-20.6, 94.0, 1.15), (0.38, 88.0, 2.05), p["stone_tan"])

    # Futong West Ave Summer Bike-Lane Corridor (`Ref_WJ_04_bikelane` @ `(964.9, 9313.5)`, heading `40.55 deg` -> local `+X` = `49.45 deg` CCW)
    ft = scope.child((964.9, 9313.5, 0.0), math.radians(49.45))
    ft.box((38.0, 4.45, 0.08), (165.0, 4.2, 0.16), p["sidewalk_paver"])
    _white_guardrail_line(ft, (-35.0, 15.5), (125.0, 15.5), p)
    ft.cylinder((6.25, 3.35, 0.15), (6.25, 3.35, 7.6), 0.165, p["curb_granite"], segments=12, r2=0.135)
    ft.box((4.85, 4.45, 1.35), (0.90, 1.45, 2.38), p["res_espresso"])
    for sh_u in (12.2, 31.5, 41.0):
        _bus_shelter(ft, p, (sh_u, 4.95, 0.16), 0.0)
    for ks, su in enumerate(range(-20, 102, 11)):
        is_hero_tree = 7 <= su <= 32
        is_dist = su < -14 or su > 46
        # Keep transit-island trees >= 6.2m XY clear of `Ref_WJ_04_bikelane (0,0)`, `Pano_C05_FT_R (-9.8,-0.6)` & `Est_C05_FT_F (22.7,1.2)`
        if not any(abs(float(su) - cam_u) < 6.4 for cam_u in (-9.8, 0.0, 22.7)):
            summer_sophora(ft.child((float(su), 3.45, 0.16)), Random(73000 + ks), p["bark"], p["twig_winter"], sum_leaves, scale=1.04, overhang_se=is_hero_tree, distant=is_dist)
        summer_sophora(ft.child((float(su) + 3.0, -8.2, 0.15)), Random(73200 + ks), p["bark"], p["twig_winter"], sum_leaves, scale=1.06, distant=is_dist)
    _spawn_parked_car_row(ft, p, (-18.0, -5.8), (110.0, -5.8), z0=0.0, spacing=6.4, seed=509, skip_ranges=((3.0, 14.5),))

    # -----------------------------------------------------------------------
    # C. FUTONG EAST AVE (`wj-soho`), FUAN WEST RD (`SV_01`), HONGTAI EAST ST (`wj-greenland`) & WANGJING EAST RD (`SV_04`)
    # -----------------------------------------------------------------------
    soho_st = scope.child((1788.0, 9372.6, 0.0), math.radians(22.37))
    # Continuous white Beijing central median guardrails (`京式白护栏`, `WJ_01_axis`!) pausing cleanly across Fuan East & Fuan West intersections
    _white_guardrail_line(soho_st, (2.40, -182.0), (2.40, -106.0), p, h_top=0.88, central_median=True)
    _white_guardrail_line(soho_st, (2.40, -84.0), (2.40, 48.0), p, h_top=0.88, central_median=True)
    _white_guardrail_line(soho_st, (2.40, 92.0), (2.40, 182.0), p, h_top=0.88, central_median=True)
    # East & west bike-lane / curbside white guardrails
    _white_guardrail_line(soho_st, (15.35, -175.0), (15.35, -106.0), p)
    _white_guardrail_line(soho_st, (15.35, -84.0), (15.35, 48.0), p)
    _white_guardrail_line(soho_st, (15.35, 92.0), (15.35, 185.0), p)
    _white_guardrail_line(soho_st, (-12.38, -82.0), (-12.38, -32.0), p, h_top=0.68)
    _white_guardrail_line(soho_st, (-12.38, 28.0), (-12.38, 50.0), p, h_top=0.58)

    # Custom 6-lane Futong East Ave markings, worn tire tracks, 4-way intersection crosswalks & lane arrows (`WJ_01_axis` & `C06-R`!)
    for x_yel in (2.24, 2.56):
        soho_st.quad((x_yel - 0.06, -185.0, 0.004), (x_yel + 0.06, -185.0, 0.004), (x_yel + 0.06, 185.0, 0.004), (x_yel - 0.06, 185.0, 0.004), p["paint_yellow"])
    for solid_sx in (-11.6, 15.05):
        soho_st.quad((solid_sx - 0.065, -185.0, 0.0038), (solid_sx + 0.065, -185.0, 0.0038), (solid_sx + 0.065, 185.0, 0.0038), (solid_sx - 0.065, 185.0, 0.0038), p["paint_white"])
    for wear_sx in (-9.8, -6.3, -2.8, 0.6, 4.1, 7.6, 11.1):
        soho_st.quad((wear_sx - 0.42, -180.0, 0.0018), (wear_sx + 0.42, -180.0, 0.0018), (wear_sx + 0.42, 180.0, 0.0018), (wear_sx - 0.42, 180.0, 0.0018), p["asphalt_wear"])
    for ly_s in range(-180, 180, 11):
        if (-106 <= ly_s <= -84) or (48 <= ly_s <= 92):
            continue
        for lx_s in (-8.1, -4.6, -1.1, 5.9, 9.4, 12.9):
            soho_st.quad((lx_s - 0.06, float(ly_s), 0.004), (lx_s + 0.06, float(ly_s), 0.004), (lx_s + 0.06, float(ly_s + 4.5), 0.004), (lx_s - 0.06, float(ly_s + 4.5), 0.004), p["paint_white"])
    for ay_s in (-135.0, -68.0, -24.0, 32.0, 118.0):
        _paint_lane_arrow(soho_st, 0.65, ay_s, -0.5 * math.pi, p, turn=1 if abs(ay_s + 68.0) < 1.0 else 0)
        _paint_lane_arrow(soho_st, -2.85, ay_s, -0.5 * math.pi, p, turn=0)
        _paint_lane_arrow(soho_st, -6.35, ay_s, -0.5 * math.pi, p, turn=-1 if abs(ay_s + 68.0) < 1.0 else 0)
        _paint_lane_arrow(soho_st, 4.15, ay_s + 8.0, 0.5 * math.pi, p, turn=1 if abs(ay_s - 32.0) < 1.0 else 0)
        _paint_lane_arrow(soho_st, 7.65, ay_s + 8.0, 0.5 * math.pi, p, turn=0)

    # Full 4-way zebra crosswalks, stop lines & overhead galvanized traffic-signal gantries at `ly=-95` (`WJ_01_axis`) and `ly=+70` (`C06-R`!)
    for int_y0, int_y1 in ((-105.0, -85.0), (50.0, 90.0)):
        soho_st.quad((-11.6, int_y1 + 0.8, 0.0042), (2.2, int_y1 + 0.8, 0.0042), (2.2, int_y1 + 1.25, 0.0042), (-11.6, int_y1 + 1.25, 0.0042), p["paint_white"])
        soho_st.quad((2.6, int_y0 - 1.25, 0.0042), (15.1, int_y0 - 1.25, 0.0042), (15.1, int_y0 - 0.8, 0.0042), (2.6, int_y0 - 0.8, 0.0042), p["paint_white"])
        for cw_y in (int_y0 - 4.8, int_y1 + 1.8):
            for cx_z in np.arange(-12.2, 16.5, 1.38):
                soho_st.quad((float(cx_z), cw_y, 0.004), (float(cx_z) + 0.64, cw_y, 0.004), (float(cx_z) + 0.64, cw_y + 3.6, 0.004), (float(cx_z), cw_y + 3.6, 0.004), p["paint_white"])
        for cw_x in (-16.8, 17.5):
            for cy_z in np.arange(int_y0 + 1.5, int_y1 - 1.5, 1.38):
                soho_st.quad((cw_x, float(cy_z), 0.004), (cw_x + 3.6, float(cy_z), 0.004), (cw_x + 3.6, float(cy_z) + 0.64, 0.004), (cw_x, float(cy_z) + 0.64, 0.004), p["paint_white"])

    # Traffic signal gantries across Futong East St (`ly = -84.5` seen ahead in `WJ_01_axis`; `ly = +49.5` in `C06-R`)
    for gy_pos, g_dir in ((-84.5, 1.0), (49.5, 1.0), (-105.5, -1.0), (90.5, -1.0)):
        gx_pole = -13.6 if g_dir > 0 else 18.2
        arm_span = 14.2 if g_dir > 0 else -14.2
        gsg = soho_st.child((gx_pole, gy_pos, 0.15))
        gsg.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.15), 0.17, p["galv_steel"], segments=10)
        for za in (5.95, 6.65):
            gsg.cylinder((0.0, 0.0, za), (arm_span, 0.0, za), 0.082, p["galv_steel"], segments=8)
        for frac_s in (0.36, 0.68, 0.92):
            sx_p = arm_span * frac_s
            gsg.box((sx_p, 0.0, 6.28), (1.02, 0.24, 0.34), p["dark_steel"])
            for l_off, em_k in ((-0.30, "red_emit"), (0.0, "amber_emit"), (0.30, "green_emit")):
                gsg.cylinder((sx_p + l_off, 0.13 * g_dir, 6.28), (sx_p + l_off, 0.16 * g_dir, 6.28), 0.09, p[em_k if l_off != 0.0 else "dark_steel"], segments=10)

    # Right-foreground cantilever signboard (`WJ_01_facade` sees `-Y` face!) & 38.5m lattice-platform cellular monopole (`WJ_01_axis` right!)
    cs = soho_st.child((-12.95, 18.2, 0.15))
    cs.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.1), 0.17, p["galv_steel"], segments=10)
    for za in (5.25, 6.55):
        cs.cylinder((0.0, 0.0, za), (5.6, 0.0, za), 0.085, p["galv_steel"], segments=8)
    cs.box((3.65, 0.0, 5.90), (3.78, 0.18, 2.16), p["sign_blue"])
    cs.text_3d("阜通东大街", (3.65, -0.11, 6.26), 0.34, p["sign_white"], local_yaw=0.0, max_width=2.9, bold=True, depth=0.02)
    cs.text_3d("望京街  阜安东路", (3.65, -0.11, 5.48), 0.25, p["sign_white"], local_yaw=0.0, max_width=3.2, depth=0.02)
    cs.text_3d("阜通东大街", (3.65, 0.11, 6.26), 0.34, p["sign_white"], local_yaw=math.pi, max_width=2.9, bold=True, depth=0.02)

    mp = soho_st.child((-18.5, -54.0, 0.15))
    mp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 38.5), 0.46, p["galv_steel"], segments=12, r2=0.22)
    for zr in (24.5, 30.5, 36.2):
        mp.cylinder((0.0, 0.0, zr - 0.10), (0.0, 0.0, zr + 0.10), 1.38, p["dark_steel"], segments=8)
        for ka in range(6):
            ang_a = math.radians(ka * 60.0)
            ax_a, ay_a = 1.42 * math.cos(ang_a), 1.42 * math.sin(ang_a)
            mp.box((ax_a, ay_a, zr + 0.15), (0.24, 0.16, 2.15), p["white_rail"], local_yaw=ang_a)

    # Dense mature 9.5–12.5m bare winter deciduous street trees lining BOTH sides of Futong East St (`WJ_01_axis`, `WJ_01_facade`, `C06-F/R`)
    so_trng = Random(74088)
    for kt, ty in enumerate(np.arange(-168.0, 174.0, 7.2)):
        ty_f = float(ty)
        if (-104.0 <= ty_f <= -85.0) or (50.0 <= ty_f <= 89.0):
            continue
        fine_w = -85.0 <= ty_f <= 52.0
        sc_w = 1.28 if abs(ty_f - 13.0) < 4.0 else so_trng.uniform(1.12, 1.30)
        winter_street_tree(
            soho_st.child((-14.1, ty_f, 0.15)),
            Random(74000 + kt),
            p["bark"],
            p["twig_winter"],
            scale=sc_w,
            fine_branches=fine_w,
            trunk_sides=12 if fine_w else 8,
            lime=p["lime_wash"],
        )
        fine_e = -95.0 <= ty_f <= 55.0
        winter_street_tree(
            soho_st.child((19.4, ty_f + 2.0, 0.15)),
            Random(74300 + kt),
            p["bark"],
            p["twig_winter"],
            scale=so_trng.uniform(1.12, 1.30),
            fine_branches=fine_e,
            trunk_sides=12 if fine_e else 8,
            lime=p["lime_wash"],
        )
    for yl in np.arange(-156.0, 168.0, 32.0):
        _avenue_lamp(soho_st, p, -13.8, float(yl), 0.15, 0.0)
        _avenue_lamp(soho_st, p, 19.2, float(yl) + 12.0, 0.15, 0.0)
    # High-poly wheeled GLB luxury sedans & maroon transit bus along Futong East Ave spawn via `pinned_traffic.json`!

    # Fuan West Rd Back-of-SOHO Streetscape (`SV_01_FuanWest_Back` @ `(1368.4, 9441.9)` looking East `97.91 deg`)
    _white_guardrail_line(scope, (1388.5, 9375.0), (1388.5, 9510.0), p, h_top=0.76)
    for zx_f in np.arange(1364.0, 1392.0, 1.4):
        scope.quad((float(zx_f), 9416.0, 0.004), (float(zx_f) + 0.65, 9416.0, 0.004), (float(zx_f) + 0.65, 9419.8, 0.004), (float(zx_f), 9419.8, 0.004), p["paint_white"])
    for kt_f, fn_y in enumerate(range(9380, 9512, 11)):
        winter_street_tree(scope.child((1395.2, float(fn_y), 0.15)), Random(74600 + kt_f), p["bark"], p["twig_winter"], scale=1.04, fine_branches=(9405 <= fn_y <= 9475), lime=p["lime_wash"])
    bike_colors = (pk_pal["sun"], pk_pal["bike_cyan"], pk_pal["blue"])
    for kb_f in range(14):
        shared_cycle(
            scope.child((1394.6, 9424.0 + kb_f * 1.15, 0.15), 0.05 * ((kb_f % 3) - 1)),
            pk_pal,
            bike_colors[kb_f % 3],
            electric=(kb_f % 4 == 0),
        )
    _spawn_parked_car_row(scope, p, (1391.2, 9382.0), (1391.2, 9505.0), z0=0.0, spacing=7.4, seed=608, skip_ranges=((30.0, 44.0),))

    # Hongtai East St (`wj-greenland`, `origin=(2051.3, 9715.3)`, `rotation_deg=-43.09`, `+X` = SE)
    gl_st = scope.child((2051.3, 9715.3, 0.0), math.radians(-43.09))
    # Continuous 4-stripe orange-white centerline (`ly = 3.55`) + white dashed lane dividers & yellow-white bullnose island (`ly = 12.4`)
    for ly_o, mk in ((3.16, "paint_white"), (3.42, "paint_yellow"), (3.68, "paint_yellow"), (3.94, "paint_white")):
        gl_st.quad((-45.0, ly_o - 0.06, 0.004), (205.0, ly_o - 0.06, 0.004), (205.0, ly_o + 0.06, 0.004), (-45.0, ly_o + 0.06, 0.004), p[mk])
    for wear_gy in (-2.2, 1.4, 5.4, 9.0, 14.2):
        gl_st.quad((-40.0, wear_gy - 0.40, 0.0018), (200.0, wear_gy - 0.40, 0.0018), (200.0, wear_gy + 0.40, 0.0018), (-40.0, wear_gy + 0.40, 0.0018), p["asphalt_wear"])
    for lx_d in range(-40, 200, 11):
        for ly_d in (-0.2, 7.2, 10.6):
            gl_st.quad((float(lx_d), ly_d - 0.06, 0.004), (float(lx_d + 4.4), ly_d - 0.06, 0.004), (float(lx_d + 4.4), ly_d + 0.06, 0.004), (float(lx_d), ly_d + 0.06, 0.004), p["paint_white"])
    for ax_g in (20.0, 62.0, 104.0):
        _paint_lane_arrow(gl_st, ax_g, 1.5, 0.0, p, turn=0)
        _paint_lane_arrow(gl_st, ax_g, -2.0, 0.0, p, turn=-1 if ax_g > 90.0 else 0)
        _paint_lane_arrow(gl_st, ax_g + 8.0, 5.5, math.pi, p, turn=0)
    for kb in range(88):
        xb = 9.6 + kb * 2.0
        gl_st.box((xb + 1.0, 12.4, 0.09), (1.96, 1.15, 0.18), p["paint_yellow" if kb % 2 == 0 else "paint_white"])
    _white_guardrail_line(gl_st, (-7.2, 19.5), (-7.2, 185.0), p)

    # Blue 3-lane overhead directional sign gantry in middle distance of `Ref_WJ_02_axis` (`lx = 100.0`)
    ht_g = gl_st.child((100.0, 13.0, 0.15))
    ht_g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.3), 0.18, p["galv_steel"], segments=10)
    for za in (5.35, 6.75):
        ht_g.cylinder((0.0, 0.0, za), (0.0, -9.8, za), 0.088, p["galv_steel"], segments=8)
    ht_g.box((-0.10, -5.0, 6.05), (0.07, 4.85, 2.25), p["sign_blue"])
    ht_g.box((-0.14, -5.0, 6.05), (0.02, 4.72, 2.12), p["sign_blue"])
    ht_g.text_3d("望京东路   广泽路", (-0.17, -5.0, 6.50), 0.31, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=4.2, bold=True, depth=0.02)
    ht_g.text_3d("↑    ↑    ↱", (-0.17, -5.0, 5.58), 0.42, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=3.8, bold=True, depth=0.02)

    # Futong East x Hongtai East CBD Gateway Crosswalks (`SV_03` @ `(1917.6, 9806.5)`)
    sv3 = scope.child((1938.0, 9816.0, 0.0), math.radians(-43.09))
    for zy_c in np.arange(-12.0, 14.0, 1.4):
        sv3.quad((-4.0, float(zy_c), 0.004), (0.0, float(zy_c), 0.004), (0.0, float(zy_c) + 0.65, 0.004), (-4.0, float(zy_c) + 0.65, 0.004), p["paint_white"])

    # SW cantilevered `"宏泰东街 / 远安路"` directional sign (`C07-R` right!)
    sw_s = gl_st.child((42.5, -7.2, 0.15))
    sw_s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.155, p["galv_steel"], segments=10)
    for za in (4.85, 6.05):
        sw_s.cylinder((0.0, 0.0, za), (0.0, 4.4, za), 0.075, p["galv_steel"], segments=8)
    sw_s.box((-0.05, 2.85, 5.45), (0.05, 3.2, 1.92), p["sign_blue"])
    sw_s.text_3d("宏泰东街", (-0.10, 2.85, 5.85), 0.30, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=2.5, depth=0.02)
    sw_s.text_3d("远安路", (-0.10, 2.85, 5.15), 0.26, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=2.1, depth=0.02)

    # White streetlamp poles & dense bare winter sophora street trees in front of Greenland hoarding & SW sidewalk (`WJ_02_facade`, `WJ_02_axis`, `C07-F`, `WJ_detail_02`!)
    for lx_l in (-14.0, 12.0, 36.0, 62.0, 88.0, 116.0, 146.0):
        _avenue_lamp(gl_st, p, lx_l, 12.4 if lx_l > 0 else -6.8, 0.18, 0.5 * math.pi, white_pole=True)
    gl_trng = Random(75077)
    for kt, tx in enumerate(np.arange(11.5, 185.0, 6.4)):
        fine = float(tx) < 96.0
        winter_street_tree(
            gl_st.child((float(tx), 18.85, 0.16)),
            Random(75000 + kt),
            p["bark"],
            p["twig_ochre"],
            scale=gl_trng.uniform(1.12, 1.28) if fine else 1.04,
            fine_branches=fine,
            trunk_sides=12 if fine else 8,
            lime=p["lime_wash"],
        )
    for kt, tx in enumerate(np.arange(-26.0, 185.0, 6.8)):
        fine_sw = -10.0 <= float(tx) <= 95.0
        winter_street_tree(
            gl_st.child((float(tx), -7.45, 0.15)),
            Random(75300 + kt),
            p["bark"],
            p["twig_winter"],
            scale=gl_trng.uniform(1.10, 1.26) if fine_sw else 1.02,
            fine_branches=fine_sw,
            trunk_sides=12 if fine_sw else 8,
            lime=p["lime_wash"],
        )
    # High-poly wheeled GLB parked SUVs/sedans & delivery courier along Hongtai East St spawn via `pinned_traffic.json`!

    # Wangjing East Rd Foreground Streetscape in front of Poly International Plaza (`SV_04` @ `(2626.0, 9379.0)` looking West `258.5 deg`!)
    wje = scope.child((2604.0, 9375.0, 0.0), math.radians(-11.5))
    _white_guardrail_line(wje, (-6.2, -75.0), (-6.2, 85.0), p, h_top=0.76)
    for zx_p in np.arange(-12.0, 16.0, 1.4):
        wje.quad((float(zx_p), -18.0, 0.004), (float(zx_p) + 0.65, -18.0, 0.004), (float(zx_p) + 0.65, -14.2, 0.004), (float(zx_p), -14.2, 0.004), p["paint_white"])
    for kt_p, py_t in enumerate(range(-65, 80, 10)):
        _tree_with_wooden_tripod(wje, p, (-11.2, float(py_t), 0.15), seed=76000 + kt_p, scale=1.04, fine=(-35 <= py_t <= 45))
        # Keep east-curb trees clear of `SV_04_WangjingEast_Poly` camera at `wje (22.3, 8.3)`
        if not (-4 <= py_t <= 18):
            _tree_with_wooden_tripod(wje, p, (18.5, float(py_t), 0.15), seed=76200 + kt_p, scale=0.98, fine=False)
    for ly_p in (-48.0, -12.0, 24.0, 60.0):
        _avenue_lamp(wje, p, -10.6, ly_p, 0.15, 0.0, white_pole=True)
    _spawn_parked_car_row(wje, p, (-8.6, 72.0), (-8.6, -62.0), z0=0.0, spacing=7.6, seed=718, skip_ranges=((82.0, 96.0),))


# ---------------------------------------------------------------------------
# 3. Vectorized Multi-Story Architectural Builder for All 815 Tier-2/Tier-3 Buildings
# ---------------------------------------------------------------------------

def build_all_corridor_and_fabric_buildings(ir: Any, p: Dict[str, Any], buildings: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    """Construct 100% fenestrated, multi-story architectural buildings across the entire 3.2x2.5km Wangjing district."""
    corridor_sc = ir.batch("wangjing_tier2_corridor_buildings", category="core")
    fabric_sc = ir.batch("wangjing_tier3_fabric_buildings", category="core")
    n_corridor = 0
    n_fabric = 0

    for b in buildings:
        if b["tier"] == "hero":
            continue
        is_corr = b["tier"] == "corridor"
        sc = corridor_sc if is_corr else fabric_sc
        _extrude_architectural_building(sc, p, b, detailed=is_corr)
        if is_corr:
            n_corridor += 1
        else:
            n_fabric += 1

    return {
        "corridor_built": n_corridor,
        "fabric_built": n_fabric,
        "corridor_faces": corridor_sc.buf.num_faces,
        "fabric_faces": fabric_sc.buf.num_faces,
    }


def _extrude_architectural_building(scope: Any, p: Dict[str, Any], b: Dict[str, Any], detailed: bool) -> None:
    poly = b["poly"]
    h = max(4.2, float(b["height_m"]))
    style = b["style"]
    nm = (b.get("name") or "").strip()
    rng = Random(b["id"])

    parts = [orient(pt, sign=1.0) for pt in s.get_parts(poly) if isinstance(pt, Polygon) and pt.area >= 24.0]
    if not parts:
        return
    main_part = max(parts, key=lambda g: g.area)

    is_curtain = style in ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass")
    is_mall = style in ("mall_warm_stone", "mall_charcoal")

    if style == "cbd_glass_silver":
        wall_m, trim_m, gls_bank = p["cbd_alu"], p["cbd_alu"], p["glass_silver"]
    elif style == "cbd_glass_dark":
        wall_m, trim_m, gls_bank = p["cbd_charcoal"], p["cbd_alu"], p["glass_dark"]
    elif style == "office_stone_glass":
        wall_m, trim_m, gls_bank = p["stone_warm"], p["stone_tan"], p["glass_silver"]
    elif style == "mall_warm_stone":
        wall_m, trim_m, gls_bank = p["stone_warm"], p["stone_tan"], p["glass_silver"]
    elif style == "mall_charcoal":
        wall_m, trim_m, gls_bank = p["cbd_charcoal"], p["cbd_alu"], p["glass_dark"]
    elif style == "res_xiyuan_white":
        wall_m, trim_m, gls_bank = p["res_white"], p["res_white_trim"], p["glass_apt"]
    elif style == "res_donghuwan_brown":
        wall_m, trim_m, gls_bank = p["res_brown"], p["res_brown_tan"], p["glass_apt"]
    elif style == "res_poly_striped":
        wall_m, trim_m, gls_bank = p["poly_taupe"], p["poly_ledge"], p["glass_apt"]
    elif style == "res_baoxing_espresso":
        wall_m, trim_m, gls_bank = p["res_espresso"], p["res_white"], p["glass_apt"]
    elif style == "industrial_brick":
        wall_m, trim_m, gls_bank = p["brick_1950s"], p["brick_trim"], p["glass_dark"]
    elif style == "school_cream":
        wall_m, trim_m, gls_bank = p["school_cream"], p["school_red"], p["glass_apt"]
    else:  # res_warm_beige
        wall_m, trim_m, gls_bank = p["res_beige"], p["res_beige_dk"], p["glass_apt"]

    for part in parts:
        simp = part.simplify(0.35, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon):
            simp = part

        if is_curtain:
            # Curtain-wall tower: granite base + dark recessed core + glass curtain + horizontal spandrel bands + vertical mullions
            core_p = simp.buffer(-0.42, join_style=2)
            if not core_p.is_empty:
                scope.extrude_shapely(core_p, 0.14, h - 0.25, wall_mat=p["interior_dark"], top_mat=p["roof_dark"])
            scope.extrude_shapely(simp, 0.0, 0.95, wall_mat=p["plinth_stone"], top_mat=None)
            gmat = gls_bank[rng.randrange(len(gls_bank))]
            scope.extrude_shapely(simp, 0.95, h - 0.45, wall_mat=gmat, top_mat=p["roof_dark"])

            fl_h = 4.0 if h > 40.0 else 3.8
            band_step = 1 if detailed else 2
            spandrel_ring = simp.buffer(0.08 if detailed else 0.06, join_style=2)
            zf = 4.5
            fl_i = 0
            while zf < h - 1.2:
                if fl_i % band_step == 0:
                    sp_h = 0.34 if (detailed and style == "office_stone_glass") else 0.22
                    scope.extrude_shapely(spandrel_ring, zf - sp_h, zf + sp_h, wall_mat=wall_m, top_mat=trim_m if detailed else None)
                zf += fl_h
                fl_i += 1
            scope.extrude_shapely(spandrel_ring, h - 0.75, h + 0.22, wall_mat=wall_m if style == "office_stone_glass" else trim_m, top_mat=trim_m)

            # Vertical mullions / stone piers along exterior edges >= 5.5 m
            coords = list(simp.exterior.coords)
            mull_pitch = (3.6 if style == "office_stone_glass" else 3.0) if detailed else 5.5
            pier_w = 0.42 if (detailed and style == "office_stone_glass") else 0.16
            pier_d = 0.30 if (detailed and style == "office_stone_glass") else 0.18
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = math.hypot(x1 - x0, y1 - y0)
                if el < 5.5:
                    continue
                nx, ny = (y1 - y0) / el, -(x1 - x0) / el
                eyaw = math.atan2(y1 - y0, x1 - x0)
                n_m = max(2, int(round(el / mull_pitch)))
                for km in range(n_m + 1):
                    t = km / n_m
                    mx = x0 + (x1 - x0) * t + 0.10 * nx
                    my = y0 + (y1 - y0) * t + 0.10 * ny
                    scope.box((mx, my, 0.5 * h), (pier_w, pier_d, h), wall_m if style == "office_stone_glass" else trim_m, local_yaw=eyaw)
        else:
            # Masonry / stone residential, school, or commercial block with vertical & horizontal window bays + cornice + crown
            plinth_h = min(3.8, h * 0.22) if not is_mall else min(4.8, h * 0.25)
            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plinth_stone"] if not is_mall else trim_m, top_mat=None)

            # Special white upper crown floors on tall `res_donghuwan_brown` towers (`WJ_02_axis` right `融科橄榄城` & `C07-R` & `C08-F`!)
            has_white_top = style == "res_donghuwan_brown" and h >= 54.0
            body_top = h - 7.8 if has_white_top else h
            scope.extrude_shapely(simp, plinth_h, body_top, wall_mat=wall_m, top_mat=None if has_white_top else p["roof_dark"])
            if has_white_top:
                scope.extrude_shapely(simp, body_top, h, wall_mat=p["res_white"], top_mat=p["roof_dark"])

            # Horizontal stringcourses / per-floor balcony ledges & roof parapet coping
            trim_ring = simp.buffer(0.10 if style in ("res_poly_striped", "res_donghuwan_brown") else 0.08, join_style=2)
            fl_h = 4.5 if is_mall else 3.05
            band_every = 1 if style in ("res_baoxing_espresso", "res_poly_striped") else (2 if (detailed and style == "res_donghuwan_brown") else (3 if detailed else 5))
            zf = plinth_h + fl_h * band_every
            while zf < h - 1.5:
                scope.extrude_shapely(trim_ring, zf - 0.11, zf + 0.11, wall_mat=trim_m, top_mat=None)
                zf += fl_h * band_every
            scope.extrude_shapely(trim_ring, h - 0.42, h + 0.24, wall_mat=trim_m, top_mat=trim_m)

            # Articulated reddish-brown residential towers (`融科橄榄城 / 东湖湾`, `WJ_02_axis` right & `C07-R` & `C08-F`!):
            # 3D projecting bay-window & recessed dark balcony stacks + tan stone pilasters + stepped crown frame!
            if detailed and style == "res_donghuwan_brown" and h >= 36.0:
                bcoords = list(simp.exterior.coords)
                for bi_e in range(len(bcoords) - 1):
                    bx0, by0 = bcoords[bi_e]
                    bx1, by1 = bcoords[bi_e + 1]
                    bel = math.hypot(bx1 - bx0, by1 - by0)
                    if bel < 7.5:
                        continue
                    bnx, bny = (by1 - by0) / bel, -(bx1 - bx0) / bel
                    beyaw = math.atan2(by1 - by0, bx1 - bx0)
                    n_stacks = max(2, int(round((bel - 2.0) / 6.2)))
                    bay_z_h = body_top - plinth_h - 0.4
                    bay_z_c = plinth_h + 0.5 * bay_z_h
                    for ks in range(n_stacks):
                        tf_s = (ks + 0.5) / n_stacks
                        sx_c = bx0 + (bx1 - bx0) * tf_s
                        sy_c = by0 + (by1 - by0) * tf_s
                        if ks % 2 == 0:
                            # Projecting reddish-brown & tan bay-window column with dark apartment glazing
                            scope.box((sx_c + 0.24 * bnx, sy_c + 0.24 * bny, bay_z_c), (2.25, 0.54, bay_z_h), wall_m, local_yaw=beyaw)
                            scope.box((sx_c + 0.52 * bnx, sy_c + 0.52 * bny, bay_z_c), (1.72, 0.06, bay_z_h - 0.5), gls_bank[ks % len(gls_bank)], local_yaw=beyaw)
                            for side_p in (-1.05, 1.05):
                                px_t = sx_c + side_p * math.cos(beyaw) + 0.28 * bnx
                                py_t = sy_c + side_p * math.sin(beyaw) + 0.28 * bny
                                scope.box((px_t, py_t, 0.5 * (h + plinth_h)), (0.34, 0.58, h - plinth_h + 0.4), trim_m, local_yaw=beyaw)
                        else:
                            # Recessed dark glazed balcony loggia with horizontal tan balustrade slabs every 2 floors
                            scope.box((sx_c + 0.06 * bnx, sy_c + 0.06 * bny, bay_z_c), (2.40, 0.14, bay_z_h), p["cbd_charcoal"], local_yaw=beyaw)
                            z_bal = plinth_h + 1.05
                            while z_bal < body_top - 1.2:
                                scope.box((sx_c + 0.22 * bnx, sy_c + 0.22 * bny, z_bal), (2.38, 0.36, 0.92), trim_m, local_yaw=beyaw)
                                z_bal += fl_h

            # Articulated Poly Central Park fallback (`res_poly_striped`):
            if style == "res_poly_striped":
                pcoords = list(simp.exterior.coords)
                for pi_e in range(len(pcoords) - 1):
                    px0, py0 = pcoords[pi_e]
                    px1, py1 = pcoords[pi_e + 1]
                    pel = math.hypot(px1 - px0, py1 - py0)
                    if pel < 6.0:
                        continue
                    pnx, pny = (py1 - py0) / pel, -(px1 - px0) / pel
                    peyaw = math.atan2(py1 - py0, px1 - px0)
                    portal_fracs = (0.0, 0.26, 0.64, 1.0) if pel >= 22.0 else (0.0, 0.48, 1.0)
                    for kp_idx, tp_i in enumerate(portal_fracs):
                        is_edge = kp_idx in (0, len(portal_fracs) - 1)
                        pw_col = 1.45 if is_edge else 1.15
                        cx_f = px0 + (px1 - px0) * tp_i + 0.18 * pnx
                        cy_f = py0 + (py1 - py0) * tp_i + 0.18 * pny
                        scope.box(
                            (cx_f, cy_f, 0.5 * (h + plinth_h)),
                            (pw_col, 0.48, h - plinth_h + 0.6),
                            p["poly_frame"],
                            local_yaw=peyaw,
                        )
                    for pa_f, pb_f, cr_h in ((0.0, 0.26, 3.6), (0.64, 1.0, 4.4)) if pel >= 22.0 else ((0.0, 0.48, 3.4),):
                        f_mid = 0.5 * (pa_f + pb_f)
                        span_p = (pb_f - pa_f) * pel + 1.2
                        for end_f in (pa_f, pb_f):
                            scope.box(
                                (px0 + (px1 - px0) * end_f + 0.18 * pnx, py0 + (py1 - py0) * end_f + 0.18 * pny, h + 0.5 * cr_h),
                                (1.25, 0.52, cr_h),
                                p["poly_frame"],
                                local_yaw=peyaw,
                            )
                        scope.box(
                            (px0 + (px1 - px0) * f_mid + 0.18 * pnx, py0 + (py1 - py0) * f_mid + 0.18 * pny, h + cr_h - 0.32),
                            (span_p, 0.56, 0.64),
                            p["poly_frame"],
                            local_yaw=peyaw,
                        )

            # Glazed window bays on every exterior edge >= 4.8 m
            coords = list(simp.exterior.coords)
            bay_pitch = 4.0 if not is_mall else 6.2
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = math.hypot(x1 - x0, y1 - y0)
                if el < 4.8:
                    continue
                ux, uy = (x1 - x0) / el, (y1 - y0) / el
                nx, ny = uy, -ux  # CCW exterior outward normal
                n_bays = max(1, int(round((el - 1.4) / bay_pitch)))
                win_w = min(2.2 if not is_mall else 4.2, (el - 1.2) / n_bays * 0.58)
                if is_mall and h >= 10.0:
                    p_a = (x0 + 0.8 * ux + 0.05 * nx, y0 + 0.8 * uy + 0.05 * ny)
                    p_b = (x1 - 0.8 * ux + 0.05 * nx, y1 - 0.8 * uy + 0.05 * ny)
                    scope.quad((p_a[0], p_a[1], 0.35), (p_b[0], p_b[1], 0.35), (p_b[0], p_b[1], min(4.1, h - 0.8)), (p_a[0], p_a[1], min(4.1, h - 0.8)), gls_bank[0])

                if detailed and h <= 95.0:
                    n_fl = max(1, int((h - plinth_h - 0.8) // fl_h))
                    for kb in range(n_bays):
                        tc = (kb + 0.5) / n_bays
                        cx_w = x0 + (x1 - x0) * tc + 0.05 * nx
                        cy_w = y0 + (y1 - y0) * tc + 0.05 * ny
                        ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                        bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                        gm = gls_bank[(kb + i) % len(gls_bank)]
                        for fl in range(n_fl):
                            wz0 = plinth_h + 0.45 + fl * fl_h
                            wz1 = min(h - 0.65, wz0 + fl_h * 0.60)
                            if wz1 > wz0 + 0.3:
                                scope.quad((ax, ay, wz0), (bx, by, wz0), (bx, by, wz1), (ax, ay, wz1), gm)
                else:
                    for kb in range(n_bays):
                        tc = (kb + 0.5) / n_bays
                        cx_w = x0 + (x1 - x0) * tc + 0.04 * nx
                        cy_w = y0 + (y1 - y0) * tc + 0.04 * ny
                        ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                        bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                        gm = gls_bank[(kb + i) % len(gls_bank)]
                        if h - 0.8 > plinth_h + 0.5:
                            scope.quad((ax, ay, plinth_h + 0.5), (bx, by, plinth_h + 0.5), (bx, by, h - 0.8), (ax, ay, h - 0.8), gm)

    # Rooftop mechanical penthouse / Xiyuan-4 open twin-arch crown + named landmark 3D rooftop signage!
    c = main_part.centroid
    mrr = orient(main_part.minimum_rotated_rectangle, sign=1.0)
    mcoords = list(mrr.exterior.coords)[:-1]
    if len(mcoords) >= 4:
        e0x, e0y = mcoords[1][0] - mcoords[0][0], mcoords[1][1] - mcoords[0][1]
        e1x, e1y = mcoords[2][0] - mcoords[1][0], mcoords[2][1] - mcoords[1][1]
        lw, ld = math.hypot(e0x, e0y), math.hypot(e1x, e1y)
        yaw = math.atan2(e0y, e0x)
        if lw < ld:
            lw, ld = ld, lw
            yaw = math.atan2(e1y, e1x)

        if h >= 28.0 and min(lw, ld) >= 12.0:
            if style == "res_xiyuan_white" and h >= 64.0:
                rsc = scope.child((c.x, c.y, h), yaw)
                rsc.box((0.0, 0.0, 2.4), (min(9.0, lw * 0.26), min(9.0, ld * 0.42), 4.8), wall_m)
                for side in (-1.0, 1.0):
                    xo = side * min(13.5, lw * 0.36)
                    xi = side * min(4.5, lw * 0.13)
                    rsc.box((xo, 0.0, 1.6), (0.85, 1.5, 3.2), wall_m)
                    rsc.beam((xo, 0.0, 3.1), (xi, 0.0, 4.5), 1.3, 0.6, wall_m)
            elif style == "res_baoxing_espresso":
                rsc = scope.child((c.x, c.y, h), yaw)
                for sx_b in (-0.24 * lw, 0.24 * lw):
                    rsc.box((sx_b, 0.0, 2.0), (min(8.5, lw * 0.22), min(8.0, ld * 0.46), 4.0), wall_m)
                    rsc.box((sx_b, 0.0, 4.15), (min(9.0, lw * 0.24), min(8.5, ld * 0.49), 0.30), trim_m)
            elif style == "res_donghuwan_brown" and h >= 54.0:
                rsc = scope.child((c.x, c.y, h), yaw)
                rsc.box((0.0, 0.0, 1.9), (min(13.0, lw * 0.42), min(9.5, ld * 0.44), 3.8), p["res_white"])
                rsc.box((0.0, 0.0, 3.95), (min(14.0, lw * 0.45), min(10.2, ld * 0.48), 0.32), trim_m)
            else:
                scope.box((c.x, c.y, h + 1.4), (min(14.0, lw * 0.38), min(10.0, ld * 0.38), 2.8), trim_m if not is_curtain else p["cbd_charcoal"], local_yaw=yaw)

        # Crisp 3D CJK rooftop brand sign on major named Wangjing towers & malls (`方恒国际`, `戴姆勒大厦`, `宝星国际`, `望京银峰`, `嫣然天使`, etc.)
        sign_keywords = ("大厦", "中心", "MALL", "新天地", "新荟城", "广场", "国际", "酒店", "百货", "银峰", "方恒", "宝星", "戴姆勒", "嫣然", "融科")
        if detailed and nm and any(k in nm for k in sign_keywords):
            clean_nm = nm.split("(")[0].strip()
            if len(clean_nm) > 7 and "医院" in clean_nm:
                clean_nm = clean_nm.replace("儿童", "")
            if len(clean_nm) <= 9:
                txt_h = min(2.45, max(1.25, h * 0.028))
                sign_mat = p["sign_white"] if is_curtain else p["sign_gold"]
                for face_yaw, span_w, half_d in ((yaw, lw, 0.5 * ld), (yaw + math.pi, lw, 0.5 * ld)):
                    scope.child((c.x, c.y, h - 2.1), face_yaw).text_3d(
                        clean_nm,
                        (0.0, -half_d - 0.22, 0.0),
                        txt_h,
                        sign_mat,
                        local_yaw=0.0,
                        max_width=span_w * 0.74,
                        bold=True,
                        depth=0.12,
                    )
                if h >= 50.0 and ld >= 22.0:
                    for side_yaw in (yaw + 0.5 * math.pi, yaw - 0.5 * math.pi):
                        scope.child((c.x, c.y, h - 2.1), side_yaw).text_3d(
                            clean_nm,
                            (0.0, -0.5 * lw - 0.22, 0.0),
                            txt_h * 0.92,
                            sign_mat,
                            local_yaw=0.0,
                            max_width=ld * 0.74,
                            bold=True,
                            depth=0.12,
                        )
