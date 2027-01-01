"""Outer Co-Loaded Custom Master Parcels for `BeijingGuomao` (`rev_03_polish`):
  1. `joy-pilot-master` (`bounds_xy_m: [4100.0, 750.0, 5550.0, 2050.0]`, `1.45 x 1.30 km`):
     Chaoyang Joy City (`朝阳大悦城`) champagne-silver horizontal-louver & terracotta-salmon glass atrium
     podium + `大悦公寓` 28F (104m) tower + `国益大厦` 17F warm cream-limestone NW corner tower (replacing
     legacy white punch-window flank blocks in `C10-DY-F`) + `小辣妹烤鱼` 1F dark-wood restaurant row +
     articulated OSM & East-corridor 24-30F high-rises extending past `E = 5300..5530` + Chaoyang North Rd /
     Qingnian Rd dark asphalt lanes, white guardrails, barberry median hedges, signal gantries & winter trees.
  2. `jinchan-master` (`bounds_xy_m: [2750.0, -5850.0, 3950.0, -3550.0]`, `1.20 x 2.30 km`):
     Unified Jinchan West Rd / Jingha Expressway (G1) / Fatou / Daliushu / Huagong Rd corridor:
     - `富力又一城` (`Fuli Youyicheng`) 25-30F (`84-98m`) warm-beige & terracotta-brown high-rise residential
       tower cluster across `N in [-4250..-3580]` (restoring the northern skyline of `Pano_C14_JB_F`,
       `C14-HF-F`, `C14-FL-F`, `C14-DT-F`, and `BEV_08`).
     - `厚俸桥` (`Houfeng Bridge`) elevated box-girder viaduct over `G1 京哈高速` + vertical-grooved precast
       grey concrete retaining wall (`X = 3219.5`, `C14-HF-F`, `C14-FL-F`, `C14-DT-F`) + blue highway gantries.
     - `华侨城大剧院` (`OCT Grand Theatre`) silver wave shells + `北京欢乐谷` (`Happy Valley`) entry plaza,
       flagpoles, sculpture & steel roller-coaster loops + Tuscan 3-arch pedestrian bridge (`维吉妮亚小镇连廊`) +
       28F `北京华侨城` brown residential high-rises (`E14_axis`, `E14_facade`, `C14-JB-F/R`).
     - 1F neighborhood retail rows (`酷车小镇` red-lantern brick shops in `C14-BD-F`, ochre-stone & hipped-roof
       corner retail in `C13-JN-R`), brick/iron compound fences, commercial hoardings (`C13-ZK-F`, `C13-CK-F`),
       18-24F `金蝉南里` SE towers (`C13-JN-F`), dense roadside winter trees, utility/lamp poles & shared bikes.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
import shutil
import sqlite3
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.affinity import rotate as shp_rotate
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette
from ir_model import DistrictIR

from .bev_plan import OSM_SQLITE, REPO_ROOT, REV_DIR, REV_SUBDIR, ROAD_HALF_WIDTH
from .landmarks_guomao import _build_curtain_tower_with_blinds, _build_punched_grid_block

JOY_MASTER_BOUNDS = [4100.0, 750.0, 5550.0, 2050.0]
JINCHAN_MASTER_BOUNDS = [2750.0, -5850.0, 3950.0, -3550.0]


def _make_district_palette(ir: DistrictIR, prefix: str) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.72, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.6) -> int:
        assert color.strip().lower() != "#ffffff", f"Accidental #ffffff forbidden on {name}"
        return ir.mat(f"{prefix}_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        "subgrade": m("基底封底_concrete", "#44423e", "concrete", rough=0.90, tile_m=8.0),
        "asphalt_main": m("主干道深色沥青_asphalt_road", "#41454b", "asphalt", rough=0.80, tile_m=4.4),
        "asphalt_service": m("辅路沥青_asphalt_road", "#4b4f56", "asphalt", rough=0.82, tile_m=4.0),
        "bikelane_red": m("非机动车道红铺", "#7e3b35", "paint", rough=0.76, tile_m=3.0),
        "sidewalk": m("步道花岗岩砖_sidewalk_paver", "#a29e96", "square_pavers", rough=0.76, tile_m=1.8),
        "plaza_stone": m("商业广场浅灰花岗岩_plaza", "#bab6ae", "granite_02", rough=0.60, tile_m=2.0),
        "plaza_dark": m("商业基座深灰花岗岩_stone", "#4c5056", "stone", rough=0.54, tile_m=1.8),
        "curb": m("花岗岩路缘石_curb", "#949088", "cast", rough=0.70, tile_m=1.6),
        "curb_ochre": m("护栏黄基座_concrete", "#cf9632", "concrete", rough=0.62, tile_m=2.0),
        "park_grass": m("绿地草坪", "#53683f", "grass", rough=0.86, tile_m=4.5),
        "winter_turf": m("冬季暖枯草坪", "#8c7f62", "grass", rough=0.88, tile_m=4.0),
        "hedge_green": m("冬青绿篱_hedge0", "#304f25", "leaf", rough=0.78),
        "hedge_sphere": m("球形灌木_shrub", "#3c632d", "leaf", rough=0.75),
        "hedge_barberry": m("紫叶小檗分车绿篱_hedge1", "#5c3b3d", "leaf", rough=0.80),
        "dust_mesh_green": m("桥坡墨绿防尘网", "#1d4430", "plain", rough=0.76),
        "paint_white": m("热熔白标线paint_white", "#e9e6dd", "paint", rough=0.44),
        "paint_yellow": m("双黄标线paint_yellow", "#e3ad32", "paint", rough=0.45),
        "guard_white": m("京式圆头白护栏", "#ecebe4", "paint", rough=0.30, metal=0.18),
        "fence_green": m("金蝉墨绿铁艺网栏", "#2c422c", "metal", rough=0.46, metal=0.58),
        "fence_iron": m("院落黑铁艺栅栏", "#2a2e34", "metal", rough=0.44, metal=0.68),
        "galv_steel": m("镀锌路灯龙门杆_alu", "#a6acb2", "metal", rough=0.34, metal=0.72),
        "smart_pole": m("深灰灯杆钢构_alu", "#4d535b", "metal", rough=0.36, metal=0.68),
        "wood_pole": m("水泥通信电杆_concrete", "#8b8982", "concrete", rough=0.76),
        "sign_blue": m("交通指路蓝牌_sign", "#1552a1", "paint", rough=0.30),
        "sign_green": m("高速指路绿牌_sign", "#166a45", "paint", rough=0.32),
        "sign_white": m("交通反光白牌_sign", "#f6f4ec", "paint", rough=0.28, emit=0.16),
        "lamp_emit": m("路灯发光面", "#fdf0d5", "plain", rough=0.20, emit=2.4),
        "sig_red": m("信号红灯", "#ee2620", "plain", rough=0.20, emit=3.2),
        "sig_green": m("信号绿灯", "#18d694", "plain", rough=0.20, emit=2.8),
        # Bridge & Retaining Concrete
        "bridge_conc": m("跨线桥清水混凝土_viaduct", "#979994", "concrete", rough=0.74, tile_m=3.4),
        "bridge_soffit": m("桥腹暗灰混凝土_girder", "#767874", "concrete", rough=0.78, tile_m=3.0),
        "retaining_conc": m("引桥竖肋预制挡土墙_retaining", "#9ea09b", "concrete", rough=0.74, tile_m=2.6),
        # Foliage
        "bark": m("行道树皮_bark", "#594e43", "plain", rough=0.88),
        "bark_white": m("冬季涂白树干_bark", "#e6e4dc", "paint", rough=0.78),
        "twig_winter": m("冬季枝条_twig", "#756859", "plain", rough=0.84),
        "pine0": m("常绿松柏深绿_pine0", "#233924", "leaf", rough=0.78),
        "pine1": m("常绿松柏中绿_pine1", "#335030", "leaf", rough=0.75),
        # Architecture — Joy City, Fuli Youyicheng, OCT, Guoyi & Neighborhood Retail
        "joy_terracotta": m("大悦城暖陶土橙铝板_stone", "#cf734f", "stone", rough=0.46, tile_m=2.2),
        "joy_terracotta_dk": m("大悦城深陶红分格板_stone", "#b4593b", "stone", rough=0.50, tile_m=2.2),
        "joy_champagne": m("大悦城香槟银横百叶_alu", "#d6cfc4", "metal", rough=0.28, metal=0.68),
        "joy_silver_louver": m("大悦城亮银设备百叶塔_alu", "#cfd5dc", "metal", rough=0.26, metal=0.76),
        "joy_white_clere": m("大悦城高侧窗暖白铝板", "#eeece5", "paint", rough=0.34, metal=0.18),
        "oct_silver_wave": m("华侨城大剧院银波金属壳_alu", "#c8cfd6", "metal", rough=0.26, metal=0.78),
        "tuscan_ochre": m("维吉妮亚小镇托斯卡纳暖黄墙_plaster", "#dfc28d", "plaster", rough=0.70, tile_m=2.2),
        "tuscan_coral": m("维吉妮亚小镇暖砖橘墙_plaster", "#c97658", "plaster", rough=0.72, tile_m=2.2),
        "roof_terracotta": m("欧式红褐坡屋顶瓦_brick", "#8f4336", "brick", rough=0.68, tile_m=1.6),
        "stone_cream": m("国益大厦暖米莱姆石_stone", "#dcd0bc", "stone", rough=0.50, tile_m=2.2),
        "stone_tan": m("公建浅褐干挂石_stone", "#bfb098", "stone", rough=0.56, tile_m=2.4),
        "fuli_brown": m("富力又一城深暖褐砖石_stone", "#6e4b40", "stone", rough=0.68, tile_m=2.0),
        "fuli_terracotta": m("富力又一城棕红立面_brick", "#8c5243", "brick", rough=0.72, tile_m=1.8),
        "fuli_beige": m("富力又一城暖米竖肋_plaster", "#dbcbb4", "plaster", rough=0.70, tile_m=2.4),
        "res_ivory": m("高层住宅暖象牙白_plaster", "#e6dfd2", "plaster", rough=0.72, tile_m=2.6),
        "res_salmon": m("紫南家园暖鲑红住宅墙_plaster", "#c9856e", "plaster", rough=0.74, tile_m=2.4),
        "brick_red": m("院落红砖墙_brick", "#9a4d3f", "brick", rough=0.78, tile_m=1.4),
        "shop_walnut": m("底商深胡桃木格栅", "#3b302a", "stone", rough=0.62, tile_m=1.6),
        "roof_dark": m("平屋面深灰防水层_roof", "#4a4e54", "roof", rough=0.84, tile_m=4.0),
        "hoard_white": m("商业围挡米白展板", "#eae8e1", "paint", rough=0.54),
        "hoard_purple": m("金蝉南路深紫蓝广告围挡", "#2c2848", "paint", rough=0.52),
        "coaster_red": m("欢乐谷过山车中国红钢轨", "#c92628", "metal", rough=0.32, metal=0.62),
        "coaster_blue": m("欢乐谷过山车天蓝支架", "#2974b8", "metal", rough=0.36, metal=0.58),
        # Glasses & Interiors
        "glass_atrium": m("商业中庭超白高透清玻", "#9abcc6", "storefront_glass", rough=0.04, metal=0.08),
        "glass_curtain": m("写字楼银蓝幕墙玻", "#6d92ab", "curtain_glass", rough=0.07, metal=0.44),
        "glass_dark": m("商业深灰蓝窗玻", "#374959", "curtain_glass", rough=0.08, metal=0.40),
        "blinds": [
            m("室内百叶浅米", "#d2cdc2", "plaster", rough=0.72),
            m("室内百叶浅灰", "#c2c9d0", "plaster", rough=0.72),
            m("室内百叶中灰蓝", "#7c8b99", "plaster", rough=0.72),
            m("室内深影灰", "#4c5763", "plaster", rough=0.76),
        ],
        "shop_glow": m("底商暖金内透", "#fae2b8", "streetlamp", rough=0.22, emit=2.6),
        "vs_pink_glow": m("维密粉红橱窗内透", "#e8548c", "streetlamp", rough=0.22, emit=2.8),
        "led_cyan": m("teamLab青蓝巨幅灯箱", "#4cc2dc", "streetlamp", rough=0.20, emit=2.4),
        "led_gold": m("品牌暖金灯箱", "#f2bc46", "streetlamp", rough=0.20, emit=2.5),
        "led_orange": m("大悦城活力橙红字", "#ee4824", "streetlamp", rough=0.20, emit=4.8),
        "sign_red": m("商业立体红字", "#e62228", "streetlamp", rough=0.20, emit=4.8),
        "sign_white_emit": m("商业立体暖白发光字", "#faf5ea", "streetlamp", rough=0.20, emit=4.6),
        "sign_gold_emit": m("商业立体暖金发光字", "#ffdca0", "streetlamp", rough=0.20, emit=4.4),
    }
    p["glass_apt"] = [
        m(f"住宅窗玻_{i}", c, "facade_glass", rough=0.11 + 0.01 * i, metal=0.32)
        for i, c in enumerate(("#475a6a", "#566c7d", "#3c4d5b", "#647a8c"))
    ]
    cyc_pal = traffic_palette(ir, prefix=f"{prefix}_CYC_")
    cyc_pal["yellow_bike"] = m("美团黄单车", "#efb822", "paint", rough=0.28, metal=0.15)
    cyc_pal["cyan_bike"] = m("青桔青单车", "#1fa69a", "paint", rough=0.28, metal=0.15)
    cyc_pal["blue_bike"] = m("哈啰蓝单车", "#1d78d8", "paint", rough=0.28, metal=0.15)
    p["cycle_pal"] = cyc_pal
    return p


def _rect_poly(cx: float, cy: float, w: float, d: float, angle_deg: float = 0.0) -> s.Polygon:
    b = s.box(cx - w * 0.5, cy - d * 0.5, cx + w * 0.5, cy + d * 0.5)
    return shp_rotate(b, angle_deg, origin=(cx, cy)) if abs(angle_deg) > 1e-4 else b


def _query_osm_parcel(bounds: Sequence[float], margin: float = 75.0) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    x0, y0, x1, y1 = [float(v) for v in bounds]
    clip_box = s.box(x0 - margin, y0 - margin, x1 + margin, y1 + margin)
    roads: List[Dict[str, Any]] = []
    buildings: List[Dict[str, Any]] = []
    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.osm, f.tags, f.geom
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (x0 - margin, x1 + margin, y0 - margin, y1 + margin),
        ).fetchall()
    for kind, sub, osm_id, ts, blob in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        tags = json.loads(ts)
        inter = g.intersection(clip_box)
        if inter.is_empty:
            continue
        if kind == "road" and tags.get("tunnel") != "yes":
            roads.append(
                {
                    "osm": osm_id,
                    "subtype": sub,
                    "name": tags.get("name") or tags.get("name:zh") or "",
                    "half_width_m": ROAD_HALF_WIDTH.get(sub, 4.6),
                    "bridge": tags.get("bridge") == "yes",
                    "geom": inter,
                }
            )
        elif kind == "building" and inter.area >= 24.0:
            buildings.append(
                {
                    "id": osm_id,
                    "osm": osm_id,
                    "subtype": sub,
                    "name": (tags.get("name") or tags.get("name:zh") or "").strip(),
                    "tags": tags,
                    "poly": inter,
                }
            )
    return roads, buildings


def _white_arch_guardrail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], z0: float = 0.0, detailed: bool = True) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.2:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    scope.box((cx, cy, z0 + 0.92), (L, 0.05, 0.05), p["guard_white"], local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.16), (L, 0.05, 0.05), p["guard_white"], local_yaw=yaw)
    pitch = 0.55 if detailed else 1.35
    n_p = max(2, int(round(L / pitch)))
    for i in range(n_p + 1):
        t = i / n_p
        px, py = p0[0] + dx * t, p0[1] + dy * t
        is_post = i % (5 if detailed else 3) == 0
        scope.box((px, py, z0 + 0.52), (0.07 if is_post else 0.028, 0.07 if is_post else 0.028, 1.00 if is_post else 0.76), p["guard_white"], local_yaw=yaw)
        if is_post:
            scope.box((px, py, z0 + 0.04), (0.24, 0.38, 0.08), p["plaza_dark"], local_yaw=yaw)


def _green_mesh_guardrail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], z0: float = 0.0) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.2:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    scope.box((cx, cy, z0 + 1.08), (L, 0.05, 0.05), p["fence_green"], local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.58), (L, 0.035, 0.035), p["fence_green"], local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.16), (L, 0.045, 0.045), p["fence_green"], local_yaw=yaw)
    n_p = max(2, int(round(L / 0.65)))
    for i in range(n_p + 1):
        t = i / n_p
        is_post = i % 4 == 0
        scope.box((p0[0] + dx * t, p0[1] + dy * t, z0 + 0.58), (0.065 if is_post else 0.022, 0.065 if is_post else 0.022, 1.14 if is_post else 0.92), p["fence_green"], local_yaw=yaw)


def _double_arm_lamp(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], single: bool = False) -> None:
    lp = scope.child((x, y, 0.12), yaw)
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.8), 0.15, p["galv_steel"], segments=10, r2=0.085)
    for sgn in (-1.0,) if single else (-1.0, 1.0):
        lp.beam((0.0, 0.0, 10.3), (0.0, sgn * 2.45, 11.15), 0.08, 0.08, p["galv_steel"])
        lp.box((0.0, sgn * 2.65, 11.10), (0.32, 0.68, 0.08), p["lamp_emit"])


def _highway_cantilever_sign(
    scope: Any,
    x: float,
    y: float,
    yaw: float,
    arm_len: float,
    title_top: str,
    title_bot: str,
    p: Dict[str, Any],
) -> None:
    gt = scope.child((x, y, 0.15), yaw)
    gt.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.3), 0.21, p["galv_steel"], segments=12)
    gt.beam((0.0, 0.0, 6.75), (-arm_len, 0.0, 6.75), 0.18, 0.18, p["galv_steel"])
    gt.beam((0.0, 0.0, 5.55), (-arm_len, 0.0, 5.55), 0.18, 0.18, p["galv_steel"])
    bw = min(5.4, arm_len * 0.72)
    bx = -arm_len * 0.58
    gt.box((bx, -0.14, 6.15), (bw, 0.12, 2.55), p["sign_blue"])
    gt.box((bx, -0.15, 6.15), (bw + 0.12, 0.08, 2.67), p["sign_white"])
    gt.box((bx, -0.18, 6.15), (bw - 0.14, 0.08, 2.42), p["sign_blue"])
    gt.text_3d(title_top, (bx, -0.25, 6.72), 0.46, p["sign_white"], max_width=bw - 0.5, depth=0.04)
    gt.text_3d(title_bot, (bx, -0.25, 5.65), 0.36, p["sign_white"], max_width=bw - 0.5, depth=0.035)


def _winter_tree(scope: Any, x: float, y: float, z: float, p: Dict[str, Any], seed: int, scale: float = 1.05, fine: bool = True) -> None:
    scope.cylinder((x, y, z), (x, y, z + 1.20 * scale), 0.14 * scale, p["bark_white"], segments=9, r2=0.125 * scale)
    winter_street_tree(scope.child((x, y, z)), Random(seed), p["bark"], p["twig_winter"], scale=scale, fine_branches=fine, trunk_sides=9 if fine else 7)


def _paint_zebra_crosswalk(scope: Any, cx: float, cy: float, width_across: float, stripe_len: float, yaw: float, p: Dict[str, Any]) -> None:
    zb = scope.child((cx, cy, 0.012), yaw)
    n_st = int(max(4, round(width_across / 1.15)))
    for i in range(n_st):
        off_y = -0.5 * width_across + (i + 0.5) * (width_across / n_st)
        zb.box((0.0, off_y, 0.0), (stripe_len, 0.52, 0.008), p["paint_white"])


def _paint_dashed_line(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], offsets: Sequence[float], p: Dict[str, Any]) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 8.0:
        return
    yaw = math.atan2(dy, dx)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    for off in offsets:
        for s_d in np.arange(5.0, L - 5.0, 9.0):
            scope.box((p0[0] + ux * s_d + nx * off, p0[1] + uy * s_d + ny * off, 0.010), (3.6, 0.14, 0.006), p["paint_white"], local_yaw=yaw)


def _extrude_articulated_residential_or_office(
    scope: Any,
    p: Dict[str, Any],
    poly: Polygon,
    h: float,
    wall_mat: int,
    trim_mat: int,
    is_office: bool = False,
    with_1f_shops: bool = False,
    seed: int = 101,
) -> None:
    rng = Random(seed)
    parts = [orient(pt, sign=1.0) for pt in s.get_parts(poly) if isinstance(pt, Polygon) and pt.area >= 24.0]
    for part in parts:
        simp = part.simplify(0.30, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon):
            simp = part
        plinth_h = 4.5 if (with_1f_shops or h >= 32.0) else min(3.4, h * 0.25)
        scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plaza_dark"] if with_1f_shops else trim_mat, top_mat=None)
        if is_office:
            core_p = simp.buffer(-0.45, join_style=2)
            if not core_p.is_empty:
                scope.extrude_shapely(core_p, plinth_h, h - 0.35, wall_mat=p["blinds"][1], top_mat=p["roof_dark"])
            scope.extrude_shapely(simp, plinth_h, h, wall_mat=p["glass_curtain"], top_mat=p["roof_dark"])
        else:
            scope.extrude_shapely(simp, plinth_h, h, wall_mat=wall_mat, top_mat=p["roof_dark"])

        # Horizontal cornice / floor slab bands + crown frame (articulated high-rise silhouette!)
        band_ring = simp.buffer(0.10, join_style=2)
        fl_h = 3.9 if is_office else 3.05
        step_z = fl_h * (1 if is_office else 2)
        zf = plinth_h + step_z
        while zf < h - 1.2:
            scope.extrude_shapely(band_ring, zf - 0.14, zf + 0.14, wall_mat=trim_mat, top_mat=None)
            zf += step_z
        scope.extrude_shapely(band_ring, h - 0.65, h + 0.45, wall_mat=trim_mat, top_mat=trim_mat)

        # Recessed vertical window bays + optional 1F neighborhood shopfronts
        coords = list(simp.exterior.coords)
        for i in range(len(coords) - 1):
            x0, y0 = coords[i]
            x1, y1 = coords[i + 1]
            el = math.hypot(x1 - x0, y1 - y0)
            if el < 4.5:
                continue
            ux, uy = (x1 - x0) / el, (y1 - y0) / el
            nx, ny = uy, -ux
            eyaw = math.atan2(uy, ux)
            nb = max(1, int(round((el - 1.0) / 3.8)))
            win_w = min(2.15, (el - 0.8) / nb * 0.58)
            for kb in range(nb):
                tc = (kb + 0.5) / nb
                cx_w = x0 + (x1 - x0) * tc + 0.055 * nx
                cy_w = y0 + (y1 - y0) * tc + 0.055 * ny
                if with_1f_shops and el >= 9.0 and plinth_h >= 4.0:
                    scope.box((cx_w - 0.25 * nx, cy_w - 0.25 * ny, 2.0), (win_w * 1.15, 0.35, 3.0), p["shop_glow"], local_yaw=eyaw)
                    scope.box((cx_w, cy_w, 2.0), (win_w * 1.20, 0.08, 3.1), p["glass_atrium"], local_yaw=eyaw)
                if not is_office:
                    ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                    bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                    gm = p["glass_apt"][(kb + i + rng.randrange(2)) % len(p["glass_apt"])]
                    nfl = max(1, int((h - plinth_h - 0.8) // fl_h))
                    if nfl <= 22:
                        for fl in range(nfl):
                            wz0 = plinth_h + 0.45 + fl * fl_h
                            wz1 = min(h - 0.7, wz0 + fl_h * 0.58)
                            if wz1 > wz0 + 0.25:
                                scope.quad((ax, ay, wz0), (bx, by, wz0), (bx, by, wz1), (ax, ay, wz1), gm)
                    else:
                        scope.quad((ax, ay, plinth_h + 0.5), (bx, by, plinth_h + 0.5), (bx, by, h - 0.8), (ax, ay, h - 0.8), gm)
                    # Vertical pilaster rib between bays on tall 22F+ residential towers (`富力又一城` / `大悦公寓` style!)
                    if h >= 62.0:
                        px_r = x0 + (x1 - x0) * (kb / nb) + 0.12 * nx
                        py_r = y0 + (y1 - y0) * (kb / nb) + 0.12 * ny
                        scope.box((px_r, py_r, 0.5 * (plinth_h + h)), (0.55, 0.28, h - plinth_h), trim_mat, local_yaw=eyaw)


# ============================================================================
# PARCEL 1: `joy-pilot-master` (`[4100.0, 750.0, 5550.0, 2050.0]`)
# ============================================================================

def _build_chaoyang_joy_city_hero(ir: DistrictIR, p: Dict[str, Any]) -> None:
    """Bespoke 1:1 reconstruction of Chaoyang Joy City (`朝阳大悦城` + `大悦公寓 104m` + `国益大厦 66m`)
    verified across `E11_facade`, `E11_axis`, `C10-DY-F`, `C10-DY-R`, `C10-QN-F`, and `C10-DM-F`!
    """
    jc = ir.batch("joy_city_bespoke_complex", category="00_HD_Landmarks")
    rng = Random(202711)

    # Chaoyang Joy City complex sits along North side of Chaoyang North Rd (`yaw ≈ 9.2°` ENE, `X in [4718..4908], Y in [1312..1490]`)
    yaw_jc = math.atan2(45.5, 278.0)  # ~9.3 deg matching Chaoyang North Rd w1123238592!
    mall = jc.child((4812.0, 1396.0, 0.15), yaw_jc)
    mw, md, mh = 188.0, 152.0, 34.5

    # 1. Core Terracotta-Salmon & Champagne-Silver Horizontal-Band Mall Podium (`Z = 0..34.5 m`)
    mall.box((0.0, 0.0, mh * 0.5), (mw - 2.0, md - 2.0, mh - 0.4), p["shop_glow"])
    # Alternating warm terracotta-salmon & deep burnt-sienna horizontal rainscreen bands (`E11_facade` & `C10-QN-F`!)
    n_bands = 8
    bh = mh / n_bands
    for bi in range(n_bands):
        zb = (bi + 0.5) * bh
        bmat = p["joy_terracotta"] if bi % 2 == 0 else p["joy_terracotta_dk"]
        if bi == 0:
            # 1F–2F dark charcoal storefront frame + ultra-clear glass retail arcade!
            mall.box((0.0, 0.0, bh), (mw, md, bh * 1.95), p["glass_atrium"])
            mall.box((0.0, 0.0, bh * 1.95), (mw + 0.6, md + 0.6, 0.55), p["plaza_dark"])
        elif bi >= 2:
            mall.box((0.0, 0.0, zb), (mw, md, bh - 0.14), bmat)
            mall.box((0.0, 0.0, bi * bh), (mw + 0.35, md + 0.35, 0.18), p["joy_champagne"])

    # 2. Stepped Upper Champagne-Silver Horizontal-Louver & White Clerestory Crown (`7F–10F`, `Z = 34.5..48.5 m`, `E11_facade`!)
    for ti_c, (zw0, zw1, inset) in enumerate(((34.5, 39.2, 5.0), (39.2, 43.8, 10.5), (43.8, 48.6, 18.0))):
        cw_t, cd_t = mw - inset * 2.0, md - inset * 1.6
        zc_t = 0.5 * (zw0 + zw1)
        mall.box((0.0, -2.0, zc_t), (cw_t, cd_t, zw1 - zw0), p["joy_white_clere"])
        mall.box((0.0, -2.0 - cd_t * 0.5 - 0.08, zc_t), (cw_t * 0.86, 0.18, (zw1 - zw0) * 0.58), p["glass_curtain"])
        for zl_lv in np.linspace(zw0 + 0.6, zw1 - 0.4, 4):
            mall.box((0.0, -2.0, float(zl_lv)), (cw_t + 0.4, cd_t + 0.4, 0.16), p["joy_champagne"])

    # 3. SW Main Entrance Media Portal & Recessed Glass Atrium (`facing C10-QN-F & C10-DY-F`!)
    #    Projecting terracotta picture-frame portal (`x in [-92..-42], y = -76.5, Z = 15..42m`) + recessed 4F clear-glass atrium!
    mall.box((-66.0, -md * 0.5 + 3.5, 8.5), (44.0, 9.0, 17.0), p["shop_glow"])
    mall.box((-66.0, -md * 0.5 - 0.2, 8.5), (44.6, 0.22, 17.0), p["glass_atrium"])
    for mx_sw in np.linspace(-86.0, -46.0, 9):
        mall.box((float(mx_sw), -md * 0.5 - 0.3, 8.5), (0.24, 0.36, 17.0), p["joy_champagne"])
    # Giant upper terracotta media frame (`Z = 17.5..43.0m`) + glowing commercial graphic LED screen!
    mall.box((-66.0, -md * 0.5 - 2.2, 30.2), (46.0, 4.6, 25.4), p["joy_terracotta"])
    mall.box((-66.0, -md * 0.5 - 4.55, 30.2), (38.5, 0.35, 19.6), p["plaza_dark"])
    mall.box((-73.0, -md * 0.5 - 4.76, 30.2), (21.5, 0.14, 18.0), p["sign_white_emit"])
    mall.box((-55.0, -md * 0.5 - 4.76, 30.2), (14.5, 0.14, 18.0), p["hedge_sphere"])
    mall.text_3d("朝阳大悦城", (-66.0, -md * 0.5 - 4.92, 33.0), 2.5, p["led_orange"], max_width=32.0, depth=0.18)
    mall.text_3d("JOY CITY  LIFESTYLE", (-66.0, -md * 0.5 - 4.92, 26.8), 1.35, p["plaza_dark"], max_width=32.0, depth=0.12)
    # Corner lawn white 3D `JOY CITY` sculpture (`E11_facade` far left!)
    mall.text_3d("JOY CITY", (-86.0, -md * 0.5 - 9.5, 1.45), 1.95, p["joy_white_clere"], max_width=16.0, depth=0.45)

    # 4. South Facade Signature Vertical `teamLab★` Banner + `56m` Champagne-Silver Horizontal-Louver Mechanical Fin Tower (`E11_facade`!)
    mall.box((-26.0, -md * 0.5 - 2.0, 28.2), (17.5, 6.2, 56.4), p["joy_silver_louver"])
    mall.box((-29.5, -md * 0.5 - 5.15, 45.5), (5.8, 0.22, 18.5), p["glass_curtain"])
    for zl_f in np.arange(36.0, 56.0, 0.85):
        mall.box((-26.0, -md * 0.5 - 5.18, float(zl_f)), (17.8, 0.26, 0.22), p["joy_champagne"])
    mall.box((-26.0, -md * 0.5 - 5.25, 19.5), (16.2, 0.18, 28.0), p["led_cyan"])
    mall.text_3d("teamLab", (-26.0, -md * 0.5 - 5.42, 28.5), 2.1, p["sign_white_emit"], max_width=14.5, depth=0.15)
    # 3x4 Champagne Brand Lightbox Matrix (`x in [-12..+22], Z in [14..29m]`, `E11_facade` center!)
    for r_lb in range(4):
        for c_lb in range(3):
            mall.box((-8.0 + c_lb * 9.2, -md * 0.5 - 0.55, 14.5 + r_lb * 3.8), (7.6, 0.25, 2.8), p["led_gold"] if (r_lb + c_lb) % 2 == 0 else p["sign_white_emit"])
    # Protruding 7-story Glass Sightseeing Atrium Bay (`x = +48.0`, `E11_facade` right-center & `E11_axis` left!)
    mall.box((48.0, -md * 0.5 - 2.6, 19.5), (14.5, 5.4, 38.5), p["glass_atrium"])
    for z_sun in np.arange(5.2, 38.5, 4.6):
        mall.box((48.0, -md * 0.5 - 5.4, float(z_sun)), (15.6, 1.4, 0.28), p["joy_white_clere"])
    # Rooftop Star Emblem + `朝阳大悦城 JOY CITY` Glowing Red/Orange Signage (`E11_facade` & `E11_axis`!)
    mall.cylinder((-10.0, -14.0, 46.8), (-10.0, -14.5, 46.8), 2.8, p["led_orange"], segments=5)
    mall.text_3d("朝阳大悦城  JOY CITY", (14.0, -15.5, 46.2), 2.85, p["led_orange"], max_width=44.0, depth=0.26)
    mall.text_3d("大悦城", (70.0, -md * 0.5 - 0.65, 21.5), 2.65, p["sign_white_emit"], max_width=16.5, depth=0.22)
    mall.text_3d("JOY CITY", (70.0, -md * 0.5 - 0.65, 18.0), 1.35, p["led_orange"], max_width=16.5, depth=0.16)

    # 5. SE Chamfered Widescreen LED Corner + `VICTORIA'S SECRET` Pink Vitrines (`C10-DY-R` & `C10-DM-F` 1:1!)
    se_corner = mall.child((mw * 0.5 - 14.0, -md * 0.5 + 14.0, 0.0), math.pi * 0.25)
    se_corner.box((0.0, -4.0, 22.0), (34.0, 12.0, 28.0), p["joy_terracotta"])
    se_corner.box((0.0, -10.15, 23.5), (24.5, 0.65, 13.8), p["plaza_dark"])
    se_corner.box((0.0, -9.95, 23.5), (22.8, 0.35, 12.2), p["glass_dark"])
    # Silver circular `悦` emblem medallion below SE LED screen + glowing pink 1F/2F Victoria's Secret vitrines!
    se_corner.box((0.0, -10.15, 12.8), (3.8, 0.35, 3.8), p["joy_silver_louver"])
    se_corner.cylinder((0.0, -10.35, 12.8), (0.0, -10.48, 12.8), 1.55, p["plaza_dark"], segments=18)
    for vx_vs in (-8.5, 0.0, 8.5):
        se_corner.box((vx_vs, -9.6, 2.6), (6.2, 0.6, 4.2), p["vs_pink_glow"] if vx_vs != 0.0 else p["shop_glow"])
        se_corner.box((vx_vs, -10.0, 2.8), (6.6, 0.14, 5.2), p["glass_atrium"])
    se_corner.box((0.0, -10.05, 5.6), (26.0, 0.45, 0.95), p["plaza_dark"])
    se_corner.text_3d("VICTORIA'S SECRET", (-5.5, -10.32, 5.6), 0.48, p["sign_gold_emit"], max_width=13.0, depth=0.04)
    se_corner.cylinder((3.0, -6.0, 39.2), (3.0, -6.5, 39.2), 2.4, p["led_orange"], segments=5)
    se_corner.text_3d("大悦城", (9.5, -6.5, 38.8), 2.35, p["sign_white_emit"], max_width=12.0, depth=0.22)

    # 6. `大悦公寓` (`w674381005`, `28F / 104.0m` Terracotta-Coral & White Concrete-Grid Apartment/Hotel Tower at `(4916.0, 1388.0)`)
    apt = _build_punched_grid_block(
        jc, 4918.0, 1388.0, 56.0, 34.0, 0.15, 104.0,
        n_bays_x=14, n_bays_y=8, floor_h=3.55, pier_ratio=0.26, spandrel_ratio=0.26,
        wall_mat=p["joy_terracotta"], glass_mat=p["glass_dark"], blinds=p["blinds"], rng=rng,
        yaw=yaw_jc + math.pi * 0.5, recess=0.35,
    )
    # White upper 6-floor concrete grid crown on Joy Apartment (`E11_facade` right & `C10-DM-F` top!)
    _build_punched_grid_block(
        jc, 4918.0, 1388.0, 56.3, 34.3, 82.5, 105.5,
        n_bays_x=14, n_bays_y=8, floor_h=3.8, pier_ratio=0.28, spandrel_ratio=0.28,
        wall_mat=p["joy_white_clere"], glass_mat=p["glass_dark"], blinds=p["blinds"], rng=rng,
        yaw=yaw_jc + math.pi * 0.5, recess=0.32,
    )
    apt.box((0.0, 0.0, 3.8), (57.2, 35.2, 7.6), p["joy_white_clere"])

    # 7. NW Corner `国益大厦` (`17F / 66m` Warm Cream-Limestone Articulated Office Tower + 3F Retail Podium at `(4608.0, 1316.0)` — `C10-DY-F` left foreground 1:1!)
    gy_yaw = math.radians(4.5)
    gy_pod = _build_punched_grid_block(
        jc, 4612.0, 1314.0, 74.0, 32.0, 0.15, 14.2,
        n_bays_x=12, n_bays_y=5, floor_h=4.65, pier_ratio=0.28, spandrel_ratio=0.30,
        wall_mat=p["stone_cream"], glass_mat=p["glass_curtain"], blinds=p["blinds"], rng=rng, yaw=gy_yaw,
    )
    gy_pod.box((0.0, 0.0, 14.4), (75.4, 33.4, 0.72), p["stone_tan"])
    gy_pod.box((6.0, -16.15, 3.2), (18.0, 0.36, 1.15), p["plaza_dark"])
    gy_pod.text_3d("必胜客  PIZZA HUT", (6.0, -16.38, 3.2), 0.58, p["sign_white_emit"], max_width=15.0, depth=0.05)
    gy_tw = _build_punched_grid_block(
        jc, 4604.0, 1318.0, 48.0, 26.0, 14.5, 68.0,
        n_bays_x=10, n_bays_y=6, floor_h=3.82, pier_ratio=0.30, spandrel_ratio=0.28,
        wall_mat=p["stone_cream"], glass_mat=p["glass_curtain"], blinds=p["blinds"], rng=rng, yaw=gy_yaw,
    )
    gy_tw.box((0.0, 0.0, 68.6), (49.4, 27.4, 1.2), p["stone_tan"])
    gy_tw.child((24.2, -5.0, 56.0), math.pi * 0.5).text_3d("国益大厦", (0.0, 0.0, 0.0), 2.1, p["sign_red"], max_width=14.0, depth=0.16)

    # 8. `E11_axis` South Side 1F Dark-Walnut Vertical-Slat Restaurant Row (`小辣妹 妹妹烤鱼 · 川菜小馆` at `(4878.0, 1236.0)`)!
    rest = jc.child((4876.0, 1237.0, 0.15), yaw_jc + math.pi)  # local -Y faces North (+Y toward Chaoyang North Rd!)
    rest.box((0.0, 0.0, 3.4), (72.0, 14.5, 6.8), p["shop_walnut"])
    rest.box((0.0, -7.3, 1.8), (68.0, 0.16, 3.2), p["glass_atrium"])
    rest.box((0.0, -6.4, 1.8), (66.0, 1.4, 3.0), p["shop_glow"])
    for sx_sl in np.arange(-35.0, 35.5, 0.75):
        rest.box((float(sx_sl), -7.32, 5.1), (0.14, 0.16, 3.2), p["stone_tan"])
    rest.text_3d("川菜小馆   小辣妹   妹妹烤鱼", (2.0, -7.45, 5.0), 0.95, p["sign_white_emit"], max_width=46.0, depth=0.08)


def build_joy_pilot_master() -> Dict[str, Any]:
    """Compiles `joy-pilot-master` (`[4100.0, 750.0, 5550.0, 2050.0]`) and syncs to `outputs/ue_scene_packs/districts/joy-pilot-master/`."""
    ir = DistrictIR("joy_pilot_master")
    p = _make_district_palette(ir, "JOY")
    roads, osm_bldgs = _query_osm_parcel(JOY_MASTER_BOUNDS, margin=70.0)

    x0, y0, x1, y1 = JOY_MASTER_BOUNDS
    pad = 65.0
    world_box = s.box(x0 - pad, y0 - pad, x1 + pad, y1 + pad)

    # 1. Roads, Sidewalks & Intersections
    rd_sc = ir.batch("joy_pilot_roads_and_sidewalks", category="core")
    rd_sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -0.30), (x1 - x0 + 2 * pad + 12.0, y1 - y0 + 2 * pad + 12.0, 0.48), p["subgrade"])

    rbufs = [r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1) for r in roads if not r["bridge"]]
    # Surveyed wide Chaoyang North Rd (`朝阳北路`), Qingnian Rd (`青年路`) & Ganluyuan Middle St (`甘露园中街`)
    cyn_line = LineString([(4040.0, 1222.0), (4597.0, 1264.0), (4700.0, 1272.0), (4988.0, 1318.5), (5610.0, 1346.0)])
    qnl_line = LineString([(4765.0, 690.0), (4700.0, 1272.0), (4672.0, 2110.0)])
    gly_line = LineString([(4955.0, 690.0), (4988.0, 1318.5), (4978.0, 2110.0)])
    rbufs.extend([
        cyn_line.buffer(26.5, cap_style=1, join_style=1),
        qnl_line.buffer(18.5, cap_style=1, join_style=1),
        gly_line.buffer(14.0, cap_style=1, join_style=1),
    ])
    road_union = s.union_all(rbufs).intersection(world_box).simplify(0.22, preserve_topology=True)
    rd_sc.paint_shapely(road_union, z=0.0, mat=p["asphalt_main"])
    sidewalks = world_box.difference(road_union).simplify(0.25, preserve_topology=True)
    rd_sc.paint_shapely(sidewalks, z=0.15, mat=p["sidewalk"], skirt_z=0.0, skirt_mat=p["curb"])

    # 2. Bespoke Hero Chaoyang Joy City + Joy Apartment 104m + Guoyi Tower 66m + Restaurant Row
    _build_chaoyang_joy_city_hero(ir, p)

    # 3. Articulated OSM + Synthesized Commercial/Residential High-Rises Extending Past `E = 5300..5530`!
    hero_exclude = s.union_all([
        s.box(4708.0, 1304.0, 4956.0, 1540.0),  # Joy City & Joy Apartment
        s.box(4562.0, 1290.0, 4656.0, 1344.0),  # Guoyi Tower NW corner
        s.box(4834.0, 1222.0, 4920.0, 1248.0),  # South restaurant row
    ])
    road_keep = road_union.buffer(2.2)

    bldg_sc = ir.batch("joy_pilot_articulated_buildings", category="core")
    occ_polys = [hero_exclude]
    for idx_b, b in enumerate(osm_bldgs):
        if b["id"] in ("w220911627", "w674381005"):
            continue
        cleaned = b["poly"].difference(hero_exclude).difference(road_keep)
        if cleaned.is_empty or cleaned.area < 32.0:
            continue
        cx_b, cy_b = cleaned.centroid.x, cleaned.centroid.y
        area_b = cleaned.area
        nm_b = b["name"]
        lv_tag = str(b["tags"].get("building:levels") or "")
        raw_lv = float(lv_tag) if lv_tag.replace(".", "", 1).isdigit() else 0.0

        # Assign realistic Beijing East-Chaoyang high-rise & mid-rise heights (never white punch boxes!)
        if raw_lv >= 2:
            h_b = raw_lv * 3.2
        elif "远策" in nm_b or "中心" in nm_b or b["subtype"] == "office":
            h_b = 58.0
        elif cy_b < 1230.0 and 4420.0 <= cx_b <= 5060.0 and area_b >= 450.0:
            # `珠江罗马嘉园` high-rise residential towers south of Chaoyang North Rd (`74..92m`)
            h_b = 76.0 + (idx_b % 5) * 4.0
        elif cx_b >= 5000.0 and 1050.0 <= cy_b <= 1650.0 and area_b >= 420.0:
            # East Chaoyang North Rd corridor (`E = 5000..5550`, `C10-DM-F` & `E11_axis` eastern skyline!)
            h_b = (42.0 + (idx_b % 4) * 5.0) if area_b > 2800.0 else (74.0 + (idx_b % 5) * 4.5)
        elif cy_b > 1320.0 and cx_b < 4680.0 and area_b >= 450.0:
            # `青年汇` high-rise apartments NW of intersection (`68..84m`)
            h_b = 68.0 + (idx_b % 4) * 4.5
        elif area_b >= 700.0:
            h_b = 46.0 + (idx_b % 5) * 6.0
        else:
            h_b = 18.5 + (idx_b % 3) * 3.5

        is_off = b["subtype"] in ("commercial", "office") or (1240.0 <= cy_b <= 1390.0 and area_b > 2200.0)
        pal_pairs = (
            (p["res_ivory"], p["stone_tan"]),
            (p["fuli_beige"], p["fuli_brown"]),
            (p["stone_cream"], p["stone_tan"]),
            (p["fuli_terracotta"], p["res_ivory"]),
        )
        wm, tm = pal_pairs[idx_b % len(pal_pairs)]
        _extrude_articulated_residential_or_office(
            bldg_sc, p, cleaned, h_b, wm, tm,
            is_office=is_off, with_1f_shops=(abs(cy_b - 1295.0) < 110.0 or abs(cx_b - 4695.0) < 90.0), seed=9000 + idx_b,
        )
        occ_polys.append(cleaned.buffer(2.0))

    # Synthesize key missing high-rise skyline towers visible in `E11_axis` & `C10-DY-F` (east of E=5030..5480 & Roma Garden south towers)
    occ_union = s.union_all(occ_polys)
    synth_towers = [
        (4885.0, 1165.0, 46.0, 22.0, 9.0, 86.0, p["res_ivory"], p["stone_tan"], False),
        (4942.0, 1172.0, 46.0, 22.0, 9.0, 88.0, p["res_ivory"], p["stone_tan"], False),
        (5068.0, 1388.0, 42.0, 24.0, 6.0, 84.0, p["fuli_beige"], p["fuli_brown"], False),
        (5135.0, 1396.0, 44.0, 24.0, 6.0, 88.0, p["res_ivory"], p["stone_tan"], False),
        (5225.0, 1398.0, 46.0, 24.0, 4.0, 82.0, p["fuli_terracotta"], p["res_ivory"], False),
        (5318.0, 1406.0, 46.0, 24.0, 4.0, 90.0, p["res_ivory"], p["fuli_brown"], False),
        (5415.0, 1412.0, 48.0, 25.0, 3.0, 86.0, p["stone_cream"], p["stone_tan"], True),
        (5495.0, 1418.0, 48.0, 25.0, 3.0, 78.0, p["fuli_beige"], p["fuli_brown"], False),
        (5210.0, 1256.0, 44.0, 24.0, 4.0, 80.0, p["res_ivory"], p["stone_tan"], False),
        (5335.0, 1262.0, 44.0, 24.0, 4.0, 84.0, p["fuli_beige"], p["fuli_brown"], False),
        (4508.0, 1322.0, 44.0, 24.0, 4.0, 76.0, p["fuli_beige"], p["stone_tan"], False),
        (4435.0, 1316.0, 44.0, 24.0, 4.0, 78.0, p["res_ivory"], p["stone_tan"], False),
    ]
    for si, (sx_t, sy_t, sw_t, sd_t, sang, sh_t, swm, stm, s_off) in enumerate(synth_towers):
        sp = _rect_poly(sx_t, sy_t, sw_t, sd_t, sang).difference(road_keep).difference(occ_union)
        if not sp.is_empty and sp.area >= 180.0:
            _extrude_articulated_residential_or_office(bldg_sc, p, sp, sh_t, swm, stm, is_office=s_off, with_1f_shops=True, seed=9600 + si)
            occ_union = occ_union.union(sp.buffer(2.0))

    # 4. Chaoyang North Rd & Qingnian Rd Streetscape: White Guardrails, Barberry Hedges, Zebra Crosswalks, Signal Gantries & Dense Winter Trees!
    st = ir.batch("joy_pilot_streetscape_and_foliage", category="core")
    cyc_pal = p["cycle_pal"]

    # Center & Service-Lane White Rounded-Top Guardrails (carefully maintaining >= 5.5m clearance around all 6 `joy-pilot` cameras!)
    _white_arch_guardrail(st, (4140.0, 1230.0), (4656.0, 1269.0), p, detailed=True)
    _white_arch_guardrail(st, (4725.0, 1277.0), (4966.0, 1315.0), p, detailed=True)
    _white_arch_guardrail(st, (5012.0, 1321.0), (5530.0, 1344.0), p, detailed=False)
    # North sidewalk curb white guardrail in front of Joy City (`E11_facade`, `C10-DY-R`, `C10-DM-F`!)
    _white_arch_guardrail(st, (4724.0, 1292.0), (4964.0, 1330.0), p, detailed=True)
    # South bike-lane separator white guardrail east of E11 camera `(4801.15, 1253.26)` -> starts at `(4807.5, 1254.2)` (`6.4m` clearance!)
    _white_arch_guardrail(st, (4807.5, 1254.2), (4891.5, 1267.8), p, detailed=True)
    _white_arch_guardrail(st, (4905.5, 1273.5), (4929.0, 1277.5), p, detailed=True)
    _white_arch_guardrail(st, (4942.5, 1280.2), (4970.0, 1284.8), p, detailed=True)

    # Trimmed Reddish-Purple Barberry Shrub Median Divider (`C10-DY-F` foreground: split `[4350..4590]` & `[4605..4655]` so `(4597.4, 1255.8)` has 7.5m clearance!)
    st.beam((4350.0, 1237.5, 0.38), (4590.0, 1255.2, 0.38), 1.45, 0.72, p["hedge_barberry"])
    st.beam((4605.0, 1256.8, 0.38), (4654.0, 1260.8, 0.38), 1.45, 0.72, p["hedge_barberry"])

    # Double-Arm Galvanized Streetlights + Blue Highway Directional Sign Gantries (`E11_facade` / `E11_axis` / `C10-DY-F`!)
    yaw_e = math.atan2(46.5, 288.0)
    for lx_j in range(4220, 5500, 42):
        if any(abs(lx_j - cx_avoid) < 18 for cx_avoid in (4597, 4665, 4700, 4801, 4899, 4936, 4988)):
            continue
        ly_base = 1222.0 + (lx_j - 4040.0) * (124.0 / 1570.0)
        _double_arm_lamp(st, float(lx_j), ly_base - 14.5, yaw_e, p)
        _double_arm_lamp(st, float(lx_j), ly_base + 16.5, yaw_e + math.pi, p)
    _double_arm_lamp(st, 4632.0, 1259.0, yaw_e, p)
    _double_arm_lamp(st, 4836.0, 1259.0, yaw_e, p)
    _highway_cantilever_sign(st, 4868.0, 1264.2, yaw_e - math.pi * 0.5, 8.2, "朝阳北路", "四季星河西路  甘露园中街", p)
    _highway_cantilever_sign(st, 4648.0, 1285.0, yaw_e + math.pi * 0.5, 7.6, "青年路", "朝阳大悦城  东五环", p)

    # Wide Intersection Zebra Crosswalks & Lane Markings (`C10-QN-F`!)
    _paint_zebra_crosswalk(st, 4662.0, 1270.0, 34.0, 4.6, yaw_e + math.pi * 0.5, p)
    _paint_zebra_crosswalk(st, 4722.0, 1276.5, 34.0, 4.6, yaw_e + math.pi * 0.5, p)
    _paint_zebra_crosswalk(st, 4694.0, 1298.0, 26.0, 4.4, yaw_e, p)
    _paint_zebra_crosswalk(st, 4704.0, 1246.0, 26.0, 4.4, yaw_e, p)
    _paint_dashed_line(st, (4120.0, 1228.0), (4654.0, 1268.0), (-10.5, -7.0, -3.5, 3.5, 7.0, 10.5), p)
    _paint_dashed_line(st, (4726.0, 1277.0), (4965.0, 1315.0), (-10.5, -7.0, -3.5, 3.5, 7.0, 10.5), p)
    _paint_dashed_line(st, (5012.0, 1321.0), (5535.0, 1344.0), (-7.0, -3.5, 3.5, 7.0), p)

    # Yellow Meituan Shared Bike Corrals (`E11_axis` right & `C10-DY-F` right!) + Dense Winter Street Trees!
    b_cols = (cyc_pal["yellow_bike"], cyc_pal["yellow_bike"], cyc_pal["cyan_bike"], cyc_pal["blue_bike"])
    for bi_j, bx_j in enumerate(np.arange(4812.0, 4834.0, 0.90)):
        shared_cycle(st.child((float(bx_j), 1243.5, 0.15), yaw_e + 0.4), cyc_pal, b_cols[bi_j % len(b_cols)])
    for bi_j2, bx_j2 in enumerate(np.arange(4608.0, 4642.0, 1.15)):
        shared_cycle(st.child((float(bx_j2), 1244.0, 0.15), yaw_e + 0.3), cyc_pal, b_cols[bi_j2 % len(b_cols)])

    cam_joy = [(4801.15, 1253.26), (4597.40, 1255.83), (4935.74, 1281.55), (4665.40, 1266.93), (4898.55, 1280.80)]
    t_idx = 0
    for tx_j in range(4130, 5535, 10):
        if 4660 <= tx_j <= 4726 or 4966 <= tx_j <= 5012:
            continue
        ty_c = 1222.0 + (tx_j - 4040.0) * (124.0 / 1570.0)
        for ty_off in (-28.5, -16.5, 17.5, 28.5):
            tx, ty = float(tx_j), ty_c + ty_off
            if all(math.hypot(tx - cx, ty - cy) >= 6.8 for cx, cy in cam_joy) and not road_union.contains(s.Point(tx, ty)):
                near_hero = 4200 <= tx_j <= 5480
                _winter_tree(st, tx, ty, 0.15, p, 11000 + t_idx, scale=1.06, fine=near_hero)
                t_idx += 1
    for ty_q in range(780, 2020, 11):
        if 1235 <= ty_q <= 1325:
            continue
        qx_c = 4700.0 - (ty_q - 1272.0) * 0.042
        for qx_off in (-21.0, 21.0):
            tx, ty = qx_c + qx_off, float(ty_q)
            if all(math.hypot(tx - cx, ty - cy) >= 6.8 for cx, cy in cam_joy) and not road_union.contains(s.Point(tx, ty)):
                _winter_tree(st, tx, ty, 0.15, p, 12000 + t_idx, scale=1.02, fine=True)
                t_idx += 1
    for ty_g in range(800, 1980, 14):
        if 1260 <= ty_g <= 1365:
            continue
        for gx_off in (-16.5, 16.5):
            tx, ty = 4982.0 + gx_off, float(ty_g)
            if all(math.hypot(tx - cx, ty - cy) >= 6.8 for cx, cy in cam_joy) and not road_union.contains(s.Point(tx, ty)):
                _winter_tree(st, tx, ty, 0.15, p, 13000 + t_idx, scale=0.98, fine=True)
                t_idx += 1

    # Write & Sync `joy-pilot-master`
    pkg_name = "joy-pilot-master"
    ver_pkg = REV_DIR / pkg_name
    if (ver_pkg / "core").exists():
        shutil.rmtree(ver_pkg / "core")
    sec_stats = ir.write_section(ver_pkg / "core")
    assign_meta = {
        "job": pkg_name,
        "place": "朝阳北路青年路大悦城1.45x1.3km高精连片包（朝阳大悦城综合体/大悦公寓104m/国益大厦68m/青年路至E=5550两侧高层商住群与林荫分车带）",
        "version": REV_SUBDIR,
        "bounds_xy_m": JOY_MASTER_BOUNDS,
        "origin_enu_m": [200.0, 0.0, 0.0],
    }
    views_meta = [
        {"id": "Pano_E11_facade", "eye": [4801.152, 1253.263, 2.48], "hfov": 86.0},
        {"id": "Pano_C10_DY_F", "eye": [4597.399, 1255.827, 2.32], "hfov": 91.6},
        {"id": "Pano_C10_QN_F", "eye": [4665.398, 1266.926, 2.32], "hfov": 91.6},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_meta, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)
    return sec_stats


# ============================================================================
# PARCEL 2: `jinchan-master` (`[2750.0, -5850.0, 3950.0, -3550.0]`)
# ============================================================================

def _build_jinchan_landmarks_and_bridges(ir: DistrictIR, p: Dict[str, Any]) -> None:
    """Builds Houfeng Bridge (`厚俸桥` + vertical-ribbed concrete retaining wall), OCT Grand Theatre (`华侨城大剧院`),
    Happy Valley Plaza & Roller Coaster, Tuscan 3-Arch Commercial Pedestrian Bridge, `酷车小镇` red-lantern retail row,
    and intersection neighborhood blocks (`E14_*`, `C13-*`, `C14-*` 1:1!).
    """
    lm = ir.batch("jinchan_landmarks_bridges_and_oct", category="00_HD_Landmarks")
    rng = Random(202714)

    # 1. HOUFENG BRIDGE (`厚俸桥`) OVER JINGHA EXPRESSWAY (`G1 京哈高速`) & EAST RETAINING WALL (`C14-HF-F`, `C14-FL-F`, `C14-DT-F` 1:1!)
    #    - South Ramp (`Y in [-4760.0 .. -4592.5]`, `X in [3191.5 .. 3219.4]`):
    #      Toe at `Y = -4760.0` (`Z = 0.04m`) keeps `C14-HF-F` `(3213.54, -4766.27)` on flat `Z = 0.0m` (`> 6.2m` clear!)
    #      East retaining face at `X = 3219.4` keeps `C14-FL-F` `(3225.88)` & `C14-DT-F` `(3225.92)` `6.48m` clear!
    n_sr = 28
    ys_sr = np.linspace(-4760.0, -4592.5, n_sr + 1)
    rcx, rw_r = 3205.45, 27.9
    for i in range(n_sr):
        ya, yb = float(ys_sr[i]), float(ys_sr[i + 1])
        ta, tb = i / n_sr, (i + 1) / n_sr
        za = 0.05 + 6.75 * (ta * ta * (3.0 - 2.0 * ta))
        zb = 0.05 + 6.75 * (tb * tb * (3.0 - 2.0 * tb))
        zm = 0.5 * (za + zb)
        ym = 0.5 * (ya + yb)
        sl = yb - ya
        lm.box((rcx, ym, zm * 0.5), (rw_r, sl + 0.06, zm), p["retaining_conc"])
        lm.beam((rcx, ya, za + 0.03), (rcx, yb, zb + 0.03), rw_r - 1.1, 0.06, p["asphalt_main"])
        # Precast concrete crash parapets + top dark-green/galvanized safety rail
        for wx_p in (rcx - rw_r * 0.5 + 0.28, rcx + rw_r * 0.5 - 0.28):
            lm.beam((wx_p, ya, za + 0.48), (wx_p, yb, zb + 0.48), 0.52, 0.96, p["bridge_conc"])
            lm.beam((wx_p, ya, za + 1.10), (wx_p, yb, zb + 1.10), 0.08, 0.08, p["galv_steel"])
        # Vertical precast concrete panel ribs along East retaining wall `X = 3219.45` (`C14-DT-F` left!)
        for gy_p in (ya + 0.2, ym, yb - 0.2):
            lm.box((3219.44, gy_p, zm * 0.5), (0.14, 0.22, zm), p["bridge_soffit"])
        # Low dark-green dust-mesh planter curb along East service road base (`X = 3220.2`, `4.9m+` clear of `C14-DT-F`!)
        lm.box((3220.15, ym, 0.34), (1.35, sl + 0.04, 0.68), p["dust_mesh_green"])

    # South Bridge Abutment Face at `Y = -4592.5` with Blue `掉头` U-Turn Sign (`C14-DT-F` center-left!)
    abt = lm.child((3218.2, -4592.4, 0.0), math.pi)
    abt.box((0.0, -0.08, 3.1), (0.95, 0.08, 1.35), p["sign_blue"])
    abt.text_3d("掉头", (0.0, -0.15, 3.1), 0.42, p["sign_white"], max_width=0.82, depth=0.03)
    # Conical dark-green junipers along lower ramp shoulder (`C14-FL-F` center-left!)
    for jy_i, jy_p in enumerate((-4712.0, -4706.0, -4700.0)):
        evergreen_cypress(lm.child((3220.2, jy_p, 0.65)), Random(14100 + jy_i), p["bark"], (p["pine0"], p["pine1"]), height=3.8, radius=1.45)

    # Elevated Houfeng Bridge Concrete Box-Girder Viaduct (`Y in [-4592.5 .. -4476.0]`, `Z_deck = 6.80 m`) over Jingha Expressway G1!
    ys_br = np.linspace(-4592.5, -4476.0, 12)
    for i in range(len(ys_br) - 1):
        ya, yb = float(ys_br[i]), float(ys_br[i + 1])
        ym, sl = 0.5 * (ya + yb), yb - ya
        lm.box((rcx, ym, 6.08), (rw_r, sl + 0.08, 1.44), p["bridge_conc"])
        lm.box((rcx, ym, 6.83), (rw_r - 1.0, sl + 0.06, 0.06), p["asphalt_main"])
        for wx_p in (rcx - rw_r * 0.5 + 0.28, rcx + rw_r * 0.5 - 0.28):
            lm.box((wx_p, ym, 7.30), (0.52, sl + 0.08, 0.96), p["bridge_conc"])
    for py_pr in (-4578.0, -4535.0, -4492.0):
        for px_pr in (rcx - 8.2, rcx + 8.2):
            lm.box((px_pr, py_pr, 2.68), (1.7, 1.8, 5.36), p["bridge_conc"])
        lm.box((rcx, py_pr, 5.05), (22.0, 2.1, 0.95), p["bridge_soffit"])

    # North Approach Ramp descending smoothly (`Y in [-4476.0 .. -4348.0]`)
    n_nr = 20
    ys_nr = np.linspace(-4476.0, -4348.0, n_nr + 1)
    for i in range(n_nr):
        ya, yb = float(ys_nr[i]), float(ys_nr[i + 1])
        ta, tb = i / n_nr, (i + 1) / n_nr
        za = 6.80 * (1.0 - ta * ta * (3.0 - 2.0 * ta)) + 0.05
        zb = 6.80 * (1.0 - tb * tb * (3.0 - 2.0 * tb)) + 0.05
        xa = rcx + 22.0 * ta
        xb = rcx + 22.0 * tb
        zm = 0.5 * (za + zb)
        lm.beam((xa, ya, zm * 0.5), (xb, yb, zm * 0.5), rw_r, zm, p["retaining_conc"])
        lm.beam((xa, ya, za + 0.03), (xb, yb, zb + 0.03), rw_r - 1.1, 0.06, p["asphalt_main"])

    # Overhead Blue Highway Directional Sign Gantry on East Service Road (`Y = -4722.0`, `C14-FL-F` center-right 1:1!)
    _highway_cantilever_sign(lm, 3231.5, -4722.0, 0.0, 7.2, "金蝉西路  G1  北", "厚俸街  HOUFENG St", p)
    g1_pl = lm.child((3231.5, -4722.2, 0.15), 0.0)
    g1_pl.box((-0.05, -0.18, 3.65), (1.35, 0.10, 2.15), p["sign_white"])
    g1_pl.box((-0.05, -0.22, 4.35), (0.68, 0.08, 0.42), p["sign_green"])
    g1_pl.text_3d("京哈高速", (-0.05, -0.25, 3.65), 0.28, p["plaza_dark"], max_width=1.15, depth=0.03)

    # 2. HAPPY VALLEY BEIJING (`北京欢乐谷`), OCT GRAND THEATRE (`华侨城大剧院`) & TUSCAN 3-ARCH BRIDGE (`E14_axis`, `E14_facade`, `C14-JB-R`!)
    # Granite entry square (`X in [3040..3188], Y in [-5135..-4985]`)
    lm.box((3116.0, -5060.0, 0.09), (148.0, 152.0, 0.18), p["plaza_stone"])
    # OCT Grand Theatre (`华侨城大剧院`, `(3108.0, -5008.0)`): sweeping curved brushed-silver metallic wave shells + fly-tower!
    oct_th = lm.child((3114.0, -5008.0, 0.18), 0.15)
    oct_th.box((-8.0, 10.0, 14.5), (56.0, 48.0, 29.0), p["joy_white_clere"])
    for wi, (wx_s, wy_s, ww_s, wh_s, wyaw) in enumerate((
        (-16.0, -16.0, 44.0, 19.5, -0.18),
        (14.0, -18.0, 34.0, 17.5, 0.16),
        (34.0, -12.0, 24.0, 15.0, 0.35),
    )):
        sh_w = oct_th.child((wx_s, wy_s, 0.0), wyaw)
        sh_w.box((0.0, 4.0, wh_s * 0.48), (ww_s - 1.5, 10.0, wh_s * 0.92), p["glass_dark"])
        # Curved forward-leaning silver aluminum wave facade!
        for si in range(6):
            z0_w, z1_w = wh_s * si / 6.0, wh_s * (si + 1) / 6.0
            y0_w = -1.6 * math.sin(math.pi * (si / 6.0))
            y1_w = -1.6 * math.sin(math.pi * ((si + 1) / 6.0))
            sh_w.quad((-ww_s * 0.5, y0_w, z0_w), (ww_s * 0.5, y0_w, z0_w), (ww_s * 0.5, y1_w, z1_w), (-ww_s * 0.5, y1_w, z1_w), p["oct_silver_wave"])
    oct_th.child((-10.0, -18.2, 13.5), 0.0).text_3d("华侨城 · 大剧院", (0.0, 0.0, 0.0), 1.95, p["plaza_dark"], max_width=24.0, depth=0.14)

    # Festive carnival drum/mascot plaza sculpture + 4 tall silver flagpoles (`E14_facade` right & `E14_axis` left!)
    lm.box((3154.0, -5048.0, 0.65), (14.0, 10.0, 1.0), p["hedge_barberry"])
    lm.cylinder((3154.0, -5048.0, 1.15), (3154.0, -5048.0, 4.2), 2.2, p["coaster_red"], segments=14, r2=1.4)
    lm.cylinder((3149.5, -5050.5, 1.15), (3149.5, -5050.5, 3.6), 1.5, p["coaster_blue"], segments=12, r2=0.9)
    lm.cylinder((3158.5, -5046.5, 1.15), (3158.5, -5046.5, 3.5), 1.4, p["led_gold"], segments=12, r2=0.8)
    for fy_fl in (-5062.0, -5054.0, -5046.0, -5038.0):
        lm.cylinder((3168.0, fy_fl, 0.18), (3168.0, fy_fl, 18.5), 0.11, p["joy_silver_louver"], segments=8, r2=0.05)

    # Happy Valley Steel Roller-Coaster Vertical Loops & Lost Maya Mountain Peak (`E14_facade` center-left background!)
    lm.cylinder((3012.0, -5068.0, 0.18), (3014.0, -5068.0, 31.0), 14.0, p["stone_tan"], segments=9, r2=2.2)
    for loop_y, loop_r in ((-5082.0, 13.5), (-5056.0, 11.5)):
        n_lp = 20
        for li in range(n_lp):
            a0, a1 = math.tau * li / n_lp, math.tau * (li + 1) / n_lp
            p0_c = (3008.0 + 3.0 * math.sin(a0), loop_y + loop_r * math.cos(a0), 15.0 + loop_r * math.sin(a0))
            p1_c = (3008.0 + 3.0 * math.sin(a1), loop_y + loop_r * math.cos(a1), 15.0 + loop_r * math.sin(a1))
            lm.cylinder(p0_c, p1_c, 0.38, p["coaster_red"], segments=7)
            if li % 4 == 0 and p0_c[2] > 4.0:
                lm.cylinder((p0_c[0], p0_c[1], 0.18), p0_c, 0.24, p["coaster_blue"], segments=6)

    # Mediterranean Tuscan 3-Arch Commercial Pedestrian Bridge (`维吉妮亚小镇跨街连廊`, spanning Jinchan West Rd at `Y = -4974.0`, `Z_soffit = 5.65m`!)
    tbr = lm.child((3211.0, -4974.0, 0.0), 0.0)
    # West & East bridge pier towers + warm ochre/coral Mediterranean arcaded upper gallery (`Z = 5.65..12.8m`)
    for px_tb in (-36.0, -17.5, 17.5, 36.0):
        tbr.box((px_tb, 0.0, 6.2), (6.8, 9.6, 12.4), p["tuscan_coral"] if abs(px_tb) > 25 else p["tuscan_ochre"])
        tbr.prism([(px_tb - 3.9, -5.3), (px_tb + 3.9, -5.3), (px_tb + 3.9, 5.3), (px_tb - 3.9, 5.3)], 12.4, 13.4, p["roof_terracotta"])
    # Main clear-span bridge deck (`x in [-39..+39], Z = 5.65..12.2m`)
    tbr.box((0.0, 0.0, 6.15), (78.0, 8.8, 1.0), p["tuscan_ochre"])
    tbr.box((0.0, 0.0, 11.75), (78.6, 9.4, 0.9), p["tuscan_ochre"])
    tbr.box((0.0, 0.0, 12.45), (79.4, 10.0, 0.5), p["roof_terracotta"])
    for bx_g in (-27.0, -8.8, 0.0, 8.8, 27.0):
        tbr.box((bx_g, 0.0, 8.95), (6.2 if abs(bx_g) > 15 else 2.4, 8.6, 4.7), p["tuscan_ochre"])
    tbr.text_3d("北京欢乐谷 · 华侨城 OCT", (0.0, -4.55, 13.35), 1.35, p["sign_gold_emit"], max_width=26.0, depth=0.14)
    tbr.text_3d("华侨城 · 维吉妮亚小镇", (0.0, 4.55, 13.35), 1.35, p["sign_gold_emit"], max_width=26.0, local_yaw=math.pi, depth=0.14)
    # West Mediterranean Pavilion (`(-44.0, -4976.0)`) & East Tuscan Clock-Tower Village (`(3258.0, -4945.0)`, `C14-JB-R` left!)
    _build_punched_grid_block(lm, 3164.0, -4982.0, 16.0, 22.0, 0.15, 13.5, 4, 5, 4.4, 0.30, 0.30, p["tuscan_ochre"], p["glass_dark"], p["blinds"], rng)
    _build_punched_grid_block(lm, 3256.0, -4935.0, 26.0, 68.0, 0.15, 15.0, 6, 14, 4.8, 0.28, 0.28, p["tuscan_ochre"], p["glass_dark"], p["blinds"], rng)
    clk = lm.child((3246.0, -4912.0, 0.15), 0.0)
    clk.box((0.0, 0.0, 11.5), (8.6, 8.6, 23.0), p["tuscan_coral"])
    clk.prism([(-4.9, -4.9), (4.9, -4.9), (4.9, 4.9), (-4.9, 4.9)], 23.0, 25.2, p["roof_terracotta"])

    # 3. `C14-BD-F` (`Y in [-4375..-4260]`) East Side 2F Brick Retail Row (`酷车小镇` with Festive Red Chinese Lanterns!) + Compound Fence!
    rt_bd = lm.child((3281.0, -4312.0, 0.15), -math.pi * 0.5 + 0.16)
    rt_bd.box((0.0, 0.0, 4.6), (96.0, 16.0, 9.2), p["brick_red"])
    rt_bd.box((0.0, -8.1, 2.2), (92.0, 0.20, 3.8), p["glass_atrium"])
    rt_bd.box((0.0, -7.1, 2.2), (90.0, 1.5, 3.5), p["shop_glow"])
    rt_bd.box((0.0, -8.15, 4.45), (94.0, 0.55, 0.65), p["plaza_dark"])
    for lx_l in np.arange(-42.0, 43.0, 2.4):
        rt_bd.cylinder((float(lx_l), -8.65, 3.65), (float(lx_l), -8.65, 4.05), 0.24, p["sign_red"], segments=10)

    # 4. `C13-ZK-F`, `C13-JN-R` & `C13-CK-F` Hoardings, Brick-Iron Compound Fences & 3-4F Ochre Hipped-Roof Commercial Corner!
    # `C13-ZK-F` East White Real-Estate Hoarding (`X = 3229.0, Y in [-5364..-5288]`)
    for hy_z in np.arange(-5362.0, -5290.0, 8.0):
        lm.box((3229.2, float(hy_z) + 4.0, 1.95), (0.24, 7.85, 3.65), p["hoard_white"] if int(hy_z) % 16 == 0 else p["tuscan_coral"])
    lm.child((3228.95, -5336.0, 2.2), -math.pi * 0.5).text_3d("华瀚福泽街  品质生活新街区", (0.0, 0.0, 0.0), 0.62, p["plaza_dark"], max_width=22.0, depth=0.04)

    # `C13-JN-R` NE Corner 4F Ochre-Stone & Red-Hipped-Roof Commercial Block (`X = 3258, Y = -5228`)
    ne_c = _build_punched_grid_block(lm, 3258.0, -5226.0, 34.0, 44.0, 0.15, 14.8, 7, 9, 3.7, 0.28, 0.28, p["tuscan_ochre"], p["glass_dark"], p["blinds"], rng)
    ne_c.prism([(-17.8, -22.8), (17.8, -22.8), (17.8, 22.8), (-17.8, 22.8)], 14.8, 17.2, p["roof_terracotta"])

    # `C13-CK-F` (`Y ≈ -5277`) South Purple Hoarding (`Y = -5291.5`) + North Brick/Iron Compound Fence (`Y = -5264.5`) + 4F Red-Brick Villas!
    lm.box((3292.0, -5291.8, 1.95), (88.0, 0.26, 3.7), p["hoard_purple"])
    lm.child((3292.0, -5291.55, 2.15), math.pi).text_3d("魅力海湾  生态养生度假城", (0.0, 0.0, 0.0), 0.68, p["sign_white_emit"], max_width=32.0, depth=0.04)
    for fx_ck in np.arange(3250.0, 3355.0, 4.2):
        lm.box((float(fx_ck), -5264.2, 1.25), (0.55, 0.55, 2.35), p["brick_red"])
        lm.box((float(fx_ck) + 2.1, -5264.2, 0.45), (3.65, 0.36, 0.65), p["brick_red"])
        lm.box((float(fx_ck) + 2.1, -5264.2, 1.45), (3.65, 0.06, 1.35), p["fence_iron"])
    for vx_ck in (3274.0, 3308.0, 3340.0):
        vl = _build_punched_grid_block(lm, vx_ck, -5244.0, 24.0, 16.0, 0.15, 14.2, 6, 4, 3.5, 0.32, 0.30, p["brick_red"], p["glass_dark"], p["blinds"], rng)
        vl.prism([(-12.6, -8.6), (12.6, -8.6), (12.6, 8.6), (-12.6, 8.6)], 14.2, 16.6, p["roof_terracotta"])


def build_jinchan_master() -> Dict[str, Any]:
    """Compiles `jinchan-master` (`[2750.0, -5850.0, 3950.0, -3550.0]`) including the 25-30F `富力又一城`
    northern high-rise cluster and syncs to `outputs/ue_scene_packs/districts/jinchan-master/`.
    """
    ir = DistrictIR("jinchan_master")
    p = _make_district_palette(ir, "JCM")
    roads, osm_bldgs = _query_osm_parcel(JINCHAN_MASTER_BOUNDS, margin=75.0)

    x0, y0, x1, y1 = JINCHAN_MASTER_BOUNDS
    pad = 65.0
    world_box = s.box(x0 - pad, y0 - pad, x1 + pad, y1 + pad)

    # 1. Continuous 1.2 x 2.3 km Road Network
    rd_sc = ir.batch("jinchan_roads_and_sidewalks", category="core")
    rd_sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -0.30), (x1 - x0 + 2 * pad + 12.0, y1 - y0 + 2 * pad + 12.0, 0.48), p["subgrade"])

    rbufs = [r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1) for r in roads if not r["bridge"]]
    # Surveyed Jinchan West Rd (main + east/west service lanes), Jinchan South Rd, Jingha Expressway G1, Daliushu Rd & Huagong Rd
    jcw_line = LineString([(3206.0, -5910.0), (3206.0, -4900.0), (3208.0, -4480.0), (3248.0, -4250.0), (3312.0, -4050.0), (3490.0, -3500.0)])
    jcs_line = LineString([(3206.0, -5277.5), (3995.0, -5282.0)])
    g1_line = LineString([(2690.0, -4545.0), (3210.0, -4542.0), (4010.0, -4525.0)])
    dls_line = LineString([(2690.0, -4015.0), (3308.0, -4110.0), (3995.0, -4210.0)])
    rbufs.extend([
        jcw_line.buffer(24.5, cap_style=1, join_style=1),
        jcs_line.buffer(13.5, cap_style=1, join_style=1),
        g1_line.buffer(22.0, cap_style=1, join_style=1),
        dls_line.buffer(14.0, cap_style=1, join_style=1),
    ])
    road_union = s.union_all(rbufs).intersection(world_box).simplify(0.22, preserve_topology=True)
    rd_sc.paint_shapely(road_union, z=0.0, mat=p["asphalt_main"])
    sidewalks = world_box.difference(road_union).simplify(0.25, preserve_topology=True)
    rd_sc.paint_shapely(sidewalks, z=0.15, mat=p["sidewalk"], skirt_z=0.0, skirt_mat=p["curb"])

    # Happy Valley Green Parkland (`X in [2760..3160], Y in [-5260..-4780]`)
    hv_park = s.box(2760.0, -5265.0, 3165.0, -4785.0).difference(road_union.buffer(2.0)).difference(s.box(3035.0, -5140.0, 3188.0, -4980.0))
    rd_sc.paint_shapely(hv_park, z=0.158, mat=p["park_grass"])

    # 2. Bespoke Landmarks, Houfeng Bridge + Retaining Wall, OCT Grand Theatre, Tuscan Bridge & Retail Rows
    _build_jinchan_landmarks_and_bridges(ir, p)

    # 3. Articulated OSM Buildings + `富力又一城` (`Fuli Youyicheng`) 25-30F (`84-98m`) High-Rise Residential Cluster (`N in [-4250..-3580]`)!
    hero_exclude = s.union_all([
        s.box(3035.0, -5135.0, 3185.0, -4960.0),  # OCT Grand Theatre & Plaza
        s.box(3154.0, -5000.0, 3272.0, -4902.0),  # Tuscan Bridge & Clock-tower village
        s.box(3265.0, -4365.0, 3296.0, -4255.0),  # C14-BD-F red-lantern retail row
        s.box(3238.0, -5256.0, 3356.0, -5202.0),  # C13-JN-R / C13-CK-F corner & villas
    ])
    road_keep = road_union.buffer(2.2)

    bldg_sc = ir.batch("jinchan_and_fuli_youyicheng_buildings", category="core")
    occ_polys = [hero_exclude]
    for idx_b, b in enumerate(osm_bldgs):
        if b["id"] in ("w630718939",):
            continue
        cleaned = b["poly"].difference(hero_exclude).difference(road_keep)
        if cleaned.is_empty or cleaned.area < 30.0:
            continue
        cx_b, cy_b = cleaned.centroid.x, cleaned.centroid.y
        area_b = cleaned.area
        nm_b = b["name"]
        lv_tag = str(b["tags"].get("building:levels") or "")
        raw_lv = float(lv_tag) if lv_tag.replace(".", "", 1).isdigit() else 0.0

        # Assign authentic floor heights across Fuli Youyicheng (`N >= -4250`), Beijing OCT (`-5020..-4750`), Zinan (`-4400..-4150`) & Jinchan Nanli (`< -5280`)!
        if "学校" in nm_b or "教学" in nm_b or b["subtype"] == "school":
            h_b = 18.0
            wm, tm = p["brick_red"], p["res_ivory"]
        elif cy_b >= -4140.0:
            # North of Daliushu Rd: `富力又一城` (`Fuli Youyicheng`) 25-30F (`84-98m`) warm-beige & brown residential high-rises!
            h_b = 84.0 + (idx_b % 5) * 3.5 if area_b >= 380.0 else 16.0
            wm, tm = (p["fuli_brown"], p["fuli_beige"]) if idx_b % 2 == 0 else (p["fuli_terracotta"], p["res_ivory"])
        elif -4420.0 <= cy_b < -4140.0 and cx_b < 3240.0:
            # West of Jinchan West Rd (`紫南家园南区` 6F salmon-terracotta & cream walk-ups in `C14-BD-F` right!)
            h_b = 19.5
            wm, tm = p["res_salmon"], p["res_ivory"]
        elif -5010.0 <= cy_b <= -4740.0 and cx_b >= 3245.0:
            # `北京华侨城A区` 26-28F (`84-92m`) dark-brown & white-crowned residential towers (`E14_axis` & `C14-JB-F` right!)
            h_b = 86.0 + (idx_b % 3) * 3.5 if area_b >= 320.0 else 15.0
            wm, tm = p["fuli_brown"], p["res_ivory"]
        elif cy_b <= -5285.0 and cx_b >= 3235.0:
            # `金蝉南里` (`C13-ZK-F` 10-11F front blocks `35m` + `C13-JN-F` 18-24F SE towers `64..78m`!)
            h_b = 35.0 if (-5385.0 <= cy_b <= -5285.0 and cx_b <= 3360.0) else (64.0 + (idx_b % 4) * 4.0)
            wm, tm = p["fuli_beige"], p["fuli_brown"]
        elif raw_lv >= 2:
            h_b = raw_lv * 3.2
            wm, tm = p["fuli_beige"], p["stone_tan"]
        else:
            h_b = 42.0 if area_b >= 650.0 else 19.0
            wm, tm = p["res_ivory"], p["stone_tan"]

        _extrude_articulated_residential_or_office(
            bldg_sc, p, cleaned, h_b, wm, tm,
            is_office=(b["subtype"] == "commercial"),
            with_1f_shops=(abs(cx_b - 3225.0) < 95.0 and h_b <= 45.0),
            seed=15000 + idx_b,
        )
        occ_polys.append(cleaned.buffer(2.0))

    # Synthesize the full `富力又一城` (`Fuli Youyicheng`) A/B/C区 26-30F (`86-98m`) warm-beige & brown residential tower skyline
    # north of `N = -4220..-3590` + `北京华侨城` hero East towers & `金蝉南里` SE high-rises where OSM lacks individual tower polygons!
    occ_union = s.union_all(occ_polys)
    synth_jinchan = [
        # `富力又一城` (`Fuli Youyicheng` A/B/C区 26-30F warm-beige & terracotta-brown tower cluster across `N = -4210..-3610` — directly on the northern horizon of `Pano_C14_JB_F`, `C14-HF-F`, `C14-FL-F`, `C14-DT-F`!)
        (3145.0, -4085.0, 44.0, 20.0, -8.0, 88.0, p["fuli_brown"], p["fuli_beige"]),
        (3210.0, -4040.0, 44.0, 20.0, -8.0, 92.0, p["fuli_terracotta"], p["res_ivory"]),
        (3118.0, -3965.0, 46.0, 21.0, -8.0, 94.0, p["fuli_beige"], p["fuli_brown"]),
        (3195.0, -3945.0, 46.0, 21.0, -8.0, 96.0, p["fuli_brown"], p["fuli_beige"]),
        (3272.0, -3930.0, 46.0, 21.0, -8.0, 90.0, p["fuli_terracotta"], p["res_ivory"]),
        (3392.0, -4065.0, 46.0, 21.0, -8.0, 92.0, p["fuli_brown"], p["fuli_beige"]),
        (3468.0, -4045.0, 46.0, 21.0, -8.0, 95.0, p["fuli_beige"], p["fuli_brown"]),
        (3548.0, -4025.0, 46.0, 21.0, -8.0, 89.0, p["fuli_terracotta"], p["res_ivory"]),
        (3365.0, -3910.0, 48.0, 22.0, -8.0, 96.0, p["fuli_brown"], p["fuli_beige"]),
        (3448.0, -3890.0, 48.0, 22.0, -8.0, 98.0, p["fuli_beige"], p["fuli_brown"]),
        (3535.0, -3875.0, 48.0, 22.0, -8.0, 92.0, p["fuli_terracotta"], p["res_ivory"]),
        (3625.0, -3895.0, 46.0, 21.0, -8.0, 88.0, p["fuli_brown"], p["fuli_beige"]),
        (3165.0, -3815.0, 48.0, 22.0, -6.0, 94.0, p["fuli_terracotta"], p["res_ivory"]),
        (3258.0, -3795.0, 48.0, 22.0, -6.0, 97.0, p["fuli_brown"], p["fuli_beige"]),
        (3355.0, -3775.0, 48.0, 22.0, -6.0, 95.0, p["fuli_beige"], p["fuli_brown"]),
        (3555.0, -3745.0, 48.0, 22.0, -6.0, 93.0, p["fuli_brown"], p["fuli_beige"]),
        (3295.0, -3665.0, 48.0, 22.0, -5.0, 92.0, p["fuli_terracotta"], p["res_ivory"]),
        (3415.0, -3655.0, 48.0, 22.0, -5.0, 96.0, p["fuli_beige"], p["fuli_brown"]),
        # 1F–2F Fuli Youyicheng Neighborhood Retail Podiums along Daliushu Rd
        (3415.0, -4128.0, 96.0, 16.0, -8.0, 10.5, p["plaza_dark"], p["stone_tan"]),
        (3168.0, -4088.0, 88.0, 15.0, -8.0, 10.5, p["plaza_dark"], p["stone_tan"]),
        # SE High-Rise Towers behind `酷车小镇` (`C14-BD-F` left horizon at `Y = -4470..-4390`!)
        (3368.0, -4442.0, 38.0, 22.0, 0.0, 86.0, p["fuli_brown"], p["fuli_beige"]),
        (3428.0, -4446.0, 38.0, 22.0, 0.0, 88.0, p["fuli_beige"], p["fuli_brown"]),
        (3488.0, -4450.0, 38.0, 22.0, 0.0, 85.0, p["fuli_terracotta"], p["res_ivory"]),
        # `北京华侨城A区` Prominent 28F Brown Towers (`E14_axis` & `C14-JB-F` upper-right!)
        (3282.0, -4858.0, 36.0, 22.0, 0.0, 92.0, p["fuli_brown"], p["res_ivory"]),
        (3336.0, -4856.0, 36.0, 22.0, 0.0, 90.0, p["fuli_brown"], p["res_ivory"]),
        (3292.0, -4922.0, 34.0, 22.0, 0.0, 88.0, p["fuli_terracotta"], p["res_ivory"]),
        # `金蝉南里 / 翠城` SE 20-24F High-Rise Cluster (`C13-JN-F` left skyline!)
        (3272.0, -5455.0, 46.0, 20.0, 0.0, 72.0, p["fuli_beige"], p["fuli_brown"]),
        (3338.0, -5462.0, 46.0, 20.0, 0.0, 76.0, p["fuli_beige"], p["fuli_brown"]),
        (3276.0, -5535.0, 48.0, 20.0, 0.0, 74.0, p["res_ivory"], p["fuli_brown"]),
        (3348.0, -5545.0, 48.0, 20.0, 0.0, 78.0, p["fuli_beige"], p["fuli_brown"]),
        (3282.0, -5625.0, 48.0, 20.0, 0.0, 72.0, p["fuli_terracotta"], p["res_ivory"]),
    ]
    for si, (sx_t, sy_t, sw_t, sd_t, sang, sh_t, swm, stm) in enumerate(synth_jinchan):
        sp = _rect_poly(sx_t, sy_t, sw_t, sd_t, sang).difference(road_keep).difference(occ_union)
        if not sp.is_empty and sp.area >= 150.0:
            _extrude_articulated_residential_or_office(
                bldg_sc, p, sp, sh_t, swm, stm,
                is_office=False, with_1f_shops=(sh_t <= 14.0), seed=16500 + si,
            )
            occ_union = occ_union.union(sp.buffer(2.0))

    # 4. Jinchan West Rd Corridor Streetscape: Guardrails, Median Shrubs, Zebra Crosswalks, Utility/Lamp Poles & Winter Trees!
    st = ir.batch("jinchan_streetscape_and_foliage", category="core")
    cyc_pal = p["cycle_pal"]

    # Green Iron Mesh Bike-Lane Guardrails (`E14_axis`, `E14_facade`, `C13-JN-F`, `C14-HF-F`) — all >= 6.0m from every camera!
    _green_mesh_guardrail(st, (3193.2, -5260.0), (3193.2, -4918.0), p)
    _green_mesh_guardrail(st, (3193.2, -4870.0), (3193.2, -4755.0), p)
    # White Rounded-Top Bike-Lane Guardrails (`C14-JB-R`, `C14-FL-F`, `C14-DT-F`, `C13-CK-F`) — all >= 4.75m from every camera!
    _white_arch_guardrail(st, (3191.5, -4875.0), (3191.5, -4775.0), p, detailed=True)
    _white_arch_guardrail(st, (3230.7, -4765.0), (3230.7, -4596.0), p, detailed=True)
    _white_arch_guardrail(st, (3265.2, -4370.0), (3265.2, -4250.0), p, detailed=False)
    # `C13-CK-F` (`eye=[3307.06, -5277.69]`) south white center guardrail at `Y = -5282.6` (`4.91m` south -> safe & dead-on!)
    _white_arch_guardrail(st, (3244.0, -5282.6), (3362.0, -5282.8), p, detailed=True)

    # Center Manicured Shrub Medians (`E14_axis`, `C13-ZK-F`, `C13-JN-F/R`, `C14-BD-F`!)
    st.beam((3207.8, -5820.0, 0.42), (3207.8, -5294.0, 0.42), 2.1, 0.78, p["hedge_green"])
    st.beam((3207.8, -5260.0, 0.42), (3207.8, -4992.0, 0.42), 2.1, 0.78, p["hedge_barberry"])
    st.beam((3207.8, -4872.0, 0.42), (3207.8, -4776.0, 0.42), 1.9, 0.74, p["hedge_green"])
    # `C14-BD-F` (`(3257.47, -4262.29)` looking South `188°`) chevron gore markings + shrub median nose at `(3252.5, -4318.0)`!
    st.beam((3249.0, -4348.0, 0.42), (3253.2, -4308.0, 0.42), 2.2, 0.78, p["hedge_green"])
    evergreen_cypress(st.child((3252.8, -4310.5, 0.15)), Random(17001), p["bark"], (p["pine0"], p["pine1"]), height=4.4, radius=1.55)
    for gy_ch in np.arange(-4305.0, -4272.0, 4.2):
        st.box((3254.2, float(gy_ch), 0.012), (2.4, 0.42, 0.008), p["paint_white"], local_yaw=0.45)
        st.box((3255.6, float(gy_ch), 0.012), (2.4, 0.42, 0.008), p["paint_white"], local_yaw=-0.45)

    # Wide Intersection Zebra Crosswalks & Lane Lines (`C14-JB-F` at `Y=-4890`, `C13-JN-R` at `Y=-5265`!)
    _paint_zebra_crosswalk(st, 3207.5, -4890.0, 38.0, 4.8, 0.0, p)
    _paint_zebra_crosswalk(st, 3207.5, -5264.0, 36.0, 4.6, 0.0, p)
    _paint_dashed_line(st, (3207.8, -5820.0), (3207.8, -5294.0), (-9.8, -6.4, -3.2, 3.2, 6.4, 9.8), p)
    _paint_dashed_line(st, (3207.8, -5258.0), (3207.8, -4900.0), (-9.8, -6.4, -3.2, 3.2, 6.4, 9.8), p)
    _paint_dashed_line(st, (3248.0, -4340.0), (3312.0, -4050.0), (-6.6, -3.3, 3.3, 6.6), p)

    # Galvanized Telecom Monopole (`C13-JN-F` right!), Traffic Signal Gantries & Double-Arm Streetlights!
    st.cylinder((3190.8, -5246.0, 0.15), (3190.8, -5246.0, 26.5), 0.44, p["galv_steel"], segments=12, r2=0.26)
    _highway_cantilever_sign(st, 3192.2, -5034.0, math.pi, 7.4, "金蝉西路", "欢乐谷景区  京哈高速", p)
    for ly_jc in range(-5800, -4780, 40):
        if not (-5292 <= ly_jc <= -5260) and not (-4918 <= ly_jc <= -4880):
            _double_arm_lamp(st, 3207.8, float(ly_jc), math.pi * 0.5, p)
    for ly_rmp in range(-4750, -4480, 38):
        _double_arm_lamp(st, 3218.5, float(ly_rmp), math.pi * 0.5, p, single=True)
    for ly_n in range(-4340, -3580, 44):
        nx_c = jcw_line.interpolate(jcw_line.project(s.Point(3300.0, float(ly_n)))).x
        _double_arm_lamp(st, nx_c, float(ly_n), math.pi * 0.5, p)
    # Utility telecom poles along East sidewalk (`C14-FL-F` & `C14-JB-F`!)
    for uy_p in range(-4920, -4580, 45):
        st.cylinder((3237.5, float(uy_p), 0.15), (3237.5, float(uy_p), 9.6), 0.15, p["wood_pole"], segments=8, r2=0.10)

    # Parked Shared Bikes (`E14_facade` & `C14-JB-R`) + Dense Roadside Winter Street Trees!
    b_cols = (cyc_pal["yellow_bike"], cyc_pal["cyan_bike"], cyc_pal["blue_bike"])
    for bi_e, by_e in enumerate(np.arange(-5115.0, -5075.0, 1.35)):
        shared_cycle(st.child((3187.8, float(by_e), 0.15), 0.25), cyc_pal, b_cols[bi_e % 3])

    cam_jc = [
        (3199.96, -5047.75), (3199.82, -5089.46), (3199.30, -5229.01), (3218.90, -5321.48),
        (3218.71, -5368.07), (3307.06, -5277.69), (3199.43, -4905.40), (3198.50, -4845.26),
        (3213.54, -4766.27), (3225.88, -4748.61), (3225.92, -4611.99), (3257.47, -4262.29),
    ]
    t_idx = 0
    for ty_s in range(-5810, -4595, 13):
        if -5290 <= ty_s <= -5260 or -4912 <= ty_s <= -4876:
            continue
        for tx_s in (3190.2, 3234.5):
            if all(math.hypot(tx_s - cx, ty_s - cy) >= 6.2 for cx, cy in cam_jc):
                near_c = -5420 <= ty_s <= -4595
                _winter_tree(st, tx_s, float(ty_s), 0.15, p, 18000 + t_idx, scale=1.08, fine=near_c)
                t_idx += 1
    # Dense overhanging winter street trees along `金蝉南路` (`C13-CK-F`!)
    for tx_ck in range(3242, 3920, 11):
        for ty_ck in (-5266.2, -5289.8):
            if all(math.hypot(float(tx_ck) - cx, ty_ck - cy) >= 6.2 for cx, cy in cam_jc):
                _winter_tree(st, float(tx_ck), ty_ck, 0.15, p, 19000 + t_idx, scale=1.18, fine=(tx_ck <= 3380))
                t_idx += 1
    # Northern Jinchan West Rd / Daliushu Rd / Huagong Rd / Fuli Youyicheng winter trees (`Y in [-4450..-3580]`)
    for ty_n in range(-4450, -3580, 13):
        pt_n = jcw_line.interpolate(jcw_line.project(s.Point(3300.0, float(ty_n))))
        for dx_n in (-26.5, 26.5):
            tx_n, ty_nv = pt_n.x + dx_n, float(ty_n)
            if all(math.hypot(tx_n - cx, ty_nv - cy) >= 6.5 for cx, cy in cam_jc) and not road_union.contains(s.Point(tx_n, ty_nv)):
                _winter_tree(st, tx_n, ty_nv, 0.15, p, 19600 + t_idx, scale=1.06, fine=True)
                t_idx += 1
    for tx_dl in range(2820, 3880, 18):
        if 3255 <= tx_dl <= 3355:
            continue
        dy_c = -4015.0 + (tx_dl - 2690.0) * (-195.0 / 1305.0)
        for dy_off in (-16.5, 16.5):
            tx_d, ty_d = float(tx_dl), dy_c + dy_off
            if all(math.hypot(tx_d - cx, ty_d - cy) >= 6.5 for cx, cy in cam_jc) and not road_union.contains(s.Point(tx_d, ty_d)):
                _winter_tree(st, tx_d, ty_d, 0.15, p, 20400 + t_idx, scale=1.02, fine=True)
                t_idx += 1
    # Evergreen pines/spruces along Happy Valley west side (`C13-JN-F` & `C13-JN-R`!)
    for idx_pn, py_pn in enumerate(range(-5260, -5140, 12)):
        evergreen_cypress(st.child((3182.0, float(py_pn), 0.16)), Random(19900 + idx_pn), p["bark"], (p["pine0"], p["pine1"]), height=8.4, radius=2.3)

    # Write & Sync `jinchan-master`
    pkg_name = "jinchan-master"
    ver_pkg = REV_DIR / pkg_name
    if (ver_pkg / "core").exists():
        shutil.rmtree(ver_pkg / "core")
    sec_stats = ir.write_section(ver_pkg / "core")
    assign_meta = {
        "job": pkg_name,
        "place": "东四环外金蝉西路与富力又一城1.2x2.3km高精连片包（金蝉南北走廊/富力又一城25-30F高层住宅群/厚俸桥挡墙/华侨城大剧院欢乐谷/沿街底商与林荫街景）",
        "version": REV_SUBDIR,
        "bounds_xy_m": JINCHAN_MASTER_BOUNDS,
        "origin_enu_m": [200.0, 0.0, 0.0],
    }
    views_meta = [
        {"id": "Pano_E14_axis", "eye": [3199.96, -5047.753, 2.48], "hfov": 86.0},
        {"id": "Pano_C14_JB_F", "eye": [3199.434, -4905.398, 2.32], "hfov": 91.6},
        {"id": "Pano_C14_DT_F", "eye": [3225.917, -4611.986, 2.32], "hfov": 91.6},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_meta, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)
    return sec_stats
