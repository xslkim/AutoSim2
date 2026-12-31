"""Tier-1 True-Scale Bespoke Hero Landmarks for Global Unified Wangjing (`wangjing-master`).

Every landmark is built directly in Guomao ENU (`+X` East, `+Y` North, `+Z` Up m) on its
exact GIS/BEV footprint from `bev_plan.py` at its true physical meter height:
  - 望京 SOHO (`T3=200m`, `T2=127m`, `T1=118m`, `P1=15.2m`, `P2=14.6m`, sunken frosted-glass canopy, radial granite plaza, foreground cedar)
  - 望京绿地中心 (`主塔=260m` 3D faceted diagrid, `4F折面裙房=19.2m` with wide hexagonal atrium + louvers + jade glass + hoarding, `A/B座=112m`)
  - 保利国际广场 (`T1=161m`, `T2=108m`, `T3=96m` SOM elliptical diamond-diagrid lantern towers)
  - 阿里中心·望京 (`A座=161m`, `B座=136m`), 金辉大厦 (`170m`), 浦项中心 POSCO (`154.8m & 119.4m` twin curved vent-corner towers)
  - 望京华彩商业中心·万象汇 (`61.5m` Holiday Inn Express box-frame slab + 4F double-curved mall podium + C08-D canopy + 7-step `Z=1.05m` parking terrace + white rabbit statue)
  - 华彩国际公寓 (`79.5-81m` E-W narrow-end terracotta & bay-window residential slabs) & 叶青大厦转角裙楼 (`23m`)
  - 望京西园四区双拱冠高层群 (`80-83m` twin-arch & cantilevered-balcony towers) & 望京街韩国城2F餐饮底商长廊 (`8.85m` + NW glass sunroom)
"""

from __future__ import annotations

import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.storefront import display as storefront_display


def make_hero_palette(ir: Any) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.68, metal: float = 0.0, emit: float = 0.0, tile_m: float = 3.0) -> int:
        return ir.mat(f"WJM_H_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        # SOHO ribbons, mullions, frosted canopy & granite plaza
        "soho_alu": m("soho_alu", "#eef1f6", "paint", rough=0.25, metal=0.16),
        "soho_alu_hi": m("soho_alu_hi", "#e0e5ec", "paint", rough=0.28, metal=0.18),
        "soho_soffit": m("soho_soffit", "#7d8691", "metal", rough=0.38, metal=0.32),
        "soho_coping": m("soho_coping", "#cbd2d9", "metal", rough=0.30, metal=0.46),
        "soho_louver": m("soho_louver", "#2c333c", "metal", rough=0.44, metal=0.45),
        "col_white": m("col_white", "#eaedf2", "paint", rough=0.32, metal=0.08),
        "mullion_dark": m("mullion_dark", "#1e242c", "metal", rough=0.40, metal=0.52),
        "mullion_silver": m("mullion_silver", "#c8d0d8", "metal", rough=0.30, metal=0.62),
        "sign_dark": m("sign_dark", "#1a2028", "metal", rough=0.32, metal=0.48),
        "sign_white": m("sign_white", "#f4f5f7", "plain", rough=0.30, emit=0.45),
        "sign_gold": m("sign_gold", "#e5bc54", "paint", rough=0.34, metal=0.28, emit=0.28),
        "sign_red": m("sign_red", "#d92b24", "paint", rough=0.34, emit=0.38),
        "sign_orange": m("sign_orange", "#e65525", "paint", rough=0.34, emit=0.30),
        "sign_green": m("sign_green", "#1d783d", "paint", rough=0.38, emit=0.24),
        "glass_frosted": m("glass_frosted", "#c5d2cf", "glass", rough=0.18, metal=0.05),
        "glass_clear": m("glass_clear", "#92b6cd", "glass", rough=0.05, metal=0.18),
        "glass_crystal_sky": m("podium_crystal_clear", "#a4cae3", "glass", rough=0.04, metal=0.34),
        "glass_shop_clear": m("shop_detail_clear", "#92b2c2", "glass", rough=0.05, metal=0.08),
        "glass_atrium": m("glass_atrium", "#84aec8", "glass", rough=0.05, metal=0.24),
        "truss_steel": m("truss_steel", "#454f56", "metal", rough=0.42, metal=0.42),
        # Greenland & Poly diagrid, crystal podium, weathered dark forest-green corrugated hoarding
        "diagrid_white": m("diagrid_white", "#eff4f9", "paint", rough=0.22, metal=0.22),
        "glass_jade": m("glass_jade", "#9ec1c9", "facade_glass", rough=0.08, metal=0.36),
        "glass_jade_lt": m("glass_jade_lt", "#b2d1d9", "facade_glass", rough=0.07, metal=0.38),
        "glass_mirror": m("sky_glass_mirror", "#b8d4e8", "facade_glass", rough=0.05, metal=0.52),
        "led_black": m("led_black", "#1e232a", "plain", rough=0.44, metal=0.12),
        "hoard_green": m("hoard_corrug_forest", "#214b30", "plain", rough=0.62, tile_m=1.25),
        "hoard_dark": m("hoard_corrug_dark", "#1b3f28", "plain", rough=0.66, tile_m=1.25),
        "hoard_post": m("hoard_steel_post", "#2a352e", "metal", rough=0.52, metal=0.35),
        "haz_yellow": m("haz_yellow", "#c89b28", "paint", rough=0.54),
        "haz_black": m("haz_black", "#232629", "plain", rough=0.76),
        # POSCO, Alibaba, JinHui, YeQing (bright silver-white aluminum & sky-silver curtain walls)
        "posco_silver": m("posco_silver", "#e8eef5", "metal", rough=0.23, metal=0.30),
        "posco_spandrel": m("posco_spandrel", "#d8e1ea", "metal", rough=0.26, metal=0.36),
        "posco_vent": m("posco_vent", "#2c3642", "metal", rough=0.46, metal=0.42),
        "warm_stone": m("warm_stone", "#dfd5c3", "plain", rough=0.66),
        "warm_stone_dk": m("warm_stone_dk", "#bfb29c", "plain", rough=0.70),
        "rust_stone": m("rust_stone", "#6d4635", "plain", rough=0.74),
        # Huacai Commercial Center & Holiday Inn Express
        "hc_charcoal": m("hc_charcoal", "#2d343e", "metal", rough=0.34, metal=0.34),
        "hc_trim": m("hc_trim", "#3d4552", "metal", rough=0.32, metal=0.42),
        "hc_pilaster": m("hc_pilaster", "#363e4a", "metal", rough=0.34, metal=0.38),
        "hc_bronze_rib": m("hc_bronze_rib", "#2c2523", "metal", rough=0.36, metal=0.38),
        "hc_bronze_lt": m("hc_bronze_lt", "#463a35", "metal", rough=0.32, metal=0.44),
        "hc_ice_cyan": m("hc_ice_cyan", "#bcebe6", "plain", rough=0.26, emit=0.52),
        "hc_gold_csc": m("hc_gold_csc", "#edb932", "paint", rough=0.28, metal=0.34, emit=0.38),
        "hc_hotel_glass": m("hc_hotel_glass", "#54748e", "facade_glass", rough=0.06, metal=0.44),
        "hc_crown_frieze": m("hc_crown_frieze", "#9ab6cc", "facade_glass", rough=0.07, metal=0.42),
        "ad_crimson": m("ad_crimson", "#c92f1b", "plain", rough=0.46, emit=0.34),
        "ad_amber": m("ad_amber", "#eb8123", "plain", rough=0.44, emit=0.40),
        "ad_black": m("ad_black", "#181a1f", "plain", rough=0.48),
        "ad_wood": m("ad_wood", "#783828", "plain", rough=0.64),
        # Huacai International Apartments & Xiyuan-4 Towers & Koreatown 2F Retail
        "apt_brick_red": m("apt_brick_red", "#6e3e35", "plain", rough=0.74),
        "apt_tan_spine": m("apt_tan_spine", "#9c8977", "plain", rough=0.70),
        "apt_tan_band": m("apt_tan_band", "#b8a693", "plain", rough=0.66),
        "xy_white": m("xy_white", "#e5e4dd", "plain", rough=0.70),
        "xy_ivory": m("xy_ivory", "#d6d4cb", "plain", rough=0.74),
        "xy_beige": m("xy_beige", "#ded1bc", "plain", rough=0.72),
        "xy_recess": m("xy_recess", "#595e65", "plain", rough=0.80),
        "kt_grey": m("kt_grey", "#bcc2ca", "plain", rough=0.72),
        "kt_cornice": m("kt_cornice", "#9fa6af", "plain", rough=0.74),
        "kt_crimson": m("kt_crimson", "#8f2326", "plain", rough=0.52),
        "kt_navy": m("kt_navy", "#1f3a5e", "plain", rough=0.54),
        # Interiors, daytime window blinds/curtains, plinths, granite plazas & foliage
        "interior_dark": m("interior_dark", "#1a2028", "plain", rough=0.84),
        "interior_office": m("interior_office_blinds", "#8d9ba8", "plain", rough=0.64),
        "interior_slab": m("interior_slab", "#bfc7cf", "plain", rough=0.66),
        "interior_glow": m("interior_glow", "#f2e1c4", "plain", rough=0.36, emit=0.62),
        "shelf_wood": m("shelf_wood", "#bfa487", "plain", rough=0.62),
        "merch_teal": m("merch_teal", "#2b747d", "paint", rough=0.42),
        "plinth_granite": m("plinth_granite", "#55585d", "plain", rough=0.78),
        "plaza_lt": m("plaza_lt", "#aeb2b7", "plain", rough=0.71),
        "plaza_dk": m("plaza_dk", "#7a7e84", "plain", rough=0.75),
        "step_lt": m("step_lt", "#b2afa8", "plain", rough=0.72),
        "step_dk": m("step_dk", "#78756e", "plain", rough=0.78),
        "rabbit_white": m("rabbit_white", "#f1f3f6", "plain", rough=0.44),
        "soho_sign_halo": m("soho_sign_halo", "#f7f9fc", "plain", rough=0.22, emit=0.88),
        "soho_monument_silver": m("soho_monument_silver", "#e5eaf0", "metal", rough=0.22, metal=0.68),
        "lawn_green": m("lawn_green", "#4e6e3d", "plain", rough=0.85, tile_m=4.0),
        "lawn_winter": m("lawn_winter", "#63724b", "plain", rough=0.85, tile_m=4.0),
        "terracotta_warm": m("terracotta_warm", "#c46c4d", "plain", rough=0.66),
        "travertine_beige": m("travertine_beige", "#dfd4be", "plain", rough=0.64),
        "twig_winter": m("hero_winter_branch_wood", "#786b5c", "plain", rough=0.84),
        "bark": m("cedar_bark", "#544a3f", "plain", rough=0.88),
        "pine0": m("cedar_pine0", "#1f3622", "leaf", rough=0.76),
        "pine1": m("cedar_pine1", "#2b472c", "leaf", rough=0.74),
        "pine2": m("cedar_pine2", "#385735", "leaf", rough=0.72),
    }
    p["blind_tones"] = [
        m(f"win_blind_{i}", c, "plain", rough=0.62)
        for i, c in enumerate(("#8a98a6", "#a6b2bd", "#c2c9cf", "#6e7d8c", "#cfc9bd"))
    ]
    p["soho_glass"] = [
        m(f"soho_gls_{i}", c, "facade_glass", rough=0.07 + 0.010 * i, metal=0.46)
        for i, c in enumerate(("#4a6b84", "#587c96", "#3f5d75", "#688ca6"))
    ]
    p["diagrid_glass"] = [
        m(f"diag_gls_{i}", c, "facade_glass", rough=0.06 + 0.010 * i, metal=0.50)
        for i, c in enumerate(("#9cc0da", "#b2d0e6", "#86adc9", "#c7dfef"))
    ]
    p["silver_glass"] = [
        m(f"silv_gls_{i}", c, "facade_glass", rough=0.06 + 0.010 * i, metal=0.50)
        for i, c in enumerate(("#7fa6c4", "#93b7d2", "#6d95b4", "#a6c7df"))
    ]
    p["dark_glass"] = [
        m(f"dark_gls_{i}", c, "facade_glass", rough=0.08 + 0.012 * i, metal=0.45)
        for i, c in enumerate(("#4b667c", "#59768d", "#3e5669", "#66839a"))
    ]
    p["apt_glass"] = [
        m(f"apt_gls_{i}", c, "facade_glass", rough=0.10 + 0.012 * i, metal=0.35)
        for i, c in enumerate(("#4c6070", "#5b7182", "#3f5160", "#698092"))
    ]
    return p


# ---------------------------------------------------------------------------
# Geometric Utilities in Direct Guomao ENU
# ---------------------------------------------------------------------------

def _largest_poly(geom: Any) -> Polygon:
    parts = [pt for pt in s.get_parts(geom) if isinstance(pt, Polygon) and pt.area > 1.0]
    return orient(max(parts, key=lambda g: g.area), sign=1.0)


def _smooth_resampled_ring(poly: Polygon, n_pts: int = 64, smooth_iters: int = 3) -> Tuple[List[Tuple[float, float]], List[Tuple[float, float]]]:
    """Resample exterior ring uniformly by arc length and smooth while preserving exact centroid & area."""
    p = _largest_poly(poly)
    line = p.exterior
    total_len = line.length
    pts = np.array([line.interpolate((k / n_pts) * total_len).coords[0] for k in range(n_pts)], dtype=np.float64)
    c0 = np.array([p.centroid.x, p.centroid.y], dtype=np.float64)
    area0 = max(1.0, p.area)

    for _ in range(smooth_iters):
        pts = 0.22 * np.roll(pts, 1, axis=0) + 0.56 * pts + 0.22 * np.roll(pts, -1, axis=0)

    # Restore exact centroid & area
    c1 = pts.mean(axis=0)
    pts = pts - c1 + c0
    x, y = pts[:, 0], pts[:, 1]
    area1 = 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))
    if area1 > 1.0:
        pts = c0 + (pts - c0) * math.sqrt(area0 / area1)

    # Ensure CCW
    x, y = pts[:, 0], pts[:, 1]
    signed_area = 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    if signed_area < 0:
        pts = pts[::-1]

    ring = [(float(px), float(py)) for px, py in pts]
    normals: List[Tuple[float, float]] = []
    for k in range(n_pts):
        x_prev, y_prev = ring[(k - 1) % n_pts]
        x_next, y_next = ring[(k + 1) % n_pts]
        tx, ty = x_next - x_prev, y_next - y_prev
        tl = max(1e-6, math.hypot(tx, ty))
        normals.append((ty / tl, -tx / tl))
    return ring, normals


def _oriented_rect_spec(poly: Polygon, prefer_front_enu: Tuple[float, float] = (0.0, -1.0)) -> Tuple[float, float, float, float, float]:
    """Return `(cx, cy, width, depth, yaw_rad)` where local `-Y` points closest to `prefer_front_enu`."""
    p = _largest_poly(poly)
    mrr = orient(p.minimum_rotated_rectangle, sign=1.0)
    coords = list(mrr.exterior.coords)[:-1]
    if len(coords) < 4:
        b0, b1, b2, b3 = p.bounds
        coords = [(b0, b1), (b2, b1), (b2, b3), (b0, b3)]
    cx = sum(pt[0] for pt in coords) * 0.25
    cy = sum(pt[1] for pt in coords) * 0.25

    best = None
    fx, fy = prefer_front_enu
    for i in range(4):
        p0 = coords[i]
        p1 = coords[(i + 1) % 4]
        p2 = coords[(i + 2) % 4]
        ex, ey = p1[0] - p0[0], p1[1] - p0[1]
        w = max(1.0, math.hypot(ex, ey))
        # Outward normal of CCW edge p0->p1 is (ey/w, -ex/w)
        nx, ny = ey / w, -ex / w
        d = max(1.0, math.hypot(p2[0] - p1[0], p2[1] - p1[1]))
        score = nx * fx + ny * fy
        if best is None or score > best[0]:
            yaw = math.atan2(nx, -ny)
            best = (score, cx, cy, w, d, yaw)
    assert best is not None
    return best[1], best[2], best[3], best[4], best[5]


