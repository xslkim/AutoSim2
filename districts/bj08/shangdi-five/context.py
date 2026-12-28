"""Preview-only 80 m margin surroundings for BJ08 H02 `shangdi-five` (`[-14080, 13920, -12920, 15080]`).

Disabled during H02+H06 joint seam checks; provides clean single-package preview across `X = -13000..-12921`
matching the exact `sd4`, `chuangye`, and `sd5` oblique seam corridors and articulated neighbor R&D facades.
"""

from __future__ import annotations

from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.foliage import winter_street_tree
from street import CHUANGYE_EXT_LINE, N5E, ORIGIN, P5_1, SD4_EXT_LINE, SD5_EAST_EXT_LINE, T5E

CTX_BOX = sbox(-14079.0, 13921.0, -12921.0, 15079.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom).intersection(CTX_BOX)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("SD5_C_Asphalt", "#3c3f44", kind="asphalt", rough=0.84)
    apron = ir.mat("SD5_C_Apron", "#84817a", rough=0.84)
    bldg_beige = ir.mat("SD5_C_Beige", "#b3a99a", rough=0.70)
    bldg_terra = ir.mat("SD5_C_Terra", "#a66452", rough=0.72)
    bldg_glass = ir.mat("SD5_C_Glass", "#334650", kind="facade_glass", rough=0.09)
    trim = ir.mat("SD5_C_Trim", "#d8d1c3", rough=0.66)
    bark = ir.mat("SD5_C_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SD5_C_Twig", "#6d6254", rough=0.84)

    south_band = sbox(-13260.0, 13921.0, -12921.0, 13999.98)
    east_band = sbox(-12999.99, 14000.0, -12921.0, 14650.0)
    north_band = sbox(-13620.0, 15000.02, -13260.0, 15079.0)
    outer = south_band.union(east_band).union(north_band)

    # 1. Subgrade & Exact Continuation of `sd4`, `chuangye`, `sd5` + Information Rd N/S
    _emit_ctx(root, sbox(-13620.0, 13921.0, -12921.0, 15079.0), -0.22, -0.025, apron, outer)
    sd4_ext = SD4_EXT_LINE.buffer(5.20, cap_style=2)
    cy_ext = CHUANGYE_EXT_LINE.buffer(5.50, cap_style=2)
    sd5_ext = LineString([(-13045.188, 14383.074), (-12918.858, 14439.080), (-12901.2, 14447.05)]).buffer(5.20, cap_style=2)
    info_s = LineString([(-13020.0, 13922.0), (-13045.4, 14000.0)]).buffer(20.5, cap_style=2)
    info_n = LineString([(-13494.8, 15000.0), (-13529.0, 15078.0)]).buffer(20.0, cap_style=2)
    ctx_roads = unary_union([sd4_ext, cy_ext, sd5_ext, info_s, info_n])
    _emit_ctx(root, ctx_roads, -0.06, 0.0, asphalt, outer)
    _emit_ctx(root, sbox(-13620.0, 13921.0, -12921.0, 15079.0).difference(ctx_roads.buffer(0.08)), -0.02, 0.14, apron, outer)

    # 2. Fenestrated East Preview of `w915670820` & NE 5th St Block (no blank grey box!)
    for poly_c, nfl_c, col_c in (
        (Polygon([(-13005.21, 14372.73), (-12966.96, 14289.50), (-12922.0, 14310.0), (-12922.53, 14410.58)]), 8, bldg_terra),
        (Polygon([(-12999.9, 14410.8), (-12922.0, 14445.5), (-12922.0, 14482.0), (-12999.9, 14447.5)]), 6, bldg_beige),
    ):
        _emit_ctx(root, poly_c, 0.14, 3.8, col_c, east_band)
        for fi in range(nfl_c - 1):
            zf = 3.8 + fi * 3.5
            _emit_ctx(root, poly_c, zf, zf + 1.1, col_c, east_band)
            _emit_ctx(root, poly_c.buffer(-0.20), zf + 1.1, zf + 3.25, bldg_glass, east_band)
            _emit_ctx(root, poly_c, zf + 3.25, zf + 3.5, trim, east_band)

    for idx, se_ext in enumerate((56.0, 74.0, 92.0)):
        wx_t = P5_1[0] + se_ext * T5E[0] - 6.6 * N5E[0]
        wy_t = P5_1[1] + se_ext * T5E[1] - 6.6 * N5E[1]
        if wx_t <= -12926.0:
            winter_street_tree(root.child((wx_t - ox, wy_t - oy, 0.15)), Random(62900 + idx), bark, twig, scale=0.95)
