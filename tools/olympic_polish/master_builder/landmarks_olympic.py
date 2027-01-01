"""Layer 2 of Beijing Olympic Green & North Central Axis (`BeijingOlympic`) 5-Layer Reconstruction:
Bespoke 1:1 Streetview- & OSM-Calibrated Tier-1 Hero Landmarks, BRT Stations & Elevated Metro Skybridges
(`landmarks_olympic.py`).

All geometry is authored directly in global Guomao ENU meters (`origin_wgs84 = [39.9105, 116.4565]`),
using Non-Nanite translucent `curtain_glass` / `clear_glass` / `storefront_glass` backed 0.40-0.55m
behind by multi-tone daytime office blind cores, floor slabs, or glowing sky-blue ETFE cushion interiors.

Covers all 6 Hero Landmark Complexes:
  1. National Stadium "Bird's Nest" (`国家体育场·鸟巢`, `OLY_01_facade`, `B05-NC-F/R`, `OLY_03_WaterCube`, `BEV_01/02`)
     + Voronoi Ice-Crack Granite Forecourt + East Stadium Ring Plaza (`B05-NC-F/R`).
  2. National Aquatics Center "Water Cube" (`国家游泳中心·水立方`, `B04-SL-R`, `OLY_03_WaterCube`, `BEV_03`)
     + Digital Beijing 4 Stone Monoliths (`数字北京`) + National Indoor Stadium (`国家体育馆`).
  3. Pangu 7-Star Plaza (`盘古大观`, `OLY_02_axis/facade`, `B04-F/R`, `BEV_03`):
     192m Dragon Head Main Tower + 3 Luxury Apartment Towers + 7-Star Hotel + 66-Column White Granite
     Diamond-Lattice Colonnade Arcade along Beichen West Rd.
  4. Linglong Tower (`奥林匹克多功能演播塔·玲珑塔`, `OLY_01_axis`, `B05-F/R`), China National Convention Center
     (`国家会议中心`), Chinese Academy of History (`中国历史研究院`), and 246.8m Beijing Olympic Tower (`奥林匹克塔`).
  5. Anli Rd Symmetric Enclosed Sky-Blue BRT Island Corridor & Huizhong Beili High-Rise Canyon
     (`安立路快速公交BRT慧忠北里站`, `YYC_01_axis/facade`, `B06-F/R/D/AL-F`, `BEV_04`).
  6. Datunlu East Metro Line 5/15 Elevated Station & 3-Segment Turning Transfer Skybridge (`大屯路东站`,
     `YYC_02_axis/facade`, `B07-F/R/D`) + Beiyuan Rd Metro Line 5 Concrete Viaduct, Glazed Sound Barrier
     & Sunshine Express Bay-Window Residential Towers (`北苑路5号线高架与阳光新干线`, `TYG_01_axis/facade`, `B08-F/R/D`).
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
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient

from beijing_assets.storefront import display as storefront_display

from .bev_plan import OSM_SQLITE


def make_olympic_landmark_palette(ir: Any) -> SimpleNamespace:
    def m(name: str, col: str, kind: str = "plain", rough: float = 0.52, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.4) -> int:
        return ir.mat(name, col, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    return SimpleNamespace(
        # Non-Nanite Translucent Architectural, ETFE & Storefront Glasses (`mesh_exporter.py` PBR V2 compatible!)
        glass_ice=m("奥运·冰蓝高透幕墙_curtain_glass", "#6e97b4", "curtain_glass", rough=0.06, metal=0.44),
        glass_cyan=m("奥运·玲珑青蓝幕墙_curtain_glass", "#548296", "curtain_glass", rough=0.06, metal=0.44),
        glass_sapphire=m("奥运·盘古深蓝幕墙_curtain_glass", "#3f5d78", "curtain_glass", rough=0.07, metal=0.46),
        glass_slate=m("奥运·深灰蓝公建幕墙_curtain_glass", "#374c5e", "curtain_glass", rough=0.08, metal=0.42),
        glass_violet=m("奥运·盘古柱廊紫晶幕墙_curtain_glass", "#42304a", "curtain_glass", rough=0.07, metal=0.44),
        glass_olive=m("奥运·商业裙房墨绿幕墙_curtain_glass", "#3b4e4c", "curtain_glass", rough=0.08, metal=0.38),
        glass_teal_st=m("奥运·大屯高架站翠绿高透_clear_glass", "#4b7274", "clear_glass", rough=0.05, metal=0.14),
        glass_station=m("奥运·BRT高透风挡玻璃_clear_glass", "#8eb0be", "clear_glass", rough=0.05, metal=0.08),
        glass_shop=m("奥运·首层商业橱窗清玻_storefront_glass", "#98bac4", "storefront_glass", rough=0.04, metal=0.06),
        etfe_glass=[
            m("水立方·ETFE冰蓝珍珠气枕外膜0_curtain_glass", "#9ec4e2", "curtain_glass", rough=0.11, metal=0.16),
            m("水立方·ETFE冰蓝珍珠气枕外膜1_curtain_glass", "#b0d0ea", "curtain_glass", rough=0.12, metal=0.15),
            m("水立方·ETFE冰蓝珍珠气枕外膜2_curtain_glass", "#c8ddf0", "curtain_glass", rough=0.10, metal=0.18),
            m("水立方·ETFE冰蓝珍珠气枕外膜3_curtain_glass", "#8cb7db", "curtain_glass", rough=0.13, metal=0.16),
        ],
        etfe_inner_glow=m("水立方·ETFE气枕柔和天蓝内衬", "#8bb6d8", "plain", rough=0.36, emit=0.12),
        etfe_frame=m("水立方·ETFE气枕纤细银铝压条_alu", "#9ba6b2", "metal", rough=0.34, metal=0.52),
        # Daytime Multi-Tone Interior Office Blinds & Floor Slabs (0.45m behind glass — zero black voids!)
        blinds=[
            m("室内·日间办公百叶浅暖白_plaster", "#cfd4d8", "plaster", rough=0.72),
            m("室内·日间办公百叶米灰_plaster", "#d6cfc2", "plaster", rough=0.74),
            m("室内·日间办公中灰蓝_plaster", "#8698a8", "plaster", rough=0.70),
            m("室内·日间办公深影灰_plaster", "#566472", "plaster", rough=0.76),
        ],
        floor_slab=m("室内·混凝土层间楼板带_concrete", "#747c84", "concrete", rough=0.74, tile_m=2.8),
        lobby_warm=m("室内·商业大堂暖白发光顶", "#ffefd4", "plain", rough=0.22, emit=2.8),
        lobby_wall=m("室内·商业浅米内衬墙_stone", "#dfd5c3", "stone", rough=0.52, tile_m=2.0),
        wood_counter=m("室内·实木展台_plaster", "#7a5c43", "plaster", rough=0.60),
        void_dark=m("结构·深影退凹空腔", "#1f242b", "plain", rough=0.86),
        # Bird's Nest Flat Silver Box-Girder Lattice, Recessed Crimson Bowl, Open Pitch & Ice-Crack Granite
        bn_steel_pri=m("鸟巢·主结构哑光银灰宽翼箱型钢梁_alu", "#bcc2ca", "metal", rough=0.36, metal=0.28),
        bn_steel_sec=m("鸟巢·次级编织哑光银灰钢箱梁_alu", "#b4bac2", "metal", rough=0.38, metal=0.26),
        bn_steel_ter=m("鸟巢·内层斜撑银灰钢箱梁_alu", "#969ea8", "metal", rough=0.42, metal=0.28),
        bn_red_bowl=m("鸟巢·深沉中国红混凝土看台内胆", "#722020", "concrete", rough=0.68, emit=0.0, tile_m=3.2),
        bn_red_deep=m("鸟巢·内退暗红看台阴影层", "#521617", "concrete", rough=0.74, emit=0.0, tile_m=3.2),
        bn_shadow_void=m("鸟巢·钢网与内胆间深邃建筑阴影腔", "#171b21", "plain", rough=0.90),
        bn_membrane=m("鸟巢·屋顶半透银白PTFE膜环_curtain_glass", "#dfe6ed", "curtain_glass", rough=0.18, metal=0.14),
        bn_turf_a=m("鸟巢·内场天然草坪足球场深翠_grass", "#2e6b34", "grass", rough=0.84, tile_m=4.0),
        bn_turf_b=m("鸟巢·内场天然草坪刈割亮翠_grass", "#35793c", "grass", rough=0.82, tile_m=4.0),
        bn_track_red=m("鸟巢·400米塑胶跑道砖红", "#a63d33", "paint", rough=0.72, tile_m=3.0),
        bn_line_white=m("鸟巢·球场与跑道纯白标线", "#f1f0ea", "paint", rough=0.40),
        bn_cobble_dark=m("广场·鸟巢前场深灰玄武岩铺装_granite", "#4f5359", "granite_02", rough=0.70, tile_m=1.6),
        db_basalt_dark=m("石材·数字北京深炭灰电路板刻槽石_stone", "#585c62", "stone", rough=0.66, tile_m=2.4),
        db_stone_end=m("石材·数字北京浅灰端面石_stone", "#bdb9b0", "stone", rough=0.62, tile_m=2.4),
        ice_mortar=m("广场·冰裂纹深灰砂浆缝_stone", "#3e4145", "stone", rough=0.88, tile_m=1.2),
        ice_stones=(
            m("广场·冰裂纹花岗岩块0_granite", "#969892", "granite_02", rough=0.66, tile_m=1.8),
            m("广场·冰裂纹花岗岩块1_granite", "#a5a69f", "granite_02", rough=0.64, tile_m=1.8),
            m("广场·冰裂纹花岗岩块2_granite", "#898b86", "granite_02", rough=0.68, tile_m=1.8),
            m("广场·冰裂纹花岗岩块3_granite", "#b2b3ac", "granite_02", rough=0.62, tile_m=1.8),
        ),
        grate_steel=m("广场·金属排水地格栅_alu", "#565b61", "metal", rough=0.40, metal=0.72),
        # Metals, Frames, BRT Blue & Viaduct Concrete
        alu_bright=m("金属·亮银幕墙铝翼_alu", "#d6dce2", "metal", rough=0.25, metal=0.78),
        alu_silver=m("金属·现代银灰铝板_alu", "#bac2ca", "metal", rough=0.31, metal=0.64),
        alu_mid=m("金属·中灰钢箱梁面板_alu", "#929ca6", "metal", rough=0.36, metal=0.56),
        steel_dark=m("金属·深炭灰幕墙钢龙骨_alu", "#2e343c", "metal", rough=0.40, metal=0.56),
        qm_charcoal=m("金属·大屯QM深黑穿孔铝板_alu", "#24272c", "metal", rough=0.48, metal=0.40),
        white_steel=m("金属·纯白钢结构桁架", "#f1f1ed", "paint", rough=0.28, metal=0.20),
        brt_blue=m("市政·安立路BRT3深灰蓝封闭裙板", "#3c668c", "paint", rough=0.34, metal=0.22),
        brt_blue_lt=m("市政·安立路BRT3钢蓝门框", "#517ca3", "paint", rough=0.32, metal=0.20),
        brt_blue_dk=m("市政·安立路BRT3深石板灰蓝钢构", "#293542", "metal", rough=0.38, metal=0.46),
        brt_silver=m("市政·安立路BRT3拉丝银灰铝檐_alu", "#9fa8b2", "metal", rough=0.30, metal=0.62),
        brt_safety_yellow=m("市政·BRT站台边缘明黄安全警戒线", "#dfa828", "paint", rough=0.42),
        brt_line_red=m("市政·BRT专用道橘红标线", "#cc7456", "paint", rough=0.44),
        portal_cyan=m("水立方·东门浅天蓝渐变挑框", "#66bae2", "paint", rough=0.24, metal=0.12, emit=0.03),
        viaduct_conc=m("桥梁·5号线预应力箱梁混凝土_concrete", "#b4b1a8", "concrete", rough=0.74, tile_m=3.2),
        viaduct_web=m("桥梁·5号线箱梁腹板混凝土_concrete", "#9d9a91", "concrete", rough=0.78, tile_m=3.0),
        viaduct_soffit=m("桥梁·5号线箱梁底暗混凝土_concrete", "#78766f", "concrete", rough=0.82, tile_m=3.0),
        barrier_white=m("桥梁·5号线浅白隔音屏面板", "#e6e5df", "paint", rough=0.32, metal=0.18),
        # Stones, Granites, Terracotta & Residential Plasters
        pangu_white=m("石材·盘古象牙白花岗岩_granite", "#eceae3", "granite_02", rough=0.54, tile_m=2.2),
        pangu_trim=m("石材·盘古亮白雕花压顶_granite", "#f4f2ec", "granite_02", rough=0.48, tile_m=2.0),
        travertine=m("石材·数字北京洞石灰碑_stone", "#cbc4b6", "stone", rough=0.64, tile_m=2.4),
        cncc_champagne=m("石材·国家会议中心香槟白石_stone", "#d6cfc2", "stone", rough=0.56, tile_m=2.4),
        granite_light=m("石材·浅灰广场花岗岩_granite", "#b4b2ac", "granite_02", rough=0.60, tile_m=2.0),
        granite_mid=m("石材·慧忠北里中灰火烧石_stone", "#94918b", "stone", rough=0.64, tile_m=2.2),
        granite_dark=m("石材·芝麻黑基座花岗岩_stone", "#4a4e54", "stone", rough=0.58, tile_m=2.0),
        anli_salmon=m("石材·安立花园暖红花岗岩_stone", "#b8725e", "stone", rough=0.62, tile_m=2.2),
        hotel_eggcrate=m("石材·名人酒店深褐石格栅_stone", "#56524e", "stone", rough=0.68, tile_m=2.2),
        res_sand=m("墙面·慧忠北里90年代米黄砖_stone", "#cabfa9", "stone", rough=0.70, tile_m=1.8),
        res_cream=m("墙面·凯富暖白涂料_plaster", "#e2dbd0", "plaster", rough=0.68, tile_m=2.4),
        comfort_crown=m("墙面·凯富顶层赤陶褐_stone", "#8c5c45", "stone", rough=0.68, tile_m=2.0),
        by_grey=m("墙面·阳光新干线冷灰外墙_plaster", "#a19e98", "plaster", rough=0.70, tile_m=2.4),
        by_ochre=m("墙面·阳光新干线杏黄竖带_plaster", "#b6a796", "plaster", rough=0.68, tile_m=2.4),
        clinic_brick=m("墙面·北苑路红褐劈开砖_brick", "#684239", "brick", rough=0.76, tile_m=1.5),
        classical_roof=m("屋面·历史研究院青铜灰瓦_roof", "#4b5056", "roof", rough=0.52, metal=0.22, tile_m=1.8),
        roof_terracotta=m("屋面·坡屋顶红陶瓦_roof", "#b2483c", "roof", rough=0.60, tile_m=1.6),
        roof_dark=m("屋面·平屋顶防水层_roof", "#484c52", "roof", rough=0.84, tile_m=3.6),
        lawn_green=m("景观·草坪绿地_grass", "#4d673a", "grass", rough=0.86, tile_m=4.0),
        # Signage, Flags & Accents
        sign_red=m("商业·中国红门头招牌_sign", "#c92424", "paint", rough=0.28, emit=0.38),
        sign_navy=m("商业·浦发深蓝门头_sign", "#183a7a", "paint", rough=0.30, emit=0.18),
        sign_blue=m("市政·交通指路蓝牌_sign", "#1b5299", "paint", rough=0.32),
        sign_green=m("商业·社区翠绿门头_sign", "#1c6e46", "paint", rough=0.32),
        sign_gold=m("商业·暖金立体发光字_sign", "#efc254", "metal", rough=0.26, metal=0.50, emit=0.75),
        sign_yellow=m("商业·明黄促销发光字_sign", "#eab826", "paint", rough=0.28, emit=0.45),
        sign_white=m("标识·高亮立体白字_sign", "#f7f6f1", "plain", rough=0.24, emit=0.55),
        led_screen=m("商业·盘古深蓝LED巨幕", "#1d4e78", "plain", rough=0.22, emit=0.95),
        hoard_green=m("市政·深绿施工围挡", "#264d28", "plain", rough=0.58, tile_m=1.4),
        scaff_olive=m("市政·墨绿防尘密目网", "#485a3b", "plain", rough=0.82, tile_m=2.0),
        haz_yellow=m("市政·警示黄_haz", "#e4b224", "paint", rough=0.36),
        haz_black=m("市政·警示黑_haz", "#202328", "paint", rough=0.48),
        ac_white=m("构件·白色空调外机盒", "#deddd6", "paint", rough=0.44, metal=0.16),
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
    mull_pitch: float = 2.6,
    fin_depth: float = 0.24,
    seed: int = 101,
) -> None:
    """Extrudes an OSM polygon as a Non-Nanite translucent glass curtain-wall building with daytime blind backing."""
    rng = Random(seed)
    poly = orient(poly.simplify(0.22, preserve_topology=True), sign=1.0)
    h = z1 - z0
    if h <= 1.0 or poly.is_empty:
        return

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
            slab_p = poly.buffer(-0.14, join_style=2)
            if not slab_p.is_empty:
                scope.extrude_shapely(slab_p, zb1 - 0.18, zb1, wall_mat=m.floor_slab, top_mat=None)

    scope.extrude_shapely(poly, z0, z1 - 0.30, wall_mat=glass_mat, top_mat=m.roof_dark)
    sp_ring = poly.buffer(0.07, join_style=2)
    zf = z0 + floor_h
    while zf < z1 - 0.8:
        scope.extrude_shapely(sp_ring, zf - 0.16, zf + 0.14, wall_mat=spandrel_mat, top_mat=None)
        zf += floor_h
    scope.extrude_shapely(poly.buffer(0.22, join_style=2), z1 - 0.50, z1 + 0.24, wall_mat=mull_mat, top_mat=mull_mat)

    coords = list(poly.exterior.coords)
    for i in range(len(coords) - 1):
        x0, y0 = coords[i]
        x1, y1 = coords[i + 1]
        el = hypot(x1 - x0, y1 - y0)
        if el < 2.2:
            continue
        nx, ny = (y1 - y0) / el, -(x1 - x0) / el
        eyaw = math.atan2(y1 - y0, x1 - x0)
        nm_cnt = max(2, int(round(el / mull_pitch)))
        for km in range(nm_cnt + 1):
            t = km / nm_cnt
            is_major = (km in (0, nm_cnt)) or (km % 3 == 0)
            fw = 0.20 if is_major else 0.09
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
    """Builds a 3D clear-glass retail storefront row with lit interiors, counters & 3D Chinese signage along local X (facing -Y)."""
    n_s = len(shops)
    if n_s == 0 or span < 3.0:
        return
    pitch = span / n_s
    scope.box((0.0, 3.05, z_base + 0.5 * room_h), (span - 0.2, 0.24, room_h), m.lobby_wall)
    scope.box((0.0, 1.60, z_base + 0.04), (span - 0.2, 2.90, 0.08), m.granite_light)
    scope.box((0.0, 1.35, z_base + room_h - 0.14), (span - 0.6, 0.45, 0.08), m.lobby_warm)

    for idx, (label, fascia_mat, txt_mat) in enumerate(shops):
        uc = -0.5 * span + (idx + 0.5) * pitch
        scope.box((uc - 0.5 * pitch + 0.16, 0.85, z_base + 0.5 * room_h), (0.32, 1.85, room_h), m.granite_dark)
        _pane(scope, uc, 0.08, z_base + 0.18, pitch - 0.36, room_h - 0.96, m.glass_shop)
        scope.box((uc, 0.04, z_base + 0.10), (pitch - 0.34, 0.16, 0.20), m.granite_dark)
        for dm in (-0.22, 0.22):
            scope.box((uc + dm * pitch, 0.05, z_base + 0.5 * (room_h - 0.8)), (0.06, 0.10, room_h - 0.96), m.steel_dark)
        storefront_display(
            scope.child((uc, 0.42, z_base + 0.08), 0.0),
            min(5.0, pitch - 0.9),
            idx + 1,
            m.steel_dark,
            m.lobby_warm,
            m.wood_counter,
            (m.sign_red, m.sign_blue, m.sign_green, m.pangu_white),
        )
        fz = z_base + room_h - 0.34
        scope.box((uc, -0.14, fz), (pitch - 0.10, 0.36, 0.96), fascia_mat)
        scope.box((uc, -0.33, fz + 0.49), (pitch - 0.06, 0.08, 0.06), m.alu_bright)
        if label:
            scope.text_3d(label, (uc, -0.35, fz), 0.46, txt_mat, max_width=pitch * 0.84, depth=0.04)


def _ice_crack_voronoi_ribbon(
    scope: Any,
    waypoints: Sequence[Tuple[float, float]],
    width: float,
    clip_region: Polygon,
    z_mortar: float,
    z_top: float,
    m: SimpleNamespace,
    seed: int,
    step: float = 1.45,
) -> None:
    """Genuine 3D Shapely Voronoi irregular-polygon ice-crack granite paving mosaic."""
    rng = Random(seed)
    line = LineString(waypoints)
    outer = line.buffer(width * 0.5, cap_style="flat", join_style="mitre").intersection(clip_region)
    inner = line.buffer(width * 0.5 - 0.32, cap_style="flat", join_style="mitre").intersection(clip_region)
    if outer.is_empty or inner.is_empty:
        return
    border = s.set_precision(outer.difference(inner), grid_size=0.02)
    inner_clean = s.set_precision(inner, grid_size=0.02)
    scope.paint_shapely(border, z_top - 0.001, m.granite_light, skirt_z=z_mortar - 0.001, skirt_mat=m.ice_mortar)
    scope.paint_shapely(inner_clean, z_mortar, m.ice_mortar)

    seed_env = inner.buffer(2.0)
    minx, miny, maxx, maxy = seed_env.bounds
    pts: List[Tuple[float, float]] = []
    yy, row = miny, 0
    while yy <= maxy:
        xx = minx + (0.5 * step if row % 2 else 0.0)
        while xx <= maxx:
            jx = xx + rng.uniform(-0.34, 0.34) * step
            jy = yy + rng.uniform(-0.34, 0.34) * step
            if seed_env.contains(Point(jx, jy)):
                pts.append((jx, jy))
            xx += step
        yy += step * 0.88
        row += 1
    if len(pts) < 4:
        return
    vor = s.voronoi_polygons(MultiPoint(pts), extend_to=seed_env.buffer(2.5))
    for idx, cell in enumerate(s.get_parts(vor)):
        clipped = cell.intersection(inner)
        if clipped.is_empty or clipped.area < 0.12:
            continue
        slab = s.set_precision(clipped.buffer(-0.025, join_style="mitre").simplify(0.03, preserve_topology=True), grid_size=0.025)
        if slab.is_empty or slab.area < 0.08:
            continue
        smat = m.ice_stones[(idx * 7 + int(abs(slab.centroid.x + slab.centroid.y))) % len(m.ice_stones)]
        scope.paint_shapely(slab, z_top, smat)


# ============================================================================
# NODE 1: NATIONAL STADIUM "BIRD'S NEST" (`国家体育场·鸟巢`) & EAST RING PLAZA (`B05-NC-F/R`)
# ============================================================================

def build_node_1_birds_nest_and_east_plaza(ir: Any, m: SimpleNamespace) -> None:
    bn = ir.batch("node_1_birds_nest_national_stadium", category="core")

    # 1. Exact OSM `r563404` National Stadium Bird's Nest: center=(-5653.8, 8984.3), ~332m (N-S) x 296m (E-W)
    cx, cy = -5653.8, 8984.3
    rx, ry = 146.0, 165.5
    z_plinth = 1.65

    def z_rim(theta: float) -> float:
        # True saddle geometry: 68.5m soaring peaks at North/South (theta = +-pi/2) & 42.5m waist at East/West (theta = 0, pi)!
        return 55.5 - 13.0 * cos(2.0 * theta)

    def wall_pt(theta: float, t: float, dr: float = 0.0) -> Tuple[float, float, float]:
        zr = z_rim(theta)
        if t <= 1.0:
            sc = 0.89 + 0.135 * sin(pi * (0.12 + 0.78 * t)) + dr
            zz = z_plinth + t * (zr - z_plinth)
        else:
            u = min(1.0, (t - 1.0) / 0.36)
            sc = 0.935 - 0.32 * (u ** 0.88) + dr
            zz = zr + 1.25 * sin(pi * min(1.0, u * 1.4)) - 2.8 * (u ** 1.5)
        return (cx + rx * sc * cos(theta), cy + ry * sc * sin(theta), zz)

    # Multi-stepped granite stadium podium (`Z = 0.15..1.65 m`)
    n_ell = 64
    for sc_step, zlo, zhi in ((1.035, 0.14, 0.65), (1.005, 0.65, 1.15), (0.975, 1.15, z_plinth)):
        pts_st = [(cx + rx * sc_step * cos(2.0 * pi * i / n_ell), cy + ry * sc_step * sin(2.0 * pi * i / n_ell)) for i in range(n_ell)]
        bn.prism(pts_st, zlo, zhi, m.granite_light)

    # Perimeter security fence & red-lettered gate entrance canopies around stadium plinth
    n_fence = 48
    for i in range(n_fence):
        th0 = 2.0 * pi * i / n_fence
        th1 = 2.0 * pi * (i + 1) / n_fence
        fx0, fy0 = cx + rx * 1.015 * cos(th0), cy + ry * 1.015 * sin(th0)
        fx1, fy1 = cx + rx * 1.015 * cos(th1), cy + ry * 1.015 * sin(th1)
        bn.box((fx0, fy0, 1.55), (0.14, 0.14, 1.85), m.white_steel)
        bn.beam((fx0, fy0, 1.72), (fx1, fy1, 1.72), 0.14, 0.95, m.sign_red if i % 3 != 0 else m.alu_silver)
        bn.beam((fx0, fy0, 2.30), (fx1, fy1, 2.30), 0.18, 0.14, m.white_steel)

    gate_specs = [
        (1.22 * pi, "D"), (1.36 * pi, "E"), (1.55 * pi, "F"),
        (1.82 * pi, "G"), (0.08 * pi, "H"), (0.28 * pi, "J"), (0.76 * pi, "B"),
    ]
    for th_g, g_let in gate_specs:
        px, py = cx + rx * 1.005 * cos(th_g), cy + ry * 1.005 * sin(th_g)
        tx, ty = -rx * sin(th_g), ry * cos(th_g)
        pav = bn.child((px, py, z_plinth), math.atan2(ty, tx))
        pav.box((0.0, 2.2, 1.85), (17.5, 4.2, 3.70), m.void_dark)
        pav.box((0.0, 1.4, 3.85), (19.6, 6.2, 0.42), m.white_steel)
        pav.box((0.0, -1.68, 3.85), (19.8, 0.22, 0.56), m.haz_yellow if g_let in ("H", "G") else m.sign_red)
        pav.text_3d(g_let, (5.8, -1.75, 5.25), 2.45, m.sign_red, depth=0.22)
        for ux in (-7.8, -2.6, 2.6, 7.8):
            pav.box((ux, -1.25, 1.85), (0.24, 0.24, 3.70), m.alu_silver)

    # ------------------------------------------------------------------
    # OPEN ELLIPTICAL OCULUS: ZERO BLACK ROOF LID (`BEV_01/02/03`)!
    # Deep dark architectural shadow annulus (`sc = 0.72..0.80`) + Recessed Dark-Crimson Bowl
    # + Full Open Olympic 400m Running Track + Green Turf Football Pitch (`#2e6b34`) & White Markings!
    # ------------------------------------------------------------------
    n_bowl = 56
    ann_outer = [(cx + rx * 0.795 * cos(2.0 * pi * i / n_bowl), cy + ry * 0.795 * sin(2.0 * pi * i / n_bowl)) for i in range(n_bowl)]
    ann_inner = [(cx + rx * 0.715 * cos(2.0 * pi * i / n_bowl), cy + ry * 0.715 * sin(2.0 * pi * i / n_bowl)) for i in range(n_bowl)]
    shadow_annulus = Polygon(ann_outer, [list(reversed(ann_inner))])
    bn.extrude_shapely(shadow_annulus, z_plinth, 36.5, wall_mat=m.bn_shadow_void, top_mat=m.bn_shadow_void)

    # Interior Arena Floor (`Z = 1.66 m`): Red Athletics Track Oval + Green Turf Football Pitch (`68 x 105 m`) + White Markings!
    arena_floor = Polygon([(cx + rx * 0.72 * cos(2.0 * pi * i / n_bowl), cy + ry * 0.72 * sin(2.0 * pi * i / n_bowl)) for i in range(n_bowl)])
    bn.paint_shapely(arena_floor, z_plinth + 0.02, m.granite_dark)
    track_outer = Polygon([(cx + 58.0 * cos(2.0 * pi * i / 48), cy + 91.0 * sin(2.0 * pi * i / 48)) for i in range(48)])
    bn.paint_shapely(track_outer, z_plinth + 0.04, m.bn_track_red)
    for ln_i in range(5):
        rx_l, ry_l = 41.5 + ln_i * 3.6, 73.5 + ln_i * 3.6
        tr_ring = Polygon([(cx + rx_l * cos(2.0 * pi * i / 48), cy + ry_l * sin(2.0 * pi * i / 48)) for i in range(48)])
        tr_in = Polygon([(cx + (rx_l - 0.22) * cos(2.0 * pi * i / 48), cy + (ry_l - 0.22) * sin(2.0 * pi * i / 48)) for i in range(48)])
        bn.paint_shapely(tr_ring.difference(tr_in), z_plinth + 0.055, m.bn_line_white)

    # Green turf football pitch (`#2e6b34` / `#35793c` mowed stripes, 68m x 105m)
    pw_f, pl_f = 68.0, 105.0
    n_stripes = 10
    st_dy = pl_f / n_stripes
    for st_i in range(n_stripes):
        sy_c = cy - 0.5 * pl_f + (st_i + 0.5) * st_dy
        bn.box((cx, sy_c, z_plinth + 0.06), (pw_f, st_dy, 0.02), m.bn_turf_a if st_i % 2 == 0 else m.bn_turf_b)
    # Crisp white football pitch markings (touchlines, halfway line, center circle, penalty boxes & goals)
    zl_f = z_plinth + 0.08
    for sx_f in (-0.5 * pw_f, 0.5 * pw_f):
        bn.box((cx + sx_f, cy, zl_f), (0.32, pl_f, 0.015), m.bn_line_white)
    for sy_f in (-0.5 * pl_f, 0.0, 0.5 * pl_f):
        bn.box((cx, cy + sy_f, zl_f), (pw_f, 0.32, 0.015), m.bn_line_white)
    cc_out = Polygon([(cx + 9.25 * cos(2.0 * pi * i / 32), cy + 9.25 * sin(2.0 * pi * i / 32)) for i in range(32)])
    cc_in = Polygon([(cx + 8.92 * cos(2.0 * pi * i / 32), cy + 8.92 * sin(2.0 * pi * i / 32)) for i in range(32)])
    bn.paint_shapely(cc_out.difference(cc_in), zl_f, m.bn_line_white)
    for sgn_g in (-1.0, 1.0):
        gy_end = cy + sgn_g * 0.5 * pl_f
        bn.box((cx, gy_end - sgn_g * 16.5, zl_f), (40.3, 0.30, 0.015), m.bn_line_white)
        for px_b in (-20.15, 20.15):
            bn.box((cx + px_b, gy_end - sgn_g * 8.25, zl_f), (0.30, 16.5, 0.015), m.bn_line_white)
        # Goalposts
        bn.beam((cx - 3.66, gy_end, zl_f + 2.44), (cx + 3.66, gy_end, zl_f + 2.44), 0.16, 0.16, m.white_steel)
        bn.cylinder((cx - 3.66, gy_end, zl_f), (cx - 3.66, gy_end, zl_f + 2.44), 0.09, m.white_steel, segments=6)
        bn.cylinder((cx + 3.66, gy_end, zl_f), (cx + 3.66, gy_end, zl_f + 2.44), 0.09, m.white_steel, segments=6)

    # 3-Tiered Recessed Dark-Crimson Spectator Bowl (sloping outward from field sc=0.43 to sc=0.81 — deep shadow gap behind steel!)
    bowl_tiers = (
        (0.03, 0.30, 0.430, 0.555, 0.560, 0.630, m.bn_red_bowl),
        (0.34, 0.63, 0.565, 0.685, 0.640, 0.710, m.bn_red_deep),
        (0.67, 0.94, 0.695, 0.805, 0.715, 0.785, m.bn_red_bowl),
    )
    for t_lo, t_hi, sx_lo, sx_hi, sy_lo, sy_hi, bmat in bowl_tiers:
        v_band, f_band = [], []
        for i in range(n_bowl):
            th = 2.0 * pi * i / n_bowl
            zb_top = 44.5 - 7.5 * cos(2.0 * th)
            za = z_plinth + 0.8 + t_lo * (zb_top - z_plinth)
            zb = z_plinth + 0.8 + t_hi * (zb_top - z_plinth)
            # Inner seating slope (facing pitch & sky!) AND outer crimson concrete bowl wall (facing through outer steel lattice!)
            v_band.append((cx + rx * sx_lo * cos(th), cy + ry * sy_lo * sin(th), za))
            v_band.append((cx + rx * sx_hi * cos(th), cy + ry * sy_hi * sin(th), zb))
        for i in range(n_bowl):
            j = (i + 1) % n_bowl
            f_band.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
            f_band.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        bn.mesh(v_band, f_band, bmat, smooth=True)

        # Outer crimson bowl vertical shell (`sc = 0.79..0.815`, 15-20m recessed behind outer steel basket!) + dark shadow soffit slabs
        v_ext, f_ext = [], []
        sc_ext_lo = 0.765 + 0.045 * t_lo
        sc_ext_hi = 0.765 + 0.045 * t_hi
        for i in range(n_bowl):
            th = 2.0 * pi * i / n_bowl
            zb_top = 45.0 - 7.5 * cos(2.0 * th)
            za = z_plinth + t_lo * (zb_top - z_plinth)
            zb = z_plinth + t_hi * (zb_top - z_plinth)
            v_ext.append((cx + rx * sc_ext_lo * cos(th), cy + ry * sc_ext_lo * sin(th), za))
            v_ext.append((cx + rx * sc_ext_hi * cos(th), cy + ry * sc_ext_hi * sin(th), zb))
        for i in range(n_bowl):
            j = (i + 1) % n_bowl
            f_ext.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        bn.mesh(v_ext, f_ext, bmat, smooth=True)

        sc_slab = sc_ext_hi + 0.018
        for i in range(n_bowl):
            th_a = 2.0 * pi * i / n_bowl
            th_b = 2.0 * pi * ((i + 1) % n_bowl) / n_bowl
            za_s = z_plinth + (t_hi + 0.012) * ((45.0 - 7.5 * cos(2.0 * th_a)) - z_plinth)
            zb_s = z_plinth + (t_hi + 0.012) * ((45.0 - 7.5 * cos(2.0 * th_b)) - z_plinth)
            bn.beam(
                (cx + rx * sc_slab * cos(th_a), cy + ry * sc_slab * sin(th_a), za_s),
                (cx + rx * sc_slab * cos(th_b), cy + ry * sc_slab * sin(th_b), zb_s),
                2.4, 0.55, m.bn_shadow_void if t_hi < 0.7 else m.granite_light,
            )

    # Translucent silver-white PTFE inner roof acoustic membrane ring (`t in [1.02, 1.35]`, open oculus inside t > 1.35!)
    v_mem, f_mem = [], []
    for i in range(n_bowl):
        th = 2.0 * pi * i / n_bowl
        pm0 = wall_pt(th, 1.02, dr=-0.024)
        pm1 = wall_pt(th, 1.35, dr=-0.024)
        v_mem.append((pm0[0], pm0[1], pm0[2] - 1.35))
        v_mem.append((pm1[0], pm1[1], pm1[2] - 1.35))
    for i in range(n_bowl):
        j = (i + 1) % n_bowl
        f_mem.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        f_mem.append((2 * i + 1, 2 * j + 1, 2 * j, 2 * i))
    bn.mesh(v_mem, f_mem, m.bn_membrane, smooth=True)

    # Diagonal exterior concourse grand staircases slung inside the deep shadow gallery
    for k in range(12):
        th_s = 2.0 * pi * k / 12.0
        for sgn in (1.0, -1.0):
            for st in range(8):
                ta, tb = 0.03 + 0.78 * (st / 8.0), 0.03 + 0.78 * ((st + 1) / 8.0)
                bn.beam(wall_pt(th_s + sgn * 0.28 * ta, ta, dr=-0.072), wall_pt(th_s + sgn * 0.28 * tb, tb, dr=-0.072), 1.95, 0.78, m.granite_light)

    # ------------------------------------------------------------------
    # Authentic Flat-Faced Matte Silver-Grey Trapezoidal Steel Box-Girders (`1.3 - 2.0 m` wide!)
    # Custom surface-normal-aligned lofting so flat silver faces always lie flush with the stadium saddle!
    # ------------------------------------------------------------------
    def surface_outward_normal(theta: float, t: float) -> Tuple[float, float, float]:
        if t <= 1.0:
            nx, ny, nz = cos(theta) / rx, sin(theta) / ry, 0.14 * (t - 0.45) / 40.0
        else:
            nx, ny, nz = 0.22 * cos(theta) / rx, 0.22 * sin(theta) / ry, 1.0 / 30.0
        nl = math.sqrt(nx * nx + ny * ny + nz * nz)
        return (nx / nl, ny / nl, nz / nl)

    def add_flat_box_girder(pts_th_t: Sequence[Tuple[float, float]], w_face: float, depth: float, face_mat: int, web_mat: int, dr: float = 0.0) -> None:
        v_face, f_face = [], []
        v_web, f_web = [], []
        hw_o = 0.5 * w_face
        hw_i = 0.39 * w_face  # Subtle trapezoidal box-girder taper!
        for idx_s in range(len(pts_th_t) - 1):
            th0, t0 = pts_th_t[idx_s]
            th1, t1 = pts_th_t[idx_s + 1]
            p0 = wall_pt(th0, t0, dr=dr)
            p1 = wall_pt(th1, t1, dr=dr)
            dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            dl = math.sqrt(dx * dx + dy * dy + dz * dz)
            if dl < 0.25:
                continue
            tx, ty, tz = dx / dl, dy / dl, dz / dl
            sec_pts = []
            for px_i, py_i, pz_i, th_i, t_i in ((p0[0], p0[1], p0[2], th0, t0), (p1[0], p1[1], p1[2], th1, t1)):
                nx, ny, nz = surface_outward_normal(th_i, t_i)
                # Side vector S = T x N lying tangent to the stadium saddle surface!
                sx, sy, sz = ty * nz - tz * ny, tz * nx - tx * nz, tx * ny - ty * nx
                sl = math.sqrt(sx * sx + sy * sy + sz * sz)
                if sl < 1e-4:
                    sx, sy, sz = - math.sin(th_i), math.cos(th_i), 0.0
                else:
                    sx, sy, sz = sx / sl, sy / sl, sz / sl
                # 4 trapezoidal corners: 0=outer-left, 1=outer-right, 2=inner-right, 3=inner-left
                c0 = (px_i - hw_o * sx + 0.12 * depth * nx, py_i - hw_o * sy + 0.12 * depth * ny, pz_i - hw_o * sz + 0.12 * depth * nz)
                c1 = (px_i + hw_o * sx + 0.12 * depth * nx, py_i + hw_o * sy + 0.12 * depth * ny, pz_i + hw_o * sz + 0.12 * depth * nz)
                c2 = (px_i + hw_i * sx - 0.88 * depth * nx, py_i + hw_i * sy - 0.88 * depth * ny, pz_i + hw_i * sz - 0.88 * depth * nz)
                c3 = (px_i - hw_i * sx - 0.88 * depth * nx, py_i - hw_i * sy - 0.88 * depth * ny, pz_i - hw_i * sz - 0.88 * depth * nz)
                sec_pts.append((c0, c1, c2, c3))
            a0, a1, a2, a3 = sec_pts[0]
            b0, b1, b2, b3 = sec_pts[1]
            bf = len(v_face)
            v_face.extend((a0, a1, b1, b0, a3, a2, b2, b3))
            f_face.append((bf + 0, bf + 1, bf + 2, bf + 3))  # Broad flat outer silver face
            f_face.append((bf + 7, bf + 6, bf + 5, bf + 4))  # Inner soffit face
            bw = len(v_web)
            v_web.extend((a1, a2, b2, b1, a3, a0, b0, b3))
            f_web.append((bw + 0, bw + 1, bw + 2, bw + 3))   # Right web
            f_web.append((bw + 4, bw + 5, bw + 6, bw + 7))   # Left web
        if f_face:
            bn.mesh(v_face, f_face, face_mat, smooth=False)
        if f_web:
            bn.mesh(v_web, f_web, web_mat, smooth=False)

    # 24 Counter-Inclined Primary Portal Box-Girder Pairs (`1.90 m` wide flat silver faces!)
    n_portals = 24
    for k in range(n_portals):
        th0 = 2.0 * pi * k / n_portals
        bx, by, _ = wall_pt(th0, 0.0)
        bn.box((bx, by, z_plinth + 0.95), (2.9, 2.9, 1.90), m.bn_steel_pri, local_yaw=th0)
        pts_p1 = [(th0 + 0.44 * (1.35 * i / 13.0), 1.35 * i / 13.0) for i in range(14)]
        pts_p2 = [(th0 - 0.44 * (1.35 * i / 13.0), 1.35 * i / 13.0) for i in range(14)]
        add_flat_box_girder(pts_p1, 1.88, 1.42, m.bn_steel_pri, m.bn_steel_ter, dr=0.005)
        add_flat_box_girder(pts_p2, 1.88, 1.42, m.bn_steel_pri, m.bn_steel_ter, dr=-0.005)

    # Saddle-Crest Cornice & Inner Oculus Compression Ring Box-Girders (`2.05 m` wide!)
    n_rim = 64
    for t_ring, gw, gd, rmat, dr_r in (
        (0.96, 1.75, 1.30, m.bn_steel_pri, 0.009),
        (1.03, 1.65, 1.25, m.bn_steel_sec, 0.006),
        (1.35, 2.05, 1.45, m.bn_steel_pri, 0.002),
    ):
        ring_pts = [(2.0 * pi * i / n_rim, t_ring) for i in range(n_rim + 1)]
        add_flat_box_girder(ring_pts, gw, gd, rmat, m.bn_steel_ter, dr=dr_r)

    # Curated 34-Member Diagonal Basketweave Secondary Box-Girders (`1.48 m` wide) + 28 Tertiary Braces (`1.18 m` wide)
    rng = Random(20080808)
    for g_idx in range(34):
        th_start = 2.0 * pi * (g_idx / 34.0) + rng.uniform(-0.08, 0.08)
        sweep = (1.0 if g_idx % 2 == 0 else -1.0) * rng.uniform(0.92, 1.48)
        t_a, t_b = rng.uniform(0.02, 0.38), rng.uniform(0.70, 1.16)
        bow = rng.uniform(-0.09, 0.11)
        dr_g = 0.012 if g_idx % 2 == 0 else -0.010
        g_pts = []
        for c_i in range(13):
            uf = c_i / 12.0
            gt = max(0.0, min(1.33, t_a + (t_b - t_a) * uf + bow * sin(pi * uf)))
            g_pts.append((th_start + sweep * uf, gt))
        add_flat_box_girder(g_pts, 1.48, 1.22, m.bn_steel_sec, m.bn_steel_ter, dr=dr_g)

    for s_idx in range(28):
        th_base = 2.0 * pi * (s_idx / 28.0) + rng.uniform(-0.06, 0.06)
        d_th = rng.choice((-1.0, 1.0)) * rng.uniform(0.18, 0.34)
        t0_s = 0.0 if rng.random() < 0.70 else rng.uniform(0.12, 0.30)
        t1_s = 1.30 if rng.random() < 0.62 else rng.uniform(0.84, 1.05)
        b_pts = [(th_base + d_th * ((t0_s + (t1_s - t0_s) * (i / 9.0)) - t0_s), t0_s + (t1_s - t0_s) * (i / 9.0)) for i in range(10)]
        add_flat_box_girder(b_pts, 1.18, 1.05, m.bn_steel_sec, m.bn_steel_ter, dr=rng.uniform(-0.014, 0.008))

    # SW Forecourt Dark Basalt Cobble Plaza (`N >= 8706.5`, preserving foreground Beichen Rd / Stadium South Rd at N in [8662..8706.5]!)
    sw_clip = sbox(-5835.0, 8706.5, -5480.0, 8865.0)
    bn.paint_shapely(sw_clip, 0.155, m.bn_cobble_dark, skirt_z=0.0, skirt_mat=m.granite_dark)
    _ice_crack_voronoi_ribbon(
        bn,
        [(-5760.0, 8707.0), (-5735.0, 8738.0), (-5702.0, 8778.0), (-5650.0, 8832.0)],
        width=9.6,
        clip_region=sw_clip,
        z_mortar=0.158,
        z_top=0.165,
        m=m,
        seed=20260711,
        step=1.18,
    )
    _ice_crack_voronoi_ribbon(
        bn,
        [(-5745.0, 8768.0), (-5665.0, 8792.0), (-5545.0, 8810.0)],
        width=7.0,
        clip_region=sw_clip,
        z_mortar=0.158,
        z_top=0.165,
        m=m,
        seed=20260712,
        step=1.55,
    )

    # Beijing Olympic Museum Podium (`北京奥运博物馆`, true OSM `w1127819777` at `(-5653.6, 8732.0)` in `OLY_01_facade` right midground!)
    bn.box((-5653.6, 8734.0, 2.85), (48.0, 17.5, 5.40), m.cncc_champagne, local_yaw=radians(-12.0))
    bn.box((-5653.6, 8734.0, 5.65), (50.2, 18.8, 0.35), m.pangu_white, local_yaw=radians(-12.0))
    bn.child((-5656.0, 8724.8, 0.0), radians(-12.0)).text_3d("北京奥运博物馆", (0.0, -0.25, 3.85), 2.15, m.sign_gold, max_width=28.0, depth=0.20)
    for bf_x in (-5682.0, -5624.0, -5596.0):
        bn.cylinder((bf_x, 8722.0, 0.15), (bf_x, 8722.0, 11.2), 0.08, m.white_steel, segments=8)
        bn.box((bf_x + 0.55, 8722.0, 8.2), (1.0, 0.05, 3.6), m.pangu_white)
    for mx, my in ((-5788.0, 8845.0), (-5512.0, 8842.0), (-5792.0, 9125.0), (-5508.0, 9122.0)):
        bn.cylinder((mx, my, 0.15), (mx, my, 44.0), 0.40, m.alu_silver, segments=8, r2=0.18)
        bn.box((mx, my, 44.2), (3.8, 1.3, 1.35), m.steel_dark)
        bn.box((mx, my, 44.2), (3.4, 1.42, 0.96), m.lobby_warm)

    # ------------------------------------------------------------------
    # East Stadium Ring Plaza & BICC/Wuzhou Sector (`B05-NC-F` at (-4917.5, 8649.8) & `B05-NC-R` at (-4869.3, 8555.0)!)
    # Guarantees unobstructed ice-crack granite plaza, metal drainage grates, 4 white conical flagpoles,
    # high-mast lamp, stone chest wall, and curved woven-steel H/GH gate pavilion with F/R stereo reversal!
    # ------------------------------------------------------------------
    ep_clip = sbox(-4965.0, 8530.0, -4840.0, 8685.0)
    bn.paint_shapely(ep_clip, 0.15, m.ice_stones[1])
    _ice_crack_voronoi_ribbon(
        bn,
        [(-4938.0, 8672.0), (-4915.0, 8642.0), (-4888.0, 8594.0), (-4864.0, 8540.0)],
        width=26.0,
        clip_region=ep_clip,
        z_mortar=0.153,
        z_top=0.160,
        m=m,
        seed=20260799,
        step=1.15,
    )
    # Rectangular metal drainage floor grates in `B05-NC-F` foreground!
    for gx_m, gy_m, gyaw in ((-4921.8, 8643.2, radians(-32.0)), (-4874.0, 8566.0, radians(-32.0))):
        bn.box((gx_m, gy_m, 0.162), (4.6, 3.6, 0.012), m.grate_steel, local_yaw=gyaw)
        for gi in range(-4, 5):
            bn.box((gx_m + gi * 0.45 * cos(gyaw), gy_m + gi * 0.45 * sin(gyaw), 0.169), (0.04, 3.55, 0.006), m.alu_bright, local_yaw=gyaw)

    # 4 White Conical Flagpoles + Fixed Plaza High-Mast Floodlight on East Edge (`B05-NC-F` left -> `B05-NC-R` right!)
    az_axis = math.atan2(-4869.26 - (-4917.50), 8554.99 - 8649.81)  # ~153 deg SSE line between F and R
    ux_e, uy_e = math.sin(az_axis), math.cos(az_axis)
    nx_e, ny_e = -uy_e, ux_e  # True ENE outward normal (+east of camera line)
    for fi, s_d in enumerate((12.0, 17.5, 23.0, 28.5)):
        fx = -4917.50 + ux_e * s_d + nx_e * 6.8
        fy = 8649.81 + uy_e * s_d + ny_e * 6.8
        bn.cylinder((fx, fy, 0.15), (fx, fy, 0.28), 0.96, m.pangu_white, segments=16)
        bn.cylinder((fx, fy, 0.28), (fx, fy, 1.05), 0.86, m.pangu_white, segments=16, r2=0.38)
        bn.cylinder((fx, fy, 1.05), (fx, fy, 12.6), 0.09, m.white_steel, segments=10, r2=0.05)
        bn.box((fx - 0.55, fy, 9.8), (1.05, 0.05, 3.2), m.sign_red if fi == 0 else m.pangu_white)
    lx_ep = -4917.50 + ux_e * 48.0 + nx_e * 7.8
    ly_ep = 8649.81 + uy_e * 48.0 + ny_e * 7.8
    bn.cylinder((lx_ep, ly_ep, 0.15), (lx_ep, ly_ep, 22.0), 0.22, m.alu_silver, segments=10, r2=0.11)
    bn.box((lx_ep, ly_ep, 22.2), (1.8, 0.9, 0.8), m.steel_dark)
    # Stone chest-wall along true East boundary (`B05-NC-R` right foreground, 10.3m clear of both F & R cameras!)
    bn.beam(
        (-4917.50 - ux_e * 8.0 + nx_e * 10.6, 8649.81 - uy_e * 8.0 + ny_e * 10.6, 0.72),
        (-4917.50 + ux_e * 116.0 + nx_e * 10.6, 8649.81 + uy_e * 116.0 + ny_e * 10.6, 0.72),
        0.55,
        1.12,
        m.travertine,
    )

    # Curved East Woven-Steel Lattice Facade & Red H / GH Gate Canopies on West Edge (`B05-NC-F` right -> `B05-NC-R` left, >= 6.5m clear!)
    arc_cx, arc_cy, arc_rx, arc_ry = -5023.5, 8606.5, 92.0, 108.0
    for k in range(18):
        th_a = -0.36 * pi + (k / 18.0) * (0.72 * pi)
        th_b = -0.36 * pi + ((k + 1) / 18.0) * (0.72 * pi)
        pa0 = (arc_cx + arc_rx * cos(th_a), arc_cy + arc_ry * sin(th_a), 0.15)
        pb1 = (arc_cx + (arc_rx + 5.5) * cos(th_b + 0.16), arc_cy + (arc_ry + 5.5) * sin(th_b + 0.16), 38.5)
        pa1 = (arc_cx + (arc_rx + 5.5) * cos(th_a - 0.16), arc_cy + (arc_ry + 5.5) * sin(th_a - 0.16), 38.5)
        pb0 = (arc_cx + arc_rx * cos(th_b), arc_cy + arc_ry * sin(th_b), 0.15)
        bn.beam(pa0, pb1, 1.15, 1.05, m.bn_steel_pri)
        bn.beam(pb0, pa1, 1.15, 1.05, m.bn_steel_sec)
        bn.beam((pa0[0] - 4.0, pa0[1], 18.0), (pb0[0] - 4.0, pb0[1], 18.0), 3.2, 28.0, m.bn_red_bowl)
        bn.beam((pa1[0], pa1[1], 38.5), (pb1[0], pb1[1], 38.5), 1.3, 1.1, m.bn_steel_pri)
        # Stainless security fence along base
        bn.beam((pa0[0] + 2.2, pa0[1], 1.15), (pb0[0] + 2.2, pb0[1], 1.15), 0.08, 1.95, m.alu_silver)
    for gx_c, gy_c, glbl in ((-4933.0, 8639.5, "H"), (-4886.0, 8561.5, "GH")):
        gc = bn.child((gx_c, gy_c, 0.15), az_axis - pi * 0.5)
        gc.box((0.0, 0.0, 3.35), (11.5, 4.6, 0.42), m.pangu_white)
        gc.box((-3.5, -2.32, 3.35), (4.2, 0.12, 0.44), m.haz_yellow)
        gc.text_3d(glbl, (2.4, -2.2, 4.85), 2.35, m.sign_red, depth=0.22)

    # Setback BICC (`北京国际会议中心`) & Wuzhou Hotel (`北辰五洲皇冠国际酒店`) masses outside plaza clearance
    _extrude_curtain_polygon_tower(bn, sbox(-5206.0, 8542.0, -5045.0, 8655.0), 0.15, 28.0, m.glass_slate, m.cncc_champagne, m.alu_silver, m, floor_h=4.5, seed=191)
    _extrude_curtain_polygon_tower(bn, sbox(-4838.0, 8612.0, -4782.0, 8732.0), 0.15, 56.0, m.glass_sapphire, m.pangu_white, m.alu_silver, m, floor_h=3.8, seed=192)


# ============================================================================
# NODE 2: NATIONAL AQUATICS CENTER "WATER CUBE" (`国家游泳中心·水立方`), DIGITAL BEIJING & INDOOR STADIUM
# ============================================================================

def _voronoi_etfe_facade(
    scope: Any,
    u0: float,
    u1: float,
    v0: float,
    v1: float,
    m: SimpleNamespace,
    *,
    seed: int = 0,
    exclude_rects: Sequence[Tuple[float, float, float, float]] = (),
) -> None:
    """Authentic 13-15-tier multi-scale 3D Weaire-Phelan Voronoi pillowed sky-blue/pearlescent ETFE cushion wall."""
    rng = Random(seed)
    span_u, span_v = u1 - u0, v1 - v0
    env = sbox(u0, v0, u1, v1)
    # Multi-scale rotated foam seed density (~13-15 cells vertically, mixed small/medium/large polyhedra!)
    step_u, step_v = 3.65, 2.28
    nu, nv = max(6, round(span_u / step_u)), max(12, round(span_v / step_v))
    du, dv = span_u / nu, span_v / nv

    raw_pts = []
    for r in range(nv + 1):
        for c in range(nu + 1):
            # Modulate density smoothly so large (~4.6m) pillows alternate with tight (~1.6m) interstitial polyhedra!
            wave = math.sin(0.37 * c + 0.53 * r) * math.cos(0.29 * c - 0.41 * r)
            if wave > 0.46 and (r not in (0, nv)) and (c not in (0, nu)) and rng.random() < 0.58:
                continue
            stag = 0.5 * du if (r % 2 == 1) else 0.0
            pu = min(u1 - 0.35, max(u0 + 0.35, u0 + c * du + stag + rng.uniform(-0.38 * du, 0.38 * du)))
            pv = min(v1 - 0.35, max(v0 + 0.35, v0 + r * dv + rng.uniform(-0.38 * dv, 0.38 * dv)))
            raw_pts.append((pu, pv))
            if wave < -0.44 and c < nu and r < nv and rng.random() < 0.52:
                raw_pts.append((
                    min(u1 - 0.45, max(u0 + 0.45, pu + rng.uniform(-0.46 * du, 0.46 * du))),
                    min(v1 - 0.45, max(v0 + 0.45, pv + rng.uniform(-0.46 * dv, 0.46 * dv))),
                ))

    vor = s.voronoi_polygons(MultiPoint(raw_pts), extend_to=env)
    cells = []
    for part in s.get_parts(vor):
        cp = part.intersection(env).simplify(0.06, preserve_topology=True)
        for sub in s.get_parts(cp):
            if isinstance(sub, Polygon) and sub.area > 0.32:
                cells.append(sub)

    rib_v, rib_f = [], []
    etfe_v = [[] for _ in range(4)]
    etfe_f = [[] for _ in range(4)]
    etfe_sm = [[] for _ in range(4)]

    for cell in cells:
        cx_c, cy_c = cell.centroid.x, cell.centroid.y
        if any(ex0 < cx_c < ex1 and ev0 < cy_c < ev1 for ex0, ex1, ev0, ev1 in exclude_rects):
            continue
        ring = list(cell.exterior.coords)[:-1]
        if len(ring) < 3:
            continue
        if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(ring, ring[1:] + ring[:1])) < 0.0:
            ring.reverse()
        k = len(ring)
        eq_r = math.sqrt(cell.area / pi)
        # Authentic pneumatic pillow dome depth (0.18m on small cells -> 0.48m on large pillows)
        puff = min(0.48, max(0.18, 0.34 * (eq_r / 1.65)))
        # Subtle thin (~0.09-0.12m total width) silver aluminum clamping strip — NEVER thick black borders!
        seam_frac = max(0.945, min(0.975, 1.0 - 0.055 / max(0.65, eq_r)))

        r0_pts = [(u, 0.01, v) for u, v in ring]
        r1_pts = [(cx_c + (u - cx_c) * seam_frac, -0.025, cy_c + (v - cy_c) * seam_frac) for u, v in ring]
        rb = len(rib_v)
        rib_v.extend(r0_pts + r1_pts)
        for i in range(k):
            j = (i + 1) % k
            rib_f.append((rb + i, rb + j, rb + k + j, rb + k + i))

        tint = rng.randrange(4)
        vb = len(etfe_v[tint])
        r2_pts = [(cx_c + (u - cx_c) * 0.62, -0.62 * puff, cy_c + (v - cy_c) * 0.62) for u, v in ring]
        etfe_v[tint].extend(r1_pts + r2_pts + [(cx_c, -puff, cy_c)])
        apex_idx = vb + 2 * k
        for i in range(k):
            j = (i + 1) % k
            etfe_f[tint].append((vb + i, vb + j, vb + k + j, vb + k + i))
            etfe_sm[tint].append(True)
            etfe_f[tint].append((vb + k + i, vb + k + j, apex_idx))
            etfe_sm[tint].append(True)

    if rib_f:
        scope.mesh(rib_v, rib_f, m.etfe_frame, smooth=False)
    for tint in range(4):
        if etfe_f[tint]:
            scope.mesh(etfe_v[tint], etfe_f[tint], m.etfe_glass[tint], smooth=etfe_sm[tint])


def build_node_2_water_cube_and_indoor_stadium(ir: Any, m: SimpleNamespace, osm_polys: Dict[str, Polygon]) -> None:
    wc = ir.batch("node_2_water_cube_digital_beijing_indoor_stadium", category="core")

    # 1. National Aquatics Center "Water Cube" (`177m x 177m x 31.2m` at E in [-6395..-6218], N in [8881..9058])
    x0, x1 = -6395.0, -6218.0
    y0, y1 = 8881.0, 9058.0
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w_x, l_y = x1 - x0, y1 - y0
    z_etfe0, z_etfe1 = 1.45, 31.20

    # Pale architectural concrete moat plinth + glowing sky-blue daytime interior cushion backing core (0.65m behind ETFE!)
    wc.box((cx, cy, 0.78), (w_x + 2.2, l_y + 2.2, 1.28), m.pangu_white)
    wc.box((cx, cy, 0.5 * (4.6 + z_etfe1)), (w_x - 1.3, l_y - 1.3, z_etfe1 - 4.6), m.etfe_inner_glow)
    wc.box((cx, cy, z_etfe1 - 0.15), (w_x - 0.4, l_y - 0.4, 0.30), m.etfe_glass[0])

    # 4 Full 177m x 29.75m 3D Multi-Scale Voronoi / Weaire-Phelan Pillowed Translucent ETFE Walls!
    east_s = wc.child((x1, cy, 0.0), 0.5 * pi)
    _voronoi_etfe_facade(
        east_s, -0.5 * l_y + 0.2, 0.5 * l_y - 0.2, z_etfe0, z_etfe1, m, seed=4301,
        exclude_rects=[(-0.5 * l_y + 108.0, 0.5 * l_y - 1.0, 1.4, 5.5)],  # East colonnade & Gate 2 / East 1 Gate
    )
    _voronoi_etfe_facade(
        wc.child((cx, y1, 0.0), pi), -0.5 * w_x + 0.2, 0.5 * w_x - 0.2, z_etfe0, z_etfe1, m, seed=4302,
        exclude_rects=[(-18.0, 18.0, 1.4, 5.6)],  # North main entrance portal
    )
    _voronoi_etfe_facade(wc.child((cx, y0, 0.0), 0.0), -0.5 * w_x + 0.2, 0.5 * w_x - 0.2, z_etfe0, z_etfe1, m, seed=4303)
    _voronoi_etfe_facade(wc.child((x0, cy, 0.0), -0.5 * pi), -0.5 * l_y + 0.2, 0.5 * l_y - 0.2, z_etfe0, z_etfe1, m, seed=4304)

    # Recessed Dark North Main Entrance Portal (`N = y1`)
    wc.box((cx, y1 - 2.0, 2.75), (34.0, 4.2, 5.20), m.void_dark)
    wc.box((cx, y1 + 0.95, 5.05), (36.5, 2.4, 1.18), m.portal_cyan)
    _pane(wc.child((cx, y1 - 0.6, 0.0), pi), 0.0, 0.0, 0.25, 31.5, 4.2, m.glass_shop)

    # Rooftop puffed ETFE cushion rim rows
    for k in range(17):
        ry = y0 + 5.2 + k * 10.0
        wc.box((x1 - 4.5, ry, z_etfe1 + 0.18), (8.2, 9.2, 0.34), m.etfe_glass[k % 4])
        wc.box((x0 + 4.5, ry, z_etfe1 + 0.18), (8.2, 9.2, 0.34), m.etfe_glass[(k + 1) % 4])

    # East Facade Sky-Blue Horizontal Fascia, Recessed White Colonnade Pillars, Gate 2 (`2号门`) & East 1 Gate (`东1门`, `B04-SL-R`!)
    # Spans N in [8990..9056]: Gate 2 in left foreground of B04-SL-R, multi-bay white pillars, and East 1 Gate projecting at NE corner!
    col_y0, col_y1 = 8988.0, 9056.0
    col_ym, col_ly = 0.5 * (col_y0 + col_y1), col_y1 - col_y0
    wc.box((x1 - 2.2, col_ym, 2.35), (4.2, col_ly, 4.4), m.void_dark)
    _pane(wc.child((x1 - 1.4, col_ym, 0.0), 0.5 * pi), 0.0, 0.0, 0.25, col_ly - 1.0, 3.95, m.glass_shop)
    # Continuous sky-blue horizontal waist beam (`Z = 4.25..5.35 m`) & white colonnade pillars (`B04-SL-R`!)
    wc.box((x1 + 0.85, col_ym, 4.80), (2.2, col_ly, 1.12), m.portal_cyan)
    wc.box((x1 + 0.80, col_ym, 4.20), (2.1, col_ly - 0.2, 0.12), m.pangu_white)
    for py_c in range(8990, 9056, 6):
        wc.box((x1 + 0.35, float(py_c), 2.18), (0.92, 0.92, 4.05), m.pangu_white)

    # Gate 2 (`2号门`, N in [8992..9008]) & East 1 Gate (`东1门`, N in [9034..9055], projecting out to E = -6212.4!)
    for gy0, gy1, px_out, glbl in ((8991.5, 9007.5, -6214.2, "国家游泳中心 · 2号门"), (9034.0, 9055.5, -6212.4, "国家游泳中心 · WATER CUBE")):
        gym, gly = 0.5 * (gy0 + gy1), gy1 - gy0
        gpw = px_out - x1
        gpcx = 0.5 * (x1 + px_out)
        wc.box((gpcx, gym, 4.85), (gpw, gly, 1.28), m.portal_cyan)
        wc.box((gpcx, gym, 4.16), (gpw - 0.15, gly - 0.2, 0.10), m.pangu_white)
        wc.box((gpcx, gy0 + 0.9, 2.75), (gpw, 1.8, 5.20), m.portal_cyan)
        pf = wc.child((px_out + 0.02, gym, 0.0), 0.5 * pi)
        pf.text_3d(glbl, (0.0, -0.04, 4.65), 0.42, m.sign_white, max_width=gly - 2.0, depth=0.04)

    # Water Cube East Gate Stone Plaza (`E in [-6218..-6055], N in [8875..9070]`), Semicircular Inlay & White Lawn Wall (`B04-SL-R`!)
    wc.box((-6136.5, 8972.5, 0.075), (163.0, 195.0, 0.15), m.granite_light)
    arc_pts = [(-6188.0, 8990.0 + 18.0 * sin(-0.5 * pi + pi * i / 20.0)) for i in range(21)]
    for i in range(20):
        a0, a1 = -0.5 * pi + pi * i / 20.0, -0.5 * pi + pi * (i + 1) / 20.0
        wc.beam((-6190.0 + 22.0 * cos(a0), 8996.0 + 22.0 * sin(a0), 0.158), (-6190.0 + 22.0 * cos(a1), 8996.0 + 22.0 * sin(a1), 0.158), 0.42, 0.012, m.pangu_white)
    # East Plaza low white kerb wall, green lawn, dark rectangular-head plaza lamp poles, granite bollards & winter trees (`B04-SL-R`!)
    wc.box((-6162.0, 9028.0, 0.48), (1.2, 64.0, 0.66), m.pangu_white)
    wc.box((-6148.0, 9028.0, 0.165), (26.0, 62.0, 0.04), m.lawn_green)
    wc.box((-6163.2, 9001.5, 0.58), (0.58, 0.62, 0.88), m.steel_dark)  # Dark trash bin on right of `B04-SL-R`!
    for ly_pl in (9005.5, 9024.0, 9044.0, 9066.0):
        wc.cylinder((-6163.0, ly_pl, 0.15), (-6163.0, ly_pl, 6.25), 0.11, m.steel_dark, segments=8, r2=0.08)
        wc.box((-6163.55, ly_pl, 6.20), (1.15, 0.36, 0.14), m.steel_dark)
        wc.box((-6163.65, ly_pl, 6.12), (0.85, 0.28, 0.03), m.lobby_warm)
    for by_bl in range(8886, 9062, 9):
        wc.box((x1 + 3.4, float(by_bl), 0.52), (0.36, 0.36, 0.74), m.granite_light)
    for bx_bl in range(-6390, -6216, 10):
        wc.box((float(bx_bl), y1 + 3.2, 0.52), (0.36, 0.36, 0.74), m.granite_light)

    # 2. Digital Beijing (`数字北京大厦`, `w207890264`, E in [-6410.7..-6339.4], N in [9202.1..9340.4], H=57m)
    # 4 monumental parallel N-S dark circuit-carved basalt stone monolith slabs with light-grey narrow end-walls (`B04-SL-R` & `OLY_02_axis`!)
    db_x0, db_x1 = -6410.7, -6339.4
    db_y0, db_y1 = 9202.1, 9340.4
    db_cy, db_ly = 0.5 * (db_y0 + db_y1), db_y1 - db_y0
    db_h = 57.0
    wc.box((0.5 * (db_x0 + db_x1), db_cy, 0.15 + 0.5 * (db_h - 1.5)), (db_x1 - db_x0 - 6.0, db_ly - 6.0, db_h - 1.5), m.glass_slate)
    slab_w = (db_x1 - db_x0 - 3 * 3.6) / 4.0
    for idx in range(4):
        sx0 = db_x0 + idx * (slab_w + 3.6)
        scx = sx0 + 0.5 * slab_w
        wc.box((scx, db_cy, 0.15 + 0.5 * db_h), (slab_w, db_ly, db_h), m.db_basalt_dark)
        wc.box((scx, db_y0 + 0.35, 0.15 + 0.5 * db_h), (slab_w - 0.3, 0.75, db_h), m.db_stone_end)
        wc.box((scx, db_y1 - 0.35, 0.15 + 0.5 * db_h), (slab_w - 0.3, 0.75, db_h), m.db_stone_end)
        for gy in np.linspace(db_y0 + 14.0, db_y1 - 14.0, 7):
            wc.box((sx0 - 0.06, float(gy), 0.15 + 0.5 * db_h), (0.16, 0.45, db_h - 3.0), m.void_dark)
            wc.box((sx0 + slab_w + 0.06, float(gy), 0.15 + 0.5 * db_h), (0.16, 0.45, db_h - 3.0), m.void_dark)

    # 3. National Indoor Stadium (`国家体育馆`, `w55883993`, E in [-6265.5..-6125.4], N in [9266.5..9518.5], H=26.5m)
    st_x0, st_x1 = -6265.5, -6125.4
    st_y0, st_y1 = 9266.5, 9518.5
    st_cx, st_cy = 0.5 * (st_x0 + st_x1), 0.5 * (st_y0 + st_y1)
    st_w, st_l = st_x1 - st_x0, st_y1 - st_y0
    wc.box((st_cx, st_cy, 1.0), (st_w + 4.0, st_l + 4.0, 1.7), m.pangu_white)
    _extrude_curtain_polygon_tower(wc, sbox(st_x0 + 2.0, st_y0 + 2.0, st_x1 - 2.0, st_y1 - 2.0), 1.85, 22.8, m.glass_cyan, m.alu_bright, m.alu_silver, m, floor_h=5.2, mull_pitch=4.2, seed=215)
    # Bi-curved undulating silver wave-fan overhanging roof (`Z = 22.5..26.8 m`)
    n_wv = 28
    for i in range(n_wv):
        ya = st_y0 - 3.0 + i * ((st_l + 6.0) / n_wv)
        yb = st_y0 - 3.0 + (i + 1) * ((st_l + 6.0) / n_wv)
        za = 23.2 + 1.65 * sin(2.0 * pi * (i / n_wv) * 1.7)
        zb = 23.2 + 1.65 * sin(2.0 * pi * ((i + 1) / n_wv) * 1.7)
        wc.quad((st_x0 - 3.0, ya, za), (st_x0 - 3.0, yb, zb), (st_x0 - 3.0, yb, zb + 2.2), (st_x0 - 3.0, ya, za + 2.2), m.alu_bright)
        wc.quad((st_x1 + 3.0, yb, zb), (st_x1 + 3.0, ya, za), (st_x1 + 3.0, ya, za + 2.2), (st_x1 + 3.0, yb, zb + 2.2), m.alu_bright)
        wc.quad((st_x0 - 3.0, ya, za + 2.2), (st_x1 + 3.0, ya, za + 2.2), (st_x1 + 3.0, yb, zb + 2.2), (st_x0 - 3.0, yb, zb + 2.2), m.alu_silver)


# ============================================================================
# NODE 3: PANGU 7-STAR PLAZA (`盘古大观` 192m DRAGON HEAD + 4 TOWERS + 66-COLUMN COLONNADE)
# ============================================================================

import numpy as np  # noqa: E402


def _diamond_trellis_bay(scope: Any, x_lat: float, y0: float, y1: float, z0: float, z1: float, nx: int, nz: int, mat: int) -> None:
    """3D white diagonal diamond steel lattice inside [y0, y1] x [z0, z1] at X = x_lat (`OLY_02_facade`, `B04-F/R`!)."""
    w, h = y1 - y0, z1 - z0
    dy, dz = w / nx, h / nz
    slope = dz / dy
    for sgn in (1.0, -1.0):
        k_rng = range(-nz, nx + 1) if sgn > 0 else range(0, nx + nz + 1)
        for k in k_rng:
            yk = y0 + k * dy
            pts = []
            for yy in (y0, y1):
                zz = z0 + sgn * slope * (yy - yk)
                if z0 - 1e-4 <= zz <= z1 + 1e-4:
                    pts.append((yy, min(z1, max(z0, zz))))
            for zz in (z0, z1):
                yy = yk + (zz - z0) / (sgn * slope)
                if y0 + 1e-4 < yy < y1 - 1e-4:
                    pts.append((yy, zz))
            if len(pts) >= 2:
                pts.sort()
                ya, za = pts[0]
                yb, zb = pts[-1]
                if hypot(yb - ya, zb - za) > 0.25:
                    scope.beam((x_lat, ya, za), (x_lat, yb, zb), 0.085, 0.095, mat)


def _pangu_tower(
    scope: Any,
    m: SimpleNamespace,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z_base: float,
    z_neck: float,
    *,
    is_dragon_head: bool = False,
    seed: int = 0,
) -> None:
    """Builds a Pangu Plaza white-granite & sapphire-glass tower with daytime blind core & flared Chinese flying-eave crown."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w_x, l_y = x1 - x0, y1 - y0
    body_h = z_neck - z_base
    f_h = 4.15 if is_dragon_head else 3.45
    floors = max(4, int(round(body_h / f_h)))
    f_h = body_h / floors

    # Daytime interior blind core + translucent glass curtain envelope
    _extrude_curtain_polygon_tower(
        scope, sbox(x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4),
        z_base, z_neck,
        m.glass_sapphire if is_dragon_head else m.glass_ice,
        m.pangu_white, m.pangu_white, m,
        floor_h=f_h, mull_pitch=5.2, fin_depth=0.55, seed=seed,
    )
    # Broad white granite corner piers & crisp horizontal spandrel stone bands (`OLY_02_facade`, `B04-F/R`!)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            scope.box((cx + sx * (0.5 * w_x - 1.1), cy + sy * (0.5 * l_y - 1.1), z_base + 0.5 * body_h), (2.3, 2.3, body_h), m.pangu_white)
    for fl in range(floors + 1):
        zf = z_base + fl * f_h
        scope.box((cx, cy, zf), (w_x + 0.25, l_y + 0.25, 0.72 if not is_dragon_head else 0.48), m.pangu_white)

    # Dragon Head Upper Cantilevered Snout (`Z = 122..183.5 m`) & Giant Rooftop/Podium LED Display Screens (`OLY_02_facade`, `B04-F`!)
    if is_dragon_head:
        scope.box((x1 + 1.85, cy, 152.5), (3.8, l_y - 1.2, 61.5), m.glass_sapphire)
        scope.box((x1 + 3.78, cy, 122.0), (0.45, l_y - 0.8, 0.85), m.pangu_white)
        scope.box((x1 + 0.22, cy, 38.0), (0.32, l_y * 0.60, 22.5), m.steel_dark)
        scope.box((x1 + 0.40, cy, 38.0), (0.08, l_y * 0.57, 21.2), m.led_screen)
        scope.box((cx, y0 - 0.22, 38.0), (w_x * 0.64, 0.32, 22.5), m.steel_dark)
        scope.box((cx, y0 - 0.40, 38.0), (w_x * 0.60, 0.08, 21.2), m.led_screen)
    else:
        # Rooftop recessed dark LED fascia panel directly under the flying-eave attic (`OLY_02_facade` upper-right!)
        scope.box((x1 + 0.42, cy, z_neck + 2.4), (0.34, l_y * 0.28, 3.6), m.steel_dark)

    # Flared Chinese Flying-Eave Crown (`中式飞檐冠顶` over open colonnaded attic gallery!)
    attic_h = 5.4 if is_dragon_head else 3.45
    ovh_max = 5.6 if is_dragon_head else 3.35
    scope.box((cx, cy, z_neck + 0.35), (w_x + 0.9, l_y + 0.9, 0.70), m.pangu_trim)
    z_att0 = z_neck + 0.70
    z_eav0 = z_att0 + attic_h
    scope.box((cx, cy, z_att0 + 0.5 * attic_h), (w_x - 4.6, l_y - 4.6, attic_h), m.void_dark)
    for py in np.linspace(y0 + 1.4, y1 - 1.4, 11):
        for px in (x0 + 0.85, x1 - 0.85):
            scope.box((px, float(py), z_att0 + 0.5 * attic_h), (1.05, 1.05, attic_h), m.pangu_trim)
    for px in np.linspace(x0 + 1.4, x1 - 1.4, 9)[1:-1]:
        for py in (y0 + 0.85, y1 - 0.85):
            scope.box((float(px), py, z_att0 + 0.5 * attic_h), (1.05, 1.05, attic_h), m.pangu_trim)

    tiers = (
        (0.00, 0.65, ovh_max * 0.38, m.pangu_white),
        (0.65, 1.45, ovh_max * 0.72, m.pangu_trim),
        (1.45, 2.35 if is_dragon_head else 1.95, ovh_max, m.alu_bright),
    )
    for dz0, dz1, ovh, tmat in tiers:
        hx0, hy0 = 0.5 * w_x + max(0.3, ovh - 1.1), 0.5 * l_y + max(0.3, ovh - 1.1)
        hx1, hy1 = 0.5 * w_x + ovh, 0.5 * l_y + ovh
        za, zb = z_eav0 + dz0, z_eav0 + dz1
        verts = [
            (cx - hx0, cy - hy0, za), (cx + hx0, cy - hy0, za), (cx + hx0, cy + hy0, za), (cx - hx0, cy + hy0, za),
            (cx - hx1, cy - hy1, zb), (cx + hx1, cy - hy1, zb), (cx + hx1, cy + hy1, zb), (cx - hx1, cy + hy1, zb),
        ]
        scope.mesh(verts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], tmat)

    # Exposed white granite underside flying rafters (`椽子`) visible when looking up in `OLY_02_facade`, `B04-F/R`!
    for ry in np.linspace(y0 - 1.0, y1 + 1.0, 19):
        scope.beam((x1 - 0.4, float(ry), z_eav0 + 0.08), (x1 + ovh_max * 0.92, float(ry), z_eav0 + 1.55), 0.26, 0.24, m.pangu_trim)


