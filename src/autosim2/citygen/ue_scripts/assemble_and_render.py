"""UE 5.9 headless Python script: imports CityIR meshes/textures, builds & saves level, reopens & renders.

Invoked by `autosim2.citygen.ue_runner` with `AUTOSIM2_CITYGEN_JOB` pointing to `ue_job.json`.
Runs inside UE 5.9's embedded Python interpreter (standard library + `unreal` module only).
"""

from __future__ import annotations

import json
import math
import os
import traceback
from pathlib import Path

import unreal

GENERATED_TAG = "AutoSim2CityGen"
BASE_CONTENT_ROOT = "/Game/CityGen"


def srgb_to_linear(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def enu_to_ue_vec(en_m: list[float]) -> unreal.Vector:
    e = float(en_m[0])
    n = float(en_m[1])
    u = float(en_m[2]) if len(en_m) >= 3 else 0.0
    return unreal.Vector(e * 100.0, -n * 100.0, u * 100.0)


def bearing_to_ue_yaw(bearing_deg: float) -> float:
    return float(bearing_deg) - 90.0


def ensure_master_materials(with_leaves=False, roughness_default=None, foliage=False, mineral=False, finishes=False) -> dict[str, unreal.Material]:
    """Create (or load) CityGen's shared master PBR materials (solid, textured, two-sided)."""
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mel = unreal.MaterialEditingLibrary
    mat_dir = f"{BASE_CONTENT_ROOT}/MasterMaterials"

    def _build_master(
        name: str,
        textured: bool,
        two_sided: bool,
        with_normal: bool = False,
        masked=False,
        subsurface=False,
        rough_map=False,
        detail=False,
        emissive_from_tex: bool = False,
        layered: str = "",
    ) -> unreal.Material:
        asset_path = f"{mat_dir}/{name}"
        if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
            loaded = unreal.load_asset(asset_path)
            if loaded is not None:
                return loaded

        mat = asset_tools.create_asset(name, mat_dir, unreal.Material, unreal.MaterialFactoryNew())
        if two_sided:
            mat.set_editor_property("two_sided", True)

        # BaseColor vector parameter
        bc_node = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -520, -140)
        bc_node.set_editor_property("parameter_name", "BaseColor")
        bc_node.set_editor_property("default_value", unreal.LinearColor(0.6, 0.6, 0.6, 1.0))

        uv_mul = None
        if textured or with_normal:
            uv_node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -920, -280)
            scale_u = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -920, -140)
            scale_u.set_editor_property("parameter_name", "UVScaleU")
            scale_u.set_editor_property("default_value", 1.0)
            scale_v = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -920, -40)
            scale_v.set_editor_property("parameter_name", "UVScaleV")
            scale_v.set_editor_property("default_value", 1.0)
            append = mel.create_material_expression(mat, unreal.MaterialExpressionAppendVector, -740, -110)
            mel.connect_material_expressions(scale_u, "", append, "A")
            mel.connect_material_expressions(scale_v, "", append, "B")
            uv_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -600, -240)
            mel.connect_material_expressions(uv_node, "", uv_mul, "A")
            mel.connect_material_expressions(append, "", uv_mul, "B")

        if detail:
            def emit(cls,x,y):
                return mel.create_material_expression(mat,cls,x,y)

            def link(a,port,b,pin):
                if not mel.connect_material_expressions(a,port,b,pin):
                    raise RuntimeError("R16 detail material connection failed: "+pin)

            pair=emit(unreal.MaterialExpressionAppendVector,-1320,800)
            for j,axis in enumerate(("U","V")):
                k=emit(unreal.MaterialExpressionScalarParameter,-1510,720+160*j)
                k.set_editor_property("parameter_name","GrainScale"+axis)
                k.set_editor_property("default_value",1.)
                link(k,"",pair,"AB"[j])
            coord=emit(unreal.MaterialExpressionMultiply,-1030,770)
            link(uv_node,"",coord,"A")
            link(pair,"",coord,"B")
            grain=emit(unreal.MaterialExpressionTextureSampleParameter2D,-760,770)
            grain.set_editor_property("parameter_name","Mineral")
            grain.set_editor_property("texture",roughness_default)
            grain.set_editor_property("sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
            link(coord,"",grain,"UVs")
            def vary(base,port,weight,prop,y):
                slope=emit(unreal.MaterialExpressionMultiply,-190,y)
                slope.set_editor_property("const_b",weight)
                link(grain,"R",slope,"A")
                bias=emit(unreal.MaterialExpressionAdd,20,y)
                bias.set_editor_property("const_b",1.-.5*weight)
                link(slope,"",bias,"A")
                result=emit(unreal.MaterialExpressionMultiply,230,y)
                link(base,port,result,"A")
                link(bias,"",result,"B")
                if not mel.connect_material_property(result,"",prop):
                    raise RuntimeError("Mineral shading disconnected")

        if textured:
            tex_node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -420, -300)
            tex_node.set_editor_property("parameter_name", "BaseTexture")
            mel.connect_material_expressions(uv_mul, "", tex_node, "UVs")
            if masked:
                mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
                mat.set_editor_property("opacity_mask_clip_value", .37 if subsurface else .28)
                tex_node.set_editor_property("texture", unreal.load_asset("/Engine/EngineResources/DefaultTexture"))
                if not mel.connect_material_property(tex_node, "A", unreal.MaterialProperty.MP_OPACITY_MASK):
                    raise RuntimeError("Failed to bind foliage mask")

            tint_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -180, -220)
            mel.connect_material_expressions(tex_node, "RGB", tint_mul, "A")
            mel.connect_material_expressions(bc_node, "RGB", tint_mul, "B")
            if detail:
                vary(tint_mul,"",1.39,unreal.MaterialProperty.MP_BASE_COLOR,-450)
            else:
                mel.connect_material_property(tint_mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
            if subsurface:
                mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
                transmit=mel.create_material_expression(mat,unreal.MaterialExpressionMultiply,30,-310)
                transmit.set_editor_property("const_b", .49)
                mel.connect_material_expressions(tint_mul,"",transmit,"A")
                if not mel.connect_material_property(transmit,"",unreal.MaterialProperty.MP_SUBSURFACE_COLOR):
                    raise RuntimeError("Foliage subsurface not connected")
        else:
            mel.connect_material_property(bc_node, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)

        if with_normal:
            default_norm = unreal.load_asset("/Engine/EngineMaterials/DefaultNormal")
            n_node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -420, 560)
            n_node.set_editor_property("parameter_name", "NormalTexture")
            if default_norm is not None:
                n_node.set_editor_property("texture", default_norm)
            n_node.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
            mel.connect_material_expressions(uv_mul, "", n_node, "UVs")
            if detail:
                sub=emit(unreal.MaterialExpressionTextureSampleParameter2D,-740,1060)
                sub.set_editor_property("parameter_name","MineralNormal")
                sub.set_editor_property("texture",default_norm)
                sub.set_editor_property("sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
                link(coord,"",sub,"UVs")
                # Add slopes, retain the base normal Z, renormalize in tangent space.
                xy=emit(unreal.MaterialExpressionConstant3Vector,-760,1350)
                xy.set_editor_property("constant",unreal.LinearColor(.87,.87,0.,1.))
                delta=emit(unreal.MaterialExpressionMultiply,-410,1150)
                link(sub,"RGB",delta,"A")
                link(xy,"",delta,"B")
                nsum=emit(unreal.MaterialExpressionAdd,-140,800)
                link(delta,"",nsum,"A")
                link(n_node,"RGB",nsum,"B")
                n=emit(unreal.MaterialExpressionNormalize,30,800)
                link(nsum,"",n,"")
                if not mel.connect_material_property(n,"",unreal.MaterialProperty.MP_NORMAL):
                    raise RuntimeError("Mineral normal disconnected")
            else:
                mel.connect_material_property(n_node, "RGB", unreal.MaterialProperty.MP_NORMAL)

        met_node = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -420, 40)
        met_node.set_editor_property("parameter_name", "Metallic")
        met_node.set_editor_property("default_value", 0.0)
        mel.connect_material_property(met_node, "", unreal.MaterialProperty.MP_METALLIC)

        spec_node = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -420, 140)
        spec_node.set_editor_property("parameter_name", "Specular")
        spec_node.set_editor_property("default_value", 0.5)
        mel.connect_material_property(spec_node, "", unreal.MaterialProperty.MP_SPECULAR)

        if rough_map:
            rough_node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -420, 240)
            rough_node.set_editor_property("parameter_name", "RoughnessTexture")
            rough_node.set_editor_property("texture", roughness_default)
            rough_node.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
            mel.connect_material_expressions(uv_mul, "", rough_node, "UVs")
            if detail:
                vary(rough_node,"R",.51,unreal.MaterialProperty.MP_ROUGHNESS,180)
            elif not mel.connect_material_property(rough_node, "R", unreal.MaterialProperty.MP_ROUGHNESS):
                raise RuntimeError("Roughness texture binding failed")
        else:
            rough_node = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -420, 240)
            rough_node.set_editor_property("parameter_name", "Roughness")
            rough_node.set_editor_property("default_value", 0.65)
            mel.connect_material_property(rough_node, "", unreal.MaterialProperty.MP_ROUGHNESS)

        em_col = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -520, 360)
        em_col.set_editor_property("parameter_name", "EmissiveColor")
        em_col.set_editor_property("default_value", unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
        em_str = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -520, 500)
        em_str.set_editor_property("parameter_name", "EmissiveStrength")
        em_str.set_editor_property("default_value", 0.0)
        em_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -240, 410)
        mel.connect_material_expressions(em_col, "RGB", em_mul, "A")
        mel.connect_material_expressions(em_str, "", em_mul, "B")
        if textured and emissive_from_tex:
            em_tex_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -110, 380)
            mel.connect_material_expressions(tex_node, "RGB", em_tex_mul, "A")
            mel.connect_material_expressions(em_mul, "", em_tex_mul, "B")
            mel.connect_material_property(em_tex_mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        else:
            mel.connect_material_property(em_mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

        if layered:
            import a1_r25_finish
            a1_r25_finish.finish_material(unreal,mat,layered,tint_mul,rough_node)
        mel.recompile_material(mat)
        unreal.EditorAssetLibrary.save_asset(asset_path)
        return mat

    def _build_glass_master(name: str) -> unreal.Material:
        asset_path = f"{mat_dir}/{name}"
        if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
            loaded = unreal.load_asset(asset_path)
            if loaded is not None:
                return loaded

        mat = asset_tools.create_asset(name, mat_dir, unreal.Material, unreal.MaterialFactoryNew())
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("two_sided", False)
        try:
            mat.set_editor_property(
                "translucency_lighting_mode",
                unreal.TranslucencyLightingMode.TLM_SURFACE_FORWARD_SHADING,
            )
        except Exception:
            mat.set_editor_property(
                "translucency_lighting_mode",
                unreal.TranslucencyLightingMode.TLM_SURFACE,
            )

        bc_node = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -520, -200)
        bc_node.set_editor_property("parameter_name", "BaseColor")
        bc_node.set_editor_property("default_value", unreal.LinearColor(0.86, 0.92, 0.93, 1.0))
        mel.connect_material_property(bc_node, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)

        uv_node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -920, 420)
        scale_u = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -920, 520)
        scale_u.set_editor_property("parameter_name", "UVScaleU")
        scale_u.set_editor_property("default_value", 1.0)
        scale_v = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -920, 600)
        scale_v.set_editor_property("parameter_name", "UVScaleV")
        scale_v.set_editor_property("default_value", 1.0)
        append = mel.create_material_expression(mat, unreal.MaterialExpressionAppendVector, -740, 540)
        mel.connect_material_expressions(scale_u, "", append, "A")
        mel.connect_material_expressions(scale_v, "", append, "B")
        uv_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -580, 460)
        mel.connect_material_expressions(uv_node, "", uv_mul, "A")
        mel.connect_material_expressions(append, "", uv_mul, "B")

        default_norm = unreal.load_asset("/Engine/EngineMaterials/DefaultNormal")
        n_node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -400, 460)
        n_node.set_editor_property("parameter_name", "NormalTexture")
        if default_norm is not None:
            n_node.set_editor_property("texture", default_norm)
        n_node.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        mel.connect_material_expressions(uv_mul, "", n_node, "UVs")
        mel.connect_material_property(n_node, "RGB", unreal.MaterialProperty.MP_NORMAL)

        met_node = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -420, -40)
        met_node.set_editor_property("parameter_name", "Metallic")
        met_node.set_editor_property("default_value", 0.88)
        mel.connect_material_property(met_node, "", unreal.MaterialProperty.MP_METALLIC)

        spec_node = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -420, 50)
        spec_node.set_editor_property("parameter_name", "Specular")
        spec_node.set_editor_property("default_value", 1.0)
        mel.connect_material_property(spec_node, "", unreal.MaterialProperty.MP_SPECULAR)

        rough_node = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -420, 140)
        rough_node.set_editor_property("parameter_name", "Roughness")
        rough_node.set_editor_property("default_value", 0.035)
        mel.connect_material_property(rough_node, "", unreal.MaterialProperty.MP_ROUGHNESS)

        op_base = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -620, 240)
        op_base.set_editor_property("parameter_name", "BaseOpacity")
        op_base.set_editor_property("default_value", 0.36)
        op_edge = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -620, 320)
        op_edge.set_editor_property("parameter_name", "EdgeOpacity")
        op_edge.set_editor_property("default_value", 0.94)
        fres = mel.create_material_expression(mat, unreal.MaterialExpressionFresnel, -620, 400)
        fres.set_editor_property("exponent", 3.1)
        fres.set_editor_property("base_reflect_fraction", 0.06)
        op_lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -360, 280)
        mel.connect_material_expressions(op_base, "", op_lerp, "A")
        mel.connect_material_expressions(op_edge, "", op_lerp, "B")
        mel.connect_material_expressions(fres, "", op_lerp, "Alpha")
        mel.connect_material_property(op_lerp, "", unreal.MaterialProperty.MP_OPACITY)

        mel.recompile_material(mat)
        unreal.EditorAssetLibrary.save_asset(asset_path)
        return mat

    return {
        **({"skin": _build_master("M_A1_Skin_R25",True,False,
                        with_normal=True,rough_map=True,layered="skin"),
            "enamel": _build_master("M_A1_Clearcoat_R35",True,False,
                        with_normal=True,rough_map=True,layered="enamel"),
            "lacquer": _build_master("M_A1_Clearcoat_R25",True,False,
                        with_normal=True,rough_map=True,layered="lacquer")} if finishes else {}),
        **({"mineral": _build_master("M_CityGen_Mineral_R16",True,False,
                                     with_normal=True,rough_map=True,detail=True)} if mineral else {}),
        **({"pbr": _build_master("M_CityGen_PBR", True, False, with_normal=True, rough_map=True)}
           if roughness_default is not None else {}),
        **({"r09_leaf": _build_master("M_CityGen_Leaves_R09",True,True,masked=True,subsurface=True)} if foliage else {}),
        **({"leaves": _build_master("M_CityGen_Leaves", True, True, masked=True)} if with_leaves else {}),
        "arch_glass": _build_glass_master("M_CityGen_ArchGlass"),
        "emissive_tex": _build_master("M_CityGen_EmissiveTex", textured=True, two_sided=False, emissive_from_tex=True),
        "solid": _build_master("M_CityGen_Solid", textured=False, two_sided=False),
        "solid_2s": _build_master("M_CityGen_Solid_2S", textured=False, two_sided=True),
        "textured": _build_master("M_CityGen_Textured", textured=True, two_sided=False),
        "textured_2s": _build_master("M_CityGen_Textured_2S", textured=True, two_sided=True),
        "textured_n": _build_master("M_CityGen_Textured_N", textured=True, two_sided=False, with_normal=True),
        "textured_n_2s": _build_master("M_CityGen_Textured_N_2S", textured=True, two_sided=True, with_normal=True),
    }


