"""Procedural PBR textures, tangent-space normal maps, alpha-masked foliage, and crisp Chinese signage PNGs for Beijing Yizhuang."""

from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from autosim2.citygen.schema import CityIRScene, MaterialSpec, TextureAssetSpec


@dataclass
class MaskedMaterialSpec(MaterialSpec):
    """Dual-look alpha-masked foliage material (`masked=True` serialized into `scene.json` for `M_CityGen_Leaves`)."""

    masked: bool = True
from autosim2.citygen.texture_gen import (
    generate_curtain_wall_texture,
    generate_normal_from_height,
    load_cjk_font,
)


def _generate_brick_red_panel_textures(
    albedo_path: Path,
    normal_path: Path,
    base_rgb: tuple[int, int, int] = (156, 52, 36),
    seam_rgb: tuple[int, int, int] = (86, 28, 20),
    cols: int = 4,
    rows: int = 8,
    size: tuple[int, int] = (512, 512),
    seed: int = 42,
) -> tuple[Path, Path]:
    """Generate architectural terracotta/brick-red metal rainscreen cladding albedo + recessed-seam normal map."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)
    height = np.ones((h, w), dtype=np.float32) * 0.85

    cw = max(1, w // cols)
    ch = max(1, h // rows)
    for r in range(rows):
        for c in range(cols):
            y0, y1 = r * ch, min(h, (r + 1) * ch)
            x0, x1 = c * cw, min(w, (c + 1) * cw)
            delta = rng.uniform(-6.5, 6.5)
            warm = rng.uniform(-2.5, 2.5)
            arr[y0:y1, x0:x1, 0] += delta + warm
            arr[y0:y1, x0:x1, 1] += delta * 0.6
            arr[y0:y1, x0:x1, 2] += delta * 0.5
            pgrad = np.linspace(4.0, -3.5, y1 - y0, dtype=np.float32)[:, None, None]
            arr[y0:y1, x0:x1] += pgrad
            height[y0:y1, x0:x1] += rng.uniform(-0.03, 0.03)

    fine = rng.normal(0.0, 2.2, size=(h, w, 1))
    brush_v = rng.normal(0.0, 2.0, size=(1, w, 1))
    arr += fine + brush_v
    height += ((fine[:, :, 0] + brush_v[:, :, 0]) / 255.0) * 0.45

    seam = np.array(seam_rgb, dtype=np.float32)
    for r in range(rows):
        y = r * ch
        arr[y : min(h, y + 3), :] = seam
        height[y : min(h, y + 3)] = 0.15
        if y + 3 < h:
            arr[y + 3 : min(h, y + 5), :] += 7.0
    for c in range(cols):
        x = c * cw
        arr[:, x : min(w, x + 3)] = seam
        height[:, x : min(w, x + 3)] = 0.15

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=2.6)
    return albedo_path, normal_path


def _generate_station_louver_red_textures(
    albedo_path: Path,
    normal_path: Path,
    far_mode: bool = False,
    size: tuple[int, int] = (512, 512),
    seed: int = 47,
) -> tuple[Path, Path]:
    """Generate terracotta-red fluorocarbon-coated aluminum vertical louver metal (`bj_92237740` / `bj_125656430`).
    `far_mode=False`: individual 3D louver blade coating with vertical brushing & subtle extrusion bevels.
    `far_mode=True`: vertical-grille striped louver array with deep charcoal shadow reveals for LOD/recessed zones.
    """
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    height = np.ones((h, w), dtype=np.float32) * 0.78

    if not far_mode:
        base = np.array([154.0, 50.0, 33.0], dtype=np.float32)
        arr[:, :] = base
        # Vertical metallic extrusion brushing & subtle micro-fluting
        x_norm = np.linspace(0.0, 8.0 * np.pi, w, endpoint=False, dtype=np.float32)
        flute = (np.sin(x_norm) * 4.2)[None, :, None]
        v_streak = rng.normal(0.0, 2.8, size=(1, w, 1))
        grain = rng.normal(0.0, 1.8, size=(h, w, 1))
        v_grad = np.linspace(3.5, -3.5, h, dtype=np.float32)[:, None, None]
        arr += flute + v_streak + grain + v_grad
        height += (np.sin(x_norm)[None, :] * 0.08) + (v_streak[:, :, 0] / 255.0) * 0.35
        # Subtle horizontal tie-bracket joint lines every 1/4 height
        for r in range(0, h, h // 4):
            arr[r : min(h, r + 2), :] *= 0.66
            height[r : min(h, r + 3), :] = 0.25
        strength = 2.2
    else:
        # Smooth band-limited raised-cosine vertical louver wave matching the rich dark-crimson depth
        # of the near 3D louvers (`ST(u) < -48.5m`) with ZERO grazing-angle moire!
        n_fins = 16
        x_phase = np.linspace(0.0, n_fins * 2.0 * np.pi, w, endpoint=False, dtype=np.float32)
        raw_cos = 0.5 + 0.5 * np.cos(x_phase)
        wave = (raw_cos ** 1.15)[None, :, None]
        crest_rgb = np.array([154.0, 44.0, 28.0], dtype=np.float32)
        valley_rgb = np.array([56.0, 16.0, 12.0], dtype=np.float32)
        arr[:, :] = valley_rgb * (1.0 - wave) + crest_rgb * wave
        for i in range(n_fins):
            x0 = int(round(i * w / n_fins))
            x1 = int(round((i + 1) * w / n_fins))
            arr[:, x0:x1] += rng.uniform(-2.8, 2.8)
        v_grad = np.linspace(3.0, -3.0, h, dtype=np.float32)[:, None, None]
        arr += v_grad + rng.normal(0.0, 1.1, size=(h, w, 1))
        height[:, :] = 0.22 + 0.72 * (raw_cos ** 1.10)[None, :]
        # Subtle horizontal tie-rail shadow reveals
        for r in range(0, h, h // 4):
            arr[r : min(h, r + 3), :] *= 0.76
            height[r : min(h, r + 3), :] *= 0.68
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        Image.fromarray(arr, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.55)).save(albedo_path, format="PNG")
        generate_normal_from_height(height, normal_path, strength=3.5)
        return albedo_path, normal_path

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=strength)
    return albedo_path, normal_path


def _generate_station_body_grey_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (512, 512),
    seed: int = 53,
) -> tuple[Path, Path]:
    """Generate warm-charcoal aluminum cladding & recessed shadow backing behind station louvers."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array([62.0, 65.0, 69.0], dtype=np.float32)
    height = np.ones((h, w), dtype=np.float32) * 0.75

    cols, rows = 4, 4
    cw, ch = w // cols, h // rows
    for r in range(rows):
        for c in range(cols):
            y0, y1 = r * ch, (r + 1) * ch
            x0, x1 = c * cw, (c + 1) * cw
            arr[y0:y1, x0:x1] += rng.uniform(-4.5, 4.5)
            height[y0:y1, x0:x1] += rng.uniform(-0.02, 0.02)
    for r in range(rows):
        y = r * ch
        arr[y : y + 3, :] = np.array([34.0, 36.0, 39.0])
        height[y : y + 3, :] = 0.20
    for c in range(cols):
        x = c * cw
        arr[:, x : x + 3] = np.array([34.0, 36.0, 39.0])
        height[:, x : x + 3] = 0.20

    arr += rng.normal(0.0, 2.0, size=(h, w, 1))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=2.0)
    return albedo_path, normal_path


def _generate_transom_frosted_glass_texture(
    output_path: Path,
    size: tuple[int, int] = (512, 256),
    seed: int = 59,
) -> Path:
    """Generate sage/grey-green translucent frosted upper entrance transom glass (`bj_125656430.jpg`)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)

    top = np.array([154.0, 174.0, 170.0], dtype=np.float32)
    bot = np.array([116.0, 136.0, 133.0], dtype=np.float32)
    t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    arr[:, :] = top * (1.0 - t) + bot * t

    # Diagonal sunlit sky-and-tower reflection band across frosted glass (`bj_125656430.jpg`!)
    yy, xx = np.meshgrid(np.linspace(0, 1, h, dtype=np.float32), np.linspace(0, 1, w, dtype=np.float32), indexing="ij")
    diag = xx * 1.15 + yy * 0.75
    sky_wedge = np.clip((diag - 0.82) * 5.5, 0.0, 1.0)
    # Subtle reflected vertical curtain-wall ripple inside the bright diagonal sky reflection zone
    tower_ripple = (0.5 + 0.5 * np.sin(xx * 26.0 * np.pi)) * 14.0 * sky_wedge
    arr += (sky_wedge[:, :, None] * np.array([32.0, 36.0, 34.0], dtype=np.float32)) + tower_ripple[:, :, None]

    # 4 frosted panes per repeat with dark fluorocarbon mullion seams
    cols = 4
    cw = w // cols
    mullion = np.array([46.0, 50.0, 54.0], dtype=np.float32)
    for c in range(cols):
        x0, x1 = c * cw, min(w, (c + 1) * cw)
        arr[:, x0:x1] += rng.uniform(-5.0, 5.0)
        arr[:, x0 : min(w, x0 + 4)] = mullion
    arr[:4, :] = mullion
    arr[-4:, :] = mullion
    arr += rng.normal(0.0, 2.2, size=(h, w, 1))

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.45)).save(output_path, format="PNG")
    return output_path


def _generate_tempered_glass_wave_normal(
    normal_path: Path,
    size: tuple[int, int] = (256, 256),
) -> Path:
    """Generate subtle tempered architectural curtain-wall glass edge-pillow & roller-wave normal map.
    Zero painted bright spots — purely physical +/-1.5 deg micro-curvature of heat-tempered float glass panes!"""
    normal_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = size
    yy, xx = np.meshgrid(
        np.linspace(-1.0, 1.0, h, dtype=np.float32),
        np.linspace(-1.0, 1.0, w, dtype=np.float32),
        indexing="ij",
    )
    # Gentle edge pillowing near aluminum glazing gasket clamping edges + faint vertical roller-hearth wave
    pillow = (1.0 - xx * xx) * (1.0 - yy * yy)
    roller = 0.16 * np.sin(yy * 3.0 * np.pi) + 0.10 * np.sin(xx * 2.0 * np.pi)
    height = 0.5 + 0.32 * pillow + 0.06 * roller
    generate_normal_from_height(height, normal_path, strength=0.085)
    return normal_path


def _generate_frosted_diffuser_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (256, 256),
    seed: int = 61,
) -> tuple[Path, Path]:
    """Generate uniform fine acid-etched sage-white frosted glass interlayer texture (NO painted reflection or gradient!)."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array([196.0, 207.0, 205.0], dtype=np.float32)
    grain = rng.normal(0.0, 2.2, size=(h, w, 1))
    arr += grain
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.6)).save(albedo_path, format="PNG")
    height = 0.5 + (grain[:, :, 0] / 255.0) * 0.35
    generate_normal_from_height(height, normal_path, strength=0.45)
    return albedo_path, normal_path


def _generate_viaduct_parapet_cream_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (512, 512),
    seed: int = 67,
) -> tuple[Path, Path]:
    """Generate precast warm-cream/light-buff 3-groove acoustic viaduct parapet concrete (`bj_92237740`)."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    base = np.array([202.0, 194.0, 178.0], dtype=np.float32)
    arr[:, :] = base

    v_grad = np.linspace(1.03, 0.92, h, dtype=np.float32)[:, None, None]
    arr *= v_grad
    streak = rng.normal(0.0, 3.2, size=(1, w, 1))
    grain = rng.normal(0.0, 3.4, size=(h, w, 1))
    arr += streak + grain
    height = np.ones((h, w), dtype=np.float32) * 0.86 + (grain[:, :, 0] / 255.0) * 0.8

    # 3 crisp recessed horizontal acoustic grooves across upper-middle zone (plus tileable repeat)
    groove_dark = np.array([128.0, 121.0, 109.0], dtype=np.float32)
    groove_hi = np.array([220.0, 213.0, 198.0], dtype=np.float32)
    for band_base in (0, h // 2):
        for g_frac in (0.24, 0.42, 0.60):
            gy = band_base + int(round((h // 2) * g_frac))
            g_end = min(h, gy + 6)
            arr[gy:g_end, :] = arr[gy:g_end, :] * 0.35 + groove_dark * 0.65
            height[gy:g_end, :] = 0.16
            if g_end + 3 <= h:
                arr[g_end : g_end + 3, :] = arr[g_end : g_end + 3, :] * 0.55 + groove_hi * 0.45
                height[g_end : g_end + 3, :] = 0.94

    # Vertical precast panel expansion joints
    for c in range(0, w, w // 2):
        arr[:, c : min(w, c + 3)] = arr[:, c : min(w, c + 3)] * 0.50 + groove_dark * 0.50
        height[:, c : min(w, c + 3)] = 0.24

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=3.0)
    return albedo_path, normal_path


def _generate_concrete_textures(
    albedo_path: Path,
    normal_path: Path,
    base_rgb: tuple[int, int, int] = (186, 185, 179),
    seam_rgb: tuple[int, int, int] = (136, 135, 129),
    size: tuple[int, int] = (512, 512),
    seed: int = 101,
) -> tuple[Path, Path]:
    """Generate light architectural concrete albedo + formwork-joint & aggregate normal map."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)

    grad = np.linspace(0.93, 1.03, h, dtype=np.float32)[:, None, None]
    arr *= grad
    streak = rng.normal(0.0, 4.2, size=(1, w, 1))
    grain = rng.normal(0.0, 4.5, size=(h, w, 1))
    arr += streak + grain

    height = np.ones((h, w), dtype=np.float32) * 0.80 + (grain[:, :, 0] / 255.0) * 1.4

    seam = np.array(seam_rgb, dtype=np.float32)
    for r in range(0, h, h // 4):
        arr[r : min(h, r + 2), :] = arr[r : min(h, r + 2), :] * 0.50 + seam * 0.50
        arr[min(h, r + 2) : min(h, r + 9), :] -= 3.5
        height[r : min(h, r + 3), :] = 0.25
    for c in range(0, w, w // 4):
        arr[:, c : min(w, c + 2)] = arr[:, c : min(w, c + 2)] * 0.58 + seam * 0.42
        height[:, c : min(w, c + 3)] = 0.30

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.4)).save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=1.8)
    return albedo_path, normal_path


