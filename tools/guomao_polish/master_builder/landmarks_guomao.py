"""Layers 3 & 4 (Part A) of Greater Guomao (`BeijingGuomao`, `rev_03_polish`) Reconstruction:
Bespoke 2.5x-Zoom Architectural Landmarks with Daytime Interior Blind Backings & Streetview-Verified Podiums.

Covers all Core & Four-Direction Greater Guomao Hero Landmarks (zero `#ffffff` material defaults):
  1. China Zun (`中信大厦·中国尊`, 528m): 36m outward-flaring double-curved woven-rib skirt,
     4 sweeping parabolic wave arch portals, projecting silver-glass entrance canopies at BOTH
     North `1号门` (`GM-05-F`) and East `2号门` (`GM-05-R` fronting unobstructed Jinhe East Rd!),
     clear recessed lobby, granite perimeter bollards, daytime blinds.
  2. CCTV Headquarters (`234m`) & TVCC (`159m`): adaptive OMA steel diagrid, soffit circular oculi,
     rooftop helipad, horizontal stone stepped podium with 6 white satellite dishes, `光华路1号院`
     curved silver entrance monolith, cultural perimeter wall & 31m cellular telecom lattice mast.
  3. CWTC 3A (`330m`), 3B (`296m`), Phase 1/2 (`155m`), China World Hotel & China World Mall East
     (south beige-stone podium + north 2F 11.4m pale cyan-grey fine-mullion Hermès flagship curtain wall
     + 4 golden diamond-lattice obelisks + Tower B steel I-beam glass canopy).
  4. Beijing Yintai Centre `in01` (`250m` red palace-lantern crown + `2x186m` wings): authentic north
     warm-stone square-grid podium, TWO freestanding perforated stone open-lattice lantern pylons (`21.6m` & `16.8m`),
     giant 3D red `YINTAI.COM` lawn sculpture, and curved barrel-vault `HUAWEI` west flagship wing.
  5. Jianwai SOHO East & West (all 19 real OSM narrow-white-frame towers + villas + `SV08` Villa 6 arcade
     + `12号楼` 3-story glass & white-louver commercial podium with low white picket fence) + Reignwood Center.
  6. CBD Skyscraper Ring (`Samsung 260m`, `Sunshine 228m`, `CP Twins 2x238m + 4F white vertical-fin podium`,
     `Taikang 216m`, `China Life 190m`, `Zhongfu 118m cylindrical dome tower`, `Kerry Twins 132m + Kerry Mall`,
     `FFC 265m`, `SK 133m`, `BRTV 北京广播电视台 239m` with mid-height X-braced sky-void).
  7. Four-Direction Expanded CBD Landmarks (`rev_03_polish` deep photographic rebuilds):
     - `The Place 世贸天阶` (`SV09`): 3.2m-deep dark-steel 3D space-frame truss border + 18 tall round silver-grey
       columns + 616-panel multi-hue glowing LED wave sky-canopy + ribbed white east amphitheater shell +
       North & South warm ochre/sandstone European classical palazzo mall facades (arched multi-story windows,
       pilasters, cornices, warm lit 1F/2F luxury shopfronts, outdoor staircase, glass elevator tower, plaza planters).
     - `CBD Wanda Plaza 建国路万达广场` (`SV11`): monumental 2F cream-champagne stone colonnade + Entrance A marquee
       canopy + closely-spaced vertical cream/champagne stone pilasters & recessed dark glass bays + `万达广场` /
       `新世界百货` / `万达影城` colorful commercial lightboxes & freestanding 3D sky-meadow LED display + forecourt
       manicured hedge beds, spherical shrubs & yellow-black traffic cones + Gemdale Twins.
     - `Beijing SKP 华贸SKP` (`SV21`): warm dark rose-bronze / metallic champagne vertical fin grille & perforated
       luxury facade + double champagne cornice + 1F-2F glazed warm-lit luxury corner & arcade vitrines
       (Prada/Gucci/Chanel/LV) + bold glowing red 3D rooftop `SKP` letters + sloped crystal glass atrium +
       all 3 tall China Central Place (`华贸中心`) silver-grey international office towers + JW Marriott & Ritz-Carlton.
     - `Jingguang 209m + WFC Crystal Twins + Parkview Green 88m Glass Pyramid`.
"""

from __future__ import annotations

import math
from random import Random
from types import SimpleNamespace
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient


def make_landmark_palette(ir: Any, gfx: Dict[str, str] | None = None) -> SimpleNamespace:
    def m(name: str, col: str, kind: str = "plain", rough: float = 0.5, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.4, **kw: Any) -> int:
        assert col.strip().lower() != "#ffffff", f"Accidental #ffffff forbidden on {name}"
        return ir.mat(name, col, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m, **kw)

    return SimpleNamespace(
        # Translucent Curtain & Storefront Glasses (exported as Non-Nanite translucent M_AS2_ArchGlass_V2)
        glass_zun=m("地标·中国尊银蓝镀膜幕墙", "#7094ae", kind="curtain_glass", rough=0.06, metal=0.45),
        glass_cctv=m("地标·央视灰蓝高反幕墙", "#5d778b", kind="curtain_glass", rough=0.07, metal=0.46),
        glass_cwtc=m("地标·国贸冰蓝晶莹幕墙", "#6d92aa", kind="curtain_glass", rough=0.06, metal=0.42),
        glass_hermes=m("地标·爱马仕浅青灰细竖梃幕墙", "#8db0ad", kind="clear_glass", rough=0.04, metal=0.14),
        glass_bronze=m("地标·国贸一二期香槟金幕墙", "#827057", kind="curtain_glass", rough=0.08, metal=0.48),
        glass_skp_dark=m("地标·SKP烟熏古铜深色幕墙", "#3b3433", kind="curtain_glass", rough=0.07, metal=0.52),
        glass_rose=m("地标·华彬中心玫瑰古铜幕墙", "#9e6b66", kind="curtain_glass", rough=0.07, metal=0.50),
        glass_dark=m("地标·深灰蓝商业幕墙", "#344655", kind="curtain_glass", rough=0.08, metal=0.40),
        glass_sapphire=m("地标·京广209m深宝蓝幕墙", "#244c78", kind="curtain_glass", rough=0.06, metal=0.52),
        glass_clear=m("地标·首层大堂超白高透清玻", "#9ec0c8", kind="storefront_glass", rough=0.03, metal=0.06),
        # Daytime Multi-Tone Interior Office Blinds & Illuminated Lobby / Vitrine Cores
        blinds=[
            m("室内·日间百叶浅灰白", "#c8ced4", kind="plaster", rough=0.72),
            m("室内·日间百叶米白", "#d4cfc4", kind="plaster", rough=0.74),
            m("室内·日间办公中灰蓝", "#7e8e9c", kind="plaster", rough=0.70),
            m("室内·日间办公深影灰", "#4c5864", kind="plaster", rough=0.76),
        ],
        lobby_warm=m("室内·大堂暖白发光天棚", "#fcebd0", kind="streetlamp", rough=0.20, emit=3.6),
        vitrine_gold=m("室内·奢侈品暖金橱窗内透", "#fae1b4", kind="streetlamp", rough=0.22, emit=2.9),
        vitrine_warm_rose=m("室内·奢侈品香槟粉橱窗内透", "#f4d2be", kind="streetlamp", rough=0.24, emit=2.4),
        lobby_wall=m("室内·大堂米黄洞石内墙", "#dfd5c3", kind="stone", rough=0.46, tile_m=2.0),
        # Structural Metals & Mullions
        fin_champagne=m("地标·中国尊香槟银铝翼", "#d2cdc0", kind="metal", rough=0.24, metal=0.80),
        fin_silver=m("地标·亮银阳极氧化铝翼", "#d8dde2", kind="metal", rough=0.22, metal=0.84),
        fin_huamao=m("地标·华贸国际银灰幕墙铝框", "#c4ccd4", kind="metal", rough=0.25, metal=0.78),
        fin_white=m("地标·正大裙房纯白竖向百叶", "#f1f2ee", kind="paint", rough=0.30, metal=0.16),
        diagrid_steel=m("地标·央视钛灰外筒钢构", "#4d565f", kind="metal", rough=0.32, metal=0.76),
        steel_dark=m("地标·深炭灰幕墙钢构", "#282d34", kind="metal", rough=0.38, metal=0.68),
        truss_black=m("地标·天幕深黑空间钢桁架", "#1f242b", kind="metal", rough=0.36, metal=0.74),
        elev_frame=m("地标·世贸观光梯青灰钢构", "#7d908d", kind="metal", rough=0.30, metal=0.66),
        bronze_skp=m("地标·SKP玫瑰古铜金属竖肋", "#865d4e", kind="metal", rough=0.26, metal=0.82),
        champagne_skp=m("地标·SKP香槟银金属穿孔板", "#c6bdb2", kind="metal", rough=0.28, metal=0.74),
        bronze_dark_skp=m("地标·SKP深古铜雨棚钢框", "#382c28", kind="metal", rough=0.32, metal=0.76),
        gold_brass=m("地标·香槟金铜饰", "#cca65a", kind="metal", rough=0.24, metal=0.86),
        louver_dark=m("地标·避难层深灰金属百叶", "#2b3138", kind="metal", rough=0.50, metal=0.55),
        tvcc_zinc=m("地标·北配楼钛锌折板", "#5e5c58", kind="metal", rough=0.38, metal=0.68),
        # Architectural Stones, European Classical Palazzos & Plaza Pavers
        stone_warm=m("地标·国贸米黄干挂莱姆石", "#d6cbb9", kind="stone", rough=0.50, tile_m=2.2),
        stone_wanda=m("地标·万达香槟米白竖肋石材", "#e2d6c1", kind="stone", rough=0.46, tile_m=2.0),
        stone_wanda_sp=m("地标·万达浅香槟层间石材", "#c8baa2", kind="stone", rough=0.52, tile_m=2.0),
        stone_cctv=m("地标·央视台基浅灰白花岗岩", "#cbc9c2", kind="stone", rough=0.52, tile_m=2.4),
        stone_dark=m("地标·基座深芝麻黑花岗岩", "#484b4f", kind="stone", rough=0.48, tile_m=2.0),
        stone_yintai=m("地标·银泰暖灰褐干挂花岗岩", "#9a8274", kind="stone", rough=0.52, tile_m=2.2),
        stone_zhongfu=m("地标·中服大厦米白古典干挂石", "#d8cfc0", kind="stone", rough=0.50, tile_m=2.2),
        stone_sand=m("地标·世贸天阶欧式暖赭砂岩", "#d4b68c", kind="stone", rough=0.52, tile_m=2.2),
        stone_sand_rustic=m("地标·世贸天阶首层重块暖褐石", "#9b7d5e", kind="stone", rough=0.58, tile_m=1.8),
        stone_sand_trim=m("地标·欧式雕花浅米白线脚", "#e8dec9", kind="stone", rough=0.46, tile_m=1.8),
        stone_classical_blue=m("地标·世贸南翼古典灰蓝石材", "#9aa6b2", kind="stone", rough=0.50, tile_m=2.0),
        paver_place_coral=m("广场·世贸天阶暖珊瑚花岗岩_paver", "#b87a66", kind="square_pavers", rough=0.64, tile_m=1.8),
        paver_place_cream=m("广场·世贸天阶米白洞石铺装_paver", "#d2c8b4", kind="square_pavers", rough=0.62, tile_m=1.8),
        paver_place_slate=m("广场·世贸天阶深灰板岩收边_paver", "#575c62", kind="square_pavers", rough=0.60, tile_m=1.6),
        stone_rose_jg=m("地标·京广暖红棕花岗岩裙房", "#8d6256", kind="stone", rough=0.46, tile_m=2.0),
        white_soho=m("地标·建外SOHO纯白窄框铝板", "#f0efe9", kind="paint", rough=0.32, metal=0.16),
        shell_white=m("地标·世贸东端白色贝壳剧场罩", "#e8e9e4", kind="paint", rough=0.36, metal=0.12),
        helipad_deck=m("地标·屋面深灰混凝土甲板", "#474c52", kind="concrete", rough=0.72, tile_m=3.2),
        # Landscape & Street Props inside Landmark Forecourts
        hedge_lush=m("景观·前场修剪冬青绿篱_hedge0", "#2f5225", kind="leaf", rough=0.78),
        shrub_sphere=m("景观·前场球形冬青灌木_shrub", "#3a632c", kind="leaf", rough=0.76),
        bark_tree=m("树木·广场乔木树干_bark", "#5a4f44", kind="plain", rough=0.86),
        stake_wood=m("树木·冬季护树三角杉木桩_bark", "#9c7e58", kind="plain", rough=0.82),
        leaf_spring=m("树木·商业街早春嫩绿树冠_leaf", "#567a3a", kind="leaf", rough=0.72),
        cone_yellow=m("市政·警示锥荧光黄_haz", "#efb622", kind="paint", rough=0.36),
        cone_black=m("市政·警示锥橡胶黑_haz", "#22252a", kind="paint", rough=0.64),
        shop_crimson=m("商业·优衣库红酒红门头", "#9c2224", kind="paint", rough=0.34),
        # Emissive Crowns, Multi-Hue SkyScreen LED Artwork & Commercial Lightboxes (zero #ffffff!)
        lantern_red=m("地标·银泰中国红宫灯透光核", "#b8221c", kind="streetlamp", rough=0.26, emit=1.15),
        yintai_red_solid=m("地标·银泰YINTAI红雕塑烤漆", "#cc1b22", kind="paint", rough=0.24, metal=0.18),
        crown_gold=m("地标·塔冠暖金内透光", "#ffd89a", kind="streetlamp", rough=0.22, emit=2.2),
        obelisk_gold=m("地标·国贸广场金色菱格灯柱", "#ffd480", kind="streetlamp", rough=0.22, emit=4.2),
        sign_blue_citic=m("地标·中国尊深蓝导视牌", "#12468c", kind="paint", rough=0.28, metal=0.15),
        sign_white=m("地标·高亮立体暖白字", "#faf6ec", kind="streetlamp", rough=0.20, emit=4.8),
        sign_gold=m("地标·商业暖金立体发光字", "#ffe09c", kind="streetlamp", rough=0.20, emit=4.8),
        sign_red=m("地标·塔顶红色立体发光字", "#eb2227", kind="streetlamp", rough=0.20, emit=5.4),
        # 8-Color Rich Emissive LED Palette for The Place SkyScreen & Wanda / Retail Lightboxes
        led_sapphire=m("天幕·深海星蓝LED", "#194ec4", kind="streetlamp", rough=0.18, emit=2.5),
        led_sky=m("天幕·晴空蔚蓝LED", "#2486e4", kind="streetlamp", rough=0.18, emit=2.7),
        led_cyan=m("天幕·极光青蓝LED", "#22c0dc", kind="streetlamp", rough=0.18, emit=2.9),
        led_emerald=m("天幕·翡翠碧绿LED", "#26b888", kind="streetlamp", rough=0.18, emit=2.6),
        led_meadow=m("灯箱·生态草坪翠绿LED", "#4eb242", kind="streetlamp", rough=0.20, emit=2.2),
        led_gold=m("天幕·流金琥珀LED", "#f2b436", kind="streetlamp", rough=0.18, emit=2.8),
        led_coral=m("天幕·珊瑚暖橙LED", "#eb7230", kind="streetlamp", rough=0.18, emit=2.7),
        led_magenta=m("天幕·霓虹紫玫LED", "#c93e82", kind="streetlamp", rough=0.18, emit=2.5),
        led_cloud=m("灯箱·云朵柔白LED", "#eef4f8", kind="streetlamp", rough=0.20, emit=2.4),
        res_ochre=m("地标·呼家楼居民楼米黄墙", "#cfc09e", kind="plaster", rough=0.72, tile_m=2.6),
        res_terracotta=m("地标·呼家楼居民楼砖红墙", "#a65446", kind="plaster", rough=0.74, tile_m=2.6),
    )


def _superellipse_ring(half_w: float, half_d: float, n_seg: int, power: float = 5.0, rot: float = 0.0) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    cr, sr = math.cos(rot), math.sin(rot)
    inv_p = 2.0 / power
    for i in range(n_seg):
        theta = 2.0 * math.pi * i / n_seg + math.pi / n_seg
        ct, st = math.cos(theta), math.sin(theta)
        x = math.copysign(abs(ct) ** inv_p, ct) * half_w
        y = math.copysign(abs(st) ** inv_p, st) * half_d
        pts.append((x * cr - y * sr, x * sr + y * cr))
    return pts


# ============================================================================
# 1. CHINA ZUN (`中信大厦·中国尊`, 528.0 m) — FLARED SKIRT + NORTH 1号门 & EAST 2号门
# ============================================================================

