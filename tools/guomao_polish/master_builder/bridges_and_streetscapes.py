"""Layers 2, 3 (Part B), and 4 of Greater Guomao (`BeijingGuomao`, `rev_03_polish`) Reconstruction:
Continuous 4.0 x 3.5 km GIS Road Network, Open Shimmering Tonghui River with Carved White-Marble
Balustrades + Traditional 3-Arch Stone Bridge + Cascading Weeping Willows (`SV15`), CBD Central Park,
3-Level Multi-Rib Guomao Bridge Interchange (`GM-02`, `SV03`), Guanghua Bridge Grooved Retaining Wall (`GM-03`),
Dabeiyao East Steel Footbridge (`GM-10`), China Zun North & Jinhe East Rd Forecourts (`GM-05-F/R`),
Xidawang Rd & Jianguo Rd Ornate Bronze/Gold Median Guardrails (`SV21`, `SV11`), and ~1,800 Fenestrated Buildings.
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
        assert color.strip().lower() != "#ffffff", f"Accidental #ffffff forbidden on {name}"
        return ir.mat(name, color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        # Roads, sidewalks, curbs, river & parks
        "asphalt_main": m("市政·主路磨损沥青_asphalt_road", "#484b51", "asphalt", rough=0.80, tile_m=4.6),
        "asphalt_service": m("市政·辅路沥青_asphalt_road", "#505359", "asphalt", rough=0.82, tile_m=4.2),
        "bikelane_red": m("市政·非机动车道暗红彩铺", "#823d36", "paint", rough=0.76, tile_m=3.2),
        "sidewalk_paver": m("市政·花岗岩步道砖_sidewalk_paver", "#a7a39b", "square_pavers", rough=0.76, tile_m=1.8),
        "plaza_granite": m("市政·前场浅灰花岗岩_plaza", "#bcb8b0", "granite_02", rough=0.58, tile_m=2.0),
        "plaza_dark": m("市政·深灰花岗岩收边_stone", "#5c5f64", "stone", rough=0.54, tile_m=1.8),
        "curb_granite": m("市政·花岗岩路缘石_curb", "#928f87", "cast", rough=0.70, tile_m=1.6),
        "curb_ochre": m("市政·古铜护栏金黄基座_concrete", "#d4982f", "concrete", rough=0.60, tile_m=2.0),
        "subgrade": m("市政·基底封底_concrete", "#43413d", "concrete", rough=0.90, tile_m=8.0),
        "river_bed": m("景观·通惠河深色河床_stone", "#152d33", "stone", rough=0.85, tile_m=4.0),
        "park_grass": m("景观·公园草坪", "#4e693b", "grass", rough=0.86, tile_m=4.5),
        "hedge_dark": m("景观·修剪冬青绿篱_hedge0", "#2e4d23", "leaf", rough=0.78),
        "hedge_sphere": m("景观·球形冬青灌木_shrub", "#3b612b", "leaf", rough=0.75),
        "hedge_burgundy": m("景观·紫叶小檗灌木篱_hedge1", "#58343a", "leaf", rough=0.80),
        "river_water": m("景观·通惠河镜面翡翠水面", "#1f4b54", "curtain_glass", rough=0.04, metal=0.54),
        "river_stone": m("景观·通惠河驳岸条石_stone", "#b8b4aa", "stone", rough=0.62, tile_m=2.0),
        "marble_white": m("景观·通惠河汉白玉雕花石栏_大理石", "#e7e3d9", "stone", rough=0.44, tile_m=1.6),
        "marble_relief": m("景观·汉白玉浮雕暗纹_大理石", "#cfc9bc", "stone", rough=0.52, tile_m=1.4),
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
        "rail_gold": m("市政·长安街建国路古铜金护栏", "#9a7c4f", "metal", rough=0.30, metal=0.78),
        "rail_gold_cap": m("市政·古铜金莲花柱头", "#bfa06a", "metal", rough=0.26, metal=0.84),
        "fence_iron": m("市政·桥下黑铁防爬围栏", "#282c32", "metal", rough=0.44, metal=0.66),
        "hoard_green": m("市政·中央公园深绿施工围挡_hoard", "#244d32", "plain", rough=0.66, tile_m=1.4),
        "screen_green": m("市政·非机动车墨绿防风围挡", "#1f4734", "plain", rough=0.72),
        "smart_pole": m("市政·深灰综合智慧灯杆_alu", "#4c525a", "metal", rough=0.36, metal=0.68),
        "galv_steel": m("市政·镀锌钢杆_alu", "#a4aab0", "metal", rough=0.36, metal=0.70),
        "wood_pole": m("市政·滨河水泥电线杆_concrete", "#8d8b84", "concrete", rough=0.76, tile_m=2.0),
        "stake_wood": m("树木·护树三角杉木支撑_bark", "#9b7d56", "plain", rough=0.84),
        "stainless": m("市政·拉丝不锈钢阻车桩_alu", "#cfd5da", "metal", rough=0.22, metal=0.88),
        "sign_blue": m("市政·交通指路蓝牌_sign", "#144d96", "paint", rough=0.32),
        "sign_green": m("市政·高速指路绿牌_sign", "#166844", "paint", rough=0.34),
        "sign_white": m("市政·反光白字_sign", "#faf8f0", "paint", rough=0.28, emit=0.16),
        "subway_roof": m("地铁·E1口浅灰白金属顶_alu", "#d8dad6", "metal", rough=0.36, metal=0.35),
        "subway_frame": m("地铁·E1口炭黑菱格钢构", "#23272d", "metal", rough=0.38, metal=0.68),
        "subway_navy": m("地铁·北京地铁标准深蓝_sign", "#103973", "paint", rough=0.28, metal=0.18),
        "subway_glass": m("地铁·出入口高透清玻", "#9ab8c2", "storefront_glass", rough=0.04, metal=0.08),
        "lamp_emit": m("照明·路灯LED发光面", "#fdf0d5", "plain", rough=0.20, emit=2.4),
        "sig_red": m("信号·红灯", "#f02820", "plain", rough=0.20, emit=3.2),
        "sig_green": m("信号·绿灯", "#18d898", "plain", rough=0.20, emit=2.8),
        # Foliage (`_LEAF_RE` compatible)
        "bark": m("树木·国槐树皮_bark", "#584e43", "plain", rough=0.88),
        "bark_white": m("树木·冬季涂白树干_bark", "#e6e4dc", "paint", rough=0.78),
        "twig_winter": m("树木·冬枝_twig", "#76695a", "plain", rough=0.84),
        "pine0": m("树木·常绿松柏深绿_pine0", "#223823", "leaf", rough=0.78),
        "pine1": m("树木·常绿松柏中绿_pine1", "#314d2f", "leaf", rough=0.75),
        "willow_leaf0": m("树木·通惠河垂柳嫩绿_leaf", "#6b8f3c", "leaf", rough=0.70),
        "willow_leaf1": m("树木·通惠河垂柳翠绿_leaf", "#557a32", "leaf", rough=0.72),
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
# 1. TONGHUI RIVER MARBLE BALUSTRADE, ARCH BRIDGE, WEEPING WILLOWS & ROADS
# ============================================================================

def _carved_marble_balustrade_span(
    scope: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    z0: float,
    p: Dict[str, Any],
    detailed: bool = True,
) -> None:
    """Builds authentic Beijing carved white-marble balustrade (`汉白玉雕花石栏杆与莲花望柱`, `SV15`!)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.8:
        return
    yaw = math.atan2(dy, dx)
    ux, uy = dx / L, dy / L
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    m_mb, m_rl = p["marble_white"], p["marble_relief"]

    # Continuous bottom stone curb plinth + lower & upper moulded marble rails
    scope.box((cx, cy, z0 + 0.11), (L, 0.28, 0.22), m_mb, local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.30), (L, 0.15, 0.10), m_mb, local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.94), (L, 0.22, 0.12), m_mb, local_yaw=yaw)

    post_pitch = 2.7 if detailed else 5.4
    n_bays = max(1, int(round(L / post_pitch)))
    step = L / n_bays
    for i in range(n_bays + 1):
        px = p0[0] + ux * (i * step)
        py = p0[1] + uy * (i * step)
        # Square `望柱` newel post + necking collar + carved lotus finial cap!
        scope.box((px, py, z0 + 0.60), (0.30, 0.30, 1.16), m_mb, local_yaw=yaw)
        if detailed:
            scope.box((px, py, z0 + 1.21), (0.36, 0.36, 0.08), m_rl, local_yaw=yaw)
            scope.cylinder((px, py, z0 + 1.25), (px, py, z0 + 1.42), 0.13, m_mb, segments=10, r2=0.06)
        if i < n_bays:
            bx = p0[0] + ux * ((i + 0.5) * step)
            by = p0[1] + uy * ((i + 0.5) * step)
            # Carved central lotus-cloud relief slab flanked by open lattice slots so river water glints through!
            scope.box((bx, by, z0 + 0.62), (step * 0.52, 0.11, 0.48), m_rl, local_yaw=yaw)
            if detailed:
                for sgn_s in (-1.0, 1.0):
                    sx_p = bx + ux * (sgn_s * step * 0.34)
                    sy_p = by + uy * (sgn_s * step * 0.34)
                    scope.box((sx_p, sy_p, z0 + 0.62), (0.12, 0.10, 0.52), m_mb, local_yaw=yaw)


