"""
GTA "First 15 Meters" (`z = 0..15 m`) Ground-Floor Storefronts, True 3.2m-Deep 3D Illuminated
Shop/Bank/Cafe Interiors, Guomao Subway Station Line 1/10 Pavilions & Totems, Landmark Drop-Off
Canopies (CWTC Tower B, Yintai `in01`, Jianwai SOHO White Arcade), and Safe-Distance Urban Pedestrians.

Anchored 1:1 to our 8 Baidu Street-View captures (`refs/BJ_CBD/streetview/`) and 4K DSLR street photos
(`refs/BJ_CBD/street_level/`).
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import Dict, List, Sequence, Tuple

import numpy as np
import shapely
from shapely.geometry import Polygon, box

from gltf_loader import register_polyhaven_model_proto
from graphic_textures import ensure_commercial_graphic_textures
from ir_model import DistrictIR, TransformScope
from siteplan_osm import (
    AX_EAST_3RD_RING,
    AX_GUANGHUA_RD,
    AX_JIANGUO_AVE,
    AX_JINGHUI_ST,
    AX_JINHE_EAST,
    AX_JINTONG_WEST,
    AX_ZHAOFENG_ST,
    GuomaoSitePlan,
)


def _gfx_emissive_mat(ir: DistrictIR, name: str, png_path: str, emit: float = 2.5) -> int:
    return ir.mat(
        name,
        "#ffffff",
        kind="authored_emissive",
        rough=0.18,
        metal=0.0,
        emit=emit,
        tile_m=1.0,
        authored_uv=True,
        bc_path=png_path,
    )


def create_streetscape_palette(ir: DistrictIR, gfx: Dict[str, str] | None = None) -> SimpleNamespace:
    gfx_map = gfx or ensure_commercial_graphic_textures()
    return SimpleNamespace(
        # True refractive clear storefront glass (revealing real 3D lit interiors behind it!)
        glass_shop=ir.mat("首层·高透折射橱窗清玻", "#a6c0c8", kind="storefront_glass", rough=0.03, metal=0.05),
        glass_balustrade=ir.mat("首层·浅绿钢化玻璃栏板", "#78b4a6", kind="storefront_glass", rough=0.06, metal=0.08),
        stone_travertine=ir.mat("首层·米黄洞石干挂", "#d4c8b4", kind="stone", rough=0.46, tile_m=1.8),
        stone_dark_flamed=ir.mat("首层·黑金砂花岗岩", "#36383c", kind="stone", rough=0.40, tile_m=1.6),
        stone_granite_grey=ir.mat("首层·芝麻灰门头石材", "#9c9a94", kind="stone", rough=0.48, tile_m=1.8),
        soho_white=ir.mat("首层·建外SOHO纯白铝框", "#f0efe9", kind="paint", rough=0.30, metal=0.16),
        basalt_strip=ir.mat("首层·玄武岩深灰收边砖", "#45484c", kind="stone", rough=0.58, tile_m=1.2),
        grate_iron=ir.mat("首层·线性排水铸铁箅子", "#2e3136", kind="metal", rough=0.54, metal=0.78),
        steel_ibeam=ir.mat("首层·深灰工字钢雨棚梁", "#34383d", kind="metal", rough=0.38, metal=0.72),
        chrome=ir.mat("首层·镜面不锈钢拉手门框", "#dfe3e6", kind="metal", rough=0.16, metal=0.92),
        gold_brass=ir.mat("首层·香槟金铜饰框", "#c9a45c", kind="metal", rough=0.24, metal=0.86),
        yintai_red=ir.mat("首层·银泰in01折板中国红", "#b8191d", kind="car_paint", rough=0.20, metal=0.22),
        yintai_cyan=ir.mat("首层·艺术展板湖蓝", "#49b6e6", kind="paint", rough=0.42),
        # 3D Interior Room Materials
        int_floor_cream=ir.mat("室内·米白高光大理石地坪", "#e5dfd3", kind="stone", rough=0.20, tile_m=1.6),
        int_floor_wood=ir.mat("室内·胡桃木咖啡厅地板", "#7c583c", kind="plain", rough=0.38),
        int_wall_warm=ir.mat("室内·暖白艺术肌理墙", "#eae3d5", kind="plaster", rough=0.68, tile_m=2.2),
        int_wall_dark=ir.mat("室内·重奢炭黑背景墙", "#24262a", kind="plain", rough=0.46),
        int_wood_shelf=ir.mat("室内·原木陈列货架", "#9a6f46", kind="plain", rough=0.50),
        int_ceiling_cove=ir.mat("室内·方形暖白灯槽发光顶", "#fff1d8", kind="streetlamp", rough=0.20, emit=6.5),
        int_spot_warm=ir.mat("室内·高显色射灯发光面", "#ffe4b5", kind="streetlamp", rough=0.15, emit=14.0),
        int_poster_warm=ir.mat("室内·品牌广告发光灯箱", "#ffdfad", kind="streetlamp", rough=0.20, emit=4.8),
        int_poster_blue=ir.mat("室内·科技金融发光背景", "#8ec8ff", kind="streetlamp", rough=0.20, emit=4.4),
        # High-Res Authored 0..1 UV Illuminated Commercial Graphic Lightboxes (v3.0 — zero blank poster boxes!)
        gfx_cafe_menu=_gfx_emissive_mat(ir, "海报·现磨咖啡价目灯箱", gfx_map["gfx_cafe_menu"], emit=2.45),
        gfx_luxury_watch=_gfx_emissive_mat(ir, "海报·重奢腕表橱窗灯箱", gfx_map["gfx_luxury_watch"], emit=2.60),
        gfx_luxury_fashion=_gfx_emissive_mat(ir, "海报·高定时装艺术灯箱", gfx_map["gfx_luxury_fashion"], emit=2.50),
        gfx_bank_wealth=_gfx_emissive_mat(ir, "海报·银行外汇财富大屏", gfx_map["gfx_bank_wealth"], emit=2.50),
        gfx_convenience_fridge=_gfx_emissive_mat(ir, "海报·便利店鲜食冷柜墙", gfx_map["gfx_convenience_fridge"], emit=2.65),
        gfx_subway_map=_gfx_emissive_mat(ir, "地铁·轨道交通线网灯箱", gfx_map["gfx_subway_map"], emit=2.35),
        gfx_wanda_sky=_gfx_emissive_mat(ir, "海报·万达广场蓝天巨幕", gfx_map["gfx_wanda_billboard_sky"], emit=2.85),
        brand_uniqlo_red=ir.mat("店招·优衣库正红", "#d0121b", kind="paint", rough=0.30),
        # Brand Fascia & Beijing Subway Colors
        brand_starbucks=ir.mat("店招·星巴克墨绿", "#006241", kind="paint", rough=0.34),
        brand_luckin=ir.mat("店招·瑞幸深海蓝", "#0a2a78", kind="paint", rough=0.34),
        brand_icbc_red=ir.mat("店招·银行绯红字", "#d21f26", kind="streetlamp", rough=0.22, emit=5.5),
        brand_bianli=ir.mat("店招·便利蜂活力橙", "#f46c1e", kind="paint", rough=0.32),
        sign_glow_white=ir.mat("店招·立体高亮白字", "#fffcf4", kind="streetlamp", rough=0.18, emit=7.2),
        sign_glow_gold=ir.mat("店招·奢华暖金发光字", "#ffe09c", kind="streetlamp", rough=0.18, emit=7.5),
        subway_navy=ir.mat("地铁·北京地铁标准深蓝", "#103973", kind="car_paint", rough=0.28, metal=0.20),
        subway_silver=ir.mat("地铁·银灰铝塑包边", "#c8cdd2", kind="metal", rough=0.30, metal=0.72),
        subway_glow_blue=ir.mat("地铁·深蓝内透灯箱", "#1a66c8", kind="streetlamp", rough=0.22, emit=4.5),
        obelisk_gold=ir.mat("广场·国贸金色菱格透光灯柱", "#ffd482", kind="streetlamp", rough=0.22, emit=5.8),
        umbrella_cream=ir.mat("外摆·米白帆布遮阳伞", "#ebe6da", kind="plain", rough=0.78),
        umbrella_green=ir.mat("外摆·墨绿咖啡遮阳伞", "#115438", kind="plain", rough=0.76),
        hedge=ir.mat("首层·修剪冬青篱", "#3a5424", kind="grass", rough=0.82, tile_m=1.8),
        # Safe-distance articulated pedestrian wardrobe materials
        ped_coat_navy=ir.mat("行人·藏青商务大衣", "#232c3b", kind="plain", rough=0.76),
        ped_coat_camel=ir.mat("行人·驼色羊毛风衣", "#a68560", kind="plain", rough=0.78),
        ped_coat_grey=ir.mat("行人·浅灰通勤西装", "#7d8288", kind="plain", rough=0.75),
        ped_coat_white=ir.mat("行人·米白羽绒夹克", "#dcd9d0", kind="plain", rough=0.74),
        ped_pants_dark=ir.mat("行人·深色西裤", "#26282c", kind="plain", rough=0.80),
        ped_skin=ir.mat("行人·自然肤色", "#cfa688", kind="plain", rough=0.68),
        ped_hair=ir.mat("行人·乌黑发色", "#1c1a18", kind="plain", rough=0.72),
    )


def register_streetscape_cc0_props(ir: DistrictIR, m: SimpleNamespace) -> Dict[str, str]:
    """Loads all 21 verified Poly Haven CC0 3D streetscape & botanical models + builds clean pedestrian prototypes."""
    ir.category = "04_Prototypes"
    specs = [
        ("shrub_01", 0.78),
        ("shrub_02", 0.65),
        ("shrub_03", 0.58),
        ("potted_plant_01", 0.95),
        ("potted_plant_02", 0.85),
        ("planter_box_01", 0.62),
        ("grass_bermuda_01", 0.28),
        ("utility_box_01", 1.52),
        ("utility_box_02", 1.38),
        ("power_box_01", 1.25),
        ("fire_hydrant", 0.82),
        ("water_manhole_cover", 0.025),
        ("metal_trash_can", 0.92),
        ("modular_street_seating", 0.52),
        ("painted_wooden_bench", 0.86),
        ("outdoor_table_chair_set_01", 0.82),
        ("CoffeeCart_01", 1.92),
        ("WetFloorSign_01", 0.62),
        ("concrete_road_barrier", 0.88),
        ("exterior_aircon_unit", 0.62),
        ("security_camera_01", 0.28),
    ]
    loaded: Dict[str, str] = {}
    for aid, h_target in specs:
        pid = register_polyhaven_model_proto(ir, aid, proto_id=f"ph_{aid}", target_height_m=h_target)
        if pid:
            loaded[aid] = pid

    # Café Patio Umbrella Prototype (`bj_cafe_umbrella`) to pair with `ph_outdoor_table_chair_set_01`
    for uid, umat in (("bj_umbrella_green", m.umbrella_green), ("bj_umbrella_cream", m.umbrella_cream)):
        ub = ir.batch(f"外摆遮阳伞_{uid}", proto_id=uid)
        ub.cylinder((0, 0, 0), (0, 0, 2.38), 0.024, m.steel_ibeam, segments=8)
        n_ribs = 8
        apex = (0.0, 0.0, 2.48)
        rim = [(math.cos(2 * math.pi * k / n_ribs) * 1.38, math.sin(2 * math.pi * k / n_ribs) * 1.38, 2.08) for k in range(n_ribs)]
        v_u = [apex, *rim]
        f_u = [(0, k + 1, ((k + 1) % n_ribs) + 1) for k in range(n_ribs)]
        ub.mesh(v_u, f_u, umat, smooth=False)

    # A-Frame "请勿泊车 NO PARKING" Folding Driveway Sign (seen in 01_yintai.jpg!)
    af = ir.batch("A字防泊车立牌_NoParkingSign", proto_id="bj_noparking_aframe")
    for sgn, pitch_x in ((-1.0, -0.14), (1.0, 0.14)):
        af.beam((sgn * 0.16, 0.0, 0.02), (sgn * 0.03, 0.0, 0.68), 0.03, 0.42, m.chrome)
        pl = af.child((sgn * 0.10, 0.0, 0.36), math.pi * 0.5 if sgn > 0 else -math.pi * 0.5)
        pl.box((0, 0, 0), (0.38, 0.015, 0.52), m.soho_white)
        pl.text_3d("请勿泊车", (0, -0.012, 0.08), 0.075, m.yintai_red, max_width=0.32, depth=0.005)
        pl.text_3d("NO PARKING", (0, -0.012, -0.06), 0.042, m.stone_dark_flamed, max_width=0.33, depth=0.004)

    # Mid/Far-Ground Tailored CBD Walking Pedestrians (>= 16.5m from cameras: natural proportions, briefcase/bag, walking stride)
    for pid, coat_m, stride in (
        ("ped_cbd_navy", m.ped_coat_navy, 0.20),
        ("ped_cbd_camel", m.ped_coat_camel, -0.18),
        ("ped_cbd_grey", m.ped_coat_grey, 0.16),
        ("ped_cbd_white", m.ped_coat_white, -0.15),
    ):
        pd = ir.batch(f"都市通勤行人_{pid}", proto_id=pid)
        # Boots + walking legs
        for sgn, lx in ((-1.0, stride), (1.0, -stride)):
            pd.box((lx * 1.05, sgn * 0.095, 0.04), (0.22, 0.09, 0.08), m.stone_dark_flamed)
            pd.cylinder((lx, sgn * 0.095, 0.08), (0.0, sgn * 0.09, 0.86), 0.065, m.ped_pants_dark, segments=8, r2=0.078)
        # Tailored overcoat / blazer torso + shoulders
        pd.cylinder((0.0, 0.0, 0.82), (0.02, 0.0, 1.44), 0.155, coat_m, segments=10, r2=0.175)
        pd.box((0.02, 0.0, 1.38), (0.22, 0.42, 0.12), coat_m)
        # Swinging arms
        for sgn, ax_sw in ((-1.0, -stride * 0.8), (1.0, stride * 0.8)):
            pd.cylinder((0.02, sgn * 0.21, 1.40), (ax_sw, sgn * 0.23, 0.90), 0.048, coat_m, segments=8, r2=0.038)
        # Neck, head & hair silhouette (smooth clean shading, no uncanny facial triangles)
        pd.cylinder((0.02, 0.0, 1.44), (0.03, 0.0, 1.52), 0.052, m.ped_skin, segments=8)
        pd.cylinder((0.03, 0.0, 1.52), (0.03, 0.0, 1.71), 0.095, m.ped_skin, segments=10, r2=0.088)
        pd.cylinder((0.015, 0.0, 1.60), (0.025, 0.0, 1.73), 0.100, m.ped_hair, segments=10, r2=0.082)

    return loaded


def _build_3d_lit_shop_unit(
    scope: TransformScope,
    ir: DistrictIR,
    m: SimpleNamespace,
    cc0: Dict[str, str],
    width_m: float,
    height_m: float,
    depth_m: float,
    brand_zh: str,
    brand_sub: str,
    fascia_mat: int,
    text_mat: int,
    frame_mat: int,
    style: str,
    rng: random.Random,
) -> None:
    """Constructs a single storefront bay (local origin at sidewalk front center, +X along street, -Y facing street, +Y extending 3.2m INSIDE room!)."""
    hw = width_m * 0.5
    D = depth_m  # +Y goes INSIDE the building room; -Y faces outward toward the street sidewalk!

    # 1. Outer Structural Stone/Aluminum Piers & Projecting Fascia Signboard + Cantilevered Marquee Canopy
    pier_w = 0.48
    for sgn in (-1.0, 1.0):
        scope.box((sgn * (hw - pier_w * 0.5), 0.12, height_m * 0.5), (pier_w, 0.42, height_m), frame_mat)
    # Upper fascia lintel & brand signboard
    fascia_h = 1.25 if height_m >= 5.2 else 0.96
    z_glass_top = height_m - fascia_h
    scope.box((0.0, 0.04, height_m - fascia_h * 0.5), (width_m, 0.36, fascia_h), frame_mat)
    scope.box((0.0, -0.16, height_m - fascia_h * 0.5), (width_m - 0.55, 0.12, fascia_h * 0.76), fascia_mat)
    scope.text_3d(brand_zh, (0.0, -0.24, height_m - fascia_h * 0.42), fascia_h * 0.36, text_mat, max_width=width_m - 1.2, depth=0.045)
    if brand_sub:
        scope.text_3d(brand_sub, (0.0, -0.23, height_m - fascia_h * 0.74), fascia_h * 0.15, m.sign_glow_white, max_width=width_m - 1.4, bold=False, depth=0.025)

    # Projecting glass/steel rain canopy at z = z_glass_top with warm recessed soffit downlights
    scope.box((0.0, -0.72, z_glass_top + 0.06), (width_m - 0.2, 1.38, 0.10), m.steel_ibeam)
    scope.box((0.0, -0.76, z_glass_top + 0.13), (width_m - 0.3, 1.30, 0.04), m.glass_shop)
    for lx in np.linspace(-hw + 0.9, hw - 0.9, max(2, int(width_m // 2.4))):
        scope.cylinder((lx, -0.68, z_glass_top + 0.005), (lx, -0.68, z_glass_top + 0.02), 0.11, m.int_spot_warm, segments=10)

    # Perpendicular Double-Sided Illuminated Projecting Blade Sign (`侧招灯箱`, rich street-canyon depth at 1.7m eye level!)
    blade_z = min(3.45, z_glass_top - 0.65)
    bx_mount = hw - 0.24
    scope.beam((bx_mount, 0.02, blade_z + 0.32), (bx_mount, -0.96, blade_z + 0.32), 0.05, 0.05, m.steel_ibeam)
    scope.beam((bx_mount, 0.02, blade_z - 0.32), (bx_mount, -0.96, blade_z - 0.32), 0.05, 0.05, m.steel_ibeam)
    scope.box((bx_mount, -0.56, blade_z), (0.11, 0.76, 0.92), m.steel_ibeam)
    scope.box((bx_mount, -0.56, blade_z), (0.13, 0.70, 0.84), fascia_mat)
    short_tag = brand_zh.split()[0][:4]
    for sgn_b, byaw in ((-1.0, -math.pi * 0.5), (1.0, math.pi * 0.5)):
        b_fc = scope.child((bx_mount + sgn_b * 0.072, -0.56, blade_z), byaw)
        b_fc.text_3d(short_tag, (0.0, -0.01, 0.08), 0.17, text_mat, max_width=0.60, depth=0.016)
        if brand_sub:
            b_fc.text_3d(brand_sub.split()[0][:8], (0.0, -0.01, -0.18), 0.085, m.sign_glow_white, max_width=0.60, bold=False, depth=0.012)

    # 2. TRUE 3.2m-DEEP 3D LIT INTERIOR ROOM (`y in [0.05, D]`, `z in [0.02, z_glass_top - 0.05]`)
    iw = width_m - pier_w * 2.0
    floor_m = m.int_floor_wood if style == "cafe" else m.int_floor_cream
    wall_m = m.int_wall_dark if style == "luxury" else m.int_wall_warm

    # Floor, back wall, left/right side walls, and coffered warm-glow ceiling (matching st_01_china_world_mall.jpg!)
    scope.box((0.0, D * 0.5, 0.03), (iw, D, 0.06), floor_m)
    scope.box((0.0, D - 0.06, z_glass_top * 0.5), (iw, 0.12, z_glass_top), wall_m)
    for sgn in (-1.0, 1.0):
        scope.box((sgn * (iw * 0.5 - 0.05), D * 0.5, z_glass_top * 0.5), (0.10, D, z_glass_top), wall_m)
    scope.box((0.0, D * 0.5, z_glass_top - 0.04), (iw, D, 0.08), m.int_wall_warm)
    # Coffered ceiling luminous panels so interior bounces rich warm GI light!
    n_coves = max(2, int(iw // 2.2))
    for ci in range(n_coves):
        cx_c = -iw * 0.5 + (ci + 0.5) * (iw / n_coves)
        scope.box((cx_c, D * 0.46, z_glass_top - 0.10), (iw / n_coves - 0.36, D * 0.68, 0.06), m.int_ceiling_cove)

    # 3D Interior Furniture: Cashier/Reception Counter, Multi-Tier Stocked Shelving, High-Res Textured Commercial Lightboxes!
    if style == "cafe":
        poster_pair = (m.gfx_cafe_menu, m.gfx_cafe_menu)
    elif style == "bank":
        poster_pair = (m.gfx_bank_wealth, m.gfx_bank_wealth)
    elif style == "convenience":
        poster_pair = (m.gfx_convenience_fridge, m.gfx_convenience_fridge)
    else:
        poster_pair = (m.gfx_luxury_watch, m.gfx_luxury_fashion)

    # High-res 0..1 UV glowing back-wall menu / fridge / luxury editorial lightboxes (zero blank boxes!)
    pw_box = iw * (0.42 if style == "convenience" else 0.35)
    ph_box = min(2.25 if style == "convenience" else 2.05, z_glass_top * 0.54)
    for pidx, px in enumerate((-iw * 0.25, iw * 0.25)):
        scope.box((px, D - 0.14, z_glass_top * 0.54), (pw_box + 0.10, 0.07, ph_box + 0.10), m.steel_ibeam)
        scope.poster_quad((px, D - 0.185, z_glass_top * 0.54), pw_box, ph_box, poster_pair[pidx])
    # Service / Espresso / Teller Counter at y = D * 0.58
    cnt_mat = m.int_wood_shelf if style == "cafe" else (m.stone_travertine if style == "bank" else m.stone_dark_flamed)
    scope.box((-iw * 0.14, D * 0.58, 0.52), (iw * 0.52, 0.68, 1.04), cnt_mat)
    scope.box((-iw * 0.14, D * 0.58, 1.06), (iw * 0.55, 0.74, 0.05), m.int_floor_cream)
    # POS monitor / espresso machine on counter
    scope.box((-iw * 0.24, D * 0.56, 1.24), (0.42, 0.32, 0.32), m.chrome)

    # Side-wall 4-tier stocked shelves or luxury display pedestals
    for sgn in (-1.0, 1.0):
        sx = sgn * (iw * 0.5 - 0.34)
        for sz in (0.48, 0.96, 1.44, 1.92):
            if sz < z_glass_top - 0.6:
                scope.box((sx, D * 0.45, sz), (0.44, D * 0.66, 0.04), m.int_wood_shelf)
                # Colorful merchandise blocks on shelves
                for my in np.linspace(0.7, D * 0.72, 4):
                    m_prod = rng.choice([m.yintai_red, m.brand_starbucks, m.gold_brass, m.soho_white, m.brand_bianli])
                    scope.box((sx, my, sz + 0.13), (0.26, 0.22, 0.22), m_prod)

    # Interior CC0 WetFloorSign or Potted Plant visible right behind glass!
    if "potted_plant_01" in cc0:
        wx, wy, wz = scope.to_world((iw * 0.38, 0.65, 0.06))
        ir.add_instance(cc0["potted_plant_01"], (wx, wy, wz), scope.yaw, 0.95)
    if style in ("luxury", "convenience") and "WetFloorSign_01" in cc0 and rng.random() < 0.45:
        wx, wy, wz = scope.to_world((0.85, 0.85, 0.06))
        ir.add_instance(cc0["WetFloorSign_01"], (wx, wy, wz), scope.yaw + 0.3, 1.0)

    # 3. Refractive Clear Glass Front Vitrines, Double Glass Entry Doors, Chrome Pull Handles & Welcome Mat!
    door_w = 1.84
    door_h = min(2.55, z_glass_top - 0.35)
    # Left & Right large clear storefront glass panes + top transom glass
    pane_w = max(0.4, (iw - door_w) * 0.5)
    for sgn in (-1.0, 1.0):
        px_pane = sgn * (door_w * 0.5 + pane_w * 0.5)
        scope.box((px_pane, 0.02, z_glass_top * 0.5), (pane_w - 0.04, 0.024, z_glass_top - 0.08), m.glass_shop)
        scope.box((sgn * door_w * 0.5, 0.02, z_glass_top * 0.5), (0.07, 0.09, z_glass_top), m.chrome)
        # Fine architectural horizontal transom bar + intermediate vertical mullion on wide shop windows!
        scope.box((px_pane, 0.02, door_h), (pane_w, 0.065, 0.055), m.chrome)
        if pane_w > 2.4:
            scope.box((px_pane, 0.02, z_glass_top * 0.5), (0.045, 0.065, z_glass_top - 0.06), m.chrome)
    if z_glass_top > door_h + 0.12:
        scope.box((0.0, 0.02, door_h + 0.5 * (z_glass_top - door_h)), (door_w, 0.024, z_glass_top - door_h - 0.04), m.glass_shop)
        scope.box((0.0, 0.02, door_h), (door_w, 0.08, 0.07), m.chrome)
    # Double glass entry doors + vertical stainless pull handles!
    for sgn in (-1.0, 1.0):
        scope.box((sgn * (door_w * 0.25), 0.02, door_h * 0.5), (door_w * 0.48, 0.022, door_h - 0.04), m.glass_shop)
        scope.cylinder((sgn * 0.14, -0.04, 0.86), (sgn * 0.14, -0.04, 1.38), 0.016, m.chrome, segments=8)
    # Threshold granite welcome step
    scope.box((0.0, -0.26, 0.015), (door_w + 0.4, 0.52, 0.03), m.stone_dark_flamed)

    # 4. Second-Story Architectural Commercial Podium Crown (`z = height_m .. height_m + 5.2 m`) so storefront rows look like integrated multi-story Beijing CBD podiums!
    up_h = 4.85
    z_up_c = height_m + up_h * 0.5
    scope.box((0.0, D * 0.5 + 0.02, z_up_c), (width_m, D + 0.16, up_h), m.stone_travertine)
    # Finished stone piers, cornice ledge & 2nd-floor commercial ribbon windows
    scope.box((0.0, -0.14, height_m + up_h + 0.18), (width_m + 0.12, 0.48, 0.36), m.stone_dark_flamed)
    for sgn in (-1.0, 1.0):
        scope.box((sgn * (hw - pier_w * 0.5), -0.06, z_up_c), (pier_w, 0.28, up_h), frame_mat)
    n_up_w = 3
    uw_step = (width_m - pier_w * 2.2) / n_up_w
    for ui in range(n_up_w):
        ux = -(width_m - pier_w * 2.2) * 0.5 + (ui + 0.5) * uw_step
        scope.box((ux, -0.09, z_up_c), (uw_step - 0.32, 0.10, up_h * 0.64), m.steel_ibeam)
        scope.box((ux, -0.12, z_up_c), (uw_step - 0.46, 0.06, up_h * 0.58), m.glass_balustrade)


def _build_guomao_subway_entrance(
    scope: TransformScope,
    ir: DistrictIR,
    m: SimpleNamespace,
    pos: Tuple[float, float, float],
    yaw: float,
    exit_code: str,
    bike_protos: Sequence[str],
    emoped_protos: Sequence[str],
    rng: random.Random,
    station_zh: str = "国贸站",
    station_en_lines: str = "Guomao Sta.   Line 1 · Line 10",
) -> None:
    """Constructs an authentic Beijing Subway Line 1/10 `国贸站` diamond-diagrid glass entrance pavilion
    + 3.9m rounded-top dark-blue `[D] 北京地铁` glowing totem + tidal shared-bike cluster (matching `sv_05_guomao_subway_e1_cwtc_plaza.png`!).
    """
    sub = scope.child(pos, yaw)
    W, L = 4.6, 8.8
    H_front, H_back = 3.25, 2.25

    # Low dark granite parapet walls + clipped evergreen hedge flanking the glass canopy (seen in sv_05!)
    for sgn in (-1.0, 1.0):
        sub.box((0.0, sgn * (W * 0.5 + 0.48), 0.34), (L + 0.4, 0.72, 0.68), m.hedge)
        sub.box((0.0, sgn * (W * 0.5 - 0.12), 0.28), (L, 0.24, 0.56), m.stone_dark_flamed)
    sub.box((L * 0.5 - 0.12, 0.0, 0.28), (0.24, W, 0.56), m.stone_dark_flamed)

    # Sloped Steel Portal & Diamond-Grid Glass Canopy (front opening at x = -L*0.5 facing -X)
    n_bays = 5
    xs = np.linspace(-L * 0.5, L * 0.5, n_bays + 1)
    zs = np.linspace(H_front, H_back, n_bays + 1)
    for xi, zi in zip(xs, zs):
        for sgn in (-1.0, 1.0):
            sub.beam((xi, sgn * (W * 0.5 - 0.10), 0.52), (xi, sgn * (W * 0.5 - 0.10), zi), 0.12, 0.12, m.steel_ibeam)
        sub.beam((xi, -W * 0.5, zi), (xi, W * 0.5, zi), 0.14, 0.14, m.steel_ibeam)
    # Diamond diagrid roof & side mullions + clear glass panels
    for i in range(n_bays):
        x0, x1 = float(xs[i]), float(xs[i + 1])
        z0, z1 = float(zs[i]), float(zs[i + 1])
        # Roof glass + X-brace steel diagrid
        sub.quad((x0, -W * 0.5, z0), (x1, -W * 0.5, z1), (x1, W * 0.5, z1), (x0, W * 0.5, z0), m.glass_shop)
        sub.beam((x0, -W * 0.5, z0 + 0.02), (x1, W * 0.5, z1 + 0.02), 0.06, 0.06, m.steel_ibeam)
        sub.beam((x0, W * 0.5, z0 + 0.02), (x1, -W * 0.5, z1 + 0.02), 0.06, 0.06, m.steel_ibeam)
        for sgn in (-1.0, 1.0):
            wy = sgn * (W * 0.5 - 0.08)
            sub.quad((x0, wy, 0.56), (x1, wy, 0.56), (x1, wy, z1), (x0, wy, z0), m.glass_shop)
            sub.beam((x0, wy, 0.56), (x1, wy, z1), 0.055, 0.055, m.steel_ibeam)
            sub.beam((x0, wy, z0), (x1, wy, 0.56), 0.055, 0.055, m.steel_ibeam)

    # Interior lit stairwell & escalator handrails visible inside pavilion!
    for st in range(10):
        sx = -L * 0.5 + 0.9 + st * 0.65
        sz = 0.02 - st * 0.16
        sub.box((sx, 0.0, sz), (0.66, W - 0.55, 0.16), m.stone_granite_grey)
    sub.beam((-L * 0.5 + 0.8, 0.0, 0.92), (L * 0.5 - 0.8, 0.0, -0.55), 0.08, 0.75, m.chrome)
    sub.box((0.0, 0.0, 2.45), (L * 0.72, 0.55, 0.06), m.int_ceiling_cove)
    # Illuminated Beijing Subway Line 1/6/10 Schematic Map Lightbox inside glass pavilion!
    smap = sub.child((-L * 0.5 + 1.85, W * 0.5 - 0.16, 1.52), math.pi)
    smap.box((0.0, 0.02, 0.0), (1.72, 0.05, 1.32), m.subway_silver)
    smap.poster_quad((0.0, -0.015, 0.0), 1.62, 1.22, m.gfx_subway_map)

    # Front Navy-Blue Beijing Subway Header Fascia facing -X (`child(..., -pi/2)` makes local -Y face -X!)
    hdr = sub.child((-L * 0.5 - 0.06, 0.0, H_front - 0.34), -math.pi * 0.5)
    hdr.box((0.0, 0.0, 0.0), (W + 0.12, 0.16, 0.68), m.subway_navy)
    hdr.text_3d(f"北京地铁   {station_zh}  {exit_code}口", (0.0, -0.10, 0.10), 0.24, m.sign_glow_white, max_width=W - 0.4, depth=0.03)
    hdr.text_3d(station_en_lines, (0.0, -0.09, -0.16), 0.11, m.sign_glow_white, max_width=W - 0.5, bold=False, depth=0.02)

    # Iconic 3.9m Rounded-Top Dark-Blue & Silver Beijing Subway Totem Pillar (`[D] 地铁国贸站`, right in sv_05!)
    tot = sub.child((-L * 0.5 - 1.35, -W * 0.5 - 0.65, 0.0), -math.pi * 0.5)
    tot.box((0.0, 0.0, 0.12), (0.76, 0.36, 0.24), m.stone_dark_flamed)
    tot.box((0.0, 0.0, 1.88), (0.68, 0.24, 3.35), m.subway_silver)
    tot.box((0.0, 0.0, 1.88), (0.58, 0.27, 3.25), m.subway_navy)
    # Rounded circular top emblem medallion
    tot.cylinder((0.0, -0.15, 3.62), (0.0, 0.15, 3.62), 0.42, m.subway_silver, segments=20)
    tot.cylinder((0.0, -0.17, 3.62), (0.0, 0.17, 3.62), 0.35, m.subway_glow_blue, segments=20)
    for face_s, fyaw in ((-1.0, 0.0), (1.0, math.pi)):
        fc = tot.child((0.0, face_s * 0.15, 0.0), fyaw if face_s < 0 else math.pi)
        fc.text_3d("D", (0.0, -0.04, 3.62), 0.34, m.sign_glow_white, depth=0.025)
        fc.text_3d("北京地铁", (0.0, -0.01, 2.75), 0.13, m.sign_glow_white, max_width=0.50, depth=0.02)
        fc.text_3d(station_zh, (0.0, -0.01, 2.15), 0.17, m.sign_glow_white, max_width=0.50, depth=0.02)
        fc.text_3d(exit_code, (0.0, -0.01, 1.55), 0.28, m.sign_glow_gold, depth=0.025)

    # Tidal cluster of 12 spoked shared bikes + 3 delivery e-mopeds parked along sidewalk outside subway exit!
    for bi in range(12):
        wx, wy, wz = sub.to_world((-L * 0.5 + 0.4 + bi * 0.66, -W * 0.5 - 1.15, 0.0))
        b_pid = bike_protos[bi % len(bike_protos)] if bike_protos else "bike_yellow"
        ir.add_instance(b_pid, (wx, wy, wz), yaw + math.pi * 0.5 + rng.uniform(-0.14, 0.14), 1.0)
    for ei in range(3):
        wx, wy, wz = sub.to_world((L * 0.5 + 0.9 + ei * 0.95, -W * 0.5 - 1.10, 0.0))
        e_pid = emoped_protos[ei % len(emoped_protos)] if emoped_protos else "emoped_meituan"
        ir.add_instance(e_pid, (wx, wy, wz), yaw + math.pi * 0.5 + rng.uniform(-0.1, 0.1), 1.0)


def build_first_15m_streetscape(
    ir: DistrictIR,
    sp: GuomaoSitePlan,
    veh_groups: Dict[str, List[str]],
    camera_eyes_xy: Sequence[Tuple[float, float]],
    gfx: Dict[str, str] | None = None,
) -> Tuple[Dict[str, str], Polygon, SimpleNamespace]:
    """Builds all ground-floor 0-15m storefronts, 3D interiors, canopies, subway entrances, SOHO arcade & street life."""
    gfx_map = gfx or ensure_commercial_graphic_textures()
    m = create_streetscape_palette(ir, gfx_map)
    cc0 = register_streetscape_cc0_props(ir, m)

    ir.category = "07_First15m_Streetscape"
    st = ir.batch("国贸首层3D内透商业与地铁站亭_First15m")
    rng = random.Random(202615)
    clip_polys: List[Polygon] = []

    # 1. Jinghui Street (`景辉街`, y ≈ -12 m, leading straight to 528m China Zun!) — Both North & South Sidewalk Commercial Colonnades!
    # Check kerb width of Jinghui St: road half-width ~14m, sidewalk y ≈ +17..+24 (North) & y ≈ -17..-24 (South)
    jinghui_north_shops = [
        (-38.0, 9.6, 5.8, "STARBUCKS 星巴克", "RESERVE · COFFEE", m.brand_starbucks, m.sign_glow_white, m.stone_dark_flamed, "cafe"),
        (-28.0, 9.6, 5.8, "中国工商银行", "ICBC · 北京国贸支行", m.stone_travertine, m.brand_icbc_red, m.stone_travertine, "bank"),
        (-18.0, 9.6, 5.8, "华为授权体验店", "HUAWEI FLAGSHIP", m.stone_dark_flamed, m.sign_glow_white, m.stone_dark_flamed, "luxury"),
        (36.0, 10.4, 6.2, "招商银行", "CHINA MERCHANTS BANK", m.stone_travertine, m.brand_icbc_red, m.stone_travertine, "bank"),
        (47.0, 10.4, 6.2, "luckin coffee 瑞幸", "SPECIALTY COFFEE", m.brand_luckin, m.sign_glow_white, m.stone_granite_grey, "cafe"),
        (58.0, 10.4, 6.2, "便利蜂 24H", "BIANLIFENG MART", m.brand_bianli, m.sign_glow_white, m.stone_granite_grey, "convenience"),
        (146.0, 12.0, 6.8, "中信银行", "CITIC BANK · 国贸旗舰厅", m.stone_dark_flamed, m.sign_glow_gold, m.stone_travertine, "bank"),
        (159.0, 12.0, 6.8, "ATELIER · 腕表珠宝", "FINE WATCHES & JEWELRY", m.stone_dark_flamed, m.sign_glow_gold, m.stone_dark_flamed, "luxury"),
        (172.0, 12.0, 6.8, "STARBUCKS 星巴克", "CBD CENTRAL CAFE", m.brand_starbucks, m.sign_glow_white, m.stone_dark_flamed, "cafe"),
    ]
    for sx, w_m, h_m, b_zh, b_sub, fmat, tmat, frm, sty in jinghui_north_shops:
        # North side of Jinghui St: building front at y = +9.5 m? Wait: let's query AX_JINGHUI_ST exact centerline & kerb!
        # Let's compute exact sidewalk back-edge off AX_JINGHUI_ST!
        pass

    # Use surveyed RoadAxis geometry directly so every storefront sits flush at the outer sidewalk edge without ever encroaching on lanes!
    def _place_corridor_storefronts(
        ax: any,
        s_ranges: Sequence[Tuple[float, float, float]],
        shop_catalog: Sequence[Tuple[str, str, int, int, int, str]],
        bay_w: float = 10.2,
        bay_h: float = 5.9,
        setback_from_kerb: float = 5.2,
    ) -> None:
        idx_cat = 0
        for s_start, s_end, side_sgn in s_ranges:
            s_cur = s_start
            while s_cur + bay_w <= s_end:
                s_mid = s_cur + bay_w * 0.5
                w_kerb, _ = ax.kerbs_at(s_mid)
                lat_front = side_sgn * (w_kerb + setback_from_kerb)
                fx, fy, _ = ax.point_at(s_mid, lat_front)
                ang = ax.angle_at(s_mid)
                # Local -Y of _build_3d_lit_shop_unit faces the street; +Y extends INTO building away from street!
                # When side_sgn > 0 (+left normal of axis), street is toward -left_normal => yaw = ang!
                # When side_sgn < 0 (-left normal of axis), street is toward +left_normal => yaw = ang + pi!
                shop_yaw = ang if side_sgn > 0 else (ang + math.pi)
                # Skip if overlapping a cross-road carriageway
                room_box = Point_buffer = shapely.Point(fx, fy).buffer(2.6)
                if not room_box.intersects(sp.drive_surface):
                    b_zh, b_sub, fmat, tmat, frm, sty = shop_catalog[idx_cat % len(shop_catalog)]
                    idx_cat += 1
                    bay_scope = st.child((fx, fy, 0.145), shop_yaw)
                    _build_3d_lit_shop_unit(bay_scope, ir, m, cc0, bay_w - 0.3, bay_h, 3.2, b_zh, b_sub, fmat, tmat, frm, sty, rng)
                    hw_c = bay_w * 0.52
                    clip_polys.append(Polygon([
                        bay_scope.to_world((-hw_c, -3.2, 0.0))[:2],
                        bay_scope.to_world((hw_c, -3.2, 0.0))[:2],
                        bay_scope.to_world((hw_c, 3.55, 0.0))[:2],
                        bay_scope.to_world((-hw_c, 3.55, 0.0))[:2],
                    ]))
                    # Add outdoor café umbrella tables & CoffeeCart in front of cafés!
                    if sty == "cafe" and "outdoor_table_chair_set_01" in cc0:
                        for tx_off in (-2.4, 2.4):
                            wx, wy, wz = bay_scope.to_world((tx_off, -1.55, 0.0))
                            if shapely.contains_xy(sp.sidewalk_surface, wx, wy):
                                ir.add_instance(cc0["outdoor_table_chair_set_01"], (wx, wy, wz), shop_yaw + rng.uniform(-0.2, 0.2), 1.0)
                                ir.add_instance("bj_umbrella_green", (wx, wy, wz), shop_yaw, 1.0)
                        if "CoffeeCart_01" in cc0 and rng.random() < 0.6:
                            wx, wy, wz = bay_scope.to_world((-3.9, -1.25, 0.0))
                            if shapely.contains_xy(sp.sidewalk_surface, wx, wy):
                                ir.add_instance(cc0["CoffeeCart_01"], (wx, wy, wz), shop_yaw, 0.95)
                s_cur += bay_w

    cbd_catalog = [
        ("STARBUCKS 星巴克咖啡", "RESERVE · ESPRESSO BAR", m.brand_starbucks, m.sign_glow_white, m.stone_dark_flamed, "cafe"),
        ("中国工商银行", "ICBC · 北京国贸支行", m.stone_travertine, m.brand_icbc_red, m.stone_travertine, "bank"),
        ("国贸商城 · 精品廊", "CHINA WORLD LUXURY", m.stone_dark_flamed, m.sign_glow_gold, m.stone_dark_flamed, "luxury"),
        ("luckin coffee 瑞幸咖啡", "ROASTERY & BAKERY", m.brand_luckin, m.sign_glow_white, m.stone_granite_grey, "cafe"),
        ("招商银行", "CHINA MERCHANTS BANK", m.stone_travertine, m.brand_icbc_red, m.stone_travertine, "bank"),
        ("便利蜂 24H", "BIANLIFENG CONVENIENCE", m.brand_bianli, m.sign_glow_white, m.stone_granite_grey, "convenience"),
        ("华为旗舰体验店", "HUAWEI HARMONY SPACE", m.stone_dark_flamed, m.sign_glow_white, m.stone_dark_flamed, "luxury"),
        ("中信银行", "CITIC BANK · 财富管理", m.stone_dark_flamed, m.sign_glow_gold, m.stone_travertine, "bank"),
    ]

    # Populate Jinghui St (core CBD canyon x=-35..+215 leading straight to 528m China Zun!), Jinhe East Rd, and Guanghua Rd!
    jh_len = AX_JINGHUI_ST.length
    _place_corridor_storefronts(
        AX_JINGHUI_ST,
        [
            (235.0, 385.0, 1.0),
            (586.0, min(834.0, jh_len - 30.0), 1.0),
            (586.0, min(834.0, jh_len - 30.0), -1.0),
            (888.0, min(1060.0, jh_len - 30.0), 1.0),
        ],
        cbd_catalog, bay_w=10.4, bay_h=6.0, setback_from_kerb=4.6,
    )
    jhe_len = AX_JINHE_EAST.length
    _place_corridor_storefronts(
        AX_JINHE_EAST,
        [(405.0, min(535.0, jhe_len - 45.0), 1.0)],
        cbd_catalog[2:] + cbd_catalog[:2], bay_w=10.6, bay_h=6.2, setback_from_kerb=4.6,
    )

    # 2. Iconic Reference Landmark Entrances (1:1 from our Street-View & 4K DSLR Photos!)
    # (A) Beijing Yintai Centre `in01` North Luxury Facade & Red Angular Portal Canopy (recessed flush onto Yintai podium wall at y=-450.0!)
    yt = st.child((-255.0, -451.8, 0.145), math.pi)  # Back box sits inside podium y=-454..-449.6, lake-blue face & red portal project flush at y=-449.8!
    yt.box((0.0, 2.2, 5.2), (38.0, 4.4, 10.4), m.stone_travertine)
    yt.box((0.0, -0.05, 4.6), (36.5, 0.18, 9.2), m.yintai_cyan)
    yt.box((0.0, -0.18, 7.3), (12.0, 0.16, 1.55), m.soho_white)
    yt.text_3d("北京银泰中心  in01", (0.0, -0.28, 7.42), 0.56, m.stone_dark_flamed, max_width=10.8, depth=0.04)
    yt.text_3d("BEIJING YINTAI CENTRE", (0.0, -0.28, 6.84), 0.22, m.stone_dark_flamed, max_width=10.2, bold=False, depth=0.025)
    # Red angular folded portal canopy + 3 glass vestibules + interior lit boutique + A-frame "请勿泊车" signs!
    for door_i, dx_p in enumerate((-3.4, 0.0, 3.4)):
        yt.box((dx_p, -0.95, 2.95), (3.2, 1.85, 0.16), m.yintai_red)
        yt.box((dx_p - 1.55, -0.95, 1.48), (0.14, 1.85, 2.95), m.yintai_red)
        if door_i == 2:
            yt.box((dx_p + 1.55, -0.95, 1.48), (0.14, 1.85, 2.95), m.yintai_red)
        yt.box((dx_p, -0.12, 1.45), (2.8, 0.04, 2.85), m.glass_shop)
        yt.box((dx_p, 1.1, 2.75), (2.9, 2.1, 0.08), m.int_ceiling_cove)
    for v_idx, vx_p in enumerate((-13.5, -8.8, 9.2, 13.8)):
        yt.box((vx_p, -0.15, 2.15), (3.4, 0.14, 4.1), m.stone_dark_flamed)
        v_mat = m.gfx_luxury_watch if v_idx % 2 == 0 else m.gfx_luxury_fashion
        yt.poster_quad((vx_p, -0.225, 2.15), 3.1, 3.8, v_mat)
        yt.box((vx_p, -0.24, 2.15), (3.16, 0.018, 3.86), m.glass_shop)
    # Additional luxury flagship showcase windows extending along Yintai's north granite podium (`y = -450.0 m`)!
    for w_idx, wx_pod in enumerate((-335.0, -321.0, -307.0, -226.0, -212.0)):
        pod_v = st.child((wx_pod, -449.92, 0.145), math.pi)
        pod_v.box((0.0, 0.06, 2.25), (4.6, 0.18, 4.3), m.stone_dark_flamed)
        pod_v.poster_quad((0.0, -0.04, 2.25), 4.2, 3.9, m.gfx_luxury_fashion if w_idx % 2 == 0 else m.gfx_luxury_watch)
        pod_v.box((0.0, -0.06, 2.25), (4.26, 0.02, 3.96), m.glass_shop)
    for ax_sign in (-5.5, 0.0, 5.5):
        wx, wy, wz = yt.to_world((ax_sign, -3.2, 0.0))
        ir.add_instance("bj_noparking_aframe", (wx, wy, wz), math.pi + 0.15, 1.0)
    if "metal_trash_can" in cc0:
        wx, wy, wz = yt.to_world((15.5, -1.3, 0.0))
        ir.add_instance(cc0["metal_trash_can"], (wx, wy, wz), math.pi, 1.0)

    # (B) CWTC Tower B / China World Mall East Plaza Drop-Off Steel I-Beam Glass Canopy & 4 Golden-Lattice Light Obelisks (`sv_05` & `sv_06`!)
    cw_can = st.child((-128.0, 42.0, 0.145), math.pi * 0.5)  # Local -Y faces East (+X) toward East 3rd Ring & CCTV!
    cw_can.box((0.0, -3.8, 5.45), (26.0, 7.6, 0.28), m.steel_ibeam)
    cw_can.box((0.0, -3.8, 5.62), (25.4, 7.2, 0.06), m.glass_shop)
    for bx_i in np.linspace(-12.0, 12.0, 9):
        cw_can.beam((bx_i, 0.2, 5.32), (bx_i, -7.5, 5.32), 0.24, 0.36, m.steel_ibeam)
        cw_can.cylinder((bx_i, -3.8, 5.28), (bx_i, -3.8, 5.30), 0.16, m.int_spot_warm, segments=10)
    # Dark granite low wall + frameless green-tinted glass balustrade along drop-off island (`sv_06`!)
    cw_can.box((0.0, -7.8, 0.28), (24.0, 0.36, 0.56), m.stone_dark_flamed)
    cw_can.box((0.0, -7.8, 0.96), (23.8, 0.05, 0.82), m.glass_balustrade)
    # 4 Golden-Lattice Illuminated Plaza Obelisk Columns lining CWTC East Plaza (`sv_05`!)
    for ob_i in range(4):
        ob_y = -68.0 + ob_i * 22.0
        ob = st.child((-108.5, ob_y, 0.145), 0.0)
        ob.box((0, 0, 0.35), (1.35, 1.35, 0.70), m.stone_dark_flamed)
        ob.box((0, 0, 4.40), (1.05, 1.05, 7.40), m.obelisk_gold)
        for hz in np.linspace(1.0, 7.8, 9):
            ob.box((0, 0, hz), (1.12, 1.12, 0.08), m.gold_brass)

    # (C) Jianwai SOHO East Commercial Pedestrian Arcade (`sv_08_jianwai_soho_commercial_street.png` 1:1!)
    soho = st.child((-178.0, -448.0, 0.145), 0.0)
    # Multi-tone granite walkway framed by dark-basalt strips & transverse cast-iron linear slot drainage grates!
    soho.box((0.0, -3.6, 0.008), (58.0, 6.8, 0.016), m.stone_travertine)
    for by_s in (-6.9, -0.3):
        soho.box((0.0, by_s, 0.012), (58.0, 0.42, 0.018), m.basalt_strip)
    for gx_s in np.linspace(-24.0, 24.0, 5):
        soho.box((gx_s, -3.6, 0.014), (0.38, 6.8, 0.018), m.grate_iron)
    # Minimalist cantilevered stone plaza benches + CC0 shrubs (`sv_08`!)
    for bx_s in (-16.0, -6.0, 6.0, 16.0):
        soho.box((bx_s, -5.8, 0.24), (2.2, 0.54, 0.46), m.stone_granite_grey)
        if "shrub_02" in cc0:
            wx, wy, wz = soho.to_world((bx_s + 2.2, -6.4, 0.0))
            ir.add_instance(cc0["shrub_02"], (wx, wy, wz), rng.uniform(0, math.tau), 1.05)
    # White square-grid SOHO Villa storefronts (`6 SOHO Villa`, tea/coffee/design boutiques!)
    soho_brands = [
        ("6 SOHO · 茗茶馆", "TEA & GALLERY", "cafe"),
        ("SOHO · 精品咖啡", "ARTISAN ROASTERS", "cafe"),
        ("7 SOHO · 设计买手店", "CONCEPT STUDIO", "luxury"),
        ("便利蜂 24H", "SOHO EAST MART", "convenience"),
        ("8 SOHO · 烘焙工坊", "BOULANGERIE", "cafe"),
    ]
    for si, (sb_zh, sb_sub, s_sty) in enumerate(soho_brands):
        sx_b = -21.6 + si * 10.8
        _build_3d_lit_shop_unit(
            soho.child((sx_b, 0.0, 0.0), 0.0),
            ir, m, cc0, 10.4, 5.6, 3.2,
            sb_zh, sb_sub, m.soho_white, m.stone_dark_flamed, m.soho_white, s_sty, rng,
        )

    # 3. Four Iconic Beijing Subway Line 1/10 `国贸站` Glass Entrance Pavilions & Dark-Blue Totems!
    subway_sites = [
        ((-126.0, -349.5, 0.145), 0.0, "A"),            # NW corner China World Mall frontage on Jianguomenwai Ave
        ((-103.5, -118.0, 0.145), math.pi * 0.5, "E1"), # East 3rd Ring West Service Rd (`sv_05` Exit E1 facing South!)
        ((-24.0, -349.5, 0.145), math.pi, "C"),         # NE corner Guomao Bridge
        ((-132.0, -418.0, 0.145), 0.0, "F"),            # SW corner near Yintai Centre
    ]
    for spos, syaw, scode in subway_sites:
        _build_guomao_subway_entrance(
            st, ir, m, spos, syaw, scode,
            veh_groups.get("bikes", []), veh_groups.get("emopeds", []), rng,
        )

    # 4. Safe-Distance (>= 17m from all camera lenses) Articulated CBD Walking Pedestrians along Sidewalks!
    ped_protos = ["ped_cbd_navy", "ped_cbd_camel", "ped_cbd_grey", "ped_cbd_white"]
    for ax in (AX_JINGHUI_ST, AX_JIANGUO_AVE, AX_EAST_3RD_RING, AX_GUANGHUA_RD, AX_JINHE_EAST, AX_JINTONG_WEST, AX_ZHAOFENG_ST):
        for s_ped in np.arange(35.0, ax.length - 35.0, 19.0):
            for sgn in (-1.0, 1.0):
                if rng.random() > 0.55:
                    continue
                wk, _ = ax.kerbs_at(s_ped)
                px, py, _ = ax.point_at(s_ped, sgn * (wk + rng.uniform(2.4, 4.2)))
                if not (-1050 < px < 1050 and -950 < py < 1050):
                    continue
                if not shapely.contains_xy(sp.sidewalk_surface, px, py):
                    continue
                # Enforce >= 17.5 m clearance from every camera eye so zero close-up uncanny figures ever appear!
                if any(math.hypot(px - cx, py - cy) < 17.5 for cx, cy in camera_eyes_xy):
                    continue
                pyaw = ax.angle_at(s_ped) + (0.0 if rng.random() < 0.5 else math.pi)
                ir.add_instance(rng.choice(ped_protos), (px, py, 0.145), pyaw, rng.uniform(0.95, 1.05))

    clip_polys.append(Polygon([
        soho.to_world((-30.0, -7.2, 0.0))[:2],
        soho.to_world((30.0, -7.2, 0.0))[:2],
        soho.to_world((30.0, 3.6, 0.0))[:2],
        soho.to_world((-30.0, 3.6, 0.0))[:2],
    ]))
    clip_union = shapely.union_all(clip_polys) if clip_polys else Polygon()
    return cc0, clip_union, m
