"""
Clean-Room Beijing Multi-Ring OSM Urban Fabric (`399 km²`, ~50,000 Real Buildings) &
5th-Ring Horizon Skyline (`1,080 km²`) for AutoSim2 Beijing (`urban_osm.py` v5.0).

Synthesizes all ~50,000 deduplicated real Beijing OpenStreetMap buildings across the 2nd, 3rd, and 4th Ring Roads:
  - Authentic District Architectural Typologies:
      1. Old Beijing 2nd-Ring Historic Courtyard & Hutong Protection Zone (`二环内青砖灰瓦硬山双坡四合院胡同肌理`)
      2. Beijing 6 Major Business Skylines (`国贸CBD / 金融街 / 丽泽商务区 / 中关村 / 望京 / 东二三环走廊`)
      3. Multi-ring Danwei compounds, university campuses & 6-to-26 story Beijing residential communities
  - Authored 12.2m Tiled PBR Window-Grid Facades (`ORM` glossy reflective glass panes + matte stone/plaster/brick mullions + dusk glow)
    on all `detail_tier == 0` buildings (~45,000 buildings at ~10 faces/building = crisp city-wide windows at <600k faces!)
  - Full 3D Mullions, Spandrels, Storefronts, South Balconies & AC Units (`detail_tier 1 & 2`) around all 30 cameras & 12 panoramas
  - Modular Streaming Export (`1km x 1km` inner tiles + `3km x 3km` outer ring sectors).
"""

from __future__ import annotations

import math
import random
import re
from types import SimpleNamespace
from typing import Any, Dict, List, Tuple

import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

from graphic_textures import ensure_commercial_graphic_textures
from ir_model import DistrictIR, TransformScope
from siteplan_osm import GuomaoSitePlan


def create_urban_palette(ir: DistrictIR, gfx: Dict[str, str]) -> SimpleNamespace:
    plaster_cols = ["#c5bcb0", "#b8afa2", "#cfc7ba", "#b49c88", "#c2b6a3", "#a89f94"]
    stone_cols = ["#b9b6ae", "#9e9c96", "#c8c2b6", "#888a8c", "#aca69b"]
    glass_cols = ["#3f5668", "#4c677a", "#354654", "#546e7a", "#3d4e57"]

    def _facade_mat(label: str, key: str) -> int:
        return ir.mat(
            label,
            "#ffffff",
            kind="authored_pbr",
            rough=1.0,
            metal=1.0,
            tile_m=12.2,
            authored_uv=True,
            world_uv_tile=True,
            window_night_glow=True,
            bc_path=gfx[f"{key}_bc"],
            nor_path=gfx[f"{key}_n"],
            orm_path=gfx[f"{key}_orm"],
        )

    return SimpleNamespace(
        plaster=[ir.mat(f"街坊·住宅涂料_{i}", c, kind="plaster", rough=0.72, tile_m=3.0) for i, c in enumerate(plaster_cols)],
        brick=[ir.mat(f"街坊·砖墙_{i}", c, kind="brick", rough=0.76, tile_m=2.8) for i, c in enumerate(["#9e6b56", "#8c5948", "#8f7a68"])],
        stone=[ir.mat(f"街坊·公建石材_{i}", c, kind="stone", rough=0.55, tile_m=2.6) for i, c in enumerate(stone_cols)],
        glass=[ir.mat(f"街坊·建筑窗玻_{i}", c, kind="curtain_glass", rough=0.10, metal=0.34) for i, c in enumerate(glass_cols)],
        frame_light=ir.mat("街坊·浅灰铝框", "#cfd2d0", kind="metal", rough=0.36, metal=0.52),
        frame_dark=ir.mat("街坊·深灰窗框", "#3c4044", kind="metal", rough=0.40, metal=0.56),
        roof_conc=ir.mat("街坊·平屋面防水层", "#737572", kind="roof", rough=0.82, tile_m=5.0),
        trim_dark=ir.mat("街坊·女儿墙压顶", "#56585a", kind="concrete", rough=0.68, tile_m=2.5),
        mech_metal=ir.mat("街坊·屋顶机电金属", "#94989a", kind="metal", rough=0.46, metal=0.55),
        shop_glow=ir.mat("街坊·底商暖光橱窗", "#ffdfa8", kind="crown_glow", rough=0.18, emit=2.8),
        # Tiled PBR Window-Grid Facades for 45,000+ `detail_tier == 0` Multi-Ring Buildings
        lod_office_glass=_facade_mat("全城街坊·现代玻璃幕墙窗格", "gfx_facade_office_glass"),
        lod_office_stone=_facade_mat("全城街坊·公建干挂石材窗格", "gfx_facade_office_stone"),
        lod_res_warm=_facade_mat("全城街坊·暖米居住社区窗格", "gfx_facade_res_warm"),
        lod_res_brick=_facade_mat("全城街坊·红褐砖混大院窗格", "gfx_facade_res_brick"),
        # Old Beijing 2nd-Ring Hutong & Siheyuan Courtyards (`青砖灰瓦四合院`)
        hutong_wall=ir.mat("老城胡同·四合院青灰砖墙", "#6d7074", kind="plaster", rough=0.80, tile_m=2.4),
        hutong_roof=ir.mat(
            "老城胡同·四合院硬山青灰筒瓦",
            "#ffffff",
            kind="authored_pbr",
            rough=0.68,
            metal=0.04,
            tile_m=1.6,
            authored_uv=True,
            world_uv_tile=True,
            bc_path=gfx["gfx_roof_hutong_grey_bc"],
            nor_path=gfx["gfx_roof_hutong_grey_n"],
            orm_path=gfx["gfx_roof_hutong_grey_orm"],
        ),
        distant=[
            ir.mat(f"远景·北京五环天际线体块_{i}", c, kind="distant_city", rough=0.68, metal=0.08, pitch=3.2, floor_h=3.6)
            for i, c in enumerate(["#8d9196", "#9a958d", "#7f868d", "#a6a197", "#747b82", "#938a80"])
        ],
    )


