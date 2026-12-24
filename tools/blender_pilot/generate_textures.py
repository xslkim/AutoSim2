#!/usr/bin/env python3
r"""
Procedural PBR Texture Library Generator for AutoSim2 BL (Suzhou Pingjiang Road & Sipo Bridge).

Generates deterministic (seed=108), seamless PBR texture sets (BaseColor sRGB, OpenGL Normal,
and linear ORM [R=AO, G=Roughness, B=Metallic]) plus alpha-masked botanical foliage cards
and authentic Chinese calligraphy Suzhou shopfront plaques.

Output directory: `outputs/parallel/bl/export/textures/`
Metadata file:    `outputs/parallel/bl/export/materials.json`
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def make_tileable_noise(res: int, freq: int, rng: np.random.Generator) -> np.ndarray:
    """Generate smooth periodic 2D value noise in [0, 1] with exact wrap-around continuity."""
    grid = rng.random((freq, freq), dtype=np.float32)
    # Pad periodically and upsample bicubically
    pad = 2
    padded = np.pad(grid, pad, mode="wrap")
    pil_img = Image.fromarray(np.clip(padded * 255.0, 0, 255).astype(np.uint8), mode="L")
    scaled_size = int(round(res * (freq + 2 * pad) / freq))
    up = pil_img.resize((scaled_size, scaled_size), resample=Image.Resampling.BICUBIC)
    arr = np.asarray(up, dtype=np.float32) / 255.0
    margin = int(round(res * pad / freq))
    cropped = arr[margin : margin + res, margin : margin + res]
    if cropped.shape != (res, res):
        cropped = np.asarray(
            Image.fromarray(np.clip(cropped * 255.0, 0, 255).astype(np.uint8)).resize(
                (res, res), Image.Resampling.BILINEAR
            ),
            dtype=np.float32,
        ) / 255.0
    return cropped


def make_fbm(res: int, base_freq: int, octaves: int, rng: np.random.Generator, persistence: float = 0.5) -> np.ndarray:
    total = np.zeros((res, res), dtype=np.float32)
    amp = 1.0
    amp_sum = 0.0
    freq = base_freq
    for _ in range(octaves):
        if freq >= res:
            noise = rng.random((res, res), dtype=np.float32)
        else:
            noise = make_tileable_noise(res, freq, rng)
        total += amp * noise
        amp_sum += amp
        amp *= persistence
        freq *= 2
    out = total / max(amp_sum, 1e-6)
    mn, mx = float(out.min()), float(out.max())
    if mx - mn > 1e-6:
        out = (out - mn) / (mx - mn)
    return out


def height_to_normal_opengl(height: np.ndarray, strength: float = 2.0) -> np.ndarray:
    """
    Convert periodic [0..1] heightfield (row 0 = top of image) to OpenGL tangent-space normal map:
      R = +X (right), G = +Y (up, i.e. -row), B = +Z (out).
    In UE, we set `flip_green_channel = True` on imported normal textures for DirectX tangent space.
    """
    dh_dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5 * strength
    # Row index increases downward, so +Y (up) derivative is (row-1 - row+1)
    dh_dy_up = (np.roll(height, 1, axis=0) - np.roll(height, -1, axis=0)) * 0.5 * strength

    nx = -dh_dx
    ny = -dh_dy_up
    nz = np.ones_like(height, dtype=np.float32)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    nx *= inv_len
    ny *= inv_len
    nz *= inv_len

    rgb = np.stack([(nx * 0.5 + 0.5), (ny * 0.5 + 0.5), (nz * 0.5 + 0.5)], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def pack_orm(ao: np.ndarray, roughness: np.ndarray, metallic: np.ndarray | float = 0.0) -> np.ndarray:
    ao_b, rough_b, met_b = np.broadcast_arrays(
        np.asarray(ao, dtype=np.float32),
        np.asarray(roughness, dtype=np.float32),
        np.asarray(metallic, dtype=np.float32),
    )
    rgb = np.stack([np.clip(ao_b, 0.0, 1.0), np.clip(rough_b, 0.0, 1.0), np.clip(met_b, 0.0, 1.0)], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def save_pbr_set(
    tex_dir: Path,
    name: str,
    bc_uint8: np.ndarray,
    height: np.ndarray,
    normal_strength: float,
    ao: np.ndarray,
    roughness: np.ndarray,
    metallic: np.ndarray | float = 0.0,
) -> Dict[str, str]:
    tex_dir.mkdir(parents=True, exist_ok=True)
    bc_mode = "RGBA" if bc_uint8.shape[-1] == 4 else "RGB"
    bc_rel = f"textures/T_{name}_BC.png"
    n_rel = f"textures/T_{name}_N.png"
    orm_rel = f"textures/T_{name}_ORM.png"

    Image.fromarray(bc_uint8, mode=bc_mode).save(tex_dir / f"T_{name}_BC.png")
    Image.fromarray(height_to_normal_opengl(height, normal_strength), mode="RGB").save(tex_dir / f"T_{name}_N.png")
    Image.fromarray(pack_orm(ao, roughness, metallic), mode="RGB").save(tex_dir / f"T_{name}_ORM.png")

    return {
        "base_color": bc_rel,
        "normal": n_rel,
        "orm": orm_rel,
        "has_alpha": bc_mode == "RGBA",
    }


def make_ashlar_pattern(
    res: int,
    courses: int,
    blocks_per_course: int,
    joint_px: float,
    rng: np.random.Generator,
    irregularity: float = 0.12,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Generate staggered stone/brick courses:
      returns (joint_mask [0=joint, 1=stone], block_rand [0..1 per block], bevel_height [0..1])
    """
    yy, xx = np.meshgrid(np.arange(res, dtype=np.float32), np.arange(res, dtype=np.float32), indexing="ij")
    u = xx / res
    v = yy / res

    # Slight wavy mortar line
    wave = (make_fbm(res, 6, 3, rng) - 0.5) * irregularity
    vc = (v * courses + wave * 0.35) % courses
    course_idx = np.floor(vc).astype(np.int32) % courses
    in_course_y = vc - np.floor(vc)

    # Row-specific stagger and block count jitter
    row_offsets = rng.random(courses, dtype=np.float32)
    uc = (u * blocks_per_course + row_offsets[course_idx] + wave * 0.45) % blocks_per_course
    block_idx = np.floor(uc).astype(np.int32) % blocks_per_course
    in_block_x = uc - np.floor(uc)

    # Distance from block edges in pixels
    course_h_px = res / courses
    block_w_px = res / blocks_per_course
    dist_y = np.minimum(in_course_y, 1.0 - in_course_y) * course_h_px
    dist_x = np.minimum(in_block_x, 1.0 - in_block_x) * block_w_px
    edge_dist = np.minimum(dist_x, dist_y)

    # Smooth bevel from joint to stone face
    stone_mask = np.clip((edge_dist - joint_px * 0.5) / max(joint_px, 1.0), 0.0, 1.0)
    bevel = np.clip((edge_dist - joint_px * 0.35) / (joint_px * 2.2), 0.0, 1.0)

    block_table = rng.random((courses, blocks_per_course), dtype=np.float32)
    block_val = block_table[course_idx, block_idx]
    return stone_mask, block_val, bevel


