"""Layer 2 of Greater Zhongguancun (`BeijingZhongguancun`) 5-Layer Reconstruction:
Bespoke 1:1 Streetview-Calibrated Landmarks, Overpasses & Elevated Metro Stations (`landmarks_zgc.py`).

All geometry is authored directly in global Guomao ENU meters (`origin_wgs84 = [39.9105, 116.4565]`),
using Non-Nanite translucent `curtain_glass` / `clear_glass` / `storefront_glass` backed 0.40-0.55m
behind by multi-tone daytime office blind cores & concrete floor slabs (zero hollow or black cores!).

Covers all 5 Hero Nodes:
  - Node A: Zhongguancun Ave Steel Box-Girder Arched Footbridge (`ZGC_02_axis`, `A01-F/R`, `ZGC_detail_01`),
            Dinghao DH3 Cantilevered Hood & Bowed Charcoal-Louver Facade (`ZGC_02_facade`),
            Hailong Curved Glass Tower, Kemao Digital Plaza, Zhongguancun e-World & Sinosteel Curved Curtain Walls,
            Link Plaza / ECMall (`ZGC_03_facade`, `A01-DL-F/R`), Danleng Skybridge & Xinzhongguan Mall (`ZGC_03_axis`).
  - Node B: North 4th Ring Zhongguancun Bridge No. 1 Overpass + 4-Way Rectangular Covered Footbridge (`A01-K1`, `B01-K1/K2`),
            Ideal International Plaza (`ZGC_01_facade`, `B01-F`), Cylindrical Glass Drum Tower, Huihuang/SPIC & Founder Towers,
            and Zhongcheng Classical Double-Eave Pagoda-Crowned High-Rise (`ZGC_01_axis`).
  - Node C: Zhichun Rd Line 13 Bright Golden-Yellow Steel Box-Girder Viaduct & 7 Scalloped Barrel-Vault Roofs (`ZGC_04_axis`, `A02-F/R`),
            Parallel Sky-Blue East-Fascia Railway Bridge (`A02-F`), South Two-Tier Concrete Retaining Walls,
            and Aging White Peeling-Tile Mixed Building (`中国茶叶`) + 12F AC-Studded Residential Slab (`ZGC_04_facade`, `A02-QZ-F/R`).
  - Node D: Chengfu Rd TusPark Qidi 4 Soaring Glass Skyscrapers (`A/B/C/D`, `WDK_01_facade`, `A04-F/R`),
            Grand Dark-Granite Staircase with Central Water Cascade & White Tree-Branch Folded Glass Canopy (`A04-D`).
  - Node E: Chengfu Rd Wudaokou Line 13 Full-Span 3-Arch Wavy Roof Viaduct Station (`WDK_01_axis`, `A05-F/R/D`, `A05-WD-F`),
            West & East Freestanding Black-Yellow Collision-Limit Portal Gantries, NW 42m Lattice Telecom Mast,
            U-CENTER Open-Crown Complex + SE Police Kiosk, and BHG Wudaokou Shopping Mall + Continuous 3D Dining/Retail Frontages.
"""

from __future__ import annotations

import math
from math import asin, cos, hypot, pi, radians, sin, sqrt, tau
from pathlib import Path
from random import Random
import sqlite3
from types import SimpleNamespace
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.storefront import display as storefront_display
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette, pedestrian as street_pedestrian
from ir_model import triangulate_shapely_polygon

from .bev_plan import OSM_SQLITE


