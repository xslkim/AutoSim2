"""Single-load Shichuang Tower (`实创大厦`) with deepened 2F white podium & curved pilotis relief (`bj09/shangdi-info`).

BJ09 Upgrades (`加强弧楼裙房的可见深度，保留唯一实创主体`):
  1. Preserves 1:1 unshifted world ENU footprints (`SHICHUANG_TOWER_OSM` & `SHICHUANG_PODIUM_OSM`) and exact
     `build_shichuang_complex_world` signature so Coordinator loads the single cross-tile landmark once.
  2. Deepens the 2F bright-white entrance podium (`w915791974`, `N01-SC-R` & `SD_01_facade`): adds recessed 1F
     glazed vestibule portals, 2F punched ribbon glazing with aluminum reveal bands, deeper cantilevered dark-metal
     entrance marquee with warm soffit lighting (`雨篷落影`), and sculpted granite plinth under the `实创大厦` stone.
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

SHICHUANG_TOWER_OSM = [
    (-13001.47, 14043.45),
    (-12997.12, 14034.56),
    (-12998.03, 14029.76),
    (-12992.89, 14028.74),
    (-12985.43, 14027.25),
    (-12973.30, 14029.76),
    (-12956.12, 14038.20),
    (-12952.91, 14037.52),
    (-12950.17, 14034.78),
    (-12945.81, 14034.78),
    (-12942.01, 14036.49),
    (-12906.65, 14052.33),
    (-12916.95, 14075.37),
    (-12959.78, 14055.75),
    (-12962.99, 14061.92),
    (-12966.66, 14065.34),
    (-12972.38, 14062.83),
    (-12972.61, 14058.72),
    (-13000.10, 14045.95),
]

SHICHUANG_PODIUM_OSM = [
    (-12992.89, 14028.74),
    (-12980.82, 14002.95),
    (-12973.36, 14005.97),
    (-12972.15, 14003.46),
    (-12968.85, 14005.10),
    (-12964.04, 14009.77),
    (-12956.48, 14012.28),
    (-12949.03, 14013.77),
    (-12950.41, 14016.27),
    (-12934.76, 14022.95),
    (-12942.01, 14036.49),
    (-12945.81, 14034.78),
    (-12950.17, 14034.78),
    (-12952.91, 14037.52),
    (-12956.12, 14038.20),
    (-12973.30, 14029.76),
    (-12985.43, 14027.25),
]


def shichuang_palette(ir, prefix: str = "SC_W_") -> dict:
    return {
        "terra_main": ir.mat(f"{prefix}TerraMain", "#bd7662", rough=0.64),
        "terra_dark": ir.mat(f"{prefix}TerraDark", "#8c5142", rough=0.72),
        "terra_trim": ir.mat(f"{prefix}TerraTrim", "#d4aa98", rough=0.58),
        "ribbon_glass": ir.mat(f"{prefix}RibbonGlass", "#425e74", kind="facade_glass", rough=0.08, metal=0.20),
        "hinge_glass": ir.mat(f"{prefix}HingeGlass", "#587a94", kind="facade_glass", rough=0.07, metal=0.26),
        "mullion_silver": ir.mat(f"{prefix}MullionSilver", "#b8bfc6", kind="metal", rough=0.32, metal=0.58),
        "mullion_dark": ir.mat(f"{prefix}MullionDark", "#282e36", kind="metal", rough=0.38, metal=0.48),
        "podium_white": ir.mat(f"{prefix}PodiumWhite", "#eceee9", rough=0.46),
        "podium_seam": ir.mat(f"{prefix}PodiumSeam", "#c3c7cc", rough=0.54),
        "pilotis_col": ir.mat(f"{prefix}PilotisColumn", "#e2e3df", rough=0.52),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#2c404d", kind="facade_glass", rough=0.08),
        "soffit_warm": ir.mat(f"{prefix}CanopySoffit", "#efe0bf", rough=0.38, emit=0.45),
        "logo_blue": ir.mat(f"{prefix}LogoBlue", "#1c6ab5", kind="paint", rough=0.35),
        "logo_red": ir.mat(f"{prefix}LogoRed", "#c6362c", kind="paint", rough=0.35),
        "monument_stone": ir.mat(f"{prefix}MonumentGranite", "#b79e88", kind="stone", rough=0.68),
        "plinth": ir.mat(f"{prefix}Plinth", "#5a5c60", rough=0.78),
    }


def build_shichuang_complex_world(
    ir,
    target_scope,
    *,
    scope_origin_xy: tuple[float, float] = (0.0, 0.0),
    clip_x_max: float | None = None,
    clip_y_max: float | None = None,
) -> dict:
    """Build Shichuang Tower (`w283044146`) + 2F White Podium (`w915791974`) at exact unshifted ENU coordinates."""
    p = shichuang_palette(ir)
    ox, oy = scope_origin_xy
    x_lim = 1e9 if clip_x_max is None else float(clip_x_max)
    y_lim = 1e9 if clip_y_max is None else float(clip_y_max)
    clip_rect = sbox(-1e6, -1e6, x_lim, y_lim)

    def emit_poly(poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None) -> None:
        c = poly.intersection(clip_rect)
        if c.is_empty:
            return
        loc = translate(c, xoff=-ox, yoff=-oy)
        target_scope.extrude_shapely(loc, z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)

    tower_poly = Polygon(SHICHUANG_TOWER_OSM)
    z_base = 8.40
    z_top = 36.40

    # 1. Deeply Recessed 1F-2F Glass Lobby (`-3.10 m` setback!) & Proud Round White Pilotis Columns (`弧楼首柱`)
    emit_poly(tower_poly.buffer(-3.10), 0.14, 7.25, p["podium_glass"])
    emit_poly(tower_poly.buffer(-0.20), 7.25, 7.55, p["mullion_dark"])
    emit_poly(tower_poly, 7.55, z_base, p["podium_white"])
    emit_poly(tower_poly.buffer(0.14), z_base - 0.18, z_base + 0.08, p["mullion_silver"])

    pilotis_pts = [
        (-13000.2, 14041.8),
        (-12997.4, 14035.0),
        (-12996.8, 14030.6),
        (-12991.5, 14029.2),
        (-12984.5, 14028.0),
        (-12975.0, 14029.8),
    ]
    for px_c, py_c in pilotis_pts:
        if px_c <= x_lim - 0.7 and py_c <= y_lim - 0.7:
            target_scope.cylinder((px_c - ox, py_c - oy, 0.14), (px_c - ox, py_c - oy, 0.55), 0.54, p["plinth"], 14)
            target_scope.cylinder((px_c - ox, py_c - oy, 0.55), (px_c - ox, py_c - oy, 7.55), 0.49, p["pilotis_col"], 14)

    # 2. Upper 8 Stories of Curved Terracotta Ribbon Windows + Deep Open Corner Loggias (`N01-SC-R` & `SD_01_facade`!)
    loggia_notch = sbox(-13003.0, 14033.0, -12995.2, 14045.0)
    tower_body = tower_poly.difference(loggia_notch)
    inset_poly = tower_poly.buffer(-0.32)
    n_upper = 8
    fh = (z_top - z_base) / n_upper
    for fi in range(n_upper):
        zf0 = z_base + fi * fh
        z_sp1 = zf0 + 1.25
        z_gl1 = zf0 + fh - 0.18
        emit_poly(tower_poly.buffer(0.08), zf0, zf0 + 0.34, p["terra_trim"])
        emit_poly(tower_body, zf0 + 0.34, z_sp1, p["terra_main"])
        emit_poly(tower_poly.intersection(loggia_notch), zf0 + 0.34, zf0 + 1.05, p["terra_dark"])
        emit_poly(inset_poly, z_sp1, z_gl1, p["ribbon_glass"])
        emit_poly(tower_poly.buffer(0.06), z_gl1, zf0 + fh, p["mullion_silver"])

    curve_mullions = [
        (-12994.8, 14029.0), (-12990.2, 14028.0), (-12985.4, 14027.3), (-12980.4, 14028.3),
        (-12975.2, 14029.4), (-12969.6, 14031.6), (-12963.8, 14034.4), (-12958.2, 14037.1),
    ]
    for mx_c, my_c in curve_mullions:
        if mx_c <= x_lim - 0.5 and my_c <= y_lim - 0.5:
            target_scope.box((mx_c - ox, my_c - oy, 0.5 * (z_base + z_top)), (0.16, 0.28, z_top - z_base), p["mullion_silver"])

    emit_poly(tower_poly, z_top, z_top + 1.45, p["terra_main"])
    emit_poly(tower_poly.buffer(0.16), z_top + 1.45, z_top + 1.70, p["terra_trim"])
    crown_west = Polygon(SHICHUANG_TOWER_OSM[:7] + [(-12966.0, 14056.0), (-12996.0, 14044.5)])
    emit_poly(crown_west, z_top + 1.70, z_top + 2.78, p["terra_main"])

    hx, hy = -12951.2, 14036.2
    if hx + 3.4 <= x_lim and hy + 3.4 <= y_lim:
        target_scope.cylinder((hx - ox, hy - oy, z_base), (hx - ox, hy - oy, z_top + 2.1), 3.20, p["hinge_glass"], 18)
        for fi in range(n_upper + 1):
            hz = z_base + fi * fh
            target_scope.cylinder((hx - ox, hy - oy, hz - 0.07), (hx - ox, hy - oy, hz + 0.07), 3.28, p["mullion_silver"], 18)

    x_s0, y_s0 = -12943.5, 14035.8
    x_s1, y_s1 = -12908.0, 14051.7
    wing_yaw = math.atan2(y_s1 - y_s0, x_s1 - x_s0)
    for k in range(9):
        t = k / 8.0
        wx_p = x_s0 + t * (x_s1 - x_s0)
        wy_p = y_s0 + t * (y_s1 - y_s0)
        if wx_p <= x_lim - 1.0 and wy_p <= y_lim - 1.0:
            target_scope.box((wx_p - ox, wy_p - oy, 0.5 * (z_base + z_top)), (1.28, 0.62, z_top - z_base), p["terra_main"], local_yaw=wing_yaw)

    # 3. Strengthened 2-Story Bright White Entrance Podium (`加强弧楼裙房的可见深度`, `w915791974`!)
    podium_poly = Polygon(SHICHUANG_PODIUM_OSM)
    emit_poly(podium_poly, 0.14, 0.52, p["plinth"])
    # Deep `-1.35 m` 1F colonnade shadow recess behind white square piers!
    emit_poly(podium_poly.buffer(-1.35), 0.52, 5.15, p["podium_glass"])
    emit_poly(podium_poly, 5.15, 6.25, p["podium_white"])
    emit_poly(podium_poly.buffer(-0.28), 6.25, 7.65, p["podium_glass"])
    emit_poly(podium_poly, 7.65, 8.95, p["podium_white"])
    emit_poly(podium_poly.buffer(0.06), 7.58, 7.68, p["podium_seam"])
    emit_poly(podium_poly.buffer(0.18), 8.95, 9.22, p["mullion_silver"])

    col_pts = [
        (-12989.5, 14021.5),
        (-12984.5, 14011.0),
        (-12979.2, 14004.2),
        (-12971.0, 14004.8),
        (-12961.5, 14010.2),
        (-12951.0, 14014.2),
        (-12941.0, 14019.5),
    ]
    for cx_p, cy_p in col_pts:
        if cx_p <= x_lim - 0.6 and cy_p <= y_lim - 0.6:
            target_scope.box((cx_p - ox, cy_p - oy, 2.85), (0.86, 0.86, 4.70), p["podium_white"])

    lx_s, ly_s = -12958.5, 14011.4
    if lx_s <= x_lim - 4.0 and ly_s <= y_lim - 2.0:
        sign_yaw = math.atan2(14022.95 - 14005.10, -12934.76 - (-12968.85))
        s_sc = target_scope.child((lx_s - ox, ly_s - oy, 0.0), sign_yaw)
        # Deep 3.6 m cantilevered dark entrance canopy with glowing warm downlight soffit (`雨篷落影`!)
        s_sc.box((0.0, -1.85, 4.15), (10.8, 3.60, 0.30), p["mullion_dark"])
        s_sc.box((0.0, -1.85, 3.98), (9.8, 3.10, 0.05), p["soffit_warm"])
        s_sc.text_3d("S", (3.6, -0.20, 7.95), 1.65, p["logo_blue"], local_yaw=0.0, bold=True, depth=0.08)
        s_sc.text_3d("实创", (6.1, -0.20, 8.15), 0.95, p["logo_red"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.07)
        s_sc.text_3d("STRONG", (6.1, -0.20, 7.28), 0.42, p["logo_red"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.05)

    if -12988.0 <= x_lim - 3.0 and 14001.5 <= y_lim - 2.0:
        m_sc = target_scope.child((-12988.0 - ox, 14001.5 - oy, 0.14), math.radians(-22.0))
        m_sc.box((0.0, 0.0, 0.16), (6.0, 0.85, 0.32), p["plinth"])
        m_sc.box((0.0, 0.0, 0.82), (5.4, 0.58, 1.32), p["monument_stone"])
        for fi_p in (-2.0, 0.0, 2.0):
            m_sc.cylinder((fi_p, 1.6, 0.0), (fi_p, 1.6, 10.5), 0.045, p["mullion_silver"], 8)

    return p
