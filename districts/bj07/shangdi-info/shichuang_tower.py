"""Single-load Shichuang Tower (`实创大厦`) cross-tile module upgraded with `BD_003` `N01-SC` & `N01-SJ` dual-station verification.

Upgrades verified directly from `N01-SC-F`, `N01-SC-R`, `N01-SJ-F`, and `N01-SJ-R` (`2023-01`):
  1. Curved SW Tower Pilotis First Columns (`实创弧楼首柱`, `N01-SC-R` left & `N01-SC-F` right!):
     - Replaces the solid dark 2F under-tower mass beneath the curved SW nose of `w283044146` with a
       deeply recessed 2F dark-glass lobby fronted by **exposed round white-grey structural pilotis columns**
       (`Z = 0.15..8.10 m`) supporting a crisp white horizontal 2F soffit collar!
  2. 8-Story Open Recessed Corner Balcony Loggias (`N01-SC-R` left edge & `SD_01_facade` left!):
     - Stacked open corner balcony terraces with dark glass backs and terracotta horizontal slab overhangs
       on the westernmost nose edge `(-13001.47, 14043.45) -> (-12997.12, 14034.56)`.
  3. 2F White Podium (`w915791974`) & Forecourt Granite `实创大厦` Monument Stone (`N01-SC-R` center-left!):
     - Bright white aluminum-clad 2F entrance hall (`S 实创 STRONG`), cantilevered dark-framed glass marquee,
       and low warm-granite corporate name stone set behind the corner hedge at exact unshifted `[-13, 14]` coordinates.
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
        "terra_trim": ir.mat(f"{prefix}TerraTrim", "#d2a896", rough=0.60),
        "ribbon_glass": ir.mat(f"{prefix}RibbonGlass", "#466278", kind="facade_glass", rough=0.08, metal=0.20),
        "hinge_glass": ir.mat(f"{prefix}HingeGlass", "#587a94", kind="facade_glass", rough=0.07, metal=0.26),
        "mullion_silver": ir.mat(f"{prefix}MullionSilver", "#b4bbc2", kind="metal", rough=0.33, metal=0.58),
        "mullion_dark": ir.mat(f"{prefix}MullionDark", "#2b3139", kind="metal", rough=0.40, metal=0.48),
        "podium_white": ir.mat(f"{prefix}PodiumWhite", "#e8e9e5", rough=0.50),
        "pilotis_col": ir.mat(f"{prefix}PilotisColumn", "#dedfdB", rough=0.54),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#2f4350", kind="facade_glass", rough=0.09),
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

    # 1. Ground-to-2F Recessed Colonnade & Exposed Round Pilotis First Columns (`弧楼首柱`, `N01-SC-R` left!)
    # Recess the 1F-2F core 2.8 m inward so the curved SW pilotis columns stand proud in open shadow!
    emit_poly(tower_poly.buffer(-2.60), 0.14, 7.35, p["podium_glass"])
    emit_poly(tower_poly, 7.35, z_base, p["podium_white"])
    emit_poly(tower_poly.buffer(0.10), z_base - 0.18, z_base + 0.06, p["mullion_silver"])

    # Exposed round white structural pilotis columns (`首柱` at `(-12997.4, 14031.2)` around the curved nose!)
    pilotis_pts = [
        (-13000.2, 14041.8),
        (-12997.4, 14035.0),
        (-12996.8, 14030.6),  # Hero first column (`弧楼首柱`) facing Xinxi Rd & 4th St corner (`N01-SC-R`!)
        (-12991.5, 14029.2),
        (-12984.5, 14028.0),
        (-12975.0, 14029.8),
    ]
    for px_c, py_c in pilotis_pts:
        if px_c <= x_lim - 0.7 and py_c <= y_lim - 0.7:
            target_scope.cylinder((px_c - ox, py_c - oy, 0.14), (px_c - ox, py_c - oy, 7.40), 0.48, p["pilotis_col"], 14)

    # 2. Upper 8 Stories of Curved Red-Terracotta Ribbon Windows + Open Left Corner Loggia Balconies (`N01-SC-R`!)
    loggia_notch = sbox(-13003.0, 14033.0, -12995.5, 14045.0)
    tower_body = tower_poly.difference(loggia_notch)
    inset_poly = tower_poly.buffer(-0.24)
    n_upper = 8
    fh = (z_top - z_base) / n_upper  # 3.50 m per floor
    for fi in range(n_upper):
        zf0 = z_base + fi * fh
        z_sp1 = zf0 + 1.25
        z_gl1 = zf0 + fh - 0.16
        # Full floor slab overhang reaches out into the open west corner balcony loggia (`N01-SC-R` left!)
        emit_poly(tower_poly, zf0, zf0 + 0.34, p["terra_trim"])
        emit_poly(tower_body, zf0 + 0.34, z_sp1, p["terra_main"])
        # Low terracotta balcony parapet on the open corner loggia
        emit_poly(tower_poly.intersection(loggia_notch), zf0 + 0.34, zf0 + 1.05, p["terra_dark"])
        emit_poly(inset_poly, z_sp1, z_gl1, p["ribbon_glass"])
        emit_poly(tower_poly, z_gl1, zf0 + fh, p["mullion_silver"])

    # Vertical silver curtain-wall mullions around the curved SW ribbon facade (`N01-SC-F` & `SD_01_facade`!)
    curve_mullions = [
        (-12994.8, 14029.0), (-12990.2, 14028.0), (-12985.4, 14027.3), (-12980.4, 14028.3),
        (-12975.2, 14029.4), (-12969.6, 14031.6), (-12963.8, 14034.4), (-12958.2, 14037.1),
    ]
    for mx_c, my_c in curve_mullions:
        if mx_c <= x_lim - 0.5 and my_c <= y_lim - 0.5:
            target_scope.box((mx_c - ox, my_c - oy, 0.5 * (z_base + z_top)), (0.14, 0.22, z_top - z_base), p["mullion_silver"])

    # Stepped curved crown parapet
    emit_poly(tower_poly, z_top, z_top + 1.45, p["terra_main"])
    emit_poly(tower_poly.buffer(0.12), z_top + 1.45, z_top + 1.68, p["terra_trim"])
    crown_west = Polygon(SHICHUANG_TOWER_OSM[:7] + [(-12966.0, 14056.0), (-12996.0, 14044.5)])
    emit_poly(crown_west, z_top + 1.68, z_top + 2.75, p["terra_main"])

    # Cylindrical Silver-Blue Glass Hinge Drum (`(-12951.2, 14036.2)`, `N01-SC-F` & `N01-SJ-R`!)
    hx, hy = -12951.2, 14036.2
    if hx + 3.4 <= x_lim and hy + 3.4 <= y_lim:
        target_scope.cylinder((hx - ox, hy - oy, z_base), (hx - ox, hy - oy, z_top + 2.1), 3.20, p["hinge_glass"], 18)
        for fi in range(n_upper + 1):
            hz = z_base + fi * fh
            target_scope.cylinder((hx - ox, hy - oy, hz - 0.07), (hx - ox, hy - oy, hz + 0.07), 3.26, p["mullion_silver"], 18)

    # Punched vertical brick pilasters along SE wing (`N01-SC-F` & `N01-SJ-R`!)
    x_s0, y_s0 = -12943.5, 14035.8
    x_s1, y_s1 = -12908.0, 14051.7
    wing_yaw = math.atan2(y_s1 - y_s0, x_s1 - x_s0)
    for k in range(9):
        t = k / 8.0
        wx_p = x_s0 + t * (x_s1 - x_s0)
        wy_p = y_s0 + t * (y_s1 - y_s0)
        if wx_p <= x_lim - 1.0 and wy_p <= y_lim - 1.0:
            target_scope.box((wx_p - ox, wy_p - oy, 0.5 * (z_base + z_top)), (1.28, 0.58, z_top - z_base), p["terra_main"], local_yaw=wing_yaw)

    # 3. 2-Story Bright White Entrance Podium (`w915791974`, `N01-SC-R` left-center!) & Granite Monument Stone
    podium_poly = Polygon(SHICHUANG_PODIUM_OSM)
    emit_poly(podium_poly, 0.14, 0.48, p["plinth"])
    emit_poly(podium_poly.buffer(-0.45), 0.48, 5.60, p["podium_glass"])
    emit_poly(podium_poly, 5.60, 8.85, p["podium_white"])
    emit_poly(podium_poly.buffer(0.12), 8.85, 9.08, p["mullion_silver"])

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
            target_scope.box((cx_p - ox, cy_p - oy, 3.05), (0.78, 0.78, 5.20), p["podium_white"])

    lx_s, ly_s = -12958.5, 14011.4
    if lx_s <= x_lim - 4.0 and ly_s <= y_lim - 2.0:
        sign_yaw = math.atan2(14022.95 - 14005.10, -12934.76 - (-12968.85))
        s_sc = target_scope.child((lx_s - ox, ly_s - oy, 0.0), sign_yaw)
        s_sc.box((0.0, -1.45, 3.95), (9.2, 2.6, 0.24), p["mullion_dark"])
        s_sc.text_3d("S", (3.6, -0.18, 7.25), 1.65, p["logo_blue"], local_yaw=0.0, bold=True, depth=0.08)
        s_sc.text_3d("实创", (6.1, -0.18, 7.45), 0.95, p["logo_red"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.07)
        s_sc.text_3d("STRONG", (6.1, -0.18, 6.58), 0.42, p["logo_red"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.05)

    # Low Landscape Granite Monument Wall (`实创大厦`, `(-12988.0, 14001.2)` in `N01-SC-R` center!)
    if -12988.0 <= x_lim - 3.0 and 14001.5 <= y_lim - 2.0:
        m_sc = target_scope.child((-12988.0 - ox, 14001.5 - oy, 0.14), math.radians(-22.0))
        m_sc.box((0.0, 0.0, 0.68), (5.4, 0.55, 1.36), p["monument_stone"])
        for fi_p in (-2.0, 0.0, 2.0):
            m_sc.cylinder((fi_p, 1.6, 0.0), (fi_p, 1.6, 10.5), 0.045, p["mullion_silver"], 8)

    return p