def import_textures(scene: dict, scene_dir: Path, tile_content_root: str) -> dict[str, unreal.Texture2D]:
    """Import all PNG textures defined in `scene.textures` into UE content."""
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    tex_dest = f"{tile_content_root}/Textures"
    loaded: dict[str, unreal.Texture2D] = {}

    tasks = []
    id_to_asset: list[tuple[str, str, bool]] = []
    for tex in scene.get("textures", []):
        tid = tex["id"]
        src = Path(tex["path"])
        if not src.is_absolute():
            src = (scene_dir / src).resolve()
        if not src.exists():
            unreal.log_warning(f"CityGen texture missing: {src}")
            continue
        asset_name = f"T_{tid}"
        task = unreal.AssetImportTask()
        task.filename = str(src)
        task.destination_path = tex_dest
        task.destination_name = asset_name
        task.replace_existing = True
        task.automated = True
        task.save = True
        tasks.append(task)
        id_to_asset.append((tid, f"{tex_dest}/{asset_name}", bool(tex.get("srgb", True))))

    if tasks:
        asset_tools.import_asset_tasks(tasks)

    normal_tex_ids = {
        m.get("normal_texture_id")
        for m in scene.get("materials", {}).values()
        if m.get("normal_texture_id")
    }
    rough_ids = {m["roughness_texture_id"] for m in scene["materials"].values() if m.get("roughness_texture_id")}
    rough_ids.update(m["detail_id"] for m in scene["materials"].values() if m.get("detail_id"))
    normal_tex_ids.update(m["detail_normal_id"] for m in scene["materials"].values() if m.get("detail_normal_id"))
    for tid, apath, is_srgb in id_to_asset:
        asset = unreal.load_asset(apath)
        if asset is not None:
            try:
                if tid in rough_ids:
                    asset.set_editor_property("srgb", False)
                    asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
                elif tid in normal_tex_ids:
                    asset.set_editor_property("srgb", False)
                    asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
                else:
                    asset.set_editor_property("srgb", is_srgb)
                    asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
                unreal.EditorAssetLibrary.save_asset(apath)
            except Exception:
                if tid in rough_ids or tid.startswith("a1_"):
                    raise
            loaded[tid] = asset
    return loaded


