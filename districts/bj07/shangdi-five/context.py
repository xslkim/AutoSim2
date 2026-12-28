"""Preview-only 80 m margin surroundings for BJ06 H02 `shangdi-five` (`[-14080, 13920, -12920, 15080]`)."""

from __future__ import annotations

from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.foliage import winter_street_tree
from street import E_COS, ORIGIN, P5_0, T5, N5, W_COS

CTX_BOX = sbox(-14079.0, 13921.0, -12921.0, 15079.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom).intersection(CTX_BOX)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("SD5_C_Asphalt", "#494c51", kind="asphalt", rough=0.84)
    apron = ir.mat("SD5_C_Apron", "#84817a", rough=0.84)
    bldg_beige = ir.mat("SD5_C_Beige", "#b3a99a", rough=0.70)
    bldg_red = ir.mat("SD5_C_Red", "#8e4f43", rough=0.75)
    bark = ir.mat("SD5_C_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SD5_C_Twig", "#6d6254", rough=0.84)

    south_band = sbox(-13260.0, 13921.0, -12921.0, 13999.98)
    east_band = sbox(-12999.98, 14000.0, -12921.0, 14560.0)
    north_band = sbox(-13620.0, 15000.02, -13360.0, 15079.0)
    outer = south_band.union(east_band).union(north_band)

    # 1. Outer Subgrade & Zero-Overlap Preview Asphalt Extensions (`SD_03_axis` far horizon & N/S Information Rd!)
    _emit_ctx(root, sbox(-13600.0, 13921.0, -12921.0, 15079.0), -0.22, -0.025, apron, outer)
    sd5_ext = LineString([(-13002.0, 14402.2), (-12921.5, 14438.8)]).buffer(5.3, cap_style=2)
    info_s = LineString([(-13020.0, 13922.0), (-13045.4, 14000.0)]).buffer(20.5, cap_style=2)
    info_n = LineString([(-13494.8, 15000.0), (-13529.0, 15078.0)]).buffer(20.0, cap_style=2)
    _emit_ctx(root, sd5_ext, -0.06, 0.0, asphalt, east_band)
    _emit_ctx(root, info_s, -0.06, 0.0, asphalt, south_band)
    _emit_ctx(root, info_n, -0.06, 0.0, asphalt, north_band)
    ctx_roads = sd5_ext.union(info_s).union(info_n)
    _emit_ctx(root, sbox(-13600.0, 13921.0, -12921.0, 15079.0).difference(ctx_roads.buffer(0.08)), -0.02, 0.14, apron, outer)

    # 3. East-of-Chuangye-Rd Campus Blocks (`w915670820` in `[-13, 14]`, framing `SD_03_axis` distant corridor!)
    _emit_ctx(root, Polygon([(-12998.0, 14375.0), (-12966.9, 14315.0), (-12922.0, 14335.0), (-12922.0, 14406.0)]), 0.14, 24.0, bldg_red, east_band)
    _emit_ctx(root, Polygon([(-12996.0, 14424.0), (-12922.0, 14456.0), (-12922.0, 14492.0), (-12996.0, 14462.0)]), 0.14, 21.0, bldg_beige, east_band)

    for idx, s_ext in enumerate((210.0, 232.0, 254.0)):
        wx_t = P5_0[0] + s_ext * T5[0] - 6.5 * N5[0]
        wy_t = P5_0[1] + s_ext * T5[1] - 6.5 * N5[1]
        if wx_t <= -12926.0:
            winter_street_tree(root.child((wx_t - ox, wy_t - oy, 0.15)), Random(62900 + idx), bark, twig, scale=0.95)