def build_node_3_pangu_seven_star_plaza(ir: Any, m: SimpleNamespace) -> None:
    pg = ir.batch("node_3_pangu_seven_star_plaza", category="core")

    # Full 517m OSM footprint `w207443748`: E in [-6534.3..-6465.1], N in [8580.5..9097.8]
    col_x0, col_x1 = -6528.0, -6465.2
    col_y0, col_y1 = 8580.5, 9097.5
    col_cy, col_ly = 0.5 * (col_y0 + col_y1), col_y1 - col_y0

    # West Granite Forecourt Promenade (`E in [-6540..-6458]`, Z = 0.15 m) & Stylobate Steps
    pg.box((-6499.0, col_cy, 0.075), (82.0, col_ly + 16.0, 0.15), m.granite_light)
    for st_i, (sx, sw, sh) in enumerate(((-6466.4, 2.6, 0.42), (-6464.8, 0.55, 0.28), (-6464.3, 0.55, 0.14))):
        pg.box((sx, col_cy, 0.15 + 0.5 * sh), (sw, col_ly, sh), m.pangu_white)

    # Recessed podium volume + sculpted white granite entablature cornice (`Z = 16.2..17.6 m`)
    pg.box((-6498.5, col_cy, 8.6), (61.0, col_ly - 1.2, 16.8), m.void_dark)
    pg.box((-6496.5, col_cy, 16.65), (63.0, col_ly + 0.5, 0.85), m.pangu_white)
    pg.box((-6496.2, col_cy, 17.28), (63.6, col_ly + 1.0, 0.46), m.pangu_trim)
    pg.box((-6496.0, col_cy, 17.60), (64.0, col_ly + 1.3, 0.22), m.pangu_trim)

    # Iconic 66-Column Monumental White Granite Colonnade Arcade (`65` bays across 517m, pitch = 7.95m!)
    n_bays = 65
    bay_pitch = col_ly / n_bays
    pier_x, pier_dx, pier_wy = -6465.9, 1.95, 1.72
    portico_bays = {8, 9, 55, 56}  # Dragon Head south portico & 7-Star Hotel north portico (`OLY_02_axis` left!)

    for idx in range(n_bays + 1):
        if idx in (9, 56):
            continue
        py = col_y0 + idx * bay_pitch
        pg.box((pier_x, py, 0.15 + 0.50), (pier_dx + 0.18, pier_wy + 0.18, 1.00), m.granite_light)
        pg.box((pier_x, py, 0.15 + 8.10), (pier_dx, pier_wy, 15.20), m.pangu_white)
        pg.box((pier_x + 0.52 * pier_dx, py, 0.15 + 8.10), (0.24, pier_wy * 0.66, 15.00), m.pangu_trim)
        pg.box((pier_x, py, 15.98), (pier_dx + 0.24, pier_wy + 0.24, 0.58), m.pangu_trim)

    east_gl = pg.child((-6467.1, 0.0, 0.0), 0.5 * pi)
    for idx in range(n_bays):
        by0 = col_y0 + idx * bay_pitch + 0.5 * pier_wy
        by1 = col_y0 + (idx + 1) * bay_pitch - 0.5 * pier_wy
        bym, bw = 0.5 * (by0 + by1), by1 - by0
        if idx in portico_bays:
            if idx in (8, 55):
                pym = col_y0 + (idx + 1) * bay_pitch
                pg.box((-6473.0, pym, 10.4), (12.5, 2.0 * bay_pitch, 0.35), m.lobby_warm)
                _pane(east_gl, pym, -1.1, 10.8, 2.0 * bay_pitch - pier_wy, 5.3, m.glass_ice)
            continue
        # Deep violet-burgundy reflective glass + daytime interior backing + 3D white steel diagonal diamond lattice!
        pg.box((-6468.2, bym, 8.3), (0.4, bw, 15.4), m.blinds[idx % len(m.blinds)])
        _pane(east_gl, bym, 0.0, 0.55, bw, 15.55, m.glass_violet)
        _diamond_trellis_bay(pg, -6466.92, by0, by1, 0.55, 16.10, nx=5, nz=11, mat=m.white_steel)

    # 5-Tower Dragon Sequence (triangulated across `OLY_02_facade`, `OLY_02_axis`, `B04-F`, `B04-R`, `BEV_03`!):
    # 1) South 192m "Dragon Head" Main Office Skyscraper (`N in [8581.5..8668.0]`)
    _pangu_tower(pg, m, -6532.0, -6472.0, 8581.5, 8668.0, z_base=17.6, z_neck=183.5, is_dragon_head=True, seed=301)
    # 2) Three Luxury Residential Apartment Towers (preserving exact `N in [8890..8906]` sky canyon in `OLY_02_facade`!)
    _pangu_tower(pg, m, -6526.0, -6476.0, 8746.0, 8810.0, z_base=17.6, z_neck=82.5, seed=302)
    _pangu_tower(pg, m, -6526.0, -6476.0, 8826.0, 8890.0, z_base=17.6, z_neck=85.0, seed=303)
    _pangu_tower(pg, m, -6526.0, -6476.0, 8906.0, 8970.0, z_base=17.6, z_neck=85.0, seed=304)
    # 3) North "Dragon Tail" 7-Star Luxury Hotel Tower (`N in [8992.0..9092.0]`, visible in `OLY_02_axis` left & `B04-R`!)
    _pangu_tower(pg, m, -6528.0, -6474.0, 8992.0, 9092.0, z_base=17.6, z_neck=80.5, seed=305)

    # Perimeter granite bollards along Pangu East Forecourt (`OLY_02_facade`, `B04-F/R`!)
    for by_pg in range(8586, 9094, 8):
        pg.box((-6463.4, float(by_pg), 0.50), (0.34, 0.34, 0.70), m.granite_light)

    # North 4th Ring Beichen West Bridge (`北辰西桥`) Concrete Overpass closing southern vista of `B04-F`!
    pg.box((-6445.5, 8485.0, 6.25), (68.0, 18.0, 1.35), m.viaduct_conc)
    pg.box((-6445.5, 8494.1, 7.35), (68.0, 0.42, 0.88), m.pangu_white)
    for px_ov in (-6466.0, -6445.5, -6425.0):
        pg.cylinder((px_ov, 8485.0, 0.0), (px_ov, 8485.0, 5.60), 0.72, m.viaduct_web, segments=12)


