"""
Route A (v2.1 GTA Street-Level Realism) — High-Speed Blender 4.2+ Cycles Scene Assembler,
Two-Sided Subsurface Foliage, Clear-Coat CC0 Automotive Paint, Refractive 3D Storefront Glass,
Linear-Space Optical Lens Halation Compositor, and 4K + Multi-Point 1.70m 360° Panorama Renderer.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

import bpy
import numpy as np
from mathutils import Vector

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "beijing_guomao"
COMPILED_DIR = OUT_ROOT / "compiled"
TEX_DIR = OUT_ROOT / "art" / "textures"
ROUTE_A_DIR = OUT_ROOT / "route_a"
RENDERS_DIR = ROUTE_A_DIR / "renders"
CFG_PATH = REPO_ROOT / "configs" / "cities" / "beijing_chaoyang_guomao.yaml"


def parse_cli() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--samples", type=int, default=64)
    p.add_argument("--res-scale", type=int, default=100)
    p.add_argument("--only-cams", type=str, default="")
    p.add_argument("--only-panos", type=str, default="")
    p.add_argument("--skip-pano", action="store_true")
    p.add_argument("--skip-render", action="store_true")
    return p.parse_args(argv)


def srgb_to_linear(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb_lin(rgb: List[float]) -> Tuple[float, float, float, float]:
    return (srgb_to_linear(rgb[0]), srgb_to_linear(rgb[1]), srgb_to_linear(rgb[2]), 1.0)


def enable_gpu_optix(scene: bpy.types.Scene) -> str:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    chosen = "CPU"
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == backend]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == backend
                scene.cycles.device = "GPU"
                chosen = f"{backend} ({gpus[0].name})"
                break
        except Exception:
            continue
    return chosen


def get_dusk_control_group() -> bpy.types.NodeTree:
    name = "GM_DuskControl"
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    ng = bpy.data.node_groups.new(name, "ShaderNodeTree")
    ng.interface.new_socket(name="NightFactor", in_out="OUTPUT", socket_type="NodeSocketFloat")
    ng.interface.new_socket(name="LampPower", in_out="OUTPUT", socket_type="NodeSocketFloat")
    out_n = ng.nodes.new("NodeGroupOutput")

    v_night = ng.nodes.new("ShaderNodeValue")
    v_night.label = "NightTransition"
    for fr, val in ((1, 0.0), (60, 0.25), (120, 0.92)):
        v_night.outputs[0].default_value = val
        v_night.outputs[0].keyframe_insert("default_value", frame=fr)

    v_lamp = ng.nodes.new("ShaderNodeValue")
    v_lamp.label = "LampMultiplier"
    for fr, val in ((1, 0.14), (60, 0.42), (120, 1.0)):
        v_lamp.outputs[0].default_value = val
        v_lamp.outputs[0].keyframe_insert("default_value", frame=fr)

    ng.links.new(v_night.outputs[0], out_n.inputs["NightFactor"])
    ng.links.new(v_lamp.outputs[0], out_n.inputs["LampPower"])
    return ng


SURFACE_SCAN_MAP = {
    "asphalt": ("asphalt_04", 4.6, 0.024),
    "asphalt_damaged": ("road_damaged_clean", 4.4, 0.026),
    "worn_asphalt": ("worn_asphalt", 4.8, 0.024),
    "oldroad": ("asphalt_02", 5.2, 0.022),
    "sidewalk": ("concrete_pavement", 2.2, 0.022),
    "square_pavers": ("square_concrete_pavers", 1.6, 0.018),
    "stone": ("granite_tile", 2.4, 0.012),
    "granite_02": ("granite_tile_02", 2.0, 0.012),
    "cast": ("concrete_pavers_02", 2.5, 0.016),
    "concrete": ("concrete_layers_02", 3.8, 0.024),
    "court": ("concrete_floor_worn_001", 5.0, 0.015),
    "roof": ("concrete_floor_worn_001", 5.5, 0.016),
    "plaster": ("grey_plaster_02", 3.0, 0.012),
    "brick": ("red_brick_03", 2.6, 0.024),
    "grass": ("forrest_ground_01", 3.8, 0.038),
    "soil": ("forrest_ground_01", 2.6, 0.035),
    "leaf_soil": ("forest_leaves_02", 1.4, 0.036),
    "bark": ("bark_willow_02", 1.4, 0.045),
    "bark_platanus": ("bark_platanus", 0.95, 0.042),
    "bark_hackberry": ("chinese_hackberry_bark", 0.85, 0.048),
    "bark_zelkova": ("japanese_zelkova_bark", 0.85, 0.040),
}


def _load_scan_image(ph_meta: Dict[str, Any], asset_id: str, channel: str) -> bpy.types.Image | None:
    entry = ph_meta.get(asset_id, {})
    fname = entry.get("maps", {}).get(channel)
    if not fname:
        return None
    fpath = TEX_DIR / fname
    if not fpath.exists():
        return None
    img = bpy.data.images.get(fname)
    if img is None:
        img = bpy.data.images.load(str(fpath), check_existing=True)
        if channel != "Diffuse":
            img.colorspace_settings.name = "Non-Color"
    return img


def _load_abs_image(path_str: str, non_color: bool = False) -> bpy.types.Image | None:
    if not path_str:
        return None
    p = Path(path_str)
    if not p.is_file():
        return None
    img = bpy.data.images.load(str(p), check_existing=True)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    return img


def build_cycles_material(spec: Dict[str, Any], ph_meta: Dict[str, Any], mat_cache: Dict[str, bpy.types.Material]) -> bpy.types.Material:
    cache_key = json.dumps(spec, sort_keys=True, ensure_ascii=False)
    if cache_key in mat_cache:
        return mat_cache[cache_key]

    mat = bpy.data.materials.new(name=spec["name"])
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    links = nt.links

    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs["BSDF"], out_n.inputs["Surface"])

    base_rgba = rgb_lin(spec["color"])
    rough = float(spec["rough"])
    metal = float(spec["metal"])
    emit = float(spec["emit"])
    kind = spec["kind"]
    tile_m = max(0.3, float(spec.get("tile_m", 3.0)))
    extra = spec.get("extra", {})

    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal

    dusk_grp = nt.nodes.new("ShaderNodeGroup")
    dusk_grp.node_tree = get_dusk_control_group()

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    attr_seed = nt.nodes.new("ShaderNodeAttribute")
    attr_seed.attribute_name = "panel_seed"

    # --- A. Botanical Two-Sided Subsurface Foliage (2K Supersampled Sprigs & Poly Haven CC0 Shrubs) ---
    if kind == "authored_foliage":
        mat.cycles.emission_sampling = "NONE"
        uv_n = nt.nodes.new("ShaderNodeUVMap")
        uv_n.uv_map = "UVMap"

        img_bc = _load_abs_image(extra.get("bc_path", ""), non_color=False)
        img_op = _load_abs_image(extra.get("op_path", ""), non_color=True)
        img_nor = _load_abs_image(extra.get("nor_path", ""), non_color=True)
        img_orm = _load_abs_image(extra.get("orm_path", ""), non_color=True)

        # Subtle per-instance botanical hue/value variation so neighboring instanced trees never look cloned!
        obj_info = nt.nodes.new("ShaderNodeObjectInfo")
        jit_ramp = nt.nodes.new("ShaderNodeMapRange")
        jit_ramp.inputs["To Min"].default_value = 0.86
        jit_ramp.inputs["To Max"].default_value = 1.15
        links.new(obj_info.outputs["Random"], jit_ramp.inputs["Value"])

        color_sock = None
        alpha_sock = None
        if img_bc is not None:
            t_bc = nt.nodes.new("ShaderNodeTexImage")
            t_bc.image = img_bc
            links.new(uv_n.outputs["UV"], t_bc.inputs["Vector"])
            bc_base_sock = t_bc.outputs["Color"]
            t_lin_f = extra.get("tint_linear")
            if t_lin_f and t_lin_f != [1.0, 1.0, 1.0]:
                tm_f = nt.nodes.new("ShaderNodeMix")
                tm_f.data_type = "RGBA"
                tm_f.blend_type = "MULTIPLY"
                tm_f.inputs["Factor"].default_value = 1.0
                links.new(bc_base_sock, tm_f.inputs["A"])
                tm_f.inputs["B"].default_value = (float(t_lin_f[0]), float(t_lin_f[1]), float(t_lin_f[2]), 1.0)
                bc_base_sock = tm_f.outputs["Result"]
            c_mul = nt.nodes.new("ShaderNodeMix")
            c_mul.data_type = "RGBA"
            c_mul.blend_type = "MULTIPLY"
            c_mul.inputs["Factor"].default_value = 0.85
            links.new(bc_base_sock, c_mul.inputs["A"])
            links.new(jit_ramp.outputs["Result"], c_mul.inputs["B"])
            color_sock = c_mul.outputs["Result"]
            alpha_sock = t_bc.outputs["Alpha"]

        if img_op is not None:
            t_op = nt.nodes.new("ShaderNodeTexImage")
            t_op.image = img_op
            links.new(uv_n.outputs["UV"], t_op.inputs["Vector"])
            alpha_sock = t_op.outputs["Color"]

        if img_orm is not None:
            t_orm = nt.nodes.new("ShaderNodeTexImage")
            t_orm.image = img_orm
            links.new(uv_n.outputs["UV"], t_orm.inputs["Vector"])
            sep_orm = nt.nodes.new("ShaderNodeSeparateColor")
            links.new(t_orm.outputs["Color"], sep_orm.inputs["Color"])
            links.new(sep_orm.outputs["Green"], bsdf.inputs["Roughness"])
            if color_sock is not None:
                ao_mix = nt.nodes.new("ShaderNodeMix")
                ao_mix.data_type = "RGBA"
                ao_mix.blend_type = "MULTIPLY"
                ao_mix.inputs["Factor"].default_value = 0.36
                links.new(color_sock, ao_mix.inputs["A"])
                links.new(sep_orm.outputs["Red"], ao_mix.inputs["B"])
                color_sock = ao_mix.outputs["Result"]

        if color_sock is not None:
            links.new(color_sock, bsdf.inputs["Base Color"])

        if img_nor is not None:
            t_nor = nt.nodes.new("ShaderNodeTexImage")
            t_nor.image = img_nor
            links.new(uv_n.outputs["UV"], t_nor.inputs["Vector"])
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.uv_map = "UVMap"
            nmap.inputs["Strength"].default_value = 0.65
            links.new(t_nor.outputs["Color"], nmap.inputs["Color"])
            links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

        # Physical Front-Lit Subsurface Scattering (Christensen-Burley for 3x faster OptiX leaf BVH!) + Back-Lit Leaf Translucency!
        sss_col = rgb_lin(extra.get("sss_rgb", [0.42, 0.58, 0.16]))
        if hasattr(bsdf, "subsurface_method"):
            bsdf.subsurface_method = "BURLEY"
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.34
            if "Subsurface Scale" in bsdf.inputs:
                bsdf.inputs["Subsurface Scale"].default_value = 0.045
        trans_bsdf = nt.nodes.new("ShaderNodeBsdfTranslucent")
        if color_sock is not None:
            sss_tint = nt.nodes.new("ShaderNodeMix")
            sss_tint.data_type = "RGBA"
            sss_tint.blend_type = "MIX"
            sss_tint.inputs["Factor"].default_value = 0.45
            links.new(color_sock, sss_tint.inputs["A"])
            sss_tint.inputs["B"].default_value = sss_col
            links.new(sss_tint.outputs["Result"], trans_bsdf.inputs["Color"])
        else:
            trans_bsdf.inputs["Color"].default_value = sss_col

        foliage_mix = nt.nodes.new("ShaderNodeMixShader")
        foliage_mix.inputs["Fac"].default_value = 0.28
        links.new(bsdf.outputs["BSDF"], foliage_mix.inputs[1])
        links.new(trans_bsdf.outputs["BSDF"], foliage_mix.inputs[2])

        if alpha_sock is not None:
            cut = nt.nodes.new("ShaderNodeMath")
            cut.operation = "GREATER_THAN"
            cut.inputs[1].default_value = float(extra.get("alpha_cutoff", 0.36))
            links.new(alpha_sock, cut.inputs[0])
            tr_clear = nt.nodes.new("ShaderNodeBsdfTransparent")
            cut_mix = nt.nodes.new("ShaderNodeMixShader")
            links.new(cut.outputs["Value"], cut_mix.inputs["Fac"])
            links.new(tr_clear.outputs["BSDF"], cut_mix.inputs[1])
            links.new(foliage_mix.outputs["Shader"], cut_mix.inputs[2])
            links.new(cut_mix.outputs["Shader"], out_n.inputs["Surface"])
        else:
            links.new(foliage_mix.outputs["Shader"], out_n.inputs["Surface"])

    elif kind == "foliage_3d":
        mat.cycles.emission_sampling = "NONE"
        sss_col = rgb_lin(extra.get("sss_rgb", [0.45, 0.62, 0.16]))
        trans_bsdf = nt.nodes.new("ShaderNodeBsdfTranslucent")
        trans_bsdf.inputs["Color"].default_value = sss_col
        foliage_mix = nt.nodes.new("ShaderNodeMixShader")
        foliage_mix.inputs["Fac"].default_value = 0.28
        links.new(bsdf.outputs["BSDF"], foliage_mix.inputs[1])
        links.new(trans_bsdf.outputs["BSDF"], foliage_mix.inputs[2])
        links.new(foliage_mix.outputs["Shader"], out_n.inputs["Surface"])

    # --- B. CC0 Scanned Automotive Clear-Coat Paint (Glossy Bodywork + Matte Rubber Tyres via ORM!) ---
    elif kind == "authored_car":
        mat.cycles.emission_sampling = "NONE"
        uv_n = nt.nodes.new("ShaderNodeUVMap")
        uv_n.uv_map = "UVMap"
        img_bc = _load_abs_image(extra.get("bc_path", ""), non_color=False)
        img_orm = _load_abs_image(extra.get("orm_path", ""), non_color=True)
        img_nor = _load_abs_image(extra.get("nor_path", ""), non_color=True)

        t_bc = None
        if img_bc is not None:
            t_bc = nt.nodes.new("ShaderNodeTexImage")
            t_bc.image = img_bc
            links.new(uv_n.outputs["UV"], t_bc.inputs["Vector"])
            links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])

        if img_orm is not None:
            t_orm = nt.nodes.new("ShaderNodeTexImage")
            t_orm.image = img_orm
            links.new(uv_n.outputs["UV"], t_orm.inputs["Vector"])
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            links.new(t_orm.outputs["Color"], sep.inputs["Color"])

            if t_bc is not None:
                ao_r = nt.nodes.new("ShaderNodeMapRange")
                ao_r.inputs["To Min"].default_value = 0.58
                ao_r.inputs["To Max"].default_value = 1.0
                links.new(sep.outputs["Red"], ao_r.inputs["Value"])
                ao_m = nt.nodes.new("ShaderNodeMix")
                ao_m.data_type = "RGBA"
                ao_m.blend_type = "MULTIPLY"
                ao_m.inputs["Factor"].default_value = 1.0
                links.new(t_bc.outputs["Color"], ao_m.inputs["A"])
                links.new(ao_r.outputs["Result"], ao_m.inputs["B"])
                links.new(ao_m.outputs["Result"], bsdf.inputs["Base Color"])

            ro_r = nt.nodes.new("ShaderNodeMapRange")
            ro_r.inputs["From Min"].default_value = 0.0
            ro_r.inputs["From Max"].default_value = 0.94
            ro_r.inputs["To Min"].default_value = 0.11
            ro_r.inputs["To Max"].default_value = 0.68
            links.new(sep.outputs["Green"], ro_r.inputs["Value"])
            links.new(ro_r.outputs["Result"], bsdf.inputs["Roughness"])
            links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

            # Mask clear-coat onto painted body panels (low roughness) while keeping rubber tyres matte!
            if "Coat Weight" in bsdf.inputs:
                coat_mask = nt.nodes.new("ShaderNodeMapRange")
                coat_mask.inputs["From Min"].default_value = 0.62
                coat_mask.inputs["From Max"].default_value = 0.34
                coat_mask.inputs["To Min"].default_value = 0.0
                coat_mask.inputs["To Max"].default_value = 0.92
                links.new(sep.outputs["Green"], coat_mask.inputs["Value"])
                links.new(coat_mask.outputs["Result"], bsdf.inputs["Coat Weight"])
                bsdf.inputs["Coat Roughness"].default_value = 0.024

        if img_nor is not None:
            t_nor = nt.nodes.new("ShaderNodeTexImage")
            t_nor.image = img_nor
            links.new(uv_n.outputs["UV"], t_nor.inputs["Vector"])
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.uv_map = "UVMap"
            nmap.inputs["Strength"].default_value = 0.24
            links.new(t_nor.outputs["Color"], nmap.inputs["Color"])
            links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    # --- C. Poly Haven CC0 3D Streetscape & Authored Tiled PBR Facades/Roofs ---
    elif kind in ("authored_pbr", "authored_masked"):
        mat.cycles.emission_sampling = "NONE"
        uv_n = nt.nodes.new("ShaderNodeUVMap")
        uv_n.uv_map = "UVMap"
        uv_sock = uv_n.outputs["UV"]
        if extra.get("world_uv_tile", False):
            uv_sc = nt.nodes.new("ShaderNodeVectorMath")
            uv_sc.operation = "SCALE"
            uv_sc.inputs["Scale"].default_value = 1.0 / tile_m
            links.new(uv_n.outputs["UV"], uv_sc.inputs["Vector"])
            uv_sock = uv_sc.outputs["Vector"]

        img_bc = _load_abs_image(extra.get("bc_path", ""), non_color=False)
        img_orm = _load_abs_image(extra.get("orm_path", ""), non_color=True)
        img_nor = _load_abs_image(extra.get("nor_path", ""), non_color=True)

        t_bc = None
        bc_col_sock = None
        if img_bc is not None:
            t_bc = nt.nodes.new("ShaderNodeTexImage")
            t_bc.image = img_bc
            links.new(uv_sock, t_bc.inputs["Vector"])
            bc_col_sock = t_bc.outputs["Color"]
            t_lin_p = extra.get("tint_linear")
            if t_lin_p and t_lin_p != [1.0, 1.0, 1.0]:
                tm_p = nt.nodes.new("ShaderNodeMix")
                tm_p.data_type = "RGBA"
                tm_p.blend_type = "MULTIPLY"
                tm_p.inputs["Factor"].default_value = 1.0
                links.new(bc_col_sock, tm_p.inputs["A"])
                tm_p.inputs["B"].default_value = (float(t_lin_p[0]), float(t_lin_p[1]), float(t_lin_p[2]), 1.0)
                bc_col_sock = tm_p.outputs["Result"]
            links.new(bc_col_sock, bsdf.inputs["Base Color"])

        if img_orm is not None:
            t_orm = nt.nodes.new("ShaderNodeTexImage")
            t_orm.image = img_orm
            links.new(uv_sock, t_orm.inputs["Vector"])
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            links.new(t_orm.outputs["Color"], sep.inputs["Color"])
            links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
            links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
            if bc_col_sock is not None:
                ao_m = nt.nodes.new("ShaderNodeMix")
                ao_m.data_type = "RGBA"
                ao_m.blend_type = "MULTIPLY"
                ao_m.inputs["Factor"].default_value = 0.72
                links.new(bc_col_sock, ao_m.inputs["A"])
                links.new(sep.outputs["Red"], ao_m.inputs["B"])
                links.new(ao_m.outputs["Result"], bsdf.inputs["Base Color"])
            if extra.get("window_night_glow", False):
                # Dusk interior window glow masked onto smooth glass panes (ORM.Green < 0.25)
                gl_m = nt.nodes.new("ShaderNodeMapRange")
                gl_m.inputs["From Min"].default_value = 0.28
                gl_m.inputs["From Max"].default_value = 0.14
                links.new(sep.outputs["Green"], gl_m.inputs["Value"])
                wn_n = nt.nodes.new("ShaderNodeTexNoise")
                wn_n.inputs["Scale"].default_value = 0.18
                links.new(tex_coord.outputs["Object"], wn_n.inputs["Vector"])
                wn_r = nt.nodes.new("ShaderNodeMapRange")
                wn_r.inputs["From Min"].default_value = 0.50
                wn_r.inputs["From Max"].default_value = 0.68
                links.new(wn_n.outputs["Fac"], wn_r.inputs["Value"])
                m1 = nt.nodes.new("ShaderNodeMath")
                m1.operation = "MULTIPLY"
                links.new(gl_m.outputs["Result"], m1.inputs[0])
                links.new(wn_r.outputs["Result"], m1.inputs[1])
                m2 = nt.nodes.new("ShaderNodeMath")
                m2.operation = "MULTIPLY"
                links.new(m1.outputs["Value"], m2.inputs[0])
                links.new(dusk_grp.outputs["NightFactor"], m2.inputs[1])
                m3 = nt.nodes.new("ShaderNodeMath")
                m3.operation = "MULTIPLY"
                m3.inputs[1].default_value = 1.85
                links.new(m2.outputs["Value"], m3.inputs[0])
                bsdf.inputs["Emission Color"].default_value = rgb_lin([1.0, 0.80, 0.52])
                links.new(m3.outputs["Value"], bsdf.inputs["Emission Strength"])

        if img_nor is not None:
            t_nor = nt.nodes.new("ShaderNodeTexImage")
            t_nor.image = img_nor
            links.new(uv_sock, t_nor.inputs["Vector"])
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.uv_map = "UVMap"
            nmap.inputs["Strength"].default_value = 0.85
            links.new(t_nor.outputs["Color"], nmap.inputs["Color"])
            links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

        if kind == "authored_masked" and t_bc is not None:
            cut = nt.nodes.new("ShaderNodeMath")
            cut.operation = "GREATER_THAN"
            cut.inputs[1].default_value = float(extra.get("alpha_cutoff", 0.42))
            links.new(t_bc.outputs["Alpha"], cut.inputs[0])
            tr_clear = nt.nodes.new("ShaderNodeBsdfTransparent")
            cut_mix = nt.nodes.new("ShaderNodeMixShader")
            links.new(cut.outputs["Value"], cut_mix.inputs["Fac"])
            links.new(tr_clear.outputs["BSDF"], cut_mix.inputs[1])
            links.new(bsdf.outputs["BSDF"], cut_mix.inputs[2])
            links.new(cut_mix.outputs["Shader"], out_n.inputs["Surface"])

    # --- D. Refractive Storefront Clear Glass (3.2m 3D Lit Interiors + Shadow-Ray Bypass!) ---
    elif kind == "storefront_glass":
        mat.cycles.emission_sampling = "NONE"
        bsdf.inputs["Base Color"].default_value = (0.88, 0.94, 0.96, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.025
        bsdf.inputs["IOR"].default_value = 1.50
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.90
        lp = nt.nodes.new("ShaderNodeLightPath")
        tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr_sh.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
        sh_mix = nt.nodes.new("ShaderNodeMixShader")
        links.new(lp.outputs["Is Shadow Ray"], sh_mix.inputs["Fac"])
        links.new(bsdf.outputs["BSDF"], sh_mix.inputs[1])
        links.new(tr_sh.outputs["BSDF"], sh_mix.inputs[2])
        links.new(sh_mix.outputs["Shader"], out_n.inputs["Surface"])

    # --- 1. Architectural Coated Curtain-Wall Glass (China Zun, CCTV, CWTC 3A/3B, CBD offices) ---
    elif kind == "curtain_glass":
        bsdf.inputs["Metallic"].default_value = max(0.34, metal)
        bsdf.inputs["IOR"].default_value = 1.51
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.72
            bsdf.inputs["Coat Roughness"].default_value = 0.042

        ramp_day = nt.nodes.new("ShaderNodeMapRange")
        ramp_day.inputs["From Min"].default_value = 0.0
        ramp_day.inputs["From Max"].default_value = 1.0
        ramp_day.inputs["To Min"].default_value = 0.52
        ramp_day.inputs["To Max"].default_value = 1.18
        links.new(attr_seed.outputs["Fac"], ramp_day.inputs["Value"])

        mix_col = nt.nodes.new("ShaderNodeMix")
        mix_col.data_type = "RGBA"
        mix_col.blend_type = "MULTIPLY"
        mix_col.inputs["Factor"].default_value = 0.85
        mix_col.inputs["A"].default_value = base_rgba
        links.new(ramp_day.outputs["Result"], mix_col.inputs["B"])
        links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

        noise_w = nt.nodes.new("ShaderNodeTexNoise")
        noise_w.inputs["Scale"].default_value = 0.28
        noise_w.inputs["Detail"].default_value = 2.0
        links.new(tex_coord.outputs["Object"], noise_w.inputs["Vector"])
        bump_g = nt.nodes.new("ShaderNodeBump")
        bump_g.inputs["Strength"].default_value = 0.065
        bump_g.inputs["Distance"].default_value = 0.03
        links.new(noise_w.outputs["Fac"], bump_g.inputs["Height"])
        links.new(bump_g.outputs["Normal"], bsdf.inputs["Normal"])

        geom_p = nt.nodes.new("ShaderNodeNewGeometry")
        sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
        links.new(geom_p.outputs["Position"], sep_p.inputs["Vector"])

        fl_pp = nt.nodes.new("ShaderNodeMath")
        fl_pp.operation = "PINGPONG"
        fl_pp.inputs[1].default_value = 2.05
        links.new(sep_p.outputs["Z"], fl_pp.inputs[0])
        fl_mask = nt.nodes.new("ShaderNodeMapRange")
        fl_mask.inputs["From Min"].default_value = 0.36
        fl_mask.inputs["From Max"].default_value = 0.52
        links.new(fl_pp.outputs["Value"], fl_mask.inputs["Value"])

        xy_sum = nt.nodes.new("ShaderNodeMath")
        xy_sum.operation = "ADD"
        links.new(sep_p.outputs["X"], xy_sum.inputs[0])
        links.new(sep_p.outputs["Y"], xy_sum.inputs[1])
        rm_pp = nt.nodes.new("ShaderNodeMath")
        rm_pp.operation = "PINGPONG"
        rm_pp.inputs[1].default_value = 1.70
        links.new(xy_sum.outputs["Value"], rm_pp.inputs[0])
        rm_mullion = nt.nodes.new("ShaderNodeMapRange")
        rm_mullion.inputs["From Min"].default_value = 0.12
        rm_mullion.inputs["From Max"].default_value = 0.22
        links.new(rm_pp.outputs["Value"], rm_mullion.inputs["Value"])

        room_cell = nt.nodes.new("ShaderNodeTexVoronoi")
        room_cell.voronoi_dimensions = "3D"
        room_cell.inputs["Scale"].default_value = 0.28
        room_cell.inputs["Randomness"].default_value = 0.0
        links.new(geom_p.outputs["Position"], room_cell.inputs["Vector"])

        seed_mix = nt.nodes.new("ShaderNodeMix")
        seed_mix.data_type = "FLOAT"
        seed_mix.inputs["Factor"].default_value = 0.52
        links.new(attr_seed.outputs["Fac"], seed_mix.inputs["A"])
        links.new(room_cell.outputs["Color"], seed_mix.inputs["B"])

        gt_lit = nt.nodes.new("ShaderNodeMapRange")
        gt_lit.inputs["From Min"].default_value = 0.56
        gt_lit.inputs["From Max"].default_value = 0.72
        links.new(seed_mix.outputs["Result"], gt_lit.inputs["Value"])

        fract_math = nt.nodes.new("ShaderNodeMath")
        fract_math.operation = "PINGPONG"
        fract_math.inputs[1].default_value = 0.22
        links.new(seed_mix.outputs["Result"], fract_math.inputs[0])

        temp_mix = nt.nodes.new("ShaderNodeMix")
        temp_mix.data_type = "RGBA"
        temp_mix.inputs["A"].default_value = rgb_lin([1.0, 0.82, 0.55])
        temp_mix.inputs["B"].default_value = rgb_lin([0.76, 0.90, 1.0])
        links.new(fract_math.outputs["Value"], temp_mix.inputs["Factor"])

        mul_slab = nt.nodes.new("ShaderNodeMath")
        mul_slab.operation = "MULTIPLY"
        links.new(gt_lit.outputs["Result"], mul_slab.inputs[0])
        links.new(fl_mask.outputs["Result"], mul_slab.inputs[1])

        mul_bay = nt.nodes.new("ShaderNodeMath")
        mul_bay.operation = "MULTIPLY"
        links.new(mul_slab.outputs["Value"], mul_bay.inputs[0])
        links.new(rm_mullion.outputs["Result"], mul_bay.inputs[1])

        mul_night = nt.nodes.new("ShaderNodeMath")
        mul_night.operation = "MULTIPLY"
        links.new(mul_bay.outputs["Value"], mul_night.inputs[0])
        links.new(dusk_grp.outputs["NightFactor"], mul_night.inputs[1])

        mul_gain = nt.nodes.new("ShaderNodeMath")
        mul_gain.operation = "MULTIPLY"
        mul_gain.inputs[1].default_value = 2.45
        links.new(mul_night.outputs["Value"], mul_gain.inputs[0])

        links.new(temp_mix.outputs["Result"], bsdf.inputs["Emission Color"])
        links.new(mul_gain.outputs["Value"], bsdf.inputs["Emission Strength"])

    elif kind == "clear_glass":
        bsdf.inputs["Roughness"].default_value = 0.04
        bsdf.inputs["IOR"].default_value = 1.50
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.72

    elif kind == "water":
        bsdf.inputs["Roughness"].default_value = 0.035
        bsdf.inputs["IOR"].default_value = 1.333
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.88
        ripple = nt.nodes.new("ShaderNodeTexNoise")
        ripple.inputs["Scale"].default_value = 2.4
        ripple.inputs["Detail"].default_value = 4.0
        links.new(tex_coord.outputs["Object"], ripple.inputs["Vector"])
        bump_w = nt.nodes.new("ShaderNodeBump")
        bump_w.inputs["Strength"].default_value = 0.038
        bump_w.inputs["Distance"].default_value = 0.015
        links.new(ripple.outputs["Fac"], bump_w.inputs["Height"])
        links.new(bump_w.outputs["Normal"], bsdf.inputs["Normal"])

    # --- E. High-Res Authored 0..1 UV Illuminated Commercial Posters, Menus, LED Billboards & 220m Sky-Screen ---
    elif kind == "authored_emissive":
        uv_n = nt.nodes.new("ShaderNodeUVMap")
        uv_n.uv_map = "UVMap"
        uv_sock_e = uv_n.outputs["UV"]
        is_tiled_e = bool(extra.get("world_uv_tile", False))
        if is_tiled_e:
            uv_sc_e = nt.nodes.new("ShaderNodeVectorMath")
            uv_sc_e.operation = "SCALE"
            uv_sc_e.inputs["Scale"].default_value = 1.0 / tile_m
            links.new(uv_n.outputs["UV"], uv_sc_e.inputs["Vector"])
            uv_sock_e = uv_sc_e.outputs["Vector"]
        img_bc = _load_abs_image(extra.get("bc_path", ""), non_color=False)
        bsdf.inputs["Roughness"].default_value = 0.16
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.45
            bsdf.inputs["Coat Roughness"].default_value = 0.04
        if img_bc is not None:
            t_bc = nt.nodes.new("ShaderNodeTexImage")
            t_bc.image = img_bc
            t_bc.extension = "REPEAT" if is_tiled_e else "EXTEND"
            links.new(uv_sock_e, t_bc.inputs["Vector"])
            links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])
            links.new(t_bc.outputs["Color"], bsdf.inputs["Emission Color"])
        else:
            bsdf.inputs["Emission Color"].default_value = base_rgba
        # Calibrated luminance: vivid & legible in 8.2-energy sun without clipping white, glowing richly at dusk!
        add_em = nt.nodes.new("ShaderNodeMath")
        add_em.operation = "ADD"
        add_em.inputs[1].default_value = 0.62
        links.new(dusk_grp.outputs["LampPower"], add_em.inputs[0])
        mul_em = nt.nodes.new("ShaderNodeMath")
        mul_em.operation = "MULTIPLY"
        mul_em.inputs[0].default_value = max(0.8, emit * 0.82)
        links.new(add_em.outputs["Value"], mul_em.inputs[1])
        links.new(mul_em.outputs["Value"], bsdf.inputs["Emission Strength"])

    # --- 2. Emissive Storefront Interiors, Signage, Crowns, Streetlamps & Vehicle Lights ---
    elif kind in ("lantern_glow", "crown_glow", "streetlamp", "signal") or emit > 0.05:
        bsdf.inputs["Emission Color"].default_value = base_rgba
        mul_em = nt.nodes.new("ShaderNodeMath")
        mul_em.operation = "MULTIPLY"
        mul_em.inputs[0].default_value = max(0.5, emit)
        if kind == "signal" or "室内·" in spec["name"] or "店招·" in spec["name"] or "地铁·" in spec["name"]:
            # Ground-floor shop interiors, signs & subway totems stay warmly illuminated even during daytime!
            add_base = nt.nodes.new("ShaderNodeMath")
            add_base.operation = "ADD"
            add_base.inputs[1].default_value = 0.75 if kind != "signal" else 1.0
            links.new(dusk_grp.outputs["LampPower"], add_base.inputs[0])
            links.new(add_base.outputs["Value"], mul_em.inputs[1])
        else:
            add_base = nt.nodes.new("ShaderNodeMath")
            add_base.operation = "ADD"
            add_base.inputs[1].default_value = 0.22 if kind in ("lantern_glow", "crown_glow") else 0.14
            links.new(dusk_grp.outputs["LampPower"], add_base.inputs[0])
            links.new(add_base.outputs["Value"], mul_em.inputs[1])
        links.new(mul_em.outputs["Value"], bsdf.inputs["Emission Strength"])

    # --- 3. Distant Horizon City Massing ---
    elif kind == "distant_city":
        pos_out = tex_coord.outputs["Object"]
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        links.new(pos_out, sep.inputs["Vector"])
        fl_mod = nt.nodes.new("ShaderNodeMath")
        fl_mod.operation = "PINGPONG"
        fl_mod.inputs[1].default_value = 1.8
        links.new(sep.outputs["Z"], fl_mod.inputs[0])
        win_band = nt.nodes.new("ShaderNodeMapRange")
        win_band.inputs["From Min"].default_value = 0.55
        win_band.inputs["From Max"].default_value = 0.85
        links.new(fl_mod.outputs["Value"], win_band.inputs["Value"])
        d_noise = nt.nodes.new("ShaderNodeTexNoise")
        d_noise.inputs["Scale"].default_value = 0.16
        links.new(pos_out, d_noise.inputs["Vector"])
        mul_d1 = nt.nodes.new("ShaderNodeMath")
        mul_d1.operation = "MULTIPLY"
        links.new(win_band.outputs["Result"], mul_d1.inputs[0])
        links.new(d_noise.outputs["Fac"], mul_d1.inputs[1])
        mul_d2 = nt.nodes.new("ShaderNodeMath")
        mul_d2.operation = "MULTIPLY"
        links.new(mul_d1.outputs["Value"], mul_d2.inputs[0])
        links.new(dusk_grp.outputs["NightFactor"], mul_d2.inputs[1])
        bsdf.inputs["Emission Color"].default_value = rgb_lin([1.0, 0.78, 0.50])
        links.new(mul_d2.outputs["Value"], bsdf.inputs["Emission Strength"])

    # --- 4. Physical Poly Haven CC0 Scanned Surfaces (Roads, Pavers, Granite, Concrete, Barks, Leaf Soil) ---
    elif kind in SURFACE_SCAN_MAP:
        scan_id, default_scale, bump_dist = SURFACE_SCAN_MAP[kind]
        uv_node = nt.nodes.new("ShaderNodeUVMap")
        uv_node.uv_map = "UVMap"
        scale_vec = nt.nodes.new("ShaderNodeVectorMath")
        scale_vec.operation = "SCALE"
        scale_vec.inputs["Scale"].default_value = 1.0 / (tile_m if tile_m > 0 else default_scale)
        links.new(uv_node.outputs["UV"], scale_vec.inputs["Vector"])

        img_diff = _load_scan_image(ph_meta, scan_id, "Diffuse")
        img_rough = _load_scan_image(ph_meta, scan_id, "Rough")
        img_nor = _load_scan_image(ph_meta, scan_id, "nor_gl")

        base_out = None
        if img_diff is not None:
            t_diff = nt.nodes.new("ShaderNodeTexImage")
            t_diff.image = img_diff
            links.new(scale_vec.outputs["Vector"], t_diff.inputs["Vector"])

            bw = nt.nodes.new("ShaderNodeRGBToBW")
            links.new(t_diff.outputs["Color"], bw.inputs["Color"])
            gain = nt.nodes.new("ShaderNodeMapRange")
            gain.inputs["From Min"].default_value = 0.08
            gain.inputs["From Max"].default_value = 0.82
            gain.inputs["To Min"].default_value = 0.58
            gain.inputs["To Max"].default_value = 1.34
            links.new(bw.outputs["Val"], gain.inputs["Value"])

            tint_mix = nt.nodes.new("ShaderNodeMix")
            tint_mix.data_type = "RGBA"
            tint_mix.blend_type = "MULTIPLY"
            tint_mix.inputs["Factor"].default_value = 0.85
            tint_mix.inputs["A"].default_value = base_rgba
            links.new(gain.outputs["Result"], tint_mix.inputs["B"])
            base_out = tint_mix.outputs["Result"]

        macro_n = nt.nodes.new("ShaderNodeTexNoise")
        macro_n.inputs["Scale"].default_value = 0.09
        macro_n.inputs["Detail"].default_value = 4.0
        links.new(tex_coord.outputs["Object"], macro_n.inputs["Vector"])
        macro_r = nt.nodes.new("ShaderNodeMapRange")
        macro_r.inputs["To Min"].default_value = 0.80
        macro_r.inputs["To Max"].default_value = 1.18
        links.new(macro_n.outputs["Fac"], macro_r.inputs["Value"])

        if base_out is not None:
            w_mix = nt.nodes.new("ShaderNodeMix")
            w_mix.data_type = "RGBA"
            w_mix.blend_type = "MULTIPLY"
            w_mix.inputs["Factor"].default_value = 0.78
            links.new(base_out, w_mix.inputs["A"])
            links.new(macro_r.outputs["Result"], w_mix.inputs["B"])
            base_out = w_mix.outputs["Result"]

        rough_out = None
        if img_rough is not None:
            t_ro = nt.nodes.new("ShaderNodeTexImage")
            t_ro.image = img_rough
            links.new(scale_vec.outputs["Vector"], t_ro.inputs["Vector"])
            ro_mix = nt.nodes.new("ShaderNodeMix")
            ro_mix.data_type = "FLOAT"
            ro_mix.inputs["Factor"].default_value = 0.62
            ro_mix.inputs["A"].default_value = rough
            links.new(t_ro.outputs["Color"], ro_mix.inputs["B"])
            rough_out = ro_mix.outputs["Result"]

        if kind in ("asphalt", "asphalt_damaged"):
            rp_attr = nt.nodes.new("ShaderNodeAttribute")
            rp_attr.attribute_name = "road_profile"
            rp_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            links.new(rp_attr.outputs["Vector"], rp_sep.inputs["Vector"])
            mod_lane = nt.nodes.new("ShaderNodeMath")
            mod_lane.operation = "PINGPONG"
            mod_lane.inputs[1].default_value = 1.75
            links.new(rp_sep.outputs["X"], mod_lane.inputs[0])
            tyre_band = nt.nodes.new("ShaderNodeMapRange")
            tyre_band.inputs["From Min"].default_value = 0.55
            tyre_band.inputs["From Max"].default_value = 1.15
            tyre_band.inputs["To Min"].default_value = 0.86
            tyre_band.inputs["To Max"].default_value = 1.05
            links.new(mod_lane.outputs["Value"], tyre_band.inputs["Value"])
            if base_out is not None:
                t_burn = nt.nodes.new("ShaderNodeMix")
                t_burn.data_type = "RGBA"
                t_burn.blend_type = "MULTIPLY"
                t_burn.inputs["Factor"].default_value = 0.68
                links.new(base_out, t_burn.inputs["A"])
                links.new(tyre_band.outputs["Result"], t_burn.inputs["B"])
                base_out = t_burn.outputs["Result"]

        if base_out is not None:
            links.new(base_out, bsdf.inputs["Base Color"])
        if rough_out is not None:
            links.new(rough_out, bsdf.inputs["Roughness"])

        if img_nor is not None:
            t_nor = nt.nodes.new("ShaderNodeTexImage")
            t_nor.image = img_nor
            links.new(scale_vec.outputs["Vector"], t_nor.inputs["Vector"])
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.space = "TANGENT"
            nmap.uv_map = "UVMap"
            nmap.inputs["Strength"].default_value = 1.02
            links.new(t_nor.outputs["Color"], nmap.inputs["Color"])

            grit = nt.nodes.new("ShaderNodeTexNoise")
            grit.inputs["Scale"].default_value = 26.0
            links.new(tex_coord.outputs["Object"], grit.inputs["Vector"])
            bump_s = nt.nodes.new("ShaderNodeBump")
            bump_s.inputs["Strength"].default_value = 0.16
            bump_s.inputs["Distance"].default_value = bump_dist
            links.new(grit.outputs["Fac"], bump_s.inputs["Height"])
            links.new(nmap.outputs["Normal"], bump_s.inputs["Normal"])
            links.new(bump_s.outputs["Normal"], bsdf.inputs["Normal"])

    elif kind == "car_paint":
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.88
            bsdf.inputs["Coat Roughness"].default_value = 0.028

    mat_cache[cache_key] = mat
    return mat


def create_fast_mesh(name: str, npz_path: Path, mats: List[bpy.types.Material]) -> Tuple[bpy.types.Mesh, np.ndarray]:
    with np.load(npz_path) as data:
        verts = np.array(data["verts"], dtype=np.float32, copy=True)
        loops = np.ascontiguousarray(data["loops"], dtype=np.int32)
        starts = np.ascontiguousarray(data["loop_starts"], dtype=np.int32)
        totals = np.ascontiguousarray(data["loop_totals"], dtype=np.int32)
        mat_ids = np.ascontiguousarray(data["mat_indices"], dtype=np.int32)
        seeds = np.ascontiguousarray(data["panel_seeds"], dtype=np.float32)
        smooth = np.ascontiguousarray(data["smooth_flags"], dtype=np.bool_)
        uvs = np.ascontiguousarray(data["uvs"], dtype=np.float32)
        vnormals = np.ascontiguousarray(data["vert_normals"], dtype=np.float32) if "vert_normals" in data.files else None
        point_attrs = {k[5:]: np.ascontiguousarray(data[k], dtype=np.float32) for k in data.files if k.startswith("attr_")}

    n_verts = len(verts) // 3
    n_loops = len(loops)
    n_faces = len(starts)

    me = bpy.data.meshes.new(name)
    me.vertices.add(n_verts)
    me.loops.add(n_loops)
    me.polygons.add(n_faces)

    me.vertices.foreach_set("co", verts)
    me.loops.foreach_set("vertex_index", loops)
    me.polygons.foreach_set("loop_start", starts)
    me.polygons.foreach_set("loop_total", totals)

    unique_m, remapped = np.unique(mat_ids, return_inverse=True)
    for mid in unique_m:
        me.materials.append(mats[int(mid)])
    if len(unique_m) > 1:
        me.polygons.foreach_set("material_index", remapped.astype(np.int32))

    me.polygons.foreach_set("use_smooth", smooth)

    uv_layer = me.uv_layers.new(name="UVMap")
    if len(uvs) == n_loops * 2:
        uv_layer.data.foreach_set("uv", uvs)

    seed_attr = me.attributes.new("panel_seed", "FLOAT", "FACE")
    seed_attr.data.foreach_set("value", seeds)

    for attr_name, vec_vals in point_attrs.items():
        if len(vec_vals) == n_verts * 3:
            pa = me.attributes.new(attr_name, "FLOAT_VECTOR", "POINT")
            pa.data.foreach_set("vector", vec_vals)

    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    if vnormals is not None and len(vnormals) == len(me.vertices) * 3:
        me.normals_split_custom_set_from_vertices(vnormals.reshape(-1, 3).tolist())
    return me, np.zeros(3, dtype=np.float32)


def get_point_instancer_nodegroup() -> Tuple[bpy.types.NodeTree, str]:
    name = "GM_PointCloudInstancer"
    if name in bpy.data.node_groups:
        ng = bpy.data.node_groups[name]
        sock_id = ng.interface.items_tree["Prototype"].identifier
        return ng, sock_id

    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    proto_sock = ng.interface.new_socket(name="Prototype", in_out="INPUT", socket_type="NodeSocketObject")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_in = ng.nodes.new("NodeGroupInput")
    n_out = ng.nodes.new("NodeGroupOutput")
    n_obj = ng.nodes.new("GeometryNodeObjectInfo")
    n_obj.transform_space = "ORIGINAL"

    n_rot = ng.nodes.new("GeometryNodeInputNamedAttribute")
    n_rot.data_type = "FLOAT_VECTOR"
    n_rot.inputs["Name"].default_value = "inst_rot"

    n_scl = ng.nodes.new("GeometryNodeInputNamedAttribute")
    n_scl.data_type = "FLOAT_VECTOR"
    n_scl.inputs["Name"].default_value = "inst_scale"

    n_inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    ng.links.new(n_in.outputs["Geometry"], n_inst.inputs["Points"])
    ng.links.new(n_in.outputs["Prototype"], n_obj.inputs["Object"])
    ng.links.new(n_obj.outputs["Geometry"], n_inst.inputs["Instance"])
    ng.links.new(n_rot.outputs["Attribute"], n_inst.inputs["Rotation"])
    ng.links.new(n_scl.outputs["Attribute"], n_inst.inputs["Scale"])
    ng.links.new(n_inst.outputs["Instances"], n_out.inputs["Geometry"])
    return ng, proto_sock.identifier


def setup_daylight_and_atmosphere(scene: bpy.types.Scene, light_coll: bpy.types.Collection) -> None:
    world = bpy.data.worlds.new("Beijing_Guomao_Sky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    sky_tex = nt.nodes.new("ShaderNodeTexSky")
    sky_tex.sky_type = "NISHITA"
    sky_tex.sun_disc = True
    sky_tex.sun_size = math.radians(0.62)
    sky_tex.sun_intensity = 0.028
    sky_tex.altitude = 43.0
    sky_tex.air_density = 1.05
    sky_tex.dust_density = 0.30
    sky_tex.ozone_density = 2.35

    bg_sky = nt.nodes.new("ShaderNodeBackground")
    bg_cool = nt.nodes.new("ShaderNodeBackground")
    bg_cool.inputs["Color"].default_value = rgb_lin([0.24, 0.39, 0.72])
    add_sh = nt.nodes.new("ShaderNodeAddShader")
    out_w = nt.nodes.new("ShaderNodeOutputWorld")

    nt.links.new(sky_tex.outputs["Color"], bg_sky.inputs["Color"])
    nt.links.new(bg_sky.outputs["Background"], add_sh.inputs[0])
    nt.links.new(bg_cool.outputs["Background"], add_sh.inputs[1])
    nt.links.new(add_sh.outputs["Shader"], out_w.inputs["Surface"])

    sun_data = bpy.data.lights.new("Beijing_Sun", "SUN")
    sun_data.angle = math.radians(0.62)
    sun_obj = bpy.data.objects.new("Beijing_Sun", sun_data)
    sun_obj.location = (-200.0, -200.0, 420.0)
    light_coll.objects.link(sun_obj)

    keyframes = [
        (1, 242.0, 21.5, 8.2, [1.0, 0.93, 0.82], 0.42, 0.06, -0.28),
        (60, 250.0, 9.0, 4.2, [1.0, 0.78, 0.56], 0.28, 0.11, 0.15),
        (120, 258.0, 1.0, 0.52, [1.0, 0.58, 0.36], 0.22, 0.28, 0.95),
    ]
    for fr, az_deg, el_deg, sun_e, sun_rgb, sky_str, cool_str, ev in keyframes:
        az = math.radians(az_deg)
        el = math.radians(el_deg)
        to_sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
        sun_obj.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
        sun_obj.keyframe_insert("rotation_euler", frame=fr)

        sun_data.energy = sun_e
        sun_data.color = rgb_lin(sun_rgb)[:3]
        sun_data.keyframe_insert("energy", frame=fr)
        sun_data.keyframe_insert("color", frame=fr)

        sky_tex.sun_elevation = el
        sky_tex.sun_rotation = az - math.pi
        sky_tex.keyframe_insert("sun_elevation", frame=fr)
        sky_tex.keyframe_insert("sun_rotation", frame=fr)

        bg_sky.inputs["Strength"].default_value = sky_str
        bg_sky.inputs["Strength"].keyframe_insert("default_value", frame=fr)
        bg_cool.inputs["Strength"].default_value = cool_str
        bg_cool.inputs["Strength"].keyframe_insert("default_value", frame=fr)

        scene.view_settings.exposure = ev
        scene.view_settings.keyframe_insert("exposure", frame=fr)

    haze_mat = bpy.data.materials.new("Beijing_Atmospheric_Haze")
    haze_mat.use_nodes = True
    haze_mat.cycles.homogeneous_volume = True
    hnt = haze_mat.node_tree
    hnt.nodes.clear()
    v_scat = hnt.nodes.new("ShaderNodeVolumeScatter")
    v_scat.inputs["Color"].default_value = (0.85, 0.91, 1.0, 1.0)
    v_scat.inputs["Density"].default_value = 0.0000075
    v_scat.inputs["Anisotropy"].default_value = 0.48
    h_out = hnt.nodes.new("ShaderNodeOutputMaterial")
    hnt.links.new(v_scat.outputs["Volume"], h_out.inputs["Volume"])

    hx0, hx1, hy0, hy1, hz0, hz1 = -52000.0, 42000.0, -42000.0, 46000.0, -90.0, 9800.0
    h_verts = [(hx0, hy0, hz0), (hx1, hy0, hz0), (hx1, hy1, hz0), (hx0, hy1, hz0),
               (hx0, hy0, hz1), (hx1, hy0, hz1), (hx1, hy1, hz1), (hx0, hy1, hz1)]
    h_faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    h_me = bpy.data.meshes.new("AtmosphereVolume")
    h_me.from_pydata(h_verts, [], h_faces)
    h_me.materials.append(haze_mat)
    h_obj = bpy.data.objects.new("大气散射层_Atmosphere", h_me)
    h_obj.display_type = "WIRE"
    h_obj.hide_select = True
    light_coll.objects.link(h_obj)


def setup_gta_compositor(scene: bpy.types.Scene) -> None:
    """Linear-space dual FOG_GLOW optical lens halation & specular bloom before AgX view transform."""
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()

    rl = nt.nodes.new("CompositorNodeRLayers")
    glare_tight = nt.nodes.new("CompositorNodeGlare")
    glare_tight.glare_type = "FOG_GLOW"
    glare_tight.quality = "HIGH"
    glare_tight.threshold = 1.25
    glare_tight.size = 7
    glare_tight.mix = -0.78

    glare_wide = nt.nodes.new("CompositorNodeGlare")
    glare_wide.glare_type = "FOG_GLOW"
    glare_wide.quality = "MEDIUM"
    glare_wide.threshold = 2.40
    glare_wide.size = 9
    glare_wide.mix = -0.88

    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], glare_tight.inputs["Image"])
    nt.links.new(glare_tight.outputs["Image"], glare_wide.inputs["Image"])
    nt.links.new(glare_wide.outputs["Image"], comp.inputs["Image"])


def write_multi_360_viewer_html(out_html: Path, pano_records: List[Dict[str, Any]]) -> None:
    """Writes a self-contained single-file WebGL 360° viewer supporting instant switching across 1.70m street & aerial viewpoints."""
    scenes_js_items = []
    for rec in pano_records:
        b64 = base64.b64encode(Path(rec["file"]).read_bytes()).decode("ascii")
        scenes_js_items.append(
            json.dumps({
                "id": rec["id"],
                "name": rec["name"],
                "yaw": round(math.radians(float(rec.get("yaw_deg", 0.0))), 3),
                "uri": f"data:image/jpeg;base64,{b64}",
            }, ensure_ascii=False)
        )
    scenes_array_js = "[\n  " + ",\n  ".join(scenes_js_items) + "\n]"

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>北京二·三·四·五·六环全闭合 2,862 km²（含同事亦庄R46全量三维整合）· 20 大地标站位 1.70m 人眼 &amp; 高空 360° 全景漫游 (AutoSim2 GTA v7.0)</title>
<style>
  html, body {{ margin: 0; height: 100%; overflow: hidden; background: #0b0e14; font-family: system-ui, -apple-system, "Microsoft YaHei", sans-serif; user-select: none; }}
  #hud {{ position: fixed; top: 16px; left: 16px; z-index: 10; color: #f3f5f8; background: rgba(12,16,24,0.82);
          padding: 14px 18px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.18); backdrop-filter: blur(12px); max-width: 680px; }}
  #hud h1 {{ margin: 0 0 6px; font-size: 15.5px; font-weight: 600; }}
  #hud p {{ margin: 0 0 10px; font-size: 12.5px; opacity: 0.86; }}
  .btns {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .btns button {{ background: rgba(255,255,255,0.10); color: #f8fafc; border: 1px solid rgba(255,255,255,0.22);
                  border-radius: 7px; padding: 6px 11px; font-size: 12px; cursor: pointer; transition: all 0.15s; }}
  .btns button:hover {{ background: rgba(56,139,253,0.42); border-color: rgba(120,180,255,0.75); }}
  .btns button.active {{ background: rgba(37,99,235,0.78); border-color: #93c5fd; font-weight: 600; }}
  #status {{ position: fixed; bottom: 16px; right: 16px; z-index: 10; color: #cbd5e1; background: rgba(12,16,24,0.76);
             padding: 7px 13px; border-radius: 8px; font-size: 12px; border: 1px solid rgba(255,255,255,0.14); }}
  canvas {{ display: block; width: 100%; height: 100%; cursor: grab; touch-action: none; }}
  canvas:active {{ cursor: grabbing; }}
</style>
</head>
<body>
<div id="hud">
  <h1>北京二·三·四·五·六环全闭合 2,862 km² · 20 大地标站位 1.70m 人眼 &amp; 高空 360° 全景漫游（v7.0）</h1>
  <p>左键拖拽 360° 环视（覆盖同事R46亦庄荣京东街A1口与过街天桥、通州城市副中心三大建筑与大运河、首都机场T3、卢沟桥宛平城、首钢园、颐和园、798、天安门故宫、鸟巢、国贸 CBD）· 点击切换 20 大站位：</p>
  <div class="btns" id="sceneBtns"></div>
</div>
<div id="status">正在加载 4096×2048 街头全景贴图...</div>
<canvas id="c"></canvas>
<script>
const SCENES = {scenes_array_js};
const canvas = document.getElementById('c');
const statusEl = document.getElementById('status');
const btnBox = document.getElementById('sceneBtns');
const gl = canvas.getContext('webgl', {{ antialias: true }}) || canvas.getContext('experimental-webgl');

const vs = `attribute vec2 p; varying vec2 uv; void main(){{ uv=p; gl_Position=vec4(p,0.0,1.0); }}`;
const fs = `precision highp float; varying vec2 uv; uniform sampler2D tex; uniform float yaw, pitch, fov, aspect;
void main(){{
  float t = tan(fov * 0.5);
  vec3 dir = normalize(vec3(uv.x * aspect * t, uv.y * t, -1.0));
  float cp = cos(pitch), sp = sin(pitch);
  dir = vec3(dir.x, dir.y * cp - dir.z * sp, dir.y * sp + dir.z * cp);
  float cy = cos(yaw), sy = sin(yaw);
  dir = vec3(dir.x * cy - dir.z * sy, dir.y, dir.x * sy + dir.z * cy);
  float lon = atan(dir.x, -dir.z);
  float lat = asin(clamp(dir.y, -1.0, 1.0));
  vec2 tc = vec2(0.5 + lon / 6.283185307, 0.5 - lat / 3.1415926535);
  gl_FragColor = texture2D(tex, tc);
}}`;
function sh(t, s){{ const o=gl.createShader(t); gl.shaderSource(o,s); gl.compileShader(o); return o; }}
const prg = gl.createProgram();
gl.attachShader(prg, sh(gl.VERTEX_SHADER, vs));
gl.attachShader(prg, sh(gl.FRAGMENT_SHADER, fs));
gl.linkProgram(prg);
gl.useProgram(prg);

const buf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, buf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
const loc = gl.getAttribLocation(prg, 'p');
gl.enableVertexAttribArray(loc);
gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

const tex = gl.createTexture();
let yaw = 0.0, pitch = 0.08, fov = 1.15, drag = false, lx = 0, ly = 0, ready = false, curIdx = 0;

function draw(){{
  if (!ready) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.floor(innerWidth * dpr), h = Math.floor(innerHeight * dpr);
  if (canvas.width !== w || canvas.height !== h) {{ canvas.width = w; canvas.height = h; }}
  gl.viewport(0, 0, canvas.width, canvas.height);
  gl.uniform1f(gl.getUniformLocation(prg,'yaw'), yaw);
  gl.uniform1f(gl.getUniformLocation(prg,'pitch'), pitch);
  gl.uniform1f(gl.getUniformLocation(prg,'fov'), fov);
  gl.uniform1f(gl.getUniformLocation(prg,'aspect'), canvas.width / Math.max(1, canvas.height));
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  const deg = (((-yaw * 180 / Math.PI) % 360) + 360) % 360;
  statusEl.textContent = `${{SCENES[curIdx].name.split('（')[0]}} · 方位 ${{deg.toFixed(0)}}° · 俯仰 ${{(pitch * 180 / Math.PI).toFixed(0)}}°`;
}}

function switchScene(idx) {{
  curIdx = idx;
  ready = false;
  statusEl.textContent = '正在切换站位贴图...';
  [...btnBox.children].forEach((b, i) => b.classList.toggle('active', i === idx));
  const im = new Image();
  im.onload = () => {{
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
    yaw = SCENES[idx].yaw || 0.0;
    pitch = (SCENES[idx].id.startsWith('PANO_A') || SCENES[idx].id.includes('Jingshan')) ? -0.18 : (SCENES[idx].id.includes('ThePlace') ? 0.24 : 0.08);
    ready = true;
    draw();
  }};
  im.src = SCENES[idx].uri;
}}

SCENES.forEach((sc, i) => {{
  const b = document.createElement('button');
  b.textContent = `${{i + 1}}. ${{sc.name.split('（')[0]}}`;
  b.onclick = () => switchScene(i);
  btnBox.appendChild(b);
}});
switchScene(0);

addEventListener('resize', draw);
canvas.addEventListener('pointerdown', e => {{ drag = true; lx = e.clientX; ly = e.clientY; canvas.setPointerCapture(e.pointerId); }});
canvas.addEventListener('pointerup', e => {{ drag = false; }});
canvas.addEventListener('pointercancel', e => {{ drag = false; }});
canvas.addEventListener('pointermove', e => {{
  if (!drag) return;
  yaw += (e.clientX - lx) * 0.0032;
  pitch = Math.max(-1.45, Math.min(1.45, pitch + (e.clientY - ly) * 0.0032));
  lx = e.clientX; ly = e.clientY;
  draw();
}});
canvas.addEventListener('wheel', e => {{
  e.preventDefault();
  fov = Math.max(0.40, Math.min(1.85, fov + e.deltaY * 0.001));
  draw();
}}, {{ passive: false }});
</script>
</body>
</html>
"""
    out_html.write_text(html, encoding="utf-8")


