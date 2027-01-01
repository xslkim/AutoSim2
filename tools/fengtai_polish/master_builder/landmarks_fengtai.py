"""Layer 2 of South & West Beijing (`BeijingFengtai`) 5-Layer Reconstruction:
Bespoke 1:1 Streetview- & OSM-Calibrated Hero Landmarks, BRT1 Island Stations,
Trolleybus Catenary Overhead Network, Pedestrian Footbridges & Corporate Gateways
(`landmarks_fengtai.py`).

All geometry is authored directly in global Guomao ENU meters (`origin_wgs84 = [39.9105, 116.4565]`),
using Non-Nanite translucent `curtain_glass` / `clear_glass` / `storefront_glass` backed 0.45 m behind
by multi-tone daytime office blind cores & concrete floor slabs (zero hollow or black cores!).

Package 1 — `fengtai-abp-master` (`build_abp_master_landmarks`):
  1. Fengke Rd Twin Skyscraper Canyon (`丰科路摩天写字楼峡谷`):
     - Fengtai Wanda Plaza (`丰科万达广场`): curved silver-and-champagne pleated 5F mall podium,
       giant NW corner LED screen, 3D storefronts, 16F `万达广场` hotel slab, white-gridded C-block & 92m office tower,
       plus Metro Line 9 Fengtai Science Park Station (`地铁丰台科技园站`) entrance canopies (`F03-FK-F/R`, `F03-WH-F`).
     - Jinfeng Energy Center (`金丰能源中心`): SW 12F white-silver vertical-mullion cube with upper-south rectangular
       recessed sky-window notch (`F03-FK-F/R`), mid-east 11F stone-fin tower with navy banner & forecourt (`S18_axis`),
       and NE cream-stone gridded headquarters (`w1201832687`).
     - Hanwei International Plaza (`汉威国际广场` Zones 2/3/4) & Nuode Center (`诺德中心`): crisp silver-blue & charcoal
       glass curtain-wall cubes, Zone 4 bright terracotta-red `4 / 汉威国际` monolith pylon (`F03-WH-R`, `F03-YZ-R`),
       and 22F (`82m`) horizontal-banded Nuode Center skyscraper (`S18_axis`, `F03-ZD-F`).
     - China Railway Construction Group HQ (`中国中铁建工集团` `w432044726`): monumental cream-stone colonnaded
       headquarters + rooftop red lattice sign + 15F north-west wing (`F03-ZD-F`).
  2. Fengtai ABP Headquarters Matrix (`丰台总部基地独栋矩阵`):
     - Detached 6-9 story brown/cream dry-hung stone & dark-glass corporate cubes, NW corner `永和大王` grey-white
       pavilion & wooden terrace fence (`F04-AB-F/R`), SW red monolith & canopy (`S18_facade`), Zone 9 North Security
       Gatehouse + Building 8 (`南四环西路188号九区 8`, `F04-MG-F/R`), and Guangchang S 2nd Rd East corporate forecourt,
       white dome, internal visitor parking loop & stone-lion recessed portal (`F04-QT-F/R`).

Package 2 — `nanyuan-xingong-master` (`build_nyxg_master_landmarks`):
  3. Beijing Huaifang Xingong Wanda Plaza & Metro Hub (`北京槐房万达广场与新宫站门户`):
     - Huaifang Wanda Plaza (`w705955724`): NW rounded terracotta-louvered overhanging rotunda + LED display + `STARBUCKS`,
       sweeping silver-grey pleated louver brow & diamond-lattice Gate 2 (`S17_facade`, `F05-XG-F/R`), 3D Golden Street
       (`槐房金街`) pavilion & skybridge, East sunken underground parking ramp (`蓝顶 P 地下停车场`) + striped masonry +
       NE open square pavilion tower (`镂空方亭角塔`, `F05-DM-F/R`), and SW orange curved IMAX fascia (`F05-NK-R`).
     - Metro Line 4/19 Xingong Station Exit B (`地铁新宫站 B口`) light blue-grey pavilion & north stepped portal (`F05-XL-F/R`),
       east transit bus shelters (`S17_axis`), south beige brick wall & corner pier (`F05-NK-F/R`), and west white wall + 18F slabs.
  4. South Central Axis Nanyuan Rd BRT1 Corridor (`南中轴南苑路BRT1走廊`):
     - 3 enclosed cobalt-blue & silver BRT1 island stations (`和义农场站`, `久敬庄站`, `和义南站`) with glass screen doors.
     - Continuous 2.1 km dual-wire overhead trolleybus catenary masts, cross-arms & twin contact wires.
     - Cross-street pedestrian footbridges (`N=-10521` with central terracotta median stair into BRT north portal,
       and `N=-11000` south of Heyi supermarket).
     - Heyi 3F Supermarket Plaza (`w882311976`, `S16_facade`, `F02-HY-F/R`) + north 6F red-brown gable residential slab
       with sky-blue `中青嘉业地产` corner shop, plus Heyi Dongli 6F coral-red & white residential slabs + `中国邮政` shops.
     - At-grade industrial railway spur crossing (`N≈-10368`, `F01-TL-F`, `F01-JM-F/R`) with embedded steel rails & X-crossbuck
       flashing signal posts, peach compound gate (`F01-JM`), cream ceramic-tile fan-medallion compound wall (`F01-BK`),
       Jiujingzhuang green hoarding & lattice power tower (`F06-DK`), and International E-Commerce Plaza (`国际电商大厦`, `F06-BF`).
"""

from __future__ import annotations

import math
from math import cos, hypot, pi, radians, sin
from random import Random
import sqlite3
from types import SimpleNamespace
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.polygon import orient

from beijing_assets.storefront import display as storefront_display

from .bev_plan import OSM_SQLITE


def make_fengtai_landmark_palette(ir: Any) -> SimpleNamespace:
    def m(name: str, col: str, kind: str = "plain", rough: float = 0.52, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.4) -> int:
        return ir.mat(name, col, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    return SimpleNamespace(
        # Non-Nanite Translucent Curtain, Clear & Storefront Glasses
        glass_ice=m("丰台·冰银蓝高透幕墙_curtain_glass", "#7398b2", "curtain_glass", rough=0.06, metal=0.45),
        glass_cyan=m("丰台·汉威青蓝幕墙_curtain_glass", "#5d88a0", "curtain_glass", rough=0.06, metal=0.44),
        glass_sapphire=m("丰台·诺德深蓝灰幕墙_curtain_glass", "#466278", "curtain_glass", rough=0.07, metal=0.43),
        glass_abp=m("丰台·总部基地茶褐灰幕墙_curtain_glass", "#4c5c60", "curtain_glass", rough=0.08, metal=0.38),
        glass_station=m("丰台·地铁与BRT站房清玻_clear_glass", "#8cb0be", "clear_glass", rough=0.05, metal=0.08),
        glass_shop=m("丰台·首层商业超白橱窗_storefront_glass", "#96b8c4", "storefront_glass", rough=0.04, metal=0.06),
        # Recessed Daytime Multi-Tone Office Blinds & Floor Slabs (0.45m behind glass — zero black voids!)
        blinds=[
            m("室内·日间办公百叶暖白_plaster", "#d0d4d8", "plaster", rough=0.72),
            m("室内·日间办公百叶浅米_plaster", "#d7d0c3", "plaster", rough=0.74),
            m("室内·日间办公中蓝灰_plaster", "#8696a4", "plaster", rough=0.70),
            m("室内·日间办公深影灰_plaster", "#5a6775", "plaster", rough=0.76),
        ],
        floor_slab=m("室内·混凝土层间楼板_concrete", "#747c84", "concrete", rough=0.74, tile_m=2.8),
        lobby_warm=m("室内·商业大堂暖光顶", "#ffefd2", "plain", rough=0.22, emit=3.0),
        lobby_wall=m("室内·商业浅米内衬墙_stone", "#dfd5c3", "stone", rough=0.52, tile_m=2.0),
        wood_counter=m("室内·实木展台_plaster", "#7a5c43", "plaster", rough=0.60),
        # Metals, Louvers & Structural Mullions
        alu_bright=m("金属·阳极氧化亮银竖梃_alu", "#d8dee4", "metal", rough=0.24, metal=0.80),
        alu_silver=m("金属·万达银灰百叶铝板_alu", "#bcc4cc", "metal", rough=0.30, metal=0.66),
        alu_champagne=m("金属·丰科万达香槟金铝板_alu", "#cbbba0", "metal", rough=0.32, metal=0.52),
        alu_mid=m("金属·天桥与站棚银灰钢板_alu", "#95a0aa", "metal", rough=0.36, metal=0.56),
        steel_dark=m("金属·深炭灰幕墙钢龙骨_alu", "#2e343c", "metal", rough=0.40, metal=0.58),
        cat_steel=m("金属·电车接触网镀锌灰杆_alu", "#7e868f", "metal", rough=0.38, metal=0.68),
        cat_wire=m("金属·无轨电车双接触线_alu", "#2a2e33", "metal", rough=0.36, metal=0.74),
        rail_steel=m("金属·道口平交钢轨_alu", "#5c6066", "metal", rough=0.34, metal=0.78),
        # ABP Stones, Wanda Terracotta & Masonry
        abp_brown=m("石材·总部基地深褐干挂石铝_stone", "#594941", "stone", rough=0.50, tile_m=2.0),
        abp_taupe=m("石材·总部基地暖棕灰石材_stone", "#7b695d", "stone", rough=0.56, tile_m=2.2),
        wanda_terracotta=m("陶板·槐房万达赤陶红折面_stone", "#a4543e", "stone", rough=0.50, tile_m=1.8),
        wanda_imax_orange=m("陶板·万达IMAX暖橙弧面_paint", "#c66338", "paint", rough=0.38, metal=0.14),
        wanda_stripe_dk=m("石材·万达北东段深灰条石_stone", "#5b6066", "stone", rough=0.62, tile_m=2.0),
        wanda_stripe_lt=m("石材·万达北东段浅灰条石_stone", "#989da3", "stone", rough=0.58, tile_m=2.0),
        stone_cream=m("石材·中铁与电商暖米莱姆石_stone", "#d8ccb8", "stone", rough=0.54, tile_m=2.2),
        stone_white=m("石材·金丰浅白竖向石翼_stone", "#e2e0da", "stone", rough=0.50, tile_m=2.0),
        granite_dark=m("石材·芝麻黑基座花岗岩_stone", "#4a4d52", "stone", rough=0.58, tile_m=2.0),
        granite_light=m("石材·广场浅灰花岗岩_granite", "#b5b2ab", "granite_02", rough=0.60, tile_m=2.0),
        xingong_exit_blue=m("石材·地铁新宫站浅蓝灰墙_stone", "#9fb2bf", "stone", rough=0.52, tile_m=1.8),
        wood_slat=m("木材·总部基地深褐木格栅_plaster", "#724b35", "plaster", rough=0.68),
        # Residential & Compound Walls (Nanyuan Heyi & Xingong)
        res_coral=m("墙面·和义东里珊瑚红山墙_brick", "#c27362", "brick", rough=0.74, tile_m=1.5),
        res_brick_red=m("墙面·和义红褐砖墙_brick", "#864137", "brick", rough=0.76, tile_m=1.5),
        res_white=m("墙面·和义住宅封闭白阳台_plaster", "#e4e1d8", "plaster", rough=0.70, tile_m=2.2),
        wall_peach=m("墙面·和义东里浅橘粉院墙_plaster", "#d9a98e", "plaster", rough=0.74, tile_m=2.0),
        wall_cream_tile=m("墙面·南苑东侧浅米瓷砖院墙_stone", "#dfd3be", "stone", rough=0.48, tile_m=1.4),
        wall_white=m("墙面·槐房西路白灰院墙_plaster", "#e5e3dc", "plaster", rough=0.68, tile_m=2.4),
        mall_white=m("墙面·和义超市白色铝塑板_paint", "#e5e7ea", "paint", rough=0.42, metal=0.12),
        pier_conc=m("桥梁·天桥清水混凝土_concrete", "#aaa69e", "concrete", rough=0.74, tile_m=2.6),
        stair_terracotta=m("桥梁·天桥中分带红褐梯墙_plaster", "#9c5b46", "plaster", rough=0.70),
        roof_dark=m("屋面·平屋顶防水卷材_roof", "#4a4e54", "roof", rough=0.84, tile_m=3.6),
        # BRT1 Cobalt Blue, Signage, Hoarding & Street Props
        brt_blue=m("快速公交·BRT1标准钴蓝腰板_paint", "#1664b8", "paint", rough=0.32, metal=0.18),
        brt_blue_dk=m("快速公交·BRT1深蓝凹框_paint", "#0f498c", "paint", rough=0.38, metal=0.22),
        brt_trim_gold=m("快速公交·BRT1檐口暖黄边带_paint", "#daa82c", "paint", rough=0.38),
        sign_navy=m("标识·北京地铁标准深蓝_sign", "#153d73", "paint", rough=0.30),
        traffic_blue=m("标识·市政交通指路蓝_sign", "#17509a", "paint", rough=0.32),
        sign_cyan=m("标识·辅路天青蓝牌_sign", "#2b86cc", "paint", rough=0.34),
        sign_red=m("商业·万达与汉威高亮红_sign", "#c82426", "paint", rough=0.28, emit=0.42),
        hanwei_red=m("标识·汉威四区橙红精神堡垒_paint", "#c93b28", "paint", rough=0.34),
        post_green=m("商业·中国邮政与超市翠绿_sign", "#1b6b3e", "paint", rough=0.34, emit=0.20),
        estate_blue=m("商业·和义转角地产亮蓝_sign", "#1a74b8", "paint", rough=0.34, emit=0.20),
        sign_gold=m("商业·暖金立体发光字_sign", "#f0c45a", "metal", rough=0.26, metal=0.45, emit=0.80),
        sign_white=m("标识·高亮立体白字_sign", "#f8f7f2", "plain", rough=0.24, emit=0.70),
        led_blue=m("商业·万达转角高清LED巨幕", "#285ca4", "plain", rough=0.22, emit=1.15),
        poster_warm=m("商业·时尚暖色巨幅灯箱", "#dba890", "plain", rough=0.32, emit=0.55),
        hoard_green=m("市政·深绿施工围挡_hoard", "#1f5839", "plain", rough=0.58, tile_m=1.3),
        hoard_purple=m("市政·丰科路深紫围挡", "#3b2b3d", "paint", rough=0.60),
        haz_yellow=m("市政·警示黄_haz", "#e8b422", "paint", rough=0.38),
        haz_black=m("市政·警示黑_haz", "#202328", "paint", rough=0.48),
        ac_white=m("构件·白色空调外机盒", "#dcdad2", "paint", rough=0.44, metal=0.14),
        hedge_green=m("景观·修剪黄杨绿篱_leaf", "#325228", "leaf", rough=0.78),
        turf_winter=m("景观·北方早春暖草坪_grass", "#757852", "grass", rough=0.86, tile_m=3.5),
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
    mull_pitch: float = 2.5,
    fin_depth: float = 0.26,
    horizontal_brows: bool = False,
    seed: int = 101,
) -> None:
    """Extrude an arbitrary polygon as a Non-Nanite glass curtain-wall tower with 0.45m recessed daytime blinds & floor slabs."""
    rng = Random(seed)
    poly = orient(poly.simplify(0.20, preserve_topology=True), sign=1.0)
    h = z1 - z0
    if h <= 1.0 or poly.is_empty:
        return

    core_p = poly.buffer(-0.45, join_style=2)
    if core_p.is_empty or not isinstance(core_p, Polygon):
        core_p = poly.buffer(-0.22, join_style=2)
    if not core_p.is_empty:
        n_bands = max(2, int(round(h / floor_h)))
        dz = (h - 0.25) / n_bands
        slab_p = poly.buffer(-0.14, join_style=2)
        for bi in range(n_bands):
            zb0 = z0 + 0.10 + bi * dz
            zb1 = zb0 + dz
            b_mat = m.blinds[(bi + rng.randrange(2)) % len(m.blinds)]
            scope.extrude_shapely(core_p, zb0, zb1 - 0.18, wall_mat=b_mat, top_mat=m.roof_dark if bi == n_bands - 1 else None)
            if not slab_p.is_empty:
                scope.extrude_shapely(slab_p, zb1 - 0.18, zb1, wall_mat=m.floor_slab, top_mat=None)

    scope.extrude_shapely(poly, z0, z1 - 0.28, wall_mat=glass_mat, top_mat=m.roof_dark)

    sp_ring = poly.buffer(0.06, join_style=2)
    brow_ring = poly.buffer(0.30 if horizontal_brows else 0.09, join_style=2)
    zf = z0 + floor_h
    fl_i = 1
    while zf < z1 - 0.8:
        use_brow = horizontal_brows and (fl_i % 2 == 0)
        scope.extrude_shapely(brow_ring if use_brow else sp_ring, zf - 0.15, zf + 0.14, wall_mat=spandrel_mat, top_mat=mull_mat if use_brow else None)
        zf += floor_h
        fl_i += 1
    scope.extrude_shapely(poly.buffer(0.22, join_style=2), z1 - 0.55, z1 + 0.24, wall_mat=mull_mat, top_mat=mull_mat)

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
    shop_seed_base: int = 1,
) -> None:
    """Row of 3D clear-glass storefronts with warm lit interiors, counters & 3D Chinese signage along local X (facing -Y)."""
    n_s = len(shops)
    if n_s == 0 or span < 3.0:
        return
    pitch = span / n_s
    scope.box((0.0, 2.95, z_base + 0.5 * room_h), (span - 0.2, 0.24, room_h), m.lobby_wall)
    scope.box((0.0, 1.55, z_base + 0.04), (span - 0.2, 2.85, 0.08), m.granite_light)
    scope.box((0.0, 1.30, z_base + room_h - 0.14), (span - 0.6, 0.45, 0.08), m.lobby_warm)

    tones = (m.sign_red, m.traffic_blue, m.post_green, m.stone_white)
    for idx, (label, fascia_mat, txt_mat) in enumerate(shops):
        uc = -0.5 * span + (idx + 0.5) * pitch
        scope.box((uc - 0.5 * pitch + 0.15, 0.80, z_base + 0.5 * room_h), (0.30, 1.75, room_h), m.granite_dark)
        _pane(scope, uc, 0.08, z_base + 0.18, pitch - 0.36, room_h - 0.95, m.glass_shop)
        scope.box((uc, 0.04, z_base + 0.10), (pitch - 0.34, 0.16, 0.20), m.granite_dark)
        for dm in (-0.22, 0.22):
            scope.box((uc + dm * pitch, 0.05, z_base + 0.5 * (room_h - 0.8)), (0.06, 0.10, room_h - 0.95), m.steel_dark)
        storefront_display(
            scope.child((uc, 0.42, z_base + 0.08), 0.0),
            min(4.8, pitch - 0.8),
            shop_seed_base + idx,
            m.steel_dark,
            m.lobby_warm,
            m.wood_counter,
            tones,
        )
        fz = z_base + room_h - 0.34
        scope.box((uc, -0.14, fz), (pitch - 0.10, 0.36, 0.92), fascia_mat)
        scope.box((uc, -0.33, fz + 0.47), (pitch - 0.06, 0.08, 0.06), m.alu_bright)
        if label:
            scope.text_3d(label, (uc, -0.35, fz), 0.44, txt_mat, max_width=pitch * 0.84, depth=0.04)