# ============================================================================
# NODE 4: LINGLONG TOWER (`玲珑塔`), CNCC (`国家会议中心`), ARCHAEOLOGICAL MUSEUM & OLYMPIC TOWER
# ============================================================================

def _pagoda_tent(scope: Any, m: SimpleNamespace, cx: float, cy: float, z_base: float = 0.15, size: float = 5.0) -> None:
    hs = 0.5 * size
    z_eave, z_waist, z_peak = z_base + 2.4, z_base + 3.45, z_base + 4.75
    scope.box((cx, cy, z_base + 1.15), (size - 0.5, size - 0.5, 2.3), m.void_dark)
    scope.box((cx, cy, z_eave - 0.22), (size + 0.06, size + 0.06, 0.44), m.white_steel)
    hw_e, hw_w = hs + 0.1, hs * 0.42
    verts = [
        (cx - hw_e, cy - hw_e, z_eave), (cx + hw_e, cy - hw_e, z_eave), (cx + hw_e, cy + hw_e, z_eave), (cx - hw_e, cy + hw_e, z_eave),
        (cx - hw_w, cy - hw_w, z_waist), (cx + hw_w, cy - hw_w, z_waist), (cx + hw_w, cy + hw_w, z_waist), (cx - hw_w, cy + hw_w, z_waist),
        (cx, cy, z_peak),
    ]
    faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)]
    scope.mesh(verts, faces, m.white_steel, smooth=True)


