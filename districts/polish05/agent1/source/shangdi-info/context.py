"""Polish 01 · shangdi-info · context. Derived from frozen BJ13, unchanged ENU frame."""
from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import Point, LineString, MultiPolygon, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree, hedge_fringe
from joint import build as build_shichuang_complex_world
from street import E_COS, ORIGIN, W_COS, x_east_center, x_west_center

CTX_BOX = sbox(-14079.0, 12921.0, -12921.0, 14079.0)


def _orient_ccw(geom):
    if geom.is_empty:
        return geom
    if isinstance(geom, Polygon):
        return orient(geom, sign=1.0)
    if isinstance(geom, MultiPolygon):
        return MultiPolygon([orient(g, sign=1.0) for g in geom.geoms if not g.is_empty])
    return geom


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom=CTX_BOX) -> None:
    ox, oy, _ = ORIGIN
    c = _orient_ccw(geom.intersection(clip_geom).intersection(CTX_BOX))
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
    east_clip = sbox(-12999.98, 13640.0, -12921.5, 14078.0)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        cl = LineString([(x0, y0), (x1, y1)]).intersection(east_clip)
        if cl.is_empty or cl.length < 0.4:
            continue
        c_pts = list(cl.coords)
        cx0, cy0 = c_pts[0]
        cx1, cy1 = c_pts[-1]
        seg = math.hypot(cx1 - cx0, cy1 - cy0)
        yaw = math.atan2(cy1 - cy0, cx1 - cx0)
        nb = max(1, int(round(seg / 2.15)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = cx0 + t * (cx1 - cx0), cy0 + t * (cy1 - cy0)
            sc = root.child((px - ox, py - oy, 0.0), yaw)
            sc.box((0.0, 0.0, 0.032), (0.28, 0.34, 0.064), base_m)
            sc.box((0.0, 0.0, 0.48), (0.075 if bi == nb else 0.065, 0.075 if bi == nb else 0.065, 0.90), fence_m)
            if bi < nb:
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
    inno_white = ir.mat("SDI_C_InnoWhite", "#e2e1da", rough=0.62)
    pav_light = ir.mat("SDI_C_PavilionLight", "#d8d8d2", rough=0.58)
    rear_slate = ir.mat("SDI_C_RearSlate", "#636b73", rough=0.74)
    rear_trim = ir.mat("SDI_C_RearTrim", "#7c838a", rough=0.70)
    bldg_grey = ir.mat("SDI_C_BldgGrey", "#868c92", rough=0.68)
    bldg_glass = ir.mat("SDI_C_BldgGlass", "#2c404e", kind="facade_glass", rough=0.08, metal=0.20)
    rear_glass = ir.mat("SDI_C_RearGlass", "#1f2e38", kind="facade_glass", rough=0.10, metal=0.16)

    north_band = sbox(-13280.0, 14000.0, -12921.0, 14079.0)
    east_band = sbox(-13000.0, 13640.0, -12921.0, 14000.0)
    outer_region = north_band.union(east_band)

    # 1. Subgrade & Preview Roadways: 4th St North + 3rd St NE Auxiliary Split + South V-Splay (`BD_010 H01-SJ-F/R`!)
    _emit_ctx(root, sbox(-13260.0, 13642.0, -12921.0, 14079.0), -0.24, -0.022, apron, outer_region)

    dx_w_out, dx_w_in = -8.60 / W_COS, 5.00 / W_COS
    dx_e_in, dx_e_out = -5.00 / E_COS, 8.60 / E_COS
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

    sd3_wb_e = LineString([(-13030.77, 13811.00), (-12979.04, 13827.78), (-12964.3, 13832.8), (-12921.5, 13846.0)]).buffer(6.0, cap_style=2)
    sd3_eb_e = LineString([(-13030.23, 13797.42), (-12974.71, 13815.07), (-12960.0, 13820.1), (-12921.5, 13832.5)]).buffer(6.0, cap_style=2)
    ne_service_branch = LineString([(-12921.5, 13851.0), (-12987.5, 13888.7)]).buffer(4.2, cap_style=2)
    junc_3rd_throat = sbox(-12992.0, 13810.0, -12952.0, 13835.0)

    vsplay_west_sb = unary_union([
        LineString([(-12975.5, 13816.0), (-12973.5, 13760.0), (-12968.0, 13645.0)]).buffer(5.4, cap_style=2, join_style=2),
        LineString([(-13002.0, 13784.2), (-12992.4, 13779.8), (-12973.5, 13760.0)]).buffer(5.0, cap_style=2, join_style=2),
    ])
    vsplay_east_nb = LineString([(-12960.0, 13820.1), (-12942.3, 13768.0), (-12921.5, 13688.0)]).buffer(5.4, cap_style=2, join_style=2)

    # NE Triangular Green Island (`东北绿岛`, `H01-SJ-F` left!) & South V-Splay Garden Median (`H01-SJ-R`)
    ne_tri_island = Polygon([(-12986.5, 13887.5), (-12961.0, 13835.5), (-12922.0, 13848.5)]).difference(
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

    # Three Northbound Motor Lanes + Outer Dark-Red Slow Lane (`三股北行加慢行带`) down to North Crosswalk `Y = 13835.2` (`H01-SJ-F`)!
    e_bike_ctx = Polygon([
        (x_east_center(13835.2) + 5.86 / E_COS, 13835.2),
        (x_east_center(13835.2) + 8.54 / E_COS, 13835.2),
        (x_east_center(13942.0) + 8.54 / E_COS, 13942.0),
        (x_east_center(13942.0) + 5.86 / E_COS, 13942.0),
    ]).intersection(ctx_roads)
    _emit_ctx_paint(root, e_bike_ctx, 0.0022, bike_red, east_band)

    for u_nb_edge in (-4.72, 5.80):
        ln_e = LineString([
            (x_east_center(13835.2) + u_nb_edge / E_COS, 13835.2),
            (x_east_center(13942.0) + u_nb_edge / E_COS, 13942.0),
        ]).buffer(0.08, cap_style=2)
        _emit_ctx_paint(root, ln_e, 0.0034, paint_w, east_band)
    for u_nb_div in (-1.40, 2.20):
        wy_k = 13838.0
        while wy_k < 13938.0:
            ln_d = LineString([
                (x_east_center(wy_k) + u_nb_div / E_COS, wy_k),
                (x_east_center(min(13940.0, wy_k + 4.0)) + u_nb_div / E_COS, min(13940.0, wy_k + 4.0)),
            ]).buffer(0.075, cap_style=2)
            _emit_ctx_paint(root, ln_d, 0.0034, paint_w, east_band)
            wy_k += 9.0

    west_v_sidewalk = LineString([(-12981.5, 13776.0), (-12981.0, 13740.0), (-12976.0, 13655.0)]).buffer(3.2, cap_style=2).difference(ctx_roads.buffer(0.06))
    _emit_ctx(root, west_v_sidewalk, -0.02, 0.150, sidewalk_g, east_band)
    _emit_ctx(
        root,
        sbox(-13260.0, 13642.0, -12921.0, 14079.0).difference(ctx_roads.buffer(0.06)).difference(ne_tri_island).difference(south_v_garden_median).difference(west_v_sidewalk),
        -0.02, 0.145, apron, outer_region,
    )

    for isl_g in (ne_tri_island, south_v_garden_median):
        _emit_ctx(root, isl_g, -0.02, 0.165, curb, east_band)
        _emit_ctx(root, isl_g.buffer(-0.35), 0.165, 0.24, park_lawn, east_band)
        _emit_ctx(root, isl_g.buffer(-1.10).difference(isl_g.buffer(-1.75)), 0.22, 0.76, hedge, east_band)

    # Central White U-Arch Guardrail terminating cleanly at the Shangdi 3rd St north zebra crosswalk `Y = 13835.2` (`白栏止于北斑马线`)!
    _ctx_white_arch_fence(
        root,
        [(x_west_center(13895.0) + dx_w_in + 0.45, 13895.0), (x_west_center(13835.2) + dx_w_in + 0.45, 13835.2)],
        fence_w, fence_b,
    )
    _ctx_white_arch_fence(
        root,
        [(-12969.2, 13808.0), (-12968.2, 13758.0), (-12962.6, 13655.0)],
        fence_w, fence_b,
    )

    # Shangdi 3rd St North Zebra Crosswalk (`Y = 13831.0..13834.6`) & SB/NB Stop Lines (`H01-SJ-F/R`)
    _emit_ctx_paint(root, LineString([(-12991.0, 13835.0), (-12971.0, 13835.0)]).buffer(0.16), 0.0036, paint_w, east_band)
    for kz_3n in range(-8, 9):
        cx_n = -12973.5 + kz_3n * 1.55
        _emit_ctx_paint(root, sbox(cx_n - 0.30, 13831.0, cx_n + 0.30, 13834.6).intersection(ctx_roads), 0.0036, paint_w, east_band)
    for kz_4 in range(-5, 6):
        zx = 0.5 * (x_west_center(14036.0) + x_east_center(14036.0)) + kz_4 * 1.8
        if -13095.0 <= zx <= -13035.0:
            _emit_ctx_paint(root, sbox(zx - 0.30, 14034.2, zx + 0.30, 14038.4), 0.0036, paint_w, north_band)

    for my0, my1 in ((14000.0, 14034.0), (14056.0, 14078.5)):
        mp = Polygon([
            (x_west_center(my0) + dx_w_in, my0), (x_east_center(my0) + dx_e_in, my0),
            (x_east_center(my1) + dx_e_in, my1), (x_west_center(my1) + dx_w_in, my1),
        ])
        _emit_ctx(root, mp, -0.02, 0.18, curb, north_band)
        _emit_ctx(root, mp.buffer(-0.35), 0.18, 0.86, hedge, north_band)

    sd4_n_wall = LineString([(-13054.0, 14060.2), (-12995.0, 14085.3)]).buffer(0.20, cap_style=2)
    _emit_ctx(root, sd4_n_wall, 0.14, 0.56, curb, north_band)
    _emit_ctx(root, sd4_n_wall, 0.56, 1.85, mesh_grn, north_band)

    lb_sc = root.child((-12981.2 - ox, 13756.0 - oy, 0.15), math.radians(-82.0))
    for sx_p in (-1.5, 1.5):
        lb_sc.cylinder((sx_p, 0.0, 0.0), (sx_p, 0.0, 2.32), 0.085, galv, 10)
    lb_sc.box((0.0, 0.0, 1.42), (2.88, 0.22, 1.52), sign_blue)
    lb_sc.box((0.0, 0.0, 1.42), (2.72, 0.25, 1.36), paint_w)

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

    for idx, (wx_t, wy_t) in enumerate((
        (x_west_center(14008.0) - 9.55 / W_COS, 14008.0),
        (x_west_center(14020.0) - 9.55 / W_COS, 14020.0),
        (x_west_center(14060.0) - 9.55 / W_COS, 14060.0),
        (-12974.0, 13868.0), (-12963.0, 13849.0), (-12946.0, 13850.0),
        (-12963.0, 13788.0), (-12958.0, 13756.0), (-12954.0, 13724.0),
        (-12981.5, 13768.0), (-12981.0, 13736.0),
    )):
        winter_street_tree(root.child((wx_t - ox, wy_t - oy, 0.16)), Random(61800 + idx), bark, twig, scale=0.98)
    for idx, (wx_p, wy_p) in enumerate((
        (-12994.0, 13962.0), (-12988.0, 13968.0), (-13050.0, 14014.0), (-13056.0, 14026.0),
        (-12969.0, 13858.0), (-12956.0, 13772.0), (-12948.0, 13740.0), (-12944.0, 13708.0),
    )):
        evergreen_cypress(root.child((wx_p - ox, wy_p - oy, 0.18)), Random(61830 + idx), bark, pine_mats, height=7.8, radius=1.65)

    # Standalone preview of the same design. Omitted entirely by the joined checker.
    build_shichuang_complex_world(
        ir,
        root,
        scope_origin_xy=(ox, oy),
        clip_x_max=-12921.2,
        clip_y_max=14078.8,
    )

    # 3. Calibrated Front-to-Back Relationship & Value Contrast around Shichuang Tower (`核实创弧面与后楼前后关系`):
    # Four-view agreement SC / SI / SJ: wall, lawn, low planting, open parking apron.
    lawn=Polygon([(-13037.,14043.),(-13029.,14028.),(-13023.,14028.),(-13022.,14043.)]).difference(ctx_roads.buffer(3.9))
    _emit_ctx(root,lawn,.02,.17,park_lawn,north_band)
    edge=root.child((-13034.35-ox,14041.7-oy,.15),math.atan2(-14,6.15))
    for j in range(7):
        edge.box((j*2.,0.,.315),(1.996,.30,.63),pav_light)
        edge.box((j*2.,0.,.651),(1.982,.327,.055),rear_trim)
        edge.box((j*2.,1.07,.39),(1.98,1.12,.78),hedge)
    for j,(x,y) in enumerate([(-13030.1,14040.2),(-13028.5,14037.1),(-13026.7,14033.1)]):
        if ctx_roads.distance(Point(x,y))>4:
            evergreen_cypress(root.child((x-ox,y-oy,.17)),Random(9367+j),bark,pine_mats,height=(3.9,5.2,3.65)[j],radius=1.31)
    row=root.child((-13022.42-ox,14030.15-oy,.16),math.radians(24.0))
    for j in range(5):
        row.box((j*2.68,0.,0.),(.09,5.21,.014),inno_white)
        if j<4:row.box((j*2.68+1.34,-1.96,.046),(1.53,.174,.114),curb)
    # (b) Recessed Cooler/Darker Slate-Grey Rear Building (`后楼`, `Y = 14060..14078.6`, strictly BEHIND Shichuang's curved main body!)
    rear_annex = Polygon([
        (-12987.0, 14069.4), (-12948.0, 14071.0), (-12952.0, 14078.4), (-12988.0, 14078.4),
    ]).difference(ctx_roads.buffer(3.5))
    _emit_ctx_banded_bldg(root, rear_annex, 3, rear_slate, rear_glass, rear_trim, north_band, z_base=4.0)

    # (c) North-of-4th-St `inno` gridded curtain-wall south facade (`Y = 14068..14078.6`) & NW block
    inno_yaw = math.radians(23.1)
    ca, sa = math.cos(inno_yaw), math.sin(inno_yaw)
    inno_poly = Polygon([
        (-13045.5 + sx * ca - sy * sa, 14073.5 + sx * sa + sy * ca)
        for sx, sy in ((-20.0, -7.2), (20.0, -7.2), (20.0, 7.2), (-20.0, 7.2))
    ]).intersection(sbox(-13080.0, 14068.0, -13002.0, 14078.6))
    _emit_ctx_banded_bldg(root, inno_poly, 4, inno_white, bldg_glass, curb, north_band, z_base=4.0)

    nw_bldg = Polygon([(-13212.50, 14022.80), (-13112.0, 14056.0), (-13122.0, 14078.2), (-13228.0, 14076.0)])
    _emit_ctx_banded_bldg(root, nw_bldg, 6, bldg_grey, bldg_glass, inno_white, north_band, z_base=4.0)

    # Continue the EXISTING edge markings over the bounded 4th-St preview only.
    for u in (-4.78,-1.4,2.20,5.80):
        for y in range(14000,14032,8):
            start = (x_east_center(y)+u/E_COS,y)
            end_y=min(y+(8. if abs(u)>3 or y>=14016 else 4.),14032.)
            end=(x_east_center(end_y)+u/E_COS,end_y)
            _emit_ctx_paint(root,LineString([start,end]).buffer(.073,cap_style=2),.0036,paint_w,north_band)
    _emit_ctx_paint(root,LineString([(x_east_center(14032.)+v/E_COS,14032.) for v in (-5.,8.6)]).buffer(.17),.0037,paint_w,north_band)
    for i,y in enumerate((14003.,14011.,14019.,14026.,14057.)):
        edge = x_east_center(y)+10.1/E_COS
        sc = root.child((edge-ox,y-oy,.15))
        sc.box((0.,0.,.02),(1.34,1.34,.05),park_lawn)
        winter_street_tree(sc,Random(7300+i),bark,twig,scale=1.18+.12*(i%2),fine_branches=True,lime=inno_white)
        if i < 3:
            strip=sc.child((0.,0.,0.),math.radians(113.44))
            strip.box((1.3,-1.32,.39),(8.7,1.25,.78),hedge)
    # An arm at the curb and two dark signal heads, under the real signal line.
    arm=root.child((x_east_center(14030.)+9.28/E_COS-ox,14030.-oy,.15),math.radians(203.44))
    arm.cylinder((0,0,0),(0,0,6.85),.13,galv,12,r2=.091)
    arm.beam((0,0,6.63),(12.1,0,6.63),.17,.17,galv)
    for x in (4.,7.6,11.2):
        arm.box((x,0.,6.01),(.48,.38,1.38),pole_dark)
        for z in (5.61,6.01,6.41):
            arm.cylinder((x,.19,z),(x,.24,z),.144,red_sig if z>6.1 else pole_dark,12)
    # Reverse view Q01-H01-R, forecourt north of the district seam only.
    # Keep the light box on the pavement and the evergreens behind it.
    y=14021.48
    board=root.child((x_east_center(y)+9.46/E_COS-ox,y-oy,.15),math.radians(-66.56))
    for i in (-1,1):
        board.cylinder((i*1.58,0.,0.),(i*1.58,0.,2.37),.073,galv,12)
        board.box((i*1.58,0.,.048),(.23,.369,.09),rear_trim)
    board.box((0.,0.,1.462),(3.02,.21,1.721),pole_dark)
    board.box((0.,0.,1.462),(2.77,.226,1.49),pav_light)
    for i in range(5):
        board.box((0.,0.,1.01+.044*i),(2.76,.235,.046),[sign_blue,rear_trim][i%2])
    for side in (-1,1):
        panel=board.child((0.,.124*side,1.62),math.pi if side>0 else 0.)
        panel.text_3d('园 区 导 览',(0.,0.,.106),.169,rear_slate,local_yaw=0.,bold=True,depth=.008)
    for j,(x,y,r,h) in enumerate([(-13028.7,14023.3,2.3,6.5),(-13025.4,14022.7,2.56,7.4),
                         (-13020.8,14021.5,2.4,5.1),(-13019.1,14016.4,1.55,3.25)]):
        evergreen_cypress(root.child((x-ox,y-oy,.15)),Random(6915+j),bark,pine_mats,height=h,radius=r)
    privet=[hedge,ir.mat('SC02_Privet','#485230',kind='leaf',rough=.85),ir.mat('SC02_Winter','#696138',kind='leaf',rough=.87)]
    for j in range(15):
        y=14001.45+j*.93
        bed=root.child((x_east_center(y)+14.3/E_COS-ox,y-oy,.15),math.radians(-66.56))
        bed.box((0.,0.,.465),(1.023,1.75,.93),hedge)
        for k in range(4):
            bed.cylinder((k*.25-.37,-.69,.79),(k*.25-.37,-.69,1.047+.031*((j+k)%3)),.241,hedge,7,r2=.149)
    border=root.child((x_east_center(14014.47)+14.3/E_COS-ox,14014.47-oy,.15),math.radians(-66.56))
    hedge_fringe(border,Random(26520),twig,privet,14.36,1.75,.965)
    winter_street_tree(root.child((-13003.86-ox,13964.4-oy,.15)),Random(61736),bark,twig,
                       scale=1.30,fine_branches=True,trunk_sides=12,lime=inno_white)
    # Inside the forecourt boundary. Low clipped privet rather than a visual
    # barrier across the porte-cochere. Ends before the dropped kerb.
    for row in range(2):
        strip=root.child((-13002.92-ox+row*1.76,13967.3-oy+row*1.29,.15),math.radians(-29.))
        strip.box((8.,0.,.045),(16.45,1.45,.084),park_lawn)
        hedge_fringe(strip,Random(3110+row),twig,privet,15.93,1.28,.79)
        for i in range(16):
            z=.69+.043*((i+3*row)%3)
            strip.box((i+.5,0.,.5*z),(1.01,1.14,z),hedge)
            for k in range(3):
                x=i+.157+.328*k
                strip.cylinder((x,-.38,z-.21),(x,-.38,z+.06),.247,hedge,8,r2=.163)
    # Triangular apron and layered planting behind the entrance, outside the core.
    for j,(x,y) in enumerate(((-12964.,13995.),(-12961.,13996.),(-12958.,13993.),(-12954.,13991.),(-12949.,13989.))):
        evergreen_cypress(root.child((x-ox,y-oy,.15)),Random(7850+j),bark,pine_mats,
                          height=(5.1,7.3,12.6,9.25,10.6)[j],radius=2.8)

    # Opposite sides of the median, stopping short of the crossing.
    for flank in (-1,1):
        xfun=x_west_center if flank<0 else x_east_center
        for i in range(68):
            y=14000.86+i*.48
            x=xfun(y)-flank*6.36
            h=.886+.058*math.cos(i*.83)
            g=root.child((x-ox,y-oy,0.))
            g.cylinder((0.,0.,.72),(0.,0.,h+.12),.472,privet[(i//4)%3],8,r2=.29)
        y=14001.15 if flank>0 else 14032.74
        x=xfun(y)-flank*6.30
        end=root.child((x-ox,y-oy,.16),math.atan2(flank,flank*(xfun(y+1)-xfun(y))))
        hedge_fringe(end,Random(9800+flank),twig,privet,33.06,1.025,.77)
    for i,y in enumerate((14003.1,14010.8,14018.1,14027.7)):
        x=(x_east_center(y)+x_west_center(y))/2
        evergreen_cypress(root.child((x-ox,y-oy,.17)),Random(9824+i),bark,pine_mats,height=(2.8,3.8,2.5,3.7)[i],radius=1.42)
    # Vary hedge top and side; keep the two public curb cuts open.
    for j in range(7):
        y=14004.+j*2.02
        bush=root.child((x_east_center(y)+13.75/E_COS-ox,y-oy,.15))
        for k in range(4):
            bush.cylinder((.17*k-.21,0.,.73),(.17*k-.21,0.,1.17+.076*((j+k)%4)),.362,privet[(j+k)%3],10,r2=.23)
    # Three reverse panoramas show the same pale perimeter and blue centre,
    # east of the project seam. Bounded preview only. No duplicate in joint.
    northwall=root.child((-12927.85-ox,13943.3-oy,0.),math.radians(206.45))
    tile=ir.mat('SC02_Mineral','#d0cabf',rough=.72)
    recess=ir.mat('SC02_FrameShadow','#434856',rough=.52)
    cobalt=[ir.mat('SC02_Pane'+str(i),c,kind='facade_glass',metal=.36,rough=.12) for i,c in enumerate(('#263957','#32476b','#435376','#2c4164'))]
    metal=ir.mat('SC02_Frost','#a8a7a4',kind='metal',metal=.55,rough=.36)
    # Oriented west-southwest. Only the rear depth and roughly eleven
    # floor heights are assumed. The inner glazed wall sits behind the jambs.
    W=47.4
    northwall.box((W/2,6.59,18.35),(W,8.12,36.7),tile)
    northwall.box((W/2,1.04,34.86),(W,3.05,3.68),tile)
    northwall.box((W/2,1.16,36.79),(W+.18,3.43,.22),pav_light)
    for x,w in ((3.,6.),(45.,4.8)):
        northwall.box((x,1.26,16.48),(w,3.35,33.),tile)
        for k in range(1,22):
            northwall.box((x,-.425,1.52*k),(w,.03,.036),rear_trim)
        northwall.box((x-.22,-.492,18.8),(1.28,.168,22.93),rear_slate)
        for k in range(8):
            northwall.box((x-.22,-.614,8.99+2.81*k),(1.06,.086,2.52),cobalt[k%4])
            northwall.box((x-.22,-.68,8.99+2.81*k),(.061,.06,2.54),metal)
    northwall.box((24.31,1.9,16.54),(36.6,1.45,32.99),recess)
    for k in range(11):
        z=1.6+2.98*k
        for i in range(18):
            x=7.02+i*2.03
            northwall.box((x,.93,z),(1.987,.07,2.91),cobalt[(i*i+7*k+i*k)%4])
            northwall.box((x-.996,.84,z),(.068,.16,3.),metal)
            northwall.box((x,.875,z+.81),(2.03,.089,.053),metal)
        northwall.box((24.28,.792,z-1.43),(36.55,.32,.17),metal)
        if k in (2,4,8,10):
            northwall.box((24.28,.542,z-1.61),(36.5,.8,.59),tile)
    for x in (6.14,14.06,22.2,30.33,38.48,42.4):
        northwall.box((x,.47,16.64),(.33,1.03,32.87),pav_light)
    for x in (5.2,39.5):
        northwall.box((x,5.14,37.95),(2.93,3.6,2.68),bldg_grey)
        for k in range(7):northwall.box((x,3.28,37.13+.26*k),(2.75,.1,.104),rear_trim)
    for k in range(10):
        northwall.box((47.44,5.75,1.97+3.45*k),(.16,7.7,1.79),cobalt[(k+2)%4])
        for x in range(4):northwall.box((47.53,2.85+1.92*x,1.97+3.45*k),(.11,.06,1.87),metal)
    # Foliage, apron and low walls in front of the estimated building,
    # clear of both the third-street service branch and east carriageway.
    for i in range(9):
        x=-12974.+i*5.4
        y=13922.6+2.63*i
        if ctx_roads.distance(Point(x,y))>5.:
            evergreen_cypress(root.child((x-ox,y-oy,0.)),Random(8923+i),bark,pine_mats,height=5.6+1.1*(i%4),radius=2.38)
    for i,(x,y) in enumerate(((-12982.,13932.),(-12987.,13946.),(-12991.,13952.),(-12996.,13963.),(-12968.,13970.),(-12965.,13977.))):
        if ctx_roads.distance(Point(x,y))>4.0:
            winter_street_tree(root.child((x-ox,y-oy,.035)),Random(9741+i),bark,twig,scale=1.13+.11*(i%3),fine_branches=True,trunk_sides=10,lime=inno_white)
    for i,(x,y,h) in enumerate(((-12979.,13967.,4.8),(-12976.,13969.,4.3),(-12970.,13969.,6.4),(-12968.,13968.,4.2),(-12964.,13976.,6.5),(-12958.,13980.,7.4))):
        evergreen_cypress(root.child((x-ox,y-oy,.05)),Random(9816+i),bark,pine_mats,height=h,radius=2.33)
    # Sightline over the freestanding map panel to the entrance.
    for i in range(3):
        floor=root.child((-13005.24-ox+2.1*i,13980.65-oy+.96*i,.015),math.radians(24.))
        floor.box((0.,0.,.021),(2.08,11.,.06),sidewalk_g)
        for k in range(11):
            floor.box((0.,-5.27+k,.054),(2.08,.018,.007),rear_trim)
    for x,y,z in ((-12995.,13977.,1.65),(-12990.,13976.,1.76),(-12982.,13972.,2.9),(-12960.,13972.,5.15)):
        evergreen_cypress(root.child((x-ox,y-oy,.11)),Random(round(x+y)),bark,pine_mats,height=z,radius=2.08)
    # Low car park edge, with planter openings rather than an opaque wall.
    for j in range(13):
        g=root.child((-12994.8-ox+j*2.6,13970.1-oy+j*1.04,.025),math.radians(21.8))
        g.box((0.,0.,.095),(2.61,2.06,.19),curb)
        g.box((0.,0.,.574),(2.56,1.96,.82),hedge)
        for i in range(5):
            g.cylinder((-.98+i*.49,-.68,.89),(-.98+i*.49,-.68,1.085+.038*((j+i)%3)),.33,hedge,9,r2=.215)

    # SI / N01-SJ reverse. Existing 4th Street context only, never loaded in the joint.
    # Crosswalk across the north arm, perpendicular to the direction of travel.
    def westpoint(y,v):return (x_west_center(y)+v, y+v*.450433)
    for v in (-8.05,-7.,-5.95,-4.9,-3.85,-2.8,-1.75,-.7,.35,1.4,2.45,3.5,4.55):
        a,b=westpoint(14052.4,v),westpoint(14056.12,v)
        strip=LineString([a,b]).buffer(.255,cap_style=2).intersection(ctx_roads)
        _emit_ctx_paint(root,strip,.004,paint_w,north_band)
    for yy in [14059.15]:
        stripe=LineString([westpoint(yy,-8.9),westpoint(yy,5.1)]).buffer(.116,cap_style=2).intersection(ctx_roads)
        _emit_ctx_paint(root,stripe,.004,paint_w,north_band)
    for v in (-6.04,-2.77,.46,4.96):
        for y in range(14000,14032,8):
            b=min(14032.,y+(8. if v in (-6.04,4.96) else 4.5))
            line=LineString([(x_west_center(t)+v/W_COS,t) for t in (y,b)])
            _emit_ctx_paint(root,line.buffer(.063,cap_style=2),.0039,paint_w,north_band)
    # Existing median end and the outside of both carriageways, no new road.
    for i in range(37):
        y=14000.5+.882*i
        x=(x_east_center(y)+x_west_center(y))/2.
        span=abs(x_east_center(y)-x_west_center(y))-11.6
        cell=root.child((x-ox,y-oy,.862),math.radians(24))
        # Smaller interlocked shoots above the existing bed, inside the original kerbs.
        rng=Random(30402+i)
        cell.box((0.,0.,-.14),(span-.21,.96,.29),privet[0])
        for j in range(14):
            x=(j-6.5)*(span-.42)/14.
            for k in (-1,1):
                y=k*.231+rng.uniform(-.115,.115)
                cell.cylinder((x,y,-.19),(x+rng.uniform(-.085,.085),y,rng.uniform(.05,.22)),.33,privet[rng.choice((0,0,1,2))],7,r2=.212)
    for i,y in enumerate((14003.,14012.,14022.,14030.)):
        x=x_west_center(y)-10.41/W_COS
        if ctx_roads.distance(Point(x,y))>1.:
            winter_street_tree(root.child((x-ox,y-oy,.14)),Random(14031+i),bark,twig,scale=1.53+.12*(i%2),fine_branches=True,lime=inno_white)
    for j,(x,y) in enumerate([(-13037.75,14031.1),(-13034.8,14038.8),(-13029.5,14043.1),(-13019.8,14048.4),(-13011.5,14051.6)]):
        if ctx_roads.distance(Point(x,y))>1.1:
            winter_street_tree(root.child((x-ox,y-oy,.14)),Random(95710+j),bark,twig,scale=1.4+.083*(j%3),fine_branches=True,trunk_sides=12,lime=inno_white)
    for idx,(x,y,h) in enumerate([(-13032.,14044.4,6.8),(-13021.3,14047.45,5.5),(-13014.3,14050.2,6.8)]):
        if ctx_roads.distance(Point(x,y))>1.45:
            evergreen_cypress(root.child((x-ox,y-oy,.12)),Random(6980+idx),bark,pine_mats,height=h,radius=1.81)

    # North median behind the crossing. Keep shrubs away from the carriageways.
    for i in range(28):
        y=14057.1+i*.656
        x=(x_east_center(y)+x_west_center(y))/2.
        m=root.child((x-ox,y-oy,.855),math.radians(24.0))
        rng=Random(89218+i)
        m.box((0.,0.,-.085),(7.65,.759,.257),privet[0])
        for j in range(23):
            w=(j-11.)*.317
            for r in (-1,1):
                xp=w+rng.uniform(-.09,.09);yp=.164*r+rng.uniform(-.081,.081)
                ht=rng.uniform(.105,.266)
                m.cylinder((xp,yp,-.13),(xp+.04,yp,ht),.34,privet[rng.choice((0,0,1,2))],8,r2=.21)
                m.cylinder((xp,yp,ht-.06),(xp-.09,yp+.05,ht+.075),.145,privet[j%3],6,r2=.063)
    for j in range(6):
        t=-13096.+j*5.3
        y=14036.+.35*(t+13096.)
        if ctx_roads.distance(Point(t,y))>2.5:
            winter_street_tree(root.child((t-ox,y-oy,.13)),Random(48210+j),bark,twig,scale=1.46,fine_branches=True,lime=inno_white)
