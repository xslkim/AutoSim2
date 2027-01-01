"""Layers 2, 3 (Part B), and 4 of Greater Guomao (`BeijingGuomao`) 5-Layer Reconstruction:
Continuous 4.0 x 3.5 km GIS Road Network, Tonghui River & Qingfeng Park, CBD Central Park + Hoarding,
3-Level Multi-Rib Guomao Bridge Interchange, Guanghua Bridge Grooved Concrete Retaining Wall (`GM-03`),
Dabeiyao East Steel Box-Girder Footbridge (`GM-10`), Exact Subway Pavilions (`E1`, `G`, `D`, `C`),
Beijing Guardrails / Smart Poles / Winter & Evergreen Foliage, and ~1,800 Fenestrated Urban Buildings.
"""

from __future__ import annotations

import math
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, summer_sophora, winter_street_tree
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette

from .bev_plan import MASTER_BOUNDS


def make_street_and_fabric_palette(ir: Any) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.72, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.8) -> int:
        return ir.mat(name, color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        # Roads, sidewalks, curbs, river & parks (names/kinds trigger procedural PBR in mesh_exporter.py!)
        "asphalt_main": m("市政·主路磨损沥青_asphalt_road", "#494c52", "asphalt", rough=0.80, tile_m=4.6),
        "asphalt_service": m("市政·辅路沥青_asphalt_road", "#505359", "asphalt", rough=0.82, tile_m=4.2),
        "bikelane_red": m("市政·非机动车道暗红彩铺", "#823d36", "paint", rough=0.76, tile_m=3.2),
        "sidewalk_paver": m("市政·花岗岩步道砖_sidewalk_paver", "#a7a39b", "square_pavers", rough=0.76, tile_m=1.8),
        "plaza_granite": m("市政·前场浅灰花岗岩_plaza", "#bcb8b0", "granite_02", rough=0.58, tile_m=2.0),
        "plaza_dark": m("市政·深灰花岗岩收边_stone", "#5c5f64", "stone", rough=0.54, tile_m=1.8),
        "curb_granite": m("市政·花岗岩路缘石_curb", "#928f87", "cast", rough=0.70, tile_m=1.6),
        "curb_ochre": m("市政·光华路橙黄路缘石_concrete", "#d6942c", "concrete", rough=0.62, tile_m=2.0),
        "subgrade": m("市政·基底封底_concrete", "#43413d", "concrete", rough=0.90, tile_m=8.0),
        "park_grass": m("景观·公园草坪", "#516b3d", "grass", rough=0.86, tile_m=4.5),
        "hedge_dark": m("景观·修剪冬青绿篱_hedge0", "#2f4724", "leaf", rough=0.80),
        "hedge_burgundy": m("景观·紫叶小檗灌木篱_hedge1", "#543238", "leaf", rough=0.80),
        "river_water": m("景观·通惠河翡翠水面", "#27535c", "facade_glass", rough=0.06, metal=0.36),
        "river_stone": m("景观·通惠河汉白玉石栏_stone", "#d6d2c8", "stone", rough=0.54, tile_m=2.0),
        # Bridge concrete, retaining walls, steel & PVC pipes
        "bridge_conc": m("桥梁·清水混凝土箱梁_viaduct", "#969894", "concrete", rough=0.74, tile_m=3.6),
        "bridge_soffit": m("桥梁·桥腹多肋暗部混凝土_girder", "#787a76", "concrete", rough=0.78, tile_m=3.2),
        "bridge_pier": m("桥梁·倒角桥墩混凝土_pier", "#888a86", "concrete", rough=0.76, tile_m=3.0),
        "retaining_conc": m("桥梁·竖纹槽肋挡土墙_retaining", "#9fa19c", "concrete", rough=0.74, tile_m=2.8),
        "footbridge_steel": m("天桥·大北窑东浅灰钢箱梁_alu", "#b8bec4", "metal", rough=0.34, metal=0.62),
        "pvc_white": m("桥梁·贴墩白色PVC落水管", "#dfe1dd", "paint", rough=0.32, metal=0.06),
        # Markings, guardrails, hoardings, signs & poles
        "paint_white": m("市政·热熔标线paint_white", "#e8e5dc", "paint", rough=0.44),
        "paint_yellow": m("市政·双黄标线paint_yellow", "#e4ae34", "paint", rough=0.45),
        "haz_yellow": m("市政·防撞黄黑警示黄_haz", "#efb224", "paint", rough=0.38),
        "haz_black": m("市政·防撞警示黑_haz", "#202226", "paint", rough=0.52),
        "bar_red": m("市政·水马警示红_sign", "#c82b28", "paint", rough=0.42),
        "guard_white": m("市政·京式莲花白护栏", "#ecebe4", "paint", rough=0.30, metal=0.16),
        "rail_brown": m("市政·东三环深棕金属矮栏", "#48362b", "metal", rough=0.42, metal=0.62),
        "rail_gold": m("市政·光华路古铜金中央护栏", "#9e8156", "metal", rough=0.34, metal=0.72),
        "fence_iron": m("市政·桥下黑铁防爬围栏", "#282c32", "metal", rough=0.44, metal=0.66),
        "hoard_green": m("市政·中央公园深绿施工围挡_hoard", "#244d32", "plain", rough=0.66, tile_m=1.4),
        "screen_green": m("市政·非机动车墨绿防风围挡", "#1f4734", "plain", rough=0.72),
        "smart_pole": m("市政·深灰综合智慧灯杆_alu", "#4c525a", "metal", rough=0.36, metal=0.68),
        "galv_steel": m("市政·镀锌钢杆_alu", "#a4aab0", "metal", rough=0.36, metal=0.70),
        "stainless": m("市政·拉丝不锈钢阻车桩_alu", "#cfd5da", "metal", rough=0.22, metal=0.88),
        "sign_blue": m("市政·交通指路蓝牌_sign", "#144d96", "paint", rough=0.32),
        "sign_green": m("市政·高速指路绿牌_sign", "#166844", "paint", rough=0.34),
        "sign_white": m("市政·反光白字_sign", "#faf8f0", "paint", rough=0.28, emit=0.16),
        "subway_roof": m("地铁·E1口浅灰白金属顶_alu", "#d8dad6", "metal", rough=0.36, metal=0.35),
        "subway_frame": m("地铁·E1口炭黑菱格钢构", "#23272d", "metal", rough=0.38, metal=0.68),
        "subway_navy": m("地铁·北京地铁标准深蓝_sign", "#103973", "paint", rough=0.28, metal=0.18),
        "subway_glass": m("地铁·出入口高透清玻", "#9ab8c2", "storefront_glass", rough=0.04, metal=0.08),
        "lamp_emit": m("照明·路灯LED发光面", "#fff2da", "plain", rough=0.20, emit=2.4),
        "sig_red": m("信号·红灯", "#f02820", "plain", rough=0.20, emit=3.2),
        "sig_green": m("信号·绿灯", "#18d898", "plain", rough=0.20, emit=2.8),
        # Foliage (`_LEAF_RE` compatible)
        "bark": m("树木·国槐树皮_bark", "#584e43", "plain", rough=0.88),
        "bark_white": m("树木·冬季涂白树干_bark", "#e6e4dc", "paint", rough=0.78),
        "twig_winter": m("树木·冬枝_twig", "#76695a", "plain", rough=0.84),
        "pine0": m("树木·常绿松柏深绿_pine0", "#223823", "leaf", rough=0.78),
        "pine1": m("树木·常绿松柏中绿_pine1", "#314d2f", "leaf", rough=0.75),
        "willow_leaf0": m("树木·庆丰垂柳嫩绿_leaf", "#4c7234", "leaf", rough=0.72),
        "willow_leaf1": m("树木·庆丰垂柳翠绿_leaf", "#608840", "leaf", rough=0.70),
        # Tier-2 & Tier-3 Architectural Fabric Materials
        "plinth_stone": m("街坊·基座深灰花岗岩_stone", "#54575c", "stone", rough=0.68, tile_m=2.2),
        "roof_dark": m("街坊·平屋面防水层_roof", "#484c52", "roof", rough=0.84, tile_m=4.0),
        "interior_blinds": m("街坊·室内日间百叶底衬", "#8c99a6", "plaster", rough=0.72),
        "cbd_alu": m("街坊·现代银灰铝板_alu", "#ccd4dc", "metal", rough=0.30, metal=0.56),
        "cbd_charcoal": m("街坊·深灰金属框_alu", "#39424d", "metal", rough=0.38, metal=0.48),
        "stone_warm": m("街坊·公建暖米干挂石材_stone", "#d6cab6", "stone", rough=0.54, tile_m=2.4),
        "stone_tan": m("街坊·公建浅褐石材_stone", "#bfb098", "stone", rough=0.58, tile_m=2.4),
        "soho_white": m("街坊·SOHO纯白铝框", "#eeede7", "paint", rough=0.34, metal=0.14),
        "res_beige": m("街坊·居住暖米涂料_plaster", "#d8c9b2", "plaster", rough=0.74, tile_m=2.6),
        "res_beige_dk": m("街坊·居住深米腰线_plaster", "#b4a289", "plaster", rough=0.76, tile_m=2.4),
        "res_pink": m("街坊·北京砖红粉居民楼_brick", "#ad6355", "brick", rough=0.76, tile_m=1.6),
        "res_brown": m("街坊·高档褐石公寓_stone", "#6e4b40", "stone", rough=0.72, tile_m=2.2),
        "school_cream": m("街坊·校园米白墙_plaster", "#eae0cc", "plaster", rough=0.72),
        "sign_gold": m("街坊·楼顶暖金字", "#e8c05c", "paint", rough=0.30, metal=0.25, emit=0.45),
    }
    p["glass_silver"] = [
        m(f"街坊·银蓝幕墙玻_{i}", c, "curtain_glass", rough=0.07 + 0.01 * i, metal=0.46)
        for i, c in enumerate(("#759bb6", "#88aec8", "#658ba5", "#99bcd4"))
    ]
    p["glass_dark"] = [
        m(f"街坊·深蓝灰幕墙玻_{i}", c, "curtain_glass", rough=0.08 + 0.01 * i, metal=0.42)
        for i, c in enumerate(("#476075", "#557086", "#3b5062", "#637e94"))
    ]
    p["glass_apt"] = [
        m(f"街坊·住宅窗玻_{i}", c, "facade_glass", rough=0.11 + 0.01 * i, metal=0.32)
        for i, c in enumerate(("#485b6b", "#576d7e", "#3c4d5b", "#667c8e"))
    ]
    cyc_pal = traffic_palette(ir, prefix="GMM_CYC_")
    cyc_pal["yellow_bike"] = m("单车·美团黄", "#efb822", "paint", rough=0.28, metal=0.15)
    cyc_pal["cyan_bike"] = m("单车·青桔青", "#1fa69a", "paint", rough=0.28, metal=0.15)
    cyc_pal["blue_bike"] = m("单车·哈啰蓝", "#1d78d8", "paint", rough=0.28, metal=0.15)
    p["cycle_pal"] = cyc_pal
    return p