def build_node_4_linglong_cncc_and_olympic_axis(ir: Any, m: SimpleNamespace) -> None:
    ax = ir.batch("node_4_linglong_cncc_history_olympic_tower", category="core")

    # 1. 132m Olympic Multifunctional Studio Tower (`奥林匹克多功能演播塔·玲珑塔`, OSM `w161460527` at (-5872.0, 9488.0))
    cx, cy = -5872.0, 9488.0
    r_circum = 13.0
    phis = (5.0 * pi / 12.0, -11.0 * pi / 12.0, -0.25 * pi)

    def tri_pts(rad: float) -> List[Tuple[float, float]]:
        return [(cx + rad * cos(ph), cy + rad * sin(ph)) for ph in phis]

    # Base sloped-roof broadcast pavilion (`Z = 0.15..8.4 m`) + 5 white pagoda event tents (`OLY_01_axis`, `B05-F/R`!)
    ax.box((cx - 1.0, cy + 1.0, 0.35), (40.0, 32.0, 0.45), m.granite_light)
    ax.box((cx - 1.0, cy + 1.0, 2.55), (32.5, 24.5, 4.40), m.glass_cyan)
    p_out = [(cx - 20.0, cy - 15.0, 4.6), (cx + 18.0, cy - 15.0, 4.6), (cx + 18.0, cy + 17.0, 4.6), (cx - 20.0, cy + 17.0, 4.6)]
    p_top = [(cx - 9.0, cy - 7.5, 8.4), (cx + 7.5, cy - 7.5, 8.4), (cx + 7.5, cy + 8.5, 8.4), (cx - 9.0, cy + 8.5, 8.4)]
    ax.mesh(p_out + p_top, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m.alu_silver)
    for tx in range(5):
        _pagoda_tent(ax, m, cx + 1.0 + tx * 5.4, cy - 19.5, size=5.0)

    ax.cylinder((cx + 1.8, cy - 1.8, 0.15), (cx + 1.8, cy - 1.8, 120.0), 1.45, m.steel_dark, segments=12)

    # 3 Open-Web Steel Ladder-Truss Corner Mega-Columns (`Z = 0.15..124.5 m`)
    z_col_top = 124.5
    rung_step = 2.45
    n_rungs = int((z_col_top - 0.15) // rung_step)
    for ph in phis:
        chords = [
            (cx + (r_circum + 0.55) * cos(ph), cy + (r_circum + 0.55) * sin(ph)),
            (cx + (r_circum - 1.15) * cos(ph - 0.09), cy + (r_circum - 1.15) * sin(ph - 0.09)),
            (cx + (r_circum - 1.15) * cos(ph + 0.09), cy + (r_circum - 1.15) * sin(ph + 0.09)),
        ]
        for chx, chy in chords:
            ax.cylinder((chx, chy, 0.15), (chx, chy, z_col_top), 0.24, m.white_steel, segments=8)
        for r_i in range(1, n_rungs + 1):
            zr = 0.15 + r_i * rung_step
            zp = zr - rung_step
            for ai in range(3):
                bi = (ai + 1) % 3
                ax.beam((chords[ai][0], chords[ai][1], zr), (chords[bi][0], chords[bi][1], zr), 0.18, 0.20, m.white_steel)
                if r_i % 2 == ai % 2:
                    ax.beam((chords[ai][0], chords[ai][1], zp), (chords[bi][0], chords[bi][1], zr), 0.10, 0.10, m.alu_silver)
                else:
                    ax.beam((chords[bi][0], chords[bi][1], zp), (chords[ai][0], chords[ai][1], zr), 0.10, 0.10, m.alu_silver)

    # 7 Stacked Triangular Faceted Glass-Prism Broadcast Pods (`Z = 12.0 .. 94.0 m`)
    pts_in, pts_out, pts_slab = tri_pts(3.9), tri_pts(11.8), tri_pts(11.1)
    for k in range(7):
        zb = 12.0 + k * 11.8
        z_flr, z_eav, z_cap = zb + 2.7, zb + 8.1, zb + 10.0
        v_sof = [(x, y, zb) for x, y in pts_in] + [(x, y, z_flr) for x, y in pts_out]
        ax.mesh(v_sof, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (2, 1, 0)], m.alu_mid)
        for z_sl in (z_flr + 0.15, 0.5 * (z_flr + z_eav), z_eav - 0.15):
            ax.prism(pts_slab, z_sl - 0.14, z_sl + 0.14, m.floor_slab)
        for i in range(3):
            x_a, y_a = pts_out[i]
            x_b, y_b = pts_out[(i + 1) % 3]
            sl = hypot(x_b - x_a, y_b - y_a)
            fs = ax.child((x_a, y_a, 0.0), math.atan2(y_b - y_a, x_b - x_a))
            _pane(fs, 0.5 * sl, 0.0, z_flr + 0.15, sl - 0.25, z_eav - z_flr - 0.30, m.glass_cyan if k % 2 == 0 else m.glass_ice)
            for m_i in range(1, 9):
                fs.box((m_i * (sl / 9.0), -0.05, 0.5 * (z_flr + z_eav)), (0.08, 0.13, z_eav - z_flr), m.alu_bright)
        v_cap = [(x, y, z_eav) for x, y in pts_out] + [(x, y, z_cap) for x, y in pts_in]
        ax.mesh(v_cap, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 5)], m.alu_silver)

    # Top open white triangular space-frame crown & 132m antenna spire (`B05-F` & `B05-R`!)
    pts_cr = tri_pts(r_circum + 0.45)
    for zc in (114.0, 124.2):
        for i in range(3):
            ax.beam((pts_cr[i][0], pts_cr[i][1], zc), (pts_cr[(i + 1) % 3][0], pts_cr[(i + 1) % 3][1], zc), 0.55, 0.65, m.white_steel)
            if zc > 120.0:
                ax.beam((pts_cr[i][0], pts_cr[i][1], 114.0), (pts_cr[(i + 1) % 3][0], pts_cr[(i + 1) % 3][1], 124.2), 0.25, 0.25, m.white_steel)
    ax.cylinder((cx, cy, 98.0), (cx, cy, 132.0), 0.52, m.white_steel, segments=10, r2=0.12)

    # West Promenade Outdoor Giant Black-Framed LED Screen (`B05-R` right midground!) & North-East Cultural Pavilion (`OLY_01_axis` & `B05-R` left!)
    ax.box((-5949.0, 9522.0, 5.8), (1.2, 16.5, 8.6), m.steel_dark, local_yaw=radians(-18.0))
    ax.box((-5948.3, 9522.0, 5.8), (0.15, 15.4, 7.6), m.void_dark, local_yaw=radians(-18.0))
    # Classical Colonnaded Cultural Annex on North Side of Stadium North Rd (`E in [-5855..-5775], N in [9592..9642]`, framing left of `OLY_01_axis` & `B05-R`!)
    ca_x0, ca_x1, ca_y0, ca_y1 = -5854.0, -5776.0, 9594.0, 9644.0
    ca_cx, ca_cy, ca_w, ca_l = 0.5 * (ca_x0 + ca_x1), 0.5 * (ca_y0 + ca_y1), ca_x1 - ca_x0, ca_y1 - ca_y0
    _extrude_curtain_polygon_tower(ax, sbox(ca_x0 + 3.0, ca_y0 + 3.0, ca_x1 - 3.0, ca_y1 - 3.0), 0.15, 21.5, m.glass_slate, m.cncc_champagne, m.cncc_champagne, m, floor_h=4.6, seed=419)
    for px_ca in np.linspace(ca_x0 + 3.5, ca_x1 - 3.5, 15):
        ax.box((float(px_ca), ca_y0 + 1.4, 10.8), (1.45, 1.85, 21.2), m.cncc_champagne)
    ca_roof = [
        (ca_x0 - 1.5, ca_y0 - 1.5, 21.5), (ca_x1 + 1.5, ca_y0 - 1.5, 21.5), (ca_x1 + 1.5, ca_y1 + 1.5, 21.5), (ca_x0 - 1.5, ca_y1 + 1.5, 21.5),
        (ca_x0 - 4.8, ca_y0 - 4.8, 25.4), (ca_x1 + 4.8, ca_y0 - 4.8, 25.4), (ca_x1 + 4.8, ca_y1 + 4.8, 25.4), (ca_x0 - 4.8, ca_y1 + 4.8, 25.4),
    ]
    ax.mesh(ca_roof, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m.classical_roof)

    # 2. China National Convention Center (`国家会议中心`, OSM `w55884004`: E in [-6285.4..-6095.0], N in [9578.2..9984.5], H=38m)
    cn_x0, cn_x1 = -6285.4, -6095.0
    cn_y0, cn_y1 = 9578.2, 9984.5
    cn_cx, cn_cy = 0.5 * (cn_x0 + cn_x1), 0.5 * (cn_y0 + cn_y1)
    cn_w, cn_l = cn_x1 - cn_x0, cn_y1 - cn_y0
    _extrude_curtain_polygon_tower(ax, sbox(cn_x0 + 3.0, cn_y0 + 3.0, cn_x1 - 3.0, cn_y1 - 3.0), 0.15, 32.5, m.glass_sapphire, m.alu_bright, m.cncc_champagne, m, floor_h=5.2, mull_pitch=4.0, seed=412)
    # Rhythmic flared bridge-arch stone colonnade piers along East & South frontages (`B05-F` right & `OLY_02_axis` north!)
    for py in np.linspace(cn_y0 + 4.0, cn_y1 - 4.0, 42):
        ax.box((cn_x1 - 1.2, float(py), 15.0), (1.8, 1.8, 29.5), m.cncc_champagne)
        ax.beam((cn_x1 - 1.0, float(py), 26.0), (cn_x1 + 3.8, float(py), 34.5), 1.6, 1.4, m.cncc_champagne)
    for px in np.linspace(cn_x0 + 4.0, cn_x1 - 4.0, 22):
        ax.box((float(px), cn_y0 + 1.2, 15.0), (1.8, 1.8, 29.5), m.cncc_champagne)
        ax.beam((float(px), cn_y0 + 1.0, 26.0), (float(px), cn_y0 - 3.8, 34.5), 1.6, 1.4, m.cncc_champagne)
    eave_v = [
        (cn_x0 - 1.0, cn_y0 - 1.0, 32.5), (cn_x1 + 1.0, cn_y0 - 1.0, 32.5), (cn_x1 + 1.0, cn_y1 + 1.0, 32.5), (cn_x0 - 1.0, cn_y1 + 1.0, 32.5),
        (cn_x0 - 5.2, cn_y0 - 5.2, 38.2), (cn_x1 + 5.2, cn_y0 - 5.2, 38.2), (cn_x1 + 5.2, cn_y1 + 5.2, 38.2), (cn_x0 - 5.2, cn_y1 + 5.2, 38.2),
    ]
    ax.mesh(eave_v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], m.cncc_champagne)
    # CNCC West Grand Hotel Annex (`w1456985397`)
    _extrude_curtain_polygon_tower(ax, sbox(-6425.0, 9695.0, -6292.0, 9975.0), 0.15, 44.0, m.glass_ice, m.cncc_champagne, m.alu_silver, m, floor_h=4.2, seed=414)

    # 3. Chinese Academy of History / Archaeological Museum (`中国历史研究院·中国考古博物馆`, `w610079824` at [-5563.8..-5358.4, 9608.2..9735.0])
    # Prominently visible on the left of `OLY_01_axis` & `B05-R` looking east along National Stadium North Rd!
    hm_x0, hm_x1, hm_y0, hm_y1 = -5563.8, -5358.4, 9608.2, 9735.0
    hm_cx, hm_cy = 0.5 * (hm_x0 + hm_x1), 0.5 * (hm_y0 + hm_y1)
    hm_w, hm_l = hm_x1 - hm_x0, hm_y1 - hm_y0
    ax.box((hm_cx, hm_cy, 4.5), (hm_w + 10.0, hm_l + 10.0, 8.7), m.cncc_champagne)
    _extrude_curtain_polygon_tower(ax, sbox(hm_x0 + 8.0, hm_y0 + 8.0, hm_x1 - 8.0, hm_y1 - 8.0), 8.8, 34.0, m.glass_slate, m.cncc_champagne, m.cncc_champagne, m, floor_h=5.0, mull_pitch=5.0, seed=418)
    for px in np.linspace(hm_x0 + 6.0, hm_x1 - 6.0, 22):
        for py in (hm_y0 + 4.0, hm_y1 - 4.0):
            ax.box((float(px), py, 21.4), (2.2, 2.4, 25.2), m.cncc_champagne)
    for py in np.linspace(hm_y0 + 6.0, hm_y1 - 6.0, 14):
        for px in (hm_x0 + 4.0, hm_x1 - 4.0):
            ax.box((px, float(py), 21.4), (2.4, 2.2, 25.2), m.cncc_champagne)
    # Monumental double-eave flared classical roof (`Z = 34.0..44.5 m`)
    for z_a, z_b, ov, rmat in ((34.0, 38.5, 8.0, m.classical_roof), (38.8, 44.5, 2.0, m.classical_roof)):
        v_hr = [
            (hm_x0 - ov + 3.0, hm_y0 - ov + 3.0, z_a), (hm_x1 + ov - 3.0, hm_y0 - ov + 3.0, z_a),
            (hm_x1 + ov - 3.0, hm_y1 + ov - 3.0, z_a), (hm_x0 - ov + 3.0, hm_y1 + ov - 3.0, z_a),
            (hm_x0 - ov, hm_y0 - ov, z_b), (hm_x1 + ov, hm_y0 - ov, z_b),
            (hm_x1 + ov, hm_y1 + ov, z_b), (hm_x0 - ov, hm_y1 + ov, z_b),
        ]
        ax.mesh(v_hr, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], rmat)

    # 4. 246.8m Beijing Olympic Tower (`北京奥林匹克塔`, OSM `w962658730` at (-5860.0, 10665.0))
    ot_cx, ot_cy = -5860.0, 10665.0
    towers_5 = [
        (0.0, 0.0, 244.0, 14.5, 3.8),
        (-13.5, -11.0, 212.0, 11.2, 2.6),
        (13.5, -11.0, 204.0, 10.8, 2.6),
        (-12.5, 13.0, 196.0, 10.5, 2.6),
        (12.5, 13.0, 188.0, 10.2, 2.6),
    ]
    ax.cylinder((ot_cx, ot_cy, 0.15), (ot_cx, ot_cy, 6.5), 24.0, m.granite_light, segments=24, r2=20.0)
    for dx_t, dy_t, h_pod, r_pod, r_col in towers_5:
        tx, ty = ot_cx + dx_t, ot_cy + dy_t
        ax.cylinder((tx, ty, 6.0), (tx, ty, h_pod - 8.0), r_col, m.white_steel, segments=14, r2=r_col * 0.85)
        ax.cylinder((tx, ty, h_pod - 9.0), (tx, ty, h_pod - 4.0), r_col * 0.9, m.alu_bright, segments=20, r2=r_pod)
        ax.cylinder((tx, ty, h_pod - 4.0), (tx, ty, h_pod + 2.8), r_pod, m.glass_ice, segments=20)
        ax.cylinder((tx, ty, h_pod + 2.8), (tx, ty, h_pod + 4.8), r_pod * 1.04, m.white_steel, segments=20, r2=r_pod * 0.55)
        if dx_t != 0.0:
            for zb in range(28, int(h_pod) - 18, 26):
                ax.beam((ot_cx, ot_cy, float(zb)), (tx, ty, float(zb + 10)), 0.75, 0.75, m.white_steel)


