"""Master Assembler for Greater Shangdi — Qinghe HSR Tech Hub (`BeijingShangdi`, `rev_01_master`).

Compiles the unified `2.3 x 3.2 km` Shangdi Tech Park & Qinghe Rail Hub DistrictIR Package
(`shangdi-master`, `E in [-14200..-11900], N in [12900..16100]`, Guomao ENU meters), plus
`outputs/shangdi_polish/bev_master_plan.png` (`1920x1080`) and `pinned_traffic.json` high-poly
wheeled GLB vehicle fleet (`320-420` actors, `>= 15.0m` camera clearance), and syncs
`outputs/ue_scene_packs/districts/shangdi-master/` (with `core/section.json`, empty
`context/section.json`, `assignment.json`, and `views.json`) for `BeijingShangdi.uproject`!
"""

from __future__ import annotations

import json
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
from shangdi_polish.master_builder.bev_plan import (  # noqa: E402
    MASTER_BOUNDS,
    OUT_ROOT,
    REV_DIR,
    REV_SUBDIR,
    compile_shangdi_master_plan,
)
from shangdi_polish.master_builder.hub_and_streets import (  # noqa: E402
    build_all_urban_fabric_buildings,
    build_continuous_ground_roads_and_viaducts,
    build_hero_corridor_streetscapes,
    make_street_and_fabric_palette,
)
from shangdi_polish.master_builder.landmarks_shangdi import build_all_shangdi_landmarks  # noqa: E402
from shangdi_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402


def build_shangdi_master() -> Dict[str, Any]:
    t0 = time.monotonic()
    plan = compile_shangdi_master_plan()
    buildings = plan["buildings"]
    roads = plan["roads"]
    railways = plan["railways"]
    clip_box = plan["clip_box"]

    ir = DistrictIR("shangdi_master")

    t_lm0 = time.monotonic()
    lm_stats = build_all_shangdi_landmarks(ir)
    t_lm = round(time.monotonic() - t_lm0, 2)

    t_st0 = time.monotonic()
    pal = make_street_and_fabric_palette(ir)
    build_continuous_ground_roads_and_viaducts(ir, pal, roads, railways, buildings, clip_box)
    build_hero_corridor_streetscapes(ir, pal)
    bldg_stats = build_all_urban_fabric_buildings(ir, pal, buildings)
    t_st = round(time.monotonic() - t_st0, 2)

    pkg_name = "shangdi-master"
    ver_pkg = REV_DIR / pkg_name
    if ver_pkg.exists():
        shutil.rmtree(ver_pkg)
    sec_stats = ir.write_section(ver_pkg / "core")

    # Emit clean empty `context/section.json` as required by the unified parcel contract
    ctx_ir = DistrictIR("shangdi_master_context")
    ctx_ir.write_section(ver_pkg / "context")

    assign_meta = {
        "job": pkg_name,
        "place": "大上地—清河高铁科创枢纽全域2.3x3.2km统一高精连片包 (信息路实创大厦/上地五街高立二千/上地十街辉煌国际广场/清河高铁站飞翼金顶与西广场交通枢纽/13号线上地站黑框拱棚与G7京新高速白色独塔斜拉桥)",
        "version": REV_SUBDIR,
        "bounds_xy_m": MASTER_BOUNDS,
        "origin_enu_m": [-13500.0, 14500.0, 0.0],
    }

    views_summary = [
        {"id": "Pano_SD_01_facade", "eye": [-13027.067, 13937.475, 2.32], "target": [-13007.782, 13999.354, 7.228], "hfov": 63.5},
        {"id": "Pano_SD_03_facade", "eye": [-13136.066, 14343.513, 2.32], "target": [-13111.318, 14403.524, 4.256], "hfov": 63.5},
        {"id": "Pano_SD_02_facade", "eye": [-13807.593, 15611.409, 2.32], "target": [-13793.448, 15674.852, 7.454], "hfov": 63.5},
        {"id": "Pano_H06_QH_F", "eye": [-12764.939, 14207.502, 2.32], "target": [-12724.484, 14258.374, 2.32], "hfov": 91.6},
        {"id": "Pano_SD_04_axis", "eye": [-12202.590, 13426.124, 2.32], "target": [-12220.955, 13488.477, 2.399], "hfov": 63.5},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    pinned_path = generate_pinned_traffic(REV_DIR)
    vehicles_cnt = len(json.loads(pinned_path.read_text(encoding="utf-8")))

    (REV_DIR / "meta.json").write_text(
        json.dumps(
            {
                "id": REV_SUBDIR,
                "label": f"大上地—清河高铁枢纽五层全局精修 {REV_SUBDIR}",
                "bounds_xy_m": MASTER_BOUNDS,
                "packages": [pkg_name],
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
        "pinned_vehicles": vehicles_cnt,
        "bev_master_plan_png": str(OUT_ROOT / "bev_master_plan.png"),
        "pinned_traffic_file": str(pinned_path),
    }
    print("[SHANGDI MASTER BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_shangdi_master()
