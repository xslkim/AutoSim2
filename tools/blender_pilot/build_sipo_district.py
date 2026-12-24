#!/usr/bin/env python3
r"""
AutoSim2 BL — Procedural Suzhou Pingjiang Road & Sipo Bridge District Generator (Blender bpy).

Run via:
  blender.exe --background --python tools/blender_pilot/build_sipo_district.py

Reads:
  - `outputs/parallel/bl/source/resolved_config.json`
  - `outputs/parallel/bl/export/materials.json`

Produces:
  - Modular & lot-pivoted FBX assets in `outputs/parallel/bl/export/meshes/SM_*.fbx`
  - Complete deterministic instance manifest `outputs/parallel/bl/export/instances.json`
  - Reconstructible Blender project `outputs/parallel/bl/source/sipo_pingjiang_bl.blend`
  - Blender Cycles preview renders `outputs/parallel/bl/preview/{A,C,shift}.png`
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from geo_utils import BMeshBuilder, Polyline2D, derive_rng
from kit_assets import build_all_kit_meshes


def reset_blender_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"


def build_blender_materials(export_dir: Path, mat_manifest: Dict[str, Any]) -> Dict[str, bpy.types.Material]:
    """Create Blender Principled BSDF materials matching UE master material behavior."""
    pool: Dict[str, bpy.types.Material] = {}
    for mat_name, spec in mat_manifest["materials"].items():
        mat = bpy.data.materials.new(name=mat_name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()

        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (600, 0)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (240, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        tex_info = spec["textures"]
        bc_path = export_dir / tex_info["base_color"]
        n_path = export_dir / tex_info["normal"]
        orm_path = export_dir / tex_info["orm"]

        bc_node = nt.nodes.new("ShaderNodeTexImage")
        bc_node.location = (-420, 220)
        bc_node.image = bpy.data.images.load(str(bc_path))
        bc_node.image.colorspace_settings.name = "sRGB"
        nt.links.new(bc_node.outputs["Color"], bsdf.inputs["Base Color"])

        n_node = nt.nodes.new("ShaderNodeTexImage")
        n_node.location = (-420, -80)
        n_node.image = bpy.data.images.load(str(n_path))
        n_node.image.colorspace_settings.name = "Non-Color"
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.location = (-80, -80)
        nmap.inputs["Strength"].default_value = 1.0
        nt.links.new(n_node.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

        orm_node = nt.nodes.new("ShaderNodeTexImage")
        orm_node.location = (-420, -360)
        orm_node.image = bpy.data.images.load(str(orm_path))
        orm_node.image.colorspace_settings.name = "Non-Color"
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        sep.location = (-120, -360)
        nt.links.new(orm_node.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
        nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

        shading = spec.get("shading", "opaque")
        if shading == "masked_foliage_twosided":
            nt.links.new(bc_node.outputs["Alpha"], bsdf.inputs["Alpha"])
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "DITHERED"
            mat.use_backface_culling = False
            if "Subsurface Weight" in bsdf.inputs:
                bsdf.inputs["Subsurface Weight"].default_value = 0.25
        elif shading == "translucent_glass":
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "BLENDED"
            bsdf.inputs["Alpha"].default_value = float(spec.get("opacity", 0.36))
            bsdf.inputs["Roughness"].default_value = 0.05
            bsdf.inputs["IOR"].default_value = 1.52
        elif shading == "canal_water_reflective":
            bsdf.inputs["Roughness"].default_value = 0.045
            bsdf.inputs["IOR"].default_value = 1.333
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.55
        elif shading == "interior_warm":
            if "Emission Color" in bsdf.inputs:
                nt.links.new(bc_node.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = 0.35
        elif shading == "subsurface_or_emissive_warm":
            if "Emission Color" in bsdf.inputs:
                nt.links.new(bc_node.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = 0.18

        pool[mat_name] = mat
    return pool


def matrix_to_rows(mat: Matrix) -> List[List[float]]:
    return [[round(float(mat[r][c]), 8) for c in range(4)] for r in range(4)]


class SceneAssembler:
    """Manages unique meshes, scene hierarchy collections, and deterministic `instances.json` records."""

    def __init__(self, mat_pool: Dict[str, bpy.types.Material]):
        self.mat_pool = mat_pool
        self.unique_meshes: Dict[str, bpy.types.Mesh] = {}
        self.instances: List[Dict[str, Any]] = []
        self.collections: Dict[str, bpy.types.Collection] = {}

    def get_collection(self, layer_name: str) -> bpy.types.Collection:
        if layer_name not in self.collections:
            col = bpy.data.collections.new(layer_name)
            bpy.context.scene.collection.children.link(col)
            self.collections[layer_name] = col
        return self.collections[layer_name]

    def register_mesh(self, mesh: bpy.types.Mesh) -> None:
        self.unique_meshes[mesh.name] = mesh

    def add_instance(
        self,
        instance_id: str,
        mesh_id: str,
        layer_name: str,
        loc_enu: Tuple[float, float, float] | Vector,
        rot_z_rad: float = 0.0,
        rot_euler_xyz: Optional[Tuple[float, float, float]] = None,
        scale_xyz: Tuple[float, float, float] = (1.0, 1.0, 1.0),
        material_overrides: Optional[Dict[str, str]] = None,
    ) -> bpy.types.Object:
        mesh = self.unique_meshes[mesh_id]
        obj = bpy.data.objects.new(instance_id, mesh)
        self.get_collection(layer_name).objects.link(obj)
        obj.location = Vector(loc_enu)
        obj.rotation_mode = "XYZ"
        if rot_euler_xyz is not None:
            obj.rotation_euler = Euler(rot_euler_xyz, "XYZ")
        else:
            obj.rotation_euler = Euler((0.0, 0.0, rot_z_rad), "XYZ")
        obj.scale = Vector(scale_xyz)
        bpy.context.view_layer.update()

        self.instances.append(
            {
                "instance_id": instance_id,
                "mesh_id": mesh_id,
                "fbx_relpath": f"meshes/{mesh_id}.fbx",
                "parent_layer": layer_name,
                "pivot_local_m": [0.0, 0.0, 0.0],
                "material_slots": [m.name for m in mesh.materials if m is not None],
                "material_overrides": material_overrides or {},
                "transform_local_to_enu_m": matrix_to_rows(obj.matrix_world),
            }
        )
        return obj


def build_river_quays_and_roads(
    cfg: Dict[str, Any],
    asm: SceneAssembler,
    river_poly: Polyline2D,
    road_poly: Polyline2D,
) -> Dict[str, Any]:
    """
    Generate continuous arc-length swept canal bed, water surface, notched East & West stone quays
    with individual 3D beveled granite coping stones, Pingjiang Road flagstone pavement + waterside
    promenade strip, Jianxin Alley, Niujia Alley, and East/West ground aprons.
    All centered around district anchor `PIVOT_CIVIL = (-30.0, -45.0, 0.0)` so vertices stay near local origin!
    """
    datum = cfg["datum"]
    bed_z = float(datum["canal_bed_z_m"])        # -0.32
    water_z = float(datum["water_z_m"])          # +0.10
    wet_top_z = float(datum["wet_band_top_z_m"]) # +0.52
    street_z = float(datum["street_z_m"])        # +1.35

    piv = Vector((-30.0, -45.0, 0.0))
    river_half_w = 0.5 * float(cfg["waterways"]["pingjiang_river"]["width_m"])  # 3.40 m
    road_half_w = 0.5 * float(cfg["roads"]["pingjiang_road"]["width_m"])        # 1.80 m

    # Shift polylines into local space of `piv` so meshes don't bake large world offsets
    def shift_samples(samples: List[Tuple[float, Vector, Vector, Vector]]) -> List[Tuple[float, Vector, Vector, Vector]]:
        return [(s, Vector((p.x - piv.x, p.y - piv.y)), t, r) for (s, p, t, r) in samples]

    riv_samples_world = river_poly.sample_uniform(1.6)
    riv_samples = shift_samples(riv_samples_world)

    # 1. Canal Bed (`SM_River_Bed`)
    b_bed = BMeshBuilder(asm.mat_pool)
    b_bed.add_sweep_strip(
        riv_samples,
        [(-river_half_w - 0.65, bed_z), (+river_half_w + 0.65, bed_z)],
        "MI_QuayStoneWet",
        v_scale_m=2.0,
    )
    m_bed = b_bed.finalize_to_mesh("SM_River_Bed")
    asm.register_mesh(m_bed)
    asm.add_instance("suzhou:pingjiang_river:bed_01", m_bed.name, "01_Waterways", piv)

    # 2. Canal Water Surface (`SM_River_Water`, continuous under Sipo Bridge & Shou'an Bridge at z=+0.10m!)
    b_wat = BMeshBuilder(asm.mat_pool)
    wat_samples = shift_samples(river_poly.sample_uniform(1.0))
    b_wat.add_sweep_strip(
        wat_samples,
        [(-river_half_w - 0.18, water_z), (0.0, water_z), (+river_half_w + 0.18, water_z)],
        "MI_CanalWater",
        v_scale_m=3.5,
    )
    m_wat = b_wat.finalize_to_mesh("SM_River_Water")
    asm.register_mesh(m_wat)
    asm.add_instance("suzhou:pingjiang_river:water_01", m_wat.name, "01_Waterways", piv)

    # Identify `河埠` water-step arc-length positions along West and East banks so quay walls notch cleanly!
    west_hebu_n_targets = [-67.2, -52.2, -33.4]
    east_hebu_n_targets = [-63.2, -29.5]

    def find_s_for_north(poly: Polyline2D, target_n: float) -> float:
        best_s = 0.0
        best_dn = 1e9
        for s_val, p_xy, _, _ in poly.sample_uniform(0.5):
            dn = abs(p_xy.y - target_n)
            if dn < best_dn:
                best_dn = dn
                best_s = s_val
        return best_s

    west_hebu_s = [find_s_for_north(river_poly, tn) for tn in west_hebu_n_targets]
    east_hebu_s = [find_s_for_north(river_poly, tn) for tn in east_hebu_n_targets]
    sipo_s, _, _ = river_poly.project_point(-33.3, -44.45)

    # 3. West & East Stone Quay Embankments (`SM_Quay_West`, `SM_Quay_East`)
    for side_name, side_sign, hebu_s_list in [("West", -1.0, west_hebu_s), ("East", +1.0, east_hebu_s)]:
        bq = BMeshBuilder(asm.mat_pool)
        rng_q = derive_rng(108, f"suzhou:pingjiang_river:quay_{side_name.lower()}")
        off_face = side_sign * river_half_w
        off_back = side_sign * (river_half_w + 0.72)

        # Continuous lower wet masonry band (`bed_z - 0.10 .. wet_top_z = +0.52m`)
        if side_sign < 0:
            # West bank: canal face is on East (+right), so sweep profile ordered from top -> bottom so outward faces +East!
            # Wait: check normal of sweep strip! For South->North (+Y):
            # `(p[k+1] - p[k]) x (+Y)`!
            # If p[0] = (off_face, wet_top_z) and p[1] = (off_face, bed_z - 0.10):
            # `p[1] - p[0] = (0, 0, -dz)`, `(-Z) x (+Y) = (+X)` = **East (toward canal!)**!!
            wet_prof = [(off_back, wet_top_z), (off_face, wet_top_z), (off_face, bed_z - 0.10)]
            dry_prof = [(off_back, street_z - 0.05), (off_face, street_z - 0.05), (off_face, wet_top_z)]
        else:
            # East bank: canal face is on West (-X)!
            # `(+Z) x (+Y) = (-X)` = **West (toward canal!)**!!
            wet_prof = [(off_face, bed_z - 0.10), (off_face, wet_top_z), (off_back, wet_top_z)]
            dry_prof = [(off_face, wet_top_z), (off_face, street_z - 0.05), (off_back, street_z - 0.05)]

        bq.add_sweep_strip(riv_samples, wet_prof, "MI_QuayStoneWet", v_scale_m=1.6, swap_uv=True)

        # Split dry masonry band into continuous sub-spans around `河埠` notches so water-steps recess cleanly!
        notch_half = 0.96
        cuts = sorted(hebu_s_list)
        spans: List[Tuple[float, float]] = []
        cur_s = 0.0
        for cs in cuts:
            if cs - notch_half > cur_s + 0.3:
                spans.append((cur_s, cs - notch_half))
            cur_s = cs + notch_half
        if cur_s < river_poly.total_length - 0.3:
            spans.append((cur_s, river_poly.total_length))

        for sa, sb in spans:
            sub_samp = shift_samples(river_poly.sample_uniform(1.2, s_start=sa, s_end=sb))
            bq.add_sweep_strip(sub_samp, dry_prof, "MI_QuayStoneDry", v_scale_m=1.6, cap_ends=True, swap_uv=True)

        # Individual 3D beveled granite coping stones (`压顶条石`) in core & extended visual zone (`N in [-105 .. +65]`)
        coping_step = 1.12
        s_cursor = 0.0
        while s_cursor < river_poly.total_length - 0.5:
            pos_w, tang_w, right_w = river_poly.eval_at_s(s_cursor + 0.5 * coping_step)
            skip = False
            for hs in hebu_s_list:
                if abs((s_cursor + 0.5 * coping_step) - hs) < (notch_half + 0.15):
                    skip = True
            # Also skip directly under Sipo Bridge abutments
            if abs((s_cursor + 0.5 * coping_step) - sipo_s) < 1.85:
                skip = True
            if not skip and (-110.0 <= pos_w.y <= 75.0):
                c_xy = pos_w - Vector((piv.x, piv.y)) + right_w * (side_sign * (river_half_w + 0.23))
                rot_z = math.atan2(tang_w.y, tang_w.x)
                jit_z = rng_q.uniform(-0.004, 0.004)
                bq.add_beveled_block(
                    (c_xy.x, c_xy.y, street_z - 0.045 + jit_z),
                    (coping_step - 0.016, 0.48, 0.105),
                    bevel_m=0.016,
                    mat_name="MI_GraniteBridge" if side_sign > 0 else "MI_QuayStoneDry",
                    rot_z_rad=rot_z,
                    uv_scale_m=1.2,
                )
            elif not skip:
                c_xy = pos_w - Vector((piv.x, piv.y)) + right_w * (side_sign * (river_half_w + 0.23))
                rot_z = math.atan2(tang_w.y, tang_w.x)
                bq.add_box(
                    (c_xy.x, c_xy.y, street_z - 0.045),
                    (coping_step, 0.48, 0.105),
                    "MI_QuayStoneDry",
                    rot_z_rad=rot_z,
                )
            s_cursor += coping_step

        mq = bq.finalize_to_mesh(f"SM_Quay_{side_name}")
        asm.register_mesh(mq)
        asm.add_instance(f"suzhou:pingjiang_river:quay_{side_name.lower()}_01", mq.name, "01_Waterways", piv)

    # Place `SM_WatersideSteps_Hebu` instances at every notched water-steps opening!
    for idx, hs in enumerate(west_hebu_s):
        pos_w, _tang_w, right_w = river_poly.eval_at_s(hs)
        # On West bank, canal is to the East (+right_w), so inward is West (-right_w)
        inward = -right_w
        rot_z = math.atan2(-inward.x, inward.y)
        anchor = pos_w + right_w * (-river_half_w)
        asm.add_instance(
            f"suzhou:pingjiang_river:hebu_west_{idx:02d}",
            "SM_WatersideSteps_Hebu",
            "01_Waterways",
            (anchor.x, anchor.y, street_z),
            rot_z_rad=rot_z,
        )
    for idx, hs in enumerate(east_hebu_s):
        pos_w, _tang_w, right_w = river_poly.eval_at_s(hs)
        # On East bank, canal is to the West (-right_w), so inward is East (+right_w)
        inward = right_w
        rot_z = math.atan2(-inward.x, inward.y)
        anchor = pos_w + right_w * (+river_half_w)
        asm.add_instance(
            f"suzhou:pingjiang_river:hebu_east_{idx:02d}",
            "SM_WatersideSteps_Hebu",
            "01_Waterways",
            (anchor.x, anchor.y, street_z),
            rot_z_rad=rot_z,
        )

    # 4. Pingjiang Road (`SM_Road_Pingjiang`: 3.6m granite flagstones with mileage UV + dynamic East quay promenade!)
    b_rd = BMeshBuilder(asm.mat_pool)
    rd_samples_w = road_poly.sample_uniform(1.4)
    rd_samples_loc = shift_samples(rd_samples_w)
    # Main 3.60m flagstone road (profile West -> East produces +Z normal; U mapped 0..1 across width!)
    b_rd.add_sweep_strip(
        rd_samples_loc,
        [(-road_half_w, street_z), (+road_half_w + 0.12, street_z)],
        "MI_StreetFlagstone",
        u_coords=[0.0, 1.0],
        v_scale_m=3.6,
    )
    # Dynamic riverside promenade strip connecting East Quay coping (`river_east + 0.42m`) to `road_west (-road_half_w)`!
    for i in range(len(rd_samples_w) - 1):
        s0, p0, _t0, r0 = rd_samples_w[i]
        s1, p1, _t1, r1 = rd_samples_w[i + 1]
        rw0 = p0 - r0 * road_half_w
        rw1 = p1 - r1 * road_half_w
        rs0, _, rc0 = river_poly.project_point(rw0.x, rw0.y)
        rs1, _, rc1 = river_poly.project_point(rw1.x, rw1.y)
        _, _, rr0 = river_poly.eval_at_s(rs0)
        _, _, rr1 = river_poly.eval_at_s(rs1)
        qe0 = rc0 + rr0 * (river_half_w + 0.42)
        qe1 = rc1 + rr1 * (river_half_w + 0.42)

        q0 = Vector((qe0.x - piv.x, qe0.y - piv.y, street_z - 0.004))
        q1 = Vector((rw0.x - piv.x, rw0.y - piv.y, street_z - 0.002))
        q2 = Vector((rw1.x - piv.x, rw1.y - piv.y, street_z - 0.002))
        q3 = Vector((qe1.x - piv.x, qe1.y - piv.y, street_z - 0.004))
        w_avg = max(0.5 * ((rw0 - qe0).length + (rw1 - qe1).length), 0.3)
        b_rd.add_quad(
            q0,
            q1,
            q2,
            q3,
            "MI_AlleyBrick",
            uvs=[(0.0, s0 / 2.2), (w_avg / 2.2, s0 / 2.2), (w_avg / 2.2, s1 / 2.2), (0.0, s1 / 2.2)],
        )

    m_rd = b_rd.finalize_to_mesh("SM_Road_Pingjiang")
    asm.register_mesh(m_rd)
    asm.add_instance("suzhou:pingjiang_road:paving_01", m_rd.name, "02_RoadsAndGround", piv)

    # 5. Jianxin Alley (`SM_Road_JianxinAlley`) — starts STRICTLY at West landing `[-38.8, -45.75]` westward!
    jx_pts_raw = cfg["roads"]["jianxin_alley"]["path_en_m"]
    # Skip index 0 `[-26.1, -42.7]` which is on East bank across Sipo Bridge! Start at West bridge head `[-38.8, -45.75]`!
    jx_west_pts = [[-38.75, -45.74]] + [p for p in jx_pts_raw[1:]]
    jx_poly = Polyline2D(jx_west_pts, corner_radius=3.0)
    jx_hw = 0.5 * float(cfg["roads"]["jianxin_alley"]["width_m"])  # 1.50 m
    b_jx = BMeshBuilder(asm.mat_pool)
    jx_samp = shift_samples(jx_poly.sample_uniform(1.5))
    # Note: jx_poly goes East -> West, so `right_normal` points North (+Y)!
    # Sweep from -jx_hw (South) -> +jx_hw (North): `(North - South) x (West) = (+Y) x (-X) = +Z`!!
    b_jx.add_sweep_strip(
        jx_samp,
        [(-jx_hw - 0.15, street_z - 0.003), (+jx_hw + 0.15, street_z - 0.003)],
        "MI_AlleyBrick",
        v_scale_m=1.8,
    )
    # Stone manhole cover inset in Jianxin Alley mouth matching gs_55870178.jpg!
    mp_pos, mp_tang, _ = jx_poly.eval_at_s(3.2)
    b_jx.add_beveled_block(
        (mp_pos.x - piv.x, mp_pos.y - piv.y, street_z + 0.004),
        (0.76, 0.54, 0.03),
        0.008,
        "MI_GraniteBridge",
        rot_z_rad=math.atan2(mp_tang.y, mp_tang.x),
    )
    m_jx = b_jx.finalize_to_mesh("SM_Road_JianxinAlley")
    asm.register_mesh(m_jx)
    asm.add_instance("suzhou:jianxin_alley:paving_01", m_jx.name, "02_RoadsAndGround", piv)

    # 6. Niujia Alley (`SM_Road_NiujiaAlley`, north west-bank alley)
    nj_raw = cfg["roads"]["niujia_alley"]["path_en_m"]
    nj_west_pts = [[-53.0, 44.6]] + [p for p in nj_raw[1:]]
    nj_poly = Polyline2D(nj_west_pts, corner_radius=3.0)
    b_nj = BMeshBuilder(asm.mat_pool)
    b_nj.add_sweep_strip(
        shift_samples(nj_poly.sample_uniform(2.5)),
        [(-1.8, street_z - 0.005), (+1.8, street_z - 0.005)],
        "MI_AlleyBrick",
        v_scale_m=2.0,
    )
    m_nj = b_nj.finalize_to_mesh("SM_Road_NiujiaAlley")
    asm.register_mesh(m_nj)
    asm.add_instance("suzhou:niujia_alley:paving_01", m_nj.name, "02_RoadsAndGround", piv)

    # 7. Strictly Separated East & West Land Ground Aprons (NEVER crossing or sealing the canal!)
    b_gnd = BMeshBuilder(asm.mat_pool)
    # East land slab: from `road_east` outward +55m East
    b_gnd.add_sweep_strip(
        rd_samples_loc,
        [(+road_half_w, street_z - 0.025), (+58.0, street_z - 0.025)],
        "MI_AlleyBrick",
        v_scale_m=4.0,
    )
    # West land slab: from `river_west` outward -75m West
    # On `riv_samples`, West is `-right_normal`, so profile `(-78.0 -> -river_half_w - 0.45)` goes West -> East (+Z normal!)
    b_gnd.add_sweep_strip(
        riv_samples,
        [(-78.0, street_z - 0.025), (-river_half_w - 0.45, street_z - 0.025)],
        "MI_AlleyBrick",
        v_scale_m=4.0,
    )
    m_gnd = b_gnd.finalize_to_mesh("SM_Ground_LandAprons")
    asm.register_mesh(m_gnd)
    asm.add_instance("suzhou:gusu_pingjiang_01:ground_aprons_01", m_gnd.name, "02_RoadsAndGround", piv)

    return {
        "west_hebu_s": west_hebu_s,
        "east_hebu_s": east_hebu_s,
        "sipo_s": sipo_s,
        "jx_poly": jx_poly,
    }


def create_house_lot_mesh_and_kit(
    lot_id: str,
    asm: SceneAssembler,
    origin_world_2d: Vector,
    u_dir_2d: Vector,
    inward_2d: Vector,
    base_z: float,
    width: float,
    depth: float,
    stories: int,
    ground_type: str,
    plaster_mat: str,
    seed: int,
    detailed_foreground: bool = True,
    horse_head: str = "right",
    sign_slot: Optional[int] = None,
    add_awning: bool = False,
    add_lantern: str = "none",
    add_planter: str = "none",
    waterside_hooded_windows: bool = False,
) -> None:
    """
    Create a dedicated building mesh `SM_Bldg_<short>` centered at its own local pivot `(0,0,0)`
    (`origin_world_2d, base_z`), with `+X_local` along `u_dir_2d` (Wait: ensure right-handed basis!!).

    CRITICAL RIGHT-HANDED BASIS CHECK:
      Let `x_axis = (inward_2d.y, -inward_2d.x)` and `y_axis = inward_2d`.
      Then `x_axis x y_axis = +Z` ALWAYS (`det = +1`)!
      If `u_dir_2d` points opposite to `x_axis`, we simply shift `origin_world_2d` to `origin_world_2d + u_dir_2d * width`
      so the lot spans `x in [0 .. width]` along `+x_axis` and `y in [0 .. depth]` along `+y_axis` (`inward_2d`)!!
    """
    rng = derive_rng(seed, lot_id)
    in_unit = inward_2d.normalized()
    x_axis = Vector((in_unit.y, -in_unit.x))
    if u_dir_2d.dot(x_axis) >= 0.0:
        piv_xy = origin_world_2d.copy()
    else:
        piv_xy = origin_world_2d + u_dir_2d.normalized() * width

    rot_z = math.atan2(x_axis.y, x_axis.x)
    piv_3d = Vector((piv_xy.x, piv_xy.y, base_z))

    b = BMeshBuilder(asm.mat_pool)
    u_loc = Vector((1.0, 0.0, 0.0))
    in_loc = Vector((0.0, 1.0, 0.0))
    wall_t = 0.24

    # Story & eave heights
    if stories == 2:
        eave_z = rng.uniform(5.55, 6.15)
        f2_sill_z = 3.18
    else:
        eave_z = rng.uniform(3.28, 3.85)
        f2_sill_z = 0.0
    ridge_rise = min(2.05, max(1.15, depth * rng.uniform(0.24, 0.30)))

    # Determine ground-floor & upper-floor openings + child kit placements in lot-local coords `(lx, ly, lz)`
    openings: List[Tuple[float, float, float, float]] = []
    kit_children: List[Tuple[str, str, Vector, float]] = []  # (sub_id, mesh_id, local_pos, local_rot_z)

    if ground_type == "shop_recessed_A" and width >= 3.6:
        cx = 0.5 * width
        openings.append((cx - 1.50, cx + 1.50, 0.0, 2.56))
        kit_children.append(("shopbay", "SM_ShopBay_RecessedA", Vector((cx, 0.0, 0.0)), 0.0))
    elif ground_type == "shop_recessed_B" and width >= 3.6:
        cx = 0.5 * width
        openings.append((cx - 1.50, cx + 1.50, 0.0, 2.56))
        kit_children.append(("shopbay", "SM_ShopBay_RecessedB", Vector((cx, 0.0, 0.0)), 0.0))
    elif ground_type == "plank_door" and width >= 2.6:
        dx = 0.45 * width if width > 4.6 else 0.5 * width
        openings.append((dx - 0.92, dx + 0.92, 0.0, 2.38))
        kit_children.append(("door", "SM_Door_PlankHalfOpen", Vector((dx, 0.0, 0.0)), 0.0))
        if width >= 5.0:
            wx = 0.80 * width
            openings.append((wx - 0.56, wx + 0.56, 0.88, 2.20))
            w_mesh = "SM_Win_WatersideHooded" if waterside_hooded_windows else "SM_Win_Lattice2Panel"
            kit_children.append(("win_g1", w_mesh, Vector((wx, 0.0, 0.88)), 0.0))
    elif ground_type == "waterside_windows":
        n_w = 2 if width >= 5.2 else 1
        for wi in range(n_w):
            wx = width * ((wi + 1) / (n_w + 1))
            openings.append((wx - 0.56, wx + 0.56, 0.92, 2.24))
            w_mesh = "SM_Win_WatersideHooded" if waterside_hooded_windows else "SM_Win_Lattice2Panel"
            kit_children.append((f"win_w{wi}", w_mesh, Vector((wx, 0.0, 0.92)), 0.0))
    elif ground_type == "teahouse_loggia":
        # Open riverside loggia terrace (`gs_144986638.jpg`!) with 3D tea tables, wooden screen & ink-scroll wall!
        cx = 0.5 * width
        lw = min(width - 1.3, 3.6)
        openings.append((cx - 0.5 * lw, cx + 0.5 * lw, 0.52, 2.48))
        b.add_beveled_block((cx, 0.14, 0.54), (lw + 0.12, 0.34, 0.08), 0.012, "MI_GraniteBridge")
        # Warm lime-plaster side walls + recessed back scroll wall + dark timber ceiling rafters
        b.add_box((cx - 0.5 * lw - 0.05, 1.35, 1.35), (0.10, 2.6, 2.7), "MI_PlasterWeathered")
        b.add_box((cx + 0.5 * lw + 0.05, 1.35, 1.35), (0.10, 2.6, 2.7), "MI_PlasterWeathered")
        b.add_box((cx, 2.55, 1.35), (lw + 0.3, 0.10, 2.7), "MI_ShopInteriorWarm", uv_rect=(0.04, 0.04, 0.96, 0.96))
        b.add_box((cx, 1.30, 0.04), (lw + 0.3, 2.6, 0.08), "MI_AlleyBrick")
        b.add_box((cx, 1.30, 2.62), (lw + 0.3, 2.6, 0.08), "MI_AgedWoodDark")
        # 3D Jiangnan wooden lattice folding screens on left/right of loggia + two 3D tea tables & teapots!
        for sx in (-0.5 * lw + 0.08, +0.5 * lw - 0.08):
            b.add_box((cx + sx, 0.12, 1.50), (0.14, 0.16, 2.0), "MI_AgedWoodDark")
            b.add_box((cx + sx * 0.78, 1.65, 1.25), (0.58, 0.06, 2.25), "MI_WarmTimber")
        for tx in (cx - 0.78, cx + 0.78):
            b.add_box((tx, 1.15, 0.76), (0.72, 0.62, 0.05), "MI_WarmTimber")
            b.add_box((tx, 1.15, 0.38), (0.14, 0.14, 0.72), "MI_AgedWoodDark")
            b.add_cylinder((tx + 0.06, 1.12, 0.79), (tx + 0.06, 1.12, 0.94), 0.07, 0.05, 8, "MI_GlazedCeramic")
            for st_y in (0.72, 1.56):
                b.add_box((tx, st_y, 0.45), (0.34, 0.28, 0.04), "MI_AgedWoodDark")
                b.add_box((tx, st_y, 0.22), (0.24, 0.20, 0.42), "MI_AgedWoodDark")
        kit_children.append(("loggia_pots_l", "SM_Planter_GroupA", Vector((cx - 0.62, 0.10, 0.58)), 0.0))
        kit_children.append(("loggia_pots_r", "SM_Planter_GroupB", Vector((cx + 0.72, 0.10, 0.58)), 0.25))

    # Second-story windows (`SM_Win_Lattice4Panel` or paired `SM_Win_Lattice2Panel`)
    if stories == 2:
        if width >= 4.4 and ground_type in ("shop_recessed_A", "shop_recessed_B", "plank_door"):
            cx = 0.5 * width
            openings.append((cx - 1.10, cx + 1.10, f2_sill_z, f2_sill_z + 1.52))
            kit_children.append(("win_f2_wide", "SM_Win_Lattice4Panel", Vector((cx, 0.0, f2_sill_z)), 0.0))
            # Projecting 1st-floor wooden waist cornice / tiled pent-eave (`腰檐披水`, matching gs_60613554.jpg & gs_31690114.jpg!)
            if not add_awning:
                pent_z = 2.84
                p0 = Vector((-0.08, -0.52, pent_z - 0.18))
                p1 = Vector((width + 0.08, -0.52, pent_z - 0.18))
                p2 = Vector((width + 0.08, +0.02, pent_z + 0.10))
                p3 = Vector((-0.08, +0.02, pent_z + 0.10))
                b.add_quad(p0, p1, p2, p3, "MI_DarkClayTiles", uvs=[(0, 0), (width / 1.2, 0), (width / 1.2, 0.5), (0, 0.5)], two_sided=True)
                b.add_box((0.5 * width, -0.50, pent_z - 0.20), (width + 0.18, 0.06, 0.07), "MI_AgedWoodDark")
        else:
            n_u = 2 if width >= 4.8 else 1
            for ui in range(n_u):
                wx = width * ((ui + 1) / (n_u + 1))
                openings.append((wx - 0.56, wx + 0.56, f2_sill_z + 0.12, f2_sill_z + 1.44))
                w_mesh = "SM_Win_WatersideHooded" if waterside_hooded_windows else "SM_Win_Lattice2Panel"
                kit_children.append((f"win_f2_{ui}", w_mesh, Vector((wx, 0.0, f2_sill_z + 0.12)), 0.0))

    # Front architectural wall with true cut openings & damp plinth!
    b.add_wall_panel_with_openings(
        Vector((0.0, 0.0, 0.0)),
        u_loc,
        in_loc,
        width=width,
        z_bottom=-0.10,
        z_top=eave_z,
        thickness=wall_t,
        openings=openings,
        mat_upper=plaster_mat,
        mat_damp="MI_PlasterDampBase",
        damp_height=0.98,
        uv_scale_m=2.8,
    )

    # Side & back enclosure walls (continuous weathered/clean plaster grounded down to -0.10m)
    side_plaster = "MI_PlasterWeathered" if detailed_foreground else plaster_mat
    b.add_box((0.5 * wall_t, 0.5 * depth, 0.5 * eave_z - 0.05), (wall_t, depth, eave_z + 0.10), side_plaster, uv_scale_m=2.8)
    b.add_box((width - 0.5 * wall_t, 0.5 * depth, 0.5 * eave_z - 0.05), (wall_t, depth, eave_z + 0.10), side_plaster, uv_scale_m=2.8)
    b.add_box((0.5 * width, depth - 0.5 * wall_t, 0.5 * eave_z - 0.05), (width, wall_t, eave_z + 0.10), side_plaster, uv_scale_m=2.8)

    # Concave Jiangnan pitched roof + stepped `马头墙` gable!
    b.add_jiangnan_pitched_roof(
        Vector((0.0, 0.0, 0.0)),
        u_loc,
        in_loc,
        width=width,
        depth=depth,
        eave_z=eave_z,
        ridge_rise=ridge_rise,
        eave_overhang_front=0.62 if detailed_foreground else 0.45,
        eave_overhang_back=0.45,
        gable_overhang=0.14,
        mat_tiles="MI_DarkClayTiles",
        mat_wood="MI_AgedWoodDark",
        mat_plaster=plaster_mat,
        detailed_ribs=detailed_foreground,
        horse_head_gable=horse_head,
    )

    short_tag = lot_id.split(":")[-1]
    mesh_name = f"SM_Bldg_{short_tag}"
    mesh = b.finalize_to_mesh(mesh_name)
    asm.register_mesh(mesh)
    asm.add_instance(f"{lot_id}:shell", mesh_name, "03_Buildings", piv_3d, rot_z_rad=rot_z)

    # Add optional awning, signs, lanterns, and threshold planters
    if add_awning:
        kit_children.append(("awning", "SM_Awning_Canvas", Vector((0.5 * width, -0.02, 2.66)), 0.0))
    if sign_slot in (1, 3, 4, 5, 6):
        kit_children.append(("sign_h", f"SM_Sign_Horiz_{sign_slot}", Vector((0.5 * width, -0.02, 2.54)), 0.0))
        if ground_type in ("shop_recessed_A", "shop_recessed_B", "plank_door"):
            kit_children.append(("sign_p", f"SM_Sign_Proj_{sign_slot}", Vector((width - 0.35, -0.02, 2.88)), 0.0))
    if add_lantern == "single":
        kit_children.append(("lantern_l", "SM_Lantern_Red", Vector((0.38, -0.02, 2.65)), 0.0))
        if width >= 4.5:
            kit_children.append(("lantern_r", "SM_Lantern_Red", Vector((width - 0.38, -0.02, 2.65)), 0.0))
    elif add_lantern == "pair":
        kit_children.append(("lantern_pl", "SM_Lantern_Pair", Vector((0.52, -0.02, 2.68)), 0.0))
        kit_children.append(("lantern_pr", "SM_Lantern_Pair", Vector((width - 0.52, -0.02, 2.68)), 0.0))
    if add_planter in ("A", "B"):
        kit_children.append(("planter", f"SM_Planter_Group{add_planter}", Vector((0.68, -0.34, 0.0)), 0.0))

    # Transform child local offsets into ENU and emit modular kit instances!
    xf_lot = Matrix.Translation(piv_3d) @ Matrix.Rotation(rot_z, 4, "Z")
    for sub_tag, child_mesh_id, c_pos, c_rotz in kit_children:
        w_pos = xf_lot @ c_pos
        asm.add_instance(
            f"{lot_id}:{sub_tag}",
            child_mesh_id,
            "04_ArchitecturalDetails",
            w_pos,
            rot_z_rad=rot_z + c_rotz,
        )


def populate_district(cfg: Dict[str, Any], asm: SceneAssembler) -> None:
    seed = int(cfg["seed"])
    datum = cfg["datum"]
    water_z = float(datum["water_z_m"])    # 0.10
    street_z = float(datum["street_z_m"])  # 1.35

    river_poly = Polyline2D(cfg["waterways"]["pingjiang_river"]["centerline_en_m"], corner_radius=10.0)
    road_poly = Polyline2D(cfg["roads"]["pingjiang_road"]["path_en_m"], corner_radius=10.0)
    river_hw = 0.5 * float(cfg["waterways"]["pingjiang_river"]["width_m"])  # 3.40
    road_hw = 0.5 * float(cfg["roads"]["pingjiang_road"]["width_m"])        # 1.80

    kit_meshes, bridge_meta = build_all_kit_meshes(cfg, asm.mat_pool)
    for m in kit_meshes.values():
        asm.register_mesh(m)

    civil_info = build_river_quays_and_roads(cfg, asm, river_poly, road_poly)
    jx_poly: Polyline2D = civil_info["jx_poly"]

    # 1. Place Hero Landmark: Sipo Bridge (`SM_Bridge_Sipo`) & North Background Bridge (`SM_Bridge_ShouAn`)
    sipo_m = bridge_meta["sipo_bridge"]
    asm.add_instance(
        "suzhou:sipo_bridge:bridge_main",
        "SM_Bridge_Sipo",
        "00_Landmarks",
        sipo_m["center_enu_m"],
        rot_z_rad=sipo_m["rot_z_rad"],
    )
    shou_m = bridge_meta["shouan_bridge"]
    asm.add_instance(
        "suzhou:niujia_bridge:bridge_main",
        "SM_Bridge_ShouAn",
        "00_Landmarks",
        shou_m["center_enu_m"],
        rot_z_rad=shou_m["rot_z_rad"],
    )

    # 2. East Side of Pingjiang Road: Continuous Jiangnan Shopfronts & 2-Story Timber Lofts (`N = -94 .. +68 m`)
    # Note: road_poly runs South -> North (`s = 0` at N=-142.3 to `s = 262m` at N=+116.0).
    s_east_start, _, _ = road_poly.project_point(-18.5, -94.0)
    s_east_end, _, _ = road_poly.project_point(-43.0, +72.0)

    shop_patterns = [
        # (width, depth, stories, ground_type, plaster, horse_head, sign_slot, awning, lantern, planter)
        (5.6, 8.2, 2, "shop_recessed_B", "MI_PlasterWeathered", "none", 4, True, "none", "A"),
        (4.8, 7.6, 2, "plank_door", "MI_PlasterWeathered", "right", 3, False, "single", "none"),
        (5.8, 8.6, 2, "shop_recessed_A", "MI_PlasterClean", "none", 1, False, "none", "B"),
        (4.4, 7.2, 1, "plank_door", "MI_PlasterWeathered", "right", 6, False, "none", "A"),
        (6.0, 8.4, 2, "shop_recessed_B", "MI_PlasterClean", "none", 5, True, "single", "none"),
        (5.2, 7.8, 2, "plank_door", "MI_PlasterWeathered", "none", 3, False, "none", "B"),
        (5.5, 8.0, 1, "shop_recessed_A", "MI_PlasterWeathered", "right", 4, False, "pair", "A"),
    ]
    s_cur = s_east_start
    lot_idx = 0
    while s_cur < s_east_end:
        pat = shop_patterns[lot_idx % len(shop_patterns)]
        w_lot, d_lot, st, gtype, pmat, hh, s_slot, awn, lant, plnt = pat
        p_a, _, r_a = road_poly.eval_at_s(s_cur)
        p_b, _, r_b = road_poly.eval_at_s(min(road_poly.total_length, s_cur + w_lot))
        # Set shopfront facade line cleanly at `road_hw + 0.08m` (1.88m East of road centerline)
        fa = p_a + r_a * (road_hw + 0.08)
        fb = p_b + r_b * (road_hw + 0.08)
        seg = fb - fa
        actual_w = seg.length
        if actual_w >= 3.2:
            u_vec = seg / actual_w
            in_vec = Vector((u_vec.y, -u_vec.x))  # Eastward (+right of South->North!)
            is_fg = -88.0 <= 0.5 * (fa.y + fb.y) <= -10.0
            create_house_lot_mesh_and_kit(
                lot_id=f"suzhou:pingjiang_road:east_shop_{lot_idx:02d}",
                asm=asm,
                origin_world_2d=fa,
                u_dir_2d=u_vec,
                inward_2d=in_vec,
                base_z=street_z,
                width=actual_w,
                depth=d_lot,
                stories=st,
                ground_type=gtype if is_fg else "plank_door",
                plaster_mat=pmat,
                seed=seed,
                detailed_foreground=is_fg,
                horse_head=hh,
                sign_slot=s_slot if is_fg else None,
                add_awning=(awn and is_fg),
                add_lantern=(lant if is_fg else "none"),
                add_planter=(plnt if is_fg else "none"),
            )
        s_cur += w_lot + 0.08
        lot_idx += 1

    # 3. West Bank SOUTH of Jianxin Alley (`枕河人家`, rising right above West Quay! Hero view of Camera C & left of View A!)
    # Jianxin Alley South edge at West bridge anchor `[-39.0, -45.8]` is at `N ~ -47.35 m`!
    s_ws_start, _, _ = river_poly.project_point(-32.0, -96.0)
    s_ws_alley_edge, _, _ = river_poly.project_point(-37.0, -47.45)

    # Carefully curated South-to-North sequence culminating in the `gs_144986638` teahouse & `gs_55870178` Jianxin Alley corner!
    # Reserve final two lots `[s_ws_alley_edge - 10.6 .. s_ws_alley_edge - 4.4]` (Teahouse pavilion) and `[s_ws_alley_edge - 4.35 .. s_ws_alley_edge]` (Jianxin Alley corner house!)
    s_cur = s_ws_start
    ws_idx = 0
    s_curated_start = s_ws_alley_edge - 10.8
    while s_cur < s_curated_start - 3.5:
        w_lot = 6.2 if (ws_idx % 2 == 0) else 5.4
        if s_cur + w_lot > s_curated_start:
            w_lot = s_curated_start - s_cur - 0.06
        p_a, _, r_a = river_poly.eval_at_s(s_cur)
        p_b, _, r_b = river_poly.eval_at_s(s_cur + w_lot)
        wa = p_a - r_a * (river_hw + 0.42)
        wb = p_b - r_b * (river_hw + 0.42)
        seg = wb - wa
        if seg.length >= 3.4:
            u_vec = seg.normalized()
            in_vec = Vector((-u_vec.y, u_vec.x))  # Westward (left of South->North!)
            is_fg = -86.0 <= 0.5 * (wa.y + wb.y) <= -45.0
            create_house_lot_mesh_and_kit(
                lot_id=f"suzhou:pingjiang_river:west_south_{ws_idx:02d}",
                asm=asm,
                origin_world_2d=wa,
                u_dir_2d=u_vec,
                inward_2d=in_vec,
                base_z=street_z,
                width=seg.length,
                depth=7.8 if (ws_idx % 2 == 0) else 6.8,
                stories=2 if (ws_idx % 2 == 1) else 1,
                ground_type="waterside_windows",
                plaster_mat="MI_PlasterClean" if (ws_idx % 2 == 1) else "MI_PlasterWeathered",
                seed=seed,
                detailed_foreground=is_fg,
                horse_head="both" if (ws_idx % 2 == 1) else "left",
                waterside_hooded_windows=True,
            )
        s_cur += w_lot + 0.06
        ws_idx += 1

    # Curated Hero Lot A (directly facing Camera C across the canal & above `hebu_west_01`! Inspired by `gs_144986638.jpg`!):
    p_ta, _, r_ta = river_poly.eval_at_s(s_ws_alley_edge - 10.75)
    p_tb, _, r_tb = river_poly.eval_at_s(s_ws_alley_edge - 4.45)
    w_ta = p_ta - r_ta * (river_hw + 0.42)
    w_tb = p_tb - r_tb * (river_hw + 0.42)
    seg_t = w_tb - w_ta
    u_t = seg_t.normalized()
    in_t = Vector((-u_t.y, u_t.x))
    create_house_lot_mesh_and_kit(
        lot_id="suzhou:pingjiang_river:west_teahouse_hero",
        asm=asm,
        origin_world_2d=w_ta,
        u_dir_2d=u_t,
        inward_2d=in_t,
        base_z=street_z,
        width=seg_t.length,
        depth=5.4,
        stories=1,
        ground_type="teahouse_loggia",
        plaster_mat="MI_PlasterWeathered",
        seed=seed,
        detailed_foreground=True,
        horse_head="left",
        sign_slot=1,
        add_lantern="pair",
    )
    # Rising 2-story weathered gable house directly behind the 1-story waterside teahouse (`gs_144986638.jpg` layered roofs!)
    create_house_lot_mesh_and_kit(
        lot_id="suzhou:pingjiang_river:west_teahouse_rear2f",
        asm=asm,
        origin_world_2d=w_ta + in_t * 5.45,
        u_dir_2d=u_t,
        inward_2d=in_t,
        base_z=street_z,
        width=seg_t.length + 1.2,
        depth=6.8,
        stories=2,
        ground_type="waterside_windows",
        plaster_mat="MI_PlasterWeathered",
        seed=seed,
        detailed_foreground=True,
        horse_head="both",
        waterside_hooded_windows=False,
    )

    # Curated Hero Lot B: Jianxin Alley South-East Corner House (`gs_55870178.jpg`!)
    # Wraps West Canal quay (`s_ws_alley_edge - 4.38 .. s_ws_alley_edge`) AND faces North onto Sipo Bridge's West steps!
    p_ca, _, r_ca = river_poly.eval_at_s(s_ws_alley_edge - 4.38)
    p_cb, _, r_cb = river_poly.eval_at_s(s_ws_alley_edge)
    w_ca = p_ca - r_ca * (river_hw + 0.42)
    w_cb = p_cb - r_cb * (river_hw + 0.42)
    seg_c = w_cb - w_ca
    u_c = seg_c.normalized()
    in_c = Vector((-u_c.y, u_c.x))
    create_house_lot_mesh_and_kit(
        lot_id="suzhou:jianxin_alley:corner_south_hero",
        asm=asm,
        origin_world_2d=w_ca,
        u_dir_2d=u_c,
        inward_2d=in_c,
        base_z=street_z,
        width=seg_c.length,
        depth=8.8,
        stories=1,
        ground_type="waterside_windows",
        plaster_mat="MI_PlasterWeathered",
        seed=seed,
        detailed_foreground=True,
        horse_head="none",
        waterside_hooded_windows=True,
    )
    # Place exact `gs_55870178.jpg` visual cues on the North-East / North wall of `corner_south_hero` facing Sipo Bridge West steps!
    # North wall runs along `in_c` starting from `w_cb`, outward facing North (`+u_c`) -> inward is `-u_c`!
    in_north_wall = -u_c
    rot_north_wall = math.atan2(-in_north_wall.x, in_north_wall.y)
    # 1) Red silk lantern at corner (`gs_55870178.jpg` right foreground!)
    asm.add_instance(
        "suzhou:jianxin_alley:corner_red_lantern",
        "SM_Lantern_Red",
        "04_ArchitecturalDetails",
        (w_cb.x + in_c.x * 0.45, w_cb.y + in_c.y * 0.45, street_z + 2.52),
        rot_z_rad=rot_north_wall,
    )
    # 2) Engraved `建新巷` stone wall plaque (`gs_55870178.jpg`!)
    asm.add_instance(
        "suzhou:jianxin_alley:plaque_jianxin",
        "SM_Sign_AlleyStone",
        "04_ArchitecturalDetails",
        (w_cb.x + in_c.x * 1.35, w_cb.y + in_c.y * 1.35, street_z + 2.18),
        rot_z_rad=rot_north_wall,
    )
    # 3) Yellow/black `苑桥别馆` plaque (`gs_55870178.jpg`!)
    asm.add_instance(
        "suzhou:jianxin_alley:plaque_lodge",
        "SM_Sign_WallLodge",
        "04_ArchitecturalDetails",
        (w_cb.x + in_c.x * 1.55, w_cb.y + in_c.y * 1.55, street_z + 1.48),
        rot_z_rad=rot_north_wall,
    )
    # 4) Recessed lattice window on North alley wall & granite stone bench on opposite side of Jianxin Alley (`gs_55870178.jpg`!)
    asm.add_instance(
        "suzhou:jianxin_alley:north_wall_window",
        "SM_Win_Lattice2Panel",
        "04_ArchitecturalDetails",
        (w_cb.x + in_c.x * 2.85, w_cb.y + in_c.y * 2.85, street_z + 0.95),
        rot_z_rad=rot_north_wall,
    )
    jx_bench_p, jx_bench_t, jx_bench_r = jx_poly.eval_at_s(3.6)
    bench_xy = jx_bench_p + jx_bench_r * 1.18
    asm.add_instance(
        "suzhou:jianxin_alley:stone_bench_01",
        "SM_StoneBench",
        "04_ArchitecturalDetails",
        (bench_xy.x, bench_xy.y, street_z),
        rot_z_rad=math.atan2(jx_bench_t.y, jx_bench_t.x),
    )

    # 4. West Bank NORTH of Jianxin Alley (`N = -43.9 .. +72 m`, framing Sipo Bridge West head & northern canal vista!)
    s_wn_start, _, _ = river_poly.project_point(-39.2, -43.85)
    s_wn_end, _, _ = river_poly.project_point(-50.0, +72.0)
    s_cur = s_wn_start
    wn_idx = 0
    wn_specs = [
        (5.6, 7.6, 1, "waterside_windows", "MI_PlasterWeathered", "none"),
        (6.4, 8.2, 2, "waterside_windows", "MI_PlasterWeathered", "right"),
        (5.0, 6.5, 1, "waterside_windows", "MI_PlasterClean", "none"),
        (5.8, 7.8, 2, "waterside_windows", "MI_PlasterWeathered", "none"),
        (4.8, 6.8, 1, "waterside_windows", "MI_PlasterWeathered", "right"),
    ]
    while s_cur < s_wn_end:
        w_lot, d_lot, st, gtype, pmat, hh = wn_specs[wn_idx % len(wn_specs)]
        p_a, _, r_a = river_poly.eval_at_s(s_cur)
        p_b, _, r_b = river_poly.eval_at_s(min(river_poly.total_length, s_cur + w_lot))
        wa = p_a - r_a * (river_hw + 0.42)
        wb = p_b - r_b * (river_hw + 0.42)
        seg = wb - wa
        if seg.length >= 3.4:
            u_vec = seg.normalized()
            in_vec = Vector((-u_vec.y, u_vec.x))
            is_fg = -45.0 <= 0.5 * (wa.y + wb.y) <= -5.0
            create_house_lot_mesh_and_kit(
                lot_id=f"suzhou:pingjiang_river:west_north_{wn_idx:02d}",
                asm=asm,
                origin_world_2d=wa,
                u_dir_2d=u_vec,
                inward_2d=in_vec,
                base_z=street_z,
                width=seg.length,
                depth=d_lot,
                stories=st,
                ground_type=gtype,
                plaster_mat=pmat,
                seed=seed,
                detailed_foreground=is_fg,
                horse_head=hh,
                waterside_hooded_windows=True,
                add_lantern="single" if (wn_idx == 1) else "none",
            )
        s_cur += w_lot + 0.08
        wn_idx += 1

    # Add surface-mounted hooded wooden lattice windows on `west_north_00`'s South alley-facing wall (offset 0.16m South so full frame, sill & lattice are crisp in View C!)
    p_wn0, t_wn0, r_wn0 = river_poly.eval_at_s(s_wn_start)
    w_wn0 = p_wn0 - r_wn0 * (river_hw + 0.42) - t_wn0 * 0.16
    in_wn0_west = -r_wn0
    rot_south_wall = math.atan2(-t_wn0.x, t_wn0.y)
    for w_idx, d_off in enumerate((1.85, 4.35)):
        asm.add_instance(
            f"suzhou:jianxin_alley:north_side_win_{w_idx:02d}",
            "SM_Win_WatersideHooded",
            "04_ArchitecturalDetails",
            (w_wn0.x + in_wn0_west.x * d_off, w_wn0.y + in_wn0_west.y * d_off, street_z + 1.05),
            rot_z_rad=rot_south_wall,
        )

    # 5. Jianxin Alley Flanking Houses (`保留窄巷通视`, extending westward along `jx_poly` so looking into Jianxin Alley shows real Suzhou lane depth!)
    for side_tag, side_s in [("south", -1.0), ("north", +1.0)]:
        s_al = 9.8 if side_s < 0 else 4.2
        al_i = 0
        while s_al < min(46.0, jx_poly.total_length - 6.0):
            w_al = 6.2
            p_a, _, r_a = jx_poly.eval_at_s(s_al)
            p_b, _, r_b = jx_poly.eval_at_s(s_al + w_al)
            # jx_poly runs East -> West; right_normal `r` points North (+1 = north side, -1 = south side)
            fa = p_a + r_a * (side_s * 1.62)
            fb = p_b + r_b * (side_s * 1.62)
            seg = fb - fa
            if seg.length >= 3.5:
                u_v = seg.normalized()
                in_v = r_a * side_s
                create_house_lot_mesh_and_kit(
                    lot_id=f"suzhou:jianxin_alley:{side_tag}_{al_i:02d}",
                    asm=asm,
                    origin_world_2d=fa,
                    u_dir_2d=u_v,
                    inward_2d=in_v,
                    base_z=street_z,
                    width=seg.length,
                    depth=6.4,
                    stories=1 if (al_i % 2 == 0) else 2,
                    ground_type="plank_door" if al_i == 0 else "waterside_windows",
                    plaster_mat="MI_PlasterWeathered" if (al_i % 2 == 0) else "MI_PlasterClean",
                    seed=seed,
                    detailed_foreground=(s_al < 22.0),
                    horse_head="right",
                )
            s_al += w_al + 0.10
            al_i += 1

    # 6. Background Second-Row Courtyard Roofs (`外延 60 米做屋顶、巷道转折、水面和树冠，远景末端用体量收口`)
    bg_specs = [
        ("bg_east_01", Vector((-8.5, -72.0)), Vector((0.0, 1.0)), Vector((1.0, 0.0)), 11.0, 9.5, 2),
        ("bg_east_02", Vector((-11.0, -52.0)), Vector((0.0, 1.0)), Vector((1.0, 0.0)), 12.0, 9.5, 2),
        ("bg_east_03", Vector((-14.5, -30.0)), Vector((0.0, 1.0)), Vector((1.0, 0.0)), 12.0, 9.5, 2),
        ("bg_east_04", Vector((-19.0, -6.0)), Vector((0.0, 1.0)), Vector((1.0, 0.0)), 14.0, 10.0, 2),
        ("bg_west_01", Vector((-47.5, -76.0)), Vector((0.0, 1.0)), Vector((-1.0, 0.0)), 11.5, 9.5, 2),
        ("bg_west_02", Vector((-53.0, -34.0)), Vector((0.0, 1.0)), Vector((-1.0, 0.0)), 13.0, 10.0, 2),
        ("bg_west_03", Vector((-57.0, -8.0)), Vector((0.0, 1.0)), Vector((-1.0, 0.0)), 14.0, 10.0, 2),
        ("bg_north_end", Vector((-56.0, +82.0)), Vector((0.96, -0.28)), Vector((0.28, 0.96)), 24.0, 10.5, 2),
    ]
    for btag, borig, bu, binw, bw, bd, bst in bg_specs:
        create_house_lot_mesh_and_kit(
            lot_id=f"suzhou:gusu_pingjiang_01:{btag}",
            asm=asm,
            origin_world_2d=borig,
            u_dir_2d=bu,
            inward_2d=binw,
            base_z=street_z,
            width=bw,
            depth=bd,
            stories=bst,
            ground_type="waterside_windows",
            plaster_mat="MI_PlasterClean",
            seed=seed,
            detailed_foreground=False,
            horse_head="both",
        )

    # 7. East Bank Waterside Granite Balustrades (`SM_QuayBalustrade_Seg`, skipping Sipo Bridge East steps & East `河埠`!)
    sipo_east_s, _, _ = river_poly.project_point(-27.6, -43.1)
    bal_step = 2.48
    s_b = find_s_along_river(river_poly, -86.0)
    s_b_end = find_s_along_river(river_poly, +42.0)
    bal_i = 0
    while s_b < s_b_end:
        sc = s_b + 0.5 * bal_step
        skip_bal = abs(sc - sipo_east_s) < 2.5
        for eh in civil_info["east_hebu_s"]:
            if abs(sc - eh) < 1.9:
                skip_bal = True
        if not skip_bal:
            pos_w, tang_w, right_w = river_poly.eval_at_s(sc)
            b_xy = pos_w + right_w * (river_hw + 0.34)
            asm.add_instance(
                f"suzhou:pingjiang_river:balustrade_east_{bal_i:02d}",
                "SM_QuayBalustrade_Seg",
                "04_ArchitecturalDetails",
                (b_xy.x, b_xy.y, street_z),
                rot_z_rad=math.atan2(tang_w.y, tang_w.x),
            )
            bal_i += 1
        s_b += bal_step

    # 8. Traditional Moored Wooden Sculling Boats (`SM_Boat_WuPeng`, settled into +0.10m canal water!)
    # Boat 0 at N = -64.2m: full boat cleanly visible in View A & shift left-foreground canal, and south of View C frustum!
    for b_idx, target_n, lat_off in [(0, -64.2, -1.35), (1, -26.5, +1.35)]:
        bs = find_s_along_river(river_poly, target_n)
        bp, bt, br = river_poly.eval_at_s(bs)
        b_xy = bp + br * lat_off
        asm.add_instance(
            f"suzhou:pingjiang_river:wupeng_boat_{b_idx:02d}",
            "SM_Boat_WuPeng",
            "05_PropsAndBoats",
            (b_xy.x, b_xy.y, water_z),
            rot_z_rad=math.atan2(bt.y, bt.x) + (0.04 if b_idx == 0 else -0.05),
        )

    # 9. Suzhou Palace-Lantern Streetlamps (`SM_StreetLamp_Suzhou`) — zero overlap with Sipo Bridge in A, C, and shift!
    for l_idx, target_n in enumerate([-79.5, -39.0, -13.5, +15.0]):
        ls = find_s_along_river(river_poly, target_n)
        lp, lt, lr = river_poly.eval_at_s(ls)
        l_xy = lp + lr * (river_hw + 0.68)
        in_east = lr
        asm.add_instance(
            f"suzhou:pingjiang_road:streetlamp_{l_idx:02d}",
            "SM_StreetLamp_Suzhou",
            "05_PropsAndBoats",
            (l_xy.x, l_xy.y, street_z),
            rot_z_rad=math.atan2(-in_east.x, in_east.y),
        )

    # 10. Sightline-Cleared Riverside Camphor Trees, Weeping Willows, Stone Tree Pits & Bridge-Foot Shrubs (`BL-04`)
    # `camphor_fg_south` placed at N=-76.8 (trunk outside left edge of View A/shift, overarching canopy framing upper-left
    # sky & casting rich dappled leaf shadows across Pingjiang Road & canal while keeping Boat 0 & Sipo Bridge 100% clear!)
    east_trees = [
        ("camphor_fg_south", -76.8, "SM_Tree_Camphor_A", 1.12, +0.44),
        ("camphor_north_01", -36.5, "SM_Tree_Camphor_B", 0.98, +0.86),
        ("willow_north_02", -23.5, "SM_Tree_Willow_A", 1.04, +0.76),
        ("camphor_north_03", -9.5, "SM_Tree_Camphor_A", 1.06, +0.90),
        ("willow_north_04", +7.5, "SM_Tree_Willow_A", 1.04, +0.78),
        ("camphor_north_05", +25.0, "SM_Tree_Camphor_B", 1.08, +0.90),
        ("camphor_north_vista", +68.0, "SM_Tree_Camphor_A", 1.25, +2.40),
    ]
    for t_tag, t_n, t_mesh, t_scale, extra_east in east_trees:
        ts = find_s_along_river(river_poly, t_n)
        tp, _tt, tr = river_poly.eval_at_s(ts)
        txy = tp + tr * (river_hw + extra_east)
        in_east = tr
        rot_t = math.atan2(-in_east.x, in_east.y)
        asm.add_instance(
            f"suzhou:pingjiang_river:treepit_{t_tag}",
            "SM_TreePit_Stone",
            "06_Vegetation",
            (txy.x, txy.y, street_z),
            rot_z_rad=rot_t,
        )
        asm.add_instance(
            f"suzhou:pingjiang_river:{t_tag}",
            t_mesh,
            "06_Vegetation",
            (txy.x, txy.y, street_z + 0.08),
            rot_z_rad=rot_t,
            scale_xyz=(t_scale, t_scale, t_scale),
        )

    # West-bank courtyard & background trees (`gs_144986638.jpg` green canopy rising behind West-bank roof & Jianxin Alley bamboo/trees!)
    west_bg_trees = [
        ("west_courtyard_camphor_01", (-44.5, -52.5, street_z), "SM_Tree_Camphor_A", 1.16, 0.5),
        ("west_alley_camphor_02", (-45.2, -42.2, street_z), "SM_Tree_Camphor_B", 1.05, 1.8),
        ("west_north_willow_03", (-40.8, -20.5, street_z), "SM_Tree_Willow_A", 1.02, -1.5),
        ("west_north_camphor_04", (-48.5, +4.0, street_z), "SM_Tree_Camphor_A", 1.12, 0.9),
    ]
    for wtag, wloc, wmesh, wsc, wrot in west_bg_trees:
        asm.add_instance(
            f"suzhou:pingjiang_river:{wtag}",
            wmesh,
            "06_Vegetation",
            wloc,
            rot_z_rad=wrot,
            scale_xyz=(wsc, wsc, wsc),
        )

    # Low waterside bridge-foot & quay shrubs + creeping waterside wall greenery (`gs_31690103.jpg` & `gs_60631496.jpg`)
    shrub_spots = [
        ("shrub_bridge_east_s", -45.6, +1.0, +0.58, 1.05),
        ("shrub_bridge_east_s2", -46.8, +1.0, +0.62, 0.88),
        ("shrub_bridge_west_n", -43.2, -1.0, -0.45, 1.08),
        ("shrub_quay_west_ivy1", -49.2, -1.0, -0.18, 0.82),
        ("shrub_quay_east_fg", -74.5, +1.0, +0.68, 0.90),
    ]
    for stag, sn, ssign, soff, ssc in shrub_spots:
        ss = find_s_along_river(river_poly, sn)
        sp, _st, sr = river_poly.eval_at_s(ss)
        sxy = sp + sr * (ssign * river_hw + soff)
        asm.add_instance(
            f"suzhou:pingjiang_river:{stag}",
            "SM_Shrub_Waterside",
            "06_Vegetation",
            (sxy.x, sxy.y, street_z),
            rot_z_rad=sn * 0.37,
            scale_xyz=(ssc, ssc, ssc * 0.88),
        )


def find_s_along_river(poly: Polyline2D, target_n: float) -> float:
    best_s = 0.0
    best_d = 1e9
    for s_val, p_xy, _, _ in poly.sample_uniform(0.5):
        d = abs(p_xy.y - target_n)
        if d < best_d:
            best_d = d
            best_s = s_val
    return best_s


def setup_blender_lighting_and_cameras(cfg: Dict[str, Any]) -> Dict[str, bpy.types.Object]:
    """Configure Blender sun, Nishita sky atmosphere, fixed color management, and cameras A, C, shift."""
    lt = cfg["lighting"]
    col_env = bpy.data.collections.new("99_LightingAndCameras")
    bpy.context.scene.collection.children.link(col_env)

    # Directional Sun (`to_sun_dir_enu` points TOWARD the sun; Blender SUN local +Z points toward the sun!)
    to_sun = Vector(lt["to_sun_dir_enu"]).normalized()
    sun_data = bpy.data.lights.new("Sun_SipoComparison", type="SUN")
    sun_data.energy = 4.2
    sun_data.angle = math.radians(0.53)
    rgb = lt["sun_color_rgb"]
    sun_data.color = (float(rgb[0]), float(rgb[1]), float(rgb[2]))
    sun_obj = bpy.data.objects.new("Sun_SipoComparison", sun_data)
    col_env.objects.link(sun_obj)
    # Local -Z is light ray direction = -to_sun
    ray_dir = -to_sun
    sun_obj.rotation_euler = ray_dir.to_track_quat("-Z", "Y").to_euler("XYZ")

    # Nishita Physical Sky Atmosphere matching sun elevation & azimuth
    world = bpy.data.worlds.new("World_SuzhouClearDay")
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    w_out = nt.nodes.new("ShaderNodeOutputWorld")
    w_bg = nt.nodes.new("ShaderNodeBackground")
    w_bg.inputs["Strength"].default_value = 0.65
    w_sky = nt.nodes.new("ShaderNodeTexSky")
    w_sky.sky_type = "NISHITA"
    w_sky.sun_disc = False
    w_sky.sun_elevation = math.radians(float(lt["sun_elevation_deg"]))
    # Blender Nishita sun_rotation: 0 = +Y North? Adjust to match azimuth
    w_sky.sun_rotation = math.radians(float(lt["sun_azimuth_deg"]))
    w_sky.air_density = 1.1
    w_sky.dust_density = 1.2
    nt.links.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
    nt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])
    bpy.context.scene.world = world

    scene = bpy.context.scene
    scene.view_settings.view_transform = "AgX" if "AgX" in [
        item.identifier for item in scene.view_settings.bl_rna.properties["view_transform"].enum_items
    ] else "Filmic"
    scene.view_settings.exposure = 0.15

    cameras: Dict[str, bpy.types.Object] = {}
    for vid, vspec in cfg["views"].items():
        cdata = bpy.data.cameras.new(f"Cam_{vid}")
        cdata.type = "PERSP"
        cdata.sensor_fit = "HORIZONTAL"
        cdata.sensor_width = 36.0
        cdata.angle = math.radians(float(vspec["hfov_deg"]))
        cdata.clip_start = 0.08
        cdata.clip_end = 800.0

        cobj = bpy.data.objects.new(f"Cam_{vid}", cdata)
        col_env.objects.link(cobj)
        cobj.location = Vector(vspec["eye_enu_m"])
        look_vec = Vector(vspec["look_dir_enu"]).normalized()
        cobj.rotation_mode = "XYZ"
        cobj.rotation_euler = look_vec.to_track_quat("-Z", "Y").to_euler("XYZ")
        cameras[vid] = cobj

    scene.camera = cameras["A"]
    return cameras


def export_all_unique_meshes_fbx(asm: SceneAssembler, meshes_dir: Path) -> List[Dict[str, Any]]:
    """Export each unique `SM_*` mesh centered at world `(0,0,0)` with identity transform."""
    meshes_dir.mkdir(parents=True, exist_ok=True)
    exported_records: List[Dict[str, Any]] = []

    bpy.ops.object.select_all(action="DESELECT")
    for mesh_id in sorted(asm.unique_meshes.keys()):
        mesh = asm.unique_meshes[mesh_id]
        temp_obj = bpy.data.objects.new(f"__export_{mesh_id}", mesh)
        bpy.context.scene.collection.objects.link(temp_obj)
        temp_obj.location = (0.0, 0.0, 0.0)
        temp_obj.rotation_euler = (0.0, 0.0, 0.0)
        temp_obj.scale = (1.0, 1.0, 1.0)

        bpy.ops.object.select_all(action="DESELECT")
        temp_obj.select_set(True)
        bpy.context.view_layer.objects.active = temp_obj

        fbx_path = meshes_dir / f"{mesh_id}.fbx"
        bpy.ops.export_scene.fbx(
            filepath=str(fbx_path),
            use_selection=True,
            global_scale=1.0,
            apply_unit_scale=True,
            apply_scale_options="FBX_SCALE_NONE",
            use_space_transform=True,
            bake_space_transform=False,
            object_types={"MESH"},
            use_mesh_modifiers=True,
            mesh_smooth_type="FACE",
            use_tspace=True,
            use_triangles=True,
            add_leaf_bones=False,
            axis_forward="-Y",
            axis_up="Z",
            path_mode="RELATIVE",
        )
        bpy.data.objects.remove(temp_obj, do_unlink=True)

        exported_records.append(
            {
                "mesh_id": mesh_id,
                "fbx_relpath": f"meshes/{mesh_id}.fbx",
                "num_vertices": len(mesh.vertices),
                "num_triangles": len(mesh.polygons),
                "material_slots": [m.name for m in mesh.materials if m is not None],
            }
        )
    return exported_records


def render_blender_previews(cameras: Dict[str, bpy.types.Object], preview_dir: Path) -> None:
    preview_dir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"

    # Enable RTX 3090 OptiX / CUDA GPU acceleration!
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev_type in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                gpu_found = False
                for d in prefs.devices:
                    if d.type in ("OPTIX", "CUDA"):
                        d.use = True
                        gpu_found = True
                    else:
                        d.use = False
                if gpu_found:
                    scene.cycles.device = "GPU"
                    print(f"[build_sipo_district] Cycles GPU enabled via {dev_type}")
                    break
            except Exception:
                continue
    except Exception as exc:
        print(f"[build_sipo_district] Cycles GPU fallback to CPU: {exc}")

    scene.cycles.samples = 64
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    for vid in ("A", "C", "shift"):
        scene.camera = cameras[vid]
        out_file = preview_dir / f"{vid}.png"
        scene.render.filepath = str(out_file)
        bpy.ops.render.render(write_still=True)
        print(f"[build_sipo_district] Rendered Blender preview: {out_file}")


def main() -> None:
    t0 = time.time()
    repo_root = Path(__file__).resolve().parents[2]
    out_bl = repo_root / "outputs" / "parallel" / "bl"
    source_dir = out_bl / "source"
    export_dir = out_bl / "export"
    preview_dir = out_bl / "preview"

    cfg = json.loads((source_dir / "resolved_config.json").read_text(encoding="utf-8"))
    mat_manifest = json.loads((export_dir / "materials.json").read_text(encoding="utf-8"))

    reset_blender_scene()
    mat_pool = build_blender_materials(export_dir, mat_manifest)
    asm = SceneAssembler(mat_pool)

    populate_district(cfg, asm)
    cameras = setup_blender_lighting_and_cameras(cfg)

    # Save reconstructible .blend
    blend_path = source_dir / "sipo_pingjiang_bl.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # Export all unique `SM_*` FBX meshes
    mesh_records = export_all_unique_meshes_fbx(asm, export_dir / "meshes")

    # Sort instances deterministically by `instance_id` for byte-identical rebuild checks!
    instances_sorted = sorted(asm.instances, key=lambda x: x["instance_id"])
    instances_manifest = {
        "schema": "citygen.bl.instances.v1",
        "city_id": cfg["city_id"],
        "tile_id": cfg["tile_id"],
        "seed": cfg["seed"],
        "matrix_convention": "row_major_4x4_column_vector_translation_in_col3_meters",
        "local_axes": "X=local_east_or_right, Y=local_north_or_inward, Z=up",
        "fbx_export_axes": {"axis_forward": "-Y", "axis_up": "Z", "global_scale": 1.0, "apply_unit_scale": True},
        "num_unique_meshes": len(mesh_records),
        "num_instances": len(instances_sorted),
        "meshes": mesh_records,
        "instances": instances_sorted,
    }
    (export_dir / "instances.json").write_text(
        json.dumps(instances_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # Render Blender Cycles RTX 3090 previews of A, C, shift!
    render_blender_previews(cameras, preview_dir)

    dt = time.time() - t0
    print(
        f"[build_sipo_district] Done in {dt:.2f}s: {len(mesh_records)} unique FBX meshes, "
        f"{len(instances_sorted)} instances -> {export_dir / 'instances.json'}"
    )


if __name__ == "__main__":
    main()