def make_zgc_landmark_palette(ir: Any) -> SimpleNamespace:
    def m(name: str, col: str, kind: str = "plain", rough: float = 0.52, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.4) -> int:
        return ir.mat(name, col, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    return SimpleNamespace(
        # Non-Nanite Translucent Architectural & Storefront Glasses (`mesh_exporter.py` PBR V2 compatible!)
        glass_ice=m("中关村·冰蓝高透幕墙_curtain_glass", "#6e95b0", "curtain_glass", rough=0.06, metal=0.44),
        glass_cyan=m("中关村·青蓝弧面幕墙_curtain_glass", "#5b899e", "curtain_glass", rough=0.06, metal=0.45),
        glass_sapphire=m("中关村·深蓝灰科技幕墙_curtain_glass", "#48647c", "curtain_glass", rough=0.07, metal=0.44),
        glass_slate=m("中关村·炭蓝办公幕墙_curtain_glass", "#3c5163", "curtain_glass", rough=0.08, metal=0.40),
        glass_atrium=m("中关村·鼎好中庭翠青高透_clear_glass", "#7da5a8", "clear_glass", rough=0.04, metal=0.10),
        glass_station=m("中关村·高架站房超白高透_clear_glass", "#8fb0bc", "clear_glass", rough=0.05, metal=0.08),
        glass_shop=m("中关村·首层商业橱窗清玻_storefront_glass", "#96b8c2", "storefront_glass", rough=0.04, metal=0.06),
        # Daytime Multi-Tone Interior Office Blinds & Floor Slabs (0.4-0.55m behind glass — zero black voids!)
        blinds=[
            m("室内·日间办公百叶浅暖白_plaster", "#cfd3d6", "plaster", rough=0.72),
            m("室内·日间办公百叶米灰_plaster", "#d6cfc2", "plaster", rough=0.74),
            m("室内·日间办公中灰蓝_plaster", "#8898a6", "plaster", rough=0.70),
            m("室内·日间办公深影灰_plaster", "#586573", "plaster", rough=0.76),
        ],
        floor_slab=m("室内·混凝土层间楼板带_concrete", "#747c84", "concrete", rough=0.74, tile_m=2.8),
        lobby_warm=m("室内·首层商业暖白发光顶", "#ffefd2", "plain", rough=0.22, emit=3.2),
        lobby_wall=m("室内·商业浅米内衬墙_stone", "#dfd5c3", "stone", rough=0.52, tile_m=2.0),
        wood_counter=m("室内·实木展台_plaster", "#7a5c43", "plaster", rough=0.60),
        # Metals, Steel Box Girders & Mullions (physically balanced diffuse+metallic so shadow sides never turn jet-black!)
        alu_bright=m("金属·阳极氧化亮银铝翼_alu", "#cfd6de", "metal", rough=0.26, metal=0.58),
        alu_silver=m("金属·现代银灰铝板_alu", "#b4bec8", "metal", rough=0.30, metal=0.48),
        alu_mid=m("金属·中灰钢箱梁面板_alu", "#939ea8", "metal", rough=0.36, metal=0.42),
        steel_dark=m("金属·深蓝灰幕墙钢龙骨_alu", "#4e5864", "metal", rough=0.38, metal=0.30),
        charcoal_louver=m("金属·鼎好银灰蓝水平百叶_alu", "#6c7682", "metal", rough=0.36, metal=0.26),
        ideal_ribbon=m("金属·理想国际深蓝灰横条梁_alu", "#566372", "metal", rough=0.32, metal=0.32),
        ideal_mull=m("金属·理想国际极细暗银竖梃_alu", "#6a7785", "metal", rough=0.30, metal=0.36),
        uc_bronze=m("金属·优盛深古铜结构框_alu", "#58524b", "metal", rough=0.38, metal=0.34),
        white_tree_steel=m("金属·清华科技园纯白树状钢构", "#f0f1ed", "paint", rough=0.28, metal=0.18),
        terracotta_mull=m("金属·赤陶棕竖向幕墙肋", "#86523d", "paint", rough=0.44, metal=0.16),
        bark=m("树木·园区深褐树皮_bark", "#594e43", "plain", rough=0.88),
        bark_white=m("树木·园区涂白树干_bark", "#e6e4dc", "paint", rough=0.78),
        pine0=m("树木·常绿松柏深绿_pine0", "#243b25", "leaf", rough=0.78),
        pine1=m("树木·常绿松柏青绿_pine1", "#335232", "leaf", rough=0.75),
        # Line 13 Yellow Girder, Blue Rail Girder & Hazard Stripes
        girder_yellow=m("桥梁·13号线明黄钢箱梁_paint", "#e2a422", "paint", rough=0.31, metal=0.20),
        girder_yellow_hi=m("桥梁·13号线亮黄上翼缘_paint", "#ebb02c", "paint", rough=0.28, metal=0.18),
        girder_yellow_dk=m("桥梁·13号线暗黄桥腹_alu", "#6a4c16", "metal", rough=0.50, metal=0.32),
        rail_blue=m("桥梁·知春路东侧铁路蓝钢梁_paint", "#3f6699", "paint", rough=0.44, metal=0.16),
        rail_conc=m("桥梁·铁路预应力混凝土梁_concrete", "#7e817d", "concrete", rough=0.78, tile_m=3.2),
        pier_conc=m("桥梁·桥墩清水混凝土_concrete", "#969894", "concrete", rough=0.76, tile_m=2.8),
        pier_dark=m("桥梁·桥墩基座深灰混凝土_concrete", "#6e716e", "concrete", rough=0.80, tile_m=2.6),
        retaining_white=m("桥梁·知春路浅白混凝土挡墙_concrete", "#cfd1cc", "concrete", rough=0.70, tile_m=2.8),
        haz_yellow=m("市政·防撞黑黄警示黄_haz", "#eab624", "paint", rough=0.36),
        haz_black=m("市政·防撞黑黄警示黑_haz", "#202328", "paint", rough=0.48),
        guard_yellow=m("市政·北四环双横梁黄护栏_paint", "#e2ad26", "paint", rough=0.34, metal=0.24),
        pvc_white=m("桥梁·贴墩白色PVC落水管", "#dedfd8", "paint", rough=0.36),
        # Stones, Terracotta, Ceramic Tiles & Bricks
        granite_dark=m("石材·芝麻黑基座花岗岩_stone", "#4a4d52", "stone", rough=0.56, tile_m=2.0),
        granite_step=m("石材·清华科技园深灰台阶花岗岩_granite", "#686c70", "granite_02", rough=0.62, tile_m=1.8),
        granite_light=m("石材·浅灰广场花岗岩_granite", "#b6b4ae", "granite_02", rough=0.60, tile_m=2.0),
        stone_warm=m("石材·干挂暖米黄莱姆石_stone", "#d5c7b0", "stone", rough=0.54, tile_m=2.2),
        stone_ecmall=m("石材·领展欧美汇暖米陶板_stone", "#d2be9e", "stone", rough=0.56, tile_m=1.8),
        stone_white=m("石材·现代浅白干挂石材_stone", "#e2e0da", "stone", rough=0.52, tile_m=2.2),
        tile_white_a=m("墙面·老楼白瓷砖A_plaster", "#dad9d3", "plaster", rough=0.44, tile_m=1.2),
        tile_white_b=m("墙面·老楼白瓷砖B_plaster", "#cecdc6", "plaster", rough=0.48, tile_m=1.2),
        mortar_dark=m("墙面·剥落裸露深灰水泥砂浆_concrete", "#54524c", "concrete", rough=0.88, tile_m=1.6),
        res_cream=m("墙面·住宅米黄涂料_plaster", "#d6c8a6", "plaster", rough=0.72, tile_m=2.4),
        res_brick_red=m("墙面·住宅红褐砖墙_brick", "#9e4b3c", "brick", rough=0.74, tile_m=1.5),
        res_pink=m("墙面·华清嘉园粉红砖墙_brick", "#b66862", "brick", rough=0.72, tile_m=1.6),
        pagoda_tile=m("屋面·中成大厦深灰筒瓦_roof", "#484e54", "roof", rough=0.58, tile_m=1.6),
        roof_dark=m("屋面·防水卷材平屋顶_roof", "#4a4e54", "roof", rough=0.84, tile_m=3.6),
        water_cascade=m("景观·叠水深蓝镜面水", "#294c58", "curtain_glass", rough=0.05, metal=0.35),
        hedge_green=m("景观·修剪冬青绿篱_hedge0", "#2f4a26", "leaf", rough=0.78),
        hedge_mid=m("景观·冬青嫩绿叶_hedge1", "#416133", "leaf", rough=0.74),
        twig=m("景观·灌木细枝_twig", "#584e3f", "plain", rough=0.86),
        # Commercial Signage, Lightboxes & LED Displays
        ec_orange=m("商业·欧美汇橙红折板_paint", "#cf4a2b", "paint", rough=0.34, metal=0.12),
        kemao_green=m("商业·科贸翠绿门头_paint", "#188252", "paint", rough=0.34, metal=0.08),
        pink_awning=m("商业·粉红品牌门头_paint", "#cc788c", "paint", rough=0.40),
        hoard_green=m("市政·深绿施工围挡_hoard", "#1f5638", "plain", rough=0.58, tile_m=1.3),
        sign_navy=m("标识·北京地铁标准深蓝_sign", "#153b70", "paint", rough=0.30, metal=0.10),
        traffic_blue=m("标识·市政交通指路蓝_sign", "#174d94", "paint", rough=0.32),
        cmcc_blue=m("商业·中国移动亮蓝门头_sign", "#0f68c6", "paint", rough=0.30, emit=0.25),
        bhg_orange=m("商业·华联BHG活力橙_sign", "#e46822", "paint", rough=0.30, emit=0.28),
        sign_red=m("商业·高亮中国红招牌_sign", "#c92226", "paint", rough=0.28, emit=0.42),
        sign_gold=m("商业·暖金立体发光字_sign", "#f0c45c", "metal", rough=0.26, metal=0.45, emit=0.85),
        sign_white=m("标识·高亮立体白字_sign", "#f8f7f2", "plain", rough=0.24, emit=0.75),
        led_cyan=m("商业·海龙弧角青蓝LED巨幕", "#2678a8", "plain", rough=0.22, emit=1.15),
        poster_warm=m("商业·暖色时尚灯箱海报", "#d8b49c", "plain", rough=0.32, emit=0.55),
        poster_cool=m("商业·冷色数码灯箱海报", "#84a4be", "plain", rough=0.32, emit=0.55),
        poster_rose=m("商业·玫粉美妆灯箱海报", "#dca0b0", "plain", rough=0.32, emit=0.55),
        ac_white=m("构件·白色空调外机盒", "#dad8d0", "paint", rough=0.44, metal=0.16),
        sig_red=m("信号·交通红灯", "#f2261e", "plain", rough=0.20, emit=3.2),
        sig_green=m("信号·交通绿灯", "#1ad892", "plain", rough=0.20, emit=2.8),
    )


def _load_osm_polygons(osm_ids: Sequence[str]) -> Dict[str, Polygon]:
    out: Dict[str, Polygon] = {}
    if not osm_ids:
        return out
    placeholders = ",".join("?" for _ in osm_ids)
    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(f"SELECT osm, geom FROM features WHERE osm IN ({placeholders})", tuple(osm_ids)).fetchall()
    for oid, blob in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        parts = [orient(pt, sign=1.0) for pt in s.get_parts(g) if isinstance(pt, Polygon) and pt.area >= 12.0]
        if parts:
            out[oid] = max(parts, key=lambda p: p.area)
    return out


def _pane(scope: Any, x: float, y: float, z: float, w: float, h: float, mat: int) -> None:
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _extrude_curtain_polygon_tower(
    scope: Any,
    poly: Polygon,
    z0: float,
    z1: float,
    glass_mat: int,
    mull_mat: int,
    spandrel_mat: int,
    m: SimpleNamespace,
    *,
    floor_h: float = 3.95,
    mull_pitch: float = 2.4,
    fin_depth: float = 0.24,
    horizontal_brows: bool = False,
    seed: int = 101,
) -> None:
    """Extrudes an arbitrary OSM polygon as a translucent glass curtain-wall tower with daytime blind core & floor slabs."""
    rng = Random(seed)
    poly = orient(poly.simplify(0.20, preserve_topology=True), sign=1.0)
    h = z1 - z0
    if h <= 1.0 or poly.is_empty:
        return

    # 1. Daytime multi-tone interior office blind backing core (inset 0.46 m — zero hollow or dead-black interior!)
    core_p = poly.buffer(-0.46, join_style=2)
    if core_p.is_empty or not isinstance(core_p, Polygon):
        core_p = poly.buffer(-0.22, join_style=2)
    if not core_p.is_empty:
        n_bands = max(2, int(round(h / floor_h)))
        dz = (h - 0.25) / n_bands
        for bi in range(n_bands):
            zb0 = z0 + 0.10 + bi * dz
            zb1 = zb0 + dz
            b_mat = m.blinds[(bi + rng.randrange(2)) % len(m.blinds)]
            scope.extrude_shapely(core_p, zb0, zb1 - 0.18, wall_mat=b_mat, top_mat=m.roof_dark if bi == n_bands - 1 else None)
            # Crisp concrete floor-slab edge visible through translucent curtain glass
            slab_p = poly.buffer(-0.14, join_style=2)
            if not slab_p.is_empty:
                scope.extrude_shapely(slab_p, zb1 - 0.18, zb1, wall_mat=m.floor_slab, top_mat=None)

    # 2. Outer Non-Nanite translucent curtain-wall glazing skin
    scope.extrude_shapely(poly, z0, z1 - 0.30, wall_mat=glass_mat, top_mat=m.roof_dark)

    # 3. Horizontal spandrel bands / sunshade brows & top cornice parapet
    sp_ring = poly.buffer(0.06, join_style=2)
    brow_ring = poly.buffer(0.32 if horizontal_brows else 0.09, join_style=2)
    zf = z0 + floor_h
    fl_i = 1
    while zf < z1 - 0.8:
        use_brow = horizontal_brows and (fl_i % 2 == 0)
        scope.extrude_shapely(brow_ring if use_brow else sp_ring, zf - 0.16, zf + 0.14, wall_mat=spandrel_mat, top_mat=mull_mat if use_brow else None)
        zf += floor_h
        fl_i += 1
    scope.extrude_shapely(poly.buffer(0.24, join_style=2), z1 - 0.55, z1 + 0.25, wall_mat=mull_mat, top_mat=mull_mat)

    # 4. Vertical structural aluminum fins / mullions along every polygon edge
    coords = list(poly.exterior.coords)
    for i in range(len(coords) - 1):
        x0, y0 = coords[i]
        x1, y1 = coords[i + 1]
        el = hypot(x1 - x0, y1 - y0)
        if el < 1.8:
            continue
        nx, ny = (y1 - y0) / el, -(x1 - x0) / el
        eyaw = math.atan2(y1 - y0, x1 - x0)
        nm_cnt = max(2, int(round(el / mull_pitch)))
        for km in range(nm_cnt + 1):
            t = km / nm_cnt
            is_major = (km in (0, nm_cnt)) or (km % 3 == 0)
            fw = 0.22 if is_major else 0.09
            fd = fin_depth if is_major else fin_depth * 0.55
            px = x0 + (x1 - x0) * t + nx * (fd * 0.42)
            py = y0 + (y1 - y0) * t + ny * (fd * 0.42)
            scope.box((px, py, z0 + 0.5 * h), (fw, fd, h), mull_mat if is_major else spandrel_mat, local_yaw=eyaw)


def _storefront_strip(
    scope: Any,
    span: float,
    z_base: float,
    room_h: float,
    shops: Sequence[Tuple[str, int, int]],
    m: SimpleNamespace,
) -> None:
    """Builds a row of 3D clear-glass storefronts with lit interiors, counters & 3D Chinese signage along local X (facing -Y)."""
    n_s = len(shops)
    if n_s == 0 or span < 3.0:
        return
    pitch = span / n_s
    # Recessed lit retail interior cavity (+0.45m .. +3.2m behind glass plane y=0.08)
    scope.box((0.0, 3.10, z_base + 0.5 * room_h), (span - 0.2, 0.24, room_h), m.lobby_wall)
    scope.box((0.0, 1.65, z_base + 0.04), (span - 0.2, 2.95, 0.08), m.granite_light)
    scope.box((0.0, 1.35, z_base + room_h - 0.14), (span - 0.6, 0.45, 0.08), m.lobby_warm)

    for idx, (label, fascia_mat, txt_mat) in enumerate(shops):
        uc = -0.5 * span + (idx + 0.5) * pitch
        scope.box((uc - 0.5 * pitch + 0.15, 0.85, z_base + 0.5 * room_h), (0.30, 1.85, room_h), m.granite_dark)
        _pane(scope, uc, 0.08, z_base + 0.18, pitch - 0.36, room_h - 0.95, m.glass_shop)
        scope.box((uc, 0.04, z_base + 0.10), (pitch - 0.34, 0.16, 0.20), m.granite_dark)
        for dm in (-0.22, 0.22):
            scope.box((uc + dm * pitch, 0.05, z_base + 0.5 * (room_h - 0.8)), (0.06, 0.10, room_h - 0.95), m.steel_dark)
        storefront_display(
            scope.child((uc, 0.42, z_base + 0.08), 0.0),
            min(5.2, pitch - 0.9),
            idx + 1,
            m.steel_dark,
            m.lobby_warm,
            m.wood_counter,
            (m.ec_orange, m.traffic_blue, m.kemao_green, m.stone_white),
        )
        # Projecting 3D illuminated signboard fascia
        fz = z_base + room_h - 0.32
        scope.box((uc, -0.14, fz), (pitch - 0.10, 0.38, 0.96), fascia_mat)
        scope.box((uc, -0.34, fz + 0.49), (pitch - 0.06, 0.08, 0.06), m.alu_bright)
        if label:
            scope.text_3d(label, (uc, -0.36, fz), 0.46, txt_mat, max_width=pitch * 0.82, depth=0.04)


# ============================================================================
# NODE A: ZHONGGUANCUN AVE FOOTBRIDGE, DINGHAO DH3, HAILONG/KEMAO, E-WORLD & DANLENG LINK PLAZA
# ============================================================================

def build_node_a_zhongguancun_and_danleng(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    na = ir.batch("node_a_zgc_overpass_dh3_danleng", category="core")

    # ------------------------------------------------------------------
    # A1. ZHONGGUANCUN AVE — HAILONG/KEMAO ARCHED STEEL BOX-GIRDER PEDESTRIAN OVERPASS
    #     Triangulated across `ZGC_02_axis` (N=7944.6), `ZGC_detail_01`, `A01-F` (N=7870.0) & `A01-R` (N=7974.7):
    #     Center at `(-12473.0, 7927.8)`, spanning `64.0m` East-West (`[-12505..-12441]`), `Z_soffit = 5.18m`, `Z_deck = 6.36m`!
    # ------------------------------------------------------------------
    fb = na.child((-12473.0, 7927.8, 0.0), radians(2.2))
    span_w = 64.0
    deck_d = 4.30
    # Plated silver-grey steel box girder (`Z = 5.18..6.36 m`) with dark soffit reveal seams & web stiffeners
    fb.box((0.0, 0.0, 5.77), (span_w, deck_d, 1.18), m.steel_dark)
    fb.box((0.0, 0.0, 6.40), (span_w + 0.3, deck_d + 0.24, 0.09), m.granite_step)
    for row in range(5):
        for col in range(20):
            fb.box(((col - 9.5) * 3.18, (row - 2.0) * 0.82, 5.175), (3.12, 0.78, 0.03), m.alu_silver if (col + row) % 4 else m.alu_mid)
    for sgn_y in (-1.0, 1.0):
        yv = sgn_y * (0.5 * deck_d + 0.03)
        fb.box((0.0, yv, 5.22), (span_w, 0.14, 0.10), m.alu_bright)
        fb.box((0.0, yv, 6.32), (span_w, 0.14, 0.10), m.alu_bright)
        for i in range(40):
            xm = (i - 19.5) * (span_w / 40.0)
            fb.box((xm, sgn_y * (0.5 * deck_d + 0.01), 5.77), (span_w / 40.0 - 0.03, 0.06, 1.04), m.alu_silver)
            fb.box((xm + span_w / 80.0, sgn_y * (0.5 * deck_d + 0.05), 5.77), (0.04, 0.06, 1.06), m.steel_dark)

    # Smooth cylindrical piers (`圆柱桥墩`) on West (`-16.2, -12.6`) & East (`+12.6, +16.2`) divider islands (100% clear of lanes!)
    for xp in (-28.5, -15.8, -12.4, 12.4, 15.8, 28.5):
        fb.cylinder((xp, 0.0, 0.0), (xp, 0.0, 0.34), 0.54, m.granite_dark, segments=20)
        fb.cylinder((xp, 0.0, 0.34), (xp, 0.0, 4.82), 0.45, m.alu_silver, segments=20)
        fb.cylinder((xp, 0.0, 4.82), (xp, 0.0, 5.04), 0.53, m.steel_dark, segments=20)
        fb.box((xp, 0.0, 5.11), (1.22, 2.05, 0.14), m.steel_dark)

    # Sculptural Arched Silver-White V-Truss Louver & Glass Canopy (`A01-F` & `A01-R` + `ZGC_02_axis` skylight bays!)
    n_arch_bays = 14
    bay_l = (span_w - 2.0) / n_arch_bays
    for bi in range(n_arch_bays + 1):
        xa = -0.5 * (span_w - 2.0) + bi * bay_l
        u_norm = xa / (0.5 * span_w)
        z_arch = 9.18 - 0.38 * (u_norm * u_norm)  # subtle graceful central arch crown (`A01-F` & `A01-R`!)
        for sgn_y in (-1.0, 1.0):
            yv = sgn_y * 2.04
            fb.beam((xa, yv, 6.40), (xa, sgn_y * 1.82, z_arch), 0.22, 0.24, m.white_tree_steel)
        fb.beam((xa, -1.86, z_arch), (xa, 1.86, z_arch), 0.20, 0.20, m.white_tree_steel)
        if bi < n_arch_bays:
            xb = xa + bay_l
            xm = 0.5 * (xa + xb)
            zm = 9.18 - 0.38 * ((xm / (0.5 * span_w)) ** 2)
            # Skylight clear glass + silver louver ribs along roof
            fb.box((xm, 0.0, zm + 0.03), (bay_l - 0.12, 3.30, 0.04), m.glass_station)
            for lr in (-1.45, 0.0, 1.45):
                fb.box((xm, lr, zm + 0.06), (bay_l - 0.06, 0.22, 0.08), m.alu_bright)
            for sgn_y in (-1.0, 1.0):
                yv = sgn_y * 2.02
                # Diagonal V-truss silver struts + vertical sun-louver fins + glass windscreen balustrade (`A01-F/R`!)
                fb.beam((xa, yv, 6.44), (xm, sgn_y * 1.86, zm), 0.15, 0.16, m.white_tree_steel)
                fb.beam((xb, yv, 6.44), (xm, sgn_y * 1.86, zm), 0.15, 0.16, m.white_tree_steel)
                for sl_k in (-0.30, 0.0, 0.30):
                    fb.beam((xm + sl_k * bay_l, yv, 6.44), (xm + sl_k * bay_l, sgn_y * 1.90, zm - 0.06), 0.06, 0.08, m.alu_silver)
                # Leave stair portals open at outer West (`bi in (1, 12)`) & East bays
                if bi not in (1, 12):
                    _pane(fb.child((xm, yv, 0.0), 0.0 if sgn_y < 0 else pi), 0.0, 0.0, 6.46, bay_l - 0.22, 1.08, m.glass_station)
                    fb.cylinder((xa + 0.08, yv, 7.56), (xb - 0.08, yv, 7.56), 0.042, m.alu_bright, segments=8)

    # 4 Sloped North & South Sidewalk Stair Flights on West (`x = -24.8`) and East (`x = +24.8`) sidewalks (`A01-F` & `A01-R`!)
    for sx_st in (-24.8, 24.8):
        for sgn_dir in (-1.0, 1.0):
            y_top = sgn_dir * 2.15
            y_mid = sgn_dir * 9.8
            y_bot = sgn_dir * 17.6
            fb.beam((sx_st, y_top, 6.15), (sx_st, y_mid, 3.25), 3.10, 0.42, m.alu_silver)
            fb.box((sx_st, y_mid + sgn_dir * 0.9, 3.22), (3.15, 1.85, 0.38), m.alu_silver)
            fb.cylinder((sx_st, y_mid + sgn_dir * 0.9, 0.15), (sx_st, y_mid + sgn_dir * 0.9, 3.05), 0.28, m.alu_mid, segments=12)
            fb.beam((sx_st, y_mid + sgn_dir * 1.7, 3.15), (sx_st, y_bot, 0.22), 3.10, 0.40, m.alu_silver)
            for s_rl in (-1.46, 1.46):
                fb.beam((sx_st + s_rl, y_top, 7.35), (sx_st + s_rl, y_bot, 1.22), 0.07, 0.08, m.white_tree_steel)

    # ------------------------------------------------------------------
    # A2. HAILONG PLAZA (`海龙大厦` w121778760) & KEMAO DIGITAL PLAZA (`科贸电子城` w121778761)
    # ------------------------------------------------------------------
    if "w121778760" in osm_polys:
        hl_poly = osm_polys["w121778760"]
        # Extend commercial podium eastward to `E = -12510` along Zhongguancun Ave West frontage (`A01-F` left!)
        hl_podium = hl_poly.union(sbox(-12552.0, 7908.0, -12509.5, 7996.0)).simplify(0.25)
        _extrude_curtain_polygon_tower(na, hl_podium, 0.15, 19.5, m.glass_sapphire, m.alu_silver, m.steel_dark, m, floor_h=4.6, mull_pitch=3.0, seed=110)
        _extrude_curtain_polygon_tower(na, hl_poly, 19.5, 73.5, m.glass_sapphire, m.alu_bright, m.steel_dark, m, floor_h=3.85, mull_pitch=2.5, seed=111)
        # Curved SE corner blue/cyan LED advertising screen + vertical gold `海 龙 大 厦` signage (`A01-F` left!)
        hl_se = na.child((-12509.2, 7922.0, 0.0), pi * 0.5)
        hl_se.box((0.0, -0.22, 13.5), (22.0, 0.28, 7.6), m.led_cyan)
        hl_se.text_3d("公司注册 · 海龙科创大厦", (0.0, -0.40, 13.6), 1.05, m.sign_white, max_width=19.5, depth=0.06)
        for ki, ch in enumerate("海龙大厦"):
            na.text_3d(ch, (-12508.9, 7912.0, 26.5 - ki * 2.6), 1.85, m.sign_gold, local_yaw=pi * 0.35, depth=0.14)
        _storefront_strip(
            na.child((-12509.4, 7954.0, 0.0), pi * 0.5),
            62.0, 0.15, 4.6,
            [("海龙数码港", m.sign_navy, m.sign_white), ("联想旗舰店", m.steel_dark, m.sign_gold), ("智能办公汇", m.kemao_green, m.sign_white),
             ("芯片电子城", m.sign_navy, m.sign_white), ("华为授权体验", m.steel_dark, m.sign_white), ("瑞幸咖啡", m.sign_navy, m.sign_white)],
            m,
        )

    if "w121778761" in osm_polys:
        km_poly = osm_polys["w121778761"]
        # 5F glazed & warm-stone commercial podium (`Z = 0.15..22.5 m`) + 22F (`86.5 m`) recessed-grid tower (`A01-F` right!)
        _extrude_curtain_polygon_tower(na, km_poly, 0.15, 22.5, m.glass_cyan, m.stone_warm, m.steel_dark, m, floor_h=4.4, mull_pitch=3.4, seed=114)
        km_tower = km_poly.intersection(sbox(-12435.0, 7912.0, -12382.0, 8012.0))
        if km_tower.is_empty:
            km_tower = km_poly.buffer(-4.0)
        _extrude_curtain_polygon_tower(na, km_tower, 22.5, 86.5, m.glass_ice, m.stone_warm, m.alu_silver, m, floor_h=3.75, mull_pitch=2.4, fin_depth=0.34, horizontal_brows=True, seed=115)
        # Kemao West Frontage facing Zhongguancun Ave (`E ≈ -12433`, facing `-X` West -> `yaw = -pi/2`)
        km_w = na.child((-12433.2, 7958.0, 0.0), -pi * 0.5)
        # Large dark-framed rectangular LED commercial screen on Kemao lower-mid west facade (`A01-F` & `A01-R`!)
        km_w.box((-18.0, -0.38, 19.5), (16.5, 0.34, 10.2), m.steel_dark)
        km_w.box((-18.0, -0.58, 19.5), (15.4, 0.08, 9.2), m.poster_cool)
        km_w.text_3d("科贸电子城 KEMAO", (-18.0, -0.66, 20.8), 1.05, m.sign_white, max_width=14.0, depth=0.06)
        km_w.box((0.0, -0.35, 8.6), (68.0, 0.55, 1.55), m.kemao_green)
        km_w.text_3d("中关村广场 · 科贸电子城 KEMAO", (0.0, -0.66, 8.6), 0.92, m.sign_gold, max_width=52.0, depth=0.06)
        _storefront_strip(
            km_w, 68.0, 0.15, 4.6,
            [("科贸电子城", m.kemao_green, m.sign_gold), ("ROG玩家国度", m.steel_dark, m.sign_red), ("大疆创新 DJI", m.steel_dark, m.sign_white),
             ("武商超级生活馆", m.traffic_blue, m.sign_white), ("佳能影像馆", m.sign_red, m.sign_white), ("科贸美食城", m.kemao_green, m.sign_white)],
            m,
        )

    # ------------------------------------------------------------------
    # A3. DINGHAO ELECTRONICS PLAZA (`鼎好电子大厦 DH3 + 20F 银蓝幕墙主塔` w160352114, `ZGC_02_facade` & `A01_*` 1:1!)
    #     Sweeping curved 6-story silver-aluminum & blue-grey glass commercial podium (vertical LED/banner bays,
    #     1F glazed entrances, curved wave canopy, `鼎好` signage) topped by the tall 20F (~88.5m) silver-blue
    #     glass & vertical-mullion Dinghao Office Tower!
    # ------------------------------------------------------------------
    dh_podium_poly = Polygon([
        (-12686.5, 7882.0), (-12642.0, 7881.8), (-12628.0, 7884.5), (-12621.2, 7889.8),
        (-12619.2, 7898.5), (-12618.5, 7964.0), (-12686.5, 7964.0),
    ])
    # 1) Sweeping 6-Story (`Z = 0.15..25.6m`) Translucent Silver-Blue Glass & Brushed Silver-Aluminum Commercial Podium
    _extrude_curtain_polygon_tower(
        na, dh_podium_poly, 0.15, 25.6,
        m.glass_sapphire, m.alu_silver, m.charcoal_louver, m,
        floor_h=4.20, mull_pitch=2.8, fin_depth=0.22, horizontal_brows=True, seed=116,
    )
    # Left 24.8m Emerald-Tinted Clear-Glass Atrium (`E in [-12685..-12648], N in [7882.2..7904]`) with bright interior slabs & round columns
    for fl in range(1, 6):
        na.box((-12666.5, 7893.0, 0.15 + fl * 4.10), (34.0, 18.0, 0.30), m.stone_white)
    for cx_a in (-12653.0, -12661.0, -12669.0, -12677.0):
        na.cylinder((cx_a, 7886.5, 0.15), (cx_a, 7886.5, 24.6), 0.38, m.alu_bright, segments=14)
    at_s = na.child((-12666.5, 7881.6, 0.0), 0.0)
    for c in range(12):
        uc = -16.5 + c * 3.0
        _pane(at_s, uc, 0.0, 0.25, 2.86, 24.2, m.glass_atrium)
        at_s.box((uc - 1.48, -0.06, 12.3), (0.10, 0.22, 24.4), m.alu_silver)
    for rz in range(1, 6):
        at_s.box((0.0, -0.05, 0.20 + rz * 4.08), (36.0, 0.18, 0.14), m.alu_silver)

    # Cantilevered SW Silver-Aluminum Triangular Roof Canopy Hood (`(-12693.5, 7875.2, 25.4)` — bright silver soffit, never jet-black!)
    hood_pts = [(-12647.5, 7881.5), (-12693.5, 7875.2), (-12688.5, 7905.5), (-12647.5, 7902.5)]
    na.prism(hood_pts, 24.85, 25.55, m.alu_silver, cap_bottom=True, cap_top=True)
    na.prism(hood_pts, 24.72, 24.86, m.alu_bright, cap_bottom=True, cap_top=False)
    for (xa, ya), (xb, yb) in zip(hood_pts[:3], hood_pts[1:3]):
        na.beam((xa, ya, 25.18), (xb, yb, 25.18), 0.36, 0.72, m.alu_bright)

    # Sweeping Curved SE & East Silver-Aluminum Louvered Ribbon & Wave Entrance Canopy (`(-12647.5, 7881.6)` -> `(-12618.8, 7956.0)`)
    dh_curve = [(-12647.5, 7881.6), (-12636.0, 7882.2), (-12626.5, 7885.0), (-12621.0, 7890.2), (-12619.2, 7898.0)]
    for k in range(10):
        dh_curve.append((-12619.2 - 0.2 * (k / 9.0), 7898.0 + (k + 1) * 5.8))
    tot_dh = sum(hypot(dh_curve[i + 1][0] - dh_curve[i][0], dh_curve[i + 1][1] - dh_curve[i][1]) for i in range(len(dh_curve) - 1))
    acc_dh = 0.0
    for i in range(len(dh_curve) - 1):
        (x0, y0), (x1, y1) = dh_curve[i], dh_curve[i + 1]
        seg = hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / seg, -(x1 - x0) / seg
        sa, sb = acc_dh / tot_dh, (acc_dh + seg) / tot_dh
        acc_dh += seg
        za = 6.2 + 2.10 * sin(max(0.0, sa - 0.20) * 2.2 * pi)
        zb = 6.2 + 2.10 * sin(max(0.0, sb - 0.20) * 2.2 * pi)
        ca = 27.6 - 2.6 * max(0.0, (sa - 0.16) / 0.84)
        cb = 27.6 - 2.6 * max(0.0, (sb - 0.16) / 0.84)
        # Sweeping silver-aluminum wave entrance canopy & glazed 1F commercial lobby below
        na.beam((x0 + nx * 0.45, y0 + ny * 0.45, za + 0.18), (x1 + nx * 0.45, y1 + ny * 0.45, zb + 0.18), 1.15, 0.36, m.alu_bright)
        na.quad((x0 - nx * 0.8, y0 - ny * 0.8, 0.15), (x1 - nx * 0.8, y1 - ny * 0.8, 0.15),
                (x1 - nx * 0.8, y1 - ny * 0.8, min(za, zb) - 0.2), (x0 - nx * 0.8, y0 - ny * 0.8, min(za, zb) - 0.2), m.glass_shop)
        zc = max(za, zb) + 0.72
        row_l = 0
        while zc < min(ca, cb) - 0.25:
            l_mat = m.alu_silver if (row_l % 3 == 0) else m.charcoal_louver
            na.beam((x0 + nx * 0.10, y0 + ny * 0.10, zc), (x1 + nx * 0.10, y1 + ny * 0.10, zc), 0.18, 0.11, l_mat)
            zc += 0.56
            row_l += 1

    # 1F High-Transmittance Glazed Entrances & Commercial Flagships along DH3 South & East Podium
    _storefront_strip(
        na.child((-12636.0, 7882.4, 0.0), radians(8.0)),
        22.0, 0.15, 5.2,
        [("鼎好 DH3 · 科创中心", m.sign_navy, m.sign_white), ("联想旗舰体验中心", m.steel_dark, m.sign_gold), ("华为智能生活馆", m.sign_red, m.sign_white)],
        m,
    )
    _storefront_strip(
        na.child((-12618.8, 7924.0, 0.0), pi * 0.5),
        44.0, 0.15, 5.2,
        [("鼎好大厦南大堂", m.alu_silver, m.steel_dark), ("星巴克臻选咖啡", m.uc_bronze, m.sign_gold),
         ("智能硬件创新港", m.traffic_blue, m.sign_white), ("瑞幸咖啡 luckin", m.sign_navy, m.sign_white)],
        m,
    )

    # Beveled Brushed-Silver Feature Frame, Translucent Blue-Grey Mullioned Bay & Vertical Commercial LED/Banner Bays (`ZGC_02_facade`!)
    dh_fw = na.child((-12618.8, 7920.0, 0.0), pi * 0.5)
    for zb_f in (10.2, 23.2):
        dh_fw.box((0.0, -0.34, zb_f), (40.0, 0.56, 0.72), m.alu_silver)
    for sg_f in (-19.7, -1.2, 10.5, 19.7):
        dh_fw.box((sg_f, -0.34, 16.7), (0.62, 0.56, 13.6), m.alu_silver)
    for c in range(6):
        uc = -17.6 + c * 2.85
        _pane(dh_fw, uc, -0.14, 10.7, 2.62, 12.0, m.glass_cyan)
        dh_fw.box((uc, -0.22, 16.7), (0.10, 0.22, 12.0), m.alu_bright)
    dh_fw.box((4.6, -0.14, 16.7), (10.8, 0.20, 12.0), m.stone_white)
    dh_fw.text_3d("鼎好 DH3", (4.6, -0.30, 18.8), 1.85, m.sign_red, max_width=9.6, depth=0.10)
    dh_fw.text_3d("DINGHAO PLAZA", (4.6, -0.30, 16.2), 0.85, m.sign_navy, max_width=9.4, depth=0.06)
    dh_fw.text_3d("中关村科创中心", (4.6, -0.30, 14.0), 0.96, m.steel_dark, max_width=9.4, depth=0.06)
    # Vertical commercial LED / poster bay on north-east podium panel
    dh_fw.box((15.1, -0.16, 16.7), (8.2, 0.20, 11.8), m.poster_cool)
    dh_fw.box((15.1, -0.28, 20.4), (7.4, 0.06, 3.6), m.poster_rose)
    dh_fw.text_3d("鼎好电子大厦", (15.1, -0.32, 14.2), 1.05, m.sign_white, max_width=7.2, depth=0.06)
    # Iconic Red `鼎好` Crown Emblem on DH3 Podium SE Brow
    na.child((-12633.5, 7882.2, 26.2), radians(12.0)).text_3d("鼎好 DINGHAO", (0.0, -0.35, 0.0), 1.75, m.sign_red, max_width=15.0, depth=0.14)

    # 2) Tall 20F (`88.5m`) Modern Silver-Blue Glass & Vertical-Mullion Dinghao Office Skyscraper (`鼎好大厦主塔`)
    #    Set back cleanly to `N = 7926..8118` so `ZGC_02_facade` shows BOTH the 6F curved DH3 roof brow AND the full 20F tower crown!
    dh_main_tower = sbox(-12676.0, 7926.0, -12622.5, 7998.0)
    if "w160352114" in osm_polys:
        dh_north_part = osm_polys["w160352114"].intersection(sbox(-12690.0, 7964.0, -12610.0, 8122.0))
        if not dh_north_part.is_empty:
            _extrude_curtain_polygon_tower(na, dh_north_part, 0.15, 25.6, m.glass_sapphire, m.alu_silver, m.charcoal_louver, m, floor_h=4.2, mull_pitch=2.8, seed=117)
            dh_main_tower = dh_main_tower.union(dh_north_part.buffer(-2.0, join_style=2)).simplify(0.25)
    _extrude_curtain_polygon_tower(
        na, dh_main_tower, 25.6, 88.5,
        m.glass_ice, m.alu_bright, m.alu_silver, m,
        floor_h=3.95, mull_pitch=2.15, fin_depth=0.34, horizontal_brows=False, seed=118,
    )
    # Recessed mechanical floor louver band at Z = 57.2..60.4m + silver architectural crown frame at Z = 88.5..91.4m
    na.extrude_shapely(dh_main_tower.buffer(-0.25, join_style=2), 57.2, 60.4, wall_mat=m.charcoal_louver, top_mat=None)
    na.extrude_shapely(dh_main_tower.buffer(0.32, join_style=2), 88.5, 91.4, wall_mat=m.alu_bright, top_mat=m.alu_silver)
    na.child((-12649.0, 7925.6, 86.2), 0.0).text_3d("鼎好大厦 DINGHAO", (0.0, -0.35, 0.0), 2.35, m.sign_red, max_width=26.0, depth=0.18)
    na.child((-12622.2, 7948.0, 86.2), pi * 0.5).text_3d("鼎好电子大厦", (0.0, -0.35, 0.0), 2.35, m.sign_red, max_width=24.0, depth=0.18)
    na.child((-12650.0, 8119.5, 86.2), pi).text_3d("鼎好电子大厦", (0.0, -0.35, 0.0), 2.45, m.sign_red, max_width=25.0, depth=0.18)

    # Green Sidewalk Hoarding, Granite Bollards & Corner Traffic Signal Pole (`ZGC_02_facade` foreground 1:1!)
    for hx0, hy0, hx1, hy1 in ((-12688.0, 7876.5, -12652.0, 7877.2),):
        na.beam((hx0, hy0, 1.25), (hx1, hy1, 1.25), 0.16, 2.20, m.hoard_green)
        na.beam((hx0, hy0, 2.38), (hx1, hy1, 2.38), 0.20, 0.08, m.alu_bright)
    for bi_g in range(9):
        bx_g = -12648.0 + bi_g * 3.1
        na.cylinder((bx_g, 7877.5 + bi_g * 0.35, 0.15), (bx_g, 7877.5 + bi_g * 0.35, 0.62), 0.24, m.granite_light, segments=12)
    # Right-foreground traffic light pole + grey distribution cabinet in front of `w270313336` (`ZGC_02_facade.png` right!)
    tl_dh = na.child((-12595.6, 7869.8, 0.15), radians(-38.0))
    tl_dh.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.6), 0.11, m.alu_silver, segments=10)
    tl_dh.box((0.0, -0.16, 3.55), (0.42, 0.24, 1.22), m.haz_black)
    tl_dh.cylinder((0.0, -0.27, 3.92), (0.0, -0.31, 3.92), 0.13, m.sig_red, segments=10)
    tl_dh.cylinder((0.0, -0.27, 3.55), (0.0, -0.31, 3.55), 0.12, m.sig_red, segments=10)
    na.box((-12606.8, 7871.6, 0.95), (0.95, 0.65, 1.65), m.stone_white)

    # West Haidian Ave 5F Silver-Framed Commercial Podium (`5°LAB东翼`) + Blue LED Traffic Board (`ZGC_02_facade.png` left!)
    w5_poly = sbox(-12736.0, 7879.0, -12698.0, 7932.0)
    _extrude_curtain_polygon_tower(na, w5_poly, 0.15, 21.5, m.glass_slate, m.alu_bright, m.alu_silver, m, floor_h=4.2, mull_pitch=3.2, horizontal_brows=True, seed=120)
    vms = na.child((-12695.0, 7873.0, 0.15), radians(-15.0))
    vms.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.2), 0.16, m.alu_silver, segments=10)
    vms.beam((0.0, 0.0, 5.8), (8.5, 0.0, 5.8), 0.16, 0.20, m.alu_silver)
    vms.box((-3.2, -0.15, 4.4), (5.2, 0.22, 3.1), m.traffic_blue)
    vms.text_3d("海淀大街 · 中关村大街", (-3.2, -0.30, 5.1), 0.36, m.sign_white, max_width=4.6, depth=0.03)
    vms.text_3d("北四环畅通  丹棱街畅通", (-3.2, -0.30, 4.1), 0.32, m.sig_green, max_width=4.6, depth=0.03)
    vms.cylinder((4.5, -0.18, 5.8), (4.5, -0.24, 5.8), 0.14, m.sig_green, segments=10)
    vms.cylinder((7.2, -0.18, 5.8), (7.2, -0.24, 5.8), 0.14, m.sig_green, segments=10)

    # 3) Haidian Ave NE Corner Terracotta-Mullioned Blue-Glass Office (`w270313336`, `ZGC_02_facade` right foreground!)
    if "w270313336" in osm_polys:
        _extrude_curtain_polygon_tower(na, osm_polys["w270313336"], 0.15, 38.5, m.glass_cyan, m.terracotta_mull, m.steel_dark, m, floor_h=3.75, mull_pitch=2.4, fin_depth=0.34, seed=119)

    # ------------------------------------------------------------------
    # A4. ZHONGGUANCUN E-WORLD (`r3227116`), SINOSTEEL (`w638618719`) & INTERNET FINANCE CENTER (`w532520098`) CURVED GLASS TOWERS
    # ------------------------------------------------------------------
    if "r3227116" in osm_polys:
        ew_poly = osm_polys["r3227116"]
        _extrude_curtain_polygon_tower(na, ew_poly, 0.15, 24.0, m.glass_cyan, m.alu_silver, m.steel_dark, m, floor_h=4.6, mull_pitch=2.8, seed=122)
        ew_tw = ew_poly.buffer(-4.5, join_style=2)
        if not ew_tw.is_empty:
            _extrude_curtain_polygon_tower(na, ew_tw, 24.0, 72.0, m.glass_cyan, m.alu_bright, m.alu_silver, m, floor_h=3.9, mull_pitch=2.3, seed=123)
            na.child((-12525.0, 7775.0, 68.5), pi * 0.5).text_3d("中关村e世界", (0.0, -0.3, 0.0), 2.3, m.sign_red, max_width=22.0, depth=0.16)

    if "w638618719" in osm_polys:
        # Sinosteel International Plaza (`中钢国际广场` 115m curved cyan-ice curtain wall visible behind DH3 in `ZGC_02_facade`!)
        _extrude_curtain_polygon_tower(na, osm_polys["w638618719"], 0.15, 115.0, m.glass_cyan, m.alu_bright, m.alu_silver, m, floor_h=4.0, mull_pitch=2.2, seed=125)

    if "w532520098" in osm_polys:
        # Beijing Internet Finance Center (`互联网金融中心` 84m curved blue-silver glass curtain wall west of Link Plaza!)
        _extrude_curtain_polygon_tower(na, osm_polys["w532520098"], 0.15, 84.0, m.glass_ice, m.alu_bright, m.steel_dark, m, floor_h=4.0, mull_pitch=2.3, seed=127)

    # ------------------------------------------------------------------
    # A5. LINK PLAZA ZHONGGUANCUN / ECMALL (`w476896160`, `ZGC_03_facade` & `A01-DL-F/R` 1:1!)
    #     + AERIAL SKYBRIDGE + XINZHONGGUAN SHOPPING CENTER (`w1192602446`, `ZGC_03_axis` right!)
    # ------------------------------------------------------------------
    if "w476896160" in osm_polys:
        lp_poly = osm_polys["w476896160"]
        # Base warm terracotta-stone mall mass (`Z = 0.15..27.6 m`) + north high-rise office backdrop (`Z = 27.6..64.0 m` seen in `A01-DL-F`!)
        na.extrude_shapely(lp_poly.buffer(-1.8, join_style=2), 0.15, 27.6, wall_mat=m.stone_ecmall, top_mat=m.roof_dark)
        lp_north_tower = lp_poly.intersection(sbox(-12720.0, 7515.0, -12615.0, 7572.0))
        if not lp_north_tower.is_empty:
            _extrude_curtain_polygon_tower(na, lp_north_tower, 27.6, 66.0, m.glass_cyan, m.terracotta_mull, m.alu_silver, m, floor_h=3.85, mull_pitch=2.4, seed=131)

        # Detailed South & Acute East Corner Elevation aligned along Danleng St (`(-12616, 7472.5)` -> `(-12592.7, 7476.4)`, `yaw = radians(3.98)`!)
        ec = na.child((-12616.0, 7470.2, 0.0), radians(3.98))
        # 1F Branded Clear-Glass Storefronts (`GODIVA`, `TSL 谢瑞麟`, `ETUDE HOUSE` pink frame!)
        _storefront_strip(
            ec, 46.5, 0.15, 5.0,
            [("时尚精品", m.steel_dark, m.sign_gold), ("GODIVA", m.uc_bronze, m.sign_gold), ("TSL 谢瑞麟", m.steel_dark, m.sign_white),
             ("UNIQLO 优衣库", m.sign_red, m.sign_white), ("ETUDE HOUSE", m.pink_awning, m.sign_white)],
            m,
        )
        # 2F Continuous Glazed Showroom Ribbon (`Z = 5.25..9.95 m`)
        _pane(ec, 0.0, 0.05, 5.25, 46.2, 4.65, m.glass_shop)
        ec.box((0.0, 1.50, 9.65), (44.0, 1.20, 0.10), m.lobby_warm)
        for k in range(13):
            ec.box((-22.8 + k * 3.8, -0.02, 7.55), (0.12, 0.28, 4.70), m.alu_silver)

        # West Orange-Red Architectural Frame (`u in [-23.5..-8.0]`) + Structural Ladder Slot (`u in [-8.0..-4.0]`)
        ec.box((-15.8, -0.65, 10.25), (16.0, 1.85, 0.90), m.ec_orange)
        ec.box((-23.2, -0.60, 18.8), (1.20, 1.90, 17.6), m.ec_orange)
        ec.box((-15.8, -0.35, 18.9), (14.8, 1.10, 16.8), m.stone_ecmall)
        ec.box((-14.5, -1.02, 14.5), (6.8, 0.16, 3.8), m.poster_rose)
        ec.box((-6.0, 0.20, 18.8), (4.0, 1.20, 16.6), m.steel_dark)
        for fl in range(5):
            ec.box((-6.0, -0.45, 11.8 + fl * 3.35), (3.9, 1.05, 0.34), m.pier_conc)

        # Canted Warm Terracotta Wall (`u in [-4.0..+12.5]`) + Dark LED Screen + Tilted Orange-Red Diamond `ECMall 欧美汇` (`ZGC_03_facade`!)
        ec.box((4.2, -0.45, 18.9), (16.5, 1.25, 17.1), m.stone_ecmall)
        ec.box((4.2, -1.15, 14.2), (8.2, 0.24, 3.7), m.steel_dark)
        ec.box((4.2, -1.29, 14.2), (7.6, 0.05, 3.3), m.poster_cool)
        pts_d = ((4.0, -1.25, 23.8), (5.7, -1.22, 22.1), (4.4, -1.20, 20.4), (2.6, -1.22, 22.2))
        for i in range(4):
            ec.beam(pts_d[i], pts_d[(i + 1) % 4], 0.34, 0.38, m.ec_orange if i < 2 else m.alu_bright)
        ec.text_3d("ECMall 欧美汇", (4.2, -1.18, 18.8), 1.16, m.steel_dark, max_width=11.8, depth=0.14)

        # Acute East Corner (`u in [+12.5..+23.3]`): 4 Inset Dark-Glass Stories & 4 Projecting Horizontal Beige Slabs (`A01-DL-F` & `A01-DL-R`!)
        for fl in range(4):
            zf = 10.35 + fl * 4.20
            ec.box((17.8, -0.15, zf + 2.10), (10.4, 0.45, 4.10), m.glass_slate)
            ec.box((17.6, -1.15, zf), (11.6, 2.55, 0.28), m.stone_ecmall)
            ec.box((23.1, 5.5, zf), (1.8, 12.5, 0.28), m.stone_ecmall)
            for km in range(5):
                ec.box((13.0 + km * 2.3, -0.40, zf + 2.10), (0.09, 0.22, 4.10), m.steel_dark)
        ec.box((17.8, -0.45, 27.35), (10.8, 1.40, 0.50), m.stone_ecmall)

        # West White-Framed Tall Glazed Entrance Wing (`A01-DL-F` center-left!)
        ec_w = ec.child((-38.0, -3.5, 0.0), 0.0)
        ec_w.box((0.0, 8.0, 13.5), (26.0, 16.0, 26.8), m.stone_white)
        for j in range(6):
            _pane(ec_w, -10.0 + j * 4.0, -0.08, 1.2, 3.5, 23.8, m.glass_cyan)
            ec_w.box((-12.0 + j * 4.0, -0.25, 13.2), (0.28, 0.65, 24.5), m.stone_white)

        # East Forecourt Granite Sphere Bollards (`A01-DL-F` right foreground) & Glazed West Danleng Aerial Skybridge!
        for bi in range(7):
            bx = -12594.0 + bi * 1.65
            na.cylinder((bx, 7452.8, 0.15), (bx, 7452.8, 0.56), 0.24, m.granite_light, segments=12)
        # Aerial glass skybridge connecting Link Plaza West across to Internet Finance Center (`Z = 6.2..9.8m`)
        na.beam((-12726.0, 7496.0, 6.4), (-12752.0, 7496.0, 6.4), 4.6, 0.65, m.alu_silver)
        na.beam((-12726.0, 7496.0, 9.6), (-12752.0, 7496.0, 9.6), 4.8, 0.35, m.alu_bright)
        na.beam((-12726.0, 7496.0, 8.0), (-12752.0, 7496.0, 8.0), 4.4, 2.85, m.glass_station)

    if "w1192602446" in osm_polys:
        # Xinzhongguan Shopping Center (`新中关购物中心` + `新中关大厦` 62m on south side of Danleng St, `ZGC_03_axis` right & `A01-DL-R` right!)
        xz_poly = osm_polys["w1192602446"]
        # Extend north podium frontage to Danleng south sidewalk (`N = 7421.5`) matching `ZGC_03_axis` right canyon wall!
        xz_podium = xz_poly.union(sbox(-12648.0, 7385.0, -12535.0, 7421.5)).simplify(0.25)
        na.extrude_shapely(xz_podium, 0.15, 14.2, wall_mat=m.stone_white, top_mat=m.roof_dark)
        xz_nf = na.child((-12591.5, 7421.6, 0.0), pi + radians(3.98))
        _storefront_strip(
            xz_nf, 98.0, 0.15, 4.8,
            [("金隅时尚馆", m.granite_dark, m.sign_gold), ("POP MART", m.sign_red, m.sign_white), ("HEYTEA 喜茶", m.stone_white, m.steel_dark),
             ("奈雪的茶", m.kemao_green, m.sign_white), ("NIKE KICKS", m.steel_dark, m.sign_white), ("星巴克臻选", m.uc_bronze, m.sign_gold),
             ("新中关购物中心", m.traffic_blue, m.sign_white), ("小米之家", m.bhg_orange, m.sign_white)],
            m,
        )
        # 2F-3F Fashion Lightboxes + 15F (`62m`) White-Stone Vertical-Window Office Tower (`ZGC_03_axis` right!)
        for k in range(10):
            uk = -42.0 + k * 9.2
            _pane(xz_nf, uk, -0.06, 5.6, 7.6, 7.6, m.glass_slate if k % 2 else m.poster_warm)
            xz_nf.box((uk - 4.6, -0.18, 9.4), (0.42, 0.45, 8.0), m.stone_white)
        xz_nf.text_3d("新中关购物中心 GATEWAY PLAZA", (16.0, -0.25, 15.2), 1.15, m.sign_red, max_width=28.0, depth=0.12)
        xz_tower = sbox(-12605.0, 7386.0, -12542.0, 7420.5)
        _extrude_curtain_polygon_tower(na, xz_tower, 14.2, 62.5, m.glass_sapphire, m.stone_white, m.alu_silver, m, floor_h=3.75, mull_pitch=3.1, fin_depth=0.32, seed=136)


