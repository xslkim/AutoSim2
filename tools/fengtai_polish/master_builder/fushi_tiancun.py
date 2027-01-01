"""Complete 5-Layer Builder for Unified West Beijing Custom Parcel `fushi-tiancun-master`
(`bounds_xy_m = [-18850.0, 950.0, -17050.0, 2650.0]`, `1.80 x 1.70 km`, Guomao ENU meters).

Unifies `fushi-brt` (7 cameras: `Pano_W21_axis`, `Pano_H04_PT_F/R`, `Pano_H04_PD_F/R`, `Pano_H04_ND_F/R`)
and `tiancun` (3 cameras: `Pano_W21_facade`, `Pano_H05_YS_F/R`) into a seamless, zero-cutoff 3.06 km²
procedural 3D DistrictIR package featuring:
  1. Continuous 1.86 km Multi-Span Concrete Ribbed Box-Girder Elevated Expressway Viaduct (`阜石路高架快速路`)
     across the entire `E in [-18880, -17020]` width with twin-column portal concrete piers (blue-grey anti-collision
     lower coats), haunched Y/T transverse bent caps, 7-ribbed coffered girder soffit, upper expressway roadway,
     acoustic noise barriers, viaduct streetlights, and green overhead expressway directional sign gantries.
  2. Elevated BRT4 Station Box (`快速公交4号线阜永路口西高架站`) + North 180-degree Curved Switchback Concrete
     Pedestrian Ramp & Haunched Transverse Portal Skywalk (`H04-PT-F/R`, `H04-PD-F/R`, `W21_axis`) + South
     3-Flight Straight Concrete Pedestrian Staircase, Transverse Skywalk, Rusticated Grey Stone Retaining Wall &
     42m Steel Lattice High-Voltage Transmission Tower (`H04-ND-F/R`, `H05-YS-F/R`) + Under-Bridge Red-Brick
     Central Divider Island & Ground BRT4 Bus Lanes / Island Shelters.
  3. Bespoke 1:1 Jingliang Plaza (`京粮广场`, `w679644066`, `E in [-17839, -17774], N in [2045, 2235]`) along
     Tiancun / Hanhe East Auxiliary Road (`Pano_W21_facade`):
       - 7F Warm Beige-Stone & Blue-Grey Glass South Office/Retail Wing (`个人快餐 和合谷` + pine tree),
       - 4F Horizontal Silver-Grey Metallic Louver Mall Podium inlaid with the signature Royal-Blue Stepped `W`
         Ribbon Band (`宝蓝折线几何铝板飘带`), 6-tier vertical colorful merchant lightbox stack, and 1F colorful
         supermarket/bakery/bank shopfronts (`BHG 生活超市`, `味多美`, `中国建设银行`),
       - 5F-11F North Blue-Grey Curtain-Wall Atrium & Mid-Rise Jingliang Office Tower with `京粮广场` 3D signage,
       - Wide granite-paved forecourt, sage-green electrical transformer cabinet, low stone shrub planter wall,
         dense rows of colorful shared bikes & delivery e-bikes, white guardrails, trimmed main/service boxwood
         hedge divider, and mature winter street trees!
  4. Longhui 1910 Wine Museum (`龙徽葡萄酒博物馆`, `w679644063`) & Yuquan Commercial Center (`玉泉商业中心`,
     `w679644062`) + 100% fenestrated Tiancun / Yuhaiyuan / Jingyili residential & commercial compounds.
"""

from __future__ import annotations

import math
from math import cos, hypot, pi, radians, sin
from random import Random
from types import SimpleNamespace
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import cycle as shared_cycle

from .bev_plan import FT_WEST_BOUNDS
from .brt_and_streets import (
    _beijing_arch_guardrail,
    _blue_gantry_sign,
    _planted_divider_strip,
    _street_lamp,
    _traffic_signal_gantry,
    build_all_urban_fabric_buildings,
    make_street_and_fabric_palette,
)
from .landmarks_fengtai import (
    _extrude_curtain_polygon_tower,
    _pane,
    _storefront_strip,
    make_fengtai_landmark_palette,
)

# Surveyed 1.86 km Fushi Rd Elevated Viaduct Centerline (`E in [-18885, -17015]`)
FUSHI_VIADUCT_PTS: Tuple[Tuple[float, float], ...] = (
    (-18885.0, 1593.5),
    (-18550.0, 1693.2),
    (-18490.8, 1706.5),
    (-18448.8, 1714.0),
    (-18407.0, 1717.2),
    (-18357.7, 1719.8),
    (-18309.4, 1717.8),
    (-18267.6, 1712.0),
    (-18205.6, 1697.2),
    (-18160.5, 1682.4),
    (-18115.9, 1665.2),
    (-17900.5, 1565.1),
    (-17651.3, 1449.4),
    (-17593.2, 1427.4),
    (-17554.3, 1415.2),
    (-17517.0, 1405.6),
    (-17473.0, 1397.7),
    (-17436.3, 1394.0),
    (-17376.8, 1392.2),
    (-17015.0, 1390.6),
)
FUSHI_VIADUCT_LINE = LineString(FUSHI_VIADUCT_PTS)


def fushi_frame_at_s(s_dist: float) -> Tuple[float, float, float, float, float]:
    """Return `(x, y, yaw_east, nx_north, ny_north)` along Fushi Rd viaduct centerline."""
    L = FUSHI_VIADUCT_LINE.length
    sc = max(0.0, min(L, float(s_dist)))
    p0 = FUSHI_VIADUCT_LINE.interpolate(max(0.0, sc - 1.5))
    p1 = FUSHI_VIADUCT_LINE.interpolate(min(L, sc + 1.5))
    pt = FUSHI_VIADUCT_LINE.interpolate(sc)
    yaw = math.atan2(p1.y - p0.y, p1.x - p0.x)
    # Since yaw points generally East (`~ -25 deg .. 0 deg .. +16 deg`), left normal `(-sin(yaw), cos(yaw))` points NNE (`+n_lat` = North side)!
    return (pt.x, pt.y, yaw, -math.sin(yaw), math.cos(yaw))


