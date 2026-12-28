"""Preview-only 80 m margin surroundings for BJ06 H01 `shangdi-info` (`[-14080, 12920, -12920, 14080]`).

Responsibilities:
  1. Preview Shichuang Tower (`w283044146` + `w915791974`) at its **exact unshifted real-world coordinates**
     in neighbor cell `[-13, 14]` via `build_shichuang_complex_world(..., clip_x_max=-12921.0, clip_y_max=14079.0)`.
     When Agent 1 performs the H01+H02+`[-13,14]` joint merge, `context` is disabled (`禁用原 context`) and
     `build_shichuang_complex_world` is loaded ONCE without clipping — zero shifting, zero duplication!
  2. Continue Information Rd (`信息路`) dual carriageway, central median green island, sidewalks & winter trees
     north across `Y = 14000` to `Y = 14078.5` (including Shangdi 4th St `w26388408` mouth) AND southeast across
     `X = -13000` to `X = -12921.0` so `Ref_SD_01_axis` & `Ref_SD_01_facade` (`30.1 m` from `X = -13000`,
     `65.6 m` from `Y = 14000`) achieve 100% 76 m ground-ray coverage (`0` misses).
"""

from __future__ import annotations

from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from shichuang_tower import build_shichuang_complex_world
from street import E_COS, ORIGIN, W_COS, x_east_center, x_west_center

