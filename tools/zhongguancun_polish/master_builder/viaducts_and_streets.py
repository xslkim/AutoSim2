"""Layers 3 & 4 of Greater Zhongguancun (`BeijingZhongguancun`) 5-Layer Reconstruction:
Continuous 3.5 x 2.4 km GIS Road Network, Excavated Underpass Trenches, Continuous Line 13 Viaduct,
PBR V2 + Non-Nanite Translucent Curtain-Glass Material Pipeline, Corridor Streetscapes (Markings,
Beijing Arch Guardrails, Danleng Floral Planters, Bus Shelters, Streetlights, Sign Gantries,
`summer_sophora` & Winter Street Trees), and 100% Fenestrated 1,700+ Urban Fabric Buildings.
"""

from __future__ import annotations

import json
import math
from math import hypot, pi, radians
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, summer_sophora, winter_street_tree
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette

from .bev_plan import MASTER_BOUNDS, OUT_ROOT


def _load_street_camera_xy() -> List[Tuple[float, float]]:
    cam_path = OUT_ROOT / "cameras.json"
    pts: List[Tuple[float, float]] = []
    if cam_path.is_file():
        spec = json.loads(cam_path.read_text(encoding="utf-8"))
        for p in spec.get("parcels", []):
            if p.get("id") == "zgc-bev":
                continue
            for v in p.get("views", []):
                e = v.get("eye", [0.0, 0.0, 0.0])
                if float(e[2]) < 25.0:
                    pts.append((float(e[0]), float(e[1])))
    return pts


def _cam_clear(x: float, y: float, cams: Sequence[Tuple[float, float]], min_r: float = 4.95) -> bool:
    return all(hypot(x - cx, y - cy) >= min_r for cx, cy in cams)


def _clip_segment_from_cameras(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    cams: Sequence[Tuple[float, float]],
    clear_r: float = 4.95,
) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """Splits a 2D segment cleanly outside `clear_r` disks around all street cameras so zero fence/wall blocks an eye."""
    ln = LineString([p0, p1])
    if ln.length < 1.2:
        return []
    disks = [Point(cx, cy).buffer(clear_r, quad_segs=16) for cx, cy in cams if ln.distance(Point(cx, cy)) < clear_r]
    if not disks:
        return [(p0, p1)]
    diff = ln.difference(s.union_all(disks))
    out: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
    for part in s.get_parts(diff):
        if part.geom_type == "LineString" and part.length >= 1.5:
            cs = list(part.coords)
            out.append(((float(cs[0][0]), float(cs[0][1])), (float(cs[-1][0]), float(cs[-1][1]))))
    return out