def _inset_ring(pts: Sequence[Tuple[float, float]], nrms: Sequence[Tuple[float, float]], offset: float) -> List[Tuple[float, float]]:
    return [(x + offset * nx, y + offset * ny) for (x, y), (nx, ny) in zip(pts, nrms)]


def _band(scope: Any, r0: Sequence[Tuple[float, float]], r1: Sequence[Tuple[float, float]], z0: float, z1: float, mat: int | Sequence[int], smooth: bool = True) -> None:
    n = len(r0)
    verts = [(x, y, z0) for x, y in r0] + [(x, y, z1) for x, y in r1]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    scope.mesh(verts, faces, mat, smooth=smooth)


def _annulus(scope: Any, r_in: Sequence[Tuple[float, float]], r_out: Sequence[Tuple[float, float]], z: float, mat: int, face_up: bool = True) -> None:
    n = len(r_in)
    verts = [(x, y, z) for x, y in r_in] + [(x, y, z) for x, y in r_out]
    if face_up:
        faces = [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]
    else:
        faces = [(n + k, k, (k + 1) % n, n + (k + 1) % n) for k in range(n)]
    scope.mesh(verts, faces, mat, smooth=False)


def _place_ring_text(scope: Any, items: Sequence[Tuple[str, float, float]], ring: Sequence[Tuple[float, float]], nrms: Sequence[Tuple[float, float]], z: float, proud: float, mat: int, target_dir: Tuple[float, float]) -> None:
    n = len(ring)
    tx, ty = target_dir
    best_k = max(range(n), key=lambda k: nrms[k][0] * tx + nrms[k][1] * ty)
    pa, pb = ring[(best_k - 1) % n], ring[(best_k + 1) % n]
    seg_arc = max(0.35, 0.5 * math.hypot(pb[0] - pa[0], pb[1] - pa[1]))
    for ch, arc_off, ch_h in items:
        fk = (best_k + arc_off / seg_arc) % n
        k0 = int(math.floor(fk)) % n
        k1 = (k0 + 1) % n
        t = fk - math.floor(fk)
        px = (1.0 - t) * ring[k0][0] + t * ring[k1][0]
        py = (1.0 - t) * ring[k0][1] + t * ring[k1][1]
        nx = (1.0 - t) * nrms[k0][0] + t * nrms[k1][0]
        ny = (1.0 - t) * nrms[k0][1] + t * nrms[k1][1]
        nl = max(1e-6, math.hypot(nx, ny))
        nx, ny = nx / nl, ny / nl
        yaw = math.atan2(nx, -ny)
        scope.text_3d(ch, (px + proud * nx, py + proud * ny, z), ch_h, mat, local_yaw=yaw, max_width=ch_h * 1.15, bold=True, depth=0.14)


def _quad_x(scope: Any, x: float, y0: float, y1: float, z0: float, z1: float, mat: int, face_east: bool = True) -> None:
    if face_east:
        scope.quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), mat)
    else:
        scope.quad((x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1), mat)


def _quad_y(scope: Any, x0: float, x1: float, y: float, z0: float, z1: float, mat: int, face_south: bool = True) -> None:
    if face_south:
        scope.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), mat)
    else:
        scope.quad((x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), mat)


# ---------------------------------------------------------------------------
# 1. WANGJING SOHO (T1=118m, T2=127m, T3=200m, P1=15.2m, P2=14.6m + Plaza)
# ---------------------------------------------------------------------------

def _build_soho_tower_on_osm(
    scope: Any,
    p: Dict[str, Any],
    poly: Polygon,
    height_m: float,
    levels: int,
    hero_kind: str,
) -> None:
    n_pts = 84 if hero_kind == "soho_t3" else 76
    base_ring, _ = _smooth_resampled_ring(poly, n_pts=n_pts, smooth_iters=3)
    pts_arr = np.asarray(base_ring, dtype=np.float64)
    c_base = pts_arr.mean(axis=0)
    centered = pts_arr - c_base
    # PCA principal axes of the smoothed GIS pebble footprint
    cov = np.cov(centered.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    v_minor = eigvecs[:, 0]
    v_major = eigvecs[:, 1]

    u_coords = centered @ v_major
    v_coords = centered @ v_minor

    if hero_kind == "soho_t3":
        end_u, end_v, t_pow = 0.44, 0.48, 2.05
        peak_shift = np.array([-1.5, 2.0])
    elif hero_kind == "soho_t1":
        # Long 187m sweeping ridge tapering toward its central-NW peak
        end_u, end_v, t_pow = 0.22, 0.45, 1.55
        peak_shift = np.array([-6.0, 4.0])
    else:  # soho_t2
        end_u, end_v, t_pow = 0.28, 0.46, 1.68
        peak_shift = np.array([2.0, -3.0])

    z_base = 0.16
    fl_h = (height_m - z_base) / max(1, levels)
    recess_m = 0.48
    rng = Random(hero_kind)

    def ring_at_z(z_val: float) -> Tuple[List[Tuple[float, float]], List[Tuple[float, float]]]:
        s_f = max(0.0, min(1.0, (z_val - z_base) / max(0.1, height_m - z_base)))
        prof = max(0.0, 1.0 - (s_f ** t_pow)) ** 0.68
        su = end_u + (1.0 - end_u) * prof
        sv = end_v + (1.0 - end_v) * prof
        c_now = c_base + peak_shift * (s_f ** 1.25)
        twist = math.radians(3.5) * s_f
        ct, st = math.cos(twist), math.sin(twist)
        uu = u_coords * su
        vv = v_coords * sv
        ur = ct * uu - st * vv
        vr = st * uu + ct * vv
        xy = c_now + np.outer(ur, v_major) + np.outer(vr, v_minor)
        ring = [(float(px), float(py)) for px, py in xy]
        nrms: List[Tuple[float, float]] = []
        for k in range(n_pts):
            xa, ya = ring[(k - 1) % n_pts]
            xb, yb = ring[(k + 1) % n_pts]
            tx, ty = xb - xa, yb - ya
            tl = max(1e-6, math.hypot(tx, ty))
            nrms.append((ty / tl, -tx / tl))
        return ring, nrms

    r_g0, n_g0 = ring_at_z(z_base)
    r_g0_in = _inset_ring(r_g0, n_g0, -recess_m)
    _band(scope, r_g0_in, r_g0_in, 0.0, z_base + 0.25, p["plinth_granite"], smooth=True)

    louver_fl = 3  # 4F dark mechanical louver band characteristic of Wangjing SOHO
    for fl in range(levels):
        z0 = z_base + fl * fl_h
        win_h = fl_h * 0.56
        zw1 = z0 + win_h
        zr1 = z0 + fl_h
        zrm = 0.54 * zw1 + 0.46 * zr1

        rw0, nw0 = ring_at_z(z0)
        rw1, nw1 = ring_at_z(zw1)
        rrm, nrm = ring_at_z(zrm)
        rr1, nr1 = ring_at_z(zr1)

        wave = 0.06 * math.sin(fl * 1.15)
        gl0 = _inset_ring(rw0, nw0, -recess_m)
        gl1 = _inset_ring(rw1, nw1, -recess_m)
        core0 = _inset_ring(rw0, nw0, -(recess_m + 0.65))
        core1 = _inset_ring(rw1, nw1, -(recess_m + 0.65))

        _band(scope, core0, core1, z0, zw1, p["blind_tones"][fl % 5], smooth=True)
        if fl % 2 == 0 or fl < 6:
            _annulus(scope, core0, gl0, z0 + 0.02, p["interior_slab"], face_up=True)

        if fl == louver_fl:
            _band(scope, gl0, gl1, z0 + 0.015, zw1 - 0.015, p["soho_louver"], smooth=True)
        else:
            gmat = p["soho_glass"][(fl + rng.randrange(2)) % 4]
            _band(scope, gl0, gl1, z0 + 0.015, zw1 - 0.015, gmat, smooth=True)

        mull_step = 2
        for k in range(0, n_pts, mull_step):
            mx = 0.5 * (gl0[k][0] + gl1[k][0]) + 0.03 * nw0[k][0]
            my = 0.5 * (gl0[k][1] + gl1[k][1]) + 0.03 * nw0[k][1]
            scope.box((mx, my, 0.5 * (z0 + zw1)), (0.075, 0.075, win_h - 0.02), p["mullion_dark"])

        nose0 = _inset_ring(rw1, nw1, -0.02 + wave)
        nose_pk = _inset_ring(rrm, nrm, +0.07 + wave)
        nose1 = _inset_ring(rr1, nr1, -0.02 + wave)
        gl_top = _inset_ring(rr1, nr1, -recess_m)

        _annulus(scope, gl1, nose0, zw1, p["soho_soffit"], face_up=False)
        _band(scope, nose0, nose_pk, zw1, zrm, p["soho_alu"], smooth=True)
        _band(scope, nose_pk, nose1, zrm, zr1, p["soho_alu_hi"], smooth=True)
        _annulus(scope, gl_top, nose1, zr1, p["soho_coping"], face_up=True)
        # Fine vertical aluminum panel seam grooves on lower 18 stories for 36 deg closeup (`Ref_WJ_detail_01`)
        if fl < 18:
            for k in range(0, n_pts, 2):
                sx = nose_pk[k][0] + 0.012 * nrm[k][0]
                sy = nose_pk[k][1] + 0.012 * nrm[k][1]
                syaw = math.atan2(nrm[k][0], -nrm[k][1])
                scope.box((sx, sy, 0.5 * (zw1 + zr1)), (0.028, 0.035, zr1 - zw1 - 0.04), p["soho_soffit"], local_yaw=syaw)

        # Dual-side '望京 SOHO' illuminated halo crown signage on T3 (crisp from Futong East Ave ENE & Fuan West Rd WNW!)
        if hero_kind == "soho_t3" and fl == levels - 5:
            items = (("望", -11.4, 4.0), ("京", -6.7, 4.0), ("S", -1.6, 3.5), ("O", 2.3, 3.5), ("H", 6.3, 3.5), ("O", 10.2, 3.5))
            for tdir in ((0.94, 0.15), (-0.92, 0.35)):
                _place_ring_text(scope, items, nose_pk, nrm, z=zw1, proud=0.18, mat=p["sign_dark"], target_dir=tdir)
                _place_ring_text(scope, items, nose_pk, nrm, z=zw1, proud=0.26, mat=p["soho_sign_halo"], target_dir=tdir)

    rt, nt = ring_at_z(height_m)
    rc1 = _inset_ring(rt, nt, -0.75)
    rc2 = _inset_ring(rt, nt, -2.40)
    _band(scope, rc1, rc2, height_m, height_m + 0.90, p["soho_alu"], smooth=True)
    scope.poly3d([(x, y, height_m + 0.90) for x, y in rc2], p["soho_alu_hi"])


def _build_soho_pavilion_on_osm(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float, hero_kind: str) -> None:
    """3-Story staggered cantilevered Wangjing SOHO commercial pavilion (`P1` & `P2`)."""
    n_pts = 72
    base_ring, base_nrms = _smooth_resampled_ring(poly, n_pts=n_pts, smooth_iters=3)
    gl_1f = _inset_ring(base_ring, base_nrms, -1.35)
    core_1f = _inset_ring(base_ring, base_nrms, -4.20)

    _band(scope, core_1f, core_1f, 0.16, 4.10, p["interior_dark"], smooth=True)
    _annulus(scope, core_1f, base_ring, 4.08, p["soho_soffit"], face_up=False)
    _band(scope, gl_1f, gl_1f, 0.18, 4.06, p["glass_shop_clear"], smooth=True)

    for k in range(0, n_pts, 6):
        cx_p = gl_1f[k][0] + 0.45 * base_nrms[k][0]
        cy_p = gl_1f[k][1] + 0.45 * base_nrms[k][1]
        scope.cylinder((cx_p, cy_p, 0.15), (cx_p, cy_p, 4.10), 0.28, p["col_white"], segments=14)

    # 3 staggered ribbon tiers with crisp aluminum panel seam joints (`C06-D`!)
    tier_specs = (
        (0.25, 0.15, 0.15, 4.10, 5.35, 7.75, "yunhaiyao" if hero_kind == "soho_p1" else None),
        (0.65, 0.45, 0.45, 7.75, 9.05, 11.45, "soho"),
        (1.00, 0.75, 0.70, 11.45, 12.80, None, None),
    )
    prev_gl = gl_1f
    for t_idx, (dx_s, dy_s, expand, zr0, zr1, zw_top, smode) in enumerate(tier_specs):
        t_ring = [(x + dx_s + expand * nx, y + dy_s + expand * ny) for (x, y), (nx, ny) in zip(base_ring, base_nrms)]
        zrm = 0.52 * zr0 + 0.48 * zr1
        nose0 = _inset_ring(t_ring, base_nrms, -0.05)
        nose_pk = _inset_ring(t_ring, base_nrms, +0.10)
        nose1 = _inset_ring(t_ring, base_nrms, -0.04)
        _annulus(scope, prev_gl, nose0, zr0, p["soho_soffit"], face_up=False)
        _band(scope, nose0, nose_pk, zr0, zrm, p["soho_alu"], smooth=True)
        _band(scope, nose_pk, nose1, zrm, zr1, p["soho_alu_hi"], smooth=True)
        for k in range(n_pts):
            sx = nose_pk[k][0] + 0.014 * base_nrms[k][0]
            sy = nose_pk[k][1] + 0.014 * base_nrms[k][1]
            syaw = math.atan2(base_nrms[k][0], -base_nrms[k][1])
            scope.box((sx, sy, 0.5 * (zr0 + zr1)), (0.026, 0.036, zr1 - zr0 - 0.04), p["soho_soffit"], local_yaw=syaw)

        if zw_top is not None:
            gl_r = _inset_ring(t_ring, base_nrms, -0.86)
            core_r = _inset_ring(t_ring, base_nrms, -2.35)
            _annulus(scope, gl_r, nose1, zr1, p["soho_coping"], face_up=True)
            _band(scope, core_r, core_r, zr1, zw_top, p["blind_tones"][t_idx % 5], smooth=True)
            _annulus(scope, core_r, gl_r, zr1 + 0.03, p["interior_slab"], face_up=True)
            _band(scope, gl_r, gl_r, zr1 + 0.02, zw_top - 0.02, p["glass_clear"], smooth=True)
            for k in range(0, n_pts, 2):
                scope.box((gl_r[k][0] + 0.03 * base_nrms[k][0], gl_r[k][1] + 0.03 * base_nrms[k][1], 0.5 * (zr1 + zw_top)), (0.065, 0.065, zw_top - zr1 - 0.04), p["mullion_dark"])
            if smode == "soho":
                _place_ring_text(scope, (("S", -2.2, 1.05), ("O", -0.7, 1.05), ("H", 0.7, 1.05), ("O", 2.2, 1.05)), gl_r, base_nrms, 0.5 * (zr1 + zw_top), 0.12, p["sign_dark"], (0.92, -0.15))
            elif smode == "yunhaiyao":
                _place_ring_text(scope, (("云", -2.4, 0.82), ("海", -0.8, 0.82), ("肴", 0.8, 0.82)), gl_r, base_nrms, 0.5 * (zr1 + zw_top), 0.12, p["interior_glow"], (0.85, -0.45))
            prev_gl = gl_r
        else:
            roof_in = _inset_ring(t_ring, base_nrms, -1.80)
            _annulus(scope, roof_in, nose1, zr1, p["soho_coping"], face_up=True)
            cr_in = _inset_ring(t_ring, base_nrms, -4.80)
            _band(scope, roof_in, cr_in, zr1, height_m, p["soho_alu"], smooth=True)
            scope.poly3d([(x, y, height_m) for x, y in cr_in], p["soho_alu_hi"])


def build_soho_plaza_and_canopy(scope: Any, p: Dict[str, Any]) -> None:
    """Wangjing SOHO radial granite plaza, sunken frosted-glass canopy monolith (`WJ_01_facade`) & Himalayan cedar."""
    # Rotated frame matching Futong East Ave curb (`origin=(1788.0, 9372.6, 0.0)`, `rotation_deg=22.37`)
    soho_sc = scope.child((1788.0, 9372.6, 0.0), math.radians(22.37))

    # Granite forecourt plaza apron (`Z = 0.155 m`) with concentric paving bands
    soho_sc.box((-115.0, 35.0, 0.075), (196.0, 145.0, 0.155), p["plaza_lt"])
    for rad in (26.0, 38.0, 52.0, 68.0, 86.0):
        ring_pts = []
        for k in range(36):
            ang = -0.55 * math.pi + 1.15 * math.pi * (k / 35.0)
            px = max(-205.0, min(-16.2, -55.0 + rad * math.cos(ang)))
            py = max(-34.0, min(95.0, 46.0 + 0.72 * rad * math.sin(ang)))
            ring_pts.append((px, py))
        for k in range(len(ring_pts) - 1):
            soho_sc.beam((ring_pts[k][0], ring_pts[k][1], 0.157), (ring_pts[k + 1][0], ring_pts[k + 1][1], 0.157), 0.55, 0.008, p["plaza_dk"])

    # Translucent milky frosted-glass sunken-plaza canopy monolith + internal steel X-truss (`WJ_01_facade` & `WJ_detail_01`)
    y0, y1 = -1.90, 15.80
    x_bot, x_top, x_back = -26.40, -25.85, -33.20
    z0, z1 = 0.16, 5.60
    soho_sc.box((-30.1, 0.5 * (y0 + y1), 0.12), (6.4, y1 - y0, 0.20), p["interior_dark"])
    soho_sc.box((x_back + 0.2, 0.5 * (y0 + y1), 0.5 * (z0 + z1)), (0.35, y1 - y0, z1 - z0), p["interior_dark"])
    n_bays = 6
    dy = (y1 - y0) / n_bays
    for b in range(n_bays):
        ya, yb = y0 + b * dy, y0 + (b + 1) * dy
        xlo, xhi = x_bot - 0.52, x_top - 0.52
        soho_sc.beam((xlo, ya, z0 + 0.12), (xhi, ya, z1 - 0.12), 0.15, 0.15, p["truss_steel"])
        soho_sc.beam((xlo, ya + 0.12, z0 + 0.16), (xhi, yb - 0.12, z1 - 0.16), 0.13, 0.13, p["truss_steel"])
        soho_sc.beam((xlo, yb - 0.12, z0 + 0.16), (xhi, ya + 0.12, z1 - 0.16), 0.13, 0.13, p["truss_steel"])
    soho_sc.quad((x_bot, y0, z0), (x_bot, y1, z0), (x_top, y1, z1), (x_top, y0, z1), p["glass_frosted"])
    soho_sc.quad((x_back, y0, z0), (x_bot, y0, z0), (x_top, y0, z1), (x_back, y0, z1), p["glass_frosted"])
    soho_sc.quad((x_bot, y1, z0), (x_back, y1, z0), (x_back, y1, z1), (x_top, y1, z1), p["glass_frosted"])
    soho_sc.box((0.5 * (x_back + x_top), 0.5 * (y0 + y1), z1 + 0.07), (x_top - x_back + 0.16, y1 - y0 + 0.16, 0.14), p["soho_coping"])

    # Foreground tall dark-green Himalayan cedar (`雪松`, 11.8 m tall, right behind frosted canopy in `WJ_01_facade` & `WJ_detail_01`!)
    pines = (p["pine0"], p["pine1"], p["pine2"])
    evergreen_cypress(soho_sc.child((-22.5, 19.2, 0.16)), Random(91601), p["bark"], pines, height=11.8, radius=3.15)
    evergreen_cypress(soho_sc.child((-15.0, -9.8, 0.16)), Random(91602), p["bark"], pines, height=6.8, radius=1.85)

    # West & Southwest Sculpted Landscape Garden Islands + Monumental 3D Silver '望京 SOHO' Ground Sign (`SV_01_FuanWest_Back` & `BEV_01_SOHO_CBD`!)
    west_islands = (
        (1426.0, 9456.0, 17.5, 9.5, 12.0, "lawn_green"),
        (1434.0, 9406.0, 18.0, 10.0, -14.0, "lawn_winter"),
        (1468.0, 9492.0, 22.0, 11.5, 18.0, "lawn_green"),
        (1476.0, 9436.0, 24.0, 11.0, -8.0, "lawn_green"),
        (1466.0, 9378.0, 21.0, 10.5, 15.0, "lawn_winter"),
        (1514.0, 9468.0, 19.0, 9.5, -18.0, "lawn_winter"),
        (1522.0, 9332.0, 24.0, 11.0, 8.0, "lawn_green"),
    )
    for idx_i, (icx, icy, rx, ry, rot_d, lk) in enumerate(west_islands):
        isc = scope.child((icx, icy, 0.155), math.radians(rot_d))
        pts_out = [(rx * math.cos(2.0 * math.pi * k / 24), ry * math.sin(2.0 * math.pi * k / 24)) for k in range(24)]
        pts_in = [(0.92 * x, 0.92 * y) for x, y in pts_out]
        _band(isc, pts_out, pts_in, 0.0, 0.34, p["soho_alu_hi"], smooth=True)
        _annulus(isc, pts_in, pts_out, 0.34, p["soho_coping"], face_up=True)
        isc.poly3d([(x, y, 0.32) for x, y in pts_in], p[lk])
        # Plant winter trees & evergreen conifers on each garden island
        for kt_i, tx_o in enumerate((-0.52 * rx, 0.0, 0.52 * rx)):
            ty_o = (0.22 if kt_i % 2 == 0 else -0.20) * ry
            if (idx_i + kt_i) % 3 == 0:
                evergreen_cypress(isc.child((tx_o, ty_o, 0.32)), Random(91700 + idx_i * 10 + kt_i), p["bark"], pines, height=6.4 + 0.8 * (kt_i % 2), radius=1.65)
            else:
                winter_street_tree(isc.child((tx_o, ty_o, 0.32)), Random(91800 + idx_i * 10 + kt_i), p["bark"], p["twig_winter"], scale=0.96, fine_branches=(idx_i < 4))

    # Monumental freestanding 3D silver '望京 SOHO' ground sign facing Fuan West Rd (`SV_01_FuanWest_Back`!)
    mon = scope.child((1413.5, 9431.5, 0.155), -0.5 * math.pi - math.radians(7.9))
    mon.box((0.0, 0.0, 0.28), (11.6, 1.35, 0.56), p["plinth_granite"])
    mon.box((0.0, 0.0, 0.60), (11.2, 1.05, 0.10), p["soho_coping"])
    mon.text_3d("望京 SOHO", (0.0, -0.28, 1.48), 1.65, p["soho_monument_silver"], local_yaw=0.0, max_width=10.2, bold=True, depth=0.32)
    mon.text_3d("WANGJING SOHO", (0.0, -0.34, 0.34), 0.34, p["soho_sign_halo"], local_yaw=0.0, max_width=7.5, bold=True, depth=0.05)


def _build_soho_east_corner_retail(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """2F Warm-Terracotta & White-Frame Corner Retail Building on East Side of Futong East Ave (`WJ_01_axis` left foreground!)."""
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.925, -0.381))  # Facing WSW toward Futong East Ave
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d
    z_1f = 4.55
    z_top = max(9.6, height_m)

    sc.box((0.0, 0.0, 0.20), (w + 0.4, d + 0.4, 0.40), p["plinth_granite"])
    sc.box((0.0, 0.4, 0.5 * z_top), (max(2.0, w - 1.2), max(2.0, d - 1.4), z_top - 0.2), p["interior_dark"])
    # Warm-terracotta upper masonry body + crisp white architectural portal frame
    sc.box((0.0, 0.0, 0.5 * (z_1f + z_top)), (w, d, z_top - z_1f), p["terracotta_warm"])
    sc.box((0.0, 0.0, z_1f + 0.22), (w + 0.32, d + 0.32, 0.44), p["col_white"])
    sc.box((0.0, 0.0, z_top + 0.22), (w + 0.42, d + 0.42, 0.44), p["col_white"])

    # 1F clear recessed shopfronts + white columns + dark brand sign fascia
    _quad_y(sc, -hw + 0.5, hw - 0.5, -hd + 0.45, 0.35, z_1f - 0.65, p["glass_shop_clear"], face_south=True)
    _quad_x(sc, -hw + 0.45, -hd + 0.5, hd - 0.5, 0.35, z_1f - 0.65, p["glass_shop_clear"], face_east=False)
    n_bays = max(3, int(round(w / 5.6)))
    disp_tones = (p["sign_orange"], p["sign_gold"], p["col_white"])
    for kb in range(n_bays + 1):
        px = -hw + w * kb / n_bays
        sc.box((px, -hd + 0.12, 0.5 * z_top), (0.52, 0.46, z_top), p["col_white"])
        if kb < n_bays:
            bcx = -hw + w * (kb + 0.5) / n_bays
            storefront_display(sc.child((bcx, -hd + 0.72, 0.32), 0.0), min(4.2, w / n_bays - 0.8), kb + 1, p["mullion_dark"], p["interior_glow"], p["shelf_wood"], disp_tones, clear_depth=1.8)
            _quad_y(sc, bcx - 0.36 * (w / n_bays), bcx + 0.36 * (w / n_bays), -hd - 0.04, z_1f + 0.85, z_top - 0.75, p["silver_glass"][kb % 4], face_south=True)
            sc.box((bcx, -hd - 0.06, 0.5 * (z_1f + 0.85 + z_top - 0.75)), (0.10, 0.12, z_top - z_1f - 1.6), p["col_white"])
    sc.box((0.0, -hd - 0.08, z_1f - 0.32), (w - 0.4, 0.28, 0.72), p["sign_dark"])
    sc.text_3d("嫣然天使儿童医院 · 宝星商业", (0.0, -hd - 0.25, z_1f - 0.32), 0.42, p["sign_white"], local_yaw=0.0, max_width=w * 0.82, bold=True, depth=0.04)
    # Return NW side 2F windows (`Ref_WJ_01_axis` direct view of corner!)
    n_side = max(2, int(round(d / 5.2)))
    for ks in range(n_side + 1):
        py = -hd + d * ks / n_side
        sc.box((-hw + 0.12, py, 0.5 * z_top), (0.46, 0.52, z_top), p["col_white"])
        if ks < n_side:
            bcy = -hd + d * (ks + 0.5) / n_side
            _quad_x(sc, -hw - 0.04, bcy - 0.35 * (d / n_side), bcy + 0.35 * (d / n_side), z_1f + 0.85, z_top - 0.75, p["silver_glass"][ks % 4], face_east=False)