# ============================================================================
# NODE B: NORTH 4TH RING BRIDGE NO. 1, 4-WAY FOOTBRIDGE & IDEAL INTERNATIONAL PLAZA
# ============================================================================

def build_node_b_north4ring_and_ideal_plaza(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    nb = ir.batch("node_b_north4ring_bridge1_ideal", category="core")

    # ------------------------------------------------------------------
    # B1. NORTH 4TH RING DEPRESSED UNDERPASS WALLS, BRIDGE NO. 1 OVERPASS & YELLOW DOUBLE-RAIL GUARDRAILS
    #     Trench spans `E in [-12725..-12315], N in [8158.6..8186.8]`, `Z = -5.4m` under Bridge No. 1 (`E in [-12530..-12466]`)!
    # ------------------------------------------------------------------
    t_x0, t_x1 = -12725.0, -12315.0
    t_y0, t_y1 = 8158.6, 8186.8
    br_x0, br_x1 = -12530.0, -12466.0

    # Sunken main expressway carriageway deck + west/east ramps + concrete retaining walls + yellow double-rail guardrails!
    n_tseg = 36
    xs_t = np.linspace(t_x0, t_x1, n_tseg + 1)
    def _trench_z(xv: float) -> float:
        if br_x0 - 55.0 <= xv <= br_x1 + 55.0:
            return -5.40
        if xv < br_x0 - 55.0:
            u = (xv - t_x0) / max(1.0, (br_x0 - 55.0) - t_x0)
            return -5.40 * (u * u * (3.0 - 2.0 * u))
        u = (t_x1 - xv) / max(1.0, t_x1 - (br_x1 + 55.0))
        return -5.40 * (u * u * (3.0 - 2.0 * u))

    for i in range(n_tseg):
        xa, xb = float(xs_t[i]), float(xs_t[i + 1])
        za, zb = _trench_z(xa), _trench_z(xb)
        zm = 0.5 * (za + zb)
        xm = 0.5 * (xa + xb)
        sl = xb - xa
        # Depressed main road asphalt floor
        nb.beam((xa, 0.5 * (t_y0 + t_y1), za), (xb, 0.5 * (t_y0 + t_y1), zb), t_y1 - t_y0, 0.18, m.granite_dark)
        # Central Jersey barrier inside depressed North 4th Ring
        nb.beam((xa, 0.5 * (t_y0 + t_y1), za + 0.45), (xb, 0.5 * (t_y0 + t_y1), zb + 0.45), 0.60, 0.85, m.pier_conc)
        # North & South concrete trench retaining walls up to Z = 0.15 m
        wall_h = max(0.35, 0.18 - zm)
        for yw in (t_y0 - 0.35, t_y1 + 0.35):
            nb.box((xm, yw, 0.18 - 0.5 * wall_h), (sl + 0.06, 0.70, wall_h), m.pier_conc)
            # Signature North 4th Ring Yellow Double-Rail Steel Guardrail (`黄色双横梁防撞护栏`, `B01-K1` & `B01-K2`!)
            if not (br_x0 + 2.0 <= xm <= br_x1 - 2.0):
                nb.box((xm, yw, 0.52), (sl + 0.04, 0.14, 0.14), m.guard_yellow)
                nb.box((xm, yw, 0.96), (sl + 0.04, 0.16, 0.16), m.guard_yellow)
                nb.box((xa, yw, 0.56), (0.18, 0.22, 0.96), m.guard_yellow)

    # Zhongguancun Bridge No. 1 Surface Overpass Deck (`E in [-12530..-12466], N in [8154..8206], Z = 0.0m`)
    br_cx, br_cy = 0.5 * (br_x0 + br_x1), 0.5 * (t_y0 + t_y1)
    nb.box((br_cx, br_cy, -0.48), (br_x1 - br_x0, t_y1 - t_y0 + 2.4, 0.92), m.pier_conc)
    for px_b in (-12528.5, -12498.0, -12467.5):
        nb.box((px_b, br_cy, -3.15), (1.35, 1.15, 4.50), m.pier_dark)
    # West & East Underpass Portal Fascia Signs (`中关村一号桥`)
    for fx_p, fyaw in ((br_x0 - 0.15, -pi * 0.5), (br_x1 + 0.15, pi * 0.5)):
        ps = nb.child((fx_p, br_cy, -0.32), fyaw)
        ps.box((0.0, 0.0, 0.0), (5.2, 0.14, 0.95), m.traffic_blue)
        ps.text_3d("中关村一号桥", (0.0, -0.10, 0.04), 0.40, m.sign_white, max_width=4.6, depth=0.04)

    # ------------------------------------------------------------------
    # B2. 4-WAY RECTANGULAR RING COVERED PEDESTRIAN OVERPASS AT BRIDGE NO. 1 (`A01-K1`, `B01-K1`, `B01-K2` 1:1!)
    #     4 girders forming a closed rectangular ring: E_west=-12534, E_east=-12468, N_south=8144, N_north=8208!
    # ------------------------------------------------------------------
    ew_x0, ew_x1 = -12536.0, -12466.0
    ns_y0, ns_y1 = 8142.0, 8210.0
    z_b1_deck, z_b1_roof = 6.32, 9.08

    def _ring_leg(p0: Tuple[float, float], p1: Tuple[float, float]) -> None:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        lg = nb.child((0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]), 0.0), yaw)
        # Rounded silver-grey aluminum box girder (`Z = 5.24..6.32 m`)
        lg.box((0.0, 0.0, 5.78), (L, 3.90, 1.08), m.alu_silver)
        for sgn in (-1.0, 1.0):
            lg.cylinder((-0.5 * L, sgn * 1.96, 5.78), (0.5 * L, sgn * 1.96, 5.78), 0.52, m.alu_bright, segments=12)
        lg.box((0.0, 0.0, z_b1_deck + 0.04), (L - 0.2, 3.70, 0.08), m.granite_step)
        # Flat covered silver roof canopy (`Z = 9.08 m`) + X-braced steel canopy frames + glass railings (`B01-K2`!)
        lg.box((0.0, 0.0, z_b1_roof), (L + 0.4, 4.35, 0.24), m.alu_silver)
        lg.box((0.0, 0.0, z_b1_roof - 0.14), (L, 3.80, 0.06), m.alu_bright)
        n_b = max(4, int(round(L / 4.5)))
        step_u = (L - 3.6) / n_b
        for bi in range(n_b + 1):
            ux = -0.5 * (L - 3.6) + bi * step_u
            for sgn in (-1.0, 1.0):
                lg.box((ux, sgn * 1.85, 0.5 * (z_b1_deck + z_b1_roof)), (0.18, 0.18, z_b1_roof - z_b1_deck), m.alu_silver)
                if bi < n_b:
                    ux2 = ux + step_u
                    _pane(lg.child((0.5 * (ux + ux2), sgn * 1.86, 0.0), 0.0 if sgn < 0 else pi), 0.0, 0.0, z_b1_deck + 0.1, step_u - 0.2, 1.05, m.glass_station)
                    # Signature X-braced slender steel canopy rods (`B01-K2` upper gallery!)
                    lg.beam((ux, sgn * 1.85, z_b1_deck + 1.15), (ux2, sgn * 1.85, z_b1_roof - 0.12), 0.05, 0.05, m.alu_mid)
                    lg.beam((ux2, sgn * 1.85, z_b1_deck + 1.15), (ux, sgn * 1.85, z_b1_roof - 0.12), 0.05, 0.05, m.alu_mid)

    _ring_leg((ew_x0, 8144.0), (ew_x1, 8144.0))   # South leg (`A01-K1` & `B01-K2` left!)
    _ring_leg((ew_x0, 8208.0), (ew_x1, 8208.0))   # North leg
    _ring_leg((-12534.0, ns_y0), (-12534.0, ns_y1)) # West leg (`B01-K1` & `B01-K2` right!)
    _ring_leg((-12468.0, ns_y0), (-12468.0, ns_y1)) # East leg

    # Corner Cylindrical Piers & Covered Sloped Stair Ramps at the 4 outer corners
    for cx_p, cy_p, sdx, sdy in (
        (-12534.0, 8144.0, -18.0, 0.0),
        (-12468.0, 8144.0, 18.0, 0.0),
        (-12534.0, 8208.0, -18.0, 0.0),
        (-12468.0, 8208.0, 18.0, 0.0),
        (-12534.0, 8139.5, 0.0, -17.5),
        (-12468.0, 8139.5, 0.0, -17.5),
    ):
        nb.cylinder((cx_p, cy_p, 0.0), (cx_p, cy_p, 5.28), 0.56, m.alu_silver, segments=18)
        nb.beam((cx_p, cy_p, 5.95), (cx_p + sdx, cy_p + sdy, 0.25), 2.8, 0.52, m.alu_silver)
        nb.beam((cx_p, cy_p, 8.85), (cx_p + sdx, cy_p + sdy, 3.15), 3.1, 0.20, m.alu_bright)

    # ------------------------------------------------------------------
    # B3. IDEAL INTERNATIONAL PLAZA (`理想国际大厦` w239268547, `ZGC_01_facade` & `B01-F` 1:1!)
    #     + SOUTH CURVED DRUM TOWER + HUIHUANG ERA (`w239268555`) + FOUNDER (`w239268563`) + PAGODA (`w978626940`)
    # ------------------------------------------------------------------
    # 1) Ideal International Plaza (`E in [-13062..-12984], N in [8048..8108]`, 19F, `76.0m`)
    ix0, ix1, iy0, iy1 = -13061.0, -12984.5, 8048.5, 8108.0
    icx, icy = 0.5 * (ix0 + ix1), 0.5 * (iy0 + iy1)
    sx, sy = 3.2, 3.0
    ideal_plan = Polygon([
        (ix0 + 2 * sx, iy0), (ix1 - 2 * sx, iy0), (ix1 - 2 * sx, iy0 + sy), (ix1 - sx, iy0 + sy),
        (ix1 - sx, iy0 + 2 * sy), (ix1, iy0 + 2 * sy), (ix1, iy1 - 2 * sy), (ix1 - sx, iy1 - 2 * sy),
        (ix1 - sx, iy1 - sy), (ix1 - 2 * sx, iy1 - sy), (ix1 - 2 * sx, iy1), (ix0 + 2 * sx, iy1),
        (ix0 + 2 * sx, iy1 - sy), (ix0 + sx, iy1 - sy), (ix0 + sx, iy1 - 2 * sy), (ix0, iy1 - 2 * sy),
        (ix0, iy0 + 2 * sy), (ix0 + sx, iy0 + 2 * sy), (ix0 + sx, iy0 + sy), (ix0 + 2 * sx, iy0 + sy),
    ])
    # 1F Recessed Dark-Granite Flagship EV Showroom Colonnade (`Z = 0.15..5.65 m`) + White NIO Emblems + Distribution Cabinet (`ZGC_01_facade`!)
    nb.extrude_shapely(ideal_plan.buffer(-2.2), 0.15, 5.65, wall_mat=m.lobby_wall, top_mat=None)
    nb.extrude_shapely(ideal_plan.buffer(-1.4), 0.25, 5.35, wall_mat=m.glass_shop, top_mat=None)
    nb.extrude_shapely(ideal_plan.buffer(0.35), 5.35, 5.85, wall_mat=m.steel_dark, top_mat=m.alu_silver)
    for px_i in np.linspace(ix0 + 8.0, ix1 - 8.0, 6):
        nb.box((float(px_i), iy1 - 0.55, 2.85), (1.05, 1.10, 5.45), m.steel_dark)
    for py_i in np.linspace(iy0 + 8.0, iy1 - 8.0, 6):
        nb.box((ix1 - 0.55, float(py_i), 2.85), (1.10, 1.05, 5.45), m.steel_dark)
    # Crisp white EV emblems on NE corner pillars + outdoor grey electrical distribution cabinet
    nb.box((-12991.5, iy1 + 0.08, 4.35), (0.95, 0.08, 0.95), m.sign_white)
    nb.box((ix1 + 0.08, 8100.5, 4.35), (0.08, 0.95, 0.95), m.sign_white)
    nb.box((-12990.5, 8115.2, 1.15), (2.65, 1.35, 1.95), m.alu_silver)

    # Upper 18F Sleek Dark Blue-Grey Horizontal-Ribbon Curtain-Wall Tower (`Z = 5.85..76.0 m`)
    #   Replaces bright-white vertical barcode stripes with real sleek dark blue-grey glass,
    #   continuous horizontal dark-silver spandrel ribbons, ultra-fine dark silver mullions,
    #   and clean `理想国际大厦` crown signage (`ZGC_01_facade` 1:1!)
    id_h = 76.0 - 5.85
    id_fl = 3.88
    n_id_fl = int(round(id_h / id_fl))
    dz_id = (id_h - 0.30) / n_id_fl
    id_core = ideal_plan.buffer(-0.48, join_style=2)
    id_slab = ideal_plan.buffer(-0.14, join_style=2)
    for bi in range(n_id_fl):
        zb0 = 5.85 + bi * dz_id
        zb1 = zb0 + dz_id
        b_mat = m.blinds[(bi + 1) % len(m.blinds)]
        nb.extrude_shapely(id_core, zb0 + 0.08, zb1 - 0.22, wall_mat=b_mat, top_mat=m.roof_dark if bi == n_id_fl - 1 else None)
        nb.extrude_shapely(id_slab, zb1 - 0.22, zb1, wall_mat=m.floor_slab, top_mat=None)
    # Continuous smooth dark blue-grey reflective curtain glass
    nb.extrude_shapely(ideal_plan, 5.85, 75.65, wall_mat=m.glass_sapphire, top_mat=m.roof_dark)
    # Horizontal dark-silver spandrel ribbons at every floor (`0.38m` tall, flush `+0.05m` projection)
    id_rib_ring = ideal_plan.buffer(0.055, join_style=2)
    for bi in range(1, n_id_fl):
        z_rib = 5.85 + bi * dz_id
        nb.extrude_shapely(id_rib_ring, z_rib - 0.20, z_rib + 0.18, wall_mat=m.ideal_ribbon, top_mat=None)
    # Clean dark-silver roof cornice coping
    nb.extrude_shapely(ideal_plan.buffer(0.20, join_style=2), 75.45, 76.25, wall_mat=m.ideal_ribbon, top_mat=m.alu_mid)
    # Ultra-fine dark-silver flush mullions (`0.055m` wide, zero bright-white stripes!) + subtle corner edge trims
    id_coords = list(ideal_plan.exterior.coords)
    for i in range(len(id_coords) - 1):
        x0_i, y0_i = id_coords[i]
        x1_i, y1_i = id_coords[i + 1]
        el = hypot(x1_i - x0_i, y1_i - y0_i)
        if el < 1.2:
            continue
        nx_i, ny_i = (y1_i - y0_i) / el, -(x1_i - x0_i) / el
        eyaw = math.atan2(y1_i - y0_i, x1_i - x0_i)
        nm_cnt = max(2, int(round(el / 1.85)))
        for km in range(nm_cnt + 1):
            t = km / nm_cnt
            is_corner = km in (0, nm_cnt)
            fw = 0.11 if is_corner else 0.052
            fd = 0.10 if is_corner else 0.055
            px_m = x0_i + (x1_i - x0_i) * t + nx_i * (fd * 0.45)
            py_m = y0_i + (y1_i - y0_i) * t + ny_i * (fd * 0.45)
            nb.box((px_m, py_m, 5.85 + 0.5 * id_h), (fw, fd, id_h), m.alu_mid if is_corner else m.ideal_mull, local_yaw=eyaw)
    nb.child((icx, iy1 + 0.32, 74.3), pi).text_3d("理想国际大厦", (0.0, 0.0, 0.0), 2.15, m.sign_red, max_width=21.0, depth=0.18)
    nb.child((ix1 + 0.32, icy, 74.3), pi * 0.5).text_3d("理想国际大厦", (0.0, 0.0, 0.0), 2.05, m.sign_red, max_width=19.0, depth=0.18)

    # West Neighbor 11F Light-Stone Punch-Window Office Building (`E in [-13105..-13075], N in [8048..8092]`, visible right of Ideal Plaza in `ZGC_01_facade`!)
    wn_poly = sbox(-13105.0, 8048.0, -13075.0, 8092.0)
    nb.extrude_shapely(wn_poly, 0.15, 41.5, wall_mat=m.stone_white, top_mat=m.roof_dark)
    wn_ef = nb.child((-13074.9, 8070.0, 0.0), pi * 0.5)
    for fl in range(1, 11):
        for col_w in range(6):
            _pane(wn_ef, -15.0 + col_w * 6.0, 0.0, 1.2 + fl * 3.6, 3.2, 2.0, m.glass_slate)

    # 2) Cylindrical Curved Glass Drum Tower with Circular Rooftop Steel Pergola Ring (`ZGC_01_facade` left at `(-12988, 8018)`!)
    dcx, dcy, drad = -12985.0, 8018.0, 16.0
    drum_poly = Point_circle = Polygon([(dcx + drad * cos(tau * i / 24), dcy + drad * sin(tau * i / 24)) for i in range(24)])
    _extrude_curtain_polygon_tower(nb, drum_poly, 0.15, 46.8, m.glass_cyan, m.alu_bright, m.steel_dark, m, floor_h=3.85, mull_pitch=2.6, seed=204)
    for i in range(24):
        a0, a1 = tau * i / 24, tau * (i + 1) / 24
        nb.beam((dcx + (drad - 0.5) * cos(a0), dcy + (drad - 0.5) * sin(a0), 46.8),
                (dcx + (drad + 0.9) * cos(a0), dcy + (drad + 0.9) * sin(a0), 49.4), 0.18, 0.18, m.alu_bright)
        nb.beam((dcx + (drad + 0.9) * cos(a0), dcy + (drad + 0.9) * sin(a0), 49.4),
                (dcx + (drad + 0.9) * cos(a1), dcy + (drad + 0.9) * sin(a1), 49.4), 0.24, 0.28, m.alu_bright)

    # 3) Huihuang Era / SPIC Dark-Bronze & Sleek Glass Plaza (`辉煌时代大厦` w239268555, `ZGC_01_axis` & `B01-R` right foreground!)
    if "w239268555" in osm_polys:
        hh_poly = osm_polys["w239268555"].union(sbox(-12926.5, 8085.0, -12824.0, 8112.0)).simplify(0.25)
        _extrude_curtain_polygon_tower(nb, hh_poly, 0.15, 68.0, m.glass_sapphire, m.alu_bright, m.uc_bronze, m, floor_h=3.95, mull_pitch=2.4, seed=208)
        # Vertical NW corner `国家电投` red/white sign (`ZGC_01_axis` upper-right!)
        sp_s = nb.child((-12926.8, 8108.0, 0.0), -pi * 0.5)
        for idx_c, ch in enumerate("国家电投"):
            zc = 62.5 - idx_c * 2.45
            sp_s.box((0.0, -0.05, zc), (2.1, 0.12, 2.1), m.sign_red)
            sp_s.text_3d(ch, (0.0, -0.15, zc), 1.85, m.sign_white, max_width=1.95, depth=0.14)

    # 4) Founder International Building (`方正国际大厦` w239268563: White L-Frame Modern Glass Tower, `ZGC_01_axis` & `B01-K1` right!)
    if "w239268563" in osm_polys:
        fd_poly = osm_polys["w239268563"].union(sbox(-12778.9, 8090.0, -12728.5, 8114.0)).simplify(0.25)
        _extrude_curtain_polygon_tower(nb, fd_poly, 0.15, 72.0, m.glass_ice, m.stone_white, m.steel_dark, m, floor_h=3.95, mull_pitch=2.5, fin_depth=0.35, seed=212)
        nb.box((-12753.7, 8113.8, 70.0), (50.4, 1.1, 4.2), m.stone_white)
        nb.box((-12777.5, 8082.0, 36.0), (3.6, 64.0, 72.0), m.stone_white)

    # 5) Zhongcheng Classical Double-Eave Pagoda-Crowned High-Rise (`中成大厦` w978626940, `ZGC_01_axis` left skyline above red-roofed 6F slabs!)
    if "w978626940" in osm_polys:
        zc_poly = osm_polys["w978626940"]
        nb.extrude_shapely(zc_poly, 0.15, 62.0, wall_mat=m.stone_warm, top_mat=m.roof_dark)
        _extrude_curtain_polygon_tower(nb, zc_poly.buffer(-0.4), 3.8, 61.5, m.glass_slate, m.stone_warm, m.stone_warm, m, floor_h=3.65, mull_pitch=3.4, seed=216)
        pc = zc_poly.centroid
        # Traditional Chinese double-eave pyramidal pagoda pavilion crown (`Z = 62..76m`)
        nb.box((pc.x, pc.y, 65.5), (22.0, 22.0, 7.0), m.stone_warm)
        for ez, ew, eh in ((68.5, 27.5, 2.2), (73.2, 21.5, 3.6)):
            hx = 0.5 * ew
            v_roof = [
                (pc.x - hx, pc.y - hx, ez), (pc.x + hx, pc.y - hx, ez),
                (pc.x + hx, pc.y + hx, ez), (pc.x - hx, pc.y + hx, ez),
                (pc.x - 2.0, pc.y, ez + eh), (pc.x + 2.0, pc.y, ez + eh),
            ]
            nb.mesh(v_roof, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], m.pagoda_tile)