def _generate_asphalt_textures(
    albedo_path: Path,
    normal_path: Path,
    base_rgb: tuple[int, int, int] = (58, 60, 64),
    size: tuple[int, int] = (512, 512),
    seed: int = 202,
) -> tuple[Path, Path]:
    """Generate clean urban asphalt albedo + fine aggregate normal map."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)
    luma_noise = rng.normal(0.0, 6.2, size=(h, w, 1))
    arr += luma_noise + rng.normal(0.0, 0.9, size=(h, w, 3))
    x = np.linspace(0.0, 2.0 * np.pi, w, dtype=np.float32)
    track = (np.sin(x * 2.0) * 4.5)[None, :, None]
    arr += track
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")

    height = np.clip(0.5 + luma_noise[:, :, 0] / 45.0, 0.0, 1.0)
    generate_normal_from_height(height, normal_path, strength=1.2)
    return albedo_path, normal_path


def _generate_granite_paver_textures(
    albedo_path: Path,
    normal_path: Path,
    base_rgb: tuple[int, int, int] = (184, 181, 174),
    joint_rgb: tuple[int, int, int] = (128, 126, 121),
    cols: int = 6,
    rows: int = 6,
    staggered: bool = False,
    size: tuple[int, int] = (512, 512),
    seed: int = 303,
) -> tuple[Path, Path]:
    """Generate tactile Beijing granite plaza slabs or staggered sidewalk pavers + recessed mortar joint normal map."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)
    height = np.ones((h, w), dtype=np.float32) * 0.85

    cw = max(1, w // cols)
    ch = max(1, h // rows)
    joint = np.array(joint_rgb, dtype=np.float32)

    for r in range(rows):
        y0, y1 = r * ch, min(h, (r + 1) * ch)
        x_shift = (cw // 2) if (staggered and r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = max(0, c * cw + x_shift)
            x1 = min(w, (c + 1) * cw + x_shift)
            if x1 <= x0:
                continue
            delta = rng.uniform(-7.0, 7.0)
            arr[y0:y1, x0:x1] += delta
            height[y0:y1, x0:x1] += rng.uniform(-0.02, 0.02)
            if x0 > 0:
                arr[y0:y1, x0 : min(w, x0 + 2)] = joint
                height[y0:y1, x0 : min(w, x0 + 3)] = 0.22
        arr[y0 : min(h, y0 + 2), :] = joint
        height[y0 : min(h, y0 + 3), :] = 0.22

    grain = rng.normal(0.0, 3.8, size=(h, w, 1))
    arr += grain
    height += (grain[:, :, 0] / 255.0) * 0.9
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=2.2)
    return albedo_path, normal_path


def _generate_herringbone_brick_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (512, 512),
    seed: int = 317,
) -> tuple[Path, Path]:
    """Generate seamlessly tileable 2:1 grey interlocking herringbone sidewalk brick (`bj_125656430.jpg` foreground).
    Exact Z_M x Z_M domino partition (`M=16`): `(c+r)%4 in {0,1}` forms horizontal 2x1 bricks; `{2,3}` forms vertical 1x2 bricks.
    """
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    m = 16  # divisible by 4 -> 100% seamless periodic herringbone
    cell = w // m
    base = np.array([154.0, 151.0, 146.0], dtype=np.float32)
    joint = np.array([94.0, 92.0, 89.0], dtype=np.float32)

    arr = np.zeros((h, w, 3), dtype=np.float32)
    height = np.ones((h, w), dtype=np.float32) * 0.86

    # Pre-assign deterministic per-brick tint & height for each anchor cell (s == 0 or s == 2)
    brick_delta: dict[tuple[int, int], np.ndarray] = {}
    brick_h: dict[tuple[int, int], float] = {}
    for r in range(m):
        for c in range(m):
            s = (c + r) % 4
            if s in (0, 2):
                d_luma = rng.uniform(-10.0, 10.0)
                d_warm = rng.uniform(-2.8, 2.8)
                brick_delta[(c, r)] = np.array([d_luma + d_warm, d_luma, d_luma - d_warm * 0.6], dtype=np.float32)
                brick_h[(c, r)] = float(0.84 + rng.uniform(-0.04, 0.04))

    jw = 2  # mortar joint half-thickness in pixels
    for r in range(m):
        for c in range(m):
            s = (c + r) % 4
            y0, y1 = r * cell, (r + 1) * cell
            x0, x1 = c * cell, (c + 1) * cell
            if s == 0:
                anchor = (c, r)
                left_edge, right_edge, top_edge, bot_edge = True, False, True, True
            elif s == 1:
                anchor = ((c - 1) % m, r)
                left_edge, right_edge, top_edge, bot_edge = False, True, True, True
            elif s == 2:
                anchor = (c, r)
                left_edge, right_edge, top_edge, bot_edge = True, True, True, False
            else:
                anchor = (c, (r - 1) % m)
                left_edge, right_edge, top_edge, bot_edge = True, True, False, True

            col = base + brick_delta[anchor]
            bh = brick_h[anchor]
            arr[y0:y1, x0:x1] = col
            height[y0:y1, x0:x1] = bh

            # Chamfer bevel + mortar joints ONLY on true outer brick boundaries (never across internal domino midpoint!)
            if left_edge:
                arr[y0:y1, x0 : x0 + jw] = joint
                arr[y0:y1, x0 + jw : x0 + jw + 2] += 5.0
                height[y0:y1, x0 : x0 + jw] = 0.16
                height[y0:y1, x0 + jw : x0 + jw + 2] = bh * 0.72
            if right_edge:
                arr[y0:y1, x1 - jw : x1] = joint
                arr[y0:y1, x1 - jw - 2 : x1 - jw] -= 5.0
                height[y0:y1, x1 - jw : x1] = 0.16
                height[y0:y1, x1 - jw - 2 : x1 - jw] = bh * 0.72
            if top_edge:
                arr[y0 : y0 + jw, x0:x1] = joint
                arr[y0 + jw : y0 + jw + 2, x0:x1] += 5.0
                height[y0 : y0 + jw, x0:x1] = 0.16
                height[y0 + jw : y0 + jw + 2, x0:x1] = bh * 0.72
            if bot_edge:
                arr[y1 - jw : y1, x0:x1] = joint
                arr[y1 - jw - 2 : y1 - jw, x0:x1] -= 5.0
                height[y1 - jw : y1, x0:x1] = 0.16
                height[y1 - jw - 2 : y1 - jw, x0:x1] = bh * 0.72

    grain = rng.normal(0.0, 4.0, size=(h, w, 1))
    arr += grain
    height += (grain[:, :, 0] / 255.0) * 0.75
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=2.8)
    return albedo_path, normal_path


def _generate_tactile_paving_yellow_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (512, 512),
    seed: int = 331,
) -> tuple[Path, Path]:
    """Generate authentic Beijing ochre-yellow `盲道` corduroy/blister tactile paving + crisp relief normal map."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    base = np.array([198.0, 160.0, 68.0], dtype=np.float32)
    ridge_hi = np.array([218.0, 180.0, 84.0], dtype=np.float32)
    joint = np.array([124.0, 102.0, 52.0], dtype=np.float32)

    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = base
    height = np.ones((h, w), dtype=np.float32) * 0.48

    tiles = 4
    tw = w // tiles
    for tr in range(tiles):
        for tc in range(tiles):
            y0, y1 = tr * tw, (tr + 1) * tw
            x0, x1 = tc * tw, (tc + 1) * tw
            delta = rng.uniform(-7.0, 7.0)
            arr[y0:y1, x0:x1] += delta
            # 4 raised directional corduroy bars per 30cm tactile tile
            pad_y = int(tw * 0.12)
            for b in range(4):
                cx = x0 + int(tw * (0.18 + b * 0.213))
                bw = max(5, int(tw * 0.055))
                arr[y0 + pad_y : y1 - pad_y, cx - bw : cx + bw] = ridge_hi + delta
                arr[y0 + pad_y : y1 - pad_y, cx + bw : cx + bw + 3] -= 16.0
                height[y0 + pad_y : y1 - pad_y, cx - bw : cx + bw] = 0.94
                height[y0 + pad_y + 2 : y1 - pad_y - 2, cx - bw + 2 : cx + bw - 2] = 1.0
            # Tile mortar joints
            arr[y0 : y0 + 3, x0:x1] = joint
            arr[y0:y1, x0 : x0 + 3] = joint
            height[y0 : y0 + 3, x0:x1] = 0.14
            height[y0:y1, x0 : x0 + 3] = 0.14

    grain = rng.normal(0.0, 4.2, size=(h, w, 1))
    arr += grain
    height += (grain[:, :, 0] / 255.0) * 0.55
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=3.2)
    return albedo_path, normal_path


def _generate_masked_leaf_texture(
    albedo_path: Path,
    base_rgb: tuple[int, int, int] = (66, 112, 46),
    dark_rgb: tuple[int, int, int] = (38, 70, 28),
    light_rgb: tuple[int, int, int] = (112, 158, 66),
    size: tuple[int, int] = (512, 512),
    seed: int = 419,
) -> Path:
    """Generate RGBA alpha-masked compound broadleaf branchlet spray (`alpha=255` on leaves/twigs, `alpha=0` in sky gaps)
    with full RGB edge-padding so UE mipmaps NEVER exhibit black or white fringe halos."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size

    # Fill RGB background with matching natural mid-leaf green BEFORE painting so transparent pixels never bleed black/white!
    rgb_img = Image.new("RGB", (w, h), base_rgb)
    alpha_img = Image.new("L", (w, h), 0)

    d_rgb = ImageDraw.Draw(rgb_img)
    d_alpha = ImageDraw.Draw(alpha_img)

    twig_col = (74, 64, 42)
    # Main woody branchlets radiating across the spray (inset from outer boundary so quad cards have natural ragged edges)
    stems = [
        ((w * 0.50, h * 0.94), (w * 0.48, h * 0.14), 6),
        ((w * 0.49, h * 0.78), (w * 0.16, h * 0.44), 5),
        ((w * 0.50, h * 0.72), (w * 0.84, h * 0.40), 5),
        ((w * 0.49, h * 0.52), (w * 0.18, h * 0.20), 4),
        ((w * 0.49, h * 0.48), (w * 0.82, h * 0.18), 4),
        ((w * 0.32, h * 0.62), (w * 0.14, h * 0.72), 3),
        ((w * 0.68, h * 0.58), (w * 0.86, h * 0.68), 3),
    ]
    for p0, p1, width_px in stems:
        d_rgb.line([p0, p1], fill=twig_col, width=width_px)
        d_alpha.line([p0, p1], fill=255, width=width_px)

    def _draw_ovate_leaflet(cx: float, cy: float, length: float, wid: float, angle_rad: float, col: tuple[int, int, int]) -> None:
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)
        # 8-point pointed ovate broadleaf polygon
        local_pts = [
            (-0.50 * length, 0.0),
            (-0.32 * length, 0.36 * wid),
            (-0.04 * length, 0.50 * wid),
            (0.26 * length, 0.34 * wid),
            (0.52 * length, 0.0),
            (0.26 * length, -0.34 * wid),
            (-0.04 * length, -0.50 * wid),
            (-0.32 * length, -0.36 * wid),
        ]
        poly = [(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in local_pts]
        d_rgb.polygon(poly, fill=col)
        d_alpha.polygon(poly, fill=255)
        # Crisp midrib vein highlight
        p_base = (cx - 0.44 * length * ca, cy - 0.44 * length * sa)
        p_tip = (cx + 0.42 * length * ca, cy + 0.42 * length * sa)
        vein_col = tuple(min(255, int(c * 1.16 + 10)) for c in col)
        d_rgb.line([p_base, p_tip], fill=vein_col, width=2)

    # Layer 1: Shaded inner compound leaflets
    # Layer 2: Mid-tone & sunlit outer compound leaflets leaving natural dappled sky gaps (~50% lush fill)
    for layer in range(2):
        n_leaves = 132 if layer == 0 else 154
        for _ in range(n_leaves):
            r_rad = math.sqrt(rng.uniform(0.01, 1.0)) * 0.44
            theta = rng.uniform(0.0, 2.0 * math.pi)
            cx = w * (0.50 + r_rad * math.cos(theta))
            cy = h * (0.50 + r_rad * 1.03 * math.sin(theta))
            l_len = rng.uniform(36.0, 58.0)
            l_wid = l_len * rng.uniform(0.48, 0.64)
            ang = theta + rng.uniform(-0.65, 0.65)
            t = rng.uniform(0.0, 1.0)
            if layer == 0 or t < 0.30:
                src_c = dark_rgb
            elif t < 0.72:
                src_c = base_rgb
            else:
                src_c = light_rgb
            col = tuple(int(np.clip(c + rng.integers(-11, 12), 0, 255)) for c in src_c)
            _draw_ovate_leaflet(cx, cy, l_len, l_wid, ang, col)

    # Edge-pad RGB outward into transparent regions (8px morphological dilation) for zero mipmap fringing
    rgb_arr = np.array(rgb_img, dtype=np.float32)
    alpha_arr = np.array(alpha_img, dtype=np.uint8)
    rgb_arr += rng.normal(0.0, 2.4, size=(h, w, 3))
    padded = rgb_arr.copy()
    mask = alpha_arr > 127
    cur_mask = mask.copy()
    for _ in range(8):
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            shifted_m = np.roll(np.roll(cur_mask, dy, axis=0), dx, axis=1)
            shifted_c = np.roll(np.roll(padded, dy, axis=0), dx, axis=1)
            fill_zone = (~cur_mask) & shifted_m
            padded[fill_zone] = shifted_c[fill_zone]
            cur_mask = cur_mask | fill_zone

    # Crisp binary alpha mask (0 or 255) for razor-clean UE BLEND_MASKED cutouts
    clean_alpha = np.where(alpha_arr >= 120, 255, 0).astype(np.uint8)
    rgba = np.dstack([np.clip(padded, 0, 255).astype(np.uint8), clean_alpha])
    Image.fromarray(rgba, mode="RGBA").save(albedo_path, format="PNG")
    return albedo_path


def _generate_foliage_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int] = (64, 108, 48),
    dark_rgb: tuple[int, int, int] = (34, 62, 26),
    light_rgb: tuple[int, int, int] = (104, 148, 66),
    size: tuple[int, int] = (512, 512),
    seed: int = 404,
) -> Path:
    """Generate dappled organic Beijing scholar-tree / hedge leaf-cluster texture."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    img = Image.new("RGB", size, base_rgb)
    draw = ImageDraw.Draw(img)
    w, h = size

    for _ in range(950):
        cx = int(rng.integers(0, w))
        cy = int(rng.integers(0, h))
        rx = int(rng.integers(8, 24))
        ry = int(rng.integers(6, 18))
        t = rng.uniform(0.0, 1.0)
        if t < 0.35:
            col = tuple(int(np.clip(c + rng.integers(-10, 10), 0, 255)) for c in dark_rgb)
        elif t < 0.78:
            col = tuple(int(np.clip(c + rng.integers(-12, 12), 0, 255)) for c in base_rgb)
        else:
            col = tuple(int(np.clip(c + rng.integers(-10, 14), 0, 255)) for c in light_rgb)
        for dx in (-w, 0, w):
            for dy in (-h, 0, h):
                if -rx <= cx + dx <= w + rx and -ry <= cy + dy <= h + ry:
                    draw.ellipse([cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry], fill=col)

    img = img.filter(ImageFilter.GaussianBlur(radius=0.8))
    img.save(output_path, format="PNG")
    return output_path


def _generate_bark_texture(output_path: Path, size: tuple[int, int] = (256, 256), seed: int = 505) -> Path:
    """Generate vertical ridged tree bark texture."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array([78, 64, 52], dtype=np.float32)
    ridges = rng.normal(0.0, 14.0, size=(1, w, 1))
    arr += ridges + rng.normal(0.0, 5.0, size=(h, w, 1))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.6)).save(output_path, format="PNG")
    return output_path