# ---------------------------------------------------------------------------
# 2. WANGJING GREENLAND CENTER (260m Diagrid Supertall + 4F Folded Podium + A/B)
# ---------------------------------------------------------------------------

def _build_greenland_supertall(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """260.0 m SOM Crystalline Trapezoidal/Diamond-Diagrid Supertall on `w860279451`."""
    cx, cy, w0, d0, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.68, -0.73))  # SW toward Hongtai East St
    sc = scope.child((cx, cy, 0.0), yaw)
    hw_base = 0.5 * min(44.0, max(w0, d0) * 0.96)
    hw_top = hw_base * 0.72
    z_base = 4.50
    z_diag_top = height_m - 10.5
    n_tiers = 48
    n_bays = 8
    dh = (z_diag_top - z_base) / n_tiers

    def hw_at(z_val: float) -> float:
        t = max(0.0, min(1.0, (z_val - z_base) / max(1.0, z_diag_top - z_base)))
        return hw_base + (hw_top - hw_base) * t

    # 1F Glazed Lobby + V-Brace Diagrid Transfer Struts (`C07-R` lower landing!)
    sc.box((0.0, 0.0, 0.22), (2.0 * hw_base + 0.5, 2.0 * hw_base + 0.5, 0.44), p["plinth_granite"])
    sc.box((0.0, 0.0, 0.5 * z_diag_top), (2.0 * hw_top - 1.6, 2.0 * hw_top - 1.6, z_diag_top - 0.3), p["interior_office"])
    _quad_y(sc, -hw_base + 0.5, hw_base - 0.5, -hw_base + 0.45, 0.25, z_base, p["glass_clear"], face_south=True)
    _quad_x(sc, -hw_base + 0.45, -hw_base + 0.5, hw_base - 0.5, 0.25, z_base, p["glass_clear"], face_east=False)

    for k_v in range(n_bays):
        fa = -1.0 + 2.0 * k_v / n_bays
        fb = -1.0 + 2.0 * (k_v + 1) / n_bays
        fm = 0.5 * (fa + fb)
        for face_xy in ("sw", "nw"):
            if face_xy == "sw":
                sc.beam((fm * hw_base, -hw_base, 0.20), (fa * hw_base, -hw_base, z_base), 0.26, 0.26, p["diagrid_white"])
                sc.beam((fm * hw_base, -hw_base, 0.20), (fb * hw_base, -hw_base, z_base), 0.26, 0.26, p["diagrid_white"])
            else:
                sc.beam((-hw_base, fm * hw_base, 0.20), (-hw_base, fa * hw_base, z_base), 0.26, 0.26, p["diagrid_white"])
                sc.beam((-hw_base, fm * hw_base, 0.20), (-hw_base, fb * hw_base, z_base), 0.26, 0.26, p["diagrid_white"])

    for fl in range(0, n_tiers + 1, 3):
        zf = z_base + fl * dh
        hw_f = hw_at(zf) - 0.65
        sc.box((0.0, 0.0, zf), (2.0 * hw_f, 2.0 * hw_f, 0.24), p["interior_slab"])

    faces_def = (
        ((1.0, 0.0), (0.0, -1.0)),
        ((0.0, 1.0), (1.0, 0.0)),
        ((-1.0, 0.0), (0.0, 1.0)),
        ((0.0, -1.0), (-1.0, 0.0)),
    )
    fold_out = 0.44
    for (ux, uy), (nx, ny) in faces_def:
        for tj in range(n_tiers):
            z0 = z_base + tj * dh
            z1 = z0 + dh
            zm = 0.5 * (z0 + z1)
            hw0, hw1, hwm = hw_at(z0), hw_at(z1), hw_at(zm)
            for bi in range(n_bays):
                fa = -1.0 + 2.0 * bi / n_bays
                fb = -1.0 + 2.0 * (bi + 1) / n_bays
                fm = 0.5 * (fa + fb)
                p00 = (hw0 * nx + (fa * hw0) * ux, hw0 * ny + (fa * hw0) * uy, z0)
                p10 = (hw0 * nx + (fb * hw0) * ux, hw0 * ny + (fb * hw0) * uy, z0)
                p11 = (hw1 * nx + (fb * hw1) * ux, hw1 * ny + (fb * hw1) * uy, z1)
                p01 = (hw1 * nx + (fa * hw1) * ux, hw1 * ny + (fa * hw1) * uy, z1)
                pm = ((hwm + fold_out) * nx + (fm * hwm) * ux, (hwm + fold_out) * ny + (fm * hwm) * uy, zm)
                sc.mesh(
                    (p00, p10, p11, p01, pm),
                    ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)),
                    (p["diagrid_glass"][2], p["diagrid_glass"][3], p["diagrid_glass"][1], p["diagrid_glass"][0]),
                    smooth=False,
                )
                sc.beam(p00, pm, 0.17, 0.18, p["diagrid_white"])
                sc.beam(pm, p11, 0.17, 0.18, p["diagrid_white"])
                sc.beam(p10, pm, 0.17, 0.18, p["diagrid_white"])
                sc.beam(pm, p01, 0.17, 0.18, p["diagrid_white"])
            cl = (hw1 * nx - hw1 * ux, hw1 * ny - hw1 * uy, z1)
            cr = (hw1 * nx + hw1 * ux, hw1 * ny + hw1 * uy, z1)
            sc.beam(cl, cr, 0.11, 0.12, p["diagrid_white"])
        eb = (hw_base * nx - hw_base * ux, hw_base * ny - hw_base * uy, 0.15)
        et = (hw_top * nx - hw_top * ux, hw_top * ny - hw_top * uy, height_m)
        sc.beam(eb, et, 0.34, 0.34, p["diagrid_white"])

    # Crown (`height_m - 10.5 .. height_m`) + '绿地中心' gold crest on SW (-Y) and NW (-X) faces
    z_cmid = 0.5 * (z_diag_top + height_m)
    ch_h = height_m - z_diag_top
    sc.box((0.0, 0.0, z_cmid), (2.0 * hw_top - 0.3, 2.0 * hw_top - 0.3, ch_h), p["diagrid_white"])
    for zr in (z_diag_top + 0.25, z_cmid, height_m - 0.25):
        sc.box((0.0, 0.0, zr), (2.0 * hw_top + 0.24, 2.0 * hw_top + 0.24, 0.34), p["mullion_silver"])
    sc.text_3d("绿地中心", (0.0, -hw_top - 0.16, z_cmid), 2.85, p["sign_gold"], local_yaw=0.0, max_width=18.0, bold=True, depth=0.16)
    sc.text_3d("绿地中心", (-hw_top - 0.16, 0.0, z_cmid), 2.85, p["sign_gold"], local_yaw=-0.5 * math.pi, max_width=18.0, bold=True, depth=0.16)