def import_meshes(scene: dict, scene_dir: Path, tile_content_root: str) -> dict[str, unreal.StaticMesh]:
    """Import all custom OBJ meshes into UE StaticMeshes."""
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mesh_dest = f"{tile_content_root}/Meshes"
    loaded: dict[str, unreal.StaticMesh] = {}

    tasks = []
    id_to_asset: list[tuple[str, str]] = []
    for m in scene.get("custom_meshes", []):
        mid = m["id"]
        src = Path(m["obj_path"])
        if not src.is_absolute():
            src = (scene_dir / src).resolve()
        if not src.exists():
            unreal.log_warning(f"CityGen mesh missing: {src}")
            continue
        # Interchange preserves obsolete material slots when reimporting an OBJ.
        # Use a new asset after separating glass to avoid re-binding old translucent slots.
        asset_name = f"SM_{mid}" + ("_R06" if mid in scene.get("nanite_meshes", []) else "")
        if mid in scene.get("r09_meshes",[]):
            asset_name = f"SM_{mid}_R09"
        if mid in scene.get("r10_meshes",[]):
            asset_name = f"SM_{mid}_R10"
        if mid in scene.get("r11_meshes",[]):
            asset_name = f"SM_{mid}_R11"
        if mid in scene.get("r12_meshes",[]):
            asset_name = f"SM_{mid}_R12"
        if mid in scene.get("r13_meshes",[]):
            asset_name = f"SM_{mid}_R13"
        if mid in scene.get("r14_meshes",[]):
            asset_name = f"SM_{mid}_R14"
        if mid in scene.get("r15_meshes",[]):
            asset_name = f"SM_{mid}_R15"
        if mid in scene.get("r16_meshes",[]):
            asset_name = f"SM_{mid}_R16"
        if mid in scene.get("r17_meshes",[]):
            asset_name = f"SM_{mid}_R17"
        if mid in scene.get("r18_meshes",[]):
            asset_name = f"SM_{mid}_R18"
        if mid in scene.get("r19_meshes",[]):
            asset_name = f"SM_{mid}_R19"
        if mid in scene.get("r20_meshes",[]):
            asset_name = f"SM_{mid}_R20"
        if mid in scene.get("r21_meshes",[]):
            asset_name = f"SM_{mid}_R21"
        if mid in scene.get("r22_meshes",[]):
            asset_name = f"SM_{mid}_R22"
        if mid in scene.get("r23_meshes",[]):
            asset_name = f"SM_{mid}_R23"
        if mid in scene.get("r24_meshes",[]):
            asset_name = f"SM_{mid}_R24"
        if mid in scene.get("r25_meshes",[]):
            asset_name = f"SM_{mid}_R25"
        if mid in scene.get("r26_meshes",[]):
            asset_name = f"SM_{mid}_R26"
        if mid in scene.get("r27_meshes",[]):
            asset_name = f"SM_{mid}_R27"
        if mid in scene.get("r28_meshes",[]):
            asset_name = f"SM_{mid}_R28"
        if mid in scene.get("r29_meshes",[]):
            asset_name = f"SM_{mid}_R29"
        if mid in scene.get("r30_meshes",[]):
            asset_name = f"SM_{mid}_R30"
        if mid in scene.get("r31_meshes",[]):
            asset_name = f"SM_{mid}_R31"
        if mid in scene.get("r32_meshes",[]):
            asset_name = f"SM_{mid}_R32"
        if mid in scene.get("r33_meshes",[]):
            asset_name = f"SM_{mid}_R33"
        if mid in scene.get("r34_meshes",[]):
            asset_name = f"SM_{mid}_R34"
        if mid in scene.get("r35_meshes",[]):
            asset_name = f"SM_{mid}_R35"
        if mid in scene.get("r36_meshes",[]):
            asset_name = f"SM_{mid}_R36"
        if mid in scene.get("r37_meshes",[]):
            asset_name = f"SM_{mid}_R37"
        if mid in scene.get("r38_meshes",[]):
            asset_name = f"SM_{mid}_R38"
        if mid in scene.get("r39_meshes",[]):
            asset_name = f"SM_{mid}_R39"
        if mid in scene.get("r40_meshes",[]):
            asset_name = f"SM_{mid}_R40"
        if mid in scene.get("r41_meshes",[]):
            asset_name = f"SM_{mid}_R41"
        if mid in scene.get("r42_meshes",[]):
            asset_name = f"SM_{mid}_R42"
        if mid in scene.get("r43_meshes",[]):
            asset_name = f"SM_{mid}_R43"
        if mid in scene.get("r44_meshes",[]):
            asset_name = f"SM_{mid}_R44"
        if mid in scene.get("r45_meshes",[]):
            asset_name = f"SM_{mid}_R45"
        if mid in scene.get("r46_meshes",[]):
            asset_name = f"SM_{mid}_R46"
        if mid in scene.get("r47_meshes",[]):
            asset_name = f"SM_{mid}_R47"
        if mid in scene.get("r48_meshes",[]):
            asset_name = f"SM_{mid}_R48"
        if mid in scene.get("r49_meshes",[]):
            asset_name = f"SM_{mid}_R49"
        if mid in scene.get("r50_meshes",[]):
            asset_name = f"SM_{mid}_R50"
        if mid in scene.get("r51_meshes",[]):
            asset_name = f"SM_{mid}_R51"
        if mid in scene.get("r52_meshes",[]):
            asset_name = f"SM_{mid}_R52"
        if mid in scene.get("r53_meshes",[]):
            asset_name = f"SM_{mid}_R53"
        if mid in scene.get("r54_meshes",[]):
            asset_name = f"SM_{mid}_R54"
        if mid in scene.get("r55_meshes",[]):
            asset_name = f"SM_{mid}_R55"
        if mid in scene.get("r56_meshes",[]):
            asset_name = f"SM_{mid}_R56"
        if mid in scene.get("r57_meshes",[]):
            asset_name = f"SM_{mid}_R57"
        if mid in scene.get("r58_meshes",[]):
            asset_name = f"SM_{mid}_R58"
        if mid in scene.get("r59_meshes",[]):
            asset_name = f"SM_{mid}_R59"
        if mid in scene.get("r60_meshes",[]):
            asset_name = f"SM_{mid}_R60"
        if mid in scene.get("r61_meshes",[]):
            asset_name = f"SM_{mid}_R61"
        if mid in scene.get("r62_meshes",[]):
            asset_name = f"SM_{mid}_R62"
        if mid in scene.get("r63_meshes",[]):
            asset_name = f"SM_{mid}_R63"
        if mid in scene.get("r64_meshes",[]):
            asset_name = f"SM_{mid}_R64"
        if mid in scene.get("r65_meshes",[]):
            asset_name = f"SM_{mid}_R65"
        if mid in scene.get("r66_meshes",[]):
            asset_name = f"SM_{mid}_R66"
        if mid in scene.get("r67_meshes",[]):
            asset_name = f"SM_{mid}_R67"
        if mid in scene.get("r68_meshes",[]):
            asset_name = f"SM_{mid}_R68"
        if mid in scene.get("r69_meshes",[]):
            asset_name = f"SM_{mid}_R69"
        if mid in scene.get("r70_meshes",[]):
            asset_name = f"SM_{mid}_R70"
        if mid in scene.get("r71_meshes",[]):
            asset_name = f"SM_{mid}_R71"
        if mid in scene.get("r72_meshes",[]):
            asset_name = f"SM_{mid}_R72"
        if mid in scene.get("r73_meshes",[]):
            asset_name = f"SM_{mid}_R73"
        if mid in scene.get("r74_meshes",[]):
            asset_name = f"SM_{mid}_R74"
        task = unreal.AssetImportTask()
        task.filename = str(src)
        task.destination_path = mesh_dest
        task.destination_name = asset_name
        task.replace_existing = True
        task.automated = True
        task.save = True
        tasks.append(task)
        id_to_asset.append((mid, f"{mesh_dest}/{asset_name}"))

    if tasks:
        asset_tools.import_asset_tasks(tasks)

    sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for mid, apath in id_to_asset:
        asset = unreal.load_asset(apath)
        if asset is not None:
            if mid in scene.get("r09_import_normals",[]):
                opt=sm_sub.get_lod_build_settings(asset,0)
                opt.set_editor_property("recompute_normals",False)
                opt.set_editor_property("recompute_tangents",True)
                sm_sub.set_lod_build_settings(asset,0,opt)
                if sm_sub.get_lod_build_settings(asset,0).get_editor_property("recompute_normals"):
                    raise RuntimeError("Could not preserve OBJ normals: "+mid)
                unreal.EditorAssetLibrary.save_asset(apath)
                unreal.log("AS2_KEEP_NORMALS "+mid)
            # Cluster large opaque meshes and keep hand-authored bicycle LODs separate.
            wanted = mid in scene.get("nanite_meshes", [])
            ns = sm_sub.get_nanite_settings(asset)
            if wanted or ns.enabled:
                ns.enabled = wanted
                if wanted:
                    ns.fallback_target = unreal.NaniteFallbackTarget.PERCENT_TRIANGLES
                    ns.fallback_relative_error = 0.0
                    ns.fallback_percent_triangles = 1.0
                sm_sub.set_nanite_settings(asset, ns, apply_changes=True)
                unreal.EditorAssetLibrary.save_asset(apath)
                if sm_sub.get_nanite_settings(asset).enabled != wanted:
                    raise RuntimeError("Nanite state mismatch for " + mid)
                unreal.log("AS2_NANITE %s %s" % (mid, wanted))
            loaded[mid] = asset
        else:
            unreal.log_error(f"Failed to load imported mesh {apath}")

    # Optional R04 U3 automatic screen-size multi-LOD assembly on SM_A1_Cycle_LOD0 from SM_A1_Cycle_LOD1
    if "CYCLE_SCREENSIZE_LOD_ENABLED" in scene.get("notes", []):
        sm0 = loaded.get("A1_Cycle_LOD0")
        sm1 = loaded.get("A1_Cycle_LOD1")
        if sm0 is not None and sm1 is not None:
            try:
                copied_idx = sm_sub.set_lod_from_static_mesh(sm0, 1, sm1, 0, True)
                sm_sub.set_lod_screen_sizes(sm0, [1.0, 0.14])
                unreal.EditorAssetLibrary.save_asset(f"{mesh_dest}/SM_A1_Cycle_LOD0")
                unreal.log(f"CityGen U3 ScreenSize LOD configured on SM_A1_Cycle_LOD0: copied_idx={copied_idx}, num_lods={sm0.get_num_lods()}")
            except Exception as exc:
                unreal.log_warning(f"CityGen U3 ScreenSize LOD setup failed: {exc}")
    elif "A1_Cycle_LOD0" in loaded:
        # Ensure clean single-LOD state when b2_screensize_lod switch is OFF
        sm0 = loaded["A1_Cycle_LOD0"]
        try:
            if sm0.get_num_lods() > 1:
                sm_sub.remove_lods(sm0)
                unreal.EditorAssetLibrary.save_asset(f"{mesh_dest}/SM_A1_Cycle_LOD0")
        except Exception:
            pass
    return loaded