def _generate_office_window_strip_texture(
    output_path: Path,
    size: tuple[int, int] = (512, 256),
    seed: int = 606,
) -> Path:
    """Generate reflective Beijing E-Town office window band texture with subtle sky gradient & mullions."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    top = np.array([82, 118, 152], dtype=np.float32)
    bot = np.array([34, 52, 72], dtype=np.float32)
    t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    arr[:, :] = top * (1.0 - t) + bot * t

    cols = 8
    cw = w // cols
    for c in range(cols):
        x0, x1 = c * cw, min(w, (c + 1) * cw)
        arr[:, x0:x1] += rng.uniform(-10.0, 12.0)
        arr[:, x0 : min(w, x0 + 4)] = np.array([148, 156, 166], dtype=np.float32)
    arr[h // 2 - 2 : h // 2 + 2, :] = np.array([138, 146, 156], dtype=np.float32)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_hans_curtain_wall_textures(
    albedo_path: Path,
    normal_path: Path,
    glass_top_rgb: tuple[int, int, int] = (104, 138, 164),
    glass_bot_rgb: tuple[int, int, int] = (62, 90, 114),
    spandrel_rgb: tuple[int, int, int] = (40, 58, 76),
    mullion_rgb: tuple[int, int, int] = (156, 168, 178),
    with_louvers: bool = False,
    size: tuple[int, int] = (1024, 1024),
    seed: int = 701,
) -> tuple[Path, Path]:
    """Generate 1024x1024 Han's Plaza (`大族广场`) cool grey-blue curtain-wall glass (`bj_92237740` / `bj_92237742`).
    Includes per-pane sky-reflectance variation, dark spandrels, thin silver mullions, occasional tilted hopper windows,
    or dense horizontal silver-grey sunshade louver lines (`with_louvers=True`) + tangent-space normal map."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    height = np.ones((h, w), dtype=np.float32) * 0.52

    cols = 8
    floors = 4
    cw = w // cols
    fh = h // floors
    spandrel_h = int(fh * 0.24)
    g_top = np.array(glass_top_rgb, dtype=np.float32)
    g_bot = np.array(glass_bot_rgb, dtype=np.float32)
    spandrel = np.array(spandrel_rgb, dtype=np.float32)
    mullion = np.array(mullion_rgb, dtype=np.float32)

    for f in range(floors):
        y0 = f * fh
        y_sp = y0 + spandrel_h
        y1 = (f + 1) * fh
        arr[y0:y_sp, :] = spandrel
        height[y0:y_sp, :] = 0.56

        pane_h = max(1, y1 - y_sp)
        t_v = np.linspace(0.0, 1.0, pane_h, dtype=np.float32)[:, None, None]
        pane_grad = g_top * (1.0 - t_v) + g_bot * t_v

        for c in range(cols):
            x0, x1 = c * cw, (c + 1) * cw
            # Per-pane sky reflectance & interior blind variation (avoids flat mirror block!)
            delta = rng.uniform(-11.0, 13.0)
            cool_shift = rng.uniform(-4.0, 5.0)
            pane = pane_grad + np.array([delta - cool_shift * 0.4, delta, delta + cool_shift], dtype=np.float32)
            # Subtle interior venetian blind / ceiling band behind upper 28% of some panes
            if rng.uniform(0.0, 1.0) < 0.34:
                b_end = int(pane_h * rng.uniform(0.22, 0.42))
                pane[:b_end] = pane[:b_end] * 0.80 + np.array([144.0, 154.0, 162.0]) * 0.20
            arr[y_sp:y1, x0:x1] = pane
            height[y_sp:y1, x0:x1] = 0.48 + rng.uniform(-0.015, 0.015)

            # Occasional tilted-out top-hung open hopper window detail (`bj_92237742.jpg` & `bj_130855485.jpg`!)
            if (not with_louvers) and rng.uniform(0.0, 1.0) < 0.14:
                hy0 = y_sp + int(pane_h * 0.46)
                hy1 = y1 - 8
                hx0, hx1 = x0 + 8, x1 - 8
                # Bright sky reflection on outward-tilted glass casement + dark bottom opening gap
                arr[hy0 : hy1 - 8, hx0:hx1] = g_top * 1.22 + 14.0
                arr[hy1 - 8 : hy1, hx0:hx1] = np.array([18.0, 24.0, 32.0])
                arr[hy0:hy1, hx0 : hx0 + 3] = np.array([26.0, 34.0, 44.0])
                arr[hy0:hy1, hx1 - 3 : hx1] = np.array([26.0, 34.0, 44.0])
                height[hy0 : hy1 - 8, hx0:hx1] = 0.78
                height[hy1 - 8 : hy1, hx0:hx1] = 0.18

        if with_louvers:
            # Dense horizontal silver-grey aluminum sunshade louver blades across each floor (`bj_92237740.jpg`!)
            n_blades = 7
            step = fh // n_blades
            blade_top = np.array([182.0, 193.0, 202.0], dtype=np.float32)
            blade_face = np.array([134.0, 146.0, 158.0], dtype=np.float32)
            blade_shadow = np.array([26.0, 38.0, 50.0], dtype=np.float32)
            for b in range(n_blades):
                by = y0 + b * step + 4
                if by + 11 < y1:
                    arr[by : by + 3, :] = blade_top
                    arr[by + 3 : by + 7, :] = blade_face
                    arr[by + 7 : by + 11, :] = arr[by + 7 : by + 11, :] * 0.42 + blade_shadow * 0.58
                    height[by : by + 7, :] = 0.94
                    height[by + 7 : by + 11, :] = 0.22

        # Crisp horizontal floor transom & spandrel cap mullions
        arr[y0 : y0 + 5, :] = mullion
        arr[y_sp - 3 : y_sp + 2, :] = mullion * 0.88
        height[y0 : y0 + 5, :] = 0.86
        height[y_sp - 3 : y_sp + 2, :] = 0.80

    # Thin crisp vertical mullions
    for c in range(cols):
        x = c * cw
        arr[:, x : x + 5] = mullion
        arr[:, x + 5 : x + 7] *= 0.74
        height[:, x : x + 5] = 0.88

    arr += rng.normal(0.0, 1.4, size=(h, w, 1))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=3.0 if with_louvers else 1.8)
    return albedo_path, normal_path


def _generate_mall_teal_podium_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (1024, 1024),
    seed: int = 719,
) -> tuple[Path, Path]:
    """Generate 1024x1024 Han's Plaza 4-story commercial podium blue-green curtain wall with crisp white spandrel beams (`bj_130855485`)."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    height = np.ones((h, w), dtype=np.float32) * 0.50

    cols = 10
    floors = 2  # 2 tall commercial floors per 10m vertical tile
    cw = w // cols
    fh = h // floors

    teal_top = np.array([86.0, 138.0, 146.0], dtype=np.float32)
    teal_mid = np.array([48.0, 96.0, 104.0], dtype=np.float32)
    teal_bot = np.array([28.0, 62.0, 68.0], dtype=np.float32)
    spandrel_dark = np.array([24.0, 52.0, 58.0], dtype=np.float32)
    beam_white = np.array([224.0, 229.0, 232.0], dtype=np.float32)
    mullion_silver = np.array([176.0, 188.0, 192.0], dtype=np.float32)

    for f in range(floors):
        y0 = f * fh
        beam_h = int(fh * 0.085)
        sp_h = int(fh * 0.20)
        y_beam1 = y0 + beam_h
        y_sp1 = y_beam1 + sp_h
        y1 = (f + 1) * fh

        # Crisp white projecting horizontal spandrel beam (`bj_130855485.jpg`!)
        arr[y0:y_beam1, :] = beam_white
        arr[y_beam1 - 4 : y_beam1, :] = beam_white * 0.76
        height[y0:y_beam1, :] = 0.96
        # Dark blue-green spandrel glass band behind/below white beam
        arr[y_beam1:y_sp1, :] = spandrel_dark
        height[y_beam1:y_sp1, :] = 0.54

        pane_h = max(1, y1 - y_sp1)
        t = np.linspace(0.0, 1.0, pane_h, dtype=np.float32)[:, None, None]
        grad = np.where(t < 0.5, teal_top * (1.0 - t * 2.0) + teal_mid * (t * 2.0), teal_mid * (2.0 - t * 2.0) + teal_bot * (t * 2.0 - 1.0))

        for c in range(cols):
            x0 = int(round(c * w / cols))
            x1 = int(round((c + 1) * w / cols))
            delta = rng.uniform(-8.0, 9.0)
            pane = grad + delta
            # Warm subtle interior mall lighting glow in lower third of some panes
            if rng.uniform(0.0, 1.0) < 0.30:
                pane[int(pane_h * 0.58) :] += np.array([14.0, 12.0, 6.0])
            arr[y_sp1:y1, x0:x1] = pane

        # Mid-height horizontal sub-transom
        ym = y_sp1 + pane_h // 2
        arr[ym - 2 : ym + 2, :] = mullion_silver * 0.85
        height[ym - 2 : ym + 2, :] = 0.74

    # Narrow vertical curtain-wall mullions
    for c in range(cols):
        x = int(round(c * w / cols))
        arr[:, x : min(w, x + 4)] = mullion_silver
        height[:, x : min(w, x + 4)] = 0.82

    arr += rng.normal(0.0, 1.4, size=(h, w, 1))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=2.4)
    return albedo_path, normal_path


def _generate_gr_darkglass_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (1024, 1024),
    seed: int = 733,
) -> tuple[Path, Path]:
    """Generate 1024x1024 GR Plaza (`国锐广场`) deep blue-charcoal curtain wall with silver-bronze sub-mullions (`bj_92237742` / `bj_95589802`)."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    height = np.ones((h, w), dtype=np.float32) * 0.50

    cols = 6
    floors = 4
    cw = w // cols
    fh = h // floors
    sp_h = int(fh * 0.25)

    g_top = np.array([62.0, 78.0, 96.0], dtype=np.float32)
    g_bot = np.array([34.0, 44.0, 56.0], dtype=np.float32)
    spandrel = np.array([24.0, 30.0, 38.0], dtype=np.float32)
    mullion = np.array([152.0, 156.0, 160.0], dtype=np.float32)

    for f in range(floors):
        y0 = f * fh
        ys = y0 + sp_h
        y1 = (f + 1) * fh
        arr[y0:ys, :] = spandrel
        pane_h = y1 - ys
        t = np.linspace(0.0, 1.0, pane_h, dtype=np.float32)[:, None, None]
        grad = g_top * (1.0 - t) + g_bot * t
        for c in range(cols):
            x0 = int(round(c * w / cols))
            x1 = int(round((c + 1) * w / cols))
            delta = rng.uniform(-7.0, 9.0)
            pane = grad + delta
            if rng.uniform(0.0, 1.0) < 0.28:
                pane[: int(pane_h * 0.35)] += np.array([18.0, 17.0, 15.0])
            arr[ys:y1, x0:x1] = pane
        arr[y0 : y0 + 5, :] = mullion
        arr[ys - 3 : ys + 2, :] = mullion * 0.72
        height[y0 : y0 + 5, :] = 0.88
        height[ys - 3 : ys + 2, :] = 0.76

    for c in range(cols):
        x = int(round(c * w / cols))
        w_m = 7 if c % 2 == 0 else 4
        arr[:, x : min(w, x + w_m)] = mullion
        height[:, x : min(w, x + w_m)] = 0.90

    arr += rng.normal(0.0, 1.4, size=(h, w, 1))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=2.0)
    return albedo_path, normal_path


def _generate_gr_white_frame_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (512, 512),
    seed: int = 739,
) -> tuple[Path, Path]:
    """Generate bright silver-white fluorocarbon aluminum cladding + architectural seam normal map (`GR Plaza`)."""
    return _generate_brick_red_panel_textures(
        albedo_path,
        normal_path,
        base_rgb=(236, 238, 242),
        seam_rgb=(156, 160, 166),
        cols=3,
        rows=6,
        size=size,
        seed=seed,
    )


def _generate_terracotta_brown_podium_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (512, 512),
    seed: int = 743,
) -> tuple[Path, Path]:
    """Generate warm terracotta-brown granite/ceramic rainscreen podium cladding (`bj_92237741` / `yizhuang_B_320326829434033`)."""
    return _generate_brick_red_panel_textures(
        albedo_path,
        normal_path,
        base_rgb=(126, 78, 60),
        seam_rgb=(68, 40, 30),
        cols=4,
        rows=8,
        size=size,
        seed=seed,
    )


def _generate_recessed_grid_grey_textures(
    albedo_path: Path,
    normal_path: Path,
    size: tuple[int, int] = (1024, 1024),
    seed: int = 751,
) -> tuple[Path, Path]:
    """Generate 1024x1024 deeply recessed grey structural window-grid office facade (`bj_92237741.jpg` hero building!)."""
    albedo_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size

    frame_rgb = np.array([152.0, 156.0, 161.0], dtype=np.float32)
    seam_rgb = np.array([104.0, 108.0, 113.0], dtype=np.float32)
    sash_rgb = np.array([176.0, 181.0, 186.0], dtype=np.float32)
    glass_top = np.array([72.0, 92.0, 110.0], dtype=np.float32)
    glass_bot = np.array([38.0, 50.0, 62.0], dtype=np.float32)
    shadow_rgb = np.array([26.0, 32.0, 38.0], dtype=np.float32)

    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = frame_rgb
    height = np.ones((h, w), dtype=np.float32) * 0.92

    cols = 4
    floors = 4
    cw = w // cols
    fh = h // floors

    # Panel joints on outer grey structural frame
    for f in range(floors):
        y = f * fh
        arr[y : y + 3, :] = seam_rgb
        height[y : y + 3, :] = 0.72
    for c in range(cols):
        x = c * cw
        arr[:, x : x + 3] = seam_rgb
        height[:, x : x + 3] = 0.72

    # Deeply recessed twin-casement office window inside each structural grid cell
    pad_x = int(cw * 0.14)
    pad_top = int(fh * 0.18)
    pad_bot = int(fh * 0.16)
    for f in range(floors):
        for c in range(cols):
            wx0 = c * cw + pad_x
            wx1 = (c + 1) * cw - pad_x
            wy0 = f * fh + pad_top
            wy1 = (f + 1) * fh - pad_bot
            wh = wy1 - wy0

            t = np.linspace(0.0, 1.0, wh, dtype=np.float32)[:, None, None]
            delta = rng.uniform(-9.0, 10.0)
            pane = glass_top * (1.0 - t) + glass_bot * t + delta
            if rng.uniform(0.0, 1.0) < 0.36:
                b_h = int(wh * rng.uniform(0.28, 0.55))
                pane[:b_h] = pane[:b_h] * 0.65 + np.array([154.0, 158.0, 162.0]) * 0.35
            arr[wy0:wy1, wx0:wx1] = pane
            height[wy0:wy1, wx0:wx1] = 0.22

            # Deep under-lintel top & left reveal shadow + bright bottom sill highlight
            arr[wy0 : wy0 + 9, wx0:wx1] = arr[wy0 : wy0 + 9, wx0:wx1] * 0.35 + shadow_rgb * 0.65
            arr[wy0:wy1, wx0 : wx0 + 7] = arr[wy0:wy1, wx0 : wx0 + 7] * 0.45 + shadow_rgb * 0.55
            arr[wy1 : wy1 + 5, wx0 - 2 : wx1 + 2] = sash_rgb + 14.0
            height[wy0 : wy0 + 8, wx0:wx1] = 0.45
            height[wy1 : wy1 + 5, wx0 - 2 : wx1 + 2] = 0.98

            # Inner silver-grey window mullions (central vertical divider + upper transom)
            mx = (wx0 + wx1) // 2
            ty = wy0 + int(wh * 0.30)
            arr[wy0:wy1, mx - 3 : mx + 3] = sash_rgb
            arr[ty - 2 : ty + 3, wx0:wx1] = sash_rgb
            height[wy0:wy1, mx - 3 : mx + 3] = 0.46
            height[ty - 2 : ty + 3, wx0:wx1] = 0.46

    grain = rng.normal(0.0, 2.4, size=(h, w, 1))
    arr += grain
    height += (grain[:, :, 0] / 255.0) * 0.35
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(albedo_path, format="PNG")
    generate_normal_from_height(height, normal_path, strength=3.4)
    return albedo_path, normal_path


