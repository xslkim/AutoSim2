"""Procedural high-resolution PBR textures and crisp Suzhou Chinese signage for Gusu Pingjiang Road."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.schema import CityIRScene, MaterialSpec, TextureAssetSpec
from autosim2.citygen.texture_gen import (
    generate_normal_from_height,
    generate_sign_texture,
    generate_tile_roof_texture,
)


def _normal_from_image(src_png: Path, out_png: Path, strength: float = 2.2) -> Path:
    """Derive a tangent-space RGB normal map PNG from a grayscale luminance height of `src_png`."""
    arr = np.asarray(Image.open(src_png).convert("L"), dtype=np.float32) / 255.0
    return generate_normal_from_height(arr, out_png, strength=strength)


def _generate_stone_masonry_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int],
    mortar_rgb: tuple[int, int, int],
    rows: int = 8,
    cols: int = 4,
    size: tuple[int, int] = (1024, 1024),
    damp_bottom: bool = False,
    moss_tint: float = 0.0,
    seed: int = 21,
) -> Path:
    """Generate weathered Suzhou dressed granite block masonry (驳岸条石 / 武康石 / 桥石)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)

    rh = max(1, h // rows)
    cw = max(1, w // cols)
    mortar = np.array(mortar_rgb, dtype=np.float32)

    for r in range(rows):
        y0 = r * rh
        y1 = h if r == rows - 1 else (r + 1) * rh
        x_shift = (cw // 2) if (r % 2 == 1) else 0
        for c in range(cols + 1):
            x0 = max(0, c * cw - x_shift)
            x1 = min(w, (c + 1) * cw - x_shift)
            if x1 <= x0:
                continue
            tone = rng.uniform(-14.0, 14.0)
            warmth = rng.uniform(-4.0, 4.0)
            arr[y0:y1, x0:x1, 0] += tone + warmth
            arr[y0:y1, x0:x1, 1] += tone
            arr[y0:y1, x0:x1, 2] += tone - warmth * 0.5
            # Subtle chisel-bevel highlight on top edge & shadow on bottom edge of each stone course
            arr[y0 : min(h, y0 + 8), x0:x1] += 6.0
            arr[max(0, y1 - 8) : y1, x0:x1] -= 7.0
            if x0 > 0:
                arr[y0:y1, x0 : min(w, x0 + 5)] = mortar
        arr[y0 : min(h, y0 + 5), :] = mortar

    # Fine mineral granite speckles + low-frequency weathering patches
    coarse = rng.normal(0.0, 14.0, size=(24, 24)).astype(np.float32)
    c_img = Image.fromarray(np.clip(128.0 + coarse * 2.0, 0, 255).astype(np.uint8), mode="L")
    mottle = (np.asarray(c_img.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) - 128.0) * 0.45
    arr += mottle[:, :, None] + rng.normal(0.0, 4.2, size=(h, w, 3))

    if damp_bottom:
        # Dark wet algae/moss band near waterline (higher y in PNG = lower V on vertical walls)
        y_t = np.linspace(0.0, 1.0, h, dtype=np.float32)
        grad = 1.0 - 0.42 * (y_t ** 1.4)
        arr *= grad[:, None, None]
        arr[:, :, 1] += (y_t ** 1.6)[:, None] * (12.0 + moss_tint * 14.0)
        arr[:, :, 0] -= (y_t ** 1.8)[:, None] * 6.0

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_plaster_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int] = (224, 220, 212),
    stain_strength: float = 14.0,
    damp_base_darkening: float = 0.14,
    size: tuple[int, int] = (1024, 1024),
    seed: int = 33,
) -> Path:
    """Generate authentic Jiangnan aged lime-whitewashed plaster (粉墙) with organic mottling & subtle rainwash."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size

    # Multi-scale lime-wash trowel & humidity blotches
    coarse = rng.normal(0.0, stain_strength, size=(16, 16)).astype(np.float32)
    c1 = np.asarray(
        Image.fromarray(np.clip(128.0 + coarse * 2.2, 0, 255).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BILINEAR),
        dtype=np.float32,
    ) - 128.0
    med = rng.normal(0.0, stain_strength * 0.7, size=(48, 48)).astype(np.float32)
    c2 = np.asarray(
        Image.fromarray(np.clip(128.0 + med * 2.0, 0, 255).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BILINEAR),
        dtype=np.float32,
    ) - 128.0

    # Faint vertical rain-streaks descending from eaves
    col_streaks = rng.normal(0.0, stain_strength * 0.35, size=(1, 96)).astype(np.float32)
    streaks = (
        np.asarray(
            Image.fromarray(np.clip(128.0 + col_streaks * 3.0, 0, 255).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BILINEAR),
            dtype=np.float32,
        )
        - 128.0
    ) * 0.18

    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)
    arr += (c1 * 0.38 + c2 * 0.22 + streaks)[:, :, None]
    arr += rng.normal(0.0, 2.5, size=(h, w, 3))

    # Subtle darkening at bottom edge (capillary dampness) & top edge (eave wash)
    y_norm = np.linspace(0.0, 1.0, h, dtype=np.float32)
    top_band = 1.0 - 0.08 * np.exp(-y_norm * 10.0)
    bot_band = 1.0 - damp_base_darkening * np.exp(-(1.0 - y_norm) * 7.5)
    arr *= (top_band * bot_band)[:, None, None]

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_granite_flagstone_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int] = (138, 140, 142),
    joint_rgb: tuple[int, int, int] = (72, 75, 78),
    size: tuple[int, int] = (1024, 1024),
    seed: int = 44,
) -> Path:
    """Generate Pingjiang Road's signature transverse granite long-slab paving (长条花岗石弹石路)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)

    cols = 14
    cw = max(1, w // cols)
    joint = np.array(joint_rgb, dtype=np.float32)
    for c in range(cols):
        x0 = c * cw
        x1 = w if c == cols - 1 else (c + 1) * cw
        splits = [0, h // 3 + int(rng.integers(-36, 36)), 2 * h // 3 + int(rng.integers(-36, 36)), h]
        for s_idx in range(len(splits) - 1):
            y0, y1 = max(0, splits[s_idx]), min(h, splits[s_idx + 1])
            tone = rng.uniform(-13.0, 13.0)
            arr[y0:y1, x0:x1] += tone
            arr[y0 : min(h, y0 + 5), x0:x1] = joint
        arr[:, x0 : min(w, x0 + 5)] = joint

    # Foot-worn slightly lighter center lane patina + granite speckle
    y_wear = 1.0 + 0.06 * np.exp(-((np.linspace(-1.0, 1.0, h, dtype=np.float32)) ** 2) * 3.5)
    arr *= y_wear[:, None, None]
    arr += rng.normal(0.0, 3.8, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_wood_grain_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int] = (58, 36, 24),
    grain_amp: float = 12.0,
    planks: int = 8,
    size: tuple[int, int] = (512, 512),
    seed: int = 55,
) -> Path:
    """Generate authentic dark/warm Jiangnan timber grain texture for doors, eaves & lattice frames."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)

    # Vertical wood fibers + plank seams
    x = np.linspace(0, 18.0 * np.pi, w, dtype=np.float32)
    y = np.linspace(0, 3.0 * np.pi, h, dtype=np.float32)
    fibers = np.sin(x[None, :] + 1.4 * np.sin(y[:, None])) * grain_amp * 0.55
    arr += fibers[:, :, None]
    pw = max(1, w // planks)
    for p in range(planks):
        x0, x1 = p * pw, min(w, (p + 1) * pw)
        arr[:, x0:x1] += rng.uniform(-6.0, 6.0)
        arr[:, x0 : min(w, x0 + 3)] *= 0.58
    arr += rng.normal(0.0, 2.5, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_asphalt_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int] = (54, 56, 60),
    size: tuple[int, int] = (512, 512),
    seed: int = 66,
) -> Path:
    """Generate realistic fine-aggregate Chinese urban asphalt for Ganjiang East Road."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)
    # Subtle longitudinal tire wear bands + fine mineral aggregate grain
    wear = 1.0 - 0.08 * np.sin(np.linspace(0, 4.0 * np.pi, h, dtype=np.float32))[:, None, None]
    arr *= wear
    arr += rng.normal(0.0, 6.5, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_canal_water_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int] = (24, 48, 40),
    size: tuple[int, int] = (512, 512),
    seed: int = 77,
) -> Path:
    """Generate subtle jade-green Jiangnan canal water ripple variation."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    u = np.linspace(0, 12.0 * np.pi, w, dtype=np.float32)
    v = np.linspace(0, 18.0 * np.pi, h, dtype=np.float32)
    rip = (np.sin(u[None, :] + 0.8 * np.sin(v[:, None])) + 0.5 * np.cos(v[:, None] * 1.7)) * 3.5
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)
    arr += rip[:, :, None] + rng.normal(0.0, 1.4, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_foliage_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int],
    highlight_rgb: tuple[int, int, int],
    shadow_rgb: tuple[int, int, int],
    size: tuple[int, int] = (512, 512),
    seed: int = 88,
) -> Path:
    """Generate dappled leafy foliage texture so willow & camphor crowns show natural leaf variation."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    img = Image.new("RGB", (w, h), base_rgb)
    draw = ImageDraw.Draw(img)
    for _ in range(900):
        cx = int(rng.integers(0, w))
        cy = int(rng.integers(0, h))
        rx = int(rng.integers(4, 14))
        ry = int(rng.integers(7, 22))
        pick = rng.random()
        col = highlight_rgb if pick > 0.62 else (shadow_rgb if pick < 0.34 else base_rgb)
        jitter = int(rng.integers(-8, 9))
        col_j = tuple(int(np.clip(c + jitter, 0, 255)) for c in col)
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col_j)
    img.save(output_path, format="PNG")
    return output_path


