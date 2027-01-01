"""AutoSim2 Unified UE 5.9 Multi-Project Scene, Traffic & Optimization Manager CLI.

Usage examples (from E:\\AutoSim2):
  python -B tools/ue_scene_manager/manage.py list
  python -B tools/ue_scene_manager/manage.py init all
  python -B tools/ue_scene_manager/manage.py build BeijingWangjing
  python -B tools/ue_scene_manager/manage.py configure-scene BeijingWangjing --mode district --parcels wj-soho,wj-greenland,art798
  python -B tools/ue_scene_manager/manage.py configure-scene BeijingPanorama --mode hybrid --parcels guomao-cbd-core,wj-soho,zgc,hepingli-core
  python -B tools/ue_scene_manager/manage.py configure-traffic BeijingHepingli --preset transit_hub --buses 10 --taxis 18 --pedestrians 80
  python -B tools/ue_scene_manager/manage.py optimize BeijingZhongguancun --profile performance
  python -B tools/ue_scene_manager/manage.py benchmark BeijingWangjing --width 1920
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
TOOLS_DIR = HERE.parent
REPO_ROOT = TOOLS_DIR.parent
for _p in (TOOLS_DIR, REPO_ROOT / "tools" / "beijing_guomao"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ue_scene_manager.build_hepingli import build_all_hepingli  # noqa: E402
from ue_scene_manager.build_panorama import build_guomao_cbd_core, build_panorama_layers  # noqa: E402
from ue_scene_manager.mesh_exporter import export_section_optimized  # noqa: E402
from ue_scene_manager.registry import (  # noqa: E402
    EXTRA_DISTRICT_TEMPLATES,
    OPTIMIZATION_PROFILES,
    PACKS_ROOT,
    PANORAMA_LAYERS,
    PROJECT_SPECS,
    TRAFFIC_PRESETS,
    UE_ROOT,
    VEHICLES_DIR,
    load_parcel_catalog,
)
from ue_scene_manager.surround_builder import build_district_surround  # noqa: E402
from ue_scene_manager.traffic_config import (  # noqa: E402
    build_traffic_profile,
    generate_traffic_plan,
    load_fleet_specs,
)
from ue_scene_manager.ue_project_gen import (  # noqa: E402
    ensure_yaml_configs,
    load_project_yaml,
    save_project_yaml,
    scaffold_ue_project,
)


def _ensure_custom_district_assets(needed_parcels: List[str]) -> None:
    if any(p.startswith("hepingli-") for p in needed_parcels):
        if not all((PACKS_ROOT / "districts" / f"hepingli-{s}" / "core" / "section.json").exists() for s in ("core", "ditan", "bridge")):
            build_all_hepingli()
    if "guomao-cbd-core" in needed_parcels:
        if not (PACKS_ROOT / "districts" / "guomao-cbd-core" / "core" / "section.json").exists():
            build_guomao_cbd_core()


def prepare_project_build_plan(
    project_name: str,
    run_benchmark: bool = True,
    bench_width: int = 1920,
    bench_warmup: int = 40,
    bench_frames: int = 48,
) -> Path:
    cfg = load_project_yaml(project_name)
    uproj_path = scaffold_ue_project(project_name, cfg)

    scene_cfg = cfg["scene"]
    opt_cfg = cfg["optimization"]
    traffic_cfg = cfg["traffic"]
    mode = scene_cfg["mode"]
    active_parcels = list(scene_cfg.get("active_parcels") or [])
    origin = [float(x) for x in scene_cfg["origin_enu_m"]]
    cameras = scene_cfg.get("cameras") or []

    _ensure_custom_district_assets(active_parcels)
    catalog = load_parcel_catalog()

    cache_dir = PACKS_ROOT / "obj_cache" / project_name
    if cache_dir.exists():
        import shutil
        shutil.rmtree(cache_dir, ignore_errors=True)
    cache_dir.mkdir(parents=True, exist_ok=True)
    report_dir = PACKS_ROOT / "reports" / project_name
    report_dir.mkdir(parents=True, exist_ok=True)

    mesh_records: List[Dict[str, Any]] = []
    parcel_entries: List[Dict[str, Any]] = []
    parcel_bounds: List[List[float]] = []

    # 1. Export selected high-detail street parcels (for `district` and `hybrid` modes)
    if mode in ("district", "hybrid"):
        for job in active_parcels:
            if job not in catalog:
                raise ValueError(f"Unknown street parcel '{job}'. Run `manage.py list` to inspect 48 available parcels.")
            entry = catalog[job]
            parcel_entries.append(entry)
            if entry.get("bounds_xy_m"):
                parcel_bounds.append(entry["bounds_xy_m"])

            core_sec = entry["core_section"].parent
            mesh_records.extend(
                export_section_optimized(core_sec, cache_dir, f"Core_{job}", origin, cameras, "core", opt_cfg)
            )
            if scene_cfg.get("include_context", True) and entry["context_section"].exists():
                ctx_sec = entry["context_section"].parent
                mesh_records.extend(
                    export_section_optimized(ctx_sec, cache_dir, f"Ctx_{job}", origin, cameras, "context", opt_cfg)
                )

    # 2. Export seamless OSM gap-fill surround (for `district` mode)
    if mode == "district" and scene_cfg.get("include_surround", True) and parcel_entries:
        sr_dir = build_district_surround(
            parcel_entries,
            include_context=bool(scene_cfg.get("include_context", True)),
            radius_m=float(scene_cfg.get("surround_radius_m", 2200.0)),
        )
        mesh_records.extend(
            export_section_optimized(sr_dir, cache_dir, f"Surround_{project_name}", origin, cameras, "surround", opt_cfg)
        )

    # 3. Export multi-tier Beijing 2nd-6th Ring Panorama layers (for `panorama` and `hybrid` modes)
    pano_layers = list(scene_cfg.get("panorama_layers") or [])
    if mode in ("panorama", "hybrid"):
        if not pano_layers:
            pano_layers = list(PANORAMA_LAYERS.keys())
        pano_info = build_panorama_layers(exclude_bounds_list=parcel_bounds if mode == "hybrid" else ())
        for layer_id in pano_layers:
            sec_path = Path(pano_info["layers"][layer_id])
            role = "landmark" if layer_id == "panorama-landmarks" else layer_id
            mesh_records.extend(
                export_section_optimized(sec_path, cache_dir, f"Pano_{layer_id}", origin, cameras, role, opt_cfg)
            )

    # 4. Generate collision-checked Multi-Modal Traffic Participant placements & trajectories
    traffic_plan = generate_traffic_plan(traffic_cfg, parcel_bounds, cameras, mode=mode)

    plan = {
        "project_name": project_name,
        "display_name": cfg["display_name"],
        "uproject_path": str(uproj_path),
        "default_map": cfg["default_map"],
        "mode": mode,
        "origin_enu_m": origin,
        "active_parcels": active_parcels,
        "panorama_layers": pano_layers if mode in ("panorama", "hybrid") else [],
        "show_baked_parcel_traffic": bool(scene_cfg.get("show_baked_parcel_traffic", False)),
        "sun": scene_cfg["sun"],
        "cameras": cameras,
        "optimization": opt_cfg,
        "meshes": mesh_records,
        "traffic_plan": traffic_plan,
        "vehicles_dir": str(VEHICLES_DIR),
        "fleet_specs": load_fleet_specs(),
        "report_dir": str(report_dir),
        "run_benchmark": run_benchmark,
        "bench_width": bench_width,
        "bench_warmup": bench_warmup,
        "bench_frames": bench_frames,
    }
    plan_file = report_dir / "build_plan.json"
    plan_file.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    return plan_file


def _seed_common_ue_packages(target_project: str) -> None:
    """Seed already-imported /Game/CityGen/{MasterMaterials,Traffic} .uassets from any built sibling project."""
    dst_cg = UE_ROOT / target_project / "Content" / "CityGen"
    for sub in ("MasterMaterials", "Traffic"):
        if (dst_cg / sub).exists() and any((dst_cg / sub).rglob("*.uasset")):
            continue
        for cand_proj in PROJECT_SPECS:
            if cand_proj == target_project:
                continue
            src_sub = UE_ROOT / cand_proj / "Content" / "CityGen" / sub
            if src_sub.exists() and any(src_sub.rglob("*.uasset")):
                shutil.copytree(src_sub, dst_cg / sub, dirs_exist_ok=True)
                break


def execute_ue_build(plan_file: Path) -> Dict[str, Any]:
    plan = json.loads(plan_file.read_bytes())
    _seed_common_ue_packages(plan["project_name"])
    report_dir = Path(plan["report_dir"])
    report_json = report_dir / "report.json"
    log_progress = report_dir / "ue_build_progress.log"
    if report_json.exists():
        report_json.unlink()
    if log_progress.exists():
        log_progress.unlink()

    ue_cmd = Path(os.getenv("UE_EDITOR_CMD", r"C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"))
    if not ue_cmd.exists():
        raise FileNotFoundError(f"UnrealEditor-Cmd.exe not found at {ue_cmd}. Set UE_EDITOR_CMD.")

    script_py = HERE / "ue_bootstrap_and_build.py"
    engine_log = report_dir / "ue_engine.log"
    cmd = [
        str(ue_cmd),
        plan["uproject_path"],
        "/Engine/Maps/Entry",
        f"-ExecutePythonScript={script_py}",
        "-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False",
        "-DDC=InstalledNoZenLocalFallback",
        "-RenderOffscreen",
        "-unattended",
        "-NoSound",
        "-nop4",
        "-nosplash",
        "-NoVSync",
        "-d3d12",
        "-stdout",
        "-FullStdOutLogOutput",
        f"-abslog={engine_log}",
    ]
    env = os.environ.copy()
    env["AS2_UE_BUILD_PLAN"] = str(plan_file)
    env["PYTHONUTF8"] = "1"

    print(f"[UE5.9] Building & benchmarking {plan['project_name']} ({len(plan['meshes'])} mesh chunks, "
          f"{plan['traffic_plan']['summary']['total_participants']} traffic participants)...", flush=True)
    t0 = time.monotonic()
    with (report_dir / "ue_stdout.log").open("wb") as out_f:
        res = subprocess.run(
            cmd,
            cwd=REPO_ROOT,
            env=env,
            stdout=out_f,
            stderr=subprocess.STDOUT,
            timeout=1800,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )

    if res.returncode != 0 or not report_json.exists():
        tail = log_progress.read_text("utf-8", errors="replace")[-2000:] if log_progress.exists() else "No progress log"
        raise RuntimeError(f"UE 5.9 build failed for {plan['project_name']} (rc={res.returncode}):\n{tail}")

    rep = json.loads(report_json.read_bytes())
    vsm_overflows = 0
    if engine_log.exists():
        txt = engine_log.read_text("utf-8", errors="ignore")
        vsm_overflows = txt.lower().count("virtual shadow map") and txt.lower().count("overflow")
    rep["vsm_page_overflow_warnings"] = vsm_overflows
    rep["host_wall_time_s"] = round(time.monotonic() - t0, 2)
    report_json.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")

    fps_summary = ", ".join(f"{b['camera_id']}={b['median_fps']} FPS ({b['median_ms']} ms)" for b in rep.get("benchmarks", []))
    print(
        f"[UE5.9 DONE] {plan['project_name']} -> {rep['saved_map']} | "
        f"Nanite={rep['geometry']['nanite_coverage_ratio']*100:.1f}% | "
        f"PooledMICs={rep['geometry']['pooled_material_instances']} | "
        f"HISM={rep['traffic']['ue_spawned']['hism_instances']} + Dyn={rep['traffic']['ue_spawned']['dynamic_actors']} | "
        f"VSM_Overflows={vsm_overflows} | {fps_summary}",
        flush=True,
    )
    return rep


def cmd_list(_args: argparse.Namespace) -> None:
    ensure_yaml_configs()
    catalog = load_parcel_catalog()
    print("=== 1. Managed Standalone UE 5.9 Projects ===")
    for name, spec in PROJECT_SPECS.items():
        uproj = UE_ROOT / name / f"{name}.uproject"
        state = "READY (.uproject exists)" if uproj.exists() else "TEMPLATE"
        print(f"  - {name:20s} [{state}] : {spec['display_name']}")
        print(f"      Default Parcels: {spec['default_parcels']} | Mode: {spec['mode']} | Traffic: {spec['traffic_preset']}")
    print("\n=== 2. Optional Extra District Templates (init on demand) ===")
    for name, spec in EXTRA_DISTRICT_TEMPLATES.items():
        print(f"  - {name:20s} : {spec['display_name']} -> {spec['default_parcels']}")
    print(f"\n=== 3. Available Beijing Street Parcels ({len(catalog)}) ===")
    for job, info in sorted(catalog.items()):
        print(f"  - {job:18s} : {info['place']} (bounds={info['bounds_xy_m']})")
    print("\n=== 4. Traffic Participant Presets ===")
    for k, v in TRAFFIC_PRESETS.items():
        print(f"  - {k:18s} : {v['description']} (total={sum(v['counts'].values())})")
    print("\n=== 5. Rendering Optimization Profiles ===")
    for k, v in OPTIMIZATION_PROFILES.items():
        print(f"  - {k:18s} : {v['description']}")


def cmd_init(args: argparse.Namespace) -> None:
    ensure_yaml_configs()
    targets = list(PROJECT_SPECS.keys()) if args.project == "all" else [args.project]
    for name in targets:
        p = scaffold_ue_project(name)
        print(f"[INIT] Scaffolded UE 5.9 project: {p}")


def cmd_configure_scene(args: argparse.Namespace) -> None:
    cfg = load_project_yaml(args.project)
    if args.mode:
        cfg["scene"]["mode"] = args.mode
    if args.parcels is not None:
        parcels = [p.strip() for p in args.parcels.split(",") if p.strip()]
        catalog = load_parcel_catalog()
        for p in parcels:
            if p not in catalog:
                raise ValueError(f"Unknown parcel '{p}'")
        cfg["scene"]["active_parcels"] = parcels
        # Auto-recenter floating origin when switching to distant street parcels in district mode
        if cfg["scene"]["mode"] == "district" and parcels:
            b_list = [catalog[p]["bounds_xy_m"] for p in parcels if catalog[p].get("bounds_xy_m")]
            if b_list:
                cx = round(sum((b[0] + b[2]) * 0.5 for b in b_list) / len(b_list))
                cy = round(sum((b[1] + b[3]) * 0.5 for b in b_list) / len(b_list))
                cfg["scene"]["origin_enu_m"] = [float(cx), float(cy), 0.0]
    if args.include_surround is not None:
        cfg["scene"]["include_surround"] = args.include_surround
    if args.include_context is not None:
        cfg["scene"]["include_context"] = args.include_context
    if args.show_baked_traffic is not None:
        cfg["scene"]["show_baked_parcel_traffic"] = args.show_baked_traffic

    save_project_yaml(args.project, cfg)
    scaffold_ue_project(args.project, cfg)
    print(f"[SCENE] Updated {args.project}: mode={cfg['scene']['mode']}, parcels={cfg['scene']['active_parcels']}")
    if args.rebuild:
        plan_file = prepare_project_build_plan(args.project, run_benchmark=args.benchmark)
        execute_ue_build(plan_file)


def cmd_configure_traffic(args: argparse.Namespace) -> None:
    cfg = load_project_yaml(args.project)
    preset = args.preset or cfg["traffic"].get("preset", "normal")
    overrides = {
        "simulation_mode": args.sim_mode,
        "nev_green_plate_ratio": args.nev_ratio,
        "counts": {
            "passenger_cars": args.cars,
            "taxis": args.taxis,
            "buses": args.buses,
            "vans": args.vans,
            "cyclists": args.cyclists,
            "couriers": args.couriers,
            "pedestrians": args.pedestrians,
            "parked_cars": args.parked_cars,
            "parked_two_wheelers": args.parked_bikes,
        },
    }
    seed = args.seed if args.seed is not None else cfg["traffic"].get("seed", 5901)
    cfg["traffic"] = build_traffic_profile(preset, overrides=overrides, seed=seed)
    save_project_yaml(args.project, cfg)
    scaffold_ue_project(args.project, cfg)
    print(f"[TRAFFIC] Updated {args.project}: preset={preset}, mode={cfg['traffic']['simulation_mode']}, counts={cfg['traffic']['counts']}")
    if args.rebuild:
        plan_file = prepare_project_build_plan(args.project, run_benchmark=args.benchmark)
        execute_ue_build(plan_file)


def cmd_optimize(args: argparse.Namespace) -> None:
    cfg = load_project_yaml(args.project)
    prof = args.profile
    cfg["optimization"] = {"profile": prof, **OPTIMIZATION_PROFILES[prof]}
    save_project_yaml(args.project, cfg)
    scaffold_ue_project(args.project, cfg)
    print(f"[OPTIMIZE] Applied '{prof}' rendering profile to {args.project} (DefaultEngine.ini + Scalability + Mesh Culling)")
    if args.rebuild:
        plan_file = prepare_project_build_plan(args.project, run_benchmark=args.benchmark)
        execute_ue_build(plan_file)


def cmd_build(args: argparse.Namespace) -> None:
    ensure_yaml_configs()
    targets = list(PROJECT_SPECS.keys()) if args.project == "all" else [args.project]
    summaries = []
    for name in targets:
        plan_file = prepare_project_build_plan(
            name,
            run_benchmark=not args.no_benchmark,
            bench_width=args.width,
            bench_warmup=args.warmup,
            bench_frames=args.frames,
        )
        if not args.export_only:
            rep = execute_ue_build(plan_file)
            summaries.append(rep)
            import shutil
            shutil.rmtree(PACKS_ROOT / "obj_cache" / name, ignore_errors=True)
    if summaries:
        (PACKS_ROOT / "reports" / "all_projects_summary.json").write_text(
            json.dumps(summaries, indent=2, ensure_ascii=False), encoding="utf-8"
        )


def main() -> None:
    p = argparse.ArgumentParser(description="AutoSim2 Multi-Project UE 5.9 Scene & Traffic Manager")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List UE projects, street parcels, traffic presets & optimization profiles")

    p_init = sub.add_parser("init", help="Scaffold .uproject and Config INIs without running UE Editor")
    p_init.add_argument("project", default="all", nargs="?")

    p_build = sub.add_parser("build", help="Export optimized meshes, assemble persistent .umap in UE 5.9 & benchmark")
    p_build.add_argument("project", default="all", nargs="?")
    p_build.add_argument("--no-benchmark", action="store_true")
    p_build.add_argument("--export-only", action="store_true")
    p_build.add_argument("--width", type=int, default=1920)
    p_build.add_argument("--warmup", type=int, default=40)
    p_build.add_argument("--frames", type=int, default=48)

    p_sc = sub.add_parser("configure-scene", help="Switch loaded Beijing street blocks or panorama mode for a UE project")
    p_sc.add_argument("project")
    p_sc.add_argument("--mode", choices=["district", "panorama", "hybrid"])
    p_sc.add_argument("--parcels", help="Comma-separated parcel IDs, e.g. wj-soho,wj-greenland,art798")
    p_sc.add_argument("--include-surround", dest="include_surround", action="store_true", default=None)
    p_sc.add_argument("--no-surround", dest="include_surround", action="store_false")
    p_sc.add_argument("--include-context", dest="include_context", action="store_true", default=None)
    p_sc.add_argument("--no-context", dest="include_context", action="store_false")
    p_sc.add_argument("--show-baked-traffic", dest="show_baked_traffic", action="store_true", default=None)
    p_sc.add_argument("--hide-baked-traffic", dest="show_baked_traffic", action="store_false")
    p_sc.add_argument("--rebuild", action="store_true", help="Immediately rebuild the UE .umap level")
    p_sc.add_argument("--benchmark", action="store_true", help="Run frame-rate benchmark during rebuild")

    p_tr = sub.add_parser("configure-traffic", help="Configure traffic participant mix, counts & simulation mode")
    p_tr.add_argument("project")
    p_tr.add_argument("--preset", choices=list(TRAFFIC_PRESETS.keys()))
    p_tr.add_argument("--sim-mode", choices=["instanced", "hybrid", "dynamic"])
    p_tr.add_argument("--cars", type=int)
    p_tr.add_argument("--taxis", type=int)
    p_tr.add_argument("--buses", type=int)
    p_tr.add_argument("--vans", type=int)
    p_tr.add_argument("--cyclists", type=int)
    p_tr.add_argument("--couriers", type=int)
    p_tr.add_argument("--pedestrians", type=int)
    p_tr.add_argument("--parked-cars", type=int)
    p_tr.add_argument("--parked-bikes", type=int)
    p_tr.add_argument("--nev-ratio", type=float)
    p_tr.add_argument("--seed", type=int)
    p_tr.add_argument("--rebuild", action="store_true")
    p_tr.add_argument("--benchmark", action="store_true")

    p_op = sub.add_parser("optimize", help="Switch UE rendering optimization profile (performance / balanced / quality)")
    p_op.add_argument("project")
    p_op.add_argument("--profile", required=True, choices=list(OPTIMIZATION_PROFILES.keys()))
    p_op.add_argument("--rebuild", action="store_true")
    p_op.add_argument("--benchmark", action="store_true")

    p_bm = sub.add_parser("benchmark", help="Rebuild/verify UE level and run 1920x1080 real-time rendering benchmark")
    p_bm.add_argument("project")
    p_bm.add_argument("--width", type=int, default=1920)
    p_bm.add_argument("--warmup", type=int, default=48)
    p_bm.add_argument("--frames", type=int, default=60)

    args = p.parse_args()
    if args.cmd == "list":
        cmd_list(args)
    elif args.cmd == "init":
        cmd_init(args)
    elif args.cmd == "configure-scene":
        cmd_configure_scene(args)
    elif args.cmd == "configure-traffic":
        cmd_configure_traffic(args)
    elif args.cmd == "optimize":
        cmd_optimize(args)
    elif args.cmd == "build":
        cmd_build(args)
    elif args.cmd == "benchmark":
        args.no_benchmark = False
        args.export_only = False
        cmd_build(args)


if __name__ == "__main__":
    main()
