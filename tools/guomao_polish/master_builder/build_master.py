"""Master Assembler for Full Greater Guomao (`BeijingGuomao`, `rev_01_master`).

Compiles the unified `4.0 x 3.5 km` Greater Guomao Master DistrictIR Package (`guomao-cbd-master`,
`E in [-1650..2350], N in [-1850..1650]`), plus `pinned_traffic.json` high-poly wheeled GLB fleet,
and syncs `outputs/ue_scene_packs/districts/guomao-cbd-master/` for co-loading alongside the
5 East Chaoyang sub-districts (`guangqu`, `joy-pilot`, `gaobeidian`, `jinchan`, `jinchan-north`)
in `ue/BeijingGuomao/BeijingGuomao.uproject`!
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

from graphic_textures import ensure_commercial_graphic_textures  # noqa: E402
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
from guomao_polish.master_builder.landmarks_guomao import build_all_guomao_landmarks  # noqa: E402
from guomao_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402


def build_guomao_master() -> Dict[str, Any]:
    t0 = time.monotonic()
    plan = compile_guomao_master_plan()
    buildings = plan["buildings"]
    roads = plan["roads"]
    hero_buildings = [b for b in buildings if b["tier"] == "hero"]

    gfx = ensure_commercial_graphic_textures()
    ir = DistrictIR("guomao_cbd_master")

    t_lm0 = time.monotonic()
    lm_stats = build_all_guomao_landmarks(ir, gfx, hero_buildings)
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
        "place": "大国贸全域4.0x3.5km高精连片包 (中国尊裙摆/国贸桥三层立交/爱马仕E1口/央视/银泰镂空石塔/建外SOHO19塔/世贸天阶/万达SKP/WFC京广/通惠河)",
        "version": REV_SUBDIR,
        "bounds_xy_m": MASTER_BOUNDS,
        "origin_enu_m": [200.0, 0.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_GM_05_F", "eye": [262.62, 185.43, 2.48], "target": [306.1, 137.1, 18.6], "hfov": 91.6},
        {"id": "Pano_GM_02_R", "eye": [-50.35, -412.01, 2.48], "target": [-115.3, -410.0, 3.2], "hfov": 84.9},
        {"id": "Pano_GM_08_F", "eye": [-172.28, -422.12, 2.48], "target": [-227.9, -447.1, 24.7], "hfov": 91.6},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    pinned_path = generate_pinned_traffic(REV_DIR)
    (REV_DIR / "meta.json").write_text(
        json.dumps(
            {
                "id": REV_SUBDIR,
                "label": f"大国贸全域6区统一精修版 {REV_SUBDIR}",
                "bounds_xy_m": MASTER_BOUNDS,
                "packages": [pkg_name, "guangqu", "joy-pilot", "gaobeidian", "jinchan", "jinchan-north"],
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
        "pinned_traffic_file": str(pinned_path),
    }
    print("[GUOMAO MASTER BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_guomao_master()