def _build_greenland_folded_podium(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """4F Cantilevered Sky-Reflective Crystal-Glass Commercial Podium (`w827549844`)
    with 1F Deeply Recessed Dark Colonnade + Right-Center Overhanging Faceted Glass Portal +
    Weathered Dark Forest-Green Corrugated Steel Hoarding (`C07-F`, `WJ_02_facade`, `WJ_detail_02`, `WJ_02_axis`).
    """
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.68, -0.73))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d
    z_1f = 4.65
    z_jade = height_m - 4.55
    z_top = height_m
    colonnade_setback = 3.80

    # 1. Plinth & 1F Deeply Recessed Dark Colonnade (`y = -hd + 3.80`, casting real 3.8m cantilever shadow!)
    sc.box((0.0, 0.0, 0.14), (w + 0.6, d + 0.6, 0.28), p["plinth_granite"])
    sc.box((0.0, colonnade_setback * 0.5 + 1.2, 0.5 * z_1f), (w - colonnade_setback * 1.4, d - colonnade_setback - 2.0, z_1f - 0.2), p["interior_dark"])
    _quad_y(sc, -hw + colonnade_setback, hw - 1.5, -hd + colonnade_setback, 0.24, z_1f - 0.08, p["glass_shop_clear"], face_south=True)
    _quad_x(sc, -hw + colonnade_setback, -hd + colonnade_setback, hd - 1.5, 0.24, z_1f - 0.08, p["glass_shop_clear"], face_east=False)

    # Brushed silver-grey soffit ceiling underneath the 3.8m cantilevered 2F-4F crystal glass box (`C07-F`!)
    sc.box((0.0, -hd + 0.5 * colonnade_setback, z_1f - 0.12), (w - 0.2, colonnade_setback + 0.2, 0.24), p["posco_spandrel"])
    sc.box((-hw + 0.5 * colonnade_setback, 0.0, z_1f - 0.12), (colonnade_setback + 0.2, d - 0.2, 0.24), p["posco_spandrel"])

    # Colonnade structural square columns set back 1.4m inside the shadow line
    n_cols = max(5, int(round(w / 7.8)))
    for kc in range(n_cols + 1):
        px_c = -hw + 1.6 + (w - 3.2) * kc / n_cols
        sc.box((px_c, -hd + 1.55, 0.5 * z_1f), (0.64, 0.64, z_1f - 0.2), p["hc_charcoal"])

    disp_tones = (p["merch_teal"], p["sign_orange"], p["diagrid_white"])
    for idx_s, bx in enumerate((-hw * 0.58, -hw * 0.18, hw * 0.28)):
        storefront_display(sc.child((bx, -hd + colonnade_setback + 0.35, 0.24), 0.0), 4.6, idx_s + 1, p["mullion_dark"], p["interior_glow"], p["shelf_wood"], disp_tones, clear_depth=1.85)

    # 2. Bright Multi-Story Interior Slabs & Pale Silver-Blue Partitions Inside the 2F-4F Glass Crystal Box
    #    (Visible right through `glass_crystal_sky` while reflecting blue sky & neighbor towers!)
    for z_sl in (z_1f + 0.12, z_1f + 4.65, z_1f + 9.25, z_top - 0.22):
        sc.box((0.0, 0.4, z_sl), (w - 0.9, d - 1.2, 0.26), p["interior_slab"])
    sc.box((-0.12 * hw, 2.8, 0.5 * (z_1f + z_top)), (w * 0.80, d - 6.8, z_top - z_1f - 0.5), p["blind_tones"][1])

    # 3. 2F-4F Cantilevered Faceted Sky-Reflective Crystal Glass Frontage (`-hw .. +hw` along `y = -hd`)
    x_l0, x_l_fold, x_p0, x_p_apex, x_p1, x_r1 = -hw, -0.44 * hw, 0.04 * hw, 0.25 * hw, 0.48 * hw, hw
    y_f = -hd

    # Left & Center-Left Clear Sky-Reflective Crystal Glass (`x_l0 -> x_l_fold -> x_p0`, `C07-F` center!)
    crystal_pts = ((x_l0, y_f + 0.20), (x_l_fold, y_f - 0.75), (x_p0, y_f + 0.10))
    for sk in range(2):
        xa, ya = crystal_pts[sk]
        xb, yb = crystal_pts[sk + 1]
        g_low = p["glass_crystal_sky"] if sk == 1 else p["glass_jade_lt"]
        sc.quad((xa, ya, z_1f), (xb, yb, z_1f), (xb, yb, z_jade), (xa, ya, z_jade), g_low)
        sc.quad((xa, ya, z_jade), (xb, yb, z_jade), (xb, yb, z_top - 0.14), (xa, ya, z_top - 0.14), p["glass_mirror"])
        for z_tr in (z_1f + 4.65, z_jade):
            sc.beam((xa, ya - 0.03, z_tr), (xb, yb - 0.03, z_tr), 0.09, 0.12, p["mullion_silver"])
        n_m = max(6, int(round(math.hypot(xb - xa, yb - ya) / 1.75)))
        for mi in range(n_m + 1):
            t = mi / n_m
            sc.box((xa + (xb - xa) * t, ya + (yb - ya) * t - 0.04, 0.5 * (z_1f + z_top)), (0.075, 0.14, z_top - z_1f), p["mullion_dark"])

    # Right-Center 3D Overhanging Faceted Structural-Glass Entrance Portal (`x_p0 .. x_p1`, protruding 2.75m forward!)
    y_prow = y_f - 2.75
    z_p_bot = z_1f - 0.45
    z_p_top = z_jade + 1.15
    portal_pts = ((x_p0, y_f + 0.10), (x_p_apex, y_prow), (x_p1, y_f + 0.15))
    # Sloped triangular soffit & top cap of protruding glass portal
    sc.poly3d([(x_p0, y_f + 0.10, z_1f), (x_p1, y_f + 0.15, z_1f), (x_p_apex, y_prow, z_p_bot)], p["posco_spandrel"])
    sc.poly3d([(x_p0, y_f + 0.10, z_p_top), (x_p_apex, y_prow, z_p_top - 0.35), (x_p1, y_f + 0.15, z_p_top)], p["posco_silver"])
    for sk in range(2):
        xa, ya = portal_pts[sk]
        xb, yb = portal_pts[sk + 1]
        za0 = z_1f if sk == 0 else z_p_bot
        zb0 = z_p_bot if sk == 0 else z_1f
        za1 = z_p_top if sk == 0 else (z_p_top - 0.35)
        zb1 = (z_p_top - 0.35) if sk == 0 else z_p_top
        sc.quad((xa, ya, za0), (xb, yb, zb0), (xb, yb, zb1), (xa, ya, za1), p["glass_crystal_sky"])
        sc.beam((xa, ya, za0), (xb, yb, zb0), 0.14, 0.16, p["mullion_silver"])
        sc.beam((xa, ya, za1), (xb, yb, zb1), 0.14, 0.16, p["mullion_silver"])
        for mf in (0.25, 0.50, 0.75):
            mx_p = xa + (xb - xa) * mf
            my_p = ya + (yb - ya) * mf
            mz0 = za0 + (zb0 - za0) * mf
            mz1 = za1 + (zb1 - za1) * mf
            sc.beam((mx_p, my_p, mz0), (mx_p, my_p, mz1), 0.075, 0.11, p["mullion_dark"])
    _quad_y(sc, x_p0, x_p1, y_f + 0.12, z_p_top - 0.2, z_top - 0.14, p["glass_mirror"], face_south=True)

    # Right Matte-Charcoal Architectural Media Screen Framed in Brushed Silver + 4F Crystal Clerestory (`WJ_02_axis` left!)
    rcx, rw = 0.5 * (x_p1 + x_r1), x_r1 - x_p1
    sc.box((rcx, y_f + 0.24, 0.5 * (z_1f + z_jade)), (rw, 0.34, z_jade - z_1f), p["posco_spandrel"])
    sc.box((rcx, y_f + 0.04, 0.5 * (z_1f + z_jade) + 0.10), (rw - 1.4, 0.10, z_jade - z_1f - 1.2), p["led_black"])
    _quad_y(sc, x_p1, x_r1, y_f + 0.20, z_jade, z_top - 0.14, p["glass_crystal_sky"], face_south=True)
    for km_r in range(max(4, int(round(rw / 1.8))) + 1):
        sc.box((x_p1 + rw * km_r / max(4, int(round(rw / 1.8))), y_f + 0.16, 0.5 * (z_jade + z_top)), (0.075, 0.12, z_top - z_jade), p["mullion_dark"])

    # NW Branch-Street Return Face (`x = -hw`) & SE/NE faces + slim silver parapet coping
    _quad_x(sc, -hw, -hd + 0.20, hd, z_1f, z_top - 0.14, p["glass_crystal_sky"], face_east=False)
    for ym_l in np.arange(-hd + 0.2, hd, 1.85):
        sc.box((-hw - 0.04, float(ym_l), 0.5 * (z_1f + z_top)), (0.12, 0.075, z_top - z_1f), p["mullion_dark"])
    _quad_x(sc, hw, -hd + 0.20, hd, z_1f, z_top - 0.14, p["glass_jade_lt"], face_east=True)
    _quad_y(sc, -hw, hw, hd, z_1f, z_top - 0.14, p["glass_jade_lt"], face_south=False)
    sc.box((0.0, 0.0, z_top + 0.08), (w + 0.24, d + 0.24, 0.20), p["posco_silver"])

    # 4. Authentic Weathered Dark Forest-Green Corrugated Steel Hoarding (`C07-F`, `WJ_02_facade`, `WJ_detail_02`)
    yh = y_f - 7.6
    hx = -hw + 2.0
    h_end = hw + 8.0
    while hx < h_end:
        hxn = min(h_end, hx + 3.0)
        hm = p["hoard_green"] if int((hx + hw) // 6) % 2 == 0 else p["hoard_dark"]
        sc.box((0.5 * (hx + hxn), yh, 1.24), (hxn - hx - 0.04, 0.07, 2.12), hm)
        sc.box((hx, yh - 0.03, 1.24), (0.07, 0.11, 2.18), p["hoard_post"])
        hx = hxn
    sc.box((0.5 * (-hw + 2.0 + h_end), yh - 0.03, 2.28), (h_end - (-hw + 2.0), 0.10, 0.06), p["hoard_post"])
    sc.box((0.5 * (-hw + 2.0 + h_end), yh - 0.03, 0.22), (h_end - (-hw + 2.0), 0.11, 0.12), p["hoard_post"])


# ---------------------------------------------------------------------------
# 3. POLY INTERNATIONAL PLAZA (T1=161m, T2=108m, T3=96m Elliptical Diagrid)
# ---------------------------------------------------------------------------

def _build_poly_elliptical_diagrid(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float, hero_kind: str) -> None:
    """SOM Poly International Plaza (`保利国际广场` `SV_04`): Sculpted Bold White Diamond-Diagrid Elliptical Lantern Tower."""
    n_pts = 24  # Bold crystalline diamond facet spacing around elliptical plan
    base_ring, base_nrms = _smooth_resampled_ring(poly, n_pts=n_pts, smooth_iters=3)
    cx = sum(pt[0] for pt in base_ring) / n_pts
    cy = sum(pt[1] for pt in base_ring) / n_pts
    is_main = hero_kind == "poly_t1"
    n_tiers = 12 if is_main else 9
    z_lobby = 5.40
    dh = (height_m - z_lobby) / n_tiers

    def ring_at_z(z_val: float) -> List[Tuple[float, float]]:
        s_f = max(0.0, min(1.0, (z_val - z_lobby) / max(1.0, height_m - z_lobby)))
        # Authentic SOM entasis: subtle mid-height swell tapering cleanly to crown
        scale = 1.0 + 0.048 * math.sin(math.pi * s_f) - 0.085 * (s_f ** 1.55)
        return [(cx + (x - cx) * scale, cy + (y - cy) * scale) for x, y in base_ring]

    # Inner daytime window-blind core + visible per-floor concrete slabs inside the glass lantern (`SV_04`!)
    core_b = _inset_ring(base_ring, base_nrms, -2.20)
    _band(scope, core_b, core_b, 0.15, height_m - 1.2, p["interior_office"], smooth=True)
    strut_mat = p["diagrid_white"] if is_main else p["posco_silver"]
    gls_bank = p["diagrid_glass"] if is_main else p["silver_glass"]

    # Ground-floor recessed glass lobby + perimeter V-brace diagrid base transfer struts
    r_lob = ring_at_z(z_lobby)
    r_lob_gl = [(cx + (x - cx) * 0.95, cy + (y - cy) * 0.95) for x, y in r_lob]
    _band(scope, r_lob_gl, r_lob_gl, 0.20, z_lobby, p["glass_shop_clear"], smooth=False)
    w_beam = 0.76 if is_main else 0.48
    for k in range(0, n_pts, 2):
        kp = (k + 1) % n_pts
        km = (k - 1) % n_pts
        pm_xy = (0.5 * (base_ring[k][0] + base_ring[kp][0]), 0.5 * (base_ring[k][1] + base_ring[kp][1]), 0.16)
        scope.beam(pm_xy, (r_lob[k][0], r_lob[k][1], z_lobby), w_beam * 1.1, w_beam * 1.1, strut_mat)
        scope.beam(pm_xy, (r_lob[kp][0], r_lob[kp][1], z_lobby), w_beam * 1.1, w_beam * 1.1, strut_mat)

    fl_h = 4.05
    zf = z_lobby
    while zf < height_m - 1.5:
        rf_out = [(cx + (x - cx) * 0.985, cy + (y - cy) * 0.985) for x, y in ring_at_z(zf)]
        rf_in = [(cx + (x - cx) * 0.84, cy + (y - cy) * 0.84) for x, y in ring_at_z(zf)]
        _annulus(scope, rf_in, rf_out, zf, p["interior_slab"], face_up=True)
        zf += fl_h

    for ti in range(n_tiers):
        z0 = z_lobby + ti * dh
        z1 = z0 + dh
        r0 = ring_at_z(z0)
        r1 = ring_at_z(z1)
        r0_gl = [(cx + (x - cx) * 0.988, cy + (y - cy) * 0.988) for x, y in r0]
        r1_gl = [(cx + (x - cx) * 0.988, cy + (y - cy) * 0.988) for x, y in r1]
        _band(scope, r0_gl, r1_gl, z0, z1, [gls_bank[(ti + k) % 4] for k in range(n_pts)], smooth=False)

        # Horizontal structural ring tie beam at every diamond node level
        for k in range(n_pts):
            kn = (k + 1) % n_pts
            scope.beam((r1[k][0], r1[k][1], z1), (r1[kn][0], r1[kn][1], z1), 0.34 if is_main else 0.22, 0.32, strut_mat)

        # Bold 3D Exterior Diamond-Diagrid Exoskeleton Struts (proud of the faceted glass curtain!)
        parity = ti % 2
        for k in range(parity, n_pts, 2):
            kp = (k + 1) % n_pts
            km = (k - 1) % n_pts
            p_bot = (r0[k][0], r0[k][1], z0)
            p_top_r = (r1[kp][0], r1[kp][1], z1)
            p_top_l = (r1[km][0], r1[km][1], z1)
            scope.beam(p_bot, p_top_r, w_beam, w_beam * 0.85, strut_mat)
            scope.beam(p_bot, p_top_l, w_beam, w_beam * 0.85, strut_mat)

    r_top = ring_at_z(height_m)
    r_top_in = [(cx + (x - cx) * 0.84, cy + (y - cy) * 0.84) for x, y in r_top]
    _annulus(scope, r_top_in, r_top, height_m, strut_mat, face_up=True)
    for k in range(n_pts):
        kn = (k + 1) % n_pts
        scope.beam((r_top[k][0], r_top[k][1], height_m + 0.35), (r_top[kn][0], r_top[kn][1], height_m + 0.35), w_beam * 1.15, 0.75, strut_mat)
    scope.poly3d([(x, y, height_m - 0.15) for x, y in r_top_in], p["interior_slab"])


# ---------------------------------------------------------------------------
# 4. ALIBABA A/B (161m/136m), JINHUI (170m), GREENLAND A/B (112m), POSCO (154.8m & 119.4m)
# ---------------------------------------------------------------------------

def _build_vertical_fin_office_tower(
    scope: Any,
    p: Dict[str, Any],
    poly: Polygon,
    height_m: float,
    *,
    dark_tone: bool = False,
    brand_text: str = "",
    brand_mat_key: str = "sign_orange",
    monument_wall: bool = False,
) -> None:
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.65, -0.76))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d
    gls = p["dark_glass"] if dark_tone else p["silver_glass"]
    mull = p["mullion_silver"]

    sc.box((0.0, 0.0, 0.22), (w + 0.4, d + 0.4, 0.44), p["plinth_granite"])
    sc.box((0.0, 0.0, 2.40), (max(2.0, w - 1.8), max(2.0, d - 1.8), 4.50), p["interior_dark"])
    _quad_y(sc, -hw + 0.6, hw - 0.6, -hd + 0.7, 0.25, 4.60, p["glass_shop_clear"], face_south=True)
    sc.box((0.0, -hd - 1.1, 4.70), (min(w + 2.4, 24.0), 2.8, 0.32), p["soho_louver"])

    fl_h = 4.10
    n_fl = max(4, int((height_m - 5.0) // fl_h))
    for fl in range(n_fl):
        z0 = 4.75 + fl * fl_h
        z1 = min(height_m - 0.4, z0 + fl_h - 0.22)
        sc.box((0.0, 0.0, 0.5 * (z0 + z1)), (max(2.0, w - 0.95), max(2.0, d - 0.95), z1 - z0), p["blind_tones"][fl % 5])
        if fl % 2 == 0:
            sc.box((0.0, 0.0, z0 - 0.10), (w - 0.35, d - 0.35, 0.20), p["interior_slab"])
        gm = gls[fl % 4]
        _quad_y(sc, -hw, hw, -hd, z0, z1, gm, face_south=True)
        _quad_y(sc, -hw, hw, hd, z0, z1, gm, face_south=False)
        _quad_x(sc, -hw, -hd, hd, z0, z1, gm, face_east=False)
        _quad_x(sc, hw, -hd, hd, z0, z1, gm, face_east=True)

    step_m = 1.65
    for k in range(max(4, int(round(w / step_m))) + 1):
        mx = -hw + w * k / max(4, int(round(w / step_m)))
        sc.box((mx, -hd - 0.08, 0.5 * (height_m + 4.6)), (0.12, 0.24, height_m - 4.6), mull)
        sc.box((mx, hd + 0.08, 0.5 * (height_m + 4.6)), (0.12, 0.24, height_m - 4.6), mull)
    for k in range(max(4, int(round(d / step_m))) + 1):
        my = -hd + d * k / max(4, int(round(d / step_m)))
        sc.box((-hw - 0.08, my, 0.5 * (height_m + 4.6)), (0.24, 0.12, height_m - 4.6), mull)
        sc.box((hw + 0.08, my, 0.5 * (height_m + 4.6)), (0.24, 0.12, height_m - 4.6), mull)

    sc.box((0.0, 0.0, height_m + 0.25), (w + 0.4, d + 0.4, 0.50), mull)
    if brand_text:
        sc.text_3d(brand_text, (0.0, -hd - 0.22, height_m - 3.6), 2.4, p[brand_mat_key], local_yaw=0.0, max_width=w * 0.72, bold=True, depth=0.14)
    else:
        sc.box((0.0, -hd - 0.16, height_m - 3.4), (w * 0.46, 0.14, 0.78), p[brand_mat_key])
    if monument_wall:
        sc.box((0.0, -hd - 5.2, 1.15), (9.6, 0.85, 2.05), p["rust_stone"])
        sc.text_3d("阿里中心", (0.0, -hd - 5.68, 1.25), 0.62, p["sign_orange"], local_yaw=0.0, max_width=5.6, depth=0.05)


def _build_posco_twin_towers(scope: Any, p: Dict[str, Any], poly: Polygon) -> None:
    """POSCO Center (`浦项中心` `w860279449`): Twin Wide-Rounded-Corner Silver-White Aluminum &
    Sky-Silver Horizontal-Spandrel Towers (`154.8m` & `119.4m`) + 4F Glazed Podium (`WJ_02_axis` left!).
    """
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.68, -0.73))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d

    # 4F Bright Glazed Podium base (`Z = 0..17.2 m`)
    sc.box((0.0, 0.0, 8.6), (w * 0.88, d * 0.84, 17.0), p["interior_office"])
    for fz in (0.4, 4.6, 8.8, 13.0):
        _quad_y(sc, -hw * 0.45, hw * 0.45, -hd * 0.43, fz, fz + 3.7, p["glass_crystal_sky"], face_south=True)
        _quad_x(sc, -hw * 0.45, -hd * 0.43, hd * 0.43, fz, fz + 3.7, p["glass_crystal_sky"], face_east=False)
        sc.box((0.0, 0.0, fz + 3.85), (w * 0.91, d * 0.87, 0.34), p["posco_silver"])

    # Split footprint into NW Taller Tower (154.8 m) & SE Second Tower (119.4 m)
    # Signature architecture: WIDE smooth rounded bright silver-white corner piers (`r_c = 6.6 m`) with dark horizontal louver slots!
    tw_w = min(41.0, w * 0.41)
    tw_d = min(38.5, d * 0.58)
    rc = 6.6  # Wide rounded corner radius (~17% of tower face width!)
    n_arc = 5

    for t_idx, (tx, ty, th) in enumerate(((-w * 0.21, 0.04 * d, 154.8), (w * 0.21, -0.05 * d, 119.4))):
        x0, x1 = tx - 0.5 * tw_w, tx + 0.5 * tw_w
        y0, y1 = ty - 0.5 * tw_d, ty + 0.5 * tw_d
        sc.box((tx, ty, th + 0.35), (tw_w - 1.2, tw_d - 1.2, 0.70), p["posco_silver"])

        corner_specs = (
            (x0 + rc, y0 + rc, math.pi, 1.5 * math.pi),
            (x1 - rc, y0 + rc, 1.5 * math.pi, 2.0 * math.pi),
            (x1 - rc, y1 - rc, 0.0, 0.5 * math.pi),
            (x0 + rc, y1 - rc, 0.5 * math.pi, math.pi),
        )
        for ccx, ccy, a0, a1 in corner_specs:
            arc_pts = [
                (ccx + rc * math.cos(a0 + (a1 - a0) * k / n_arc), ccy + rc * math.sin(a0 + (a1 - a0) * k / n_arc))
                for k in range(n_arc + 1)
            ]
            for k in range(n_arc):
                ax, ay = arc_pts[k]
                bx, by = arc_pts[k + 1]
                sc.quad((ax, ay, 0.3), (bx, by, 0.3), (bx, by, th + 0.6), (ax, ay, th + 0.6), p["posco_silver"])
            # Horizontal dark mechanical louver slots centered on each wide rounded silver corner!
            amid = 0.5 * (a0 + a1)
            vx, vy = ccx + (rc + 0.04) * math.cos(amid), ccy + (rc + 0.04) * math.sin(amid)
            vyaw = amid + 0.5 * math.pi
            for zs in np.arange(18.8, th - 3.2, 3.95):
                sc.box((vx, vy, float(zs)), (3.4, 0.14, 0.82), p["posco_vent"], local_yaw=vyaw)

        fl_h = 3.95
        n_fl = int((th - 17.5) // fl_h)
        for fl in range(n_fl):
            z0 = 17.5 + fl * fl_h
            z1 = min(th - 0.35, z0 + fl_h - 0.52)
            # Daytime bright Venetian blinds behind sky-silver glass!
            sc.box((tx, ty, 0.5 * (z0 + z1)), (tw_w - 2.2, tw_d - 2.2, z1 - z0), p["blind_tones"][(fl + t_idx) % 5])
            gm = p["silver_glass"][fl % 4]
            _quad_y(sc, x0 + rc, x1 - rc, y0, z0, z1, gm, face_south=True)
            _quad_y(sc, x0 + rc, x1 - rc, y1, z0, z1, gm, face_south=False)
            _quad_x(sc, x0, y0 + rc, y1 - rc, z0, z1, gm, face_east=False)
            _quad_x(sc, x1, y0 + rc, y1 - rc, z0, z1, gm, face_east=True)
            # Crisp bright silver-white horizontal spandrel bands between floors
            _quad_y(sc, x0 + rc, x1 - rc, y0 - 0.05, z1, z1 + 0.52, p["posco_spandrel"], face_south=True)
            _quad_y(sc, x0 + rc, x1 - rc, y1 + 0.05, z1, z1 + 0.52, p["posco_spandrel"], face_south=False)
            _quad_x(sc, x0 - 0.05, y0 + rc, y1 - rc, z1, z1 + 0.52, p["posco_spandrel"], face_east=False)
            _quad_x(sc, x1 + 0.05, y0 + rc, y1 - rc, z1, z1 + 0.52, p["posco_spandrel"], face_east=True)

        # Subtle vertical sub-mullions across glass bays
        for mx_p in np.linspace(x0 + rc + 2.2, x1 - rc - 2.2, 8):
            sc.box((float(mx_p), y0 - 0.04, 0.5 * (17.5 + th)), (0.09, 0.12, th - 17.5), p["mullion_silver"])
            sc.box((float(mx_p), y1 + 0.04, 0.5 * (17.5 + th)), (0.09, 0.12, th - 17.5), p["mullion_silver"])
        for my_p in np.linspace(y0 + rc + 2.2, y1 - rc - 2.2, 7):
            sc.box((x0 - 0.04, float(my_p), 0.5 * (17.5 + th)), (0.12, 0.09, th - 17.5), p["mullion_silver"])
            sc.box((x1 + 0.04, float(my_p), 0.5 * (17.5 + th)), (0.12, 0.09, th - 17.5), p["mullion_silver"])
        if th > 150.0:
            sc.text_3d("POSCO", (tx, y0 - 0.18, th - 3.8), 2.3, p["hc_charcoal"], local_yaw=0.0, max_width=14.0, bold=True, depth=0.14)


def _build_greenland_ab_stepped(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """Greenland Center Block A/B (`绿地中心·中国锦` `w563841888` in `SV_03`):
    2-Step Silver-Blue Crystalline Office Complex (`54m` West front volume + `84m` East stepped tower + 1F beige travertine colonnade + red '绿地中心' sign).
    """
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.86, -0.51))  # Facing WSW toward Futong x Hongtai intersection (`SV_03`)
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d
    z_pod = 9.2
    z_low = 54.0
    z_high = max(78.0, height_m)  # 84.0 m

    # 1F-2F Warm Beige Travertine Stone Colonnade Podium (`SV_03` street corner!)
    sc.box((0.0, 0.0, 0.22), (w + 0.5, d + 0.5, 0.44), p["plinth_granite"])
    sc.box((0.0, 0.0, 0.5 * z_pod), (w - 1.4, d - 1.4, z_pod - 0.2), p["interior_dark"])
    sc.box((0.0, 0.0, z_pod - 0.55), (w + 0.35, d + 0.35, 1.10), p["travertine_beige"])
    _quad_y(sc, -hw + 0.8, hw - 0.8, -hd + 0.75, 0.35, z_pod - 1.1, p["glass_shop_clear"], face_south=True)
    _quad_x(sc, -hw + 0.75, -hd + 0.8, hd - 0.8, 0.35, z_pod - 1.1, p["glass_shop_clear"], face_east=False)
    _quad_x(sc, hw - 0.75, -hd + 0.8, hd - 0.8, 0.35, z_pod - 1.1, p["glass_shop_clear"], face_east=True)

    n_col_w = max(5, int(round(w / 6.2)))
    for kc in range(n_col_w + 1):
        px = -hw + w * kc / n_col_w
        sc.box((px, -hd + 0.24, 0.5 * z_pod), (0.88, 0.68, z_pod), p["travertine_beige"])
        sc.box((px, hd - 0.24, 0.5 * z_pod), (0.88, 0.68, z_pod), p["travertine_beige"])
    n_col_d = max(5, int(round(d / 6.2)))
    for kc in range(n_col_d + 1):
        py = -hd + d * kc / n_col_d
        sc.box((-hw + 0.24, py, 0.5 * z_pod), (0.68, 0.88, z_pod), p["travertine_beige"])
        sc.box((hw - 0.24, py, 0.5 * z_pod), (0.68, 0.88, z_pod), p["travertine_beige"])

    # Two Stepped Crystalline Curtain-Wall Volumes (`Block B` front 54m + `Block A` rear/NE 84m with chamfered vertical notch)
    volumes = (
        (-0.05 * w, -0.22 * d, 0.86 * w, 0.50 * d, z_low, False),
        (0.05 * w, 0.20 * d, 0.84 * w, 0.52 * d, z_high, True),
    )
    fl_h = 4.05
    for vx, vy, vw, vd, z_top_v, has_sign in volumes:
        vhw, vhd = 0.5 * vw, 0.5 * vd
        x0, x1 = vx - vhw, vx + vhw
        y0, y1 = vy - vhd, vy + vhd
        sc.box((vx, vy, 0.5 * (z_pod + z_top_v)), (vw - 1.2, vd - 1.2, z_top_v - z_pod - 0.3), p["interior_office"])
        n_fl = max(3, int((z_top_v - z_pod) // fl_h))
        for fl in range(n_fl):
            zf0 = z_pod + 0.15 + fl * fl_h
            zf1 = min(z_top_v - 0.35, zf0 + fl_h - 0.22)
            if fl % 2 == 0:
                sc.box((vx, vy, zf0 - 0.08), (vw - 0.4, vd - 0.4, 0.18), p["interior_slab"])
            gm = p["silver_glass"][(fl + (1 if has_sign else 0)) % 4]
            _quad_y(sc, x0, x1, y0, zf0, zf1, gm, face_south=True)
            _quad_y(sc, x0, x1, y1, zf0, zf1, gm, face_south=False)
            _quad_x(sc, x0, y0, y1, zf0, zf1, gm, face_east=False)
            _quad_x(sc, x1, y0, y1, zf0, zf1, gm, face_east=True)
        for km in range(max(5, int(round(vw / 1.75))) + 1):
            mx = x0 + vw * km / max(5, int(round(vw / 1.75)))
            sc.box((mx, y0 - 0.07, 0.5 * (z_pod + z_top_v)), (0.11, 0.20, z_top_v - z_pod), p["mullion_silver"])
            sc.box((mx, y1 + 0.07, 0.5 * (z_pod + z_top_v)), (0.11, 0.20, z_top_v - z_pod), p["mullion_silver"])
        for km in range(max(5, int(round(vd / 1.75))) + 1):
            my = y0 + vd * km / max(5, int(round(vd / 1.75)))
            sc.box((x0 - 0.07, my, 0.5 * (z_pod + z_top_v)), (0.20, 0.11, z_top_v - z_pod), p["mullion_silver"])
            sc.box((x1 + 0.07, my, 0.5 * (z_pod + z_top_v)), (0.20, 0.11, z_top_v - z_pod), p["mullion_silver"])
        sc.box((vx, vy, z_top_v + 0.22), (vw + 0.36, vd + 0.36, 0.44), p["posco_silver"])
        if has_sign:
            sc.text_3d("绿地中心", (vx - 0.16 * vw, y0 - 0.22, z_top_v - 3.0), 2.35, p["sign_red"], local_yaw=0.0, max_width=vw * 0.55, bold=True, depth=0.14)
            sc.text_3d("绿地中心", (x1 + 0.22, vy, z_top_v - 3.0), 2.35, p["sign_red"], local_yaw=0.5 * math.pi, max_width=vd * 0.55, bold=True, depth=0.14)


def _build_hongtai_louver_pavilion(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """Acute-Angled Triangular Clear-Glass Wedge Commercial Pavilion (`w1015200635`, `17.2 m`)
    with Fine Horizontal Silver Louver Ribs, Visible Bright Floor Slabs & Conical Evergreen Cypress Row
    (`WJ_02_axis_HongtaiEastSt_SkyscraperCanyon.png` center-left!).
    """
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.68, -0.73))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * min(w, 68.0), 0.5 * min(d, 38.0)
    z_top = max(16.2, height_m)  # 17.2 m
    lean = 2.40  # Outward-leaning crystalline glass prow!

    # Acute triangular wedge plan jutting sharply toward the street corner (`WJ_02_axis`!)
    tri_bot = [(-hw * 0.92, -hd + 0.8), (hw * 0.62, -hd - 0.6), (-hw * 0.18, hd * 0.85)]
    tri_top = [(-hw * 0.92 - lean * 0.8, -hd + 0.8 - lean), (hw * 0.62 + lean * 0.5, -hd - 0.6 - lean), (-hw * 0.18, hd * 0.85 + 0.5)]

    # Bright visible floor slabs & light interior core inside the clear-glass wedge!
    for f_frac in (0.015, 0.27, 0.53, 0.78, 0.985):
        zf = z_top * f_frac
        pts_sl = [
            (
                (1.0 - f_frac) * tri_bot[k][0] + f_frac * tri_top[k][0],
                (1.0 - f_frac) * tri_bot[k][1] + f_frac * tri_top[k][1],
            )
            for k in range(3)
        ]
        c_sl = (sum(pt[0] for pt in pts_sl) / 3.0, sum(pt[1] for pt in pts_sl) / 3.0)
        in_sl = [(c_sl[0] + (pt[0] - c_sl[0]) * 0.94, c_sl[1] + (pt[1] - c_sl[1]) * 0.94, zf) for pt in pts_sl]
        sc.poly3d(in_sl, p["interior_slab"])
    c_core = (sum(pt[0] for pt in tri_bot) / 3.0, sum(pt[1] for pt in tri_bot) / 3.0 + 2.5)
    sc.box((c_core[0], c_core[1], 0.5 * z_top), (hw * 0.52, hd * 0.48, z_top - 0.6), p["blind_tones"][2])

    # Clear sky-reflective leaning triangular glass walls + fine horizontal louver ribs
    for k in range(3):
        kn = (k + 1) % 3
        b0, b1 = tri_bot[k], tri_bot[kn]
        t0, t1 = tri_top[k], tri_top[kn]
        sc.quad((b0[0], b0[1], 0.22), (b1[0], b1[1], 0.22), (t1[0], t1[1], z_top), (t0[0], t0[1], z_top), p["glass_crystal_sky"])
        sc.beam((b0[0], b0[1], 0.22), (t0[0], t0[1], z_top), 0.24, 0.24, p["hc_charcoal"])
        n_m = max(4, int(round(math.hypot(b1[0] - b0[0], b1[1] - b0[1]) / 2.4)))
        for mi in range(1, n_m):
            mf = mi / n_m
            sc.beam(
                (b0[0] + (b1[0] - b0[0]) * mf, b0[1] + (b1[1] - b0[1]) * mf, 0.22),
                (t0[0] + (t1[0] - t0[0]) * mf, t0[1] + (t1[1] - t0[1]) * mf, z_top),
                0.08,
                0.12,
                p["mullion_dark"],
            )
        if k in (0, 2):  # Street-facing SW and NW acute prow faces
            n_ribs = 22
            for kr in range(1, n_ribs + 1):
                rf = kr / n_ribs
                zr = 0.35 + (z_top - 0.45) * rf
                ra = ((1.0 - rf) * b0[0] + rf * t0[0], (1.0 - rf) * b0[1] + rf * t0[1], zr)
                rb = ((1.0 - rf) * b1[0] + rf * t1[0], (1.0 - rf) * b1[1] + rf * t1[1], zr)
                sc.beam(ra, rb, 0.14, 0.08, p["mullion_silver"])

    sc.poly3d([(pt[0], pt[1], z_top + 0.12) for pt in tri_top], p["hc_charcoal"])

    # Row of dark-green conical evergreen cypresses along the streetfront lawn of the glass wedge (`WJ_02_axis`!)
    pines = (p["pine0"], p["pine1"], p["pine2"])
    for idx_c in range(6):
        tf = idx_c / 5.0
        px_c = tri_bot[0][0] + (tri_bot[1][0] - tri_bot[0][0]) * tf
        py_c = tri_bot[0][1] + (tri_bot[1][1] - tri_bot[0][1]) * tf - 3.2
        evergreen_cypress(sc.child((px_c, py_c, 0.15)), Random(92400 + idx_c), p["bark"], pines, height=4.4 + 0.4 * (idx_c % 2), radius=1.22)


# ---------------------------------------------------------------------------
# 5. WANGJING HUACAI CENTER (`w170246461`), HUACAI APTS & YEQING CORNER
# ---------------------------------------------------------------------------

def _stamp_blender_rabbit_mascot(sc: Any, p: Dict[str, Any], pos: Tuple[float, float, float], yaw: float = 0.0, scale: float = 1.30) -> None:
    """Stamp Blender 4.2 subdivision-sculpted Year-of-the-Rabbit mascot (`rabbit_mascot.npz`, 30,472 tris)."""
    npz_path = Path(__file__).resolve().parents[3] / "outputs" / "wangjing_polish" / "procedural_assets" / "rabbit_mascot.npz"
    rsc = sc.child(pos, yaw)
    if npz_path.is_file():
        with np.load(npz_path, allow_pickle=False) as data:
            verts = [(float(v[0]) * scale, float(v[1]) * scale, float(v[2]) * scale) for v in data["verts"]]
            tris = [(int(t[0]), int(t[1]), int(t[2])) for t in data["tris"]]
            slot_mats = [p["rabbit_white"], p["sign_red"], p["hc_gold_csc"], p["ad_black"]]
            fmats = [slot_mats[min(3, max(0, int(m)))] for m in data["mat_ids"]]
        rsc.mesh(verts, tris, fmats, smooth=True)
    else:
        rsc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.4), 1.3, p["sign_red"], segments=16)
        rsc.cylinder((0.0, 0.0, 1.4), (0.0, 0.0, 3.6), 0.85, p["rabbit_white"], segments=16)


