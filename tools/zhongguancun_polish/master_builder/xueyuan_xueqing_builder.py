"""Unified `1.1 x 2.3 km` Xueyuan Rd — Qinghua East Rd — Xueqing Rd University & Commercial DistrictIR Builder
(`xueyuan-xueqing-master`, `bounds_xy_m: [-9850.0, 8950.0, -8750.0, 11250.0]`, target revision: `rev_02_polish`).

Covers all 7 `xueyuan` views (`WDK_02_axis`, `WDK_02_facade`, `WDK_02_bonus`, `A06_F/R`, `A06_QH_F/R`)
AND all 4 `xueqing` views (`QH_01_axis`, `QH_01_facade`, `A07_F/R`) with 1:1 streetview fidelity:
  - Hero X1: Qinghua East Rd & Beijing Forestry University (`北京林业大学 · 学研大厦` `w329967739`, 16F 62.5m warm
             limestone & vertical-fin academic tower with central 12F recessed glass atrium & 5-tier 3D stepped
             corbelled stone coffered crown, set back behind red-brick-pier & wrought-iron campus walls, evergreen
             hedges, university gate signage & dense mature winter sophora trees; Sinopec station on west; CUMTB
             north campus brick/iron walls, winter trees & `艺海大厦` on south).
  - Hero X2: Xueyuan Rd & China University of Mining & Technology Beijing East Gate (`中国矿业大学(北京)东门` 32m
             sweeping silver-aluminum rainbow arch gate with 3D red `中国矿业大学` crest characters, suspended red
             lanterns, glazed security pavilion with circular CUMTB emblem, white peaked canopy tent, twin 9-globe
             ceremonial post lamps, 4F silver-grey gymnasium hall & hazard-striped brick/stone wall, 9F `科技楼`
             `w245754401`, set-back 4F historic brick `民族楼` `w245754515` with Chinese double-eave terracotta roof,
             east-side 5F classical teaching building `w595098596`, pedestrian overpass, bus shelter & green-panel
             tree dividers).
  - Hero X3: Xueqing Rd, Shibanfang South Rd & Shengxi 8 Shopping Center (`圣熙8号购物中心` `w167320566`, warm
             cream travertine & terracotta stone/glass commercial mall with full-width rooftop open silver-steel
             lattice billboard frame `圣熙8号购物中心` / `美食娱乐街`, west LED video screen, central coral-pink
             illuminated `圣熙8号` commercial billboard, 1F 3D retail tenant storefronts, forecourt winter trees &
             parked e-bikes, white Beijing arch guardrails, east 4F European-classical sandstone pilaster building
             `w167321095`, and Xueqing Rd spring-green canopy trees & north 22F high-rise tower).
"""

from __future__ import annotations

import json
import math
from math import cos, hypot, pi, radians, sin, tau
from pathlib import Path
from random import Random
import shutil
import sqlite3
from types import SimpleNamespace
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.affinity import rotate as shp_rotate
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, summer_sophora, winter_street_tree
from beijing_assets.traffic import cycle as shared_cycle, pedestrian as street_pedestrian
from ir_model import DistrictIR

from .bev_plan import (
    OSM_SQLITE,
    REV_DIR,
    REV_SUBDIR,
    ROAD_HALF_WIDTH,
    XUEYUAN_XUEQING_BOUNDS,
    infer_osm_building_spec,
)
from .landmarks_zgc import (
    _extrude_curtain_polygon_tower,
    _load_osm_polygons,
    _pane,
    _storefront_strip,
    make_zgc_landmark_palette,
)
from .viaducts_and_streets import (
    _beijing_arch_guardrail,
    _blue_gantry_sign,
    _bus_shelter,
    _cam_clear,
    _clip_segment_from_cameras,
    _extrude_fenestrated_building,
    _load_street_camera_xy,
    _street_lamp,
    _traffic_signal_gantry,
    make_street_and_fabric_palette,
)

REPO_ROOT = Path(__file__).resolve().parents[3]

XX_HERO_SKIP_OSM_IDS = {
    "w329967739",  # 北京林业大学 学研大厦
    "w142602766",  # 清华东路 中国石化加油站
    "w256450966",  # 清华东路北侧6层教学家属楼
    "w167354537",  # 清华东路南侧 艺海大厦
    "w245754401",  # 中国矿业大学 科技楼
    "w245754515",  # 中国矿业大学 民族楼
    "w595098596",  # 学院路东侧高校教学楼
    "w167320566",  # 圣熙8号购物中心 / 新辰里
    "w167320565",  # 圣熙8号北翼 / 学院8号
    "w167321095",  # 圣熙8号东侧欧式古典商业楼
}