# ============================================================================
# 1. CONTINUOUS 4.0x3.5km ROADS, TONGHUI RIVER, QINGFENG PARK & CBD CENTRAL PARK
# ============================================================================

def build_continuous_ground_roads_and_river(
    ir: Any,
    p: Dict[str, Any],
    roads: Sequence[Dict[str, Any]],
    buildings: Sequence[Dict[str, Any]],
) -> s.Polygon:
    sc = ir.batch("guomao_unified_roads_river_parks", category="core")
    x0, y0, x1, y1 = MASTER_BOUNDS
    pad = 80.0
    world_box = s.box(x0 - pad, y0 - pad, x1 + pad, y1 + pad)

    # Subgrade seal
    sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -0.24), (x1 - x0 + 2 * pad + 20.0, y1 - y0 + 2 * pad + 20.0, 0.44), p["subgrade"])

    # Tonghui River (`通惠河`) 34m recessed emerald canal (`Z = -1.15 m`)
    river_knots = [(-1730.0, -1005.0), (-950.0, -945.0), (-88.0, -885.0), (0.0, -878.0), (274.2, -853.1), (603.3, -817.9), (1050.0, -772.0), (2430.0, -658.0)]
    river_line = LineString(river_knots)
    river_water = river_line.buffer(17.0, cap_style=2, join_style=2).intersection(world_box)
    river_bank = river_line.buffer(34.0, cap_style=2, join_style=2).intersection(world_box)

    surface_bufs = []
    for r in roads:
        if not r.get("bridge"):
            surface_bufs.append(r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1))

    # Surveyed arterial corridor envelopes matching panoid road widths 1:1!
    corridor_overrides = [
        # 东三环中路 (main + west/east service roads: X=[-150.5..-34.0] in core [-460..+185], tapering smoothly N & S)
        (LineString([(-92.0, -1900.0), (-88.0, -885.0), (-85.0, -450.0), (-82.0, 185.0), (-78.0, 960.0), (-80.0, 1700.0)]), 30.0),
        (LineString([(-143.5, -430.0), (-143.5, -80.0)]), 10.2),   # West service road beside Subway E1 & Hermès (`GM-01-F/R`)
        (LineString([(-95.5, 185.0), (-97.5, 520.0)]), 11.5),      # West service road beside Kerry Centre (`GM-03-F/R`)
        # 建国门外大街 / 建国路 (main + north/south service lanes: Y=[-428..-350])
        (LineString([(-1720.0, -384.0), (-82.0, -385.0), (1280.0, -384.0), (2420.0, -396.0)]), 35.0),
        (LineString([(-520.0, -414.0), (40.0, -412.0)]), 14.5),    # South service road (`GM-02-F/R` & `GM-08-F/R`)
        # 光华路 (`GM-04/05/06`, Y=[171..199])
        (LineString([(-1450.0, 174.0), (-67.0, 184.0), (360.0, 188.0), (600.0, 194.0), (1500.0, 204.0)]), 14.8),
        # 景辉街
        (LineString([(-520.0, -12.0), (620.0, -13.0)]), 12.5),
        # 景恒街 & 恒惠路 (`GM-09-F/R` north/east of Jianwai SOHO Bldg 12!)
        (LineString([(-920.0, -610.0), (-150.0, -606.0)]), 12.0),
        (LineString([(-586.0, -830.0), (-584.0, -390.0)]), 11.5),
        # 金和东路 / 针织路(景园街) / 金桐东路 / 金桐西路 / 东大桥路 / 西大望路 / 通惠河北路
        (LineString([(242.0, -385.0), (240.0, 520.0)]), 12.5),
        (LineString([(594.0, -780.0), (594.0, 680.0)]), 13.0),
        (LineString([(-412.0, -385.0), (-414.0, 980.0)]), 12.0),
        (LineString([(-766.0, 172.0), (-774.0, 1080.0)]), 12.5),
        (LineString([(-1056.0, -385.0), (-1052.0, 1550.0)]), 15.5),
        (LineString([(1282.0, -1900.0), (1278.0, 1650.0)]), 18.5),
        (LineString([(-1700.0, -962.0), (0.0, -834.0), (1050.0, -728.0), (2400.0, -614.0)]), 15.5),
    ]
    for ln, hw_ov in corridor_overrides:
        surface_bufs.append(ln.buffer(hw_ov, cap_style=1, join_style=1))

    road_union = s.union_all(surface_bufs).intersection(world_box).simplify(0.22, preserve_topology=True)

    # Keep Tonghui River continuous except across East 3rd Ring (`X=[-124..-52]`), Zhenzhi Bridge (`X=[578..610]`) & Dawang Bridge (`X=[1255..1308]`)
    river_bridges = s.union_all([s.box(-124.0, -935.0, -52.0, -835.0), s.box(578.0, -865.0, 610.0, -775.0), s.box(1255.0, -810.0, 1308.0, -700.0)])
    road_minus_river = road_union.difference(river_water.difference(river_bridges))
    sc.paint_shapely(road_minus_river, z=0.0, mat=p["asphalt_main"])

    # Tonghui River water (`Z = -1.15 m`) + coursed granite embankment walls + Qingfeng Park green banks (`SV15` & `GM-HO2-S`!)
    water_open = river_water.difference(river_bridges)
    sc.paint_shapely(water_open, z=-1.15, mat=p["river_water"])
    bank_green = river_bank.difference(river_water).difference(road_minus_river)
    sc.paint_shapely(bank_green, z=0.18, mat=p["park_grass"], skirt_z=-1.15, skirt_mat=p["river_stone"])

    # Carved Beijing granite river balustrades (`汉白玉石雕护栏`) along both banks of Tonghui River (`X in [-900..1240]`)
    for s_riv in np.arange(780.0, 2950.0, 6.0):
        pt_a = river_line.interpolate(float(s_riv))
        pt_b = river_line.interpolate(float(s_riv + 5.6))
        dx_r, dy_r = pt_b.x - pt_a.x, pt_b.y - pt_a.y
        Lr = max(1e-4, math.hypot(dx_r, dy_r))
        nx_r, ny_r = -dy_r / Lr, dx_r / Lr
        ryaw = math.atan2(dy_r, dx_r)
        for sgn_b in (-1.0, 1.0):
            bx_r = 0.5 * (pt_a.x + pt_b.x) + sgn_b * 17.6 * nx_r
            by_r = 0.5 * (pt_a.y + pt_b.y) + sgn_b * 17.6 * ny_r
            if any(lo <= bx_r <= hi for lo, hi in ((-128.0, -48.0), (574.0, 614.0), (1250.0, 1312.0))):
                continue
            sc.box((bx_r, by_r, 0.62), (5.5, 0.22, 0.78), p["river_stone"], local_yaw=ryaw)
            sc.box((bx_r - 2.7 * (dx_r / Lr), by_r - 2.7 * (dy_r / Lr), 0.72), (0.36, 0.36, 1.06), p["river_stone"], local_yaw=ryaw)

    # Raised urban block sidewalk/plaza base (`Z = 0.15 m`) with granite curb skirts
    sidewalk_blocks = world_box.difference(road_minus_river).difference(river_bank).simplify(0.25, preserve_topology=True)
    sc.paint_shapely(sidewalk_blocks, z=0.15, mat=p["sidewalk_paver"], skirt_z=0.0, skirt_mat=p["curb_granite"])

    # Major green parks (`CBD中央公园`, `庆丰公园南北岸`, `建外SOHO绿地`, `日坛东绿地`)
    park_zones = [
        s.box(92.0, -342.0, 396.0, -24.0),
        s.box(-450.0, -965.0, 950.0, -845.0),
        s.box(-855.0, -820.0, -180.0, -618.0),
    ]
    bldg_keep = s.union_all([b["poly"].buffer(3.2, join_style=2) for b in buildings])
    parks_clean = s.union_all(park_zones).difference(road_minus_river.buffer(2.5)).difference(river_water).difference(bldg_keep).simplify(0.35, preserve_topology=True)
    sc.paint_shapely(parks_clean, z=0.158, mat=p["park_grass"])

    # CBD Central Park Axial Reflecting Pools & Granite Promenade + SOUTH EDGE GREEN CONSTRUCTION HOARDING (`GM-07-F/R` 1:1!)
    prom = s.box(148.0, -326.0, 352.0, -32.0).difference(road_minus_river.buffer(2.0))
    sc.paint_shapely(prom, z=0.165, mat=p["plaza_granite"])
    for px0, px1, py0, py1 in ((272.0, 334.0, -272.0, -76.0), (172.0, 218.0, -262.0, -86.0)):
        sc.paint_shapely(s.box(px0, py0, px1, py1), z=0.22, mat=p["river_water"], skirt_z=0.16, skirt_mat=p["plaza_dark"])

    # Continuous Dark-Green Construction Hoarding Fence with White Square Poster Panels along Jianguo Rd North (`X=[16..352], Y=-345.5`, `GM-07-F/R`!)
    for hx_p in np.arange(18.0, 350.0, 6.0):
        if 114.0 <= hx_p <= 136.0:
            continue  # Opening for Subway Exit G pavilion!
        sc.box((float(hx_p) + 3.0, -345.5, 1.75), (5.92, 0.18, 3.20), p["hoard_green"])
        sc.box((float(hx_p) + 3.0, -345.5, 3.38), (6.0, 0.26, 0.10), p["paint_white"])
        # White square civic poster board every bay (`GM-07-F.png` & `GM-07-R.png`!)
        sc.box((float(hx_p) + 3.0, -345.38, 1.78), (1.35, 0.05, 1.18), p["paint_white"])

    # Qingfeng Park Weeping Willows (`垂柳`) along Tonghui River (`SV15` & `GM-HO2-S`)
    w_rng = Random(202615)
    w_leaves = (p["willow_leaf0"], p["willow_leaf1"], p["willow_leaf0"], p["willow_leaf1"])
    for idx_w, sw_r in enumerate(np.arange(1150.0, 2550.0, 28.0)):
        pt_w = river_line.interpolate(float(sw_r))
        for sgn_w in (-1.0, 1.0):
            wx, wy = pt_w.x + sgn_w * 4.0, pt_w.y + sgn_w * 23.5
            if not road_minus_river.contains(Point(wx, wy)):
                summer_sophora(sc.child((wx, wy, 0.18)), Random(5100 + idx_w * 2 + (1 if sgn_w > 0 else 0)), p["bark"], p["twig_winter"], w_leaves, scale=w_rng.uniform(0.92, 1.15))

    return road_minus_river


