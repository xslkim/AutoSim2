"""Layer 2 of Greater Shangdi — Qinghe HSR Tech Hub (`BeijingShangdi`) 5-Layer Reconstruction:
Bespoke 1:1 Streetview-Calibrated Hero Landmarks, Rail/Transit Hubs & Cable-Stayed Bridge (`landmarks_shangdi.py`).

All geometry is authored directly in global Guomao ENU meters (`origin_wgs84 = [39.9105, 116.4565]`),
eliminating every legacy 1km tile seam (`X=-13000`, `Y=14000`, `Y=15000`) and using Non-Nanite
translucent `curtain_glass` / `clear_glass` / `storefront_glass` backed 0.35-0.50m behind by
multi-tone daytime interior office blinds & concrete floor slabs (zero hollow or black cores!).

Covers all 5 Hero Nodes:
  - Node 1 (`shangdi-info`): Shichuang Mansion (`实创大厦` 10F curved terracotta ribbon-glass tower,
            white 1F pilotis columns, twin cylindrical glass drums, 2F white `S 实创` entrance podium,
            marquee canopy, stele & barrier), Jinrong Kemao Mansion (`金融科贸大厦` + `中国银行` 1F arcade),
            Chuangye Mansion (`创业大厦` white portal + twin satellite dishes), NW 3rd St Portal Building,
            NE 3rd St ZGC Chuangye cylindrical-crown building & SE 3rd St 12F Xinxi Mansion (`信息大厦`).
  - Node 2 (`shangdi-five`): Gaoli 2000 (`高立二千` 5F ochre-stone & chamfered SW glass corner with white
            rooftop pergola trellis + `SD_detail_02` scissor gate, guardhouse, parcel boxes & boom),
            Haohai Mansion (`昊海大厦`), 5th St NE Cylindrical Rotunda (`海淀留学人员发展园`) + telecom mast,
            4th St Shangdi Innovation Mansion (`上地创新大厦` + unbroken green-mesh low wall) & South Tech
            Complex (`上地科技综合楼` + white monument), and 6th St Glass Corner Trio (`弘源首著大厦`,
            `上地研华科技大厦`, `自主创新大厦`).
  - Node 3 (`shangdi-ten`): Huihuang International Plaza (`辉煌国际广场` stepped 20F dark-granite &
            vertical-pilaster glass high-rise cluster + 3-4F U-shaped commercial podium, skybridges,
            `SD_detail_03` stone reveal seams & 3D branded storefronts, monument wall & 3 flagpoles,
            south vaulted blue bike shelter), and Shangdi 9th St T-Junction (`融科融智` + unbroken south
            fence, `数码科技广场` SE overhanging corner, `京蒙高科` dark podium + 9F tower).
  - Node 4 (`shangdi-hub`): Beijing Qinghe HSR Station (`清河站` 202m sweeping cantilevered wing roof with
            warm golden-wood aluminum soffit, 8 giant inclined white/silver V-columns, horizontal-louver
            glazed concourse, crimson `清河站` crest, deep ground-floor glazed entrance hall), West Square
            `清河站` stele, G7 Jingxin Viaduct with amber acoustic barriers & central underpass portal,
            separated curved drop-off viaduct ramps, transparent clear-glass shelters, and North Qinghe
            Transit Hub (`清河交通枢纽` white modular building, glass elevator & ramp, L-turned channel wall).
  - Node 5 (`shangdi`): Metro Line 13 Shangdi Station (`上地站` 2F silver-grey aluminum hall, north 2F
            glazed concourse with `[B] 地铁上地站` fascia, south horizontal clerestory window band, 2-tier
            double-deck steel bicycle parking shed, Exit A black-steel arched skylight canopy), 43.8m
            white telecom monopole, G7 Jingxin Expressway White A-Frame Cable-Stayed Bridge (`京新高速斜拉桥`
            58m pylon + 14 pairs of fan stay cables), and Shangdi Jiayuan (`上地佳园`) 3D retail frontage.
"""

from __future__ import annotations

import math
from math import asin, cos, hypot, pi, radians, sin, tau
from random import Random
import sqlite3
from types import SimpleNamespace
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.storefront import display as storefront_display

from .bev_plan import OSM_SQLITE


def make_shangdi_landmark_palette(ir: Any) -> SimpleNamespace:
    def m(name: str, col: str, kind: str = "plain", rough: float = 0.54, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.4) -> int:
        return ir.mat(name, col, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    return SimpleNamespace(
        # Non-Nanite Translucent Architectural & Storefront Glasses (`mesh_exporter.py` PBR V2 compatible)
        glass_sky=m("上地·冰蓝高透幕墙_curtain_glass", "#5c84a2", "curtain_glass", rough=0.06, metal=0.42),
        glass_mint=m("上地·青绿科技幕墙_curtain_glass", "#527973", "curtain_glass", rough=0.07, metal=0.40),
        glass_sapphire=m("上地·深蓝灰办公幕墙_curtain_glass", "#3f5b73", "curtain_glass", rough=0.07, metal=0.42),
        glass_charcoal=m("上地·辉煌深炭蓝幕墙_curtain_glass", "#34495a", "curtain_glass", rough=0.08, metal=0.40),
        glass_teal=m("上地·高立墨青转角幕墙_curtain_glass", "#2f4e4c", "curtain_glass", rough=0.07, metal=0.38),
        glass_hsr=m("清河站·站厅高透幕墙_curtain_glass", "#466278", "curtain_glass", rough=0.07, metal=0.38),
        glass_clear=m("枢纽·直梯候车亭超白清玻_clear_glass", "#8cb0be", "clear_glass", rough=0.05, metal=0.08),
        glass_shop=m("上地·首层商业橱窗清玻_storefront_glass", "#94b5bf", "storefront_glass", rough=0.04, metal=0.06),
        glass_amber=m("桥梁·G7琥珀透光声屏障_clear_glass", "#d8b44c", "clear_glass", rough=0.14, metal=0.10),
        glass_shed_blue=m("上地·十街蓝透单车拱棚_clear_glass", "#3b7192", "clear_glass", rough=0.14, metal=0.12),
        # Daytime Multi-Tone Interior Office Blinds & Floor Slabs (0.38-0.48m behind glass — zero black voids!)
        blinds=[
            m("室内·日间百叶浅暖白_plaster", "#cfd3d6", "plaster", rough=0.72),
            m("室内·日间百叶米灰_plaster", "#d5cec0", "plaster", rough=0.74),
            m("室内·日间办公中蓝灰_plaster", "#8595a4", "plaster", rough=0.70),
            m("室内·日间办公暖浅褐_plaster", "#bfb4a3", "plaster", rough=0.75),
        ],
        floor_slab=m("室内·混凝土层间楼板_concrete", "#727a82", "concrete", rough=0.74, tile_m=2.8),
        lobby_warm=m("室内·大堂商业暖白发光顶", "#ffefd0", "plain", rough=0.22, emit=2.6),
        concourse_glow=m("清河站·站厅暖光藻井", "#fcf2dc", "plain", rough=0.24, emit=1.5),
        lobby_wall=m("室内·商业浅米内墙_stone", "#dfd5c3", "stone", rough=0.54, tile_m=2.0),
        wood_counter=m("室内·实木展台货架_plaster", "#7c5e44", "plaster", rough=0.62),
        # Architectural Stones, Terracotta, Bricks & Concrete
        terra_shichuang=m("实创·红褐陶板主墙_stone", "#bc735e", "stone", rough=0.58, tile_m=2.0),
        terra_dark=m("实创·深红褐凹槽_stone", "#8a4f40", "stone", rough=0.68, tile_m=1.8),
        terra_trim=m("实创·浅陶米横带_stone", "#d6ad9b", "stone", rough=0.54, tile_m=2.0),
        podium_white=m("上地·纯白公建铝石板_stone", "#eceee9", "stone", rough=0.46, tile_m=2.2),
        pilotis_white=m("实创·首层圆柱白漆", "#e5e6e1", "paint", rough=0.42),
        stone_warm=m("上地·金融科贸暖米干挂石_stone", "#c5baa7", "stone", rough=0.56, tile_m=2.2),
        stone_cream=m("上地·门式大楼浅米莱姆石_stone", "#dfd8c8", "stone", rough=0.56, tile_m=2.2),
        stone_grey=m("上地·昊海浅灰花岗岩_stone", "#9a9fa5", "stone", rough=0.60, tile_m=2.2),
        stone_rustic=m("上地·科技综合楼粗面灰麻石_stone", "#a6a39b", "stone", rough=0.68, tile_m=1.8),
        granite_charcoal=m("辉煌·深暖灰干挂花岗岩_stone", "#464c54", "stone", rough=0.52, tile_m=2.0),
        granite_mid=m("辉煌·中暖灰花岗岩竖肋_stone", "#636b75", "stone", rough=0.50, tile_m=2.0),
        mullion_silver=m("辉煌·银白铝合金细竖梃_alu", "#939ca6", "metal", rough=0.30, metal=0.54),
        granite_light=m("上地·浅灰广场花岗岩_granite", "#b4b1a9", "granite_02", rough=0.60, tile_m=2.0),
        granite_black=m("园区·芝麻黑门牌景墙_stone", "#202429", "stone", rough=0.38, tile_m=1.8),
        stone_seam=m("辉煌·干挂石材深灰胶缝", "#1b1e23", "plain", rough=0.74),
        gaoli_ochre=m("高立·暖黄赭石面砖_brick", "#c89f70", "brick", rough=0.68, tile_m=1.6),
        gaoli_tan=m("高立·棕褐腰线砖_stone", "#9c7556", "stone", rough=0.70, tile_m=1.8),
        brick_red=m("上地·五街四街红褐研发砖_brick", "#8e4b3f", "brick", rough=0.72, tile_m=1.5),
        jiayuan_white=m("上地佳园·浅米白住宅墙_plaster", "#dfded6", "plaster", rough=0.66, tile_m=2.4),
        jiayuan_grey=m("上地佳园·冷灰阳台配墙_plaster", "#989da3", "plaster", rough=0.68, tile_m=2.4),
        viaduct_conc=m("桥梁·G7预应力箱梁混凝土_concrete", "#96958e", "concrete", rough=0.76, tile_m=3.2),
        viaduct_pier=m("桥梁·G7桥墩清水混凝土_concrete", "#84827b", "concrete", rough=0.78, tile_m=2.8),
        pylon_white=m("斜拉桥·京新高速纯白索塔", "#e6e9ec", "paint", rough=0.38, metal=0.06),
        pylon_shade=m("斜拉桥·索塔浅灰凹槽_concrete", "#c3c8ce", "concrete", rough=0.54, tile_m=3.0),
        # Qinghe HSR Golden-Wood Soffit, Champagne-White Wing Roof & Metals
        hsr_roof_white=m("清河站·飞翼香槟白金属屋面_alu", "#efede7", "metal", rough=0.26, metal=0.34),
        hsr_gold_soffit=m("清河站·金棕木纹格栅檐底_alu", "#c58e52", "metal", rough=0.36, metal=0.22),
        hsr_gold_warm=m("清河站·暖金木纹内檐_alu", "#d8a56a", "metal", rough=0.34, metal=0.20),
        alu_bright=m("金属·亮银不锈钢拉索_alu", "#cfd6dd", "metal", rough=0.24, metal=0.80),
        alu_silver=m("金属·现代银灰铝板_alu", "#b3bac2", "metal", rough=0.32, metal=0.60),
        station_alu=m("上地站·银灰模数铝板_alu", "#9fa5ac", "metal", rough=0.38, metal=0.48),
        steel_dark=m("金属·深炭黑钢构雨棚_alu", "#272b31", "metal", rough=0.38, metal=0.54),
        trellis_white=m("高立·屋顶纯白钢构格栅", "#eaebe7", "paint", rough=0.34, metal=0.22),
        stay_cable=m("斜拉桥·高强银白斜拉索_alu", "#d6dce2", "metal", rough=0.26, metal=0.62),
        green_mesh=m("围栏·四街深绿金属网_alu", "#294c3a", "metal", rough=0.46, metal=0.36),
        green_post=m("围栏·深绿立柱_alu", "#213f30", "metal", rough=0.42, metal=0.42),
        canopy_amber=m("上地站·A口琥珀透光阳光板", "#c6ac78", "plain", rough=0.40, emit=0.14),
        roof_dark=m("屋面·深灰防水平屋顶_roof", "#484c52", "roof", rough=0.84, tile_m=3.6),
        # Signage, Storefront Fascias & Foliage
        sign_red=m("标识·中国红站名门头_sign", "#c42824", "paint", rough=0.30, emit=0.32),
        sign_orange=m("标识·橙色停车便利门头_sign", "#d86422", "paint", rough=0.32, emit=0.18),
        sign_blue=m("标识·北京地铁国铁深蓝_sign", "#17529e", "paint", rough=0.32, emit=0.16),
        sign_green=m("标识·药房邮政翠绿_sign", "#1b6d44", "paint", rough=0.34, emit=0.10),
        sign_teal=m("标识·海淀驾校青蓝_sign", "#186b7a", "paint", rough=0.34, emit=0.10),
        sign_dark=m("标识·精品黑底门头_sign", "#1d2025", "paint", rough=0.38),
        sign_white=m("标识·高亮立体白字_sign", "#f6f5ef", "plain", rough=0.26, emit=0.48),
        sign_gold=m("标识·暖金立体发光字_sign", "#efc258", "metal", rough=0.26, metal=0.46, emit=0.62),
        haz_yellow=m("市政·道闸警示黄_haz", "#e4b224", "paint", rough=0.36),
        cardboard=m("构件·门岗快递纸箱", "#ab8960", "plain", rough=0.82),
        banner_coral=m("上地站·公益横幅珊瑚红", "#c45b43", "paint", rough=0.40),
        banner_purple=m("上地站·公益横幅紫蓝", "#4c3e76", "paint", rough=0.42),
        hedge_dark=m("景观·修剪冬青绿篱_hedge0", "#2d4525", "leaf", rough=0.80),
        park_grass=m("景观·街角绿岛草坪_grass", "#566e3f", "grass", rough=0.86, tile_m=4.0),
        bark=m("树木·深褐树皮_bark", "#544a3f", "plain", rough=0.88),
        twig=m("树木·冬季枝条_twig", "#6c6052", "plain", rough=0.84),
        pine0=m("树木·常绿雪松深绿_pine0", "#223825", "leaf", rough=0.78),
        pine1=m("树木·常绿雪松翠绿_pine1", "#314e31", "leaf", rough=0.75),
    )


def _orient_ccw(geom: Any) -> Any:
    if geom is None or geom.is_empty:
        return geom
    if isinstance(geom, Polygon):
        return orient(geom, sign=1.0)
    if isinstance(geom, MultiPolygon):
        return MultiPolygon([orient(g, sign=1.0) for g in geom.geoms if not g.is_empty])
    return geom


def _pane(scope: Any, x: float, y: float, z: float, w: float, h: float, mat: int) -> None:
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _rot_box_poly(cx: float, cy: float, hx: float, hy: float, deg_ccw: float) -> Polygon:
    rad = radians(deg_ccw)
    ca, sa = cos(rad), sin(rad)
    return Polygon([(cx + sx * ca - sy * sa, cy + sx * sa + sy * ca) for sx, sy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))])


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


def _add_daytime_blind_core(scope: Any, poly: Polygon, z0: float, z1: float, m: SimpleNamespace, *, inset: float = 0.44, floor_h: float = 3.65, seed: int = 7) -> None:
    """Backs translucent `curtain_glass` with multi-tone daytime office blinds & concrete floor slabs."""
    h = z1 - z0
    if h <= 0.8 or poly.is_empty:
        return
    core_p = _orient_ccw(poly.buffer(-inset, join_style=2))
    if core_p.is_empty:
        core_p = _orient_ccw(poly.buffer(-0.20, join_style=2))
    if core_p.is_empty:
        return
    rng = Random(seed)
    n_fl = max(1, int(round(h / floor_h)))
    dz = h / n_fl
    slab_p = _orient_ccw(poly.buffer(-max(0.12, inset * 0.32), join_style=2))
    for fi in range(n_fl):
        za = z0 + fi * dz
        zb = za + dz
        bm = m.blinds[(fi + rng.randrange(2)) % len(m.blinds)]
        scope.extrude_shapely(core_p, za + 0.06, zb - 0.16, wall_mat=bm, top_mat=m.roof_dark if fi == n_fl - 1 else None)
        if not slab_p.is_empty:
            scope.extrude_shapely(slab_p, zb - 0.16, zb, wall_mat=m.floor_slab, top_mat=None)


def _add_poly_pilasters_world(
    scope: Any,
    poly: Polygon,
    z0: float,
    z1: float,
    spacing: float,
    pw: float,
    pd: float,
    mat: int,
    sub_mullion_mat: int | None = None,
) -> None:
    if poly.is_empty or z1 <= z0 + 0.3:
        return
    zc, hz = 0.5 * (z0 + z1), z1 - z0
    for gm in s.get_parts(_orient_ccw(poly)):
        if not isinstance(gm, Polygon):
            continue
        coords = list(gm.exterior.coords)
        for (x0, y0), (x1, y1) in zip(coords, coords[1:]):
            seg = hypot(x1 - x0, y1 - y0)
            if seg < 3.4:
                continue
            yaw = math.atan2(y1 - y0, x1 - x0)
            n_b = max(1, int(round(seg / spacing)))
            step = seg / n_b
            tx, ty = (x1 - x0) / seg, (y1 - y0) / seg
            for k in range(n_b + 1):
                wx, wy = x0 + k * step * tx, y0 + k * step * ty
                scope.box((wx, wy, zc), (pw, pd, hz), mat, local_yaw=yaw)
                if sub_mullion_mat is not None and k < n_b:
                    wx_m, wy_m = x0 + (k + 0.5) * step * tx, y0 + (k + 0.5) * step * ty
                    scope.box((wx_m, wy_m, zc), (0.13, 0.20, hz), sub_mullion_mat, local_yaw=yaw)


def _entrance_canopy_world(scope: Any, m: SimpleNamespace, wx: float, wy: float, yaw_deg: float, width: float = 7.4, depth: float = 2.3) -> None:
    sc = scope.child((wx, wy, 0.145), radians(yaw_deg))
    sc.box((0.0, -0.5 * depth + 0.15, 0.08), (width + 1.2, depth + 0.5, 0.16), m.granite_mid)
    sc.box((0.0, -0.5 * depth + 0.25, 0.18), (width + 0.5, depth + 0.1, 0.08), m.stone_cream)
    sc.box((0.0, 0.95, 1.85), (width - 0.5, 0.22, 3.40), m.lobby_wall)
    sc.box((0.0, 0.45, 3.35), (width - 0.8, 0.65, 0.06), m.lobby_warm)
    for dx_g in (-0.26 * width, 0.0, 0.26 * width):
        _pane(sc, dx_g, -0.06, 0.22, 0.21 * width, 3.22, m.glass_shop)
    sc.box((0.0, -0.5 * depth, 3.68), (width + 0.8, depth, 0.20), m.steel_dark)
    sc.box((0.0, -0.5 * depth, 3.80), (width + 0.9, depth + 0.08, 0.06), m.alu_bright)
    sc.box((0.0, -0.5 * depth + 0.10, 3.56), (width - 0.4, depth - 0.4, 0.05), m.lobby_warm)
    for k_rod in (-0.36 * width, -0.12 * width, 0.12 * width, 0.36 * width):
        sc.beam((k_rod, 0.10, 5.05), (k_rod, -depth + 0.25, 3.82), 0.045, 0.045, m.alu_bright)


def _wrought_iron_fence_world(
    scope: Any,
    m: SimpleNamespace,
    pts: Sequence[Tuple[float, float]],
    *,
    gate_gap: Tuple[float, float] | None = None,
    gate_title: str | None = None,
    with_hedge: bool = False,
) -> None:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = hypot(x1 - x0, y1 - y0)
        if seg < 1.8:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        sc = scope.child((x0, y0, 0.145), yaw)
        n_b = max(1, int(round(seg / 4.6)))
        step = seg / n_b
        for kb in range(n_b + 1):
            s_h = kb * step
            in_gate = gate_gap is not None and (gate_gap[0] + 0.15 < s_h < gate_gap[1] - 0.15)
            if not in_gate:
                sc.box((s_h, 0.0, 0.90), (0.44, 0.44, 1.80), m.stone_cream)
                sc.box((s_h, 0.0, 1.84), (0.52, 0.52, 0.08), m.granite_mid)
            if kb < n_b:
                if gate_gap is not None and not (s_h + step <= gate_gap[0] + 0.08 or s_h >= gate_gap[1] - 0.08):
                    continue
                sm = s_h + 0.5 * step
                sc.box((sm, 0.0, 0.20), (step - 0.38, 0.26, 0.40), m.stone_grey)
                sc.box((sm, 0.0, 1.54), (step - 0.38, 0.05, 0.05), m.steel_dark)
                sc.box((sm, 0.0, 0.46), (step - 0.38, 0.05, 0.05), m.steel_dark)
                for kp in range(1, 7):
                    sc.box((s_h + kp * (step / 7.0), 0.0, 1.00), (0.035, 0.035, 1.08), m.steel_dark)
                if with_hedge:
                    sc.box((sm, 0.62, 0.54), (step - 0.12, 0.72, 1.08), m.hedge_dark)
        if gate_gap is not None:
            g0, g1 = gate_gap
            for gs in (g0, g1):
                sc.box((gs, 0.0, 1.06), (0.64, 0.64, 2.12), m.granite_black)
                sc.box((gs, 0.0, 2.16), (0.76, 0.76, 0.09), m.stone_cream)
            if gate_title:
                sc.box((g0 - 1.75, -0.06, 0.94), (2.9, 0.46, 1.88), m.granite_black)
                sc.text_3d(gate_title, (g0 - 1.75, -0.32, 1.06), 0.26, m.sign_white, max_width=2.55, depth=0.025)


