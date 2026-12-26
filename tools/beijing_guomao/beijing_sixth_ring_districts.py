"""
Clean-Room Beijing 6th-Ring Road (`六环路 G4501 · 187.6 km 全闭合`, `2,862 km²`) Landmark Districts,
Grand Canal & Wenyu River Waterways, BCIA Terminal 3 Airliner Fleet, Lugou Bridge & Wanping Fortress,
and 6th-Ring Multi-Level Interchange Flyovers (`beijing_sixth_ring_districts.py` v7.0).

Anchored on exact real-world OSM footprints in the unified Guomao ENU frame (`ORIGIN = 39.9105°N, 116.4565°E`):
  1. East 6th Ring · Beijing Municipal Administrative Center (`北京城市副中心 · 通州`, `refs/BJ_6TH_RING/tongzhou_*` 1:1):
       - Urban Green Heart Three Cultural Icons (`城市绿心三大文化建筑`):
           * Grand Canal Museum of Beijing (`北京大运河博物馆“运河之舟”`, `way/1130934228`, `(21725.2, -3386.5)`):
             stepped charcoal-granite ark hull + twin soaring parabolic white sail canopies (`tongzhou_bmc_116912115.jpg`)
           * Beijing City Library (`北京城市图书馆“森林书苑”`, `way/1151193750`, `(21527.3, -3042.5)`):
             16m ultra-clear glass curtain-wall hall + 36 3D branching ginkgo-tree columns & floating ginkgo timber roof
           * Beijing Performing Arts Center (`北京艺术中心“文化粮仓”`, `way/1151193751`, `(21847.8, -2744.7)`):
             stepped river terrace + 3 folded silver-champagne anodized-aluminum granary shells facing North Canal
       - North Grand Canal (`北运河`) wide reflective waterway, stone embankment, & curved white steel-arch bridge
       - Five-Rivers Confluence (`五河交汇`): 56m 13-eave octagonal Liao-dynasty Randeng Pagoda (`燃灯塔`, `way/675902182`,
         `(17363.1, 445.8)`, `tongzhou_randeng_88899549.jpg`), glazed ornamental `运河文化广场` archway (`tongzhou_bmc_88899573.jpg`),
         and Canal Business District supertall glass towers (`运河商务区新光大中心`, `way/691433324`, `(16921.1, 511.1)`)
       - Universal Beijing Resort (`北京环球度假区`, `way/867200072`, `(18526.4, -6414.9)`, `universal_bj_109330715.jpg`):
         Spanish-Revival Universal Studios Grand Hotel + golden rotating UNIVERSAL globe plaza
  2. NE 6th Ring · Beijing Capital International Airport Terminal 3 (`北京首都国际机场 T3`, `refs/BJ_6TH_RING/bcia_t3_*` 1:1):
       - Norman Foster `2.9 km` Y-shaped double-curved golden-copper dragon-scale shell roof with triangular skylights
         (`T3C way/931666899` + `T3D way/931666900` + `T3E`), inclined Chinese-red steel columns & cable glass curtain wall
       - Elliptical glass turtle-shell GTC (`way/121364869`, `(13091.8, 15678.5)`), elevated departures viaduct,
         APM Airport Express train (`bcia_t3_181389889.jpg`), 98.3m ATC control tower, 3.8km Runway 36R/18L,
         concrete apron with yellow taxiway lines, jetbridges & 8 widebody Air China passenger airliners (`bcia_t3_62633945.jpg`)
  3. SW 5th/6th Ring · Lugou Bridge & Wanping Fortress (`卢沟桥与宛平城`, `refs/BJ_6TH_RING/lugou_bridge_*` 1:1):
       - `266.5 m` 11-arch white-marble Lugou Bridge (`卢沟桥`) spanning Yongding River (`永定河`), upstream triangular
         cutwaters (`分水尖`), 280 carved marble balustrades with 3D stone lions (`卢沟石狮`), and 4-pillar carved-marble
         `卢沟晓月` imperial stele pavilion (`lugou_bridge_86766444.jpg`)
       - Ming-dynasty Wanping Fortress (`宛平城`, `way/993311561`, `(-19934.8, -6977.5)`): crenellated grey-brick walls,
         semicircular West Gate barbican (`瓮城`) & double-eave `威严门` watchtower
  4. North 6th Ring · Changping Future Science City (`昌平未来科学城与温榆河大桥`, `(-3303.2, 20187.6)`):
       - Wenyu River (`温榆河`) ecological waterway, sculpted white spatial steel-arch bridge & 4 waterfront R&D towers
  5. Complete 187.6 km Beijing 6th Ring Road (`G4501`) 11 Multi-Level Interchange Flyovers & G4501 Green Expressway Gantries!
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import Dict, List, Sequence, Tuple

import numpy as np

from bridges_and_streets import _extrude_viaduct_ribbon, _height_span_samples
from ir_model import DistrictIR, TransformScope
from siteplan_osm import GuomaoSitePlan


def _create_sixth_ring_palette(ir: DistrictIR, gfx: Dict[str, str]) -> SimpleNamespace:
    return SimpleNamespace(
        # Tongzhou BMC & Grand Canal (`tongzhou_bmc_116912115.jpg`, `tongzhou_randeng_88899549.jpg`)
        sail_white=ir.mat("六环·大运河博物馆白帆双曲膜顶", "#f2f3ef", kind="paint", rough=0.30, metal=0.14),
        sail_rib=ir.mat("六环·大运河博物馆香槟钢桅杆", "#c8b394", kind="metal", rough=0.32, metal=0.72),
        ark_granite_dark=ir.mat("六环·大运河博物馆深灰条石船体", "#52565c", kind="granite_02", rough=0.62, tile_m=2.6),
        ark_granite_mid=ir.mat("六环·大运河博物馆浅灰横纹石材", "#7c8086", kind="stone", rough=0.58, tile_m=2.4),
        granary_champagne=ir.mat("六环·北京艺术中心文化粮仓阳极铝板", "#c6b7a2", kind="metal", rough=0.34, metal=0.68),
        granary_slat=ir.mat("六环·北京艺术中心暖金格栅内衬", "#9e7c52", kind="metal", rough=0.42, metal=0.54),
        ginkgo_timber=ir.mat("六环·城市图书馆银杏叶片暖木吊顶", "#b68856", kind="plaster", rough=0.52, tile_m=2.2),
        ginkgo_column=ir.mat("六环·城市图书馆银杏树状巨柱", "#d6cfc2", kind="concrete", rough=0.48, tile_m=2.5),
        lib_clear_glass=ir.mat("六环·城市图书馆16米超白折面幕墙", "#acc8d8", kind="storefront_glass", rough=0.025),
        bmc_plaza=ir.mat("六环·副中心三大建筑浅米花岗岩广场", "#cbc7be", kind="granite_02", rough=0.58, tile_m=2.8),
        bmc_glass_tower=ir.mat("六环·运河商务区新光大超白蓝幕墙", "#385b7c", kind="curtain_glass", rough=0.05, metal=0.64),
        pagoda_brick=ir.mat("六环·通州燃灯塔辽代古砖褐红", "#6e463a", kind="brick", rough=0.78, tile_m=1.6),
        pagoda_eave=ir.mat("六环·通州燃灯塔十三层青灰瓦檐", "#3d4044", kind="roof", rough=0.68, tile_m=1.4),
        paifang_blue=ir.mat("六环·运河文化广场彩绘牌楼宝蓝", "#1d4b9c", kind="paint", rough=0.42),
        paifang_gold=ir.mat(
            "六环·运河牌楼皇家明黄琉璃瓦",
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
        canal_water=ir.mat("六环·北运河与永定河宽阔河面", "#18333f", kind="water", rough=0.03),
        ubr_stucco=ir.mat("六环·环球影城大酒店西班牙米黄砂浆", "#e4d3b4", kind="plaster", rough=0.66, tile_m=2.6),
        ubr_tile_red=ir.mat("六环·环球影城大酒店陶红筒瓦", "#9e422c", kind="roof", rough=0.62, tile_m=1.8),
        ubr_gold=ir.mat("六环·环球度假区旋转地球金球", "#dfb24a", kind="metal", rough=0.20, metal=0.90),
        # Capital Airport T3 (`bcia_t3_156984051.jpg`, `181389889.jpg`, `62633945.jpg`)
        t3_dragon_roof=ir.mat(
            "六环·首都机场T3金铜巨龙三角天窗屋顶",
            "#ffffff",
            kind="authored_pbr",
            rough=1.0,
            metal=1.0,
            tile_m=28.0,
            authored_uv=True,
            world_uv_tile=True,
            bc_path=gfx["gfx_t3_dragon_roof_bc"],
            nor_path=gfx["gfx_t3_dragon_roof_n"],
            orm_path=gfx["gfx_t3_dragon_roof_orm"],
        ),
        t3_soffit_red=ir.mat("六环·首都机场T3中国红斜柱与挑檐", "#b62624", kind="paint", rough=0.34, metal=0.32),
        t3_soffit_gold=ir.mat("六环·首都机场T3暖金穿孔吊顶条板", "#d49b4b", kind="metal", rough=0.36, metal=0.58),
        t3_glass=ir.mat("六环·首都机场T3拉索斜向高透幕墙", "#5c7f98", kind="curtain_glass", rough=0.045, metal=0.55),
        apron_concrete=ir.mat("六环·首都机场空侧机坪浅灰道面", "#b9b8b2", kind="concrete", rough=0.76, tile_m=6.0),
        runway_asphalt=ir.mat("六环·首都机场3800米跑道深灰道面", "#484a4e", kind="asphalt", rough=0.82, tile_m=6.0),
        taxi_yellow=ir.mat("六环·首都机场机坪滑行引导黄线", "#e2b226", kind="paint", rough=0.50),
        runway_white=ir.mat("六环·首都机场跑道琴键白标线", "#eceee8", kind="paint", rough=0.52),
        plane_white=ir.mat("六环·国航宽体客机亮白机身漆", "#f3f4f6", kind="car_paint", rough=0.14, metal=0.12),
        plane_red=ir.mat("六环·国航宽体客机凤凰红尾翼与腰线", "#c41e24", kind="car_paint", rough=0.16, metal=0.12),
        plane_blue=ir.mat("六环·宽体客机深蓝航司涂装", "#1d4b8f", kind="car_paint", rough=0.16, metal=0.14),
        plane_alloy=ir.mat("六环·客机引擎进气唇口钛银合金", "#9aa0a6", kind="metal", rough=0.26, metal=0.86),
        plane_dark=ir.mat("六环·客机风挡与起落架轮胎深黑", "#1c1e22", kind="plain", rough=0.45),
        # Lugou Bridge & Wanping Fortress (`lugou_bridge_86766511.jpg`, `86766444.jpg`)
        lugou_marble=ir.mat("六环·卢沟桥汉白玉望柱石狮与券脸", "#ddd8cc", kind="granite_02", rough=0.56, tile_m=1.8),
        lugou_flagstone=ir.mat("六环·卢沟桥沧桑青白条石桥面", "#9a968c", kind="stone", rough=0.72, tile_m=2.0),
        wanping_brick=ir.mat("六环·宛平城明代青灰城砖", "#65686c", kind="brick", rough=0.82, tile_m=2.2),
        wanping_red=ir.mat("六环·宛平城威严门城楼朱红柱墙", "#8c2822", kind="plaster", rough=0.66, tile_m=2.2),
        # Future Science City & Signage
        bridge_white=ir.mat("六环·未来科学城与大运河纯白钢拱", "#eef0ec", kind="paint", rough=0.28, metal=0.40),
        warm_glow=ir.mat("六环·文化场馆与航站楼室内暖白漫射光", "#ffe4b5", kind="lantern_glow", rough=0.22, emit=1.55),
        sign_t3=ir.mat(
            "六环·首都国际机场3号航站楼门楣字牌",
            "#ffffff",
            kind="authored_emissive",
            rough=0.18,
            emit=1.25,
            authored_uv=True,
            bc_path=gfx["gfx_sign_bcia_t3_bc"],
        ),
        sign_bmc=ir.mat(
            "六环·北京城市副中心大运河博物馆门楣牌",
            "#ffffff",
            kind="authored_emissive",
            rough=0.18,
            emit=1.20,
            authored_uv=True,
            bc_path=gfx["gfx_sign_tongzhou_bmc_bc"],
        ),
        stele_lugou=ir.mat(
            "六环·乾隆御笔卢沟晓月汉白玉石碑",
            "#ffffff",
            kind="authored_pbr",
            rough=0.56,
            metal=0.0,
            authored_uv=True,
            bc_path=gfx["gfx_stele_lugou_xiaoyue_bc"],
        ),
        sign_g4501=ir.mat(
            "六环·G4501北京六环路国家高速门架牌",
            "#ffffff",
            kind="authored_pbr",
            rough=0.34,
            metal=0.10,
            authored_uv=True,
            bc_path=gfx["gfx_sign_g4501_ring6_bc"],
        ),
    )


def _add_widebody_airliner(parent: TransformScope, pos: Tuple[float, float, float], yaw: float, m: SimpleNamespace, livery_red: bool = True) -> None:
    """Builds a high-recognition 68m widebody twin-aisle jetliner (A330/B777 class) on landing gear with engines & tail fin."""
    ac = parent.child(pos, yaw)
    stripe_mat = m.plane_red if livery_red else m.plane_blue
    # Fuselage barrel (`Z_center = 4.6m`, radius `3.05m`, length `58m`) + nose radome cone + tailcone
    ac.cylinder((-22.0, 0.0, 4.6), (22.0, 0.0, 4.6), 3.05, m.plane_white, segments=18)
    ac.cylinder((22.0, 0.0, 4.55), (30.2, 0.0, 4.15), 3.05, m.plane_white, segments=16, r2=0.45)
    ac.cylinder((-22.0, 0.0, 4.65), (-32.5, 0.0, 5.45), 3.05, m.plane_white, segments=16, r2=0.55)
    # Airline cheatline waist ribbon + cockpit dark wraparound windshield + cabin window strip
    ac.box((0.5, 0.0, 4.85), (46.0, 6.18, 0.42), stripe_mat)
    ac.box((26.2, 0.0, 5.35), (3.4, 3.2, 0.95), m.plane_dark)
    # Swept main wings (`span = 62m`, swept back `28 deg`) + upturned winglets
    for s_y in (-1.0, 1.0):
        ac.beam((3.5, s_y * 2.8, 3.85), (-11.5, s_y * 30.5, 5.35), 6.2, 0.55, m.plane_white)
        ac.beam((-11.5, s_y * 30.5, 5.35), (-13.2, s_y * 31.4, 7.85), 1.6, 0.24, stripe_mat)
        # Underwing high-bypass turbofan engine nacelle + titanium intake lip (`r = 1.65m`)
        ey = s_y * 10.6
        ac.cylinder((-2.6, ey, 2.55), (3.6, ey, 2.65), 1.62, m.plane_white, segments=16)
        ac.cylinder((3.6, ey, 2.65), (4.25, ey, 2.66), 1.64, m.plane_alloy, segments=16, r2=1.42)
        ac.cylinder((3.3, ey, 2.65), (4.1, ey, 2.66), 1.25, m.plane_dark, segments=14)
        ac.beam((0.8, ey, 3.95), (1.8, ey, 3.45), 0.55, 1.1, m.plane_alloy)
        # Horizontal stabilizer tailplane
        ac.beam((-27.5, s_y * 1.2, 5.35), (-32.2, s_y * 10.4, 5.85), 3.4, 0.32, m.plane_white)
    # Tall swept Vertical Stabilizer Tail Fin (`Z = 5.4..17.2m`) in Air China Crimson / Airline Blue!
    fin_pts = [(-22.5, 0.0, 7.2), (-31.8, 0.0, 17.2), (-34.6, 0.0, 17.0), (-31.5, 0.0, 5.5)]
    ac.box((-28.5, 0.0, 11.4), (7.6, 0.38, 11.2), stripe_mat)
    ac.beam((-24.2, 0.0, 6.8), (-31.6, 0.0, 16.9), 0.42, 3.2, stripe_mat)
    # Nose & twin main bogie landing gear touching apron `Z = 0.0`!
    ac.cylinder((23.5, 0.0, 0.55), (23.5, 0.0, 2.2), 0.18, m.plane_alloy, segments=8)
    ac.cylinder((23.5, -0.45, 0.52), (23.5, 0.45, 0.52), 0.52, m.plane_dark, segments=12)
    for s_y in (-4.4, 4.4):
        ac.cylinder((-1.8, s_y, 0.68), (-1.8, s_y, 3.6), 0.24, m.plane_alloy, segments=8)
        for dx_w in (-0.85, 0.85):
            ac.cylinder((-1.8 + dx_w, s_y - 0.65, 0.68), (-1.8 + dx_w, s_y + 0.65, 0.68), 0.68, m.plane_dark, segments=12)


def build_beijing_sixth_ring_landmarks(ir: DistrictIR, gfx: Dict[str, str]) -> None:
    """Compiles all 4 Major Beijing 6th-Ring Landmark Precincts in exact unified Guomao ENU meters."""
    m = _create_sixth_ring_palette(ir, gfx)

    # Suppress exact OSM building polygons replaced by our custom 3D architectural landmarks
    for wid in (1130934228, 1151193750, 1151193751, 675902182, 691433324, 867200072, 931666899, 931666900, 121364869, 993311561):
        ir.skip_osm_way(wid)

    ir.exclude_footprint([(21320.0, -3620.0), (22260.0, -3620.0), (22260.0, -2460.0), (21320.0, -2460.0)], pad_m=8.0)
    ir.exclude_footprint([(16780.0, 340.0), (17460.0, 340.0), (17460.0, 680.0), (16780.0, 680.0)], pad_m=6.0)
    ir.exclude_footprint([(18380.0, -6620.0), (18720.0, -6620.0), (18720.0, -6260.0), (18380.0, -6260.0)], pad_m=6.0)
    ir.exclude_footprint([(12350.0, 15450.0), (13950.0, 15450.0), (13950.0, 18650.0), (12350.0, 18650.0)], pad_m=12.0)
    ir.exclude_footprint([(-20620.0, -7220.0), (-19720.0, -7220.0), (-19720.0, -6860.0), (-20620.0, -6860.0)], pad_m=6.0)
    ir.exclude_footprint([(-3620.0, 19880.0), (-2960.0, 19880.0), (-2960.0, 20520.0), (-3620.0, 20520.0)], pad_m=8.0)

    # =========================================================================
    # 1. EAST 6TH RING · BEIJING MUNICIPAL ADMINISTRATIVE CENTER (TONGZHOU)
    #    (`北京城市副中心 · 城市绿心三大文化建筑 + 大运河燃灯塔运河商务区 + 环球度假区`)
    # =========================================================================
    bmc = ir.batch("六环地标_北京城市副中心三大文化建筑与大运河_TongzhouBMC")

    # 1A. Landscaped Urban Green Heart Civic Esplanade, Axial Reflecting Water-Mirror & Lawns (`Z = 0.0..0.48 m`)
    bmc.box((21710.0, -3060.0, 0.20), (720.0, 1020.0, 0.40), m.bmc_plaza)
    bmc_park_grass = ir.mat("六环·副中心城市绿心草坪", "#587338", kind="grass", rough=0.84, tile_m=3.5)
    # Axial Grand Canal Cultural Water-Mirror Pool (`28m x 360m`) & flanking manicured park lawns + granite seating!
    w_axis = bmc.child((21625.0, -3185.0, 0.40), math.radians(22.0))
    w_axis.box((0.0, 45.0, 0.14), (32.0, 340.0, 0.28), m.ark_granite_mid)
    w_axis.box((0.0, 45.0, 0.24), (27.6, 334.0, 0.12), m.canal_water)
    for y_br in (-65.0, 45.0, 155.0):
        w_axis.box((0.0, y_br, 0.34), (33.5, 9.5, 0.16), m.bmc_plaza)
    for sx_lw in (-42.0, 42.0):
        w_axis.box((sx_lw, 45.0, 0.06), (26.0, 320.0, 0.12), bmc_park_grass)
        for y_lp in np.arange(-95.0, 195.0, 28.0):
            w_axis.cylinder((sx_lw * 0.58, float(y_lp), 0.12), (sx_lw * 0.58, float(y_lp), 6.2), 0.10, m.sail_rib, segments=8)
            w_axis.box((sx_lw * 0.58, float(y_lp), 6.35), (0.55, 0.55, 0.32), m.warm_glow)
            w_axis.box((sx_lw * 0.46, float(y_lp) + 6.0, 0.26), (1.1, 2.8, 0.45), m.ark_granite_dark)
    # North Grand Canal (`北运河`) 220m-wide reflective waterway flanking NE of Performing Arts Center (`yaw = -38 deg`)
    cnl = bmc.child((22095.0, -2515.0, 0.0), math.radians(-38.0))
    cnl.box((0.0, 0.0, -0.35), (1680.0, 228.0, 0.42), m.canal_water)
    for sy_bank in (-116.0, 116.0):
        cnl.box((0.0, sy_bank, 0.55), (1680.0, 5.5, 1.8), m.ark_granite_mid)
        cnl.box((0.0, sy_bank - math.copysign(2.1, sy_bank), 1.75), (1680.0, 0.45, 0.65), m.lugou_marble)
    # Sculpted White Spatial Steel-Arch Grand Canal Bridge (`大运河跨河白拱桥`)
    cnl.box((140.0, 0.0, 5.8), (28.0, 244.0, 1.35), m.bmc_plaza)
    for sx_a in (-12.5, 12.5):
        n_seg = 22
        for ka in range(n_seg):
            t0, t1 = ka / n_seg, (ka + 1) / n_seg
            y0, y1 = -112.0 + 224.0 * t0, -112.0 + 224.0 * t1
            z0 = 6.0 + 34.0 * math.sin(math.pi * t0)
            z1 = 6.0 + 34.0 * math.sin(math.pi * t1)
            cnl.beam((140.0 + sx_a, y0, z0), (140.0 + sx_a, y1, z1), 1.45, 1.65, m.bridge_white)
            if 1 <= ka <= n_seg - 1 and ka % 2 == 0:
                cnl.cylinder((140.0 + sx_a, y0, 6.2), (140.0 + sx_a, y0, z0), 0.14, m.sail_rib, segments=6)

    # 1B. Grand Canal Museum of Beijing (`北京大运河博物馆“运河之舟”`, `way/1130934228`, `(21725.2, -3386.5)`, `tongzhou_bmc_116912115.jpg`!)
    mus = bmc.child((21725.2, -3386.5, 0.40), math.radians(12.0))
    # Horizontal layered stone "Ark Hull" (`216m x 88m`, `Z = 0..17.5m`) with cantilevered flat roof & recessed glass ribbons
    mus.box((0.0, 0.0, 3.2), (212.0, 86.0, 6.4), m.ark_granite_dark)
    for kz_b, (zw, zh, mat_b) in enumerate(((8.2, 2.8, m.ark_granite_mid), (11.2, 2.4, m.bmc_glass_tower), (14.2, 3.0, m.ark_granite_dark))):
        mus.box((0.0, 0.0, zw), (218.0 + kz_b * 2.5, 88.0 + kz_b * 1.4, zh), mat_b)
    mus.box((0.0, 0.0, 16.6), (228.0, 94.0, 1.45), m.bmc_plaza)
    mus.poster_quad((0.0, -45.2, 13.8), 26.0, 5.2, m.sign_bmc)
    # Soaring Twin Curved Parabolic White Sail Roof Canopies (`两片扬帆起航的双曲白帆巨顶`, `Z = 19..45m`)!
    for s_idx, (y_off, z_pk, x_span, tilt_y) in enumerate(((-14.0, 44.5, 236.0, -10.5), (18.0, 38.5, 212.0, 9.5))):
        nu_s, nv_s = 28, 12
        s_verts: List[Tuple[float, float, float]] = []
        s_faces: List[Tuple[int, int, int, int]] = []
        for iu in range(nu_s + 1):
            u = -0.5 + iu / nu_s
            arch_z = math.cos(u * math.pi * 0.92) ** 0.78
            for iv in range(nv_s + 1):
                v = -0.5 + iv / nv_s
                px = u * x_span
                py = y_off + v * 42.0 * (0.65 + 0.35 * arch_z) + tilt_y * (v + 0.5)
                pz = 18.2 + (z_pk - 18.2) * arch_z - 5.2 * (v * v) + 2.4 * v * (-1.0 if s_idx == 0 else 1.0)
                s_verts.append((px, py, pz))
        stride = nv_s + 1
        for iu in range(nu_s):
            for iv in range(nv_s):
                a0 = iu * stride + iv
                s_faces.append((a0, a0 + stride, a0 + stride + 1, a0 + 1))
        mus.mesh(s_verts, s_faces, m.sail_white, smooth=True)
        # Inclined champagne-steel V-masts supporting the white sails
        for xm_s in np.linspace(-x_span * 0.38, x_span * 0.38, 7):
            z_top = 18.2 + (z_pk - 18.2) * (math.cos((xm_s / x_span) * math.pi * 0.92) ** 0.78) - 1.2
            mus.cylinder((float(xm_s) - 4.0, y_off - 4.0, 16.5), (float(xm_s), y_off, z_top), 0.52, m.sail_rib, segments=10)
            mus.cylinder((float(xm_s) + 4.0, y_off + 4.0, 16.5), (float(xm_s), y_off, z_top), 0.52, m.sail_rib, segments=10)

    # 1C. Beijing City Library (`北京城市图书馆“森林书苑”`, `way/1151193750`, `(21527.3, -3042.5)`)
    lib = bmc.child((21527.3, -3042.5, 0.40), math.radians(12.0))
    lib.box((0.0, 0.0, 0.55), (168.0, 158.0, 1.10), m.bmc_plaza)
    # 16m ultra-clear pleated glass curtain wall (`148m x 138m`) + warm interior reading-hill terraces
    lib.box((0.0, 0.0, 9.2), (148.0, 138.0, 16.2), m.lib_clear_glass)
    lib.box((-24.0, 12.0, 4.8), (82.0, 68.0, 7.4), m.ginkgo_timber)
    lib.box((26.0, -14.0, 5.4), (78.0, 64.0, 8.6), m.ginkgo_timber)
    lib.box((0.0, 0.0, 16.4), (132.0, 122.0, 0.45), m.warm_glow)
    # 36 Sculptural 3D Branching Ginkgo-Tree Columns (`银杏树状巨柱`) visible right through the 16m clear glass!
    for gx_c in np.linspace(-64.0, 64.0, 6):
        for gy_c in np.linspace(-58.0, 58.0, 6):
            lib.cylinder((float(gx_c), float(gy_c), 1.1), (float(gx_c), float(gy_c), 13.5), 0.62, m.ginkgo_column, segments=10, r2=0.46)
            for kb_g in range(4):
                ang_g = kb_g * (math.pi * 0.5) + 0.38
                lib.beam(
                    (float(gx_c), float(gy_c), 13.2),
                    (float(gx_c) + 5.2 * math.cos(ang_g), float(gy_c) + 5.2 * math.sin(ang_g), 17.3),
                    0.42,
                    0.36,
                    m.ginkgo_column,
                )
    # Floating cantilevered undulating Ginkgo-Canopy Roof (`172m x 162m`, `Z = 17.3..19.8m`)
    lib.box((0.0, 0.0, 18.2), (172.0, 162.0, 1.75), m.ginkgo_timber)
    lib.box((0.0, 0.0, 19.3), (175.0, 165.0, 0.55), m.granary_champagne)

    # 1D. Beijing Performing Arts Center (`北京艺术中心“文化粮仓”`, `way/1151193751`, `(21847.8, -2744.7)`)
    pac = bmc.child((21847.8, -2744.7, 0.40), math.radians(-38.0))
    # Stepped Grand Canal stone container plinth (`256m x 146m`, `Z = 0..7.6m`)
    for ks_p in range(4):
        pac.box((0.0, 0.0, 0.95 + ks_p * 1.9), (258.0 - ks_p * 8.0, 148.0 - ks_p * 6.0, 1.9), m.ark_granite_mid if ks_p % 2 == 0 else m.bmc_plaza)
    # Three Folded-Origami Anodized Champagne-Aluminum Granary Shells (`歌剧院 / 音乐厅 / 戏剧场`)!
    for gx_o, gy_o, gw_o, gd_o, gh_o in ((-72.0, -4.0, 88.0, 86.0, 44.5), (14.0, 10.0, 78.0, 78.0, 39.5), (86.0, -8.0, 68.0, 72.0, 35.5)):
        # Warm illuminated glass lobby & vertical slatted timber-gold curtain wall underneath
        pac.box((gx_o, gy_o, 18.5), (gw_o * 0.80, gd_o * 0.80, 22.0), m.bmc_glass_tower)
        pac.box((gx_o, gy_o, 11.2), (gw_o * 0.74, gd_o * 0.84, 5.2), m.warm_glow)
        # Flared ancient-granary trapezoidal folded metal hood (`上宽下窄折面金属粮仓巨顶`!)
        bot = [
            (gx_o - gw_o * 0.43, gy_o - gd_o * 0.43, 15.0),
            (gx_o + gw_o * 0.43, gy_o - gd_o * 0.43, 15.0),
            (gx_o + gw_o * 0.43, gy_o + gd_o * 0.43, 15.0),
            (gx_o - gw_o * 0.43, gy_o + gd_o * 0.43, 15.0),
        ]
        mid_eave = [
            (gx_o - gw_o * 0.54, gy_o - gd_o * 0.53, gh_o * 0.76),
            (gx_o + gw_o * 0.54, gy_o - gd_o * 0.53, gh_o * 0.76),
            (gx_o + gw_o * 0.54, gy_o + gd_o * 0.53, gh_o * 0.76),
            (gx_o - gw_o * 0.54, gy_o + gd_o * 0.53, gh_o * 0.76),
        ]
        top_ridge = [
            (gx_o - gw_o * 0.36, gy_o - gd_o * 0.24, gh_o),
            (gx_o + gw_o * 0.36, gy_o - gd_o * 0.24, gh_o),
            (gx_o + gw_o * 0.36, gy_o + gd_o * 0.24, gh_o),
            (gx_o - gw_o * 0.36, gy_o + gd_o * 0.24, gh_o),
        ]
        v_gr = bot + mid_eave + top_ridge
        f_gr = [
            (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
            (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11),
            (8, 9, 10, 11),
        ]
        pac.mesh(v_gr, f_gr, m.granary_champagne)
        # Vertical slatted bronze-gold louver ribs along the granary facade
        for x_sl in np.linspace(-gw_o * 0.38, gw_o * 0.38, 13):
            pac.box((gx_o + float(x_sl), gy_o - gd_o * 0.42, 16.5), (0.45, 0.85, 18.0), m.granary_slat)
            pac.box((gx_o + float(x_sl), gy_o + gd_o * 0.42, 16.5), (0.45, 0.85, 18.0), m.granary_slat)

    # 1E. Five-Rivers Confluence: 56m 13-Eave Randeng Pagoda (`燃灯塔`, `(17363.1, 445.8)`), Glazed Paifang & Canal CBD Supertalls (`(16921.1, 511.1)`)!
    rdp = bmc.child((17363.1, 445.8, 0.0), 0.0)
    rdp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.2), 7.8, m.ark_granite_mid, segments=8)
    for ke in range(13):
        z_b = 4.2 + ke * 3.45
        r_shaft = 5.6 - ke * 0.22
        rdp.cylinder((0.0, 0.0, z_b), (0.0, 0.0, z_b + 3.15), r_shaft, m.pagoda_brick, segments=8)
        rdp.cylinder((0.0, 0.0, z_b + 2.95), (0.0, 0.0, z_b + 3.65), r_shaft + 1.45, m.pagoda_eave, segments=8, r2=r_shaft * 0.92)
    rdp.cylinder((0.0, 0.0, 49.0), (0.0, 0.0, 56.4), 1.45, m.ubr_gold, segments=12, r2=0.14)
    # Traditional Glazed Ornamental Archway (`运河文化广场牌楼`, `tongzhou_bmc_88899573.jpg`!)
    pf = bmc.child((17325.0, 392.0, 0.0), math.radians(-15.0))
    for xp_c in (-8.4, -3.2, 3.2, 8.4):
        pf.box((xp_c, 0.0, 0.75), (1.35, 1.35, 1.5), m.lugou_marble)
        pf.cylinder((xp_c, 0.0, 1.5), (xp_c, 0.0, 8.2), 0.36, m.wanping_red, segments=12)
    pf.box((0.0, 0.0, 7.6), (18.6, 0.85, 1.65), m.paifang_blue)
    pf.box((0.0, 0.0, 9.6), (7.6, 1.45, 2.2), m.paifang_blue)
    pf.box((0.0, 0.0, 11.1), (9.2, 2.6, 0.95), m.paifang_gold)
    for sx_p in (-5.8, 5.8):
        pf.box((sx_p, 0.0, 9.0), (5.8, 2.2, 0.85), m.paifang_gold)
    # Canal Business District (`新光大中心 / 运河商务区`) 5 Supertall Faceted Glass Towers (`168m..275m`)
    for tx_c, ty_c, tw_c, td_c, th_c, tyaw in (
        (16921.1, 511.1, 46.0, 42.0, 275.0, 0.22),
        (16845.0, 438.0, 42.0, 38.0, 236.0, -0.15),
        (17002.0, 586.0, 40.0, 38.0, 208.0, 0.34),
        (16985.0, 415.0, 38.0, 36.0, 184.0, 0.10),
        (16822.0, 575.0, 38.0, 36.0, 168.0, -0.28),
    ):
        tw_s = bmc.child((tx_c, ty_c, 0.0), tyaw)
        tw_s.box((0.0, 0.0, th_c * 0.5), (tw_c, td_c, th_c), m.bmc_glass_tower)
        tw_s.box((0.0, 0.0, th_c + 4.5), (tw_c * 0.72, td_c * 0.72, 9.0), m.bmc_glass_tower)
        for z_f in np.arange(16.0, th_c, 16.0):
            tw_s.box((0.0, 0.0, float(z_f)), (tw_c + 0.9, td_c + 0.9, 0.45), m.bridge_white)

    # 1F. Universal Beijing Resort (`北京环球度假区`, `(18526.4, -6414.9)`, `universal_bj_109330715.jpg`)
    ubr = bmc.child((18526.4, -6414.9, 0.0), math.radians(-12.0))
    ubr.box((0.0, -52.0, 0.20), (180.0, 110.0, 0.40), m.bmc_plaza)
    # Spanish-Revival Grand Hotel arched wings + central dome clock tower (`Z = 0..42m`)
    ubr.box((0.0, 0.0, 13.5), (168.0, 26.0, 27.0), m.ubr_stucco)
    ubr.box((0.0, 0.0, 28.2), (171.0, 28.5, 2.4), m.ubr_tile_red)
    ubr.box((0.0, 2.0, 24.0), (32.0, 30.0, 22.0), m.ubr_stucco)
    ubr.cylinder((0.0, 2.0, 35.0), (0.0, 2.0, 42.5), 11.5, m.ubr_tile_red, segments=16, r2=1.2)
    # Iconic Golden Rotating UNIVERSAL Globe Fountain (`Z = 0..19m`)!
    ubr.cylinder((0.0, -56.0, 0.4), (0.0, -56.0, 2.2), 14.5, m.canal_water, segments=24)
    ubr.cylinder((0.0, -56.0, 0.4), (0.0, -56.0, 4.8), 2.2, m.ark_granite_dark, segments=16)
    for k_lat in range(7):
        phi = -0.42 * math.pi + (k_lat / 6.0) * 0.84 * math.pi
        z_g0 = 11.5 + 6.4 * math.sin(phi)
        z_g1 = 11.5 + 6.4 * math.sin(phi + 0.14 * math.pi)
        r_g0 = max(0.8, 6.4 * math.cos(phi))
        r_g1 = max(0.8, 6.4 * math.cos(phi + 0.14 * math.pi))
        ubr.cylinder((0.0, -56.0, z_g0), (0.0, -56.0, z_g1), r_g0, m.ubr_gold, segments=20, r2=r_g1)
    ubr.box((0.0, -63.0, 11.5), (15.5, 0.85, 2.4), m.ubr_gold)

    # =========================================================================
    # 2. NE 6TH RING · BEIJING CAPITAL INTERNATIONAL AIRPORT TERMINAL 3 (BCIA T3)
    #    (`北京首都国际机场 3号航站楼`, `(13008, 15548..18350)`, `bcia_t3_*` 1:1!)
    # =========================================================================
    t3 = ir.batch("六环地标_北京首都国际机场T3巨龙航站楼与客机群_CapitalAirportT3")
    # T3 spine runs NNW (`yaw_t3 = +4.8 deg` CCW from North ->spine along +Y with slight -X drift from (13025,15850) to (12795,18350))
    t3_root = t3.child((13010.0, 16250.0, 0.0), math.radians(4.8))

    # 2A. Concrete Airside Apron (`1,650m x 2,950m`) + 3,800m East Runway 36R/18L + Yellow Taxiway Guidelines!
    t3_root.box((0.0, 820.0, 0.04), (1520.0, 2760.0, 0.08), m.apron_concrete)
    rwy_x = 845.0
    t3_root.box((rwy_x, 860.0, 0.06), (62.0, 3680.0, 0.10), m.runway_asphalt)
    # Runway white piano-key threshold bars & centerline dashes
    for sx_k in np.linspace(-24.0, 24.0, 12):
        if abs(sx_k) > 2.2:
            t3_root.box((rwy_x + float(sx_k), -880.0, 0.12), (1.8, 36.0, 0.03), m.runway_white)
            t3_root.box((rwy_x + float(sx_k), 2600.0, 0.12), (1.8, 36.0, 0.03), m.runway_white)
    for y_cl in np.arange(-800.0, 2540.0, 64.0):
        t3_root.box((rwy_x, float(y_cl), 0.12), (1.2, 32.0, 0.03), m.runway_white)
    # Dual yellow taxiway guidelines & high-speed turnoffs
    for tx_l in (445.0, 625.0):
        t3_root.box((tx_l, 860.0, 0.10), (0.85, 2650.0, 0.03), m.taxi_yellow)

    # 2B. Elliptical Glass Turtle-Shell GTC (`交通中心`, `y = -575 m`) + Curved Elevated Departures Viaduct (`Z = 10.5 m`)
    for kg in range(10):
        t0, t1 = kg / 10.0, (kg + 1) / 10.0
        z0 = 1.0 + 22.0 * math.sin(math.pi * 0.5 * (1.0 - t0))
        z1 = 1.0 + 22.0 * math.sin(math.pi * 0.5 * (1.0 - t1))
        r0 = max(6.0, 138.0 * math.cos(math.pi * 0.48 * (1.0 - t0)))
        r1 = max(6.0, 138.0 * math.cos(math.pi * 0.48 * (1.0 - t1)))
        # Wait: dome shrinks upward!
        z_a = 1.0 + 23.0 * t0
        z_b = 1.0 + 23.0 * t1
        ra = max(8.0, 136.0 * math.cos(t0 * math.pi * 0.47))
        rb = max(8.0, 136.0 * math.cos(t1 * math.pi * 0.47))
        t3_root.cylinder((34.0, -575.0, z_a), (34.0, -575.0, z_b), ra, m.t3_glass if kg % 2 == 0 else m.sail_rib, segments=28, r2=rb)
    # Elevated T3C departures forecourt viaduct (`y = -345m`, `Z = 10.4m`) + APM Tram Guideway (`bcia_t3_181389889.jpg`)
    t3_root.box((0.0, -342.0, 10.2), (380.0, 32.0, 1.45), m.bmc_plaza)
    for xp_d in np.arange(-168.0, 175.0, 28.0):
        t3_root.cylinder((float(xp_d), -342.0, 0.08), (float(xp_d), -342.0, 9.5), 1.05, m.ginkgo_column, segments=10)
    # Elevated APM Airport Express guideway & 4-car white-red APM Tram (`bcia_t3_181389889.jpg`)!
    t3_root.box((52.0, 750.0, 6.8), (8.4, 2150.0, 1.2), m.ark_granite_mid)
    for kc_apm in range(4):
        yc_a = 320.0 + kc_apm * 13.8
        t3_root.box((52.0, yc_a, 8.95), (3.1, 13.1, 3.1), m.plane_white)
        t3_root.box((52.0, yc_a, 8.25), (3.16, 13.15, 0.45), m.plane_red)
        t3_root.box((52.0, yc_a, 9.35), (3.18, 9.8, 1.15), m.plane_dark)

    # 2C. Norman Foster `2,550 m` Y-Shaped Double-Curved Golden-Copper Dragon Shell Roof (`T3C + T3D + T3E`)!
    # Parametric profile along `y_s in [-335 .. +2120]` (`2.45 km` continuous dragon spine + flaring south & north Y-wings!)
    def _t3_half_width_and_roof(y_s: float) -> Tuple[float, float, float]:
        if y_s < 120.0:
            # T3C South Head flaring Y-wings (`y = -335..120`, width flares up to `470 m`!)
            u = (y_s + 335.0) / 455.0
            hw = 105.0 + 135.0 * math.sin(u * math.pi * 0.85)
            zh = 41.5 - 10.5 * u + 4.5 * math.sin(u * math.pi)
            prow = max(0.0, (1.0 - u) * 26.0)
        elif y_s < 680.0:
            # T3C North Concourse (`y = 120..680`)
            u = (y_s - 120.0) / 560.0
            hw = 175.0 - 92.0 * math.sin(u * math.pi * 0.5)
            zh = 31.0 - 4.0 * math.sin(u * math.pi)
            prow = 0.0
        elif y_s < 1180.0:
            # T3D Midfield Concourse (`y = 680..1180`)
            u = (y_s - 680.0) / 500.0
            hw = 82.0 + 48.0 * math.sin(u * math.pi)
            zh = 28.5 + 3.5 * math.sin(u * math.pi)
            prow = 0.0
        else:
            # T3E International Y-Head (`y = 1180..2120`, flaring out to `430 m` dragon tail!)
            u = (y_s - 1180.0) / 940.0
            hw = 84.0 + 138.0 * math.sin(u * math.pi * 0.88)
            zh = 29.0 + 9.5 * math.sin(u * math.pi * 0.82)
            prow = 0.0
        return hw, zh, prow

    ny_t3, nx_t3 = 64, 16
    ys_t3 = np.linspace(-335.0, 2120.0, ny_t3 + 1)
    r_verts: List[Tuple[float, float, float]] = []
    s_verts_bot: List[Tuple[float, float, float]] = []
    r_faces: List[Tuple[int, int, int, int]] = []
    s_faces_bot: List[Tuple[int, int, int, int]] = []
    for iy, y_val in enumerate(ys_t3):
        hw, zh, prow = _t3_half_width_and_roof(float(y_val))
        for ix in range(nx_t3 + 1):
            vx_n = -1.0 + 2.0 * (ix / nx_t3)
            px = vx_n * hw
            # Sweeping south cantilevered prow (`bcia_t3_156984051.jpg`: center peaks & curves out over drop-off!)
            py = float(y_val) - prow * (1.0 - vx_n * vx_n)
            arch_cross = math.cos(vx_n * math.pi * 0.46) ** 0.72
            pz = 14.5 + (zh - 14.5) * arch_cross + 2.8 * (vx_n * vx_n)
            r_verts.append((px, py, pz))
            s_verts_bot.append((px * 0.985, py, pz - 1.35))
    stride_t3 = nx_t3 + 1
    for iy in range(ny_t3):
        for ix in range(nx_t3):
            a0 = iy * stride_t3 + ix
            r_faces.append((a0, a0 + 1, a0 + stride_t3 + 1, a0 + stride_t3))
            s_faces_bot.append((a0, a0 + stride_t3, a0 + stride_t3 + 1, a0 + 1))
    t3_root.mesh(r_verts, r_faces, m.t3_dragon_roof, smooth=True)
    t3_root.mesh(s_verts_bot, s_faces_bot, m.t3_soffit_gold, smooth=True)

    # Inclined Chinese-Red Steel Perimeter Columns (`中国红斜立钢柱`), Canted Glass Curtain Wall & Warm Interior Glow!
    for iy in range(0, ny_t3, 2):
        yv0 = float(ys_t3[iy])
        yv1 = float(ys_t3[min(ny_t3, iy + 2)])
        hw0, zh0, pr0 = _t3_half_width_and_roof(yv0)
        hw1, zh1, _ = _t3_half_width_and_roof(yv1)
        ym = 0.5 * (yv0 + yv1)
        hwm = 0.5 * (hw0 + hw1) * 0.84
        zhm = 0.5 * (zh0 + zh1) * 0.72
        t3_root.box((0.0, ym, zhm * 0.5), (hwm * 1.92, abs(yv1 - yv0) + 0.4, zhm), m.t3_glass)
        if iy % 4 == 0:
            t3_root.box((0.0, ym, 10.8), (hwm * 1.72, abs(yv1 - yv0) * 0.8, 3.2), m.warm_glow)
        for s_side in (-1.0, 1.0):
            x_eave = s_side * hw0 * 0.96
            x_foot = s_side * hw0 * 0.83
            z_eave = 14.5 + (zh0 - 14.5) * (math.cos(0.96 * math.pi * 0.46) ** 0.72) + 1.4
            t3_root.cylinder((x_foot, yv0, 0.08), (x_eave, yv0 - pr0 * 0.08, z_eave), 0.62, m.t3_soffit_red, segments=10)
    # South Prow Inclined Red Columns & `北京首都国际机场 3号航站楼` Header Signboard!
    for vx_p in np.linspace(-0.82, 0.82, 9):
        hw_s, zh_s, pr_s = _t3_half_width_and_roof(-335.0)
        px_e = float(vx_p) * hw_s
        py_e = -335.0 - pr_s * (1.0 - float(vx_p) ** 2)
        pz_e = 14.5 + (zh_s - 14.5) * (math.cos(float(vx_p) * math.pi * 0.46) ** 0.72) + 1.2
        t3_root.cylinder((px_e * 0.88, py_e + 14.0, 10.4), (px_e, py_e + 2.0, pz_e), 0.68, m.t3_soffit_red, segments=10)
    t3_root.poster_quad((0.0, -349.5, 24.5), 42.0, 8.6, m.sign_t3)

    # 98.3m BCIA Air Traffic Control Tower (`首都机场西塔台`, `(-245, -420)`)
    t3_root.cylinder((-245.0, -420.0, 0.08), (-245.0, -420.0, 82.0), 5.6, m.bmc_plaza, segments=16, r2=4.2)
    t3_root.cylinder((-245.0, -420.0, 82.0), (-245.0, -420.0, 91.5), 7.5, m.t3_glass, segments=18, r2=9.8)
    t3_root.cylinder((-245.0, -420.0, 91.5), (-245.0, -420.0, 95.0), 10.4, m.t3_soffit_red, segments=18, r2=3.5)
    t3_root.cylinder((-245.0, -420.0, 95.0), (-245.0, -420.0, 104.0), 0.35, m.plane_alloy, segments=8)

    # 2D. Telescopic Glass Jetbridges (`廊桥`), Apron Stand Lead-In Markings, GSE Tugs & 8 Widebody Airliners (`bcia_t3_62633945.jpg`)!
    gate_specs = [
        (1.0, -55.0, -math.pi * 0.5, True),
        (1.0, 165.0, -math.pi * 0.5, True),
        (1.0, 420.0, -math.pi * 0.5, False),
        (1.0, 880.0, -math.pi * 0.5, True),
        (1.0, 1480.0, -math.pi * 0.5, True),
        (1.0, 1780.0, -math.pi * 0.5, False),
        (-1.0, -40.0, math.pi * 0.5, True),
        (-1.0, 1520.0, math.pi * 0.5, True),
    ]
    for s_dir, gy_a, gyaw_a, is_red in gate_specs:
        hw_g, _, _ = _t3_half_width_and_roof(gy_a)
        # Curtain wall sits at `0.81 * hw_g`; parking aircraft center at `0.81 * hw_g + 64m` puts nose (`-30m`) 34m clear of glass!
        gx_a = s_dir * (hw_g * 0.81 + 64.0)
        _add_widebody_airliner(t3_root, (gx_a, gy_a, 0.08), gyaw_a, m, livery_red=is_red)
        # Yellow aircraft stand lead-in T-line & red safety box on concrete apron!
        t3_root.beam((gx_a - s_dir * 34.0, gy_a, 0.11), (s_dir * 445.0, gy_a, 0.11), 0.55, 0.03, m.taxi_yellow)
        t3_root.box((gx_a, gy_a, 0.10), (70.0, 0.45, 0.025), m.plane_red)
        # Telescopic glass jetbridge from terminal curtain wall (`0.80 * hw_g`) to aircraft L1 forward door (`gx_a - s_dir * 21m`)!
        jb_x0 = s_dir * (hw_g * 0.79)
        jb_x1 = gx_a - s_dir * 21.5
        t3_root.beam((jb_x0, gy_a + 12.0, 6.4), (jb_x1, gy_a + 5.5, 5.2), 3.2, 3.4, m.t3_glass)
        t3_root.cylinder((jb_x1, gy_a + 5.5, 0.08), (jb_x1, gy_a + 5.5, 5.2), 0.45, m.plane_alloy, segments=8)
        # 28m High-Mast Apron Floodlight Tower & White Baggage GSE Train beside stand!
        mast_x = s_dir * (hw_g * 0.82 + 12.0)
        t3_root.cylinder((mast_x, gy_a + 28.0, 0.08), (mast_x, gy_a + 28.0, 27.5), 0.36, m.plane_alloy, segments=8, r2=0.20)
        t3_root.box((mast_x, gy_a + 28.0, 27.8), (1.4, 3.6, 0.9), m.warm_glow)
        for kb_gse in range(4):
            t3_root.box((gx_a + s_dir * 8.0, gy_a - 14.0 - kb_gse * 4.2, 0.95), (2.4, 3.2, 1.7), m.plane_white if kb_gse > 0 else m.taxi_yellow)
    # Taxiing Air China widebody jetliner on outer parallel taxiway (`x = 445`)!
    _add_widebody_airliner(t3_root, (445.0, 120.0, 0.08), math.pi * 0.5, m, livery_red=True)

    # =========================================================================
    # 3. SW 5TH/6TH RING · LUGOU BRIDGE & WANPING FORTRESS (`卢沟桥与宛平城`)
    #    (`(-20540..-19760, -7140..-6890)`, `lugou_bridge_86766511.jpg` & `86766444.jpg` 1:1!)
    # =========================================================================
    lg = ir.batch("六环地标_卢沟桥十一孔石狮古桥与宛平城_LugouBridgeWanping")
    # Axis from West Bank `(-20496, -7018)` to Wanping West Gate `(-20046, -6978)` (`yaw_lg = +5.1 deg`)
    lg_yaw = math.atan2(-6978.0 - (-7018.0), -20046.0 - (-20496.0))
    lgr = lg.child((-20295.0, -7000.0, 0.0), lg_yaw)

    # 3A. Yongding River (`永定河 / 晓月湖`) 360m-wide reflective river channel (`Z = -0.30 m`)
    lgr.box((-32.0, 0.0, -0.45), (350.0, 1450.0, 0.35), m.canal_water)
    for sx_bk in (-208.0, 144.0):
        lgr.box((sx_bk, 0.0, 0.85), (14.0, 1450.0, 2.4), m.lugou_flagstone)

    # 3B. Historic `266.5 m` 11-Arch White-Marble Lugou Bridge (`卢沟桥`, centered at `x = -32.0`, spanning `x in [-165.25 .. +101.25]`)!
    arch_centers_x = np.linspace(-144.0, 80.0, 11)
    arch_radii = [7.4, 7.8, 8.2, 8.6, 9.0, 9.4, 9.0, 8.6, 8.2, 7.8, 7.4]
    # Roadway stone deck (`9.3m` wide, slightly cambered `Z = 4.8..5.8m`) + approach plazas
    n_deck = 28
    xs_d = np.linspace(-172.0, 108.0, n_deck + 1)
    for kd in range(n_deck):
        x0, x1 = float(xs_d[kd]), float(xs_d[kd + 1])
        u0, u1 = (x0 + 32.0) / 140.0, (x1 + 32.0) / 140.0
        z0 = 4.65 + 1.15 * max(0.0, 1.0 - u0 * u0)
        z1 = 4.65 + 1.15 * max(0.0, 1.0 - u1 * u1)
        lgr.beam((x0, 0.0, z0 - 0.35), (x1, 0.0, z1 - 0.35), 9.6, 0.72, m.lugou_flagstone)
    # Solid Granite West & East Bridgehead Abutments (extending to `Z = -0.55m`, zero floating ramp gap!) + Carved Huabiao Stone Pillars!
    lgr.prism([(-245.0, -14.0), (-166.0, -11.0), (-166.0, 11.0), (-245.0, 14.0)], -0.55, 4.68, m.lugou_flagstone)
    lgr.prism([(102.0, -11.5), (248.0, -16.0), (248.0, 16.0), (102.0, 11.5)], -0.55, 4.65, m.lugou_flagstone)
    for x_hb in (-172.5, 108.5):
        for y_hb in (-6.2, 6.2):
            lgr.box((x_hb, y_hb, 5.2), (1.35, 1.35, 1.15), m.lugou_marble)
            lgr.cylinder((x_hb, y_hb, 5.75), (x_hb, y_hb, 9.85), 0.34, m.lugou_marble, segments=12)
            lgr.box((x_hb, y_hb, 9.35), (1.45, 0.28, 0.36), m.lugou_marble)
            lgr.cylinder((x_hb, y_hb, 9.85), (x_hb, y_hb, 10.35), 0.42, m.lugou_marble, segments=10, r2=0.22)

    # 10 Massive Stone River Piers with Upstream Triangular Cutwater Ice-Breakers (`北侧尖端分水尖`) & 11 Stone Arches!
    for kp in range(12):
        if kp == 0:
            px_p = float(arch_centers_x[0] - arch_radii[0] - 3.6)
        elif kp == 11:
            px_p = float(arch_centers_x[-1] + arch_radii[-1] + 3.6)
        else:
            px_p = 0.5 * float(arch_centers_x[kp - 1] + arch_centers_x[kp])
        u_p = (px_p + 32.0) / 140.0
        z_top_p = 4.4 + 1.15 * max(0.0, 1.0 - u_p * u_p)
        lgr.box((px_p, 0.0, (z_top_p - 0.6) * 0.5), (4.6, 10.2, z_top_p + 0.6), m.lugou_marble)
        # Upstream (+Y = North) triangular iron-clad stone cutwater (`船形分水尖`)
        cw_pts = [(px_p - 2.2, 5.1), (px_p + 2.2, 5.1), (px_p, 9.4)]
        lgr.prism(cw_pts, -0.5, z_top_p * 0.72, m.lugou_marble)

    for cx_a, ra in zip(arch_centers_x, arch_radii):
        u_a = (float(cx_a) + 32.0) / 140.0
        z_deck_a = 4.65 + 1.15 * max(0.0, 1.0 - u_a * u_a)
        # Spandrel side walls above each semicircular stone arch ring
        for ka_s in range(10):
            th0 = math.pi * (ka_s / 10.0)
            th1 = math.pi * ((ka_s + 1) / 10.0)
            ax0, az0 = float(cx_a) - ra * math.cos(th0), 0.1 + ra * 0.44 * math.sin(th0)
            ax1, az1 = float(cx_a) - ra * math.cos(th1), 0.1 + ra * 0.44 * math.sin(th1)
            lgr.beam((ax0, 0.0, az0), (ax1, 0.0, az1), 9.5, 0.55, m.lugou_marble)
            xm_s = 0.5 * (ax0 + ax1)
            zm_s = 0.5 * (az0 + az1) + 0.22
            if z_deck_a - zm_s > 0.25:
                lgr.box((xm_s, 4.48, 0.5 * (zm_s + z_deck_a)), (abs(ax1 - ax0) + 0.15, 0.58, z_deck_a - zm_s), m.lugou_flagstone)
                lgr.box((xm_s, -4.48, 0.5 * (zm_s + z_deck_a)), (abs(ax1 - ax0) + 0.15, 0.58, z_deck_a - zm_s), m.lugou_flagstone)

    # 280 Carved White-Marble Balustrades & 3D Guardian Stone Lions (`卢沟桥望柱石狮`, 140 per side)!
    for kb_l in range(72):
        xb_l = -168.0 + kb_l * (274.0 / 71.0)
        u_b = (xb_l + 32.0) / 140.0
        zb_l = 4.68 + 1.15 * max(0.0, 1.0 - u_b * u_b)
        for sy_b in (-4.45, 4.45):
            # Carved marble rail panel + square lotus post + 3D stone lion!
            if kb_l < 71:
                lgr.box((xb_l + 1.9, sy_b, zb_l + 0.48), (3.65, 0.18, 0.86), m.lugou_marble)
            lgr.box((xb_l, sy_b, zb_l + 0.62), (0.32, 0.32, 1.24), m.lugou_marble)
            lgr.cylinder((xb_l, sy_b, zb_l + 1.24), (xb_l, sy_b, zb_l + 1.38), 0.21, m.lugou_marble, segments=8)
            # Seated Stone Lion (`石狮身躯+昂首狮头`) facing inward toward bridge roadway!
            inward = -math.copysign(0.06, sy_b)
            lgr.box((xb_l, sy_b, zb_l + 1.54), (0.22, 0.26, 0.32), m.lugou_marble)
            lgr.cylinder((xb_l, sy_b + inward, zb_l + 1.72), (xb_l, sy_b + inward, zb_l + 1.92), 0.13, m.lugou_marble, segments=8)

    # 3C. Four-Pillar Carved-Marble `卢沟晓月` Imperial Stele Pavilion (`乾隆御笔“盧溝曉月”碑亭`, `lugou_bridge_86766444.jpg` 1:1!)
    spv = lgr.child((124.0, 9.8, 3.65), 0.0)
    spv.box((0.0, 0.0, 0.45), (6.4, 6.4, 0.90), m.lugou_marble)
    for px_s in (-2.2, 2.2):
        for py_s in (-2.2, 2.2):
            spv.cylinder((px_s, py_s, 0.90), (px_s, py_s, 5.2), 0.28, m.lugou_marble, segments=10)
    # Imperial Bixi Dragon-Tortoise Pedestal + Engraved `盧溝曉月` Stele facing South/West!
    spv.box((0.0, 0.0, 1.35), (1.85, 2.45, 0.90), m.lugou_marble)
    spv.box((0.0, 0.0, 3.35), (1.42, 0.44, 3.20), m.lugou_marble)
    spv.poster_quad((0.0, -0.24, 3.35), 1.28, 2.95, m.stele_lugou)
    spv.box((0.0, 0.0, 5.55), (6.8, 6.8, 0.65), m.lugou_marble)
    spv.cylinder((0.0, 0.0, 5.85), (0.0, 0.0, 7.65), 4.8, m.paifang_gold, segments=4, r2=0.45)

    # 3D. Ming-Dynasty Wanping Fortress (`宛平城`, `way/993311561`, `x = +218..+505` in `lgr` frame -> `(-20077..-19770, -6978)`)!
    # Semicircular West Barbican (`威严门瓮城`, `x = 188..248`) + Main Fortress Wall (`640m x 320m`, `H = 11.6m`) + Double-Eave Gatehouse!
    wp = lgr.child((248.0, 0.0, 0.0), 0.0)
    # Main West Wall (`y in [-155..+155]`, `H = 11.6m`, with central arched gate portal `y in [-4.8..+4.8], Z in [0..6.8]`)
    for sy_w in (-1.0, 1.0):
        wp.box((0.0, sy_w * 82.5, 5.8), (11.5, 155.0, 11.6), m.wanping_brick)
        # Crenellated battlements (`城墙垛口`) along outer west crest!
        for ym_b in np.arange(8.0, 156.0, 3.2):
            wp.box((-5.2, sy_w * float(ym_b), 12.25), (0.95, 1.85, 1.30), m.wanping_brick)
    wp.box((0.0, 0.0, 9.2), (11.5, 10.4, 4.8), m.wanping_brick)
    # North & South flanking Wanping Fortress city walls extending `260m` east (`way/993311561`!)
    for sy_ns in (-158.0, 158.0):
        wp.box((130.0, sy_ns, 5.6), (260.0, 9.5, 11.2), m.wanping_brick)
    # Semicircular West Barbican (`瓮城`) curving out toward Lugou Bridge (`x in [-52..0]`) with south/west gate opening!
    n_barb = 14
    for kb_w in range(n_barb):
        a0 = math.pi * 0.5 + math.pi * (kb_w / n_barb)
        a1 = math.pi * 0.5 + math.pi * ((kb_w + 1) / n_barb)
        if abs(0.5 * (a0 + a1) - math.pi) < 0.16:
            # West barbican arched lintel above Lugou Bridge approach axis (`Z = 6.6..10.8m`)
            wp.box((-48.0, 0.0, 8.7), (7.5, 12.5, 4.2), m.wanping_brick)
            continue
        bx0, by0 = -48.0 * math.sin(a0 - math.pi * 0.5), 46.0 * math.cos(a0 - math.pi * 0.5)
        bx1, by1 = -48.0 * math.sin(a1 - math.pi * 0.5), 46.0 * math.cos(a1 - math.pi * 0.5)
        wp.beam((bx0, by0, 5.4), (bx1, by1, 5.4), 7.2, 10.8, m.wanping_brick)
        wp.beam((bx0, by0, 11.35), (bx1, by1, 11.35), 0.9, 1.1, m.wanping_brick)
    # Double-Eave Ming Gatehouse Watchtower (`宛平城威严门重檐歇山城楼`, `Z = 11.6..25.8m`)!
    wp.box((0.0, 0.0, 14.8), (10.6, 26.0, 6.4), m.wanping_red)
    wp.box((0.0, 0.0, 18.3), (13.6, 29.8, 1.35), m.pagoda_eave)
    wp.box((0.0, 0.0, 20.6), (8.6, 21.5, 3.4), m.wanping_red)
    wp.cylinder((0.0, -9.0, 22.3), (0.0, 9.0, 22.3), 5.6, m.pagoda_eave, segments=4)
    wp.box((0.0, 0.0, 25.1), (1.2, 19.5, 0.95), m.lugou_marble)

    # =========================================================================
    # 4. NORTH 6TH RING · CHANGPING FUTURE SCIENCE CITY (`昌平未来科学城与温榆河大桥`)
    #    (`(-3303.2, 20187.6)`)
    # =========================================================================
    fsc = ir.batch("六环地标_昌平未来科学城温榆河钢拱大桥与科创双子塔_FutureScienceCity")
    fs = fsc.child((-3303.2, 20187.6, 0.0), math.radians(8.0))
    # Wenyu River (`温榆河`) 220m-wide ecological water basin + waterfront promenade
    fs.box((0.0, 0.0, -0.35), (1450.0, 220.0, 0.35), m.canal_water)
    for sy_f in (-112.0, 112.0):
        fs.box((0.0, sy_f, 0.45), (1450.0, 12.0, 1.3), m.bmc_plaza)
    # Sculpted White Spatial Inclined-Arch Future Science City Bridge (`未来科学城大桥`, `248m` span)
    fs.box((0.0, 0.0, 6.4), (34.0, 256.0, 1.5), m.bmc_plaza)
    for ka_f in range(24):
        t0, t1 = ka_f / 24.0, (ka_f + 1) / 24.0
        y0, y1 = -120.0 + 240.0 * t0, -120.0 + 240.0 * t1
        z0, z1 = 6.6 + 48.0 * math.sin(math.pi * t0), 6.6 + 48.0 * math.sin(math.pi * t1)
        x0, x1 = 9.5 * math.sin(math.pi * t0), 9.5 * math.sin(math.pi * t1)
        fs.beam((x0, y0, z0), (x1, y1, z1), 2.2, 2.4, m.bridge_white)
        if 1 <= ka_f <= 23 and ka_f % 2 == 0:
            fs.cylinder((-14.0, y0, 6.8), (x0, y0, z0), 0.16, m.sail_rib, segments=6)
            fs.cylinder((14.0, y0, 6.8), (x0, y0, z0), 0.16, m.sail_rib, segments=6)
    # 4 Waterfront R&D Innovation Glass Towers (`128m..168m`)
    for fx_t, fy_t, fh_t in ((-145.0, 210.0, 166.0), (148.0, 215.0, 152.0), (-160.0, -215.0, 138.0), (155.0, -210.0, 128.0)):
        fs.box((fx_t, fy_t, fh_t * 0.5), (44.0, 38.0, fh_t), m.bmc_glass_tower)
        for z_r in np.arange(16.0, fh_t, 16.0):
            fs.box((fx_t, fy_t, float(z_r)), (45.2, 39.2, 0.55), m.bridge_white)


def build_beijing_sixth_ring_streetscapes(
    ir_st: DistrictIR,
    sp: GuomaoSitePlan,
    m_st: SimpleNamespace,
    tree_groups: Dict[str, List[str]],
    veh_groups: Dict[str, List[str]],
    gfx: Dict[str, str],
    camera_eyes_xy: Sequence[Tuple[float, float]],
) -> List[Tuple[float, float, float, float]]:
    """Stage 1B: Compiles 11 Major Beijing 6th-Ring (`G4501`) Multi-Level Interchange Flyovers, G4501 Gantries & Curated Precinct Trees/Traffic."""
    bridge_cars: List[Tuple[float, float, float, float]] = []

    def _safe_cam(x: float, y: float, r: float = 6.5) -> bool:
        return all(math.hypot(x - cx, y - cy) >= r for cx, cy in camera_eyes_xy)

    # 1. 11 Major Beijing 6th-Ring Road (`G4501`, `187.6 km` Closure!) Multi-Level Interchange Flyovers!
    ir_st.category = "03_Guomao_Overpass"
    flyovers_6th = [
        ("六环立交_常屯桥京通东六环互通_ChangtunBridge", [(20580.0, -520.0), (20680.0, 380.0)], 8.8, 26.5),
        ("六环立交_施园桥京哈东南六环互通_ShiyuanBridge", [(19850.0, -6350.0), (20250.0, -5450.0)], 8.8, 26.5),
        ("六环立交_李天桥机场南线东六环互通_LitianBridge", [(17150.0, 14100.0), (16650.0, 14950.0)], 8.8, 26.5),
        ("六环立交_六元桥京密东北六环互通_LiuyuanBridge", [(14380.0, 20480.0), (13820.0, 21320.0)], 8.8, 26.5),
        ("六环立交_酸枣岭桥京承北六环互通_SuanzaolingBridge", [(2650.0, 26820.0), (1750.0, 26920.0)], 8.6, 26.0),
        ("六环立交_百葛桥京藏G6北六环互通_BaigeBridge", [(-10620.0, 28720.0), (-11520.0, 28780.0)], 8.8, 26.5),
        ("六环立交_军庄桥西山门头沟西六环互通_JunzhuangBridge", [(-29650.0, 3420.0), (-29760.0, 4320.0)], 8.6, 25.5),
        ("六环立交_黎村桥京港澳西南六环互通_LicunBridge", [(-28850.0, -14850.0), (-28550.0, -15750.0)], 8.6, 25.5),
        ("六环立交_双横桥京开大兴南六环互通_ShuanghengBridge", [(-5120.0, -21320.0), (-4220.0, -21160.0)], 8.8, 26.5),
        ("六环立交_太和桥京沪南六环互通_TaiheBridge", [(7380.0, -18320.0), (8260.0, -17980.0)], 8.8, 26.5),
        ("六环立交_马驹桥京津南六环互通_MajuqiaoBridge", [(12380.0, -15560.0), (13160.0, -14980.0)], 8.8, 26.5),
    ]
    for fnm, fpts, fz, fw in flyovers_6th:
        L = math.hypot(fpts[1][0] - fpts[0][0], fpts[1][1] - fpts[0][1])
        bridge_cars.extend(
            _extrude_viaduct_ribbon(
                ir_st,
                fnm,
                _height_span_samples(fpts, 35.0, 195.0, L - 195.0, L - 35.0, z_peak=fz, step_m=18.0),
                deck_width=fw,
                girder_depth=1.82,
                m=m_st,
                pier_every_m=40.0,
                twin_piers=True,
                lanes_each_way=3,
            )
        )

    # 2. G4501 Green National Expressway Overhead Sign Gantries at Major 6th-Ring Gateways!
    g_mat = ir_st.mat(
        "六环街道·G4501绿底高速门架牌",
        "#ffffff",
        kind="authored_pbr",
        rough=0.34,
        metal=0.10,
        authored_uv=True,
        bc_path=gfx["gfx_sign_g4501_ring6_bc"],
    )
    g_steel = ir_st.mat("六环街道·高速门架热镀锌钢桁架", "#a4aab0", kind="metal", rough=0.38, metal=0.76)
    gantry_b = ir_st.batch("六环设施_G4501国家高速门架导视牌_G4501Gantries", category="08_Street_Props")
    for gx, gy, gyaw in (
        (20630.0, -140.0, 0.0),
        (16900.0, 14520.0, math.radians(32.0)),
        (-11080.0, 28750.0, math.radians(90.0)),
        (7820.0, -18150.0, math.radians(-68.0)),
    ):
        gt = gantry_b.child((gx, gy, 0.0), gyaw)
        for sx_p in (-15.5, 15.5):
            gt.cylinder((sx_p, 0.0, 0.0), (sx_p, 0.0, 16.5), 0.28, g_steel, segments=10)
        gt.beam((-16.0, 0.0, 15.8), (16.0, 0.0, 15.8), 0.55, 0.75, g_steel)
        gt.poster_quad((0.0, -0.45, 15.6), 9.6, 4.6, g_mat)

    # 3. Botanical Ginkgo, Willow, Pine & Sophora Groves + Colleague `A1_Cycle` Bikes & Taxis at 6th-Ring Hero Hubs!
    rng = random.Random(202670)
    ginkgos = tree_groups.get("ginkgo") or tree_groups["sophora"]
    willows = tree_groups.get("willow") or tree_groups["sophora"]
    sophoras = tree_groups["sophora"]

    # 3A. Tongzhou BMC Green Heart Forest Park Ginkgo Avenue & Water-Mirror Promenade Trees!
    for ky_ax in np.arange(-85.0, 185.0, 22.0):
        for sx_ax in (-22.0, 22.0):
            ang_w = math.radians(22.0)
            tx_w = 21625.0 + sx_ax * math.cos(ang_w) - (45.0 + float(ky_ax)) * math.sin(ang_w)
            ty_w = -3185.0 + sx_ax * math.sin(ang_w) + (45.0 + float(ky_ax)) * math.cos(ang_w)
            if _safe_cam(tx_w, ty_w, 8.0):
                ir_st.add_instance(rng.choice(ginkgos), (tx_w, ty_w, 0.42), rng.uniform(0, math.tau), rng.uniform(1.05, 1.32))
    for gx_b in np.arange(21410.0, 21960.0, 22.0):
        for gy_b in (-3225.0, -2915.0):
            if _safe_cam(float(gx_b), gy_b, 8.0):
                ir_st.add_instance(rng.choice(ginkgos), (float(gx_b), gy_b, 0.40), rng.uniform(0, math.tau), rng.uniform(1.05, 1.35))
    for k_cw in range(-8, 9):
        wx_c = 22015.0 + k_cw * 28.0 * math.cos(math.radians(-38.0))
        wy_c = -2605.0 + k_cw * 28.0 * math.sin(math.radians(-38.0))
        if _safe_cam(wx_c, wy_c, 8.0):
            ir_st.add_instance(rng.choice(willows), (wx_c, wy_c, 0.42), rng.uniform(0, math.tau), 1.15)
    # Scatter colleagues' `r46_colleague_a1_cycle` shared bikes outside Tongzhou City Library plaza!
    for kb_c in range(10):
        bx_c = 21432.0 + kb_c * 0.85
        by_c = -3156.0
        if _safe_cam(bx_c, by_c, 4.0):
            ir_st.add_instance("r46_colleague_a1_cycle", (bx_c, by_c, 0.40), math.radians(12.0), 1.0, category="08_Street_Props")

    # 3B. Capital Airport T3 Departures Drop-Off Beijing Taxis & Buses (`Z = 10.95m` on elevated forecourt viaduct!)
    t3_yaw = math.radians(4.8)
    ca_t, sa_t = math.cos(t3_yaw), math.sin(t3_yaw)
    for dx_v, v_proto in ((-58.0, "taxi_beijing"), (-34.0, "car_cc0_black_sedan"), (-12.0, "taxi_beijing"), (18.0, "car_cc0_white_suv"), (48.0, "bus_beijing_9")):
        wx_v = 13010.0 + dx_v * ca_t - (-342.0) * sa_t
        wy_v = 16250.0 + dx_v * sa_t + (-342.0) * ca_t
        if _safe_cam(wx_v, wy_v, 6.0):
            ir_st.add_instance(v_proto, (wx_v, wy_v, 10.93), t3_yaw, 1.0, tag="bridge_traffic")

    # 3C. Lugou Bridge & Wanping Fortress Riverside Weeping Willows & Pines (`永定河堤岸垂柳`)
    for ky_l in (-125.0, -95.0, -65.0, -35.0, 35.0, 65.0, 95.0, 125.0):
        wx_l = -20155.0 - ky_l * 0.08
        wy_l = -6988.0 + ky_l
        if _safe_cam(wx_l, wy_l, 7.5):
            ir_st.add_instance(rng.choice(willows + sophoras), (wx_l, wy_l, 0.25), rng.uniform(0, math.tau), 1.12)

    return bridge_cars