def build_china_zun_528m(ir: Any, m: SimpleNamespace) -> None:
    """CITIC Tower / China Zun at exact OSM centroid `(319.0, 111.2)` (`GM-05-F/R`, `GM-07-F/R`)."""
    cx, cy = 319.0, 111.2
    zun = ir.batch("地标_中信大厦_中国尊_528m").child((cx, cy, 0.0), 0.0)
    H = 528.0
    z_waist = 382.0
    z_skirt_top = 36.0

    def body_hw_at(z: float) -> float:
        if z <= z_waist:
            u = (z_waist - z) / z_waist
            return 27.0 + (39.0 - 27.0) * (u ** 1.85)
        u = (z - z_waist) / (H - z_waist)
        return 27.0 + (34.5 - 27.0) * (u ** 1.85)

    def skirt_flare_at(z: float) -> float:
        if z >= z_skirt_top:
            return 0.0
        u = (z_skirt_top - max(0.0, z)) / z_skirt_top
        return 8.4 * (u ** 2.05)

    def arch_cut_z(x_rel: float, y_rel: float) -> float:
        ax, ay = abs(x_rel), abs(y_rel)
        u_face = ax if ay >= ax else ay
        half_span = 22.8
        if u_face >= half_span:
            return 0.22
        return 0.22 + 15.8 * (math.cos(0.5 * math.pi * (u_face / half_span)) ** 1.45)

    def rim_z_at(theta: float, z_nom: float) -> float:
        if z_nom <= 465.0:
            return z_nom
        blend = (z_nom - 465.0) / (H - 465.0)
        corner_wave = math.sin(2.0 * theta) ** 2
        return 465.0 + blend * (516.2 + 11.8 * corner_wave - 465.0)

    # 1A. Granite forecourt plinth strictly clipped on East at local X = +39.8 (`world X = 358.8`)
    #     so Jinhe East Rd (`world X >= 362.5`) is 100% open dark asphalt in `Pano_GM_05_R`!
    zun.box((-5.6, 5.5, 0.12), (90.8, 109.0, 0.24), m.stone_cctv)

    # 1B. Upper Tower Body (`Z = 36.0 .. 528.0 m`) + Recessed Multi-Tone Daytime Office Blind Core
    n_seg = 48
    n_tiers = 82
    z_upper = [z_skirt_top + (H - z_skirt_top) * i / n_tiers for i in range(n_tiers + 1)]
    refuge_tiers = {10, 21, 32, 43, 54, 65, 74}
    thetas = [2.0 * math.pi * j / n_seg + math.pi / n_seg for j in range(n_seg)]

    outer_rings: List[List[Tuple[float, float, float]]] = []
    inner_rings: List[List[Tuple[float, float, float]]] = []
    for z_nom in z_upper:
        hw = body_hw_at(z_nom)
        r_out = _superellipse_ring(hw, hw * 0.97, n_seg, power=5.2)
        r_in = _superellipse_ring(hw - 0.55, (hw - 0.55) * 0.97, n_seg, power=5.2)
        outer_rings.append([(x, y, rim_z_at(th, z_nom)) for (x, y), th in zip(r_out, thetas)])
        inner_rings.append([(x, y, min(512.0, rim_z_at(th, z_nom) - 0.4)) for (x, y), th in zip(r_in, thetas)])

    in_verts = [pt for r in inner_rings for pt in r]
    in_faces, in_mats = [], []
    for ti in range(n_tiers - 4):
        b0, b1 = ti * n_seg, (ti + 1) * n_seg
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            in_faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            in_mats.append(m.louver_dark if ti in refuge_tiers else m.blinds[(ti * 3 + j) % len(m.blinds)])
    zun.mesh(in_verts, in_faces, in_mats, smooth=False)

    out_verts = [pt for r in outer_rings for pt in r]
    out_faces, out_mats = [], []
    for ti in range(n_tiers):
        b0, b1 = ti * n_seg, (ti + 1) * n_seg
        fmat = m.louver_dark if ti in refuge_tiers else m.glass_zun
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            out_faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            out_mats.append(fmat)
    zun.mesh(out_verts, out_faces, out_mats, smooth=False)

    for j in range(n_seg):
        is_corner = (j % 6) in (0, 5)
        fw, fd = (0.54, 0.62) if is_corner else (0.26, 0.34)
        for ti in range(0, n_tiers, 2):
            ti2 = min(n_tiers, ti + 2)
            p0, p1 = outer_rings[ti][j], outer_rings[ti2][j]
            zun.beam((p0[0] * 1.006, p0[1] * 1.006, p0[2]), (p1[0] * 1.006, p1[1] * 1.006, p1[2]), fw, fd, m.fin_champagne)
        zun.beam(outer_rings[-1][j], outer_rings[-1][(j + 1) % n_seg], 1.35, 1.65, m.fin_champagne)

    # 1C. `Z = 0 .. 36.0 m` Outward-Flaring Double-Curved Trumpet Skirt & Sculpted Parabolic Entrance Arches (`GM-05-F/R` 1:1)
    n_sk_seg = 64
    n_sk_tiers = 14
    sk_rings: List[List[Tuple[float, float, float]]] = []
    sk_soffit_in: List[Tuple[float, float, float]] = []
    base_2d_64 = _superellipse_ring(1.0, 0.97, n_sk_seg, power=5.2)
    for ti in range(n_sk_tiers + 1):
        fv = ti / n_sk_tiers
        ring_pts: List[Tuple[float, float, float]] = []
        for ux, uy in base_2d_64:
            hw_top = body_hw_at(z_skirt_top)
            z_lip = arch_cut_z(ux * hw_top, uy * hw_top)
            z_here = z_lip + fv * (z_skirt_top - z_lip)
            hw_here = body_hw_at(z_here) + skirt_flare_at(z_here)
            ring_pts.append((ux * hw_here, uy * hw_here, z_here))
            if ti == 0:
                # Deep 2.8m inward parabolic arch soffit return (`GM-05-F` & `GM-05-R` sweeping dark-silver under-arch ceiling!)
                sk_soffit_in.append((ux * (hw_here - 2.85), uy * (hw_here - 2.85), max(0.24, z_here - 0.35)))
        sk_rings.append(ring_pts)

    sk_verts = [pt for r in sk_rings for pt in r]
    sk_faces, sk_mats = [], []
    sk_in_verts = [(p[0] * 0.978, p[1] * 0.978, p[2]) for p in sk_verts]
    sk_in_faces, sk_in_mats = [], []
    for ti in range(n_sk_tiers):
        b0, b1 = ti * n_sk_seg, (ti + 1) * n_sk_seg
        for j in range(n_sk_seg):
            jn = (j + 1) % n_sk_seg
            sk_faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            sk_mats.append(m.glass_zun)
            if ti >= 3:
                sk_in_faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
                sk_in_mats.append(m.blinds[(ti + j) % len(m.blinds)])
    zun.mesh(sk_verts, sk_faces, sk_mats, smooth=False)
    zun.mesh(sk_in_verts, sk_in_faces, sk_in_mats, smooth=False)

    # Sculpted parabolic arch soffit shell + curved vertical ribs + horizontal curved glazing transoms
    for j in range(n_sk_seg):
        jn = (j + 1) % n_sk_seg
        zun.quad(sk_rings[0][j], sk_rings[0][jn], sk_soffit_in[jn], sk_soffit_in[j], m.fin_champagne)
        zun.beam(sk_rings[0][j], sk_rings[0][jn], 1.10, 1.25, m.fin_champagne)
        zun.beam(sk_soffit_in[j], sk_soffit_in[jn], 0.45, 0.55, m.steel_dark)
        for ti in range(n_sk_tiers):
            p00 = sk_rings[ti][j]
            p10 = sk_rings[ti + 1][j]
            p01 = sk_rings[ti][jn]
            p11 = sk_rings[ti + 1][jn]
            zun.beam((p00[0] * 1.005, p00[1] * 1.005, p00[2]), (p10[0] * 1.005, p10[1] * 1.005, p10[2]), 0.32, 0.44, m.fin_champagne)
            if ti > 0:
                zun.beam((p00[0] * 1.004, p00[1] * 1.004, p00[2]), (p01[0] * 1.004, p01[1] * 1.004, p01[2]), 0.16, 0.20, m.fin_champagne)
            # Subtle structural diagrid brace on corner flare zones (`GM-05-F/R`)
            if ti <= 8 and (ti + j) % 2 == 0:
                zun.beam((p00[0] * 1.003, p00[1] * 1.003, p00[2]), (p11[0] * 1.003, p11[1] * 1.003, p11[2]), 0.13, 0.16, m.fin_champagne)

    # 1D. Recessed Clear-Glass Grand Lobby (`Z = 0.24 .. 17.2 m`) & Warm Coffered Ceiling
    lobby_ring_out = _superellipse_ring(37.4, 36.3, 32, power=5.0)
    lobby_ring_core = _superellipse_ring(27.8, 26.8, 24, power=4.8)
    zun.prism(lobby_ring_core, 0.24, 36.5, m.lobby_wall, cap_top=True)
    zun.prism(_superellipse_ring(37.0, 35.9, 32, power=5.0), 15.2, 16.2, m.lobby_warm, cap_top=True)
    zun.prism(lobby_ring_out, 0.24, 16.8, m.glass_clear, cap_top=False)
    for lx_col in (-14.0, -5.0, 5.0, 14.0):
        for sgn_ly in (-1.0, 1.0):
            zun.cylinder((lx_col, sgn_ly * 33.6, 0.24), (lx_col, sgn_ly * 33.6, 15.8), 0.72, m.stone_cctv, segments=14)
            zun.beam((lx_col, sgn_ly * 37.45, 0.24), (lx_col, sgn_ly * 37.45, 16.5), 0.24, 0.36, m.steel_dark)
            zun.cylinder((sgn_ly * 34.4, lx_col, 0.24), (sgn_ly * 34.4, lx_col, 15.8), 0.72, m.stone_cctv, segments=14)
            zun.beam((sgn_ly * 37.45, lx_col, 0.24), (sgn_ly * 37.45, lx_col, 16.5), 0.36, 0.24, m.steel_dark)

    # 1E. North Entrance Portal (`1号门`, facing Guanghua Rd `GM-05-F`) + East Entrance Portal (`2号门`, facing Jinhe East Rd `GM-05-R`!)
    # North `1号门` projecting silver-framed glass entrance canopy & blue CITIC security vestibule
    n_can = zun.child((0.0, 39.2, 0.24), math.pi)  # local -Y faces North (+Y)
    n_can.box((0.0, -1.6, 3.85), (18.4, 5.2, 0.30), m.fin_champagne)
    n_can.box((0.0, -1.6, 4.04), (17.8, 4.8, 0.08), m.glass_clear)
    n_can.box((0.0, -1.6, 3.66), (16.4, 3.8, 0.06), m.lobby_warm)
    for px_c in (-7.6, -2.6, 2.6, 7.6):
        n_can.cylinder((px_c, -3.6, 0.0), (px_c, -3.6, 3.75), 0.16, m.fin_silver, segments=10)
    for rx_d in (-4.8, 4.8):
        zun.cylinder((rx_d, 37.2, 0.24), (rx_d, 37.2, 3.65), 2.25, m.glass_clear, segments=18)
    gt1 = zun.child((-6.5, 43.2, 0.24), math.pi)
    gt1.box((0.0, 0.0, 1.50), (2.8, 1.6, 3.00), m.glass_clear)
    gt1.box((0.0, -0.82, 2.62), (2.95, 0.24, 0.68), m.sign_blue_citic)
    gt1.text_3d("中信大厦  1", (0.0, -0.96, 2.62), 0.34, m.sign_white, max_width=2.6, depth=0.04)

    # East `2号门` projecting silver-framed glass entrance canopy & blue CITIC security vestibule (`GM-05-R` center-left!)
    e_can = zun.child((37.8, 0.0, 0.24), math.pi * 0.5)  # local -Y faces East (+X toward Jinhe East Rd!)
    e_can.box((0.0, -1.2, 3.85), (17.6, 4.2, 0.30), m.fin_champagne)
    e_can.box((0.0, -1.2, 4.04), (17.0, 3.8, 0.08), m.glass_clear)
    e_can.box((0.0, -1.2, 3.66), (15.6, 3.0, 0.06), m.lobby_warm)
    for py_c in (-7.2, -2.4, 2.4, 7.2):
        e_can.cylinder((py_c, -2.8, 0.0), (py_c, -2.8, 3.75), 0.16, m.fin_silver, segments=10)
    gt2 = zun.child((38.8, 11.5, 0.24), math.radians(115.0))
    gt2.box((0.0, 0.0, 1.50), (2.6, 0.42, 3.00), m.sign_blue_citic)
    gt2.text_3d("中信大厦", (0.0, -0.24, 2.35), 0.28, m.sign_white, max_width=2.2, depth=0.03)
    gt2.text_3d("2号门", (0.0, -0.24, 1.62), 0.44, m.sign_white, max_width=2.2, depth=0.04)

    mon = zun.child((-19.5, 48.2, 0.24), math.pi)
    mon.box((0.0, 0.0, 0.78), (5.6, 0.65, 1.56), m.stone_dark)
    mon.text_3d("中信大厦", (0.0, -0.36, 0.96), 0.46, m.gold_brass, max_width=4.8, depth=0.04)
    mon.text_3d("CITIC TOWER", (0.0, -0.36, 0.46), 0.22, m.fin_champagne, max_width=4.8, bold=False, depth=0.025)

    # Top glowing observation crown (`Z = 478 .. 515 m`)
    zun.prism(_superellipse_ring(21.5, 21.0, 24, power=4.8), 478.0, 514.5, m.crown_gold, cap_top=True)
    zun.prism(_superellipse_ring(31.5, 30.6, 24, power=5.0), 511.0, 513.0, m.louver_dark, cap_top=True)


# ============================================================================
# 2. CCTV HEADQUARTERS (`234m`) + STEPPED STONE PODIUM + SATELLITE DISHES + `光华路1号院`
# ============================================================================