def _weeping_willow_tree(
    scope: Any,
    x: float,
    y: float,
    z: float,
    lean_dx: float,
    lean_dy: float,
    p: Dict[str, Any],
    rng: Random,
    scale: float = 1.0,
) -> None:
    """Builds a graceful overhanging Beijing Weeping Willow (`垂柳`) with drooping golden-green fronds (`SV15`!)."""
    wl = scope.child((x, y, z), 0.0)
    # Leaning multi-bough willow trunk reaching out toward the water embankment
    top_x, top_y, top_z = lean_dx * 2.2 * scale, lean_dy * 2.2 * scale, 4.6 * scale
    wl.cylinder((0.0, 0.0, 0.0), (top_x * 0.5, top_y * 0.5, 2.3 * scale), 0.24 * scale, p["bark"], segments=8, r2=0.18 * scale)
    wl.cylinder((top_x * 0.5, top_y * 0.5, 2.2 * scale), (top_x, top_y, top_z), 0.17 * scale, p["bark"], segments=8, r2=0.10 * scale)

    leaves = (p["willow_leaf0"], p["willow_leaf1"])
    for bi in range(7):
        ang = bi * (math.tau / 7.0) + rng.uniform(-0.25, 0.25)
        rad = rng.uniform(1.8, 3.1) * scale
        bx = top_x + math.cos(ang) * rad
        by = top_y + math.sin(ang) * rad
        bz = top_z + rng.uniform(0.3, 1.3) * scale
        wl.cylinder((top_x * 0.85, top_y * 0.85, top_z - 0.5 * scale), (bx, by, bz), 0.08 * scale, p["bark"], segments=6, r2=0.03 * scale)
        # Upper willow crown dome + 4 cascading drooping willow frond curtains hanging down toward the river!
        lm = leaves[bi % 2]
        wl.cylinder((bx, by, bz - 0.35 * scale), (bx, by, bz + 0.95 * scale), 1.35 * scale, lm, segments=8, r2=0.65 * scale)
        for fi in range(4):
            fang = ang + (fi - 1.5) * 0.48
            fx = bx + math.cos(fang) * 0.85 * scale
            fy = by + math.sin(fang) * 0.85 * scale
            drop_len = rng.uniform(2.6, 3.9) * scale
            wl.cylinder((fx, fy, bz - 0.1 * scale), (fx + lean_dx * 0.35, fy + lean_dy * 0.35, max(-0.4, bz - drop_len)), 0.24 * scale, leaves[(bi + fi) % 2], segments=6, r2=0.06 * scale)


