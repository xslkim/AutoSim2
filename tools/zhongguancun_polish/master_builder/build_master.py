"""Master Assembler for Greater Zhongguancun & Xueyuan-Xueqing (`BeijingZhongguancun`, `rev_02_polish`).

Compiles BOTH unified custom DistrictIR packages:
  1) `zhongguancun-master` (`E in [-13350..-9850], N in [6850..9250]`)
  2) `xueyuan-xueqing-master` (`E in [-9850..-8750], N in [8950..11250]`)
into `outputs/ue_scene_packs/districts/` AND `outputs/zhongguancun_polish/rev_02_polish/`,
plus `outputs/zhongguancun_polish/rev_02_polish/bev_master_plan.png` and
`outputs/zhongguancun_polish/rev_02_polish/pinned_traffic.json` (covering ZGC + Xueyuan + Xueqing + Wanliu)!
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
from zhongguancun_polish.master_builder.bev_plan import (  # noqa: E402
    MASTER_BOUNDS,
    REV_DIR,
    REV_SUBDIR,
    XUEYUAN_XUEQING_BOUNDS,
    compile_zgc_master_plan,
)
from zhongguancun_polish.master_builder.landmarks_zgc import build_all_zgc_landmarks  # noqa: E402
from zhongguancun_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402
from zhongguancun_polish.master_builder.viaducts_and_streets import (  # noqa: E402
    build_all_urban_fabric_buildings,
    build_continuous_ground_roads_and_viaducts,
    build_hero_corridor_streetscapes,
    make_street_and_fabric_palette,
)
from zhongguancun_polish.master_builder.xueyuan_xueqing_builder import (  # noqa: E402
    build_xueyuan_xueqing_master,
    compile_xueyuan_xueqing_plan,
)


def build_zhongguancun_master() -> Dict[str, Any]:
    t0 = time.monotonic()
    xx_plan = compile_xueyuan_xueqing_plan()
    plan = compile_zgc_master_plan(REV_DIR, extra_plan=xx_plan)
    buildings = plan["buildings"]
    roads = plan["roads"]
    clip_box = plan["clip_box"]

    ir = DistrictIR("zhongguancun_master")

    t_lm0 = time.monotonic()
    lm_stats = build_all_zgc_landmarks(ir)
    t_lm = round(time.monotonic() - t_lm0, 2)

    t_st0 = time.monotonic()
    pal = make_street_and_fabric_palette(ir)
    build_continuous_ground_roads_and_viaducts(ir, pal, roads, buildings, clip_box)
    build_hero_corridor_streetscapes(ir, pal)
    bldg_stats = build_all_urban_fabric_buildings(ir, pal, buildings)
    t_st = round(time.monotonic() - t_st0, 2)

    pkg_name = "zhongguancun-master"
    ver_pkg = REV_DIR / pkg_name
    if ver_pkg.exists():
        shutil.rmtree(ver_pkg)
    sec_stats = ir.write_section(ver_pkg / "core")

    ctx_ir = DistrictIR("zhongguancun_master_context")
    ctx_ir.write_section(ver_pkg / "context")

    assign_meta = {
        "job": pkg_name,
        "place": "大中关村全域3.5x2.4km高精连片包 (中关村大街天桥/鼎好DH3弧裙+20F银蓝主塔/海龙科贸/e世界/领展欧美汇/北四环一号桥/理想国际横条幕墙/知春路13号线黄钢梁站/清华科技园深灰石材基座绿篱+启迪四塔/五道口波浪高架站与华联优盛)",
        "version": REV_SUBDIR,
        "bounds_xy_m": MASTER_BOUNDS,
        "origin_enu_m": [-12000.0, 8000.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_A01_F", "eye": [-12468.18, 7870.00, 2.32], "target": [-12477.1, 7934.4, 2.1], "hfov": 91.6},
        {"id": "Pano_ZGC_02_facade", "eye": [-12584.135, 7854.619, 2.32], "target": [-12627.005, 7902.922, 9.667], "hfov": 63.5},
        {"id": "Pano_ZGC_01_facade", "eye": [-12944.025, 8135.486, 2.32], "target": [-12992.886, 8093.34, 10.151], "hfov": 63.5},
        {"id": "Pano_WDK_01_facade", "eye": [-11289.976, 8968.251, 2.32], "target": [-11259.584, 9023.306, 18.759], "hfov": 84.9},
        {"id": "Pano_A05_F", "eye": [-10728.52, 8998.36, 2.32], "target": [-10663.5, 8999.9, 2.32], "hfov": 97.7},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    # Compile unified `xueyuan-xueqing-master` parcel!
    t_xx0 = time.monotonic()
    xx_summary = build_xueyuan_xueqing_master(xx_plan)
    t_xx = round(time.monotonic() - t_xx0, 2)

    pinned_path = generate_pinned_traffic(REV_DIR)
    vehicles_cnt = len(json.loads(pinned_path.read_text(encoding="utf-8")))

    (REV_DIR / "meta.json").write_text(
        json.dumps(
            {
                "id": REV_SUBDIR,
                "label": f"二轮深度精修版 {REV_SUBDIR}",
                "bounds_xy_m": MASTER_BOUNDS,
                "xueyuan_xueqing_bounds_xy_m": XUEYUAN_XUEQING_BOUNDS,
                "packages": ["zhongguancun-master", "xueyuan-xueqing-master", "wanliu"],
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
        "xueyuan_xueqing_s": t_xx,
        "zgc_plan_counts": plan["meta"]["counts"],
        "zgc_landmark_stats": lm_stats,
        "zgc_fabric_stats": bldg_stats,
        "zgc_section_stats": sec_stats,
        "xueyuan_xueqing_stats": xx_summary,
        "pinned_actors": vehicles_cnt,
        "pinned_traffic_file": str(pinned_path),
        "bev_master_plan_png": str(REV_DIR / "bev_master_plan.png"),
    }
    print("[ZHONGGUANCUN + XUEYUAN-XUEQING MASTER BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_zhongguancun_master()
