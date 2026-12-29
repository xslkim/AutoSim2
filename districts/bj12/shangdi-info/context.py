"""Preview-only 80 m margin surroundings for BJ12 H01 `shangdi-info` (`[-14080, 12920, -12920, 14080]`).

BJ12 Single-Tile Preview & BD_010 H01-SJ East-Margin Upgrades (without modifying `shichuang_tower.py`):
  1. Fixes the isolated north blank white block in `Offset` & `Route_01` (`北端仅修单格预览遮挡和楼体背面`):
     - Replaces the solid un-windowed `31.8 m` `inno_poly` white extrusion (which buried its glass inside `buffer(-0.18)`)
       with floor-by-floor gridded curtain-wall glazing + white mullions & back closure, and adds the synchronized
       south-of-4th-St reddish-brown `上地科技综合楼` preview (`X <= -13003.0`, `0.000 m^2` overlap with `shichuang_tower.py`).
  2. Completes the `X in [-12999.98, -12921.0]` east half of the `BD_010 H01-SJ-F` & `H01-SJ-R` Shangdi 3rd St corridor:
     - North approach central white U-arch guardrail terminating at the 3rd St north zebra crosswalk (`Y = 13835.2`),
       3 northbound motor lanes + outer dark-red bicycle band, NE triangular grass island (`东北三角绿岛`) splitting
       the east auxiliary service branch `w174646979`, NE `中关村创业大厦` with white cylindrical glazed atrium (`圆筒中庭`),
       SE `11F` white gridded `信息大厦`, and east long-arm silver cantilever signal gantry.
     - South of Shangdi 3rd St (`Y = 13645..13815`): V-splayed west southbound (`w26139159`) and east northbound
       (`w161444976`) one-way carriageways enclosing the progressively widening central landscaped garden median
       (`宽阔园林绿带`) with inner white U-arch guardrail, winter trees/pines, and set-back west sidewalk stainless-steel
       glass bus waiting lightboxes (`靠西侧后退布置玻璃候车灯箱`).
  3. Calls the unmodified single-load `build_shichuang_complex_world` preview for single-tile renders.
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box as sbox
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


def _emit_ctx_banded_bldg(root, poly: Polygon, floors: int, wall_m: int, glass_m: int, trim_m: int, clip_geom, z_base: float = 3.8) -> None:
    if poly.is_empty:
        return
    _emit_ctx(root, poly, 0.14, 0.85, trim_m, clip_geom)
    _emit_ctx(root, poly.buffer(-0.20), 0.85, z_base - 0.35, glass_m, clip_geom)
    _emit_ctx(root, poly, z_base - 0.35, z_base, wall_m, clip_geom)
    fh = 3.55
    for fi in range(max(1, floors - 1)):
        zf = z_base + fi * fh
        _emit_ctx(root, poly, zf, zf + 0.95, wall_m, clip_geom)
        _emit_ctx(root, poly.buffer(-0.20), zf + 0.95, zf + fh - 0.20, glass_m, clip_geom)
        _emit_ctx(root, poly, zf + fh - 0.20, zf + fh, trim_m, clip_geom)
    zt = z_base + max(1, floors - 1) * fh
    _emit_ctx(root, poly.buffer(0.14), zt, zt + 0.55, trim_m, clip_geom)


def _ctx_white_arch_fence(root, pts: list[tuple[float, float]], fence_m: int, base_m: int) -> None:
    ox, oy, _ = ORIGIN
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 0.8:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.20)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-12999.95 <= px <= -12921.5 and 13640.0 <= py <= 14078.0):
                continue
            sc = root.child((px - ox, py - oy, 0.0), yaw)
            sc.box((0.0, 0.0, 0.032), (0.28, 0.34, 0.064), base_m)
            sc.box((0.0, 0.0, 0.48), (0.065, 0.065, 0.88), fence_m)
            if bi < nb:
                nx_p = x0 + (bi + 1) / nb * (x1 - x0)
                if -12999.95 <= nx_p <= -12921.5:
                    sc.box((0.5 * bl, 0.0, 0.84), (bl, 0.042, 0.045), fence_m)
                    sc.box((0.5 * bl, 0.0, 0.18), (bl, 0.040, 0.040), fence_m)
                    for ai in range(6):
                        ax = 0.14 + (ai + 0.5) * ((bl - 0.28) / 6.0)
                        sc.cylinder((ax, 0.0, 0.18), (ax, 0.0, 0.80), 0.015, fence_m, 5)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("SDI_C_Asphalt", "#393c41", kind="asphalt", rough=0.84)
    bike_red = ir.mat("SDI_C_BikeRed", "#6f3c37", kind="asphalt", rough=0.80)
    apron = ir.mat("SDI_C_Apron", "#88857e", rough=0.84)
    sidewalk_g = ir.mat("SDI_C_SidewalkGrey", "#98958e", rough=0.78)
    curb = ir.mat("SDI_C_Curb", "#908d86", rough=0.76)
    paint_w = ir.mat("SDI_C_WhiteLine", "#e6e3d8", kind="paint", rough=0.58)
    fence_w = ir.mat("SDI_C_FenceWhite", "#ecefeb", kind="paint", rough=0.33, metal=0.18)
    fence_b = ir.mat("SDI_C_FenceBase", "#27292c", rough=0.82)
    galv = ir.mat("SDI_C_Galv", "#a8afb7", kind="metal", rough=0.36, metal=0.66)
    pole_dark = ir.mat("SDI_C_PoleDark", "#363c42", kind="metal", rough=0.42, metal=0.50)
    sign_blue = ir.mat("SDI_C_SignBlue", "#1b59a8", kind="paint", rough=0.34)
    red_sig = ir.mat("SDI_C_RedSig", "#e02c24", rough=0.28, emit=1.0)
    hedge = ir.mat("SDI_C_Hedge", "#2f3d24", kind="leaf", rough=0.84)
    park_lawn = ir.mat("SDI_C_ParkLawn", "#686c4e", kind="leaf", rough=0.88)
    mesh_grn = ir.mat("SDI_C_MeshGreen", "#274a37", kind="metal", rough=0.48, metal=0.30)
    bark = ir.mat("SDI_C_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SDI_C_Twig", "#6e6355", rough=0.84)
    pine_mats = (
        ir.mat("SDI_C_Pine0", "#223426", kind="leaf", rough=0.82),
        ir.mat("SDI_C_Pine1", "#2e4432", kind="leaf", rough=0.79),
        ir.mat("SDI_C_Pine2", "#3b563d", kind="leaf", rough=0.76),
    )
    inno_white = ir.mat("SDI_C_InnoWhite", "#e4e2db", rough=0.62)
    tech_brick = ir.mat("SDI_C_TechBrick", "#8f5648", rough=0.68)
    bldg_beige = ir.mat("SDI_C_BldgBeige", "#c2baa9", rough=0.68)
    bldg_grey = ir.mat("SDI_C_BldgGrey", "#8d9297", rough=0.68)
    bldg_glass = ir.mat("SDI_C_BldgGlass", "#314757", kind="facade_glass", rough=0.08, metal=0.20)
    atrium_glass = ir.mat("SDI_C_AtriumGlass", "#436073", kind="glass", rough=0.07, metal=0.18)

    north_band = sbox(-13280.0, 14000.02, -12921.0, 14079.0)
    east_band = sbox(-12999.98, 13640.0, -12921.0, 14000.02)
    outer_region = north_band.union(east_band)

    # 1. Subgrade & Preview Roadways: 4th St North + 3rd St NE Auxiliary Split + South V-Splay (`BD_010 H01-SJ-F/R`!)
    _emit_ctx(root, sbox(-13260.0, 13642.0, -12921.0, 14079.0), -0.24, -0.022, apron, outer_region)

    dx_w_out, dx_w_in = -8.60 / W_COS, 5.00 / W_COS
    dx_e_in, dx_e_out = -5.00 / E_COS, 8.60 / E_COS
    # North of Shangdi 3rd St (`Y = 13815..14079`): continuous dual/central-fenced boulevard
    w_carr_n = Polygon([
        (x_west_center(13818.0) + dx_w_out, 13818.0),
        (x_west_center(13818.0) + dx_w_in, 13818.0),
        (x_west_center(14079.0) + dx_w_in, 14079.0),
        (x_west_center(14079.0) + dx_w_out, 14079.0),
    ])
    e_carr_n = Polygon([
        (x_east_center(13818.0) + dx_e_in, 13818.0),
        (x_east_center(13818.0) + dx_e_out, 13818.0),
        (x_east_center(14079.0) + dx_e_out, 14079.0),
        (x_east_center(14079.0) + dx_e_in, 14079.0),
    ])
    sd4_box = LineString([(-13225.0, 13993.8), (-13074.42, 14042.99), (-13057.21, 14049.50), (-12922.0, 14107.0)]).buffer(5.2, cap_style=2)
    junc_4th = Polygon([
        (x_west_center(14034.0) + dx_w_out, 14034.0),
        (x_east_center(14034.0) + dx_e_out, 14034.0),
        (x_east_center(14056.0) + dx_e_out, 14056.0),
        (x_west_center(14056.0) + dx_w_out, 14056.0),
    ])

    # Shangdi 3rd St east half + NE auxiliary service split `w174646979` (`BD_010 H01-SJ-F` left!)
    sd3_wb_e = LineString([(-13030.77, 13811.00), (-12979.04, 13827.78), (-12964.3, 13832.8), (-12921.5, 13846.0)]).buffer(6.0, cap_style=2)
    sd3_eb_e = LineString([(-13030.23, 13797.42), (-12974.71, 13815.07), (-12960.0, 13820.1), (-12921.5, 13832.5)]).buffer(6.0, cap_style=2)
    ne_service_branch = LineString([(-12921.5, 13851.0), (-12987.5, 13888.7)]).buffer(4.2, cap_style=2)
    junc_3rd_throat = sbox(-12992.0, 13810.0, -12952.0, 13835.0)

    # South of Shangdi 3rd St (`Y = 13645..13818`): V-SPLAYED East & West One-Way Carriageways (`BD_010 H01-SJ-R`!)
    # West SB carriageway (`w26139159` + `w174646988` west merge, heading ~173 deg / reverse 353 deg)
    vsplay_west_sb = unary_union([
        LineString([(-12975.5, 13816.0), (-12973.5, 13760.0), (-12968.0, 13645.0)]).buffer(5.4, cap_style=2, join_style=2),
        LineString([(-13002.0, 13784.2), (-12992.4, 13779.8), (-12973.5, 13760.0)]).buffer(5.0, cap_style=2, join_style=2),
    ])
    # East NB carriageway (`w161444976 -> w174646972`, splaying SSE toward `(-12921.5, 13688.0)`)
    vsplay_east_nb = LineString([(-12960.0, 13820.1), (-12942.3, 13768.0), (-12921.5, 13688.0)]).buffer(5.4, cap_style=2, join_style=2)

    # NE Triangular Grass Island (`东北三角绿岛`, `H01-SJ-F` left!) & V-Splayed Wide Central Garden Median (`宽阔园林绿带`, `H01-SJ-R` right!)
    ne_tri_island = Polygon([(-12985.0, 13885.5), (-12961.5, 13835.5), (-12922.0, 13848.0)]).difference(
        unary_union([e_carr_n.buffer(0.3), sd3_wb_e.buffer(0.4), ne_service_branch.buffer(0.4)])
    )
    south_v_garden_median = Polygon([
        (-12968.5, 13811.0), (-12961.5, 13813.0), (-12947.5, 13766.0),
        (-12924.0, 13680.0), (-12962.0, 13646.0), (-12967.8, 13758.0),
    ]).difference(unary_union([vsplay_west_sb.buffer(0.35), vsplay_east_nb.buffer(0.35), sd3_eb_e.buffer(0.35)]))

    ctx_roads = unary_union([
        w_carr_n, e_carr_n, sd4_box, junc_4th,
        sd3_wb_e, sd3_eb_e, ne_service_branch, junc_3rd_throat,
        vsplay_west_sb, vsplay_east_nb,
    ]).difference(ne_tri_island).difference(south_v_garden_median)
    _emit_ctx(root, ctx_roads, -0.06, 0.0, asphalt, outer_region)

    # Northbound outer dark-red bicycle band continuing down to Shangdi 3rd St north crosswalk (`H01-SJ-F`!)
    e_bike_ctx = Polygon([
        (x_east_center(13835.0) + 5.86 / E_COS, 13835.0),
        (x_east_center(13835.0) + 8.54 / E_COS, 13835.0),
        (x_east_center(13942.0) + 8.54 / E_COS, 13942.0),
        (x_east_center(13942.0) + 5.86 / E_COS, 13942.0),
    ]).intersection(ctx_roads)
    _emit_ctx_paint(root, e_bike_ctx, 0.0022, bike_red, east_band)

    # Wide west sidewalk along V-splayed southbound carriageway (`H01-SJ-R` left!) & surrounding aprons
    west_v_sidewalk = LineString([(-12981.5, 13776.0), (-12981.0, 13740.0), (-12976.0, 13655.0)]).buffer(3.2, cap_style=2).difference(ctx_roads.buffer(0.06))
    _emit_ctx(root, west_v_sidewalk, -0.02, 0.150, sidewalk_g, east_band)
    _emit_ctx(
        root,
        sbox(-13260.0, 13642.0, -12921.0, 14079.0).difference(ctx_roads.buffer(0.06)).difference(ne_tri_island).difference(south_v_garden_median).difference(west_v_sidewalk),
        -0.02, 0.145, apron, outer_region,
    )

    # Emit NE Triangular Grass Island (`东北三角绿岛`) & South V-Splayed Wide Garden Median (`宽阔园林绿带`)
    for isl_g in (ne_tri_island, south_v_garden_median):
        _emit_ctx(root, isl_g, -0.02, 0.165, curb, east_band)
        _emit_ctx(root, isl_g.buffer(-0.35), 0.165, 0.22, park_lawn, east_band)

    # Central White U-Arch Guardrails:
    # (a) North approach (`Y = 13895 -> 13835.2`) terminating cleanly at Shangdi 3rd St north crosswalk (`H01-SJ-F`!)
    _ctx_white_arch_fence(
        root,
        [(x_west_center(13895.0) + dx_w_in + 0.45, 13895.0), (x_west_center(13835.2) + dx_w_in + 0.45, 13835.2)],
        fence_w, fence_b,
    )
    # (b) South of 3rd St (`Y = 13808 -> 13660`) bordering the wide central garden median (`H01-SJ-R` right!)
    _ctx_white_arch_fence(
        root,
        [(-12969.2, 13808.0), (-12968.2, 13758.0), (-12962.6, 13655.0)],
        fence_w, fence_b,
    )

    # Shangdi 3rd St North Zebra Crosswalk (`Y = 13831..13834.6`), Stop Lines & Lane Markings (`H01-SJ-F/R`)
    for kz_3n in range(-7, 8):
        cx_n = -12972.0 + kz_3n * 1.55
        _emit_ctx_paint(root, sbox(cx_n - 0.30, 13831.0, cx_n + 0.30, 13834.5), 0.0036, paint_w, east_band)
    for kz_4 in range(-5, 6):
        zx = 0.5 * (x_west_center(14036.0) + x_east_center(14036.0)) + kz_4 * 1.8
        if -13095.0 <= zx <= -13035.0:
            _emit_ctx_paint(root, sbox(zx - 0.30, 14034.2, zx + 0.30, 14038.4), 0.0036, paint_w, north_band)

    for my0, my1 in ((14000.02, 14034.0), (14056.0, 14078.5)):
        mp = Polygon([
            (x_west_center(my0) + dx_w_in, my0), (x_east_center(my0) + dx_e_in, my0),
            (x_east_center(my1) + dx_e_in, my1), (x_west_center(my1) + dx_w_in, my1),
        ])
        _emit_ctx(root, mp, -0.02, 0.18, curb, north_band)
        _emit_ctx(root, mp.buffer(-0.35), 0.18, 0.86, hedge, north_band)

    sd4_n_wall = LineString([(-13054.0, 14060.2), (-12995.0, 14085.3)]).buffer(0.20, cap_style=2)
    _emit_ctx(root, sd4_n_wall, 0.14, 0.56, curb, north_band)
    _emit_ctx(root, sd4_n_wall, 0.56, 1.85, mesh_grn, north_band)

    # Set-back glass bus waiting lightbox on V-splay west sidewalk (`-12981.2, 13756.0`, `H01-SJ-R` foreground left!)
    lb_sc = root.child((-12981.2 - ox, 13756.0 - oy, 0.15), math.radians(-82.0))
    for sx_p in (-1.5, 1.5):
        lb_sc.cylinder((sx_p, 0.0, 0.0), (sx_p, 0.0, 2.32), 0.085, galv, 10)
    lb_sc.box((0.0, 0.0, 1.42), (2.88, 0.22, 1.52), sign_blue)
    lb_sc.box((0.0, 0.0, 1.42), (2.72, 0.25, 1.36), paint_w)

    # East long-arm cantilever traffic signal gantry at Shangdi 3rd St (`-12954.5, 13836.5`, `H01-SJ-F`!)
    e_sig = root.child((-12954.5 - ox, 13836.5 - oy, 0.15), math.radians(204.0))
    e_sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.8), 0.16, galv, 10)
    e_sig.beam((0.0, 0.0, 6.45), (10.2, 0.0, 6.48), 0.16, 0.16, galv)
    for xs_h in (4.5, 7.2, 9.5):
        e_sig.box((xs_h, 0.10, 6.18), (0.98, 0.18, 0.32), pole_dark)
        e_sig.cylinder((xs_h, 0.22, 6.18), (xs_h, 0.25, 6.18), 0.10, red_sig, 8)

    sig_wx = x_west_center(14028.0) - 9.2 / W_COS
    sig = root.child((sig_wx - ox, 14028.0 - oy, 0.15), math.radians(24.0))
    sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.3), 0.14, galv, 10)
    sig.beam((0.0, 0.0, 6.05), (8.2, 0.0, 6.05), 0.14, 0.14, galv)

    # Trees in North preview, NE Triangular Grass Island & South V-Splay Garden Median!
    for idx, (wx_t, wy_t) in enumerate((
        (x_west_center(14008.0) - 9.55 / W_COS, 14008.0),
        (x_west_center(14020.0) - 9.55 / W_COS, 14020.0),
        (x_west_center(14060.0) - 9.55 / W_COS, 14060.0),
        (-12972.0, 13866.0), (-12961.0, 13848.0), (-12946.0, 13850.0),
        (-12963.0, 13788.0), (-12958.0, 13756.0), (-12954.0, 13724.0),
        (-12981.5, 13768.0), (-12981.0, 13736.0),
    )):
        winter_street_tree(root.child((wx_t - ox, wy_t - oy, 0.16)), Random(61800 + idx), bark, twig, scale=0.98)
    for idx, (wx_p, wy_p) in enumerate((
        (-12994.0, 13962.0), (-12988.0, 13968.0), (-13050.0, 14014.0), (-13056.0, 14026.0),
        (-12956.0, 13772.0), (-12948.0, 13740.0), (-12944.0, 13708.0),
    )):
        evergreen_cypress(root.child((wx_p - ox, wy_p - oy, 0.18)), Random(61830 + idx), bark, pine_mats, height=7.8, radius=1.65)

    # 2. TRUE-COORDINATE SHICHUANG TOWER (`w283044146` + `w915791974`, unmodified single-load constructor!)
    build_shichuang_complex_world(
        ir,
        root,
        scope_origin_xy=(ox, oy),
        clip_x_max=-12921.2,
        clip_y_max=14078.8,
    )

    # 3. Fixed North Preview Buildings (`Offset` & `Route_01`: NO isolated blank white pillar!):
    # (a) Synchronized H02 south-of-4th-St reddish-brown `上地科技综合楼` (`X <= -13003.0`, zero overlap with Shichuang!)
    h02_south_tech = Polygon([
        (-13041.0, 14034.5), (-13022.5, 14004.0), (-13003.2, 14004.0),
        (-13003.2, 14056.0), (-13016.0, 14058.5),
    ]).difference(ctx_roads.buffer(3.2))
    _emit_ctx_banded_bldg(root, h02_south_tech, 7, tech_brick, bldg_glass, curb, north_band, z_base=4.2)

    # (b) Floor-sliced gridded curtain-wall `inno` south facade (`Y = 14070..14078.6`, real glass & mullions, NOT a blank white box!)
    inno_yaw = math.radians(23.1)
    ca, sa = math.cos(inno_yaw), math.sin(inno_yaw)
    inno_poly = Polygon([
        (-13037.5 + sx * ca - sy * sa, 14087.5 + sx * sa + sy * ca)
        for sx, sy in ((-14.0, -5.2), (14.0, -5.2), (14.0, 5.2), (-14.0, 5.2))
    ]).intersection(sbox(-13080.0, 14068.0, -13000.5, 14078.6))
    _emit_ctx_banded_bldg(root, inno_poly, 8, inno_white, bldg_glass, curb, north_band, z_base=4.0)

    nw_bldg = Polygon([(-13212.50, 14022.80), (-13112.0, 14056.0), (-13122.0, 14078.2), (-13228.0, 14076.0)])
    _emit_ctx_banded_bldg(root, nw_bldg, 6, bldg_grey, bldg_glass, inno_white, north_band, z_base=4.0)

    # 4. East-Band Shangdi 3rd St Corner Landmarks (`BD_010 H01-SJ-F` & `H01-SJ-R`):
    # (a) NE Corner `中关村创业大厦` (`w283044073` + cylindrical glazed atrium `圆筒中庭` `w915791972/973`!)
    chuangye = Polygon([(-12967.80, 13920.20), (-12921.5, 13899.5), (-12921.5, 13940.0), (-12950.76, 13926.39)]).difference(ctx_roads.buffer(3.2))
    _emit_ctx_banded_bldg(root, chuangye, 8, inno_white, bldg_glass, curb, east_band, z_base=4.2)
    # Iconic white-ringed cylindrical glazed atrium & rooftop drum (`圆筒中庭`, `H01-SJ-F` left-center!)
    cyl_atrium = Point(-12941.5, 13934.0).buffer(10.2, quad_segs=14).intersection(sbox(-12999.5, 13880.0, -12921.4, 13960.0))
    _emit_ctx(root, cyl_atrium, 0.14, 29.8, atrium_glass, east_band)
    for z_ring in (0.14, 4.2, 8.0, 11.8, 15.6, 19.4, 23.2, 27.0, 29.5):
        _emit_ctx(root, cyl_atrium.buffer(0.18), z_ring, z_ring + 0.55, inno_white, east_band)
    _emit_ctx(root, Point(-12941.5, 13934.0).buffer(6.8, quad_segs=12), 29.8, 32.6, bldg_beige, east_band)

    # (b) SE Corner `信息大厦` (`11F` white gridded high-rise office tower, `H01-SJ-F` center-left & `H01-SJ-R` right!)
    xinxi_plaza = Polygon([
        (-12944.0, 13808.0), (-12921.4, 13815.0), (-12921.4, 13736.0), (-12932.0, 13740.0),
    ]).difference(ctx_roads.buffer(3.8))
    _emit_ctx_banded_bldg(root, xinxi_plaza, 11, inno_white, bldg_glass, curb, east_band, z_base=4.4)