def make_xx_custom_materials(ir: Any) -> SimpleNamespace:
    def m(name: str, col: str, kind: str = "plain", rough: float = 0.56, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.2) -> int:
        return ir.mat(name, col, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    return SimpleNamespace(
        bjfu_limestone=m("学院·北林学研大厦暖米莱姆石_stone", "#e2d5bf", "stone", rough=0.50, tile_m=2.0),
        bjfu_pilaster=m("学院·北林学研大厦浅金石材竖肋_stone", "#d4c3a8", "stone", rough=0.52, tile_m=1.8),
        bjfu_gate_granite=m("学院·北林校门深红褐花岗岩_stone", "#683b34", "stone", rough=0.46, tile_m=1.8),
        campus_brick=m("学院·高校围墙红褐清水砖_brick", "#964638", "brick", rough=0.74, tile_m=1.4),
        campus_cap=m("学院·高校围墙米白压顶石_stone", "#ded8cc", "stone", rough=0.58, tile_m=1.6),
        campus_iron=m("学院·高校铁艺透空围栏_alu", "#363d45", "metal", rough=0.40, metal=0.45),
        winter_turf=m("学院·清华东路冬季暖黄草坪带", "#b5a67c", "grass", rough=0.86, tile_m=3.2),
        cumtb_arch_alu=m("学院·矿大东门弧形亮银铝板_alu", "#c8d0d8", "metal", rough=0.28, metal=0.52),
        cumtb_arch_dark=m("学院·矿大东门深灰花岗岩门墩_stone", "#4a4f56", "stone", rough=0.54, tile_m=1.8),
        cumtb_gym_alu=m("学院·矿大体育馆浅银灰金属墙_alu", "#bfc6ce", "metal", rough=0.36, metal=0.35),
        cumtb_taupe=m("学院·矿大科技楼暖灰褐干挂石_stone", "#b4aba0", "stone", rough=0.56, tile_m=2.2),
        cumtb_hist_brick=m("学院·矿大民族楼民国褐红砖_brick", "#8f6252", "brick", rough=0.76, tile_m=1.5),
        cumtb_roof_red=m("学院·矿大民族楼传统红琉璃瓦_roof", "#8e352e", "roof", rough=0.52, tile_m=1.4),
        lantern_red=m("学院·校门大红灯笼绸面", "#d42226", "paint", rough=0.32, emit=0.65),
        tent_canvas=m("学院·校门白色尖顶帐篷布", "#eceae2", "plain", rough=0.68),
        globe_warm=m("学院·九头玉兰灯暖金球罩", "#f6e4b8", "plain", rough=0.22, emit=1.65),
        shengxi_trav=m("学清·圣熙8号暖米洞石外墙_stone", "#e4dac8", "stone", rough=0.52, tile_m=2.2),
        shengxi_stone_b=m("学清·圣熙8号浅驼石材分格_stone", "#d5c4ac", "stone", rough=0.55, tile_m=2.0),
        shengxi_terra=m("学清·圣熙8号赤陶暖砖饰带_stone", "#c26c4c", "stone", rough=0.56, tile_m=1.8),
        shengxi_coral=m("学清·圣熙8号珊瑚粉商业巨幕", "#e58896", "plain", rough=0.30, emit=0.52),
        shengxi_coral_hi=m("学清·圣熙8号暖粉高亮主视觉", "#f0b2bc", "plain", rough=0.28, emit=0.62),
        classical_sand=m("学清·东侧欧式古典砂岩柱廊_stone", "#cbb696", "stone", rough=0.58, tile_m=2.0),
        sinopec_red=m("学院·中国石化标准红罩棚_sign", "#cf2428", "paint", rough=0.30, emit=0.25),
    )


# Exact multi-camera collinear road axes
def _qh_cam_y(x: float) -> float:
    """Qinghua East Rd eastbound camera line (`WDK_02_bonus` -> `A06_QH_R` -> `A06_QH_F`, yaw = +2.14 deg)."""
    return 9883.78 + 0.0373 * (x - (-9775.03))


def _xy_srv_x(y: float) -> float:
    """Xueyuan Rd west service lane camera line (`A06_R` -> `WDK_02` -> `A06_F`, heading = 355.5 deg)."""
    return -9384.73 - 0.0788 * (y - 9390.59)


def _sb_cam_y(x: float) -> float:
    """Shibanfang South Rd eastbound camera line (`A07_R` -> `QH_01_facade` -> `A07_F`, yaw = +3.94 deg)."""
    return 10655.15 + 0.0689 * (x - (-9296.53))


def _xq_cam_x(y: float) -> float:
    """Xueqing Rd northbound camera line (`QH_01_axis`, heading = 359.11 deg)."""
    return -9403.43 - 0.0155 * (y - 10705.66)


def _campus_brick_iron_fence(
    scope: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    xm: SimpleNamespace,
    lm: SimpleNamespace,
    cams: Sequence[Tuple[float, float]],
    *,
    with_hazard_base: bool = False,
) -> None:
    """Builds authentic Beijing university red-brick-pier & dark wrought-iron picket perimeter wall + evergreen hedge."""
    for sa, sb in _clip_segment_from_cameras(p0, p1, cams, clear_r=5.20):
        dx, dy = sb[0] - sa[0], sb[1] - sa[1]
        L = hypot(dx, dy)
        if L < 2.2:
            continue
        yaw = math.atan2(dy, dx)
        cx, cy = 0.5 * (sa[0] + sb[0]), 0.5 * (sa[1] + sb[1])
        # Continuous low brick/stone plinth (`Z = 0.15..0.72m`) + dark wrought-iron rails (`Z = 0.72..2.28m`) + hedge backing
        scope.box((cx, cy, 0.44), (L, 0.36, 0.58), xm.campus_brick, local_yaw=yaw)
        scope.box((cx, cy, 0.75), (L, 0.42, 0.07), xm.campus_cap, local_yaw=yaw)
        scope.box((cx, cy, 2.22), (L, 0.08, 0.06), xm.campus_iron, local_yaw=yaw)
        scope.box((cx, cy, 0.92), (L, 0.08, 0.05), xm.campus_iron, local_yaw=yaw)
        nx, ny = -dy / L, dx / L
        scope.box((cx + nx * 0.55, cy + ny * 0.55, 0.85), (L - 0.3, 0.68, 1.35), lm.hedge_green, local_yaw=yaw)
        if with_hazard_base:
            n_hz = max(4, int(round(L / 0.85)))
            for hi in range(n_hz):
                th = (hi + 0.5) / n_hz
                scope.box((sa[0] + dx * th, sa[1] + dy * th, 0.30), (L / n_hz, 0.40, 0.30), lm.haz_yellow if hi % 2 == 0 else lm.haz_black, local_yaw=yaw)

        n_bays = max(1, int(round(L / 4.2)))
        for bi in range(n_bays + 1):
            t = bi / n_bays
            px, py = sa[0] + dx * t, sa[1] + dy * t
            scope.box((px, py, 1.28), (0.58, 0.58, 2.26), xm.campus_brick, local_yaw=yaw)
            scope.box((px, py, 2.45), (0.68, 0.68, 0.12), xm.campus_cap, local_yaw=yaw)
            if bi < n_bays:
                for pk in range(1, 7):
                    tp = (bi + pk / 7.0) / n_bays
                    scope.box((sa[0] + dx * tp, sa[1] + dy * tp, 1.56), (0.045, 0.045, 1.44), xm.campus_iron, local_yaw=yaw)


def compile_xueyuan_xueqing_plan() -> Dict[str, Any]:
    x0, y0, x1, y1 = XUEYUAN_XUEQING_BOUNDS
    rng = Random("Xueyuan-Xueqing-Master-2026")
    # Small west extension ONLY at Qinghua East Rd (`N in [9830..10060]`) so `WDK_02_bonus` (`E=-9826.6`) has full Sinopec & road context,
    # while staying 100% disjoint from `zhongguancun-master` (`E <= -9850, N <= 9304`)!
    main_box = s.box(x0, y0, x1 + 36.0, y1 + 36.0)
    qh_west_pad = s.box(-9892.0, 9825.0, x0, 10065.0)
    clip_box = main_box.union(qh_west_pad)

    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.osm, f.tags, f.geom
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (-9892.0, x1 + 36.0, y0, y1 + 36.0),
        ).fetchall()

    # Strict arterial + campus setback keepouts so NO generic white boxes EVER sit on the curb!
    qh_line = LineString([(-9895.0, _qh_cam_y(-9895.0)), (-8720.0, _qh_cam_y(-8720.0))])
    xy_line = LineString([(_xy_srv_x(8950.0) + 18.0, 8950.0), (_xy_srv_x(9900.0) + 18.0, 9900.0)])
    xq_line = LineString([(_xq_cam_x(9900.0), 9900.0), (_xq_cam_x(11280.0), 11280.0)])
    sb_line = LineString([(-9405.0, _sb_cam_y(-9405.0) + 8.0), (-8720.0, _sb_cam_y(-8720.0) + 8.0)])

    campus_setback_keepout = s.union_all([
        qh_line.buffer(27.5, cap_style=2, join_style=2),    # Enforces real wide Qinghua East Rd + bike lane + campus tree setback!
        xy_line.buffer(34.5, cap_style=2, join_style=2),    # Enforces real wide Xueyuan Rd + service lanes + campus wall setback!
        xq_line.buffer(26.5, cap_style=2, join_style=2),    # Enforces wide Xueqing Rd setback
        sb_line.buffer(28.0, cap_style=2, join_style=2),    # Enforces Shibanfang South Rd + Shengxi 8 forecourt plaza!
        s.box(-9875.0, 9898.0, -9720.0, 10035.0),           # BJFU `学研大厦` & Sinopec bespoke zone
        s.box(-9588.0, 9348.0, -9392.0, 9562.0),            # CUMTB East Gate, Gymnasium, `科技楼` & `民族楼` bespoke zone
        s.box(-9388.0, 10682.0, -9128.0, 10932.0),          # Shengxi 8 Shopping Center & Classical East Building bespoke zone
    ])

    cams = _load_street_camera_xy()
    cam_disks = s.union_all([Point(cx, cy).buffer(6.5) for cx, cy in cams]) if cams else s.Polygon()

    roads: List[Dict[str, Any]] = []
    road_buffers = []
    buildings: List[Dict[str, Any]] = []

    for kind, sub, osm_id, ts, blob in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        tags = json.loads(ts)
        if kind == "road" and tags.get("tunnel") != "yes":
            hw = ROAD_HALF_WIDTH.get(sub, 4.5)
            inter = g.intersection(clip_box)
            if inter.is_empty:
                continue
            roads.append(
                {
                    "osm": osm_id,
                    "subtype": sub,
                    "name": tags.get("name") or tags.get("name:zh") or "",
                    "half_width_m": hw,
                    "bridge": tags.get("bridge") == "yes",
                    "geom": inter,
                }
            )
            if tags.get("bridge") != "yes":
                road_buffers.append(inter.buffer(hw + 1.5, cap_style=2, join_style=2))
        elif kind == "building":
            if osm_id in XX_HERO_SKIP_OSM_IDS:
                continue
            poly = g.intersection(clip_box).difference(campus_setback_keepout).difference(cam_disks)
            if poly.is_empty or poly.area < 28.0:
                continue
            spec = infer_osm_building_spec(osm_id, sub, tags, poly, rng)
            # Replace any harsh pure-white style in university districts with warm stone/cream/brick campus styles
            if spec["style"] == "soho_white_grid":
                spec["style"] = "office_stone_glass"
            buildings.append(
                {
                    "id": osm_id,
                    "osm": osm_id,
                    "subtype": sub,
                    "poly": poly,
                    "synthetic": False,
                    **spec,
                }
            )

    if road_buffers:
        rk = s.union_all(road_buffers)
        cleaned_bldgs = []
        for b in buildings:
            cp = b["poly"].difference(rk)
            if not cp.is_empty and cp.area >= 28.0:
                b["poly"] = cp
                cleaned_bldgs.append(b)
        buildings = cleaned_bldgs

    hero_boxes = [
        ("北林学研大厦 & 校园围墙", [(-9814, 9903), (-9732, 9903), (-9732, 10030), (-9814, 10030)]),
        ("中国矿业大学东门 & 科技/民族楼", [(-9560, 9355), (-9408, 9355), (-9408, 9558), (-9560, 9558)]),
        ("圣熙8号购物中心 & 欧式商业街", [(-9380, 10708), (-9134, 10708), (-9134, 10926), (-9380, 10926)]),
    ]
    return {
        "bounds_xy_m": XUEYUAN_XUEQING_BOUNDS,
        "clip_box": clip_box,
        "roads": roads,
        "buildings": buildings,
        "hero_boxes": hero_boxes,
    }


# ============================================================================
# HERO X1: QINGHUA EAST RD & BEIJING FORESTRY UNIVERSITY (`北京林业大学 · 学研大厦`)
# ============================================================================