def _subway_entrance_pavilion(scope: Any, x: float, y: float, yaw: float, station_name: str, exit_code: str, m: SimpleNamespace) -> None:
    """Standard modern Beijing Subway steel-and-glass entrance canopy pavilion (`地铁丰台科技园站`)."""
    sp = scope.child((x, y, 0.15), yaw)
    sp.box((0.0, 0.0, 0.22), (5.8, 9.6, 0.44), m.granite_dark)
    # Rear & side glass walls with dark steel portal frames (`Z = 0.44..3.85 m`)
    for px in (-2.65, 2.65):
        for py in (-4.4, -1.5, 1.5, 4.4):
            sp.box((px, py, 2.15), (0.20, 0.20, 3.45), m.steel_dark)
        _pane(sp.child((px, 0.0, 0.0), -pi * 0.5 if px < 0 else pi * 0.5), 0.0, 0.0, 0.45, 8.6, 3.15, m.glass_station)
    _pane(sp.child((0.0, 4.45, 0.0), pi), 0.0, 0.0, 0.45, 5.1, 3.15, m.glass_station)
    # Cantilevered silver-rimmed dark canopy roof (`Z = 3.85..4.35 m`)
    sp.box((0.0, -0.35, 4.02), (6.4, 10.6, 0.36), m.steel_dark)
    sp.box((0.0, -0.35, 4.24), (6.55, 10.75, 0.12), m.alu_bright)
    sp.box((0.0, -5.66, 4.02), (6.4, 0.14, 0.46), m.sign_navy)
    sp.text_3d(f"地铁{station_name}  {exit_code}", (0.0, -5.75, 4.02), 0.34, m.sign_white, max_width=5.6, depth=0.03)
    # Freestanding Beijing Subway vertical totem pillar beside entrance
    sp.box((-3.75, -4.6, 2.15), (0.72, 0.28, 4.30), m.sign_navy)
    sp.text_3d(exit_code, (-3.75, -4.76, 3.55), 0.42, m.sign_white, max_width=0.58, depth=0.03)


# ============================================================================
# PACKAGE 1 (`fengtai-abp-master`): FENGKE SKYSCRAPER CANYON & ABP HQ MATRIX
# ============================================================================

