"""
Stage-1 Pure-Python Compiler for AutoSim2 Beijing Guomao CBD.

Runs completely independent of Blender/UE in ~10 seconds, compiling:
  - Section `landmarks`: 8 bespoke HD landmarks + exclusion footprints
  - Section `streets_and_bridges`: 2D Boolean avenues, curbed sidewalks, CBD Central Park,
    3-level Guomao Interchange Overpass, Beijing municipal signage & multi-level traffic/trees
  - Section `urban_and_skyline`: ~1,400 deduplicated OSM buildings + 360-deg horizon massing

Output: `outputs/beijing_guomao/compiled/{landmarks,streets_and_bridges,urban_and_skyline}/`
        + `outputs/beijing_guomao/compiled/compile_summary.json`
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from bridges_and_streets import (
    build_cbd_central_park,
    build_ground_and_avenues,
    build_guomao_overpass,
    build_municipal_and_streetlife,
    create_street_palette,
)
from ir_model import DistrictIR, OUT_ROOT
from landmarks_hd import build_all_hd_landmarks
from siteplan_osm import GuomaoSitePlan
from urban_osm import build_osm_urban_and_skyline


def compile_guomao_cbd() -> dict:
    t0 = time.monotonic()
    compiled_root = OUT_ROOT / "compiled"
    compiled_root.mkdir(parents=True, exist_ok=True)
    summary = {}

    # 1. HD Landmarks first (collects exclusion footprints & skipped OSM way IDs)
    ir_hd = DistrictIR("landmarks")
    build_all_hd_landmarks(ir_hd)
    summary["landmarks"] = ir_hd.write_section(compiled_root / "landmarks")
    print(f"[1/3] Landmarks compiled in {time.monotonic() - t0:.2f}s -> {summary['landmarks']}", flush=True)

    # 2. 2D Boolean Geospatial SitePlan (deduplicating OSM buildings against HD landmarks)
    sp = GuomaoSitePlan(exclusion_polys=ir_hd.exclusion_polys, skip_way_ids=ir_hd.skip_way_ids)
    print(f"      SitePlan ready: {len(sp.osm_buildings)} deduplicated OSM buildings", flush=True)

    # 3. Ground, CBD Central Park, 3-Level Guomao Overpass & Beijing Street Life
    t1 = time.monotonic()
    ir_st = DistrictIR("streets_and_bridges")
    m_st = create_street_palette(ir_st)
    build_ground_and_avenues(ir_st, sp, m_st)
    build_cbd_central_park(ir_st, sp, m_st)
    bridge_cars = build_guomao_overpass(ir_st, m_st)
    build_municipal_and_streetlife(ir_st, sp, m_st, bridge_cars)
    summary["streets_and_bridges"] = ir_st.write_section(compiled_root / "streets_and_bridges")
    st_short = {k: v for k, v in summary["streets_and_bridges"].items() if not isinstance(v, list)}
    print(f"[2/3] Streets & Bridges compiled in {time.monotonic() - t1:.2f}s -> {st_short}", flush=True)

    # 4. OSM Urban Fabric & Horizon Skyline
    t2 = time.monotonic()
    ir_ub = DistrictIR("urban_and_skyline")
    build_osm_urban_and_skyline(ir_ub, sp)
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
