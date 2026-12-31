"""UE 5.9 Standalone Project & Optimized Configuration Generator.

Creates self-contained `.uproject` directories under `ue/<ProjectName>/` while
sharing `ue/SharedDDC` (and falling back to `ue/AutoSim2City/DerivedDataCache`)
so shaders and Nanite/Mesh data compile once across all projects.
Leaves `ue/AutoSim2City` 100% untouched.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
import shutil
from typing import Any, Dict, List, Optional

import yaml

from ue_scene_manager.registry import (
    CONFIGS_DIR,
    EXTRA_DISTRICT_TEMPLATES,
    OPTIMIZATION_PROFILES,
    PACKS_ROOT,
    PROJECT_SPECS,
    REPO_ROOT,
    SHARED_DDC_PATH,
    UE_ROOT,
    load_parcel_catalog,
    resolve_camera,
)
from ue_scene_manager.traffic_config import build_traffic_profile


UPROJECT_TEMPLATE = {
    "FileVersion": 3,
    "EngineAssociation": "5.9",
    "Category": "AutoSim2",
    "Description": "",
    "Plugins": [
        {"Name": "PythonScriptPlugin", "Enabled": True},
        {"Name": "EditorScriptingUtilities", "Enabled": True},
        {"Name": "MovieRenderPipeline", "Enabled": True},
        {"Name": "GeometryScripting", "Enabled": True},
        {"Name": "SunPosition", "Enabled": True},
    ],
}


def render_default_engine_ini(default_map_name: str, opt_name: str) -> str:
    opt = OPTIMIZATION_PROFILES[opt_name]
    shared_ddc = str(SHARED_DDC_PATH).replace("\\", "/")
    a1_ddc = str(UE_ROOT / "AutoSim2City" / "DerivedDataCache").replace("\\", "/")
    hw_rt = "True" if opt["hw_raytracing"] else "False"
    map_ref = f"/Game/CityGen/Maps/{default_map_name}.{default_map_name}"

    return f"""; AutoSim2 Managed UE 5.9 Configuration — Optimization Profile: {opt_name}
; {opt['description']}

