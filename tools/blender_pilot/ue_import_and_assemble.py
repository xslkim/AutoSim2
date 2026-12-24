r"""
AutoSim2 BL — Unreal Engine 5.8 Batch Asset Importer, PBR Material Builder & Sipo_BL Level Assembler.

Run headless via:
  E:\unreal\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe ^
    "E:\AutoSim2\ue\BlenderPilot\BlenderPilot.uproject" ^
    "-ExecutePythonScript=E:\AutoSim2\tools\blender_pilot\ue_import_and_assemble.py" ^
    -unattended -nop4 -nosplash -NullRHI

Performs:
  1. Imports all PBR textures from `outputs/parallel/bl/export/textures/` into `/Game/CityGen/BL/Textures/`
     with strict color-space rules (`sRGB=True` for BaseColor, `sRGB=False` + `TC_NORMALMAP` +
     `flip_green_channel=True` for OpenGL->DirectX Normal maps, `sRGB=False` + `TC_MASKS` for ORM).
  2. Builds Master Materials (`M_BL_Opaque`, `M_BL_MaskedFoliage`, `M_BL_CanalWater`, `M_BL_Glass`,
     `M_BL_WarmInterior`) and Material Instances (`MI_*`) in `/Game/CityGen/BL/Materials/`.
  3. Batch-imports all modular & lot-pivoted `SM_*.fbx` meshes into `/Game/CityGen/BL/Meshes/`
     and assigns material slots deterministically.
  4. Loads or creates `/Game/CityGen/BL/Maps/Sipo_BL`, preserves any manual-layer actors
     (including `ManualLayer_VerifyMarker`), replaces only `BL_GENERATED` actors using the
     calibrated transform `T_actor_UE = S * M_ENU * inv(B_import)`, configures exact shared
     comparison lighting/sky/fixed-EV100 post-processing, spawns cameras `A`, `C`, `shift`,
     verifies sun & camera forward vectors mathematically, creates 130-frame `LevelSequence`s
     `SEQ_A`, `SEQ_C`, `SEQ_shift` (covering frame checks 64, 96, 128), and writes
     `outputs/parallel/bl/logs/ue_assembly_report.json`.
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any, Dict, List

import unreal


def mat4_mul(a: List[List[float]], b: List[List[float]]) -> List[List[float]]:
    out = [[0.0] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(4):
            out[i][j] = sum(a[i][k] * b[k][j] for k in range(4))
    return out


def matrix_col_vec_to_ue_transform(t_mat: List[List[float]]) -> unreal.Transform:
    loc = unreal.Vector(t_mat[0][3], t_mat[1][3], t_mat[2][3])
    cx = [t_mat[0][0], t_mat[1][0], t_mat[2][0]]
    cy = [t_mat[0][1], t_mat[1][1], t_mat[2][1]]
    cz = [t_mat[0][2], t_mat[1][2], t_mat[2][2]]

    sx = math.sqrt(sum(v * v for v in cx))
    sy = math.sqrt(sum(v * v for v in cy))
    sz = math.sqrt(sum(v * v for v in cz))

    ux = [v / sx for v in cx]
    uy = [v / sy for v in cy]
    uz = [v / sz for v in cz]

    det = (
        ux[0] * (uy[1] * uz[2] - uy[2] * uz[1])
        - uy[0] * (ux[1] * uz[2] - ux[2] * uz[1])
        + uz[0] * (ux[1] * uy[2] - ux[2] * uy[1])
    )
    if det < 0:
        sy = -sy
        uy = [-v for v in uy]

    ue_mat = unreal.Matrix(
        unreal.Plane(ux[0], ux[1], ux[2], 0.0),
        unreal.Plane(uy[0], uy[1], uy[2], 0.0),
        unreal.Plane(uz[0], uz[1], uz[2], 0.0),
        unreal.Plane(loc.x, loc.y, loc.z, 1.0),
    )
    rot = ue_mat.rotator()
    scale = unreal.Vector(sx, sy, sz)
    return unreal.Transform(location=loc, rotation=rot, scale=scale)


def batch_import_textures(export_dir: Path, mat_manifest: Dict[str, Any], tex_pkg: str) -> Dict[str, unreal.Texture2D]:
    tasks = []
    tex_specs = {}
    for _mname, mspec in mat_manifest["materials"].items():
        tinfo = mspec["textures"]
        for kind in ("base_color", "normal", "orm"):
            rel = tinfo[kind]
            src_file = export_dir / rel
            asset_name = src_file.stem
            if asset_name in tex_specs:
                continue
            tex_specs[asset_name] = (src_file, kind)
            t = unreal.AssetImportTask()
            t.filename = str(src_file)
            t.destination_path = tex_pkg
            t.destination_name = asset_name
            t.replace_existing = True
            t.automated = True
            t.save = False
            tasks.append(t)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    # Wait for all async StaticMesh Distance Field & Lumen Card Representation builds to complete before Editor exits!
    if hasattr(unreal, "AssetCompilingManager"):
        unreal.AssetCompilingManager.get().finish_all_compilation()

    loaded: Dict[str, unreal.Texture2D] = {}
    for asset_name, (_src, kind) in tex_specs.items():
        tex = unreal.EditorAssetLibrary.load_asset(f"{tex_pkg}/{asset_name}")
        if not tex:
            raise RuntimeError(f"Failed to import texture {tex_pkg}/{asset_name}")
        if kind == "base_color":
            tex.set_editor_property("srgb", True)
        elif kind == "normal":
            tex.set_editor_property("srgb", False)
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property("flip_green_channel", True)
        elif kind == "orm":
            tex.set_editor_property("srgb", False)
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        unreal.EditorAssetLibrary.save_loaded_asset(tex)
        loaded[asset_name] = tex
    return loaded


def _recreate_material(mat_pkg: str, name: str) -> unreal.Material:
    full = f"{mat_pkg}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(full):
        unreal.EditorAssetLibrary.delete_asset(full)
    return unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, mat_pkg, unreal.Material, unreal.MaterialFactoryNew()
    )


def build_master_and_instance_materials(
    mat_pkg: str,
    mat_manifest: Dict[str, Any],
    textures: Dict[str, unreal.Texture2D],
) -> Dict[str, unreal.MaterialInterface]:
    mel = unreal.MaterialEditingLibrary
    any_bc = next(v for k, v in textures.items() if k.endswith("_BC"))
    any_n = next(v for k, v in textures.items() if k.endswith("_N"))
    any_orm = next(v for k, v in textures.items() if k.endswith("_ORM"))

    # 1. M_BL_Opaque
    m_opaque = _recreate_material(mat_pkg, "M_BL_Opaque")
    n_bc = mel.create_material_expression(m_opaque, unreal.MaterialExpressionTextureSampleParameter2D, -420, -160)
    n_bc.set_editor_property("parameter_name", "BaseColorTex")
    n_bc.set_editor_property("texture", any_bc)
    n_nm = mel.create_material_expression(m_opaque, unreal.MaterialExpressionTextureSampleParameter2D, -420, 120)
    n_nm.set_editor_property("parameter_name", "NormalTex")
    n_nm.set_editor_property("texture", any_n)
    n_nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    n_orm = mel.create_material_expression(m_opaque, unreal.MaterialExpressionTextureSampleParameter2D, -420, 380)
    n_orm.set_editor_property("parameter_name", "ORMTex")
    n_orm.set_editor_property("texture", any_orm)
    n_orm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(n_bc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(n_nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(n_orm, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(n_orm, "G", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(n_orm, "B", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(m_opaque)
    unreal.EditorAssetLibrary.save_loaded_asset(m_opaque)

    # 2. M_BL_MaskedFoliage (Two-Sided Foliage shading with real leaf subsurface light transmission!)
    m_fol = _recreate_material(mat_pkg, "M_BL_MaskedFoliage")
    m_fol.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m_fol.set_editor_property("two_sided", True)
    m_fol.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    m_fol.set_editor_property("opacity_mask_clip_value", 0.35)
    f_bc = mel.create_material_expression(m_fol, unreal.MaterialExpressionTextureSampleParameter2D, -520, -180)
    f_bc.set_editor_property("parameter_name", "BaseColorTex")
    f_bc.set_editor_property("texture", textures.get("T_FoliageCamphor_BC", any_bc))
    f_sub_mul = mel.create_material_expression(m_fol, unreal.MaterialExpressionMultiply, -220, -40)
    f_sub_c = mel.create_material_expression(m_fol, unreal.MaterialExpressionConstant3Vector, -480, 20)
    f_sub_c.set_editor_property("constant", unreal.LinearColor(0.68, 0.78, 0.36, 1.0))
    mel.connect_material_expressions(f_bc, "RGB", f_sub_mul, "A")
    mel.connect_material_expressions(f_sub_c, "", f_sub_mul, "B")
    f_nm = mel.create_material_expression(m_fol, unreal.MaterialExpressionTextureSampleParameter2D, -520, 180)
    f_nm.set_editor_property("parameter_name", "NormalTex")
    f_nm.set_editor_property("texture", textures.get("T_FoliageCamphor_N", any_n))
    f_nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    f_orm = mel.create_material_expression(m_fol, unreal.MaterialExpressionTextureSampleParameter2D, -520, 420)
    f_orm.set_editor_property("parameter_name", "ORMTex")
    f_orm.set_editor_property("texture", textures.get("T_FoliageCamphor_ORM", any_orm))
    f_orm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(f_bc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(f_bc, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    mel.connect_material_property(f_sub_mul, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    mel.connect_material_property(f_nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(f_orm, "G", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m_fol)
    unreal.EditorAssetLibrary.save_loaded_asset(m_fol)

    # 3. M_BL_CanalWater (Full Deferred GBuffer Lumen Reflection + VSM shadow reception + glassy low-amplitude ripple normal!)
    m_wat = _recreate_material(mat_pkg, "M_BL_CanalWater")
    w_col = mel.create_material_expression(m_wat, unreal.MaterialExpressionConstant3Vector, -420, -160)
    w_col.set_editor_property("constant", unreal.LinearColor(0.014, 0.034, 0.024, 1.0))
    w_spec = mel.create_material_expression(m_wat, unreal.MaterialExpressionConstant, -320, -20)
    w_spec.set_editor_property("r", 0.92)
    w_rough = mel.create_material_expression(m_wat, unreal.MaterialExpressionConstant, -320, 70)
    w_rough.set_editor_property("r", 0.022)
    w_nm = mel.create_material_expression(m_wat, unreal.MaterialExpressionTextureSampleParameter2D, -560, 220)
    w_nm.set_editor_property("parameter_name", "NormalTex")
    w_nm.set_editor_property("texture", textures.get("T_CanalWater_N", any_n))
    w_nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    w_flat = mel.create_material_expression(m_wat, unreal.MaterialExpressionConstant3Vector, -560, 440)
    w_flat.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 1.0, 1.0))
    w_lerp = mel.create_material_expression(m_wat, unreal.MaterialExpressionLinearInterpolate, -260, 260)
    w_lerp.set_editor_property("const_alpha", 0.72)
    mel.connect_material_expressions(w_nm, "RGB", w_lerp, "A")
    mel.connect_material_expressions(w_flat, "", w_lerp, "B")
    mel.connect_material_property(w_col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(w_spec, "", unreal.MaterialProperty.MP_SPECULAR)
    mel.connect_material_property(w_rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(w_lerp, "", unreal.MaterialProperty.MP_NORMAL)
    mel.recompile_material(m_wat)
    unreal.EditorAssetLibrary.save_loaded_asset(m_wat)

    # 4. M_BL_Glass (Reflective surface-lit translucent glass over 3D warm interior rooms)
    m_gls = _recreate_material(mat_pkg, "M_BL_Glass")
    m_gls.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m_gls.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
    g_col = mel.create_material_expression(m_gls, unreal.MaterialExpressionConstant3Vector, -380, -140)
    g_col.set_editor_property("constant", unreal.LinearColor(0.03, 0.045, 0.05, 1.0))
    g_op = mel.create_material_expression(m_gls, unreal.MaterialExpressionConstant, -320, 0)
    g_op.set_editor_property("r", 0.34)
    g_rough = mel.create_material_expression(m_gls, unreal.MaterialExpressionConstant, -320, 90)
    g_rough.set_editor_property("r", 0.05)
    g_spec = mel.create_material_expression(m_gls, unreal.MaterialExpressionConstant, -320, 180)
    g_spec.set_editor_property("r", 0.88)
    mel.connect_material_property(g_col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(g_op, "", unreal.MaterialProperty.MP_OPACITY)
    mel.connect_material_property(g_rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(g_spec, "", unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(m_gls)
    unreal.EditorAssetLibrary.save_loaded_asset(m_gls)

    # 5. M_BL_WarmEmissive (For recessed shop interiors & silk lanterns: natural warm bounce, zero dead-black!)
    m_warm = _recreate_material(mat_pkg, "M_BL_WarmEmissive")
    e_bc = mel.create_material_expression(m_warm, unreal.MaterialExpressionTextureSampleParameter2D, -500, -160)
    e_bc.set_editor_property("parameter_name", "BaseColorTex")
    e_bc.set_editor_property("texture", any_bc)
    e_gain = mel.create_material_expression(m_warm, unreal.MaterialExpressionScalarParameter, -480, 80)
    e_gain.set_editor_property("parameter_name", "EmissiveGain")
    e_gain.set_editor_property("default_value", 0.45)
    e_mul = mel.create_material_expression(m_warm, unreal.MaterialExpressionMultiply, -220, -20)
    mel.connect_material_expressions(e_bc, "RGB", e_mul, "A")
    mel.connect_material_expressions(e_gain, "", e_mul, "B")
    e_nm = mel.create_material_expression(m_warm, unreal.MaterialExpressionTextureSampleParameter2D, -500, 200)
    e_nm.set_editor_property("parameter_name", "NormalTex")
    e_nm.set_editor_property("texture", any_n)
    e_nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    e_orm = mel.create_material_expression(m_warm, unreal.MaterialExpressionTextureSampleParameter2D, -500, 420)
    e_orm.set_editor_property("parameter_name", "ORMTex")
    e_orm.set_editor_property("texture", any_orm)
    e_orm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(e_bc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(e_mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(e_nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(e_orm, "G", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m_warm)
    unreal.EditorAssetLibrary.save_loaded_asset(m_warm)

    # Create Material Instances (`MI_*`)
    instances: Dict[str, unreal.MaterialInterface] = {}
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi_factory = unreal.MaterialInstanceConstantFactoryNew()

    for mi_name, mspec in mat_manifest["materials"].items():
        mi_path = f"{mat_pkg}/{mi_name}"
        if unreal.EditorAssetLibrary.does_asset_exist(mi_path):
            unreal.EditorAssetLibrary.delete_asset(mi_path)

        shading = mspec.get("shading", "opaque")
        if shading == "masked_foliage_twosided":
            parent = m_fol
        elif shading == "canal_water_reflective":
            parent = m_wat
        elif shading == "translucent_glass":
            parent = m_gls
        elif shading in ("interior_warm", "subsurface_or_emissive_warm"):
            parent = m_warm
        else:
            parent = m_opaque

        mi = asset_tools.create_asset(mi_name, mat_pkg, unreal.MaterialInstanceConstant, mi_factory)
        mel.set_material_instance_parent(mi, parent)

        tinfo = mspec["textures"]
        bc_tex = textures[Path(tinfo["base_color"]).stem]
        n_tex = textures[Path(tinfo["normal"]).stem]
        orm_tex = textures[Path(tinfo["orm"]).stem]

        if shading not in ("canal_water_reflective", "translucent_glass"):
            mel.set_material_instance_texture_parameter_value(mi, "BaseColorTex", bc_tex)
            mel.set_material_instance_texture_parameter_value(mi, "NormalTex", n_tex)
            mel.set_material_instance_texture_parameter_value(mi, "ORMTex", orm_tex)
        elif shading == "canal_water_reflective":
            mel.set_material_instance_texture_parameter_value(mi, "NormalTex", n_tex)

        if shading == "interior_warm":
            mel.set_material_instance_scalar_parameter_value(mi, "EmissiveGain", 0.55)
        elif shading == "subsurface_or_emissive_warm":
            mel.set_material_instance_scalar_parameter_value(mi, "EmissiveGain", 0.22)

        mel.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
        instances[mi_name] = mi

    return instances


def batch_import_meshes(
    export_dir: Path,
    inst_manifest: Dict[str, Any],
    mesh_pkg: str,
    mat_instances: Dict[str, unreal.MaterialInterface],
) -> Dict[str, unreal.StaticMesh]:
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX false")

    options = unreal.FbxImportUI()
    options.import_mesh = True
    options.import_textures = False
    options.import_materials = False
    options.import_as_skeletal = False
    options.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    if hasattr(options, "reset_to_fbx_on_material_conflict"):
        options.set_editor_property("reset_to_fbx_on_material_conflict", True)

    sm_data = options.static_mesh_import_data
    sm_data.convert_scene = True
    sm_data.force_front_x_axis = False
    sm_data.convert_scene_unit = True
    sm_data.combine_meshes = True
    sm_data.auto_generate_collision = False
    sm_data.generate_lightmap_u_vs = False
    sm_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS

    tasks = []
    for mrec in inst_manifest["meshes"]:
        mid = mrec["mesh_id"]
        fbx_file = export_dir / mrec["fbx_relpath"]
        t = unreal.AssetImportTask()
        t.filename = str(fbx_file)
        t.destination_path = mesh_pkg
        t.destination_name = mid
        t.replace_existing = True
        t.automated = True
        t.save = False
        t.options = options
        tasks.append(t)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    # Wait for all async StaticMesh Distance Field & Lumen Card Representation builds to complete before Editor exits!
    if hasattr(unreal, "AssetCompilingManager"):
        unreal.AssetCompilingManager.get().finish_all_compilation()

    loaded_meshes: Dict[str, unreal.StaticMesh] = {}
    for mrec in inst_manifest["meshes"]:
        mid = mrec["mesh_id"]
        sm = unreal.EditorAssetLibrary.load_asset(f"{mesh_pkg}/{mid}")
        if not sm:
            raise RuntimeError(f"Failed to import StaticMesh {mesh_pkg}/{mid}")
        slots = mrec.get("material_slots", [])
        static_mats = sm.get_editor_property("static_materials")
        for slot_idx in range(len(static_mats)):
            smat = static_mats[slot_idx]
            sname = str(smat.get_editor_property("material_slot_name"))
            iname = str(smat.get_editor_property("imported_material_slot_name"))
            matched_mi = None
            for cand in (iname, sname):
                if cand in mat_instances:
                    matched_mi = mat_instances[cand]
                    break
                for k_mi, v_mi in mat_instances.items():
                    if cand.startswith(k_mi):
                        matched_mi = v_mi
                        break
                if matched_mi is not None:
                    break
            if matched_mi is None and slot_idx < len(slots) and slots[slot_idx] in mat_instances:
                matched_mi = mat_instances[slots[slot_idx]]
            if matched_mi is not None:
                sm.set_material(slot_idx, matched_mi)
        unreal.EditorAssetLibrary.save_loaded_asset(sm)
        loaded_meshes[mid] = sm

    return loaded_meshes


def main() -> None:
    t0 = time.time()
    repo_root = Path(__file__).resolve().parents[2]
    out_bl = repo_root / "outputs" / "parallel" / "bl"
    source_dir = out_bl / "source"
    export_dir = out_bl / "export"
    logs_dir = out_bl / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    cfg = json.loads((source_dir / "resolved_config.json").read_text(encoding="utf-8"))
    mat_manifest = json.loads((export_dir / "materials.json").read_text(encoding="utf-8"))
    inst_manifest = json.loads((export_dir / "instances.json").read_text(encoding="utf-8"))
    calib_report = json.loads((logs_dir / "calibration_report.json").read_text(encoding="utf-8"))

    if not calib_report.get("passed"):
        raise RuntimeError("Refusing to batch-import before calibration_report.json passes!")

    s_enu_to_ue = calib_report["s_enu_to_ue_matrix"]
    b_import_inv = calib_report["b_import_inverse_matrix"]

    base_pkg = "/Game/CityGen/BL"
    tex_pkg = f"{base_pkg}/Textures"
    mat_pkg = f"{base_pkg}/Materials"
    mesh_pkg = f"{base_pkg}/Meshes"
    seq_pkg = f"{base_pkg}/Sequences"
    map_pkg = f"{base_pkg}/Maps/Sipo_BL"

    textures = batch_import_textures(export_dir, mat_manifest, tex_pkg)
    mat_instances = build_master_and_instance_materials(mat_pkg, mat_manifest, textures)
    meshes = batch_import_meshes(export_dir, inst_manifest, mesh_pkg, mat_instances)

    level_subsys = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_subsys = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    existed_before = unreal.EditorAssetLibrary.does_asset_exist(map_pkg)
    if existed_before:
        level_subsys.load_level(map_pkg)
    else:
        level_subsys.new_level(map_pkg)

    # Check & preserve Manual Layer test marker (`BL_MANUAL_LAYER` / `BL_MANUAL_TEST_MARKER`)
    # IMPORTANT: Keep singleton lighting actors (`BL_ID:lighting:*`) for in-place update so UE `FScene::SkyLight`
    # and `AtmosphereLights[0]` never suffer same-tick PendingKill collision on consecutive rebuilds!
    all_actors_before = actor_subsys.get_all_level_actors()
    manual_markers_before = [a for a in all_actors_before if "BL_MANUAL_TEST_MARKER" in [str(t) for t in a.tags]]
    existing_singletons: Dict[str, unreal.Actor] = {}
    deleted_generated_count = 0
    for act in all_actors_before:
        lbl = act.get_actor_label()
        if lbl.startswith("Calib_") or lbl.startswith("calib_"):
            actor_subsys.destroy_actor(act)
            continue
        tags_str = [str(t) for t in act.tags]
        lighting_tags = [t for t in tags_str if t.startswith("BL_ID:lighting:")]
        if lighting_tags and lighting_tags[0] not in existing_singletons:
            existing_singletons[lighting_tags[0]] = act
            continue
        if "BL_GENERATED" in tags_str:
            actor_subsys.destroy_actor(act)
            deleted_generated_count += 1

    # Spawn persistent Manual Layer test marker once (placed far underground/behind cameras so never visible in A/C/shift!)
    if len(manual_markers_before) == 0:
        cube_calib = unreal.EditorAssetLibrary.load_asset("/Game/CityGen/BL/Calibration/SM_CalibCube1m")
        marker = actor_subsys.spawn_actor_from_class(
            unreal.StaticMeshActor,
            unreal.Vector(0.0, 14000.0, -2500.0),
            unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0),
        )
        marker.set_actor_label("ManualLayer_VerifyMarker")
        marker.set_folder_path("Manual_Layer_DoNotTouch")
        marker.tags = ["BL_MANUAL_LAYER", "BL_MANUAL_TEST_MARKER"]
        if cube_calib:
            marker.static_mesh_component.set_static_mesh(cube_calib)
        manual_marker_preserved = "created_initial"
    else:
        manual_marker_preserved = "preserved_across_rebuild"

    # 1. Configure Exact Comparison Lighting, SkyAtmosphere, SkyLight & Fixed-EV100 PostProcessVolume (in-place safe!)
    lt = cfg["lighting"]
    sun_rot_spec = lt["ue_directional_light_rotator_deg"]
    sun_rot = unreal.Rotator(
        pitch=float(sun_rot_spec["pitch"]),
        yaw=float(sun_rot_spec["yaw"]),
        roll=float(sun_rot_spec["roll"]),
    )
    sun = existing_singletons.get("BL_ID:lighting:sun")
    if sun is None:
        sun = actor_subsys.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0.0, 0.0, 2000.0), sun_rot)
    else:
        sun.set_actor_location_and_rotation(unreal.Vector(0.0, 0.0, 2000.0), sun_rot, False, True)
    sun.set_actor_label("BL_Sun_DirectionalLight")
    sun.set_folder_path("CityGen_BL/99_LightingAndCameras")
    sun.tags = ["BL_GENERATED", "BL_ID:lighting:sun"]
    slc = sun.light_component
    slc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    slc.set_editor_property("intensity", float(lt["sun_intensity_lux"]))
    scol = lt["sun_color_rgb"]
    slc.set_light_color(unreal.LinearColor(float(scol[0]), float(scol[1]), float(scol[2]), 1.0), False)
    slc.set_editor_property("atmosphere_sun_light", True)
    slc.set_editor_property("cast_shadows", True)

    # Assert sun forward vector matches `light_ray_dir_ue`!
    sun_fwd = sun.get_actor_forward_vector()
    exp_ray = lt["light_ray_dir_ue"]
    sun_vec_err = math.sqrt(
        (sun_fwd.x - exp_ray[0]) ** 2 + (sun_fwd.y - exp_ray[1]) ** 2 + (sun_fwd.z - exp_ray[2]) ** 2
    )
    if sun_vec_err > 1e-3:
        raise RuntimeError(f"Sun forward vector mismatch! actual={sun_fwd} vs expected={exp_ray}")

    sky_atmo = existing_singletons.get("BL_ID:lighting:sky_atmosphere")
    if sky_atmo is None:
        sky_atmo = actor_subsys.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0.0, 0.0, 0.0))
    sky_atmo.set_actor_label("BL_SkyAtmosphere")
    sky_atmo.set_folder_path("CityGen_BL/99_LightingAndCameras")
    sky_atmo.tags = ["BL_GENERATED", "BL_ID:lighting:sky_atmosphere"]

    sky_light = existing_singletons.get("BL_ID:lighting:sky_light")
    if sky_light is None:
        sky_light = actor_subsys.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0.0, 0.0, 500.0))
    sky_light.set_actor_label("BL_SkyLight")
    sky_light.set_folder_path("CityGen_BL/99_LightingAndCameras")
    sky_light.tags = ["BL_GENERATED", "BL_ID:lighting:sky_light"]
    skc = sky_light.light_component
    skc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    skc.set_editor_property("real_time_capture", True)
    skc.set_editor_property("intensity", float(lt["sky_intensity"]))

    ppv = existing_singletons.get("BL_ID:lighting:post_process")
    if ppv is None:
        ppv = actor_subsys.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0.0, 0.0, 0.0))
    ppv.set_actor_label("BL_PostProcess_SharedComparison")
    ppv.set_folder_path("CityGen_BL/99_LightingAndCameras")
    ppv.tags = ["BL_GENERATED", "BL_ID:lighting:post_process"]
    ppv.unbound = True
    pps = ppv.settings
    pps.override_auto_exposure_method = True
    pps.auto_exposure_method = unreal.AutoExposureMethod.AEM_BASIC
    pps.override_auto_exposure_min_brightness = True
    pps.auto_exposure_min_brightness = float(lt["min_ev100"])
    pps.override_auto_exposure_max_brightness = True
    pps.auto_exposure_max_brightness = float(lt["max_ev100"])
    pps.override_auto_exposure_bias = True
    pps.auto_exposure_bias = float(lt["exposure_bias"])
    pps.override_color_saturation = True
    sat = float(lt["saturation"])
    pps.color_saturation = unreal.Vector4(sat, sat, sat, 1.0)
    pps.override_bloom_intensity = True
    pps.bloom_intensity = float(lt["bloom"])

    # 2. Spawn All Procedural District Instances using Calibrated Transform
    spawned_count = 0
    for irec in inst_manifest["instances"]:
        iid = irec["instance_id"]
        mid = irec["mesh_id"]
        layer = irec["parent_layer"]
        m_enu = irec["transform_local_to_enu_m"]
        t_actor_mat = mat4_mul(mat4_mul(s_enu_to_ue, m_enu), b_import_inv)
        ue_xf = matrix_col_vec_to_ue_transform(t_actor_mat)

        actor = actor_subsys.spawn_actor_from_class(
            unreal.StaticMeshActor,
            ue_xf.translation,
            ue_xf.rotation.rotator(),
        )
        actor.set_actor_scale3d(ue_xf.scale3d)
        actor.set_actor_label(iid.replace(":", "_"))
        actor.set_folder_path(f"CityGen_BL/{layer}")
        actor.tags = ["BL_GENERATED", f"BL_ID:{iid}"]

        smc = actor.static_mesh_component
        smc.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        smc.set_static_mesh(meshes[mid])

        for slot_str, ov_mat_name in irec.get("material_overrides", {}).items():
            if ov_mat_name in mat_instances:
                smc.set_material(int(slot_str), mat_instances[ov_mat_name])

        spawned_count += 1

    # 3. Spawn Cameras A, C, shift & Build 130-Frame LevelSequences (`SEQ_A`, `SEQ_C`, `SEQ_shift`)
    camera_verifications = {}
    for vid, vspec in cfg["views"].items():
        loc_cm = vspec["ue_location_cm"]
        rot_deg = vspec["ue_rotator_deg"]
        cam_loc = unreal.Vector(float(loc_cm[0]), float(loc_cm[1]), float(loc_cm[2]))
        cam_rot = unreal.Rotator(
            pitch=float(rot_deg["pitch"]),
            yaw=float(rot_deg["yaw"]),
            roll=float(rot_deg["roll"]),
        )
        cam_actor = actor_subsys.spawn_actor_from_class(unreal.CameraActor, cam_loc, cam_rot)
        cam_actor.set_actor_label(f"Cam_{vid}")
        cam_actor.set_folder_path("CityGen_BL/99_LightingAndCameras")
        cam_actor.tags = ["BL_GENERATED", f"BL_ID:camera:{vid}"]
        cc = cam_actor.camera_component
        cc.set_editor_property("field_of_view", float(vspec["hfov_deg"]))
        cc.set_editor_property("aspect_ratio", 16.0 / 9.0)
        cc.set_editor_property("constrain_aspect_ratio", True)

        # Verify camera forward vector against ENU look_dir mapped to UE (E, -N, U)
        cfwd = cam_actor.get_actor_forward_vector()
        ldir = vspec["look_dir_enu"]
        exp_cfwd = [ldir[0], -ldir[1], ldir[2]]
        cerr = math.sqrt((cfwd.x - exp_cfwd[0]) ** 2 + (cfwd.y - exp_cfwd[1]) ** 2 + (cfwd.z - exp_cfwd[2]) ** 2)
        if cerr > 1e-3:
            raise RuntimeError(f"Camera {vid} forward vector mismatch: actual={cfwd} vs expected={exp_cfwd}")

        camera_verifications[vid] = {
            "ue_location_cm": [round(cam_loc.x, 3), round(cam_loc.y, 3), round(cam_loc.z, 3)],
            "ue_rotator_deg": [round(cam_rot.pitch, 4), round(cam_rot.yaw, 4), round(cam_rot.roll, 4)],
            "hfov_deg": float(vspec["hfov_deg"]),
            "forward_vector_ue": [round(cfwd.x, 6), round(cfwd.y, 6), round(cfwd.z, 6)],
            "forward_vector_error": round(cerr, 8),
        }

        # Build LevelSequence `/Game/CityGen/BL/Sequences/SEQ_<vid>` (130 frames: 0..129 covering 64, 96, 128!)
        seq_name = f"SEQ_{vid}"
        seq_full = f"{seq_pkg}/{seq_name}"
        if unreal.EditorAssetLibrary.does_asset_exist(seq_full):
            unreal.EditorAssetLibrary.delete_asset(seq_full)
        seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            seq_name, seq_pkg, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()
        )
        seq.set_display_rate(unreal.FrameRate(30, 1))
        seq.set_playback_start(0)
        seq.set_playback_end(130)
        binding = seq.add_spawnable_from_instance(cam_actor)
        cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
        cut_sec = cut_track.add_section()
        cut_sec.set_start_frame(-1)
        cut_sec.set_end_frame(131)
        bind_id = unreal.MovieSceneObjectBindingID()
        bind_id.set_editor_property("Guid", binding.get_id())
        cut_sec.set_editor_property("CameraBindingID", bind_id)
        unreal.EditorAssetLibrary.save_loaded_asset(seq)

    level_subsys.save_current_level()

    # Final verification of saved level state
    final_actors = actor_subsys.get_all_level_actors()
    final_manual = [a for a in final_actors if "BL_MANUAL_TEST_MARKER" in [str(t) for t in a.tags]]
    final_gen_ids = []
    for a in final_actors:
        for t in a.tags:
            ts = str(t)
            if ts.startswith("BL_ID:") and not ts.startswith("BL_ID:lighting:") and not ts.startswith("BL_ID:camera:"):
                final_gen_ids.append(ts[6:])

    unique_gen_ids = set(final_gen_ids)
    report = {
        "schema": "citygen.bl.ue_assembly_report.v1",
        "ue_version": unreal.SystemLibrary.get_engine_version(),
        "map_package": map_pkg,
        "existed_before_this_run": existed_before,
        "deleted_previous_generated_actors": deleted_generated_count,
        "manual_layer_status": manual_marker_preserved,
        "manual_test_marker_count": len(final_manual),
        "textures_imported": len(textures),
        "materials_created": len(mat_instances),
        "unique_meshes_imported": len(meshes),
        "instances_spawned": spawned_count,
        "duplicate_generated_ids": len(final_gen_ids) - len(unique_gen_ids),
        "sun_forward_vector_ue": [round(sun_fwd.x, 6), round(sun_fwd.y, 6), round(sun_fwd.z, 6)],
        "sun_forward_vector_error": round(sun_vec_err, 8),
        "cameras": camera_verifications,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    (logs_dir / "ue_assembly_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    unreal.log(
        f"[ue_import_and_assemble] Assembled {spawned_count} instances ({len(meshes)} meshes, "
        f"{len(mat_instances)} materials) in {report['elapsed_seconds']}s, manual_marker={len(final_manual)}"
    )


if __name__ == "__main__":
    main()
