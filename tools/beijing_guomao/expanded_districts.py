"""
Four-Direction Street-View Expanded Districts for AutoSim2 Beijing Guomao CBD (`expanded_districts.py` v3.0).

Anchored 1:1 to our 8 newly captured Baidu Street-View references (`refs/BJ_CBD/streetview/sv_09..sv_16`):
  1. Zone NW (`世贸天阶 The Place` & `金桐西路`, `sv_09` & `sv_10`):
     - 220m x 28m Elevated Aurora LED Sky-Screen (`z = 24.0 m`) on 2x9 silver steel columns with speaker pods
     - North & South 5-story classical European sandstone retail arcades with 3D Roman arched windows,
       dentil cornices, sweeping grand exterior stairs, twin glass observation elevators with X-braced skybridges,
       east white double-arch performance stage, 3-tone terracotta/basalt/travertine plaza, and 3D lit flagship stores.
  2. Zone East (`北京 CBD 万达广场 & 新世界百货 & 金地中心` along `建国路`, `sv_11` & `sv_12`):
     - Vertical cream-limestone pier & dark-glass commercial podium, 148m stepped Art-Deco Wanda Vista/Sofitel tower,
       Gemdale Plaza 168m/135m twin towers, cantilevered glass Entrance A marquee, giant corner Blue-Sky LED billboard,
       raised shrub planters, sculpted spherical boxwood topiaries, and wrought-iron hedgerows.
  3. Zone North (`209m 京广中心 & 环球金融中心 WFC 水晶双塔 & 呼家楼桥/呼家楼地铁 D口`, `sv_13` & `sv_14` / `final_step_502.png`):
     - 209m curved convex fan-arc deep-sapphire glass Jingguang Center with bronze vertical mullions & rose-granite podium
     - Twin 128m chamfered crystal WFC towers + diagonally cantilevered white-diagrid triangular crystal glass prism canopy
       + 6 vertical illuminated street poster totems + kerbside parked delivery e-mopeds
     - Hujialou elevated viaduct (`呼家楼桥`), Hujialou Subway Station Exit D (`地铁呼家楼站 D口`), and 7-story Beijing
       terracotta/ochre residential walk-up building studded with 36 3D exterior AC units.
  4. Zone South (`通惠河 34m 下沉翡翠河道 & 庆丰公园滨水垂柳带 & 通惠河北路`, `sv_15` & `sv_16`):
     - Genuine recessed 34m-wide emerald-jade `通惠河` canal water (`z = -1.15 m`), coursed granite masonry embankments,
       3,800m of continuous 3D carved Beijing granite river balustrades, 2 arched stone-and-steel pedestrian footbridges,
       East 3rd Ring Road river bridge parapets, 90+ botanical Weeping Willows (`垂柳`), sculpted topiaries, conical cypresses,
       and `通惠河北路` expressway gantry & traffic.
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import Dict, List, Sequence, Tuple

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon

from bridges_and_streets import _build_highway_gantry_sign, _extrude_viaduct_ribbon, _height_span_samples
from ir_model import DistrictIR, TransformScope
from siteplan_osm import GuomaoSitePlan, TONGHUI_RIVER_KNOTS
from streetscape_hd import _build_3d_lit_shop_unit, _build_guomao_subway_entrance


def _create_expanded_landmark_palette(ir: DistrictIR, gfx: Dict[str, str]) -> SimpleNamespace:
    return SimpleNamespace(
        # The Place (`世贸天阶`) Classical Sandstone & Sky-Screen Palette
        sandstone_warm=ir.mat("天阶·欧式暖米黄砂岩", "#d8c6a8", kind="stone", rough=0.52, tile_m=2.2),
        sandstone_trim=ir.mat("天阶·浅米白雕花线脚", "#ebe1cf", kind="stone", rough=0.46, tile_m=1.8),
        sandstone_dark=ir.mat("天阶·深褐古典基座石", "#6d5f50", kind="stone", rough=0.48, tile_m=1.8),
        skyscreen_led=ir.mat(
            "天阶·250米梦幻极光LED天幕",
            "#ffffff",
            kind="authored_emissive",
            rough=0.14,
            metal=0.0,
            emit=3.15,
            tile_m=1.0,
            authored_uv=True,
            bc_path=gfx["gfx_skyscreen_aurora"],
        ),
        sky_truss_dark=ir.mat("天阶·天幕深灰空间钢网架", "#2d3238", kind="metal", rough=0.38, metal=0.78),
        sky_col_silver=ir.mat("天阶·天幕银灰巨型钢柱", "#c8ced4", kind="metal", rough=0.26, metal=0.84),
        speaker_black=ir.mat("天阶·线阵音响黑箱", "#1a1c20", kind="paint", rough=0.44, metal=0.25),
        stage_white=ir.mat("天阶·东侧白色张拉膜拱棚", "#f4f3ee", kind="paint", rough=0.34, metal=0.10),
        glass_clear=ir.mat("扩展·高透观光电梯清玻", "#9dbcc6", kind="storefront_glass", rough=0.03, metal=0.06),
        glass_warm_shop=ir.mat("扩展·古典拱窗暖光内透", "#ffdca6", kind="crown_glow", rough=0.18, emit=2.6),
        # Wanda Plaza & Gemdale Palette (`万达广场 & 金地中心`)
        wanda_limestone=ir.mat("万达·米白竖向干挂莱姆石", "#dbd2c2", kind="stone", rough=0.48, tile_m=2.0),
        wanda_charcoal=ir.mat("万达·深炭灰商业幕墙玻", "#262c34", kind="curtain_glass", rough=0.08, metal=0.42),
        wanda_red_glow=ir.mat("万达·中国红立体发光字", "#e61e26", kind="streetlamp", rough=0.18, emit=7.8),
        gemdale_glass=ir.mat("金地·银蓝冰晶幕墙玻璃", "#5b7d96", kind="curtain_glass", rough=0.07, metal=0.48),
        gemdale_fin=ir.mat("金地·浅灰竖向石材遮阳肋", "#ccc9c0", kind="stone", rough=0.44, tile_m=1.8),
        # Jingguang Center (`京广中心 209m`), WFC Crystal Twins & Hujialou Walk-Up Palette
        jg_sapphire=ir.mat("京广·209m深宝蓝弧面幕墙", "#1e426b", kind="curtain_glass", rough=0.06, metal=0.52),
        jg_bronze_fin=ir.mat("京广·古铜香槟竖向金属肋", "#987c58", kind="metal", rough=0.30, metal=0.78),
        jg_rose_granite=ir.mat("京广·暖红棕花岗岩裙房", "#8d6256", kind="stone", rough=0.44, tile_m=2.0),
        wfc_crystal=ir.mat("环金·WFC高反水晶切面玻璃", "#6d8fa6", kind="curtain_glass", rough=0.05, metal=0.56),
        wfc_white_diagrid=ir.mat("环金·WFC纯白斜交三角钢构", "#f2f3f0", kind="paint", rough=0.24, metal=0.28),
        wfc_lobby_glow=ir.mat("环金·水晶大堂暖金内透", "#ffe5b8", kind="crown_glow", rough=0.18, emit=4.2),
        res_terracotta=ir.mat("呼家楼·居民楼砖红涂料墙", "#a65446", kind="plaster", rough=0.74, tile_m=2.6),
        res_ochre=ir.mat("呼家楼·居民楼米黄涂料墙", "#cfc09e", kind="plaster", rough=0.72, tile_m=2.6),
        res_window=ir.mat("呼家楼·居民楼塑钢窗玻", "#3b4c58", kind="curtain_glass", rough=0.14, metal=0.28),
        res_frame_white=ir.mat("呼家楼·白色塑钢窗框", "#e6e6e2", kind="paint", rough=0.42),
        res_grille_green=ir.mat("呼家楼·墨绿防盗窗栏", "#2c4c38", kind="metal", rough=0.50, metal=0.55),
        sign_white=ir.mat("扩展·高亮立体白字", "#fffcf4", kind="streetlamp", rough=0.18, emit=7.2),
        sign_gold=ir.mat("扩展·暖金立体发光字", "#ffd88a", kind="streetlamp", rough=0.18, emit=6.8),
    )


def _add_roman_arched_window(
    scope: TransformScope,
    cx: float,
    y_wall: float,
    z_sill: float,
    w: float,
    rect_h: float,
    frame_mat: int,
    glass_mat: int,
) -> None:
    """Builds a 3D recessed classical Roman semi-circular arched window with keystone, mullions & sill (`sv_09`!)."""
    hw = w * 0.5
    z_spring = z_sill + rect_h
    # Projecting moulded stone sill & left/right jamb pilasters
    scope.box((cx, y_wall - 0.10, z_sill - 0.08), (w + 0.34, 0.24, 0.16), frame_mat)
    for sgn in (-1.0, 1.0):
        scope.box((cx + sgn * (hw + 0.08), y_wall - 0.07, z_sill + rect_h * 0.5), (0.16, 0.18, rect_h), frame_mat)
    # Recessed glass pane + central cross mullions
    scope.quad(
        (cx - hw, y_wall + 0.06, z_sill),
        (cx + hw, y_wall + 0.06, z_sill),
        (cx + hw, y_wall + 0.06, z_spring),
        (cx - hw, y_wall + 0.06, z_spring),
        glass_mat,
    )
    scope.box((cx, y_wall + 0.02, z_sill + rect_h * 0.5), (0.07, 0.08, rect_h + hw * 0.95), frame_mat)
    scope.box((cx, y_wall + 0.02, z_sill + rect_h * 0.55), (w, 0.08, 0.07), frame_mat)
    # 10-segment 3D stone archivolts + semicircular fanlight glass + top keystone!
    n_arc = 10
    fan_pts = [(cx, y_wall + 0.06, z_spring)]
    for i in range(n_arc + 1):
        th = math.pi * i / n_arc
        ax = cx + math.cos(th) * hw
        az = z_spring + math.sin(th) * hw
        fan_pts.append((ax, y_wall + 0.06, az))
        if i < n_arc:
            th2 = math.pi * (i + 1) / n_arc
            bx = cx + math.cos(th2) * (hw + 0.08)
            bz = z_spring + math.sin(th2) * (hw + 0.08)
            ax_o = cx + math.cos(th) * (hw + 0.08)
            az_o = z_spring + math.sin(th) * (hw + 0.08)
            scope.beam((ax_o, y_wall - 0.07, az_o), (bx, y_wall - 0.07, bz), 0.16, 0.18, frame_mat)
    scope.poly3d(list(reversed(fan_pts)), glass_mat)
    # Keystone at arch crown
    scope.box((cx, y_wall - 0.11, z_spring + hw + 0.08), (0.26, 0.24, 0.30), frame_mat)


def build_expanded_landmarks(ir_hd: DistrictIR, gfx: Dict[str, str]) -> None:
    """Stage 1A: Registers OSM exclusions and constructs bespoke architectural landmarks in all 4 expanded zones."""
    ir_hd.category = "00_HD_Landmarks"
    m = _create_expanded_landmark_palette(ir_hd, gfx)
    rng = random.Random(302026)

    # =========================================================================
    # ZONE 1 (NW): 世贸天阶 THE PLACE (`X = [-1008, -786], Y = [445, 582]`, `sv_09` & `sv_10`)
    # =========================================================================
    for wid in (233513050, 116944494, 233513051):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(-1032, 436), (-780, 436), (-780, 588), (-1032, 588)], pad_m=1.5)

    tp = ir_hd.batch("扩展地标_世贸天阶220m天幕与欧式商业廊_ThePlace")
    x_w, x_e = -1006.0, -786.0
    y_mid = 517.0
    hy_scr = 14.0
    z_scr = 24.0

    # 1A. 220m x 28m Elevated LED Sky-Screen Space-Frame Roof (`z = 24.0 .. 26.5 m`)
    tp.box(((x_w + x_e) * 0.5, y_mid, z_scr + 1.35), (x_e - x_w + 2.4, hy_scr * 2.0 + 1.8, 2.50), m.sky_truss_dark)
    for sgn_y in (-1.0, 1.0):
        tp.box(((x_w + x_e) * 0.5, y_mid + sgn_y * (hy_scr + 0.85), z_scr + 1.10), (x_e - x_w + 3.2, 0.55, 2.85), m.sky_col_silver)
    for sgn_x, ex in ((-1.0, x_w - 1.3), (1.0, x_e + 1.3)):
        ehdr = tp.child((ex, y_mid, z_scr + 1.15), math.pi * 0.5 if sgn_x > 0 else -math.pi * 0.5)
        ehdr.box((0, 0, 0), (hy_scr * 2.0 + 2.2, 0.55, 2.85), m.sky_col_silver)
        ehdr.text_3d("THE PLACE · 世贸天阶", (0, -0.32, 0.12), 1.25, m.wanda_red_glow, max_width=24.0, depth=0.16)

    # 4 Seamless 55m x 28m (`~2:1`) Downward-Facing (`-Z`) 2K Aurora LED Sky-Screen Panels (verified upright looking East!)
    n_panels = 4
    xs_scr = np.linspace(x_w, x_e, n_panels + 1)
    for pi in range(n_panels):
        xa, xb = float(xs_scr[pi]), float(xs_scr[pi + 1])
        tp.quad(
            (xb, y_mid + hy_scr, z_scr - 0.02),
            (xb, y_mid - hy_scr, z_scr - 0.02),
            (xa, y_mid - hy_scr, z_scr - 0.02),
            (xa, y_mid + hy_scr, z_scr - 0.02),
            m.skyscreen_led,
            loop_uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),
        )

    # 2 x 9 Monumental Ø1.18m Silver Steel Columns + Collar Rings + Line-Array Concert Speaker Pods (`sv_09`!)
    for cx_col in np.linspace(x_w + 8.0, x_e - 8.0, 9):
        for sgn_y in (-1.0, 1.0):
            cy_col = y_mid + sgn_y * (hy_scr + 0.65)
            tp.cylinder((cx_col, cy_col, 0.0), (cx_col, cy_col, 1.15), 0.78, m.sandstone_dark, segments=16)
            tp.cylinder((cx_col, cy_col, 1.15), (cx_col, cy_col, z_scr + 2.4), 0.58, m.sky_col_silver, segments=18)
            for z_ring in (6.4, 14.2, 22.8):
                tp.cylinder((cx_col, cy_col, z_ring), (cx_col, cy_col, z_ring + 0.34), 0.68, m.sky_truss_dark, segments=18)
            # Black line-array concert speaker cluster angled inward toward the plaza!
            tp.box((cx_col, cy_col - sgn_y * 0.72, 8.4), (0.58, 0.48, 1.35), m.speaker_black)
        # Overhead exposed transverse steel box truss above LED screen
        tp.beam((cx_col, y_mid - hy_scr - 0.8, z_scr + 2.75), (cx_col, y_mid + hy_scr + 0.8, z_scr + 2.75), 0.65, 0.75, m.sky_col_silver)

    # East-End White Double-Arch Outdoor Performance Stage Shell (`sv_09` background!)
    stg = tp.child((x_e + 3.5, y_mid, 0.15), -math.pi * 0.5)
    stg.box((0.0, 0.0, 0.42), (16.5, 9.5, 0.84), m.sandstone_dark)
    for arch_r, arch_y, arch_z in ((7.8, -2.2, 0.84), (6.4, 1.8, 0.84)):
        n_a = 16
        for ai in range(n_a):
            t0, t1 = math.pi * ai / n_a, math.pi * (ai + 1) / n_a
            p0 = (math.cos(t0) * arch_r, arch_y, arch_z + math.sin(t0) * arch_r * 0.92)
            p1 = (math.cos(t1) * arch_r, arch_y, arch_z + math.sin(t1) * arch_r * 0.92)
            stg.cylinder(p0, p1, 0.28, m.stage_white, segments=10)
    stg.box((0.0, 0.0, 3.8), (13.5, 6.8, 0.18), m.stage_white)

    # 1B. North & South 5-Story Classical European Sandstone Retail Wings (`Y = [535, 575]` & `Y = [459, 499]`, `H = 23.6 m`)
    for wing_sgn, wy_center, face_yaw in ((1.0, 555.0, 0.0), (-1.0, 479.0, math.pi)):
        wing_w = 216.0
        wing_d = 38.0
        wing_h = 23.6
        # Note: face_yaw=0 -> local -Y faces South (`536.0` toward plaza!); face_yaw=pi -> local -Y faces North (`498.0` toward plaza!)
        wg = tp.child(((x_w + x_e) * 0.5, wy_center, 0.15), face_yaw)
        wg.box((0.0, 0.0, wing_h * 0.5), (wing_w, wing_d, wing_h), m.sandstone_warm)
        # Rusticated dark stone base plinth & 3 classical projecting horizontal dentil cornices
        wg.box((0.0, 0.0, 0.55), (wing_w + 0.4, wing_d + 0.4, 1.10), m.sandstone_dark)
        for z_c, ch_h in ((6.2, 0.58), (12.0, 0.42), (17.8, 0.52), (23.6, 0.78)):
            wg.box((0.0, 0.0, z_c), (wing_w + 0.9, wing_d + 0.9, ch_h), m.sandstone_trim)
        # Balustraded rooftop parapet
        wg.box((0.0, -wing_d * 0.5 + 0.35, wing_h + 0.85), (wing_w + 0.5, 0.45, 0.95), m.sandstone_trim)

        # Plaza-facing classical facade (`y_wall = -wing_d * 0.5 = -19.0`) with pilasters & Roman arched windows!
        y_wf = -wing_d * 0.5
        n_bays = 22
        bay_step = (wing_w - 6.0) / n_bays
        for bi in range(n_bays + 1):
            px_pil = -(wing_w - 6.0) * 0.5 + bi * bay_step
            wg.box((px_pil, y_wf - 0.16, wing_h * 0.5), (0.68, 0.36, wing_h), m.sandstone_trim)
            if bi < n_bays:
                bx_c = px_pil + bay_step * 0.5
                win_m = m.glass_warm_shop if rng.random() < 0.42 else m.glass_clear
                # 2nd & 3rd floor Roman arched windows (`sv_09`!) + 4th floor classical rectangular double windows
                _add_roman_arched_window(wg, bx_c, y_wf, 7.05, 3.2, 2.55, m.sandstone_trim, win_m)
                _add_roman_arched_window(wg, bx_c, y_wf, 12.85, 3.2, 2.45, m.sandstone_trim, m.glass_clear)
                wg.quad(
                    (bx_c - 1.5, y_wf + 0.04, 18.7),
                    (bx_c + 1.5, y_wf + 0.04, 18.7),
                    (bx_c + 1.5, y_wf + 0.04, 22.1),
                    (bx_c - 1.5, y_wf + 0.04, 22.1),
                    win_m,
                )
                wg.box((bx_c, y_wf - 0.10, 22.35), (3.4, 0.24, 0.28), m.sandstone_trim)

        # East street-facing facade along Jintong West Rd (`sv_10`!)
        e_face = tp.child((x_e + 2.0, wy_center, 0.15), math.pi * 0.5)
        for ey in np.linspace(-13.5, 13.5, 4):
            _add_roman_arched_window(e_face, float(ey), 0.0, 7.05, 3.2, 2.55, m.sandstone_trim, m.glass_warm_shop)
            _add_roman_arched_window(e_face, float(ey), 0.0, 12.85, 3.2, 2.45, m.sandstone_trim, m.glass_clear)

    # Grand Sweeping Exterior Stone Staircase & Twin External Glass Observation Elevator Towers with X-Braced Skybridges (`sv_09`!)
    for ex_elev in (-942.0, -854.0):
        for sgn_y, wy_wall in ((-1.0, 498.0), (1.0, 536.0)):
            ey_el = y_mid + sgn_y * 11.2
            # Glass-and-steel observation elevator shaft (`z = 0 .. 22.5 m`)
            tp.box((ex_elev, ey_el, 11.25), (3.4, 3.4, 22.5), m.glass_clear)
            for sx_c in (-1.65, 1.65):
                for sy_c in (-1.65, 1.65):
                    tp.beam((ex_elev + sx_c, ey_el + sy_c, 0.15), (ex_elev + sx_c, ey_el + sy_c, 22.8), 0.18, 0.18, m.sky_truss_dark)
            for hz_f in np.arange(3.0, 22.6, 3.2):
                tp.box((ex_elev, ey_el, float(hz_f)), (3.55, 3.55, 0.14), m.sky_col_silver)
            # Glowing glass elevator cab midway up shaft
            tp.box((ex_elev, ey_el, 9.5 if sgn_y < 0 else 14.2), (2.7, 2.7, 2.8), m.glass_warm_shop)
            # X-braced steel skybridges at 2F (`6.2m`), 3F (`12.0m`), and 4F (`17.8m`) linking elevator to arcade!
            y_b0, y_b1 = min(ey_el, wy_wall), max(ey_el, wy_wall)
            br_len = y_b1 - y_b0
            for z_br in (6.2, 12.0, 17.8):
                tp.box((ex_elev, 0.5 * (y_b0 + y_b1), z_br), (2.8, br_len, 0.28), m.sky_truss_dark)
                for sx_b in (-1.35, 1.35):
                    tp.box((ex_elev + sx_b, 0.5 * (y_b0 + y_b1), z_br + 0.62), (0.06, br_len, 1.15), m.glass_clear)
                    tp.beam((ex_elev + sx_b, y_b0, z_br + 0.1), (ex_elev + sx_b, y_b1, z_br + 2.4), 0.10, 0.10, m.sky_col_silver)
                    tp.beam((ex_elev + sx_b, y_b0, z_br + 2.4), (ex_elev + sx_b, y_b1, z_br + 0.1), 0.10, 0.10, m.sky_col_silver)

    # Grand Exterior Stone Staircase on South Wing (`x = -904`, rising from plaza `z=0.15` to 2F terrace `z=6.2m`, `sv_09` right!)
    for st_i in range(22):
        tf = st_i / 21.0
        tp.box((-902.0, 504.8 - tf * 6.8, 0.15 + tf * 5.95), (9.4, 0.52, 0.30), m.sandstone_trim)
    for sx_st in (-906.8, -897.2):
        tp.beam((sx_st, 505.0, 1.05), (sx_st, 498.0, 7.05), 0.28, 0.92, m.sandstone_trim)

    # =========================================================================
    # ZONE 2 (EAST): 北京 CBD 万达广场 & 新世界百货 & 金地中心 (`X = [638, 1102], Y = [-312, -235]`, `sv_11` & `sv_12`)
    # =========================================================================
    for wid in (295949274, 764431903, 295949273):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(632, -322), (900, -322), (900, -245), (632, -245)], pad_m=1.5)
    ir_hd.exclude_footprint([(944, -315), (1106, -315), (1106, -230), (944, -230)], pad_m=1.5)

    wd = ir_hd.batch("扩展地标_北京CBD万达广场与金地中心双塔_Wanda_Gemdale")
    # 2A. Wanda Plaza Commercial Podium (`X = [638, 894], Y = [-310, -253], H = 26.5 m`, `sv_11` vertical limestone piers + dark glass!)
    wd_cx, wd_cy, wd_w, wd_d, wd_h = 766.0, -281.5, 256.0, 57.0, 26.5
    wd.box((wd_cx, wd_cy, wd_h * 0.5), (wd_w, wd_d, wd_h), m.wanda_charcoal)
    # Dense vertical cream-limestone piers along South (`Y = -310`) & West/East facades (`sv_11` 1:1!)
    for px_fin in np.arange(640.0, 893.0, 4.2):
        wd.box((float(px_fin), -310.15, wd_h * 0.5), (1.45, 0.65, wd_h), m.wanda_limestone)
        wd.box((float(px_fin), -252.85, wd_h * 0.5), (1.45, 0.55, wd_h), m.wanda_limestone)
    for hz_band in (6.4, 13.0, 19.6, 26.5):
        wd.box((wd_cx, wd_cy, hz_band), (wd_w + 0.9, wd_d + 0.9, 0.85), m.wanda_limestone)
    # Rooftop & Upper-Facade Glowing Red `万达广场 WANDA PLAZA` & `新世界百货` Channel Letters facing South (`Y = -310.6`, yaw = 0)!
    wd_s1 = wd.child((738.0, -310.6, 22.8), 0.0)
    wd_s1.text_3d("万达广场  WANDA PLAZA", (0, 0, 0), 2.75, m.wanda_red_glow, max_width=36.0, depth=0.24)
    wd_s2 = wd.child((838.0, -310.6, 22.8), 0.0)
    wd_s2.text_3d("新世界百货", (0, 0, 0), 2.55, m.sign_gold, max_width=22.0, depth=0.22)

    # Stepped 148m Art-Deco Wanda Vista / Sofitel Hotel Tower `(852, -278)` + Twin 116m Wanda Office Towers `(678, -278)` & `(748, -278)`
    for tx, ty, tw, td, th, is_hotel in (
        (678.0, -278.0, 42.0, 38.0, 116.0, False),
        (748.0, -278.0, 42.0, 38.0, 122.0, False),
        (852.0, -278.0, 48.0, 40.0, 148.0, True),
    ):
        wd.box((tx, ty, 26.5 + (th - 26.5) * 0.5), (tw, td, th - 26.5), m.wanda_charcoal)
        for fx in np.linspace(tx - tw * 0.46, tx + tw * 0.46, 11):
            for sgn_f in (-1.0, 1.0):
                wd.box((float(fx), ty + sgn_f * (td * 0.5 + 0.22), 26.5 + (th - 26.5) * 0.5), (1.05, 0.48, th - 26.5), m.wanda_limestone)
        wd.box((tx, ty, th + 1.8), (tw * 0.84, td * 0.84, 3.6), m.wanda_limestone)
        if is_hotel:
            wd.box((tx, ty, th + 5.2), (tw * 0.62, td * 0.62, 3.4), m.wanda_limestone)
            wd.child((tx, ty - td * 0.5 - 0.35, th - 4.5), 0.0).text_3d("万达索菲特大饭店", (0, 0, 0), 2.3, m.wanda_red_glow, max_width=32.0, depth=0.22)

    # 2B. Gemdale Plaza Twin Vertical-Fin Curtain-Wall Towers (`金地中心`, `168 m` Tower A & `135 m` Tower B)
    wd.box((1024.0, -272.0, 11.5), (138.0, 56.0, 23.0), m.gemdale_fin)
    wd.box((1024.0, -300.2, 11.5), (132.0, 0.4, 18.5), m.gemdale_glass)
    for gx, gy, gw, gd, gh, glbl in ((986.0, -270.0, 46.0, 44.0, 168.0, "金地中心"), (1062.0, -270.0, 44.0, 42.0, 135.0, "GEMDALE")):
        wd.box((gx, gy, 23.0 + (gh - 23.0) * 0.5), (gw, gd, gh - 23.0), m.gemdale_glass)
        for fx in np.linspace(gx - gw * 0.48, gx + gw * 0.48, 15):
            for sgn_f in (-1.0, 1.0):
                wd.box((float(fx), gy + sgn_f * (gd * 0.5 + 0.20), 23.0 + (gh - 23.0) * 0.5), (0.48, 0.52, gh - 21.0), m.gemdale_fin)
        wd.box((gx, gy, gh + 2.4), (gw * 0.88, gd * 0.88, 4.8), m.gemdale_fin)
        wd.child((gx, gy - gd * 0.5 - 0.35, gh - 4.2), 0.0).text_3d(glbl, (0, 0, 0), 2.5, m.sign_white, max_width=28.0, depth=0.22)

    # =========================================================================
    # ZONE 3 (NORTH): 209m 京广中心 & 环球金融中心 WFC 水晶双塔 & 呼家楼居民楼 (`sv_13` & `sv_14` / `final_step_502.png`)
    # =========================================================================
    for wid in (156297781, 156297789):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(-212, 896), (-142, 896), (-142, 964), (-212, 964)], pad_m=1.5)
    ir_hd.exclude_footprint([(-356, 718), (-196, 718), (-196, 806), (-356, 806)], pad_m=1.5)
    ir_hd.exclude_footprint([(-144, 855), (-112, 855), (-112, 922), (-144, 922)], pad_m=1.0)

    nh = ir_hd.batch("扩展地标_209m京广中心弧面蓝塔与WFC水晶双塔_Jingguang_WFC")

    # 3A. 209m Jingguang Center (`京广中心`, `(-178.0, 929.0)`): Authentic 96° Convex Fan-Arc Deep-Sapphire Curtain Wall (`sv_13`!)
    jg_pivot_x, jg_pivot_y = -212.0, 963.0
    r_in, r_out = 26.0, 58.0
    ang_0, ang_1 = math.radians(-86.0), math.radians(8.0)  # Convex arc facing SE toward Hujialou Bridge & East 3rd Ring!
    n_arc_jg = 22
    arc_outer = [(jg_pivot_x + math.cos(a) * r_out, jg_pivot_y + math.sin(a) * r_out) for a in np.linspace(ang_0, ang_1, n_arc_jg)]
    arc_inner = [(jg_pivot_x + math.cos(a) * r_in, jg_pivot_y + math.sin(a) * r_in) for a in np.linspace(ang_1, ang_0, n_arc_jg)]
    fan_poly = Polygon(arc_outer + arc_inner).buffer(0)

    # 6-Story Rose-Granite Podium (`0 .. 24.5 m`) + 209m Curved Sapphire Glass Fan Tower
    podium_poly = fan_poly.buffer(4.5, join_style="mitre")
    nh.extrude_shapely(podium_poly, -0.05, 24.5, wall_mat=m.jg_rose_granite, top_mat=m.jg_rose_granite)
    nh.extrude_shapely(fan_poly, 24.5, 204.0, wall_mat=m.jg_sapphire, top_mat=m.jg_bronze_fin)
    nh.extrude_shapely(fan_poly.buffer(-2.8), 204.0, 209.0, wall_mat=m.jg_bronze_fin, top_mat=m.jg_bronze_fin)
    # Bronze vertical mullions & horizontal mechanical louvre bands along the convex sapphire arc (`sv_13`!)
    for a_m in np.linspace(ang_0, ang_1, n_arc_jg):
        mx = jg_pivot_x + math.cos(a_m) * (r_out + 0.18)
        my = jg_pivot_y + math.sin(a_m) * (r_out + 0.18)
        nh.beam((mx, my, 24.5), (mx, my, 208.5), 0.36, 0.42, m.jg_bronze_fin)
    for z_band in (24.6, 82.0, 142.0, 203.8):
        band_ring = fan_poly.buffer(0.32).difference(fan_poly.buffer(-0.4))
        nh.extrude_shapely(band_ring, z_band, z_band + 1.4, wall_mat=m.jg_bronze_fin, top_mat=m.jg_bronze_fin)

    # 3B. World Financial Center (`环球金融中心 WFC`, `X = [-348, -204], Y = [726, 800]`):
    # Twin 128m Chamfered Crystal Towers + Diagonally Cantilevered White-Diagrid Triangular Crystal Glass Prism Canopy (`final_step_502.png`!)
    for wcx, wcy in ((-312.0, 764.0), (-238.0, 764.0)):
        hw, hd, ch = 23.5, 23.5, 5.2
        oct_pts = [
            (wcx - hw + ch, wcy - hd), (wcx + hw - ch, wcy - hd),
            (wcx + hw, wcy - hd + ch), (wcx + hw, wcy + hd - ch),
            (wcx + hw - ch, wcy + hd), (wcx - hw + ch, wcy + hd),
            (wcx - hw, wcy + hd - ch), (wcx - hw, wcy - hd + ch),
        ]
        w_poly = Polygon(oct_pts)
        nh.extrude_shapely(w_poly, -0.05, 121.0, wall_mat=m.wfc_crystal, top_mat=m.wfc_crystal)
        # Crystal chamfered diagrid crown (`z = 121 .. 129.5 m`) + glowing winter-garden core
        nh.extrude_shapely(w_poly.buffer(-3.8), 118.0, 128.5, wall_mat=m.wfc_lobby_glow, top_mat=m.wfc_white_diagrid)
        crown_top = [(wcx + (px - wcx) * 0.76, wcy + (py - wcy) * 0.76, 129.5) for px, py in oct_pts]
        crown_bot = [(px, py, 121.0) for px, py in oct_pts]
        for k in range(len(oct_pts)):
            kn = (k + 1) % len(oct_pts)
            nh.quad(crown_bot[k], crown_bot[kn], crown_top[kn], crown_top[k], m.wfc_crystal)
            nh.beam(crown_bot[k], crown_top[kn], 0.32, 0.32, m.wfc_white_diagrid)
            nh.beam(crown_bot[kn], crown_top[k], 0.32, 0.32, m.wfc_white_diagrid)
        # Subtle white crystal diagrid facade ribs every 16m
        for k in range(len(oct_pts)):
            kn = (k + 1) % len(oct_pts)
            p_a, p_b = oct_pts[k], oct_pts[kn]
            for zb in np.arange(0.0, 118.0, 15.125):
                nh.beam((p_a[0], p_a[1], float(zb)), (p_b[0], p_b[1], float(zb + 15.125)), 0.24, 0.24, m.wfc_white_diagrid)
                nh.beam((p_b[0], p_b[1], float(zb)), (p_a[0], p_a[1], float(zb + 15.125)), 0.24, 0.24, m.wfc_white_diagrid)

    # Central Linking Glass Atrium (`X = [-289, -261], Y = [734, 782], H = 18.5 m`)
    nh.box((-275.0, 758.0, 9.25), (30.0, 46.0, 18.5), m.wfc_crystal)
    nh.box((-275.0, 742.0, 5.2), (24.0, 14.0, 10.2), m.wfc_lobby_glow)

    # ICONIC Diagonally Cantilevered White-Diagrid Triangular Crystal Glass Prism Lobby Canopy (`final_step_502.png` / `sv_14` 1:1!)
    # Base anchored to atrium front at `y = 735.0` (`x in [-289, -261]`), prow apex jutting aggressively South-East to `(-272.0, 718.5, 11.4)`!
    b_wl = (-288.5, 735.0, 0.15)
    b_wr = (-261.5, 735.0, 0.15)
    t_wl = (-286.5, 735.0, 13.8)
    t_wr = (-263.5, 735.0, 13.8)
    prow_top = (-273.5, 718.2, 11.2)
    prow_bot_l = (-281.5, 725.5, 0.15)
    prow_bot_r = (-266.5, 725.5, 0.15)

    prism_tris = [
        (t_wl, prow_top, t_wr),           # Sloped triangular crystal roof
        (b_wl, prow_bot_l, t_wl),         # West faceted glass cheek
        (t_wl, prow_bot_l, prow_top),     # West-front canted crystal facet
        (b_wr, t_wr, prow_bot_r),         # East faceted glass cheek
        (t_wr, prow_top, prow_bot_r),     # East-front canted crystal facet
        (prow_bot_l, prow_bot_r, prow_top),  # Dramatic cantilevered front glass prow!
    ]
    for p0, p1, p2 in prism_tris:
        nh.poly3d([p0, p1, p2], m.glass_clear)
        # Subdivide each triangular crystal facet with a 3x3 white tubular steel diagrid (`final_step_502.png`!)
        for k_div in (1, 2, 3):
            f = k_div / 4.0
            a01 = tuple(p0[i] + (p1[i] - p0[i]) * f for i in range(3))
            a02 = tuple(p0[i] + (p2[i] - p0[i]) * f for i in range(3))
            a12 = tuple(p1[i] + (p2[i] - p1[i]) * f for i in range(3))
            nh.beam(a01, a02, 0.18, 0.18, m.wfc_white_diagrid)
            nh.beam(a01, a12, 0.18, 0.18, m.wfc_white_diagrid)
            nh.beam(a02, a12, 0.18, 0.18, m.wfc_white_diagrid)
        nh.beam(p0, p1, 0.28, 0.28, m.wfc_white_diagrid)
        nh.beam(p1, p2, 0.28, 0.28, m.wfc_white_diagrid)
        nh.beam(p2, p0, 0.28, 0.28, m.wfc_white_diagrid)

    # 3C. 7-Story Beijing Terracotta-Red & Ochre Walk-Up Residential Apartment Behind Hujialou Subway Exit D (`sv_13` right!)
    res = nh.child((-127.0, 888.0, 0.0), math.pi * 0.5)  # Local -Y faces East (+X = East 3rd Ring West Sidewalk!)
    res_w, res_d, res_h = 54.0, 14.8, 21.8
    res.box((0.0, 0.0, res_h * 0.5), (res_w, res_d, res_h), m.res_ochre)
    # Terracotta-red vertical stair-core & end-bay accent bands (`sv_13`!)
    for rx_band in (-21.0, -7.0, 7.0, 21.0):
        res.box((rx_band, 0.0, res_h * 0.5), (7.2, res_d + 0.14, res_h), m.res_terracotta)
    res.box((0.0, 0.0, res_h + 0.35), (res_w + 0.5, res_d + 0.5, 0.70), m.sandstone_dark)
    for fl in range(7):
        zf = 1.65 + fl * 3.02
        for bx in np.linspace(-23.5, 23.5, 14):
            res.box((float(bx), -res_d * 0.5 - 0.08, zf), (2.25, 0.16, 1.58), m.res_frame_white)
            res.box((float(bx), -res_d * 0.5 - 0.11, zf), (2.02, 0.14, 1.38), m.res_window)
            if fl <= 1:
                # Classic Beijing dark-green anti-theft window cage on 1st/2nd floors (`sv_13`!)
                res.box((float(bx), -res_d * 0.5 - 0.24, zf), (2.18, 0.26, 1.52), m.res_grille_green)


def build_expanded_streetscapes_and_river(
    ir_st: DistrictIR,
    sp: GuomaoSitePlan,
    m_st: SimpleNamespace,
    m_shop: SimpleNamespace,
    tree_groups: Dict[str, List[str]],
    veh_groups: Dict[str, List[str]],
    cc0_props: Dict[str, str],
    camera_eyes_xy: Sequence[Tuple[float, float]],
) -> List[Tuple[float, float, float, float]]:
    """Stage 1B: Constructs street-level plazas, 3D shops, billboards, WFC totems, Hujialou viaduct/subway/ACs, and Tonghui River & Qingfeng Park."""
    ir_st.category = "07_First15m_Streetscape"
    ex_st = ir_st.batch("四向扩展街区_天阶广场_万达前场_WFC灯箱_呼家楼地铁")
    rng = random.Random(302027)
    extra_bridge_cars: List[Tuple[float, float, float, float]] = []

    def _safe_cam(x: float, y: float, r: float = 5.5) -> bool:
        return all(math.hypot(x - cx, y - cy) >= r for cx, cy in camera_eyes_xy)

    # =========================================================================
    # 1. THE PLACE (`世贸天阶`) 3-TONE PLAZA, 3D LIT FLAGSHIPS (`UNIQLO`, `STARBUCKS`) & PATIO UMBRELLAS (`sv_09` & `sv_10`)
    # =========================================================================
    m_terracotta_paver = ir_st.mat("天阶·陶土红花岗岩广场砖", "#985244", kind="stone", rough=0.52, tile_m=1.6)
    ex_st.box((-896.0, 517.0, 0.152), (226.0, 42.0, 0.016), m_shop.stone_travertine)
    # Terracotta-red granite carpet insets + dark-basalt framing grid + cast-iron linear drainage grates!
    for px_c in np.linspace(-992.0, -804.0, 9):
        ex_st.box((float(px_c), 517.0, 0.158), (16.5, 22.0, 0.012), m_terracotta_paver)
        ex_st.box((float(px_c) + 11.75, 517.0, 0.160), (0.55, 39.5, 0.012), m_shop.basalt_strip)
    for gy_d in (501.2, 532.8):
        ex_st.box((-896.0, gy_d, 0.161), (222.0, 0.36, 0.012), m_shop.grate_iron)

    # Ground-floor 3.2m-deep 3D Illuminated Flagship Stores along North & South Arcades under the 220m Sky-Screen!
    the_place_shops = [
        ("UNIQLO 优衣库", "THE PLACE FLAGSHIP", m_shop.brand_uniqlo_red, m_shop.sign_glow_white, m_shop.stone_travertine, "luxury"),
        ("STARBUCKS 星巴克臻选", "THE PLACE ROASTERY", m_shop.brand_starbucks, m_shop.sign_glow_white, m_shop.stone_dark_flamed, "cafe"),
        ("ZARA · 世贸天阶旗舰店", "WOMAN · MAN · KIDS", m_shop.stone_dark_flamed, m_shop.sign_glow_white, m_shop.stone_dark_flamed, "luxury"),
        ("THE PLACE BISTRO", "ARTISAN COFFEE & WINE", m_shop.stone_travertine, m_shop.sign_glow_gold, m_shop.stone_travertine, "cafe"),
        ("SEPHORA 丝芙兰", "BEAUTY STUDIO", m_shop.stone_dark_flamed, m_shop.sign_glow_white, m_shop.stone_dark_flamed, "luxury"),
        ("luckin coffee 瑞幸", "SKY SCREEN CAFE", m_shop.brand_luckin, m_shop.sign_glow_white, m_shop.stone_granite_grey, "cafe"),
    ]
    for idx_s, sx_p in enumerate(np.arange(-994.0, -802.0, 14.8)):
        if any(abs(float(sx_p) - ex_el) < 8.0 for ex_el in (-942.0, -902.0, -854.0)):
            continue
        for wy_s, syaw_s in ((536.2, 0.0), (497.8, math.pi)):
            b_zh, b_sub, fmat, tmat, frm, sty = the_place_shops[(idx_s + (0 if wy_s > 517 else 3)) % len(the_place_shops)]
            sp_bay = ex_st.child((float(sx_p), wy_s, 0.155), syaw_s)
            _build_3d_lit_shop_unit(sp_bay, ir_st, m_shop, cc0_props, 13.6, 5.8, 3.2, b_zh, b_sub, fmat, tmat, frm, sty, rng)
            if sty == "cafe" and "outdoor_table_chair_set_01" in cc0_props:
                for tx_o in (-3.2, 3.2):
                    wx, wy, wz = sp_bay.to_world((tx_o, -2.6, 0.0))
                    if _safe_cam(wx, wy, 4.5):
                        ir_st.add_instance(cc0_props["outdoor_table_chair_set_01"], (wx, wy, wz), syaw_s, 1.0)
                        ir_st.add_instance("bj_umbrella_cream", (wx, wy, wz), syaw_s, 1.0)

    # =========================================================================
    # 2. WANDA PLAZA SOUTH FORECOURT, ENTRANCE A MARQUEE, GIANT BLUE-SKY LED BILLBOARD & TOPIARIES (`sv_11` & `sv_12`)
    # =========================================================================
    ex_st.box((766.0, -329.0, 0.150), (262.0, 36.0, 0.014), m_st.plaza_light)
    for gx_w in np.arange(644.0, 892.0, 12.0):
        ex_st.box((float(gx_w), -329.0, 0.156), (0.48, 35.5, 0.010), m_shop.basalt_strip)

    # Wanda Plaza Entrance A Cantilevered Glass-and-Steel Marquee (`(752.0, -310.2, 0.15)`, yaw = 0 facing South toward Jianguo Rd!)
    w_ent = ex_st.child((752.0, -310.2, 0.15), 0.0)
    w_ent.box((0.0, -3.4, 5.65), (22.0, 6.8, 0.34), m_shop.steel_ibeam)
    w_ent.box((0.0, -3.4, 5.86), (21.4, 6.4, 0.06), m_shop.glass_shop)
    w_ent.box((0.0, -6.75, 6.35), (22.2, 0.35, 1.35), m_shop.brand_uniqlo_red)
    w_ent.text_3d("万达广场  1号门  WANDA PLAZA", (0.0, -6.96, 6.38), 0.68, m_shop.sign_glow_white, max_width=19.5, depth=0.06)
    for cx_e in (-9.2, 9.2):
        w_ent.cylinder((cx_e, -6.2, 0.0), (cx_e, -6.2, 5.6), 0.28, m_shop.chrome, segments=14)
    # 3D Lit Wanda Ground-Floor Retail Row along South Facade (`Y = -310.2`)
    wanda_ground_shops = [
        ("STARBUCKS 星巴克", "WANDA CBD CAFE", m_shop.brand_starbucks, m_shop.sign_glow_white, m_shop.stone_dark_flamed, "cafe"),
        ("黄金珠宝 · 周大福", "CHOW TAI FOOK", m_shop.stone_dark_flamed, m_shop.sign_glow_gold, m_shop.stone_travertine, "luxury"),
        ("华为智能生活馆", "HUAWEI FLAGSHIP", m_shop.stone_dark_flamed, m_shop.sign_glow_white, m_shop.stone_dark_flamed, "luxury"),
        ("luckin coffee 瑞幸", "CBD WANDA STORE", m_shop.brand_luckin, m_shop.sign_glow_white, m_shop.stone_granite_grey, "cafe"),
        ("中国招商银行", "CMB WEALTH CENTER", m_shop.stone_travertine, m_shop.brand_icbc_red, m_shop.stone_travertine, "bank"),
    ]
    for wi, wx_s in enumerate((668.0, 692.0, 716.0, 788.0, 812.0, 836.0, 862.0)):
        b_zh, b_sub, fmat, tmat, frm, sty = wanda_ground_shops[wi % len(wanda_ground_shops)]
        _build_3d_lit_shop_unit(ex_st.child((wx_s, -310.2, 0.15), 0.0), ir_st, m_shop, cc0_props, 14.2, 6.0, 3.2, b_zh, b_sub, fmat, tmat, frm, sty, rng)

    # Freestanding Giant Corner Blue-Sky Botanical LED Billboard (`sv_11` left foreground, `(654.0, -327.0, 0.15)`, angled SE!)
    bb = ex_st.child((654.0, -327.0, 0.15), 0.24)
    for bx_p in (-4.4, 4.4):
        bb.cylinder((bx_p, 0.0, 0.0), (bx_p, 0.0, 3.2), 0.34, m_shop.steel_ibeam, segments=14)
    bb.box((0.0, 0.0, 6.95), (12.4, 0.68, 7.6), m_shop.steel_ibeam)
    bb.poster_quad((0.0, -0.36, 6.95), 11.8, 7.0, m_shop.gfx_wanda_sky)

    # Raised Granite Shrub Planter Beds + Sculpted `bj_topiary_ball` Spheres + Wrought-Iron Hedgerow (`sv_11` & `sv_12`!)
    for bx_bed in (682.0, 722.0, 782.0, 824.0, 866.0):
        ex_st.box((bx_bed, -338.5, 0.36), (18.0, 3.8, 0.44), m_st.plaza_dark)
        ex_st.box((bx_bed, -338.5, 0.68), (17.2, 3.1, 0.48), m_st.hedge)
        for tx_ball in (-6.2, 0.0, 6.2):
            if _safe_cam(bx_bed + tx_ball, -334.8, 3.5):
                ir_st.add_instance("bj_topiary_ball", (bx_bed + tx_ball, -334.8, 0.155), rng.uniform(0, math.tau), 1.08)
    # Continuous Wrought-Iron Clipped Hedgerow + Wide Overarching Cathedral Sophora Trees along Jianguo Rd North Sidewalk (`sv_12`!)
    for hx_jg in np.arange(625.0, 1045.0, 7.6):
        if _safe_cam(float(hx_jg), -350.2, 3.5):
            ir_st.add_instance("bj_iron_hedge_planter", (float(hx_jg), -350.2, 0.145), 0.0, 1.0)
        if int(round(hx_jg)) % 15 == 0 and _safe_cam(float(hx_jg) + 3.8, -350.2, 4.2):
            ir_st.add_instance(rng.choice(tree_groups["sophora"]), (float(hx_jg) + 3.8, -350.2, 0.145), rng.uniform(0, math.tau), 1.16)
            ir_st.add_instance("bj_tree_pit_sophora", (float(hx_jg) + 3.8, -350.2, 0.145), 0.0, 1.0)

    # =========================================================================
    # 3. WFC 6 VERTICAL POSTER TOTEMS, E-MOPED ROW, HUJIALOU VIADUCT, SUBWAY EXIT D & 36 RESIDENTIAL AC UNITS (`sv_13` & `sv_14`)
    # =========================================================================
    # WFC South Granite Forecourt (`X = [-350, -200], Y = [717, 736]`) + 6 Vertical Illuminated Street Poster Totems (`final_step_502.png`!)
    ex_st.box((-275.0, 725.5, 0.152), (146.0, 17.5, 0.014), m_st.plaza_light)
    for ti, tx_tot in enumerate(np.linspace(-304.0, -244.0, 6)):
        tot = ex_st.child((float(tx_tot), 719.2, 0.155), 0.0)
        tot.box((0.0, 0.0, 1.48), (1.36, 0.24, 2.86), m_shop.steel_ibeam)
        p_mat = m_shop.gfx_luxury_watch if ti % 2 == 0 else m_shop.gfx_luxury_fashion
        tot.poster_quad((0.0, -0.13, 1.52), 1.18, 2.36, p_mat)
        tot.child((0.0, 0.13, 1.52), math.pi).poster_quad((0.0, 0.0, 0.0), 1.18, 2.36, p_mat)
    # Row of parked delivery e-mopeds & shared bikes at kerb along Zhaofeng St (`final_step_502.png` foreground!)
    emopeds = veh_groups.get("emopeds", ["emoped_meituan"])
    bikes = veh_groups.get("bikes", ["bike_yellow"])
    for ei, ex_m in enumerate(np.arange(-316.0, -292.0, 1.35)):
        if _safe_cam(float(ex_m), 718.0, 3.2):
            proto_e = emopeds[ei % len(emopeds)] if ei % 3 != 2 else bikes[ei % len(bikes)]
            ir_st.add_instance(proto_e, (float(ex_m), 718.0, 0.145), math.pi * 0.48 + rng.uniform(-0.12, 0.12), 1.0)

    # Hujialou Subway Station Exit D (`地铁呼家楼站 D口`, `(-105.5, 868.0, 0.145)`, facing East toward East 3rd Ring Road, `sv_13`!)
    _build_guomao_subway_entrance(
        ex_st, ir_st, m_shop,
        (-106.5, 868.0, 0.145), math.pi, "D",
        bikes, emopeds, rng,
        station_zh="呼家楼站",
        station_en_lines="Hujialou Sta.   Line 6 · Line 10",
    )

    # 36 Real 3D Poly Haven `ph_exterior_aircon_unit` Outdoor AC Units mounted across the 7-Story Hujialou Residential Walk-Up (`sv_13`!)
    ac_pid = cc0_props.get("exterior_aircon_unit", "bldg_ac_unit")
    for fl in range(1, 7):
        zf_ac = 1.25 + fl * 3.02
        for by_ac in np.linspace(864.5, 911.5, 12):
            if rng.random() < 0.62:
                ir_st.add_instance(ac_pid, (-119.35, float(by_ac) + 1.15, zf_ac), 0.0, 0.96)

    # Hujialou Elevated Viaduct (`呼家楼桥`, `X ≈ -73.5, Y = 665 .. 1315, z_peak = 6.3 m`, `sv_13`!)
    ir_st.category = "03_Guomao_Overpass"
    hjl_pts = _height_span_samples([(-71.5, 665.0), (-73.2, 860.0), (-74.8, 1095.0), (-76.0, 1315.0)], 0.0, 125.0, 525.0, 650.0, z_peak=6.3, step_m=11.0)
    extra_bridge_cars.extend(
        _extrude_viaduct_ribbon(ir_st, "东三环呼家楼跨线立交桥_HujialouViaduct", hjl_pts, deck_width=22.5, girder_depth=1.58, m=m_st, pier_every_m=34.0, lanes_each_way=3)
    )
    hjl_sign = ir_st.batch("呼家楼桥蓝色桥名牌_HujialouBridgeSigns")
    for sy_h, syaw_h, lbl_h in ((738.0, 0.0, "呼家楼桥   东三环北路"), (835.0, math.pi * 0.5, "东三环北路   京广桥 · 三元桥")):
        pl = hjl_sign.child((-61.8 if syaw_h > 0.1 else -72.8, sy_h, 5.55), syaw_h)
        pl.box((0, 0, 0), (6.2, 0.14, 1.02), m_st.sign_blue)
        pl.text_3d(lbl_h, (0, -0.09, 0.0), 0.42, m_st.sign_white, max_width=5.6, depth=0.04)

    # =========================================================================
    # 4. SOUTH ZONE: TONGHUI RIVER (`通惠河` z=-1.15m), CARVED STONE BALUSTRADES, ARCH FOOTBRIDGES, WEEPING WILLOWS & EXPRESSWAY (`sv_15` & `sv_16`)
    # =========================================================================
    ir_st.category = "02_CBD_Central_Park"
    rv = ir_st.batch("通惠河翡翠河道与庆丰公园雕花石栏拱桥_TonghuiRiver_QingfengPark")
    m_jade_water = ir_st.mat("通惠河·春翠深碧河水", "#1c433d", kind="water", rough=0.032, metal=0.16, tile_m=4.5)
    m_bal_stone = ir_st.mat("通惠河·汉白玉芝麻白雕花石栏", "#d5d3cc", kind="stone", rough=0.54, tile_m=1.4)
    m_emb_stone = ir_st.mat("通惠河·浆砌花岗岩驳岸挡墙", "#7b7a75", kind="stone", rough=0.68, tile_m=2.4)

    # Prototype for 2.6m Carved Beijing Granite River Balustrade Bay (`bj_river_balustrade`, 1:1 from `sv_15`!)
    ir_st.category = "04_Prototypes"
    bal = ir_st.batch("通惠河雕花石栏杆单元_RiverBalustrade", proto_id="bj_river_balustrade")
    bay_l = 2.60
    # End stone post with lotus-cap finial (`0.24 x 0.24 x 1.18m`)
    bal.box((0.0, 0.0, 0.56), (0.24, 0.24, 1.12), m_bal_stone)
    bal.box((0.0, 0.0, 1.16), (0.30, 0.30, 0.08), m_bal_stone)
    bal.box((0.0, 0.0, 1.25), (0.18, 0.18, 0.12), m_bal_stone)
    # Bottom continuous stone plinth, top molded coping rail, and 2 carved relief screen panels with open cloud slots!
    bal.box((bay_l * 0.5, 0.0, 0.11), (bay_l - 0.20, 0.20, 0.22), m_bal_stone)
    bal.box((bay_l * 0.5, 0.0, 0.98), (bay_l - 0.20, 0.22, 0.13), m_bal_stone)
    bal.box((bay_l * 0.5, 0.0, 0.55), (0.14, 0.16, 0.68), m_bal_stone)
    for px_pan in (bay_l * 0.25, bay_l * 0.75):
        bal.box((px_pan, 0.0, 0.55), (bay_l * 0.38, 0.10, 0.56), m_bal_stone)
        bal.box((px_pan, 0.0, 0.55), (bay_l * 0.24, 0.14, 0.34), m_bal_stone)

    ir_st.category = "02_CBD_Central_Park"
    # Recessed Emerald-Jade Water Surface (`z = -1.15 m`) + Dark Riverbed (`z = -2.10 m`) + Coursed Granite Masonry Embankments (`z = -1.30 .. +0.22 m`)
    rv.paint_shapely(sp.tonghui_canal_poly, -1.15, m_jade_water)
    rv.paint_shapely(sp.tonghui_canal_poly, -2.10, m_emb_stone)

    river_ls = LineString(TONGHUI_RIVER_KNOTS)
    emb_ring = river_ls.buffer(17.45, cap_style="flat", join_style="mitre").difference(sp.tonghui_canal_poly)
    rv.extrude_shapely(emb_ring, -1.35, 0.20, wall_mat=m_emb_stone, top_mat=m_bal_stone)

    # South Bank Qingfeng Park Riverside Promenade (`offset = -17.45 .. -26.5 m`, `z = 0.165 m`) & North Bank Walk (`+17.45 .. +24.5 m`)
    south_prom = river_ls.parallel_offset(21.8, "right").buffer(4.3, cap_style="flat").difference(sp.drive_surface.buffer(1.0))
    north_prom = river_ls.parallel_offset(21.0, "left").buffer(3.4, cap_style="flat").difference(sp.drive_surface.buffer(1.0))
    rv.paint_shapely(south_prom, 0.165, m_st.asphalt_sub, skirt_z=-0.02, skirt_mat=m_st.curb)
    rv.paint_shapely(north_prom, 0.165, m_st.plaza_light, skirt_z=-0.02, skirt_mat=m_st.curb)

    # Continuous 3D Carved Stone Balustrades, 90+ Weeping Willows (`垂柳`), Topiaries (`球形黄杨`), Cypresses & Benches along Tonghui River!
    r_len = river_ls.length
    willows = tree_groups.get("willow", tree_groups["sophora"])
    footbridge_s_positions = []

    for s_rv in np.arange(8.0, r_len - 8.0, bay_l):
        p0 = river_ls.interpolate(float(s_rv))
        p1 = river_ls.interpolate(min(r_len, float(s_rv + bay_l)))
        ang_r = math.atan2(p1.y - p0.y, p1.x - p0.x)
        nx_r, ny_r = -math.sin(ang_r), math.cos(ang_r)
        # Skip across East 3rd Ring Road Highway Bridge (`x in [-115, -49]`)
        if -115.5 < p0.x < -48.5:
            continue
        # Leave 4.5m landing openings for the 2 Scenic Arched Pedestrian Footbridges (`x ≈ -245` & `x ≈ +185`)
        if abs(p0.x - (-245.0)) < 3.2 or abs(p0.x - 185.0) < 3.2:
            if abs(p0.x - (-245.0)) < 1.4 or abs(p0.x - 185.0) < 1.4:
                footbridge_s_positions.append((p0.x, p0.y, ang_r))
            continue

        for bank_sgn in (-1.0, 1.0):
            bx = p0.x + nx_r * (bank_sgn * 17.32)
            by = p0.y + ny_r * (bank_sgn * 17.32)
            ir_st.add_instance("bj_river_balustrade", (bx, by, 0.20), ang_r, 1.0, category="02_CBD_Central_Park")

    # Plant Botanical Weeping Willows (`tree_willow_v1..2`), Clipped Hedges, Spherical Topiaries & Conical Cypresses (`sv_15` 1:1!)
    for idx_w, s_tr in enumerate(np.arange(18.0, r_len - 18.0, 15.5)):
        pt = river_ls.interpolate(float(s_tr))
        if -122.0 < pt.x < -42.0:
            continue
        p_nxt = river_ls.interpolate(min(r_len, float(s_tr + 2.0)))
        ang_r = math.atan2(p_nxt.y - pt.y, p_nxt.x - pt.x)
        nx_r, ny_r = -math.sin(ang_r), math.cos(ang_r)

        # South Bank & North Bank Weeping Willows leaning over the stone balustrade & emerald water!
        for bank_sgn in (-1.0, 1.0):
            if bank_sgn > 0 and idx_w % 2 == 1:
                continue
            wx = pt.x + nx_r * (bank_sgn * 19.3)
            wy = pt.y + ny_r * (bank_sgn * 19.3)
            if _safe_cam(wx, wy, 4.0) and not shapely.contains_xy(sp.drive_surface, wx, wy):
                ir_st.add_instance(rng.choice(willows), (wx, wy, 0.165), rng.uniform(0, math.tau), rng.uniform(0.96, 1.18))

        # South Bank Qingfeng Park Alternating Boxwood Hedge Strips + `bj_topiary_ball` Spheres + `bj_cypress_cone` Cypresses (`sv_15`!)
        sx_h = pt.x - nx_r * 27.6
        sy_h = pt.y - ny_r * 27.6
        if _safe_cam(sx_h, sy_h, 3.8) and not shapely.contains_xy(sp.drive_surface, sx_h, sy_h):
            rv.child((sx_h, sy_h, 0.16), ang_r).box((0.0, 0.0, 0.32), (8.2, 1.25, 0.64), m_st.hedge)
            tx_b = pt.x - nx_r * 27.6 + math.cos(ang_r) * 6.2
            ty_b = pt.y - ny_r * 27.6 + math.sin(ang_r) * 6.2
            if _safe_cam(tx_b, ty_b, 3.2):
                ir_st.add_instance("bj_topiary_ball", (tx_b, ty_b, 0.16), rng.uniform(0, math.tau), 1.15)
            if idx_w % 2 == 0:
                cx_p = pt.x - nx_r * 33.5
                cy_p = pt.y - ny_r * 33.5
                if _safe_cam(cx_p, cy_p, 4.2):
                    ir_st.add_instance("bj_cypress_cone", (cx_p, cy_p, 0.02), rng.uniform(0, math.tau), rng.uniform(0.92, 1.16))
            else:
                gx_p = pt.x - nx_r * 35.0
                gy_p = pt.y - ny_r * 35.0
                if _safe_cam(gx_p, gy_p, 4.5):
                    ir_st.add_instance(rng.choice(tree_groups["ginkgo"] + tree_groups["sophora"]), (gx_p, gy_p, 0.02), rng.uniform(0, math.tau), 1.08)
            if idx_w % 3 == 1 and "painted_wooden_bench" in cc0_props:
                bx_b = pt.x - nx_r * 25.4
                by_b = pt.y - ny_r * 25.4
                if _safe_cam(bx_b, by_b, 3.8):
                    ir_st.add_instance(cc0_props["painted_wooden_bench"], (bx_b, by_b, 0.165), ang_r + math.pi, 1.0)

    # 2 Scenic Arched Stone-and-Steel Pedestrian Footbridges over Tonghui River (`x = -245` & `x = +185`, `sv_15` mid-ground!)
    for fbx in (-245.0, 185.0):
        s_proj = river_ls.project(shapely.Point(fbx, -860.0))
        p_c = river_ls.interpolate(s_proj)
        p_n = river_ls.interpolate(min(r_len, s_proj + 2.0))
        ang_fb = math.atan2(p_n.y - p_c.y, p_n.x - p_c.x)
        fb = rv.child((p_c.x, p_c.y, 0.0), ang_fb + math.pi * 0.5)  # Local +X crosses canal from South (-19m) to North (+19m)!
        n_seg_b = 18
        xs_b = np.linspace(-18.8, 18.8, n_seg_b + 1)
        for bi in range(n_seg_b):
            xa, xb = float(xs_b[bi]), float(xs_b[bi + 1])
            za = 0.22 + 2.85 * math.cos(math.pi * 0.5 * (xa / 18.8)) ** 1.35
            zb = 0.22 + 2.85 * math.cos(math.pi * 0.5 * (xb / 18.8)) ** 1.35
            fb.beam((xa, 0.0, za - 0.24), (xb, 0.0, zb - 0.24), 4.6, 0.48, m_bal_stone)
            fb.beam((xa, 0.0, za + 0.04), (xb, 0.0, zb + 0.04), 4.2, 0.08, m_st.plaza_dark)
            for sgn_r in (-1.0, 1.0):
                fb.beam((xa, sgn_r * 2.12, za + 0.58), (xb, sgn_r * 2.12, zb + 0.58), 0.10, 0.96, m_st.glass_clear)
                fb.beam((xa, sgn_r * 2.12, za + 1.08), (xb, sgn_r * 2.12, zb + 1.08), 0.16, 0.10, m_bal_stone)

    # East 3rd Ring Road `通惠河桥` Stone Bridge Parapets & Arch Fascia (`x in [-114, -50]`)
    p_br = river_ls.interpolate(river_ls.project(shapely.Point(-82.0, -885.0)))
    ebr = rv.child((p_br.x, p_br.y, 0.0), 0.086)
    for sgn_x in (-1.0, 1.0):
        ebr.box((sgn_x * 30.5, 0.0, -0.45), (1.2, 35.5, 1.35), m_st.bridge_conc)
        for ky in np.arange(-15.5, 16.0, 2.6):
            ir_st.add_instance("bj_river_balustrade", ebr.to_world((sgn_x * 30.5, float(ky), 0.18)), 0.086 + math.pi * 0.5, 1.0)

    # Tonghui North Road Expressway Overhead Directional Gantry (`sv_16_tonghui_north_expressway.png`!)
    ir_st.category = "05_Beijing_StreetLife"
    th_sign = ir_st.batch("通惠河北路快速路龙门架_TonghuiExpresswaySigns")
    _build_highway_gantry_sign(
        th_sign,
        (215.0, -826.5, 0.0),
        0.086,
        16.5,
        ("↑ 四惠桥   京通快速   东四环", "↗ 国贸桥   东三环中路   CBD核心区"),
        m_st,
        green_highway=True,
    )

    return extra_bridge_cars