# ============================================================================
# NODE 5: ANLI RD SYMMETRIC SKY-BLUE BRT CORRIDOR & HUIZHONG BEILI HIGH-RISES
# ============================================================================

def _build_brt_island_platform(scope: Any, m: SimpleNamespace, x_c: float, y0: float, y1: float, label: str) -> None:
    """Authentic Beijing BRT3 low-profile dark slate-blue / silver-grey enclosed glass-and-metal central island shelter."""
    z_deck = 0.36
    ym, span = 0.5 * (y0 + y1), y1 - y0
    pw = 4.60
    hx = 0.5 * pw

    # Raised granite platform deck + yellow platform tactile safety lines (`#dfa828`) + north/south entry ramps
    scope.box((x_c, ym, 0.5 * z_deck), (pw, span, z_deck), m.granite_light)
    for sx_yl in (-hx + 0.34, hx - 0.34):
        scope.box((x_c + sx_yl, ym, z_deck + 0.006), (0.24, span - 1.2, 0.012), m.brt_safety_yellow)
    for y_end, sgn in ((y0, -1.0), (y1, 1.0)):
        scope.beam((x_c, y_end, z_deck * 0.5), (x_c, y_end + sgn * 4.6, 0.04), pw - 0.2, 0.28, m.granite_light)
        for sx in (-hx + 0.15, hx - 0.15):
            scope.beam((x_c + sx, y_end, z_deck + 0.95), (x_c + sx, y_end + sgn * 4.5, 0.95), 0.06, 0.06, m.brt_silver)
            scope.box((x_c + sx, y_end + sgn * 4.5, 0.48), (0.08, 0.08, 0.96), m.brt_blue_dk)

    # Ticket/attendant cabin (`y0 + 13m .. y0 + 23.5m`) + north dispatch booth (`y1 - 8m .. y1 - 2m`)
    cab_y0, cab_y1 = y0 + 13.0, y0 + 23.5
    cab_ym, cab_ly = 0.5 * (cab_y0 + cab_y1), cab_y1 - cab_y0
    scope.box((x_c, cab_ym, z_deck + 1.15), (pw - 0.40, cab_ly, 2.30), m.res_cream)
    scope.box((x_c, cab_ym, z_deck + 2.48), (pw + 0.26, cab_ly + 0.4, 0.44), m.brt_blue)
    scope.box((x_c, cab_ym, z_deck + 2.72), (pw + 0.34, cab_ly + 0.48, 0.08), m.brt_silver)
    scope.text_3d(label, (x_c + hx + 0.15, cab_ym, z_deck + 2.48), 0.28, m.sign_white, local_yaw=0.5 * pi, max_width=cab_ly - 1.0, depth=0.03)
    scope.text_3d(label, (x_c - hx - 0.15, cab_ym, z_deck + 2.48), 0.28, m.sign_white, local_yaw=-0.5 * pi, max_width=cab_ly - 1.0, depth=0.03)
    for ac_y in (cab_ym - 2.1, cab_ym + 2.1):
        scope.box((x_c + 0.85, ac_y, z_deck + 3.00), (0.44, 0.88, 0.54), m.ac_white)

    nb_ym = y1 - 5.0
    scope.box((x_c, nb_ym, z_deck + 1.10), (pw - 0.55, 6.0, 2.20), m.glass_station)
    scope.box((x_c, nb_ym, z_deck + 2.34), (pw + 0.16, 6.4, 0.32), m.brt_blue_dk)

    # Enclosed Glass-and-Metal Screen Walls, Weathered Slate-Blue Equipment Cabinets & Sliding Screen Doors!
    can_y0, can_y1 = cab_y1 + 0.4, y1 - 8.4
    for x_ed in (x_c - hx + 0.13, x_c + hx - 0.13):
        # South entry queue barriers (`y0 + 0.6 .. cab_y0 - 0.3`)
        q_ym, q_sp = 0.5 * (y0 + 0.6 + cab_y0 - 0.3), (cab_y0 - 0.3) - (y0 + 0.6)
        scope.box((x_ed, q_ym, z_deck + 0.56), (0.14, q_sp, 1.08), m.brt_blue)
        scope.box((x_ed, q_ym, z_deck + 1.12), (0.18, q_sp, 0.06), m.brt_silver)
        # Main enclosed platform shelter bay modules (`can_y0 .. can_y1`)
        n_m = max(1, int(round((can_y1 - can_y0) / 4.2)))
        st = (can_y1 - can_y0) / n_m
        for i in range(n_m):
            ya = can_y0 + i * st
            # Slate-blue PSD control cabinet + upper tempered glass windscreen up to canopy soffit (Z = 3.06 m)!
            scope.box((x_ed, ya + 0.62, z_deck + 0.58), (0.24, 1.18, 1.14), m.brt_blue)
            scope.box((x_ed, ya + 0.62, z_deck + 1.92), (0.06, 1.14, 1.50), m.glass_station)
            scope.box((x_ed, ya + 0.04, z_deck + 1.35), (0.16, 0.14, 2.68), m.brt_blue_dk)
            # Paired automatic sliding glass platform screen doors (PSDs) with silver aluminum frames
            for d_off in (1.62, 2.38):
                scope.box((x_ed, ya + d_off, z_deck + 0.32), (0.09, 0.68, 0.60), m.brt_blue_lt)
                scope.box((x_ed, ya + d_off, z_deck + 1.48), (0.05, 0.66, 1.70), m.glass_station)
                scope.box((x_ed, ya + d_off, z_deck + 2.42), (0.14, 0.72, 0.18), m.brt_silver)
            # Fixed glazed windscreen bay
            yr_m, r_sp = ya + 2.82 + 0.5 * (st - 2.82), max(0.35, st - 2.82)
            scope.box((x_ed, yr_m, z_deck + 0.52), (0.14, r_sp, 1.02), m.brt_blue)
            scope.box((x_ed, yr_m, z_deck + 1.88), (0.05, r_sp - 0.06, 1.64), m.glass_station)
            scope.box((x_ed, yr_m, z_deck + 1.05), (0.16, r_sp, 0.06), m.brt_silver)

    # Continuous Low-Profile Cambered Dark Slate-Charcoal & Brushed Silver-Grey Platform Roof Canopy (`Z = 3.08..3.32 m`)
    cym, csp = 0.5 * (can_y0 - 0.4 + can_y1 + 0.4), (can_y1 - can_y0) + 0.8
    scope.box((x_c, cym, 3.12), (pw + 0.68, csp, 0.18), m.brt_blue_dk)
    scope.box((x_c, cym, 3.24), (pw + 0.24, csp - 0.2, 0.12), m.brt_silver)
    scope.box((x_c, cym, 3.01), (0.55, csp - 2.0, 0.04), m.lobby_warm)
    for sx_f in (-hx - 0.35, hx + 0.35):
        scope.box((x_c + sx_f, cym, 3.15), (0.06, csp, 0.20), m.brt_silver)
        scope.box((x_c + sx_f * 1.01, cym, 3.06), (0.05, csp, 0.06), m.brt_blue)
    for py_c in np.linspace(can_y0 + 1.6, can_y1 - 1.6, 12):
        scope.box((x_c, float(py_c), 2.98), (pw + 0.42, 0.18, 0.12), m.brt_blue_dk)