# ============================================================================
# 2. GUOMAO 3-LEVEL OVERPASS + GUANGHUA RETAINING WALL (`GM-03`) + DABEIYAO FOOTBRIDGE (`GM-10`)
# ============================================================================

def _extrude_box_girder_viaduct(
    scope: Any,
    pts_3d: Sequence[Tuple[float, float, float]],
    deck_w: float,
    girder_d: float,
    p: Dict[str, Any],
    pier_every_m: float = 34.0,
    twin_piers: bool = True,
    with_pvc_and_hazard: bool = True,
    under_fence_x: float | None = None,
) -> None:
    if len(pts_3d) < 2:
        return
    hw = deck_w * 0.5
    bw = hw * 0.76
    n_pts = len(pts_3d)
    tangents, cum_s = [], [0.0]
    for i in range(n_pts):
        pa, pb = pts_3d[max(0, i - 1)], pts_3d[min(n_pts - 1, i + 1)]
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        L = max(1e-6, math.hypot(dx, dy))
        tangents.append((dx / L, dy / L))
        if i > 0:
            cum_s.append(cum_s[-1] + math.hypot(pts_3d[i][0] - pts_3d[i - 1][0], pts_3d[i][1] - pts_3d[i - 1][1]))

    sec_mats = [
        p["bridge_conc"], p["bridge_conc"], p["asphalt_main"], p["bridge_conc"], p["bridge_conc"],
        p["bridge_conc"], p["bridge_soffit"], p["bridge_soffit"], p["bridge_soffit"], p["bridge_conc"],
    ]
    rings = []
    for (cx, cy, cz), (tx, ty) in zip(pts_3d, tangents):
        nx, ny = -ty, tx
        gd = min(girder_d, max(0.25, cz + 0.02))
        oh = min(0.42, gd * 0.36)
        prof = [
            (hw, 1.05), (hw - 0.42, 1.05), (hw - 0.42, 0.0), (-hw + 0.42, 0.0), (-hw + 0.42, 1.05),
            (-hw, 1.05), (-hw, -oh), (-bw, -gd * 0.76), (bw, -gd * 0.76), (hw, -oh),
        ]
        rings.append([(cx + nx * lat, cy + ny * lat, cz + dz) for lat, dz in prof])

    verts = [pt for r in rings for pt in r]
    faces, fmats = [], []
    for i in range(n_pts - 1):
        b0, b1 = i * 10, (i + 1) * 10
        for j in range(10):
            jn = (j + 1) % 10
            faces.append((b0 + j, b1 + j, b1 + jn, b0 + jn))
            fmats.append(sec_mats[j])
    scope.mesh(verts, faces, fmats, smooth=False)

    n_ribs = 4 if deck_w >= 16.0 else 2
    rib_lats = np.linspace(-bw * 0.76, bw * 0.76, n_ribs)
    next_pier = pier_every_m * 0.55

    for i in range(n_pts - 1):
        x0, y0, z0 = pts_3d[i]
        x1, y1, z1 = pts_3d[i + 1]
        s0, s1 = cum_s[i], cum_s[i + 1]
        seg_len = max(1e-5, s1 - s0)
        yaw = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(yaw), math.cos(yaw)
        zm = 0.5 * (z0 + z1)

        if zm >= 3.2:
            for rl in rib_lats:
                scope.beam((x0 + nx * rl, y0 + ny * rl, z0 - girder_d * 0.86), (x1 + nx * rl, y1 + ny * rl, z1 - girder_d * 0.86), 0.76, girder_d * 0.34, p["bridge_conc"])
        for sgn in (-1.0, 1.0):
            lat = sgn * (hw - 0.21)
            scope.beam((x0 + nx * lat, y0 + ny * lat, z0 + 1.24), (x1 + nx * lat, y1 + ny * lat, z1 + 1.24), 0.09, 0.08, p["smart_pole"])

        # Optional under-viaduct black iron security fence (`GM-01-F` right & `GM-01-R` left!)
        if under_fence_x is not None and zm >= 3.8 and y0 >= -352.0 and y1 <= -110.0:
            scope.beam((under_fence_x, y0, 1.55), (under_fence_x, y1, 1.55), 0.05, 0.05, p["fence_iron"])
            scope.beam((under_fence_x, y0, 0.25), (under_fence_x, y1, 0.25), 0.05, 0.05, p["fence_iron"])
            for fy_p in np.arange(min(y0, y1), max(y0, y1), 0.45):
                scope.cylinder((under_fence_x, float(fy_p), 0.15), (under_fence_x, float(fy_p), 1.60), 0.016, p["fence_iron"], segments=6)

        while next_pier <= s1:
            frac = (next_pier - s0) / seg_len
            px, py, pz = x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac, z0 + (z1 - z0) * frac
            soffit_z = pz - girder_d
            if soffit_z >= 2.6 and not (-94.0 < px < -68.0 and -398.0 < py < -372.0 and pz > 10.0):
                psc = scope.child((px, py, 0.0), yaw)
                psc.box((0.0, 0.0, soffit_z - 0.50), (2.25, bw * 1.88, 1.04), p["bridge_pier"])
                offs = (-bw * 0.56, bw * 0.56) if (twin_piers and deck_w >= 14.0) else (0.0,)
                for idx_c, oy in enumerate(offs):
                    ph_col = soffit_z - 0.96
                    psc.box((0.0, oy, ph_col * 0.5), (1.72, 1.84, ph_col), p["bridge_pier"])
                    if with_pvc_and_hazard:
                        # Yellow-black diagonal hazard collision band around pier base (`GM-02-R.png`!)
                        for hz_i, hz_z in enumerate(np.arange(0.28, min(1.58, ph_col - 0.2), 0.22)):
                            psc.box((0.0, oy, float(hz_z)), (1.78, 1.90, 0.11), p["haz_yellow"] if hz_i % 2 == 0 else p["haz_black"])
                        # Bent white PVC rainwater drainage pipe clamped to pier (`GM-02-F/R` & `SV03`!)
                        if idx_c == 0:
                            psc.cylinder((0.95, oy, 0.05), (0.95, oy, soffit_z - 0.28), 0.085, p["pvc_white"], segments=10)
                            psc.cylinder((0.95, oy, soffit_z - 0.28), (0.95, oy + (1.4 if oy >= 0 else -1.4), soffit_z + 0.12), 0.080, p["pvc_white"], segments=10)
            next_pier += pier_every_m