[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap={map_ref}
GameDefaultMap={map_ref}

[/Script/Engine.RendererSettings]
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.Shadow.Virtual.Enable=1
r.Shadow.Virtual.MaxPhysicalPages={opt['vsm_max_physical_pages']}
r.Shadow.Virtual.ResolutionLodBiasDirectional={opt['vsm_lod_bias']}
r.DefaultFeature.AutoExposure=True
r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange=True
r.DefaultFeature.Bloom=True
r.DefaultFeature.MotionBlur=False
r.DefaultFeature.LensFlare=False
r.AntiAliasingMethod=4
r.ScreenPercentage={opt['screen_percentage']}
r.SupportSkyAtmosphere=True
r.GenerateMeshDistanceFields=True
r.RayTracing={hw_rt}
r.Lumen.HardwareRayTracing={hw_rt}
r.Lumen.ScreenProbeGather.ScreenTraces=True
r.Lumen.ScreenProbeGather.Temporal.MaxFramesAccumulated={opt['lumen_temporal_frames']}
r.SSR.Quality={opt['ssr_quality']}
r.AllowStaticLighting=False
r.TextureStreaming=True
r.Streaming.PoolSize={opt['texture_pool_mb']}
r.Streaming.FullyLoadUsedTextures=False
r.Nanite=1
r.Nanite.MaxPixelsPerEdge={opt['nanite_max_pixels_per_edge']}
r.HZBOcclusion=1
r.InstancedStereo=False

[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
-D3D12TargetedShaderFormats=PCD3D_SM5
+D3D12TargetedShaderFormats=PCD3D_SM6

[DerivedDataCacheGraphs]
InstalledNoZenLocalFallback=(ProjectPak, InstalledProjectPak, EnginePak=InstalledEnginePak, EnterprisePak, Shared(Path="{shared_ddc}", ReadOnly=false, Clean=false, Flush=false, DeleteUnused=false, PromptIfMissing=false), LegacyA1(Path="{a1_ddc}", ReadOnly=true, PromptIfMissing=false), Local(Path="%GAMEDIR%DerivedDataCache", PromptIfMissing=false, DeprecationWarning=false))
"""


def render_default_scalability_ini(opt_name: str) -> str:
    opt = OPTIMIZATION_PROFILES[opt_name]
    return f"""; AutoSim2 Scalability Overrides ({opt_name})
[ShadowQuality@3]
r.Shadow.Virtual.MaxPhysicalPages={opt['vsm_max_physical_pages']}
r.Shadow.Virtual.NonNanite.IncludeInCoarsePages=1

[GlobalIlluminationQuality@3]
r.Lumen.SceneViewDistance={opt['lumen_scene_view_distance']}

[ViewDistanceQuality@3]
r.ViewDistanceScale=1.0
"""


def get_all_templates() -> Dict[str, Dict[str, Any]]:
    merged = {}
    merged.update(copy.deepcopy(PROJECT_SPECS))
    merged.update(copy.deepcopy(EXTRA_DISTRICT_TEMPLATES))
    return merged


def ensure_yaml_configs() -> List[Path]:
    """Write human-readable YAML definitions under configs/ue_projects/ if missing."""
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    catalog = load_parcel_catalog()
    written: List[Path] = []
    for name, spec in get_all_templates().items():
        yfile = CONFIGS_DIR / f"{name}.yaml"
        cams = [resolve_camera(c, catalog) for c in spec["cameras"]]
        doc = {
            "project_name": spec["project_name"],
            "display_name": spec["display_name"],
            "default_map": spec["default_map"],
            "scene": {
                "mode": spec["mode"],
                "origin_enu_m": spec["origin_enu_m"],
                "active_parcels": spec["default_parcels"],
                "available_parcels": spec["available_parcels"],
                "panorama_layers": spec["panorama_layers"],
                "include_context": spec.get("include_context", True),
                "include_surround": spec.get("include_surround", True),
                "surround_radius_m": spec.get("surround_radius_m", 2200.0),
                "show_baked_parcel_traffic": False,
                "sun": spec["sun"],
                "cameras": cams,
            },
            "traffic": build_traffic_profile(spec["traffic_preset"], seed=5901),
            "optimization": {
                "profile": spec["optimization_profile"],
                **OPTIMIZATION_PROFILES[spec["optimization_profile"]],
            },
        }
        if not yfile.exists():
            yfile.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
        written.append(yfile)
    return written


def load_project_yaml(project_name: str) -> Dict[str, Any]:
    ensure_yaml_configs()
    yfile = CONFIGS_DIR / f"{project_name}.yaml"
    if not yfile.exists():
        raise ValueError(f"Unknown UE project '{project_name}'. Available configs: {[p.stem for p in CONFIGS_DIR.glob('*.yaml')]}")
    return yaml.safe_load(yfile.read_text(encoding="utf-8"))


def save_project_yaml(project_name: str, data: Dict[str, Any]) -> Path:
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    yfile = CONFIGS_DIR / f"{project_name}.yaml"
    yfile.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return yfile


def scaffold_ue_project(project_name: str, cfg: Optional[Dict[str, Any]] = None) -> Path:
    """Create or update `ue/<ProjectName>/` standalone UE 5.9 project directory."""
    if project_name == "AutoSim2City":
        raise ValueError("Refusing to overwrite legacy baseline ue/AutoSim2City")

    if cfg is None:
        cfg = load_project_yaml(project_name)

    SHARED_DDC_PATH.mkdir(parents=True, exist_ok=True)
    proj_dir = UE_ROOT / project_name
    cfg_dir = proj_dir / "Config"
    content_dir = proj_dir / "Content" / "CityGen" / "Maps"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    content_dir.mkdir(parents=True, exist_ok=True)

    # 1. .uproject
    uproj = copy.deepcopy(UPROJECT_TEMPLATE)
    uproj["Description"] = cfg["display_name"]
    uproj_path = proj_dir / f"{project_name}.uproject"
    uproj_path.write_text(json.dumps(uproj, indent="\t", ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. Config INIs
    opt_name = cfg["optimization"]["profile"]
    engine_ini = render_default_engine_ini(cfg["default_map"], opt_name)
    (cfg_dir / "DefaultEngine.ini").write_text(engine_ini, encoding="utf-8")
    (cfg_dir / "DefaultEngine.example.ini").write_text(engine_ini, encoding="utf-8")
    (cfg_dir / "DefaultScalability.ini").write_text(render_default_scalability_ini(opt_name), encoding="utf-8")

    src_editor_ini = UE_ROOT / "AutoSim2City" / "Config" / "DefaultEditor.ini"
    src_input_ini = UE_ROOT / "AutoSim2City" / "Config" / "DefaultInput.ini"
    if src_editor_ini.exists():
        shutil.copyfile(src_editor_ini, cfg_dir / "DefaultEditor.ini")
    if src_input_ini.exists():
        shutil.copyfile(src_input_ini, cfg_dir / "DefaultInput.ini")

    # 3. Active JSON manifests inside project Config/ for UE Editor & tools
    (cfg_dir / "AutoSim2Scene.json").write_text(
        json.dumps(cfg["scene"], indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (cfg_dir / "AutoSim2Traffic.json").write_text(
        json.dumps(cfg["traffic"], indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (cfg_dir / "AutoSim2Optimization.json").write_text(
        json.dumps(cfg["optimization"], indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 4. Convenience double-click Windows launchers
    ue_exe = r"C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
    open_cmd = (
        f'@echo off\r\n'
        f'setlocal\r\n'
        f'if defined UE_EDITOR_EXE (set "UE={ "%UE_EDITOR_EXE%" }") else (set "UE={ue_exe}")\r\n'
        f'start "" "%UE%" "%~dp0{project_name}.uproject" -DDC=InstalledNoZenLocalFallback\r\n'
    )
    (proj_dir / "open_editor.cmd").write_text(open_cmd, encoding="utf-8")

    rebuild_cmd = (
        f'@echo off\r\n'
        f'pushd "%~dp0..\\.."\r\n'
        f'python -B tools/ue_scene_manager/manage.py build {project_name}\r\n'
        f'popd\r\n'
        f'pause\r\n'
    )
    (proj_dir / "rebuild_level.cmd").write_text(rebuild_cmd, encoding="utf-8")

    bench_cmd = (
        f'@echo off\r\n'
        f'pushd "%~dp0..\\.."\r\n'
        f'python -B tools/ue_scene_manager/manage.py benchmark {project_name}\r\n'
        f'popd\r\n'
        f'pause\r\n'
    )
    (proj_dir / "benchmark_level.cmd").write_text(bench_cmd, encoding="utf-8")

    return uproj_path
