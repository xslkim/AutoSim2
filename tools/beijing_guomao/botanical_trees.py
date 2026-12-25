"""
GTA / SpeedTree-Grade Botanical Beijing Boulevard Trees, Overarching Cathedral Canopies,
Weeping Willows (`垂柳`), Sculpted Topiaries (`圆球黄杨`), Conical Cypresses & Cast-Iron Tree Pits (`botanical_trees.py` v3.0).

Upgrades over v2.2 based on `sv_12_jianguo_rd_east_wanda_corridor.png` & `sv_15_tonghui_river_qingfeng_park_willows.png`:
  1. Multi-knuckled, sinuous, wide-arching primary boughs (`8.5-11.5 m` overarching avenue canopy spread!)
     with organic branch-collar bulges at forks instead of straight pipe joints.
  2. Airy multi-tiered Beijing Golden Ginkgo (`银杏`) exposing pale crooked inner limbs & sunlit golden fans.
  3. Botanical Weeping Willow (`垂柳 Salix babylonica`, `tree_willow_v1..2`) with drooping 3D lime-green willow whip curtains!
  4. Sculpted spherical boxwood topiary (`bj_topiary_ball`), conical Beijing cypress (`bj_cypress_cone`),
     and wrought-iron clipped hedgerow planter (`bj_iron_hedge_planter`).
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


def _bleed_alpha_rgb(rgba: np.ndarray, iterations: int = 10) -> np.ndarray:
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


def _height_to_normal_png(height_f32: np.ndarray, strength: float = 2.8) -> Image.Image:
    gy, gx = np.gradient(height_f32)
    nx = -gx * strength
    ny = gy * strength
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
    n_steps = 14
    pts = []
    for side in (1.0, -1.0):
        rng_i = range(n_steps + 1) if side > 0 else range(n_steps, -1, -1)
        for i in rng_i:
            t = i / n_steps
            prof = math.sin(math.pi * (t ** 0.78)) * (1.0 - 0.18 * t)
            if serrated and 0 < i < n_steps:
                prof *= 1.0 + 0.08 * ((i % 2) * 2 - 1)
            px = cx + ca * (t * length) + nx * (side * width * 0.5 * prof)
            py = cy + sa * (t * length) + ny * (side * width * 0.5 * prof)
            pts.append((px, py))
    draw_c.polygon(pts, fill=fill_rgba)
    draw_h.polygon(pts, fill=185)
    tip_x, tip_y = cx + ca * (length * 0.93), cy + sa * (length * 0.93)
    draw_c.line([(cx, cy), (tip_x, tip_y)], fill=vein_rgba, width=max(2, int(width * 0.07)))
    draw_h.line([(cx, cy), (tip_x, tip_y)], fill=235, width=max(2, int(width * 0.08)))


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
    stalk_len = radius * 0.34
    bx, by = cx + ca * stalk_len, cy + sa * stalk_len
    draw_c.line([(cx, cy), (bx, by)], fill=(122, 118, 58, 255), width=max(3, int(radius * 0.055)))
    draw_h.line([(cx, cy), (bx, by)], fill=220, width=max(3, int(radius * 0.06)))

    n_arc = 26
    pts = [(bx, by)]
    for i in range(n_arc + 1):
        u = -1.0 + 2.0 * i / n_arc
        th = ang + u * spread_rad
        notch = 1.0 - 0.25 * math.exp(-((u / 0.16) ** 2))
        ripple = 1.0 + 0.032 * math.sin(u * 19.0)
        r_here = radius * notch * ripple
        pts.append((bx + math.cos(th) * r_here, by + math.sin(th) * r_here))
    draw_c.polygon(pts, fill=(*base_rgb, 255))
    draw_h.polygon(pts, fill=180)

    pts_outer = [(bx + (x - bx) * 0.56, by + (y - by) * 0.56) for x, y in pts[1:]]
    if len(pts_outer) >= 3:
        draw_c.polygon(pts[1:] + list(reversed(pts_outer)), fill=(*tip_gold_rgb, 165))
    for k in range(11):
        u = -0.88 + 1.76 * k / 10.0
        th = ang + u * spread_rad
        notch = 1.0 - 0.25 * math.exp(-((u / 0.16) ** 2))
        r_v = radius * 0.94 * notch
        draw_h.line([(bx, by), (bx + math.cos(th) * r_v, by + math.sin(th) * r_v)], fill=218 if k % 2 == 0 else 198, width=2)


def ensure_botanical_sprig_textures() -> Dict[str, Dict[str, str]]:
    """Generates 4 supersampled 1024x1024 botanical PBR texture packs (Sophora, Ginkgo, Ash, Weeping Willow)."""
    CUSTOM_TEX_DIR.mkdir(parents=True, exist_ok=True)
    packs: Dict[str, Dict[str, str]] = {}
    SS = 2048
    OUT_SZ = (1024, 1024)

    for name, seed in (("sprig_sophora", 101), ("sprig_ginkgo", 202), ("sprig_ash", 303), ("sprig_willow", 404)):
        bc_p = CUSTOM_TEX_DIR / f"T_GM_{name}_BC.png"
        op_p = CUSTOM_TEX_DIR / f"T_GM_{name}_OP.png"
        n_p = CUSTOM_TEX_DIR / f"T_GM_{name}_N.png"
        orm_p = CUSTOM_TEX_DIR / f"T_GM_{name}_ORM.png"

        if not (bc_p.exists() and op_p.exists() and n_p.exists() and orm_p.exists()):
            rng = random.Random(seed)
            bg_col = (180, 155, 36, 0) if name == "sprig_ginkgo" else (68, 98, 40, 0)
            canvas = Image.new("RGBA", (SS, SS), bg_col)
            hmap = Image.new("L", (SS, SS), 0)
            dc = ImageDraw.Draw(canvas)
            dh = ImageDraw.Draw(hmap)

            if name == "sprig_willow":
                # Weeping Willow Curtain (`垂柳柳丝帘`): 9 slender drooping green-gold whips hanging from top (y=0.03) down to y=0.97!
                for wi in range(9):
                    wx0 = SS * (0.09 + 0.82 * (wi / 8.0)) + rng.uniform(-35, 35)
                    pts_w = []
                    cur_x = wx0
                    n_nodes = 14
                    sway_phase = rng.uniform(0, math.tau)
                    for ni in range(n_nodes + 1):
                        tf = ni / n_nodes
                        cur_y = SS * (0.03 + 0.92 * tf)
                        cur_x = wx0 + math.sin(tf * 3.4 + sway_phase) * 52.0 * tf
                        pts_w.append((cur_x, cur_y))
                    for ni in range(n_nodes):
                        w_th = max(3, int(9 * (1.0 - 0.65 * (ni / n_nodes))))
                        dc.line([pts_w[ni], pts_w[ni + 1]], fill=(138, 148, 56, 255), width=w_th)
                        dh.line([pts_w[ni], pts_w[ni + 1]], fill=225, width=w_th)
                        # Alternate slender lanceolate willow leaves hanging downward along the whip!
                        px, py = pts_w[ni]
                        for sgn in (-1.0, 1.0):
                            if rng.random() < 0.88:
                                l_ang = math.pi * 0.5 + sgn * rng.uniform(0.24, 0.56) + rng.uniform(-0.08, 0.08)
                                lf_l = rng.uniform(145.0, 215.0) * (1.0 - 0.25 * (ni / n_nodes))
                                lf_w = lf_l * 0.17  # Classic narrow lanceolate Salix leaf!
                                gv = rng.randint(-12, 18)
                                col = (108 + gv, 158 + gv, 46 + max(-8, gv // 2), 255)
                                _draw_ovate_leaflet(dc, dh, px, py, l_ang, lf_l, lf_w, col, (148, 188, 68, 255))
            else:
                stem_pts = [(SS * 0.50, SS * 0.97), (SS * 0.49, SS * 0.72), (SS * 0.51, SS * 0.44), (SS * 0.50, SS * 0.14)]
                for idx in range(len(stem_pts) - 1):
                    w_st = int(20 - idx * 4)
                    dc.line([stem_pts[idx], stem_pts[idx + 1]], fill=(84, 69, 52, 255), width=w_st)
                    dh.line([stem_pts[idx], stem_pts[idx + 1]], fill=245, width=w_st)

                if name == "sprig_sophora":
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
                                col = (66 + g_var + gold_tip, 106 + g_var + gold_tip // 2, 42 + max(-8, g_var // 2), 255)
                                _draw_ovate_leaflet(dc, dh, px, py, l_ang, lf_l, lf_w, col, (98 + gold_tip, 136, 58, 255))
                        _draw_ovate_leaflet(dc, dh, rx1, ry1, r_ang, 165.0, 76.0, (82, 122, 48, 255), (108, 145, 62, 255))

                elif name == "sprig_ginkgo":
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
                                f_ang = s_ang + (fan_k - 1.0) * 0.84 + rng.uniform(-0.18, 0.18)
                                rad = rng.uniform(98.0, 142.0)
                                autumn = rng.uniform(0.60, 1.0)
                                r_c = int(186 + 54 * autumn + rng.randint(-8, 10))
                                g_c = int(170 + 36 * autumn + rng.randint(-8, 10))
                                b_c = int(30 - 8 * autumn + rng.randint(-4, 6))
                                tip_c = (min(252, r_c + 22), min(232, g_c + 18), max(18, b_c - 4))
                                _draw_ginkgo_fan(dc, dh, nx_p, ny_p, f_ang, rad, rng.uniform(0.70, 0.88), (r_c, g_c, b_c), tip_c)

                else:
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
                                lf_l = rng.uniform(225.0, 285.0)
                                dv = rng.randint(-12, 16)
                                col = (64 + dv, 112 + dv, 46 + dv // 2, 255)
                                _draw_ovate_leaflet(dc, dh, px, py, l_ang, lf_l, lf_l * 0.50, col, (96, 138, 60, 255), serrated=True)
                        _draw_ovate_leaflet(dc, dh, bx1, by1, b_ang, 250.0, 124.0, (76, 124, 50, 255), (105, 148, 64, 255), serrated=True)

            rgba_1k = np.asarray(canvas.resize(OUT_SZ, Image.Resampling.LANCZOS), dtype=np.uint8).copy()
            alpha_raw = rgba_1k[:, :, 3].astype(np.float32)
            alpha_crisp = np.clip((alpha_raw - 88.0) * 2.9, 0.0, 255.0).astype(np.uint8)
            rgba_1k[:, :, 3] = alpha_crisp
            bled_rgba = _bleed_alpha_rgb(rgba_1k, iterations=10)
            Image.fromarray(bled_rgba, mode="RGBA").save(bc_p)
            Image.fromarray(alpha_crisp, mode="L").save(op_p)

            h_1k = np.asarray(hmap.filter(ImageFilter.GaussianBlur(radius=2.0)).resize(OUT_SZ, Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
            _height_to_normal_png(h_1k, strength=2.8).save(n_p)

            yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32) / 1024.0
            rad_c = np.hypot(xx - 0.5, yy - 0.55)
            ao = np.clip(172.0 + 84.0 * rad_c + 22.0 * h_1k, 148.0, 255.0).astype(np.uint8)
            rough = np.clip(146.0 - 36.0 * h_1k, 98.0, 192.0).astype(np.uint8)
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
    collar_flare: float = 1.0,
) -> None:
    ring_uv_u = [k / n_sides for k in range(n_sides + 1)]
    rings_idx = []
    cum_v = 0.0

    for i, (px, py, pz) in enumerate(pts):
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(len(pts) - 1, i + 1)]
        tx, ty, tz = p_next[0] - p_prev[0], p_next[1] - p_prev[1], p_next[2] - p_prev[2]
        tl = max(1e-6, math.sqrt(tx * tx + ty * ty + tz * tz))
        tx, ty, tz = tx / tl, ty / tl, tz / tl
        horiz = math.hypot(tx, ty)
        ux, uy, uz = (-ty / horiz, tx / horiz, 0.0) if horiz > 1e-4 else (1.0, 0.0, 0.0)
        vx = ty * uz - tz * uy
        vy = tz * ux - tx * uz
        vz = tx * uy - ty * ux

        if i > 0:
            cum_v += math.sqrt((px - pts[i - 1][0]) ** 2 + (py - pts[i - 1][1]) ** 2 + (pz - pts[i - 1][2]) ** 2)

        r_base = radii[i]
        if i == 0 and collar_flare > 1.01:
            r_base *= collar_flare
        flare = 1.0 + (buttress - 1.0) * max(0.0, 1.0 - max(0.0, pz) / 0.44) ** 2 if buttress > 1.01 and pz < 0.46 else 1.0
        ring_v: List[int] = []
        for k, (cs, sn) in enumerate(unit_ring(n_sides)):
            lobe = 1.0 + 0.16 * (flare - 1.0) * math.cos(5.0 * (2.0 * math.pi * k / n_sides)) if flare > 1.02 else 1.0
            rk = r_base * flare * lobe
            ring_v.append(len(verts))
            verts.append((px + (ux * cs + vx * sn) * rk, py + (uy * cs + vy * sn) * rk, pz + (uz * cs + vz * sn) * rk))
        rings_idx.append((ring_v, cum_v, pz))

    for i in range(len(rings_idx) - 1):
        r0, v0, z0 = rings_idx[i]
        r1, v1, z1 = rings_idx[i + 1]
        z_mid = 0.5 * (z0 + z1)
        if whitewash_z > 0.0 and z_mid < whitewash_z - 0.035:
            m_seg = mat_lower
        elif whitewash_z > 0.0 and z_mid <= whitewash_z + 0.035:
            m_seg = mat_band
        else:
            m_seg = mat_upper
        circum = max(0.35, 2.0 * math.pi * radii[i])
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            faces.append((r0[k], r0[kn], r1[kn], r1[k]))
            mats.append(m_seg)
            u0, u1 = ring_uv_u[k] * circum, ring_uv_u[k + 1] * circum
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
    dx, dy, dz = dir_vec
    dl = max(1e-5, math.sqrt(dx * dx + dy * dy + dz * dz))
    fx, fy, fz = dx / dl, dy / dl, dz / dl
    horiz = math.hypot(fx, fy)
    rx0, ry0, rz0 = (-fy / horiz, fx / horiz, 0.0) if horiz > 1e-4 else (1.0, 0.0, 0.0)
    ux0, uy0, uz0 = ry0 * fz - rz0 * fy, rz0 * fx - rx0 * fz, rx0 * fy - ry0 * fx

    for roll_deg, sc in ((rng.uniform(-16.0, 16.0), 1.0), (rng.uniform(56.0, 78.0), 0.88)):
        rl = math.radians(roll_deg)
        cr, sr = math.cos(rl), math.sin(rl)
        rx, ry, rz = rx0 * cr + ux0 * sr, ry0 * cr + uy0 * sr, rz0 * cr + uz0 * sr
        ux, uy, uz = -rx0 * sr + ux0 * cr, -ry0 * sr + uy0 * cr, -rz0 * sr + uz0 * cr

        L = length * sc
        hw = width * 0.5 * sc
        v_fold = hw * 0.25
        grid_idx = []
        for tv in (0.0, 0.52, 1.0):
            arch = L * 0.14 * math.sin(math.pi * tv) - L * 0.10 * (tv ** 2)
            fwd = tv * L
            row = []
            for tu, lat_s in ((0.02, -1.0), (0.50, 0.0), (0.98, 1.0)):
                fold_z = abs(lat_s) * v_fold
                row.append((len(verts), tu, tv))
                verts.append((
                    base_pt[0] + fx * fwd + rx * (lat_s * hw) + ux * (arch + fold_z),
                    base_pt[1] + fy * fwd + ry * (lat_s * hw) + uy * (arch + fold_z),
                    base_pt[2] + fz * fwd + rz * (lat_s * hw) + uz * (arch + fold_z),
                ))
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


def _add_willow_curtain(
    verts: List[Tuple[float, float, float]],
    faces: List[Tuple[int, ...]],
    mats: List[int],
    uvs: List[Tuple[float, float]],
    sprig_vert_mask: List[bool],
    top_pt: Tuple[float, float, float],
    yaw: float,
    drop_len: float,
    width: float,
    mat_willow: int,
    rng: random.Random,
) -> None:
    """Adds a 3D curved cross-pair of hanging Weeping Willow whip curtains (`垂柳柳帘`, 2.4-3.2m vertical drop!)."""
    for delta_yaw, sc in ((0.0, 1.0), (1.12, 0.90)):
        ang = yaw + delta_yaw
        rx, ry = math.cos(ang), math.sin(ang)
        nx, ny = -ry, rx
        hw = width * 0.5 * sc
        H_drop = drop_len * sc
        # Note: in `sprig_willow`, top of whip is PIL y=0.03 -> OpenGL bottom-left UV v=0.97; bottom tip is v=0.03!
        grid = []
        for iv, (tf, v_uv) in enumerate(((0.0, 0.98), (0.45, 0.54), (1.0, 0.02))):
            sway = 0.22 * (tf ** 1.6)
            zc = max(0.85, top_pt[2] - H_drop * tf)
            row = []
            for tu, lat_s in ((0.02, -1.0), (0.50, 0.0), (0.98, 1.0)):
                camber = (1.0 - abs(lat_s)) * 0.16
                row.append((len(verts), tu, v_uv))
                verts.append((
                    top_pt[0] + rx * (lat_s * hw) + nx * (sway + camber),
                    top_pt[1] + ry * (lat_s * hw) + ny * (sway + camber),
                    zc,
                ))
                sprig_vert_mask.append(True)
            grid.append(row)
        for iv in range(2):
            for iu in range(2):
                i00, u00, v00 = grid[iv][iu]
                i10, u10, v10 = grid[iv][iu + 1]
                i11, u11, v11 = grid[iv + 1][iu + 1]
                i01, u01, v01 = grid[iv + 1][iu]
                faces.append((i00, i10, i11, i01))
                mats.append(mat_willow)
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
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    fx, fy, fz = cy * cp, sy * cp, sp
    rx, ry = -sy, cy
    ux, uy, uz = -cy * sp, -sy * sp, cp

    def _pt(fwd: float, lat: float, up: float) -> int:
        idx = len(verts)
        verts.append((pos[0] + fx * fwd + rx * lat + ux * up, pos[1] + fy * fwd + ry * lat + uy * up, pos[2] + fz * fwd + uz * up))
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
    species: str,  # 'sophora' | 'ginkgo' | 'ash' | 'willow'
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

    is_ginkgo = species == "ginkgo"
    is_willow = species == "willow"

    r_trunk = height_m * (0.024 if is_ginkgo else (0.032 if is_willow else 0.029))
    fork_z = height_m * (0.28 if is_willow else (0.30 if is_ginkgo else 0.29))
    lean_x = rng.uniform(-0.34, 0.34) * (1.5 if is_willow else 1.0)
    lean_y = rng.uniform(-0.34, 0.34) * (1.5 if is_willow else 1.0)

    if is_ginkgo:
        top_z = height_m * 0.86
        z_stations = [-0.04, 0.22, 0.65, 1.11, 1.16, 1.55, 2.45, 3.60, 5.10, 6.70, 8.10, top_z]
        tr_pts, tr_rad = [], []
        for z in z_stations:
            if z > top_z + 0.01:
                continue
            t = max(0.0, (z + 0.04) / (top_z + 0.04))
            wob = 0.16 * math.sin(t * 4.8 + seed)
            tr_pts.append((lean_x * t + wob, lean_y * t - wob * 0.7, z))
            tr_rad.append(r_trunk * ((1.0 - 0.82 * t) ** 0.85))
    else:
        top_fk = fork_z + 0.18
        z_stations = [-0.04, 0.22, 0.65, 1.11, 1.16, 1.65, 2.35, top_fk]
        tr_pts, tr_rad = [], []
        for z in z_stations:
            if z > top_fk + 0.01:
                continue
            t = max(0.0, (z + 0.04) / (top_fk + 0.04))
            curve = 0.12 * math.sin(t * math.pi)
            tr_pts.append((lean_x * (t ** 1.15) + curve, lean_y * (t ** 1.15) - curve * 0.6, z))
            tr_rad.append(r_trunk * (1.0 - 0.24 * t))

    _add_tapered_limb(
        verts, faces, mats, uvs, tr_pts, tr_rad, n_sides=12,
        mat_lower=mat_white if whitewash else mat_bark,
        mat_upper=mat_bark,
        mat_band=mat_band,
        whitewash_z=1.135 if whitewash else -1.0,
        buttress=1.42,
    )

    terminal_shoots: List[Tuple[Tuple[float, float, float], Tuple[float, float, float], float]] = []

    def _grow_branch(p0: Tuple[float, float, float], dir0: Tuple[float, float, float], length: float, r0: float, order: int) -> None:
        # 7 curved segments on primary boughs so limbs weave organically like real Sophora in sv_12!
        n_seg = 7 if order == 1 else (5 if order == 2 else 3)
        pts = [p0]
        rads = [r0]
        dx, dy, dz = dir0
        dl = max(1e-5, math.sqrt(dx * dx + dy * dy + dz * dz))
        dx, dy, dz = dx / dl, dy / dl, dz / dl

        for s in range(1, n_seg + 1):
            tf = s / n_seg
            if is_willow:
                grav = -0.22 * tf if order >= 2 else (0.06 - 0.18 * tf)
            elif is_ginkgo:
                grav = 0.05 * (1.0 - tf) - 0.03 * tf
            else:
                # Overarching cathedral avenue arch (rises first, then sweeps wide & horizontal over road/sidewalk!)
                grav = 0.06 * (1.0 - tf) - 0.13 * (tf ** 1.4)
            jx = rng.uniform(-0.14, 0.14)
            jy = rng.uniform(-0.14, 0.14)
            jz = grav + rng.uniform(-0.06, 0.09)
            dx, dy, dz = dx + jx, dy + jy, dz + jz
            dl = max(1e-5, math.sqrt(dx * dx + dy * dy + dz * dz))
            dx, dy, dz = dx / dl, dy / dl, dz / dl
            step_l = length / n_seg
            min_z = 2.65 if is_willow else (3.35 if order >= 2 else 2.25)
            pts.append((pts[-1][0] + dx * step_l, pts[-1][1] + dy * step_l, max(min_z, pts[-1][2] + dz * step_l)))
            rads.append(max(0.008, r0 * (1.0 - 0.70 * tf)))

        sides = 8 if order == 1 else (5 if order == 2 else 4)
        _add_tapered_limb(
            verts, faces, mats, uvs, pts, rads, sides, mat_bark, mat_bark, mat_band,
            whitewash_z=-1.0, collar_flare=1.22 if order <= 2 else 1.08,
        )

        if order < 3:
            n_kids = 3
            for k in range(n_kids):
                t_spawn = 0.36 + 0.60 * (k / max(1, n_kids - 1))
                idx_f = min(len(pts) - 1, max(1, int(round(t_spawn * n_seg))))
                sp_pt = pts[idx_f]
                az = math.atan2(dy, dx) + (1.0 if k % 2 == 0 else -1.0) * rng.uniform(0.45, 0.92) + rng.uniform(-0.22, 0.22)
                el = math.asin(max(-0.65, min(0.92, dz))) + rng.uniform(-0.24, 0.28)
                if not is_willow and sp_pt[2] < 3.75:
                    el = max(0.20, el)
                _grow_branch(sp_pt, (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)), length * rng.uniform(0.56, 0.74), rads[idx_f] * 0.72, order + 1)
            terminal_shoots.append((pts[-1], (dx, dy, dz), length * 0.45))
        else:
            terminal_shoots.append((pts[-1], (dx, dy, dz), length))
            for sub_t in (0.48, 0.80):
                idx_s = min(len(pts) - 1, max(1, int(round(sub_t * n_seg))))
                sp_pt = pts[idx_s]
                for sgn in (-1.0, 1.0):
                    az = math.atan2(dy, dx) + sgn * rng.uniform(0.55, 0.95)
                    el = rng.uniform(-0.35, 0.15) if is_willow else (rng.uniform(-0.18, 0.42) if sp_pt[2] > 3.75 else rng.uniform(0.10, 0.45))
                    tw_dir = (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))
                    tw_len = rng.uniform(0.38, 0.66)
                    tw_end = (sp_pt[0] + tw_dir[0] * tw_len, sp_pt[1] + tw_dir[1] * tw_len, max(2.7 if is_willow else 3.25, sp_pt[2] + tw_dir[2] * tw_len))
                    _add_tapered_limb(verts, faces, mats, uvs, [sp_pt, tw_end], [0.015, 0.006], 3, mat_bark, mat_bark, mat_band)
                    terminal_shoots.append((tw_end, tw_dir, tw_len))

    golden = math.radians(137.508)
    az0 = rng.uniform(0.0, math.tau)
    trunk_head = tr_pts[-1]

    if is_ginkgo:
        # Distinct tiered open whorls so internal pale limbs & sky gaps show clearly!
        n_boughs = 11
        for bi in range(n_boughs):
            uf = bi / (n_boughs - 1)
            bz = fork_z + (height_m * 0.83 - fork_z) * uf
            t_tr = bz / height_m
            bx, by = lean_x * t_tr, lean_y * t_tr
            az = az0 + bi * golden + rng.uniform(-0.22, 0.22)
            el = rng.uniform(0.26, 0.56) + 0.22 * uf
            b_len = height_m * crown_spread * (0.48 - 0.25 * uf) * rng.uniform(0.86, 1.18)
            _grow_branch((bx, by, bz), (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)), b_len, r_trunk * (0.44 - 0.22 * uf), order=1)
        for ak in range(3):
            az = az0 + ak * 2.09
            terminal_shoots.append(((lean_x * 0.85, lean_y * 0.85, height_m * 0.86), (math.cos(az) * 0.35, math.sin(az) * 0.35, 0.92), 0.7))
    else:
        # Staggered multi-stem fork (2-3 thick primary stems splitting at slightly offset heights, then arching wide!)
        n_boughs = 6 if is_willow else 7
        for bi in range(n_boughs):
            az = az0 + 2.0 * math.pi * bi / n_boughs + rng.uniform(-0.28, 0.28)
            el = rng.uniform(0.28, 0.58) if bi < 5 else rng.uniform(0.68, 0.96)
            stagger_z = trunk_head[2] - rng.uniform(0.0, 0.42)
            t_st = stagger_z / max(1.0, trunk_head[2])
            sp_origin = (trunk_head[0] * t_st, trunk_head[1] * t_st, stagger_z)
            b_len = height_m * crown_spread * rng.uniform(0.46, 0.58)
            _grow_branch(sp_origin, (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)), b_len, r_trunk * rng.uniform(0.50, 0.64), order=1)

    sprig_vert_mask = [False] * len(verts)
    if is_willow:
        for sp_pt, sp_dir, _slen in terminal_shoots:
            if sp_pt[2] >= 2.6:
                _add_willow_curtain(
                    verts, faces, mats, uvs, sprig_vert_mask,
                    sp_pt, math.atan2(sp_dir[1], sp_dir[0]),
                    drop_len=rng.uniform(2.25, 3.15), width=rng.uniform(1.35, 1.85),
                    mat_willow=mat_sprig, rng=rng,
                )
    else:
        sprig_base_l = 1.12 if is_ginkgo else 1.46
        sprig_base_w = 1.02 if is_ginkgo else 1.34
        for sp_pt, sp_dir, _slen in terminal_shoots:
            if is_ginkgo and rng.random() < 0.14:
                continue  # Airy natural sky pockets inside Ginkgo tiers!
            sc = rng.uniform(0.84, 1.26)
            _add_cambered_sprig_cluster(
                verts, faces, mats, uvs, sprig_vert_mask,
                sp_pt, sp_dir, sprig_base_l * sc, sprig_base_w * sc, mat_sprig, rng,
            )
            if sp_pt[2] < 4.55 and rng.random() < 0.55:
                for _lf in range(2):
                    lp = (sp_pt[0] + rng.uniform(-0.25, 0.25), sp_pt[1] + rng.uniform(-0.25, 0.25), sp_pt[2] + rng.uniform(-0.22, 0.18))
                    _add_folded_3d_leaf_blade(
                        verts, faces, mats, uvs, sprig_vert_mask,
                        lp, rng.uniform(0, math.tau), rng.uniform(-0.6, 0.35),
                        0.092 if is_ginkgo else 0.085, 0.102 if is_ginkgo else 0.052,
                        mat_leaf3d, is_fan=is_ginkgo,
                    )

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
        crown_center = np.array([float(crown_pts[:, 0].mean()), float(crown_pts[:, 1].mean()), float(fork_z + (height_m - fork_z) * 0.36)], dtype=np.float32)
        dome = crown_pts - crown_center
        dome[:, 2] += height_m * 0.20
        dl = np.linalg.norm(dome, axis=1, keepdims=True)
        dome = np.where(dl > 1e-6, dome / np.maximum(dl, 1e-6), np.array([0.0, 0.0, 1.0], dtype=np.float32))
        geom_n = vn[mask_arr]
        geom_aligned = np.where(np.sum(geom_n * dome, axis=1, keepdims=True) < 0.0, -geom_n, geom_n)
        blended = 0.66 * dome + 0.34 * geom_aligned
        bl = np.linalg.norm(blended, axis=1, keepdims=True)
        vn[mask_arr] = np.where(bl > 1e-6, blended / np.maximum(bl, 1e-6), dome)

    tb = ir.batch(f"植物学树木_{label_zh}_{proto_id}", proto_id=proto_id)
    tb.mesh(verts, faces, mats, smooth=True, loop_uvs=uvs, vert_normals=vn)


def _build_topiary_cypress_and_hedges(
    ir: DistrictIR,
    m_sprig_ash: int,
    m_bark: int,
    m_iron: int,
    m_hedge: int,
    m_cypress: int,
) -> None:
    """Builds sculpted spherical boxwood topiary (`sv_11` & `sv_15`), conical Beijing cypress (`sv_15`), and iron-fenced hedge planters (`sv_12`)."""
    rng = random.Random(8801)

    # 1. Sculpted Spherical Boxwood Topiary (`bj_topiary_ball`, D=1.18m, covered with real alpha-cutout leaf sprigs so silhouette is leafy, NEVER a smooth ball!)
    tp = ir.batch("修剪球形黄杨灌木_TopiaryBall", proto_id="bj_topiary_ball")
    tp.cylinder((0, 0, -0.02), (0, 0, 0.45), 0.07, m_bark, segments=8, r2=0.04)
    # Inner dark foliage core + 34 outward-Layered 3D leaf-sprig cards!
    v_t: List[Tuple[float, float, float]] = []
    f_t: List[Tuple[int, ...]] = []
    m_t: List[int] = []
    uv_t: List[Tuple[float, float]] = []
    mask_t: List[bool] = []
    golden = math.radians(137.508)
    for k in range(32):
        uf = (k + 0.5) / 32.0
        phi = math.acos(1.0 - 1.55 * uf)  # upper & side hemisphere
        th = k * golden
        dx, dy, dz = math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)
        base = (dx * 0.28, dy * 0.28, 0.56 + dz * 0.26)
        _add_cambered_sprig_cluster(v_t, f_t, m_t, uv_t, mask_t, base, (dx, dy, max(0.05, dz)), 0.48, 0.46, m_sprig_ash, rng)
    tp.mesh(v_t, f_t, m_t, smooth=True, loop_uvs=uv_t)

    # 2. Conical Beijing Juniper / Cypress Tree (`bj_cypress_cone`, H=5.6m, `sv_15` Qingfeng Park embankment!)
    cy = ir.batch("北京桧柏圆柏_CypressCone", proto_id="bj_cypress_cone")
    cy.cylinder((0, 0, -0.04), (0, 0, 4.8), 0.14, m_bark, segments=8, r2=0.03)
    for tier_i in range(9):
        tf = tier_i / 8.0
        z0 = 0.55 + tf * 4.35
        r_cone = 1.08 * (1.0 - 0.80 * tf)
        cy.cylinder((0, 0, z0), (0, 0, z0 + 0.75), r_cone, m_cypress, segments=10, r2=r_cone * 0.45)

    # 3. Black Wrought-Iron Fenced Evergreen Hedge Planter Bay (`bj_iron_hedge_planter`, 3.6m bay, `sv_12` Jianguo Rd!)
    hp = ir.batch("铁艺围栏冬青绿篱带_IronHedgePlanter", proto_id="bj_iron_hedge_planter")
    hp.box((0.0, 0.0, 0.34), (3.52, 1.05, 0.68), m_hedge)
    for sgn_y in (-0.56, 0.56):
        hp.box((0.0, sgn_y, 0.52), (3.58, 0.025, 0.025), m_iron)
        hp.box((0.0, sgn_y, 0.12), (3.58, 0.025, 0.025), m_iron)
        for px in np.linspace(-1.75, 1.75, 15):
            hp.cylinder((float(px), sgn_y, 0.0), (float(px), sgn_y, 0.56), 0.010, m_iron, segments=5)


def register_botanical_trees_and_pits(ir: DistrictIR) -> Dict[str, List[str]]:
    """Registers 11 botanical Beijing street/park/riverside tree specimens + topiary/cypress/hedge + cast-iron tree pits."""
    ir.category = "04_Prototypes"
    packs = ensure_botanical_sprig_textures()

    m_bark_sophora = ir.mat("植被·国槐深裂树皮", "#786856", kind="bark_hackberry", rough=0.86, tile_m=0.52)
    m_bark_ginkgo = ir.mat("植被·银杏灰白树皮", "#8a7e70", kind="bark_zelkova", rough=0.82, tile_m=0.55)
    m_bark_platanus = ir.mat("植被·法桐白蜡斑驳树皮", "#887e6e", kind="bark_platanus", rough=0.82, tile_m=0.60)
    m_whitewash = ir.mat("植被·北京行道树防虫涂白", "#ece9e0", kind="bark_hackberry", rough=0.90, tile_m=0.65)
    m_red_band = ir.mat("植被·树干涂白4cm红箍线", "#c83b24", kind="paint", rough=0.65)
    m_iron = ir.mat("市政·铸铁树池与铁艺黑栏", "#282c30", kind="metal", rough=0.52, metal=0.76)
    m_hedge = ir.mat("景观·修剪小叶黄杨绿篱", "#3d5c24", kind="grass", rough=0.80, tile_m=1.4)
    m_cypress = ir.mat("景观·苍翠桧柏针叶", "#284622", kind="grass", rough=0.84, tile_m=1.2)

    def _sprig_mat(title: str, key: str, sss_rgb: Tuple[float, float, float]) -> int:
        pk = packs[key]
        return ir.mat(
            title,
            "#ffffff",
            kind="authored_foliage",
            rough=0.48,
            metal=0.0,
            tile_m=1.0,
            authored_uv=True,
            bc_path=pk["bc_path"],
            op_path=pk["op_path"],
            nor_path=pk["nor_path"],
            orm_path=pk["orm_path"],
            alpha_mode="MASK",
            alpha_cutoff=0.35,
            double_sided=True,
            sss_rgb=list(sss_rgb),
        )

    m_sprig_sophora = _sprig_mat("植被·国槐羽状复叶透光簇", "sprig_sophora", (0.40, 0.62, 0.16))
    m_sprig_ginkgo = _sprig_mat("植被·金秋银杏扇叶透光簇", "sprig_ginkgo", (0.94, 0.80, 0.14))
    m_sprig_ash = _sprig_mat("植被·白蜡翠绿阔叶透光簇", "sprig_ash", (0.38, 0.64, 0.18))
    m_sprig_willow = _sprig_mat("植被·通惠河春翠垂柳柳帘", "sprig_willow", (0.52, 0.74, 0.18))

    m_leaf3d_green = ir.mat("植被·三维国槐真叶", "#4e7430", kind="foliage_3d", rough=0.46, sss_rgb=[0.40, 0.62, 0.16])
    m_leaf3d_gold = ir.mat("植被·三维金黄银杏落叶", "#dfa822", kind="foliage_3d", rough=0.44, sss_rgb=[0.88, 0.74, 0.14])
    m_leaf3d_chartreuse = ir.mat("植被·三维黄绿银杏叶", "#a8b428", kind="foliage_3d", rough=0.44, sss_rgb=[0.64, 0.70, 0.15])

    _build_topiary_cypress_and_hedges(ir, m_sprig_ash, m_bark_sophora, m_iron, m_hedge, m_cypress)

    # Cast-Iron Ventilated Beijing Tree Pit Grates (`bj_tree_pit_sophora` & `bj_tree_pit_ginkgo`)
    m_pit_curb = ir.mat("市政·树池花岗岩倒角缘石", "#9e9b93", kind="stone", rough=0.60, tile_m=1.2)
    m_pit_soil = ir.mat("景观·树池落叶湿土", "#483d2f", kind="leaf_soil", rough=0.92, tile_m=1.4)

    for pit_id, litter_mats, is_fan in (
        ("bj_tree_pit_sophora", [m_leaf3d_green, m_leaf3d_chartreuse], False),
        ("bj_tree_pit_ginkgo", [m_leaf3d_gold, m_leaf3d_chartreuse, m_leaf3d_gold], True),
    ):
        pit = ir.batch(f"北京铸铁树池箅子_{pit_id}", proto_id=pit_id)
        for sgn in (-1.0, 1.0):
            pit.box((0.0, sgn * 0.74, 0.008), (1.58, 0.11, 0.028), m_pit_curb)
            pit.box((sgn * 0.74, 0.0, 0.008), (0.11, 1.36, 0.028), m_pit_curb)
        pit.box((0.0, 0.0, -0.012), (1.38, 1.38, 0.012), m_pit_soil)
        for sgn in (-1.0, 1.0):
            pit.box((0.0, sgn * 0.66, 0.005), (1.36, 0.042, 0.018), m_iron)
            pit.box((sgn * 0.66, 0.0, 0.005), (0.042, 1.28, 0.018), m_iron)
        pit.cylinder((0.0, 0.0, -0.002), (0.0, 0.0, 0.014), 0.30, m_iron, segments=16)
        pit.cylinder((0.0, 0.0, 0.014), (0.0, 0.0, 0.016), 0.25, m_pit_soil, segments=16)
        for bx in np.linspace(-0.58, 0.58, 11):
            if abs(bx) > 0.30:
                pit.box((bx, 0.0, 0.005), (0.024, 1.28, 0.015), m_iron)
            else:
                y_inner = math.sqrt(max(0.01, 0.30 * 0.30 - bx * bx))
                seg_l = 0.64 - y_inner
                if seg_l > 0.05:
                    for sgn in (-1.0, 1.0):
                        pit.box((bx, sgn * (y_inner + seg_l * 0.5), 0.005), (0.024, seg_l, 0.015), m_iron)
        for by in (-0.44, 0.44):
            pit.box((0.0, by, 0.004), (1.28, 0.026, 0.013), m_iron)

        p_rng = random.Random(pit_id)
        lv, lf, lm, luv, lmask = [], [], [], [], []
        for _ in range(28 if is_fan else 18):
            ang = p_rng.uniform(0.0, math.tau)
            rad = p_rng.uniform(0.28, 1.15)
            lx, ly = math.cos(ang) * rad, math.sin(ang) * rad
            lz = 0.017 if (abs(lx) < 0.75 and abs(ly) < 0.75) else 0.006
            _add_folded_3d_leaf_blade(
                lv, lf, lm, luv, lmask,
                (lx, ly, lz), p_rng.uniform(0, math.tau), p_rng.uniform(-0.10, 0.14),
                0.088 if is_fan else 0.075, 0.095 if is_fan else 0.045,
                p_rng.choice(litter_mats), is_fan=is_fan,
            )
        pit.mesh(lv, lf, lm, smooth=False, loop_uvs=luv)

    groups: Dict[str, List[str]] = {"sophora": [], "ginkgo": [], "ash": [], "willow": []}

    # Wide Overarching Cathedral Sophora Boulevard Trees (`crown_spread = 1.02..1.16` -> `9.5-12 m` canopy width matching `sv_12`!)
    for idx, (h_m, sp) in enumerate(((11.4, 1.06), (12.8, 1.14), (10.2, 0.98))):
        pid = f"tree_sophora_v{idx + 1}"
        _build_single_tree_specimen(
            ir, pid, "合抱国槐", 8100 + idx * 37, h_m, sp, "sophora", True,
            m_bark_sophora, m_whitewash, m_red_band, m_sprig_sophora, m_leaf3d_green,
        )
        groups["sophora"].append(pid)

    # Airy Multi-Tiered Golden Ginkgo Boulevard Trees
    for idx, (h_m, sp) in enumerate(((11.0, 0.72), (12.4, 0.76), (9.8, 0.68))):
        pid = f"tree_ginkgo_v{idx + 1}"
        _build_single_tree_specimen(
            ir, pid, "疏朗金银杏", 8200 + idx * 41, h_m, sp, "ginkgo", True,
            m_bark_ginkgo, m_whitewash, m_red_band, m_sprig_ginkgo, m_leaf3d_gold,
        )
        groups["ginkgo"].append(pid)

    # Broad White-Wax Ash / Platanus Boulevard Trees
    for idx, (h_m, sp) in enumerate(((10.8, 0.98), (12.2, 1.06), (9.6, 0.92))):
        pid = f"tree_ash_v{idx + 1}"
        _build_single_tree_specimen(
            ir, pid, "白蜡法桐", 8300 + idx * 53, h_m, sp, "ash", (idx != 2),
            m_bark_platanus, m_whitewash, m_red_band, m_sprig_ash, m_leaf3d_green,
        )
        groups["ash"].append(pid)

    # Riverside Weeping Willows (`垂柳` for Tonghui River & Qingfeng Park `sv_15`!)
    for idx, (h_m, sp) in enumerate(((9.6, 1.08), (10.8, 1.15))):
        pid = f"tree_willow_v{idx + 1}"
        _build_single_tree_specimen(
            ir, pid, "通惠河垂柳", 8400 + idx * 61, h_m, sp, "willow", False,
            m_bark_sophora, m_whitewash, m_red_band, m_sprig_willow, m_leaf3d_chartreuse,
        )
        groups["willow"].append(pid)

    return groups