def _span_curve(xy: Sequence[Tuple[float, float]], s_u0: float, s_u1: float, s_d0: float, s_d1: float, z_peak: float, step: float = 11.0) -> List[Tuple[float, float, float]]:
    ls = LineString(xy)
    tot = ls.length
    out = []
    for sv in np.arange(0.0, tot + 0.1, step):
        sc = min(tot, float(sv))
        pt = ls.interpolate(sc)
        if sc <= s_u0 or sc >= s_d1:
            z = 0.05
        elif sc < s_u1:
            t = (sc - s_u0) / max(1e-5, s_u1 - s_u0)
            z = z_peak * (t * t * (3.0 - 2.0 * t))
        elif sc <= s_d0:
            z = z_peak
        else:
            t = (sc - s_d0) / max(1e-5, s_d1 - s_d0)
            z = z_peak * (1.0 - t * t * (3.0 - 2.0 * t))
        if z >= 0.08:
            out.append((pt.x, pt.y, z))
    return out


def build_bridges_retaining_walls_and_footbridges(ir: Any, p: Dict[str, Any]) -> None:
    br = ir.batch("guomao_overpass_retaining_and_footbridges", category="core")

    # 1. GUOMAO 3-LEVEL INTERCHANGE (`GM-01-F/R`, `GM-02-F/R`, `SV01..03` exact triangulated position!)
    # 1A) Upper Level 3: East 3rd Ring Main High Flyover (`X ≈ -84`, `Z_deck = 12.2 m`)
    ns_high = _span_curve([(-88.0, -860.0), (-85.0, -600.0), (-84.0, -386.0), (-82.0, -140.0), (-78.0, -16.0)], 0.0, 175.0, 690.0, 844.0, z_peak=12.2)
    _extrude_box_girder_viaduct(br, ns_high, deck_w=24.0, girder_d=1.85, p=p, pier_every_m=34.0)

    # 1B) Level 2 West Parallel Viaduct & Turning Deck (`X = -119.5`, `Y = [-585..-115]`, `Z_deck = 6.85 m`, `soffit = 5.35 m` — right beside `GM-01-F/R` at `X=-144` & directly ahead of `GM-02-F` at `X=-159`!)
    ns_west_ramp = _span_curve([(-118.0, -620.0), (-119.5, -412.0), (-120.5, -265.0), (-116.0, -105.0)], 0.0, 95.0, 415.0, 515.0, z_peak=6.85)
    _extrude_box_girder_viaduct(br, ns_west_ramp, deck_w=17.5, girder_d=1.50, p=p, pier_every_m=30.0, twin_piers=True, under_fence_x=-131.5)

    # 1C) Level 2 East Parallel Turning Deck (`X = -52.0`, `Y = [-585..-125]`, `Z_deck = 6.85 m`) + Compact Interchange Decks over Jianguomenwai Ave
    # (Note: Real Jianguomenwai / Jianguo Rd runs AT GROUND LEVEL under East 3rd Ring Road — no long E-W flyover blocking open sky at GM-07 or GM-08!)
    ns_east_ramp = _span_curve([(-53.0, -610.0), (-52.0, -412.0), (-52.0, -265.0), (-56.0, -115.0)], 0.0, 95.0, 395.0, 495.0, z_peak=6.85)
    _extrude_box_girder_viaduct(br, ns_east_ramp, deck_w=15.0, girder_d=1.48, p=p, pier_every_m=30.0)

    # Wide multi-rib interchange decks spanning across `X = [-126..-48]` over both north (`Y = -368`) and south (`Y = -406`) Jianguo carriageways (`GM-02-F/R` & `SV01..03`!)
    for yc_deck in (-406.0, -385.0, -364.0):
        c_deck = _span_curve([(-126.0, yc_deck), (-86.0, yc_deck), (-46.0, yc_deck)], 0.0, 1.0, 79.0, 80.0, z_peak=6.80, step=13.0)
        _extrude_box_girder_viaduct(br, c_deck, deck_w=21.5, girder_d=1.52, p=p, pier_every_m=26.0)

    # East 3rd Ring South Viaduct crossing Tonghui River & Tonghuihe North Rd (`OSM bridge=yes`, `Y = [-1235 .. -735]`)
    th_south_span = _span_curve([(-93.0, -1235.0), (-90.0, -1040.0), (-88.0, -885.0), (-87.0, -735.0)], 0.0, 115.0, 390.0, 500.0, z_peak=6.55)
    _extrude_box_girder_viaduct(br, th_south_span, deck_w=23.5, girder_d=1.52, p=p, pier_every_m=34.0)

    # Fascia Blue `国贸桥 GUOMAO Bridge` Plaques + Horizontal 3-Light Traffic Signal + Under-Bridge Grey Duty Cabins (`GM-02-F` & `GM-02-R` 1:1!)
    for fx_s, fy_s, fyaw, lbl_top, lbl_sub in (
        (-128.6, -408.0, -math.pi * 0.5, "国贸桥", "GUOMAO Bridge"),
        (-43.8, -408.0, math.pi * 0.5, "国贸桥", "东三环中路"),
        (-84.0, -419.2, 0.0, "建国门外大街", "限高 4.5m"),
    ):
        pl = br.child((fx_s, fy_s, 5.92), fyaw)
        pl.box((0.0, 0.0, 0.0), (4.8, 0.14, 1.12), p["sign_blue"])
        pl.text_3d(lbl_top, (0.0, -0.10, 0.18), 0.42, p["sign_white"], max_width=4.2, depth=0.04)
        pl.text_3d(lbl_sub, (0.0, -0.10, -0.28), 0.22, p["sign_white"], max_width=4.2, bold=False, depth=0.03)
        # Horizontal 3-light traffic signal mounted beside fascia sign (`GM-02-F/R`!)
        pl.box((3.6, -0.12, -0.05), (1.35, 0.24, 0.44), p["haz_black"])
        pl.cylinder((3.2, -0.25, -0.05), (3.2, -0.28, -0.05), 0.13, p["sig_red"], segments=12)
        pl.cylinder((4.0, -0.25, -0.05), (4.0, -0.28, -0.05), 0.13, p["sig_green"], segments=12)

    # Under-bridge grey prefab duty cabins + blue-and-white `国贸桥综合执法站` + red-white water barriers (`GM-02-R.png` & `SV02`!)
    for cb_x, cb_y in ((-98.0, -398.5), (-74.0, -398.5)):
        br.box((cb_x, cb_y, 1.45), (5.6, 3.2, 2.75), p["subway_roof"])
        br.box((cb_x, cb_y, 2.86), (5.8, 3.4, 0.16), p["smart_pole"])
    for wb_i, wb_x in enumerate(np.arange(-112.0, -60.0, 1.8)):
        br.box((float(wb_x), -402.8, 0.45), (1.65, 0.48, 0.86), p["bar_red"] if wb_i % 2 == 0 else p["paint_white"])
    enf = br.child((-108.0, -425.5, 0.15), math.pi * 0.5)
    enf.box((0.0, 0.0, 1.55), (6.4, 3.6, 3.10), p["guard_white"])
    enf.box((0.0, 0.0, 2.86), (6.55, 3.75, 0.56), p["sign_blue"])
    enf.text_3d("国贸桥综合执法站", (0.0, -1.92, 2.86), 0.28, p["sign_white"], max_width=5.6, depth=0.03)

    # 2. GUANGHUA BRIDGE OVERPASS & NORTH VERTICAL-GROOVED CONCRETE RETAINING WALL (`GM-03-F.png` & `GM-03-R.png` 1:1!)
    # Elevated span over Guanghua Rd (`Y = [35..245]`, `X = -73.0`), transitioning smoothly into vertical-grooved retaining wall (`Y = [245..372]`, west face at `X = -84.8`!)
    gh_span = _span_curve([(-75.0, 20.0), (-73.5, 110.0), (-73.0, 184.0), (-73.5, 248.0)], 0.0, 88.0, 224.0, 228.0, z_peak=6.15)
    _extrude_box_girder_viaduct(br, gh_span, deck_w=23.2, girder_d=1.48, p=p, pier_every_m=32.0)

    # Solid earth-filled north ramp (`Y = [246..372]`, `X = [-84.8..-62.2]`) with vertical-grooved precast concrete retaining panels on `X = -84.8`!
    n_ramp_seg = 28
    ys_ret = np.linspace(246.0, 372.0, n_ramp_seg + 1)
    for i in range(n_ramp_seg):
        ya, yb = float(ys_ret[i]), float(ys_ret[i + 1])
        ta, tb = i / n_ramp_seg, (i + 1) / n_ramp_seg
        za = 6.10 * (1.0 - ta * ta * (3.0 - 2.0 * ta)) + 0.15
        zb = 6.10 * (1.0 - tb * tb * (3.0 - 2.0 * tb)) + 0.15
        zm_r = 0.5 * (za + zb)
        ym_r = 0.5 * (ya + yb)
        seg_l = yb - ya
        # Ramp core + top asphalt deck + concrete crash parapet (`+0.92 m`) + top galvanized pipe rail (`+1.16 m`)
        br.box((-73.5, ym_r, zm_r * 0.5), (22.6, seg_l + 0.05, zm_r), p["retaining_conc"])
        br.beam((-73.5, ya, za + 0.03), (-73.5, yb, zb + 0.03), 21.6, 0.06, p["asphalt_main"])
        for wx_p in (-84.55, -62.45):
            br.beam((wx_p, ya, za + 0.46), (wx_p, yb, zb + 0.46), 0.48, 0.92, p["bridge_conc"])
            br.beam((wx_p, ya, za + 1.12), (wx_p, yb, zb + 1.12), 0.09, 0.08, p["galv_steel"])
        # Vertical precast groove pilasters every ~1.5m along the west face `X = -84.85` (`GM-03-F.png` right foreground!)
        for gy_p in (ya + 0.25, ya + 0.5 * seg_l, yb - 0.25):
            br.box((-84.86, gy_p, zm_r * 0.5), (0.14, 0.24, zm_r), p["bridge_soffit"])

    # Exit gore `出口` blue plaque at `(-85.5, 373.5)` + Overhead Highway Sign Gantry `双井桥 / 建国路 / 国贸桥` at `Y = 358` (`GM-03-R.png` left!)
    ex_sign = br.child((-85.6, 373.5, 0.15), math.pi)  # faces North toward southbound GM-03-R
    ex_sign.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.5), 0.08, p["galv_steel"], segments=8)
    ex_sign.box((0.0, -0.08, 2.15), (1.35, 0.10, 1.85), p["sign_blue"])
    ex_sign.text_3d("出口", (0.0, -0.15, 2.35), 0.36, p["sign_white"], max_width=1.1, depth=0.03)

    gt3 = br.child((-85.2, 354.0, 0.15), math.pi)
    gt3.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.4), 0.22, p["galv_steel"], segments=12)
    gt3.beam((0.0, 0.0, 6.6), (-7.8, 0.0, 6.6), 0.24, 0.85, p["galv_steel"])
    gt3.box((-4.2, -0.18, 6.65), (6.4, 0.14, 3.2), p["sign_blue"])
    gt3.text_3d("双井桥", (-4.2, -0.28, 7.65), 0.52, p["sign_white"], max_width=5.6, depth=0.04)
    gt3.text_3d("建国路   国贸桥", (-4.2, -0.28, 6.55), 0.42, p["sign_white"], max_width=5.8, depth=0.04)

    # Hujialou Bridge North Viaduct (`SV13`, `Y = [780..1120]`)
    hj_span = _span_curve([(-77.0, 765.0), (-78.0, 945.0), (-80.0, 1135.0)], 0.0, 95.0, 275.0, 370.0, z_peak=6.2)
    _extrude_box_girder_viaduct(br, hj_span, deck_w=22.0, girder_d=1.48, p=p, pier_every_m=34.0)

    # 3. DABEIYAO EAST SINGLE-SPAN STEEL BOX-GIRDER PEDESTRIAN FOOTBRIDGE (`GM-10-F.png` & `GM-10-R.png` 1:1!)
    # Located at `X = 358.0`, spanning North-South across Jianguo Rd `Y = [-404.0 .. -348.0]` (`Z_soffit = 5.18 m`, NO roof cover!)
    fb_x = 358.0
    fb_y0, fb_y1 = -404.0, -348.0
    fb_yc, fb_span = 0.5 * (fb_y0 + fb_y1), fb_y1 - fb_y0
    z_fb_deck = 6.22
    # Main pale-grey steel box girder (`1.04 m` tall, `4.2 m` wide) + dark-grey fine metal baluster railings
    br.box((fb_x, fb_yc, z_fb_deck - 0.52), (4.2, fb_span + 1.6, 1.04), p["footbridge_steel"])
    br.box((fb_x, fb_yc, z_fb_deck + 0.04), (3.9, fb_span + 1.2, 0.08), p["plaza_dark"])
    for sgn_x in (-1.0, 1.0):
        rx_f = fb_x + sgn_x * 2.02
        br.box((rx_f, fb_yc, z_fb_deck + 1.12), (0.08, fb_span + 1.4, 0.07), p["smart_pole"])
        br.box((rx_f, fb_yc, z_fb_deck + 0.16), (0.08, fb_span + 1.4, 0.06), p["smart_pole"])
        for ry_b in np.arange(fb_y0 - 0.5, fb_y1 + 0.6, 0.55):
            br.cylinder((rx_f, float(ry_b), z_fb_deck), (rx_f, float(ry_b), z_fb_deck + 1.12), 0.022, p["smart_pole"], segments=6)
    # Pier columns in the north (`Y = -361.5`) & south (`Y = -389.5`) median islands + end piers (`Y = -403.5`, `-348.5`)
    for py_pier in (-403.5, -389.5, -361.5, -348.5):
        br.cylinder((fb_x, py_pier, 0.0), (fb_x, py_pier, z_fb_deck - 1.02), 0.52, p["footbridge_steel"], segments=14)
    # Sloped diagonal E-W stair ramps descending on both North (`Y = -347.2`) and South (`Y = -404.8`) green belts (`GM-10-F/R`!)
    for sy_ramp, sgn_dir in ((-346.8, -1.0), (-405.2, -1.0), (-346.8, 1.0), (-405.2, 1.0)):
        x_top = fb_x + sgn_dir * 2.2
        x_bot = fb_x + sgn_dir * 18.5
        br.beam((x_top, sy_ramp, z_fb_deck - 0.35), (x_bot, sy_ramp, 0.25), 2.35, 0.55, p["footbridge_steel"])
        br.beam((x_top, sy_ramp - 1.1, z_fb_deck + 0.85), (x_bot, sy_ramp - 1.1, 1.25), 0.07, 0.07, p["smart_pole"])
        br.beam((x_top, sy_ramp + 1.1, z_fb_deck + 0.85), (x_bot, sy_ramp + 1.1, 1.25), 0.07, 0.07, p["smart_pole"])


