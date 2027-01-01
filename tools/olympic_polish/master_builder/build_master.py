"""Master Assembler for Beijing Olympic Green & North Central Axis (`BeijingOlympic`, `rev_01_master`).

Compiles the unified `4.13 x 3.25 km` Olympic Green, Anli BRT & Datun/Beiyuan Line 5 DistrictIR Package
(`olympic-master`, `E in [-6980..-2850], N in [7900..11150]` + North 5th Ring Highway Corridor Strip
`E in [-7850..-4450], N in [12020..12480]`), plus `pinned_traffic.json` high-poly wheeled GLB fleet,
and syncs `outputs/ue_scene_packs/districts/olympic-master/` (with `core/section.json`, empty
`context/section.json`, `assignment.json`, and `views.json`) for zero-overlap co-loading alongside
`g6-beishatan` (`[-8000..-7000, 9000..10000]`) and `g6-east` (`[-8000..-7000, 10000..11000]`)!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import shutil
import sys
import time
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parents[3]
for _p in (REPO_ROOT / "tools" / "beijing_guomao", REPO_ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ir_model import DistrictIR  # noqa: E402
from olympic_polish.master_builder.avenues_and_transit import (  # noqa: E402
    build_all_urban_fabric_buildings,
    build_continuous_ground_roads_and_transit,
    build_hero_corridor_streetscapes,
    make_street_and_fabric_palette,
)
from olympic_polish.master_builder.bev_plan import (  # noqa: E402
    MASTER_BOUNDS,
    N5R_CORRIDOR_BOUNDS,
    OUT_ROOT,
    REV_DIR,
    REV_SUBDIR,
    compile_olympic_master_plan,
)
from olympic_polish.master_builder.landmarks_olympic import build_all_olympic_landmarks  # noqa: E402
from olympic_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402


def _verify_zero_g6_overlap_and_traffic(ir: Any, pinned_path: Path) -> Dict[str, Any]:
    # 1. Verify zero geometric overlap with co-loaded G6 tiles `[-8000..-7000, 9000..11000]`
    assert MASTER_BOUNDS[0] >= -6980.0 > -7000.0, f"MASTER_BOUNDS overlaps G6: {MASTER_BOUNDS}"
    assert N5R_CORRIDOR_BOUNDS[1] >= 12020.0 > 11000.0, f"N5R_CORRIDOR_BOUNDS overlaps G6: {N5R_CORRIDOR_BOUNDS}"
    g6_clash_verts = 0
    for buf in ir.buffers:
        v = buf.verts
        if v and isinstance(v[0], (tuple, list)):
            for vx, vy, _vz in v:
                if -8000.0 <= vx < -7000.0 and 9000.0 <= vy <= 11000.0:
                    g6_clash_verts += 1
        else:
            for k in range(0, len(v), 3):
                vx, vy = v[k], v[k + 1]
                if -8000.0 <= vx < -7000.0 and 9000.0 <= vy <= 11000.0:
                    g6_clash_verts += 1
    assert g6_clash_verts == 0, f"Found {g6_clash_verts} vertices inside co-loaded G6 bounds [-8000..-7000, 9000..11000]!"

    # 2. Verify pinned_traffic.json is a top-level LIST of 320..420 vehicles with >= 15.0m camera clearance
    vehicles = json.loads(pinned_path.read_text(encoding="utf-8"))
    assert isinstance(vehicles, list), "pinned_traffic.json must be a top-level JSON LIST!"
    assert 320 <= len(vehicles) <= 420, f"Vehicle count {len(vehicles)} outside [320, 420]!"
    allowed_models = {"family-sedan", "suv", "hatchback", "estate-car", "jing-taxi", "city-bus"}
    bad_models = {v["model"] for v in vehicles} - allowed_models
    assert not bad_models, f"Unexpected vehicle models: {bad_models}"

    cam_spec = json.loads((OUT_ROOT / "cameras.json").read_text(encoding="utf-8"))
    cam_eyes = [
        (float(v["eye"][0]), float(v["eye"][1]), float(v["eye"][2]))
        for p in cam_spec["parcels"]
        for v in p["views"]
    ]
    min_dist = float("inf")
    for veh in vehicles:
        vx, vy, vz = float(veh["enu"][0]), float(veh["enu"][1]), float(veh["enu"][2])
        for cx, cy, cz in cam_eyes:
            d = math.hypot(vx - cx, vy - cy) if cz < 60.0 else math.sqrt((vx - cx) ** 2 + (vy - cy) ** 2 + (vz - cz) ** 2)
            if d < min_dist:
                min_dist = d
    assert min_dist >= 15.0, f"Vehicle camera clearance {min_dist:.2f}m < 15.0m!"
    brt_buses = sum(1 for v in vehicles if v["model"] == "city-bus" and -4702.0 <= v["enu"][0] <= -4670.0 and 9900.0 <= v["enu"][1] <= 10650.0)
    assert brt_buses >= 10, f"Expected blue/silver BRT city-bus units in Anli Rd BRT lanes, got {brt_buses}"
    return {
        "g6_overlap_vertices": g6_clash_verts,
        "vehicle_count": len(vehicles),
        "anli_brt_buses": brt_buses,
        "min_camera_clearance_m": round(min_dist, 2),
    }


def build_olympic_master() -> Dict[str, Any]:
    t0 = time.monotonic()
    plan = compile_olympic_master_plan()
    buildings = plan["buildings"]
    roads = plan["roads"]
    clip_box = plan["clip_box"]

    ir = DistrictIR("olympic_master")

    t_lm0 = time.monotonic()
    lm_stats = build_all_olympic_landmarks(ir)
    t_lm = round(time.monotonic() - t_lm0, 2)

    t_st0 = time.monotonic()
    pal = make_street_and_fabric_palette(ir)
    build_continuous_ground_roads_and_transit(ir, pal, roads, buildings, clip_box)
    build_hero_corridor_streetscapes(ir, pal)
    bldg_stats = build_all_urban_fabric_buildings(ir, pal, buildings)
    t_st = round(time.monotonic() - t_st0, 2)

    pkg_name = "olympic-master"
    ver_pkg = REV_DIR / pkg_name
    if ver_pkg.exists():
        shutil.rmtree(ver_pkg)
    sec_stats = ir.write_section(ver_pkg / "core")

    # Emit clean empty `context/section.json` as required by the unified parcel contract
    ctx_ir = DistrictIR("olympic_master_context")
    ctx_ir.write_section(ver_pkg / "context")

    assign_meta = {
        "job": pkg_name,
        "place": "奥林匹克中心区与北中轴全域4.13x3.25km高精连片包 (国家体育场鸟巢/国家游泳中心水立方/盘古大观白石柱廊五连塔/玲珑塔与国家会议中心/安立路快速公交BRT与慧忠北里/大屯路东5-15号线换乘廊桥/北苑路5号线高架与阳光新干线/北五环仰山桥与林萃折顶声屏障)",
        "version": REV_SUBDIR,
        "bounds_xy_m": MASTER_BOUNDS,
        "n5r_corridor_bounds_xy_m": N5R_CORRIDOR_BOUNDS,
        "origin_enu_m": [-5500.0, 9500.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_OLY_01_facade", "eye": [-5772.45, 8683.648, 2.32], "target": [-5733.275, 8747.252, 9.013], "hfov": 84.9},
        {"id": "Pano_B04_SL_R", "eye": [-6174.168, 8990.389, 1.85], "target": [-6213.6, 9040.9, 13.9], "hfov": 91.6},
        {"id": "Pano_OLY_02_facade", "eye": [-6444.596, 8879.309, 2.32], "target": [-6507.1, 8893.1, 31.8], "hfov": 84.9},
        {"id": "Pano_OLY_01_axis", "eye": [-5946.862, 9565.409, 2.32], "target": [-5887.254, 9519.901, 1.364], "hfov": 84.9},
        {"id": "Pano_YYC_01_axis", "eye": [-4689.731, 10221.014, 2.32], "target": [-4689.96, 10286.0, 2.32], "hfov": 84.9},
        {"id": "Pano_YYC_02_axis", "eye": [-3918.739, 10103.132, 2.32], "target": [-3853.76, 10104.63, 2.32], "hfov": 84.9},
        {"id": "Pano_TYG_01_axis", "eye": [-3873.862, 9716.864, 2.32], "target": [-3879.2, 9781.6, 6.73], "hfov": 84.9},
        {"id": "Pano_N5R_01_barrier", "eye": [-7532.044, 12211.352, 2.32], "target": [-7520.5, 12275.3, 1.84], "hfov": 84.9},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    pinned_path = generate_pinned_traffic(REV_DIR)
    qa_checks = _verify_zero_g6_overlap_and_traffic(ir, pinned_path)

    (REV_DIR / "meta.json").write_text(
        json.dumps(
            {
                "id": REV_SUBDIR,
                "label": f"奥林匹克中心区与北中轴全域精修版 {REV_SUBDIR}",
                "bounds_xy_m": MASTER_BOUNDS,
                "n5r_corridor_bounds_xy_m": N5R_CORRIDOR_BOUNDS,
                "packages": [pkg_name, "g6-beishatan", "g6-east"],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    summary = {
        "version": REV_SUBDIR,
        "elapsed_s": round(time.monotonic() - t0, 2),
        "landmarks_s": t_lm,
        "streets_and_fabric_s": t_st,
        "plan_counts": plan["meta"]["counts"],
        "landmark_stats": lm_stats,
        "fabric_stats": bldg_stats,
        "section_stats": sec_stats,
        "qa_checks": qa_checks,
        "pinned_traffic_file": str(pinned_path),
    }
    print("[OLYMPIC MASTER BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_olympic_master()
