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
        "asphalt_main": m("asphalt_road_main", "#4b4e53", "asphalt", rough=0.83, tile_m=6.0),
        "asphalt_wear": m("asphalt_road_wear", "#3f4247", "asphalt", rough=0.74, tile_m=4.0),
        "bikelane_red": m("bikelane_red", "#7e3c34", "asphalt", rough=0.80, tile_m=3.0),
        "sidewalk_paver": m("sidewalk_paver", "#96938c", "plain", rough=0.80, tile_m=2.0),
        "curb_granite": m("curb_granite", "#89867f", "plain", rough=0.76, tile_m=1.5),
        "subgrade": m("subgrade", "#413f3b", "plain", rough=0.92, tile_m=8.0),
        "park_grass": m("park_grass", "#4d6b3c", "plain", rough=0.86, tile_m=6.0),
        "courtyard_lawn": m("courtyard_lawn", "#567044", "plain", rough=0.86, tile_m=5.0),
        "park_winter_lawn": m("park_winter_lawn", "#5e6849", "plain", rough=0.86, tile_m=6.0),
        "river_water": m("river_water", "#2b5263", "facade_glass", rough=0.08, metal=0.35),
        "river_bank": m("river_bank", "#747672", "plain", rough=0.80),
        # Markings, medians, guardrails & gantries
        "paint_white": m("paint_white", "#e2dfd5", "paint", rough=0.45),
        "paint_yellow": m("paint_double_yellow", "#dca434", "paint", rough=0.44),
        "median_teal": m("median_teal", "#27414b", "paint", rough=0.58),
        "white_rail": m("white_rail", "#eaedf0", "paint", rough=0.34, metal=0.16),
        "galv_steel": m("galv_steel", "#b5bcc3", "metal", rough=0.34, metal=0.68),
        "dark_steel": m("dark_steel", "#2a3037", "metal", rough=0.44, metal=0.50),
        "sign_blue": m("sign_blue", "#1b56a6", "paint", rough=0.32),
        "sign_white": m("sign_white", "#f3f4f0", "paint", rough=0.32),
        "lamp_emit": m("lamp_emit", "#f8f0d8", "plain", rough=0.25, emit=0.80),
        "amber_emit": m("amber_emit", "#f5a623", "plain", rough=0.24, emit=1.05),
        "red_emit": m("red_emit", "#d62828", "plain", rough=0.24, emit=0.85),
        "bus_glass": m("bus_glass", "#5b7a85", "glass", rough=0.12),
        "ad_crimson": m("ad_crimson", "#9c2828", "paint", rough=0.38, emit=0.24),
        "ad_cream": m("ad_cream", "#eae2ce", "plain", rough=0.38, emit=0.28),
        # Trees & hedges (`leaf` names match `_LEAF_RE` in mesh_exporter; `foliage_lod_radius_m=4500` preserves all!)
        "bark": m("tree_bark", "#5a5045", "plain", rough=0.88),
        "twig_winter": m("winter_branch_wood", "#786b5c", "plain", rough=0.84),
        "twig_ochre": m("ochre_branch_wood", "#b59363", "plain", rough=0.80),
        "hedge0": m("hedge0_leaf", "#2d4226", "leaf", rough=0.78),
        "hedge1": m("hedge1_leaf", "#3e5632", "leaf", rough=0.75),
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
        courtyard_lawns = (
            s.union_all(compound_zones)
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

def _white_guardrail_line(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], h_top: float = 0.76) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.0:
        return
    n_bays = max(1, int(round(L / 2.6)))
    for i in range(n_bays):
        t0, t1 = i / n_bays, (i + 1) / n_bays
        xa, ya = p0[0] + dx * t0, p0[1] + dy * t0
        xb, yb = p0[0] + dx * t1, p0[1] + dy * t1
        scope.box((xa, ya, 0.5 * h_top + 0.03), (0.06, 0.06, h_top), p["white_rail"])
        scope.beam((xa, ya, 0.16), (xb, yb, 0.16), 0.035, 0.035, p["white_rail"])
        scope.beam((xa, ya, h_top), (xb, yb, h_top), 0.042, 0.042, p["white_rail"])
        for pk in range(1, 5):
            tp = t0 + (t1 - t0) * (pk / 5.0)
            px, py = p0[0] + dx * tp, p0[1] + dy * tp
            scope.cylinder((px, py, 0.16), (px, py, h_top - 0.01), 0.014, p["white_rail"], segments=6)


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
    # A. GUANGSHUN NORTH ST & WANGJING NORTH RD INTERSECTION (`wj-huacai`, `WJ_03_axis`, `SV_05`)
    # -----------------------------------------------------------------------
    # Continuous teal-blue median barrier wall + trimmed green boxwood hedge (`N = 10540 .. 11360`, pausing at intersections!)
    gs_segments = ((10545.0, 10736.0), (10768.0, 11060.0), (11092.0, 11355.0))
    for idx_g, (n0, n1) in enumerate(gs_segments):
        span = n1 - n0
        mid_n = 0.5 * (n0 + n1)
        scope.box((405.8, mid_n, 0.25), (0.62, span, 0.50), p["median_teal"])
        scope.box((407.1, mid_n, 0.52), (1.85, span - 0.4, 0.78), p["hedge0"])
        # Outer east roadside greenbelt hedge (`E = 423.0`)
        scope.box((422.8, mid_n, 0.50), (1.45, span - 6.0, 0.82), p["hedge1"])
        for k_t, tn in enumerate(np.arange(n0 + 10.0, n1 - 8.0, 13.5)):
            fine = 10890.0 <= tn <= 11130.0
            if not (10975.0 <= float(tn) <= 10984.5):
                winter_street_tree(scope.child((422.8, float(tn), 0.15)), Random(71000 + idx_g * 100 + k_t), p["bark"], p["twig_winter"], scale=0.95, fine_branches=fine)
            winter_street_tree(scope.child((386.8, float(tn), 0.15)), Random(71500 + idx_g * 100 + k_t), p["bark"], p["twig_winter"], scale=0.94, fine_branches=fine)
        for ln in np.arange(n0 + 14.0, n1 - 10.0, 32.0):
            _avenue_lamp(scope, p, 421.8, float(ln), 0.15, 0.0, white_pole=True)
            _avenue_lamp(scope, p, 387.8, float(ln), 0.15, 0.0, white_pole=True)

    # Lush Evergreen Conifer Grove (`松柏林`):
    # Multi-station triangulated between `Ref_WJ_03_facade (E=399.2)` and `Est_C08_D (E=417.5, N=10980.7 -> 98 deg)`:
    # Sits on the central median (`E=407.1, N=10953..10968`, west of Est_C08_D!) + NW corner (`E=426..435, N=10988..11005`),
    # giving `Ref_WJ_03_facade` its lush dark-green left foreground pines while keeping `Est_C08_D` 100% unobstructed!
    huacai_pines = (
        (407.1, 10953.5, 6.8),
        (407.3, 10957.8, 7.6),
        (406.9, 10962.2, 7.4),
        (407.2, 10966.8, 6.6),
        (425.6, 10988.5, 8.6),
        (426.2, 10994.5, 9.2),
        (426.8, 11000.5, 8.4),
        (431.2, 10991.5, 8.8),
        (432.0, 10998.0, 8.0),
    )
    for kp, (pe, pn, ph) in enumerate(huacai_pines):
        evergreen_cypress(scope.child((pe, pn, 0.15)), Random(71800 + kp), p["bark"], pines, height=ph, radius=2.05)
    scope.box((427.0, 10994.5, 0.72), (3.2, 16.0, 1.15), p["hedge0"])
    _bus_shelter(scope, p, (423.2, 10912.0, 0.15), -0.5 * math.pi)
    _bus_shelter(scope, p, (385.5, 10925.0, 0.15), 0.5 * math.pi)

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
    _white_guardrail_line(wjst, (5.42, -95.0), (5.42, 148.0), p)
    # Clean flat red bike-lane surface strictly outside `lx = 5.42` guardrail so guardrail base has zero red bleeding
    wjst.quad((5.72, -95.0, 0.0025), (8.32, -95.0, 0.0025), (8.32, 148.0, 0.0025), (5.72, 148.0, 0.0025), p["bikelane_red"])
    # Custom double-yellow centerline & white lane dashes along Wangjing St
    for x_off in (-1.36, -1.04):
        wjst.quad((x_off - 0.06, -95.0, 0.004), (x_off + 0.06, -95.0, 0.004), (x_off + 0.06, 148.0, 0.004), (x_off - 0.06, 148.0, 0.004), p["paint_yellow"])
    for ly_d in range(-90, 144, 10):
        for lx_d in (-4.85, 2.15):
            wjst.quad((lx_d - 0.06, float(ly_d), 0.004), (lx_d + 0.06, float(ly_d), 0.004), (lx_d + 0.06, float(ly_d + 4.2), 0.004), (lx_d - 0.06, float(ly_d + 4.2), 0.004), p["paint_white"])

    # Bus shelters & traffic camera pole calibrated to sdata positions (`Ref_WJ_04_facade` @ ly=37.4, `C05-R` @ ly=12.4, `C05-F` @ ly=70.2!)
    _bus_shelter(wjst, p, (-15.6, 26.5, 0.15), 0.5 * math.pi)
    _bus_shelter(wjst, p, (-15.6, 16.2, 0.15), 0.5 * math.pi)

    # SW white traffic enforcement camera pole (`Ref_WJ_detail_03` right foreground!)
    cam_p = wjst.child((-14.6, 31.8, 0.15))
    cam_p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.2), 0.12, p["white_rail"], segments=10)
    cam_p.cylinder((0.0, 0.0, 5.85), (4.6, 0.0, 5.85), 0.065, p["white_rail"], segments=8)
    for cx_m in (2.4, 4.2):
        cam_p.box((cx_m, 0.18, 5.68), (0.24, 0.36, 0.22), p["white_rail"])

    # Exact 3-ray sdata triangulated SW 3D galvanized-truss directional signboard (`ly = 38.2` -> ENU(858.2, 9682.1)):
    #   +Y face = Blue directional panel facing `C05-F` (looking 175 deg SSE!)
    #   -Y face = Exposed grey steel truss back-frame facing `Ref_WJ_04_facade`, `Ref_WJ_detail_03` & `C05-R`!
    tr = wjst.child((-14.95, 38.2, 0.15))
    tr.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.3), 0.18, p["galv_steel"], segments=12)
    tr.cylinder((5.95, 0.0, 0.0), (5.95, 0.0, 7.3), 0.16, p["galv_steel"], segments=12)
    for za in (5.35, 6.70):
        tr.cylinder((0.0, -0.14, za), (6.1, -0.14, za), 0.085, p["galv_steel"], segments=10)
        tr.cylinder((0.0, 0.12, za), (6.1, 0.12, za), 0.085, p["galv_steel"], segments=10)
    for k_b in range(5):
        xa = 0.35 + k_b * 1.12
        tr.beam((xa, -0.14, 5.35), (xa + 1.12, -0.14, 6.70), 0.055, 0.055, p["galv_steel"])
        tr.beam((xa, -0.14, za), (xa, 0.12, za), 0.05, 0.05, p["galv_steel"])
    tr.box((3.55, 0.16, 6.02), (4.45, 0.04, 2.32), p["galv_steel"])
    tr.box((3.55, 0.20, 6.02), (4.35, 0.025, 2.22), p["sign_blue"])
    for xr in (1.6, 2.55, 3.55, 4.55, 5.5):
        tr.box((xr, 0.02, 6.02), (0.075, 0.24, 2.38), p["galv_steel"])
    tr.text_3d("阜安西路  宏昌路", (3.55, 0.23, 6.42), 0.28, p["sign_white"], local_yaw=math.pi, max_width=4.0, bold=True, depth=0.02)
    tr.text_3d("望京街  阜通西大街", (3.55, 0.23, 5.65), 0.25, p["sign_white"], local_yaw=math.pi, max_width=4.0, depth=0.02)

    # NE '宏昌路 HONGCHANG Rd / 宏昌路口' signal & sign gantry + T-junction arrow + black vertical traffic signals (`WJ_04_axis` upper-right!)
    hc_g = wjst.child((9.1, 12.0, 0.15))
    hc_g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.4), 0.18, p["galv_steel"], segments=10)
    for za in (5.45, 6.80):
        hc_g.cylinder((0.0, 0.0, za), (-7.8, 0.0, za), 0.085, p["galv_steel"], segments=8)
    hc_g.box((-3.35, -0.14, 6.12), (3.75, 0.05, 2.22), p["sign_blue"])
    hc_g.box((-3.35, -0.17, 6.08), (0.14, 0.02, 0.88), p["sign_white"])
    hc_g.box((-2.92, -0.17, 6.22), (0.86, 0.02, 0.13), p["sign_white"])
    hc_g.text_3d("宏昌路  HONGCHANG Rd", (-3.35, -0.18, 6.72), 0.25, p["sign_white"], local_yaw=0.0, max_width=3.4, depth=0.02)
    hc_g.text_3d("宏昌路口", (-3.35, -0.18, 5.42), 0.24, p["sign_white"], local_yaw=0.0, max_width=1.8, depth=0.02)
    for sx_h in (-6.15, -7.25):
        hc_g.box((sx_h, -0.18, 6.10), (0.36, 0.26, 0.96), p["dark_steel"])
        hc_g.cylinder((sx_h, -0.32, 6.36), (sx_h, -0.35, 6.36), 0.10, p["red_emit"], segments=10)
        hc_g.cylinder((sx_h, -0.32, 6.10), (sx_h, -0.35, 6.10), 0.09, p["amber_emit"], segments=10)

    # Wangjing St x Futong West Ave South Gateway Intersection (`SV_02` & `SV_02b` @ `(1175.4, 9409.8)`)
    sv2 = scope.child((1166.0, 9428.0, 0.0), math.radians(50.57))
    # Median hedge + white guardrail leading NW into Wangjing St canyon (`SV_02` center!)
    sv2.box((0.0, 62.0, 0.42), (1.35, 92.0, 0.72), p["hedge0"])
    _white_guardrail_line(sv2, (-0.75, 16.0), (-0.75, 108.0), p, h_top=0.78)
    _white_guardrail_line(sv2, (0.75, 16.0), (0.75, 108.0), p, h_top=0.78)
    # 4-way zebra crosswalks at Wangjing St x Futong West Ave
    for zx in np.arange(-11.5, 12.0, 1.35):
        sv2.quad((float(zx), 8.5, 0.004), (float(zx) + 0.62, 8.5, 0.004), (float(zx) + 0.62, 12.5, 0.004), (float(zx), 12.5, 0.004), p["paint_white"])
    for zy in np.arange(-14.0, 6.0, 1.35):
        sv2.quad((-17.5, float(zy), 0.004), (-13.5, float(zy), 0.004), (-13.5, float(zy) + 0.62, 0.004), (-17.5, float(zy) + 0.62, 0.004), p["paint_white"])
        sv2.quad((13.5, float(zy), 0.004), (17.5, float(zy), 0.004), (17.5, float(zy) + 0.62, 0.004), (13.5, float(zy) + 0.62, 0.004), p["paint_white"])
    for kt_s, ty_s in enumerate(range(16, 118, 11)):
        winter_street_tree(sv2.child((-14.8, float(ty_s), 0.15)), Random(72600 + kt_s), p["bark"], p["twig_winter"], scale=0.98, fine_branches=(ty_s < 56))
        winter_street_tree(sv2.child((14.8, float(ty_s), 0.15)), Random(72700 + kt_s), p["bark"], p["twig_winter"], scale=0.98, fine_branches=(ty_s < 56))
    _spawn_parked_car_row(sv2, p, (-12.2, 18.0), (-12.2, 95.0), z0=0.0, spacing=7.2, seed=512)
    _spawn_parked_car_row(sv2, p, (12.2, 18.0), (12.2, 95.0), z0=0.0, spacing=7.5, seed=513)

    for kt, ty in enumerate(range(-85, 145, 9)):
        fine = -24 <= ty <= 68
        winter_street_tree(wjst.child((-15.7, float(ty), 0.15)), Random(72000 + kt), p["bark"], p["twig_winter"], scale=0.96, fine_branches=fine, trunk_sides=12 if fine else 8)
        winter_street_tree(wjst.child((9.6, float(ty), 0.15)), Random(72300 + kt), p["bark"], p["twig_winter"], scale=0.94, fine_branches=fine)

    # High-poly wheeled GLB curbside parked cars along Wangjing St spawn via `pinned_traffic.json`!
    # Low community wall & winter courtyard trees NW of 2F retail sunroom (`ly = 42 .. 138`)
    wjst.box((-20.6, 92.0, 1.15), (0.38, 92.0, 2.05), p["stone_tan"])

    # Futong West Ave Summer Bike-Lane Corridor (`Ref_WJ_04_bikelane` @ `(964.9, 9313.5)`, heading `40.55 deg` -> local `+X` = `49.45 deg` CCW)
    ft = scope.child((964.9, 9313.5, 0.0), math.radians(49.45))
    # Raised transit island (`v in [2.2 .. 5.7]`, `u in [-40 .. 120]`) + foreground utility pole + 3 bus shelters + LUSH SUMMER TREES!
    ft.box((38.0, 3.95, 0.08), (165.0, 3.5, 0.16), p["sidewalk_paver"])
    _white_guardrail_line(ft, (-35.0, 15.5), (125.0, 15.5), p)
    ft.cylinder((5.45, 2.72, 0.15), (5.45, 2.72, 7.6), 0.165, p["curb_granite"], segments=12, r2=0.135)
    ft.box((2.15, 3.55, 1.35), (0.90, 1.45, 2.38), p["res_espresso"])
    for sh_u in (11.2, 19.6, 27.8):
        _bus_shelter(ft, p, (sh_u, 3.45, 0.16), 0.0)
    for ks, su in enumerate(range(-18, 98, 11)):
        is_hero_tree = 0 <= su <= 28
        is_dist = su < -8 or su > 42
        summer_sophora(ft.child((float(su), 3.15, 0.16)), Random(73000 + ks), p["bark"], p["twig_winter"], sum_leaves, scale=1.06, overhang_se=is_hero_tree, distant=is_dist)
        summer_sophora(ft.child((float(su) + 3.0, -7.8, 0.15)), Random(73200 + ks), p["bark"], p["twig_winter"], sum_leaves, scale=1.08, distant=is_dist)
    _spawn_parked_car_row(ft, p, (-18.0, -4.4), (110.0, -4.4), z0=0.0, spacing=6.4, seed=509)

    # -----------------------------------------------------------------------
    # C. FUTONG EAST AVE (`wj-soho`), FUAN WEST RD (`SV_01`), HONGTAI EAST ST (`wj-greenland`) & WANGJING EAST RD (`SV_04`)
    # -----------------------------------------------------------------------
    soho_st = scope.child((1788.0, 9372.6, 0.0), math.radians(22.37))
    _white_guardrail_line(soho_st, (15.35, -175.0), (15.35, 185.0), p)
    _white_guardrail_line(soho_st, (-12.38, 32.0), (-12.38, 72.0), p, h_top=0.56)
    # Custom 6-lane Futong East Ave markings (double-yellow centerline at `lx = 2.4` + crisp white lane dashes!)
    for x_yel in (2.24, 2.56):
        soho_st.quad((x_yel - 0.06, -185.0, 0.004), (x_yel + 0.06, -185.0, 0.004), (x_yel + 0.06, 185.0, 0.004), (x_yel - 0.06, 185.0, 0.004), p["paint_yellow"])
    for ly_s in range(-180, 180, 11):
        for lx_s in (-8.1, -4.6, -1.1, 5.9, 9.4, 12.9):
            soho_st.quad((lx_s - 0.06, float(ly_s), 0.004), (lx_s + 0.06, float(ly_s), 0.004), (lx_s + 0.06, float(ly_s + 4.5), 0.004), (lx_s - 0.06, float(ly_s + 4.5), 0.004), p["paint_white"])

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

    for kt, ty in enumerate((-96, -74, -54, -36, -16, -5, 3, 8, 13, 18, 29, 41, 52, 68, 88, 112)):
        fine = -20 <= ty <= 45
        sc_t = 1.22 if ty == 13 else 1.02
        winter_street_tree(soho_st.child((-14.1, float(ty), 0.15)), Random(74000 + kt), p["bark"], p["twig_winter"], scale=sc_t, fine_branches=fine, trunk_sides=12 if fine else 8)
    for kt, ty in enumerate(range(-140, 175, 13)):
        winter_street_tree(soho_st.child((19.8, float(ty), 0.15)), Random(74300 + kt), p["bark"], p["twig_winter"], scale=1.02, fine_branches=(-65 <= ty <= 35))
    for yl in (-120.0, -72.0, -26.0, 26.0, 74.0, 126.0):
        _avenue_lamp(soho_st, p, -13.8, yl, 0.15, 0.0)
        _avenue_lamp(soho_st, p, 19.5, yl, 0.15, 0.0)
    # High-poly wheeled GLB luxury sedans along Futong East Ave spawn via `pinned_traffic.json`!

    # Fuan West Rd Back-of-SOHO Streetscape (`SV_01_FuanWest_Back` @ `(1368.4, 9441.9)` looking East `97.91 deg`)
    _white_guardrail_line(scope, (1388.5, 9375.0), (1388.5, 9510.0), p, h_top=0.76)
    for zx_f in np.arange(1364.0, 1392.0, 1.4):
        scope.quad((float(zx_f), 9416.0, 0.004), (float(zx_f) + 0.65, 9416.0, 0.004), (float(zx_f) + 0.65, 9419.8, 0.004), (float(zx_f), 9419.8, 0.004), p["paint_white"])
    for kt_f, fn_y in enumerate(range(9380, 9512, 11)):
        winter_street_tree(scope.child((1395.2, float(fn_y), 0.15)), Random(74600 + kt_f), p["bark"], p["twig_winter"], scale=0.98, fine_branches=(9405 <= fn_y <= 9475))
    # Colorful Beijing shared-bicycle row (Meituan yellow / Qingju cyan / Hello blue) along Fuan West Rd sidewalk (`SV_01` foreground!)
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
    for lx_d in range(-40, 200, 11):
        for ly_d in (-0.2, 7.2, 10.6):
            gl_st.quad((float(lx_d), ly_d - 0.06, 0.004), (float(lx_d + 4.4), ly_d - 0.06, 0.004), (float(lx_d + 4.4), ly_d + 0.06, 0.004), (float(lx_d), ly_d + 0.06, 0.004), p["paint_white"])
    for kb in range(88):
        xb = 9.6 + kb * 2.0
        gl_st.box((xb + 1.0, 12.4, 0.09), (1.96, 1.15, 0.18), p["paint_yellow" if kb % 2 == 0 else "paint_white"])
    _white_guardrail_line(gl_st, (-7.2, 19.5), (-7.2, 185.0), p)

    # Blue 3-lane overhead directional sign gantry in middle distance of `Ref_WJ_02_axis` (`lx = 112.0`)
    ht_g = gl_st.child((112.0, 13.0, 0.15))
    ht_g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.1), 0.17, p["galv_steel"], segments=10)
    for za in (5.35, 6.65):
        ht_g.cylinder((0.0, 0.0, za), (0.0, -9.2, za), 0.085, p["galv_steel"], segments=8)
    ht_g.box((-0.10, -4.8, 6.00), (0.06, 4.4, 2.05), p["sign_blue"])
    ht_g.text_3d("望京东路  广泽路", (-0.16, -4.8, 6.38), 0.28, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=3.8, depth=0.02)
    ht_g.text_3d("↑   ↑   ↱", (-0.16, -4.8, 5.55), 0.36, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=3.4, bold=True, depth=0.02)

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

    for lx_l in (-12.0, 26.2, 66.0, 106.0, 148.0):
        _avenue_lamp(gl_st, p, lx_l, 12.4 if lx_l > 0 else -6.8, 0.18, 0.5 * math.pi, white_pole=True)
    for kt, tx in enumerate(range(22, 184, 8)):
        fine = tx < 82
        winter_street_tree(gl_st.child((float(tx), 19.1, 0.15)), Random(75000 + kt), p["bark"], p["twig_ochre"], scale=1.08 if fine else 0.98, fine_branches=fine, trunk_sides=12 if fine else 8)
    for kt, tx in enumerate(range(-24, 184, 9)):
        winter_street_tree(gl_st.child((float(tx), -7.6, 0.15)), Random(75300 + kt), p["bark"], p["twig_winter"], scale=1.0, fine_branches=(-8 <= tx <= 65))
    # High-poly wheeled GLB parked SUVs/sedans & delivery courier along Hongtai East St spawn via `pinned_traffic.json`!

    # Wangjing East Rd Foreground Streetscape in front of Poly International Plaza (`SV_04` @ `(2626.0, 9379.0)` looking West `258.5 deg`!)
    wje = scope.child((2604.0, 9375.0, 0.0), math.radians(-11.5))
    _white_guardrail_line(wje, (-6.2, -75.0), (-6.2, 85.0), p, h_top=0.76)
    for zx_p in np.arange(-12.0, 16.0, 1.4):
        wje.quad((float(zx_p), -18.0, 0.004), (float(zx_p) + 0.65, -18.0, 0.004), (float(zx_p) + 0.65, -14.2, 0.004), (float(zx_p), -14.2, 0.004), p["paint_white"])
    for kt_p, py_t in enumerate(range(-65, 80, 10)):
        _tree_with_wooden_tripod(wje, p, (-11.2, float(py_t), 0.15), seed=76000 + kt_p, scale=1.02, fine=(-35 <= py_t <= 45))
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
            scope.extrude_shapely(simp, 0.0, 0.75, wall_mat=p["plinth_stone"], top_mat=None)
            gmat = gls_bank[rng.randrange(len(gls_bank))]
            scope.extrude_shapely(simp, 0.75, h - 0.45, wall_mat=gmat, top_mat=p["roof_dark"])

            fl_h = 4.0 if h > 40.0 else 3.8
            band_step = 1 if detailed else 2
            spandrel_ring = simp.buffer(0.06, join_style=2)
            zf = 4.5
            fl_i = 0
            while zf < h - 1.2:
                if fl_i % band_step == 0:
                    scope.extrude_shapely(spandrel_ring, zf - 0.22, zf + 0.22, wall_mat=wall_m, top_mat=trim_m if detailed else None)
                zf += fl_h
                fl_i += 1
            scope.extrude_shapely(spandrel_ring, h - 0.55, h + 0.15, wall_mat=trim_m, top_mat=trim_m)

            # Vertical mullions along exterior edges >= 6 m
            coords = list(simp.exterior.coords)
            mull_pitch = 3.2 if detailed else 5.5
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
                    mx = x0 + (x1 - x0) * t + 0.08 * nx
                    my = y0 + (y1 - y0) * t + 0.08 * ny
                    scope.box((mx, my, 0.5 * h), (0.16, 0.18, h), trim_m, local_yaw=eyaw)
        else:
            # Masonry / stone residential, school, or commercial block with vertical & horizontal window bays + cornice + crown
            plinth_h = min(3.8, h * 0.22) if not is_mall else min(4.8, h * 0.25)
            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plinth_stone"] if not is_mall else trim_m, top_mat=None)

            # Special white upper crown floors on tall `res_donghuwan_brown` towers (seen on SW side of Hongtai East St in `C07-R`!)
            has_white_top = style == "res_donghuwan_brown" and h >= 58.0
            body_top = h - 6.2 if has_white_top else h
            scope.extrude_shapely(simp, plinth_h, body_top, wall_mat=wall_m, top_mat=None if has_white_top else p["roof_dark"])
            if has_white_top:
                scope.extrude_shapely(simp, body_top, h, wall_mat=p["res_white"], top_mat=p["roof_dark"])

            # Horizontal stringcourses / per-floor balcony ledges & roof parapet coping
            trim_ring = simp.buffer(0.10 if style == "res_poly_striped" else 0.08, join_style=2)
            fl_h = 4.5 if is_mall else 3.05
            band_every = 1 if style in ("res_baoxing_espresso", "res_poly_striped") else (3 if detailed else 5)
            zf = plinth_h + fl_h * band_every
            while zf < h - 1.5:
                scope.extrude_shapely(trim_ring, zf - 0.11, zf + 0.11, wall_mat=trim_m, top_mat=None)
                zf += fl_h * band_every
            scope.extrude_shapely(trim_ring, h - 0.42, h + 0.22, wall_mat=trim_m, top_mat=trim_m)

            # Articulated Poly Central Park (`保利中央公园` in `WJ_02_axis` center skyline!):
            # Grouped asymmetric off-white structural frame piers (`poly_frame`) + recessed taupe window wells + stepped portal crown (NO uniform barcode stripes!)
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
                    # Structural frame columns at corners + asymmetric double/triple-bay portal dividers (0.0, 0.26, 0.64, 1.0)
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
                    # Stepped white architectural portal frame crown on roof (`WJ_02_axis` notched residential skyline!)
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

            # Glazed window bays on every exterior edge >= 4.8 m (clean vertical window ribbons broken by horizontal spandrels -> super lean & crisp!)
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
                    # 1F clear shopfront band + upper ribbon windows
                    p_a = (x0 + 0.8 * ux + 0.05 * nx, y0 + 0.8 * uy + 0.05 * ny)
                    p_b = (x1 - 0.8 * ux + 0.05 * nx, y1 - 0.8 * uy + 0.05 * ny)
                    scope.quad((p_a[0], p_a[1], 0.35), (p_b[0], p_b[1], 0.35), (p_b[0], p_b[1], min(4.1, h - 0.8)), (p_a[0], p_a[1], min(4.1, h - 0.8)), gls_bank[0])

                if detailed and h <= 95.0:
                    # Per-floor window quads for corridor-tier residential/mall facades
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
                    # Fast vertical recessed window-stack strips broken every `band_every` floors by the projecting trim_ring!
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
                # Signature Xiyuan-4 / Xiyuan-3 Twin-Arch Rooftop Crown across the whole residential estate!
                rsc = scope.child((c.x, c.y, h), yaw)
                rsc.box((0.0, 0.0, 2.4), (min(9.0, lw * 0.26), min(9.0, ld * 0.42), 4.8), wall_m)
                for side in (-1.0, 1.0):
                    xo = side * min(13.5, lw * 0.36)
                    xi = side * min(4.5, lw * 0.13)
                    rsc.box((xo, 0.0, 1.6), (0.85, 1.5, 3.2), wall_m)
                    rsc.beam((xo, 0.0, 3.1), (xi, 0.0, 4.5), 1.3, 0.6, wall_m)
            elif style == "res_baoxing_espresso":
                # Stepped twin elevator/stair penthouse cores characteristic of Baoxing apartments (`WJ_01_axis` left skyline!)
                rsc = scope.child((c.x, c.y, h), yaw)
                for sx_b in (-0.24 * lw, 0.24 * lw):
                    rsc.box((sx_b, 0.0, 2.0), (min(8.5, lw * 0.22), min(8.0, ld * 0.46), 4.0), wall_m)
                    rsc.box((sx_b, 0.0, 4.15), (min(9.0, lw * 0.24), min(8.5, ld * 0.49), 0.30), trim_m)
            else:
                scope.box((c.x, c.y, h + 1.3), (min(14.0, lw * 0.38), min(10.0, ld * 0.38), 2.6), trim_m if not is_curtain else p["cbd_charcoal"], local_yaw=yaw)

        # Crisp 3D CJK rooftop brand sign on major named Wangjing towers & malls
        if detailed and nm and len(nm) <= 10 and any(k in nm for k in ("大厦", "中心", "MALL", "新天地", "新荟城", "广场", "国际", "酒店", "百货")):
            clean_nm = nm.split("(")[0].strip()
            nyaw = yaw  # faces -Y of child scope = outward normal of major edge
            scope.child((c.x, c.y, h - 2.2), nyaw).text_3d(
                clean_nm,
                (0.0, -0.5 * ld - 0.18, 0.0),
                min(2.1, max(1.1, h * 0.025)),
                p["sign_gold"],
                local_yaw=0.0,
                max_width=lw * 0.72,
                bold=True,
                depth=0.10,
            )