def _register_building_prop_prototypes(ir: DistrictIR, m: SimpleNamespace) -> None:
    ir.category = "04_Prototypes"
    ac = ir.batch("建筑外机原型_ACUnit", proto_id="bldg_ac_unit")
    ac.box((0, -0.20, 0), (0.86, 0.36, 0.58), m.frame_light)
    ac.cylinder((-0.10, -0.38, 0), (-0.10, -0.40, 0), 0.21, m.frame_dark, segments=12)

    rv = ir.batch("屋面冷却风机原型_RoofCooler", proto_id="bldg_roof_cooler")
    rv.box((0, 0, 0.55), (1.85, 1.85, 1.10), m.mech_metal)
    rv.cylinder((0, 0, 1.10), (0, 0, 1.32), 0.68, m.frame_dark, segments=14)


def _in_old_city_hutong_zone(cx: float, cy: float) -> bool:
    """True inside Beijing 2nd Ring historic courtyard protection quarters (excluding Financial St, Chang'an, Xidan, Wangfujing)."""
    if not (-9050.0 < cx < -2580.0 and -4450.0 < cy < 4080.0):
        return False
    if -780.0 < cy < -150.0:  # Chang'an Avenue monumental & ministerial corridor
        return False
    if -9080.0 < cx < -7850.0 and -450.0 < cy < 1600.0:  # Beijing Financial Street (`金融街`)
        return False
    if -7650.0 < cx < -6950.0 and -450.0 < cy < 950.0:   # Xidan commercial hub (`西单`)
        return False
    if -4650.0 < cx < -3620.0 and -450.0 < cy < 1080.0:  # Wangfujing / Dongdan commercial hub (`王府井/东单`)
        return False
    if -5320.0 < cx < -3750.0 and -1680.0 < cy < -1150.0:# Chongwenmen / Qianmen East commercial boulevard
        return False
    if -3350.0 < cx < -2580.0 and (720.0 < cy < 1480.0 or 2550.0 < cy < 3750.0):  # Chaoyangmen / Dongzhimen inner towers
        return False
    return True