# ============================================================================
# NODE C: ZHICHUN RD LINE 13 YELLOW STEEL VIADUCT & AGING PEELING-TILE / AC RESIDENTIAL
# ============================================================================

def _emit_yz_poly(root: Any, x_plane: float, normal_sign: int, poly_2d: Any, mat: int) -> None:
    if poly_2d is None or poly_2d.is_empty:
        return
    for part in s.get_parts(poly_2d):
        if not isinstance(part, Polygon) or part.area < 1e-4:
            continue
        coords, tris, _ = triangulate_shapely_polygon(part)
        if len(tris) == 0:
            continue
        verts = [(x_plane, y, z) for y, z in coords]
        faces = [tuple(t) if normal_sign > 0 else tuple(reversed(t)) for t in tris.tolist()]
        root.mesh(verts, faces, mat, smooth=False)


def build_node_c_zhichun_viaduct_and_residential(ir: Any, m: SimpleNamespace) -> None:
    """Line 13 Zhichunlu Yellow Steel Box-Girder Station + Blue East Rail Bridge + Peeling-Tile & AC Residential."""
    nc = ir.batch("node_c_zhichun_line13_and_old_blocks", category="core")
    # Anchored at exact calibrated frame `(-10519.5, 7159.9, 0.0)` matching `ZGC_04_axis`, `A02-F/R`, `ZGC_04_facade`, `A02-QZ-F/R`!
    zc = nc.child((-10519.5, 7159.9, 0.0), 0.0)

    # 1. LINE 13 BRIGHT GOLDEN-YELLOW STEEL BOX GIRDER (`x_local in [29.4, 33.2]` -> `E in [-10490.1..-10486.3]`, `Z = 4.65..6.68m`)
    y_min_s, y_max_s = -28.0, 56.0
    span_l, span_cy = y_max_s - y_min_s, 0.5 * (y_min_s + y_max_s)
    gx0, gx1 = 29.40, 33.20
    gcx, gdx = 0.5 * (gx0 + gx1), gx1 - gx0

    zc.box((gcx, span_cy, 5.26), (gdx, span_l, 1.06), m.girder_yellow)
    zc.box((gcx, span_cy, 6.24), (gdx, span_l, 0.78), m.girder_yellow_hi)
    zc.box((gcx, span_cy, 4.69), (gdx + 0.18, span_l + 0.1, 0.08), m.girder_yellow)
    zc.box((gcx, span_cy, 5.81), (gdx + 0.20, span_l + 0.1, 0.08), m.girder_yellow_hi)
    zc.box((gcx, span_cy, 6.65), (gdx + 0.22, span_l + 0.1, 0.07), m.girder_yellow_hi)
    zc.box((gcx, span_cy, 4.63), (gdx - 0.10, span_l, 0.04), m.girder_yellow_dk)

    # Rhythmic vertical web T-stiffener ribs every ~2.27m (`ZGC_detail_02`!)
    n_stiff = int(round(span_l / 2.267))
    for i in range(n_stiff + 1):
        ys = y_min_s + i * (span_l / n_stiff)
        for sf, xf in ((-1.0, gx0), (1.0, gx1)):
            zc.box((xf + sf * 0.03, ys, 5.25), (0.06, 0.07, 1.04), m.girder_yellow_hi)
        zc.box((gcx, ys, 4.58), (gdx - 0.14, 0.16, 0.11), m.girder_yellow_dk)

    # West-facing `[B] 地铁知春路站 10|13` Station Plaque (`x = 29.26, y = -3.88, Z = 5.31m`)
    zc.box((29.30, -3.90, 5.31), (0.08, 3.30, 0.76), m.sign_navy)
    zc.cylinder((29.32, -2.56, 5.31), (29.24, -2.56, 5.31), 0.42, m.sign_white, segments=18)
    zc.cylinder((29.25, -2.56, 5.31), (29.22, -2.56, 5.31), 0.34, m.sign_navy, segments=18)
    zc.text_3d("地铁知春路站", (29.24, -3.88, 5.40), 0.22, m.sign_white, local_yaw=-pi * 0.5, max_width=1.65, depth=0.02)
    zc.box((29.26, -5.25, 5.31), (0.07, 0.32, 0.72), m.girder_yellow_hi)
    zc.text_3d("13", (29.22, -5.25, 5.31), 0.20, m.sign_navy, local_yaw=-pi * 0.5, max_width=0.26, depth=0.02)

    # 2. PARALLEL SUBURBAN RAILWAY BRIDGE (`x_local in [46.5, 54.5]`) WITH SKY-BLUE EAST FASCIA (`A02-F` foreground!)
    rx0, rx1 = 46.50, 54.50
    rcx, rdx = 0.5 * (rx0 + rx1), rx1 - rx0
    zc.box((rcx, span_cy, 5.16), (rdx, span_l, 1.16), m.rail_conc)
    zc.box((rx1 + 0.04, span_cy, 5.16), (0.09, span_l, 1.12), m.rail_blue)
    for k in range(int(span_l / 2.4) + 1):
        yk = y_min_s + k * 2.4
        zc.box((rx1 + 0.09, yk, 5.16), (0.12, 0.06, 1.08), m.rail_blue)
    for y_cat in (-16.0, 4.5, 25.0, 44.0):
        for xm in (rx0 + 0.35, rx1 - 0.35):
            zc.beam((xm, y_cat, 5.8), (xm, y_cat, 9.6), 0.16, 0.16, m.steel_dark)
        zc.beam((rx0 + 0.3, y_cat, 9.4), (rx1 - 0.3, y_cat, 9.4), 0.14, 0.16, m.steel_dark)

    # 3. BLACK-YELLOW CHEVRON HAZARD CONCRETE PIERS (`ZGC_04_axis`, `A02-F`, `A02-R`)
    for yp in (-6.60, 3.68, 13.20, 22.40, 32.00):
        z_bot = -1.75 if 5.0 <= yp <= 23.5 else 0.0
        for xp, pdx in ((31.30, 1.52), (50.20, 2.30)):
            ph = 4.55 - z_bot
            zc.box((xp, yp, z_bot + 0.5 * ph), (pdx, 0.92, ph), m.pier_conc)
            for hz_i in range(6):
                zh = max(0.0, z_bot) + 0.18 + hz_i * 0.24
                zc.box((xp, yp, zh), (pdx + 0.04, 0.96, 0.23), m.haz_yellow if hz_i % 2 == 0 else m.haz_black)
            if xp < 40.0 and yp >= 0.0:
                zc.cylinder((xp - 0.82, yp, z_bot + 0.1), (xp - 0.82, yp, 4.5), 0.055, m.pvc_white, segments=8)

    # 4. GLAZED UPPER GALLERY (`Z = 6.7..9.3m`), 8 SCALLOPED BARREL-VAULT ROOF BAYS & CANTILEVERED SOUTH EXIT BOX
    col_ys = [-21.0 + 6.8 * k for k in range(9)]  # 8 bays spanning [-21.0 .. +33.4]
    gal_cy, gal_l = 0.5 * (col_ys[0] + col_ys[-1]), col_ys[-1] - col_ys[0]
    zc.box((gcx, gal_cy, 6.75), (gdx - 0.12, gal_l, 0.16), m.pier_conc)
    for x_psd in (30.1, 32.5):
        zc.box((x_psd, gal_cy, 7.35), (0.14, gal_l - 1.0, 1.05), m.stone_white)

    for y_col in col_ys:
        for sf, xf in ((-1.0, 29.34), (1.0, 33.26)):
            zc.cylinder((xf, y_col, 6.08), (xf, y_col, 6.84), 0.07, m.alu_bright, segments=12, r2=0.25)
            zc.cylinder((xf, y_col, 6.84), (xf, y_col, 9.38), 0.25, m.alu_bright, segments=14)

    for bi in range(len(col_ys) - 1):
        ya, yb = col_ys[bi], col_ys[bi + 1]
        yc = 0.5 * (ya + yb)
        b_clear = (yb - ya) - 0.52
        for xf in (29.48, 33.12):
            if not (xf < 30.0 and -15.5 < yc < -5.2):
                zc.box((xf, yc, 7.95), (0.04, b_clear, 2.35), m.glass_station)
            for pm in (-0.25, 0.0, 0.25):
                zc.box((xf, yc + pm * b_clear, 7.95), (0.09, 0.07, 2.42), m.alu_silver)

        # Scalloped circular barrel-vault roof shell + white corrugated lunettes + radial brow ribs!
        hs, rise = 0.5 * (yb - ya) - 0.20, 2.38
        rad = (hs * hs + rise * rise) / (2.0 * rise)
        zc_arc = 9.36 - (rad - rise)
        alpha = asin(min(0.999, hs / rad))
        n_arc = 16
        arc_yz = [(ya + 0.20, 9.26), (yb - 0.20, 9.26)] + [
            (yc - rad * sin(-alpha + 2.0 * alpha * k / n_arc), zc_arc + rad * cos(-alpha + 2.0 * alpha * k / n_arc))
            for k in range(n_arc + 1)
        ]
        lun_poly = Polygon(arc_yz).buffer(0)
        for xw, ns in ((29.45, -1), (33.15, 1)):
            _emit_yz_poly(zc, xw, ns, lun_poly, m.stone_white)
        verts_v, faces_v = [], []
        for xv in (28.88, 33.72):
            for k in range(n_arc + 1):
                th = alpha * (1.0 - 2.0 * k / n_arc)
                verts_v.append((xv, yc - (rad + 0.08) * sin(th), zc_arc + (rad + 0.08) * cos(th)))
        for k in range(n_arc):
            faces_v.append((k, n_arc + 1 + k, n_arc + 2 + k, k + 1))
        zc.mesh(verts_v, faces_v, m.alu_silver, smooth=True)
        # Projecting radial louver brow ribs
        for j in range(9):
            th = alpha * 0.92 * (1.0 - 2.0 * j / 8.0)
            uy, uz = -sin(th), cos(th)
            for xr, xt in ((29.38, 28.52), (33.22, 34.02)):
                zc.beam((xr, yc + rad * uy, zc_arc + rad * uz), (xt, yc + (rad + 0.36) * uy, zc_arc + (rad + 0.36) * uz), 0.06, 0.13, m.alu_mid)

    # Cantilevered Silver-Aluminum South Exit Transfer Box (`x in [24.88..29.44], y in [-15.5..-5.25]`) on White Y-Struts
    zc.box((27.16, -10.37, 8.25), (4.56, 10.22, 2.70), m.alu_silver)
    for y_st in (-8.15, -13.10):
        zc.box((27.18, y_st, 2.55), (0.56, 0.56, 4.90), m.pier_conc)
        for ox in (-1.5, 1.5):
            for oy in (-1.3, 1.3):
                zc.cylinder((27.18, y_st, 5.15), (27.18 + ox, y_st + oy, 6.92), 0.11, m.white_tree_steel, segments=8)

    # South Two-Tier Precast Concrete Retaining Walls (`ZGC_04_axis` right, `A02-R` right & `A02-F` left clean white retaining wall!)
    zc.box((-12.0, -7.50, 2.05), (72.5, 0.55, 3.95), m.retaining_white)
    zc.box((-12.0, -10.6, 4.80), (71.5, 0.45, 1.50), m.pier_conc)
    zc.box((43.2, -6.28, 2.25), (24.5, 1.80, 4.70), m.pier_dark)
    # East Post-Bridge Bright White Concrete Retaining Wall (`x in [66..175], y = -7.35`, `A02-F` left foreground!)
    zc.box((120.5, -8.50, 2.25), (110.0, 2.40, 4.35), m.retaining_white)
    for k in range(28):
        xk = 66.5 + k * 4.0
        zc.box((xk, -7.28, 2.25), (0.09, 0.06, 4.30), m.pier_conc)
        zc.box((xk, -7.45, 4.78), (0.18, 0.22, 0.85), m.retaining_white)
    zc.box((120.5, -7.45, 5.15), (110.0, 0.24, 0.18), m.retaining_white)

    # 5. AGING WHITE PEELING CERAMIC-TILE BUILDING (`中航酒业/中国茶叶`, `E in [-10820..-10777.6], N in [7114..7142.7]`)
    #    & 12F AC-STUDDED CREAM/RED RESIDENTIAL SLAB (`知春路16号院`, `ZGC_04_facade`, `ZGC_detail_03`, `A02-QZ-F/R` 1:1!)
    rng_c = Random(4041)
    # Courtyard clipped boxwood hedge (`y_local = -7.85`)
    zc.box((-278.9, -7.85, 0.34), (42.2, 0.94, 0.38), m.pier_dark)
    zc.box((-278.9, -7.85, 0.88), (42.0, 0.82, 0.72), m.hedge_green)
    hedge_fringe(zc.child((-257.9, -7.85, 0.52), pi), rng_c, m.twig, (m.hedge_green, m.hedge_mid), 41.8, 0.84, 0.74)

    # 9F White Peeling-Tile Building + Rounded NE Corner (`(-260.2, -19.3)`, R=2.1m) + `"中国茶叶"` + Cream Stone Portal & Flat Glass Canopy!
    zc.box((-280.4, -33.0, 15.55), (39.6, 25.2, 30.80), m.tile_white_b)
    zc.box((-280.4, -19.1, 17.85), (39.0, 3.10, 26.0), m.mortar_dark)
    rcx_t, rcy_t, rr_t = -260.20, -19.30, 2.10
    zc.cylinder((rcx_t, rcy_t, 0.15), (rcx_t, rcy_t, 3.50), rr_t, m.glass_shop, segments=16)
    zc.cylinder((rcx_t, rcy_t, 3.50), (rcx_t, rcy_t, 4.65), rr_t + 0.03, m.sign_red, segments=16)
    zc.cylinder((rcx_t, rcy_t, 4.65), (rcx_t, rcy_t, 11.25), rr_t, m.tile_white_a, segments=16)

    nf_t = zc.child((-280.35, -17.20, 0.0), pi)  # faces +Y North toward Zhichun South Service Rd!
    # `"中国茶叶 / 中航酒业"` red-and-gold corner storefront (`u in [-20.15..-10.15]`)
    _storefront_strip(nf_t.child((-15.15, 0.0, 0.0)), 10.0, 0.15, 4.5, [("中国茶叶 · 中航酒业", m.sign_red, m.sign_gold)], m)
    # Projecting Cream-Stone Portal Frame (`u in [-10.15..+1.85]`) + Cantilevered Steel & Glass Flat Rain Canopy (`A02-QZ-F/R`!)
    nf_t.box((-4.15, -0.20, 4.35), (12.0, 0.50, 1.28), m.stone_warm)
    for s_end in (-9.43, 1.13):
        nf_t.box((s_end, -0.20, 1.95), (1.44, 0.50, 3.60), m.stone_warm)
    _pane(nf_t, -4.15, 0.22, 0.20, 9.1, 3.50, m.glass_shop)
    nf_t.box((-4.15, -1.16, 3.82), (10.6, 1.80, 0.05), m.glass_station)
    nf_t.box((-4.15, -2.06, 3.82), (10.7, 0.12, 0.14), m.steel_dark)
    _storefront_strip(nf_t.child((10.95, 0.0, 0.0)), 18.2, 0.15, 4.5, [("知春便利超市", m.alu_mid, m.steel_dark), ("图文办公中心", m.alu_mid, m.steel_dark)], m)

    # 2F Dark Casement Ribbon Windows (`Z = 5.02..7.40 m`) + Jagged 3F-4F Peeling White Ceramic Tiles Exposing Dark Mortar (`ZGC_detail_03`!)
    for idx_w, uw in enumerate((-17.4, -12.4, -6.7, -1.5, 5.2, 14.2)):
        _pane(nf_t, uw, -0.02, 5.04, 4.3, 2.32, m.glass_slate)
    nf_t.box((0.0, 0.04, 9.32), (40.2, 0.16, 3.76), m.mortar_dark)
    # Intact white ceramic tile courses above jagged sawtooth peeling line on 3F!
    for ci in range(40):
        uc = -19.6 + ci * 1.0
        peel_h = 1.15 + 0.75 * abs(sin(ci * 1.35)) + (0.65 if ci % 5 == 0 else 0.0)
        rem_h = max(0.35, 3.72 - peel_h)
        nf_t.box((uc, -0.04, 11.18 - 0.5 * rem_h), (0.96, 0.08, rem_h), m.tile_white_a if ci % 2 else m.tile_white_b)
    # 4F-9F Upper Tiled Facade (`Z = 11.28..30.8 m`) with 6 columns of multi-pane windows & scattered mortar patches
    nf_t.box((0.45, 0.36, 21.0), (39.2, 0.22, 19.5), m.tile_white_a)
    for fl in range(6):
        zw = 12.26 + fl * 3.16
        for uc_w, ww_u in ((-17.0, 1.4), (-12.3, 3.25), (-6.6, 3.25), (-0.9, 3.25), (5.4, 3.45), (13.8, 3.45)):
            _pane(nf_t, uc_w, 0.23, zw, ww_u, 1.54, m.glass_sapphire)
            nf_t.box((uc_w, 0.18, zw - 0.05), (ww_u + 0.14, 0.16, 0.09), m.stone_white)
            if fl in (0, 1) and uc_w in (-12.3, -6.6, 5.4):
                nf_t.box((uc_w + 0.3, 0.24, zw - 0.48), (1.35, 0.05, 0.72), m.mortar_dark)

    # 12F Cream & Terracotta-Red Residential Slab (`x in [-246.5..-209.5], y in [-29.0..-15.2]`) with 3-Column AC-Studded West Gable (`A02-QZ-F/R` left!)
    res_h = 12 * 3.08
    zc.box((-228.0, -22.1, 0.15 + 0.5 * res_h), (37.0, 13.8, res_h), m.res_cream)
    for bi in range(7):
        ub = -246.5 + (bi + 0.5) * (37.0 / 7.0)
        zc.box((ub, -15.12, 0.15 + 0.5 * res_h), (2.4, 0.22, res_h), m.res_brick_red if bi % 2 else m.stone_white)
        for fl in range(12):
            _pane(zc.child((ub, -15.0, 0.0), pi), 0.0, 0.0, 1.05 + fl * 3.08, 2.2, 1.65, m.glass_slate)
    # West Gable Wall (`x = -246.5`, facing -X West) studded with 3D White Split-AC Condenser Boxes & Security Grilles!
    wf_r = zc.child((-246.5, -22.1, 0.0), -pi * 0.5)
    for fl in range(12):
        zw = 1.03 + fl * 3.08
        for ci, uc in enumerate((-4.1, 0.0, 3.9)):
            _pane(wf_r, uc, -0.03, zw, 1.75, 1.56, m.glass_slate)
            if fl <= 3:
                wf_r.box((uc, -0.14, zw + 0.78), (1.82, 0.20, 1.58), m.steel_dark)
            if (fl + ci) % 3 != 2:
                du = -0.46 if (fl + ci) % 2 == 0 else 0.46
                wf_r.box((uc + du, -0.22, zw - 0.38), (0.86, 0.34, 0.56), m.ac_white)
                wf_r.cylinder((uc + du - 0.14, -0.38, zw - 0.38), (uc + du - 0.14, -0.41, zw - 0.38), 0.20, m.steel_dark, segments=10)
    # Courtyard Gate Flat-Roofed Guard Booth (`门岗雨篷`, `(-243.8, -11.8)`)
    zc.box((-243.8, -11.8, 1.45), (2.6, 2.3, 2.6), m.res_cream)
    zc.box((-243.8, -11.8, 2.82), (3.4, 3.0, 0.18), m.stone_warm)


