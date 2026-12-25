"""
Clean-Room OSM Urban Fabric (`MID` Tier) & Outer Beijing Horizon Skyline (`SITE` Tier)
for AutoSim2 Beijing Guomao CBD.

Synthesizes all ~1,400 non-overlapping OSM buildings around Guomao CBD with realistic
Beijing office curtain walls, commercial podiums, residential towers with south balconies,
rooftop mechanical penthouses/cooling equipment, and a 360-degree outer horizon massing ring.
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

from ir_model import DistrictIR, TransformScope
from siteplan_osm import GuomaoSitePlan, HD_BOX


def create_urban_palette(ir: DistrictIR) -> SimpleNamespace:
    plaster_cols = ["#c5bcb0", "#b8afa2", "#cfc7ba", "#b49c88", "#c2b6a3", "#a89f94"]
    stone_cols = ["#b9b6ae", "#9e9c96", "#c8c2b6", "#888a8c", "#aca69b"]
    glass_cols = ["#3f5668", "#4c677a", "#354654", "#546e7a", "#3d4e57"]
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
        distant=[
            ir.mat(f"远景·北京城市体块_{i}", c, kind="distant_city", rough=0.68, metal=0.08, pitch=3.2, floor_h=3.6)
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


def _parse_osm_height(w: Dict[str, Any], poly: Polygon, rng: random.Random) -> Tuple[float, int, bool]:
    tags = w.get("tags", {})
    btype = tags.get("building", "yes")
    name = tags.get("name", "")
    cx, cy = poly.centroid.x, poly.centroid.y
    in_cbd_core = -620.0 < cx < 650.0 and -650.0 < cy < 680.0

    is_office = (
        btype in ("office", "commercial", "hotel", "retail", "public", "civic")
        or any(k in name for k in ("大厦", "中心", "国际", "金融", "广场", "饭店", "酒店", "银行", "商务", "SOHO", "总部", "商城"))
        or (in_cbd_core and poly.area > 650.0 and btype not in ("apartments", "residential"))
    )
    floor_h = 4.05 if is_office else 3.05

    def _num(key: str) -> float:
        m_num = re.search(r"[0-9]+(?:\.[0-9]+)?", str(tags.get(key, "")))
        return float(m_num.group(0)) if m_num else 0.0

    h_val = _num("height")
    lv_val = _num("building:levels")
    if 3.0 <= h_val <= 360.0:
        n_lv = max(1, int(round(lv_val if lv_val >= 1 else h_val / floor_h)))
        return h_val, n_lv, is_office
    if lv_val >= 1.0:
        n_lv = int(round(lv_val))
        return max(3.5, n_lv * floor_h), n_lv, is_office

    # Realistic Beijing CBD & Chaoyang neighborhood height distribution when untagged
    area = poly.area
    if area < 65.0 or btype in ("shed", "garage", "roof", "service", "kiosk"):
        n_lv = 1
    elif area < 220.0:
        n_lv = rng.choice([2, 3, 4])
    elif is_office:
        if in_cbd_core and area > 950.0:
            n_lv = rng.choice([16, 22, 26, 30, 34])
        elif area > 850.0:
            n_lv = rng.choice([10, 14, 18, 22])
        else:
            n_lv = rng.choice([6, 8, 11])
    else:
        # Chaoyang residential compounds (6-floor walkups & 18-26 floor high-rise apartments)
        n_lv = rng.choice([14, 18, 22, 24]) if area > 720.0 else rng.choice([6, 6, 6, 7, 11])
    return n_lv * floor_h, n_lv, is_office


def _build_detailed_building(
    ir: DistrictIR,
    scope: TransformScope,
    w: Dict[str, Any],
    raw_poly: Polygon,
    m: SimpleNamespace,
    detail_tier: int,
    storefront_clip_union: Any = None,
) -> None:
    wid = int(w.get("id", 1))
    rng = random.Random(wid)
    poly = raw_poly.simplify(0.15 if detail_tier >= 2 else 0.35, preserve_topology=True)
    if not isinstance(poly, Polygon) or poly.area < 12.0:
        return

    h, n_lv, is_office = _parse_osm_height(w, poly, rng)
    wall_mat = rng.choice(m.stone) if is_office else rng.choice(m.plaster if wid % 5 != 0 else m.brick)
    glass_mat = rng.choice(m.glass)
    frame_mat = m.frame_dark if is_office else m.frame_light

    has_podium_cut = storefront_clip_union is not None and (not storefront_clip_union.is_empty) and poly.intersects(storefront_clip_union)
    z_podium_cut = min(h, 11.50) if has_podium_cut else -0.05

    # Main solid building mass (carving clean ground-floor recess where 3.2m 3D storefronts sit!)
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

    # Rooftop mechanical penthouse & cooling units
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

    if detail_tier == 0:
        return

    # Architectural facade fenestration along exterior walls
    oriented = orient(poly, sign=1.0)
    coords = list(oriented.exterior.coords)
    tier_h = h / max(1, n_lv)
    bay_pitch = 2.85 if is_office else 3.35

    for (x0, y0), (x1, y1) in zip(coords, coords[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        if seg_len < 3.2:
            continue
        ang = math.atan2(y1 - y0, x1 - x0)
        # For CCW polygon, outward normal points toward -Y in local edge frame (x along edge, -y outward)
        edge = scope.child((x0, y0, 0.0), ang)
        n_bays = max(1, int(round((seg_len - 0.8) / bay_pitch)))
        step = (seg_len - 0.8) / n_bays

        if is_office and h >= 22.0:
            # Curtain-wall glass band per floor with 3D horizontal spandrel reliefs, vertical mullions & ground-floor retail bays!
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
                # 3D projecting floor spandrel ledge & ground-floor podium cornice!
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
            # Residential / Low-rise punched windows + 3D window sills, south balconies & Chaoyang exterior AC units!
            is_south = math.sin(ang + math.pi * 0.5) < -0.55 or math.cos(ang) > 0.65
            ww = min(step * 0.62, 2.1)
            wh = min(tier_h * 0.56, 1.75)
            ac_proto = "ph_exterior_aircon_unit" if detail_tier >= 2 else "bldg_ac_unit"
            for fl in range(n_lv):
                zc = (fl + 0.55) * tier_h
                if has_podium_cut and (zc - wh * 0.5) < z_podium_cut:
                    continue
                for k in range(n_bays):
                    xc = 0.40 + (k + 0.5) * step
                    if fl == 0 and detail_tier >= 1 and seg_len > 12.0 and k % 3 == 1 and rng.random() < 0.42:
                        # Ground-floor neighborhood storefront or residential lobby glass entry + header fascia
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
                            ir.add_instance(ac_proto if ac_proto == "bldg_ac_unit" else "bldg_ac_unit", (wx, wy, wz), ang, 0.96)


def build_osm_urban_and_skyline(
    ir: DistrictIR,
    sp: GuomaoSitePlan,
    storefront_clip_union: Any = None,
    camera_eyes_xy: List[Tuple[float, float]] | None = None,
) -> None:
    """Partitions ~5,000+ real Beijing OSM buildings into 1km x 1km modular streaming tiles (`Tile_X*_Y*`)."""
    m = create_urban_palette(ir)
    _register_building_prop_prototypes(ir, m)

    ir.category = "06_MID_Urban_Blocks"
    tile_batches: Dict[str, TransformScope] = {}

    def _get_tile_batch(cx: float, cy: float) -> TransformScope:
        tx = int(math.floor(cx / 1000.0))
        ty = int(math.floor(cy / 1000.0))
        tkey = f"Tile_X{tx:+02d}_Y{ty:+02d}".replace("+", "p").replace("-", "m")
        if tkey not in tile_batches:
            tile_batches[tkey] = ir.batch(f"北京网格切片_{tkey}")
        return tile_batches[tkey]

    cam_pts = camera_eyes_xy or []
    road_corridor = sp.primary_road_union.buffer(135.0)
    shapely.prepare(road_corridor)
    core_detail_box = shapely.box(-1080.0, -980.0, 1120.0, 1050.0)

    built_count = 0
    tier_counts = {0: 0, 1: 0, 2: 0}
    for w, poly in sp.osm_buildings:
        cx, cy = poly.centroid.x, poly.centroid.y
        near_cam = any(math.hypot(cx - ex, cy - ey) < 280.0 for ex, ey in cam_pts)
        if near_cam or core_detail_box.contains(poly.centroid):
            detail = 2
        elif shapely.contains_xy(road_corridor, cx, cy):
            detail = 1
        else:
            detail = 0
        tier_counts[detail] += 1
        _build_detailed_building(
            ir,
            _get_tile_batch(cx, cy),
            w,
            poly,
            m,
            detail_tier=detail,
            storefront_clip_union=storefront_clip_union if detail >= 1 else None,
        )
        built_count += 1

    # Outer Beijing Metropolitan Horizon Skyline Ring (3,080 m .. 6,100 m = 150 km² continuous Beijing horizon!)
    ir.category = "07_SITE_Distant_Skyline"
    sky = ir.batch("北京远景城市天际线_HorizonSkyline")
    rng = random.Random(202699)
    sky_count = 0
    for gx in np.arange(-5950.0, 5960.0, 185.0):
        for gy in np.arange(-5950.0, 5960.0, 185.0):
            if -3040.0 < gx < 3040.0 and -3040.0 < gy < 3040.0:
                continue
            if abs(gx - (-80.0)) < 55.0 or abs(gx - (-2380.0)) < 55.0 or abs(gy - (-385.0)) < 55.0 or abs(gy - (-2035.0)) < 55.0:
                continue
            n_sub = rng.choice([1, 2])
            for _ in range(n_sub):
                bx = gx + rng.uniform(-55.0, 55.0)
                by = gy + rng.uniform(-55.0, 55.0)
                bw = rng.uniform(34.0, 72.0)
                bd = rng.uniform(28.0, 62.0)
                tall_chance = 0.26 if (by > -1200 and -4500 < bx < 3800) else 0.12
                bh = rng.uniform(78.0, 175.0) if rng.random() < tall_chance else rng.uniform(24.0, 68.0)
                dmat = rng.choice(m.distant)
                sky.box((bx, by, bh * 0.5), (bw, bd, bh), dmat, local_yaw=0.0, seed_val=rng.random())
                sky_count += 1

    ir.stats["osm_buildings_built"] = built_count
    ir.stats["osm_tiles_built"] = len(tile_batches)
    ir.stats["osm_tier_counts"] = tier_counts
    ir.stats["horizon_blocks_built"] = sky_count