def build_material_instances(
    scene: dict,
    look: str,
    masters: dict[str, unreal.Material],
    textures: dict[str, unreal.Texture2D],
    tile_content_root: str,
    mi_cache=None,
) -> dict[str, unreal.MaterialInstanceConstant]:
    """Create/update MaterialInstanceConstant assets for every material in `scene.materials`."""
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mel = unreal.MaterialEditingLibrary
    mi_dir = f"{tile_content_root}/Materials/{look}"
    result: dict[str, unreal.MaterialInstanceConstant] = {}

    for mat_id, spec in scene.get("materials", {}).items():
        two_sided = bool(spec.get("two_sided", False))
        tex_id = spec.get("texture_id")
        norm_id = spec.get("normal_texture_id")
        use_tex = (look != "gray") and bool(tex_id) and (tex_id in textures)
        use_norm = use_tex and bool(norm_id) and (norm_id in textures)

        use_glass = (look != "gray") and bool(spec.get("translucent_glass")) and ("arch_glass" in masters)
        rough_id = spec.get("roughness_texture_id") if use_norm and not spec.get("masked") else None
        if use_glass:
            parent = masters["arch_glass"]
        elif rough_id:
            parent = masters[spec.get("r25_finish") or ("mineral" if spec.get("detail_id") else "pbr")]
            if spec.get("r25_finish"):
                unreal.log("AS2_R25_FINISH "+mat_id+" "+parent.get_name())
        elif use_tex and spec.get("masked"):
            leaf=mat_id=="r09_leaf" or spec.get("r25_foliage")
            parent = masters["r09_leaf" if leaf and "r09_leaf" in masters else "leaves"]
            if spec.get("r25_foliage"):
                unreal.log("AS2_R25_LEAF "+mat_id+" "+parent.get_name())
        elif use_tex and spec.get("emissive_textured") and "emissive_tex" in masters:
            parent = masters["emissive_tex"]
        elif use_norm:
            parent = masters["textured_n_2s" if two_sided else "textured_n"]
        elif use_tex:
            parent = masters["textured_2s" if two_sided else "textured"]
        else:
            parent = masters["solid_2s" if two_sided else "solid"]

        mi_name = f"MI_{look}_{mat_id}"
        mi_path = f"{mi_dir}/{mi_name}"
        mi = unreal.load_asset(mi_path) if unreal.EditorAssetLibrary.does_asset_exist(mi_path) else None
        if mi_cache is not None and mi_cache.hit(mat_id,mi,parent):
            result[mat_id] = mi
            continue
        if mi is None:
            mi = asset_tools.create_asset(
                mi_name,
                mi_dir,
                unreal.MaterialInstanceConstant,
                unreal.MaterialInstanceConstantFactoryNew(),
            )
        mel.set_material_instance_parent(mi, parent)

        if look == "gray":
            gv = float(spec.get("gray_value", 0.52))
            lin = srgb_to_linear(gv)
            mel.set_material_instance_vector_parameter_value(mi, "BaseColor", unreal.LinearColor(lin, lin, lin, 1.0))
            mel.set_material_instance_scalar_parameter_value(mi, "Roughness", float(spec.get("gray_roughness", 0.80)))
            mel.set_material_instance_scalar_parameter_value(mi, "Metallic", 0.0)
            mel.set_material_instance_scalar_parameter_value(mi, "Specular", 0.35)
            mel.set_material_instance_vector_parameter_value(mi, "EmissiveColor", unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
            mel.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", 0.0)
        else:
            if use_glass:
                rgb = spec.get("base_color", [0.86, 0.92, 0.93])
                mel.set_material_instance_vector_parameter_value(
                    mi,
                    "BaseColor",
                    unreal.LinearColor(
                        srgb_to_linear(rgb[0]),
                        srgb_to_linear(rgb[1]),
                        srgb_to_linear(rgb[2]),
                        1.0,
                    ),
                )
                if norm_id and (norm_id in textures):
                    mel.set_material_instance_texture_parameter_value(mi, "NormalTexture", textures[norm_id])
                uv = spec.get("uv_scale", [1.0, 1.0])
                mel.set_material_instance_scalar_parameter_value(mi, "UVScaleU", float(uv[0]))
                mel.set_material_instance_scalar_parameter_value(mi, "UVScaleV", float(uv[1]))
                mel.set_material_instance_scalar_parameter_value(mi, "BaseOpacity", float(spec.get("opacity", 0.36)))
                mel.set_material_instance_scalar_parameter_value(mi, "EdgeOpacity", min(0.96, float(spec.get("opacity", 0.36)) + 0.56))
            elif use_tex:
                tint = spec.get("texture_tint_linear", [1.0, 1.0, 1.0])
                mel.set_material_instance_vector_parameter_value(mi, "BaseColor", unreal.LinearColor(*tint, 1.0))
                mel.set_material_instance_texture_parameter_value(mi, "BaseTexture", textures[tex_id])
                if use_norm:
                    mel.set_material_instance_texture_parameter_value(mi, "NormalTexture", textures[norm_id])
                uv = spec.get("uv_scale", [1.0, 1.0])
                mel.set_material_instance_scalar_parameter_value(mi, "UVScaleU", float(uv[0]))
                mel.set_material_instance_scalar_parameter_value(mi, "UVScaleV", float(uv[1]))
            else:
                rgb = spec.get("base_color", [0.6, 0.6, 0.6])
                mel.set_material_instance_vector_parameter_value(
                    mi,
                    "BaseColor",
                    unreal.LinearColor(
                        srgb_to_linear(rgb[0]),
                        srgb_to_linear(rgb[1]),
                        srgb_to_linear(rgb[2]),
                        1.0,
                    ),
                )
            if rough_id:
                if spec.get("detail_id"):
                    for key,field in (("Mineral","detail_id"),("MineralNormal","detail_normal_id")):
                        if not mel.set_material_instance_texture_parameter_value(mi,key,textures[spec[field]]):
                            raise RuntimeError("Unbound detail parameter "+key+" on "+mat_id)
                    for axis,n in zip("UV",spec["detail_uv"]):
                        mel.set_material_instance_scalar_parameter_value(mi,"GrainScale"+axis,float(n))
                    unreal.log("AS2_MINERAL "+mat_id)
                if not mel.set_material_instance_texture_parameter_value(mi, "RoughnessTexture", textures[rough_id]):
                    raise RuntimeError("Missing roughness binding for " + mat_id)
            else:
                mel.set_material_instance_scalar_parameter_value(mi, "Roughness", float(spec.get("roughness", 0.65)))
            mel.set_material_instance_scalar_parameter_value(mi, "Metallic", float(spec.get("metallic", 0.0)))
            mel.set_material_instance_scalar_parameter_value(mi, "Specular", float(spec.get("specular", 0.5)))
            em = spec.get("emissive_color", [0.0, 0.0, 0.0])
            mel.set_material_instance_vector_parameter_value(
                mi,
                "EmissiveColor",
                unreal.LinearColor(srgb_to_linear(em[0]), srgb_to_linear(em[1]), srgb_to_linear(em[2]), 1.0),
            )
            mel.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", float(spec.get("emissive_strength", 0.0)))

        mel.update_material_instance(mi)
        saved=unreal.EditorAssetLibrary.save_asset(mi_path)
        if mi_cache is not None and saved:
            mi_cache.saved(mat_id,mi,parent)
        result[mat_id] = mi

    return result


def spawn_lighting_and_backdrop(
    actor_sub: unreal.EditorActorSubsystem,
    scene: dict,
    look: str,
    materials: dict[str, unreal.MaterialInstanceConstant],
) -> None:
    """Spawn DirectionalLight, SkyAtmosphere, SkyLight, HeightFog, Fill Light, and horizon skirt."""
    lt = scene.get("lighting", {})
    sun_az = float(lt.get("sun_azimuth_deg", 140.0))
    sun_el = float(lt.get("sun_elevation_deg", 38.0))
    sun_int = float(lt.get("sun_intensity", 8.5))
    sun_rgb = lt.get("sun_color_rgb", [1.0, 0.96, 0.90])
    sky_int = float(lt.get("sky_intensity", 1.25))
    fog_density = float(lt.get("fog_density", 0.005))
    fog_rgb = lt.get("fog_color_rgb", [0.74, 0.82, 0.92])

    # Sun at compass bearing `sun_az` shines toward `sun_az + 180` -> UE yaw = (sun_az + 180) - 90 = sun_az + 90
    sun_rot = unreal.Rotator(pitch=-sun_el, yaw=sun_az + 90.0, roll=0.0)
    dl = actor_sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 5000), sun_rot)
    dl.set_actor_label("CityGen_SunLight")
    dl.tags = [GENERATED_TAG]
    dlc = dl.light_component
    dlc.set_mobility(unreal.ComponentMobility.MOVABLE)
    dlc.set_intensity(sun_int)
    dlc.set_editor_property("atmosphere_sun_light", True)
    if look == "gray":
        dlc.set_light_color(unreal.LinearColor(1.0, 0.99, 0.97, 1.0))
    else:
        dlc.set_light_color(
            unreal.LinearColor(
                srgb_to_linear(sun_rgb[0]),
                srgb_to_linear(sun_rgb[1]),
                srgb_to_linear(sun_rgb[2]),
                1.0,
            )
        )

    # SkyAtmosphere (bright airy daylight tuning in final mode; neutral locked gray mode)
    sa = actor_sub.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    sa.set_actor_label("CityGen_SkyAtmosphere")
    sa.tags = [GENERATED_TAG]
    if look != "gray":
        try:
            sac = sa.get_component_by_class(unreal.SkyAtmosphereComponent)
            if sac is not None:
                sac.set_sky_luminance_factor(unreal.LinearColor(1.75, 1.95, 2.20, 1.0))
                sac.set_mie_scattering_scale(0.011)
                sac.set_mie_anisotropy(0.76)
                sac.set_rayleigh_scattering_scale(0.036)
                sac.set_aerial_pespective_view_distance_scale(1.15)
        except Exception as exc:
            unreal.log_warning(f"SkyAtmosphere tuning note: {exc}")

        # Subtle soft sunlit clouds for natural daylight skies & glass/water reflections
        try:
            vc = actor_sub.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector(0, 0, 0))
            vc.set_actor_label("CityGen_VolumetricCloud")
            vc.tags = [GENERATED_TAG]
            vcc = vc.get_component_by_class(unreal.VolumetricCloudComponent)
            if vcc is not None:
                vcc.set_layer_bottom_altitude(4.5)
                vcc.set_layer_height(3.5)
                vcc.set_tracing_max_distance(80.0)
        except Exception as exc:
            unreal.log_warning(f"VolumetricCloud spawn note: {exc}")

    # SkyLight (non-realtime capture + recapture_sky AFTER SkyAtmosphere/Cloud for crisp reflections)
    sl = actor_sub.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 5000))
    sl.set_actor_label("CityGen_SkyLight")
    sl.tags = [GENERATED_TAG]
    slc = sl.light_component
    slc.set_mobility(unreal.ComponentMobility.MOVABLE)
    slc.set_editor_property("real_time_capture", False)
    try:
        slc.set_editor_property("lower_hemisphere_is_black", False)
    except Exception:
        pass
    slc.set_intensity(sky_int * (1.25 if look != "gray" else 1.0))
    slc.recapture_sky()

    # Opposing dual soft shadowless sky-hemisphere fill lights (120° from sun on both sides)
    # Guarantees all 360° wall/facade orientations receive smooth sky ambient (zero crushed-black faces)
    # while keeping crisp directional sun shadows intact.
    fill_intensity = 2.0 if look == "gray" else float(lt.get("fill_intensity", 1.85))
    fill_color = (
        unreal.LinearColor(0.88, 0.91, 0.96, 1.0)
        if look == "gray"
        else unreal.LinearColor(0.66, 0.80, 0.99, 1.0)
    )
    for idx, yaw_offset in enumerate((210.0, -30.0), start=1):
        fill_rot = unreal.Rotator(pitch=-38.0, yaw=sun_az + yaw_offset, roll=0.0)
        fill = actor_sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 4800), fill_rot)
        fill.set_actor_label(f"CityGen_SkyFillLight_{idx}")
        fill.tags = [GENERATED_TAG]
        fc = fill.light_component
        fc.set_mobility(unreal.ComponentMobility.MOVABLE)
        fc.set_cast_shadows(False)
        fc.set_editor_property("atmosphere_sun_light", False)
        fc.set_intensity(fill_intensity)
        fc.set_light_color(fill_color)

    # Subtle upward ground-bounce fill (cast_shadows=False) so viaduct soffits & deep eaves show detail
    bounce_rot = unreal.Rotator(pitch=68.0, yaw=sun_az + 90.0, roll=0.0)
    bounce = actor_sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 4600), bounce_rot)
    bounce.set_actor_label("CityGen_GroundBounceLight")
    bounce.tags = [GENERATED_TAG]
    bc = bounce.light_component
    bc.set_mobility(unreal.ComponentMobility.MOVABLE)
    bc.set_cast_shadows(False)
    bc.set_editor_property("atmosphere_sun_light", False)
    bc.set_intensity(1.25 if look == "gray" else float(lt.get("bounce_intensity", 1.1)))
    bc.set_light_color(unreal.LinearColor(0.88, 0.86, 0.82, 1.0))

    # ExponentialHeightFog for atmospheric depth and clean horizon blend
    fog = actor_sub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fog.set_actor_label("CityGen_HeightFog")
    fog.tags = [GENERATED_TAG]
    fog.component.set_fog_density(0.0025 if look == "gray" else max(fog_density, 0.0055))
    fog.component.set_fog_height_falloff(float(lt.get("fog_height_falloff", 0.20)))
    if look == "gray":
        fog.component.set_fog_inscattering_color(unreal.LinearColor(0.70, 0.74, 0.79, 1.0))
    else:
        try:
            fog.component.set_start_distance(float(lt.get('fog_start_cm',14000.0)))
        except Exception:
            pass
        fog.component.set_fog_inscattering_color(
            unreal.LinearColor(
                srgb_to_linear(min(1.0, fog_rgb[0] * 1.08)),
                srgb_to_linear(min(1.0, fog_rgb[1] * 1.08)),
                srgb_to_linear(min(1.0, fog_rgb[2] * 1.06)),
                1.0,
            )
        )

    # Large horizon ground skirt (2800m x 2800m at z=-0.40m) to avoid dark sky void at horizon
    plane_mesh = unreal.load_asset("/Engine/BasicShapes/Plane")
    skirt = actor_sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -40.0))
    skirt.set_actor_label("CityGen_HorizonGroundSkirt")
    skirt.tags = [GENERATED_TAG]
    skirt.static_mesh_component.set_static_mesh(plane_mesh)
    skirt.set_actor_scale3d(unreal.Vector(2800.0, 2800.0, 1.0))
    if scene.get("nanite_meshes") or os.environ.get("AS2_VSM_PROBE") == "no_skirt_shadow":
        skirt.static_mesh_component.set_cast_shadow(False)
    elif os.environ.get("AS2_VSM_PROBE") == "no_skirt_guardrail_tree_shadow":
        skirt.static_mesh_component.set_cast_shadow(False)
    ground_mat = materials.get("ground_urban") or next(iter(materials.values()), None)
    if ground_mat is not None:
        skirt.static_mesh_component.set_material(0, ground_mat)