def _generate_stele_texture(output_path: Path, size: tuple[int, int] = (512, 768)) -> Path:
    """Generate an engraved dark stone map stele texture resembling Song Dynasty Pingjiang Tu (平江图)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = size
    img = Image.new("RGB", (w, h), (44, 48, 52))
    draw = ImageDraw.Draw(img)
    draw.rectangle([22, 22, w - 22, h - 22], outline=(128, 132, 126), width=5)
    draw.rectangle([38, 38, w - 38, h - 38], outline=(98, 102, 98), width=2)
    for gx in range(72, w - 70, 44):
        draw.line([(gx, 120), (gx, h - 70)], fill=(104, 110, 106), width=2)
    for gy in range(135, h - 70, 52):
        draw.line([(64, gy), (w - 64, gy)], fill=(96, 102, 98), width=2)
    draw.rectangle([58, 116, w - 58, h - 64], outline=(136, 140, 132), width=4)
    img.save(output_path, format="PNG")
    return output_path


def register_gusu_materials_and_textures(scene: CityIRScene, ir_dir: Path) -> None:
    """Generate high-resolution procedural PBR textures & register Gusu-specific materials on `scene`."""
    tex_dir = ir_dir / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)

    # 1. Architectural & natural surface textures (all dual-look compatible)
    tile_path = generate_tile_roof_texture(
        tex_dir / "gusu_clay_tile.png",
        tile_rgb=(54, 58, 65),
        groove_rgb=(22, 25, 30),
        cols=24,
        rows=18,
        size=(1024, 1024),
        seed=108,
    )
    plaster_path = _generate_plaster_texture(
        tex_dir / "gusu_white_plaster.png",
        base_rgb=(224, 220, 212),
        stain_strength=13.0,
        damp_base_darkening=0.12,
        seed=109,
    )
    plaster_aged_path = _generate_plaster_texture(
        tex_dir / "gusu_white_plaster_aged.png",
        base_rgb=(202, 198, 188),
        stain_strength=19.0,
        damp_base_darkening=0.18,
        seed=110,
    )
    plaster_damp_path = _generate_plaster_texture(
        tex_dir / "gusu_plaster_damp.png",
        base_rgb=(128, 132, 124),
        stain_strength=22.0,
        damp_base_darkening=0.30,
        size=(512, 512),
        seed=115,
    )
    embank_path = _generate_stone_masonry_texture(
        tex_dir / "gusu_embankment_stone.png",
        base_rgb=(122, 124, 118),
        mortar_rgb=(64, 66, 62),
        rows=6,
        cols=4,
        damp_bottom=False,
        seed=111,
    )
    embank_wet_path = _generate_stone_masonry_texture(
        tex_dir / "gusu_embankment_wet.png",
        base_rgb=(64, 72, 65),
        mortar_rgb=(32, 37, 34),
        rows=5,
        cols=4,
        damp_bottom=True,
        moss_tint=0.8,
        seed=112,
    )
    wukang_path = _generate_stone_masonry_texture(
        tex_dir / "gusu_wukang_stone.png",
        base_rgb=(104, 82, 78),
        mortar_rgb=(54, 42, 40),
        rows=6,
        cols=3,
        damp_bottom=True,
        moss_tint=0.3,
        size=(512, 512),
        seed=116,
    )
    flagstone_path = _generate_granite_flagstone_texture(
        tex_dir / "gusu_flagstone.png",
        base_rgb=(140, 142, 144),
        joint_rgb=(74, 77, 80),
        seed=113,
    )
    bridge_stone_path = _generate_stone_masonry_texture(
        tex_dir / "gusu_bridge_granite.png",
        base_rgb=(156, 153, 146),
        mortar_rgb=(90, 88, 84),
        rows=5,
        cols=3,
        seed=114,
    )
    sidewalk_path = _generate_stone_masonry_texture(
        tex_dir / "gusu_sidewalk_granite.png",
        base_rgb=(162, 160, 154),
        mortar_rgb=(104, 102, 98),
        rows=8,
        cols=8,
        size=(512, 512),
        seed=117,
    )
    dark_wood_path = _generate_wood_grain_texture(
        tex_dir / "gusu_dark_wood.png",
        base_rgb=(56, 36, 25),
        grain_amp=12.0,
        planks=8,
        seed=118,
    )
    warm_wood_path = _generate_wood_grain_texture(
        tex_dir / "gusu_warm_wood.png",
        base_rgb=(104, 66, 40),
        grain_amp=14.0,
        planks=6,
        seed=119,
    )
    asphalt_path = _generate_asphalt_texture(
        tex_dir / "gusu_asphalt.png",
        base_rgb=(54, 56, 60),
        seed=120,
    )
    water_path = _generate_canal_water_texture(
        tex_dir / "gusu_canal_water.png",
        base_rgb=(24, 50, 42),
        seed=121,
    )
    willow_fol_path = _generate_foliage_texture(
        tex_dir / "gusu_willow_foliage.png",
        base_rgb=(74, 114, 54),
        highlight_rgb=(106, 148, 72),
        shadow_rgb=(44, 74, 34),
        seed=122,
    )
    camphor_fol_path = _generate_foliage_texture(
        tex_dir / "gusu_camphor_foliage.png",
        base_rgb=(54, 92, 46),
        highlight_rgb=(82, 122, 64),
        shadow_rgb=(32, 58, 28),
        seed=123,
    )
    stele_path = _generate_stele_texture(tex_dir / "gusu_pingjiang_stele.png")

    surface_textures = [
        ("gusu_clay_tile_tex", tile_path),
        ("gusu_plaster_tex", plaster_path),
        ("gusu_plaster_aged_tex", plaster_aged_path),
        ("gusu_plaster_damp_tex", plaster_damp_path),
        ("gusu_embankment_tex", embank_path),
        ("gusu_embankment_wet_tex", embank_wet_path),
        ("gusu_wukang_stone_tex", wukang_path),
        ("gusu_flagstone_tex", flagstone_path),
        ("gusu_bridge_granite_tex", bridge_stone_path),
        ("gusu_sidewalk_tex", sidewalk_path),
        ("gusu_dark_wood_tex", dark_wood_path),
        ("gusu_warm_wood_tex", warm_wood_path),
        ("gusu_asphalt_tex", asphalt_path),
        ("gusu_canal_water_tex", water_path),
        ("gusu_willow_fol_tex", willow_fol_path),
        ("gusu_camphor_fol_tex", camphor_fol_path),
        ("gusu_stele_tex", stele_path),
    ]
    for tid, p in surface_textures:
        scene.textures.append(
            TextureAssetSpec(id=tid, path=f"textures/{p.name}", srgb=True, source="generated")
        )

    # Tangent-space normal maps (sRGB=False) for crisp tactile relief on stone, flagstones & roof tiles
    normal_sources = [
        ("gusu_clay_tile_n", tile_path, 2.6),
        ("gusu_flagstone_n", flagstone_path, 2.4),
        ("gusu_embankment_n", embank_path, 2.4),
        ("gusu_embankment_wet_n", embank_wet_path, 2.2),
        ("gusu_bridge_granite_n", bridge_stone_path, 2.2),
        ("gusu_wukang_stone_n", wukang_path, 2.5),
    ]
    for nid, src_p, strength in normal_sources:
        np_path = _normal_from_image(src_p, tex_dir / f"{nid}.png", strength=strength)
        scene.textures.append(
            TextureAssetSpec(id=nid, path=f"textures/{np_path.name}", srgb=False, source="generated")
        )

    # Upgrade Gusu PBR materials (gray look still uses gray_value automatically!)
    scene.materials["clay_tile_dark"] = MaterialSpec(
        base_color=[0.22, 0.23, 0.25],
        roughness=0.72,
        specular=0.42,
        texture_id="gusu_clay_tile_tex",
        normal_texture_id="gusu_clay_tile_n",
        uv_scale=[1.35, 1.35],
        gray_value=0.22,
        gray_roughness=0.82,
    )
    scene.materials["white_plaster"] = MaterialSpec(
        base_color=[0.88, 0.86, 0.83],
        roughness=0.86,
        specular=0.24,
        texture_id="gusu_plaster_tex",
        uv_scale=[0.40, 0.40],
        gray_value=0.76,
        gray_roughness=0.88,
    )
    scene.materials["white_plaster_aged"] = MaterialSpec(
        base_color=[0.79, 0.77, 0.73],
        roughness=0.89,
        specular=0.22,
        texture_id="gusu_plaster_aged_tex",
        uv_scale=[0.40, 0.40],
        gray_value=0.68,
        gray_roughness=0.90,
    )
    scene.materials["plaster_damp_base"] = MaterialSpec(
        base_color=[0.50, 0.52, 0.48],
        roughness=0.84,
        specular=0.30,
        texture_id="gusu_plaster_damp_tex",
        uv_scale=[0.6, 0.6],
        gray_value=0.44,
        gray_roughness=0.88,
    )
    scene.materials["dark_wood"] = MaterialSpec(
        base_color=[0.22, 0.14, 0.10],
        roughness=0.62,
        specular=0.42,
        texture_id="gusu_dark_wood_tex",
        uv_scale=[1.0, 1.0],
        gray_value=0.28,
    )
    scene.materials["warm_wood"] = MaterialSpec(
        base_color=[0.41, 0.26, 0.16],
        roughness=0.58,
        specular=0.44,
        texture_id="gusu_warm_wood_tex",
        uv_scale=[1.0, 1.0],
        gray_value=0.36,
    )
    scene.materials["stone_embankment"] = MaterialSpec(
        base_color=[0.48, 0.49, 0.46],
        roughness=0.84,
        specular=0.36,
        texture_id="gusu_embankment_tex",
        normal_texture_id="gusu_embankment_n",
        uv_scale=[0.55, 0.55],
        gray_value=0.45,
        gray_roughness=0.85,
    )
    scene.materials["stone_embankment_wet"] = MaterialSpec(
        base_color=[0.25, 0.28, 0.25],
        roughness=0.22,
        specular=0.78,
        texture_id="gusu_embankment_wet_tex",
        normal_texture_id="gusu_embankment_wet_n",
        uv_scale=[0.55, 0.55],
        gray_value=0.28,
        gray_roughness=0.55,
    )
    scene.materials["stone_paving_flagstone"] = MaterialSpec(
        base_color=[0.54, 0.55, 0.56],
        roughness=0.74,
        specular=0.42,
        texture_id="gusu_flagstone_tex",
        normal_texture_id="gusu_flagstone_n",
        uv_scale=[0.85, 0.85],
        gray_value=0.52,
        gray_roughness=0.80,
    )
    scene.materials["stone_bridge"] = MaterialSpec(
        base_color=[0.61, 0.60, 0.57],
        roughness=0.76,
        specular=0.40,
        texture_id="gusu_bridge_granite_tex",
        normal_texture_id="gusu_bridge_granite_n",
        uv_scale=[0.55, 0.55],
        gray_value=0.60,
        gray_roughness=0.78,
    )
    scene.materials["stone_step"] = MaterialSpec(
        base_color=[0.56, 0.55, 0.52],
        roughness=0.75,
        specular=0.40,
        texture_id="gusu_bridge_granite_tex",
        normal_texture_id="gusu_bridge_granite_n",
        uv_scale=[0.70, 0.70],
        gray_value=0.56,
        gray_roughness=0.80,
    )
    scene.materials["wukang_stone"] = MaterialSpec(
        base_color=[0.41, 0.32, 0.31],
        roughness=0.80,
        specular=0.38,
        texture_id="gusu_wukang_stone_tex",
        normal_texture_id="gusu_wukang_stone_n",
        uv_scale=[0.65, 0.65],
        gray_value=0.38,
        gray_roughness=0.84,
    )
    scene.materials["median_grass"] = MaterialSpec(
        base_color=[0.22, 0.31, 0.18],
        roughness=0.92,
        specular=0.20,
        texture_id="gusu_camphor_fol_tex",
        uv_scale=[0.9, 0.9],
        gray_value=0.40,
    )
    scene.materials["asphalt_road"] = MaterialSpec(
        base_color=[0.21, 0.22, 0.24],
        roughness=0.82,
        specular=0.38,
        texture_id="gusu_asphalt_tex",
        uv_scale=[1.2, 1.2],
        gray_value=0.32,
    )
    scene.materials["sidewalk_paver"] = MaterialSpec(
        base_color=[0.63, 0.62, 0.60],
        roughness=0.78,
        specular=0.36,
        texture_id="gusu_sidewalk_tex",
        uv_scale=[1.0, 1.0],
        gray_value=0.58,
    )
    scene.materials["canal_bed_dark"] = MaterialSpec(
        base_color=[0.06, 0.10, 0.08],
        roughness=0.95,
        gray_value=0.14,
    )
    scene.materials["water_canal"] = MaterialSpec(
        base_color=[0.09, 0.19, 0.16],
        roughness=0.04,
        metallic=0.14,
        specular=0.98,
        texture_id="gusu_canal_water_tex",
        uv_scale=[0.6, 0.6],
        gray_value=0.18,
        gray_roughness=0.18,
    )
    scene.materials["foliage_willow"] = MaterialSpec(
        base_color=[0.29, 0.45, 0.21],
        roughness=0.78,
        specular=0.32,
        texture_id="gusu_willow_fol_tex",
        uv_scale=[1.4, 1.4],
        gray_value=0.44,
    )
    scene.materials["foliage_green"] = MaterialSpec(
        base_color=[0.21, 0.36, 0.18],
        roughness=0.80,
        specular=0.30,
        texture_id="gusu_camphor_fol_tex",
        uv_scale=[1.4, 1.4],
        gray_value=0.40,
    )
    scene.materials["foliage_dark"] = MaterialSpec(
        base_color=[0.16, 0.28, 0.14],
        roughness=0.84,
        specular=0.28,
        texture_id="gusu_camphor_fol_tex",
        uv_scale=[1.4, 1.4],
        gray_value=0.34,
    )
    scene.materials["lantern_red"] = MaterialSpec(
        base_color=[0.82, 0.13, 0.09],
        roughness=0.52,
        emissive_color=[0.95, 0.34, 0.12],
        emissive_strength=0.45,
        gray_value=0.50,
    )
    scene.materials["gusu_stele_stone"] = MaterialSpec(
        base_color=[0.24, 0.26, 0.27],
        roughness=0.60,
        texture_id="gusu_stele_tex",
        uv_scale=[1.0, 1.0],
        gray_value=0.32,
    )
    scene.materials["grey_brick_suzhou"] = MaterialSpec(
        base_color=[0.38, 0.39, 0.41],
        roughness=0.84,
        gray_value=0.40,
    )
    scene.materials["balustrade_stone"] = MaterialSpec(
        base_color=[0.69, 0.68, 0.65],
        roughness=0.74,
        texture_id="gusu_bridge_granite_tex",
        uv_scale=[0.7, 0.7],
        gray_value=0.64,
    )
    scene.materials["boat_hull_wood"] = MaterialSpec(
        base_color=[0.26, 0.17, 0.11],
        roughness=0.56,
        specular=0.44,
        texture_id="gusu_dark_wood_tex",
        uv_scale=[1.2, 1.2],
        gray_value=0.30,
    )
    scene.materials["boat_canopy_bamboo"] = MaterialSpec(
        base_color=[0.14, 0.14, 0.15],
        roughness=0.82,
        gray_value=0.22,
    )

    # 2. Crisp Chinese Suzhou signage & shop plaques (traditional KaiTi gold-on-wood & blue street signs)
    sign_specs = [
        ("sign_pingjiang_arch", "sign_pingjiang_arch.png", "平江历史街区", "PINGJIANG HISTORIC DISTRICT", (34, 24, 18), (232, 202, 130), (188, 154, 88), (1024, 320), "serif"),
        ("sign_sipo_bridge", "sign_sipo_bridge.png", "思婆桥", "", (56, 52, 48), (232, 228, 218), (146, 140, 130), (512, 224), "serif"),
        ("sign_jianxin_alley", "sign_jianxin_alley.png", "建新巷", "Jianxin Xiang", (34, 102, 196), (255, 255, 255), (242, 246, 252), (640, 256), "sans_bold"),
        ("sign_pingjiang_rd", "sign_pingjiang_rd.png", "平江路", "Pingjiang Lu", (30, 96, 188), (255, 255, 255), (240, 244, 250), (640, 256), "sans_bold"),
        ("sign_ganjiang_rd", "sign_ganjiang_rd.png", "干将东路", "Ganjiang E. Rd", (24, 92, 184), (255, 255, 255), (240, 244, 250), (1024, 320), "sans_bold"),
        ("sign_yuan_bridge", "sign_yuan_bridge.png", "苑 桥", "", (58, 54, 50), (232, 226, 214), (160, 152, 138), (512, 224), "serif"),
        ("sign_shop_tea", "sign_shop_tea.png", "平江茶社", "", (36, 22, 15), (228, 196, 122), (172, 136, 76), (768, 256), "serif"),
        ("sign_shop_pingtan", "sign_shop_pingtan.png", "姑苏评弹", "", (32, 20, 14), (230, 198, 126), (174, 138, 78), (768, 256), "serif"),
        ("sign_shop_books", "sign_shop_books.png", "墨香书坊", "", (28, 28, 30), (232, 226, 210), (156, 146, 122), (768, 256), "serif"),
        ("sign_shop_silk", "sign_shop_silk.png", "吴门苏绣", "", (44, 24, 18), (232, 200, 128), (176, 140, 82), (768, 256), "serif"),
    ]
    for mat_id, fname, title, sub, bg, fg, border, sz, fstyle in sign_specs:
        out_p = generate_sign_texture(
            tex_dir / fname,
            title=title,
            subtitle=sub,
            bg_rgb=bg,
            fg_rgb=fg,
            border_rgb=border,
            size=sz,
            font_style=fstyle,
        )
        tex_id = f"{mat_id}_tex"
        scene.textures.append(
            TextureAssetSpec(id=tex_id, path=f"textures/{out_p.name}", srgb=True, source="generated")
        )
        em_str = 0.14 if mat_id == "sign_jianxin_alley" else (0.08 if mat_id in ("sign_pingjiang_rd", "sign_ganjiang_rd") else 0.0)
        scene.materials[mat_id] = MaterialSpec(
            base_color=[1.0, 1.0, 1.0],
            roughness=0.40,
            specular=0.45,
            emissive_color=[0.42, 0.62, 0.92] if em_str > 0 else [0.0, 0.0, 0.0],
            emissive_strength=em_str,
            texture_id=tex_id,
            uv_scale=[1.0, 1.0],
            gray_value=0.40,
            gray_roughness=0.78,
        )