def _green_mesh_low_wall_world(scope: Any, m: SimpleNamespace, pts: Sequence[Tuple[float, float]]) -> None:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = hypot(x1 - x0, y1 - y0)
        if seg < 0.8:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.80)))
        bl = seg / nb
        for bi in range(nb + 1):
            px, py = x0 + (bi / nb) * (x1 - x0), y0 + (bi / nb) * (y1 - y0)
            sc = scope.child((px, py, 0.14), yaw)
            sc.box((0.0, 0.0, 0.86), (0.06, 0.06, 1.72), m.green_post)
            if bi < nb:
                sc.box((0.5 * bl, 0.0, 0.19), (bl, 0.24, 0.38), m.stone_cream)
                sc.box((0.5 * bl, 0.0, 1.68), (bl, 0.04, 0.04), m.green_post)
                sc.box((0.5 * bl, 0.0, 1.04), (bl, 0.03, 0.03), m.green_post)
                sc.box((0.5 * bl, 0.0, 0.44), (bl, 0.04, 0.04), m.green_post)
                n_w = max(5, int(round(bl / 0.24)))
                for kw in range(1, n_w):
                    xw = kw * (bl / n_w)
                    sc.cylinder((xw, 0.0, 0.42), (xw, 0.0, 1.68), 0.011, m.green_mesh, segments=5)


def _campus_gate_station_world(scope: Any, m: SimpleNamespace, wx: float, wy: float, yaw_deg: float, title: str, throat_half: float = 4.6) -> None:
    sc = scope.child((wx, wy, 0.145), radians(yaw_deg))
    xb, xw, xp = -(throat_half + 1.15), -(throat_half + 3.85), throat_half + 0.45
    sc.box((xb, 0.0, 1.18), (1.85, 2.20, 2.36), m.steel_dark)
    sc.box((xb, 0.0, 2.42), (2.35, 2.65, 0.16), m.alu_silver)
    _pane(sc, xb, -1.12, 0.95, 1.32, 1.12, m.glass_shop)
    sc.box((xw, -0.35, 0.90), (3.25, 0.48, 1.80), m.granite_black)
    sc.box((xw, -0.35, 1.84), (3.40, 0.58, 0.08), m.stone_cream)
    sc.text_3d(title, (xw, -0.63, 1.00), 0.28, m.sign_white, max_width=2.95, depth=0.025)
    sc.box((xp, 0.0, 0.62), (0.30, 0.30, 1.24), m.haz_yellow)
    span = (xp - 0.25) - (xb + 1.05)
    seg_w = span / 6.0
    for ks in range(6):
        sc.box(((xb + 1.05) + (ks + 0.5) * seg_w, 0.10, 1.04), (seg_w, 0.06, 0.08), m.sign_red if ks % 2 == 0 else m.sign_white)


# ============================================================================
# NODE 1 (`shangdi-info`): SHICHUANG MANSION (`实创大厦`), JINRONG KEMAO & 3RD ST GATEWAYS
# ============================================================================

SHICHUANG_TOWER_OSM = [
    (-13001.47, 14043.45), (-12997.12, 14034.56), (-12998.03, 14029.76), (-12992.89, 14028.74),
    (-12985.43, 14027.25), (-12973.30, 14029.76), (-12956.12, 14038.20), (-12952.91, 14037.52),
    (-12950.17, 14034.78), (-12945.81, 14034.78), (-12942.01, 14036.49), (-12906.65, 14052.33),
    (-12916.95, 14075.37), (-12959.78, 14055.75), (-12962.99, 14061.92), (-12966.66, 14065.34),
    (-12972.38, 14062.83), (-12972.61, 14058.72), (-13000.10, 14045.95),
]

SHICHUANG_PODIUM_OSM = [
    (-12992.89, 14028.74), (-12980.82, 14002.95), (-12973.36, 14005.97), (-12972.15, 14003.46),
    (-12968.85, 14005.10), (-12964.04, 14009.77), (-12956.48, 14012.28), (-12949.03, 14013.77),
    (-12950.41, 14016.27), (-12934.76, 14022.95), (-12942.01, 14036.49), (-12945.81, 14034.78),
    (-12950.17, 14034.78), (-12952.91, 14037.52), (-12956.12, 14038.20), (-12973.30, 14029.76),
    (-12985.43, 14027.25),
]

JINRONG_KEMAO_OSM = [
    (-13098.00, 14000.60), (-13103.76, 13996.62), (-13077.83, 13945.94), (-13084.54, 13943.40),
    (-13056.72, 13874.99), (-13044.34, 13880.93), (-13039.70, 13893.69), (-13059.80, 13945.70),
    (-13083.44, 13997.72), (-13085.10, 14001.20),
]


