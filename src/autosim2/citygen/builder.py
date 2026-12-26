"""CityGen YAML -> District Builder -> CityIR (scene.json & manifest.json) orchestrator."""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

import yaml

from autosim2.citygen.materials import default_material_catalog
from autosim2.citygen.schema import CameraSpec, CityIRScene, LightingSpec, MaterialSpec

REPO_ROOT = Path(__file__).resolve().parents[3]
CONFIGS_DIR = REPO_ROOT / "configs" / "cities"
OUTPUTS_DIR = REPO_ROOT / "outputs"
UE_PROJECT_PATH = REPO_ROOT / "ue" / "AutoSim2City" / "AutoSim2City.uproject"

TILE_CONFIG_MAP: dict[str, str] = {
    "yizhuang_ronghua_01": "beijing_yizhuang_ronghua.yaml",
    "beijing/yizhuang_ronghua_01": "beijing_yizhuang_ronghua.yaml",
    "gusu_pingjiang_01": "suzhou_gusu_pingjiang.yaml",
    "suzhou/gusu_pingjiang_01": "suzhou_gusu_pingjiang.yaml",
}

LEVEL_NAME_MAP: dict[str, str] = {
    "beijing/yizhuang_ronghua_01": "Beijing_Yizhuang_01",
    "suzhou/gusu_pingjiang_01": "Suzhou_Gusu_01",
}


def resolve_tile_configs(tile_arg: str) -> list[Path]:
    """Resolve `--tile` CLI argument (`all`, tile_id, city/tile_id, or yaml path) to config paths."""
    if tile_arg.lower() == "all":
        plan = yaml.safe_load((REPO_ROOT / "configs/parallel.yaml").read_text(encoding="utf-8"))
        paths = [REPO_ROOT / plan["lanes"][lane]["source"] for lane in plan["production"]["active"]]
        if not all(p.is_file() and p.resolve().is_relative_to(CONFIGS_DIR) for p in paths):
            raise FileNotFoundError("An active city configuration is missing or outside configs/cities")
        if not paths:
            raise FileNotFoundError(f"No city configs found under {CONFIGS_DIR}")
        return paths

    if tile_arg.rsplit("/", 1)[-1] == "sip_xinggang_01":
        raise ValueError("SIP was rejected and removed from production. See docs/v3/README.md.")
    candidate = Path(tile_arg)
    if candidate.exists() and candidate.is_file():
        load_config(candidate)
        return [candidate.resolve()]

    if tile_arg in TILE_CONFIG_MAP:
        cfg_path = CONFIGS_DIR / TILE_CONFIG_MAP[tile_arg]
        if cfg_path.exists():
            return [cfg_path]
        raise FileNotFoundError(f"Config not found for tile {tile_arg!r}: {cfg_path}")

    # Search configs/cities/*.yaml by tile_id
    for p in sorted(CONFIGS_DIR.glob("*.yaml")):
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if data.get("tile_id") == tile_arg or f"{data.get('city_id')}/{data.get('tile_id')}" == tile_arg:
            return [p]
    raise FileNotFoundError(f"Could not find config for tile {tile_arg!r} in {CONFIGS_DIR}")


def load_config(config_path: Path) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if "city_id" not in data or "tile_id" not in data:
        raise ValueError(f"Config {config_path} must define 'city_id' and 'tile_id'")
    if data["tile_id"] == "sip_xinggang_01":
        raise ValueError("SIP was rejected and removed from production. See docs/v3/README.md.")
    return data


def _parse_cameras(cfg: dict[str, Any]) -> list[CameraSpec]:
    cams: list[CameraSpec] = []
    for raw in cfg.get("cameras", []):
        cams.append(
            CameraSpec(
                id=str(raw["id"]),
                kind=str(raw.get("kind", "street")),
                position_en_m=[float(v) for v in raw["position_en_m"]],
                height_above_surface_m=float(raw.get("height_above_surface_m", 1.6)),
                bearing_deg=float(raw.get("bearing_deg", 0.0)),
                pitch_deg=float(raw.get("pitch_deg", 0.0)),
                roll_deg=float(raw.get("roll_deg", 0.0)),
                hfov_deg=float(raw.get("hfov_deg", 80.0)),
                focus_id=raw.get("focus_id"),
                description=str(raw.get("description", "")),
            )
        )
    return cams


