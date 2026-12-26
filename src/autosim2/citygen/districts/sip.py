"""Suzhou Industrial Park (SIP) Gate of the Orient & Suzhou Center district builder (`suzhou/sip_xinggang_01`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from autosim2.citygen.districts.sip_assets.gate_of_orient import build_gate_of_the_orient_mesh
from autosim2.citygen.districts.sip_assets.streetscape import (
    build_props_and_vegetation_meshes,
    build_roads_and_plazas_mesh,
    build_skyline_and_pavilions_mesh,
)
from autosim2.citygen.districts.sip_assets.suzhou_center import build_suzhou_center_meshes
from autosim2.citygen.districts.sip_assets.textures import generate_all_sip_textures
from autosim2.citygen.schema import ActorSpec, CityIRScene, MaterialSpec, TextureAssetSpec


def _register_sip_materials_and_textures(scene: CityIRScene, ir_dir: Path) -> None:
    """Register SIP-specific dual-look PBR materials and high-res procedural textures/signage."""
    tex_dir = ir_dir / "textures"
    tex_paths = generate_all_sip_textures(tex_dir)

    for tid, full_path in tex_paths.items():
        rel_path = f"textures/{full_path.name}"
        is_srgb = not tid.endswith("_normal")
        scene.textures.append(TextureAssetSpec(id=tid, path=rel_path, srgb=is_srgb, source="generated"))

    # Curated dual-look PBR materials:
    # - `--look gray` uses `gray_value` & `gray_roughness` (preserving locked T04 tonal separation)
    # - `--look final` activates full textured PBR daylight reflectance, glass sheen, stone & signage
    scene.materials.update(
        {
            # --- Gate of the Orient Signature Glass & Structural Metals ---
            "sip_gate_glass_ew": MaterialSpec(
                base_color=[0.85, 0.92, 0.98],
                roughness=0.10,
                metallic=0.38,
                specular=0.96,
                texture_id="tex_sip_gate_ew",
                uv_scale=[0.85, 0.85],
                gray_value=0.46,
                gray_roughness=0.42,
            ),
            "sip_gate_glass_crown": MaterialSpec(
                base_color=[0.90, 0.95, 1.0],
                roughness=0.08,
                metallic=0.42,
                specular=0.98,
                texture_id="tex_sip_gate_crown",
                uv_scale=[0.90, 0.90],
                gray_value=0.58,
                gray_roughness=0.38,
            ),
            "sip_gate_mullion": MaterialSpec(
                base_color=[0.74, 0.78, 0.83],
                roughness=0.28,
                metallic=0.72,
                specular=0.88,
                gray_value=0.68,
                gray_roughness=0.55,
            ),
            "sip_gate_spandrel": MaterialSpec(
                base_color=[0.82, 0.86, 0.92],
                roughness=0.34,
                metallic=0.52,
                specular=0.78,
                texture_id="tex_sip_louver_ns",
                uv_scale=[0.8, 0.8],
                gray_value=0.30,
                gray_roughness=0.68,
            ),
            "sip_gate_louver_ns": MaterialSpec(
                base_color=[0.86, 0.90, 0.94],
                roughness=0.36,
                metallic=0.46,
                specular=0.76,
                texture_id="tex_sip_louver_ns",
                uv_scale=[0.65, 0.65],
                gray_value=0.25,
                gray_roughness=0.70,
            ),
            "sip_gate_portal_frame": MaterialSpec(
                base_color=[0.78, 0.82, 0.88],
                roughness=0.34,
                metallic=0.58,
                specular=0.82,
                texture_id="tex_sip_louver_ns",
                uv_scale=[0.5, 0.5],
                gray_value=0.22,
                gray_roughness=0.65,
            ),
            "sip_gate_crown_cap": MaterialSpec(
                base_color=[0.80, 0.83, 0.87],
                roughness=0.24,
                metallic=0.78,
                specular=0.92,
                gray_value=0.74,
                gray_roughness=0.48,
            ),
            # --- Suzhou Center Mall & 'Wings of the Future' Canopy ---
            "sip_canopy_glass": MaterialSpec(
                base_color=[0.88, 0.95, 1.0],
                roughness=0.09,
                metallic=0.20,
                specular=0.95,
                texture_id="tex_sip_canopy_glass",
                uv_scale=[0.6, 0.6],
                two_sided=True,
                gray_value=0.62,
                gray_roughness=0.36,
            ),
            "sip_canopy_rib": MaterialSpec(
                base_color=[0.88, 0.90, 0.93],
                roughness=0.26,
                metallic=0.70,
                specular=0.90,
                gray_value=0.78,
                gray_roughness=0.50,
            ),
            "sip_podium_stone": MaterialSpec(
                base_color=[0.88, 0.86, 0.83],
                roughness=0.62,
                metallic=0.04,
                specular=0.55,
                texture_id="tex_sip_podium_stone",
                normal_texture_id="tex_sip_podium_normal",
                uv_scale=[0.75, 0.75],
                gray_value=0.66,
                gray_roughness=0.78,
            ),
            "window_dark_glass": MaterialSpec(
                base_color=[0.85, 0.90, 0.95],
                roughness=0.10,
                metallic=0.30,
                specular=0.92,
                texture_id="tex_sip_retail_glass",
                uv_scale=[0.8, 0.8],
                gray_value=0.18,
                gray_roughness=0.45,
            ),
            # --- Textured Surrounding CBD Towers (eliminating flat untextured glass slabs!) ---
            "curtain_wall_blue": MaterialSpec(
                base_color=[0.88, 0.93, 0.98],
                roughness=0.10,
                metallic=0.38,
                specular=0.94,
                texture_id="tex_sip_cbd_blue",
                uv_scale=[0.75, 0.75],
                gray_value=0.34,
                gray_roughness=0.40,
            ),
            "curtain_wall_silver": MaterialSpec(
                base_color=[0.90, 0.94, 0.98],
                roughness=0.12,
                metallic=0.44,
                specular=0.92,
                texture_id="tex_sip_cbd_silver",
                uv_scale=[0.75, 0.75],
                gray_value=0.44,
                gray_roughness=0.42,
            ),
            "office_facade_warm": MaterialSpec(
                base_color=[0.92, 0.90, 0.88],
                roughness=0.22,
                metallic=0.25,
                specular=0.80,
                texture_id="tex_sip_cbd_warm",
                uv_scale=[0.75, 0.75],
                gray_value=0.58,
                gray_roughness=0.62,
            ),
            "office_facade_light": MaterialSpec(
                base_color=[0.90, 0.92, 0.95],
                roughness=0.24,
                metallic=0.28,
                specular=0.80,
                texture_id="tex_sip_cbd_silver",
                uv_scale=[0.85, 0.85],
                gray_value=0.62,
                gray_roughness=0.62,
            ),
            "office_facade_dark": MaterialSpec(
                base_color=[0.76, 0.82, 0.88],
                roughness=0.16,
                metallic=0.36,
                specular=0.88,
                texture_id="tex_sip_cbd_blue",
                uv_scale=[0.85, 0.85],
                gray_value=0.38,
                gray_roughness=0.52,
            ),
            # --- Textured Plazas, Xinggang St Asphalt, Park Lawns & Jinji Lake Water ---
            "plaza_granite_light": MaterialSpec(
                base_color=[0.88, 0.87, 0.84],
                roughness=0.68,
                metallic=0.0,
                specular=0.50,
                texture_id="tex_sip_granite_light",
                normal_texture_id="tex_sip_granite_normal",
                uv_scale=[1.2, 1.2],
                gray_value=0.62,
                gray_roughness=0.78,
            ),
            "sip_plaza_granite_dark": MaterialSpec(
                base_color=[0.85, 0.87, 0.90],
                roughness=0.66,
                metallic=0.0,
                specular=0.52,
                texture_id="tex_sip_granite_dark",
                uv_scale=[1.1, 1.1],
                gray_value=0.44,
                gray_roughness=0.82,
            ),
            "sidewalk_paver": MaterialSpec(
                base_color=[0.84, 0.83, 0.80],
                roughness=0.76,
                metallic=0.0,
                specular=0.44,
                texture_id="tex_sip_granite_light",
                uv_scale=[1.5, 1.5],
                gray_value=0.58,
            ),
            "asphalt_road": MaterialSpec(
                base_color=[0.90, 0.91, 0.93],
                roughness=0.78,
                metallic=0.0,
                specular=0.42,
                texture_id="tex_sip_asphalt",
                uv_scale=[1.4, 1.4],
                gray_value=0.32,
            ),
            "median_grass": MaterialSpec(
                base_color=[0.92, 0.96, 0.90],
                roughness=0.88,
                metallic=0.0,
                specular=0.28,
                texture_id="tex_sip_grass_park",
                uv_scale=[1.2, 1.2],
                gray_value=0.40,
            ),
            "water_lake": MaterialSpec(
                base_color=[0.86, 0.94, 0.98],
                roughness=0.06,
                metallic=0.14,
                specular=0.96,
                texture_id="tex_sip_water_lake",
                uv_scale=[0.8, 0.8],
                gray_value=0.22,
                gray_roughness=0.25,
            ),
            # --- Crisp Chinese Road & Commercial Signage ---
            "sign_xinggang_gantry_mat": MaterialSpec(
                base_color=[1.0, 1.0, 1.0],
                roughness=0.34,
                metallic=0.05,
                specular=0.55,
                texture_id="tex_sign_xinggang_gantry",
                gray_value=0.42,
            ),
            "sign_xinggang_street_mat": MaterialSpec(
                base_color=[1.0, 1.0, 1.0],
                roughness=0.36,
                metallic=0.05,
                specular=0.55,
                texture_id="tex_sign_xinggang_street",
                gray_value=0.42,
            ),
            "sign_suzhou_center_mat": MaterialSpec(
                base_color=[1.0, 1.0, 1.0],
                roughness=0.28,
                metallic=0.06,
                specular=0.68,
                emissive_color=[0.90, 0.93, 0.98],
                emissive_strength=0.38,
                texture_id="tex_sign_suzhou_center",
                gray_value=0.38,
            ),
            # --- Dappled Leafy Tree Foliage & Bark Textures ---
            "tree_bark": MaterialSpec(
                base_color=[0.88, 0.86, 0.84],
                roughness=0.90,
                texture_id="tex_sip_bark",
                uv_scale=[1.0, 1.0],
                gray_value=0.32,
            ),
            "foliage_green": MaterialSpec(
                base_color=[0.94, 0.96, 0.92],
                roughness=0.80,
                texture_id="tex_sip_foliage_green",
                uv_scale=[1.5, 1.5],
                gray_value=0.40,
            ),
            "foliage_dark": MaterialSpec(
                base_color=[0.92, 0.94, 0.90],
                roughness=0.84,
                texture_id="tex_sip_foliage_dark",
                uv_scale=[1.5, 1.5],
                gray_value=0.34,
            ),
            "foliage_willow": MaterialSpec(
                base_color=[0.95, 0.97, 0.92],
                roughness=0.78,
                texture_id="tex_sip_foliage_willow",
                uv_scale=[1.5, 1.5],
                gray_value=0.44,
            ),
        }
    )


def build_district(cfg: dict[str, Any], scene: CityIRScene, ir_dir: Path) -> None:
    """Populate CityIR for Suzhou SIP Gate of the Orient & Suzhou Center (`suzhou/sip_xinggang_01`)."""
    _register_sip_materials_and_textures(scene, ir_dir)

    # 1. Build all multi-material procedural meshes in world ENU meters
    gate_mesh = build_gate_of_the_orient_mesh(cfg, ir_dir)
    podiums_mesh, canopy_mesh = build_suzhou_center_meshes(cfg, ir_dir)
    roads_mesh, water_mesh = build_roads_and_plazas_mesh(cfg, ir_dir)
    skyline_mesh = build_skyline_and_pavilions_mesh(cfg, ir_dir)
    furniture_mesh, trees_mesh = build_props_and_vegetation_meshes(cfg, ir_dir)

    scene.custom_meshes.extend(
        [
            gate_mesh,
            podiums_mesh,
            canopy_mesh,
            roads_mesh,
            water_mesh,
            skyline_mesh,
            furniture_mesh,
            trees_mesh,
        ]
    )

    # 2. Place world-ENU mesh actors at origin (bearing_deg=90.0 -> zero UE yaw)
    scene.roads.append(
        ActorSpec(
            id="sip_roads_and_plazas",
            category="roads",
            kind="mesh",
            mesh_id=roads_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm",
        )
    )
    scene.waterways.append(
        ActorSpec(
            id="jinji_lake_water",
            category="waterways",
            kind="mesh",
            mesh_id=water_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            cast_shadow=False,
            source="osm/way/522117919",
        )
    )
    scene.landmarks.extend(
        [
            ActorSpec(
                id="gate_of_the_orient",
                category="landmarks",
                kind="mesh",
                mesh_id=gate_mesh.id,
                position_en_m=[0.0, 0.0, 0.0],
                bearing_deg=90.0,
                source="osm/way/933819302+933819303",
                tags=["landmark", "hero"],
            ),
            ActorSpec(
                id="suzhou_center_podiums",
                category="landmarks",
                kind="mesh",
                mesh_id=podiums_mesh.id,
                position_en_m=[0.0, 0.0, 0.0],
                bearing_deg=90.0,
                source="osm/way/480395603",
                tags=["landmark", "podium"],
            ),
            ActorSpec(
                id="suzhou_center_wings_canopy",
                category="landmarks",
                kind="mesh",
                mesh_id=canopy_mesh.id,
                position_en_m=[0.0, 0.0, 0.0],
                bearing_deg=90.0,
                source="osm/way/540697972",
                tags=["landmark", "canopy"],
            ),
        ]
    )
    scene.buildings.append(
        ActorSpec(
            id="sip_cbd_skyline",
            category="buildings",
            kind="mesh",
            mesh_id=skyline_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm",
        )
    )
    scene.props.append(
        ActorSpec(
            id="sip_street_furniture",
            category="props",
            kind="mesh",
            mesh_id=furniture_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="generated",
        )
    )
    scene.vegetation.append(
        ActorSpec(
            id="sip_trees",
            category="vegetation",
            kind="mesh",
            mesh_id=trees_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="generated",
        )
    )

    scene.notes.extend(
        [
            "Gate of the Orient modeled as twin sculpted tapering legs + separate curved upper connecting bridge + tapered arch-crest crown (301.8m), preserving 67m x 228m completely open central portal.",
            "Underground Xinggang Street tunnels (way/473985226, way/522117178) hidden per plan §2.3; surface Xinggang St boulevard, City Plaza, Jinji Lake boardwalk & water modeled.",
            "Surrounding Suzhou Center towers (T1-T7) positioned at real OSM coordinates strictly north/south of Gate of the Orient so View A portal sightline remains unobstructed.",
            "T06-SIP daylight polish: 16 procedural PBR textures (reflective curtain-wall glass, skylight canopy grid, flamed granite pavers, travertine stone, asphalt, Jinji Lake ripples, park grass & CJK signage), smoother multi-tone trees, and enriched plaza greenery.",
        ]
    )