def main() -> None:
    args = parse_cli()
    t0 = time.monotonic()
    ROUTE_A_DIR.mkdir(parents=True, exist_ok=True)
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)

    import yaml
    cfg = yaml.safe_load(CFG_PATH.read_text(encoding="utf-8"))
    ph_meta = json.loads((TEX_DIR / "license.json").read_text(encoding="utf-8")) if (TEX_DIR / "license.json").exists() else {}

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Guomao_CBD"
    scene["site"] = "Beijing Guomao CBD v2.1 GTA Street-Level | WGS84 116.4565E, 39.9105N | 1 BU = 1 m ENU"

    gpu_info = enable_gpu_optix(scene)
    print(f"[Route A] Cycles device: {gpu_info}", flush=True)

    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene.frame_start = 1
    scene.frame_end = 120
    scene.render.resolution_x = 3840
    scene.render.resolution_y = 2160
    scene.render.resolution_percentage = args.res_scale
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    scene.cycles.samples = args.samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.denoising_prefilter = "ACCURATE"
    scene.cycles.max_bounces = 7
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 28
    scene.cycles.volume_bounces = 1
    scene.cycles.sample_clamp_indirect = 6.0
    scene.cycles.use_light_tree = True

    setup_gta_compositor(scene)

    collections: Dict[str, bpy.types.Collection] = {}

    def get_coll(name: str) -> bpy.types.Collection:
        if name not in collections:
            c = bpy.data.collections.new(name)
            scene.collection.children.link(c)
            collections[name] = c
        return collections[name]

    light_coll = get_coll("00_Lighting_And_Cameras")
    proto_coll = get_coll("00_Prototypes")
    setup_daylight_and_atmosphere(scene, light_coll)

    mat_cache: Dict[str, bpy.types.Material] = {}
    proto_objects: Dict[str, bpy.types.Object] = {}
    all_instances: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    for sec_name in ("landmarks", "streets_and_bridges", "urban_and_skyline"):
        sec_dir = COMPILED_DIR / sec_name
        sec_data = json.loads((sec_dir / "section.json").read_text(encoding="utf-8"))
        sec_mats = [build_cycles_material(ms, ph_meta, mat_cache) for ms in sec_data["materials"]]

        for rec in sec_data["batches"]:
            me, _ = create_fast_mesh(rec["name"], sec_dir / rec["file"], sec_mats)
            obj = bpy.data.objects.new(rec["name"], me)
            if rec["proto_id"]:
                proto_coll.objects.link(obj)
                proto_objects[rec["proto_id"]] = obj
            else:
                get_coll(rec["category"]).objects.link(obj)

        for inst in sec_data["instances"]:
            all_instances[inst["proto_id"]].append(inst)

    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == proto_coll:
            lc.exclude = True

    inst_ng, proto_sock_id = get_point_instancer_nodegroup()
    inst_coll = get_coll("08_Instanced_Props_Trees_Traffic")
    total_placed = 0
    for pid, rows in sorted(all_instances.items()):
        p_obj = proto_objects.get(pid)
        if p_obj is None or not rows:
            continue
        n_pts = len(rows)
        pts_co = np.array([r["pos"] for r in rows], dtype=np.float32).ravel()
        pts_rot = np.array([[0.0, 0.0, r["yaw"]] for r in rows], dtype=np.float32).ravel()
        pts_scl = np.array([r["scale"] for r in rows], dtype=np.float32).ravel()

        p_me = bpy.data.meshes.new(f"Scatter_{pid}")
        p_me.vertices.add(n_pts)
        p_me.vertices.foreach_set("co", pts_co)
        a_rot = p_me.attributes.new("inst_rot", "FLOAT_VECTOR", "POINT")
        a_rot.data.foreach_set("vector", pts_rot)
        a_scl = p_me.attributes.new("inst_scale", "FLOAT_VECTOR", "POINT")
        a_scl.data.foreach_set("vector", pts_scl)
        p_me.update()

        sc_obj = bpy.data.objects.new(f"Instances_{pid}", p_me)
        sc_obj["proto_id"] = pid
        sc_obj["instance_count"] = n_pts
        mod = sc_obj.modifiers.new(name="PointInstancer", type="NODES")
        mod.node_group = inst_ng
        mod[proto_sock_id] = p_obj
        inst_coll.objects.link(sc_obj)
        total_placed += n_pts

    cam_objects: List[Tuple[Dict[str, Any], bpy.types.Object]] = []
    for cspec in cfg["cameras"]:
        cd = bpy.data.cameras.new(cspec["id"])
        cd.lens = float(cspec["focal_mm"])
        cd.sensor_width = 36.0
        cd.clip_start = 0.20
        cd.clip_end = 155000.0
        co = bpy.data.objects.new(cspec["id"], cd)
        eye = Vector(cspec["eye_en_m"])
        tgt = Vector(cspec["target_en_m"])
        co.location = eye
        co.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        co["target_frame"] = int(cspec.get("frame", 1))
        co["title_zh"] = cspec["name"]
        light_coll.objects.link(co)
        cam_objects.append((cspec, co))

    pano_objects: List[Tuple[Dict[str, Any], bpy.types.Object]] = []
    for pspec in cfg.get("panoramas", []):
        pcd = bpy.data.cameras.new(pspec["id"])
        pcd.type = "PANO"
        pcd.panorama_type = "EQUIRECTANGULAR"
        pcd.clip_start = 0.20
        pcd.clip_end = 155000.0
        pobj = bpy.data.objects.new(pspec["id"], pcd)
        pobj.location = Vector(pspec["eye_en_m"])
        pobj.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
        light_coll.objects.link(pobj)
        pano_objects.append((pspec, pobj))

    scene.camera = cam_objects[0][1]
    scene.frame_set(1)

    blend_path = ROUTE_A_DIR / "Guomao_CBD.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    print(f"[Route A] Assembled & saved {blend_path} in {time.monotonic() - t0:.2f}s ({total_placed} instances)", flush=True)

    if args.skip_render:
        return

    only_set = {x.strip() for x in args.only_cams.split(",") if x.strip()}
    for cspec, co in cam_objects:
        cid = cspec["id"]
        if only_set and cid not in only_set:
            continue
        t_cam = time.monotonic()
        scene.camera = co
        scene.frame_set(int(cspec.get("frame", 1)))
        scene.render.resolution_x = 3840
        scene.render.resolution_y = 2160
        scene.render.resolution_percentage = args.res_scale
        scene.render.image_settings.file_format = "PNG"
        out_img = RENDERS_DIR / f"{cid}.png"
        scene.render.filepath = str(out_img)
        bpy.ops.render.render(write_still=True)
        print(f"[Route A] Rendered {cid} -> {out_img.name} in {time.monotonic() - t_cam:.2f}s", flush=True)

    only_panos = {x.strip() for x in args.only_panos.split(",") if x.strip()}
    if not args.skip_pano and (not only_set or only_panos) and pano_objects:
        pano_records = []
        for pspec, pobj in pano_objects:
            pf = RENDERS_DIR / f"{pspec['id']}.jpg"
            if (not only_panos) or (pspec["id"] in only_panos) or (not pf.exists()):
                t_p = time.monotonic()
                scene.camera = pobj
                scene.frame_set(1)
                scene.render.resolution_x = 4096
                scene.render.resolution_y = 2048
                scene.render.resolution_percentage = 100
                scene.render.image_settings.file_format = "JPEG"
                scene.render.image_settings.quality = 93
                scene.render.filepath = str(pf)
                bpy.ops.render.render(write_still=True)
                print(f"[Route A] Rendered 360° {pspec['id']} in {time.monotonic() - t_p:.2f}s", flush=True)
            pano_records.append({"id": pspec["id"], "name": pspec["name"], "yaw_deg": pspec.get("yaw_deg", 0.0), "file": str(pf)})

        # Keep legacy filename copy for backward compatibility + write multi-point viewer_360.html!
        import shutil
        shutil.copy2(pano_records[0]["file"], RENDERS_DIR / "PANO_360_Guomao.jpg")
        write_multi_360_viewer_html(ROUTE_A_DIR / "viewer_360.html", pano_records)
        print(f"[Route A] Multi-point 1.70m street viewer_360.html written ({len(pano_records)} scenes)!", flush=True)


if __name__ == "__main__":
    main()