def spawn_scene_actors(
    actor_sub: unreal.EditorActorSubsystem,
    scene: dict,
    meshes: dict[str, unreal.StaticMesh],
    materials: dict[str, unreal.MaterialInstanceConstant],
) -> int:
    """Spawn all CityIR actors from categorized sections and return spawned actor count."""
    basic_shapes = {
        "box": unreal.load_asset("/Engine/BasicShapes/Cube"),
        "cylinder": unreal.load_asset("/Engine/BasicShapes/Cylinder"),
        "plane": unreal.load_asset("/Engine/BasicShapes/Plane"),
        "sphere": unreal.load_asset("/Engine/BasicShapes/Sphere"),
        "cone": unreal.load_asset("/Engine/BasicShapes/Cone"),
    }
    fallback_mat = materials.get("concrete_light") or next(iter(materials.values()), None)

    categories = ("roads", "waterways", "landmarks", "buildings", "props", "vegetation")
    spawned_count = 0

    for cat in categories:
        for spec in scene.get(cat, []):
            aid = str(spec["id"])
            kind = str(spec.get("kind", "box"))
            pos_m = list(spec.get("position_en_m", [0.0, 0.0, 0.0]))
            if len(pos_m) == 2:
                pos_m.append(0.0)
            size_m = [float(v) for v in spec.get("size_m", [1.0, 1.0, 1.0])]
            bearing = float(spec.get("bearing_deg", 90.0))
            pitch = float(spec.get("pitch_deg", 0.0))
            roll = float(spec.get("roll_deg", 0.0))

            rot = unreal.Rotator(pitch=pitch, yaw=bearing_to_ue_yaw(bearing), roll=roll)

            if kind == "mesh":
                mesh_id = spec.get("mesh_id")
                sm = meshes.get(mesh_id)
                if sm is None:
                    unreal.log_warning(f"Actor {aid}: missing mesh_id {mesh_id}")
                    continue
                loc = enu_to_ue_vec(pos_m)
                scale = unreal.Vector(size_m[0], size_m[1], size_m[2])
            else:
                sm = basic_shapes.get(kind)
                if sm is None:
                    unreal.log_warning(f"Actor {aid}: unknown primitive kind {kind}")
                    continue
                # Primitives use bottom-center convention (Cube/Cylinder/Cone/Sphere are 100cm centered at 0)
                z_offset_m = 0.0 if kind == "plane" else (size_m[2] * 0.5)
                loc = enu_to_ue_vec([pos_m[0], pos_m[1], pos_m[2] + z_offset_m])
                scale = unreal.Vector(size_m[0], size_m[1], size_m[2])

            actor = actor_sub.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
            actor.set_actor_label(aid)
            actor.tags = [GENERATED_TAG, cat]
            smc = actor.static_mesh_component
            smc.set_static_mesh(sm)
            actor.set_actor_scale3d(scale)
            smc.set_cast_shadow(bool(spec.get("cast_shadow", True)))
            if os.environ.get("AS2_VSM_PROBE") == "no_skirt_guardrail_tree_shadow" and aid in ("beijing_guardrails", "street_trees_rongjing", "road_network_beijing"):
                smc.set_cast_shadow(False)

            default_mat_id = spec.get("material", "concrete_light")
            overrides = spec.get("material_overrides") or {}

            if kind == "mesh":
                static_mats = sm.static_materials
                for slot_idx, sm_mat in enumerate(static_mats):
                    slot_name = str(sm_mat.material_slot_name)
                    target_mat_id = overrides.get(slot_name, slot_name)
                    mat_asset = materials.get(target_mat_id) or materials.get(default_mat_id) or fallback_mat
                    if mat_asset is not None:
                        smc.set_material(slot_idx, mat_asset)
            else:
                mat_asset = materials.get(default_mat_id) or fallback_mat
                if mat_asset is not None:
                    smc.set_material(0, mat_asset)

            spawned_count += 1

    return spawned_count