def _build_hero_x1_bjfu_qinghua_east(
    ir: Any,
    lm: SimpleNamespace,
    xm: SimpleNamespace,
    sp: Dict[str, Any],
    osm_polys: Dict[str, Polygon],
    cams: Sequence[Tuple[float, float]],
) -> None:
    sc = ir.batch("xx_hero_x1_bjfu_qinghua_east", category="core")
    qh_yaw = math.atan(0.0373)  # +2.14 deg along Qinghua East Rd

    # 1. BEIJING FORESTRY UNIVERSITY `学研大厦` (`w329967739`, 16F, `Z = 62.5m` — `A06-QH-F`, `A06-QH-R`, `WDK_02_bonus` 1:1!)
    #    Authored directly in the exact South-Elevation local frame `sf = (-9770.85, 9930.55)` (`yaw = qh_yaw`)
    #    so BOTH Left & Right 8-column vertical window grids and pilasters sit crisply proud of the limestone wall (`y = 0.0`)!
    z_top = 62.5
    sf = sc.child((-9770.85, 9930.55, 0.0), qh_yaw)
    # Main South Bar (`u in [-37.6..+37.6]`, `v in [0.18..26.5]`, giving 26cm physical window recess!), East Bar & North Bar
    sf.box((-23.3, 13.34, 0.5 * z_top), (28.6, 26.32, z_top), xm.bjfu_limestone)  # West-South Wing (`u in [-37.6..-9.0]`)
    sf.box((23.3, 13.34, 0.5 * z_top), (28.6, 26.32, z_top), xm.bjfu_limestone)   # East-South Wing (`u in [+9.0..+37.6]`)
    sf.box((0.0, 18.25, 0.5 * z_top), (18.4, 16.5, z_top), xm.bjfu_limestone)     # Central Atrium Backing Spine (`v in [10.0..26.5]`)
    sf.box((0.0, 5.0, 57.5), (18.4, 10.0, 10.0), xm.bjfu_limestone)               # Upper Bridge above Central Glass Atrium (`Z = 52.5..62.5m`)
    sf.box((25.8, 61.25, 0.5 * z_top), (23.6, 69.5, z_top), xm.bjfu_limestone)    # East Wing (`v in [26.5..96.0]`)
    sf.box((-11.8, 83.0, 0.5 * z_top), (51.6, 26.0, z_top), xm.bjfu_limestone)    # North Wing (`v in [70.0..96.0]`)
    # 1F Granite Base Plinth & Top Roof Cornice
    sf.box((-23.3, 13.25, 2.4), (28.9, 26.8, 4.6), lm.granite_light)
    sf.box((23.3, 13.25, 2.4), (28.9, 26.8, 4.6), lm.granite_light)
    sf.box((0.0, 13.25, z_top + 0.25), (76.0, 27.2, 0.75), xm.bjfu_pilaster)
    sf.box((25.8, 61.25, z_top + 0.25), (24.2, 70.2, 0.75), xm.bjfu_pilaster)

    # Left Wing (`u in [-36.5..-9.8]`) & Right Wing (`u in [+9.8..+36.5]`): 8 narrow vertical window bays + projecting limestone fins!
    for sgn_w in (-1.0, 1.0):
        for col in range(8):
            uc = sgn_w * (11.6 + col * 3.35)
            sf.box((uc - 1.55, -0.34, 33.3), (0.62, 0.68, 57.0), xm.bjfu_pilaster)
            for fl in range(15):
                zf = 5.4 + fl * 3.68
                _pane(sf, uc, -0.08, zf, 2.15, 2.48, lm.glass_sapphire)
                sf.box((uc, -0.16, zf - 0.14), (2.25, 0.26, 0.22), xm.bjfu_limestone)
        sf.box((sgn_w * 37.3, -0.34, 33.3), (0.85, 0.72, 57.2), xm.bjfu_pilaster)

    # West Facade (`u = -37.65`, visible in `WDK_02_bonus.png`!) & East Facade (`u = +37.65`, visible in `A06-QH-R.png`!)
    wf_xy = sf.child((-37.65, 13.25, 0.0), -pi * 0.5)
    for col_w in range(5):
        uw = -10.0 + col_w * 5.0
        wf_xy.box((uw - 2.3, -0.26, 33.3), (0.58, 0.52, 57.0), xm.bjfu_pilaster)
        for fl in range(15):
            _pane(wf_xy, uw, -0.08, 5.4 + fl * 3.68, 2.8, 2.45, lm.glass_sapphire)
    ef = sf.child((37.65, 48.0, 0.0), pi * 0.5)
    for col_e in range(18):
        ue = -42.5 + col_e * 4.8
        ef.box((ue - 2.2, -0.26, 33.3), (0.58, 0.52, 57.0), xm.bjfu_pilaster)
        for fl in range(15):
            zf = 5.4 + fl * 3.68
            _pane(ef, ue, -0.08, zf, 2.85, 2.45, lm.glass_sapphire)

    # SIGNATURE CENTRAL RECESSED CURTAIN-WALL ATRIUM (`u in [-9.0..+9.0], Z = 5.0..52.5m`)
    # + 3 Concentric Stepped L-Shaped Stone Portal Ribs + 5-Tier Stepped 3D Corbelled Coffered Stone Crown (`A06-QH-F` & `A06-QH-R`!)
    sf.box((0.0, 4.2, 28.5), (18.2, 0.35, 48.0), lm.blinds[0])
    for fl in range(1, 13):
        sf.box((0.0, 3.3, 5.0 + fl * 3.68), (17.8, 1.6, 0.28), lm.floor_slab)
    _pane(sf, 0.0, 2.45, 5.0, 17.6, 46.8, lm.glass_ice)
    for km in range(-3, 4):
        sf.box((km * 2.5, 2.38, 28.4), (0.12, 0.22, 46.8), lm.alu_bright)
    for fl in range(1, 13):
        sf.box((0.0, 2.38, 5.0 + fl * 3.68), (17.6, 0.20, 0.14), lm.alu_silver)

    # 3 Concentric Stepped L-Shaped Limestone Portal Frames around the Central Atrium (`A06-QH-F.png` top-center!)
    for r_idx, (hw_p, z_top_p, y_proj) in enumerate(((9.2, 54.2, -0.35), (10.5, 56.8, -0.62), (11.8, 59.4, -0.88))):
        for s_side in (-1.0, 1.0):
            sf.box((s_side * hw_p, y_proj, 0.5 * (4.8 + z_top_p)), (0.78, 0.95, z_top_p - 4.8), xm.bjfu_limestone)
        sf.box((0.0, y_proj, z_top_p + 0.35), (2.0 * hw_p + 0.78, 0.95, 0.78), xm.bjfu_limestone)

    # 5-Tier Stepped 3D Corbelled Pyramid of Cream-Stone Coffered Blocks overhanging the upper atrium (`Z = 41.0..53.5m`)!
    for tier in range(6):
        zt_b = 41.5 + tier * 2.15
        n_cubes = tier + 2
        y_corb = 2.10 - tier * 0.44
        for ci in range(n_cubes):
            uc_b = (-0.5 * (n_cubes - 1) + ci) * 2.35
            sf.box((uc_b, y_corb, zt_b), (2.05, 1.45, 1.95), xm.bjfu_limestone if (tier + ci) % 2 == 0 else xm.bjfu_pilaster)

    # 1F Cantilevered Dark-Bronze & Clear-Glass Entrance Canopy + Grand Steps (`Z = 4.95m`, `A06-QH-F.png` base!)
    sf.box((0.0, -2.1, 4.95), (21.5, 5.2, 0.42), lm.uc_bronze)
    sf.box((0.0, -2.1, 4.70), (20.4, 4.6, 0.08), lm.lobby_warm)
    _storefront_strip(
        sf.child((0.0, 0.4, 0.0), 0.0), 20.0, 0.15, 4.5,
        [("学研中心 A座", lm.uc_bronze, lm.sign_white), ("北京林业大学 · 学研大厦", xm.bjfu_gate_granite, lm.sign_gold), ("学研中心 B座", lm.uc_bronze, lm.sign_white)],
        lm,
    )

    # 2. BJFU RED-BRICK & WROUGHT-IRON PERIMETER WALL, UNIVERSITY GATE WALL & CAMPUS TREES (`N ≈ _qh_cam_y(E) + 18.2m`)
    _campus_brick_iron_fence(sc, (-9832.0, _qh_cam_y(-9832.0) + 18.2), (-9776.0, _qh_cam_y(-9776.0) + 18.2), xm, lm, cams)
    _campus_brick_iron_fence(sc, (-9752.0, _qh_cam_y(-9752.0) + 18.2), (-9560.0, _qh_cam_y(-9560.0) + 18.2), xm, lm, cams)
    # Dark Reddish-Brown Granite BJFU Gate Ceremonial Wall + Glazed Gatehouse (`E in [-9776..-9752]`, `A06-QH-F` & `A06-QH-R`!)
    gw = sc.child((-9779.5, _qh_cam_y(-9779.5) + 18.0, 0.15), qh_yaw)
    gw.box((0.0, 0.0, 1.35), (10.5, 0.85, 2.55), xm.bjfu_gate_granite)
    gw.box((0.0, 0.0, 2.70), (10.9, 1.02, 0.16), xm.campus_cap)
    gw.text_3d("北京林业大学", (0.2, -0.46, 1.48), 0.72, lm.sign_gold, max_width=8.8, depth=0.05)
    # Gatehouse booth & blue campus direction sign (`A06-QH-F.png` center-right!)
    gh = sc.child((-9750.5, _qh_cam_y(-9750.5) + 18.4, 0.15), qh_yaw)
    gh.box((0.0, 0.0, 1.55), (3.8, 3.0, 2.95), xm.bjfu_limestone)
    gh.box((0.0, 0.0, 3.12), (4.4, 3.6, 0.24), xm.bjfu_gate_granite)
    _pane(gh, 0.0, -1.52, 0.85, 3.0, 1.75, lm.glass_shop)
    ds_qh = sc.child((-9736.5, _qh_cam_y(-9736.5) + 13.8, 0.15), qh_yaw)
    ds_qh.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.65), 0.06, lm.alu_silver, segments=8)
    ds_qh.box((0.0, 0.0, 2.35), (1.65, 0.10, 0.46), lm.traffic_blue)
    ds_qh.text_3d("北京林业大学", (0.0, -0.08, 2.35), 0.22, lm.sign_white, max_width=1.45, depth=0.02)

    # 3. WEST SINOPEC GAS STATION (`中国石化` `w142602766`, `A06-QH-F.png` far left!) & EAST 6F FACULTY BUILDING (`w256450966`, `A06-QH-R.png` center!)
    sp_st = sc.child((-9851.5, _qh_cam_y(-9851.5) + 23.0, 0.15), qh_yaw)
    sp_st.box((0.0, 0.0, 5.75), (26.0, 14.5, 1.15), xm.sinopec_red)
    sp_st.box((0.0, 0.0, 5.12), (25.4, 13.9, 0.12), lm.stone_white)
    sp_st.text_3d("中国石化 SINOPEC", (0.0, -7.32, 5.75), 0.68, lm.sign_white, max_width=18.0, depth=0.05)
    for cx_p in (-9.5, -3.2, 3.2, 9.5):
        sp_st.cylinder((cx_p, -4.5, 0.0), (cx_p, -4.5, 5.15), 0.34, lm.stone_white, segments=12)
        sp_st.box((cx_p, -4.5, 1.15), (1.15, 0.72, 2.10), xm.sinopec_red)

    fac_b = sbox(-9698.0, 9915.0, -9626.5, 9928.5)
    sc.extrude_shapely(fac_b, 0.15, 20.5, wall_mat=lm.res_cream, top_mat=xm.cumtb_roof_red)
    fac_sf = sc.child((-9662.2, 9914.9, 0.0), 0.0)
    for fl in range(6):
        for col_f in range(12):
            _pane(fac_sf, -31.0 + col_f * 5.6, 0.0, 1.2 + fl * 3.15, 2.4, 1.65, lm.glass_slate)

    # 4. SOUTH SIDE OF QINGHUA EAST RD (`中国矿业大学(北京)` North Campus Fence, Trees & `艺海大厦` `w167354537` — `WDK_02_bonus` & `A06-QH-R` right!)
    _campus_brick_iron_fence(sc, (-9882.0, _qh_cam_y(-9882.0) - 17.5), (-9560.0, _qh_cam_y(-9560.0) - 17.5), xm, lm, cams)
    yh_poly = osm_polys.get("w167354537") or sbox(-9718.0, 9788.0, -9595.0, 9842.0)
    _extrude_curtain_polygon_tower(sc, yh_poly, 0.15, 56.0, lm.glass_sapphire, xm.bjfu_limestone, lm.steel_dark, lm, floor_h=3.75, mull_pitch=3.2, seed=605)
    cumtb_n_hall = sbox(-9838.0, 9818.0, -9742.0, 9848.0)
    sc.extrude_shapely(cumtb_n_hall, 0.15, 21.5, wall_mat=xm.campus_brick, top_mat=lm.roof_dark)

    # Dense Mature Winter Campus & Median Sophora Trees along Qinghua East Rd (`A06-QH-F`, `A06-QH-R`, `WDK_02_bonus`!)
    cyc_pal = sp["cycle_pal"]
    for idx_q, qx in enumerate(range(-9875, -9545, 13)):
        qy = _qh_cam_y(float(qx))
        # North grassy winter-turf median strip + mature winter sophora street trees (`>= 5.8m` north of camera line!)
        if idx_q % 2 == 0 and _cam_clear(float(qx), qy + 6.05, cams, 5.4):
            sc.box((float(qx), qy + 6.05, 0.10), (24.5, 1.85, 0.20), xm.winter_turf, local_yaw=qh_yaw)
            sc.box((float(qx), qy + 6.05, 0.08), (24.8, 2.05, 0.16), sp["curb_granite"], local_yaw=qh_yaw)
        if _cam_clear(float(qx), qy + 6.05, cams, 5.5):
            winter_street_tree(sc.child((float(qx), qy + 6.05, 0.18)), Random(8100 + idx_q), sp["bark"], sp["twig"], scale=1.08, fine_branches=(-9835 <= qx <= -9690), lime=sp["bark_white"])
        # North BJFU campus setback grove (`N ≈ qy + 21.5m`)
        if not (-9774 <= qx <= -9754) and _cam_clear(float(qx), qy + 21.2, cams, 5.5):
            winter_street_tree(sc.child((float(qx), qy + 21.2, 0.18)), Random(8200 + idx_q), sp["bark"], sp["twig"], scale=1.12, fine_branches=(-9820 <= qx <= -9710))
        # South hedge divider + mature winter sophoras (`WDK_02_bonus.png` & `A06-QH-R.png` right!)
        if idx_q % 2 == 0 and _cam_clear(float(qx), qy - 6.8, cams, 5.5):
            sc.box((float(qx), qy - 6.8, 0.44), (24.5, 1.75, 0.78), sp["hedge_dark"], local_yaw=qh_yaw)
        if _cam_clear(float(qx), qy - 7.0, cams, 5.5):
            winter_street_tree(sc.child((float(qx), qy - 7.0, 0.18)), Random(8300 + idx_q), sp["bark"], sp["twig"], scale=1.14, fine_branches=(-9840 <= qx <= -9680), lime=sp["bark_white"])
        if _cam_clear(float(qx), qy - 20.5, cams, 5.5):
            winter_street_tree(sc.child((float(qx), qy - 20.5, 0.18)), Random(8350 + idx_q), sp["bark"], sp["twig"], scale=1.10, fine_branches=False)

    # Parked Campus Shared Bikes & E-Scooters outside BJFU Gate (`A06-QH-F` & `A06-QH-R`!)
    for bi_q, bx_q in enumerate(np.arange(-9792.0, -9777.0, 1.35)):
        by_q = _qh_cam_y(float(bx_q)) + 15.8
        shared_cycle(sc.child((float(bx_q), by_q, 0.16), qh_yaw), cyc_pal, cyc_pal["yellow_bike" if bi_q % 2 == 0 else "blue_bike"], electric=(bi_q % 3 == 0))
    _traffic_signal_gantry(sc, -9712.0, _qh_cam_y(-9712.0) - 6.8, -pi * 0.5 + qh_yaw, sp, arm_len=8.4)


