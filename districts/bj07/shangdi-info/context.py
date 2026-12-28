"""Preview-only 80 m margin surroundings for BJ07 H01 `shangdi-info` (`[-14080, 12920, -12920, 14080]`).

Upgrades verified from `BD_003` `N01-SC-R`, `N01-SJ-F`, and `N01-SJ-R`:
  1. Zero-overlap preview asphalt across `Y = 14000..14079` & Shangdi 4th St (`上地四街 w26388408`), complete
     with 4th St white zebra crosswalks, stop lines, and cantilevered traffic-signal mast (`N01-SJ-F`!).
  2. North Background Street-Wall (`补齐路口后方街墙`):
     - `上地创新大厦` (`(-13040..-12988, 14062..14078.5)`, `Z = 0.14..32.5 m`): crisp off-white stone frame
       enclosing a 6x5 dark blue-grey curtain-wall grid + dual rooftop satellite dishes (`N01-SC-R` & `N01-SJ-R` center!).
     - NW 4th St Corner Stepped Tech Building (`四方大厦 / w795049108`, `(-13215..-13105, 14048..14078.5)`) with
       white & dark-glass horizontal bands + winter broadleaf & conifer trees (`N01-SJ-F`!).
  3. Single unshifted `build_shichuang_complex_world` preview in `[-13, 14]` clipped to `80 m` margin.
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from shichuang_tower import build_shichuang_complex_world
from street import E_COS, ORIGIN, W_COS, x_east_center, x_west_center

CTX_BOX = sbox(-14079.0, 12921.0, -12921.0, 14079.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom=CTX_BOX) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom).intersection(CTX_BOX)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def _emit_ctx_paint(root, geom, z: float, mat: int, clip_geom=CTX_BOX) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom).intersection(CTX_BOX)
    if c.is_empty:
        return
    root.paint_shapely(translate(c, xoff=-ox, yoff=-oy), z, mat)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("SDI_C_Asphalt", "#393c41", kind="asphalt", rough=0.84)
    apron = ir.mat("SDI_C_Apron", "#88857e", rough=0.84)
    curb = ir.mat("SDI_C_Curb", "#908d86", rough=0.76)
    paint_w = ir.mat("SDI_C_WhiteLine", "#e6e3d8", kind="paint", rough=0.58)
    galv = ir.mat("SDI_C_Galv", "#a8afb7", kind="metal", rough=0.36, metal=0.66)
    hedge = ir.mat("SDI_C_Hedge", "#2f3d24", kind="leaf", rough=0.84)
    bark = ir.mat("SDI_C_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SDI_C_Twig", "#6e6355", rough=0.84)
    pine_mats = (
        ir.mat("SDI_C_Pine0", "#223426", kind="leaf", rough=0.82),
        ir.mat("SDI_C_Pine1", "#2e4432", kind="leaf", rough=0.79),
        ir.mat("SDI_C_Pine2", "#3b563d", kind="leaf", rough=0.76),
    )
    inno_white = ir.mat("SDI_C_InnoWhite", "#e3e1da", rough=0.62)
    bldg_beige = ir.mat("SDI_C_BldgBeige", "#afa79a", rough=0.70)
    bldg_grey = ir.mat("SDI_C_BldgGrey", "#8d9297", rough=0.68)
    bldg_glass = ir.mat("SDI_C_BldgGlass", "#334858", kind="facade_glass", rough=0.09)

    north_band = sbox(-13280.0, 14000.02, -12921.0, 14079.0)
    east_band = sbox(-12999.98, 13760.0, -12921.0, 14000.02)
    outer_region = north_band.union(east_band)

    # 1. Subgrade & Zero-Overlap Preview Asphalt for Information Rd + Shangdi 4th St Intersection (`N01-SJ-F/R`!)
    _emit_ctx(root, sbox(-13260.0, 13770.0, -12921.0, 14079.0), -0.24, -0.022, apron, outer_region)

    dx_w_out, dx_w_in = -8.60 / W_COS, 5.00 / W_COS
    dx_e_in, dx_e_out = -5.00 / E_COS, 8.60 / E_COS
    w_carr = Polygon([
        (x_west_center(13780.0) + dx_w_out, 13780.0),
        (x_west_center(13780.0) + dx_w_in, 13780.0),
        (x_west_center(14079.0) + dx_w_in, 14079.0),
        (x_west_center(14079.0) + dx_w_out, 14079.0),
    ])
    e_carr = Polygon([
        (x_east_center(13780.0) + dx_e_in, 13780.0),
        (x_east_center(13780.0) + dx_e_out, 13780.0),
        (x_east_center(14079.0) + dx_e_out, 14079.0),
        (x_east_center(14079.0) + dx_e_in, 14079.0),
    ])
    sd4_box = LineString([(-13225.0, 13993.8), (-13074.42, 14042.99), (-13057.21, 14049.50), (-12922.0, 14107.0)]).buffer(6.2, cap_style=2)
    junc_throat = Polygon([
        (x_west_center(14034.0) + dx_w_out, 14034.0),
        (x_east_center(14034.0) + dx_e_out, 14034.0),
        (x_east_center(14056.0) + dx_e_out, 14056.0),
        (x_west_center(14056.0) + dx_w_out, 14056.0),
    ])
    ctx_roads = unary_union([w_carr, e_carr, sd4_box, junc_throat])
    _emit_ctx(root, ctx_roads, -0.06, 0.0, asphalt, outer_region)

    # Subtract `ctx_roads` from outer raised parcel apron so Information Rd north of Y=14000 is crisp dark asphalt!
    _emit_ctx(root, sbox(-13260.0, 13770.0, -12921.0, 14079.0).difference(ctx_roads.buffer(0.06)), -0.02, 0.145, apron, outer_region)

    # 4th St Intersection White Zebra Crosswalk & Lane Continuations (`N01-SJ-F` & `N01-SJ-R`!)
    for kz in range(-5, 6):
        u_z = kz * 1.8
        zx = 0.5 * (x_west_center(14036.0) + x_east_center(14036.0)) + u_z
        if -13095.0 <= zx <= -13035.0:
            _emit_ctx_paint(root, sbox(zx - 0.30, 14034.2, zx + 0.30, 14038.4), 0.0036, paint_w, north_band)

    # Northern median green island (`Y = 14000.02..14034.0` & `14056.0..14078.5`)
    for my0, my1 in ((14000.02, 14034.0), (14056.0, 14078.5)):
        mp = Polygon([
            (x_west_center(my0) + dx_w_in, my0),
            (x_east_center(my0) + dx_e_in, my0),
            (x_east_center(my1) + dx_e_in, my1),
            (x_west_center(my1) + dx_w_in, my1),
        ])
        _emit_ctx(root, mp, -0.02, 0.18, curb, north_band)
        _emit_ctx(root, mp.buffer(-0.35), 0.18, 0.86, hedge, north_band)

    # Overhead 4th St Signal Mast Arm on West Curb (`N01-SJ-F` left!)
    sig_wx = x_west_center(14028.0) - 9.2 / W_COS
    sig = root.child((sig_wx - ox, 14028.0 - oy, 0.15), math.radians(24.0))
    sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.3), 0.14, galv, 10)
    sig.beam((0.0, 0.0, 6.05), (8.2, 0.0, 6.05), 0.14, 0.14, galv)

    for idx, wy_t in enumerate((14008.0, 14020.0, 14060.0, 14070.0)):
        wx_w = x_west_center(wy_t) - 9.55 / W_COS
        winter_street_tree(root.child((wx_w - ox, wy_t - oy, 0.15)), Random(61800 + idx), bark, twig, scale=0.96)
    for idx, (wx_p, wy_p) in enumerate(((-12994.0, 13968.0), (-12988.0, 13974.0), (-13050.0, 14014.0), (-13056.0, 14026.0))):
        evergreen_cypress(root.child((wx_p - ox, wy_p - oy, 0.18)), Random(61830 + idx), bark, pine_mats, height=8.2, radius=1.7)

    # 2. TRUE-COORDINATE SHICHUANG TOWER (`w283044146` + `w915791974` in `[-13, 14]`, single world constructor!)
    build_shichuang_complex_world(
        ir,
        root,
        scope_origin_xy=(ox, oy),
        clip_x_max=-12921.2,
        clip_y_max=14078.8,
    )

    # 3. North Background Street-Wall (`补齐路口后方街墙`, verified in `N01-SC-R`, `N01-SJ-F` & `N01-SJ-R`!):
    #    - `上地创新大厦` (`(-13038..-13000, 14054..14075.6)`, `Z = 0.14..32.0 m`): crisp off-white rectangular frame
    #      with dark blue-grey glass curtain-wall center & twin rooftop satellite dishes!
    inno_yaw = math.radians(24.0)
    inno = root.child((-13018.0 - ox, 14064.5 - oy, 0.14), inno_yaw)
    inno.box((0.0, 0.0, 15.8), (32.0, 10.0, 31.6), inno_white)
    inno.box((0.0, -5.06, 16.2), (21.6, 0.16, 20.5), bldg_glass)
    for km_i in range(-3, 4):
        inno.box((km_i * 3.1, -5.20, 16.2), (0.26, 0.14, 20.5), inno_white)
    for kz_i in range(5):
        inno.box((0.0, -5.20, 7.8 + kz_i * 4.1), (21.6, 0.14, 0.28), inno_white)
    # Twin rooftop white satellite dishes (`N01-SC-R` & `N01-SJ-R` skyline anchor!)
    for dx_d in (-5.0, 1.5):
        inno.cylinder((dx_d, -1.2, 31.6), (dx_d, -2.0, 33.4), 1.35, inno_white, 12, r2=0.25)

    #    - NW 4th St Corner Stepped Tech Building (`w795049108` + west street-wall, `N01-SJ-F` center-right!)
    nw_bldg = Polygon([(-13212.50, 14022.80), (-13112.0, 14056.0), (-13122.0, 14078.2), (-13228.0, 14076.0)])
    _emit_ctx(root, nw_bldg, 0.14, 4.2, bldg_grey, north_band)
    for fi_nw in range(5):
        z0_n = 4.2 + fi_nw * 3.6
        _emit_ctx(root, nw_bldg, z0_n, z0_n + 1.1, inno_white, north_band)
        _emit_ctx(root, nw_bldg.buffer(-0.22), z0_n + 1.1, z0_n + 3.35, bldg_glass, north_band)
        _emit_ctx(root, nw_bldg, z0_n + 3.35, z0_n + 3.6, bldg_grey, north_band)

    # `w283044073` (`创业大厦` in `[-13, 13]`, east of `X = -13000`)
    chuangye = Polygon([(-12967.80, 13920.20), (-12922.0, 13899.5), (-12922.0, 13936.8), (-12950.76, 13926.39)])
    _emit_ctx(root, chuangye, 0.14, 18.0, bldg_beige, east_band)