def _quad_wall_with_diagrid_and_blinds(
    scope: Any,
    p00: Tuple[float, float, float],
    p10: Tuple[float, float, float],
    p11: Tuple[float, float, float],
    p01: Tuple[float, float, float],
    nu: int,
    nv: int,
    glass_mat: int,
    steel_mat: int,
    blinds: Sequence[int],
    rng: Random,
    dense_zone: Tuple[float, float, float, float] = (-1.0, -1.0, -1.0, -1.0),
    with_blinds: bool = True,
) -> None:
    def bilerp(u: float, v: float) -> Tuple[float, float, float]:
        return (
            (1 - u) * (1 - v) * p00[0] + u * (1 - v) * p10[0] + u * v * p11[0] + (1 - u) * v * p01[0],
            (1 - u) * (1 - v) * p00[1] + u * (1 - v) * p10[1] + u * v * p11[1] + (1 - u) * v * p01[1],
            (1 - u) * (1 - v) * p00[2] + u * (1 - v) * p10[2] + u * v * p11[2] + (1 - u) * v * p01[2],
        )

    ux, uy, uz = p10[0] - p00[0], p10[1] - p00[1], p10[2] - p00[2]
    vx, vy, vz = p01[0] - p00[0], p01[1] - p00[1], p01[2] - p00[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    nl = max(1e-6, math.sqrt(nx * nx + ny * ny + nz * nz))
    nx, ny, nz = nx / nl, ny / nl, nz / nl

    def offset_pt(pt: Tuple[float, float, float], d: float) -> Tuple[float, float, float]:
        return (pt[0] + nx * d, pt[1] + ny * d, pt[2] + nz * d)

    verts = [bilerp(iu / nu, iv / nv) for iv in range(nv + 1) for iu in range(nu + 1)]
    in_verts = [offset_pt(v, -0.52) for v in verts]
    faces, b_mats = [], []
    stride = nu + 1
    du0, dv0, du1, dv1 = dense_zone
    for iv in range(nv):
        vc = (iv + 0.5) / nv
        for iu in range(nu):
            uc = (iu + 0.5) / nu
            i00 = iv * stride + iu
            i10 = i00 + 1
            i11 = i10 + stride
            i01 = i00 + stride
            faces.append((i00, i10, i11, i01))
            b_mats.append(blinds[rng.randrange(len(blinds))])

            a00, a10, a11, a01 = offset_pt(verts[i00], 0.14), offset_pt(verts[i10], 0.14), offset_pt(verts[i11], 0.14), offset_pt(verts[i01], 0.14)
            scope.beam(a00, a11, 0.50, 0.38, steel_mat)
            scope.beam(a10, a01, 0.50, 0.38, steel_mat)
            if iv % 2 == 0:
                scope.beam(a00, a10, 0.26, 0.24, steel_mat)
            if du0 <= uc <= du1 and dv0 <= vc <= dv1:
                m_bot = offset_pt(bilerp((iu + 0.5) / nu, iv / nv), 0.14)
                m_top = offset_pt(bilerp((iu + 0.5) / nu, (iv + 1) / nv), 0.14)
                m_lft = offset_pt(bilerp(iu / nu, (iv + 0.5) / nv), 0.14)
                m_rgt = offset_pt(bilerp((iu + 1) / nu, (iv + 0.5) / nv), 0.14)
                scope.beam(m_bot, m_rgt, 0.34, 0.28, steel_mat)
                scope.beam(m_rgt, m_top, 0.34, 0.28, steel_mat)
                scope.beam(m_top, m_lft, 0.34, 0.28, steel_mat)
                scope.beam(m_lft, m_bot, 0.34, 0.28, steel_mat)

    scope.mesh(verts, faces, glass_mat, smooth=False)
    if with_blinds:
        scope.mesh(in_verts, faces, b_mats, smooth=False)
    for e0, e1 in ((p00, p10), (p10, p11), (p11, p01), (p01, p00)):
        scope.beam(offset_pt(e0, 0.16), offset_pt(e1, 0.16), 0.78, 0.70, steel_mat)


def build_cctv_and_tvcc(ir: Any, m: SimpleNamespace) -> None:
    """CCTV Headquarters (`234m`, `GM-04-F/R`) + South Stone Podium + 6 White Satellite Dishes + `光华路1号院` + TVCC (`159m`)."""
    cctv = ir.batch("地标_中央广播电视总台总部大楼_234m")
    rng = Random(234007)

    t1_b = [(46.0, 398.0, 0.0), (98.0, 398.0, 0.0), (98.0, 450.0, 0.0), (46.0, 450.0, 0.0)]
    t1_t = [(70.0, 374.0, 234.0), (114.0, 374.0, 234.0), (114.0, 418.0, 234.0), (70.0, 418.0, 234.0)]
    t2_b = [(152.0, 284.0, 0.0), (204.0, 284.0, 0.0), (204.0, 336.0, 0.0), (152.0, 336.0, 0.0)]
    t2_t = [(128.0, 308.0, 234.0), (172.0, 308.0, 234.0), (172.0, 352.0, 234.0), (128.0, 352.0, 234.0)]
    for tb, tt in ((t1_b, t1_t), (t2_b, t2_t)):
        for i in range(4):
            inxt = (i + 1) % 4
            _quad_wall_with_diagrid_and_blinds(
                cctv, tb[i], tb[inxt], tt[inxt], tt[i],
                nu=4, nv=16, glass_mat=m.glass_cctv, steel_mat=m.diagrid_steel, blinds=m.blinds, rng=rng,
                dense_zone=(0.0, 0.52, 1.0, 0.88),
            )
        cctv.poly3d(tt, m.helipad_deck)

    L_bot = [(50.0, 288.0, 162.0), (173.0, 301.0, 162.0), (173.0, 351.0, 162.0), (112.0, 351.0, 162.0), (113.0, 419.0, 162.0), (64.0, 419.0, 162.0)]
    L_top = [(46.0, 284.0, 237.5), (172.0, 308.0, 234.0), (172.0, 352.0, 234.0), (114.0, 352.0, 235.5), (114.0, 418.0, 234.0), (70.0, 418.0, 234.0)]
    seg_nu = [8, 4, 5, 5, 4, 9]
    for i in range(6):
        inxt = (i + 1) % 6
        _quad_wall_with_diagrid_and_blinds(
            cctv, L_bot[i], L_bot[inxt], L_top[inxt], L_top[i],
            nu=seg_nu[i], nv=6, glass_mat=m.glass_cctv, steel_mat=m.diagrid_steel, blinds=m.blinds, rng=rng,
            dense_zone=(0.0, 0.0, 0.68, 1.0) if i in (0, 5, 2, 3) else (-1, -1, -1, -1),
        )
    p_mid_bot = (51.5, 351.0, 162.0)
    _quad_wall_with_diagrid_and_blinds(cctv, L_bot[1], L_bot[0], p_mid_bot, L_bot[3], nu=7, nv=4, glass_mat=m.louver_dark, steel_mat=m.diagrid_steel, blinds=m.blinds, rng=rng, with_blinds=False)
    _quad_wall_with_diagrid_and_blinds(cctv, L_bot[3], p_mid_bot, L_bot[5], L_bot[4], nu=4, nv=5, glass_mat=m.louver_dark, steel_mat=m.diagrid_steel, blinds=m.blinds, rng=rng, with_blinds=False)
    cctv.quad(L_top[0], L_top[1], L_top[2], L_top[3], m.helipad_deck)
    cctv.quad(L_top[0], L_top[3], L_top[4], L_top[5], m.helipad_deck)

    for ox, oy in ((64.0, 304.0), (76.0, 305.0), (65.0, 317.0), (88.0, 307.0), (66.0, 330.0)):
        cctv.cylinder((ox, oy, 161.55), (ox, oy, 162.05), 2.45, m.diagrid_steel, segments=20)
        cctv.cylinder((ox, oy, 161.50), (ox, oy, 161.85), 2.05, m.glass_clear, segments=20)

    hx, hy, hz = 86.0, 334.0, 241.2
    for ang in np.linspace(0, math.tau, 8, endpoint=False):
        cctv.beam((hx + math.cos(ang) * 7.5, hy + math.sin(ang) * 7.5, 235.0), (hx + math.cos(ang) * 11.0, hy + math.sin(ang) * 11.0, hz - 0.3), 0.45, 0.45, m.diagrid_steel)
    cctv.cylinder((hx, hy, hz - 0.45), (hx, hy, hz), 13.8, m.helipad_deck, segments=28)

    for pb, pt_r in (
        ([(94.0, 394.0, 0.0), (204.0, 394.0, 0.0), (204.0, 450.0, 0.0), (94.0, 450.0, 0.0)],
         [(98.0, 394.0, 46.5), (198.0, 394.0, 46.5), (198.0, 446.0, 46.5), (98.0, 446.0, 46.5)]),
        ([(150.0, 332.0, 0.0), (204.0, 332.0, 0.0), (204.0, 396.0, 0.0), (150.0, 396.0, 0.0)],
         [(150.0, 332.0, 46.5), (198.0, 332.0, 46.5), (198.0, 396.0, 46.5), (150.0, 396.0, 46.5)]),
        ([(42.0, 278.0, 0.0), (152.0, 278.0, 0.0), (152.0, 334.0, 0.0), (42.0, 334.0, 0.0)],
         [(46.0, 282.0, 28.0), (152.0, 282.0, 28.0), (152.0, 332.0, 28.0), (46.0, 332.0, 28.0)]),
    ):
        for i in range(4):
            inxt = (i + 1) % 4
            _quad_wall_with_diagrid_and_blinds(cctv, pb[i], pb[inxt], pt_r[inxt], pt_r[i], nu=5, nv=3, glass_mat=m.glass_cctv, steel_mat=m.diagrid_steel, blinds=m.blinds, rng=rng)
        cctv.poly3d(pt_r, m.helipad_deck)

    cctv.box((90.0, 257.0, 8.6), (116.0, 50.0, 17.2), m.stone_cctv)
    cctv.box((90.0, 231.8, 16.4), (117.2, 0.8, 1.6), m.stone_dark)
    for wz_s in (4.5, 9.8, 13.8):
        cctv.box((90.0, 231.9, wz_s), (98.0, 0.4, 1.8), m.glass_dark)
    for dx_sat in (44.0, 56.0, 68.0, 82.0, 112.0, 124.0):
        cctv.cylinder((dx_sat, 254.0, 17.2), (dx_sat, 254.0, 19.3), 0.35, m.fin_silver, segments=10)
        cctv.cylinder((dx_sat, 253.6, 19.5), (dx_sat + 0.3, 252.8, 20.6), 2.15, m.white_soho, segments=18, r2=0.45)

    cctv.box((65.0, 202.5, 1.55), (106.0, 0.45, 2.85), m.white_soho)
    cctv.box((65.0, 202.5, 3.04), (106.8, 0.62, 0.18), m.stone_dark)
    for mx_p in np.arange(18.0, 114.0, 7.2):
        cctv.box((float(mx_p), 202.24, 1.55), (5.2, 0.06, 1.68), m.yintai_red_solid)
        cctv.box((float(mx_p), 202.20, 1.55), (4.85, 0.06, 1.38), m.white_soho)
    cctv.box((124.5, 204.2, 1.65), (5.8, 3.6, 3.1), m.stone_cctv)
    cctv.box((206.0, 212.0, 3.4), (96.0, 16.0, 6.8), m.stone_cctv)
    cctv.box((206.0, 203.6, 1.25), (96.0, 0.6, 2.5), m.stone_dark)
    gate_wall = cctv.child((162.0, 203.1, 0.15), 0.0)
    gate_wall.box((0.0, 0.0, 1.65), (18.5, 0.55, 3.30), m.fin_silver)
    gate_wall.text_3d("中央广播电视总台  光华路1号院", (0.0, -0.32, 1.75), 0.48, m.steel_dark, max_width=16.5, depth=0.04)

    cctv.cylinder((148.5, 203.8, 0.15), (148.5, 203.8, 29.5), 0.48, m.fin_silver, segments=14, r2=0.28)
    for z_ant in (24.5, 28.2):
        cctv.cylinder((148.5, 203.8, z_ant - 0.15), (148.5, 203.8, z_ant + 0.15), 1.35, m.steel_dark, segments=12)
        for a_sec in (0.0, 2.094, 4.188):
            cctv.box((148.5 + math.cos(a_sec) * 1.15, 203.8 + math.sin(a_sec) * 1.15, z_ant), (0.36, 0.24, 2.35), m.white_soho)

    tvcc = ir.batch("地标_央视电视文化中心_TVCC_159m").child((86.0, 586.0, 0.0), -0.14)
    tb0 = [(-74.0, -24.0, 0.0), (74.0, -24.0, 0.0), (68.0, 26.0, 0.0), (-68.0, 26.0, 0.0)]
    tb1 = [(-62.0, -20.0, 82.0), (54.0, -18.0, 82.0), (48.0, 20.0, 82.0), (-58.0, 22.0, 82.0)]
    tb2 = [(-28.0, -11.0, 159.0), (18.0, -10.0, 146.0), (16.0, 11.0, 146.0), (-26.0, 12.0, 159.0)]
    for ra, rb in ((tb0, tb1), (tb1, tb2)):
        for i in range(4):
            inxt = (i + 1) % 4
            tvcc.quad(ra[i], ra[inxt], rb[inxt], rb[i], m.glass_cctv if i in (0, 2) else m.tvcc_zinc)
            for k in range(1, 10):
                f = k / 10.0
                pa = (ra[i][0] + (ra[inxt][0] - ra[i][0]) * f, ra[i][1] + (ra[inxt][1] - ra[i][1]) * f, ra[i][2])
                pb_k = (rb[i][0] + (rb[inxt][0] - rb[i][0]) * f, rb[i][1] + (rb[inxt][1] - rb[i][1]) * f, rb[i][2])
                tvcc.beam(pa, pb_k, 0.34, 0.34, m.tvcc_zinc)
    tvcc.poly3d(tb2, m.tvcc_zinc)


# ============================================================================
# 3. CWTC 3A (330m), 3B (296m), MALL EAST HERMÈS 2F CURTAIN WALL & HOTEL
# ============================================================================

def _build_curtain_tower_with_blinds(
    scope: Any,
    cx: float,
    cy: float,
    w: float,
    d: float,
    h: float,
    glass_mat: int,
    fin_mat: int,
    louver_mat: int,
    crown_mat: int,
    blinds: Sequence[int],
    rng: Random,
    yaw: float = 0.0,
    taper: float = 0.04,
    power: float = 5.2,
    n_seg: int = 24,
    fin_step: int = 2,
    horiz_band_every: int = 0,
    spire_h: float = 0.0,
) -> Any:
    tw = scope.child((cx, cy, 0.0), yaw)
    n_tiers = max(14, int(round(h / 4.2)))
    out_r, in_r = [], []
    for ti in range(n_tiers + 1):
        z = h * ti / n_tiers
        sc = 1.0 - taper * (z / h)
        hw, hd = w * 0.5 * sc, d * 0.5 * sc
        out_r.append([(x, y, z) for x, y in _superellipse_ring(hw, hd, n_seg, power=power)])
        in_r.append([(x, y, min(h - 0.5, z)) for x, y in _superellipse_ring(max(2.0, hw - 0.48), max(2.0, hd - 0.48), n_seg, power=power)])

    in_v = [pt for r in in_r for pt in r]
    out_v = [pt for r in out_r for pt in r]
    in_f, in_m, out_f, out_m = [], [], [], []
    for ti in range(n_tiers):
        b0, b1 = ti * n_seg, (ti + 1) * n_seg
        is_mech = (ti > 4 and ti % 14 == 0) or ti >= n_tiers - 1
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            out_f.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            out_m.append(louver_mat if is_mech else glass_mat)
            if ti < n_tiers - 2:
                in_f.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
                in_m.append(louver_mat if is_mech else blinds[(ti * 5 + j) % len(blinds)])
    tw.mesh(in_v, in_f, in_m, smooth=False)
    tw.mesh(out_v, out_f, out_m, smooth=False)

    for j in range(0, n_seg, fin_step):
        p0, p1 = out_r[0][j], out_r[-1][j]
        tw.beam((p0[0] * 1.01, p0[1] * 1.01, 0.0), (p1[0] * 1.01, p1[1] * 1.01, h + 2.8), 0.32, 0.38, fin_mat)
    if horiz_band_every > 0:
        for ti in range(horiz_band_every, n_tiers, horiz_band_every):
            for j in range(n_seg):
                jn = (j + 1) % n_seg
                pa, pb = out_r[ti][j], out_r[ti][jn]
                tw.beam((pa[0] * 1.012, pa[1] * 1.012, pa[2]), (pb[0] * 1.012, pb[1] * 1.012, pb[2]), 0.38, 0.42, fin_mat)

    sc_top = 1.0 - taper
    tw.prism(_superellipse_ring(w * 0.40 * sc_top, d * 0.40 * sc_top, 16, power=power), max(4.0, h - 8.5), h + 2.6, crown_mat, cap_top=True)
    if spire_h > 0.0:
        tw.cylinder((0.0, 0.0, h), (0.0, 0.0, h + spire_h), 0.62, fin_mat, segments=10, r2=0.14)
    return tw


def _build_punched_grid_block(
    scope: Any,
    cx: float,
    cy: float,
    w: float,
    d: float,
    z0: float,
    z1: float,
    n_bays_x: int,
    n_bays_y: int,
    floor_h: float,
    pier_ratio: float,
    spandrel_ratio: float,
    wall_mat: int,
    glass_mat: int,
    blinds: Sequence[int],
    rng: Random,
    yaw: float = 0.0,
    recess: float = 0.34,
) -> Any:
    tw = scope.child((cx, cy, 0.0), yaw)
    n_fl = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / n_fl
    sp_h = fh * spandrel_ratio
    tw.quad((-w * 0.5, -d * 0.5, z1), (w * 0.5, -d * 0.5, z1), (w * 0.5, d * 0.5, z1), (-w * 0.5, d * 0.5, z1), wall_mat)

    iw, idp = max(1.0, w - 2.0 * (recess + 0.18)), max(1.0, d - 2.0 * (recess + 0.18))
    for fi in range(n_fl):
        zb0, zb1 = z0 + fi * fh + 0.1, z0 + (fi + 1) * fh - 0.1
        tw.box((0.0, 0.0, 0.5 * (zb0 + zb1)), (iw, idp, max(0.2, zb1 - zb0)), blinds[(fi + rng.randrange(2)) % len(blinds)])

    sides = [
        ((-w * 0.5, -d * 0.5, 0.0), 0.0, w, n_bays_x),
        ((w * 0.5, -d * 0.5, 0.0), math.pi * 0.5, d, n_bays_y),
        ((w * 0.5, d * 0.5, 0.0), math.pi, w, n_bays_x),
        ((-w * 0.5, d * 0.5, 0.0), -math.pi * 0.5, d, n_bays_y),
    ]
    for s_orig, s_yaw, s_len, nb in sides:
        fc = tw.child(s_orig, s_yaw)
        bay_w = s_len / nb
        pw = bay_w * pier_ratio
        for bi in range(nb + 1):
            xl = 0.0 if bi == 0 else (bi * bay_w - pw * 0.5)
            xr = s_len if bi == nb else (bi * bay_w + pw * 0.5)
            fc.quad((xl, 0.0, z0), (xr, 0.0, z0), (xr, 0.0, z1), (xl, 0.0, z1), wall_mat)
        for fi in range(n_fl):
            zb = z0 + fi * fh
            zw0 = zb + sp_h * 0.55
            zw1 = zb + fh - sp_h * 0.45
            zt = zb + fh
            for bi in range(nb):
                xa = (pw * 0.5) if bi == 0 else (bi * bay_w + pw * 0.5)
                xb = (s_len - pw * 0.5) if bi == nb - 1 else ((bi + 1) * bay_w - pw * 0.5)
                fc.quad((xa, 0.0, zb), (xb, 0.0, zb), (xb, 0.0, zw0), (xa, 0.0, zw0), wall_mat)
                fc.quad((xa, 0.0, zw1), (xb, 0.0, zw1), (xb, 0.0, zt), (xa, 0.0, zt), wall_mat)
                fc.quad((xa, recess, zw0), (xb, recess, zw0), (xb, recess, zw1), (xa, recess, zw1), glass_mat)
                fc.quad((xa, 0.0, zw0), (xb, 0.0, zw0), (xb, recess, zw0), (xa, recess, zw0), wall_mat)
                fc.quad((xa, 0.0, zw1), (xa, 0.0, zw0), (xa, recess, zw0), (xa, recess, zw1), wall_mat)
                fc.quad((xb, recess, zw1), (xb, recess, zw0), (xb, 0.0, zw0), (xb, 0.0, zw1), wall_mat)
    return tw


def build_cwtc_and_hermes_mall(ir: Any, m: SimpleNamespace) -> None:
    """CWTC 3A (330m), 3B (296m), Phase 1/2 (155m), Hotel & China World Mall East Hermès (`GM-01-F/R`, `SV05`)."""
    cw = ir.batch("地标_国贸三期双塔与爱马仕东裙房_CWTC")
    rng = Random(330296)

    t3a = _build_curtain_tower_with_blinds(
        cw, -353.0, 52.8, 55.0, 55.0, 314.0,
        m.glass_cwtc, m.fin_silver, m.louver_dark, m.crown_gold, m.blinds, rng,
        taper=0.26, power=4.6, n_seg=32, fin_step=1,
    )
    top_3a = _superellipse_ring(20.2, 20.2, 32, power=4.6)
    for j, (px, py) in enumerate(top_3a):
        t3a.beam((px * 1.01, py * 1.01, 312.0), (px * 0.96, py * 0.96, 330.0 if j % 2 == 0 else 326.5), 0.42, 0.62, m.fin_silver)

    t3b = _build_curtain_tower_with_blinds(
        cw, -164.2, 113.1, 54.0, 56.0, 274.0,
        m.glass_cwtc, m.fin_silver, m.louver_dark, m.crown_gold, m.blinds, rng,
        taper=0.20, power=4.4, n_seg=32, fin_step=2,
    )
    b_top = _superellipse_ring(21.6, 22.4, 32, power=4.4)
    for j in range(0, 32, 2):
        p_l = (*b_top[j], 274.0)
        p_m = b_top[(j + 1) % 32]
        p_r = (*b_top[(j + 2) % 32], 274.0)
        apex = (p_m[0] * 0.93, p_m[1] * 0.93, 296.0)
        t3b.beam(p_l, apex, 0.52, 0.52, m.fin_silver)
        t3b.beam(p_r, apex, 0.52, 0.52, m.fin_silver)
        t3b.poly3d([p_l, p_r, apex], m.glass_cwtc)

    _build_punched_grid_block(
        cw, -263.0, 0.0, 250.0, 290.0, 0.0, 26.5,
        n_bays_x=26, n_bays_y=30, floor_h=6.6, pier_ratio=0.24, spandrel_ratio=0.28,
        wall_mat=m.stone_warm, glass_mat=m.glass_cwtc, blinds=m.blinds, rng=rng,
    )
    east_sign = cw.child((-137.4, 18.0, 22.8), math.pi * 0.5)
    east_sign.text_3d("国贸商城  CHINA WORLD MALL", (0.0, 0.0, 0.0), 2.3, m.sign_gold, max_width=38.0, depth=0.22)

    cw.box((-193.0, -314.0, 10.75), (66.0, 64.0, 21.5), m.stone_warm)
    for z_jt in (5.4, 10.8, 16.2, 21.3):
        cw.box((-193.0, -314.0, z_jt), (66.6, 64.6, 0.36), m.stone_sand_trim)
    for sy_w in np.arange(-338.0, -288.0, 11.5):
        cw.box((-159.8, float(sy_w), 3.4), (0.35, 6.2, 5.2), m.glass_clear)
        cw.box((-161.4, float(sy_w), 3.4), (2.8, 6.0, 5.0), m.lobby_warm)

    hm_y0, hm_y1 = -282.0, -182.0
    hm_yc, hm_len = 0.5 * (hm_y0 + hm_y1), hm_y1 - hm_y0
    cw.box((-195.0, hm_yc, 17.3), (64.0, hm_len, 11.4), m.stone_warm)
    cw.box((-162.8, hm_yc, 17.3), (0.5, hm_len - 2.0, 10.8), m.stone_dark)
    cw.box((-161.6, hm_yc, 5.8), (3.6, hm_len - 1.2, 11.1), m.stone_dark)
    for ny_disp in np.arange(hm_y0 + 6.0, hm_y1 - 4.0, 10.0):
        cw.box((-160.5, float(ny_disp), 2.8), (1.2, 4.4, 3.6), m.vitrine_gold)
    cw.box((-160.8, hm_yc, 10.8), (2.6, hm_len - 2.0, 0.30), m.lobby_warm)
    cw.box((-159.2, hm_yc, 5.85), (0.14, hm_len, 11.4), m.glass_hermes)
    cw.box((-159.05, hm_yc, 11.55), (0.48, hm_len + 0.4, 0.44), m.steel_dark)
    cw.box((-159.05, hm_yc, 4.85), (0.38, hm_len + 0.2, 0.26), m.steel_dark)
    for my in np.arange(hm_y0 + 0.5, hm_y1 - 0.2, 0.80):
        cw.box((-159.04, float(my), 5.85), (0.16, 0.09, 11.3), m.steel_dark if int(round(my * 2)) % 4 == 0 else m.fin_champagne)
    for hy_s in (-264.5, -236.0):
        cw.child((-158.88, hy_s, 4.85), math.pi * 0.5).text_3d("HERMES", (0.0, 0.0, 0.0), 0.54, m.gold_brass, max_width=5.6, depth=0.05)

    cw_can = cw.child((-136.5, 42.0, 0.15), math.pi * 0.5)
    cw_can.box((0.0, -3.8, 5.45), (26.0, 7.6, 0.28), m.steel_dark)
    cw_can.box((0.0, -3.8, 5.62), (25.4, 7.2, 0.06), m.glass_clear)
    for ob_y in (-174.0, -146.0, -96.0, -68.0):
        cw.box((-149.5, ob_y, 0.45), (1.35, 1.35, 0.72), m.stone_dark)
        cw.box((-149.5, ob_y, 4.50), (1.02, 1.02, 7.40), m.obelisk_gold)
        for hz in np.linspace(1.1, 7.9, 8):
            cw.box((-149.5, ob_y, float(hz)), (1.10, 1.10, 0.08), m.gold_brass)

    for tx, ty, lbl in ((-192.0, -108.5, "CHINA WORLD"), (-371.5, -265.5, "国贸大厦")):
        tw = _build_punched_grid_block(
            cw, tx, ty, 46.0, 46.0, 0.0, 155.0,
            n_bays_x=12, n_bays_y=12, floor_h=4.08, pier_ratio=0.18, spandrel_ratio=0.22,
            wall_mat=m.fin_champagne, glass_mat=m.glass_bronze, blinds=m.blinds, rng=rng, recess=0.24,
        )
        tw.box((0.0, 0.0, 155.5), (46.8, 46.8, 3.2), m.fin_champagne)
        tw.child((23.5, 0.0, 149.5), math.pi * 0.5).text_3d(lbl, (0.0, 0.0, 0.0), 2.4, m.sign_red, max_width=32.0, depth=0.22)

    _build_punched_grid_block(
        cw, -302.6, -193.9, 154.0, 76.0, 0.0, 68.0,
        n_bays_x=22, n_bays_y=10, floor_h=4.0, pier_ratio=0.28, spandrel_ratio=0.32,
        wall_mat=m.stone_warm, glass_mat=m.glass_bronze, blinds=m.blinds, rng=rng,
    )


# ============================================================================
# 4. BEIJING YINTAI CENTRE `in01` (`250m + 2x186m`) — STONE LATTICE CROWN & PYLONS
# ============================================================================

def _build_perforated_stone_pylon(scope: Any, cx: float, cy: float, w: float, h: float, stone_mat: int, glow_mat: int) -> None:
    py = scope.child((cx, cy, 0.15), 0.0)
    coords = (-w * 0.5 + 0.28, -w * 0.165, w * 0.165, w * 0.5 - 0.28)
    for px in coords:
        for py_c in coords:
            if abs(px) > w * 0.3 or abs(py_c) > w * 0.3:
                py.box((px, py_c, h * 0.5), (0.56, 0.56, h), stone_mat)
    n_tiers = max(4, int(round(h / 2.2)))
    for ti in range(1, n_tiers + 1):
        zt = h * ti / n_tiers
        for sgn in (-1.0, 1.0):
            py.box((0.0, sgn * (w * 0.5 - 0.26), zt - 0.22), (w, 0.52, 0.44), stone_mat)
            py.box((sgn * (w * 0.5 - 0.26), 0.0, zt - 0.22), (0.52, w, 0.44), stone_mat)
    py.box((0.0, 0.0, h * 0.62), (w * 0.46, w * 0.46, h * 0.58), glow_mat)


def build_yintai_centre(ir: Any, m: SimpleNamespace) -> None:
    yt = ir.batch("地标_北京银泰中心三塔与石材镂空灯塔_Yintai")
    rng = Random(250186)

    _build_punched_grid_block(
        yt, -294.0, -501.5, 200.0, 105.0, 0.0, 23.0,
        n_bays_x=24, n_bays_y=12, floor_h=5.75, pier_ratio=0.28, spandrel_ratio=0.30,
        wall_mat=m.stone_yintai, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, recess=0.36,
    )

    c_tw = _build_punched_grid_block(
        yt, -295.4, -479.2, 39.2, 39.2, 23.0, 212.0,
        n_bays_x=10, n_bays_y=10, floor_h=4.15, pier_ratio=0.28, spandrel_ratio=0.30,
        wall_mat=m.stone_yintai, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, recess=0.40,
    )
    # Crisp Chinese Red Palace-Lantern Terracotta Stone Lattice Crown (`Z = 212..250 m`)
    c_tw.box((0.0, 0.0, 230.5), (34.4, 34.4, 35.4), m.lantern_red)
    hw_c = 19.6
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            c_tw.box((sx * hw_c, sy * hw_c, 231.0), (2.5, 2.5, 38.0), m.stone_yintai)
    for sub in (-13.0, -6.5, 0.0, 6.5, 13.0):
        c_tw.box((sub, 0.0, 231.0), (1.05, 39.6, 38.0), m.stone_yintai)
        c_tw.box((0.0, sub, 231.0), (39.6, 1.05, 38.0), m.stone_yintai)
    for zl in np.linspace(213.0, 249.5, 7):
        c_tw.box((0.0, 0.0, float(zl)), (39.9, 39.9, 1.35), m.stone_yintai)

    for wx, wy, w_sign in ((-372.9, -534.5, "YINTAI"), (-212.1, -534.2, "PICC")):
        w_tw = _build_punched_grid_block(
            yt, wx, wy, 41.8, 41.6, 23.0, 179.5,
            n_bays_x=10, n_bays_y=10, floor_h=4.12, pier_ratio=0.28, spandrel_ratio=0.30,
            wall_mat=m.stone_yintai, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, recess=0.40,
        )
        w_tw.box((0.0, 0.0, 182.8), (42.2, 42.0, 6.6), m.stone_yintai)
        for syaw, off in ((math.pi, (0.0, 21.3)), (math.pi * 0.5, (21.3, 0.0)), (0.0, (0.0, -21.3))):
            w_tw.child((*off, 176.5), syaw).text_3d(w_sign, (0.0, 0.0, 0.0), 3.5, m.sign_red, max_width=28.0, depth=0.26)

    hw_wing = yt.child((-328.0, -447.0, 0.15), math.pi)
    hw_wing.box((0.0, 0.0, 6.8), (42.0, 11.0, 13.6), m.glass_dark)
    hw_wing.box((0.0, 1.2, 6.5), (39.0, 8.0, 12.6), m.lobby_wall)
    n_va = 16
    for ai in range(n_va):
        t0, t1 = math.pi * ai / n_va, math.pi * (ai + 1) / n_va
        x0_a, z0_a = -21.5 * math.cos(t0), 13.4 + 5.8 * math.sin(t0)
        x1_a, z1_a = -21.5 * math.cos(t1), 13.4 + 5.8 * math.sin(t1)
        hw_wing.beam((x0_a, 0.0, z0_a), (x1_a, 0.0, z1_a), 11.4, 1.15, m.stone_yintai)
    hw_wing.text_3d("HUAWEI", (0.0, -5.65, 6.8), 1.45, m.sign_white, max_width=16.0, depth=0.14)

    _build_perforated_stone_pylon(yt, -206.5, -440.5, 4.9, 21.6, m.stone_yintai, m.crown_gold)
    _build_perforated_stone_pylon(yt, -252.0, -441.5, 4.3, 16.8, m.stone_yintai, m.crown_gold)

    yt_lawn = yt.child((-197.8, -436.6, 0.15), math.radians(156.0))
    yt_lawn.box((0.0, 0.0, 0.24), (11.5, 2.6, 0.48), m.stone_dark)
    yt_lawn.text_3d("YINTAI.COM", (0.0, -0.45, 1.25), 1.55, m.yintai_red_solid, max_width=10.6, depth=0.45)


# ============================================================================
# 5. JIANWAI SOHO ALL 19 REAL WHITE TOWERS + VILLA 6 ARCADE (`SV08`) + BLDG 12 (`GM-09`)
# ============================================================================

def build_jianwai_soho_and_reignwood(ir: Any, m: SimpleNamespace, hero_buildings: Sequence[Dict[str, Any]]) -> int:
    from beijing_assets.foliage import summer_sophora

    sh = ir.batch("地标_建外SOHO东西区19栋白塔与华彬中心_JianwaiSOHO")
    rng = Random(202609)
    built = 0

    for b in hero_buildings:
        hk = b.get("hero_kind", "")
        if not hk.startswith(("jianwai_soho", "reignwood")):
            continue
        poly = b["poly"]
        mrr = orient(poly.minimum_rotated_rectangle, sign=1.0)
        coords = list(mrr.exterior.coords)[:-1]
        if len(coords) < 4:
            continue
        e0x, e0y = coords[1][0] - coords[0][0], coords[1][1] - coords[0][1]
        e1x, e1y = coords[2][0] - coords[1][0], coords[2][1] - coords[1][1]
        w, d = math.hypot(e0x, e0y), math.hypot(e1x, e1y)
        yaw = math.atan2(e0y, e0x)
        cx, cy = poly.centroid.x, poly.centroid.y
        h = float(b["height_m"])

        if hk == "reignwood_rose":
            rw = sh.child((cx, cy, 0.0), yaw)
            if w < d:
                w, d = d, w
                rw = sh.child((cx, cy, 0.0), yaw + math.pi * 0.5)
            wing_w = w * 0.34
            for sgn in (-1.0, 1.0):
                _build_curtain_tower_with_blinds(
                    rw, sgn * (w * 0.5 - wing_w * 0.5), 0.0, wing_w, d, h,
                    m.glass_rose, m.gold_brass, m.louver_dark, m.crown_gold, m.blinds, rng,
                    taper=0.0, power=6.5, n_seg=20, fin_step=2,
                )
            rw.box((0.0, 0.0, h - 12.0), (w * 0.36, d * 0.92, 24.0), m.glass_rose)
            rw.box((0.0, 0.0, h - 12.0), (w * 0.34, d * 0.84, 22.8), m.blinds[1])
            built += 1
            continue

        if hk == "jianwai_soho_podium":
            nx_b = max(3, int(round(w / 4.4)))
            ny_b = max(3, int(round(d / 4.4)))
            v_blk = _build_punched_grid_block(
                sh, cx, cy, w, d, 0.15, h,
                n_bays_x=nx_b, n_bays_y=ny_b, floor_h=4.0, pier_ratio=0.19, spandrel_ratio=0.20,
                wall_mat=m.white_soho, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, yaw=yaw, recess=0.28,
            )
            if "Villa 6" in b.get("name", ""):
                # SV08 Villa 6 corner signage (`6 SOHO Villa`), granite benches & sunken plaza shade trees!
                v_blk.child((-w * 0.5 - 0.05, -d * 0.5 + 1.2, 2.2), -math.pi * 0.5).text_3d("6", (0.0, 0.0, 0.25), 0.85, m.steel_dark, max_width=1.0, depth=0.04)
                v_blk.child((-w * 0.5 - 0.05, -d * 0.5 + 1.2, 1.45), -math.pi * 0.5).text_3d("SOHO", (0.0, 0.0, 0.0), 0.26, m.steel_dark, max_width=1.1, depth=0.03)
            built += 1
            continue

        z_start = 12.4 if hk == "jianwai_soho_bldg12" else 0.15
        nx_b = max(5, int(round(w / 4.3)))
        ny_b = max(5, int(round(d / 4.3)))
        tw = _build_punched_grid_block(
            sh, cx, cy, w, d, z_start, h,
            n_bays_x=nx_b, n_bays_y=ny_b, floor_h=3.35, pier_ratio=0.18, spandrel_ratio=0.19,
            wall_mat=m.white_soho, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, yaw=yaw, recess=0.32,
        )
        z_cr = h + 3.1
        for sgn_x in (-1.0, 1.0):
            tw.beam((-w * 0.5, sgn_x * d * 0.5, z_cr), (w * 0.5, sgn_x * d * 0.5, z_cr), 0.45, 0.48, m.white_soho)
            for ix in range(nx_b + 1):
                px = -w * 0.5 + ix * (w / nx_b)
                tw.beam((px, sgn_x * d * 0.5, h), (px, sgn_x * d * 0.5, z_cr), 0.42, 0.42, m.white_soho)
        for sgn_y in (-1.0, 1.0):
            tw.beam((sgn_y * w * 0.5, -d * 0.5, z_cr), (sgn_y * w * 0.5, d * 0.5, z_cr), 0.45, 0.48, m.white_soho)
            for iy in range(ny_b + 1):
                py_c = -d * 0.5 + iy * (d / ny_b)
                tw.beam((sgn_y * w * 0.5, py_c, h), (sgn_y * w * 0.5, py_c, z_cr), 0.42, 0.42, m.white_soho)

        if hk == "jianwai_soho_bldg12":
            pod = sh.child((cx + 5.5, cy + 2.2, 0.15), yaw)
            pw_p, pd_p, ph_p = w + 13.0, d + 6.5, 12.25
            pod.box((0.0, 0.0, ph_p * 0.5), (pw_p - 1.2, pd_p - 1.2, ph_p - 0.3), m.lobby_wall)
            pod.box((0.0, 0.0, 2.2), (pw_p - 1.0, pd_p - 1.0, 3.9), m.lobby_warm)
            pod.box((0.0, 0.0, ph_p * 0.5), (pw_p, pd_p, ph_p), m.glass_clear)
            pod.box((0.0, 0.0, ph_p), (pw_p + 0.3, pd_p + 0.3, 0.38), m.steel_dark)
            pod.box((0.0, 0.0, 4.15), (pw_p + 0.25, pd_p + 0.25, 0.32), m.steel_dark)
            pod.box((0.0, 0.0, 8.20), (pw_p + 0.25, pd_p + 0.25, 0.28), m.steel_dark)
            for sgn_f in (-1.0, 1.0):
                for mx in np.linspace(-pw_p * 0.5, pw_p * 0.5, 13):
                    pod.box((float(mx), sgn_f * pd_p * 0.5, ph_p * 0.5), (0.14, 0.18, ph_p), m.steel_dark)
                for zl_s in np.arange(4.6, 11.8, 0.55):
                    pod.box((0.0, sgn_f * (pd_p * 0.5 - 0.18), float(zl_s)), (pw_p - 0.6, 0.08, 0.16), m.white_soho)
            for sgn_f in (-1.0, 1.0):
                for my in np.linspace(-pd_p * 0.5, pd_p * 0.5, 11):
                    pod.box((sgn_f * pw_p * 0.5, float(my), ph_p * 0.5), (0.18, 0.14, ph_p), m.steel_dark)
            n_fc = sh.child((-631.0, -625.8, 0.15), math.pi)
            n_fc.box((-4.5, -0.15, 6.2), (3.4, 0.14, 3.6), m.sign_blue_citic)
            n_fc.text_3d("玛", (-4.5, -0.24, 6.3), 1.9, m.sign_gold, max_width=2.8, depth=0.06)
            n_fc.box((-9.8, -0.15, 3.55), (4.6, 0.18, 0.85), m.steel_dark)
            n_fc.text_3d("水木锦堂", (-9.8, -0.26, 3.55), 0.42, m.sign_gold, max_width=4.0, depth=0.04)
            n_fc.text_3d("12", (3.2, -0.26, 3.65), 0.72, m.white_soho, max_width=2.2, depth=0.05)
            for lx_lan in (-11.2, -8.4, 1.2, 5.2, 9.2):
                n_fc.cylinder((lx_lan, -0.45, 3.05), (lx_lan, -0.45, 3.35), 0.22, m.yintai_red_solid, segments=12)
            for rx_p in np.arange(-656.0, -603.0, 2.2):
                if not (-636.0 <= rx_p <= -629.5):
                    sh.box((float(rx_p) + 1.0, -621.8, 0.72), (2.15, 0.05, 0.05), m.white_soho)
                    sh.box((float(rx_p) + 1.0, -621.8, 0.26), (2.15, 0.05, 0.05), m.white_soho)
                    for sub_x in np.linspace(rx_p, rx_p + 2.0, 6):
                        sh.cylinder((float(sub_x), -621.8, 0.15), (float(sub_x), -621.8, 0.76), 0.025, m.white_soho, segments=6)
        built += 1

    # SV08 (`eye = [-315.5, -671.8]`, `hdg = 100.9`) East Zone Plaza Benches, Lawn & Lush Sunken-Court Trees
    for bx_s, by_s in ((-298.5, -676.8), (-293.0, -677.9)):
        sh.box((bx_s, by_s, 0.42), (2.4, 0.62, 0.46), m.stone_cctv, local_yaw=-0.18)
    sh.box((-284.0, -684.5, 0.18), (32.0, 12.0, 0.06), m.hedge_lush)
    leaves_soho = (m.hedge_lush, m.shrub_sphere, m.leaf_spring, m.shrub_sphere)
    for ti_s, (tx_s, ty_s) in enumerate(((-292.0, -682.5), (-278.0, -684.0), (-264.0, -685.5))):
        summer_sophora(sh.child((tx_s, ty_s, 0.16)), Random(8800 + ti_s), m.bark_tree, m.bark_tree, leaves_soho, scale=1.18)

    return built


# ============================================================================
# 6. CBD HIGH-RISE RING + ZHONGFU CYLINDRICAL DOME + CP PODIUM + BRTV 239m
# ============================================================================

def build_cbd_ring_and_brtv(ir: Any, m: SimpleNamespace) -> None:
    rb = ir.batch("地标_国贸核心超高层环与中服北电_CBDRing")
    rng = Random(260238)

    towers = [
        (167.7, 38.1, 66.0, 50.0, 260.0, m.glass_cwtc, m.fin_silver, 0.03, 6.2, 4, 0.0),
        (165.0, 120.9, 54.0, 56.0, 228.0, m.glass_zun, m.fin_silver, 0.05, 2.6, 3, 0.0),
        (460.2, 120.7, 47.4, 48.2, 238.0, m.glass_cwtc, m.fin_silver, 0.07, 5.2, 0, 0.0),
        (459.2, 38.0, 48.0, 48.0, 238.0, m.glass_cwtc, m.fin_silver, 0.07, 5.2, 0, 0.0),
        (443.1, -62.9, 51.0, 56.0, 216.0, m.glass_dark, m.gold_brass, 0.04, 5.6, 5, 0.0),
        (543.6, -76.3, 38.0, 64.0, 190.0, m.glass_zun, m.fin_white, 0.02, 3.6, 2, 0.0),
        (-188.1, 658.7, 42.0, 64.0, 265.0, m.glass_zun, m.fin_silver, 0.05, 5.2, 0, 0.0),
        (-495.5, -481.4, 84.0, 44.0, 133.0, m.glass_dark, m.fin_silver, 0.0, 6.5, 4, 0.0),
        (-195.0, 224.4, 48.0, 34.0, 132.0, m.glass_cwtc, m.fin_silver, 0.04, 5.0, 3, 24.0),
        (-191.9, 268.7, 48.0, 34.0, 132.0, m.glass_cwtc, m.fin_silver, 0.04, 5.0, 3, 24.0),
    ]
    for cx, cy, w, d, h, gm, fm, tap, pwr, hev, sph in towers:
        _build_curtain_tower_with_blinds(rb, cx, cy, w, d, h, gm, fm, m.louver_dark, m.crown_gold, m.blinds, rng, taper=tap, power=pwr, fin_step=1, horiz_band_every=hev, spire_h=sph)

    _build_punched_grid_block(
        rb, -265.0, 245.0, 128.0, 82.0, 0.0, 24.5,
        n_bays_x=16, n_bays_y=10, floor_h=6.1, pier_ratio=0.22, spandrel_ratio=0.26,
        wall_mat=m.stone_cctv, glass_mat=m.glass_cwtc, blinds=m.blinds, rng=rng,
    )

    cp_pod = rb.child((460.0, 118.0, 0.15), 0.0)
    cp_pod.box((0.0, 0.0, 9.2), (76.0, 96.0, 18.4), m.glass_cwtc)
    cp_pod.box((0.0, 0.0, 9.0), (73.5, 93.5, 17.6), m.lobby_wall)
    for fx in np.arange(-37.5, 38.0, 1.45):
        cp_pod.box((float(fx), 48.15, 11.2), (0.28, 0.45, 14.2), m.fin_white)
        cp_pod.box((float(fx), -48.15, 11.2), (0.28, 0.45, 14.2), m.fin_white)
    for fy in np.arange(-47.5, 48.0, 1.45):
        cp_pod.box((-38.15, float(fy), 11.2), (0.45, 0.28, 14.2), m.fin_white)
        cp_pod.box((38.15, float(fy), 11.2), (0.45, 0.28, 14.2), m.fin_white)

    zf = rb.child((44.5, -285.6, 0.0), 0.0)
    n_zf = 28
    ring_zf = _superellipse_ring(23.5, 29.5, n_zf, power=2.1)
    zf.prism(_superellipse_ring(21.5, 27.5, n_zf, power=2.1), 0.2, 104.0, m.blinds[0], cap_top=True)
    zf.prism(ring_zf, 0.0, 104.5, m.glass_zun, cap_top=True)
    for j, (px, py) in enumerate(ring_zf):
        if j % 2 == 0:
            zf.beam((px * 1.02, py * 1.02, 0.0), (px * 1.02, py * 1.02, 104.5), 1.45, 0.95, m.stone_zhongfu)
    for hz_z in np.arange(4.2, 105.0, 4.2):
        zf.prism(_superellipse_ring(23.85, 29.85, n_zf, power=2.1), float(hz_z) - 0.45, float(hz_z) + 0.45, m.stone_zhongfu, cap_top=False)
    zf.cylinder((0.0, 0.0, 104.5), (0.0, 0.0, 111.5), 16.5, m.stone_zhongfu, segments=24)
    zf.cylinder((0.0, 0.0, 111.5), (0.0, 0.0, 117.8), 13.5, m.stone_zhongfu, segments=24, r2=3.5)

    br = rb.child((478.0, -568.0, 0.0), 0.0)
    br.box((0.0, 0.0, 14.0), (88.0, 68.0, 28.0), m.stone_cctv)
    _build_curtain_tower_with_blinds(br, 0.0, 0.0, 62.0, 44.0, 112.0, m.glass_cwtc, m.fin_silver, m.louver_dark, m.louver_dark, m.blinds, rng, taper=0.0, power=7.0, horiz_band_every=3)
    for sgn_x in (-1.0, 1.0):
        br.box((sgn_x * 23.0, 0.0, 130.0), (16.0, 43.0, 36.0), m.fin_silver)
    br.box((0.0, 0.0, 130.0), (32.0, 34.0, 35.0), m.glass_dark)
    for sy_b in (-21.8, 21.8):
        br.beam((-28.0, sy_b, 113.0), (28.0, sy_b, 113.0), 1.4, 2.2, m.fin_silver)
        br.beam((-28.0, sy_b, 147.0), (28.0, sy_b, 147.0), 1.4, 2.2, m.fin_silver)
        for ix_v in range(4):
            xa_v = -24.0 + ix_v * 12.0
            xb_v = xa_v + 12.0
            br.beam((xa_v, sy_b, 113.5), (xb_v, sy_b, 130.0), 0.75, 0.85, m.fin_silver)
            br.beam((xb_v, sy_b, 113.5), (xa_v, sy_b, 130.0), 0.75, 0.85, m.fin_silver)
            br.beam((xa_v, sy_b, 130.0), (xb_v, sy_b, 146.5), 0.75, 0.85, m.fin_silver)
            br.beam((xb_v, sy_b, 130.0), (xa_v, sy_b, 146.5), 0.75, 0.85, m.fin_silver)
    up_br = br.child((0.0, 0.0, 148.0), 0.0)
    _build_curtain_tower_with_blinds(up_br, 0.0, 0.0, 60.0, 42.0, 91.0, m.glass_cwtc, m.fin_silver, m.louver_dark, m.crown_gold, m.blinds, rng, taper=0.04, power=7.0, horiz_band_every=3)


# ============================================================================
# 7A. THE PLACE SKYSCREEN (`世贸天阶` — `Ref_SV09_ThePlace_SkyScreen` 1:1 REBUILD!)
# ============================================================================

def _build_classical_arched_palazzo_facade(
    scope: Any,
    x_start: float,
    x_end: float,
    y_front: float,
    depth_dir: float,
    wall_mat: int,
    rustic_mat: int,
    trim_mat: int,
    m: SimpleNamespace,
    rng: Random,
) -> None:
    """Builds warm ochre/sandstone European classical palazzo mall wings with semicircular arched 1F/2F
    windows, fluted pilasters, carved cornices, Juliet iron balconies, and glowing luxury shopfronts (`SV09`).
    """
    L = x_end - x_start
    n_bays = max(8, int(round(L / 8.8)))
    bw = L / n_bays
    d_body = 34.0
    yc_body = y_front + depth_dir * (d_body * 0.5 + 0.5)
    # Recessed interior core + upper levels + roof
    scope.box((0.5 * (x_start + x_end), yc_body, 11.4), (L, d_body, 22.4), wall_mat)
    scope.box((0.5 * (x_start + x_end), y_front + depth_dir * 1.6, 4.2), (L - 1.0, 2.2, 7.8), m.vitrine_gold)
    scope.box((0.5 * (x_start + x_end), y_front + depth_dir * 1.8, 15.2), (L - 1.0, 2.2, 12.6), m.blinds[1])

    # Three classical horizontal carved limestone cornices (`Z = 7.8m`, `15.2m`, `22.6m`) + rooftop balustrade
    for z_crn, ch_crn, proj in ((7.8, 0.72, 0.65), (15.2, 0.58, 0.52), (22.5, 0.88, 0.82)):
        scope.box((0.5 * (x_start + x_end), y_front + depth_dir * (0.3 - proj * 0.5), z_crn), (L + 0.8, proj + 0.6, ch_crn), trim_mat)
    scope.box((0.5 * (x_start + x_end), y_front - depth_dir * 0.12, 23.55), (L + 0.4, 0.36, 1.15), trim_mat)

    fyaw = 0.0 if depth_dir > 0 else math.pi
    for bi in range(n_bays):
        bx_c = x_start + (bi + 0.5) * bw
        bay = scope.child((bx_c, y_front, 0.18), fyaw)  # local -Y faces out into the plaza!
        # Classical fluted pilasters flanking each bay (`Z = 0..22.5m`) with plinth & Corinthian capital
        for sgn_p in (-1.0, 1.0):
            px = sgn_p * (bw * 0.5)
            bay.box((px, 0.12, 3.8), (1.42, 0.76, 7.6), rustic_mat)
            bay.box((px, 0.18, 15.0), (1.18, 0.58, 14.6), trim_mat)
            bay.box((px, 0.10, 22.0), (1.46, 0.78, 0.68), trim_mat)

        # 1F–2F Semicircular Classical Arched Storefront (`拱窗`, `Z = 0..7.3m`)
        arch_r = bw * 0.34
        z_spring = 4.35
        # Recessed clear glass + dark bronze mullion grid + crimson/gold luxury brand header
        bay.box((0.0, 0.55, 3.55), (arch_r * 2.04, 0.12, 7.0), m.glass_clear)
        bay.box((0.0, 0.46, 3.55), (0.14, 0.18, 6.9), m.steel_dark)
        bay.box((0.0, 0.46, 3.45), (arch_r * 2.0, 0.22, 0.38), m.shop_crimson if bi % 3 == 1 else m.steel_dark)
        # Sculpted 8-segment semicircular stone arch voussoirs + spandrel wall above arch
        n_arc = 8
        for ai in range(n_arc):
            a0 = math.pi * ai / n_arc
            a1 = math.pi * (ai + 1) / n_arc
            x0_a, z0_a = -arch_r * math.cos(a0), z_spring + arch_r * math.sin(a0)
            x1_a, z1_a = -arch_r * math.cos(a1), z_spring + arch_r * math.sin(a1)
            bay.beam((x0_a, 0.16, z0_a), (x1_a, 0.16, z1_a), 0.55, 0.48, trim_mat)
            # Fill spandrel corner between arch ring and `Z = 7.45m` cornice
            xm_a = 0.5 * (x0_a + x1_a)
            zm_a = 0.5 * (z0_a + z1_a) + 0.22
            if 7.45 > zm_a + 0.12:
                bay.box((xm_a, 0.24, 0.5 * (zm_a + 7.45)), (abs(x1_a - x0_a) + 0.25, 0.48, 7.45 - zm_a), rustic_mat)
        # Keystone at crown of arch
        bay.box((0.0, 0.08, z_spring + arch_r + 0.16), (0.58, 0.65, 0.72), trim_mat)

        # 3F (`Z = 8.2..14.8m`) & 4F (`Z = 15.6..21.8m`) Recessed Classical French Windows + Wrought-Iron Juliet Balconies
        for z_fl, fh_fl in ((8.25, 6.2), (15.65, 5.9)):
            win_w = bw * 0.64
            bay.box((0.0, 0.62, z_fl + fh_fl * 0.5), (win_w, 0.12, fh_fl * 0.82), m.glass_dark)
            for mx_w in (-win_w * 0.22, win_w * 0.22):
                bay.box((mx_w, 0.54, z_fl + fh_fl * 0.5), (0.12, 0.16, fh_fl * 0.82), m.steel_dark)
            bay.box((0.0, 0.54, z_fl + fh_fl * 0.52), (win_w, 0.16, 0.14), m.steel_dark)
            # Stone window surround & pediment lintel + wrought-iron Juliet balcony rail
            bay.box((0.0, 0.22, z_fl + fh_fl * 0.90), (win_w + 0.75, 0.48, 0.42), trim_mat)
            bay.box((0.0, 0.12, z_fl + 0.14), (win_w + 0.65, 0.58, 0.24), trim_mat)
            bay.box((0.0, -0.04, z_fl + 0.62), (win_w + 0.35, 0.08, 0.78), m.steel_dark)


def _build_the_place_skyscreen(ex: Any, m: SimpleNamespace, rng: Random) -> None:
    """Rebuilds The Place (`世贸天阶`) to match `Ref_SV09_ThePlace_SkyScreen` 1:1!"""
    from beijing_assets.foliage import summer_sophora

    x_w, x_e, y_mid = -1006.0, -786.0, 517.0
    hy_scr = 14.0
    z_scr = 24.0

    # 1. Patterned 3-Tone Warm Granite Pedestrian Promenade Plaza (`Z = 0.18 m`, covering `[-1014..-774, 491.5..544.5]`)
    plaza_w = 53.0
    band_mats = (m.paver_place_cream, m.paver_place_coral, m.paver_place_cream, m.paver_place_slate)
    xs_plz = np.arange(-1014.0, -772.0, 6.0)
    for idx_p, xp0 in enumerate(xs_plz[:-1]):
        xp1 = float(xs_plz[idx_p + 1])
        xpc = 0.5 * (float(xp0) + xp1)
        bw_p = xp1 - float(xp0)
        ex.box((xpc, y_mid, 0.09), (bw_p + 0.02, plaza_w, 0.18), band_mats[idx_p % len(band_mats)])
    # Longitudinal coral & slate ceremonial carpet strips down the plaza axis (`SV09` foreground!)
    ex.box((-894.0, y_mid - 1.2, 0.186), (238.0, 5.4, 0.012), m.paver_place_coral)
    ex.box((-894.0, y_mid - 4.3, 0.187), (238.0, 0.85, 0.012), m.paver_place_slate)
    ex.box((-894.0, y_mid + 2.0, 0.187), (238.0, 0.85, 0.012), m.paver_place_slate)

    # 2. Deep `3.2m` Dark-Steel 3D Space-Frame Truss Border + 18 Tall Round Silver-Grey Support Columns (`SV09`!)
    L_scr = x_e - x_w
    xc_scr = 0.5 * (x_w + x_e)
    z_truss_bot = z_scr - 0.35
    z_truss_top = z_scr + 2.85
    # Roof weather-deck above LED modules (`Z = 26.8m`)
    ex.box((xc_scr, y_mid, z_truss_top + 0.18), (L_scr + 2.4, hy_scr * 2.0 + 3.4, 0.34), m.truss_black)

    # Exposed 3D dark-steel space-frame edge trusses along BOTH South (`Y = 502.4`) and North (`Y = 531.6`) rims!
    truss_xs = np.linspace(x_w - 1.0, x_e + 1.0, 46)
    for sgn_y in (-1.0, 1.0):
        yt_out = y_mid + sgn_y * (hy_scr + 1.45)
        yt_in = y_mid + sgn_y * (hy_scr - 0.25)
        # Heavy longitudinal upper & lower box chords
        ex.box((xc_scr, yt_out, z_truss_bot), (L_scr + 2.4, 0.62, 0.56), m.truss_black)
        ex.box((xc_scr, yt_out, z_truss_top), (L_scr + 2.4, 0.72, 0.62), m.truss_black)
        ex.box((xc_scr, yt_in, z_truss_bot + 0.18), (L_scr + 2.0, 0.44, 0.42), m.truss_black)
        for ti_x in range(len(truss_xs) - 1):
            xa_t, xb_t = float(truss_xs[ti_x]), float(truss_xs[ti_x + 1])
            # Vertical & diagonal space-frame web struts
            ex.beam((xa_t, yt_out, z_truss_bot), (xa_t, yt_out, z_truss_top), 0.24, 0.24, m.truss_black)
            ex.beam((xa_t, yt_out, z_truss_bot), (xb_t, yt_out, z_truss_top), 0.18, 0.18, m.truss_black)
            ex.beam((xb_t, yt_out, z_truss_bot), (xa_t, yt_out, z_truss_top), 0.18, 0.18, m.truss_black)
            ex.beam((xa_t, yt_out, z_truss_bot), (xa_t, yt_in, z_truss_bot + 0.18), 0.22, 0.20, m.truss_black)
            ex.beam((xa_t, yt_in, z_truss_bot + 0.18), (xb_t, yt_out, z_truss_top), 0.16, 0.16, m.truss_black)

    # 9 Pairs (18 total) of Tall Round Brushed Silver-Grey Structural Support Columns + Concert Line-Array Speakers!
    for ci_x, cx_c in enumerate(np.linspace(x_w + 6.0, x_e - 6.0, 9)):
        # Transverse top box girder spanning across canopy at each column line
        ex.beam((float(cx_c), y_mid - hy_scr - 1.5, z_truss_top - 0.2), (float(cx_c), y_mid + hy_scr + 1.5, z_truss_top - 0.2), 0.65, 0.72, m.truss_black)
        for sgn_y in (-1.0, 1.0):
            cy_c = y_mid + sgn_y * (hy_scr + 1.25)
            # Octagonal dark-granite plinth + flared silver steel base collar + 25.5m round silver shaft
            ex.cylinder((float(cx_c), cy_c, 0.18), (float(cx_c), cy_c, 1.15), 0.96, m.stone_dark, segments=12)
            ex.cylinder((float(cx_c), cy_c, 1.15), (float(cx_c), cy_c, 2.35), 0.88, m.fin_silver, segments=18, r2=0.70)
            ex.cylinder((float(cx_c), cy_c, 2.35), (float(cx_c), cy_c, z_truss_top), 0.68, m.fin_silver, segments=18)
            ex.cylinder((float(cx_c), cy_c, 12.5), (float(cx_c), cy_c, 12.9), 0.76, m.steel_dark, segments=18)
            ex.cylinder((float(cx_c), cy_c, z_truss_bot - 1.2), (float(cx_c), cy_c, z_truss_bot + 0.3), 0.86, m.truss_black, segments=18)
            # Hanging black concert line-array speaker cluster (`音箱阵列`, clearly visible on the columns & truss in `SV09`!)
            sp_y = cy_c - sgn_y * 1.15
            ex.beam((float(cx_c), cy_c, 19.2), (float(cx_c), sp_y, 18.8), 0.18, 0.18, m.truss_black)
            ex.box((float(cx_c), sp_y, 18.1), (0.95, 0.85, 1.35), m.truss_black, local_yaw=0.2 * sgn_y)
            if ci_x < 8:
                mid_sp_x = float(cx_c) + (L_scr - 12.0) / 16.0
                ex.box((mid_sp_x, y_mid + sgn_y * (hy_scr + 0.45), z_truss_bot - 0.75), (0.85, 0.78, 1.18), m.truss_black)

    # 3. `44 x 14` (`616` Recessed LED Cabinets) Multi-Color Glowing Wave Graphic Sky-Canopy (`Z = 23.92 m`)
    led_palette = (
        m.led_sapphire,
        m.led_sky,
        m.led_cyan,
        m.led_emerald,
        m.led_gold,
        m.led_coral,
        m.led_magenta,
        m.led_cloud,
    )
    nx_led, ny_led = 44, 14
    dx_led = L_scr / nx_led
    dy_led = (hy_scr * 2.0 - 0.8) / ny_led
    # Dark LED cabinet backing matrix (`Z = 24.06m`) so subtle 12cm cabinet seams frame every glowing LED tile
    ex.box((xc_scr, y_mid, z_scr + 0.18), (L_scr, hy_scr * 2.0 - 0.4, 0.24), m.truss_black)
    for ix in range(nx_led):
        u = (ix + 0.5) / nx_led
        px_l = x_w + (ix + 0.5) * dx_led
        for iy in range(ny_led):
            v = (iy + 0.5) / ny_led
            py_l = (y_mid - hy_scr + 0.4) + (iy + 0.5) * dy_led
            # Flowing 2D organic aurora & golden-coral ribbon wave artwork
            ribbon = math.sin(u * 15.0 + 1.8 * math.cos(v * math.pi * 2.0)) * 0.5 + 0.5
            crest = abs(v - (0.50 + 0.24 * math.sin(u * 11.2 + 0.6)))
            harmonic = math.cos(u * 27.0 - v * 7.5) * 0.5 + 0.5
            if crest < 0.095:
                mat_led = m.led_gold if harmonic > 0.36 else m.led_cloud
            elif crest < 0.185:
                mat_led = m.led_coral if ribbon > 0.52 else m.led_cyan
            elif crest < 0.295:
                mat_led = m.led_emerald if harmonic > 0.55 else m.led_cyan
            elif ribbon > 0.68:
                mat_led = m.led_magenta if harmonic > 0.62 else m.led_sky
            elif ribbon > 0.36:
                mat_led = m.led_sky
            else:
                mat_led = led_palette[0]
            ex.box((px_l, py_l, z_scr - 0.02), (dx_led - 0.14, dy_led - 0.12, 0.14), mat_led)

    # 4. East-End Ribbed White Barrel-Vaulted Amphitheater Stage Shell (`X = -779.0, Y = 517.0`, dead-center in `SV09`!)
    stg = ex.child((-779.0, y_mid, 0.18), -math.pi * 0.5)
    r_dom = 11.8
    n_dom = 14
    for di in range(n_dom):
        a0, a1 = math.pi * di / n_dom, math.pi * (di + 1) / n_dom
        x0_d, z0_d = -r_dom * math.cos(a0), r_dom * 0.88 * math.sin(a0)
        x1_d, z1_d = -r_dom * math.cos(a1), r_dom * 0.88 * math.sin(a1)
        stg.quad((x0_d, 0.0, 0.0), (x1_d, 0.0, 0.0), (x1_d, 0.0, z1_d), (x0_d, 0.0, z0_d), m.shell_white)
        stg.quad((x0_d, 0.0, z0_d), (x1_d, 0.0, z1_d), (x1_d * 0.82, 8.5, z1_d * 0.86), (x0_d * 0.82, 8.5, z0_d * 0.86), m.shell_white)
        stg.beam((x0_d, -0.08, 0.0), (x0_d, -0.08, z0_d), 0.14, 0.16, m.steel_dark)
    stg.box((0.0, 1.2, 1.8), (7.6, 2.2, 3.6), m.truss_black)

    # 5. North & South Warm Ochre/Sandstone European Classical Mall Facades (`SV09` Left & Right!)
    _build_classical_arched_palazzo_facade(
        ex, -1010.0, -798.0, 536.2, +1.0,
        wall_mat=m.stone_sand, rustic_mat=m.stone_sand_rustic, trim_mat=m.stone_sand_trim, m=m, rng=rng,
    )
    _build_classical_arched_palazzo_facade(
        ex, -1010.0, -798.0, 497.8, -1.0,
        wall_mat=m.stone_classical_blue, rustic_mat=m.stone_sand_rustic, trim_mat=m.stone_sand_trim, m=m, rng=rng,
    )

    # North Mall Projecting Classical Bay-Window Corner Pavilion (`X = -958.5, Y = 537.5`, `Z = 0.18..28.2 m`) + Grand Outdoor Staircase (`SV09` Left!)
    pav = ex.child((-958.5, 535.2, 0.18), 0.0)
    pav.box((0.0, 3.2, 13.0), (11.6, 7.6, 26.0), m.stone_sand_trim)
    pav.box((0.0, -0.65, 14.5), (6.6, 0.16, 13.6), m.glass_dark)
    for z_mull in (10.2, 14.4, 18.6):
        pav.box((0.0, -0.74, z_mull), (6.8, 0.24, 0.28), m.steel_dark)
    for x_mull in (-2.2, 0.0, 2.2):
        pav.box((x_mull, -0.74, 14.5), (0.20, 0.24, 13.6), m.steel_dark)
    # Classical chamfered hipped pediment crown (`Z = 26.0..28.6m`)
    pav.prism([(-5.8, -0.6), (5.8, -0.6), (5.8, 7.0), (-5.8, 7.0)], 25.8, 26.6, m.stone_sand_trim)
    pav.poly3d([(-5.4, -0.5, 26.6), (5.4, -0.5, 26.6), (0.0, 2.8, 29.0)], m.stone_sand)
    pav.poly3d([(5.4, -0.5, 26.6), (5.4, 6.6, 26.6), (0.0, 2.8, 29.0)], m.stone_sand_trim)
    pav.poly3d([(-5.4, 6.6, 26.6), (-5.4, -0.5, 26.6), (0.0, 2.8, 29.0)], m.stone_sand_trim)
    # Grand outdoor stone staircase ascending along North Mall forecourt (`X = -972..-964, Y = 532.0..536.2`, `SV09` left!)
    for st_i in range(10):
        sz_t = 0.35 + st_i * 0.38
        sy_t = 531.8 + st_i * 0.44
        ex.box((-968.5, sy_t, sz_t * 0.5 + 0.09), (6.8, 0.52, sz_t), m.stone_sand_rustic)
    ex.beam((-971.9, 531.8, 1.1), (-971.9, 536.0, 4.6), 0.28, 0.75, m.stone_sand_trim)
    ex.beam((-965.1, 531.8, 1.1), (-965.1, 536.0, 4.6), 0.28, 0.75, m.stone_sand_trim)
    # Warm crimson Uniqlo/boutique 1F wall panel left of stairs (`X = -978.5, Y = 535.4`)
    ex.box((-978.5, 535.3, 2.2), (8.6, 0.32, 3.8), m.shop_crimson)

    # South Mall Exterior Transparent Glass-and-Steel Sightseeing Elevator Tower + Double X-Braced Skybridges (`SV09` Right!)
    elv = ex.child((-950.5, 501.4, 0.18), math.pi)  # local -Y faces North (+Y into plaza)
    ew_s, eh_s = 4.6, 22.8
    elv.box((0.0, 0.0, eh_s * 0.5), (ew_s, ew_s, eh_s), m.glass_clear)
    elv.box((0.0, 0.0, eh_s + 0.25), (ew_s + 0.5, ew_s + 0.5, 0.50), m.elev_frame)
    # Glass elevator cab midway up shaft
    elv.box((0.0, 0.0, 9.4), (3.4, 3.4, 3.1), m.vitrine_gold)
    for sx_e in (-1.0, 1.0):
        for sy_e in (-1.0, 1.0):
            elv.box((sx_e * ew_s * 0.5, sy_e * ew_s * 0.5, eh_s * 0.5), (0.34, 0.34, eh_s), m.elev_frame)
    for hz_e in np.arange(2.8, eh_s + 0.1, 2.8):
        for sgn_f in (-1.0, 1.0):
            elv.box((0.0, sgn_f * ew_s * 0.5, float(hz_e)), (ew_s, 0.22, 0.20), m.elev_frame)
            elv.box((sgn_f * ew_s * 0.5, 0.0, float(hz_e)), (0.22, ew_s, 0.20), m.elev_frame)
    # Two X-braced steel-and-glass skybridges linking elevator shaft back to South Mall (`Z = 10.6m` & `17.4m`)
    for zb_s in (10.6, 17.4):
        ex.box((-950.5, 498.2, zb_s), (3.8, 4.4, 3.2), m.glass_clear)
        ex.box((-950.5, 498.2, zb_s - 1.65), (4.1, 4.5, 0.28), m.elev_frame)
        ex.box((-950.5, 498.2, zb_s + 1.65), (4.1, 4.5, 0.28), m.elev_frame)
        for sx_b in (-1.95, 1.95):
            ex.beam((sx_b - 950.5, 496.0, zb_s - 1.5), (sx_b - 950.5, 500.2, zb_s + 1.5), 0.18, 0.18, m.elev_frame)
            ex.beam((sx_b - 950.5, 500.2, zb_s - 1.5), (sx_b - 950.5, 496.0, zb_s + 1.5), 0.18, 0.18, m.elev_frame)

    # 1F Dark Charcoal `天阶 · CAFE & BAR` Outdoor Terrace Pavilion (`SV09` lower right!) + Raised Plaza Tree Planters
    cafe = ex.child((-960.5, 503.2, 0.18), math.pi)
    cafe.box((0.0, 0.0, 1.95), (12.5, 4.2, 3.9), m.truss_black)
    cafe.box((0.0, -2.06, 1.55), (11.4, 0.12, 2.55), m.glass_clear)
    cafe.box((0.0, -1.2, 1.55), (10.8, 1.5, 2.4), m.vitrine_gold)
    cafe.text_3d("天阶 · CAFE & BAR", (0.0, -2.16, 3.28), 0.36, m.sign_gold, max_width=10.5, depth=0.04)

    plaza_leaves = (m.leaf_spring, m.shrub_sphere, m.leaf_spring, m.hedge_lush)
    for pi_t, px_pl in enumerate(range(-940, -835, 22)):
        ex.box((float(px_pl), 504.2, 0.56), (3.4, 2.6, 0.76), m.stone_sand_trim)
        ex.box((float(px_pl), 504.2, 0.96), (2.9, 2.1, 0.22), m.hedge_lush)
        summer_sophora(ex.child((float(px_pl), 504.2, 0.95)), Random(9500 + pi_t), m.bark_tree, m.bark_tree, plaza_leaves, scale=0.68)

    # Upper Office Towers flanking The Place (`The Place Tower 98m`, `Trends Tower 86m`, plus NW high-rise `w156061548` visible in `SV09` upper-left!)
    _build_punched_grid_block(ex, -823.2, 471.0, 43.0, 42.0, 23.0, 98.0, 10, 10, 3.9, 0.26, 0.26, m.stone_sand, m.glass_dark, m.blinds, rng)
    _build_punched_grid_block(ex, -822.2, 560.3, 48.0, 28.0, 23.0, 88.0, 11, 7, 3.9, 0.26, 0.26, m.stone_sand, m.glass_dark, m.blinds, rng)
    _build_punched_grid_block(ex, -950.0, 568.0, 38.0, 34.0, 23.5, 104.0, 9, 8, 3.9, 0.28, 0.26, m.stone_warm, m.glass_bronze, m.blinds, rng)


# ============================================================================
# 7B. CBD WANDA PLAZA & NEW WORLD (`建国路万达广场` — `Ref_SV11_Wanda_Jianguo` 1:1!)
# ============================================================================

def _build_wanda_and_gemdale(ex: Any, m: SimpleNamespace, rng: Random) -> None:
    """Rebuilds Jianguo Rd Wanda Plaza / New World podium & towers + forecourt landscaping (`SV11` 1:1!)."""
    # 1. Forecourt Landscaped Median & Plaza Hedge Beds (`X in [636..765], Y in [-340..-313]`, `SV11` foreground!)
    #    Note: `SV11` eye is `[634.0, -345.2, 1.8]`; nearest cone is at `(640.5, -342.4)` (`7.07m` > `4.5m` clearance!).
    for cx_cn, cy_cn in ((640.5, -342.4), (643.2, -341.8), (645.6, -342.7)):
        ex.box((cx_cn, cy_cn, 0.05), (0.46, 0.46, 0.10), m.cone_black)
        ex.cylinder((cx_cn, cy_cn, 0.10), (cx_cn, cy_cn, 0.82), 0.16, m.cone_yellow, segments=10, r2=0.05)
        for z_st in (0.28, 0.50, 0.68):
            ex.cylinder((cx_cn, cy_cn, z_st), (cx_cn, cy_cn, z_st + 0.08), 0.13 - (z_st - 0.2) * 0.14, m.cone_black, segments=10)

    # Raised granite forecourt apron (`Z = 0.16m`) + diagonal patterned granite walkway to Entrance A
    ex.box((765.0, -325.0, 0.08), (274.0, 30.0, 0.16), m.paver_place_cream)
    # Twin lush manicured dark-green boxwood hedge beds + spherical shrubs flanking the Entrance A axial walkway (`SV11`!)
    for hx_c, hy_c, hw_b, hd_b, hyaw in (
        (649.5, -330.5, 8.2, 15.5, -0.22),
        (666.0, -329.5, 11.5, 16.5, -0.22),
        (706.0, -331.0, 44.0, 8.5, 0.0),
        (778.0, -331.0, 62.0, 8.5, 0.0),
    ):
        ex.box((hx_c, hy_c, 0.26), (hw_b + 0.55, hd_b + 0.55, 0.22), m.stone_wanda, local_yaw=hyaw)
        ex.box((hx_c, hy_c, 0.72), (hw_b, hd_b, 0.82), m.hedge_lush, local_yaw=hyaw)
    for sx_sp in np.arange(646.0, 845.0, 6.4):
        ex.cylinder((float(sx_sp), -336.8, 0.35), (float(sx_sp), -336.8, 1.35), 0.72, m.shrub_sphere, segments=12, r2=0.45)

    # Freestanding 3D Commercial Sky-Meadow LED Display Pavilion (`X = 640.5, Y = -325.5`, `SV11` left midground!)
    led_box = ex.child((640.8, -325.5, 0.16), math.radians(-14.0))
    led_box.box((0.0, 0.0, 0.55), (10.6, 3.8, 1.10), m.fin_huamao)
    led_box.box((0.0, 0.0, 3.10), (10.8, 4.0, 4.10), m.steel_dark)
    # Multi-color 3D Sky + Clouds + Green Meadow + Golden Sunflower graphic mosaic on South & East faces (zero #ffffff!)
    for fy_led, syaw_l, fw_l in ((-2.03, 0.0, 10.2), (0.0, math.pi * 0.5, 3.5)):
        fc_l = led_box.child((5.43 if syaw_l > 0 else 0.0, fy_led, 3.15), syaw_l)
        fc_l.box((0.0, 0.0, 0.55), (fw_l, 0.08, 2.55), m.led_sky)
        fc_l.box((0.0, -0.02, -1.10), (fw_l, 0.09, 1.30), m.led_meadow)
        if fw_l > 6.0:
            for cx_cl, cz_cl, cw_cl in ((-2.8, 1.15, 2.2), (0.4, 1.30, 2.6), (3.2, 1.05, 2.0)):
                fc_l.box((cx_cl, -0.04, cz_cl), (cw_cl, 0.08, 0.65), m.led_cloud)
            fc_l.box((1.2, -0.05, -0.35), (0.22, 0.09, 1.15), m.hedge_lush)
            fc_l.cylinder((1.2, -0.06, 0.25), (1.2, -0.14, 0.25), 0.56, m.led_gold, segments=14)
            fc_l.text_3d("万达城市生活季", (-1.8, -0.10, 0.35), 0.58, m.sign_white, max_width=5.8, depth=0.05)

    # 2. Wanda Plaza / New World Podium (`X in [636..894], Y in [-310.2..-253.0], Z = 0..31.5 m`)
    wx0, wx1, wy_front, wd_pod = 636.0, 894.0, -310.2, 57.0
    w_len = wx1 - wx0
    w_xc, w_yc = 0.5 * (wx0 + wx1), wy_front + wd_pod * 0.5

    # 1F–2F Monumental Warm Cream/Champagne Stone Colonnade (`Z = 0.16..8.4m`) + Deeply Recessed Dark-Mullion Glass Bays!
    ex.box((w_xc, w_yc + 1.2, 4.25), (w_len - 2.0, wd_pod - 2.4, 8.3), m.lobby_wall)
    ex.box((w_xc, wy_front + 2.4, 3.8), (w_len - 4.0, 1.8, 6.8), m.vitrine_gold)
    ex.box((w_xc, wy_front + 1.35, 4.25), (w_len - 1.5, 0.16, 8.2), m.glass_dark)
    # Fine dark storefront mullions inside recessed 2F glass bays
    for mx_g in np.arange(wx0 + 2.0, wx1 - 1.5, 2.2):
        ex.box((float(mx_g), wy_front + 1.26, 4.25), (0.14, 0.20, 8.2), m.steel_dark)
    ex.box((w_xc, wy_front + 1.25, 4.15), (w_len - 1.5, 0.24, 0.34), m.steel_dark)

    # Massive 2-story warm cream/champagne stone colonnade piers (`pitch 6.6m`, `width 1.78m`, `depth 1.65m`) + vertical pier banners!
    for idx_pr, px_pr in enumerate(np.arange(wx0 + 1.2, wx1 - 0.5, 6.6)):
        ex.box((float(px_pr), wy_front + 0.55, 4.28), (1.78, 1.68, 8.45), m.stone_wanda)
        # Vertical cream/colorful commercial banner mounted on selected piers (`EAT WELL LIVE WELL` in `SV11`!)
        if idx_pr in (2, 7, 12, 18, 24, 31):
            bn_mat = (m.led_cloud, m.led_coral, m.led_cyan, m.led_gold)[idx_pr % 4]
            ex.box((float(px_pr), wy_front - 0.34, 4.65), (1.52, 0.12, 6.8), bn_mat)
            ex.child((float(px_pr), wy_front - 0.42, 5.2), 0.0).text_3d("EAT WELL", (0.0, 0.0, 0.0), 0.28, m.steel_dark, max_width=1.35, depth=0.03)
    # Continuous stone soffit beam above 2F colonnade (`Z = 8.45..9.25m`)
    ex.box((w_xc, wy_front + 0.45, 8.85), (w_len + 0.6, 1.85, 0.82), m.stone_wanda)

    # Entrance `A` Projecting Steel-and-Glass Marquee Canopy + Glowing Red `万达广场 WANDA PLAZA` (`X = 670.5`, `SV11` right-center!)
    can_a = ex.child((670.5, wy_front - 0.2, 0.16), 0.0)
    can_a.box((0.0, -3.4, 7.65), (16.8, 7.2, 0.42), m.steel_dark)
    can_a.box((0.0, -3.4, 7.90), (16.2, 6.8, 0.10), m.glass_clear)
    can_a.box((0.0, -3.4, 7.40), (15.2, 5.8, 0.08), m.lobby_warm)
    for gx_c in (-6.5, -2.2, 2.2, 6.5):
        can_a.beam((gx_c, -0.2, 7.65), (gx_c, -6.8, 7.65), 0.18, 0.32, m.fin_silver)
    can_a.cylinder((-6.8, -6.8, 8.95), (-6.8, -7.02, 8.95), 1.05, m.sign_red, segments=18)
    can_a.text_3d("万达广场", (1.2, -7.05, 9.35), 1.68, m.sign_red, max_width=12.6, depth=0.18)
    can_a.text_3d("WANDA PLAZA", (1.2, -7.05, 8.05), 0.58, m.sign_red, max_width=12.6, depth=0.12)
    can_a.text_3d("A", (0.0, 1.35, 3.65), 0.65, m.sign_white, max_width=1.2, depth=0.05)

    # Upper Podium (`Z = 9.25..31.5 m`) with Closely-Spaced Warm Cream/Champagne Vertical Stone Pilasters (`pitch 2.35m`!) + Recessed Dark Glass!
    ex.box((w_xc, w_yc, 20.35), (w_len - 1.2, wd_pod - 1.2, 22.2), m.blinds[2])
    ex.box((w_xc, w_yc, 20.35), (w_len, wd_pod, 22.2), m.glass_dark)
    for px_pil in np.arange(wx0 + 0.6, wx1 + 0.1, 2.35):
        ex.box((float(px_pil), wy_front - 0.18, 20.35), (0.86, 0.68, 22.3), m.stone_wanda)
        ex.box((float(px_pil), wy_front + wd_pod + 0.18, 20.35), (0.86, 0.68, 22.3), m.stone_wanda)
    for z_sp in (14.6, 20.0, 25.4, 31.1):
        ex.box((w_xc, wy_front + 0.02, z_sp), (w_len + 0.2, 0.34, 0.48), m.stone_wanda_sp)

    # Colorful Commercial Facade Lightboxes & Brand Signage (`新世界百货`, `万达影城 IMAX`, Retail Billboards!)
    nw_sign = ex.child((646.5, wy_front - 0.58, 9.6), 0.0)
    nw_sign.box((0.0, 0.0, 0.0), (14.5, 0.28, 3.2), m.steel_dark)
    nw_sign.box((-3.8, -0.16, -0.2), (6.4, 0.14, 2.4), m.led_emerald)
    nw_sign.box((3.6, -0.16, -0.2), (5.8, 0.14, 2.4), m.led_cloud)
    nw_sign.text_3d("新世界百货", (-2.2, -0.28, 1.45), 1.42, m.sign_red, max_width=12.8, depth=0.16)

    lightboxes = [
        (716.0, 17.5, 16.0, 8.8, m.led_coral, "万达影城  IMAX", m.sign_white),
        (754.0, 17.5, 18.0, 9.2, m.led_sapphire, "全球美食汇", m.sign_gold),
        (796.0, 17.5, 16.5, 8.8, m.led_magenta, "时尚精品百货", m.sign_white),
        (838.0, 17.5, 18.5, 9.2, m.led_cyan, "新世界百货  NEW WORLD", m.sign_white),
    ]
    for lx_b, lz_b, lw_b, lh_b, lmat, ltxt, tmat in lightboxes:
        lb = ex.child((lx_b, wy_front - 0.62, lz_b), 0.0)
        lb.box((0.0, 0.08, 0.0), (lw_b + 0.8, 0.36, lh_b + 0.8), m.steel_dark)
        lb.box((0.0, -0.12, 0.0), (lw_b, 0.14, lh_b), lmat)
        lb.box((0.0, -0.18, -lh_b * 0.26), (lw_b * 0.86, 0.08, lh_b * 0.24), m.led_gold)
        lb.text_3d(ltxt, (0.0, -0.24, lh_b * 0.14), 1.32, tmat, max_width=lw_b * 0.88, depth=0.12)
    ex.child((756.0, wy_front - 0.65, 28.6), 0.0).text_3d("万达广场  WANDA PLAZA", (0.0, 0.0, 0.0), 2.55, m.sign_red, max_width=38.0, depth=0.22)

    # 3 Stepped Wanda Upper Hotel/Office Towers (`Z = 31.5 .. 118m / 128m / 148m`) with matching Vertical Cream/Champagne Stone Pilasters!
    for tx, tw_w, td_w, th in ((658.0, 42.0, 38.0, 118.0), (732.0, 46.0, 40.0, 128.0), (846.0, 50.0, 40.0, 148.0)):
        ty_c = -280.0
        zh_t = th - 31.5
        zc_t = 31.5 + zh_t * 0.5
        ex.box((tx, ty_c, zc_t), (tw_w - 1.2, td_w - 1.2, zh_t - 0.6), m.blinds[1])
        ex.box((tx, ty_c, zc_t), (tw_w, td_w, zh_t), m.glass_dark)
        ex.box((tx, ty_c, th + 0.6), (tw_w + 1.0, td_w + 1.0, 1.2), m.stone_wanda)
        for px_t in np.arange(tx - tw_w * 0.5, tx + tw_w * 0.5 + 0.1, 2.35):
            for sgn_f in (-1.0, 1.0):
                ex.box((float(px_t), ty_c + sgn_f * (td_w * 0.5 + 0.18), zc_t), (0.82, 0.56, zh_t), m.stone_wanda)
        for py_t in np.arange(ty_c - td_w * 0.5, ty_c + td_w * 0.5 + 0.1, 2.45):
            for sgn_f in (-1.0, 1.0):
                ex.box((tx + sgn_f * (tw_w * 0.5 + 0.18), float(py_t), zc_t), (0.56, 0.82, zh_t), m.stone_wanda)
        for z_band in np.arange(39.5, th, 16.0):
            ex.box((tx, ty_c, float(z_band)), (tw_w + 0.75, td_w + 0.75, 0.65), m.stone_wanda_sp)

    # Gemdale Center (`金地中心`, `X in [940..1095], Y = -272`, `168m / 135m`)
    _build_punched_grid_block(ex, 1018.0, -275.0, 152.0, 62.0, 0.15, 24.5, 18, 8, 6.0, 0.24, 0.26, m.stone_cctv, m.glass_cwtc, m.blinds, rng)
    for gx, gh, glbl in ((986.0, 168.0, "金地中心"), (1062.0, 135.0, "GEMDALE")):
        gtw = _build_curtain_tower_with_blinds(ex, gx, -270.0, 45.0, 43.0, gh, m.glass_cwtc, m.stone_cctv, m.louver_dark, m.crown_gold, m.blinds, rng, taper=0.02, power=6.5, fin_step=1)
        gtw.child((0.0, -22.0, gh - 4.5), 0.0).text_3d(glbl, (0.0, 0.0, 0.0), 2.4, m.sign_white, max_width=28.0, depth=0.20)


# ============================================================================
# 7C. BEIJING SKP & CHINA CENTRAL PLACE (`华贸SKP` — `Ref_SV21_Beijing_SKP` 1:1!)
# ============================================================================

def _build_beijing_skp_and_huamao(ex: Any, m: SimpleNamespace, rng: Random) -> None:
    """Rebuilds Beijing SKP + 1F-2F luxury vitrines + sloped crystal atrium + 3 Huamao international towers (`SV21` 1:1!)."""
    # Exact OSM footprint of Beijing SKP (`w289331432`: `X in [1348.0..1494.0], Y in [-308.6..-99.6]`, `146m x 209m`)
    sx0, sx1, sy0, sy1 = 1348.0, 1494.0, -308.6, -99.6
    s_xc, s_yc = 0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1)
    sw, sd = sx1 - sx0, sy1 - sy0

    # Raised granite luxury drop-off promenade around SKP (`X in [1322..1505], Y in [-326..-92], Z = 0.16 m`)
    ex.box((1414.0, -209.0, 0.08), (184.0, 234.0, 0.16), m.stone_cctv)
    # Trimmed dark-green yew hedge row along SKP West drop-off island (`X = 1325.5`, `SV21` midground!)
    ex.box((1325.5, -248.0, 0.62), (1.6, 118.0, 0.95), m.hedge_lush)

    # 1. SKP 1F–2F Glazed Luxury Flagship Corner & Arcade Vitrines (`Z = 0.16..8.2 m`) + Projecting Dark-Bronze Canopy!
    ex.box((s_xc, s_yc, 4.2), (sw - 2.4, sd - 2.4, 8.1), m.stone_dark)
    # Projecting dark rose-bronze steel marquee canopy (`Z = 6.45m`, `projection = 3.2m`) wrapping West & South frontages!
    ex.box((sx0 - 1.5, s_yc, 6.45), (3.4, sd + 3.2, 0.44), m.bronze_dark_skp)
    ex.box((sx0 - 1.5, s_yc, 6.20), (2.8, sd + 2.4, 0.08), m.vitrine_gold)
    ex.box((s_xc, sy0 - 1.5, 6.45), (sw + 3.2, 3.4, 0.44), m.bronze_dark_skp)
    ex.box((s_xc, sy0 - 1.5, 6.20), (sw + 2.4, 2.8, 0.08), m.vitrine_gold)

    brands_w = ("PRADA", "GUCCI", "CHANEL", "LOUIS VUITTON", "DIOR", "HERMES", "CARTIER", "FENDI", "CELINE", "BVLGARI")
    # West Arcade (`X = 1348.0`, `Y in [-306..-104]`, directly facing Xidawang Rd `SV21`!)
    for bi_w, vy in enumerate(np.arange(sy0 + 7.5, sy1 - 5.0, 10.4)):
        v_glow = m.vitrine_gold if bi_w % 2 == 0 else m.vitrine_warm_rose
        ex.box((sx0 + 1.1, float(vy), 3.15), (1.8, 7.6, 5.7), v_glow)
        # Interior luxury display pedestals & golden vertical vitrine frames
        for dy_p in (-2.0, 0.0, 2.0):
            ex.box((sx0 + 0.65, float(vy) + dy_p, 1.45), (0.55, 0.55, 2.1), m.stone_dark if dy_p == 0.0 else m.gold_brass)
        ex.box((sx0 - 0.04, float(vy), 3.25), (0.12, 7.8, 5.95), m.glass_clear)
        ex.box((sx0 - 0.12, float(vy) - 4.4, 4.2), (0.48, 1.35, 8.1), m.bronze_dark_skp)
        brand = brands_w[bi_w % len(brands_w)]
        ex.child((sx0 - 0.18, float(vy), 5.55), -math.pi * 0.5).text_3d(brand, (0.0, 0.0, 0.0), 0.42, m.sign_gold, max_width=6.2, depth=0.04)

    # South Arcade (`Y = -308.6`, `X in [1352..1490]`, facing Jianguo Rd & `SV21` right!)
    for bi_s, vx in enumerate(np.arange(sx0 + 7.5, sx1 - 5.0, 10.4)):
        v_glow = m.vitrine_gold if bi_s % 2 == 0 else m.vitrine_warm_rose
        ex.box((float(vx), sy0 + 1.1, 3.15), (7.6, 1.8, 5.7), v_glow)
        ex.box((float(vx), sy0 - 0.04, 3.25), (7.8, 0.12, 5.95), m.glass_clear)
        ex.box((float(vx) - 4.4, sy0 - 0.12, 4.2), (1.35, 0.48, 8.1), m.bronze_dark_skp)
        brand = brands_w[(bi_s + 2) % len(brands_w)]
        ex.child((float(vx), sy0 - 0.18, 5.55), 0.0).text_3d(brand, (0.0, 0.0, 0.0), 0.42, m.sign_gold, max_width=6.2, depth=0.04)

    # 2. SKP 3F–6F Iconic Smoky Dark Rose-Bronze Curtain Wall + Fine Rose-Bronze / Metallic Champagne Vertical Fin Grille (`Z = 8.2..26.6m`)
    ex.box((s_xc, s_yc, 17.4), (sw - 1.4, sd - 1.4, 18.2), m.bronze_dark_skp)
    ex.box((s_xc, s_yc, 17.4), (sw, sd, 18.4), m.glass_skp_dark)

    # Closely-spaced (`1.12m` pitch!) curved/vertical rose-bronze & metallic champagne fin louvers + bay mullions (`SV21`!)
    for fy_f in np.arange(sy0 + 24.0, sy1 - 0.5, 1.15):
        is_major = int(round(fy_f)) % 12 == 0
        f_mat = m.champagne_skp if is_major else m.bronze_skp
        ex.box((sx0 - 0.22, float(fy_f), 17.4), (0.58 if is_major else 0.36, 0.28 if is_major else 0.16, 18.4), f_mat)
        ex.box((sx1 + 0.22, float(fy_f), 17.4), (0.36, 0.16, 18.4), m.bronze_skp)
    for fx_f in np.arange(sx0 + 26.0, sx1 - 0.5, 1.15):
        is_major = int(round(fx_f)) % 12 == 0
        f_mat = m.champagne_skp if is_major else m.bronze_skp
        ex.box((float(fx_f), sy0 - 0.22, 17.4), (0.28 if is_major else 0.16, 0.58 if is_major else 0.36, 18.4), f_mat)
        ex.box((float(fx_f), sy1 + 0.22, 17.4), (0.16, 0.36, 18.4), m.bronze_skp)

    # Double-Stepped Brushed Metallic Champagne Cornice Crown (`Z = 26.6..31.0 m`, unmistakable in `SV21`!)
    ex.box((s_xc, s_yc, 27.6), (sw + 1.2, sd + 1.2, 2.0), m.champagne_skp)
    ex.box((s_xc, s_yc, 28.8), (sw + 1.5, sd + 1.5, 0.45), m.bronze_dark_skp)
    ex.box((s_xc, s_yc, 30.0), (sw + 0.6, sd + 0.6, 1.95), m.champagne_skp)
    ex.box((s_xc, s_yc, 31.1), (sw + 1.1, sd + 1.1, 0.38), m.bronze_skp)

    # SW Brushed Champagne Metallic Corner Sign Bastion (`X in [1347.6..1373.5], Y in [-309.0..-284.5]`, `SV21` right-of-center!)
    ex.box((sx0 + 12.6, sy0 + 12.0, 17.5), (26.0, 25.0, 18.6), m.champagne_skp)
    for z_seam in np.arange(10.5, 26.5, 2.6):
        ex.box((sx0 + 12.6, sy0 + 12.0, float(z_seam)), (26.3, 25.3, 0.14), m.bronze_dark_skp)
    # Sculpted dark-bronze circular emblem + `北京SKP` on West & South bastion faces + Bold Red 3D Rooftop `SKP` Letters!
    w_bast = ex.child((sx0 - 0.55, sy0 + 12.0, 21.8), -math.pi * 0.5)
    w_bast.cylinder((-6.2, 0.0, 0.0), (-6.2, -0.22, 0.0), 1.55, m.bronze_dark_skp, segments=18)
    w_bast.text_3d("北京SKP", (2.2, -0.18, 0.0), 2.15, m.bronze_dark_skp, max_width=14.5, depth=0.16)
    s_bast = ex.child((sx0 + 13.0, sy0 - 0.55, 21.8), 0.0)
    s_bast.cylinder((-6.4, 0.0, 0.0), (-6.4, -0.22, 0.0), 1.55, m.bronze_dark_skp, segments=18)
    s_bast.text_3d("北京SKP", (2.2, -0.18, 0.0), 2.15, m.bronze_dark_skp, max_width=14.5, depth=0.16)

    # Bold Glowing Red 3D Rooftop `SKP` Letters (`Z = 32.8 m` on West & South parapets!)
    ex.child((sx0 - 0.35, sy0 + 38.0, 32.9), -math.pi * 0.5).text_3d("SKP", (0.0, 0.0, 0.0), 3.85, m.sign_red, max_width=18.0, depth=0.32)
    ex.child((sx0 + 34.0, sy0 - 0.35, 32.9), 0.0).text_3d("SKP", (0.0, 0.0, 0.0), 3.85, m.sign_red, max_width=18.0, depth=0.32)
    ex.child((sx0 + 92.0, sy0 - 0.35, 32.7), 0.0).text_3d("BEIJING SKP", (0.0, 0.0, 0.0), 2.65, m.sign_red, max_width=28.0, depth=0.26)

    # 3. Sloped Crystalline Glass Atrium Pavilion & Diamond-Lattice Luxury Wing (`SV21` right-center at `(1392..1430, -320..-295)`)
    cry_b = [(1384.0, -320.0, 6.8), (1426.0, -320.0, 6.8), (1426.0, -296.0, 6.8), (1384.0, -296.0, 6.8)]
    cry_t = [(1380.0, -323.5, 27.6), (1429.0, -323.5, 26.2), (1427.0, -296.0, 26.2), (1382.0, -296.0, 27.6)]
    ex.box((1405.0, -308.0, 3.45), (42.0, 22.0, 6.7), m.vitrine_gold)
    ex.box((1405.0, -308.0, 3.45), (42.6, 22.6, 6.7), m.glass_clear)
    # 1F white diamond-lattice luxury screen (`SV21` lower right!)
    for dx_l in np.arange(1385.0, 1425.0, 2.2):
        ex.beam((float(dx_l), -319.4, 0.2), (float(dx_l) + 2.2, -319.4, 6.5), 0.12, 0.12, m.fin_white)
        ex.beam((float(dx_l) + 2.2, -319.4, 0.2), (float(dx_l), -319.4, 6.5), 0.12, 0.12, m.fin_white)
    for i in range(4):
        inxt = (i + 1) % 4
        ex.quad(cry_b[i], cry_b[inxt], cry_t[inxt], cry_t[i], m.glass_cwtc)
        for fk in range(1, 12):
            f = fk / 12.0
            p0 = tuple(cry_b[i][c] + (cry_b[inxt][c] - cry_b[i][c]) * f for c in range(3))
            p1 = tuple(cry_t[i][c] + (cry_t[inxt][c] - cry_t[i][c]) * f for c in range(3))
            ex.beam(p0, p1, 0.20, 0.24, m.fin_silver)
    ex.poly3d(cry_t, m.fin_huamao)

    # 4. ALL 3 Tall China Central Place (`华贸中心 1/2/3号写字楼`) Silver-Grey International Office Towers + Hotels!
    #    Exact OSM coordinates: Tower 1 `(1451.8, -271.1)` 162m, Tower 2 `(1559.1, -276.1)` 174m, Tower 3 `(1662.5, -272.7)` 154m!
    huamao_towers = [
        (1451.8, -269.0, 50.0, 56.0, 162.0, "华贸中心"),
        (1559.1, -275.0, 51.0, 58.0, 174.0, "CHINA CENTRAL"),
        (1662.5, -272.5, 50.0, 56.0, 154.0, "华贸中心"),
    ]
    for hx_h, hy_h, hw_h, hd_h, hh_h, h_lbl in huamao_towers:
        htw = _build_curtain_tower_with_blinds(
            ex, hx_h, hy_h, hw_h, hd_h, hh_h,
            m.glass_cwtc, m.fin_huamao, m.louver_dark, m.crown_gold, m.blinds, rng,
            taper=0.04, power=6.2, n_seg=28, fin_step=1, horiz_band_every=2,
        )
        # Articulated silver-grey international architectural crown frame
        htw.box((0.0, 0.0, hh_h + 3.2), (hw_h * 0.86, hd_h * 0.86, 6.4), m.fin_huamao)
        htw.child((-hw_h * 0.44, 0.0, hh_h + 2.8), -math.pi * 0.5).text_3d(h_lbl, (0.0, 0.0, 0.0), 2.4, m.sign_white, max_width=28.0, depth=0.18)

    # Huamao Shopping Center Podiums (`w1259094560/61`) + JW Marriott (`94m`) & Ritz-Carlton (`82m`)
    _build_punched_grid_block(ex, 1548.0, -291.5, 168.0, 32.0, 0.16, 24.0, 22, 5, 6.0, 0.24, 0.26, m.stone_cctv, m.glass_cwtc, m.blinds, rng)
    _build_punched_grid_block(ex, 1548.2, -145.3, 72.0, 44.0, 0.16, 94.0, 14, 9, 4.1, 0.24, 0.26, m.stone_warm, m.glass_bronze, m.blinds, rng)
    _build_punched_grid_block(ex, 1641.0, -141.5, 68.0, 44.0, 0.16, 82.0, 13, 9, 4.1, 0.26, 0.28, m.stone_zhongfu, m.glass_bronze, m.blinds, rng)