def load_cjk_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\simkai.ttf",
        r"C:\Windows\Fonts\STKAITI.TTF",
        r"C:\Windows\Fonts\simfang.ttf",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simsun.ttc",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def generate_all_textures(repo_root: Path) -> Dict[str, Any]:
    tex_dir = repo_root / "outputs" / "parallel" / "bl" / "export" / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(108)
    materials_meta: Dict[str, Any] = {}

    # 1. PlasterClean (Jiangnan warm off-white limewash, linear ~0.58 to prevent highlight blowout)
    res = 1024
    f_low = make_fbm(res, 4, 4, rng, 0.55)
    f_hi = make_fbm(res, 32, 4, rng, 0.5)
    yy = np.linspace(0.0, 1.0, res, dtype=np.float32)[:, None]
    rain_streak = make_tileable_noise(res, 24, rng)
    rain_streak = np.asarray(
        Image.fromarray((rain_streak * 255).astype(np.uint8)).resize((res, res // 8)).resize((res, res)),
        dtype=np.float32,
    ) / 255.0
    base_lum = 222.0 + (f_low - 0.5) * 18.0 + (f_hi - 0.5) * 10.0 - (rain_streak - 0.5) * 9.0
    bc = np.stack([base_lum + 3.0, base_lum + 1.0, base_lum - 5.0], axis=-1)
    bc_u8 = np.clip(bc, 178, 240).astype(np.uint8)
    h_plaster = 0.5 + (f_low - 0.5) * 0.35 + (f_hi - 0.5) * 0.45
    rough = 0.85 + (f_low - 0.5) * 0.08
    ao = 0.94 + (f_hi - 0.5) * 0.08
    materials_meta["MI_PlasterClean"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 2.8,
        "textures": save_pbr_set(tex_dir, "PlasterClean", bc_u8, h_plaster, 1.6, ao, rough, 0.0),
    }

    # 2. PlasterWeathered (Mottled aged Suzhou plaster with authentic bright limewash & weathered repair patches)
    patch = make_fbm(res, 5, 5, rng, 0.58)
    stain = make_fbm(res, 9, 4, rng, 0.55)
    lum_w = 206.0 + (patch - 0.5) * 42.0 + (f_hi - 0.5) * 14.0 - np.clip(stain - 0.56, 0, 1) * 58.0
    warm_patch = np.clip(patch - 0.62, 0.0, 0.38) * 32.0
    bc_w = np.stack([lum_w + 4.0 + warm_patch, lum_w + 1.0 + warm_patch * 0.3, lum_w - 6.0], axis=-1)
    bc_w_u8 = np.clip(bc_w, 122, 234).astype(np.uint8)
    h_weath = 0.5 + (patch - 0.5) * 0.5 + (f_hi - 0.5) * 0.5
    rough_w = 0.86 + (stain - 0.5) * 0.10
    ao_w = 0.88 + (patch - 0.5) * 0.14
    materials_meta["MI_PlasterWeathered"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 2.8,
        "textures": save_pbr_set(tex_dir, "PlasterWeathered", bc_w_u8, h_weath, 2.4, ao_w, rough_w, 0.0),
    }

    # 3. PlasterDampBase (Lower wall skirt: gray stone/brick base + capillary damp + moss gradient)
    stone_m, blk_v, bev = make_ashlar_pattern(res, courses=10, blocks_per_course=6, joint_px=5.0, rng=rng)
    # Row 0 = top (cleanish plaster), Row res-1 = bottom (damp brick/stone plinth)
    damp_grad = np.clip((yy - 0.25) / 0.65 + (patch - 0.5) * 0.28, 0.0, 1.0)
    plinth_mask = np.clip((yy - 0.52) * 12.0 + (f_low - 0.5) * 1.5, 0.0, 1.0)
    brick_col = 92.0 + (blk_v - 0.5) * 26.0 + (f_hi - 0.5) * 14.0
    brick_rgb = np.stack([brick_col + 3.0, brick_col + 2.0, brick_col - 2.0], axis=-1) * (0.55 + 0.45 * stone_m[..., None])
    moss_mask = np.clip((damp_grad - 0.55) * 2.2 * np.clip(stain - 0.42, 0.0, 1.0), 0.0, 1.0)
    upper_rgb = bc_w * (1.0 - 0.34 * damp_grad[..., None])
    mixed = upper_rgb * (1.0 - plinth_mask[..., None]) + brick_rgb * plinth_mask[..., None]
    moss_rgb = np.array([66.0, 82.0, 52.0], dtype=np.float32)
    mixed = mixed * (1.0 - 0.55 * moss_mask[..., None]) + moss_rgb * (0.55 * moss_mask[..., None])
    h_base = h_weath * (1.0 - plinth_mask) + (bev * 0.7 + f_hi * 0.3) * plinth_mask
    rough_base = 0.84 - 0.20 * np.clip(damp_grad - 0.6, 0.0, 0.4)
    ao_base = 0.90 * (1.0 - plinth_mask) + (0.55 + 0.42 * stone_m) * plinth_mask
    materials_meta["MI_PlasterDampBase"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 2.0,
        "textures": save_pbr_set(
            tex_dir, "PlasterDampBase", np.clip(mixed, 38, 212).astype(np.uint8), h_base, 3.0, ao_base, rough_base, 0.0
        ),
    }

    # 4. GraniteBridge (Suzhou weathered warm yellow-gray granite with rock micro-grain, rain streaks & moss)
    speck_fine = rng.random((res, res), dtype=np.float32)
    speck_med = make_fbm(res, 64, 3, rng)
    g_macro = make_fbm(res, 6, 5, rng, 0.58)
    xx_norm = np.linspace(0.0, 1.0, res, dtype=np.float32)[None, :]
    chisel = 0.5 + 0.5 * np.sin(2.0 * math.pi * (xx_norm * 112.0 + (g_macro - 0.5) * 3.0))
    # Vertical rain-wash weathering streaks
    v_streak = make_tileable_noise(res, 28, rng)
    v_streak = np.asarray(
        Image.fromarray((v_streak * 255).astype(np.uint8)).resize((res, res // 10)).resize((res, res)),
        dtype=np.float32,
    ) / 255.0
    gran_lum = (
        128.0
        + (g_macro - 0.5) * 34.0
        + (speck_med - 0.5) * 26.0
        + (speck_fine - 0.5) * 28.0
        - (v_streak - 0.5) * 22.0
        - chisel * 6.5
    )
    gran_rgb = np.stack([gran_lum + 12.0, gran_lum + 3.0, gran_lum - 13.0], axis=-1)
    lichen = np.clip(make_fbm(res, 9, 4, rng) - 0.52, 0.0, 0.48) * 1.9
    gran_rgb = gran_rgb * (1.0 - 0.42 * lichen[..., None]) + np.array([68.0, 76.0, 56.0]) * (0.42 * lichen[..., None])
    h_gran = 0.5 + (g_macro - 0.5) * 0.30 + (speck_med - 0.5) * 0.36 + (speck_fine - 0.5) * 0.14 + chisel * 0.20
    rough_gran = 0.78 + (g_macro - 0.5) * 0.12
    ao_gran = 0.84 + (speck_med - 0.5) * 0.14 - chisel * 0.06
    materials_meta["MI_GraniteBridge"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 1.2,
        "textures": save_pbr_set(
            tex_dir, "GraniteBridge", np.clip(gran_rgb, 44, 196).astype(np.uint8), h_gran, 3.2, ao_gran, rough_gran, 0.0
        ),
    }

    # 5. QuayStoneDry (Coursed weathered river embankment ashlar blocks with crisp rock micro-grain)
    q_mask, q_blk, q_bev = make_ashlar_pattern(res, courses=6, blocks_per_course=4, joint_px=9.0, rng=rng, irregularity=0.16)
    q_noise = make_fbm(res, 18, 4, rng)
    q_micro = rng.random((res, res), dtype=np.float32)
    q_lum = 118.0 + (q_blk - 0.5) * 36.0 + (q_noise - 0.5) * 26.0 + (q_micro - 0.5) * 18.0 - (v_streak - 0.5) * 16.0
    q_warm = (make_fbm(res, 5, 3, rng) - 0.5) * 20.0
    stone_rgb = np.stack([q_lum + 12.0 + q_warm, q_lum + 3.0 + q_warm * 0.4, q_lum - 11.0], axis=-1)
    mortar_rgb = np.stack([58.0 + q_noise * 18.0, 56.0 + q_noise * 16.0, 50.0 + q_noise * 14.0], axis=-1)
    q_bc = mortar_rgb * (1.0 - q_mask[..., None]) + stone_rgb * q_mask[..., None]
    q_moss = np.clip((1.0 - q_bev) * np.clip(make_fbm(res, 10, 3, rng) - 0.42, 0.0, 1.0) * 2.0, 0.0, 1.0)
    q_bc = q_bc * (1.0 - 0.55 * q_moss[..., None]) + np.array([58.0, 78.0, 44.0]) * (0.55 * q_moss[..., None])
    h_quay = q_bev * 0.68 + q_noise * 0.22 + q_micro * 0.10
    ao_quay = 0.38 + 0.60 * q_bev
    rough_quay = 0.82 + (1.0 - q_mask) * 0.10 + (q_blk - 0.5) * 0.08
    materials_meta["MI_QuayStoneDry"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 1.6,
        "textures": save_pbr_set(
            tex_dir, "QuayStoneDry", np.clip(q_bc, 28, 192).astype(np.uint8), h_quay, 4.4, ao_quay, rough_quay, 0.0
        ),
    }

    # 6. QuayStoneWet (Dark waterline stone with algae sheen & low roughness for canal reflections)
    wet_algae = np.clip(make_fbm(res, 8, 4, rng) - 0.35, 0.0, 0.65) * 1.3
    q_wet_bc = q_bc * 0.52
    q_wet_bc = q_wet_bc * (1.0 - 0.48 * wet_algae[..., None]) + np.array([42.0, 62.0, 38.0]) * (0.48 * wet_algae[..., None])
    rough_wet = 0.26 + 0.18 * (1.0 - q_mask) + 0.10 * q_noise
    materials_meta["MI_QuayStoneWet"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 1.6,
        "textures": save_pbr_set(
            tex_dir, "QuayStoneWet", np.clip(q_wet_bc, 18, 135).astype(np.uint8), h_quay, 4.0, ao_quay, rough_wet, 0.0
        ),
    }

    # 7. StreetFlagstone (Pingjiang Road running-bond weathered granite slabs + side cobble trim)
    s_mask, s_blk, s_bev = make_ashlar_pattern(res, courses=8, blocks_per_course=4, joint_px=6.5, rng=rng, irregularity=0.07)
    s_hue_j = make_ashlar_pattern(res, courses=8, blocks_per_course=4, joint_px=6.5, rng=rng, irregularity=0.07)[1]
    cob_mask, cob_blk, cob_bev = make_ashlar_pattern(res, courses=24, blocks_per_course=18, joint_px=5.0, rng=rng, irregularity=0.28)
    uu = np.linspace(0.0, 1.0, res, dtype=np.float32)[None, :]
    edge_band = np.clip((0.17 - uu) * 28.0, 0.0, 1.0) + np.clip((uu - 0.83) * 28.0, 0.0, 1.0)
    edge_band = np.clip(edge_band, 0.0, 1.0)

    slab_lum = 132.0 + (s_blk - 0.5) * 28.0 + (f_low - 0.5) * 20.0 + (f_hi - 0.5) * 14.0 + (q_micro - 0.5) * 14.0
    slab_warm = (s_hue_j - 0.5) * 14.0
    slab_rgb = np.stack([slab_lum + 5.0 + slab_warm, slab_lum + 3.0 + slab_warm * 0.4, slab_lum - 2.0 - slab_warm * 0.5], axis=-1)
    slab_joint = np.stack([66.0 + f_hi * 16.0, 70.0 + f_hi * 16.0, 62.0 + f_hi * 14.0], axis=-1)
    center_rgb = slab_joint * (1.0 - s_mask[..., None]) + slab_rgb * s_mask[..., None]

    cob_lum = 112.0 + (cob_blk - 0.5) * 38.0 + (f_hi - 0.5) * 14.0 + (q_micro - 0.5) * 12.0
    cob_rgb = np.stack([cob_lum + 6.0, cob_lum + 3.0, cob_lum - 4.0], axis=-1) * (0.45 + 0.55 * cob_mask[..., None])

    street_bc = center_rgb * (1.0 - edge_band[..., None]) + cob_rgb * edge_band[..., None]
    h_street = (s_bev * 0.70 + f_hi * 0.20 + q_micro * 0.10) * (1.0 - edge_band) + (cob_bev * 0.75 + f_hi * 0.25) * edge_band
    ao_street = (0.50 + 0.48 * s_bev) * (1.0 - edge_band) + (0.44 + 0.54 * cob_bev) * edge_band
    rough_street = (0.56 + 0.28 * (1.0 - s_mask) + (s_blk - 0.5) * 0.08) * (1.0 - edge_band) + (
        0.74 + 0.16 * (1.0 - cob_mask)
    ) * edge_band
    materials_meta["MI_StreetFlagstone"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 3.6,
        "textures": save_pbr_set(
            tex_dir,
            "StreetFlagstone",
            np.clip(street_bc, 36, 186).astype(np.uint8),
            h_street,
            3.4,
            ao_street,
            rough_street,
            0.0,
        ),
    }

    # 8. AlleyBrick (Weathered Suzhou granite/blue-brick paving with natural damp & stone grain)
    a_mask, a_blk, a_bev = make_ashlar_pattern(res, courses=16, blocks_per_course=8, joint_px=5.0, rng=rng, irregularity=0.08)
    a_lum = 104.0 + (a_blk - 0.5) * 24.0 + (f_low - 0.5) * 18.0 + (f_hi - 0.5) * 12.0 + (q_micro - 0.5) * 12.0
    a_rgb = np.stack([a_lum + 1.0, a_lum + 2.0, a_lum + 2.0], axis=-1)
    a_joint = np.stack([58.0 + f_hi * 12.0, 62.0 + f_hi * 12.0, 56.0 + f_hi * 12.0], axis=-1)
    alley_bc = a_joint * (1.0 - a_mask[..., None]) + a_rgb * a_mask[..., None]
    h_alley = a_bev * 0.78 + f_hi * 0.22
    ao_alley = 0.52 + 0.46 * a_bev
    rough_alley = 0.70 + 0.20 * (1.0 - a_mask)
    materials_meta["MI_AlleyBrick"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 1.8,
        "textures": save_pbr_set(
            tex_dir, "AlleyBrick", np.clip(alley_bc, 36, 155).astype(np.uint8), h_alley, 2.8, ao_alley, rough_alley, 0.0
        ),
    }

    # 9. DarkClayTiles (Jiangnan curved grey-black roof tiles `小青瓦`)
    cols = 16
    rows = 20
    u_tile = (uu * cols) % 1.0
    v_tile = (yy * rows) % 1.0
    col_id = (np.floor(uu * cols).astype(np.int32)) % cols
    row_id = (np.floor(yy * rows).astype(np.int32)) % rows
    tile_jit = rng.random((rows, cols), dtype=np.float32)[row_id, col_id]
    # Sinusoidal pan-and-cover profile + overlapping step
    flute = 0.5 + 0.5 * np.cos(2.0 * math.pi * u_tile)
    overlap = 0.25 + 0.75 * v_tile
    h_tile = flute * 0.72 + overlap * 0.22 + f_hi * 0.06
    t_lum = 56.0 + flute * 22.0 + (tile_jit - 0.5) * 14.0 + (f_low - 0.5) * 12.0
    t_dust = np.clip(make_fbm(res, 7, 4, rng) - 0.52, 0.0, 0.48) * 1.4
    t_rgb = np.stack([t_lum, t_lum + 2.0, t_lum + 5.0], axis=-1)
    t_rgb = t_rgb * (1.0 - 0.35 * t_dust[..., None]) + np.array([96.0, 96.0, 78.0]) * (0.35 * t_dust[..., None])
    ao_tile = 0.44 + 0.52 * flute * (0.65 + 0.35 * v_tile)
    rough_tile = 0.66 + (1.0 - flute) * 0.18 + t_dust * 0.10
    materials_meta["MI_DarkClayTiles"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 1.6,
        "textures": save_pbr_set(
            tex_dir, "DarkClayTiles", np.clip(t_rgb, 24, 138).astype(np.uint8), h_tile, 4.5, ao_tile, rough_tile, 0.0
        ),
    }

    # 10. AgedWoodDark (Traditional weathered dark walnut planks & columns)
    grain_x = make_tileable_noise(res, 64, rng)
    grain = np.asarray(
        Image.fromarray((grain_x * 255).astype(np.uint8)).resize((res, res // 16)).resize((res, res)),
        dtype=np.float32,
    ) / 255.0
    planks = 8
    in_plank = (uu * planks) % 1.0
    plank_id = (np.floor(uu * planks).astype(np.int32)) % planks
    plank_j = rng.random(planks, dtype=np.float32)[plank_id]
    seam = np.clip(np.minimum(in_plank, 1.0 - in_plank) * planks * 18.0, 0.0, 1.0)
    w_lum = 68.0 + (grain - 0.5) * 26.0 + (plank_j - 0.5) * 16.0 + (f_low - 0.5) * 14.0
    # Lower sun-bleach / dust near bottom of planks
    bleach = np.clip((yy - 0.72) * 1.4, 0.0, 0.35) * 28.0
    w_rgb = np.stack([w_lum + 16.0 + bleach, w_lum + 2.0 + bleach * 0.85, w_lum - 12.0 + bleach * 0.7], axis=-1) * (
        0.45 + 0.55 * seam[..., None]
    )
    h_wood = seam * 0.65 + grain * 0.35
    ao_wood = 0.52 + 0.46 * seam
    rough_wood = 0.64 + (1.0 - grain) * 0.14
    materials_meta["MI_AgedWoodDark"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 1.4,
        "textures": save_pbr_set(
            tex_dir, "AgedWoodDark", np.clip(w_rgb, 20, 155).astype(np.uint8), h_wood, 2.6, ao_wood, rough_wood, 0.0
        ),
    }

    # 11. WarmTimber (Warm chestnut/amber wooden lattice windows & shopframes)
    wt_lum = 104.0 + (grain - 0.5) * 32.0 + (f_low - 0.5) * 16.0
    wt_rgb = np.stack([wt_lum + 28.0, wt_lum + 2.0, wt_lum - 26.0], axis=-1)
    h_wt = grain * 0.7 + f_hi * 0.3
    rough_wt = 0.52 + (1.0 - grain) * 0.14
    ao_wt = 0.86 + grain * 0.12
    materials_meta["MI_WarmTimber"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 1.0,
        "textures": save_pbr_set(
            tex_dir, "WarmTimber", np.clip(wt_rgb, 36, 188).astype(np.uint8), h_wt, 1.8, ao_wt, rough_wt, 0.0
        ),
    }

    # 12. ShopSignAtlas (2 cols x 4 rows = 8 authentic Suzhou Pingjiang Road plaques & stone tablets)
    sign_img = Image.new("RGB", (1024, 1024), (60, 45, 34))
    draw = ImageDraw.Draw(sign_img)
    font_big = load_cjk_font(76)
    font_med = load_cjk_font(54)
    font_sub = load_cjk_font(26)

    # 8 tiles: col in {0, 1} (width 512), row in {0..3} (height 256)
    sign_specs = [
        # (col, row, bg_rgb, border_rgb, fg_rgb, main_text, sub_text)
        (0, 0, (148, 145, 136), (96, 94, 88), (44, 46, 44), "建 新 巷", "JIANXIN ALLEY"),
        (1, 0, (58, 38, 26), (138, 104, 56), (226, 194, 124), "平江茶室", "PINGJIANG TEA & PINGTAN"),
        (0, 1, (214, 168, 38), (36, 34, 32), (32, 30, 28), "苑桥别馆", "平江客栈 · PINGJIANG LODGE"),
        (1, 1, (38, 56, 86), (168, 156, 132), (232, 226, 212), "荷言旗袍", "苏绣丝绸 · SUZHOU SILK"),
        (0, 2, (46, 36, 30), (116, 84, 52), (218, 206, 182), "姑苏书坊", "猫空概念书店 · BOOKS & CAFE"),
        (1, 2, (72, 54, 36), (146, 118, 76), (222, 214, 186), "听 雨 轩", "洞庭碧螺春 · BILUOCHUN TEA"),
        (0, 3, (186, 178, 162), (76, 62, 48), (64, 42, 32), "江南糕团", "桂花糖粥 · SUZHOU PASTRY"),
        (1, 3, (142, 128, 104), (88, 78, 62), (124, 38, 32), "思 婆 桥", "SIPO BRIDGE · 宋代古桥遗址"),
    ]
    for sc, sr, bg, brd, fg, title, subtitle in sign_specs:
        x0, y0 = sc * 512, sr * 256
        x1, y1 = x0 + 512, y0 + 256
        draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=bg)
        draw.rectangle([x0 + 10, y0 + 10, x1 - 11, y1 - 11], outline=brd, width=10)
        draw.rectangle([x0 + 24, y0 + 24, x1 - 25, y1 - 25], outline=brd, width=3)
        f_use = font_big if len(title) <= 4 else font_med
        bbox = draw.textbbox((0, 0), title, font=f_use)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((x0 + (512 - tw) // 2, y0 + 56), title, fill=fg, font=f_use)
        sb = draw.textbbox((0, 0), subtitle, font=font_sub)
        sw = sb[2] - sb[0]
        draw.text((x0 + (512 - sw) // 2, y0 + 172), subtitle, fill=fg, font=font_sub)

    sign_arr = np.asarray(sign_img, dtype=np.float32)
    # Add subtle wood/stone grain overlay so signs never look flat CGI
    sign_grain = (make_fbm(1024, 24, 4, rng) - 0.5) * 18.0
    sign_arr = np.clip(sign_arr + sign_grain[..., None], 16, 238).astype(np.uint8)
    h_sign = np.mean(sign_arr.astype(np.float32), axis=-1) / 255.0
    materials_meta["MI_ShopSignAtlas"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 1.0,
        "textures": save_pbr_set(
            tex_dir, "ShopSignAtlas", sign_arr, h_sign, 1.8, np.full((1024, 1024), 0.92, np.float32), np.full((1024, 1024), 0.48, np.float32), 0.05
        ),
    }

    # 13. LanternRed (Traditional ribbed vermilion silk lantern with ink calligraphy)
    lres = 512
    l_img = Image.new("RGB", (lres, lres), (192, 38, 32))
    ldraw = ImageDraw.Draw(l_img)
    for rib in range(12):
        rx = int(rib * lres / 12)
        ldraw.line([(rx, 0), (rx, lres)], fill=(145, 24, 20), width=3)
    # Top and bottom dark-gold trim bands
    ldraw.rectangle([0, 0, lres, 44], fill=(42, 30, 22))
    ldraw.rectangle([0, lres - 44, lres, lres], fill=(42, 30, 22))
    ldraw.rectangle([0, 40, lres, 52], fill=(184, 142, 54))
    ldraw.rectangle([0, lres - 52, lres, lres - 40], fill=(184, 142, 54))
    lfont = load_cjk_font(72)
    for cx, ch in [(128, "平"), (384, "江")]:
        ldraw.text((cx - 36, 150), ch, fill=(28, 20, 18), font=lfont)
    for cx, ch in [(128, "茶"), (384, "韵")]:
        ldraw.text((cx - 36, 260), ch, fill=(28, 20, 18), font=lfont)
    l_arr = np.asarray(l_img, dtype=np.uint8)
    lu = np.linspace(0.0, 1.0, lres, dtype=np.float32)[None, :]
    lh = 0.5 + 0.5 * np.abs(np.sin(math.pi * lu * 12.0)) * np.ones((lres, 1), dtype=np.float32)
    materials_meta["MI_LanternRed"] = {
        "shading": "subsurface_or_emissive_warm",
        "uv_scale_hint_m": 0.5,
        "textures": save_pbr_set(
            tex_dir, "LanternRed", l_arr, lh, 2.0, np.full((lres, lres), 0.94, np.float32), np.full((lres, lres), 0.52, np.float32), 0.0
        ),
    }

    # 14. TerracottaPot & 15. GlazedCeramic (Flower pots matching gs_60631504.jpg & gs_144986638.jpg)
    p_noise = make_fbm(512, 10, 4, rng)
    tc_rgb = np.stack([148.0 + (p_noise - 0.5) * 28.0, 84.0 + (p_noise - 0.5) * 20.0, 54.0 + (p_noise - 0.5) * 16.0], axis=-1)
    materials_meta["MI_TerracottaPot"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 0.6,
        "textures": save_pbr_set(
            tex_dir,
            "TerracottaPot",
            np.clip(tc_rgb, 40, 195).astype(np.uint8),
            p_noise,
            1.6,
            np.full((512, 512), 0.90, np.float32),
            0.72 + (p_noise - 0.5) * 0.12,
            0.0,
        ),
    }
    gl_rgb = np.stack([38.0 + p_noise * 24.0, 76.0 + p_noise * 34.0, 122.0 + p_noise * 38.0], axis=-1)
    materials_meta["MI_GlazedCeramic"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 0.6,
        "textures": save_pbr_set(
            tex_dir,
            "GlazedCeramic",
            np.clip(gl_rgb, 20, 185).astype(np.uint8),
            p_noise * 0.4,
            0.8,
            np.full((512, 512), 0.95, np.float32),
            np.full((512, 512), 0.20, np.float32),
            0.0,
        ),
    }

    # 16. ShopInteriorWarm (Authentic warm Jiangnan teahouse/shop interior: lime wall, ink-wash scroll & wood lattice, zero primary-color blocks!)
    int_img = Image.new("RGB", (512, 512), (126, 108, 86))
    idraw = ImageDraw.Draw(int_img)
    # Dark wood wainscoting & beams
    idraw.rectangle([0, 340, 512, 512], fill=(62, 44, 30))
    for px in range(0, 512, 64):
        idraw.rectangle([px, 0, px + 10, 512], fill=(58, 40, 26))
    idraw.rectangle([0, 0, 512, 32], fill=(52, 36, 24))
    idraw.rectangle([0, 172, 512, 182], fill=(68, 48, 32))
    # Traditional Chinese ink-wash scroll (`山水立轴`) in center panel + calligraphy couplets flanking it
    idraw.rectangle([176, 46, 336, 306], fill=(208, 198, 174), outline=(74, 54, 36), width=6)
    idraw.polygon([(186, 250), (228, 190), (268, 228), (308, 172), (326, 250)], fill=(116, 118, 110))
    idraw.polygon([(186, 286), (244, 232), (294, 258), (326, 286)], fill=(86, 88, 82))
    for cx0 in (92, 384):
        idraw.rectangle([cx0, 58, cx0 + 36, 288], fill=(186, 146, 92), outline=(68, 48, 32), width=3)
    # Wooden shelf with celadon & stoneware tea jars (muted authentic earth/celadon tones!)
    idraw.rectangle([20, 324, 492, 340], fill=(48, 32, 20))
    for jx, jc in [(68, (118, 134, 118)), (134, (96, 68, 48)), (256, (142, 136, 122)), (372, (108, 124, 112)), (432, (88, 62, 44))]:
        idraw.ellipse([jx - 16, 284, jx + 16, 326], fill=jc)
    int_img = int_img.filter(ImageFilter.GaussianBlur(radius=1.5))
    iy, ix = np.meshgrid(np.linspace(-1, 1, 512), np.linspace(-1, 1, 512), indexing="ij")
    glow = np.exp(-(ix * ix * 0.9 + (iy + 0.25) ** 2 * 1.4)).astype(np.float32)
    int_arr = np.asarray(int_img, dtype=np.float32)
    int_arr = int_arr * (0.62 + 0.55 * glow[..., None]) + np.array([58.0, 38.0, 16.0]) * glow[..., None]
    int_u8 = np.clip(int_arr, 20, 224).astype(np.uint8)
    materials_meta["MI_ShopInteriorWarm"] = {
        "shading": "interior_warm",
        "uv_scale_hint_m": 2.4,
        "textures": save_pbr_set(
            tex_dir,
            "ShopInteriorWarm",
            int_u8,
            np.full((512, 512), 0.5, np.float32),
            0.5,
            np.full((512, 512), 0.92, np.float32),
            np.full((512, 512), 0.70, np.float32),
            0.0,
        ),
    }

    # 17. AwningFabric (Off-white / cream woven canvas shopfront awning matching gs_60613554.jpg)
    aw_n = make_fbm(512, 32, 3, rng)
    aw_rgb = np.stack([204.0 + (aw_n - 0.5) * 16.0, 196.0 + (aw_n - 0.5) * 16.0, 178.0 + (aw_n - 0.5) * 16.0], axis=-1)
    materials_meta["MI_AwningFabric"] = {
        "shading": "subsurface_cloth",
        "uv_scale_hint_m": 1.0,
        "textures": save_pbr_set(
            tex_dir,
            "AwningFabric",
            np.clip(aw_rgb, 140, 224).astype(np.uint8),
            aw_n,
            1.4,
            np.full((512, 512), 0.94, np.float32),
            np.full((512, 512), 0.86, np.float32),
            0.0,
        ),
    }

    # 18. TreeBark (Fissured camphor & willow bark with subtle moss)
    bark_x = make_fbm(res, 24, 5, rng)
    bark_y = np.asarray(
        Image.fromarray((bark_x * 255).astype(np.uint8)).resize((res, res // 6)).resize((res, res)),
        dtype=np.float32,
    ) / 255.0
    fissure = np.clip(np.abs(np.sin(bark_y * math.pi * 10.0 + bark_x * 3.0)), 0.0, 1.0)
    b_lum = 76.0 + fissure * 38.0 + (f_hi - 0.5) * 14.0
    b_rgb = np.stack([b_lum + 6.0, b_lum + 2.0, b_lum - 5.0], axis=-1)
    b_moss = np.clip((1.0 - fissure) * np.clip(f_low - 0.48, 0.0, 1.0) * 2.2, 0.0, 1.0)
    b_rgb = b_rgb * (1.0 - 0.45 * b_moss[..., None]) + np.array([62.0, 82.0, 46.0]) * (0.45 * b_moss[..., None])
    materials_meta["MI_TreeBark"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 0.9,
        "textures": save_pbr_set(
            tex_dir,
            "TreeBark",
            np.clip(b_rgb, 24, 152).astype(np.uint8),
            fissure * 0.8 + f_hi * 0.2,
            4.2,
            0.45 + 0.52 * fissure,
            0.84 + (1.0 - fissure) * 0.10,
            0.0,
        ),
    }

    # 19. FoliageCamphor (Alpha-masked botanical twig + 26 distinct camphor leaves for dappled shadows!)
    fres = 512
    f_rgba = Image.new("RGBA", (fres, fres), (68, 98, 44, 0))
    f_h_img = Image.new("L", (fres, fres), 128)
    fd = ImageDraw.Draw(f_rgba)
    fhd = ImageDraw.Draw(f_h_img)

    # Central woody twig & side petioles (bottom center (256, 504) branching upward)
    twigs = [
        [(256, 506), (254, 340), (248, 170), (244, 58)],
        [(254, 390), (168, 312), (96, 246)],
        [(254, 360), (344, 286), (418, 218)],
        [(250, 248), (154, 168), (88, 108)],
        [(250, 224), (346, 148), (416, 92)],
    ]
    for pts in twigs:
        fd.line(pts, fill=(84, 66, 44, 255), width=6)
        fhd.line(pts, fill=190, width=6)

    # Draw crisp pointed ovate camphor leaves with sunlit/shaded natural green variations
    leaf_rng = np.random.default_rng(10801)
    leaf_anchors = [
        (244, 54, -85), (212, 92, -135), (278, 88, -42),
        (154, 168, -145), (112, 132, -162), (186, 134, -110), (96, 108, -155),
        (346, 148, -35), (388, 118, -18), (316, 118, -68), (412, 90, -25),
        (168, 312, -148), (124, 276, -165), (202, 272, -115), (96, 246, -152),
        (344, 286, -32), (386, 252, -16), (308, 250, -64), (418, 218, -24),
        (220, 206, -128), (284, 198, -52), (216, 336, -132), (294, 332, -48),
        (146, 356, -165), (366, 344, -15), (232, 424, -138), (282, 418, -42),
        (174, 220, -142), (334, 212, -38), (248, 146, -92),
    ]
    for lx, ly, ang_deg in leaf_anchors:
        ang = math.radians(ang_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        L = float(leaf_rng.uniform(54.0, 74.0))
        W = float(leaf_rng.uniform(22.0, 31.0))
        poly = []
        steps = 16
        for si in range(steps):
            t = si / steps
            theta = 2.0 * math.pi * t
            # Pointed ovate leaf contour in local coords (0..L along x)
            u_l = 0.5 * (1.0 - math.cos(theta))
            v_l = math.sin(theta) * (1.0 - 0.32 * u_l)
            px = lx + u_l * L * ca - v_l * W * sa
            py = ly + u_l * L * sa + v_l * W * ca
            poly.append((px, py))
        g_var = int(leaf_rng.integers(-16, 22))
        r_col = max(38, min(118, 72 + int(g_var * 0.9)))
        g_col = max(68, min(158, 114 + g_var))
        b_col = max(26, min(84, 46 + int(g_var * 0.4)))
        fd.polygon(poly, fill=(r_col, g_col, b_col, 255))
        fhd.polygon(poly, fill=int(155 + g_var), outline=115)
        # Midrib vein
        tip_x, tip_y = lx + L * 0.88 * ca, ly + L * 0.88 * sa
        fd.line([(lx, ly), (tip_x, tip_y)], fill=(min(165, r_col + 26), min(185, g_col + 24), min(110, b_col + 14), 255), width=2)

    fc_arr = np.asarray(f_rgba, dtype=np.uint8)
    # Bleed RGB into transparent pixels so mipmaps never get dark fringes!
    rgb_only = Image.fromarray(fc_arr[..., :3], mode="RGB")
    blurred = np.asarray(rgb_only.filter(ImageFilter.GaussianBlur(radius=6)), dtype=np.uint8)
    alpha_m = fc_arr[..., 3:4] > 20
    fc_bled = np.concatenate([np.where(alpha_m, fc_arr[..., :3], blurred), fc_arr[..., 3:4]], axis=-1)
    fh_arr = np.asarray(f_h_img, dtype=np.float32) / 255.0
    materials_meta["MI_FoliageCamphor"] = {
        "shading": "masked_foliage_twosided",
        "uv_scale_hint_m": 0.65,
        "textures": save_pbr_set(
            tex_dir,
            "FoliageCamphor",
            fc_bled,
            fh_arr,
            1.8,
            np.full((fres, fres), 0.88, np.float32),
            np.full((fres, fres), 0.46, np.float32),
            0.0,
        ),
    }

    # 20. FoliageWillow (Pendulous weeping willow strands matching gs_31690099.jpg & gs_72168817.jpg)
    w_rgba = Image.new("RGBA", (fres, fres), (88, 124, 48, 0))
    w_h_img = Image.new("L", (fres, fres), 128)
    wd = ImageDraw.Draw(w_rgba)
    whd = ImageDraw.Draw(w_h_img)
    strand_xs = [68, 146, 224, 302, 382, 448]
    for sx in strand_xs:
        pts = []
        sway = float(leaf_rng.uniform(-18.0, 18.0))
        for sy in range(8, 496, 24):
            t = sy / 496.0
            px = sx + math.sin(t * math.pi * 1.6) * sway
            pts.append((px, sy))
        wd.line(pts, fill=(106, 118, 56, 255), width=3)
        whd.line(pts, fill=175, width=3)
        for sy in range(28, 476, 26):
            t = sy / 496.0
            px = sx + math.sin(t * math.pi * 1.6) * sway
            for side in (-1, 1):
                ang = math.radians(90.0 + side * float(leaf_rng.uniform(20.0, 36.0)))
                ca, sa = math.cos(ang), math.sin(ang)
                L = float(leaf_rng.uniform(44.0, 62.0))
                W = float(leaf_rng.uniform(6.5, 9.5))
                poly = []
                for si in range(12):
                    th = 2.0 * math.pi * (si / 12)
                    u_l = 0.5 * (1.0 - math.cos(th))
                    v_l = math.sin(th) * (1.0 - 0.25 * u_l)
                    poly.append((px + u_l * L * ca - v_l * W * sa, sy + u_l * L * sa + v_l * W * ca))
                gv = int(leaf_rng.integers(-14, 20))
                wd.polygon(poly, fill=(94 + gv, 134 + gv, 48 + gv // 2, 255))
                whd.polygon(poly, fill=165 + gv)

    wc_arr = np.asarray(w_rgba, dtype=np.uint8)
    w_blur = np.asarray(Image.fromarray(wc_arr[..., :3]).filter(ImageFilter.GaussianBlur(radius=6)), dtype=np.uint8)
    w_bled = np.concatenate([np.where(wc_arr[..., 3:4] > 20, wc_arr[..., :3], w_blur), wc_arr[..., 3:4]], axis=-1)
    wh_arr = np.asarray(w_h_img, dtype=np.float32) / 255.0
    materials_meta["MI_FoliageWillow"] = {
        "shading": "masked_foliage_twosided",
        "uv_scale_hint_m": 1.1,
        "textures": save_pbr_set(
            tex_dir,
            "FoliageWillow",
            w_bled,
            wh_arr,
            1.6,
            np.full((fres, fres), 0.90, np.float32),
            np.full((fres, fres), 0.48, np.float32),
            0.0,
        ),
    }

    # 21. CanalWater (Gentle multi-directional canal ripple normal + deep Jiangnan jade-olive tint)
    wres = 512
    wu = np.linspace(0.0, 1.0, wres, dtype=np.float32)[None, :]
    wv = np.linspace(0.0, 1.0, wres, dtype=np.float32)[:, None]
    ripple = (
        0.35 * np.sin(2.0 * math.pi * (wu * 6.0 + wv * 14.0))
        + 0.25 * np.sin(2.0 * math.pi * (-wu * 9.0 + wv * 19.0))
        + 0.40 * (make_fbm(wres, 12, 4, rng) - 0.5)
    )
    ripple = (ripple - ripple.min()) / (ripple.max() - ripple.min() + 1e-6)
    water_bc = np.zeros((wres, wres, 3), dtype=np.uint8)
    water_bc[..., 0] = 36
    water_bc[..., 1] = 54
    water_bc[..., 2] = 44
    materials_meta["MI_CanalWater"] = {
        "shading": "canal_water_reflective",
        "uv_scale_hint_m": 3.5,
        "textures": save_pbr_set(
            tex_dir,
            "CanalWater",
            water_bc,
            ripple,
            0.85,
            np.full((wres, wres), 1.0, np.float32),
            np.full((wres, wres), 0.04, np.float32),
            0.0,
        ),
    }

    # 22. WindowGlass (Tinted semi-reflective dark glass pane over recessed 3D warm interior)
    g_bc = np.full((128, 128, 4), (34, 42, 44, 115), dtype=np.uint8)
    materials_meta["MI_WindowGlass"] = {
        "shading": "translucent_glass",
        "opacity": 0.36,
        "ior": 1.52,
        "uv_scale_hint_m": 1.0,
        "textures": save_pbr_set(
            tex_dir,
            "WindowGlass",
            g_bc,
            np.full((128, 128), 0.5, np.float32),
            0.1,
            np.full((128, 128), 1.0, np.float32),
            np.full((128, 128), 0.06, np.float32),
            0.0,
        ),
    }

    # 23. DarkIron (Street lamp posts, sign brackets, manhole iron trim)
    ir_n = make_fbm(256, 16, 3, rng)
    ir_bc = np.clip(38.0 + (ir_n - 0.5) * 14.0, 22, 62).astype(np.uint8)
    ir_rgb = np.stack([ir_bc, ir_bc, ir_bc + 2], axis=-1)
    materials_meta["MI_DarkIron"] = {
        "shading": "opaque",
        "uv_scale_hint_m": 0.5,
        "textures": save_pbr_set(
            tex_dir,
            "DarkIron",
            ir_rgb,
            ir_n,
            1.2,
            np.full((256, 256), 0.90, np.float32),
            0.42 + (ir_n - 0.5) * 0.14,
            0.85,
        ),
    }

    manifest = {
        "schema": "citygen.bl.materials.v1",
        "seed": 108,
        "normal_convention_exported": "OpenGL (+X right, +Y up, +Z out); set flip_green_channel=True in UE",
        "orm_channel_packing": {"R": "AmbientOcclusion", "G": "Roughness", "B": "Metallic", "sRGB": False},
        "materials": materials_meta,
    }
    out_json = repo_root / "outputs" / "parallel" / "bl" / "export" / "materials.json"
    out_json.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[generate_textures] Generated {len(materials_meta)} PBR material sets in {tex_dir}")
    return manifest


if __name__ == "__main__":
    generate_all_textures(Path(__file__).resolve().parents[2])