# ============================================================================
# NODE D: CHENGFU RD TUSPARK QIDI 4 SOARING GLASS TOWERS & TREE-BRANCH CANOPY
# ============================================================================

def _white_branching_tree_column(scope: Any, cx: float, cy: float, z_base: float, z_top: float, span_r: float, m: SimpleNamespace) -> None:
    """Builds TusPark's signature white branching steel tree column supporting folded glass canopy (`A04-D` 1:1!)."""
    z_fork1 = z_base + (z_top - z_base) * 0.44
    z_fork2 = z_base + (z_top - z_base) * 0.74
    scope.cylinder((cx, cy, z_base), (cx, cy, z_fork1), 0.26, m.white_tree_steel, segments=10, r2=0.22)
    for k in range(4):
        ang = pi * 0.25 + k * pi * 0.5
        mx = cx + span_r * 0.48 * cos(ang)
        my = cy + span_r * 0.48 * sin(ang)
        scope.cylinder((cx, cy, z_fork1), (mx, my, z_fork2), 0.15, m.white_tree_steel, segments=8, r2=0.11)
        for sub in (-0.38, 0.38):
            ang2 = ang + sub
            tx = cx + span_r * cos(ang2)
            ty = cy + span_r * sin(ang2)
            scope.cylinder((mx, my, z_fork2), (tx, ty, z_top), 0.09, m.white_tree_steel, segments=8, r2=0.07)