def _in_business_skyline_hub(cx: float, cy: float) -> bool:
    """True inside Beijing's major high-rise financial/tech/industrial hubs across 2nd..6th Rings."""
    return (
        (-1300.0 < cx < 1850.0 and -1100.0 < cy < 1300.0)          # Guomao CBD + SKP/Huamao + WFC
        or (-9080.0 < cx < -7850.0 and -450.0 < cy < 1600.0)       # Financial Street (`金融街`)
        or (-12100.0 < cx < -10450.0 and -5600.0 < cy < -4350.0)   # Lize Financial Business District (`丽泽商务区`)
        or (-13300.0 < cx < -10600.0 and 6900.0 < cy < 9200.0)     # Zhongguancun Sci-Tech Corridor (`中关村`)
        or (750.0 < cx < 2750.0 and 8100.0 < cy < 10000.0)         # Wangjing Business Hub (`望京`)
        or (-1100.0 < cx < 650.0 and 4500.0 < cy < 6200.0)         # Sanyuanqiao / Lufthansa (`燕莎/三元桥`)
        or (2800.0 < cx < 5600.0 and -14500.0 < cy < -11200.0)     # Yizhuang Economic-Tech Core (`亦庄核心区`)
        or (-14200.0 < cx < -10600.0 and 11200.0 < cy < 14200.0)   # Shangdi / Zhongguancun Software Park (`上地/软件园`)
        or (16200.0 < cx < 18600.0 and -1200.0 < cy < 1400.0)      # East 6th Ring Tongzhou Canal CBD (`通州运河商务区`)
        or (-4800.0 < cx < -1800.0 and 19200.0 < cy < 21800.0)     # North 6th Ring Changping Future Science City (`未来科学城`)
    )


def _parse_osm_height(w: Dict[str, Any], poly: Polygon, rng: random.Random) -> Tuple[float, int, bool, bool]:
    """Returns `(height_m, num_levels, is_office, is_hutong)`."""
    tags = w.get("tags", {})
    btype = tags.get("building", "yes")
    name = tags.get("name", "")
    cx, cy = poly.centroid.x, poly.centroid.y
    in_hub = _in_business_skyline_hub(cx, cy)

    is_office = (
        btype in ("office", "commercial", "hotel", "retail", "public", "civic")
        or any(k in name for k in ("大厦", "中心", "国际", "金融", "广场", "饭店", "酒店", "银行", "商务", "SOHO", "总部", "商城"))
        or (in_hub and poly.area > 680.0 and btype not in ("apartments", "residential", "dormitory"))
    )
    floor_h = 4.05 if is_office else 3.05

    def _num(key: str) -> float:
        m_num = re.search(r"[0-9]+(?:\.[0-9]+)?", str(tags.get(key, "")))
        return float(m_num.group(0)) if m_num else 0.0

    h_val = _num("height")
    lv_val = _num("building:levels")
    area = poly.area

    # Preserve low-rise 1-3 story historic industrial gallery skyline inside 798 Art District (`798艺术区`, `sv_34` 1:1!)
    if 2300.0 < cx < 3420.0 and 7620.0 < cy < 8460.0 and h_val == 0.0 and lv_val == 0.0:
        n_798 = rng.choice([1, 2, 2, 3])
        return n_798 * 4.2, n_798, False, False

    # Preserve low-rise 1-2 story imperial garden pavilions around Summer Palace & Yuquan Hill (`颐和园保护区`, `sv_33` 1:1!)
    if -18500.0 < cx < -15250.0 and 8450.0 < cy < 10250.0 and h_val == 0.0 and lv_val == 0.0:
        return 4.6 + rng.uniform(-0.6, 1.2), 1, False, True

    # Preserve Ming-dynasty 1-2 story grey-brick historic houses inside & around Wanping Fortress / Lugou Bridge (`宛平城历史风貌保护区`)!
    if -21200.0 < cx < -19350.0 and -7550.0 < cy < -6550.0:
        if -20180.0 < cx < -19680.0 and -7180.0 < cy < -6780.0:
            return 4.5 + rng.uniform(-0.4, 1.2), 1, False, True
        if h_val == 0.0 and lv_val == 0.0:
            return 5.2 + rng.uniform(-0.6, 2.2), 2, False, True

    # Check Old Beijing 2nd-Ring Hutong Siheyuan Courtyard typology!
    if (not is_office) and area < 540.0 and _in_old_city_hutong_zone(cx, cy):
        if (h_val == 0.0 and lv_val == 0.0) or (0.0 < h_val <= 9.0) or (0.0 < lv_val <= 2.0):
            n_lv = 2 if (lv_val >= 2.0 or h_val >= 5.8 or (area > 340.0 and rng.random() < 0.25)) else 1
            h_ht = h_val if 3.0 <= h_val <= 9.0 else (3.7 + rng.uniform(-0.3, 0.5) if n_lv == 1 else 6.4)
            return h_ht, n_lv, False, True

    if 3.0 <= h_val <= 360.0:
        n_lv = max(1, int(round(lv_val if lv_val >= 1 else h_val / floor_h)))
        return h_val, n_lv, is_office, False
    if lv_val >= 1.0:
        n_lv = int(round(lv_val))
        return max(3.5, n_lv * floor_h), n_lv, is_office, False

    if area < 65.0 or btype in ("shed", "garage", "roof", "service", "kiosk"):
        n_lv = 1
    elif area < 220.0:
        n_lv = rng.choice([2, 3, 4])
    elif is_office:
        if in_hub and area > 950.0:
            n_lv = rng.choice([16, 20, 24, 28, 34])
        elif area > 850.0:
            n_lv = rng.choice([10, 14, 18, 22])
        else:
            n_lv = rng.choice([6, 8, 11])
    else:
        # Inside 2nd Ring non-hutong residential compounds are mostly 5-7 story walkups; 3rd-4th Ring has 6-24 story slabs
        in_2nd = -9250.0 < cx < -2350.0 and -4550.0 < cy < 4150.0
        if in_2nd:
            n_lv = rng.choice([5, 6, 6, 7, 11]) if area > 450.0 else rng.choice([2, 3, 5, 6])
        else:
            n_lv = rng.choice([12, 16, 18, 22, 24]) if area > 720.0 else rng.choice([6, 6, 6, 7, 11])
    return n_lv * floor_h, n_lv, is_office, False