def build_node_1_info_shichuang(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    n1 = ir.batch("node1_shichuang_info_3rd_4th", category="core")
    pine_mats = (m.pine0, m.pine1)

    # ------------------------------------------------------------------
    # 1A. SHICHUANG MANSION (`实创大厦`, `w283044146` + `w915791974`, 100% unclipped across X=-13000 & Y=14000!)
    # ------------------------------------------------------------------
    tower_poly = _orient_ccw(Polygon(SHICHUANG_TOWER_OSM))
    z_base, z_top = 8.40, 36.40

    # Deeply recessed 1F-2F glass lobby (`-3.10 m`) + daytime warm interior backing + proud round white pilotis columns!
    lobby_core = _orient_ccw(tower_poly.buffer(-3.10, join_style=2))
    _add_daytime_blind_core(n1, lobby_core, 0.16, 7.20, m, inset=0.45, floor_h=3.55, seed=101)
    n1.extrude_shapely(lobby_core, 0.14, 7.25, wall_mat=m.glass_sapphire, top_mat=None)
    n1.extrude_shapely(_orient_ccw(tower_poly.buffer(-0.20)), 7.25, 7.55, wall_mat=m.steel_dark)
    n1.extrude_shapely(tower_poly, 7.55, z_base, wall_mat=m.podium_white)
    n1.extrude_shapely(_orient_ccw(tower_poly.buffer(0.14)), z_base - 0.18, z_base + 0.08, wall_mat=m.alu_silver)

    for px_c, py_c in (
        (-13000.2, 14041.8), (-12997.4, 14035.0), (-12996.8, 14030.6),
        (-12991.5, 14029.2), (-12984.5, 14028.0), (-12975.0, 14029.8),
    ):
        n1.cylinder((px_c, py_c, 0.14), (px_c, py_c, 0.56), 0.54, m.granite_mid, segments=16)
        n1.cylinder((px_c, py_c, 0.56), (px_c, py_c, 7.55), 0.49, m.pilotis_white, segments=16)

    # Upper 8 stories of curved reddish-brown terracotta & Non-Nanite `curtain_glass` ribbon windows + daytime blind core!
    loggia_notch = sbox(-13003.0, 14033.0, -12995.2, 14045.0)
    tower_body = _orient_ccw(tower_poly.difference(loggia_notch))
    inset_poly = _orient_ccw(tower_poly.buffer(-0.28, join_style=2))
    _add_daytime_blind_core(n1, inset_poly, z_base, z_top, m, inset=0.42, floor_h=3.50, seed=102)

    n_upper = 8
    fh = (z_top - z_base) / n_upper
    for fi in range(n_upper):
        zf0 = z_base + fi * fh
        z_sp1 = zf0 + 1.24
        z_gl1 = zf0 + fh - 0.18
        n1.extrude_shapely(_orient_ccw(tower_poly.buffer(0.08)), zf0, zf0 + 0.34, wall_mat=m.terra_trim)
        n1.extrude_shapely(tower_body, zf0 + 0.34, z_sp1, wall_mat=m.terra_shichuang)
        n1.extrude_shapely(_orient_ccw(tower_poly.intersection(loggia_notch)), zf0 + 0.34, zf0 + 1.05, wall_mat=m.terra_dark)
        n1.extrude_shapely(inset_poly, z_sp1, z_gl1, wall_mat=m.glass_sapphire)
        n1.extrude_shapely(_orient_ccw(tower_poly.buffer(0.06)), z_gl1, zf0 + fh, wall_mat=m.alu_silver)

    for mx_c, my_c in (
        (-12998.8, 14038.6), (-12997.4, 14033.2), (-12996.4, 14029.5),
        (-12994.8, 14029.0), (-12992.5, 14028.5), (-12990.2, 14028.0), (-12987.8, 14027.6),
        (-12985.4, 14027.3), (-12982.9, 14027.8), (-12980.4, 14028.3), (-12977.8, 14028.8),
        (-12975.2, 14029.4), (-12972.4, 14030.5), (-12969.6, 14031.6), (-12966.7, 14033.0),
        (-12963.8, 14034.4), (-12961.0, 14035.8), (-12958.2, 14037.1),
    ):
        n1.box((mx_c, my_c, 0.5 * (z_base + z_top)), (0.16, 0.28, z_top - z_base), m.alu_silver)

    n1.extrude_shapely(tower_poly, z_top, z_top + 1.45, wall_mat=m.terra_shichuang, top_mat=m.roof_dark)
    n1.extrude_shapely(_orient_ccw(tower_poly.buffer(0.16)), z_top + 1.45, z_top + 1.72, wall_mat=m.terra_trim, top_mat=m.terra_trim)
    crown_west = _orient_ccw(Polygon(SHICHUANG_TOWER_OSM[:7] + [(-12966.0, 14056.0), (-12996.0, 14044.5)]))
    n1.extrude_shapely(crown_west, z_top + 1.72, z_top + 2.82, wall_mat=m.terra_shichuang, top_mat=m.roof_dark)

    # Rooftop Red 3D `实创大厦` Illuminated Signage on Structural Crown Frame facing Information Rd (`SD_01_axis`, `SD_01_facade`, `N01-SC-F`)
    rt_sign = n1.child((-12986.2, 14028.2, z_top + 2.82), radians(16.0))
    for rx_p in (-7.2, -2.4, 2.4, 7.2):
        rt_sign.box((rx_p, 0.35, 1.35), (0.16, 0.16, 2.70), m.steel_dark)
        rt_sign.beam((rx_p, 0.35, 2.55), (rx_p, 1.95, 0.10), 0.12, 0.12, m.steel_dark)
    for rz_b in (0.75, 2.15):
        rt_sign.box((0.0, 0.24, rz_b), (16.2, 0.14, 0.16), m.steel_dark)
    rt_sign.text_3d("实 创 大 厦", (0.0, 0.12, 1.48), 2.15, m.sign_red, max_width=15.4, bold=True, depth=0.18)

    # Twin Full-Height Cylindrical Blue-Grey Curtain-Glass Drums (`N01-SJ-F/R` & `N01-SC-R`!)
    for hx, hy, rad_d in ((-12951.2, 14036.2, 3.25), (-12999.6, 14044.2, 2.75)):
        n1.cylinder((hx, hy, z_base + 0.1), (hx, hy, z_top + 1.8), rad_d - 0.42, m.blinds[2], segments=18)
        n1.cylinder((hx, hy, z_base), (hx, hy, z_top + 2.1), rad_d, m.glass_sky, segments=20)
        for fi in range(n_upper + 1):
            hz = z_base + fi * fh
            n1.cylinder((hx, hy, hz - 0.08), (hx, hy, hz + 0.08), rad_d + 0.08, m.alu_silver, segments=20)

    x_s0, y_s0, x_s1, y_s1 = -12943.5, 14035.8, -12908.0, 14051.7
    wing_yaw = math.atan2(y_s1 - y_s0, x_s1 - x_s0)
    for k in range(9):
        t = k / 8.0
        n1.box((x_s0 + t * (x_s1 - x_s0), y_s0 + t * (y_s1 - y_s0), 0.5 * (z_base + z_top)), (1.28, 0.62, z_top - z_base), m.terra_shichuang, local_yaw=wing_yaw)

    # 2-Story Bright-White Entrance Podium (`w915791974`), Cantilevered Canopy, `S 实创 STRONG` Sign & Monument Stele!
    podium_poly = _orient_ccw(Polygon(SHICHUANG_PODIUM_OSM))
    n1.extrude_shapely(podium_poly, 0.14, 0.52, wall_mat=m.granite_mid)
    pod_recess = _orient_ccw(podium_poly.buffer(-1.30, join_style=2))
    _add_daytime_blind_core(n1, pod_recess, 0.54, 5.10, m, inset=0.45, floor_h=4.4, seed=103)
    n1.extrude_shapely(pod_recess, 0.52, 5.15, wall_mat=m.glass_shop)
    n1.extrude_shapely(podium_poly, 5.15, 6.25, wall_mat=m.podium_white)
    pod_2f = _orient_ccw(podium_poly.buffer(-0.28, join_style=2))
    _add_daytime_blind_core(n1, pod_2f, 6.25, 7.65, m, inset=0.40, floor_h=1.4, seed=104)
    n1.extrude_shapely(pod_2f, 6.25, 7.65, wall_mat=m.glass_sapphire)
    n1.extrude_shapely(podium_poly, 7.65, 8.95, wall_mat=m.podium_white, top_mat=m.roof_dark)
    n1.extrude_shapely(_orient_ccw(podium_poly.buffer(0.18)), 8.95, 9.24, wall_mat=m.alu_silver, top_mat=m.alu_silver)

    for cx_p, cy_p in (
        (-12989.5, 14021.5), (-12984.5, 14011.0), (-12979.2, 14004.2),
        (-12971.0, 14004.8), (-12961.5, 14010.2), (-12951.0, 14014.2), (-12941.0, 14019.5),
    ):
        n1.box((cx_p, cy_p, 2.85), (0.86, 0.86, 4.70), m.podium_white)

    sign_yaw = math.atan2(14022.95 - 14005.10, -12934.76 - (-12968.85))
    s_sc = n1.child((-12958.5, 14011.4, 0.0), sign_yaw)
    s_sc.box((0.0, -1.85, 4.15), (10.8, 3.60, 0.30), m.steel_dark)
    s_sc.box((0.0, -1.85, 3.98), (9.8, 3.10, 0.05), m.lobby_warm)
    s_sc.text_3d("S", (3.6, -0.20, 7.95), 1.65, m.sign_blue, bold=True, depth=0.08)
    s_sc.text_3d("实创", (6.1, -0.20, 8.15), 0.95, m.sign_red, max_width=2.6, bold=True, depth=0.07)
    s_sc.text_3d("STRONG", (6.1, -0.20, 7.28), 0.42, m.sign_red, max_width=2.6, bold=True, depth=0.05)

    m_sc = n1.child((-12988.0, 14001.5, 0.145), radians(-22.0))
    m_sc.box((0.0, 0.0, 0.16), (6.0, 0.85, 0.32), m.granite_mid)
    m_sc.box((0.0, 0.0, 0.84), (5.4, 0.58, 1.36), m.stone_warm)
    m_sc.text_3d("实创大厦", (0.0, -0.32, 0.92), 0.48, m.sign_red, max_width=4.6, depth=0.04)
    for fi_p in (-2.0, 0.0, 2.0):
        m_sc.cylinder((fi_p, 1.6, 0.0), (fi_p, 1.6, 10.5), 0.045, m.alu_bright, segments=8)

    # Low 2F West Annex Pavilion (`SD_01_facade` left of Shichuang — strictly south of 4th St sidewalk!) + Campus Wrought-Iron Perimeter Fence
    west_pav = _orient_ccw(Polygon([(-13036.5, 14030.5), (-13022.5, 14006.5), (-13006.5, 14006.5), (-13014.5, 14034.5)]))
    _add_daytime_blind_core(n1, west_pav, 0.8, 7.8, m, inset=0.38, floor_h=3.5, seed=105)
    n1.extrude_shapely(west_pav, 0.14, 0.85, wall_mat=m.granite_mid)
    n1.extrude_shapely(west_pav, 0.85, 7.85, wall_mat=m.glass_sapphire, top_mat=m.roof_dark)
    n1.extrude_shapely(_orient_ccw(west_pav.buffer(0.12)), 4.10, 4.55, wall_mat=m.podium_white)
    n1.extrude_shapely(_orient_ccw(west_pav.buffer(0.16)), 7.85, 8.28, wall_mat=m.podium_white, top_mat=m.podium_white)
    _wrought_iron_fence_world(n1, m, [(-12976.0, 13968.0), (-12992.5, 13996.5)], with_hedge=True)
    _wrought_iron_fence_world(n1, m, [(-13037.5, 14032.5), (-13014.5, 14041.0)], with_hedge=True)

    # Shichuang Courtyard Evergreens, Low Hedge & SE 4th St Directory Showcase (`N01-SJ-F/R`!)
    for idx_sp, (px_t, py_t) in enumerate(((-12994.0, 13962.0), (-12988.0, 13968.0), (-12976.0, 13988.0), (-13002.0, 13996.0))):
        evergreen_cypress(n1.child((px_t, py_t, 0.16)), Random(110 + idx_sp), m.bark, pine_mats, height=7.6, radius=1.55)
    dir_box = n1.child((-13039.2, 14034.8, 0.15), radians(-66.0))
    dir_box.box((0.0, 0.0, 1.15), (2.25, 0.24, 1.65), m.steel_dark)
    _pane(dir_box, 0.0, -0.13, 0.45, 2.05, 1.35, m.glass_clear)
    dir_box.text_3d("上地信息产业基地导览", (0.0, -0.15, 1.62), 0.16, m.sign_white, max_width=1.9, depth=0.015)

    # ------------------------------------------------------------------
    # 1B. JINRONG KEMAO MANSION (`金融科贸大厦`, `w915293671`, West Side + `中国银行` 3D Retail Podium)
    # ------------------------------------------------------------------
    jk_poly = _orient_ccw(Polygon(JINRONG_KEMAO_OSM))
    n1.extrude_shapely(_orient_ccw(jk_poly.buffer(0.30)), 0.14, 0.42, wall_mat=m.granite_mid)
    n1.extrude_shapely(_orient_ccw(jk_poly.buffer(-3.40)), 0.42, 4.30, wall_mat=m.lobby_wall)
    n1.extrude_shapely(_orient_ccw(jk_poly.buffer(-0.85)), 0.42, 3.92, wall_mat=m.glass_shop)
    n1.extrude_shapely(jk_poly, 3.92, 4.35, wall_mat=m.sign_dark)
    n1.extrude_shapely(jk_poly, 4.35, 8.15, wall_mat=m.terra_shichuang)
    n1.extrude_shapely(_orient_ccw(jk_poly.buffer(0.16)), 8.15, 8.45, wall_mat=m.stone_cream)

    ex0, ey0, ex1, ey1 = -13046.5, 13911.2, -13083.4, 13997.6
    seg_len = hypot(ex1 - ex0, ey1 - ey0)
    arcade = n1.child((0.5 * (ex0 + ex1), 0.5 * (ey0 + ey1), 0.0), math.atan2(ey1 - ey0, ex1 - ex0))
    arcade.box((0.0, -0.18, 4.02), (seg_len - 0.6, 0.44, 0.88), m.sign_dark)
    arcade.box((0.0, -0.88, 4.48), (seg_len - 0.2, 1.85, 0.16), m.steel_dark)
    arcade.box((0.0, -0.88, 4.38), (seg_len - 0.8, 1.62, 0.04), m.lobby_warm)
    for kr_a in range(-6, 7):
        arcade.beam((kr_a * 6.8, -0.05, 5.55), (kr_a * 6.8, -1.65, 4.56), 0.045, 0.045, m.alu_bright)
    n_bays_jk = 7
    bp_jk = (seg_len - 3.6) / n_bays_jk
    for bi in range(n_bays_jk + 1):
        px_l = -0.5 * (seg_len - 3.6) + bi * bp_jk
        arcade.box((px_l, -0.04, 2.22), (0.84, 0.64, 3.65), m.terra_shichuang)
        if bi < n_bays_jk:
            cx_l = px_l + 0.5 * bp_jk
            _pane(arcade, cx_l, -0.12, 5.34, 1.96, 1.72, m.glass_sapphire)
            if bi in (1, 2, 3, 4):
                storefront_display(
                    arcade.child((cx_l, 0.35, 0.16), 0.0),
                    min(3.8, bp_jk - 1.35),
                    bi,
                    m.steel_dark,
                    m.lobby_warm,
                    m.wood_counter,
                    (m.sign_red, m.sign_blue, m.haz_yellow, m.stone_cream),
                )
    for sx_b, stxt, scol, sh in (
        (-19.0, "烟酒茶行", m.sign_red, 0.48),
        (-6.5, "中国银行", m.sign_white, 0.52),
        (2.8, "BANK OF CHINA", m.sign_white, 0.36),
        (14.5, "中国银行 · 24h自助", m.sign_white, 0.44),
        (27.5, "科贸商务中心", m.sign_white, 0.42),
    ):
        arcade.text_3d(stxt, (sx_b, -0.43, 4.02), sh, scol, max_width=7.8, depth=0.04)

    jk_upper = _orient_ccw(jk_poly.buffer(-1.35, join_style=2))
    _add_daytime_blind_core(n1, jk_upper, 8.45, 34.65, m, inset=0.44, floor_h=3.3, seed=108)
    n1.extrude_shapely(_orient_ccw(jk_upper.buffer(-0.24)), 8.45, 34.65, wall_mat=m.glass_sapphire, top_mat=m.roof_dark)
    ufh = (34.65 - 11.65) / 7.0
    n1.extrude_shapely(jk_upper, 11.35, 11.65, wall_mat=m.stone_cream)
    for fi in range(7):
        zf = 11.65 + fi * ufh
        n1.extrude_shapely(jk_upper, zf, zf + 1.12, wall_mat=m.stone_warm)
        n1.extrude_shapely(_orient_ccw(jk_upper.buffer(0.06)), zf + ufh - 0.22, zf + ufh, wall_mat=m.stone_cream)
    _add_poly_pilasters_world(n1, jk_upper, 11.65, 34.65, spacing=5.6, pw=1.05, pd=0.44, mat=m.stone_warm)
    n1.extrude_shapely(_orient_ccw(jk_upper.buffer(0.20)), 34.65, 36.05, wall_mat=m.stone_cream, top_mat=m.roof_dark)
    _entrance_canopy_world(n1, m, -13042.0, 13887.3, 111.0, width=7.6, depth=2.3)

    # West Campus Gates (`金隅嘉华科技园` & `上地信息产业园`)
    _campus_gate_station_world(n1, m, -13025.8, 13899.0, 114.0, "金隅嘉华科技园")
    _campus_gate_station_world(n1, m, -13011.2, 13866.0, 114.0, "上地信息产业园")

    # ------------------------------------------------------------------
    # 1C. SHANGDI 3RD ST GATEWAY LANDMARKS (`H01-SJ-F`, `N01-SC-R`, `SD_01_axis` south)
    # ------------------------------------------------------------------
    # (i) NW 3rd St Cream-Stone Monumental Portal Office Building (`(-13045.5, 13840.2)`)
    nw3 = n1.child((-13045.5, 13840.2, 0.14), radians(-20.0))
    W3, D3, H3 = 32.0, 17.5, 29.2
    nw3.box((0.0, 0.0, 0.32), (W3 + 1.4, D3 + 1.4, 0.64), m.granite_mid)
    nw3.box((0.0, 2.2, 0.5 * H3), (W3, D3 - 4.4, H3), m.stone_cream)
    for sx_leg in (-0.5 * W3 + 2.8, 0.5 * W3 - 2.8):
        nw3.box((sx_leg, -0.5 * D3 + 2.4, 0.5 * H3), (5.6, 4.8, H3), m.stone_cream)
    nw3.box((0.0, -0.5 * D3 + 2.4, 26.1), (W3, 4.8, 6.2), m.stone_cream)
    nw3.box((0.0, -0.5 * D3 + 2.4, 29.4), (W3 + 0.6, 5.2, 0.40), m.podium_white)
    nw3.box((0.0, 0.0, 11.5), (19.8, D3 - 3.0, 22.6), m.blinds[1])
    nw3.box((0.0, 0.0, 11.5), (20.8, D3 - 2.2, 23.0), m.glass_charcoal)
    for y_mull in (-0.5 * D3 + 1.05, 0.5 * D3 - 1.05):
        for kx_m in range(-4, 5):
            nw3.box((kx_m * 2.25, y_mull, 11.5), (0.14, 0.18, 22.8), m.steel_dark)
        for kz_m in range(1, 7):
            nw3.box((0.0, y_mull, kz_m * 3.35), (20.6, 0.18, 0.18), m.steel_dark)
    for sx_tc in (-2.2, 2.2):
        nw3.box((sx_tc, -0.5 * D3 + 1.35, 10.2), (1.05, 1.05, 20.4), m.terra_dark)
    nw3.box((0.0, -0.5 * D3 + 1.35, 20.6), (11.6, 1.15, 1.10), m.terra_dark)
    nw3.box((0.0, -0.5 * D3 - 0.75, 3.82), (11.4, 2.8, 0.24), m.steel_dark)
    nw3.box((0.0, -0.5 * D3 - 0.75, 3.68), (10.6, 2.4, 0.05), m.lobby_warm)

    # (ii) Chuangye Mansion (`创业大厦`, `w283044073`, angular 7F white portal + dark-blue glass grid + 2 satellite dishes!)
    cy_poly = osm_polys.get("w283044073") or _rot_box_poly(-12927.5, 13912.5, 32.0, 14.5, 22.0)
    _add_daytime_blind_core(n1, cy_poly, 0.9, 26.8, m, inset=0.45, floor_h=3.7, seed=112)
    n1.extrude_shapely(cy_poly, 0.14, 0.95, wall_mat=m.granite_mid)
    n1.extrude_shapely(_orient_ccw(cy_poly.buffer(-0.22)), 0.95, 27.0, wall_mat=m.glass_sapphire, top_mat=m.roof_dark)
    for fi_cy in range(7):
        z_cy = 0.95 + fi_cy * 3.72
        n1.extrude_shapely(cy_poly, z_cy, z_cy + 0.85, wall_mat=m.podium_white)
    _add_poly_pilasters_world(n1, cy_poly, 0.95, 27.2, spacing=4.6, pw=0.72, pd=0.32, mat=m.podium_white, sub_mullion_mat=m.alu_silver)
    n1.extrude_shapely(_orient_ccw(cy_poly.buffer(0.20)), 27.0, 28.1, wall_mat=m.podium_white, top_mat=m.podium_white)
    for dx_dish, dy_dish in ((-12948.0, 13904.0), (-12936.0, 13910.0)):
        n1.cylinder((dx_dish, dy_dish, 28.1), (dx_dish, dy_dish, 29.5), 0.25, m.steel_dark, segments=8)
        n1.cylinder((dx_dish, dy_dish, 29.4), (dx_dish - 0.6, dy_dish - 0.4, 31.0), 1.45, m.podium_white, segments=14, r2=0.22)

    # (iii) NE 3rd St Corner `中关村创业大厦` (`(-12930.0, 13862.5)`, 8F white frame + cylindrical glass atrium crown, `H01-SJ-F` left!)
    zcy_poly = _rot_box_poly(-12928.5, 13863.0, 22.0, 13.5, 18.0)
    _add_daytime_blind_core(n1, zcy_poly, 0.9, 29.2, m, inset=0.42, floor_h=3.6, seed=114)
    n1.extrude_shapely(zcy_poly, 0.14, 4.0, wall_mat=m.granite_mid)
    n1.extrude_shapely(_orient_ccw(zcy_poly.buffer(-0.22)), 4.0, 29.4, wall_mat=m.glass_sky, top_mat=m.roof_dark)
    for fi_z in range(7):
        zf_z = 4.0 + fi_z * 3.62
        n1.extrude_shapely(zcy_poly, zf_z, zf_z + 1.05, wall_mat=m.podium_white)
    n1.extrude_shapely(_orient_ccw(zcy_poly.buffer(0.16)), 29.4, 30.3, wall_mat=m.podium_white, top_mat=m.podium_white)
    # Signature SW Cylindrical Glass Crown Atrium facing the 3rd St NE triangular green island!
    n1.cylinder((-12944.5, 13856.5, 0.14), (-12944.5, 13856.5, 32.8), 5.2, m.glass_sky, segments=22)
    n1.cylinder((-12944.5, 13856.5, 0.24), (-12944.5, 13856.5, 32.2), 4.7, m.blinds[0], segments=18)
    for kz_dr in range(9):
        zd = 3.8 + kz_dr * 3.6
        n1.cylinder((-12944.5, 13856.5, zd - 0.12), (-12944.5, 13856.5, zd + 0.12), 5.32, m.podium_white, segments=22)
    n1.cylinder((-12944.5, 13856.5, 32.8), (-12944.5, 13856.5, 33.6), 5.5, m.podium_white, segments=22)

    # (iv) SE 3rd St Corner 12F White Grid High-Rise `信息大厦` (`(-12922.5, 13784.0)`, `H01-SJ-F` center & `H01-SJ-R` far skyline!)
    xx_poly = _rot_box_poly(-12921.5, 13783.5, 21.5, 15.0, 18.0)
    _add_daytime_blind_core(n1, xx_poly, 0.9, 44.6, m, inset=0.44, floor_h=3.65, seed=116)
    n1.extrude_shapely(xx_poly, 0.14, 4.3, wall_mat=m.granite_mid)
    n1.extrude_shapely(_orient_ccw(xx_poly.buffer(-0.22)), 4.3, 44.8, wall_mat=m.glass_sapphire, top_mat=m.roof_dark)
    for fi_x in range(11):
        zf_x = 4.3 + fi_x * 3.68
        n1.extrude_shapely(xx_poly, zf_x, zf_x + 1.02, wall_mat=m.podium_white)
    _add_poly_pilasters_world(n1, xx_poly, 4.3, 45.0, spacing=4.2, pw=0.68, pd=0.30, mat=m.podium_white, sub_mullion_mat=m.alu_silver)
    n1.extrude_shapely(_orient_ccw(xx_poly.buffer(0.20)), 44.8, 46.0, wall_mat=m.podium_white, top_mat=m.podium_white)
    _entrance_canopy_world(n1, m, -12936.5, 13792.0, -72.0, width=8.2, depth=2.4)


# ============================================================================
# NODE 2 (`shangdi-five`): GAOLI 2000 (`高立二千`), 4TH ST TECH COMPLEX & 6TH ST CORNERS
# ============================================================================

P5_0 = (-13179.417, 14322.060)
P5_1 = (-13045.188, 14383.074)
_DX5, _DY5 = P5_1[0] - P5_0[0], P5_1[1] - P5_0[1]
_LEN5 = hypot(_DX5, _DY5)
T5 = (_DX5 / _LEN5, _DY5 / _LEN5)
N5 = (-T5[1], T5[0])
YAW5 = math.atan2(T5[1], T5[0])

P4_0 = (-13057.211, 14049.503)
P4_1 = (-12919.985, 14107.929)
_DX4, _DY4 = P4_1[0] - P4_0[0], P4_1[1] - P4_0[1]
_LEN4 = hypot(_DX4, _DY4)
T4 = (_DX4 / _LEN4, _DY4 / _LEN4)
N4 = (-T4[1], T4[0])
YAW4 = math.atan2(T4[1], T4[0])


def _pt4(d_along: float, v_left: float) -> Tuple[float, float]:
    return (P4_0[0] + d_along * T4[0] + v_left * N4[0], P4_0[1] + d_along * T4[1] + v_left * N4[1])


def _scissor_gate(scope: Any, m: SimpleNamespace, x0: float, x1: float, y: float, height: float = 1.42) -> None:
    span = abs(x1 - x0)
    n_seg = max(4, int(round(span / 0.38)))
    dx = (x1 - x0) / n_seg
    for i in range(n_seg):
        xa, xb = x0 + i * dx, x0 + (i + 1) * dx
        for dy_g in (-0.11, 0.11):
            scope.cylinder((xa, y + dy_g, 0.06), (xa, y + dy_g, height), 0.016, m.alu_bright, segments=6)
            scope.beam((xa, y + dy_g, 0.12), (xb, y + dy_g, height - 0.08), 0.018, 0.022, m.alu_bright)
            scope.beam((xa, y + dy_g, height - 0.08), (xb, y + dy_g, 0.12), 0.018, 0.022, m.alu_bright)
    eh = x1 + (0.18 if x1 > x0 else -0.18)
    scope.box((eh, y, 0.5 * (height + 0.12)), (0.36, 0.44, height + 0.04), m.alu_bright)
    scope.box((eh, y - 0.23, height - 0.18), (0.28, 0.03, 0.12), m.sign_red)


def build_node_2_shangdi_five_gaoli(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    n2 = ir.batch("node2_gaoli_4th_5th_6th", category="core")
    pine_mats = (m.pine0, m.pine1)

    # ------------------------------------------------------------------
    # 2A. GAOLI 2000 (`高立二千大厦`, `w915293660`) & `SD_detail_02` GATED COURTYARD
    # ------------------------------------------------------------------
    sw_x, sw_y = -13126.37, 14371.03
    se_x, se_y = -13075.07, 14394.86
    b_yaw = math.atan2(se_y - sw_y, se_x - sw_x)
    b = n2.child((sw_x, sw_y, 0.14), b_yaw)

    len_x, dep_y, z_1f, z_top = 46.5, 19.2, 4.35, 20.15
    b.box((0.5 * len_x + 1.8, 0.5 * (3.70 + dep_y), 0.5 * z_1f), (len_x - 3.6, dep_y - 3.70, z_1f), m.lobby_wall)
    b.box((len_x - 2.2, 1.85, 0.5 * z_1f), (4.4, 3.70, z_1f), m.gaoli_ochre)

    upper_poly = _orient_ccw(Polygon([(3.85, 0.0), (len_x, 0.0), (len_x, dep_y), (0.0, dep_y), (0.0, 3.85)]))
    b.extrude_shapely(upper_poly, z_1f, z_top, wall_mat=m.gaoli_ochre, top_mat=m.roof_dark)

    n_upper = 4
    fh = (z_top - z_1f) / n_upper
    for fi in range(n_upper + 1):
        zb = z_1f + fi * fh
        b.box((0.5 * (3.85 + len_x), -0.05, zb), (len_x - 3.85, 0.12, 0.42), m.gaoli_tan)
        b.box((-0.05, 0.5 * (3.85 + dep_y), zb), (0.12, dep_y - 3.85, 0.42), m.gaoli_tan)

    bay_x0, bay_x1, n_bays = 4.20, len_x - 1.20, 6
    pitch = (bay_x1 - bay_x0) / n_bays
    for bi in range(n_bays + 1):
        px = bay_x0 + bi * pitch
        b.box((px, -0.14, 0.5 * z_top), (0.86, 0.36, z_top), m.gaoli_ochre)
        if bi < n_bays:
            cx = px + 0.5 * pitch
            for fi in range(n_upper):
                wz0 = z_1f + fi * fh + 0.78
                wz1 = z_1f + (fi + 1) * fh - 0.52
                wzm, wh = 0.5 * (wz0 + wz1), wz1 - wz0
                for sub_off in (-0.24 * pitch, 0.24 * pitch):
                    wx_c, ww = cx + sub_off, 0.34 * pitch
                    b.box((wx_c, -0.03, wzm), (ww + 0.14, 0.08, wh + 0.14), m.trellis_white)
                    _pane(b, wx_c, 0.14, wz0, ww, wh, m.blinds[(bi + fi) % len(m.blinds)])
                    _pane(b, wx_c, -0.08, wz0, ww, wh, m.glass_sapphire)
                    b.box((wx_c, -0.09, wzm), (0.06, 0.05, wh), m.trellis_white)
                    b.box((wx_c, -0.09, wzm + 0.22 * wh), (ww, 0.05, 0.06), m.trellis_white)
            if bi < 5:
                _pane(b, cx, 0.28, 0.24, 0.84 * pitch, z_1f - 0.56, m.glass_shop)
                b.box((cx, 0.24, z_1f - 1.15), (0.84 * pitch, 0.08, 0.08), m.trellis_white)
                b.box((cx, 1.85, z_1f - 0.16), (0.82 * pitch, 2.80, 0.10), m.lobby_warm)
                if bi in (0, 1, 2):
                    storefront_display(
                        b.child((cx, 0.55, 0.02), 0.0),
                        min(3.6, pitch - 1.3),
                        bi + 1,
                        m.trellis_white,
                        m.lobby_warm,
                        m.wood_counter,
                        (m.sign_blue, m.sign_red, m.haz_yellow, m.stone_cream),
                    )

    for ky in range(4):
        py_g = 4.5 + ky * 4.4
        b.box((-0.12, py_g, 0.5 * z_top), (0.32, 0.78, z_top), m.gaoli_ochre)
        if ky < 3:
            wy_g = py_g + 2.2
            for fi in range(1, n_upper + 1):
                wz_g = 0.8 + fi * fh
                b.box((-0.04, wy_g, wz_g), (0.08, 1.05, 1.65), m.trellis_white)
                b.quad((-0.09, wy_g + 0.45, wz_g - 0.75), (-0.09, wy_g - 0.45, wz_g - 0.75),
                       (-0.09, wy_g - 0.45, wz_g + 0.75), (-0.09, wy_g + 0.45, wz_g + 0.75), m.glass_sapphire)

    # Signature Chamfered SW 4-Story Translucent Curtain-Glass Corner + White Balcony Rails + Overhanging White Pergola Trellis!
    corner_poly = _orient_ccw(Polygon([(0.15, 3.85), (3.85, 0.15), (4.25, 0.15), (4.25, 4.25), (0.15, 4.25)]))
    _add_daytime_blind_core(b, corner_poly, 0.2, z_top - 0.3, m, inset=0.36, floor_h=fh, seed=201)
    b.extrude_shapely(corner_poly, 0.0, z_top - 0.25, wall_mat=m.glass_teal, top_mat=m.roof_dark)
    for fi in range(1, n_upper + 1):
        zb_c = z_1f + (fi - 1) * fh
        b.beam((0.05, 3.92, zb_c + 0.12), (3.92, 0.05, zb_c + 0.12), 0.18, 0.26, m.steel_dark)
        if fi >= 2:
            for dz_r in (0.55, 0.88):
                b.cylinder((-0.05, 3.85, zb_c + dz_r), (0.02, 2.55, zb_c + dz_r), 0.025, m.trellis_white, segments=6)
                b.cylinder((0.02, 2.55, zb_c + dz_r), (2.55, 0.02, zb_c + dz_r), 0.025, m.trellis_white, segments=6)
                b.cylinder((2.55, 0.02, zb_c + dz_r), (3.85, -0.05, zb_c + dz_r), 0.025, m.trellis_white, segments=6)

    z_tr, out_tr = z_top + 0.72, 1.65
    b.beam((-out_tr, -out_tr, z_tr), (len_x + 0.6, -out_tr, z_tr), 0.20, 0.22, m.trellis_white)
    b.beam((-out_tr, -out_tr, z_tr), (-out_tr, dep_y + 0.4, z_tr), 0.20, 0.22, m.trellis_white)
    for kr in range(21):
        xr = -out_tr + kr * ((len_x + 0.6 + out_tr) / 20.0)
        b.beam((xr, -out_tr, z_tr), (xr, 1.4, z_tr), 0.14, 0.18, m.trellis_white)
        if 0.0 <= xr <= len_x:
            b.box((xr, 0.10, z_top + 0.36), (0.16, 0.16, 0.72), m.trellis_white)
    for kr_y in range(1, 10):
        yr = -out_tr + kr_y * ((dep_y + 0.4 + out_tr) / 9.0)
        b.beam((-out_tr, yr, z_tr), (1.4, yr, z_tr), 0.14, 0.18, m.trellis_white)
        if 0.0 <= yr <= dep_y:
            b.box((0.10, yr, z_top + 0.36), (0.16, 0.16, 0.72), m.trellis_white)

    # Gaoli 2000 Campus Gatehouse, Grey Permeable Paver Apron, Electric Scissor Gate, Parcel Boxes & Boom Barrier (`SD_detail_02`, `N02-GL-F/R`)
    g = n2.child((P5_0[0], P5_0[1], 0.0), YAW5)
    bz = 0.14
    g.box((53.5, 9.20, 0.148), (18.2, 4.60, 0.016), m.granite_light)
    for mh_x, mh_y in ((48.2, 8.4), (55.4, 7.6), (56.8, 8.3)):
        g.cylinder((mh_x, mh_y, 0.152), (mh_x, mh_y, 0.162), 0.36, m.granite_mid, segments=12)
    g.cylinder((60.8, 7.85, 0.15), (60.8, 7.85, 0.72), 0.18, m.steel_dark, segments=10, r2=0.04)

    g.box((41.65, 9.45, bz + 0.96), (6.1, 0.52, 1.92), m.granite_black)
    g.box((41.65, 9.45, bz + 1.96), (6.26, 0.62, 0.08), m.alu_silver)
    g.text_3d("高立二千大厦", (41.6, 9.16, bz + 1.24), 0.32, m.alu_bright, max_width=4.8, depth=0.03)
    g.text_3d("GAOLI 2000 · 昊海大厦", (41.6, 9.16, bz + 0.78), 0.19, m.alu_bright, max_width=4.8, depth=0.02)

    _scissor_gate(g.child((0.0, 0.0, bz)), m, 45.3, 52.8, 10.65, height=1.46)
    g.box((54.4, 10.85, bz + 1.22), (1.95, 2.55, 2.44), m.steel_dark)
    g.box((54.4, 10.75, bz + 2.52), (2.75, 3.35, 0.18), m.stone_cream)
    g.box((55.1, 11.15, bz + 2.86), (0.82, 0.36, 0.56), m.trellis_white)
    _pane(g, 54.4, 9.55, bz + 1.05, 1.70, 1.10, m.glass_shop)
    g.box((55.85, 9.65, bz + 0.26), (0.58, 0.48, 0.52), m.cardboard)
    g.box((56.35, 9.95, bz + 0.20), (0.44, 0.42, 0.40), m.cardboard)
    _scissor_gate(g.child((0.0, 0.0, bz)), m, 55.5, 58.6, 11.25, height=1.18)

    for bs_x in (58.8, 63.8):
        g.box((bs_x, 14.5, bz + 0.65), (0.28, 0.28, 1.30), m.steel_dark)
    for seg_i in range(6):
        g.box((59.34 + seg_i * 0.68, 14.5, bz + 0.98), (0.68, 0.06, 0.08), m.sign_red if seg_i % 2 == 0 else m.sign_white)

    for kp_f in range(13):
        fp_s = 64.5 + kp_f * 5.6
        g.box((fp_s, 9.4, bz + 0.85), (0.48, 0.48, 1.70), m.stone_cream)
        if kp_f < 12:
            g.box((fp_s + 2.8, 9.4, bz + 0.20), (5.15, 0.28, 0.40), m.gaoli_tan)
            g.box((fp_s + 2.8, 9.4, bz + 1.42), (5.15, 0.06, 0.06), m.steel_dark)
            for rf in range(8):
                g.box((fp_s + 0.6 + rf * 0.62, 9.4, bz + 0.92), (0.04, 0.04, 1.00), m.steel_dark)

    # Authentic bare winter deciduous trees east of Gaoli 2000 driveway (`SD_03_facade` right!) + deep rear pines
    for idx_gt, (gx_t, gy_t) in enumerate(((69.0, 12.2), (80.5, 12.5), (92.0, 12.5))):
        winter_street_tree(g.child((gx_t, gy_t, 0.15)), Random(220 + idx_gt), m.bark, m.twig, scale=1.08, fine_branches=True)
    evergreen_cypress(g.child((34.0, 22.0, 0.16)), Random(229), m.bark, pine_mats, height=7.8, radius=1.55)

    # 2B. HAOHAI MANSION (`昊海大厦`, `w915293659`), 5TH ST NE CYLINDRICAL ROTUNDA (`N02-WJ-F/R`) & SOUTH RED-BRICK R&D
    hh_poly = osm_polys.get("w915293659") or _rot_box_poly(-13168.0, 14392.0, 22.0, 16.0, 24.5)
    _add_daytime_blind_core(n2, hh_poly, 0.9, 23.6, m, inset=0.42, floor_h=3.8, seed=204)
    n2.extrude_shapely(hh_poly, 0.14, 4.1, wall_mat=m.granite_mid)
    n2.extrude_shapely(_orient_ccw(hh_poly.buffer(-0.22)), 4.1, 23.8, wall_mat=m.glass_sapphire, top_mat=m.roof_dark)
    for fi_h in range(5):
        z_hh = 4.1 + fi_h * 3.92
        n2.extrude_shapely(hh_poly, z_hh, z_hh + 1.08, wall_mat=m.stone_grey)
    _add_poly_pilasters_world(n2, hh_poly, 4.1, 24.0, spacing=4.6, pw=0.68, pd=0.30, mat=m.stone_grey)
    n2.extrude_shapely(_orient_ccw(hh_poly.buffer(0.16)), 23.8, 24.5, wall_mat=m.stone_cream, top_mat=m.stone_cream)

    # NE Corner of Information Rd x 5th St Stepped 5F Off-White Stone L-Wing + Projecting 2F Curved Rotunda Drum (`海淀留学人员发展园`, `N02-WJ-F/R`) + White Monopole!
    rot_wing = _orient_ccw(Polygon([
        (-13189.0, 14378.0), (-13176.5, 14356.5), (-13149.5, 14368.5),
        (-13156.0, 14383.5), (-13175.0, 14375.5), (-13181.0, 14384.5),
    ]))
    _add_daytime_blind_core(n2, rot_wing, 0.9, 19.8, m, inset=0.40, floor_h=3.8, seed=205)
    n2.extrude_shapely(rot_wing, 0.14, 4.1, wall_mat=m.granite_mid)
    n2.extrude_shapely(_orient_ccw(rot_wing.buffer(-0.20)), 4.1, 20.0, wall_mat=m.glass_charcoal, top_mat=m.roof_dark)
    for fi_rw in range(5):
        z_rw = 0.8 + fi_rw * 3.82
        n2.extrude_shapely(rot_wing, z_rw, z_rw + 1.35, wall_mat=m.stone_cream)
    _add_poly_pilasters_world(n2, rot_wing, 0.8, 20.2, spacing=4.8, pw=0.82, pd=0.32, mat=m.stone_cream)
    n2.extrude_shapely(_orient_ccw(rot_wing.buffer(0.14)), 20.0, 20.7, wall_mat=m.stone_cream, top_mat=m.roof_dark)

    rot_x, rot_y = -13173.8, 14360.8
    n2.cylinder((rot_x, rot_y, 0.14), (rot_x, rot_y, 4.15), 7.6, m.granite_mid, segments=24)
    n2.cylinder((rot_x, rot_y, 4.15), (rot_x, rot_y, 9.65), 8.5, m.glass_charcoal, segments=26)
    n2.cylinder((rot_x, rot_y, 4.25), (rot_x, rot_y, 9.30), 7.9, m.blinds[0], segments=22)
    for zr_b, zh_b in ((4.15, 1.35), (7.85, 1.85)):
        n2.cylinder((rot_x, rot_y, zr_b), (rot_x, rot_y, zr_b + zh_b), 8.65, m.stone_cream, segments=26)
    _wrought_iron_fence_world(n2, m, [(-13186.0, 14360.0), (-13177.0, 14344.2), (-13152.0, 14355.2)])
    # Tall white telecom monopole behind rotunda (`N02-WJ-F` skyline!)
    n2.cylinder((-13163.5, 14378.0, 0.14), (-13163.5, 14378.0, 36.5), 0.42, m.pylon_white, segments=14, r2=0.18)
    for za_m in (30.5, 34.2):
        n2.cylinder((-13163.5, 14378.0, za_m - 0.35), (-13163.5, 14378.0, za_m + 0.35), 0.95, m.alu_silver, segments=12)

    # South side of Shangdi 5th St 5F Red-Brick R&D Building (`SD_03_axis` right & `N02-WJ-R`!)
    g.box((94.0, -25.5, 9.8), (74.0, 17.5, 19.3), m.brick_red)
    for fi in range(5):
        zf = 1.2 + fi * 3.7
        g.box((94.0, -16.65, zf + 2.95), (74.4, 0.28, 0.32), m.stone_cream)
        for kw in range(14):
            wx_s = 59.5 + kw * 5.2
            g.box((wx_s, -16.68, zf + 1.45), (1.92, 0.16, 2.08), m.stone_cream)
            g.quad((wx_s + 0.80, -16.58, zf + 0.54), (wx_s - 0.80, -16.58, zf + 0.54),
                   (wx_s - 0.80, -16.58, zf + 2.36), (wx_s + 0.80, -16.58, zf + 2.36), m.glass_sapphire)
    g.box((94.0, -25.5, 19.75), (75.0, 18.2, 0.65), m.stone_cream)

    # ------------------------------------------------------------------
    # 2C. SHANGDI 4TH ST (`H02-CX-F/R`, `H02-TC-F/R`, `H06-CY-F/R`):
    #     North `上地创新大厦` + Unbroken Green-Mesh Low Wall & South `上地科技综合楼` + White Monument!
    # ------------------------------------------------------------------
    inno = n2.child((-13037.5, 14087.5, 0.14), radians(24.0))
    inno.box((0.0, 0.0, 15.8), (28.0, 10.0, 31.6), m.podium_white)
    inno.box((11.9, 0.0, 16.4), (4.2, 10.2, 32.8), m.podium_white)
    inno.box((-1.6, 0.0, 15.0), (18.8, 9.2, 20.4), m.blinds[0])
    for y_face in (-5.06, 5.06):
        inno.box((-1.6, y_face, 15.0), (19.6, 0.14, 20.8), m.glass_sapphire)
        y_mull = -5.16 if y_face < 0 else 5.16
        for km_i in range(-3, 4):
            inno.box((-1.6 + km_i * 2.8, y_mull, 15.0), (0.24, 0.10, 20.8), m.podium_white)
        for kz_i in range(5):
            inno.box((-1.6, y_mull, 6.8 + kz_i * 4.1), (19.6, 0.10, 0.24), m.podium_white)

    # Full unclipped 5F Silver-Aluminum & Dark-Ribbon-Glass Innovation East Building (`H02-CX-F/R` & `H06-CY-R`!)
    w915_poly = _orient_ccw(Polygon([
        (-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02), (-13017.17, 14096.14),
        (-12957.17, 14122.36), (-12967.71, 14145.85), (-12996.79, 14133.77), (-13011.91, 14168.65),
    ]))
    _add_daytime_blind_core(n2, w915_poly, 1.0, 17.3, m, inset=0.42, floor_h=3.6, seed=208)
    n2.extrude_shapely(w915_poly, 0.14, 1.10, wall_mat=m.alu_silver)
    n2.extrude_shapely(_orient_ccw(w915_poly.buffer(-0.18)), 1.10, 17.35, wall_mat=m.glass_charcoal, top_mat=m.roof_dark)
    n2.extrude_shapely(w915_poly, 3.00, 4.15, wall_mat=m.steel_dark)
    for fi_g in range(3):
        zfg = 4.15 + fi_g * 3.60
        n2.extrude_shapely(w915_poly, zfg, zfg + 1.15, wall_mat=m.alu_silver)
        n2.extrude_shapely(w915_poly, zfg + 3.05, zfg + 3.60, wall_mat=m.alu_silver)
    n2.extrude_shapely(w915_poly, 17.35, 17.70, wall_mat=m.alu_silver, top_mat=m.roof_dark)
    _add_poly_pilasters_world(n2, w915_poly, 0.14, 17.6, spacing=4.2, pw=1.25, pd=0.26, mat=m.alu_silver)

    # Continuous UNBROKEN Low Concrete Plinth + Dark-Green Wire-Mesh Fence all along North Side of 4th St (`H02-CX-F/R`!)
    _green_mesh_low_wall_world(n2, m, [(-13068.6, 14106.5), (-13049.5, 14063.1), (-12936.5, 14111.5), (-12945.0, 14132.0)])

    # NE Corner of 4th St x Chuangye Rd Campus Wrought-Iron Wall + White Stone Flower Urns (`H06-CY-F/R`!)
    _wrought_iron_fence_world(n2, m, [(-12904.0, 14162.0), (-12914.5, 14122.0), (-12872.0, 14140.5)], with_hedge=True)
    for ux_f, uy_f in ((-12916.2, 14119.5), (-12914.4, 14120.4)):
        n2.cylinder((ux_f, uy_f, 0.15), (ux_f, uy_f, 0.42), 0.22, m.podium_white, segments=10, r2=0.34)
        n2.cylinder((ux_f, uy_f, 0.42), (ux_f, uy_f, 0.72), 0.38, m.podium_white, segments=12, r2=0.44)
        n2.cylinder((ux_f, uy_f, 0.70), (ux_f, uy_f, 0.86), 0.34, m.hedge_dark, segments=10)

    # South Side of Shangdi 4th St: 5-Story `上地科技综合楼` (`H02-TC-F/R`) + Cylindrical Drum + Folded Hedge + White Monument + Set-Back East Campus Fence!
    shichuang_keep = Polygon(SHICHUANG_TOWER_OSM + SHICHUANG_PODIUM_OSM).convex_hull.buffer(1.0)
    tc_poly = _orient_ccw(
        Polygon([_pt4(11.0, -30.5), _pt4(59.5, -30.5), _pt4(59.5, -15.8), _pt4(11.0, -15.8)]).difference(shichuang_keep)
    )
    _add_daytime_blind_core(n2, tc_poly, 1.4, 17.1, m, inset=0.40, floor_h=3.35, seed=210)
    n2.extrude_shapely(tc_poly, 0.14, 7.05, wall_mat=m.stone_rustic)
    for z_w1 in (1.45, 4.25):
        n2.extrude_shapely(_orient_ccw(tc_poly.buffer(-0.18)), z_w1, z_w1 + 1.80, wall_mat=m.glass_sapphire)
    fh_tc = 3.40
    for fi_t in range(3):
        zf0 = 7.05 + fi_t * fh_tc
        n2.extrude_shapely(tc_poly, zf0, zf0 + 1.15, wall_mat=m.brick_red)
        n2.extrude_shapely(_orient_ccw(tc_poly.buffer(-0.18)), zf0 + 1.15, zf0 + fh_tc - 0.18, wall_mat=m.glass_sky if fi_t == 2 else m.glass_sapphire)
        n2.extrude_shapely(tc_poly, zf0 + fh_tc - 0.18, zf0 + fh_tc, wall_mat=m.brick_red)
    n2.extrude_shapely(_orient_ccw(tc_poly.buffer(0.14)), 17.25, 17.85, wall_mat=m.stone_rustic, top_mat=m.roof_dark)
    _wrought_iron_fence_world(n2, m, [_pt4(61.5, -9.8), _pt4(118.0, -9.8)], with_hedge=True)
    # Orange `P` curbside parking tariff sign on 4th St north sidewalk (`H02-CX-F` foreground left, >= 8.2m from camera!)
    p4_sg = n2.child((*_pt4(73.2, 6.35), 0.15), YAW4)
    p4_sg.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.25), 0.035, m.alu_silver, segments=8)
    p4_sg.box((0.0, -0.04, 1.85), (0.48, 0.05, 0.86), m.sign_orange)
    p4_sg.text_3d("P", (0.0, -0.08, 2.02), 0.28, m.sign_white, depth=0.015)

    cx_cyl, cy_cyl = _pt4(24.4, -15.3)
    n2.cylinder((cx_cyl, cy_cyl, 7.05), (cx_cyl, cy_cyl, 17.55), 2.55, m.glass_sky, segments=18)
    n2.cylinder((cx_cyl, cy_cyl, 7.15), (cx_cyl, cy_cyl, 17.20), 2.15, m.blinds[1], segments=14)
    for fi_c in range(4):
        zc_r = 7.05 + fi_c * fh_tc
        n2.cylinder((cx_cyl, cy_cyl, zc_r - 0.06), (cx_cyl, cy_cyl, zc_r + 0.06), 2.62, m.alu_silver, segments=18)

    s4_sc = n2.child((P4_0[0], P4_0[1], 0.0), YAW4)
    s4_sc.box((34.2, -15.1, 2.05), (8.6, 1.4, 3.80), m.glass_shop)
    s4_sc.box((34.2, -13.65, 4.08), (9.4, 3.85, 0.22), m.steel_dark)
    s4_sc.box((34.2, -13.65, 4.22), (9.5, 3.92, 0.08), m.alu_silver)
    for d_rod in (30.4, 32.9, 35.5, 38.0):
        s4_sc.beam((d_rod, -15.45, 5.75), (d_rod, -12.15, 4.22), 0.05, 0.05, m.alu_bright)
    # Right-angle-folded evergreen hedge & white `上地科技综合楼` monument stone (`H02-TC-F/R`!)
    for h_ln in (
        LineString([_pt4(15.2, -8.92), _pt4(29.4, -8.92), _pt4(29.4, -12.55)]),
        LineString([_pt4(38.0, -12.55), _pt4(38.0, -8.92), _pt4(56.0, -8.92)]),
    ):
        n2.extrude_shapely(_orient_ccw(h_ln.buffer(0.42, cap_style=2)), 0.145, 0.94, wall_mat=m.hedge_dark, top_mat=m.hedge_dark)
    mon = s4_sc.child((40.5, -10.45, 0.145), 0.18)
    mon.box((0.0, 0.0, 0.16), (2.90, 0.85, 0.32), m.stone_rustic)
    mon.box((0.0, 0.0, 0.74), (2.65, 0.56, 0.86), m.podium_white)
    mon.text_3d("上地科技综合楼", (0.0, 0.30, 0.78), 0.25, m.granite_black, local_yaw=pi, max_width=2.35, depth=0.025)
    mon.text_3d("上地科技综合楼", (0.0, -0.30, 0.78), 0.25, m.granite_black, local_yaw=0.0, max_width=2.35, depth=0.025)
    for d_gate in (30.6, 36.8):
        s4_sc.box((d_gate, -11.35, 0.72), (0.34, 0.38, 1.16), m.granite_black)
    for ks_b in range(6):
        s4_sc.box((31.1 + (ks_b + 0.5) * 0.86, -11.35, 1.04), (0.86, 0.06, 0.08), m.sign_red if ks_b % 2 == 0 else m.sign_white)

    # ------------------------------------------------------------------
    # 2D. SHANGDI 6TH ST x INFORMATION RD GLASS CORNER TRIO (`H02-LJ-F/R`)
    # ------------------------------------------------------------------
    sd6_yaw = math.atan2(14597.5 - 14557.2, -13352.0 - (-13440.7))

    # (i) NW Corner `弘源首著大厦` (`w910718286`, 8F white architectural portal frame + sky-blue `curtain_glass` + red 1F columns!)
    hy_poly = _orient_ccw(Polygon([
        (-13451.0, 14579.0), (-13440.7, 14557.2), (-13376.2, 14586.3),
        (-13352.0, 14597.5), (-13364.0, 14624.0), (-13438.0, 14590.5),
    ]))
    _add_daytime_blind_core(n2, hy_poly, 4.6, 27.6, m, inset=0.45, floor_h=3.3, seed=212)
    n2.extrude_shapely(hy_poly, 0.14, 4.60, wall_mat=m.steel_dark)
    n2.extrude_shapely(_orient_ccw(hy_poly.buffer(-0.22)), 4.60, 27.60, wall_mat=m.glass_sky, top_mat=m.roof_dark)
    n2.extrude_shapely(hy_poly, 27.60, 28.80, wall_mat=m.podium_white, top_mat=m.podium_white)

    hy_sc = n2.child((-13353.5, 14598.2, 0.14), sd6_yaw)
    hy_sc.box((-48.0, 1.35, 14.5), (4.6, 2.8, 29.0), m.podium_white)
    hy_sc.box((-3.2, 12.0, 14.9), (6.4, 24.2, 29.8), m.podium_white)
    hy_sc.box((-25.5, 0.60, 28.2), (49.5, 1.4, 1.50), m.podium_white)
    for idx_ch, ch in enumerate("弘源首著大厦"):
        hy_sc.text_3d(ch, (-3.1, -0.15, 24.8 - idx_ch * 1.35), 0.72, m.steel_dark, max_width=1.2, depth=0.04)
    for kx_m in range(11):
        hy_sc.box((-45.5 + kx_m * 3.90, -0.05, 15.9), (0.14, 0.18, 22.8), m.alu_silver)
    for fi_hg in range(7):
        z1_g = 4.65 + fi_hg * 3.25 + 2.95
        hy_sc.box((-26.0, -0.05, z1_g + 0.15), (39.4, 0.20, 0.28), m.alu_silver)
    hy_sc.box((-25.5, -1.15, 4.45), (39.8, 2.50, 0.24), m.steel_dark)
    for kx_col in range(6):
        hy_sc.cylinder((-42.5 + kx_col * 6.8, -0.95, 0.02), (-42.5 + kx_col * 6.8, -0.95, 4.35), 0.32, m.sign_red, segments=12)

    # (ii) NE Corner `上地研华科技大厦` (`w910718288`, 9F white spandrels & mint-blue glass corner tower behind wrought-iron fence!)
    yh_poly = _orient_ccw(Polygon([
        (-13302.0, 14668.0), (-13290.3, 14665.2), (-13278.0, 14626.5),
        (-13245.0, 14641.0), (-13262.0, 14682.0),
    ]))
    _add_daytime_blind_core(n2, yh_poly, 4.2, 28.0, m, inset=0.42, floor_h=3.4, seed=214)
    n2.extrude_shapely(yh_poly, 0.14, 4.2, wall_mat=m.podium_white)
    n2.extrude_shapely(_orient_ccw(yh_poly.buffer(-0.20)), 4.2, 28.0, wall_mat=m.glass_mint, top_mat=m.roof_dark)
    for fi_y in range(7):
        zfy = 4.2 + fi_y * 3.4
        n2.extrude_shapely(yh_poly, zfy, zfy + 1.05, wall_mat=m.podium_white)
    n2.extrude_shapely(_orient_ccw(yh_poly.buffer(0.14)), 28.0, 28.8, wall_mat=m.podium_white, top_mat=m.podium_white)
    yh_sc = n2.child((-13279.0, 14627.5, 0.14), sd6_yaw)
    yh_sc.box((4.2, 5.2, 15.6), (11.2, 10.6, 31.2), m.podium_white)
    _pane(yh_sc, 4.2, -0.14, 4.2, 7.6, 23.0, m.glass_mint)
    yh_sc.quad((-1.42, 8.8, 4.2), (-1.42, 1.4, 4.2), (-1.42, 1.4, 27.2), (-1.42, 8.8, 27.2), m.glass_mint)
    _entrance_canopy_world(n2, m, -13274.5, 14624.0, math.degrees(sd6_yaw), width=6.8, depth=2.1)

    # (iii) SE Corner `自主创新大厦`西楼 (`w911133300`, 7F ochre & sky-blue curtain glass + chamfered NW glass drum!)
    zz_poly = _orient_ccw(Polygon([
        (-13272.5, 14559.0), (-13256.0, 14523.5), (-13218.0, 14540.5),
        (-13234.0, 14579.5), (-13264.0, 14567.0),
    ]))
    _add_daytime_blind_core(n2, zz_poly, 4.0, 24.7, m, inset=0.40, floor_h=3.45, seed=216)
    n2.extrude_shapely(zz_poly, 0.14, 4.0, wall_mat=m.stone_rustic)
    n2.extrude_shapely(_orient_ccw(zz_poly.buffer(-0.18)), 4.0, 24.7, wall_mat=m.glass_sky, top_mat=m.roof_dark)
    for fi_z in range(6):
        zfz = 4.0 + fi_z * 3.45
        n2.extrude_shapely(zz_poly, zfz, zfz + 1.10, wall_mat=m.gaoli_ochre)
    n2.extrude_shapely(_orient_ccw(zz_poly.buffer(0.14)), 24.7, 25.3, wall_mat=m.stone_cream, top_mat=m.stone_cream)
    n2.cylinder((-13266.8, 14564.2, 0.14), (-13266.8, 14564.2, 25.4), 3.8, m.glass_sky, segments=18)
    n2.cylinder((-13266.8, 14564.2, 0.25), (-13266.8, 14564.2, 25.0), 3.35, m.blinds[2], segments=14)
    n2.cylinder((-13266.8, 14564.2, 25.4), (-13266.8, 14564.2, 25.9), 3.95, m.gaoli_ochre, segments=18)

    # 6th St NE wrought-iron fence, SE evergreen hedge & 5th-to-6th St campus gate stations
    _wrought_iron_fence_world(n2, m, [(-13308.5, 14636.0), (-13292.0, 14603.5), (-13254.0, 14620.5)])
    se6_hedge = _orient_ccw(LineString([(-13276.0, 14568.5), (-13284.5, 14581.5), (-13252.0, 14596.0)]).buffer(0.45, cap_style=2))
    n2.extrude_shapely(se6_hedge, 0.145, 0.96, wall_mat=m.hedge_dark, top_mat=m.hedge_dark)
    _campus_gate_station_world(n2, m, -13269.0, 14411.8, -155.5, "开拓科技园")
    _campus_gate_station_world(n2, m, -13233.0, 14480.4, 24.5, "自主创新西院")


