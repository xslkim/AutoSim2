"""Standalone single-load Shichuang Tower (`实创大厦`) cross-tile module & ownership proposal (`w283044146` + `w915791974`).

Cross-Tile Ownership & Non-Shifting Proposal (`BJ06-ports.md` & `BJ06.md`):
  - Registered cameras `SD_01_axis` & `SD_01_facade` stand in cell `[-14, 13]` at `(-13029.9, 13934.4)`.
  - True OSM building complex comprises:
      1. `w283044146` (`14.61°–46.26°` from camera): curved SW ribbon-window R&D tower + glazed cylindrical
         hinge + 10-story terracotta-red punched-window SE wing (`99.816%` in `[-13, 14]`, `0.184%` in `[-14, 14]`,
         `0.000%` in `[-14, 13]`; OSM `building:levels=6` conflicts with 10 physical floor bands in `SD_01_facade`).
      2. `w915791974` (`21.42°–47.05°` from camera): 2-story white horizontal podium with `S 实创` corporate sign
         & entrance canopy (`100.000%` in `[-13, 14]`, sharing curved boundary with `w283044146`).
  - Proposal: Assign single unique ownership of `build_shichuang_complex_world` to cell `[-13, 14]` (loaded ONCE
    by Agent 1 when merging `H01 + H02 + [-13, 14]` with `context` disabled). NEVER shift or duplicate into `[-14, 13]`
    or `[-14, 14]` `core`.
  - In H01 local preview, `context.py` calls `build_shichuang_complex_world(..., clip_x_max=-12921.0)` at its
    exact unshifted world coordinates within the permitted `80 m` preview read margin (`[-14080, 12920, -12920, 14080]`).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

# Exact OSM w283044146 footprint vertices in project ENU metres (from outputs/beijing_city/source.sqlite)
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

# Exact OSM w915791974 2F white podium footprint vertices in project ENU metres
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
        "terra_main": ir.mat(f"{prefix}TerraMain", "#b97360", rough=0.66),
        "terra_dark": ir.mat(f"{prefix}TerraDark", "#945646", rough=0.72),
        "terra_trim": ir.mat(f"{prefix}TerraTrim", "#cca08e", rough=0.62),
        "ribbon_glass": ir.mat(f"{prefix}RibbonGlass", "#4d677c", kind="facade_glass", rough=0.09, metal=0.18),
        "hinge_glass": ir.mat(f"{prefix}HingeGlass", "#5d7d96", kind="facade_glass", rough=0.07, metal=0.25),
        "mullion_silver": ir.mat(f"{prefix}MullionSilver", "#aeb5bc", kind="metal", rough=0.34, metal=0.58),
        "mullion_dark": ir.mat(f"{prefix}MullionDark", "#2d333b", kind="metal", rough=0.40, metal=0.48),
        "podium_white": ir.mat(f"{prefix}PodiumWhite", "#e4e5e2", rough=0.54),
        "podium_shadow": ir.mat(f"{prefix}PodiumShadow", "#8c9298", rough=0.64),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#394e5c", kind="facade_glass", rough=0.10),
        "logo_blue": ir.mat(f"{prefix}LogoBlue", "#1c6ab5", kind="paint", rough=0.36),
        "logo_red": ir.mat(f"{prefix}LogoRed", "#c6362c", kind="paint", rough=0.36),
        "plinth": ir.mat(f"{prefix}Plinth", "#5a5c60", rough=0.78),
    }


def _quad_seg(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    if math.hypot(x1 - x0, y1 - y0) < 0.08 or z1 <= z0:
        return
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def build_shichuang_complex_world(
    ir,
    target_scope,
    *,
    scope_origin_xy: tuple[float, float] = (0.0, 0.0),
    clip_x_max: float | None = None,
    clip_y_max: float | None = None,
) -> dict:
    """Build Shichuang Tower (`w283044146`) + 2F White Podium (`w915791974`) at exact unshifted ENU coordinates.

    When Agent 1 loads this in a world-space IR (`scope_origin_xy = (0.0, 0.0)`), leave `clip_x_max = None`.
    When H01 `context.py` previews it inside its `80 m` margin (`X <= -12920, Y <= 14080`), pass
    `scope_origin_xy = ORIGIN[:2]` and `clip_x_max = -12920.8, clip_y_max = 14079.2`.
    """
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

    # 1. 10-Story Curved Red-Terracotta Tower (`w283044146`, Z = 0.0 .. 37.8 m; 10 visible floor bands in SD_01_facade!)
    tower_poly = Polygon(SHICHUANG_TOWER_OSM)
    z_base = 8.40
    z_top = 36.40
    emit_poly(tower_poly, 0.0, z_base, p["terra_dark"])

    # Alternate terracotta spandrel bands & recessed ribbon-window bands across Floors 3..10 (8 upper stories + 2F base = 10F!)
    n_upper = 8
    fh = (z_top - z_base) / n_upper  # 3.50 m floor-to-floor
    inset_poly = tower_poly.buffer(-0.22)
    for fi in range(n_upper):
        zf0 = z_base + fi * fh
        z_sp1 = zf0 + 1.28
        z_gl1 = zf0 + fh - 0.16
        emit_poly(tower_poly, zf0, z_sp1, p["terra_main"])
        emit_poly(tower_poly, z_sp1 - 0.06, z_sp1 + 0.06, p["terra_trim"])
        emit_poly(inset_poly, z_sp1, z_gl1, p["ribbon_glass"])
        emit_poly(tower_poly, z_gl1, zf0 + fh, p["mullion_silver"])

    # Stepped curved crown parapet (`SD_01_axis` & `SD_01_facade` top!)
    emit_poly(tower_poly, z_top, z_top + 1.45, p["terra_main"])
    emit_poly(tower_poly.buffer(0.12), z_top + 1.45, z_top + 1.68, p["terra_trim"])
    crown_west = Polygon(SHICHUANG_TOWER_OSM[:7] + [(-12966.0, 14056.0), (-12996.0, 14044.5)])
    emit_poly(crown_west, z_top + 1.68, z_top + 2.75, p["terra_main"])

    # Vertical corner loggia balcony piers on left edge (`(-12998, 14030)`..`(-13001.4, 14043.4)`, SD_01_facade left!)
    for px, py in ((-12997.4, 14032.2), (-12999.4, 14038.8)):
        if px <= x_lim - 0.8 and py <= y_lim - 0.8:
            target_scope.box((px - ox, py - oy, 0.5 * (z_base + z_top)), (1.15, 1.15, z_top - z_base), p["terra_main"])

    # Iconic Vertical Cylindrical Silver-Blue Glass Hinge Drum (`(-12951.2, 14036.0)`, `SD_01_facade` center!)
    hx, hy = -12951.2, 14036.2
    if hx + 3.4 <= x_lim and hy + 3.4 <= y_lim:
        target_scope.cylinder((hx - ox, hy - oy, z_base), (hx - ox, hy - oy, z_top + 1.9), 3.15, p["hinge_glass"], 18)
        for fi in range(n_upper + 1):
            hz = z_base + fi * fh
            target_scope.cylinder((hx - ox, hy - oy, hz - 0.07), (hx - ox, hy - oy, hz + 0.07), 3.22, p["mullion_silver"], 18)

    # Punched vertical brick pilasters along the SE wing (`(-12945, 14035) -> (-12907, 14052)`, SD_01_facade right!)
    x_s0, y_s0 = -12943.5, 14035.8
    x_s1, y_s1 = -12908.0, 14051.7
    wing_yaw = math.atan2(y_s1 - y_s0, x_s1 - x_s0)
    for k in range(9):
        t = k / 8.0
        wx_p = x_s0 + t * (x_s1 - x_s0)
        wy_p = y_s0 + t * (y_s1 - y_s0)
        if wx_p <= x_lim - 1.0 and wy_p <= y_lim - 1.0:
            target_scope.box((wx_p - ox, wy_p - oy, 0.5 * (z_base + z_top)), (1.25, 0.55, z_top - z_base), p["terra_main"], local_yaw=wing_yaw)

    # 2. 2-Story White Entrance Podium (`w915791974`, Z = 0.0 .. 8.85 m, `S 实创 STRONG` logo in SD_01_facade!)
    podium_poly = Polygon(SHICHUANG_PODIUM_OSM)
    emit_poly(podium_poly, 0.0, 0.45, p["plinth"])
    emit_poly(podium_poly.buffer(-0.20), 0.45, 6.20, p["podium_glass"])
    emit_poly(podium_poly, 6.20, 8.85, p["podium_white"])
    emit_poly(podium_poly.buffer(0.10), 8.85, 9.06, p["mullion_silver"])

    # White 1F-2F vertical structural columns along the curved SW podium colonnade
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
            target_scope.box((cx_p - ox, cy_p - oy, 3.35), (0.68, 0.68, 5.85), p["podium_white"])
            target_scope.box((cx_p - ox, cy_p - oy, 3.45), (1.85, 0.45, 0.42), p["podium_white"])

    # Projecting entrance canopy & blue/red `S 实创` corporate emblem on white fascia (`(-12948.5, 14014.0)`)
    lx_s, ly_s = -12946.5, 14016.2
    if lx_s <= x_lim - 4.0 and ly_s <= y_lim - 2.0:
        sign_yaw = math.atan2(14022.95 - 14013.77, -12934.76 - (-12949.03))
        s_sc = target_scope.child((lx_s - ox, ly_s - oy, 0.0), sign_yaw)
        s_sc.box((-4.5, -1.35, 3.95), (7.6, 2.5, 0.24), p["mullion_dark"])
        s_sc.text_3d("S", (-1.8, -0.15, 7.55), 1.65, p["logo_blue"], local_yaw=0.0, bold=True, depth=0.08)
        s_sc.text_3d("实创", (0.7, -0.15, 7.75), 0.95, p["logo_red"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.07)
        s_sc.text_3d("STRONG", (0.7, -0.15, 6.88), 0.42, p["logo_red"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.05)

    return p