# ============================================================================
# HERO X2: XUEYUAN RD & CUMTB EAST GATE (`中国矿业大学(北京)东门`)
# ============================================================================

def _ceremonial_9globe_lamp(scope: Any, x: float, y: float, xm: SimpleNamespace, lm: SimpleNamespace) -> None:
    """Builds CUMTB East Gate's signature tapered white/granite post with 9 golden-white lotus globe lanterns (`WDK_02_facade`!)."""
    lp = scope.child((x, y, 0.15), 0.0)
    lp.box((0.0, 0.0, 0.48), (1.15, 1.15, 0.96), xm.bjfu_pilaster)
    lp.cylinder((0.0, 0.0, 0.96), (0.0, 0.0, 5.45), 0.20, lm.stone_white, segments=10, r2=0.13)
    lp.cylinder((0.0, 0.0, 5.75), (0.0, 0.0, 6.30), 0.28, xm.globe_warm, segments=10)
    for tier_z, rad_g, n_g in ((5.05, 0.88, 4), (5.55, 0.64, 4)):
        for k in range(n_g):
            ang = tau * k / n_g + (0.4 if tier_z > 5.3 else 0.0)
            gx, gy = rad_g * cos(ang), rad_g * sin(ang)
            lp.beam((0.0, 0.0, tier_z - 0.35), (gx, gy, tier_z), 0.05, 0.05, lm.sign_gold)
            lp.cylinder((gx, gy, tier_z - 0.18), (gx, gy, tier_z + 0.22), 0.21, xm.globe_warm, segments=10)