def spawn_level_cameras(actor_sub: unreal.EditorActorSubsystem, scene: dict) -> None:
    """Spawn CineCameraActors in the saved level for interactive inspection in UE Editor."""
    for cam in scene.get("cameras", []):
        cid = str(cam["id"])
        pos_m = list(cam["position_en_m"])
        base_z = float(pos_m[2]) if len(pos_m) >= 3 else 0.0
        eye_m = [float(pos_m[0]), float(pos_m[1]), base_z + float(cam.get("height_above_surface_m", 1.6))]
        loc = enu_to_ue_vec(eye_m)
        rot = unreal.Rotator(
            pitch=float(cam.get("pitch_deg", 0.0)),
            yaw=bearing_to_ue_yaw(float(cam.get("bearing_deg", 0.0))),
            roll=float(cam.get("roll_deg", 0.0)),
        )
        cam_actor = actor_sub.spawn_actor_from_class(unreal.CineCameraActor, loc, rot)
        cam_actor.set_actor_label(f"Cam_{cid}")
        cam_actor.tags = [GENERATED_TAG, "camera"]
        cc = cam_actor.get_cine_camera_component()
        hfov = float(cam.get("hfov_deg", 80.0))
        sensor_w = 36.0
        cc.filmback.sensor_width = sensor_w
        cc.filmback.sensor_height = sensor_w / float(cam.get("aspect_ratio", 16.0 / 9.0))
        cc.current_focal_length = sensor_w / (2.0 * math.tan(math.radians(hfov * 0.5)))