def _build_tonghui_traditional_arch_bridge(scope: Any, p: Dict[str, Any]) -> None:
    """Builds the 3-arch carved white-marble & stone landscape bridge across Tonghui River (`SV15` midground!)."""
    # Spans orthogonally across Tonghui River at `X ≈ 158`, from South bank `(164.2, -851.8)` to North bank `(151.0, -817.6)`
    sx, sy = 164.2, -851.8
    nx_p, ny_p = 151.0, -817.6
    dx, dy = nx_p - sx, ny_p - sy
    L = math.hypot(dx, dy)
    yaw = math.atan2(dy, dx)
    br = scope.child((0.5 * (sx + nx_p), 0.5 * (sy + ny_p), 0.0), yaw)
    deck_w = 8.2

    # 2 Cutwater Stone River Piers (`x_local = -5.8m, +5.8m`)
    for px_p in (-5.8, 5.8):
        br.box((px_p, 0.0, -0.15), (2.2, deck_w + 1.4, 2.7), p["river_stone"])
        br.cylinder((px_p, (deck_w + 1.4) * 0.5, -1.5), (px_p, (deck_w + 1.4) * 0.5, 1.2), 1.05, p["river_stone"], segments=10)
        br.cylinder((px_p, -(deck_w + 1.4) * 0.5, -1.5), (px_p, -(deck_w + 1.4) * 0.5, 1.2), 1.05, p["river_stone"], segments=10)

    # Cambered Arched Bridge Deck (`x in [-L/2 .. +L/2]`, `Z = 0.25m` at banks rising smoothly to `Z = 3.25m` at crown!)
    n_seg = 18
    xs = np.linspace(-L * 0.5 - 2.5, L * 0.5 + 2.5, n_seg + 1)

    def deck_z(xv: float) -> float:
        u = min(1.0, abs(xv) / (L * 0.5 + 2.5))
        return 0.22 + 3.05 * (math.cos(u * math.pi * 0.5) ** 1.35)

    for i in range(n_seg):
        xa, xb = float(xs[i]), float(xs[i + 1])
        za, zb = deck_z(xa), deck_z(xb)
        br.beam((xa, 0.0, za - 0.22), (xb, 0.0, zb - 0.22), deck_w, 0.48, p["river_stone"])
        br.beam((xa, 0.0, za + 0.04), (xb, 0.0, zb + 0.04), deck_w - 0.8, 0.08, p["asphalt_service"])
        # Carved white-marble bridge balustrades & posts on both sides of the arched deck!
        for sgn_w in (-1.0, 1.0):
            yw = sgn_w * (deck_w * 0.5 - 0.22)
            br.beam((xa, yw, za + 0.96), (xb, yw, zb + 0.96), 0.22, 0.12, p["marble_white"])
            br.beam((xa, yw, za + 0.16), (xb, yw, zb + 0.16), 0.26, 0.24, p["marble_white"])
            br.beam((xa, yw, za + 0.56), (xb, yw, zb + 0.56), 0.12, 0.46, p["marble_relief"])
            br.box((xa, yw, za + 0.62), (0.30, 0.30, 1.22), p["marble_white"])
            br.cylinder((xa, yw, za + 1.24), (xa, yw, za + 1.40), 0.13, p["marble_white"], segments=8, r2=0.06)

    # 3 Traditional Semicircular Carved Stone Arch Rings (`center span + 2 side spans`)
    for acx, arad, az0 in ((0.0, 4.7, -0.15), (-10.4, 3.5, -0.25), (10.4, 3.5, -0.25)):
        for ai in range(10):
            a0, a1 = math.pi * ai / 10.0, math.pi * (ai + 1) / 10.0
            x0_a, z0_a = acx - arad * math.cos(a0), az0 + arad * 0.68 * math.sin(a0)
            x1_a, z1_a = acx - arad * math.cos(a1), az0 + arad * 0.68 * math.sin(a1)
            br.beam((x0_a, 0.0, z0_a), (x1_a, 0.0, z1_a), deck_w + 0.35, 0.46, p["marble_white"])
            # Fill spandrel masonry between arch ring and cambered deck
            xm_a = 0.5 * (x0_a + x1_a)
            zm_top = deck_z(xm_a) - 0.25
            zm_bot = 0.5 * (z0_a + z1_a) + 0.15
            if zm_top > zm_bot + 0.12:
                br.box((xm_a, 0.0, 0.5 * (zm_bot + zm_top)), (abs(x1_a - x0_a) + 0.18, deck_w - 0.1, zm_top - zm_bot), p["river_stone"])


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

    # CRITICAL FIX: Place subgrade seal at Z = -1.95 m (top at -1.70 m) so the Z = -0.85 m Tonghui River is NEVER buried!
    sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -1.95), (x1 - x0 + 2 * pad + 20.0, y1 - y0 + 2 * pad + 20.0, 0.50), p["subgrade"])

    # Surveyed Tonghui River (`通惠河`) channel aligned 1:1 with `SV15` (`eye=[72.0, -892.8], hdg=67.6°`) & `通惠河北路`
    river_knots = [
        (-1730.0, -1005.0),
        (-950.0, -950.0),
        (-88.0, -905.0),
        (35.0, -886.0),
        (72.0, -872.0),
        (165.0, -836.2),
        (248.0, -805.2),
        (350.0, -794.0),
        (603.3, -782.0),
        (1050.0, -752.0),
        (2430.0, -658.0),
    ]
    river_line = LineString(river_knots)
    river_hw = 13.0
    river_water = river_line.buffer(river_hw, cap_style=2, join_style=2).intersection(world_box)
    river_bank = river_line.buffer(30.0, cap_style=2, join_style=2).intersection(world_box)

    surface_bufs = []
    for r in roads:
        if not r.get("bridge"):
            surface_bufs.append(r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1))

    # Surveyed arterial corridor envelopes matching panoid road widths 1:1
    corridor_overrides = [
        (LineString([(-92.0, -1900.0), (-88.0, -905.0), (-85.0, -450.0), (-82.0, 185.0), (-78.0, 960.0), (-80.0, 1700.0)]), 30.0),
        (LineString([(-143.5, -430.0), (-143.5, -80.0)]), 10.2),
        (LineString([(-95.5, 185.0), (-97.5, 520.0)]), 11.5),
        (LineString([(-1720.0, -384.0), (-82.0, -385.0), (1280.0, -384.0), (2420.0, -396.0)]), 35.0),
        (LineString([(-520.0, -414.0), (40.0, -412.0)]), 14.5),
        (LineString([(-1450.0, 174.0), (-67.0, 184.0), (360.0, 188.0), (600.0, 194.0), (1500.0, 204.0)]), 14.8),
        (LineString([(-520.0, -12.0), (620.0, -13.0)]), 12.5),
        (LineString([(-920.0, -610.0), (-150.0, -606.0)]), 12.0),
        (LineString([(-586.0, -830.0), (-584.0, -390.0)]), 11.5),
        # Jinhe West Rd (`X=241`) AND Jinhe East Rd (`金和东路`, `X=372.5`, directly in front of `Pano_GM_05_R`!)
        (LineString([(242.0, -385.0), (240.0, 520.0)]), 12.5),
        (LineString([(374.0, -385.0), (372.5, 195.0), (371.0, 520.0)]), 11.5),
        (LineString([(594.0, -780.0), (594.0, 680.0)]), 13.0),
        (LineString([(-412.0, -385.0), (-414.0, 980.0)]), 12.0),
        (LineString([(-766.0, 172.0), (-774.0, 1080.0)]), 12.5),
        (LineString([(-1056.0, -385.0), (-1052.0, 1550.0)]), 15.5),
        (LineString([(1282.0, -1900.0), (1280.5, -338.0), (1278.0, 1650.0)]), 19.5),
        (LineString([(-1700.0, -962.0), (-60.0, -837.5), (248.0, -784.0), (1050.0, -722.0), (2400.0, -614.0)]), 14.5),
        # Qingfeng Park South Embankment Promenade Road (`SV15` `eye=[72.0, -892.8], hdg=67.6°`!)
        (LineString([(-35.0, -932.5), (35.0, -906.8), (72.0, -892.8), (165.0, -856.8), (248.0, -824.8), (350.0, -812.5)]), 3.05),
    ]
    for ln, hw_ov in corridor_overrides:
        surface_bufs.append(ln.buffer(hw_ov, cap_style=1, join_style=1))

    road_union = s.union_all(surface_bufs).intersection(world_box).simplify(0.22, preserve_topology=True)

    river_bridges = s.union_all([
        s.box(-124.0, -955.0, -52.0, -855.0),
        s.box(578.0, -825.0, 610.0, -735.0),
        s.box(1255.0, -795.0, 1308.0, -695.0),
    ])
    road_minus_river = road_union.difference(river_water.difference(river_bridges))
    sc.paint_shapely(road_minus_river, z=0.0, mat=p["asphalt_main"])

    # Shimmering Open Tonghui River Water (`Z = -0.82 m` translucent reflective water over `Z = -1.52 m` dark emerald riverbed!)
    water_open = river_water.difference(river_bridges)
    sc.paint_shapely(water_open, z=-1.52, mat=p["river_bed"])
    sc.paint_shapely(water_open, z=-0.82, mat=p["river_water"])
    bank_green = river_bank.difference(river_water).difference(road_minus_river)
    sc.paint_shapely(bank_green, z=0.18, mat=p["park_grass"], skirt_z=-1.52, skirt_mat=p["river_stone"])

    # Continuous Carved White-Marble Riverside Balustrades (`汉白玉雕花石栏杆与望柱`) lining BOTH North & South Embankments!
    riv_len = river_line.length
    step_bal = 10.8
    for s_riv in np.arange(720.0, min(riv_len - 15.0, 3100.0), step_bal):
        pt_a = river_line.interpolate(float(s_riv))
        pt_b = river_line.interpolate(float(s_riv + step_bal))
        mx_r = 0.5 * (pt_a.x + pt_b.x)
        if any(lo <= mx_r <= hi for lo, hi in ((-128.0, -48.0), (153.5, 163.5), (574.0, 614.0), (1250.0, 1312.0))):
            continue
        dx_r, dy_r = pt_b.x - pt_a.x, pt_b.y - pt_a.y
        Lr = max(1e-4, math.hypot(dx_r, dy_r))
        nx_r, ny_r = -dy_r / Lr, dx_r / Lr
        is_sv15_hero = -20.0 <= mx_r <= 340.0
        for sgn_b in (-1.0, 1.0):
            off_b = sgn_b * (river_hw + 0.45)
            p_start = (pt_a.x + off_b * nx_r, pt_a.y + off_b * ny_r)
            p_end = (pt_b.x + off_b * nx_r, pt_b.y + off_b * ny_r)
            _carved_marble_balustrade_span(sc, p_start, p_end, 0.18, p, detailed=is_sv15_hero)

    # Traditional 3-Arch Stone/Concrete & White-Marble Bridge across Tonghui River (`SV15` midground!)
    _build_tonghui_traditional_arch_bridge(sc, p)

    # SV15 Qingfeng Park Promenade Hedges, Spherical Topiary Shrubs, Utility Poles, Cypresses & Cascading Weeping Willows!
    sv15_prom = LineString([(35.0, -906.8), (72.0, -892.8), (165.0, -856.8), (248.0, -824.8)])
    for s_pr in np.arange(0.0, sv15_prom.length - 4.0, 4.8):
        pa = sv15_prom.interpolate(float(s_pr))
        pb = sv15_prom.interpolate(float(s_pr + 4.4))
        dx_p, dy_p = pb.x - pa.x, pb.y - pa.y
        Lp = max(1e-4, math.hypot(dx_p, dy_p))
        nx_p, ny_p = -dy_p / Lp, dx_p / Lp
        pyaw = math.atan2(dy_p, dx_p)
        mcx, mcy = 0.5 * (pa.x + pb.x), 0.5 * (pa.y + pb.y)
        # Keep >4.5m radial clearance around SV15 camera (72.0, -892.8)
        if math.hypot(mcx - 72.0, mcy - (-892.8)) >= 6.2:
            # Left curb: manicured green hedge + sculpted spherical topiary bush (`SV15` lower-left!)
            lx_h, ly_h = mcx + 3.55 * nx_p, mcy + 3.55 * ny_p
            sc.box((lx_h, ly_h, 0.44), (3.2, 0.95, 0.62), p["hedge_dark"], local_yaw=pyaw)
            sx_sp, sy_sp = pb.x + 3.55 * nx_p, pb.y + 3.55 * ny_p
            sc.cylinder((sx_sp, sy_sp, 0.25), (sx_sp, sy_sp, 1.18), 0.66, p["hedge_sphere"], segments=12, r2=0.40)
            # Right curb: continuous trimmed green hedge (`SV15` lower-right!)
            rx_h, ry_h = mcx - 3.55 * nx_p, mcy - 3.55 * ny_p
            sc.box((rx_h, ry_h, 0.50), (4.7, 1.10, 0.76), p["hedge_dark"], local_yaw=pyaw)

    # Utility poles & conical evergreen cypresses on right side of SV15 promenade + tall winter deciduous tree on left!
    for s_up in (62.0, 98.0, 138.0):
        pt_u = sv15_prom.interpolate(s_up)
        px_u, py_u = pt_u.x + 0.36 * 12.5, pt_u.y - 0.93 * 5.2
        sc.cylinder((px_u, py_u, 0.15), (px_u, py_u, 9.2), 0.16, p["wood_pole"], segments=10, r2=0.11)
        sc.box((px_u, py_u, 8.6), (0.14, 1.8, 0.12), p["galv_steel"])
    for idx_cy, s_cy in enumerate((74.0, 82.0, 90.0, 118.0)):
        pt_c = sv15_prom.interpolate(s_cy)
        evergreen_cypress(sc.child((pt_c.x + 3.2, pt_c.y - 6.8, 0.18)), Random(5300 + idx_cy), p["bark"], (p["pine0"], p["pine1"]), height=8.2, radius=1.95)
    winter_street_tree(sc.child((108.0, -873.5, 0.18)), Random(5399), p["bark"], p["twig_winter"], scale=1.28, fine_branches=True, trunk_sides=10)

    # Dense Overhanging Weeping Willows (`垂柳`) lining both embankments of Tonghui River (`SV15` & `GM-HO2-S`!)
    w_rng = Random(202615)
    for idx_w, sw_r in enumerate(np.arange(1480.0, 2320.0, 18.0)):
        pt_w = river_line.interpolate(float(sw_r))
        pt_w2 = river_line.interpolate(float(sw_r + 1.0))
        dx_w, dy_w = pt_w2.x - pt_w.x, pt_w2.y - pt_w.y
        Lw = max(1e-4, math.hypot(dx_w, dy_w))
        nx_w, ny_w = -dy_w / Lw, dx_w / Lw
        if any(lo <= pt_w.x <= hi for lo, hi in ((-128.0, -48.0), (150.0, 168.0), (574.0, 614.0))):
            continue
        for sgn_w in (-1.0, 1.0):
            wx = pt_w.x + sgn_w * (river_hw + 1.65) * nx_w
            wy = pt_w.y + sgn_w * (river_hw + 1.65) * ny_w
            if math.hypot(wx - 72.0, wy - (-892.8)) < 8.5:
                continue
            # Lean outward over the water (`-sgn_w * nx_w, -sgn_w * ny_w`)!
            _weeping_willow_tree(
                sc, wx, wy, 0.18,
                -sgn_w * nx_w, -sgn_w * ny_w,
                p, w_rng, scale=w_rng.uniform(0.95, 1.22),
            )

    # Raised urban block sidewalk/plaza base (`Z = 0.15 m`) with granite curb skirts
    sidewalk_blocks = world_box.difference(road_minus_river).difference(river_bank).simplify(0.25, preserve_topology=True)
    sc.paint_shapely(sidewalk_blocks, z=0.15, mat=p["sidewalk_paver"], skirt_z=0.0, skirt_mat=p["curb_granite"])

    # Major green parks (`CBD中央公园`, `庆丰公园南北岸`, `建外SOHO绿地`)
    park_zones = [
        s.box(92.0, -342.0, 396.0, -24.0),
        s.box(-450.0, -985.0, 950.0, -795.0),
        s.box(-855.0, -820.0, -180.0, -618.0),
    ]
    bldg_keep = s.union_all([b["poly"].buffer(3.2, join_style=2) for b in buildings])
    parks_clean = s.union_all(park_zones).difference(road_minus_river.buffer(2.5)).difference(river_water).difference(bldg_keep).simplify(0.35, preserve_topology=True)
    sc.paint_shapely(parks_clean, z=0.158, mat=p["park_grass"])

    # CBD Central Park Axial Reflecting Pools & Granite Promenade + SOUTH EDGE GREEN CONSTRUCTION HOARDING (`GM-07-F/R`)
    prom = s.box(148.0, -326.0, 352.0, -32.0).difference(road_minus_river.buffer(2.0))
    sc.paint_shapely(prom, z=0.165, mat=p["plaza_granite"])
    for px0, px1, py0, py1 in ((272.0, 334.0, -272.0, -76.0), (172.0, 218.0, -262.0, -86.0)):
        sc.paint_shapely(s.box(px0, py0, px1, py1), z=0.22, mat=p["river_water"], skirt_z=0.16, skirt_mat=p["plaza_dark"])

    for hx_p in np.arange(18.0, 350.0, 6.0):
        if 114.0 <= hx_p <= 136.0:
            continue
        sc.box((float(hx_p) + 3.0, -345.5, 1.75), (5.92, 0.18, 3.20), p["hoard_green"])
        sc.box((float(hx_p) + 3.0, -345.5, 3.38), (6.0, 0.26, 0.10), p["paint_white"])
        sc.box((float(hx_p) + 3.0, -345.38, 1.78), (1.35, 0.05, 1.18), p["paint_white"])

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
                    # Elastomeric bearing block on pier cap (`橡胶支座`, crisp under-bridge structural detail!)
                    psc.box((0.0, oy, soffit_z + 0.04), (0.95, 1.05, 0.18), p["haz_black"])
                    if with_pvc_and_hazard:
                        for hz_i, hz_z in enumerate(np.arange(0.28, min(1.58, ph_col - 0.2), 0.22)):
                            psc.box((0.0, oy, float(hz_z)), (1.78, 1.90, 0.11), p["haz_yellow"] if hz_i % 2 == 0 else p["haz_black"])
                        if idx_c == 0:
                            psc.cylinder((0.95, oy, 0.05), (0.95, oy, soffit_z - 0.28), 0.085, p["pvc_white"], segments=10)
                            psc.cylinder((0.95, oy, soffit_z - 0.28), (0.95, oy + (1.4 if oy >= 0 else -1.4), soffit_z + 0.12), 0.080, p["pvc_white"], segments=10)
                            for z_cl in np.arange(1.2, soffit_z - 0.5, 1.3):
                                psc.box((0.95, oy, float(z_cl)), (0.14, 0.24, 0.06), p["galv_steel"])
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

    # 1. GUOMAO 3-LEVEL INTERCHANGE (`GM-01-F/R`, `GM-02-F/R`, `SV03`)
    ns_high = _span_curve([(-88.0, -860.0), (-85.0, -600.0), (-84.0, -386.0), (-82.0, -140.0), (-78.0, -16.0)], 0.0, 175.0, 690.0, 844.0, z_peak=12.2)
    _extrude_box_girder_viaduct(br, ns_high, deck_w=24.0, girder_d=1.85, p=p, pier_every_m=34.0)

    ns_west_ramp = _span_curve([(-118.0, -620.0), (-119.5, -412.0), (-120.5, -265.0), (-116.0, -105.0)], 0.0, 95.0, 415.0, 515.0, z_peak=6.85)
    _extrude_box_girder_viaduct(br, ns_west_ramp, deck_w=17.5, girder_d=1.50, p=p, pier_every_m=30.0, twin_piers=True, under_fence_x=-131.5)

    ns_east_ramp = _span_curve([(-53.0, -610.0), (-52.0, -412.0), (-52.0, -265.0), (-56.0, -115.0)], 0.0, 95.0, 395.0, 495.0, z_peak=6.85)
    _extrude_box_girder_viaduct(br, ns_east_ramp, deck_w=15.0, girder_d=1.48, p=p, pier_every_m=30.0)

    for yc_deck in (-406.0, -385.0, -364.0):
        c_deck = _span_curve([(-126.0, yc_deck), (-86.0, yc_deck), (-46.0, yc_deck)], 0.0, 1.0, 79.0, 80.0, z_peak=6.80, step=13.0)
        _extrude_box_girder_viaduct(br, c_deck, deck_w=21.5, girder_d=1.52, p=p, pier_every_m=26.0)

    th_south_span = _span_curve([(-93.0, -1235.0), (-90.0, -1040.0), (-88.0, -905.0), (-87.0, -735.0)], 0.0, 115.0, 390.0, 500.0, z_peak=6.55)
    _extrude_box_girder_viaduct(br, th_south_span, deck_w=23.5, girder_d=1.52, p=p, pier_every_m=34.0)

    for fx_s, fy_s, fyaw, lbl_top, lbl_sub in (
        (-128.6, -408.0, -math.pi * 0.5, "国贸桥", "GUOMAO Bridge"),
        (-43.8, -408.0, math.pi * 0.5, "国贸桥", "东三环中路"),
        (-84.0, -419.2, 0.0, "建国门外大街", "限高 4.5m"),
    ):
        pl = br.child((fx_s, fy_s, 5.92), fyaw)
        pl.box((0.0, 0.0, 0.0), (4.8, 0.14, 1.12), p["sign_blue"])
        pl.text_3d(lbl_top, (0.0, -0.10, 0.18), 0.42, p["sign_white"], max_width=4.2, depth=0.04)
        pl.text_3d(lbl_sub, (0.0, -0.10, -0.28), 0.22, p["sign_white"], max_width=4.2, bold=False, depth=0.03)
        pl.box((3.6, -0.12, -0.05), (1.35, 0.24, 0.44), p["haz_black"])
        pl.cylinder((3.2, -0.25, -0.05), (3.2, -0.28, -0.05), 0.13, p["sig_red"], segments=12)
        pl.cylinder((4.0, -0.25, -0.05), (4.0, -0.28, -0.05), 0.13, p["sig_green"], segments=12)

    # SV03 Under-Bridge Traffic Signal Cantilever Pole (`(-56.5, -406.0)`, visible in `SV03`!)
    sv3_sig = br.child((-56.5, -406.0, 0.0), 0.0)
    sv3_sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.1), 0.14, p["galv_steel"], segments=10)
    sv3_sig.beam((0.0, 0.0, 4.65), (-6.8, 0.0, 4.65), 0.12, 0.12, p["galv_steel"])
    sv3_sig.box((-3.5, -0.12, 4.65), (2.2, 0.10, 0.62), p["sign_blue"])
    sv3_sig.text_3d("东三环中路", (-3.5, -0.20, 4.65), 0.28, p["sign_white"], max_width=1.9, depth=0.03)

    for cb_x, cb_y in ((-98.0, -398.5), (-74.0, -398.5)):
        br.box((cb_x, cb_y, 1.45), (5.6, 3.2, 2.75), p["subway_roof"])
        br.box((cb_x, cb_y, 2.86), (5.8, 3.4, 0.16), p["smart_pole"])
    for wb_i, wb_x in enumerate(np.arange(-112.0, -60.0, 1.8)):
        br.box((float(wb_x), -402.8, 0.45), (1.65, 0.48, 0.86), p["bar_red"] if wb_i % 2 == 0 else p["paint_white"])
    enf = br.child((-108.0, -425.5, 0.15), math.pi * 0.5)
    enf.box((0.0, 0.0, 1.55), (6.4, 3.6, 3.10), p["guard_white"])
    enf.box((0.0, 0.0, 2.86), (6.55, 3.75, 0.56), p["sign_blue"])
    enf.text_3d("国贸桥综合执法站", (0.0, -1.92, 2.86), 0.28, p["sign_white"], max_width=5.6, depth=0.03)

    # 2. GUANGHUA BRIDGE OVERPASS & NORTH VERTICAL-GROOVED CONCRETE RETAINING WALL (`GM-03-F/R`)
    gh_span = _span_curve([(-75.0, 20.0), (-73.5, 110.0), (-73.0, 184.0), (-73.5, 248.0)], 0.0, 88.0, 224.0, 228.0, z_peak=6.15)
    _extrude_box_girder_viaduct(br, gh_span, deck_w=23.2, girder_d=1.48, p=p, pier_every_m=32.0)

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
        br.box((-73.5, ym_r, zm_r * 0.5), (22.6, seg_l + 0.05, zm_r), p["retaining_conc"])
        br.beam((-73.5, ya, za + 0.03), (-73.5, yb, zb + 0.03), 21.6, 0.06, p["asphalt_main"])
        for wx_p in (-84.55, -62.45):
            br.beam((wx_p, ya, za + 0.46), (wx_p, yb, zb + 0.46), 0.48, 0.92, p["bridge_conc"])
            br.beam((wx_p, ya, za + 1.12), (wx_p, yb, zb + 1.12), 0.09, 0.08, p["galv_steel"])
        for gy_p in (ya + 0.25, ya + 0.5 * seg_l, yb - 0.25):
            br.box((-84.86, gy_p, zm_r * 0.5), (0.14, 0.24, zm_r), p["bridge_soffit"])

    ex_sign = br.child((-85.6, 373.5, 0.15), math.pi)
    ex_sign.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.5), 0.08, p["galv_steel"], segments=8)
    ex_sign.box((0.0, -0.08, 2.15), (1.35, 0.10, 1.85), p["sign_blue"])
    ex_sign.text_3d("出口", (0.0, -0.15, 2.35), 0.36, p["sign_white"], max_width=1.1, depth=0.03)

    gt3 = br.child((-85.2, 354.0, 0.15), math.pi)
    gt3.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.4), 0.22, p["galv_steel"], segments=12)
    gt3.beam((0.0, 0.0, 6.6), (-7.8, 0.0, 6.6), 0.24, 0.85, p["galv_steel"])
    gt3.box((-4.2, -0.18, 6.65), (6.4, 0.14, 3.2), p["sign_blue"])
    gt3.text_3d("双井桥", (-4.2, -0.28, 7.65), 0.52, p["sign_white"], max_width=5.6, depth=0.04)
    gt3.text_3d("建国路   国贸桥", (-4.2, -0.28, 6.55), 0.42, p["sign_white"], max_width=5.8, depth=0.04)

    # Hujialou Bridge Elevated Overpass (`SV13` `eye=[-66.5, 772.0]` sees elevated viaduct on left at `X ≈ -83.5`, `Z = 6.2m`!)
    hj_span = _span_curve([(-82.5, 645.0), (-83.5, 765.0), (-84.0, 960.0), (-84.5, 1135.0)], 0.0, 105.0, 395.0, 490.0, z_peak=6.2)
    _extrude_box_girder_viaduct(br, hj_span, deck_w=21.0, girder_d=1.48, p=p, pier_every_m=34.0)

    # 3. DABEIYAO EAST SINGLE-SPAN STEEL BOX-GIRDER PEDESTRIAN FOOTBRIDGE (`GM-10-F/R`)
    fb_x = 358.0
    fb_y0, fb_y1 = -404.0, -348.0
    fb_yc, fb_span = 0.5 * (fb_y0 + fb_y1), fb_y1 - fb_y0
    z_fb_deck = 6.22
    br.box((fb_x, fb_yc, z_fb_deck - 0.52), (4.2, fb_span + 1.6, 1.04), p["footbridge_steel"])
    br.box((fb_x, fb_yc, z_fb_deck + 0.04), (3.9, fb_span + 1.2, 0.08), p["plaza_dark"])
    for sgn_x in (-1.0, 1.0):
        rx_f = fb_x + sgn_x * 2.02
        br.box((rx_f, fb_yc, z_fb_deck + 1.12), (0.08, fb_span + 1.4, 0.07), p["smart_pole"])
        br.box((rx_f, fb_yc, z_fb_deck + 0.16), (0.08, fb_span + 1.4, 0.06), p["smart_pole"])
        for ry_b in np.arange(fb_y0 - 0.5, fb_y1 + 0.6, 0.55):
            br.cylinder((rx_f, float(ry_b), z_fb_deck), (rx_f, float(ry_b), z_fb_deck + 1.12), 0.022, p["smart_pole"], segments=6)
    for py_pier in (-403.5, -389.5, -361.5, -348.5):
        br.cylinder((fb_x, py_pier, 0.0), (fb_x, py_pier, z_fb_deck - 1.02), 0.52, p["footbridge_steel"], segments=14)
    for sy_ramp, sgn_dir in ((-346.8, -1.0), (-405.2, -1.0), (-346.8, 1.0), (-405.2, 1.0)):
        x_top = fb_x + sgn_dir * 2.2
        x_bot = fb_x + sgn_dir * 18.5
        br.beam((x_top, sy_ramp, z_fb_deck - 0.35), (x_bot, sy_ramp, 0.25), 2.35, 0.55, p["footbridge_steel"])
        br.beam((x_top, sy_ramp - 1.1, z_fb_deck + 0.85), (x_bot, sy_ramp - 1.1, 1.25), 0.07, 0.07, p["smart_pole"])
        br.beam((x_top, sy_ramp + 1.1, z_fb_deck + 0.85), (x_bot, sy_ramp + 1.1, 1.25), 0.07, 0.07, p["smart_pole"])