# ============================================================================
# NODE 3 (`shangdi-ten`): HUIHUANG INTERNATIONAL PLAZA (`辉煌国际广场`) & 9TH ST T-JUNCTION
# ============================================================================

P10_0 = (-13866.44, 15596.41)
P10_1 = (-13688.50, 15651.28)
YAW10 = math.atan2(P10_1[1] - P10_0[1], P10_1[0] - P10_0[0])


def _build_huihuang_stepped_tower(
    scope: Any,
    m: SimpleNamespace,
    osm_pts: Sequence[Tuple[float, float]],
    z_base: float,
    z_step: float,
    z_top: float,
    n_lower: int,
    n_upper: int,
    seed: int,
) -> None:
    poly = _orient_ccw(Polygon(osm_pts))
    scope.extrude_shapely(poly, 0.14, z_base, wall_mat=m.granite_charcoal)
    _add_daytime_blind_core(scope, poly, z_base, z_step, m, inset=0.46, floor_h=(z_step - z_base) / max(1, n_lower), seed=seed)
    scope.extrude_shapely(_orient_ccw(poly.buffer(-0.22)), z_base, z_step, wall_mat=m.glass_charcoal, top_mat=m.roof_dark)

    fh_lo = (z_step - z_base) / max(1, n_lower)
    for fi in range(n_lower):
        zf = z_base + fi * fh_lo
        scope.extrude_shapely(poly, zf, zf + 0.86, wall_mat=m.granite_charcoal)
    _add_poly_pilasters_world(scope, poly, z_base, z_step, spacing=3.6, pw=0.56, pd=0.38, mat=m.granite_mid, sub_mullion_mat=m.mullion_silver)
    scope.extrude_shapely(_orient_ccw(poly.buffer(0.18)), z_step, z_step + 0.75, wall_mat=m.stone_grey, top_mat=m.stone_grey)

    poly_up = _orient_ccw(poly.buffer(-2.2, join_style=2))
    if poly_up.is_empty:
        poly_up = _orient_ccw(poly.buffer(-0.8, join_style=2))
    _add_daytime_blind_core(scope, poly_up, z_step + 0.75, z_top, m, inset=0.44, floor_h=(z_top - z_step - 0.75) / max(1, n_upper), seed=seed + 1)
    scope.extrude_shapely(_orient_ccw(poly_up.buffer(-0.20)), z_step + 0.75, z_top, wall_mat=m.glass_charcoal, top_mat=m.roof_dark)

    fh_up = (z_top - (z_step + 0.75)) / max(1, n_upper)
    for fi in range(n_upper):
        zf = z_step + 0.75 + fi * fh_up
        scope.extrude_shapely(poly_up, zf, zf + 0.82, wall_mat=m.granite_charcoal)
    _add_poly_pilasters_world(scope, poly_up, z_step + 0.75, z_top, spacing=3.6, pw=0.48, pd=0.34, mat=m.granite_mid, sub_mullion_mat=m.mullion_silver)
    scope.extrude_shapely(_orient_ccw(poly_up.buffer(0.16)), z_top, z_top + 0.85, wall_mat=m.stone_grey, top_mat=m.roof_dark)

    poly_cr = _orient_ccw(poly_up.buffer(-2.0, join_style=2))
    if not poly_cr.is_empty:
        scope.extrude_shapely(poly_cr, z_top + 0.85, z_top + 4.05, wall_mat=m.glass_charcoal, top_mat=m.roof_dark)
        _add_poly_pilasters_world(scope, poly_cr, z_top + 0.85, z_top + 4.05, spacing=3.6, pw=0.42, pd=0.30, mat=m.granite_mid)
        scope.extrude_shapely(_orient_ccw(poly_cr.buffer(0.14)), z_top + 4.05, z_top + 4.75, wall_mat=m.granite_mid, top_mat=m.roof_dark)


