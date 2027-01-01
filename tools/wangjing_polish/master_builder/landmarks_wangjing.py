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

from functools import lru_cache
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fontTools.ttLib import TTFont
import mapbox_earcut as earcut
import numpy as np
import shapely as s
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.storefront import display as storefront_display
from ir_model import _GlyphOutlinePen


@lru_cache(maxsize=2)
def _load_korean_font() -> Optional[Tuple[Any, Dict[int, str]]]:
    for cand in (Path(r"C:\Windows\Fonts\malgunbd.ttf"), Path(r"C:\Windows\Fonts\malgun.ttf")):
        if cand.is_file():
            tt = TTFont(str(cand), lazy=True)
            return tt.getGlyphSet(), tt.getBestCmap()
    return None


@lru_cache(maxsize=512)
def _extrude_hangul_glyph(ch: str) -> Tuple[float, List[Tuple[float, float, float]], List[Tuple[int, ...]]]:
    loaded = _load_korean_font()
    if loaded is None:
        return 500.0, [], []
    gs, cmap = loaded
    if ch in (" ", "\t", "·"):
        sn = cmap.get(ord(" "))
        return float(gs[sn].width if sn and sn in gs else 420.0), [], []
    gname = cmap.get(ord(ch))
    if not gname or gname not in gs:
        return 500.0, [], []
    glyph = gs[gname]
    pen = _GlyphOutlinePen(gs)
    glyph.draw(pen)
    outers: List[Polygon] = []
    holes: List[Polygon] = []
    for raw in pen.contours:
        if len(raw) < 3:
            continue
        poly = Polygon(raw)
        if abs(poly.area) < 1.0:
            continue
        fixed = poly.buffer(0)
        if fixed.is_empty:
            continue
        if Polygon(raw).exterior.is_ccw:
            holes.append(fixed)
        else:
            outers.append(fixed)
    if not outers and holes:
        outers, holes = holes, []
    if not outers:
        return float(glyph.width), [], []
    resolved = []
    for ext in outers:
        inner = [h for h in holes if ext.covers(h.representative_point()) and h.area < ext.area]
        resolved.append(ext.difference(s.union_all(inner)) if inner else ext)
    merged = s.union_all(resolved).simplify(1.8, preserve_topology=True)
    parts = [orient(pt, sign=1.0) for pt in s.get_parts(merged) if isinstance(pt, Polygon) and pt.area > 1.5]
    verts: List[Tuple[float, float, float]] = []
    faces: List[Tuple[int, ...]] = []
    for poly in parts:
        ring_2d: List[Tuple[float, float]] = []
        ring_ends: List[int] = []
        edges: List[Tuple[int, int]] = []
        for ring in [poly.exterior, *poly.interiors]:
            st = len(ring_2d)
            coords = [(float(x), float(y)) for x, y in list(ring.coords)[:-1]]
            if len(coords) < 3:
                continue
            ring_2d.extend(coords)
            en = len(ring_2d)
            ring_ends.append(en)
            for idx in range(st, en):
                edges.append((idx, idx + 1 if idx + 1 < en else st))
        if not ring_ends:
            continue
        tris = earcut.triangulate_float64(
            np.asarray(ring_2d, dtype=np.float64),
            np.asarray(ring_ends, dtype=np.uint32),
        ).reshape(-1, 3)
        b0 = len(verts)
        k = len(ring_2d)
        for yl in (-1.0, 0.0):
            for gx, gz in ring_2d:
                verts.append((gx, yl, gz))
        for a, b, c in tris.tolist():
            faces.append((b0 + c, b0 + b, b0 + a))
        for a, b, c in tris.tolist():
            faces.append((b0 + k + a, b0 + k + b, b0 + k + c))
        for a, b in edges:
            faces.append((b0 + a, b0 + b, b0 + k + b, b0 + k + a))
    return float(glyph.width), verts, faces


