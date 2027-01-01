"""Master Assembler for Full 8-District Greater Wangjing (`rev_04_polish`, `4.3 x 4.5 km`).

Compiles ONE unified `4.3 x 4.5 km` Greater Wangjing BEV Master Plan (`E in [-500..3800], N in [6900..11400]`)
into two seamless co-loaded DistrictIR packages meeting flush at `N = 8850.0 m`:
  1. `wangjing-north-core` (`NORTH_BOUNDS = [-500, 8850, 3800, 11400]`):
     - `wj-soho`, `wj-greenland`, `wj` (Xiyuan-4 & Koreatown), `wj-huacai`
     - All Tier-1 True-Scale Hero Landmarks with daytime multi-tone interior blinds (`landmarks_wangjing.py`),
       including Blender-sculpted `rabbit_mascot.npz`, smooth rounded POSCO piers, Greenland faceted glass portal
       & dark-green weathered hoarding, Huacai flush charcoal hotel facade & curved 4F commercial drums!
     - Continuous 3.2+ km roads, parks, Beixiaohe River, articulated Poly Central Park towers, and
       fenestrated Tier-2/Tier-3 urban fabric (`fabric_and_roads.py`).
  2. `wangjing-south-hub` (`SOUTH_BOUNDS = [-500, 6900, 3800, 8850]`):
     - `syq-ikea` (True OSM `w996319871` IKEA megabox + true OSM Siyuan West Bridge + 4-carriageway North 4th Ring Rd),
       `jingmi` (Capital Airport Express curved twin box-girder viaduct & Jingmi Rd G101),
       `art798` (all 3 sectors: 706 North 1st St Bauhaus vaults, 798 Rd UCCA, Jiuxianqiao North Rd gate),
       `art751` (751 D·Park overhead steam pipes, 79 Gasometer, twin smokestacks, 751 Middle St pipe gallery),
       plus continuous GIS roads, elevated concrete interchange ramps, and fenestrated urban/industrial fabric (`south_hub.py`).
  3. `pinned_traffic.json`:
     - Exact high-poly wheeled GLB vehicles, transit buses & delivery couriers (`pinned_traffic_gen.py`).

Writes versioned DistrictIR output to:
  - `outputs/wangjing_polish/rev_03_master/{wangjing-north-core,wangjing-south-hub}/core/`
  - `outputs/ue_scene_packs/districts/{wangjing-north-core,wangjing-south-hub}/core/`
"""

from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict

import shapely as s

REPO_ROOT = Path(__file__).resolve().parents[3]
for _p in (REPO_ROOT / "tools" / "beijing_guomao", REPO_ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ir_model import DistrictIR  # noqa: E402
from wangjing_polish.master_builder.bev_plan import (  # noqa: E402
    FULL_BOUNDS,
    NORTH_BOUNDS,
    OUT_ROOT,
    REV_DIR,
    REV_SUBDIR,
    SOUTH_BOUNDS,
    compile_master_plan,
)
from wangjing_polish.master_builder.fabric_and_roads import (  # noqa: E402
    build_all_corridor_and_fabric_buildings,
    build_continuous_ground_and_roads,
    build_corridor_streetscapes,
    make_fabric_palette,
)
from wangjing_polish.master_builder.landmarks_wangjing import build_all_wangjing_heroes  # noqa: E402
from wangjing_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402
from wangjing_polish.master_builder.south_hub import build_wangjing_south_hub  # noqa: E402


def _write_and_sync_package(
    ir: DistrictIR,
    pkg_name: str,
    place_title: str,
    bounds_xy_m: list[float],
    views_summary: list[dict[str, Any]],
) -> Dict[str, Any]:
    ver_pkg = REV_DIR / pkg_name
    if (ver_pkg / "core").exists():
        shutil.rmtree(ver_pkg / "core")
    sec_stats = ir.write_section(ver_pkg / "core")

    assign_meta = {
        "job": pkg_name,
        "place": place_title,
        "version": REV_SUBDIR,
        "bounds_xy_m": bounds_xy_m,
        "origin_enu_m": [1200.0, 9500.0, 0.0],
    }
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)
    return sec_stats


