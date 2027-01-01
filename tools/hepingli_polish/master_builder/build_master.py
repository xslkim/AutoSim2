"""Master Assembler for Full Greater Hepingli (`BeijingHepingli`, `rev_01_master`).

Compiles the unified `2.1 x 2.55 km` Greater Hepingli Master DistrictIR Package (`hepingli-master`,
`E in [-4800..-2700], N in [4050..6600]`), plus `pinned_traffic.json` high-poly wheeled GLB fleet,
and syncs `outputs/ue_scene_packs/districts/hepingli-master/` for co-loading alongside the
connected Northeast `taiyanggong` & `taiyanggong-north` sub-districts in `BeijingHepingli.uproject`!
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
from hepingli_polish.master_builder.bev_plan import (  # noqa: E402
    MASTER_BOUNDS,
    REV_DIR,
    REV_SUBDIR,
    compile_hepingli_master_plan,
)
from hepingli_polish.master_builder.landmarks_hepingli import build_all_hepingli_landmarks  # noqa: E402
from hepingli_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402
from hepingli_polish.master_builder.streets_and_courtyards import (  # noqa: E402
    build_all_hepingli_fabric_buildings,
    build_continuous_ground_roads_and_parks,
    build_north_3rd_ring_bridges_and_streetscapes,
    make_street_and_fabric_palette,
)


def build_hepingli_master() -> Dict[str, Any]:
    t0 = time.monotonic()
    plan = compile_hepingli_master_plan()
    buildings = plan["buildings"]
    roads = plan["roads"]
    parks = plan["parks"]
    waterways = plan["waterways"]

    ir = DistrictIR("hepingli_master")

    t_lm0 = time.monotonic()
    lm_stats = build_all_hepingli_landmarks(ir)
    t_lm = round(time.monotonic() - t_lm0, 2)

    t_st0 = time.monotonic()
    pal = make_street_and_fabric_palette(ir)
    build_continuous_ground_roads_and_parks(ir, pal, roads, parks, waterways)
    build_north_3rd_ring_bridges_and_streetscapes(ir, pal)
    bldg_stats = build_all_hepingli_fabric_buildings(ir, pal, buildings)
    t_st = round(time.monotonic() - t_st0, 2)

    pkg_name = "hepingli-master"
    ver_pkg = REV_DIR / pkg_name
    if (ver_pkg / "core").exists():
        shutil.rmtree(ver_pkg / "core")
    sec_stats = ir.write_section(ver_pkg / "core")

    assign_meta = {
        "job": pkg_name,
        "place": "大和平里全域2.1x2.55km高精连片包 (5号线A2口/东单菜市场深灰石材楼/天丰利深蓝铝板MALL/苏式红砖坡顶七区/和平里医院/地坛东门50m松柏退界/金鼎轩糖果TANGO南口/中粮置地16F双塔/和平西桥东桥)",
        "version": REV_SUBDIR,
        "bounds_xy_m": MASTER_BOUNDS,
        "origin_enu_m": [-3800.0, 5250.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_HPL_01_F", "eye": [-3774.61, 5208.67, 2.5], "target": [-3777.8, 5273.6, 2.5], "hfov": 84.9},
        {"id": "Pano_HPL_03_R", "eye": [-3801.85, 5696.96, 2.5], "target": [-3839.5, 5644.0, 2.8], "hfov": 63.5},
        {"id": "Pano_HPL_07_F", "eye": [-3958.51, 4335.90, 2.5], "target": [-4002.7, 4288.2, 2.5], "hfov": 84.9},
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
                "label": f"和平里全域连片精修版 {REV_SUBDIR}",
                "bounds_xy_m": MASTER_BOUNDS,
                "packages": [pkg_name, "taiyanggong", "taiyanggong-north"],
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
    print("[HEPINGLI MASTER BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_hepingli_master()