def _build_hutong_courtyard_house(
    scope: TransformScope,
    poly: Polygon,
    eave_h: float,
    m: SimpleNamespace,
    rng: random.Random,
) -> None:
    """Builds an authentic Old Beijing grey-brick Siheyuan wing with pitched grey barrel-tile gable roof (`硬山灰筒瓦屋顶`)."""
    scope.extrude_shapely(poly, -0.05, eave_h, wall_mat=m.hutong_wall, top_mat=None, seed_val=rng.random())
    mrr = list(poly.minimum_rotated_rectangle.exterior.coords)
    if len(mrr) < 4:
        return
    p0, p1, p2 = mrr[0], mrr[1], mrr[2]
    d01 = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    d12 = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    cx, cy = 0.5 * (p0[0] + p2[0]), 0.5 * (p0[1] + p2[1])
    if d01 >= d12:
        L, W = d01, d12
        yaw = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    else:
        L, W = d12, d01
        yaw = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    hl = L * 0.5 + 0.32
    hw = W * 0.5 + 0.36
    ridge_z = eave_h + min(2.15, max(0.85, W * 0.26))
    rf = scope.child((cx, cy, 0.0), yaw)
    v = [
        (-hl, -hw, eave_h - 0.06),
        (hl, -hw, eave_h - 0.06),
        (hl, hw, eave_h - 0.06),
        (-hl, hw, eave_h - 0.06),
        (-hl, 0.0, ridge_z),
        (hl, 0.0, ridge_z),
    ]
    rf.mesh(v, [(0, 1, 5, 4), (2, 3, 4, 5)], m.hutong_roof)
    rf.mesh(v, [(3, 0, 4), (1, 2, 5)], m.hutong_wall)


