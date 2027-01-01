"""Procedural DistrictIR builder for:
  1. `guomao-cbd-core` district parcel (Guomao Overpass + China Zun + CCTV + CWTC Phase 3 + Yintai + Jianwai SOHO)
  2. Multi-tier `BeijingPanorama` layers (2nd–6th Ring HD landmarks, citywide arterial ring network,
     and deduplicated inner/outer OSM urban massing with automatic hole-punching for mounted high-detail parcels).
"""

from __future__ import annotations

import hashlib
import json
import math
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

import shapely as s
from shapely.geometry import shape

REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (REPO_ROOT / "tools", REPO_ROOT / "tools" / "beijing_guomao"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ir_model import DistrictIR, hex_to_rgb, triangulate_shapely_polygon  # noqa: E402
from graphic_textures import ensure_commercial_graphic_textures  # noqa: E402
import landmarks_hd  # noqa: E402
import outer_beijing_districts  # noqa: E402
import beijing_ring_landmarks  # noqa: E402
import beijing_fifth_ring_districts  # noqa: E402
import beijing_sixth_ring_districts  # noqa: E402
import integrate_colleague_a1_r46  # noqa: E402
from beijing_assets import foliage  # noqa: E402
from ue_scene_manager.registry import BOUNDARY_JSON, CUSTOM_PARCELS, OSM_SQLITE, PACKS_ROOT  # noqa: E402


def _paint_poly(batch: Any, geom: Any, z: float, mat: int, min_area: float = 1.0) -> None:
    for part in s.get_parts(geom):
        if part.geom_type == "Polygon" and part.area >= min_area:
            xy, faces, _ = triangulate_shapely_polygon(part)
            if len(faces):
                batch.mesh([(float(x), float(y), z) for x, y in xy], faces.tolist(), mat)
        elif part.geom_type in ("MultiPolygon", "GeometryCollection"):
            for sub in part.geoms:
                _paint_poly(batch, sub, z, mat, min_area=min_area)


def _num(tags: Dict[str, Any], key: str) -> float:
    v = tags.get(key)
    if v is None:
        return 0.0
    txt = str(v).strip().lower().replace("米", "").replace("m", "").strip()
    try:
        return float(txt)
    except ValueError:
        return 0.0


def build_guomao_cbd_core() -> Dict[str, Any]:
    """Build `guomao-cbd-core` parcel combining bespoke CBD landmarks + OSM avenues & overpass."""
    job_id = "guomao-cbd-core"
    bounds = CUSTOM_PARCELS[job_id]["bounds_xy_m"]
    dest = PACKS_ROOT / "districts" / job_id
    if (dest / "core" / "section.json").exists() and (dest / "context" / "section.json").exists():
        meta = json.loads((dest / "core" / "section.json").read_bytes())
        return {"job": job_id, "core_faces": meta.get("stats", {}).get("total_faces", 0), "cached": True}

    (dest / "core").mkdir(parents=True, exist_ok=True)
    (dest / "context").mkdir(parents=True, exist_ok=True)

    x0, y0, x1, y1 = bounds
    clip = s.box(x0, y0, x1, y1)
    ctx_clip = s.box(x0 - 450.0, y0 - 450.0, x1 + 450.0, y1 + 450.0).difference(clip)

    ir = DistrictIR(job_id)
    landmarks_hd.build_all_hd_landmarks(ir)
    def _as_poly(p: Any) -> s.Polygon:
        return p if isinstance(p, s.Polygon) else s.Polygon(p)

    excl = s.union_all([_as_poly(p).buffer(4.0) for p in ir.exclusion_polys if len(p) >= 3]) if ir.exclusion_polys else s.Polygon()

    m_ground = ir.mat("GM_ground", "#666a65", rough=0.88)
    m_road = ir.mat("GM_asphalt", "#4a4e54", kind="asphalt", rough=0.80)
    m_sidewalk = ir.mat("GM_sidewalk", "#9c9992", rough=0.78)
    m_bridge = ir.mat("GM_bridge_conc", "#979a9c", rough=0.76)
    m_line = ir.mat("GM_line_yellow", "#d5a230", rough=0.60)
    walls = [
        ir.mat("GM_wall_glass", "#506575", rough=0.28, metal=0.35),
        ir.mat("GM_wall_stone", "#bcb6ab", rough=0.58, metal=0.12),
        ir.mat("GM_wall_steel", "#6a737b", rough=0.36, metal=0.55),
    ]
    m_roof = ir.mat("GM_roof", "#72767a", rough=0.80)

    bg = ir.batch("gm_ground_and_roads")
    ba = ir.batch("gm_osm_infill")
    _paint_poly(bg, clip, -0.05, m_ground)

    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.geom, f.tags, f.osm
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (x0 - 460.0, x1 + 460.0, y0 - 460.0, y1 + 460.0),
        ).fetchall()

    surf_roads = []
    ctx_roads = []
    ctx_buildings = []
    for kind, sub, blob, ts, osm_id in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        tags = json.loads(ts)
        if kind == "road" and tags.get("tunnel") != "yes":
            hw = {"motorway": 13.0, "trunk": 12.0, "primary": 10.5, "secondary": 8.0, "tertiary": 6.5}.get(sub, 4.2)
            inter = g.intersection(clip)
            if not inter.is_empty:
                if tags.get("bridge") == "yes" or _num(tags, "layer") >= 1.0:
                    deck = inter.buffer(hw * 0.72, cap_style=2, join_style=2).intersection(clip)
                    for dp in s.get_parts(deck):
                        if dp.geom_type == "Polygon" and dp.area > 6.0:
                            bg.extrude_shapely(dp, 5.8, 7.0, m_bridge, top_mat=m_road)
                else:
                    surf_roads.append(inter.buffer(hw, cap_style=2, join_style=2))
            c_inter = g.intersection(ctx_clip)
            if not c_inter.is_empty and sub in ("motorway", "trunk", "primary", "secondary", "tertiary"):
                ctx_roads.append(c_inter.buffer(hw, cap_style=2))
        elif kind == "building":
            pt = g.representative_point()
            h = _num(tags, "height") or (_num(tags, "building:levels") * 3.5) or 28.0
            if clip.covers(pt):
                if not excl.is_empty and excl.intersects(g):
                    continue
                poly = g.intersection(clip).simplify(0.25)
                for part in s.get_parts(poly):
                    if part.geom_type == "Polygon" and part.area > 45.0:
                        ba.extrude_shapely(part, 0.0, min(h, 195.0), walls[int(osm_id[1:] or "0") % len(walls)], top_mat=m_roof)
            elif ctx_clip.covers(pt):
                ctx_buildings.append((g.intersection(ctx_clip).simplify(0.5), min(h, 180.0), osm_id))

    if surf_roads:
        road_u = s.union_all(surf_roads).intersection(clip)
        _paint_poly(bg, road_u.buffer(3.2).difference(road_u).intersection(clip), 0.10, m_sidewalk)
        _paint_poly(bg, road_u, 0.0, m_road)
        # Guomao cross axes center lines
        _paint_poly(bg, s.LineString([(0.0, y0), (0.0, y1)]).buffer(0.18), 0.015, m_line)
        _paint_poly(bg, s.LineString([(x0, 0.0), (x1, 0.0)]).buffer(0.18), 0.015, m_line)

    core_stats = ir.write_section(dest / "core")

    ctx_ir = DistrictIR(f"{job_id}_context")
    cw = [ctx_ir.mat(f"gm_ctx_{i}", c, rough=0.65) for i, c in enumerate(("#9aa2a8", "#b4afa5", "#7a8690"))]
    cr = ctx_ir.mat("gm_ctx_roof", "#6e7275", rough=0.82)
    crd = ctx_ir.mat("gm_ctx_road", "#4d5157", kind="asphalt", rough=0.84)
    cgr = ctx_ir.mat("gm_ctx_ground", "#646863", rough=0.90)
    cb = ctx_ir.batch("gm_ctx_batch")
    _paint_poly(cb, ctx_clip, -0.08, cgr)
    if ctx_roads:
        _paint_poly(cb, s.union_all(ctx_roads).intersection(ctx_clip), -0.02, crd)
    for poly, h, osm_id in ctx_buildings:
        for part in s.get_parts(poly):
            if part.geom_type == "Polygon" and part.area > 55.0:
                cb.extrude_shapely(part, 0.0, h, cw[int(osm_id[1:] or "0") % len(cw)], top_mat=cr)
    ctx_stats = ctx_ir.write_section(dest / "context")

    views = [
        {"id": "Main", "eye": [18.0, -420.0, 1.60], "target": [65.0, 320.0, 85.0], "hfov": 78.0},
        {"id": "Jianguo_West", "eye": [-520.0, -12.0, 1.60], "target": [260.0, 95.0, 75.0], "hfov": 76.0},
        {"id": "CBD_Aerial", "eye": [-880.0, -760.0, 265.0], "target": [180.0, 240.0, 110.0], "hfov": 76.0},
    ]
    (dest / "assignment.json").write_text(json.dumps({"id": job_id, "bounds_xy_m": bounds}, indent=2), encoding="utf-8")
    (dest / "views.json").write_text(json.dumps(views, indent=2), encoding="utf-8")
    print(f"[Guomao] Built {job_id}: core={core_stats['total_faces']:,} faces, ctx={ctx_stats['total_faces']:,} faces", flush=True)
    return {"job": job_id, "core_faces": core_stats["total_faces"], "context_faces": ctx_stats["total_faces"]}


