"""Unified `1.8 x 2.0 km` Greater Taiyanggong Custom District Builder (`taiyanggong-master`, `rev_03_polish`).
Bounds: `[-2150.0, 5950.0, -350.0, 7950.0]` in global Guomao ENU meters.

Eliminates the legacy `E = -1000` tile cutoff (`Pano_C09_NE_F/R`, `Pano_C09_HK_R`, `BEV_06`) and reconstructs:
1. CapitaMall Taiyanggong (`凯德MALL·太阳宫` — `TYG_02_facade`, `TYG_02_axis`, `C09_KD_F/R`):
   - Sweeping curved/multi-faceted champagne-cream & brushed silver-grey horizontal-ribbon + reflective
     sky-blue curtain-wall commercial complex, grand double-height glazed NE entrance atrium, colorful
     `凯德MALL CapitaMall` 3D emblem & tenant lightboxes (`海底捞火锅`, `BHG 生活超市`, `韩式烤肉`, `苏式汤面`,
     `SEPHORA`), green-white chevron canopy, Line 10 Taiyanggong Station Exit C pavilion + shared bikes,
     rear 16F silver-grey office tower, SW 15F blue diagrid `冠捷/太阳宫大厦`, and surrounding `25-32F`
     modern residential/office towers (`太阳公元`, `新纪家园`, `丰和园`, `凤凰城`, `冠城大通澜石`).
2. Taiyanggong Middle Rd × Taiyanggong North St Crossroad (`C09_BY_F/R`, `C09_HK_F/R`):
   - Authentic road cross-section transitions, 3F grey-stone `中国联通` corner commercial podium,
     `26-32F` terracotta-orange & ivory-white `太阳公元` residential cluster, 2F white `中建玖合府`
     pavilion behind tile-coped green garden wall, L-frame traffic signal gantries, blue `↑太阳宫中路`
     & green `太阳宫北街` street signs, white U-top guardrails, and continuous auxiliary parked cars.
3. Taiyanggong North Corridor / Xibahe / Shaoyaoju / Wangjing Bridge (`C09_NE_F/R` to `E=-350, N=7950`):
   - Full multi-lane dark asphalt roads extending past North 4th Ring (`E=-350, N=7950`), signalized
     median opening with cantilever double-green traffic lights, grey-tile-coped white compound wall
     (`灰瓦压顶白院墙`) + 2F blue-white annex + red-brick pitched-roof `人朝分实验学校`, Taiyanggong Park
     surface parking lot & twin telecom towers, `20-28F` residential towers on BOTH sides of `C09_NE_F/R`,
     and continuous `7.5m`-spaced mature winter street trees.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
import shutil
import sqlite3
import time
from typing import Any, Dict, List, Tuple

import shapely as s

from beijing_assets import foliage
from ir_model import DistrictIR, triangulate_shapely_polygon
from hepingli_polish.master_builder.arch_helpers import (
    add_ac_unit,
    add_beijing_arch_guardrail,
    add_grey_tile_white_wall,
    add_shared_bikes_row,
    add_wrought_iron_compound_wall,
    clip_segment_against_cameras,
    is_cam_clear_xy,
    load_street_camera_eyes,
    min_cam_dist_xy,
    oriented_box,
    signboard_3d,
    wall_text_yaw,
)
from hepingli_polish.master_builder.bev_plan import (
    OSM_SQLITE,
    REPO_ROOT,
    REV_DIR,
    REV_SUBDIR,
    ROAD_HALF_WIDTH,
    TAIYANGGONG_BOUNDS,
)

TYG_HERO_SKIP_OSM_IDS = {
    "w669450403",  # CapitaMall Taiyanggong (凯德MALL)
    "w669450402",  # Taiyanggong Plaza (太阳宫广场)
    "w816857627",  # TPV / Taiyanggong Tower (冠捷大厦/太阳宫大厦)
    "w331378730",  # Underground Subway Line 10 Taiyanggong Station box
    "w121375745",  # Underground Subway Shaoyaoju Station box
}


def make_taiyanggong_palette(ir: DistrictIR) -> Dict[str, int]:
    p: Dict[str, int] = {}
    # Ground, dark asphalt roads, pavers, grass & water (explicit realistic sRGB, never #ffffff!)
    p["ground"] = ir.mat("TYG_urban_ground", "#666963", kind="paver", rough=0.88)
    p["sidewalk"] = ir.mat("TYG_granite_sidewalk", "#928f88", kind="paver", rough=0.78)
    p["plaza_stone"] = ir.mat("TYG_champagne_plaza_paver", "#b8b2a6", kind="paver", rough=0.68)
    p["curb"] = ir.mat("TYG_granite_curb", "#aba79e", kind="stone", rough=0.72)
    p["asphalt"] = ir.mat("TYG_road_dark_asphalt", "#32363d", kind="asphalt", rough=0.82)
    p["aux_asphalt"] = ir.mat("TYG_aux_asphalt", "#393e46", kind="asphalt", rough=0.84)
    p["brick_island"] = ir.mat("TYG_divider_brick_paver", "#8f6f63", kind="paver", rough=0.80)
    p["park_grass"] = ir.mat("TYG_park_lawn", "#465e3b", rough=0.86)
    p["hedge_green"] = ir.mat("TYG_clipped_boxwood_hedge", "#2d4728", rough=0.82)
    p["hedge_leaf"] = ir.mat("TYG_clipped_boxwood_top", "#3a5832", rough=0.78)
    p["water"] = ir.mat("TYG_river_water", "#2d5152", rough=0.14, metal=0.10)

    # Road markings, guardrails, poles & signage
    p["line_white"] = ir.mat("TYG_lane_white", "#e6e4dd", rough=0.56)
    p["line_yellow"] = ir.mat("TYG_lane_yellow", "#deb134", rough=0.56)
    p["guardrail_white"] = ir.mat("TYG_guardrail_white", "#e7eaee", kind="metal", rough=0.32, metal=0.30)
    p["guardrail_foot"] = ir.mat("TYG_guardrail_foot", "#2a2d32", rough=0.74)
    p["pole_white"] = ir.mat("TYG_streetlight_white_pole", "#dfe3e8", kind="metal", rough=0.34, metal=0.45)
    p["pole_silver"] = ir.mat("TYG_gantry_galv_pole", "#9ba3ac", kind="metal", rough=0.36, metal=0.72)
    p["pole_dark"] = ir.mat("TYG_signal_charcoal_pole", "#3b3f46", kind="metal", rough=0.44, metal=0.58)
    p["sign_blue"] = ir.mat("TYG_traffic_sign_blue", "#1c4f99", rough=0.36, emit=0.36)
    p["sign_green"] = ir.mat("TYG_street_sign_green", "#1d6b47", rough=0.36, emit=0.34)
    p["sign_ivory"] = ir.mat("TYG_sign_ivory_text", "#ebe8e0", rough=0.38, emit=0.38)
    p["signal_green"] = ir.mat("TYG_traffic_light_green", "#29cc68", rough=0.25, emit=1.45)
    p["signal_red"] = ir.mat("TYG_traffic_light_red", "#d9322b", rough=0.25, emit=1.35)
    p["bollard_yellow"] = ir.mat("TYG_bollard_yellow", "#e3b227", rough=0.44)
    p["bridge_conc"] = ir.mat("TYG_viaduct_concrete", "#a3a19a", kind="concrete", rough=0.76)

    # CapitaMall Taiyanggong (`凯德MALL`) — Champagne-Cream, Brushed Silver-Grey Ribbons & Sky-Blue Reflective Glass
    p["cm_sky_glass"] = ir.mat("TYG_capitamall_sky_mirror_glass", "#5b82a6", kind="curtain_glass", rough=0.05, metal=0.26)
    p["cm_clear_glass"] = ir.mat("TYG_capitamall_atrium_clear_glass", "#6f8fa3", kind="clear_glass", rough=0.06, metal=0.10)
    p["cm_shop_glass"] = ir.mat("TYG_storefront_clear_glass", "#5a788a", kind="storefront_glass", rough=0.07, metal=0.08)
    p["cm_champagne"] = ir.mat("TYG_capitamall_champagne_ribbon", "#d6ccb9", kind="metal", rough=0.32, metal=0.46)
    p["cm_cream_stone"] = ir.mat("TYG_capitamall_travertine_stone", "#dcd3c2", kind="stone", rough=0.58)
    p["cm_silver_fin"] = ir.mat("TYG_capitamall_silver_grey_alu", "#a7b0b8", kind="metal", rough=0.30, metal=0.68)
    p["cm_slate_dark"] = ir.mat("TYG_capitamall_charcoal_trim", "#343942", kind="metal", rough=0.40, metal=0.52)
    p["cm_canopy_green"] = ir.mat("TYG_capitamall_chevron_green", "#2b6e4c", rough=0.38, metal=0.24)
    p["cm_carousel_pink"] = ir.mat("TYG_carousel_pastel_pink", "#d6748e", rough=0.40, emit=0.35)
    p["cm_logo_teal"] = ir.mat("TYG_capitamall_logo_blue", "#174b7a", rough=0.32, emit=0.45)

    # Tenant Lightboxes & Retail Interiors
    p["blind_bright"] = ir.mat("TYG_mall_daylight_backer_a", "#d9e0e6", rough=0.72)
    p["blind_champagne"] = ir.mat("TYG_mall_daylight_backer_b", "#dfd7c8", rough=0.72)
    p["shop_lit"] = ir.mat("TYG_shop_warm_interior", "#f3dfb8", rough=0.38, emit=0.82)
    p["ad_haidilao"] = ir.mat("TYG_ad_haidilao_red", "#c22d28", rough=0.36, emit=0.44)
    p["ad_bhg_dark"] = ir.mat("TYG_ad_bhg_charcoal", "#292c32", rough=0.38, emit=0.28)
    p["ad_gold"] = ir.mat("TYG_ad_gold_trim", "#d9a93b", kind="metal", rough=0.30, metal=0.65, emit=0.40)
    p["ad_coral"] = ir.mat("TYG_ad_coral_dining", "#ba3e3a", rough=0.38, emit=0.40)
    p["ad_festival_blue"] = ir.mat("TYG_ad_led_festival_blue", "#2c5f9e", rough=0.34, emit=0.46)
    p["ad_wine"] = ir.mat("TYG_totem_wine_red", "#7d242b", rough=0.40, emit=0.30)
    p["subway_navy"] = ir.mat("TYG_subway_line10_navy", "#193f7a", rough=0.34, emit=0.45)
    p["subway_stone"] = ir.mat("TYG_subway_light_granite", "#cfd3d7", kind="stone", rough=0.58)

    # Taiyanggong High-Rise Residential & Institutional Architecture (`太阳公元`, `新纪家园`, `丰和园`, `冠城大通澜石`, `人朝分`)
    p["tygy_terracotta"] = ir.mat("TYG_taiyanggongyuan_terracotta", "#b35c44", kind="stone", rough=0.72)
    p["tygy_ivory"] = ir.mat("TYG_taiyanggongyuan_ivory_rib", "#e3dfd6", kind="plaster", rough=0.68)
    p["tower_warm_stone"] = ir.mat("TYG_tower_warm_beige_stone", "#cbbca5", kind="stone", rough=0.66)
    p["tower_tan_brown"] = ir.mat("TYG_tower_sand_brown", "#a88f73", kind="stone", rough=0.70)
    p["tower_champagne"] = ir.mat("TYG_tower_champagne_plaster", "#d8ceb9", kind="plaster", rough=0.72)
    p["unicom_grey_stone"] = ir.mat("TYG_unicom_classical_grey_stone", "#7c8086", kind="stone", rough=0.68)
    p["unicom_dark_stone"] = ir.mat("TYG_unicom_plinth_granite", "#52565c", kind="stone", rough=0.72)
    p["jiuhe_white"] = ir.mat("TYG_jiuhefu_white_panel", "#e4e6e8", kind="metal", rough=0.44, metal=0.22)
    p["garden_wall_green"] = ir.mat("TYG_eco_hoarding_green", "#2f5732", rough=0.80)
    p["school_red_brick"] = ir.mat("TYG_school_red_brick", "#96483a", kind="brick", rough=0.80)
    p["school_roof_tile"] = ir.mat("TYG_school_pitched_red_tile", "#823d32", rough=0.72)
    p["school_blue_panel"] = ir.mat("TYG_school_annex_blue", "#2d6da3", kind="metal", rough=0.42, metal=0.28)
    p["compound_white_wall"] = ir.mat("TYG_compound_white_plaster", "#e6e4dd", kind="plaster", rough=0.74)
    p["compound_grey_tile"] = ir.mat("TYG_compound_grey_coping_tile", "#4e5257", rough=0.68)
    p["diagrid_blue_glass"] = ir.mat("TYG_tpv_diagrid_sky_glass", "#4d799e", kind="curtain_glass", rough=0.06, metal=0.24)
    p["window_glass"] = ir.mat("TYG_res_window_glass", "#455d70", kind="glass", rough=0.09, metal=0.14)
    p["roof_conc"] = ir.mat("TYG_roof_concrete", "#787b7f", kind="concrete", rough=0.84)

    # Trees & Shared Bikes
    p["bark"] = ir.mat("TYG_tree_bark", "#4d443b", rough=0.88)
    p["twig"] = ir.mat("TYG_tree_winter_twig", "#574d43", rough=0.84)
    p["lime"] = ir.mat("TYG_tree_whitewash", "#e5e3dc", rough=0.82)
    p["pine_dark"] = ir.mat("TYG_pine_dark", "#263e2b", rough=0.78)
    p["pine_mid"] = ir.mat("TYG_pine_mid", "#324f37", rough=0.76)
    p["bike_yellow"] = ir.mat("TYG_bike_meituan", "#e3b522", rough=0.38, metal=0.22)
    p["bike_blue"] = ir.mat("TYG_bike_hellobike", "#2673c4", rough=0.38, metal=0.22)
    p["bike_green"] = ir.mat("TYG_bike_didibike", "#279e71", rough=0.38, metal=0.22)
    p["bike_tire"] = ir.mat("TYG_bike_rubber", "#24262a", rough=0.82)
    p["ac_body"] = ir.mat("TYG_ac_offwhite", "#dcd8d0", rough=0.62)
    p["ac_grille"] = ir.mat("TYG_ac_grille", "#31343a", rough=0.55)
    return p


def _paint_poly(batch: Any, poly: Any, z: float, mat: int) -> None:
    for part in s.get_parts(poly):
        if part.geom_type == "Polygon" and part.area > 0.2:
            xy, faces, _ = triangulate_shapely_polygon(part)
            if len(faces):
                batch.mesh([(float(x), float(y), z) for x, y in xy], faces.tolist(), mat)


def _rot_rect_poly(cx: float, cy: float, w: float, d: float, az_deg: float) -> s.Polygon:
    """Create a Shapely rectangle centered at `(cx, cy)` rotated to align with compass azimuth `az_deg`."""
    rad = math.radians(az_deg)
    ux, uy = math.sin(rad), math.cos(rad)  # along azimuth
    vx, vy = uy, -ux                       # right of azimuth
    hw, hd = 0.5 * w, 0.5 * d
    pts = [
        (cx - ux * hd - vx * hw, cy - uy * hd - vy * hw),
        (cx - ux * hd + vx * hw, cy - uy * hd + vy * hw),
        (cx + ux * hd + vx * hw, cy + uy * hd + vy * hw),
        (cx + ux * hd - vx * hw, cy + uy * hd - vy * hw),
    ]
    return s.Polygon(pts)


def _synthesize_taiyanggong_urban_blocks() -> List[Dict[str, Any]]:
    """Synthesize missing real-world residential towers & communities across `[-2150..-350, 5950..7950]`."""
    specs: List[Dict[str, Any]] = []

    def add_b(bid: str, cx: float, cy: float, w: float, d: float, az: float, lv: int, style: str, pitched: bool = False, retail: bool = False) -> None:
        fh = 3.6 if style in ("stone_office", "podium_stone") else 3.08
        specs.append({
            "id": bid,
            "name": bid,
            "poly": _rot_rect_poly(cx, cy, w, d, az),
            "height_m": round(lv * fh, 2),
            "levels": lv,
            "tier": "corridor" if (-1650 <= cx <= -500 and 6350 <= cy <= 7850) else "fabric",
            "style": style,
            "pitched": pitched,
            "has_retail": retail,
        })

    # 1. `太阳公元 / 新纪家园` High-Rise Cluster (`SE of 太阳宫中路`, `26-32F` terracotta-orange & ivory-white + champagne stone!)
    #    Visible in `TYG_02_axis`, `C09-KD-F`, `C09-BY-F/R`, `C09-HK-F/R`, `C09-NE-R`!
    tygy_towers = [
        ("tygy_s1", -1148.0, 6832.0, 44.0, 17.5, 38.0, 27, "warm_beige_tower"),
        ("tygy_s2", -1105.0, 6872.0, 46.0, 18.0, 38.0, 29, "warm_beige_tower"),
        ("tygy_s3", -1055.0, 6822.0, 42.0, 17.5, 38.0, 28, "tygy_orange_white"),
        ("tygy_n1", -1052.0, 6956.0, 38.0, 17.0, 38.0, 30, "tygy_orange_white"),
        ("tygy_n2", -1012.0, 6922.0, 40.0, 17.5, 38.0, 29, "tygy_orange_white"),
        ("tygy_n3", -974.0, 6888.0, 38.0, 17.0, 38.0, 28, "tygy_orange_white"),
        ("tygy_e1", -952.0, 6965.0, 38.0, 16.5, 42.0, 28, "tygy_orange_white"),
        ("tygy_e2", -908.0, 6928.0, 38.0, 16.5, 42.0, 27, "warm_beige_tower"),
        ("tygy_e3", -865.0, 6875.0, 42.0, 17.0, 42.0, 26, "warm_beige_tower"),
        # South corner of `太阳宫北街 × 太阳宫中路` (`C09-HK-F` ahead-right & `C09-HK-R` left foreground!):
        # 4F grey-stone stepped commercial podium + 30F `太阳公元` tower set safely SW of `太阳宫北街`!
        ("tygy_hk_podium", -1050.0, 6988.0, 46.0, 20.0, 48.0, 4, "podium_stone", False, True),
        ("tygy_hk_tower", -1042.0, 6972.0, 32.0, 16.5, 48.0, 30, "tygy_orange_white"),
    ]
    for tup in tygy_towers:
        add_b(*tup)

    # 2. `丰和园 / 火星园 / 冠城大通澜石` (`NW of 太阳宫中路`, `24-30F` warm terracotta-tan & stone-beige towers)
    #    Visible in `TYG_02_axis` left, `C09-KD-R` right, `C09-BY-R` right-skyline!
    nw_towers = [
        ("fhy_podium_w", -1434.0, 6684.0, 52.0, 22.0, 38.0, 5, "podium_stone", False, True),
        ("fhy_t1", -1488.0, 6662.0, 42.0, 17.0, 38.0, 26, "warm_beige_tower"),
        ("fhy_t2", -1462.0, 6610.0, 38.0, 17.0, 38.0, 27, "tan_brown_tower"),
        ("fhy_t3", -1535.0, 6618.0, 42.0, 17.5, 38.0, 28, "tygy_orange_white"),
        ("fhy_t4", -1545.0, 6548.0, 40.0, 17.0, 38.0, 25, "warm_beige_tower"),
        ("fhy_n1", -1385.0, 6785.0, 40.0, 17.0, 38.0, 26, "tygy_orange_white"),
        ("fhy_n2", -1332.0, 6852.0, 42.0, 17.5, 38.0, 27, "tan_brown_tower"),
        ("fhy_n3", -1272.0, 6928.0, 38.0, 16.5, 38.0, 25, "tan_brown_tower"),
        ("fhy_n4", -1230.0, 6998.0, 36.0, 16.5, 38.0, 24, "warm_beige_tower"),
        ("fhy_n5", -1288.0, 7042.0, 38.0, 16.5, 38.0, 26, "tan_brown_tower"),
    ]
    for tup in nw_towers:
        add_b(*tup)

    # 3. `人朝分实验学校` (`NW of 太阳宫中路, NE of 太阳宫北街`, `C09-NE-F/R` & `C09-HK-R`)
    #    Set back cleanly inside the grey-tile-coped white compound wall (`19m+` from main road centerlines!)
    add_b("rcf_blue_annex", -1012.0, 7215.0, 28.0, 12.5, 36.0, 2, "school_blue_white")
    add_b("rcf_main_s", -1068.0, 7156.0, 56.0, 15.0, 36.0, 4, "school_red_pitched", True)
    add_b("rcf_main_m", -1042.0, 7248.0, 58.0, 15.5, 36.0, 4, "school_red_pitched", True)
    add_b("rcf_main_n", -1005.0, 7305.0, 52.0, 15.0, 36.0, 4, "school_red_pitched", True)

    # 4. NE Corridor `20-28F` Residential & Office High-Rise Clusters on BOTH Sides of `C09-NE-F/R`
    #    (`芍药居北里 / 太阳宫北里` on NW side + `尚家楼 / 太阳宫公园东侧 / 望京西路南口` on SE side, all the way to `E=-350, N=7950`!)
    ne_both_sides = [
        # NW side of `太阳宫中路` (`C09-NE-F` left-center horizon & `BEV_06`)
        ("ne_nw_01", -955.0, 7385.0, 42.0, 16.5, 36.0, 24, "warm_beige_tower", False, True),
        ("ne_nw_02", -912.0, 7448.0, 44.0, 17.0, 36.0, 26, "tygy_orange_white"),
        ("ne_nw_03", -868.0, 7510.0, 42.0, 17.0, 36.0, 25, "warm_beige_tower"),
        ("ne_nw_04", -822.0, 7572.0, 40.0, 16.5, 36.0, 26, "tan_brown_tower"),
        ("ne_nw_05", -998.0, 7465.0, 44.0, 17.0, 36.0, 23, "tan_brown_tower"),
        ("ne_nw_06", -945.0, 7545.0, 44.0, 17.0, 36.0, 27, "warm_beige_tower"),
        ("ne_nw_07", -885.0, 7635.0, 42.0, 17.5, 36.0, 25, "stone_office"),
        ("ne_nw_08", -745.0, 7745.0, 46.0, 18.0, 36.0, 26, "warm_beige_tower"),
        ("ne_nw_09", -685.0, 7835.0, 44.0, 17.5, 36.0, 24, "tygy_orange_white"),
        ("ne_nw_10", -585.0, 7885.0, 44.0, 17.5, 36.0, 26, "warm_beige_tower"),
        # SE side of `太阳宫中路` (`C09-NE-F` center-right & right horizon!)
        ("ne_se_01", -842.0, 7315.0, 36.0, 15.0, 36.0, 4, "podium_stone", False, True),
        ("ne_se_02", -802.0, 7378.0, 42.0, 16.5, 36.0, 23, "warm_beige_tower", False, True),
        ("ne_se_03", -756.0, 7440.0, 44.0, 17.0, 36.0, 26, "tygy_orange_white"),
        ("ne_se_04", -712.0, 7502.0, 42.0, 17.0, 36.0, 25, "tan_brown_tower"),
        ("ne_se_05", -668.0, 7560.0, 40.0, 17.0, 36.0, 24, "stone_office"),
        ("ne_se_06", -738.0, 7335.0, 42.0, 17.0, 36.0, 25, "warm_beige_tower"),
        ("ne_se_07", -685.0, 7408.0, 44.0, 17.0, 36.0, 27, "tygy_orange_white"),
        ("ne_se_08", -622.0, 7478.0, 42.0, 17.0, 36.0, 24, "warm_beige_tower"),
        ("ne_se_09", -555.0, 7695.0, 44.0, 18.0, 36.0, 26, "stone_office"),
        ("ne_se_10", -495.0, 7775.0, 44.0, 17.5, 36.0, 28, "warm_beige_tower"),
        ("ne_se_11", -435.0, 7855.0, 42.0, 17.0, 36.0, 25, "tan_brown_tower"),
        # Along `太阳宫北街` SE corridor (`-960..-420, 6500..6980`, visible from `C09-HK-F/R` & `BEV_06`)
        ("hk_se_01", -915.0, 6965.0, 40.0, 16.5, 48.0, 24, "warm_beige_tower", False, True),
        ("hk_se_02", -845.0, 6895.0, 42.0, 17.0, 48.0, 26, "tygy_orange_white"),
        ("hk_se_03", -775.0, 6825.0, 42.0, 17.0, 48.0, 25, "warm_beige_tower"),
        ("hk_se_04", -705.0, 6755.0, 42.0, 17.0, 48.0, 24, "tan_brown_tower"),
        ("hk_se_05", -625.0, 6685.0, 44.0, 17.5, 48.0, 22, "stone_office"),
        # Along `太阳宫北街` NW / Shaoyaoju (`-1650..-1150, 7250..7850`)
        ("hk_nw_01", -1175.0, 7315.0, 44.0, 16.5, 32.0, 22, "warm_beige_tower"),
        ("hk_nw_02", -1245.0, 7415.0, 46.0, 17.0, 32.0, 25, "tan_brown_tower"),
        ("hk_nw_03", -1325.0, 7525.0, 46.0, 17.0, 32.0, 24, "tygy_orange_white"),
        ("hk_nw_04", -1415.0, 7645.0, 46.0, 17.0, 32.0, 26, "warm_beige_tower"),
    ]
    for tup in ne_both_sides:
        add_b(*tup)

    # 5. Outer Urban Fabric Fill (`凤凰城 / 曙光里` SE `[-1180..-420, 6020..6520]` & `西坝河` SW `[-2080..-1540, 6020..6720]`)
    rng_f = Random("TYG-Outer-Fabric-2026")
    for gx in range(-2040, -1540, 115):
        for gy in range(6040, 7180, 115):
            lv_f = rng_f.choice([6, 6, 12, 18, 22])
            st_f = "warm_beige_tower" if lv_f >= 14 else "res_slab_6f"
            add_b(f"xbh_{abs(gx)}_{gy}", float(gx), float(gy), 44.0, 15.5, 0.0, lv_f, st_f)
    for gx in range(-1160, -410, 125):
        for gy in range(6020, 6540, 125):
            lv_f = rng_f.choice([18, 24, 28, 30])
            st_f = rng_f.choice(["stone_office", "warm_beige_tower", "tan_brown_tower"])
            add_b(f"fhc_{abs(gx)}_{gy}", float(gx), float(gy), 42.0, 18.0, 38.0, lv_f, st_f)

    return specs


def load_taiyanggong_gis_plan() -> Dict[str, Any]:
    x0, y0, x1, y1 = TAIYANGGONG_BOUNDS
    margin = 65.0
    rng = Random("Taiyanggong-GIS-2026")

    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.osm, f.tags, f.geom
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (x0 - margin, x1 + margin, y0 - margin, y1 + margin),
        ).fetchall()

    clip_box = s.box(x0 - margin, y0 - margin, x1 + margin, y1 + margin)
    roads: List[Dict[str, Any]] = []
    parks: List[s.Polygon] = []
    waterways: List[s.Polygon] = []
    road_buffers = []
    osm_buildings: List[Dict[str, Any]] = []
    keepout_polys = []

    for kind, sub, osm_id, ts, blob in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        tags = json.loads(ts) if ts else {}

        if kind == "road":
            if sub in ("footway", "path", "steps", "cycleway", "pedestrian", "track", "corridor"):
                continue
            if tags.get("tunnel") == "yes" or str(tags.get("layer", "")).startswith("-"):
                continue
            clipped = g.intersection(clip_box)
            if clipped.is_empty:
                continue
            hw = ROAD_HALF_WIDTH.get(sub, 5.2)
            nm = str(tags.get("name", ""))
            if nm in ("太阳宫中路", "太阳宫北街", "太阳宫南街", "曙光西路"):
                hw = max(hw, 11.5)
            lanes = tags.get("lanes")
            if lanes:
                try:
                    hw = max(hw, min(16.5, float(lanes) * 1.85 + 1.6))
                except ValueError:
                    pass
            is_bridge = tags.get("bridge") == "yes" or int(tags.get("layer", "0") or 0) > 0
            roads.append({
                "osm": osm_id,
                "subtype": sub,
                "name": nm,
                "half_w": hw,
                "bridge": is_bridge,
                "geom": clipped,
            })
            if not is_bridge:
                road_buffers.append(clipped.buffer(hw + 2.5))

        elif kind == "park":
            cp = g.intersection(clip_box)
            for pt in s.get_parts(cp):
                if pt.geom_type == "Polygon" and pt.area > 100.0:
                    parks.append(pt)

        elif kind in ("water", "waterway"):
            cw = (g.buffer(10.0) if g.geom_type in ("LineString", "MultiLineString") else g).intersection(clip_box)
            for pt in s.get_parts(cw):
                if pt.geom_type == "Polygon" and pt.area > 60.0:
                    waterways.append(pt)

        elif kind == "building":
            if tags.get("location") == "underground" or str(tags.get("layer", "")).startswith("-"):
                continue
            if osm_id in TYG_HERO_SKIP_OSM_IDS:
                for pt in s.get_parts(g):
                    if pt.geom_type == "Polygon":
                        keepout_polys.append(pt.buffer(2.0))
                continue
            for pt in s.get_parts(g):
                if pt.geom_type != "Polygon" or pt.area < 26.0:
                    continue
                c = pt.centroid
                if not (x0 - 30.0 <= c.x <= x1 + 30.0 and y0 - 30.0 <= c.y <= y1 + 30.0):
                    continue
                lv_raw = str(tags.get("building:levels", "")).strip()
                h_raw = str(tags.get("height", "")).replace("m", "").strip()
                lv = int(float(lv_raw)) if lv_raw and lv_raw.replace(".", "", 1).isdigit() else 0
                h_m = float(h_raw) if h_raw and h_raw.replace(".", "", 1).isdigit() else 0.0
                nm = str(tags.get("name", ""))
                if h_m <= 0.0 and lv > 0:
                    h_m = lv * 3.2
                if h_m <= 0.0:
                    if any(k in nm for k in ("大厦", "广场", "中心", "国际", "中化")):
                        lv = rng.randint(18, 26)
                        h_m = lv * 3.7
                    elif pt.area > 2200.0:
                        lv = rng.choice([8, 14, 20])
                        h_m = lv * 3.4
                    else:
                        lv = rng.choice([6, 14, 20, 24])
                        h_m = lv * 3.1
                if lv <= 0:
                    lv = max(1, int(round(h_m / 3.2)))
                st = "stone_office" if ("大厦" in nm or h_m > 55.0 and pt.area > 1200) else ("warm_beige_tower" if lv >= 12 else "res_slab_6f")
                osm_buildings.append({
                    "id": osm_id,
                    "osm": osm_id,
                    "name": nm,
                    "poly": pt,
                    "height_m": round(h_m, 2),
                    "levels": lv,
                    "tier": "corridor" if (-1650 <= c.x <= -500 and 6350 <= c.y <= 7850) else "fabric",
                    "style": st,
                    "pitched": False,
                    "has_retail": lv >= 4 and (-1550 <= c.x <= -600),
                })
                keepout_polys.append(pt.buffer(1.5))

    # Explicit Taiyanggong Park (`太阳宫公园` SE of `太阳宫中路`, NE of `太阳宫北街`: `[-968..-720, 7060..7335]`)
    tyg_park_poly = _rot_rect_poly(-865.0, 7195.0, 145.0, 235.0, 36.0)
    parks.append(tyg_park_poly)

    # Explicit bespoke hero & road keepouts so synthesized blocks never intrude onto roads, parks, or cameras!
    bespoke_keepouts = [
        _rot_rect_poly(-1310.0, 6612.0, 215.0, 165.0, 38.0),  # CapitaMall & Station Plaza
        _rot_rect_poly(-1198.0, 6756.0, 88.0, 102.0, 38.0),   # Taiyanggong Plaza
        _rot_rect_poly(-1439.0, 6482.0, 74.0, 82.0, 38.0),    # TPV Blue Diagrid Tower
        _rot_rect_poly(-1082.0, 6986.0, 38.0, 62.0, 38.0),    # 3F China Unicom SE corner
        _rot_rect_poly(-1152.0, 6996.0, 44.0, 76.0, 38.0),    # 2F White Jiuhefu NW corner
        tyg_park_poly.buffer(4.0),                            # Taiyanggong Park & Parking Lot
        # Explicit full-width primary road corridors (`太阳宫中路` to `E=-350, N=7950` + `太阳宫北街` to `E=-350`)
        s.LineString([(-1580.0, 6385.0), (-1374.0, 6656.0), (-1294.0, 6756.0), (-1088.0, 7045.0), (-661.0, 7638.0), (-435.0, 7950.0)]).buffer(24.0),
        s.LineString([(-1620.0, 7890.0), (-1112.5, 7107.0), (-1088.0, 7045.0), (-1010.3, 6984.7), (-500.0, 6490.0), (-350.0, 6350.0)]).buffer(22.0),
    ]
    for _, cx_e, cy_e, _ in load_street_camera_eyes():
        if x0 - 50 <= cx_e <= x1 + 50 and y0 - 50 <= cy_e <= y1 + 50:
            bespoke_keepouts.append(s.Point(cx_e, cy_e).buffer(9.0))

    road_ko = s.union_all(road_buffers + bespoke_keepouts) if (road_buffers or bespoke_keepouts) else s.Polygon()
    exist_ko = s.union_all(keepout_polys) if keepout_polys else s.Polygon()

    synth_kept: List[Dict[str, Any]] = []
    for sb in _synthesize_taiyanggong_urban_blocks():
        cleaned = sb["poly"].difference(road_ko).difference(exist_ko)
        if cleaned.is_empty or cleaned.area < 85.0:
            continue
        parts = [pt for pt in s.get_parts(cleaned) if pt.geom_type == "Polygon" and pt.area >= 85.0]
        if not parts:
            continue
        best_p = max(parts, key=lambda gp: gp.area)
        sb_c = dict(sb)
        sb_c["poly"] = best_p
        synth_kept.append(sb_c)
        exist_ko = exist_ko.union(best_p.buffer(1.8))

    hero_boxes = [
        ("CapitaMall 凯德MALL", [(-1404, 6540), (-1193, 6540), (-1193, 6712), (-1404, 6712)]),
        ("Taiyanggongyuan 太阳公元", [(-1155, 6815), (-945, 6815), (-945, 7015), (-1155, 7015)]),
        ("RenChaofen 人朝分实验学校", [(-1105, 7115), (-975, 7115), (-975, 7325), (-1105, 7325)]),
        ("WangjingQiao 望京桥/北四环", [(-715, 7590), (-585, 7590), (-585, 7710), (-715, 7710)]),
    ]
    return {
        "roads": roads,
        "parks": parks,
        "waterways": waterways,
        "buildings": osm_buildings + synth_kept,
        "hero_boxes": hero_boxes,
    }


def _curtain_wall_strip(
    b: Any,
    pts_xy: List[Tuple[float, float]],
    z0: float,
    z1: float,
    bay_w: float,
    floor_h: float,
    glass_mat: int,
    fin_mat: int,
    ribbon_mat: int | None,
    blind_a: int,
    blind_b: int,
    fin_depth: float = 0.22,
) -> None:
    """Build a multi-segment / curved translucent curtain wall with vertical fins & sweeping horizontal ribbons."""
    for p0, p1 in zip(pts_xy[:-1], pts_xy[1:]):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 0.6:
            continue
        ux, uy = dx / L, dy / L
        nx, ny = uy, -ux  # outward normal for CCW contour

        # Translucent sky-mirror glass sheet
        b.quad((p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1), glass_mat)

        # Bright interior daylight blinds (0.45m behind glass) + sweeping champagne/silver horizontal ribbon bands!
        ix0, iy0 = p0[0] - nx * 0.45, p0[1] - ny * 0.45
        ix1, iy1 = p1[0] - nx * 0.45, p1[1] - ny * 0.45
        zf = z0
        fi = 0
        while zf < z1 - 0.15:
            zt = min(z1, zf + floor_h)
            bm = blind_a if (fi % 2 == 0) else blind_b
            b.quad((ix0, iy0, zf), (ix1, iy1, zf), (ix1, iy1, zt), (ix0, iy0, zt), bm)
            if ribbon_mat is not None:
                # Protruding horizontal champagne-cream / silver-grey architectural ribbon band
                rx0, ry0 = p0[0] + nx * 0.14, p0[1] + ny * 0.14
                rx1, ry1 = p1[0] + nx * 0.14, p1[1] + ny * 0.14
                b.quad((rx0, ry0, zt - 0.42), (rx1, ry1, zt - 0.42), (rx1, ry1, zt), (rx0, ry0, zt), ribbon_mat)
                b.quad((p0[0], p0[1], zt), (p1[0], p1[1], zt), (rx1, ry1, zt), (rx0, ry0, zt), ribbon_mat)
            zf += floor_h
            fi += 1

        # Dense brushed silver-champagne vertical architectural mullions
        n_bays = max(1, int(round(L / bay_w)))
        step = L / n_bays
        hw = 0.065
        for k in range(n_bays + 1):
            u_pos = k * step
            mx, my = p0[0] + ux * u_pos, p0[1] + uy * u_pos
            ax, ay = mx - ux * hw, my - uy * hw
            bx, by = mx + ux * hw, my + uy * hw
            ox, oy = nx * fin_depth, ny * fin_depth
            b.quad((ax + ox, ay + oy, z0), (bx + ox, by + oy, z0), (bx + ox, by + oy, z1), (ax + ox, ay + oy, z1), fin_mat)
            b.quad((bx, by, z0), (bx + ox, by + oy, z0), (bx + ox, by + oy, z1), (bx, by, z1), fin_mat)
            b.quad((ax + ox, ay + oy, z0), (ax, ay, z0), (ax, ay, z1), (ax + ox, ay + oy, z1), fin_mat)


def build_taiyanggong_landmarks_and_corridors(ir: DistrictIR, p: Dict[str, int], plan: Dict[str, Any]) -> Dict[str, Any]:
    b_gnd = ir.batch("taiyanggong_ground_and_roads")
    b_lm = ir.batch("taiyanggong_landmarks")
    b_st = ir.batch("taiyanggong_streets_and_foliage")
    b_fab = ir.batch("taiyanggong_buildings")
    rng = Random("Taiyanggong-Master-Rev03-2026")
    bike_mats = [p["bike_yellow"], p["bike_blue"], p["bike_green"]]

    x0, y0, x1, y1 = TAIYANGGONG_BOUNDS
    # ------------------------------------------------------------------
    # LAYER 1: Continuous Ground, Parks, Waterways & Full Multi-Lane Dark Asphalt Roads to `E=-350, N=7950`
    # ------------------------------------------------------------------
    b_gnd.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -0.22), (x1 - x0 + 140.0, y1 - y0 + 140.0, 0.36), p["ground"])
    if plan["parks"]:
        _paint_poly(b_gnd, s.union_all(plan["parks"]), -0.012, p["park_grass"])
    if plan["waterways"]:
        _paint_poly(b_gnd, s.union_all(plan["waterways"]), -0.015, p["water"])

    road_polys = [r["geom"].buffer(r["half_w"], cap_style="flat", join_style="mitre") for r in plan["roads"] if not r["bridge"]]
    # Reinforce full-width primary road carriageways + auxiliary parking lanes all the way to `E=-350, N=7950`!
    road_polys.extend([
        s.LineString([(-1620.0, 6335.0), (-1374.0, 6656.0), (-1294.0, 6756.0)]).buffer(17.5, cap_style="flat"),
        s.LineString([(-1294.0, 6756.0), (-1088.0, 7045.0)]).buffer(12.2, cap_style="flat"),
        s.LineString([(-1088.0, 7045.0), (-661.0, 7638.0), (-430.0, 7955.0)]).buffer(17.5, cap_style="flat"),
        s.LineString([(-1630.0, 7905.0), (-1112.5, 7107.0), (-1088.0, 7045.0), (-1010.3, 6984.7), (-500.0, 6490.0), (-345.0, 6345.0)]).buffer(17.8, cap_style="flat"),
        s.LineString([(-1060.0, 7990.0), (-655.0, 7645.0), (-320.0, 7355.0)]).buffer(22.0, cap_style="flat"),
    ])
    road_union = s.union_all(road_polys)
    sw_ring = road_union.buffer(5.2).difference(road_union)
    _paint_poly(b_gnd, sw_ring, 0.04, p["sidewalk"])
    _paint_poly(b_gnd, road_union, 0.02, p["asphalt"])

    # Taiyanggong Park West Surface Parking Lot (`太阳宫公园西侧地面停车场`, visible in `C09-NE-F/R` SE side!)
    park_lot = _rot_rect_poly(-915.0, 7205.0, 34.0, 145.0, 36.0)
    _paint_poly(b_gnd, park_lot, 0.03, p["aux_asphalt"])

    # North 4th Ring East Rd / Wangjing Bridge (`北四环东路 · 望京桥`) Elevated Viaduct across `(-980, 7925) -> (-330, 7365)`
    v4_p0, v4_p1 = (-980.0, 7925.0), (-330.0, 7365.0)
    v4_dx, v4_dy = v4_p1[0] - v4_p0[0], v4_p1[1] - v4_p0[1]
    v4_L = math.hypot(v4_dx, v4_dy)
    v4_ux, v4_uy = v4_dx / v4_L, v4_dy / v4_L
    v4_nx, v4_ny = -v4_uy, v4_ux
    n_v4 = 24
    for i in range(n_v4):
        ta, tb = i / n_v4, (i + 1) / n_v4
        xa, ya = v4_p0[0] + v4_dx * ta, v4_p0[1] + v4_dy * ta
        xb, yb = v4_p0[0] + v4_dx * tb, v4_p0[1] + v4_dy * tb
        hw_d = 14.0
        b_lm.quad(
            (xa - v4_nx * hw_d, ya - v4_ny * hw_d, 6.8),
            (xb - v4_nx * hw_d, yb - v4_ny * hw_d, 6.8),
            (xb + v4_nx * hw_d, yb + v4_ny * hw_d, 6.8),
            (xa + v4_nx * hw_d, ya + v4_ny * hw_d, 6.8),
            p["asphalt"],
        )
        b_lm.quad(
            (xa + v4_nx * hw_d, ya + v4_ny * hw_d, 5.4),
            (xb + v4_nx * hw_d, yb + v4_ny * hw_d, 5.4),
            (xb - v4_nx * hw_d, yb - v4_ny * hw_d, 5.4),
            (xa - v4_nx * hw_d, ya - v4_ny * hw_d, 5.4),
            p["bridge_conc"],
        )
        for s_side in (-1.0, 1.0):
            pxa, pya = xa + v4_nx * s_side * hw_d, ya + v4_ny * s_side * hw_d
            pxb, pyb = xb + v4_nx * s_side * hw_d, yb + v4_ny * s_side * hw_d
            b_lm.beam((pxa, pya, 6.6), (pxb, pyb, 6.6), 0.45, 2.1, p["bridge_conc"])
        if i % 2 == 1 and abs(ta - 0.49) > 0.06:
            b_lm.cylinder((xa - v4_nx * 7.5, ya - v4_ny * 7.5, 0.0), (xa - v4_nx * 7.5, ya - v4_ny * 7.5, 5.4), 0.65, p["bridge_conc"], segments=8)
            b_lm.cylinder((xa + v4_nx * 7.5, ya + v4_ny * 7.5, 0.0), (xa + v4_nx * 7.5, ya + v4_ny * 7.5, 5.4), 0.65, p["bridge_conc"], segments=8)
    signboard_3d(
        b_lm, (-662.0, 7640.0, 7.15), (-0.586, -0.810), 6.2, 1.25,
        p["sign_blue"], p["guardrail_white"], "望京桥  北四环东路", p["sign_ivory"], depth=0.16,
    )

    # ------------------------------------------------------------------
    # LAYER 2: Bespoke Hero Landmark #1 — CapitaMall Taiyanggong (`凯德MALL·太阳宫`) & Line 10 Exit C
    # ------------------------------------------------------------------
    # Sweeping multi-faceted / curved CCW contour along `太阳宫中路` (`(-1398,6570) -> (-1302,6678)`)
    # wrapping smoothly around a 4-facet curved NE entrance atrium corner (`(-1302,6678) -> (-1276,6684) -> (-1202,6596)`):
    cm_pts = [
        (-1398.0, 6570.0),  # 0 W corner
        (-1348.0, 6528.0),  # 1 S corner
        (-1202.0, 6596.0),  # 2 E corner
        (-1266.0, 6674.0),  # 3 NE east wing
        (-1280.0, 6683.5),  # 4 NE curved atrium facet A
        (-1295.0, 6684.2),  # 5 NE curved atrium facet B (main `凯德MALL` atrium!)
        (-1307.5, 6677.5),  # 6 NE curved corner C (`CapitaMall` flagship corner!)
        (-1342.0, 6636.0),  # 7 NW main promenade mid-NE (canopy & dining lightboxes)
        (-1398.0, 6570.0),  # 8 close
    ]
    cm_poly = s.Polygon(cm_pts)
    _paint_poly(b_lm, cm_poly.buffer(8.5), 0.16, p["plaza_stone"])
    _paint_poly(b_lm, cm_poly, 26.8, p["roof_conc"])

    # 1F (`Z = 0.16..6.2m`): Warm Champagne-Cream Travertine Stone Colonnade + Glazed Boutique Shopfronts (`SEPHORA`, Atrium)!
    for idx_seg, (p0, p1) in enumerate(zip(cm_pts[:-1], cm_pts[1:])):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 1.0:
            continue
        ux, uy = dx / L, dy / L
        nx, ny = uy, -ux
        # Recessed bright lit retail interior & clear storefront glass (`Z=0.25..5.6m`)
        rx0, ry0 = p0[0] - nx * 1.15, p0[1] - ny * 1.15
        rx1, ry1 = p1[0] - nx * 1.15, p1[1] - ny * 1.15
        b_lm.quad((rx0, ry0, 0.25), (rx1, ry1, 0.25), (rx1, ry1, 5.45), (rx0, ry0, 5.45), p["shop_lit"])
        gx0, gy0 = p0[0] - nx * 0.65, p0[1] - ny * 0.65
        gx1, gy1 = p1[0] - nx * 0.65, p1[1] - ny * 0.65
        b_lm.quad((gx0, gy0, 0.22), (gx1, gy1, 0.22), (gx1, gy1, 5.55), (gx0, gy0, 5.55), p["cm_shop_glass"])
        # Sweeping champagne-cream horizontal stone architrave ribbon at `Z = 5.55..6.35m`
        b_lm.beam((p0[0], p0[1], 5.95), (p1[0], p1[1], 5.95), 0.85, 0.82, p["cm_cream_stone"])
        # Monumental champagne-cream travertine stone colonnade piers along street-facing facets!
        col_step = 7.8 if idx_seg in (3, 4, 5) else 8.8
        n_cols = max(1, int(round(L / col_step)))
        for k in range(n_cols + 1):
            t_c = k / n_cols
            cx_p, cy_p = p0[0] + dx * t_c, p0[1] + dy * t_c
            oriented_box(b_lm, (cx_p - nx * 0.25, cy_p - ny * 0.25, 3.05), (nx, ny), 1.35, 1.15, 5.85, p["cm_cream_stone"])

    # Low cream-stone planter retaining wall + green hedge along CapitaMall NW promenade (`TYG_02_facade` & `C09-KD-F` detail!)
    pl_a, pl_b = (-1394.0, 6579.5), (-1313.5, 6674.5)
    b_lm.beam((pl_a[0], pl_a[1], 0.48), (pl_b[0], pl_b[1], 0.48), 0.75, 0.82, p["cm_cream_stone"])
    b_lm.beam((pl_a[0] - 0.1, pl_a[1] + 0.1, 0.98), (pl_b[0] - 0.1, pl_b[1] + 0.1, 0.98), 0.85, 0.55, p["hedge_green"])

    # Upper Commercial Facade (`Z = 6.35..26.8m`):
    # Sweeping Horizontal Champagne-Cream Ribbons + Silver-Grey Fins + Sky-Blue Mirror Curtain Glass!
    _curtain_wall_strip(
        b_lm, cm_pts, 6.35, 26.8,
        bay_w=1.35, floor_h=5.1,
        glass_mat=p["cm_sky_glass"], fin_mat=p["cm_silver_fin"], ribbon_mat=p["cm_champagne"],
        blind_a=p["blind_bright"], blind_b=p["blind_champagne"], fin_depth=0.26,
    )
    # Top sweeping curved champagne-silver crown cornice ribbon (`Z = 26.6..27.6m`)
    for p0, p1 in zip(cm_pts[:-1], cm_pts[1:]):
        b_lm.beam((p0[0], p0[1], 27.1), (p1[0], p1[1], 27.1), 0.95, 0.95, p["cm_champagne"])

    # Projecting NE-Center Feature Box (`TYG_02_facade` left-center & `C09-KD-F` center) + Green-White Chevron Canopy + Pink Carousel!
    nw_nx, nw_ny = -0.762, 0.648  # outward normal toward `太阳宫中路` (`TYG_02_facade` / `C09-KD-F`)
    nw_ux, nw_uy = -nw_ny, nw_nx  # L-to-R along NW facade (`NE -> SW`)
    can_cx, can_cy = -1324.0, 6657.5
    oriented_box(b_lm, (can_cx + nw_nx * 2.8, can_cy + nw_ny * 2.8, 4.75), (nw_nx, nw_ny), 16.5, 5.8, 0.46, p["cm_canopy_green"])
    oriented_box(b_lm, (can_cx + nw_nx * 5.65, can_cy + nw_ny * 5.65, 4.78), (nw_nx, nw_ny), 16.7, 0.25, 0.52, p["sign_ivory"])
    for c_off in (-7.2, 7.2):
        px_c = can_cx + nw_ux * c_off + nw_nx * 5.2
        py_c = can_cy + nw_uy * c_off + nw_ny * 5.2
        b_lm.cylinder((px_c, py_c, 0.16), (px_c, py_c, 4.72), 0.16, p["cm_silver_fin"], segments=8)
    # `SEPHORA` black-and-white luxury fascia under canopy + Pink Carousel kiosk beside canopy (`C09-KD-F/R` exact landmark!)
    signboard_3d(b_lm, (can_cx + nw_nx * 0.2, can_cy + nw_ny * 0.2, 4.10), (nw_nx, nw_ny), 12.0, 0.78, p["ad_bhg_dark"], p["cm_silver_fin"], "SEPHORA  丝芙兰", p["sign_ivory"], depth=0.14)
    car_x, car_y = -1314.2, 6670.5
    b_lm.cylinder((car_x, car_y, 0.16), (car_x, car_y, 0.48), 2.3, p["cm_cream_stone"], segments=12)
    b_lm.cylinder((car_x, car_y, 0.48), (car_x, car_y, 3.35), 0.25, p["ad_gold"], segments=8)
    b_lm.cylinder((car_x, car_y, 3.25), (car_x, car_y, 4.95), 2.45, p["cm_carousel_pink"], segments=12, r2=0.15)

    # CapitaMall Colorful Logo & Tenant Lightboxes on NW Facade (`TYG_02_facade` & `C09-KD-F`)!
    signboard_3d(
        b_lm, (-1318.5 + nw_nx * 0.35, 6664.0 + nw_ny * 0.35, 21.2), (nw_nx, nw_ny),
        13.5, 4.2, p["cm_logo_teal"], p["cm_champagne"],
        "凯德MALL", p["sign_ivory"], subtext="CapitaMall · TAIYANGGONG", sub_mat=p["ad_gold"], depth=0.26,
    )
    nw_tenant_ads = [
        (-1336.5, 6642.5, 15.8, 7.6, 5.2, p["ad_coral"], "韩式烤肉 4F", "品质炭火烤肉 · 料理", p["sign_ivory"]),
        (-1345.5, 6631.8, 15.8, 7.6, 5.2, p["ad_coral"], "苏式汤面 4F", "江南精致面点 · 茶餐厅", p["sign_ivory"]),
        (-1356.5, 6618.8, 16.6, 8.2, 5.8, p["ad_bhg_dark"], "BHG 生活超市", "LIFESTYLE SUPERMARKET", p["ad_gold"]),
        (-1370.0, 6603.0, 17.2, 11.2, 6.2, p["ad_haidilao"], "海底捞火锅", "4F 智慧餐厅 · 24H欢聚", p["sign_ivory"]),
        (-1386.5, 6583.5, 17.6, 12.0, 6.4, p["ad_festival_blue"], "凯德品质生活季", "亲子教育 · 影院 · 时尚数码", p["sign_ivory"]),
    ]
    for ax_t, ay_t, az_t, aw_t, ah_t, abg_t, atxt_t, asub_t, atc_t in nw_tenant_ads:
        signboard_3d(
            b_lm, (ax_t + nw_nx * 0.32, ay_t + nw_ny * 0.32, az_t), (nw_nx, nw_ny),
            aw_t, ah_t, abg_t, p["cm_silver_fin"], atxt_t, atc_t, subtext=asub_t, sub_mat=p["sign_ivory"], depth=0.22,
        )
    # Roadside vertical wine-red CapitaMall wayfinding pylon totem (`TYG_02_facade` right-center!)
    tot_x, tot_y = -1361.5, 6619.2
    oriented_box(b_lm, (tot_x, tot_y, 3.85), (nw_nx, nw_ny), 1.45, 0.55, 7.4, p["cm_silver_fin"])
    signboard_3d(b_lm, (tot_x + nw_nx * 0.28, tot_y + nw_ny * 0.28, 4.2), (nw_nx, nw_ny), 1.25, 5.8, p["ad_wine"], p["ad_gold"], "凯德MALL", p["sign_ivory"], subtext="B1-4F 导视", sub_mat=p["ad_gold"], depth=0.08)

    # NE Curved Grand Atrium Entrance (`C09-KD-R` focal centerpiece!):
    # Double-height glazed `凯德MALL` atrium + Giant Colorful Festival Billboard (`15.5m x 8.2m`)!
    ne_nx, ne_ny = -0.12, 0.993
    signboard_3d(
        b_lm, (-1287.5, 6683.6, 5.15), (ne_nx, ne_ny),
        10.5, 1.55, p["cm_champagne"], p["cm_silver_fin"],
        "凯德MALL  CapitaMall", p["cm_logo_teal"], depth=0.18,
    )
    signboard_3d(
        b_lm, (-1287.5, 6684.3, 15.2), (ne_nx, ne_ny),
        15.2, 8.2, p["ad_festival_blue"], p["cm_champagne"],
        "凯德MALL · 太阳宫欢乐季", p["sign_ivory"],
        subtext="CAPITAMALL SHOPPING · DINING · FAMILY LIFESTYLE",
        sub_mat=p["ad_gold"], depth=0.26,
    )

    # Line 10 / 17 Taiyanggong Station Entrance Pavilion (`太阳宫站 C口`) + Shared Bikes (`C09-KD-R` left foreground!)
    st_poly = _rot_rect_poly(-1285.5, 6705.5, 7.2, 13.5, 38.0)
    b_lm.extrude_shapely(st_poly, 0.0, 3.85, wall_mat=p["subway_stone"], top_mat=p["cm_slate_dark"])
    st_roof = _rot_rect_poly(-1285.5, 6705.5, 7.9, 14.2, 38.0)
    b_lm.extrude_shapely(st_roof, 3.85, 4.30, wall_mat=p["cm_silver_fin"], top_mat=p["cm_slate_dark"])
    signboard_3d(
        b_lm, (-1290.8, 6708.5, 3.45), (-0.785, 0.620),
        10.8, 0.68, p["subway_navy"], p["cm_silver_fin"],
        "北京地铁 10/17号线  太阳宫站 C口", p["sign_ivory"], depth=0.10,
    )
    add_shared_bikes_row(b_lm, (-1302.0, 6695.0), (-1291.0, 6702.5), bike_mats, p["bike_tire"], p["pole_silver"], z_ground=0.14, spacing=0.76)
    add_shared_bikes_row(b_lm, (-1306.5, 6688.5), (-1296.0, 6695.5), bike_mats, p["bike_tire"], p["pole_silver"], z_ground=0.14, spacing=0.76)

    # Rear `16F (64m)` Silver-Grey Vertical-Fin Office Tower rising behind CapitaMall (`C09-KD-R` stereo occlusion reversal!)
    rear_tw = list(_rot_rect_poly(-1262.0, 6602.0, 44.0, 28.0, 38.0).exterior.coords)
    _curtain_wall_strip(b_lm, rear_tw, 26.8, 64.5, 1.8, 3.9, p["cm_sky_glass"], p["cm_silver_fin"], None, p["blind_bright"], p["blind_champagne"], fin_depth=0.28)
    _paint_poly(b_lm, s.Polygon(rear_tw), 64.5, p["cm_slate_dark"])

    # SW `15F (58m)` Blue Diagrid Glass `冠捷大厦 / 太阳宫大厦` (`w816857627`, visible in `C09-KD-R` center-right skyline!)
    tpv_pts = list(_rot_rect_poly(-1439.5, 6482.0, 44.0, 46.0, 38.0).exterior.coords)
    _curtain_wall_strip(b_lm, tpv_pts, 0.0, 58.5, 2.8, 3.9, p["diagrid_blue_glass"], p["cm_silver_fin"], p["cm_silver_fin"], p["blind_bright"], p["blind_champagne"], fin_depth=0.24)
    _paint_poly(b_lm, s.Polygon(tpv_pts), 58.5, p["cm_slate_dark"])

    # NE `4F (19.5m)` Silver-Glass `太阳宫广场` (`w669450402`, visible in `TYG_02_axis` & `C09-KD-F` left of CapitaMall!)
    plz_pts = list(_rot_rect_poly(-1198.0, 6756.0, 58.0, 66.0, 38.0).exterior.coords)
    _curtain_wall_strip(b_lm, plz_pts, 0.0, 19.5, 2.2, 4.8, p["cm_sky_glass"], p["cm_silver_fin"], p["cm_champagne"], p["blind_bright"], p["blind_champagne"], fin_depth=0.22)
    _paint_poly(b_lm, s.Polygon(plz_pts), 19.5, p["roof_conc"])

    # ------------------------------------------------------------------
    # LAYER 2B: Crossroad Hero Buildings (`C09-BY-F/R`: 3F `中国联通` Grey-Stone Corner & 2F `中建玖合府` White Pavilion)
    # ------------------------------------------------------------------
    # 1) 3F Classical Grey-Stone Corner Commercial Building (`中国联通`, `(-1082, 6985)`)
    uc_poly = _rot_rect_poly(-1081.5, 6985.5, 24.0, 52.0, 36.5)
    b_lm.extrude_shapely(uc_poly, 0.0, 1.2, wall_mat=p["unicom_dark_stone"])
    b_lm.extrude_shapely(uc_poly, 1.2, 13.6, wall_mat=p["unicom_grey_stone"], top_mat=p["roof_conc"])
    b_lm.extrude_shapely(uc_poly.buffer(0.35), 13.2, 13.8, wall_mat=p["unicom_dark_stone"], top_mat=p["roof_conc"])
    uc_ring = list(s.geometry.polygon.orient(uc_poly, sign=1.0).exterior.coords)
    for (ax, ay), (bx, by) in zip(uc_ring[:-1], uc_ring[1:]):
        L_u = math.hypot(bx - ax, by - ay)
        if L_u < 6.0:
            continue
        ux, uy = (bx - ax) / L_u, (by - ay) / L_u
        nx, ny = uy, -ux
        signboard_3d(b_lm, (0.5 * (ax + bx), 0.5 * (ay + by), 3.75), (nx, ny), min(18.0, L_u - 2.5), 0.82, p["sign_blue"], p["cm_silver_fin"], "中国联通  沃5G智慧生活馆", p["sign_ivory"], depth=0.14)
        for fl_u in (1, 2):
            wz0 = 1.2 + fl_u * 4.0
            n_bu = max(2, int(L_u // 4.2))
            for ku in range(n_bu):
                u0, u1 = (ku + 0.22) * (L_u / n_bu), (ku + 0.78) * (L_u / n_bu)
                b_lm.quad(
                    (ax + ux * u0 + nx * 0.06, ay + uy * u0 + ny * 0.06, wz0),
                    (ax + ux * u1 + nx * 0.06, ay + uy * u1 + ny * 0.06, wz0),
                    (ax + ux * u1 + nx * 0.06, ay + uy * u1 + ny * 0.06, wz0 + 2.15),
                    (ax + ux * u0 + nx * 0.06, ay + uy * u0 + ny * 0.06, wz0 + 2.15),
                    p["window_glass"],
                )

    # 2) 2F White Modular Pavilion (`中建玖合府`) + Tile-Coped Green Landscaped Wall (`C09-BY-F` left & `C09-BY-R` right!)
    jh_poly = _rot_rect_poly(-1154.0, 6996.0, 22.0, 56.0, 36.5)
    b_lm.extrude_shapely(jh_poly, 0.0, 7.6, wall_mat=p["jiuhe_white"], top_mat=p["cm_silver_fin"])
    jh_ring = list(s.geometry.polygon.orient(jh_poly, sign=1.0).exterior.coords)
    for (ax, ay), (bx, by) in zip(jh_ring[:-1], jh_ring[1:]):
        L_j = math.hypot(bx - ax, by - ay)
        if L_j >= 10.0:
            _curtain_wall_strip(b_lm, [(ax, ay), (bx, by)], 0.9, 7.0, 3.6, 3.05, p["window_glass"], p["cm_silver_fin"], None, p["blind_bright"], p["blind_champagne"], fin_depth=0.08)
    add_grey_tile_white_wall(b_st, (-1178.0, 6926.0), (-1118.0, 7012.0), p["garden_wall_green"], p["compound_grey_tile"], p["curb"], height=2.35)
    signboard_3d(b_st, (-1148.0, 6969.0, 1.35), (0.81, -0.585), 14.5, 0.95, p["ad_haidilao"], p["sign_ivory"], "建首善太阳宫 · 创精品宜居街区", p["sign_ivory"], depth=0.08)

    # ------------------------------------------------------------------
    # LAYER 3: Taiyanggong Avenue Hedges, White U-Top Guardrails, Compound Walls, Gantries, Trees & Telecom Towers
    # ------------------------------------------------------------------
    def add_curbed_hedge_strip(p0: Tuple[float, float], p1: Tuple[float, float], width: float = 1.25, h_hedge: float = 0.86) -> None:
        for sa, sb in clip_segment_against_cameras(p0, p1, min_r=5.05):
            ax, ay = sa
            bx, by = sb
            L = math.hypot(bx - ax, by - ay)
            if L < 1.5:
                continue
            yaw = math.atan2(by - ay, bx - ax)
            cx, cy = 0.5 * (ax + bx), 0.5 * (ay + by)
            b_st.box((cx, cy, 0.09), (L + 0.3, width + 0.24, 0.18), p["curb"], local_yaw=yaw)
            b_st.box((cx, cy, 0.18 + 0.5 * (h_hedge - 0.18)), (L, width, h_hedge - 0.18), p["hedge_green"], local_yaw=yaw)
            b_st.box((cx, cy, h_hedge + 0.03), (L - 0.1, width - 0.08, 0.06), p["hedge_leaf"], local_yaw=yaw)

    def gr_tyg(p0: Tuple[float, float], p1: Tuple[float, float], nose: bool = False, det: bool = True) -> None:
        add_beijing_arch_guardrail(
            b_st, p0, p1,
            p["guardrail_white"], p["guardrail_foot"],
            sign_mat=p["sign_blue"], pole_mat=p["pole_silver"],
            nose_sign_end=nose, detailed=det,
        )

    # A) South Section (`太阳宫中路` CapitaMall Avenue: `TYG_02` & `C09-KD-F/R`)
    gr_tyg((-1515.0, 6478.0), (-1322.0, 6723.5), nose=True)  # Central white U-top guardrail (`5.25m` NW of cameras!)
    # Double yellow lines flanking central guardrail
    for off_y in (-0.28, 0.28):
        b_gnd.beam((-1515.0 + off_y * 0.78, 6478.0 - off_y * 0.62, 0.032), (-1322.0 + off_y * 0.78, 6723.5 - off_y * 0.62, 0.032), 0.14, 0.02, p["line_yellow"])
    # SE Clipped Boxwood Hedge Strip (`TYG_02_facade`, `C09-KD-F/R`, with pedestrian step-through & rounded NE end at `-1326.1, 6700.5`!)
    add_curbed_hedge_strip((-1485.0, 6499.0), (-1373.5, 6640.5), width=1.25)
    add_curbed_hedge_strip((-1371.5, 6643.0), (-1326.1, 6700.5), width=1.25)
    # NW Clipped Boxwood Hedge Strip across the avenue (`TYG_02_axis` left!)
    add_curbed_hedge_strip((-1525.0, 6492.0), (-1342.0, 6724.0), width=1.35)

    # B) Middle Section (`太阳宫中路` `C09-BY-F` -> `C09-BY-R`)
    gr_tyg((-1278.0, 6774.0), (-1104.5, 7016.5), nose=True)   # Stops cleanly at south crosswalk (`C09-BY-R` view!)
    gr_tyg((-1270.0, 6768.0), (-1100.0, 7008.0), nose=False)  # SE bike-lane guardrail
    gr_tyg((-1288.0, 6782.0), (-1113.0, 7022.0), nose=False)  # NW bike-lane guardrail

    # C) Transverse `太阳宫北街` (`C09-HK-F` <-> `C09-HK-R` -> `E=-350`)
    gr_tyg((-1480.0, 7675.0), (-1101.0, 7076.0), nose=True)   # NW leg central guardrail (`C09-HK-F` right!)
    gr_tyg((-960.0, 6926.0), (-1063.0, 7022.0), nose=True)    # SE leg central guardrail (`C09-HK-R` left!)
    gr_tyg((-960.0, 6926.0), (-460.0, 6455.0), nose=False, det=False)
    # NW leg brick-paved main/aux divider island (`C09-HK-F` left!) + SE leg clipped-hedge divider (`C09-HK-R` right!)
    for sa, sb in clip_segment_against_cameras((-1240.0, 7315.0), (-1095.5, 7085.5), min_r=5.05):
        L_is = math.hypot(sb[0] - sa[0], sb[1] - sa[1])
        if L_is > 2.0:
            b_st.box((0.5 * (sa[0] + sb[0]), 0.5 * (sa[1] + sb[1]), 0.08), (L_is, 1.35, 0.16), p["brick_island"], local_yaw=math.atan2(sb[1] - sa[1], sb[0] - sa[0]))
    add_curbed_hedge_strip((-1052.0, 7035.0), (-520.0, 6532.0), width=1.25)
    # School & community brick-and-iron compound walls along `太阳宫北街`
    add_wrought_iron_compound_wall(b_st, (-1260.0, 7365.0), (-1082.0, 7096.0), p["school_red_brick"], p["school_red_brick"], p["pole_dark"], height=2.1)
    add_wrought_iron_compound_wall(b_st, (-1035.0, 7045.0), (-550.0, 6585.0), p["unicom_dark_stone"], p["tygy_terracotta"], p["pole_dark"], height=2.05)

    # D) North-East Section (`太阳宫中路` `C09-NE-F` <-> `C09-NE-R` -> North 4th Ring `E=-350, N=7950`!)
    #    Centerline: `P_s = (-1075.4, 7066.1)`, `u = (0.5866, 0.8099)`, `n_se = (0.8099, -0.5866)`
    #    Signalized median & hedge break at `s = 206m..229m` (`(-954.5, 7233.0)` .. `(-941.1, 7251.5)`)!
    p_s = (-1075.4, 7066.1)
    ne_ux, ne_uy = 0.5866, 0.8099
    ne_nx, ne_ny = 0.8099, -0.5866  # toward SE

    def ne_pt(s_along: float, off_se: float) -> Tuple[float, float]:
        return (p_s[0] + ne_ux * s_along + ne_nx * off_se, p_s[1] + ne_uy * s_along + ne_ny * off_se)

    # Central white U-top guardrail before & after signalized opening (with blue keep-right circular sign facing NE & SW!)
    gr_tyg(ne_pt(0.0, 0.0), ne_pt(205.5, 0.0), nose=True)
    gr_tyg(ne_pt(560.0, 0.0), ne_pt(229.5, 0.0), nose=True)
    gr_tyg(ne_pt(585.0, 0.0), ne_pt(1080.0, 0.0), nose=False, det=False)
    # NW & SE Stone-Curbed Hedge & Tree Separator Strips (`乔灌木机非绿化分隔带`, `off_se = -10.6m` and `+10.6m`)
    add_curbed_hedge_strip(ne_pt(4.0, -10.6), ne_pt(204.5, -10.6), width=1.45)
    add_curbed_hedge_strip(ne_pt(231.0, -10.6), ne_pt(1060.0, -10.6), width=1.45)
    add_curbed_hedge_strip(ne_pt(4.0, 10.6), ne_pt(204.5, 10.6), width=1.45)
    add_curbed_hedge_strip(ne_pt(231.0, 10.6), ne_pt(1060.0, 10.6), width=1.45)
    # Yellow-red striped curb bollards at the NW corner of the signalized opening (`C09-NE-R` bottom-right detail!)
    for kb in range(6):
        bx_bol, by_bol = ne_pt(204.0 - kb * 1.15, -14.8)
        if is_cam_clear_xy(bx_bol, by_bol, 5.0):
            b_st.cylinder((bx_bol, by_bol, 0.0), (bx_bol, by_bol, 0.72), 0.20, p["bollard_yellow"] if kb % 2 == 0 else p["ad_haidilao"], segments=8)

    # `人朝分实验学校` Grey-Tile-Coped White Plaster Compound Wall (`灰瓦压顶白院墙`, `C09-NE-F` left & `C09-NE-R` right!)
    add_grey_tile_white_wall(b_st, ne_pt(12.0, -16.8), ne_pt(203.0, -16.8), p["compound_white_wall"], p["compound_grey_tile"], p["curb"], height=2.60)
    add_grey_tile_white_wall(b_st, ne_pt(232.0, -16.8), ne_pt(385.0, -16.8), p["compound_white_wall"], p["compound_grey_tile"], p["curb"], height=2.60)
    # Continuation brick-and-iron compound walls further NE on both sides (`s = 390..1050m`)
    add_wrought_iron_compound_wall(b_st, ne_pt(390.0, -17.2), ne_pt(1040.0, -17.2), p["unicom_dark_stone"], p["tower_warm_stone"], p["pole_dark"], height=2.05)
    add_wrought_iron_compound_wall(b_st, ne_pt(360.0, 17.5), ne_pt(1040.0, 17.5), p["unicom_dark_stone"], p["tower_warm_stone"], p["pole_dark"], height=2.05)

    # E) Crisp White Zebra Crosswalks, Dashed Lane Dividers & Turn Arrows across Taiyanggong Corridors
    # 4-way crosswalks at `太阳宫中路 × 太阳宫南街` (`-1296, 6752`) & `太阳宫中路 × 太阳宫北街` (`-1088, 7045`)
    for cx_i, cy_i, az_i, dist_i in (
        (-1296.0, 6752.0, 38.0, 22.0),
        (-1296.0, 6752.0, 128.0, 18.0),
        (-1088.0, 7045.0, 36.0, 22.0),
        (-1088.0, 7045.0, 132.0, 22.0),
    ):
        rad_i = math.radians(az_i)
        ux_i, uy_i = math.sin(rad_i), math.cos(rad_i)
        vx_i, vy_i = uy_i, -ux_i
        for side_i in (-1.0, 1.0):
            bx_c = cx_i + ux_i * side_i * dist_i
            by_c = cy_i + uy_i * side_i * dist_i
            for k_z in range(-6, 7):
                zx = bx_c + vx_i * (k_z * 1.65)
                zy = by_c + vy_i * (k_z * 1.65)
                b_gnd.box((zx, zy, 0.032), (0.65, 3.8, 0.015), p["line_white"], local_yaw=math.atan2(ux_i, -uy_i))

    # Dashed lane dividers along `太阳宫中路` South, Middle, North & `太阳宫北街`
    for s_d in range(8, 1050, 11):
        for off_l in (-5.2, 5.2):
            pa = ne_pt(float(s_d), off_l)
            pb = ne_pt(float(s_d) + 4.5, off_l)
            b_gnd.beam((pa[0], pa[1], 0.030), (pb[0], pb[1], 0.030), 0.14, 0.015, p["line_white"])
    for k_d in range(25):
        t_a = k_d / 25.0
        for p_start_l, p_end_l, lat_offs in (
            ((-1510.0, 6484.0), (-1325.0, 6719.0), (-6.8, -3.4, 3.4, 6.8)),
            ((-1272.0, 6782.0), (-1108.0, 7010.0), (-3.5, 3.5)),
            ((-1055.0, 7028.0), (-620.0, 6610.0), (-3.6, 3.6)),
            ((-1360.0, 7490.0), (-1106.0, 7085.0), (-3.6, 3.6)),
        ):
            dx_l, dy_l = p_end_l[0] - p_start_l[0], p_end_l[1] - p_start_l[1]
            L_l = math.hypot(dx_l, dy_l)
            ux_l, uy_l = dx_l / L_l, dy_l / L_l
            nx_l, ny_l = uy_l, -ux_l
            mx_l, my_l = p_start_l[0] + dx_l * t_a, p_start_l[1] + dy_l * t_a
            for lo in lat_offs:
                b_gnd.beam(
                    (mx_l + nx_l * lo, my_l + ny_l * lo, 0.030),
                    (mx_l + ux_l * 4.2 + nx_l * lo, my_l + uy_l * 4.2 + ny_l * lo, 0.030),
                    0.14, 0.015, p["line_white"],
                )

    # White directional pavement arrows right in foreground of `TYG_02_axis`, `C09-KD-R`, `C09-HK-R`!
    for ax_ar, ay_ar, az_ar in (
        (-1364.5, 6661.0, 38.3), (-1361.8, 6658.8, 38.3),
        (-1022.0, 6994.5, 312.0), (-1019.5, 6997.2, 312.0),
    ):
        rad_a = math.radians(az_ar)
        ux_a, uy_a = math.sin(rad_a), math.cos(rad_a)
        b_gnd.beam((ax_ar, ay_ar, 0.032), (ax_ar + ux_a * 3.8, ay_ar + uy_a * 3.8, 0.032), 0.28, 0.015, p["line_white"])

    # F) Traffic Signal Cantilever Gantries, Blue Directional Signs, Green Street-Name Signs & Twin-Arm Streetlights!
    def add_signal_gantry(px: float, py: float, arm_dx: float, arm_dy: float, pole_m: int, sign_txt: str | None = None) -> None:
        if not is_cam_clear_xy(px, py, 5.2):
            return
        b_st.cylinder((px, py, 0.0), (px, py, 6.35), 0.16, pole_m, segments=8)
        tx, ty = px + arm_dx, py + arm_dy
        b_st.beam((px, py, 6.10), (tx, ty, 6.10), 0.18, 0.18, pole_m)
        L = max(0.5, math.hypot(arm_dx, arm_dy))
        nx, ny = -arm_dy / L, arm_dx / L
        # Twin traffic signal heads with glowing green/red lenses (`C09-NE-R` & `C09-HK-F` iconic detail!)
        for frac in (0.52, 0.82):
            hx, hy = px + arm_dx * frac, py + arm_dy * frac
            oriented_box(b_st, (hx, hy, 5.85), (nx, ny), 0.42, 0.24, 1.15, p["pole_dark"])
            oriented_box(b_st, (hx + nx * 0.13, hy + ny * 0.13, 5.48), (nx, ny), 0.26, 0.04, 0.26, p["signal_green"])
            oriented_box(b_st, (hx - nx * 0.13, hy - ny * 0.13, 5.48), (-nx, -ny), 0.26, 0.04, 0.26, p["signal_green"])
        if sign_txt:
            mx, my = px + arm_dx * 0.36, py + arm_dy * 0.36
            for s_dir in (1.0, -1.0):
                signboard_3d(b_st, (mx + nx * 0.08 * s_dir, my + ny * 0.08 * s_dir, 6.05), (nx * s_dir, ny * s_dir), 3.2, 0.95, p["sign_blue"], p["guardrail_white"], sign_txt, p["sign_ivory"], depth=0.08)

    # 1) `C09-NE-F/R` Signalized Median Opening Gantry (`s = 205m`, `(-966.5, 7241.5)` spanning SE across SW-bound lanes!)
    g_ne_base = ne_pt(205.0, -14.2)
    g_ne_tip = ne_pt(205.0, -1.5)
    add_signal_gantry(g_ne_base[0], g_ne_base[1], g_ne_tip[0] - g_ne_base[0], g_ne_tip[1] - g_ne_base[1], p["pole_silver"])
    # 2) `C09-HK-F` Dark-Grey L-Frame Cantilever Traffic Signal on NW Divider Island (`(-1096.2, 7086.5)`) + Green `太阳宫北街` Sign!
    add_signal_gantry(-1099.5, 7091.5, -5.8, -4.2, p["pole_dark"], sign_txt="太阳宫北街")
    signboard_3d(b_st, (-1103.5, 7116.5, 2.35), (-0.64, -0.77), 2.1, 0.68, p["sign_green"], p["guardrail_white"], "← 太阳宫北街 →", p["sign_ivory"], subtext="TAIYANGGONG N. ST", sub_mat=p["sign_ivory"], depth=0.08)
    b_st.cylinder((-1103.5, 7116.5, 0.0), (-1103.5, 7116.5, 2.05), 0.05, p["pole_silver"], segments=6)
    # 3) `C09-BY-F/R` Overhead Blue Directional Gantry & `↑ 太阳宫中路` Signal Arm!
    add_signal_gantry(-1115.5, 7022.0, 7.5, -5.4, p["pole_silver"], sign_txt="↑ 太阳宫中路")
    add_signal_gantry(-1125.0, 6996.0, 9.5, -6.8, p["pole_silver"], sign_txt="北四环  望京 ↗")
    # 4) `C09-KD-R` CapitaMall NE Intersection Signal Gantry
    add_signal_gantry(-1325.0, 6696.0, -7.8, 6.2, p["pole_dark"])

    # Symmetrical White Twin-Arm Avenue Streetlights (`白色双挑弧形路灯`) along `太阳宫中路` & `太阳宫北街`!
    def add_twin_streetlight(lx: float, ly: float, az_deg: float) -> None:
        if not is_cam_clear_xy(lx, ly, 5.15):
            return
        b_st.cylinder((lx, ly, 0.0), (lx, ly, 9.8), 0.11, p["pole_white"], segments=7, r2=0.075)
        rad = math.radians(az_deg)
        nx, ny = math.cos(rad), -math.sin(rad)
        for s_arm in (-1.0, 1.0):
            ax_t, ay_t = lx + nx * s_arm * 2.15, ly + ny * s_arm * 2.15
            b_st.beam((lx, ly, 9.5), (ax_t, ay_t, 10.35), 0.07, 0.07, p["pole_white"])
            b_st.box((ax_t, ay_t, 10.32), (0.48, 0.24, 0.12), p["pole_dark"])

    for s_lt in range(18, 1040, 32):
        for lat_lt in (-10.6, 10.6):
            px_lt, py_lt = ne_pt(float(s_lt), lat_lt)
            add_twin_streetlight(px_lt, py_lt, 36.0)
    for k_lt in range(9):
        t_lt = k_lt / 8.0
        add_twin_streetlight(-1505.0 + 180.0 * t_lt, 6480.0 + 230.0 * t_lt, 38.3)
        add_twin_streetlight(-1523.0 + 180.0 * t_lt, 6494.0 + 230.0 * t_lt, 38.3)
    for k_hk in range(16):
        t_hk = k_hk / 15.0
        add_twin_streetlight(-1048.0 + 510.0 * t_hk, 7038.0 - 490.0 * t_hk, 134.0)

    # Twin Tall Silver Telecommunication Monopole / Lattice Towers in Taiyanggong Park (`C09-NE-R` left skyline exact detail!)
    for tx_tw, ty_tw, h_tw in ((-918.0, 7152.0, 38.0), (-904.0, 7132.0, 34.0)):
        b_st.cylinder((tx_tw, ty_tw, 0.0), (tx_tw, ty_tw, h_tw), 0.42, p["pole_silver"], segments=8, r2=0.18)
        for z_ring in (h_tw - 9.0, h_tw - 5.5, h_tw - 2.2):
            b_st.cylinder((tx_tw, ty_tw, z_ring), (tx_tw, ty_tw, z_ring + 0.35), 1.35, p["pole_dark"], segments=8)

    # G) Continuous Rows of Mature Winter Street Trees (`7.5m` spacing!) across ALL Taiyanggong Corridors!
    pine_mats = [p["pine_dark"], p["pine_mid"]]

    def plant_tyg_winter_tree(tx: float, ty: float, sc: float = 0.94, whitewash: bool = False) -> None:
        d_c = min_cam_dist_xy(tx, ty)
        if d_c < 8.4:
            return
        sc_t = b_st.child((tx, ty, 0.0), rng.uniform(0.0, 2.0 * math.pi))
        foliage.winter_street_tree(
            sc_t, rng, p["bark"], p["twig"],
            scale=sc, fine_branches=(d_c <= 75.0),
            lime=(p["lime"] if whitewash else None),
        )

    # 1) `太阳宫中路` North Corridor (`s = 8..1050m`, continuous `7.5m` spacing on BOTH NW & SE hedge/sidewalk rows!)
    s_cur = 8.0
    while s_cur <= 1045.0:
        if not (203.0 <= s_cur <= 232.0):  # Keep signalized opening clear
            # NW & SE hedge-row winter trees + NW compound-wall sidewalk trees (`C09-NE-F/R` exact double-row canopy!)
            p_nw1 = ne_pt(s_cur, -10.6)
            p_se1 = ne_pt(s_cur, 10.6)
            plant_tyg_winter_tree(p_nw1[0], p_nw1[1], sc=rng.uniform(0.86, 1.04))
            plant_tyg_winter_tree(p_se1[0], p_se1[1], sc=rng.uniform(0.86, 1.04))
            if s_cur <= 380.0 and int(s_cur) % 15 < 8:
                p_nw2 = ne_pt(s_cur + 3.5, -15.4)
                plant_tyg_winter_tree(p_nw2[0], p_nw2[1], sc=rng.uniform(0.95, 1.12))
        s_cur += 7.5 if s_cur <= 480.0 else 14.0

    # 2) `太阳宫中路` South & Middle Corridors (`CapitaMall` promenade & `C09-BY-F/R`, `7.5m` spacing!)
    n_s_steps = int(285.0 // 7.5)
    for ks in range(n_s_steps):
        frac = ks / max(1, n_s_steps)
        # CapitaMall SE promenade trees (`TYG_02_facade`, `C09-KD-F/R`)
        plant_tyg_winter_tree(-1482.0 + 172.0 * frac, 6486.0 + 196.0 * frac, sc=rng.uniform(0.88, 1.06))
        # Opposite NW sidewalk trees (`TYG_02_axis` left)
        plant_tyg_winter_tree(-1528.0 + 182.0 * frac, 6498.0 + 228.0 * frac, sc=rng.uniform(0.86, 1.02))
    for km in range(26):
        fm = km / 25.0
        plant_tyg_winter_tree(-1268.0 + 168.0 * fm, 6762.0 + 242.0 * fm, sc=0.92)
        plant_tyg_winter_tree(-1294.0 + 174.0 * fm, 6786.0 + 238.0 * fm, sc=0.90)

    # 3) `太阳宫北街` (`C09-HK-F` & `C09-HK-R`, `7.5m` spacing on both NE & SW sidewalks!)
    for kh in range(38):
        d_hk = kh * 7.5
        # SE leg (`(-1045, 7035) -> (-550, 6560)`)
        if d_hk <= 280.0:
            t_h = d_hk / 280.0
            plant_tyg_winter_tree(-1046.0 + 210.0 * t_h, 7038.0 - 202.0 * t_h, sc=0.92)
            plant_tyg_winter_tree(-1072.0 + 210.0 * t_h, 7010.0 - 202.0 * t_h, sc=0.90)
        # NW leg (`(-1092, 7094) -> (-1320, 7445)`, `C09-HK-F` left sidewalk + evergreen pines!)
        if d_hk <= 240.0:
            t_n = d_hk / 240.0
            plant_tyg_winter_tree(-1090.0 - 145.0 * t_n, 7094.0 + 225.0 * t_n, sc=0.96)
            plant_tyg_winter_tree(-1118.0 - 145.0 * t_n, 7076.0 + 225.0 * t_n, sc=0.90)
    # Dark evergreen pines behind `C09-HK-F` left bus stop (`C09-HK-F.png` exact visual!)
    for px_p, py_p in ((-1098.0, 7112.0), (-1103.0, 7122.0), (-1093.0, 7104.0), (-892.0, 7185.0), (-882.0, 7215.0)):
        if min_cam_dist_xy(px_p, py_p) >= 7.5:
            sc_p = b_st.child((px_p, py_p, 0.0), rng.uniform(0.0, 6.28))
            foliage.evergreen_cypress(sc_p, rng, p["bark"], pine_mats, height=9.2, radius=1.9)

    # ------------------------------------------------------------------
    # LAYER 4: 100% 4-Sided Fenestrated Taiyanggong High-Rise & Community Buildings
    # ------------------------------------------------------------------
    style_wall_map = {
        "tygy_orange_white": (p["tygy_terracotta"], p["tygy_ivory"], p["unicom_dark_stone"]),
        "warm_beige_tower": (p["tower_warm_stone"], p["tower_champagne"], p["unicom_dark_stone"]),
        "tan_brown_tower": (p["tower_tan_brown"], p["tygy_ivory"], p["unicom_dark_stone"]),
        "stone_office": (p["cm_cream_stone"], p["cm_silver_fin"], p["cm_slate_dark"]),
        "podium_stone": (p["unicom_grey_stone"], p["cm_silver_fin"], p["unicom_dark_stone"]),
        "school_red_pitched": (p["school_red_brick"], p["tygy_ivory"], p["unicom_dark_stone"]),
        "school_blue_white": (p["tygy_ivory"], p["school_blue_panel"], p["unicom_dark_stone"]),
        "res_slab_6f": (p["tower_champagne"], p["tygy_ivory"], p["unicom_dark_stone"]),
    }
    tyg_shops = ("链家地产", "便利蜂 24H", "同仁堂健康", "鲜果生活超市", "兰州牛肉面", "中国建设银行", "烘焙咖啡", "干洗家政")
    shop_bgs = [p["ad_haidilao"], p["sign_blue"], p["sign_green"], p["ad_coral"]]

    n_built = 0
    for bldg in plan["buildings"]:
        poly: s.Polygon = s.geometry.polygon.orient(bldg["poly"], sign=1.0)
        c_pt = poly.centroid
        if min_cam_dist_xy(c_pt.x, c_pt.y) < 48.0:
            for _, cx_e, cy_e, _ in load_street_camera_eyes():
                if abs(c_pt.x - cx_e) < 60.0 and abs(c_pt.y - cy_e) < 60.0:
                    cam_disk = s.Point(cx_e, cy_e).buffer(5.2)
                    if poly.intersects(cam_disk):
                        diff_p = poly.difference(cam_disk)
                        parts_p = [pt for pt in s.get_parts(diff_p) if pt.geom_type == "Polygon" and pt.area > 20.0]
                        poly = s.geometry.polygon.orient(max(parts_p, key=lambda gp: gp.area), sign=1.0) if parts_p else None
                        if poly is None:
                            break
            if poly is None:
                continue

        h_m = float(bldg["height_m"])
        lv = max(1, int(bldg["levels"]))
        st_name = bldg["style"]
        wall_m, rib_m, plinth_m = style_wall_map.get(st_name, (p["tower_warm_stone"], p["tygy_ivory"], p["unicom_dark_stone"]))
        is_cor = bldg["tier"] == "corridor"
        near_cam = min_cam_dist_xy(c_pt.x, c_pt.y) <= 135.0
        has_ret = bool(bldg.get("has_retail")) and lv >= 3
        floor_h = h_m / lv
        ring = list(poly.exterior.coords)
        n_built += 1

        for idx_e, ((ax, ay), (bx, by)) in enumerate(zip(ring[:-1], ring[1:])):
            seg_len = math.hypot(bx - ax, by - ay)
            if seg_len < 0.8:
                continue
            ux, uy = (bx - ax) / seg_len, (by - ay) / seg_len
            nx, ny = uy, -ux

            p_top = 3.8 if has_ret else 1.2
            b_fab.quad((ax, ay, 0.0), (bx, by, 0.0), (bx, by, p_top), (ax, ay, p_top), plinth_m)
            b_fab.quad((ax, ay, p_top), (bx, by, p_top), (bx, by, h_m), (ax, ay, h_m), wall_m)

            # Vertical ivory/champagne structural pilasters on `20-32F` residential high-rises (`太阳公元` signature look!)
            if lv >= 14 and seg_len >= 9.0:
                n_ribs = max(2, int(seg_len // 7.5))
                for kr in range(n_ribs + 1):
                    u_r = kr * (seg_len / n_ribs)
                    rx, ry = ax + ux * u_r, ay + uy * u_r
                    ra_x, ra_y = rx - ux * 0.35 + nx * 0.14, ry - uy * 0.35 + ny * 0.14
                    rb_x, rb_y = rx + ux * 0.35 + nx * 0.14, ry + uy * 0.35 + ny * 0.14
                    b_fab.quad((ra_x, ra_y, p_top), (rb_x, rb_y, p_top), (rb_x, rb_y, h_m + 1.2), (ra_x, ra_y, h_m + 1.2), rib_m)

            # 1F Retail Shopfronts
            if has_ret and seg_len >= 10.0:
                sx0, sy0 = ax + ux * 0.9 + nx * 0.08, ay + uy * 0.9 + ny * 0.08
                sx1, sy1 = bx - ux * 0.9 + nx * 0.08, by - uy * 0.9 + ny * 0.08
                b_fab.quad((sx0, sy0, 0.22), (sx1, sy1, 0.22), (sx1, sy1, 3.15), (sx0, sy0, 3.15), p["cm_shop_glass"])
                b_fab.quad((sx0 - nx * 0.28, sy0 - ny * 0.28, 0.26), (sx1 - nx * 0.28, sy1 - ny * 0.28, 0.26), (sx1 - nx * 0.28, sy1 - ny * 0.28, 3.05), (sx0 - nx * 0.28, sy0 - ny * 0.28, 3.05), p["shop_lit"])
                sh_idx = (idx_e + int(abs(ax * 0.5 + ay * 0.5))) % len(tyg_shops)
                if near_cam:
                    signboard_3d(b_fab, (0.5 * (ax + bx), 0.5 * (ay + by), 3.50), (nx, ny), min(11.0, seg_len - 2.2), 0.72, shop_bgs[sh_idx % len(shop_bgs)], p["tygy_ivory"], tyg_shops[sh_idx], p["sign_ivory"], depth=0.12)
                else:
                    b_fab.quad((sx0 + nx * 0.05, sy0 + ny * 0.05, 3.18), (sx1 + nx * 0.05, sy1 + ny * 0.05, 3.18), (sx1 + nx * 0.05, sy1 + ny * 0.05, 3.78), (sx0 + nx * 0.05, sy0 + ny * 0.05, 3.78), shop_bgs[sh_idx % len(shop_bgs)])

            # Upper-floor 4-sided fenestration
            if seg_len >= 4.2 and lv >= 2:
                start_lv = 1 if has_ret else 0
                if st_name == "school_blue_white":
                    for fl_i in range(lv):
                        wz0 = fl_i * floor_h + 0.8
                        wz1 = (fl_i + 1) * floor_h - 0.35
                        b_fab.quad((ax + nx * 0.06, ay + ny * 0.06, wz0 - 0.45), (bx + nx * 0.06, by + ny * 0.06, wz0 - 0.45), (bx + nx * 0.06, by + ny * 0.06, wz0), (ax + nx * 0.06, ay + ny * 0.06, wz0), p["school_blue_panel"])
                        b_fab.quad((ax + ux * 0.5 + nx * 0.05, ay + uy * 0.5 + ny * 0.05, wz0), (bx - ux * 0.5 + nx * 0.05, by - uy * 0.5 + ny * 0.05, wz0), (bx - ux * 0.5 + nx * 0.05, by - uy * 0.5 + ny * 0.05, wz1), (ax + ux * 0.5 + nx * 0.05, ay + uy * 0.5 + ny * 0.05, wz1), p["cm_sky_glass"])
                elif is_cor and near_cam:
                    bay_w = 3.4
                    n_bays = max(1, int(seg_len // bay_w))
                    step = seg_len / n_bays
                    for fl_i in range(start_lv, lv):
                        wz0 = fl_i * floor_h + 0.85
                        wz1 = min(h_m - 0.35, (fl_i + 1) * floor_h - 0.38)
                        if wz1 - wz0 < 0.65:
                            continue
                        bm = p["blind_champagne"] if fl_i % 2 == 0 else p["blind_bright"]
                        for k in range(n_bays):
                            u0, u1 = (k + 0.18) * step, (k + 0.82) * step
                            p0x, p0y = ax + ux * u0 + nx * 0.06, ay + uy * u0 + ny * 0.06
                            p1x, p1y = ax + ux * u1 + nx * 0.06, ay + uy * u1 + ny * 0.06
                            b_fab.quad((p0x, p0y, wz0), (p1x, p1y, wz0), (p1x, p1y, wz1), (p0x, p0y, wz1), p["window_glass"])
                            b_fab.quad((p0x - nx * 0.03, p0y - ny * 0.03, wz0), (p1x - nx * 0.03, p1y - ny * 0.03, wz0), (p1x - nx * 0.03, p1y - ny * 0.03, wz1), (p0x - nx * 0.03, p0y - ny * 0.03, wz1), bm)
                            b_fab.quad((p0x + nx * 0.08, p0y + ny * 0.08, wz0 - 0.14), (p1x + nx * 0.08, p1y + ny * 0.08, wz0 - 0.14), (p1x + nx * 0.08, p1y + ny * 0.08, wz0), (p0x + nx * 0.08, p0y + ny * 0.08, wz0), rib_m)
                else:
                    for fl_i in range(start_lv, lv):
                        wz0 = fl_i * floor_h + 0.85
                        wz1 = min(h_m - 0.35, (fl_i + 1) * floor_h - 0.40)
                        if wz1 - wz0 < 0.65:
                            continue
                        p0x, p0y = ax + ux * 0.7 + nx * 0.05, ay + uy * 0.7 + ny * 0.05
                        p1x, p1y = bx - ux * 0.7 + nx * 0.05, by - uy * 0.7 + ny * 0.05
                        b_fab.quad((p0x, p0y, wz0), (p1x, p1y, wz0), (p1x, p1y, wz1), (p0x, p0y, wz1), p["cm_sky_glass"] if st_name == "stone_office" else p["window_glass"])
                        if fl_i % 2 == 0:
                            b_fab.quad((p0x + nx * 0.05, p0y + ny * 0.05, wz0 - 0.16), (p1x + nx * 0.05, p1y + ny * 0.05, wz0 - 0.16), (p1x + nx * 0.05, p1y + ny * 0.05, wz0), (p0x + nx * 0.05, p0y + ny * 0.05, wz0), rib_m)

        _paint_poly(b_fab, poly, h_m, p["roof_conc"])
        # Stepped Art-Deco crown on `20-32F` towers (`太阳公元` signature skyline crown!) or pitched red-tile roof on school
        if lv >= 18:
            crown_p = poly.buffer(-1.6)
            if not crown_p.is_empty and crown_p.area > 20.0:
                b_fab.extrude_shapely(crown_p, h_m, h_m + 3.2, wall_mat=rib_m, top_mat=p["roof_conc"])
        elif bldg.get("pitched"):
            rect = poly.minimum_rotated_rectangle
            rc = list(rect.exterior.coords)[:4]
            if len(rc) == 4:
                d01 = math.hypot(rc[1][0] - rc[0][0], rc[1][1] - rc[0][1])
                d12 = math.hypot(rc[2][0] - rc[1][0], rc[2][1] - rc[1][1])
                if d01 < d12:
                    rc = [rc[1], rc[2], rc[3], rc[0]]
                r0 = (0.5 * (rc[0][0] + rc[3][0]), 0.5 * (rc[0][1] + rc[3][1]), h_m + 2.6)
                r1 = (0.5 * (rc[1][0] + rc[2][0]), 0.5 * (rc[1][1] + rc[2][1]), h_m + 2.6)
                vr = [(rc[0][0], rc[0][1], h_m + 0.1), (rc[1][0], rc[1][1], h_m + 0.1), (rc[2][0], rc[2][1], h_m + 0.1), (rc[3][0], rc[3][1], h_m + 0.1), r0, r1]
                b_fab.mesh(vr, [(0, 1, 5, 4), (2, 3, 4, 5)], p["school_roof_tile"])
                b_fab.mesh(vr, [(3, 0, 4), (1, 2, 5)], p["school_red_brick"])

    return {"buildings_built": n_built}


def build_taiyanggong_master(plan_override: Dict[str, Any] | None = None) -> Dict[str, Any]:
    t0 = time.monotonic()
    plan = plan_override if plan_override is not None else load_taiyanggong_gis_plan()
    ir = DistrictIR("taiyanggong_master")
    pal = make_taiyanggong_palette(ir)
    bldg_stats = build_taiyanggong_landmarks_and_corridors(ir, pal, plan)

    pkg_name = "taiyanggong-master"
    ver_pkg = REV_DIR / pkg_name
    if (ver_pkg / "core").exists():
        shutil.rmtree(ver_pkg / "core")
    sec_stats = ir.write_section(ver_pkg / "core")

    assign_meta = {
        "job": pkg_name,
        "place": "大太阳宫全域1.8x2.0km高精连片包 (凯德MALL弧形香槟银灰铝板幕墙商业体/10号线太阳宫站C口/太阳公元28-32F高层群/太阳宫北街交口联通楼与中建玖合府/人朝分灰瓦白院墙/太阳宫中路北延至北四环望京桥)",
        "version": REV_SUBDIR,
        "bounds_xy_m": TAIYANGGONG_BOUNDS,
        "origin_enu_m": [-3800.0, 5250.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_TYG_02_facade", "eye": [-1370.201, 6653.737, 2.32], "target": [-1306.5, 6643.4, 12.2], "hfov": 84.9},
        {"id": "Pano_C09_KD_F", "eye": [-1377.193, 6645.031, 2.32], "target": [-1315.6, 6663.3, 12.3], "hfov": 91.6},
        {"id": "Pano_C09_NE_F", "eye": [-981.031, 7205.432, 2.32], "target": [-944.7, 7259.3, 4.6], "hfov": 91.6},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    summary = {
        "package": pkg_name,
        "version": REV_SUBDIR,
        "bounds_xy_m": TAIYANGGONG_BOUNDS,
        "elapsed_s": round(time.monotonic() - t0, 2),
        "plan_roads": len(plan["roads"]),
        "plan_buildings": len(plan["buildings"]),
        "bldg_stats": bldg_stats,
        "section_stats": sec_stats,
    }
    print("[TAIYANGGONG MASTER BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_taiyanggong_master()