def _curved_balcony_stack(scope: Any, u_c: float, z_base: float, floors: int, f_h: float, width: float, proj_d: float, apron_mat: int, trim_mat: int, door_mat: int, rail_mat: int) -> None:
    pts_arc = [(u_c - 0.5 * width * cos(pi * i / 5.0), -proj_d * sin(pi * i / 5.0)) for i in range(6)]
    for f in range(floors):
        zf = z_base + f * f_h
        _pane(scope, u_c, -0.03, zf + 0.16, width * 0.72, f_h - 0.42, door_mat)
        scope.prism(pts_arc, zf, zf + 0.18, trim_mat)
        for i in range(5):
            ax, ay = pts_arc[i]
            bx, by = pts_arc[i + 1]
            scope.quad((ax, ay, zf + 0.18), (bx, by, zf + 0.18), (bx, by, zf + 1.05), (ax, ay, zf + 1.05), apron_mat)
            scope.beam((ax, ay, zf + 1.20), (bx, by, zf + 1.20), 0.07, 0.07, rail_mat)


def build_node_5_anli_brt_and_huizhong_beili(ir: Any, m: SimpleNamespace) -> None:
    an = ir.batch("node_5_anli_brt_huizhong_beili", category="core")
    ox, oy = -4691.4, 10219.2  # Exact calibrated Anli station local reference

    # 1. Symmetric Pair of Enclosed Sky-Blue BRT Side-Island Platforms (`N in [10188.2..10298.2]`)
    #    West Platform at E = -4699.3 (`B06-F/R`, `YYC_01_axis/facade`), East Platform at E = -4672.4 (`B06-AL-F`!)
    _build_brt_island_platform(an, m, -4699.3, 10188.2, 10298.2, "慧忠北里公共汽车站")
    _build_brt_island_platform(an, m, -4672.4, 10188.2, 10298.2, "慧忠北里公共汽车站")

    # Terracotta-orange dashed BRT exclusive lane markings + 5-Lane Blue Directional Arrow Signs (`YYC_01_axis` & `B06-F`!)
    for x_brt in (-4693.3, -4704.2, -4678.4, -4667.6):
        for yd in np.arange(10095.0, 10405.0, 10.0):
            an.box((x_brt, float(yd) + 2.0, 0.008), (0.18, 4.0, 0.006), m.brt_line_red)
    for sx_sg, sy_sg, syaw in ((-4669.8, 10292.0, 0.0), (-4701.8, 10138.0, pi)):
        sg_b = an.child((sx_sg, sy_sg, 0.15), syaw)
        sg_b.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.8), 0.13, m.alu_silver, segments=8)
        sg_b.box((-2.2, -0.10, 5.15), (3.8, 0.10, 2.10), m.sign_blue)
        sg_b.text_3d("↑ ↑ ↑ ↑ ↱", (-2.2, -0.18, 5.15), 0.68, m.sign_white, max_width=3.4, depth=0.03)

    # South Silver Cantilevered Lane-Direction Sign Gantry at (-4700.2, 10184.4) (`B06-R` left foreground & `B06-D` right!)
    arm = an.child((-4700.2, 10184.4, 0.16), 0.0)
    arm.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.8), 0.18, m.alu_silver, segments=12, r2=0.12)
    arm.box((4.4, 0.16, 6.7), (4.4, 0.12, 2.2), m.alu_silver)
    arm.box((4.4, 0.24, 6.7), (4.3, 0.04, 2.15), m.sign_blue)
    for i in range(8):
        arm.box((2.4 + i * 0.54, 0.08, 6.7), (0.05, 0.08, 2.12), m.steel_dark)
    for z_b in (6.05, 7.35):
        arm.cylinder((0.0, 0.0, z_b), (6.6, 0.0, z_b), 0.08, m.alu_mid, segments=10)

    # Anli Rd Cross-Street Pedestrian Overpass Footbridge at N = 10366 (`BEV_04` & `YYC_01_axis` north vista!)
    fb = an.child((-4685.85, 10366.0, 0.0), 0.0)
    fb.box((0.0, 0.0, 5.85), (52.0, 3.8, 1.05), m.alu_silver)
    fb.box((0.0, 0.0, 8.75), (52.4, 4.2, 0.22), m.brt_blue)
    for xp in (-22.5, -13.4, 13.4, 22.5):
        fb.cylinder((xp, 0.0, 0.15), (xp, 0.0, 5.35), 0.38, m.alu_silver, segments=14)
    for sgn_y in (-1.0, 1.0):
        _pane(fb.child((0.0, sgn_y * 1.82, 0.0), 0.0 if sgn_y < 0 else pi), 0.0, 0.0, 6.40, 50.5, 1.15, m.glass_station)
        for ux in np.linspace(-24.0, 24.0, 13):
            fb.box((float(ux), sgn_y * 1.85, 7.55), (0.14, 0.14, 2.35), m.alu_bright)
    for sx_s in (-24.5, 24.5):
        fb.beam((sx_s, -1.9, 5.8), (sx_s, -14.5, 0.2), 2.6, 0.36, m.alu_silver)

    # 2. West Side 3F Flamed-Grey Granite Commercial Podium (`宝岛眼镜` / `北京银行` / `浦发银行` / `全聚德`, `YYC_01_facade`, `B06-F/R/D`!)
    wp_x0, wp_x1 = ox - 52.0, ox - 28.0  # [-4743.4 .. -4719.4]
    wp_y0, wp_y1 = oy - 38.0, oy + 60.0  # [10181.2 .. 10279.2]
    wp_cx, wp_cy = 0.5 * (wp_x0 + wp_x1), 0.5 * (wp_y0 + wp_y1)
    wp_w, wp_l = wp_x1 - wp_x0, wp_y1 - wp_y0
    an.box((wp_cx, wp_cy, 7.2), (wp_w, wp_l, 14.0), m.granite_mid)
    an.box((wp_cx + 0.2, wp_cy, 13.95), (wp_w + 0.6, wp_l + 0.6, 0.55), m.granite_light)

    east_p = an.child((wp_x1, wp_cy, 0.0), 0.5 * pi)
    _storefront_strip(
        an.child((wp_x1, oy - 12.0, 0.0), 0.5 * pi),
        50.0, 0.15, 4.45,
        [
            ("宝 岛 眼 镜", m.steel_dark, m.sign_gold),
            ("北京银行 BANK OF BEIJING", m.pangu_white, m.sign_red),
            ("浦发银行 SPD BANK", m.sign_navy, m.sign_white),
            ("浦发财富管理", m.sign_navy, m.sign_white),
        ],
        m,
    )
    # 2F-3F white-mullioned olive-green glass bays + granite pilasters (`B06-D` & `YYC_01_facade`!)
    for bi in range(9):
        bu = -43.0 + bi * 10.6
        east_p.box((bu - 5.2, -0.16, 7.1), (1.35, 0.32, 13.8), m.granite_light)
        _pane(east_p, bu, -0.04, 4.85, 8.6, 7.8, m.glass_olive)
        for gk in (-2.15, 0.0, 2.15):
            east_p.box((bu + gk, -0.08, 8.75), (0.10, 0.12, 7.8), m.white_steel)
        for gz in (6.8, 8.8, 10.8):
            east_p.box((bu, -0.08, gz), (8.6, 0.12, 0.10), m.white_steel)

    # Quanjude (`全聚德`) Central Raised Granite Portal, 4m Circular Medallion & 3 Rooftop Flags (`YYC_01_facade`!)
    qj_y = oy + 10.7
    an.box((wp_x1 - 0.8, qj_y, 7.6), (2.4, 9.8, 14.9), m.granite_light)
    an.cylinder((wp_x1 + 0.18, qj_y, 9.2), (wp_x1 + 0.34, qj_y, 9.2), 2.0, m.sign_gold, segments=24)
    an.cylinder((wp_x1 + 0.30, qj_y, 9.2), (wp_x1 + 0.42, qj_y, 9.2), 1.65, m.sign_red, segments=24)
    an.text_3d("全聚德", (wp_x1 + 0.46, qj_y, 9.2), 0.76, m.sign_gold, local_yaw=0.5 * pi, max_width=2.8, depth=0.05)
    for dy_f, fmat, fh in ((-2.3, m.white_steel, 18.8), (0.0, m.sign_red, 19.5), (2.3, m.white_steel, 18.8)):
        an.cylinder((wp_x1 - 0.2, qj_y + dy_f, 14.8), (wp_x1 - 0.2, qj_y + dy_f, fh), 0.05, m.alu_silver, segments=8)
        an.box((wp_x1 - 1.1, qj_y + dy_f + 0.1, fh - 0.75), (1.75, 0.06, 1.2), fmat)

    # North Corner Yellow-Framed Vertical Billboard (`蓝调国际 SPA`, `YYC_01_facade` right!)
    bb_y = oy + 53.5
    an.box((wp_x1 + 0.20, bb_y, 10.2), (0.36, 9.2, 9.4), m.haz_yellow)
    an.box((wp_x1 + 0.32, bb_y, 10.2), (0.20, 8.0, 8.2), m.steel_dark)
    an.text_3d("蓝调国际", (wp_x1 + 0.45, bb_y, 11.4), 1.0, m.sign_gold, local_yaw=0.5 * pi, max_width=7.2, depth=0.05)

    # 3. SW 24F Huizhong Beili 1990s Curved-Sunroom High-Rise (`YYC_01_facade` left & `B06-D`!)
    sw_x0, sw_x1, sw_y0, sw_y1 = ox - 84.0, ox - 46.8, oy - 46.0, oy - 7.0
    sw_cx, sw_cy = 0.5 * (sw_x0 + sw_x1), 0.5 * (sw_y0 + sw_y1)
    sw_w, sw_l, sw_h = sw_x1 - sw_x0, sw_y1 - sw_y0, 82.0
    an.box((sw_cx, sw_cy, 0.15 + 0.5 * sw_h), (sw_w, sw_l, sw_h), m.res_sand)
    an.box((sw_cx, sw_cy, sw_h + 0.4), (sw_w + 0.8, sw_l + 0.8, 0.6), m.res_cream)
    sw_e = an.child((sw_x1, sw_cy, 0.0), 0.5 * pi)
    _curved_balcony_stack(sw_e, 6.0, 14.2, 21, 3.20, 7.6, 1.65, m.glass_teal_st, m.res_cream, m.glass_slate, m.alu_silver)
    rng_an = Random(6101)
    for cu in (-13.0, -7.8, -2.6, 12.4, 16.2):
        for f in range(4, 25):
            zf = 1.5 + f * 3.20
            _pane(sw_e, cu, -0.04, zf, 2.1, 1.62, m.glass_slate)
            if rng_an.random() < 0.58:
                sw_e.box((cu + (1.45 if f % 2 == 0 else -1.45), -0.22, zf + 0.35), (0.80, 0.36, 0.54), m.ac_white)

    # 4. NW 25F Comfort Suites (`凯富全套房酒店`) Curved-Balcony Tower (`YYC_01_facade` right, `B06-R`!)
    nw_x0, nw_x1, nw_y0, nw_y1 = ox - 79.0, ox - 45.5, oy + 25.0, oy + 57.5
    nw_cx, nw_cy = 0.5 * (nw_x0 + nw_x1), 0.5 * (nw_y0 + nw_y1)
    nw_w, nw_l = nw_x1 - nw_x0, nw_y1 - nw_y0
    an.box((nw_cx, nw_cy, 46.5), (nw_w, nw_l, 66.0), m.res_cream)
    an.box((nw_cx, nw_cy, 83.8), (nw_w + 0.5, nw_l + 0.5, 9.2), m.comfort_crown)
    an.cylinder((nw_x1 - 2.6, nw_y1 - 2.6, 79.0), (nw_x1 - 2.6, nw_y1 - 2.6, 89.2), 4.1, m.comfort_crown, segments=18)
    nw_e = an.child((nw_x1, nw_cy, 0.0), 0.5 * pi)
    for bu in (-9.2, -3.6, 12.6):
        _curved_balcony_stack(nw_e, bu, 15.0, 21, 3.06, 3.8, 1.38, m.comfort_crown, m.res_cream, m.glass_slate, m.steel_dark)
    for idx, ch in enumerate("凯富全套房酒店"):
        nw_e.text_3d(ch, (6.2, -0.26, 79.8 - idx * 2.65), 2.0, m.sign_red, max_width=2.3, depth=0.16)
    nw_s = an.child((nw_cx, nw_y0, 0.0), 0.0)
    for bu in (-6.8, 4.2):
        _curved_balcony_stack(nw_s, bu, 15.0, 21, 3.06, 3.8, 1.35, m.comfort_crown, m.res_cream, m.glass_slate, m.steel_dark)

    # 5. East Side: Anli Garden (`安立花园写字楼`, `B06-F` & `B06-AL-F` left!) + Grand Metro Park Hotel / Park Plaza (`YYC_01_axis` right!)
    ag_x0, ag_x1, ag_y0, ag_y1 = -4656.0, -4606.0, 10158.0, 10224.0
    ag_cx, ag_cy = 0.5 * (ag_x0 + ag_x1), 0.5 * (ag_y0 + ag_y1)
    an.box((ag_cx, ag_cy, 23.0), (ag_x1 - ag_x0, ag_y1 - ag_y0, 45.6), m.anli_salmon)
    ag_w = an.child((ag_x0, ag_cy, 0.0), -0.5 * pi)
    for f in range(11):
        for cu in np.linspace(-26.0, 26.0, 9):
            _pane(ag_w, float(cu), -0.06, 2.2 + f * 3.85, 3.6, 2.4, m.glass_slate)
    # South of Anli Garden: dark glass curtain-wall office tower (`天创世缘`, `B06-F` & `B06-AL-F` left skyline!)
    _extrude_curtain_polygon_tower(an, sbox(-4654.0, 10096.0, -4602.0, 10150.0), 0.15, 76.0, m.glass_slate, m.alu_silver, m.steel_dark, m, floor_h=3.9, seed=641)

    # North of Anli Garden (`N in [10228..10365]`): 4F Stone Podium (`金鼎轩`) + 17F Egg-Crate Hotel + 24F Stone-Spine Glass Tower (`YYC_01_axis` right!)
    an.box((-4638.0, 10265.0, 9.2), (34.0, 76.0, 18.1), m.travertine)
    pw_s = an.child((-4655.0, 10265.0, 0.0), -0.5 * pi)
    pw_s.box((-8.0, -0.08, 11.2), (36.0, 0.22, 1.65), m.steel_dark)
    pw_s.text_3d("GRAND METRO PARK HOTEL · 名人国际大酒店", (-8.0, -0.22, 11.2), 0.90, m.sign_gold, max_width=34.0, depth=0.05)
    for idx, ch in enumerate("金鼎轩"):
        pw_s.text_3d(ch, (33.5, -0.08, 11.6 - idx * 2.1), 1.4, m.sign_gold, depth=0.06)

    # 17F Charcoal Egg-Crate Hotel Main Wing (`N in [10246..10310]`, Z = 18..70m)
    an.box((-4628.0, 10278.0, 44.0), (36.0, 62.0, 52.0), m.glass_slate)
    ht_w = an.child((-4646.0, 10278.0, 0.0), -0.5 * pi)
    for j in range(15):
        ht_w.box((-31.0 + j * (62.0 / 14.0), -0.20, 44.0), (0.78, 0.65, 52.0), m.hotel_eggcrate)
    for f in range(15):
        ht_w.box((0.0, -0.18, 18.0 + f * (52.0 / 14.0)), (62.4, 0.58, 0.90), m.hotel_eggcrate)

    # 24F Charcoal Glass Office Tower with Tall Pale-Grey SW Vertical Stone Spine (`N in [10314..10358]`, H = 87m)
    _extrude_curtain_polygon_tower(an, sbox(-4645.0, 10314.0, -4604.0, 10358.0), 0.15, 87.0, m.glass_slate, m.alu_silver, m.steel_dark, m, floor_h=3.65, seed=645)
    an.box((-4639.0, 10315.2, 42.0), (13.2, 3.8, 83.5), m.pangu_white)
    sp_s = an.child((-4639.0, 10313.2, 0.0), 0.0)
    for idx, ch in enumerate("名人国际大酒店"):
        sp_s.text_3d(ch, (0.0, -0.08, 70.0 - idx * 2.9), 1.95, m.steel_dark, depth=0.14)