def _calibrate_panorama_materials_for_ue5(ir: DistrictIR) -> None:
    """Ensure authored_pbr/emissive materials with #ffffff multipliers carry accurate UE 5.9 PBR base colors."""
    overrides = (
        ("黄琉璃", "#d89e26", 0.22, 0.10, None),
        ("蓝琉璃", "#1c478f", 0.22, 0.10, None),
        ("青灰筒瓦", "#52575e", 0.68, 0.04, None),
        ("灰筒瓦", "#52575e", 0.68, 0.04, None),
        ("横幅标语", "#a81e1a", 0.38, 0.0, None),
        ("气泡etfe", "#2a78c2", 0.16, 0.10, "curtain_glass"),
        ("飞天渐变彩带", "#d97834", 0.32, 0.38, None),
        ("金铜巨龙", "#c68236", 0.32, 0.62, None),
        ("绿底高速门架", "#16683b", 0.36, 0.08, None),
        ("G4501北京六环路", "#16683b", 0.36, 0.08, None),
        ("卢沟晓月汉白玉石碑", "#b8b2a6", 0.56, 0.0, None),
        ("3号航站楼门楣", "#1e3a5c", 0.24, 0.10, None),
        ("大运河博物馆门楣", "#2c3846", 0.24, 0.10, None),
        ("798", "#8b4737", 0.84, 0.02, None),
        ("包豪斯", "#8b4737", 0.84, 0.02, None),
        ("红砖厂房", "#8b4737", 0.84, 0.02, None),
        ("冷却塔", "#92969b", 0.78, 0.05, None),
    )
    for mat in ir.materials:
        nm = str(mat.get("name", ""))
        nml = nm.lower()
        applied = False
        for tok, hx, rgh, mtl, k_ov in overrides:
            if tok.lower() in nml:
                mat["color"] = [round(c, 4) for c in hex_to_rgb(hx)]
                mat["rough"] = rgh
                mat["metal"] = mtl
                if k_ov:
                    mat["kind"] = k_ov
                    mat["emit"] = 0.0
                applied = True
                break
        if applied:
            continue
        if "室内暖白漫射光" in nm:
            mat["color"] = [round(c, 4) for c in hex_to_rgb("#cca874")]
            mat["emit"] = 0.32
            continue
        # Prevent bright stone plazas / airport concrete aprons from blowing out to pure white under direct sun
        col = mat.get("color", [0.6, 0.6, 0.6])
        lum = 0.299 * col[0] + 0.587 * col[1] + 0.114 * col[2]
        if mat.get("emit", 0.0) <= 0.01 and any(k in nm for k in ("广场", "道面", "须弥座", "汉白玉", "条石")) and lum > 0.68:
            scale = 0.66 / lum
            mat["color"] = [round(c * scale, 4) for c in col]