def _draw_beijing_metro_logo(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, pink: tuple[int, int, int] = (216, 26, 116)) -> None:
    """Draw clean Beijing Subway circular 'G/D' emblem."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(246, 248, 252), width=max(3, r // 6))
    ir = int(r * 0.62)
    draw.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], outline=pink, width=max(2, r // 7))
    bw = max(2, r // 8)
    draw.rectangle([cx - bw, cy - int(r * 0.80), cx + bw, cy + int(r * 0.80)], fill=(246, 248, 252))


def _generate_entrance_lightbox_sign(output_path: Path) -> Path:
    """Generate photo-accurate hanging dark-blue Beijing Subway entrance sign (`bj_125656430.jpg`):
    `[Logo]  荣 京 东 街 站 / RONGJINGDONGJIE Station   [亦庄线]`."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1280, 256
    navy = (22, 48, 102)
    silver = (188, 194, 202)
    pink = (214, 28, 114)
    img = Image.new("RGB", (w, h), navy)
    draw = ImageDraw.Draw(img)

    # Metallic aluminum outer bezel frame
    draw.rectangle([0, 0, w - 1, h - 1], outline=silver, width=10)
    draw.rectangle([10, 10, w - 11, h - 11], outline=(14, 30, 68), width=3)

    _draw_beijing_metro_logo(draw, cx=126, cy=h // 2, r=58, pink=pink)

    f_zh = load_cjk_font(86, style="sans_bold")
    f_en = load_cjk_font(34, style="sans")
    title = "荣 京 东 街 站"
    subtitle = "RONGJINGDONGJIE Station"

    tb = draw.textbbox((0, 0), title, font=f_zh)
    tw = tb[2] - tb[0]
    center_x = 635
    draw.text((center_x - tw // 2 - tb[0], 34 - tb[1]), title, fill=(248, 250, 255), font=f_zh)

    sb = draw.textbbox((0, 0), subtitle, font=f_en)
    sw = sb[2] - sb[0]
    draw.text((center_x - sw // 2 - sb[0], 154 - sb[1]), subtitle, fill=(224, 232, 244), font=f_en)

    # Pink `亦庄线` line badge on the right (`bj_125656430.jpg`)
    bx0, by0, bx1, by1 = 1040, 82, 1218, 174
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=pink)
    f_badge = load_cjk_font(44, style="sans_bold")
    bb = draw.textbbox((0, 0), "亦庄线", font=f_badge)
    bw_t, bh_t = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((bx0 + (bx1 - bx0 - bw_t) // 2 - bb[0], by0 + (by1 - by0 - bh_t) // 2 - 6 - bb[1]), "亦庄线", fill=(252, 252, 255), font=f_badge)
    f_ben = load_cjk_font(16, style="sans")
    eb = draw.textbbox((0, 0), "Yizhuang Line", font=f_ben)
    draw.text((bx0 + (bx1 - bx0 - (eb[2] - eb[0])) // 2 - eb[0], by1 - 22 - eb[1]), "Yizhuang Line", fill=(250, 242, 248), font=f_ben)

    img.save(output_path, format="PNG")
    return output_path


def _generate_totem_a1_sign(output_path: Path, exit_code: str = "A1") -> Path:
    """Generate photo-accurate freestanding vertical `A1` Beijing Subway pillar guide totem (`bj_125656430.jpg`)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 512, 1024
    img = Image.new("RGB", (w, h), (244, 246, 249))
    draw = ImageDraw.Draw(img)

    navy = (20, 56, 124)
    pink = (216, 26, 116)

    # 1. Top dark-blue Beijing Subway header (`0..96`)
    draw.rectangle([0, 0, w, 96], fill=navy)
    _draw_beijing_metro_logo(draw, cx=62, cy=48, r=28, pink=pink)
    f_hdr = load_cjk_font(38, style="sans_bold")
    f_hdr_en = load_cjk_font(18, style="sans")
    draw.text((112, 14), "荣京东街站", fill=(248, 250, 255), font=f_hdr)
    draw.text((114, 62), "RONGJINGDONGJIE Station", fill=(220, 228, 242), font=f_hdr_en)

    # 2. Magenta-pink `亦庄线 Yizhuang Line` accent bar (`96..138`)
    draw.rectangle([0, 96, w, 138], fill=pink)
    f_line = load_cjk_font(24, style="sans_bold")
    lb = draw.textbbox((0, 0), "亦庄线   Yizhuang Line", font=f_line)
    draw.text(((w - (lb[2] - lb[0])) // 2 - lb[0], 103 - lb[1]), "亦庄线   Yizhuang Line", fill=(252, 252, 255), font=f_line)

    # 3. White hero exit-letter panel (`138..360`) with rounded dark-outlined `A1` box
    draw.rounded_rectangle([146, 168, 366, 330], radius=18, fill=(252, 253, 255), outline=(24, 36, 58), width=6)
    f_a = load_cjk_font(112, style="sans_bold")
    f_num = load_cjk_font(64, style="sans_bold")
    draw.text((186, 184), exit_code[0], fill=(18, 26, 42), font=f_a)
    if len(exit_code) > 1:
        draw.text((280, 232), exit_code[1:], fill=(18, 26, 42), font=f_num)

    # 4. Dark-blue timetable divider (`360..404`) + light grey timetable rows (`404..548`)
    draw.rectangle([0, 360, w, 404], fill=navy)
    f_sec = load_cjk_font(22, style="sans_bold")
    sb = draw.textbbox((0, 0), "首末车时间  First & Last Train", font=f_sec)
    draw.text(((w - (sb[2] - sb[0])) // 2 - sb[0], 369 - sb[1]), "首末车时间  First & Last Train", fill=(246, 248, 252), font=f_sec)

    draw.rectangle([16, 412, w - 16, 540], fill=(230, 234, 240), outline=(188, 194, 204), width=2)
    draw.line([(w // 2, 418), (w // 2, 534)], fill=(182, 188, 198), width=2)
    f_tt = load_cjk_font(20, style="sans_bold")
    f_tm = load_cjk_font(26, style="sans_bold")
    draw.text((42, 422), "开往 宋家庄", fill=(32, 44, 68), font=f_tt)
    draw.text((46, 456), "首 05:36", fill=(24, 32, 48), font=f_tm)
    draw.text((46, 494), "末 22:55", fill=(196, 26, 98), font=f_tm)
    draw.text((w // 2 + 28, 422), "开往 亦庄火车站", fill=(32, 44, 68), font=f_tt)
    draw.text((w // 2 + 34, 456), "首 06:18", fill=(24, 32, 48), font=f_tm)
    draw.text((w // 2 + 34, 494), "末 23:38", fill=(196, 26, 98), font=f_tm)

    # 5. Neighborhood area map (`552..938`) matching `bj_125656430.jpg`!
    draw.rectangle([0, 548, w, 584], fill=navy)
    mb = draw.textbbox((0, 0), "综合信息  Neighborhood Map", font=f_sec)
    draw.text(((w - (mb[2] - mb[0])) // 2 - mb[0], 554 - mb[1]), "综合信息  Neighborhood Map", fill=(246, 248, 252), font=f_sec)

    mx0, my0, mx1, my1 = 18, 594, w - 18, 926
    draw.rectangle([mx0, my0, mx1, my1], fill=(246, 247, 244), outline=(180, 186, 194), width=2)
    # Green park patches on neighborhood map
    draw.polygon([(36, 620), (146, 620), (176, 706), (36, 706)], fill=(172, 222, 168))
    draw.polygon([(330, 770), (468, 770), (468, 885), (360, 885)], fill=(172, 222, 168))
    draw.polygon([(64, 810), (188, 780), (218, 895), (64, 895)], fill=(186, 228, 180))
    # Road grid lines (Rongjing East St & Hongda Middle Rd)
    draw.line([(mx0, 810), (mx1, 650)], fill=(208, 212, 218), width=16)
    draw.line([(160, my0), (370, my1)], fill=(208, 212, 218), width=14)
    draw.line([(60, my0 + 40), (250, my1)], fill=(216, 220, 224), width=10)
    # Pink Yizhuang Line & red station pill marker
    draw.line([(142, my0), (352, my1)], fill=pink, width=8)
    draw.rounded_rectangle([226, 728, 286, 786], radius=10, fill=(218, 36, 42), outline=(255, 255, 255), width=3)

    # 6. Bottom safety prohibition mini-icons strip (`936..1016`)
    for idx, icx in enumerate((104, 204, 308, 408)):
        icy, ir = 972, 24
        draw.ellipse([icx - ir, icy - ir, icx + ir, icy + ir], outline=(204, 28, 32), width=5)
        draw.line([(icx - 16, icy - 16), (icx + 16, icy + 16)], fill=(204, 28, 32), width=5)
        draw.rectangle([icx - 8, icy - 7 + (idx % 2) * 2, icx + 8, icy + 8], fill=(32, 34, 38))

    draw.rectangle([0, 0, w - 1, h - 1], outline=(168, 174, 182), width=8)
    img.save(output_path, format="PNG")
    return output_path


def _generate_safety_notice_board(output_path: Path) -> Path:
    """Generate photo-accurate white/red Beijing Subway safety notice board (`bj_125656430.jpg`):
    `严禁携带易燃易爆等危险品进站 / 禁止摆卖  禁止吸烟`."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 768, 768
    img = Image.new("RGB", (w, h), (248, 249, 251))
    draw = ImageDraw.Draw(img)

    red = (214, 24, 28)
    dark = (26, 28, 32)
    silver = (172, 178, 186)

    # Top row of 5 prohibition pictograms (`bj_125656430.jpg`)
    for i in range(5):
        cx = 92 + i * 146
        cy = 118
        r = 52
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=red, width=10)
        # Black silhouette icon inside
        if i == 0:
            draw.polygon([(cx, cy - 26), (cx + 18, cy + 16), (cx, cy + 26), (cx - 18, cy + 16)], fill=dark)
        elif i == 1:
            draw.ellipse([cx - 18, cy - 12, cx + 14, cy + 22], fill=dark)
            draw.line([(cx + 10, cy - 12), (cx + 24, cy - 26)], fill=dark, width=5)
        elif i == 2:
            draw.rectangle([cx - 14, cy - 24, cx + 14, cy + 24], fill=dark)
        elif i == 3:
            draw.polygon([(cx - 22, cy + 18), (cx + 18, cy - 24), (cx + 26, cy - 16), (cx - 14, cy + 24)], fill=dark)
        else:
            draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=dark, width=7)
            draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=dark)
        draw.line([(cx - 36, cy - 36), (cx + 36, cy + 36)], fill=red, width=10)

    # Upper red warning banner
    draw.rectangle([28, 214, w - 28, 336], fill=red)
    f_zh = load_cjk_font(44, style="sans_bold")
    f_en = load_cjk_font(28, style="sans_bold")
    t1 = "严禁携带易燃易爆等危险品进站"
    b1 = draw.textbbox((0, 0), t1, font=f_zh)
    draw.text(((w - (b1[2] - b1[0])) // 2 - b1[0], 228 - b1[1]), t1, fill=(252, 252, 255), font=f_zh)
    e1 = "Dangerous Articles Prohibited"
    be1 = draw.textbbox((0, 0), e1, font=f_en)
    draw.text(((w - (be1[2] - be1[0])) // 2 - be1[0], 288 - be1[1]), e1, fill=(250, 245, 245), font=f_en)

    # Bottom two large prohibition icons (`禁止摆卖` | `禁止吸烟`)
    for idx, cx in enumerate((218, 550)):
        cy, r = 468, 82
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=red, width=14)
        if idx == 0:
            # Vendor cart silhouette
            draw.rectangle([cx - 36, cy - 12, cx + 34, cy + 24], fill=dark)
            draw.ellipse([cx - 30, cy + 20, cx - 10, cy + 40], fill=dark)
            draw.ellipse([cx + 10, cy + 20, cx + 30, cy + 40], fill=dark)
            draw.polygon([(cx - 42, cy - 18), (cx + 40, cy - 18), (cx + 26, cy - 42), (cx - 28, cy - 42)], fill=dark)
        else:
            # Cigarette + smoke silhouette
            draw.rectangle([cx - 42, cy + 4, cx + 36, cy + 20], fill=dark)
            draw.line([(cx + 24, cy - 8), (cx + 32, cy - 36)], fill=dark, width=6)
            draw.line([(cx + 36, cy - 6), (cx + 44, cy - 30)], fill=dark, width=5)
        draw.line([(cx - 58, cy - 58), (cx + 58, cy + 58)], fill=red, width=14)

    # Lower red dual-label banner
    draw.rectangle([28, 590, w - 28, 728], fill=red)
    f_bzh = load_cjk_font(50, style="sans_bold")
    f_ben = load_cjk_font(28, style="sans_bold")
    for cx, zh_txt, en_txt in ((218, "禁止摆卖", "No Vendors"), (550, "禁止吸烟", "No Smoking")):
        bz = draw.textbbox((0, 0), zh_txt, font=f_bzh)
        draw.text((cx - (bz[2] - bz[0]) // 2 - bz[0], 606 - bz[1]), zh_txt, fill=(252, 252, 255), font=f_bzh)
        be = draw.textbbox((0, 0), en_txt, font=f_ben)
        draw.text((cx - (be[2] - be[0]) // 2 - be[0], 674 - be[1]), en_txt, fill=(250, 245, 245), font=f_ben)

    # Outer stainless-steel frame border
    draw.rectangle([0, 0, w - 1, h - 1], outline=silver, width=18)
    draw.rectangle([18, 18, w - 19, h - 19], outline=(120, 126, 134), width=3)

    img.save(output_path, format="PNG")
    return output_path


def _generate_passenger_rules_board(output_path: Path) -> Path:
    """Generate photo-accurate white framed `北京市轨道交通乘客守则` multi-column regulation board
    for the 2 leftmost notice boards at Exit A1 (`bj_125656430.jpg`)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 768, 896
    img = Image.new("RGB", (w, h), (247, 248, 250))
    draw = ImageDraw.Draw(img)

    navy = (24, 58, 118)
    silver = (172, 178, 186)
    ink = (42, 46, 54)
    muted = (96, 102, 112)

    # Top header banner
    draw.rectangle([22, 22, w - 22, 126], fill=navy)
    _draw_beijing_metro_logo(draw, cx=76, cy=74, r=30)
    f_title = load_cjk_font(40, style="sans_bold")
    f_sub = load_cjk_font(19, style="sans")
    draw.text((124, 34), "北京市轨道交通乘客守则", fill=(250, 252, 255), font=f_title)
    draw.text((126, 86), "Beijing Rail Transit Passenger Regulations", fill=(214, 226, 244), font=f_sub)

    # Structured 2-column regulatory articles & fine clause lines (`bj_125656430.jpg` left boards)
    f_sec = load_cjk_font(22, style="sans_bold")
    f_body = load_cjk_font(16, style="sans")
    sections_left = [
        ("第一条  总则与适用范围", ["凡进站乘车人员均须遵守本守则，", "自觉维护车站与列车乘车秩序。", "文明乘车，先下后上，礼让他人。"]),
        ("第二条  购票与检票规定", ["乘客应持有效车票进出站乘车，", "一人一票，按规定刷卡或扫码通行。", "身高1.3米以下儿童须成人陪同。"]),
        ("第三条  安全检查与禁带物品", ["乘客进站须自觉接受安全检查，", "严禁携带易燃、易爆、有毒、放射性", "及管制器具等危险物品进站乘车。"]),
        ("第四条  站内设施保护", ["爱护轨道交通公共设施与安全设备，", "非紧急情况下严禁动用紧急制动、", "灭火器、屏蔽门手动解锁等装置。"]),
    ]
    sections_right = [
        ("第五条  站内禁止行为", ["车站及车厢内严禁吸烟、随地吐痰，", "禁止摆卖兜售、散发宣传品及乞讨，", "禁止折叠自行车以外代步工具进站。"]),
        ("第六条  扶梯与站台安全", ["乘坐电扶梯请站稳扶好，勿倚靠侧板；", "候车时请在黄色安全线内排队候车，", "灯闪铃响时请勿强行上下列车。"]),
        ("第七条  运营应急配合", ["遇客流控制或突发运营调整时，", "请听从车站工作人员现场疏导指引，", "有序进出站或换乘其他交通工具。"]),
        ("第八条  附则与服务监督", ["违反本守则经劝阻无效者，依法移交", "有关部门处理。感谢您的理解配合！", "北京地铁服务热线：96123"]),
    ]

    for col_idx, sec_list in enumerate((sections_left, sections_right)):
        x0 = 42 if col_idx == 0 else w // 2 + 16
        y = 148
        for heading, lines in sec_list:
            draw.rectangle([x0, y + 4, x0 + 8, y + 24], fill=navy)
            draw.text((x0 + 16, y), heading, fill=ink, font=f_sec)
            y += 32
            for ln in lines:
                draw.text((x0 + 6, y), ln, fill=muted, font=f_body)
                y += 23
            y += 14

    draw.line([(w // 2, 146), (w // 2, h - 88)], fill=(208, 212, 220), width=2)
    # Bottom service footer strip
    draw.rectangle([22, h - 72, w - 22, h - 22], fill=(230, 235, 242))
    f_ft = load_cjk_font(20, style="sans_bold")
    draw.text((46, h - 59), "北京市交通委员会 · 北京市地铁运营有限公司", fill=navy, font=f_ft)
    draw.text((w - 230, h - 59), "服务热线 96123", fill=(198, 28, 96), font=f_ft)

    draw.rectangle([0, 0, w - 1, h - 1], outline=silver, width=18)
    draw.rectangle([18, 18, w - 19, h - 19], outline=(122, 128, 136), width=3)
    img.save(output_path, format="PNG")
    return output_path


def _generate_security_check_plaque(output_path: Path) -> Path:
    """Generate photo-accurate dark-blue `安全检查 / 请自觉接受安检` mullion plaque with 4 white round icons
    mounted right beside the `A1` vertical totem (`bj_125656430.jpg`)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 512, 768
    royal = (20, 62, 136)
    img = Image.new("RGB", (w, h), royal)
    draw = ImageDraw.Draw(img)

    # Top header (`安全检查 / Security Check`)
    _draw_beijing_metro_logo(draw, cx=78, cy=88, r=36)
    f_zh = load_cjk_font(56, style="sans_bold")
    f_en = load_cjk_font(26, style="sans")
    draw.text((138, 42), "安全检查", fill=(250, 252, 255), font=f_zh)
    draw.text((142, 110), "Security Check", fill=(216, 228, 248), font=f_en)

    # Central white rounded panel with 2x2 blue/white circular security pictograms (`bj_125656430.jpg`!)
    draw.rounded_rectangle([30, 174, w - 30, 580], radius=16, fill=(246, 248, 252))
    centers = [(154, 278), (358, 278), (154, 474), (358, 474)]
    labels = ["逢包必检", "逢液必查", "逢疑必问", "安检门检"]
    f_ic = load_cjk_font(22, style="sans_bold")
    for idx, (cx, cy) in enumerate(centers):
        r = 62
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=royal, width=9)
        if idx == 0:
            # Briefcase / X-ray bag icon
            draw.rounded_rectangle([cx - 30, cy - 16, cx + 30, cy + 26], radius=5, fill=royal)
            draw.rectangle([cx - 12, cy - 28, cx + 12, cy - 16], outline=royal, width=5)
        elif idx == 1:
            # Bottle / liquid inspection icon
            draw.rectangle([cx - 14, cy - 10, cx + 14, cy + 30], fill=royal)
            draw.rectangle([cx - 7, cy - 28, cx + 7, cy - 10], fill=royal)
        elif idx == 2:
            # Handheld wand / person icon
            draw.ellipse([cx - 12, cy - 30, cx + 12, cy - 6], fill=royal)
            draw.rounded_rectangle([cx - 22, cy - 2, cx + 22, cy + 30], radius=6, fill=royal)
        else:
            # Walk-through security arch icon
            draw.rectangle([cx - 28, cy - 30, cx + 28, cy + 30], outline=royal, width=9)
            draw.ellipse([cx - 8, cy - 14, cx + 8, cy + 2], fill=royal)
            draw.rectangle([cx - 10, cy + 4, cx + 10, cy + 28], fill=royal)
        lb = draw.textbbox((0, 0), labels[idx], font=f_ic)
        draw.text((cx - (lb[2] - lb[0]) // 2 - lb[0], cy + r + 8 - lb[1]), labels[idx], fill=royal, font=f_ic)

    # Bottom footer (`请自觉接受安检`)
    f_bot = load_cjk_font(46, style="sans_bold")
    f_ben = load_cjk_font(20, style="sans")
    t_bot = "请自觉接受安检"
    bb = draw.textbbox((0, 0), t_bot, font=f_bot)
    draw.text(((w - (bb[2] - bb[0])) // 2 - bb[0], 612 - bb[1]), t_bot, fill=(250, 252, 255), font=f_bot)
    e_bot = "Please Cooperate with Security Inspection"
    be = draw.textbbox((0, 0), e_bot, font=f_ben)
    draw.text(((w - (be[2] - be[0])) // 2 - be[0], 684 - be[1]), e_bot, fill=(214, 226, 246), font=f_ben)

    draw.rectangle([0, 0, w - 1, h - 1], outline=(182, 190, 202), width=10)
    img.save(output_path, format="PNG")
    return output_path


def _generate_foyer_wayfinding_sign(output_path: Path) -> Path:
    """Generate black-housing illuminated concourse hanging wayfinding sign (`↑ 乘车 | 售票 →`) matching `bj_125656430.jpg`."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1024, 192
    img = Image.new("RGB", (w, h), (4, 5, 7))
    draw = ImageDraw.Draw(img)

    # Subtle dark aluminum bezel
    draw.rectangle([2, 2, w - 3, h - 3], outline=(32, 36, 42), width=4)
    warm_white = (252, 248, 232)
    amber = (248, 208, 72)

    # Left upward arrow `↑`
    ax, ay = 58, h // 2
    draw.polygon([(ax, 34), (ax - 28, 76), (ax - 10, 76), (ax - 10, 154), (ax + 10, 154), (ax + 10, 76), (ax + 28, 76)], fill=warm_white)

    # Yellow train front icon box
    draw.rounded_rectangle([106, 36, 194, 156], radius=14, outline=amber, width=6)
    draw.rounded_rectangle([120, 50, 180, 92], radius=6, fill=amber)
    draw.ellipse([124, 114, 138, 128], fill=amber)
    draw.ellipse([162, 114, 176, 128], fill=amber)
    draw.line([(126, 146), (116, 158)], fill=amber, width=5)
    draw.line([(174, 146), (184, 158)], fill=amber, width=5)

    f_zh = load_cjk_font(64, style="sans_bold")
    f_en = load_cjk_font(24, style="sans_bold")
    draw.text((228, 28), "乘  车", fill=warm_white, font=f_zh)
    draw.text((246, 116), "To Subway", fill=(215, 212, 198), font=f_en)

    # Center vertical divider
    draw.line([(516, 34), (516, h - 34)], fill=(120, 124, 132), width=3)

    draw.text((566, 28), "售  票", fill=warm_white, font=f_zh)
    draw.text((598, 116), "Tickets", fill=(215, 212, 198), font=f_en)

    # Yellow ticket/card icon box
    draw.rounded_rectangle([796, 42, 892, 150], radius=12, outline=amber, width=5)
    draw.rounded_rectangle([812, 68, 876, 116], radius=5, outline=warm_white, width=4)
    draw.line([(822, 86), (866, 86)], fill=amber, width=4)

    # Right horizontal arrow `→`
    rx, ry = 954, h // 2
    draw.polygon([(rx + 42, ry), (rx, ry - 30), (rx, ry - 11), (rx - 40, ry - 11), (rx - 40, ry + 11), (rx, ry + 11), (rx, ry + 30)], fill=warm_white)

    img.save(output_path, format="PNG")
    return output_path


def _generate_foyer_gate_led_bar(output_path: Path) -> Path:
    """Generate dark overhead faregate lane-status LED bar with glowing red `X` crosses (`bj_125656430.jpg`)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 768, 128
    img = Image.new("RGB", (w, h), (3, 4, 6))
    draw = ImageDraw.Draw(img)
    draw.rectangle([2, 2, w - 3, h - 3], outline=(24, 26, 30), width=3)

    red_led = (255, 34, 24)
    for cx in (110, 442):
        cy = h // 2
        s = 32
        draw.line([(cx - s, cy - s), (cx + s, cy + s)], fill=red_led, width=15)
        draw.line([(cx - s, cy + s), (cx + s, cy - s)], fill=red_led, width=15)
    # Subtle unlit grey wheelchair symbol beside second red X (`01_foyer_detail.png`)
    wx, wy = 516, h // 2 + 4
    draw.ellipse([wx - 14, wy - 2, wx + 10, wy + 22], outline=(62, 66, 72), width=4)
    draw.ellipse([wx - 4, wy - 22, wx + 6, wy - 12], fill=(62, 66, 72))
    draw.line([(wx, wy - 10), (wx, wy + 8), (wx + 16, wy + 8)], fill=(62, 66, 72), width=4)

    img.save(output_path, format="PNG")
    return output_path


def _generate_foyer_led_ticker(output_path: Path) -> Path:
    """Generate silver-grey framed red LED matrix welcome display (`欢迎乘坐北京地铁 Welcome to Beijing Subway`)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 512, 208
    img = Image.new("RGB", (w, h), (12, 11, 13))
    draw = ImageDraw.Draw(img)
    # Brushed grey frame (dimmed so emissive multiplier stays neutral on frame while LED text glows red)
    draw.rectangle([0, 0, w - 1, h - 1], outline=(38, 40, 44), width=14)
    draw.rectangle([14, 14, w - 15, h - 15], fill=(8, 7, 9))

    f_zh = load_cjk_font(42, style="sans_bold")
    f_en = load_cjk_font(30, style="sans_bold")
    red_glow = (255, 62, 36)
    draw.text((34, 24), "欢迎乘坐北京地铁", fill=red_glow, font=f_zh)
    draw.text((28, 86), "Welcome to Beijing", fill=red_glow, font=f_en)
    draw.text((32, 134), "Subway", fill=red_glow, font=f_en)

    # Subtle LED dot-matrix grid lines for close-up realism
    arr = np.array(img, dtype=np.uint8)
    arr[14 : h - 14 : 4, 14 : w - 14] = (arr[14 : h - 14 : 4, 14 : w - 14].astype(np.uint16) * 55 // 100).astype(np.uint8)
    arr[14 : h - 14, 14 : w - 14 : 4] = (arr[14 : h - 14, 14 : w - 14 : 4].astype(np.uint16) * 65 // 100).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_column_service_sign(output_path: Path) -> Path:
    """Generate dark-navy Beijing Subway column directional plaque (`自助售票 / 自助充值 / 自助查询 / →`)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 384, 576
    navy = (16, 42, 88)
    img = Image.new("RGB", (w, h), navy)
    draw = ImageDraw.Draw(img)
    draw.rectangle([6, 6, w - 7, h - 7], outline=(138, 152, 174), width=5)

    f_zh = load_cjk_font(36, style="sans_bold")
    f_en = load_cjk_font(15, style="sans")
    rows = [
        ("自助售票", "Self-Service Ticketing", 36),
        ("自助充值", "Self-Service Recharge", 156),
        ("自助查询", "Self-Service Inquiry", 276),
    ]
    for zh, en, y0 in rows:
        draw.rounded_rectangle([32, y0 + 6, 94, y0 + 68], radius=10, outline=(218, 230, 248), width=4)
        draw.rectangle([46, y0 + 22, 80, y0 + 44], fill=(218, 230, 248))
        draw.text((114, y0 + 2), zh, fill=(244, 248, 255), font=f_zh)
        draw.text((116, y0 + 50), en, fill=(182, 202, 232), font=f_en)
        draw.line([(30, y0 + 96), (w - 30, y0 + 96)], fill=(48, 78, 128), width=2)

    # Bold right arrow `→` at bottom
    cx, cy = w // 2, 472
    draw.polygon(
        [(cx + 84, cy), (cx + 16, cy - 48), (cx + 16, cy - 18), (cx - 82, cy - 18), (cx - 82, cy + 18), (cx + 16, cy + 18), (cx + 16, cy + 48)],
        fill=(246, 250, 255),
    )
    img.save(output_path, format="PNG")
    return output_path


def _generate_emergency_exit_badge(output_path: Path) -> Path:
    """Generate low-level glowing green `安全出口 EXIT` badge on column base."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 256, 112
    img = Image.new("RGB", (w, h), (10, 88, 44))
    draw = ImageDraw.Draw(img)
    draw.rectangle([4, 4, w - 5, h - 5], outline=(180, 220, 196), width=5)
    f_zh = load_cjk_font(30, style="sans_bold")
    f_en = load_cjk_font(18, style="sans_bold")
    draw.text((22, 16), "安全出口", fill=(236, 255, 242), font=f_zh)
    draw.text((34, 62), "E X I T", fill=(216, 250, 228), font=f_en)
    draw.polygon([(222, 56), (192, 34), (192, 47), (162, 47), (162, 65), (192, 65), (192, 78)], fill=(240, 255, 244))
    img.save(output_path, format="PNG")
    return output_path


def _generate_network_map_board(output_path: Path) -> Path:
    """Generate photo-accurate cyan/blue header `北京市轨道交通线网图` metro network map & station guide board
    for the hooded right-side boards at Exit A1 (`bj_125656430.jpg`)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 768, 768
    img = Image.new("RGB", (w, h), (246, 249, 252))
    draw = ImageDraw.Draw(img)

    header_blue = (18, 92, 168)
    cyan_accent = (24, 158, 196)
    pink_yz = (216, 26, 116)
    silver = (166, 174, 184)

    # Top cyan/blue metro header
    draw.rectangle([18, 18, w - 18, 108], fill=header_blue)
    draw.rectangle([18, 100, w - 18, 114], fill=cyan_accent)
    _draw_beijing_metro_logo(draw, cx=68, cy=60, r=28)
    f_hdr = load_cjk_font(36, style="sans_bold")
    f_en = load_cjk_font(18, style="sans")
    draw.text((114, 26), "北京市轨道交通线网图", fill=(250, 252, 255), font=f_hdr)
    draw.text((116, 70), "Beijing Rail Transit Network & Station Guide", fill=(216, 236, 250), font=f_en)

    # Schematic Beijing Subway concentric ring loops + color-coded lines (`120..616`)
    mx0, my0, mx1, my1 = 30, 126, w - 30, 616
    draw.rectangle([mx0, my0, mx1, my1], fill=(250, 252, 253), outline=(196, 206, 216), width=2)
    # Subtle river / park tint
    draw.polygon([(520, 320), (710, 360), (710, 410), (500, 355)], fill=(214, 236, 248))
    # Outer Line 10 cyan loop & inner Line 2 dark-blue loop
    draw.rounded_rectangle([140, 188, 560, 488], radius=32, outline=(0, 155, 192), width=8)
    draw.rounded_rectangle([235, 256, 465, 418], radius=20, outline=(0, 75, 135), width=8)
    # Line 1 red East-West axis
    draw.line([(68, 342), (685, 342)], fill=(178, 44, 52), width=8)
    # Line 4 teal & Line 5 purple & Line 8 green N-S axes
    draw.line([(278, 146), (278, 565)], fill=(0, 142, 156), width=7)
    draw.line([(418, 142), (418, 520)], fill=(166, 38, 138), width=7)
    draw.line([(350, 142), (350, 556)], fill=(0, 156, 92), width=7)
    # Line 7 orange & Line 14 pink-brown
    draw.line([(210, 430), (650, 430)], fill=(236, 132, 46), width=6)
    draw.line([(110, 468), (595, 468), (595, 210)], fill=(208, 118, 142), width=6)
    # Yizhuang Line (`亦庄线` bold magenta-pink branching SE from Songjiazhuang `(418, 488)` to `(645, 592)`!)
    yz_pts = [(418, 488), (468, 528), (545, 558), (648, 594)]
    draw.line(yz_pts, fill=pink_yz, width=11)
    # Station transfer white dots
    for sx, sy in [(278, 342), (418, 342), (350, 256), (350, 418), (418, 488), (560, 342), (140, 342), (468, 528), (648, 594)]:
        draw.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 255, 255), outline=(45, 52, 64), width=3)
    # Highlighted `荣京东街` current-station red callout ring & badge!
    rx, ry = 545, 558
    draw.ellipse([rx - 11, ry - 11, rx + 11, ry + 11], fill=(226, 28, 36), outline=(255, 255, 255), width=4)
    draw.rounded_rectangle([558, 514, 686, 552], radius=8, fill=pink_yz)
    f_tag = load_cjk_font(22, style="sans_bold")
    draw.text((572, 520), "荣京东街站", fill=(255, 255, 255), font=f_tag)

    # Bottom royal-blue station information & legend bar (`626..750`)
    draw.rectangle([18, 626, w - 18, h - 18], fill=header_blue)
    f_leg = load_cjk_font(22, style="sans_bold")
    f_sm = load_cjk_font(17, style="sans")
    draw.text((40, 642), "当前车站：亦庄线 · 荣京东街站 (Rongjingdongjie)", fill=(250, 252, 255), font=f_leg)
    draw.text((40, 680), "换乘提示：宋家庄站可换乘 5号线、10号线   |   服务热线：96123", fill=(214, 232, 248), font=f_sm)
    draw.text((40, 712), "票价说明：6公里(含)内3元，6-12公里4元，12-22公里5元，22-32公里6元", fill=(198, 220, 242), font=f_sm)

    draw.rectangle([0, 0, w - 1, h - 1], outline=silver, width=18)
    img.save(output_path, format="PNG")
    return output_path


def _generate_station_fascia_sign(output_path: Path) -> Path:
    """Generate Beijing Subway Yizhuang Line station fascia sign: 荣京东街站 / Rongjingdongjie."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1536, 256
    img = Image.new("RGB", (w, h), (44, 46, 52))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, h - 24, w, h], fill=(214, 24, 118))
    draw.rectangle([0, 0, w, 8], fill=(185, 190, 198))

    cx, cy, r = 135, 116, 64
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(245, 247, 250), width=10)
    draw.ellipse([cx - r + 22, cy - r + 22, cx + r - 22, cy + r - 22], outline=(214, 24, 118), width=8)
    draw.rectangle([cx - 6, cy - r + 8, cx + 6, cy + r - 8], fill=(245, 247, 250))

    f_zh = load_cjk_font(104, style="sans_bold")
    f_en = load_cjk_font(38, style="sans")
    title = "荣京东街站"
    subtitle = "Rongjingdongjie Station"

    tb = draw.textbbox((0, 0), title, font=f_zh)
    tw = tb[2] - tb[0]
    tx = 250 + (w - 290 - tw) // 2
    ty = 26 - tb[1]
    draw.text((tx, ty), title, fill=(248, 249, 252), font=f_zh)

    sb = draw.textbbox((0, 0), subtitle, font=f_en)
    sw = sb[2] - sb[0]
    sx = 250 + (w - 290 - sw) // 2
    sy = 160 - sb[1]
    draw.text((sx, sy), subtitle, fill=(224, 228, 236), font=f_en)

    img.save(output_path, format="PNG")
    return output_path


def _generate_exit_sign(output_path: Path, exit_code: str = "A1") -> Path:
    """Generate Beijing Subway Exit A1 canopy fascia sign."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1024, 256
    img = Image.new("RGB", (w, h), (38, 42, 48))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 210, h], fill=(208, 28, 114))
    draw.rectangle([0, h - 16, w, h], fill=(208, 28, 114))

    f_code = load_cjk_font(106, style="sans_bold")
    cb = draw.textbbox((0, 0), exit_code, font=f_code)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    draw.text(((210 - cw) // 2 - cb[0], (h - 16 - ch) // 2 - cb[1]), exit_code, fill=(252, 252, 254), font=f_code)

    f_zh = load_cjk_font(82, style="sans_bold")
    f_sub = load_cjk_font(34, style="sans")
    title = "荣京东街站"
    sub = f"亦庄线 · {exit_code}口   Rongjingdongjie"
    tb = draw.textbbox((0, 0), title, font=f_zh)
    draw.text((255 - tb[0], 34 - tb[1]), title, fill=(246, 248, 252), font=f_zh)
    sb = draw.textbbox((0, 0), sub, font=f_sub)
    draw.text((258 - sb[0], 150 - sb[1]), sub, fill=(215, 220, 228), font=f_sub)

    img.save(output_path, format="PNG")
    return output_path


def _generate_beijing_street_sign(output_path: Path) -> Path:
    """Generate authentic Beijing roadside blue-and-white street-name sign (荣京东街)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1024, 384
    img = Image.new("RGB", (w, h), (244, 246, 248))
    draw = ImageDraw.Draw(img)

    blue_h = int(h * 0.66)
    draw.rectangle([12, 12, w - 12, blue_h], fill=(16, 74, 156))
    draw.rectangle([12, 12, w - 12, h - 12], outline=(16, 74, 156), width=8)

    f_dir = load_cjk_font(44, style="sans_bold")
    draw.text((38, 30), "西 W", fill=(238, 242, 248), font=f_dir)
    eb = draw.textbbox((0, 0), "东 E", font=f_dir)
    draw.text((w - 42 - (eb[2] - eb[0]), 30), "东 E", fill=(238, 242, 248), font=f_dir)

    f_zh = load_cjk_font(126, style="sans_bold")
    title = "荣京东街"
    tb = draw.textbbox((0, 0), title, font=f_zh)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    draw.text(((w - tw) // 2 - tb[0], (blue_h - th) // 2 + 12 - tb[1]), title, fill=(250, 252, 255), font=f_zh)

    f_en = load_cjk_font(54, style="sans_bold")
    sub = "RONGJING DONGJIE"
    sb = draw.textbbox((0, 0), sub, font=f_en)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    draw.text(((w - sw) // 2 - sb[0], blue_h + (h - 12 - blue_h - sh) // 2 - sb[1]), sub, fill=(16, 66, 142), font=f_en)

    img.save(output_path, format="PNG")
    return output_path


def _generate_gantry_directional_sign(output_path: Path, left_mode: bool = False) -> Path:
    """Generate authentic GB-5768 Chinese overhead blue directional road sign."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1280, 512
    img = Image.new("RGB", (w, h), (15, 76, 158))
    draw = ImageDraw.Draw(img)

    draw.rectangle([16, 16, w - 16, h - 16], outline=(244, 247, 252), width=12)

    f_zh = load_cjk_font(86, style="sans_bold")
    f_zh_sm = load_cjk_font(62, style="sans_bold")
    f_en = load_cjk_font(36, style="sans")

    if not left_mode:
        draw.line([(w * 0.56, 40), (w * 0.56, h - 40)], fill=(238, 242, 248), width=6)

        t1 = "荣京东街"
        b1 = draw.textbbox((0, 0), t1, font=f_zh)
        draw.text(((w * 0.56 - (b1[2] - b1[0])) // 2 - b1[0], 78 - b1[1]), t1, fill=(250, 252, 255), font=f_zh)
        s1 = "Rongjing E. St."
        bs1 = draw.textbbox((0, 0), s1, font=f_en)
        draw.text(((w * 0.56 - (bs1[2] - bs1[0])) // 2 - bs1[0], 195 - bs1[1]), s1, fill=(235, 240, 248), font=f_en)

        ax = int(w * 0.28)
        draw.polygon([(ax, 275), (ax - 44, 345), (ax - 18, 345), (ax - 18, 445), (ax + 18, 445), (ax + 18, 345), (ax + 44, 345)], fill=(250, 252, 255))

        t2 = "宏达中路"
        b2 = draw.textbbox((0, 0), t2, font=f_zh_sm)
        rcx = int(w * 0.78)
        draw.text((rcx - (b2[2] - b2[0]) // 2 - b2[0], 66 - b2[1]), t2, fill=(250, 252, 255), font=f_zh_sm)

        t3 = "荣京东街站"
        b3 = draw.textbbox((0, 0), t3, font=f_zh_sm)
        draw.text((rcx - (b3[2] - b3[0]) // 2 - b3[0], 158 - b3[1]), t3, fill=(250, 252, 255), font=f_zh_sm)

        s2 = "Hongda M. Rd / Metro"
        bs2 = draw.textbbox((0, 0), s2, font=f_en)
        draw.text((rcx - (bs2[2] - bs2[0]) // 2 - bs2[0], 246 - bs2[1]), s2, fill=(235, 240, 248), font=f_en)

        draw.rectangle([rcx - 75, 365, rcx - 42, 445], fill=(250, 252, 255))
        draw.polygon([(rcx - 75, 365), (rcx + 35, 365), (rcx + 35, 338), (rcx + 95, 382), (rcx + 35, 426), (rcx + 35, 398), (rcx - 75, 398)], fill=(250, 252, 255))
    else:
        t1 = "宏达北路"
        b1 = draw.textbbox((0, 0), t1, font=f_zh)
        draw.text(((w - (b1[2] - b1[0])) // 2 - b1[0], 86 - b1[1]), t1, fill=(250, 252, 255), font=f_zh)
        s1 = "Hongda North Rd"
        bs1 = draw.textbbox((0, 0), s1, font=f_en)
        draw.text(((w - (bs1[2] - bs1[0])) // 2 - bs1[0], 208 - bs1[1]), s1, fill=(235, 240, 248), font=f_en)
        cx = w // 2
        draw.rectangle([cx + 42, 340, cx + 76, 438], fill=(250, 252, 255))
        draw.polygon([(cx + 76, 340), (cx - 32, 340), (cx - 32, 312), (cx - 95, 358), (cx - 32, 404), (cx - 32, 376), (cx + 76, 376)], fill=(250, 252, 255))

    img.save(output_path, format="PNG")
    return output_path


def register_beijing_textures_and_materials(scene: CityIRScene, ir_dir: Path) -> None:
    """Generate Beijing-specific procedural textures, normal maps, alpha-masked foliage & signage, and register dual-look PBR materials."""
    tex_dir = ir_dir / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)

    # --- 1. Base urban, road, station & sidewalk textures ---
    brick_path, brick_nrm = _generate_brick_red_panel_textures(
        tex_dir / "bj_brick_red_panel.png",
        tex_dir / "bj_brick_red_panel_nrm.png",
    )
    louver_red_path, louver_red_nrm = _generate_station_louver_red_textures(
        tex_dir / "bj_station_louver_red.png",
        tex_dir / "bj_station_louver_red_nrm.png",
        far_mode=False,
        seed=47,
    )
    louver_far_path, louver_far_nrm = _generate_station_louver_red_textures(
        tex_dir / "bj_station_louver_red_far.png",
        tex_dir / "bj_station_louver_red_far_nrm.png",
        far_mode=True,
        seed=49,
    )
    st_body_path, st_body_nrm = _generate_station_body_grey_textures(
        tex_dir / "bj_station_body_grey.png",
        tex_dir / "bj_station_body_grey_nrm.png",
    )
    transom_path = _generate_transom_frosted_glass_texture(
        tex_dir / "bj_transom_glass_frosted.png",
    )
    glass_wave_nrm = _generate_tempered_glass_wave_normal(
        tex_dir / "bj_tempered_glass_wave_nrm.png",
    )
    frost_diff_path, frost_diff_nrm = _generate_frosted_diffuser_textures(
        tex_dir / "bj_frosted_diffuser.png",
        tex_dir / "bj_frosted_diffuser_nrm.png",
    )
    parapet_path, parapet_nrm = _generate_viaduct_parapet_cream_textures(
        tex_dir / "bj_viaduct_parapet_cream.png",
        tex_dir / "bj_viaduct_parapet_cream_nrm.png",
    )
    conc_path, conc_nrm = _generate_concrete_textures(
        tex_dir / "bj_concrete_weathered.png",
        tex_dir / "bj_concrete_weathered_nrm.png",
    )
    asph_path, asph_nrm = _generate_asphalt_textures(
        tex_dir / "bj_asphalt_worn.png",
        tex_dir / "bj_asphalt_worn_nrm.png",
    )
    plaza_path, plaza_nrm = _generate_granite_paver_textures(
        tex_dir / "bj_plaza_granite_paver.png",
        tex_dir / "bj_plaza_granite_paver_nrm.png",
        base_rgb=(186, 183, 176),
        joint_rgb=(132, 130, 124),
        cols=6,
        rows=6,
        staggered=False,
        seed=303,
    )
    sw_path, sw_nrm = _generate_granite_paver_textures(
        tex_dir / "bj_sidewalk_paver.png",
        tex_dir / "bj_sidewalk_paver_nrm.png",
        base_rgb=(166, 162, 155),
        joint_rgb=(118, 115, 110),
        cols=8,
        rows=8,
        staggered=True,
        seed=309,
    )
    hb_path, hb_nrm = _generate_herringbone_brick_textures(
        tex_dir / "bj_sidewalk_brick_herringbone.png",
        tex_dir / "bj_sidewalk_brick_herringbone_nrm.png",
    )
    tac_path, tac_nrm = _generate_tactile_paving_yellow_textures(
        tex_dir / "bj_tactile_paving_yellow.png",
        tex_dir / "bj_tactile_paving_yellow_nrm.png",
    )

    # --- 2. Foliage & alpha-masked broadleaf branchlets ---
    foliage_g_path = _generate_foliage_texture(
        tex_dir / "bj_foliage_green.png",
        base_rgb=(66, 112, 48),
        dark_rgb=(36, 66, 28),
        light_rgb=(110, 154, 68),
        seed=404,
    )
    foliage_d_path = _generate_foliage_texture(
        tex_dir / "bj_foliage_dark.png",
        base_rgb=(48, 86, 36),
        dark_rgb=(26, 50, 22),
        light_rgb=(80, 120, 52),
        seed=409,
    )
    leaf_mg_path = _generate_masked_leaf_texture(
        tex_dir / "bj_leaf_masked_green.png",
        base_rgb=(68, 114, 46),
        dark_rgb=(38, 72, 28),
        light_rgb=(116, 162, 68),
        seed=419,
    )
    leaf_md_path = _generate_masked_leaf_texture(
        tex_dir / "bj_leaf_masked_dark.png",
        base_rgb=(48, 88, 36),
        dark_rgb=(26, 52, 20),
        light_rgb=(84, 126, 52),
        seed=427,
    )
    bark_path = _generate_bark_texture(tex_dir / "bj_tree_bark.png")

    # --- 3. Hero skyscraper, podium & E-Town curtain-wall textures (1024x1024 + normal maps) ---
    cw_blue_path = generate_curtain_wall_texture(
        tex_dir / "bj_curtain_wall_blue.png",
        glass_rgb=(54, 88, 122),
        mullion_rgb=(156, 166, 176),
        spandrel_rgb=(40, 58, 78),
        cols=6,
        floors=4,
        seed=17,
    )
    cw_stone_path = generate_curtain_wall_texture(
        tex_dir / "bj_office_stone_glass.png",
        glass_rgb=(46, 66, 86),
        mullion_rgb=(180, 176, 168),
        spandrel_rgb=(182, 177, 169),
        cols=5,
        floors=4,
        seed=29,
    )
    office_win_path = _generate_office_window_strip_texture(tex_dir / "bj_office_window_glass.png")

    hans_bg_path, hans_bg_nrm = _generate_hans_curtain_wall_textures(
        tex_dir / "bj_tower_hans_bluegrey.png",
        tex_dir / "bj_tower_hans_bluegrey_nrm.png",
        glass_top_rgb=(66, 98, 124),
        glass_bot_rgb=(36, 56, 76),
        spandrel_rgb=(24, 38, 52),
        mullion_rgb=(138, 150, 162),
        with_louvers=False,
        size=(1024, 1024),
        seed=701,
    )
    hans_bgl_path, hans_bgl_nrm = _generate_hans_curtain_wall_textures(
        tex_dir / "bj_tower_hans_bluegrey_light.png",
        tex_dir / "bj_tower_hans_bluegrey_light_nrm.png",
        glass_top_rgb=(84, 116, 142),
        glass_bot_rgb=(48, 72, 94),
        spandrel_rgb=(32, 48, 64),
        mullion_rgb=(150, 162, 174),
        with_louvers=False,
        size=(1024, 1024),
        seed=709,
    )
    hans_bgd_path, hans_bgd_nrm = _generate_hans_curtain_wall_textures(
        tex_dir / "bj_tower_hans_bluegrey_deep.png",
        tex_dir / "bj_tower_hans_bluegrey_deep_nrm.png",
        glass_top_rgb=(50, 76, 102),
        glass_bot_rgb=(26, 42, 60),
        spandrel_rgb=(18, 28, 42),
        mullion_rgb=(124, 136, 148),
        with_louvers=False,
        size=(1024, 1024),
        seed=711,
    )
    hans_lv_path, hans_lv_nrm = _generate_hans_curtain_wall_textures(
        tex_dir / "bj_tower_hans_louver.png",
        tex_dir / "bj_tower_hans_louver_nrm.png",
        glass_top_rgb=(64, 92, 116),
        glass_bot_rgb=(34, 52, 70),
        spandrel_rgb=(22, 34, 48),
        mullion_rgb=(146, 158, 170),
        with_louvers=True,
        size=(1024, 1024),
        seed=713,
    )
    mall_teal_path, mall_teal_nrm = _generate_mall_teal_podium_textures(
        tex_dir / "bj_podium_mall_teal.png",
        tex_dir / "bj_podium_mall_teal_nrm.png",
        size=(1024, 1024),
        seed=719,
    )
    gr_dg_path, gr_dg_nrm = _generate_gr_darkglass_textures(
        tex_dir / "bj_tower_gr_darkglass.png",
        tex_dir / "bj_tower_gr_darkglass_nrm.png",
        size=(1024, 1024),
        seed=733,
    )
    gr_wf_path, gr_wf_nrm = _generate_gr_white_frame_textures(
        tex_dir / "bj_tower_gr_frame_white.png",
        tex_dir / "bj_tower_gr_frame_white_nrm.png",
        size=(512, 512),
        seed=739,
    )
    terra_br_path, terra_br_nrm = _generate_terracotta_brown_podium_textures(
        tex_dir / "bj_podium_terracotta_brown.png",
        tex_dir / "bj_podium_terracotta_brown_nrm.png",
        size=(512, 512),
        seed=743,
    )
    grid_grey_path, grid_grey_nrm = _generate_recessed_grid_grey_textures(
        tex_dir / "bj_tower_grid_grey.png",
        tex_dir / "bj_tower_grid_grey_nrm.png",
        size=(1024, 1024),
        seed=751,
    )

    # --- 4. Beijing Subway & GB-5768 road signage PNGs ---
    sign_st_path = _generate_station_fascia_sign(tex_dir / "bj_sign_station_main.png")
    sign_a1_path = _generate_exit_sign(tex_dir / "bj_sign_station_exit_a1.png", exit_code="A1")
    sign_rd_path = _generate_beijing_street_sign(tex_dir / "bj_sign_street_rongjing.png")
    sign_gantry_r_path = _generate_gantry_directional_sign(tex_dir / "bj_sign_gantry_right.png", left_mode=False)
    sign_gantry_l_path = _generate_gantry_directional_sign(tex_dir / "bj_sign_gantry_left.png", left_mode=True)
    sign_lightbox_path = _generate_entrance_lightbox_sign(tex_dir / "bj_sign_entrance_lightbox.png")
    sign_totem_path = _generate_totem_a1_sign(tex_dir / "bj_sign_totem_a1.png", exit_code="A1")
    sign_notice_path = _generate_safety_notice_board(tex_dir / "bj_sign_notice_board.png")
    sign_rules_path = _generate_passenger_rules_board(tex_dir / "bj_sign_passenger_rules.png")
    sign_sec_path = _generate_security_check_plaque(tex_dir / "bj_sign_security_check.png")
    sign_netmap_path = _generate_network_map_board(tex_dir / "bj_sign_network_map.png")
    sign_foyer_wf_path = _generate_foyer_wayfinding_sign(tex_dir / "bj_sign_foyer_wayfinding.png")
    sign_foyer_led_path = _generate_foyer_gate_led_bar(tex_dir / "bj_sign_foyer_led_bar.png")
    sign_foyer_ticker_path = _generate_foyer_led_ticker(tex_dir / "bj_sign_foyer_ticker.png")
    sign_col_srv_path = _generate_column_service_sign(tex_dir / "bj_sign_column_service.png")
    sign_exit_grn_path = _generate_emergency_exit_badge(tex_dir / "bj_sign_exit_green.png")

    textures = [
        TextureAssetSpec(id="bj_brick_red_panel_tex", path=f"textures/{brick_path.name}", srgb=True),
        TextureAssetSpec(id="bj_brick_red_panel_nrm", path=f"textures/{brick_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_station_louver_red_tex", path=f"textures/{louver_red_path.name}", srgb=True),
        TextureAssetSpec(id="bj_station_louver_red_nrm", path=f"textures/{louver_red_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_station_louver_red_far_tex", path=f"textures/{louver_far_path.name}", srgb=True),
        TextureAssetSpec(id="bj_station_louver_red_far_nrm", path=f"textures/{louver_far_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_station_body_grey_tex", path=f"textures/{st_body_path.name}", srgb=True),
        TextureAssetSpec(id="bj_station_body_grey_nrm", path=f"textures/{st_body_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_transom_glass_frosted_tex", path=f"textures/{transom_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tempered_glass_wave_nrm", path=f"textures/{glass_wave_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_frosted_diffuser_tex", path=f"textures/{frost_diff_path.name}", srgb=True),
        TextureAssetSpec(id="bj_frosted_diffuser_nrm", path=f"textures/{frost_diff_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_viaduct_parapet_cream_tex", path=f"textures/{parapet_path.name}", srgb=True),
        TextureAssetSpec(id="bj_viaduct_parapet_cream_nrm", path=f"textures/{parapet_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_concrete_weathered_tex", path=f"textures/{conc_path.name}", srgb=True),
        TextureAssetSpec(id="bj_concrete_weathered_nrm", path=f"textures/{conc_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_asphalt_worn_tex", path=f"textures/{asph_path.name}", srgb=True),
        TextureAssetSpec(id="bj_asphalt_worn_nrm", path=f"textures/{asph_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_plaza_granite_paver_tex", path=f"textures/{plaza_path.name}", srgb=True),
        TextureAssetSpec(id="bj_plaza_granite_paver_nrm", path=f"textures/{plaza_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_sidewalk_paver_tex", path=f"textures/{sw_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sidewalk_paver_nrm", path=f"textures/{sw_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_sidewalk_brick_herringbone_tex", path=f"textures/{hb_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sidewalk_brick_herringbone_nrm", path=f"textures/{hb_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_tactile_paving_yellow_tex", path=f"textures/{tac_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tactile_paving_yellow_nrm", path=f"textures/{tac_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_foliage_green_tex", path=f"textures/{foliage_g_path.name}", srgb=True),
        TextureAssetSpec(id="bj_foliage_dark_tex", path=f"textures/{foliage_d_path.name}", srgb=True),
        TextureAssetSpec(id="bj_leaf_masked_green_tex", path=f"textures/{leaf_mg_path.name}", srgb=True),
        TextureAssetSpec(id="bj_leaf_masked_dark_tex", path=f"textures/{leaf_md_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tree_bark_tex", path=f"textures/{bark_path.name}", srgb=True),
        TextureAssetSpec(id="bj_curtain_wall_blue_tex", path=f"textures/{cw_blue_path.name}", srgb=True),
        TextureAssetSpec(id="bj_office_stone_glass_tex", path=f"textures/{cw_stone_path.name}", srgb=True),
        TextureAssetSpec(id="bj_office_window_glass_tex", path=f"textures/{office_win_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tower_hans_bluegrey_tex", path=f"textures/{hans_bg_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tower_hans_bluegrey_nrm", path=f"textures/{hans_bg_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_tower_hans_bluegrey_light_tex", path=f"textures/{hans_bgl_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tower_hans_bluegrey_light_nrm", path=f"textures/{hans_bgl_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_tower_hans_bluegrey_deep_tex", path=f"textures/{hans_bgd_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tower_hans_bluegrey_deep_nrm", path=f"textures/{hans_bgd_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_tower_hans_louver_tex", path=f"textures/{hans_lv_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tower_hans_louver_nrm", path=f"textures/{hans_lv_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_podium_mall_teal_tex", path=f"textures/{mall_teal_path.name}", srgb=True),
        TextureAssetSpec(id="bj_podium_mall_teal_nrm", path=f"textures/{mall_teal_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_tower_gr_darkglass_tex", path=f"textures/{gr_dg_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tower_gr_darkglass_nrm", path=f"textures/{gr_dg_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_tower_gr_frame_white_tex", path=f"textures/{gr_wf_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tower_gr_frame_white_nrm", path=f"textures/{gr_wf_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_podium_terracotta_brown_tex", path=f"textures/{terra_br_path.name}", srgb=True),
        TextureAssetSpec(id="bj_podium_terracotta_brown_nrm", path=f"textures/{terra_br_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_tower_grid_grey_tex", path=f"textures/{grid_grey_path.name}", srgb=True),
        TextureAssetSpec(id="bj_tower_grid_grey_nrm", path=f"textures/{grid_grey_nrm.name}", srgb=False),
        TextureAssetSpec(id="bj_sign_station_main_tex", path=f"textures/{sign_st_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_station_exit_a1_tex", path=f"textures/{sign_a1_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_street_rongjing_tex", path=f"textures/{sign_rd_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_gantry_right_tex", path=f"textures/{sign_gantry_r_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_gantry_left_tex", path=f"textures/{sign_gantry_l_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_entrance_lightbox_tex", path=f"textures/{sign_lightbox_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_totem_a1_tex", path=f"textures/{sign_totem_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_notice_board_tex", path=f"textures/{sign_notice_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_passenger_rules_tex", path=f"textures/{sign_rules_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_security_check_tex", path=f"textures/{sign_sec_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_network_map_tex", path=f"textures/{sign_netmap_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_foyer_wayfinding_tex", path=f"textures/{sign_foyer_wf_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_foyer_led_bar_tex", path=f"textures/{sign_foyer_led_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_foyer_ticker_tex", path=f"textures/{sign_foyer_ticker_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_column_service_tex", path=f"textures/{sign_col_srv_path.name}", srgb=True),
        TextureAssetSpec(id="bj_sign_exit_green_tex", path=f"textures/{sign_exit_grn_path.name}", srgb=True),
    ]
    existing_tex = {t.id for t in scene.textures}
    for t in textures:
        if t.id not in existing_tex:
            scene.textures.append(t)

    # --- Existing Catalog Materials (100% backward-compatible) ---
    scene.materials["ground_urban"] = MaterialSpec(
        base_color=[0.84, 0.83, 0.80],
        roughness=0.88,
        specular=0.32,
        texture_id="bj_sidewalk_paver_tex",
        normal_texture_id="bj_sidewalk_paver_nrm",
        uv_scale=[0.6, 0.6],
        gray_value=0.46,
        gray_roughness=0.88,
    )
    scene.materials["brick_red_panel"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.42,
        metallic=0.18,
        specular=0.58,
        texture_id="bj_brick_red_panel_tex",
        normal_texture_id="bj_brick_red_panel_nrm",
        uv_scale=[0.42, 0.42],
        gray_value=0.46,
        gray_roughness=0.78,
    )
    scene.materials["brick_red_trim"] = MaterialSpec(
        base_color=[0.50, 0.16, 0.12],
        roughness=0.48,
        metallic=0.22,
        specular=0.52,
        gray_value=0.42,
        gray_roughness=0.80,
    )
    scene.materials["concrete_light"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.84,
        specular=0.38,
        texture_id="bj_concrete_weathered_tex",
        normal_texture_id="bj_concrete_weathered_nrm",
        uv_scale=[0.32, 0.32],
        gray_value=0.66,
        gray_roughness=0.82,
    )
    scene.materials["concrete_medium"] = MaterialSpec(
        base_color=[0.84, 0.84, 0.82],
        roughness=0.88,
        specular=0.35,
        texture_id="bj_concrete_weathered_tex",
        normal_texture_id="bj_concrete_weathered_nrm",
        uv_scale=[0.32, 0.32],
        gray_value=0.54,
        gray_roughness=0.84,
    )
    scene.materials["asphalt_road"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.82,
        specular=0.40,
        texture_id="bj_asphalt_worn_tex",
        normal_texture_id="bj_asphalt_worn_nrm",
        uv_scale=[0.55, 0.55],
        gray_value=0.31,
        gray_roughness=0.86,
    )
    scene.materials["plaza_granite_light"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.76,
        specular=0.42,
        texture_id="bj_plaza_granite_paver_tex",
        normal_texture_id="bj_plaza_granite_paver_nrm",
        uv_scale=[0.85, 0.85],
        gray_value=0.62,
        gray_roughness=0.82,
    )
    scene.materials["sidewalk_paver"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.84,
        specular=0.36,
        texture_id="bj_sidewalk_paver_tex",
        normal_texture_id="bj_sidewalk_paver_nrm",
        uv_scale=[1.1, 1.1],
        gray_value=0.58,
        gray_roughness=0.84,
    )
    scene.materials["foliage_green"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.82,
        specular=0.25,
        texture_id="bj_foliage_green_tex",
        uv_scale=[1.8, 1.8],
        gray_value=0.40,
        gray_roughness=0.86,
    )
    scene.materials["foliage_dark"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.85,
        specular=0.22,
        texture_id="bj_foliage_dark_tex",
        uv_scale=[1.8, 1.8],
        gray_value=0.34,
        gray_roughness=0.88,
    )
    scene.materials["tree_bark"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.92,
        specular=0.20,
        texture_id="bj_tree_bark_tex",
        uv_scale=[1.2, 1.2],
        gray_value=0.32,
        gray_roughness=0.90,
    )
    scene.materials["bj_curtain_wall_blue"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.14,
        metallic=0.36,
        specular=0.90,
        texture_id="bj_curtain_wall_blue_tex",
        uv_scale=[0.22, 0.22],
        gray_value=0.38,
        gray_roughness=0.45,
    )
    scene.materials["bj_office_stone_glass"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.45,
        metallic=0.12,
        specular=0.65,
        texture_id="bj_office_stone_glass_tex",
        uv_scale=[0.25, 0.25],
        gray_value=0.54,
        gray_roughness=0.70,
    )
    scene.materials["bj_office_window_glass"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.10,
        metallic=0.32,
        specular=0.92,
        texture_id="bj_office_window_glass_tex",
        uv_scale=[0.28, 0.48],
        gray_value=0.22,
        gray_roughness=0.45,
    )
    scene.materials["bj_sign_station_main"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.36,
        metallic=0.08,
        specular=0.55,
        texture_id="bj_sign_station_main_tex",
        gray_value=0.36,
        gray_roughness=0.72,
    )
    scene.materials["bj_sign_station_exit_a1"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.36,
        metallic=0.08,
        specular=0.55,
        texture_id="bj_sign_station_exit_a1_tex",
        gray_value=0.38,
        gray_roughness=0.72,
    )
    scene.materials["bj_sign_street_rongjing"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.34,
        metallic=0.05,
        specular=0.55,
        texture_id="bj_sign_street_rongjing_tex",
        gray_value=0.42,
        gray_roughness=0.72,
    )
    scene.materials["bj_sign_gantry_right"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.34,
        metallic=0.08,
        specular=0.55,
        texture_id="bj_sign_gantry_right_tex",
        gray_value=0.40,
        gray_roughness=0.72,
    )
    scene.materials["bj_sign_gantry_left"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.34,
        metallic=0.08,
        specular=0.55,
        texture_id="bj_sign_gantry_left_tex",
        gray_value=0.40,
        gray_roughness=0.72,
    )
    scene.materials["yizhuang_pink_accent"] = MaterialSpec(
        base_color=[0.84, 0.11, 0.46],
        roughness=0.40,
        metallic=0.10,
        gray_value=0.44,
    )
    scene.materials["traffic_light_green"] = MaterialSpec(
        base_color=[0.12, 0.90, 0.38],
        roughness=0.22,
        emissive_color=[0.10, 0.95, 0.40],
        emissive_strength=2.2,
        gray_value=0.68,
    )
    scene.materials["traffic_light_amber_off"] = MaterialSpec(
        base_color=[0.26, 0.18, 0.05],
        roughness=0.25,
        specular=0.80,
        gray_value=0.24,
    )
    scene.materials["traffic_light_red_off"] = MaterialSpec(
        base_color=[0.24, 0.06, 0.05],
        roughness=0.25,
        specular=0.80,
        gray_value=0.20,
    )
    scene.materials["traffic_light_red"] = MaterialSpec(
        base_color=[0.90, 0.14, 0.12],
        roughness=0.22,
        emissive_color=[0.95, 0.15, 0.12],
        emissive_strength=2.0,
        gray_value=0.45,
    )

    # --- New Station & Viaduct Photo-Authentic Materials (for `@beijing-builder`) ---
    scene.materials["station_louver_red"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.38,
        metallic=0.26,
        specular=0.62,
        texture_id="bj_station_louver_red_tex",
        normal_texture_id="bj_station_louver_red_nrm",
        uv_scale=[0.65, 0.45],
        gray_value=0.45,
        gray_roughness=0.72,
    )
    scene.materials["station_louver_red_far"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.42,
        metallic=0.22,
        specular=0.56,
        texture_id="bj_station_louver_red_far_tex",
        normal_texture_id="bj_station_louver_red_far_nrm",
        uv_scale=[0.36, 0.42],
        gray_value=0.44,
        gray_roughness=0.74,
    )
    scene.materials["station_body_grey"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.48,
        metallic=0.30,
        specular=0.52,
        texture_id="bj_station_body_grey_tex",
        normal_texture_id="bj_station_body_grey_nrm",
        uv_scale=[0.40, 0.40],
        gray_value=0.30,
        gray_roughness=0.78,
    )
    scene.materials["portal_metal_dark"] = MaterialSpec(
        base_color=[0.17, 0.18, 0.20],
        roughness=0.34,
        metallic=0.58,
        specular=0.66,
        gray_value=0.24,
        gray_roughness=0.68,
    )
    scene.materials["transom_glass_frosted"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.14,
        metallic=0.18,
        specular=0.78,
        texture_id="bj_transom_glass_frosted_tex",
        uv_scale=[0.42, 0.85],
        two_sided=True,
        gray_value=0.56,
        gray_roughness=0.44,
    )
    scene.materials["foyer_ceiling_warm"] = MaterialSpec(
        base_color=[1.0, 0.94, 0.82],
        roughness=0.24,
        emissive_color=[1.0, 0.91, 0.74],
        emissive_strength=1.8,
        gray_value=0.82,
        gray_roughness=0.55,
    )
    scene.materials["viaduct_parapet_cream"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.76,
        specular=0.40,
        texture_id="bj_viaduct_parapet_cream_tex",
        normal_texture_id="bj_viaduct_parapet_cream_nrm",
        uv_scale=[0.50, 0.72],
        gray_value=0.70,
        gray_roughness=0.80,
    )
    scene.materials["sign_channel_blue"] = MaterialSpec(
        base_color=[0.18, 0.48, 0.90],
        roughness=0.22,
        metallic=0.14,
        specular=0.80,
        emissive_color=[0.14, 0.38, 0.82],
        emissive_strength=0.28,
        gray_value=0.44,
        gray_roughness=0.62,
    )
    scene.materials["bj_sign_entrance_lightbox"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.30,
        metallic=0.06,
        specular=0.60,
        emissive_color=[0.18, 0.28, 0.48],
        emissive_strength=0.28,
        texture_id="bj_sign_entrance_lightbox_tex",
        gray_value=0.36,
        gray_roughness=0.70,
    )
    scene.materials["bj_sign_totem_a1"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.32,
        metallic=0.08,
        specular=0.58,
        texture_id="bj_sign_totem_a1_tex",
        gray_value=0.58,
        gray_roughness=0.72,
    )
    scene.materials["bj_sign_notice_board"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.34,
        metallic=0.06,
        specular=0.56,
        texture_id="bj_sign_notice_board_tex",
        gray_value=0.64,
        gray_roughness=0.74,
    )
    scene.materials["bj_sign_passenger_rules"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.34,
        metallic=0.05,
        specular=0.54,
        texture_id="bj_sign_passenger_rules_tex",
        gray_value=0.68,
        gray_roughness=0.74,
    )
    scene.materials["bj_sign_security_check"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.32,
        metallic=0.06,
        specular=0.58,
        texture_id="bj_sign_security_check_tex",
        gray_value=0.40,
        gray_roughness=0.72,
    )
    scene.materials["bj_sign_network_map"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.32,
        metallic=0.06,
        specular=0.56,
        texture_id="bj_sign_network_map_tex",
        gray_value=0.62,
        gray_roughness=0.74,
    )
    scene.materials["bj_sign_foyer_wayfinding"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.28,
        metallic=0.08,
        specular=0.55,
        emissive_color=[1.0, 0.96, 0.88],
        emissive_strength=2.6,
        emissive_textured=True,
        texture_id="bj_sign_foyer_wayfinding_tex",
        gray_value=0.30,
        gray_roughness=0.68,
    )
    scene.materials["bj_sign_foyer_led_bar"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.26,
        metallic=0.10,
        specular=0.60,
        emissive_color=[1.0, 0.24, 0.18],
        emissive_strength=3.4,
        emissive_textured=True,
        texture_id="bj_sign_foyer_led_bar_tex",
        gray_value=0.26,
        gray_roughness=0.66,
    )
    scene.materials["bj_sign_foyer_ticker"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.24,
        metallic=0.14,
        specular=0.72,
        emissive_color=[1.0, 0.42, 0.28],
        emissive_strength=2.4,
        emissive_textured=True,
        texture_id="bj_sign_foyer_ticker_tex",
        gray_value=0.34,
        gray_roughness=0.64,
    )
    scene.materials["bj_sign_column_service"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.34,
        metallic=0.05,
        specular=0.52,
        texture_tint_linear=[0.22, 0.23, 0.26],
        texture_id="bj_sign_column_service_tex",
        gray_value=0.34,
        gray_roughness=0.72,
    )
    scene.materials["bj_sign_exit_green"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.28,
        specular=0.55,
        emissive_color=[0.26, 0.96, 0.52],
        emissive_strength=1.5,
        emissive_textured=True,
        texture_id="bj_sign_exit_green_tex",
        gray_value=0.48,
        gray_roughness=0.68,
    )
    scene.materials["foyer_wall_shadow_dark"] = MaterialSpec(
        base_color=[0.115, 0.122, 0.132],
        roughness=0.88,
        specular=0.25,
        gray_value=0.24,
        gray_roughness=0.88,
    )
    scene.materials["foyer_ceiling_grid_dark"] = MaterialSpec(
        base_color=[0.135, 0.142, 0.152],
        roughness=0.82,
        specular=0.32,
        gray_value=0.27,
        gray_roughness=0.86,
    )
    scene.materials["foyer_floor_granite_shaded"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.28,
        specular=0.72,
        texture_id="bj_plaza_granite_paver_tex",
        normal_texture_id="bj_plaza_granite_paver_nrm",
        texture_tint_linear=[0.095, 0.098, 0.102],
        uv_scale=[1.15, 1.15],
        gray_value=0.40,
        gray_roughness=0.58,
    )
    scene.materials["foyer_column_beige_shaded"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.56,
        specular=0.44,
        texture_id="bj_concrete_weathered_tex",
        normal_texture_id="bj_concrete_weathered_nrm",
        texture_tint_linear=[0.245, 0.240, 0.222],
        uv_scale=[0.52, 0.52],
        gray_value=0.56,
        gray_roughness=0.78,
    )
    scene.materials["foyer_plinth_kickplate"] = MaterialSpec(
        base_color=[0.055, 0.058, 0.065],
        roughness=0.40,
        metallic=0.42,
        specular=0.56,
        gray_value=0.18,
        gray_roughness=0.70,
    )
    scene.materials["foyer_door_recess_dark"] = MaterialSpec(
        base_color=[0.135, 0.145, 0.152],
        roughness=0.48,
        metallic=0.24,
        specular=0.48,
        gray_value=0.24,
        gray_roughness=0.74,
    )
    scene.materials["foyer_stainless_gate"] = MaterialSpec(
        base_color=[0.64, 0.65, 0.63],
        roughness=0.30,
        metallic=0.42,
        specular=0.82,
        gray_value=0.66,
        gray_roughness=0.52,
    )
    scene.materials["foyer_stainless_interior"] = MaterialSpec(
        base_color=[0.35, 0.36, 0.37],
        roughness=0.32,
        metallic=0.46,
        specular=0.78,
        gray_value=0.50,
        gray_roughness=0.54,
    )
    scene.materials["foyer_gunmetal_dark"] = MaterialSpec(
        base_color=[0.082, 0.088, 0.098],
        roughness=0.34,
        metallic=0.46,
        specular=0.64,
        gray_value=0.21,
        gray_roughness=0.62,
    )
    scene.materials["foyer_booth_burgundy"] = MaterialSpec(
        base_color=[0.125, 0.068, 0.076],
        roughness=0.38,
        metallic=0.32,
        specular=0.58,
        gray_value=0.23,
        gray_roughness=0.64,
    )
    scene.materials["foyer_paddle_crimson"] = MaterialSpec(
        base_color=[0.28, 0.045, 0.050],
        roughness=0.32,
        specular=0.70,
        gray_value=0.28,
        gray_roughness=0.62,
    )
    scene.materials["foyer_escalator_bright_deck"] = MaterialSpec(
        base_color=[0.90, 0.93, 0.95],
        roughness=0.24,
        metallic=0.16,
        specular=0.80,
        emissive_color=[0.84, 0.90, 0.94],
        emissive_strength=1.55,
        gray_value=0.84,
        gray_roughness=0.46,
    )
    scene.materials["foyer_daylight_well"] = MaterialSpec(
        base_color=[0.96, 0.98, 1.0],
        roughness=0.28,
        emissive_color=[0.92, 0.96, 1.0],
        emissive_strength=3.40,
        gray_value=0.92,
        gray_roughness=0.48,
    )
    # --- R02 Batch 2: Physical Translucent/Reflective Architectural Glass & IGU Layers (`02-glass`) ---
    scene.materials["arch_glass_transom_coat"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.020,
        metallic=0.78,
        specular=1.0,
        texture_id="bj_frosted_diffuser_tex",
        normal_texture_id="bj_tempered_glass_wave_nrm",
        texture_tint_linear=[0.94, 0.98, 0.98],
        emissive_color=[0.70, 0.75, 0.74],
        emissive_strength=0.42,
        uv_scale=[1.0, 1.0],
        gray_value=0.58,
        gray_roughness=0.36,
    )
    scene.materials["arch_glass_wing_frosted"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.028,
        metallic=0.68,
        specular=1.0,
        texture_id="bj_frosted_diffuser_tex",
        normal_texture_id="bj_tempered_glass_wave_nrm",
        texture_tint_linear=[0.95, 0.99, 1.0],
        emissive_color=[0.78, 0.83, 0.84],
        emissive_strength=0.62,
        uv_scale=[1.0, 1.0],
        gray_value=0.62,
        gray_roughness=0.38,
    )
    scene.materials["arch_glass_clear"] = MaterialSpec(
        base_color=[0.74, 0.84, 0.86],
        roughness=0.028,
        metallic=0.88,
        specular=1.0,
        translucent_glass=True,
        opacity=0.30,
        normal_texture_id="bj_tempered_glass_wave_nrm",
        uv_scale=[1.0, 1.0],
        gray_value=0.36,
        gray_roughness=0.38,
    )
    scene.materials["glass_frosted_plenum_transom"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.72,
        metallic=0.0,
        specular=0.35,
        texture_id="bj_frosted_diffuser_tex",
        normal_texture_id="bj_frosted_diffuser_nrm",
        texture_tint_linear=[0.46, 0.50, 0.49],
        emissive_color=[0.66, 0.72, 0.71],
        emissive_strength=0.48,
        uv_scale=[2.0, 2.0],
        gray_value=0.62,
        gray_roughness=0.74,
    )
    scene.materials["glass_frosted_plenum_wing"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.68,
        metallic=0.0,
        specular=0.38,
        texture_id="bj_frosted_diffuser_tex",
        normal_texture_id="bj_frosted_diffuser_nrm",
        texture_tint_linear=[0.56, 0.60, 0.60],
        emissive_color=[0.74, 0.79, 0.80],
        emissive_strength=0.62,
        uv_scale=[2.0, 2.0],
        gray_value=0.66,
        gray_roughness=0.72,
    )
    scene.materials["igu_spacer_silver"] = MaterialSpec(
        base_color=[0.54, 0.57, 0.59],
        roughness=0.30,
        metallic=0.68,
        specular=0.78,
        gray_value=0.58,
        gray_roughness=0.56,
    )
    scene.materials["wing_room_kiosk_ochre"] = MaterialSpec(
        base_color=[0.52, 0.42, 0.20],
        roughness=0.58,
        specular=0.42,
        gray_value=0.48,
        gray_roughness=0.76,
    )
    # --- R02 Batch 3: Step Mortar Joints, Gray-Mode Fallbacks & Weathered Ochre Tactile Strip (`03-stone`) ---
    scene.materials["a1_step_joint_mortar"] = MaterialSpec(
        base_color=[0.17, 0.18, 0.19],
        roughness=0.92,
        specular=0.20,
        gray_value=0.24,
        gray_roughness=0.90,
    )
    scene.materials["a1_tactile_ochre_weathered"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.84,
        specular=0.30,
        texture_id="bj_tactile_paving_yellow_tex",
        normal_texture_id="bj_tactile_paving_yellow_nrm",
        texture_tint_linear=[0.84, 0.90, 1.52],
        uv_scale=[1.6, 1.6],
        gray_value=0.62,
        gray_roughness=0.82,
    )
    # Fallback registrations if `a1_finish` is False (`gray` mode) so material slots always resolve cleanly
    for m_fb, gv in (
        ("a1_step_granite_m2", 0.66),
        ("a1_step_granite_m2_var", 0.63),
        ("a1_step_nosing_m2", 0.72),
        ("a1_step_riser_worn_m2", 0.56),
        ("a1_plaza_band_granite_m2", 0.68),
        ("a1_forecourt_herringbone_m2", 0.56),
    ):
        if m_fb not in scene.materials:
            scene.materials[m_fb] = MaterialSpec(
                base_color=[gv, gv, gv],
                roughness=0.80,
                gray_value=gv,
                gray_roughness=0.80,
            )

    # --- New Sidewalks, Alpha-Masked Foliage & Street-Life Materials (for `@bj-street`) ---
    scene.materials["tactile_paving_yellow"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.74,
        specular=0.40,
        texture_id="bj_tactile_paving_yellow_tex",
        normal_texture_id="bj_tactile_paving_yellow_nrm",
        uv_scale=[1.6, 1.6],
        gray_value=0.65,
        gray_roughness=0.80,
    )
    scene.materials["sidewalk_brick_herringbone"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.82,
        specular=0.36,
        texture_id="bj_sidewalk_brick_herringbone_tex",
        normal_texture_id="bj_sidewalk_brick_herringbone_nrm",
        uv_scale=[1.75, 1.75],
        gray_value=0.55,
        gray_roughness=0.84,
    )
    scene.materials["bj_leaf_masked_green"] = MaskedMaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.74,
        specular=0.28,
        texture_id="bj_leaf_masked_green_tex",
        uv_scale=[1.0, 1.0],
        two_sided=True,
        masked=True,
        gray_value=0.42,
        gray_roughness=0.84,
    )
    scene.materials["bj_leaf_masked_dark"] = MaskedMaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.78,
        specular=0.24,
        texture_id="bj_leaf_masked_dark_tex",
        uv_scale=[1.0, 1.0],
        two_sided=True,
        masked=True,
        gray_value=0.35,
        gray_roughness=0.86,
    )
    scene.materials["car_paint_black"] = MaterialSpec(
        base_color=[0.06, 0.065, 0.075],
        roughness=0.14,
        metallic=0.52,
        specular=0.92,
        gray_value=0.20,
        gray_roughness=0.48,
    )
    scene.materials["car_paint_white"] = MaterialSpec(
        base_color=[0.90, 0.91, 0.92],
        roughness=0.16,
        metallic=0.24,
        specular=0.88,
        gray_value=0.78,
        gray_roughness=0.50,
    )
    scene.materials["car_paint_silver"] = MaterialSpec(
        base_color=[0.66, 0.69, 0.72],
        roughness=0.18,
        metallic=0.70,
        specular=0.90,
        gray_value=0.62,
        gray_roughness=0.48,
    )
    scene.materials["car_paint_blue"] = MaterialSpec(
        base_color=[0.11, 0.24, 0.46],
        roughness=0.16,
        metallic=0.58,
        specular=0.90,
        gray_value=0.35,
        gray_roughness=0.48,
    )
    scene.materials["bike_yellow"] = MaterialSpec(
        base_color=[0.94, 0.74, 0.08],
        roughness=0.32,
        metallic=0.16,
        specular=0.65,
        gray_value=0.66,
        gray_roughness=0.68,
    )
    scene.materials["bike_cyan"] = MaterialSpec(
        base_color=[0.08, 0.66, 0.78],
        roughness=0.32,
        metallic=0.16,
        specular=0.65,
        gray_value=0.54,
        gray_roughness=0.68,
    )
    scene.materials["ped_cloth_dark"] = MaterialSpec(
        base_color=[0.15, 0.17, 0.21],
        roughness=0.84,
        specular=0.22,
        gray_value=0.24,
        gray_roughness=0.86,
    )
    scene.materials["ped_cloth_light"] = MaterialSpec(
        base_color=[0.78, 0.79, 0.81],
        roughness=0.82,
        specular=0.24,
        gray_value=0.70,
        gray_roughness=0.84,
    )
    scene.materials["ped_cloth_warm"] = MaterialSpec(
        base_color=[0.56, 0.36, 0.24],
        roughness=0.84,
        specular=0.22,
        gray_value=0.46,
        gray_roughness=0.86,
    )

    # --- New Hero Skyscraper & Commercial Podium Materials (for `buildings.py`) ---
    scene.materials["bj_tower_hans_bluegrey"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.19,
        metallic=0.28,
        specular=0.86,
        texture_id="bj_tower_hans_bluegrey_tex",
        normal_texture_id="bj_tower_hans_bluegrey_nrm",
        uv_scale=[0.25, 0.25],
        gray_value=0.39,
        gray_roughness=0.46,
    )
    scene.materials["bj_tower_hans_bluegrey_light"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.20,
        metallic=0.26,
        specular=0.86,
        texture_id="bj_tower_hans_bluegrey_light_tex",
        normal_texture_id="bj_tower_hans_bluegrey_light_nrm",
        uv_scale=[0.25, 0.25],
        gray_value=0.46,
        gray_roughness=0.48,
    )
    scene.materials["bj_tower_hans_bluegrey_deep"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.18,
        metallic=0.30,
        specular=0.88,
        texture_id="bj_tower_hans_bluegrey_deep_tex",
        normal_texture_id="bj_tower_hans_bluegrey_deep_nrm",
        uv_scale=[0.25, 0.25],
        gray_value=0.33,
        gray_roughness=0.44,
    )
    scene.materials["bj_tower_hans_louver"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.28,
        metallic=0.34,
        specular=0.76,
        texture_id="bj_tower_hans_louver_tex",
        normal_texture_id="bj_tower_hans_louver_nrm",
        uv_scale=[0.25, 0.25],
        gray_value=0.43,
        gray_roughness=0.58,
    )
    scene.materials["bj_podium_mall_teal"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.14,
        metallic=0.30,
        specular=0.90,
        texture_id="bj_podium_mall_teal_tex",
        normal_texture_id="bj_podium_mall_teal_nrm",
        uv_scale=[0.40, 0.40],
        gray_value=0.42,
        gray_roughness=0.48,
    )
    scene.materials["bj_tower_gr_darkglass"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.13,
        metallic=0.38,
        specular=0.92,
        texture_id="bj_tower_gr_darkglass_tex",
        normal_texture_id="bj_tower_gr_darkglass_nrm",
        uv_scale=[0.25, 0.25],
        gray_value=0.30,
        gray_roughness=0.44,
    )
    scene.materials["bj_tower_gr_frame_white"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.34,
        metallic=0.22,
        specular=0.68,
        texture_id="bj_tower_gr_frame_white_tex",
        normal_texture_id="bj_tower_gr_frame_white_nrm",
        uv_scale=[0.35, 0.35],
        gray_value=0.78,
        gray_roughness=0.72,
    )
    scene.materials["bj_podium_terracotta_brown"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.62,
        metallic=0.06,
        specular=0.46,
        texture_id="bj_podium_terracotta_brown_tex",
        normal_texture_id="bj_podium_terracotta_brown_nrm",
        uv_scale=[0.32, 0.32],
        gray_value=0.44,
        gray_roughness=0.78,
    )
    scene.materials["bj_tower_grid_grey"] = MaterialSpec(
        base_color=[1.0, 1.0, 1.0],
        roughness=0.46,
        metallic=0.18,
        specular=0.62,
        texture_id="bj_tower_grid_grey_tex",
        normal_texture_id="bj_tower_grid_grey_nrm",
        uv_scale=[0.25, 0.25],
        gray_value=0.55,
        gray_roughness=0.70,
    )