def _build_hero_x2_cumtb_xueyuan_rd(
    ir: Any,
    lm: SimpleNamespace,
    xm: SimpleNamespace,
    sp: Dict[str, Any],
    osm_polys: Dict[str, Polygon],
    cams: Sequence[Tuple[float, float]],
) -> None:
    sc = ir.batch("xx_hero_x2_cumtb_xueyuan_rd", category="core")
    # Xueyuan Rd runs along heading 355.5 deg (`dE/dN = -0.0788`); triangulated across `WDK_02_facade`, `A06-F` & `A06-R`,
    # CUMTB East Gate arch center sits at `(-9407.8, 9413.8)` facing East-Northeast (`-Y` -> `+E`)!
    xy_axis_yaw = math.atan2(1.0, -0.0788)  # ~94.5 deg (North-Northwest road direction)

    gt = sc.child((-9407.8, 9413.8, 0.0), pi * 0.5 + math.atan(0.0788))

    # 1. ICONIC 32m SWEEPING SILVER-ALUMINUM ARCHED UNIVERSITY GATE (`中国矿业大学`, `WDK_02_facade`, `A06-F/R` 1:1!)
    span_g = 32.0
    depth_g = 5.6
    n_aseg = 24
    # Dark-grey granite flanking gatehouse pavilions (`u = ±15.2m`)
    for sgn_u in (-1.0, 1.0):
        gt.box((sgn_u * 14.8, 0.4, 2.05), (4.6, 5.2, 3.80), xm.cumtb_arch_dark)
        gt.box((sgn_u * 14.8, 0.4, 4.02), (4.9, 5.5, 0.18), lm.alu_bright)
        _pane(gt, sgn_u * 14.8, -2.22, 1.05, 2.2, 1.65, lm.glass_shop)

    # Sweeping thick silver-aluminum arch shell (`u in [-16.0..+16.0]`, rising from `Z = 1.2m` at ends to `Z = 10.45m` crown!)
    for i in range(n_aseg):
        t0, t1 = i / n_aseg, (i + 1) / n_aseg
        u0, u1 = -0.5 * span_g + span_g * t0, -0.5 * span_g + span_g * t1
        z0 = 1.35 + 9.15 * sin(pi * t0) ** 0.78
        z1 = 1.35 + 9.15 * sin(pi * t1) ** 0.78
        gt.beam((u0, 0.0, z0), (u1, 0.0, z1), depth_g, 0.72, xm.cumtb_arch_alu)
        gt.beam((u0, -0.5 * depth_g - 0.04, z0 + 0.08), (u1, -0.5 * depth_g - 0.04, z1 + 0.08), 0.16, 0.84, lm.alu_bright)
        # Coffered skylight recesses along arch underside (`WDK_02_facade.png`!)
        if 3 <= i <= n_aseg - 4 and i % 2 == 0:
            gt.box((0.5 * (u0 + u1), 0.0, 0.5 * (z0 + z1) - 0.34), (0.85, 1.85, 0.10), lm.steel_dark)

    # Slender cylindrical silver support columns under the arch
    for uc_p in (-11.2, -5.2, 5.2, 11.2):
        tp = (uc_p + 0.5 * span_g) / span_g
        zp_top = 1.35 + 9.15 * (sin(pi * tp) ** 0.78) - 0.32
        for y_col in (-1.65, 1.65):
            gt.cylinder((uc_p, y_col, 0.15), (uc_p, y_col, zp_top), 0.24, lm.alu_bright, segments=12)

    # 6 Individual Red 3D Calligraphic Characters `中 国 矿 业 大 学` Mounted Along the Arch Crest (`WDK_02_facade.png`!)
    crest_chars = "中国矿业大学"
    for idx_c, ch in enumerate(crest_chars):
        uc_c = -7.8 + idx_c * 3.12
        tc = (uc_c + 0.5 * span_g) / span_g
        zc_c = 1.35 + 9.15 * (sin(pi * tc) ** 0.78) + 1.05
        gt.cylinder((uc_c, -1.85, zc_c - 0.72), (uc_c, -1.85, zc_c - 0.15), 0.04, lm.steel_dark, segments=6)
        gt.text_3d(ch, (uc_c, -1.95, zc_c + 0.22), 1.32, lm.sign_red, max_width=1.6, depth=0.12)

    # 2 Large Festive Red-and-Gold Chinese Lanterns Suspended Under the Arch (`WDK_02_facade.png`, `A06-F/R`!)
    for ul_x in (-5.6, 5.6):
        tl = (ul_x + 0.5 * span_g) / span_g
        zl_top = 1.35 + 9.15 * (sin(pi * tl) ** 0.78) - 0.35
        gt.cylinder((ul_x, -0.8, zl_top - 0.6), (ul_x, -0.8, zl_top), 0.04, lm.sign_gold, segments=6)
        gt.cylinder((ul_x, -0.8, zl_top - 1.55), (ul_x, -0.8, zl_top - 0.55), 0.68, xm.lantern_red, segments=14)
        gt.cylinder((ul_x, -0.8, zl_top - 1.68), (ul_x, -0.8, zl_top - 1.52), 0.36, lm.sign_gold, segments=12)
        gt.cylinder((ul_x, -0.8, zl_top - 2.05), (ul_x, -0.8, zl_top - 1.68), 0.10, lm.sign_gold, segments=8)

    # Central Glazed Security Pavilion (`玻璃门卫亭`) with Circular Maroon/White CUMTB Emblem (`WDK_02_facade.png` center!)
    gt.box((0.0, 2.2, 1.95), (5.8, 3.8, 3.60), lm.glass_atrium)
    gt.box((0.0, 2.2, 3.80), (6.1, 4.1, 0.20), lm.steel_dark)
    for px_g in (-2.8, 0.0, 2.8):
        gt.box((px_g, 0.28, 1.95), (0.14, 0.16, 3.60), lm.steel_dark)
    gt.cylinder((0.0, 0.24, 2.55), (0.0, 0.16, 2.55), 0.78, lm.sign_white, segments=18)
    gt.cylinder((0.0, 0.20, 2.55), (0.0, 0.13, 2.55), 0.64, xm.bjfu_gate_granite, segments=18)
    gt.text_3d("CUMTB", (0.0, 0.10, 2.55), 0.28, lm.sign_white, max_width=1.0, depth=0.03)

    # White Peaked Pyramidal Security Canopy Tent on Right (`u = +8.8m`, `WDK_02_facade.png`!) + White Gate Barriers + Bollards
    tx_c, ty_c = 8.6, 3.4
    for cx_t in (-2.0, 2.0):
        for cy_t in (-2.0, 2.0):
            gt.cylinder((tx_c + cx_t, ty_c + cy_t, 0.15), (tx_c + cx_t, ty_c + cy_t, 2.55), 0.05, lm.alu_bright, segments=6)
    tent_v = [
        (tx_c - 2.2, ty_c - 2.2, 2.55), (tx_c + 2.2, ty_c - 2.2, 2.55),
        (tx_c + 2.2, ty_c + 2.2, 2.55), (tx_c - 2.2, ty_c + 2.2, 2.55),
        (tx_c, ty_c, 4.35),
    ]
    gt.mesh(tent_v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], xm.tent_canvas)
    for ub_g in (-5.5, 5.5):
        gt.beam((ub_g, -1.5, 0.65), (ub_g, -7.2, 0.65), 0.12, 0.82, lm.stone_white)
    for bi_m in range(7):
        gt.cylinder((-9.0 + bi_m * 3.0, -7.8, 0.15), (-9.0 + bi_m * 3.0, -7.8, 0.68), 0.14, xm.bjfu_pilaster, segments=10)
    # Twin 9-Globe Ceremonial Post Lamps flanking CUMTB East Gate (`WDK_02_facade`, `WDK_02_axis`, `A06-R`!)
    _ceremonial_9globe_lamp(gt, -16.8, -4.6, xm, lm)
    _ceremonial_9globe_lamp(gt, 16.8, -4.6, xm, lm)

    # 2. SOUTH 4F SILVER-GREY GYMNASIUM/AUDITORIUM HALL & HAZARD-STRIPED CAMPUS WALL (`WDK_02_facade` left & `A06-R` left!)
    gym_sc = gt.child((-29.5, 4.5, 0.0), 0.0)
    gym_sc.box((0.0, 6.0, 8.4), (23.0, 22.0, 16.5), xm.cumtb_gym_alu)
    gym_sc.box((0.0, -5.05, 8.4), (23.4, 0.25, 16.7), xm.cumtb_gym_alu)
    for gk in range(-4, 5):
        gym_sc.box((gk * 2.5, -5.20, 8.4), (0.12, 0.14, 16.5), lm.steel_dark)
    _pane(gym_sc, 0.0, -5.22, 12.2, 16.5, 2.25, lm.glass_slate)
    # Grey-stone & hazard-striped perimeter wall (`A06-R.png` & `WDK_02_facade.png` left foreground!)
    _campus_brick_iron_fence(
        sc,
        (_xy_srv_x(9335.0) - 11.2, 9335.0),
        (_xy_srv_x(9396.0) - 11.2, 9396.0),
        xm, lm, cams, with_hazard_base=True,
    )
    _campus_brick_iron_fence(
        sc,
        (_xy_srv_x(9431.0) - 11.2, 9431.0),
        (_xy_srv_x(9855.0) - 11.2, 9855.0),
        xm, lm, cams, with_hazard_base=False,
    )

    # 3. NORTH 9F `科技楼` (`w245754401`, `Z = 34.8m` — `WDK_02_axis` upper-left & `A06-R` center!)
    kj_poly = osm_polys.get("w245754401") or sbox(-9436.0, 9452.5, -9414.5, 9558.0)
    sc.extrude_shapely(kj_poly, 0.15, 34.8, wall_mat=xm.cumtb_taupe, top_mat=lm.roof_dark)
    _extrude_curtain_polygon_tower(sc, kj_poly.buffer(-0.25, join_style=2), 3.8, 33.8, lm.glass_ice, xm.cumtb_taupe, lm.steel_dark, lm, floor_h=3.65, mull_pitch=3.6, seed=612)
    # Architectural stepped South-East corner frame tower (`WDK_02_axis.png` top-left!)
    sc.box((-9416.5, 9455.0, 18.4), (5.5, 6.2, 36.5), xm.cumtb_taupe)
    for fl in range(8):
        _pane(sc.child((-9416.5, 9451.8, 0.0), 0.0), 0.0, 0.0, 4.2 + fl * 3.7, 3.6, 2.5, lm.glass_ice)

    # 4. HISTORIC 4F BRICK `民族楼` WITH CHINESE DOUBLE-EAVE TERRACOTTA HIP-AND-GABLE ROOF (`w245754515`, `WDK_02_facade` & `A06-F`!)
    mz_poly = osm_polys.get("w245754515") or sbox(-9535.0, 9421.0, -9436.0, 9468.0)
    sc.extrude_shapely(mz_poly, 0.15, 15.8, wall_mat=xm.cumtb_hist_brick, top_mat=lm.roof_dark)
    sc.extrude_shapely(mz_poly.buffer(0.25, join_style=2), 15.4, 16.1, wall_mat=xm.campus_cap, top_mat=xm.campus_cap)
    mz_ef = sc.child((-9435.0, 9438.0, 0.0), pi * 0.5)
    for fl in range(4):
        for col_m in range(7):
            _pane(mz_ef, -12.0 + col_m * 4.0, -0.05, 1.4 + fl * 3.55, 2.0, 2.1, lm.glass_slate)
    # Traditional Chinese Double-Eave Terracotta Pavilion Crown (`重檐歇山顶`, `Z = 16.0..22.8m`, `A06-F.png` upper-right!)
    px_m, py_m = -9452.0, 9444.0
    sc.box((px_m, py_m, 17.8), (16.0, 14.0, 3.6), xm.cumtb_hist_brick)
    for ez, ew, ed, eh in ((18.6, 20.5, 18.0, 2.1), (20.8, 15.5, 13.5, 2.6)):
        hx_r, hy_r = 0.5 * ew, 0.5 * ed
        rv = [
            (px_m - hx_r, py_m - hy_r, ez), (px_m + hx_r, py_m - hy_r, ez),
            (px_m + hx_r, py_m + hy_r, ez), (px_m - hx_r, py_m + hy_r, ez),
            (px_m - 3.5, py_m, ez + eh), (px_m + 3.5, py_m, ez + eh),
        ]
        sc.mesh(rv, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], xm.cumtb_roof_red)

    # 5. EAST SIDE OF XUEYUAN RD: 5F CLASSICAL TEACHING HALL (`w595098596`) + DISTANT 18F CREAM TOWERS + PEDESTRIAN OVERPASS (`WDK_02_axis`!)
    eh_poly = osm_polys.get("w595098596") or sbox(-9338.0, 9446.0, -9280.0, 9568.0)
    sc.extrude_shapely(eh_poly, 0.15, 19.6, wall_mat=lm.stone_white, top_mat=lm.roof_dark)
    eh_wf = sc.child((-9339.2, 9506.0, 0.0), -pi * 0.5 + math.atan(0.0788))
    for col_h in range(18):
        uh = -51.0 + col_h * 6.0
        eh_wf.box((uh - 2.8, -0.22, 9.8), (0.55, 0.45, 19.2), xm.campus_cap)
        for fl in range(4):
            _pane(eh_wf, uh, -0.05, 2.0 + fl * 4.2, 3.4, 2.6, lm.glass_slate)
    for tx_hi, ty_hi, h_hi in ((-9362.0, 9695.0, 58.0), (-9322.0, 9715.0, 54.0)):
        tw_p = sbox(tx_hi - 16.0, ty_hi - 14.0, tx_hi + 16.0, ty_hi + 14.0)
        sc.extrude_shapely(tw_p, 0.15, h_hi, wall_mat=lm.res_cream, top_mat=lm.roof_dark)
    # Xueyuan Rd North Pedestrian Overpass (`N = 9625.0`, visible in `WDK_02_axis.png` vanishing point!)
    xc_op = _xy_srv_x(9625.0) + 19.0
    sc.box((xc_op, 9625.0, 5.85), (52.0, 3.8, 1.15), lm.alu_silver, local_yaw=math.atan(-0.0788))
    sc.box((xc_op, 9625.0, 6.85), (52.0, 3.9, 0.95), lm.glass_station, local_yaw=math.atan(-0.0788))

    # 6. XUEYUAN RD GREEN-PANEL & BOXWOOD DIVIDERS, `中国矿业大学` BUS SHELTER & MATURE WINTER SOPHORA TREES (`WDK_02_axis`, `A06-F/R`!)
    _bus_shelter(sc, _xy_srv_x(9448.5) + 5.55, 9448.5, xy_axis_yaw, "中国矿业大学", sp, length=15.0)
    for idx_y, ny in enumerate(range(9020, 9865, 15)):
        xw_srv = _xy_srv_x(float(ny))
        for off_d in (5.65, 34.5):
            xd = xw_srv + off_d
            if _cam_clear(xd, float(ny), cams, 5.35):
                # Alternating mint-green bike screen + clipped dark-green boxwood shrub + tall winter sophora tree!
                sc.box((xd, float(ny) + 4.2, 0.48), (0.38, 4.6, 0.72), sp["screen_mint"], local_yaw=-math.atan(0.0788))
                sc.cylinder((xd, float(ny) - 2.2, 0.15), (xd, float(ny) - 2.2, 0.95), 0.72, sp["hedge_dark"], segments=10)
                winter_street_tree(
                    sc.child((xd, float(ny), 0.16)),
                    Random(8500 + idx_y * 2 + int(off_d > 10)),
                    sp["bark"], sp["twig"],
                    scale=1.18,
                    fine_branches=(9330 <= ny <= 9560 and off_d < 15.0),
                )
        # West campus sidewalk winter trees (`E = xw_srv - 6.2m`, skipping directly in front of CUMTB arch!)
        if not (9394 <= ny <= 9424) and _cam_clear(xw_srv - 6.1, float(ny), cams, 5.4):
            winter_street_tree(
                sc.child((xw_srv - 6.1, float(ny), 0.16)),
                Random(8700 + idx_y),
                sp["bark"], sp["twig"],
                scale=1.10,
                fine_branches=(9340 <= ny <= 9520),
            )
        if idx_y % 2 == 0 and _cam_clear(xw_srv + 5.7, float(ny) + 7.0, cams, 5.1):
            _street_lamp(sc, xw_srv + 5.7, float(ny) + 7.0, xy_axis_yaw, sp, double_arm=True, h=11.0)