def _bake_panorama_hero_streetscapes(ir: DistrictIR) -> None:
    """Bake world-space Chang'an Ave golden guardrails & 9-globe magnolia lamps, Qianmen palace lamps,
    and Ring 2-6 landmark botanical groves directly into Nanite MeshBuffers."""
    from random import Random
    import numpy as np

    rng = Random("BeijingPanorama-HeroGroves-2026")
    m_gold = ir.mat("全景长安街·鎏金莲花护栏", "#d6a638", kind="metal", rough=0.26, metal=0.84)
    m_marble = ir.mat("全景长安街·汉白玉灯座", "#c8c3b8", kind="granite_02", rough=0.50)
    m_pole = ir.mat("全景长安街·青灰灯杆", "#4a4e54", kind="metal", rough=0.42, metal=0.55)
    m_globe = ir.mat("全景长安街·玉兰华灯乳白灯球", "#fff3d6", kind="streetlamp", rough=0.20, emit=2.4)
    m_lantern = ir.mat("全景前门·古典红宫灯", "#d92b22", kind="lantern_glow", rough=0.25, emit=2.2)
    m_asphalt = ir.mat("全景长安街·黑色沥青迎宾路面", "#3c4046", kind="asphalt", rough=0.80)
    m_line_w = ir.mat("全景长安街·车道白标线", "#e6e8ea", kind="paint", rough=0.52)
    m_bark = ir.mat("全景树木·国槐深褐树皮", "#4b3e33", rough=0.88)
    m_twig = ir.mat("全景树木·细枝", "#56483c", rough=0.86)
    m_leaves = [
        ir.mat("全景树木·夏槐翠叶A", "#3d6334", rough=0.78),
        ir.mat("全景树木·夏槐翠叶B", "#4c743e", rough=0.78),
    ]
    m_ginkgo = [
        ir.mat("全景树木·副中心银杏金翠叶A", "#6c8638", rough=0.76),
        ir.mat("全景树木·副中心银杏金翠叶B", "#889a3c", rough=0.76),
    ]
    m_pines = [
        ir.mat("全景树木·古柏苍翠针叶A", "#27472a", rough=0.82),
        ir.mat("全景树木·古柏苍翠针叶B", "#315634", rough=0.82),
    ]

    ca = ir.batch("全景二环_长安街十车道迎宾断面与九球玉兰华灯_ChanganStreetscape")
    # Crisp Chang'an Ave carriageway & lane lines across Tiananmen & NCPA (-6480 .. -4720)
    ca_pts_n = [(-6480.0, -464.0), (-6228.0, -457.0), (-5570.0, -430.0), (-4720.0, -407.0)]
    ca_pts_s = [(-4720.0, -463.0), (-5570.0, -486.0), (-6228.0, -513.0), (-6480.0, -520.0)]
    _paint_poly(ca, s.Polygon(ca_pts_n + ca_pts_s), 0.02, m_asphalt)

    for gx in np.arange(-6440.0, -4760.0, 4.0):
        gy_c = float(np.interp(gx, [-6500.0, -6228.0, -5570.0, -4700.0], [-492.0, -485.0, -458.0, -435.0]))
        if math.hypot(gx - (-5654.0), gy_c - (-484.5)) < 4.5 or math.hypot(gx - (-6216.0), gy_c - (-624.0)) < 4.5:
            continue
        for lat_g in (0.0, -18.5, 18.5):
            gr = ca.child((float(gx), gy_c + lat_g, 0.02), 0.032)
            gr.box((0.0, 0.0, 0.55), (0.18, 0.22, 1.08), m_gold)
            gr.box((2.0, 0.0, 0.92), (3.82, 0.08, 0.08), m_gold)
            gr.box((2.0, 0.0, 0.24), (3.82, 0.08, 0.08), m_gold)
            for px_p in (-1.2, -0.4, 0.4, 1.2):
                gr.box((2.0 + px_p, 0.0, 0.58), (0.06, 0.06, 0.62), m_gold)
        for lane_off in (-12.4, -6.2, 6.2, 12.4):
            if int(abs(gx) // 4) % 3 != 0:
                ln = ca.child((float(gx), gy_c + lane_off, 0.035), 0.032)
                ln.box((1.5, 0.0, 0.0), (2.8, 0.16, 0.015), m_line_w)

    for lx_m in np.arange(-6380.0, -4780.0, 40.0):
        ly_c = float(np.interp(lx_m, [-6500.0, -6228.0, -5570.0, -4700.0], [-492.0, -485.0, -458.0, -435.0]))
        for sy_l in (-28.5, 28.5):
            if math.hypot(lx_m - (-5654.0), (ly_c + sy_l) - (-484.5)) < 6.0:
                continue
            ml = ca.child((float(lx_m), ly_c + sy_l, 0.05), 0.0)
            ml.box((0, 0, 0.65), (0.95, 0.95, 1.30), m_marble)
            ml.cylinder((0, 0, 1.30), (0, 0, 9.8), 0.20, m_pole, segments=8, r2=0.14)
            ml.cylinder((0, 0, 9.8), (0, 0, 11.3), 0.42, m_globe, segments=10)
            for tier_z, r_arm in ((8.2, 1.35), (9.4, 0.95)):
                for kb in range(4):
                    ang_b = 0.5 * math.pi * kb + (0.4 if tier_z > 9.0 else 0.0)
                    bx_g, by_g = math.cos(ang_b) * r_arm, math.sin(ang_b) * r_arm
                    ml.beam((0, 0, tier_z - 0.5), (bx_g, by_g, tier_z), 0.07, 0.07, m_gold)
                    ml.cylinder((bx_g, by_g, tier_z), (bx_g, by_g, tier_z + 0.70), 0.28, m_globe, segments=8)

    # Qianmen Central Axis Palace-Lantern Streetlamps (`CAM_R04`)
    for qy in np.arange(-1450.0, -1210.0, 26.0):
        ql = ca.child((-5492.0, float(qy), 0.0), 0.0)
        ql.cylinder((0, 0, 0.0), (0, 0, 8.5), 0.16, m_pole, segments=8, r2=0.11)
        ql.box((0, 0, 9.0), (0.92, 0.92, 1.30), m_lantern)

    # Botanical Groves at Temple of Heaven (`CAM_R05`), Summer Palace (`CAM_F03`), NCPA (`CAM_R03`), Shougang (`CAM_F01/F02`), Tongzhou (`CAM_C03`), Lugou (`CAM_C05`)
    grv = ir.batch("全景二至六环_古典园林松柏垂柳与副中心银杏林_PanoramaHeroTrees")

    # 1) Temple of Heaven ancient cypresses flanking Qiniandian altar (leaving central Danbi axis open!)
    for tx_c in (-4358.0, -4335.0, -4312.0, -4205.0, -4182.0, -4158.0):
        for ty_c in (-3235.0, -3202.0, -3168.0, -3132.0, -3095.0, -3058.0):
            sc_t = grv.child((tx_c + rng.uniform(-2.5, 2.5), ty_c + rng.uniform(-2.5, 2.5), 0.0), rng.uniform(0, math.tau))
            foliage.evergreen_cypress(sc_t, rng, m_bark, m_pines, height=rng.uniform(9.5, 13.5), radius=rng.uniform(2.3, 3.2))

    # 2) Summer Palace East Causeway trees (`CAM_F03`: eye at -15538.5, 9145.0 looking NW toward -16060, 9620)
    #    Place willow/sophora trees along causeway north & south of the camera sightline + pine canopy across Longevity Hill!
    for wy_sp in (9085.0, 9108.0, 9126.0, 9182.0, 9204.0, 9228.0):
        sc_w = grv.child((-15545.6, wy_sp, 0.35), rng.uniform(0, math.tau))
        foliage.summer_sophora(sc_w, rng, m_bark, m_twig, m_leaves, scale=rng.uniform(0.88, 1.12))
    for hx_l in np.arange(-16360.0, -15800.0, 42.0):
        if -16136.0 < hx_l < -16052.0:
            continue
        for hy_l in np.arange(9585.0, 9855.0, 42.0):
            u_el = math.hypot((hx_l - (-16095.0)) / 470.0, (hy_l - 9768.0) / 215.0)
            if u_el < 0.86:
                hz_l = max(0.2, 59.5 * (0.5 * (1.0 + math.cos(math.pi * u_el))) ** 1.15 - 0.8)
                sc_h = grv.child((float(hx_l), float(hy_l), hz_l), rng.uniform(0, math.tau))
                foliage.evergreen_cypress(sc_h, rng, m_bark, m_pines, height=rng.uniform(11.0, 16.0), radius=rng.uniform(2.8, 3.8))

    # 3) NCPA west/east boulevard trees (`CAM_R03`), Shougang trees (`CAM_F01/F02`), 798 (`CAM_F04`), Lugou (`CAM_C05`)
    for tx_s, ty_s, tz_s in (
        (-6148.0, -645.0, 0.1), (-6148.0, -685.0, 0.1), (-6288.0, -650.0, 0.1), (-6288.0, -695.0, 0.1),
        (-26486.0, 18.0, 0.14), (-26486.0, 52.0, 0.14), (-26486.0, 86.0, 0.14),
        (-26334.0, 1052.0, 0.14), (-26296.0, 1052.0, 0.14),
        (2832.0, 8074.0, 0.14), (2840.0, 8058.0, 0.14), (2752.0, 8048.0, 0.14),
        (-20155.0, -7045.0, 0.25), (-20155.0, -6935.0, 0.25),
    ):
        sc_s = grv.child((tx_s, ty_s, tz_s), rng.uniform(0, math.tau))
        foliage.summer_sophora(sc_s, rng, m_bark, m_twig, m_leaves, scale=1.05)

    # 4) Tongzhou BMC Green Heart ginkgo avenue flanking Water-Mirror Esplanade (`CAM_C03`)
    ang_w = math.radians(22.0)
    for ky_ax in (-145.0, -105.0, -65.0, -25.0, 15.0, 55.0, 95.0, 135.0, 175.0):
        for sx_ax in (-24.0, 24.0, -38.0, 38.0):
            tx_w = 21625.0 + sx_ax * math.cos(ang_w) - (45.0 + ky_ax) * math.sin(ang_w)
            ty_w = -3185.0 + sx_ax * math.sin(ang_w) + (45.0 + ky_ax) * math.cos(ang_w)
            if math.hypot(tx_w - 21518.0, ty_w - (-3382.0)) > 11.0:
                sc_g = grv.child((tx_w, ty_w, 0.42), rng.uniform(0, math.tau))
                foliage.summer_sophora(sc_g, rng, m_bark, m_twig, m_ginkgo, scale=1.14)

    # 5) Deep-Polish Foreground Roadways, Guardrails, Waters & Boulevards for All Street-Level Panorama Cameras
    m_guard_w = ir.mat("全景街道·京式白护栏", "#e4e7eb", kind="metal", rough=0.36, metal=0.35)
    m_hedge = ir.mat("全景街道·修剪冬青绿篱", "#2f4f2f", rough=0.84)
    m_water_lake = ir.mat("全景水景·群明湖秀池镜面水", "#233d4d", rough=0.10, metal=0.18)
    m_red_wall = ir.mat("全景天坛·朱红坛墙", "#8f2d26", rough=0.72)
    m_steel_rail = ir.mat("全景高架·银灰防撞钢护栏", "#adb4bc", kind="metal", rough=0.34, metal=0.68)
    fg = ir.batch("全景二至六环_十八机位前景道路护栏水系精修_PanoramaHeroForegrounds")

    # (a) CAM_R04 Qianmen East St (`eye=(-5402, -1326, 1.68)` looking West `hdg=270.8`)
    _paint_poly(fg, s.box(-5516.0, -1343.5, -5340.0, -1309.5), 0.14, m_asphalt)
    for qx in np.arange(-5508.0, -5350.0, 4.0):
        # Golden central guardrail just south of westbound camera lane (`Y = -1328.4`)
        g4 = fg.child((float(qx), -1328.4, 0.14), 0.0)
        g4.box((0.0, 0.0, 0.55), (0.18, 0.20, 1.06), m_gold)
        g4.box((2.0, 0.0, 0.90), (3.82, 0.08, 0.08), m_gold)
        g4.box((2.0, 0.0, 0.24), (3.82, 0.08, 0.08), m_gold)
        if int(abs(qx) // 4) % 3 != 0:
            for ly_q in (-1322.0, -1316.0, -1334.8, -1340.2):
                fg.child((float(qx), ly_q, 0.155), 0.0).box((1.5, 0.0, 0.0), (2.6, 0.15, 0.015), m_line_w)
    for qx_t in np.arange(-5500.0, -5385.0, 16.0):
        for qy_t in (-1307.2, -1345.8):
            sc_q = grv.child((float(qx_t), qy_t, 0.14), rng.uniform(0, math.tau))
            foliage.summer_sophora(sc_q, rng, m_bark, m_twig, m_leaves, scale=rng.uniform(0.95, 1.15))

    # (b) CAM_R05 Temple of Heaven Danbi Bridge (`eye=(-4254.5, -3256, 3.92)` looking North)
    _paint_poly(fg, s.box(-4258.5, -3272.0, -4252.5, -3170.0), 3.66, m_marble)
    for dy_b in np.arange(-3268.0, -3172.0, 3.2):
        for dx_b in (-4269.5, -4241.5):
            bl = fg.child((dx_b, float(dy_b), 3.55), 0.0)
            bl.box((0.0, 0.0, 0.65), (0.32, 0.32, 1.30), m_marble)
            bl.box((0.0, 1.6, 0.48), (0.16, 2.95, 0.72), m_marble)
    for dx_w in (-4306.0, -4205.0):
        fg.child((dx_w, -3208.0, 0.0), 0.0).box((0.0, 0.0, 2.2), (1.1, 135.0, 4.4), m_red_wall)
    for ty_near in np.arange(-3260.0, -3175.0, 15.0):
        for tx_near in (-4292.0, -4278.0, -4233.0, -4219.0):
            sc_c = grv.child((tx_near + rng.uniform(-1.8, 1.8), float(ty_near), 0.0), rng.uniform(0, math.tau))
            foliage.evergreen_cypress(sc_c, rng, m_bark, m_pines, height=rng.uniform(10.5, 14.0), radius=rng.uniform(2.5, 3.3))

    # (c) CAM_M01 Sanlitun Rd at Taikoo Li (`eye=(-728.0, 2414.5, 1.68)` looking NE `hdg=39.6`)
    _paint_poly(fg, s.box(-739.5, 2370.0, -714.5, 2565.0), 0.12, m_asphalt)
    for sy_t in np.arange(2380.0, 2555.0, 4.0):
        if math.hypot(-721.0 - (-728.0), sy_t - 2414.5) > 3.5:
            g_sl = fg.child((-720.2, float(sy_t), 0.12), 0.5 * math.pi)
            g_sl.box((0.0, 0.0, 0.48), (0.12, 0.12, 0.96), m_guard_w)
            g_sl.box((2.0, 0.0, 0.80), (3.85, 0.06, 0.06), m_guard_w)
            g_sl.box((2.0, 0.0, 0.20), (3.85, 0.06, 0.06), m_guard_w)
        if int(abs(sy_t) // 4) % 3 != 0:
            fg.child((-726.8, float(sy_t), 0.135), 0.5 * math.pi).box((1.5, 0.0, 0.0), (2.5, 0.14, 0.015), m_line_w)
    for sy_tr in (2424.0, 2438.0, 2486.0, 2504.0, 2522.0):
        sc_sl = grv.child((-712.8, sy_tr, 0.14), rng.uniform(0, math.tau))
        foliage.summer_sophora(sc_sl, rng, m_bark, m_twig, m_leaves, scale=0.92)

    # (d) CAM_R06 West 3rd Ring Middle Rd at Central TV Tower (`eye=(-12838.5, 536.0, 1.72)` looking NW `hdg=312.3`)
    _paint_poly(fg, s.box(-12875.0, 480.0, -12824.0, 760.0), 0.14, m_asphalt)
    for wy_r in np.arange(490.0, 750.0, 4.0):
        fg.child((-12854.0, float(wy_r), 0.14), 0.5 * math.pi).box((2.0, 0.0, 0.45), (3.9, 0.45, 0.90), m_steel_rail)
        fg.child((-12866.5, float(wy_r), 0.14), 0.5 * math.pi).box((2.0, 0.0, 0.52), (3.9, 1.40, 1.04), m_hedge)
        if int(abs(wy_r) // 4) % 3 != 0:
            for lx_r in (-12834.0, -12841.5, -12848.5, -12860.0):
                fg.child((lx_r, float(wy_r), 0.155), 0.5 * math.pi).box((1.5, 0.0, 0.0), (2.6, 0.15, 0.015), m_line_w)
    for wy_tr in np.arange(546.0, 720.0, 18.0):
        sc_tv = grv.child((-12866.5, float(wy_tr), 0.14), rng.uniform(0, math.tau))
        foliage.summer_sophora(sc_tv, rng, m_bark, m_twig, m_leaves, scale=1.08)

    # (e) CAM_R07 Beichen East Rd at Bird's Nest (`eye=(-5948.0, 8868.0, 2.15)` looking ENE `hdg=67.7`)
    _paint_poly(fg, s.box(-5964.0, 8810.0, -5914.0, 9040.0), 0.14, m_asphalt)
    for oy_r in np.arange(8820.0, 9030.0, 4.0):
        if math.hypot(-5938.0 - (-5948.0), oy_r - 8868.0) > 3.5:
            go = fg.child((-5938.0, float(oy_r), 0.14), 0.5 * math.pi)
            go.box((0.0, 0.0, 0.52), (0.14, 0.14, 1.04), m_guard_w)
            go.box((2.0, 0.0, 0.85), (3.85, 0.07, 0.07), m_guard_w)
            go.box((2.0, 0.0, 0.22), (3.85, 0.07, 0.07), m_guard_w)
            fg.child((-5912.5, float(oy_r), 0.14), 0.5 * math.pi).box((2.0, 0.0, 0.45), (3.9, 1.5, 0.90), m_hedge)
        if int(abs(oy_r) // 4) % 3 != 0:
            for lx_o in (-5944.0, -5931.0, -5923.0):
                fg.child((lx_o, float(oy_r), 0.155), 0.5 * math.pi).box((1.5, 0.0, 0.0), (2.6, 0.15, 0.015), m_line_w)
    for oy_tr in (8848.0, 8864.0, 8922.0, 8944.0, 8968.0):
        sc_ol = grv.child((-5910.0, oy_tr, 0.14), rng.uniform(0, math.tau))
        foliage.summer_sophora(sc_ol, rng, m_bark, m_twig, m_leaves, scale=0.98)

    # (f) CAM_R08 Futong East St / Wangjing St at Wangjing SOHO (`eye=(1762.0, 9248.0, 1.72)` looking NW `hdg=308.9`)
    _paint_poly(fg, s.box(1640.0, 9210.0, 1810.0, 9345.0), 0.12, m_asphalt)
    for wx_s in np.arange(1655.0, 1795.0, 3.2):
        # Crosswalk zebra stripes across the intersection
        fg.child((float(wx_s), 9276.0, 0.138), 0.0).box((0.0, 0.0, 0.0), (1.4, 4.2, 0.015), m_line_w)
    for wy_s in np.arange(9220.0, 9270.0, 4.0):
        gw = fg.child((1752.0, float(wy_s), 0.12), 0.5 * math.pi)
        gw.box((0.0, 0.0, 0.50), (0.14, 0.14, 1.0), m_guard_w)
        gw.box((2.0, 0.0, 0.82), (3.85, 0.07, 0.07), m_guard_w)
    for h_pt in ((1705.0, 9302.0), (1685.0, 9318.0), (1725.0, 9292.0)):
        fg.child((h_pt[0], h_pt[1], 0.14), -0.65).box((0.0, 0.0, 0.48), (18.0, 1.6, 0.96), m_hedge)
        sc_ws = grv.child((h_pt[0], h_pt[1] + 2.5, 0.14), rng.uniform(0, math.tau))
        foliage.summer_sophora(sc_ws, rng, m_bark, m_twig, m_leaves, scale=0.92)

    # (g) CAM_F01 Shougang Qunming Lake & CAM_F02 Shougang Xiuchi Lake reflective water foregrounds
    _paint_poly(fg, s.box(-26635.0, -18.0, -26520.0, 115.0), 0.16, m_water_lake)
    for sy_qm in np.arange(-16.0, 110.0, 3.5):
        fg.child((-26519.5, float(sy_qm), 0.16), 0.5 * math.pi).box((1.7, 0.0, 0.55), (3.3, 0.22, 1.10), m_marble)
    _paint_poly(fg, s.box(-26345.0, 992.0, -26225.0, 1066.0), 0.16, m_water_lake)
    for sx_xc in np.arange(-26340.0, -26230.0, 3.5):
        fg.child((float(sx_xc), 1066.4, 0.16), 0.0).box((1.7, 0.0, 0.52), (3.3, 0.18, 1.04), m_steel_rail)

    # (h) CAM_F04 798 Bauhaus Gallery Lane (`eye=(2795.0, 8034.0, 1.72)` looking North)
    _paint_poly(fg, s.box(2785.5, 8018.0, 2804.5, 8076.0), 0.15, m_asphalt)

    # (i) CAM_C03 Tongzhou Sub-Center Boulevard & Green Belt (`eye=(21518.0, -3382.0, 2.35)` looking NE `hdg=39.2`)
    ang_tz = math.radians(50.8)
    tz_road = s.LineString([(21490.0, -3416.0), (21710.0, -3146.0)]).buffer(11.5, cap_style=2)
    _paint_poly(fg, tz_road, 0.44, m_asphalt)
    for d_tz in range(12, 220, 10):
        px_t = 21505.0 + d_tz * math.sin(math.radians(39.2))
        py_t = -3398.0 + d_tz * math.cos(math.radians(39.2))
        fg.child((px_t, py_t, 0.46), math.radians(50.8)).box((0.0, 0.0, 0.0), (4.5, 0.16, 0.015), m_line_w)

    # (j) CAM_C04 Capital Airport T3 Elevated Departure Viaduct (`eye=(13342.0, 16092.0, 11.8)` looking NW `hdg=314.5`)
    t3_pts = [(13376.0, 16058.0), (13342.0, 16092.0), (13255.0, 16178.0), (13165.0, 16268.0)]
    t3_deck = s.LineString(t3_pts).buffer(13.5, cap_style=2)
    fg.extrude_shapely(t3_deck, 9.20, 10.12, m_marble, top_mat=m_asphalt)
    ang_t3 = math.atan2(16268.0 - 16058.0, 13165.0 - 13376.0)
    nx_t3, ny_t3 = -math.sin(ang_t3), math.cos(ang_t3)
    for s_d in range(0, 285, 6):
        cx_t3 = 13372.0 + s_d * math.cos(ang_t3)
        cy_t3 = 16062.0 + s_d * math.sin(ang_t3)
        for edge_off in (-13.0, 13.0):
            fg.child((cx_t3 + nx_t3 * edge_off, cy_t3 + ny_t3 * edge_off, 10.12), ang_t3).box(
                (0.0, 0.0, 0.55), (5.8, 0.28, 1.10), m_steel_rail
            )
        if (s_d // 6) % 2 == 0:
            for lo_t3 in (-4.3, 4.3):
                fg.child((cx_t3 + nx_t3 * lo_t3, cy_t3 + ny_t3 * lo_t3, 10.14), ang_t3).box(
                    (0.0, 0.0, 0.0), (3.4, 0.16, 0.015), m_line_w
                )
        if s_d % 30 == 12:
            for edge_off in (-12.6, 12.6):
                lp = fg.child((cx_t3 + nx_t3 * edge_off, cy_t3 + ny_t3 * edge_off, 10.12), ang_t3)
                lp.cylinder((0, 0, 0), (0, 0, 8.2), 0.14, m_pole, segments=6, r2=0.09)
                lp.box((0, -0.9 if edge_off > 0 else 0.9, 8.3), (0.4, 1.8, 0.18), m_globe)

    # (k) CAM_C05 Lugou Bridge West Approach Embankment Trees & Stone Lion Balusters (`eye=(-20458.0, -7018.8, 6.45)` looking East `hdg=84.1`)
    lg_app = s.LineString([(-20476.0, -7020.5), (-20382.0, -7010.8)]).buffer(11.0, cap_style=2)
    _paint_poly(fg, lg_app, 4.82, m_asphalt)
    ang_lg = math.atan2(-6980.5 - (-7018.8), -20085.0 - (-20458.0))
    nx_lg, ny_lg = -math.sin(ang_lg), math.cos(ang_lg)
    for d_lg in range(22, 290, 4):
        bx_l = -20458.0 + d_lg * math.cos(ang_lg)
        by_l = -7018.8 + d_lg * math.sin(ang_lg)
        for side_l in (-9.6, 9.6):
            bl_l = fg.child((bx_l + nx_lg * side_l, by_l + ny_lg * side_l, 4.85), ang_lg)
            bl_l.box((0.0, 0.0, 0.65), (0.34, 0.34, 1.30), m_marble)
            bl_l.cylinder((0.0, 0.0, 1.30), (0.0, 0.0, 1.62), 0.20, m_marble, segments=6)
            bl_l.box((2.0, 0.0, 0.52), (3.65, 0.16, 0.86), m_marble)
    for d_tr in (16.0, 30.0, 44.0):
        bx_t = -20458.0 + d_tr * math.cos(ang_lg)
        by_t = -7018.8 + d_tr * math.sin(ang_lg)
        for side_t in (-13.5, 13.5):
            sc_lg = grv.child((bx_t + nx_lg * side_t, by_t + ny_lg * side_t, 3.8), rng.uniform(0, math.tau))
            foliage.summer_sophora(sc_lg, rng, m_bark, m_twig, m_leaves, scale=1.12)


def _dedup_and_clean_landmark_buffers(ir: DistrictIR, exclude_bounds_list: Sequence[Sequence[float]]) -> None:
    """Drop uninstanced prototype buffers (`proto_id != None`) and any landmark buffer whose XY centroid
    falls inside a mounted high-detail Master District (`exclude_bounds_list`) so zero buildings double-spawn."""
    excl_boxes = [s.box(float(b[0]) + 15.0, float(b[1]) + 15.0, float(b[2]) - 15.0, float(b[3]) - 15.0) for b in exclude_bounds_list]
    excl_u = s.union_all(excl_boxes) if excl_boxes else s.Polygon()
    kept = []
    for buf in ir.buffers:
        if getattr(buf, "proto_id", None) is not None:
            continue
        buf.flush_texts()
        if buf.num_faces == 0 or len(buf.verts) < 3:
            continue
        if not excl_u.is_empty:
            n_sample = min(120, len(buf.verts) // 3)
            step = max(1, (len(buf.verts) // 3) // max(1, n_sample))
            xs = [buf.verts[3 * i] for i in range(0, len(buf.verts) // 3, step)]
            ys = [buf.verts[3 * i + 1] for i in range(0, len(buf.verts) // 3, step)]
            cx = sum(xs) / len(xs)
            cy = sum(ys) / len(ys)
            if excl_u.covers(s.Point(cx, cy)):
                continue
        kept.append(buf)
    ir.buffers = kept


def build_panorama_layers(exclude_bounds_list: Sequence[Sequence[float]] = ()) -> Dict[str, Any]:
    """Build multi-tier Beijing 2nd-6th Ring Panorama sections under outputs/ue_scene_packs/panorama/.

    Automatically carves out `exclude_bounds_list` (any mounted high-detail street parcels)
    plus landmark footprints so there is zero overlap/z-fighting!
    """
    pano_root = PACKS_ROOT / "panorama"
    pano_root.mkdir(parents=True, exist_ok=True)
    sig = hashlib.sha256(json.dumps(["v3_deep_polish", sorted(list(map(list, exclude_bounds_list)))]).encode()).hexdigest()[:10]
    summary: Dict[str, Any] = {"signature": sig, "layers": {}}

    # --- Layer 1: 2nd-6th Ring Beijing Iconic Landmarks + Hero Streetscapes + Yizhuang R46 ---
    lm_dir = pano_root / f"panorama-landmarks-{sig}"
    if not (lm_dir / "section.json").exists():
        gfx = ensure_commercial_graphic_textures()
        ir_lm = DistrictIR("panorama_landmarks")
        # Include CBD landmarks only if no mounted parcel already covers Guomao Bridge (0, 0)
        covers_cbd = any(float(b[0]) <= 0.0 <= float(b[2]) and float(b[1]) <= 0.0 <= float(b[3]) for b in exclude_bounds_list)
        if not covers_cbd:
            landmarks_hd.build_all_hd_landmarks(ir_lm)
        outer_beijing_districts.build_outer_beijing_landmarks(ir_lm, gfx)
        beijing_ring_landmarks.build_beijing_ring_landmarks(ir_lm, gfx)
        beijing_fifth_ring_districts.build_beijing_fifth_ring_landmarks(ir_lm, gfx)
        integrate_colleague_r46_ok = True
        try:
            integrate_colleague_a1_r46.build_colleague_r46_landmarks(ir_lm)
            integrate_colleague_a1_r46.build_colleague_r46_streets_and_assets(ir_lm)
        except Exception as exc_r46:
            integrate_colleague_r46_ok = False
            print(f"[Panorama] Warning: R46 integration skipped: {exc_r46}", flush=True)
        beijing_sixth_ring_districts.build_beijing_sixth_ring_landmarks(ir_lm, gfx)
        _bake_panorama_hero_streetscapes(ir_lm)
        # Ensure Galaxy SOHO & Sanlitun Taikoo Li courtyards punch clean holes in OSM inner fabric
        ir_lm.exclude_footprint([(-2665.0, 865.0), (-2390.0, 865.0), (-2390.0, 1110.0), (-2665.0, 1110.0)], pad_m=6.0)
        ir_lm.exclude_footprint([(-845.0, 2360.0), (-545.0, 2360.0), (-545.0, 2650.0), (-845.0, 2650.0)], pad_m=6.0)
        _dedup_and_clean_landmark_buffers(ir_lm, exclude_bounds_list)
        _calibrate_panorama_materials_for_ue5(ir_lm)
        lm_stats = ir_lm.write_section(lm_dir)
        excl_wkt = [(p if isinstance(p, s.Polygon) else s.Polygon(p)).wkt for p in ir_lm.exclusion_polys if (isinstance(p, s.Polygon) or len(p) >= 3)]
        (lm_dir / "exclusions.json").write_text(json.dumps(excl_wkt), encoding="utf-8")
        print(f"[Panorama] Built panorama-landmarks-{sig} (R46={integrate_colleague_r46_ok}): {lm_stats['total_faces']:,} faces", flush=True)
    else:
        lm_stats = json.loads((lm_dir / "section.json").read_bytes()).get("stats", {})
    summary["layers"]["panorama-landmarks"] = str(lm_dir)

    excl_polys = []
    if (lm_dir / "exclusions.json").exists():
        excl_polys.extend(s.from_wkt(w) for w in json.loads((lm_dir / "exclusions.json").read_bytes()))
    for b in exclude_bounds_list:
        excl_polys.append(s.box(float(b[0]) - 6.0, float(b[1]) - 6.0, float(b[2]) + 6.0, float(b[3]) + 6.0))
    excl_union = s.union_all(excl_polys) if excl_polys else s.Polygon()
    if not excl_union.is_empty:
        s.prepare(excl_union)

    # --- Layer 2: Beijing 2nd-6th Ring Arterial Road Network, Parks & Base ---
    art_dir = pano_root / "panorama-arterials"
    if not (art_dir / "section.json").exists():
        ir_art = DistrictIR("panorama_arterials")
        m_land = ir_art.mat("PANO_land", "#5e635c", rough=0.92)
        m_park = ir_art.mat("PANO_park", "#495b42", rough=0.88)
        m_water = ir_art.mat("PANO_water", "#2e4859", rough=0.18, metal=0.12)
        m_hwy = ir_art.mat("PANO_ring_hwy", "#464a50", kind="asphalt", rough=0.82)
        m_ave = ir_art.mat("PANO_avenue", "#53575d", kind="asphalt", rough=0.84)
        b_base = ir_art.batch("pano_base_and_arterials")

        # 56 km x 56 km Beijing metropolitan basin ground plane
        city_box = s.box(-28000.0, -24000.0, 24000.0, 28000.0)
        _paint_poly(b_base, city_box, -0.35, m_land, min_area=100.0)

        # Major parks & imperial/olympic green belts + lakes/moats
        parks = [
            s.box(-5450, 7500, -3400, 11800),   # Olympic Forest Park
            s.box(-17200, 8800, -14500, 11500), # Summer Palace & Kunming Lake surround
            s.box(-5300, -4200, -3800, -2900),  # Temple of Heaven Park
            s.box(-4480, 4320, -3820, 4980),    # Ditan Park
            s.box(1200, 2200, 3400, 5200),      # Chaoyang Park
        ]
        waters = [
            s.box(-5650, -800, -4750, 1100).difference(s.box(-5520, -680, -4880, 980)),  # Forbidden City Moat
            s.box(-6300, -500, -5800, 1800),    # Beihai / Zhongnanhai Lakes
            s.box(-16800, 8900, -15100, 10400), # Kunming Lake
            s.LineString([(-5000, -1350), (6500, -1450), (16500, -2200)]).buffer(38.0),  # Tonghui River / Grand Canal
        ]
        _paint_poly(b_base, s.union_all(parks), -0.22, m_park, min_area=100.0)
        _paint_poly(b_base, s.union_all(waters), -0.18, m_water, min_area=100.0)

        with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
            r_rows = con.execute(
                """
                SELECT f.subtype, f.geom
                FROM spatial sp JOIN features f USING(id)
                WHERE f.kind='road' AND f.subtype IN ('motorway','trunk','primary')
                  AND sp.x1 >= -26000 AND sp.x0 <= 22000 AND sp.y1 >= -22000 AND sp.y0 <= 26000
                """
            ).fetchall()
        hwys, aves = [], []
        for sub, blob in r_rows:
            g = s.from_wkb(blob).simplify(4.0)
            if g.is_empty or g.length < 35.0:
                continue
            if sub in ("motorway", "trunk"):
                hwys.append(g.buffer(16.0, cap_style=2, join_style=2))
            else:
                aves.append(g.buffer(11.0, cap_style=2, join_style=2))
        if aves:
            _paint_poly(b_base, s.union_all(aves, grid_size=1.0).intersection(city_box), -0.12, m_ave, min_area=50.0)
        if hwys:
            _paint_poly(b_base, s.union_all(hwys, grid_size=1.0).intersection(city_box), -0.09, m_hwy, min_area=50.0)

        art_stats = ir_art.write_section(art_dir)
        print(f"[Panorama] Built panorama-arterials: {art_stats['total_faces']:,} faces", flush=True)
    summary["layers"]["panorama-arterials"] = str(art_dir)

    # --- Layer 3 & 4: Deduplicated Inner (2nd-4th Ring) & Outer (4th-6th Ring) OSM Urban Massing ---
    inner_dir = pano_root / f"panorama-inner-fabric-{sig}"
    outer_dir = pano_root / f"panorama-outer-fabric-{sig}"
    if not (inner_dir / "section.json").exists() or not (outer_dir / "section.json").exists():
        ir_in = DistrictIR("panorama_inner_fabric")
        ir_out = DistrictIR("panorama_outer_fabric")
        in_walls = [ir_in.mat(f"PANO_in_w{i}", c, rough=0.76) for i, c in enumerate(("#b4ada3", "#9ea6ac", "#a8988b", "#828e98", "#c2baae"))]
        in_roof = ir_in.mat("PANO_in_roof", "#727578", rough=0.84)
        out_walls = [ir_out.mat(f"PANO_out_w{i}", c, rough=0.80) for i, c in enumerate(("#aca69d", "#959da3", "#b8b0a4", "#848c92"))]
        out_roof = ir_out.mat("PANO_out_roof", "#75787a", rough=0.86)

        b_in = ir_in.batch("inner_ring_buildings")
        b_out = ir_out.batch("outer_ring_buildings")

        with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
            b_rows = con.execute(
                """
                SELECT f.subtype, f.tags, f.geom, f.osm
                FROM spatial sp JOIN features f USING(id)
                WHERE f.kind='building'
                  AND sp.x1 >= -23000 AND sp.x0 <= 19000 AND sp.y1 >= -19000 AND sp.y0 <= 23000
                """
            ).fetchall()

        in_cnt = 0
        out_cnt = 0
        for sub, ts, blob, osm_id in b_rows:
            g = s.from_wkb(blob)
            pt = g.representative_point()
            if not excl_union.is_empty and excl_union.covers(pt):
                continue
            # Distance from Beijing center (-3000, 1500) roughly separating inner 2nd-4th ring vs 4th-6th ring
            dist = math.hypot(pt.x - (-2500.0), pt.y - 1800.0)
            area = g.area
            tags = json.loads(ts)
            h = _num(tags, "height") or (_num(tags, "building:levels") * 3.25)
            if h <= 1.0:
                h = 26.0 if sub in ("commercial", "office", "hotel", "apartments") else (18.0 if area > 450.0 else 11.0)
            h = min(h, 240.0)
            idx = int(osm_id[1:] or "0")

            if dist <= 10800.0:
                # Inner rings: keep major buildings & representative fabric for crisp skyline without micro-shed bloat
                if area < 155.0 and h < 18.0:
                    continue
                poly = g.simplify(1.4)
                for part in s.get_parts(poly):
                    if part.geom_type == "Polygon" and part.area >= 110.0:
                        b_in.extrude_shapely(part, 0.0, h, in_walls[idx % len(in_walls)], top_mat=in_roof)
                        in_cnt += 1
            else:
                # Outer 4th-6th rings: keep medium/large buildings & towers for horizon continuity
                if area < 340.0 and h < 24.0:
                    continue
                poly = g.simplify(2.8)
                for part in s.get_parts(poly):
                    if part.geom_type == "Polygon" and part.area >= 240.0:
                        b_out.extrude_shapely(part, 0.0, h, out_walls[idx % len(out_walls)], top_mat=out_roof)
                        out_cnt += 1

        in_stats = ir_in.write_section(inner_dir)
        out_stats = ir_out.write_section(outer_dir)
        print(
            f"[Panorama] Built fabric (sig={sig}): inner={in_cnt:,} bldgs ({in_stats['total_faces']:,} faces), "
            f"outer={out_cnt:,} bldgs ({out_stats['total_faces']:,} faces)",
            flush=True,
        )

    summary["layers"]["panorama-inner-fabric"] = str(inner_dir)
    summary["layers"]["panorama-outer-fabric"] = str(outer_dir)
    return summary


if __name__ == "__main__":
    build_guomao_cbd_core()
    build_panorama_layers(exclude_bounds_list=[CUSTOM_PARCELS["guomao-cbd-core"]["bounds_xy_m"]])