# ============================================================================
# NODE 6: DATUNLU EAST LINE 5/15 STATION & SKYBRIDGE + BEIYUAN RD LINE 5 VIADUCT & SUNSHINE EXPRESS
# ============================================================================

def _enclosed_skybridge_span(
    scope: Any,
    m: SimpleNamespace,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    width: float,
    z_sof1: float,
    z_roof1: float,
    z_sof2: float,
    z_roof2: float,
    n_bays: int,
) -> None:
    """Lofted enclosed silver-aluminum & green-strip-window transfer skybridge (`B07-F/R/D`, `YYC_02_axis/facade`!)."""
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    span = hypot(dx, dy)
    sc = scope.child((p1[0], p1[1], 0.0), math.atan2(dy, dx))
    hw = 0.5 * width
    band_lo, band_hi = 0.85, 0.75

    v_body = [
        (0.0, -hw, z_sof1), (span, -hw, z_sof2), (span, hw, z_sof2), (0.0, hw, z_sof1),
        (0.0, -hw - 0.14, z_roof1), (span, -hw - 0.14, z_roof2), (span, hw + 0.14, z_roof2), (0.0, hw + 0.14, z_roof1),
    ]
    sc.mesh(v_body[:4], [(3, 2, 1, 0)], m.alu_mid)
    sc.mesh(v_body[4:], [(0, 1, 2, 3)], m.alu_silver)
    sc.beam((0.0, 0.0, z_sof1 + 0.45), (span, 0.0, z_sof2 + 0.45), width - 0.7, 0.50, m.floor_slab)

    for sgn in (-1.0, 1.0):
        yw = sgn * hw
        zlo1, zlo2 = z_sof1 + band_lo, z_sof2 + band_lo
        zhi1, zhi2 = z_roof1 - band_hi, z_roof2 - band_hi
        if sgn < 0:
            sc.quad((0.0, yw, z_sof1), (span, yw, z_sof2), (span, yw, zlo2), (0.0, yw, zlo1), m.alu_silver)
            sc.quad((0.0, yw, zhi1), (span, yw, zhi2), (span, yw - 0.12, z_roof2), (0.0, yw - 0.12, z_roof1), m.alu_silver)
        else:
            sc.quad((span, yw, z_sof2), (0.0, yw, z_sof1), (0.0, yw, zlo1), (span, yw, zlo2), m.alu_silver)
            sc.quad((span, yw, zhi2), (0.0, yw, zhi1), (0.0, yw + 0.12, z_roof1), (span, yw + 0.12, z_roof2), m.alu_silver)
        for b in range(n_bays):
            t0, t1 = b / n_bays, (b + 1) / n_bays
            ua, ub = t0 * span, t1 * span
            za_l, zb_l = zlo1 + t0 * (zlo2 - zlo1), zlo1 + t1 * (zlo2 - zlo1)
            za_h, zb_h = zhi1 + t0 * (zhi2 - zhi1), zhi1 + t1 * (zhi2 - zhi1)
            yg = yw - sgn * 0.04
            if sgn < 0:
                sc.quad((ua, yg, za_l), (ub, yg, zb_l), (ub, yg, zb_h), (ua, yg, za_h), m.glass_teal_st)
            else:
                sc.quad((ub, yg, zb_l), (ua, yg, za_l), (ua, yg, za_h), (ub, yg, zb_h), m.glass_teal_st)
            sc.beam((ua, yw, za_l - 0.05), (ua, yw, za_h + 0.05), 0.13, 0.15, m.alu_bright)
            um, zml, zmh = 0.5 * (ua + ub), 0.5 * (za_l + zb_l), 0.5 * (za_h + zb_h)
            sc.beam((um, yw, zml), (um, yw, zmh), 0.07, 0.09, m.alu_bright)


def _trapezoidal_bay_stack(scope: Any, u_c: float, z_base: float, floors: int, f_h: float, width: float, proj_d: float, sp_mat: int, trim_mat: int, gls_mat: int) -> None:
    hw, hwf = 0.5 * width, 0.39 * width
    pts = [(u_c - hw, 0.0), (u_c - hwf, -proj_d), (u_c + hwf, -proj_d), (u_c + hw, 0.0)]
    for f in range(floors):
        zf = z_base + f * f_h
        sp_h = 0.94
        scope.prism(pts, zf, zf + sp_h - 0.10, sp_mat)
        scope.prism(pts, zf + sp_h - 0.10, zf + sp_h, trim_mat)
        scope.prism(pts, zf + f_h - 0.10, zf + f_h, trim_mat)
        for i in range(3):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            scope.quad((ax, ay, zf + sp_h), (bx, by, zf + sp_h), (bx, by, zf + f_h - 0.10), (ax, ay, zf + f_h - 0.10), gls_mat)
            scope.box((ax, ay - 0.02, zf + sp_h + 0.5 * (f_h - sp_h)), (0.09, 0.09, f_h - sp_h), trim_mat)
        scope.box((u_c, -proj_d - 0.02, zf + sp_h + 0.5 * (f_h - sp_h)), (0.08, 0.08, f_h - sp_h), trim_mat)


