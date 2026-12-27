"""80 m local-review surroundings for Siyuanqiao Jingmi Rd & Airport Express (`jingmi`).

Continues the Jingmi Rd (G101) main & auxiliary corridor, central median planter,
lane markings, curving-to-parallel Capital Airport Express twin-box-girder viaduct & T-piers,
winter trees, lane-centered traffic, and GIS-calibrated flanking Beijing urban blocks
(including NW Renji Plaza stepped tower direction & SE Lido/Zhuxiyuan backdrop) cleanly
all the way to the +80 m preview envelope ([-80, 6920, 1080, 8080]) without end-of-road walls,
without closing roads, without hard-connecting into C04, and without duplicating landmarks.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon, box as sbox

from beijing_assets.foliage import winter_street_tree
from beijing_assets.traffic import car, palette as traffic_palette
from env_traffic import winter_poplar
from landmark import (
    _articulated_urban_block,
    _palette as landmark_palette,
    build_curved_ribbon_apartment,
    build_drum_tower,
    build_navy_glass_office,
    build_stepped_ivory_tower,
)
from street import (
    build_hoarding_run,
    build_viaduct_spans_and_piers,
    clip_poly3d_max_wx,
    hoarding_palette,
    local_to_world,
    viaduct_palette,
    world_rect_poly,
    x_viaduct,
)

MAX_CTX_WX = 1079.55
CTX_SAFE_POLY = world_rect_poly(-79.55, 6920.45, MAX_CTX_WX, 8079.55)
CTX_OUTER_POLY = CTX_SAFE_POLY.difference(world_rect_poly(0.38, 7000.38, 999.62, 7999.62))

CREST_Y0 = 268.0
CREST_SPAN = 86.0
CREST_RISE = 2.26


def z_grade(ly: float) -> float:
    """C1-smooth highway vertical approach curve starting 78 m ahead of Ref_SYQ_01_axis (ly >= 268 m).

    Keeps Z = 0.00 m across the entire 75 m ground-ray sampling envelope (ly <= 265.4 m) and core seam,
    then rises gently (~2.6% average arterial overpass approach grade) up to wx = 1079.55 m so the
    asphalt, lane markings, raised median, hoardings, and distant traffic meet the optical horizon
    naturally with open sky above and zero end-of-road wall.
    """
    if ly <= CREST_Y0:
        return 0.0
    t = min(1.0, (ly - CREST_Y0) / CREST_SPAN)
    return CREST_RISE * (t * t * (3.0 - 2.0 * t))


def _in_ctx(lx: float, ly: float, margin: float = 2.0) -> bool:
    wx, wy = local_to_world(lx, ly)
    return (-80.0 + margin) <= wx <= (1080.0 - margin) and (6920.0 + margin) <= wy <= (8080.0 - margin)


def _in_core_strict(lx: float, ly: float) -> bool:
    wx, wy = local_to_world(lx, ly)
    return 0.5 <= wx <= 999.5 and 7000.5 <= wy <= 7999.5


def _emit_clipped_quad(
    root,
    pts: list[tuple[float, float, float]],
    mat: int,
    max_wx: float = MAX_CTX_WX,
) -> None:
    c_pts = clip_poly3d_max_wx(pts, max_wx)
    if len(c_pts) >= 3:
        root.poly3d(c_pts, mat)


def _emit_graded_ribbon(
    root,
    x0: float,
    x1: float,
    ya: float,
    yb: float,
    dz_top: float,
    mat_top: int,
    step_y: float = 5.0,
    side_edges: tuple[tuple[float, float, float, int], ...] = (),
) -> None:
    """Emit a C1-graded longitudinal strip (top face + optional vertical curb/wall cheeks) clipped to MAX_CTX_WX."""
    n = max(1, int(math.ceil((yb - ya) / step_y)))
    for k in range(n):
        y0 = ya + (yb - ya) * k / n
        y1 = ya + (yb - ya) * (k + 1) / n
        z0 = z_grade(y0) + dz_top
        z1 = z_grade(y1) + dz_top
        _emit_clipped_quad(
            root,
            [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)],
            mat_top,
        )
        for sx, dz_lo, dz_hi, smat in side_edges:
            za_lo, za_hi = z_grade(y0) + dz_lo, z_grade(y0) + dz_hi
            zb_lo, zb_hi = z_grade(y1) + dz_lo, z_grade(y1) + dz_hi
            if sx <= 0.5 * (x0 + x1):
                # Left-facing (-X) or inward-facing cheek
                _emit_clipped_quad(
                    root,
                    [(sx, y1, zb_lo), (sx, y0, za_lo), (sx, y0, za_hi), (sx, y1, zb_hi)],
                    smat,
                )
            else:
                # Right-facing (+X) cheek
                _emit_clipped_quad(
                    root,
                    [(sx, y0, za_lo), (sx, y1, zb_lo), (sx, y1, zb_hi), (sx, y0, za_hi)],
                    smat,
                )


def build_context(ir, root) -> None:
    rng = Random(20391)
    lp = landmark_palette(ir)
    vm = viaduct_palette(ir, prefix="JM_CV_")
    hm = hoarding_palette(ir, prefix="JM_CH_")

    asphalt = ir.mat("JM_Ctx_Asphalt", "#595a5c", kind="asphalt", rough=0.84)
    asphalt_service = ir.mat("JM_Ctx_AsphaltSvc", "#535457", kind="asphalt", rough=0.85)
    subgrade = ir.mat("JM_Ctx_Subgrade", "#47443f", rough=0.92)
    lot_apron = ir.mat("JM_Ctx_LotApron", "#78756f", rough=0.85)
    grove_earth = ir.mat("JM_Ctx_Earth", "#5d554a", rough=0.90)
    curb_conc = ir.mat("JM_Ctx_Curb", "#96928b", rough=0.76)
    sw_paver = ir.mat("JM_Ctx_Sidewalk", "#95918a", rough=0.80)
    median_soil = ir.mat("JM_Ctx_MedianSoil", "#695d4f", rough=0.90)
    median_mesh = ir.mat("JM_Ctx_MedianMesh", "#62867b", rough=0.86)
    paint_white = ir.mat("JM_Ctx_WhiteLine", "#e4e1d6", kind="paint", rough=0.60)
    steel_galv = ir.mat("JM_Ctx_Galv", "#b6bcc0", kind="metal", rough=0.34, metal=0.68)
    pole_conc = ir.mat("JM_Ctx_ConcPole", "#8f918e", rough=0.78)
    lamp_emit = ir.mat("JM_Ctx_Lamp", "#f7efd8", rough=0.26, emit=0.72)
    bark_pale = ir.mat("JM_Ctx_PoplarPale", "#8e8b81", rough=0.84)
    bark_dark = ir.mat("JM_Ctx_Bark", "#524d45", rough=0.89)
    twig = ir.mat("JM_Ctx_Twig", "#60594f", rough=0.86)
    dry_grass = ir.mat("JM_Ctx_DryGrass", "#9a8663", kind="leaf", rough=0.85)

    def clip_outer_extrude(poly: Polygon, z0: float, z1: float, m: int) -> None:
        clipped = CTX_OUTER_POLY.intersection(poly)
        if not clipped.is_empty and clipped.area > 0.05:
            root.extrude_shapely(clipped, z0, z1, wall_mat=m, top_mat=m)

    def clip_outer_paint(poly: Polygon, z: float, m: int) -> None:
        clipped = CTX_OUTER_POLY.intersection(poly)
        if not clipped.is_empty and clipped.area > 0.01:
            root.paint_shapely(clipped, z, m)

    # -------------------------------------------------------------------------
    # 1. FLAT SURROUNDING GROUND & CORRIDOR CONTINUATION (ly in [-90, 268.0], Z = 0.00 m)
    # -------------------------------------------------------------------------
    clip_outer_extrude(sbox(-145.0, -90.0, 105.0, 445.0), -0.38, -0.05, subgrade)
    clip_outer_extrude(sbox(-140.0, -85.0, -20.6, 440.0), -0.048, 0.138, lot_apron)
    clip_outer_extrude(sbox(9.6, -85.0, 18.2, 268.2), -0.048, 0.108, grove_earth)
    clip_outer_extrude(sbox(18.2, -85.0, 24.6, 322.0), -0.048, -0.002, asphalt_service)
    clip_outer_extrude(sbox(24.6, -85.0, 102.0, 320.0), -0.048, 0.138, lot_apron)

    # Flat outbound & inbound Jingmi Rd G101 carriageways up to ly = 268.0 m (covers full 75m ray zone!)
    clip_outer_extrude(sbox(-5.40, -85.0, 8.60, CREST_Y0 + 0.15), -0.048, -0.001, asphalt)
    clip_outer_extrude(sbox(-19.80, -85.0, -7.60, CREST_Y0 + 0.15), -0.048, -0.001, asphalt)

    # Flat central raised median planter & winter dust mesh up to ly = 268.0 m
    clip_outer_extrude(sbox(-7.60, -82.0, -5.40, CREST_Y0 + 0.15), -0.02, 0.378, curb_conc)
    clip_outer_extrude(sbox(-7.24, -82.0, -5.76, CREST_Y0 + 0.15), 0.32, 0.380, median_soil)
    clip_outer_paint(sbox(-7.20, -80.0, -5.80, CREST_Y0 + 0.10), 0.382, median_mesh)

    # Flat curbs, sidewalks & lane markings up to ly = 268.0 m
    clip_outer_extrude(sbox(8.60, -82.0, 13.80, CREST_Y0 + 0.15), -0.02, 0.149, sw_paver)
    clip_outer_extrude(sbox(-26.80, -82.0, -19.80, CREST_Y0 + 0.15), -0.02, 0.149, sw_paver)
    for solid_x in (-5.14, 5.26, -7.86, -16.95):
        clip_outer_paint(sbox(solid_x - 0.075, -80.0, solid_x + 0.075, CREST_Y0 + 0.05), 0.0025, paint_white)
    for dash_x in (-1.70, 1.75, -10.90, -13.95):
        yd = -72.0
        while yd < CREST_Y0 - 0.5:
            yb_d = min(CREST_Y0, yd + 4.0)
            if yb_d - yd > 0.25:
                clip_outer_paint(sbox(dash_x - 0.075, yd, dash_x + 0.075, yb_d), 0.0025, paint_white)
            yd += 10.0

    # -------------------------------------------------------------------------
    # 2. DISTANT GRADED G101 CORRIDOR CONTINUATION TO EXACT X=1080 ENVELOPE (ly = 268 .. 378 m)
    # -------------------------------------------------------------------------
    # Note: for lx >= -28.0 and ly >= 268.0, wx >= 1010.9 m > 1000.0 m (100% outside core!).
    _emit_graded_ribbon(root, -26.80, 18.20, CREST_Y0, 378.0, -0.02, subgrade, step_y=6.0)
    _emit_graded_ribbon(root, -5.40, 8.60, CREST_Y0, 355.0, 0.000, asphalt, step_y=5.0)
    _emit_graded_ribbon(root, -19.80, -7.60, CREST_Y0, 372.0, 0.000, asphalt, step_y=5.0)
    _emit_graded_ribbon(
        root,
        -7.60,
        -5.40,
        CREST_Y0,
        360.0,
        0.378,
        curb_conc,
        step_y=5.0,
        side_edges=((-7.60, -0.02, 0.378, curb_conc), (-5.40, -0.02, 0.378, curb_conc)),
    )
    _emit_graded_ribbon(root, -7.20, -5.80, CREST_Y0, 359.0, 0.383, median_mesh, step_y=5.0)
    _emit_graded_ribbon(
        root,
        8.60,
        14.20,
        CREST_Y0,
        336.0,
        0.150,
        sw_paver,
        step_y=5.0,
        side_edges=((8.60, -0.01, 0.150, curb_conc),),
    )
    _emit_graded_ribbon(
        root,
        -26.80,
        -19.80,
        CREST_Y0,
        378.0,
        0.150,
        sw_paver,
        step_y=5.0,
        side_edges=((-19.80, -0.01, 0.150, curb_conc),),
    )
    _emit_graded_ribbon(root, 14.20, 18.20, CREST_Y0, 330.0, 0.110, grove_earth, step_y=6.0)

    # Continuous solid & dashed white lane lines all the way to MAX_CTX_WX
    for solid_x in (-5.14, 5.26, -7.86, -16.95):
        _emit_graded_ribbon(root, solid_x - 0.075, solid_x + 0.075, CREST_Y0, 372.0, 0.004, paint_white, step_y=5.0)
    for dash_x in (-1.70, 1.75, -10.90, -13.95):
        yd = 268.0
        while yd < 370.0:
            _emit_graded_ribbon(root, dash_x - 0.075, dash_x + 0.075, yd, yd + 4.0, 0.004, paint_white, step_y=4.0)
            yd += 10.0

    # Continue right & left temporary green construction hoardings up to MAX_CTX_WX (leaving service opening [254, 263])
    for seg_i, (ya, yb) in enumerate(((199.8, 254.0), (263.0, 268.0))):
        pts_r = []
        yh = ya
        while yh < yb - 0.1:
            yn = min(yb, yh + 4.20)
            if _in_ctx(x_viaduct(yn) - 2.55, yn, 0.8):
                if not pts_r:
                    pts_r.append((x_viaduct(yh) - 2.55, yh))
                pts_r.append((x_viaduct(yn) - 2.55, yn))
            yh = yn
        if len(pts_r) >= 2:
            build_hoarding_run(root, hm, pts_r, face_sign=-1.0, start_idx=50 + seg_i * 15, allow_red=True)

    # Graded NE hoarding continuation (ly >= 268.0 right up to wx <= 1079.1 m: right to ly=327.0, left to ly=364.2)
    yh = 268.0
    r_idx = 70
    while yh + 3.8 <= 327.2:
        yn = yh + 3.8
        xh0, xh1 = x_viaduct(yh) - 2.55, x_viaduct(yn) - 2.55
        if _in_ctx(xh1, yn, 0.75):
            zh_m = z_grade(0.5 * (yh + yn))
            seg_scope = root.child((0.0, 0.0, zh_m))
            build_hoarding_run(seg_scope, hm, [(xh0, yh), (xh1, yn)], face_sign=-1.0, start_idx=r_idx, allow_red=True)
        yh = yn
        r_idx += 1

    pts_l = []
    yh = 235.6
    while yh < 268.0 - 0.1:
        yn = min(268.0, yh + 4.30)
        if _in_ctx(-20.60, yn, 0.8):
            if not pts_l:
                pts_l.append((-20.60, yh))
            pts_l.append((-20.60, yn))
        yh = yn
    if len(pts_l) >= 2:
        build_hoarding_run(root, hm, pts_l, face_sign=1.0, start_idx=62, allow_red=True)

    # Graded NW hoarding continuation (leaving GIS Renji branch opening at ly in [314.0, 323.5], continuing to ly=364.2!)
    for l_seg, (lya, lyb) in enumerate(((268.0, 314.0), (323.5, 364.2))):
        yh = lya
        l_idx = 84 + l_seg * 15
        while yh < lyb - 0.5:
            yn = min(lyb, yh + 4.0)
            if yn - yh >= 0.5 and _in_ctx(-20.60, yn, 0.75):
                zh_m = z_grade(0.5 * (yh + yn))
                seg_scope = root.child((0.0, 0.0, zh_m))
                build_hoarding_run(seg_scope, hm, [(-20.60, yh), (-20.60, yn)], face_sign=1.0, start_idx=l_idx, allow_red=True)
            yh = yn
            l_idx += 1

    # -------------------------------------------------------------------------
    # 3. AIRPORT EXPRESS TWIN-BOX VIADUCT & T-PIER CONTINUATION TO X=1080 ENVELOPE
    # -------------------------------------------------------------------------
    # NE continuation: 6 full T-piers (199.4 .. 319.4, Pier 319.4 max_wx = 1078.5 m!)
    # plus half-plane-clipped span (319.46 .. 330.2) reaching MAX_CTX_WX = 1079.55 m cleanly!
    ne_piers = (199.4, 223.4, 247.4, 271.4, 295.4, 319.4)
    ne_cuts = [195.8, *ne_piers, 330.2]
    ne_spans = []
    for idx_s, (sa, sb) in enumerate(zip(ne_cuts, ne_cuts[1:])):
        ya_s = sa if idx_s == 0 else sa + 0.06
        yb_s = sb if idx_s == len(ne_cuts) - 2 else sb - 0.06
        ne_spans.append((ya_s, yb_s))
    build_viaduct_spans_and_piers(
        root,
        vm,
        ne_spans,
        ne_piers,
        max_wx=MAX_CTX_WX,
        ground_z_fn=z_grade,
    )

    # SW continuation behind Main camera: ly = -46.0 .. -2.0 (Pier at -24.0, open end — no bridge into C04!)
    build_viaduct_spans_and_piers(root, vm, [(-46.0, -24.06), (-23.94, -2.0)], (-24.0,))

    # -------------------------------------------------------------------------
    # 4. NE MEDIAN LAMPS, UTILITY POLES, WINTER POPLARS & GIS-CALIBRATED SKYLINE
    # -------------------------------------------------------------------------
    for yl in (254.0, 296.0, 336.0):
        if _in_ctx(-6.5, yl, 4.0):
            p = root.child((-6.50, yl, z_grade(yl) + 0.38))
            p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 11.4), 0.135, steel_galv, 8, r2=0.068)
            for side in (-1.0, 1.0):
                p.beam((0.0, 0.0, 11.0), (side * 2.45, 0.0, 12.05), 0.068, 0.075, steel_galv)
                p.box((side * 2.62, 0.0, 12.06), (0.58, 0.24, 0.10), steel_galv)
                p.box((side * 2.62, 0.0, 12.00), (0.48, 0.18, 0.025), lamp_emit)

    for yu in (242.0, 288.0, 334.0):
        if _in_ctx(-22.6, yu, 2.5):
            up = root.child((-22.6, yu, z_grade(yu) + 0.15))
            up.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.6), 0.145, pole_conc, 8, r2=0.092)
            up.beam((-0.88, 0.0, 9.85), (0.88, 0.0, 9.85), 0.08, 0.09, pole_conc)

    for k in range(46):
        yk = 212.0 + k * 3.0 + rng.uniform(-0.4, 0.4)
        xk = -6.50 + rng.uniform(-0.4, 0.4)
        if _in_ctx(xk, yk, 1.2):
            zk = z_grade(yk) + 0.38
            for _ in range(4):
                sa = rng.random() * math.tau
                root.cylinder(
                    (xk, yk, zk),
                    (xk + 0.22 * math.cos(sa), yk + 0.22 * math.sin(sa), zk + 0.40),
                    0.015,
                    dry_grass,
                    4,
                    r2=0.006,
                )

    # Bare winter poplars & street trees flanking the NE viaduct & NW corridor all the way to X=1080 envelope
    for idx, yp in enumerate(range(192, 322, 7)):
        px = x_viaduct(float(yp)) + 3.2 + (idx % 3) * 1.05
        if _in_ctx(px, float(yp), 4.2) and not (253.0 <= yp <= 264.0):
            winter_poplar(
                root.child((px, float(yp), z_grade(float(yp)) + 0.11)),
                Random(70400 + idx),
                bark_pale,
                bark_dark,
                twig,
                scale=rng.uniform(0.88, 1.06),
            )
    for idx, yl in enumerate(range(236, 366, 13)):
        if _in_ctx(-24.2, float(yl), 4.5) and not (313.0 <= yl <= 324.5):
            winter_street_tree(
                root.child((-24.2, float(yl), z_grade(float(yl)) + 0.15)),
                Random(70460 + idx),
                bark_dark,
                twig,
                scale=0.94,
                fine_branches=False,
            )

    # SE backdrop urban group behind Pier 199.4..295.4 (calibrated for BOTH Ref_SYQ_01_closeup & Ref_SYQ_01_axis, wx <= 1076!)
    # Leaves natural winter sky under the box-girder soffit in Ref_SYQ_01_closeup while framing Pier 199.4 cleanly.
    build_navy_glass_office(root, lp, 36.0, 46.0, 188.0, 208.0, oh=23.6)
    build_curved_ribbon_apartment(root, lp, 43.5, 51.8, 224.0, 246.5, floors=9, fl_h=1.68, seed=71)
    build_drum_tower(root, lp, 56.2, 229.0, r_drum=4.20, drum_h=16.4)
    build_curved_ribbon_apartment(root, lp, 60.8, 68.6, 214.0, 232.0, floors=9, fl_h=1.65, seed=72)
    build_curved_ribbon_apartment(root, lp, 33.5, 41.2, 260.0, 285.0, floors=10, fl_h=1.74, seed=73)

    # NW urban skyline along Jingmi Rd:
    # 1) Low 1-2F commercial/workshop roofs in near-left foreground (ly = 238..306) preserving open upper-left sky!
    # 2) GIS-calibrated 12-13F stepped off-white ivory tower (Renji Plaza / 人济大厦 w255736506 sightline, ly = 316..352)
    #    plus flanking mid-rise & far horizon blocks closing X = 28%..43% down to the road horizon (all wx <= 1078.5 m!).
    nw_low_and_far_blocks = (
        (-46.5, -27.8, 238.0, 272.0, 5.8, "shed_grey", "shed_dark", "fglass_warm"),
        (-48.0, -28.2, 276.0, 308.0, 6.4, "warm_grey", "shed_dark", "fglass_warm"),
        (-74.0, -52.0, 288.0, 316.0, 18.6, "cool_stucco", "hotel_trim", "fglass_navy"),
        (-86.0, -58.0, 320.0, 354.0, 21.4, "sand_stone", "hotel_trim", "fglass_warm"),
        # GIS w255736506 `人济大厦` rear tower mass at lx in [-63, -49], ly in [352.8, 371.7] (wx = 1041..1062 <= 1079!)
        (-63.0, -49.0, 352.8, 371.7, 36.2, "hotel_ivory", "hotel_trim", "fglass_warm"),
        # Far NW corridor block closing the left horizon adjacent to the hoarding (max_wx = 1077.6 <= 1079!)
        (-45.5, -31.5, 356.5, 375.5, 15.2, "sand_stone", "hotel_trim", "fglass_navy"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, gk) in enumerate(nw_low_and_far_blocks):
        _articulated_urban_block(root, lp, x0, x1, y0, y1, h, wk, tk, gk, seed=80 + idx)

    # Stepped off-white ivory tower framing the left mid-far skyline in Ref_SYQ_01_axis (max_wx = 1063.8 <= 1079!)
    build_stepped_ivory_tower(
        root,
        lp,
        hx0=-44.8,
        hx1=-31.2,
        hy0=316.0,
        hy1=350.0,
        podium_h=5.40,
        n_upper=11,
        fl_step=2.68,
        seed=70488,
    )

    # Distant G101 highway traffic ahead of Ref_SYQ_01_axis — strictly centered in lanes & grounded on z_grade!
    tm = traffic_palette(ir, prefix="JM_CT_")
    car(root.child((0.02, 248.0, z_grade(248.0)), math.pi * 0.5), tm, tm["pearl"], tall=False)
    car(root.child((-3.42, 292.0, z_grade(292.0) - 0.015), math.pi * 0.5), tm, tm["silver_warm"], tall=True)
    car(root.child((0.02, 332.5, z_grade(332.5) - 0.02), math.pi * 0.5), tm, tm["bone"], tall=False)
    car(root.child((-9.38, 262.0, z_grade(262.0)), -math.pi * 0.5), tm, tm["pearl"], tall=False)
    car(root.child((-12.42, 304.0, z_grade(304.0) - 0.015), -math.pi * 0.5), tm, tm["slate"], tall=False)
    car(root.child((-9.38, 339.5, z_grade(339.5) - 0.02), -math.pi * 0.5), tm, tm["charcoal_car"], tall=True)