def _build_fengke_skyscraper_canyon(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    fk = ir.batch("abp_hero_fengke_canyon", category="core")

    # ------------------------------------------------------------------
    # 1. FENGTAI WANDA PLAZA (`丰科万达广场`, `E in [-14083..-13866], N in [-9863..-9631]`)
    #    Calibrated to `F03-FK-F` (right), `F03-FK-R` (mid-left), and `F03-WH-F` (right)!
    # ------------------------------------------------------------------
    wanda_mall_pts = [
        (-14082.5, -9746.0),
        (-13866.0, -9746.0),
        (-13866.0, -9632.0),
        (-14062.0, -9632.0),
        (-14074.5, -9636.5),
        (-14082.5, -9648.0),
    ]
    wanda_mall_poly = orient(Polygon(wanda_mall_pts), sign=1.0)
    # Base granite plinth & 5F champagne-silver vertical-pleated faceted commercial podium (`Z = 0.15..24.6 m`)
    fk.extrude_shapely(wanda_mall_poly, 0.15, 5.4, wall_mat=m.granite_dark, top_mat=None)
    fk.extrude_shapely(wanda_mall_poly, 5.4, 24.6, wall_mat=m.alu_champagne, top_mat=m.roof_dark)
    fk.extrude_shapely(wanda_mall_poly.buffer(0.28, join_style=2), 23.8, 24.8, wall_mat=m.alu_bright, top_mat=m.alu_silver)

    # Rhythmic vertical metallic silver & champagne triangular pleated fins along West & North mall facades!
    for wy_f in np.arange(-9742.0, -9650.0, 3.2):
        fk.box((-14082.8, float(wy_f), 14.8), (0.65, 1.15, 18.4), m.alu_silver if int(wy_f) % 2 == 0 else m.alu_bright, local_yaw=0.22)
    for wx_f in np.arange(-14058.0, -13874.0, 3.6):
        fk.box((float(wx_f), -9631.7, 14.8), (1.20, 0.65, 18.4), m.alu_silver if int(wx_f) % 2 == 0 else m.alu_bright, local_yaw=0.18)

    # Chamfered NW Corner Giant Curved LED Screen & `万达广场 WANDA PLAZA` Signage (`F03-FK-F` right!)
    nw_led = fk.child((-14074.0, -9641.5, 0.0), radians(-128.0))
    nw_led.box((0.0, -0.35, 13.8), (19.6, 0.48, 8.2), m.steel_dark)
    nw_led.box((0.0, -0.62, 13.8), (18.6, 0.08, 7.4), m.led_blue)
    nw_led.text_3d("丰科万达广场 · 智慧生活中心", (0.0, -0.68, 14.2), 1.05, m.sign_white, max_width=16.8, depth=0.06)
    nw_led.text_3d("万达广场 WANDA PLAZA", (0.0, -0.55, 21.8), 1.65, m.sign_red, max_width=18.5, depth=0.14)

    # Continuous 1F 3D Storefronts along Fengke Rd East (`E = -14082.6`, facing West `-X` -> `yaw = -pi/2`)
    _storefront_strip(
        fk.child((-14082.6, -9698.0, 0.0), -pi * 0.5),
        84.0, 0.15, 5.0,
        [("万达广场 1号门", m.sign_red, m.sign_white), ("STARBUCKS 星巴克", m.steel_dark, m.sign_gold),
         ("UNIQLO 优衣库", m.sign_red, m.sign_white), ("HUAWEI 华为旗舰", m.steel_dark, m.sign_white),
         ("HEYTEA 喜茶", m.stone_white, m.steel_dark), ("万达影城 IMAX", m.sign_navy, m.sign_gold),
         ("海底捞火锅", m.sign_red, m.sign_white)],
        m,
        shop_seed_base=10,
    )

    # South-West 16F (`64m`) Wanda Hotel/Office Slab with Red `万达广场` Crown Sign (`F03-WH-F` upper-right!)
    wanda_sw_slab = sbox(-14078.0, -9858.0, -14034.0, -9800.0)
    _extrude_curtain_polygon_tower(fk, wanda_sw_slab, 0.15, 64.5, m.glass_sapphire, m.alu_champagne, m.steel_dark, m, floor_h=3.85, mull_pitch=3.2, horizontal_brows=True, seed=201)
    fk.child((-14078.3, -9829.0, 61.2), -pi * 0.5).text_3d("万达广场", (0.0, -0.35, 0.0), 2.85, m.sign_red, max_width=24.0, depth=0.20)

    # Mid-South 11F (`45m`) White-Gridded Wanda C-Tower (`F03-WH-F` center-right!) & 90m Main Wanda Skyscraper (`w1243647051`)
    wanda_c_cube = sbox(-14078.0, -9790.0, -14028.0, -9748.0)
    _extrude_curtain_polygon_tower(fk, wanda_c_cube, 0.15, 45.5, m.glass_ice, m.stone_white, m.stone_white, m, floor_h=3.8, mull_pitch=3.4, horizontal_brows=True, seed=202)
    wanda_main_tw = sbox(-14022.0, -9842.0, -13972.0, -9768.0)
    _extrude_curtain_polygon_tower(fk, wanda_main_tw, 0.15, 92.0, m.glass_ice, m.alu_bright, m.alu_silver, m, floor_h=4.0, mull_pitch=2.5, seed=203)

    # Metro Line 9 Fengtai Science Park Station (`地铁丰台科技园站`) Entrance Canopies (`F03-FK-F` right foreground!)
    _subway_entrance_pavilion(fk, -14088.8, -9668.0, 0.0, "丰台科技园站", "C口", m)
    _subway_entrance_pavilion(fk, -14088.5, -9572.0, pi, "丰台科技园站", "B口", m)
    _subway_entrance_pavilion(fk, -14149.5, -9656.0, 0.0, "丰台科技园站", "D口", m)

    # ------------------------------------------------------------------
    # 2. JINFENG ENERGY CENTER (`金丰能源中心`, `E in [-14084..-13992], N in [-9556..-9398]`)
    #    - SW Hero 12F White-Silver Vertical-Fin Cube with Upper-South Rectangular Recessed Sky-Window (`F03-FK-F` & `F03-FK-R`!)
    #    - Mid-East 11F Vertical Stone-Fin Tower with Navy 2F/3F Banner & 3D Storefronts (`S18_axis` right!)
    # ------------------------------------------------------------------
    fk.box((-14062.0, -9498.0, 0.17), (52.0, 126.0, 0.06), m.turf_winter)
    # SW Cube (`E in [-14083..-14026], N in [-9554..-9508], Z = 46.5m`) with upper-south recessed sky-window (`Z in [31..40]`)!
    jf_sw_base = sbox(-14083.0, -9554.0, -14026.0, -9508.0)
    jf_sw_notch = sbox(-14056.0, -9554.5, -14031.0, -9546.0)
    _extrude_curtain_polygon_tower(fk, jf_sw_base, 0.15, 31.0, m.glass_sapphire, m.stone_white, m.steel_dark, m, floor_h=3.85, mull_pitch=2.2, fin_depth=0.34, seed=210)
    _extrude_curtain_polygon_tower(fk, jf_sw_base.difference(jf_sw_notch), 31.0, 40.2, m.glass_sapphire, m.stone_white, m.steel_dark, m, floor_h=3.85, mull_pitch=2.2, fin_depth=0.34, seed=211)
    _extrude_curtain_polygon_tower(fk, jf_sw_base, 40.2, 46.8, m.glass_sapphire, m.stone_white, m.steel_dark, m, floor_h=3.3, mull_pitch=2.2, fin_depth=0.34, seed=212)

    # Mid-East Hero Tower (`E in [-14083..-14026], N in [-9496..-9444], Z = 41.5m`, `S18_axis` prominent right!)
    jf_nw = sbox(-14083.0, -9496.0, -14026.0, -9444.0)
    _extrude_curtain_polygon_tower(fk, jf_nw, 4.8, 41.5, m.glass_sapphire, m.stone_white, m.steel_dark, m, floor_h=3.75, mull_pitch=2.25, fin_depth=0.36, seed=213)
    _storefront_strip(
        fk.child((-14083.1, -9470.0, 0.0), -pi * 0.5),
        48.0, 0.15, 4.65,
        [("金丰能源中心", m.sign_navy, m.sign_white), ("瑞幸咖啡 luckin", m.sign_navy, m.sign_white),
         ("园区智慧展厅", m.steel_dark, m.sign_gold), ("便利蜂 24h", m.wanda_imax_orange, m.sign_white)],
        m,
        shop_seed_base=25,
    )
    # Prominent Dark-Navy 2F/3F Corporate Banner Board on West Facade (`S18_axis` right & `F03-FK-R` left!)
    jf_bn = fk.child((-14083.5, -9470.0, 0.0), -pi * 0.5)
    jf_bn.box((0.0, -0.16, 9.8), (36.0, 0.28, 6.4), m.stone_white)
    jf_bn.box((0.0, -0.32, 9.8), (34.4, 0.10, 5.6), m.sign_navy)
    jf_bn.text_3d("科技创新 · 绿色智慧能源总部中心", (0.0, -0.40, 9.8), 0.92, m.sign_white, max_width=31.0, depth=0.06)

    # NE Cream-Stone Gridded Headquarters (`w1201832687`, `E in [-14045..-13880], N in [-9429..-9398], Z = 48m`)
    jf_ne = osm_polys.get("w1201832687", sbox(-14045.0, -9429.0, -13880.0, -9398.0))
    _extrude_curtain_polygon_tower(fk, jf_ne, 0.15, 48.0, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=3.8, mull_pitch=3.6, horizontal_brows=True, seed=215)

    # ------------------------------------------------------------------
    # 3. CHINA RAILWAY CONSTRUCTION GROUP HQ (`中国中铁建工集团`, `w432044726`, `F03-ZD-F` right!)
    # ------------------------------------------------------------------
    # Symmetrical warm-cream dry-hung stone colonnade block facing Fengke Rd (`E in [-14062..-13880], N in [-9325..-9245], Z = 42m`)
    # + 15F (`56m`) NW high-rise tower (`E in [-14062..-14012], N in [-9242..-9192]`)!
    cr_main = sbox(-14062.0, -9324.0, -13880.0, -9246.0)
    fk.extrude_shapely(cr_main, 0.15, 4.8, wall_mat=m.granite_dark, top_mat=None)
    _extrude_curtain_polygon_tower(fk, cr_main, 4.8, 42.5, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=3.75, mull_pitch=3.5, fin_depth=0.45, horizontal_brows=True, seed=220)
    # Rooftop Red Lattice Corporate Sign facing WSW toward Fengke Rd (`F03-ZD-F` upper-right!)
    cr_sign = fk.child((-14062.2, -9285.0, 44.2), -pi * 0.5)
    cr_sign.box((0.0, 0.25, 0.0), (42.0, 0.30, 3.2), m.alu_mid)
    cr_sign.text_3d("中国中铁建工集团", (0.0, 0.0, 0.0), 2.15, m.sign_red, max_width=38.0, depth=0.18)

    cr_nw_tw = sbox(-14062.0, -9243.0, -14010.0, -9190.0)
    _extrude_curtain_polygon_tower(fk, cr_nw_tw, 0.15, 56.5, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=3.75, mull_pitch=3.4, horizontal_brows=True, seed=221)

    # ------------------------------------------------------------------
    # 4. HANWEI INTERNATIONAL PLAZA ZONES 2/3/4 (`汉威国际广场`) & NUODE CENTER (`诺德中心`)
    # ------------------------------------------------------------------
    # A) Zone 4 (`汉威国际四区`, SW of Waihuan West Rd `N <= -9904`) + Iconic 15.8m Orange-Red `4` Monolith (`F03-WH-R` & `F03-YZ-R` left!)
    hw_z4_front = sbox(-14218.0, -9962.0, -14162.0, -9906.0)
    _extrude_curtain_polygon_tower(fk, hw_z4_front, 0.15, 54.0, m.glass_ice, m.alu_bright, m.alu_silver, m, floor_h=3.9, mull_pitch=2.4, seed=230)
    # Giant Terracotta-Red Monolith Pylon with White `4` at `(-14155.8, -9902.2)`!
    py4 = fk.child((-14155.8, -9902.2, 0.15), radians(15.0))
    py4.box((0.0, 0.0, 7.9), (3.4, 1.15, 15.8), m.hanwei_red)
    py4.text_3d("4", (0.0, -0.62, 12.6), 3.10, m.sign_white, max_width=2.8, depth=0.18)
    py4.text_3d("汉威国际", (0.0, -0.62, 8.6), 0.72, m.steel_dark, max_width=2.9, depth=0.08)
    py4.text_3d("4", (0.0, 0.62, 12.6), 3.10, m.sign_white, local_yaw=pi, max_width=2.8, depth=0.18)
    py4.text_3d("汉威国际", (0.0, 0.62, 8.6), 0.72, m.steel_dark, local_yaw=pi, max_width=2.9, depth=0.08)

    # B) Zone 3 (`汉威国际三区`, NW of Waihuan West Rd `N in [-9865..-9640]`, `F03-WH-F` left, `F03-WH-R`/`YZ-R` center, `F03-FK-F` left!)
    z3_cubes = [
        (sbox(-14222.0, -9864.0, -14162.0, -9820.0), 54.5, m.glass_ice, 232),
        (sbox(-14224.0, -9806.0, -14162.0, -9754.0), 56.5, m.glass_cyan, 233),
        (sbox(-14222.0, -9738.0, -14162.0, -9694.0), 52.0, m.glass_ice, 234),
        (sbox(-14222.0, -9682.0, -14162.0, -9638.0), 50.0, m.glass_sapphire, 235),
    ]
    for poly_z3, hz3, gmat_z3, sd_z3 in z3_cubes:
        _extrude_curtain_polygon_tower(fk, poly_z3, 0.15, hz3, gmat_z3, m.alu_bright, m.alu_silver, m, floor_h=3.9, mull_pitch=2.4, seed=sd_z3)
    fk.child((-14161.7, -9762.0, 52.5), pi * 0.5).text_3d("H 汉威国际", (0.0, -0.25, 0.0), 1.95, m.steel_dark, max_width=14.0, depth=0.14)

    # C) Zone 2 & Nuode Center (`汉威二区 & 诺德中心`, `N in [-9528..-9250]`, `S18_axis` left, `F03-FK-R` right, `F03-ZD-F` left!)
    # Roadside purple hoarding & green dust-mesh berm (`N in [-9508..-9420]`, `S18_axis` left foreground)
    fk.box((-14151.8, -9464.0, 1.35), (0.35, 88.0, 2.40), m.hoard_purple)
    fk.box((-14157.0, -9472.0, 2.15), (7.5, 68.0, 4.00), m.hoard_green)

    z2_cubes = [
        (sbox(-14222.0, -9526.0, -14164.0, -9490.0), 44.5, m.glass_ice, False, 240),
        (sbox(-14220.0, -9466.0, -14164.0, -9426.0), 40.5, m.glass_sapphire, False, 241),
        (sbox(-14226.0, -9410.0, -14162.0, -9366.0), 22.5, m.glass_sapphire, True, 242),
        # Soaring 22-Story (`82.5m`) Horizontal-Banded Nuode Center Landmark Skyscraper north of Auto Museum S Rd (`S18_axis` & `F03-ZD-F` left!)
        (sbox(-14224.0, -9328.0, -14160.0, -9266.0), 82.5, m.glass_sapphire, True, 243),
    ]
    for poly_z2, hz2, gmat_z2, hb_z2, sd_z2 in z2_cubes:
        _extrude_curtain_polygon_tower(fk, poly_z2, 0.15, hz2, gmat_z2, m.alu_bright, m.alu_silver, m, floor_h=3.8, mull_pitch=2.5, horizontal_brows=hb_z2, seed=sd_z2)


def _build_abp_hq_cube(
    scope: Any,
    m: SimpleNamespace,
    cx: float,
    cy: float,
    wx: float,
    dy: float,
    n_floors: int,
    *,
    yaw_deg: float = -26.0,
    roof_sign: str = "",
    sign_mat: int | None = None,
    plaque_nw: str = "",
    recessed_portal_west: bool = False,
    seed: int = 300,
) -> None:
    """Signature 6-9 story Fengtai ABP detached corporate headquarters cube (`总部基地独栋楼`)."""
    b = scope.child((cx, cy, 0.0), radians(yaw_deg))
    fh = 3.65
    z_base = 7.40  # 1-2F dark-brown stone base (`F04-MG-F/R` & `F04-QT-F/R`!)
    z_top = z_base + (n_floors - 2) * fh
    hx, hy = 0.5 * wx, 0.5 * dy

    # 1-2F dark-brown dry-hung stone & recessed glass colonnade plinth (`Z = 0.15..7.40 m`)
    b.box((0.0, 0.0, 0.30), (wx + 0.5, dy + 0.5, 0.45), m.granite_dark)
    b.box((0.0, 0.0, 0.5 * (0.45 + z_base)), (wx - 1.1, dy - 1.1, z_base - 0.45), m.glass_abp)
    b.box((0.0, 0.0, 0.5 * (0.45 + z_base)), (wx - 2.1, dy - 2.1, z_base - 0.55), m.blinds[seed % len(m.blinds)])
    b.box((0.0, 0.0, z_base - 0.32), (wx + 0.18, dy + 0.18, 0.64), m.abp_brown)
    for sx in (-1.0, -0.34, 0.34, 1.0):
        for sy in (-1.0, 1.0):
            b.box((sx * (hx - 0.45), sy * (hy - 0.45), 0.5 * z_top), (0.92, 0.92, z_top), m.abp_brown)

    # Double-height recessed corporate entrance portal + stone lions on West (-X) face (`F04-QT-F/R`!)
    if recessed_portal_west:
        b.box((-hx - 0.75, 0.0, 3.85), (1.7, 7.6, 0.42), m.stone_cream)
        for py_l in (-3.2, 3.2):
            b.box((-hx - 0.55, py_l, 1.95), (0.62, 0.62, 3.65), m.stone_cream)
            # Pair of white stone guardian lions (`白石狮`, `F04-QT-F/R`!)
            b.box((-hx - 1.45, py_l * 0.72, 0.45), (0.55, 0.42, 0.60), m.stone_white)
            b.cylinder((-hx - 1.45, py_l * 0.72, 0.75), (-hx - 1.45, py_l * 0.72, 1.18), 0.20, m.stone_white, segments=8)

    # 3F..Top Gridded Curtain-Wall Cube with Daytime Blinds & Concrete Floor Slabs
    cube_poly = sbox(-hx, -hy, hx, hy)
    _extrude_curtain_polygon_tower(b, cube_poly, z_base, z_top, m.glass_abp, m.abp_brown, m.abp_taupe, m, floor_h=fh, mull_pitch=2.5, fin_depth=0.22, seed=seed)

    # Stepped Top-Floor Penthouse Crown (`顶层内退与机械冠顶`)
    b.box((-0.08 * wx, 0.04 * dy, z_top + 1.45), (0.68 * wx, 0.66 * dy, 2.90), m.abp_taupe)
    b.box((-0.08 * wx, 0.04 * dy, z_top + 2.95), (0.71 * wx, 0.69 * dy, 0.22), m.abp_brown)

    if plaque_nw:
        b.box((-hx + 1.8, hy + 0.08, 5.8), (3.2, 0.14, 1.05), m.sign_red)
        b.text_3d(plaque_nw, (-hx + 1.8, hy + 0.18, 5.8), 0.34, m.sign_white, local_yaw=pi, max_width=2.9, depth=0.03)

    if roof_sign and sign_mat is not None:
        b.box((0.0, -hy + 0.25, z_top + 1.25), (0.74 * wx, 0.16, 1.85), m.steel_dark)
        b.text_3d(roof_sign, (0.0, -hy + 0.10, z_top + 1.25), 1.15, sign_mat, max_width=0.70 * wx, depth=0.09)


def _build_abp_headquarters_matrix(ir: Any, m: SimpleNamespace) -> None:
    abp = ir.batch("abp_hero_headquarters_matrix", category="core")

    # ------------------------------------------------------------------
    # 1. WAIHUAN WEST RD x GUANGCHANG SOUTH 2ND RD INTERSECTION (`S18_facade`, `F04-AB-F`, `F04-AB-R`)
    # ------------------------------------------------------------------
    # A) NW Corner 1-Story Grey-White Companion Retail Gatehouse (`永和大王` + East Entrance Gable Wall + Dark-Brown Wood Fence, `F04-AB-F/R`!)
    nw_pav = abp.child((-15188.5, -9805.8, 0.15), radians(-26.0))
    nw_pav.box((0.0, 0.0, 2.25), (14.8, 8.6, 4.50), m.stone_white)
    nw_pav.box((0.0, 0.0, 4.56), (15.1, 8.9, 0.22), m.steel_dark)
    for wx_p in (-4.4, -0.8, 3.0):
        _pane(nw_pav, wx_p, -4.34, 0.45, 2.7, 2.75, m.glass_shop)
    # Red `永和大王` fascia on SW corner (`F04-AB-F` center!) & clean grey-white East gable entrance wall (`x = +7.4`)
    nw_pav.box((-4.4, -4.42, 3.65), (5.2, 0.24, 0.92), m.sign_red)
    nw_pav.text_3d("永和大王", (-4.4, -4.56, 3.65), 0.48, m.sign_white, max_width=4.6, depth=0.04)
    _pane(nw_pav.child((7.44, -1.2, 0.0), pi * 0.5), 0.0, 0.0, 0.35, 3.2, 2.65, m.glass_shop)
    # Recessed wooden terrace fence & low brown campus entry wall along Guangchang S 2nd Rd west edge
    nw_pav.box((-1.0, -6.2, 0.52), (17.5, 0.26, 0.92), m.wood_slat)
    nw_pav.box((9.2, -1.8, 1.35), (2.8, 0.45, 2.60), m.abp_brown)

    # NW Behind-Gatehouse Detached 6-7F ABP Cubes with Clear Inter-Building Spacing (`凤凰医疗` + West Neighbors, `F04-AB-F/R`!)
    _build_abp_hq_cube(abp, m, -15198.0, -9783.0, 22.5, 20.0, 6, yaw_deg=-26.0, roof_sign="凤凰医疗集团", sign_mat=m.sign_red, seed=301)
    _build_abp_hq_cube(abp, m, -15229.0, -9768.0, 22.5, 20.0, 7, yaw_deg=-26.0, seed=302)
    _build_abp_hq_cube(abp, m, -15260.0, -9753.0, 23.0, 20.5, 7, yaw_deg=-26.0, roof_sign="总部科创大厦", sign_mat=m.traffic_blue, seed=303)

    # B) SW Quadrant (`S18_facade` left & `F04-AB-R` left): Glazed Service Canopy + Red 8m Monolith + 9F `三峡` Tower + 7F Cubes
    sw_can = abp.child((-15216.0, -9835.0, 0.15), radians(-24.0))
    sw_can.box((0.0, 0.0, 4.35), (17.5, 9.8, 0.58), m.stone_white)
    sw_can.box((0.0, 0.0, 4.58), (17.7, 10.0, 0.22), m.sign_red)
    for cx_p in (-6.5, -2.2, 2.2, 6.5):
        sw_can.cylinder((cx_p, -3.5, 0.0), (cx_p, -3.5, 4.08), 0.20, m.stone_white, segments=10)
    # Tall Bright-Red ABP Campus Totem (`红色园区标识碑`, `(-15203.5, -9826.5)`)
    abp.box((-15203.5, -9826.5, 4.15), (1.90, 0.65, 8.00), m.sign_red, local_yaw=0.25)
    abp.text_3d("ABP 总部基地", (-15203.5, -9826.9, 6.10), 0.38, m.sign_white, local_yaw=0.25, max_width=1.7, depth=0.04)

    _build_abp_hq_cube(abp, m, -15232.0, -9801.0, 24.0, 22.0, 9, yaw_deg=-62.0, roof_sign="中国三峡", sign_mat=m.traffic_blue, seed=305)
    _build_abp_hq_cube(abp, m, -15245.0, -9845.0, 25.0, 22.0, 7, yaw_deg=-62.0, roof_sign="华电重工", sign_mat=m.sign_red, seed=306)
    _build_abp_hq_cube(abp, m, -15195.0, -9880.0, 24.5, 21.5, 7, yaw_deg=-25.0, seed=307)

    # C) NE Quadrant (`w365300137` corner + wood-slat garden wall, `S18_facade` right!)
    _build_abp_hq_cube(abp, m, -15137.5, -9802.0, 26.5, 22.5, 7, yaw_deg=-25.0, roof_sign="ABP 总部大厦", sign_mat=m.sign_red, seed=308)
    ws = abp.child((-15157.0, -9817.5, 0.15), radians(-20.0))
    ws.box((0.0, 0.0, 1.65), (12.8, 0.42, 3.30), m.wood_slat)
    ws.text_3d("总部基地 · 企业花园", (0.0, -0.26, 1.75), 0.46, m.sign_white, max_width=8.5, depth=0.04)

    # ------------------------------------------------------------------
    # 2. GUANGCHANG S 2ND RD EAST FORECOURT, WHITE DOME & VISITOR PARKING (`F04-QT-F`, `F04-QT-R`)
    # ------------------------------------------------------------------
    # Boom-barrier island, blue-white directory sign, black-and-white flat-roof guardhouse & white dome (`(-15117, -9766)`)
    qt_gate = abp.child((-15120.5, -9762.5, 0.15), radians(-28.0))
    qt_gate.box((0.0, 0.0, 0.55), (1.1, 3.6, 1.10), m.steel_dark)
    qt_gate.beam((0.0, 1.4, 0.95), (0.0, 5.4, 0.95), 0.08, 0.10, m.sign_white)
    qt_gate.box((1.2, -1.6, 1.15), (2.4, 0.18, 1.75), m.traffic_blue)
    qt_gate.text_3d("总部基地五区 · 访客停车", (1.2, -1.72, 1.25), 0.24, m.sign_white, max_width=2.1, depth=0.02)
    # Black-and-white flat-roof guardhouse + white geodesic dome on south side (`F04-QT-F` right & `F04-QT-R` right!)
    qt_gate.box((2.4, -5.8, 1.45), (3.4, 2.8, 2.90), m.stone_white)
    qt_gate.box((2.4, -5.8, 2.75), (3.6, 3.0, 0.42), m.steel_dark)
    qt_gate.cylinder((6.2, -7.2, 0.0), (6.2, -7.2, 2.2), 3.1, m.stone_white, segments=16, r2=2.2)
    qt_gate.cylinder((6.2, -7.2, 2.2), (6.2, -7.2, 3.3), 2.2, m.stone_white, segments=16, r2=0.4)
    # Gentle lawn berm between road & internal visitor parking ring
    abp.box((-15111.0, -9756.0, 0.24), (11.0, 32.0, 0.20), m.turf_winter, local_yaw=radians(62.0))
    abp.box((-15114.0, -9757.0, 0.48), (1.1, 26.0, 0.52), m.hedge_green, local_yaw=radians(62.0))

    # Twin 6-7F ABP Brown HQ Buildings facing West across internal loop drive (`丰台科技园建设发展` with stone lions!)
    _build_abp_hq_cube(
        abp, m, -15089.0, -9746.0, 23.0, 21.0, 7, yaw_deg=62.0,
        roof_sign="丰台科技园建设发展", sign_mat=m.traffic_blue, recessed_portal_west=True, seed=312,
    )
    _build_abp_hq_cube(
        abp, m, -15104.0, -9774.0, 22.5, 20.5, 6, yaw_deg=62.0,
        roof_sign="威瑞信达科技", sign_mat=m.traffic_blue, seed=313,
    )

    # ------------------------------------------------------------------
    # 3. ABP ZONE 9 NORTH SECURITY GATE & BUILDING 8 (`F04-MG-F`, `F04-MG-R` at `(-15001.5, -9872.5)`)
    # ------------------------------------------------------------------
    # Triangulated between `F04-MG-F` (-15012.7, -9858.6, hdg 138°) & `F04-MG-R` (-14990.5, -9863.3, hdg 232°)!
    mg = abp.child((-15001.5, -9872.2, 0.12), radians(-11.0))
    # Central safety island + Red-Eave Black-Framed Glass Security Booth (`红檐黑框玻璃门岗亭`)
    mg.box((0.0, 0.0, 0.08), (2.4, 5.4, 0.16), m.granite_light)
    mg.box((0.0, -0.4, 1.42), (1.95, 2.55, 2.68), m.steel_dark)
    for sx_g in (-0.99, 0.99):
        _pane(mg.child((sx_g, -0.4, 0.0), -pi * 0.5 if sx_g < 0 else pi * 0.5), 0.0, 0.0, 0.72, 2.15, 1.65, m.glass_station)
    _pane(mg.child((0.0, 0.89, 0.0), pi), 0.0, 0.0, 0.72, 1.65, 1.65, m.glass_station)
    mg.box((0.0, -0.4, 2.86), (2.22, 2.85, 0.34), m.sign_red)
    # Boom barrier card-reader pedestals, red entry/charging indicator totems & west exit low white metal fence
    for sgn_b in (-1.0, 1.0):
        mg.box((sgn_b * 1.05, 1.65, 0.62), (0.28, 0.28, 1.15), m.steel_dark)
        mg.beam((sgn_b * 1.15, 1.65, 0.98), (sgn_b * 4.2, 1.65, 0.98), 0.07, 0.09, m.sign_white)
    mg.box((1.05, 2.35, 0.88), (0.52, 0.16, 1.55), m.sign_red)
    mg.text_3d("入口", (1.05, 2.45, 1.10), 0.22, m.sign_white, local_yaw=pi, max_width=0.44, depth=0.02)
    mg.box((-5.2, 1.95, 0.45), (3.6, 0.08, 0.78), m.sign_white)

    # Building 8 (`南四环西路188号九区 8`, immediately SE of gatehouse at `(-14981.5, -9883.0)`) + Western Row Cubes!
    _build_abp_hq_cube(abp, m, -14981.5, -9883.0, 22.0, 20.0, 6, yaw_deg=-11.0, plaque_nw="南四环西路188号九区 8", seed=320)
    _build_abp_hq_cube(abp, m, -15022.5, -9878.5, 21.5, 19.5, 6, yaw_deg=-11.0, seed=321)
    _build_abp_hq_cube(abp, m, -15054.0, -9872.0, 21.5, 19.5, 6, yaw_deg=-11.0, seed=322)
    # Continuous trimmed low boxwood hedge separating Zone 9 cubes from wide stone sidewalk
    abp.beam((-15068.0, -9859.0, 0.52), (-15009.0, -9870.2, 0.52), 0.85, 0.72, m.hedge_green)
    abp.beam((-14994.0, -9872.6, 0.52), (-14952.0, -9880.5, 0.52), 0.85, 0.72, m.hedge_green)


def build_abp_master_landmarks(ir: Any) -> Dict[str, int]:
    m = make_fengtai_landmark_palette(ir)
    osm_polys = _load_osm_polygons(["w813742172", "w1243647051", "w1201832687", "w432044726"])
    _build_fengke_skyscraper_canyon(ir, m, osm_polys)
    _build_abp_headquarters_matrix(ir, m)
    lm_faces = sum(buf.num_faces for buf in ir.buffers)
    return {"landmark_batches": len(ir.buffers), "landmark_faces": lm_faces, "osm_hero_loaded": len(osm_polys)}


# ============================================================================
# PACKAGE 2 (`nanyuan-xingong-master`): HUAIFANG WANDA HUB & NANYUAN BRT1 AXIS
# ============================================================================

def _build_xingong_wanda_and_metro_hub(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    xg = ir.batch("nyxg_hero_huaifang_wanda_hub", category="core")

    # ------------------------------------------------------------------
    # 1. BEIJING HUAIFANG WANDA PLAZA (`北京槐房万达广场`, true OSM `w705955724`, `E in [-8214..-7940], N in [-10967..-10730]`)
    #    1:1 calibrated to `S17_facade`, `F05-XG-F/R`, `F05-DM-F/R`, `F05-XL-F/R`, and `F05-NK-R`!
    # ------------------------------------------------------------------
    wanda_poly = osm_polys.get(
        "w705955724",
        Polygon([
            (-8214.01, -10752.22), (-8213.03, -10851.51), (-8102.20, -10850.43), (-8101.06, -10967.20),
            (-7940.02, -10965.91), (-7941.71, -10772.08), (-7978.52, -10729.72), (-8145.08, -10731.37),
        ]),
    )
    # Main east-central 4-5F mall mass (`E in [-8102..-7940], N in [-10967..-10730]`)
    east_body = wanda_poly.intersection(sbox(-8102.5, -10968.0, -7939.0, -10729.0))
    if not east_body.is_empty:
        xg.extrude_shapely(east_body, 0.15, 20.4, wall_mat=m.wanda_stripe_dk, top_mat=m.roof_dark)

    # A) West & North-West Monumental Wing (`E in [-8214..-8124], N in [-10852..-10731]`, `S17_facade` & `F05-XG-F/R`!)
    # 1F-2F Double-Height Dark-Mullioned Clear-Glass Colonnade (`STARBUCKS COFFEE` + Gate 2, `Z = 0.15..9.8 m`)
    west_podium = sbox(-8213.5, -10851.0, -8124.0, -10731.5)
    xg.extrude_shapely(west_podium.buffer(-1.8), 0.15, 9.8, wall_mat=m.lobby_wall, top_mat=m.floor_slab)
    xg.extrude_shapely(west_podium, 0.15, 9.8, wall_mat=m.glass_shop, top_mat=None)

    # North Gate #2 Elevation along Huaifang South Rd (`N = -10731.2`, facing North `+Y` -> `yaw = pi` so local -Y faces +Y North!)
    ng2 = xg.child((-8168.5, -10731.2, 0.0), pi)
    _storefront_strip(
        ng2, 84.0, 0.15, 5.2,
        [("麦当劳 McDonald's", m.steel_dark, m.sign_gold), ("槐房万达广场 2号门", m.sign_red, m.sign_white),
         ("STARBUCKS 星巴克", m.steel_dark, m.sign_white), ("周大福珠宝", m.sign_red, m.sign_gold),
         ("优衣库 UNIQLO", m.sign_red, m.sign_white), ("喜茶 HEYTEA", m.stone_white, m.steel_dark)],
        m,
        shop_seed_base=40,
    )
    # Dark structural columns under Gate 2 & Starbucks (`F05-XG-F/R`!)
    for ux_c in (-36.0, -24.0, -12.0, 0.0, 12.0, 24.0, 36.0):
        ng2.box((ux_c, -0.25, 4.9), (0.85, 0.85, 9.6), m.steel_dark)
    # Glazed 3F-4F graphic curtain wall + Left white diamond-lattice trapezoidal portal (`S17_facade` center-left!)
    _pane(ng2, -8.0, -0.15, 9.8, 52.0, 9.4, m.glass_ice)
    ng2.box((-6.0, -0.26, 13.8), (22.0, 0.12, 6.8), m.poster_warm)
    ng2.prism([(-38.0, -0.45), (-18.0, -0.45), (-22.0, 0.35), (-35.0, 0.35)], 0.15, 11.2, m.stone_white)

    # Rounded NW Overhanging Terracotta-Red Louvered Corner Volume (`E in [-8215..-8176], N in [-10848..-10729.8], Z = 9.8..19.6 m`)
    nw_rotunda = sbox(-8212.0, -10848.0, -8176.0, -10733.0).buffer(3.2, quad_segs=8)
    xg.extrude_shapely(nw_rotunda, 9.8, 19.6, wall_mat=m.wanda_terracotta, top_mat=m.wanda_terracotta)
    for zl in np.arange(10.4, 19.4, 0.65):
        xg.extrude_shapely(nw_rotunda.buffer(0.14), float(zl), float(zl + 0.20), wall_mat=m.wanda_terracotta, top_mat=None)
    # Giant Blue LED Advertising Screen on North Face of Terracotta Overhang (`S17_facade` right & `F05-XG-F` center!)
    ng2.box((25.5, -2.15, 14.8), (16.8, 0.38, 6.4), m.steel_dark)
    ng2.box((25.5, -2.38, 14.8), (15.8, 0.08, 5.7), m.led_blue)
    ng2.text_3d("北京槐房万达广场", (25.5, -2.44, 15.2), 1.05, m.sign_white, max_width=14.0, depth=0.06)

    # Sweeping Silver-Grey Horizontal Pleated Louver Crown from Rounded NW Corner to Sharp East Acute Corner (`E = -8121.5`, `F05-XG-F/R`!)
    silver_crown_pts = [
        (-8215.5, -10848.0), (-8215.5, -10733.0), (-8211.5, -10729.5),
        (-8119.5, -10729.5), (-8125.5, -10742.0), (-8198.0, -10742.0), (-8198.0, -10848.0),
    ]
    silver_crown = orient(Polygon(silver_crown_pts), sign=1.0)
    xg.extrude_shapely(silver_crown, 19.4, 24.4, wall_mat=m.alu_silver, top_mat=m.roof_dark)
    for zl_s in np.arange(19.7, 24.3, 0.58):
        xg.extrude_shapely(silver_crown.buffer(0.16), float(zl_s), float(zl_s + 0.22), wall_mat=m.alu_bright, top_mat=None)

    # West Elevation Rooftop `万达广场` Signage (`F05-XG-F` right & `F05-XL-F/R`!) + SW Curved Orange IMAX Volume (`F05-NK-R`!)
    xg.child((-8215.6, -10786.0, 21.8), -pi * 0.5).text_3d("万达广场 WANDA", (0.0, -0.35, 0.0), 2.35, m.sign_red, max_width=28.0, depth=0.18)
    sw_imax = sbox(-8156.0, -10966.0, -8096.0, -10912.0).buffer(3.5, quad_segs=8)
    xg.extrude_shapely(sw_imax, 0.15, 22.8, wall_mat=m.wanda_imax_orange, top_mat=m.roof_dark)
    xg.child((-8132.0, -10969.6, 17.8), 0.0).text_3d("万达影城 IMAX", (0.0, -0.25, 0.0), 1.95, m.sign_white, max_width=24.0, depth=0.16)

    # B) Huaifang Golden Street (`槐房金街`) Louvered Commercial Block (`E in [-8118..-8096], N in [-10762..-10730.5]`) & Skybridge (`S17_facade` left!)
    gs_blk = sbox(-8116.5, -10764.0, -8096.5, -10730.8)
    xg.extrude_shapely(gs_blk, 0.15, 17.6, wall_mat=m.steel_dark, top_mat=m.roof_dark)
    for zl_g in np.arange(4.8, 17.4, 0.65):
        xg.extrude_shapely(gs_blk.buffer(0.18), float(zl_g), float(zl_g + 0.22), wall_mat=m.alu_bright, top_mat=None)
    xg.child((-8106.5, -10730.5, 16.0), pi).text_3d("槐房金街", (0.0, -0.35, 0.0), 1.45, m.sign_red, max_width=14.0, depth=0.14)
    # 2F-3F Terracotta Skybridge across Golden Street Slot (`E in [-8125..-8116]`)
    xg.beam((-8125.0, -10742.0, 12.6), (-8116.0, -10742.0, 12.6), 3.6, 2.8, m.wanda_terracotta)

    # C) East North Facade, Sunken Underground Parking Ramp & NE Open Square Pavilion Corner Tower (`F05-DM-F` & `F05-DM-R` 1:1!)
    # Higher Warm-Beige Stone Bay (`E in [-8024..-8000], N in [-10752..-10730.2], Z = 0.15..23.8 m`)
    xg.box((-8012.0, -10741.0, 12.0), (24.0, 21.6, 23.7), m.stone_cream)
    for wx_w in (-8018.0, -8006.0):
        _pane(xg.child((wx_w, -10730.0, 0.0), pi), 0.0, 0.0, 11.0, 3.2, 9.2, m.glass_abp)
    # Sunken Underground Parking Ramp Walls, Metal Railing & Blue-Topped `P` Totem at `(-8008.0, -10722.2)` (`F05-DM-F/R`!)
    ug = xg.child((-8008.0, -10723.5, 0.0), 0.0)
    ug.box((0.0, -2.0, 0.68), (7.6, 8.8, 1.25), m.stone_cream)
    ug.box((0.0, -2.0, 1.45), (7.8, 8.9, 0.08), m.alu_mid)
    ug.box((-4.4, 2.2, 1.55), (0.68, 0.28, 2.95), m.stone_white)
    ug.box((-4.4, 2.2, 2.82), (0.72, 0.32, 0.56), m.traffic_blue)
    ug.text_3d("P", (-4.4, 2.38, 2.82), 0.38, m.sign_white, local_yaw=pi, max_width=0.5, depth=0.03)
    ug.box((-0.6, -2.2, 1.10), (3.4, 0.12, 0.72), m.traffic_blue)
    ug.text_3d("地下停车场 → 入口", (-0.6, -2.08, 1.10), 0.28, m.sign_white, local_yaw=pi, max_width=3.1, depth=0.02)

    # Alternating Dark/Light-Grey Horizontal-Striped East Facade (`E in [-8000..-7978], N = -10730.2`)
    for fl_s in range(8):
        zs = 5.2 + fl_s * 1.90
        xg.box((-7989.0, -10730.1, zs + 0.95), (22.0, 0.45, 1.85), m.wanda_stripe_lt if fl_s % 2 == 0 else m.wanda_stripe_dk)
    # Warm-brown rusticated brick frame + light-grey vertical pilaster (`E = -7980.5`)
    xg.box((-7991.0, -10729.8, 10.2), (12.5, 0.55, 6.2), m.abp_taupe)
    xg.box((-7980.8, -10729.8, 10.4), (1.8, 0.75, 20.5), m.wanda_stripe_lt)
    # NE Open Square Decorative Pavilion Corner Tower (`镂空方亭装饰角塔` at `(-7977.5, -10731.5)`, `Z = 20.4..25.8 m`, `F05-DM-F/R`!)
    ptx, pty = -7977.5, -10731.5
    for dx_p in (-2.4, 2.4):
        for dy_p in (-2.4, 2.4):
            xg.box((ptx + dx_p, pty + dy_p, 22.9), (0.55, 0.55, 5.0), m.stone_cream)
    xg.box((ptx, pty, 25.55), (5.8, 5.8, 0.48), m.stone_cream)
    # Projecting Orange Vertical `万槐金街购物中心` Banner at NE Corner (`F05-DM-R` left!)
    xg.box((-7974.6, -10731.0, 13.5), (0.85, 1.65, 8.6), m.wanda_imax_orange)
    for ki, ch in enumerate("万槐金街"):
        xg.text_3d(ch, (-7974.1, -10731.0, 16.5 - ki * 1.8), 1.15, m.sign_white, local_yaw=pi * 0.5, depth=0.08)

    # Forecourt Granite Sphere Bollards along Huaifang South Rd (`N = -10725.2`, `S17_facade` & `F05-XG-F/R`!)
    for bx_s in np.arange(-8210.0, -8098.0, 2.6):
        xg.cylinder((float(bx_s), -10725.2, 0.15), (float(bx_s), -10725.2, 0.58), 0.24, m.granite_light, segments=10, r2=0.18)

    # ------------------------------------------------------------------
    # 2. METRO LINE 4/19 XINGONG STATION EXIT B (`地铁新宫站 B口`) & SOUTH BRICK WALL (`F05-XL-F/R`, `F05-NK-F/R`, `S17_axis`)
    # ------------------------------------------------------------------
    # Exit B Ground Pavilion at `(-8249.5, -10984.5)` (`F05-XL-F` right-center & `F05-XL-R` center-left!)
    xb = xg.child((-8249.5, -10984.5, 0.15), radians(7.0))
    xb.box((0.0, 0.0, 2.55), (14.6, 15.8, 5.10), m.xingong_exit_blue)
    xb.box((0.0, 0.0, 5.16), (14.9, 16.1, 0.24), m.alu_silver)
    # North-facing open stepped entrance portal & NW structural corner column (`(-7.3, +7.9)` in local frame)
    xb.box((-3.2, 7.85, 2.05), (6.4, 1.2, 3.85), m.steel_dark)
    xb.box((-7.05, 7.65, 2.55), (0.75, 0.75, 5.10), m.stone_white)
    # Navy-Blue Roof Signboard `地铁新宫站` facing West toward Huaifang West Rd (`F05-XL-F` & `F05-XL-R`!)
    xb.box((-7.15, -0.5, 5.68), (0.28, 7.6, 0.96), m.sign_navy)
    xb.text_3d("地铁新宫站", (-7.32, -0.5, 5.68), 0.56, m.sign_white, local_yaw=-pi * 0.5, max_width=6.8, depth=0.04)

    # Stainless & Glass Transit Bus Shelters along Huaifang West Rd (`S17_axis` right & `F05-XL-R` left!)
    for b_x, b_y, b_yaw in ((-8275.8, -10948.0, -pi * 0.5 + radians(7.0)), (-8273.5, -10975.0, -pi * 0.5 + radians(7.0)), (-8319.5, -10955.0, pi * 0.5 + radians(7.0))):
        sh = xg.child((b_x, b_y, 0.15), b_yaw)
        sh.box((0.0, 0.0, 2.75), (11.2, 1.75, 0.14), m.steel_dark)
        for px in (-4.8, -1.6, 1.6, 4.8):
            sh.cylinder((px, 0.45, 0.0), (px, 0.45, 2.72), 0.065, m.alu_silver, segments=8)
        for bx_p in (-3.2, 0.0, 3.2):
            sh.box((bx_p, 0.45, 1.45), (2.7, 0.14, 1.80), m.alu_silver)
            sh.box((bx_p, 0.36, 1.45), (2.45, 0.03, 1.58), m.sign_white)

    # South Beige Brick Perimeter Wall + Square Corner Masonry Pier at `(-8266.8, -11076.5)` + Green Hoarding (`F05-NK-F/R`!)
    xg.beam((-8269.5, -11006.0, 1.35), (-8266.8, -11076.5, 1.35), 0.38, 2.45, m.stone_cream)
    xg.box((-8266.8, -11076.5, 1.48), (0.92, 0.92, 2.75), m.stone_cream)
    xg.beam((-8266.3, -11076.5, 1.35), (-8210.0, -11075.5, 1.35), 0.22, 2.45, m.hoard_green)

    # West Traditional Grey-Coped White Perimeter Wall along Huaifang West Rd (`S17_axis` left!)
    xg.beam((-8319.0, -10975.0, 1.48), (-8352.0, -10732.0, 1.48), 0.36, 2.65, m.wall_white)
    xg.beam((-8319.0, -10975.0, 2.88), (-8352.0, -10732.0, 2.88), 0.50, 0.22, m.granite_dark)


# ============================================================================
# NODE 4: SOUTH CENTRAL AXIS NANYUAN RD BRT1 CORRIDOR, CATENARY, OVERPASSES, HEYI & DAHONGMEN
# ============================================================================

# Surveyed Nanyuan Rd Central Axis (`E_center(N)`) from South `N = -11550` to North `N = -9120`
_NY_Y = (-11550.0, -11000.0, -10940.0, -10600.0, -10368.0, -10085.0, -9850.0, -9525.0, -9120.0)
_NY_WM = (-5162.0, -5177.23, -5179.49, -5192.34, -5201.10, -5211.79, -5220.66, -5240.19, -5244.50)
_NY_EM = (-5130.5, -5145.64, -5147.96, -5161.15, -5170.09, -5181.03, -5190.12, -5202.70, -5205.50)
_NY_ES = (-5122.0, -5136.21, -5138.29, -5153.21, -5163.01, -5173.74, -5182.07, -5194.80, -5198.00)
_NY_WS = (-5173.5, -5188.22, -5190.26, -5204.61, -5212.42, -5223.12, -5232.00, -5244.35, -5244.50)


def ny_interp(table: Sequence[float], wy: float) -> float:
    return float(np.interp(wy, _NY_Y, table))


def _build_brt_island_station(scope: Any, m: SimpleNamespace, wy_center: float, station_name: str) -> None:
    """Enclosed Cobalt-Blue & Silver BRT1 Central Island Station (`和义农场站` / `久敬庄站` / `和义南站`, `S16_axis`, `F01-BR-F/R`!)."""
    wx_c = 0.5 * (ny_interp(_NY_WM, wy_center) + ny_interp(_NY_EM, wy_center))
    dx = 0.5 * (ny_interp(_NY_WM, wy_center + 20.0) + ny_interp(_NY_EM, wy_center + 20.0)) - wx_c
    yaw = math.atan2(20.0, dx) - pi * 0.5
    st = scope.child((wx_c, wy_center, 0.0), yaw)

    # Raised 66m x 5.4m granite island platform (`Z = 0.0..0.36 m`) with yellow safety edge stripes
    st.box((0.0, 0.0, 0.18), (5.40, 66.0, 0.36), m.granite_light)
    for sgn in (-1.0, 1.0):
        st.box((sgn * 2.60, 0.0, 0.364), (0.18, 65.5, 0.008), m.brt_trim_gold)
    st.prism([(-2.2, -37.0), (2.2, -37.0), (2.6, -33.0), (-2.6, -33.0)], 0.0, 0.22, m.granite_light)
    st.box((0.0, 35.5, 0.18), (5.10, 5.0, 0.36), m.granite_light)

    # Cobalt-blue waist panels & automatic glass sliding BRT screen doors (`y in [-27..+18]`)
    for sgn in (-1.0, 1.0):
        xw = sgn * 2.48
        for bi in range(11):
            yb0 = -26.8 + bi * 4.05
            ym = yb0 + 2.00
            if bi % 2 == 0:
                st.box((xw, ym, 0.97), (0.16, 3.85, 1.22), m.brt_blue)
                st.box((xw + sgn * 0.02, ym - 0.92, 0.97), (0.15, 1.68, 1.00), m.brt_blue_dk)
                st.box((xw + sgn * 0.02, ym + 0.92, 0.97), (0.15, 1.68, 1.00), m.brt_blue_dk)
            else:
                st.box((xw, yb0 + 0.22, 1.28), (0.16, 0.34, 1.84), m.brt_blue)
                st.box((xw, yb0 + 3.78, 1.28), (0.16, 0.34, 1.84), m.brt_blue)
                st.box((xw, ym, 2.12), (0.18, 3.88, 0.20), m.brt_blue)
                st.box((xw, ym, 1.20), (0.05, 3.12, 1.64), m.glass_station)

    # Blue steel columns rising as finials above the flat cantilevered silver-grey roof + yellow fascia (`S16_axis` & `F01-BR-F/R`!)
    for cy in (-25.0, -16.5, -8.0, 0.5, 9.0, 17.5):
        for sgn in (-1.0, 1.0):
            st.cylinder((sgn * 1.88, cy, 0.36), (sgn * 1.88, cy, 4.92), 0.14, m.brt_blue, segments=10)
        st.box((0.0, cy, 4.16), (6.50, 0.24, 0.22), m.steel_dark)
    st.box((0.0, -4.5, 4.36), (7.35, 46.8, 0.16), m.alu_silver)
    st.box((0.0, -4.5, 4.46), (7.48, 47.0, 0.08), m.alu_mid)
    for sgn in (-1.0, 1.0):
        st.box((sgn * 3.64, -4.5, 4.38), (0.10, 46.8, 0.16), m.brt_trim_gold)

    # North ticket booth & open blue rectangular entrance portal (`y in [+19..+33]`)
    st.box((-0.5, 23.4, 1.82), (4.0, 7.4, 2.90), m.steel_dark)
    st.box((0.0, 24.2, 3.36), (5.4, 9.2, 0.18), m.alu_mid)
    st.box((1.48, 23.4, 1.65), (0.08, 6.4, 2.35), m.glass_station)
    for sgn in (-1.0, 1.0):
        st.box((sgn * 2.40, 32.5, 2.10), (0.24, 0.28, 3.48), m.brt_blue)
        st.box((sgn * 2.40, 29.6, 0.88), (0.10, 5.6, 1.04), m.brt_blue)
    st.box((0.0, 32.5, 3.74), (5.04, 0.28, 0.26), m.brt_blue)
    st.text_3d(f"{station_name} · BRT1", (2.48, 16.0, 3.92), 0.36, m.sign_white, local_yaw=pi * 0.5, max_width=5.2, depth=0.04)


def _build_nanyuan_pedestrian_overpass(scope: Any, m: SimpleNamespace, wy_brg: float, with_central_brt_stair: bool = False) -> None:
    """Cross-street pedestrian overpass across Nanyuan Rd (`N=-10521` at Heyi Nongchang BRT & `N=-10998` south of Heyi supermarket)."""
    wx_w = ny_interp(_NY_WS, wy_brg) - 6.0
    wx_e = ny_interp(_NY_ES, wy_brg) + 5.0
    cx = 0.5 * (wx_w + wx_e)
    span = wx_e - wx_w
    scope.box((cx, wy_brg, 5.54), (span, 3.70, 0.64), m.pier_conc)
    for sy in (-1.82, 1.82):
        scope.box((cx, wy_brg + sy, 6.05), (span, 0.18, 0.42), m.pier_conc)
        scope.beam((wx_w, wy_brg + sy, 6.90), (wx_e, wy_brg + sy, 6.90), 0.06, 0.06, m.alu_mid)
        for kp in range(22):
            xp = wx_w + kp * (span / 21.0)
            scope.cylinder((xp, wy_brg + sy, 6.22), (xp, wy_brg + sy, 6.90), 0.026, m.alu_mid, segments=6)

    # Piers strictly inside divider islands (100% clear of all 4 carriageways!)
    pier_xs = [
        wx_w + 1.4,
        0.5 * (ny_interp(_NY_WS, wy_brg) + 3.5 + ny_interp(_NY_WM, wy_brg) - 5.5),
        0.5 * (ny_interp(_NY_WM, wy_brg) + ny_interp(_NY_EM, wy_brg)),
        0.5 * (ny_interp(_NY_EM, wy_brg) + 5.5 + ny_interp(_NY_ES, wy_brg) - 3.0),
        wx_e - 1.4,
    ]
    for px in pier_xs:
        scope.cylinder((px, wy_brg, 0.0), (px, wy_brg, 5.24), 0.45, m.pier_conc, segments=12)
        scope.box((px, wy_brg, 5.06), (1.30, 3.00, 0.38), m.pier_conc)

    # East & West Sidewalk Stair-Ramps (`S16_axis` right, `F01-BR-F/R`, `F02-HY-F` right!)
    for rx, dir_y in ((wx_e - 0.8, 1.0 if not with_central_brt_stair else -1.0), (wx_w + 0.8, -1.0)):
        y_top = wy_brg + dir_y * 1.85
        y_bot = wy_brg + dir_y * 28.0
        scope.beam((rx, y_bot, 0.35), (rx, y_top, 5.55), 2.45, 0.52, m.pier_conc)
        for sr in (-1.15, 1.15):
            scope.beam((rx + sr, y_bot, 1.10), (rx + sr, y_top, 6.28), 0.06, 0.06, m.alu_mid)
        ym = 0.5 * (y_top + y_bot)
        scope.cylinder((rx, ym, 0.15), (rx, ym, 2.85), 0.30, m.pier_conc, segments=10)

    if with_central_brt_stair:
        # Central Terracotta-Clad Median Staircase descending south directly into BRT North Entrance (`S16_axis`, `F01-BR-F/R`!)
        mx = 0.5 * (ny_interp(_NY_WM, wy_brg) + ny_interp(_NY_EM, wy_brg)) + 2.8
        scope.beam((mx, wy_brg - 18.5, 0.45), (mx, wy_brg - 1.85, 5.60), 2.85, 0.65, m.pier_conc)
        for sc_x in (-1.38, 1.38):
            scope.beam((mx + sc_x, wy_brg - 18.5, 0.85), (mx + sc_x, wy_brg - 1.85, 6.00), 0.18, 0.85, m.stair_terracotta)
        scope.cylinder((mx, wy_brg - 10.2, 0.15), (mx, wy_brg - 10.2, 2.85), 0.34, m.pier_conc, segments=10)
        # 5-Lane Blue Directional Sign on South Girder Face (`S16_axis` center sky!)
        em_x = ny_interp(_NY_EM, wy_brg)
        scope.box((em_x + 0.8, wy_brg - 1.96, 6.55), (4.9, 0.12, 2.10), m.traffic_blue)
        scope.text_3d("↑ ↑ ↑ ↑ ↱", (em_x + 0.8, wy_brg - 2.06, 6.55), 0.85, m.sign_white, max_width=4.4, depth=0.04)


def _build_heyi_6f_slab(
    scope: Any,
    m: SimpleNamespace,
    wx0: float,
    wx1: float,
    wy0: float,
    wy1: float,
    n_floors: int = 6,
    *,
    gable_mat: int | None = None,
    shops_west: Sequence[Tuple[str, int, int]] | None = None,
    seed: int = 500,
) -> None:
    """1990s Beijing Heyi 6-story red-and-white brick-concrete residential slab with enclosed balconies, AC boxes & 1F retail."""
    rng = Random(seed)
    g_mat = gable_mat if gable_mat is not None else m.res_coral
    z_1f = 3.85 if shops_west else 0.55
    fh = 2.90
    z_top = z_1f + n_floors * fh
    cx, cy = 0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1)
    w, d = wx1 - wx0, wy1 - wy0

    scope.box((cx, cy, 0.28), (w, d, 0.55), m.granite_dark)
    if shops_west:
        scope.box((cx + 1.4, cy, 0.5 * (0.55 + z_1f)), (w - 2.8, d - 0.3, z_1f - 0.55), m.lobby_wall)
        _storefront_strip(scope.child((wx0, cy, 0.0), -pi * 0.5), d - 0.8, 0.15, z_1f - 0.15, shops_west, m, shop_seed_base=seed)

    # White plaster main body + red/coral brick West gable end wall (`S16_axis`, `F01-BR-F`, `F02-HY-F/R`!)
    scope.box((cx, cy, 0.5 * (z_1f + z_top)), (w - 0.2, d - 0.2, z_top - z_1f), m.res_white)
    scope.box((wx0 + 1.8, cy, 0.5 * (z_1f + z_top) + 0.15), (3.6, d + 0.04, z_top - z_1f + 0.30), g_mat)
    scope.box((wx0 + 0.15, cy, 0.5 * (z_1f + z_top)), (0.55, 2.8, z_top - z_1f), m.res_white)
    scope.box((cx, cy, z_top + 0.18), (w + 0.35, d + 0.35, 0.36), m.granite_light)

    n_cols = max(3, int((w - 4.2) / 4.4))
    dx_c = (w - 4.4) / n_cols
    for fi in range(n_floors):
        fz = z_1f + fi * fh
        # West gable windows + AC units (`F01-BR-F` & `S16_axis` right foreground!)
        for wy_g in (wy0 + 2.3, cy, wy1 - 2.3):
            if wy0 + 1.2 < wy_g < wy1 - 1.2:
                _pane(scope.child((wx0 - 0.05, wy_g, 0.0), -pi * 0.5), 0.0, 0.0, fz + 0.85, 1.65, 1.40, m.glass_abp)
                if (fi + int(abs(wy_g))) % 2 == 0:
                    scope.box((wx0 - 0.24, wy_g + 1.15, fz + 0.65), (0.38, 0.78, 0.54), m.ac_white)
        # South & North enclosed white balconies + windows + AC units
        for ci in range(n_cols):
            bx_c = wx0 + 4.0 + (ci + 0.5) * dx_c
            for sy_f, fyaw in ((wy0 - 0.22, 0.0), (wy1 + 0.22, pi)):
                scope.box((bx_c, sy_f, fz + 0.56), (2.75, 0.44, 0.96), m.res_white)
                _pane(scope.child((bx_c, sy_f + (-0.23 if sy_f < cy else 0.23), 0.0), fyaw), 0.0, 0.0, fz + 1.04, 2.60, 1.38, m.glass_abp)
                if rng.random() < 0.55:
                    scope.box((bx_c + 1.62, sy_f, fz + 0.72), (0.76, 0.38, 0.52), m.ac_white)


def _build_nanyuan_brt_south_axis(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    ny = ir.batch("nyxg_hero_nanyuan_brt_axis", category="core")

    # ------------------------------------------------------------------
    # 1. THREE ENCLOSED BLUE-AND-SILVER BRT1 ISLAND STATIONS (`和义南站`, `和义农场站`, `久敬庄站`)
    # ------------------------------------------------------------------
    _build_brt_island_station(ny, m, -11175.0, "和义南站")
    _build_brt_island_station(ny, m, -10577.0, "和义农场站")  # Primary `S16_axis` & `F01-BR-F/R` station!
    _build_brt_island_station(ny, m, -9715.0, "久敬庄站")

    # ------------------------------------------------------------------
    # 2. CONTINUOUS 2.1 KM DUAL-WIRE TROLLEYBUS OVERHEAD CATENARY NETWORK (`N in [-11320..-9240]`)
    # ------------------------------------------------------------------
    mast_ys = list(np.arange(-11300.0, -9240.0, 38.0))
    nb_nodes: List[Tuple[float, float]] = []
    sb_nodes: List[Tuple[float, float]] = []
    for wy in mast_ys:
        em_x = ny_interp(_NY_EM, float(wy))
        wm_x = ny_interp(_NY_WM, float(wy))
        # Mast stands along central BRT east guardrail line (skipping mast pole right inside intersection throats while keeping wires continuous!)
        mx = em_x - 5.75
        in_throat = any(abs(wy - y_int) < 15.0 for y_int in (-10909.0, -10521.0, -10368.0, -9848.0, -9526.0))
        if not in_throat:
            ny.cylinder((mx, float(wy), 0.0), (mx, float(wy), 7.65), 0.13, m.cat_steel, segments=8, r2=0.085)
            ny.beam((wm_x - 1.5, float(wy), 6.26), (em_x + 4.8, float(wy), 6.26), 0.075, 0.09, m.cat_steel)
            ny.beam((mx, float(wy), 7.18), (em_x + 3.8, float(wy), 6.30), 0.035, 0.035, m.cat_steel)
            ny.beam((mx, float(wy), 7.18), (wm_x - 0.6, float(wy), 6.30), 0.035, 0.035, m.cat_steel)
            for wx_drop in (em_x - 2.6, em_x - 2.0, wm_x + 2.0, wm_x + 2.6):
                ny.cylinder((wx_drop, float(wy), 5.86), (wx_drop, float(wy), 6.26), 0.018, m.cat_steel, segments=5)
        nb_nodes.append((em_x - 2.3, float(wy)))
        sb_nodes.append((wm_x + 2.3, float(wy)))

    for track in (nb_nodes, sb_nodes):
        for (x0, y0), (x1, y1) in zip(track, track[1:]):
            for dx_w in (-0.30, 0.30):
                ny.cylinder((x0 + dx_w, y0, 5.86), (x1 + dx_w, y1, 5.86), 0.015, m.cat_wire, segments=5, caps=False)

    # ------------------------------------------------------------------
    # 3. CROSS-STREET PEDESTRIAN OVERPASSES (`N = -10521.0` & `N = -11000.0` & `N = -9392.0`)
    # ------------------------------------------------------------------
    _build_nanyuan_pedestrian_overpass(ny, m, -10521.0, with_central_brt_stair=True)
    _build_nanyuan_pedestrian_overpass(ny, m, -11000.0, with_central_brt_stair=False)
    _build_nanyuan_pedestrian_overpass(ny, m, -9392.0, with_central_brt_stair=False)

    # ------------------------------------------------------------------
    # 4. HEYI 3F SUPERMARKET PLAZA (`w882311976`) + NORTH 6F RED-WHITE SLAB (`S16_facade`, `F02-HY-F`, `F02-HY-R` 1:1!)
    #    True OSM `w882311976`: `E in [-5114.9..-5069.9], N in [-10984.7..-10923.7]`!
    # ------------------------------------------------------------------
    wx0_hy, wx1_hy = -5114.8, -5070.0
    # North Wing (`N in [-10956.0..-10923.8], Z = 0.15..12.4 m`): White structural piers, green supermarket portal + `味多美` + `达美乐`, rooftop mesh!
    ny.box((0.5 * (wx0_hy + wx1_hy), -10939.9, 6.28), (wx1_hy - wx0_hy, 32.2, 12.25), m.mall_white)
    _storefront_strip(
        ny.child((wx0_hy, -10939.9, 0.0), -pi * 0.5),
        31.0, 0.15, 4.25,
        [("达美乐比萨", m.traffic_blue, m.sign_white), ("和义社区便民餐饮", m.wanda_imax_orange, m.sign_white),
         ("味多美 Wedome", m.sign_red, m.sign_gold), ("世纪家家福生活超市", m.post_green, m.sign_gold)],
        m,
        shop_seed_base=55,
    )
    # Crisp white structural entrance piers between shops (`F02-HY-F` & `F02-HY-R` key alignment anchor!)
    for py_col in (-10924.2, -10932.0, -10939.8, -10947.6, -10955.5):
        ny.box((wx0_hy - 0.16, py_col, 6.3), (0.52, 0.58, 12.3), m.mall_white)
    for wy_g in (-10928.1, -10935.9, -10943.7, -10951.5):
        _pane(ny.child((wx0_hy - 0.06, wy_g, 0.0), -pi * 0.5), 0.0, 0.0, 4.7, 7.1, 6.4, m.glass_ice)
    # North side elevation windows facing the branch street (`F02-HY-R` newly exposed north side!)
    for wx_ng in (-5108.0, -5096.0, -5084.0):
        _pane(ny.child((wx_ng, -10923.6, 0.0), pi), 0.0, 0.0, 4.7, 8.8, 6.4, m.glass_ice)
    ny.child((wx0_hy - 0.24, -10938.0, 11.75), -pi * 0.5).text_3d("世纪家家福生活广场", (0.0, -0.1, 0.0), 0.68, m.sign_red, max_width=16.0, depth=0.05)
    ny.box((wx0_hy - 0.08, -10939.9, 13.05), (0.12, 31.6, 1.30), m.alu_mid)

    # South Stepped-Forward 3-Bay Blue-Glass Curtain Wing (`N in [-10984.7..-10956.0], E in [-5116.8..-5070.0], Z = 0.15..13.6 m`)
    wx_s0 = -5116.8
    ny.box((0.5 * (wx_s0 + wx1_hy), -10970.3, 6.88), (wx1_hy - wx_s0, 28.7, 13.45), m.mall_white)
    _storefront_strip(
        ny.child((wx_s0, -10970.3, 0.0), -pi * 0.5),
        27.5, 0.15, 4.15,
        [("金凤成祥烘焙", m.abp_brown, m.sign_gold), ("同仁堂药店", m.post_green, m.sign_white), ("老北京炸酱面", m.sign_red, m.sign_white)],
        m,
        shop_seed_base=60,
    )
    for kb in range(3):
        yc_b = -10980.0 + kb * 9.5
        _pane(ny.child((wx_s0 - 0.08, yc_b, 0.0), -pi * 0.5), 0.0, 0.0, 4.45, 8.2, 8.3, m.glass_cyan)
    # Forecourt Granite Sphere Bollards separating non-motorized lane from supermarket plaza (`S16_facade`, `F02-HY-F/R`!)
    for wy_sb in np.arange(-10984.0, -10924.0, 2.8):
        if -10949.0 <= wy_sb <= -10943.0:
            continue
        ny.cylinder((-5128.5, float(wy_sb), 0.15), (-5128.5, float(wy_sb), 0.56), 0.23, m.granite_light, segments=10, r2=0.16)

    # North-of-Branch-Lane 6F Red-Brown Gable Residential Slab + Sky-Blue `中青嘉业地产` 1F Corner Storefront (`S16_facade` left, `F02-HY-R` left!)
    ny.box((-5124.5, -10899.5, 2.05), (12.0, 10.5, 3.85), m.res_white)
    ny.box((-5124.5, -10899.5, 3.92), (12.4, 10.9, 0.85), m.estate_blue)
    ny.child((-5130.6, -10899.5, 3.92), -pi * 0.5).text_3d("中青嘉业房产", (0.0, -0.1, 0.0), 0.42, m.sign_white, max_width=8.8, depth=0.04)
    ny.child((-5124.5, -10904.8, 3.92), 0.0).text_3d("中青嘉业地产", (0.0, -0.1, 0.0), 0.42, m.sign_white, max_width=10.5, depth=0.04)
    _build_heyi_6f_slab(ny, m, -5126.5, -5066.0, -10898.0, -10882.5, n_floors=6, gable_mat=m.res_brick_red, seed=510)

    # ------------------------------------------------------------------
    # 5. HEYI DONGLI BRT EAST-SIDE 6F CORAL-RED & WHITE SLABS + `中国邮政` RETAIL (`S16_axis`, `F01-BR-F/R`)
    # ------------------------------------------------------------------
    # Front-row retail + 6F coral-red gable slabs (`F01-BR-F` right foreground green `中国邮政 CHINA POST`!)
    _build_heyi_6f_slab(
        ny, m, -5135.5, -5088.0, -10638.0, -10621.5, n_floors=6, gable_mat=m.res_coral,
        shops_west=[("中国邮政 CHINA POST", m.post_green, m.sign_white), ("和义便民超市", m.sign_red, m.sign_gold)],
        seed=515,
    )
    _build_heyi_6f_slab(
        ny, m, -5138.5, -5092.0, -10603.0, -10587.0, n_floors=6, gable_mat=m.res_coral,
        shops_west=[("庆丰包子铺", m.sign_red, m.sign_gold), ("好邻居便利店", m.wanda_imax_orange, m.sign_white)],
        seed=518,
    )
    _build_heyi_6f_slab(ny, m, -5138.0, -5094.0, -10570.5, -10554.8, n_floors=6, gable_mat=m.res_coral, seed=521)
    _build_heyi_6f_slab(ny, m, -5126.0, -5052.0, -10533.8, -10517.5, n_floors=6, gable_mat=m.res_coral, seed=522)

    # ------------------------------------------------------------------
    # 6. AT-GRADE INDUSTRIAL RAILWAY SPUR CROSSING (`N≈-10368`, `F01-TL-F`, `F01-JM-F/R`),
    #    PEACH COMPOUND GATE (`F01-JM-F/R`) & CREAM CERAMIC-TILE FAN-RELIEF WALL (`F01-BK-F/R`)
    # ------------------------------------------------------------------
    # A) Heyi Dongli Zone 4 Peach-Plastered Compound Wall, Stepped-Cap Gate Piers & Utility Pole (`F01-JM-F/R`, `N in [-10445..-10376]`)
    jm_wx = -5147.8
    ny.beam((jm_wx, -10445.0, 0.35), (jm_wx - 2.2, -10401.5, 0.35), 0.52, 0.45, m.granite_light)
    ny.beam((jm_wx, -10445.0, 1.52), (jm_wx - 2.2, -10401.5, 1.52), 0.38, 2.05, m.wall_peach)
    ny.beam((jm_wx - 2.5, -10394.5, 0.35), (jm_wx - 3.6, -10376.0, 0.35), 0.52, 0.45, m.granite_light)
    ny.beam((jm_wx - 2.5, -10394.5, 1.52), (jm_wx - 3.6, -10376.0, 1.52), 0.38, 2.05, m.wall_peach)
    # Stepped-cap brick gate piers + recessed double grey-iron compound gate at `N = -10398.0` (`F01-JM-F/R`!)
    for gy_p in (-10401.2, -10394.8):
        ny.box((jm_wx - 2.35, gy_p, 1.48), (0.76, 0.76, 2.75), m.wall_peach)
        ny.box((jm_wx - 2.35, gy_p, 2.92), (0.92, 0.92, 0.22), m.stone_cream)
    ny.box((jm_wx - 2.10, -10398.0, 1.32), (0.14, 5.8, 2.25), m.alu_mid)
    # Yellow-black striped concrete utility pole + diagonal guy strut in front of south gate pier (`(-5151.6, -10401.5)`)
    ny.cylinder((-5151.6, -10401.5, 0.15), (-5151.6, -10401.5, 9.6), 0.15, m.pier_conc, segments=8, r2=0.10)
    ny.cylinder((-5151.6, -10401.5, 0.45), (-5151.6, -10401.5, 1.65), 0.16, m.haz_yellow, segments=8)
    ny.cylinder((-5151.6, -10397.8, 0.15), (-5151.6, -10401.5, 5.8), 0.09, m.pier_conc, segments=6)

    # B) At-Grade Railway Spur Level Crossing across all 4 Nanyuan Rd Carriageways (`(-5228, -10365.5) -> (-5146, -10373.5)`, `F01-TL-F` & `F01-JM-F/R`!)
    rx_a, ry_a = -5226.0, -10365.6
    rx_b, ry_b = -5148.0, -10373.4
    ny.beam((rx_a, ry_a, 0.008), (rx_b, ry_b, 0.008), 3.10, 0.014, m.pier_conc)
    for r_off in (-0.72, 0.72):
        ny.beam((rx_a, ry_a + r_off, 0.017), (rx_b, ry_b + r_off, 0.017), 0.13, 0.018, m.rail_steel)
        ny.beam((rx_a, ry_a + r_off + 0.18, 0.014), (rx_b, ry_b + r_off + 0.18, 0.014), 0.08, 0.012, m.steel_dark)

    # Railway X-Crossbuck (`铁路道口交叉牌`) + Twin Flashing Red Lights on West Divider North Nose & East Sidewalk!
    for xp_c, yp_c, cyaw in ((-5206.8, -10362.2, 0.0), (-5151.8, -10375.6, pi)):
        rc = ny.child((xp_c, yp_c, 0.15), cyaw)
        rc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.65), 0.085, m.pier_conc, segments=8)
        rc.cylinder((0.0, 0.0, 0.5), (0.0, 0.0, 1.7), 0.092, m.haz_yellow, segments=8)
        # X-Crossbuck blades
        rc.box((0.0, -0.10, 3.32), (1.15, 0.04, 0.16), m.sign_white)
        rc.beam((-0.48, -0.11, 2.98), (0.48, -0.11, 3.66), 0.04, 0.15, m.sign_white)
        rc.beam((-0.48, -0.11, 3.66), (0.48, -0.11, 2.98), 0.04, 0.15, m.sign_red)
        # Twin flashing red signal hoods
        for lx_f in (-0.26, 0.26):
            rc.box((lx_f, -0.14, 2.52), (0.24, 0.22, 0.24), m.haz_black)
            rc.box((lx_f, -0.26, 2.52), (0.18, 0.04, 0.18), m.sign_red)

    # C) Pale-Cream Ceramic-Tile Perimeter Wall with Dark-Brick Dado & Fan-Medallion Reliefs (`F01-BK-F/R`, `N in [-10086.5..-9990.0]`)
    bk_wx0, bk_wx1 = -5164.2, -5167.8
    ny.beam((bk_wx0, -10086.5, 0.42), (bk_wx1, -9995.0, 0.42), 0.44, 0.62, m.granite_dark)
    ny.beam((bk_wx0, -10086.5, 1.85), (bk_wx1, -9995.0, 1.85), 0.38, 2.25, m.wall_cream_tile)
    # 90-degree East return wall at compound entrance `N = -10086.5` + blue double gate + orange convex mirror post (`F01-BK-F/R`!)
    ny.beam((bk_wx0, -10086.5, 0.42), (bk_wx0 + 14.0, -10086.5, 0.42), 0.44, 0.62, m.granite_dark)
    ny.beam((bk_wx0, -10086.5, 1.85), (bk_wx0 + 14.0, -10086.5, 1.85), 0.38, 2.25, m.wall_cream_tile)
    ny.box((bk_wx0 + 16.8, -10086.5, 1.55), (5.2, 0.18, 2.65), m.traffic_blue)
    for wy_fan in range(-10080, -10000, 10):
        t_f = (wy_fan - (-10086.5)) / 91.5
        fx = bk_wx0 + (bk_wx1 - bk_wx0) * t_f - 0.22
        ny.box((fx, float(wy_fan), 1.88), (0.08, 1.45, 0.88), m.stone_white)
    ny.cylinder((bk_wx0 - 0.6, -10087.1, 0.15), (bk_wx0 - 0.6, -10087.1, 2.35), 0.05, m.alu_mid, segments=6)
    ny.cylinder((bk_wx0 - 0.65, -10087.1, 2.15), (bk_wx0 - 0.52, -10087.1, 2.15), 0.32, m.wanda_imax_orange, segments=10)

    # ------------------------------------------------------------------
    # 7. JIUJINGZHUANG EAST MOUTH GREEN HOARDING, POWER TOWER (`F06-DK-F/R`) & INTERNATIONAL E-COMMERCE PLAZA (`F06-BF-F/R`)
    # ------------------------------------------------------------------
    # A) Jiujingzhuang Rd East Mouth (`N ≈ -9846`): North-side Dark-Green Construction Hoarding + White-Rail Guide Island (`F06-DK-F/R`!)
    ny.beam((-5192.0, -9835.5, 1.35), (-5165.0, -9835.5, 1.35), 0.24, 2.45, m.hoard_green)
    ny.beam((-5165.0, -9835.5, 1.35), (-5120.0, -9842.0, 1.35), 0.24, 2.45, m.hoard_green)
    # South-side white brick wall with fan reliefs along diagonal Jiujingzhuang Rd (`(-5180, -9856) -> (-5120, -9868)`)
    ny.beam((-5180.0, -9856.5, 1.45), (-5120.0, -9868.5, 1.45), 0.36, 2.45, m.wall_white)
    # Tall Steel Lattice Power Transmission Tower in NE background (`(-5118.0, -9822.0)`, `Z = 38m`, unmistakable in `F06-DK-R`!)
    tx_p, ty_p = -5118.0, -9822.0
    for tier_i in range(6):
        za, zb = 0.15 + tier_i * 6.2, 0.15 + (tier_i + 1) * 6.2
        ra, rb = 2.8 - tier_i * 0.32, 2.8 - (tier_i + 1) * 0.32
        ca = [(tx_p + sx * ra, ty_p + sy * ra, za) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        cb = [(tx_p + sx * rb, ty_p + sy * rb, zb) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            kn = (k + 1) % 4
            ny.beam(ca[k], cb[k], 0.14, 0.14, m.alu_mid)
            ny.beam(cb[k], cb[kn], 0.10, 0.10, m.alu_mid)
            ny.beam(ca[k], cb[kn], 0.07, 0.07, m.alu_mid)
    for za_arm in (26.5, 32.5, 37.0):
        ny.beam((tx_p, ty_p - 4.8, za_arm), (tx_p, ty_p + 4.8, za_arm), 0.22, 0.24, m.alu_mid)

    # B) International E-Commerce Plaza (`国际电商大厦`, `w1025443574` + East Wing `E in [-5360..-5268], N in [-9598..-9482]`, `F06-BF-F/R`!)
    ec_west = osm_polys.get("w1025443574", sbox(-5552.0, -9605.0, -5360.0, -9482.0))
    _extrude_curtain_polygon_tower(ny, ec_west, 0.15, 28.0, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=4.4, mull_pitch=4.0, horizontal_brows=True, seed=540)
    # East Frontage Stone-and-Glass Trade Building (`E in [-5348..-5268], N in [-9595..-9486], Z = 24.5m`) + Curved Glass NE Corner Rotunda!
    ec_east = sbox(-5348.0, -9595.0, -5268.0, -9486.0)
    _extrude_curtain_polygon_tower(ny, ec_east, 0.15, 24.5, m.glass_sapphire, m.stone_cream, m.stone_cream, m, floor_h=4.5, mull_pitch=4.2, horizontal_brows=True, seed=541)
    ny.cylinder((-5270.0, -9488.0, 0.15), (-5270.0, -9488.0, 27.5), 9.5, m.glass_cyan, segments=18)
    ny.child((-5267.5, -9538.0, 22.8), pi * 0.5).text_3d("国际电商大厦", (0.0, -0.25, 0.0), 1.75, m.sign_red, max_width=22.0, depth=0.14)
    # 2.2m West Roadside Perimeter Wall north of Dahongmen South Rd T-fork (`N in [-9522..-9420]`, `E = -5250.5`, `F06-BF-F/R`!)
    ny.beam((-5250.5, -9522.0, 1.25), (-5251.5, -9420.0, 1.25), 0.36, 2.20, m.stone_cream)


def build_nyxg_master_landmarks(ir: Any) -> Dict[str, int]:
    m = make_fengtai_landmark_palette(ir)
    osm_polys = _load_osm_polygons(["w705955724", "w882311976", "w1025443574"])
    _build_xingong_wanda_and_metro_hub(ir, m, osm_polys)
    _build_nanyuan_brt_south_axis(ir, m, osm_polys)
    lm_faces = sum(buf.num_faces for buf in ir.buffers)
    return {"landmark_batches": len(ir.buffers), "landmark_faces": lm_faces, "osm_hero_loaded": len(osm_polys)}
