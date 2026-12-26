"""
Clean-Room Beijing 5th-Ring Road (`五环路 98.6 km 全闭合`, `1,080 km²`) Landmark Districts,
3D Western Hills (`西山山脉`) & Olympic Forest Park (`奥森仰山`) Topography,
and 5th-Ring Multi-Level Interchange Flyovers (`beijing_fifth_ring_districts.py` v6.0).

Anchored in the unified Guomao ENU frame (`ORIGIN_WGS84 = 39.9105°N, 116.4565°E`, `1 unit = 1.0 m`):
  1. West 5th Ring Ext · Shijingshan Shougang Park (`石景山首钢园`, `sv_31`, `sv_32`, `sv_32b` 1:1):
       - No. 3 Blast Furnace (`三号高炉` + 3 dark-iron hot-blast stoves + downcomer gas ducts +
         pale sky-blue high-level Warren-truss conveyor bridge + faceted charcoal concrete Xiuchi Museum + `秀池`)
       - Big Air Shougang (`首钢滑雪大跳台“雪飞天”`: sculpted concrete Y-piers, exposed steel space-frame belly,
         iridescent emerald-gold-orange Flying Ribbon fascia, blue-red stadium stands & `群明湖` plaza)
       - Four `70 m` Cast-in-Place Hyperbolic Concrete Cooling Towers (`四座巨型双曲冷却塔`) + Shangri-La glass hall
       - New Shougang Bridge (`新首钢大桥` twin inclined white curved steel arches spanning `永定河`)
  2. NW 5th Ring · Summer Palace & Western Hills (`颐和园与西山山脉`, `sv_33` 1:1):
       - 3D Forested Longevity Hill (`万寿山`), battered stone terrace, `排云殿` & `41 m` octagonal triple-eave
         golden-yellow glazed-tile Tower of Buddhist Incense (`佛香阁`) + `智慧海`
       - Kunming Lake East Causeway granite promenade (`昆明湖东堤` yellow safety line, whitewashed willows, green bench)
       - `150 m` White-Marble Seventeen-Arch Bridge (`十七孔桥`), `廓如亭` & Nanhu Island (`南湖岛`)
       - 3D Western Hills (`西山/香山/玉泉山玉峰塔`) mountain range backdrop (`X = -28.5..-18.2 km`)
  3. North 5th Ring · Olympic Forest Park (`奥林匹克森林公园`: `仰山` 3D hill + `奥海` promenade)
  4. NE 5th Ring · Dashanzi 798 Art District (`798艺术区`, `sv_34` 1:1):
       - 5-bay East-German Bauhaus asymmetrical parabolic sawtooth red-brick factory halls with north-light
         clerestory skylights, gable bullseye portholes, black-steel industrial grid windows, crimson café parasols,
         contemporary orange-red geometric sculpture, `46 m` red-brick smokestack chimney & red gantry crane
  5. SE 5th Ring · Yizhuang Economic Development Area (`亦庄荣京东街高架站与大族广场`, `refs/BJ/bj_92237740.jpg` 1:1):
       - `122 m × 22.4 m` Terracotta-Red Vertical-Louver Elevated Subway Station (`荣京东街站`), angled louver skirt,
         granite forecourt steps, blue illuminated station header, fluted concrete Yizhuang Line viaduct +
         6-car silver-magenta Beijing Subway train, and faceted blue-grey glass twin towers of Dazu Plaza (`大族广场`)!
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import Dict, List, Sequence, Tuple

import numpy as np
from shapely.geometry import Polygon, box

from bridges_and_streets import _extrude_viaduct_ribbon, _height_span_samples
from ir_model import DistrictIR, TransformScope
from siteplan_osm import GuomaoSitePlan


def _create_fifth_ring_palette(ir: DistrictIR, gfx: Dict[str, str]) -> SimpleNamespace:
    return SimpleNamespace(
        # Shougang Industrial Steel & Big Air (`sv_31`, `sv_32`, `sv_32b`)
        iron_dark=ir.mat("五环·首钢高炉深褐锈铁", "#35312e", kind="metal", rough=0.62, metal=0.78, tile_m=3.2),
        iron_rust=ir.mat("五环·首钢高炉暖褐铁锈", "#5c3d2e", kind="metal", rough=0.68, metal=0.64, tile_m=2.6),
        catwalk_ochre=ir.mat("五环·首钢检修平台锈橘栏杆", "#9a5b32", kind="metal", rough=0.52, metal=0.58),
        truss_skyblue=ir.mat("五环·首钢高空天蓝钢桁架", "#8eb4c8", kind="paint", rough=0.38, metal=0.42),
        xiuchi_charcoal=ir.mat("五环·秀池展馆深炭折面混凝土", "#3d3f42", kind="concrete", rough=0.76, tile_m=2.8),
        cooling_conc=ir.mat("五环·首钢冷却塔浅米灰混凝土", "#c4bfb4", kind="concrete", rough=0.78, tile_m=4.5),
        bigair_conc=ir.mat("五环·大跳台树杈Y柱清水混凝土", "#b8bab6", kind="concrete", rough=0.68, tile_m=3.6),
        bigair_steel=ir.mat("五环·大跳台底腹银灰空间钢桁架", "#8c9298", kind="metal", rough=0.40, metal=0.72),
        bigair_ribbon=ir.mat(
            "五环·大跳台敦煌飞天渐变彩带护板",
            "#ffffff",
            kind="authored_pbr",
            rough=1.0,
            metal=1.0,
            authored_uv=True,
            bc_path=gfx["gfx_bigair_ribbon_bc"],
            nor_path=gfx["gfx_bigair_ribbon_n"],
            orm_path=gfx["gfx_bigair_ribbon_orm"],
        ),
        stand_blue=ir.mat("五环·大跳台终点看台宝蓝", "#264e9e", kind="paint", rough=0.48),
        stand_red=ir.mat("五环·大跳台终点看台中国红", "#b82928", kind="paint", rough=0.48),
        bridge_arch_white=ir.mat("五环·新首钢大桥纯白钢箱拱", "#eceee9", kind="paint", rough=0.30, metal=0.38),
        plaza_poured=ir.mat("五环·群明湖现浇浅灰混凝土广场", "#b4b3ac", kind="sidewalk", rough=0.74, tile_m=3.2),
        plaza_joint=ir.mat("五环·广场伸缩缝深灰", "#5e6062", kind="asphalt", rough=0.82, tile_m=2.0),
        shangrila_glass=ir.mat("五环·首钢香格里拉深蓝幕墙", "#243b56", kind="curtain_glass", rough=0.06, metal=0.62),
        # Summer Palace & Western Hills (`sv_33`)
        palace_red=ir.mat("五环·颐和园宫墙朱红", "#8f2a24", kind="plaster", rough=0.68, tile_m=2.6),
        palace_ochre=ir.mat("五环·佛香阁暖赭红墙", "#9e422e", kind="plaster", rough=0.66, tile_m=2.4),
        marble_white=ir.mat("五环·十七孔桥汉白玉", "#e5e1d6", kind="granite_02", rough=0.46, tile_m=1.8),
        fort_stone=ir.mat("五环·佛香阁高台青灰城砖", "#73767a", kind="brick", rough=0.78, tile_m=2.4),
        roof_gold_tile=ir.mat(
            "五环·佛香阁皇家明黄琉璃筒瓦",
            "#ffffff",
            kind="authored_pbr",
            rough=0.22,
            metal=0.08,
            tile_m=1.4,
            authored_uv=True,
            world_uv_tile=True,
            bc_path=gfx["gfx_roof_imperial_yellow_bc"],
            nor_path=gfx["gfx_roof_imperial_yellow_n"],
            orm_path=gfx["gfx_roof_imperial_yellow_orm"],
        ),
        roof_green_tile=ir.mat("五环·智慧海翠绿琉璃瓦", "#266844", kind="paint", rough=0.24, metal=0.10),
        beam_jade=ir.mat("五环·颐和园彩绘青绿额枋", "#255e4c", kind="paint", rough=0.46),
        gold_finial=ir.mat("五环·佛香阁鎏金宝顶", "#e2b23c", kind="metal", rough=0.22, metal=0.90),
        hill_green=ir.mat("五环·万寿山与奥森苍翠山林地表", "#445b2e", kind="grass", rough=0.88, tile_m=12.0),
        west_hills=ir.mat("五环·北京西山远景层峦苍青", "#4a5f58", kind="grass", rough=0.92, tile_m=35.0),
        causeway_stone=ir.mat("五环·昆明湖东堤青灰条石铺装", "#92969c", kind="square_pavers", rough=0.66, tile_m=1.8),
        safety_yellow=ir.mat("五环·湖岸黄色警示线", "#d8a638", kind="paint", rough=0.52),
        bench_green=ir.mat("五环·颐和园墨绿木长椅", "#234d32", kind="paint", rough=0.48),
        whitewash=ir.mat("五环·垂柳树干涂白防虫层", "#ebeae4", kind="plaster", rough=0.82, tile_m=1.0),
        lake_water=ir.mat("五环·昆明湖与永定河镜面碧水", "#233c47", kind="water", rough=0.035, metal=0.20, tile_m=6.0),
        # 798 Art District (`sv_34`)
        bauhaus_brick=ir.mat("五环·798包豪斯复古红砖墙", "#a65c43", kind="brick", rough=0.80, tile_m=2.2),
        bauhaus_coping=ir.mat("五环·798弧顶清水混凝土压顶", "#9e9b93", kind="concrete", rough=0.74, tile_m=2.6),
        steel_frame_blk=ir.mat("五环·798黑铁工业钢窗框", "#242629", kind="metal", rough=0.46, metal=0.68),
        factory_glass=ir.mat("五环·798工业天窗与钢窗玻璃", "#33444f", kind="curtain_glass", rough=0.10, metal=0.38),
        plaza_brick_tan=ir.mat("五环·798广场暖灰透水砖", "#aba193", kind="square_pavers", rough=0.76, tile_m=1.5),
        parasol_red=ir.mat("五环·798外摆咖啡大红遮阳伞", "#cc2229", kind="paint", rough=0.42),
        art_orange=ir.mat("五环·798当代雕塑亮橙红烤漆", "#e44c1c", kind="paint", rough=0.24, metal=0.25),
        gantry_red=ir.mat("五环·798工业龙门吊暗红钢构", "#9e2a24", kind="metal", rough=0.44, metal=0.62),
        sign_798=ir.mat("五环·798艺术馆门头牌匾", "#ffffff", kind="authored_emissive", rough=0.25, emit=1.4, authored_uv=True, bc_path=gfx["gfx_sign_798_gallery_bc"]),
        # Yizhuang Rongjingdongjie Station & Dazu Plaza (`refs/BJ/bj_92237740.jpg` & `bj_92237742.jpg`)
        yizhuang_red_louver=ir.mat("五环·亦庄荣京东街站砖红金属格栅", "#8e2c1f", kind="metal", rough=0.38, metal=0.45),
        yizhuang_red_dark=ir.mat("五环·荣京东街站深红内衬背板", "#4e1812", kind="metal", rough=0.52, metal=0.35),
        viaduct_fluted=ir.mat("五环·亦庄线高架暖米灰雕花箱梁", "#bdb6a8", kind="concrete", rough=0.68, tile_m=3.4),
        train_silver=ir.mat("五环·亦庄线地铁列车不锈钢银白车身", "#dfe2e6", kind="metal", rough=0.22, metal=0.82),
        train_magenta=ir.mat("五环·亦庄线地铁桃红识别腰线", "#c91c63", kind="paint", rough=0.26, metal=0.18),
        dazu_glass=ir.mat("五环·亦庄大族广场蓝灰折面玻璃幕墙", "#435e70", kind="curtain_glass", rough=0.05, metal=0.64),
        dazu_louver=ir.mat("五环·大族广场银灰横向遮阳百叶肋", "#9fa8b0", kind="metal", rough=0.34, metal=0.68),
        dazu_podium_dark=ir.mat("五环·大族广场商业裙房深墨蓝幕墙", "#1e2d38", kind="curtain_glass", rough=0.07, metal=0.54),
        sign_rongjing=ir.mat("五环·荣京东街站蓝字发光站牌", "#ffffff", kind="authored_emissive", rough=0.20, emit=2.6, authored_uv=True, bc_path=gfx["gfx_sign_rongjing_station_bc"]),
        sign_hongda=ir.mat("五环·宏达中路交通蓝牌", "#ffffff", kind="authored_emissive", rough=0.30, emit=0.8, authored_uv=True, bc_path=gfx["gfx_sign_hongda_rd_bc"]),
        lamp_glow=ir.mat("五环·体育场与站厅高光照明", "#fff4de", kind="streetlamp", rough=0.18, emit=32.0),
    )


def _build_octagonal_eave_roof(
    scope: TransformScope,
    radius_eave: float,
    z_base: float,
    rise_h: float,
    roof_mat: int,
    ridge_mat: int,
    cap_radius: float = 0.0,
) -> None:
    """Builds an outward-facing 8-sided Chinese Imperial glazed eave skirt or pyramidal crown (`佛香阁/廓如亭`)."""
    n_s = 8
    bot_pts = []
    top_pts = []
    for k in range(n_s):
        ang = (k + 0.5) * (2.0 * math.pi / n_s)
        bot_pts.append((math.cos(ang) * radius_eave, math.sin(ang) * radius_eave, z_base))
        top_pts.append((math.cos(ang) * cap_radius, math.sin(ang) * cap_radius, z_base + rise_h))

    if cap_radius <= 0.05:
        apex = (0.0, 0.0, z_base + rise_h)
        verts = bot_pts + [apex]
        faces = [(k, (k + 1) % n_s, n_s) for k in range(n_s)]
        scope.mesh(verts, faces, roof_mat)
        for k in range(n_s):
            scope.beam(bot_pts[k], apex, 0.24, 0.22, ridge_mat)
    else:
        verts = bot_pts + top_pts
        faces = [(k, (k + 1) % n_s, n_s + ((k + 1) % n_s), n_s + k) for k in range(n_s)]
        scope.mesh(verts, faces, roof_mat)
        for k in range(n_s):
            scope.beam(bot_pts[k], top_pts[k], 0.22, 0.20, ridge_mat)


def _build_3d_hill_mound(
    scope: TransformScope,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    peak_z: float,
    mat: int,
    n_rings: int = 8,
    n_seg: int = 28,
    ridge_skew_x: float = 0.0,
    seed: int = 42,
) -> None:
    """Builds a smooth, natural 3D landscaped mountain/hill mesh (`万寿山 / 仰山 / 南湖岛`)."""
    rng = random.Random(seed)
    verts: List[Tuple[float, float, float]] = []
    for ri in range(n_rings):
        u = (ri + 1) / float(n_rings)  # u=1/n_rings near peak -> u=1.0 at base
        z_ring = peak_z * (0.5 * (1.0 + math.cos(math.pi * u))) ** 1.15 - (0.25 if ri == n_rings - 1 else 0.0)
        sx_off = ridge_skew_x * (1.0 - u)
        for si in range(n_seg):
            th = 2.0 * math.pi * si / float(n_seg)
            undul = 1.0 + 0.07 * math.sin(3.0 * th + 0.6) + 0.04 * math.cos(5.0 * th) + (0.02 * rng.uniform(-1, 1) if ri < n_rings - 1 else 0.0)
            px = cx + sx_off + math.cos(th) * rx * u * undul
            py = cy + math.sin(th) * ry * u * undul
            verts.append((px, py, z_ring))
    apex_idx = len(verts)
    verts.append((cx + ridge_skew_x, cy, peak_z))

    faces = []
    # Peak fan (CCW outward upward normals!)
    for si in range(n_seg):
        sn = (si + 1) % n_seg
        faces.append((apex_idx, si, sn))
    # Ring quads
    for ri in range(n_rings - 1):
        b0 = ri * n_seg
        b1 = (ri + 1) * n_seg
        for si in range(n_seg):
            sn = (si + 1) % n_seg
            faces.append((b0 + si, b1 + si, b1 + sn, b0 + sn))
    scope.mesh(verts, faces, mat)


def _build_hyperbolic_cooling_tower(
    scope: TransformScope,
    cx: float,
    cy: float,
    r_base: float,
    r_throat: float,
    r_top: float,
    h_total: float,
    conc_mat: int,
    strut_mat: int,
) -> None:
    """Builds a true double-curved hyperbolic cast-in-place concrete cooling tower (`首钢70m巨型双曲冷却塔`, `sv_32b` 1:1!)."""
    loc = scope.child((cx, cy, 0.0), 0.0)
    z_col = 6.8
    z_throat = h_total * 0.72
    n_seg = 32
    z_levels = np.linspace(z_col, h_total, 15)

    a_bot = math.sqrt(max(0.01, (r_base / r_throat) ** 2 - 1.0)) / max(1.0, z_throat - z_col)
    a_top = math.sqrt(max(0.01, (r_top / r_throat) ** 2 - 1.0)) / max(1.0, h_total - z_throat)

    verts = []
    for zv in z_levels:
        a_use = a_bot if zv <= z_throat else a_top
        rv = r_throat * math.sqrt(1.0 + (a_use * (zv - z_throat)) ** 2)
        for si in range(n_seg):
            th = 2.0 * math.pi * si / n_seg
            verts.append((math.cos(th) * rv, math.sin(th) * rv, float(zv)))

    # Outer & inner wall thickness ring at top rim so inside cavity is visible without thin-paper artifacts!
    faces = []
    n_lv = len(z_levels)
    for li in range(n_lv - 1):
        b0, b1 = li * n_seg, (li + 1) * n_seg
        for si in range(n_seg):
            sn = (si + 1) % n_seg
            faces.append((b0 + si, b0 + sn, b1 + sn, b1 + si))
    loc.mesh(verts, faces, conc_mat)

    # Top stiffening cornice ring + dark interior shadow baffle disc at z = h_total * 0.48
    loc.cylinder((0, 0, h_total - 0.9), (0, 0, h_total + 0.1), r_top + 0.45, conc_mat, segments=n_seg, r2=r_top + 0.45)
    loc.cylinder((0, 0, z_col - 0.2), (0, 0, z_col + 0.5), r_base + 0.35, conc_mat, segments=n_seg)

    # 24 V-shaped diagonal concrete base colonnade struts (`底部人字形通风斜柱`) + cooling pond basin
    loc.cylinder((0, 0, -0.1), (0, 0, 1.35), r_base + 2.2, strut_mat, segments=n_seg)
    for k in range(24):
        th0 = 2.0 * math.pi * k / 24.0
        th_l = th0 - 2.0 * math.pi / 48.0
        th_r = th0 + 2.0 * math.pi / 48.0
        p_top = (math.cos(th0) * r_base, math.sin(th0) * r_base, z_col)
        for th_b in (th_l, th_r):
            p_bot = (math.cos(th_b) * (r_base + 1.4), math.sin(th_b) * (r_base + 1.4), 0.8)
            loc.beam(p_bot, p_top, 0.62, 0.62, conc_mat)


def _build_shougang_blast_furnace_complex(
    scope: TransformScope,
    cx: float,
    cy: float,
    scale_h: float,
    m: SimpleNamespace,
    with_skyblue_bridge: bool = False,
) -> None:
    """Builds Shougang No. 3 Blast Furnace (`三号高炉` + 3 cylindrical hot-blast stoves + gas pipes + sky-blue truss bridge, `sv_31` 1:1!)."""
    bf = scope.child((cx, cy, 0.0), 0.0)
    # 1. Main Blast Furnace Superstructure (`高炉本体`, 4-column heavy iron portal tower + furnace stack + top bleeder frame)
    h_main = 68.0 * scale_h
    bf.box((0, 0, 4.2 * scale_h), (26.0 * scale_h, 24.0 * scale_h, 8.4 * scale_h), m.iron_dark)
    bf.cylinder((0, 0, 6.0 * scale_h), (0, 0, 38.0 * scale_h), 7.8 * scale_h, m.iron_rust, segments=20, r2=5.4 * scale_h)
    bf.cylinder((0, 0, 38.0 * scale_h), (0, 0, 54.0 * scale_h), 5.2 * scale_h, m.iron_dark, segments=18, r2=4.2 * scale_h)
    # Bustle pipe torus around lower furnace (`粗壮热风围管`)
    for k in range(16):
        a0, a1 = 2.0 * math.pi * k / 16.0, 2.0 * math.pi * (k + 1) / 16.0
        rb = 8.9 * scale_h
        bf.beam(
            (math.cos(a0) * rb, math.sin(a0) * rb, 14.5 * scale_h),
            (math.cos(a1) * rb, math.sin(a1) * rb, 14.5 * scale_h),
            1.8 * scale_h, 1.8 * scale_h, m.iron_dark,
        )
    # 4 heavy corner steel box columns + horizontal catwalk decks + top crane frame
    for sx in (-9.6 * scale_h, 9.6 * scale_h):
        for sy in (-9.2 * scale_h, 9.2 * scale_h):
            bf.box((sx, sy, h_main * 0.46), (1.35 * scale_h, 1.35 * scale_h, h_main * 0.92), m.iron_dark)
    for z_deck in (16.0, 26.5, 37.5, 48.5, 58.0):
        zd = z_deck * scale_h
        bf.box((0, 0, zd), (21.5 * scale_h, 20.5 * scale_h, 0.75 * scale_h), m.iron_dark)
        for sy_r in (-10.3 * scale_h, 10.3 * scale_h):
            bf.box((0, sy_r, zd + 0.75 * scale_h), (21.5 * scale_h, 0.16, 1.15 * scale_h), m.catwalk_ochre)
        for sx_r in (-10.8 * scale_h, 10.8 * scale_h):
            bf.box((sx_r, 0, zd + 0.75 * scale_h), (0.16, 20.5 * scale_h, 1.15 * scale_h), m.catwalk_ochre)
    # Top bleeder pipes
    for ox_b in (-2.6 * scale_h, 2.6 * scale_h):
        bf.cylinder((ox_b, 0, 52.0 * scale_h), (ox_b, 0, h_main), 0.75 * scale_h, m.iron_rust, segments=10)

    # 2. Three Massive Dark-Charcoal Cylindrical Hot-Blast Stoves (`三座并列巨型热风炉` facing NW toward `sv_31`!)
    stove_offsets = [(-18.5, 22.0), (-26.5, 28.5), (-34.5, 35.0)]
    for idx_s, (sx_s, sy_s) in enumerate(stove_offsets):
        px, py = sx_s * scale_h, sy_s * scale_h
        hs = (45.0 - idx_s * 1.2) * scale_h
        rs = 4.8 * scale_h
        bf.cylinder((px, py, 0.0), (px, py, hs - 5.5 * scale_h), rs, m.iron_dark, segments=20)
        # Domed stove cap (`热风炉半球拱顶`)
        bf.cylinder((px, py, hs - 5.5 * scale_h), (px, py, hs - 1.8 * scale_h), rs, m.iron_rust, segments=18, r2=rs * 0.68)
        bf.cylinder((px, py, hs - 1.8 * scale_h), (px, py, hs), rs * 0.68, m.iron_dark, segments=16, r2=rs * 0.18)
        # Thick external curved gas gooseneck duct & horizontal collector main (`粗壮弯折煤气管道`, `sv_31` signature!)
        bf.cylinder((px - 1.2 * scale_h, py + rs + 0.65 * scale_h, 7.5 * scale_h), (px - 1.2 * scale_h, py + rs + 0.65 * scale_h, hs - 7.0 * scale_h), 1.05 * scale_h, m.iron_dark, segments=12)
        bf.beam((px, py, hs - 3.5 * scale_h), (px - 1.2 * scale_h, py + rs + 0.65 * scale_h, hs - 7.0 * scale_h), 1.85 * scale_h, 1.85 * scale_h, m.iron_dark)
        # Multi-tier cantilevered steel catwalk balconies with ochre-orange safety handrails (`多层外挑检修平台`, `sv_31`!)
        for zc in (14.5, 22.0, 29.5, 36.5):
            z_plat = zc * scale_h
            bf.box((px, py + rs * 0.55, z_plat), (rs * 2.35, rs * 1.45, 0.42 * scale_h), m.iron_dark)
            bf.box((px, py + rs * 1.26, z_plat + 0.65 * scale_h), (rs * 2.35, 0.12, 1.05 * scale_h), m.catwalk_ochre)
            bf.box((px - rs * 1.16, py + rs * 0.55, z_plat + 0.65 * scale_h), (0.12, rs * 1.45, 1.05 * scale_h), m.catwalk_ochre)

    # Low horizontal 2.4m-diameter raw-gas collector main connecting all 3 stoves (`低空横向粗煤气总管`, `sv_31` left-bottom!)
    bf.beam((-14.0 * scale_h, 26.5 * scale_h, 7.8 * scale_h), (-39.0 * scale_h, 40.5 * scale_h, 7.8 * scale_h), 2.1 * scale_h, 2.1 * scale_h, m.iron_rust)
    # Top interconnection catwalk bridge across the 3 stove crowns
    bf.beam((-16.5 * scale_h, 20.5 * scale_h, 39.2 * scale_h), (-36.5 * scale_h, 36.5 * scale_h, 39.2 * scale_h), 3.6 * scale_h, 0.85 * scale_h, m.iron_dark)
    # Rusted circular conical pavilion roof of Blast Furnace exhibition hall (`三高炉圆锥锈铁伞顶`, `sv_31` center-right!)
    bf.cylinder((-44.0 * scale_h, 26.0 * scale_h, 0.0), (-44.0 * scale_h, 26.0 * scale_h, 13.5 * scale_h), 13.5 * scale_h, m.shangrila_glass, segments=18)
    bf.cylinder((-44.0 * scale_h, 26.0 * scale_h, 13.5 * scale_h), (-44.0 * scale_h, 26.0 * scale_h, 21.5 * scale_h), 15.2 * scale_h, m.iron_rust, segments=18, r2=2.2 * scale_h)

    # 3. High-Level Pale Sky-Blue Steel Warren-Truss Skip/Conveyor Bridge (`高空浅天蓝色钢桁架斜拉廊桥`, `sv_31` upper-right sky!)
    if with_skyblue_bridge:
        p_a = (-28.0, 28.0, 35.5)
        p_b = (-148.0, 86.0, 49.5)
        n_tr = 18
        dx_t = (p_b[0] - p_a[0]) / n_tr
        dy_t = (p_b[1] - p_a[1]) / n_tr
        dz_t = (p_b[2] - p_a[2]) / n_tr
        ang_t = math.atan2(dy_t, dx_t)
        nx_t, ny_t = -math.sin(ang_t) * 1.85, math.cos(ang_t) * 1.85
        ht = 3.4
        for side_s in (-1.0, 1.0):
            ox, oy = side_s * nx_t, side_s * ny_t
            bf.beam((p_a[0] + ox, p_a[1] + oy, p_a[2]), (p_b[0] + ox, p_b[1] + oy, p_b[2]), 0.36, 0.36, m.truss_skyblue)
            bf.beam((p_a[0] + ox, p_a[1] + oy, p_a[2] + ht), (p_b[0] + ox, p_b[1] + oy, p_b[2] + ht), 0.36, 0.36, m.truss_skyblue)
            for kt in range(n_tr):
                x0, y0, z0 = p_a[0] + kt * dx_t + ox, p_a[1] + kt * dy_t + oy, p_a[2] + kt * dz_t
                x1, y1, z1 = p_a[0] + (kt + 1) * dx_t + ox, p_a[1] + (kt + 1) * dy_t + oy, p_a[2] + (kt + 1) * dz_t
                bf.beam((x0, y0, z0), (x0, y0, z0 + ht), 0.24, 0.24, m.truss_skyblue)
                if kt % 2 == 0:
                    bf.beam((x0, y0, z0), (x1, y1, z1 + ht), 0.22, 0.22, m.truss_skyblue)
                else:
                    bf.beam((x0, y0, z0 + ht), (x1, y1, z1), 0.22, 0.22, m.truss_skyblue)
        for kt in range(0, n_tr + 1, 2):
            xm, ym, zm = p_a[0] + kt * dx_t, p_a[1] + kt * dy_t, p_a[2] + kt * dz_t
            bf.beam((xm - nx_t, ym - ny_t, zm), (xm + nx_t, ym + ny_t, zm), 0.26, 0.26, m.truss_skyblue)
            bf.beam((xm - nx_t, ym - ny_t, zm + ht), (xm + nx_t, ym + ny_t, zm + ht), 0.24, 0.24, m.truss_skyblue)
        # Slender twin pale-blue tubular support bents (`细长天蓝双柱支架`, `sv_31`!)
        for f_sup in (0.42, 0.82):
            xs, ys, zs = p_a[0] + (p_b[0] - p_a[0]) * f_sup, p_a[1] + (p_b[1] - p_a[1]) * f_sup, p_a[2] + (p_b[2] - p_a[2]) * f_sup
            for side_s in (-1.0, 1.0):
                bf.cylinder((xs + side_s * nx_t, ys + side_s * ny_t, 0.0), (xs + side_s * nx_t, ys + side_s * ny_t, zs), 0.44, m.truss_skyblue, segments=12)
            bf.beam((xs - nx_t, ys - ny_t, zs * 0.55), (xs + nx_t, ys + ny_t, zs * 0.55), 0.30, 0.30, m.truss_skyblue)


def build_beijing_fifth_ring_landmarks(ir: DistrictIR, gfx: Dict[str, str]) -> None:
    """Stage 1A: Compiles the 5 Major Beijing 5th-Ring Landmark Districts + Western Hills & Olympic Forest Park."""
    m = _create_fifth_ring_palette(ir, gfx)
    ir.category = "02_HD_Landmarks"

    # Register OSM exclusion zones & explicit way skips so generic OSM extrusions never collide with HD landmarks!
    for wid in (
        943176364, 976963311, 976177311, 976177309, 943240474, 943176363,  # Shougang Blast Furnaces 1/2/3 & Xiuchi Hall
        375056649, 375056665, 375056678, 375056686, 742143355, 997857673,  # Shougang 4 Cooling Towers, Big Air & Shangri-La
        43977851, 43977820, 43977853, 43977845, 43977844, 43977790,        # Summer Palace Foxiangge & Paiyundian compound
        1131425456, 1131425418,                                             # 798 Bauhaus Art Factory
        165274259, 892035705, 892035704, 892035703,                        # Yizhuang Rongjingdongjie Station & Dazu Plaza
    ):
        ir.skip_osm_way(wid)
    for x0, y0, x1, y1 in (
        (-26435.0, 905.0, -26155.0, 1115.0),   # Shougang No. 3 Blast Furnace, Xiuchi Museum & Xiuchi North Rd frontage
        (-26865.0, -55.0, -26415.0, 455.0),    # Shougang Big Air, 4 Cooling Towers & Shangri-La
        (-16175.0, 9535.0, -16015.0, 9865.0),  # Summer Palace Paiyundian - Foxiangge - Zhihuihai
        (-16950.0, 8680.0, -15548.0, 9542.0),  # Summer Palace Kunming Lake Open Water Surface
        (2705.0, 7985.0, 2895.0, 8165.0),      # 798 Art Zone Bauhaus Sawtooth Factory Plaza
        (4175.0, -13475.0, 4475.0, -13075.0),  # Yizhuang Rongjingdongjie Station & Dazu Plaza
    ):
        ir.exclude_footprint([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], pad_m=2.0)

    # =========================================================================
    # 1. WEST 5TH RING EXT · SHIJINGSHAN SHOUGANG PARK (`石景山首钢园`)
    # =========================================================================
    sg = ir.batch("五环地标_石景山首钢园高炉大跳台与新首钢大桥_ShougangPark")

    # 1A. No. 3 Blast Furnace (`三号高炉`, `(-26226.4, 959.2)`) + No. 1 & No. 2 Blast Furnaces + Xiuchi Museum (`sv_31` 1:1!)
    _build_shougang_blast_furnace_complex(sg, -26226.4, 959.2, 1.0, m, with_skyblue_bridge=True)
    _build_shougang_blast_furnace_complex(sg, -26023.5, 957.1, 0.86, m, with_skyblue_bridge=False)
    _build_shougang_blast_furnace_complex(sg, -25915.2, 955.2, 0.82, m, with_skyblue_bridge=False)

    # Faceted Dark-Charcoal Concrete Xiuchi Lake Embankment Museum Annex (`秀池岸坡折面清水混凝土展馆`, `sv_31` foreground right!)
    xc = sg.child((-26342.0, 1020.0, 0.0), 0.0)
    v_xc = [
        (-42.0, -18.0, 0.0), (26.0, -18.0, 0.0), (26.0, 26.0, 0.0), (-56.0, 26.0, 0.0),
        (-34.0, -14.0, 8.8), (18.0, -14.0, 7.6), (18.0, 16.0, 7.2), (-22.0, 18.0, 9.2),
    ]
    f_xc = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
    xc.mesh(v_xc, f_xc, m.xiuchi_charcoal)
    # Recessed dark horizontal gallery window band facing Xiuchi North Rd (`+Y`) & earth-berm lawn behind
    xc.box((-4.0, 21.8, 4.4), (32.0, 1.2, 3.1), m.factory_glass)
    _build_3d_hill_mound(sg, -26398.0, 1022.0, 46.0, 24.0, 8.6, m.hill_green, n_rings=4, n_seg=18, seed=3101)
    # Circular Xiuchi Lake (`秀池`, `(-26425, 955)`) stone embankment rim & mirror water
    sg.cylinder((-26425.0, 955.0, -0.35), (-26425.0, 955.0, 0.45), 76.0, m.xiuchi_charcoal, segments=36)
    sg.cylinder((-26425.0, 955.0, -0.30), (-26425.0, 955.0, 0.05), 74.2, m.lake_water, segments=36)

    # 1B. Four `70 m` Hyperbolic Concrete Cooling Towers (`四座70m双曲抛物面巨型冷却塔`, exact OSM coordinates!)
    cooling_coords = [
        (-26709.7, 101.4, 26.5, 16.8, 19.4, 71.0),
        (-26750.5, 176.6, 26.5, 16.8, 19.4, 71.0),
        (-26751.9, 249.8, 26.5, 16.8, 19.4, 70.0),
        (-26825.3, 251.8, 26.5, 16.8, 19.4, 70.0),
    ]
    for tx_c, ty_c, rb_c, rt_c, rtop_c, hc_c in cooling_coords:
        _build_hyperbolic_cooling_tower(sg, tx_c, ty_c, rb_c, rt_c, rtop_c, hc_c, m.cooling_conc, m.iron_dark)

    # Shougang Shangri-La Industrial-Glass Powerhouse & Steel Pipe-Rack Trestle (`sv_32b` 1:1!)
    sl = sg.child((-26758.0, 358.0, 0.0), -0.12)
    sl.box((0, 0, 12.5), (76.0, 44.0, 25.0), m.shangrila_glass)
    for x_m in np.arange(-36.0, 37.0, 6.0):
        sl.box((float(x_m), -22.2, 12.5), (0.32, 0.45, 25.0), m.iron_dark)
        sl.box((float(x_m), 22.2, 12.5), (0.32, 0.45, 25.0), m.iron_dark)
    # Industrial steel pipe-rack trestle linking cooling towers & powerhouse
    for xp_r in np.arange(-26745.0, -26615.0, 16.0):
        sg.box((float(xp_r), 135.0, 4.8), (0.85, 6.2, 9.6), m.iron_dark)
    sg.beam((-26750.0, 135.0, 9.6), (-26610.0, 135.0, 9.6), 6.2, 1.4, m.iron_rust)

    # 1C. Big Air Shougang (`首钢滑雪大跳台“雪飞天”`, `sv_32` / host-verified `final_step_515.png` 1:1!)
    # Poured concrete plaza slabs with crisp expansion joints (`群明湖大跳台现浇混凝土广场`)
    sg.paint_shapely(box(-26715.0, -88.0, -26415.0, 92.0), 0.14, m.plaza_poured)
    for jx_p in np.arange(-26695.0, -26425.0, 14.0):
        sg.beam((float(jx_p), -86.0, 0.146), (float(jx_p), 90.0, 0.146), 0.12, 0.01, m.plaza_joint)
    for jy_p in np.arange(-78.0, 86.0, 14.0):
        sg.beam((-26712.0, float(jy_p), 0.146), (-26418.0, float(jy_p), 0.146), 0.12, 0.01, m.plaza_joint)

    ba = sg.child((-26585.0, 18.0, 0.14), -0.19)  # Oriented WNW (-X) high start -> ESE (+X) landing stadium!
    # Sweeping ski-jump profile `x_loc in [-92..+84] m`
    xs_ba = np.linspace(-92.0, 84.0, 33)

    def _ba_z(xl: float) -> float:
        if xl < -12.0:
            # Upper curved in-run sweeping from 60.5m down to 24.5m takeoff table
            u = (xl - (-92.0)) / 80.0
            return 24.5 + 36.0 * ((1.0 - u) ** 1.65) + 1.8 * math.sin(u * math.pi)
        elif xl < 8.0:
            # Kicker / takeoff table curving gently upward at lip
            u = (xl - (-12.0)) / 20.0
            return 24.5 - 1.4 * math.sin(u * math.pi) + 0.8 * u
        else:
            # Steep landing slope curving smoothly to ground bowl
            u = (xl - 8.0) / 76.0
            return max(0.6, 25.3 * ((1.0 - u) ** 1.45))

    def _ba_half_w(xl: float) -> float:
        return 7.8 + 4.8 * max(0.0, (xl + 20.0) / 104.0)

    # Exposed geometric steel space-frame belly & snow/track deck + Iridescent Flying-Ribbon curved outer fascias (`sv_32`!)
    ribbon_h = 5.4
    for side_s in (-1.0, 1.0):
        rib_verts = []
        rib_uvs = []
        for idx_x, xl in enumerate(xs_ba):
            zl = _ba_z(float(xl))
            hw = _ba_half_w(float(xl))
            u_tex = idx_x / float(len(xs_ba) - 1)
            # Outward-flaring curved ribbon lip
            rib_verts.append((float(xl), side_s * (hw - 0.35), zl - 2.2))
            rib_verts.append((float(xl), side_s * (hw + 1.55), zl + ribbon_h * (0.65 + 0.35 * (1.0 - u_tex))))
            rib_uvs.extend([(u_tex, 0.05), (u_tex, 0.95)])
        rib_faces = []
        rib_luvs = []
        for idx_x in range(len(xs_ba) - 1):
            i0 = idx_x * 2
            if side_s > 0:
                rib_faces.append((i0, i0 + 2, i0 + 3, i0 + 1))
                rib_luvs.extend([rib_uvs[i0], rib_uvs[i0 + 2], rib_uvs[i0 + 3], rib_uvs[i0 + 1]])
            else:
                rib_faces.append((i0, i0 + 1, i0 + 3, i0 + 2))
                rib_luvs.extend([rib_uvs[i0], rib_uvs[i0 + 1], rib_uvs[i0 + 3], rib_uvs[i0 + 2]])
        ba.mesh(rib_verts, rib_faces, m.bigair_ribbon, loop_uvs=rib_luvs)

    for idx_x in range(len(xs_ba) - 1):
        xa, xb = float(xs_ba[idx_x]), float(xs_ba[idx_x + 1])
        za, zb = _ba_z(xa), _ba_z(xb)
        hwa, hwb = _ba_half_w(xa), _ba_half_w(xb)
        # Ramp deck surface
        ba.quad((xa, -hwa, za), (xb, -hwb, zb), (xb, hwb, zb), (xa, hwa, za), m.bridge_arch_white)
        # Exposed underside steel space-frame longitudinal chords, cross-girders & X-bracing (`sv_32` overhead view!)
        for fy in (-0.82, -0.32, 0.32, 0.82):
            ba.beam((xa, fy * hwa, za - 1.8), (xb, fy * hwb, zb - 1.8), 0.55, 0.55, m.bigair_steel)
        ba.beam((xa, -hwa * 0.92, za - 1.9), (xa, hwa * 0.92, za - 1.9), 0.62, 0.68, m.bigair_steel)
        ba.beam((xa, -hwa * 0.82, za - 1.85), (xb, hwb * 0.32, zb - 1.85), 0.36, 0.36, m.bigair_steel)
        ba.beam((xa, hwa * 0.82, za - 1.85), (xb, -hwb * 0.32, zb - 1.85), 0.36, 0.36, m.bigair_steel)

    # Sculpted Light-Grey Concrete Y-Forked Tree Columns (`浅灰树杈形Y字分叉巨柱`, `sv_32` centerpiece!)
    for xp_y in (-78.0, -54.0, -30.0, -8.0, 18.0, 42.0):
        zp_y = _ba_z(xp_y) - 1.9
        hwy = _ba_half_w(xp_y)
        if zp_y < 5.0:
            continue
        z_fork = zp_y * 0.44
        for s_y in (-1.0, 1.0):
            p_foot = (xp_y, s_y * hwy * 0.42, 0.0)
            p_knuckle = (xp_y, s_y * hwy * 0.52, z_fork)
            ba.beam(p_foot, p_knuckle, 1.95, 1.95, m.bigair_conc)
            # 3-way organic tree fork branches supporting space-frame nodes!
            for dx_f, fy_f in ((-4.5, 0.84), (4.5, 0.84), (0.0, 0.28)):
                p_head = (xp_y + dx_f, s_y * _ba_half_w(xp_y + dx_f) * fy_f, _ba_z(xp_y + dx_f) - 1.85)
                ba.beam(p_knuckle, p_head, 1.25, 1.25, m.bigair_conc)
        # Diagonal cross-tie between twin Y-trunks (visible at base of `sv_32`!)
        ba.beam((xp_y, -hwy * 0.44, z_fork * 0.35), (xp_y, hwy * 0.48, z_fork * 0.92), 1.05, 1.05, m.bigair_conc)

    # Elevator core tower at start platform + Judge glass box + Lakeside Blue & Red landing amphitheater stands + Floodlight Masts (`sv_32` 1:1!)
    ba.box((-86.0, 0.0, 29.0), (9.5, 8.5, 58.0), m.bigair_conc)
    ba.box((-88.0, 0.0, 62.8), (12.0, 15.0, 4.8), m.shangrila_glass)
    for tier_k in range(5):
        zt = 1.1 + tier_k * 1.45
        yt = 17.5 + tier_k * 2.8  # Lakeside (+Y) tiered blue-and-red stands, keeping south-west plaza completely open (`sv_32`!)
        s_mat = m.stand_blue if tier_k < 3 else m.stand_red
        ba.box((74.0, yt, zt * 0.5), (44.0, 2.9, zt), s_mat)
    for mx_f, my_f in ((42.0, 34.0), (84.0, 36.0), (92.0, -36.0)):
        ba.cylinder((mx_f, my_f, 0.0), (mx_f, my_f, 34.0), 0.38, m.bigair_steel, segments=10, r2=0.22)
        ba.box((mx_f, my_f, 34.6), (1.2, 3.2, 1.6), m.lamp_glow)

    # 1D. New Shougang Bridge (`新首钢大桥`, `(-26670.0, -477.0)` spanning wide Yongding River `永定河`)
    sg.paint_shapely(box(-26960.0, -2200.0, -26450.0, 1450.0).difference(box(-27080.0, -522.0, -26280.0, -432.0)), -0.35, m.lake_water)
    nsb = sg.child((-26670.0, -477.0, 0.0), 0.0)
    nsb.box((0.0, 0.0, 13.8), (640.0, 44.0, 2.6), m.bridge_arch_white)
    nsb.box((0.0, 0.0, 15.15), (640.0, 36.0, 0.14), m.xiuchi_charcoal)
    for px_b in (-220.0, -85.0, 85.0, 220.0):
        nsb.box((px_b, 0.0, 6.4), (9.5, 28.0, 13.4), m.bigair_conc)
    # Twin dramatic inclined curved white steel gateway arches (`高124m与76m外倾流线钢塔拱`) + stay cables!
    for x_arch, h_arch, tilt_x in ((-85.0, 118.0, -28.0), (85.0, 76.0, 20.0)):
        n_a = 24
        arch_pts = []
        for ka in range(n_a + 1):
            th = math.pi * ka / n_a
            ya = -25.0 * math.cos(th)
            za = 13.5 + h_arch * math.sin(th)
            xa = x_arch + tilt_x * math.sin(th)
            arch_pts.append((xa, ya, za))
        for pa, pb in zip(arch_pts, arch_pts[1:]):
            nsb.beam(pa, pb, 3.8, 4.2, m.bridge_arch_white)
        # Fan of high-tensile white stay cables from arch crown down to bridge deck edges
        for kc in range(4, n_a - 3, 2):
            pa_c = arch_pts[kc]
            s_ed = -21.0 if pa_c[1] < 0 else 21.0
            for dx_c in (-48.0, 0.0, 48.0):
                nsb.beam(pa_c, (x_arch + dx_c * 1.4, s_ed, 15.2), 0.22, 0.22, m.bridge_arch_white)

    # =========================================================================
    # 2. NW 5TH RING · SUMMER PALACE (`颐和园`) & 3D WESTERN HILLS (`西山山脉`)
    # =========================================================================
    sp_b = ir.batch("五环地标_颐和园万寿山佛香阁十七孔桥与西山山脉_SummerPalace")

    # 2A. 3D Forested Longevity Hill (`万寿山`, `(-16095, 9765)`, `920m × 450m × 60m`) + Nanhu Island (`南湖岛`)
    _build_3d_hill_mound(sp_b, -16095.0, 9768.0, 470.0, 215.0, 59.5, m.hill_green, n_rings=9, n_seg=32, seed=3301)
    _build_3d_hill_mound(sp_b, -15765.0, 8920.0, 98.0, 76.0, 11.5, m.hill_green, n_rings=5, n_seg=22, seed=3302)

    # Ensure Kunming Lake crisp water plane spans East Causeway (`X=-15550`) to West Causeway (`X=-16920`, `Y=8680..9545`)
    sp_b.paint_shapely(
        box(-16880.0, 8680.0, -15548.0, 9545.0).difference(box(-15865.0, 8842.0, -15665.0, 8998.0)),
        -0.006,
        m.lake_water,
    )

    # 2B. Paiyundian (`排云殿`), 21m Battered Stone Terrace & 41m Octagonal Triple-Eave Golden `佛香阁` (`(-16097.6, 9697.3)`)
    fx = sp_b.child((-16097.6, 9697.3, 0.0), 0.0)
    # Paiyunmen lakeside marble balustrade & crimson gate + Paiyundian golden-roofed hall at lake foot (`Y_rel = -148..-70`)
    fx.box((0.0, -146.0, 1.4), (78.0, 12.0, 2.8), m.marble_white)
    fx.box((0.0, -146.0, 5.2), (18.0, 9.0, 5.4), m.palace_red)
    _build_octagonal_eave_roof(fx.child((0.0, -146.0, 0.0), 0.0), 12.5, 7.8, 3.8, m.roof_gold_tile, m.gold_finial)
    fx.box((0.0, -72.0, 6.5), (56.0, 26.0, 9.0), m.marble_white)
    fx.box((0.0, -72.0, 15.0), (42.0, 18.0, 8.5), m.palace_red)
    fx.box((0.0, -72.0, 21.8), (48.0, 23.0, 4.8), m.roof_gold_tile)
    # Long Corridor (`长廊`) crimson lakeside colonnade with green-gold roof along north shore (`Y = 9548`)
    sp_b.box((-16095.0, 9548.0, 2.4), (580.0, 5.2, 3.6), m.palace_red)
    sp_b.box((-16095.0, 9548.0, 4.8), (584.0, 6.8, 1.8), m.beam_jade)

    # Monumental 21m Battered Grey-Stone Terrace (`佛香阁高台`, `Z = 22..43 m`) + Twin Zigzag Grand Stairways
    for z_step, w_st, d_st in ((27.5, 64.0, 56.0), (35.5, 56.0, 48.0), (41.0, 49.0, 42.0)):
        fx.box((0.0, 0.0, z_step - 3.5), (w_st, d_st, 7.2), m.fort_stone)
    fx.box((0.0, 0.0, 43.4), (51.0, 44.0, 1.3), m.marble_white)
    for sx_st in (-16.0, 16.0):
        fx.beam((sx_st * 1.4, -36.0, 19.0), (sx_st * 0.7, -21.0, 43.2), 4.8, 2.4, m.marble_white)

    # `41 m` Octagonal Triple-Eave Golden-Yellow Glazed-Tile Tower of Buddhist Incense (`佛香阁`, `Z = 44.0..84.8 m`, `sv_33`!)
    tiers_fx = [
        (44.0, 53.5, 14.8, 19.2, 4.2, 13.4),
        (54.5, 63.2, 12.6, 16.8, 3.8, 10.6),
        (64.0, 72.4, 10.2, 14.4, 3.5, 7.2),
    ]
    for zb_t, zt_t, r_wall, r_eave, h_eave, r_cap in tiers_fx:
        fx.cylinder((0, 0, zb_t), (0, 0, zt_t - 1.1), r_wall, m.palace_ochre, segments=8)
        fx.cylinder((0, 0, zt_t - 1.1), (0, 0, zt_t), r_wall + 0.35, m.beam_jade, segments=8)
        # 8 Perimeter Crimson Corner Columns + White Marble Balcony Balustrade
        for kc in range(8):
            ang_c = (kc + 0.5) * (math.pi / 4.0)
            fx.cylinder(
                (math.cos(ang_c) * (r_wall + 0.28), math.sin(ang_c) * (r_wall + 0.28), zb_t),
                (math.cos(ang_c) * (r_wall + 0.28), math.sin(ang_c) * (r_wall + 0.28), zt_t),
                0.48, m.palace_red, segments=10,
            )
        fx.cylinder((0, 0, zb_t), (0, 0, zb_t + 1.15), r_wall + 1.8, m.marble_white, segments=8)
        _build_octagonal_eave_roof(fx, r_eave, zt_t - 0.3, h_eave, m.roof_gold_tile, m.gold_finial, cap_radius=r_cap)
    # Upper crowning octagonal golden pyramidal roof + gilded stupa finial (`鎏金宝顶`)
    _build_octagonal_eave_roof(fx, 11.8, 75.2, 6.8, m.roof_gold_tile, m.gold_finial, cap_radius=0.0)
    fx.cylinder((0, 0, 81.8), (0, 0, 85.4), 1.35, m.gold_finial, segments=14, r2=0.18)

    # `智慧海` (`Zhihuihai` glazed ridge temple atop Longevity Hill behind Foxiangge, visible on ridge in `sv_33`!)
    fx.box((0.0, 74.0, 62.5), (26.0, 16.0, 8.5), m.palace_ochre)
    fx.box((0.0, 74.0, 68.2), (30.0, 19.5, 4.2), m.roof_gold_tile)
    fx.box((0.0, 74.0, 71.2), (22.0, 13.5, 3.0), m.roof_green_tile)

    # 2C. Kunming Lake East Causeway Promenade (`昆明湖东堤`, `sv_33` 1:1!) + `廓如亭` + `150 m` Seventeen-Arch Bridge (`十七孔桥`)
    # East Causeway stone-paver embankment (`X in [-15550, -15532], Y in [8780, 9545]`, `Z = 0.42 m`)
    sp_b.box((-15541.0, 9162.0, 0.20), (18.5, 765.0, 0.44), m.causeway_stone)
    # Continuous ochre-yellow lakeside safety warning stripe (`sv_33` foreground!)
    sp_b.beam((-15548.8, 8790.0, 0.426), (-15548.8, 9535.0, 0.426), 0.22, 0.01, m.safety_yellow)
    # Classic dark-green slatted wooden park bench & bronze cylindrical trash bin at `CAM_F03` lakeside (`sv_33` 1:1!)
    bn = sp_b.child((-15546.8, 9152.5, 0.42), math.pi * 0.5)
    bn.box((0.0, 0.0, 0.42), (1.85, 0.52, 0.08), m.bench_green)
    bn.box((0.0, -0.24, 0.72), (1.85, 0.08, 0.52), m.bench_green)
    for sx_leg in (-0.75, 0.75):
        bn.box((sx_leg, 0.0, 0.21), (0.08, 0.50, 0.42), m.steel_frame_blk)
    sp_b.cylinder((-15546.2, 9160.2, 0.42), (-15546.2, 9160.2, 1.28), 0.30, m.iron_rust, segments=14)
    # Whitewashed lower willow trunk wraps (`树干刷白防虫层`, `sv_33`!) + square granite tree pits along East Causeway (framing left/right edges while keeping Foxiangge 100% clear!)
    for wy_t in (9131.0, 9172.0, 9188.0, 9204.0, 9112.0, 9066.0, 9050.0):
        sp_b.box((-15545.8, wy_t, 0.425), (1.35, 1.35, 0.04), m.fort_stone)
        sp_b.cylinder((-15545.8, wy_t, 0.42), (-15545.8, wy_t, 1.68), 0.23, m.whitewash, segments=10, r2=0.20)

    # `廓如亭` (Octagonal double-eave pavilion at East end of 17-Arch Bridge, `(-15556.0, 8920.0)`)
    kr = sp_b.child((-15556.0, 8920.0, 0.42), 0.0)
    kr.cylinder((0, 0, 0.0), (0, 0, 1.1), 8.8, m.marble_white, segments=8)
    for kc in range(8):
        ang_c = (kc + 0.5) * (math.pi / 4.0)
        kr.cylinder((math.cos(ang_c) * 6.4, math.sin(ang_c) * 6.4, 1.1), (math.cos(ang_c) * 6.4, math.sin(ang_c) * 6.4, 6.2), 0.32, m.palace_red, segments=10)
    _build_octagonal_eave_roof(kr, 8.6, 5.8, 2.2, m.roof_gold_tile, m.gold_finial, cap_radius=5.2)
    _build_octagonal_eave_roof(kr, 6.4, 7.8, 3.2, m.roof_gold_tile, m.gold_finial, cap_radius=0.0)

    # `150 m` White-Marble Seventeen-Arch Bridge (`十七孔桥`, spanning `X = -15566 .. -15716` at `Y = 8920`)
    br17 = sp_b.child((-15641.0, 8920.0, 0.0), 0.0)
    arch_xs = np.linspace(-75.0, 75.0, 18)
    for ka in range(17):
        xa, xb = float(arch_xs[ka]), float(arch_xs[ka + 1])
        xm = 0.5 * (xa + xb)
        # Graduated camelback bridge deck (`中间高两端低驼峰桥面`)
        za = 2.4 + 3.4 * math.cos(math.pi * xa / 150.0)
        zb = 2.4 + 3.4 * math.cos(math.pi * xb / 150.0)
        zm = 0.5 * (za + zb)
        span_a = xb - xa
        # Stone piers at each end of arch + carved arch spandrel walls leaving semicircular arch opening
        br17.box((xa, 0.0, za * 0.48), (1.55, 8.6, za + 0.5), m.marble_white)
        br17.box((xm, 0.0, zm - 0.55), (span_a, 8.6, 1.15), m.marble_white)
        br17.quad((xa, -4.4, za), (xb, -4.4, zb), (xb, 4.4, zb), (xa, 4.4, za), m.causeway_stone)
        # White marble lion balustrades on both bridge parapets
        for sy_b in (-4.15, 4.15):
            br17.beam((xa, sy_b, za + 0.55), (xb, sy_b, zb + 0.55), 0.34, 1.05, m.marble_white)
            br17.box((xm, sy_b, zm + 1.25), (0.38, 0.38, 0.48), m.marble_white)

    # 2D. 3D Beijing Western Hills & Fragrant Hills Backdrop + Yuquan Hill Pagoda (`西山/香山山脉与玉泉山玉峰塔`, `sv_33` horizon!)
    wh = ir.batch("五环地形_北京西山香山层峦与奥森仰山_WesternHills")
    hill_peaks = [
        (-18350.0, 9680.0, 780.0, 620.0, 142.0, 4101),   # Yuquan Hill (`玉泉山`)
        (-21600.0, 10800.0, 2600.0, 2100.0, 345.0, 4102),# Fragrant Hills (`香山鬼见愁`)
        (-23400.0, 8200.0, 2900.0, 2400.0, 390.0, 4103), # Western Hills central ridge
        (-24800.0, 12600.0, 3200.0, 2500.0, 440.0, 4104),# Baiwang / Miaofeng foothills
        (-25500.0, 5200.0, 2600.0, 2100.0, 310.0, 4105), # Badachu ridge (`八大处`)
        (-29600.0, 2400.0, 2100.0, 2200.0, 285.0, 4106), # Mentougou hills west of Yongding River & Shougang!
    ]
    for hcx, hcy, hrx, hry, hpz, hseed in hill_peaks:
        _build_3d_hill_mound(wh, hcx, hcy, hrx, hry, hpz, m.west_hills, n_rings=7, n_seg=24, seed=hseed)
    # Slender octagonal stone `玉峰塔` (`Yuquan Pagoda`) atop Yuquan Hill (`(-18350, 9680, Z=141..174m)`, classic Summer Palace borrowed scenery!)
    yq = wh.child((-18350.0, 9680.0, 141.0), 0.0)
    for kt_p in range(7):
        zb_p = kt_p * 4.4
        rp = 4.6 - kt_p * 0.36
        yq.cylinder((0, 0, zb_p), (0, 0, zb_p + 3.8), rp, m.fort_stone, segments=8)
        _build_octagonal_eave_roof(yq, rp + 1.3, zb_p + 3.6, 1.1, m.fort_stone, m.fort_stone, cap_radius=max(0.0, rp - 0.3))

    # =========================================================================
    # 3. NORTH 5TH RING · OLYMPIC FOREST PARK (`奥林匹克森林公园`: `仰山` + `奥海`)
    # =========================================================================
    _build_3d_hill_mound(wh, -5885.0, 11960.0, 460.0, 340.0, 48.5, m.hill_green, n_rings=6, n_seg=26, seed=4201)
    wh.paint_shapely(box(-6320.0, 11020.0, -5560.0, 11620.0), -0.006, m.lake_water)

    # =========================================================================
    # 4. NE 5TH RING · DASHANZI 798 ART DISTRICT (`798艺术区包豪斯锯齿厂房`, `sv_34` 1:1!)
    # =========================================================================
    a798 = ir.batch("五环地标_大山子798艺术区包豪斯锯齿红砖厂房_798ArtZone")
    # Interlocking warm beige-grey brick-paver pedestrian art plaza (`sv_34` foreground!)
    a798.paint_shapely(box(2720.0, 8010.0, 2875.0, 8145.0), 0.148, m.plaza_brick_tan)
    for jx_7 in np.arange(2732.0, 2870.0, 13.6):
        a798.beam((float(jx_7), 8012.0, 0.153), (float(jx_7), 8084.0, 0.153), 0.65, 0.01, m.causeway_stone)

    # 5-Bay East-German Bauhaus Asymmetrical Parabolic Sawtooth Red-Brick Factory Hall (`sv_34` centerpiece!)
    bh = a798.child((2795.0, 8084.0, 0.148), 0.0)  # South gable wall at Y = 8084 facing sunlit plaza (`CAM_F04`)!
    bay_w = 13.6
    hall_d = 42.0
    z_eave = 6.8
    z_peak = 12.6
    for kb in range(5):
        xb0 = -2.5 * bay_w + kb * bay_w
        # Asymmetrical parabolic arch profile (`x_u in [0..1]`: left convex parabolic climb -> steep right clerestory drop!)
        u_arch = np.linspace(0.0, 0.84, 14)
        arch_xz: List[Tuple[float, float]] = []
        for ua in u_arch:
            t_n = ua / 0.84
            za = z_eave + (z_peak - z_eave) * (1.0 - (1.0 - t_n) ** 2.15)
            arch_xz.append((xb0 + ua * bay_w, za))
        arch_xz.append((xb0 + bay_w, z_eave))

        # Extrude curved 3D parabolic concrete-roofed vault along `y in [0..hall_d]`!
        for pa_v, pb_v in zip(arch_xz[:-1], arch_xz[1:]):
            is_skylight = pa_v[0] >= xb0 + 0.835 * bay_w
            v_mat = m.factory_glass if is_skylight else m.bauhaus_coping
            bh.quad((pa_v[0], 0.0, pa_v[1]), (pb_v[0], 0.0, pb_v[1]), (pb_v[0], hall_d, pb_v[1]), (pa_v[0], hall_d, pa_v[1]), v_mat)
            # Concrete coping rib overhanging south gable (`弧形清水混凝土檐口压顶`, `sv_34`!)
            if not is_skylight:
                bh.beam((pa_v[0], -0.22, pa_v[1] + 0.14), (pb_v[0], -0.22, pb_v[1] + 0.14), 0.55, 0.28, m.bauhaus_coping)
        # Black steel skylight mullions along steep right-hand north-light slope (`sv_34`!)
        p_pk, p_ev = arch_xz[-2], arch_xz[-1]
        for ym_s in np.arange(2.5, hall_d - 1.5, 2.8):
            bh.beam((p_pk[0] + 0.04, float(ym_s), p_pk[1]), (p_ev[0] + 0.04, float(ym_s), p_ev[1]), 0.12, 0.14, m.steel_frame_blk)

        # South & North Red-Brick Gable Wall (`红砖山墙` + upper curved spandrel)
        for yg, flip_g in ((0.0, False), (hall_d, True)):
            # Lower rectangular brick wall `z in [0..z_eave]`
            bh.box((xb0 + 0.5 * bay_w, yg + (0.22 if not flip_g else -0.22), z_eave * 0.5), (bay_w, 0.44, z_eave), m.bauhaus_brick)
            # Upper curved parabolic brick gable triangle fan
            g_verts = [(xb0, yg, z_eave)] + [(px_a, yg, pz_a) for px_a, pz_a in arch_xz[1:-1]] + [(xb0 + bay_w, yg, z_eave)]
            c_idx = len(g_verts)
            g_verts.append((xb0 + 0.5 * bay_w, yg, z_eave))
            g_faces = []
            for gi in range(c_idx - 1):
                g_faces.append((c_idx, gi + 1, gi) if flip_g else (c_idx, gi, gi + 1))
            bh.mesh(g_verts, g_faces, m.bauhaus_brick)

        # Stepped red-brick pilaster + black cast-iron rainwater downpipe (`砖垛与黑色雨落管`, `sv_34`!)
        bh.box((xb0, -0.14, z_eave * 0.5), (0.68, 0.34, z_eave), m.bauhaus_brick)
        bh.cylinder((xb0 + 0.18, -0.34, 0.0), (xb0 + 0.18, -0.34, z_eave + 0.2), 0.075, m.steel_frame_blk, segments=8)

        # Signature Circular Bullseye Porthole Vent Window near Gable Peak (`山墙圆形牛眼窗`, `sv_34`!)
        cx_p = xb0 + 0.56 * bay_w
        cz_p = 9.45
        bh.cylinder((cx_p, -0.24, cz_p), (cx_p, 0.05, cz_p), 0.72, m.bauhaus_coping, segments=16)
        bh.cylinder((cx_p, -0.26, cz_p), (cx_p, -0.12, cz_p), 0.54, m.factory_glass, segments=16)

        # Ground-Floor Industrial Steel Windows (`3×4黑框多格工业钢窗`) or Gallery Portals (`sv_34`!)
        if kb == 0:
            # Left bay: `798创意店` gallery portal + 3 bright crimson café parasols & tables (`sv_34` left!)
            bh.box((xb0 + 0.52 * bay_w, -0.10, 2.25), (6.8, 0.35, 4.5), m.steel_frame_blk)
            bh.box((xb0 + 0.52 * bay_w, -0.05, 2.15), (6.2, 0.32, 4.1), m.factory_glass)
            bh.poster_quad((xb0 + 6.9, -0.28, 5.5), 7.4, 1.4, m.sign_798)
            for up_x, up_y in ((xb0 + 3.4, -3.2), (xb0 + 6.8, -3.6), (xb0 + 10.2, -3.1)):
                bh.cylinder((up_x, up_y, 0.0), (up_x, up_y, 2.55), 0.05, m.steel_frame_blk, segments=8)
                bh.cylinder((up_x, up_y, 2.35), (up_x, up_y, 2.95), 1.85, m.parasol_red, segments=12, r2=0.08)
                bh.box((up_x, up_y, 0.42), (1.1, 1.1, 0.78), m.steel_frame_blk)
        elif kb == 4:
            # Right bay: Wide gallery entrance (`艺术馆` signboard) + Contemporary bright orange-red stacked sculpture (`sv_34` right!)
            bh.box((xb0 + 0.52 * bay_w, -0.12, 2.4), (7.6, 0.40, 4.8), m.steel_frame_blk)
            bh.box((xb0 + 0.52 * bay_w, 0.05, 2.2), (6.8, 0.30, 4.4), m.yi_dark if hasattr(m, "yi_dark") else m.xiuchi_charcoal)
            bh.poster_quad((xb0 + 7.0, -0.28, 5.75), 8.4, 1.5, m.sign_798)
            # Contemporary bright orange-red stacked ribbon sculpture (`sv_34` right-center foreground!)
            sc = bh.child((xb0 - 1.2, -2.6, 0.0), 0.35)
            sc.box((0, 0, 0.32), (2.2, 1.6, 0.64), m.iron_rust)
            for ks in range(5):
                sc.box((0.12 * math.sin(ks), 0.0, 0.85 + ks * 0.52), (1.85 - ks * 0.14, 1.15, 0.38), m.art_orange, local_yaw=ks * 0.28)
        else:
            # Middle 3 bays: 3 tall black-steel multi-pane industrial grid windows per bay (`sv_34`!)
            for kw in range(3):
                wx_c = xb0 + (kw + 0.5) * (bay_w / 3.0)
                ww_g, wh_g, wz_c = 2.95, 3.65, 2.95
                bh.box((wx_c, -0.06, wz_c), (ww_g + 0.22, 0.20, wh_g + 0.22), m.steel_frame_blk)
                bh.box((wx_c, -0.03, wz_c), (ww_g, 0.14, wh_g), m.dazu_glass)
                for gm_x in (-0.74, 0.0, 0.74):
                    bh.box((wx_c + gm_x, -0.13, wz_c), (0.075, 0.14, wh_g), m.bauhaus_coping)
                for gm_z in (-1.1, -0.36, 0.36, 1.1):
                    bh.box((wx_c, -0.13, wz_c + gm_z), (ww_g, 0.14, 0.075), m.bauhaus_coping)
    bh.box((2.5 * bay_w, -0.14, z_eave * 0.5), (0.68, 0.34, z_eave), m.bauhaus_brick)

    # Flanking 798 Red-Brick Gallery Wing (east side), 46m Red-Brick Industrial Chimney & Crimson Steel Gantry Crane!
    a798.box((2844.0, 8058.0, 4.6), (18.0, 34.0, 9.2), m.bauhaus_brick)
    a798.box((2844.0, 8058.0, 9.8), (19.2, 35.0, 1.4), m.bauhaus_coping)
    a798.cylinder((2732.0, 8118.0, 0.15), (2732.0, 8118.0, 46.5), 2.85, m.bauhaus_brick, segments=20, r2=1.45)
    a798.cylinder((2732.0, 8118.0, 45.2), (2732.0, 8118.0, 46.8), 1.68, m.bauhaus_coping, segments=20)
    gc = a798.child((2738.0, 8054.0, 0.148), 0.0)
    for sy_g in (-9.0, 9.0):
        gc.beam((0.0, sy_g - 2.6, 0.0), (0.0, sy_g, 11.8), 0.55, 0.55, m.gantry_red)
        gc.beam((0.0, sy_g + 2.6, 0.0), (0.0, sy_g, 11.8), 0.55, 0.55, m.gantry_red)
    gc.beam((0.0, -11.5, 12.1), (0.0, 11.5, 12.1), 0.95, 1.15, m.gantry_red)

    # =========================================================================
    # 5. SE 5TH RING · YIZHUANG RONGJINGDONGJIE RED-LOUVER STATION & DAZU PLAZA
    #    (`亦庄荣京东街高架站与大族广场`, `refs/BJ/bj_92237740.jpg` & `bj_92237742.jpg` 1:1!)
    # =========================================================================
    yz = ir.batch("五环地标_亦庄荣京东街红色格栅高架站与大族广场_YizhuangRongjing")
    # Bearing 147.8° CW from North -> ENU yaw = -57.8° (-1.0088 rad) along Hongda Middle Rd!
    yz_yaw = math.radians(-57.8)
    st = yz.child((4356.0, -13166.1, 0.0), yz_yaw)
    st_L, st_W, st_H = 122.0, 22.8, 17.2

    # 7-step grey granite forecourt stairs & plinth (`Z = 0..1.05 m`, `bj_92237740.jpg` foreground!)
    for ks in range(7):
        s_pad = (7 - ks) * 0.52
        st.box((0.0, 0.0, (ks + 0.5) * 0.15), (st_L + 2.0 * s_pad, st_W + 2.0 * s_pad, 0.15), m.causeway_stone)

    # Recessed dark-red structural box + dark glazed concourse portals & vertical slit ribbon windows (`bj_92237740.jpg`!)
    # Leave central 11.0m-wide x 7.2m-tall portal opening (`Z = 6.2..13.4 m`) for the Yizhuang Line viaduct & subway train!
    for side_y in (-1.0, 1.0):
        yc_w = side_y * (st_W * 0.5 - 2.6)
        st.box((0.0, yc_w, 8.9), (st_L - 1.2, 5.0, st_H - 1.0), m.yizhuang_red_dark)
        # Vertical staggered slit windows along upper station sides (`bj_92237740.jpg`!)
        for xw_s in np.arange(-52.0, 54.0, 6.4):
            st.box((float(xw_s), side_y * (st_W * 0.5 - 0.05), 11.8), (1.45, 0.22, 6.8), m.factory_glass)
    # Top roof soffit bridging over the viaduct portal (`Z = 13.4..17.2 m`) + ground concourse portal under viaduct (`Z = 1.05..6.2 m`)
    st.box((0.0, 0.0, 15.3), (st_L - 0.6, st_W - 0.6, 3.8), m.yizhuang_red_dark)
    st.box((0.0, 0.0, 3.6), (st_L - 8.0, 12.2, 5.1), m.dazu_podium_dark)

    # 3D Terracotta-Red Vertical Aluminum Louver Fins (`砖红色密集竖向铝格栅` + lower flared skirt `bj_92237740.jpg` 1:1!)
    for side_y in (-1.0, 1.0):
        y_face = side_y * (st_W * 0.5 + 0.16)
        for xl_f in np.arange(-st_L * 0.5 + 0.4, st_L * 0.5, 0.92):
            # Upper vertical louver fin (`Z = 7.4..17.2 m`)
            st.box((float(xl_f), y_face, 12.3), (0.20, 0.36, 9.8), m.yizhuang_red_louver)
            # Signature angled outward louver skirt (`Z = 3.8..7.4 m`, flaring outward by 0.85m!)
            st.beam((float(xl_f), y_face, 7.4), (float(xl_f), y_face + side_y * 0.85, 3.8), 0.36, 0.20, m.yizhuang_red_louver)
            # Ground-level louver pilasters flanking entrance doors (`Z = 1.05..3.8 m`)
            if abs(xl_f + 42.0) > 7.5 and abs(xl_f - 42.0) > 7.5:
                st.box((float(xl_f), y_face + side_y * 0.45, 2.42), (0.20, 0.36, 2.75), m.yizhuang_red_louver)

    for end_s in (-1.0, 1.0):
        x_end = end_s * (st_L * 0.5 + 0.16)
        for yl_f in np.arange(-st_W * 0.5 + 0.4, st_W * 0.5, 0.88):
            if abs(yl_f) > 5.6:
                st.box((x_end, float(yl_f), 9.1), (0.36, 0.20, 16.1), m.yizhuang_red_louver)
            else:
                # Portal lintel red vertical louvers above viaduct opening (`Z = 13.4..17.2 m`)
                st.box((x_end, float(yl_f), 15.3), (0.36, 0.20, 3.8), m.yizhuang_red_louver)

    # Illuminated Blue `荣京东街站` Station Header Sign above NW & SE Viaduct Portals (`bj_92237740.jpg` 1:1!)
    uv01 = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
    st.quad(
        (-st_L * 0.5 - 0.38, 4.6, 13.65),
        (-st_L * 0.5 - 0.38, -4.6, 13.65),
        (-st_L * 0.5 - 0.38, -4.6, 15.85),
        (-st_L * 0.5 - 0.38, 4.6, 15.85),
        m.sign_rongjing,
        loop_uvs=uv01,
    )
    st.quad(
        (st_L * 0.5 + 0.38, -4.6, 13.65),
        (st_L * 0.5 + 0.38, 4.6, 13.65),
        (st_L * 0.5 + 0.38, 4.6, 15.85),
        (st_L * 0.5 + 0.38, -4.6, 15.85),
        m.sign_rongjing,
        loop_uvs=uv01,
    )

    # Yizhuang Line Fluted Concrete Elevated Viaduct (`Z = 6.4..8.6 m`, `580 m` span) + 6-Car Silver-Magenta Subway Train!
    st.box((0.0, 0.0, 7.15), (580.0, 10.2, 1.50), m.viaduct_fluted)
    for side_v in (-1.0, 1.0):
        yv_p = side_v * 5.15
        st.box((0.0, yv_p, 8.22), (580.0, 0.42, 1.28), m.viaduct_fluted)
        # 3 Horizontal Sculpted Acoustic Parapet Ribs (`三条横向凹凸装饰线`, `bj_92237740.jpg` 1:1!)
        for zr_v in (7.82, 8.24, 8.66):
            st.box((0.0, yv_p + side_v * 0.24, zr_v), (580.0, 0.14, 0.16), m.viaduct_fluted)
    for xp_v in (-256.0, -224.0, -192.0, -160.0, -128.0, -96.0, 96.0, 128.0, 160.0, 192.0, 224.0, 256.0):
        # Skip Rongjing East St carriageway (`xp_v ~ -75..-55`)
        st.box((xp_v, 0.0, 3.2), (2.4, 5.6, 6.4), m.bigair_conc)
        st.cylinder((xp_v + 1.28, 2.6, 0.0), (xp_v + 1.28, 2.6, 6.5), 0.11, m.bridge_arch_white, segments=8)

    # 6-Car Beijing Subway Yizhuang Line Train (`银白车身+桃红腰线列车驶入荣京东街站东南口`, `bj_92237740.jpg` 1:1!)
    for kc_t in range(6):
        xt_c = 22.0 + kc_t * 19.6  # Gliding NW right into the SE red-louver portal (`+61 m`)!
        st.box((xt_c, 2.35, 9.75), (18.9, 2.85, 3.15), m.train_silver)
        # Hot-magenta Yizhuang Line upper roof ribbon & mid waist stripe
        st.box((xt_c, 2.35, 11.18), (18.95, 2.92, 0.34), m.train_magenta)
        st.box((xt_c, 2.35, 9.22), (18.95, 2.92, 0.22), m.train_magenta)
        # Dark tinted passenger windows & silver doors on both sides
        for xw_t in np.arange(-7.2, 7.6, 2.4):
            for wy_s in (0.90, 3.80):
                st.box((xt_c + float(xw_t), wy_s, 10.05), (1.65, 0.08, 1.25), m.dazu_podium_dark)

    # Dazu Plaza (`大族广场`, `(4276.0, -13295.0)`) Faceted Twin Blue-Grey Glass Towers with Horizontal Louver Fins (`bj_92237740.jpg`!)
    def _build_dazu_faceted_tower(cx_d: float, cy_d: float, h_d: float, yaw_d: float, scale_xy: float = 1.0) -> None:
        tw = yz.child((cx_d, cy_d, 0.0), yaw_d)
        # Butterfly / folded-wing polygonal floorplate matching the notched twin-wing towers in `bj_92237740.jpg`!
        fp = [
            (-26.0 * scale_xy, -16.0 * scale_xy),
            (-4.0 * scale_xy, -12.0 * scale_xy),
            (4.0 * scale_xy, -17.5 * scale_xy),
            (27.0 * scale_xy, -13.0 * scale_xy),
            (24.0 * scale_xy, 15.0 * scale_xy),
            (3.0 * scale_xy, 11.5 * scale_xy),
            (-5.0 * scale_xy, 16.5 * scale_xy),
            (-25.0 * scale_xy, 12.5 * scale_xy),
        ]
        tw.prism(fp, 0.0, h_d, m.dazu_glass)
        # Signature serrated horizontal sunshade louver fins (`横向银灰遮阳百叶锯齿棱边`, `bj_92237740.jpg`!)
        for z_fin in np.arange(18.0, h_d - 1.0, 3.8):
            for p0_f, p1_f in zip(fp, fp[1:] + fp[:1]):
                tw.beam((p0_f[0] * 1.018, p0_f[1] * 1.018, float(z_fin)), (p1_f[0] * 1.018, p1_f[1] * 1.018, float(z_fin)), 0.55, 0.22, m.dazu_louver)

    _build_dazu_faceted_tower(4286.0, -13245.0, 146.0, yz_yaw + 0.18, 1.02)
    _build_dazu_faceted_tower(4348.0, -13328.0, 122.0, yz_yaw - 0.14, 0.94)
    # Dark curved-glass Dazu Plaza Mall Podium + Silver Circular Arch Entrance (`bj_92237740.jpg` lower-left!)
    mp = yz.child((4342.0, -13228.0, 0.0), yz_yaw)
    mp.box((0.0, -28.0, 11.5), (96.0, 38.0, 23.0), m.dazu_podium_dark)
    for zp_b in (6.5, 11.5, 16.5, 21.5):
        mp.box((0.0, -28.0, zp_b), (96.6, 38.6, 0.28), m.dazu_louver)
    mp.cylinder((-48.4, -18.0, 4.2), (-47.2, -18.0, 4.2), 5.8, m.train_silver, segments=24)
    mp.cylinder((-48.6, -18.0, 4.2), (-47.0, -18.0, 4.2), 4.9, m.dazu_podium_dark, segments=24)

    # GR Plaza White-Framed Glass Office Twin Towers (`bj_92237742.jpg` right background!)
    for gx_t, gy_t, gh_t in ((4228.0, -13192.0, 108.0), (4182.0, -13248.0, 102.0)):
        grt = yz.child((gx_t, gy_t, 0.0), yz_yaw)
        grt.box((0, 0, gh_t * 0.5), (34.0, 28.0, gh_t), m.dazu_glass)
        for sx_g in (-16.8, -5.6, 5.6, 16.8):
            grt.box((sx_g, 14.2, gh_t * 0.5), (0.9, 0.6, gh_t), m.bridge_arch_white)
            grt.box((sx_g, -14.2, gh_t * 0.5), (0.9, 0.6, gh_t), m.bridge_arch_white)
        grt.box((0, 0, gh_t - 1.2), (35.0, 29.0, 2.4), m.bridge_arch_white)

    # Cantilevered Galvanized Traffic Gantry with Blue `宏达中路` Road Sign (`bj_92237742.jpg` foreground!)
    gt = yz.child((4316.5, -13082.0, 0.145), yz_yaw + math.pi * 0.5)
    gt.cylinder((0, 0, 0), (0, 0, 6.8), 0.18, m.bigair_steel, segments=10)
    gt.beam((0, 0, 6.3), (8.5, 0, 6.3), 0.24, 0.24, m.bigair_steel)
    gt.poster_quad((4.8, -0.16, 6.15), 3.2, 1.6, m.sign_hongda)


def build_beijing_fifth_ring_streetscapes(
    ir_st: DistrictIR,
    sp: GuomaoSitePlan,
    m_st: SimpleNamespace,
    tree_groups: Dict[str, List[str]],
    veh_groups: Dict[str, List[str]],
    gfx: Dict[str, str],
    camera_eyes_xy: Sequence[Tuple[float, float]],
) -> List[Tuple[float, float, float, float]]:
    """Stage 1B: Compiles 10 Major 5th-Ring Interchange Flyovers & Curated Hero Trees/Vehicles across all 5th-Ring Precincts."""
    bridge_cars: List[Tuple[float, float, float, float]] = []

    def _safe_cam(x: float, y: float, r: float = 5.5) -> bool:
        return all(math.hypot(x - cx, y - cy) >= r for cx, cy in camera_eyes_xy)

    # 1. 10 Major Beijing 5th-Ring Road (`S50`) Multi-Level Interchange Flyovers (`98.6 km` Ring Closure!)
    ir_st.category = "03_Guomao_Overpass"
    flyovers_5th = [
        ("五环立交_远通桥京通东五环跨线桥_YuantongBridge", [(7210.0, -820.0), (7210.0, -20.0)], 8.4, 25.0),
        ("五环立交_平房桥东五环跨线桥_PingfangBridge", [(6850.0, 1450.0), (6780.0, 2250.0)], 8.2, 25.0),
        ("五环立交_五元桥京顺北五环跨线桥_WuyuanBridge", [(3320.0, 9520.0), (2820.0, 10180.0)], 8.6, 25.5),
        ("五环立交_仰山桥北五环奥森跨线桥_YangshanBridge", [(-6280.0, 12310.0), (-5480.0, 12310.0)], 8.2, 25.5),
        ("五环立交_箭亭桥八达岭北五环跨线桥_JiantingBridge", [(-9650.0, 12260.0), (-8850.0, 12280.0)], 8.4, 25.5),
        ("五环立交_香泉桥西北五环跨线桥_XiangquanBridge", [(-18950.0, 9650.0), (-18350.0, 10150.0)], 8.2, 24.5),
        ("五环立交_晋元桥阜石西五环跨线桥_JinyuanBridge", [(-21390.0, 1320.0), (-21390.0, 2120.0)], 8.4, 25.0),
        ("五环立交_衙门口石景山路西五环桥_YamenkouBridge", [(-21460.0, -880.0), (-21460.0, -80.0)], 8.4, 25.0),
        ("五环立交_宛平桥京港澳西南五环桥_WanpingBridge", [(-20450.0, -7680.0), (-20150.0, -7020.0)], 8.2, 24.5),
        ("五环立交_西红门南五环跨线桥_XihongmenBridge", [(-10150.0, -14880.0), (-9350.0, -14880.0)], 8.4, 25.0),
        ("五环立交_亦庄桥京沪南五环跨线桥_YizhuangBridge", [(1320.0, -11480.0), (2040.0, -10920.0)], 8.4, 25.0),
    ]
    for fnm, fpts, fz, fw in flyovers_5th:
        L = math.hypot(fpts[1][0] - fpts[0][0], fpts[1][1] - fpts[0][1])
        bridge_cars.extend(
            _extrude_viaduct_ribbon(
                ir_st,
                fnm,
                _height_span_samples(fpts, 35.0, 185.0, L - 185.0, L - 35.0, z_peak=fz, step_m=16.0),
                deck_width=fw,
                girder_depth=1.76,
                m=m_st,
                pier_every_m=38.0,
                twin_piers=True,
                lanes_each_way=3,
            )
        )

    # 2. Botanical Trees, Willows & Forest Canopies at All 5th-Ring Hero Camera Precincts!
    rng = random.Random(202660)
    willows = tree_groups.get("willow") or tree_groups["sophora"]
    sophoras = tree_groups["sophora"]
    pines = tree_groups.get("pine") or tree_groups["ash"]

    # 2A. Shougang Qunming Lake Weeping Willows (`sv_32` left!) & Xiuchi North Rd Trees + Hero SUVs (`sv_31`!)
    for wy_q in np.arange(-45.0, 165.0, 16.0):
        wx_q = -26486.0 + rng.uniform(-3.0, 3.0)
        if _safe_cam(wx_q, float(wy_q), 6.0):
            ir_st.add_instance(rng.choice(willows), (wx_q, float(wy_q), 0.14), rng.uniform(0, math.tau), rng.uniform(0.95, 1.22))
    for wx_xc in (-26336.0, -26322.0, -26302.0, -26286.0):
        if _safe_cam(wx_xc, 1054.0, 5.5):
            ir_st.add_instance(rng.choice(tree_groups["ash"]), (wx_xc, 1054.0, 0.145), rng.uniform(0, math.tau), 0.96)
    # Parked black SUV & white compact car along Xiuchi North Rd curb (`sv_31` foreground!)
    for c_p, c_pos, c_yaw in (
        ("car_cc0_black_sedan", (-26324.5, 1062.2, 0.0), 0.02),
        ("car_cc0_white_suv", (-26304.0, 1061.8, 0.0), 0.02),
    ):
        if _safe_cam(c_pos[0], c_pos[1], 6.5):
            ir_st.add_instance(c_p, c_pos, c_yaw, 1.0, tag="ground_traffic")

    # 2B. Summer Palace East Causeway Weeping Willows (`sv_33` foreground!) & Longevity Hill Pine/Cypress Forest!
    for wy_sp in (9131.0, 9172.0, 9188.0, 9204.0, 9112.0, 9066.0, 9050.0):
        if _safe_cam(-15545.8, wy_sp, 4.2):
            ir_st.add_instance(rng.choice(willows), (-15545.8, wy_sp, 0.42), rng.uniform(0, math.tau), 0.84)
    # Forest canopy across Longevity Hill (`万寿山松柏林`, avoiding Foxiangge central stone axis `X in [-16132, -16062]`)
    for hx_l in np.arange(-16420.0, -15760.0, 24.0):
        if -16134.0 < hx_l < -16060.0:
            continue
        for hy_l in np.arange(9575.0, 9890.0, 24.0):
            u_el = math.hypot((hx_l - (-16095.0)) / 470.0, (hy_l - 9768.0) / 215.0)
            if u_el < 0.90:
                hz_l = 59.5 * (0.5 * (1.0 + math.cos(math.pi * u_el))) ** 1.15 - 0.6
                ir_st.add_instance(rng.choice(pines + sophoras), (float(hx_l), float(hy_l), max(0.2, hz_l)), rng.uniform(0, math.tau), rng.uniform(1.15, 1.65))

    # 2C. 798 Art Zone Shade Trees (flanking east & south edge of brick plaza, `sv_34` right!)
    for tx_7, ty_7 in ((2832.0, 8076.0), (2842.0, 8064.0), (2742.0, 8022.0), (2848.0, 8024.0)):
        if _safe_cam(tx_7, ty_7, 6.0):
            ir_st.add_instance(rng.choice(sophoras), (tx_7, ty_7, 0.148), rng.uniform(0, math.tau), 1.10)

    # 2D. Yizhuang Rongjingdongjie Station Lush Sophora Street Trees, White Lotus Guardrails & Shared Bikes (`bj_92237740/42.jpg`!)
    yz_yaw = math.radians(-57.8)
    ca_y, sa_y = math.cos(yz_yaw), math.sin(yz_yaw)
    # Lush Sophora trees flanking the SW side of viaduct (`bj_92237740.jpg` left!) while keeping NE portal sightline 100% open!
    for d_along in (-98.0, -84.0, -72.0, 74.0, 88.0, 104.0):
        lat_choices = (-18.5, 18.5) if d_along < 0 else (-18.5,)
        for d_lat in lat_choices:
            tx_y = 4356.0 + d_along * ca_y - d_lat * sa_y
            ty_y = -13166.1 + d_along * sa_y + d_lat * ca_y
            if _safe_cam(tx_y, ty_y, 5.5):
                ir_st.add_instance(rng.choice(sophoras), (tx_y, ty_y, 0.145), rng.uniform(0, math.tau), 1.18)
    # Beijing white lotus bike-lane guardrails along Rongjing East St & Hongda Middle Rd (`bj_92237742.jpg` foreground!)
    for g_off in np.arange(-115.0, -68.0, 3.2):
        gx_y = 4356.0 + float(g_off) * ca_y - (-9.5) * sa_y
        gy_y = -13166.1 + float(g_off) * sa_y + (-9.5) * ca_y
        if _safe_cam(gx_y, gy_y, 4.5):
            ir_st.add_instance("bj_guardrail", (gx_y, gy_y, 0.0), yz_yaw, 1.0)

    return bridge_cars