# ============================================================================
# 3. SUBWAY EXITS (`E1`, `G`, `D`, `C`), GUARDRAILS, SMART POLES, MARKINGS & TREES
# ============================================================================

def _white_lotus_guardrail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], z0: float = 0.0) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.5:
        return
    yaw = math.atan2(dy, dx)
    ux, uy = dx / L, dy / L
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    scope.box((cx, cy, z0 + 0.90), (L, 0.045, 0.045), p["guard_white"], local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.18), (L, 0.045, 0.045), p["guard_white"], local_yaw=yaw)
    n_posts = max(2, int(round(L / 1.1)))
    for i in range(n_posts + 1):
        t = i / n_posts
        px, py = p0[0] + dx * t, p0[1] + dy * t
        is_major = i % 3 == 0
        scope.box((px, py, z0 + 0.52), (0.065 if is_major else 0.032, 0.065 if is_major else 0.032, 0.98 if is_major else 0.74), p["guard_white"], local_yaw=yaw)
        if is_major:
            scope.box((px, py, z0 + 0.04), (0.24, 0.36, 0.08), p["curb_granite"], local_yaw=yaw)


def _brown_post_rail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], z0: float = 0.0, mat_key: str = "rail_brown", h_top: float = 0.82) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.2:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    m_rail = p[mat_key]
    scope.box((cx, cy, z0 + h_top), (L, 0.05, 0.05), m_rail, local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.20), (L, 0.045, 0.045), m_rail, local_yaw=yaw)
    n_p = max(2, int(round(L / 0.85)))
    for i in range(n_p + 1):
        t = i / n_p
        scope.box((p0[0] + dx * t, p0[1] + dy * t, z0 + h_top * 0.5), (0.045 if i % 3 == 0 else 0.024, 0.045, h_top + 0.04), m_rail, local_yaw=yaw)