# ============================================================================
# 3. SUBWAY EXITS (`E1`, `G`, `D`), ORNATE GOLD GUARDRAILS, SMART POLES & TREES
# ============================================================================

def _white_lotus_guardrail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], z0: float = 0.0) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.5:
        return
    yaw = math.atan2(dy, dx)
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


def _ornate_beijing_gold_guardrail(
    scope: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p: Dict[str, Any],
    z0: float = 0.0,
    with_ochre_curb: bool = True,
    detailed_balusters: bool = True,
) -> None:
    """Builds Chang'an Ave / Jianguo Rd / Xidawang Rd's iconic ornate bronze-gold Beijing median guardrail (`SV21` foreground!)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.5:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    zb = z0 + (0.09 if with_ochre_curb else 0.0)
    if with_ochre_curb:
        scope.box((cx, cy, z0 + 0.045), (L, 0.44, 0.09), p["curb_ochre"], local_yaw=yaw)
        scope.box((cx, cy, z0 + 0.008), (L, 0.88, 0.012), p["paint_white"], local_yaw=yaw)

    # Top & bottom bronze-gold rails + square cast-iron lotus pedestals every 2.8m + fine vertical pickets
    scope.box((cx, cy, zb + 0.96), (L, 0.065, 0.055), p["rail_gold"], local_yaw=yaw)
    scope.box((cx, cy, zb + 0.82), (L, 0.045, 0.035), p["rail_gold_cap"], local_yaw=yaw)
    scope.box((cx, cy, zb + 0.16), (L, 0.060, 0.050), p["rail_gold"], local_yaw=yaw)

    n_bays = max(1, int(round(L / 2.8)))
    for i in range(n_bays + 1):
        t = i / n_bays
        px, py = p0[0] + dx * t, p0[1] + dy * t
        # Cast dark-bronze base shoe + square column + gilded lotus cap finial (`SV21` foreground!)
        scope.box((px, py, zb + 0.06), (0.28, 0.34, 0.12), p["plaza_dark"], local_yaw=yaw)
        scope.box((px, py, zb + 0.55), (0.14, 0.14, 1.02), p["rail_gold"], local_yaw=yaw)
        scope.box((px, py, zb + 1.10), (0.18, 0.18, 0.09), p["rail_gold_cap"], local_yaw=yaw)
        if detailed_balusters and i < n_bays:
            for k in range(1, 10):
                tf = (i + k / 10.0) / n_bays
                bx, by = p0[0] + dx * tf, p0[1] + dy * tf
                scope.box((bx, by, zb + 0.52), (0.026, 0.028, 0.72), p["rail_gold"], local_yaw=yaw)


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
    sp = scope.child((x, y, 0.15), yaw)
    sp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.6), 0.17, p["smart_pole"], segments=12, r2=0.12)
    sp.box((0.0, -1.65, 9.15), (0.18, 3.30, 0.14), p["smart_pole"])
    sp.box((0.0, -2.85, 9.06), (0.28, 0.85, 0.05), p["lamp_emit"])
    sp.box((0.0, 0.95, 6.45), (0.14, 1.90, 0.11), p["smart_pole"])
    sp.box((0.0, 1.65, 6.38), (0.22, 0.60, 0.04), p["lamp_emit"])
    sp.box((0.18, -0.25, 4.35), (0.24, 0.45, 0.12), p["paint_white"])
    sp.cylinder((0.24, -0.42, 4.18), (0.24, -0.42, 4.32), 0.11, p["paint_white"], segments=12)
    if with_bike_sign:
        sp.cylinder((-0.19, 0.0, 3.05), (0.19, 0.0, 3.05), 0.34, p["sign_blue"], segments=18)


def _avenue_curved_lamp(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], double_arm: bool = False) -> None:
    lp = scope.child((x, y, 0.15), yaw)
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.6), 0.14, p["galv_steel"], segments=10, r2=0.08)
    for sgn in (-1.0, 1.0) if double_arm else (-1.0,):
        lp.beam((0.0, 0.0, 10.2), (0.0, sgn * 2.4, 10.95), 0.08, 0.08, p["galv_steel"])
        lp.box((0.0, sgn * 2.55, 10.92), (0.30, 0.65, 0.08), p["lamp_emit"])


def _winter_tree_white_trunk(
    scope: Any,
    x: float,
    y: float,
    z: float,
    p: Dict[str, Any],
    seed: int,
    scale: float = 1.04,
    fine: bool = True,
    with_stakes: bool = False,
) -> None:
    scope.cylinder((x, y, z), (x, y, z + 1.22 * scale), 0.145 * scale, p["bark_white"], segments=10, r2=0.13 * scale)
    if with_stakes:
        for ang_s in (0.4, 2.5, 4.6):
            bx_s = x + math.cos(ang_s) * 0.68 * scale
            by_s = y + math.sin(ang_s) * 0.68 * scale
            tx_s = x + math.cos(ang_s) * 0.15 * scale
            ty_s = y + math.sin(ang_s) * 0.15 * scale
            scope.cylinder((bx_s, by_s, z), (tx_s, ty_s, z + 1.48 * scale), 0.032, p["stake_wood"], segments=6)
    winter_street_tree(scope.child((x, y, z)), Random(seed), p["bark"], p["twig_winter"], scale=scale, fine_branches=fine, trunk_sides=10 if fine else 8)


def build_hero_corridor_streetscapes(ir: Any, p: Dict[str, Any]) -> None:
    """Builds exact 1:1 streetview foregrounds across all `GM-01..10` and `SV01..21` corridors!"""
    st = ir.batch("guomao_hero_corridor_streetscapes", category="core")
    cyc_pal = p["cycle_pal"]

    # ------------------------------------------------------------------
    # A. CORRIDOR GM-01 (`GM-01-F/R`, `SV05`): Subway Exit E1, Double Brown Railings & Trees
    # ------------------------------------------------------------------
    e1 = st.child((-157.2, -283.5, 0.15), 0.0)
    e1_w, e1_l, e1_h = 4.8, 17.6, 3.45
    e1.box((0.0, 0.0, e1_h + 0.14), (e1_w + 0.45, e1_l + 0.55, 0.28), p["subway_roof"])
    e1.box((0.0, 0.0, e1_h * 0.5), (e1_w, e1_l, e1_h), p["subway_glass"])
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
    e1_hdr = e1.child((0.0, -e1_l * 0.5 - 0.06, e1_h - 0.36), 0.0)
    e1_hdr.box((0.0, 0.0, 0.0), (e1_w + 0.1, 0.16, 0.66), p["subway_navy"])
    e1_hdr.text_3d("国贸站  E1口", (0.0, -0.11, 0.0), 0.28, p["sign_white"], max_width=e1_w - 0.4, depth=0.03)
    st.box((-154.2, -294.2, 1.95), (0.62, 0.26, 3.60), p["subway_navy"])
    st.cylinder((-154.2, -294.2, 3.82), (-154.2, -293.92, 3.82), 0.36, p["sign_blue"], segments=16)

    _brown_post_rail(st, (-151.6, -342.0), (-151.6, -175.0), p, z0=0.15, mat_key="rail_brown", h_top=0.84)
    _brown_post_rail(st, (-147.8, -342.0), (-147.8, -175.0), p, z0=0.0, mat_key="rail_brown", h_top=0.78)
    for k_t1, ty_1 in enumerate(range(-332, -176, 11)):
        _winter_tree_white_trunk(st, -153.2, float(ty_1), 0.15, p, 6100 + k_t1, scale=1.08, fine=(-305 <= ty_1 <= -215))

    # ------------------------------------------------------------------
    # B. CORRIDOR GM-03 (`GM-03-F/R`): Kerry Centre Cylindrical Bollards & Trees
    # ------------------------------------------------------------------
    for bx_y in np.arange(225.0, 355.0, 3.2):
        st.cylinder((-103.6, float(bx_y), 0.15), (-103.6, float(bx_y), 0.82), 0.095, p["stainless"], segments=12)
    for k_t3, ty_3 in enumerate(range(215, 455, 13)):
        _winter_tree_white_trunk(st, -106.5, float(ty_3), 0.15, p, 6300 + k_t3, scale=1.05, fine=(285 <= ty_3 <= 395))
    for ly_3 in range(210, 470, 34):
        _avenue_curved_lamp(st, -85.4, float(ly_3), -math.pi * 0.5, p, double_arm=True)

    # ------------------------------------------------------------------
    # C. CORRIDORS GM-04, GM-05, GM-06 (`光华路` & `金和东路` China Zun Forecourt!):
    #    - North (`Y ≈ 176`) AND East (`X ≈ 360`, `GM-05-R`!) granite bollards, 3-pole wooden staked winter trees,
    #      dark-green bike windbreak screens, colorful Meituan/Hello/Qingju shared bikes, and Jinhe East Rd camera gantry!
    # ------------------------------------------------------------------
    st.beam((-45.0, 184.5, 0.06), (232.0, 187.2, 0.06), 1.35, 0.12, p["curb_ochre"])
    _white_lotus_guardrail(st, (-45.0, 184.95), (232.0, 187.65), p, z0=0.12)
    _white_lotus_guardrail(st, (-45.0, 184.05), (232.0, 186.75), p, z0=0.12)
    _white_lotus_guardrail(st, (10.0, 194.2), (232.0, 196.4), p, z0=0.0)
    _ornate_beijing_gold_guardrail(st, (256.0, 188.0), (576.0, 193.5), p, z0=0.0, with_ochre_curb=True, detailed_balusters=True)
    # Jinhe East Rd center gold guardrail south of Guanghua Rd (`X = 373.0, Y in [20..176]`, `GM-05-R` right!)
    _ornate_beijing_gold_guardrail(st, (373.0, 25.0), (372.6, 176.0), p, z0=0.0, with_ochre_curb=True, detailed_balusters=True)

    # North & East green bike-lane privacy screens (`GM-05-F`, `GM-05-R` & `GM-06-F`)
    for gx0, gx1, gy_s in ((262.0, 355.0, 178.4), (392.0, 520.0, 180.6)):
        st.beam((gx0, gy_s, 0.52), (gx1, gy_s, 0.52), 0.36, 0.84, p["screen_green"])
        st.beam((gx0, gy_s, 0.96), (gx1, gy_s, 0.96), 0.42, 0.06, p["smart_pole"])
    st.beam((362.1, 88.0, 0.52), (361.9, 178.0, 0.52), 0.36, 0.84, p["screen_green"])
    st.beam((362.1, 88.0, 0.96), (361.9, 178.0, 0.96), 0.42, 0.06, p["smart_pole"])

    # Perimeter dark-granite square bollards along China Zun North (`Y=173.2`) & East (`X=358.5`)
    for bx_sq in np.arange(266.0, 357.0, 3.8):
        st.box((float(bx_sq), 173.2, 0.48), (0.40, 0.40, 0.70), p["plaza_dark"])
    for by_sq in np.arange(82.0, 171.0, 4.2):
        st.box((358.4, float(by_sq), 0.48), (0.40, 0.40, 0.70), p["plaza_dark"])

    # Colorful Curbside Shared Bikes (Meituan yellow / Hello blue / Qingju cyan) on BOTH North (`GM-05-F`) & East (`GM-05-R`) Forecourts!
    bike_colors = (cyc_pal["yellow_bike"], cyc_pal["yellow_bike"], cyc_pal["blue_bike"], cyc_pal["cyan_bike"], cyc_pal["yellow_bike"])
    for bi_k, bx_bk in enumerate(np.arange(274.0, 344.0, 0.82)):
        shared_cycle(st.child((float(bx_bk), 176.3, 0.15), math.pi * 0.5), cyc_pal, bike_colors[bi_k % len(bike_colors)])
    for bi_e, by_bk in enumerate(np.arange(134.0, 178.0, 0.82)):
        shared_cycle(st.child((360.3, float(by_bk), 0.15), 0.0), cyc_pal, bike_colors[bi_e % len(bike_colors)])
    for bi_k, bx_bk in enumerate(np.arange(404.0, 442.0, 0.90)):
        shared_cycle(st.child((float(bx_bk), 178.5, 0.15), math.pi * 0.5), cyc_pal, cyc_pal["yellow_bike"])

    # Galvanized L-Shaped Overhead Electronic-Police Camera Gantry spanning Jinhe East Rd (`GM-05-R` right-center!)
    ep5 = st.child((361.4, 159.5, 0.15), -math.pi * 0.5)
    ep5.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.65), 0.17, p["galv_steel"], segments=10)
    ep5.beam((0.0, 0.0, 6.25), (0.0, 13.5, 6.25), 0.14, 0.14, p["galv_steel"])
    ep5.box((0.14, 2.2, 5.75), (0.12, 1.35, 0.62), p["haz_black"])
    for yc_c5 in (4.2, 7.2, 10.2, 12.6):
        ep5.box((0.18, yc_c5, 6.42), (0.36, 0.22, 0.20), p["paint_white"])

    for idx_sp, sx_p in enumerate((256.0, 294.0, 332.0, 356.0, 396.0, 434.0, 474.0, 514.0)):
        _smart_pole_guanghua(st, sx_p, 178.0 if sx_p < 380 else 180.2, math.pi, p, with_bike_sign=(idx_sp in (3, 4)))
        _smart_pole_guanghua(st, sx_p + 12.0, 198.2, 0.0, p, with_bike_sign=False)
    for sy_sp5 in (148.0, 118.0, 88.0):
        _smart_pole_guanghua(st, 361.2, sy_sp5, math.pi * 0.5, p, with_bike_sign=False)

    gh_sig = st.child((362.0, 197.8, 0.15), -math.pi * 0.5)
    gh_sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.8), 0.18, p["paint_white"], segments=10)
    gh_sig.beam((0.0, 0.0, 6.2), (0.0, 7.5, 6.2), 0.14, 0.14, p["paint_white"])
    gh_sig.box((-0.12, 3.2, 6.2), (0.08, 2.6, 0.72), p["sign_blue"])
    gh_sig.child((-0.18, 3.2, 6.2), -math.pi * 0.5).text_3d("光华路", (0.0, 0.0, 0.05), 0.30, p["sign_white"], max_width=2.2, depth=0.03)

    for k_tg, xg_t in enumerate(range(15, 560, 12)):
        if 360 <= xg_t <= 386:
            continue  # Keep Jinhe East Rd intersection clear
        _winter_tree_white_trunk(st, float(xg_t), 198.8, 0.15, p, 6400 + k_tg, scale=1.02, fine=(25 <= xg_t <= 410))
        if xg_t >= 258:
            is_zun = 266 <= xg_t <= 355
            _winter_tree_white_trunk(st, float(xg_t), 177.2, 0.15, p, 6500 + k_tg, scale=1.04 if is_zun else 0.96, fine=(258 <= xg_t <= 430), with_stakes=is_zun)
    # East sidewalk winter street trees along Jinhe East Rd (`GM-05-R` center & left!)
    for k_te, ye_t in enumerate(range(82, 178, 11)):
        _winter_tree_white_trunk(st, 361.0, float(ye_t), 0.15, p, 6580 + k_te, scale=1.06, fine=(ye_t >= 125), with_stakes=True)

    # ------------------------------------------------------------------
    # D. CORRIDORS GM-07, GM-08, GM-10, SV11 (Wanda), SV21 (Beijing SKP / Xidawang Rd):
    # ------------------------------------------------------------------
    sub_g = st.child((125.0, -344.2, 0.15), 0.0)
    sub_g.box((0.0, 0.0, 1.85), (16.5, 4.8, 3.70), p["subway_glass"])
    sub_g.box((0.0, 0.0, 3.78), (16.9, 5.1, 0.24), p["subway_roof"])
    for gx_m in np.linspace(-8.0, 8.0, 11):
        sub_g.box((float(gx_m), -2.42, 1.85), (0.16, 0.16, 3.70), p["subway_roof"])
    sub_g.box((4.2, -2.48, 3.25), (3.8, 0.16, 0.58), p["subway_navy"])
    sub_g.text_3d("国贸站  G口", (4.2, -2.60, 3.25), 0.26, p["sign_white"], max_width=3.4, depth=0.03)

    st.beam((20.0, -371.5, 0.42), (310.0, -373.5, 0.42), 0.58, 0.84, p["bridge_conc"])
    st.beam((20.0, -361.5, 0.35), (310.0, -363.2, 0.35), 0.45, 0.70, p["rail_brown"])

    _brown_post_rail(st, (-415.0, -431.5), (-165.0, -432.5), p, z0=0.15, mat_key="rail_brown", h_top=0.86)
    _white_lotus_guardrail(st, (-445.0, -385.0), (-155.0, -385.5), p, z0=0.0)
    st.box((-282.0, -439.5, 1.85), (11.5, 4.4, 3.4), p["subway_glass"])
    st.box((-282.0, -439.5, 3.62), (11.9, 4.7, 0.22), p["smart_pole"])
    st.box((-338.0, -430.2, 2.75), (9.6, 1.8, 0.16), p["smart_pole"])
    st.box((-338.0, -430.8, 1.45), (9.2, 0.12, 2.35), p["subway_glass"])
    for sx_8, lbl_8 in ((-336.0, "通州  国贸桥"), (-326.0, "东三环辅路")):
        s8 = st.child((sx_8, -396.2, 0.15), -math.pi * 0.5)
        s8.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.4), 0.11, p["galv_steel"], segments=8)
        s8.box((0.0, 0.0, 3.85), (0.10, 3.4, 1.65), p["sign_blue"])
        s8.child((-0.08, 0.0, 3.85), -math.pi * 0.5).text_3d(lbl_8, (0.0, 0.0, 0.0), 0.34, p["sign_white"], max_width=3.0, depth=0.03)

    for k_t8, tx_8 in enumerate(range(-410, -165, 13)):
        _winter_tree_white_trunk(st, float(tx_8), -433.2, 0.15, p, 6800 + k_t8, scale=1.06, fine=(-370 <= tx_8 <= -190))
    for lx_8 in range(-420, 1620, 38):
        if not (-140 <= lx_8 <= -40) and not (1258 <= lx_8 <= 1306):
            _avenue_curved_lamp(st, float(lx_8), -396.0, math.pi, p, double_arm=True)
            _avenue_curved_lamp(st, float(lx_8), -362.0, 0.0, p, double_arm=True)

    for py_med in (-362.2, -388.8):
        st.box((365.0, py_med, 0.28), (190.0, 2.4, 0.56), p["curb_granite"])
        st.box((365.0, py_med, 0.72), (188.5, 1.85, 0.68), p["hedge_burgundy"])
    _white_lotus_guardrail(st, (275.0, -375.2), (485.0, -375.8), p, z0=0.0)
    for k_t10, tx_10 in enumerate(range(235, 495, 12)):
        _winter_tree_white_trunk(st, float(tx_10), -349.5, 0.15, p, 7000 + k_t10, scale=1.12, fine=(295 <= tx_10 <= 435))
        _winter_tree_white_trunk(st, float(tx_10), -402.5, 0.15, p, 7100 + k_t10, scale=1.08, fine=(295 <= tx_10 <= 435))
        if tx_10 < 340 and k_t10 % 3 == 0:
            evergreen_cypress(st.child((float(tx_10), -348.2, 0.15)), Random(7200 + k_t10), p["bark"], (p["pine0"], p["pine1"]), height=7.2, radius=1.85)

    # SV11 (Wanda Plaza) & SV21 (Beijing SKP / Xidawang Rd) Ornate Bronze-Gold Beijing Median Guardrails, Shrubs & Winter Trees!
    # 1) Xidawang Rd (`X = 1280.6`, `SV21` `eye=[1274.5, -338.0]` -> `6.1m` away, running diagonally across foreground 1:1!)
    _ornate_beijing_gold_guardrail(st, (1280.6, -395.0), (1280.2, -135.0), p, z0=0.0, with_ochre_curb=True, detailed_balusters=True)
    # 2) Jianguo Rd East (`X in [560..1255]` & `[1308..1650]`, `Y = -378.0`)
    _ornate_beijing_gold_guardrail(st, (560.0, -377.5), (1252.0, -379.0), p, z0=0.0, with_ochre_curb=True, detailed_balusters=False)
    _ornate_beijing_gold_guardrail(st, (1308.0, -380.0), (1650.0, -383.0), p, z0=0.0, with_ochre_curb=True, detailed_balusters=True)

    # Manicured green median hedge & spherical shrubs + street trees along Wanda & Gemdale (`X in [590..1120]`)
    st.box((855.0, -354.5, 0.45), (530.0, 2.2, 0.65), p["hedge_dark"])
    for sx_wd in range(600, 1110, 9):
        st.cylinder((float(sx_wd), -354.5, 0.25), (float(sx_wd), -354.5, 1.25), 0.72, p["hedge_sphere"], segments=10, r2=0.42)
    for k_tw, tx_wd in enumerate(range(690, 1120, 13)):
        _winter_tree_white_trunk(st, float(tx_wd), -339.2, 0.15, p, 7300 + k_tw, scale=1.08, fine=(tx_wd <= 860))

    # Winter street trees & streetlights along Beijing SKP West (`X = 1326.8`) & South (`Y = -321.0`) sidewalks (`SV21`!)
    for k_ts, ty_skp in enumerate(range(-306, -125, 14)):
        _winter_tree_white_trunk(st, 1326.8, float(ty_skp), 0.16, p, 7500 + k_ts, scale=1.14, fine=(ty_skp <= -195))
    for ly_skp in range(-355, -135, 34):
        _avenue_curved_lamp(st, 1301.5, float(ly_skp), -math.pi * 0.5, p, double_arm=False)
    for k_ts2, tx_skp in enumerate(range(1345, 1645, 15)):
        _winter_tree_white_trunk(st, float(tx_skp), -324.5, 0.16, p, 7600 + k_ts2, scale=1.06, fine=(tx_skp <= 1490))

    # SV19 Dongdaqiao Rd (`侨福芳草地`, `eye=[-1053.0, 772.0]`, `hdg=350.1°`) White Center Guardrail & Winter Street Trees!
    _white_lotus_guardrail(st, (-1055.2, 745.0), (-1053.5, 920.0), p, z0=0.0)
    for k_t19, ty_19 in enumerate(range(765, 915, 14)):
        _winter_tree_white_trunk(st, -1069.5, float(ty_19), 0.15, p, 7700 + k_t19, scale=1.08, fine=(ty_19 <= 865))
        _winter_tree_white_trunk(st, -1039.5, float(ty_19), 0.15, p, 7750 + k_t19, scale=1.05, fine=(ty_19 <= 855))

    # SV14 WFC (`eye=[-312.0, 704.0]`, `hdg=44.0°`) Sidewalk Trees, Luxury Lightbox Totems & Parked Bikes!
    for k_t14, tx_14 in enumerate(range(-306, -226, 11)):
        _winter_tree_white_trunk(st, float(tx_14), 715.5, 0.15, p, 7800 + k_t14, scale=1.05, fine=True)
    for bi_14, bx_14 in enumerate(np.arange(-306.0, -268.0, 1.35)):
        shared_cycle(st.child((float(bx_14), 714.4, 0.15), 0.45), cyc_pal, bike_colors[bi_14 % len(bike_colors)])

    # ------------------------------------------------------------------
    # E. CORRIDOR GM-09 (`景恒街 x 恒惠路`, Jianwai SOHO Bldg 12):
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
    gm9_cams = ((-655.313, -619.834), (-622.883, -601.775))
    for k_t9, tx_9 in enumerate(range(-685, -425, 10)):
        if not (-604 <= tx_9 <= -574):
            if all(math.hypot(float(tx_9) - cx9, -621.2 - cy9) >= 6.2 for cx9, cy9 in gm9_cams):
                _winter_tree_white_trunk(st, float(tx_9), -621.2, 0.15, p, 6900 + k_t9, scale=0.96, fine=(-665 <= tx_9 <= -575))
            if all(math.hypot(float(tx_9) - cx9, -597.8 - cy9) >= 6.2 for cx9, cy9 in gm9_cams):
                _winter_tree_white_trunk(st, float(tx_9), -597.8, 0.15, p, 6950 + k_t9, scale=0.98, fine=(-665 <= tx_9 <= -575))
    for bi_9, bx_9 in enumerate(np.arange(-648.5, -616.0, 1.65)):
        shared_cycle(st.child((float(bx_9), -620.9, 0.15), 0.35), cyc_pal, cyc_pal["cyan_bike" if bi_9 % 2 == 0 else "blue_bike"])

    # ------------------------------------------------------------------
    # F. KEY THERMOPLASTIC LANE MARKINGS & DIRECTIONAL ARROWS
    # ------------------------------------------------------------------
    mk = ir.batch("guomao_road_markings", category="core")
    dashed_corridors = [
        (-144.0, -340.0, -144.0, -170.0, (-3.2,)),
        (-220.0, -412.2, 40.0, -412.0, (-3.5, 3.5)),
        (-95.8, 200.0, -98.2, 470.0, (-3.4, 3.4)),
        (-40.0, 185.0, 580.0, 193.0, (-6.8, -3.4, 3.4, 6.8)),
        (373.0, 15.0, 372.5, 180.0, (-6.6, -3.3, 3.3, 6.6)),
        (-420.0, -385.0, 1650.0, -378.0, (-10.5, -7.0, -3.5, 3.5, 7.0, 10.5)),
        (1280.6, -420.0, 1280.0, -110.0, (-10.5, -7.0, -3.5, 3.5, 7.0, 10.5)),
        (-1054.5, 730.0, -1053.0, 940.0, (-6.8, -3.4, 3.4, 6.8)),
        (-420.0, -424.0, -160.0, -424.0, (-3.4, 3.4)),
        (-700.0, -610.0, -410.0, -607.0, (-3.4, 3.4)),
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
