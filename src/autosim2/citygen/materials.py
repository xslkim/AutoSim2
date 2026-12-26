"""Shared CityGen dual-look material catalog (gray clay mode + final PBR daylight mode)."""

from __future__ import annotations

from autosim2.citygen.schema import MaterialSpec


def default_material_catalog() -> dict[str, MaterialSpec]:
    """Return shared CityGen materials used across Beijing, Gusu, and SIP districts.

    Every material has:
    - Full PBR daylight properties (base_color sRGB, roughness, metallic, specular)
    - Curated `gray_value` & `gray_roughness` so `--look gray` shows crisp tonal separation
      between roads, concrete, landmarks, roofs, windows, water, and trees without color.
    District builders can add or override materials on `scene.materials`.
    """
    return {
        # --- Ground, Roads & Markings ---
        "ground_urban": MaterialSpec(
            base_color=[0.42, 0.43, 0.41],
            roughness=0.92,
            gray_value=0.46,
        ),
        "asphalt_road": MaterialSpec(
            base_color=[0.17, 0.18, 0.19],
            roughness=0.86,
            specular=0.35,
            gray_value=0.32,
        ),
        "asphalt_dark": MaterialSpec(
            base_color=[0.12, 0.13, 0.14],
            roughness=0.82,
            specular=0.40,
            gray_value=0.28,
        ),
        "road_marking_white": MaterialSpec(
            base_color=[0.88, 0.88, 0.86],
            roughness=0.65,
            gray_value=0.72,
        ),
        "road_marking_yellow": MaterialSpec(
            base_color=[0.88, 0.68, 0.16],
            roughness=0.62,
            gray_value=0.64,
        ),
        "sidewalk_paver": MaterialSpec(
            base_color=[0.58, 0.57, 0.54],
            roughness=0.84,
            gray_value=0.58,
        ),
        "curb_granite": MaterialSpec(
            base_color=[0.64, 0.64, 0.62],
            roughness=0.78,
            gray_value=0.64,
        ),
        "stone_paving_flagstone": MaterialSpec(
            base_color=[0.44, 0.45, 0.46],
            roughness=0.80,
            gray_value=0.50,
        ),
        "plaza_granite_light": MaterialSpec(
            base_color=[0.68, 0.67, 0.64],
            roughness=0.72,
            gray_value=0.62,
        ),
        "median_grass": MaterialSpec(
            base_color=[0.24, 0.38, 0.18],
            roughness=0.92,
            gray_value=0.40,
        ),
        # --- Concrete, Viaduct & Stone ---
        "concrete_light": MaterialSpec(
            base_color=[0.66, 0.66, 0.64],
            roughness=0.82,
            gray_value=0.66,
        ),
        "concrete_medium": MaterialSpec(
            base_color=[0.52, 0.52, 0.51],
            roughness=0.86,
            gray_value=0.54,
        ),
        "concrete_dark": MaterialSpec(
            base_color=[0.36, 0.37, 0.37],
            roughness=0.88,
            gray_value=0.42,
        ),
        "stone_embankment": MaterialSpec(
            base_color=[0.42, 0.43, 0.41],
            roughness=0.86,
            gray_value=0.46,
        ),
        "stone_embankment_wet": MaterialSpec(
            base_color=[0.22, 0.24, 0.23],
            roughness=0.35,
            specular=0.65,
            gray_value=0.30,
        ),
        "stone_bridge": MaterialSpec(
            base_color=[0.54, 0.53, 0.50],
            roughness=0.82,
            gray_value=0.58,
        ),
        "stone_step": MaterialSpec(
            base_color=[0.50, 0.50, 0.48],
            roughness=0.80,
            gray_value=0.56,
        ),
        # --- Beijing Yizhuang Signature Materials ---
        "brick_red_panel": MaterialSpec(
            base_color=[0.58, 0.20, 0.16],
            roughness=0.48,
            metallic=0.22,
            specular=0.55,
            gray_value=0.48,
        ),
        "brick_red_trim": MaterialSpec(
            base_color=[0.46, 0.15, 0.12],
            roughness=0.52,
            metallic=0.25,
            gray_value=0.42,
        ),
        "metal_silver_clad": MaterialSpec(
            base_color=[0.72, 0.74, 0.76],
            roughness=0.36,
            metallic=0.68,
            gray_value=0.68,
        ),
        "metal_dark": MaterialSpec(
            base_color=[0.18, 0.19, 0.21],
            roughness=0.42,
            metallic=0.60,
            gray_value=0.26,
        ),
        "guardrail_white": MaterialSpec(
            base_color=[0.90, 0.91, 0.92],
            roughness=0.42,
            metallic=0.15,
            gray_value=0.78,
        ),
        "sign_blue": MaterialSpec(
            base_color=[0.06, 0.26, 0.58],
            roughness=0.38,
            metallic=0.10,
            gray_value=0.38,
        ),
        # --- Suzhou Gusu Vernacular Materials ---
        "white_plaster": MaterialSpec(
            base_color=[0.84, 0.83, 0.79],
            roughness=0.86,
            gray_value=0.74,
        ),
        "white_plaster_aged": MaterialSpec(
            base_color=[0.74, 0.73, 0.69],
            roughness=0.90,
            gray_value=0.66,
        ),
        "plaster_damp_base": MaterialSpec(
            base_color=[0.46, 0.47, 0.44],
            roughness=0.88,
            gray_value=0.44,
        ),
        "clay_tile_dark": MaterialSpec(
            base_color=[0.18, 0.19, 0.21],
            roughness=0.78,
            gray_value=0.24,
        ),
        "dark_wood": MaterialSpec(
            base_color=[0.20, 0.13, 0.09],
            roughness=0.68,
            gray_value=0.28,
        ),
        "warm_wood": MaterialSpec(
            base_color=[0.36, 0.22, 0.13],
            roughness=0.62,
            gray_value=0.36,
        ),
        "lantern_red": MaterialSpec(
            base_color=[0.78, 0.12, 0.09],
            roughness=0.55,
            emissive_color=[0.9, 0.25, 0.1],
            emissive_strength=0.35,
            gray_value=0.50,
        ),
        # --- Glass, Curtain Wall & SIP Modern Materials ---
        "window_dark_glass": MaterialSpec(
            base_color=[0.07, 0.10, 0.14],
            roughness=0.10,
            metallic=0.25,
            specular=0.90,
            gray_value=0.18,
            gray_roughness=0.45,
        ),
        "curtain_wall_blue": MaterialSpec(
            base_color=[0.14, 0.24, 0.34],
            roughness=0.08,
            metallic=0.38,
            specular=0.95,
            gray_value=0.34,
            gray_roughness=0.40,
        ),
        "curtain_wall_silver": MaterialSpec(
            base_color=[0.32, 0.39, 0.45],
            roughness=0.10,
            metallic=0.45,
            specular=0.92,
            gray_value=0.44,
            gray_roughness=0.42,
        ),
        "canopy_glass_sky": MaterialSpec(
            base_color=[0.42, 0.56, 0.66],
            roughness=0.08,
            metallic=0.20,
            specular=0.95,
            two_sided=True,
            gray_value=0.62,
            gray_roughness=0.38,
        ),
        "steel_rib_light": MaterialSpec(
            base_color=[0.78, 0.80, 0.82],
            roughness=0.32,
            metallic=0.72,
            gray_value=0.72,
        ),
        "office_facade_light": MaterialSpec(
            base_color=[0.68, 0.69, 0.70],
            roughness=0.62,
            gray_value=0.62,
        ),
        "office_facade_warm": MaterialSpec(
            base_color=[0.66, 0.61, 0.54],
            roughness=0.68,
            gray_value=0.58,
        ),
        "office_facade_dark": MaterialSpec(
            base_color=[0.30, 0.33, 0.37],
            roughness=0.52,
            metallic=0.20,
            gray_value=0.38,
        ),
        # --- Water ---
        "water_canal": MaterialSpec(
            base_color=[0.09, 0.16, 0.14],
            roughness=0.06,
            metallic=0.10,
            specular=0.95,
            gray_value=0.20,
            gray_roughness=0.22,
        ),
        "water_lake": MaterialSpec(
            base_color=[0.10, 0.21, 0.27],
            roughness=0.08,
            metallic=0.08,
            specular=0.92,
            gray_value=0.22,
            gray_roughness=0.25,
        ),
        # --- Vegetation ---
        "tree_bark": MaterialSpec(
            base_color=[0.26, 0.21, 0.17],
            roughness=0.92,
            gray_value=0.32,
        ),
        "foliage_green": MaterialSpec(
            base_color=[0.20, 0.34, 0.16],
            roughness=0.84,
            gray_value=0.40,
        ),
        "foliage_willow": MaterialSpec(
            base_color=[0.26, 0.42, 0.20],
            roughness=0.82,
            gray_value=0.44,
        ),
        "foliage_dark": MaterialSpec(
            base_color=[0.14, 0.26, 0.13],
            roughness=0.86,
            gray_value=0.34,
        ),
    }
