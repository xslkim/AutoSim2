"""Layers 3 & 4 (Part A) of Greater Guomao (`BeijingGuomao`) 5-Layer Reconstruction:
Bespoke 2.5x-Zoom Architectural Landmarks with Daytime Interior Blind Backings & Streetview-Verified Podiums.

Covers all Core & Four-Direction Greater Guomao Hero Landmarks:
  1. China Zun (`中信大厦·中国尊`, 528m): 35.5m outward-flaring double-curved woven-rib skirt,
     4 sweeping parabolic wave arch portals (`1号门 / 2号门`), clear recessed lobby, daytime blinds.
  2. CCTV Headquarters (`234m`) & TVCC (`159m`): adaptive OMA steel diagrid, soffit circular oculi,
     rooftop helipad, horizontal stone stepped podium with 6 white satellite dishes, `光华路1号院`
     curved silver entrance monolith, cultural perimeter wall & 31m cellular telecom lattice mast.
  3. CWTC 3A (`330m`), 3B (`296m`), Phase 1/2 (`155m`), China World Hotel & China World Mall East
     (south beige-stone podium + north 2F 11.4m pale cyan-grey fine-mullion Hermès flagship curtain wall
     + 4 golden diamond-lattice obelisks + Tower B steel I-beam glass canopy).
  4. Beijing Yintai Centre `in01` (`250m` red palace-lantern crown + `2x186m` wings): authentic north
     warm-stone square-grid podium, TWO freestanding perforated stone open-lattice lantern pylons (`21.5m` & `16.8m`),
     giant 3D red `YINTAI.COM` lawn sculpture, and curved barrel-vault `HUAWEI` west flagship wing.
  5. Jianwai SOHO East & West (all 19 real OSM narrow-white-frame towers + villas + `12号楼` 3-story
     glass & white-louver commercial podium with low white picket fence) + Reignwood Center (`华彬中心` 92m rose-glass arch).
  6. CBD Skyscraper Ring (`Samsung 260m`, `Sunshine 228m`, `CP Twins 2x238m + 4F white vertical-fin podium`,
     `Taikang 216m`, `China Life 190m`, `Zhongfu 118m cylindrical dome tower`, `Kerry Twins 132m + Kerry Mall`,
     `FFC 265m`, `SK 133m`, `BRTV 北京广播电视台 239m` with mid-height X-braced sky-void).
  7. Four-Direction Expanded CBD Landmarks: `The Place 220m Sky-Screen`, `Parkview Green 88m Glass Pyramid`,
     `Wanda Plaza + Gemdale Twins`, `Beijing SKP + Huamao 3 Towers`, `Jingguang 209m + WFC Crystal Twins`.
"""

from __future__ import annotations

import math
from random import Random
from types import SimpleNamespace
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient


def make_landmark_palette(ir: Any, gfx: Dict[str, str]) -> SimpleNamespace:
    def m(name: str, col: str, kind: str = "plain", rough: float = 0.5, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.4, **kw: Any) -> int:
        return ir.mat(name, col, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m, **kw)

    return SimpleNamespace(
        # Translucent Curtain & Storefront Glasses (exported as Non-Nanite translucent M_AS2_ArchGlass_V2!)
        glass_zun=m("地标·中国尊银蓝镀膜幕墙", "#7094ae", kind="curtain_glass", rough=0.06, metal=0.45),
        glass_cctv=m("地标·央视灰蓝高反幕墙", "#5d778b", kind="curtain_glass", rough=0.07, metal=0.46),
        glass_cwtc=m("地标·国贸冰蓝晶莹幕墙", "#6d92aa", kind="curtain_glass", rough=0.06, metal=0.42),
        glass_hermes=m("地标·爱马仕浅青灰细竖梃幕墙", "#8db0ad", kind="clear_glass", rough=0.04, metal=0.14),
        glass_bronze=m("地标·国贸一二期香槟金幕墙", "#827057", kind="curtain_glass", rough=0.08, metal=0.48),
        glass_rose=m("地标·华彬中心玫瑰古铜幕墙", "#9e6b66", kind="curtain_glass", rough=0.07, metal=0.50),
        glass_dark=m("地标·深灰蓝商业幕墙", "#354756", kind="curtain_glass", rough=0.08, metal=0.40),
        glass_sapphire=m("地标·京广209m深宝蓝幕墙", "#244c78", kind="curtain_glass", rough=0.06, metal=0.52),
        glass_clear=m("地标·首层大堂超白高透清玻", "#a2c0c8", kind="storefront_glass", rough=0.03, metal=0.06),
        # Daytime Multi-Tone Interior Office Blinds & Illuminated Lobby Cores (visible behind translucent glass!)
        blinds=[
            m("室内·日间百叶浅灰白", "#c8ced4", kind="plaster", rough=0.72),
            m("室内·日间百叶米白", "#d4cfc4", kind="plaster", rough=0.74),
            m("室内·日间办公中灰蓝", "#7e8e9c", kind="plaster", rough=0.70),
            m("室内·日间办公深影灰", "#4c5864", kind="plaster", rough=0.76),
        ],
        lobby_warm=m("室内·大堂暖白发光天棚", "#ffefd4", kind="streetlamp", rough=0.20, emit=3.8),
        lobby_wall=m("室内·大堂米黄洞石内墙", "#dfd5c3", kind="stone", rough=0.46, tile_m=2.0),
        # Structural Metals & Mullions
        fin_champagne=m("地标·中国尊香槟银铝翼", "#d2cdc0", kind="metal", rough=0.24, metal=0.80),
        fin_silver=m("地标·亮银阳极氧化铝翼", "#dce0e4", kind="metal", rough=0.22, metal=0.84),
        fin_white=m("地标·正大裙房纯白竖向百叶", "#f1f2ee", kind="paint", rough=0.30, metal=0.16),
        diagrid_steel=m("地标·央视钛灰外筒钢构", "#4d565f", kind="metal", rough=0.32, metal=0.76),
        steel_dark=m("地标·深炭灰幕墙龙骨", "#2e333a", kind="metal", rough=0.38, metal=0.68),
        bronze_skp=m("地标·SKP玫瑰古铜金属竖肋", "#7e584a", kind="metal", rough=0.28, metal=0.78),
        gold_brass=m("地标·香槟金铜饰", "#cca65a", kind="metal", rough=0.24, metal=0.86),
        louver_dark=m("地标·避难层深灰金属百叶", "#2b3138", kind="metal", rough=0.50, metal=0.55),
        tvcc_zinc=m("地标·北配楼钛锌折板", "#5e5c58", kind="metal", rough=0.38, metal=0.68),
        # Architectural Stones & Facade Panels
        stone_warm=m("地标·国贸米黄干挂莱姆石", "#d6cbb9", kind="stone", rough=0.50, tile_m=2.2),
        stone_cctv=m("地标·央视台基浅灰白花岗岩", "#cbc9c2", kind="stone", rough=0.52, tile_m=2.4),
        stone_dark=m("地标·基座深芝麻黑花岗岩", "#484b4f", kind="stone", rough=0.48, tile_m=2.0),
        stone_yintai=m("地标·银泰暖灰褐干挂花岗岩", "#9a8274", kind="stone", rough=0.52, tile_m=2.2),
        stone_zhongfu=m("地标·中服大厦米白古典干挂石", "#d8cfc0", kind="stone", rough=0.50, tile_m=2.2),
        stone_sand=m("地标·世贸天阶欧式暖砂岩", "#d9c7a9", kind="stone", rough=0.52, tile_m=2.2),
        stone_sand_trim=m("地标·欧式雕花浅米白线脚", "#ece2d0", kind="stone", rough=0.46, tile_m=1.8),
        stone_rose_jg=m("地标·京广暖红棕花岗岩裙房", "#8d6256", kind="stone", rough=0.46, tile_m=2.0),
        white_soho=m("地标·建外SOHO纯白窄框铝板", "#f0efe9", kind="paint", rough=0.32, metal=0.16),
        helipad_deck=m("地标·屋面深灰混凝土甲板", "#474c52", kind="concrete", rough=0.72, tile_m=3.2),
        # Emissive Crowns, Signage & LED Screens
        lantern_red=m("地标·银泰中国红宫灯透光核", "#b8221c", kind="streetlamp", rough=0.26, emit=1.15),
        yintai_red_solid=m("地标·银泰YINTAI红雕塑烤漆", "#cc1b22", kind="paint", rough=0.24, metal=0.18),
        crown_gold=m("地标·塔冠暖金内透光", "#ffd89a", kind="streetlamp", rough=0.22, emit=2.2),
        sky_aurora_cyan=m("地标·天幕极光青蓝LED", "#28b8e8", kind="streetlamp", rough=0.18, emit=2.6),
        sky_aurora_blue=m("地标·天幕深海星蓝LED", "#1b5cd6", kind="streetlamp", rough=0.18, emit=2.4),
        sky_aurora_gold=m("地标·天幕流金珊瑚LED", "#f4a83a", kind="streetlamp", rough=0.18, emit=2.5),
        obelisk_gold=m("地标·国贸广场金色菱格灯柱", "#ffd480", kind="streetlamp", rough=0.22, emit=4.2),
        sign_blue_citic=m("地标·中国尊深蓝导视牌", "#12468c", kind="paint", rough=0.28, metal=0.15),
        sign_white=m("地标·高亮立体白字", "#fffdf7", kind="streetlamp", rough=0.20, emit=5.2),
        sign_gold=m("地标·商业暖金立体发光字", "#ffe09c", kind="streetlamp", rough=0.20, emit=5.2),
        sign_red=m("地标·塔顶红色立体发光字", "#ef2328", kind="streetlamp", rough=0.20, emit=5.8),
        skyscreen_led=m(
            "地标·世贸天阶220m极光LED天幕",
            "#ffffff",
            kind="authored_emissive",
            rough=0.16,
            metal=0.0,
            emit=2.8,
            tile_m=1.0,
            authored_uv=True,
            bc_path=gfx["gfx_skyscreen_aurora"],
        ),
        wanda_led=m(
            "地标·万达广场转角蓝天巨幕",
            "#ffffff",
            kind="authored_emissive",
            rough=0.18,
            metal=0.0,
            emit=2.4,
            tile_m=1.0,
            authored_uv=True,
            bc_path=gfx["gfx_wanda_billboard_sky"],
        ),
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
# 1. CHINA ZUN (`中信大厦·中国尊`, 528.0 m) — WITH 35.5m FLARED WOVEN SKIRT & ARCHES
# ============================================================================

def build_china_zun_528m(ir: Any, m: SimpleNamespace) -> None:
    """CITIC Tower / China Zun at exact OSM centroid `(319.0, 111.2)` (`GM-05-F/R`, `GM-07-F/R`)."""
    cx, cy = 319.0, 111.2
    zun = ir.batch("地标_中信大厦_中国尊_528m").child((cx, cy, 0.0), 0.0)
    H = 528.0
    z_waist = 382.0
    z_skirt_top = 36.0
    rng = Random(528108)

    def body_hw_at(z: float) -> float:
        if z <= z_waist:
            u = (z_waist - z) / z_waist
            return 27.0 + (39.0 - 27.0) * (u ** 1.85)
        u = (z - z_waist) / (H - z_waist)
        return 27.0 + (34.5 - 27.0) * (u ** 1.85)

    def skirt_flare_at(z: float) -> float:
        # Dramatic outward double-curved flare below Z = 36m reaching +8.6m at ground (`GM-05-F` & `GM-05-R`!)
        if z >= z_skirt_top:
            return 0.0
        u = (z_skirt_top - max(0.0, z)) / z_skirt_top
        return 8.6 * (u ** 2.05)

    def arch_cut_z(x_rel: float, y_rel: float) -> float:
        # Sweeping parabolic wave entrance arch on each of the 4 cardinal faces (`|coord_along_face| < 22.5 m -> apex 15.8 m`)
        ax, ay = abs(x_rel), abs(y_rel)
        u_face = ax if ay >= ax else ay
        half_span = 22.5
        if u_face >= half_span:
            return 0.22
        return 0.22 + 15.6 * (math.cos(0.5 * math.pi * (u_face / half_span)) ** 1.45)

    def rim_z_at(theta: float, z_nom: float) -> float:
        if z_nom <= 465.0:
            return z_nom
        blend = (z_nom - 465.0) / (H - 465.0)
        corner_wave = math.sin(2.0 * theta) ** 2
        return 465.0 + blend * (516.2 + 11.8 * corner_wave - 465.0)

    # 1A. Flat light-grey granite plaza plinth (`Z = 0..0.24 m`, matching flush Guanghua Rd forecourt in `GM-05-F`!)
    zun.box((0.0, 0.0, 0.12), (108.0, 104.0, 0.24), m.stone_cctv)

    # 1B. Upper Tower Body (`Z = 36.0 .. 528.0 m`) + Recessed Multi-Tone Daytime Office Blind Core!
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

    # Inner daytime blind backing mesh (opaque Nanite!)
    in_verts = [pt for r in inner_rings for pt in r]
    in_faces, in_mats = [], []
    for ti in range(n_tiers - 4):
        b0, b1 = ti * n_seg, (ti + 1) * n_seg
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            in_faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            in_mats.append(m.louver_dark if ti in refuge_tiers else m.blinds[(ti * 3 + j) % len(m.blinds)])
    zun.mesh(in_verts, in_faces, in_mats, smooth=False)

    # Outer translucent `glass_zun` curtain wall + 7 dark refuge louver bands
    out_verts = [pt for r in outer_rings for pt in r]
    out_faces, out_mats = [], []
    for ti in range(n_tiers):
        b0, b1 = ti * n_seg, (ti + 1) * n_seg
        is_refuge = ti in refuge_tiers
        fmat = m.louver_dark if is_refuge else m.glass_zun
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            out_faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            out_mats.append(fmat)
    zun.mesh(out_verts, out_faces, out_mats, smooth=False)

    # 48 continuous champagne-silver vertical fin mullions + wave-crested top rim beam
    for j in range(n_seg):
        is_corner = (j % 6) in (0, 5)
        fw, fd = (0.54, 0.62) if is_corner else (0.26, 0.34)
        for ti in range(0, n_tiers, 2):
            ti2 = min(n_tiers, ti + 2)
            p0, p1 = outer_rings[ti][j], outer_rings[ti2][j]
            zun.beam((p0[0] * 1.006, p0[1] * 1.006, p0[2]), (p1[0] * 1.006, p1[1] * 1.006, p1[2]), fw, fd, m.fin_champagne)
        zun.beam(outer_rings[-1][j], outer_rings[-1][(j + 1) % n_seg], 1.35, 1.65, m.fin_champagne)

    # 1C. SIGNATURE `Z = 0 .. 36.0 m` OUTWARD-FLARING DOUBLE-CURVED WOVEN SKIRT & 4 PARABOLIC WAVE ARCHES (`GM-05-F/R` 1:1!)
    n_sk_seg = 64
    n_sk_tiers = 14
    sk_rings: List[List[Tuple[float, float, float]]] = []
    # Build parameterized rings from `u_v = 0.0` (parabolic arch lower lip!) up to `u_v = 1.0` (`Z = 36.0 m` seamless join!)
    base_2d_64 = _superellipse_ring(1.0, 0.97, n_sk_seg, power=5.2)
    for ti in range(n_sk_tiers + 1):
        fv = ti / n_sk_tiers
        ring_pts: List[Tuple[float, float, float]] = []
        for ux, uy in base_2d_64:
            # Nominal Z at corner vs lifted Z over cardinal parabolic wave arches
            hw_top = body_hw_at(z_skirt_top)
            z_lip = arch_cut_z(ux * hw_top, uy * hw_top)
            z_here = z_lip + fv * (z_skirt_top - z_lip)
            hw_here = body_hw_at(z_here) + skirt_flare_at(z_here)
            ring_pts.append((ux * hw_here, uy * hw_here, z_here))
        sk_rings.append(ring_pts)

    sk_verts = [pt for r in sk_rings for pt in r]
    sk_faces, sk_mats = [], []
    # Inner dark/blind backing behind the flared skirt (`Z >= 16m`) so skirt glass has rich daytime depth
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

    # Curved vertical ribs + intersecting woven diamond diagrid ribs across the flared skirt + sweeping parabolic arch fascia!
    for j in range(n_sk_seg):
        jn = (j + 1) % n_sk_seg
        # Thick sculpted champagne-silver parabolic wave arch soffit rim beam (`ti = 0` lower lip!)
        zun.beam(sk_rings[0][j], sk_rings[0][jn], 0.95, 1.15, m.fin_champagne)
        for ti in range(n_sk_tiers):
            p00 = sk_rings[ti][j]
            p10 = sk_rings[ti + 1][j]
            p11 = sk_rings[ti + 1][jn]
            p01 = sk_rings[ti][jn]
            # Vertical curved rib
            zun.beam((p00[0] * 1.005, p00[1] * 1.005, p00[2]), (p10[0] * 1.005, p10[1] * 1.005, p10[2]), 0.30, 0.42, m.fin_champagne)
            # Woven diamond diagonal ribs every 2nd cell (`中国尊编织裙摆` signature!)
            if (ti + j) % 2 == 0:
                zun.beam((p00[0] * 1.006, p00[1] * 1.006, p00[2]), (p11[0] * 1.006, p11[1] * 1.006, p11[2]), 0.24, 0.32, m.fin_champagne)
                zun.beam((p01[0] * 1.006, p01[1] * 1.006, p01[2]), (p10[0] * 1.006, p10[1] * 1.006, p10[2]), 0.24, 0.32, m.fin_champagne)

    # 1D. Recessed Clear-Glass Grand Lobby (`Z = 0.24 .. 17.5 m`), Warm Coffered Ceiling, Columns & `1号门 / 2号门` Plaques!
    lobby_ring_out = _superellipse_ring(37.6, 36.5, 32, power=5.0)
    lobby_ring_core = _superellipse_ring(28.0, 27.0, 24, power=4.8)
    zun.prism(lobby_ring_core, 0.24, 36.5, m.lobby_wall, cap_top=True)
    zun.prism(_superellipse_ring(37.2, 36.1, 32, power=5.0), 15.6, 16.4, m.lobby_warm, cap_top=True)
    zun.prism(lobby_ring_out, 0.24, 17.2, m.glass_clear, cap_top=False)
    for lx_col in (-14.0, -5.0, 5.0, 14.0):
        for sgn_ly in (-1.0, 1.0):
            zun.cylinder((lx_col, sgn_ly * 33.8, 0.24), (lx_col, sgn_ly * 33.8, 16.0), 0.72, m.stone_cctv, segments=14)
            zun.beam((lx_col, sgn_ly * 37.65, 0.24), (lx_col, sgn_ly * 37.65, 16.8), 0.24, 0.36, m.steel_dark)

    # North Forecourt (`Y = +37.5 .. +56.0`, facing Guanghua Rd `GM-05-F` & `GM-05-R`!):
    # Blue `1号门` (west) & `2号门` (east) entrance totems + dark granite `中信大厦 CITIC TOWER` monument sign
    for gate_x, gate_lbl in ((-9.5, "1号门"), (11.5, "2号门")):
        gt = zun.child((gate_x, 42.5, 0.24), math.pi)  # local -Y faces North (+Y toward Guanghua Rd!)
        gt.box((0.0, 0.0, 1.45), (2.35, 0.32, 2.90), m.sign_blue_citic)
        gt.text_3d("中信大厦", (0.0, -0.18, 2.25), 0.28, m.sign_white, max_width=2.0, depth=0.03)
        gt.text_3d(gate_lbl, (0.0, -0.18, 1.55), 0.42, m.sign_white, max_width=2.0, depth=0.04)
        # Revolving glass entry vestibule behind totem
        zun.cylinder((gate_x, 37.4, 0.24), (gate_x, 37.4, 3.85), 2.35, m.glass_clear, segments=18)
        zun.cylinder((gate_x, 37.4, 3.85), (gate_x, 37.4, 4.10), 2.45, m.fin_champagne, segments=18)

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
            scope.beam(a00, a11, 0.48, 0.36, steel_mat)
            scope.beam(a10, a01, 0.48, 0.36, steel_mat)
            if iv % 2 == 0:
                scope.beam(a00, a10, 0.24, 0.22, steel_mat)
            if du0 <= uc <= du1 and dv0 <= vc <= dv1:
                m_bot = offset_pt(bilerp((iu + 0.5) / nu, iv / nv), 0.14)
                m_top = offset_pt(bilerp((iu + 0.5) / nu, (iv + 1) / nv), 0.14)
                m_lft = offset_pt(bilerp(iu / nu, (iv + 0.5) / nv), 0.14)
                m_rgt = offset_pt(bilerp((iu + 1) / nu, (iv + 0.5) / nv), 0.14)
                scope.beam(m_bot, m_rgt, 0.32, 0.26, steel_mat)
                scope.beam(m_rgt, m_top, 0.32, 0.26, steel_mat)
                scope.beam(m_top, m_lft, 0.32, 0.26, steel_mat)
                scope.beam(m_lft, m_bot, 0.32, 0.26, steel_mat)

    scope.mesh(verts, faces, glass_mat, smooth=False)
    if with_blinds:
        scope.mesh(in_verts, faces, b_mats, smooth=False)
    for e0, e1 in ((p00, p10), (p10, p11), (p11, p01), (p01, p00)):
        scope.beam(offset_pt(e0, 0.16), offset_pt(e1, 0.16), 0.75, 0.68, steel_mat)


def build_cctv_and_tvcc(ir: Any, m: SimpleNamespace) -> None:
    """CCTV Headquarters (`234m`, `GM-04-F/R`) + South Stone Podium + 6 White Satellite Dishes + `光华路1号院` + TVCC (`159m`)."""
    cctv = ir.batch("地标_中央广播电视总台总部大楼_234m")
    rng = Random(234007)

    # Tower 1 (NW Leg) & Tower 2 (SE Leg)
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

    # Monumental L-shaped Overhanging Cantilever (`Z = 162 .. 237.5 m`)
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

    # Signature circular glass observation oculi on SW cantilever soffit (`GM-04-F.png`!)
    for ox, oy in ((64.0, 304.0), (76.0, 305.0), (65.0, 317.0), (88.0, 307.0), (66.0, 330.0)):
        cctv.cylinder((ox, oy, 161.55), (ox, oy, 162.05), 2.45, m.diagrid_steel, segments=20)
        cctv.cylinder((ox, oy, 161.50), (ox, oy, 161.85), 2.05, m.glass_clear, segments=20)

    # Rooftop circular helipad
    hx, hy, hz = 86.0, 334.0, 241.2
    for ang in np.linspace(0, math.tau, 8, endpoint=False):
        cctv.beam((hx + math.cos(ang) * 7.5, hy + math.sin(ang) * 7.5, 235.0), (hx + math.cos(ang) * 11.0, hy + math.sin(ang) * 11.0, hz - 0.3), 0.45, 0.45, m.diagrid_steel)
    cctv.cylinder((hx, hy, hz - 0.45), (hx, hy, hz), 13.8, m.helipad_deck, segments=28)

    # Base diagrid podium loop (`Z = 0..46.5 m`) + SW diagrid podium link (`GM-04-F` left!)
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

    # SOUTH FRONTAGE (`GM-04-F.png` & `GM-04-R.png` 1:1!):
    # 1) Horizontal Light-Grey Stone Stepped Broadcast Podium (`X = [32..148], Y = [232..282], Z = 0..17.2 m`) + 6 White Parabolic Satellite Dishes!
    cctv.box((90.0, 257.0, 8.6), (116.0, 50.0, 17.2), m.stone_cctv)
    cctv.box((90.0, 231.8, 16.4), (117.2, 0.8, 1.6), m.stone_dark)
    for wz_s in (4.5, 9.8, 13.8):
        cctv.box((90.0, 231.9, wz_s), (98.0, 0.4, 1.8), m.glass_dark)
    # 6 White Parabolic Broadcast Satellite Dishes (`卫星锅`) along roof at `Z = 17.2 m` (`GM-04-F.png` left!)
    for dx_sat in (44.0, 56.0, 68.0, 82.0, 112.0, 124.0):
        cctv.cylinder((dx_sat, 254.0, 17.2), (dx_sat, 254.0, 19.3), 0.35, m.fin_silver, segments=10)
        # Tilted parabolic dish facing SSE sky
        cctv.cylinder((dx_sat, 253.6, 19.5), (dx_sat + 0.3, 252.8, 20.6), 2.15, m.white_soho, segments=18, r2=0.45)

    # 2) Two-Tier Perimeter Wall along Guanghua Rd North Sidewalk (`Y = 203.0`, `GM-04-F` mural wall + `GM-04-R` stone wall & `光华路1号院` + 31m Telecom Mast!)
    # West cultural white mural wall (`X = [12..118], Y = 202.5, Z = 0.15..2.95 m`)
    cctv.box((65.0, 202.5, 1.55), (106.0, 0.45, 2.85), m.white_soho)
    cctv.box((65.0, 202.5, 3.04), (106.8, 0.62, 0.18), m.stone_dark)
    for mx_p in np.arange(18.0, 114.0, 7.2):
        cctv.box((float(mx_p), 202.24, 1.55), (5.2, 0.06, 1.68), m.yintai_red_solid)
        cctv.box((float(mx_p), 202.20, 1.55), (4.85, 0.06, 1.38), m.white_soho)
    # South gatehouse + curved brushed-silver `光华路1号院` entrance monolith (`X = 122..188`) + east stepped dark-grey stone retaining terrace (`X = 165..258`)
    cctv.box((124.5, 204.2, 1.65), (5.8, 3.6, 3.1), m.stone_cctv)
    cctv.box((206.0, 212.0, 3.4), (96.0, 16.0, 6.8), m.stone_cctv)
    cctv.box((206.0, 203.6, 1.25), (96.0, 0.6, 2.5), m.stone_dark)
    gate_wall = cctv.child((162.0, 203.1, 0.15), 0.0)
    gate_wall.box((0.0, 0.0, 1.65), (18.5, 0.55, 3.30), m.fin_silver)
    gate_wall.text_3d("中央广播电视总台  光华路1号院", (0.0, -0.32, 1.75), 0.48, m.steel_dark, max_width=16.5, depth=0.04)

    # 31m Galvanized 3-Sector Cellular Telecom Mast at `(148.5, 203.8)` (`GM-04-R.png` center right!)
    cctv.cylinder((148.5, 203.8, 0.15), (148.5, 203.8, 29.5), 0.48, m.fin_silver, segments=14, r2=0.28)
    for z_ant in (24.5, 28.2):
        cctv.cylinder((148.5, 203.8, z_ant - 0.15), (148.5, 203.8, z_ant + 0.15), 1.35, m.steel_dark, segments=12)
        for a_sec in (0.0, 2.094, 4.188):
            cctv.box((148.5 + math.cos(a_sec) * 1.15, 203.8 + math.sin(a_sec) * 1.15, z_ant), (0.36, 0.24, 2.35), m.white_soho)

    # TVCC (`159m` North Annex at `(86.0, 586.0)`)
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

    # Recessed daytime blind interior box (`recess + 0.18 m` inside!) so punched windows reveal multi-tone blinds!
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
    """CWTC 3A (330m), 3B (296m), Phase 1/2 (155m), Hotel & China World Mall East Hermès (`GM-01-F/R`, `SV05/06`)."""
    cw = ir.batch("地标_国贸三期双塔与爱马仕东裙房_CWTC")
    rng = Random(330296)

    # Tower 3A (`330.0 m` at `(-353.0, 52.8)`) with bamboo-node silver vertical sun-fins & open spire cage
    t3a = _build_curtain_tower_with_blinds(
        cw, -353.0, 52.8, 55.0, 55.0, 314.0,
        m.glass_cwtc, m.fin_silver, m.louver_dark, m.crown_gold, m.blinds, rng,
        taper=0.26, power=4.6, n_seg=32, fin_step=1,
    )
    top_3a = _superellipse_ring(20.2, 20.2, 32, power=4.6)
    for j, (px, py) in enumerate(top_3a):
        t3a.beam((px * 1.01, py * 1.01, 312.0), (px * 0.96, py * 0.96, 330.0 if j % 2 == 0 else 326.5), 0.42, 0.62, m.fin_silver)

    # Tower 3B (`296.0 m` at `(-164.2, 113.1)`) with faceted V-chevron diamond crown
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

    # North China World Mall Luxury Podium (`X = [-388..-138], Y = [-145..+145], H = 26.5 m`)
    _build_punched_grid_block(
        cw, -263.0, 0.0, 250.0, 290.0, 0.0, 26.5,
        n_bays_x=26, n_bays_y=30, floor_h=6.6, pier_ratio=0.24, spandrel_ratio=0.28,
        wall_mat=m.stone_warm, glass_mat=m.glass_cwtc, blinds=m.blinds, rng=rng,
    )
    east_sign = cw.child((-137.4, 18.0, 22.8), math.pi * 0.5)
    east_sign.text_3d("国贸商城  CHINA WORLD MALL", (0.0, 0.0, 0.0), 2.3, m.sign_gold, max_width=38.0, depth=0.22)

    # SOUTH-EAST CHINA WORLD MALL & HERMÈS 2-STORY FLAGSHIP (`GM-01-F.png` & `GM-01-R.png` 1:1!)
    # Exact frontage along `X = -159.5` facing East 3rd Ring West Service Rd (`X_cam = -144.0`)!
    # 1) South warm-beige dry-hung stone podium wing (`X = [-226..-160], Y = [-346..-282], H = 21.5 m`, south of Subway E1!)
    cw.box((-193.0, -314.0, 10.75), (66.0, 64.0, 21.5), m.stone_warm)
    for z_jt in (5.4, 10.8, 16.2, 21.3):
        cw.box((-193.0, -314.0, z_jt), (66.6, 64.6, 0.36), m.stone_sand_trim)
    for sy_w in np.arange(-338.0, -288.0, 11.5):
        cw.box((-159.8, float(sy_w), 3.4), (0.35, 6.2, 5.2), m.glass_clear)
        cw.box((-161.4, float(sy_w), 3.4), (2.8, 6.0, 5.0), m.lobby_warm)

    # 2) North Hermès (`爱马仕`) 2-Story (`Z = 0.15 .. 11.6 m`) Pale Cyan-Grey Fine-Vertical-Mullion Curtain Wall (`Y = [-282 .. -182]`)!
    # Spans right down to `Y = -282` so `GM-01-R` (`Y = -252.8` looking SSW `205°`) sees the full Hermès 2F fluted glass curtain wall on the right!
    hm_y0, hm_y1 = -282.0, -182.0
    hm_yc, hm_len = 0.5 * (hm_y0 + hm_y1), hm_y1 - hm_y0
    # Upper warm-beige & dark-stone setback above Hermès (`Z = 11.6 .. 23.0 m`)
    cw.box((-195.0, hm_yc, 17.3), (64.0, hm_len, 11.4), m.stone_warm)
    cw.box((-162.8, hm_yc, 17.3), (0.5, hm_len - 2.0, 10.8), m.stone_dark)
    # 3.6m-deep luxury boutique interior (rich dark-taupe & warm display niches so cyan-grey glass reads deep & reflective!)
    cw.box((-161.6, hm_yc, 5.8), (3.6, hm_len - 1.2, 11.1), m.stone_dark)
    for ny_disp in np.arange(hm_y0 + 6.0, hm_y1 - 4.0, 10.0):
        cw.box((-160.5, float(ny_disp), 2.8), (1.2, 4.4, 3.6), m.lobby_warm)
    cw.box((-160.8, hm_yc, 10.8), (2.6, hm_len - 2.0, 0.30), m.lobby_warm)
    # 2-story pale cyan-grey fluted glass curtain wall at `X = -159.2` (`glass_cwtc` reflective cyan-green tint!) + fine 0.82m-pitch vertical mullions!
    cw.box((-159.2, hm_yc, 5.85), (0.14, hm_len, 11.4), m.glass_cwtc)
    cw.box((-159.05, hm_yc, 11.55), (0.48, hm_len + 0.4, 0.44), m.steel_dark)
    cw.box((-159.05, hm_yc, 4.85), (0.38, hm_len + 0.2, 0.26), m.steel_dark)
    for my in np.arange(hm_y0 + 0.5, hm_y1 - 0.2, 0.82):
        cw.box((-159.04, float(my), 5.85), (0.16, 0.09, 11.3), m.steel_dark if int(round(my * 2)) % 4 == 0 else m.fin_champagne)
    # Bronze `HERMÈS` brand lettering at both `-264` (`GM-01-R` right foreground!) and `-236`
    for hy_s in (-264.5, -236.0):
        cw.child((-158.88, hy_s, 4.85), math.pi * 0.5).text_3d("HERMES", (0.0, 0.0, 0.0), 0.54, m.gold_brass, max_width=5.6, depth=0.05)

    # 3) CWTC Tower B Drop-Off Steel I-Beam Glass Canopy (`SV06`) & 4 Golden Diamond-Lattice Plaza Obelisks (`SV05` & `GM-01-F`)
    cw_can = cw.child((-136.5, 42.0, 0.15), math.pi * 0.5)
    cw_can.box((0.0, -3.8, 5.45), (26.0, 7.6, 0.28), m.steel_dark)
    cw_can.box((0.0, -3.8, 5.62), (25.4, 7.2, 0.06), m.glass_clear)
    for ob_y in (-174.0, -146.0, -96.0, -68.0):
        cw.box((-149.5, ob_y, 0.45), (1.35, 1.35, 0.72), m.stone_dark)
        cw.box((-149.5, ob_y, 4.50), (1.02, 1.02, 7.40), m.obelisk_gold)
        for hz in np.linspace(1.1, 7.9, 8):
            cw.box((-149.5, ob_y, float(hz)), (1.10, 1.10, 0.08), m.gold_brass)

    # Classic bronze CWTC Phase 1 & 2 Office Towers (`155m`) + China World Hotel (`68m`)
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
# 4. BEIJING YINTAI CENTRE `in01` (`250m + 2x186m`) — REAL STONE PYLONS & HUAWEI ARCH
# ============================================================================

def _build_perforated_stone_pylon(scope: Any, cx: float, cy: float, w: float, h: float, stone_mat: int, glow_mat: int) -> None:
    """Builds Yintai's signature freestanding perforated square-grid stone lantern pylon (`石材镂空方格灯柱塔`, `GM-08-F/R`!)."""
    py = scope.child((cx, cy, 0.15), 0.0)
    # 4 corner piers + 2 intermediate piers per face -> 3x3 open square lattice grid!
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
    # Subtle warm stone/lantern core inside upper half
    py.box((0.0, 0.0, h * 0.62), (w * 0.46, w * 0.46, h * 0.58), glow_mat)


def build_yintai_centre(ir: Any, m: SimpleNamespace) -> None:
    """Beijing Yintai Centre (`250m + 2x186m`, `GM-08-F/R` 1:1 — warm stone grid, 2 open-lattice stone pylons, YINTAI.COM, HUAWEI curved roof!)."""
    yt = ir.batch("地标_北京银泰中心三塔与石材镂空灯塔_Yintai")
    rng = Random(250186)

    # Authentic Warm Grey-Brown Square-Grid Stone Podium (`X = [-394..-194], Y = [-554..-449], H = 23.0 m`)
    _build_punched_grid_block(
        yt, -294.0, -501.5, 200.0, 105.0, 0.0, 23.0,
        n_bays_x=24, n_bays_y=12, floor_h=5.75, pier_ratio=0.28, spandrel_ratio=0.30,
        wall_mat=m.stone_yintai, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, recess=0.36,
    )

    # Center 250m Tower (`(-295.4, -479.2)`) with Chinese Red Palace-Lantern Stone-Lattice Crown (`Z = 212..250 m`)
    c_tw = _build_punched_grid_block(
        yt, -295.4, -479.2, 39.2, 39.2, 23.0, 212.0,
        n_bays_x=10, n_bays_y=10, floor_h=4.15, pier_ratio=0.28, spandrel_ratio=0.30,
        wall_mat=m.stone_yintai, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, recess=0.40,
    )
    c_tw.box((0.0, 0.0, 230.5), (34.0, 34.0, 35.0), m.lantern_red)
    hw_c = 19.6
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            c_tw.box((sx * hw_c, sy * hw_c, 231.0), (2.4, 2.4, 38.0), m.stone_yintai)
    for sub in (-9.8, 0.0, 9.8):
        c_tw.box((sub, 0.0, 231.0), (1.2, 39.5, 38.0), m.stone_yintai)
        c_tw.box((0.0, sub, 231.0), (39.5, 1.2, 38.0), m.stone_yintai)
    for zl in (213.0, 222.5, 232.0, 241.5, 249.5):
        c_tw.box((0.0, 0.0, zl), (39.8, 39.8, 1.5), m.stone_yintai)

    # West (`YINTAI`) & East (`PICC`) 186m Wing Towers (`GM-08-F.png`!)
    for wx, wy, w_sign in ((-372.9, -534.5, "YINTAI"), (-212.1, -534.2, "PICC")):
        w_tw = _build_punched_grid_block(
            yt, wx, wy, 41.8, 41.6, 23.0, 179.5,
            n_bays_x=10, n_bays_y=10, floor_h=4.12, pier_ratio=0.28, spandrel_ratio=0.30,
            wall_mat=m.stone_yintai, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, recess=0.40,
        )
        w_tw.box((0.0, 0.0, 182.8), (42.2, 42.0, 6.6), m.stone_yintai)
        for syaw, off in ((math.pi, (0.0, 21.3)), (math.pi * 0.5, (21.3, 0.0)), (0.0, (0.0, -21.3))):
            w_tw.child((*off, 176.5), syaw).text_3d(w_sign, (0.0, 0.0, 0.0), 3.5, m.sign_red, max_width=28.0, depth=0.26)

    # NORTH FORECOURT (`Y = -449 .. -432`, `GM-08-F.png` & `GM-08-R.png` 1:1!):
    # 1) Curved Barrel-Vault `HUAWEI` West Flagship Wing (`X = [-350..-306], Y = [-452..-442], Z = 0..19.2 m`, `GM-08-R` right!)
    hw_wing = yt.child((-328.0, -447.0, 0.15), math.pi)  # local -Y faces North (+Y = Jianguomenwai Ave!)
    hw_wing.box((0.0, 0.0, 6.8), (42.0, 11.0, 13.6), m.glass_dark)
    hw_wing.box((0.0, 1.2, 6.5), (39.0, 8.0, 12.6), m.lobby_wall)
    # Barrel-arch stone roof vault (`Z = 13.6 .. 19.2 m`)
    n_va = 16
    for ai in range(n_va):
        t0, t1 = math.pi * ai / n_va, math.pi * (ai + 1) / n_va
        x0_a, z0_a = -21.5 * math.cos(t0), 13.4 + 5.8 * math.sin(t0)
        x1_a, z1_a = -21.5 * math.cos(t1), 13.4 + 5.8 * math.sin(t1)
        hw_wing.beam((x0_a, 0.0, z0_a), (x1_a, 0.0, z1_a), 11.4, 1.15, m.stone_yintai)
    hw_wing.text_3d("HUAWEI", (0.0, -5.65, 6.8), 1.45, m.sign_white, max_width=16.0, depth=0.14)

    # 2) TWO Freestanding Perforated Stone Open-Lattice Square Lantern Pylons (`GM-08-F` center-left & `GM-08-R` center!)
    _build_perforated_stone_pylon(yt, -206.5, -440.5, 4.9, 21.6, m.stone_yintai, m.crown_gold)
    _build_perforated_stone_pylon(yt, -252.0, -441.5, 4.3, 16.8, m.stone_yintai, m.crown_gold)

    # 3) Giant 3D Bright-Red `YINTAI.COM` Lawn Letters (`GM-08-F.png` foreground!)
    yt_lawn = yt.child((-197.8, -436.6, 0.15), math.radians(156.0))
    yt_lawn.box((0.0, 0.0, 0.24), (11.5, 2.6, 0.48), m.stone_dark)
    yt_lawn.text_3d("YINTAI.COM", (0.0, -0.45, 1.25), 1.55, m.yintai_red_solid, max_width=10.6, depth=0.45)


# ============================================================================
# 5. JIANWAI SOHO ALL 19 REAL WHITE TOWERS + BLDG 12 PODIUM + REIGNWOOD ROSE ARCH
# ============================================================================

def build_jianwai_soho_and_reignwood(ir: Any, m: SimpleNamespace, hero_buildings: Sequence[Dict[str, Any]]) -> int:
    """Builds all real OSM Jianwai SOHO East & West white narrow-frame towers + `12号楼` 3F podium (`GM-09-F/R`) + Reignwood Center."""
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
            # Reignwood Center (`华彬中心`, `(-912.9, -652.7)`): 92m copper-rose reflective glass twin-wing portal arch (`GM-09-R`!)
            rw = sh.child((cx, cy, 0.0), yaw)
            if w < d:
                w, d = d, w
                rw = sh.child((cx, cy, 0.0), yaw + math.pi * 0.5)
            # Left & Right rose-glass towers + top connecting skybridge arch (`Z = 68..92 m`)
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
            _build_punched_grid_block(
                sh, cx, cy, w, d, 0.15, h,
                n_bays_x=nx_b, n_bays_y=ny_b, floor_h=4.0, pier_ratio=0.19, spandrel_ratio=0.20,
                wall_mat=m.white_soho, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, yaw=yaw, recess=0.28,
            )
            built += 1
            continue

        # Jianwai SOHO Tower (`1..18号楼 + A/B座`): narrow pure-white square grid (`18%` pier/spandrel) + 1F open white parapet crown!
        z_start = 12.4 if hk == "jianwai_soho_bldg12" else 0.15
        nx_b = max(5, int(round(w / 4.3)))
        ny_b = max(5, int(round(d / 4.3)))
        tw = _build_punched_grid_block(
            sh, cx, cy, w, d, z_start, h,
            n_bays_x=nx_b, n_bays_y=ny_b, floor_h=3.35, pier_ratio=0.18, spandrel_ratio=0.19,
            wall_mat=m.white_soho, glass_mat=m.glass_dark, blinds=m.blinds, rng=rng, yaw=yaw, recess=0.32,
        )
        # Signature 1-story open white aluminum rooftop frame crown (`GM-09-F.png` & `GM-09-R.png`!)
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

        # SPECIAL HERO PODIUM FOR `建外SOHO西区-12号楼` (`GM-09-F.png` right & `GM-09-R.png` left 1:1!)
        # Located at `X = [-655.1..-618.0], Y = [-668.2..-630.9]`, fronting Jingheng St (`Y ≈ -619`) & Henghui Rd (`X ≈ -595`)!
        if hk == "jianwai_soho_bldg12":
            pod = sh.child((cx + 5.5, cy + 2.2, 0.15), yaw)
            pw_p, pd_p, ph_p = w + 13.0, d + 6.5, 12.25
            # Warm interior + 2F/3F white horizontal louver backing + dark-charcoal mullion glass envelope!
            pod.box((0.0, 0.0, ph_p * 0.5), (pw_p - 1.2, pd_p - 1.2, ph_p - 0.3), m.lobby_wall)
            pod.box((0.0, 0.0, 2.2), (pw_p - 1.0, pd_p - 1.0, 3.9), m.lobby_warm)
            pod.box((0.0, 0.0, ph_p * 0.5), (pw_p, pd_p, ph_p), m.glass_clear)
            pod.box((0.0, 0.0, ph_p), (pw_p + 0.3, pd_p + 0.3, 0.38), m.steel_dark)
            pod.box((0.0, 0.0, 4.15), (pw_p + 0.25, pd_p + 0.25, 0.32), m.steel_dark)
            pod.box((0.0, 0.0, 8.20), (pw_p + 0.25, pd_p + 0.25, 0.28), m.steel_dark)
            # Fine dark vertical mullions + 2F/3F white horizontal louver slats + 1F shopfronts (`水木锦堂` / `12` / `玛` banner!)
            for sgn_f in (-1.0, 1.0):
                for mx in np.linspace(-pw_p * 0.5, pw_p * 0.5, 13):
                    pod.box((float(mx), sgn_f * pd_p * 0.5, ph_p * 0.5), (0.14, 0.18, ph_p), m.steel_dark)
                for zl_s in np.arange(4.6, 11.8, 0.55):
                    pod.box((0.0, sgn_f * (pd_p * 0.5 - 0.18), float(zl_s)), (pw_p - 0.6, 0.08, 0.16), m.white_soho)
            for sgn_f in (-1.0, 1.0):
                for my in np.linspace(-pd_p * 0.5, pd_p * 0.5, 11):
                    pod.box((sgn_f * pw_p * 0.5, float(my), ph_p * 0.5), (0.18, 0.14, ph_p), m.steel_dark)
            # North facade facing Jingheng St (`GM-09-F` right & `GM-09-R` left!): `12` sign, `玛` blue/gold 2F banner, `水木锦堂` fascia & red lanterns!
            n_fc = sh.child((-631.0, -625.8, 0.15), math.pi)  # local -Y faces North (+Y = Jingheng St!)
            n_fc.box((-4.5, -0.15, 6.2), (3.4, 0.14, 3.6), m.sign_blue_citic)
            n_fc.text_3d("玛", (-4.5, -0.24, 6.3), 1.9, m.sign_gold, max_width=2.8, depth=0.06)
            n_fc.box((-9.8, -0.15, 3.55), (4.6, 0.18, 0.85), m.steel_dark)
            n_fc.text_3d("水木锦堂", (-9.8, -0.26, 3.55), 0.42, m.sign_gold, max_width=4.0, depth=0.04)
            n_fc.text_3d("12", (3.2, -0.26, 3.65), 0.72, m.white_soho, max_width=2.2, depth=0.05)
            for lx_lan in (-11.2, -8.4, 1.2, 5.2, 9.2):
                n_fc.cylinder((lx_lan, -0.45, 3.05), (lx_lan, -0.45, 3.35), 0.22, m.yintai_red_solid, segments=12)
            # Low white picket perimeter railings (`Z = 0..0.68 m`) framing the sunken green court along Jingheng St (`GM-09-F`!)
            for rx_p in np.arange(-656.0, -603.0, 2.2):
                if not (-636.0 <= rx_p <= -629.5):
                    sh.box((float(rx_p) + 1.0, -621.8, 0.72), (2.15, 0.05, 0.05), m.white_soho)
                    sh.box((float(rx_p) + 1.0, -621.8, 0.26), (2.15, 0.05, 0.05), m.white_soho)
                    for sub_x in np.linspace(rx_p, rx_p + 2.0, 6):
                        sh.cylinder((float(sub_x), -621.8, 0.15), (float(sub_x), -621.8, 0.76), 0.025, m.white_soho, segments=6)

        built += 1
    return built


# ============================================================================
# 6. CBD HIGH-RISE RING + ZHONGFU CYLINDRICAL DOME + CP PODIUM + BRTV 239m
# ============================================================================

def build_cbd_ring_and_brtv(ir: Any, m: SimpleNamespace) -> None:
    """Builds Samsung, Sunshine, CP Twins + 4F white-fin podium, Taikang, China Life, Zhongfu cylindrical tower, Kerry Twins, FFC, SK, and BRTV 239m."""
    rb = ir.batch("地标_国贸核心超高层环与中服北电_CBDRing")
    rng = Random(260238)

    # 1) Core Curtain-Wall Skyscrapers with Daytime Blinds
    towers = [
        # (cx, cy, w, d, h, glass_m, fin_m, taper, power, horiz_every, spire_h)
        (167.7, 38.1, 66.0, 50.0, 260.0, m.glass_cwtc, m.fin_silver, 0.03, 6.2, 4, 0.0),      # 三星大厦 260m (crisp grid!)
        (165.0, 120.9, 54.0, 56.0, 228.0, m.glass_zun, m.fin_silver, 0.05, 2.6, 3, 0.0),      # 阳光金融中心 228m (cylindrical/oval silver!)
        (460.2, 120.7, 47.4, 48.2, 238.0, m.glass_cwtc, m.fin_silver, 0.07, 5.2, 0, 0.0),     # 正大中心北塔 238m
        (459.2, 38.0, 48.0, 48.0, 238.0, m.glass_cwtc, m.fin_silver, 0.07, 5.2, 0, 0.0),      # 正大中心南塔 238m
        (443.1, -62.9, 51.0, 56.0, 216.0, m.glass_dark, m.gold_brass, 0.04, 5.6, 5, 0.0),     # 泰康集团大厦 216m (`GM-07-F` right!)
        (543.6, -76.3, 38.0, 64.0, 190.0, m.glass_zun, m.fin_white, 0.02, 3.6, 2, 0.0),       # 中国人寿金融中心 190m (horizontal white bands & rounded crown!)
        (-188.1, 658.7, 42.0, 64.0, 265.0, m.glass_zun, m.fin_silver, 0.05, 5.2, 0, 0.0),     # 财富金融中心 FFC 265m
        (-495.5, -481.4, 84.0, 44.0, 133.0, m.glass_dark, m.fin_silver, 0.0, 6.5, 4, 0.0),    # SK大厦 133m
        (-195.0, 224.4, 48.0, 34.0, 132.0, m.glass_cwtc, m.fin_silver, 0.04, 5.0, 3, 24.0),   # 北京嘉里中心南塔 (`GM-03-F` left!)
        (-191.9, 268.7, 48.0, 34.0, 132.0, m.glass_cwtc, m.fin_silver, 0.04, 5.0, 3, 24.0),   # 北京嘉里中心北塔 (`GM-03-F` left!)
    ]
    for cx, cy, w, d, h, gm, fm, tap, pwr, hev, sph in towers:
        _build_curtain_tower_with_blinds(rb, cx, cy, w, d, h, gm, fm, m.louver_dark, m.crown_gold, m.blinds, rng, taper=tap, power=pwr, fin_step=1, horiz_band_every=hev, spire_h=sph)

    # Kerry Mall Podium (`w156297782`, `(-265.0, 245.0)`, `GM-03-F` left foreground!)
    _build_punched_grid_block(
        rb, -265.0, 245.0, 128.0, 82.0, 0.0, 24.5,
        n_bays_x=16, n_bays_y=10, floor_h=6.1, pier_ratio=0.22, spandrel_ratio=0.26,
        wall_mat=m.stone_cctv, glass_mat=m.glass_cwtc, blinds=m.blinds, rng=rng,
    )

    # CP Center (`正大中心`) 4-Story Crisp White Vertical-Fin Retail Podium along Guanghua Rd (`GM-06-F` right!)
    cp_pod = rb.child((460.0, 118.0, 0.15), 0.0)
    cp_pod.box((0.0, 0.0, 9.2), (76.0, 96.0, 18.4), m.glass_cwtc)
    cp_pod.box((0.0, 0.0, 9.0), (73.5, 93.5, 17.6), m.lobby_wall)
    for fx in np.arange(-37.5, 38.0, 1.45):
        cp_pod.box((float(fx), 48.15, 11.2), (0.28, 0.45, 14.2), m.fin_white)
        cp_pod.box((float(fx), -48.15, 11.2), (0.28, 0.45, 14.2), m.fin_white)
    for fy in np.arange(-47.5, 48.0, 1.45):
        cp_pod.box((-38.15, float(fy), 11.2), (0.45, 0.28, 14.2), m.fin_white)
        cp_pod.box((38.15, float(fy), 11.2), (0.45, 0.28, 14.2), m.fin_white)

    # 2) ZHONGFU TOWER (`中服大厦`, `(44.5, -285.6)`, `118.0 m` Oval/Cylindrical Beige-Stone & Curved Blue-Glass Dome Tower — `GM-07-F/R` & `GM-10-R`!)
    zf = rb.child((44.5, -285.6, 0.0), 0.0)
    n_zf = 28
    ring_zf = _superellipse_ring(23.5, 29.5, n_zf, power=2.1)
    zf.prism(_superellipse_ring(21.5, 27.5, n_zf, power=2.1), 0.2, 104.0, m.blinds[0], cap_top=True)
    zf.prism(ring_zf, 0.0, 104.5, m.glass_zun, cap_top=True)
    # Beige stone vertical piers + horizontal spandrel rings + classical circular colonnade dome (`Z = 104.5 .. 118.5 m`)!
    for j, (px, py) in enumerate(ring_zf):
        if j % 2 == 0:
            zf.beam((px * 1.02, py * 1.02, 0.0), (px * 1.02, py * 1.02, 104.5), 1.45, 0.95, m.stone_zhongfu)
    for hz_z in np.arange(4.2, 105.0, 4.2):
        zf.prism(_superellipse_ring(23.85, 29.85, n_zf, power=2.1), float(hz_z) - 0.45, float(hz_z) + 0.45, m.stone_zhongfu, cap_top=False)
    zf.cylinder((0.0, 0.0, 104.5), (0.0, 0.0, 111.5), 16.5, m.stone_zhongfu, segments=24)
    zf.cylinder((0.0, 0.0, 111.5), (0.0, 0.0, 117.8), 13.5, m.stone_zhongfu, segments=24, r2=3.5)

    # 3) BRTV (`北京广播电视台`, `(478.0, -568.0)`, `239.0 m` with Mid-Height X-Braced Sky-Atrium Void — `GM-10-F.png` upper right!)
    br = rb.child((478.0, -568.0, 0.0), 0.0)
    # Lower podium (`0..28m`), lower shaft (`28..112m`), mid-tower open sky-atrium (`112..148m` with E/W structural cores & X-braces!), upper shaft (`148..239m`)!
    br.box((0.0, 0.0, 14.0), (88.0, 68.0, 28.0), m.stone_cctv)
    _build_curtain_tower_with_blinds(br, 0.0, 0.0, 62.0, 44.0, 112.0, m.glass_cwtc, m.fin_silver, m.louver_dark, m.louver_dark, m.blinds, rng, taper=0.0, power=7.0, horiz_band_every=3)
    # Mid-height recessed X-braced sky-void (`Z = 112 .. 148 m`, unmistakable in `GM-10-F.png`!)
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
    # Upper tower (`Z = 148 .. 239 m`)
    up_br = br.child((0.0, 0.0, 148.0), 0.0)
    _build_curtain_tower_with_blinds(up_br, 0.0, 0.0, 60.0, 42.0, 91.0, m.glass_cwtc, m.fin_silver, m.louver_dark, m.crown_gold, m.blinds, rng, taper=0.04, power=7.0, horiz_band_every=3)


# ============================================================================
# 7. FOUR-DIRECTION EXPANDED CBD LANDMARKS (The Place, Parkview Green, Wanda/Gemdale, SKP/Huamao, Jingguang/WFC)
# ============================================================================

def build_four_direction_cbd_landmarks(ir: Any, m: SimpleNamespace) -> None:
    """Builds The Place Sky-Screen, Parkview Green Pyramid, Wanda/Gemdale, Beijing SKP/Huamao, Jingguang 209m & WFC Crystal Twins."""
    ex = ir.batch("扩展地标_世贸天阶_芳草地_万达金地_SKP华贸_京广WFC_ExpandedCBD")
    rng = Random(302026)

    # 7A. THE PLACE (`世贸天阶`, `X = [-1006, -786], Y = 517.0`, `SV09`)
    x_w, x_e, y_mid, hy_scr, z_scr = -1006.0, -786.0, 517.0, 14.0, 24.0
    ex.box(((x_w + x_e) * 0.5, y_mid, z_scr + 1.35), (x_e - x_w + 2.4, hy_scr * 2.0 + 1.8, 2.50), m.steel_dark)
    # Solid 3D multi-band luminous Aurora LED soffit slabs (`-Z` bottom face guaranteed visible in UE `M_AS2_Emissive`!)
    aurora_mats = (m.sky_aurora_blue, m.sky_aurora_cyan, m.sky_aurora_gold, m.sky_aurora_cyan, m.sky_aurora_blue)
    ys_au = np.linspace(y_mid - hy_scr, y_mid + hy_scr, len(aurora_mats) + 1)
    for ai_b, amat in enumerate(aurora_mats):
        ya_s, yb_s = float(ys_au[ai_b]), float(ys_au[ai_b + 1])
        ex.box(((x_w + x_e) * 0.5, 0.5 * (ya_s + yb_s), z_scr - 0.06), (x_e - x_w, (yb_s - ya_s) - 0.15, 0.14), amat)
    for cx_c in np.linspace(x_w + 8.0, x_e - 8.0, 9):
        for sgn_y in (-1.0, 1.0):
            cy_c = y_mid + sgn_y * (hy_scr + 0.65)
            ex.cylinder((cx_c, cy_c, 0.0), (cx_c, cy_c, z_scr + 2.4), 0.58, m.fin_silver, segments=16)
    for wy_c, fyaw in ((555.0, 0.0), (479.0, math.pi)):
        _build_punched_grid_block(ex, (x_w + x_e) * 0.5, wy_c, 216.0, 38.0, 0.15, 23.6, n_bays_x=22, n_bays_y=5, floor_h=5.8, pier_ratio=0.28, spandrel_ratio=0.30, wall_mat=m.stone_sand, glass_mat=m.glass_clear, blinds=m.blinds, rng=rng, yaw=fyaw)

    # 7B. PARKVIEW GREEN (`侨福芳草地`, `(-1180.7, 847.4)`, `88m` Sloped White-Diagrid Glass Pyramid, `SV19`!)
    pg = ex.child((-1180.7, 847.4, 0.0), 0.0)
    # Inner stepped office/hotel towers visible through the environmental glass pyramid envelope!
    _build_punched_grid_block(pg, -22.0, 8.0, 34.0, 42.0, 0.15, 68.0, 8, 9, 4.0, 0.22, 0.24, m.res_terracotta, m.glass_dark, m.blinds, rng)
    _build_punched_grid_block(pg, 22.0, -8.0, 34.0, 42.0, 0.15, 58.0, 8, 9, 4.0, 0.22, 0.24, m.stone_warm, m.glass_dark, m.blinds, rng)
    pg_b = [(-66.0, -56.0, 0.15), (66.0, -56.0, 0.15), (66.0, 56.0, 0.15), (-66.0, 56.0, 0.15)]
    pg_t = [(-18.0, 26.0, 88.0), (18.0, 26.0, 88.0), (18.0, 44.0, 88.0), (-18.0, 44.0, 88.0)]
    for i in range(4):
        inxt = (i + 1) % 4
        _quad_wall_with_diagrid_and_blinds(pg, pg_b[i], pg_b[inxt], pg_t[inxt], pg_t[i], nu=8, nv=8, glass_mat=m.glass_clear, steel_mat=m.fin_white, blinds=m.blinds, rng=rng, with_blinds=False)
    pg.poly3d(pg_t, m.glass_clear)

    # 7C. WANDA PLAZA CBD (`766.0, -281.5`) & GEMDALE TWINS (`1024.0, -270.0`, `168m / 135m`, `SV11`!)
    ex.box((766.0, -281.5, 13.25), (256.0, 57.0, 26.5), m.glass_dark)
    ex.box((766.0, -281.5, 13.0), (253.0, 54.0, 25.6), m.blinds[2])
    for px_f in np.arange(640.0, 893.0, 4.2):
        ex.box((float(px_f), -310.15, 13.25), (1.45, 0.65, 26.5), m.stone_warm)
    ex.child((652.0, -310.55, 14.5), 0.0).poster_quad((0.0, 0.0, 0.0), 22.0, 14.0, m.wanda_led)
    ex.child((738.0, -310.6, 22.8), 0.0).text_3d("万达广场  WANDA PLAZA", (0.0, 0.0, 0.0), 2.6, m.sign_red, max_width=36.0, depth=0.22)
    for tx, th in ((678.0, 116.0), (748.0, 122.0), (852.0, 148.0)):
        _build_punched_grid_block(ex, tx, -278.0, 44.0, 38.0, 26.5, th, 10, 8, 4.0, 0.26, 0.26, m.stone_warm, m.glass_dark, m.blinds, rng)
    ex.box((1024.0, -272.0, 11.5), (138.0, 56.0, 23.0), m.stone_cctv)
    for gx, gh, glbl in ((986.0, 168.0, "金地中心"), (1062.0, 135.0, "GEMDALE")):
        gtw = _build_curtain_tower_with_blinds(ex, gx, -270.0, 45.0, 43.0, gh, m.glass_cwtc, m.stone_cctv, m.louver_dark, m.crown_gold, m.blinds, rng, taper=0.02, power=6.5, fin_step=1)
        gtw.child((0.0, -22.0, gh - 4.5), 0.0).text_3d(glbl, (0.0, 0.0, 0.0), 2.4, m.sign_white, max_width=28.0, depth=0.20)

    # 7D. BEIJING SKP (`(1421.8, -203.9)`) & HUAMAO CENTER 3 TOWERS (`168m / 152m / 138m`, `SV21`!)
    skp = ex.child((1421.8, -203.9, 0.0), 0.0)
    skp.box((0.0, 0.0, 15.5), (142.0, 178.0, 31.0), m.lobby_wall)
    skp.box((0.0, 0.0, 15.6), (143.2, 179.2, 31.2), m.glass_bronze)
    for fx_s in np.arange(-70.0, 71.0, 2.4):
        skp.box((float(fx_s), -89.8, 16.0), (0.55, 0.65, 30.8), m.bronze_skp)
    for fy_s in np.arange(-88.0, 89.0, 2.4):
        skp.box((-71.8, float(fy_s), 16.0), (0.65, 0.55, 30.8), m.bronze_skp)
    skp.child((-72.2, -52.0, 24.5), -math.pi * 0.5).text_3d("SKP", (0.0, 0.0, 0.0), 3.6, m.sign_red, max_width=18.0, depth=0.26)
    skp.child((-32.0, -90.2, 24.5), 0.0).text_3d("BEIJING SKP", (0.0, 0.0, 0.0), 2.6, m.sign_red, max_width=28.0, depth=0.24)
    for hx_h, hy_h, hh_h in ((1451.8, -271.1, 156.0), (1508.0, -273.5, 168.0), (1562.0, -276.1, 146.0)):
        _build_curtain_tower_with_blinds(ex, hx_h, hy_h, 46.0, 52.0, hh_h, m.glass_cwtc, m.fin_silver, m.louver_dark, m.crown_gold, m.blinds, rng, taper=0.05, power=5.8)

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
    # WFC cantilevered white-diagrid triangular crystal glass prow (`SV14`!)
    b_wl, b_wr = (-288.5, 735.0, 0.15), (-261.5, 735.0, 0.15)
    t_wl, t_wr = (-286.5, 735.0, 13.8), (-263.5, 735.0, 13.8)
    prow_t, pb_l, pb_r = (-273.5, 718.2, 11.2), (-281.5, 725.5, 0.15), (-266.5, 725.5, 0.15)
    for p0, p1, p2 in ((t_wl, prow_t, t_wr), (b_wl, pb_l, t_wl), (t_wl, pb_l, prow_t), (b_wr, t_wr, pb_r), (t_wr, prow_t, pb_r), (pb_l, pb_r, prow_t)):
        ex.poly3d([p0, p1, p2], m.glass_clear)
        ex.beam(p0, p1, 0.26, 0.26, m.fin_white)
        ex.beam(p1, p2, 0.26, 0.26, m.fin_white)
        ex.beam(p2, p0, 0.26, 0.26, m.fin_white)

    # 7-story Hujialou terracotta & ochre walk-up (`SV13` right!)
    _build_punched_grid_block(ex, -127.0, 888.0, 54.0, 14.8, 0.0, 21.8, 14, 3, 3.1, 0.32, 0.36, m.res_terracotta, m.glass_dark, m.blinds, rng, yaw=math.pi * 0.5)


def build_all_guomao_landmarks(ir: Any, gfx: Dict[str, str], hero_buildings: Sequence[Dict[str, Any]]) -> Dict[str, int]:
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