def _smart_pole_guanghua(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], with_bike_sign: bool = False) -> None:
    """Builds Guanghua Rd's signature dark-grey multi-function smart pole (`方形扁臂综合智慧灯杆`, `GM-05-F/R` & `GM-06-F`!)."""
    sp = scope.child((x, y, 0.15), yaw)
    sp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.6), 0.17, p["smart_pole"], segments=12, r2=0.12)
    # Two-level flat cantilevered luminaire arms (road arm + sidewalk arm!)
    sp.box((0.0, -1.65, 9.15), (0.18, 3.30, 0.14), p["smart_pole"])
    sp.box((0.0, -2.85, 9.06), (0.28, 0.85, 0.05), p["lamp_emit"])
    sp.box((0.0, 0.95, 6.45), (0.14, 1.90, 0.11), p["smart_pole"])
    sp.box((0.0, 1.65, 6.38), (0.22, 0.60, 0.04), p["lamp_emit"])
    # White traffic CCTV dome camera + optional round blue non-motorized lane sign (`GM-06-F` foreground!)
    sp.box((0.18, -0.25, 4.35), (0.24, 0.45, 0.12), p["paint_white"])
    sp.cylinder((0.24, -0.42, 4.18), (0.24, -0.42, 4.32), 0.11, p["paint_white"], segments=12)
    if with_bike_sign:
        sp.cylinder((-0.19, 0.0, 3.05), (0.19, 0.0, 3.05), 0.34, p["sign_blue"], segments=18)


def _avenue_curved_lamp(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], double_arm: bool = False) -> None:
    lp = scope.child((x, y, 0.15), yaw)
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.6), 0.14, p["galv_steel"], segments=10, r2=0.08)
    for sgn in (-1.0, 1.0) if double_arm else (-1.0,):
        lp.beam((0.0, 0.0, 10.2), (0.0, sgn * 2.4, 10.95), 0.08, 0.08, p["galv_steel"])
        lp.box((0.0, sgn * 2.55, 10.92), (0.30, 0.65, 0.08), p[" lamp_emit" if False else "lamp_emit"])


def _winter_tree_white_trunk(scope: Any, x: float, y: float, z: float, p: Dict[str, Any], seed: int, scale: float = 1.04, fine: bool = True) -> None:
    # Beijing winter white-lime painted lower trunk (`涂白树干`, `0..1.25 m`, seen in `GM-08/09/10`!) + winter crown
    scope.cylinder((x, y, z), (x, y, z + 1.22 * scale), 0.145 * scale, p["bark_white"], segments=10, r2=0.13 * scale)
    winter_street_tree(scope.child((x, y, z)), Random(seed), p["bark"], p["twig_winter"], scale=scale, fine_branches=fine, trunk_sides=10 if fine else 8)