CTX_BOX = sbox(-14079.0, 12921.0, -12921.0, 14079.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom=CTX_BOX) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom)
    if c.is_empty:
        return
    loc = translate(c, xoff=-ox, yoff=-oy)
    root.extrude_shapely(loc, z0, z1, wall_mat=mat, top_mat=mat)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("SDI_C_Asphalt", "#484b50", kind="asphalt", rough=0.84)
    apron = ir.mat("SDI_C_Apron", "#838079", rough=0.84)
    curb = ir.mat("SDI_C_Curb", "#908d86", rough=0.76)
    hedge = ir.mat("SDI_C_Hedge", "#2f3d24", kind="leaf", rough=0.84)
    bark = ir.mat("SDI_C_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SDI_C_Twig", "#6e6355", rough=0.84)
    pine_mats = (
        ir.mat("SDI_C_Pine0", "#1f3023", kind="leaf", rough=0.82),
        ir.mat("SDI_C_Pine1", "#2b402e", kind="leaf", rough=0.79),
        ir.mat("SDI_C_Pine2", "#385139", kind="leaf", rough=0.76),
    )
    bldg_beige = ir.mat("SDI_C_BldgBeige", "#afa79a", rough=0.70)
    bldg_grey = ir.mat("SDI_C_BldgGrey", "#8d9297", rough=0.68)
    bldg_glass = ir.mat("SDI_C_BldgGlass", "#394d5c", kind="facade_glass", rough=0.10)

    # Outer strips strictly OUTSIDE core tile `[-14000, 13000, -13000, 14000]` to prevent any core overlap/z-fighting
    north_band = sbox(-13280.0, 14000.02, -12921.0, 14079.0)
    east_band = sbox(-12999.98, 13760.0, -12921.0, 14000.02)
    outer_region = north_band.union(east_band)

    # 1. Ground Apron across North (`Y in [14000, 14079]`) & East (`X in [-13000, -12921]`) 80 m margins
    _emit_ctx(root, sbox(-13260.0, 13770.0, -12921.0, 14079.0), -0.18, -0.02, apron, outer_region)
    _emit_ctx(root, sbox(-13260.0, 13770.0, -12921.0, 14079.0), -0.02, 0.14, apron,
              outer_region.difference(
                  Polygon([
                      (x_west_center(13780.0) - 9.0 / W_COS, 13780.0),
                      (x_east_center(13780.0) + 9.0 / E_COS, 13780.0),
                      (x_east_center(14079.0) + 9.0 / E_COS, 14079.0),
                      (x_west_center(14079.0) - 9.0 / W_COS, 14079.0),
                  ])
              ))

    # 2. Seamless Information Rd Dual Carriageway Continuation (`Y = 13780..14079`) + Shangdi 4th St (`w26388408`)
    dx_w_out, dx_w_in = -8.60 / W_COS, 5.00 / W_COS
    dx_e_in, dx_e_out = -5.00 / E_COS, 8.60 / E_COS
    for xa0, xa1, xb0, xb1 in (
        (x_west_center(13780.0) + dx_w_out, x_west_center(13780.0) + dx_w_in,
         x_west_center(14079.0) + dx_w_out, x_west_center(14079.0) + dx_w_in),
        (x_east_center(13780.0) + dx_e_in, x_east_center(13780.0) + dx_e_out,
         x_east_center(14079.0) + dx_e_in, x_east_center(14079.0) + dx_e_out),
    ):
        _emit_ctx(root, Polygon([(xa0, 13780.0), (xa1, 13780.0), (xb1, 14079.0), (xb0, 14079.0)]), -0.06, 0.0, asphalt, outer_region)

    sd4_line = LineString([(-13220.0, 13995.6), (-13074.42, 14042.99), (-13057.21, 14049.50), (-12922.0, 14107.0)])
    _emit_ctx(root, sd4_line.buffer(5.5, cap_style=2), -0.05, 0.0, asphalt, north_band)

    # Northern continuation of median green island (`Y = 14000..14036` south of 4th St & `14056..14078` north of 4th St)
    for my0, my1 in ((14000.05, 14036.0), (14056.0, 14078.0)):
        mp = Polygon([
            (x_west_center(my0) + dx_w_in, my0),
            (x_east_center(my0) + dx_e_in, my0),
            (x_east_center(my1) + dx_e_in, my1),
            (x_west_center(my1) + dx_w_in, my1),
        ])
        _emit_ctx(root, mp, -0.02, 0.18, curb, north_band)
        _emit_ctx(root, mp.buffer(-0.35), 0.18, 0.88, hedge, north_band)

    for idx, wy_t in enumerate((14008.0, 14022.0, 14062.0)):
        wx_w = x_west_center(wy_t) - 9.55 / W_COS
        winter_street_tree(root.child((wx_w - ox, wy_t - oy, 0.15)), Random(61800 + idx), bark, twig, scale=0.90)
    for idx, (wx_p, wy_p) in enumerate(((-12994.0, 13968.0), (-12988.0, 13974.0), (-12995.0, 13986.0))):
        evergreen_cypress(root.child((wx_p - ox, wy_p - oy, 0.15)), Random(61830 + idx), bark, pine_mats, height=8.4, radius=1.75)

    # 3. TRUE-COORDINATE SHICHUANG TOWER (`w283044146` + `w915791974` in `[-13, 14]`, ZERO SHIFTING!)
    build_shichuang_complex_world(
        ir,
        root,
        scope_origin_xy=(ox, oy),
        clip_x_max=-12921.2,
        clip_y_max=14078.8,
    )

    # 4. Neighboring `[-14, 14]` & `[-13, 13]` Context Blocks at True OSM Footprints (clipped to 80 m margin)
    # `w795049108` NW of 4th St (`SD_01_axis` & `SD_01_facade` center-left background!)
    nw_bldg = Polygon([(-13233.37, 14070.34), (-13212.50, 14022.80), (-13145.15, 14052.10), (-13131.0, 14077.5)])
    _emit_ctx(root, nw_bldg, 0.14, 19.5, bldg_grey, north_band)
    _emit_ctx(root, nw_bldg.buffer(-0.25), 4.5, 18.0, bldg_glass, north_band)

    # `w283044073` (`创业大厦` in `[-13, 13]`, east of `X = -13000`)
    chuangye = Polygon([(-12967.80, 13920.20), (-12922.0, 13899.5), (-12922.0, 13936.8), (-12950.76, 13926.39)])
    _emit_ctx(root, chuangye, 0.14, 18.0, bldg_beige, east_band)