def _hangul_3d(
    scope: Any,
    text: str,
    local_pos: Tuple[float, float, float],
    height: float,
    mat: int,
    local_yaw: float = 0.0,
    max_width: Optional[float] = None,
    depth: float = 0.035,
) -> None:
    """Extrude true 3D Korean Hangul letters via Malgun Gothic Bold (`malgunbd.ttf`)."""
    if not text or not text.strip():
        return
    glyphs = [_extrude_hangul_glyph(ch) for ch in text]
    tot_adv = sum(g[0] for g in glyphs)
    if tot_adv <= 1.0:
        return
    # Malgun Gothic em = 1000 units (~820 cap height)
    scale_z = height / 820.0
    raw_w = tot_adv * scale_z
    scale_x = min(scale_z, max_width / max(0.01, raw_w) * scale_z) if max_width else scale_z
    cy, sy = math.cos(local_yaw), math.sin(local_yaw)
    ox, oy, oz = local_pos
    cur_u = -0.5 * tot_adv * scale_x
    all_v: List[Tuple[float, float, float]] = []
    all_f: List[Tuple[int, ...]] = []
    for adv, gv, gf in glyphs:
        if gv and gf:
            base = len(all_v)
            for gx, gy, gz in gv:
                lx = cur_u + gx * scale_x
                ly = gy * depth
                lz = (gz - 340.0) * scale_z
                wx = ox + cy * lx - sy * ly
                wy = oy + sy * lx + cy * ly
                all_v.append((wx, wy, oz + lz))
            for f in gf:
                all_f.append(tuple(base + idx for idx in f))
        cur_u += adv * scale_x
    if all_f:
        scope.mesh(all_v, all_f, mat, smooth=False)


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
        "diagrid_mullion": m("diagrid_mullion_silver", "#d6e2ee", "metal", rough=0.18, metal=0.68),
        "podium_charcoal_glass": m("podium_charcoal_glass", "#2b3845", "glass", rough=0.03, metal=0.46),
        "podium_silver_glass": m("podium_silver_glass", "#94bad4", "glass", rough=0.03, metal=0.38),
        "podium_louver_dark": m("podium_louver_dark", "#242b33", "metal", rough=0.38, metal=0.48),
        "glass_jade": m("glass_jade", "#8fb6c4", "glass", rough=0.05, metal=0.36),
        "glass_jade_lt": m("glass_jade_lt", "#9fc3d2", "glass", rough=0.04, metal=0.38),
        "glass_mirror": m("sky_glass_mirror", "#b8d4e8", "facade_glass", rough=0.04, metal=0.55),
        "led_black": m("led_black", "#1e232a", "plain", rough=0.44, metal=0.12),
        "hoard_green": m("hoard_corrug_forest", "#1f4b33", "plain", rough=0.60, tile_m=1.20),
        "hoard_dark": m("hoard_corrug_dark", "#1d462f", "plain", rough=0.62, tile_m=1.20),
        "hoard_post": m("hoard_steel_post", "#193b27", "metal", rough=0.48, metal=0.38),
        "haz_yellow": m("haz_yellow", "#d9a726", "paint", rough=0.48),
        "haz_black": m("haz_black", "#1f2226", "plain", rough=0.72),
        "poly_cream_stone": m("poly_cream_stone", "#e5d8c3", "plain", rough=0.64),
        "poly_cream_dk": m("poly_cream_dk", "#cbbba2", "plain", rough=0.68),
        "poly_dark_bay": m("poly_dark_bay", "#282e36", "metal", rough=0.44, metal=0.34),
        "hedge_winter_dk": m("hedge_winter_dk_leaf", "#203421", "leaf", rough=0.84),
        "soho_shadow_band": m("soho_shadow_band", "#171e26", "metal", rough=0.42, metal=0.38),
        "kt_woori_blue": m("kt_woori_blue", "#0e5cab", "paint", rough=0.32, emit=0.30),
        "kt_amber_glow": m("kt_amber_glow", "#f6d296", "plain", rough=0.30, emit=0.84),
        "kt_gold_warm": m("kt_gold_warm", "#e9b63b", "paint", rough=0.32, metal=0.25, emit=0.34),
        "white_rail_hero": m("white_rail_hero", "#eaedf0", "paint", rough=0.32, metal=0.18),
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
        m(f"soho_gls_{i}", c, "facade_glass", rough=0.06 + 0.008 * i, metal=0.48)
        for i, c in enumerate(("#364f64", "#44627a", "#2e4558", "#51718a"))
    ]
    p["diagrid_glass"] = [
        m(f"diag_gls_{i}", c, "facade_glass", rough=0.04 + 0.008 * i, metal=0.56)
        for i, c in enumerate(("#a6cce6", "#bcdbf1", "#8fb8d6", "#d1e7f7"))
    ]
    p["silver_glass"] = [
        m(f"silv_gls_{i}", c, "facade_glass", rough=0.05 + 0.008 * i, metal=0.54)
        for i, c in enumerate(("#92b8d6", "#a8cae4", "#7fa7c7", "#bad8ef"))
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
    else:  # soho_t2 (broad sweeping pebble dome matching WJ_01_facade & C06-R!)
        end_u, end_v, t_pow = 0.40, 0.54, 1.92
        peak_shift = np.array([1.5, -2.2])

    z_base = 0.16
    fl_h = (height_m - z_base) / max(1, levels)
    recess_m = 0.58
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

        mull_step = 1 if fl < 22 else 2
        for k in range(0, n_pts, mull_step):
            mx = 0.5 * (gl0[k][0] + gl1[k][0]) + 0.03 * nw0[k][0]
            my = 0.5 * (gl0[k][1] + gl1[k][1]) + 0.03 * nw0[k][1]
            scope.box((mx, my, 0.5 * (z0 + zw1)), (0.068, 0.068, win_h - 0.02), p["mullion_dark"])

        # 3-facet beveled silver-white aluminum ribbon fascia + deep dark recessed window shadow reveal
        nose_under = _inset_ring(rw1, nw1, -0.18 + wave)
        nose0 = _inset_ring(rw1, nw1, +0.01 + wave)
        nose_pk = _inset_ring(rrm, nrm, +0.10 + wave)
        nose1 = _inset_ring(rr1, nr1, -0.02 + wave)
        gl_top = _inset_ring(rr1, nr1, -recess_m)

        _annulus(scope, gl1, nose_under, zw1, p["soho_shadow_band"], face_up=False)
        _band(scope, nose_under, nose0, zw1, zw1 + 0.14, p["soho_soffit"], smooth=True)
        _band(scope, nose0, nose_pk, zw1 + 0.14, zrm, p["soho_alu"], smooth=True)
        _band(scope, nose_pk, nose1, zrm, zr1, p["soho_alu_hi"], smooth=True)
        _annulus(scope, gl_top, nose1, zr1, p["soho_shadow_band"], face_up=True)
        # Fine vertical aluminum panel seam grooves on lower 24 stories for 36 deg closeup (`Ref_WJ_detail_01`)
        if fl < 24:
            for k in range(0, n_pts, 2):
                sx = nose_pk[k][0] + 0.014 * nrm[k][0]
                sy = nose_pk[k][1] + 0.014 * nrm[k][1]
                syaw = math.atan2(nrm[k][0], -nrm[k][1])
                scope.box((sx, sy, 0.5 * (zw1 + 0.14 + zr1)), (0.028, 0.036, zr1 - (zw1 + 0.14) - 0.03), p["soho_soffit"], local_yaw=syaw)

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

    # 3 staggered cantilevered ribbon tiers with crisp beveled aluminum panel seam joints (`C06-D` & `WJ_01_facade`!)
    tier_specs = (
        (0.35, 0.20, 0.22, 4.10, 5.40, 7.80, "yunnan" if hero_kind == "soho_p1" else None),
        (0.95, 0.60, 0.62, 7.80, 9.15, 11.55, "soho"),
        (1.55, 1.00, 1.02, 11.55, 12.92, None, None),
    )
    prev_gl = gl_1f
    for t_idx, (dx_s, dy_s, expand, zr0, zr1, zw_top, smode) in enumerate(tier_specs):
        t_ring = [(x + dx_s + expand * nx, y + dy_s + expand * ny) for (x, y), (nx, ny) in zip(base_ring, base_nrms)]
        zrm = 0.52 * zr0 + 0.48 * zr1
        nose0 = _inset_ring(t_ring, base_nrms, -0.04)
        nose_pk = _inset_ring(t_ring, base_nrms, +0.13)
        nose1 = _inset_ring(t_ring, base_nrms, -0.04)
        _annulus(scope, prev_gl, nose0, zr0, p["soho_shadow_band"], face_up=False)
        _band(scope, nose0, nose_pk, zr0, zrm, p["soho_alu"], smooth=True)
        _band(scope, nose_pk, nose1, zrm, zr1, p["soho_alu_hi"], smooth=True)
        for k in range(n_pts):
            sx = nose_pk[k][0] + 0.015 * base_nrms[k][0]
            sy = nose_pk[k][1] + 0.015 * base_nrms[k][1]
            syaw = math.atan2(base_nrms[k][0], -base_nrms[k][1])
            scope.box((sx, sy, 0.5 * (zr0 + zr1)), (0.026, 0.036, zr1 - zr0 - 0.04), p["soho_soffit"], local_yaw=syaw)

        if zw_top is not None:
            gl_r = _inset_ring(t_ring, base_nrms, -0.96)
            core_r = _inset_ring(t_ring, base_nrms, -2.55)
            _annulus(scope, gl_r, nose1, zr1, p["soho_shadow_band"], face_up=True)
            _band(scope, core_r, core_r, zr1, zw_top, p["interior_dark" if t_idx == 0 else "interior_office"], smooth=True)
            _annulus(scope, core_r, gl_r, zr1 + 0.03, p["interior_slab"], face_up=True)
            _band(scope, gl_r, gl_r, zr1 + 0.02, zw_top - 0.02, p["soho_glass"][t_idx % 4], smooth=True)
            for k in range(n_pts):
                scope.box((gl_r[k][0] + 0.03 * base_nrms[k][0], gl_r[k][1] + 0.03 * base_nrms[k][1], 0.5 * (zr1 + zw_top)), (0.065, 0.065, zw_top - zr1 - 0.04), p["mullion_dark"])
            if smode == "soho":
                _place_ring_text(scope, (("S", -2.2, 0.96), ("O", -0.7, 0.96), ("H", 0.7, 0.96), ("O", 2.2, 0.96)), gl_r, base_nrms, 0.5 * (zr1 + zw_top), 0.12, p["sign_dark"], (0.92, -0.15))
            elif smode == "yunnan":
                _place_ring_text(scope, (("云", -2.4, 0.66), ("南", -0.8, 0.66), ("白", 0.8, 0.66), ("药", 2.4, 0.66)), nose_pk, base_nrms, 0.5 * (zr0 + zr1), 0.08, p["soho_soffit"], (0.85, 0.42))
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

    # Foreground tall dark-green Himalayan cedar (`雪松`, 12.2 m tall, right behind frosted canopy in `WJ_01_facade` & `WJ_detail_01`!)
    pines = (p["pine0"], p["pine1"], p["pine2"])
    evergreen_cypress(soho_sc.child((-22.2, 18.8, 0.16)), Random(91601), p["bark"], pines, height=12.4, radius=3.35)
    evergreen_cypress(soho_sc.child((-16.5, 22.8, 0.16)), Random(91603), p["bark"], pines, height=8.8, radius=2.35)
    evergreen_cypress(soho_sc.child((-15.0, -9.8, 0.16)), Random(91602), p["bark"], pines, height=7.2, radius=1.95)

    # Continuous dark winter manicured evergreen perimeter hedges (`#203421`) along SOHO sidewalk & plaza border (`WJ_01_facade` & `C06-F/R`!)
    for hy0, hy1, seed_h in ((-36.0, 26.5, 91611), (36.0, 62.0, 91612), (74.0, 112.0, 91613)):
        hlen = hy1 - hy0
        soho_sc.box((-15.2, 0.5 * (hy0 + hy1), 0.24), (1.42, hlen + 0.2, 0.18), p["plinth_granite"])
        soho_sc.box((-15.2, 0.5 * (hy0 + hy1), 0.64), (1.18, hlen - 0.1, 0.68), p["hedge_winter_dk"])
        hedge_fringe(soho_sc.child((-15.2, hy0, 0.30), 0.5 * math.pi), Random(seed_h), p["twig_winter"], (p["hedge_winter_dk"], p["pine0"]), hlen, 1.18, 0.68)

    # Low white tubular U-arch curbside guardrails along NW SOHO pavilion promenade (`C06-R` foreground!)
    for gy_a in np.arange(26.0, 94.0, 1.85):
        soho_sc.box((-12.42, float(gy_a), 0.32), (0.06, 0.06, 0.52), p["white_rail_hero"])
        soho_sc.beam((-12.42, float(gy_a), 0.54), (-12.42, float(gy_a) + 1.75, 0.54), 0.036, 0.036, p["white_rail_hero"])
        soho_sc.beam((-12.42, float(gy_a), 0.18), (-12.42, float(gy_a) + 1.75, 0.18), 0.030, 0.030, p["white_rail_hero"])
        for gk in (0.35, 0.70, 1.05, 1.40):
            soho_sc.cylinder((-12.42, float(gy_a) + gk, 0.18), (-12.42, float(gy_a) + gk, 0.53), 0.014, p["white_rail_hero"], segments=6)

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
                sc.beam((fm * hw_base, -hw_base, 0.20), (fa * hw_base, -hw_base, z_base), 0.18, 0.18, p["diagrid_mullion"])
                sc.beam((fm * hw_base, -hw_base, 0.20), (fb * hw_base, -hw_base, z_base), 0.18, 0.18, p["diagrid_mullion"])
            else:
                sc.beam((-hw_base, fm * hw_base, 0.20), (-hw_base, fa * hw_base, z_base), 0.18, 0.18, p["diagrid_mullion"])
                sc.beam((-hw_base, fm * hw_base, 0.20), (-hw_base, fb * hw_base, z_base), 0.18, 0.18, p["diagrid_mullion"])

    for fl in range(0, n_tiers + 1, 2):
        zf = z_base + fl * dh
        hw_f = hw_at(zf) - 0.55
        sc.box((0.0, 0.0, zf), (2.0 * hw_f, 2.0 * hw_f, 0.22), p["interior_slab"])

    faces_def = (
        ((1.0, 0.0), (0.0, -1.0)),
        ((0.0, 1.0), (1.0, 0.0)),
        ((-1.0, 0.0), (0.0, 1.0)),
        ((0.0, -1.0), (-1.0, 0.0)),
    )
    fold_out = 0.36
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
                # Fine, crisp metallic trapezoidal diagrid mullions (NOT thick chalk-white bars!)
                sc.beam(p00, pm, 0.086, 0.095, p["diagrid_mullion"])
                sc.beam(pm, p11, 0.086, 0.095, p["diagrid_mullion"])
                sc.beam(p10, pm, 0.086, 0.095, p["diagrid_mullion"])
                sc.beam(pm, p01, 0.086, 0.095, p["diagrid_mullion"])
            cl = (hw1 * nx - hw1 * ux, hw1 * ny - hw1 * uy, z1)
            cr = (hw1 * nx + hw1 * ux, hw1 * ny + hw1 * uy, z1)
            sc.beam(cl, cr, 0.062, 0.072, p["diagrid_mullion"])
        eb = (hw_base * nx - hw_base * ux, hw_base * ny - hw_base * uy, 0.15)
        et = (hw_top * nx - hw_top * ux, hw_top * ny - hw_top * uy, height_m)
        sc.beam(eb, et, 0.22, 0.22, p["diagrid_mullion"])

    # Crown (`height_m - 10.5 .. height_m`) + '绿地中心' gold crest on SW (-Y) and NW (-X) faces
    z_cmid = 0.5 * (z_diag_top + height_m)
    ch_h = height_m - z_diag_top
    sc.box((0.0, 0.0, z_cmid), (2.0 * hw_top - 0.3, 2.0 * hw_top - 0.3, ch_h), p["posco_silver"])
    for zr in (z_diag_top + 0.25, z_cmid, height_m - 0.25):
        sc.box((0.0, 0.0, zr), (2.0 * hw_top + 0.20, 2.0 * hw_top + 0.20, 0.26), p["diagrid_mullion"])
    sc.text_3d("绿地中心", (0.0, -hw_top - 0.16, z_cmid), 2.85, p["sign_gold"], local_yaw=0.0, max_width=18.0, bold=True, depth=0.16)
    sc.text_3d("绿地中心", (-hw_top - 0.16, 0.0, z_cmid), 2.85, p["sign_gold"], local_yaw=-0.5 * math.pi, max_width=18.0, bold=True, depth=0.16)


def _build_greenland_folded_podium(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """4F Dark Charcoal Reflective Folded-Glass Crystalline Commercial Podium (`w827549844`)
    with Recessed Soffit Louvers, Wide Inward-Folded Hexagonal Glass Atrium, Concrete Paver Apron,
    and Continuous Dark Forest-Green Corrugated Steel Hoarding (`#1f4b33`, `C07-F`, `WJ_02_facade`, `WJ_detail_02`).
    """
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.68, -0.73))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d
    z_1f = 4.65
    z_jade = height_m - 4.60
    z_top = height_m
    colonnade_setback = 3.85
    y_f = -hd

    # 1. Concrete Sidewalk Pavers & Granite Plinth Apron (eliminates any grass under hoarding in `C07-F` & `WJ_02_facade`!)
    sc.box((1.5, -5.0, 0.078), (w + 15.0, d + 13.5, 0.156), p["plaza_lt"])
    sc.box((0.0, 0.0, 0.15), (w + 0.6, d + 0.6, 0.30), p["plinth_granite"])
    # Corner stacked grey granite paving-brick pallets & green utility transformer box (`WJ_02_facade` & `WJ_detail_02` left!)
    for pk_i, px_pal in enumerate((-hw - 2.6, -hw - 1.1, -hw + 0.4)):
        sc.box((px_pal, y_f - 5.2, 0.62), (1.15, 1.10, 0.92), p["step_lt" if pk_i % 2 == 0 else "plaza_dk"])
    sc.box((-hw + 2.4, y_f - 5.8, 0.58), (1.35, 0.92, 0.85), p["hoard_green"])

    # 1F Recessed Colonnade (`y = -hd + 3.85`) with light brushed-stone columns & recessed horizontal soffit louvers!
    sc.box((0.0, colonnade_setback * 0.5 + 1.2, 0.5 * z_1f), (w - colonnade_setback * 1.4, d - colonnade_setback - 2.0, z_1f - 0.2), p["interior_dark"])
    _quad_y(sc, -hw + colonnade_setback, hw - 1.5, y_f + colonnade_setback, 0.24, z_1f - 0.08, p["glass_shop_clear"], face_south=True)
    _quad_x(sc, -hw + colonnade_setback, y_f + colonnade_setback, hd - 1.5, 0.24, z_1f - 0.08, p["glass_shop_clear"], face_east=False)

    # Recessed dark-charcoal soffit frame + fine horizontal metallic soffit louvers (`C07-F` & `WJ_detail_02`!)
    sc.box((0.0, y_f + 0.5 * colonnade_setback, z_1f - 0.06), (w - 0.15, colonnade_setback + 0.15, 0.14), p["podium_louver_dark"])
    sc.box((-hw + 0.5 * colonnade_setback, 0.0, z_1f - 0.06), (colonnade_setback + 0.15, d - 0.15, 0.14), p["podium_louver_dark"])
    for y_lv in np.arange(y_f + 0.35, y_f + colonnade_setback - 0.25, 0.34):
        sc.beam((-hw + 0.2, float(y_lv), z_1f - 0.15), (hw - 0.2, float(y_lv), z_1f - 0.15), 0.12, 0.05, p["posco_spandrel"])

    n_cols = max(6, int(round(w / 7.2)))
    for kc in range(n_cols + 1):
        px_c = -hw + 1.4 + (w - 2.8) * kc / n_cols
        sc.box((px_c, y_f + 1.55, 0.5 * z_1f), (0.68, 0.68, z_1f - 0.2), p["posco_spandrel"])

    disp_tones = (p["merch_teal"], p["sign_orange"], p["diagrid_white"])
    for idx_s, bx in enumerate((-hw * 0.58, -hw * 0.12, hw * 0.28)):
        storefront_display(sc.child((bx, y_f + colonnade_setback + 0.35, 0.24), 0.0), 4.6, idx_s + 1, p["mullion_dark"], p["interior_glow"], p["shelf_wood"], disp_tones, clear_depth=1.85)

    # 2. Deep Charcoal & Architectural Interior Slabs Inside the 2F-4F Crystalline Volume
    for z_sl in (z_1f + 0.10, z_1f + 4.70, z_jade - 0.10, z_top - 0.20):
        sc.box((0.0, 1.2, z_sl), (w - 1.6, d - 2.6, 0.24), p["hc_charcoal"])
    sc.box((-0.42 * hw, 2.2, 0.5 * (z_1f + z_jade)), (0.58 * w * 0.55, d - 5.2, z_jade - z_1f - 0.4), p["blind_tones"][1])
    sc.box((0.08 * hw, 4.6, 0.5 * (z_1f + z_top)), (0.82 * hw, d - 9.0, z_top - z_1f - 0.6), p["interior_dark"])

    # 3. 2F-4F Folded Dark-Charcoal & Sky-Silver Crystalline Glass Frontage (`-hw .. +hw` along `y = -hd`)
    #    - Left 36% (`x_l0 .. x_m0`): translucent seafoam-silver reflective glass mullions on 2F-3F + dark charcoal mirror 4F (`WJ_detail_02` left!)
    #    - Wide Center 40% (`x_m0 .. x_r0`): inward-folded dark-charcoal reflective crystalline glass atrium with 3D hexagonal/diamond steel web + cantilevered louver portal!
    #    - Right 24% (`x_r0 .. x_r1`): dark charcoal architectural media screen + 4F dark reflective glass clerestory (`WJ_02_axis` far-left!)
    x_l0 = -hw
    x_m0 = -0.28 * hw
    x_f1 = -0.06 * hw
    x_f2 = 0.22 * hw
    x_r0 = 0.52 * hw
    x_r1 = hw

    # Left Crystalline Wing (`x_l0 .. x_m0`): real reflective glass mullions (NO flat opaque green strips!)
    _quad_y(sc, x_l0, x_m0, y_f + 0.08, z_1f, z_jade, p["podium_silver_glass"], face_south=True)
    _quad_y(sc, x_l0, x_m0, y_f + 0.06, z_jade, z_top - 0.14, p["podium_charcoal_glass"], face_south=True)
    for z_tr in (z_1f + 0.06, z_1f + 4.70, z_jade, z_top - 0.14):
        sc.beam((x_l0, y_f + 0.02, z_tr), (x_m0, y_f + 0.02, z_tr), 0.09, 0.14, p["diagrid_mullion"])
    n_ml = max(8, int(round((x_m0 - x_l0) / 1.45)))
    for mi in range(n_ml + 1):
        mx_l = x_l0 + (x_m0 - x_l0) * (mi / n_ml)
        sc.box((mx_l, y_f + 0.03, 0.5 * (z_1f + z_jade)), (0.055, 0.12, z_jade - z_1f), p["diagrid_mullion"])
        if mi % 2 == 0:
            sc.box((mx_l, y_f + 0.02, 0.5 * (z_jade + z_top)), (0.065, 0.14, z_top - z_jade), p["mullion_dark"])

    # Wide Center Inward-Folded Dark-Charcoal Reflective Crystalline Atrium (`x_m0 -> x_f1 -> x_f2 -> x_r0`)
    atrium_fold = (
        (x_m0, y_f + 0.08),
        (x_f1, y_f + 1.95),
        (x_f2, y_f + 2.15),
        (x_r0, y_f + 0.12),
    )
    # Overhanging dark-charcoal cantilevered entrance canopy with recessed soffit louvers below the folded atrium (`C07-F` & `WJ_detail_02`!)
    can_cx = 0.5 * (x_m0 + x_r0)
    can_w = (x_r0 - x_m0) * 0.88
    sc.box((can_cx, y_f - 0.45, z_1f + 0.22), (can_w, 3.20, 0.34), p["podium_louver_dark"])
    sc.box((can_cx, y_f - 2.04, z_1f + 0.24), (can_w + 0.16, 0.16, 0.40), p["diagrid_mullion"])
    for y_cl in np.arange(y_f - 1.85, y_f + 1.0, 0.30):
        sc.beam((can_cx - 0.5 * can_w + 0.2, float(y_cl), z_1f + 0.04), (can_cx + 0.5 * can_w - 0.2, float(y_cl), z_1f + 0.04), 0.10, 0.045, p["posco_spandrel"])

    n_rows_hex = 4
    dz_hex = (z_top - 0.16 - z_1f) / n_rows_hex
    for sk in range(len(atrium_fold) - 1):
        xa, ya = atrium_fold[sk]
        xb, yb = atrium_fold[sk + 1]
        sc.quad((xa, ya, z_1f), (xb, yb, z_1f), (xb, yb, z_top - 0.14), (xa, ya, z_top - 0.14), p["podium_charcoal_glass"])
        seg_len = math.hypot(xb - xa, yb - ya)
        n_c = max(3, int(round(seg_len / 2.35)))
        # 3D hexagonal / trapezoidal structural mullion web visible across the folded dark reflective glass (`WJ_02_facade`, `C07-F`, `WJ_detail_02`!)
        for r_h in range(n_rows_hex):
            za0 = z_1f + r_h * dz_hex
            za1 = za0 + dz_hex
            zam = 0.5 * (za0 + za1)
            sc.beam((xa, ya - 0.04, za1), (xb, yb - 0.04, za1), 0.075, 0.10, p["diagrid_mullion"])
            for c_h in range(n_c):
                ta = c_h / n_c
                tb = (c_h + 1) / n_c
                tm = 0.5 * (ta + tb)
                t_q1 = ta + 0.22 * (tb - ta)
                t_q2 = ta + 0.78 * (tb - ta)
                def _pt(tf: float, zv: float) -> Tuple[float, float, float]:
                    return (xa + (xb - xa) * tf, ya + (yb - ya) * tf - 0.05, zv)
                sc.beam(_pt(t_q1, za0), _pt(ta, zam), 0.075, 0.09, p["diagrid_mullion"])
                sc.beam(_pt(ta, zam), _pt(t_q1, za1), 0.075, 0.09, p["diagrid_mullion"])
                sc.beam(_pt(t_q2, za0), _pt(tb, zam), 0.075, 0.09, p["diagrid_mullion"])
                sc.beam(_pt(tb, zam), _pt(t_q2, za1), 0.075, 0.09, p["diagrid_mullion"])
                sc.beam(_pt(t_q1, za0), _pt(t_q2, za0), 0.065, 0.08, p["diagrid_mullion"])

    # Right Matte-Charcoal Architectural Media Screen + 4F Reflective Clerestory (`WJ_02_axis` left!)
    rcx, rw = 0.5 * (x_r0 + x_r1), x_r1 - x_r0
    sc.box((rcx, y_f + 0.22, 0.5 * (z_1f + z_jade)), (rw, 0.32, z_jade - z_1f), p["hc_charcoal"])
    sc.box((rcx, y_f + 0.04, 0.5 * (z_1f + z_jade) + 0.08), (rw - 1.0, 0.10, z_jade - z_1f - 0.9), p["led_black"])
    _quad_y(sc, x_r0, x_r1, y_f + 0.08, z_jade, z_top - 0.14, p["podium_silver_glass"], face_south=True)
    n_mr = max(5, int(round(rw / 1.6)))
    for km_r in range(n_mr + 1):
        sc.box((x_r0 + rw * km_r / n_mr, y_f + 0.04, 0.5 * (z_jade + z_top)), (0.065, 0.12, z_top - z_jade), p["mullion_dark"])

    # NW Branch-Street Return Face (`x = -hw`, seen in `C07-R`!): 2F-3F Dark Charcoal Recessed Horizontal Louver Screen + 4F Reflective Glass!
    sc.box((-hw + 0.22, 0.0, 0.5 * (z_1f + z_jade)), (0.34, d - 0.5, z_jade - z_1f), p["podium_louver_dark"])
    for zl_nw in np.arange(z_1f + 0.35, z_jade - 0.20, 0.38):
        sc.beam((-hw - 0.02, -hd + 0.3, float(zl_nw)), (-hw - 0.02, hd - 0.3, float(zl_nw)), 0.08, 0.06, p["hc_trim"])
    _quad_x(sc, -hw + 0.04, -hd + 0.20, hd, z_jade, z_top - 0.14, p["podium_charcoal_glass"], face_east=False)
    for ym_l in np.arange(-hd + 0.2, hd, 1.80):
        sc.box((-hw - 0.03, float(ym_l), 0.5 * (z_1f + z_top)), (0.11, 0.065, z_top - z_1f), p["mullion_dark"])

    _quad_x(sc, hw, -hd + 0.20, hd, z_1f, z_top - 0.14, p["podium_charcoal_glass"], face_east=True)
    _quad_y(sc, -hw, hw, hd, z_1f, z_top - 0.14, p["podium_charcoal_glass"], face_south=False)
    sc.box((0.0, 0.0, z_top + 0.08), (w + 0.24, d + 0.24, 0.20), p["diagrid_mullion"])

    # 4. Authentic Continuous Dark Forest-Green Corrugated Steel Hoarding (`#1f4b33`) behind Concrete Sidewalk Pavers (`C07-F`, `WJ_02_facade`, `WJ_detail_02`!)
    yh = y_f - 9.4
    h_start = -hw + 3.2
    h_end = hw + 8.5
    h_span = h_end - h_start
    h_mid = 0.5 * (h_start + h_end)
    # Continuous dark forest-green corrugated steel sheet (`Z = 0.36 .. 2.62 m`) + 3D vertical corrugated ribs & steel posts
    sc.box((h_mid, yh, 1.49), (h_span, 0.08, 2.26), p["hoard_green"])
    sc.box((h_mid, yh - 0.04, 2.62), (h_span + 0.12, 0.13, 0.07), p["hoard_post"])
    sc.box((h_mid, yh - 0.04, 0.37), (h_span + 0.12, 0.13, 0.06), p["hoard_post"])
    for hx_p in np.arange(h_start, h_end + 0.05, 0.60):
        is_post = abs(((float(hx_p) - h_start) % 2.40)) < 0.05
        sc.box((float(hx_p), yh - (0.045 if is_post else 0.025), 1.49), (0.075 if is_post else 0.035, 0.09 if is_post else 0.04, 2.30 if is_post else 2.22), p["hoard_post" if is_post else "hoard_dark"])
    # Continuous black-and-yellow diagonal hazard chevron kickplate along bottom of hoarding (`Z = 0.15 .. 0.35 m`, `C07-F` & `WJ_detail_02`!)
    sc.box((h_mid, yh - 0.02, 0.25), (h_span, 0.11, 0.20), p["haz_black"])
    for hz_x in np.arange(h_start + 0.25, h_end - 0.20, 0.56):
        sc.beam((float(hz_x), yh - 0.082, 0.16), (float(hz_x) + 0.24, yh - 0.082, 0.34), 0.13, 0.015, p["haz_yellow"])
    # Short NW return hoarding wing + blue project regulatory notice board (`WJ_detail_02` bottom-center!)
    sc.box((h_start, 0.5 * (yh + y_f - 1.5), 1.42), (0.08, (y_f - 1.5) - yh, 2.36), p["hoard_dark"])
    sc.box((h_start - 0.65, yh - 0.65, 1.45), (0.08, 0.85, 1.15), p["mullion_silver"])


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
    """POSCO Center (`浦项中心` `w860279449`): Sleek Light Silver-Grey Rounded-Corner Horizontal-Spandrel
    Sky-Reflective Glass Office Towers (`154.8m` & `119.4m`) + Cantilevered Angled Glass Podium Canopy (`WJ_02_axis` left!).
    """
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.68, -0.73))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d

    # Concrete forecourt plaza & dark evergreen roadside hedge (`WJ_02_axis` left curb!)
    sc.box((0.0, 0.0, 0.08), (w + 6.0, d + 6.0, 0.16), p["plaza_lt"])
    sc.box((0.0, -hd * 0.50 - 3.6, 0.52), (w * 0.84, 1.25, 0.72), p["hedge_winter_dk"])

    # Sleek 2-Story Transparent Glass Lobby Setback + Cantilevered Angled Glass Entrance Canopy (`Z = 5.4 -> 7.4 m`, `WJ_02_axis` left!)
    pod_y0 = -hd * 0.34
    sc.box((0.0, pod_y0 + 10.0, 4.5), (w * 0.82, 18.0, 8.8), p["interior_office"])
    _quad_y(sc, -hw * 0.42, hw * 0.42, pod_y0, 0.20, 8.9, p["podium_silver_glass"], face_south=True)
    _quad_x(sc, -hw * 0.42, pod_y0, pod_y0 + 18.0, 0.20, 8.9, p["podium_silver_glass"], face_east=False)
    for col_xp in np.linspace(-hw * 0.38, hw * 0.38, 7):
        sc.cylinder((float(col_xp), pod_y0 + 0.6, 0.16), (float(col_xp), pod_y0 + 0.6, 8.9), 0.32, p["posco_silver"], segments=12)

    # Signature cantilevered upward-angled glass & silver-ribbed podium canopy jutting toward Hongtai East St!
    can_x0, can_x1 = -hw * 0.44, hw * 0.44
    can_yb, can_yf = pod_y0 + 0.4, pod_y0 - 6.2
    z_cb, z_cf = 5.45, 7.25
    sc.quad((can_x0, can_yf, z_cf), (can_x1, can_yf, z_cf), (can_x1, can_yb, z_cb), (can_x0, can_yb, z_cb), p["podium_silver_glass"])
    sc.quad((can_x0, can_yb, z_cb - 0.12), (can_x1, can_yb, z_cb - 0.12), (can_x1, can_yf, z_cf - 0.12), (can_x0, can_yf, z_cf - 0.12), p["podium_silver_glass"])
    sc.beam((can_x0, can_yf, z_cf), (can_x1, can_yf, z_cf), 0.22, 0.26, p["posco_silver"])
    for kx_r in np.linspace(can_x0, can_x1, 11):
        sc.beam((float(kx_r), can_yb, z_cb), (float(kx_r), can_yf, z_cf), 0.12, 0.18, p["diagrid_mullion"])
        if abs(float(kx_r)) < hw * 0.36 and int(round((float(kx_r) - can_x0) / 4.0)) % 2 == 0:
            sc.beam((float(kx_r), pod_y0 + 0.2, 1.8), (float(kx_r), can_yf + 1.4, z_cf - 0.35), 0.11, 0.11, p["diagrid_mullion"])

    # Twin Rounded-Corner Light Silver-Blue Horizontal-Spandrel Curtain-Wall Towers:
    #   - NW Taller Tower (`154.8 m`, background left of pair in `WJ_02_facade`)
    #   - SE Streetfront Tower (`119.4 m`, sleek silver-blue rounded glass tower in `WJ_02_axis` left foreground & `WJ_02_facade` right!)
    tw_w = min(39.5, w * 0.40)
    tw_d = min(36.0, d * 0.54)
    rc = 5.4
    n_arc = 8

    for t_idx, (tx, ty, th) in enumerate(((-w * 0.21, 0.08 * d, 154.8), (w * 0.20, 0.02 * d, 119.4))):
        x0, x1 = tx - 0.5 * tw_w, tx + 0.5 * tw_w
        y0, y1 = ty - 0.5 * tw_d, ty + 0.5 * tw_d

        # Build continuous smooth rounded perimeter ring (`4 * n_arc` vertices)
        ring_pts: List[Tuple[float, float]] = []
        corner_centers = (
            (x0 + rc, y0 + rc, math.pi, 1.5 * math.pi),
            (x1 - rc, y0 + rc, 1.5 * math.pi, 2.0 * math.pi),
            (x1 - rc, y1 - rc, 0.0, 0.5 * math.pi),
            (x0 + rc, y1 - rc, 0.5 * math.pi, math.pi),
        )
        for ccx, ccy, a0, a1 in corner_centers:
            for k in range(n_arc + 1):
                ang = a0 + (a1 - a0) * (k / n_arc)
                ring_pts.append((ccx + rc * math.cos(ang), ccy + rc * math.sin(ang)))
        nr_p = len(ring_pts)
        ring_nrms: List[Tuple[float, float]] = []
        for k in range(nr_p):
            pa = ring_pts[(k - 1) % nr_p]
            pb = ring_pts[(k + 1) % nr_p]
            dx_t, dy_t = pb[0] - pa[0], pb[1] - pa[1]
            tl = max(1e-6, math.hypot(dx_t, dy_t))
            ring_nrms.append((dy_t / tl, -dx_t / tl))

        core_ring = _inset_ring(ring_pts, ring_nrms, -1.25)
        spandrel_ring = _inset_ring(ring_pts, ring_nrms, +0.05)

        fl_h = 3.90
        z_start = 8.95
        n_fl = int((th - z_start) // fl_h)
        for fl in range(n_fl):
            z0 = z_start + fl * fl_h
            z1 = min(th - 0.45, z0 + fl_h - 0.46)
            # Bright silver-blue daytime blinds behind continuous rounded-corner sky-reflective glass!
            _band(sc, core_ring, core_ring, z0, z1, p["blind_tones"][(fl + 1) % 3], smooth=True)
            gmat = p["diagrid_glass"][(fl + t_idx) % 4]
            _band(sc, ring_pts, ring_pts, z0, z1, gmat, smooth=True)
            # Continuous light silver-grey horizontal spandrel ribbon wrapping smoothly around the rounded corners!
            _band(sc, spandrel_ring, spandrel_ring, z1, z1 + 0.46, p["posco_silver"], smooth=True)

        # Narrow inset dark horizontal mechanical vent louver slots near the edges (authentic POSCO detail in `WJ_02_axis` & `WJ_02_facade`!)
        for vx_slot in (x0 + rc + 1.8, x1 - rc - 1.8):
            for zs in np.arange(z_start + 1.6, th - 4.0, fl_h):
                sc.box((vx_slot, y0 - 0.04, float(zs)), (2.8, 0.10, 0.88), p["posco_vent"])
                sc.box((vx_slot, y1 + 0.04, float(zs)), (2.8, 0.10, 0.88), p["posco_vent"])
        for vy_slot in (y0 + rc + 1.8, y1 - rc - 1.8):
            for zs in np.arange(z_start + 1.6, th - 4.0, fl_h):
                sc.box((x0 - 0.04, vy_slot, float(zs)), (0.10, 2.6, 0.88), p["posco_vent"])
                sc.box((x1 + 0.04, vy_slot, float(zs)), (0.10, 2.6, 0.88), p["posco_vent"])

        # Fine brushed-silver vertical curtain-wall mullions
        for k in range(0, nr_p, 2):
            mx_p = ring_pts[k][0] + 0.03 * ring_nrms[k][0]
            my_p = ring_pts[k][1] + 0.03 * ring_nrms[k][1]
            sc.box((mx_p, my_p, 0.5 * (z_start + th)), (0.075, 0.075, th - z_start), p["diagrid_mullion"])

        # Sleek angled silver crown parapet + rooftop `POSCO 浦项中心` emblem
        crown_top = th + (3.2 if t_idx == 1 else 2.4)
        _band(sc, spandrel_ring, spandrel_ring, th - 0.45, crown_top, p["posco_silver"], smooth=True)
        _band(sc, ring_pts, ring_pts, th + 0.2, crown_top - 0.4, p["diagrid_glass"][1], smooth=True)
        sc.poly3d([(px, py, crown_top) for px, py in ring_pts], p["posco_silver"])
        sc.text_3d("POSCO 浦项中心" if t_idx == 0 else "POSCO", (tx, y0 - 0.16, crown_top - 1.6), 1.85, p["hc_charcoal"], local_yaw=0.0, max_width=16.5, bold=True, depth=0.12)


def _build_poly_central_park_tower(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """Poly Central Park (`保利中央公园` `w827550903/904`, `w1015201791`, `syn_wh_s3/s4` at end of Hongtai East St in `WJ_02_axis`!):
    Warm Cream/Beige Stone Vertical Piers + Deep Dark Window/Spandrel Bays + White Geometric Lattice Flank + Stepped Articulated Crown.
    """
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(-0.68, -0.73))
    sc = scope.child((cx, cy, 0.0), yaw)
    # Ensure `w` is the broad slab face (`~48-66 m`) and `d` is the narrow gable flank (`~18-22 m`)
    if w < d:
        sc = sc.child((0.0, 0.0, 0.0), 0.5 * math.pi)
        w, d = d, w
    hw, hd = 0.5 * w, 0.5 * d
    z_plinth = 4.2

    # Warm stone podium base + deep dark recessed core body (`poly_dark_bay`)
    sc.box((0.0, 0.0, 0.5 * z_plinth), (w + 0.5, d + 0.5, z_plinth), p["poly_cream_dk"])
    sc.box((0.0, 0.0, 0.5 * (z_plinth + height_m)), (w - 0.4, d - 0.4, height_m - z_plinth), p["poly_dark_bay"])

    # Dark reflective multi-story window bays & subtle horizontal spandrels recessed between the warm cream piers
    fl_h = 3.05
    n_fl = max(6, int((height_m - z_plinth - 1.2) // fl_h))
    for fl in range(n_fl):
        zf0 = z_plinth + 0.30 + fl * fl_h
        zf1 = zf0 + fl_h - 0.72
        gm = p["dark_glass"][fl % 4]
        _quad_y(sc, -hw + 1.0, hw - 1.0, -hd + 0.14, zf0, zf1, gm, face_south=True)
        _quad_y(sc, -hw + 1.0, hw - 1.0, hd - 0.14, zf0, zf1, gm, face_south=False)
        _quad_x(sc, -hw + 0.14, -hd + 1.0, hd - 1.0, zf0, zf1, gm, face_east=False)
        _quad_x(sc, hw - 0.14, -hd + 1.0, hd - 1.0, zf0, zf1, gm, face_east=True)
        if fl % 4 == 3:
            sc.box((0.0, 0.0, zf1 + 0.34), (w + 0.16, d + 0.16, 0.24), p["poly_cream_dk"])

    # Bold Warm Cream/Beige Stone Vertical Piers (`#e5d8c3`, proud by `0.38 m` -> dramatic sun/shadow vertical rhythm in `WJ_02_axis`!)
    n_bays_w = max(5, int(round(w / 6.4)))
    for kb in range(n_bays_w + 1):
        px = -hw + w * (kb / n_bays_w)
        pw = 1.55 if kb in (0, n_bays_w) or kb % 2 == 0 else 0.92
        sc.box((px, -hd - 0.08, 0.5 * (z_plinth + height_m)), (pw, 0.62, height_m - z_plinth + 0.4), p["poly_cream_stone"])
        sc.box((px, hd + 0.08, 0.5 * (z_plinth + height_m)), (pw, 0.62, height_m - z_plinth + 0.4), p["poly_cream_stone"])
    for ky in (-hd, 0.0, hd):
        pw_y = 1.55 if abs(ky) > 1.0 else 1.15
        sc.box((-hw - 0.08, ky, 0.5 * (z_plinth + height_m)), (0.62, pw_y, height_m - z_plinth + 0.4), p["poly_cream_stone"])
        sc.box((hw + 0.08, ky, 0.5 * (z_plinth + height_m)), (0.62, pw_y, height_m - z_plinth + 0.4), p["poly_cream_stone"])

    # Signature White Geometric Diamond-Diagrid Lattice Accent Frame on West Gable Flank (`-X`, directly visible in `WJ_02_axis` center!)
    n_diag = 7
    dz_d = (height_m - z_plinth) / n_diag
    for kd in range(n_diag):
        zd0 = z_plinth + kd * dz_d
        zd1 = zd0 + dz_d
        sc.beam((-hw - 0.28, -hd + 0.8, zd0), (-hw - 0.28, hd - 0.8, zd1), 0.34, 0.26, p["poly_cream_stone"])
        sc.beam((-hw - 0.28, hd - 0.8, zd0), (-hw - 0.28, -hd + 0.8, zd1), 0.34, 0.26, p["poly_cream_stone"])

    # Stepped Articulated Cream-Stone Portal Crowns (`WJ_02_axis` skyline!)
    sc.box((0.0, 0.0, height_m + 0.35), (w + 0.75, d + 0.75, 0.70), p["poly_cream_stone"])
    # Outer stepped shoulder parapets (`+3.4 m`)
    for sx_c in (-1.0, 1.0):
        cx_s = sx_c * 0.34 * w
        sw_s = 0.24 * w
        sc.box((cx_s, 0.0, height_m + 1.9), (sw_s, d * 0.88, 3.2), p["poly_dark_bay"])
        for px_o in (cx_s - 0.5 * sw_s, cx_s, cx_s + 0.5 * sw_s):
            sc.box((px_o, -hd * 0.44, height_m + 2.0), (1.15, 0.65, 3.4), p["poly_cream_stone"])
            sc.box((px_o, hd * 0.44, height_m + 2.0), (1.15, 0.65, 3.4), p["poly_cream_stone"])
        sc.box((cx_s, 0.0, height_m + 3.65), (sw_s + 0.6, d * 0.92, 0.52), p["poly_cream_stone"])
    # Taller central articulated open stone portal crown (`+5.8 m`)
    cw_c = 0.30 * w
    sc.box((0.0, 0.0, height_m + 2.8), (cw_c * 0.72, d * 0.68, 5.2), p["poly_dark_bay"])
    for px_c in (-0.5 * cw_c, -0.16 * cw_c, 0.16 * cw_c, 0.5 * cw_c):
        sc.box((px_c, -hd * 0.44, height_m + 3.0), (1.25, 0.70, 5.6), p["poly_cream_stone"])
        sc.box((px_c, hd * 0.44, height_m + 3.0), (1.25, 0.70, 5.6), p["poly_cream_stone"])
    sc.box((0.0, 0.0, height_m + 5.75), (cw_c + 1.1, d * 0.94, 0.65), p["poly_cream_stone"])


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

def _stamp_blender_rabbit_mascot(sc: Any, p: Dict[str, Any], pos: Tuple[float, float, float], yaw: float = 0.0, scale: float = 1.18) -> None:
    """Stamp Blender 4.2 subdivision-sculpted Year-of-the-Rabbit mascot (`rabbit_mascot.npz`) atop an ornate
    festive red-and-gold palace-lantern pedestal with hot-air lantern globes, companion mini rabbit & barrier (`C08-D`!).
    """
    npz_path = Path(__file__).resolve().parents[3] / "outputs" / "wangjing_polish" / "procedural_assets" / "rabbit_mascot.npz"
    fsc = sc.child(pos, yaw)
    # Ornate festive red-and-gold palace-lantern pedestal drum (`Z = 0.0 .. 1.08 m`)
    fsc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.16), 2.15, p["hc_gold_csc"], segments=20)
    fsc.cylinder((0.0, 0.0, 0.16), (0.0, 0.0, 1.02), 1.88, p["sign_red"], segments=20)
    for zr_g in (0.22, 0.58, 0.98):
        fsc.cylinder((0.0, 0.0, zr_g), (0.0, 0.0, zr_g + 0.08), 1.95, p["hc_gold_csc"], segments=20)
    for ka_p in range(12):
        ang_p = 2.0 * math.pi * ka_p / 12.0
        fsc.box((1.91 * math.cos(ang_p), 1.91 * math.sin(ang_p), 0.58), (0.09, 0.14, 0.78), p["hc_gold_csc"], local_yaw=ang_p)
    # Companion mini white rabbit & blessing gold medallion at front (+X) of pedestal (`C08-D` bottom-right!)
    fsc.cylinder((1.85, -0.85, 0.16), (1.85, -0.85, 0.92), 0.34, p["rabbit_white"], segments=14, r2=0.26)
    fsc.cylinder((1.85, -0.72, 0.90), (1.85, -0.72, 1.32), 0.09, p["rabbit_white"], segments=10, r2=0.05)
    fsc.cylinder((1.85, -0.98, 0.90), (1.85, -0.98, 1.32), 0.09, p["rabbit_white"], segments=10, r2=0.05)
    fsc.cylinder((1.92, 0.0, 0.62), (1.98, 0.0, 0.62), 0.42, p["hc_gold_csc"], segments=16)
    # Festive red-and-gold hot-air lantern globes flanking upper ears (`C08-D` right!)
    for sy_b, zb_g in ((-1.85, 4.35), (1.85, 4.15)):
        fsc.cylinder((0.0, sy_b, 0.16), (0.0, sy_b, zb_g - 0.55), 0.035, p["hc_gold_csc"], segments=8)
        fsc.cylinder((0.0, sy_b, zb_g - 0.52), (0.0, sy_b, zb_g + 0.52), 0.56, p["sign_red"], segments=16, r2=0.28)
        fsc.cylinder((0.0, sy_b, zb_g - 0.06), (0.0, sy_b, zb_g + 0.06), 0.60, p["hc_gold_csc"], segments=16)
    # Low brushed-silver protective crowd-control barrier around mascot installation (`C08-D`!)
    r_bar = 2.45
    for kb_r in range(10):
        a0_b = 2.0 * math.pi * kb_r / 10.0
        a1_b = 2.0 * math.pi * (kb_r + 1) / 10.0
        x0_b, y0_b = r_bar * math.cos(a0_b), r_bar * math.sin(a0_b)
        x1_b, y1_b = r_bar * math.cos(a1_b), r_bar * math.sin(a1_b)
        fsc.cylinder((x0_b, y0_b, 0.0), (x0_b, y0_b, 0.88), 0.032, p["mullion_silver"], segments=8)
        fsc.beam((x0_b, y0_b, 0.84), (x1_b, y1_b, 0.84), 0.035, 0.035, p["mullion_silver"])
        fsc.beam((x0_b, y0_b, 0.24), (x1_b, y1_b, 0.24), 0.030, 0.030, p["mullion_silver"])

    rsc = fsc.child((0.0, 0.0, 0.72), 0.0)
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
    """Wangjing Huacai Commercial Center (万象汇) + Wide 18-Bay Holiday Inn Express Square-Grid Hotel +
    Protruding 14-Segment Curved SE & NW Commercial Drums + Warm Illuminated Retail Podium +
    Multi-Tier Tenant Signage + 7-Step `Z=1.05m` Terrace + Festive Year-of-the-Rabbit Mascot.
    """
    b0, b1, b2, b3 = _largest_poly(poly).bounds  # E in [471.9..621.9], N in [10947.1..11022.6]
    origin_e = b0
    origin_n = 10968.0
    sc = scope.child((origin_e, origin_n, 0.0), -0.5 * math.pi)
    x_north = -(b3 - origin_n)   # ~ -54.6 m (North edge near Wangjing North Rd)
    x_south = max(27.2, origin_n - b1 + 5.8)  # Protruding SE curved commercial drum (`+27.2 m`, cleanly right of `tx1=+15.6`!)
    mall_depth = b2 - b0         # ~ 150.0 m East depth
    bz = 1.05                    # 7-step elevated forecourt terrace datum (`C08-D`)
    z_pod_top = 17.4

    # A. 7-Step Light-Grey Granite Elevated Forecourt Terrace (`y in [-38.0 .. 0.0]`, i.e., `E = 434..472`)
    sc.box((0.5 * (x_north + x_south), -18.5, 0.5 * bz), (x_south - x_north + 4.0, 37.0, bz), p["plaza_lt"])
    for si in range(7):
        sy0 = -39.24 + si * 0.32
        sz1 = 0.15 + (si + 1) * ((bz - 0.15) / 7.0)
        sc.box((-8.0, 0.5 * (sy0 - 37.0), 0.5 * sz1), (52.0, -37.0 - sy0, sz1), p["step_lt" if si % 2 == 0 else "step_dk"])
    sc.box((-27.5, -38.0, 0.78), (11.0, 2.2, 1.32), p["ad_black"])
    sc.text_3d("智选假日酒店", (-27.5, -39.15, 0.85), 0.48, p["hc_gold_csc"], local_yaw=0.0, max_width=8.5, bold=True, depth=0.05)

    # Festive Year-of-the-Rabbit Mascot (`(11.4, -11.6, bz)`, facing `-Y` West -> `yaw = -pi/2`)
    _stamp_blender_rabbit_mascot(sc, p, (11.4, -11.6, bz), yaw=-0.5 * math.pi)

    # B. 4-Story Commercial Mall Podium (`Z = 1.05..17.4 m`) + Protruding 14-Segment Curved SE & NW Cylindrical Drums!
    mall_cx = 0.5 * (x_north + x_south)
    sc.box((mall_cx, 0.5 * mall_depth + 6.0, 0.5 * z_pod_top), (x_south - x_north - 14.0, mall_depth - 12.0, z_pod_top - 0.2), p["hc_charcoal"])

    # 1) Refined Protruding SE Cylindrical Curved Dark-Bronze Commercial Drum (`x in [+11.5 .. +27.2]`, `WJ_03_facade` & `C08-D` right!)
    sd_cx, sd_cy, sd_rx, sd_ry = 14.8, 7.2, 12.4, 10.2
    n_seg_d = 14
    s_arc = [
        (
            sd_cx + sd_rx * math.cos(-0.54 * math.pi + 0.70 * math.pi * k / n_seg_d),
            sd_cy + sd_ry * math.sin(-0.54 * math.pi + 0.70 * math.pi * k / n_seg_d),
        )
        for k in range(n_seg_d + 1)
    ]
    for k in range(n_seg_d):
        ax, ay = s_arc[k]
        bx, by = s_arc[k + 1]
        sc.quad((ax, ay, 0.15), (bx, by, 0.15), (bx, by, z_pod_top), (ax, ay, z_pod_top), p["hc_bronze_rib"])
        if 1 <= k <= n_seg_d - 2:
            # Warm illuminated interior glow + dark reflective glass on curved drum windows!
            for wz0, wz1 in ((6.1, 8.5), (9.5, 11.9), (12.9, 15.3)):
                if (k + int(wz0)) % 3 == 0:
                    sc.quad((ax, ay + 0.12, wz0 + 0.1), (bx, by + 0.12, wz0 + 0.1), (bx, by + 0.12, wz1 - 0.1), (ax, ay + 0.12, wz1 - 0.1), p["kt_amber_glow"])
                sc.quad((ax, ay - 0.04, wz0), (bx, by - 0.04, wz0), (bx, by - 0.04, wz1), (ax, ay - 0.04, wz1), p["podium_charcoal_glass"])
        for zr_l in np.arange(5.5, z_pod_top - 0.2, 0.48):
            sc.beam((ax, ay - 0.06, float(zr_l)), (bx, by - 0.06, float(zr_l)), 0.14, 0.085, p["hc_bronze_lt"])
    sc.poly3d([(sd_cx, sd_cy, z_pod_top)] + [(px, py, z_pod_top) for px, py in s_arc], p["hc_charcoal"])

    # Stacked Illuminated 3D Tenant Signage on Curved SE Cylindrical Drum (`C08-D` & `WJ_03_facade`!)
    for seg_i, z_sgn, txt_s, mat_k, h_ch in (
        (2, 14.35, "东来顺", "sign_white", 0.78),
        (2, 12.05, "T-ONE", "hc_gold_csc", 0.86),
        (2, 11.22, "PARTY KTV", "sign_white", 0.26),
        (2, 9.65, "江边城外", "sign_white", 0.72),
        (2, 7.65, "海底捞火锅", "sign_red", 0.64),
        (6, 12.20, "汉拿山", "ad_amber", 0.68),
        (6, 9.55, "华彩影城", "hc_gold_csc", 0.66),
    ):
        px_a, py_a = s_arc[seg_i]
        px_b, py_b = s_arc[min(n_seg_d, seg_i + 3)]
        mx_s, my_s = 0.5 * (px_a + px_b), 0.5 * (py_a + py_b)
        dx_s, dy_s = px_b - px_a, py_b - py_a
        syaw = math.atan2(dy_s, dx_s)
        nx_s, ny_s = dy_s / max(1e-5, math.hypot(dx_s, dy_s)), -dx_s / max(1e-5, math.hypot(dx_s, dy_s))
        sc.text_3d(txt_s, (mx_s + 0.18 * nx_s, my_s + 0.18 * ny_s, z_sgn), h_ch, p[mat_k], local_yaw=syaw, max_width=5.4, bold=True, depth=0.09)

    # 2) Refined Protruding NW Cylindrical Curved Commercial Drum (`x in [-54.6 .. -35.0]`, `C08-F` left foreground!)
    nd_cx, nd_cy, nd_rx, nd_ry = x_north + 10.5, 8.2, 10.5, 9.4
    n_seg_nw = 12
    n_arc = [
        (
            nd_cx + nd_rx * math.cos(-1.12 * math.pi + 0.64 * math.pi * k / n_seg_nw),
            nd_cy + nd_ry * math.sin(-1.12 * math.pi + 0.64 * math.pi * k / n_seg_nw),
        )
        for k in range(n_seg_nw + 1)
    ]
    for k in range(n_seg_nw):
        ax, ay = n_arc[k]
        bx, by = n_arc[k + 1]
        sc.quad((ax, ay, 0.15), (bx, by, 0.15), (bx, by, z_pod_top), (ax, ay, z_pod_top), p["hc_charcoal"])
        if 2 <= k <= n_seg_nw - 2:
            for wz0, wz1 in ((6.1, 8.5), (9.5, 11.9), (12.9, 15.3)):
                if (k + int(wz0)) % 2 == 0:
                    sc.quad((ax, ay + 0.12, wz0 + 0.1), (bx, by + 0.12, wz0 + 0.1), (bx, by + 0.12, wz1 - 0.1), (ax, ay + 0.12, wz1 - 0.1), p["kt_amber_glow"])
                sc.quad((ax, ay - 0.04, wz0), (bx, by - 0.04, wz0), (bx, by - 0.04, wz1), (ax, ay - 0.04, wz1), p["podium_charcoal_glass"])
        for zr_l in np.arange(5.6, z_pod_top - 0.2, 0.56):
            sc.beam((ax, ay - 0.05, float(zr_l)), (bx, by - 0.05, float(zr_l)), 0.12, 0.08, p["hc_trim"])
    sc.poly3d([(nd_cx, nd_cy, z_pod_top)] + [(px, py, z_pod_top) for px, py in n_arc], p["hc_charcoal"])
    for seg_i, z_sgn, txt_s, mat_k, h_ch in (
        (5, 13.6, "华彩影城", "hc_gold_csc", 0.68),
        (5, 11.0, "华夏良子", "hc_gold_csc", 0.66),
        (5, 8.6, "将太无二", "sign_white", 0.62),
        (5, 6.4, "汉拿山", "sign_red", 0.62),
    ):
        px_a, py_a = n_arc[seg_i]
        px_b, py_b = n_arc[min(n_seg_nw, seg_i + 3)]
        mx_s, my_s = 0.5 * (px_a + px_b), 0.5 * (py_a + py_b)
        dx_s, dy_s = px_b - px_a, py_b - py_a
        syaw = math.atan2(dy_s, dx_s)
        nx_s, ny_s = dy_s / max(1e-5, math.hypot(dx_s, dy_s)), -dx_s / max(1e-5, math.hypot(dx_s, dy_s))
        sc.text_3d(txt_s, (mx_s + 0.18 * nx_s, my_s + 0.18 * ny_s, z_sgn), h_ch, p[mat_k], local_yaw=syaw, max_width=4.8, bold=True, depth=0.08)

    # West Mall Frontage (`x in [-36.0 .. +11.5], y = 0.0`): 1F recessed dark columns + `storefront.display` + C08-D black canopy
    sc.box((-12.2, 3.6, 3.0), (48.0, 0.3, 4.0), p["interior_dark"])
    _quad_y(sc, -35.8, 11.5, 0.15, bz, 4.95, p["glass_shop_clear"], face_south=True)
    for col_x in (-35.0, -28.8, -22.6, -16.4, -10.2, -4.0, 2.2, 8.4):
        sc.box((col_x, -1.10, 0.5 * (bz + 5.05)), (0.76, 0.76, 5.05 - bz), p["hc_charcoal"])
    disp_tones = (p["ad_crimson"], p["hc_gold_csc"], p["sign_green"], p["sign_white"])
    for idx_b, bx_c in enumerate((-31.9, -25.7, -19.5, -13.3, -7.1, -0.9, 5.3)):
        storefront_display(sc.child((bx_c, 0.45, bz), 0.0), 4.2, idx_b + 1, p["mullion_dark"], p["kt_amber_glow"], p["shelf_wood"], disp_tones, clear_depth=2.4)

    # Projecting C08-D dark-metal-edged cantilever canopy (`x in [-35.5 .. +5.0], y in [-3.35 .. 0.1], Z = 4.95..5.95 m`)
    sc.box((-15.2, -1.65, 5.45), (41.0, 3.35, 0.96), p["ad_black"])
    sc.box((-15.2, -3.32, 5.92), (41.2, 0.22, 0.14), p["hc_trim"])
    canopy_tenants = (
        (-31.8, 6.2, "H 智选假日酒店", "sign_green"),
        (-24.8, 5.6, "SUBWAY 赛百味", "hc_gold_csc"),
        (-18.4, 5.4, "2F 烧肉牧场", "hc_gold_csc"),
        (-12.0, 5.2, "华夏良子", "sign_white"),
        (-5.8, 5.0, "汉拿山", "ad_amber"),
        (0.4, 5.2, "将太无二", "sign_white"),
    )
    for sx, sw, stxt, sfg in canopy_tenants:
        sc.text_3d(stxt, (sx, -3.38, 5.45), 0.44, p[sfg], local_yaw=0.0, max_width=sw - 0.25, bold=True, depth=0.05)
    # Burger King recessed 1F-2F marquee box (`C08-D` center-right!)
    sc.box((8.0, -1.28, 4.68), (7.6, 2.58, 0.86), p["ad_black"])
    sc.box((4.85, -2.59, 4.68), (0.62, 0.05, 0.62), p["ad_amber"])
    sc.text_3d("BURGER KING 汉堡王", (8.35, -2.60, 4.68), 0.42, p["sign_white"], local_yaw=0.0, max_width=6.3, bold=True, depth=0.05)
    sc.text_3d("正宗泰拳 · 华彩影城", (8.20, -0.32, 5.68), 0.40, p["sign_white"], local_yaw=0.0, max_width=6.8, bold=True, depth=0.05)

    # 2F-4F CSC Mall Curtain Wall (`x in [-35.8 .. +10.2]`):
    # Warm Interior Illuminated Retail Windows behind Dark Mullions + 9 Structural Bays x 4 Narrow Vertical Panes!
    sc.box((-12.8, 2.45, 10.45), (46.0, 0.35, 8.9), p["terracotta_warm"])
    for z_fl_i, z_glow in enumerate((6.15, 8.65, 11.80, 14.80)):
        sc.box((-12.8, 1.30, z_glow), (45.6, 2.2, 0.22), p["interior_slab"])
        if z_fl_i < 3:
            # Warm illuminated retail shop ceiling coves & glowing shop backdrops (`C08-D` & `WJ_03_facade`!)
            for bi_g in range(9):
                b_xc = -35.8 + (bi_g + 0.5) * (46.0 / 9.0)
                if (bi_g + z_fl_i) % 3 != 1:
                    sc.box((b_xc, 0.95, z_glow + 2.15), (4.3, 1.1, 0.14), p["kt_amber_glow"])
                    _quad_y(sc, b_xc - 2.0, b_xc + 2.0, 1.85, z_glow + 0.25, z_glow + 2.25, p["kt_amber_glow" if (bi_g + z_fl_i) % 2 == 0 else "terracotta_warm"], face_south=True)
                else:
                    _quad_y(sc, b_xc - 2.0, b_xc + 2.0, 1.85, z_glow + 0.25, z_glow + 2.25, p["blind_tones"][bi_g % 4], face_south=True)

    # Clear dark-tinted reflective glass curtain (`kind="glass"`) so warm illuminated interiors shine through while reflecting sky!
    _quad_y(sc, -35.8, 10.2, 0.12, 6.0, 14.9, p["podium_charcoal_glass"], face_south=True)
    bay_xs = np.linspace(-35.8, 10.2, 10)
    for bi_m in range(9):
        xa_b, xb_b = float(bay_xs[bi_m]), float(bay_xs[bi_m + 1])
        sc.box((xa_b, -0.02, 10.45), (0.28, 0.34, 9.1), p["hc_charcoal"])
        for sub_k in (1, 2, 3):
            sx_m = xa_b + (xb_b - xa_b) * (sub_k / 4.0)
            sc.box((sx_m, 0.04, 10.45), (0.075, 0.18, 8.9), p["mullion_dark"])
    sc.box((10.2, -0.02, 10.45), (0.28, 0.34, 9.1), p["hc_charcoal"])

    # Horizontal dark-bronze louver spandrel bands between 2F, 3F & 4F (`C08-D` & `WJ_03_facade`!)
    for sz in (8.55, 11.75, 14.85):
        sc.box((-12.8, -0.05, sz), (46.4, 0.42, 0.56), p["hc_charcoal"])
        for dl in (-0.16, 0.0, 0.16):
            sc.beam((-35.8, -0.27, sz + dl), (10.2, -0.27, sz + dl), 0.06, 0.04, p["hc_bronze_lt"])

    # Large Golden-Yellow 3D `CSC` + Red 3D `望京华彩商业中心` on upper podium fascia (`Z = 15.95 m`)
    sc.box((-12.8, -0.08, 16.05), (46.6, 0.45, 2.35), p["hc_charcoal"])
    sc.text_3d("CSC", (-24.5, -0.36, 15.95), 1.78, p["hc_gold_csc"], local_yaw=0.0, max_width=8.6, bold=True, depth=0.14)
    sc.text_3d("望京华彩商业中心", (-8.5, -0.34, 15.95), 1.42, p["sign_red"], local_yaw=0.0, max_width=19.8, bold=True, depth=0.12)

    # North face along Wangjing North Rd (`x = x_north`, visible in `Est_C08_GB_R`!)
    _quad_x(sc, x_north - 0.05, 8.5, mall_depth - 8.0, 1.2, 15.4, p["hc_hotel_glass"], face_east=False)
    sc.text_3d("北京望京万象汇  MixC", (x_north - 0.22, 42.0, 14.0), 1.45, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=32.0, bold=True, depth=0.10)

    # C. Holiday Inn Express Wide 18-Bay Dark-Charcoal Square-Grid Guestroom Hotel Tower
    #    Widened to `tx0 = -36.0 .. tx1 = +15.6` (`51.6 m` wide, spanning most of the CSC podium width to match `WJ_03_facade` & `C08-F/R`!)
    tx0, tx1 = -36.0, 15.6
    ty0, ty1 = 1.2, 22.8
    tcx, tcy = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
    tw, td = tx1 - tx0, ty1 - ty0
    z_t0, z_t1 = z_pod_top, height_m  # 61.5 m true height!
    frame_w = 3.20
    crown_h = 3.30

    # Deep dark metallic charcoal portal frame surrounding West (`-Y`), East (`+Y`), North (`-X`), and South (`+X`)
    sc.box((tx0 + 0.5 * frame_w, tcy, 0.5 * (z_t0 + z_t1)), (frame_w, td, z_t1 - z_t0), p["hc_charcoal"])
    sc.box((tx1 - 0.5 * frame_w, tcy, 0.5 * (z_t0 + z_t1)), (frame_w, td, z_t1 - z_t0), p["hc_charcoal"])
    sc.box((tcx, tcy, z_t1 - 0.5 * crown_h), (tw, td + 0.24, crown_h), p["hc_charcoal"])
    sc.box((tcx, tcy, z_t1 + 0.14), (tw + 0.36, td + 0.40, 0.28), p["hc_trim"])
    sc.box((tcx, tcy, 0.5 * (z_t0 + z_t1 - crown_h)), (tw - 2.4, td - 2.2, z_t1 - crown_h - z_t0), p["interior_dark"])

    # 18-Bay Square-Grid Guestroom Facade (`18` square bays x `12` stories, `bay_w = 2.51 m`):
    # Recessed dark horizontal spandrel shadow bands (`ty0 + 0.30`) set back behind proud vertical piers (`ty0 + 0.10`)!
    n_cols_h = 18
    col_edges = np.linspace(tx0 + frame_w, tx1 - frame_w, n_cols_h + 1)
    fl_h = 3.38
    n_hfl = int((z_t1 - crown_h - z_t0) // fl_h)
    rng_h = Random(20230104)

    for fl in range(n_hfl):
        zf0 = z_t0 + 0.20 + fl * fl_h
        zf1 = zf0 + fl_h - 0.64
        is_crown_frieze = fl >= n_hfl - 2
        g_use = p["hc_crown_frieze"] if is_crown_frieze else p["hc_hotel_glass"]

        for ci_h in range(n_cols_h):
            cxa, cxb = float(col_edges[ci_h]) + 0.11, float(col_edges[ci_h + 1]) - 0.11
            if is_crown_frieze:
                b_mat = p["blind_tones"][2 if (ci_h + fl) % 2 == 0 else 1]
            else:
                pick = rng_h.randrange(8)
                b_mat = p["kt_amber_glow"] if pick == 7 else (p["interior_dark"] if pick >= 5 else p["blind_tones"][pick % 5])
            _quad_y(sc, cxa, cxb, ty0 + 0.64, zf0, zf1, b_mat, face_south=True)
            _quad_y(sc, cxa, cxb, ty1 - 0.64, zf0, zf1, b_mat, face_south=False)

        _quad_y(sc, tx0 + frame_w, tx1 - frame_w, ty0 + 0.40, zf0, zf1, g_use, face_south=True)
        _quad_y(sc, tx0 + frame_w, tx1 - frame_w, ty1 - 0.40, zf0, zf1, g_use, face_south=False)
        _quad_x(sc, tx1 - 0.34, ty0 + 2.0, ty1 - 2.0, zf0, zf1, g_use, face_east=True)
        _quad_x(sc, tx0 + 0.34, ty0 + 2.0, ty1 - 2.0, zf0, zf1, g_use, face_east=False)

        # Recessed dark horizontal spandrel shadow band (`ty0 + 0.30`) + subtle horizontal sill shadow line!
        sc.box((tcx, ty0 + 0.30, zf1 + 0.32), (tw - 2.0 * frame_w + 0.2, 0.26, 0.64), p["ad_black"])
        sc.box((tcx, ty0 + 0.22, zf1 + 0.04), (tw - 2.0 * frame_w + 0.2, 0.14, 0.10), p["hc_trim"])
        sc.box((tcx, ty1 - 0.30, zf1 + 0.32), (tw - 2.0 * frame_w + 0.2, 0.26, 0.64), p["ad_black"])
        sc.box((tx1 - 0.28, tcy, zf1 + 0.32), (0.26, td - 3.8, 0.64), p["ad_black"])
        sc.box((tx0 + 0.28, tcy, zf1 + 0.32), (0.26, td - 3.8, 0.64), p["ad_black"])

    # Proud dark-charcoal primary bay piers + slim central window sub-mullion in every square bay (`WJ_03_facade` & `C08-R`!)
    z_grid_mid = 0.5 * (z_t0 + z_t1 - crown_h)
    z_grid_h = z_t1 - crown_h - z_t0
    for ci_m, mx_i in enumerate(col_edges):
        sc.box((float(mx_i), ty0 + 0.10, z_grid_mid), (0.26, 0.42, z_grid_h), p["hc_pilaster"])
        sc.box((float(mx_i), ty1 - 0.10, z_grid_mid), (0.26, 0.42, z_grid_h), p["hc_pilaster"])
        if ci_m < n_cols_h:
            mid_mx = 0.5 * (float(col_edges[ci_m]) + float(col_edges[ci_m + 1]))
            sc.box((mid_mx, ty0 + 0.28, z_grid_mid), (0.08, 0.20, z_grid_h), p["mullion_dark"])
    for my_i in np.linspace(ty0 + 2.2, ty1 - 2.2, 7):
        sc.box((tx1 - 0.10, float(my_i), z_grid_mid), (0.42, 0.30, z_grid_h), p["hc_pilaster"])
        sc.box((tx0 + 0.10, float(my_i), z_grid_mid), (0.42, 0.30, z_grid_h), p["hc_pilaster"])

    # Wider Holiday Inn Express green square 'H' logo badge + bright pale-cyan/white 3D crown fascia sign (`WJ_03_facade` & `C08-F`!)
    z_logo = z_t1 - 0.5 * crown_h
    sc.box((tx0 + 2.85, ty0 - 0.12, z_logo), (2.85, 0.22, 2.55), p["sign_green"])
    sc.text_3d("H", (tx0 + 2.85, ty0 - 0.26, z_logo), 1.88, p["sign_white"], local_yaw=0.0, max_width=2.2, bold=True, depth=0.09)
    sc.text_3d("Holiday Inn Express", (tx0 + 16.8, ty0 - 0.20, z_logo), 1.68, p["hc_ice_cyan"], local_yaw=0.0, max_width=23.4, bold=True, depth=0.11)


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
    """Wangjing Xiyuan Zone 4 high-rise residential tower (`80-83m`) with 3D Bay-Window Projections,
    Balcony Grilles, Corner Bay Stacks & Twin-Arch Flying-Buttress / Stepped Rooftop Crowns (`WJ_04_facade`, `C05-F`).
    """
    cx, cy, w, d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(0.64, 0.77))  # Facing NE toward Wangjing St
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * w, 0.5 * d
    wall_m = p["xy_beige"] if hero_kind == "xiyuan4_beige" else p["xy_white"]
    trim_m = p["warm_stone_dk"] if hero_kind == "xiyuan4_beige" else p["xy_ivory"]

    # Cruciform / notched residential plan massing + 3D projecting corner bay-window stacks (`WJ_04_facade` right tower!)
    sc.box((0.0, 0.0, 0.5 * height_m), (w * 0.80, d, height_m), wall_m)
    sc.box((0.0, 0.0, 0.5 * height_m), (w, d * 0.70, height_m), wall_m)
    sc.box((0.0, 0.0, 0.35), (w * 0.82 + 0.3, d + 0.3, 0.70), p["plinth_granite"])
    sc.box((0.0, 0.0, height_m + 0.25), (w * 0.82 + 0.4, d + 0.4, 0.50), trim_m)

    fl_h = 2.95
    n_fl = int((height_m - 2.4) // fl_h)
    n_wx = max(5, int(round((w * 0.76) / 3.4)))
    n_wy = max(3, int(round((d * 0.66) / 3.6)))

    # Vertical recessed stair/elevator core dark window slot + projecting 3D residential bay-window columns!
    sc.box((0.0, -hd - 0.03, 0.5 * (height_m + 2.4)), (1.55, 0.16, height_m - 2.8), p["xy_recess"])
    for sx_c in (-1.0, 1.0):
        # 3D projecting corner bay-window stack (`WJ_04_facade.png` right edge!)
        cb_x = sx_c * (0.38 * w)
        sc.box((cb_x, -hd - 0.32, 0.5 * (height_m + 2.2)), (2.15, 0.68, height_m - 2.4), wall_m)
        for fl in range(n_fl):
            z0 = 2.2 + fl * fl_h
            _quad_y(sc, cb_x - 0.88, cb_x + 0.88, -hd - 0.68, z0 + 0.42, z0 + 2.15, p["apt_glass"][(fl + 1) % 4], face_south=True)
            sc.box((cb_x, -hd - 0.69, z0 + 0.82), (1.76, 0.04, 0.62), p["mullion_dark"])  # Balcony safety grille!
            sc.box((cb_x, -hd - 0.34, z0 + 2.24), (2.25, 0.72, 0.18), trim_m)

    for px_p in (-0.28 * w, -0.10 * w, 0.10 * w, 0.28 * w):
        sc.box((px_p, -hd - 0.10, 0.5 * height_m), (0.42, 0.24, height_m), trim_m)
        sc.box((px_p, hd + 0.10, 0.5 * height_m), (0.42, 0.24, height_m), trim_m)

    for fl in range(n_fl):
        z0 = 2.2 + fl * fl_h
        gm = p["apt_glass"][fl % 4]
        for kx in range(n_wx):
            wx_c = -0.34 * w + (kx + 0.5) * (0.68 * w / n_wx)
            if abs(wx_c) < 0.75:
                continue
            # Projecting 3D residential bay-window sill & hood + white PVC casement mullions + dark balcony grille
            is_proj = (kx % 2 == 0)
            y_out = -hd - (0.36 if is_proj else 0.06)
            if is_proj:
                sc.box((wx_c, -hd - 0.18, z0 + 1.25), (1.92, 0.36, 2.20), wall_m)
            _quad_y(sc, wx_c - 0.86, wx_c + 0.86, y_out, z0 + 0.38, z0 + 2.15, gm, face_south=True)
            _quad_y(sc, wx_c - 0.86, wx_c + 0.86, hd + 0.06, z0 + 0.38, z0 + 2.15, gm, face_south=False)
            sc.box((wx_c, y_out - 0.02, z0 + 1.26), (0.08, 0.05, 1.76), p["col_white"])
            sc.box((wx_c, y_out - 0.02, z0 + 0.86), (1.72, 0.05, 0.05), p["col_white"])
            if kx % 2 == 1:
                # Recessed dark wrought-iron balcony railing grille
                for gx_b in (-0.54, -0.18, 0.18, 0.54):
                    sc.box((wx_c + gx_b, y_out - 0.03, z0 + 0.66), (0.03, 0.04, 0.56), p["mullion_dark"])
            if (fl + kx * 2) % 3 != 0 and fl >= 1:
                ac_x = wx_c + (1.06 if kx % 2 == 0 else -1.06)
                if abs(ac_x) < 0.35 * w:
                    sc.box((ac_x, -hd - 0.24, z0 + 0.72), (0.78, 0.34, 0.54), p["xy_ivory"])
                    sc.cylinder((ac_x - 0.12, -hd - 0.41, z0 + 0.72), (ac_x - 0.12, -hd - 0.43, z0 + 0.72), 0.19, p["xy_recess"], segments=10)
        for ky in range(n_wy):
            wy_c = -0.31 * d + (ky + 0.5) * (0.62 * d / n_wy)
            _quad_x(sc, -hw - 0.06, wy_c - 0.90, wy_c + 0.90, z0 + 0.38, z0 + 2.15, gm, face_east=False)
            _quad_x(sc, hw + 0.06, wy_c - 0.90, wy_c + 0.90, z0 + 0.38, z0 + 2.15, gm, face_east=True)
            sc.box((-hw - 0.08, wy_c, z0 + 1.26), (0.05, 0.08, 1.76), p["col_white"])
            sc.box((hw + 0.08, wy_c, z0 + 1.26), (0.05, 0.08, 1.76), p["col_white"])
            if (fl + ky) % 3 == 0 and fl >= 1:
                sc.box((-hw - 0.22, wy_c + 1.10, z0 + 0.72), (0.34, 0.78, 0.54), p["xy_ivory"])
                sc.box((hw + 0.22, wy_c + 1.10, z0 + 0.72), (0.34, 0.78, 0.54), p["xy_ivory"])
        sc.box((0.0, 0.0, z0 - 0.06), (w * 0.81, d + 0.20, 0.14), trim_m)

    if hero_kind == "xiyuan4_cantilever":
        # Upper-half cantilevered enclosed residential balcony bay (`13F-27F` in `WJ_04_facade` right hero tower!)
        z_cant0 = height_m * 0.46
        ch_span = height_m - 0.4 - z_cant0
        bw_cant = w * 0.62
        sc.box((0.0, -hd - 0.92, z_cant0 + 0.5 * ch_span), (bw_cant, 1.84, ch_span), wall_m)
        for fl in range(int((z_cant0 - 2.2) // fl_h), n_fl):
            z0 = 2.2 + fl * fl_h
            # White spandrel sill + sliding residential balcony windows + vertical PVC mullions
            sc.box((0.0, -hd - 1.84, z0 + 0.42), (bw_cant + 0.08, 0.08, 0.78), wall_m)
            _quad_y(sc, -0.5 * bw_cant + 0.25, 0.5 * bw_cant - 0.25, -hd - 1.86, z0 + 0.82, z0 + 2.42, p["silver_glass"][(fl + 1) % 4], face_south=True)
            for km_c in np.linspace(-0.5 * bw_cant + 0.25, 0.5 * bw_cant - 0.25, 9):
                sc.box((float(km_c), -hd - 1.88, z0 + 1.62), (0.09, 0.06, 1.62), p["col_white"])
            sc.box((0.0, -hd - 0.94, z0 + 2.50), (bw_cant + 0.16, 1.92, 0.22), trim_m)
        # Stepped residential elevator crown above cantilevered tower
        sc.box((0.0, 0.0, height_m + 2.1), (w * 0.34, d * 0.44, 4.2), wall_m)
        sc.box((0.0, 0.0, height_m + 4.3), (w * 0.38, d * 0.48, 0.36), trim_m)

    if hero_kind in ("xiyuan4_arch", "xiyuan4_beige"):
        # Signature Symmetrical Twin-Arch Flying-Buttress Rooftop Crown (`双拱飞扶壁顶冠`, `C05-F`, `C05-R`, `WJ_04_facade`!)
        core_w = w * 0.28
        pent_h = 6.4
        sc.box((0.0, 0.0, height_m + 0.5 * pent_h), (core_w, d * 0.44, pent_h), wall_m)
        sc.box((0.0, 0.0, height_m + pent_h + 0.20), (core_w + 0.5, d * 0.48, 0.40), trim_m)
        sc.box((0.0, -0.22 * d - 0.05, height_m + 0.55 * pent_h), (1.2, 0.12, 2.4), p["xy_recess"])
        for side in (-1.0, 1.0):
            x_in = side * 0.5 * core_w
            x_mid = side * 0.26 * w
            x_out = side * 0.38 * w
            sc.box((x_out, 0.0, height_m + 2.0), (0.95, 1.8, 4.0), wall_m)
            sc.box((x_mid, 0.0, height_m + 2.7), (0.65, 1.5, 5.4), wall_m)
            sc.beam((x_out, 0.0, height_m + 3.9), (x_in, 0.0, height_m + pent_h - 0.2), 1.55, 0.68, wall_m)


def _build_koreatown_2f_retail_strip(scope: Any, p: Dict[str, Any], poly: Polygon, height_m: float) -> None:
    """2-Story Koreatown Dining & Convenience Retail Podium (`韩国城底商`, `Z = 0..8.95 m`) along Wangjing St SW sidewalk:
    BOTH 1F AND 2F feature continuous glazed shopfronts/dining windows, warm glowing interiors, and rich multi-colored
    Chinese + 3D Korean Hangul (`_hangul_3d`) bilingual commercial signboards (`WJ_04_facade`, `WJ_detail_03`, `C05-F`).
    """
    cx, cy, span_w, depth_d, yaw = _oriented_rect_spec(poly, prefer_front_enu=(0.635, 0.772))
    sc = scope.child((cx, cy, 0.0), yaw)
    hw, hd = 0.5 * span_w, 0.5 * depth_d

    # Each shop spec:
    #   (zh_1f, kr_1f, bg_1f, fg_1f, zh_2f, kr_2f, bg_2f, fg_2f, mode)
    # Note: local `+X` runs SE -> NW along Wangjing St, so the last ~7 entries sit directly in `WJ_04_facade`, `WJ_detail_03` & `C05-F`!
    shops = (
        ("本家韩国料理", "본가", "sign_dark", "kt_gold_warm", "2F 本家炭火烤肉", "본가불고기", "kt_crimson", "sign_white", "blade"),
        ("友利银行", "우리은행", "kt_woori_blue", "sign_white", "2F 友利综合商社", "우리상사", "kt_navy", "sign_white", "normal"),
        ("传统参鸡汤", "삼계탕", "ad_wood", "kt_gold_warm", "2F 韩式参鸡汤", "고려삼계탕", "sign_dark", "kt_gold_warm", "normal"),
        ("火炉火烤肉", "화로화", "kt_crimson", "sign_white", "2F 火炉火韩式料理", "화로화구이", "ad_black", "kt_gold_warm", "blade"),
        ("老金汤饭", "설렁탕", "sign_dark", "kt_gold_warm", "2F 雪浓汤 · 冷面", "평양냉면", "kt_navy", "sign_white", "normal"),
        ("汉拿山烤肉", "한라산", "ad_amber", "sign_white", "2F 汉拿山石锅拌饭", "한라산", "kt_crimson", "kt_gold_warm", "blade"),
        ("巴黎贝甜", "파리바게뜨", "kt_navy", "sign_white", "2F 韩式咖啡烘焙", "카페베이커리", "ad_wood", "sign_white", "normal"),
        ("正官庄红参", "정관장", "kt_crimson", "kt_gold_warm", "2F 韩国皮肤管理", "피부관리", "sign_dark", "sign_white", "normal"),
        ("春川铁板鸡", "춘천닭갈비", "sign_orange", "sign_white", "2F 春川芝士铁板鸡", "닭갈비", "kt_crimson", "sign_white", "blade"),
        ("首尔炸鸡啤酒", "서울치킨", "ad_black", "kt_gold_warm", "2F 炭火烤牛肠", "서울곱창", "sign_dark", "sign_red", "normal"),
        ("紫菜包饭天国", "김밥천국", "sign_orange", "sign_white", "2F 韩式炸酱面", "짜장면", "ad_wood", "kt_gold_warm", "blade"),
        ("7-ELEVEn", "세븐일레븐", "sign_white", "sign_green", "2F 本家韩国料理", "본가한식", "kt_crimson", "kt_gold_warm", "711"),
        ("韩品生活超市", "한국마트", "ad_black", "sign_red", "2F 火炉火炭火烤肉", "화로화", "kt_navy", "sign_white", "blade"),
        ("友利银行 24H", "우리은행", "kt_woori_blue", "sign_white", "2F 汉拿山韩国料理", "한라산", "sign_dark", "kt_gold_warm", "normal"),
        ("紫菜包饭 · 鱼饼", "김밥 · 어묵", "kt_crimson", "sign_white", "2F 首尔脊骨土豆汤", "감자탕", "ad_wood", "sign_white", "blade"),
        ("果臻鲜坊", "청과마트", "sign_dark", "kt_gold_warm", "", "", "sign_dark", "sign_white", "sunroom"),
    )
    n_shops = len(shops)
    pitch = span_w / n_shops

    # 2-Step Dark-Granite Shop Entrance Threshold Stairs along front (`y = -hd - 0.85 .. -hd`, rising `0.15 -> 0.52 m`)
    sc.box((0.0, -hd - 0.45, 0.24), (span_w + 0.2, 0.95, 0.22), p["plinth_granite"])
    sc.box((0.0, -hd - 0.20, 0.42), (span_w + 0.2, 0.50, 0.20), p["step_dk"])

    # Solid rear masonry core (`y in [-hd + 3.2 .. +hd]`) + 1F/2F floor slabs & weathered cornices
    sc.box((0.0, 1.6, 4.46), (span_w, max(3.0, depth_d - 3.2), 8.75), p["kt_grey"])
    sc.box((0.0, -hd + 1.6, 0.34), (span_w, 3.2, 0.36), p["interior_slab"])
    sc.box((0.0, -hd + 1.5, 4.38), (span_w + 0.2, 3.4, 0.38), p["kt_cornice"])
    sc.box((0.0, -hd - 0.14, 4.54), (span_w + 0.3, 0.44, 0.24), p["kt_cornice"])
    sc.box((0.0, 0.0, 8.82), (span_w + 0.35, depth_d + 0.25, 0.30), p["kt_cornice"])

    disp_tones = (p["kt_crimson"], p["sign_gold"], p["sign_orange"], p["sign_white"])
    for idx, (zh1, kr1, bg1, fg1, zh2, kr2, bg2, fg2, st_mode) in enumerate(shops):
        bx0 = -hw + idx * pitch
        bx1 = bx0 + pitch
        bcx = 0.5 * (bx0 + bx1)
        sb_w = pitch - 0.16

        # 1F Glazed Shopfront + Warm Illuminated Interior + Weathered Stone Piers
        sc.box((bx0 + 0.22, -hd + 0.20, 2.35), (0.44, 0.48, 3.95), p["plinth_granite"])
        storefront_display(sc.child((bcx, -hd + 0.55, 0.52), 0.0), min(5.2, pitch - 1.0), idx + 1, p["mullion_dark"], p["kt_amber_glow"], p["shelf_wood"], disp_tones, clear_depth=2.30)
        _quad_y(sc, bx0 + 0.44, bx1 - 0.44, -hd + 0.22, 0.56, 3.45, p["glass_shop_clear"], face_south=True)
        for dmx in (-0.26 * pitch, 0.0, 0.26 * pitch):
            sc.box((bcx + dmx, -hd + 0.18, 2.0), (0.075, 0.09, 2.88), p["col_white" if st_mode == "711" else "mullion_dark"])

        # 1F Multi-Colored Bilingual (Chinese + 3D Korean Hangul!) Signboard Cassette (`Z = 3.46..4.44 m`)
        sb_h = 0.94 + 0.04 * (idx % 3)
        sb_z = 3.46 + 0.5 * sb_h
        sc.box((bcx, -hd - 0.18, sb_z), (sb_w, 0.38, sb_h), p[bg1])
        sc.box((bcx, -hd - 0.38, sb_z + 0.5 * sb_h - 0.03), (sb_w + 0.04, 0.06, 0.05), p["mullion_dark"])
        if st_mode == "711":
            for z_off, ck in ((0.24, "sign_orange"), (0.0, "sign_green"), (-0.24, "sign_red")):
                sc.box((bcx, -hd - 0.38, sb_z + z_off), (sb_w - 0.12, 0.045, 0.17), p[ck])
            sc.text_3d("7-ELEVEn", (bcx - 0.12 * sb_w, -hd - 0.42, sb_z), 0.36, p["sign_white"], local_yaw=0.0, max_width=sb_w * 0.55, bold=True, depth=0.04)
        else:
            sc.text_3d(zh1, (bcx - 0.14 * sb_w, -hd - 0.40, sb_z + 0.12), 0.38, p[fg1], local_yaw=0.0, max_width=sb_w * 0.58, bold=True, depth=0.045)
            _hangul_3d(sc, kr1, (bcx + 0.27 * sb_w, -hd - 0.40, sb_z + 0.08), 0.30, p["kt_gold_warm" if fg1 == "sign_white" else "sign_white"], local_yaw=0.0, max_width=sb_w * 0.34, depth=0.04)
            # Bilingual sub-caption bar on lower edge of 1F fascia
            sc.box((bcx, -hd - 0.39, sb_z - 0.28), (sb_w * 0.84, 0.025, 0.11), p["kt_gold_warm" if idx % 2 == 0 else "sign_white"])

        # Projecting Vertical Bilingual Blade Lightbox (`侧招灯箱`, `WJ_04_facade` & `WJ_detail_03`!)
        if st_mode == "blade":
            sc.box((bx1 - 0.10, -hd - 0.78, 5.15), (0.18, 0.92, 2.55), p[bg2])
            sc.box((bx1 - 0.10, -hd - 0.78, 5.15), (0.21, 0.84, 2.40), p["sign_white" if bg2 in ("kt_crimson", "kt_navy") else "kt_gold_warm"])
            _hangul_3d(sc, kr1[:2], (bx1 - 0.22, -hd - 0.78, 5.55), 0.34, p[bg2], local_yaw=-0.5 * math.pi, max_width=0.72, depth=0.03)
            _hangul_3d(sc, kr1[:2], (bx1 + 0.02, -hd - 0.78, 5.55), 0.34, p[bg2], local_yaw=0.5 * math.pi, max_width=0.72, depth=0.03)

        # 2F Glazed Restaurant Frontage + Warm Illuminated 2F Dining Rooms + 2F Bilingual Commercial Signboards!
        if st_mode == "sunroom":
            # NW-end Sloped Glass Sunroom Conservatory (`阳光房`, `WJ_04_facade` & `WJ_detail_03` right!)
            sc.box((bcx, -hd + 1.2, 5.8), (pitch - 0.6, 2.2, 2.1), p["kt_amber_glow"])
            _quad_y(sc, bx0 + 0.10, bx1 - 0.05, -hd - 0.35, 4.65, 7.35, p["glass_clear"], face_south=True)
            _quad_x(sc, bx1 - 0.05, -hd - 0.35, -hd + 3.2, 4.65, 7.35, p["glass_clear"], face_east=True)
            sc.quad((bx0 + 0.10, -hd - 0.35, 7.35), (bx1 - 0.05, -hd - 0.35, 7.35), (bx1 - 0.05, -hd + 2.4, 8.55), (bx0 + 0.10, -hd + 2.4, 8.55), p["glass_clear"])
            for smx in np.linspace(bx0 + 0.15, bx1 - 0.10, 5):
                sc.box((float(smx), -hd - 0.37, 6.0), (0.06, 0.08, 2.7), p["mullion_silver"])
        else:
            # 2F masonry dividing piers + exterior split-AC units & vertical conduits (`WJ_detail_03` lived-in texture!)
            sc.box((bx0 + 0.28, -hd + 0.10, 6.55), (0.56, 0.36, 3.85), p["kt_grey"])
            if idx % 2 == 0:
                sc.box((bx0 + 0.36, -hd - 0.22, 5.35), (0.76, 0.32, 0.52), p["xy_ivory"])
                sc.cylinder((bx0 + 0.24, -hd - 0.39, 5.35), (bx0 + 0.24, -hd - 0.41, 5.35), 0.18, p["xy_recess"], segments=10)
            # Warm illuminated 2F restaurant interior room (`y = -hd + 1.45`) behind clear 2F dining glass (`Z = 4.82..7.38 m`)!
            _quad_y(sc, bx0 + 0.62, bx1 - 0.62, -hd + 1.38, 4.90, 7.30, p["kt_amber_glow" if idx % 3 != 1 else "terracotta_warm"], face_south=True)
            sc.box((bcx, -hd + 0.85, 7.22), (pitch - 1.3, 1.1, 0.10), p["kt_amber_glow"])
            _quad_y(sc, bx0 + 0.56, bx1 - 0.56, -hd + 0.08, 4.82, 7.38, p["glass_shop_clear"], face_south=True)
            for wmx in (-0.24 * pitch, 0.0, 0.24 * pitch):
                sc.box((bcx + wmx, -hd + 0.04, 6.10), (0.075, 0.09, 2.54), p["col_white" if idx % 2 == 0 else "mullion_dark"])
            sc.box((bcx, -hd + 0.04, 6.55), (pitch - 1.12, 0.09, 0.07), p["col_white" if idx % 2 == 0 else "mullion_dark"])

            # 2F Upper Bilingual Restaurant Signboard (`Z = 7.45..8.48 m` — eliminates the blank grey upper wall!)
            sb2_z = 7.96
            sb2_h = 0.96
            sc.box((bcx, -hd - 0.16, sb2_z), (sb_w, 0.34, sb2_h), p[bg2])
            sc.text_3d(zh2, (bcx - 0.13 * sb_w, -hd - 0.36, sb2_z + 0.08), 0.35, p[fg2], local_yaw=0.0, max_width=sb_w * 0.60, bold=True, depth=0.04)
            _hangul_3d(sc, kr2, (bcx + 0.28 * sb_w, -hd - 0.36, sb2_z + 0.06), 0.28, p["kt_gold_warm" if fg2 == "sign_white" else "sign_white"], local_yaw=0.0, max_width=sb_w * 0.32, depth=0.035)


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
        elif hk == "poly_central_park":
            _build_poly_central_park_tower(scope, p, poly, hm)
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