def _parse_lighting(cfg: dict[str, Any]) -> LightingSpec:
    raw = cfg.get("lighting") or {}
    spec = LightingSpec()
    for field_name in (
        "sun_azimuth_deg",
        "sun_elevation_deg",
        "sun_intensity",
        "sun_color_rgb",
        "sky_intensity",
        "sky_tint_rgb",
        "fog_density",
        "fog_height_falloff",
        "fog_color_rgb",
        "exposure_bias",
        "gray_exposure_bias",
        "saturation",
    ):
        if field_name in raw:
            setattr(spec, field_name, raw[field_name])
    return spec


def build_city_ir(config_path: Path) -> tuple[CityIRScene, Path, Path]:
    """Build CityIR scene + custom meshes + textures from a district YAML config.

    Returns `(scene, scene_json_path, manifest_json_path)`.
    """
    from autosim2.citygen.districts import get_district_builder

    cfg = load_config(config_path)
    city_id = str(cfg["city_id"])
    tile_id = str(cfg["tile_id"])
    scene_key = f"{city_id}/{tile_id}"
    level_name = str(cfg.get("level_name") or LEVEL_NAME_MAP.get(scene_key, f"{city_id}_{tile_id}"))

    ir_dir = OUTPUTS_DIR / "city_ir" / city_id / tile_id
    ir_dir.mkdir(parents=True, exist_ok=True)
    (ir_dir / "meshes").mkdir(exist_ok=True)
    (ir_dir / "textures").mkdir(exist_ok=True)

    scene = CityIRScene(
        city_id=city_id,
        tile_id=tile_id,
        level_name=level_name,
        origin_wgs84={
            "lat": float(cfg["origin_wgs84"]["lat"]),
            "lon": float(cfg["origin_wgs84"]["lon"]),
        },
        size_m=[float(v) for v in cfg.get("size_m", [600.0, 600.0])],
        seed=int(cfg.get("seed", 42)),
        style=str(cfg.get("style", f"{tile_id}_day")),
        lighting=_parse_lighting(cfg),
        materials=default_material_catalog(),
        cameras=_parse_cameras(cfg),
        references=list(cfg.get("references", [])),
    )

    # Apply any material overrides from YAML
    for mat_id, mat_raw in (cfg.get("materials") or {}).items():
        base = scene.materials.get(mat_id, MaterialSpec())
        for k, v in mat_raw.items():
            if hasattr(base, k):
                setattr(base, k, v)
        scene.materials[mat_id] = base

    # Run district-specific procedural builder
    builder_fn = get_district_builder(scene_key)
    builder_fn(cfg, scene, ir_dir)

    errors = scene.validate()
    if errors:
        raise ValueError(f"CityIR validation failed for {scene_key}:\n- " + "\n- ".join(errors))

    scene_path = ir_dir / "scene.json"
    scene_path.write_text(
        json.dumps(scene.to_dict(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    manifest = {
        "schema_version": scene.schema_version,
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "city_id": city_id,
        "tile_id": tile_id,
        "level_name": level_name,
        "ue_map_path": f"/Game/CityGen/Maps/{level_name}",
        "ue_project_path": str(UE_PROJECT_PATH),
        "config_path": str(config_path.relative_to(REPO_ROOT)) if config_path.is_relative_to(REPO_ROOT) else str(config_path),
        "config_snapshot": cfg,
        "seed": scene.seed,
        "style": scene.style,
        "counts": {
            "roads": len(scene.roads),
            "waterways": len(scene.waterways),
            "landmarks": len(scene.landmarks),
            "buildings": len(scene.buildings),
            "props": len(scene.props),
            "vegetation": len(scene.vegetation),
            "total_actors": len(scene.all_actors()),
            "custom_meshes": len(scene.custom_meshes),
            "textures": len(scene.textures),
            "materials": len(scene.materials),
            "cameras": len(scene.cameras),
        },
        "custom_meshes": [
            {"id": m.id, "obj_path": m.obj_path, "category": m.category, "source": m.source}
            for m in scene.custom_meshes
        ],
        "textures": [
            {"id": t.id, "path": t.path, "source": t.source}
            for t in scene.textures
        ],
        "cameras": [
            {
                "id": c.id,
                "kind": c.kind,
                "position_en_m": c.position_en_m,
                "height_above_surface_m": c.height_above_surface_m,
                "bearing_deg": c.bearing_deg,
                "pitch_deg": c.pitch_deg,
                "hfov_deg": c.hfov_deg,
                "focus_id": c.focus_id,
            }
            for c in scene.cameras
        ],
        "references": scene.references,
        "notes": scene.notes,
    }
    manifest_path = ir_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return scene, scene_path, manifest_path