# ============================================================================
# 7D. PARKVIEW GREEN, JINGGUANG 209m & WFC CRYSTAL TWINS
# ============================================================================

def build_four_direction_cbd_landmarks(ir: Any, m: SimpleNamespace) -> None:
    """Builds The Place Sky-Screen, Parkview Green Pyramid, Wanda/Gemdale, Beijing SKP/Huamao, Jingguang 209m & WFC Crystal Twins."""
    ex = ir.batch("扩展地标_世贸天阶_芳草地_万达金地_SKP华贸_京广WFC_ExpandedCBD")
    rng = Random(302026)

    # 7A. THE PLACE (`世贸天阶` — `SV09` full architectural rebuild!)
    _build_the_place_skyscreen(ex, m, rng)

    # 7B. PARKVIEW GREEN (`侨福芳草地`, `(-1180.7, 847.4)`, `88m` Sloped White-Diagrid Glass Pyramid, `SV19`)
    pg = ex.child((-1180.7, 847.4, 0.0), 0.0)
    _build_punched_grid_block(pg, -22.0, 8.0, 34.0, 42.0, 0.15, 68.0, 8, 9, 4.0, 0.22, 0.24, m.res_terracotta, m.glass_dark, m.blinds, rng)
    _build_punched_grid_block(pg, 22.0, -8.0, 34.0, 42.0, 0.15, 58.0, 8, 9, 4.0, 0.22, 0.24, m.stone_warm, m.glass_dark, m.blinds, rng)
    pg_b = [(-66.0, -56.0, 0.15), (66.0, -56.0, 0.15), (66.0, 56.0, 0.15), (-66.0, 56.0, 0.15)]
    pg_t = [(-18.0, 26.0, 88.0), (18.0, 26.0, 88.0), (18.0, 44.0, 88.0), (-18.0, 44.0, 88.0)]
    for i in range(4):
        inxt = (i + 1) % 4
        _quad_wall_with_diagrid_and_blinds(pg, pg_b[i], pg_b[inxt], pg_t[inxt], pg_t[i], nu=8, nv=8, glass_mat=m.glass_clear, steel_mat=m.fin_white, blinds=m.blinds, rng=rng, with_blinds=False)
    pg.poly3d(pg_t, m.glass_clear)

    # 7C. CBD WANDA PLAZA & GEMDALE (`SV11` full architectural rebuild!)
    _build_wanda_and_gemdale(ex, m, rng)

    # 7D. BEIJING SKP & HUAMAO 3 TOWERS (`SV21` full architectural rebuild!)
    _build_beijing_skp_and_huamao(ex, m, rng)

    # 7E. 209m JINGGUANG CENTER (`(-178.0, 929.0)`) + WFC CRYSTAL TWINS (`2x128m`) + HUJIALOU WALK-UP (`SV13`, `SV14`)
    px_j, py_j = -212.0, 963.0
    a0, a1 = math.radians(-86.0), math.radians(8.0)
    arc_out = [(px_j + math.cos(a) * 58.0, py_j + math.sin(a) * 58.0) for a in np.linspace(a0, a1, 20)]
    arc_in = [(px_j + math.cos(a) * 26.0, py_j + math.sin(a) * 26.0) for a in np.linspace(a1, a0, 20)]
    fan_poly = Polygon(arc_out + arc_in).buffer(0)
    ex.extrude_shapely(fan_poly.buffer(4.5, join_style="mitre"), -0.05, 24.5, wall_mat=m.stone_rose_jg, top_mat=m.stone_rose_jg)
    ex.extrude_shapely(fan_poly.buffer(-0.55), 24.5, 203.0, wall_mat=m.blinds[2], top_mat=m.bronze_skp)
    ex.extrude_shapely(fan_poly, 24.5, 204.0, wall_mat=m.glass_sapphire, top_mat=m.bronze_skp)
    ex.extrude_shapely(fan_poly.buffer(-2.8), 204.0, 209.0, wall_mat=m.bronze_skp, top_mat=m.bronze_skp)
    for a_m in np.linspace(a0, a1, 20):
        ex.beam((px_j + math.cos(a_m) * 58.2, py_j + math.sin(a_m) * 58.2, 24.5), (px_j + math.cos(a_m) * 58.2, py_j + math.sin(a_m) * 58.2, 208.5), 0.36, 0.42, m.bronze_skp)

    for wcx, wcy in ((-312.0, 764.0), (-238.0, 764.0)):
        _build_curtain_tower_with_blinds(ex, wcx, wcy, 47.0, 47.0, 126.0, m.glass_cwtc, m.fin_white, m.louver_dark, m.crown_gold, m.blinds, rng, taper=0.04, power=3.2, n_seg=16)
    ex.box((-275.0, 758.0, 9.25), (30.0, 46.0, 18.5), m.glass_cwtc)
    b_wl, b_wr = (-288.5, 735.0, 0.15), (-261.5, 735.0, 0.15)
    t_wl, t_wr = (-286.5, 735.0, 13.8), (-263.5, 735.0, 13.8)
    prow_t, pb_l, pb_r = (-273.5, 718.2, 11.2), (-281.5, 725.5, 0.15), (-266.5, 725.5, 0.15)
    for p0, p1, p2 in ((t_wl, prow_t, t_wr), (b_wl, pb_l, t_wl), (t_wl, pb_l, prow_t), (b_wr, t_wr, pb_r), (t_wr, prow_t, pb_r), (pb_l, pb_r, prow_t)):
        ex.poly3d([p0, p1, p2], m.glass_clear)
        ex.beam(p0, p1, 0.26, 0.26, m.fin_white)
        ex.beam(p1, p2, 0.26, 0.26, m.fin_white)
        ex.beam(p2, p0, 0.26, 0.26, m.fin_white)

    _build_punched_grid_block(ex, -127.0, 888.0, 54.0, 14.8, 0.0, 21.8, 14, 3, 3.1, 0.32, 0.36, m.res_terracotta, m.glass_dark, m.blinds, rng, yaw=math.pi * 0.5)


def build_all_guomao_landmarks(ir: Any, gfx: Dict[str, str] | None, hero_buildings: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    ir.category = "00_HD_Landmarks"
    m = make_landmark_palette(ir, gfx)
    build_china_zun_528m(ir, m)
    build_cctv_and_tvcc(ir, m)
    build_cwtc_and_hermes_mall(ir, m)
    build_yintai_centre(ir, m)
    soho_count = build_jianwai_soho_and_reignwood(ir, m, hero_buildings)
    build_cbd_ring_and_brtv(ir, m)
    build_four_direction_cbd_landmarks(ir, m)
    return {"soho_and_reignwood_built": soho_count}
