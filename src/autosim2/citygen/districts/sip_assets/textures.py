"""Procedural high-resolution PBR textures & crisp Chinese signage for Suzhou SIP (`suzhou/sip_xinggang_01`)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.texture_gen import generate_normal_from_height, generate_sign_texture


def generate_sip_curtain_wall_texture(
    output_path: Path,
    glass_top_rgb: tuple[int, int, int],
    glass_bot_rgb: tuple[int, int, int],
    mullion_rgb: tuple[int, int, int],
    spandrel_rgb: tuple[int, int, int],
    cols: int = 8,
    floors: int = 6,
    size: tuple[int, int] = (1024, 1024),
    seed: int = 101,
) -> Path:
    """High-res reflective glass curtain wall with subtle sky-gradient sheen, floor spandrels & mullions."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size

    # Vertical sky-reflection gradient across the tile for realistic luminous glass depth
    v_grad = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    top = np.array(glass_top_rgb, dtype=np.float32)
    bot = np.array(glass_bot_rgb, dtype=np.float32)
    arr = top * (1.0 - v_grad) + bot * v_grad
    arr = np.repeat(arr, w, axis=1)

    cw = max(1, w // cols)
    fh = max(1, h // floors)
    spandrel_h = max(6, int(fh * 0.24))
    spandrel = np.array(spandrel_rgb, dtype=np.float32)
    mullion = np.array(mullion_rgb, dtype=np.float32)

    for f in range(floors):
        y0 = f * fh
        y1 = min(h, (f + 1) * fh)
        # Floor slab spandrel band (darker opaque shadow-box glass)
        arr[y0 : min(h, y0 + spandrel_h), :] = spandrel + rng.uniform(-3.0, 3.0)
        # Per-pane reflection tint variation (simulates subtle curtain-wall pane warpage / interior blinds)
        for c in range(cols):
            x0, x1 = c * cw, min(w, (c + 1) * cw)
            pane_tint = rng.uniform(-11.0, 13.0)
            arr[y0 + spandrel_h : y1, x0:x1] += pane_tint
            # Occasional subtle warm/bright interior office light reflection band
            if rng.random() < 0.22:
                by0 = y0 + spandrel_h + int((y1 - y0 - spandrel_h) * 0.55)
                arr[by0:y1, x0 + 3 : max(x0 + 4, x1 - 3)] += np.array([14.0, 12.0, 8.0], dtype=np.float32)
        # Crisp horizontal aluminum transom
        arr[y0 : min(h, y0 + 4), :] = mullion
        arr[min(h - 1, y0 + spandrel_h) : min(h, y0 + spandrel_h + 3), :] = mullion * 0.85

    # Crisp vertical mullions
    for c in range(cols):
        x = c * cw
        arr[:, x : min(w, x + 4)] = mullion

    arr += rng.normal(0.0, 2.0, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_retail_glass_texture(output_path: Path, size: tuple[int, int] = (512, 512), seed: int = 201) -> Path:
    """Upscale Suzhou Center Mall dark reflective retail storefront glass with warm interior depth."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    # Deep cool glass base with subtle vertical warm interior glow near lower/mid storefront
    v = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    cool = np.array([34.0, 56.0, 76.0], dtype=np.float32)
    warm = np.array([62.0, 68.0, 72.0], dtype=np.float32)
    arr = cool * (1.0 - 0.55 * v) + warm * (0.55 * v)
    arr = np.repeat(arr, w, axis=1)

    cols, rows = 6, 3
    cw, ch = w // cols, h // rows
    for r in range(rows):
        for c in range(cols):
            y0, y1 = r * ch, min(h, (r + 1) * ch)
            x0, x1 = c * cw, min(w, (c + 1) * cw)
            arr[y0:y1, x0:x1] += rng.uniform(-7.0, 9.0)
            # Soft warm boutique display glow inside selected bays
            if rng.random() < 0.45:
                gy0 = y0 + int(ch * 0.35)
                gy1 = y0 + int(ch * 0.85)
                arr[gy0:gy1, x0 + 6 : max(x0 + 7, x1 - 6)] += np.array([26.0, 20.0, 10.0], dtype=np.float32)
        arr[r * ch : min(h, r * ch + 4), :] = np.array([150.0, 156.0, 164.0], dtype=np.float32)
    for c in range(cols):
        arr[:, c * cw : min(w, c * cw + 4)] = np.array([155.0, 162.0, 170.0], dtype=np.float32)

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_canopy_glass_texture(output_path: Path, size: tuple[int, int] = (512, 512), seed: int = 202) -> Path:
    """Luminous sky-blue 'Wings of the Future' glazed skylight panel grid texture."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
    v = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    sky_a = np.array([132.0, 178.0, 212.0], dtype=np.float32)
    sky_b = np.array([172.0, 206.0, 232.0], dtype=np.float32)
    arr = sky_a * (1.0 - 0.5 * (u + v)) + sky_b * (0.5 * (u + v))

    cols, rows = 4, 4
    cw, ch = w // cols, h // rows
    for r in range(rows):
        for c in range(cols):
            arr[r * ch : (r + 1) * ch, c * cw : (c + 1) * cw] += rng.uniform(-7.0, 7.0)
        arr[r * ch : min(h, r * ch + 5), :] = np.array([218.0, 224.0, 232.0], dtype=np.float32)
    for c in range(cols):
        arr[:, c * cw : min(w, c * cw + 5)] = np.array([218.0, 224.0, 232.0], dtype=np.float32)

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_granite_paving_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int] = (176, 174, 168),
    grout_rgb: tuple[int, int, int] = (122, 120, 116),
    cols: int = 8,
    rows: int = 8,
    size: tuple[int, int] = (512, 512),
    seed: int = 203,
) -> Path:
    """Flamed granite plaza paver grid with subtle mineral speckle and running-bond joints."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.full((h, w, 3), base_rgb, dtype=np.float32)
    cw, ch = w // cols, h // rows
    grout = np.array(grout_rgb, dtype=np.float32)

    for r in range(rows):
        y0, y1 = r * ch, min(h, (r + 1) * ch)
        shift = (cw // 2) if (r % 2 == 1) else 0
        for c in range(cols + 1):
            x0 = max(0, c * cw - shift)
            x1 = min(w, (c + 1) * cw - shift)
            if x1 > x0:
                arr[y0:y1, x0:x1] += rng.uniform(-7.5, 7.5)
                arr[y0:y1, x0 : min(w, x0 + 2)] = grout
        arr[y0 : min(h, y0 + 2), :] = grout

    # Fine granite mineral grain
    arr += rng.normal(0.0, 4.2, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_asphalt_texture(output_path: Path, size: tuple[int, int] = (512, 512), seed: int = 204) -> Path:
    """Modern urban asphalt road surface with crisp mineral aggregate & subtle tire-track sheen."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.full((h, w, 3), [50.0, 52.0, 56.0], dtype=np.float32)
    # Subtle longitudinal lane-wear streaks
    x = np.linspace(0.0, 2.0 * np.pi, w, dtype=np.float32)
    wear = (-5.5 * np.sin(x * 2.0) ** 2)[None, :, None]
    arr += wear
    # Fine asphalt aggregate speckle
    grain = rng.normal(0.0, 6.5, size=(h, w, 1))
    arr += grain
    arr += rng.normal(0.0, 1.8, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_lake_water_texture(output_path: Path, size: tuple[int, int] = (512, 512), seed: int = 205) -> Path:
    """Jinji Lake deep azure-teal water surface with subtle gentle wind-ripple bands."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    x = np.linspace(0.0, 6.0 * np.pi, w, dtype=np.float32)[None, :]
    y = np.linspace(0.0, 16.0 * np.pi, h, dtype=np.float32)[:, None]
    ripples = 0.5 * np.sin(y + 0.6 * np.sin(x)) + 0.35 * np.cos(y * 1.7 - x * 0.8) + 0.15 * np.sin(x * 2.5 + y * 0.5)
    base = np.array([28.0, 66.0, 88.0], dtype=np.float32)[None, None, :]
    delta = np.array([10.0, 16.0, 20.0], dtype=np.float32)[None, None, :] * ripples[:, :, None]
    arr = base + delta + rng.normal(0.0, 2.0, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_park_grass_texture(output_path: Path, size: tuple[int, int] = (512, 512), seed: int = 206) -> Path:
    """Manicured Suzhou SIP lakeside park & boulevard median lawn texture with natural organic variation."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    x = np.linspace(0.0, 4.0 * np.pi, w, dtype=np.float32)[None, :, None]
    y = np.linspace(0.0, 6.0 * np.pi, h, dtype=np.float32)[:, None, None]
    mow = 4.0 * np.sin(x) + 3.5 * np.cos(y * 0.7 + x * 0.5)
    # Slightly more natural olive-park green (less neon) with dappled soil/blade texture
    arr = np.full((h, w, 3), [68.0, 102.0, 52.0], dtype=np.float32) + mow
    arr += rng.normal(0.0, 9.5, size=(h, w, 1)) * np.array([0.75, 1.0, 0.55], dtype=np.float32)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_louver_facade_texture(output_path: Path, size: tuple[int, int] = (512, 512), seed: int = 207) -> Path:
    """Architectural dark charcoal-bronze louver-rib & recessed spandrel texture for Gate of the Orient N/S flanks."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.full((h, w, 3), [42.0, 48.0, 56.0], dtype=np.float32)

    # Fine vertical metallic louver fins + horizontal floor spandrel bands
    x = np.linspace(0.0, 24.0 * 2.0 * np.pi, w, dtype=np.float32)[None, :, None]
    vert_rib = (0.5 + 0.5 * np.sin(x))
    arr = arr * (0.72 + 0.42 * vert_rib)

    # Recessed dark glazed slit windows & horizontal aluminum transom ledges every floor
    floors = 8
    fh = h // floors
    for f in range(floors):
        y0 = f * fh
        # Dark recessed shadow band
        arr[y0 + int(fh * 0.18) : y0 + int(fh * 0.52), :] *= 0.62
        # Crisp bright horizontal metallic louver ledge
        arr[y0 : y0 + 4, :] = np.array([112.0, 120.0, 130.0], dtype=np.float32)
        arr[y0 + int(fh * 0.52) : y0 + int(fh * 0.56), :] = np.array([86.0, 94.0, 104.0], dtype=np.float32)

    # Vertical structural seam dividers
    cols = 4
    cw = w // cols
    for c in range(cols):
        arr[:, c * cw : c * cw + 4] = np.array([96.0, 104.0, 114.0], dtype=np.float32)

    arr += rng.normal(0.0, 2.5, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_foliage_texture(
    output_path: Path,
    base_rgb: tuple[int, int, int] = (58, 96, 44),
    hi_rgb: tuple[int, int, int] = (96, 138, 62),
    shadow_rgb: tuple[int, int, int] = (28, 52, 24),
    size: tuple[int, int] = (512, 512),
    seed: int = 208,
) -> Path:
    """Dappled leafy canopy texture with sunlit highlights, shadow crevices & leaf-cluster micro-detail."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    arr = np.full((h, w, 3), base_rgb, dtype=np.float32)
    hi = np.array(hi_rgb, dtype=np.float32)
    sh = np.array(shadow_rgb, dtype=np.float32)

    # Multi-scale organic leaf blotches (dappled canopy depth)
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(180):
        cx = rng.integers(0, w)
        cy = rng.integers(0, h)
        rx = rng.uniform(10.0, 28.0)
        ry = rng.uniform(8.0, 22.0)
        dx = np.minimum(np.abs(xx - cx), w - np.abs(xx - cx))
        dy = np.minimum(np.abs(yy - cy), h - np.abs(yy - cy))
        mask = (dx / rx) ** 2 + (dy / ry) ** 2 < 1.0
        col = hi if rng.random() > 0.45 else sh
        blend = rng.uniform(0.28, 0.58)
        arr[mask] = arr[mask] * (1.0 - blend) + col * blend

    # Fine leaf speckle
    arr += rng.normal(0.0, 9.0, size=(h, w, 1)) * np.array([0.65, 1.0, 0.5], dtype=np.float32)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def generate_bark_texture(output_path: Path, size: tuple[int, int] = (256, 256), seed: int = 209) -> Path:
    """Vertical fibrous urban camphor tree bark texture."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    w, h = size
    x = np.linspace(0.0, 14.0 * 2.0 * np.pi, w, dtype=np.float32)[None, :, None]
    y = np.linspace(0.0, 3.0 * 2.0 * np.pi, h, dtype=np.float32)[:, None, None]
    furrow = 0.5 + 0.5 * np.sin(x + 0.8 * np.sin(y))
    arr = np.array([54.0, 44.0, 36.0], dtype=np.float32) + furrow * np.array([28.0, 22.0, 18.0], dtype=np.float32)
    arr += rng.normal(0.0, 5.0, size=(h, w, 3))
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(output_path, format="PNG")
    return output_path


def _generate_granite_normal(output_path: Path, cols: int = 8, rows: int = 8, size: tuple[int, int] = (512, 512), seed: int = 210) -> Path:
    """Tangent-space normal map for flamed granite paving joints & subtle stone micro-grain."""
    rng = np.random.default_rng(seed)
    w, h = size
    hf = np.full((h, w), 0.72, dtype=np.float32) + rng.normal(0.0, 0.035, size=(h, w)).astype(np.float32)
    cw, ch = w // cols, h // rows
    for r in range(rows):
        y0, y1 = r * ch, min(h, (r + 1) * ch)
        shift = (cw // 2) if (r % 2 == 1) else 0
        for c in range(cols + 1):
            x0 = max(0, c * cw - shift)
            if x0 < w:
                hf[y0:y1, x0 : min(w, x0 + 3)] = 0.18
        hf[y0 : min(h, y0 + 3), :] = 0.18
    return generate_normal_from_height(np.clip(hf, 0.0, 1.0), output_path, strength=1.8)


def generate_all_sip_textures(tex_dir: Path) -> dict[str, Path]:
    """Generate all SIP PBR architectural textures and Chinese road/mall signage PNGs."""
    tex_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    # 1. Gate of the Orient East/West Curtain Wall & Sky-Garden Crown Glass
    paths["tex_sip_gate_ew"] = generate_sip_curtain_wall_texture(
        tex_dir / "sip_gate_curtain_ew.png",
        glass_top_rgb=(98, 146, 186),
        glass_bot_rgb=(54, 92, 128),
        mullion_rgb=(196, 206, 218),
        spandrel_rgb=(36, 56, 78),
        cols=8,
        floors=6,
        size=(1024, 1024),
        seed=101,
    )
    paths["tex_sip_gate_crown"] = generate_sip_curtain_wall_texture(
        tex_dir / "sip_gate_curtain_crown.png",
        glass_top_rgb=(132, 178, 214),
        glass_bot_rgb=(82, 126, 164),
        mullion_rgb=(218, 226, 234),
        spandrel_rgb=(58, 86, 114),
        cols=8,
        floors=5,
        size=(1024, 1024),
        seed=102,
    )

    # 2. Surrounding Suzhou Center CBD Skyscraper Curtain-Wall Textures
    paths["tex_sip_cbd_blue"] = generate_sip_curtain_wall_texture(
        tex_dir / "sip_cbd_curtain_blue.png",
        glass_top_rgb=(74, 116, 152),
        glass_bot_rgb=(42, 72, 104),
        mullion_rgb=(162, 174, 188),
        spandrel_rgb=(28, 44, 64),
        cols=6,
        floors=6,
        size=(512, 512),
        seed=103,
    )
    paths["tex_sip_cbd_silver"] = generate_sip_curtain_wall_texture(
        tex_dir / "sip_cbd_curtain_silver.png",
        glass_top_rgb=(124, 148, 168),
        glass_bot_rgb=(82, 104, 122),
        mullion_rgb=(198, 204, 212),
        spandrel_rgb=(56, 70, 84),
        cols=6,
        floors=6,
        size=(512, 512),
        seed=104,
    )
    paths["tex_sip_cbd_warm"] = generate_sip_curtain_wall_texture(
        tex_dir / "sip_cbd_curtain_warm.png",
        glass_top_rgb=(156, 146, 132),
        glass_bot_rgb=(112, 102, 90),
        mullion_rgb=(202, 194, 182),
        spandrel_rgb=(78, 70, 62),
        cols=6,
        floors=6,
        size=(512, 512),
        seed=105,
    )

    # 3. Suzhou Center Mall Glass, Wings Canopy Glass, Granite Paving, Stone, Asphalt, Lake & Grass
    paths["tex_sip_retail_glass"] = generate_retail_glass_texture(tex_dir / "sip_retail_glass.png")
    paths["tex_sip_canopy_glass"] = generate_canopy_glass_texture(tex_dir / "sip_canopy_glass.png")
    paths["tex_sip_granite_light"] = generate_granite_paving_texture(
        tex_dir / "sip_granite_light.png", base_rgb=(184, 180, 173), grout_rgb=(132, 128, 122), cols=8, rows=8, seed=203
    )
    paths["tex_sip_granite_dark"] = generate_granite_paving_texture(
        tex_dir / "sip_granite_dark.png", base_rgb=(98, 102, 108), grout_rgb=(66, 70, 76), cols=6, rows=6, seed=204
    )
    paths["tex_sip_podium_stone"] = generate_granite_paving_texture(
        tex_dir / "sip_podium_stone.png", base_rgb=(204, 198, 188), grout_rgb=(156, 150, 140), cols=4, rows=6, seed=205
    )
    paths["tex_sip_asphalt"] = generate_asphalt_texture(tex_dir / "sip_asphalt.png")
    paths["tex_sip_water_lake"] = generate_lake_water_texture(tex_dir / "sip_water_lake.png")
    paths["tex_sip_grass_park"] = generate_park_grass_texture(tex_dir / "sip_grass_park.png")
    paths["tex_sip_louver_ns"] = generate_louver_facade_texture(tex_dir / "sip_louver_ns.png")
    paths["tex_sip_foliage_green"] = generate_foliage_texture(
        tex_dir / "sip_foliage_green.png", base_rgb=(58, 96, 44), hi_rgb=(102, 144, 66), shadow_rgb=(26, 50, 22), seed=208
    )
    paths["tex_sip_foliage_dark"] = generate_foliage_texture(
        tex_dir / "sip_foliage_dark.png", base_rgb=(42, 74, 34), hi_rgb=(74, 114, 52), shadow_rgb=(18, 38, 18), seed=209
    )
    paths["tex_sip_foliage_willow"] = generate_foliage_texture(
        tex_dir / "sip_foliage_willow.png", base_rgb=(74, 114, 52), hi_rgb=(122, 162, 76), shadow_rgb=(38, 66, 30), seed=210
    )
    paths["tex_sip_bark"] = generate_bark_texture(tex_dir / "sip_bark.png")
    paths["tex_sip_granite_normal"] = _generate_granite_normal(tex_dir / "sip_granite_normal.png", cols=8, rows=8, seed=211)
    paths["tex_sip_podium_normal"] = _generate_granite_normal(tex_dir / "sip_podium_normal.png", cols=4, rows=6, seed=212)

    # 4. Crisp Chinese Road & Commercial Signage (Windows CJK fonts)
    paths["tex_sign_xinggang_gantry"] = generate_sign_texture(
        tex_dir / "sign_xinggang_gantry.png",
        title="↑ 星港街  东方之门   |   ← 苏州中心",
        subtitle="Xinggang St   Gate of the Orient   |   Suzhou Center",
        bg_rgb=(16, 72, 152),
        fg_rgb=(246, 248, 252),
        border_rgb=(236, 240, 246),
        size=(1280, 384),
        font_style="sans_bold",
    )
    paths["tex_sign_xinggang_street"] = generate_sign_texture(
        tex_dir / "sign_xinggang_street.png",
        title="星港街",
        subtitle="XINGGANG ST",
        bg_rgb=(18, 74, 154),
        fg_rgb=(246, 248, 252),
        border_rgb=(236, 240, 246),
        size=(768, 288),
        font_style="sans_bold",
    )
    paths["tex_sign_suzhou_center"] = generate_sign_texture(
        tex_dir / "sign_suzhou_center.png",
        title="苏州中心  SUZHOU CENTER",
        subtitle="未来之翼  WINGS OF THE FUTURE",
        bg_rgb=(22, 42, 72),
        fg_rgb=(255, 252, 246),
        border_rgb=(224, 232, 244),
        size=(1280, 288),
        font_style="sans_bold",
        accent_bar_rgb=(72, 158, 232),
    )

    return paths
