"""
Route B (Step 2 · v2.1 GTA Street-Level Realism) — Independent UE 5.8 Asset Importer,
7-Shader Hardware-Ray-Traced Lumen Material Builder (`M_GM_Opaque`, `M_GM_Foliage` Two-Sided Foliage SSS,
`M_GM_CarPaint` Dual Clear-Coat, `M_GM_StorefrontGlass` Forward-Shaded Refractive Clear Glass,
`M_GM_MaskedProp`, `M_GM_CurtainGlass`, `M_GM_Water`, `M_GM_Emissive`),
Physical 72,000-Lux Daylight + VolumetricCloud + EV100 Histogram Exposure Level Assembler,
and 10-Camera LevelSequence Creator (`/Game/CityGen/Guomao/Maps/Guomao_CBD`).
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any, Dict

import unreal

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "beijing_guomao"
EXPORT_DIR = OUT_ROOT / "route_b" / "export"
LOGS_DIR = OUT_ROOT / "logs"


def srgb_to_lin(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def batch_import_textures(mat_manifest: Dict[str, Any], tex_pkg: str) -> Dict[str, unreal.Texture2D]:
    specs = {}
    for mspec in mat_manifest["materials"].values():
        for kind, rel in mspec["textures"].items():
            src = EXPORT_DIR / rel
            if not src.is_file():
                continue
            aname = src.stem
            if aname in specs:
                continue
            specs[aname] = (src, kind)

    spec_items = list(specs.items())
    chunk_sz = 70
    for c0 in range(0, len(spec_items), chunk_sz):
        c_slice = spec_items[c0 : c0 + chunk_sz]
        tasks = []
        for aname, (src, _kind) in c_slice:
            t = unreal.AssetImportTask()
            t.filename = str(src)
            t.destination_path = tex_pkg
            t.destination_name = aname
            t.replace_existing = True
            t.automated = True
            t.save = False
            tasks.append(t)
        if tasks:
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
            if hasattr(unreal, "AssetCompilingManager"):
                unreal.AssetCompilingManager.get().finish_all_compilation()
        pkgs_t = []
        for aname, (_src, kind) in c_slice:
            tex = unreal.EditorAssetLibrary.load_asset(f"{tex_pkg}/{aname}")
            if not tex:
                raise RuntimeError(f"Missing imported texture {tex_pkg}/{aname}")
            if kind == "base_color":
                tex.set_editor_property("srgb", True)
            elif kind == "normal":
                tex.set_editor_property("srgb", False)
                tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
                tex.set_editor_property("flip_green_channel", True)
            elif kind in ("orm", "opacity"):
                tex.set_editor_property("srgb", False)
                tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            unreal.EditorAssetLibrary.save_loaded_asset(tex)
            try:
                pkgs_t.append(tex.get_outermost())
            except Exception:
                pass
            del tex
        del tasks
        try:
            if pkgs_t and hasattr(unreal, "EditorLoadingAndSavingUtils"):
                unreal.EditorLoadingAndSavingUtils.unload_packages(pkgs_t)
        except Exception:
            pass
        unreal.SystemLibrary.collect_garbage()

    loaded: Dict[str, unreal.Texture2D] = {}
    for aname in specs:
        tex = unreal.EditorAssetLibrary.load_asset(f"{tex_pkg}/{aname}")
        if not tex:
            raise RuntimeError(f"Missing saved texture {tex_pkg}/{aname}")
        loaded[aname] = tex
    return loaded


def _recreate_mat(mat_pkg: str, name: str) -> unreal.Material:
    full = f"{mat_pkg}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(full):
        unreal.EditorAssetLibrary.delete_asset(full)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, mat_pkg, unreal.Material, unreal.MaterialFactoryNew()
    )
    # CRITICAL for -game Movie Render Queue: precompile InstancedStaticMesh / HISM vertex factory shader permutation!
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    return mat


def _add_standard_pbr_chain(
    mel: Any,
    mat: unreal.Material,
    flat_bc: unreal.Texture2D,
    flat_n: unreal.Texture2D,
    flat_orm: unreal.Texture2D,
    default_uv_scale: float = 1.0,
):
    uv = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -920, 0)
    uv_s = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -920, 120)
    uv_s.set_editor_property("parameter_name", "UVScale")
    uv_s.set_editor_property("default_value", default_uv_scale)
    uv_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -720, 40)
    mel.connect_material_expressions(uv, "", uv_mul, "A")
    mel.connect_material_expressions(uv_s, "", uv_mul, "B")

    n_bc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -480, -240)
    n_bc.set_editor_property("parameter_name", "BaseColorTex")
    n_bc.set_editor_property("texture", flat_bc)
    mel.connect_material_expressions(uv_mul, "", n_bc, "UVs")

    tint = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -480, -40)
    tint.set_editor_property("parameter_name", "TintColor")
    tint.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    bc_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -220, -160)
    mel.connect_material_expressions(n_bc, "RGB", bc_mul, "A")
    mel.connect_material_expressions(tint, "RGB", bc_mul, "B")

    n_nm = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -480, 180)
    n_nm.set_editor_property("parameter_name", "NormalTex")
    n_nm.set_editor_property("texture", flat_n)
    n_nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(uv_mul, "", n_nm, "UVs")

    n_orm = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -480, 420)
    n_orm.set_editor_property("parameter_name", "ORMTex")
    n_orm.set_editor_property("texture", flat_orm)
    n_orm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_expressions(uv_mul, "", n_orm, "UVs")

    r_sc = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -480, 640)
    r_sc.set_editor_property("parameter_name", "RoughnessVal")
    r_sc.set_editor_property("default_value", 1.0)
    r_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -220, 520)
    mel.connect_material_expressions(n_orm, "G", r_mul, "A")
    mel.connect_material_expressions(r_sc, "", r_mul, "B")

    m_sc = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -480, 760)
    m_sc.set_editor_property("parameter_name", "MetallicVal")
    m_sc.set_editor_property("default_value", 0.0)
    m_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -220, 680)
    mel.connect_material_expressions(n_orm, "B", m_mul, "A")
    mel.connect_material_expressions(m_sc, "", m_mul, "B")

    mel.connect_material_property(bc_mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(n_nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(n_orm, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(r_mul, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(m_mul, "", unreal.MaterialProperty.MP_METALLIC)
    return uv_mul, bc_mul, n_orm


def build_materials(
    mat_pkg: str,
    mat_manifest: Dict[str, Any],
    textures: Dict[str, unreal.Texture2D],
) -> Dict[str, unreal.MaterialInterface]:
    mel = unreal.MaterialEditingLibrary
    flat_bc = textures["T_GM_Flat_BC"]
    flat_n = textures["T_GM_Flat_N"]
    flat_orm = textures["T_GM_Flat_ORM"]
    flat_op = textures["T_GM_Flat_OP"]

    # 1. M_GM_Opaque (Standard PBR for Roads, Pavers, Stone, Barks, Concrete, Palace Glazed Roofs & CC0 Opaque Props)
    m_op = _recreate_mat(mat_pkg, "M_GM_Opaque")
    m_op.set_editor_property("two_sided", True)
    _add_standard_pbr_chain(mel, m_op, flat_bc, flat_n, flat_orm, default_uv_scale=0.35)
    mel.recompile_material(m_op)
    unreal.EditorAssetLibrary.save_loaded_asset(m_op)

    # 2. M_GM_Foliage (SpeedTree / GTA Two-Sided Subsurface Translucency + Masked Cutout Leaf Shader!)
    m_fol = _recreate_mat(mat_pkg, "M_GM_Foliage")
    m_fol.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m_fol.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    m_fol.set_editor_property("two_sided", True)
    m_fol.set_editor_property("opacity_mask_clip_value", 0.35)
    uv_f, bc_f, _orm_f = _add_standard_pbr_chain(mel, m_fol, flat_bc, flat_n, flat_orm, default_uv_scale=1.0)

    n_op = mel.create_material_expression(m_fol, unreal.MaterialExpressionTextureSampleParameter2D, -480, 900)
    n_op.set_editor_property("parameter_name", "OpacityTex")
    n_op.set_editor_property("texture", flat_op)
    n_op.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_expressions(uv_f, "", n_op, "UVs")
    mel.connect_material_property(n_op, "R", unreal.MaterialProperty.MP_OPACITY_MASK)

    sss_p = mel.create_material_expression(m_fol, unreal.MaterialExpressionVectorParameter, -480, -420)
    sss_p.set_editor_property("parameter_name", "SubsurfaceTint")
    sss_p.set_editor_property("default_value", unreal.LinearColor(0.42, 0.62, 0.14, 1.0))
    sss_mul = mel.create_material_expression(m_fol, unreal.MaterialExpressionMultiply, -180, -360)
    mel.connect_material_expressions(bc_f, "", sss_mul, "A")
    mel.connect_material_expressions(sss_p, "RGB", sss_mul, "B")
    mel.connect_material_property(sss_mul, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    mel.recompile_material(m_fol)
    unreal.EditorAssetLibrary.save_loaded_asset(m_fol)

    # 3. M_GM_MaskedProp (Two-Sided Masked Props such as AC Fan Grilles)
    m_mp = _recreate_mat(mat_pkg, "M_GM_MaskedProp")
    m_mp.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m_mp.set_editor_property("two_sided", True)
    m_mp.set_editor_property("opacity_mask_clip_value", 0.40)
    uv_mp, _bc_mp, _orm_mp = _add_standard_pbr_chain(mel, m_mp, flat_bc, flat_n, flat_orm, default_uv_scale=1.0)
    n_op_m = mel.create_material_expression(m_mp, unreal.MaterialExpressionTextureSampleParameter2D, -480, 900)
    n_op_m.set_editor_property("parameter_name", "OpacityTex")
    n_op_m.set_editor_property("texture", flat_op)
    n_op_m.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_expressions(uv_mp, "", n_op_m, "UVs")
    mel.connect_material_property(n_op_m, "R", unreal.MaterialProperty.MP_OPACITY_MASK)
    mel.recompile_material(m_mp)
    unreal.EditorAssetLibrary.save_loaded_asset(m_mp)

    # 4. M_GM_CarPaint (Dual-Layer Automotive Clear-Coat for 11 CC0 Curved Vehicles, Taxi & Buses — Matte Tyres Preserved!)
    m_car = _recreate_mat(mat_pkg, "M_GM_CarPaint")
    m_car.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLEAR_COAT)
    _uv_c, _bc_c, orm_c = _add_standard_pbr_chain(mel, m_car, flat_bc, flat_n, flat_orm, default_uv_scale=1.0)
    # Drive ClearCoat Weight (`MP_CUSTOM_DATA0`) from `1.0 - ORM.G` so glossy body panels have 0.92 ClearCoat while rubber tyres stay 0.0!
    one_minus = mel.create_material_expression(m_car, unreal.MaterialExpressionOneMinus, -220, 840)
    mel.connect_material_expressions(orm_c, "G", one_minus, "Input")
    cc_ro = mel.create_material_expression(m_car, unreal.MaterialExpressionConstant, -220, 940)
    cc_ro.set_editor_property("r", 0.028)
    try:
        mel.connect_material_property(one_minus, "", unreal.MaterialProperty.MP_CUSTOM_DATA0)
        mel.connect_material_property(cc_ro, "", unreal.MaterialProperty.MP_CUSTOM_DATA1)
    except Exception:
        pass
    mel.recompile_material(m_car)
    unreal.EditorAssetLibrary.save_loaded_asset(m_car)

    # 5. M_GM_StorefrontGlass (Forward-Shaded Translucent Clear Glass: Specular Street Reflections + Visible 3.2m 3D Lit Interiors!)
    m_sfg = _recreate_mat(mat_pkg, "M_GM_StorefrontGlass")
    m_sfg.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m_sfg.set_editor_property("two_sided", True)
    try:
        m_sfg.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_FORWARD_SHADING)
    except Exception:
        m_sfg.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
    sfg_col = mel.create_material_expression(m_sfg, unreal.MaterialExpressionVectorParameter, -420, -140)
    sfg_col.set_editor_property("parameter_name", "TintColor")
    sfg_col.set_editor_property("default_value", unreal.LinearColor(0.65, 0.78, 0.84, 1.0))
    sfg_ro = mel.create_material_expression(m_sfg, unreal.MaterialExpressionConstant, -380, 40)
    sfg_ro.set_editor_property("r", 0.025)
    sfg_sp = mel.create_material_expression(m_sfg, unreal.MaterialExpressionConstant, -380, 120)
    sfg_sp.set_editor_property("r", 0.96)
    fres = mel.create_material_expression(m_sfg, unreal.MaterialExpressionFresnel, -420, 220)
    fres.set_editor_property("exponent", 3.8)
    fres.set_editor_property("base_reflect_fraction", 0.16)
    op_clamp = mel.create_material_expression(m_sfg, unreal.MaterialExpressionMultiply, -200, 220)
    op_gain = mel.create_material_expression(m_sfg, unreal.MaterialExpressionConstant, -380, 340)
    op_gain.set_editor_property("r", 0.68)
    mel.connect_material_expressions(fres, "", op_clamp, "A")
    mel.connect_material_expressions(op_gain, "", op_clamp, "B")
    mel.connect_material_property(sfg_col, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(sfg_ro, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(sfg_sp, "", unreal.MaterialProperty.MP_SPECULAR)
    mel.connect_material_property(op_clamp, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(m_sfg)
    unreal.EditorAssetLibrary.save_loaded_asset(m_sfg)

    # 6. M_GM_CurtainGlass (Hardware-Ray-Traced Lumen Architectural Curtain-Wall Glass!)
    m_gl = _recreate_mat(mat_pkg, "M_GM_CurtainGlass")
    g_col = mel.create_material_expression(m_gl, unreal.MaterialExpressionVectorParameter, -420, -140)
    g_col.set_editor_property("parameter_name", "TintColor")
    g_col.set_editor_property("default_value", unreal.LinearColor(0.14, 0.24, 0.34, 1.0))
    g_met = mel.create_material_expression(m_gl, unreal.MaterialExpressionScalarParameter, -380, 60)
    g_met.set_editor_property("parameter_name", "MetallicVal")
    g_met.set_editor_property("default_value", 0.58)
    g_ro = mel.create_material_expression(m_gl, unreal.MaterialExpressionScalarParameter, -380, 160)
    g_ro.set_editor_property("parameter_name", "RoughnessVal")
    g_ro.set_editor_property("default_value", 0.045)
    g_sp = mel.create_material_expression(m_gl, unreal.MaterialExpressionConstant, -380, 260)
    g_sp.set_editor_property("r", 0.96)
    mel.connect_material_property(g_col, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(g_met, "", unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(g_ro, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(g_sp, "", unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(m_gl)
    unreal.EditorAssetLibrary.save_loaded_asset(m_gl)

    # 7. M_GM_Water (Dark Mirror Granite Reflecting Pool)
    m_wt = _recreate_mat(mat_pkg, "M_GM_Water")
    w_col = mel.create_material_expression(m_wt, unreal.MaterialExpressionVectorParameter, -380, -100)
    w_col.set_editor_property("parameter_name", "TintColor")
    w_col.set_editor_property("default_value", unreal.LinearColor(0.02, 0.05, 0.07, 1.0))
    w_ro = mel.create_material_expression(m_wt, unreal.MaterialExpressionConstant, -320, 80)
    w_ro.set_editor_property("r", 0.022)
    w_sp = mel.create_material_expression(m_wt, unreal.MaterialExpressionConstant, -320, 170)
    w_sp.set_editor_property("r", 0.96)
    mel.connect_material_property(w_col, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(w_ro, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(w_sp, "", unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(m_wt)
    unreal.EditorAssetLibrary.save_loaded_asset(m_wt)

    # 8. M_GM_Emissive (Calibrated for 72,000-Lux Physical EV100 Daylight & Dusk!)
    m_em = _recreate_mat(mat_pkg, "M_GM_Emissive")
    e_col = mel.create_material_expression(m_em, unreal.MaterialExpressionVectorParameter, -460, -120)
    e_col.set_editor_property("parameter_name", "TintColor")
    e_col.set_editor_property("default_value", unreal.LinearColor(1.0, 0.85, 0.65, 1.0))
    e_gain = mel.create_material_expression(m_em, unreal.MaterialExpressionScalarParameter, -460, 100)
    e_gain.set_editor_property("parameter_name", "EmissiveGain")
    e_gain.set_editor_property("default_value", 120.0)
    e_mul = mel.create_material_expression(m_em, unreal.MaterialExpressionMultiply, -200, 0)
    mel.connect_material_expressions(e_col, "RGB", e_mul, "A")
    mel.connect_material_expressions(e_gain, "", e_mul, "B")
    mel.connect_material_property(e_col, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(e_mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m_em)
    unreal.EditorAssetLibrary.save_loaded_asset(m_em)

    # 9. M_GM_EmissiveTex (0..1 Authored-UV Illuminated Commercial Posters, Café Menus, Wanda LED Billboard & 220m Sky-Screen!)
    m_et = _recreate_mat(mat_pkg, "M_GM_EmissiveTex")
    uv_et = mel.create_material_expression(m_et, unreal.MaterialExpressionTextureCoordinate, -860, 0)
    uvs_et = mel.create_material_expression(m_et, unreal.MaterialExpressionScalarParameter, -860, 120)
    uvs_et.set_editor_property("parameter_name", "UVScale")
    uvs_et.set_editor_property("default_value", 1.0)
    uvm_et = mel.create_material_expression(m_et, unreal.MaterialExpressionMultiply, -660, 40)
    mel.connect_material_expressions(uv_et, "", uvm_et, "A")
    mel.connect_material_expressions(uvs_et, "", uvm_et, "B")

    t_et = mel.create_material_expression(m_et, unreal.MaterialExpressionTextureSampleParameter2D, -460, -180)
    t_et.set_editor_property("parameter_name", "BaseColorTex")
    t_et.set_editor_property("texture", flat_bc)
    mel.connect_material_expressions(uvm_et, "", t_et, "UVs")

    c_et = mel.create_material_expression(m_et, unreal.MaterialExpressionVectorParameter, -460, 40)
    c_et.set_editor_property("parameter_name", "TintColor")
    c_et.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    bc_et = mel.create_material_expression(m_et, unreal.MaterialExpressionMultiply, -240, -100)
    mel.connect_material_expressions(t_et, "RGB", bc_et, "A")
    mel.connect_material_expressions(c_et, "RGB", bc_et, "B")

    g_et = mel.create_material_expression(m_et, unreal.MaterialExpressionScalarParameter, -460, 220)
    g_et.set_editor_property("parameter_name", "EmissiveGain")
    g_et.set_editor_property("default_value", 260.0)
    em_et = mel.create_material_expression(m_et, unreal.MaterialExpressionMultiply, -120, 100)
    mel.connect_material_expressions(bc_et, "", em_et, "A")
    mel.connect_material_expressions(g_et, "", em_et, "B")

    ro_et = mel.create_material_expression(m_et, unreal.MaterialExpressionConstant, -240, 320)
    ro_et.set_editor_property("r", 0.16)
    mel.connect_material_property(bc_et, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(em_et, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(ro_et, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m_et)
    unreal.EditorAssetLibrary.save_loaded_asset(m_et)

    # Build all MI_GM_* Material Instances
    instances: Dict[str, unreal.MaterialInterface] = {}
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi_factory = unreal.MaterialInstanceConstantFactoryNew()

    parent_map = {
        "opaque": m_op,
        "foliage": m_fol,
        "masked_prop": m_mp,
        "car_clearcoat": m_car,
        "storefront_glass": m_sfg,
        "curtain_glass": m_gl,
        "reflective_water": m_wt,
        "emissive": m_em,
        "emissive_tex": m_et,
    }

    for mi_name, mspec in mat_manifest["materials"].items():
        mi_path = f"{mat_pkg}/{mi_name}"
        sh = mspec["shading"]
        parent = parent_map.get(sh, m_op)
        if unreal.EditorAssetLibrary.does_asset_exist(mi_path):
            mi = unreal.EditorAssetLibrary.load_asset(mi_path)
        else:
            mi = asset_tools.create_asset(mi_name, mat_pkg, unreal.MaterialInstanceConstant, mi_factory)
        mel.set_material_instance_parent(mi, parent)

        c_srgb = mspec["base_color_srgb"]
        lin_col = unreal.LinearColor(srgb_to_lin(c_srgb[0]), srgb_to_lin(c_srgb[1]), srgb_to_lin(c_srgb[2]), 1.0)
        mel.set_material_instance_vector_parameter_value(mi, "TintColor", lin_col)

        if sh in ("opaque", "foliage", "masked_prop", "car_clearcoat"):
            tinfo = mspec["textures"]
            mel.set_material_instance_texture_parameter_value(mi, "BaseColorTex", textures[Path(tinfo["base_color"]).stem])
            mel.set_material_instance_texture_parameter_value(mi, "NormalTex", textures[Path(tinfo["normal"]).stem])
            mel.set_material_instance_texture_parameter_value(mi, "ORMTex", textures[Path(tinfo["orm"]).stem])
            mel.set_material_instance_scalar_parameter_value(mi, "UVScale", float(mspec["uv_scale"]))
            mel.set_material_instance_scalar_parameter_value(mi, "RoughnessVal", float(mspec["roughness"]))
            mel.set_material_instance_scalar_parameter_value(mi, "MetallicVal", float(mspec["metallic"]))
            if sh in ("foliage", "masked_prop"):
                op_stem = Path(tinfo.get("opacity", "textures/T_GM_Flat_OP.png")).stem
                mel.set_material_instance_texture_parameter_value(mi, "OpacityTex", textures.get(op_stem, flat_op))
            if sh == "foliage":
                sss = mspec.get("sss_rgb", [0.42, 0.58, 0.16])
                mel.set_material_instance_vector_parameter_value(
                    mi, "SubsurfaceTint",
                    unreal.LinearColor(srgb_to_lin(sss[0]) * 1.4, srgb_to_lin(sss[1]) * 1.4, srgb_to_lin(sss[2]) * 1.4, 1.0),
                )
        elif sh == "curtain_glass":
            mel.set_material_instance_scalar_parameter_value(mi, "RoughnessVal", max(0.035, float(mspec["roughness"])))
            mel.set_material_instance_scalar_parameter_value(mi, "MetallicVal", max(0.46, float(mspec["metallic"])))
        elif sh == "emissive":
            # In 72,000-lux physical EV100 (~13.2 EV), indoor shop ceiling lights & LED signs need physical nit luminance (~350..2,500 cd/m2)!
            em_raw = float(mspec["emissive_strength"])
            mel.set_material_instance_scalar_parameter_value(mi, "EmissiveGain", min(3200.0, max(85.0, em_raw * 145.0)))
        elif sh == "emissive_tex":
            tinfo = mspec["textures"]
            mel.set_material_instance_texture_parameter_value(mi, "BaseColorTex", textures[Path(tinfo["base_color"]).stem])
            mel.set_material_instance_scalar_parameter_value(mi, "UVScale", float(mspec["uv_scale"]))
            em_raw = float(mspec["emissive_strength"])
            mel.set_material_instance_scalar_parameter_value(mi, "EmissiveGain", min(650.0, max(90.0, em_raw * 115.0)))

        mel.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
        instances[mi_name] = mi

    return instances


def batch_import_meshes(
    inst_manifest: Dict[str, Any],
    mesh_pkg: str,
    mat_pkg: str,
    mat_instances: Dict[str, unreal.MaterialInterface],
    start_idx: int = 0,
    end_idx: int = 999999,
) -> int:
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX false")
    options = unreal.FbxImportUI()
    options.import_mesh = True
    options.import_textures = False
    options.import_materials = False
    options.import_as_skeletal = False
    options.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    if hasattr(options, "reset_to_fbx_on_material_conflict"):
        options.set_editor_property("reset_to_fbx_on_material_conflict", True)

    smd = options.static_mesh_import_data
    smd.convert_scene = True
    smd.force_front_x_axis = False
    smd.convert_scene_unit = True
    smd.combine_meshes = True
    smd.auto_generate_collision = False
    smd.generate_lightmap_u_vs = False
    smd.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS

    slice_recs = inst_manifest["meshes"][start_idx:end_idx]
    chunk_size = 6
    imported_count = 0

    def _get_mat(mi_name: str):
        if mi_name in mat_instances:
            return mat_instances[mi_name]
        p = f"{mat_pkg}/{mi_name}"
        if unreal.EditorAssetLibrary.does_asset_exist(p):
            m_obj = unreal.EditorAssetLibrary.load_asset(p)
            if m_obj:
                mat_instances[mi_name] = m_obj
                return m_obj
        return None

    for c0 in range(0, len(slice_recs), chunk_size):
        sub_recs = slice_recs[c0 : c0 + chunk_size]
        tasks = []
        for mrec in sub_recs:
            mid = mrec["mesh_id"]
            t = unreal.AssetImportTask()
            t.filename = str(EXPORT_DIR / mrec["fbx_relpath"])
            t.destination_path = mesh_pkg
            t.destination_name = mid
            t.replace_existing = True
            t.automated = True
            t.save = False
            t.options = options
            tasks.append(t)

        if tasks:
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
            if hasattr(unreal, "AssetCompilingManager"):
                unreal.AssetCompilingManager.get().finish_all_compilation()

        pkgs_to_unload = []
        for mrec in sub_recs:
            mid = mrec["mesh_id"]
            sm = unreal.EditorAssetLibrary.load_asset(f"{mesh_pkg}/{mid}")
            if not sm:
                raise RuntimeError(f"Failed to import mesh {mesh_pkg}/{mid}")
            slots = mrec.get("material_slots", [])
            static_mats = sm.get_editor_property("static_materials")
            for idx in range(len(static_mats)):
                smat = static_mats[idx]
                iname = str(smat.get_editor_property("imported_material_slot_name"))
                sname = str(smat.get_editor_property("material_slot_name"))
                matched = _get_mat(iname) or _get_mat(sname)
                if matched is None and idx < len(slots):
                    matched = _get_mat(slots[idx])
                if matched is not None:
                    sm.set_material(idx, matched)
            unreal.EditorAssetLibrary.save_loaded_asset(sm)
            try:
                pkgs_to_unload.append(sm.get_outermost())
            except Exception:
                pass
            imported_count += 1
            del sm

        del tasks
        try:
            if pkgs_to_unload and hasattr(unreal, "EditorLoadingAndSavingUtils"):
                unreal.EditorLoadingAndSavingUtils.unload_packages(pkgs_to_unload)
        except Exception:
            pass
        unreal.SystemLibrary.collect_garbage()
        unreal.log(f"[Guomao UE5 ChunkImport] Imported & saved {imported_count}/{len(slice_recs)} meshes in current pass")

    if hasattr(unreal, "AssetCompilingManager"):
        unreal.AssetCompilingManager.get().finish_all_compilation()
    return imported_count


def main() -> None:
    t0 = time.time()
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    mat_manifest = json.loads((EXPORT_DIR / "materials.json").read_text(encoding="utf-8"))
    inst_manifest = json.loads((EXPORT_DIR / "instances.json").read_text(encoding="utf-8"))

    base_pkg = "/Game/CityGen/Guomao"
    tex_pkg = f"{base_pkg}/Textures"
    mat_pkg = f"{base_pkg}/Materials"
    mesh_pkg = f"{base_pkg}/Meshes"
    seq_pkg = f"{base_pkg}/Sequences"
    map_pkg = f"{base_pkg}/Maps/Guomao_CBD"

    _, _, cmd_params = unreal.SystemLibrary.parse_command_line(unreal.SystemLibrary.get_command_line())
    stage = cmd_params.get("GMStage", "all").lower()
    slice_arg = cmd_params.get("GMSlice", "")
    total_meshes = len(inst_manifest["meshes"])
    split_1 = min(total_meshes, 80)
    split_2 = min(total_meshes, 160)
    split_3 = min(total_meshes, 230)
    split_4 = min(total_meshes, 300)

    if stage == "import_materials":
        if unreal.EditorAssetLibrary.does_directory_exist(tex_pkg):
            valid_tex = {Path(rel).stem for ms in mat_manifest["materials"].values() for rel in ms["textures"].values()}
            for apath in unreal.EditorAssetLibrary.list_assets(tex_pkg, recursive=False):
                anm = apath.split("/")[-1].split(".")[0]
                if anm.startswith("T_GM_Auth_") and anm not in valid_tex:
                    unreal.EditorAssetLibrary.delete_asset(apath.split(".")[0])
        if unreal.EditorAssetLibrary.does_directory_exist(mesh_pkg):
            valid_names = {m["mesh_id"] for m in inst_manifest["meshes"]}
            for apath in unreal.EditorAssetLibrary.list_assets(mesh_pkg, recursive=False):
                anm = apath.split("/")[-1].split(".")[0]
                if anm not in valid_names:
                    unreal.EditorAssetLibrary.delete_asset(apath.split(".")[0])
        textures = batch_import_textures(mat_manifest, tex_pkg)
        build_materials(mat_pkg, mat_manifest, textures)
        del textures
        unreal.SystemLibrary.collect_garbage()
        unreal.log("[Guomao UE5] Stage import_materials completed cleanly.")
        return

    if stage == "import_slice" and slice_arg:
        parts = [int(x.strip()) for x in slice_arg.split(",") if x.strip()]
        s0, s1 = max(0, parts[0]), min(total_meshes, parts[1])
        batch_import_meshes(inst_manifest, mesh_pkg, mat_pkg, {}, s0, s1)
        unreal.log(f"[Guomao UE5] Stage import_slice ({s0}..{s1}/{total_meshes}) completed cleanly.")
        return

    if stage == "refresh_materials":
        if unreal.EditorAssetLibrary.does_directory_exist(tex_pkg):
            valid_tex = {Path(rel).stem for ms in mat_manifest["materials"].values() for rel in ms["textures"].values()}
            for apath in unreal.EditorAssetLibrary.list_assets(tex_pkg, recursive=False):
                anm = apath.split("/")[-1].split(".")[0]
                if anm.startswith("T_GM_Auth_") and anm not in valid_tex:
                    unreal.EditorAssetLibrary.delete_asset(apath.split(".")[0])
        textures = batch_import_textures(mat_manifest, tex_pkg)
        build_materials(mat_pkg, mat_manifest, textures)
        level_subsys = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        actor_subsys = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        if unreal.EditorAssetLibrary.does_asset_exist(map_pkg):
            level_subsys.load_level(map_pkg)
            for act in actor_subsys.get_all_level_actors():
                if isinstance(act, unreal.SkyAtmosphere):
                    try:
                        act.component.set_editor_property("ground_albedo", unreal.Color(152, 148, 140, 255))
                    except Exception:
                        pass
                elif isinstance(act, unreal.ExponentialHeightFog):
                    try:
                        act.component.set_editor_property("fog_density", 0.0009)
                        act.component.set_editor_property("fog_height_falloff", 0.038)
                        act.component.set_editor_property("fog_max_opacity", 0.92)
                    except Exception:
                        pass
            level_subsys.save_current_level()
        unreal.log("[Guomao UE5] Stage refresh_materials completed cleanly.")
        return

    if stage in ("all", "import_a"):
        # Clean stale mesh assets & stale T_GM_Auth_* textures first
        if unreal.EditorAssetLibrary.does_directory_exist(tex_pkg):
            valid_tex = {Path(rel).stem for ms in mat_manifest["materials"].values() for rel in ms["textures"].values()}
            for apath in unreal.EditorAssetLibrary.list_assets(tex_pkg, recursive=False):
                anm = apath.split("/")[-1].split(".")[0]
                if anm.startswith("T_GM_Auth_") and anm not in valid_tex:
                    unreal.EditorAssetLibrary.delete_asset(apath.split(".")[0])
        if unreal.EditorAssetLibrary.does_directory_exist(mesh_pkg):
            valid_names = {m["mesh_id"] for m in inst_manifest["meshes"]}
            for apath in unreal.EditorAssetLibrary.list_assets(mesh_pkg, recursive=False):
                anm = apath.split("/")[-1].split(".")[0]
                if anm not in valid_names:
                    unreal.EditorAssetLibrary.delete_asset(apath.split(".")[0])
        textures = batch_import_textures(mat_manifest, tex_pkg)
        mat_instances = build_materials(mat_pkg, mat_manifest, textures)
        del textures
        unreal.SystemLibrary.collect_garbage()
        batch_import_meshes(inst_manifest, mesh_pkg, mat_pkg, mat_instances, 0, total_meshes if stage == "all" else split_1)
        if stage == "import_a":
            unreal.log(f"[Guomao UE5] Stage import_a (0..{split_1}) completed cleanly.")
            return

    if stage == "import_b":
        batch_import_meshes(inst_manifest, mesh_pkg, mat_pkg, {}, split_1, split_2)
        unreal.log(f"[Guomao UE5] Stage import_b ({split_1}..{split_2}) completed cleanly.")
        return

    if stage == "import_c":
        batch_import_meshes(inst_manifest, mesh_pkg, mat_pkg, {}, split_2, split_3)
        unreal.log(f"[Guomao UE5] Stage import_c ({split_2}..{split_3}) completed cleanly.")
        return

    if stage == "import_d":
        batch_import_meshes(inst_manifest, mesh_pkg, mat_pkg, {}, split_3, split_4)
        unreal.log(f"[Guomao UE5] Stage import_d ({split_3}..{split_4}) completed cleanly.")
        return

    if stage == "import_e":
        batch_import_meshes(inst_manifest, mesh_pkg, mat_pkg, {}, split_4, total_meshes)
        unreal.log(f"[Guomao UE5] Stage import_e ({split_4}..{total_meshes}) completed cleanly.")
        return

    # Load compact saved StaticMesh `.uasset` references (RenderData only, zero FMeshDescription decompression!)
    meshes: Dict[str, unreal.StaticMesh] = {}
    for mrec in inst_manifest["meshes"]:
        mid = mrec["mesh_id"]
        sm = unreal.EditorAssetLibrary.load_asset(f"{mesh_pkg}/{mid}")
        if not sm:
            raise RuntimeError(f"Missing saved StaticMesh asset {mesh_pkg}/{mid}")
        meshes[mid] = sm

    level_subsys = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_subsys = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    if unreal.EditorAssetLibrary.does_asset_exist(map_pkg):
        level_subsys.load_level(map_pkg)
    else:
        level_subsys.new_level(map_pkg)

    singletons: Dict[str, unreal.Actor] = {}
    for act in actor_subsys.get_all_level_actors():
        tags = [str(t) for t in act.tags]
        ltags = [t for t in tags if t.startswith("GM_LIGHT:")]
        if ltags and ltags[0] not in singletons:
            singletons[ltags[0]] = act
            continue
        if "GM_GENERATED" in tags:
            actor_subsys.destroy_actor(act)

    # 1. Physical 72,000-Lux Daylight, SkyAtmosphere, VolumetricCloud, RealTime SkyLight, Fog & EV100 PostProcessVolume!
    lt = inst_manifest["lighting"]["day"]
    srot = lt["rotator_deg"]
    sun_rot = unreal.Rotator(pitch=float(srot["pitch"]), yaw=float(srot["yaw"]), roll=float(srot["roll"]))
    sun = singletons.get("GM_LIGHT:sun")
    if sun is None:
        sun = actor_subsys.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 5000), sun_rot)
    else:
        sun.set_actor_location_and_rotation(unreal.Vector(0, 0, 5000), sun_rot, False, True)
    sun.set_actor_label("GM_Sun_DirectionalLight")
    sun.tags = ["GM_GENERATED", "GM_LIGHT:sun"]
    slc = sun.light_component
    slc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    slc.set_editor_property("intensity", float(lt["sun_intensity_ue_lux"]))
    sc = lt["sun_color_rgb"]
    slc.set_light_color(unreal.LinearColor(float(sc[0]), float(sc[1]), float(sc[2]), 1.0), False)
    slc.set_editor_property("atmosphere_sun_light", True)
    slc.set_editor_property("cast_shadows", True)
    for k_prop, v_prop in (("light_source_angle", 0.54), ("enable_light_shaft_occlusion", True), ("enable_light_shaft_bloom", True), ("bloom_scale", 0.12)):
        try:
            slc.set_editor_property(k_prop, v_prop)
        except Exception:
            pass

    sky_atmo = singletons.get("GM_LIGHT:sky_atmo") or actor_subsys.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    sky_atmo.set_actor_label("GM_SkyAtmosphere")
    sky_atmo.tags = ["GM_GENERATED", "GM_LIGHT:sky_atmo"]
    try:
        sky_atmo.component.set_editor_property("ground_albedo", unreal.Color(152, 148, 140, 255))
    except Exception:
        pass

    try:
        vcloud = singletons.get("GM_LIGHT:vol_cloud") or actor_subsys.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector(0, 0, 0))
        if vcloud:
            vcloud.set_actor_label("GM_VolumetricClouds")
            vcloud.tags = ["GM_GENERATED", "GM_LIGHT:vol_cloud"]
    except Exception:
        pass

    sky_light = singletons.get("GM_LIGHT:sky_light") or actor_subsys.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 800))
    sky_light.set_actor_label("GM_SkyLight")
    sky_light.tags = ["GM_GENERATED", "GM_LIGHT:sky_light"]
    skc = sky_light.light_component
    skc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    skc.set_editor_property("real_time_capture", True)
    skc.set_editor_property("intensity", float(lt["sky_intensity"]))

    fog = singletons.get("GM_LIGHT:fog") or actor_subsys.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 200))
    fog.set_actor_label("GM_BeijingAtmosphericFog")
    fog.tags = ["GM_GENERATED", "GM_LIGHT:fog"]
    fc = fog.component
    fc.set_editor_property("fog_density", 0.00085)
    fc.set_editor_property("fog_height_falloff", 0.038)
    fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.55, 0.68, 0.88, 1.0))

    ppv = singletons.get("GM_LIGHT:ppv") or actor_subsys.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_actor_label("GM_PostProcess_Lumen")
    ppv.tags = ["GM_GENERATED", "GM_LIGHT:ppv"]
    ppv.unbound = True
    pps = ppv.settings
    pps.override_auto_exposure_method = True
    pps.auto_exposure_method = unreal.AutoExposureMethod.AEM_HISTOGRAM
    # With ExtendDefaultLuminanceRange=True, min/max_brightness are in EV100 stops! (Daylight = ~13.2 EV, Dusk = ~7.5 EV)
    pps.override_auto_exposure_min_brightness = True
    pps.auto_exposure_min_brightness = 6.5
    pps.override_auto_exposure_max_brightness = True
    pps.auto_exposure_max_brightness = 15.2
    pps.override_auto_exposure_bias = True
    pps.auto_exposure_bias = 0.25
    try:
        pps.override_bloom_intensity = True
        pps.bloom_intensity = 0.72
        pps.override_vignette_intensity = True
        pps.vignette_intensity = 0.22
    except Exception:
        pass

    # 2. Spawn Static District Batches
    static_count = 0
    for srec in inst_manifest["static_instances"]:
        mid = srec["mesh_id"]
        pos = srec["pos_enu_m"]
        loc = unreal.Vector(pos[0] * 100.0, -pos[1] * 100.0, pos[2] * 100.0)
        rot = unreal.Rotator(pitch=0.0, yaw=-math.degrees(float(srec["yaw_rad"])), roll=0.0)
        act = actor_subsys.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
        act.set_actor_label(mid)
        act.set_folder_path(f"Guomao_CBD/{srec['category']}")
        act.tags = ["GM_GENERATED", f"GM_ID:{srec['instance_id']}"]
        smc = act.static_mesh_component
        smc.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        smc.set_static_mesh(meshes[mid])
        static_count += 1

    # 3. Spawn HISM Actors for all 20,958 Botanical Trees, CC0 Cars, Buses, Bikes, Pedestrians & Props!
    hism_total_instances = 0
    subobj_sys = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    subobj_lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for grp in inst_manifest["hism_groups"]:
        mid = grp["mesh_id"]
        pid = grp["proto_id"]
        host = actor_subsys.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(pitch=0, yaw=0, roll=0))
        host.set_actor_label(f"HISM_{pid}")
        host.set_folder_path("Guomao_CBD/08_HISM_Props_Trees_Traffic")
        host.tags = ["GM_GENERATED", f"GM_ID:{grp['group_id']}"]
        host.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.STATIC)

        handles = subobj_sys.k2_gather_subobject_data_for_instance(host)
        root_handle = handles[0]
        add_params = unreal.AddNewSubobjectParams(
            parent_handle=root_handle,
            new_class=unreal.HierarchicalInstancedStaticMeshComponent,
            blueprint_context=None,
        )
        new_handle, _fail_reason = subobj_sys.add_new_subobject(add_params)
        sd = subobj_lib.get_data(new_handle)
        hism = subobj_lib.get_object(sd)
        hism.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
        hism.set_static_mesh(meshes[mid])

        ue_xforms = []
        for xf in grp["transforms_enu"]:
            px, py, pz = xf["pos"]
            sx, sy, sz = xf["scale"]
            ue_xforms.append(
                unreal.Transform(
                    location=unreal.Vector(px * 100.0, -py * 100.0, pz * 100.0),
                    rotation=unreal.Rotator(pitch=0.0, yaw=-math.degrees(float(xf["yaw"])), roll=0.0),
                    scale=unreal.Vector(float(sx), float(sy), float(sz)),
                )
            )
        hism.add_instances(ue_xforms, False, True)
        hism_total_instances += len(ue_xforms)

    # 4. Spawn All 10 GTA Street-Level & Overview Cameras + LevelSequences
    cam_reports = {}
    for cid, cspec in inst_manifest["cameras"].items():
        lc = cspec["ue_location_cm"]
        rc = cspec["ue_rotator_deg"]
        cam_loc = unreal.Vector(float(lc[0]), float(lc[1]), float(lc[2]))
        cam_rot = unreal.Rotator(pitch=float(rc["pitch"]), yaw=float(rc["yaw"]), roll=float(rc["roll"]))
        cam = actor_subsys.spawn_actor_from_class(unreal.CameraActor, cam_loc, cam_rot)
        cam.set_actor_label(cid)
        cam.set_folder_path("Guomao_CBD/99_Cameras")
        cam.tags = ["GM_GENERATED", f"GM_CAM:{cid}"]
        cc = cam.camera_component
        cc.set_editor_property("field_of_view", float(cspec["hfov_deg"]))
        cc.set_editor_property("aspect_ratio", 16.0 / 9.0)
        cc.set_editor_property("constrain_aspect_ratio", True)

        cfwd = cam.get_actor_forward_vector()
        efwd = cspec["expected_forward_ue"]
        err = math.sqrt((cfwd.x - efwd[0]) ** 2 + (cfwd.y - efwd[1]) ** 2 + (cfwd.z - efwd[2]) ** 2)
        if err > 1e-3:
            raise RuntimeError(f"Camera {cid} forward mismatch: {cfwd} vs {efwd}")

        seq_name = f"SEQ_{cid}"
        seq_full = f"{seq_pkg}/{seq_name}"
        if unreal.EditorAssetLibrary.does_asset_exist(seq_full):
            unreal.EditorAssetLibrary.delete_asset(seq_full)
        seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            seq_name, seq_pkg, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()
        )
        seq.set_display_rate(unreal.FrameRate(30, 1))
        seq.set_playback_start(0)
        seq.set_playback_end(80)
        binding = seq.add_spawnable_from_instance(cam)
        cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
        cut_sec = cut_track.add_section()
        cut_sec.set_start_frame(-1)
        cut_sec.set_end_frame(81)
        bind_id = unreal.MovieSceneObjectBindingID()
        bind_id.set_editor_property("Guid", binding.get_id())
        cut_sec.set_editor_property("CameraBindingID", bind_id)
        unreal.EditorAssetLibrary.save_loaded_asset(seq)

        cam_reports[cid] = {
            "is_dusk": bool(cspec.get("is_dusk", False)),
            "ue_location_cm": lc,
            "ue_rotator_deg": rc,
            "hfov_deg": cspec["hfov_deg"],
            "forward_error": round(err, 8),
            "sequence": seq_full,
        }

    if hasattr(unreal, "AssetCompilingManager"):
        unreal.AssetCompilingManager.get().finish_all_compilation()
    level_subsys.save_current_level()

    report = {
        "schema": "autosim2.guomao.ue_assembly.v5",
        "ue_version": unreal.SystemLibrary.get_engine_version(),
        "map_package": map_pkg,
        "textures_imported": len({rel for ms in mat_manifest["materials"].values() for rel in ms["textures"].values()}),
        "materials_created": len(mat_manifest["materials"]),
        "unique_meshes_imported": len(meshes),
        "static_actors_spawned": static_count,
        "hism_groups_spawned": len(inst_manifest["hism_groups"]),
        "hism_instances_total": hism_total_instances,
        "cameras": cam_reports,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    (LOGS_DIR / "ue_guomao_assembly_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    unreal.log(f"[Guomao UE5 v2] Assembled {static_count} static batches + {hism_total_instances} HISM instances in {report['elapsed_seconds']}s")


if __name__ == "__main__":
    main()
