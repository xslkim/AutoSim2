"""
v4.0 Outer Beijing Metropolitan Hubs (`outer_beijing_districts.py` — 36 km² Tiled City Expansion).

Anchored 1:1 to our newly captured Baidu Street-View references (`refs/BJ_CBD/streetview/sv_17..sv_24`)
and surveyed ENU footprints from `beijing_tiled_osm.json`:
  1. Hub North (`三里屯太古里 Taikoo Li Sanlitun`, `三里屯 SOHO`, `长虹桥`, `团结湖公园`, `sv_17` & `sv_18`):
     - adidas black-and-white argyle diamond-checkered overhanging flagship + neon Taikoo Li corner LED screen
     - H&M white-grid dark-glass flagship, Apple Sanlitun stainless-steel glass cube, colorful village piazzas
     - 5 Kengo Kuma curved white-ribbon organic towers of Sanlitun SOHO + black granite `三里屯 SOHO` monument wall
     - Changhong Bridge (`长虹桥`) flyover + Tuanjiehu Park emerald lake & traditional waterside pavilion.
  2. Hub West / NW (`朝阳门 银河 SOHO Galaxy SOHO`, `侨福芳草地 Parkview Green`, `建国门国际大厦走廊`, `sv_19`, `sv_20`, `sv_23`):
     - Zaha Hadid's 4 flowing white parametric canyon domes + 6 curved white skybridges + canyon courtyard shops
     - Parkview Green 88m slanted white-diagrid glass pyramid environmental envelope with glowing internal terraced towers
     - CITIC International Building ("Chocolate Building" 101m brown waffle-grid tower) + Chang'an Ave 9-globe Magnolia streetlamps
     - Chaoyangmen Bridge (`朝阳门桥`) & Jianguomen Bridge (`建国门桥`) on East 2nd Ring Road.
  3. Hub East (`大望桥 · 北京 SKP & 华贸中心 China Central Place`, `sv_21` & `sv_22`):
     - Beijing SKP dark-charcoal & rose-bronze vertical-ribbed luxury department store + angled glass wing + bronze median fence
     - 3 China Central Place (`华贸中心`) 154m-172m silver-blue glass & tan-granite skyscrapers with sloped wedge crowns.
  4. Hub South (`东三环双井桥 · 北京富力广场 Viva R&F Plaza & 乐成中心 SPACE3`, `sv_24` / `sv_host_shuangjing_fuli_plaza.png`):
     - Shuangjing Flyover (`双井桥`) with white under-bridge picket fence + `双井桥北` bus stop
     - R&F Plaza white-grid & louver mall podium (`Viva 北京富力广场`, `McDonald's M`, `MI 小米`) + 152m Twin Towers
     - Landgent Center (`乐成中心`) twin sapphire curtain-wall towers framing 528m China Zun on the northern horizon.
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import Dict, List, Sequence, Tuple

import numpy as np
import shapely
from shapely.geometry import Polygon

from bridges_and_streets import _extrude_viaduct_ribbon, _height_span_samples
from ir_model import DistrictIR, TransformScope
from siteplan_osm import GuomaoSitePlan
from streetscape_hd import _build_3d_lit_shop_unit


def _create_outer_palette(ir: DistrictIR, gfx: Dict[str, str]) -> SimpleNamespace:
    return SimpleNamespace(
        # Sanlitun Taikoo Li & Sanlitun SOHO
        tkl_white=ir.mat("太古里·纯白铝板幕墙框", "#f0f0ec", kind="paint", rough=0.28, metal=0.18),
        tkl_black=ir.mat("太古里·阿迪炭黑菱格铝板", "#1b1e23", kind="paint", rough=0.32, metal=0.28),
        tkl_diamond_silver=ir.mat("太古里·阿迪银白高光菱格", "#dfe3e8", kind="metal", rough=0.22, metal=0.72),
        tkl_orange=ir.mat("太古里·活力橙红几何陶板", "#d4532a", kind="stone", rough=0.46, tile_m=1.8),
        tkl_ochre=ir.mat("太古里·明黄几何陶板", "#d69a2a", kind="stone", rough=0.46, tile_m=1.8),
        tkl_ruby=ir.mat("太古里·绯红商业立面", "#b52428", kind="paint", rough=0.32),
        tkl_apple_steel=ir.mat("太古里·苹果旗舰拉丝不锈钢", "#d4d8dc", kind="metal", rough=0.20, metal=0.88),
        tkl_led=ir.mat(
            "太古里·街角潮流霓虹LED巨幕",
            "#ffffff",
            kind="authored_emissive",
            rough=0.15,
            metal=0.0,
            emit=2.95,
            tile_m=1.0,
            authored_uv=True,
            bc_path=gfx["gfx_taikooli_led"],
        ),
        soho_curve_white=ir.mat("三里屯SOHO·流线白色铝板带", "#eeede7", kind="paint", rough=0.26, metal=0.22),
        soho_dark_glass=ir.mat("三里屯SOHO·深灰横向条窗玻", "#26323d", kind="curtain_glass", rough=0.07, metal=0.48),
        soho_monument_black=ir.mat("三里屯SOHO·黑金砂门牌景墙", "#1d1f22", kind="stone", rough=0.36, tile_m=1.6),
        # Galaxy SOHO & Parkview Green & CITIC Chocolate Building
        galaxy_white=ir.mat("银河SOHO·扎哈流线缎白铝板", "#f3f2ee", kind="paint", rough=0.24, metal=0.20),
        galaxy_ribbon=ir.mat("银河SOHO·深空灰连续环带窗", "#232a32", kind="curtain_glass", rough=0.08, metal=0.46),
        pv_truss_white=ir.mat("芳草地·金字塔外露纯白钢网架", "#eff1ee", kind="paint", rough=0.26, metal=0.30),
        pv_glass_pyramid=ir.mat("芳草地·高透环保罩斜坡玻璃", "#92b8c4", kind="storefront_glass", rough=0.03, metal=0.08),
        pv_inner_warm=ir.mat("芳草地·金字塔内透暖光层退楼", "#ffdba2", kind="crown_glow", rough=0.20, emit=2.8),
        choc_brown=ir.mat("国际大厦·深棕华夫格预制混凝土", "#6e483b", kind="stone", rough=0.58, tile_m=2.2),
        choc_dark_win=ir.mat("国际大厦·古铜茶色内凹窗玻", "#2f241f", kind="curtain_glass", rough=0.10, metal=0.40),
        # Beijing SKP & China Central Place (`华贸中心`)
        skp_charcoal=ir.mat("北京SKP·深灰古铜暗幕墙", "#292628", kind="curtain_glass", rough=0.09, metal=0.50),
        skp_rose_bronze=ir.mat("北京SKP·玫瑰古铜竖向金属肋", "#8c6558", kind="metal", rough=0.26, metal=0.82),
        skp_poster=ir.mat(
            "北京SKP·重奢玫瑰金橱窗灯箱",
            "#ffffff",
            kind="authored_emissive",
            rough=0.16,
            metal=0.0,
            emit=2.55,
            tile_m=1.0,
            authored_uv=True,
            bc_path=gfx["gfx_skp_luxury"],
        ),
        huamao_glass=ir.mat("华贸中心·银蓝高反斜切塔楼玻", "#557891", kind="curtain_glass", rough=0.06, metal=0.52),
        huamao_stone=ir.mat("华贸中心·暖米黄干挂花岗岩", "#cec2ae", kind="stone", rough=0.46, tile_m=2.0),
        # Shuangjing R&F Plaza (`富力广场`) & Landgent Center (`乐成中心`)
        fuli_tile_white=ir.mat("富力广场·白色方格商业外墙", "#e8e7e2", kind="stone", rough=0.48, tile_m=1.8),
        fuli_louver=ir.mat("富力广场·银灰百叶遮阳格栅", "#9da3a8", kind="metal", rough=0.36, metal=0.68),
        fuli_glass=ir.mat("富力双子座·浅蓝阶梯幕墙玻", "#4c728c", kind="curtain_glass", rough=0.07, metal=0.48),
        landgent_sapphire=ir.mat("乐成中心·深蓝高反玻璃幕墙", "#25435e", kind="curtain_glass", rough=0.06, metal=0.54),
        mcd_red=ir.mat("店招·麦当劳正红底板", "#c8161d", kind="paint", rough=0.30),
        mcd_gold=ir.mat("店招·麦当劳金拱门发光字", "#ffc72c", kind="streetlamp", rough=0.18, emit=7.2),
        mi_orange=ir.mat("店招·小米活力橙发光底", "#ff6900", kind="streetlamp", rough=0.20, emit=5.6),
        sign_white=ir.mat("外扩·立体高亮白字", "#fffcf4", kind="streetlamp", rough=0.18, emit=7.2),
        sign_red=ir.mat("外扩·立体高亮中国红字", "#e61e26", kind="streetlamp", rough=0.18, emit=7.5),
        pavilion_red=ir.mat("团结湖·古典朱红亭柱", "#8f241e", kind="paint", rough=0.42),
        pavilion_tile=ir.mat("团结湖·古典灰筒瓦飞檐", "#494c50", kind="stone", rough=0.66, tile_m=1.2),
    )


def _build_curved_banded_tower(
    scope: TransformScope,
    cx: float,
    cy: float,
    rx_base: float,
    ry_base: float,
    h_total: float,
    floor_h: float,
    mat_band: int,
    mat_glass: int,
    yaw: float = 0.0,
    waist_bulge: float = 0.0,
    top_taper: float = 0.16,
    dome_top: bool = False,
    n_seg: int = 28,
) -> None:
    """Sculpts organic curved white-ribbon towers (Sanlitun SOHO & Zaha Hadid Galaxy SOHO domes!)."""
    tw = scope.child((cx, cy, 0.0), yaw)
    n_fl = max(6, int(round(h_total / floor_h)))
    angles = [2.0 * math.pi * k / n_seg for k in range(n_seg)]

    for fi in range(n_fl):
        z0 = fi * floor_h
        z1 = z0 + floor_h * 0.44  # White horizontal aluminum spandrel ribbon
        z2 = (fi + 1) * floor_h   # Recessed dark continuous ribbon window

        def _scale_at(z_val: float) -> float:
            u = min(1.0, max(0.0, z_val / h_total))
            if dome_top:
                # Zaha Hadid Galaxy SOHO egg-canyon profile: swells smoothly at u=0.38, curves inward into rounded dome!
                dome_curve = math.sin(math.pi * (0.14 + 0.78 * u)) ** 0.72
                return 0.78 + 0.34 * dome_curve * (1.0 + waist_bulge)
            return (1.0 - top_taper * (u ** 1.25)) + waist_bulge * math.sin(math.pi * u)

        s0, s1, s2 = _scale_at(z0), _scale_at(z1), _scale_at(z2)
        r_sp0 = [(math.cos(a) * rx_base * s0, math.sin(a) * ry_base * s0, z0) for a in angles]
        r_sp1 = [(math.cos(a) * rx_base * s1, math.sin(a) * ry_base * s1, z1) for a in angles]
        r_gl0 = [(math.cos(a) * (rx_base * s1 - 0.22), math.sin(a) * (ry_base * s1 - 0.22), z1) for a in angles]
        r_gl1 = [(math.cos(a) * (rx_base * s2 - 0.22), math.sin(a) * (ry_base * s2 - 0.22), z2) for a in angles]

        v_band = r_sp0 + r_sp1
        v_glas = r_gl0 + r_gl1
        f_quads = [((k, (k + 1) % n_seg, n_seg + (k + 1) % n_seg, n_seg + k)) for k in range(n_seg)]
        tw.mesh(v_band, f_quads, mat_band, smooth=True)
        tw.mesh(v_glas, f_quads, mat_glass, smooth=True)

    s_top = (0.78 + 0.34 * (math.sin(math.pi * 0.92) ** 0.72) * (1.0 + waist_bulge)) if dome_top else (1.0 - top_taper)
    cap_ring = [(math.cos(a) * rx_base * s_top, math.sin(a) * ry_base * s_top) for a in angles]
    tw.prism(cap_ring, h_total - 0.5, h_total + 1.1, mat_band)


def build_outer_beijing_landmarks(ir_hd: DistrictIR, gfx: Dict[str, str]) -> None:
    """Stage 1A: Registers OSM exclusions and builds bespoke architectural landmarks across all 4 outer Beijing hubs."""
    ir_hd.category = "00_HD_Landmarks"
    m = _create_outer_palette(ir_hd, gfx)

    # =========================================================================
    # HUB 1 (NORTH): 三里屯太古里 (Taikoo Li Sanlitun) & 三里屯 SOHO (`sv_17` & `sv_18`)
    # =========================================================================
    for wid in (
        345716064, 345716065, 347258519, 347258520, 216730542, 347258522, 347258524,
        347403606, 1210324113, 1210324114, 1210324116, 191693418, 191693419, 191693424,
    ):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(-794, 2460), (-643, 2460), (-643, 2656), (-794, 2656)], pad_m=1.5)
    ir_hd.exclude_footprint([(-768, 2120), (-644, 2120), (-644, 2376), (-768, 2376)], pad_m=1.5)

    slt = ir_hd.batch("外扩地标_三里屯太古里南区与三里屯SOHO_Sanlitun")

    # 1A. Taikoo Li S11 (`H&M` White-Grid Curtain-Wall Block on Gongti North Rd, `X = [-784, -696], Y = [2467, 2493]`, `sv_17` left!)
    s11 = slt.child((-740.0, 2480.0, 0.15), 0.0)
    s11.box((0.0, 0.0, 11.2), (86.0, 25.0, 22.4), m.soho_dark_glass)
    for gx in np.linspace(-42.5, 42.5, 23):
        s11.box((float(gx), -12.6, 11.2), (0.34, 0.32, 22.4), m.tkl_white)
    for gz in np.linspace(4.8, 22.2, 6):
        s11.box((0.0, -12.6, float(gz)), (86.4, 0.32, 0.36), m.tkl_white)
    s11.text_3d("H&M", (12.0, -12.85, 19.2), 3.4, m.sign_red, max_width=14.0, depth=0.26)
    s11.box((0.0, -12.55, 2.4), (82.0, 0.25, 4.5), m.tkl_ruby)

    # 1B. Taikoo Li S10 (`adidas` Global Flagship Black-and-White Argyle Diamond-Checkered Overhanging Cube, `sv_17` right!)
    ad = slt.child((-668.5, 2491.0, 0.15), 0.0)
    ad.box((0.0, 0.0, 12.2), (42.0, 36.0, 24.4), m.tkl_black)
    # Angled mid-level horizontal glass slashes (`sv_17`!)
    for gz_s in (7.8, 11.4, 15.0):
        ad.box((-1.5, -18.12, gz_s), (36.5, 0.24, 2.1), m.soho_dark_glass)
        ad.box((-1.5, -18.22, gz_s + 1.15), (37.0, 0.32, 0.36), m.tkl_diamond_silver)
    # Iconic Overhanging Upper Crown (`z = 17.6 .. 24.6 m`) Studded with 3D Argyle Silver/Charcoal Diamonds (`sv_17` 1:1!)
    ad.box((0.0, -0.7, 21.1), (43.6, 37.4, 6.8), m.tkl_black)
    d_step = 2.4
    for row_i, dz in enumerate((18.6, 20.4, 22.2, 23.8)):
        x_shift = (d_step * 0.5) if (row_i % 2 == 1) else 0.0
        for dx in np.arange(-19.5 + x_shift, 20.0, d_step):
            pts_dia = [
                (float(dx), -19.52, dz - 0.85),
                (float(dx + d_step * 0.48), -19.52, dz),
                (float(dx), -19.52, dz + 0.85),
                (float(dx - d_step * 0.48), -19.52, dz),
            ]
            ad.poly3d(pts_dia, m.tkl_diamond_silver if (int(round(dx)) + row_i) % 2 == 0 else m.tkl_white)
    # Corner Purple-Blue Taikoo Li Youth Fashion Giant Vertical LED Screen (`sv_17` far right!)
    ad_led = slt.child((-646.2, 2502.0, 0.15), math.pi * 0.5)
    ad_led.box((0.0, 0.0, 13.5), (14.5, 0.55, 19.5), m.tkl_black)
    ad_led.poster_quad((0.0, -0.32, 13.8), 13.6, 18.2, m.tkl_led)
    ad.text_3d("adidas", (-11.0, -18.25, 3.6), 1.85, m.sign_white, max_width=10.5, depth=0.18)

    # 1C. Apple Sanlitun Stainless-Steel & Clear-Glass Flagship + Colorful Taikoo Li Village Cubes (`Y = 2522 .. 2646`)
    ap = slt.child((-668.0, 2548.0, 0.15), math.pi * 0.5)
    ap.box((0.0, 0.0, 6.8), (38.0, 24.0, 13.6), m.pv_glass_pyramid)
    ap.box((0.0, 0.0, 13.9), (42.5, 28.5, 0.85), m.tkl_apple_steel)
    ap.box((0.0, 2.0, 6.5), (32.0, 16.0, 12.6), m.pv_inner_warm)
    ap.text_3d("Apple 三里屯", (0.0, -12.2, 11.2), 1.65, m.sign_white, max_width=18.0, depth=0.14)

    village_cubes = [
        (-718.0, 2548.0, 44.0, 26.0, 19.5, m.tkl_orange, "UNIQLO 优衣库"),
        (-668.0, 2604.0, 40.0, 26.0, 21.0, m.tkl_ochre, "TAIKOO LI"),
        (-718.0, 2606.0, 44.0, 26.0, 18.5, m.tkl_ruby, "三里屯太古里"),
        (-692.0, 2639.0, 82.0, 22.0, 22.0, m.tkl_black, "SANLITUN VILLAGE"),
    ]
    for vcx, vcy, vw, vd, vh, vmat, vlbl in village_cubes:
        vb = slt.child((vcx, vcy, 0.15), 0.0)
        vb.box((0.0, 0.0, vh * 0.5), (vw, vd, vh), vmat)
        vb.box((0.0, -vd * 0.5 - 0.08, vh * 0.45), (vw * 0.72, 0.22, vh * 0.52), m.soho_dark_glass)
        vb.text_3d(vlbl, (0.0, -vd * 0.5 - 0.22, vh - 2.6), 1.75, m.sign_white, max_width=vw * 0.75, depth=0.16)

    # 1D. Sanlitun SOHO 5 Curved White-Ribbon Organic Towers (`sv_18` 1:1!) + Topwin Center (`138m`)
    soho_towers = [
        (-702.0, 2342.0, 21.0, 16.5, 98.0, 0.25),
        (-744.0, 2336.0, 19.5, 16.0, 88.0, -0.35),
        (-724.0, 2278.0, 22.0, 17.5, 112.0, 0.15),
        (-704.0, 2214.0, 20.5, 16.5, 96.0, -0.20),
        (-742.0, 2188.0, 19.5, 15.5, 86.0, 0.40),
    ]
    for scx, scy, srx, sry, sh_t, syaw in soho_towers:
        _build_curved_banded_tower(
            slt, scx, scy, srx, sry, sh_t, 3.85,
            m.soho_curve_white, m.soho_dark_glass,
            yaw=syaw, waist_bulge=0.06, top_taper=0.18, dome_top=False, n_seg=26,
        )
    # Curved glass-and-white-ribbon Sanlitun SOHO linking podiums + Black Granite `三里屯 SOHO` Monument Sign (`sv_18`!)
    _build_curved_banded_tower(slt, -722.0, 2354.0, 34.0, 16.0, 18.5, 4.5, m.soho_curve_white, m.soho_dark_glass, top_taper=0.04, n_seg=28)
    mon = slt.child((-714.0, 2394.0, 0.15), math.pi)  # Faces North (+Y) toward Gongti North Rd (`sv_18`!)
    mon.box((0.0, 0.0, 2.35), (26.5, 1.15, 4.70), m.soho_monument_black)
    mon.text_3d("三里屯  SOHO", (0.0, -0.64, 2.45), 2.15, m.tkl_diamond_silver, max_width=22.5, depth=0.18)

    # Topwin Center (`通盈中心`, 138m sleek glass tower at `(-659.5, 2265.0)`)
    slt.box((-659.5, 2265.0, 69.0), (27.5, 76.0, 138.0), m.huamao_glass)
    for hz_tw in np.arange(16.0, 136.0, 22.0):
        slt.box((-659.5, 2265.0, float(hz_tw)), (28.1, 76.6, 0.9), m.tkl_apple_steel)

    # =========================================================================
    # HUB 2 (WEST / NW): 朝阳门 银河 SOHO + 侨福芳草地玻璃金字塔 + 建国门国际大厦 (`sv_19`, `sv_20`, `sv_23`)
    # =========================================================================
    for wid in (156297801, 299128293):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(-2614, 842), (-2444, 842), (-2444, 1106), (-2614, 1106)], pad_m=1.5)
    ir_hd.exclude_footprint([(-1264, 776), (-1096, 776), (-1096, 918), (-1264, 918)], pad_m=1.5)
    ir_hd.exclude_footprint([(-1844, -330), (-1762, -330), (-1762, -274), (-1844, -274)], pad_m=1.5)

    wst = ir_hd.batch("外扩地标_朝阳门银河SOHO与侨福芳草地及国际大厦_WestCorridor")

    # 2A. Zaha Hadid's Galaxy SOHO (`银河 SOHO`, 4 Flowing White Parametric Canyon Domes + 6 Sweeping Skybridges, `sv_20` 1:1!)
    galaxy_domes = [
        (-2562.0, 1044.0, 31.0, 25.0, 67.0, 0.25),
        (-2488.0, 1048.0, 29.0, 24.0, 65.0, -0.20),
        (-2566.0, 918.0, 30.0, 25.0, 64.0, -0.30),
        (-2490.0, 912.0, 32.0, 26.0, 67.0, 0.18),
    ]
    for gcx, gcy, grx, gry, gh, gyaw in galaxy_domes:
        _build_curved_banded_tower(
            wst, gcx, gcy, grx, gry, gh, 4.35,
            m.galaxy_white, m.galaxy_ribbon,
            yaw=gyaw, waist_bulge=0.14, dome_top=True, n_seg=32,
        )
    # Sweeping Multi-Level Curved White Aluminum Canyon Skybridges linking the 4 domes (`sv_20`!)
    bridge_links = [
        ((-2562.0, 1044.0), (-2488.0, 1048.0), (13.2, 26.2, 39.2), 9.5),
        ((-2566.0, 918.0), (-2490.0, 912.0), (13.2, 26.2), -9.5),
        ((-2488.0, 1048.0), (-2490.0, 912.0), (17.5, 30.5), 11.0),
        ((-2562.0, 1044.0), (-2566.0, 918.0), (17.5, 34.8), -11.0),
    ]
    for (ax0, ay0), (bx0, by0), z_levels, arch_bulge in bridge_links:
        mx, my = 0.5 * (ax0 + bx0), 0.5 * (ay0 + by0)
        dx, dy = bx0 - ax0, by0 - ay0
        L = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / L, dx / L
        n_bseg = 12
        for zb in z_levels:
            pts_c = []
            for si in range(n_bseg + 1):
                t = si / n_bseg
                off = arch_bulge * math.sin(math.pi * t)
                pts_c.append((ax0 + dx * t + nx * off, ay0 + dy * t + ny * off))
            for si in range(n_bseg):
                p0, p1 = pts_c[si], pts_c[si + 1]
                wst.beam((p0[0], p0[1], zb), (p1[0], p1[1], zb), 8.2, 1.45, m.galaxy_white)
                wst.beam((p0[0], p0[1], zb + 1.95), (p1[0], p1[1], zb + 1.95), 7.8, 2.35, m.galaxy_ribbon)
                wst.beam((p0[0], p0[1], zb + 3.85), (p1[0], p1[1], zb + 3.85), 8.2, 1.40, m.galaxy_white)

    # 2B. Parkview Green (`侨福芳草地`, 88m Slanted Triangular White-Diagrid Glass Pyramid Envelope along Dongdaqiao Rd, `sv_19` 1:1!)
    x0_pv, x1_pv = -1254.0, -1104.0
    y0_pv, y1_pv = 784.0, 910.0
    h_pv = 87.5

    # Outer Glass Pyramid Vertices: high 87.5m North ridge (`y1_pv`) sloping smoothly down to 16m South edge (`y0_pv`),
    # creating the iconic right-triangular East glass wall along Dongdaqiao Rd (`sv_19`!) and completely enclosing all internal towers!
    p_ne_top = (x1_pv, y1_pv, h_pv)
    p_ne_bot = (x1_pv, y1_pv, 0.15)
    p_se_top = (x1_pv, y0_pv, 16.0)
    p_se_bot = (x1_pv, y0_pv, 0.15)
    p_nw_top = (x0_pv, y1_pv, h_pv)
    p_nw_bot = (x0_pv, y1_pv, 0.15)
    p_sw_bot = (x0_pv, y0_pv, 0.15)
    p_sw_top = (x0_pv, y0_pv, 16.0)

    def _pv_roof_z(y_val: float) -> float:
        ty = max(0.0, min(1.0, (y_val - y0_pv) / (y1_pv - y0_pv)))
        return 16.0 + (h_pv - 16.0) * ty

    # Internal warm-lit terraced atrium towers & red suspension bridge strictly enclosed INSIDE the glass pyramid envelope!
    for itx, ity, itw, itd, ith_want in (
        (-1142.0, 882.0, 40.0, 34.0, 62.0),
        (-1206.0, 882.0, 40.0, 34.0, 58.0),
        (-1144.0, 836.0, 38.0, 30.0, 34.0),
        (-1206.0, 836.0, 38.0, 30.0, 32.0),
    ):
        max_safe_h = _pv_roof_z(ity - itd * 0.5) - 4.5
        ith = max(12.0, min(ith_want, max_safe_h))
        wst.box((itx, ity, ith * 0.5), (itw, itd, ith), m.pv_inner_warm)
        for hz_i in np.arange(4.8, ith, 4.8):
            wst.box((itx, ity, float(hz_i)), (itw + 0.6, itd + 0.6, 0.65), m.tkl_black)
    wst.beam((-1215.0, 858.0, 26.0), (-1135.0, 882.0, 34.0), 3.4, 0.75, m.tkl_ruby)

    # East Facade facing Dongdaqiao Rd (`sv_19`!), North Facade, West/South low walls, and Giant Diagonal Glass Pyramid Roof!
    pv_quads = [
        (p_se_bot, p_ne_bot, p_ne_top, p_se_top),  # East triangular vertical facade facing Dongdaqiao Rd (`sv_19`!)
        (p_ne_bot, p_nw_bot, p_nw_top, p_ne_top),  # North triangular vertical facade
        (p_sw_top, p_se_top, p_ne_top, p_nw_top),  # Giant slanted glass-and-ETFE pyramid roof!
        (p_sw_bot, p_se_bot, p_se_top, p_sw_top),  # South podium glass wall
        (p_nw_bot, p_sw_bot, p_sw_top, p_nw_top),  # West podium glass wall
    ]
    for q0, q1, q2, q3 in pv_quads:
        wst.quad(q0, q1, q2, q3, m.pv_glass_pyramid)
        # Subdivide with exposed white tubular-steel diamond diagrid truss (`sv_19` 1:1!)
        n_grid = 10
        for gi in range(n_grid + 1):
            t = gi / n_grid
            a_bot = tuple(q0[c] + (q1[c] - q0[c]) * t for c in range(3))
            a_top = tuple(q3[c] + (q2[c] - q3[c]) * t for c in range(3))
            b_lft = tuple(q0[c] + (q3[c] - q0[c]) * t for c in range(3))
            b_rgt = tuple(q1[c] + (q2[c] - q1[c]) * t for c in range(3))
            wst.beam(a_bot, a_top, 0.30, 0.30, m.pv_truss_white)
            wst.beam(b_lft, b_rgt, 0.26, 0.26, m.pv_truss_white)
        for gi in range(n_grid):
            t0, t1 = gi / n_grid, (gi + 1) / n_grid
            p_bl = tuple(q0[c] + (q1[c] - q0[c]) * t0 for c in range(3))
            p_br = tuple(q0[c] + (q1[c] - q0[c]) * t1 for c in range(3))
            p_tl = tuple(q3[c] + (q2[c] - q3[c]) * t0 for c in range(3))
            p_tr = tuple(q3[c] + (q2[c] - q3[c]) * t1 for c in range(3))
            wst.beam(p_bl, p_tr, 0.22, 0.22, m.pv_truss_white)
            wst.beam(p_br, p_tl, 0.22, 0.22, m.pv_truss_white)

    # 2C. CITIC International Building (`国际大厦 "巧克力大厦"`, `(-1803.0, -302.0)`, `101 m`, `sv_23` 1:1!)
    choc = wst.child((-1803.0, -302.0, 0.0), 0.0)
    cw, cd, ch_b = 54.0, 38.0, 101.0
    choc.box((0.0, 0.0, 4.5), (cw + 6.0, cd + 6.0, 9.0), m.choc_dark_win)
    choc.box((0.0, 0.0, 9.2), (cw + 6.8, cd + 6.8, 0.8), m.choc_brown)
    choc.box((0.0, 0.0, 9.0 + (ch_b - 9.0) * 0.5), (cw, cd, ch_b - 9.0), m.choc_dark_win)
    # 3D Brown Waffle-Grid Precast Concrete Mullions & Spandrels (`sv_23`!)
    for wx in np.linspace(-cw * 0.5, cw * 0.5, 17):
        for sgn_y in (-1.0, 1.0):
            choc.box((float(wx), sgn_y * (cd * 0.5 + 0.32), 9.0 + (ch_b - 9.0) * 0.5), (0.85, 0.68, ch_b - 9.0), m.choc_brown)
    for wy in np.linspace(-cd * 0.5, cd * 0.5, 12):
        for sgn_x in (-1.0, 1.0):
            choc.box((sgn_x * (cw * 0.5 + 0.32), float(wy), 9.0 + (ch_b - 9.0) * 0.5), (0.68, 0.85, ch_b - 9.0), m.choc_brown)
    for wz in np.arange(12.2, ch_b + 0.2, 3.18):
        choc.box((0.0, 0.0, float(wz)), (cw + 0.72, cd + 0.72, 0.92), m.choc_brown)
    choc.box((0.0, 0.0, ch_b + 3.2), (cw * 0.58, cd * 0.58, 6.4), m.choc_brown)
    choc.cylinder((0.0, 0.0, ch_b + 6.4), (0.0, 0.0, ch_b + 21.0), 0.35, m.tkl_apple_steel, segments=8, r2=0.08)

    # =========================================================================
    # HUB 3 (EAST): 大望桥 · 北京 SKP & 华贸中心三塔 (`X = [1342, 1698], Y = [-325, -98]`, `sv_21` & `sv_22`)
    # =========================================================================
    for wid in (289331432, 289331433, 289331434, 289331435, 1259094560, 1259094561):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(1338, -326), (1702, -326), (1702, -94), (1338, -94)], pad_m=1.5)

    skp = ir_hd.batch("外扩地标_大望路北京SKP与华贸中心三塔_SKP_Huamao")

    # 3A. Beijing SKP (`X = [1348, 1488], Y = [-312, -118], H = 35.0 m`, `sv_21` 1:1!)
    skp_cx, skp_cy, skp_w, skp_d, skp_h = 1418.0, -215.0, 138.0, 192.0, 35.0
    skp.box((skp_cx, skp_cy, skp_h * 0.5), (skp_w, skp_d, skp_h), m.skp_charcoal)
    # Dense Rose-Bronze Vertical Architectural Ribs along West (`西大望路 X = 1349`) & South (`建国路 Y = -311`) Facades (`sv_21`!)
    for sy_rib in np.arange(-309.0, -120.0, 2.4):
        skp.box((1348.7, float(sy_rib), 6.5 + (skp_h - 6.5) * 0.5), (0.62, 0.42, skp_h - 6.5), m.skp_rose_bronze)
    for sx_rib in np.arange(1350.0, 1486.0, 2.4):
        skp.box((float(sx_rib), -311.3, 6.5 + (skp_h - 6.5) * 0.5), (0.42, 0.62, skp_h - 6.5), m.skp_rose_bronze)
    # Upper Champagne-Bronze Crown Fascia + `北京 SKP` Emblem & Channel Letters (`sv_21`!)
    skp.box((skp_cx, skp_cy, skp_h - 3.2), (skp_w + 0.9, skp_d + 0.9, 6.4), m.huamao_stone)
    for s_pos, s_yaw in (((1348.1, -242.0, skp_h - 3.2), -math.pi * 0.5), ((1405.0, -311.8, skp_h - 3.2), 0.0)):
        s_fc = skp.child(s_pos, s_yaw)
        s_fc.cylinder((-8.8, -0.05, 0.0), (-8.8, -0.25, 0.0), 2.1, m.skp_rose_bronze, segments=20)
        s_fc.text_3d("北京 SKP", (2.2, -0.22, 0.0), 2.95, m.skp_rose_bronze, max_width=22.0, depth=0.22)
    # Angled Faceted Crystal-Glass SW Corner Wing (`sv_21` right!)
    skp.box((1352.0, -304.0, 15.5), (26.0, 26.0, 31.0), m.huamao_glass, local_yaw=0.42)

    # 3B. China Central Place (`华贸中心` 1/2/3 Sloped-Roof Skyscrapers + Mall Podium, `sv_22` 1:1!)
    skp.box((1578.0, -282.0, 11.5), (176.0, 58.0, 23.0), m.huamao_stone)
    skp.child((1558.0, -311.5, 18.2), 0.0).text_3d("华贸购物中心  CHINA CENTRAL PLACE", (0, 0, 0), 2.1, m.sign_white, max_width=38.0, depth=0.18)
    for htx, hty, htw, htd, hth, hlbl in (
        (1454.0, -276.0, 46.0, 44.0, 152.0, "DEUTSCHE BANK"),
        (1559.0, -276.0, 48.0, 46.0, 168.0, "华贸中心"),
        (1664.0, -276.0, 46.0, 44.0, 150.0, "CHINA CENTRAL"),
    ):
        # Main Curtain-Wall Shaft + Tan-Granite Corner Piers + Iconic Diagonally Sloped Wedge Roof (`sv_22`!)
        h_low = hth - 16.0
        skp.box((htx, hty, h_low * 0.5), (htw, htd, h_low), m.huamao_glass)
        for sgn_x in (-1.0, 1.0):
            for sgn_y in (-1.0, 1.0):
                skp.box((htx + sgn_x * (htw * 0.5 - 2.2), hty + sgn_y * (htd * 0.5 - 2.2), h_low * 0.5), (4.6, 4.6, h_low), m.huamao_stone)
        # Single-pitch diagonal crystal wedge crown sloping from West (`hth`) to East (`h_low`)!
        xw0, xw1 = htx - htw * 0.5, htx + htw * 0.5
        yw0, yw1 = hty - htd * 0.5, hty + htd * 0.5
        p_wl_b, p_wr_b = (xw0, yw0, h_low), (xw1, yw0, h_low)
        p_el_b, p_er_b = (xw0, yw1, h_low), (xw1, yw1, h_low)
        p_wl_t, p_el_t = (xw0, yw0, hth), (xw0, yw1, hth)
        skp.quad(p_wl_b, p_wr_b, p_wl_t, p_wl_t, m.huamao_glass)
        skp.poly3d([p_wl_b, p_wr_b, p_wl_t], m.huamao_glass)
        skp.poly3d([p_er_b, p_el_b, p_el_t], m.huamao_glass)
        skp.quad(p_el_b, p_wl_b, p_wl_t, p_el_t, m.huamao_glass)
        skp.quad(p_wr_b, p_er_b, p_el_t, p_wl_t, m.huamao_glass)
        skp.child((htx, yw0 - 0.35, h_low - 4.5), 0.0).text_3d(hlbl, (0, 0, 0), 2.3, m.sign_white, max_width=32.0, depth=0.20)

    # =========================================================================
    # HUB 4 (SOUTH): 东三环双井桥 · 北京富力广场 Viva & 乐成中心 SPACE3 (`sv_24` / `sv_host_shuangjing_fuli_plaza.png`)
    # =========================================================================
    for wid in (343683108, 1144330317):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(-226, -2006), (-136, -2006), (-136, -1642), (-226, -1642)], pad_m=1.5)
    ir_hd.exclude_footprint([(-62, -2006), (54, -2006), (54, -1850), (-62, -1850)], pad_m=1.5)

    sj = ir_hd.batch("外扩地标_双井桥北京富力广场双子座与乐成中心_Shuangjing")

    # 4A. Beijing R&F Plaza (`北京富力广场 Viva`, `X = [-212, -142], Y = [-1998, -1654], H = 25.5 m`, `sv_24` left!)
    fl_cx, fl_cy, fl_w, fl_d, fl_h = -177.0, -1826.0, 68.0, 342.0, 25.5
    sj.box((fl_cx, fl_cy, fl_h * 0.5), (fl_w, fl_d, fl_h), m.fuli_tile_white)
    # East Facade (`X = -143.0`, facing East 3rd Ring Road & Shuangjing Bridge!) vertical aluminum louver panels + brand billboards (`sv_24`!)
    for ly in np.arange(-1985.0, -1665.0, 16.0):
        sj.box((-142.8, float(ly), 14.5), (0.48, 9.5, 13.5), m.fuli_louver)
        sj.box((-142.9, float(ly) + 7.5, 14.5), (0.35, 3.2, 12.0), m.fuli_glass)
    # Iconic Brand Signage Boards facing East (`yaw = pi/2` -> local -Y faces +X!): `McDonald's M`, `MI 小米`, `Viva 北京富力广场`!
    for by_s, bw_s, bh_s, bg_m, txt_s, txt_m in (
        (-1935.0, 11.5, 5.2, m.mcd_red, "M  麦当劳", m.mcd_gold),
        (-1888.0, 10.5, 5.0, m.mi_orange, "MI  小米之家", m.sign_white),
        (-1832.0, 24.0, 5.6, m.tkl_ruby, "Viva  北京富力广场", m.sign_white),
        (-1772.0, 14.0, 4.8, m.tkl_black, "大食代  foodrepublic", m.mcd_gold),
    ):
        sb_f = sj.child((-142.55, by_s, 17.5), math.pi * 0.5)
        sb_f.box((0, 0, 0), (bw_s, 0.28, bh_s), bg_m)
        sb_f.text_3d(txt_s, (0, -0.18, 0), 1.85, txt_m, max_width=bw_s - 1.4, depth=0.16)

    # Twin Stepped 152m `富力双子座` Glass Office Towers rising behind R&F Plaza (`sv_24` upper-left!)
    for fty in (-1748.0, -1892.0):
        sj.box((-186.0, fty, 25.5 + 54.0), (42.0, 42.0, 108.0), m.fuli_glass)
        sj.box((-186.0, fty, 25.5 + 117.0), (34.0, 34.0, 18.0), m.fuli_glass)
        for hz_f in np.arange(32.0, 150.0, 16.0):
            sj.box((-186.0, fty, float(hz_f)), (42.6, 42.6, 0.75), m.fuli_tile_white)

    # 4B. Landgent Center (`乐成中心 SPACE3`, `X = [-55, +45], Y = [-2002, -1856]`, `sv_24` right!)
    sj.box((-5.0, -1929.0, 10.5), (96.0, 142.0, 21.0), m.huamao_stone)
    sj.box((-52.8, -1929.0, 10.8), (0.5, 134.0, 15.5), m.landgent_sapphire)
    sj.child((-53.2, -1910.0, 17.5), -math.pi * 0.5).text_3d("乐成中心  SPACE 3", (0, 0, 0), 1.95, m.sign_white, max_width=24.0, depth=0.16)
    for lty in (-1892.0, -1966.0):
        sj.box((4.0, lty, 21.0 + 58.5), (42.0, 40.0, 117.0), m.landgent_sapphire)
        for hz_l in np.arange(26.0, 138.0, 8.0):
            sj.box((4.0, lty, float(hz_l)), (42.5, 40.5, 0.38), m.tkl_apple_steel)


def build_outer_beijing_streetscapes(
    ir_st: DistrictIR,
    sp: GuomaoSitePlan,
    m_st: SimpleNamespace,
    m_shop: SimpleNamespace,
    tree_groups: Dict[str, List[str]],
    veh_groups: Dict[str, List[str]],
    cc0_props: Dict[str, str],
    gfx: Dict[str, str],
    camera_eyes_xy: Sequence[Tuple[float, float]],
) -> List[Tuple[float, float, float, float]]:
    """Stage 1B: Builds outer-hub viaducts (`双井桥`, `长虹桥`, `朝阳门桥`, `建国门桥`), Chang'an 9-globe Magnolia lamps,
    Tuanjiehu Lake & Pavilion, SKP bronze railings, Taikoo Li / Galaxy SOHO / R&F 3D ground shops, and curated traffic.
    """
    rng = random.Random(402026)
    extra_bridge_cars: List[Tuple[float, float, float, float]] = []

    def _safe_cam(x: float, y: float, r: float = 5.5) -> bool:
        return all(math.hypot(x - cx, y - cy) >= r for cx, cy in camera_eyes_xy)

    # 1. Prototype: Ceremonial Chang'an Avenue 9-Globe Golden-Fluted Magnolia Streetlamp (`长安街九火玉兰华灯`, `sv_23`!)
    ir_st.category = "04_Prototypes"
    m_gold_post = ir_st.mat("长安街·华灯古铜金灯柱", "#967846", kind="metal", rough=0.30, metal=0.82)
    m_globe_glow = ir_st.mat("长安街·玉兰华灯暖白灯球", "#fff4d6", kind="streetlamp", rough=0.16, emit=26.0)
    ml = ir_st.batch("长安街九火玉兰华灯_MagnoliaLamp", proto_id="bj_changan_magnolia_lamp")
    ml.box((0, 0, 0.45), (0.62, 0.62, 0.90), m_st.plaza_dark)
    ml.cylinder((0, 0, 0.90), (0, 0, 8.20), 0.16, m_st.steel_dark, segments=12, r2=0.11)
    ml.cylinder((0, 0, 0.95), (0, 0, 2.25), 0.19, m_gold_post, segments=12, r2=0.16)
    # Center top magnolia globe + two tiers of 4 symmetrical curved golden arms
    ml.cylinder((0, 0, 8.20), (0, 0, 9.55), 0.06, m_gold_post, segments=8)
    ml.cylinder((0, 0, 9.55), (0, 0, 10.15), 0.24, m_globe_glow, segments=12, r2=0.16)
    for tier_z, arm_r, globe_z in ((7.65, 1.35, 8.95), (6.55, 1.95, 7.85)):
        for k_arm in range(4):
            ang = math.radians(45.0 + k_arm * 90.0)
            gx, gy = math.cos(ang) * arm_r, math.sin(ang) * arm_r
            ml.cylinder((0, 0, tier_z), (gx, gy, globe_z - 0.35), 0.036, m_gold_post, segments=6)
            ml.cylinder((gx, gy, globe_z - 0.35), (gx, gy, globe_z + 0.22), 0.21, m_globe_glow, segments=10, r2=0.14)

    # Prototype: Beijing SKP Champagne-Bronze Classical Street Median Fence (`sv_21` foreground!)
    m_skp_bronze = ir_st.mat("大望路·SKP古铜雕花隔离栏", "#7e624c", kind="metal", rough=0.34, metal=0.76)
    bf = ir_st.batch("西大望路古铜隔离护栏_SKPBronzeFence", proto_id="bj_skp_bronze_fence")
    bf.box((0.0, 0.0, 0.54), (0.14, 0.14, 1.08), m_skp_bronze)
    bf.box((1.6, 0.0, 0.92), (3.16, 0.05, 0.05), m_skp_bronze)
    bf.box((1.6, 0.0, 0.18), (3.16, 0.05, 0.05), m_skp_bronze)
    for px in np.linspace(0.24, 2.96, 11):
        bf.cylinder((float(px), 0.0, 0.18), (float(px), 0.0, 0.92), 0.016, m_skp_bronze, segments=6)

    # 2. Outer Ring-Road Viaducts (`双井桥`, `长虹桥`, `朝阳门桥`, `建国门桥`)
    ir_st.category = "03_Guomao_Overpass"
    viaduct_specs = [
        ("东三环双井跨线立交桥_ShuangjingViaduct", [(-98.0, -2385.0), (-95.0, -2035.0), (-92.0, -1685.0)], 6.3, "双井桥   东三环南路", (-83.5, -1935.0, math.pi * 0.5)),
        ("东三环长虹跨线立交桥_ChanghongViaduct", [(-78.5, 2095.0), (-80.0, 2425.0), (-81.5, 2755.0)], 6.3, "长虹桥   东三环北路", (-68.5, 2325.0, math.pi * 0.5)),
        ("东二环朝阳门立交桥_ChaoyangmenViaduct", [(-2386.0, 665.0), (-2395.0, 980.0), (-2406.0, 1295.0)], 6.2, "朝阳门桥   东二环", (-2383.0, 885.0, math.pi * 0.5)),
        ("东二环建国门立交桥_JianguomenViaduct", [(-2294.0, -685.0), (-2305.0, -374.0), (-2316.0, -65.0)], 6.2, "建国门桥   东二环", (-2293.0, -468.0, math.pi * 0.5)),
    ]
    v_signs = ir_st.batch("外扩四座立交桥名牌与桥下围栏_OuterBridgeSigns")
    for vname, vknots, vz_pk, vlabel, (sx, sy, syaw) in viaduct_specs:
        vpts = _height_span_samples(vknots, 0.0, 135.0, 565.0, 700.0, z_peak=vz_pk, step_m=12.0)
        extra_bridge_cars.extend(_extrude_viaduct_ribbon(ir_st, vname, vpts, deck_width=22.5, girder_depth=1.58, m=m_st, pier_every_m=34.0, lanes_each_way=3))
        pl = v_signs.child((sx, sy, 5.52), syaw)
        pl.box((0, 0, 0), (6.0, 0.14, 1.02), m_st.sign_blue)
        pl.text_3d(vlabel, (0, -0.09, 0), 0.42, m_st.sign_white, max_width=5.4, depth=0.04)

    # White under-bridge picket fence under Shuangjing Viaduct (`sv_24` left foreground!) + `双井桥北` Bus Shelter!
    for fy_sj in np.arange(-1965.0, -1760.0, 3.2):
        ir_st.add_instance("bj_guardrail", (-82.8, float(fy_sj), 0.0), math.pi * 0.5, 1.15)
    if _safe_cam(-66.0, -1845.0, 5.0):
        ir_st.add_instance("bj_bus_shelter", (-65.8, -1845.0, 0.145), -math.pi * 0.5, 1.0)

    # 3. Outer Hub Street-Level Plazas, 3D Lit Storefronts, Medians, Tuanjiehu Lake & Hero Vehicles!
    ir_st.category = "07_First15m_Streetscape"
    ob = ir_st.batch("外扩四大商圈地面广场与3D底商_OuterHubPlazas")

    # (A) Sanlitun Taikoo Li & Gongti North Rd Red-Soil Median Planters (`sv_17` & `sv_18`!) + Piazza 3D Shops
    m_red_mulch = ir_st.mat("工体北路·紫红陶粒绿化分车带", "#78322b", kind="soil", rough=0.88, tile_m=1.6)
    ob.box((-695.0, 2555.0, 0.152), (118.0, 175.0, 0.014), m_st.plaza_light)
    for mx_gt in np.arange(-830.0, -520.0, 26.0):
        if abs(float(mx_gt) - (-632.0)) < 22.0:
            continue
        ob.box((float(mx_gt), 2431.2, 0.14), (21.0, 1.55, 0.28), m_st.curb)
        ob.box((float(mx_gt), 2431.2, 0.29), (20.2, 1.25, 0.05), m_red_mulch)
    for sx_t in (-758.0, -736.0, -714.0):
        _build_3d_lit_shop_unit(
            ob.child((sx_t, 2467.2, 0.155), 0.0), ir_st, m_shop, cc0_props,
            14.5, 5.4, 3.2, "H&M · 三里屯旗舰店", "FASHION STUDIO",
            m_shop.brand_uniqlo_red, m_shop.sign_glow_white, m_shop.soho_white, "luxury", rng,
        )
    for sy_p in (2532.0, 2566.0, 2598.0):
        _build_3d_lit_shop_unit(
            ob.child((-695.0, sy_p, 0.155), math.pi * 0.5), ir_st, m_shop, cc0_props,
            13.2, 5.4, 3.2, "STARBUCKS 臻选", "TAIKOO LI SANLITUN",
            m_shop.brand_starbucks, m_shop.sign_glow_white, m_shop.stone_dark_flamed, "cafe", rng,
        )

    # (B) Galaxy SOHO Concentric Dark-Granite Canyon Plaza, White Oval Planters, Flush Dome Shops & Umbrellas (`sv_20`!)
    ob.box((-2526.0, 980.0, 0.152), (175.0, 245.0, 0.014), m_st.plaza_dark)
    for rad_ring in (16.0, 28.0, 40.0, 52.0):
        ring_p = shapely.Point(-2526.0, 980.0).buffer(rad_ring).difference(shapely.Point(-2526.0, 980.0).buffer(rad_ring - 0.65))
        ob.paint_shapely(ring_p, 0.160, m_st.plaza_light)
    for px_pl, py_pl in ((-2536.0, 966.0), (-2512.0, 994.0), (-2526.0, 948.0)):
        oval = shapely.affinity.scale(shapely.Point(px_pl, py_pl).buffer(4.2), xfact=1.75, yfact=0.82)
        ob.extrude_shapely(oval, 0.15, 0.56, wall_mat=m_shop.soho_white, top_mat=m_st.hedge)
        if _safe_cam(px_pl, py_pl, 3.8):
            ir_st.add_instance("bj_topiary_ball", (px_pl - 2.6, py_pl, 0.56), 0.0, 1.05)
            ir_st.add_instance("bj_topiary_ball", (px_pl + 2.6, py_pl, 0.56), 1.2, 1.05)
    # Flush Single-Story Ground-Floor Illuminated Storefront Vitrines set into the base of the 4 curved domes (zero protruding 2F boxes!)
    galaxy_vitrines = [
        ((-2504.0, 1022.0), -math.pi * 0.72, "STARBUCKS 星巴克", m_shop.brand_starbucks, m_shop.gfx_cafe_menu),
        ((-2544.0, 1018.0), -math.pi * 0.25, "便利蜂 24H", m_shop.brand_bianli, m_shop.gfx_convenience_fridge),
        ((-2506.0, 938.0), math.pi * 0.72, "1919 酒类直供", m_shop.stone_dark_flamed, m_shop.gfx_luxury_fashion),
        ((-2546.0, 942.0), math.pi * 0.25, "GALAXY BISTRO", m_shop.brand_luckin, m_shop.gfx_cafe_menu),
    ]
    for (gvx, gvy), gvyaw, gv_txt, gv_fmat, gv_pmat in galaxy_vitrines:
        gv = ob.child((gvx, gvy, 0.155), gvyaw)
        gv.box((0.0, 0.12, 3.45), (9.6, 0.35, 0.76), gv_fmat)
        gv.text_3d(gv_txt, (0.0, -0.08, 3.45), 0.38, m_shop.sign_glow_white, max_width=8.4, depth=0.04)
        for px_v in (-2.4, 2.4):
            gv.poster_quad((px_v, 0.18, 1.62), 3.6, 2.4, gv_pmat)
            gv.box((px_v, 0.10, 1.62), (3.8, 0.025, 2.55), m_shop.glass_shop)
    if "outdoor_table_chair_set_01" in cc0_props:
        for ux_g, uy_g in ((-2516.0, 1010.0), (-2522.0, 1014.0), (-2534.0, 956.0)):
            if _safe_cam(ux_g, uy_g, 4.0):
                ir_st.add_instance(cc0_props["outdoor_table_chair_set_01"], (ux_g, uy_g, 0.16), 0.4, 1.0)
                ir_st.add_instance("bj_umbrella_cream", (ux_g, uy_g, 0.16), 0.4, 1.0)

    # (C) Chang'an Avenue Ceremonial 9-Globe Magnolia Lamps (`建国门外大街`, `X = -2250 .. -450`, `sv_23`!)
    for lx_ca in np.arange(-2240.0, -460.0, 36.0):
        for sgn_y in (-1.0, 1.0):
            ly_ca = -378.0 + sgn_y * 29.8
            if _safe_cam(float(lx_ca), ly_ca, 4.5) and not shapely.contains_xy(sp.drive_surface, float(lx_ca), ly_ca):
                ir_st.add_instance("bj_changan_magnolia_lamp", (float(lx_ca), ly_ca, 0.145), 0.0, 1.0)

    # (D) Beijing SKP Rose-Bronze Vitrines & Xi Dawang Rd Champagne-Bronze Median Fence (`sv_21`!)
    m_skp_vit = ir_st.mat(
        "北京SKP·首层玫瑰金高定灯箱",
        "#ffffff",
        kind="authored_emissive",
        rough=0.16,
        metal=0.0,
        emit=2.55,
        tile_m=1.0,
        authored_uv=True,
        bc_path=gfx["gfx_skp_luxury"],
    )
    ob.box((1515.0, -326.0, 0.152), (345.0, 34.0, 0.014), m_st.plaza_light)
    for vy_skp in np.arange(-292.0, -140.0, 14.5):
        sv_b = ob.child((1348.5, float(vy_skp), 0.15), -math.pi * 0.5)
        sv_b.box((0.0, 0.08, 2.5), (6.4, 0.22, 4.8), m_shop.stone_dark_flamed)
        sv_b.poster_quad((0.0, -0.05, 2.5), 5.9, 4.3, m_skp_vit if int(abs(vy_skp)) % 2 == 0 else m_shop.gfx_luxury_watch)
        sv_b.box((0.0, -0.07, 2.5), (6.0, 0.02, 4.4), m_shop.glass_shop)
    for fy_dw in np.arange(-345.0, -95.0, 3.2):
        ir_st.add_instance("bj_skp_bronze_fence", (1280.0, float(fy_dw), 0.0), math.pi * 0.5, 1.0)

    # (E) Tuanjiehu Park Lake & Traditional Vermilion Waterside Pavilion (`团结湖公园`, `(165, 1550)`)
    ir_st.category = "02_CBD_Central_Park"
    tjh = ir_st.batch("团结湖公园碧水湖面与古典水榭亭廊_TuanjiehuPark")
    lake_poly = shapely.affinity.scale(shapely.Point(168.0, 1555.0).buffer(95.0), xfact=1.18, yfact=1.45).difference(sp.drive_surface.buffer(4.0))
    tjh.paint_shapely(lake_poly, 0.05, m_st.water)
    m_pav_red = ir_st.mat("团结湖·水榭朱红圆柱", "#8e231d", kind="paint", rough=0.42)
    m_pav_roof = ir_st.mat("团结湖·古典青灰琉璃瓦", "#464a4f", kind="stone", rough=0.62, tile_m=1.2)
    pav = tjh.child((78.0, 1555.0, 0.15), 0.0)
    pav.cylinder((0, 0, 0), (0, 0, 0.65), 6.2, m_st.plaza_light, segments=8)
    for k_p in range(8):
        ang = 2.0 * math.pi * k_p / 8.0
        pav.cylinder((math.cos(ang) * 4.6, math.sin(ang) * 4.6, 0.65), (math.cos(ang) * 4.6, math.sin(ang) * 4.6, 4.45), 0.22, m_pav_red, segments=10)
    pav.cylinder((0, 0, 4.45), (0, 0, 6.35), 6.8, m_pav_roof, segments=8, r2=0.45)
    for wy_t in np.linspace(1435.0, 1675.0, 14):
        ir_st.add_instance(rng.choice(tree_groups["willow"]), (56.0, float(wy_t), 0.12), rng.uniform(0, math.tau), 1.12)

    # (F) Curated Hero Street-View Vehicles & E-Mopeds at All 4 New Outer Camera Viewpoints!
    ir_st.category = "05_Beijing_StreetLife"
    outer_heroes = [
        # CAM_M01 Sanlitun Taikoo Li & Sanlitun SOHO (`sv_17` & `sv_18`): White Luxury SUV + Black Sedan + Taxi!
        ("car_cc0_white_suv", (-688.0, 2436.0, 0.0), 0.0),
        ("car_cc0_black_sedan", (-712.0, 2421.5, 0.0), math.pi),
        ("car_cc0_beijing_taxi", (-655.0, 2435.5, 0.0), 0.0),
        # CAM_M02 Parkview Green Glass Pyramid on Dongdaqiao Rd (`sv_19`): Blue-White Beijing EV Bus + Red SUV!
        ("bus_bj_double_ev", (-1063.5, 792.0, 0.0), math.pi * 0.5),
        ("car_cc0_red_suv", (-1059.0, 818.0, 0.0), math.pi * 0.5),
        # CAM_M03 Dawanglu Beijing SKP & China Central Place (`sv_21`): White SUV + Black Luxury Sedan + Beijing Taxi!
        ("car_cc0_white_suv", (1288.0, -258.0, 0.0), math.pi * 0.5),
        ("car_cc0_navy_luxury", (1273.5, -236.0, 0.0), -math.pi * 0.5),
        ("car_cc0_beijing_taxi", (1288.5, -218.0, 0.0), math.pi * 0.5),
        # CAM_M04 Shuangjing Bridge R&F Plaza & Landgent Center (`sv_24`!): Blue-White Bus + Silver Sedan + White SUV!
        ("bus_bj_double_ev", (-73.5, -1832.0, 0.0), math.pi * 0.5),
        ("car_cc0_silver_sedan", (-77.8, -1886.0, 0.0), math.pi * 0.5),
        ("car_cc0_white_suv", (-81.5, -1862.0, 0.0), math.pi * 0.5),
    ]
    for h_proto, h_pos, h_yaw in outer_heroes:
        if _safe_cam(h_pos[0], h_pos[1], 7.0):
            ir_st.add_instance(h_proto, h_pos, h_yaw, 1.0, tag="ground_traffic")

    # E-moped & shared-bike clusters outside Sanlitun SOHO (`sv_18`) and Landgent Center Shuangjing (`sv_24`!)
    emopeds = veh_groups.get("emopeds", ["emoped_meituan"])
    bikes = veh_groups.get("bikes", ["bike_yellow"])
    for k_e, ex_s in enumerate(np.arange(-738.0, -692.0, 1.8)):
        if _safe_cam(float(ex_s), 2404.0, 3.5):
            ir_st.add_instance(emopeds[k_e % len(emopeds)] if k_e % 2 == 0 else bikes[k_e % len(bikes)], (float(ex_s), 2404.0, 0.145), 0.2, 1.0)
    for k_e, ey_sj in enumerate(np.arange(-1932.0, -1896.0, 1.8)):
        if _safe_cam(-64.2, float(ey_sj), 3.5):
            ir_st.add_instance(emopeds[k_e % len(emopeds)], (-64.2, float(ey_sj), 0.145), 0.0, 1.0)

    return extra_bridge_cars
