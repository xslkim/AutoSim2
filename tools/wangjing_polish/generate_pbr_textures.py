"""Generate 100% Original Procedural Seamless PBR Albedo & Normal Maps (`1024x1024`).

All textures are synthesized mathematically via periodic Fourier/Perlin multi-octave noise
and architectural bond patterns (zero external images or streetview crops).
Albedo maps are normalized near white (`mean ~ 0.90..0.96`) so multiplying by `BaseColor`
in UE 5.9 (`M_AS2_TexturedOpaque_V2`) preserves calibrated material chromaticity & luminance
while adding crisp physical surface grain even at `2.5x` zoom inspection!
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
TEX_DIR = REPO_ROOT / "outputs" / "wangjing_polish" / "pbr_textures"
N = 1024


def tileable_fbm(res: int, freqs: list[tuple[int, float]], seed: int) -> np.ndarray:
    """Periodic multi-octave band-limited noise in [0, 1], 100% seamless across wrap boundaries."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((res, res), dtype=np.float32)
    for k_max, weight in freqs:
        spec = np.zeros((res, res), dtype=np.complex64)
        ky = np.fft.fftfreq(res) * res
        kx = np.fft.fftfreq(res) * res
        KX, KY = np.meshgrid(kx, ky)
        R = np.hypot(KX, KY)
        mask = (R >= max(1.0, k_max * 0.42)) & (R <= k_max)
        amp = (rng.standard_normal((res, res)) + 1j * rng.standard_normal((res, res))).astype(np.complex64)
        spec[mask] = amp[mask] / np.maximum(1.0, R[mask] ** 0.85)
        field = np.fft.ifft2(spec).real.astype(np.float32)
        std = float(field.std()) or 1.0
        acc += weight * (field / std)
    lo, hi = float(np.percentile(acc, 1.0)), float(np.percentile(acc, 99.0))
    return np.clip((acc - lo) / max(1e-5, hi - lo), 0.0, 1.0)


