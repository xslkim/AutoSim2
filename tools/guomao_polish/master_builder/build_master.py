"""Master Assembler for Full Greater Guomao & East Chaoyang (`BeijingGuomao`, `rev_03_polish`).

Compiles all 3 custom DistrictIR Master Packages strictly within allowed paths:
  1. `guomao-cbd-master` (`[-1650.0, -1850.0, 2350.0, 1650.0]`)
  2. `joy-pilot-master`  (`[4100.0, 750.0, 5550.0, 2050.0]`)
  3. `jinchan-master`    (`[2750.0, -5850.0, 3950.0, -3550.0]`)
plus `outputs/guomao_polish/rev_03_polish/pinned_traffic.json` and
`outputs/guomao_polish/rev_03_polish/bev_master_plan.png`, and syncs all 3 packages
into `outputs/ue_scene_packs/districts/` for UE 5.9 co-loading alongside `guangqu` & `gaobeidian`.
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
from guomao_polish.master_builder.bev_plan import (  # noqa: E402
    MASTER_BOUNDS,
    REV_DIR,
    REV_SUBDIR,
    compile_guomao_master_plan,
)
from guomao_polish.master_builder.bridges_and_streetscapes import (  # noqa: E402
    build_all_urban_fabric_buildings,
    build_bridges_retaining_walls_and_footbridges,
    build_continuous_ground_roads_and_river,
    build_hero_corridor_streetscapes,
    make_street_and_fabric_palette,
)
from guomao_polish.master_builder.east_chaoyang_masters import (  # noqa: E402
    JINCHAN_MASTER_BOUNDS,
    JOY_MASTER_BOUNDS,
    build_jinchan_master,
    build_joy_pilot_master,
)
from guomao_polish.master_builder.landmarks_guomao import build_all_guomao_landmarks  # noqa: E402
from guomao_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402


def build_guomao_master() -> Dict[str, Any]:
    t0 = time.monotonic()
    REV_DIR.mkdir(parents=True, exist_ok=True)
    plan = compile_guomao_master_plan(REV_DIR)
    buildings = plan["buildings"]
    roads = plan["roads"]
    hero_buildings = [b for b in buildings if b["tier"] == "hero"]

    ir = DistrictIR("guomao_cbd_master")

    t_lm0 = time.monotonic()
    lm_stats = build_all_guomao_landmarks(ir, None, hero_buildings)
    t_lm = round(time.monotonic() - t_lm0, 2)

    t_st0 = time.monotonic()
    pal = make_street_and_fabric_palette(ir)
    build_continuous_ground_roads_and_river(ir, pal, roads, buildings)
    build_bridges_retaining_walls_and_footbridges(ir, pal)
    build_hero_corridor_streetscapes(ir, pal)
    bldg_stats = build_all_urban_fabric_buildings(ir, pal, buildings)
    t_st = round(time.monotonic() - t_st0, 2)

    pkg_name = "guomao-cbd-master"
    ver_pkg = REV_DIR / pkg_name
    if (ver_pkg / "core").exists():
        shutil.rmtree(ver_pkg / "core")
    sec_stats = ir.write_section(ver_pkg / "core")

    assign_meta = {
        "job": pkg_name,
        "place": "大国贸全域4.0x3.5km高精连片包 (中国尊1号/2号门裙摆/国贸桥三层立交/爱马仕E1口/央视/银泰镂空石塔/建外SOHO19塔/世贸天阶空间桁架天幕与欧式拱窗/万达香槟石竖肋/华贸SKP玫瑰古铜与三塔/WFC京广/通惠河汉白玉栏杆拱桥垂柳)",
        "version": REV_SUBDIR,
        "bounds_xy_m": MASTER_BOUNDS,
        "origin_enu_m": [200.0, 0.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_GM_05_F", "eye": [262.62, 185.43, 2.32], "target": [306.1, 137.1, 18.6], "hfov": 91.6},
        {"id": "Ref_SV09_ThePlace_SkyScreen", "eye": [-986.0, 514.2, 1.8], "target": [-910.0, 516.5, 9.6], "hfov": 86.0},
        {"id": "Ref_SV21_Beijing_SKP", "eye": [1274.5, -338.0, 1.75], "target": [1348.0, -295.0, 16.5], "hfov": 84.0},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    t_ec0 = time.monotonic()
    joy_stats = build_joy_pilot_master()
    jinchan_stats = build_jinchan_master()
    t_ec = round(time.monotonic() - t_ec0, 2)

    pinned_path = generate_pinned_traffic(REV_DIR)
    (REV_DIR / "meta.json").write_text(
        json.dumps(
            {
                "id": REV_SUBDIR,
                "label": f"大国贸与东朝阳全域深度精修版 {REV_SUBDIR}",
                "bounds_xy_m": MASTER_BOUNDS,
                "joy_pilot_master_bounds_xy_m": JOY_MASTER_BOUNDS,
                "jinchan_master_bounds_xy_m": JINCHAN_MASTER_BOUNDS,
                "packages": [pkg_name, "joy-pilot-master", "jinchan-master", "guangqu", "gaobeidian"],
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
        "east_chaoyang_masters_s": t_ec,
        "plan_counts": plan["meta"]["counts"],
        "landmark_stats": lm_stats,
        "fabric_stats": bldg_stats,
        "guomao_cbd_master_stats": sec_stats,
        "joy_pilot_master_stats": joy_stats,
        "jinchan_master_stats": jinchan_stats,
        "pinned_traffic_file": str(pinned_path),
        "bev_master_plan_png": str(REV_DIR / "bev_master_plan.png"),
    }
    (REV_DIR / "build_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[GUOMAO REV_03 MASTER BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_guomao_master()