def build_node_6_datun_beiyuan_line5_corridor(ir: Any, m: SimpleNamespace) -> None:
    dt = ir.batch("node_6_datun_skybridge_beiyuan_line5", category="core")

    # ------------------------------------------------------------------
    # 6A. DATUNLU EAST METRO LINE 5/15 ELEVATED STATION & TRANSFER SKYBRIDGE (`origin_datun = (-3920.0, 10102.0)`)
    # ------------------------------------------------------------------
    dx0, dy0 = -3920.0, 10102.0
    # Elevated Main Station Concourse (`E in [-3858..-3827], N in [10156..10240], Z = 10.5..18.9 m`)
    st_cx, st_cy, st_w, st_l = dx0 + 77.5, dy0 + 96.0, 31.0, 84.0
    dt.box((st_cx, st_cy, 13.3), (st_w, st_l, 5.65), m.alu_silver)
    for sx, syaw in ((st_cx - 0.5 * st_w, -0.5 * pi), (st_cx + 0.5 * st_w, 0.5 * pi)):
        _pane(dt.child((sx, st_cy, 0.0), syaw), 0.0, -0.06, 11.4, st_l - 4.0, 3.8, m.glass_teal_st)
    for cy_c in range(56, 137, 16):
        for cx_c in (63.8, 91.2):
            dt.cylinder((dx0 + cx_c, dy0 + float(cy_c), 0.15), (dx0 + cx_c, dy0 + float(cy_c), 10.48), 0.42, m.steel_dark, segments=10)
    # Curved silver barrel-vault station roof (`Z = 16.15..18.85 m`)
    v_ar, f_ar = [], []
    for sy_end in (st_cy - 0.5 * st_l - 1.5, st_cy + 0.5 * st_l + 1.5):
        for i in range(11):
            u = -1.0 + 2.0 * (i / 10.0)
            v_ar.append((st_cx + u * (0.5 * st_w + 1.4), sy_end, 16.15 + 2.70 * (1.0 - u * u)))
    for i in range(10):
        f_ar.append((i, i + 1, 11 + i + 1, 11 + i))
    dt.mesh(v_ar, f_ar, m.alu_bright, smooth=True)
    dt.box((dx0 + 42.5, dy0 + 53.5, 13.0), (39.0, 12.5, 5.1), m.alu_silver)

    # 3-Segment Turning Enclosed Glass Transfer Skybridge (`YYC_02_axis/facade`, `B07-F/R/D`!)
    _enclosed_skybridge_span(dt, m, (dx0 + 22.5, dy0 + 45.5), (dx0 + 33.0, dy0 + 44.5), 7.6, 9.85, 15.65, 9.85, 15.65, 4)
    _enclosed_skybridge_span(dt, m, (dx0 + 32.5, dy0 + 44.6), (dx0 + 44.8, dy0 + 24.3), 7.6, 9.85, 15.55, 5.45, 9.85, 7)
    _enclosed_skybridge_span(dt, m, (dx0 + 43.0, dy0 + 24.3), (dx0 + 72.55, dy0 + 24.3), 7.6, 5.45, 9.85, 5.45, 9.85, 8)
    # X-braced steel bents under West horizontal gallery (`YYC_02_axis/facade`!)
    col_xs = (dx0 + 46.0, dx0 + 54.5, dx0 + 63.0, dx0 + 71.0)
    for cx_b in col_xs:
        for cy_b in (dy0 + 21.1, dy0 + 27.5):
            dt.box((cx_b, cy_b, 2.8), (0.58, 0.58, 5.3), m.steel_dark)
        dt.beam((cx_b, dy0 + 21.1, 0.45), (cx_b, dy0 + 27.5, 5.3), 0.32, 0.32, m.steel_dark)
        dt.beam((cx_b, dy0 + 21.1, 5.3), (cx_b, dy0 + 27.5, 0.45), 0.32, 0.32, m.steel_dark)
    for i in range(len(col_xs) - 1):
        for cy_b in (dy0 + 21.1, dy0 + 27.5):
            dt.beam((col_xs[i], cy_b, 0.45), (col_xs[i + 1], cy_b, 5.3), 0.36, 0.36, m.steel_dark)
            dt.beam((col_xs[i], cy_b, 5.3), (col_xs[i + 1], cy_b, 0.45), 0.36, 0.36, m.steel_dark)

    # Under-viaduct throat & Eastward bent transfer skybridge on Hammerhead T-piers (`B07-F`, `B07-R`, `B07-D`!)
    _enclosed_skybridge_span(dt, m, (dx0 + 71.8, dy0 + 24.0), (dx0 + 82.6, dy0 + 20.8), 5.6, 5.15, 7.98, 5.15, 7.98, 3)
    _enclosed_skybridge_span(dt, m, (dx0 + 82.6, dy0 + 20.8), (dx0 + 100.0, dy0 + 17.65), 5.6, 5.15, 7.98, 5.15, 9.48, 6)
    _enclosed_skybridge_span(dt, m, (dx0 + 100.0, dy0 + 17.65), (dx0 + 152.0, dy0 + 17.65), 5.6, 5.15, 9.48, 5.15, 9.48, 16)
    _enclosed_skybridge_span(dt, m, (dx0 + 152.0, dy0 + 17.65), (dx0 + 178.0, dy0 + 17.65), 5.6, 5.15, 9.48, 0.42, 4.75, 8)
    for px_t, py_t in ((dx0 + 96.5, dy0 + 18.28), (dx0 + 121.0, dy0 + 17.65), (dx0 + 147.0, dy0 + 17.65)):
        dt.box((px_t, py_t, 2.05), (1.45, 1.30, 3.8), m.viaduct_conc)
        dt.beam((px_t, py_t - 2.6, 4.85), (px_t, py_t + 2.6, 4.85), 1.85, 0.65, m.viaduct_conc)
        dt.beam((px_t, py_t - 0.7, 3.7), (px_t, py_t - 2.4, 4.7), 1.55, 0.55, m.viaduct_conc)
        dt.beam((px_t, py_t + 0.7, 3.7), (px_t, py_t + 2.4, 4.7), 1.55, 0.55, m.viaduct_conc)

    # Sinopec Red-Canopy Gas Station (`中国石化 SINOPEC`, `w169620648`, visible behind T-piers in `B07-F`!)
    sp = dt.child((dx0 + 132.0, dy0 + 35.0, 0.15), 0.0)
    for gx in (-9.0, 0.0, 9.0):
        sp.box((gx, 0.0, 2.6), (0.58, 0.62, 5.2), m.pangu_white)
        sp.box((gx - 1.4, 0.0, 1.05), (0.75, 0.72, 1.7), m.sign_red)
    sp.box((0.0, 0.0, 5.5), (29.2, 14.2, 0.68), m.sign_red)
    sp.text_3d("中国石化  SINOPEC", (6.0, -7.15, 5.5), 0.42, m.sign_white, max_width=11.0, depth=0.04)

    # NW Police Patrol Booth (`巡逻警务站`), Charcoal Perforated-Metal `QM` Box & Green Hoarding (`YYC_02_facade`, `B07-R`!)
    pb_cx, pb_cy = dx0 + 25.85, dy0 + 23.9
    dt.box((pb_cx, pb_cy, 2.0), (14.7, 5.8, 3.7), m.pangu_white)
    dt.box((pb_cx, pb_cy - 2.95, 3.4), (14.9, 0.22, 0.68), m.sign_navy)
    dt.text_3d("巡逻警务站", (pb_cx + 1.0, pb_cy - 3.10, 3.4), 0.44, m.sign_white, max_width=8.2, depth=0.04)
    _pane(dt.child((pb_cx, pb_cy - 2.91, 0.0), 0.0), 0.0, 0.0, 0.45, 12.6, 2.45, m.glass_shop)

    qm_cx, qm_cy = dx0 + 7.75, dy0 + 35.35
    dt.box((qm_cx, qm_cy, 7.5), (18.5, 22.3, 14.7), m.qm_charcoal)
    qm_s = dt.child((qm_cx, dy0 + 24.2, 0.0), 0.0)
    _pane(qm_s, 2.1, 0.25, 0.25, 7.4, 3.55, m.glass_shop)
    qm_s.text_3d("QM", (5.9, -0.18, 12.25), 2.35, m.sign_red, max_width=5.6, depth=0.24)
    for j in range(13):
        qm_s.box((-9.2 + j * (18.4 / 12.0), -0.08, 7.5), (0.10, 0.16, 14.6), m.steel_dark)

    # Green Construction Hoarding + 16F Olive-Netted Scaffold Building (`YYC_02_facade` far-left!)
    dt.box((dx0 - 33.4, dy0 + 21.6, 1.85), (61.2, 0.24, 2.8), m.hoard_green)
    dt.box((dx0 - 33.4, dy0 + 21.48, 0.42), (61.2, 0.26, 0.52), m.haz_yellow)
    dt.box((dx0 - 36.0, dy0 + 42.0, 27.1), (40.0, 32.0, 53.8), m.scaff_olive)

    # ------------------------------------------------------------------
    # 6B. BEIYUAN RD METRO LINE 5 CONCRETE VIADUCT, SOUND BARRIER & SUNSHINE EXPRESS (`origin_by = (-3875.3, 9715.3)`)
    # ------------------------------------------------------------------
    bx0, by0 = -3875.3, 9715.3
    # Detailed Line 5 Viaduct Span across Beiyuan (`N in [9570..10315]`, smoothly transitioning E=-3863.7 -> E=-3842.5 at Datun!)
    def _l5_x(ny: float) -> float:
        if ny <= 9845.0:
            return -3863.70
        if ny >= 10045.0:
            return -3842.50
        u = (ny - 9845.0) / 200.0
        return -3863.70 + 21.20 * (u * u * (3.0 - 2.0 * u))

    n_l5 = 26
    ys_l5 = np.linspace(9570.0, 10315.0, n_l5 + 1)
    for i in range(n_l5):
        ya, yb = float(ys_l5[i]), float(ys_l5[i + 1])
        xa, xb = _l5_x(ya), _l5_x(yb)
        xm, ym = 0.5 * (xa + xb), 0.5 * (ya + yb)
        yaw_v = math.atan2(xb - xa, yb - ya)
        # Trapezoidal box girder (`Z = 8.25..10.38 m`)
        dt.beam((xa, ya, 8.55), (xb, yb, 8.55), 5.6, 0.60, m.viaduct_soffit)
        dt.beam((xa, ya, 9.35), (xb, yb, 9.35), 7.8, 1.15, m.viaduct_web)
        dt.beam((xa, ya, 10.15), (xb, yb, 10.15), 9.8, 0.45, m.viaduct_conc)
        # Glazed White Acoustic Sound Barrier (`Z = 10.38..13.05 m`), switching to Open Steel Railing over Datun Rd [10076..10154]!
        if 10076.0 <= ym < 10154.0:
            for sgn_s in (-4.75, 4.75):
                dt.beam((xa + sgn_s, ya, 10.52), (xb + sgn_s, yb, 10.52), 0.18, 0.30, m.viaduct_conc)
                dt.beam((xa + sgn_s, ya, 11.45), (xb + sgn_s, yb, 11.45), 0.06, 0.06, m.steel_dark)
                dt.beam((xa + sgn_s, ya, 10.98), (xb + sgn_s, yb, 10.98), 0.04, 0.04, m.alu_mid)
                for pk_t in np.linspace(0.0, 1.0, 8):
                    px_r = xa + (xb - xa) * float(pk_t) + sgn_s
                    py_r = ya + (yb - ya) * float(pk_t)
                    dt.box((px_r, py_r, 11.05), (0.05, 0.05, 0.85), m.steel_dark)
        elif not (10154.0 <= ym <= 10242.0):
            for sgn_s in (-4.75, 4.75):
                dt.beam((xa + sgn_s, ya, 10.76), (xb + sgn_s, yb, 10.76), 0.14, 0.78, m.barrier_white)
                dt.beam((xa + sgn_s, ya, 11.70), (xb + sgn_s, yb, 11.70), 0.06, 1.05, m.glass_station)
                dt.beam((xa + sgn_s, ya, 12.62), (xb + sgn_s, yb, 12.62), 0.16, 0.75, m.barrier_white)
        # Chamfered Y/hammerhead central concrete piers (skipping Datun Rd carriageway [10087..10118]!)
        if i > 0 and not (10088.0 <= ya <= 10117.0):
            dt.box((xa, ya, 3.65), (2.25, 2.50, 7.0), m.viaduct_conc, local_yaw=-yaw_v)
            dt.box((xa, ya, 7.65), (4.20, 2.75, 1.15), m.viaduct_conc, local_yaw=-yaw_v)
            dt.box((xa, ya, 0.65), (2.32, 2.56, 0.75), m.haz_yellow, local_yaw=-yaw_v)
            dt.cylinder((xa + 1.08, ya + 1.10, 0.15), (xa + 1.08, ya + 1.10, 8.2), 0.07, m.alu_mid, segments=8)

    # West Side: Sunshine Express (`阳光新干线`, shifted +12.4m north per streetview calibration!)
    wy_off = by0 + 12.4
    for blk_i, (x0_l, x1_l, y0_l, y1_l, up_fl) in enumerate((
        (-48.0, -25.9, 4.0, 74.0, 16),
        (-50.0, -26.2, 78.5, 144.0, 17),
        (-49.0, -26.0, 148.5, 210.0, 16),
    )):
        gx0, gx1, gy0, gy1 = bx0 + x0_l, bx0 + x1_l, wy_off + y0_l, wy_off + y1_l
        gcx, gcy = 0.5 * (gx0 + gx1), 0.5 * (gy0 + gy1)
        gw, gl = gx1 - gx0, gy1 - gy0
        z_pod = 6.65
        fh = 3.34
        up_h = up_fl * fh
        # 1-2F Dark Charcoal Stone Retail Base + Storefronts
        dt.box((gcx + 0.24, gcy, 0.5 * z_pod), (gw + 0.48, gl, z_pod - 0.15), m.granite_dark)
        dt.box((gcx + 0.24, gcy, z_pod - 0.12), (gw + 0.75, gl + 0.3, 0.28), m.granite_light)
        _storefront_strip(
            dt.child((gx1 + 0.48, gcy + (4.5 if blk_i == 0 else 0.0), 0.0), 0.5 * pi),
            gl - (11.0 if blk_i == 0 else 3.0), 0.15, 4.15,
            [("链家地产", m.sign_green, m.sign_white), ("阳光便利超市", m.sign_blue, m.sign_white),
             ("口腔诊所", m.steel_dark, m.sign_white), ("兰州牛肉拉面", m.sign_red, m.sign_gold),
             ("阳光大药房", m.sign_green, m.sign_white), ("鲜果烘焙坊", m.sign_blue, m.sign_white)],
            m,
        )
        # Upper 16-17F Cool-Grey & Apricot-Ochre Slab + 7 Projecting 3D Trapezoidal Bay-Window Stacks!
        dt.box((gcx, gcy, z_pod + 0.5 * up_h), (gw, gl, up_h), m.by_grey)
        dt.box((gcx, gcy, z_pod + up_h + 0.25), (gw + 0.7, gl + 0.7, 0.50), m.pangu_white)
        e_up = dt.child((gx1, gcy, 0.0), 0.5 * pi)
        n_st = 7
        st_p = (gl - 10.0) / n_st
        for k in range(n_st):
            uc = -0.5 * (gl - 10.0) + (k + 0.5) * st_p + (2.8 if blk_i == 0 else 0.0)
            ochre = k in (1, 4, 5)
            if ochre:
                e_up.box((uc, -0.06, z_pod + 0.5 * up_h), (4.4, 0.12, up_h), m.by_ochre)
            _trapezoidal_bay_stack(e_up, uc, z_pod, up_fl, fh, 3.65, 0.88, m.by_ochre if ochre else m.pangu_white, m.pangu_white, m.glass_ice)
            if k < n_st - 1:
                for fl_k in range(0, up_fl, 2):
                    e_up.box((uc + 0.5 * st_p, -0.20, z_pod + 1.2 + fl_k * fh), (0.78, 0.35, 0.52), m.ac_white)

        # Block 1 Sunlit 6-Facet Rounded SE Corner Glass Drum (`TYG_01_facade` & `B08-D`!)
        if blk_i == 0:
            dr_cx, dr_cy, dr_r = gx1 - 2.0, gy0 + 1.9, 3.0
            arc_d = [(dr_cx + dr_r * cos(-0.55 * pi + 0.82 * pi * i / 6.0), dr_cy + dr_r * sin(-0.55 * pi + 0.82 * pi * i / 6.0)) for i in range(7)]
            d_poly = [(dr_cx, dr_cy)] + arc_d
            for fl_d in range(up_fl):
                zf = z_pod + fl_d * fh
                dt.prism(d_poly, zf, zf + 0.92, m.pangu_white)
                for i in range(6):
                    dt.quad((arc_d[i][0], arc_d[i][1], zf + 0.92), (arc_d[i + 1][0], arc_d[i + 1][1], zf + 0.92),
                            (arc_d[i + 1][0], arc_d[i + 1][1], zf + fh - 0.08), (arc_d[i][0], arc_d[i][1], zf + fh - 0.08), m.glass_cyan)

    # White Transition Connector Wall + 2-3F Terracotta-Brown Brick Clinic & Gym Corner Pavilion (`TYG_01_facade`, `B08-F/R/D`!)
    dt.box((bx0 - 35.5, wy_off + 0.75, 3.9), (13.0, 6.5, 7.5), m.pangu_white)
    # 3F Brown-Brick Gym Corner Tower (`游龙阳光 游泳健身会所`)
    dt.box((bx0 - 30.8, wy_off - 4.35, 6.25), (10.4, 3.7, 12.25), m.clinic_brick)
    dt.box((bx0 - 40.5, wy_off - 9.3, 5.2), (27.0, 6.2, 10.1), m.clinic_brick)
    gym_s = dt.child((bx0 - 27.0, wy_off - 9.3, 0.0), 0.5 * pi)
    _pane(gym_s, 0.0, 0.15, 0.25, 5.4, 2.5, m.glass_shop)
    gym_s.box((0.0, -0.12, 3.85), (5.8, 0.22, 2.55), m.haz_black)
    gym_s.text_3d("游龙阳光 游泳健身会所", (0.0, -0.26, 4.35), 0.54, m.sign_yellow, max_width=5.2, depth=0.05)
    gym_s.text_3d("活动进行中", (0.0, -0.26, 3.28), 0.64, m.sign_red, max_width=5.0, depth=0.05)

    # Left Clinic Wing (`美中宜和`) with 15 Vertical White Concrete Sun-Shading Fins (`TYG_01_facade` far-left!)
    cl_cy = wy_off - 29.2
    dt.box((bx0 - 40.0, cl_cy, 4.95), (27.8, 33.6, 9.65), m.clinic_brick)
    cl_e = dt.child((bx0 - 26.1, cl_cy, 0.0), 0.5 * pi)
    _pane(cl_e, 0.0, -0.04, 3.75, 28.5, 5.5, m.glass_cyan)
    cl_e.text_3d("美中宜和", (6.5, -0.18, 3.55), 0.85, m.sign_blue, max_width=8.5, depth=0.06)
    for k in range(15):
        dt.box((bx0 - 25.7, wy_off - 38.5 + k * 1.8, 6.5), (0.86, 0.20, 5.55), m.pangu_white)
    # Rear 22F Residential Slab peeking behind Clinic (`TYG_01_facade` upper-left!)
    dt.box((bx0 - 85.0, wy_off - 31.0, 35.8), (38.0, 46.0, 71.3), m.res_cream)
    rr_e = dt.child((bx0 - 66.0, wy_off - 31.0, 0.0), 0.5 * pi)
    for f in range(2, 22):
        for cu in np.linspace(-18.0, 18.0, 7):
            _pane(rr_e, float(cu), -0.06, f * 3.2, 3.2, 1.85, m.glass_slate)


def build_all_olympic_landmarks(ir: Any) -> Dict[str, int]:
    m = make_olympic_landmark_palette(ir)
    osm_polys = _load_osm_polygons(["w207890264", "w55883993", "w55884004"])

    build_node_1_birds_nest_and_east_plaza(ir, m)
    build_node_2_water_cube_and_indoor_stadium(ir, m, osm_polys)
    build_node_3_pangu_seven_star_plaza(ir, m)
    build_node_4_linglong_cncc_and_olympic_axis(ir, m)
    build_node_5_anli_brt_and_huizhong_beili(ir, m)
    build_node_6_datun_beiyuan_line5_corridor(ir, m)

    lm_faces = sum(buf.num_faces for buf in ir.buffers)
    return {"landmark_batches": len(ir.buffers), "landmark_faces": lm_faces, "osm_hero_loaded": len(osm_polys)}