def _build_huacai_commercial_center(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """Wangjing Huacai Commercial Center (万象汇) + Holiday Inn Express Square-Grid Hotel +
    Protruding 9-Segment Curved South & North Commercial Drums + 4-Pane Mall Bays +
    Gold `CSC` Sign + 7-Step `Z=1.05m` Terrace + Blender Sculpted Year-of-the-Rabbit Mascot.
    """
    b0, b1, b2, b3 = _largest_poly(poly).bounds  # E in [471.9..621.9], N in [10947.1..11022.6]
    origin_e = b0
    origin_n = 10968.0
    sc = scope.child((origin_e, origin_n, 0.0), -0.5 * math.pi)
    x_north = -(b3 - origin_n)   # ~ -54.6 m (North edge near Wangjing North Rd)
    x_south = max(25.8, origin_n - b1 + 4.5)  # Protruding South curved commercial drum (`+25.8 m`, well right of hotel `tx1=+14.0`!)
    mall_depth = b2 - b0         # ~ 150.0 m East depth
    bz = 1.05                    # 7-step elevated forecourt terrace datum (`C08-D`)
    z_pod_top = 17.4

    # A. 7-Step Light-Grey Granite Elevated Forecourt Terrace (`y in [-38.0 .. 0.0]`, i.e., `E = 434..472`)
    sc.box((0.5 * (x_north + x_south), -18.5, 0.5 * bz), (x_south - x_north + 4.0, 37.0, bz), p["plaza_lt"])
    for si in range(7):
        sy0 = -39.24 + si * 0.32
        sz1 = 0.15 + (si + 1) * ((bz - 0.15) / 7.0)
        sc.box((-4.0, 0.5 * (sy0 - 37.0), 0.5 * sz1), (42.0, -37.0 - sy0, sz1), p["step_lt" if si % 2 == 0 else "step_dk"])
    sc.box((-27.5, -38.0, 0.78), (11.0, 2.2, 1.32), p["ad_black"])
    sc.text_3d("智选假日酒店", (-27.5, -39.15, 0.85), 0.48, p["hc_gold_csc"], local_yaw=0.0, max_width=8.5, bold=True, depth=0.05)

    # Blender 4.2 Subdivision-Sculpted Year-of-the-Rabbit Festive Mascot (`(10.6, -11.8, bz)`, facing `-Y` West -> `yaw = -pi/2` since canonical front is `+X`!)
    _stamp_blender_rabbit_mascot(sc, p, (10.6, -11.8, bz), yaw=-0.5 * math.pi)

    # B. 4-Story Commercial Mall Podium (`Z = 1.05..17.4 m`) + Protruding 9-Segment Curved South & North Cylindrical Drums!
    mall_cx = 0.5 * (x_north + x_south)
    sc.box((mall_cx, 0.5 * mall_depth + 6.0, 0.5 * z_pod_top), (x_south - x_north - 14.0, mall_depth - 12.0, z_pod_top - 0.2), p["hc_charcoal"])

    # 1) Protruding South-West 9-Segment Curved Commercial Drum (`x in [+10.8 .. +25.8], y curving from -2.4 around to +15.0`!)
    #    Matches Screenshots 4 & 5 Left: dark-bronze horizontal-ribbed cylindrical drum jutting right of the hotel tower with 3D `东来顺 / T ONE / 江边城外`!
    sd_cx, sd_cy, sd_rx, sd_ry = 13.8, 7.6, 12.0, 10.0
    n_seg_d = 10
    s_arc = [
        (
            sd_cx + sd_rx * math.cos(-0.52 * math.pi + 0.68 * math.pi * k / n_seg_d),
            sd_cy + sd_ry * math.sin(-0.52 * math.pi + 0.68 * math.pi * k / n_seg_d),
        )
        for k in range(n_seg_d + 1)
    ]
    for k in range(n_seg_d):
        ax, ay = s_arc[k]
        bx, by = s_arc[k + 1]
        sc.quad((ax, ay, 0.15), (bx, by, 0.15), (bx, by, z_pod_top), (ax, ay, z_pod_top), p["hc_bronze_rib"])
        # Recessed dark bronze-tinted curved drum windows on 2F/3F/4F
        if 1 <= k <= n_seg_d - 2:
            for wz0, wz1 in ((6.2, 8.5), (9.6, 11.9), (13.0, 15.3)):
                sc.quad((ax, ay - 0.03, wz0), (bx, by - 0.03, wz0), (bx, by - 0.03, wz1), (ax, ay - 0.03, wz1), p["dark_glass"][k % 4])
        # 24 Horizontal dark-bronze architectural louver ribs wrapping smoothly around the curved drum!
        for zr_l in np.arange(5.6, z_pod_top - 0.2, 0.52):
            sc.beam((ax, ay - 0.05, float(zr_l)), (bx, by - 0.05, float(zr_l)), 0.14, 0.09, p["hc_bronze_lt"])
    sc.poly3d([(sd_cx, sd_cy, z_pod_top)] + [(px, py, z_pod_top) for px, py in s_arc], p["hc_charcoal"])

    # Mount 3D glowing channel signs (`东来顺`, `T ONE`, `江边城外`) directly onto the West-facing arc of the protruding curved drum!
    for seg_i, z_sgn, txt_s, mat_k, h_ch in (
        (2, 13.8, "东来顺", "sign_red", 0.72),
        (2, 10.7, "T ONE", "hc_gold_csc", 0.78),
        (2, 7.8, "江边城外", "ad_amber", 0.66),
    ):
        px_a, py_a = s_arc[seg_i]
        px_b, py_b = s_arc[seg_i + 2]
        mx_s, my_s = 0.5 * (px_a + px_b), 0.5 * (py_a + py_b)
        dx_s, dy_s = px_b - px_a, py_b - py_a
        syaw = math.atan2(dy_s, dx_s)
        nx_s, ny_s = dy_s / max(1e-5, math.hypot(dx_s, dy_s)), -dx_s / max(1e-5, math.hypot(dx_s, dy_s))
        sc.text_3d(txt_s, (mx_s + 0.16 * nx_s, my_s + 0.16 * ny_s, z_sgn), h_ch, p[mat_k], local_yaw=syaw, max_width=5.2, bold=True, depth=0.09)

    # 2) Protruding North-West 9-Segment Curved Commercial Drum (`x in [-54.6 .. -31.5]`, visible in `C08-F` & `Est_C08_GB_R`!)
    nd_cx, nd_cy, nd_rx, nd_ry = x_north + 11.5, 8.2, 11.5, 9.6
    n_arc = [
        (
            nd_cx + nd_rx * math.cos(-1.12 * math.pi + 0.66 * math.pi * k / n_seg_d),
            nd_cy + nd_ry * math.sin(-1.12 * math.pi + 0.66 * math.pi * k / n_seg_d),
        )
        for k in range(n_seg_d + 1)
    ]
    for k in range(n_seg_d):
        ax, ay = n_arc[k]
        bx, by = n_arc[k + 1]
        sc.quad((ax, ay, 0.15), (bx, by, 0.15), (bx, by, z_pod_top), (ax, ay, z_pod_top), p["hc_charcoal"])
        for zr_l in np.arange(5.8, z_pod_top - 0.2, 0.65):
            sc.beam((ax, ay - 0.04, float(zr_l)), (bx, by - 0.04, float(zr_l)), 0.12, 0.08, p["hc_trim"])
    sc.poly3d([(nd_cx, nd_cy, z_pod_top)] + [(px, py, z_pod_top) for px, py in n_arc], p["hc_charcoal"])

    # West Mall Frontage (`x in [-32.0 .. +11.5], y = 0.0`): 1F recessed dark columns + `storefront.display` + C08-D black canopy
    sc.box((-10.0, 3.6, 3.0), (43.0, 0.3, 4.0), p["interior_dark"])
    _quad_y(sc, -31.5, 11.5, 0.15, bz, 4.95, p["glass_shop_clear"], face_south=True)
    for col_x in (-31.0, -24.5, -18.0, -11.5, -5.0, 1.5, 8.0):
        sc.box((col_x, -1.10, 0.5 * (bz + 5.05)), (0.76, 0.76, 5.05 - bz), p["hc_charcoal"])
    disp_tones = (p["ad_crimson"], p["hc_gold_csc"], p["sign_green"], p["sign_white"])
    for idx_b, bx_c in enumerate((-27.8, -21.2, -14.8, -8.2, -1.8, 4.8)):
        storefront_display(sc.child((bx_c, 0.45, bz), 0.0), 4.2, idx_b + 1, p["mullion_dark"], p["interior_glow"], p["shelf_wood"], disp_tones, clear_depth=2.4)

    # Projecting C08-D dark-metal-edged cantilever canopy (`y in [-3.3 .. 0.1], Z = 4.95..5.95 m`)
    sc.box((-13.5, -1.65, 5.45), (36.5, 3.35, 0.96), p["ad_black"])
    sc.box((-13.5, -3.32, 5.92), (36.7, 0.22, 0.14), p["hc_trim"])
    for sx, sw, stxt, sfg in ((-26.5, 6.8, "智选假日酒店", "sign_green"), (-18.5, 5.4, "SUBWAY 赛百味", "hc_gold_csc"), (-11.8, 5.4, "2F 烧肉牧场", "hc_gold_csc"), (-5.2, 5.2, "华夏良子", "sign_white")):
        sc.text_3d(stxt, (sx, -3.38, 5.45), 0.40, p[sfg], local_yaw=0.0, max_width=sw - 0.3, bold=True, depth=0.05)
    sc.box((8.2, -1.25, 4.68), (7.0, 2.55, 0.82), p["ad_black"])
    sc.text_3d("BURGER KING 汉堡王", (8.2, -2.56, 4.68), 0.38, p["sign_white"], local_yaw=0.0, max_width=6.4, bold=True, depth=0.05)

    # 2F-4F Mall Curtain Wall (`x in [-31.5 .. +9.2]`): 8 structural bays x 4 narrow vertical panes + horizontal louver spandrels
    # + Warm Amber/Terracotta Glazed Interior Atrium in `x in [+1.2 .. +9.2]` (replacing flat red/orange poster!)
    sc.box((-15.0, 1.45, 10.4), (32.5, 0.4, 8.8), p["blind_tones"][0])
    sc.box((5.2, 1.35, 10.4), (7.8, 0.4, 8.6), p["terracotta_warm"])
    for z_glow in (7.4, 10.6, 13.8):
        sc.box((5.2, 0.95, z_glow), (7.4, 0.6, 0.25), p["interior_glow"])
        sc.box((-15.0, 0.95, z_glow), (32.0, 0.6, 0.22), p["interior_slab"])

    _quad_y(sc, -31.5, 9.2, 0.10, 6.0, 14.9, p["glass_crystal_sky"], face_south=True)
    # 8 main structural piers + 3 narrow sub-mullions (4 narrow glass panes!) per bay
    bay_xs = np.linspace(-31.5, 9.2, 9)
    for bi_m in range(8):
        xa_b, xb_b = float(bay_xs[bi_m]), float(bay_xs[bi_m + 1])
        sc.box((xa_b, -0.02, 10.45), (0.28, 0.32, 9.1), p["hc_charcoal"])
        for sub_k in (1, 2, 3):
            sx_m = xa_b + (xb_b - xa_b) * (sub_k / 4.0)
            sc.box((sx_m, 0.04, 10.45), (0.075, 0.16, 8.9), p["mullion_dark"])
    sc.box((9.2, -0.02, 10.45), (0.28, 0.32, 9.1), p["hc_charcoal"])

    # Horizontal dark-bronze louver spandrel bands between 2F, 3F & 4F (`Screenshots 5 & 6 Left`!)
    for sz in (8.55, 11.75, 14.85):
        sc.box((-11.15, -0.05, sz), (41.0, 0.42, 0.56), p["hc_charcoal"])
        for dl in (-0.16, 0.0, 0.16):
            sc.beam((-31.5, -0.27, sz + dl), (9.2, -0.27, sz + dl), 0.06, 0.04, p["hc_bronze_lt"])

    # Large Golden-Yellow 3D `CSC` + Red 3D `望京华彩商业中心` on upper podium fascia (`Z = 15.85 m`, `Screenshots 4-6 Left`!)
    sc.box((-11.0, -0.08, 16.05), (41.5, 0.45, 2.35), p["hc_charcoal"])
    sc.text_3d("CSC", (-23.2, -0.36, 15.95), 1.66, p["hc_gold_csc"], local_yaw=0.0, max_width=7.8, bold=True, depth=0.14)
    sc.text_3d("望京华彩商业中心", (-9.8, -0.34, 15.95), 1.32, p["sign_red"], local_yaw=0.0, max_width=17.8, bold=True, depth=0.12)

    # North face along Wangjing North Rd (`x = x_north`, visible in `Est_C08_GB_R`!)
    _quad_x(sc, x_north - 0.05, 8.5, mall_depth - 8.0, 1.2, 15.4, p["hc_hotel_glass"], face_east=False)
    sc.text_3d("北京望京万象汇  MixC", (x_north - 0.22, 42.0, 14.0), 1.45, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=32.0, bold=True, depth=0.10)

    # C. Holiday Inn Express Wide Dark-Charcoal Square-Grid Guestroom Hotel Tower (`x in [-24.0 .. +14.0], y in [1.2 .. 22.8], Z = 17.4..61.5 m`)
    tx0, tx1 = -24.0, 14.0
    ty0, ty1 = 1.2, 22.8
    tcx, tcy = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
    tw, td = tx1 - tx0, ty1 - ty0
    z_t0, z_t1 = z_pod_top, height_m  # 61.5 m true height!

    # Deep dark metallic charcoal portal frame surrounding West (`-Y`), East (`+Y`), North (`-X`), and South (`+X`)
    sc.box((tx0 + 1.45, tcy, 0.5 * (z_t0 + z_t1)), (2.9, td, z_t1 - z_t0), p["hc_charcoal"])
    sc.box((tx1 - 1.45, tcy, 0.5 * (z_t0 + z_t1)), (2.9, td, z_t1 - z_t0), p["hc_charcoal"])
    sc.box((tcx, tcy, z_t1 - 1.55), (tw, td + 0.2, 3.10), p["hc_charcoal"])
    sc.box((tcx, tcy, z_t1 + 0.12), (tw + 0.3, td + 0.4, 0.24), p["hc_trim"])
    sc.box((tcx, tcy, 0.5 * (z_t0 + z_t1 - 3.1)), (tw - 2.4, td - 2.2, z_t1 - 3.1 - z_t0), p["interior_dark"])

    # Square-Grid Guestroom Facade (`20` columns x `12` stories):
    # Flush dark charcoal horizontal spandrels AND flush dark charcoal vertical mullions (`ty0 + 0.14`) -> ZERO bright white pinstripes!
    # Varied per-room interior hotel curtains/blinds behind clear reflective hotel glass (`Screenshot 4 Left`!)
    n_cols_h = 20
    col_edges = np.linspace(tx0 + 2.9, tx1 - 2.9, n_cols_h + 1)
    fl_h = 3.38
    n_hfl = int((z_t1 - 3.1 - z_t0) // fl_h)
    rng_h = Random(20230104)

    for fl in range(n_hfl):
        zf0 = z_t0 + 0.22 + fl * fl_h
        zf1 = zf0 + fl_h - 0.56
        is_crown_frieze = fl >= n_hfl - 2
        g_use = p["hc_crown_frieze"] if is_crown_frieze else p["hc_hotel_glass"]

        # Per-room interior curtain/blind backing panels (`ty0 + 0.62`) so individual square guestroom windows read at 2.3x zoom!
        for ci_h in range(n_cols_h):
            cxa, cxb = float(col_edges[ci_h]) + 0.10, float(col_edges[ci_h + 1]) - 0.10
            if is_crown_frieze:
                b_mat = p["blind_tones"][2 if (ci_h + fl) % 2 == 0 else 1]  # Bright pale-grey blinds on top 2 floors!
            else:
                pick = rng_h.randrange(7)
                b_mat = p["interior_dark"] if pick >= 5 else p["blind_tones"][pick % 5]
            _quad_y(sc, cxa, cxb, ty0 + 0.62, zf0, zf1, b_mat, face_south=True)
            _quad_y(sc, cxa, cxb, ty1 - 0.62, zf0, zf1, b_mat, face_south=False)

        _quad_y(sc, tx0 + 2.9, tx1 - 2.9, ty0 + 0.36, zf0, zf1, g_use, face_south=True)
        _quad_y(sc, tx0 + 2.9, tx1 - 2.9, ty1 - 0.36, zf0, zf1, g_use, face_south=False)
        _quad_x(sc, tx1 - 0.32, ty0 + 2.2, ty1 - 2.2, zf0, zf1, g_use, face_east=True)
        _quad_x(sc, tx0 + 0.32, ty0 + 2.2, ty1 - 2.2, zf0, zf1, g_use, face_east=False)

        # Flush horizontal floor spandrel beam in the exact same outer plane (`ty0 + 0.14`) as the vertical mullions!
        sc.box((tcx, ty0 + 0.16, zf1 + 0.28), (tw - 5.6, 0.36, 0.56), p["hc_trim"])
        sc.box((tcx, ty1 - 0.16, zf1 + 0.28), (tw - 5.6, 0.36, 0.56), p["hc_trim"])
        sc.box((tx1 - 0.16, tcy, zf1 + 0.28), (0.36, td - 4.2, 0.56), p["hc_trim"])
        sc.box((tx0 + 0.16, tcy, zf1 + 0.28), (0.36, td - 4.2, 0.56), p["hc_trim"])

    for mx_i in col_edges:
        sc.box((float(mx_i), ty0 + 0.16, 0.5 * (z_t0 + z_t1 - 3.1)), (0.24, 0.36, z_t1 - 3.1 - z_t0), p["hc_pilaster"])
        sc.box((float(mx_i), ty1 - 0.16, 0.5 * (z_t0 + z_t1 - 3.1)), (0.24, 0.36, z_t1 - 3.1 - z_t0), p["hc_pilaster"])
    for my_i in np.linspace(ty0 + 2.4, ty1 - 2.4, 7):
        sc.box((tx1 - 0.16, float(my_i), 0.5 * (z_t0 + z_t1 - 3.1)), (0.36, 0.26, z_t1 - 3.1 - z_t0), p["hc_pilaster"])

    # Holiday Inn Express green 'H' badge + pale ice-cyan 3D crown sign (`Screenshot 4 Left`!)
    sc.box((tx0 + 2.25, ty0 - 0.10, z_t1 - 1.55), (2.45, 0.20, 2.25), p["sign_green"])
    sc.text_3d("H", (tx0 + 2.25, ty0 - 0.24, z_t1 - 1.55), 1.65, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.08)
    sc.text_3d("Holiday Inn Express", (tx0 + 12.6, ty0 - 0.18, z_t1 - 1.55), 1.46, p["hc_ice_cyan"], local_yaw=0.0, max_width=16.8, bold=True, depth=0.10)


def _build_huacai_apartment_slab(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """E-W Narrow-End Terracotta-Brick & Tan Bay-Window Residential Slab (`w361714057/58/60`, `79.5-81m`)."""
    # Orient so `-Y` faces West (`(-1, 0)`) -> `w` (~16m) is the narrow West/East end, `d` (~54m) is the broad North/South flank!
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-1.0, 0.0))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d

    sc.box((0.0, 0.0, 1.8), (w + 0.4, d + 0.4, 3.6), p["apt_tan_spine"])
    sc.box((0.0, 0.0, 0.5 * height_m), (w, d, height_m), p["apt_brick_red"])
    # Tan corner pilasters & vertical central spines
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            sc.box((sx * (hw - 1.1), sy * (hd - 1.4), 0.5 * height_m), (2.3, 2.9, height_m + 0.4), p["apt_tan_spine"])
    sc.box((0.0, 0.0, height_m + 0.35), (w + 0.5, d + 0.5, 0.70), p["apt_tan_band"])
    sc.box((0.0, 0.0, height_m + 1.8), (w * 0.55, d * 0.32, 2.2), p["apt_tan_spine"])

    fl_h = 2.98
    n_fl = int((height_m - 3.8) // fl_h)
    # Narrow West (`-Y`) & East (`+Y`) end facades: twin projecting dark-framed glazed bay stacks (`WJ_03_facade` right!)
    for bx_off in (-0.26 * w, 0.26 * w):
        bw_bay = 0.28 * w
        sc.box((bx_off, -hd - 0.28, 0.5 * (height_m + 3.6)), (bw_bay + 0.24, 0.56, height_m - 3.6), p["mullion_dark"])
        sc.box((bx_off, hd + 0.28, 0.5 * (height_m + 3.6)), (bw_bay + 0.24, 0.56, height_m - 3.6), p["mullion_dark"])
        for fl in range(n_fl):
            z0 = 3.8 + fl * fl_h
            _quad_y(sc, bx_off - 0.5 * bw_bay, bx_off + 0.5 * bw_bay, -hd - 0.58, z0 + 0.25, z0 + 2.35, p["apt_glass"][fl % 4], face_south=True)
            _quad_y(sc, bx_off - 0.5 * bw_bay, bx_off + 0.5 * bw_bay, hd + 0.58, z0 + 0.25, z0 + 2.35, p["apt_glass"][fl % 4], face_south=False)

    # Broad North (`-X`, seen in `WJ_03_facade` & `C08-F`) & South (`+X`, seen in `C08-R` & `SV_05`!) 8-column bay facades
    n_cols = max(6, int(round(d / 6.2)))
    for kc in range(n_cols):
        by_c = -hd + (kc + 0.5) * (d / n_cols)
        if kc % 2 == 0:
            sc.box((-hw - 0.12, by_c, 0.5 * height_m), (0.24, 1.1, height_m), p["apt_tan_band"])
            sc.box((hw + 0.12, by_c, 0.5 * height_m), (0.24, 1.1, height_m), p["apt_tan_band"])
        for fl in range(n_fl):
            z0 = 3.8 + fl * fl_h
            gm = p["apt_glass"][(fl + kc) % 4]
            _quad_x(sc, -hw - 0.08, by_c - 1.8, by_c + 1.8, z0 + 0.30, z0 + 2.30, gm, face_east=False)
            _quad_x(sc, hw + 0.08, by_c - 1.8, by_c + 1.8, z0 + 0.30, z0 + 2.30, gm, face_east=True)
            if fl % 4 == 0:
                sc.box((0.0, 0.0, z0 - 0.08), (w + 0.22, d + 0.22, 0.18), p["apt_tan_band"])


def _build_yeqing_corner_podium(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """YeQing Plaza (`叶青大厦` `w332374051`, `23.0 m` 5F stone-and-glass corner podium at NE of 广顺北×望京北路)."""
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.45, -0.89))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d
    sc.box((0.0, 0.0, 0.5 * height_m), (w - 0.6, d - 0.6, height_m - 0.2), p["interior_dark"])
    sc.box((0.0, 0.0, 0.25), (w + 0.4, d + 0.4, 0.50), p["plinth_granite"])
    sc.box((0.0, 0.0, height_m + 0.25), (w + 0.5, d + 0.5, 0.50), p["warm_stone"])

    fl_h = (height_m - 0.6) / 5.0
    for fl in range(5):
        z0 = 0.6 + fl * fl_h
        z1 = z0 + fl_h - 0.75
        gm = p["silver_glass"][fl % 4]
        _quad_y(sc, -hw + 0.4, hw - 0.4, -hd, z0, z1, gm, face_south=True)
        _quad_y(sc, -hw + 0.4, hw - 0.4, hd, z0, z1, gm, face_south=False)
        _quad_x(sc, -hw, -hd + 0.4, hd - 0.4, z0, z1, gm, face_east=False)
        _quad_x(sc, hw, -hd + 0.4, hd - 0.4, z0, z1, gm, face_east=True)
        sc.box((0.0, 0.0, z1 + 0.38), (w + 0.25, d + 0.25, 0.75), p["warm_stone"])

    for k in range(int(w // 3.4) + 1):
        mx = -hw + w * k / max(1, int(w // 3.4))
        sc.box((mx, -hd - 0.10, 0.5 * height_m), (0.42, 0.24, height_m), p["warm_stone_dk"])
    for k in range(int(d // 3.4) + 1):
        my = -hd + d * k / max(1, int(d // 3.4))
        sc.box((-hw - 0.10, my, 0.5 * height_m), (0.24, 0.42, height_m), p["warm_stone_dk"])
    sc.text_3d("叶青大厦", (0.0, -hd - 0.24, height_m - 1.6), 1.45, p["sign_dark"], local_yaw=0.0, max_width=14.0, bold=True, depth=0.10)


# ---------------------------------------------------------------------------
# 6. XIYUAN-4 TWIN-ARCH TOWERS & KOREATOWN 2F RETAIL STRIP (`wj`)
# ---------------------------------------------------------------------------

def _build_xiyuan4_hero_tower(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float, hero_kind: str) -> None:
    """Wangjing Xiyuan Zone 4 high-rise residential tower (`80-83m`) with Twin-Arch Crown or Cantilevered Balcony Stack."""
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(0.64, 0.77))  # Facing NE toward Wangjing St
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d
    wall_m = p["xy_beige"] if hero_kind == "xiyuan4_beige" else p["xy_white"]
    trim_m = p["warm_stone_dk"] if hero_kind == "xiyuan4_beige" else p["xy_ivory"]

    # Cruciform / notched residential plan massing
    sc.box((0.0, 0.0, 0.5 * height_m), (w * 0.76, d, height_m), wall_m)
    sc.box((0.0, 0.0, 0.5 * height_m), (w, d * 0.68, height_m), wall_m)
    sc.box((0.0, 0.0, 0.35), (w * 0.78 + 0.3, d + 0.3, 0.70), p["plinth_granite"])
    sc.box((0.0, 0.0, height_m + 0.25), (w * 0.78 + 0.4, d + 0.4, 0.50), trim_m)

    fl_h = 2.95
    n_fl = int((height_m - 2.4) // fl_h)
    n_wx = max(4, int(round((w * 0.72) / 3.8)))
    n_wy = max(3, int(round((d * 0.64) / 3.8)))
    # Vertical recessed stair/elevator core dark window slot & ivory pilasters (`WJ_04_facade` lived-in residential rhythm!)
    sc.box((0.0, -hd - 0.03, 0.5 * (height_m + 2.4)), (1.45, 0.14, height_m - 2.8), p["xy_recess"])
    for px_p in (-0.36 * w, -0.12 * w, 0.12 * w, 0.36 * w):
        sc.box((px_p, -hd - 0.06, 0.5 * height_m), (0.36, 0.18, height_m), trim_m)
        sc.box((px_p, hd + 0.06, 0.5 * height_m), (0.36, 0.18, height_m), trim_m)

    for fl in range(n_fl):
        z0 = 2.2 + fl * fl_h
        gm = p["apt_glass"][fl % 4]
        for kx in range(n_wx):
            wx_c = -0.35 * w + (kx + 0.5) * (0.70 * w / n_wx)
            _quad_y(sc, wx_c - 0.95, wx_c + 0.95, -hd - 0.05, z0 + 0.35, z0 + 2.15, gm, face_south=True)
            _quad_y(sc, wx_c - 0.95, wx_c + 0.95, hd + 0.05, z0 + 0.35, z0 + 2.15, gm, face_south=False)
            # Window mullion crossbars + staggered exterior split-AC condenser units (`空调外机`)!
            sc.box((wx_c, -hd - 0.07, z0 + 1.25), (0.07, 0.06, 1.80), trim_m)
            if (fl + kx * 2) % 3 != 0 and fl >= 1:
                ac_x = wx_c + (1.22 if kx % 2 == 0 else -1.22)
                if abs(ac_x) < 0.37 * w:
                    sc.box((ac_x, -hd - 0.22, z0 + 0.72), (0.78, 0.34, 0.54), p["xy_ivory"])
                    sc.cylinder((ac_x - 0.12, -hd - 0.39, z0 + 0.72), (ac_x - 0.12, -hd - 0.41, z0 + 0.72), 0.19, p["xy_recess"], segments=10)
        for ky in range(n_wy):
            wy_c = -0.31 * d + (ky + 0.5) * (0.62 * d / n_wy)
            _quad_x(sc, -hw - 0.05, wy_c - 0.95, wy_c + 0.95, z0 + 0.35, z0 + 2.15, gm, face_east=False)
            _quad_x(sc, hw + 0.05, wy_c - 0.95, wy_c + 0.95, z0 + 0.35, z0 + 2.15, gm, face_east=True)
            if (fl + ky) % 3 == 0 and fl >= 1:
                sc.box((-hw - 0.22, wy_c + 1.15, z0 + 0.72), (0.34, 0.78, 0.54), p["xy_ivory"])
                sc.box((hw + 0.22, wy_c + 1.15, z0 + 0.72), (0.34, 0.78, 0.54), p["xy_ivory"])
        if fl % 2 == 0:
            sc.box((0.0, 0.0, z0 - 0.08), (w * 0.77, d + 0.18, 0.16), trim_m)

    if hero_kind == "xiyuan4_cantilever":
        # Upper-half cantilevered blue-glazed balcony bay on front face (`WJ_04_facade` right hero tower!)
        z_cant0 = height_m * 0.52
        ch_span = height_m - 0.5 - z_cant0
        sc.box((0.0, -hd - 0.85, z_cant0 + 0.5 * ch_span), (w * 0.54, 1.70, ch_span), wall_m)
        for fl in range(int((z_cant0 - 2.2) // fl_h), n_fl):
            z0 = 2.2 + fl * fl_h
            _quad_y(sc, -0.25 * w, 0.25 * w, -hd - 1.72, z0 + 0.25, z0 + 2.35, p["silver_glass"][fl % 4], face_south=True)
            sc.box((0.0, -hd - 0.88, z0 + 2.42), (w * 0.55, 1.76, 0.24), trim_m)

    if hero_kind == "xiyuan4_arch":
        # Signature Symmetrical Twin-Arch Flying-Buttress Rooftop Crown (`双拱冠`, `C05-F`, `C05-R`, `WJ_04_facade`!)
        core_w = w * 0.26
        pent_h = 5.8
        sc.box((0.0, 0.0, height_m + 0.5 * pent_h), (core_w, d * 0.42, pent_h), wall_m)
        for side in (-1.0, 1.0):
            x_in = side * 0.5 * core_w
            x_out = side * 0.36 * w
            sc.box((x_out, 0.0, height_m + 1.8), (0.85, 1.6, 3.6), wall_m)
            sc.beam((x_out, 0.0, height_m + 3.5), (x_in, 0.0, height_m + pent_h - 0.3), 1.45, 0.65, wall_m)


def _build_koreatown_2f_retail_strip(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """2F Koreatown Dining & Convenience Retail Podium along Wangjing St SW sidewalk (`Z = 0..8.85 m`)."""
    # Orient so `-Y` faces NE (`(+0.64, +0.77)`) toward Wangjing St!
    # Wait: along `-Y` facing NE (`yaw = atan2(0.635, -0.772) = 2.453 rad`? Let's use `_oriented_rect_spec`!):
    cx, cy, span_w, depth_d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(0.635, 0.772))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * span_w, 0.5 * depth_d

    shops = (
        ("韩式料理", "sign_dark", "sign_white", "normal"),
        ("药房 · 诊所", "sign_green", "sign_white", "normal"),
        ("传统参鸡汤", "ad_wood", "sign_gold", "normal"),
        ("炭火烤肉", "kt_crimson", "sign_white", "blade"),
        ("老金汤饭", "sign_dark", "sign_gold", "normal"),
        ("二层入口 · 烤肉", "kt_crimson", "sign_white", "blade"),
        ("7-ELEVEn 24H", "sign_white", "sign_green", "711"),
        ("石锅拌饭 · 炸鸡", "sign_dark", "sign_red", "normal"),
        ("雪浓汤 · 冷面", "kt_navy", "sign_white", "blade"),
        ("烘焙 · 咖啡", "ad_wood", "sign_white", "normal"),
        ("脊骨土豆汤", "kt_crimson", "sign_white", "normal"),
        ("韩式炸酱面", "sign_dark", "sign_gold", "blade"),
        ("春川铁板鸡", "kt_crimson", "sign_gold", "normal"),
        ("安东炖鸡", "kt_navy", "sign_white", "normal"),
        ("首尔烤牛肠", "sign_dark", "sign_red", "blade"),
        ("紫菜包饭 · 鱼饼", "sign_green", "sign_white", "normal"),
        ("韩品生活超市", "kt_crimson", "sign_white", "normal"),
        ("果臻鲜坊 · 阳光房", "sign_green", "sign_white", "sunroom"),
    )
    n_shops = len(shops)
    pitch = span_w / n_shops

    # 2-Step Dark-Granite Shop Entrance Threshold Stairs along front (`y = -hd - 0.85 .. -hd`, rising `0.15 -> 0.52 m`)
    sc.box((0.0, -hd - 0.45, 0.24), (span_w + 0.2, 0.95, 0.22), p["plinth_granite"])
    sc.box((0.0, -hd - 0.20, 0.42), (span_w + 0.2, 0.50, 0.20), p["step_dk"])

    # Solid rear 1F/2F core (`y in [-hd + 3.0 .. +hd]`) + 2F floor & roof cornices
    sc.box((0.0, 1.5, 4.42), (span_w, max(3.0, depth_d - 3.0), 8.65), p["kt_grey"])
    sc.box((0.0, -hd + 1.5, 0.34), (span_w, 3.1, 0.36), p["interior_slab"])
    sc.box((0.0, -hd + 1.4, 4.25), (span_w + 0.2, 3.3, 0.48), p["kt_cornice"])
    sc.box((0.0, -hd - 0.12, 4.54), (span_w + 0.3, 0.42, 0.26), p["kt_cornice"])
    sc.box((0.0, 0.0, 8.70), (span_w + 0.3, depth_d + 0.2, 0.32), p["kt_cornice"])

    # Note: in this local frame, `-Y` faces NE toward Wangjing St, so moving from SE to NW is `-X -> +X` or `+X -> -X`:
    # Let's check: outward `-Y` = `(+0.635, +0.772)` (NE) -> `yaw = atan2(0.635, -0.772) = +2.453 rad` (`140.6°`).
    # Then local `+X` = `(cos 140.6°, sin 140.6°) = (-0.772, +0.635)` = **NW along Wangjing St**!!
    # So `idx = n_shops - 1` (`+X` end) IS THE EXACT NW CORNER (`sunroom`)!! Non-mirrored AND exact NW sunroom!
    disp_tones = (p["kt_crimson"], p["sign_gold"], p["sign_green"], p["sign_white"])
    for idx, (label, bg_k, fg_k, st_mode) in enumerate(shops):
        bx0 = -hw + idx * pitch
        bx1 = bx0 + pitch
        bcx = 0.5 * (bx0 + bx1)
        sc.box((bx0 + 0.22, -hd + 0.20, 2.35), (0.44, 0.46, 3.95), p["plinth_granite"])
        storefront_display(sc.child((bcx, -hd + 0.55, 0.52), 0.0), min(4.8, pitch - 1.1), idx + 1, p["mullion_dark"], p["interior_glow"], p["shelf_wood"], disp_tones, clear_depth=2.25)
        _quad_y(sc, bx0 + 0.46, bx1 - 0.46, -hd + 0.22, 0.56, 3.45, p["glass_shop_clear"], face_south=True)
        for dmx in (-0.28 * pitch, 0.0, 0.28 * pitch):
            sc.box((bcx + dmx, -hd + 0.18, 2.0), (0.07, 0.08, 2.88), p["mullion_dark"])

        # 1F Signboard Cassette (`Z = 3.48..4.42 m`)
        sb_h = 0.88 + 0.06 * (idx % 3)
        sb_z = 3.48 + 0.5 * sb_h
        sb_w = pitch - 0.18
        sc.box((bcx, -hd - 0.18, sb_z), (sb_w, 0.38, sb_h), p[bg_k])
        if st_mode == "711":
            for z_off, ck in ((0.22, "sign_orange"), (0.0, "sign_green"), (-0.22, "sign_red")):
                sc.box((bcx, -hd - 0.38, sb_z + z_off), (sb_w - 0.14, 0.04, 0.15), p[ck])
        else:
            sc.text_3d(label, (bcx, -hd - 0.39, sb_z), 0.42, p[fg_k], local_yaw=0.0, max_width=sb_w * 0.82, bold=True, depth=0.04)

        if st_mode == "blade":
            sc.box((bx1 - 0.12, -hd - 0.72, 3.25), (0.14, 0.86, 0.86), p["sign_white"])

        # 2F Casement Windows & AC units (or NW-end Sloped Glass Sunroom Conservatory!)
        if st_mode == "sunroom":
            _quad_y(sc, bx0 + 0.10, bx1 - 0.05, -hd - 0.35, 4.65, 7.35, p["glass_clear"], face_south=True)
            _quad_x(sc, bx1 - 0.05, -hd - 0.35, -hd + 3.2, 4.65, 7.35, p["glass_clear"], face_east=True)
            sc.quad((bx0 + 0.10, -hd - 0.35, 7.35), (bx1 - 0.05, -hd - 0.35, 7.35), (bx1 - 0.05, -hd + 2.4, 8.50), (bx0 + 0.10, -hd + 2.4, 8.50), p["glass_clear"])
        else:
            _quad_y(sc, bx0 + 0.65, bx1 - 0.65, -hd + 0.12, 5.25, 7.55, p["apt_glass"][idx % 4], face_south=True)
            sc.box((bcx, -hd + 0.08, 6.40), (0.08, 0.10, 2.30), p["col_white"])
            if idx % 2 == 0:
                sc.box((bx0 + 0.38, -hd - 0.14, 5.55), (0.76, 0.30, 0.50), p["xy_white"])


# ---------------------------------------------------------------------------
# Master Entry Point for All 26 Tier-1 Hero Landmarks
# ---------------------------------------------------------------------------

def build_all_wangjing_heroes(ir: Any, hero_buildings: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Dispatch and construct all 26 true-scale Tier-1 Hero Landmarks into `ir`."""
    p = make_hero_palette(ir)
    scope = ir.batch("wangjing_tier1_heroes", category="core")
    built_ids: List[str] = []

    build_soho_plaza_and_canopy(scope, p)

    for b in hero_buildings:
        hk = b.get("hero_kind", "")
        poly = b["poly"]
        hm = float(b["height_m"])
        lv = int(b["levels"])

        if hk in ("soho_t1", "soho_t2", "soho_t3"):
            _build_soho_tower_on_osm(scope, p, poly, hm, lv, hk)
        elif hk in ("soho_p1", "soho_p2"):
            _build_soho_pavilion_on_osm(scope, p, poly, hm, hk)
        elif hk == "greenland_main":
            _build_greenland_supertall(scope, p, poly, hm)
        elif hk == "greenland_podium":
            _build_greenland_folded_podium(scope, p, poly, hm)
        elif hk == "greenland_ab_stepped":
            _build_greenland_ab_stepped(scope, p, poly, hm)
        elif hk == "greenland_ab":
            _build_vertical_fin_office_tower(scope, p, poly, hm, dark_tone=True, brand_text="绿地中心", brand_mat_key="sign_gold")
        elif hk == "hongtai_louver_pavilion":
            _build_hongtai_louver_pavilion(scope, p, poly, hm)
        elif hk == "soho_east_retail":
            _build_soho_east_corner_retail(scope, p, poly, hm)
        elif hk == "alibaba_a":
            _build_vertical_fin_office_tower(scope, p, poly, hm, dark_tone=False, brand_text="", brand_mat_key="sign_orange", monument_wall=True)
        elif hk == "alibaba_b":
            _build_vertical_fin_office_tower(scope, p, poly, hm, dark_tone=False, brand_text="阿里中心", brand_mat_key="sign_orange")
        elif hk == "jinhui_tower":
            _build_vertical_fin_office_tower(scope, p, poly, hm, dark_tone=False, brand_text="金辉大厦", brand_mat_key="sign_gold")
        elif hk == "posco_twin":
            _build_posco_twin_towers(scope, p, poly)
        elif hk in ("poly_t1", "poly_t2", "poly_t3"):
            _build_poly_elliptical_diagrid(scope, p, poly, hm, hk)
        elif hk == "huacai_center":
            _build_huacai_commercial_center(scope, p, poly, hm)
        elif hk == "huacai_apt":
            _build_huacai_apartment_slab(scope, p, poly, hm)
        elif hk == "yeqing_corner":
            _build_yeqing_corner_podium(scope, p, poly, hm)
        elif hk in ("xiyuan4_arch", "xiyuan4_cantilever", "xiyuan4_beige"):
            _build_xiyuan4_hero_tower(scope, p, poly, hm, hk)
        elif hk == "koreatown_retail":
            _build_koreatown_2f_retail_strip(scope, p, poly, hm)
        else:
            continue
        built_ids.append(b["id"])

    return {"hero_count": len(built_ids), "hero_ids": built_ids, "hero_faces": scope.buf.num_faces}