def _build_detailed_building(
    ir: DistrictIR,
    scope: TransformScope,
    w: Dict[str, Any],
    raw_poly: Polygon,
    m: SimpleNamespace,
    detail_tier: int,
    storefront_clip_union: Any = None,
) -> bool:
    wid = int(w.get("id", 1))
    rng = random.Random(wid)
    tol = 0.15 if detail_tier >= 2 else (0.30 if detail_tier == 1 else 0.50)
    poly = raw_poly.simplify(tol, preserve_topology=True)
    if not isinstance(poly, Polygon) or poly.area < 12.0:
        return False

    h, n_lv, is_office, is_hutong = _parse_osm_height(w, poly, rng)
    if is_hutong:
        _build_hutong_courtyard_house(scope, poly, h, m, rng)
        return True

    # Fast LOD0 path for ~45,000 multi-ring Beijing buildings using authored window-grid PBR facades!
    if detail_tier == 0:
        if is_office:
            lod_mat = m.lod_office_glass if (h >= 36.0 or wid % 2 == 0) else m.lod_office_stone
        else:
            lod_mat = m.lod_res_warm if wid % 4 != 0 else m.lod_res_brick
        scope.extrude_shapely(poly, -0.05, h, wall_mat=lod_mat, top_mat=m.roof_conc, seed_val=rng.random())
        if h >= 32.0 and poly.area > 360.0:
            rep = poly.representative_point()
            scope.box((rep.x, rep.y, h + 1.6), (6.5, 5.2, 3.2), m.trim_dark)
        return False

    wall_mat = rng.choice(m.stone) if is_office else rng.choice(m.plaster if wid % 5 != 0 else m.brick)
    glass_mat = rng.choice(m.glass)
    frame_mat = m.frame_dark if is_office else m.frame_light

    has_podium_cut = storefront_clip_union is not None and (not storefront_clip_union.is_empty) and poly.intersects(storefront_clip_union)
    z_podium_cut = min(h, 11.50) if has_podium_cut else -0.05

    if has_podium_cut:
        lower_poly = poly.difference(storefront_clip_union)
        if not lower_poly.is_empty:
            scope.extrude_shapely(lower_poly, -0.05, z_podium_cut, wall_mat=wall_mat, top_mat=m.roof_conc if h <= z_podium_cut + 0.1 else None, seed_val=rng.random())
        if h > z_podium_cut + 0.1:
            scope.extrude_shapely(poly, z_podium_cut, h, wall_mat=wall_mat, top_mat=m.roof_conc, bottom_mat=wall_mat, seed_val=rng.random())
    else:
        scope.extrude_shapely(poly, -0.05, h, wall_mat=wall_mat, top_mat=m.roof_conc, seed_val=rng.random())

    parapet_ring = poly.difference(poly.buffer(-0.45))
    if not parapet_ring.is_empty:
        scope.extrude_shapely(parapet_ring, h, h + 0.85, wall_mat=m.trim_dark, top_mat=m.trim_dark)

    mrr = list(poly.minimum_rotated_rectangle.exterior.coords)
    e0, e1, e2 = mrr[0], mrr[1], mrr[2]
    d01 = math.hypot(e1[0] - e0[0], e1[1] - e0[1])
    d12 = math.hypot(e2[0] - e1[0], e2[1] - e1[1])
    if d01 < d12:
        d01, d12 = d12, d01
        e0, e1 = mrr[1], mrr[2]
    b_yaw = math.atan2(e1[1] - e0[1], e1[0] - e0[0])
    rep = poly.representative_point()
    if poly.area > 240.0 and min(d01, d12) > 9.0:
        pw = min(9.5, d01 * 0.30)
        pd = min(6.2, d12 * 0.34)
        ph = 3.4 if is_office else 2.7
        roof_loc = scope.child((rep.x, rep.y, h), b_yaw)
        roof_loc.box((0, 0, ph * 0.5), (pw, pd, ph), wall_mat)
        roof_loc.box((0, 0, ph + 0.12), (pw + 0.35, pd + 0.35, 0.24), m.trim_dark)
        if detail_tier >= 2 and is_office:
            for ox in (-pw * 0.75, pw * 0.75):
                wx, wy, wz = roof_loc.to_world((ox, 0.0, 0.02))
                if shapely.contains_xy(poly.buffer(-1.8), wx, wy):
                    ir.add_instance("bldg_roof_cooler", (wx, wy, wz), b_yaw, rng.uniform(0.9, 1.35))

    oriented = orient(poly, sign=1.0)
    coords = list(oriented.exterior.coords)
    tier_h = h / max(1, n_lv)
    bay_pitch = 2.85 if is_office else 3.35

    for (x0, y0), (x1, y1) in zip(coords, coords[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        if seg_len < 3.2:
            continue
        ang = math.atan2(y1 - y0, x1 - x0)
        edge = scope.child((x0, y0, 0.0), ang)
        n_bays = max(1, int(round((seg_len - 0.8) / bay_pitch)))
        step = (seg_len - 0.8) / n_bays

        if is_office and h >= 22.0:
            win_h = tier_h * 0.72
            for fl in range(n_lv):
                z_bot = fl * tier_h + (0.22 if fl == 0 else 0.48)
                if has_podium_cut and z_bot < z_podium_cut:
                    continue
                z_top = z_bot + (tier_h * 0.84 if fl == 0 else win_h)
                fmat_use = m.shop_glow if (fl == 0 and detail_tier >= 1 and rng.random() < 0.36) else glass_mat
                for k in range(n_bays):
                    xa = 0.45 + k * step + 0.08
                    xb = 0.45 + (k + 1) * step - 0.08
                    if xb > xa:
                        edge.quad((xa, -0.06, z_bot), (xb, -0.06, z_bot), (xb, -0.06, z_top), (xa, -0.06, z_top), fmat_use, seed_val=rng.random())
                if detail_tier >= 2 or (detail_tier == 1 and fl % 2 == 0):
                    sp_h = 0.34 if fl == 0 else 0.16
                    edge.box((seg_len * 0.5, -0.09, z_top + sp_h * 0.5), (seg_len - 0.7, 0.16, sp_h), frame_mat if fl > 0 else m.trim_dark)
            if detail_tier >= 1:
                z_m0 = max(0.0, z_podium_cut) if has_podium_cut else 0.0
                if h > z_m0 + 0.5:
                    m_step = 1 if detail_tier >= 2 else 2
                    for k in range(0, n_bays + 1, m_step):
                        xm = 0.45 + k * step
                        edge.box((xm, -0.10, 0.5 * (z_m0 + h)), (0.14, 0.18, h - z_m0), frame_mat)
        else:
            is_south = math.sin(ang + math.pi * 0.5) < -0.55 or math.cos(ang) > 0.65
            ww = min(step * 0.62, 2.1)
            wh = min(tier_h * 0.56, 1.75)
            for fl in range(n_lv):
                zc = (fl + 0.55) * tier_h
                if has_podium_cut and (zc - wh * 0.5) < z_podium_cut:
                    continue
                for k in range(n_bays):
                    xc = 0.40 + (k + 0.5) * step
                    if fl == 0 and detail_tier >= 1 and seg_len > 12.0 and k % 3 == 1 and rng.random() < 0.42:
                        shop_mat = m.shop_glow if rng.random() < 0.45 else glass_mat
                        edge.quad((xc - step * 0.42, -0.07, 0.15), (xc + step * 0.42, -0.07, 0.15), (xc + step * 0.42, -0.07, 2.65), (xc - step * 0.42, -0.07, 2.65), shop_mat, seed_val=rng.random())
                        edge.box((xc, -0.12, 2.92), (step * 0.88, 0.18, 0.48), m.trim_dark)
                        continue
                    edge.quad((xc - ww * 0.5, -0.05, zc - wh * 0.5), (xc + ww * 0.5, -0.05, zc - wh * 0.5), (xc + ww * 0.5, -0.05, zc + wh * 0.5), (xc - ww * 0.5, -0.05, zc + wh * 0.5), glass_mat, seed_val=rng.random())
                    if detail_tier >= 2:
                        edge.box((xc, -0.09, zc - wh * 0.5 - 0.04), (ww + 0.14, 0.12, 0.08), m.trim_dark)
                        if is_south and fl >= 1 and n_lv >= 5 and k % 3 == 1:
                            edge.box((xc, -0.42, zc - wh * 0.5 + 0.42), (step * 0.88, 0.78, 0.96), wall_mat)
                            edge.box((xc, -0.44, zc + 0.42), (step * 0.86, 0.74, 1.25), glass_mat, seed_val=rng.random())
                        elif fl >= 1 and rng.random() < 0.30:
                            wx, wy, wz = edge.to_world((xc + ww * 0.5 + 0.42, -0.22, zc - 0.35))
                            ir.add_instance("bldg_ac_unit", (wx, wy, wz), ang, 0.96)
    return False


def build_osm_urban_and_skyline(
    ir: DistrictIR,
    sp: GuomaoSitePlan,
    storefront_clip_union: Any = None,
    camera_eyes_xy: List[Tuple[float, float]] | None = None,
) -> None:
    """Partitions ~50,000 real Beijing OSM buildings across 399 km² into modular streaming tiles."""
    gfx = ensure_commercial_graphic_textures()
    m = create_urban_palette(ir, gfx)
    _register_building_prop_prototypes(ir, m)

    ir.category = "06_MID_Urban_Blocks"
    tile_batches: Dict[str, TransformScope] = {}

    def _get_tile_batch(cx: float, cy: float) -> TransformScope:
        if -3000.0 <= cx < 3000.0 and -3000.0 <= cy < 3000.0:
            tx = int(math.floor(cx / 1000.0))
            ty = int(math.floor(cy / 1000.0))
            tkey = f"Tile_X{tx:+02d}_Y{ty:+02d}".replace("+", "p").replace("-", "m")
        elif -16050.0 <= cx <= 5050.0 and -9050.0 <= cy <= 10050.0:
            sx = int(math.floor(cx / 3000.0))
            sy = int(math.floor(cy / 3000.0))
            tkey = f"RingSec_X{sx:+02d}_Y{sy:+02d}".replace("+", "p").replace("-", "m")
        elif -27050.0 <= cx <= 9050.0 and -15050.0 <= cy <= 15050.0:
            # 4th-to-5th Ring 4.5km x 4.5km streaming sectors
            sx5 = int(math.floor(cx / 4500.0))
            sy5 = int(math.floor(cy / 4500.0))
            tkey = f"Ring5Sec_X{sx5:+02d}_Y{sy5:+02d}".replace("+", "p").replace("-", "m")
        else:
            # Outer 5th-to-6th Ring 9km x 9km streaming sectors across 2,862 km² (`~32` compact meshes!)
            sx6 = int(math.floor(cx / 9000.0))
            sy6 = int(math.floor(cy / 9000.0))
            tkey = f"Ring6Sec_X{sx6:+02d}_Y{sy6:+02d}".replace("+", "p").replace("-", "m")
        if tkey not in tile_batches:
            tile_batches[tkey] = ir.batch(f"北京网格切片_{tkey}")
        return tile_batches[tkey]

    cam_pts = camera_eyes_xy or []
    inner_road_corridor = sp.primary_road_union.intersection(shapely.box(-3050.0, -3050.0, 3050.0, 3050.0)).buffer(130.0)
    shapely.prepare(inner_road_corridor)
    core_detail_box = shapely.box(-1080.0, -980.0, 1120.0, 1050.0)

    built_count = 0
    hutong_count = 0
    tier_counts = {0: 0, 1: 0, 2: 0}
    for w, poly in sp.osm_buildings:
        cx, cy = poly.centroid.x, poly.centroid.y
        min_cam_d2 = min(((cx - ex) ** 2 + (cy - ey) ** 2 for ex, ey in cam_pts), default=1e12)
        if min_cam_d2 < 290.0 ** 2 or core_detail_box.contains(poly.centroid):
            detail = 2
        elif min_cam_d2 < 520.0 ** 2 or (-3050.0 < cx < 3050.0 and -3050.0 < cy < 3050.0 and shapely.contains_xy(inner_road_corridor, cx, cy)):
            detail = 1
        else:
            detail = 0
        tier_counts[detail] += 1
        was_ht = _build_detailed_building(
            ir,
            _get_tile_batch(cx, cy),
            w,
            poly,
            m,
            detail_tier=detail,
            storefront_clip_union=storefront_clip_union if detail >= 1 else None,
        )
        if was_ht:
            hutong_count += 1
        built_count += 1

    # Outer Post-6th-Ring Horizon Metropolitan Massing Ring (surrounding the 2,862 km² active 6th-Ring OSM city!)
    ir.category = "07_SITE_Distant_Skyline"
    sky = ir.batch("北京六环外远景城市天际线_HorizonSkyline")
    rng = random.Random(202699)
    sky_count = 0
    for gx in np.arange(-34500.0, 27500.0, 620.0):
        for gy in np.arange(-28500.0, 32500.0, 620.0):
            if -30080.0 < gx < 23080.0 and -25080.0 < gy < 29080.0:
                continue
            if gx < -18500.0 and gy > 1200.0:
                continue  # Keep Western Hills (`西山/妙峰山/门头沟`) mountain range free of urban tower blocks!
            bx = gx + rng.uniform(-110.0, 110.0)
            by = gy + rng.uniform(-110.0, 110.0)
            bw = rng.uniform(48.0, 96.0)
            bd = rng.uniform(38.0, 82.0)
            bh = rng.uniform(55.0, 115.0) if rng.random() < 0.12 else rng.uniform(18.0, 48.0)
            dmat = rng.choice(m.distant)
            sky.box((bx, by, bh * 0.5), (bw, bd, bh), dmat, local_yaw=0.0, seed_val=rng.random())
            sky_count += 1

    ir.stats["osm_buildings_built"] = built_count
    ir.stats["hutong_courtyards_built"] = hutong_count
    ir.stats["osm_tiles_built"] = len(tile_batches)
    ir.stats["osm_tier_counts"] = tier_counts
    ir.stats["horizon_blocks_built"] = sky_count