def build_hero_corridor_streetscapes(ir: Any, p: Dict[str, Any]) -> None:
    """Builds exact 1:1 streetview foregrounds across all 10 `GM-01..10` corridors!"""
    st = ir.batch("guomao_hero_corridor_streetscapes", category="core")
    cyc_pal = p["cycle_pal"]

    # ------------------------------------------------------------------
    # A. CORRIDOR GM-01 (`GM-01-F/R`, `SV05`): Subway Exit E1 (`w1147437713` @ `(-159.2, -283.5)`), Double Brown Railings & Trees!
    # ------------------------------------------------------------------
    # 1) Exact Black Diamond-Diagrid Glass Subway Exit E1 Pavilion (`17.6m x 5.2m x 3.55m`) with Pale Grey-White Sloped Roof (`GM-01-F` left & `GM-01-R` center!)
    e1 = st.child((-157.2, -283.5, 0.15), 0.0)
    e1_w, e1_l, e1_h = 4.8, 17.6, 3.45
    e1.box((0.0, 0.0, e1_h + 0.14), (e1_w + 0.45, e1_l + 0.55, 0.28), p["subway_roof"])
    e1.box((0.0, 0.0, e1_h * 0.5), (e1_w, e1_l, e1_h), p["subway_glass"])
    # Black diamond-diagrid mullions along East (`+X`) & West (`-X`) glass walls (`GM-01-F.png` 1:1!)
    ys_e1 = np.linspace(-e1_l * 0.5, e1_l * 0.5, 9)
    for sgn_x in (-1.0, 1.0):
        wx_e = sgn_x * (e1_w * 0.5 + 0.03)
        e1.box((wx_e, 0.0, 0.22), (0.14, e1_l, 0.44), p["plaza_dark"])
        for i in range(len(ys_e1) - 1):
            ya, yb = float(ys_e1[i]), float(ys_e1[i + 1])
            ym = 0.5 * (ya + yb)
            e1.beam((wx_e, ya, 0.44), (wx_e, ym, e1_h * 0.52), 0.07, 0.07, p["subway_frame"])
            e1.beam((wx_e, ym, e1_h * 0.52), (wx_e, yb, e1_h), 0.07, 0.07, p["subway_frame"])
            e1.beam((wx_e, yb, 0.44), (wx_e, ym, e1_h * 0.52), 0.07, 0.07, p["subway_frame"])
            e1.beam((wx_e, ym, e1_h * 0.52), (wx_e, ya, e1_h), 0.07, 0.07, p["subway_frame"])
    # South entrance header (`E1 国贸站`) + dark-blue rounded Beijing Subway totem
    e1_hdr = e1.child((0.0, -e1_l * 0.5 - 0.06, e1_h - 0.36), 0.0)
    e1_hdr.box((0.0, 0.0, 0.0), (e1_w + 0.1, 0.16, 0.66), p["subway_navy"])
    e1_hdr.text_3d("国贸站  E1口", (0.0, -0.11, 0.0), 0.28, p["sign_white"], max_width=e1_w - 0.4, depth=0.03)
    st.box((-154.2, -294.2, 1.95), (0.62, 0.26, 3.60), p["subway_navy"])
    st.cylinder((-154.2, -294.2, 3.82), (-154.2, -293.92, 3.82), 0.36, p["sign_blue"], segments=16)

    # 2) Double Rows of Dark-Brown Service/Bike-Lane Post-and-Rail Barriers (`X = -151.6` & `X = -147.8`, `GM-01-F/R` foreground!)
    _brown_post_rail(st, (-151.6, -342.0), (-151.6, -175.0), p, z0=0.15, mat_key="rail_brown", h_top=0.84)
    _brown_post_rail(st, (-147.8, -342.0), (-147.8, -175.0), p, z0=0.0, mat_key="rail_brown", h_top=0.78)
    for k_t1, ty_1 in enumerate(range(-332, -176, 11)):
        _winter_tree_white_trunk(st, -153.2, float(ty_1), 0.15, p, 6100 + k_t1, scale=1.08, fine=(-305 <= ty_1 <= -215))

    # ------------------------------------------------------------------
    # B. CORRIDOR GM-03 (`GM-03-F/R`): Kerry Centre Cylindrical Bollards, Landscape Stones & Trees!
    # ------------------------------------------------------------------
    for bx_y in np.arange(225.0, 355.0, 3.2):
        st.cylinder((-103.6, float(bx_y), 0.15), (-103.6, float(bx_y), 0.82), 0.095, p["stainless"], segments=12)
    for k_t3, ty_3 in enumerate(range(215, 455, 13)):
        _winter_tree_white_trunk(st, -106.5, float(ty_3), 0.15, p, 6300 + k_t3, scale=1.05, fine=(275 <= ty_3 <= 405))
    for ly_3 in range(210, 470, 34):
        _avenue_curved_lamp(st, -85.4, float(ly_3), -math.pi * 0.5, p, double_arm=True)

    # ------------------------------------------------------------------
    # C. CORRIDORS GM-04, GM-05, GM-06 (`光华路` `Y ≈ 186`):
    #    - West (`X=[-45..235]`): Orange-ochre median curb + DOUBLE white Beijing lotus guardrails (`GM-04-F/R`!)
    #    - East (`X=[255..580]`): Golden-bronze median railing + Dark-grey Smart Poles + Green Bike-Corral Screens + Shared Bikes + Square Stone Bollards (`GM-05-F/R` & `GM-06-F/R`!)
    # ------------------------------------------------------------------
    st.beam((-45.0, 184.5, 0.06), (232.0, 187.2, 0.06), 1.35, 0.12, p["curb_ochre"])
    _white_lotus_guardrail(st, (-45.0, 184.95), (232.0, 187.65), p, z0=0.12)
    _white_lotus_guardrail(st, (-45.0, 184.05), (232.0, 186.75), p, z0=0.12)
    _white_lotus_guardrail(st, (10.0, 194.2), (232.0, 196.4), p, z0=0.0)
    _brown_post_rail(st, (256.0, 188.0), (576.0, 193.5), p, z0=0.0, mat_key="rail_gold", h_top=0.92)

    # Green winter bike-lane privacy screens + parked yellow Meituan shared bikes + square granite bollards along China Zun & CP Center (`GM-05-R` & `GM-06-F`!)
    for gx0, gx1, gy_s in ((262.0, 344.0, 178.4), (392.0, 520.0, 180.6)):
        st.beam((gx0, gy_s, 0.52), (gx1, gy_s, 0.52), 0.36, 0.84, p["screen_green"])
        st.beam((gx0, gy_s, 0.96), (gx1, gy_s, 0.96), 0.42, 0.06, p["smart_pole"])
    for bx_sq in np.arange(264.0, 376.0, 3.8):
        st.box((float(bx_sq), 173.2, 0.48), (0.38, 0.38, 0.68), p["plaza_dark"])
    for bi_k, bx_bk in enumerate(np.arange(285.0, 326.0, 0.85)):
        shared_cycle(st.child((float(bx_bk), 176.2, 0.15), math.pi * 0.5), cyc_pal, cyc_pal["yellow_bike" if bi_k % 3 != 0 else "cyan_bike"])
    for bi_k, bx_bk in enumerate(np.arange(404.0, 442.0, 0.90)):
        shared_cycle(st.child((float(bx_bk), 178.5, 0.15), math.pi * 0.5), cyc_pal, cyc_pal["yellow_bike"])

    # Dark-grey multi-function Smart Poles + `光华路 GUANGHUA Rd` overhead signal cantilever (`GM-05-F/R` & `GM-06-F/R`!)
    for idx_sp, sx_p in enumerate((256.0, 294.0, 332.0, 366.0, 396.0, 434.0, 474.0, 514.0)):
        _smart_pole_guanghua(st, sx_p, 178.0 if sx_p < 380 else 180.2, math.pi, p, with_bike_sign=(idx_sp in (3, 4)))
        _smart_pole_guanghua(st, sx_p + 12.0, 198.2, 0.0, p, with_bike_sign=False)
    gh_sig = st.child((362.0, 197.8, 0.15), -math.pi * 0.5)
    gh_sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.8), 0.18, p["paint_white"], segments=10)
    gh_sig.beam((0.0, 0.0, 6.2), (0.0, 7.5, 6.2), 0.14, 0.14, p["paint_white"])
    gh_sig.box((-0.12, 3.2, 6.2), (0.08, 2.6, 0.72), p["sign_blue"])
    gh_sig.child((-0.18, 3.2, 6.2), -math.pi * 0.5).text_3d("光华路", (0.0, 0.0, 0.05), 0.30, p["sign_white"], max_width=2.2, depth=0.03)

    for k_tg, xg_t in enumerate(range(15, 560, 12)):
        _winter_tree_white_trunk(st, float(xg_t), 198.8, 0.15, p, 6400 + k_tg, scale=1.02, fine=(15 <= xg_t <= 440))
        if xg_t >= 258:
            _winter_tree_white_trunk(st, float(xg_t), 177.2, 0.15, p, 6500 + k_tg, scale=0.96, fine=(258 <= xg_t <= 450))

    # ------------------------------------------------------------------
    # D. CORRIDORS GM-07, GM-08, GM-10 (`建国门外大街 / 建国路`):
    #    - Subway Exit `G` rectangular grey-white vertical-mullion glass pavilion at `(125.0, -345.2)` (`GM-07-F` foreground!)
    #    - Yintai North dark-bronze railings + Dabeiyao West bus shelters + Subway Exit `D` (`GM-08-F/R`!)
    #    - Jianguo Rd East granite shrub median planters + white median guardrail (`GM-10-F/R`!)
    # ------------------------------------------------------------------
    # 1) Subway Exit `G` Pavilion (`GM-07-F.png` lower-left foreground!)
    sub_g = st.child((125.0, -344.2, 0.15), 0.0)
    sub_g.box((0.0, 0.0, 1.85), (16.5, 4.8, 3.70), p["subway_glass"])
    sub_g.box((0.0, 0.0, 3.78), (16.9, 5.1, 0.24), p["subway_roof"])
    for gx_m in np.linspace(-8.0, 8.0, 11):
        sub_g.box((float(gx_m), -2.42, 1.85), (0.16, 0.16, 3.70), p["subway_roof"])
    sub_g.box((4.2, -2.48, 3.25), (3.8, 0.16, 0.58), p["subway_navy"])
    sub_g.text_3d("国贸站  G口", (4.2, -2.60, 3.25), 0.26, p["sign_white"], max_width=3.4, depth=0.03)

    # Concrete Jersey median wall + steel guardrail along Jianguo Rd (`X = [20..310], Y = -371.5`, `GM-07-F/R` foreground!)
    st.beam((20.0, -371.5, 0.42), (310.0, -373.5, 0.42), 0.58, 0.84, p["bridge_conc"])
    st.beam((20.0, -361.5, 0.35), (310.0, -363.2, 0.35), 0.45, 0.70, p["rail_brown"])

    # 2) Yintai North Frontage (`GM-08-F/R`): Dark-bronze low pedestrian railings (`Y = -431.5`), Subway `D` glass pavilion & Dabeiyao West bus shelter!
    _brown_post_rail(st, (-415.0, -431.5), (-165.0, -432.5), p, z0=0.15, mat_key="rail_brown", h_top=0.86)
    _white_lotus_guardrail(st, (-445.0, -385.0), (-155.0, -385.5), p, z0=0.0)
    # Subway D glass pavilion (`(-282.0, -439.5)`) & Dabeiyao West dark-grey bus shelter (`(-338.0, -430.2)`)
    st.box((-282.0, -439.5, 1.85), (11.5, 4.4, 3.4), p["subway_glass"])
    st.box((-282.0, -439.5, 3.62), (11.9, 4.7, 0.22), p["smart_pole"])
    st.box((-338.0, -430.2, 2.75), (9.6, 1.8, 0.16), p["smart_pole"])
    st.box((-338.0, -430.8, 1.45), (9.2, 0.12, 2.35), p["subway_glass"])
    # Directional blue road signs at Dabeiyao West gore (`GM-08-R.png` center: `东三环辅路 / 国贸桥`)
    for sx_8, lbl_8 in ((-336.0, "通州  国贸桥"), (-326.0, "东三环辅路")):
        s8 = st.child((sx_8, -396.2, 0.15), -math.pi * 0.5)
        s8.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.4), 0.11, p["galv_steel"], segments=8)
        s8.box((0.0, 0.0, 3.85), (0.10, 3.4, 1.65), p["sign_blue"])
        s8.child((-0.08, 0.0, 3.85), -math.pi * 0.5).text_3d(lbl_8, (0.0, 0.0, 0.0), 0.34, p["sign_white"], max_width=3.0, depth=0.03)

    for k_t8, tx_8 in enumerate(range(-410, -165, 13)):
        _winter_tree_white_trunk(st, float(tx_8), -433.2, 0.15, p, 6800 + k_t8, scale=1.06, fine=(-380 <= tx_8 <= -185))
    for lx_8 in range(-420, 520, 36):
        if not (-140 <= lx_8 <= -40):
            _avenue_curved_lamp(st, float(lx_8), -396.0, math.pi, p, double_arm=True)
            _avenue_curved_lamp(st, float(lx_8), -362.0, 0.0, p, double_arm=True)

    # 3) Dabeiyao East Granite Shrub Median Planters & White Lotus Guardrail (`GM-10-F/R` 1:1!)
    for py_med in (-362.2, -388.8):
        st.box((365.0, py_med, 0.28), (190.0, 2.4, 0.56), p["curb_granite"])
        st.box((365.0, py_med, 0.72), (188.5, 1.85, 0.68), p["hedge_burgundy"])
    _white_lotus_guardrail(st, (275.0, -375.2), (485.0, -375.8), p, z0=0.0)
    for k_t10, tx_10 in enumerate(range(235, 495, 12)):
        _winter_tree_white_trunk(st, float(tx_10), -349.5, 0.15, p, 7000 + k_t10, scale=1.12, fine=(285 <= tx_10 <= 445))
        _winter_tree_white_trunk(st, float(tx_10), -402.5, 0.15, p, 7100 + k_t10, scale=1.08, fine=(285 <= tx_10 <= 445))
        if tx_10 < 340 and k_t10 % 3 == 0:
            evergreen_cypress(st.child((float(tx_10), -348.2, 0.15)), Random(7200 + k_t10), p["bark"], (p["pine0"], p["pine1"]), height=7.2, radius=1.85)

    # ------------------------------------------------------------------
    # E. CORRIDOR GM-09 (`景恒街 x 恒惠路`, Jianwai SOHO Bldg 12):
    #    - Galvanized L-shaped Electronic-Police Camera Gantry spanning Jingheng St (`GM-09-F` & `GM-09-R`!)
    #    - Brown/Gold Center Guardrail east of Henghui Rd (`GM-09-R` right!) + White-Trunk Winter Trees + Parked Scooters/Bikes!
    # ------------------------------------------------------------------
    ep9 = st.child((-612.5, -620.8, 0.15), 0.0)
    ep9.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.55), 0.16, p["galv_steel"], segments=10)
    ep9.beam((0.0, 0.0, 6.18), (0.0, 12.8, 6.18), 0.13, 0.13, p["galv_steel"])
    for yc_ep in (3.5, 6.5, 9.5, 11.8):
        ep9.box((-0.22, yc_ep, 6.32), (0.38, 0.22, 0.20), p["paint_white"])
        ep9.box((0.22, yc_ep + 0.35, 6.32), (0.38, 0.22, 0.20), p["paint_white"])
    ep9.box((-0.15, 2.2, 5.45), (0.12, 1.45, 0.65), p["haz_black"])

    _brown_post_rail(st, (-685.0, -610.5), (-618.0, -609.8), p, z0=0.0, mat_key="rail_gold", h_top=0.88)
    _brown_post_rail(st, (-572.0, -608.8), (-420.0, -606.5), p, z0=0.0, mat_key="rail_gold", h_top=0.88)
    for k_t9, tx_9 in enumerate(range(-685, -425, 10)):
        if not (-604 <= tx_9 <= -574):
            _winter_tree_white_trunk(st, float(tx_9), -621.2, 0.15, p, 6900 + k_t9, scale=0.96, fine=(-665 <= tx_9 <= -555))
            _winter_tree_white_trunk(st, float(tx_9), -597.8, 0.15, p, 6950 + k_t9, scale=0.98, fine=(-665 <= tx_9 <= -555))
    for bi_9, bx_9 in enumerate(np.arange(-652.0, -616.0, 1.65)):
        shared_cycle(st.child((float(bx_9), -620.9, 0.15), 0.35), cyc_pal, cyc_pal["paint_white" if False else ("cyan_bike" if bi_9 % 2 == 0 else "blue_bike")])

    # ------------------------------------------------------------------
    # F. KEY THERMOPLASTIC LANE MARKINGS & DIRECTIONAL ARROWS
    # ------------------------------------------------------------------
    mk = ir.batch("guomao_road_markings", category="core")
    dashed_corridors = [
        # (x0, y0, x1, y1, lane_offsets)
        (-144.0, -340.0, -144.0, -170.0, (-3.2,)),                            # GM-01 West Service Rd
        (-220.0, -412.2, 40.0, -412.0, (-3.5, 3.5)),                          # GM-02 Jianguomenwai South Service
        (-95.8, 200.0, -98.2, 470.0, (-3.4, 3.4)),                            # GM-03 East 3rd Ring West Service
        (-40.0, 185.0, 580.0, 193.0, (-6.8, -3.4, 3.4, 6.8)),                 # GM-04/05/06 Guanghua Rd
        (-420.0, -385.0, 520.0, -375.0, (-10.5, -7.0, -3.5, 3.5, 7.0, 10.5)), # GM-07/08/10 Jianguo Rd Main
        (-420.0, -424.0, -160.0, -424.0, (-3.4, 3.4)),                        # GM-08 Yintai Service Rd
        (-700.0, -610.0, -410.0, -607.0, (-3.4, 3.4)),                        # GM-09 Jingheng St
    ]
    for xa, ya, xb, yb, offs in dashed_corridors:
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        for off in offs:
            for s_d in np.arange(4.0, L - 5.0, 9.0):
                cx = xa + ux * (s_d + 1.8) + nx * off
                cy = ya + uy * (s_d + 1.8) + ny * off
                mk.box((cx, cy, 0.008), (3.6, 0.14, 0.006), p["paint_white"], local_yaw=yaw)