# ============================================================================
# HERO X3: SHENGXI 8 SHOPPING CENTER (`圣熙8号购物中心`) & XUEQING RD
# ============================================================================

def _build_hero_x3_shengxi8_xueqing_rd(
    ir: Any,
    lm: SimpleNamespace,
    xm: SimpleNamespace,
    sp: Dict[str, Any],
    osm_polys: Dict[str, Polygon],
    cams: Sequence[Tuple[float, float]],
) -> None:
    sc = ir.batch("xx_hero_x3_shengxi8_xueqing_rd", category="core")
    sb_yaw = math.atan(0.0689)  # +3.94 deg along Shibanfang South Rd (`QH_01_facade`, `A07-F/R`)

    # 1. SHENGXI 8 SHOPPING CENTER (`圣熙8号购物中心` `w167320566`, `E in [-9378..-9192], N in [10709..10808]`, `Z = 19.6m` + `3.6m` lattice crown)
    sx_poly = Polygon([
        (-9378.0, 10707.5), (-9192.0, 10720.3), (-9195.5, 10808.0), (-9380.0, 10802.0),
    ])
    sc.extrude_shapely(sx_poly, 0.15, 19.6, wall_mat=xm.shengxi_trav, top_mat=lm.roof_dark)
    # North Wing (`学院8号 / 圣熙8号北区` `w167320565`)
    sx_north = osm_polys.get("w167320565") or sbox(-9376.0, 10845.0, -9188.0, 10926.0)
    sc.extrude_shapely(sx_north, 0.15, 20.5, wall_mat=xm.shengxi_trav, top_mat=lm.roof_dark)

    # South Primary Commercial Elevation (`186m` wide along Shibanfang South Rd, facing `-Y` South in `sf`!)
    sf = sc.child((-9285.0, 10713.9, 0.0), sb_yaw)
    # Panelized Travertine & Warm Terracotta Stone Facade Vertical Pilaster Seams & Cornice Band
    sf.box((0.0, -0.22, 19.2), (186.4, 0.55, 0.85), xm.shengxi_stone_b)
    sf.box((0.0, -0.18, 5.35), (186.4, 0.45, 0.55), xm.shengxi_terra)
    for k_seam in range(-11, 12):
        sf.box((k_seam * 8.1, -0.15, 12.3), (0.24, 0.36, 13.8), xm.shengxi_stone_b)

    # Continuous Rooftop Open Silver-Steel Lattice Sign Crown (`Z = 19.6..23.2m`, `QH_01_facade`, `A07-F/R` 1:1!)
    for z_bar in (19.8, 21.4, 23.1):
        sf.box((0.0, -0.35, z_bar), (186.0, 0.18, 0.16), lm.alu_silver)
    for k_st in range(-36, 37):
        ux = k_st * 2.55
        sf.box((ux, -0.35, 21.45), (0.12, 0.18, 3.45), lm.alu_silver)
        if k_st < 36 and k_st % 2 == 0:
            sf.beam((ux, -0.35, 19.8), (ux + 2.55, -0.35, 23.1), 0.08, 0.08, lm.alu_mid)
    # Iconic 3D Rooftop Signage (`圣熙8号购物中心` on West-Left, `兴涛美食娱乐街` on East-Right!)
    sf.text_3d("圣熙8号购物中心", (-56.0, -0.52, 21.45), 2.35, lm.steel_dark, max_width=42.0, depth=0.18)
    sf.text_3d("圣熙 · 美食娱乐街", (58.0, -0.52, 21.45), 2.15, lm.steel_dark, max_width=36.0, depth=0.16)

    # West Wing Large Dark-Framed Outdoor LED Screen (`u = -62.0m, Z = 8.4..16.2m`) + Red `圣熙8号` Emblem Above (`QH_01_facade` left!)
    sf.box((-62.0, -0.32, 12.1), (18.5, 0.42, 7.8), lm.steel_dark)
    sf.box((-62.0, -0.55, 12.1), (17.2, 0.08, 6.9), lm.uc_bronze)
    sf.text_3d("圣熙8号  SHENGXI No.8", (-62.0, -0.38, 17.4), 1.25, xm.shengxi_terra, max_width=18.0, depth=0.10)

    # Central Recessed Travertine Portal & Large Festive Coral-Pink Illuminated Billboard (`u = -2.0m`, `QH_01_facade`, `A07-F/R`!)
    sf.box((-2.0, -0.38, 12.4), (36.0, 0.65, 14.2), xm.shengxi_stone_b)
    sf.box((-2.0, -0.76, 11.8), (28.5, 0.22, 9.4), xm.shengxi_coral)
    sf.box((-2.0, -0.90, 11.8), (15.0, 0.06, 7.8), xm.shengxi_coral_hi)
    sf.text_3d("圣熙8号 · 潮流购物中心", (-2.0, -0.98, 12.6), 1.65, lm.sign_red, max_width=24.0, depth=0.10)
    sf.text_3d("SHENGXI 8 SHOPPING CENTER", (-2.0, -0.98, 9.8), 0.78, lm.sign_white, max_width=22.0, depth=0.05)

    # Continuous 1F 3D Glazed Retail Tenant Storefronts across full `176m` Shengxi 8 South Frontage!
    _storefront_strip(
        sf.child((-60.0, 0.0, 0.0), 0.0), 54.0, 0.15, 4.9,
        [("圣熙8号西门", xm.shengxi_terra, lm.sign_white), ("OPPO 官方体验店", lm.kemao_green, lm.sign_white),
         ("HONOR 荣耀授权店", lm.steel_dark, lm.sign_white), ("周大福珠宝", lm.sign_red, lm.sign_gold),
         ("瑞幸咖啡 luckin", lm.sign_navy, lm.sign_white)],
        lm,
    )
    _storefront_strip(
        sf.child((-2.0, 0.0, 0.0), 0.0), 56.0, 0.15, 4.9,
        [("好利来 Holiland", lm.traffic_blue, lm.sign_white), ("圣熙8号主入口", lm.sign_red, lm.sign_gold),
         ("HUAWEI 华为智能生活馆", lm.steel_dark, lm.sign_white), ("喜茶 HEYTEA", lm.stone_white, lm.steel_dark),
         ("霸王茶姬 CHAGEE", lm.sign_red, lm.sign_white)],
        lm,
    )
    _storefront_strip(
        sf.child((56.0, 0.0, 0.0), 0.0), 54.0, 0.15, 4.9,
        [("肯德基 KFC", lm.sign_red, lm.sign_white), ("星巴克咖啡", lm.uc_bronze, lm.sign_gold),
         ("海底捞火锅", lm.sign_red, lm.sign_gold), ("必胜客欢乐餐厅", xm.shengxi_terra, lm.sign_white),
         ("屈臣氏 Watsons", lm.kemao_green, lm.sign_white)],
        lm,
    )

    # West Xueqing Rd Facade (`E ≈ -9379, N in [10710..10924]`, `QH_01_axis.png` right!)
    wf = sc.child((-9379.2, 10758.0, 0.0), -pi * 0.5)
    for kb in range(6):
        uw = -38.0 + kb * 15.0
        _pane(wf, uw, -0.10, 5.5, 9.5, 11.5, lm.glass_cyan if kb % 2 == 0 else xm.shengxi_coral)
    _storefront_strip(
        wf, 84.0, 0.15, 4.8,
        [("圣熙8号学清路入口", xm.shengxi_terra, lm.sign_white), ("麦当劳得来速", lm.sign_red, lm.sign_gold),
         ("UNIQLO 优衣库", lm.sign_red, lm.sign_white), ("巴黎贝甜", lm.sign_navy, lm.sign_white),
         ("小米之家 Xiaomi", lm.bhg_orange, lm.sign_white), ("星巴克臻选", lm.uc_bronze, lm.sign_gold)],
        lm,
    )

    # 2. EAST 4F EUROPEAN-CLASSICAL SANDSTONE PILASTER BUILDING (`w167321095`) + NE 18F TERRACOTTA HIGH-RISE (`A07-R.png` right!)
    cl_poly = osm_polys.get("w167321095") or sbox(-9178.0, 10720.0, -9134.0, 10815.0)
    sc.extrude_shapely(cl_poly, 0.15, 18.2, wall_mat=xm.classical_sand, top_mat=lm.roof_dark)
    sc.extrude_shapely(cl_poly.buffer(0.45, join_style=2), 17.2, 18.5, wall_mat=xm.bjfu_pilaster, top_mat=xm.classical_sand)
    cl_wf = sc.child((-9178.2, 10762.0, 0.0), -pi * 0.5)
    for kp in range(9):
        up = -36.0 + kp * 9.0
        cl_wf.cylinder((up, -0.35, 0.5), (up, -0.35, 17.2), 0.42, xm.bjfu_pilaster, segments=10)
        if kp < 8:
            _pane(cl_wf, up + 4.5, -0.08, 5.2, 4.2, 10.2, lm.poster_warm if kp % 2 == 0 else lm.glass_slate)
    ne_red_tw = sbox(-9112.0, 10765.0, -9076.0, 10805.0)
    sc.extrude_shapely(ne_red_tw, 0.15, 56.0, wall_mat=xm.campus_brick, top_mat=lm.roof_dark)

    # 3. XUEQING RD NORTH 22F MODERN HIGH-RISE TOWER (`QH_01_axis.png` center vanishing point!)
    xq_vanish_tw = sbox(-9426.0, 11055.0, -9388.0, 11092.0)
    _extrude_curtain_polygon_tower(sc, xq_vanish_tw, 0.15, 72.0, lm.glass_ice, lm.stone_white, lm.alu_silver, lm, floor_h=3.3, mull_pitch=3.2, seed=630)

    # 4. SHIBANFANG SOUTH RD & XUEQING RD GUARDRAILS, FORECOURT WINTER TREES, SPRING TREES, BUS SHELTER & E-BIKES!
    # Continuous Center White Beijing Arch Guardrail along Shibanfang South Rd (`>= 4.95m` north of `QH_01_facade`, `A07-F`, `A07_R`!)
    _beijing_arch_guardrail(
        sc,
        (-9388.0, _sb_cam_y(-9388.0) + 5.05),
        (-9125.0, _sb_cam_y(-9125.0) + 5.05),
        sp, z0=0.0, cams=cams,
    )
    # Stone underground garage vent plinth (`QH_01_facade.png` left!)
    sc.box((-9334.0, _sb_cam_y(-9334.0) + 21.5, 0.95), (5.2, 2.8, 1.65), xm.shengxi_stone_b, local_yaw=sb_yaw)
    # Twin-arm curved galvanized streetlights & mature winter trees across Shengxi 8 forecourt (`QH_01_facade`, `A07-F/R`!)
    cyc_pal = sp["cycle_pal"]
    for idx_s, sx_x in enumerate(range(-9372, -9145, 14)):
        sy_b = _sb_cam_y(float(sx_x))
        if _cam_clear(float(sx_x), sy_b + 19.5, cams, 5.5):
            winter_street_tree(sc.child((float(sx_x), sy_b + 19.5, 0.16)), Random(8900 + idx_s), sp["bark"], sp["twig"], scale=1.02, fine_branches=(-9355 <= sx_x <= -9215))
        if _cam_clear(float(sx_x), sy_b - 11.5, cams, 5.5):
            winter_street_tree(sc.child((float(sx_x), sy_b - 11.5, 0.16)), Random(8950 + idx_s), sp["bark"], sp["twig"], scale=1.06, fine_branches=False)
        if idx_s % 2 == 0 and _cam_clear(float(sx_x), sy_b + 17.5, cams, 5.2):
            _street_lamp(sc, float(sx_x), sy_b + 17.5, sb_yaw, sp, double_arm=True, h=11.2)
    # Forecourt parked e-bikes & scooters in front of Shengxi 8 (`QH_01_facade.png`!)
    for bi_s, bx_s in enumerate(np.arange(-9325.0, -9255.0, 2.2)):
        by_s = _sb_cam_y(float(bx_s)) + 26.5
        shared_cycle(sc.child((float(bx_s), by_s, 0.16), sb_yaw + pi * 0.5), cyc_pal, cyc_pal["blue_bike" if bi_s % 2 == 0 else "yellow_bike"], electric=True)

    # Xueqing Rd (`QH_01_axis.png`): White Arch Guardrails, Bus Shelter & Early-Summer Green Sophora Canopy!
    _beijing_arch_guardrail(sc, (_xq_cam_x(10675.0) - 5.35, 10675.0), (_xq_cam_x(11180.0) - 5.35, 11180.0), sp, z0=0.0, cams=cams)
    _beijing_arch_guardrail(sc, (_xq_cam_x(10675.0) - 11.8, 10675.0), (_xq_cam_x(11180.0) - 11.8, 11180.0), sp, z0=0.0, cams=cams)
    _bus_shelter(sc, _xq_cam_x(10748.0) + 6.8, 10748.0, pi * 0.5, "学清路南口", sp, length=16.0)
    sophora_leaves = (sp["sophora_l0"], sp["sophora_l1"], sp["sophora_l2"], sp["sophora_l3"])
    for idx_xq, ny_xq in enumerate(range(10680, 11160, 16)):
        xx_c = _xq_cam_x(float(ny_xq))
        if _cam_clear(xx_c + 7.2, float(ny_xq), cams, 5.6):
            summer_sophora(sc.child((xx_c + 7.2, float(ny_xq), 0.16)), Random(9100 + idx_xq), sp["bark"], sp["twig"], sophora_leaves, scale=0.98, distant=(ny_xq > 10860))
        if _cam_clear(xx_c - 18.5, float(ny_xq), cams, 5.6):
            summer_sophora(sc.child((xx_c - 18.5, float(ny_xq), 0.16)), Random(9200 + idx_xq), sp["bark"], sp["twig"], sophora_leaves, scale=0.96, distant=(ny_xq > 10860))
        if idx_xq % 2 == 0 and _cam_clear(xx_c + 6.8, float(ny_xq) + 6.0, cams, 5.2):
            _street_lamp(sc, xx_c + 6.8, float(ny_xq) + 6.0, pi * 0.5, sp, double_arm=False, h=10.6)