def render_views(
    actor_sub: unreal.EditorActorSubsystem,
    scene: dict,
    views: list[str],
    look: str,
    raw_output_dir: str,
    render_w: int,
    render_h: int,
    defer_single: bool = False,
) -> list[dict] | tuple:
    """Capture requested cameras via SceneCapture2D with locked exposure & ACES tone curve."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    lt = scene.get("lighting", {})
    exp_bias = float(lt.get("gray_exposure_bias", 0.0) if look == "gray" else lt.get("exposure_bias", 0.0))
    sat = 0.0 if look == "gray" else float(lt.get("saturation", 1.02))

    cam_map = {str(c["id"]): c for c in scene.get("cameras", [])}
    rendered: list[dict] = []

    rt = unreal.RenderingLibrary.create_render_target2d(
        world,
        render_w,
        render_h,
        unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB,
    )

    for vid in views:
        if vid not in cam_map:
            raise ValueError(f"Camera view {vid!r} not found in scene. Available: {list(cam_map.keys())}")
        cam = cam_map[vid]
        pos_m = list(cam["position_en_m"])
        base_z = float(pos_m[2]) if len(pos_m) >= 3 else 0.0
        eye_m = [float(pos_m[0]), float(pos_m[1]), base_z + float(cam.get("height_above_surface_m", 1.6))]
        loc = enu_to_ue_vec(eye_m)
        rot = unreal.Rotator(
            pitch=float(cam.get("pitch_deg", 0.0)),
            yaw=bearing_to_ue_yaw(float(cam.get("bearing_deg", 0.0))),
            roll=float(cam.get("roll_deg", 0.0)),
        )
        hfov = float(cam.get("hfov_deg", 80.0))

        cap = actor_sub.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
        cc = cap.capture_component2d
        cc.texture_target = rt
        cc.fov_angle = hfov
        cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
        cc.set_editor_property("capture_every_frame", False)
        cc.set_editor_property("capture_on_movement", False)
        cc.set_editor_property("always_persist_rendering_state", True)
        cc.set_editor_property("post_process_blend_weight", 1.0)

        pps = cc.get_editor_property("post_process_settings")
        pps.set_editor_property("override_auto_exposure_method", True)
        pps.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_BASIC)
        pps.set_editor_property("override_auto_exposure_min_brightness", True)
        pps.set_editor_property("auto_exposure_min_brightness", 1.0)
        pps.set_editor_property("override_auto_exposure_max_brightness", True)
        pps.set_editor_property("auto_exposure_max_brightness", 1.0)
        pps.set_editor_property("override_auto_exposure_bias", True)
        pps.set_editor_property("auto_exposure_bias", exp_bias)
        pps.set_editor_property("override_bloom_intensity", True)
        pps.set_editor_property("bloom_intensity", 0.12 if look != "gray" else 0.0)
        pps.set_editor_property("override_vignette_intensity", True)
        pps.set_editor_property("vignette_intensity", 0.08)
        pps.set_editor_property("override_color_saturation", True)
        pps.set_editor_property("color_saturation", unreal.Vector4(sat, sat, sat, 1.0))
        pps.set_editor_property("override_dynamic_global_illumination_method", True)
        pps.set_editor_property("dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.LUMEN)
        pps.set_editor_property("override_reflection_method", True)
        pps.set_editor_property("reflection_method", unreal.ReflectionMethod.LUMEN)
        if scene.get("r09_front_glass"):
            pps.set_editor_property("override_lumen_front_layer_translucency_reflections",True)
            pps.set_editor_property("lumen_front_layer_translucency_reflections",True)
        for lk, lv in (
            ("lumen_scene_view_distance", 42000.0),
            ("lumen_reflection_quality", 2.0),
            ("lumen_scene_lighting_quality", 2.0),
        ):
            try:
                pps.set_editor_property("override_" + lk, True)
                pps.set_editor_property(lk, lv)
            except Exception:
                pass
        cc.set_editor_property("post_process_settings", pps)
        if defer_single:
            if len(views) != 1:
                raise ValueError("Deferred capture takes one camera at a time")
            return cc, cap, rt, world

        # Warm up Lumen GI / shadows / SkyAtmosphere over multiple captures
        for _ in range(8):
            cc.capture_scene()

        fname = f"{vid}.png"
        unreal.RenderingLibrary.export_render_target(world, rt, raw_output_dir, fname)
        actor_sub.destroy_actor(cap)

        rendered.append(
            {
                "view_id": vid,
                "raw_png": str(Path(raw_output_dir) / fname),
                "eye_en_m": eye_m,
                "ue_location_cm": [loc.x, loc.y, loc.z],
                "ue_rotation_deg": {"pitch": rot.pitch, "yaw": rot.yaw, "roll": rot.roll},
                "hfov_deg": hfov,
            }
        )

    return rendered


def main() -> None:
    job_path = Path(os.environ["AUTOSIM2_CITYGEN_JOB"])
    job = json.loads(job_path.read_text(encoding="utf-8"))
    report_path = Path(job["report_path"])

    try:
        scene_path = Path(job["scene_json"])
        scene_dir = scene_path.parent
        scene = json.loads(scene_path.read_text(encoding="utf-8"))

        city_id = scene["city_id"]
        tile_id = scene["tile_id"]
        level_name = scene["level_name"]
        look = job["look"]
        views = list(job["views"])
        tile_content_root = f"{BASE_CONTENT_ROOT}/{city_id}/{tile_id}"
        map_path = f"{BASE_CONTENT_ROOT}/Maps/{level_name}"

        masters = ensure_master_materials()
        textures = import_textures(scene, scene_dir, tile_content_root)
        meshes = import_meshes(scene, scene_dir, tile_content_root)
        materials = build_material_instances(scene, look, masters, textures, tile_content_root)

        level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

        # Create fresh level or load & cleanly wipe existing level so reruns NEVER accumulate duplicates
        if unreal.EditorAssetLibrary.does_asset_exist(map_path):
            level_sub.load_level(map_path)
            _keep_classes = (
                "WorldSettings",
                "DefaultPhysicsVolume",
                "AbstractNavData",
                "Brush",
                "LevelBounds",
                "WorldPartitionMiniMap",
                "WorldDataLayers",
                "GameNetworkManager",
            )
            for existing in list(actor_sub.get_all_level_actors()):
                cls_name = existing.get_class().get_name()
                if GENERATED_TAG in list(existing.tags) or cls_name not in _keep_classes:
                    try:
                        actor_sub.destroy_actor(existing)
                    except Exception:
                        pass
        else:
            created = level_sub.new_level(map_path)
            if not created:
                raise RuntimeError(f"Failed to create new level at {map_path}")

        spawn_lighting_and_backdrop(actor_sub, scene, look, materials)
        spawned_count = spawn_scene_actors(actor_sub, scene, meshes, materials)
        spawn_level_cameras(actor_sub, scene)

        saved_ok = level_sub.save_current_level()
        if not saved_ok:
            raise RuntimeError(f"Failed to save level {map_path}")
        unreal.EditorAssetLibrary.save_directory(tile_content_root, only_if_is_dirty=True, recursive=True)

        # Explicitly reload the saved .umap to prove clean round-trip persistence
        loaded_ok = level_sub.load_level(map_path)
        all_level_actors = actor_sub.get_all_level_actors()
        tagged_actors = [a for a in all_level_actors if GENERATED_TAG in list(a.tags)]
        if len(tagged_actors) == 0:
            raise RuntimeError(f"Reloaded level {map_path} has 0 tagged CityGen actors!")
        labels = [a.get_actor_label() for a in tagged_actors]
        duplicate_labels = sorted({lbl for lbl in labels if labels.count(lbl) > 1})

        # Recapture skylight after level reopen so reflections & ambient stay consistent
        for a in all_level_actors:
            if isinstance(a, unreal.SkyLight):
                a.light_component.recapture_sky()

        rendered = render_views(
            actor_sub=actor_sub,
            scene=scene,
            views=views,
            look=look,
            raw_output_dir=job["raw_output_dir"],
            render_w=int(job["render_width"]),
            render_h=int(job["render_height"]),
        )

        report = {
            "ok": True,
            "city_id": city_id,
            "tile_id": tile_id,
            "level_name": level_name,
            "ue_map_path": map_path,
            "look": job["output_look"],
            "saved_ok": bool(saved_ok),
            "reloaded_ok": bool(loaded_ok),
            "spawned_scene_actors": spawned_count,
            "total_tagged_actors_after_reload": len(tagged_actors),
            "duplicate_actor_labels": duplicate_labels,
            "meshes_imported": sorted(meshes.keys()),
            "textures_imported": sorted(textures.keys()),
            "rendered_views": rendered,
        }
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        unreal.log(f"AUTOSIM2_CITYGEN_OK: {level_name} ({look}) views={views} actors={spawned_count} dups={len(duplicate_labels)}")

    except Exception as exc:
        err_report = {
            "ok": False,
            "error": str(exc),
            "traceback": traceback.format_exc(),
        }
        report_path.write_text(json.dumps(err_report, indent=2, ensure_ascii=False), encoding="utf-8")
        unreal.log_error("AUTOSIM2_CITYGEN_FAIL: " + traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