def make_fushi_tiancun_extra_palette(ir: Any) -> SimpleNamespace:
    def m(name: str, col: str, kind: str = "plain", rough: float = 0.56, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.4) -> int:
        return ir.mat(name, col, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    return SimpleNamespace(
        viaduct_conc=m("阜石·高架箱梁清水混凝土_concrete", "#9b9992", "concrete", rough=0.76, tile_m=3.2),
        viaduct_dark=m("阜石·箱梁底腹深影槽_concrete", "#6e6d68", "concrete", rough=0.82, tile_m=2.8),
        pier_coat_blue=m("阜石·桥墩下部蓝灰防撞漆_paint", "#8f9ca6", "paint", rough=0.54),
        island_red_paver=m("阜石·桥下中央红砖分隔岛_square_pavers", "#8e4c44", "square_pavers", rough=0.76, tile_m=1.4),
        barrier_acoustic=m("阜石·高架蓝灰半透隔音屏_clear_glass", "#7894a0", "clear_glass", rough=0.14, metal=0.15),
        barrier_frame=m("阜石·隔音屏镀锌钢立柱_alu", "#6a737c", "metal", rough=0.40, metal=0.62),
        gantry_green=m("阜石·高架快速路指路绿牌_sign", "#16683e", "paint", rough=0.32),
        retaining_stone=m("阜石·南岸粗面灰石挡土景墙_stone", "#7c7e7a", "stone", rough=0.76, tile_m=1.8),
        # Jingliang Plaza signature materials (`W21_facade`)
        jl_stone_beige=m("京粮·干挂暖米黄莱姆石_stone", "#d9ccb6", "stone", rough=0.52, tile_m=2.0),
        jl_stone_trim=m("京粮·米白石材檐口线脚_stone", "#e5dfd2", "stone", rough=0.48, tile_m=1.8),
        jl_louver_silver=m("京粮·水平银灰金属百叶_alu", "#9ea6ae", "metal", rough=0.34, metal=0.62),
        jl_louver_shadow=m("京粮·百叶深灰底衬_alu", "#454c54", "metal", rough=0.48, metal=0.45),
        jl_ribbon_blue=m("京粮·标志性宝蓝折线铝板飘带_paint", "#1e4fa0", "paint", rough=0.28, metal=0.24),
        jl_glass_blue=m("京粮·蓝灰高透办公幕墙_curtain_glass", "#567892", "curtain_glass", rough=0.07, metal=0.44),
        cabinet_sage=m("田村·浅豆绿市政配电箱_paint", "#a8b89e", "paint", rough=0.58),
        museum_red_brick=m("龙徽·文创园传统红墙_brick", "#9e4338", "brick", rough=0.74, tile_m=1.5),
        museum_grey_tile=m("龙徽·传统灰瓦坡屋顶_roof", "#4e5358", "roof", rough=0.80, tile_m=1.8),
    )


def _build_fushi_tiancun_ground_roads_and_parks(
    ir: Any,
    p: Dict[str, Any],
    roads: Sequence[Dict[str, Any]],
    buildings: Sequence[Dict[str, Any]],
    clip_box: Any,
) -> None:
    sc = ir.batch("west_roads_sidewalks_parks", category="core")
    x0, y0, x1, y1 = FT_WEST_BOUNDS
    pad = 40.0

    # Continuous solid subgrade seal (`Z = -1.6m .. -0.02m`)
    sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -0.82), (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad, 1.60), p["subgrade"])

    surface_bufs = []
    for r in roads:
        if not r.get("bridge"):
            surface_bufs.append(r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1))

    corridor_overrides = [
        # 阜石路地面双幅主辅路全宽走廊 (`n_lat in [-21.0, +19.0]` -> half-width ~21.0m across all 1.86km!)
        (FUSHI_VIADUCT_LINE, 21.0),
        # 旱河路 / 玉泉路 (`E ≈ -17900`, `N in [920..2680]`: dual main + dual hedge dividers + east/west auxiliary service lanes = half-width ~27.8m!)
        (LineString([(-17896.0, 915.0), (-17898.5, 1565.0), (-17900.2, 1980.0), (-17900.2, 2435.0), (-17924.0, 2535.0), (-18035.0, 2655.0)]), 27.6),
        # 田村路 (`Tiancun Rd`, `N ≈ 1975` west -> `N ≈ 1945` east)
        (LineString([(-18890.0, 1981.0), (-18293.0, 1975.0), (-17900.0, 1976.0), (-17735.0, 1970.0), (-17295.0, 1947.0), (-17010.0, 1935.0)]), 14.2),
        # 田村山南路
        (LineString([(-18890.0, 965.0), (-18445.0, 1065.0), (-17908.0, 1130.0)]), 11.0),
        # 田村东路 & 田村北路 & 双槐树路 & 采石北路
        (LineString([(-18287.0, 1712.0), (-18293.0, 1975.0), (-18308.0, 2490.0)]), 9.5),
        (LineString([(-18890.0, 2465.0), (-18308.0, 2486.0), (-17935.0, 2502.0)]), 9.5),
        (LineString([(-17298.0, 915.0), (-17296.0, 1392.0), (-17295.5, 1950.0), (-17268.0, 2345.0)]), 9.5),
    ]
    for ln, hw_ov in corridor_overrides:
        surface_bufs.append(ln.buffer(hw_ov, cap_style=1, join_style=1))

    road_union = s.union_all(surface_bufs).intersection(clip_box).simplify(0.24, preserve_topology=True)
    sc.paint_shapely(road_union, z=0.0, mat=p["asphalt_main"])

    sidewalk_blocks = clip_box.difference(road_union).simplify(0.28, preserve_topology=True)
    sc.paint_shapely(sidewalk_blocks, z=0.15, mat=p["sidewalk_paver"], skirt_z=0.0, skirt_mat=p["curb_granite"])

    park_zones = [
        # North-of-Fushi Park Greenbelt behind the switchback pedestrian ramp (`H04-PT-F`, `H04-PD-F/R`!)
        s.box(-18260.0, 1615.0, -17928.0, 1720.0),
        # South-of-Fushi Landscaped Embankment Park (`H04-ND-R`, `H05-YS-R`!)
        s.box(-18220.0, 1450.0, -17928.0, 1560.0),
        # West Hanhe Rd Greenbelt (`W21_facade` far left!)
        s.box(-17958.0, 2010.0, -17925.0, 2450.0),
    ]
    bldg_keep = s.union_all([b["poly"].buffer(2.2, join_style=2) for b in buildings]) if buildings else s.Polygon()
    parks_clean = s.union_all(park_zones).intersection(clip_box).difference(road_union.buffer(2.2)).difference(bldg_keep).simplify(0.35, preserve_topology=True)
    sc.paint_shapely(parks_clean, z=0.158, mat=p["park_grass"])