# ============================================================================
# ROADS, MARKINGS, CAMPUS PARKS & URBAN FABRIC FOR `xueyuan-xueqing-master`
# ============================================================================

def _build_xx_roads_markings_and_fabric(
    ir: Any,
    sp: Dict[str, Any],
    plan: Dict[str, Any],
) -> Dict[str, int]:
    rd_sc = ir.batch("xx_unified_roads_sidewalks_parks", category="core")
    mk_sc = ir.batch("xx_road_markings", category="core")
    corr_sc = ir.batch("xx_corridor_buildings", category="core")
    fab_sc = ir.batch("xx_fabric_buildings", category="core")

    x0, y0, x1, y1 = XUEYUAN_XUEQING_BOUNDS
    clip_box = plan["clip_box"]
    roads = plan["roads"]
    buildings = plan["buildings"]

    # Subgrade seal
    rd_sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -1.6), (x1 - x0 + 180.0, y1 - y0 + 120.0, 3.0), sp["subgrade"])

    bufs = [r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1) for r in roads if not r.get("bridge")]
    # Surveyed full-width arterial + auxiliary bike-lane corridors
    overrides = [
        (LineString([(-9892.0, _qh_cam_y(-9892.0)), (-8720.0, _qh_cam_y(-8720.0))]), 18.0),                    # Qinghua East Rd
        (LineString([(_xy_srv_x(8950.0) + 18.0, 8950.0), (_xy_srv_x(9905.0) + 18.0, 9905.0)]), 26.5),          # Xueyuan Rd Main + Service Lanes
        (LineString([(_xq_cam_x(9900.0) - 3.0, 9900.0), (_xq_cam_x(11280.0) - 3.0, 11280.0)]), 20.5),          # Xueqing Rd
        (LineString([(-9405.0, _sb_cam_y(-9405.0) + 6.0), (-8720.0, _sb_cam_y(-8720.0) + 6.0)]), 16.5),        # Shibanfang South Rd
    ]
    for ln, hw in overrides:
        bufs.append(ln.buffer(hw, cap_style=1, join_style=1))

    road_union = s.union_all(bufs).intersection(clip_box).simplify(0.22, preserve_topology=True)
    rd_sc.paint_shapely(road_union, z=0.0, mat=sp["asphalt_main"])

    sidewalk_blocks = clip_box.difference(road_union).simplify(0.25, preserve_topology=True)
    rd_sc.paint_shapely(sidewalk_blocks, z=0.15, mat=sp["sidewalk_paver"], skirt_z=0.0, skirt_mat=sp["curb_granite"])

    # Lush University Campus Lawns (BJFU Campus, CUMTB Campus, China Agricultural University East Campus)
    campus_parks = s.union_all([
        s.box(-9845.0, 9906.0, -9430.0, 10610.0),
        s.box(-9845.0, 9310.0, -9415.0, 9865.0),
        s.box(-9120.0, 9920.0, -8755.0, 10630.0),
    ])
    # Keep Shengxi 8 forecourt & CUMTB East Gate plaza as clean granite paving (not grass)
    plaza_keep = s.union_all([
        s.box(-9388.0, 10665.0, -9130.0, 10815.0),
        s.box(-9448.0, 9388.0, -9390.0, 9432.0),
    ])
    bldg_keep = s.union_all([b["poly"].buffer(2.5, join_style=2) for b in buildings]) if buildings else s.Polygon()
    parks_clean = campus_parks.intersection(clip_box).difference(road_union.buffer(2.0)).difference(plaza_keep).difference(bldg_keep).simplify(0.35, preserve_topology=True)
    rd_sc.paint_shapely(parks_clean, z=0.158, mat=sp["park_grass"])

    # Thermoplastic Lane Markings & Campus Entrance Crosswalks
    dashed_runs = [
        (-9880.0, _qh_cam_y(-9880.0), -8760.0, _qh_cam_y(-8760.0), (-3.4, 3.2)),                               # Qinghua East Rd
        (_xy_srv_x(8960.0) + 19.5, 8960.0, _xy_srv_x(9870.0) + 19.5, 9870.0, (-7.0, -3.5, 3.5, 7.0)),          # Xueyuan Rd Main
        (_xq_cam_x(9920.0) - 2.0, 9920.0, _xq_cam_x(11230.0) - 2.0, 11230.0, (-3.4, 3.4)),                     # Xueqing Rd
        (-9388.0, _sb_cam_y(-9388.0) + 5.0, -8765.0, _sb_cam_y(-8765.0) + 5.0, (-3.5, 3.5)),                   # Shibanfang South Rd
    ]
    for xa, ya, xb, yb, offs in dashed_runs:
        dx, dy = xb - xa, yb - ya
        L = hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        for off in offs:
            for sd in np.arange(5.0, L - 5.0, 9.0):
                mk_sc.box((xa + ux * (sd + 1.8) + nx * off, ya + uy * (sd + 1.8) + ny * off, 0.008), (3.6, 0.14, 0.006), sp["paint_white"], local_yaw=yaw)

    # Double-yellow stripe under Shibanfang South Rd white guardrail (`QH_01_facade`, `A07-F/R`!)
    sb_a = (-9388.0, _sb_cam_y(-9388.0) + 5.05)
    sb_b = (-9120.0, _sb_cam_y(-9120.0) + 5.05)
    sb_l = hypot(sb_b[0] - sb_a[0], sb_b[1] - sb_a[1])
    sb_y = math.atan2(sb_b[1] - sb_a[1], sb_b[0] - sb_a[0])
    for sgn in (-0.18, 0.18):
        mk_sc.box((0.5 * (sb_a[0] + sb_b[0]), 0.5 * (sb_a[1] + sb_b[1]) + sgn, 0.008), (sb_l, 0.13, 0.006), sp["paint_yellow"], local_yaw=sb_y)

    # Zebra crosswalk across CUMTB East Gate driveway (`WDK_02_facade.png` & `A06-R.png` foreground!) & Qinghua East Rd
    for zx, zy, zw, zyaw in (
        (-9396.5, 9406.5, 22.0, math.atan2(1.0, -0.0788)),
        (-9708.0, _qh_cam_y(-9708.0), 20.0, pi * 0.5 + math.atan(0.0373)),
        (_xq_cam_x(10670.0) - 2.0, 10670.0, 22.0, 0.0),
    ):
        zsc = mk_sc.child((zx, zy, 0.009), zyaw)
        n_st = int(zw / 1.15)
        for k in range(n_st):
            ux = -0.5 * zw + (k + 0.5) * (zw / n_st)
            zsc.box((ux, 0.0, 0.0), (0.52, 3.6, 0.006), sp["paint_white"])

    n_corr, n_fab = 0, 0
    for b in buildings:
        is_c = b["tier"] == "corridor"
        _extrude_fenestrated_building(corr_sc if is_c else fab_sc, sp, b, detailed=is_c)
        if is_c:
            n_corr += 1
        else:
            n_fab += 1

    return {
        "corridor_built": n_corr,
        "fabric_built": n_fab,
        "corridor_faces": corr_sc.buf.num_faces,
        "fabric_faces": fab_sc.buf.num_faces,
    }