def make_street_and_fabric_palette(ir: Any) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.72, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.8) -> int:
        return ir.mat(name, color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        # Roads, bike lanes, sidewalks, plazas & parks (`mesh_exporter.py` PBR V2 compatible!)
        "asphalt_main": m("市政·主干路沥青_asphalt_road", "#484b52", "asphalt", rough=0.80, tile_m=4.5),
        "asphalt_service": m("市政·辅路沥青_asphalt_road", "#50545b", "asphalt", rough=0.82, tile_m=4.0),
        "bikelane_red": m("市政·非机动车道暗红彩铺", "#843d36", "paint", rough=0.76, tile_m=3.2),
        "sidewalk_paver": m("市政·步道花岗岩方砖_sidewalk_paver", "#a6a29a", "square_pavers", rough=0.76, tile_m=1.8),
        "plaza_granite": m("市政·前场浅灰花岗岩_granite", "#bcb9b2", "granite_02", rough=0.58, tile_m=2.0),
        "curb_granite": m("市政·花岗岩路缘石_curb", "#908d86", "cast", rough=0.70, tile_m=1.6),
        "curb_orange": m("市政·五道口橙红警示路缘_concrete", "#d2683c", "concrete", rough=0.64, tile_m=2.0),
        "subgrade": m("市政·全域基底封底_concrete", "#413f3b", "concrete", rough=0.90, tile_m=8.0),
        "park_grass": m("景观·校园公园绿地草坪", "#4f6b3c", "grass", rough=0.86, tile_m=4.5),
        "lake_water": m("景观·校园湖泊水面_curtain_glass", "#2b5560", "curtain_glass", rough=0.06, metal=0.35),
        "hedge_dark": m("景观·修剪冬青绿篱_hedge0", "#2d4724", "leaf", rough=0.80),
        "wrap_green": m("景观·丹棱街墨绿防寒花箱罩", "#214032", "plain", rough=0.78),
        "flower_red": m("景观·丹棱街冬日红花槽_leaf", "#c4242b", "leaf", rough=0.64),
        "screen_mint": m("市政·成府路浅绿机非隔离板", "#5a8f6e", "plain", rough=0.66),
        # Viaduct concrete, steel & railings
        "viaduct_conc": m("桥梁·高架预应力箱梁_concrete", "#929490", "concrete", rough=0.76, tile_m=3.4),
        "viaduct_pier": m("桥梁·高架门式桥墩_concrete", "#848682", "concrete", rough=0.78, tile_m=3.0),
        "paint_white": m("市政·热熔白标线_paint_white", "#eae7de", "paint", rough=0.42),
        "paint_yellow": m("市政·双黄中心线_paint_yellow", "#e4aa2e", "paint", rough=0.44),
        "haz_yellow": m("市政·防撞桶警示黄_haz", "#eab422", "paint", rough=0.38),
        "bar_red": m("市政·防撞桶警示红_sign", "#c82926", "paint", rough=0.40),
        "guard_white": m("市政·京式弧顶白护栏", "#eeede6", "paint", rough=0.30, metal=0.16),
        "rail_iron": m("市政·主辅路深灰铁艺栏_alu", "#3a4048", "metal", rough=0.42, metal=0.62),
        "rail_brown": m("市政·北四环深棕辅路护栏_alu", "#4d3a2e", "metal", rough=0.42, metal=0.58),
        "pole_galv": m("市政·热镀锌灯杆龙门杆_alu", "#a8aeb5", "metal", rough=0.34, metal=0.72),
        "shelter_dark": m("市政·公交候车亭深灰钢构_alu", "#32373e", "metal", rough=0.38, metal=0.62),
        "shelter_red": m("市政·公交亭暗红灯箱框", "#7e2428", "paint", rough=0.36),
        "shelter_glass": m("市政·公交候车亭清玻_storefront_glass", "#98b8c2", "storefront_glass", rough=0.04, metal=0.08),
        "poster_bus": m("市政·公交站发光公益海报", "#d8e2ea", "plain", rough=0.30, emit=0.75),
        "sign_blue": m("市政·交通指路蓝牌_sign", "#154d96", "paint", rough=0.32),
        "sign_green": m("市政·街名绿牌_sign", "#186b45", "paint", rough=0.34),
        "sign_white": m("市政·反光白字_sign", "#faf9f4", "paint", rough=0.26, emit=0.22),
        "lamp_emit": m("照明·路灯暖白LED", "#fff2d8", "plain", rough=0.20, emit=2.5),
        # Foliage (`summer_sophora` & `winter_street_tree`, `_LEAF_RE` compatible!)
        "bark": m("树木·国槐深褐树皮_bark", "#574d42", "plain", rough=0.88),
        "bark_white": m("树木·冬季涂白树干_bark", "#e5e3db", "paint", rough=0.78),
        "twig": m("树木·国槐枝条_twig", "#726557", "plain", rough=0.84),
        "sophora_l0": m("树木·国槐夏叶深翠_leaf", "#2f5227", "leaf", rough=0.74),
        "sophora_l1": m("树木·国槐夏叶中绿_leaf", "#3f6a32", "leaf", rough=0.72),
        "sophora_l2": m("树木·国槐夏叶嫩绿_leaf", "#55823f", "leaf", rough=0.70),
        "sophora_l3": m("树木·国槐夏叶向阳亮绿_leaf", "#6b984c", "leaf", rough=0.68),
        "pine0": m("树木·常绿桧柏深绿_pine0", "#223924", "leaf", rough=0.78),
        "pine1": m("树木·常绿桧柏青绿_pine1", "#314f30", "leaf", rough=0.75),
        # Tier-2 & Tier-3 Architectural Fabric Materials (100% Fenestrated + Daytime Blinds!)
        "plinth_stone": m("街坊·首层花岗岩基座_stone", "#55585e", "stone", rough=0.66, tile_m=2.2),
        "roof_dark": m("街坊·平屋面防水卷材_roof", "#484c52", "roof", rough=0.84, tile_m=4.0),
        "roof_red_tile": m("街坊·北四环红坡屋顶瓦_roof", "#b63e36", "roof", rough=0.58, tile_m=1.6),
        "interior_blinds": [
            m("街坊·室内日间百叶浅暖灰_plaster", "#c6ccd2", "plaster", rough=0.72),
            m("街坊·室内日间百叶米白_plaster", "#d2cbc0", "plaster", rough=0.74),
            m("街坊·室内日间办公中蓝灰_plaster", "#8292a0", "plaster", rough=0.70),
        ],
        "cbd_alu": m("街坊·现代银灰铝板_alu", "#cad2da", "metal", rough=0.30, metal=0.58),
        "cbd_charcoal": m("街坊·深炭灰金属框_alu", "#38414c", "metal", rough=0.38, metal=0.50),
        "stone_warm": m("街坊·公建干挂暖米石材_stone", "#d6cab6", "stone", rough=0.54, tile_m=2.4),
        "stone_tan": m("街坊·公建浅褐石材_stone", "#bfb098", "stone", rough=0.58, tile_m=2.4),
        "soho_white": m("街坊·SOHO纯白铝板", "#efeee8", "paint", rough=0.32, metal=0.14),
        "res_cream": m("街坊·北四环米白住宅墙_plaster", "#e2ded4", "plaster", rough=0.70, tile_m=2.4),
        "res_beige": m("街坊·海淀居住暖米涂料_plaster", "#d8c8b0", "plaster", rough=0.74, tile_m=2.6),
        "res_beige_dk": m("街坊·海淀居住深米腰线_plaster", "#b4a288", "plaster", rough=0.76, tile_m=2.4),
        "res_pink": m("街坊·北京砖红粉住宅墙_brick", "#ae6254", "brick", rough=0.76, tile_m=1.5),
        "res_brown": m("街坊·褐石学府公寓_stone", "#704d42", "stone", rough=0.72, tile_m=2.2),
        "school_cream": m("街坊·高校教学楼浅米墙_plaster", "#ebe2ce", "plaster", rough=0.70, tile_m=2.4),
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
    cyc_pal = traffic_palette(ir, prefix="ZGC_CYC_")
    cyc_pal["yellow_bike"] = m("单车·美团黄", "#efb822", "paint", rough=0.28, metal=0.15)
    cyc_pal["cyan_bike"] = m("单车·青桔青", "#1fa69a", "paint", rough=0.28, metal=0.15)
    cyc_pal["blue_bike"] = m("单车·哈啰蓝", "#1d78d8", "paint", rough=0.28, metal=0.15)
    p["cycle_pal"] = cyc_pal
    return p


# ============================================================================
# 1. CONTINUOUS 3.5x2.4km ROADS, UNDERPASS TRENCHES, CAMPUS PARKS & LINE 13 VIADUCT
# ============================================================================

def build_continuous_ground_roads_and_viaducts(
    ir: Any,
    p: Dict[str, Any],
    roads: Sequence[Dict[str, Any]],
    buildings: Sequence[Dict[str, Any]],
    clip_box: Any,
) -> s.Polygon:
    sc = ir.batch("zgc_unified_roads_underpasses_parks", category="core")
    x0, y0, x1, y1 = MASTER_BOUNDS
    pad = 54.0
    world_box = clip_box

    # Deep subgrade seal (`Z = -6.2m` under underpasses, `-0.24m` elsewhere)
    sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -3.25), (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad, 6.02), p["subgrade"])

    surface_bufs = []
    for r in roads:
        if not r.get("bridge"):
            surface_bufs.append(r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1))

    # Surveyed arterial corridor envelopes matching calibrated Baidu panoids 1:1!
    corridor_overrides = [
        # 中关村大街 / 中关村北大街 (`E ≈ -12473` at Hailong/Kemao, `-12498` at Bridge No. 1, `-12445` at Huangzhuang)
        (LineString([(-12432.0, 6800.0), (-12448.0, 7442.0), (-12473.0, 7928.0), (-12498.0, 8175.0), (-12508.0, 9300.0)]), 30.5),
        # 北四环西路 (Main + North/South Service Lanes `N ≈ 8128..8212`)
        (LineString([(-13400.0, 8154.0), (-12900.0, 8164.0), (-12498.0, 8180.0), (-11200.0, 8232.0), (-9800.0, 8288.0)]), 42.0),
        # 海淀大街 (`ZGC_02_facade`, `N ≈ 7850`)
        (LineString([(-13400.0, 7842.0), (-12584.0, 7852.0), (-12470.0, 7854.0)]), 19.5),
        # 丹棱街 (`ZGC_03_axis/facade`, `A01-DL-F/R`, `N ≈ 7438`)
        (LineString([(-13380.0, 7425.0), (-12616.0, 7436.2), (-12562.0, 7439.8), (-12455.0, 7446.5)]), 13.2),
        # 海淀中街 / 善缘街 (`ZGC_01_facade`)
        (LineString([(-12962.0, 7430.0), (-12948.0, 8138.0)]), 14.5),
        (LineString([(-12710.0, 7590.0), (-12708.0, 8148.0)]), 12.0),
        # 知春路 (`ZGC_04_axis/facade`, `A02-F/R`, `A02-QZ-F/R`, `N ≈ 7174`)
        (LineString([(-12440.0, 7196.0), (-10800.0, 7176.0), (-10488.0, 7173.5), (-9800.0, 7168.0)]), 24.0),
        # 成府路 (`WDK_01_facade/axis`, `A04-F/R`, `A05-F/R`, `A05-WD-F`, `N ≈ 8975 -> 9002`)
        (LineString([(-12505.0, 8916.0), (-11275.0, 8978.0), (-10730.0, 8998.0), (-10550.0, 9005.0), (-9800.0, 9025.0)]), 18.8),
        # 中关村东路 / 荷清路 (`E ≈ -10730`)
        (LineString([(-10665.0, 6800.0), (-10690.0, 8250.0), (-10732.0, 9000.0), (-10705.0, 9300.0)]), 18.5),
    ]
    for ln, hw_ov in corridor_overrides:
        surface_bufs.append(ln.buffer(hw_ov, cap_style=1, join_style=1))

    road_union = s.union_all(surface_bufs).intersection(world_box).simplify(0.22, preserve_topology=True)

    # Excavate the 2 real sunken main-road underpasses out of the surface Z=0.0 plane!
    n4_trench_w = s.box(-12725.0, 8158.6, -12530.0, 8186.8)
    n4_trench_e = s.box(-12466.0, 8158.6, -12315.0, 8186.8)
    zc_trench = s.box(-10608.0, 7169.8, -10368.0, 7185.6)
    trench_cutouts = s.union_all([n4_trench_w, n4_trench_e, zc_trench])

    road_surface = road_union.difference(trench_cutouts)
    sc.paint_shapely(road_surface, z=0.0, mat=p["asphalt_main"])

    # Build Zhichun Rd Sunken Main-Road Underpass (`E in [-10608..-10368], N in [7169.8..7185.6]`, `Z = -1.68m` under Line 13!)
    #   Leaves >= 5.1m wide clear 2-lane South Service Rd (`eye_y ≈ 7163.0..7164.7`) matching `ZGC_04_axis` & `A02-R` 1:1!
    n_zseg = 24
    xs_zc = np.linspace(-10608.0, -10368.0, n_zseg + 1)
    def _zc_under_z(xv: float) -> float:
        if -10525.0 <= xv <= -10445.0:
            return -1.68
        if xv < -10525.0:
            u = (xv - (-10608.0)) / 83.0
            return -1.68 * (u * u * (3.0 - 2.0 * u))
        u = (-10368.0 - xv) / 77.0
        return -1.68 * (u * u * (3.0 - 2.0 * u))

    for i in range(n_zseg):
        xa, xb = float(xs_zc[i]), float(xs_zc[i + 1])
        za, zb = _zc_under_z(xa), _zc_under_z(xb)
        zm, xm, sl = 0.5 * (za + zb), 0.5 * (xa + xb), xb - xa
        sc.beam((xa, 7177.7, za), (xb, 7177.7, zb), 15.8, 0.16, p["asphalt_main"])
        # Center white guardrail inside Zhichun sunken main road (`A02-F` & `A02-R`!)
        sc.beam((xa, 7177.7, za + 0.45), (xb, 7177.7, zb + 0.45), 0.10, 0.75, p["guard_white"])
        wh = max(0.24, 0.18 - zm)
        for yw in (7169.8, 7185.6):
            sc.box((xm, yw, 0.18 - 0.5 * wh), (sl + 0.05, 0.55, wh), p["curb_granite"])
            # Dark-grey wrought-iron safety fence separating Zhichun service roads from sunken underpass (`ZGC_04_axis`, `A02-F/R`!)
            sc.box((xm, yw, 0.98), (sl + 0.04, 0.06, 0.06), p["rail_iron"])
            sc.box((xm, yw, 0.26), (sl + 0.04, 0.05, 0.05), p["rail_iron"])
            for fk in range(4):
                sc.box((xa + (fk + 0.5) * (sl / 4.0), yw, 0.60), (0.04, 0.04, 0.80), p["rail_iron"])

    # Raised urban block sidewalk/plaza base (`Z = 0.15 m`) with granite curb skirts
    sidewalk_blocks = world_box.difference(road_union).simplify(0.25, preserve_topology=True)
    sc.paint_shapely(sidewalk_blocks, z=0.15, mat=p["sidewalk_paver"], skirt_z=0.0, skirt_mat=p["curb_granite"])

    # Campus green parks & water features (PKU South Campus, Zhongguancun West Park, CAS Green Mall)
    park_zones = [
        s.box(-13120.0, 8420.0, -12540.0, 9240.0),
        s.box(-12925.0, 7595.0, -12725.0, 7830.0),
        s.box(-11920.0, 7520.0, -11460.0, 7940.0),
    ]
    bldg_keep = s.union_all([b["poly"].buffer(2.8, join_style=2) for b in buildings]) if buildings else s.Polygon()
    parks_clean = s.union_all(park_zones).intersection(world_box).difference(road_union.buffer(2.5)).difference(bldg_keep).simplify(0.35, preserve_topology=True)
    sc.paint_shapely(parks_clean, z=0.158, mat=p["park_grass"])

    # Continuous Line 13 Elevated Viaduct Segments linking Zhichunlu Station (`N=7130..7215`) to Wudaokou Station (`N=8940..9062`)!
    viaduct_runs = [
        [(-10474.0, 6805.0, 5.4), (-10485.0, 7130.0, 5.4)],
        [(-10490.0, 7216.0, 5.4), (-10530.0, 7680.0, 5.2), (-10585.0, 8220.0, 5.4), (-10635.0, 8720.0, 5.5), (-10661.0, 8939.0, 5.6)],
        [(-10661.0, 9063.0, 5.6), (-10678.0, 9295.0, 5.4)],
    ]
    vd = ir.batch("zgc_line13_continuous_viaduct", category="core")
    for pts in viaduct_runs:
        for i in range(len(pts) - 1):
            x_a, y_a, z_a = pts[i]
            x_b, y_b, z_b = pts[i + 1]
            L = hypot(x_b - x_a, y_b - y_a)
            n_sub = max(1, int(round(L / 32.0)))
            for k in range(n_sub):
                t0, t1 = k / n_sub, (k + 1) / n_sub
                pa = (x_a + (x_b - x_a) * t0, y_a + (y_b - y_a) * t0, z_a + (z_b - z_a) * t0)
                pb = (x_a + (x_b - x_a) * t1, y_a + (y_b - y_a) * t1, z_a + (z_b - z_a) * t1)
                vd.beam(pa, pb, 9.6, 1.35, p["viaduct_conc"])
                vd.beam((pa[0] - 4.6, pa[1], pa[2] + 1.05), (pb[0] - 4.6, pb[1], pb[2] + 1.05), 0.22, 0.95, p["pole_galv"])
                vd.beam((pa[0] + 4.6, pa[1], pa[2] + 1.05), (pb[0] + 4.6, pb[1], pb[2] + 1.05), 0.22, 0.95, p["pole_galv"])
                if k > 0 and not road_union.contains(Point(pa[0], pa[1])):
                    vd.box((pa[0], pa[1], 0.5 * (pa[2] - 0.65)), (2.4, 1.4, pa[2] - 0.65), p["viaduct_pier"])

    return road_union


