"""
GTA / SpeedTree-Grade Botanical Beijing Boulevard Trees & Cast-Iron Tree Pits (`botanical_trees.py`).

Replaces v1's low-poly opaque leaf spheres with:
  1. 4x-Supersampled 1024x1024 RGBA Botanical Twig-Sprig PBR Atlases (with RGB alpha-edge color bleeding
     for halo-free mipmaps, vein normal maps `_N`, roughness/AO `_ORM`, and crisp `_OP` opacity masks):
       - `sprig_sophora`: Beijing Scholar Tree (国槐 Sophora japonica) odd-pinnate compound feather leaves
       - `sprig_ginkgo`:  Beijing Autumn/Late-Summer Ginkgo (银杏 Ginkgo biloba) bilobed golden-green fan leaves
       - `sprig_ash`:     Beijing White-Wax Ash / Platanus (白蜡/悬铃木) lush emerald-olive broad leaves
  2. 5-Order Continuous Swept 3D Trunk -> Bough -> Limb -> Sub-Branch -> Twig Skeletons (9 distinct specimens):
       - Root flare buttresses + authentic Beijing municipal lime-whitewashed lower trunk (0..1.16 m) + red pest band
       - Scanned Poly Haven CC0 bark (`chinese_hackberry_bark`, `japanese_zelkova_bark`, `bark_platanus`)
       - 3D V-folded & longitudinally arched sprig clusters with SpeedTree-style spherized canopy normals
       - Individual 3D folded leaf blades on lower hanging shoots & fallen leaf litter
  3. 3D Cast-Iron Slotted Beijing Sidewalk Tree Grates (`bj_tree_pit_grate`, matching `st_03_dabeiyao.jpg`)
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from ir_model import DistrictIR, OUT_ROOT, TransformScope, unit_ring

CUSTOM_TEX_DIR = OUT_ROOT / "art" / "custom_pbr"


def _bleed_alpha_rgb(rgba: np.ndarray, iterations: int = 8) -> np.ndarray:
    """Dilates opaque RGB colors into transparent pixels so bilinear mipmaps never show dark/white fringes."""
    rgb = rgba[:, :, :3].astype(np.float32)
    alpha = rgba[:, :, 3]
    valid = alpha > 24
    for _ in range(iterations):
        if valid.all():
            break
        acc = np.zeros_like(rgb)
        cnt = np.zeros(alpha.shape, dtype=np.float32)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            s_rgb = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1)
            s_val = np.roll(np.roll(valid, dy, axis=0), dx, axis=1)
            m = s_val & (~valid)
            acc[m] += s_rgb[m]
            cnt[m] += 1.0
        fill = (~valid) & (cnt > 0)
        rgb[fill] = acc[fill] / cnt[fill, None]
        valid = valid | fill
    out = rgba.copy()
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return out


def _height_to_normal_png(height_f32: np.ndarray, strength: float = 2.6) -> Image.Image:
    gy, gx = np.gradient(height_f32)
    nx = -gx * strength
    ny = gy * strength  # OpenGL +Y up normal convention
    nz = np.ones_like(height_f32)
    inv_len = 1.0 / np.maximum(1e-6, np.sqrt(nx * nx + ny * ny + nz * nz))
    rgb = np.stack([
        (nx * inv_len * 0.5 + 0.5) * 255.0,
        (ny * inv_len * 0.5 + 0.5) * 255.0,
        (nz * inv_len * 0.5 + 0.5) * 255.0,
    ], axis=-1)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def _draw_ovate_leaflet(
    draw_c: ImageDraw.ImageDraw,
    draw_h: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    ang: float,
    length: float,
    width: float,
    fill_rgba: Tuple[int, int, int, int],
    vein_rgba: Tuple[int, int, int, int],
    serrated: bool = False,
) -> None:
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    n_steps = 16
    pts = []
    for side in (1.0, -1.0):
        rng_i = range(n_steps + 1) if side > 0 else range(n_steps, -1, -1)
        for i in rng_i:
            t = i / n_steps
            # Natural ovate-lanceolate contour peaking around t=0.36
            prof = math.sin(math.pi * (t ** 0.78)) * (1.0 - 0.18 * t)
            if serrated and 0 < i < n_steps:
                prof *= 1.0 + 0.08 * ((i % 2) * 2 - 1)
            px = cx + ca * (t * length) + nx * (side * width * 0.5 * prof)
            py = cy + sa * (t * length) + ny * (side * width * 0.5 * prof)
            pts.append((px, py))
    draw_c.polygon(pts, fill=fill_rgba)
    draw_h.polygon(pts, fill=185)
    # Central midrib + lateral secondary veins
    tip_x, tip_y = cx + ca * (length * 0.93), cy + sa * (length * 0.93)
    draw_c.line([(cx, cy), (tip_x, tip_y)], fill=vein_rgba, width=max(2, int(width * 0.07)))
    draw_h.line([(cx, cy), (tip_x, tip_y)], fill=235, width=max(2, int(width * 0.08)))
    for vt in (0.25, 0.45, 0.65, 0.80):
        vx0, vy0 = cx + ca * (vt * length), cy + sa * (vt * length)
        vw = width * 0.38 * math.sin(math.pi * (vt ** 0.78))
        for sgn in (-1.0, 1.0):
            v_ang = ang + sgn * 0.62
            draw_h.line([(vx0, vy0), (vx0 + math.cos(v_ang) * vw, vy0 + math.sin(v_ang) * vw)], fill=215, width=2)


def _draw_ginkgo_fan(
    draw_c: ImageDraw.ImageDraw,
    draw_h: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    ang: float,
    radius: float,
    spread_rad: float,
    base_rgb: Tuple[int, int, int],
    tip_gold_rgb: Tuple[int, int, int],
) -> None:
    ca, sa = math.cos(ang), math.sin(ang)
    # Petiole stalk
    stalk_len = radius * 0.34
    bx, by = cx + ca * stalk_len, cy + sa * stalk_len
    draw_c.line([(cx, cy), (bx, by)], fill=(122, 118, 58, 255), width=max(3, int(radius * 0.055)))
    draw_h.line([(cx, cy), (bx, by)], fill=220, width=max(3, int(radius * 0.06)))

    # Bilobed fan outline with authentic central cleft notch & wavy outer margin
    n_arc = 28
    pts = [(bx, by)]
    for i in range(n_arc + 1):
        u = -1.0 + 2.0 * i / n_arc  # -1..+1 across fan
        th = ang + u * spread_rad
        # Central bilobed notch dip at u=0 + subtle crenulate margin ripple
        notch = 1.0 - 0.24 * math.exp(-((u / 0.16) ** 2))
        ripple = 1.0 + 0.032 * math.sin(u * 19.0)
        r_here = radius * notch * ripple
        pts.append((bx + math.cos(th) * r_here, by + math.sin(th) * r_here))
    draw_c.polygon(pts, fill=(*base_rgb, 255))
    draw_h.polygon(pts, fill=180)

    # Golden autumn outer rim highlight band + radiating dichotomous veins
    pts_outer = [(bx + (x - bx) * 0.58, by + (y - by) * 0.58) for x, y in pts[1:]]
    if len(pts_outer) >= 3:
        rim_poly = pts[1:] + list(reversed(pts_outer))
        draw_c.polygon(rim_poly, fill=(*tip_gold_rgb, 155))
    for k in range(13):
        u = -0.90 + 1.80 * k / 12.0
        th = ang + u * spread_rad
        notch = 1.0 - 0.24 * math.exp(-((u / 0.16) ** 2))
        r_v = radius * 0.94 * notch
        vx, vy = bx + math.cos(th) * r_v, by + math.sin(th) * r_v
        draw_h.line([(bx, by), (vx, vy)], fill=218 if k % 2 == 0 else 198, width=2)


def ensure_botanical_sprig_textures() -> Dict[str, Dict[str, str]]:
    """Generates (if not cached) 3 high-detail 1024x1024 botanical twig-sprig PBR texture packs."""
    CUSTOM_TEX_DIR.mkdir(parents=True, exist_ok=True)
    packs: Dict[str, Dict[str, str]] = {}
    SS = 2048  # 2x supersampled raster canvas -> downsampled to crisp 1024x1024
    OUT_SZ = (1024, 1024)

    specs = [
        ("sprig_sophora", 101),
        ("sprig_ginkgo", 202),
        ("sprig_ash", 303),
    ]
    for name, seed in specs:
        bc_p = CUSTOM_TEX_DIR / f"T_GM_{name}_BC.png"
        op_p = CUSTOM_TEX_DIR / f"T_GM_{name}_OP.png"
        n_p = CUSTOM_TEX_DIR / f"T_GM_{name}_N.png"
        orm_p = CUSTOM_TEX_DIR / f"T_GM_{name}_ORM.png"

        if not (bc_p.exists() and op_p.exists() and n_p.exists() and orm_p.exists()):
            rng = random.Random(seed)
            canvas = Image.new("RGBA", (SS, SS), (58, 78, 36, 0))
            hmap = Image.new("L", (SS, SS), 0)
            dc = ImageDraw.Draw(canvas)
            dh = ImageDraw.Draw(hmap)

            # Main woody branchlet stem rising from bottom center (u=0.5, v=0.04 -> y=SS*0.96 in top-down PIL)
            stem_pts = [(SS * 0.50, SS * 0.97), (SS * 0.49, SS * 0.72), (SS * 0.51, SS * 0.44), (SS * 0.50, SS * 0.14)]
            for idx in range(len(stem_pts) - 1):
                w_st = int(20 - idx * 4)
                dc.line([stem_pts[idx], stem_pts[idx + 1]], fill=(84, 69, 52, 255), width=w_st)
                dh.line([stem_pts[idx], stem_pts[idx + 1]], fill=245, width=w_st)

            if name == "sprig_sophora":
                # Beijing Scholar Tree (国槐): 9 feathery pinnate compound leaf rachises radiating out
                rachis_configs = [
                    (0.86, -2.25, 620), (0.84, -0.88, 620),
                    (0.68, -2.40, 700), (0.66, -0.74, 700),
                    (0.50, -2.18, 680), (0.48, -0.96, 680),
                    (0.33, -2.02, 580), (0.32, -1.12, 580),
                    (0.20, -1.57, 540),
                ]
                for y_frac, r_ang, r_len in rachis_configs:
                    rx0 = SS * (0.50 + rng.uniform(-0.015, 0.015))
                    ry0 = SS * y_frac
                    rx1 = rx0 + math.cos(r_ang) * r_len
                    ry1 = ry0 + math.sin(r_ang) * r_len
                    dc.line([(rx0, ry0), (rx1, ry1)], fill=(96, 112, 54, 255), width=7)
                    dh.line([(rx0, ry0), (rx1, ry1)], fill=215, width=7)
                    n_pairs = 5
                    for pi in range(n_pairs):
                        tf = 0.16 + 0.74 * (pi / max(1, n_pairs - 1))
                        px = rx0 + (rx1 - rx0) * tf
                        py = ry0 + (ry1 - ry0) * tf
                        scale_f = math.sin(math.pi * (0.18 + 0.72 * tf))
                        lf_l = 175.0 * (0.72 + 0.42 * scale_f) * rng.uniform(0.90, 1.10)
                        lf_w = lf_l * 0.46
                        for sgn in (-1.0, 1.0):
                            l_ang = r_ang + sgn * rng.uniform(0.72, 1.02)
                            g_var = rng.randint(-14, 18)
                            gold_tip = 18 if tf > 0.65 else 0
                            col = (66 + g_var + gold_tip, 102 + g_var + gold_tip // 2, 42 + max(-8, g_var // 2), 255)
                            vcol = (94 + gold_tip, 130 + g_var // 2, 58, 255)
                            _draw_ovate_leaflet(dc, dh, px, py, l_ang, lf_l, lf_w, col, vcol, serrated=False)
                    # Terminal odd leaflet
                    _draw_ovate_leaflet(dc, dh, rx1, ry1, r_ang, 165.0, 76.0, (82, 118, 48, 255), (108, 142, 62, 255))

            elif name == "sprig_ginkgo":
                # Beijing Golden Ginkgo (银杏): airy branching twigs with crisp, sunlit golden-yellow bilobed fans & generous sky gaps!
                spurs = [
                    (0.86, -2.32, 520), (0.85, -0.82, 520),
                    (0.70, -2.44, 610), (0.69, -0.70, 610),
                    (0.54, -2.18, 620), (0.53, -0.96, 620),
                    (0.38, -1.98, 540), (0.37, -1.16, 540),
                    (0.22, -1.57, 460),
                ]
                for y_frac, s_ang, s_len in spurs:
                    sx0, sy0 = SS * 0.50, SS * y_frac
                    sx1, sy1 = sx0 + math.cos(s_ang) * s_len, sy0 + math.sin(s_ang) * s_len
                    dc.line([(sx0, sy0), (sx1, sy1)], fill=(104, 88, 66, 255), width=9)
                    dh.line([(sx0, sy0), (sx1, sy1)], fill=232, width=9)
                    for node_t in (0.34, 0.68, 1.0):
                        nx_p = sx0 + (sx1 - sx0) * node_t
                        ny_p = sy0 + (sy1 - sy0) * node_t
                        for fan_k in range(3):
                            f_ang = s_ang + (fan_k - 1.0) * 0.82 + rng.uniform(-0.18, 0.18)
                            rad = rng.uniform(102.0, 146.0)
                            autumn = rng.uniform(0.55, 1.0)
                            r_c = int(176 + 58 * autumn + rng.randint(-8, 10))
                            g_c = int(166 + 36 * autumn + rng.randint(-8, 10))
                            b_c = int(34 - 10 * autumn + rng.randint(-4, 6))
                            tip_c = (min(250, r_c + 22), min(228, g_c + 18), max(20, b_c - 4))
                            _draw_ginkgo_fan(dc, dh, nx_p, ny_p, f_ang, rad, rng.uniform(0.70, 0.88), (r_c, g_c, b_c), tip_c)

            else:
                # Beijing White-Wax Ash / Platanus (白蜡/阔叶): bold opposite compound leaves
                branches = [
                    (0.84, -2.30, 560), (0.83, -0.84, 560),
                    (0.64, -2.38, 640), (0.63, -0.76, 640),
                    (0.44, -2.10, 600), (0.43, -1.04, 600),
                    (0.26, -1.57, 520),
                ]
                for y_frac, b_ang, b_len in branches:
                    bx0, by0 = SS * 0.50, SS * y_frac
                    bx1, by1 = bx0 + math.cos(b_ang) * b_len, by0 + math.sin(b_ang) * b_len
                    dc.line([(bx0, by0), (bx1, by1)], fill=(86, 94, 52, 255), width=9)
                    dh.line([(bx0, by0), (bx1, by1)], fill=225, width=9)
                    for pi in range(3):
                        tf = 0.25 + 0.65 * (pi / 2.0)
                        px, py = bx0 + (bx1 - bx0) * tf, by0 + (by1 - by0) * tf
                        for sgn in (-1.0, 1.0):
                            l_ang = b_ang + sgn * rng.uniform(0.75, 0.98)
                            lf_l = rng.uniform(225.0, 290.0)
                            dv = rng.randint(-12, 16)
                            col = (62 + dv, 108 + dv, 46 + dv // 2, 255)
                            _draw_ovate_leaflet(dc, dh, px, py, l_ang, lf_l, lf_l * 0.50, col, (96, 138, 60, 255), serrated=True)
                    _draw_ovate_leaflet(dc, dh, bx1, by1, b_ang, 255.0, 126.0, (74, 120, 50, 255), (105, 148, 64, 255), serrated=True)

            # Downsample supersampled RGBA + sharpen crisp alpha mask + bleed RGB colors into transparent margins!
            rgba_1k = np.asarray(canvas.resize(OUT_SZ, Image.Resampling.LANCZOS), dtype=np.uint8).copy()
            alpha_raw = rgba_1k[:, :, 3].astype(np.float32)
            alpha_crisp = np.clip((alpha_raw - 96.0) * 2.8, 0.0, 255.0).astype(np.uint8)
            rgba_1k[:, :, 3] = alpha_crisp
            bled_rgba = _bleed_alpha_rgb(rgba_1k, iterations=10)
            Image.fromarray(bled_rgba, mode="RGBA").save(bc_p)
            Image.fromarray(alpha_crisp, mode="L").save(op_p)

            h_1k = np.asarray(hmap.filter(ImageFilter.GaussianBlur(radius=2.2)).resize(OUT_SZ, Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
            _height_to_normal_png(h_1k, strength=2.8).save(n_p)

            # ORM: R = AO (darker near twig base/center), G = Roughness (0.42 waxy blade, 0.78 woody stem), B = Metallic (0)
            yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32) / 1024.0
            rad_c = np.hypot(xx - 0.5, yy - 0.58)
            ao = np.clip(165.0 + 90.0 * rad_c + 25.0 * h_1k, 140.0, 255.0).astype(np.uint8)
            rough = np.clip(152.0 - 38.0 * h_1k, 102.0, 196.0).astype(np.uint8)
            met = np.zeros_like(ao)
            Image.fromarray(np.stack([ao, rough, met], axis=-1), mode="RGB").save(orm_p)

        packs[name] = {
            "bc_path": str(bc_p),
            "op_path": str(op_p),
            "nor_path": str(n_p),
            "orm_path": str(orm_p),
        }
    return packs


def _add_tapered_limb(
    verts: List[Tuple[float, float, float]],
    faces: List[Tuple[int, ...]],
    mats: List[int],
    uvs: List[Tuple[float, float]],
    pts: Sequence[Tuple[float, float, float]],
    radii: Sequence[float],
    n_sides: int,
    mat_lower: int,
    mat_upper: int,
    mat_band: int,
    whitewash_z: float = -1.0,
    buttress: float = 1.0,
) -> None:
    """Sweeps a multi-node curved branch/trunk with optional root buttress lobes and Beijing whitewash zone."""
    ring_uv_u = [k / n_sides for k in range(n_sides + 1)]
    rings_idx: List[List[int]] = []
    cum_v = 0.0

    for i, (px, py, pz) in enumerate(pts):
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(len(pts) - 1, i + 1)]
        tx, ty, tz = p_next[0] - p_prev[0], p_next[1] - p_prev[1], p_next[2] - p_prev[2]
        tl = max(1e-6, math.sqrt(tx * tx + ty * ty + tz * tz))
        tx, ty, tz = tx / tl, ty / tl, tz / tl
        horiz = math.hypot(tx, ty)
        if horiz > 1e-4:
            ux, uy, uz = -ty / horiz, tx / horiz, 0.0
        else:
            ux, uy, uz = 1.0, 0.0, 0.0
        vx = ty * uz - tz * uy
        vy = tz * ux - tx * uz
        vz = tx * uy - ty * ux

        if i > 0:
            cum_v += math.sqrt((px - pts[i - 1][0]) ** 2 + (py - pts[i - 1][1]) ** 2 + (pz - pts[i - 1][2]) ** 2)

        r_base = radii[i]
        flare = 1.0 + (buttress - 1.0) * max(0.0, 1.0 - max(0.0, pz) / 0.42) ** 2 if buttress > 1.01 and pz < 0.45 else 1.0
        ring_v: List[int] = []
        for k, (cs, sn) in enumerate(unit_ring(n_sides)):
            lobe = 1.0 + 0.14 * (flare - 1.0) * math.cos(5.0 * (2.0 * math.pi * k / n_sides)) if flare > 1.02 else 1.0
            rk = r_base * flare * lobe
            wx = px + (ux * cs + vx * sn) * rk
            wy = py + (uy * cs + vy * sn) * rk
            wz = pz + (uz * cs + vz * sn) * rk
            ring_v.append(len(verts))
            verts.append((wx, wy, wz))
        rings_idx.append((ring_v, cum_v, pz))

    for i in range(len(rings_idx) - 1):
        r0, v0, z0 = rings_idx[i]
        r1, v1, z1 = rings_idx[i + 1]
        z_mid = 0.5 * (z0 + z1)
        if whitewash_z > 0.0 and z_mid < whitewash_z - 0.04:
            m_seg = mat_lower
        elif whitewash_z > 0.0 and z_mid <= whitewash_z + 0.03:
            m_seg = mat_band
        else:
            m_seg = mat_upper
        circum = max(0.35, 2.0 * math.pi * radii[i])
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            faces.append((r0[k], r0[kn], r1[kn], r1[k]))
            mats.append(m_seg)
            u0 = ring_uv_u[k] * circum
            u1 = ring_uv_u[k + 1] * circum
            uvs.extend([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def _add_cambered_sprig_cluster(
    verts: List[Tuple[float, float, float]],
    faces: List[Tuple[int, ...]],
    mats: List[int],
    uvs: List[Tuple[float, float]],
    sprig_vert_mask: List[bool],
    base_pt: Tuple[float, float, float],
    dir_vec: Tuple[float, float, float],
    length: float,
    width: float,
    mat_sprig: int,
    rng: random.Random,
) -> None:
    """Adds a pair of 3D V-folded & arched botanical sprig meshes (8 quads = 16 tris) at a terminal twig."""
    dx, dy, dz = dir_vec
    dl = max(1e-5, math.sqrt(dx * dx + dy * dy + dz * dz))
    fx, fy, fz = dx / dl, dy / dl, dz / dl
    horiz = math.hypot(fx, fy)
    rx0, ry0, rz0 = (-fy / horiz, fx / horiz, 0.0) if horiz > 1e-4 else (1.0, 0.0, 0.0)
    ux0 = ry0 * fz - rz0 * fy
    uy0 = rz0 * fx - rx0 * fz
    uz0 = rx0 * fy - ry0 * fx

    # Two crossed/rolled 3D V-folded arched cards (never flat!) so every viewing angle has rich 3D volume
    for roll_deg, sc in ((rng.uniform(-16.0, 16.0), 1.0), (rng.uniform(56.0, 78.0), 0.88)):
        rl = math.radians(roll_deg)
        cr, sr = math.cos(rl), math.sin(rl)
        rx = rx0 * cr + ux0 * sr
        ry = ry0 * cr + uy0 * sr
        rz = rz0 * cr + uz0 * sr
        ux = -rx0 * sr + ux0 * cr
        uy = -ry0 * sr + uy0 * cr
        uz = -rz0 * sr + uz0 * cr

        L = length * sc
        hw = width * 0.5 * sc
        v_fold = hw * 0.26  # 3D V-trough fold depth

        # 3x3 grid along (u in [0, 0.5, 1.0], v in [0, 0.52, 1.0]) -> 4 quads with longitudinal arch & lateral V-fold!
        grid_idx = []
        for iv, tv in enumerate((0.0, 0.52, 1.0)):
            arch = L * 0.14 * math.sin(math.pi * tv) - L * 0.10 * (tv ** 2)
            fwd = tv * L
            row = []
            for iu, (tu, lat_s) in enumerate(((0.02, -1.0), (0.50, 0.0), (0.98, 1.0))):
                fold_z = abs(lat_s) * v_fold
                wx = base_pt[0] + fx * fwd + rx * (lat_s * hw) + ux * (arch + fold_z)
                wy = base_pt[1] + fy * fwd + ry * (lat_s * hw) + uy * (arch + fold_z)
                wz = base_pt[2] + fz * fwd + rz * (lat_s * hw) + uz * (arch + fold_z)
                row.append((len(verts), tu, tv))
                verts.append((wx, wy, wz))
                sprig_vert_mask.append(True)
            grid_idx.append(row)

        for iv in range(2):
            for iu in range(2):
                i00, u00, v00 = grid_idx[iv][iu]
                i10, u10, v10 = grid_idx[iv][iu + 1]
                i11, u11, v11 = grid_idx[iv + 1][iu + 1]
                i01, u01, v01 = grid_idx[iv + 1][iu]
                faces.append((i00, i10, i11, i01))
                mats.append(mat_sprig)
                uvs.extend([(u00, v00), (u10, v10), (u11, v11), (u01, v01)])


def _add_folded_3d_leaf_blade(
    verts: List[Tuple[float, float, float]],
    faces: List[Tuple[int, ...]],
    mats: List[int],
    uvs: List[Tuple[float, float]],
    sprig_vert_mask: List[bool],
    pos: Tuple[float, float, float],
    yaw: float,
    pitch: float,
    length: float,
    width: float,
    mat_leaf: int,
    is_fan: bool = False,
) -> None:
    """Adds an actual 3D polygonal folded leaf blade (for low close-up twigs & fallen tree-pit leaf litter)."""
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    fx, fy, fz = cy * cp, sy * cp, sp
    rx, ry = -sy, cy
    ux, uy, uz = -cy * sp, -sy * sp, cp

    def _pt(fwd: float, lat: float, up: float) -> int:
        idx = len(verts)
        verts.append((
            pos[0] + fx * fwd + rx * lat + ux * up,
            pos[1] + fy * fwd + ry * lat + uy * up,
            pos[2] + fz * fwd + uz * up,
        ))
        sprig_vert_mask.append(False)
        return idx

    b0 = _pt(0.0, 0.0, 0.0)
    if is_fan:
        m_mid = _pt(length * 0.62, 0.0, length * 0.05)
        l1 = _pt(length * 0.86, -width * 0.52, width * 0.14)
        l2 = _pt(length * 0.98, -width * 0.16, width * 0.08)
        r2 = _pt(length * 0.98, width * 0.16, width * 0.08)
        r1 = _pt(length * 0.86, width * 0.52, width * 0.14)
        for tri in ((b0, l1, l2), (b0, l2, m_mid), (b0, m_mid, r2), (b0, r2, r1)):
            faces.append(tri)
            mats.append(mat_leaf)
            uvs.extend([(0.5, 0.25), (0.35, 0.72), (0.65, 0.72)])
    else:
        mid = _pt(length * 0.48, 0.0, 0.0)
        lw = _pt(length * 0.44, -width * 0.5, width * 0.14)
        rw = _pt(length * 0.44, width * 0.5, width * 0.14)
        tip = _pt(length, 0.0, -length * 0.08)
        for tri in ((b0, lw, mid), (b0, mid, rw), (lw, tip, mid), (mid, tip, rw)):
            faces.append(tri)
            mats.append(mat_leaf)
            uvs.extend([(0.5, 0.3), (0.38, 0.65), (0.62, 0.65)])


def _build_single_tree_specimen(
    ir: DistrictIR,
    proto_id: str,
    label_zh: str,
    seed: int,
    height_m: float,
    crown_spread: float,
    is_ginkgo: bool,
    whitewash: bool,
    mat_bark: int,
    mat_white: int,
    mat_band: int,
    mat_sprig: int,
    mat_leaf3d: int,
) -> None:
    rng = random.Random(seed)
    verts: List[Tuple[float, float, float]] = []
    faces: List[Tuple[int, ...]] = []
    mats: List[int] = []
    uvs: List[Tuple[float, float]] = []

    # 1. Order 0 Trunk (root flare at z=0 -> clear trunk up to 3.2m..4.2m -> central leader in Ginkgo or sympodial crown in Sophora)
    r_trunk = height_m * (0.025 if is_ginkgo else 0.029)
    fork_z = height_m * (0.32 if is_ginkgo else 0.34)
    lean_x = rng.uniform(-0.18, 0.18)
    lean_y = rng.uniform(-0.18, 0.18)

    if is_ginkgo:
        top_z = height_m * 0.86
        z_stations = [-0.04, 0.22, 0.65, 1.11, 1.16, 1.55, 2.45, 3.60, 5.10, 6.70, 8.10, top_z]
        tr_pts = []
        tr_rad = []
        for z in z_stations:
            if z > top_z + 0.01:
                continue
            t = max(0.0, (z + 0.04) / (top_z + 0.04))
            wob = 0.10 * math.sin(t * 4.2 + seed)
            tr_pts.append((lean_x * t + wob, lean_y * t - wob * 0.6, z))
            tr_rad.append(r_trunk * ((1.0 - 0.84 * t) ** 0.85))
    else:
        top_fk = fork_z + 0.25
        z_stations = [-0.04, 0.22, 0.65, 1.11, 1.16, 1.65, 2.55, top_fk]
        tr_pts = []
        tr_rad = []
        for z in z_stations:
            if z > top_fk + 0.01:
                continue
            t = max(0.0, (z + 0.04) / (top_fk + 0.04))
            tr_pts.append((lean_x * t, lean_y * t, z))
            tr_rad.append(r_trunk * (1.0 - 0.32 * t))

    _add_tapered_limb(
        verts, faces, mats, uvs, tr_pts, tr_rad, n_sides=10,
        mat_lower=mat_white if whitewash else mat_bark,
        mat_upper=mat_bark,
        mat_band=mat_band,
        whitewash_z=1.16 if whitewash else -1.0,
        buttress=1.38,
    )

    terminal_shoots: List[Tuple[Tuple[float, float, float], Tuple[float, float, float], float]] = []

    def _grow_branch(
        p0: Tuple[float, float, float],
        dir0: Tuple[float, float, float],
        length: float,
        r0: float,
        order: int,
    ) -> None:
        n_seg = 5 if order == 1 else (4 if order == 2 else 3)
        pts = [p0]
        rads = [r0]
        dx, dy, dz = dir0
        dl = max(1e-5, math.sqrt(dx * dx + dy * dy + dz * dz))
        dx, dy, dz = dx / dl, dy / dl, dz / dl

        for s in range(1, n_seg + 1):
            tf = s / n_seg
            # Phototropism upward lift vs outer gravity droop
            grav = -0.08 * tf if not is_ginkgo else 0.04 * (1.0 - tf)
            jx = rng.uniform(-0.09, 0.09)
            jy = rng.uniform(-0.09, 0.09)
            jz = grav + rng.uniform(-0.05, 0.08)
            dx, dy, dz = dx + jx, dy + jy, dz + jz
            dl = max(1e-5, math.sqrt(dx * dx + dy * dy + dz * dz))
            dx, dy, dz = dx / dl, dy / dl, dz / dl
            step_l = length / n_seg
            nx_p = pts[-1][0] + dx * step_l
            ny_p = pts[-1][1] + dy * step_l
            nz_p = max(2.85 if order >= 3 else 2.2, pts[-1][2] + dz * step_l)
            pts.append((nx_p, ny_p, nz_p))
            rads.append(max(0.007, r0 * (1.0 - 0.72 * tf)))

        sides = 7 if order == 1 else (5 if order == 2 else 4)
        _add_tapered_limb(verts, faces, mats, uvs, pts, rads, sides, mat_bark, mat_bark, mat_band, whitewash_z=-1.0)

        if order < 3:
            n_kids = 3 if order == 1 else 3
            for k in range(n_kids):
                t_spawn = 0.42 + 0.56 * (k / max(1, n_kids - 1))
                idx_f = min(len(pts) - 1, max(1, int(round(t_spawn * n_seg))))
                sp_pt = pts[idx_f]
                az = math.atan2(dy, dx) + (1.0 if k % 2 == 0 else -1.0) * rng.uniform(0.42, 0.88) + rng.uniform(-0.2, 0.2)
                el = math.asin(max(-0.6, min(0.92, dz))) + rng.uniform(-0.22, 0.30)
                if sp_pt[2] < 3.65:
                    el = max(0.18, el)  # Municipal pruning clearance >= 3.45m!
                k_dir = (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))
                _grow_branch(sp_pt, k_dir, length * rng.uniform(0.58, 0.74), rads[idx_f] * 0.72, order + 1)
            # Continuation shoot
            terminal_shoots.append((pts[-1], (dx, dy, dz), length * 0.45))
        else:
            # Order-3 sub-branch spawns 3 Order-4 fine twigs + terminal foliar clusters!
            terminal_shoots.append((pts[-1], (dx, dy, dz), length))
            for sub_t in (0.48, 0.78):
                idx_s = min(len(pts) - 1, max(1, int(round(sub_t * n_seg))))
                sp_pt = pts[idx_s]
                for sgn in (-1.0, 1.0):
                    az = math.atan2(dy, dx) + sgn * rng.uniform(0.55, 0.95)
                    el = rng.uniform(-0.18, 0.42) if sp_pt[2] > 3.7 else rng.uniform(0.08, 0.45)
                    tw_dir = (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))
                    tw_len = rng.uniform(0.36, 0.62)
                    tw_end = (
                        sp_pt[0] + tw_dir[0] * tw_len,
                        sp_pt[1] + tw_dir[1] * tw_len,
                        max(3.15, sp_pt[2] + tw_dir[2] * tw_len),
                    )
                    _add_tapered_limb(verts, faces, mats, uvs, [sp_pt, tw_end], [0.014, 0.006], 3, mat_bark, mat_bark, mat_band)
                    terminal_shoots.append((tw_end, tw_dir, tw_len))

    # Spawn Order-1 Primary Boughs using golden-angle phyllotaxis (137.508 deg)
    golden = math.radians(137.508)
    az0 = rng.uniform(0.0, math.tau)
    if is_ginkgo:
        n_boughs = 13
        for bi in range(n_boughs):
            uf = bi / (n_boughs - 1)
            bz = fork_z + (height_m * 0.82 - fork_z) * uf
            bx = lean_x * (bz / height_m)
            by = lean_y * (bz / height_m)
            az = az0 + bi * golden + rng.uniform(-0.18, 0.18)
            el = rng.uniform(0.34, 0.68) + 0.18 * uf
            b_len = height_m * crown_spread * (0.44 - 0.24 * uf) * rng.uniform(0.88, 1.14)
            b_r = r_trunk * (0.44 - 0.22 * uf)
            _grow_branch((bx, by, bz), (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)), b_len, b_r, order=1)
        # Apical crown shoots
        for ak in range(4):
            az = az0 + ak * 1.57
            terminal_shoots.append(((lean_x, lean_y, height_m * 0.85), (math.cos(az) * 0.35, math.sin(az) * 0.35, 0.92), 0.7))
    else:
        n_boughs = 7
        for bi in range(n_boughs):
            az = az0 + 2.0 * math.pi * bi / n_boughs + rng.uniform(-0.22, 0.22)
            el = rng.uniform(0.38, 0.72) if bi < 5 else rng.uniform(0.75, 1.05)
            bz = fork_z - rng.uniform(0.0, 0.28)
            b_len = height_m * crown_spread * rng.uniform(0.42, 0.54)
            _grow_branch((lean_x, lean_y, bz), (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)), b_len, r_trunk * 0.54, order=1)

    # Track which vertices belong to canopy leaf sprigs for SpeedTree outward-dome normal blending!
    sprig_vert_mask = [False] * len(verts)

    sprig_base_l = 1.18 if is_ginkgo else 1.36
    sprig_base_w = 1.06 if is_ginkgo else 1.24
    for sp_pt, sp_dir, _slen in terminal_shoots:
        sc = rng.uniform(0.82, 1.24)
        _add_cambered_sprig_cluster(
            verts, faces, mats, uvs, sprig_vert_mask,
            sp_pt, sp_dir, sprig_base_l * sc, sprig_base_w * sc, mat_sprig, rng,
        )
        # Add actual 3D individual folded leaves on lower eye-level shoots (z < 4.5 m)
        if sp_pt[2] < 4.55 and rng.random() < 0.65:
            for _lf in range(3):
                lp = (
                    sp_pt[0] + rng.uniform(-0.25, 0.25),
                    sp_pt[1] + rng.uniform(-0.25, 0.25),
                    sp_pt[2] + rng.uniform(-0.22, 0.18),
                )
                _add_folded_3d_leaf_blade(
                    verts, faces, mats, uvs, sprig_vert_mask,
                    lp, rng.uniform(0, math.tau), rng.uniform(-0.6, 0.35),
                    0.095 if is_ginkgo else 0.085, 0.105 if is_ginkgo else 0.052,
                    mat_leaf3d, is_fan=is_ginkgo,
                )

    # Compute smooth normals for bark + SpeedTree outward-spherized volumetric normals for canopy sprigs!
    v_arr = np.asarray(verts, dtype=np.float32)
    vn = np.zeros_like(v_arr)
    for f in faces:
        p0, p1, p2 = v_arr[f[0]], v_arr[f[1]], v_arr[f[2]]
        fn = np.cross(p1 - p0, p2 - p0)
        for vi in f:
            vn[vi] += fn
    n_len = np.linalg.norm(vn, axis=1, keepdims=True)
    vn = np.where(n_len > 1e-8, vn / np.maximum(n_len, 1e-8), np.array([0.0, 0.0, 1.0], dtype=np.float32))

    mask_arr = np.asarray(sprig_vert_mask, dtype=bool)
    if mask_arr.any():
        crown_pts = v_arr[mask_arr]
        crown_center = np.array([
            float(crown_pts[:, 0].mean()),
            float(crown_pts[:, 1].mean()),
            float(fork_z + (height_m - fork_z) * 0.38),
        ], dtype=np.float32)
        dome = crown_pts - crown_center
        dome[:, 2] += height_m * 0.18  # Gentle skyward sunlight bias
        dl = np.linalg.norm(dome, axis=1, keepdims=True)
        dome = np.where(dl > 1e-6, dome / np.maximum(dl, 1e-6), np.array([0.0, 0.0, 1.0], dtype=np.float32))
        # Flip geometric normal if pointing inward so two-sided cards blend coherently outward
        geom_n = vn[mask_arr]
        dot_in = np.sum(geom_n * dome, axis=1, keepdims=True)
        geom_aligned = np.where(dot_in < 0.0, -geom_n, geom_n)
        blended = 0.64 * dome + 0.36 * geom_aligned
        bl = np.linalg.norm(blended, axis=1, keepdims=True)
        vn[mask_arr] = np.where(bl > 1e-6, blended / np.maximum(bl, 1e-6), dome)

    tb = ir.batch(f"植物学行道树_{label_zh}_{proto_id}", proto_id=proto_id)
    tb.mesh(verts, faces, mats, smooth=True, loop_uvs=uvs, vert_normals=vn)


def register_botanical_trees_and_pits(ir: DistrictIR) -> Dict[str, List[str]]:
    """Registers 9 botanical Beijing street/park tree specimens + cast-iron slotted tree pit grate prototype."""
    ir.category = "04_Prototypes"
    packs = ensure_botanical_sprig_textures()

    # Bark & Whitewash Materials (backed by Poly Haven CC0 bark scans!)
    m_bark_sophora = ir.mat("植被·国槐深裂树皮", "#746454", kind="bark_hackberry", rough=0.86, tile_m=0.58)
    m_bark_ginkgo = ir.mat("植被·银杏灰褐树皮", "#7e7264", kind="bark_zelkova", rough=0.82, tile_m=0.58)
    m_bark_platanus = ir.mat("植被·白蜡斑驳树皮", "#827868", kind="bark_platanus", rough=0.82, tile_m=0.65)
    m_whitewash = ir.mat("植被·北京行道树防虫涂白", "#ebe8df", kind="bark_hackberry", rough=0.90, tile_m=0.75)
    m_red_band = ir.mat("植被·树干涂白红箍线", "#c43b25", kind="paint", rough=0.68)

    # 3 Botanical Sprig Foliage Materials (Two-Sided Subsurface Translucency in both Cycles & UE 5.8!)
    def _sprig_mat(title: str, key: str, sss_rgb: Tuple[float, float, float]) -> int:
        pk = packs[key]
        return ir.mat(
            title,
            "#ffffff",
            kind="authored_foliage",
            rough=0.52,
            metal=0.0,
            tile_m=1.0,
            authored_uv=True,
            bc_path=pk["bc_path"],
            op_path=pk["op_path"],
            nor_path=pk["nor_path"],
            orm_path=pk["orm_path"],
            alpha_mode="MASK",
            alpha_cutoff=0.36,
            double_sided=True,
            sss_rgb=list(sss_rgb),
        )

    m_sprig_sophora = _sprig_mat("植被·国槐羽状复叶透光簇", "sprig_sophora", (0.36, 0.56, 0.16))
    m_sprig_ginkgo = _sprig_mat("植被·金秋银杏扇叶透光簇", "sprig_ginkgo", (0.88, 0.76, 0.14))
    m_sprig_ash = _sprig_mat("植被·白蜡翠绿阔叶透光簇", "sprig_ash", (0.34, 0.58, 0.18))

    m_leaf3d_green = ir.mat("植被·三维国槐真叶", "#4e7030", kind="foliage_3d", rough=0.48, sss_rgb=[0.38, 0.58, 0.16])
    m_leaf3d_gold = ir.mat("植被·三维金黄银杏落叶", "#c8a828", kind="foliage_3d", rough=0.46, sss_rgb=[0.78, 0.68, 0.15])
    m_leaf3d_chartreuse = ir.mat("植被·三维黄绿银杏叶", "#98a82c", kind="foliage_3d", rough=0.46, sss_rgb=[0.58, 0.64, 0.15])

    # 1. Cast-Iron Ventilated Beijing Tree Pit Grate (`bj_tree_pit_grate` & `bj_tree_pit_ginkgo`, matching st_03_dabeiyao.jpg!)
    m_grate_iron = ir.mat("市政·铸铁树池箅子", "#2c3034", kind="metal", rough=0.56, metal=0.76)
    m_pit_curb = ir.mat("市政·树池花岗岩平缘石", "#9e9b93", kind="stone", rough=0.62, tile_m=1.2)
    m_pit_soil = ir.mat("景观·树池落叶湿土", "#4a3f31", kind="leaf_soil", rough=0.92, tile_m=1.4)

    for pit_id, litter_mats, is_fan in (
        ("bj_tree_pit_sophora", [m_leaf3d_green, m_leaf3d_chartreuse], False),
        ("bj_tree_pit_ginkgo", [m_leaf3d_gold, m_leaf3d_chartreuse, m_leaf3d_gold], True),
    ):
        pit = ir.batch(f"北京铸铁树池箅子_{pit_id}", proto_id=pit_id)
        # Outer flush granite curb border (1.56 x 1.56 m, z=0..0.014 above sidewalk)
        for sgn in (-1.0, 1.0):
            pit.box((0.0, sgn * 0.73, 0.006), (1.56, 0.10, 0.024), m_pit_curb)
            pit.box((sgn * 0.73, 0.0, 0.006), (0.10, 1.36, 0.024), m_pit_curb)
        # Recessed dark leaf-mulch soil bed
        pit.box((0.0, 0.0, -0.012), (1.38, 1.38, 0.012), m_pit_soil)
        # Cast-iron outer frame + cross-ribs + central circular trunk collar + slotted ventilation bars!
        for sgn in (-1.0, 1.0):
            pit.box((0.0, sgn * 0.66, 0.004), (1.36, 0.04, 0.016), m_grate_iron)
            pit.box((sgn * 0.66, 0.0, 0.004), (0.04, 1.28, 0.016), m_grate_iron)
        pit.cylinder((0.0, 0.0, -0.002), (0.0, 0.0, 0.012), 0.30, m_grate_iron, segments=16)
        pit.cylinder((0.0, 0.0, 0.012), (0.0, 0.0, 0.014), 0.25, m_pit_soil, segments=16)
        # Slotted ventilation iron bars (11 longitudinal bars interrupted by trunk collar + diagonal ribs)
        for bx in np.linspace(-0.58, 0.58, 11):
            if abs(bx) > 0.30:
                pit.box((bx, 0.0, 0.004), (0.024, 1.28, 0.014), m_grate_iron)
            else:
                y_inner = math.sqrt(max(0.01, 0.30 * 0.30 - bx * bx))
                seg_l = 0.64 - y_inner
                if seg_l > 0.05:
                    for sgn in (-1.0, 1.0):
                        pit.box((bx, sgn * (y_inner + seg_l * 0.5), 0.004), (0.024, seg_l, 0.014), m_grate_iron)
        for by in (-0.44, 0.0, 0.44):
            if abs(by) > 0.28:
                pit.box((0.0, by, 0.003), (1.28, 0.026, 0.012), m_grate_iron)

        # Scattered fallen 3D autumn leaves resting on grate & adjacent sidewalk!
        p_rng = random.Random(pit_id)
        lv: List[Tuple[float, float, float]] = []
        lf: List[Tuple[int, ...]] = []
        lm: List[int] = []
        luv: List[Tuple[float, float]] = []
        lmask: List[bool] = []
        for _ in range(26 if is_fan else 16):
            ang = p_rng.uniform(0.0, math.tau)
            rad = p_rng.uniform(0.28, 1.05)
            lx, ly = math.cos(ang) * rad, math.sin(ang) * rad
            lz = 0.015 if (abs(lx) < 0.75 and abs(ly) < 0.75) else 0.006
            _add_folded_3d_leaf_blade(
                lv, lf, lm, luv, lmask,
                (lx, ly, lz), p_rng.uniform(0, math.tau), p_rng.uniform(-0.10, 0.14),
                0.088 if is_fan else 0.075, 0.095 if is_fan else 0.045,
                p_rng.choice(litter_mats), is_fan=is_fan,
            )
        pit.mesh(lv, lf, lm, smooth=False, loop_uvs=luv)

    # 2. Build 9 Distinct Botanical Tree Specimens (3 Sophora/国槐, 3 Ginkgo/银杏, 3 Ash-Platanus/白蜡)
    groups: Dict[str, List[str]] = {"sophora": [], "ginkgo": [], "ash": []}

    for idx, (h_m, sp) in enumerate(((10.8, 0.78), (12.2, 0.84), (9.6, 0.74))):
        pid = f"tree_sophora_v{idx + 1}"
        _build_single_tree_specimen(
            ir, pid, "国槐", 8100 + idx * 37, h_m, sp,
            is_ginkgo=False, whitewash=True,
            mat_bark=m_bark_sophora, mat_white=m_whitewash, mat_band=m_red_band,
            mat_sprig=m_sprig_sophora, mat_leaf3d=m_leaf3d_green,
        )
        groups["sophora"].append(pid)

    for idx, (h_m, sp) in enumerate(((10.4, 0.56), (11.8, 0.60), (9.2, 0.52))):
        pid = f"tree_ginkgo_v{idx + 1}"
        _build_single_tree_specimen(
            ir, pid, "金秋银杏", 8200 + idx * 41, h_m, sp,
            is_ginkgo=True, whitewash=True,
            mat_bark=m_bark_ginkgo, mat_white=m_whitewash, mat_band=m_red_band,
            mat_sprig=m_sprig_ginkgo, mat_leaf3d=m_leaf3d_gold,
        )
        groups["ginkgo"].append(pid)

    for idx, (h_m, sp) in enumerate(((10.2, 0.76), (11.6, 0.80), (9.0, 0.70))):
        pid = f"tree_ash_v{idx + 1}"
        _build_single_tree_specimen(
            ir, pid, "白蜡树", 8300 + idx * 53, h_m, sp,
            is_ginkgo=False, whitewash=(idx != 2),  # v3 natural bark for park lawns!
            mat_bark=m_bark_platanus, mat_white=m_whitewash, mat_band=m_red_band,
            mat_sprig=m_sprig_ash, mat_leaf3d=m_leaf3d_green,
        )
        groups["ash"].append(pid)

    return groups
