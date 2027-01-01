"""Master Assembler for Full Greater Hepingli & Taiyanggong (`BeijingHepingli`, `rev_03_polish`).

Compiles BOTH unified custom DistrictIR packages into `outputs/ue_scene_packs/districts/`:
  1. `hepingli-master`: `[-4800.0, 4050.0, -2700.0, 6600.0]` (`2.1 x 2.55 km`)
  2. `taiyanggong-master`: `[-2150.0, 5950.0, -350.0, 7950.0]` (`1.8 x 2.0 km`)
Plus `outputs/hepingli_polish/rev_03_polish/bev_master_plan.png` and `pinned_traffic.json`!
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
    TAIYANGGONG_BOUNDS,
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
from hepingli_polish.master_builder.taiyanggong_builder import (  # noqa: E402
    build_taiyanggong_master,
    load_taiyanggong_gis_plan,
)


def build_hepingli_and_taiyanggong_masters() -> Dict[str, Any]:
    t0 = time.monotonic()
    REV_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load Taiyanggong GIS plan first so `bev_master_plan.png` renders BOTH districts seamlessly!
    tyg_plan = load_taiyanggong_gis_plan()
    plan = compile_hepingli_master_plan(out_rev_dir=REV_DIR, tyg_data=tyg_plan)

    # 2. Build `hepingli-master`
    ir_hpl = DistrictIR("hepingli_master")
    t_lm0 = time.monotonic()
    lm_stats = build_all_hepingli_landmarks(ir_hpl)
    t_lm = round(time.monotonic() - t_lm0, 2)

    t_st0 = time.monotonic()
    pal = make_street_and_fabric_palette(ir_hpl)
    build_continuous_ground_roads_and_parks(ir_hpl, pal, plan["roads"], plan["parks"], plan["waterways"])
    build_north_3rd_ring_bridges_and_streetscapes(ir_hpl, pal)
    bldg_stats = build_all_hepingli_fabric_buildings(ir_hpl, pal, plan["buildings"])
    t_st = round(time.monotonic() - t_st0, 2)

    pkg_name = "hepingli-master"
    ver_pkg = REV_DIR / pkg_name
    if (ver_pkg / "core").exists():
        shutil.rmtree(ver_pkg / "core")
    hpl_sec_stats = ir_hpl.write_section(ver_pkg / "core")

    assign_meta = {
        "job": pkg_name,
        "place": "大和平里全域2.1x2.55km高精连片包 rev_03_polish (天丰利灰蓝铝板多屏商业MALL/金鼎轩重檐黄琉璃瓦牌楼门头+哑光黑糖果TANGO+12F粉米色老北京住宅/5号线A2口/东单菜市场/苏式红砖坡顶七区/和平里医院影壁/地坛东门歇山牌楼/中粮置地16F双塔/和平西桥东桥)",
        "version": REV_SUBDIR,
        "bounds_xy_m": MASTER_BOUNDS,
        "origin_enu_m": [-3800.0, 5250.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_HPL_01_F", "eye": [-3774.609, 5208.666, 2.32], "target": [-3777.818, 5273.587, 2.32], "hfov": 84.9},
        {"id": "Pano_HPL_03_R", "eye": [-3801.852, 5696.959, 2.32], "target": [-3839.461, 5643.954, 2.638], "hfov": 63.5},
        {"id": "Pano_HPL_07_F", "eye": [-3958.514, 4335.9, 2.32], "target": [-4002.712, 4288.241, 2.297], "hfov": 84.9},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    # 3. Build `taiyanggong-master`
    tyg_summary = build_taiyanggong_master(plan_override=tyg_plan)

    # 4. Generate unified Hepingli + Taiyanggong `pinned_traffic.json` & `meta.json`
    pinned_path = generate_pinned_traffic(REV_DIR)
    (REV_DIR / "meta.json").write_text(
        json.dumps(
            {
                "id": REV_SUBDIR,
                "label": f"和平里+太阳宫全域深精修版 {REV_SUBDIR}",
                "bounds_xy_m": MASTER_BOUNDS,
                "taiyanggong_bounds_xy_m": TAIYANGGONG_BOUNDS,
                "packages": ["hepingli-master", "taiyanggong-master"],
                "bev_master_plan": str(REV_DIR / "bev_master_plan.png"),
                "pinned_traffic": str(pinned_path),
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    summary = {
        "version": REV_SUBDIR,
        "elapsed_s": round(time.monotonic() - t0, 2),
        "hepingli_master": {
            "landmarks_s": t_lm,
            "streets_and_fabric_s": t_st,
            "plan_counts": plan["meta"]["counts"],
            "landmark_stats": lm_stats,
            "fabric_stats": bldg_stats,
            "section_stats": hpl_sec_stats,
        },
        "taiyanggong_master": tyg_summary,
        "bev_master_plan_file": str(REV_DIR / "bev_master_plan.png"),
        "pinned_traffic_file": str(pinned_path),
    }
    print("[HEPINGLI + TAIYANGGONG MASTERS BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_hepingli_and_taiyanggong_masters()