def build_wangjing_master() -> Dict[str, Any]:
    t0 = time.monotonic()
    plan = compile_master_plan()
    buildings = plan["buildings"]
    roads = plan["roads"]

    # Partition buildings cleanly at N = 8850.0 m (zero double-building across the North/South seam!)
    y_split = float(NORTH_BOUNDS[1])
    north_buildings = [b for b in buildings if b["poly"].centroid.y >= y_split]
    south_buildings = [b for b in buildings if b["poly"].centroid.y < y_split]

    north_clip = s.box(NORTH_BOUNDS[0] - 90.0, y_split - 5.0, NORTH_BOUNDS[2] + 90.0, NORTH_BOUNDS[3] + 90.0)
    south_clip = s.box(SOUTH_BOUNDS[0] - 80.0, SOUTH_BOUNDS[1] - 80.0, SOUTH_BOUNDS[2] + 80.0, y_split + 5.0)
    north_roads = [r for r in roads if r["geom"].intersects(north_clip)]
    south_roads = [r for r in roads if r["geom"].intersects(south_clip)]

    # 1. Build `wangjing-north-core`
    t_n0 = time.monotonic()
    ir_north = DistrictIR("wangjing_north_core")
    north_heroes = [b for b in north_buildings if b["tier"] == "hero"]
    hero_stats = build_all_wangjing_heroes(ir_north, north_heroes)
    f_pal_n = make_fabric_palette(ir_north)
    build_continuous_ground_and_roads(ir_north, f_pal_n, north_roads, north_buildings)
    build_corridor_streetscapes(ir_north, f_pal_n)
    bldg_stats_n = build_all_corridor_and_fabric_buildings(ir_north, f_pal_n, north_buildings)
    ir_north.stats.update(
        district="wangjing-north-core",
        bounds_xy_m=NORTH_BOUNDS,
        **hero_stats,
        **bldg_stats_n,
    )
    north_views = [
        {"id": "WJ_SOHO_Street", "eye": [1788.0, 9372.6, 2.48], "target": [1728.3, 9378.3, 13.6], "hfov": 86.0},
        {"id": "WJ_Greenland_Corridor", "eye": [2051.3, 9715.3, 2.48], "target": [2107.1, 9737.3, 26.5], "hfov": 86.0},
        {"id": "WJ_Huacai_Facade", "eye": [401.1, 10961.9, 2.48], "target": [461.1, 10961.4, 21.1], "hfov": 86.0},
    ]
    north_sec = _write_and_sync_package(
        ir_north,
        "wangjing-north-core",
        "大望京北核心四区全域精修包 (望京SOHO / 绿地中心260m / 西园四区韩国城 / 华彩万象汇)",
        NORTH_BOUNDS,
        north_views,
    )
    t_north = round(time.monotonic() - t_n0, 2)

    # 2. Build `wangjing-south-hub`
    t_s0 = time.monotonic()
    ir_south = DistrictIR("wangjing_south_hub")
    f_pal_s = make_fabric_palette(ir_south)
    south_stats = build_wangjing_south_hub(ir_south, f_pal_s, south_buildings, south_roads)
    ir_south.stats.update(
        district="wangjing-south-hub",
        bounds_xy_m=SOUTH_BOUNDS,
        **south_stats,
    )
    south_views = [
        {"id": "SYQ_IKEA_Facade", "eye": [-56.8, 7120.2, 2.48], "target": [-1.7, 7143.6, 8.8], "hfov": 86.0},
        {"id": "Jingmi_Viaduct_Axis", "eye": [859.2, 7035.6, 2.48], "target": [898.1, 7081.7, 9.5], "hfov": 86.0},
        {"id": "Art798_Bauhaus_Axis", "eye": [2894.0, 8257.0, 2.48], "target": [2893.5, 8317.0, 6.2], "hfov": 86.0},
    ]
    south_sec = _write_and_sync_package(
        ir_south,
        "wangjing-south-hub",
        "大望京南东四区全域精修包 (四元桥宜家家居w996319871 / 京密路机场线高架 / 798艺术区 / 751蒸汽管道)",
        SOUTH_BOUNDS,
        south_views,
    )
    t_south = round(time.monotonic() - t_s0, 2)

    # 3. Generate Pinned High-Poly Wheeled GLB Traffic Fleet & Revision Metadata
    pinned_path = generate_pinned_traffic(REV_DIR)
    (REV_DIR / "meta.json").write_text(
        json.dumps(
            {
                "id": REV_SUBDIR,
                "label": f"大望京8区深度街景还原版 {REV_SUBDIR}",
                "bounds_xy_m": FULL_BOUNDS,
                "packages": ["wangjing-north-core", "wangjing-south-hub"],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    elapsed = round(time.monotonic() - t0, 2)
    summary = {
        "version": REV_SUBDIR,
        "elapsed_s": elapsed,
        "north_elapsed_s": t_north,
        "south_elapsed_s": t_south,
        "plan_counts": plan["meta"]["counts"],
        "north_core": north_sec,
        "south_hub": south_sec,
        "pinned_traffic_file": str(pinned_path),
    }
    print("[WANGJING 8-DISTRICT MASTER BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_wangjing_master()