def height_to_normal(height: np.ndarray, strength: float = 2.5) -> np.ndarray:
    """Convert seamless `[0..1]` height field to tangent-space `uint8` RGB normal map."""
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * 0.5 * strength
    nx = -dx
    ny = -dy  # DirectX / UE green-down convention: invert if needed, subtle micro-grain is isotropic
    nz = np.ones_like(height, dtype=np.float32)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.stack([(nx * inv * 0.5 + 0.5), ((-ny) * inv * 0.5 + 0.5), (nz * inv * 0.5 + 0.5)], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def save_rgb(name: str, arr_01: np.ndarray) -> None:
    u8 = np.clip(arr_01 * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(u8, mode="RGB").save(TEX_DIR / name, compress_level=4)


def save_raw(name: str, arr_u8: np.ndarray) -> None:
    Image.fromarray(arr_u8, mode="RGB").save(TEX_DIR / name, compress_level=4)


def build_asphalt() -> None:
    # Coarse & fine crushed aggregate + subtle longitudinal tire rolling wear + fine tar hairline
    fine = tileable_fbm(N, [(48, 0.35), (120, 0.45), (260, 0.55), (440, 0.40)], seed=101)
    med = tileable_fbm(N, [(8, 0.50), (22, 0.40)], seed=102)
    speck_hi = (fine > 0.78).astype(np.float32) * 0.12
    speck_lo = (fine < 0.18).astype(np.float32) * 0.10
    y_lin = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False, dtype=np.float32)
    wear = 0.035 * np.cos(2.0 * y_lin)[:, None]

    lum = 0.88 + 0.11 * (med - 0.5) + 0.14 * (fine - 0.5) + speck_hi - speck_lo + wear
    lum = np.clip(lum, 0.68, 1.05)
    rgb = np.stack([lum * 0.99, lum * 0.995, lum * 1.01], axis=-1)
    h = 0.65 * fine + 0.25 * med + 0.35 * speck_hi - 0.30 * speck_lo
    save_rgb("asphalt_albedo.png", rgb)
    save_raw("asphalt_normal.png", height_to_normal(h, strength=3.4))


def build_paver() -> None:
    # Granite sidewalk & plaza running-bond rectangular pavers (8 x 16 grid per tile)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rows = 16.0
    cols = 8.0
    row_f = yy / (N / rows)
    row_idx = np.floor(row_f).astype(np.int32)
    shift = (row_idx % 2) * 0.5
    col_f = xx / (N / cols) + shift
    col_idx = np.floor(col_f).astype(np.int32) % int(cols)

    fy = np.minimum(row_f - np.floor(row_f), 1.0 - (row_f - np.floor(row_f)))
    fx = np.minimum(col_f - np.floor(col_f), 1.0 - (col_f - np.floor(col_f)))
    joint = ((fy < 0.042) | (fx < 0.024)).astype(np.float32)
    bevel = np.clip(np.minimum(fy / 0.065, fx / 0.038), 0.0, 1.0)

    rng = np.random.default_rng(202)
    block_var = rng.uniform(-0.045, 0.045, size=(int(rows), int(cols))).astype(np.float32)
    per_block = block_var[row_idx % int(rows), col_idx]
    grain = tileable_fbm(N, [(32, 0.35), (110, 0.45), (280, 0.45)], seed=203)

    lum = 0.94 + per_block + 0.08 * (grain - 0.5) - 0.24 * joint
    rgb = np.stack([lum, lum * 0.995, lum * 0.985], axis=-1)
    h = 0.72 * bevel + 0.28 * grain - 0.45 * joint
    save_rgb("paver_albedo.png", np.clip(rgb, 0.55, 1.05))
    save_raw("paver_normal.png", height_to_normal(h, strength=3.8))


def build_brick() -> None:
    # 1950s weathered architectural clay brick bond (20 courses x 8 stretchers per tile)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rows = 20.0
    cols = 8.0
    row_f = yy / (N / rows)
    row_idx = np.floor(row_f).astype(np.int32)
    col_f = xx / (N / cols) + (row_idx % 2) * 0.5
    col_idx = np.floor(col_f).astype(np.int32) % int(cols)

    fy = np.minimum(row_f - np.floor(row_f), 1.0 - (row_f - np.floor(row_f)))
    fx = np.minimum(col_f - np.floor(col_f), 1.0 - (col_f - np.floor(col_f)))
    mortar = ((fy < 0.075) | (fx < 0.032)).astype(np.float32)
    chamfer = np.clip(np.minimum(fy / 0.11, fx / 0.05), 0.0, 1.0)

    rng = np.random.default_rng(303)
    b_tone = rng.uniform(-0.085, 0.085, size=(int(rows), int(cols))).astype(np.float32)[row_idx % int(rows), col_idx]
    weather = tileable_fbm(N, [(6, 0.55), (24, 0.35), (140, 0.40)], seed=304)

    brick_r = np.clip(0.95 + b_tone + 0.10 * (weather - 0.5), 0.72, 1.08)
    brick_g = np.clip(0.92 + 0.85 * b_tone + 0.10 * (weather - 0.5), 0.70, 1.06)
    brick_b = np.clip(0.90 + 0.70 * b_tone + 0.10 * (weather - 0.5), 0.68, 1.05)
    # Pale grey-buff recessed lime mortar joints
    m_val = 1.03 + 0.06 * (weather - 0.5)
    r = brick_r * (1.0 - mortar) + m_val * mortar
    g = brick_g * (1.0 - mortar) + m_val * mortar
    b = brick_b * (1.0 - mortar) + (m_val * 0.98) * mortar

    h = 0.78 * chamfer + 0.22 * weather - 0.55 * mortar
    save_rgb("brick_albedo.png", np.clip(np.stack([r, g, b], axis=-1), 0.55, 1.12))
    save_raw("brick_normal.png", height_to_normal(h, strength=4.2))


def build_stone() -> None:
    # Curtain-wall / podium travertine & granite cladding slabs (8 courses x 4 panels)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rows, cols = 8.0, 4.0
    rf = yy / (N / rows)
    cf = xx / (N / cols)
    ri = np.floor(rf).astype(np.int32) % int(rows)
    ci = np.floor(cf).astype(np.int32) % int(cols)
    fy = np.minimum(rf - np.floor(rf), 1.0 - (rf - np.floor(rf)))
    fx = np.minimum(cf - np.floor(cf), 1.0 - (cf - np.floor(cf)))
    seam = ((fy < 0.018) | (fx < 0.012)).astype(np.float32)
    bevel = np.clip(np.minimum(fy / 0.030, fx / 0.020), 0.0, 1.0)

    vein = tileable_fbm(N, [(10, 0.50), (36, 0.35), (120, 0.25)], seed=404)
    # Subtle horizontal travertine sedimentary striation
    vein_h = tileable_fbm(N, [(28, 0.60), (96, 0.40)], seed=405)
    rng = np.random.default_rng(406)
    slab_v = rng.uniform(-0.035, 0.035, size=(int(rows), int(cols))).astype(np.float32)[ri, ci]

    lum = 0.95 + slab_v + 0.07 * (vein - 0.5) + 0.04 * (vein_h - 0.5) - 0.22 * seam
    rgb = np.stack([lum, lum * 0.996, lum * 0.990], axis=-1)
    h = 0.80 * bevel + 0.20 * vein - 0.42 * seam
    save_rgb("stone_albedo.png", np.clip(rgb, 0.60, 1.06))
    save_raw("stone_normal.png", height_to_normal(h, strength=3.0))


def build_concrete() -> None:
    # Viaduct box-girder & bridge pier architectural concrete formwork + subtle rain streak
    base = tileable_fbm(N, [(7, 0.50), (24, 0.40), (90, 0.35), (240, 0.30)], seed=505)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rf = yy / (N / 4.0)
    cf = xx / (N / 4.0)
    fy = np.minimum(rf - np.floor(rf), 1.0 - (rf - np.floor(rf)))
    fx = np.minimum(cf - np.floor(cf), 1.0 - (cf - np.floor(cf)))
    form_seam = ((fy < 0.008) | (fx < 0.008)).astype(np.float32)
    streak_x = tileable_fbm(N, [(18, 0.7), (52, 0.3)], seed=506)[0, :][None, :]
    drip = 0.05 * (streak_x - 0.5) * (0.5 + 0.5 * np.sin(2.0 * np.pi * yy / N))

    lum = 0.93 + 0.10 * (base - 0.5) + drip - 0.12 * form_seam
    rgb = np.stack([lum, lum, lum * 0.995], axis=-1)
    h = 0.75 * base - 0.30 * form_seam
    save_rgb("concrete_albedo.png", np.clip(rgb, 0.68, 1.05))
    save_raw("concrete_normal.png", height_to_normal(h, strength=2.6))


def build_corrugated() -> None:
    # Vertical trapezoidal corrugated steel hoarding sheet (16 ribs per tile)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    ribs = 16.0
    phase = (xx / (N / ribs)) % 1.0
    # Smooth trapezoidal wave profile in [0, 1]
    trap = np.clip(np.minimum(phase * 4.0, (1.0 - phase) * 4.0) - 0.5, -0.5, 0.5) + 0.5
    dust = tileable_fbm(N, [(9, 0.55), (36, 0.35), (120, 0.20)], seed=606)
    soil_bottom = 0.05 * np.cos(2.0 * np.pi * yy / N)

    lum = 0.91 + 0.11 * (trap - 0.5) + 0.07 * (dust - 0.5) - soil_bottom
    rgb = np.stack([lum * 0.99, lum, lum * 0.99], axis=-1)
    h = 0.88 * trap + 0.12 * dust
    save_rgb("corrugated_albedo.png", np.clip(rgb, 0.68, 1.06))
    save_raw("corrugated_normal.png", height_to_normal(h, strength=5.2))


def build_metal_panel() -> None:
    # Anodized architectural aluminum facade cassette micro-brush & subtle panel joint
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rf = yy / (N / 4.0)
    cf = xx / (N / 4.0)
    fy = np.minimum(rf - np.floor(rf), 1.0 - (rf - np.floor(rf)))
    fx = np.minimum(cf - np.floor(cf), 1.0 - (cf - np.floor(cf)))
    seam = ((fy < 0.010) | (fx < 0.010)).astype(np.float32)
    bevel = np.clip(np.minimum(fy / 0.022, fx / 0.022), 0.0, 1.0)
    fine = tileable_fbm(N, [(14, 0.40), (64, 0.35), (220, 0.25)], seed=707)

    lum = 0.96 + 0.045 * (fine - 0.5) - 0.16 * seam
    rgb = np.stack([lum, lum, lum * 1.005], axis=-1)
    h = 0.82 * bevel + 0.18 * fine - 0.35 * seam
    save_rgb("metal_panel_albedo.png", np.clip(rgb, 0.72, 1.04))
    save_raw("metal_panel_normal.png", height_to_normal(h, strength=2.2))


def build_glass_ripple() -> None:
    # Subtle tempered curtain-wall float glass optical waviness (low-frequency normal deflection)
    wave = tileable_fbm(N, [(4, 0.65), (9, 0.35)], seed=808)
    save_raw("glass_ripple_normal.png", height_to_normal(wave, strength=0.65))


def main() -> None:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    build_asphalt()
    build_paver()
    build_brick()
    build_stone()
    build_concrete()
    build_corrugated()
    build_metal_panel()
    build_glass_ripple()
    files = sorted(p.name for p in TEX_DIR.glob("*.png"))
    print(f"[OK] Generated {len(files)} procedural seamless PBR textures in {TEX_DIR}: {', '.join(files)}")


if __name__ == "__main__":
    main()
