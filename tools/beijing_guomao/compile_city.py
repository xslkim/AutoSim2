"""
Stage-1 Pure-Python Compiler for AutoSim2 Beijing Guomao CBD (v2.1 GTA Street-Level Realism).

Compiles:
  - Section `landmarks`: 8 bespoke HD landmarks + exclusion footprints
  - Section `streets_and_bridges`: 2D Boolean avenues, weathered road tar-cracks/patches/manholes,
    3D tactile blind paths, 3-level multi-rib Guomao Overpass with PVC downpipes & enforcement booth,
    5-order botanical Beijing street trees + cast-iron tree grates, 11 CC0 curved 3D cars + Beijing Taxi
    + `9路` Double-Decker EV Bus + 22-spoke shared bikes, and First-15m 3.2m-deep 3D illuminated
    storefronts, drop-off canopies, Guomao Subway Station pavilions & safe-distance pedestrians!
  - Section `urban_and_skyline`: ~1,400 deduplicated OSM buildings + 360-deg horizon massing
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from beijing_fifth_ring_districts import (
    build_beijing_fifth_ring_landmarks,
    build_beijing_fifth_ring_streetscapes,
)
from beijing_ring_landmarks import build_beijing_ring_landmarks, build_beijing_ring_streetscapes
from beijing_sixth_ring_districts import (
    build_beijing_sixth_ring_landmarks,
    build_beijing_sixth_ring_streetscapes,
)
from botanical_trees import register_botanical_trees_and_pits
from bridges_and_streets import (
    build_cbd_central_park,
    build_ground_and_avenues,
    build_guomao_overpass,
    build_municipal_and_streetlife,
    create_street_palette,
)
from expanded_districts import build_expanded_landmarks, build_expanded_streetscapes_and_river
from graphic_textures import ensure_commercial_graphic_textures
from integrate_colleague_a1_r46 import (
    build_colleague_r46_landmarks,
    build_colleague_r46_streets_and_assets,
)
from ir_model import DistrictIR, OUT_ROOT, REPO_ROOT
from landmarks_hd import build_all_hd_landmarks
from outer_beijing_districts import build_outer_beijing_landmarks, build_outer_beijing_streetscapes
from siteplan_osm import GuomaoSitePlan
from streetscape_hd import build_first_15m_streetscape
from urban_osm import build_osm_urban_and_skyline
from vehicles_cc0 import register_cc0_vehicle_fleet

CFG_PATH = REPO_ROOT / "configs" / "cities" / "beijing_chaoyang_guomao.yaml"


def compile_guomao_cbd() -> dict:
    t0 = time.monotonic()
    compiled_root = OUT_ROOT / "compiled"
    compiled_root.mkdir(parents=True, exist_ok=True)
    cfg = yaml.safe_load(CFG_PATH.read_text(encoding="utf-8"))
    cam_eyes_xy = [(float(c["eye_en_m"][0]), float(c["eye_en_m"][1])) for c in cfg.get("cameras", [])]
    for p in cfg.get("panoramas", []):
        cam_eyes_xy.append((float(p["eye_en_m"][0]), float(p["eye_en_m"][1])))

    gfx = ensure_commercial_graphic_textures()
    summary = {}

    # 1. HD Core + Expanded + Outer + Full Ring 2..6 Beijing Landmarks + Colleague R46 Yizhuang Integration (2,862 km²)
    ir_hd = DistrictIR("landmarks")
    build_all_hd_landmarks(ir_hd)
    build_expanded_landmarks(ir_hd, gfx)
    build_outer_beijing_landmarks(ir_hd, gfx)
    build_beijing_ring_landmarks(ir_hd, gfx)
    build_beijing_fifth_ring_landmarks(ir_hd, gfx)
    r46_hd_stats = build_colleague_r46_landmarks(ir_hd)
    build_beijing_sixth_ring_landmarks(ir_hd, gfx)
    summary["landmarks"] = {**ir_hd.write_section(compiled_root / "landmarks"), **r46_hd_stats}
    print(f"[1/3] Landmarks (2,862 km² Full 2nd-6th Ring + Colleague R46 Yizhuang) compiled in {time.monotonic() - t0:.2f}s -> {summary['landmarks']}", flush=True)

    # 2. 2D Boolean Geospatial SitePlan across 2,862 1km x 1km Beijing Tiles (Full 2nd + 3rd + 4th + 5th + 6th Rings)
    sp = GuomaoSitePlan(exclusion_polys=ir_hd.exclusion_polys, skip_way_ids=ir_hd.skip_way_ids)
    print(f"      SitePlan ready (2,862 km²): {len(sp.osm_buildings)} deduplicated OSM buildings", flush=True)

    # 3. Ground, Overpass, Botanical Trees, CC0 Vehicles, Storefronts, Colleague R46 Streetscape & 6th-Ring Corridors
    t1 = time.monotonic()
    ir_st = DistrictIR("streets_and_bridges")
    m_st = create_street_palette(ir_st)
    tree_groups = register_botanical_trees_and_pits(ir_st)
    veh_groups = register_cc0_vehicle_fleet(ir_st)
    cc0_props, storefront_clip_union, m_shop = build_first_15m_streetscape(ir_st, sp, veh_groups, cam_eyes_xy, gfx=gfx)

    r46_st_stats = build_colleague_r46_streets_and_assets(ir_st)
    build_ground_and_avenues(ir_st, sp, m_st)
    build_cbd_central_park(ir_st, sp, m_st)
    bridge_cars = build_guomao_overpass(ir_st, m_st, cc0_props)
    bridge_cars.extend(build_expanded_streetscapes_and_river(ir_st, sp, m_st, m_shop, tree_groups, veh_groups, cc0_props, cam_eyes_xy))
    bridge_cars.extend(build_outer_beijing_streetscapes(ir_st, sp, m_st, m_shop, tree_groups, veh_groups, cc0_props, gfx, cam_eyes_xy))
    bridge_cars.extend(build_beijing_ring_streetscapes(ir_st, sp, m_st, tree_groups, veh_groups, gfx, cam_eyes_xy))
    bridge_cars.extend(build_beijing_fifth_ring_streetscapes(ir_st, sp, m_st, tree_groups, veh_groups, gfx, cam_eyes_xy))
    bridge_cars.extend(build_beijing_sixth_ring_streetscapes(ir_st, sp, m_st, tree_groups, veh_groups, gfx, cam_eyes_xy))
    build_municipal_and_streetlife(ir_st, sp, m_st, bridge_cars, tree_groups, veh_groups, cc0_props, cam_eyes_xy)

    summary["streets_and_bridges"] = {**ir_st.write_section(compiled_root / "streets_and_bridges"), **r46_st_stats}
    st_short = {k: v for k, v in summary["streets_and_bridges"].items() if not isinstance(v, list)}
    print(f"[2/3] Streets, Botanical Trees, CC0 Cars & 3D Storefronts compiled in {time.monotonic() - t1:.2f}s -> {st_short}", flush=True)

    # 4. 1km x 1km Modular Tiled OSM Urban Fabric & 150 km² Horizon Skyline
    t2 = time.monotonic()
    ir_ub = DistrictIR("urban_and_skyline")
    build_osm_urban_and_skyline(ir_ub, sp, storefront_clip_union=storefront_clip_union, camera_eyes_xy=cam_eyes_xy)
    summary["urban_and_skyline"] = ir_ub.write_section(compiled_root / "urban_and_skyline")
    print(f"[3/3] Urban & Skyline compiled in {time.monotonic() - t2:.2f}s -> {summary['urban_and_skyline']}", flush=True)

    summary["total_elapsed_s"] = round(time.monotonic() - t0, 2)
    summary["grand_totals"] = {
        "unique_faces": sum(summary[k]["total_faces"] for k in ("landmarks", "streets_and_bridges", "urban_and_skyline")),
        "unique_verts": sum(summary[k]["total_verts"] for k in ("landmarks", "streets_and_bridges", "urban_and_skyline")),
        "instances": sum(summary[k]["num_instances"] for k in ("landmarks", "streets_and_bridges", "urban_and_skyline")),
    }
    (compiled_root / "compile_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[DONE] Total compile time: {summary['total_elapsed_s']}s | Totals: {summary['grand_totals']}", flush=True)
    return summary


if __name__ == "__main__":
    compile_guomao_cbd()