# ============================================================================
# 2. CORRIDOR STREETSCAPES: MARKINGS, GUARDRAILS, PLANTERS, SHELTERS, LAMPS & TREES
# ============================================================================

def _beijing_arch_guardrail(
    scope: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p: Dict[str, Any],
    z0: float = 0.0,
    cams: Sequence[Tuple[float, float]] = (),
    mat_override: int | None = None,
) -> None:
    if cams:
        segs = _clip_segment_from_cameras(p0, p1, cams, clear_r=4.95)
        for sa, sb in segs:
            _beijing_arch_guardrail(scope, sa, sb, p, z0=z0, cams=(), mat_override=mat_override)
        return
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 1.5:
        return
    gmat = p["guard_white"] if mat_override is None else mat_override
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    scope.box((cx, cy, z0 + 0.92), (L, 0.05, 0.05), gmat, local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.20), (L, 0.045, 0.045), gmat, local_yaw=yaw)
    n_posts = max(3, int(round(L / 0.55)))
    for i in range(n_posts + 1):
        t = i / n_posts
        px, py = p0[0] + dx * t, p0[1] + dy * t
        maj = i % 5 == 0
        scope.box((px, py, z0 + 0.52), (0.075 if maj else 0.032, 0.075 if maj else 0.032, 0.98 if maj else 0.76), gmat, local_yaw=yaw)
        if maj:
            scope.box((px, py, z0 + 0.04), (0.24, 0.36, 0.08), p["curb_granite"], local_yaw=yaw)