def build_xueyuan_xueqing_master(plan: Dict[str, Any] | None = None) -> Dict[str, Any]:
    xx_plan = plan if plan is not None else compile_xueyuan_xueqing_plan()
    ir = DistrictIR("xueyuan_xueqing_master")
    lm = make_zgc_landmark_palette(ir)
    xm = make_xx_custom_materials(ir)
    sp = make_street_and_fabric_palette(ir)
    cams = _load_street_camera_xy()

    osm_polys = _load_osm_polygons(sorted(XX_HERO_SKIP_OSM_IDS))
    _build_hero_x1_bjfu_qinghua_east(ir, lm, xm, sp, osm_polys, cams)
    _build_hero_x2_cumtb_xueyuan_rd(ir, lm, xm, sp, osm_polys, cams)
    _build_hero_x3_shengxi8_xueqing_rd(ir, lm, xm, sp, osm_polys, cams)
    fab_stats = _build_xx_roads_markings_and_fabric(ir, sp, xx_plan)

    pkg_name = "xueyuan-xueqing-master"
    ver_pkg = REV_DIR / pkg_name
    if ver_pkg.exists():
        shutil.rmtree(ver_pkg)
    sec_stats = ir.write_section(ver_pkg / "core")

    ctx_ir = DistrictIR("xueyuan_xueqing_master_context")
    ctx_ir.write_section(ver_pkg / "context")

    assign_meta = {
        "job": pkg_name,
        "place": "学院路—清华东路—学清路1.1x2.3km高校科创连片包（北京林业大学学研大厦竖向遮阳板阶梯斗拱高塔与校园砖铁围墙/中国矿业大学弧形东门与民族楼/学清路圣熙8号购物中心）",
        "version": REV_SUBDIR,
        "bounds_xy_m": XUEYUAN_XUEQING_BOUNDS,
        "origin_enu_m": [-12000.0, 8000.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_A06_QH_F", "eye": [-9734.763, 9885.218, 2.32], "target": [-9765.405, 9940.611, 17.074], "hfov": 91.6},
        {"id": "Pano_WDK_02_facade", "eye": [-9386.313, 9420.231, 2.32], "target": [-9447.455, 9398.387, 5.405], "hfov": 84.9},
        {"id": "Pano_QH_01_facade", "eye": [-9296.531, 10655.200, 2.32], "target": [-9293.074, 10720.074, 4.430], "hfov": 84.9},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    return {
        "package": pkg_name,
        "bounds_xy_m": XUEYUAN_XUEQING_BOUNDS,
        "plan_roads": len(xx_plan["roads"]),
        "plan_buildings": len(xx_plan["buildings"]),
        "fabric_stats": fab_stats,
        "section_stats": sec_stats,
    }
