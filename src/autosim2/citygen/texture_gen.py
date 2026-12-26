"""Procedural PBR texture and crisp Chinese signage PNG generator using Pillow."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_CJK_FONT_CANDIDATES = {
    "sans_bold": [
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
        r"C:\Windows\Fonts\msyh.ttc",
    ],
    "sans": [
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
    ],
    "serif": [
        r"C:\Windows\Fonts\simkai.ttf",
        r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
    ],
}


def load_cjk_font(size: int, style: str = "sans_bold") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load an installed Windows Chinese font with clean fallback."""
    candidates = _CJK_FONT_CANDIDATES.get(style, _CJK_FONT_CANDIDATES["sans_bold"])
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def generate_sign_texture(
    output_path: str | Path,
    title: str,
    subtitle: str = "",
    bg_rgb: tuple[int, int, int] = (20, 74, 152),
    fg_rgb: tuple[int, int, int] = (245, 247, 250),
    border_rgb: tuple[int, int, int] | None = (235, 238, 242),
    size: tuple[int, int] = (1024, 384),
    font_style: str = "sans_bold",
    accent_bar_rgb: tuple[int, int, int] | None = None,
) -> Path:
    """Render a crisp, high-contrast Chinese/bilingual road or station sign PNG."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    w, h = size
    img = Image.new("RGB", (w, h), bg_rgb)
    draw = ImageDraw.Draw(img)

    if border_rgb is not None:
        pad = max(8, min(w, h) // 28)
        draw.rectangle([pad, pad, w - pad, h - pad], outline=border_rgb, width=max(4, pad // 2))

    if accent_bar_rgb is not None:
        bar_h = max(12, h // 10)
        draw.rectangle([0, 0, w, bar_h], fill=accent_bar_rgb)

    title_size = int(h * (0.38 if subtitle else 0.48))
    font_title = load_cjk_font(title_size, style=font_style)
    bbox = draw.textbbox((0, 0), title, font=font_title)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    while tw > w * 0.86 and title_size > 20:
        title_size = int(title_size * 0.88)
        font_title = load_cjk_font(title_size, style=font_style)
        bbox = draw.textbbox((0, 0), title, font=font_title)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    if subtitle:
        sub_size = max(18, int(title_size * 0.44))
        font_sub = load_cjk_font(sub_size, style="sans")
        sbbox = draw.textbbox((0, 0), subtitle, font=font_sub)
        sw, sh = sbbox[2] - sbbox[0], sbbox[3] - sbbox[1]
        total_h = th + sh + int(h * 0.08)
        y0 = (h - total_h) // 2
        draw.text(((w - tw) // 2 - bbox[0], y0 - bbox[1]), title, fill=fg_rgb, font=font_title)
        draw.text(((w - sw) // 2 - sbbox[0], y0 + th + int(h * 0.08) - sbbox[1]), subtitle, fill=fg_rgb, font=font_sub)
    else:
        draw.text(((w - tw) // 2 - bbox[0], (h - th) // 2 - bbox[1]), title, fill=fg_rgb, font=font_title)

    img.save(out, format="PNG")
    return out


def generate_panel_grid_texture(
    output_path: str | Path,
    base_rgb: tuple[int, int, int] = (152, 54, 44),
    seam_rgb: tuple[int, int, int] = (92, 30, 26),
    cols: int = 4,
    rows: int = 8,
    size: tuple[int, int] = (512, 512),
    noise_amp: float = 6.0,
    seed: int = 42,
) -> Path:
    """Generate a subtle architectural cladding / facade panel texture with panel seams & variation."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(base_rgb, dtype=np.float32)

    # Per-panel subtle brightness variation
    cw = max(1, w // cols)
    ch = max(1, h // rows)
    for r in range(rows):
        for c in range(cols):
            delta = rng.uniform(-noise_amp, noise_amp)
            y0, y1 = r * ch, min(h, (r + 1) * ch)
            x0, x1 = c * cw, min(w, (c + 1) * cw)
            arr[y0:y1, x0:x1] += delta

    # Fine micro-grain
    arr += rng.normal(0.0, noise_amp * 0.35, size=(h, w, 3))

    # Panel seams
    seam = np.array(seam_rgb, dtype=np.float32)
    for r in range(rows):
        y = r * ch
        arr[y : min(h, y + 3), :] = seam
    for c in range(cols):
        x = c * cw
        arr[:, x : min(w, x + 3)] = seam

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(out, format="PNG")
    return out


def generate_curtain_wall_texture(
    output_path: str | Path,
    glass_rgb: tuple[int, int, int] = (46, 76, 108),
    mullion_rgb: tuple[int, int, int] = (140, 152, 165),
    spandrel_rgb: tuple[int, int, int] = (30, 44, 62),
    cols: int = 6,
    floors: int = 4,
    size: tuple[int, int] = (512, 512),
    seed: int = 7,
) -> Path:
    """Generate a realistic architectural glass curtain-wall texture with floor spandrels & mullions."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array(glass_rgb, dtype=np.float32)

    cw = max(1, w // cols)
    fh = max(1, h // floors)
    spandrel_h = max(4, int(fh * 0.26))
    for f in range(floors):
        y0 = f * fh
        arr[y0 : min(h, y0 + spandrel_h), :] = np.array(spandrel_rgb, dtype=np.float32)
        for c in range(cols):
            x0, x1 = c * cw, min(w, (c + 1) * cw)
            tint = rng.uniform(-8.0, 10.0)
            arr[y0 + spandrel_h : min(h, (f + 1) * fh), x0:x1] += tint
        arr[y0 : min(h, y0 + 3), :] = np.array(mullion_rgb, dtype=np.float32)
    for c in range(cols):
        x = c * cw
        arr[:, x : min(w, x + 3)] = np.array(mullion_rgb, dtype=np.float32)

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(out, format="PNG")
    return out


def generate_tile_roof_texture(
    output_path: str | Path,
    tile_rgb: tuple[int, int, int] = (48, 52, 58),
    groove_rgb: tuple[int, int, int] = (24, 26, 30),
    cols: int = 16,
    rows: int = 12,
    size: tuple[int, int] = (512, 512),
    seed: int = 11,
) -> Path:
    """Generate traditional Chinese dark grey clay roof tile texture (黛瓦)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    x = np.linspace(0, cols * 2.0 * np.pi, w, endpoint=False)
    ridge_wave = (0.5 + 0.5 * np.sin(x))[None, :, None]
    base = np.array(groove_rgb, dtype=np.float32) * (1.0 - ridge_wave) + np.array(tile_rgb, dtype=np.float32) * ridge_wave
    arr = np.repeat(base, h, axis=0)
    rh = max(1, h // rows)
    for r in range(rows):
        y = r * rh
        arr[y : min(h, y + 3), :] *= 0.65
    arr += rng.normal(0.0, 4.0, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(out, format="PNG")
    return out


def generate_normal_from_height(
    height_field: np.ndarray,
    output_path: str | Path,
    strength: float = 2.0,
) -> Path:
    """Convert a 2D float height map (0..1) into a tangent-space RGB normal map PNG."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    h = height_field.astype(np.float32)
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    nx = -dx
    ny = -dy
    nz = np.ones_like(h)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    rgb = np.stack([(nx / norm) * 0.5 + 0.5, (ny / norm) * 0.5 + 0.5, (nz / norm) * 0.5 + 0.5], axis=-1)
    Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB").save(out, format="PNG")
    return out
