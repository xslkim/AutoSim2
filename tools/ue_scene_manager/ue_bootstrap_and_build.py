"""UE 5.9 Embedded Python Level Builder, Traffic Spawner & Real-Time Frame Benchmark.

Executed inside `UnrealEditor-Cmd.exe` with environment variable `AS2_UE_BUILD_PLAN`
pointing to the compiled build manifest JSON.

Capabilities:
  1. Creates self-contained MasterMaterials (`M_AS2_Opaque`, `M_AS2_Road`, `M_AS2_Emissive`,
     `M_AS2_ArchGlass`) in `/Game/CityGen/MasterMaterials/`.
  2. Builds pooled `MaterialInstanceConstant` assets (`/Game/CityGen/Materials/Pool/`) so
     all static meshes share static MICs (zero per-slot MID draw-call overhead!).
  3. Imports Nanite-enabled Opaque meshes + Non-Nanite Translucent Glass meshes + 15 GLB
     Traffic Participant models (`/Game/CityGen/Traffic/Vehicles/`).
  4. Creates & saves persistent `.umap` level (`/Game/CityGen/Maps/<DefaultMap>`) with:
     - Clean World Outliner folders (`01_DistrictCore`, `02_ContextAndSurround`,
       `03_PanoramaLayers`, `04_LightingAndSky`, `05_Traffic_HISM`, `06_Traffic_Dynamic`,
       `07_Cameras`)
     - HISM hardware-instanced vehicle/bike/pedestrian fleets
     - Movable articulated wheeled vehicles & multi-pose pedestrians + `SEQ_Traffic_Sim`
       LevelSequence animation!
  5. Optionally runs a warm multi-camera 1920x1080 rendering benchmark & exports PNG proofs +
     JSON performance telemetry (median ms, P95 ms, FPS, Nanite ratio, HISM count).
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import time
import traceback

import unreal as u

PLAN_PATH = Path(os.environ["AS2_UE_BUILD_PLAN"])
PLAN = json.loads(PLAN_PATH.read_bytes())
OUT_DIR = Path(PLAN["report_dir"])
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = OUT_DIR / "ue_build_progress.log"

actor_sys = u.get_editor_subsystem(u.EditorActorSubsystem)
level_sys = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor_sys = u.get_editor_subsystem(u.UnrealEditorSubsystem)
sms_sys = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
asset_lib = u.EditorAssetLibrary
mel = u.MaterialEditingLibrary
asset_tools = u.AssetToolsHelpers.get_asset_tools()

MANAGED_TAG = "AS2_MANAGED"
MASTER_DIR = "/Game/CityGen/MasterMaterials"
POOL_DIR = "/Game/CityGen/Materials/Pool"
TEX_DIR = "/Game/CityGen/Textures"
MESH_DIR = "/Game/CityGen/Meshes"
TRAFFIC_DIR = "/Game/CityGen/Traffic"
SEQ_DIR = "/Game/CityGen/Sequences"
PBR_DISK_DIR = Path(__file__).resolve().parents[2] / "outputs" / "wangjing_polish" / "pbr_textures"


def log(msg: str) -> None:
    u.log("[AS2_MANAGER] " + str(msg))
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")


def srgb_to_linear(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear(h: str) -> u.LinearColor:
    h = h.strip().lstrip("#")
    vals = [srgb_to_linear(int(h[i : i + 2], 16) / 255.0) for i in (0, 2, 4)]
    return u.LinearColor(vals[0], vals[1], vals[2], 1.0)


def ensure_pbr_textures() -> dict:
    """Import procedural PBR Albedo & Normal PNGs from `outputs/wangjing_polish/pbr_textures/`."""
    tex_map = {}
    if not PBR_DISK_DIR.is_dir():
        return tex_map
    pending = []
    png_files = sorted(PBR_DISK_DIR.glob("*.png"))
    for p in png_files:
        aname = "T_AS2_" + p.stem
        apath = f"{TEX_DIR}/{aname}"
        if not asset_lib.does_asset_exist(apath):
            t = u.AssetImportTask()
            t.filename = str(p)
            t.destination_name = aname
            t.destination_path = TEX_DIR
            t.replace_existing = False
            t.automated = True
            t.save = True
            pending.append(t)
    if pending:
        log(f"Importing {len(pending)} procedural PBR textures into {TEX_DIR}...")
        asset_tools.import_asset_tasks(pending)
    for p in png_files:
        aname = "T_AS2_" + p.stem
        apath = f"{TEX_DIR}/{aname}"
        tex = u.load_asset(apath)
        if tex is None:
            continue
        is_norm = p.stem.endswith("_normal")
        dirty = False
        if is_norm:
            if tex.get_editor_property("compression_settings") != u.TextureCompressionSettings.TC_NORMALMAP:
                tex.set_editor_property("compression_settings", u.TextureCompressionSettings.TC_NORMALMAP)
                dirty = True
            if bool(tex.get_editor_property("srgb")):
                tex.set_editor_property("srgb", False)
                dirty = True
        else:
            if not bool(tex.get_editor_property("srgb")):
                tex.set_editor_property("srgb", True)
                dirty = True
        if dirty:
            asset_lib.save_asset(apath, only_if_is_dirty=False)
        tex_map[p.stem] = tex
    return tex_map


def ensure_master_materials() -> dict:
    """Create or load lightweight + PBR-textured master materials inside the active UE project."""
    masters = {}

    def _build_textured_opaque(name: str) -> u.Material:
        path = f"{MASTER_DIR}/{name}"
        if asset_lib.does_asset_exist(path):
            mat = u.load_asset(path)
            if mat is not None:
                mel.delete_all_material_expressions(mat)
            else:
                mat = asset_tools.create_asset(name, MASTER_DIR, u.Material, u.MaterialFactoryNew())
        else:
            mat = asset_tools.create_asset(name, MASTER_DIR, u.Material, u.MaterialFactoryNew())
        mat.set_editor_property("two_sided", True)

        default_white = u.load_asset("/Engine/EngineResources/WhiteSquareTexture") or u.load_asset("/Engine/EngineResources/DefaultTexture")

        uv = mel.create_material_expression(mat, u.MaterialExpressionTextureCoordinate, -820, -180)
        tex = mel.create_material_expression(mat, u.MaterialExpressionTextureSampleParameter2D, -560, -280)
        tex.set_editor_property("parameter_name", "BaseTexture")
        if default_white is not None:
            tex.set_editor_property("texture", default_white)
        mel.connect_material_expressions(uv, "", tex, "UVs")

        bc = mel.create_material_expression(mat, u.MaterialExpressionVectorParameter, -560, -80)
        bc.set_editor_property("parameter_name", "BaseColor")
        bc.set_editor_property("default_value", u.LinearColor(0.55, 0.55, 0.55, 1.0))

        mul_bc = mel.create_material_expression(mat, u.MaterialExpressionMultiply, -250, -180)
        mel.connect_material_expressions(tex, "RGB", mul_bc, "A")
        mel.connect_material_expressions(bc, "RGB", mul_bc, "B")
        mel.connect_material_property(mul_bc, "", u.MaterialProperty.MP_BASE_COLOR)

        ro = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -560, 100)
        ro.set_editor_property("parameter_name", "Roughness")
        ro.set_editor_property("default_value", 0.72)
        lr_ro = mel.create_material_expression(mat, u.MaterialExpressionLinearInterpolate, -420, 200)
        lr_ro.set_editor_property("const_a", 1.16)
        lr_ro.set_editor_property("const_b", 0.84)
        mel.connect_material_expressions(tex, "G", lr_ro, "Alpha")
        mul_ro = mel.create_material_expression(mat, u.MaterialExpressionMultiply, -220, 130)
        mel.connect_material_expressions(ro, "", mul_ro, "A")
        mel.connect_material_expressions(lr_ro, "", mul_ro, "B")
        mel.connect_material_property(mul_ro, "", u.MaterialProperty.MP_ROUGHNESS)

        mt = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -420, 310)
        mt.set_editor_property("parameter_name", "Metallic")
        mt.set_editor_property("default_value", 0.0)
        mel.connect_material_property(mt, "", u.MaterialProperty.MP_METALLIC)

        lr_sp = mel.create_material_expression(mat, u.MaterialExpressionLinearInterpolate, -420, 410)
        lr_sp.set_editor_property("const_a", 0.36)
        lr_sp.set_editor_property("const_b", 0.56)
        mel.connect_material_expressions(tex, "R", lr_sp, "Alpha")
        mel.connect_material_property(lr_sp, "", u.MaterialProperty.MP_SPECULAR)

        # Keep MP_NORMAL unconnected so .OBJ geometric vertex normals (`vn = +Z` on roads & exact planar facade normals) are preserved 100%!
        mel.recompile_material(mat)
        asset_lib.save_asset(path, only_if_is_dirty=False)
        return mat

    def _build_glass_v2(name: str) -> u.Material:
        path = f"{MASTER_DIR}/{name}"
        if asset_lib.does_asset_exist(path):
            mat = u.load_asset(path)
            if mat is not None:
                mel.delete_all_material_expressions(mat)
            else:
                mat = asset_tools.create_asset(name, MASTER_DIR, u.Material, u.MaterialFactoryNew())
        else:
            mat = asset_tools.create_asset(name, MASTER_DIR, u.Material, u.MaterialFactoryNew())
        mat.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("two_sided", True)
        try:
            mat.set_editor_property("translucency_lighting_mode", u.TranslucencyLightingMode.TLM_SURFACE_FORWARD_SHADING)
        except Exception:
            mat.set_editor_property("translucency_lighting_mode", u.TranslucencyLightingMode.TLM_SURFACE)

        bc = mel.create_material_expression(mat, u.MaterialExpressionVectorParameter, -520, -220)
        bc.set_editor_property("parameter_name", "BaseColor")
        bc.set_editor_property("default_value", u.LinearColor(0.56, 0.72, 0.84, 1.0))
        mel.connect_material_property(bc, "RGB", u.MaterialProperty.MP_BASE_COLOR)

        ro = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -440, -60)
        ro.set_editor_property("parameter_name", "Roughness")
        ro.set_editor_property("default_value", 0.05)
        mel.connect_material_property(ro, "", u.MaterialProperty.MP_ROUGHNESS)

        mt = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -440, 30)
        mt.set_editor_property("parameter_name", "Metallic")
        mt.set_editor_property("default_value", 0.22)
        mel.connect_material_property(mt, "", u.MaterialProperty.MP_METALLIC)

        sp = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -440, 110)
        sp.set_editor_property("parameter_name", "Specular")
        sp.set_editor_property("default_value", 0.92)
        mel.connect_material_property(sp, "", u.MaterialProperty.MP_SPECULAR)

        ob = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -580, 220)
        ob.set_editor_property("parameter_name", "BaseOpacity")
        ob.set_editor_property("default_value", 0.34)
        oe = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -580, 310)
        oe.set_editor_property("parameter_name", "EdgeOpacity")
        oe.set_editor_property("default_value", 0.90)
        fr = mel.create_material_expression(mat, u.MaterialExpressionFresnel, -580, 400)
        fr.set_editor_property("exponent", 2.7)
        fr.set_editor_property("base_reflect_fraction", 0.14)
        lr = mel.create_material_expression(mat, u.MaterialExpressionLinearInterpolate, -300, 260)
        mel.connect_material_expressions(ob, "", lr, "A")
        mel.connect_material_expressions(oe, "", lr, "B")
        mel.connect_material_expressions(fr, "", lr, "Alpha")
        mel.connect_material_property(lr, "", u.MaterialProperty.MP_OPACITY)

        mel.recompile_material(mat)
        asset_lib.save_asset(path, only_if_is_dirty=False)
        return mat

    def _build_opaque(name: str, with_emissive: bool = False) -> u.Material:
        path = f"{MASTER_DIR}/{name}"
        if asset_lib.does_asset_exist(path):
            m = u.load_asset(path)
            if m is not None:
                return m
        mat = asset_tools.create_asset(name, MASTER_DIR, u.Material, u.MaterialFactoryNew())
        mat.set_editor_property("two_sided", True)

        bc = mel.create_material_expression(mat, u.MaterialExpressionVectorParameter, -460, -160)
        bc.set_editor_property("parameter_name", "BaseColor")
        bc.set_editor_property("default_value", u.LinearColor(0.55, 0.55, 0.55, 1.0))
        mel.connect_material_property(bc, "RGB", u.MaterialProperty.MP_BASE_COLOR)

        ro = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -420, 20)
        ro.set_editor_property("parameter_name", "Roughness")
        ro.set_editor_property("default_value", 0.72)
        mel.connect_material_property(ro, "", u.MaterialProperty.MP_ROUGHNESS)

        mt = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -420, 110)
        mt.set_editor_property("parameter_name", "Metallic")
        mt.set_editor_property("default_value", 0.0)
        mel.connect_material_property(mt, "", u.MaterialProperty.MP_METALLIC)

        sp = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -420, 200)
        sp.set_editor_property("parameter_name", "Specular")
        sp.set_editor_property("default_value", 0.45)
        mel.connect_material_property(sp, "", u.MaterialProperty.MP_SPECULAR)

        if with_emissive:
            ec = mel.create_material_expression(mat, u.MaterialExpressionVectorParameter, -480, 310)
            ec.set_editor_property("parameter_name", "EmissiveColor")
            ec.set_editor_property("default_value", u.LinearColor(1.0, 0.9, 0.7, 1.0))
            es = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -480, 460)
            es.set_editor_property("parameter_name", "EmissiveStrength")
            es.set_editor_property("default_value", 1.0)
            em = mel.create_material_expression(mat, u.MaterialExpressionMultiply, -220, 360)
            mel.connect_material_expressions(ec, "RGB", em, "A")
            mel.connect_material_expressions(es, "", em, "B")
            mel.connect_material_property(em, "", u.MaterialProperty.MP_EMISSIVE_COLOR)

        mel.recompile_material(mat)
        asset_lib.save_asset(path)
        return mat

    def _build_glass(name: str) -> u.Material:
        path = f"{MASTER_DIR}/{name}"
        if asset_lib.does_asset_exist(path):
            m = u.load_asset(path)
            if m is not None:
                return m
        mat = asset_tools.create_asset(name, MASTER_DIR, u.Material, u.MaterialFactoryNew())
        mat.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("two_sided", True)
        try:
            mat.set_editor_property("translucency_lighting_mode", u.TranslucencyLightingMode.TLM_SURFACE_FORWARD_SHADING)
        except Exception:
            mat.set_editor_property("translucency_lighting_mode", u.TranslucencyLightingMode.TLM_SURFACE)

        bc = mel.create_material_expression(mat, u.MaterialExpressionVectorParameter, -480, -180)
        bc.set_editor_property("parameter_name", "BaseColor")
        bc.set_editor_property("default_value", u.LinearColor(0.22, 0.32, 0.38, 1.0))
        mel.connect_material_property(bc, "RGB", u.MaterialProperty.MP_BASE_COLOR)

        ro = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -420, -20)
        ro.set_editor_property("parameter_name", "Roughness")
        ro.set_editor_property("default_value", 0.08)
        mel.connect_material_property(ro, "", u.MaterialProperty.MP_ROUGHNESS)

        mt = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -420, 70)
        mt.set_editor_property("parameter_name", "Metallic")
        mt.set_editor_property("default_value", 0.15)
        mel.connect_material_property(mt, "", u.MaterialProperty.MP_METALLIC)

        ob = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -560, 180)
        ob.set_editor_property("parameter_name", "BaseOpacity")
        ob.set_editor_property("default_value", 0.48)
        oe = mel.create_material_expression(mat, u.MaterialExpressionScalarParameter, -560, 270)
        oe.set_editor_property("parameter_name", "EdgeOpacity")
        oe.set_editor_property("default_value", 0.88)
        fr = mel.create_material_expression(mat, u.MaterialExpressionFresnel, -560, 360)
        fr.set_editor_property("exponent", 3.2)
        fr.set_editor_property("base_reflect_fraction", 0.08)
        lr = mel.create_material_expression(mat, u.MaterialExpressionLinearInterpolate, -300, 230)
        mel.connect_material_expressions(ob, "", lr, "A")
        mel.connect_material_expressions(oe, "", lr, "B")
        mel.connect_material_expressions(fr, "", lr, "Alpha")
        mel.connect_material_property(lr, "", u.MaterialProperty.MP_OPACITY)

        mel.recompile_material(mat)
        asset_lib.save_asset(path)
        return mat

    masters["opaque"] = _build_opaque("M_AS2_Opaque", with_emissive=False)
    masters["road"] = _build_opaque("M_AS2_Road", with_emissive=False)
    masters["emissive"] = _build_opaque("M_AS2_Emissive", with_emissive=True)
    masters["glass"] = _build_glass("M_AS2_ArchGlass")
    masters["textured_opaque"] = _build_textured_opaque("M_AS2_TexturedOpaque_V2")
    masters["glass_v2"] = _build_glass_v2("M_AS2_ArchGlass_V2")
    return masters


def ensure_pooled_mic(spec: dict, masters: dict, cache: dict, tex_assets: dict | None = None) -> u.MaterialInterface:
    """Create or load a deduplicated MaterialInstanceConstant asset in /Game/CityGen/Materials/Pool/."""
    pid = spec["pool_id"]
    if pid in cache:
        return cache[pid]
    asset_path = f"{POOL_DIR}/{pid}"
    if asset_lib.does_asset_exist(asset_path):
        loaded = u.load_asset(asset_path)
        if loaded is not None:
            cache[pid] = loaded
            return loaded

    tex_assets = tex_assets or {}
    fam = spec.get("family", "opaque")
    tex_key = str(spec.get("tex_key", "") or "")
    use_tex_opaque = fam in ("opaque", "road") and tex_key and f"{tex_key}_albedo" in tex_assets
    use_glass_v2 = fam == "glass" and ("glass_v2" in masters)

    if use_tex_opaque:
        parent = masters["textured_opaque"]
    elif use_glass_v2:
        parent = masters["glass_v2"]
    else:
        parent = masters.get(fam, masters["opaque"])

    mic = asset_tools.create_asset(pid, POOL_DIR, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mic, parent)

    col = u.LinearColor(*[srgb_to_linear(v) for v in spec["color"][:3]], 1.0)
    mel.set_material_instance_vector_parameter_value(mic, "BaseColor", col, u.MaterialParameterAssociation.GLOBAL_PARAMETER)
    mel.set_material_instance_scalar_parameter_value(mic, "Roughness", float(spec["rough"]), u.MaterialParameterAssociation.GLOBAL_PARAMETER)
    mel.set_material_instance_scalar_parameter_value(mic, "Metallic", float(spec["metal"]), u.MaterialParameterAssociation.GLOBAL_PARAMETER)

    if use_tex_opaque:
        mel.set_material_instance_texture_parameter_value(
            mic, "BaseTexture", tex_assets[f"{tex_key}_albedo"], u.MaterialParameterAssociation.GLOBAL_PARAMETER
        )
    elif fam == "glass":
        mel.set_material_instance_scalar_parameter_value(mic, "BaseOpacity", float(spec.get("opacity", 0.35)), u.MaterialParameterAssociation.GLOBAL_PARAMETER)
        mel.set_material_instance_scalar_parameter_value(mic, "EdgeOpacity", float(spec.get("edge_opacity", 0.88)), u.MaterialParameterAssociation.GLOBAL_PARAMETER)
    elif fam == "emissive":
        mel.set_material_instance_vector_parameter_value(mic, "EmissiveColor", col, u.MaterialParameterAssociation.GLOBAL_PARAMETER)
        mel.set_material_instance_scalar_parameter_value(mic, "EmissiveStrength", min(float(spec.get("emit", 1.0)), 3.0), u.MaterialParameterAssociation.GLOBAL_PARAMETER)

    mel.update_material_instance(mic)
    asset_lib.save_asset(asset_path)
    cache[pid] = mic
    return mic


def import_and_configure_scene_meshes(mesh_records: list, masters: dict, mic_cache: dict, tex_assets: dict | None = None) -> dict:
    """Batch-import missing OBJ chunks, enforce Nanite/Non-Nanite + DF rules, and bind static MICs."""
    pending = []
    for row in mesh_records:
        asset_name = "SM_" + row["id"]
        asset_path = f"{MESH_DIR}/{asset_name}"
        if asset_lib.does_asset_exist(asset_path):
            continue
        task = u.AssetImportTask()
        task.filename = row["obj_path"]
        task.destination_name = asset_name
        task.destination_path = MESH_DIR
        task.replace_existing = False
        task.automated = True
        task.save = True
        pending.append(task)

    if pending:
        log(f"Importing {len(pending)} new OBJ static meshes in slices...")
        for i in range(0, len(pending), 28):
            asset_tools.import_asset_tasks(pending[i : i + 28])
            u.SystemLibrary.collect_garbage()

    loaded_meshes = {}
    for row in mesh_records:
        asset_name = "SM_" + row["id"]
        asset_path = f"{MESH_DIR}/{asset_name}"
        sm = u.load_asset(asset_path)
        if not sm:
            raise RuntimeError(f"Failed to load imported StaticMesh: {asset_path}")

        dirty = False
        want_nanite = bool(row.get("nanite", True))
        ns = sms_sys.get_nanite_settings(sm)
        if bool(ns.enabled) != want_nanite:
            ns.enabled = want_nanite
            sms_sys.set_nanite_settings(sm, ns, apply_changes=True)
            dirty = True

        # Assign pooled MaterialInstanceConstants directly on the StaticMesh slots!
        static_mats = sm.static_materials
        for idx, smat in enumerate(static_mats):
            sname = str(smat.material_slot_name).lower()
            try:
                iname = str(smat.get_editor_property("imported_material_slot_name")).lower()
            except Exception:
                iname = sname
            mspec = row["materials"].get(sname) or row["materials"].get(iname)
            if mspec is not None:
                mic = ensure_pooled_mic(mspec, masters, mic_cache, tex_assets=tex_assets)
                if sm.get_material(idx) != mic:
                    sm.set_material(idx, mic)
                    dirty = True

        if dirty:
            asset_lib.save_asset(asset_path, only_if_is_dirty=False)
        loaded_meshes[row["id"]] = sm

    if hasattr(u, "AssetCompilingManager"):
        u.AssetCompilingManager.get().finish_all_compilation()
    return loaded_meshes


def ensure_traffic_glb_models(needed_models: set) -> dict:
    """Import required GLB traffic models into /Game/CityGen/Traffic/Vehicles/<model>/ once."""
    veh_dir = Path(PLAN["vehicles_dir"])
    catalog = {}
    for model_name in sorted(needed_models):
        dst = f"{TRAFFIC_DIR}/Vehicles/{model_name.replace('-', '_')}"
        if not asset_lib.does_directory_exist(dst):
            glb = veh_dir / f"{model_name}.glb"
            if not glb.exists():
                continue
            t = u.AssetImportTask()
            t.filename = str(glb)
            t.destination_path = dst
            t.automated = True
            t.replace_existing = False
            t.save = True
            asset_tools.import_asset_tasks([t])

        parts = {}
        for p in asset_lib.list_assets(dst, recursive=True):
            obj = u.load_asset(p)
            if not isinstance(obj, u.StaticMesh):
                continue
            m = re.search(r"AS2(P[0-9]+|W[FR][LR]?)", obj.get_name())
            if not m:
                continue
            ns = sms_sys.get_nanite_settings(obj)
            if ns.enabled:
                ns.enabled = False
                sms_sys.set_nanite_settings(obj, ns, apply_changes=True)
                asset_lib.save_asset(p, only_if_is_dirty=False)
            slots = [str(sm.material_slot_name) for sm in obj.static_materials]
            parts[m.group(1)] = {"mesh": obj, "slots": slots}
        if parts:
            catalog[model_name] = parts
    return catalog


def get_paint_mic(paint_hex: str, masters: dict, mic_cache: dict, glass: bool = False) -> u.MaterialInterface:
    if glass:
        spec = {
            "pool_id": "MI_Vehicle_Glass",
            "family": "glass",
            "color": [0.18, 0.26, 0.30],
            "rough": 0.10,
            "metal": 0.10,
            "emit": 0.0,
            "opacity": 0.44,
            "edge_opacity": 0.86,
        }
        return ensure_pooled_mic(spec, masters, mic_cache)
    h = paint_hex.strip().lstrip("#").lower()
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    spec = {
        "pool_id": f"MI_CarPaint_{h}",
        "family": "opaque",
        "color": rgb,
        "rough": 0.24,
        "metal": 0.32,
        "emit": 0.0,
    }
    return ensure_pooled_mic(spec, masters, mic_cache)


def apply_vehicle_materials(comp: u.PrimitiveComponent, slots: list, paint_hex: str, masters: dict, mic_cache: dict) -> None:
    paint_mic = get_paint_mic(paint_hex, masters, mic_cache, glass=False)
    roof_mic = get_paint_mic("e2e2df", masters, mic_cache, glass=False)
    glass_mic = get_paint_mic(paint_hex, masters, mic_cache, glass=True)
    lamp_spec = {
        "pool_id": "MI_TailLamp_Red",
        "family": "emissive",
        "color": [0.78, 0.10, 0.10],
        "rough": 0.18,
        "metal": 0.10,
        "emit": 1.25,
    }
    lamp_mic = ensure_pooled_mic(lamp_spec, masters, mic_cache)

    for idx, sname in enumerate(slots):
        if sname in ("paint", "paint_body"):
            comp.set_material(idx, paint_mic)
        elif sname in ("roof_paint", "roof_paint_body"):
            comp.set_material(idx, roof_mic if paint_hex in ("297ab3", "e2e2df") else paint_mic)
        elif sname == "glass":
            comp.set_material(idx, glass_mic)
        elif sname in ("lamp_red_body", "lamp_red_inner_body", "light_rear", "light_rear_body"):
            comp.set_material(idx, lamp_mic)


def _configure_post_process_settings(pps: u.PostProcessSettings, ev: float, lumen_dist: float) -> u.PostProcessSettings:
    pps.set_editor_property("override_dynamic_global_illumination_method", True)
    pps.set_editor_property("dynamic_global_illumination_method", u.DynamicGlobalIlluminationMethod.LUMEN)
    pps.set_editor_property("override_reflection_method", True)
    pps.set_editor_property("reflection_method", u.ReflectionMethod.LUMEN)
    pps.set_editor_property("override_auto_exposure_method", True)
    pps.set_editor_property("auto_exposure_method", u.AutoExposureMethod.AEM_BASIC)
    pps.set_editor_property("override_auto_exposure_min_brightness", True)
    pps.set_editor_property("auto_exposure_min_brightness", 1.0)
    pps.set_editor_property("override_auto_exposure_max_brightness", True)
    pps.set_editor_property("auto_exposure_max_brightness", 1.0)
    pps.set_editor_property("override_auto_exposure_bias", True)
    pps.set_editor_property("auto_exposure_bias", -0.32 + ev)
    pps.set_editor_property("override_bloom_intensity", True)
    pps.set_editor_property("bloom_intensity", 0.12)
    pps.set_editor_property("override_vignette_intensity", True)
    pps.set_editor_property("vignette_intensity", 0.08)
    for lk, lv in (
        ("lumen_scene_view_distance", float(lumen_dist)),
        ("lumen_reflection_quality", 1.5),
        ("lumen_scene_lighting_quality", 1.5),
    ):
        try:
            pps.set_editor_property("override_" + lk, True)
            pps.set_editor_property(lk, lv)
        except Exception:
            pass
    return pps


def setup_lighting_and_atmosphere(sun_cfg: dict) -> tuple:
    az = float(sun_cfg.get("azimuth_deg", 155.0))
    el = float(sun_cfg.get("elevation_deg", 30.0))
    ev = float(sun_cfg.get("exposure_ev", 0.06))
    fog_d = float(sun_cfg.get("fog_density", 0.014))
    lumen_dist = float(PLAN["optimization"].get("lumen_scene_view_distance", 28000.0))

    sun = actor_sys.spawn_actor_from_class(
        u.DirectionalLight, u.Vector(0, 0, 5000), u.Rotator(pitch=-el, yaw=az + 90.0, roll=0.0)
    )
    sun.set_actor_label("AS2_SunLight")
    sun.set_folder_path("04_LightingAndSky")
    sun.tags = [MANAGED_TAG]
    lc = sun.light_component
    lc.set_mobility(u.ComponentMobility.MOVABLE)
    lc.set_intensity(12.8)
    lc.set_light_color(u.LinearColor(1.0, srgb_to_linear(0.93), srgb_to_linear(0.85), 1.0))
    lc.set_editor_property("atmosphere_sun_light", True)
    lc.set_editor_property("light_source_angle", 1.25)

    for idx, yaw_off in enumerate((210.0, -30.0), start=1):
        fill = actor_sys.spawn_actor_from_class(
            u.DirectionalLight, u.Vector(0, 0, 4800), u.Rotator(pitch=-38.0, yaw=az + yaw_off, roll=0.0)
        )
        fill.set_actor_label(f"AS2_SkyFillLight_{idx}")
        fill.set_folder_path("04_LightingAndSky")
        fill.tags = [MANAGED_TAG]
        flc = fill.light_component
        flc.set_mobility(u.ComponentMobility.MOVABLE)
        flc.set_cast_shadows(False)
        flc.set_editor_property("atmosphere_sun_light", False)
        flc.set_intensity(0.42)
        flc.set_light_color(u.LinearColor(0.66, 0.80, 0.99, 1.0))

    bounce = actor_sys.spawn_actor_from_class(
        u.DirectionalLight, u.Vector(0, 0, 4600), u.Rotator(pitch=68.0, yaw=az + 90.0, roll=0.0)
    )
    bounce.set_actor_label("AS2_GroundBounceLight")
    bounce.set_folder_path("04_LightingAndSky")
    bounce.tags = [MANAGED_TAG]
    blc = bounce.light_component
    blc.set_mobility(u.ComponentMobility.MOVABLE)
    blc.set_cast_shadows(False)
    blc.set_editor_property("atmosphere_sun_light", False)
    blc.set_intensity(0.35)
    blc.set_light_color(u.LinearColor(0.88, 0.86, 0.82, 1.0))

    atmo = actor_sys.spawn_actor_from_class(u.SkyAtmosphere, u.Vector(0, 0, 0))
    atmo.set_actor_label("AS2_SkyAtmosphere")
    atmo.set_folder_path("04_LightingAndSky")
    atmo.tags = [MANAGED_TAG]
    try:
        sac = atmo.get_component_by_class(u.SkyAtmosphereComponent)
        if sac is not None:
            sac.set_sky_luminance_factor(u.LinearColor(1.75, 1.95, 2.20, 1.0))
            sac.set_mie_scattering_scale(0.011)
            sac.set_mie_anisotropy(0.76)
            sac.set_rayleigh_scattering_scale(0.036)
    except Exception:
        pass

    try:
        cloud = actor_sys.spawn_actor_from_class(u.VolumetricCloud, u.Vector(0, 0, 0))
        if cloud:
            cloud.set_actor_label("AS2_VolumetricCloud")
            cloud.set_folder_path("04_LightingAndSky")
            cloud.tags = [MANAGED_TAG]
    except Exception:
        pass

    sky = actor_sys.spawn_actor_from_class(u.SkyLight, u.Vector(0, 0, 1000))
    sky.set_actor_label("AS2_SkyLight")
    sky.set_folder_path("04_LightingAndSky")
    sky.tags = [MANAGED_TAG]
    skc = sky.light_component
    skc.set_mobility(u.ComponentMobility.MOVABLE)
    skc.set_editor_property("real_time_capture", False)
    try:
        skc.set_editor_property("lower_hemisphere_is_black", False)
    except Exception:
        pass
    skc.set_intensity(2.05)

    fog = actor_sys.spawn_actor_from_class(u.ExponentialHeightFog, u.Vector(0, 0, 150))
    fog.set_actor_label("AS2_HeightFog")
    fog.set_folder_path("04_LightingAndSky")
    fog.tags = [MANAGED_TAG]
    fc = fog.component
    fc.set_fog_density(fog_d)
    try:
        fc.set_start_distance(5200.0)
    except Exception:
        pass

    ppv = actor_sys.spawn_actor_from_class(u.PostProcessVolume, u.Vector(0, 0, 0))
    ppv.set_actor_label("AS2_GlobalPostProcess")
    ppv.set_folder_path("04_LightingAndSky")
    ppv.tags = [MANAGED_TAG]
    ppv.unbound = True
    pps = _configure_post_process_settings(ppv.get_editor_property("settings"), ev, lumen_dist)
    ppv.set_editor_property("settings", pps)

    # Continuous urban horizon ground plane (z = -0.45 m) so no sky void ever appears between parcels
    plane_mesh = u.load_asset("/Engine/BasicShapes/Plane")
    if plane_mesh is not None:
        skirt = actor_sys.spawn_actor_from_class(
            u.StaticMeshActor, u.Vector(0.0, 0.0, -45.0), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0)
        )
        skirt.set_actor_label("AS2_HorizonGroundSkirt")
        skirt.set_folder_path("04_LightingAndSky")
        skirt.tags = [MANAGED_TAG]
        skirt.set_actor_scale3d(u.Vector(3600.0, 3600.0, 1.0))
        skirt.static_mesh_component.set_mobility(u.ComponentMobility.STATIC)
        skirt.static_mesh_component.set_static_mesh(plane_mesh)
        skirt.static_mesh_component.set_cast_shadow(False)
        skirt.static_mesh_component.set_editor_property("affect_distance_field_lighting", False)

    return sun, sky, ppv, ev, lumen_dist


def spawn_traffic_participants(traffic_plan: dict, origin: list, masters: dict, mic_cache: dict) -> dict:
    actors_list = traffic_plan.get("actors", [])
    if not actors_list:
        return {"hism_components": 0, "hism_instances": 0, "dynamic_actors": 0, "sequence": None}

    needed_models = {a["model"] for a in actors_list}
    fleet_specs = PLAN["fleet_specs"]
    veh_catalog = ensure_traffic_glb_models(needed_models)

    cull_cm = float(PLAN["optimization"].get("traffic_cull_m", 650.0)) * 100.0
    if PLAN["mode"] in ("panorama", "hybrid") and cull_cm < 450000.0:
        cull_cm = 450000.0

    # 1. HISM Hardware Instancing for all non-dynamic traffic participants (body + wheels!)
    hism_buckets = {}  # (model, part_key, paint_hex) -> list[u.Transform]
    dynamic_entries = []

    for a in actors_list:
        mname = a["model"]
        if mname not in veh_catalog:
            continue
        if a.get("dynamic"):
            dynamic_entries.append(a)
            continue

        x = (a["enu"][0] - origin[0]) * 100.0
        y = -(a["enu"][1] - origin[1]) * 100.0
        z = (a["enu"][2] - origin[2]) * 100.0
        yaw_ue = -float(a["yaw_deg"])
        yaw_rad = math.radians(yaw_ue)
        cy, sy_v = math.cos(yaw_rad), math.sin(yaw_rad)

        pose_key = f"P{int(a.get('pose', 0)):02d}"
        if pose_key not in veh_catalog[mname]:
            pose_key = "P00"
        paint = a["paint"]
        b_key = (mname, pose_key, paint)
        hism_buckets.setdefault(b_key, []).append(
            u.Transform(location=u.Vector(x, y, z), rotation=u.Rotator(pitch=0.0, yaw=yaw_ue, roll=0.0), scale=u.Vector(1, 1, 1))
        )

        for w_key, w_off in fleet_specs[mname].get("wheels", {}).items():
            if w_key not in veh_catalog[mname]:
                continue
            wx_l, wy_l, wz_l = float(w_off[0]) * 100.0, float(w_off[1]) * 100.0, float(w_off[2]) * 100.0
            wx = x + wx_l * cy - wy_l * sy_v
            wy = y + wx_l * sy_v + wy_l * cy
            wz = z + wz_l
            wk = (mname, w_key, "wheel")
            hism_buckets.setdefault(wk, []).append(
                u.Transform(location=u.Vector(wx, wy, wz), rotation=u.Rotator(pitch=0.0, yaw=yaw_ue, roll=0.0), scale=u.Vector(1, 1, 1))
            )

    subobj_sys = u.get_engine_subsystem(u.SubobjectDataSubsystem)
    subobj_lib = u.SubobjectDataBlueprintFunctionLibrary
    hism_comp_cnt = 0
    hism_inst_cnt = 0

    for (mname, part_key, paint), xforms in sorted(hism_buckets.items()):
        part_info = veh_catalog[mname][part_key]
        host = actor_sys.spawn_actor_from_class(
            u.StaticMeshActor, u.Vector(0, 0, 0), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0)
        )
        host.set_actor_label(f"HISM_{mname}_{part_key}_{paint}")
        host.set_folder_path("05_Traffic_HISM")
        host.tags = [MANAGED_TAG, "AS2_TRAFFIC_HISM"]
        host.static_mesh_component.set_mobility(u.ComponentMobility.STATIC)

        handles = subobj_sys.k2_gather_subobject_data_for_instance(host)
        new_handle, _ = subobj_sys.add_new_subobject(
            u.AddNewSubobjectParams(
                parent_handle=handles[0],
                new_class=u.HierarchicalInstancedStaticMeshComponent,
                blueprint_context=None,
            )
        )
        hism = subobj_lib.get_object(subobj_lib.get_data(new_handle))
        hism.set_mobility(u.ComponentMobility.STATIC)
        hism.set_static_mesh(part_info["mesh"])
        hism.set_editor_property("instance_end_cull_distance", int(cull_cm))
        hism.set_cast_shadow(PLAN["mode"] == "district")
        if part_key.startswith("P"):
            apply_vehicle_materials(hism, part_info["slots"], paint, masters, mic_cache)
        hism.add_instances(xforms, False, True)
        hism_comp_cnt += 1
        hism_inst_cnt += len(xforms)

    # 2. Dynamic Wheeled & Multi-Pose Hero Traffic + LevelSequence `/Game/CityGen/Sequences/SEQ_Traffic_Sim`
    seq_asset_path = None
    dyn_spawned = 0
    if dynamic_entries:
        seq_name = "SEQ_Traffic_Sim"
        seq_full = f"{SEQ_DIR}/{seq_name}"
        if asset_lib.does_asset_exist(seq_full):
            asset_lib.delete_asset(seq_full)
        seq = asset_tools.create_asset(seq_name, SEQ_DIR, u.LevelSequence, u.LevelSequenceFactoryNew())
        seq.set_display_rate(u.FrameRate(30, 1))
        seq.set_playback_start(0)
        seq.set_playback_end(180)  # 6.0s at 30 FPS

        rule = u.AttachmentRule.KEEP_RELATIVE
        linear = u.MovieSceneKeyInterpolation.LINEAR

        for a in dynamic_entries:
            mname = a["model"]
            vparts = veh_catalog[mname]
            pose_key = f"P{int(a.get('pose', 0)):02d}"
            if pose_key not in vparts:
                pose_key = "P00"

            x0 = (a["enu"][0] - origin[0]) * 100.0
            y0 = -(a["enu"][1] - origin[1]) * 100.0
            z0 = (a["enu"][2] - origin[2]) * 100.0
            yaw0 = -float(a["yaw_deg"])

            body = actor_sys.spawn_actor_from_class(
                u.StaticMeshActor, u.Vector(x0, y0, z0), u.Rotator(pitch=0.0, yaw=yaw0, roll=0.0)
            )
            body.set_actor_label(a["id"])
            body.set_folder_path("06_Traffic_Dynamic")
            body.tags = [MANAGED_TAG, "AS2_TRAFFIC_DYN"]
            bc = body.static_mesh_component
            bc.set_mobility(u.ComponentMobility.MOVABLE)
            bc.set_static_mesh(vparts[pose_key]["mesh"])
            bc.set_editor_property("ld_max_draw_distance", cull_cm)
            apply_vehicle_materials(bc, vparts[pose_key]["slots"], a["paint"], masters, mic_cache)
            dyn_spawned += 1

            wheels = []
            for w_key, w_off in fleet_specs[mname].get("wheels", {}).items():
                if w_key not in vparts:
                    continue
                wh = actor_sys.spawn_actor_from_class(u.StaticMeshActor, u.Vector(x0, y0, z0))
                wh.set_actor_label(f"{a['id']}_{w_key}")
                wh.set_folder_path("06_Traffic_Dynamic")
                wh.tags = [MANAGED_TAG, "AS2_TRAFFIC_DYN"]
                wh.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
                wh.static_mesh_component.set_static_mesh(vparts[w_key]["mesh"])
                wh.static_mesh_component.set_editor_property("ld_max_draw_distance", cull_cm)
                wh.attach_to_actor(body, "None", rule, rule, rule, False)
                wh.set_actor_relative_location(u.Vector(*[float(c) * 100.0 for c in w_off]), False, False)
                wheels.append((wh, max(0.22, float(w_off[2])), w_off))

            if a.get("keyframes"):
                sec = seq.add_possessable(body).add_track(u.MovieScene3DTransformTrack).add_section()
                sec.set_range(0, 181)
                chs = sec.get_channels_by_type(u.MovieSceneScriptingDoubleChannel)
                for ch, dv in zip(chs, (x0, y0, z0, 0.0, 0.0, yaw0, 1.0, 1.0, 1.0)):
                    ch.set_default(dv)
                for kf in a["keyframes"]:
                    fn = u.FrameNumber(int(round(kf["t"] * 30.0)))
                    kx = (kf["enu"][0] - origin[0]) * 100.0
                    ky = -(kf["enu"][1] - origin[1]) * 100.0
                    kz = (kf["enu"][2] - origin[2]) * 100.0
                    kyaw = -float(kf["yaw_deg"])
                    chs[0].add_key(fn, kx, interpolation=linear)
                    chs[1].add_key(fn, ky, interpolation=linear)
                    chs[2].add_key(fn, kz, interpolation=linear)
                    chs[5].add_key(fn, kyaw, interpolation=linear)

                for wh, radius_m, w_off in wheels:
                    wsec = seq.add_possessable(wh).add_track(u.MovieScene3DTransformTrack).add_section()
                    wsec.set_range(0, 181)
                    wchs = wsec.get_channels_by_type(u.MovieSceneScriptingDoubleChannel)
                    for ch, dv in zip(wchs, (w_off[0] * 100.0, w_off[1] * 100.0, w_off[2] * 100.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0)):
                        ch.set_default(dv)
                    for kf in a["keyframes"]:
                        fn = u.FrameNumber(int(round(kf["t"] * 30.0)))
                        wpitch = -math.degrees(float(kf["travel_m"]) / radius_m)
                        wchs[4].add_key(fn, wpitch, interpolation=linear)

        asset_lib.save_asset(seq_full, only_if_is_dirty=False)
        seq_asset_path = seq_full

    return {
        "hism_components": hism_comp_cnt,
        "hism_instances": hism_inst_cnt,
        "dynamic_actors": dyn_spawned,
        "sequence": seq_asset_path,
    }


def spawn_registered_cameras(cameras: list, origin: list) -> list:
    cam_specs = []
    for c in cameras:
        ex, ey, ez = [(float(m) - float(o)) * 100.0 for m, o in zip(c["eye"], origin)]
        tx, ty, tz = [(float(m) - float(o)) * 100.0 for m, o in zip(c["target"], origin)]
        ue_loc = u.Vector(ex, -ey, ez)
        dx, dy, dz = float(c["target"][0]) - float(c["eye"][0]), float(c["target"][1]) - float(c["eye"][1]), float(c["target"][2]) - float(c["eye"][2])
        yaw = math.degrees(math.atan2(dx, dy)) - 90.0
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        ue_rot = u.Rotator(pitch=pitch, yaw=yaw, roll=0.0)

        cam = actor_sys.spawn_actor_from_class(u.CameraActor, ue_loc, ue_rot)
        cam.set_actor_label("CAM_" + c["id"])
        cam.set_folder_path("07_Cameras")
        cam.tags = [MANAGED_TAG, "AS2_CAMERA"]
        cc = cam.camera_component
        cc.set_editor_property("field_of_view", float(c.get("hfov", 75.0)))
        cc.set_editor_property("aspect_ratio", 16.0 / 9.0)
        cc.set_editor_property("constrain_aspect_ratio", True)

        cam_specs.append({"id": c["id"], "title": c.get("title", c["id"]), "loc": ue_loc, "rot": ue_rot, "hfov": float(c.get("hfov", 75.0))})
    return cam_specs


def run_generator():
    t_start = time.monotonic()
    world = editor_sys.get_editor_world()
    log(f"Starting build for project={PLAN['project_name']} on UE {u.SystemLibrary.get_engine_version()}")

    # Apply active optimization CVars immediately in editor session
    opt = PLAN["optimization"]
    cvars = [
        f"r.Shadow.Virtual.MaxPhysicalPages {opt['vsm_max_physical_pages']}",
        f"r.Shadow.Virtual.ResolutionLodBiasDirectional {opt['vsm_lod_bias']}",
        "r.Shadow.Virtual.NonNanite.IncludeInCoarsePages 1",
        f"r.ScreenPercentage {opt['screen_percentage']}",
        f"r.Nanite.MaxPixelsPerEdge {opt['nanite_max_pixels_per_edge']}",
        f"r.Lumen.ScreenProbeGather.Temporal.MaxFramesAccumulated {opt['lumen_temporal_frames']}",
        f"r.SSR.Quality {opt['ssr_quality']}",
        "r.MotionBlurQuality 0",
        "t.MaxFPS 0",
        "r.VSync 0",
    ]
    for cv in cvars:
        u.SystemLibrary.execute_console_command(world, cv)

    tex_assets = ensure_pbr_textures()
    masters = ensure_master_materials()
    mic_cache = {}
    loaded_meshes = import_and_configure_scene_meshes(PLAN["meshes"], masters, mic_cache, tex_assets=tex_assets)
    log(f"Prepared {len(loaded_meshes)} scene static meshes, {len(tex_assets)} PBR textures & {len(mic_cache)} pooled MaterialInstanceConstants")

    # Create or reload persistent startup map
    map_pkg = f"/Game/CityGen/Maps/{PLAN['default_map']}"
    if asset_lib.does_asset_exist(map_pkg):
        level_sys.load_level(map_pkg)
        for act in list(actor_sys.get_all_level_actors()):
            if MANAGED_TAG in [str(t) for t in act.tags]:
                actor_sys.destroy_actor(act)
    else:
        level_sys.new_level(map_pkg)

    world = editor_sys.get_editor_world()
    origin = PLAN["origin_enu_m"]
    sun, sky, ppv, ev_bias, lumen_dist = setup_lighting_and_atmosphere(PLAN["sun"])

    # Spawn optimized scene static mesh actors
    show_baked_traffic = bool(PLAN.get("show_baked_parcel_traffic", False))
    nanite_tris = 0
    glass_tris = 0
    spawned_mesh_actors = 0

    for row in PLAN["meshes"]:
        role = row.get("role", "core")
        if role == "baked_traffic" and not show_baked_traffic:
            continue
        act = actor_sys.spawn_actor_from_class(
            u.StaticMeshActor, u.Vector(0, 0, 0), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0)
        )
        act.set_actor_label(row["id"])
        if role.startswith("panorama"):
            folder = "03_PanoramaLayers"
        elif role.startswith(("context", "surround")):
            folder = "02_ContextAndSurround"
        else:
            folder = "01_DistrictCore"
        act.set_folder_path(folder)
        act.tags = [MANAGED_TAG, f"AS2_ROLE:{role}"]

        smc = act.static_mesh_component
        smc.set_mobility(u.ComponentMobility.STATIC)
        smc.set_static_mesh(loaded_meshes[row["id"]])
        smc.set_cast_shadow(bool(row.get("cast_shadow", True)))
        smc.set_editor_property("affect_distance_field_lighting", bool(row.get("affect_df", True)))
        max_dd = float(row.get("max_draw_distance_cm", 0.0))
        if max_dd > 0.0:
            smc.set_editor_property("ld_max_draw_distance", max_dd)

        if row.get("nanite", True):
            nanite_tris += int(row.get("triangles", 0))
        else:
            glass_tris += int(row.get("triangles", 0))
        spawned_mesh_actors += 1

    # Spawn HISM + Dynamic Traffic Participants
    t_stats = spawn_traffic_participants(PLAN["traffic_plan"], origin, masters, mic_cache)
    cam_specs = spawn_registered_cameras(PLAN["cameras"], origin)

    # Settle sky capture & save persistent .umap level!
    for _ in range(12):
        yield
    sky.light_component.recapture_sky()
    for _ in range(8):
        yield

    saved_ok = level_sys.save_current_level()
    try:
        u.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    except Exception:
        pass
    log(f"Saved persistent map {map_pkg} (ok={saved_ok})")

    bench_results = []
    if PLAN.get("run_benchmark", True) and cam_specs:
        w_px = int(PLAN.get("bench_width", 1920))
        h_px = int(round(w_px * 9.0 / 16.0))
        warmup_n = int(PLAN.get("bench_warmup", 48))
        measure_n = int(PLAN.get("bench_frames", 60))

        for cspec in cam_specs:
            rt = u.RenderingLibrary.create_render_target2d(
                world, w_px, h_px, u.TextureRenderTargetFormat.RTF_RGBA8_SRGB
            )
            cap = actor_sys.spawn_actor_from_class(u.SceneCapture2D, cspec["loc"], cspec["rot"])
            cc = cap.capture_component2d
            cc.texture_target = rt
            cc.fov_angle = cspec["hfov"]
            cc.capture_source = u.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
            cc.set_editor_property("capture_every_frame", False)
            cc.set_editor_property("capture_on_movement", False)
            cc.set_editor_property("always_persist_rendering_state", True)
            cc.set_editor_property("post_process_blend_weight", 1.0)
            cpps = _configure_post_process_settings(cc.get_editor_property("post_process_settings"), ev_bias, lumen_dist)
            cc.set_editor_property("post_process_settings", cpps)

            log(f"Warming up camera {cspec['id']} ({warmup_n} frames @ {w_px}x{h_px})...")
            for _ in range(warmup_n):
                cc.capture_scene()
                yield

            frame_ms = []
            t_prev = time.perf_counter()
            for _ in range(measure_n):
                cc.capture_scene()
                yield
                t_now = time.perf_counter()
                frame_ms.append((t_now - t_prev) * 1000.0)
                t_prev = t_now

            img_name = f"{cspec['id']}.png"
            u.RenderingLibrary.export_render_target(world, rt, str(OUT_DIR), img_name)
            actor_sys.destroy_actor(cap)
            yield

            s_ms = sorted(frame_ms)
            med_ms = s_ms[len(s_ms) // 2]
            p95_ms = s_ms[min(len(s_ms) - 1, int(len(s_ms) * 0.95))]
            avg_ms = sum(s_ms) / len(s_ms)
            fps = 1000.0 / max(0.05, med_ms)
            bench_results.append(
                {
                    "camera_id": cspec["id"],
                    "title": cspec["title"],
                    "resolution": f"{w_px}x{h_px}",
                    "median_ms": round(med_ms, 2),
                    "p95_ms": round(p95_ms, 2),
                    "avg_ms": round(avg_ms, 2),
                    "median_fps": round(fps, 1),
                    "image": str(OUT_DIR / img_name),
                }
            )
            log(f"Camera {cspec['id']}: {fps:.1f} FPS (median {med_ms:.2f} ms, P95 {p95_ms:.2f} ms)")

    total_tris = max(1, nanite_tris + glass_tris)
    report = {
        "project_name": PLAN["project_name"],
        "display_name": PLAN["display_name"],
        "engine_version": u.SystemLibrary.get_engine_version(),
        "saved_map": map_pkg,
        "mode": PLAN["mode"],
        "active_parcels": PLAN["active_parcels"],
        "panorama_layers": PLAN["panorama_layers"],
        "optimization_profile": PLAN["optimization"]["profile"],
        "geometry": {
            "static_mesh_actors": spawned_mesh_actors,
            "pooled_material_instances": len(mic_cache),
            "nanite_opaque_triangles": nanite_tris,
            "non_nanite_glass_triangles": glass_tris,
            "nanite_coverage_ratio": round(nanite_tris / total_tris, 4),
        },
        "traffic": {
            "preset": PLAN["traffic_plan"]["profile"]["preset"],
            "requested_summary": PLAN["traffic_plan"]["summary"],
            "ue_spawned": t_stats,
        },
        "benchmarks": bench_results,
        "build_elapsed_s": round(time.monotonic() - t_start, 2),
        "status": "DONE",
    }
    (OUT_DIR / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log("DONE")


def _tick(dt):
    try:
        next(_ITER)
        return True
    except StopIteration:
        pass
    except Exception:
        err = traceback.format_exc()
        log("ERROR:\n" + err)
        u.log_error(err)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    return False


_ITER = run_generator()
u.EditorPythonScripting.set_keep_python_script_alive(True)
_CB = u.register_ticker_callback(_tick)