def build_node_d_tuspark_four_towers(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    """Builds TusPark Qidi Science & Technology Towers A/B/C/D (108-115m) + Roadside Dark-Granite Plinth,
    Evergreen Hedge, Winter Trees, Corporate Directory Monuments, Recessed Grand Steps & VIA/Sohu Towers."""
    nd = ir.batch("node_d_tuspark_four_towers", category="core")

    # 1. FOUR SOARING 108-115m SILVER-AND-SAPPHIRE GLASS TWIN TOWERS (`科技大厦 A/B/C/D座`, `WDK_01_facade`, `A04-F/R`)
    tower_specs = [
        ("w84729855", 110.0, m.glass_ice, m.alu_bright, m.alu_silver, True, "TusPark 启迪科技大厦", 301),    # West Front Tower C
        ("w207890265", 110.0, m.glass_sapphire, m.steel_dark, m.ideal_ribbon, True, "阳光保险", 302),        # East Front Tower D
        ("w207890263", 115.0, m.glass_cyan, m.alu_bright, m.steel_dark, False, "启迪控股 TUS", 303),         # NW Rear Tower A
        ("w207890269", 115.0, m.glass_sapphire, m.alu_silver, m.steel_dark, False, "网易 · 搜狐科创", 304),   # NE Rear Tower B
    ]
    for oid, h_tw, g_mat, mul_mat, sp_mat, h_brows, roof_lbl, sd in tower_specs:
        if oid not in osm_polys:
            continue
        poly = osm_polys[oid]
        bx0, by0, bx1, by1 = poly.bounds
        is_front = oid in ("w84729855", "w207890265")
        pod_poly = sbox(bx0 - 0.6, 9005.2 if is_front else by0, bx1 + 0.6, by1)
        # 3-Story (`Z = 0.15..12.8 m`) Dark-Granite & Clear-Glass Colonnade Podium (`A04-D` & `WDK_01_facade`!)
        nd.extrude_shapely(pod_poly.buffer(-1.1), 0.15, 12.8, wall_mat=m.blinds[2], top_mat=None)
        for z_pf in (4.35, 8.55):
            nd.extrude_shapely(pod_poly.buffer(0.08), z_pf - 0.18, z_pf + 0.18, wall_mat=mul_mat, top_mat=None)
        nd.extrude_shapely(pod_poly, 0.15, 1.05, wall_mat=m.granite_dark, top_mat=None)
        nd.extrude_shapely(pod_poly, 1.05, 12.6, wall_mat=m.glass_shop, top_mat=m.alu_silver)
        for px in np.linspace(bx0 + 0.4, bx1 - 0.4, 7):
            nd.box((float(px), 9005.1 if is_front else by0, 6.5), (0.62, 0.72, 12.7), mul_mat)

        # Upper Skyscraper Body (`Z = 12.8..h_tw`) with Recessed Mechanical Refuge Floor Bands (`Z = 48.4..52.2m` & `84.0..87.8m`)!
        tw_poly = sbox(bx0, 9006.2, bx1, by1) if is_front else poly
        _extrude_curtain_polygon_tower(nd, tw_poly, 12.8, h_tw, g_mat, mul_mat, sp_mat, m, floor_h=3.95, mull_pitch=2.4, fin_depth=0.34, horizontal_brows=h_brows, seed=sd)
        for z_ref in (48.4, 84.0):
            nd.extrude_shapely(tw_poly.buffer(-0.32, join_style=2), z_ref, z_ref + 3.6, wall_mat=m.charcoal_louver, top_mat=None)
            nd.extrude_shapely(tw_poly.buffer(0.46, join_style=2), z_ref - 0.25, z_ref + 0.15, wall_mat=mul_mat, top_mat=mul_mat)
            nd.extrude_shapely(tw_poly.buffer(0.46, join_style=2), z_ref + 3.55, z_ref + 3.95, wall_mat=mul_mat, top_mat=mul_mat)
        # Projecting major 4-story silver cornice shelves on West Tower C (`WDK_01_facade` & `A04-R` left tower!)
        if oid == "w84729855":
            for z_sh in range(28, int(h_tw) - 6, 16):
                nd.extrude_shapely(tw_poly.buffer(0.55, join_style=2), float(z_sh), float(z_sh) + 0.42, wall_mat=m.alu_bright, top_mat=m.alu_silver)

        # Architectural Rooftop Crown Frame & Corporate Logos (`启迪科技大厦`, `阳光保险`, `启迪控股`)
        cx_t, cy_t = 0.5 * (bx0 + bx1), 9006.2 if is_front else by0
        nd.extrude_shapely(tw_poly.buffer(0.32, join_style=2), h_tw, h_tw + 3.8, wall_mat=mul_mat, top_mat=mul_mat)
        if roof_lbl == "阳光保险":
            nd.cylinder((bx0 + 5.5, cy_t - 0.40, h_tw + 1.9), (bx0 + 5.5, cy_t - 0.62, h_tw + 1.9), 1.38, m.sign_gold, segments=18)
            nd.text_3d("阳光保险", (cx_t + 2.2, cy_t - 0.48, h_tw + 1.9), 2.25, m.sign_white, max_width=18.0, depth=0.18)
        elif "启迪科技大厦" in roof_lbl:
            nd.box((bx0 + 4.2, cy_t - 0.48, h_tw + 1.9), (2.4, 0.16, 2.4), m.sign_red)
            nd.text_3d("TusPark", (cx_t + 1.5, cy_t - 0.48, h_tw + 2.4), 2.10, m.sign_white, max_width=19.0, depth=0.18)
            nd.text_3d("启迪科技大厦", (cx_t + 1.5, cy_t - 0.48, h_tw + 0.7), 1.38, m.sign_gold, max_width=19.0, depth=0.14)
        elif roof_lbl:
            nd.text_3d(roof_lbl, (cx_t, cy_t - 0.45, h_tw + 1.8), 1.85, m.sign_white, max_width=20.0, depth=0.16)

    # High-Level Skybridge linking Rear Towers A & B (`Z = 74..82 m`)
    nd.beam((-11273.5, 9118.0, 76.0), (-11232.0, 9118.0, 76.0), 8.5, 7.6, m.glass_cyan)
    nd.beam((-11273.5, 9118.0, 80.0), (-11232.0, 9118.0, 80.0), 9.0, 0.55, m.alu_bright)

    # 1B. ADJACENT TUSPARK WEST SKYLINE TOWERS (`创新大厦 / 威盛大厦` 54m & `搜狐网络大厦` 76m, `A04-F.png` left!)
    via_poly = sbox(-11378.0, 9006.0, -11330.0, 9048.0)
    nd.extrude_shapely(via_poly, 0.15, 54.0, wall_mat=m.stone_warm, top_mat=m.roof_dark)
    via_sf = nd.child((-11354.0, 9005.9, 0.0), 0.0)
    for fl in range(1, 13):
        for col_v in range(8):
            _pane(via_sf, -19.2 + col_v * 5.5, 0.0, 1.5 + fl * 3.9, 3.6, 2.35, m.glass_slate)
    via_sf.text_3d("VIA 威盛 · 创新大厦", (-8.0, -0.25, 50.5), 1.55, m.traffic_blue, max_width=22.0, depth=0.14)

    sohu_poly = sbox(-11436.0, 9005.0, -11390.0, 9048.0)
    _extrude_curtain_polygon_tower(nd, sohu_poly, 0.15, 76.0, m.glass_slate, m.terracotta_mull, m.res_brick_red, m, floor_h=4.0, mull_pitch=2.8, fin_depth=0.36, seed=308)
    nd.child((-11413.0, 9004.6, 72.8), 0.0).text_3d("搜狐网络大厦 SOHU", (0.0, -0.3, 0.0), 1.95, m.sign_gold, max_width=26.0, depth=0.16)

    # 2. DARK GREY GRANITE ROADSIDE PLINTH, MANICURED EVERGREEN HEDGE, WINTER TREES & CORPORATE DIRECTORY MONUMENTS
    #    Eliminates the protruding bare white triangular ramp wall by recessing the grand steps (`sy0 = 9006.4 .. 9024.5`)
    #    strictly BETWEEN Front Towers C & D (`N >= 9006.2`), and lining the sidewalk setback (`N = 8994..9004`) with
    #    TusPark's real dark-granite plinth, evergreen hedge, deciduous winter trees & metallic corporate directory totems!
    sx0, sx1 = -11270.6, -11233.1
    scx, sw = 0.5 * (sx0 + sx1), sx1 - sx0
    sy0, sy1 = 9006.4, 9024.5
    z_plaza = 4.65
    # Level forecourt granite apron (`N in [8994.5..9006.6], Z = 0.22m`)
    nd.box((scx, 9000.5, 0.11), (sw + 78.0, 12.2, 0.22), m.granite_light)
    # Dark-grey granite roadside planter plinths + manicured dark-green evergreen boxwood hedge (`WDK_01_facade`, `A04-F/R`!)
    for px_a, px_b in ((-11432.0, -11272.5), (-11231.2, -11188.0)):
        ym_a = 8994.2 + (px_a - (-11252.0)) * 0.042
        ym_b = 8994.2 + (px_b - (-11252.0)) * 0.042
        nd.beam((px_a, ym_a, 0.36), (px_b, ym_b, 0.36), 1.45, 0.52, m.granite_dark)
        nd.beam((px_a, ym_a, 0.88), (px_b, ym_b, 0.88), 1.22, 0.66, m.hedge_green)
    # Low granite planter wings flanking the entrance plaza opening (`E in [-11272.5..-11262]` & `[-11241.5..-11231.2]`)
    for wx_a, wx_b in ((-11272.5, -11261.5), (-11242.0, -11231.2)):
        nd.box((0.5 * (wx_a + wx_b), 8996.5, 0.38), (wx_b - wx_a, 1.45, 0.52), m.granite_dark)
        nd.box((0.5 * (wx_a + wx_b), 8996.5, 0.88), (wx_b - wx_a - 0.2, 1.20, 0.62), m.hedge_green)

    # Metallic & Cobalt-Blue Corporate Directory Totem Monuments (`启迪控股 / 搜狐 / 网易 / 谷歌`, `A04-F` & `A04-R`!)
    monuments = [
        (-11338.0, 8994.0, "清华科技园", "VIA · 搜狐 · 网易", m.alu_silver),
        (-11306.5, 8995.5, "TusPark", "启迪科技大厦 C座", m.traffic_blue),
        (-11272.8, 8997.2, "清华科技园", "启迪控股 · 智谱AI", m.traffic_blue),
        (-11230.8, 8998.5, "TusPark", "阳光保险 · 谷歌", m.alu_silver),
    ]
    for mx_m, my_m, mt1, mt2, m_body in monuments:
        mn = nd.child((mx_m, my_m, 0.18), 0.0)
        mn.box((0.0, 0.0, 0.25), (1.85, 0.72, 0.50), m.granite_dark)
        mn.box((0.0, 0.0, 2.35), (1.52, 0.46, 3.80), m_body)
        mn.box((0.0, 0.0, 4.30), (1.62, 0.52, 0.16), m.alu_bright)
        for fy in (0.0, pi):
            mf = mn.child((0.0, 0.0, 0.0), fy)
            mf.text_3d(mt1, (0.0, -0.26, 3.35), 0.30, m.sign_white, max_width=1.35, depth=0.025)
            mf.text_3d(mt2, (0.0, -0.26, 2.35), 0.22, m.sign_gold if m_body == m.traffic_blue else m.steel_dark, max_width=1.35, depth=0.02)

    # Mature winter deciduous & evergreen trees in the TusPark setback lawn (`N ≈ 8999..9003`, leaving central steps open!)
    rng_tp = Random(3405)
    for idx_tt, tx_p in enumerate((-11362.0, -11344.0, -11314.0, -11298.0, -11284.0, -11273.5, -11230.5, -11216.0, -11202.0)):
        ty_p = 8999.5 + (tx_p - (-11252.0)) * 0.036
        winter_street_tree(nd.child((tx_p, ty_p, 0.20)), rng_tp, m.bark, m.twig, scale=1.08, fine_branches=True, lime=m.bark_white)
        if idx_tt in (2, 5, 6):
            evergreen_cypress(nd.child((tx_p + 3.2, ty_p + 2.5, 0.20)), rng_tp, m.bark, (m.pine0, m.pine1), height=6.8, radius=1.35)

    # Recessed Elevated Central Courtyard Terrace (`N in [9024.5..9105], Z = 4.65m`) & Dark-Granite Ceremonial Steps
    nd.box((scx, 9064.0, 0.5 * z_plaza), (sw + 1.0, 79.0, z_plaza), m.granite_dark)
    n_st = 16
    for i in range(n_st):
        ya = sy0 + i * ((sy1 - sy0) / n_st)
        zt = 0.22 + (i + 1) * ((z_plaza - 0.22) / n_st)
        nd.box((scx, 0.5 * (ya + sy1), 0.5 * zt), (sw, sy1 - ya, zt), m.granite_dark)
    # Central 6-tier dark-granite stepped water cascade (`中央叠水台体`, `A04-D` center!)
    for wi in range(6):
        yw = sy0 + 1.2 + wi * 2.8
        zw = 0.65 + wi * 0.68
        nd.box((scx, yw + 1.3, zw), (9.6, 2.8, 0.64), m.granite_dark)
        nd.box((scx, yw + 1.2, zw + 0.34), (8.8, 2.4, 0.06), m.water_cascade)
    # Crisp white balustrade handrails dividing Left / Center / Right flights (`A04-D`!)
    for rx in (-11269.6, -11263.5, -11257.2, -11246.5, -11240.2, -11234.1):
        nd.beam((rx, sy0 + 0.3, 1.05), (rx, sy1, z_plaza + 0.95), 0.09, 0.12, m.white_tree_steel)
        for pk in range(5):
            yp = sy0 + 0.8 + pk * 3.8
            zp = 0.22 + ((yp - sy0) / (sy1 - sy0)) * (z_plaza - 0.22)
            nd.box((rx, yp, zp + 0.48), (0.07, 0.07, 0.96), m.white_tree_steel)

    # Cobalt-blue & white `TusPark` 3D monument sign above water cascade (`A04-D` & `WDK_01_facade`!)
    nd.box((scx, sy1 - 0.4, z_plaza + 0.55), (9.4, 0.45, 1.10), m.traffic_blue)
    nd.text_3d("TusPark  清华科技园", (scx, sy1 - 0.68, z_plaza + 0.58), 0.64, m.sign_white, max_width=8.6, depth=0.06)

    # Multi-Span White Branching Tree-Column Steel & Folded-Glass Canopy (`Z = 4.65..14.4 m`, `A04-D` centerpiece!)
    z_can = 14.4
    for tx_c in (-11260.5, -11251.85, -11243.2):
        for ty_c in (9025.0, 9033.5, 9042.0):
            _white_branching_tree_column(nd, tx_c, ty_c, z_plaza, z_can, 4.4, m)
    ridge_xs = [-11266.0, -11260.5, -11256.2, -11251.85, -11247.5, -11243.2, -11237.7]
    for k in range(len(ridge_xs) - 1):
        xa, xb = ridge_xs[k], ridge_xs[k + 1]
        za = z_can + (0.85 if k % 2 == 1 else 0.0)
        zb = z_can + (0.85 if (k + 1) % 2 == 1 else 0.0)
        nd.quad((xa, 9020.0, za), (xb, 9020.0, zb), (xb, 9047.5, zb), (xa, 9047.5, za), m.glass_station)
        nd.beam((xa, 9020.0, za), (xb, 9020.0, zb), 0.22, 0.26, m.white_tree_steel)
        nd.beam((xa, 9020.0, za), (xa, 9047.5, za), 0.18, 0.22, m.white_tree_steel)


# ============================================================================
# NODE E: CHENGFU RD WUDAOKOU LINE 13 FULL-SPAN 3-ARCH WAVY STATION, U-CENTER & BHG MALL
# ============================================================================

def build_node_e_wudaokou_station_and_malls(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    """Builds full-span Line 13 Wudaokou 3-Arch Wavy Viaduct Station (`w72591068`), Portal Gantries, U-CENTER & BHG Mall."""
    ne = ir.batch("node_e_wudaokou_station_ucenter_bhg", category="core")

    # ------------------------------------------------------------------
    # E1. LINE 13 WUDAOKOU FULL-SPAN CROSS-STREET VIADUCT & 3-ARCH UNDULATING SILVER WAVE ROOF
    #     Exact OSM footprint `w72591068`: `E in [-10671.5..-10650.5], N in [8936.0..9066.0]`!
    #     Chengfu Rd underpass opening centered at `N = 9001.0` (`clear span N in [8984.5..9017.5]`)!
    # ------------------------------------------------------------------
    wx0, wx1 = -10671.5, -10650.5
    wcx = 0.5 * (wx0 + wx1)
    wy0, wy1 = 8940.0, 9062.0

    # Smooth 3-Arch C1 Hermite wave profile: South Arch (8961) -> South Valley (8982.8) -> Central Road Crest (9001.0) -> North Valley (9019.2) -> North Arch (9041)
    wave_ctrl = [
        (8940.0, 11.45),
        (8961.0, 13.95),
        (8982.8, 11.35),
        (9001.0, 14.85),
        (9019.2, 11.35),
        (9041.0, 13.95),
        (9062.0, 11.45),
    ]
    def _wdk_wave_z(yv: float) -> float:
        if yv <= wave_ctrl[0][0]:
            return wave_ctrl[0][1]
        if yv >= wave_ctrl[-1][0]:
            return wave_ctrl[-1][1]
        for (ya, za), (yb, zb) in zip(wave_ctrl, wave_ctrl[1:]):
            if yv <= yb:
                t = (yv - ya) / (yb - ya)
                return za + (zb - za) * (t * t * (3.0 - 2.0 * t))
        return wave_ctrl[-1][1]

    # 1) Pale Silver-Grey Steel-Concrete Box Girder (`Z = 4.92..6.55 m`)
    ne.box((wcx, 0.5 * (wy0 + wy1), 5.74), (wx1 - wx0, wy1 - wy0, 1.62), m.alu_silver)
    ne.box((wcx, 0.5 * (wy0 + wy1), 6.56), (wx1 - wx0 + 0.3, wy1 - wy0 + 0.2, 0.12), m.alu_bright)
    ne.box((wcx, 0.5 * (wy0 + wy1), 4.90), (wx1 - wx0 - 0.3, wy1 - wy0, 0.08), m.steel_dark)
    for y_rib in np.linspace(wy0 + 2.0, wy1 - 2.0, 26):
        ne.box((wcx, float(y_rib), 4.84), (wx1 - wx0 - 0.4, 0.22, 0.12), m.steel_dark)
        for xf_s in (wx0 - 0.02, wx1 + 0.02):
            ne.box((xf_s, float(y_rib), 5.74), (0.05, 0.06, 1.56), m.steel_dark)

    # Portal Concrete Piers (`N = 8983.2` & `N = 9018.8`, leaving `34.2m` Chengfu Rd 100% unobstructed!) with Black-Yellow Hazard Bases!
    for yp, has_haz in ((8956.0, False), (8970.0, False), (8983.2, True), (9018.8, True), (9032.0, False), (9046.0, False)):
        ne.box((wcx, yp, 4.64), (wx1 - wx0 - 1.2, 1.45, 0.52), m.pier_conc)
        for xp in (wx0 + 2.1, wx1 - 2.1):
            ne.box((xp, yp, 2.20), (1.85, 1.32, 4.40), m.pier_conc)
            if has_haz:
                for hz_i in range(6):
                    ne.box((xp, yp, 0.22 + hz_i * 0.26), (1.92, 1.38, 0.25), m.haz_yellow if hz_i % 2 == 0 else m.haz_black)

    # West (`E = -10671.6`) & East (`E = -10650.4`) Girder Fascia Plaques:
    #   Symmetric Twin Beijing Subway Circular `[B] 地铁五道口站 13` Emblem Signs flanking the collision portal (`A05-D` & `A05-F` 1:1!)
    ne.box((wcx, 0.5 * (wy0 + wy1), 5.02), (wx1 - wx0 + 0.14, wy1 - wy0, 0.18), m.girder_yellow)
    for xf, fyaw, sgn_n in ((wx0 - 0.08, -pi * 0.5, 1.0), (wx1 + 0.08, pi * 0.5, -1.0)):
        for y_em in (9009.4, 8992.6):
            ne.box((xf, y_em, 5.82), (0.08, 3.50, 0.76), m.sign_navy)
            # Crisp white circular Beijing Subway `[B]` ring emblem + yellow `13` line stripe!
            y_logo = y_em + sgn_n * 1.18
            ne.cylinder((xf, y_logo, 5.82), (xf - sgn_n * 0.06, y_logo, 5.82), 0.36, m.sign_white, segments=16)
            ne.cylinder((xf - sgn_n * 0.04, y_logo, 5.82), (xf - sgn_n * 0.08, y_logo, 5.82), 0.24, m.sign_navy, segments=16)
            ne.box((xf - sgn_n * 0.05, y_logo, 5.82), (0.05, 0.22, 0.32), m.sign_white)
            ne.text_3d("五道口站", (xf - sgn_n * 0.06, y_em - sgn_n * 0.12, 5.86), 0.28, m.sign_white, local_yaw=fyaw, max_width=1.75, depth=0.025)
            ne.box((xf - sgn_n * 0.03, y_em - sgn_n * 1.42, 5.82), (0.07, 0.42, 0.72), m.girder_yellow_hi)
            ne.text_3d("13", (xf - sgn_n * 0.07, y_em - sgn_n * 1.42, 5.82), 0.22, m.sign_navy, local_yaw=fyaw, max_width=0.34, depth=0.02)

    # 2) Full-Height Clear-Glass Station Gallery (`Z = 6.55 .. wave(y)`), Interior Cylindrical Columns, PSDs & Line 13 Train!
    for x_psd in (wx0 + 4.2, wx1 - 4.2):
        ne.box((x_psd, 0.5 * (wy0 + wy1), 7.45), (0.14, wy1 - wy0 - 4.0, 1.50), m.stone_white)
    for y_ic in np.linspace(wy0 + 5.0, wy1 - 5.0, 15):
        for x_ic in (wx0 + 1.4, wx1 - 1.4):
            ne.cylinder((x_ic, float(y_ic), 6.55), (x_ic, float(y_ic), _wdk_wave_z(float(y_ic))), 0.22, m.alu_bright, segments=10)
    # Stopped silver-and-yellow Line 13 metro train visible through the arched roadway windows!
    ne.box((wcx - 1.8, 8996.0, 8.25), (2.75, 58.0, 2.50), m.alu_silver)
    ne.box((wcx - 1.8, 8996.0, 7.75), (2.82, 57.8, 0.28), m.girder_yellow_hi)

    n_gbays = 22
    ys_g = np.linspace(wy0, wy1, n_gbays + 1)
    for bi in range(n_gbays):
        ya, yb = float(ys_g[bi]), float(ys_g[bi + 1])
        za, zb = _wdk_wave_z(ya) + 0.25, _wdk_wave_z(yb) + 0.25
        ym = 0.5 * (ya + yb)
        for xg in (wx0 + 0.22, wx1 - 0.22):
            ne.quad((xg, ya + 0.10, 6.58), (xg, yb - 0.10, 6.58), (xg, yb - 0.10, zb), (xg, ya + 0.10, za), m.glass_station)
            # Inner sub-mullion (`双分格玻璃幕墙模数` verified in `A05-D`!)
            zm = 0.5 * (za + zb)
            ne.box((xg, ym, 0.5 * (6.58 + zm)), (0.08, 0.07, zm - 6.58), m.alu_silver)
            for z_tr in (8.65, 10.80):
                if z_tr < min(za, zb) - 0.3:
                    ne.box((xg, ym, z_tr), (0.12, yb - ya, 0.09), m.steel_dark)
            ne.box((xg, ya, 0.5 * (6.58 + za)), (0.28, 0.24, za - 6.52), m.steel_dark)

    # 3) Doubly-Curved 3-Arch Undulating Silver-Aluminum Wave Roof Canopy (`E in [-10673.2..-10648.8], N in [8939..9063]`)
    rx_w0, rx_w1 = wx0 - 1.65, wx1 + 1.65
    nx_r, ny_r = 10, 56
    xs_r = np.linspace(rx_w0, rx_w1, nx_r + 1)
    ys_r = np.linspace(wy0 - 1.0, wy1 + 1.0, ny_r + 1)
    thick_r = 0.52
    stride_r = ny_r + 1
    ng_r = (nx_r + 1) * (ny_r + 1)
    verts_r = []
    for layer in (0, 1):
        dz = thick_r if layer == 1 else 0.0
        for xv in xs_r:
            u_x = (xv - wcx) / (0.5 * (rx_w1 - rx_w0))
            z_ax = 0.48 * (1.0 - u_x * u_x)
            for yv in ys_r:
                verts_r.append((float(xv), float(yv), _wdk_wave_z(float(yv)) + z_ax + dz))

    def _ridx(ly: int, ix: int, iy: int) -> int:
        return ly * ng_r + ix * stride_r + iy

    faces_r, mats_r = [], []
    for ix in range(nx_r):
        for iy in range(ny_r):
            faces_r.append((_ridx(1, ix, iy), _ridx(1, ix + 1, iy), _ridx(1, ix + 1, iy + 1), _ridx(1, ix, iy + 1)))
            mats_r.append(m.alu_bright)
            faces_r.append((_ridx(0, ix, iy), _ridx(0, ix, iy + 1), _ridx(0, ix + 1, iy + 1), _ridx(0, ix + 1, iy)))
            mats_r.append(m.alu_mid)
    for iy in range(ny_r):
        faces_r.append((_ridx(0, 0, iy), _ridx(1, 0, iy), _ridx(1, 0, iy + 1), _ridx(0, 0, iy + 1)))
        mats_r.append(m.alu_bright)
        faces_r.append((_ridx(0, nx_r, iy), _ridx(0, nx_r, iy + 1), _ridx(1, nx_r, iy + 1), _ridx(1, nx_r, iy)))
        mats_r.append(m.alu_bright)
    ne.mesh(verts_r, faces_r, mats_r, smooth=True)
    # Rhythmic dark vertical panel-joint seams along both curved wave arch fascias (`A05-D.png` & `A05-F.png`!)
    for y_j in np.arange(wy0, wy1 + 0.1, 1.85):
        zj = _wdk_wave_z(float(y_j))
        for x_f in (rx_w0 - 0.02, rx_w1 + 0.02):
            ne.box((x_f, float(y_j), zj + 0.26), (0.06, 0.05, thick_r + 0.06), m.steel_dark)

    # 4) Ground-Level Pale-Grey Stone & Glass South Concourse (`Exit B`, `N in [8940..8981.5]`) & North Concourse (`Exit A`, `N in [9020.5..9061]`)
    for cy_c, clen, exit_lbl in ((8960.8, 41.0, "五道口站  B口"), (9040.8, 40.0, "五道口站  A口")):
        ne.box((wcx, cy_c, 2.50), (wx1 - wx0 + 2.4, clen, 4.80), m.stone_white)
        ne.box((wcx, cy_c, 4.92), (wx1 - wx0 + 3.2, clen + 0.6, 0.28), m.steel_dark)
        ne.box((wx0 - 1.25, cy_c, 2.10), (0.12, clen - 6.0, 3.60), m.glass_shop)
        ne.box((wx1 + 1.25, cy_c, 2.10), (0.12, clen - 6.0, 3.60), m.glass_shop)
        ne.text_3d(exit_lbl, (wx0 - 1.65, cy_c + (14.0 if cy_c < 9000 else -14.0), 4.92), 0.30, m.sign_white, local_yaw=-pi * 0.5, depth=0.03)

    # 5) FREESTANDING BLACK-AND-YELLOW DIAGONAL-STRIPED STEEL COLLISION-PROTECTION HEIGHT-LIMIT PORTAL GANTRIES!
    #    - West Portal Gantry at `E = -10677.5` (`A05-F` & `A05-D`!)
    #    - East Portal A-Frame Gantry at `E = -10641.8` (`A05-WD-F` foreground with inclined A-frame legs!)
    for gx_lim, is_aframe in ((-10677.5, False), (-10641.8, True)):
        gy0, gy1 = 8986.2, 9015.8
        n_st_b = 34
        dy_b = (gy1 - gy0) / n_st_b
        for si in range(n_st_b):
            ym_s = gy0 + (si + 0.5) * dy_b
            ne.box((gx_lim, ym_s, 4.88), (0.52, dy_b + 0.01, 0.48), m.haz_yellow if si % 2 == 0 else m.haz_black)
        for y_leg in (gy0 + 0.25, gy1 - 0.25):
            if is_aframe:
                for s_leg in (-1.25, 1.25):
                    for hz_k in range(10):
                        t0, t1 = hz_k / 10.0, (hz_k + 1) / 10.0
                        ne.beam((gx_lim + s_leg * (1.0 - t0), y_leg, 4.75 * t0),
                                (gx_lim + s_leg * (1.0 - t1), y_leg, 4.75 * t1),
                                0.34, 0.34, m.haz_yellow if hz_k % 2 == 0 else m.haz_black)
            else:
                for hz_k in range(10):
                    ne.box((gx_lim, y_leg, 0.24 + hz_k * 0.46), (0.42, 0.42, 0.45), m.haz_yellow if hz_k % 2 == 0 else m.haz_black)

    # 6) SE Cantilevered L-Shaped Traffic Signal Mast (`↑ 成府路 CHENGFU Rd` overlapping U-CENTER NW corner in `A05-F` & `A05-D`!)
    sig_m = ne.child((-10708.5, 8988.2, 0.15), -pi * 0.5)  # faces West toward A05-F!
    sig_m.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.85), 0.18, m.alu_bright, segments=10)
    sig_m.beam((0.0, 0.0, 6.35), (-8.8, 0.0, 6.35), 0.16, 0.16, m.alu_bright)
    sig_m.box((-3.8, -0.14, 6.35), (2.8, 0.10, 0.85), m.traffic_blue)
    sig_m.text_3d("成府路", (-3.8, -0.22, 6.45), 0.32, m.sign_white, max_width=2.4, depth=0.03)
    sig_m.box((-6.8, -0.16, 6.35), (0.46, 0.22, 1.25), m.haz_black)
    sig_m.cylinder((-6.8, -0.26, 6.72), (-6.8, -0.30, 6.72), 0.13, m.sig_red, segments=10)
    sig_m.cylinder((-6.8, -0.26, 5.98), (-6.8, -0.30, 5.98), 0.13, m.sig_green, segments=10)

    # 7) NW 42m Galvanized Steel Lattice Telecom Mast on exact OSM base `w953235184` (`(-10711.7, 9024.9)`, `WDK_01_axis` & `A05-R` left!)
    tx_m, ty_m = -10711.7, 9024.9
    for tier in range(10):
        za, zb = tier * 4.2, (tier + 1) * 4.2
        ra, rb = 1.95 - tier * 0.14, 1.95 - (tier + 1) * 0.14
        pts_a = [(tx_m + sx * ra, ty_m + sy * ra, za) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        pts_b = [(tx_m + sx * rb, ty_m + sy * rb, zb) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            kn = (k + 1) % 4
            ne.beam(pts_a[k], pts_b[k], 0.11, 0.11, m.alu_silver)
            ne.beam(pts_b[k], pts_b[kn], 0.08, 0.08, m.alu_silver)
            ne.beam(pts_a[k], pts_b[kn], 0.06, 0.06, m.alu_mid)

    # ------------------------------------------------------------------
    # E2. U-CENTER (`优盛大厦`, `E in [-10708..-10676], N in [8925..8981]`, `38m`) + SE `便民警务站` POLICE KIOSK (`w953235185`)
    # ------------------------------------------------------------------
    # 1) SE Corner `便民警务站` Police Kiosk at `(-10714.0, 8972.0)` (`WDK_01_axis` right-center!)
    pk = ne.child((-10714.0, 8972.0, 0.15), -0.30)
    pk.box((0.0, 0.0, 1.55), (5.6, 3.6, 3.10), m.sign_navy)
    _pane(pk.child((0.0, 1.82, 0.0), pi), 0.0, 0.0, 0.85, 4.8, 1.75, m.glass_shop)
    pk.box((0.0, 0.0, 3.12), (6.2, 4.2, 0.52), m.sign_navy)
    pk.box((0.0, 0.0, 2.86), (6.24, 4.24, 0.10), m.sign_red)
    pk.text_3d("便民警务站", (0.0, 2.14, 3.12), 0.34, m.sign_white, local_yaw=pi, max_width=4.4, depth=0.03)

    # 2) U-CENTER (`优盛大厦`) 2F Stone/Glass Podium + 9F Bronze-Charcoal 3-Bay Grid Tower + Open Rectangular-Frame Crown (`WDK_01_axis` & `A05-F`!)
    uc_pod = sbox(-10709.0, 8926.0, -10676.0, 8979.0)
    ne.extrude_shapely(uc_pod, 0.15, 9.2, wall_mat=m.granite_light, top_mat=m.roof_dark)
    _storefront_strip(
        ne.child((-10709.1, 8952.5, 0.0), -pi * 0.5), 48.0, 0.15, 4.6,
        [("优盛时尚汇", m.sign_navy, m.sign_white), ("星巴克咖啡", m.uc_bronze, m.sign_gold), ("华为体验店", m.steel_dark, m.sign_white),
         ("瑞幸咖啡", m.sign_navy, m.sign_white), ("麦当劳餐厅", m.sign_red, m.sign_gold), ("PAGEONE 书店", m.steel_dark, m.sign_white)],
        m,
    )
    uc_tw = sbox(-10701.5, 8932.0, -10676.5, 8977.5)
    _extrude_curtain_polygon_tower(ne, uc_tw, 9.2, 36.8, m.glass_sapphire, m.uc_bronze, m.uc_bronze, m, floor_h=3.05, mull_pitch=2.5, fin_depth=0.32, seed=405)
    # Signature Open Rectangular-Frame Parapet Crown (`镂空方框顶冠`, `Z = 36.8..39.4 m`) + `U-CENTER 优盛大厦` + Vertical White Billboard!
    uc_w = ne.child((-10701.6, 8954.8, 0.0), -pi * 0.5)
    uc_w.box((-15.0, -0.10, 38.1), (13.5, 0.36, 2.6), m.uc_bronze)
    uc_w.text_3d("U-CENTER", (-15.0, -0.32, 38.7), 0.72, m.sign_white, max_width=10.5, depth=0.06)
    uc_w.text_3d("优盛大厦", (-15.0, -0.32, 37.5), 0.74, m.sign_white, max_width=9.8, depth=0.06)
    for bc in (0.0, 15.0):
        uc_w.box((bc, -0.10, 39.25), (13.2, 0.38, 0.34), m.uc_bronze)
        for ps in (-6.3, 0.0, 6.3):
            uc_w.box((bc + ps, -0.10, 38.1), (0.48, 0.38, 2.5), m.uc_bronze)
    # Tall white-framed vertical fashion billboards on U-CENTER West-NW & North corners (`WDK_01_axis` & `A05-F` upper-right!)
    uc_wb = ne.child((-10701.7, 8971.2, 0.0), -pi * 0.5)
    uc_wb.box((0.0, -0.25, 23.2), (9.4, 0.22, 15.8), m.stone_white)
    uc_wb.box((0.0, -0.40, 23.2), (8.5, 0.06, 14.6), m.poster_warm)
    uc_wb.text_3d("U-CENTER", (0.0, -0.46, 28.4), 0.96, m.steel_dark, max_width=7.6, depth=0.05)
    uc_wb.text_3d("华联五道口时尚中心", (0.0, -0.46, 17.8), 0.68, m.sign_red, max_width=7.6, depth=0.04)
    uc_n = ne.child((-10694.5, 8977.6, 0.0), pi)
    uc_n.box((0.0, -0.25, 23.2), (9.2, 0.20, 15.5), m.stone_white)
    uc_n.box((0.0, -0.38, 23.2), (8.3, 0.06, 14.4), m.poster_cool)
    uc_n.text_3d("U-CENTER 优盛", (0.0, -0.42, 28.2), 0.88, m.steel_dark, max_width=7.4, depth=0.05)

    # BHG Wudaokou NW Glazed Atrium & Art Hoarding (`A05-WD-F.png` left!) + 14F Residential Backdrop (`A05-WD-F` upper-left!)
    bhg_nw_atrium = sbox(-10638.0, 8966.0, -10592.0, 8983.5)
    _extrude_curtain_polygon_tower(ne, bhg_nw_atrium, 0.15, 16.5, m.glass_station, m.alu_bright, m.alu_silver, m, floor_h=5.2, mull_pitch=3.2, seed=407)
    ne.beam((-10636.0, 8985.5, 1.55), (-10606.0, 8986.5, 1.55), 0.24, 2.80, m.stone_white)
    ne.child((-10621.0, 8986.2, 1.65), pi).text_3d("WUDAOKOU  华联五道口", (0.0, -0.20, 0.0), 0.78, m.bhg_orange, max_width=24.0, depth=0.05)
    wdk_sw_back = sbox(-10706.0, 8884.0, -10672.0, 8916.0)
    ne.extrude_shapely(wdk_sw_back, 0.15, 48.0, wall_mat=m.res_pink, top_mat=m.roof_dark)

    # Wudaokou Sidewalk Pedestrians, Cyclists & Shared-Bike Racks (strictly >8m from all camera eyes!)
    t_pal = traffic_palette(ir, prefix="WDK_LIFE_")
    t_pal["yellow_bike"] = ir.mat("五道口·美团单车黄", "#efb822", "paint", rough=0.28, metal=0.15)
    t_pal["cyan_bike"] = ir.mat("五道口·青桔单车青", "#1fa69a", "paint", rough=0.28, metal=0.15)
    t_pal["blue_bike"] = ir.mat("五道口·哈啰单车蓝", "#1d78d8", "paint", rough=0.28, metal=0.15)
    for bi_w, bx_w in enumerate(np.arange(-10712.0, -10694.0, 1.15)):
        shared_cycle(ne.child((float(bx_w), 8984.8, 0.15), 0.2), t_pal, t_pal["yellow_bike" if bi_w % 2 == 0 else "cyan_bike"])
    for bi_w2, bx_w2 in enumerate(np.arange(-10634.0, -10618.0, 1.15)):
        shared_cycle(ne.child((float(bx_w2), 9019.2, 0.15), -0.3), t_pal, t_pal["blue_bike" if bi_w2 % 2 == 0 else "yellow_bike"])
    ped_spots = [
        (-10742.0, 9007.8, 0.15, 1.4, "ink", "denim", 0),
        (-10739.8, 9008.4, 0.15, 1.2, "clay", "ink", 1),
        (-10736.5, 9009.2, 0.15, -1.5, "sage", "denim", 2),
        (-10712.0, 8982.5, 0.15, 0.4, "cotton", "ink", 3),
        (-10682.0, 8985.2, 0.15, 0.0, "olive", "denim", 4),
        (-10622.0, 9018.5, 0.15, 3.0, "clay", "ink", 1),
    ]
    for px_p, py_p, pz_p, pyaw, coat_k, tr_k, pidx in ped_spots:
        street_pedestrian(ne.child((px_p, py_p, pz_p), pyaw), t_pal, t_pal[coat_k], t_pal[tr_k], index=pidx, winter=True)

    # ------------------------------------------------------------------
    # E3. WUDAOKOU SHOPPING CENTER / BHG MALL (`w33457828`), NW CHENGFU RETAIL (`w1149696623`, `A05-R` left!)
    #     & NE INTERNATIONAL FOOD PLAZA (`国际食尚苑` `w239265520`/`w1004693607`, `A05-WD-F` right!)
    # ------------------------------------------------------------------
    # 1) NW Chengfu Rd 5F Glass & White Commercial Block with Red/Dark Continuous 3D Dining/Nut Storefronts (`w1149696623`, `A05-R` left foreground!)
    if "w1149696623" in osm_polys:
        nw_ret = osm_polys["w1149696623"]
        _extrude_curtain_polygon_tower(ne, nw_ret, 0.15, 21.5, m.glass_ice, m.stone_white, m.stone_white, m, floor_h=4.1, mull_pitch=3.0, horizontal_brows=True, seed=410)
        _storefront_strip(
            ne.child((-10826.0, 9012.2, 0.0), 0.0), 54.0, 0.15, 4.6,
            [("薛记炒货 · 干果栗子", m.sign_red, m.sign_white), ("紫光园北京菜", m.steel_dark, m.sign_gold), ("霸王茶姬 CHAGEE", m.sign_red, m.sign_white),
             ("张亮麻辣烫", m.bhg_orange, m.sign_white), ("好利来 Holiland", m.traffic_blue, m.sign_white), ("蜜雪冰城", m.sign_red, m.sign_white)],
            m,
        )

    # 2) SW Chengfu Rd `中国移动 5G` & Restaurant 3D Storefront Podium + Overhead Blue Directional Sign (`A05-R` right foreground!)
    _storefront_strip(
        ne.child((-10786.0, 8978.2, 0.0), pi), 72.0, 0.15, 4.6,
        [("华清嘉园餐饮", m.sign_red, m.sign_gold), ("兰州牛肉拉面", m.steel_dark, m.sign_white), ("中国移动  5G", m.cmcc_blue, m.sign_white),
         ("同仁堂大药房", m.sign_red, m.sign_gold), ("便利蜂 24h", m.bhg_orange, m.sign_white), ("肯德基 KFC", m.sign_red, m.sign_white)],
        m,
    )
    # Large Blue Overhead Municipal Road Guide Sign (`成府路 / 荷清路 / 中关村东路`) at `(-10772.0, 8986.5)` (`A05-R` right-center!)
    gs_wdk = ne.child((-10772.0, 8984.5, 0.15), -pi * 0.5)
    gs_wdk.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.2), 0.16, m.alu_silver, segments=10)
    gs_wdk.box((-2.2, -0.10, 4.85), (4.2, 0.12, 2.55), m.traffic_blue)
    gs_wdk.text_3d("成府路   学院路", (-2.2, -0.18, 5.55), 0.36, m.sign_white, max_width=3.8, depth=0.03)
    gs_wdk.text_3d("荷清路   中关村东路", (-2.2, -0.18, 4.35), 0.30, m.sign_white, max_width=3.8, depth=0.03)

    # 3) Wudaokou Shopping Center / BHG Mall (`五道口购物中心·华联 BHG`, `w33457828`, `E in [-10563..-10502], N in [8830..8982]`)
    if "w33457828" in osm_polys:
        bhg_poly = osm_polys["w33457828"].union(sbox(-10563.0, 8945.0, -10502.0, 8982.5)).simplify(0.25)
        ne.extrude_shapely(bhg_poly, 0.15, 28.5, wall_mat=m.stone_warm, top_mat=m.roof_dark)
        bhg_nf = ne.child((-10532.5, 8982.6, 0.0), pi)
        _storefront_strip(
            bhg_nf, 58.0, 0.15, 4.8,
            [("BHG 北京华联", m.bhg_orange, m.sign_white), ("优衣库 UNIQLO", m.sign_red, m.sign_white), ("海底捞火锅", m.sign_red, m.sign_gold),
             ("喜茶 HEYTEA", m.stone_white, m.steel_dark), ("西贝莜面村", m.sign_red, m.sign_white), ("无印良品 MUJI", m.uc_bronze, m.sign_white)],
            m,
        )
        for k in range(5):
            bhg_nf.box((-21.0 + k * 10.5, -0.22, 16.5), (8.2, 0.16, 9.8), m.poster_warm if k % 2 == 0 else m.poster_rose)
        bhg_nf.text_3d("BHG 华联五道口购物中心", (0.0, -0.35, 25.4), 1.45, m.bhg_orange, max_width=42.0, depth=0.14)

    # 4) NE International Food Plaza (`国际食尚苑` `w239265520` / `w1004693607`, `A05-WD-F` right foreground!)
    for oid_ne in ("w239265520", "w1004693607"):
        if oid_ne in osm_polys:
            ne.extrude_shapely(osm_polys[oid_ne], 0.15, 24.0, wall_mat=m.stone_warm, top_mat=m.roof_dark)
    _storefront_strip(
        ne.child((-10588.0, 9024.5, 0.0), 0.0), 56.0, 0.15, 4.6,
        [("老北京早点 · 食尚苑", m.sign_red, m.sign_gold), ("韩式烤肉料理", m.uc_bronze, m.sign_white), ("茶百道 ChaPanda", m.traffic_blue, m.sign_white),
         ("肯德基甜品站", m.sign_red, m.sign_white), ("五道口美食广场", m.bhg_orange, m.sign_white), ("罗森便利 LAWSON", m.cmcc_blue, m.sign_white)],
        m,
    )


def build_all_zgc_landmarks(ir: Any) -> Dict[str, int]:
    m = make_zgc_landmark_palette(ir)
    needed_ids = [
        "w160352114", "w121778760", "w121778761", "r3227116", "w638618719", "w270313336",
        "w476896160", "w1192602446", "w532520098",
        "w239268547", "w239268555", "w239268563", "w978626940",
        "w84729855", "w207890265", "w207890263", "w207890269",
        "w1149696623", "w33457828", "w239265520", "w1004693607",
    ]
    osm_polys = _load_osm_polygons(needed_ids)

    build_node_a_zhongguancun_and_danleng(ir, m, osm_polys)
    build_node_b_north4ring_and_ideal_plaza(ir, m, osm_polys)
    build_node_c_zhichun_viaduct_and_residential(ir, m)
    build_node_d_tuspark_four_towers(ir, m, osm_polys)
    build_node_e_wudaokou_station_and_malls(ir, m, osm_polys)

    lm_faces = sum(buf.num_faces for buf in ir.buffers)
    return {"landmark_batches": len(ir.buffers), "landmark_faces": lm_faces, "osm_hero_loaded": len(osm_polys)}