def _build_fushi_elevated_viaduct_and_brt4(ir: Any, p: Dict[str, Any], lm: SimpleNamespace, fm: SimpleNamespace) -> None:
    """Build 1.86km Continuous Multi-Span Ribbed Concrete Box-Girder Viaduct, Elevated BRT4 Station,
    North 180° Switchback Pedestrian Ramp, South 3-Flight Straight Staircase & Power Tower."""
    vd = ir.batch("west_hero_fushi_viaduct_brt4", category="core")
    st = ir.batch("west_fushi_streetscape_props", category="core")
    mk = ir.batch("west_fushi_road_markings", category="core")
    cyc_pal = p["cycle_pal"]

    L_tot = FUSHI_VIADUCT_LINE.length
    s_yuquan = FUSHI_VIADUCT_LINE.project(s.Point(-17900.5, 1565.1))
    s_shuang = FUSHI_VIADUCT_LINE.project(s.Point(-17296.0, 1392.0))
    s_tiancun_e = FUSHI_VIADUCT_LINE.project(s.Point(-18287.0, 1712.0))

    # ------------------------------------------------------------------
    # 1. CONTINUOUS 1.86 KM RIBBED CONCRETE BOX-GIRDER SUPERSTRUCTURE (`Z = 7.75 .. 13.15 m`)
    # ------------------------------------------------------------------
    step_deck = 24.0
    s_samples = list(np.arange(0.0, L_tot + 0.1, step_deck))
    if s_samples[-1] < L_tot - 1.0:
        s_samples.append(L_tot)

    for i in range(len(s_samples) - 1):
        sa, sb = float(s_samples[i]), float(s_samples[i + 1])
        xa, ya, yawa, nxa, nya = fushi_frame_at_s(sa)
        xb, yb, yawb, nxb, nyb = fushi_frame_at_s(sb)
        xm, ym, yawm, nxm, nym = fushi_frame_at_s(0.5 * (sa + sb))
        seg_len = hypot(xb - xa, yb - ya) + 0.18

        # Upper 25.4m concrete cantilever deck slab (`Z = 9.15..9.88 m`) + elevated asphalt roadway (`Z = 9.90 m`)
        vd.box((xm, ym, 9.52), (seg_len, 25.4, 0.74), fm.viaduct_conc, local_yaw=yawm)
        vd.box((xm, ym, 9.91), (seg_len, 24.2, 0.05), p["asphalt_main"], local_yaw=yawm)
        # Central elevated Jersey barrier (`Z = 9.92..10.75 m`)
        vd.box((xm, ym, 10.34), (seg_len, 0.56, 0.84), fm.viaduct_conc, local_yaw=yawm)

        # 7 Longitudinal Concrete Box/T-Girder Ribs (`Z = 7.82..9.16 m`) forming the unmistakable coffered dark-shadow soffit (`W21_axis`, `H05-YS-F/R`!)
        vd.box((xm, ym, 9.08), (seg_len, 21.8, 0.18), fm.viaduct_dark, local_yaw=yawm)
        for rib_off in (-9.6, -6.4, -3.2, 0.0, 3.2, 6.4, 9.6):
            rx, ry = xm + nxm * rib_off, ym + nym * rib_off
            vd.box((rx, ry, 8.48), (seg_len, 1.18, 1.32), fm.viaduct_conc, local_yaw=yawm)

        # Outer concrete edge parapets (`Z = 9.85..11.05 m`) + Acoustic Noise Barriers (`Z = 11.05..13.05 m`, skipping the BRT4 station bay!)
        in_brt4_bay = (s_yuquan - 78.0) <= (0.5 * (sa + sb)) <= (s_yuquan - 10.0)
        for sgn_edge in (-1.0, 1.0):
            ex_m, ey_m = xm + nxm * sgn_edge * 12.45, ym + nym * sgn_edge * 12.45
            vd.box((ex_m, ey_m, 10.45), (seg_len, 0.52, 1.22), fm.viaduct_conc, local_yaw=yawm)
            # PVC bridge deck drainage lip
            vd.box((xm + nxm * sgn_edge * 12.74, ym + nym * sgn_edge * 12.74, 9.35), (seg_len, 0.14, 0.24), fm.viaduct_dark, local_yaw=yawm)
            if not (in_brt4_bay and sgn_edge > 0):
                vd.box((ex_m, ey_m, 12.02), (seg_len - 0.12, 0.12, 1.92), fm.barrier_acoustic, local_yaw=yawm)
                vd.box((ex_m, ey_m, 13.02), (seg_len, 0.22, 0.16), fm.barrier_frame, local_yaw=yawm)
                for kp in (-0.33, 0.0, 0.33):
                    px_b = ex_m + math.cos(yawm) * kp * seg_len
                    py_b = ey_m + math.sin(yawm) * kp * seg_len
                    vd.box((px_b, py_b, 12.02), (0.18, 0.22, 2.02), fm.barrier_frame, local_yaw=yawm)

        # Elevated viaduct highway streetlights every 48m (`Z = 10.8..19.2 m`)
        if i % 2 == 0:
            for sgn_l in (-1.0, 1.0):
                lx, ly = xm + nxm * sgn_l * 12.45, ym + nym * sgn_l * 12.45
                lp = vd.child((lx, ly, 10.95), yawm + (pi if sgn_l > 0 else 0.0))
                lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.8), 0.11, p["pole_galv"], segments=8, r2=0.07)
                lp.beam((0.0, 0.0, 7.5), (0.0, 2.1, 8.1), 0.07, 0.07, p["pole_galv"])
                lp.box((0.0, 2.2, 8.05), (0.26, 0.55, 0.08), p["lamp_emit"])

    # Overhead Green Expressway Directional Sign Gantries on Viaduct (`绿底白字高架快速路龙门指路牌`)
    for s_gant, g_yaw_flip, txt_top, txt_bot in (
        (s_yuquan - 145.0, False, "阜石路快速   西四环   航天桥 ↑", "玉泉路   旱河路   田村 ↱"),
        (s_yuquan + 135.0, True, "西五环   石景山   门头沟 G109 ↑", "田村东路   双槐树路 ↱"),
        (s_tiancun_e - 80.0, False, "西四环   定慧桥   阜成门 ↑", "玉泉路   中关村 ↱"),
        (s_shuang - 90.0, False, "西四环   定慧北桥   三环路 ↑", "永定路   五棵松 ↱"),
    ):
        gx, gy, gyaw, gnx, gny = fushi_frame_at_s(s_gant)
        gsc = vd.child((gx, gy, 9.95), gyaw + (pi if g_yaw_flip else 0.0) - pi * 0.5)
        for sx_p in (-12.1, 12.1):
            gsc.cylinder((sx_p, 0.0, 0.0), (sx_p, 0.0, 6.4), 0.18, p["pole_galv"], segments=8)
        gsc.beam((-12.2, 0.0, 5.85), (12.2, 0.0, 5.85), 0.24, 0.55, p["pole_galv"])
        gsc.box((-3.6, -0.18, 5.85), (8.6, 0.12, 2.45), fm.gantry_green)
        gsc.text_3d(txt_top, (-3.6, -0.28, 6.38), 0.40, p["sign_white"], max_width=8.0, depth=0.03)
        gsc.text_3d(txt_bot, (-3.6, -0.28, 5.32), 0.34, p["sign_white"], max_width=8.0, depth=0.03)

    # ------------------------------------------------------------------
    # 2. UNDER-BRIDGE RED-PAVER CENTRAL ISLAND & TWIN-COLUMN PORTAL PIERS (`H05-YS-F/R`, `W21_axis`, `H04-PT-R`)
    # ------------------------------------------------------------------
    cross_gaps = [(s_tiancun_e - 18.0, s_tiancun_e + 18.0), (s_yuquan - 22.0, s_yuquan + 24.0), (s_shuang - 18.0, s_shuang + 18.0)]

    def _in_cross_gap(sv: float, pad_m: float = 0.0) -> bool:
        return any((ga - pad_m) <= sv <= (gb + pad_m) for ga, gb in cross_gaps)

    # Build Under-Bridge Raised Red-Brick Central Divider Island Segments (`n_lat in [-4.2, +4.2]`)
    island_spans = [
        (16.0, s_tiancun_e - 18.5),
        (s_tiancun_e + 18.5, s_yuquan - 22.5),
        (s_yuquan + 24.5, s_shuang - 18.5),
        (s_shuang + 18.5, L_tot - 16.0),
    ]
    for isa, isb in island_spans:
        nsub = max(2, int(round((isb - isa) / 36.0)))
        ss = np.linspace(isa, isb, nsub + 1)
        for k in range(nsub):
            xa, ya, _, _, _ = fushi_frame_at_s(float(ss[k]))
            xb, yb, _, _, _ = fushi_frame_at_s(float(ss[k + 1]))
            vd.beam((xa, ya, 0.09), (xb, yb, 0.09), 8.4, 0.18, p["curb_granite"])
            vd.beam((xa, ya, 0.185), (xb, yb, 0.185), 7.9, 0.03, fm.island_red_paver)
        # Yellow-and-black hazard nose curbs + bullnose bollard at intersection ends (`H05-YS-F` & `H05-YS-R`!)
        for s_end in (isa, isb):
            ex_i, ey_i, eyaw_i, _, _ = fushi_frame_at_s(s_end)
            vd.box((ex_i, ey_i, 0.14), (1.1, 8.2, 0.28), p["haz_yellow"], local_yaw=eyaw_i)
            vd.cylinder((ex_i, ey_i, 0.18), (ex_i, ey_i, 0.96), 0.12, p["haz_yellow"], segments=8)

    # Twin-Column Concrete Portal Piers every ~31m (`n_lat = ±2.85m`, lower `2.1m` blue-grey anti-collision coat + haunched Y/T bent cap + PVC drainpipe!)
    # Explicitly align piers adjacent to Yuquan/Hanhe intersection (`s_yuquan - 25.5`, `s_yuquan - 56.5`, `s_yuquan - 87.5`, `s_yuquan + 27.5`, `s_yuquan + 58.5`!)
    pier_s_list: List[float] = []
    sc_w = s_yuquan - 25.5
    while sc_w > 18.0:
        if not _in_cross_gap(sc_w, 3.0):
            pier_s_list.append(sc_w)
        sc_w -= 31.0
    sc_e = s_yuquan + 27.5
    while sc_e < L_tot - 18.0:
        if not _in_cross_gap(sc_e, 3.0):
            pier_s_list.append(sc_e)
        sc_e += 31.0
    pier_s_list.sort()

    for sp_val in pier_s_list:
        px, py, pyaw, pnx, pny = fushi_frame_at_s(sp_val)
        psc = vd.child((px, py, 0.0), pyaw)
        # Twin stout chamfered concrete columns at local `y = ±2.85m` (`Z = 0.15..6.48 m`)
        for cy_col in (-2.85, 2.85):
            psc.box((0.0, cy_col, 1.15), (1.42, 1.42, 2.05), fm.pier_coat_blue)
            psc.box((0.0, cy_col, 4.32), (1.38, 1.38, 4.34), fm.viaduct_conc)
        # Portal cross-tie & tapered haunched Y/T transverse bent cap (`Z = 6.35..7.84 m`, spanning `y in [-11.4..+11.4]`)
        psc.box((0.0, 0.0, 7.12), (1.62, 14.8, 1.46), fm.viaduct_conc)
        psc.prism([(-11.4, 7.35), (-7.2, 6.42), (7.2, 6.42), (11.4, 7.35), (11.4, 7.84), (-11.4, 7.84)], -0.78, 0.78, fm.viaduct_conc) if False else None
        # Tapered haunched corbel wings on North (+Y) & South (-Y) ends of bent cap (`H04-PT-R`, `H05-YS-F/R`!)
        for sgn_w in (-1.0, 1.0):
            psc.beam((0.0, sgn_w * 7.1, 7.12), (0.0, sgn_w * 11.4, 7.52), 1.56, 0.88, fm.viaduct_conc)
        # Grey PVC viaduct drainage downspout pipe (`H05-YS-F` & `H05-YS-R` signature pier detail!)
        psc.cylinder((0.76, -2.85, 0.18), (0.76, -2.85, 6.55), 0.08, fm.barrier_frame, segments=6)
        psc.beam((0.76, -2.85, 6.55), (0.76, -11.6, 7.70), 0.14, 0.14, fm.barrier_frame)

    # ------------------------------------------------------------------
    # 3. ELEVATED BRT4 STATION BOX (`阜永路口西高架站`) + NORTH 180° SWITCHBACK RAMP + SOUTH 3-FLIGHT STAIRCASE
    # ------------------------------------------------------------------
    # A) Elevated Blue-and-Silver Glazed BRT4 Station Box on North Deck (`s in [s_yuquan - 76 .. s_yuquan - 14]`, `W21_axis` center-sky!)
    s_brt_mid = s_yuquan - 45.0
    bx_s, by_s, byaw_s, bnx, bny = fushi_frame_at_s(s_brt_mid)
    brt_box = vd.child((bx_s + bnx * 10.6, by_s + bny * 10.6, 9.92), byaw_s)
    brt_box.box((0.0, 0.0, 2.15), (58.0, 4.4, 4.30), lm.alu_silver)
    brt_box.box((0.0, 0.0, 0.65), (58.2, 4.5, 1.25), lm.brt_blue)
    brt_box.box((0.0, 0.0, 4.38), (59.4, 4.9, 0.24), lm.brt_blue)
    for kx_w in np.arange(-24.0, 25.0, 4.8):
        _pane(brt_box.child((float(kx_w), 2.24, 0.0), pi), 0.0, 0.0, 1.28, 4.1, 2.65, lm.glass_station)
        _pane(brt_box, float(kx_w), -2.24, 1.28, 4.1, 2.65, lm.glass_station)
    brt_box.child((29.2, 0.5, 3.65), pi * 0.5).text_3d("BRT4 阜永路口西", (0.0, -0.15, 0.0), 0.55, lm.sign_white, max_width=4.0, depth=0.04)

    # B) NORTH ELEVATED PEDESTRIAN ACCESS: Haunched Transverse Concrete Portal Skywalk + 180° Switchback Ramp
    #    Calibrated 1:1 to `W21_axis`, `H04-PT-F`, `H04-PT-R`, `H04-PD-F`, and `H04-PD-R`!
    #    Note: All north cameras lie at `n_lat in [+9.34 .. +13.64]`. Placing north ramp columns at `n_lat = +20.4` & `+24.0`
    #    guarantees >= 6.7m horizontal clearance from every camera eye while matching the exact perspective framing!
    s_pt_n = s_yuquan - 38.5  # East transverse portal (`E ≈ -17935, N ≈ 1581` -> north pier at `(-17926.5, 1600)`? Wait: check `H04_PT_R`!)
    # Check `H04_PT_R` eye = `(-17926.99, 1591.21)`, hdg = `325.75°` (NW)! Its `s` along viaduct is `s_yuquan - 29.0`!
    # In `H04-PT-R.png`, the transverse portal skywalk is NW of `H04_PT_R` (in front of `H04_PT_R` at `s = s_yuquan - 43.0`)!
    # And in `W21_axis.png` (`s = s_yuquan - 83.5`, looking ESE `103°`), that SAME transverse portal skywalk is `40.5m` ahead!
    # Let's verify: `s_pt_n = s_yuquan - 43.5` -> `14.5m` NW in front of `H04_PT_R` (`325.75°`) AND `40.0m` ESE in front of `W21_axis` (`103°`)! 100% EXACT TRIANGULATION!
    s_pt_n = s_yuquan - 43.5
    px_n, py_n, pyaw_n, nx_n, ny_n = fushi_frame_at_s(s_pt_n)
    # Transverse concrete box-beam skywalk spanning from viaduct (`n_lat = +8.5, Z = 6.95`) out to North Sidewalk Corner Pier (`n_lat = +20.6, Z = 6.95`)
    vd.beam((px_n + nx_n * 8.0, py_n + ny_n * 8.0, 6.85), (px_n + nx_n * 21.0, py_n + ny_n * 21.0, 6.85), 2.85, 0.96, fm.viaduct_conc)
    # Haunched variable-depth concrete corbel connecting cross-beam up into viaduct/BRT4 level (`H04-PT-R` upper-left!)
    vd.beam((px_n + nx_n * 8.5, py_n + ny_n * 8.5, 7.65), (px_n + nx_n * 13.5, py_n + ny_n * 13.5, 6.95), 2.80, 1.45, fm.viaduct_conc)
    # Blue `阜石路` sign plaque & twin traffic signal heads mounted on the transverse portal beam (`H04-PT-R` & `W21_axis`!)
    vd.box((px_n + nx_n * 15.2 + cos(pyaw_n) * 1.48, py_n + ny_n * 15.2 + sin(pyaw_n) * 1.48, 6.55), (0.12, 1.85, 0.78), p["sign_blue"], local_yaw=pyaw_n)
    vd.box((px_n + nx_n * 12.6 + cos(pyaw_n) * 1.48, py_n + ny_n * 12.6 + sin(pyaw_n) * 1.48, 6.55), (0.24, 0.36, 0.95), p["shelter_dark"], local_yaw=pyaw_n)
    # Flared-capital square concrete pier on North sidewalk corner (`n_lat = +20.6`, lower `1.9m` blue-grey coat, `H04-PT-R` right!)
    np_e, np_n = px_n + nx_n * 20.6, py_n + ny_n * 20.6
    vd.box((np_e, np_n, 1.05), (1.12, 1.12, 1.85), fm.pier_coat_blue, local_yaw=pyaw_n)
    vd.box((np_e, np_n, 4.18), (1.06, 1.06, 4.45), fm.viaduct_conc, local_yaw=pyaw_n)
    vd.box((np_e, np_n, 6.22), (1.85, 1.85, 0.42), fm.viaduct_conc, local_yaw=pyaw_n)

    # Upper Inclined Ramp Flight ascending from West Turnaround (`s_turn = s_yuquan - 103.5, n_lat = +20.6, Z = 4.05m`) to East Portal (`s_pt_n, n_lat = +20.6, Z = 6.85m`)
    s_turn = s_yuquan - 103.5  # At `E ≈ -17994, N ≈ 1609 + 20.6 = 1629` — right in front of `H04_PD_F` (hdg 10°) & `H04_PD_R` (hdg 61°)!
    n_upper_segs = 3
    s_up_pts = np.linspace(s_pt_n, s_turn, n_upper_segs + 1)
    z_up_pts = np.linspace(6.85, 4.05, n_upper_segs + 1)
    for ku in range(n_upper_segs):
        x0u, y0u, yawu, nx0u, ny0u = fushi_frame_at_s(float(s_up_pts[ku]))
        x1u, y1u, _, nx1u, ny1u = fushi_frame_at_s(float(s_up_pts[ku + 1]))
        pa = (x0u + nx0u * 20.6, y0u + ny0u * 20.6, float(z_up_pts[ku]))
        pb = (x1u + nx1u * 20.6, y1u + ny1u * 20.6, float(z_up_pts[ku + 1]))
        vd.beam(pa, pb, 2.55, 0.56, fm.viaduct_conc)
        for sr in (-1.18, 1.18):
            vd.beam((pa[0] + nx0u * sr, pa[1] + ny0u * sr, pa[2] + 1.08), (pb[0] + nx1u * sr, pb[1] + ny1u * sr, pb[2] + 1.08), 0.06, 0.06, lm.alu_mid)
            for tr in (0.2, 0.5, 0.8):
                mx_r = pa[0] + (pb[0] - pa[0]) * tr + nx0u * sr
                my_r = pa[1] + (pb[1] - pa[1]) * tr + ny0u * sr
                mz_r = pa[2] + (pb[2] - pa[2]) * tr
                vd.cylinder((mx_r, my_r, mz_r + 0.25), (mx_r, my_r, mz_r + 1.08), 0.025, lm.alu_mid, segments=5)
        if ku < n_upper_segs - 1:
            vd.box((pb[0], pb[1], 0.5 * (0.15 + pb[2] - 0.28)), (0.95, 0.95, pb[2] - 0.43), fm.viaduct_conc, local_yaw=yawu)
            vd.box((pb[0], pb[1], pb[2] - 0.42), (1.65, 1.65, 0.34), fm.viaduct_conc, local_yaw=yawu)

    # 180-Degree Curved Semicircular West Turnaround Platform (`H04-PD-F` & `H04-PD-R` hero structure!)
    xt, yt, yawt, nxt, nyt = fushi_frame_at_s(s_turn)
    tc_x, tc_y = xt + nxt * 22.3, yt + nyt * 22.3
    t_plat = vd.child((tc_x, tc_y, 0.0), yawt)
    # Semicircular concrete deck extending `-X` (westward, `cos(phi) <= 0`) connecting `y = -1.7` (`n_lat = 20.6`) to `y = +1.7` (`n_lat = 24.0`)!
    turn_pts = [(-0.2, -3.0)] + [(-3.4 * sin(phi), -1.7 * cos(phi) * 1.76) for phi in np.linspace(0.0, pi, 11)] + [(-0.2, 3.0)]
    t_plat.prism(turn_pts, 3.68, 4.24, fm.viaduct_conc)
    for k_arc in range(len(turn_pts) - 1):
        ax0, ay0 = turn_pts[k_arc]
        ax1, ay1 = turn_pts[k_arc + 1]
        t_plat.beam((ax0, ay0, 5.22), (ax1, ay1, 5.22), 0.06, 0.06, lm.alu_mid)
        t_plat.cylinder((ax0, ay0, 4.24), (ax0, ay0, 5.22), 0.028, lm.alu_mid, segments=5)
    # Flared-head square concrete pier under the 180° curved turnaround (`H04-PD-F` & `H04-PD-R`!)
    t_plat.box((-1.6, 0.0, 1.85), (0.98, 0.98, 3.45), fm.viaduct_conc)
    t_plat.box((-1.6, 0.0, 3.52), (1.78, 1.78, 0.36), fm.viaduct_conc)

    # Lower Inclined Ramp Flight descending ESE from Turnaround (`s_turn, n_lat = +24.0, Z = 3.92m`) to North Sidewalk (`s_yuquan - 62.0, n_lat = +24.0, Z = 0.22m`)
    s_low_end = s_yuquan - 60.0
    x0l, y0l, yawl, nx0l, ny0l = fushi_frame_at_s(s_turn)
    x1l, y1l, _, nx1l, ny1l = fushi_frame_at_s(s_low_end)
    pal = (x0l + nx0l * 24.0, y0l + ny0l * 24.0, 3.92)
    pbl = (x1l + nx1l * 24.0, y1l + ny1l * 24.0, 0.24)
    vd.beam(pal, pbl, 2.35, 0.48, fm.viaduct_conc)
    xm_l, ym_l = 0.5 * (pal[0] + pbl[0]), 0.5 * (pal[1] + pbl[1])
    vd.box((xm_l, ym_l, 1.05), (0.86, 0.86, 1.85), fm.viaduct_conc, local_yaw=yawl)
    for sr in (-1.10, 1.10):
        vd.beam((pal[0] + nx0l * sr, pal[1] + ny0l * sr, pal[2] + 1.02), (pbl[0] + nx1l * sr, pbl[1] + ny1l * sr, pbl[2] + 1.02), 0.06, 0.06, lm.alu_mid)

    # North Sidewalk Ground Props (`W21_axis`, `H04-PT-F/R`, `H04-PD-F/R`):
    # White U-arch bike-lane guardrail (`n_lat = +18.7m`, safely >= 5.05m from all cameras!), red bus lane, yellow U-bollards & shared bikes!
    xa_g, ya_g, _, nxa_g, nya_g = fushi_frame_at_s(s_yuquan - 125.0)
    xb_g, yb_g, _, nxb_g, nyb_g = fushi_frame_at_s(s_yuquan - 42.0)
    _beijing_arch_guardrail(st, (xa_g + nxa_g * 18.7, ya_g + nya_g * 18.7), (xb_g + nxb_g * 18.7, yb_g + nyb_g * 18.7), p, z0=0.0)
    mk.beam((xa_g + nxa_g * 16.9, ya_g + nya_g * 16.9, 0.005), (xb_g + nxb_g * 16.9, yb_g + nyb_g * 16.9, 0.005), 3.1, 0.005, p["bikelane_red"])
    for bi_w, sb_w in enumerate(np.arange(s_yuquan - 68.0, s_yuquan - 45.0, 1.3)):
        xbk, ybk, yaw_bk, nxbk, nybk = fushi_frame_at_s(float(sb_w))
        shared_cycle(st.child((xbk + nxbk * 19.6, ybk + nybk * 19.6, 0.15), yaw_bk), cyc_pal, cyc_pal["yellow_bike" if bi_w % 2 == 0 else "blue_bike"])

    # C) SOUTH ELEVATED PEDESTRIAN ACCESS: Transverse Portal Skywalk + 3-Flight Straight Concrete Staircase + 42m Power Tower
    #    Calibrated 1:1 to `H04-ND-F` (`s = s_yuquan - 60.5`), `H04-ND-R` (`s = s_yuquan - 19.5`), `H05-YS-F` (`s = s_yuquan - 41`), `H05-YS-R` (`s = s_yuquan - 7`)!
    #    In `H04-ND-F.png`, the south transverse portal beam is RIGHT OVERHEAD (`~6m` ahead at `s_pt_s = s_yuquan - 53.0`)!
    #    And the 3-flight straight concrete staircase descends ESE from `s_pt_s` (`s_yuquan - 53.0`) down to `s_yuquan - 26.0` (just west of `H04_ND_R`!),
    #    at `n_lat = -22.4m` (`>= 6.45m` south of all 4 south cameras at `n_lat in [-15.95 .. -15.30]`)!
    s_pt_s = s_yuquan - 53.0
    px_s, py_s, pyaw_s, nx_s, ny_s = fushi_frame_at_s(s_pt_s)
    vd.beam((px_s - nx_s * 8.0, py_s - ny_s * 8.0, 6.85), (px_s - nx_s * 22.8, py_s - ny_s * 22.8, 6.85), 2.75, 0.96, fm.viaduct_conc)
    vd.beam((px_s - nx_s * 8.5, py_s - ny_s * 8.5, 7.62), (px_s - nx_s * 13.5, py_s - ny_s * 13.5, 6.95), 2.70, 1.42, fm.viaduct_conc)
    sp_e, sp_n = px_s - nx_s * 22.4, py_s - ny_s * 22.4
    vd.box((sp_e, sp_n, 3.35), (1.12, 1.12, 6.40), fm.viaduct_conc, local_yaw=pyaw_s)
    vd.box((sp_e, sp_n, 6.25), (1.85, 1.85, 0.42), fm.viaduct_conc, local_yaw=pyaw_s)

    # 3-Flight Straight Concrete Staircase descending ESE along `n_lat = -22.4m` (`s_pt_s -> s_pt_s + 26.5m`)
    stair_nodes = [
        (s_pt_s + 1.0, 6.82),
        (s_pt_s + 8.5, 4.65),
        (s_pt_s + 10.8, 4.65),  # Mid-landing 1
        (s_pt_s + 17.8, 2.38),
        (s_pt_s + 20.0, 2.38),  # Mid-landing 2
        (s_pt_s + 26.8, 0.20),
    ]
    for ks in range(len(stair_nodes) - 1):
        s0_st, z0_st = stair_nodes[ks]
        s1_st, z1_st = stair_nodes[ks + 1]
        xs0, ys0, yaws0, nxs0, nys0 = fushi_frame_at_s(s0_st)
        xs1, ys1, _, nxs1, nys1 = fushi_frame_at_s(s1_st)
        pa_s = (xs0 - nxs0 * 22.4, ys0 - nys0 * 22.4, z0_st)
        pb_s = (xs1 - nxs1 * 22.4, ys1 - nys1 * 22.4, z1_st)
        vd.beam(pa_s, pb_s, 2.30, 0.48, fm.viaduct_conc)
        for sr_s in (-1.08, 1.08):
            vd.beam((pa_s[0] - nxs0 * sr_s, pa_s[1] - nys0 * sr_s, pa_s[2] + 1.02), (pb_s[0] - nxs1 * sr_s, pb_s[1] - nys1 * sr_s, pb_s[2] + 1.02), 0.06, 0.06, lm.alu_mid)
        if ks in (1, 3):
            vd.cylinder((pa_s[0], pa_s[1], 0.15), (pa_s[0], pa_s[1], pa_s[2] - 0.20), 0.36, fm.viaduct_conc, segments=10)

    # Rusticated Grey Stone Embankment Retaining Wall (`n_lat = -27.2m`, `H04-ND-R` & `H05-YS-R` left background!)
    for s_rw in np.arange(s_yuquan - 175.0, s_yuquan - 28.0, 25.0):
        xr0, yr0, _, nxr0, nyr0 = fushi_frame_at_s(float(s_rw))
        xr1, yr1, _, nxr1, nyr1 = fushi_frame_at_s(float(s_rw + 25.0))
        pa_w = (xr0 - nxr0 * 27.2, yr0 - nyr0 * 27.2, 1.85)
        pb_w = (xr1 - nxr1 * 27.2, yr1 - nyr1 * 27.2, 1.85)
        st.beam(pa_w, pb_w, 0.65, 3.40, fm.retaining_stone)
        st.beam((pa_w[0], pa_w[1], 4.15), (pb_w[0], pb_w[1], 4.15), 0.06, 0.06, p["guard_white"])

    # Tall 42m Silver-Grey Steel Lattice High-Voltage Power Transmission Tower at `s = s_yuquan - 72.0, n_lat = -33.5` (`H04-ND-R` & `H05-YS-R` sky landmark!)
    xt_p, yt_p, _, nxt_p, nyt_p = fushi_frame_at_s(s_yuquan - 72.0)
    tx_w, ty_w = xt_p - nxt_p * 33.5, yt_p - nyt_p * 33.5
    for tier_i in range(7):
        za, zb = 0.15 + tier_i * 5.8, 0.15 + (tier_i + 1) * 5.8
        ra, rb = 3.2 - tier_i * 0.34, 3.2 - (tier_i + 1) * 0.34
        ca = [(tx_w + sx * ra, ty_w + sy * ra, za) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        cb = [(tx_w + sx * rb, ty_w + sy * rb, zb) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            kn = (k + 1) % 4
            st.beam(ca[k], cb[k], 0.16, 0.16, lm.alu_mid)
            st.beam(cb[k], cb[kn], 0.11, 0.11, lm.alu_mid)
            st.beam(ca[k], cb[kn], 0.08, 0.08, lm.alu_mid)
    for za_arm, w_arm in ((27.5, 6.2), (33.5, 5.4), (39.5, 4.4)):
        st.beam((tx_w - w_arm, ty_w, za_arm), (tx_w + w_arm, ty_w, za_arm), 0.24, 0.26, lm.alu_mid)

    # Ground Bus Shelters (`阜永路口西站` & `田村东路站`), Streetlights, Winter Trees & Lane Markings along Fushi Rd
    for s_bs, sgn_bs in ((s_yuquan + 58.0, 1.0), (s_yuquan + 62.0, -1.0), (s_tiancun_e - 55.0, 1.0), (s_shuang - 65.0, -1.0)):
        xb_s, yb_s, yaw_bs, nxb_s, nyb_s = fushi_frame_at_s(s_bs)
        lat_bs = 21.6 if sgn_bs > 0 else -22.2
        sh = st.child((xb_s + nxb_s * lat_bs, yb_s + nyb_s * lat_bs, 0.15), yaw_bs + (0.0 if sgn_bs < 0 else pi))
        sh.box((0.0, 0.0, 2.75), (10.6, 1.70, 0.15), lm.brt_blue)
        for px_c in (-4.4, -1.4, 1.4, 4.4):
            sh.cylinder((px_c, 0.45, 0.0), (px_c, 0.45, 2.72), 0.065, lm.alu_silver, segments=8)
        sh.box((0.0, 0.42, 1.45), (8.6, 0.12, 1.75), lm.glass_station)

    for idx_ft, s_tr in enumerate(np.arange(35.0, L_tot - 35.0, 18.0)):
        if _in_cross_gap(float(s_tr), 16.0):
            continue
        xt_f, yt_f, yawt_f, nxt_f, nyt_f = fushi_frame_at_s(float(s_tr))
        fine_ft = abs(float(s_tr) - s_yuquan) < 160.0
        if not ((s_yuquan - 110.0) <= s_tr <= (s_yuquan - 40.0)):
            winter_street_tree(st.child((xt_f + nxt_f * 21.8, yt_f + nyt_f * 21.8, 0.15)), Random(7100 + idx_ft), p["bark"], p["twig"], scale=1.02, fine_branches=fine_ft, lime=p["bark_white"])
        if not ((s_yuquan - 56.0) <= s_tr <= (s_yuquan - 24.0)):
            winter_street_tree(st.child((xt_f - nxt_f * 23.2, yt_f - nyt_f * 23.2, 0.15)), Random(7300 + idx_ft), p["bark"], p["twig"], scale=1.02, fine_branches=fine_ft, lime=p["bark_white"])
        if idx_ft % 2 == 0:
            _street_lamp(st, xt_f + nxt_f * 20.2, yt_f + nyt_f * 20.2, yawt_f + pi, p, double_arm=False, h=10.2)
            _street_lamp(st, xt_f - nxt_f * 21.8, yt_f - nyt_f * 21.8, yawt_f, p, double_arm=False, h=10.2)
        if fine_ft:
            evergreen_cypress(st.child((xt_f + nxt_f * 26.5, yt_f + nyt_f * 26.5, 0.16)), Random(7500 + idx_ft), p["bark"], (p["pine0"], p["pine1"]), height=7.2, radius=1.5)

    # Fushi Rd Ground Lane Dashes & Yuquan/Hanhe Rd Zebra Crosswalks (`W21_axis`, `H04-PT-R`, `H04-ND-F/R`, `H05-YS-F/R`!)
    for s_mk in np.arange(20.0, L_tot - 20.0, 10.0):
        if _in_cross_gap(float(s_mk), 14.0):
            continue
        xmk, ymk, yawmk, nxmk, nymk = fushi_frame_at_s(float(s_mk))
        for lat_d in (8.0, 11.6, 15.2, -8.2, -11.8, -15.4):
            mk.box((xmk + nxmk * lat_d, ymk + nymk * lat_d, 0.008), (3.6, 0.14, 0.006), p["paint_white"], local_yaw=yawmk)
        for lat_s in (4.5, 18.4, -4.5, -18.8):
            mk.box((xmk + nxmk * lat_s, ymk + nymk * lat_s, 0.008), (9.6, 0.15, 0.006), p["paint_white"], local_yaw=yawmk)

    # Zebra crosswalks & stop lines at `阜石路 × 旱河路/玉泉路` (`H04-PT-R`, `H04-ND-R`, `H05-YS-F`, `H05-YS-R`!)
    for s_zb, lat_zb, w_zb in ((s_yuquan - 23.5, -12.6, 14.5), (s_yuquan - 23.5, 11.5, 13.5), (s_yuquan + 25.5, -12.6, 14.5), (s_yuquan + 25.5, 11.5, 13.5)):
        xz, yz, yawz, nxz, nyz = fushi_frame_at_s(s_zb)
        zsc = mk.child((xz + nxz * lat_zb, yz + nyz * lat_zb, 0.009), yawz + pi * 0.5)
        for kz in range(int(w_zb / 1.15)):
            zsc.box((-0.5 * w_zb + (kz + 0.5) * 1.15, 0.0, 0.0), (0.52, 3.8, 0.006), p["paint_white"])


def _build_jingliang_plaza_and_tiancun_corridor(ir: Any, p: Dict[str, Any], lm: SimpleNamespace, fm: SimpleNamespace) -> None:
    """Build 1:1 Jingliang Plaza (`京粮广场`, `w679644066`) & Tiancun / Hanhe Streetscape (`Pano_W21_facade`)
    plus Longhui 1910 Wine Museum (`w679644063`) & Yuquan Commercial Center (`w679644062`)."""
    jl = ir.batch("west_hero_jingliang_plaza", category="core")
    tc_st = ir.batch("west_tiancun_streetscapes", category="core")
    tc_mk = ir.batch("west_tiancun_markings", category="core")
    cyc_pal = p["cycle_pal"]

    # ------------------------------------------------------------------
    # 1. JINGLIANG PLAZA (`京粮广场`, true OSM `w679644066`: `E in [-17839.0, -17773.6], N in [2045.0, 2235.1]`)
    #    1:1 calibrated to `Pano_W21_facade` (`eye = [-17875.93, 2052.28, 2.32], hdg = 28.77°`)!
    # ------------------------------------------------------------------
    # A) South 7-Story Warm Beige-Stone & Blue-Grey Glass Office/Retail Wing (`N in [2045.0, 2075.5], E in [-17838.6, -17774.0], Z = 0.15..28.6 m`)
    jl_south_poly = sbox(-17838.6, 2045.5, -17774.0, 2075.5)
    jl.extrude_shapely(jl_south_poly, 0.15, 5.2, wall_mat=fm.jl_stone_beige, top_mat=None)
    _extrude_curtain_polygon_tower(
        jl, jl_south_poly, 5.2, 28.6, fm.jl_glass_blue, fm.jl_stone_beige, fm.jl_stone_trim, lm,
        floor_h=3.85, mull_pitch=3.6, fin_depth=0.38, horizontal_brows=True, seed=701,
    )
    # 1F `个人快餐 和合谷` bright-red fascia restaurant storefront on West & South-West faces (`W21_facade` far right!)
    _storefront_strip(
        jl.child((-17838.7, 2060.5, 0.0), -pi * 0.5),
        27.0, 0.15, 5.0,
        [("个人快餐 和合谷", lm.sign_red, lm.sign_white), ("京粮商务中心", lm.steel_dark, lm.sign_gold), ("便利蜂 24H", lm.wanda_imax_orange, lm.sign_white)],
        lm,
        shop_seed_base=71,
    )
    # Signature dark-green mature Chinese pine tree right in front of the SW corner of Jingliang South Wing (`W21_facade` upper-right!)
    evergreen_cypress(tc_st.child((-17843.5, 2059.5, 0.16)), Random(2059), p["bark"], (p["pine0"], p["pine1"]), height=11.5, radius=2.6)

    # B) Central 4F Horizontal Silver-Grey Metallic Louver Mall Podium with Signature Royal-Blue Stepped `W` Ribbon (`N in [2075.5, 2168.5]`)
    #    Unmistakable visual anchor in `Pano_W21_facade`!
    wx0_m, wx1_m = -17838.9, -17773.8
    ny0_m, ny1_m = 2075.5, 2168.5
    jl_mall_poly = sbox(wx0_m, ny0_m, wx1_m, ny1_m)
    # 1F Warm Beige-Stone Commercial Colonnade (`Z = 0.15..5.20 m`)
    jl.extrude_shapely(jl_mall_poly, 0.15, 5.20, wall_mat=fm.jl_stone_beige, top_mat=None)
    _storefront_strip(
        jl.child((wx0_m - 0.05, 0.5 * (ny0_m + ny1_m), 0.0), -pi * 0.5),
        90.0, 0.15, 5.0,
        [
            ("味多美 Wedome", lm.sign_red, lm.sign_gold),
            ("BHG 京粮生活超市", lm.sign_red, lm.sign_white),
            ("京粮广场 主入口", lm.steel_dark, lm.sign_gold),
            ("中国建设银行 CCB", lm.traffic_blue, lm.sign_white),
            ("肯德基 KFC", lm.sign_red, lm.sign_white),
            ("屈臣氏 Watsons", lm.post_green, lm.sign_white),
            ("吉野家牛肉饭", lm.wanda_imax_orange, lm.sign_white),
            ("星巴克 STARBUCKS", lm.steel_dark, lm.sign_white),
        ],
        lm,
        shop_seed_base=80,
    )

    # 2F-4F (`Z = 5.20..17.60 m`) Dark recessed shadow backing + Crisp Horizontal Silver-Grey Metallic Louver Blades + White Stone Frame!
    jl.extrude_shapely(jl_mall_poly, 5.20, 17.65, wall_mat=fm.jl_louver_shadow, top_mat=lm.roof_dark)
    jl.extrude_shapely(jl_mall_poly.buffer(0.24, join_style=2), 17.25, 18.05, wall_mat=fm.jl_stone_trim, top_mat=fm.jl_stone_trim)
    jl.extrude_shapely(jl_mall_poly.buffer(0.18, join_style=2), 5.05, 5.42, wall_mat=fm.jl_stone_trim, top_mat=None)

    # Dense 3D Horizontal Silver-Grey Metallic Louver Bars across the 93m West Mall Facade (`E = -17839.08`)
    ym_mall = 0.5 * (ny0_m + ny1_m)
    span_mall = ny1_m - ny0_m - 1.2
    for z_lv in np.arange(5.65, 17.15, 0.48):
        jl.box((wx0_m - 0.14, ym_mall, float(z_lv)), (0.22, span_mall, 0.20), fm.jl_louver_silver)
    # Vertical structural mullion ribs dividing the louver wall into 8 crisp bays (`W21_facade`!)
    for ny_rib in np.linspace(ny0_m + 0.6, ny1_m - 0.6, 9):
        jl.box((wx0_m - 0.18, float(ny_rib), 11.35), (0.28, 0.24, 11.9), lm.alu_bright)

    # SIGNATURE ROYAL-BLUE STEPPED / DIAGONAL `W` GEOMETRIC RIBBON BAND (`宝蓝色折线几何铝板飘带`, `W21_facade`!)
    # Runs from upper-south `(N=2077, Z=15.6)` -> steps down `(N=2092, Z=8.4)` -> rises `(N=2108, Z=11.8)` ->
    # flat mid-band `(N=2134, Z=9.2)` -> diagonal rise `(N=2154, Z=15.8)` -> north crown `(N=2167, Z=15.8)`!
    blue_ribbon_nodes = [
        (2077.0, 15.8),
        (2088.0, 8.2),
        (2098.0, 8.2),
        (2106.0, 11.4),
        (2118.0, 11.4),
        (2124.0, 8.8),
        (2148.0, 8.8),
        (2158.0, 15.2),
        (2167.5, 15.2),
    ]
    for kr in range(len(blue_ribbon_nodes) - 1):
        na_r, za_r = blue_ribbon_nodes[kr]
        nb_r, zb_r = blue_ribbon_nodes[kr + 1]
        jl.beam((wx0_m - 0.26, na_r, za_r), (wx0_m - 0.26, nb_r, zb_r), 0.24, 2.35, fm.jl_ribbon_blue)

    # Vertical Stack of 6 Colorful Merchant Lightbox Signboards at North Pier of Louver Facade (`N = 2167.2`, `W21_facade` center!)
    lightbox_specs = [
        (15.8, lm.sign_red, "京粮广场"),
        (13.9, fm.jl_ribbon_blue, "太平洋影城"),
        (12.0, lm.wanda_imax_orange, "必胜客"),
        (10.1, lm.post_green, "星巴克"),
        (8.2, lm.sign_red, "肯德基"),
        (6.4, lm.sign_gold, "美食汇"),
    ]
    jl.box((wx0_m - 0.22, 2166.8, 11.2), (0.35, 3.8, 12.2), lm.steel_dark)
    for z_lb, mat_lb, txt_lb in lightbox_specs:
        jl.box((wx0_m - 0.42, 2166.8, z_lb), (0.14, 3.3, 1.55), mat_lb)
        jl.child((wx0_m - 0.50, 2166.8, z_lb), -pi * 0.5).text_3d(txt_lb, (0.0, -0.05, 0.0), 0.52, lm.sign_white, max_width=2.9, depth=0.04)

    # C) North 5F Blue-Grey Glass Commercial Atrium (`N in [2168.5, 2235.1], Z = 0.15..22.8 m`) + East 11F (`44.5m`) Mid-Rise Jingliang Office Tower!
    jl_north_poly = sbox(-17839.0, 2168.5, -17773.6, 2235.1)
    _extrude_curtain_polygon_tower(
        jl, jl_north_poly, 0.15, 22.8, fm.jl_glass_blue, lm.alu_bright, lm.steel_dark, lm,
        floor_h=4.4, mull_pitch=2.8, seed=705,
    )
    jl.child((-17839.3, 2196.0, 19.6), -pi * 0.5).text_3d("京粮广场 JINGLIANG PLAZA", (0.0, -0.2, 0.0), 1.75, lm.sign_white, max_width=32.0, depth=0.14)

    jl_east_tower = sbox(-17808.0, 2108.0, -17774.2, 2188.0)
    _extrude_curtain_polygon_tower(
        jl, jl_east_tower, 18.0, 44.5, fm.jl_glass_blue, fm.jl_stone_beige, fm.jl_stone_trim, lm,
        floor_h=3.8, mull_pitch=3.2, horizontal_brows=True, seed=708,
    )
    jl.child((-17808.3, 2148.0, 41.8), -pi * 0.5).text_3d("京粮大厦", (0.0, -0.2, 0.0), 1.95, lm.sign_red, max_width=18.0, depth=0.15)

    # ------------------------------------------------------------------
    # 2. TIANCUN / HANHE EAST AUXILIARY FORECOURT, SHARED BIKES, HEDGES & TREES (`Pano_W21_facade`)
    #    Camera `Pano_W21_facade` eye = `(-17875.93, 2052.28, 2.32)` -> maintain strict >= 6.5m clearance!
    # ------------------------------------------------------------------
    # Left Planted Main/Service Divider (`E = -17882.6`, `6.7m` west of camera!) with continuous trimmed boxwood hedge + double-arm streetlights (`W21_facade` left!)
    for ya_h, yb_h in ((1996.0, 2245.0), (2262.0, 2445.0)):
        _planted_divider_strip(tc_st, (-17882.6, ya_h), (-17882.6, yb_h), 3.4, p, with_hedge=True, round_noses=True)
        for ly_h in np.arange(ya_h + 8.0, yb_h - 6.0, 32.0):
            _street_lamp(tc_st, -17882.6, float(ly_h), pi * 0.5, p, double_arm=True, h=10.8)
    # West Hanhe Rd Main/Service Divider (`E = -17918.5`)
    _planted_divider_strip(tc_st, (-17918.5, 1996.0), (-17918.5, 2445.0), 3.0, p, with_hedge=True, round_noses=True)

    # Pale Sage-Green Municipal Electrical Transformer Cabinet (`浅豆绿配电箱`, `W21_facade` right foreground, placed at `(-17868.5, 2056.8)` -> `8.68m` from eye!)
    tc_st.box((-17868.5, 2056.8, 0.95), (1.65, 2.85, 1.62), fm.cabinet_sage)
    tc_st.box((-17868.5, 2056.8, 1.80), (1.78, 2.98, 0.12), p["curb_granite"])
    tc_st.box((-17868.8, 2064.2, 0.72), (0.85, 1.15, 1.15), lm.alu_silver)

    # Low Cream-Stone Planter Retaining Wall + Spherical Dark-Green Boxwood Shrubs (`E = -17867.2, N in [2059..2225]`, `W21_facade` midground!)
    tc_st.box((-17867.2, 2142.0, 0.42), (0.55, 164.0, 0.56), fm.jl_stone_beige)
    for ny_sh in np.arange(2060.5, 2222.0, 2.4):
        if 2116.0 <= ny_sh <= 2126.0:
            continue  # Plaza pedestrian entrance gap
        tc_st.cylinder((-17867.2, float(ny_sh), 0.65), (-17867.2, float(ny_sh), 1.48), 0.72, p["hedge_dark"], segments=8, r2=0.50)

    # White Plaza / Bike-Lane Guardrail inside forecourt (`E = -17863.5`)
    _beijing_arch_guardrail(tc_st, (-17863.5, 2062.0), (-17863.5, 2115.0), p, z0=0.15)
    _beijing_arch_guardrail(tc_st, (-17863.5, 2127.0), (-17863.5, 2220.0), p, z0=0.15)

    # Dense Mature Winter Street Trees along East Curb (`E = -17871.2`, starting at `N = 2064.0` -> `12.6m` clear of camera!, `7.2m` spacing!)
    for idx_jl, ny_tr in enumerate(np.arange(2064.0, 2236.0, 7.2)):
        tc_st.box((-17871.2, float(ny_tr), 0.16), (1.35, 1.35, 0.05), p["curb_granite"])
        winter_street_tree(
            tc_st.child((-17871.2, float(ny_tr), 0.15)),
            Random(8100 + idx_jl),
            p["bark"],
            p["twig"],
            scale=1.18,
            fine_branches=(ny_tr <= 2185.0),
            lime=p["bark_white"],
        )

    # Dense Neat Rows of Parked Delivery E-Bikes & Yellow/Blue/Red Shared Bikes along Curb (`E = -17872.1, N in [2058.5..2185]`, `>= 7.3m` from camera!)
    bike_mats = (cyc_pal["yellow_bike"], cyc_pal["blue_bike"], cyc_pal["red_bike"])
    for bi_j, ny_bk in enumerate(np.arange(2058.5, 2185.0, 1.25)):
        if any(abs(ny_bk - nt) < 0.85 for nt in np.arange(2064.0, 2186.0, 7.2)):
            continue
        shared_cycle(tc_st.child((-17872.1, float(ny_bk), 0.15), radians(-32.0)), cyc_pal, bike_mats[bi_j % 3])

    # Crisp White Auxiliary Road Edge Lines & Hanhe Main Lane Dashes (`W21_facade`!)
    tc_mk.box((-17873.4, 2145.0, 0.008), (0.15, 295.0, 0.006), p["paint_white"])
    tc_mk.box((-17880.6, 2145.0, 0.008), (0.15, 295.0, 0.006), p["paint_white"])
    for ny_d in range(1000, 2440, 10):
        if any(abs(ny_d - yc) < 18 for yc in (1565, 1976)):
            continue
        for ex_d in (-17894.0, -17890.5, -17906.5, -17910.0):
            tc_mk.box((ex_d, float(ny_d + 2.0), 0.008), (0.14, 3.6, 0.006), p["paint_white"])

    # Tiancun Rd (`田村路`, `N ≈ 1976` west / `1955` east) White U-Arch Median Guardrail & Winter Street Trees
    _beijing_arch_guardrail(tc_st, (-18820.0, 1977.0), (-18310.0, 1975.0), p, z0=0.0)
    _beijing_arch_guardrail(tc_st, (-18275.0, 1975.5), (-17920.0, 1976.5), p, z0=0.0)
    _beijing_arch_guardrail(tc_st, (-17870.0, 1974.5), (-17315.0, 1948.5), p, z0=0.0)
    for idx_tc, ex_tc in enumerate(range(-18800, -17080, 16)):
        if any(abs(ex_tc - xc) < 28 for xc in (-18293, -17900, -17295)):
            continue
        ny_tc = 1976.0 if ex_tc < -17890 else (1975.0 + (ex_tc - (-17890.0)) * (-35.0 / 800.0))
        winter_street_tree(tc_st.child((float(ex_tc), ny_tc + 11.5, 0.15)), Random(8500 + idx_tc), p["bark"], p["twig"], scale=0.98, fine_branches=False, lime=p["bark_white"])
        winter_street_tree(tc_st.child((float(ex_tc), ny_tc - 11.5, 0.15)), Random(8700 + idx_tc), p["bark"], p["twig"], scale=0.98, fine_branches=False, lime=p["bark_white"])

    # ------------------------------------------------------------------
    # 3. LONGHUI 1910 WINE MUSEUM (`龙徽葡萄酒博物馆`, `w679644063`) & YUQUAN COMMERCIAL CENTER (`w679644062`)
    # ------------------------------------------------------------------
    # Longhui 1910 Red-Brick Traditional Pavilion (`E in [-17850, -17803], N in [1607, 1651]`, visible on left of `H05-YS-F` & `H04-ND-F`!)
    lh_poly = sbox(-17850.0, 1607.5, -17803.0, 1650.5)
    jl.extrude_shapely(lh_poly, 0.15, 7.6, wall_mat=fm.museum_red_brick, top_mat=fm.museum_grey_tile)
    jl.extrude_shapely(lh_poly.buffer(0.45, join_style=2), 7.3, 8.2, wall_mat=fm.museum_grey_tile, top_mat=fm.museum_grey_tile)
    for wx_lh in np.arange(-17845.0, -17806.0, 6.5):
        _pane(jl, float(wx_lh), 1607.4, 1.4, 2.8, 3.6, lm.glass_shop)
    jl.child((-17826.5, 1607.2, 6.2), 0.0).text_3d("龙徽1910文化创意产业园", (0.0, -0.15, 0.0), 0.95, lm.sign_gold, max_width=24.0, depth=0.08)

    # Yuquan Commercial Center (`玉泉商业中心`, `w679644062`, `E in [-18025, -17943], N in [1243, 1363], Z = 0.15..24.5 m`)
    yq_poly = sbox(-18025.0, 1244.0, -17943.0, 1363.0)
    _extrude_curtain_polygon_tower(
        jl, yq_poly, 0.15, 24.5, fm.jl_glass_blue, fm.jl_stone_beige, fm.jl_stone_trim, lm,
        floor_h=4.6, mull_pitch=3.6, horizontal_brows=True, seed=720,
    )
    jl.child((-17942.7, 1303.5, 21.8), pi * 0.5).text_3d("玉泉商业中心", (0.0, -0.2, 0.0), 1.65, lm.sign_red, max_width=22.0, depth=0.12)


def build_fushi_tiancun_master_package(ir: Any, west_plan: Dict[str, Any]) -> Dict[str, Any]:
    """Assemble all 5 layers of `fushi-tiancun-master` into `ir`."""
    lm = make_fengtai_landmark_palette(ir)
    fm = make_fushi_tiancun_extra_palette(ir)
    p = make_street_and_fabric_palette(ir)

    # Register parcel exclusion footprint & OSM way IDs so `surround_builder` never spawns grey boxes inside!
    x0, y0, x1, y1 = FT_WEST_BOUNDS
    ir.exclude_footprint([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], pad_m=24.0)
    for wid in west_plan.get("osm_way_ids", []):
        ir.skip_osm_way(wid)

    _build_fushi_elevated_viaduct_and_brt4(ir, p, lm, fm)
    _build_jingliang_plaza_and_tiancun_corridor(ir, p, lm, fm)
    lm_faces = sum(buf.num_faces for buf in ir.buffers)

    _build_fushi_tiancun_ground_roads_and_parks(ir, p, west_plan["roads"], west_plan["buildings"], west_plan["clip_box"])
    fab_stats = build_all_urban_fabric_buildings(ir, "west", p, west_plan["buildings"])

    return {
        "landmark_faces": lm_faces,
        "fabric_stats": fab_stats,
    }