def _build_skybridge(s10: Any, m: SimpleNamespace, pt_a: Tuple[float, float], pt_b: Tuple[float, float], z_bot: float = 12.4, z_top: float = 17.2, width: float = 4.5) -> None:
    dx, dy = pt_b[0] - pt_a[0], pt_b[1] - pt_a[1]
    span, yaw = hypot(dx, dy), math.atan2(dy, dx)
    br = s10.child((pt_a[0], pt_a[1], 0.0), yaw)
    mid_h = 0.5 * (z_bot + z_top)
    br.box((0.5 * span, 0.0, z_bot + 0.34), (span, width, 0.68), m.granite_charcoal)
    br.box((0.5 * span, 0.0, z_top - 0.30), (span + 0.2, width + 0.28, 0.60), m.granite_mid)
    br.box((0.5 * span, 0.0, z_bot - 0.01), (span * 0.72, 1.1, 0.04), m.lobby_warm)
    n_m = max(3, int(round(span / 3.4)))
    for sy in (-0.5 * width + 0.12, 0.5 * width - 0.12):
        br.box((0.5 * span, sy, mid_h), (span - 0.4, 0.12, z_top - z_bot - 1.15), m.glass_clear)
        for km in range(n_m + 1):
            br.box((km * (span / n_m), sy, mid_h), (0.34, 0.28, z_top - z_bot - 0.4), m.granite_mid)


