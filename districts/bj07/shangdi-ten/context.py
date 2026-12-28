"""Preview-only 80 m margin surroundings for BJ07 H03 `shangdi-ten` (`[-14080, 14920, -12920, 16080]`)."""

from __future__ import annotations

from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.foliage import winter_street_tree
from street import ORIGIN, P10_0, T10, N10

CTX_BOX = sbox(-14079.0, 14921.0, -12921.0, 16079.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom).intersection(CTX_BOX)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("SD10_C_Asphalt", "#3b3e44", kind="asphalt", rough=0.84)
    apron = ir.mat("SD10_C_Apron", "#85827b", rough=0.84)
    bldg_dark = ir.mat("SD10_C_Dark", "#464b52", rough=0.66)
    bldg_grey = ir.mat("SD10_C_Grey", "#83888e", rough=0.68)
    bark = ir.mat("SD10_C_Bark", "#5e564c", rough=0.88)
    twig = ir.mat("SD10_C_Twig", "#706659", rough=0.84)

    west_band = sbox(-14079.0, 15450.0, -14000.02, 15750.0)
    east_band = sbox(-12999.98, 15600.0, -12921.0, 15950.0)

    # Continue Shangdi 10th St 78 m westward across X = -14000 with zero-overlap outer apron
    _emit_ctx(root, west_band, -0.22, -0.025, apron, west_band)
    sd10_w = LineString([(-14078.0, 15531.3), (-13999.5, 15555.5)]).buffer(10.5, cap_style=2)
    _emit_ctx(root, sd10_w, -0.06, 0.0, asphalt, west_band)
    _emit_ctx(root, west_band.difference(sd10_w.buffer(0.08)), -0.02, 0.145, apron, west_band)
    _emit_ctx(root, Polygon([(-14072.0, 15568.0), (-14005.0, 15586.0), (-14015.0, 15636.0), (-14075.0, 15618.0)]), 0.14, 34.0, bldg_dark, west_band)

    # Distant east G7 overpass horizon silhouette inside east band (`SD_02_axis` vanishing point!)
    _emit_ctx(root, east_band, -0.22, -0.025, apron, east_band)
    _emit_ctx(root, east_band, -0.02, 0.145, apron, east_band)
    _emit_ctx(root, Polygon([(-12995.0, 15810.0), (-12925.0, 15830.0), (-12925.0, 15868.0), (-12995.0, 15848.0)]), 0.14, 26.0, bldg_grey, east_band)

    for idx, s_w in enumerate((-160.0, -185.0)):
        wx_t = P10_0[0] + s_w * T10[0] + 12.1 * N10[0]
        wy_t = P10_0[1] + s_w * T10[1] + 12.1 * N10[1]
        if wx_t >= -14072.0:
            winter_street_tree(root.child((wx_t - ox, wy_t - oy, 0.15)), Random(63900 + idx), bark, twig, scale=0.96)