def _danleng_floral_planters(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any]) -> None:
    """Builds Danleng St's alternating dark-green winter hedge wraps & crimson-red floral troughs (`ZGC_03_axis/facade`, `A01-DL-F/R`!)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 2.8:
        return
    yaw = math.atan2(dy, dx)
    ux, uy = dx / L, dy / L
    s_cur, idx = 0.0, 0
    while s_cur + 2.8 <= L:
        is_flower = idx % 2 == 1
        blen = 2.95 if is_flower else 2.55
        if s_cur + blen > L:
            break
        cx = p0[0] + ux * (s_cur + 0.5 * blen)
        cy = p0[1] + uy * (s_cur + 0.5 * blen)
        if is_flower:
            scope.box((cx, cy, 0.25), (blen, 0.74, 0.50), p["shelter_dark"], local_yaw=yaw)
            scope.box((cx, cy, 0.58), (blen - 0.16, 0.60, 0.24), p["flower_red"], local_yaw=yaw)
        else:
            scope.box((cx, cy, 0.15), (blen, 0.76, 0.30), p["shelter_dark"], local_yaw=yaw)
            scope.box((cx, cy, 0.58), (blen - 0.06, 0.72, 0.62), p["wrap_green"], local_yaw=yaw)
        s_cur += blen + 0.25
        idx += 1


def _street_lamp(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], double_arm: bool = False, h: float = 10.5) -> None:
    lp = scope.child((x, y, 0.05), yaw)
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, h), 0.14, p["pole_galv"], segments=10, r2=0.08)
    for sgn in (-1.0, 1.0) if double_arm else (-1.0,):
        lp.beam((0.0, 0.0, h - 0.35), (0.0, sgn * 2.45, h + 0.42), 0.08, 0.08, p["pole_galv"])
        lp.box((0.0, sgn * 2.60, h + 0.38), (0.28, 0.62, 0.08), p["lamp_emit"])


def _bus_shelter(scope: Any, x: float, y: float, yaw: float, label: str, p: Dict[str, Any], length: float = 15.0) -> None:
    bs = scope.child((x, y, 0.12), yaw)
    bs.box((0.0, 0.0, 2.76), (length, 1.85, 0.14), p["shelter_dark"])
    bs.box((0.0, -0.86, 2.76), (length + 0.1, 0.12, 0.16), p["shelter_red"])
    for px in np.linspace(-0.5 * length + 0.8, 0.5 * length - 0.8, 4):
        bs.cylinder((float(px), 0.55, 0.0), (float(px), 0.55, 2.72), 0.075, p["shelter_dark"], segments=8)
    for bx in (-0.28 * length, 0.22 * length):
        bs.box((bx, 0.58, 1.42), (3.4, 0.18, 2.05), p["shelter_red"])
        bs.box((bx, 0.48, 1.42), (3.15, 0.04, 1.82), p["poster_bus"])
    bs.box((-0.5 * length + 0.5, -0.2, 1.45), (0.55, 0.22, 2.55), p["shelter_dark"])
    bs.text_3d(label, (-0.5 * length + 0.5, -0.34, 2.25), 0.24, p["sign_white"], max_width=0.48, depth=0.02)


def _blue_gantry_sign(scope: Any, x: float, y: float, yaw: float, top_txt: str, bot_txt: str, p: Dict[str, Any]) -> None:
    gs = scope.child((x, y, 0.12), yaw)
    gs.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.8), 0.19, p["pole_galv"], segments=10)
    gs.beam((0.0, 0.0, 6.1), (-5.8, 0.0, 6.1), 0.20, 0.55, p["pole_galv"])
    gs.box((-3.2, -0.14, 5.85), (4.8, 0.12, 2.55), p["sign_blue"])
    gs.text_3d(top_txt, (-3.2, -0.23, 6.45), 0.42, p["sign_white"], max_width=4.3, depth=0.035)
    gs.text_3d(bot_txt, (-3.2, -0.23, 5.35), 0.34, p["sign_white"], max_width=4.3, depth=0.03)


def _traffic_signal_gantry(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], arm_len: float = 7.8) -> None:
    """Cantilevered Beijing L-pole traffic signal gantry with horizontal 3-aspect LED heads & camera pods."""
    sg = scope.child((x, y, 0.12), yaw)
    sg.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.55), 0.16, p["pole_galv"], segments=10, r2=0.13)
    sg.box((0.0, 0.0, 0.22), (0.48, 0.48, 0.44), p["curb_granite"])
    sg.beam((0.0, 0.0, 6.18), (-arm_len, 0.0, 6.24), 0.15, 0.22, p["pole_galv"])
    sg.beam((0.0, 0.0, 5.45), (-1.45, 0.0, 6.18), 0.08, 0.08, p["pole_galv"])
    for hx in (-0.38 * arm_len, -0.78 * arm_len):
        sg.box((hx, -0.14, 6.18), (1.18, 0.24, 0.38), p["shelter_dark"])
        sg.box((hx - 0.36, -0.27, 6.18), (0.24, 0.04, 0.24), p["bar_red"])
        sg.box((hx, -0.27, 6.18), (0.24, 0.04, 0.24), p["haz_yellow"])
        sg.box((hx + 0.36, -0.27, 6.18), (0.24, 0.04, 0.24), p["screen_mint"])
    # Pedestrian signal box at Z=2.3m
    sg.box((0.0, -0.18, 2.35), (0.26, 0.22, 0.56), p["shelter_dark"])


def build_hero_corridor_streetscapes(ir: Any, p: Dict[str, Any]) -> None:
    st = ir.batch("zgc_hero_corridor_streetscapes", category="core")
    mk = ir.batch("zgc_road_markings", category="core")
    cyc_pal = p["cycle_pal"]
    sophora_leaves = (p["sophora_l0"], p["sophora_l1"], p["sophora_l2"], p["sophora_l3"])
    cams = _load_street_camera_xy()

    def _safe_beam_run(p0: Tuple[float, float], p1: Tuple[float, float], zc: float, w: float, h: float, mat: int) -> None:
        for sa, sb in _clip_segment_from_cameras(p0, p1, cams, clear_r=5.05):
            L = hypot(sb[0] - sa[0], sb[1] - sa[1])
            n_sub = max(1, int(math.ceil(L / 14.0)))
            for k in range(n_sub):
                t0, t1 = k / n_sub, (k + 1) / n_sub
                qa = (sa[0] + (sb[0] - sa[0]) * t0, sa[1] + (sb[1] - sa[1]) * t0, zc)
                qb = (sa[0] + (sb[0] - sa[0]) * t1, sa[1] + (sb[1] - sa[1]) * t1, zc)
                st.beam(qa, qb, w, h, mat)

    # ------------------------------------------------------------------
    # A. ZHONGGUANCUN AVE (`中关村大街`, `N in [7350..8140]`):
    #    - True 8-lane carriageway centerline (`e_mid = -12469.2` at Hailong/Kemao, `-12491.5` north of Haidian N. 1st St)
    #      so both center & bike-lane white arch guardrails sit >= 6.0m from all driving cameras!
    #    - Red Non-Motorized Bike Lanes (`A01-K1` left foreground & `ZGC_02_facade` intersection!)
    #    - West & East Bus Shelters (`A01-F` left foreground occluding lower West pier!)
    #    - Winter Deciduous Street Trees north of Haidian Ave (`A01-F/R`, `A01-K1`, `ZGC_02_facade`) & Summer Sophoras south!
    # ------------------------------------------------------------------
    for n0, n1, e_mid in ((7462.0, 7832.0, -12462.0), (7876.0, 8036.0, -12469.2), (8052.0, 8128.0, -12491.5)):
        _beijing_arch_guardrail(st, (e_mid, n0), (e_mid, n1), p, z0=0.0, cams=cams)
        _beijing_arch_guardrail(st, (e_mid - 14.0, n0), (e_mid - 14.0, n1), p, z0=0.0, cams=cams)
        _beijing_arch_guardrail(st, (e_mid + 14.0, n0), (e_mid + 14.0, n1), p, z0=0.0, cams=cams)
        st.box((e_mid - 17.2, 0.5 * (n0 + n1), 0.004), (4.8, n1 - n0, 0.005), p["bikelane_red"])
        st.box((e_mid + 17.2, 0.5 * (n0 + n1), 0.004), (4.8, n1 - n0, 0.005), p["bikelane_red"])

    # Exact West Bus Shelter south of A01 Overpass (`A01-F` left foreground!) & East Bus Shelter (`ZGC_02_axis` left!)
    _bus_shelter(st, -12487.2, 7902.5, pi * 0.5, "中关村南", p, length=18.0)
    _bus_shelter(st, -12454.5, 7904.0, -pi * 0.5, "中关村南", p, length=18.0)

    # `中关村大街` Green Street Name Plaque on West Curb (`A01-K1` left foreground!)
    sn_a01 = st.child((-12510.8, 8078.5, 0.15), -pi * 0.5)
    sn_a01.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.35), 0.05, p["haz_yellow"], segments=8)
    sn_a01.box((0.0, 0.0, 2.25), (1.35, 0.08, 0.44), p["sign_green"])
    sn_a01.text_3d("中关村大街", (0.0, -0.06, 2.25), 0.20, p["sign_white"], max_width=1.2, depth=0.02)

    for idx_t, ny_t in enumerate(range(7475, 8115, 22)):
        if 7912 <= ny_t <= 7944 or 7835 <= ny_t <= 7868:
            continue
        ex_c = -12469.5 - (ny_t - 7928.0) * 0.036
        for sgn_s in (-1.0, 1.0):
            tx_z = ex_c + sgn_s * 21.2
            if not _cam_clear(tx_z, float(ny_t), cams, 5.4):
                continue
            if ny_t <= 7845:
                summer_sophora(st.child((tx_z, float(ny_t), 0.15)), Random(1100 + idx_t * 2 + int(sgn_s > 0)), p["bark"], p["twig"], sophora_leaves, scale=0.94, distant=True)
            elif not (8035 <= ny_t <= 8068):
                winter_street_tree(st.child((tx_z, float(ny_t), 0.15)), Random(1300 + idx_t * 2 + int(sgn_s > 0)), p["bark"], p["twig"], scale=1.02, fine_branches=(abs(ny_t - 7950) < 75), lime=p["bark_white"])
        if idx_t % 2 == 0:
            if _cam_clear(ex_c - 14.1, float(ny_t), cams, 5.0):
                _street_lamp(st, ex_c - 14.1, float(ny_t), pi * 0.5, p, double_arm=True)
            if _cam_clear(ex_c + 14.1, float(ny_t), cams, 5.0):
                _street_lamp(st, ex_c + 14.1, float(ny_t), -pi * 0.5, p, double_arm=True)

    # Zhongguancun North Ave (`中关村北大街`, PKU East Gate — Tsinghua West, `N in [8230..9210]`)
    _beijing_arch_guardrail(st, (-12500.0, 8235.0), (-12507.5, 8890.0), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-12508.2, 8940.0), (-12510.0, 9210.0), p, z0=0.0, cams=cams)
    _bus_shelter(st, -12525.5, 8580.0, pi * 0.5, "中关园北站", p, length=15.0)
    _bus_shelter(st, -12482.5, 8585.0, -pi * 0.5, "中关园北站", p, length=15.0)
    for idx_zn, ny_zn in enumerate(range(8250, 9205, 42)):
        if 8892 <= ny_zn <= 8942:
            continue
        ex_zn = -12499.0 - (ny_zn - 8220.0) * 0.010
        summer_sophora(st.child((ex_zn - 21.0, float(ny_zn), 0.15)), Random(1500 + idx_zn), p["bark"], p["twig"], sophora_leaves, scale=0.96, distant=True)
        summer_sophora(st.child((ex_zn + 21.0, float(ny_zn), 0.15)), Random(1600 + idx_zn), p["bark"], p["twig"], sophora_leaves, scale=0.96, distant=True)
        _street_lamp(st, ex_zn - 13.0, float(ny_zn), pi * 0.5, p, double_arm=True)
        _street_lamp(st, ex_zn + 13.0, float(ny_zn), -pi * 0.5, p, double_arm=True)

    # Haidian Ave (`海淀大街`, `E in [-13180..-12505], N ≈ 7848..7854`, with red bike-lane intersection strips & winter trees!)
    _beijing_arch_guardrail(st, (-13180.0, 7845.5), (-12625.0, 7851.5), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-13180.0, 7855.0), (-12635.0, 7860.8), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-13180.0, 7836.0), (-12510.0, 7843.2), p, z0=0.0, cams=cams)
    st.box((-12595.0, 7866.8, 0.004), (58.0, 3.8, 0.005), p["bikelane_red"])
    _bus_shelter(st, -12785.0, 7864.5, pi, "海淀中街", p, length=15.0)
    _bus_shelter(st, -12780.0, 7831.5, 0.0, "海淀中街", p, length=15.0)
    for idx_hd, hx_t in enumerate(range(-13160, -12515, 28)):
        hy_c = 7845.0 + (hx_t - (-13200.0)) * 0.0115
        if hx_t < -12660 and _cam_clear(float(hx_t), hy_c + 16.5, cams, 5.4):
            winter_street_tree(st.child((float(hx_t), hy_c + 16.5, 0.15)), Random(1700 + idx_hd), p["bark"], p["twig"], scale=0.96, fine_branches=(hx_t > -12750), lime=p["bark_white"])
        if not (-12970 <= hx_t <= -12935 or -12722 <= hx_t <= -12695) and _cam_clear(float(hx_t), hy_c - 16.5, cams, 5.4):
            winter_street_tree(st.child((float(hx_t), hy_c - 16.5, 0.15)), Random(1800 + idx_hd), p["bark"], p["twig"], scale=0.96, fine_branches=False, lime=p["bark_white"])
        if _cam_clear(float(hx_t), hy_c - 10.5, cams, 5.0):
            _street_lamp(st, float(hx_t), hy_c - 10.5, pi, p, double_arm=False, h=10.2)

    # ------------------------------------------------------------------
    # B. DANLENG ST (`丹棱街`, `E in [-12720..-12465], N ≈ 7438`)
    # ------------------------------------------------------------------
    dl_yaw = radians(3.98)
    _danleng_floral_planters(st, (-12675.0, 7439.5), (-12594.8, 7445.1), p)
    _danleng_floral_planters(st, (-12582.0, 7446.0), (-12485.0, 7452.7), p)
    _danleng_floral_planters(st, (-12675.0, 7424.5), (-12485.0, 7437.7), p)
    for lx_d in (-12628.0, -12594.4, -12562.0, -12528.0):
        ly_n = 7438.0 + (lx_d - (-12605.6)) * math.tan(dl_yaw) + 7.5
        if _cam_clear(lx_d, ly_n, cams, 5.0):
            _street_lamp(st, lx_d, ly_n, 0.0, p, double_arm=False, h=9.8)
    _blue_gantry_sign(st, -12515.0, 7432.5, -pi * 0.5, "中关村大街", "北四环   海淀黄庄", p)
    for idx_d, dx_t in enumerate(range(-12668, -12490, 12)):
        if -12595 <= dx_t <= -12582:
            continue
        dy_c = 7437.5 + (dx_t - (-12605.6)) * math.tan(dl_yaw)
        if _cam_clear(float(dx_t), dy_c + 12.2, cams, 5.4):
            winter_street_tree(st.child((float(dx_t), dy_c + 12.2, 0.15)), Random(2100 + idx_d), p["bark"], p["twig"], scale=0.92, fine_branches=(-12626 <= dx_t <= -12555), lime=p["bark_white"])
        if _cam_clear(float(dx_t), dy_c - 12.2, cams, 5.4):
            winter_street_tree(st.child((float(dx_t), dy_c - 12.2, 0.15)), Random(2200 + idx_d), p["bark"], p["twig"], scale=0.92, fine_branches=(-12626 <= dx_t <= -12555), lime=p["bark_white"])
    for bi_d, bx_d in enumerate(np.arange(-12618.0, -12596.0, 1.15)):
        by_d = 7437.5 + (float(bx_d) - (-12605.6)) * math.tan(dl_yaw) + 11.4
        if _cam_clear(float(bx_d), by_d, cams, 5.2):
            shared_cycle(st.child((float(bx_d), by_d, 0.15), pi * 0.5), cyc_pal, cyc_pal["blue_bike" if bi_d % 2 == 0 else "yellow_bike"])

    # ------------------------------------------------------------------
    # C. NORTH 4TH RING WEST RD (`北四环西路`, `E in [-13050..-12450]`):
    #    - `ZGC_01_facade` South Service Rd Dark-Brown Motor/Bike Guardrail + Red Bike Lane + Winter Street Trees!
    #    - White V-Chevron Gore Markings + Yellow-Red Crash Barrel + `出口 中关村大街` Sign (`ZGC_01_axis`, `B01-F/R`!)
    # ------------------------------------------------------------------
    for vi in range(7):
        vx = -12918.0 + vi * 3.8
        vw = 0.7 + vi * 0.42
        mk.beam((vx, 8148.8, 0.01), (vx - 2.2, 8148.8 + vw, 0.01), 0.32, 0.008, p["paint_white"])
        mk.beam((vx, 8148.8, 0.01), (vx - 2.2, 8148.8 - vw, 0.01), 0.32, 0.008, p["paint_white"])
    st.cylinder((-12888.5, 8149.0, 0.0), (-12888.5, 8149.0, 0.92), 0.52, p["haz_yellow"], segments=14)
    st.cylinder((-12888.5, 8149.0, 0.32), (-12888.5, 8149.0, 0.62), 0.53, p["bar_red"], segments=14)
    ex_b1 = st.child((-12884.5, 8149.2, 0.05), -pi * 0.5)
    ex_b1.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.2), 0.10, p["pole_galv"], segments=8)
    ex_b1.box((0.0, 0.0, 3.3), (0.10, 1.55, 2.25), p["sign_blue"])
    ex_b1.text_3d("出口", (-0.08, 0.0, 3.85), 0.36, p["sign_white"], local_yaw=-pi * 0.5, max_width=1.3, depth=0.03)
    ex_b1.text_3d("中关村大街", (-0.08, 0.0, 2.95), 0.24, p["sign_white"], local_yaw=-pi * 0.5, max_width=1.35, depth=0.025)

    _blue_gantry_sign(st, -12832.0, 8134.5, -pi * 0.5, "中关村一号桥", "中关村大街  海淀大街", p)
    _blue_gantry_sign(st, -12652.0, 8142.5, -pi * 0.5, "中关村二桥", "学院路   北四环中路", p)
    _beijing_arch_guardrail(st, (-12884.0, 8151.2), (-12726.0, 8157.8), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-12688.0, 8143.5), (-12562.0, 8148.2), p, z0=0.0, cams=cams)
    # Dark-brown ornamental service/bike guardrail & red bike lane in front of Ideal International Plaza (`ZGC_01_facade` foreground!)
    _beijing_arch_guardrail(st, (-13048.0, 8130.8), (-12958.0, 8130.8), p, z0=0.0, cams=cams, mat_override=p["rail_brown"])
    st.box((-13003.0, 8128.0, 0.004), (92.0, 4.2, 0.005), p["bikelane_red"])

    for idx_b, bx_n in enumerate(range(-13042, -12550, 16)):
        # Keep winter street trees right in front of Ideal International Plaza (`E in [-13042..-12966], N = 8118.5` & along service curb `8125.0`)
        if not (-12960 <= bx_n <= -12936) and _cam_clear(float(bx_n), 8124.2, cams, 5.5):
            winter_street_tree(st.child((float(bx_n), 8124.2, 0.15)), Random(3100 + idx_b), p["bark"], p["twig"], scale=1.06, fine_branches=(-13005 <= bx_n <= -12880), lime=p["bark_white"])
        if _cam_clear(float(bx_n), 8194.5, cams, 5.5):
            winter_street_tree(st.child((float(bx_n), 8194.5, 0.15)), Random(3200 + idx_b), p["bark"], p["twig"], scale=1.08, fine_branches=False)
        if idx_b % 2 == 0 and _cam_clear(float(bx_n), 8158.8, cams, 5.2):
            _street_lamp(st, float(bx_n), 8158.8, 0.0, p, double_arm=True, h=11.2)
    # Winter trees along Haidian Middle St flanking Ideal International Plaza's East facade (`ZGC_01_facade` center-right!)
    for idx_hm, hy_m in enumerate((8076.0, 8090.0, 8104.0, 8115.5)):
        if _cam_clear(-12978.0, hy_m, cams, 5.5):
            winter_street_tree(st.child((-12978.0, hy_m, 0.15)), Random(3280 + idx_hm), p["bark"], p["twig"], scale=1.04, fine_branches=True, lime=p["bark_white"])

    # ------------------------------------------------------------------
    # D. ZHICHUN RD (`知春路`, `E in [-10900..-10320]`):
    #    - Center Double-Arm Streetlights (`ZGC_04_axis`, `A02-F`, `A02-R`!)
    #    - South Raised Terrace Winter Trees (`ZGC_04_axis` & `A02-R` right!)
    #    - West Aging-Block Sector (`E in [-10860..-10720]`): Sophora Trees (`>= 5.4m` from cameras!) & Parked Delivery E-Bikes!
    # ------------------------------------------------------------------
    for lx_z in (-10585.0, -10548.0, -10509.5, -10452.0, -10412.0, -10372.0):
        if _cam_clear(lx_z, 7169.8, cams, 5.0):
            _street_lamp(st, lx_z, 7169.8, 0.0, p, double_arm=True, h=11.0)
    for idx_zt, zx_rt in enumerate((-10578.0, -10558.0, -10538.0, -10514.0, -10498.0)):
        winter_street_tree(st.child((zx_rt, 7149.5, 4.10)), Random(4050 + idx_zt), p["bark"], p["twig"], scale=1.02, fine_branches=True)
    for idx_z, zx_t in enumerate((-10834.0, -10820.5, -10804.5, -10776.5, -10760.0, -10744.0)):
        if _cam_clear(zx_t, 7156.5, cams, 5.5):
            summer_sophora(st.child((zx_t, 7156.5, 0.15)), Random(4100 + idx_z), p["bark"], p["twig"], sophora_leaves, scale=0.88)
        if _cam_clear(zx_t, 7174.2, cams, 5.5):
            summer_sophora(st.child((zx_t, 7174.2, 0.15)), Random(4200 + idx_z), p["bark"], p["twig"], sophora_leaves, scale=0.92)
    for bi_z, bx_z in enumerate(np.arange(-10808.0, -10776.0, 1.55)):
        if _cam_clear(float(bx_z), 7153.5, cams, 5.2):
            shared_cycle(st.child((float(bx_z), 7153.5, 0.15), -pi * 0.5), cyc_pal, cyc_pal["blue_bike" if bi_z % 2 else "yellow_bike"], electric=True)

    # ------------------------------------------------------------------
    # E. CHENGFU RD (`成府路`, TusPark `E in [-11420..-11140]` & Wudaokou `E in [-10880..-10520]`):
    #    - TusPark: Clipped Dark-Green Boxwood Median Hedge separating South Service Lane from Main Lanes (`N ≈ 8976.8 -> 8987.8`)
    #      + North Main/Bike White Arch Guardrail (`N ≈ 8984.5 -> 8995.5`), matching `WDK_01_facade`, `A04-F/R` 1:1 with >= 6.0m camera clearance!
    #    - Wudaokou West & East: North Bike-Lane White Arch Guardrail (`WDK_01_axis`, `A05-R` left!) + East Center White Guardrail
    #      (stopping cleanly before Wangzhuang Rd intersection `[-10576..-10538]`!) + East Green-Panel Bike Dividers on Orange Curbs (`A05-WD-F`!)
    # ------------------------------------------------------------------
    _safe_beam_run((-11410.0, 8973.2), (-11140.0, 8984.5), 0.45, 1.65, 0.85, p["hedge_dark"])
    _safe_beam_run((-11410.0, 8973.2), (-11140.0, 8984.5), 0.14, 1.85, 0.28, p["curb_granite"])
    _beijing_arch_guardrail(st, (-11405.0, 8981.8), (-11145.0, 8993.2), p, z0=0.0, cams=cams)
    for idx_cf, cx_t in enumerate(range(-11390, -11155, 15)):
        ny_cf = 8979.0 + (cx_t - (-11252.0)) * 0.042
        if _cam_clear(float(cx_t), ny_cf + 15.2, cams, 5.4):
            winter_street_tree(st.child((float(cx_t), ny_cf + 15.2, 0.15)), Random(5100 + idx_cf), p["bark"], p["twig"], scale=0.95, fine_branches=(-11315 <= cx_t <= -11205))
        if _cam_clear(float(cx_t), ny_cf - 16.5, cams, 5.4):
            winter_street_tree(st.child((float(cx_t), ny_cf - 16.5, 0.15)), Random(5200 + idx_cf), p["bark"], p["twig"], scale=0.95, fine_branches=(-11315 <= cx_t <= -11205))
        if idx_cf % 2 == 0 and _cam_clear(float(cx_t), ny_cf - 1.4, cams, 5.0):
            _street_lamp(st, float(cx_t), ny_cf - 1.4, 0.0, p, double_arm=False, h=10.4)

    # Wudaokou West (`E in [-10885..-10742]`): North & South bike-lane white arch guardrails (`WDK_01_axis` & `A05-R` left!)
    _beijing_arch_guardrail(st, (-10885.0, 9000.2), (-10748.0, 9004.2), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-10885.0, 8987.2), (-10748.0, 8990.5), p, z0=0.0, cams=cams)
    # Wudaokou Underpass & East (`E in [-10708..-10578]` and `[-10536..-10512]`, stopping cleanly at Wangzhuang Rd intersection!)
    _beijing_arch_guardrail(st, (-10708.0, 9000.2), (-10578.0, 9004.6), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-10536.0, 9006.0), (-10512.0, 9006.8), p, z0=0.0, cams=cams)
    # Signature Wudaokou East Green-Panel Bike-Lane Dividers on Orange-Red Curbs (`E in [-10640..-10578]`, `A05-WD-F` foreground!)
    for sgn_w in (-1.0, 1.0):
        y_a = 9003.2 + sgn_w * 11.2
        y_b = 9005.6 + sgn_w * 11.2
        _safe_beam_run((-10640.0, y_a), (-10578.0, y_b), 0.14, 0.72, 0.28, p["curb_orange"])
        _safe_beam_run((-10640.0, y_a), (-10578.0, y_b), 0.62, 0.52, 0.72, p["screen_mint"])
        _safe_beam_run((-10640.0, y_a), (-10578.0, y_b), 0.98, 0.42, 0.24, p["hedge_dark"])
    for idx_wk, wx_t in enumerate(range(-10870, -10525, 16)):
        if -10745 <= wx_t <= -10642 or -10576 <= wx_t <= -10538:
            continue
        wy_c = 9001.0 + (wx_t - (-10661.0)) * 0.032
        if _cam_clear(float(wx_t), wy_c + 15.2, cams, 5.4):
            winter_street_tree(st.child((float(wx_t), wy_c + 15.2, 0.15)), Random(5500 + idx_wk), p["bark"], p["twig"], scale=1.05, fine_branches=(-10820 <= wx_t <= -10585))
        if _cam_clear(float(wx_t), wy_c - 15.2, cams, 5.4):
            winter_street_tree(st.child((float(wx_t), wy_c - 15.2, 0.15)), Random(5600 + idx_wk), p["bark"], p["twig"], scale=1.04, fine_branches=(-10820 <= wx_t <= -10585))
        if idx_wk % 2 == 0 and _cam_clear(float(wx_t), wy_c + 11.4, cams, 5.0):
            _street_lamp(st, float(wx_t), wy_c + 11.4, 0.0, p, double_arm=False, h=10.2)

    # Full-Corridor Extensions: Zhichun Rd West/East, Zhongguancun East Rd (`中关村东路`), Chengfu Mid & Campus Green Parks
    # 1) Zhichun Rd West & East (`E in [-12400..-10875]` and `[-10340..-9900]`)
    _beijing_arch_guardrail(st, (-12395.0, 7195.2), (-10875.0, 7176.8), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-10345.0, 7172.0), (-9905.0, 7168.8), p, z0=0.0, cams=cams)
    _safe_beam_run((-12395.0, 7206.5), (-10885.0, 7188.2), 0.42, 1.5, 0.72, p["hedge_dark"])
    _safe_beam_run((-12395.0, 7184.0), (-10885.0, 7165.8), 0.42, 1.5, 0.72, p["hedge_dark"])
    _bus_shelter(st, -11620.0, 7206.0, pi, "知春里站", p, length=16.0)
    _bus_shelter(st, -11615.0, 7165.0, 0.0, "知春里站", p, length=16.0)
    for idx_zw, zx_w in enumerate(list(range(-12385, -10875, 58)) + list(range(-10335, -9905, 56))):
        if -10700 <= zx_w <= -10640:
            continue
        zy_c = 7176.0 - (zx_w - (-10800.0)) * 0.012
        summer_sophora(st.child((float(zx_w), zy_c + 20.5, 0.15)), Random(6100 + idx_zw), p["bark"], p["twig"], sophora_leaves, scale=0.96, distant=True)
        summer_sophora(st.child((float(zx_w), zy_c - 20.5, 0.15)), Random(6200 + idx_zw), p["bark"], p["twig"], sophora_leaves, scale=0.96, distant=True)
        _street_lamp(st, float(zx_w), zy_c + 11.2, 0.0, p, double_arm=True, h=10.8)

    # 2) Zhongguancun East Rd (`中关村东路`, `N in [7215..8965], E ≈ -10668 -> -10730`)
    _beijing_arch_guardrail(st, (-10668.0, 7220.0), (-10689.0, 8210.0), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-10691.0, 8290.0), (-10729.0, 8968.0), p, z0=0.0, cams=cams)
    _safe_beam_run((-10678.0, 7220.0), (-10699.0, 8210.0), 0.40, 1.35, 0.68, p["hedge_dark"])
    _safe_beam_run((-10658.0, 7220.0), (-10679.0, 8210.0), 0.40, 1.35, 0.68, p["hedge_dark"])
    _bus_shelter(st, -10704.0, 7820.0, pi * 0.5, "中关村东路", p, length=15.0)
    _bus_shelter(st, -10662.0, 7825.0, -pi * 0.5, "中关村东路", p, length=15.0)
    for idx_ze, ny_ze in enumerate(range(7235, 8965, 58)):
        if 8210 <= ny_ze <= 8295:
            continue
        t_ze = (ny_ze - 7200.0) / 1800.0
        ex_ze = -10667.0 + (-10731.0 - (-10667.0)) * t_ze
        summer_sophora(st.child((ex_ze - 16.5, float(ny_ze), 0.15)), Random(6500 + idx_ze), p["bark"], p["twig"], sophora_leaves, scale=0.95, distant=True)
        summer_sophora(st.child((ex_ze + 16.5, float(ny_ze), 0.15)), Random(6600 + idx_ze), p["bark"], p["twig"], sophora_leaves, scale=0.95, distant=True)
        _street_lamp(st, ex_ze - 10.2, float(ny_ze), pi * 0.5, p, double_arm=False, h=10.2)
        _street_lamp(st, ex_ze + 10.2, float(ny_ze), -pi * 0.5, p, double_arm=False, h=10.2)

    # 3) Chengfu Rd West & Mid (`E in [-12465..-11415]` and `[-11135..-10890]`)
    _beijing_arch_guardrail(st, (-12465.0, 8918.0), (-11415.0, 8970.5), p, z0=0.0, cams=cams)
    _beijing_arch_guardrail(st, (-11135.0, 8983.0), (-10890.0, 8994.2), p, z0=0.0, cams=cams)
    for idx_cm, cx_m in enumerate(list(range(-12450, -11420, 62)) + list(range(-11125, -10895, 48))):
        cy_m = 8916.0 + (cx_m - (-12505.0)) * (62.0 / 1230.0)
        summer_sophora(st.child((float(cx_m), cy_m + 15.8, 0.15)), Random(6800 + idx_cm), p["bark"], p["twig"], sophora_leaves, scale=0.94, distant=True)
        summer_sophora(st.child((float(cx_m), cy_m - 15.8, 0.15)), Random(6900 + idx_cm), p["bark"], p["twig"], sophora_leaves, scale=0.94, distant=True)
        _street_lamp(st, float(cx_m), cy_m + 10.2, 0.0, p, double_arm=False, h=10.2)

    # 4) Campus & Central Park Groves (Zhongguancun West Park, PKU South Grove, CAS Green Mall)
    park_tree_seeds = [
        (-12885.0, 7640.0), (-12815.0, 7710.0), (-12765.0, 7780.0), (-12865.0, 7765.0),
        (-11850.0, 7600.0), (-11730.0, 7710.0), (-11600.0, 7810.0), (-11800.0, 7800.0),
        (-12960.0, 8540.0), (-12820.0, 8640.0), (-12660.0, 8680.0), (-12860.0, 8820.0),
    ]
    for idx_pk, (px_t, py_t) in enumerate(park_tree_seeds):
        summer_sophora(st.child((px_t, py_t, 0.16)), Random(7200 + idx_pk), p["bark"], p["twig"], sophora_leaves, scale=1.08, distant=True)
        evergreen_cypress(st.child((px_t + 9.5, py_t - 6.5, 0.16)), Random(7300 + idx_pk), p["bark"], (p["pine0"], p["pine1"]), height=8.4, radius=1.58)

    # 5) Cantilevered Traffic Signal Gantries (`交通信号龙门架`) at 10 Major Intersections
    signal_gantries = [
        (-12481.5, 8133.5, 0.0, 8.2),          # ZGC Bridge No. 1 South Stop Line (`A01-K1`)
        (-12457.5, 7868.5, pi, 8.0),           # ZGC Ave x Haidian Ave NE
        (-12488.5, 7838.5, 0.0, 8.0),          # ZGC Ave x Haidian Ave SW
        (-12935.5, 8133.8, -pi * 0.5, 7.2),    # North 4th Ring South Service x Haidian Middle St
        (-10652.0, 7161.5, -pi * 0.5, 7.6),    # Zhichun Rd x ZGC East Rd SE
        (-10682.0, 7188.5, pi * 0.5, 7.6),     # Zhichun Rd x ZGC East Rd NW
        (-12428.0, 7182.0, -pi * 0.5, 7.8),    # Zhichun Rd x ZGC Ave
        (-10715.5, 8988.5, -pi * 0.5, 7.4),    # Chengfu Rd x ZGC East Rd / Heqing Rd SE (`A05-F`)
        (-10746.5, 9011.5, pi * 0.5, 7.4),     # Chengfu Rd x ZGC East Rd / Heqing Rd NW
        (-10542.0, 8993.8, -pi * 0.5, 7.2),    # Chengfu Rd x Wangzhuang Rd (`A05-WD-F`)
    ]
    for sgx, sgy, sgyaw, sglen in signal_gantries:
        _traffic_signal_gantry(st, sgx, sgy, sgyaw, p, arm_len=sglen)

    # ------------------------------------------------------------------
    # F. THERMOPLASTIC LANE LINES, DOUBLE-YELLOW LINES & ZEBRA CROSSWALKS
    # ------------------------------------------------------------------
    dashed_corridors = [
        (-12462.0, 7450.0, -12473.0, 8040.0, (-8.8, -5.4, -2.0, 2.0, 5.4, 8.8)),  # Zhongguancun Ave
        (-12495.0, 8050.0, -12500.0, 8134.0, (-8.6, -5.2, 5.2, 8.6)),             # ZGC Ave Bridge 1 South (`A01-K1`)
        (-12500.0, 8230.0, -12510.0, 9210.0, (-6.8, -3.4, 3.4, 6.8)),             # Zhongguancun North Ave
        (-13180.0, 7845.0, -12505.0, 7853.0, (-6.6, -3.3, 3.3, 6.6)),             # Haidian Ave
        (-13020.0, 8141.0, -12550.0, 8154.0, (-3.4, 3.4)),                        # North 4th Ring South Service Rd (`B01-F/R/K1`)
        (-12670.0, 7432.0, -12475.0, 7446.0, (-3.6, 3.6)),                        # Danleng St (`ZGC_03_axis`, `A01-DL-F/R`)
        (-12395.0, 7195.0, -10875.0, 7176.8, (-6.8, -3.4, 3.4, 6.8)),             # Zhichun Rd West-Mid
        (-10860.0, 7164.0, -10340.0, 7161.5, (-2.8,)),                            # Zhichun South Service Rd (`ZGC_04_axis`, `A02-F/R`)
        (-10340.0, 7172.0, -9905.0, 7168.8, (-6.8, -3.4, 3.4, 6.8)),              # Zhichun Rd East
        (-10668.0, 7220.0, -10729.0, 8968.0, (-6.2, -3.1, 3.1, 6.2)),             # Zhongguancun East Rd
        (-12465.0, 8918.0, -11415.0, 8970.5, (-4.2, 4.2)),                        # Chengfu Rd West
        (-11400.0, 8971.0, -11140.0, 8982.5, (-4.2, 4.2)),                        # Chengfu Rd TusPark (`A04-F/R`)
        (-11135.0, 8983.0, -10890.0, 8994.2, (-4.2, 4.2)),                        # Chengfu Rd Mid
        (-10885.0, 8995.0, -10520.0, 9006.5, (-6.2, -3.1, 3.1, 6.2)),             # Chengfu Rd Wudaokou (`WDK_01_axis`, `A05-F/R`, `A05-WD-F`)
    ]
    for xa, ya, xb, yb, offs in dashed_corridors:
        dx, dy = xb - xa, yb - ya
        L = hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        for off in offs:
            for sd in np.arange(4.0, L - 5.0, 9.0):
                mk.box((xa + ux * (sd + 1.8) + nx * off, ya + uy * (sd + 1.8) + ny * off, 0.008), (3.6, 0.14, 0.006), p["paint_white"], local_yaw=yaw)

    # Double-Yellow Centerline on Danleng St (`ZGC_03_axis`, `A01-DL-F/R`!) & Haidian Ave (`ZGC_02_facade`)
    for xa, ya, xb, yb in ((-12675.0, 7431.7, -12472.0, 7446.0), (-12750.0, 7850.0, -12490.0, 7853.5)):
        yaw = math.atan2(yb - ya, xb - xa)
        L = hypot(xb - xa, yb - ya)
        cx, cy = 0.5 * (xa + xb), 0.5 * (ya + yb)
        nx, ny = -(yb - ya) / L, (xb - xa) / L
        for sgn in (-0.18, 0.18):
            mk.box((cx + nx * sgn, cy + ny * sgn, 0.008), (L, 0.13, 0.006), p["paint_yellow"], local_yaw=yaw)

    # Key Zebra Crosswalks (`ZGC_01_facade`, `ZGC_02_facade`, `A01-K1`, `A05-F/R`!)
    zebras = [
        (-12949.5, 8136.5, 16.0, 0.0),          # North 4th Ring South Service Rd (`ZGC_01_facade` foreground!)
        (-12951.5, 8124.5, 15.0, pi * 0.5),     # Haidian Middle St N-S Crosswalk (`ZGC_01_facade` foreground!)
        (-12598.0, 7853.0, 22.0, pi * 0.5),     # Haidian Ave x Bingjiao Hutong (`ZGC_02_facade`!)
        (-12628.0, 7872.0, 16.0, 0.0),          # Bingjiao Hutong North Crosswalk (`ZGC_02_facade`!)
        (-12495.0, 8134.5, 26.0, 0.0),          # Zhongguancun Bridge No. 1 South Stop Line (`A01-K1`!)
        (-10718.5, 8999.0, 22.0, pi * 0.5),     # Wudaokou West Heqing Rd Crosswalk (`A05-F` foreground!)
        (-10661.0, 8983.5, 16.0, 0.0),          # Wudaokou Under-Bridge South Crosswalk (`WDK_01_axis` / `A05-F`!)
    ]
    for zx, zy, zw, zyaw in zebras:
        zsc = mk.child((zx, zy, 0.009), zyaw)
        n_st_z = int(zw / 1.1)
        for k in range(n_st_z):
            ux = -0.5 * zw + (k + 0.5) * (zw / n_st_z)
            zsc.box((ux, 0.0, 0.0), (0.52, 3.8, 0.006), p["paint_white"])


# ============================================================================
# 3. 100% FENESTRATED 1,700+ TIER-2 & TIER-3 URBAN FABRIC BUILDINGS
# ============================================================================

def build_all_urban_fabric_buildings(ir: Any, p: Dict[str, Any], buildings: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    corr_sc = ir.batch("zgc_tier2_corridor_buildings", category="core")
    fab_sc = ir.batch("zgc_tier3_fabric_buildings", category="core")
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


def _add_hipped_red_roof(scope: Any, part: Polygon, z0: float, roof_mat: int) -> None:
    """Adds a bright terracotta-red hipped roof (`红顶六层板楼`) on North 4th Ring north-bank residential slabs."""
    mrr = orient(part.minimum_rotated_rectangle, sign=1.0)
    mc = list(mrr.exterior.coords)[:-1]
    if len(mc) < 4:
        return
    cx, cy = mrr.centroid.x, mrr.centroid.y
    e0x, e0y = mc[1][0] - mc[0][0], mc[1][1] - mc[0][1]
    e1x, e1y = mc[2][0] - mc[1][0], mc[2][1] - mc[1][1]
    lw, ld = hypot(e0x, e0y), hypot(e1x, e1y)
    yaw = math.atan2(e0y, e0x)
    if lw < ld:
        lw, ld = ld, lw
        yaw = math.atan2(e1y, e1x)
    hx, hy = 0.5 * lw + 0.45, 0.5 * ld + 0.45
    rx = max(0.3, hx - hy * 0.78)
    rh = min(3.4, max(2.1, hy * 0.42))
    rsc = scope.child((cx, cy, z0), yaw)
    verts = [(-hx, -hy, 0.0), (hx, -hy, 0.0), (hx, hy, 0.0), (-hx, hy, 0.0), (-rx, 0.0, rh), (rx, 0.0, rh)]
    rsc.mesh(verts, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], roof_mat)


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
    is_red_hip = style == "red_hipped_6f"

    if style == "cbd_glass_silver":
        wall_m, trim_m, gls_bank = p["cbd_alu"], p["cbd_alu"], p["glass_silver"]
    elif style == "cbd_glass_dark":
        wall_m, trim_m, gls_bank = p["cbd_charcoal"], p["cbd_alu"], p["glass_dark"]
    elif style in ("office_stone_glass", "mall_warm_stone"):
        wall_m, trim_m, gls_bank = p["stone_warm"], p["stone_tan"], p["glass_silver"]
    elif style == "soho_white_grid":
        wall_m, trim_m, gls_bank = p["soho_white"], p["soho_white"], p["glass_dark"]
    elif is_red_hip:
        wall_m, trim_m, gls_bank = p["res_cream"], p["soho_white"], p["glass_apt"]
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
        simp = part.simplify(0.32, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon):
            simp = part

        if is_curtain:
            core_p = simp.buffer(-0.44, join_style=2)
            if not core_p.is_empty:
                scope.extrude_shapely(core_p, 0.15, h - 0.30, wall_mat=blinds_list[rng.randrange(len(blinds_list))], top_mat=p["roof_dark"])
            scope.extrude_shapely(simp, 0.0, 0.85, wall_mat=p["plinth_stone"], top_mat=None)
            scope.extrude_shapely(simp, 0.85, h - 0.40, wall_mat=gls_bank[rng.randrange(len(gls_bank))], top_mat=p["roof_dark"])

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
            mull_pitch = 3.5 if detailed else 5.8
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = hypot(x1 - x0, y1 - y0)
                if el < 5.2:
                    continue
                nx, ny = (y1 - y0) / el, -(x1 - x0) / el
                eyaw = math.atan2(y1 - y0, x1 - x0)
                nm_cnt = max(2, int(round(el / mull_pitch)))
                for km in range(nm_cnt + 1):
                    t = km / nm_cnt
                    scope.box((x0 + (x1 - x0) * t + 0.08 * nx, y0 + (y1 - y0) * t + 0.08 * ny, 0.5 * h), (0.16, 0.18, h), trim_m, local_yaw=eyaw)
        else:
            plinth_h = min(3.6, h * 0.20)
            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plinth_stone"] if not is_mall else trim_m, top_mat=None)
            scope.extrude_shapely(simp, plinth_h, h, wall_mat=wall_m, top_mat=p["roof_dark"])
            trim_ring = simp.buffer(0.08, join_style=2)
            fl_h = 3.10 if not is_mall else 4.6
            step_fl = 2 if detailed else 4
            zf = plinth_h + fl_h * step_fl
            while zf < h - 1.1:
                scope.extrude_shapely(trim_ring, zf - 0.10, zf + 0.10, wall_mat=trim_m, top_mat=None)
                zf += fl_h * step_fl
            scope.extrude_shapely(trim_ring, h - 0.36, h + 0.18, wall_mat=trim_m, top_mat=trim_m)
            if is_red_hip:
                _add_hipped_red_roof(scope, simp, h + 0.16, p["roof_red_tile"])

            coords = list(simp.exterior.coords)
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = hypot(x1 - x0, y1 - y0)
                if el < 4.5:
                    continue
                ux, uy = (x1 - x0) / el, (y1 - y0) / el
                nx, ny = uy, -ux
                nb = max(1, int(round((el - 1.2) / 3.9)))
                win_w = min(2.1, (el - 1.0) / nb * 0.56)
                for kb in range(nb):
                    tc = (kb + 0.5) / nb
                    cx_w = x0 + (x1 - x0) * tc + 0.05 * nx
                    cy_w = y0 + (y1 - y0) * tc + 0.05 * ny
                    ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                    bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                    gm = gls_bank[(kb + i) % len(gls_bank)]
                    if h <= 78.0:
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
    if len(mc) >= 4 and h >= 28.0 and not is_red_hip:
        e0x, e0y = mc[1][0] - mc[0][0], mc[1][1] - mc[0][1]
        e1x, e1y = mc[2][0] - mc[1][0], mc[2][1] - mc[1][1]
        lw, ld = hypot(e0x, e0y), hypot(e1x, e1y)
        yaw = math.atan2(e0y, e0x)
        if lw < ld:
            lw, ld = ld, lw
            yaw = math.atan2(e1y, e1x)
        scope.box((c.x, c.y, h + 1.35), (min(13.5, lw * 0.36), min(9.5, ld * 0.36), 2.7), p["cbd_charcoal"] if is_curtain else trim_m, local_yaw=yaw)
        if detailed and nm and len(nm) <= 9 and any(k in nm for k in ("大厦", "中心", "广场", "酒店", "SOHO", "国际")):
            scope.child((c.x, c.y, h - 2.2), yaw).text_3d(nm.split("(")[0].strip(), (0.0, -0.5 * ld - 0.18, 0.0), min(2.1, max(1.2, h * 0.024)), p["sign_gold"], max_width=lw * 0.72, depth=0.10)