def build_node_3_shangdi_ten_huihuang(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    n3 = ir.batch("node3_huihuang_10th_9th", category="core")
    s10 = n3.child((P10_0[0], P10_0[1], 0.0), YAW10)
    bz = 0.14

    # ------------------------------------------------------------------
    # 3A. HUIHUANG INTERNATIONAL PLAZA U-SHAPED PODIUM, STONE REVEAL SEAMS & 3D STOREFRONTS (`SD_02_facade`, `SD_detail_03`, `H03-SJ-F/R`)
    # ------------------------------------------------------------------
    s10.box((29.0, 31.75, 11.2), (26.0, 20.5, 22.2), m.granite_charcoal)
    s10.box((49.0, 31.75, 9.2), (14.0, 20.5, 18.2), m.granite_charcoal)
    for bi in range(6):
        px = 18.5 + bi * 7.0
        zh_p = 22.2 if px < 42.0 else 18.2
        s10.box((px, 21.32, 0.5 * zh_p + 0.1), (1.10, 0.42, zh_p), m.granite_mid)
        s10.box((px + 0.56, 21.28, 0.5 * zh_p + 0.1), (0.05, 0.46, zh_p), m.stone_seam)
        if bi < 5:
            cx = px + 3.5
            zt_g = 21.0 if cx < 42.0 else 17.2
            _pane(s10, cx, 21.75, 4.4, 5.2, zt_g - 4.4, m.blinds[bi % len(m.blinds)])
            _pane(s10, cx, 21.42, 4.4, 5.4, zt_g - 4.4, m.glass_charcoal)
            for dx_m in (-0.92, 0.92):
                s10.box((cx + dx_m, 21.38, 0.5 * (4.4 + zt_g)), (0.12, 0.16, zt_g - 4.4), m.steel_dark)
            for z_sp in (8.2, 12.2, 16.2) if cx < 42.0 else (8.2, 12.2):
                s10.box((cx, 21.36, z_sp), (5.5, 0.30, 0.85), m.granite_charcoal)

    s10.box((48.5, 20.1, 4.35), (14.2, 2.8, 0.52), m.granite_mid)
    s10.box((44.8, 18.75, 3.92), (6.6, 0.36, 0.78), m.sign_dark)
    s10.text_3d("星巴克 STARBUCKS", (44.8, 18.52, 3.92), 0.36, m.sign_white, max_width=6.0, depth=0.03)
    s10.box((52.0, 18.75, 3.92), (6.6, 0.36, 0.78), m.sign_red)
    s10.text_3d("肯德基 KFC", (52.0, 18.52, 3.92), 0.40, m.sign_white, max_width=5.8, depth=0.03)
    s10.box((32.5, 21.10, 3.95), (13.6, 0.38, 0.84), m.sign_dark)
    s10.text_3d("辉煌国际 · 商务美食街", (32.5, 20.86, 3.95), 0.42, m.sign_gold, max_width=12.4, depth=0.035)
    for sx_cp in (42.0, 48.5, 55.0):
        s10.box((sx_cp, 19.0, 2.15), (0.68, 0.68, 4.02), m.granite_charcoal)

    # Angled West-to-Center Podium Wing (`地下车库入口`, `招商银行 · 24H自助`, `美食广场 · 精品咖啡`)
    ang_yaw = math.atan2(33.0 - 21.5, 74.0 - 56.0)
    ang_len = hypot(74.0 - 56.0, 33.0 - 21.5)
    aw = s10.child((56.0, 21.5, 0.0), ang_yaw)
    aw.box((0.5 * ang_len, 6.5, 11.4), (ang_len, 13.0, 14.2), m.granite_charcoal)
    aw.box((4.6, 6.5, 2.15), (7.6, 12.5, 4.10), m.granite_black)
    aw.box((15.0, 6.5, 2.15), (11.2, 12.5, 4.10), m.lobby_wall)
    bay_am = ang_len / 6.0
    for ka in range(7):
        xa = ka * bay_am
        aw.box((xa, -0.14, 9.6), (0.72, 0.36, 17.6), m.granite_mid)
        aw.box((xa + 0.37, -0.16, 9.6), (0.04, 0.40, 17.6), m.stone_seam)
        if ka < 6:
            cxa = xa + 0.5 * bay_am
            _pane(aw, cxa, 0.30, 4.6, 2.5, 12.8, m.blinds[ka % len(m.blinds)])
            _pane(aw, cxa, -0.04, 4.6, 2.7, 13.0, m.glass_charcoal)
            for zs_a in (8.6, 12.8, 17.8):
                aw.box((cxa, -0.10, zs_a), (bay_am, 0.26, 0.78), m.granite_charcoal)
                aw.box((cxa, -0.14, zs_a + 0.40), (bay_am, 0.30, 0.04), m.stone_seam)
            if ka >= 2:
                _pane(aw, cxa, 0.12, 0.20, 2.56, 3.28, m.glass_shop)
    aw.box((bay_am, -0.20, 3.92), (2.0 * bay_am - 0.78, 0.32, 0.72), m.sign_white)
    aw.text_3d("地下车库入口", (bay_am, -0.39, 3.92), 0.34, m.sign_red, max_width=5.8, depth=0.03)
    aw.box((3.0 * bay_am, -0.20, 3.92), (2.0 * bay_am - 0.78, 0.32, 0.72), m.sign_red)
    aw.text_3d("招商银行 · 24H自助", (3.0 * bay_am, -0.39, 3.92), 0.32, m.sign_white, max_width=5.8, depth=0.03)
    aw.box((5.0 * bay_am, -0.20, 3.92), (2.0 * bay_am - 0.78, 0.32, 0.72), m.sign_dark)
    aw.text_3d("美食广场 · 精品咖啡", (5.0 * bay_am, -0.39, 3.92), 0.31, m.sign_white, max_width=5.8, depth=0.03)

    # Central 78m 1F-4F Dining & Retail Arcade Wing (`SD_detail_03`: stone reveal joints + 13 3D shopfronts!)
    cw_len = 78.0
    cw = s10.child((74.0, 33.0, 0.0), 0.0)
    cw.box((0.5 * cw_len, 10.6, 8.95), (cw_len, 12.8, 17.65), m.granite_charcoal)
    cw.box((0.5 * cw_len, 4.20, 2.25), (cw_len - 1.0, 0.28, 4.25), m.lobby_wall)
    cw.box((0.5 * cw_len, 2.20, 4.22), (cw_len - 1.2, 3.80, 0.12), m.lobby_warm)
    cw.box((0.5 * cw_len, 2.15, 11.2), (cw_len, 4.30, 13.4), m.granite_charcoal)
    cw.box((0.5 * cw_len, -1.15, 4.56), (cw_len + 0.8, 2.30, 0.36), m.granite_mid)
    cw.box((0.5 * cw_len, -2.55, 4.46), (cw_len + 0.4, 0.65, 0.08), m.glass_clear)

    n_cb = 13
    c_pitch = cw_len / n_cb
    brand_fascias = (
        ("肯德基 KFC", m.sign_red, m.sign_white),
        ("麦当劳 M", m.sign_red, m.haz_yellow),
        ("星巴克咖啡", m.sign_green, m.sign_white),
        ("辉煌国际大堂", m.sign_dark, m.sign_gold),
        ("7-ELEVEn", m.sign_orange, m.sign_white),
        ("罗森便利", m.sign_blue, m.sign_white),
        ("瑞幸咖啡", m.sign_dark, m.sign_white),
        ("吉野家", m.sign_red, m.sign_white),
        ("和合谷", m.sign_red, m.sign_white),
        ("赛百味", m.sign_green, m.haz_yellow),
    )
    for kb in range(n_cb + 1):
        xb = kb * c_pitch
        cw.box((xb, -0.14, 8.95), (0.88, 0.42, 17.65), m.granite_mid)
        cw.box((xb - 0.45, -0.16, 8.95), (0.04, 0.46, 17.65), m.stone_seam)
        cw.box((xb + 0.45, -0.16, 8.95), (0.04, 0.46, 17.65), m.stone_seam)
        if kb % 2 == 0:
            cw.box((xb, -1.95, 2.26), (0.62, 0.62, 4.24), m.granite_charcoal)
        if kb < n_cb:
            cxb = xb + 0.5 * c_pitch
            _pane(cw, cxb, 0.32, 4.78, 4.6, 12.2, m.blinds[kb % len(m.blinds)])
            _pane(cw, cxb, -0.03, 4.78, 4.9, 12.42, m.glass_charcoal)
            for dx_cm in (-0.82, 0.82):
                cw.box((cxb + dx_cm, -0.06, 10.99), (0.11, 0.14, 12.4), m.steel_dark)
            for zs_c in (8.50, 12.65, 17.35):
                cw.box((cxb, -0.10, zs_c), (c_pitch - 0.88, 0.30, 0.82), m.granite_charcoal)
                cw.box((cxb, -0.15, zs_c + 0.42), (c_pitch, 0.36, 0.04), m.stone_seam)
            _pane(cw, cxb, 0.22, 0.24, 4.90, 3.41, m.glass_shop)
            b_txt, b_bg, b_fg = brand_fascias[kb % len(brand_fascias)]
            cw.box((cxb, -2.26, 4.02), (c_pitch - 1.04, 0.26, 0.62), b_bg)
            cw.text_3d(b_txt, (cxb, -2.41, 4.02), 0.33, b_fg, max_width=4.2, depth=0.03)
            if kb < 6:
                storefront_display(
                    cw.child((cxb, 0.55, bz), 0.0),
                    min(3.8, c_pitch - 1.5),
                    kb + 1,
                    m.granite_mid,
                    m.lobby_warm,
                    m.wood_counter,
                    (m.sign_red, m.sign_blue, m.haz_yellow, m.stone_cream),
                )

    for sp_pl in (84.0, 108.0, 132.0):
        s10.box((sp_pl, 28.2, bz + 0.30), (7.6, 1.35, 0.60), m.granite_mid)
        s10.box((sp_pl, 28.2, bz + 0.78), (7.0, 0.95, 0.42), m.hedge_dark)

    # `辉煌国际广场` Grey Granite Monument Wall, 3 Stainless Flagpoles, Skybridges, Fence & Boom Barrier!
    s10.box((89.5, 17.90, bz + 0.09), (12.2, 1.44, 0.18), m.granite_charcoal)
    s10.box((89.5, 17.55, bz + 0.96), (11.6, 0.56, 1.80), m.stone_grey)
    s10.box((89.5, 17.55, bz + 1.91), (11.8, 0.66, 0.10), m.granite_mid)
    s10.text_3d("辉煌国际广场", (90.4, 17.23, bz + 1.08), 0.54, m.sign_white, max_width=8.6, depth=0.04)
    for sf_pole in (86.0, 89.5, 93.0):
        s10.cylinder((sf_pole, 18.30, bz + 0.18), (sf_pole, 18.30, bz + 12.75), 0.072, m.alu_bright, segments=10, r2=0.036)

    _build_skybridge(s10, m, (53.5, 24.0), (76.5, 33.4), z_bot=12.4, z_top=17.2, width=4.4)
    _build_skybridge(s10, m, (148.0, 35.0), (158.0, 29.5), z_bot=11.8, z_top=16.8, width=4.6)

    for fs0, fs1 in ((18.0, 63.8), (75.2, 176.0)):
        n_fp = max(2, int(round((fs1 - fs0) / 4.2)))
        step_f = (fs1 - fs0) / n_fp
        s10.box((0.5 * (fs0 + fs1), 16.0, bz + 0.65), (fs1 - fs0, 0.06, 0.06), m.steel_dark)
        s10.box((0.5 * (fs0 + fs1), 16.0, bz + 1.25), (fs1 - fs0, 0.06, 0.06), m.steel_dark)
        for kf in range(n_fp + 1):
            xf = fs0 + kf * step_f
            s10.box((xf, 16.0, bz + 0.68), (0.10, 0.10, 1.36), m.steel_dark)
            if kf < n_fp:
                for rf in range(1, 7):
                    s10.box((xf + rf * (step_f / 7.0), 16.0, bz + 0.66), (0.035, 0.035, 1.24), m.steel_dark)
    s10.box((66.8, 23.2, bz + 1.20), (2.1, 2.3, 2.40), m.granite_mid)
    s10.box((69.4, 18.2, bz + 0.55), (0.36, 0.36, 1.10), m.haz_yellow)
    for kz_b in range(9):
        s10.box((69.4, 18.2, bz + 1.32 + kz_b * 0.45), (0.14, 0.22, 0.44), m.haz_yellow if kz_b % 2 == 0 else m.sign_dark)
    # Blue `出口 EXIT` & `行人禁行` forecourt signs (`SD_02_facade`, `SD_detail_03`)
    for ex_x, ex_txt in ((65.6, "机动车通道"), (74.2, "出口 EXIT")):
        s10.box((ex_x, 16.4, bz + 0.72), (0.88, 0.08, 0.92), m.sign_blue)
        s10.text_3d(ex_txt, (ex_x, 16.33, bz + 0.76), 0.16, m.sign_white, max_width=0.80, depth=0.015)

    # 2F illuminated corner restaurant signboards on East Tower Podium (`麦当劳` & `肯德基`)
    s10.box((162.5, 18.85, 4.10), (8.2, 0.34, 0.86), m.sign_red)
    s10.text_3d("M 麦当劳餐厅", (162.5, 18.63, 4.10), 0.44, m.haz_yellow, max_width=7.4, depth=0.035)
    s10.box((176.5, 18.85, 4.10), (8.2, 0.34, 0.86), m.sign_green)
    s10.text_3d("星巴克臻选", (176.5, 18.63, 4.10), 0.42, m.sign_white, max_width=7.4, depth=0.035)
    s10.text_3d("辉煌国际", (174.0, 23.10, 65.8), 1.95, m.sign_red, max_width=14.0, bold=True, depth=0.14)

    # Horizon Cable-Stayed A-Pylon Accent on Western Horizon (`H03-SJ-R` looking west) & East Cross-Expressway Overpass (`SD_02_axis` looking east)
    w_pyl = n3.child((-14235.0, 15510.0, 0.0), YAW10)
    w_pyl.box((0.0, 0.0, 9.6), (14.0, 110.0, 1.5), m.viaduct_conc)
    for s_wl in (-1, 1):
        w_pyl.beam((0.0, s_wl * 7.4, 0.0), (0.0, s_wl * 1.1, 38.0), 2.4, 3.0, m.pylon_white)
        w_pyl.beam((0.0, s_wl * 0.9, 37.5), (0.0, s_wl * 0.7, 66.0), 1.5, 3.0, m.pylon_white)
    w_pyl.box((0.0, 0.0, 24.0), (3.2, 8.2, 1.6), m.pylon_shade)
    for ci_w in range(10):
        za_w = 40.0 + ci_w * 2.4
        dx_w = 14.0 + ci_w * 3.8
        for sgn_w in (-1.0, 1.0):
            w_pyl.cylinder((0.0, 0.0, za_w), (sgn_w * dx_w, 0.0, 10.4), 0.09, m.stay_cable, segments=6)

    # 3B. HUIHUANG INTERNATIONAL STEPPED 20F HIGH-RISE OFFICE TOWERS (`w690228444/445/446`, `w284596729`, East Slab & West Wing)
    _build_huihuang_stepped_tower(
        n3, m,
        [(-13866.30, 15648.87), (-13862.99, 15631.17), (-13817.94, 15643.44), (-13820.57, 15662.23), (-13862.54, 15656.79)],
        z_base=18.0, z_step=53.0, z_top=72.5, n_lower=10, n_upper=5, seed=301,
    )
    _build_huihuang_stepped_tower(
        n3, m,
        [(-13861.05, 15683.45), (-13850.71, 15676.25), (-13843.94, 15685.33), (-13831.22, 15675.29),
         (-13810.98, 15701.70), (-13824.67, 15711.09), (-13817.11, 15721.29), (-13826.28, 15727.02)],
        z_base=18.0, z_step=55.5, z_top=74.5, n_lower=11, n_upper=5, seed=303,
    )
    _build_huihuang_stepped_tower(
        n3, m,
        [(-13795.71, 15725.74), (-13790.78, 15707.50), (-13741.27, 15720.85), (-13746.79, 15740.41), (-13786.05, 15736.96)],
        z_base=18.0, z_step=52.0, z_top=71.5, n_lower=10, n_upper=5, seed=305,
    )
    _build_huihuang_stepped_tower(
        n3, m,
        [(-13701.76, 15701.63), (-13693.24, 15685.84), (-13650.12, 15699.18), (-13653.41, 15709.20), (-13671.39, 15720.27)],
        z_base=14.0, z_step=46.0, z_top=63.0, n_lower=9, n_upper=5, seed=307,
    )
    _build_huihuang_stepped_tower(
        n3, m,
        [(-13964.52, 15636.67), (-13944.14, 15634.62), (-13924.40, 15696.33), (-13878.41, 15763.83), (-13894.32, 15783.60), (-13950.0, 15710.0)],
        z_base=8.0, z_step=25.5, z_top=36.0, n_lower=5, n_upper=3, seed=309,
    )
    # East Forecourt Stepped Tower (`H03-SJ-F` center-right & `H03-SJ-R` upper-right!)
    s10.box((173.0, 31.0, 8.65), (38.0, 18.5, 17.0), m.granite_charcoal)
    s10.box((173.0, 20.3, 4.45), (38.6, 2.8, 0.42), m.granite_mid)
    s10.box((174.0, 31.5, 33.2), (32.8, 14.8, 31.6), m.blinds[2])
    s10.box((174.0, 31.5, 33.2), (34.0, 16.0, 32.0), m.glass_charcoal)
    for fi in range(9):
        zf_e = 17.6 + fi * 3.5
        s10.box((174.0, 31.5, zf_e + 0.45), (34.2, 16.2, 0.90), m.granite_charcoal)
    for km_e in range(9):
        s10.box((157.5 + km_e * 4.12, 23.38, 33.2), (0.48, 0.36, 32.0), m.granite_mid)
    s10.box((174.0, 31.5, 49.55), (34.8, 16.6, 0.70), m.stone_grey)
    s10.box((177.2, 32.6, 58.65), (25.5, 12.0, 17.2), m.blinds[0])
    s10.box((177.2, 32.6, 58.65), (26.5, 13.0, 17.5), m.glass_charcoal)
    for fi in range(5):
        s10.box((177.2, 32.6, 50.6 + fi * 3.4), (26.7, 13.2, 0.82), m.granite_charcoal)
    s10.box((177.2, 32.6, 67.75), (27.2, 13.6, 0.70), m.stone_grey)
    s10.box((179.0, 33.2, 69.95), (19.5, 9.8, 3.7), m.granite_mid)

    # Opposite South-Side Campus Fence + Translucent Blue Vaulted Bicycle Shelter (`SD_02_axis` right!)
    for sf0, sf1 in ((8.0, 115.5), (131.5, 224.0)):
        flen, fmid = sf1 - sf0, 0.5 * (sf0 + sf1)
        s10.box((fmid, -16.15, 0.34), (flen, 0.36, 0.42), m.stone_grey)
        s10.box((fmid, -16.75, 0.62), (flen - 0.4, 0.85, 0.96), m.hedge_dark)
        s10.box((fmid, -16.15, 1.56), (flen, 0.06, 0.06), m.steel_dark)
        n_sp = max(3, int(round(flen / 4.8)))
        for ks_p in range(n_sp + 1):
            s10.box((sf0 + ks_p * (flen / n_sp), -16.15, 0.92), (0.42, 0.42, 1.58), m.granite_mid)
    arch_pts = [(-15.0 + 1.55 * cos(pi * (0.12 + 0.76 * ka / 10)), 2.15 + 0.72 * sin(pi * (0.12 + 0.76 * ka / 10))) for ka in range(11)]
    for (y0_a, z0_a), (y1_a, z1_a) in zip(arch_pts, arch_pts[1:]):
        s10.quad((74.0, y0_a, z0_a), (98.0, y0_a, z0_a), (98.0, y1_a, z1_a), (74.0, y1_a, z1_a), m.glass_shed_blue)
    for kp_sh in range(6):
        xs_p = 74.5 + kp_sh * 4.6
        s10.cylinder((xs_p, -13.62, 0.15), (xs_p, -13.62, 2.40), 0.055, m.steel_dark, segments=8)
        s10.cylinder((xs_p, -16.38, 0.15), (xs_p, -16.38, 2.40), 0.055, m.steel_dark, segments=8)

    # ------------------------------------------------------------------
    # 3C. SHANGDI 9TH ST x CHUANGYE NORTH RD T-JUNCTION (`H03-JJ-F/R`, `(-13495, 15356)`)
    # ------------------------------------------------------------------
    # (i) South `融科融智` 5F Off-White Modern R&D Building + Unbroken South Campus Fence!
    rk_poly = _orient_ccw(Polygon([(-13548.0, 15298.0), (-13436.0, 15333.2), (-13441.5, 15315.8), (-13553.5, 15280.6)]))
    _add_daytime_blind_core(n3, rk_poly, 4.1, 18.9, m, inset=0.40, floor_h=3.7, seed=312)
    n3.extrude_shapely(rk_poly, 0.14, 4.10, wall_mat=m.podium_white)
    n3.extrude_shapely(_orient_ccw(rk_poly.buffer(-0.22)), 4.10, 18.90, wall_mat=m.glass_sapphire)
    for fi_r in range(4):
        zf_r = 4.10 + fi_r * 3.70
        n3.extrude_shapely(rk_poly, zf_r, zf_r + 1.15, wall_mat=m.podium_white)
    n3.extrude_shapely(rk_poly, 18.90, 20.65, wall_mat=m.podium_white, top_mat=m.roof_dark)
    _add_poly_pilasters_world(n3, rk_poly, 0.14, 20.65, spacing=7.2, pw=0.68, pd=0.28, mat=m.podium_white)
    rk_yaw = math.atan2(15333.2 - 15298.0, -13436.0 - (-13548.0))
    rk_sc = n3.child((-13504.0, 15311.8, 0.0), rk_yaw)
    rk_sc.text_3d("融科融智", (-2.5, 0.34, 19.65), 0.78, m.brick_red, local_yaw=pi, max_width=7.5, depth=0.05)
    _wrought_iron_fence_world(n3, m, [(-13376.0, 15374.2), (-13490.0, 15338.5), (-13616.0, 15299.2)], with_hedge=True)

    # (ii) NW Corner `数码科技广场` (`w366766942`) + Iconic Projecting Dark-Roofed SE Corner (`H03-JJ-R` left!)
    sm_poly = osm_polys.get("w366766942") or _orient_ccw(Polygon([
        (-13680.5, 15573.5), (-13644.4, 15469.6), (-13605.0, 15356.3),
        (-13540.3, 15380.4), (-13580.5, 15493.7), (-13616.5, 15595.2),
    ]))
    _add_daytime_blind_core(n3, sm_poly, 0.9, 30.4, m, inset=0.45, floor_h=3.7, seed=314)
    n3.extrude_shapely(sm_poly, 0.14, 0.85, wall_mat=m.granite_mid)
    n3.extrude_shapely(_orient_ccw(sm_poly.buffer(-0.22)), 0.85, 30.45, wall_mat=m.glass_sky, top_mat=m.roof_dark)
    n3.extrude_shapely(sm_poly, 4.00, 4.55, wall_mat=m.podium_white)
    for fi_s in range(7):
        zf_s = 4.55 + fi_s * 3.70
        n3.extrude_shapely(sm_poly, zf_s, zf_s + 0.78, wall_mat=m.podium_white)
    _add_poly_pilasters_world(n3, sm_poly, 0.14, 30.45, spacing=5.6, pw=0.76, pd=0.36, mat=m.podium_white, sub_mullion_mat=m.alu_silver)
    n3.extrude_shapely(_orient_ccw(sm_poly.buffer(0.18)), 30.45, 31.10, wall_mat=m.podium_white, top_mat=m.roof_dark)
    sm_c = n3.child((-13542.5, 15381.2, 0.14), math.atan2(15380.4 - 15356.3, -13540.3 - (-13605.0)))
    sm_c.box((0.0, 2.5, 16.4), (7.6, 6.2, 32.8), m.glass_sky)
    for sx_f in (-3.6, 3.6):
        sm_c.box((sx_f, 2.5, 16.8), (1.15, 6.5, 33.6), m.podium_white)
    sm_c.box((0.0, 2.2, 33.4), (8.6, 7.2, 0.55), m.steel_dark)

    # (iii) NE Corner `京蒙高科` 2F Dark-Granite SW Podium + 9F Warm-Stone Office Block (`H03-JJ-F` left & `H03-JJ-R` right!)
    jm_pod = _orient_ccw(Polygon([(-13480.5, 15372.5), (-13447.0, 15383.5), (-13454.0, 15403.5), (-13487.5, 15392.5)]))
    _add_daytime_blind_core(n3, jm_pod, 0.9, 8.0, m, inset=0.38, floor_h=3.6, seed=316)
    n3.extrude_shapely(jm_pod, 0.14, 0.85, wall_mat=m.granite_charcoal)
    n3.extrude_shapely(_orient_ccw(jm_pod.buffer(-0.22)), 0.85, 8.0, wall_mat=m.glass_charcoal)
    n3.extrude_shapely(jm_pod, 3.95, 4.75, wall_mat=m.granite_mid)
    n3.extrude_shapely(_orient_ccw(jm_pod.buffer(0.10)), 8.0, 8.70, wall_mat=m.granite_charcoal, top_mat=m.roof_dark)
    _add_poly_pilasters_world(n3, jm_pod, 0.14, 8.70, spacing=4.6, pw=0.64, pd=0.30, mat=m.granite_mid)

    jm_main = _orient_ccw(Polygon([(-13476.0, 15389.0), (-13426.0, 15405.5), (-13435.0, 15430.5), (-13485.0, 15414.0)]))
    _add_daytime_blind_core(n3, jm_main, 0.9, 33.4, m, inset=0.44, floor_h=3.65, seed=318)
    n3.extrude_shapely(jm_main, 0.14, 4.10, wall_mat=m.granite_mid)
    n3.extrude_shapely(_orient_ccw(jm_main.buffer(-0.22)), 4.10, 33.5, wall_mat=m.glass_sapphire, top_mat=m.roof_dark)
    for fi_jm in range(8):
        zf_jm = 4.10 + fi_jm * 3.68
        n3.extrude_shapely(jm_main, zf_jm, zf_jm + 0.96, wall_mat=m.stone_warm)
    _add_poly_pilasters_world(n3, jm_main, 4.10, 33.5, spacing=5.2, pw=0.70, pd=0.34, mat=m.stone_cream)
    n3.extrude_shapely(_orient_ccw(jm_main.buffer(0.16)), 33.5, 34.2, wall_mat=m.stone_cream, top_mat=m.roof_dark)


# ============================================================================
# NODE 4 (`shangdi-hub`): BEIJING QINGHE HSR STATION (`清河站`), G7 PORTAL & NORTH TRANSIT HUB
# ============================================================================

def _transparent_walkway_shelter(scope: Any, m: SimpleNamespace, wx: float, wy: float, yaw_deg: float, length: float = 14.0, label: str = "") -> None:
    sc = scope.child((wx, wy, 0.15), radians(yaw_deg))
    for kx_p in (-0.42 * length, -0.14 * length, 0.14 * length, 0.42 * length):
        sc.box((kx_p, 1.05, 1.60), (0.14, 0.14, 3.20), m.steel_dark)
    sc.box((0.0, 0.15, 3.26), (length, 2.55, 0.08), m.glass_clear)
    sc.box((0.0, 1.12, 3.28), (length + 0.2, 0.18, 0.16), m.steel_dark)
    sc.box((0.0, -1.06, 3.28), (length + 0.2, 0.16, 0.14), m.alu_silver)
    for kx_g in (-0.28 * length, 0.0, 0.28 * length):
        sc.box((kx_g, 1.05, 1.62), (0.26 * length, 0.04, 2.30), m.glass_clear)
    sc.box((0.0, 0.68, 0.46), (0.55 * length, 0.42, 0.06), m.alu_silver)
    if label:
        sc.box((-0.5 * length + 0.45, -0.25, 1.45), (0.52, 0.16, 2.50), m.sign_blue)
        sc.text_3d(label, (-0.5 * length + 0.45, -0.35, 2.15), 0.20, m.sign_white, max_width=0.45, depth=0.02)


def build_node_4_qinghe_hsr_hub(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    n4 = ir.batch("node4_qinghe_hsr_station_and_hub", category="core")
    # Multi-view stereo-calibrated Qinghe HSR Station frame (`H06-QH-F/R`, `H06-GJ-F/R`, `H06-ZY-F/R`)
    stn = n4.child((-12656.0, 14344.0, 0.0), radians(-61.23))

    # ------------------------------------------------------------------
    # 4A. WEST SQUARE (`西广场` — STRICTLY EAST OF SHANGDI EAST RD CURB! ZERO ROADWAY INTRUSION!):
    #     Stereo-triangulated North & South `清河站` Steles, SE Glass Elevator, Green Perimeter Fencing & Shelters
    # ------------------------------------------------------------------
    # East curb of Shangdi East Rd (`SDE_EAST_NB`) runs from (-12747, 14210) to (-12872, 14425).
    # Set West Plaza granite apron strictly >= 8.8m east of `SDE_EAST_NB` centerline so Shangdi East Rd asphalt is 100% open!
    west_plaza_poly = _orient_ccw(Polygon([
        (-12744.0, 14212.0),
        (-12662.0, 14252.0),
        (-12748.0, 14418.0),
        (-12852.0, 14396.0),
        (-12826.5, 14346.5),
        (-12776.5, 14261.2),
    ]))
    n4.extrude_shapely(west_plaza_poly, 0.0, 0.152, wall_mat=m.granite_mid, top_mat=m.granite_light)

    # Green wire-mesh perimeter plaza fencing along north & south ramp throats (`绿色站前围栏`, >= 11m east of cameras!)
    _green_mesh_low_wall_world(n4, m, [(-12738.0, 14214.0), (-12702.0, 14231.5)])
    _green_mesh_low_wall_world(n4, m, [(-12832.0, 14366.0), (-12844.0, 14390.0), (-12795.0, 14402.0)])

    # Stereo-Triangulated South & North White `清河站` Vertical Monument Steles (`(-12751.97, 14226.61)` & `(-12782.78, 14302.60)`)
    for st_wx, st_wy, st_yaw in ((-12751.97, 14226.61, -61.23), (-12782.78, 14302.60, -61.23)):
        stele = n4.child((st_wx, st_wy, 0.152), radians(st_yaw))
        stele.box((0.0, 0.0, 0.30), (2.60, 1.75, 0.60), m.viaduct_pier)
        stele.box((0.0, 0.0, 4.35), (1.58, 0.82, 7.60), m.hsr_roof_white)
        stele.cylinder((0.0, -0.41, 8.12), (0.0, 0.41, 8.12), 0.79, m.hsr_roof_white, segments=14)
        stele.box((-0.60, -0.43, 4.50), (0.15, 0.05, 6.70), m.sign_blue)
        for idx_ch, ch_txt in enumerate(("清", "河", "站")):
            stele.text_3d(ch_txt, (0.10, -0.46, 6.85 - idx_ch * 0.86), 0.58, m.sign_blue, max_width=1.05, depth=0.04)
            stele.text_3d(ch_txt, (-0.10, 0.46, 6.85 - idx_ch * 0.86), 0.58, m.sign_blue, local_yaw=pi, max_width=1.05, depth=0.04)

    # Stereo-Triangulated SE 2-Story White-Framed Clear-Glass Vertical Elevator Pavilion (`(-12744.51, 14214.26)`, `H06-QH-F` right & `H06-ZY-R` left!)
    se_el = n4.child((-12744.51, 14214.26, 0.152), radians(-61.23))
    se_el.box((0.0, 0.0, 0.25), (5.4, 5.0, 0.50), m.stone_cream)
    se_el.box((0.0, 0.0, 4.10), (4.4, 4.0, 7.30), m.glass_clear)
    se_el.box((0.0, 0.0, 7.85), (4.9, 4.5, 0.34), m.hsr_roof_white)
    for sx_ev in (-2.15, 0.0, 2.15):
        for sy_ev in (-1.95, 1.95):
            se_el.box((sx_ev, sy_ev, 4.10), (0.24, 0.24, 7.35), m.hsr_roof_white)
    for ze_ev in (2.65, 5.15, 7.65):
        se_el.box((0.0, 0.0, ze_ev), (4.55, 4.15, 0.20), m.hsr_roof_white)
    se_el.box((0.0, 0.2, 2.2), (1.9, 1.8, 3.8), m.alu_silver)

    for wx_wf, wy_wf, hd_txt, l1_txt, l2_txt in (
        (22.5, -88.0, "清河站西广场", "↑ 高铁进站口", "→ 地铁13号线"),
        (-23.5, -90.0, "交通导视", "← 公交枢纽", "↑ 西进站大厅"),
    ):
        wf = stn.child((wx_wf, wy_wf, 0.155), 0.0)
        wf.box((0.0, 0.0, 0.16), (1.08, 0.42, 0.32), m.viaduct_pier)
        wf.box((0.0, 0.0, 1.55), (0.86, 0.18, 2.46), m.steel_dark)
        wf.box((0.0, -0.10, 2.52), (0.84, 0.03, 0.42), m.sign_blue)
        wf.text_3d(hd_txt, (0.0, -0.13, 2.52), 0.14, m.sign_white, max_width=0.78, depth=0.015)
        wf.text_3d(l1_txt, (0.0, -0.13, 1.95), 0.13, m.sign_white, max_width=0.76, depth=0.015)
        wf.text_3d(l2_txt, (0.0, -0.13, 1.55), 0.12, m.sign_gold, max_width=0.76, depth=0.015)

    for sx_pl in (-32.0, 32.0):
        for ky_bed in (-78.0, -56.0):
            stn.box((sx_pl, ky_bed, 0.32), (15.0, 9.5, 0.34), m.stone_cream)
            stn.box((sx_pl, ky_bed, 0.52), (13.8, 8.4, 0.18), m.hedge_dark)

    # Blue `出口 ↑80m G7 京新高速` Guide Sign (`H06-GJ-F` left!)
    g7s = n4.child((-12801.5, 14328.0, 0.155), radians(-61.23))
    g7s.cylinder((-0.85, 0.0, 0.0), (-0.85, 0.0, 4.9), 0.08, m.alu_silver, segments=8)
    g7s.cylinder((0.85, 0.0, 0.0), (0.85, 0.0, 4.9), 0.08, m.alu_silver, segments=8)
    g7s.box((0.0, -0.05, 3.85), (2.45, 0.08, 2.55), m.sign_blue)
    g7s.text_3d("出口 ↑80m", (0.0, -0.11, 4.55), 0.28, m.sign_white, max_width=2.1, depth=0.02)
    g7s.text_3d("G7 京新高速", (0.0, -0.11, 3.65), 0.32, m.sign_white, max_width=2.2, depth=0.02)

    for px_k, py_k, wx_k, wy_k in ((-46.0, -68.0, 8.5, 4.2), (46.0, -52.0, 5.2, 4.5)):
        ksk = stn.child((px_k, py_k, 0.155), 0.0)
        ksk.box((0.0, 0.0, 1.85), (wx_k, wy_k, 3.55), m.glass_clear)
        ksk.box((0.0, 0.0, 3.68), (wx_k + 0.9, wy_k + 0.9, 0.22), m.steel_dark)
    for mx_t, my_t in ((-52.0, -56.0), (58.0, -44.0)):
        stn.cylinder((mx_t, my_t, 0.155), (mx_t, my_t, 30.5), 0.40, m.alu_silver, segments=12, r2=0.20)
        stn.cylinder((mx_t, my_t, 29.8), (mx_t, my_t, 30.3), 1.95, m.steel_dark, segments=16)
        stn.cylinder((mx_t, my_t, 29.65), (mx_t, my_t, 29.85), 1.75, m.lobby_warm, segments=16)

    # Transparent Curbside West Square Bus Shelters set cleanly on the East Sidewalk (`>= 12m` from all cameras!)
    _transparent_walkway_shelter(n4, m, -12761.0, 14236.0, 149.2, length=14.0, label="清河站西")
    _transparent_walkway_shelter(n4, m, -12792.5, 14288.0, 149.2, length=14.0, label="清河站西")
    _transparent_walkway_shelter(n4, m, -12828.5, 14350.0, 149.2, length=14.0, label="清河站西")

    # ------------------------------------------------------------------
    # 4B. G7 JINGXIN EXPRESSWAY STATION-FRONT VIADUCT, AMBER ACOUSTIC BARRIERS, PORTAL & DROP-OFF RAMPS
    # ------------------------------------------------------------------
    stn.box((0.0, -34.5, 6.72), (174.0, 12.8, 1.44), m.viaduct_conc)
    stn.box((0.0, -40.65, 7.72), (174.4, 0.68, 1.00), m.stone_cream)
    stn.box((0.0, -40.55, 9.05), (173.0, 0.16, 1.72), m.glass_amber)
    stn.box((0.0, -40.55, 9.96), (173.4, 0.28, 0.14), m.alu_silver)
    for kp_v in range(-24, 25):
        stn.box((kp_v * 3.55, -40.60, 9.05), (0.13, 0.30, 1.82), m.steel_dark)

    # Portal Piers framing the 42.8m-wide Central Pedestrian Underpass Portal (`桥下穿行门洞`)!
    for kx_vp in (-70.0, -46.0, -21.4, 21.4, 46.0, 70.0):
        pw = 2.40 if abs(abs(kx_vp) - 21.4) < 1.0 else 1.65
        for vy_p in (-37.8, -31.2):
            stn.box((kx_vp, vy_p, 3.05), (pw, 1.55, 5.85), m.viaduct_pier)
        stn.box((kx_vp, -34.5, 5.65), (pw + 0.45, 11.8, 0.76), m.viaduct_conc)

    stn.box((0.0, -34.5, 5.96), (39.6, 12.4, 0.08), m.hsr_roof_white)
    for kx_lt in (-14.0, -7.0, 0.0, 7.0, 14.0):
        stn.box((kx_lt, -34.5, 5.90), (4.2, 8.6, 0.06), m.concourse_glow)
    stn.box((0.0, -39.8, 5.52), (16.5, 0.36, 0.88), m.sign_blue)
    stn.text_3d("清河站 · 西进站口 ↑", (0.0, -40.04, 5.52), 0.48, m.sign_white, max_width=14.8, depth=0.03)

    # Sweeping Elevated North & South Drop-Off Ramps (`H06-QH-R`, `H06-ZY-R`, `H06-SN-F` — strictly east of Shangdi East Rd!)
    n_ramp_pts = [(-70.0, -34.5, 6.65), (-92.0, -56.0, 4.70), (-112.0, -82.0, 2.55), (-128.0, -106.0, 0.32)]
    s_ramp_pts = [(70.0, -34.5, 6.65), (90.0, -44.0, 4.75), (108.0, -54.0, 2.55), (124.0, -64.0, 0.35)]
    for ramp_seq in (n_ramp_pts, s_ramp_pts):
        for idx_r, ((x0, y0, z0), (x1, y1, z1)) in enumerate(zip(ramp_seq, ramp_seq[1:])):
            stn.beam((x0, y0, z0), (x1, y1, z1), 8.4, 1.20, m.viaduct_conc)
            stn.beam((x0, y0 - 4.0, z0 + 0.84), (x1, y1 - 4.0, z1 + 0.84), 0.44, 0.92, m.stone_cream)
            stn.beam((x0, y0 - 4.0, z0 + 1.62), (x1, y1 - 4.0, z1 + 1.62), 0.16, 0.72, m.glass_amber)
            stn.beam((x0, y0 + 4.05, z0 + 0.70), (x1, y1 + 4.05, z1 + 0.70), 0.14, 0.34, m.alu_silver)
            xm, ym, zm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
            if idx_r == 0:
                stn.box((xm, ym, 0.5 * (zm - 0.3)), (1.75, 6.0, max(1.0, zm - 0.4)), m.viaduct_pier)
            else:
                seg_l = hypot(x1 - x0, y1 - y0)
                r_sc = stn.child((xm, ym, 0.145), math.atan2(y1 - y0, x1 - x0))
                r_sc.box((0.0, 0.0, 0.5 * max(0.55, zm - 0.15)), (seg_l + 0.4, 8.0, max(0.55, zm - 0.15)), m.stone_cream)

    # Prominent Curved South Elevated Drop-Off Loop Viaduct (`南侧环形高架落客匝道`, `H06-ZY-R` center & `H06-QH-F` right!)
    s_ov_pts = [
        (-12718.0, 14202.0, 6.3), (-12726.0, 14178.0, 6.3), (-12712.0, 14154.0, 6.5),
        (-12676.0, 14150.0, 6.8), (-12630.0, 14166.0, 7.1), (-12580.0, 14180.0, 7.2),
    ]
    for (x0, y0, z0), (x1, y1, z1) in zip(s_ov_pts, s_ov_pts[1:]):
        n4.beam((x0, y0, z0), (x1, y1, z1), 8.6, 1.32, m.viaduct_conc)
        n4.beam((x0, y0 - 4.1, z0 + 0.88), (x1, y1 - 4.1, z1 + 0.88), 0.42, 0.92, m.hsr_roof_white)
        n4.cylinder((0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.14), (0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1) - 0.6), 0.82, m.viaduct_pier, segments=12)

    # ------------------------------------------------------------------
    # 4C. QINGHE HSR STATION MAIN HALL (`Z=33.8m` SWEEPING WING ROOF), GOLDEN-WOOD SOFFIT, 8 V-COLUMNS & CRIMSON `清河站` CREST!
    # ------------------------------------------------------------------
    for sx_plinth in (-52.0, 52.0):
        stn.box((sx_plinth, 12.0, 4.15), (66.0, 34.0, 8.05), m.stone_cream)

    # Deep Lit Ground-Floor West Entrance Concourse visible through G7 Portal
    stn.box((0.0, 8.0, 0.175), (42.0, 38.0, 0.06), m.granite_light)
    stn.box((0.0, 24.8, 4.15), (42.4, 1.2, 8.00), m.lobby_wall)
    for sx_cw in (-20.5, 20.5):
        stn.box((sx_cw, 10.5, 4.15), (0.9, 29.0, 8.00), m.lobby_wall)
    stn.box((0.0, 11.0, 7.65), (41.6, 27.0, 0.22), m.hsr_roof_white)
    for kx_cl in (-14.0, -7.0, 0.0, 7.0, 14.0):
        stn.box((kx_cl, 10.5, 7.52), (3.6, 24.0, 0.08), m.concourse_glow)
    for cy_in in (4.5, 14.5):
        for cx_in in (-11.5, 0.0, 11.5):
            stn.cylinder((cx_in, cy_in, 0.18), (cx_in, cy_in, 7.55), 0.54, m.hsr_roof_white, segments=12)
    stn.box((0.0, 23.8, 4.65), (18.5, 0.35, 2.35), m.steel_dark)
    stn.box((0.0, 23.58, 5.25), (17.6, 0.08, 0.72), m.sign_blue)
    stn.text_3d("G2455  张家口 · 呼和浩特东  正在检票", (0.0, 23.50, 5.25), 0.40, m.sign_white, max_width=16.5, depth=0.02)
    stn.box((0.0, -2.5, 7.25), (41.6, 1.4, 0.95), m.hsr_roof_white)
    for kx_gl in (-15.75, -6.75, 6.75, 15.75):
        _pane(stn, kx_gl, -2.4, 0.20, 4.1, 6.65, m.glass_clear)

    # Tall Glazed Concourse Curtain Wall (`Z = 8.2..31.6m` Non-Nanite `glass_hsr` + warm lit interior + horizontal louvers!)
    stn.box((0.0, 15.5, 19.8), (156.0, 28.4, 22.8), m.lobby_wall)
    stn.box((0.0, 0.2, 29.8), (154.0, 2.4, 0.35), m.concourse_glow)
    stn.box((0.0, 8.5, 18.2), (156.5, 27.0, 0.48), m.floor_slab)
    stn.box((0.0, 15.0, 19.8), (158.0, 30.0, 23.2), m.glass_hsr)
    for kz_lv in range(15):
        stn.box((0.0, -0.18, 9.4 + kz_lv * 1.38), (157.6, 0.54, 0.20), m.alu_silver)
    for kb_m in range(-3, 4):
        stn.box((kb_m * 22.0, -0.35, 19.8), (0.68, 0.78, 23.0), m.steel_dark)

    # 8 Giant Inclined White/Champagne V-Columns (`7` structural bays spanning `154m`, `H06-QH-F/R` & `H06-GJ-F/R`!)
    for kb_col in range(8):
        xc = -77.0 + kb_col * 22.0
        um_c = xc / 89.0
        dz_c = 1.45 * (1.0 - um_c * um_c)
        stn.beam((xc, -3.5, 7.6), (xc, -20.5, 31.4 + dz_c), 1.46, 1.56, m.hsr_roof_white)
        stn.beam((xc, -3.5, 7.6), (xc, 0.4, 31.0 + dz_c), 0.98, 1.06, m.alu_silver)
        if kb_col > 0:
            stn.beam((xc, -12.0, 20.5), (xc - 5.6, -20.2, 31.3 + dz_c), 0.60, 0.66, m.hsr_roof_white)
        if kb_col < 7:
            stn.beam((xc, -12.0, 20.5), (xc + 5.6, -20.2, 31.3 + dz_c), 0.60, 0.66, m.hsr_roof_white)

    # Iconic 178m Sweeping Curved Cantilevered Wing Roof (`Z = 31.5..34.2m`) with Warm Golden Wood-Slat Soffit (`金棕木纹格栅檐底`)!
    n_arch_x = 18
    roof_span = 178.0
    for ka_x in range(n_arch_x):
        u0 = -1.0 + 2.0 * ka_x / n_arch_x
        u1 = -1.0 + 2.0 * (ka_x + 1) / n_arch_x
        um = 0.5 * (u0 + u1)
        arch_dz = 1.55 * (1.0 - um * um)
        seg_w = (roof_span / n_arch_x) + 0.16
        xc_seg = um * (0.5 * roof_span)
        stn.box((xc_seg, 4.5, 31.35 + arch_dz), (seg_w * 0.90, 50.0, 0.52), m.hsr_gold_soffit)
        stn.box((xc_seg, 3.0, 31.90 + arch_dz), (seg_w * 0.95, 53.0, 0.54), m.hsr_gold_warm)
        stn.box((xc_seg, 1.6, 32.48 + arch_dz), (seg_w * 0.98, 55.6, 0.56), m.hsr_gold_soffit)
        stn.box((xc_seg, 0.8, 33.14 + arch_dz), (seg_w, 57.5, 0.72), m.hsr_roof_white)
        stn.box((xc_seg, -27.2, 33.36 + arch_dz), (seg_w, 2.15, 0.90), m.hsr_roof_white)

    for kb_rib in range(8):
        x_rib = -77.0 + kb_rib * 22.0
        um_r = x_rib / (0.5 * roof_span)
        dz_r = 1.55 * (1.0 - um_r * um_r)
        stn.beam((x_rib, 0.2, 31.10), (x_rib, -25.8, 32.10 + dz_r), 1.02, 0.62, m.hsr_roof_white)
    stn.beam((-77.0, -20.5, 31.4), (-89.2, -27.2, 33.4), 2.45, 0.98, m.hsr_roof_white)
    stn.beam((77.0, -20.5, 31.4), (89.2, -27.2, 33.4), 2.45, 0.98, m.hsr_roof_white)
    stn.box((0.0, 12.0, 35.4), (144.0, 34.0, 1.95), m.hsr_roof_white)

    # Central Bold Crimson `清   河   站` Calligraphy Sign suspended cleanly across the middle 3 concourse bays (`Z ≈ 27.4m`)!
    stn.box((0.0, -0.75, 27.45), (34.0, 0.45, 4.20), m.steel_dark)
    stn.text_3d("清   河   站", (0.0, -1.08, 27.40), 3.15, m.sign_red, max_width=31.5, bold=True, depth=0.20)

    for sx_wing in (-108.0, 108.0):
        stn.box((sx_wing, 8.0, 10.2), (48.0, 34.0, 4.2), m.alu_silver)
        stn.box((sx_wing, -6.0, 9.6), (46.0, 8.0, 2.8), m.glass_hsr)

    # ------------------------------------------------------------------
    # 4D. NORTH QINGHE TRANSIT HUB (`清河交通枢纽`, `w817111080`, `H06-SN-F`)
    # ------------------------------------------------------------------
    hub_poly = _orient_ccw(Polygon([
        (-12905.78, 14580.06), (-12902.50, 14568.00), (-12883.00, 14526.00), (-12867.50, 14494.50),
        (-12848.00, 14487.50), (-12818.00, 14485.00), (-12764.00, 14502.00), (-12776.00, 14558.00),
        (-12862.26, 14595.56),
    ]))
    _add_daytime_blind_core(n4, hub_poly, 1.2, 11.2, m, inset=0.40, floor_h=3.4, seed=410)
    n4.extrude_shapely(hub_poly, 0.145, 1.25, wall_mat=m.stone_cream)
    n4.extrude_shapely(_orient_ccw(hub_poly.buffer(-0.24)), 1.25, 11.35, wall_mat=m.glass_sapphire, top_mat=m.roof_dark)
    for z0_w, zh_w in ((1.25, 2.25), (4.85, 2.15), (8.25, 1.95)):
        n4.extrude_shapely(hub_poly, z0_w + zh_w, z0_w + zh_w + 1.15, wall_mat=m.podium_white)
    n4.extrude_shapely(_orient_ccw(hub_poly.buffer(0.35)), 11.35, 11.95, wall_mat=m.hsr_roof_white, top_mat=m.hsr_roof_white)

    hs_yaw = math.atan2(14487.50 - 14526.00, -12848.00 - (-12883.00))
    hs = n4.child((-12868.5, 14502.5, 0.145), hs_yaw)
    hs.text_3d("清河交通枢纽", (0.0, -0.36, 9.55), 0.72, m.steel_dark, max_width=14.0, depth=0.05)
    hs.text_3d("Qinghe Transport Hub", (0.0, -0.36, 8.65), 0.34, m.steel_dark, max_width=14.0, bold=False, depth=0.03)

    # Street-Front Clear-Glass Vertical Elevator (`直梯间`) & Sloped Granite Wheelchair Ramp (`H06-SN-F` center!)
    elev = n4.child((-12877.5, 14474.5, 0.145), radians(-148.5))
    elev.box((0.0, 0.0, 0.22), (5.20, 5.20, 0.44), m.stone_cream)
    elev.box((0.0, 0.0, 5.25), (3.65, 3.65, 9.55), m.glass_clear)
    elev.box((0.0, 0.0, 10.15), (4.20, 4.20, 0.30), m.hsr_roof_white)
    for sx_e in (-1.82, 1.82):
        for sy_e in (-1.82, 1.82):
            elev.box((sx_e, sy_e, 5.25), (0.24, 0.24, 9.60), m.hsr_roof_white)
    for ze_r in (3.45, 6.65, 9.85):
        elev.box((0.0, 0.0, ze_r), (3.82, 3.82, 0.18), m.hsr_roof_white)
    elev.box((0.0, 0.35, 1.75), (2.15, 2.05, 2.55), m.alu_silver)
    elev.beam((-3.6, -2.1, 0.03), (-0.4, -2.1, 0.44), 1.90, 0.20, m.stone_cream)

    # L-Turned Light-Grey Coped Concrete Channel Side Wall (`通道侧墙`), 90-deg Green Fence Corner & Ramp Separation Island!
    for wall_ln, h_top in (
        (LineString([(-12874.5, 14473.2), (-12872.2, 14468.2), (-12848.0, 14474.2), (-12819.0, 14481.2)]), 1.48),
        (LineString([(-12880.5, 14443.8), (-12852.0, 14450.5), (-12821.0, 14457.5)]), 1.54),
    ):
        wb = _orient_ccw(wall_ln.buffer(0.30, cap_style=2, join_style=2))
        n4.extrude_shapely(wb, 0.145, h_top, wall_mat=m.viaduct_conc)
        n4.extrude_shapely(_orient_ccw(wb.buffer(0.07)), h_top, h_top + 0.12, wall_mat=m.hsr_roof_white, top_mat=m.hsr_roof_white)

    _green_mesh_low_wall_world(n4, m, [(-12877.8, 14464.2), (-12867.5, 14466.6), (-12870.2, 14473.8)])

    # Dual-post Green Guide Sign + White Prohibition Sign at North Hub Entrance (`入口标识基座`, `H06-SN-F`!)
    ent_sg = n4.child((-12881.8, 14444.6, 0.16), radians(-62.0))
    ent_sg.box((0.0, 0.0, 0.16), (1.85, 0.55, 0.32), m.viaduct_conc)
    for sx_p in (-0.65, 0.65):
        ent_sg.cylinder((sx_p, 0.0, 0.32), (sx_p, 0.0, 3.35), 0.06, m.alu_silver, segments=8)
    ent_sg.box((-0.65, -0.06, 2.75), (1.05, 0.08, 1.15), m.sign_green)
    ent_sg.text_3d("公交枢纽 ↑", (-0.65, -0.12, 2.95), 0.18, m.sign_white, max_width=0.92, depth=0.02)
    ent_sg.box((0.65, -0.06, 2.75), (0.85, 0.08, 1.05), m.sign_white)
    ent_sg.cylinder((0.65, -0.10, 2.85), (0.65, -0.13, 2.85), 0.28, m.sign_red, segments=14)

    # Covered At-Grade Bus Waiting & Dispatch Canopy (`Z = 4.95..5.45 m`)
    bus_canopy = _orient_ccw(Polygon([(-12869.0, 14471.5), (-12817.0, 14483.0), (-12824.0, 14506.0), (-12875.0, 14492.5)]))
    n4.extrude_shapely(bus_canopy, 4.95, 5.18, wall_mat=m.hsr_roof_white, top_mat=m.hsr_roof_white)
    n4.extrude_shapely(_orient_ccw(bus_canopy.buffer(0.18)), 5.18, 5.45, wall_mat=m.steel_dark, top_mat=m.roof_dark)
    for cx_p, cy_p in ((-12866.0, 14474.0), (-12850.0, 14477.6), (-12834.0, 14481.2), (-12820.0, 14484.4), (-12871.0, 14489.2), (-12854.0, 14493.8)):
        n4.cylinder((cx_p, cy_p, 0.18), (cx_p, cy_p, 4.98), 0.18, m.hsr_roof_white, segments=10)


# ============================================================================
# NODE 5 (`shangdi`): METRO LINE 13 SHANGDI STATION (`上地站`), DOUBLE-DECK BIKE SHED & G7 CABLE-STAYED BRIDGE
# ============================================================================

def _shangdi_storefront_bay(bay: Any, m: SimpleNamespace, pitch: float, idx: int, label: str, fascia_mat: int) -> None:
    half, room_h, z_base = 0.5 * pitch, 3.84, 0.15
    bay.box((0.0, 2.75, z_base + 0.5 * room_h), (pitch - 0.24, 0.20, room_h), m.lobby_wall)
    bay.box((0.0, 1.48, z_base + 0.04), (pitch - 0.24, 2.55, 0.08), m.granite_light)
    bay.box((0.0, 0.86, z_base + room_h - 0.12), (pitch * 0.64, 0.18, 0.05), m.lobby_warm)
    for sgn in (-1.0, 1.0):
        px = sgn * (half - 0.16)
        bay.box((px, 1.30, z_base + 0.5 * room_h), (0.30, 2.80, room_h), m.terra_dark)
        wx = sgn * (half * 0.5 + 0.38)
        ww = max(0.84, half - 1.12)
        bay.box((wx, 0.14, z_base + 0.22), (ww, 0.28, 0.44), m.granite_charcoal)
        _pane(bay, wx, 0.10, z_base + 0.46, ww, 3.14, m.glass_shop)
        storefront_display(
            bay.child((wx, 0.19, z_base + 0.09), 0.0),
            ww,
            2 * idx + int(sgn > 0),
            m.steel_dark,
            m.lobby_warm,
            m.wood_counter,
            (m.sign_blue, m.stone_warm, m.sign_red, m.sign_green),
        )
    _pane(bay, 0.0, 0.10, z_base + 2.60, 1.68, 0.96, m.glass_shop)
    bay.box((0.0, -0.06, z_base + 4.25), (pitch - 0.05, 0.32, 0.90), m.steel_dark)
    bay.box((0.0, -0.24, z_base + 4.25), (pitch - 0.10, 0.06, 0.80), fascia_mat)
    if label:
        bay.text_3d(label, (0.0, -0.29, z_base + 4.24), 0.44, m.sign_gold if fascia_mat == m.sign_red else m.sign_white, max_width=pitch * 0.80, depth=0.03)


def _jiayuan_slab(root: Any, m: SimpleNamespace, xc: float, yc: float, w: float, d: float, floors: int, wall_mat: int, glass_mat: int, *, base: float = 0.15, step: float = 3.18, balconies: bool = False, seed: int = 0) -> None:
    rng = Random(seed)
    h = floors * step
    blk = root.child((xc, yc, base), 0.0)
    blk.box((0.0, 0.0, 0.5 * h), (max(2.0, w - 0.70), max(2.0, d - 0.70), h - 0.10), m.blinds[seed % len(m.blinds)])
    for fl in range(0, floors, 2):
        blk.box((0.0, 0.0, fl * step + 0.12), (max(2.2, w - 0.30), max(2.2, d - 0.30), 0.20), m.floor_slab)
    sides = ((0.0, -0.5 * d, w), (0.5 * w, 0.0, d), (0.0, 0.5 * d, w), (-0.5 * w, 0.0, d))
    for f_i, (dx, dy, sp) in enumerate(sides):
        sd = blk.child((dx, dy, 0.0), f_i * pi * 0.5)
        nc = max(3, round(sp / 3.8))
        md = sp / nc
        for fl in range(floors):
            zf = fl * step
            sd.box((0.0, 0.08, zf + 0.42), (sp, 0.20, 0.84), wall_mat)
            sd.box((0.0, 0.08, zf + step - 0.26), (sp, 0.20, 0.52), wall_mat)
            for c_i in range(nc):
                uc = (c_i + 0.5) * md - 0.5 * sp
                if balconies and (c_i % 2 == 1) and (f_i in (1, 3)):
                    sd.box((uc, -0.22, zf + 0.44), (md * 0.72, 0.48, 0.86), m.jiayuan_grey)
                    _pane(sd, uc, -0.45, zf + 0.88, md * 0.68, step - 0.96, glass_mat)
                    sd.box((uc, -0.24, zf + step - 0.05), (md * 0.76, 0.52, 0.10), wall_mat)
                else:
                    _pane(sd, uc, 0.14, zf + 0.84, md * 0.60, step - 1.36, glass_mat)
        pw = md * 0.40
        for c_i in range(nc + 1):
            px = -0.5 * sp + (pw * 0.25 if c_i == 0 else (sp - pw * 0.25 if c_i == nc else c_i * md))
            sd.box((px, 0.09, 0.5 * h), (pw * 0.5 if c_i in (0, nc) else pw, 0.18, h - 0.02), wall_mat)
    blk.box((0.0, 0.0, h + 0.18), (w + 0.36, d + 0.36, 0.34), wall_mat)
    blk.box((0.05 * w, -0.05 * d, h + 1.10), (w * 0.42, d * 0.40, 1.60), m.roof_dark)


def build_node_5_shangdi_metro_and_g7_bridge(ir: Any, m: SimpleNamespace) -> None:
    """Authored in true OSM + stereo-triangulated coordinates for Line 13 Shangdi Station (`w72655983` / `w462838713`),
    curved Shangdi East 2nd Rd (`w1248991766`), Shangdi Jiayuan, and G7 White Single-Tower Cable-Stayed Bridge!
    Guarantees >= 10m..20m open road + bike-lane + sidewalk cross-sections across `A08-R`, `A08-F`, and `SD_04_*`!
    """
    n5 = ir.batch("node5_shangdi_line13_station_and_g7_bridge", category="core")
    # True OSM station hall frame (`w462838713` SW corner `(-12176.0, 13416.6)`, rotated `+17.32°`, `E >= -12182` at A08-R!)
    # Shift `lx` by `-16.2m` so existing local `x = 16.2` lands directly on `w462838713` west facade (`lx_stn = 0.0`)
    # and Exit A (`y_shift = +24.8m` -> `ly_stn = 42.0m`) lands directly on stereo-triangulated `(-12196.6, 13454.2)`!
    root = n5.child((-12176.0, 13416.6, 0.0), radians(17.32)).child((-16.2, 24.8, 0.0), 0.0)

    # ------------------------------------------------------------------
    # 5A. EXIT A (`A口`) BLACK-STEEL BARREL-ARCHED TRANSLUCENT CANOPY (`SD_04_facade`, `SD_detail_01`, `A08-F/D`!)
    # ------------------------------------------------------------------
    x0, x1 = 6.20, 14.68
    xc, half_w = 0.5 * (x0 + x1), 0.5 * (x1 - x0)
    y0, y1 = 9.20, 25.00
    z_eave, rise = 3.16, 1.47
    rad = (half_w * half_w + rise * rise) / (2.0 * rise)
    zc = zc = z_eave - (rad - rise)
    alpha = asin(min(0.999, half_w / rad))

    root.box((10.8, 17.5, 0.075), (9.6, 21.0, 0.15), m.granite_light)
    n_bays = 6
    dy_b = (y1 - y0) / n_bays
    rib_ys = [y0 + i * dy_b for i in range(n_bays + 1)]
    for yr in rib_ys:
        for xp in (x0 + 0.14, x1 - 0.14):
            root.box((xp, yr, 1.65), (0.20, 0.20, 3.00), m.steel_dark)
            root.box((xp, yr, 0.22), (0.30, 0.30, 0.14), m.granite_mid)
        if yr in (rib_ys[0], rib_ys[-2], rib_ys[-1]):
            root.beam((x0 + 0.1, yr, z_eave - 0.04), (x1 - 0.1, yr, z_eave - 0.04), 0.14, 0.16, m.steel_dark)
    for xp_b in (x0 + 0.12, x1 - 0.12):
        root.box((xp_b, 0.5 * (y0 + y1), z_eave - 0.02), (0.24, y1 - y0 + 0.24, 0.22), m.steel_dark)

    n_arc = 18
    for p_ang in (-0.75, -0.38, 0.0, 0.38, 0.75):
        th_p = alpha * p_ang
        root.beam((xc + rad * sin(th_p), y0, zc + rad * cos(th_p) - 0.03), (xc + rad * sin(th_p), y1, zc + rad * cos(th_p) - 0.03), 0.075, 0.085, m.steel_dark)
    for yr in rib_ys:
        pts_rib = [(xc + (rad + 0.035) * sin(alpha * (-1.0 + 2.0 * k / n_arc)), yr, zc + (rad + 0.035) * cos(alpha * (-1.0 + 2.0 * k / n_arc))) for k in range(n_arc + 1)]
        for pa, pb in zip(pts_rib, pts_rib[1:]):
            root.beam(pa, pb, 0.16, 0.14, m.steel_dark)
    for b_i in range(n_bays):
        ya, yb = rib_ys[b_i] + 0.05, rib_ys[b_i + 1] - 0.05
        for k in range(n_arc):
            if b_i == n_bays - 2 and k <= 8:
                continue
            th0 = alpha * (-1.0 + 2.0 * k / n_arc)
            th1 = alpha * (-1.0 + 2.0 * (k + 1) / n_arc)
            xa_c, za_c = xc + rad * sin(th0), zc + rad * cos(th0)
            xb_c, zb_c = xc + rad * sin(th1), zc + rad * cos(th1)
            root.quad((xa_c, ya, za_c + 0.02), (xb_c, ya, zb_c + 0.02), (xb_c, yb, zb_c + 0.02), (xa_c, yb, za_c + 0.02), m.canopy_amber if k % 3 else m.glass_clear)

    # Exit A Stairwell, Steps, Handrails, Cobalt-Blue Security Cabin & Granite Sphere Bollards (`A08-D`!)
    root.box((9.23, 12.80, 1.40), (2.82, 5.60, 2.50), m.granite_charcoal)
    root.box((9.23, 12.80, 2.68), (2.96, 5.76, 0.08), m.alu_silver)
    for st_i in range(12):
        hs_i = (st_i + 1) * 0.155
        root.box((12.45, 10.15 + st_i * 0.30, 0.16 + 0.5 * hs_i), (2.25, 0.30, hs_i), m.granite_mid)
    for x_hr in (11.39, 13.51):
        root.cylinder((x_hr, 10.15, 1.255), (x_hr, 13.45, 2.96), 0.048, m.alu_bright, segments=10)
    root.box((10.8, 21.4, 1.42), (2.1, 3.1, 1.85), m.sign_blue)

    for by_sp in (17.2, 18.4, 19.6, 20.8):
        root.cylinder((5.85, by_sp, 0.15), (5.85, by_sp, 0.36), 0.20, m.granite_light, segments=12)
        root.cylinder((5.85, by_sp, 0.36), (5.85, by_sp, 0.72), 0.24, m.granite_light, segments=14, r2=0.14)

    # Black Fascia Sign Box: `[B] 地铁上地站   [A] 出入口` facing `-X` (`local_yaw = -pi * 0.5`)
    sx = 6.12
    root.box((sx + 0.22, 13.80, 2.96), (0.44, 7.05, 0.56), m.sign_dark)
    root.cylinder((sx + 0.02, 16.55, 2.96), (sx - 0.03, 16.55, 2.96), 0.21, m.sign_white, segments=18)
    root.text_3d("地铁上地站", (sx - 0.02, 14.85, 3.03), 0.266, m.sign_white, local_yaw=-pi * 0.5, max_width=2.55, depth=0.02)
    root.text_3d("SHANGDI STATION", (sx - 0.02, 14.85, 2.81), 0.095, m.sign_white, local_yaw=-pi * 0.5, max_width=2.40, bold=False, depth=0.014)
    root.box((sx - 0.015, 12.45, 2.96), (0.03, 0.42, 0.40), m.sign_blue)
    root.text_3d("A", (sx - 0.038, 12.45, 2.96), 0.23, m.sign_white, local_yaw=-pi * 0.5, depth=0.018)
    root.text_3d("出入口", (sx - 0.02, 11.35, 3.03), 0.18, m.sign_white, local_yaw=-pi * 0.5, max_width=1.3, depth=0.018)

    fx = 6.02
    for rail_z in (0.28, 1.56, 1.70):
        for lo, hi in ((9.4, 17.0), (21.0, 23.8)):
            root.box((fx, 0.5 * (lo + hi), rail_z), (0.045, hi - lo, 0.045), m.steel_dark)
    for pk in range(56):
        yp = 9.40 + 14.20 * pk / 55.0
        if not (17.0 < yp < 21.0):
            root.box((fx, yp, 0.94), (0.05 if pk % 10 == 0 else 0.022, 0.05 if pk % 10 == 0 else 0.022, 1.48), m.alu_silver if pk % 10 == 0 else m.steel_dark)
    root.box((5.96, 13.40, 1.02), (0.035, 4.75, 1.14), m.banner_coral)
    root.box((5.948, 13.65, 0.96), (0.02, 2.65, 0.88), m.banner_purple)
    root.text_3d("文明乘车  平安出行", (5.93, 13.55, 1.05), 0.14, m.sign_white, local_yaw=-pi * 0.5, max_width=3.6, bold=False, depth=0.014)

    # ------------------------------------------------------------------
    # 5B. LINE 13 SHANGDI STATION HALL + SOUTH 2-TIER DOUBLE-DECK BICYCLE PARKING SHED (`A08-F/R/D`, `SD_04_facade`!)
    #     Recessed cleanly to `E >= -12180` at A08-R so `A08-R`, `A08-F`, and `SD_04_*` have 100% open road cross-sections!
    # ------------------------------------------------------------------
    sx0, sx1, sy0, sy1, z_south_top = 18.20, 36.80, -38.50, 8.00, 9.75
    scx, scy = 0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1)
    root.box((scx + 0.65, scy, 0.5 * (0.15 + z_south_top)), (sx1 - sx0 - 1.36, sy1 - sy0 - 0.06, z_south_top - 0.15), m.granite_charcoal)
    root.box((scx - 0.10, scy, z_south_top - 0.12), (sx1 - sx0 + 0.24, sy1 - sy0 + 0.20, 0.24), m.alu_silver)

    n_sbays = 16
    sb_dy = (sy1 - sy0) / n_sbays
    for bi in range(n_sbays):
        ym = sy0 + (bi + 0.5) * sb_dy
        for za, zb in ((0.18, 2.15), (2.20, 4.15), (4.20, 6.10), (8.20, 9.60)):
            root.box((sx0 - 0.02, ym, 0.5 * (za + zb)), (0.08, sb_dy - 0.04, zb - za - 0.03), m.station_alu)
        root.box((sx0 + 0.14, ym, 7.15), (0.03, sb_dy - 0.26, 1.96), m.glass_mint)
        root.box((sx0 + 0.55, ym, 7.15), (0.18, sb_dy - 0.35, 1.92), m.blinds[bi % len(m.blinds)])
        root.box((sx0 + 0.09, ym, 7.62), (0.06, sb_dy - 0.22, 0.055), m.sign_white)
        for sub_m in (-0.23, 0.23):
            root.box((sx0 + 0.09, ym + sub_m * (sb_dy - 0.24), 7.15), (0.06, 0.055, 1.96), m.sign_white)
        root.box((sx0 - 0.03, sy0 + bi * sb_dy, 7.15), (0.12, 0.26, 2.06), m.station_alu)

    # 2-Tier Dark-Steel Double-Deck Non-Motorized Bicycle Parking Shed (`双层非机动车钢构停车棚`, `A08-R` right!)
    wy0, wy1 = -35.0, 7.40
    wcy, wdy = 0.5 * (wy0 + wy1), wy1 - wy0
    root.box((15.65, wcy, 4.72), (5.10, wdy, 0.08), m.glass_clear)
    for lx_s in range(8):
        root.box((13.30 + lx_s * 0.66, wcy, 4.66), (0.22, wdy, 0.14), m.steel_dark)
    root.box((13.25, wcy, 5.45), (0.06, wdy, 0.06), m.steel_dark)
    for py_c in range(-34, 8, 4):
        root.box((15.70, float(py_c), 4.54), (5.08, 0.16, 0.16), m.steel_dark)
        root.box((13.35, float(py_c), 2.40), (0.16, 0.16, 4.50), m.steel_dark)
        root.box((13.25, float(py_c), 5.08), (0.05, 0.05, 0.76), m.steel_dark)
    for zr_tier in (0.32, 1.62):
        root.box((15.55, wcy, zr_tier), (3.20, wdy - 1.6, 0.08), m.alu_silver)
    for yr_rk in np.arange(-33.5, 6.2, 1.45):
        root.box((15.55, float(yr_rk), 0.98), (3.10, 0.06, 1.32), m.alu_silver)
        root.box((14.05, float(yr_rk), 1.66), (0.22, 0.14, 0.08), m.haz_yellow)
        for z_bk, col_bk in ((0.72, m.sign_blue if int(abs(yr_rk)) % 2 else m.steel_dark), (2.02, m.haz_yellow if int(abs(yr_rk)) % 3 == 0 else m.alu_bright)):
            root.cylinder((14.65, float(yr_rk), z_bk - 0.18), (14.65, float(yr_rk) + 0.05, z_bk - 0.18), 0.28, m.steel_dark, segments=8)
            root.cylinder((16.05, float(yr_rk), z_bk - 0.18), (16.05, float(yr_rk) + 0.05, z_bk - 0.18), 0.28, m.steel_dark, segments=8)
            root.beam((14.65, float(yr_rk), z_bk - 0.14), (15.95, float(yr_rk), z_bk + 0.16), 0.06, 0.08, col_bk)

    # Raised concrete planter wall & grey hoarding screen along south half (`E >= -12180.2` at A08-R — 15.2m east of A08-R!)
    fy0, fy1 = -34.0, 6.80
    fcy, fdy = 0.5 * (fy0 + fy1), fy1 - fy0
    root.box((11.95, fcy, 0.50), (0.86, fdy, 0.70), m.viaduct_pier)
    root.box((11.95, fcy, 0.98), (0.66, fdy - 0.4, 0.28), m.hedge_dark)
    root.box((12.48, fcy, 2.00), (0.08, fdy - 0.3, 2.28), m.granite_mid)
    for py_p in range(-33, 8, 3):
        root.box((12.44, float(py_p), 2.02), (0.14, 0.12, 2.38), m.steel_dark)

    # North 2-Story Glazed Concourse Wing (`y in [8.0, 22.0]`) + `[B] 地铁上地站` Roof Sign (`A08-F/D`!)
    nx0, nx1, ny0, ny1, z_north_top = 16.12, 36.50, 8.00, 22.00, 10.48
    ncx, ncy = 0.5 * (nx0 + nx1), 0.5 * (ny0 + ny1)
    root.box((ncx + 1.37, ncy, 0.5 * (0.15 + z_north_top)), (nx1 - nx0 - 2.80, ny1 - ny0 - 0.06, z_north_top - 0.15), m.granite_charcoal)
    root.box((ncx - 0.12, ncy, z_north_top - 0.12), (nx1 - nx0 + 0.26, ny1 - ny0 + 0.24, 0.24), m.alu_silver)
    root.beam((18.04, 8.0, 0.15), (15.80, 8.0, 10.51), 0.42, 0.46, m.alu_silver)
    nb_dy = (ny1 - ny0) / 3.0
    for nj in range(3):
        yn = ny0 + (nj + 0.5) * nb_dy
        root.box((nx0 - 0.02, yn, 9.35), (0.08, nb_dy - 0.04, 2.15), m.station_alu)
        root.box((nx0 - 0.02, yn, 0.85), (0.08, nb_dy - 0.04, 1.35), m.granite_mid)
        root.box((nx0 + 0.12, yn, 4.90), (0.04, nb_dy - 0.36, 6.65), m.glass_clear)
        root.box((nx0 + 1.45, yn, 4.85), (2.20, nb_dy - 0.2, 0.32), m.station_alu)
        root.box((nx0 + 1.10, yn, 7.95), (0.20, nb_dy - 0.5, 0.08), m.lobby_warm)
        root.box((nx0 + 2.40, yn, 4.90), (0.28, nb_dy - 0.3, 6.50), m.lobby_wall)
    root.box((nx0 - 0.10, ncy, 9.45), (0.16, 7.8, 1.15), m.sign_blue)
    root.text_3d("地铁上地站", (nx0 - 0.20, ncy, 9.48), 0.60, m.sign_white, local_yaw=-pi * 0.5, max_width=6.8, depth=0.04)

    # North low station ancillary hall & East Low Railway Corridor Cabins (`y in [22.5, 110.0]`, strictly east of road!)
    root.box((27.85, 34.0, 1.52), (13.10, 23.0, 2.76), m.granite_mid)
    root.box((27.85, 34.0, 3.03), (13.58, 23.4, 0.26), m.alu_silver)
    ry0, ry1 = 48.0, 108.0
    rym, rlen = 0.5 * (ry0 + ry1), ry1 - ry0
    root.box((19.5, rym, 1.75), (0.28, rlen, 3.20), m.stone_grey)
    root.box((29.5, rym, 0.32), (16.5, rlen, 0.34), m.granite_mid)
    for tx_r in (25.5, 33.5):
        for r_off in (-0.72, 0.72):
            root.box((tx_r + r_off, rym, 0.56), (0.09, rlen, 0.14), m.alu_silver)
    for py_cat in (54.0, 72.0, 90.0, 106.0):
        for px_cat in (22.2, 36.8):
            root.box((px_cat, py_cat, 2.60), (0.26, 0.26, 4.90), m.alu_silver)
        root.box((29.5, py_cat, 4.96), (15.0, 0.22, 0.24), m.alu_silver)

    # ------------------------------------------------------------------
    # 5C. STEREO-CALIBRATED 45m WHITE TELECOM MONOPOLE & 76m G7 WHITE A-FRAME CABLE-STAYED BRIDGE (`京新高速独塔斜拉桥`!)
    #     Matches `SD_04_axis`, `A08-R`, `H06-QH-R`, `H06-GJ-R`, and `H06-ZY-R` simultaneously!
    # ------------------------------------------------------------------
    mp = n5.child((-12255.0, 13588.0, 0.0), 0.0)
    mp.box((0.0, 0.0, 0.35), (1.85, 1.85, 0.70), m.granite_mid)
    seg_zs = (0.65, 9.5, 18.5, 27.5, 36.0, 43.2)
    seg_rs = (0.50, 0.42, 0.35, 0.28, 0.23, 0.18)
    for (z0_m, z1_m), (r0_m, r1_m) in zip(zip(seg_zs, seg_zs[1:]), zip(seg_rs, seg_rs[1:])):
        mp.cylinder((0.0, 0.0, z0_m), (0.0, 0.0, z1_m), r0_m, m.pylon_white, segments=14, r2=r1_m)
    for z_ant in (33.0, 37.5, 41.8):
        mp.cylinder((0.0, 0.0, z_ant - 0.06), (0.0, 0.0, z_ant + 0.06), 0.82, m.alu_silver, segments=12)
        for k in range(6):
            ang = tau * k / 6
            ax, ay = 0.86 * cos(ang), 0.86 * sin(ang)
            mp.beam((0.0, 0.0, z_ant), (ax, ay, z_ant), 0.06, 0.06, m.alu_silver)
            mp.box((ax, ay, z_ant), (0.24, 0.24, 2.15), m.pylon_white)
    mp.cylinder((0.0, 0.0, 43.2), (0.0, 0.0, 46.0), 0.06, m.alu_bright, segments=8, r2=0.015)

    # G7 Jingxin Expressway White A-Frame / Inverted-Y Cable-Stayed Bridge Pylon (`(-12300.0, 13768.0)`, `Z=0..76.0m`, along OSM G7 w226830416!)
    g7b = n5.child((-12300.0, 13768.0, 0.0), radians(32.5))
    dlen = 156.0
    g7b.box((0.0, 0.0, 12.15), (16.2, dlen, 1.65), m.viaduct_conc)
    g7b.box((-8.25, 0.0, 13.20), (0.40, dlen, 0.96), m.pylon_shade)
    g7b.box((8.25, 0.0, 13.20), (0.40, dlen, 0.96), m.pylon_shade)
    for yp_sub in (-58.0, 58.0):
        g7b.box((0.0, yp_sub, 5.70), (5.2, 2.4, 11.4), m.viaduct_pier)

    for s_leg in (-1, 1):
        g7b.beam((s_leg * 9.20, 0.0, 0.0), (s_leg * 1.35, 0.0, 46.50), 2.95, 3.60, m.pylon_white)
    g7b.box((0.0, 0.0, 11.20), (17.2, 3.80, 2.10), m.pylon_shade)
    g7b.box((0.0, 0.0, 32.50), (8.20, 3.20, 1.85), m.pylon_shade)

    for s_sp in (-1.08, 1.08):
        g7b.beam((s_sp, 0.0, 45.6), (s_sp * 0.86, 0.0, 75.4), 1.68, 3.65, m.pylon_white)
    g7b.box((0.0, 0.0, 60.5), (1.30, 3.00, 29.8), m.pylon_shade)
    g7b.box((0.0, 0.0, 75.8), (3.60, 3.90, 0.72), m.pylon_white)

    # 14 Pairs of Crisp White Fan-Arranged Stay Cables fanning South & North to the Box-Girder Deck!
    for ci in range(14):
        z_anc = 48.0 + ci * 1.92
        y_s_deck = -12.5 - ci * 4.45
        y_n_deck = 12.5 + ci * 4.45
        for s_plane, x_off in ((-1, -7.2), (1, 7.2)):
            x_top = s_plane * 1.08
            x_bot = x_off * 0.94
            g7b.cylinder((x_top, -0.9, z_anc), (x_bot, y_s_deck, 12.95), 0.10, m.stay_cable, segments=8)
            g7b.cylinder((x_top, 0.9, z_anc), (x_bot, y_n_deck, 12.95), 0.10, m.stay_cable, segments=8)

    # ------------------------------------------------------------------
    # 5D. WEST SHANGDI JIAYUAN (`上地佳园`) 2F 3D RETAIL PODIUM + APARTMENTS ALONG CURVED WEST SIDEWALK (`>= 13.5m` FROM ALL CAMERAS!)
    # ------------------------------------------------------------------
    jy = n5.child((-12214.0, 13444.2, 0.0), radians(36.2))
    pod_y0, pod_y1 = -62.0, 78.0
    pod_ym, pod_span = 0.5 * (pod_y0 + pod_y1), pod_y1 - pod_y0
    jy.box((-32.2, pod_ym, 0.15 + 4.45), (26.5, pod_span, 8.90), m.terra_dark)
    wf = jy.child((-15.90, pod_ym, 0.0), pi * 0.5)
    shops = (
        ("社区便利超市", m.sign_blue), ("图文快印设计", m.sign_dark), ("百康大药房", m.sign_green),
        ("生鲜果蔬汇", m.sign_green), ("海淀驾校报名中心", m.sign_teal), ("链家房产服务", m.sign_green),
        ("山西刀削面馆", m.sign_red), ("老北京家常菜", m.sign_red), ("M·C 美发沙龙", m.sign_dark),
        ("快客24H便利", m.sign_teal), ("通讯数码体验", m.sign_blue), ("麦当劳甜品站", m.sign_red),
        ("视光配镜中心", m.sign_dark), ("干洗便民服务", m.sign_teal),
    )
    pitch_s = pod_span / len(shops)
    for i, (nm, fmat) in enumerate(shops):
        u = (i + 0.5) * pitch_s - 0.5 * pod_span
        _shangdi_storefront_bay(wf.child((u, 0.0, 0.0), 0.0), m, pitch_s, i, nm, fmat)
        _pane(wf, u, 0.14, 5.20, pitch_s * 0.88, 3.15, m.blinds[i % len(m.blinds)])
        _pane(wf, u, -0.02, 5.20, pitch_s * 0.94, 3.25, m.glass_teal)
        wf.box((u, -0.14, 4.99), (pitch_s, 0.66, 0.11), m.granite_charcoal)
        wf.box((u - 0.5 * pitch_s, -0.06, 6.82), (0.14, 0.20, 3.35), m.alu_silver)
    wf.box((0.0, -0.14, 8.85), (pod_span + 0.4, 0.44, 0.36), m.jiayuan_white)

    _jiayuan_slab(jy, m, -33.5, -34.0, 22.0, 38.0, 9, m.jiayuan_white, m.glass_sapphire, base=9.05, balconies=True, seed=501)
    _jiayuan_slab(jy, m, -32.5, 22.0, 22.0, 46.0, 10, m.jiayuan_white, m.glass_sapphire, base=9.05, balconies=True, seed=502)
    _jiayuan_slab(jy, m, -52.0, -2.0, 18.0, 48.0, 11, m.jiayuan_white, m.glass_sapphire, base=0.15, balconies=True, seed=503)
    _jiayuan_slab(jy, m, -33.5, 62.0, 24.0, 32.0, 10, m.jiayuan_white, m.glass_sapphire, base=9.05, balconies=True, seed=504)
    _jiayuan_slab(jy, m, -33.5, 112.0, 30.0, 36.0, 8, m.alu_silver, m.glass_sky, step=3.55, seed=511)
    _jiayuan_slab(jy, m, -34.5, 158.0, 30.0, 38.0, 7, m.stone_warm, m.glass_sapphire, step=3.50, seed=512)

    # Station-side background winter trees
    rng_t = Random(530)
    for x_t, y_t, sc_t in ((16.7, 29.2, 1.05), (18.3, 36.6, 1.15), (15.7, 44.4, 1.00), (22.7, 50.5, 1.12)):
        winter_street_tree(root.child((x_t, y_t, 0.15), 0.0), rng_t, m.bark, m.twig, scale=sc_t, fine_branches=False)


# ============================================================================
# PUBLIC ENTRYPOINT FOR `build_master.py`
# ============================================================================

def build_all_shangdi_landmarks(ir: Any) -> Dict[str, int]:
    m = make_shangdi_landmark_palette(ir)
    osm_polys = _load_osm_polygons([
        "w283044073", "w915293659", "w366766942",
    ])
    faces_before = sum(b.num_faces for b in ir.buffers)
    build_node_1_info_shichuang(ir, m, osm_polys)
    build_node_2_shangdi_five_gaoli(ir, m, osm_polys)
    build_node_3_shangdi_ten_huihuang(ir, m, osm_polys)
    build_node_4_qinghe_hsr_hub(ir, m, osm_polys)
    build_node_5_shangdi_metro_and_g7_bridge(ir, m)
    faces_after = sum(b.num_faces for b in ir.buffers)
    return {
        "hero_nodes_built": 5,
        "landmark_faces": faces_after - faces_before,
    }
