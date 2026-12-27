"""80 m local-review surroundings for Siyuanqiao Interchange & IKEA (`syq-ikea`).

Continues the 4-carriageway North 4th Ring Rd East corridor, separator islands,
galvanized W-beam barrier, winter tree belt, eastern Siyuanqiao main interchange
overpass/ramp spans (sharing the exact Z_soffit = 7.45 m / Z_deck = 8.85 m &
Z = 0.00 m road datum with C03 `jingmi`), and flanking urban blocks into the
+80 m preview margin ([-1080, 6920, +80, 8080]) without closing roads or duplicating IKEA.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon, box as sbox

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, palette as traffic_palette
from env_traffic import curved_twin_lamp
from landmark import _palette as landmark_palette, horizon_urban_building
from street import (
    bridge_palette,
    build_overpass_span,
    build_pedestrian_folded_stairway,
    local_to_world,
    world_rect_poly,
)

CTX_SAFE_POLY = world_rect_poly(-1079.0, 6921.0, 79.0, 8079.0)
CTX_OUTER_POLY = CTX_SAFE_POLY.difference(world_rect_poly(-999.57, 7000.43, -0.38, 7999.57))


def _in_ctx(lx: float, ly: float, margin: float = 2.5) -> bool:
    wx, wy = local_to_world(lx, ly)
    return (-1080.0 + margin) <= wx <= (80.0 - margin) and (6920.0 + margin) <= wy <= (8080.0 - margin)


def _in_core_strict(lx: float, ly: float) -> bool:
    wx, wy = local_to_world(lx, ly)
    return -999.5 <= wx <= -0.45 and 7000.5 <= wy <= 7999.5


def build_context(ir, root) -> None:
    rng = Random(20491)
    lp = landmark_palette(ir)
    bm = bridge_palette(ir, prefix="SYQ_CB_")

    asphalt = ir.mat("SYQ_Ctx_Asphalt", "#555759", kind="asphalt", rough=0.83)
    subgrade = ir.mat("SYQ_Ctx_Subgrade", "#45423d", rough=0.92)
    lot_apron = ir.mat("SYQ_Ctx_LotApron", "#78756f", rough=0.86)
    tree_earth = ir.mat("SYQ_Ctx_TreeEarth", "#595246", rough=0.90)
    island_conc = ir.mat("SYQ_Ctx_Island", "#a29e95", rough=0.77)
    sw_paver = ir.mat("SYQ_Ctx_Sidewalk", "#95918a", rough=0.80)
    paint_white = ir.mat("SYQ_Ctx_WhiteLine", "#e2dfd4", kind="paint", rough=0.62)
    galv_wbeam = ir.mat("SYQ_Ctx_GalvWBeam", "#999ea3", kind="metal", rough=0.40, metal=0.65)
    white_rail = ir.mat("SYQ_Ctx_WhiteRail", "#e7eaec", kind="paint", rough=0.35, metal=0.16)
    steel_galv = ir.mat("SYQ_Ctx_GalvPole", "#bcc2c7", kind="metal", rough=0.32, metal=0.72)
    lamp_emit = ir.mat("SYQ_Ctx_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    bark = ir.mat("SYQ_Ctx_Bark", "#5f584e", rough=0.88)
    twig = ir.mat("SYQ_Ctx_Twig", "#534c43", rough=0.85)
    pines = [
        ir.mat("SYQ_Ctx_Pine0", "#2f442c", kind="leaf", rough=0.76),
        ir.mat("SYQ_Ctx_Pine1", "#3d5435", kind="leaf", rough=0.74),
    ]

    def clip_outer_extrude(poly: Polygon, z0: float, z1: float, m: int) -> None:
        clipped = CTX_OUTER_POLY.intersection(poly)
        if not clipped.is_empty and clipped.area > 0.05:
            root.extrude_shapely(clipped, z0, z1, wall_mat=m, top_mat=m)

    def clip_outer_paint(poly: Polygon, z: float, m: int) -> None:
        clipped = CTX_OUTER_POLY.intersection(poly)
        if not clipped.is_empty and clipped.area > 0.01:
            root.paint_shapely(clipped, z, m)

    # -------------------------------------------------------------------------
    # 1. FULL 75M RAY-COVERAGE SURROUNDING GROUND & RING-ROAD CONTINUATION
    # -------------------------------------------------------------------------
    clip_outer_extrude(sbox(-250.0, -110.0, 295.0, 175.0), -0.38, -0.05, subgrade)
    clip_outer_extrude(sbox(-245.0, 48.2, 275.0, 170.0), -0.048, 0.133, lot_apron)
    clip_outer_extrude(sbox(-245.0, 44.2, 275.0, 48.2), -0.048, 0.148, tree_earth)
    clip_outer_extrude(sbox(-245.0, -105.0, 290.0, -11.5), -0.048, 0.138, lot_apron)

    # Continue all 4 North 4th Ring Rd East carriageways into SE (+80 m toward C03 jingmi) & NW margins
    for cy0, cy1 in ((-5.50, 4.20), (6.60, 18.20), (20.40, 31.80), (33.60, 41.50)):
        clip_outer_extrude(sbox(-240.0, cy0, 288.0, cy1), -0.048, -0.001, asphalt)

    # Continue separator islands, central W-beam crash barrier, sidewalks & lane markings
    clip_outer_extrude(sbox(-240.0, 4.20, 285.0, 6.60), -0.02, 0.218, island_conc)
    clip_outer_extrude(sbox(-240.0, 18.20, 278.0, 20.40), -0.02, 0.178, island_conc)
    clip_outer_extrude(sbox(-240.0, 19.06, 276.0, 19.54), 0.50, 0.768, galv_wbeam)
    clip_outer_extrude(sbox(-240.0, 31.80, 268.0, 33.60), -0.02, 0.178, island_conc)
    clip_outer_extrude(sbox(-240.0, -11.50, 286.0, -5.50), -0.02, 0.149, sw_paver)
    clip_outer_extrude(sbox(-240.0, 41.50, 266.0, 44.20), -0.02, 0.149, sw_paver)

    for sy_line in (-5.20, 3.88, 6.90, 17.90, 20.70, 31.50, 33.90, 41.20):
        clip_outer_paint(sbox(-235.0, sy_line - 0.075, 282.0, sy_line + 0.075), 0.0025, paint_white)
    for dy_dash in (-0.65, 10.45, 14.15, 24.30, 27.95, 37.55):
        xd = -230.0
        while xd + 4.0 <= 275.0:
            clip_outer_paint(sbox(xd, dy_dash - 0.075, xd + 4.0, dy_dash + 0.075), 0.0025, paint_white)
            xd += 10.0

    gx = 146.4
    while gx + 2.4 <= 240.0:
        if _in_ctx(gx + 2.4, 32.70, 3.0) and not _in_core_strict(gx, 32.70):
            root.box((gx, 32.70, 0.49), (0.06, 0.06, 0.58), white_rail)
            root.cylinder((gx + 0.04, 32.70, 0.74), (gx + 2.36, 32.70, 0.74), 0.022, white_rail, segments=6)
        gx += 2.4

    # -------------------------------------------------------------------------
    # 2. EASTERN SIYUANQIAO MAIN INTERCHANGE OVERPASS & CURVED RAMP CONTINUATION
    #    Consistent with C03 `jingmi` & C04 Siyuan West Bridge (Z_soffit = 7.45 m, Z_deck = 8.85 m)
    # -------------------------------------------------------------------------
    # Eastern Siyuanqiao G101/Jingmi Rd cross-overpass span at x_center = 174.0 (wx in [+11..+46] <= +79 m!)
    east_pier_ys = (-8.20, 5.40, 19.30, 32.70, 45.20, 60.50)
    build_overpass_span(root, bm, x_center=174.0, half_w=7.80, y_min=-22.0, y_max=68.5, pier_ys=east_pier_ys)
    # Outer folded-beam pedestrian stair-ramps on independent cylindrical piers & corbels (matching Siyuan West Bridge!)
    build_pedestrian_folded_stairway(root, bm, y_center=42.95, x_foot=136.50, x_bridge=166.20, corbel_dir_y=1.0)
    build_pedestrian_folded_stairway(root, bm, y_center=5.40, x_foot=145.00, x_bridge=166.20, corbel_dir_y=1.0)

    # Intermediate curved directional interchange ramp sweeping into Siyuanqiao node (Z_soffit = 4.05 -> 6.35 m)
    rp0 = (138.0, 72.0, 4.05)
    rp1 = (168.0, 53.5, 5.20)
    rp2 = (198.0, 44.5, 6.35)

    def east_ramp(t: float) -> tuple[float, float, float, float, float]:
        u = 1.0 - t
        bx = u * u * rp0[0] + 2.0 * u * t * rp1[0] + t * t * rp2[0]
        by = u * u * rp0[1] + 2.0 * u * t * rp1[1] + t * t * rp2[1]
        bz = u * u * rp0[2] + 2.0 * u * t * rp1[2] + t * t * rp2[2]
        tx = 2.0 * u * (rp1[0] - rp0[0]) + 2.0 * t * (rp2[0] - rp1[0])
        ty = 2.0 * u * (rp1[1] - rp0[1]) + 2.0 * t * (rp2[1] - rp1[1])
        tl = max(1e-6, math.hypot(tx, ty))
        return bx, by, bz, -ty / tl, tx / tl

    ramp_ring = (
        (-2.00, 0.00), (2.00, 0.00), (3.00, 0.90), (3.40, 0.96),
        (3.40, 1.54), (3.12, 1.54), (3.12, 1.00), (-3.12, 1.00),
        (-3.12, 1.54), (-3.40, 1.54), (-3.40, 0.96), (-3.00, 0.90),
    )
    ramp_mats = (
        bm["soffit"], bm["web"], bm["soffit"], bm["fascia"], bm["fascia"], bm["web"],
        bm["asphalt"], bm["web"], bm["fascia"], bm["fascia"], bm["soffit"], bm["web"],
    )
    nr = len(ramp_ring)
    n_rt = 18
    rv = []
    for k in range(n_rt + 1):
        bx, by, bz, nx, ny = east_ramp(k / n_rt)
        for u_off, dz_off in ramp_ring:
            rv.append((bx + nx * u_off, by + ny * u_off, bz + dz_off))
    rf, rfm = [], []
    for k in range(n_rt):
        ba, bb = k * nr, (k + 1) * nr
        for i in range(nr):
            j = (i + 1) % nr
            rf.append((ba + i, ba + j, bb + j, bb + i))
            rfm.append(ramp_mats[i])
    root.mesh(rv, rf, rfm)
    for tp in (0.14, 0.36, 0.68, 0.90):
        bx, by, bz, nx, ny = east_ramp(tp)
        if not (165.5 <= bx <= 182.5):
            root.cylinder((bx, by, 0.14), (bx, by, bz - 0.66), 0.54, bm["pier"], segments=14)
            root.box((bx, by, bz - 0.34), (4.10, 1.24, 0.64), bm["cap"], local_yaw=math.atan2(ny, nx))

    # -------------------------------------------------------------------------
    # 3. EASTERN WINTER TREE BELT, LAMPS, DISTANT TRAFFIC & FLANKING SKYLINE
    #    (No duplicate IKEA megastore; all 4 ring-road carriageways remain open!)
    # -------------------------------------------------------------------------
    for lx_lamp in (158.0, 202.0):
        if _in_ctx(lx_lamp, 5.4, 6.0):
            curved_twin_lamp(root, steel_galv, lamp_emit, lx_lamp, 5.4, z0=0.22, yaw=0.0, height=11.6)

    for idx, tx in enumerate(range(144, 224, 13)):
        ty = 45.2 + (idx % 2) * 1.6
        if _in_ctx(float(tx), ty, 6.0) and not (165.0 <= tx <= 183.0):
            winter_street_tree(
                root.child((float(tx), ty, 0.15)),
                Random(71400 + idx),
                bark,
                twig,
                scale=rng.uniform(0.92, 1.08),
                fine_branches=False,
            )
            if idx % 2 == 0:
                evergreen_cypress(
                    root.child((float(tx) + 2.2, 47.4, 0.15)),
                    Random(71440 + idx),
                    bark,
                    pines,
                    height=4.8,
                    radius=1.2,
                )

    # NE distant setback background blocks ONLY far behind the winter park belt (ly >= 106 m, leaving w996319871 parcel open!)
    ne_ctx_blocks = (
        (68.0, 96.0, 108.0, 126.0, 26.5, "res_ivory"),
        (104.0, 130.0, 106.0, 124.0, 24.8, "res_cream"),
        (184.0, 204.0, 58.0, 74.0, 20.8, "charcoal_tower"),
        (172.0, 214.0, -27.5, -13.5, 16.2, "cool_office"),
    )
    for idx, (x0, x1, y0, y1, h, wk) in enumerate(ne_ctx_blocks):
        if _in_ctx(x1, y1, 3.0) and _in_ctx(x0, y0, 3.0):
            f_dir = "ne" if y1 < 0.0 else "sw"
            horizon_urban_building(root, lp, x0, x1, y0, y1, h, wk, "res_trim", face_dir=f_dir, seed=510 + idx)

    # Distant ring-road & eastern overpass traffic visible in Ref_SYQ_01_facade & Main underpass vista
    tm = traffic_palette(ir, prefix="SI_CT_")
    car(root.child((162.0, 14.3, 0.0), 0.0), tm, tm["bone"], tall=False)
    car(root.child((186.0, 10.7, 0.0), 0.0), tm, tm["silver_warm"], tall=True)
    car(root.child((168.0, 24.4, 0.0), math.pi), tm, tm["pearl"], tall=False)
    car(root.child((172.5, 26.0, 8.85), math.pi * 0.5), tm, tm["pearl"], tall=False)
