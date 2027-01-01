"""Master Assembler for South & West Beijing (`BeijingFengtai`, `rev_02_polish`).

Compiles ALL THREE unified 5-layer procedural 3D DistrictIR packages in Guomao ENU meters:
  1. `fengtai-abp-master` (`ABP_BOUNDS = [-16100.0, -10350.0, -13750.0, -8850.0]`, `2.35 x 1.50 km`,
     unifying `fengke` + `fengtai-abp`)
  2. `nanyuan-xingong-master` (`NY_XG_BOUNDS = [-8900.0, -11600.0, -4700.0, -9100.0]`, `4.20 x 2.50 km`,
     unifying `xingong` + `xingong-south` + `nanyuan-brt` + `nanyuan-north` + `nanyuan-heyi`)
  3. `fushi-tiancun-master` (`FT_WEST_BOUNDS = [-18850.0, 950.0, -17050.0, 2650.0]`, `1.80 x 1.70 km`,
     unifying West Beijing `fushi-brt` + `tiancun`)

Also generates:
  - `outputs/fengtai_polish/rev_02_polish/bev_master_plan.png` (`1920x1080` 3-panel GIS + 54 panoid BEV map)
  - `outputs/fengtai_polish/rev_02_polish/pinned_traffic.json` (550-660 wheeled GLB vehicles, >= 15.8m camera clearance)
  - Synced UE scene packs under `outputs/ue_scene_packs/districts/{fengtai-abp-master,nanyuan-xingong-master,fushi-tiancun-master}/`
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
import time
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[3]
for _p in (REPO_ROOT / "tools" / "beijing_guomao", REPO_ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ir_model import DistrictIR  # noqa: E402
from fengtai_polish.master_builder.bev_plan import (  # noqa: E402
    ABP_BOUNDS,
    FT_WEST_BOUNDS,
    NY_XG_BOUNDS,
    OUT_ROOT,
    REV_DIR,
    REV_SUBDIR,
    compile_fengtai_master_plans,
)
from fengtai_polish.master_builder.brt_and_streets import (  # noqa: E402
    build_abp_corridor_streetscapes,
    build_all_urban_fabric_buildings,
    build_continuous_ground_roads_and_parks,
    build_nyxg_corridor_streetscapes,
    make_street_and_fabric_palette,
)
from fengtai_polish.master_builder.fushi_tiancun import (  # noqa: E402
    build_fushi_tiancun_master_package,
)
from fengtai_polish.master_builder.landmarks_fengtai import (  # noqa: E402
    build_abp_master_landmarks,
    build_nyxg_master_landmarks,
)
from fengtai_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402


def _collect_views_for_parcels(parcel_ids: List[str]) -> List[Dict[str, Any]]:
    cam_file = OUT_ROOT / "cameras.json"
    if not cam_file.is_file():
        return []
    spec = json.loads(cam_file.read_text(encoding="utf-8"))
    out: List[Dict[str, Any]] = []
    for p in spec.get("parcels", []):
        if p.get("id") in parcel_ids:
            for v in p.get("views", []):
                out.append(
                    {
                        "id": v["id"],
                        "parcel": p["id"],
                        "eye": v["eye"],
                        "target": v["target"],
                        "hfov": v["hfov"],
                        "is_holdout": bool(v.get("is_holdout", False)),
                    }
                )
    return out


def _register_parcel_exclusions(ir: DistrictIR, bounds_xy_m: List[float], osm_way_ids: List[int]) -> None:
    x0, y0, x1, y1 = [float(v) for v in bounds_xy_m]
    ir.exclude_footprint([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], pad_m=24.0)
    for wid in osm_way_ids:
        ir.skip_osm_way(wid)


def _emit_package(
    pkg_name: str,
    ir: DistrictIR,
    place_desc: str,
    bounds_xy_m: List[float],
    origin_enu_m: List[float],
    views_list: List[Dict[str, Any]],
) -> Dict[str, Any]:
    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    sec_stats = ir.write_section(ue_pkg / "core")

    ctx_ir = DistrictIR(f"{pkg_name.replace('-', '_')}_context")
    ctx_ir.write_section(ue_pkg / "context")

    assign_meta = {
        "job": pkg_name,
        "place": place_desc,
        "version": REV_SUBDIR,
        "bounds_xy_m": bounds_xy_m,
        "origin_enu_m": origin_enu_m,
    }
    (ue_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ue_pkg / "views.json").write_text(json.dumps(views_list, indent=2, ensure_ascii=False), encoding="utf-8")
    return sec_stats


def build_fengtai_masters() -> Dict[str, Any]:
    t0 = time.monotonic()
    REV_DIR.mkdir(parents=True, exist_ok=True)
    plans = compile_fengtai_master_plans(REV_DIR)

    # ------------------------------------------------------------------
    # PACKAGE 1: `fengtai-abp-master` (`2.35 x 1.50 km`, `fengke` + `fengtai-abp`)
    # ------------------------------------------------------------------
    t_abp0 = time.monotonic()
    abp_plan = plans["abp"]
    ir_abp = DistrictIR("fengtai_abp_master")
    _register_parcel_exclusions(ir_abp, ABP_BOUNDS, abp_plan.get("osm_way_ids", []))
    abp_lm_stats = build_abp_master_landmarks(ir_abp)
    abp_pal = make_street_and_fabric_palette(ir_abp)
    build_continuous_ground_roads_and_parks(ir_abp, "abp", abp_pal, abp_plan["roads"], abp_plan["buildings"], abp_plan["clip_box"])
    build_abp_corridor_streetscapes(ir_abp, abp_pal)
    abp_fab_stats = build_all_urban_fabric_buildings(ir_abp, "abp", abp_pal, abp_plan["buildings"])
    abp_sec_stats = _emit_package(
        "fengtai-abp-master",
        ir_abp,
        "丰台科技园与总部基地2.35x1.50km全域高精连片主包 (丰科路诺德中心22F横带塔/汉威国际双侧幕墙群/丰科万达折面裙房与巨幕LED/中铁建工集团/9号线丰台科技园站/总部基地ABP独栋企业矩阵与林荫大道)",
        ABP_BOUNDS,
        [-14925.0, -9600.0, 0.0],
        _collect_views_for_parcels(["fengke", "fengtai-abp"]),
    )
    t_abp = round(time.monotonic() - t_abp0, 2)

    # ------------------------------------------------------------------
    # PACKAGE 2: `nanyuan-xingong-master` (`4.20 x 2.50 km`, `xingong` + `nanyuan-*`)
    # ------------------------------------------------------------------
    t_ny0 = time.monotonic()
    nyxg_plan = plans["nyxg"]
    ir_nyxg = DistrictIR("nanyuan_xingong_master")
    _register_parcel_exclusions(ir_nyxg, NY_XG_BOUNDS, nyxg_plan.get("osm_way_ids", []))
    nyxg_lm_stats = build_nyxg_master_landmarks(ir_nyxg)
    nyxg_pal = make_street_and_fabric_palette(ir_nyxg)
    build_continuous_ground_roads_and_parks(ir_nyxg, "nyxg", nyxg_pal, nyxg_plan["roads"], nyxg_plan["buildings"], nyxg_plan["clip_box"])
    build_nyxg_corridor_streetscapes(ir_nyxg, nyxg_pal)
    nyxg_fab_stats = build_all_urban_fabric_buildings(ir_nyxg, "nyxg", nyxg_pal, nyxg_plan["buildings"])
    nyxg_sec_stats = _emit_package(
        "nanyuan-xingong-master",
        ir_nyxg,
        "新宫—南苑南中轴4.20x2.50km全域高精连片主包 (北京槐房万达广场银白暖金褐3D菱格立面与挑高内凹中庭/地铁新宫站B口/南苑路4.5m步道退界与7m涂白冬树/蓝色BRT1岛式站群/双线无轨电车接触网/和义东里与大红门商贸走廊)",
        NY_XG_BOUNDS,
        [-6800.0, -10350.0, 0.0],
        _collect_views_for_parcels(["xingong", "nanyuan-brt", "nanyuan-north", "nanyuan-heyi"]),
    )
    t_ny = round(time.monotonic() - t_ny0, 2)

    # ------------------------------------------------------------------
    # PACKAGE 3: `fushi-tiancun-master` (`1.80 x 1.70 km`, `fushi-brt` + `tiancun`)
    # ------------------------------------------------------------------
    t_ws0 = time.monotonic()
    west_plan = plans["west"]
    ir_west = DistrictIR("fushi_tiancun_master")
    west_build_stats = build_fushi_tiancun_master_package(ir_west, west_plan)
    west_sec_stats = _emit_package(
        "fushi-tiancun-master",
        ir_west,
        "京西阜石路BRT4高架与田村京粮广场1.80x1.70km高精连片主包 (阜石路1.86km连续多肋箱梁高架快速路/双柱门式墩/BRT4高架站与北180度折返斜坡道/南三跑梯道与高压铁塔/田村路京粮广场银灰百叶宝蓝折带商业综合体)",
        FT_WEST_BOUNDS,
        [-17950.0, 1800.0, 0.0],
        _collect_views_for_parcels(["fushi-brt", "tiancun"]),
    )
    t_ws = round(time.monotonic() - t_ws0, 2)

    # ------------------------------------------------------------------
    # LAYER 5: Pinned Wheeled GLB Traffic Fleet (>= 15.8m camera clearance)
    # ------------------------------------------------------------------
    pinned_path = generate_pinned_traffic(REV_DIR)
    vehicles_cnt = len(json.loads(pinned_path.read_text(encoding="utf-8")))

    combined_faces = (
        int(abp_sec_stats["total_faces"])
        + int(nyxg_sec_stats["total_faces"])
        + int(west_sec_stats["total_faces"])
    )
    (REV_DIR / "meta.json").write_text(
        json.dumps(
            {
                "id": REV_SUBDIR,
                "label": f"三主包五层深度精修版 {REV_SUBDIR}",
                "packages": ["fengtai-abp-master", "nanyuan-xingong-master", "fushi-tiancun-master"],
                "abp_bounds_xy_m": ABP_BOUNDS,
                "nyxg_bounds_xy_m": NY_XG_BOUNDS,
                "fushi_tiancun_bounds_xy_m": FT_WEST_BOUNDS,
                "combined_core_faces": combined_faces,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    summary = {
        "version": REV_SUBDIR,
        "elapsed_s": round(time.monotonic() - t0, 2),
        "combined_core_faces": combined_faces,
        "fengtai_abp_master": {
            "elapsed_s": t_abp,
            "plan_counts": abp_plan["counts"],
            "landmark_stats": abp_lm_stats,
            "fabric_stats": abp_fab_stats,
            "section_stats": abp_sec_stats,
        },
        "nanyuan_xingong_master": {
            "elapsed_s": t_ny,
            "plan_counts": nyxg_plan["counts"],
            "landmark_stats": nyxg_lm_stats,
            "fabric_stats": nyxg_fab_stats,
            "section_stats": nyxg_sec_stats,
        },
        "fushi_tiancun_master": {
            "elapsed_s": t_ws,
            "plan_counts": west_plan["counts"],
            "build_stats": west_build_stats,
            "section_stats": west_sec_stats,
        },
        "pinned_vehicles": vehicles_cnt,
        "pinned_traffic_file": str(pinned_path),
        "bev_master_plan_png": str(REV_DIR / "bev_master_plan.png"),
    }
    print("[FENGTAI TRI-HUB MASTERS BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_fengtai_masters()
