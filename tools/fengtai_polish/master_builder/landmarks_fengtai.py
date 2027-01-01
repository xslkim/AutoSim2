"""Layer 2 of South & West Beijing (`BeijingFengtai`, `rev_02_polish`) 5-Layer Reconstruction:
Bespoke 1:1 Streetview- & OSM-Calibrated Hero Landmarks, Huaifang Wanda 3D Diamond/Argyle Lattice
& Recessed Glass Atrium, Nanyuan Rd Surveyed Setbacks & BRT1 Corridor, and Fengke/ABP Skyscrapers
(`landmarks_fengtai.py`).

All geometry is authored directly in global Guomao ENU meters (`origin_wgs84 = [39.9105, 116.4565]`),
using Non-Nanite translucent `curtain_glass` / `clear_glass` / `storefront_glass` backed 0.45 m behind
by multi-tone daytime office blind cores & concrete floor slabs (zero hollow or black cores, zero `#ffffff` materials).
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
        lobby_warm=m("室内·商业大堂暖光顶", "#f7e6c4", "plain", rough=0.22, emit=2.8),
        lobby_wall=m("室内·商业浅米内衬墙_stone", "#dfd5c3", "stone", rough=0.52, tile_m=2.0),
        wood_counter=m("室内·实木展台_plaster", "#7a5c43", "plaster", rough=0.60),
        # Metals, Louvers, Argyle Lattice Ribs & Structural Mullions
        alu_bright=m("金属·阳极氧化亮银竖梃_alu", "#dce2e8", "metal", rough=0.22, metal=0.80),
        alu_silver=m("金属·万达银白折板铝幕墙_alu", "#c4ccd4", "metal", rough=0.28, metal=0.68),
        alu_shadow=m("金属·万达百叶深影背衬_alu", "#3d4550", "metal", rough=0.46, metal=0.48),
        alu_champagne=m("金属·丰科万达香槟金铝板_alu", "#cbbba0", "metal", rough=0.30, metal=0.54),
        wanda_gold_bronze=m("金属·槐房万达暖金褐菱格铝板_alu", "#b8734b", "metal", rough=0.32, metal=0.50),
        alu_mid=m("金属·天桥与站棚银灰钢板_alu", "#95a0aa", "metal", rough=0.36, metal=0.56),
        steel_dark=m("金属·深炭灰幕墙钢龙骨_alu", "#2e343c", "metal", rough=0.40, metal=0.58),
        cat_steel=m("金属·电车接触网镀锌灰杆_alu", "#7e868f", "metal", rough=0.38, metal=0.68),
        cat_wire=m("金属·无轨电车双接触线_alu", "#2a2e33", "metal", rough=0.36, metal=0.74),
        rail_steel=m("金属·道口平交钢轨_alu", "#5c6066", "metal", rough=0.34, metal=0.78),
        # ABP Stones, Wanda Terracotta & Masonry
        abp_brown=m("石材·总部基地深褐干挂石铝_stone", "#52433b", "stone", rough=0.50, tile_m=2.0),
        abp_taupe=m("石材·总部基地暖棕灰石材_stone", "#7b695d", "stone", rough=0.56, tile_m=2.2),
        wanda_terracotta=m("陶板·槐房万达赤陶金褐百叶_stone", "#a85a40", "stone", rough=0.46, tile_m=1.8),
        wanda_terracotta_dk=m("陶板·槐房万达深褐凹槽_stone", "#683526", "stone", rough=0.62, tile_m=1.8),
        wanda_imax_orange=m("陶板·万达IMAX暖橙弧面_paint", "#c66338", "paint", rough=0.38, metal=0.14),
        wanda_stripe_dk=m("石材·万达北东段深灰条石_stone", "#545a62", "stone", rough=0.62, tile_m=2.0),
        wanda_stripe_lt=m("石材·万达北东段亮浅灰条石_stone", "#bcc2c8", "stone", rough=0.54, tile_m=2.0),
        stone_cream=m("石材·中铁与电商暖米莱姆石_stone", "#d8ccb8", "stone", rough=0.54, tile_m=2.2),
        stone_white=m("石材·金丰与门套银白石铝_stone", "#e5e3dd", "stone", rough=0.46, tile_m=2.0),
        granite_dark=m("石材·芝麻黑基座花岗岩_stone", "#42464c", "stone", rough=0.56, tile_m=2.0),
        granite_light=m("石材·广场浅灰花岗岩_granite", "#b5b2ab", "granite_02", rough=0.60, tile_m=2.0),
        xingong_exit_blue=m("石材·地铁新宫站浅蓝灰墙_stone", "#9fb2bf", "stone", rough=0.52, tile_m=1.8),
        wood_slat=m("木材·总部基地深褐木格栅_plaster", "#724b35", "plaster", rough=0.68),
        # Residential & Compound Walls (Nanyuan Heyi & Xingong)
        res_coral=m("墙面·和义东里珊瑚红山墙_brick", "#c27362", "brick", rough=0.74, tile_m=1.5),
        res_brick_red=m("墙面·和义红褐砖墙_brick", "#8e463b", "brick", rough=0.76, tile_m=1.5),
        brick_dado_grey=m("墙面·院墙青灰砖砌勒脚_brick", "#5e6064", "brick", rough=0.80, tile_m=1.2),
        res_white=m("墙面·和义住宅封闭白阳台_plaster", "#e4e1d8", "plaster", rough=0.70, tile_m=2.2),
        wall_peach=m("墙面·和义东里浅橘粉院墙_plaster", "#d8a488", "plaster", rough=0.74, tile_m=2.0),
        wall_cream_tile=m("墙面·南苑东侧浅米瓷砖院墙_stone", "#dfd2bc", "stone", rough=0.46, tile_m=1.4),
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
        sign_red=m("商业·万达与汉威高亮红_sign", "#c92428", "paint", rough=0.26, emit=0.48),
        hanwei_red=m("标识·汉威四区橙红精神堡垒_paint", "#c93b28", "paint", rough=0.34),
        post_green=m("商业·中国邮政与超市翠绿_sign", "#1b6b3e", "paint", rough=0.34, emit=0.24),
        starbucks_green=m("商业·星巴克墨绿店招_sign", "#0b5c3e", "paint", rough=0.32, emit=0.25),
        estate_blue=m("商业·和义转角地产亮蓝_sign", "#1a74b8", "paint", rough=0.34, emit=0.24),
        sign_gold=m("商业·暖金立体发光字_sign", "#f0c45a", "metal", rough=0.24, metal=0.45, emit=0.85),
        sign_white=m("标识·高亮立体白字_sign", "#f6f5ef", "plain", rough=0.24, emit=0.72),
        led_blue=m("商业·万达转角高清LED巨幕", "#2458a2", "plain", rough=0.20, emit=1.25),
        led_crimson=m("商业·万达巨幕喜庆红金画面", "#b8322c", "plain", rough=0.24, emit=0.95),
        poster_warm=m("商业·中庭年节红金巨幅装饰画", "#c94438", "plain", rough=0.32, emit=0.58),
        hoard_green=m("市政·深绿施工围挡_hoard", "#1f5839", "plain", rough=0.58, tile_m=1.3),
        hoard_silver=m("市政·银灰压型钢板围挡_alu", "#b8bec4", "metal", rough=0.44, metal=0.52),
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


def _diamond_argyle_lattice_wall(
    scope: Any,
    width: float,
    z0: float,
    z1: float,
    *,
    bg_mat: int,
    accent_panel_mat: int,
    rib_mat_a: int,
    rib_mat_b: int,
    pitch_u: float = 2.6,
    pitch_z: float = 2.8,
    rib_w: float = 0.16,
    rib_d: float = 0.22,
    y_face: float = 0.0,
    trap_inset_top: float = 0.0,
) -> None:
    """Author a true 3D crisscrossing diagonal diamond/argyle lattice facade (`斜交菱形立体网格幕墙`)
    in local XZ facing `-Y` (`y = y_face`). Supports rectangular or trapezoidal (`trap_inset_top > 0`) shapes!"""
    h = z1 - z0
    if h <= 0.5 or width <= 1.0:
        return
    hw_bot = 0.5 * width
    hw_top = max(0.5, hw_bot - trap_inset_top)

    def _x_lim(zv: float) -> float:
        t = max(0.0, min(1.0, (zv - z0) / h))
        return hw_bot + (hw_top - hw_bot) * t

    # Recessed faceted background wall (`y = y_face + 0.08`)
    scope.quad(
        (-hw_bot, y_face + 0.08, z0),
        (hw_bot, y_face + 0.08, z0),
        (hw_top, y_face + 0.08, z1),
        (-hw_top, y_face + 0.08, z1),
        bg_mat,
    )

    # Checkerboard argyle 3D diamond relief facets (`银白与暖金褐交错立体菱形面板`)
    nu = max(2, int(round(width / pitch_u)))
    nz = max(2, int(round(h / pitch_z)))
    du = width / nu
    dz = h / nz
    for iz in range(nz):
        zc = z0 + (iz + 0.5) * dz
        lim_c = _x_lim(zc)
        for iu in range(nu):
            if (iu + iz) % 2 != 0:
                continue
            uc = -hw_bot + (iu + 0.5) * du
            if abs(uc) + 0.42 * du > lim_c:
                continue
            pts_d = (
                (uc, y_face - 0.03, zc - 0.44 * dz),
                (uc + 0.44 * du, y_face - 0.03, zc),
                (uc, y_face - 0.03, zc + 0.44 * dz),
                (uc - 0.44 * du, y_face - 0.03, zc),
            )
            scope.mesh(pts_d, ((0, 1, 2, 3),), accent_panel_mat)

    # Crisscrossing +diagonal and -diagonal 3D lattice ribs clipped cleanly to trapezoidal bounds
    slope = dz / max(0.2, du)  # dz / du
    n_diags = nu + nz + 2
    for sgn_dir, rmat, y_off in ((1.0, rib_mat_a, -0.07), (-1.0, rib_mat_b, -0.09)):
        for kd in range(-nz - 1, nu + 2):
            u_start = -hw_bot + kd * du
            # Line: z(u) = z0 + sgn_dir * slope * (u - u_start)  <=>  u(z) = u_start + sgn_dir * (z - z0) / slope
            pts_clip: List[Tuple[float, float]] = []
            for zs in np.linspace(z0, z1, 9):
                us = u_start + sgn_dir * (float(zs) - z0) / slope
                lim = _x_lim(float(zs))
                if -lim + 0.04 <= us <= lim - 0.04:
                    pts_clip.append((us, float(zs)))
            if len(pts_clip) >= 2:
                ua, za = pts_clip[0]
                ub, zb = pts_clip[-1]
                if hypot(ub - ua, zb - za) >= 0.65:
                    scope.beam((ua, y_face + y_off, za), (ub, y_face + y_off, zb), rib_d, rib_w, rmat)

    # Crisp outer perimeter frame beams
    scope.beam((-hw_bot, y_face - 0.10, z0), (hw_bot, y_face - 0.10, z0), rib_d + 0.06, rib_w * 1.4, rib_mat_a)
    scope.beam((-hw_top, y_face - 0.10, z1), (hw_top, y_face - 0.10, z1), rib_d + 0.06, rib_w * 1.5, rib_mat_a)
    scope.beam((-hw_bot, y_face - 0.10, z0), (-hw_top, y_face - 0.10, z1), rib_d + 0.06, rib_w * 1.4, rib_mat_a)
    scope.beam((hw_bot, y_face - 0.10, z0), (hw_top, y_face - 0.10, z1), rib_d + 0.06, rib_w * 1.4, rib_mat_a)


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
    every_floor_brow: bool = False,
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
    brow_ring = poly.buffer(0.32 if (horizontal_brows or every_floor_brow) else 0.09, join_style=2)
    zf = z0 + floor_h
    fl_i = 1
    while zf < z1 - 0.8:
        use_brow = every_floor_brow or (horizontal_brows and (fl_i % 2 == 0))
        scope.extrude_shapely(brow_ring if use_brow else sp_ring, zf - 0.16, zf + 0.16, wall_mat=mull_mat if every_floor_brow else spandrel_mat, top_mat=mull_mat if use_brow else None)
        zf += floor_h
        fl_i += 1
    scope.extrude_shapely(poly.buffer(0.34 if every_floor_brow else 0.22, join_style=2), z1 - 0.60, z1 + 0.26, wall_mat=mull_mat, top_mat=mull_mat)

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
    """Modern Beijing Subway Line 9 steel-and-glass entrance canopy pavilion (`地铁丰台科技园站`)."""
    sp = scope.child((x, y, 0.15), yaw)
    sp.box((0.0, 0.0, 0.24), (6.0, 10.0, 0.48), m.granite_dark)
    for px in (-2.75, 2.75):
        for py in (-4.5, -1.5, 1.5, 4.5):
            sp.box((px, py, 2.18), (0.22, 0.22, 3.48), m.steel_dark)
        _pane(sp.child((px, 0.0, 0.0), -pi * 0.5 if px < 0 else pi * 0.5), 0.0, 0.0, 0.48, 8.8, 3.18, m.glass_station)
    _pane(sp.child((0.0, 4.55, 0.0), pi), 0.0, 0.0, 0.48, 5.3, 3.18, m.glass_station)
    # Crisp cantilevered roof + Beijing Subway standard navy fascia on front AND road-facing side (`F03-FK-F` right!)
    sp.box((0.0, -0.35, 4.06), (6.6, 10.8, 0.38), m.steel_dark)
    sp.box((0.0, -0.35, 4.28), (6.76, 10.96, 0.12), m.alu_bright)
    sp.box((0.0, -5.78, 4.06), (6.6, 0.16, 0.52), m.sign_navy)
    sp.text_3d(f"北京地铁 {station_name} {exit_code}", (0.0, -5.88, 4.06), 0.35, m.sign_white, max_width=5.9, depth=0.03)
    sp.box((-3.32, -0.35, 4.06), (0.16, 10.6, 0.50), m.sign_navy)
    sp.child((-3.42, -0.35, 4.06), -pi * 0.5).text_3d(f"地铁{station_name} · 9号线", (0.0, -0.05, 0.0), 0.34, m.sign_white, max_width=8.6, depth=0.03)
    # Freestanding Beijing Subway vertical totem pillar
    sp.box((-4.05, -4.8, 2.25), (0.78, 0.30, 4.50), m.sign_navy)
    sp.box((-4.05, -4.8, 4.15), (0.80, 0.32, 0.55), m.sign_red)
    sp.text_3d(exit_code, (-4.05, -4.98, 3.45), 0.44, m.sign_white, max_width=0.62, depth=0.03)


# ============================================================================
# PACKAGE 1 (`fengtai-abp-master`): FENGKE SKYSCRAPER CANYON & ABP HQ MATRIX
# ============================================================================

def _build_fengke_skyscraper_canyon(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    fk = ir.batch("abp_hero_fengke_canyon", category="core")

    # ------------------------------------------------------------------
    # 1. FENGTAI WANDA PLAZA (`丰科万达广场`, `E in [-14083..-13866], N in [-9863..-9631]`)
    #    Upgraded faceted champagne-gold & silver-blue commercial curtain facade, bright multi-panel LED screen,
    #    Wuquan Rd North commercial lightboxes (`F03-FK-R`), and 16F `万达广场` hotel slab (`F03-WH-F`)!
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
    fk.extrude_shapely(wanda_mall_poly, 0.15, 5.4, wall_mat=m.granite_dark, top_mat=None)
    fk.extrude_shapely(wanda_mall_poly, 5.4, 24.8, wall_mat=m.alu_champagne, top_mat=m.roof_dark)
    fk.extrude_shapely(wanda_mall_poly.buffer(0.32, join_style=2), 23.9, 25.0, wall_mat=m.alu_bright, top_mat=m.alu_silver)

    # Rhythmic vertical faceted champagne-gold, bright-silver & recessed blue-glass curtain slots (`F03-FK-F` & `F03-FK-R`!)
    for idx_w, wy_f in enumerate(np.arange(-9742.0, -9650.0, 3.0)):
        fk.box((-14082.85, float(wy_f), 14.9), (0.72, 1.18, 18.5), m.alu_silver if idx_w % 2 == 0 else m.alu_bright, local_yaw=0.26)
        if idx_w % 3 == 1:
            _pane(fk.child((-14082.62, float(wy_f + 1.5), 0.0), -pi * 0.5), 0.0, 0.0, 6.2, 1.45, 16.8, m.glass_sapphire)
    for idx_n, wx_f in enumerate(np.arange(-14058.0, -13874.0, 3.4)):
        fk.box((float(wx_f), -9631.65, 14.9), (1.22, 0.72, 18.5), m.alu_silver if idx_n % 2 == 0 else m.alu_champagne, local_yaw=0.20)
        if idx_n % 3 == 1:
            _pane(fk.child((float(wx_f + 1.7), -9631.92, 0.0), pi), 0.0, 0.0, 6.2, 1.55, 16.8, m.glass_sapphire)

    # Chamfered NW Corner Giant Full-Color Glowing Commercial LED Screen & `万达广场 WANDA PLAZA` Signage (`F03-FK-F` right!)
    nw_led = fk.child((-14074.0, -9641.5, 0.0), radians(-128.0))
    nw_led.box((0.0, -0.40, 14.0), (20.4, 0.56, 8.8), m.alu_bright)
    nw_led.box((0.0, -0.68, 14.0), (19.4, 0.12, 8.0), m.steel_dark)
    nw_led.box((-4.4, -0.76, 14.0), (10.2, 0.08, 7.4), m.led_blue)
    nw_led.box((4.9, -0.76, 14.0), (8.4, 0.08, 7.4), m.led_crimson)
    nw_led.text_3d("丰科万达广场 · 智慧商业中心", (0.0, -0.83, 14.4), 1.08, m.sign_white, max_width=17.6, depth=0.06)
    nw_led.text_3d("万达广场 WANDA PLAZA", (0.0, -0.62, 22.3), 1.72, m.sign_red, max_width=19.2, depth=0.16)
    # Recessed 1F NW Main Entrance Portal beneath the LED screen (`F03-FK-F` far right!)
    nw_led.box((0.0, 0.25, 2.85), (14.5, 1.8, 5.4), m.granite_dark)
    _pane(nw_led, 0.0, -0.48, 0.25, 11.8, 4.4, m.glass_shop)

    # North Facade (`五圈路` side, `F03-FK-R` left-center!): Blue & Gold Merchant Brand Lightboxes + Dark-Brown 1F Vestibule Cube!
    nf_w = fk.child((-14034.0, -9631.5, 0.0), pi)
    nf_w.box((12.0, -0.35, 15.8), (11.5, 0.22, 6.2), m.led_blue)
    nf_w.text_3d("万达影城", (12.0, -0.50, 16.8), 1.15, m.sign_white, max_width=10.2, depth=0.06)
    nf_w.text_3d("IMAX 国际影城", (12.0, -0.50, 14.6), 0.72, m.sign_gold, max_width=10.2, depth=0.05)
    for k_mb, (ux_mb, z_mb, txt_mb, c_mb) in enumerate([
        (-4.5, 18.2, "大玩家超乐场", m.wanda_imax_orange),
        (-15.0, 18.2, "永辉超市", m.post_green),
        (-4.5, 14.2, "海底捞火锅", m.sign_red),
        (-15.0, 14.2, "苏宁易购", m.traffic_blue),
    ]):
        nf_w.box((ux_mb, -0.35, z_mb), (8.6, 0.20, 2.3), c_mb)
        nf_w.text_3d(txt_mb, (ux_mb, -0.48, z_mb), 0.72, m.sign_white, max_width=7.8, depth=0.05)
    # Dark architectural vestibule pavilion in front of North Wanda Mall (`F03-FK-R` left midground!)
    fk.box((-14050.0, -9619.5, 3.35), (15.5, 8.2, 6.4), m.abp_brown)
    fk.box((-14050.0, -9619.5, 6.62), (16.0, 8.6, 0.26), m.alu_silver)

    # Continuous 1F 3D Storefronts along Fengke Rd East (`E = -14082.6`, facing West `-X`)
    _storefront_strip(
        fk.child((-14082.6, -9698.0, 0.0), -pi * 0.5),
        84.0, 0.15, 5.0,
        [("万达广场 1号门", m.sign_red, m.sign_white), ("STARBUCKS 星巴克", m.starbucks_green, m.sign_white),
         ("UNIQLO 优衣库", m.sign_red, m.sign_white), ("HUAWEI 华为旗舰", m.steel_dark, m.sign_white),
         ("HEYTEA 喜茶", m.stone_white, m.steel_dark), ("万达影城 IMAX", m.sign_navy, m.sign_gold),
         ("海底捞火锅", m.sign_red, m.sign_white)],
        m,
        shop_seed_base=10,
    )

    # South-West 16F (`64.5m`) Wanda Hotel/Office Slab with Crisp Horizontal Floor Ribbons & Red `万达广场` Crown (`F03-WH-F` upper-right!)
    wanda_sw_slab = sbox(-14078.0, -9858.0, -14034.0, -9800.0)
    _extrude_curtain_polygon_tower(fk, wanda_sw_slab, 0.15, 64.5, m.glass_sapphire, m.alu_silver, m.steel_dark, m, floor_h=3.85, mull_pitch=3.1, every_floor_brow=True, seed=201)
    fk.cylinder((-14078.5, -9843.5, 61.2), (-14078.1, -9843.5, 61.2), 2.1, m.sign_red, segments=16)
    fk.child((-14078.4, -9825.5, 61.2), -pi * 0.5).text_3d("万达广场", (0.0, -0.35, 0.0), 2.95, m.sign_red, max_width=24.0, depth=0.22)

    # Mid-South 11F (`45.5m`) White-Gridded Wanda C-Tower & 92m Main Wanda Skyscraper + Rooftop Telecom Spire (`F03-WH-F`!)
    wanda_c_cube = sbox(-14078.0, -9790.0, -14028.0, -9748.0)
    _extrude_curtain_polygon_tower(fk, wanda_c_cube, 0.15, 45.5, m.glass_ice, m.stone_white, m.stone_white, m, floor_h=3.8, mull_pitch=3.4, every_floor_brow=True, seed=202)
    wanda_main_tw = sbox(-14022.0, -9842.0, -13972.0, -9768.0)
    _extrude_curtain_polygon_tower(fk, wanda_main_tw, 0.15, 92.0, m.glass_ice, m.alu_bright, m.alu_silver, m, floor_h=4.0, mull_pitch=2.4, seed=203)
    fk.cylinder((-14015.0, -9805.0, 92.0), (-14015.0, -9805.0, 108.0), 0.35, m.alu_mid, segments=8, r2=0.12)

    # Metro Line 9 Fengtai Science Park Station (`地铁丰台科技园站`) Entrance Pavilions (`F03-FK-F` right foreground!)
    _subway_entrance_pavilion(fk, -14088.8, -9668.0, 0.0, "丰台科技园站", "C口", m)
    _subway_entrance_pavilion(fk, -14088.5, -9651.5, pi, "丰台科技园站", "C2口", m)
    _subway_entrance_pavilion(fk, -14088.5, -9572.0, pi, "丰台科技园站", "B口", m)
    _subway_entrance_pavilion(fk, -14149.5, -9656.0, 0.0, "丰台科技园站", "D口", m)

    # ------------------------------------------------------------------
    # 2. JINFENG ENERGY CENTER (`金丰能源中心`, `E in [-14084..-13992], N in [-9556..-9398]`)
    # ------------------------------------------------------------------
    fk.box((-14062.0, -9498.0, 0.17), (52.0, 126.0, 0.06), m.turf_winter)
    jf_sw_base = sbox(-14083.0, -9554.0, -14026.0, -9508.0)
    jf_sw_notch = sbox(-14056.0, -9554.5, -14031.0, -9546.0)
    _extrude_curtain_polygon_tower(fk, jf_sw_base, 0.15, 31.0, m.glass_sapphire, m.stone_white, m.steel_dark, m, floor_h=3.85, mull_pitch=2.1, fin_depth=0.38, seed=210)
    _extrude_curtain_polygon_tower(fk, jf_sw_base.difference(jf_sw_notch), 31.0, 40.2, m.glass_sapphire, m.stone_white, m.steel_dark, m, floor_h=3.85, mull_pitch=2.1, fin_depth=0.38, seed=211)
    _extrude_curtain_polygon_tower(fk, jf_sw_base, 40.2, 46.8, m.glass_sapphire, m.stone_white, m.steel_dark, m, floor_h=3.3, mull_pitch=2.1, fin_depth=0.38, seed=212)

    jf_nw = sbox(-14083.0, -9496.0, -14026.0, -9444.0)
    _extrude_curtain_polygon_tower(fk, jf_nw, 4.8, 41.5, m.glass_sapphire, m.stone_white, m.steel_dark, m, floor_h=3.75, mull_pitch=2.15, fin_depth=0.38, seed=213)
    _storefront_strip(
        fk.child((-14083.1, -9470.0, 0.0), -pi * 0.5),
        48.0, 0.15, 4.65,
        [("金丰能源中心", m.sign_navy, m.sign_white), ("瑞幸咖啡 luckin", m.sign_navy, m.sign_white),
         ("园区智慧展厅", m.steel_dark, m.sign_gold), ("便利蜂 24h", m.wanda_imax_orange, m.sign_white)],
        m,
        shop_seed_base=25,
    )
    jf_bn = fk.child((-14083.5, -9470.0, 0.0), -pi * 0.5)
    jf_bn.box((0.0, -0.16, 9.8), (36.0, 0.28, 6.4), m.stone_white)
    jf_bn.box((0.0, -0.32, 9.8), (34.4, 0.10, 5.6), m.sign_navy)
    jf_bn.text_3d("科技创新 · 绿色智慧能源总部中心", (0.0, -0.40, 9.8), 0.92, m.sign_white, max_width=31.0, depth=0.06)

    jf_ne = osm_polys.get("w1201832687", sbox(-14045.0, -9429.0, -13880.0, -9398.0))
    _extrude_curtain_polygon_tower(fk, jf_ne, 0.15, 48.0, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=3.8, mull_pitch=3.6, horizontal_brows=True, seed=215)

    # ------------------------------------------------------------------
    # 3. CHINA RAILWAY CONSTRUCTION GROUP HQ (`中国中铁建工集团`, `w432044726`, `F03-ZD-F` right!)
    # ------------------------------------------------------------------
    cr_main = sbox(-14062.0, -9326.0, -13880.0, -9244.0)
    fk.extrude_shapely(cr_main, 0.15, 5.0, wall_mat=m.granite_dark, top_mat=None)
    _extrude_curtain_polygon_tower(fk, cr_main, 5.0, 42.8, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=3.75, mull_pitch=3.4, fin_depth=0.52, horizontal_brows=True, seed=220)
    # Symmetrical projecting end stone pavilions & grand West entrance canopy (`F03-ZD-F` right!)
    for ny_wing in (-9320.0, -9250.0):
        fk.box((-14063.2, ny_wing, 22.0), (2.8, 12.5, 43.6), m.stone_cream)
    fk.box((-14065.5, -9285.0, 5.6), (6.8, 18.0, 0.65), m.stone_cream)
    # Rooftop Red Lattice Corporate Sign `中国中铁建工集团` facing WSW toward Fengke Rd (`F03-ZD-F` upper-right!)
    cr_sign = fk.child((-14062.0, -9285.0, 44.6), -pi * 0.5)
    cr_sign.box((0.0, 0.35, 0.0), (46.0, 0.35, 3.6), m.alu_mid)
    cr_sign.text_3d("中国中铁建工集团", (0.0, 0.0, 0.0), 2.35, m.sign_red, max_width=42.0, depth=0.20)

    cr_nw_tw = sbox(-14062.0, -9242.0, -14010.0, -9190.0)
    _extrude_curtain_polygon_tower(fk, cr_nw_tw, 0.15, 56.5, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=3.75, mull_pitch=3.4, horizontal_brows=True, seed=221)

    # ------------------------------------------------------------------
    # 4. HANWEI INTERNATIONAL PLAZA ZONES 2/3/4 (`汉威国际广场`) & NUODE CENTER (`诺德中心`)
    # ------------------------------------------------------------------
    hw_z4_front = sbox(-14218.0, -9962.0, -14162.0, -9906.0)
    _extrude_curtain_polygon_tower(fk, hw_z4_front, 0.15, 54.0, m.glass_ice, m.alu_bright, m.alu_silver, m, floor_h=3.9, mull_pitch=2.0, seed=230)
    # Giant Terracotta-Red Monolith Pylon with White `4`, Dark Side Reveal & `汉威国际` (`F03-WH-R`, `F03-YZ-R`!)
    py4 = fk.child((-14155.8, -9902.2, 0.15), radians(15.0))
    py4.box((0.0, 0.0, 7.95), (3.45, 1.18, 15.9), m.hanwei_red)
    py4.box((1.65, 0.0, 7.95), (0.22, 1.24, 15.7), m.steel_dark)
    for fy_s, ly_s in ((-0.64, 0.0), (0.64, pi)):
        py4.text_3d("4", (0.0, fy_s, 12.6), 3.15, m.sign_white, local_yaw=ly_s, max_width=2.8, depth=0.18)
        py4.text_3d("汉威国际", (0.0, fy_s, 8.65), 0.72, m.steel_dark, local_yaw=ly_s, max_width=3.0, depth=0.08)
        py4.text_3d("HANWEI INT'L", (0.0, fy_s, 7.75), 0.30, m.steel_dark, local_yaw=ly_s, max_width=2.9, depth=0.04)

    # Zone 3 (`汉威国际三区`) Crisp Fine-Mullion Twin Silver-Blue Glass Cubes + Rooftop `H 汉威国际` Logos!
    z3_cubes = [
        (sbox(-14222.0, -9864.0, -14162.0, -9820.0), 54.5, m.glass_ice, 232),
        (sbox(-14224.0, -9806.0, -14162.0, -9754.0), 56.8, m.glass_cyan, 233),
        (sbox(-14222.0, -9738.0, -14162.0, -9694.0), 52.0, m.glass_ice, 234),
        (sbox(-14222.0, -9682.0, -14162.0, -9638.0), 50.0, m.glass_sapphire, 235),
    ]
    for poly_z3, hz3, gmat_z3, sd_z3 in z3_cubes:
        _extrude_curtain_polygon_tower(fk, poly_z3, 0.15, hz3, gmat_z3, m.alu_bright, m.alu_silver, m, floor_h=3.9, mull_pitch=1.95, seed=sd_z3)
    fk.child((-14161.6, -9763.0, 53.6), pi * 0.5).text_3d("H 汉威国际", (0.0, -0.25, 0.0), 2.10, m.steel_dark, max_width=14.5, depth=0.16)
    fk.child((-14161.6, -9648.0, 47.0), pi * 0.5).text_3d("汉威国际广场", (0.0, -0.25, 0.0), 1.65, m.sign_white, max_width=14.0, depth=0.12)

    # Zone 2 & Nuode Center (`汉威二区 & 诺德中心`, `S18_axis` left & `F03-ZD-F` left!)
    fk.box((-14151.8, -9464.0, 1.35), (0.35, 88.0, 2.40), m.hoard_purple)
    fk.box((-14157.0, -9472.0, 2.15), (7.5, 68.0, 4.00), m.hoard_green)

    z2_cubes = [
        (sbox(-14222.0, -9526.0, -14164.0, -9490.0), 44.5, m.glass_ice, False, 240),
        (sbox(-14220.0, -9466.0, -14164.0, -9426.0), 40.5, m.glass_sapphire, False, 241),
        (sbox(-14226.0, -9410.0, -14162.0, -9366.0), 23.0, m.glass_sapphire, True, 242),
        # Soaring 22-Story (`83.5m`) Every-Floor Horizontal-Silver-Banded Nuode Center (`诺德中心`, `S18_axis` & `F03-ZD-F` left!)
        (sbox(-14224.0, -9328.0, -14160.0, -9266.0), 83.5, m.glass_sapphire, True, 243),
    ]
    for poly_z2, hz2, gmat_z2, efb_z2, sd_z2 in z2_cubes:
        _extrude_curtain_polygon_tower(fk, poly_z2, 0.15, hz2, gmat_z2, m.alu_bright, m.alu_silver, m, floor_h=3.75, mull_pitch=2.1, every_floor_brow=efb_z2, seed=sd_z2)
    # Projecting flat cornice overhang & rooftop `诺德中心` emblem on the 83.5m Nuode Center tower (`F03-ZD-F` left!)
    nuode_top = sbox(-14224.0, -9328.0, -14160.0, -9266.0).buffer(0.85, join_style=2)
    fk.extrude_shapely(nuode_top, 83.2, 84.1, wall_mat=m.alu_bright, top_mat=m.roof_dark)
    fk.child((-14192.0, -9328.9, 80.6), 0.0).text_3d("诺德中心 NUODE", (0.0, -0.25, 0.0), 2.05, m.sign_white, max_width=24.0, depth=0.16)
    fk.child((-14159.2, -9297.0, 80.6), pi * 0.5).text_3d("中国中铁 · 诺德中心", (0.0, -0.25, 0.0), 1.95, m.sign_gold, max_width=26.0, depth=0.16)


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
    """Signature 6-9 story Fengtai ABP detached corporate headquarters villa cube (`总部基地独栋楼`)."""
    b = scope.child((cx, cy, 0.0), radians(yaw_deg))
    fh = 3.65
    z_base = 7.40
    z_top = z_base + (n_floors - 2) * fh
    hx, hy = 0.5 * wx, 0.5 * dy

    # 1-2F dark espresso-brown dry-hung granite piers & recessed clear-glass colonnade (`Z = 0.15..7.40 m`)
    b.box((0.0, 0.0, 0.30), (wx + 0.5, dy + 0.5, 0.45), m.granite_dark)
    b.box((0.0, 0.0, 0.5 * (0.45 + z_base)), (wx - 1.0, dy - 1.0, z_base - 0.45), m.glass_abp)
    b.box((0.0, 0.0, 0.5 * (0.45 + z_base)), (wx - 2.0, dy - 2.0, z_base - 0.55), m.blinds[seed % len(m.blinds)])
    b.box((0.0, 0.0, z_base - 0.32), (wx + 0.28, dy + 0.28, 0.64), m.abp_brown)
    for sx in (-1.0, -0.34, 0.34, 1.0):
        for sy in (-1.0, 1.0):
            b.box((sx * (hx - 0.48), sy * (hy - 0.48), 0.5 * z_top), (0.96, 0.96, z_top), m.abp_brown)

    # Double-height recessed corporate entrance portal, dark granite name-wall & white stone lions (`F04-QT-F/R`!)
    if recessed_portal_west:
        b.box((-hx - 0.75, 0.0, 3.85), (1.7, 7.8, 0.44), m.stone_cream)
        for py_l in (-3.3, 3.3):
            b.box((-hx - 0.55, py_l, 1.95), (0.64, 0.64, 3.65), m.stone_cream)
            b.box((-hx - 1.50, py_l * 0.74, 0.45), (0.58, 0.44, 0.62), m.stone_white)
            b.cylinder((-hx - 1.50, py_l * 0.74, 0.76), (-hx - 1.50, py_l * 0.74, 1.22), 0.21, m.stone_white, segments=8)
        # Low black-granite corporate monument wall (`北京丰台科技园建设发展有限公司`, `F04-QT-R` left!)
        b.box((-hx - 2.35, -5.8, 0.85), (0.45, 7.8, 1.35), m.granite_dark)
        b.child((-hx - 2.60, -5.8, 0.92), -pi * 0.5).text_3d("北京丰台科技园建设发展有限公司", (0.0, -0.04, 0.0), 0.34, m.sign_gold, max_width=7.2, depth=0.03)

    # 3F..Top Gridded Curtain-Wall Cube with Crisp Silver Window Sash Frames & Dark-Brown Pilasters (`F04-MG-F/R`!)
    cube_poly = sbox(-hx, -hy, hx, hy)
    _extrude_curtain_polygon_tower(b, cube_poly, z_base, z_top, m.glass_abp, m.alu_silver, m.abp_brown, m, floor_h=fh, mull_pitch=2.3, fin_depth=0.20, seed=seed)

    # Stepped Top-Floor Penthouse Crown
    b.box((-0.06 * wx, 0.04 * dy, z_top + 1.48), (0.70 * wx, 0.68 * dy, 2.95), m.abp_taupe)
    b.box((-0.06 * wx, 0.04 * dy, z_top + 3.00), (0.73 * wx, 0.71 * dy, 0.24), m.abp_brown)

    if plaque_nw:
        b.box((-hx + 1.85, hy + 0.08, 5.85), (3.3, 0.14, 1.08), m.abp_brown)
        b.box((-hx + 2.85, hy + 0.14, 5.85), (0.88, 0.08, 0.88), m.sign_red)
        b.text_3d(plaque_nw, (-hx + 1.85, hy + 0.20, 5.85), 0.33, m.sign_white, local_yaw=pi, max_width=3.0, depth=0.03)

    if roof_sign and sign_mat is not None:
        b.box((0.0, -hy + 0.25, z_top + 1.30), (0.76 * wx, 0.16, 1.90), m.steel_dark)
        b.text_3d(roof_sign, (0.0, -hy + 0.10, z_top + 1.30), 1.18, sign_mat, max_width=0.72 * wx, depth=0.09)


def _build_abp_headquarters_matrix(ir: Any, m: SimpleNamespace) -> None:
    abp = ir.batch("abp_hero_headquarters_matrix", category="core")

    # NW Corner 1-Story Grey-White Companion Retail Gatehouse (`永和大王` + Wood Terrace Fence, `F04-AB-F/R`)
    nw_pav = abp.child((-15188.5, -9805.8, 0.15), radians(-26.0))
    nw_pav.box((0.0, 0.0, 2.25), (14.8, 8.6, 4.50), m.stone_white)
    nw_pav.box((0.0, 0.0, 4.56), (15.1, 8.9, 0.22), m.steel_dark)
    for wx_p in (-4.4, -0.8, 3.0):
        _pane(nw_pav, wx_p, -4.34, 0.45, 2.7, 2.75, m.glass_shop)
    nw_pav.box((-4.4, -4.42, 3.65), (5.2, 0.24, 0.92), m.sign_red)
    nw_pav.text_3d("永和大王", (-4.4, -4.56, 3.65), 0.48, m.sign_white, max_width=4.6, depth=0.04)
    _pane(nw_pav.child((7.44, -1.2, 0.0), pi * 0.5), 0.0, 0.0, 0.35, 3.2, 2.65, m.glass_shop)
    nw_pav.box((-1.0, -6.2, 0.52), (17.5, 0.26, 0.92), m.wood_slat)
    nw_pav.box((9.2, -1.8, 1.35), (2.8, 0.45, 2.60), m.abp_brown)

    _build_abp_hq_cube(abp, m, -15198.0, -9783.0, 22.5, 20.0, 6, yaw_deg=-26.0, roof_sign="凤凰医疗集团", sign_mat=m.sign_red, seed=301)
    _build_abp_hq_cube(abp, m, -15229.0, -9768.0, 22.5, 20.0, 7, yaw_deg=-26.0, seed=302)
    _build_abp_hq_cube(abp, m, -15260.0, -9753.0, 23.0, 20.5, 7, yaw_deg=-26.0, roof_sign="总部科创大厦", sign_mat=m.traffic_blue, seed=303)

    # SW Quadrant (`S18_facade` left & `F04-AB-R` left)
    sw_can = abp.child((-15216.0, -9835.0, 0.15), radians(-24.0))
    sw_can.box((0.0, 0.0, 4.35), (17.5, 9.8, 0.58), m.stone_white)
    sw_can.box((0.0, 0.0, 4.58), (17.7, 10.0, 0.22), m.sign_red)
    for cx_p in (-6.5, -2.2, 2.2, 6.5):
        sw_can.cylinder((cx_p, -3.5, 0.0), (cx_p, -3.5, 4.08), 0.20, m.stone_white, segments=10)
    abp.box((-15203.5, -9826.5, 4.15), (1.90, 0.65, 8.00), m.sign_red, local_yaw=0.25)
    abp.text_3d("ABP 总部基地", (-15203.5, -9826.9, 6.10), 0.38, m.sign_white, local_yaw=0.25, max_width=1.7, depth=0.04)

    _build_abp_hq_cube(abp, m, -15232.0, -9801.0, 24.0, 22.0, 9, yaw_deg=-62.0, roof_sign="中国三峡", sign_mat=m.traffic_blue, seed=305)
    _build_abp_hq_cube(abp, m, -15245.0, -9845.0, 25.0, 22.0, 7, yaw_deg=-62.0, roof_sign="华电重工", sign_mat=m.sign_red, seed=306)
    _build_abp_hq_cube(abp, m, -15195.0, -9880.0, 24.5, 21.5, 7, yaw_deg=-25.0, seed=307)

    # NE Quadrant (`S18_facade` right!)
    _build_abp_hq_cube(abp, m, -15137.5, -9802.0, 26.5, 22.5, 7, yaw_deg=-25.0, roof_sign="ABP 总部大厦", sign_mat=m.sign_red, seed=308)
    ws = abp.child((-15157.0, -9817.5, 0.15), radians(-20.0))
    ws.box((0.0, 0.0, 1.65), (12.8, 0.42, 3.30), m.wood_slat)
    ws.text_3d("总部基地 · 企业花园", (0.0, -0.26, 1.75), 0.46, m.sign_white, max_width=8.5, depth=0.04)

    # Guangchang S 2nd Rd East Forecourt, White Dome & Visitor Loop (`F04-QT-F`, `F04-QT-R`)
    qt_gate = abp.child((-15120.5, -9762.5, 0.15), radians(-28.0))
    qt_gate.box((0.0, 0.0, 0.55), (1.1, 3.6, 1.10), m.steel_dark)
    qt_gate.beam((0.0, 1.4, 0.95), (0.0, 5.4, 0.95), 0.08, 0.10, m.sign_white)
    qt_gate.box((1.2, -1.6, 1.15), (2.4, 0.18, 1.75), m.traffic_blue)
    qt_gate.text_3d("总部基地五区 · 访客停车", (1.2, -1.72, 1.25), 0.24, m.sign_white, max_width=2.1, depth=0.02)
    qt_gate.box((2.4, -5.8, 1.45), (3.4, 2.8, 2.90), m.stone_white)
    qt_gate.box((2.4, -5.8, 2.75), (3.6, 3.0, 0.42), m.steel_dark)
    qt_gate.cylinder((6.2, -7.2, 0.0), (6.2, -7.2, 2.2), 3.1, m.stone_white, segments=16, r2=2.2)
    qt_gate.cylinder((6.2, -7.2, 2.2), (6.2, -7.2, 3.3), 2.2, m.stone_white, segments=16, r2=0.4)
    abp.box((-15111.0, -9756.0, 0.24), (11.0, 32.0, 0.20), m.turf_winter, local_yaw=radians(62.0))
    abp.box((-15114.0, -9757.0, 0.48), (1.1, 26.0, 0.52), m.hedge_green, local_yaw=radians(62.0))

    _build_abp_hq_cube(
        abp, m, -15089.0, -9746.0, 23.0, 21.0, 7, yaw_deg=62.0,
        roof_sign="丰台科技园建设发展", sign_mat=m.traffic_blue, recessed_portal_west=True, seed=312,
    )
    _build_abp_hq_cube(
        abp, m, -15104.0, -9774.0, 22.5, 20.5, 6, yaw_deg=62.0,
        roof_sign="威瑞信达科技", sign_mat=m.traffic_blue, seed=313,
    )

    # ABP Zone 9 North Security Gate & Building 8 (`F04-MG-F`, `F04-MG-R`)
    mg = abp.child((-15001.5, -9872.2, 0.12), radians(-11.0))
    mg.box((0.0, 0.0, 0.08), (2.4, 5.4, 0.16), m.granite_light)
    mg.box((0.0, -0.4, 1.42), (1.95, 2.55, 2.68), m.steel_dark)
    for sx_g in (-0.99, 0.99):
        _pane(mg.child((sx_g, -0.4, 0.0), -pi * 0.5 if sx_g < 0 else pi * 0.5), 0.0, 0.0, 0.72, 2.15, 1.65, m.glass_station)
    _pane(mg.child((0.0, 0.89, 0.0), pi), 0.0, 0.0, 0.72, 1.65, 1.65, m.glass_station)
    mg.box((0.0, -0.4, 2.86), (2.22, 2.85, 0.34), m.sign_red)
    for sgn_b in (-1.0, 1.0):
        mg.box((sgn_b * 1.05, 1.65, 0.62), (0.28, 0.28, 1.15), m.steel_dark)
        mg.beam((sgn_b * 1.15, 1.65, 0.98), (sgn_b * 4.2, 1.65, 0.98), 0.07, 0.09, m.sign_white)
    mg.box((1.05, 2.35, 0.88), (0.52, 0.16, 1.55), m.sign_red)
    mg.text_3d("入口", (1.05, 2.45, 1.10), 0.22, m.sign_white, local_yaw=pi, max_width=0.44, depth=0.02)
    mg.box((-5.2, 1.95, 0.45), (3.6, 0.08, 0.78), m.sign_white)

    _build_abp_hq_cube(abp, m, -14981.5, -9883.0, 22.0, 20.0, 6, yaw_deg=-11.0, plaque_nw="南四环西路188号九区 8", seed=320)
    _build_abp_hq_cube(abp, m, -15022.5, -9878.5, 21.5, 19.5, 6, yaw_deg=-11.0, seed=321)
    _build_abp_hq_cube(abp, m, -15054.0, -9872.0, 21.5, 19.5, 6, yaw_deg=-11.0, seed=322)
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
    #    DEEP-POLISH `rev_02_polish`:
    #      - Crisscrossing Silver-White & Warm Terracotta-Gold 3D Diamond/Argyle Lattice Facade (`银白与暖金褐斜交菱形立体网格幕墙`),
    #      - Tall Multi-Story Recessed Glass Entrance Atrium (`2号门挑高内凹玻璃中庭` + festive red/gold mural & red hanging lanterns),
    #      - Sweeping Stepped Horizontal Silver-White Pleated Louver Crown & Sharp East Acute Cantilever Prow (`F05-XG-R`!),
    #      - Rounded NW 3D Deep-Louvered Terracotta-Gold Overhang + Giant Framed Blue LED Screen + 2F Glazed `STARBUCKS COFFEE`,
    #      - Bold `万达广场 WANDA PLAZA` Red/White 3D Logos & Vertical Colorful Merchant Lightbox Banners (`万达影城`/`永辉超市`/`大玩家`),
    #      - 24.5m High-Mast Circular Halo Floodlight Pole, Smart Express Lockers, Granite Sphere Bollards, and Fixed NE Striped Facade!
    # ------------------------------------------------------------------
    wanda_poly = osm_polys.get(
        "w705955724",
        Polygon([
            (-8214.01, -10752.22), (-8213.03, -10851.51), (-8102.20, -10850.43), (-8101.06, -10967.20),
            (-7940.02, -10965.91), (-7941.71, -10772.08), (-7978.52, -10729.72), (-8145.08, -10731.37),
        ]),
    )
    # Recess east_body north boundary by 1.8m (`N <= -10731.6`) so NE horizontal stone bands, windows & pilasters stand cleanly proud in sunlight!
    east_body = wanda_poly.intersection(sbox(-8102.5, -10968.0, -7939.0, -10731.6))
    if not east_body.is_empty:
        xg.extrude_shapely(east_body, 0.15, 19.6, wall_mat=m.wanda_stripe_dk, top_mat=m.roof_dark)

    # Recessed Warm Interior Core behind the Entire West & North-West Wing (`E in [-8211..-8125], N in [-10850..-10734], Z = 0.15..18.8 m`)
    west_core = sbox(-8211.0, -10850.0, -8125.0, -10734.0)
    xg.extrude_shapely(west_core, 0.15, 18.6, wall_mat=m.lobby_wall, top_mat=m.roof_dark)
    for z_fl in (5.2, 9.8, 14.2):
        xg.extrude_shapely(west_core.buffer(1.4), z_fl - 0.18, z_fl + 0.18, wall_mat=m.floor_slab, top_mat=None)

    # A) 1F-2F Glazed Perimeter Retail & `STARBUCKS COFFEE` Corner Flagship (`Z = 0.15..9.2 m`)
    #    1) North Gate #2 Recessed Atrium & Storefronts along Huaifang South Rd (`N = -10731.5`, facing `+Y` North -> `yaw = pi`)
    ng2 = xg.child((-8168.0, -10731.5, 0.0), pi)
    _storefront_strip(
        ng2.child((0.0, 1.35, 0.0), 0.0),
        84.0, 0.15, 5.1,
        [
            ("肯德基 KFC", m.sign_red, m.sign_white),
            ("麦当劳 McDonald's", m.steel_dark, m.sign_gold),
            ("北京槐房万达广场 2号门", m.sign_red, m.sign_white),
            ("STARBUCKS COFFEE 星巴克", m.starbucks_green, m.sign_white),
            ("STARBUCKS 臻选咖啡", m.steel_dark, m.sign_gold),
            ("周大福 CHOW TAI FOOK", m.sign_red, m.sign_gold),
        ],
        m,
        shop_seed_base=40,
    )
    # 2F Glazed Starbucks & Dining Mezzanine Windows (`Z = 5.25..9.25 m`) + Dark Structural Colonnade Pillars (`F05-XG-F/R` & `S17_facade`!)
    _pane(ng2, 22.0, 0.45, 5.25, 38.0, 3.95, m.glass_shop)
    for ux_c in (-38.0, -26.0, -14.0, -2.0, 10.0, 22.0, 34.0):
        ng2.box((ux_c, 0.15, 4.75), (0.88, 0.88, 9.2), m.steel_dark)

    #    2) Tall Multi-Story Recessed Clear-Glass Entrance Atrium (`2号门挑高内凹玻璃中庭`, `ux in [-15.0 .. +15.0]`, `Z = 5.2..16.8 m`, `S17_facade` center!)
    _pane(ng2, 0.0, 0.35, 5.2, 31.0, 11.6, m.glass_ice)
    # Crisp dark rectangular atrium curtain-wall mullions (`3.1m x 2.9m` grid!)
    for ux_m in np.linspace(-15.0, 15.0, 11):
        ng2.box((float(ux_m), 0.26, 11.0), (0.14, 0.22, 11.6), m.steel_dark)
    for uz_m in (8.1, 11.0, 13.9, 16.7):
        ng2.box((0.0, 0.26, uz_m), (31.2, 0.22, 0.14), m.steel_dark)
    # Festive red-and-gold atrium interior graphic display behind the clear glass + 4 Red Hanging Lanterns over Gate 2 (`S17_facade`!)
    ng2.box((2.5, 0.75, 11.6), (20.5, 0.14, 7.6), m.poster_warm)
    ng2.text_3d("万达广场 · 欢聚新宫", (2.5, 0.62, 11.8), 1.15, m.sign_gold, max_width=18.0, depth=0.06)
    ng2.box((0.0, -0.35, 5.35), (16.5, 1.45, 0.36), m.steel_dark)
    for ux_ln in (-4.8, -1.6, 1.6, 4.8):
        ng2.cylinder((ux_ln, -0.85, 4.55), (ux_ln, -0.85, 5.10), 0.32, m.sign_red, segments=10)
    # Bold `万达广场 WANDA PLAZA` Red/White 3D Illuminated Logo crowning the North Entrance Atrium!
    ng2.box((0.0, -0.65, 16.15), (18.6, 0.36, 1.75), m.steel_dark)
    ng2.text_3d("万达广场 WANDA PLAZA", (0.0, -0.88, 16.15), 1.25, m.sign_red, max_width=17.6, depth=0.14)

    #    3) Left Projecting Trapezoidal 3D Silver-White Diamond/Argyle Lattice Portal (`ux in [-42.5 .. -15.5]`, `Z = 0.15..11.6 m`, `S17_facade` & `F05-XG-R`!)
    #       Notice in `ng2` (`origin E=-8168, yaw=pi`), `ux = -29.0` corresponds to `E = -8139.0` (`E in [-8152.5 .. -8125.5]`)!
    trap_sc = ng2.child((-29.0, -0.45, 0.0), 0.0)
    # Solid backing prism + recessed 1F glass shopfront opening in the lower center of the trapezoid!
    trap_sc.prism([(-13.5, 0.08), (13.5, 0.08), (8.2, 0.85), (-11.5, 0.85)], 5.1, 11.6, m.stone_white)
    for sgn_leg, leg_w in ((-10.2, 6.6), (10.2, 6.6)):
        trap_sc.box((sgn_leg, 0.42, 2.65), (leg_w, 0.82, 5.0), m.stone_white)
    _diamond_argyle_lattice_wall(
        trap_sc, 27.0, 5.1, 11.6,
        bg_mat=m.stone_white,
        accent_panel_mat=m.alu_silver,
        rib_mat_a=m.steel_dark,
        rib_mat_b=m.alu_bright,
        pitch_u=2.1,
        pitch_z=2.15,
        rib_w=0.12,
        rib_d=0.18,
        y_face=0.0,
        trap_inset_top=4.8,
    )
    # Continue the 3D diamond lattice down the left & right flanking piers (`Z = 0.25..5.1 m`) framing the 1F storefront!
    for ux_pier in (-10.2, 10.2):
        _diamond_argyle_lattice_wall(
            trap_sc.child((ux_pier, 0.0, 0.0), 0.0), 6.4, 0.25, 5.1,
            bg_mat=m.stone_white,
            accent_panel_mat=m.alu_silver,
            rib_mat_a=m.steel_dark,
            rib_mat_b=m.alu_bright,
            pitch_u=1.6,
            pitch_z=1.65,
            rib_w=0.10,
            rib_d=0.16,
            y_face=0.0,
        )
    # Upper 3F-4F Silver-Framed Clerestory Glass Ribbon above the trapezoidal diamond portal (`Z = 11.6..16.8 m`, `F05-XG-R` left!)
    _pane(ng2, -29.0, 0.15, 11.6, 26.5, 5.2, m.glass_ice)
    for ux_cl in np.linspace(-42.0, -16.0, 8):
        ng2.box((float(ux_cl), 0.05, 14.2), (0.16, 0.24, 5.2), m.steel_dark)

    # B) Rounded NW Overhanging 3D Terracotta-Gold Louvered Rotunda + West Facade Crisscrossing Silver-White & Warm Terracotta-Gold 3D Diamond/Argyle Lattice!
    #    (`S17_facade` right, `F05-XG-F` hero center-right, `F05-XL-F/R` background!)
    nw_rotunda = sbox(-8212.2, -10766.0, -8176.5, -10732.2).buffer(3.0, quad_segs=10)
    xg.extrude_shapely(nw_rotunda, 8.9, 18.6, wall_mat=m.wanda_terracotta_dk, top_mat=m.wanda_terracotta)
    # Deep 3D alternating terracotta-gold horizontal baguette louvers (`0.68m` pitch, `0.28m` relief so individual louvers catch crisp sun & shadow!)
    louver_ring = nw_rotunda.buffer(0.26)
    for zl in np.arange(9.25, 18.45, 0.68):
        xg.extrude_shapely(louver_ring, float(zl), float(zl + 0.30), wall_mat=m.wanda_terracotta, top_mat=m.wanda_gold_bronze)

    # Giant High-Contrast Framed Blue LED Advertising Screen on North Face of NW Terracotta Overhang (`S17_facade` right & `F05-XG-F` center!)
    ng2.box((25.5, -2.18, 13.9), (17.2, 0.46, 6.6), m.steel_dark)
    ng2.box((25.5, -2.44, 13.9), (16.2, 0.10, 5.8), m.led_blue)
    ng2.text_3d("万达广场 · 独家商业巨幕", (25.5, -2.52, 14.5), 0.96, m.sign_white, max_width=14.8, depth=0.06)
    ng2.text_3d("BEIJING HUAIFANG WANDA PLAZA", (25.5, -2.52, 12.8), 0.48, m.sign_gold, max_width=14.5, depth=0.04)

    # West Elevation (`E = -8214.2`, `N in [-10908 .. -10766]`):
    # 1F Glazed Storefronts + 2F-4F Crisscrossing Silver-White & Warm Terracotta-Gold 3D Diamond/Argyle Lattice Curtain Wall!
    wf = xg.child((-8214.2, -10837.0, 0.0), -pi * 0.5)
    _storefront_strip(
        wf.child((0.0, 0.6, 0.0), 0.0),
        132.0, 0.15, 5.1,
        [
            ("STARBUCKS 星巴克", m.starbucks_green, m.sign_white),
            ("槐房万达广场 1号门", m.sign_red, m.sign_white),
            ("UNIQLO 优衣库", m.sign_red, m.sign_white),
            ("永辉超市 YONGHUI", m.post_green, m.sign_white),
            ("HUAWEI 华为智能生活馆", m.steel_dark, m.sign_white),
            ("大玩家超乐场", m.wanda_imax_orange, m.sign_white),
            ("海底捞火锅", m.sign_red, m.sign_gold),
            ("万达宝贝王", m.traffic_blue, m.sign_white),
        ],
        m,
        shop_seed_base=90,
    )
    _diamond_argyle_lattice_wall(
        wf, 138.0, 5.4, 19.2,
        bg_mat=m.wanda_terracotta_dk,
        accent_panel_mat=m.wanda_gold_bronze,
        rib_mat_a=m.alu_bright,
        rib_mat_b=m.wanda_terracotta,
        pitch_u=3.6,
        pitch_z=3.4,
        rib_w=0.22,
        rib_d=0.30,
        y_face=-0.25,
    )
    # West Facade Bold `万达广场 WANDA PLAZA` Red/White 3D Logo + Red Emblem (`F05-XG-F` upper-right & `F05-XL-F/R`!)
    xg.cylinder((-8215.6, -10772.0, 15.8), (-8215.2, -10772.0, 15.8), 2.15, m.sign_red, segments=16)
    wf_logo = xg.child((-8215.3, -10789.5, 15.8), -pi * 0.5)
    wf_logo.text_3d("万达广场", (0.0, -0.35, 0.75), 2.75, m.sign_red, max_width=22.0, depth=0.22)
    wf_logo.text_3d("WANDA PLAZA", (0.0, -0.35, -1.35), 1.05, m.sign_white, max_width=22.0, depth=0.14)

    # Vertical Colorful Merchant Lightbox Banners on West & NW Commercial Facade (`万达影城`, `永辉超市`, `大玩家`, `海底捞`, `优衣库`!)
    west_banners = [
        (-10808.0, m.sign_navy, "万达影城"),
        (-10817.5, m.post_green, "永辉超市"),
        (-10827.0, m.wanda_imax_orange, "大玩家"),
        (-10836.5, m.sign_red, "海底捞"),
        (-10846.0, m.sign_red, "优衣库"),
        (-10855.5, m.traffic_blue, "苏宁易购"),
    ]
    for ny_bn, mat_bn, txt_bn in west_banners:
        bs = xg.child((-8215.0, ny_bn, 0.0), -pi * 0.5)
        bs.box((0.0, -0.18, 12.2), (3.4, 0.28, 9.6), m.alu_bright)
        bs.box((0.0, -0.35, 12.2), (3.0, 0.12, 9.0), mat_bn)
        for ki, ch in enumerate(txt_bn):
            bs.text_3d(ch, (0.0, -0.44, 15.2 - ki * 1.95), 1.25, m.sign_white, max_width=2.6, depth=0.07)

    # C) Sweeping Stepped Horizontal Silver-White Pleated Louver Crown + Dramatic East Acute Diagonal Prow (`Z = 16.9..24.2 m`)
    #    Covers the entire North & West brow (`E in [-8215.5 .. -8118.5]`) with deep dark shadow reveals & open cantilevered east louver fingers (`S17_facade` & `F05-XG-R`!)
    silver_crown_pts = [
        (-8215.2, -10906.0), (-8215.2, -10733.0), (-8211.2, -10729.4),
        (-8122.5, -10729.4), (-8128.5, -10742.5), (-8199.0, -10742.5), (-8199.0, -10906.0),
    ]
    silver_crown = orient(Polygon(silver_crown_pts), sign=1.0)
    xg.extrude_shapely(silver_crown, 17.0, 24.0, wall_mat=m.alu_shadow, top_mat=m.roof_dark)
    crown_blade = silver_crown.buffer(0.36, join_style=2)
    for idx_cb, zl_s in enumerate(np.arange(17.25, 23.95, 0.78)):
        b_mat_c = m.alu_bright if idx_cb % 2 == 0 else m.alu_silver
        xg.extrude_shapely(crown_blade, float(zl_s), float(zl_s + 0.38), wall_mat=b_mat_c, top_mat=m.alu_bright)
        # Staggered silver panel accents seen across the upper fascia in `S17_facade` & `F05-XG-R`!
        for k_st in range(5):
            ux_st = -8202.0 + k_st * 17.5 + (idx_cb % 3) * 4.2
            xg.box((ux_st, -10728.95, float(zl_s + 0.19)), (7.2, 0.22, 0.40), m.stone_white if (k_st + idx_cb) % 2 == 0 else m.alu_mid)
        # Open cantilevered East Acute Prow horizontal louver fingers jutting out over Golden Street (`E = -8123 -> -8116.5`, `S17_facade` & `F05-XG-R` upper-left!)
        prow_len = 6.8 - idx_cb * 0.45
        xg.beam((-8124.0, -10729.3, float(zl_s + 0.19)), (-8124.0 + prow_len, -10729.3, float(zl_s + 0.19)), 0.55, 0.34, m.alu_bright)

    # SW Curved Orange IMAX Cinema Volume (`F05-NK-R` right background!)
    sw_imax = sbox(-8156.0, -10966.0, -8096.0, -10912.0).buffer(3.5, quad_segs=8)
    xg.extrude_shapely(sw_imax, 0.15, 22.8, wall_mat=m.wanda_imax_orange, top_mat=m.roof_dark)
    xg.child((-8132.0, -10969.6, 17.8), 0.0).text_3d("万达影城 IMAX", (0.0, -0.25, 0.0), 1.95, m.sign_white, max_width=24.0, depth=0.16)

    # D) Huaifang Golden Street (`槐房金街`) Rounded Horizontal-Louver Block (`E in [-8114.5..-8095.5]`) & Open Filigree Skybridges (`S17_facade` & `F05-XG-R` far left!)
    gs_blk = sbox(-8114.0, -10764.0, -8096.0, -10731.2).buffer(1.2, quad_segs=6)
    xg.extrude_shapely(gs_blk, 0.15, 17.4, wall_mat=m.alu_shadow, top_mat=m.roof_dark)
    for zl_g in np.arange(4.8, 17.3, 0.66):
        xg.extrude_shapely(gs_blk.buffer(0.24), float(zl_g), float(zl_g + 0.28), wall_mat=m.alu_bright, top_mat=None)
    xg.child((-8105.0, -10729.8, 18.4), pi).text_3d("槐房金街", (0.0, -0.25, 0.0), 1.65, m.sign_red, max_width=15.0, depth=0.16)
    for z_brg in (8.6, 13.0):
        xg.beam((-8126.0, -10739.5, z_brg), (-8113.5, -10739.5, z_brg), 3.4, 2.2, m.wanda_terracotta)

    # E) Fixed North-East Striped Stone Facade, Sunken `P` Ramp & NE Open Square Lattice Pavilion Tower (`F05-DM-F` & `F05-DM-R` 1:1!)
    #    1) West-of-East-Section Dark Louver Wing (`E in [-8095..-8025], N = -10730.8`)
    xg.box((-8060.0, -10735.5, 9.8), (69.0, 10.0, 19.3), m.alu_shadow)
    for zl_e in np.arange(5.4, 19.0, 0.95):
        xg.box((-8060.0, -10730.4, float(zl_e)), (68.5, 0.30, 0.38), m.alu_silver)
    #    2) Higher 4F Classical Warm-Beige Stone Bay (`E in [-8025.0..-8003.0], N in [-10752..-10730.0], Z = 0.15..23.6 m`, `F05-DM-F` far right!)
    xg.box((-8014.0, -10741.0, 11.9), (22.0, 22.0, 23.5), m.stone_cream)
    xg.box((-8014.0, -10741.0, 23.4), (22.8, 22.8, 0.65), m.stone_white)
    for wx_w in (-8020.2, -8014.0, -8007.8):
        xg.box((wx_w, -10729.95, 14.8), (3.8, 0.32, 11.4), m.wanda_stripe_dk)
        for wz_w in (10.4, 16.0):
            _pane(xg.child((wx_w, -10729.74, 0.0), pi), 0.0, 0.0, wz_w, 2.4, 3.6, m.glass_abp)
        _pane(xg.child((wx_w, -10729.85, 0.0), pi), 0.0, 0.0, 0.6, 3.4, 4.4, m.glass_shop)

    #    3) Sunken Underground Parking Ramp Walls, Railings & Blue-Topped `P` Pylon (`(-8009.0, -10723.5)`, `F05-DM-F` right foreground!)
    ug = xg.child((-8009.0, -10723.8, 0.0), 0.0)
    ug.box((0.0, -1.8, 0.68), (8.4, 8.2, 1.25), m.stone_cream)
    ug.box((0.0, -1.8, 1.48), (8.6, 8.4, 0.08), m.alu_bright)
    ug.box((-4.8, 2.1, 1.60), (0.68, 0.30, 3.05), m.stone_white)
    ug.box((-4.8, 2.1, 2.90), (0.74, 0.34, 0.58), m.traffic_blue)
    ug.text_3d("P", (-4.8, 2.30, 2.90), 0.40, m.sign_white, local_yaw=pi, max_width=0.52, depth=0.03)
    ug.box((-0.4, -2.0, 1.12), (4.2, 0.14, 0.78), m.traffic_blue)
    ug.text_3d("地下停车场 → 入口", (-0.4, -1.88, 1.12), 0.30, m.sign_white, local_yaw=pi, max_width=3.8, depth=0.03)

    #    4) Crisp Alternating Light-Silver & Dark-Slate Horizontal-Striped Masonry Wall (`E in [-8003.0..-7978.0], N = -10730.6, Z = 0.15..19.2 m`, `F05-DM-F/R`!)
    xg.box((-7990.5, -10731.1, 9.7), (25.0, 1.2, 19.1), m.wanda_stripe_dk)
    for fl_s in range(11):
        zs = 4.6 + fl_s * 1.32
        if fl_s % 2 == 0:
            xg.box((-7990.5, -10730.38, zs + 0.33), (24.8, 0.36, 0.68), m.wanda_stripe_lt)
    # 2F Warm-Tan Rusticated Brick Surround (`E in [-7998.5..-7985.5], Z = 7.4..13.2 m`) + Recessed Windows + Vertical Pilaster Stairwell (`E = -7982.2`)!
    xg.box((-7992.0, -10730.18, 10.3), (13.2, 0.46, 5.8), m.wanda_gold_bronze)
    xg.box((-7992.0, -10730.08, 10.1), (11.6, 0.42, 4.8), m.wanda_stripe_dk)
    for wx_dm in (-8000.2, -7995.5, -7991.5, -7987.5, -7979.6):
        for wz_dm in (1.2, 8.5, 14.4):
            _pane(xg.child((wx_dm, -10729.82, 0.0), pi), 0.0, 0.0, wz_dm, 1.65, 2.75, m.glass_shop if wz_dm < 3.0 else m.glass_ice)
    # Light-grey vertical pilaster portal frame around tall stairwell window (`E = -7982.2`, `F05-DM-F` & `F05-DM-R`!)
    for dx_pl in (-1.5, 1.5):
        xg.box((-7982.2 + dx_pl, -10729.95, 9.75), (0.85, 0.68, 19.2), m.stone_white)
    xg.box((-7982.2, -10729.95, 19.1), (3.85, 0.68, 0.75), m.stone_white)
    _pane(xg.child((-7982.2, -10729.80, 0.0), pi), 0.0, 0.0, 5.2, 2.1, 13.2, m.glass_sapphire)
    # Raised landscaped terrace with dark-green slate planter curb & stainless railing along `E in [-8002..-7978]` (`F05-DM-F/R`!)
    xg.box((-7990.0, -10726.8, 0.52), (23.5, 6.2, 0.75), m.post_green)
    xg.box((-7990.0, -10723.6, 1.15), (23.5, 0.08, 0.65), m.alu_bright)

    #    5) NE Corner Tower (`(-7975.8, -10732.0), Z = 0.15..20.5 m`) + Open Square Filigree Pavilion Crown (`Z = 20.5..26.2 m`) + Orange `万槐金街购物中心` Banner (`F05-DM-R` left!)
    ptx, pty = -7975.8, -10732.2
    xg.box((ptx, pty, 10.3), (6.2, 6.2, 20.3), m.stone_cream)
    _pane(xg.child((ptx, pty + 3.14, 0.0), pi), 0.0, 0.0, 6.0, 2.8, 8.5, m.glass_sapphire)
    for dx_p in (-2.5, 2.5):
        for dy_p in (-2.5, 2.5):
            xg.box((ptx + dx_p, pty + dy_p, 23.2), (0.58, 0.58, 5.2), m.stone_cream)
    # Open decorative Chinese lattice screen inside top of pavilion (`F05-DM-F` & `F05-DM-R`!)
    xg.box((ptx, pty, 24.6), (4.6, 4.6, 1.6), m.wanda_gold_bronze)
    xg.box((ptx, pty, 25.95), (6.4, 6.4, 0.52), m.stone_cream)
    # Projecting Vertical Orange-Gold `万槐金街购物中心` Banner on NE Corner (`F05-DM-R` left!)
    xg.box((ptx + 2.85, pty + 2.2, 13.4), (1.35, 2.1, 10.4), m.wanda_imax_orange)
    for ki, ch in enumerate("万槐金街购物"):
        xg.text_3d(ch, (ptx + 2.85, pty + 3.32, 17.5 - ki * 1.55), 1.05, m.sign_white, local_yaw=pi, depth=0.07)

    # F) Huaifang Wanda North Forecourt Props (`S17_facade`, `F05-XG-F`, `F05-XG-R`):
    #    1) Signature 24.5m Tall High-Mast Circular Halo Floodlight Tower (`(-8154.5, -10726.6)` — visible in sky of `S17_facade`, `F05-XG-F` AND `F05-XG-R`!)
    hm_x, hm_y = -8154.5, -10726.6
    xg.cylinder((hm_x, hm_y, 0.15), (hm_x, hm_y, 24.6), 0.24, m.alu_bright, segments=10, r2=0.11)
    for k_ring in range(10):
        a0 = 2.0 * pi * k_ring / 10.0
        a1 = 2.0 * pi * (k_ring + 1) / 10.0
        xg.beam((hm_x + 1.85 * cos(a0), hm_y + 1.85 * sin(a0), 24.3), (hm_x + 1.85 * cos(a1), hm_y + 1.85 * sin(a1), 24.3), 0.09, 0.09, m.alu_mid)
        xg.beam((hm_x, hm_y, 24.3), (hm_x + 1.85 * cos(a0), hm_y + 1.85 * sin(a0), 24.3), 0.06, 0.06, m.alu_mid)
        xg.box((hm_x + 1.82 * cos(a0), hm_y + 1.82 * sin(a0), 24.22), (0.34, 0.24, 0.14), m.lobby_warm)

    #    2) Smart Express Parcel Lockers (`红白丰巢快递柜`) & Grey Recycling Pavilion on North Forecourt Edge (`S17_facade` left & `F05-XG-R` left!)
    xg.box((-8161.5, -10724.4, 1.15), (4.6, 0.72, 2.05), m.stone_white)
    for kl in range(6):
        xg.box((-8163.4 + kl * 0.75, -10724.02, 1.10), (0.58, 0.06, 1.65), m.wanda_imax_orange if kl < 4 else m.traffic_blue)
    xg.box((-8149.8, -10723.8, 1.25), (6.2, 1.15, 2.20), m.alu_silver)
    xg.box((-8149.8, -10723.8, 2.40), (6.5, 1.35, 0.14), m.steel_dark)

    #    3) Forecourt Granite Sphere Bollards (`N = -10725.4`)
    for bx_s in np.arange(-8210.0, -8102.0, 2.5):
        if -8165.0 <= bx_s <= -8146.0:
            continue
        xg.cylinder((float(bx_s), -10725.4, 0.15), (float(bx_s), -10725.4, 0.58), 0.24, m.granite_light, segments=10, r2=0.18)

    # ------------------------------------------------------------------
    # 2. METRO LINE 4/19 XINGONG STATION EXIT B (`地铁新宫站 B口`) & SOUTH BRICK WALL (`F05-XL-F/R`, `F05-NK-F/R`, `S17_axis`)
    # ------------------------------------------------------------------
    xb = xg.child((-8249.5, -10984.5, 0.15), radians(7.0))
    xb.box((0.0, 0.0, 2.55), (14.6, 15.8, 5.10), m.xingong_exit_blue)
    xb.box((0.0, 0.0, 5.16), (14.9, 16.1, 0.24), m.alu_silver)
    xb.box((-3.2, 7.85, 2.05), (6.4, 1.2, 3.85), m.steel_dark)
    xb.box((-7.05, 7.65, 2.55), (0.75, 0.75, 5.10), m.stone_white)
    xb.box((-7.15, -0.5, 5.68), (0.28, 7.6, 0.96), m.sign_navy)
    xb.text_3d("地铁新宫站", (-7.32, -0.5, 5.68), 0.56, m.sign_white, local_yaw=-pi * 0.5, max_width=6.8, depth=0.04)

    for b_x, b_y, b_yaw in ((-8275.8, -10948.0, -pi * 0.5 + radians(7.0)), (-8273.5, -10975.0, -pi * 0.5 + radians(7.0)), (-8319.5, -10955.0, pi * 0.5 + radians(7.0))):
        sh = xg.child((b_x, b_y, 0.15), b_yaw)
        sh.box((0.0, 0.0, 2.75), (11.2, 1.75, 0.14), m.steel_dark)
        for px in (-4.8, -1.6, 1.6, 4.8):
            sh.cylinder((px, 0.45, 0.0), (px, 0.45, 2.72), 0.065, m.alu_silver, segments=8)
        for bx_p in (-3.2, 0.0, 3.2):
            sh.box((bx_p, 0.45, 1.45), (2.7, 0.14, 1.80), m.alu_silver)
            sh.box((bx_p, 0.36, 1.45), (2.45, 0.03, 1.58), m.sign_white)

    xg.beam((-8269.5, -11006.0, 1.35), (-8266.8, -11076.5, 1.35), 0.38, 2.45, m.stone_cream)
    xg.box((-8266.8, -11076.5, 1.48), (0.92, 0.92, 2.75), m.stone_cream)
    xg.beam((-8266.3, -11076.5, 1.35), (-8210.0, -11075.5, 1.35), 0.22, 2.45, m.hoard_green)

    xg.beam((-8319.0, -10975.0, 1.48), (-8352.0, -10732.0, 1.48), 0.36, 2.65, m.wall_white)
    xg.beam((-8319.0, -10975.0, 2.88), (-8352.0, -10732.0, 2.88), 0.50, 0.22, m.granite_dark)


# ============================================================================
# NODE 4: SOUTH CENTRAL AXIS NANYUAN RD BRT1 CORRIDOR (SURVEYED CROSS-SECTION SETBACKS!)
# ============================================================================

# Surveyed Nanyuan Rd 4-Carriageway Centerlines (`E(N)` from South `N = -11550` to North `N = -9120`):
# CRITICAL `rev_02_polish` FIX: `_NY_ES` is locked to the true surveyed East Service Road centerline (`EM + 10.6m`
# across `N in [-10700 .. -9525]`), placing all 4 East Service cameras (`F01-JM-F/R`, `F01-BK-F/R`) cleanly in the
# asphalt lane with a full `4.5m` raised concrete sidewalk + `7m`-spaced whitewashed winter trees + compound wall setback!
_NY_Y = (-11550.0, -11000.0, -10940.0, -10600.0, -10368.0, -10085.0, -9850.0, -9525.0, -9120.0)
_NY_WM = (-5162.0, -5177.23, -5179.49, -5192.34, -5201.10, -5211.79, -5220.66, -5240.19, -5244.50)
_NY_EM = (-5130.5, -5145.64, -5147.96, -5161.15, -5170.09, -5181.03, -5190.12, -5202.70, -5205.50)
_NY_ES = (-5120.0, -5135.40, -5137.80, -5150.55, -5159.45, -5170.40, -5179.50, -5192.10, -5195.00)
_NY_WS = (-5173.5, -5188.60, -5190.80, -5203.90, -5212.50, -5223.20, -5232.10, -5244.35, -5244.50)


def ny_interp(table: Sequence[float], wy: float) -> float:
    return float(np.interp(wy, _NY_Y, table))


def _build_brt_island_station(scope: Any, m: SimpleNamespace, wy_center: float, station_name: str) -> None:
    """Enclosed Cobalt-Blue & Silver BRT1 Central Island Station (`和义农场站` / `久敬庄站` / `和义南站`)."""
    wx_c = 0.5 * (ny_interp(_NY_WM, wy_center) + ny_interp(_NY_EM, wy_center))
    dx = 0.5 * (ny_interp(_NY_WM, wy_center + 20.0) + ny_interp(_NY_EM, wy_center + 20.0)) - wx_c
    yaw = math.atan2(20.0, dx) - pi * 0.5
    st = scope.child((wx_c, wy_center, 0.0), yaw)

    st.box((0.0, 0.0, 0.18), (5.40, 66.0, 0.36), m.granite_light)
    for sgn in (-1.0, 1.0):
        st.box((sgn * 2.60, 0.0, 0.364), (0.18, 65.5, 0.008), m.brt_trim_gold)
    st.prism([(-2.2, -37.0), (2.2, -37.0), (2.6, -33.0), (-2.6, -33.0)], 0.0, 0.22, m.granite_light)
    st.box((0.0, 35.5, 0.18), (5.10, 5.0, 0.36), m.granite_light)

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

    for cy in (-25.0, -16.5, -8.0, 0.5, 9.0, 17.5):
        for sgn in (-1.0, 1.0):
            st.cylinder((sgn * 1.88, cy, 0.36), (sgn * 1.88, cy, 4.92), 0.14, m.brt_blue, segments=10)
        st.box((0.0, cy, 4.16), (6.50, 0.24, 0.22), m.steel_dark)
    st.box((0.0, -4.5, 4.36), (7.35, 46.8, 0.16), m.alu_silver)
    st.box((0.0, -4.5, 4.46), (7.48, 47.0, 0.08), m.alu_mid)
    for sgn in (-1.0, 1.0):
        st.box((sgn * 3.64, -4.5, 4.38), (0.10, 46.8, 0.16), m.brt_trim_gold)

    st.box((-0.5, 23.4, 1.82), (4.0, 7.4, 2.90), m.steel_dark)
    st.box((0.0, 24.2, 3.36), (5.4, 9.2, 0.18), m.alu_mid)
    st.box((1.48, 23.4, 1.65), (0.08, 6.4, 2.35), m.glass_station)
    for sgn in (-1.0, 1.0):
        st.box((sgn * 2.40, 32.5, 2.10), (0.24, 0.28, 3.48), m.brt_blue)
        st.box((sgn * 2.40, 29.6, 0.88), (0.10, 5.6, 1.04), m.brt_blue)
    st.box((0.0, 32.5, 3.74), (5.04, 0.28, 0.26), m.brt_blue)
    st.text_3d(f"{station_name} · BRT1", (2.48, 16.0, 3.92), 0.36, m.sign_white, local_yaw=pi * 0.5, max_width=5.2, depth=0.04)


def _build_nanyuan_pedestrian_overpass(scope: Any, m: SimpleNamespace, wy_brg: float, with_central_brt_stair: bool = False) -> None:
    """Cross-street pedestrian overpass across all 4 Nanyuan Rd carriageways."""
    wx_w = ny_interp(_NY_WS, wy_brg) - 6.5
    wx_e = ny_interp(_NY_ES, wy_brg) + 6.5
    cx = 0.5 * (wx_w + wx_e)
    span = wx_e - wx_w
    scope.box((cx, wy_brg, 5.54), (span, 3.70, 0.64), m.pier_conc)
    for sy in (-1.82, 1.82):
        scope.box((cx, wy_brg + sy, 6.05), (span, 0.18, 0.42), m.pier_conc)
        scope.beam((wx_w, wy_brg + sy, 6.90), (wx_e, wy_brg + sy, 6.90), 0.06, 0.06, m.alu_mid)
        for kp in range(22):
            xp = wx_w + kp * (span / 21.0)
            scope.cylinder((xp, wy_brg + sy, 6.22), (xp, wy_brg + sy, 6.90), 0.026, m.alu_mid, segments=6)

    pier_xs = [
        wx_w + 1.2,
        ny_interp(_NY_WM, wy_brg) - 6.5,
        0.5 * (ny_interp(_NY_WM, wy_brg) + ny_interp(_NY_EM, wy_brg)),
        ny_interp(_NY_EM, wy_brg) + 6.5,
        wx_e - 1.2,
    ]
    for px in pier_xs:
        scope.cylinder((px, wy_brg, 0.0), (px, wy_brg, 5.24), 0.45, m.pier_conc, segments=12)
        scope.box((px, wy_brg, 5.06), (1.30, 3.00, 0.38), m.pier_conc)

    for rx, dir_y in ((wx_e - 0.8, 1.0 if not with_central_brt_stair else -1.0), (wx_w + 0.8, -1.0)):
        y_top = wy_brg + dir_y * 1.85
        y_bot = wy_brg + dir_y * 28.0
        scope.beam((rx, y_bot, 0.35), (rx, y_top, 5.55), 2.45, 0.52, m.pier_conc)
        for sr in (-1.15, 1.15):
            scope.beam((rx + sr, y_bot, 1.10), (rx + sr, y_top, 6.28), 0.06, 0.06, m.alu_mid)
        ym = 0.5 * (y_top + y_bot)
        scope.cylinder((rx, ym, 0.15), (rx, ym, 2.85), 0.30, m.pier_conc, segments=10)

    if with_central_brt_stair:
        mx = 0.5 * (ny_interp(_NY_WM, wy_brg) + ny_interp(_NY_EM, wy_brg)) + 2.8
        scope.beam((mx, wy_brg - 18.5, 0.45), (mx, wy_brg - 1.85, 5.60), 2.85, 0.65, m.pier_conc)
        for sc_x in (-1.38, 1.38):
            scope.beam((mx + sc_x, wy_brg - 18.5, 0.85), (mx + sc_x, wy_brg - 1.85, 6.00), 0.18, 0.85, m.stair_terracotta)
        scope.cylinder((mx, wy_brg - 10.2, 0.15), (mx, wy_brg - 10.2, 2.85), 0.34, m.pier_conc, segments=10)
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
    """1990s Beijing Heyi 6-story red-and-white brick-concrete residential slab with recessed windows, stairwells, balconies, AC boxes & 1F retail."""
    rng = Random(seed)
    g_mat = gable_mat if gable_mat is not None else m.res_coral
    z_1f = 3.95 if shops_west else 0.65
    fh = 2.95
    z_top = z_1f + n_floors * fh
    cx, cy = 0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1)
    w, d = wx1 - wx0, wy1 - wy0

    scope.box((cx, cy, 0.32), (w, d, 0.65), m.granite_dark)
    if shops_west:
        scope.box((cx + 1.4, cy, 0.5 * (0.65 + z_1f)), (w - 2.8, d - 0.3, z_1f - 0.65), m.lobby_wall)
        _storefront_strip(scope.child((wx0, cy, 0.0), -pi * 0.5), d - 0.8, 0.15, z_1f - 0.15, shops_west, m, shop_seed_base=seed)

    # Articulated brick-red & white body with vertical white stairwell towers (`F01-JM-F/R`, `S16_axis`, `F01-BR-F/R`!)
    scope.box((cx, cy, 0.5 * (z_1f + z_top)), (w - 0.2, d - 0.2, z_top - z_1f), g_mat)
    # White plaster central & quarter stairwell/balcony bands
    for tx_f in (0.28, 0.55, 0.82):
        scope.box((wx0 + tx_f * w, cy, 0.5 * (z_1f + z_top)), (4.2, d + 0.18, z_top - z_1f + 0.15), m.res_white)
    scope.box((wx0 + 0.16, cy, 0.5 * (z_1f + z_top)), (0.56, 3.1, z_top - z_1f + 0.15), m.res_white)
    scope.box((cx, cy, z_top + 0.20), (w + 0.38, d + 0.38, 0.38), m.granite_light)

    n_cols = max(3, int((w - 4.2) / 4.2))
    dx_c = (w - 4.4) / n_cols
    for fi in range(n_floors):
        fz = z_1f + fi * fh
        # West gable recessed windows + white window sills + AC units (`F01-JM-F/R`, `F01-BR-F`, `S16_axis`!)
        for wy_g in (wy0 + 2.4, cy, wy1 - 2.4):
            if wy0 + 1.2 < wy_g < wy1 - 1.2:
                scope.box((wx0 - 0.06, wy_g, fz + 0.78), (0.18, 1.85, 0.12), m.res_white)
                _pane(scope.child((wx0 - 0.06, wy_g, 0.0), -pi * 0.5), 0.0, 0.0, fz + 0.85, 1.70, 1.45, m.glass_abp)
                if (fi + int(abs(wy_g))) % 2 == 0:
                    scope.box((wx0 - 0.24, wy_g + 1.18, fz + 0.68), (0.38, 0.78, 0.54), m.ac_white)
        # South & North enclosed white balconies + recessed window grids + AC units
        for ci in range(n_cols):
            bx_c = wx0 + 4.0 + (ci + 0.5) * dx_c
            for sy_f, fyaw in ((wy0 - 0.22, 0.0), (wy1 + 0.22, pi)):
                scope.box((bx_c, sy_f, fz + 0.56), (2.75, 0.44, 0.96), m.res_white)
                _pane(scope.child((bx_c, sy_f + (-0.23 if sy_f < cy else 0.23), 0.0), fyaw), 0.0, 0.0, fz + 1.04, 2.60, 1.38, m.glass_abp)
                if rng.random() < 0.55:
                    scope.box((bx_c + 1.62, sy_f, fz + 0.72), (0.76, 0.38, 0.52), m.ac_white)


def _sculpted_fan_medallion(scope: Any, x: float, y: float, z: float, yaw: float, m: SimpleNamespace) -> None:
    """3D Sculpted White Chinese Fan-Medallion Wall Relief (`扇形雕花浮雕`, `F01-BK-F/R` & `F06-DK-F`!)."""
    fm = scope.child((x, y, z), yaw)
    pts = [(0.0, -0.35)] + [(0.92 * cos(a), -0.35 + 0.92 * sin(a)) for a in np.linspace(radians(22.0), radians(158.0), 9)]
    pts_3d = [(px, -0.06, pz) for px, pz in pts]
    fm.mesh(pts_3d, [tuple(range(len(pts_3d)))], m.stone_white)
    fm.box((0.0, -0.04, 0.05), (1.35, 0.06, 0.55), m.stone_white)


def _build_nanyuan_brt_south_axis(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    ny = ir.batch("nyxg_hero_nanyuan_brt_axis", category="core")

    # 1. THREE ENCLOSED BLUE-AND-SILVER BRT1 ISLAND STATIONS
    _build_brt_island_station(ny, m, -11175.0, "和义南站")
    _build_brt_island_station(ny, m, -10577.0, "和义农场站")
    _build_brt_island_station(ny, m, -9715.0, "久敬庄站")

    # 2. CONTINUOUS 2.1 KM DUAL-WIRE TROLLEYBUS OVERHEAD CATENARY NETWORK (`N in [-11320..-9240]`)
    mast_ys = list(np.arange(-11300.0, -9240.0, 38.0))
    nb_nodes: List[Tuple[float, float]] = []
    sb_nodes: List[Tuple[float, float]] = []
    for wy in mast_ys:
        em_x = ny_interp(_NY_EM, float(wy))
        wm_x = ny_interp(_NY_WM, float(wy))
        mid_x = 0.5 * (wm_x + em_x)
        mx = mid_x + 6.35
        in_throat = any(abs(wy - y_int) < 15.0 for y_int in (-10909.0, -10521.0, -10368.0, -9848.0, -9526.0))
        if not in_throat:
            ny.cylinder((mx, float(wy), 0.0), (mx, float(wy), 7.65), 0.13, m.cat_steel, segments=8, r2=0.085)
            ny.beam((mid_x - 7.8, float(wy), 6.26), (em_x + 4.5, float(wy), 6.26), 0.075, 0.09, m.cat_steel)
            ny.beam((mx, float(wy), 7.18), (em_x + 3.6, float(wy), 6.30), 0.035, 0.035, m.cat_steel)
            ny.beam((mx, float(wy), 7.18), (mid_x - 6.8, float(wy), 6.30), 0.035, 0.035, m.cat_steel)
            for wx_drop in (mid_x + 4.25, mid_x + 4.85, mid_x - 4.85, mid_x - 4.25):
                ny.cylinder((wx_drop, float(wy), 5.86), (wx_drop, float(wy), 6.26), 0.018, m.cat_steel, segments=5)
        nb_nodes.append((mid_x + 4.55, float(wy)))
        sb_nodes.append((mid_x - 4.55, float(wy)))

    for track in (nb_nodes, sb_nodes):
        for (x0, y0), (x1, y1) in zip(track, track[1:]):
            for dx_w in (-0.30, 0.30):
                ny.cylinder((x0 + dx_w, y0, 5.86), (x1 + dx_w, y1, 5.86), 0.015, m.cat_wire, segments=5, caps=False)

    # 3. CROSS-STREET PEDESTRIAN OVERPASSES
    _build_nanyuan_pedestrian_overpass(ny, m, -10521.0, with_central_brt_stair=True)
    _build_nanyuan_pedestrian_overpass(ny, m, -11000.0, with_central_brt_stair=False)
    _build_nanyuan_pedestrian_overpass(ny, m, -9392.0, with_central_brt_stair=False)

    # 4. HEYI 3F SUPERMARKET PLAZA (`w882311976`) + NORTH 6F RED-WHITE SLAB (`S16_facade`, `F02-HY-F`, `F02-HY-R`)
    wx0_hy, wx1_hy = -5114.8, -5070.0
    ny.box((0.5 * (wx0_hy + wx1_hy), -10939.9, 6.28), (wx1_hy - wx0_hy, 32.2, 12.25), m.mall_white)
    _storefront_strip(
        ny.child((wx0_hy, -10939.9, 0.0), -pi * 0.5),
        31.0, 0.15, 4.25,
        [("达美乐比萨", m.traffic_blue, m.sign_white), ("和义社区便民餐饮", m.wanda_imax_orange, m.sign_white),
         ("味多美 Wedome", m.sign_red, m.sign_gold), ("世纪家家福生活超市", m.post_green, m.sign_gold)],
        m,
        shop_seed_base=55,
    )
    for py_col in (-10924.2, -10932.0, -10939.8, -10947.6, -10955.5):
        ny.box((wx0_hy - 0.16, py_col, 6.3), (0.52, 0.58, 12.3), m.mall_white)
    for wy_g in (-10928.1, -10935.9, -10943.7, -10951.5):
        _pane(ny.child((wx0_hy - 0.06, wy_g, 0.0), -pi * 0.5), 0.0, 0.0, 4.7, 7.1, 6.4, m.glass_ice)
    for wx_ng in (-5108.0, -5096.0, -5084.0):
        _pane(ny.child((wx_ng, -10923.6, 0.0), pi), 0.0, 0.0, 4.7, 8.8, 6.4, m.glass_ice)
    ny.child((wx0_hy - 0.24, -10938.0, 11.75), -pi * 0.5).text_3d("世纪家家福生活广场", (0.0, -0.1, 0.0), 0.68, m.sign_red, max_width=16.0, depth=0.05)
    ny.box((wx0_hy - 0.08, -10939.9, 13.05), (0.12, 31.6, 1.30), m.alu_mid)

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
    for wy_sb in np.arange(-10984.0, -10924.0, 2.8):
        if -10949.0 <= wy_sb <= -10943.0:
            continue
        ny.cylinder((-5128.5, float(wy_sb), 0.15), (-5128.5, float(wy_sb), 0.56), 0.23, m.granite_light, segments=10, r2=0.16)

    ny.box((-5124.5, -10899.5, 2.05), (12.0, 10.5, 3.85), m.res_white)
    ny.box((-5124.5, -10899.5, 3.92), (12.4, 10.9, 0.85), m.estate_blue)
    ny.child((-5130.6, -10899.5, 3.92), -pi * 0.5).text_3d("中青嘉业房产", (0.0, -0.1, 0.0), 0.42, m.sign_white, max_width=8.8, depth=0.04)
    ny.child((-5124.5, -10904.8, 3.92), 0.0).text_3d("中青嘉业地产", (0.0, -0.1, 0.0), 0.42, m.sign_white, max_width=10.5, depth=0.04)
    _build_heyi_6f_slab(ny, m, -5126.5, -5066.0, -10898.0, -10882.5, n_floors=6, gable_mat=m.res_brick_red, seed=510)

    # 5. HEYI DONGLI BRT EAST-SIDE 6F CORAL-RED & WHITE SLABS + 1F RETAIL (`S16_axis`, `F01-BR-F/R`, set cleanly behind `4.5m` sidewalk!)
    _build_heyi_6f_slab(
        ny, m, -5135.5, -5088.0, -10638.0, -10621.5, n_floors=6, gable_mat=m.res_coral,
        shops_west=[("中国邮政 CHINA POST", m.post_green, m.sign_white), ("和义五金便民超市", m.sign_red, m.sign_gold)],
        seed=515,
    )
    _build_heyi_6f_slab(
        ny, m, -5137.5, -5091.0, -10603.0, -10587.0, n_floors=6, gable_mat=m.res_coral,
        shops_west=[("庆丰包子铺", m.sign_red, m.sign_gold), ("好邻居便利店", m.wanda_imax_orange, m.sign_white)],
        seed=518,
    )
    _build_heyi_6f_slab(
        ny, m, -5138.0, -5094.0, -10570.5, -10554.8, n_floors=6, gable_mat=m.res_coral,
        shops_west=[("中轴汽配轮胎", m.traffic_blue, m.sign_white), ("顺丰速运便民站", m.steel_dark, m.sign_white)],
        seed=521,
    )
    _build_heyi_6f_slab(ny, m, -5126.0, -5052.0, -10533.8, -10517.5, n_floors=6, gable_mat=m.res_coral, seed=522)

    # ------------------------------------------------------------------
    # 6. `F01-JM-F/R`, `F01-TL-F` & `F01-BK-F/R`: SURVEYED 4.5M SIDEWALK SETBACKS, PILASTERED COMPOUND WALLS & ARTICULATED 6F BUILDINGS!
    # ------------------------------------------------------------------
    # A) `F01-JM-F/R` (`N in [-10455..-10376]`):
    #    Wall stands along `ES(N) + 9.15m` (`E = -5148.9` at `-10405`, `-5150.2` at `-10376` — full `4.5m` behind the orange curb at `ES + 4.65m`!)
    def _jm_wall_x(wy_v: float) -> float:
        return ny_interp(_NY_ES, wy_v) + 9.15

    for ya_jm, yb_jm in ((-10452.0, -10401.4), (-10394.6, -10376.0)):
        xa_j, xb_j = _jm_wall_x(ya_jm), _jm_wall_x(yb_jm)
        # Stepped grey-brick dado plinth (`Z = 0.15..0.72 m`) + warm-peach plastered panels (`Z = 0.72..2.38 m`) + overhanging stone coping!
        ny.beam((xa_j, ya_jm, 0.44), (xb_j, yb_jm, 0.44), 0.56, 0.58, m.brick_dado_grey)
        ny.beam((xa_j, ya_jm, 1.55), (xb_j, yb_jm, 1.55), 0.38, 1.68, m.wall_peach)
        ny.beam((xa_j, ya_jm, 2.44), (xb_j, yb_jm, 2.44), 0.52, 0.14, m.stone_cream)
        n_pil = max(2, int(round((yb_jm - ya_jm) / 4.5)))
        for kp in range(n_pil + 1):
            yp = ya_jm + (yb_jm - ya_jm) * (kp / n_pil)
            xp = _jm_wall_x(yp)
            ny.box((xp, yp, 1.35), (0.54, 0.48, 2.36), m.wall_peach)

    # Stepped-cap brick gate piers + recessed double grey-iron compound gate + low courtyard gatehouse at `N = -10398.0` (`F01-JM-F/R`!)
    for gy_p in (-10401.2, -10394.8):
        gx_p = _jm_wall_x(gy_p)
        ny.box((gx_p, gy_p, 1.48), (0.82, 0.82, 2.75), m.wall_peach)
        ny.box((gx_p, gy_p, 2.94), (0.98, 0.98, 0.20), m.stone_cream)
        ny.box((gx_p, gy_p, 3.10), (0.68, 0.68, 0.16), m.stone_cream)
    ny.box((_jm_wall_x(-10398.0) + 0.35, -10398.0, 1.32), (0.14, 5.9, 2.28), m.alu_mid)
    # Single-story pitched-roof gatehouse shed inside courtyard (`F01-JM-F` & `F01-JM-R`!)
    ny.box((_jm_wall_x(-10405.0) + 3.8, -10405.5, 1.75), (4.6, 8.4, 3.3), m.res_white)
    ny.box((_jm_wall_x(-10405.0) + 3.8, -10405.5, 3.50), (5.0, 8.8, 0.28), m.roof_dark)

    # Articulated 6-Story Coral-Red Brick & White Residential Slabs (`和义东里四区15/16号楼`) rising right behind the peach compound wall (`F01-JM-F/R`!)
    _build_heyi_6f_slab(ny, m, -5143.2, -5094.0, -10399.5, -10384.0, n_floors=6, gable_mat=m.res_coral, seed=530)
    _build_heyi_6f_slab(ny, m, -5142.5, -5093.0, -10428.0, -10412.5, n_floors=6, gable_mat=m.res_coral, seed=531)
    # Street-facing 5F Residential/Retail Block immediately south of the compound wall (`N in [-10474..-10455]`) with 1F hardware/auto/convenience shops!
    _build_heyi_6f_slab(
        ny, m, -5144.0, -5096.0, -10474.0, -10456.5, n_floors=5, gable_mat=m.res_brick_red,
        shops_west=[("久敬庄五金建材", m.traffic_blue, m.sign_white), ("长城轮胎快修", m.sign_red, m.sign_gold), ("惠民烟酒便利", m.post_green, m.sign_white)],
        seed=532,
    )

    # Yellow-black striped concrete utility pole + diagonal guy strut + overhead wire cross-arm on sidewalk (`E = ES + 6.1m`, `5.5m` east of camera!)
    up_x = ny_interp(_NY_ES, -10401.5) + 6.10
    ny.cylinder((up_x, -10401.5, 0.15), (up_x, -10401.5, 10.2), 0.15, m.pier_conc, segments=8, r2=0.10)
    ny.cylinder((up_x, -10401.5, 0.45), (up_x, -10401.5, 1.65), 0.16, m.haz_yellow, segments=8)
    ny.cylinder((up_x, -10397.6, 0.15), (up_x, -10401.5, 6.2), 0.09, m.pier_conc, segments=6)
    ny.beam((up_x - 0.8, -10401.5, 9.4), (up_x + 0.8, -10401.5, 9.4), 0.08, 0.10, m.steel_dark)

    # B) At-Grade Railway Spur Level Crossing across all 4 Nanyuan Rd Carriageways (`F01-TL-F` & `F01-JM-F/R`!)
    rx_a, ry_a = -5230.0, -10365.4
    rx_b, ry_b = -5146.0, -10373.6
    ny.beam((rx_a, ry_a, 0.008), (rx_b, ry_b, 0.008), 3.10, 0.014, m.pier_conc)
    for r_off in (-0.72, 0.72):
        ny.beam((rx_a, ry_a + r_off, 0.017), (rx_b, ry_b + r_off, 0.017), 0.13, 0.018, m.rail_steel)
        ny.beam((rx_a, ry_a + r_off + 0.18, 0.014), (rx_b, ry_b + r_off + 0.18, 0.014), 0.08, 0.012, m.steel_dark)

    # Railway X-Crossbuck + Twin Flashing Red Lights on West Divider North Nose & East Sidewalk (`>5.5m` clear of cameras!)
    east_rc_x = ny_interp(_NY_ES, -10375.8) + 5.65
    for xp_c, yp_c, cyaw in ((-5207.8, -10362.0, 0.0), (east_rc_x, -10375.8, pi)):
        rc = ny.child((xp_c, yp_c, 0.15), cyaw)
        rc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.65), 0.085, m.pier_conc, segments=8)
        rc.cylinder((0.0, 0.0, 0.5), (0.0, 0.0, 1.7), 0.092, m.haz_yellow, segments=8)
        rc.box((0.0, -0.10, 3.32), (1.15, 0.04, 0.16), m.sign_white)
        rc.beam((-0.48, -0.11, 2.98), (0.48, -0.11, 3.66), 0.04, 0.15, m.sign_white)
        rc.beam((-0.48, -0.11, 3.66), (0.48, -0.11, 2.98), 0.04, 0.15, m.sign_red)
        for lx_f in (-0.26, 0.26):
            rc.box((lx_f, -0.14, 2.52), (0.24, 0.22, 0.24), m.haz_black)
            rc.box((lx_f, -0.26, 2.52), (0.18, 0.04, 0.18), m.sign_red)

    # C) `F01-BK-F/R` (`N in [-10086.5..-9985.0]`):
    #    Pale-Cream Ceramic-Tile Perimeter Wall with Dark-Brick Dado & 3D Sculpted Fan-Medallion Reliefs set `4.5m` behind Orange Curb (`ES + 9.15m`)!
    bk_wx0 = ny_interp(_NY_ES, -10086.5) + 9.15  # -5161.3
    bk_wx1 = ny_interp(_NY_ES, -9995.0) + 9.15   # -5164.7
    ny.beam((bk_wx0, -10086.5, 0.46), (bk_wx1, -9995.0, 0.46), 0.50, 0.68, m.brick_dado_grey)
    ny.beam((bk_wx0, -10086.5, 1.82), (bk_wx1, -9995.0, 1.82), 0.38, 2.08, m.wall_cream_tile)
    ny.beam((bk_wx0, -10086.5, 2.92), (bk_wx1, -9995.0, 2.92), 0.52, 0.15, m.granite_dark)
    # 90-degree East return wall at compound driveway `N = -10086.5` + bright-blue double metal gate + stone wheel blocks + orange convex mirror (`F01-BK-F/R`!)
    ny.beam((bk_wx0, -10086.5, 0.46), (bk_wx0 + 15.0, -10086.5, 0.46), 0.50, 0.68, m.brick_dado_grey)
    ny.beam((bk_wx0, -10086.5, 1.82), (bk_wx0 + 15.0, -10086.5, 1.82), 0.38, 2.08, m.wall_cream_tile)
    ny.beam((bk_wx0, -10086.5, 2.92), (bk_wx0 + 15.0, -10086.5, 2.92), 0.52, 0.15, m.granite_dark)
    ny.box((bk_wx0 + 17.8, -10086.5, 1.58), (5.6, 0.18, 2.75), m.traffic_blue)
    for kb_blk in range(5):
        ny.box((bk_wx0 - 2.8 + kb_blk * 0.85, -10086.8, 0.30), (0.38, 0.28, 0.34), m.stone_cream)
    for wy_fan in range(-10081, -9998, 7):
        t_f = (wy_fan - (-10086.5)) / 91.5
        fx = bk_wx0 + (bk_wx1 - bk_wx0) * t_f
        ny.box((fx, float(wy_fan + 3.5), 1.55), (0.48, 0.42, 2.70), m.wall_cream_tile)
        _sculpted_fan_medallion(ny, fx - 0.20, float(wy_fan), 1.85, -pi * 0.5, m)
    _sculpted_fan_medallion(ny, bk_wx0 + 4.5, -10086.72, 1.85, 0.0, m)
    _sculpted_fan_medallion(ny, bk_wx0 + 10.5, -10086.72, 1.85, 0.0, m)
    ny.cylinder((bk_wx0 - 0.45, -10087.1, 0.15), (bk_wx0 - 0.45, -10087.1, 2.45), 0.05, m.alu_mid, segments=6)
    ny.cylinder((bk_wx0 - 0.52, -10087.1, 2.22), (bk_wx0 - 0.38, -10087.1, 2.22), 0.34, m.wanda_imax_orange, segments=10)

    # H-Frame Concrete Utility Transformer Poles on `F01-BK` East Sidewalk (`F01-BK-R` upper-left & `F01-BK-F` center!)
    bk_pole_x = ny_interp(_NY_ES, -10076.0) + 6.30
    for dy_tr in (-2.4, 2.4):
        ny.cylinder((bk_pole_x, -10076.0 + dy_tr, 0.15), (bk_pole_x, -10076.0 + dy_tr, 10.5), 0.15, m.pier_conc, segments=8, r2=0.10)
    ny.beam((bk_pole_x, -10078.6, 5.2), (bk_pole_x, -10073.4, 5.2), 0.18, 0.16, m.steel_dark)
    ny.box((bk_pole_x, -10076.0, 5.85), (0.85, 1.35, 1.05), m.abp_taupe)

    # Articulated Multi-Story Warm-Beige & Terracotta Commercial/Residential Buildings rising behind `F01-BK` compound (`F01-BK-F` right skyline!)
    bk_comm = sbox(-5151.0, -10078.0, -5104.0, -10002.0)
    _extrude_curtain_polygon_tower(ny, bk_comm, 0.15, 22.5, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=4.1, mull_pitch=3.6, horizontal_brows=True, seed=536)
    ny.child((-5151.3, -10040.0, 20.2), -pi * 0.5).text_3d("诚盛德电商大厦", (0.0, -0.2, 0.0), 1.45, m.sign_red, max_width=20.0, depth=0.12)
    # South-of-driveway street-front 5F commercial/residential slab (`N in [-10136..-10098]`) with 1F colorful shop signboards!
    _build_heyi_6f_slab(
        ny, m, -5156.5, -5106.0, -10136.0, -10099.0, n_floors=5, gable_mat=m.res_coral,
        shops_west=[("博世专业汽修", m.traffic_blue, m.sign_white), ("南苑五金机电", m.sign_red, m.sign_gold), ("好邻居24H便利", m.wanda_imax_orange, m.sign_white)],
        seed=538,
    )

    # 7. JIUJINGZHUANG EAST MOUTH HOARDING, FAN-RELIEF WALL, POWER TOWER (`F06-DK-F/R`) & INTERNATIONAL E-COMMERCE PLAZA (`F06-BF-F/R`)
    # North side corrugated silver-grey/green hoarding set back behind orange curb & red bike lane (`F06-DK-F` right & `F06-DK-R` center!)
    ny.beam((-5192.0, -9835.2, 1.38), (-5165.0, -9835.2, 1.38), 0.24, 2.50, m.hoard_green)
    ny.beam((-5165.0, -9835.2, 1.45), (-5120.0, -9841.5, 1.45), 0.26, 2.65, m.hoard_silver)
    # South side dark-brick dado + cream-tile wall with sculpted fan-medallion reliefs set back behind sidewalk (`F06-DK-F` left!)
    ny.beam((-5179.0, -9856.8, 0.45), (-5120.0, -9868.8, 0.45), 0.46, 0.65, m.brick_dado_grey)
    ny.beam((-5179.0, -9856.8, 1.75), (-5120.0, -9868.8, 1.75), 0.38, 2.05, m.wall_cream_tile)
    _sculpted_fan_medallion(ny, -5158.0, -9860.8, 1.78, pi + radians(-11.5), m)
    _sculpted_fan_medallion(ny, -5146.0, -9863.2, 1.78, pi + radians(-11.5), m)

    # Tall 38m Steel Lattice Power Transmission Tower in NE background (`F06-DK-R`!)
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

    # International E-Commerce Plaza (`国际电商大厦`, `F06-BF-F/R`!)
    ec_west = osm_polys.get("w1025443574", sbox(-5552.0, -9605.0, -5360.0, -9482.0))
    _extrude_curtain_polygon_tower(ny, ec_west, 0.15, 28.0, m.glass_abp, m.stone_cream, m.stone_cream, m, floor_h=4.4, mull_pitch=4.0, horizontal_brows=True, seed=540)
    ec_east = sbox(-5348.0, -9595.0, -5268.0, -9486.0)
    _extrude_curtain_polygon_tower(ny, ec_east, 0.15, 24.5, m.glass_sapphire, m.stone_cream, m.stone_cream, m, floor_h=4.5, mull_pitch=4.2, horizontal_brows=True, seed=541)
    ny.cylinder((-5270.0, -9488.0, 0.15), (-5270.0, -9488.0, 27.5), 9.5, m.glass_cyan, segments=18)
    ny.child((-5267.5, -9538.0, 22.8), pi * 0.5).text_3d("国际电商大厦", (0.0, -0.25, 0.0), 1.75, m.sign_red, max_width=22.0, depth=0.14)
    ny.beam((-5251.5, -9522.0, 1.25), (-5252.5, -9420.0, 1.25), 0.36, 2.20, m.stone_cream)
    ny.beam((-5250.8, -9522.0, 0.45), (-5251.8, -9420.0, 0.45), 0.85, 0.65, m.hedge_green)


def build_nyxg_master_landmarks(ir: Any) -> Dict[str, int]:
    m = make_fengtai_landmark_palette(ir)
    osm_polys = _load_osm_polygons(["w705955724", "w882311976", "w1025443574"])
    _build_xingong_wanda_and_metro_hub(ir, m, osm_polys)
    _build_nanyuan_brt_south_axis(ir, m, osm_polys)
    lm_faces = sum(buf.num_faces for buf in ir.buffers)
    return {"landmark_batches": len(ir.buffers), "landmark_faces": lm_faces, "osm_hero_loaded": len(osm_polys)}
