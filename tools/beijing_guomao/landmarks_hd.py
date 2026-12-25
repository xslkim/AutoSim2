"""
Clean-Room Architectural-Grade Procedural Landmarks (`HD` Tier) for Beijing Guomao CBD.

Every landmark is anchored to its exact surveyed local ENU coordinate from `guomao_osm.json`
and registers its exclusion polygon (`ir.exclude_footprint(...)`) so generic OSM extrusions
automatically step aside without overlap:
  1. CITIC Tower / China Zun (中信大厦·中国尊, 528 m)
  2. CCTV Headquarters (中央广播电视总台总部大楼 / "大裤衩", 234 m) + TVCC (159 m)
  3. China World Trade Center Phase 3A (330 m), 3B (296 m), Phase 1/2 & China World Mall
  4. Beijing Yintai Centre (250 m Chinese Red-Lantern Crown + twin 186 m wings) & Jianwai SOHO
  5. Core CBD High-Rise Ring: Samsung Tower (260 m), Sunshine Financial Center (228 m),
     CP Center Twin Towers (2x238 m), Fortune Financial Center (265 m), Kerry Centre Twins, SK Tower
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import List, Sequence, Tuple

import numpy as np

from ir_model import DistrictIR, TransformScope


def create_landmark_palette(ir: DistrictIR) -> SimpleNamespace:
    return SimpleNamespace(
        glass_zun=ir.mat("地标·中国尊银蓝镀膜幕墙", "#6c8ea8", kind="curtain_glass", rough=0.07, metal=0.42),
        glass_cctv=ir.mat("地标·央视灰蓝高反幕墙", "#587184", kind="curtain_glass", rough=0.08, metal=0.46),
        glass_cwtc=ir.mat("地标·国贸冰蓝晶莹幕墙", "#688ca3", kind="curtain_glass", rough=0.07, metal=0.40),
        glass_bronze=ir.mat("地标·国贸一二期香槟金玻", "#7c6b52", kind="curtain_glass", rough=0.09, metal=0.48),
        glass_dark=ir.mat("地标·深蓝黑幕墙", "#293845", kind="curtain_glass", rough=0.09, metal=0.38),
        glass_clear=ir.mat("地标·首层大堂超白清玻", "#9db8c2", kind="clear_glass", rough=0.05, metal=0.08),
        fin_champagne=ir.mat("地标·中国尊香槟银铝翼", "#cbc5b7", kind="metal", rough=0.26, metal=0.82),
        fin_silver=ir.mat("地标·国贸亮银遮阳铝翼", "#d8dce0", kind="metal", rough=0.24, metal=0.85),
        diagrid_steel=ir.mat("地标·央视钛灰外筒钢构", "#49525a", kind="metal", rough=0.34, metal=0.76),
        tvcc_zinc=ir.mat("地标·北配楼钛锌折板", "#5a5855", kind="metal", rough=0.38, metal=0.70),
        louver_dark=ir.mat("地标·避难层深色百叶", "#272d33", kind="metal", rough=0.52, metal=0.55),
        stone_warm=ir.mat("地标·裙房暖白花岗岩", "#cec6b8", kind="stone", rough=0.52, tile_m=2.4),
        stone_dark=ir.mat("地标·基座深灰黑石材", "#46484b", kind="stone", rough=0.46, tile_m=2.2),
        stone_yintai=ir.mat("地标·银泰赭红花岗岩", "#a87e6b", kind="stone", rough=0.54, tile_m=2.2),
        white_soho=ir.mat("地标·建外SOHO纯白铝板", "#ecebe6", kind="paint", rough=0.36, metal=0.18),
        lantern_red=ir.mat("地标·银泰中国红灯笼透光核", "#ff341c", kind="lantern_glow", rough=0.22, emit=8.5),
        crown_gold=ir.mat("地标·塔冠暖金内透照明", "#ffd596", kind="crown_glow", rough=0.20, emit=5.2),
        sign_gold=ir.mat("地标·商业金色发光字", "#ffe3a3", kind="streetlamp", rough=0.20, emit=6.5),
        sign_red=ir.mat("地标·塔顶红色发光字", "#ff2f24", kind="streetlamp", rough=0.22, emit=7.5),
        sign_white=ir.mat("地标·商业白色发光字", "#fffdf6", kind="streetlamp", rough=0.20, emit=6.5),
        helipad_deck=ir.mat("地标·停机坪深灰甲板", "#3d4247", kind="concrete", rough=0.68, tile_m=3.0),
    )


def _superellipse_ring(half_w: float, half_d: float, n_seg: int, power: float = 5.0, rot: float = 0.0) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    cr, sr = math.cos(rot), math.sin(rot)
    inv_p = 2.0 / power
    for i in range(n_seg):
        theta = 2.0 * math.pi * i / n_seg + math.pi / n_seg
        ct, st = math.cos(theta), math.sin(theta)
        x = math.copysign(abs(ct) ** inv_p, ct) * half_w
        y = math.copysign(abs(st) ** inv_p, st) * half_d
        pts.append((x * cr - y * sr, x * sr + y * cr))
    return pts


def build_citic_china_zun(ir: DistrictIR, m: SimpleNamespace) -> None:
    """1. CITIC Tower / China Zun (中信大厦 · 中国尊, 528.0 m) at surveyed OSM center (319.0, 111.1)."""
    cx, cy = 319.0, 111.1
    ir.skip_osm_way(599547918)
    ir.exclude_footprint([(cx - 56, cy - 56), (cx + 56, cy - 56), (cx + 56, cy + 56), (cx - 56, cy + 56)], pad_m=2.0)

    zun = ir.batch("地标_中信大厦_中国尊_528m").child((cx, cy, 0.0), 0.0)
    H = 528.0
    z_waist = 382.0

    def half_width_at(z: float) -> float:
        # Smooth C1 biconcave Zun hyperboloid: 39.0m base -> 27.0m waist (z=382m) -> 34.5m top (z=528m)
        if z <= z_waist:
            u = (z_waist - z) / z_waist
            return 27.0 + (39.0 - 27.0) * (u ** 1.85)
        u = (z - z_waist) / (H - z_waist)
        return 27.0 + (34.5 - 27.0) * (u ** 1.85)

    def rim_z_at(theta: float, z_norm: float) -> float:
        # Wave-crested 4-corner bronze Zun vessel mouth above z=465m (corners rise to 528m, face midpoints dip to 516m)
        if z_norm <= 465.0:
            return z_norm
        blend = (z_norm - 465.0) / (H - 465.0)
        corner_wave = math.sin(2.0 * theta) ** 2  # peaks=1 at 45,135,225,315 deg corners; 0 at N/S/E/W face centers
        z_rim_target = 516.2 + 11.8 * corner_wave
        return 465.0 + blend * (z_rim_target - 465.0)

    # Stepped granite plaza podium base
    zun.box((0, 0, 0.45), (104.0, 100.0, 0.90), m.stone_warm)
    zun.box((0, 0, 1.05), (92.0, 88.0, 0.45), m.stone_dark)

    n_seg = 48
    n_tiers = 88
    z_levels = [H * i / n_tiers for i in range(n_tiers + 1)]
    refuge_tiers = {13, 25, 37, 48, 59, 70, 79}
    rng = random.Random(528108)

    rings: List[List[Tuple[float, float, float]]] = []
    thetas = [2.0 * math.pi * j / n_seg + math.pi / n_seg for j in range(n_seg)]
    for z_nom in z_levels:
        hw = half_width_at(z_nom)
        ring_2d = _superellipse_ring(hw, hw * 0.97, n_seg, power=5.2)
        rings.append([(x, y, rim_z_at(th, z_nom)) for (x, y), th in zip(ring_2d, thetas)])

    # Curtain-wall glass & 7 horizontal dark mechanical refuge louver bands
    all_verts = [pt for r in rings for pt in r]
    faces = []
    mats = []
    seeds = []
    for ti in range(n_tiers):
        b0 = ti * n_seg
        b1 = (ti + 1) * n_seg
        is_refuge = ti in refuge_tiers
        is_lobby = ti < 3
        fmat = m.louver_dark if is_refuge else (m.glass_clear if is_lobby else m.glass_zun)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            mats.append(fmat)
            seeds.append(0.5 if is_refuge else rng.random())
    zun.mesh(all_verts, faces, mats, smooth=False, seed_val=seeds)

    # 48 continuous curved champagne-silver vertical fin mullions + wave-crested top rim ring beam
    for j in range(n_seg):
        is_corner_rib = (j % (n_seg // 8)) in (0, n_seg // 8 - 1)
        fin_w = 0.56 if is_corner_rib else 0.26
        fin_d = 0.62 if is_corner_rib else 0.34
        for ti in range(0, n_tiers, 2):
            ti_next = min(n_tiers, ti + 2)
            p0 = rings[ti][j]
            p1 = rings[ti_next][j]
            rad0 = max(1.0, math.hypot(p0[0], p0[1]))
            rad1 = max(1.0, math.hypot(p1[0], p1[1]))
            out0 = (p0[0] * (1.0 + 0.22 / rad0), p0[1] * (1.0 + 0.22 / rad0), p0[2])
            out1 = (p1[0] * (1.0 + 0.22 / rad1), p1[1] * (1.0 + 0.22 / rad1), p1[2])
            zun.beam(out0, out1, fin_w, fin_d, m.fin_champagne)
        # Wave-crested bronze crown cornice beam
        pt_a = rings[-1][j]
        pt_b = rings[-1][(j + 1) % n_seg]
        zun.beam(pt_a, pt_b, 1.35, 1.65, m.fin_champagne)

    # External/sub-curtain X-braced mega-frame diagonals (8 structural mega-zones) + base arched mega-portals
    zone_bounds = [0, 13, 25, 37, 48, 59, 70, 79, 88]
    for z_idx in range(len(zone_bounds) - 1):
        t0, t1 = zone_bounds[z_idx], zone_bounds[z_idx + 1]
        for side in range(4):
            j_left = (side * 12 + 1) % n_seg
            j_right = (side * 12 + 10) % n_seg
            j_mid = (side * 12 + 5) % n_seg
            # Subtle recessed structural X-brace behind/flush with facade
            p_bl = rings[t0][j_left]
            p_br = rings[t0][j_right]
            p_tl = rings[t1][j_left]
            p_tr = rings[t1][j_right]
            zun.beam(p_bl, p_tr, 0.55, 0.55, m.fin_champagne if z_idx == 0 else m.diagrid_steel)
            zun.beam(p_br, p_tl, 0.55, 0.55, m.fin_champagne if z_idx == 0 else m.diagrid_steel)
            if z_idx == 0:
                # Monumental ground entrance arch frame & glass canopy
                pm = rings[3][j_mid]
                zun.beam(p_bl, pm, 1.15, 1.15, m.fin_champagne)
                zun.beam(p_br, pm, 1.15, 1.15, m.fin_champagne)

    # Illuminated inner observation lantern core at z = 478..518 m + recessed roof deck
    inner_top = _superellipse_ring(21.5, 21.0, 24, power=4.8)
    zun.prism(inner_top, 476.0, 514.5, m.crown_gold, cap_top=True)
    roof_ring = _superellipse_ring(31.5, 30.6, 24, power=5.0)
    zun.prism(roof_ring, 511.0, 513.0, m.louver_dark, cap_top=True)


def _quad_wall_with_diagrid(
    scope: TransformScope,
    p00: Tuple[float, float, float],
    p10: Tuple[float, float, float],
    p11: Tuple[float, float, float],
    p01: Tuple[float, float, float],
    nu: int,
    nv: int,
    glass_mat: int,
    steel_mat: int,
    rng: random.Random,
    dense_zone: Tuple[float, float, float, float] = (-1.0, -1.0, -1.0, -1.0),
) -> None:
    """Subdivides a 3D bilinear quad face into curtain-wall glass cells + raised 3D OMA steel diagrid exoskeleton."""
    def bilerp(u: float, v: float) -> Tuple[float, float, float]:
        return (
            (1 - u) * (1 - v) * p00[0] + u * (1 - v) * p10[0] + u * v * p11[0] + (1 - u) * v * p01[0],
            (1 - u) * (1 - v) * p00[1] + u * (1 - v) * p10[1] + u * v * p11[1] + (1 - u) * v * p01[1],
            (1 - u) * (1 - v) * p00[2] + u * (1 - v) * p10[2] + u * v * p11[2] + (1 - u) * v * p01[2],
        )

    # Outward normal for slight steel exoskeleton offset (+0.14m proud of glass)
    ux, uy, uz = p10[0] - p00[0], p10[1] - p00[1], p10[2] - p00[2]
    vx, vy, vz = p01[0] - p00[0], p01[1] - p00[1], p01[2] - p00[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    nl = max(1e-6, math.sqrt(nx * nx + ny * ny + nz * nz))
    nx, ny, nz = nx / nl, ny / nl, nz / nl

    def proud(pt: Tuple[float, float, float], d: float = 0.14) -> Tuple[float, float, float]:
        return (pt[0] + nx * d, pt[1] + ny * d, pt[2] + nz * d)

    verts = []
    for iv in range(nv + 1):
        v = iv / nv
        for iu in range(nu + 1):
            u = iu / nu
            verts.append(bilerp(u, v))

    faces = []
    seeds = []
    stride = nu + 1
    du0, dv0, du1, dv1 = dense_zone
    for iv in range(nv):
        vc = (iv + 0.5) / nv
        for iu in range(nu):
            uc = (iu + 0.5) / nu
            i00 = iv * stride + iu
            i10 = i00 + 1
            i11 = i10 + stride
            i01 = i00 + stride
            faces.append((i00, i10, i11, i01))
            seeds.append(rng.random())

            # Raised steel diagrid X-bracing
            a00, a10, a11, a01 = proud(verts[i00]), proud(verts[i10]), proud(verts[i11]), proud(verts[i01])
            scope.beam(a00, a11, 0.46, 0.34, steel_mat)
            scope.beam(a10, a01, 0.46, 0.34, steel_mat)
            # Horizontal floor slab edge tie every 2nd row
            if iv % 2 == 0:
                scope.beam(a00, a10, 0.24, 0.22, steel_mat)
            # Adaptive double-density diamond bracing in high-stress cantilever zone (matching photo 07_cctv.jpg!)
            if du0 <= uc <= du1 and dv0 <= vc <= dv1:
                m_bot = proud(bilerp((iu + 0.5) / nu, iv / nv))
                m_top = proud(bilerp((iu + 0.5) / nu, (iv + 1) / nv))
                m_lft = proud(bilerp(iu / nu, (iv + 0.5) / nv))
                m_rgt = proud(bilerp((iu + 1) / nu, (iv + 0.5) / nv))
                scope.beam(m_bot, m_rgt, 0.32, 0.26, steel_mat)
                scope.beam(m_rgt, m_top, 0.32, 0.26, steel_mat)
                scope.beam(m_top, m_lft, 0.32, 0.26, steel_mat)
                scope.beam(m_lft, m_bot, 0.32, 0.26, steel_mat)

    scope.mesh(verts, faces, glass_mat, smooth=False, seed_val=seeds)
    # Perimeter corner edge columns
    for e0, e1 in ((p00, p10), (p10, p11), (p11, p01), (p01, p00)):
        scope.beam(proud(e0, 0.16), proud(e1, 0.16), 0.72, 0.65, steel_mat)


def build_cctv_and_tvcc(ir: DistrictIR, m: SimpleNamespace) -> None:
    """2. CCTV Headquarters ('大裤衩', 234 m, relation/7820447) & TVCC Cultural Center (159 m, way/116944495)."""
    for wid in (547523486, 547523487, 548126516, 548126517, 116944495):
        ir.skip_osm_way(wid)
    ir.exclude_footprint([(36, 274), (216, 274), (216, 464), (36, 464)], pad_m=2.0)
    ir.exclude_footprint([(-15, 540), (186, 540), (186, 642), (-15, 642)], pad_m=2.0)

    cctv = ir.batch("地标_中央广播电视总台总部大楼_234m")
    rng = random.Random(234007)

    # Raised granite plaza podium across CCTV parcel
    cctv.box((125.0, 368.0, 0.55), (174.0, 182.0, 1.10), m.stone_dark)

    # --- Tower 1 (NW Leg): base x=[46..98], y=[398..450] -> leans SE (+24m X, -24m Y) to z=234m: x=[70..114], y=[374..418] ---
    t1_b = [(46.0, 398.0, 0.0), (98.0, 398.0, 0.0), (98.0, 450.0, 0.0), (46.0, 450.0, 0.0)]
    t1_t = [(70.0, 374.0, 234.0), (114.0, 374.0, 234.0), (114.0, 418.0, 234.0), (70.0, 418.0, 234.0)]
    for side_i in range(4):
        sn = (side_i + 1) % 4
        _quad_wall_with_diagrid(
            cctv, t1_b[side_i], t1_b[sn], t1_t[sn], t1_t[side_i],
            nu=4, nv=16, glass_mat=m.glass_cctv, steel_mat=m.diagrid_steel, rng=rng,
            dense_zone=(0.0, 0.55, 1.0, 0.88),
        )
    cctv.poly3d(t1_t, m.helipad_deck)

    # --- Tower 2 (SE Leg): base x=[152..204], y=[284..336] -> leans NW (-24m X, +24m Y) to z=234m: x=[128..172], y=[308..352] ---
    t2_b = [(152.0, 284.0, 0.0), (204.0, 284.0, 0.0), (204.0, 336.0, 0.0), (152.0, 336.0, 0.0)]
    t2_t = [(128.0, 308.0, 234.0), (172.0, 308.0, 234.0), (172.0, 352.0, 234.0), (128.0, 352.0, 234.0)]
    for side_i in range(4):
        sn = (side_i + 1) % 4
        _quad_wall_with_diagrid(
            cctv, t2_b[side_i], t2_b[sn], t2_t[sn], t2_t[side_i],
            nu=4, nv=16, glass_mat=m.glass_cctv, steel_mat=m.diagrid_steel, rng=rng,
            dense_zone=(0.0, 0.55, 1.0, 0.88),
        )
    cctv.poly3d(t2_t, m.helipad_deck)

    # --- Monumental L-Shaped Overhanging Skybridge Cantilever (z = 162.0 m .. 234.0 m) jutting out to SW nose (54, 292)! ---
    # Interpolate Tower 1 & Tower 2 exact positions at z = 162m (frac = 162/234 = 0.6923)
    f_oh = 162.0 / 234.0
    def lerp_pt(a: Tuple[float, float, float], b: Tuple[float, float, float], t: float) -> Tuple[float, float, float]:
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)

    # L-shaped cantilever plan vertices (CCW) at bottom soffit (z=162) and sloped crown top (z=228..237)
    # Outer SW corner = (52, 290); Outer NW at T1 = (63, 418); Inner NW = (111, 418); Inner corner = (111, 350);
    # Inner SE = (172, 350); Outer SE at T2 = (172, 304)
    L_plan_bot = [
        (50.0, 288.0, 162.0),   # 0: SW cantilevered nose tip!
        (173.0, 301.0, 162.0),  # 1: SE outer corner joining Tower 2
        (173.0, 351.0, 162.0),  # 2: SE inner corner at Tower 2
        (112.0, 351.0, 162.0),  # 3: Inner L-crotch corner!
        (113.0, 419.0, 162.0),  # 4: NW inner corner at Tower 1
        (64.0, 419.0, 162.0),   # 5: NW outer corner joining Tower 1
    ]
    L_plan_top = [
        (46.0, 284.0, 237.5),   # 0: SW nose dramatic upward/outward OMA peak!
        (172.0, 308.0, 234.0),  # 1: SE outer top
        (172.0, 352.0, 234.0),  # 2: SE inner top
        (114.0, 352.0, 235.5),  # 3: Inner L-crotch top
        (114.0, 418.0, 234.0),  # 4: NW inner top
        (70.0, 418.0, 234.0),   # 5: NW outer top
    ]
    seg_nu = [8, 4, 5, 5, 4, 9]
    for i in range(6):
        inxt = (i + 1) % 6
        _quad_wall_with_diagrid(
            cctv, L_plan_bot[i], L_plan_bot[inxt], L_plan_top[inxt], L_plan_top[i],
            nu=seg_nu[i], nv=6, glass_mat=m.glass_cctv, steel_mat=m.diagrid_steel, rng=rng,
            dense_zone=(0.0, 0.0, 0.65, 1.0) if i in (0, 5, 2, 3) else (-1, -1, -1, -1),
        )

    # Close top & bottom soffit of L-shaped cantilever (2 quads: West wing [0, 3_proj, 4, 5] + South wing [0, 1, 2, 3])
    p_mid_bot = (51.5, 351.0, 162.0)
    p_mid_top = (48.0, 352.0, 235.8)
    # Bottom soffit (facing -Z) with diagrid ribs
    _quad_wall_with_diagrid(cctv, L_plan_bot[1], L_plan_bot[0], p_mid_bot, L_plan_bot[3], nu=7, nv=4, glass_mat=m.louver_dark, steel_mat=m.diagrid_steel, rng=rng)
    _quad_wall_with_diagrid(cctv, L_plan_bot[3], p_mid_bot, L_plan_bot[5], L_plan_bot[4], nu=4, nv=5, glass_mat=m.louver_dark, steel_mat=m.diagrid_steel, rng=rng)
    # Top roof deck (facing +Z)
    cctv.quad(L_plan_top[0], L_plan_top[1], L_plan_top[2], L_plan_top[3], m.helipad_deck)
    cctv.quad(L_plan_top[0], L_plan_top[3], L_plan_top[4], L_plan_top[5], m.helipad_deck)

    # Signature Soffit Circular Glass Observation Oculi on SW cantilever underside (visible in photo 07_cctv.jpg!)
    for ox, oy in ((64.0, 304.0), (76.0, 305.0), (65.0, 317.0), (88.0, 307.0), (66.0, 330.0)):
        cctv.cylinder((ox, oy, 161.55), (ox, oy, 162.05), 2.45, m.diagrid_steel, segments=20)
        cctv.cylinder((ox, oy, 161.50), (ox, oy, 161.85), 2.05, m.glass_clear, segments=20)

    # Signature Protruding Rooftop Circular Helipad Platform (visible in silhouette photo 08_cctv.jpg!)
    hx, hy, hz = 86.0, 334.0, 241.2
    for ang in np.linspace(0, math.tau, 8, endpoint=False):
        cctv.beam((hx + math.cos(ang) * 7.5, hy + math.sin(ang) * 7.5, 235.0), (hx + math.cos(ang) * 11.0, hy + math.sin(ang) * 11.0, hz - 0.3), 0.45, 0.45, m.diagrid_steel)
    cctv.cylinder((hx, hy, hz - 0.45), (hx, hy, hz), 13.8, m.helipad_deck, segments=32)
    cctv.cylinder((hx, hy, hz - 0.20), (hx, hy, hz + 0.12), 14.3, m.diagrid_steel, segments=32)

    # --- NE Base Loop Podium (z = 0 .. 46.5 m, way/547523486) connecting T1 & T2 heels ---
    pod_b = [(94.0, 394.0, 0.0), (204.0, 394.0, 0.0), (204.0, 450.0, 0.0), (94.0, 450.0, 0.0)]
    pod_t = [(98.0, 394.0, 46.5), (198.0, 394.0, 46.5), (198.0, 446.0, 46.5), (98.0, 446.0, 46.5)]
    for i in range(4):
        inxt = (i + 1) % 4
        _quad_wall_with_diagrid(cctv, pod_b[i], pod_b[inxt], pod_t[inxt], pod_t[i], nu=6, nv=4, glass_mat=m.glass_cctv, steel_mat=m.diagrid_steel, rng=rng)
    cctv.poly3d(pod_t, m.helipad_deck)

    pod2_b = [(150.0, 332.0, 0.0), (204.0, 332.0, 0.0), (204.0, 396.0, 0.0), (150.0, 396.0, 0.0)]
    pod2_t = [(150.0, 332.0, 46.5), (198.0, 332.0, 46.5), (198.0, 396.0, 46.5), (150.0, 396.0, 46.5)]
    for i in range(4):
        inxt = (i + 1) % 4
        _quad_wall_with_diagrid(cctv, pod2_b[i], pod2_b[inxt], pod2_t[inxt], pod2_t[i], nu=4, nv=4, glass_mat=m.glass_cctv, steel_mat=m.diagrid_steel, rng=rng)
    cctv.poly3d(pod2_t, m.helipad_deck)

    # --- TVCC (央视电视文化中心 / 北配楼, 159 m folded origami wedge at [86.0, 586.0]) ---
    tvcc = ir.batch("地标_央视电视文化中心_TVCC_159m").child((86.0, 586.0, 0.0), -0.14)
    tvcc_base = [(-74.0, -24.0, 0.0), (74.0, -24.0, 0.0), (68.0, 26.0, 0.0), (-68.0, 26.0, 0.0)]
    tvcc_mid = [(-62.0, -20.0, 82.0), (54.0, -18.0, 82.0), (48.0, 20.0, 82.0), (-58.0, 22.0, 82.0)]
    tvcc_top = [(-28.0, -11.0, 159.0), (18.0, -10.0, 146.0), (16.0, 11.0, 146.0), (-26.0, 12.0, 159.0)]
    for ring_a, ring_b in ((tvcc_base, tvcc_mid), (tvcc_mid, tvcc_top)):
        for i in range(4):
            inxt = (i + 1) % 4
            mat_side = m.glass_cctv if i in (0, 2) else m.tvcc_zinc
            tvcc.quad(ring_a[i], ring_a[inxt], ring_b[inxt], ring_b[i], mat_side, seed_val=rng.random())
            # Vertical titanium-zinc standing seam ribs
            for k in range(1, 12):
                f = k / 12.0
                pa = (ring_a[i][0] + (ring_a[inxt][0] - ring_a[i][0]) * f, ring_a[i][1] + (ring_a[inxt][1] - ring_a[i][1]) * f, ring_a[i][2])
                pb = (ring_b[i][0] + (ring_b[inxt][0] - ring_b[i][0]) * f, ring_b[i][1] + (ring_b[inxt][1] - ring_b[i][1]) * f, ring_b[i][2])
                tvcc.beam(pa, pb, 0.36, 0.36, m.tvcc_zinc)
    tvcc.poly3d(tvcc_top, m.tvcc_zinc)


def _build_punched_grid_tower(
    scope: TransformScope,
    cx: float,
    cy: float,
    w: float,
    d: float,
    z0: float,
    z1: float,
    n_bays_x: int,
    n_bays_y: int,
    floor_h: float,
    pier_ratio: float,
    spandrel_ratio: float,
    wall_mat: int,
    glass_mat: int,
    rng: random.Random,
    yaw: float = 0.0,
    recess: float = 0.36,
) -> TransformScope:
    """Builds a clean, non-intersecting architectural punched-window / curtain-grid tower shell
    where every window opening has recessed glass with its own `panel_seed` and crisp stone/metal mullions.
    """
    tw = scope.child((cx, cy, 0.0), yaw)
    n_fl = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / n_fl
    sp_h = fh * spandrel_ratio

    # Roof cap
    tw.quad((-w * 0.5, -d * 0.5, z1), (w * 0.5, -d * 0.5, z1), (w * 0.5, d * 0.5, z1), (-w * 0.5, d * 0.5, z1), wall_mat)

    # 4 sides: (origin_xy, side_yaw, side_len, n_bays)
    sides = [
        ((-w * 0.5, -d * 0.5, 0.0), 0.0, w, n_bays_x),
        ((w * 0.5, -d * 0.5, 0.0), math.pi * 0.5, d, n_bays_y),
        ((w * 0.5, d * 0.5, 0.0), math.pi, w, n_bays_x),
        ((-w * 0.5, d * 0.5, 0.0), -math.pi * 0.5, d, n_bays_y),
    ]
    for s_orig, s_yaw, s_len, nb in sides:
        fc = tw.child(s_orig, s_yaw)
        bay_w = s_len / nb
        pw = bay_w * pier_ratio
        for bi in range(nb + 1):
            x_l = 0.0 if bi == 0 else (bi * bay_w - pw * 0.5)
            x_r = s_len if bi == nb else (bi * bay_w + pw * 0.5)
            fc.quad((x_l, 0.0, z0), (x_r, 0.0, z0), (x_r, 0.0, z1), (x_l, 0.0, z1), wall_mat)

        for fi in range(n_fl):
            zb = z0 + fi * fh
            zw0 = zb + sp_h * 0.55
            zw1 = zb + fh - sp_h * 0.45
            zt = zb + fh
            for bi in range(nb):
                xa = (0.0 + pw * 0.5) if bi == 0 else (bi * bay_w + pw * 0.5)
                xb = (s_len - pw * 0.5) if bi == nb - 1 else ((bi + 1) * bay_w - pw * 0.5)
                fc.quad((xa, 0.0, zb), (xb, 0.0, zb), (xb, 0.0, zw0), (xa, 0.0, zw0), wall_mat)
                fc.quad((xa, 0.0, zw1), (xb, 0.0, zw1), (xb, 0.0, zt), (xa, 0.0, zt), wall_mat)
                fc.quad((xa, recess, zw0), (xb, recess, zw0), (xb, recess, zw1), (xa, recess, zw1), glass_mat, seed_val=rng.random())
                fc.quad((xa, 0.0, zw0), (xb, 0.0, zw0), (xb, recess, zw0), (xa, recess, zw0), wall_mat)
                fc.quad((xa, 0.0, zw1), (xa, 0.0, zw0), (xa, recess, zw0), (xa, recess, zw1), wall_mat)
                fc.quad((xb, recess, zw1), (xb, recess, zw0), (xb, 0.0, zw0), (xb, 0.0, zw1), wall_mat)
    return tw


def build_cwtc_complex(ir: DistrictIR, m: SimpleNamespace) -> None:
    """3. China World Trade Center Phase 3A (330 m), 3B (296 m), Phase 1/2 Bronze Towers & China World Mall."""
    for wid in (116944490, 916885302, 33459526, 233523270, 481646089):
        ir.skip_osm_way(wid)
    # Exclude CWTC 3A, 3B & Mall superblock west of East 3rd Ring
    ir.exclude_footprint([(-402, -165), (-118, -165), (-118, 162), (-402, 162)], pad_m=1.5)
    ir.exclude_footprint([(-405, -352), (-155, -352), (-155, -165), (-405, -165)], pad_m=1.5)

    cw = ir.batch("地标_国贸三期双塔与国贸商城_CWTC")
    rng = random.Random(330296)

    # --- Tower 3A (国贸三期A座, 330.0 m at [-353.0, 52.8], photo 14_cwtc3.jpg) ---
    t3a = cw.child((-353.0, 52.8, 0.0), 0.0)
    n_seg = 32
    n_fl = 72
    H_3a = 314.0
    rings_a = []
    for fi in range(n_fl + 1):
        z = H_3a * fi / n_fl
        # 6 subtle bamboo-node stepped tapers from 27.5m half-width to 19.6m
        bamboo_step = 0.22 * ((fi // 12) / 6.0)
        hw = 27.5 - 7.6 * (z / H_3a) - bamboo_step
        rings_a.append([(x, y, z) for x, y in _superellipse_ring(hw, hw, n_seg, power=4.6)])
    verts_a = [pt for r in rings_a for pt in r]
    faces_a, mats_a, seeds_a = [], [], []
    for fi in range(n_fl):
        b0, b1 = fi * n_seg, (fi + 1) * n_seg
        is_mech = fi in (12, 24, 36, 48, 60)
        fmat = m.louver_dark if is_mech else m.glass_cwtc
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            faces_a.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            mats_a.append(fmat)
            seeds_a.append(0.5 if is_mech else rng.random())
    t3a.mesh(verts_a, faces_a, mats_a, seed_val=seeds_a)

    # Dense bright silver-white vertical sun-fins sweeping past roof into 330m open vertical spire cage!
    for j in range(n_seg):
        for fi in range(0, n_fl, 4):
            fi2 = min(n_fl, fi + 4)
            p0, p1 = rings_a[fi][j], rings_a[fi2][j]
            t3a.beam((p0[0] * 1.015, p0[1] * 1.015, p0[2]), (p1[0] * 1.015, p1[1] * 1.015, p1[2]), 0.36, 0.52, m.fin_silver)
        pt_top = rings_a[-1][j]
        # Cantilevered vertical crown fin spire rising to 330.0m!
        spire_h = 330.0 if j % 2 == 0 else 326.5
        t3a.beam((pt_top[0] * 1.01, pt_top[1] * 1.01, H_3a - 2.0), (pt_top[0] * 0.96, pt_top[1] * 0.96, spire_h), 0.42, 0.62, m.fin_silver)
    t3a.prism(_superellipse_ring(15.5, 15.5, 20, power=4.6), 306.0, 325.0, m.crown_gold)

    # --- Tower 3B (国贸三期B座, 296.0 m at [-164.5, 113.3], photo 15_cwtc3.jpg) ---
    t3b = cw.child((-164.5, 113.3, 0.0), 0.0)
    n_fl_b = 60
    H_3b_body = 274.0
    rings_b = []
    for fi in range(n_fl_b + 1):
        z = H_3b_body * fi / n_fl_b
        hw = 27.0 - 5.4 * (z / H_3b_body)
        rings_b.append([(x, y, z) for x, y in _superellipse_ring(hw, hw * 1.04, n_seg, power=4.4)])
    verts_b = [pt for r in rings_b for pt in r]
    faces_b, mats_b, seeds_b = [], [], []
    for fi in range(n_fl_b):
        b0, b1 = fi * n_seg, (fi + 1) * n_seg
        fmat = m.louver_dark if fi in (14, 29, 44) else m.glass_cwtc
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            faces_b.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            mats_b.append(fmat)
            seeds_b.append(rng.random())
    t3b.mesh(verts_b, faces_b, mats_b, seed_val=seeds_b)
    # Faceted V-chevron diamond crown (z = 274 .. 296 m, photo 15_cwtc3.jpg!)
    top_ring_b = _superellipse_ring(20.2, 21.0, n_seg, power=4.4)
    t3b.prism(_superellipse_ring(16.8, 17.4, 20, power=4.4), 270.0, 293.5, m.crown_gold)
    for j in range(0, n_seg, 2):
        p_l = rings_b[-1][j]
        p_m = top_ring_b[(j + 1) % n_seg]
        p_r = rings_b[-1][(j + 2) % n_seg]
        apex = (p_m[0] * 0.94, p_m[1] * 0.94, 296.0)
        t3b.beam(p_l, apex, 0.55, 0.55, m.fin_silver)
        t3b.beam(p_r, apex, 0.55, 0.55, m.fin_silver)
        t3b.poly3d([p_l, p_r, apex], m.glass_cwtc, seed_val=0.7)

    # --- Luxury China World Mall Retail Podium + Classic Bronze CWTC Phase 1 & 2 Towers (155 m) ---
    _build_punched_grid_tower(
        cw, -262.0, 12.0, 254.0, 264.0, 0.0, 27.0,
        n_bays_x=28, n_bays_y=28, floor_h=6.75, pier_ratio=0.22, spandrel_ratio=0.28,
        wall_mat=m.stone_warm, glass_mat=m.glass_clear, rng=rng, recess=0.35,
    )
    for z_band in (6.8, 13.5, 20.3, 27.1):
        cw.box((-262.0, 12.0, z_band), (255.6, 265.6, 0.75), m.fin_champagne)
    # 3D Extruded "国贸商城 CHINA WORLD MALL" flagship signage facing East 3rd Ring Road (+X)
    east_sign = cw.child((-134.2, 28.0, 23.2), math.pi * 0.5)
    east_sign.text_3d("国贸商城", (0, 0, 1.1), 3.2, m.sign_gold, max_width=22.0, depth=0.24)
    east_sign.text_3d("CHINA WORLD MALL", (0, 0, -1.6), 1.2, m.sign_white, max_width=26.0, depth=0.16)

    # Classic warm-bronze CWTC Phase 1 & Phase 2 Office Towers (155 m, per-window grid!)
    for tx, ty, label in ((-192.0, -109.0, "CHINA WORLD"), (-371.5, -265.5, "国贸大厦")):
        tw = _build_punched_grid_tower(
            cw, tx, ty, 46.0, 46.0, 0.0, 155.0,
            n_bays_x=12, n_bays_y=12, floor_h=4.08, pier_ratio=0.16, spandrel_ratio=0.22,
            wall_mat=m.fin_champagne, glass_mat=m.glass_bronze, rng=rng, recess=0.22,
        )
        tw.box((0, 0, 154.0), (46.8, 46.8, 3.6), m.fin_champagne)
        tw.child((23.4, 0.0, 149.0), math.pi * 0.5).text_3d(label, (0, 0, 0), 2.5, m.sign_red, max_width=32.0, depth=0.22)

    # China World Hotel along Jianguomenwai Ave
    _build_punched_grid_tower(
        cw, -275.0, -265.0, 188.0, 68.0, 0.0, 68.0,
        n_bays_x=26, n_bays_y=10, floor_h=4.0, pier_ratio=0.28, spandrel_ratio=0.32,
        wall_mat=m.stone_warm, glass_mat=m.glass_bronze, rng=rng, recess=0.35,
    )


def build_yintai_and_jianwai_soho(ir: DistrictIR, m: SimpleNamespace) -> None:
    """4. Beijing Yintai Centre (250 m Red-Lantern Center Tower + Twin 186 m Wings) & Jianwai SOHO White Towers."""
    for wid in (916885301, 226280808, 226280809, 233513055, 233513056):
        ir.skip_osm_way(wid)
    ir.exclude_footprint([(-418, -578), (-172, -578), (-172, -432), (-418, -432)], pad_m=1.5)
    ir.exclude_footprint([(-535, -755), (-185, -755), (-185, -585), (-535, -585)], pad_m=1.5)

    yt = ir.batch("地标_北京银泰中心与建外SOHO_Yintai_SOHO")
    rng = random.Random(250186)

    # Shared Yintai Podium facing Jianguomenwai Ave (Chang'an Ave East)
    _build_punched_grid_tower(
        yt, -293.0, -508.0, 224.0, 116.0, 0.0, 24.0,
        n_bays_x=24, n_bays_y=12, floor_h=6.0, pier_ratio=0.26, spandrel_ratio=0.28,
        wall_mat=m.stone_yintai, glass_mat=m.glass_clear, rng=rng, recess=0.38,
    )
    yt_sign = yt.child((-293.0, -449.5, 20.5), math.pi)
    yt_sign.text_3d("北京银泰中心  in01", (0, 0, 0), 2.6, m.sign_white, max_width=32.0, depth=0.22)

    def _yintai_tower(cx: float, cy: float, w: float, h_body: float, top_sign: str = "") -> TransformScope:
        t = _build_punched_grid_tower(
            yt, cx, cy, w, w, 24.0, h_body,
            n_bays_x=10, n_bays_y=10, floor_h=4.15, pier_ratio=0.28, spandrel_ratio=0.30,
            wall_mat=m.stone_yintai, glass_mat=m.glass_dark, rng=rng, recess=0.42,
        )
        if top_sign:
            t.box((0, 0, h_body + 3.2), (w + 0.5, w + 0.5, 6.4), m.stone_yintai)
            for syaw, sside in ((0.0, -1.0), (math.pi, 1.0), (math.pi * 0.5, 1.0)):
                sx = (w * 0.5 + 0.4) if syaw == math.pi * 0.5 else 0.0
                sy = 0.0 if syaw == math.pi * 0.5 else sside * (w * 0.5 + 0.4)
                t.child((sx, sy, h_body - 3.5), syaw).text_3d(top_sign, (0, 0, 0), 3.6, m.sign_red, max_width=w * 0.68, depth=0.28)
        return t

    # Center 250m Tower with Iconic Glowing Chinese Red Palace-Lantern Lattice Crown (z = 212 .. 250 m)!
    c_tw = _yintai_tower(-295.4, -479.2, 39.2, 212.0)
    c_tw.box((0.0, 0.0, 230.5), (34.2, 34.2, 35.0), m.lantern_red)
    hw_c = 19.6
    for sgn_x in (-1.0, 1.0):
        for sgn_y in (-1.0, 1.0):
            c_tw.box((sgn_x * hw_c, sgn_y * hw_c, 231.0), (2.4, 2.4, 38.0), m.stone_yintai)
    for sub in (-9.8, 0.0, 9.8):
        c_tw.box((sub, 0.0, 231.0), (1.2, 39.5, 38.0), m.stone_yintai)
        c_tw.box((0.0, sub, 231.0), (39.5, 1.2, 38.0), m.stone_yintai)
    for z_lat in (213.0, 222.5, 232.0, 241.5, 249.5):
        c_tw.box((0.0, 0.0, z_lat), (39.8, 39.8, 1.55), m.stone_yintai)

    # Symmetric West & East 186m Wing Towers (photo 02_yintai.jpg!)
    _yintai_tower(-372.9, -534.5, 41.6, 179.0, top_sign="YINTAI")
    _yintai_tower(-212.1, -534.2, 41.6, 179.0, top_sign="PICC")

    # Jianwai SOHO Crisp White Square-Grid Modernist Tower Cluster (photo 02_yintai.jpg!)
    soho_specs = [
        (-495, -622, 28, 98), (-435, -618, 28, 106), (-363, -618, 32, 102), (-298, -622, 28, 92), (-243, -618, 32, 100),
        (-472, -698, 28, 86), (-405, -702, 30, 96), (-335, -695, 28, 78), (-268, -704, 30, 94), (-208, -692, 28, 84),
    ]
    _build_punched_grid_tower(
        yt, -352.0, -660.0, 332.0, 128.0, 0.0, 11.0,
        n_bays_x=36, n_bays_y=14, floor_h=5.5, pier_ratio=0.18, spandrel_ratio=0.22,
        wall_mat=m.white_soho, glass_mat=m.glass_clear, rng=rng, yaw=0.06, recess=0.28,
    )
    for sx, sy, sw, sh in soho_specs:
        _build_punched_grid_tower(
            yt, sx, sy, sw, sw, 11.0, sh,
            n_bays_x=7, n_bays_y=7, floor_h=3.45, pier_ratio=0.20, spandrel_ratio=0.22,
            wall_mat=m.white_soho, glass_mat=m.glass_cwtc, rng=rng, yaw=0.08, recess=0.30,
        )


def _sculpt_curtain_tower(
    scope: TransformScope,
    cx: float,
    cy: float,
    w: float,
    d: float,
    h: float,
    glass_mat: int,
    mullion_mat: int,
    louver_mat: int,
    crown_mat: int,
    rng: random.Random,
    yaw: float = 0.0,
    taper: float = 0.0,
    spire_h: float = 0.0,
) -> None:
    tw = scope.child((cx, cy, 0.0), yaw)
    n_seg = 24
    n_tiers = max(12, int(round(h / 4.4)))
    rings = []
    for ti in range(n_tiers + 1):
        z = h * ti / n_tiers
        scale = 1.0 - taper * (z / h)
        rings.append([(x, y, z) for x, y in _superellipse_ring(w * 0.5 * scale, d * 0.5 * scale, n_seg, power=5.5)])
    verts = [pt for r in rings for pt in r]
    faces, mats, seeds = [], [], []
    for ti in range(n_tiers):
        b0, b1 = ti * n_seg, (ti + 1) * n_seg
        is_mech = (ti > 4 and ti % 14 == 0) or ti >= n_tiers - 2
        fmat = louver_mat if is_mech else glass_mat
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
            mats.append(fmat)
            seeds.append(rng.random())
    tw.mesh(verts, faces, mats, seed_val=seeds)
    for j in range(0, n_seg, 2):
        p0 = rings[0][j]
        p1 = rings[-1][j]
        tw.beam((p0[0] * 1.01, p0[1] * 1.01, 0.0), (p1[0] * 1.01, p1[1] * 1.01, h + 3.5), 0.34, 0.38, mullion_mat)
    sc_top = 1.0 - taper
    tw.prism(_superellipse_ring(w * 0.42 * sc_top, d * 0.42 * sc_top, 16, power=5.0), h - 8.0, h + 3.2, crown_mat)
    if spire_h > 0.0:
        tw.cylinder((0, 0, h), (0, 0, h + spire_h), 0.65, mullion_mat, segments=10, r2=0.15)


def build_cbd_ring_towers(ir: DistrictIR, m: SimpleNamespace) -> None:
    """5. High-Rise Ring Framing China Zun & CCTV: Samsung (260m), Sunshine (228m), CP Center Twins (238m), FFC (265m), Kerry Twins, SK Tower."""
    ring_specs = [
        # (way_id, name, cx, cy, w, d, h, glass_mat, fin_mat, taper, spire_h)
        (764434414, "三星大厦_260m", 167.4, 38.0, 62.0, 48.0, 260.0, m.glass_dark, m.fin_silver, 0.04, 0.0),
        (764434416, "阳光金融中心_228m", 165.1, 120.9, 54.0, 54.0, 228.0, m.glass_zun, m.fin_champagne, 0.06, 0.0),
        (599547915, "正大中心北塔_238m", 460.2, 120.7, 46.0, 46.0, 238.0, m.glass_cwtc, m.fin_silver, 0.08, 0.0),
        (662019986, "正大中心南塔_238m", 459.2, 38.0, 46.0, 46.0, 238.0, m.glass_cwtc, m.fin_silver, 0.08, 0.0),
        (338085198, "财富金融中心FFC_265m", -188.2, 659.6, 44.0, 58.0, 265.0, m.glass_zun, m.fin_silver, 0.05, 0.0),
        (156297781, "京广大厦_209m", -179.8, 931.3, 52.0, 48.0, 209.0, m.glass_cwtc, m.fin_silver, 0.06, 0.0),
        (764434361, "中国人寿金融中心_190m", 543.6, -76.2, 38.0, 58.0, 190.0, m.glass_zun, m.fin_champagne, 0.03, 0.0),
        (33459296, "SK大厦_133m", -494.9, -484.8, 76.0, 42.0, 133.0, m.glass_dark, m.fin_silver, 0.0, 0.0),
        (0, "北京嘉里中心南塔", -225.0, 252.0, 38.0, 38.0, 132.0, m.glass_cwtc, m.fin_silver, 0.05, 26.0),
        (0, "北京嘉里中心北塔", -226.0, 326.0, 38.0, 38.0, 132.0, m.glass_cwtc, m.fin_silver, 0.05, 26.0),
    ]
    ring_batch = ir.batch("地标_国贸核心区超高层集群_CBDRingTowers")
    rng = random.Random(260238)
    for wid, _nm, cx, cy, w, d, h, gmat, fmat, tap, sp_h in ring_specs:
        if wid:
            ir.skip_osm_way(wid)
        hw, hd = w * 0.5 + 3.0, d * 0.5 + 3.0
        ir.exclude_footprint([(cx - hw, cy - hd), (cx + hw, cy - hd), (cx + hw, cy + hd), (cx - hw, cy + hd)], pad_m=1.0)
        _sculpt_curtain_tower(ring_batch, cx, cy, w, d, h, gmat, fmat, m.louver_dark, m.crown_gold, rng, taper=tap, spire_h=sp_h)


def build_all_hd_landmarks(ir: DistrictIR) -> None:
    ir.category = "00_HD_Landmarks"
    m = create_landmark_palette(ir)
    build_citic_china_zun(ir, m)
    build_cctv_and_tvcc(ir, m)
    build_cwtc_complex(ir, m)
    build_yintai_and_jianwai_soho(ir, m)
    build_cbd_ring_towers(ir, m)