# ============================================================================
# 4. VECTORIZED MULTI-STORY FENESTRATED URBAN FABRIC (`~1,800` BUILDINGS)
# ============================================================================

def build_all_urban_fabric_buildings(ir: Any, p: Dict[str, Any], buildings: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    corr_sc = ir.batch("guomao_tier2_corridor_buildings", category="core")
    fab_sc = ir.batch("guomao_tier3_fabric_buildings", category="core")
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
    elif style == "soho_white_grid":
        wall_m, trim_m, gls_bank = p["soho_white"], p["soho_white"], p["glass_dark"]
    elif style == "res_terracotta_pink":
        wall_m, trim_m, gls_bank = p["res_pink"], p["res_beige"], p["glass_apt"]
    elif style == "res_donghuwan_brown":
        wall_m, trim_m, gls_bank = p["res_brown"], p["stone_tan"], p["glass_apt"]
    elif style == "school_cream":
        wall_m, trim_m, gls_bank = p["school_cream"], p["res_pink"], p["glass_apt"]
    else:
        wall_m, trim_m, gls_bank = p["res_beige"], p["res_beige_dk"], p["glass_apt"]

    for part in parts:
        simp = part.simplify(0.32, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon):
            simp = part

        if is_curtain:
            core_p = simp.buffer(-0.44, join_style=2)
            if not core_p.is_empty:
                scope.extrude_shapely(core_p, 0.15, h - 0.3, wall_mat=p["interior_blinds"], top_mat=p["roof_dark"])
            scope.extrude_shapely(simp, 0.0, 0.80, wall_mat=p["plinth_stone"], top_mat=None)
            scope.extrude_shapely(simp, 0.80, h - 0.40, wall_mat=gls_bank[rng.randrange(len(gls_bank))], top_mat=p["roof_dark"])

            fl_h = 4.0
            band_step = 1 if detailed else 2
            sp_ring = simp.buffer(0.06, join_style=2)
            zf, fi = 4.5, 0
            while zf < h - 1.2:
                if fi % band_step == 0:
                    scope.extrude_shapely(sp_ring, zf - 0.22, zf + 0.22, wall_mat=wall_m, top_mat=None)
                zf += fl_h
                fi += 1
            scope.extrude_shapely(sp_ring, h - 0.55, h + 0.18, wall_mat=trim_m, top_mat=trim_m)

            coords = list(simp.exterior.coords)
            mull_pitch = 3.4 if detailed else 5.8
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = math.hypot(x1 - x0, y1 - y0)
                if el < 5.5:
                    continue
                nx, ny = (y1 - y0) / el, -(x1 - x0) / el
                eyaw = math.atan2(y1 - y0, x1 - x0)
                nm_cnt = max(2, int(round(el / mull_pitch)))
                for km in range(nm_cnt + 1):
                    t = km / nm_cnt
                    scope.box((x0 + (x1 - x0) * t + 0.08 * nx, y0 + (y1 - y0) * t + 0.08 * ny, 0.5 * h), (0.16, 0.18, h), trim_m, local_yaw=eyaw)
        else:
            plinth_h = min(3.8, h * 0.22)
            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plinth_stone"] if not is_mall else trim_m, top_mat=None)
            scope.extrude_shapely(simp, plinth_h, h, wall_mat=wall_m, top_mat=p["roof_dark"])
            trim_ring = simp.buffer(0.08, join_style=2)
            fl_h = 3.15 if not is_mall else 4.6
            step_fl = 2 if detailed else 4
            zf = plinth_h + fl_h * step_fl
            while zf < h - 1.2:
                scope.extrude_shapely(trim_ring, zf - 0.11, zf + 0.11, wall_mat=trim_m, top_mat=None)
                zf += fl_h * step_fl
            scope.extrude_shapely(trim_ring, h - 0.40, h + 0.20, wall_mat=trim_m, top_mat=trim_m)

            coords = list(simp.exterior.coords)
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = math.hypot(x1 - x0, y1 - y0)
                if el < 4.6:
                    continue
                ux, uy = (x1 - x0) / el, (y1 - y0) / el
                nx, ny = uy, -ux
                nb = max(1, int(round((el - 1.2) / 3.9)))
                win_w = min(2.1, (el - 1.0) / nb * 0.56)
                for kb in range(nb):
                    tc = (kb + 0.5) / nb
                    cx_w = x0 + (x1 - x0) * tc + 0.045 * nx
                    cy_w = y0 + (y1 - y0) * tc + 0.045 * ny
                    ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                    bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                    gm = gls_bank[(kb + i) % len(gls_bank)]
                    if detailed and h <= 78.0:
                        nfl = max(1, int((h - plinth_h - 0.7) // fl_h))
                        for fl in range(nfl):
                            wz0 = plinth_h + 0.45 + fl * fl_h
                            wz1 = min(h - 0.6, wz0 + fl_h * 0.58)
                            if wz1 > wz0 + 0.25:
                                scope.quad((ax, ay, wz0), (bx, by, wz0), (bx, by, wz1), (ax, ay, wz1), gm)
                    elif h - 0.75 > plinth_h + 0.45:
                        scope.quad((ax, ay, plinth_h + 0.45), (bx, by, plinth_h + 0.45), (bx, by, h - 0.75), (ax, ay, h - 0.75), gm)

    c = main_part.centroid
    mrr = orient(main_part.minimum_rotated_rectangle, sign=1.0)
    mc = list(mrr.exterior.coords)[:-1]
    if len(mc) >= 4 and h >= 28.0:
        e0x, e0y = mc[1][0] - mc[0][0], mc[1][1] - mc[0][1]
        e1x, e1y = mc[2][0] - mc[1][0], mc[2][1] - mc[1][1]
        lw, ld = math.hypot(e0x, e0y), math.hypot(e1x, e1y)
        yaw = math.atan2(e0y, e0x)
        if lw < ld:
            lw, ld = ld, lw
            yaw = math.atan2(e1y, e1x)
        scope.box((c.x, c.y, h + 1.4), (min(14.0, lw * 0.36), min(10.0, ld * 0.36), 2.8), p["cbd_charcoal"] if is_curtain else trim_m, local_yaw=yaw)
        if detailed and nm and len(nm) <= 9 and any(k in nm for k in ("大厦", "中心", "广场", "饭店", "酒店", "银行", "国际")):
            scope.child((c.x, c.y, h - 2.3), yaw).text_3d(nm.split("(")[0].strip(), (0.0, -0.5 * ld - 0.18, 0.0), min(2.2, max(1.2, h * 0.024)), p["sign_gold"], max_width=lw * 0.72, depth=0.10)
