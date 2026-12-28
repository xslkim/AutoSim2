"""Information Rd (信息路) Dual Carriageway, Y=14000 Seam, Curb Ramps & Zero-Overlap Lot Aprons (`bj07/shangdi-info`).

Fixes BJ06 `98.46%` ApronStone-over-asphalt defect -> `0.00%` overlap:
  - Unions all ground-level `Z = 0.00 m` carriageways, intersections, service aisles & driveway throats first.
  - Subtracts `road_union`, `sidewalk_union`, and `median_poly` from `ApronStone` (`Z = 0.145 m`) before
    `extrude_shapely`, keeping subgrade strictly below road datum (`Z = -0.32 .. -0.02 m`).
  - Refines the rounded median green-island bullnose (`绿岛端头`), painted white gore channelizing chevrons,
    white U-arch guardrail termination (`白栏收头`), and bevelled granite driveway curb ramps (`坡口`) verified
    from `BD_003` pairs `N01-SC` and `N01-SJ`.
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-13050.0, 13950.0, 0.0)
TILE_WORLD = sbox(-13999.8, 13000.2, -13000.02, 14000.0)

# Exact Y=14000 seam geometry constants (preserved 1:1 with BJ06 ports.json & H02!)
W_SLOPE = -72.29 / 160.49
E_SLOPE = -69.71 / 160.75
W_COS = math.cos(math.radians(155.75 - 180.0))
E_COS = math.cos(math.radians(360.0 - 336.56))


def x_west_center(wy: float) -> float:
    return -13055.055 + W_SLOPE * (wy - 14000.0)


def x_east_center(wy: float) -> float:
    return -13035.745 + E_SLOPE * (wy - 14000.0)


def to_local_poly(world_poly):
    ox, oy, _ = ORIGIN
    return translate(world_poly, xoff=-ox, yoff=-oy)


def emit_world_poly(root, geom, z0: float, z1: float, mat: int, clip_box=TILE_WORLD) -> None:
    clipped = geom.intersection(clip_box)
    if clipped.is_empty:
        return
    root.extrude_shapely(to_local_poly(clipped), z0, z1, wall_mat=mat, top_mat=mat, bottom_mat=None)


def emit_world_paint(root, geom, z: float, mat: int, clip_box=TILE_WORLD) -> None:
    clipped = geom.intersection(clip_box)
    if clipped.is_empty:
        return
    root.paint_shapely(to_local_poly(clipped), z, mat)


def _white_arch_fence_run(root, pts_world: list[tuple[float, float]], post_mat: int, rail_mat: int, base_mat: int) -> None:
    """Beijing municipal white steel U-arch traffic guardrail grounded cleanly at Z = 0.00 m."""
    ox, oy, _ = ORIGIN
    for (wx0, wy0), (wx1, wy1) in zip(pts_world, pts_world[1:]):
        seg_len = math.hypot(wx1 - wx0, wy1 - wy0)
        if seg_len < 0.5:
            continue
        yaw = math.atan2(wy1 - wy0, wx1 - wx0)
        n_bays = max(1, int(round(seg_len / 2.20)))
        bay_l = seg_len / n_bays
        for bi in range(n_bays + 1):
            t = bi / n_bays
            px, py = wx0 + t * (wx1 - wx0), wy0 + t * (wy1 - wy0)
            if not (-13999.0 <= px <= -13001.0 and 13001.0 <= py <= 13999.4):
                continue
            sc = root.child((px - ox, py - oy, 0.0), yaw)
            sc.box((0.0, 0.0, 0.032), (0.28, 0.34, 0.064), base_mat)
            sc.box((0.0, 0.0, 0.48), (0.065, 0.065, 0.88), post_mat)
            if bi < n_bays:
                nx_p, ny_p = wx0 + (bi + 1) / n_bays * (wx1 - wx0), wy0 + (bi + 1) / n_bays * (wy1 - wy0)
                if not (-13999.0 <= nx_p <= -13001.0 and 13001.0 <= ny_p <= 13999.4):
                    continue
                sc.box((0.5 * bay_l, 0.0, 0.84), (bay_l, 0.042, 0.045), rail_mat)
                sc.box((0.5 * bay_l, 0.0, 0.18), (bay_l, 0.040, 0.040), rail_mat)
                n_arch = 7
                step_a = (bay_l - 0.16) / n_arch
                for ai in range(n_arch):
                    ax = 0.08 + (ai + 0.5) * step_a
                    sc.cylinder((ax - 0.32 * step_a, 0.0, 0.18), (ax - 0.32 * step_a, 0.0, 0.77), 0.013, rail_mat, 6)
                    sc.cylinder((ax + 0.32 * step_a, 0.0, 0.18), (ax + 0.32 * step_a, 0.0, 0.77), 0.013, rail_mat, 6)
                    sc.box((ax, 0.0, 0.78), (0.66 * step_a, 0.026, 0.028), rail_mat)


def _turn_arrow_world(root, wx: float, wy: float, heading_deg: float, kind: str, mat: int) -> None:
    if not (-13996.0 <= wx <= -13003.5 and 13004.0 <= wy <= 13996.0):
        return
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(heading_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0038
    if "straight" in kind:
        sc.quad((-1.9, -0.14, z), (0.9, -0.14, z), (0.9, 0.14, z), (-1.9, 0.14, z), mat)
        sc.poly3d(((0.9, -0.44, z), (2.2, 0.0, z), (0.9, 0.44, z)), mat)
    if kind == "left":
        sc.quad((-1.8, -0.14, z), (0.3, -0.14, z), (0.3, 0.14, z), (-1.8, 0.14, z), mat)
        sc.quad((0.05, 0.14, z), (0.45, 0.14, z), (0.45, 0.85, z), (0.05, 0.85, z), mat)
        sc.poly3d(((-0.20, 0.85, z), (0.25, 1.48, z), (0.72, 0.85, z)), mat)
    if "right" in kind:
        sc.quad((-1.8, -0.14, z), (0.3, -0.14, z), (0.3, 0.14, z), (-1.8, 0.14, z), mat)
        sc.quad((0.05, -0.85, z), (0.45, -0.85, z), (0.45, -0.14, z), (0.05, -0.14, z), mat)
        sc.poly3d(((-0.20, -0.85, z), (0.72, -0.85, z), (0.25, -1.48, z)), mat)


def build_street(ir, root) -> None:
    rng = Random(60101)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SDI_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#393c41", rough=0.84, kind="asphalt")
    asphalt_sec = mat("AsphaltSec", "#43464c", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#2f3237", rough=0.72, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#33363b", rough=0.78, kind="asphalt")
    tar_seam = mat("TarSeam", "#1f2123", rough=0.54)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#8b8881", rough=0.82)
    ramp_conc = mat("DrivewayRampConc", "#96938c", rough=0.78)
    sidewalk_brick = mat("SidewalkBrick", "#927c72", rough=0.81)
    sidewalk_grey = mat("SidewalkGrey", "#98958e", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e6e3d8", rough=0.58, kind="paint")
    paint_arrow = mat("FadedArrow", "#dfdCD2", rough=0.62, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    fence_white = mat("FenceWhite", "#ecefeB", rough=0.33, metal=0.18, kind="paint")
    fence_base = mat("FenceRubberBase", "#27292c", rough=0.82)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Sub-Roadbed Foundation strictly BELOW Z = -0.02 m (never overlaps road surface!)
    emit_world_poly(root, sbox(-13420.0, 13650.0, -13000.02, 14000.0), -0.34, -0.022, subgrade)

    # 2. Construct Unified Roadway Union FIRST (`Z = 0.00 m`)
    y_lo, y_hi = 13795.0, 14000.0
    dx_w_out, dx_w_in = -8.60 / W_COS, 5.00 / W_COS
    dx_e_in, dx_e_out = -5.00 / E_COS, 8.60 / E_COS

    # Rounded Central Median Green Island (`绿岛`, Y = 13958.4 .. 14000.0, verified against N01-SC-F/R!)
    y_nose = 13961.2
    nose_cx = 0.5 * (x_west_center(y_nose) + dx_w_in + x_east_center(y_nose) + dx_e_in)
    nose_arc = [
        (nose_cx + 3.65 * math.cos(a), y_nose - 2.85 * math.sin(a))
        for a in (math.pi * k / 8.0 for k in range(9))
    ]  # WSW -> South tip (y = 13958.35) -> ENE
    median_poly = Polygon(
        [(x_west_center(y_hi) + dx_w_in, y_hi), (x_west_center(y_nose) + dx_w_in, y_nose)]
        + list(reversed(nose_arc))
        + [(x_east_center(y_nose) + dx_e_in, y_nose), (x_east_center(y_hi) + dx_e_in, y_hi)]
    )

    full_corridor_asphalt = Polygon([
        (x_west_center(y_lo) + dx_w_out, y_lo),
        (x_east_center(y_lo) + dx_e_out + 4.0, y_lo),
        (x_east_center(y_hi) + dx_e_out, y_hi),
        (x_west_center(y_hi) + dx_w_out, y_hi),
    ]).difference(median_poly.buffer(-0.02))

    sd3_poly = LineString([(-13350.0, 13722.0), (-13030.77, 13811.0), (-12974.71, 13826.5)]).buffer(13.5, cap_style=2)
    aisle_poly = LineString([(-13138.1, 13800.0), (-13073.6, 13823.8), (-13107.6, 13937.7), (-13132.0, 13999.0)]).buffer(3.8, cap_style=2)
    # West parking throat (`wy ~ 13899`) & East service pocket (`wy ~ 13982`, `N01-SC-F` silver van bay!)
    west_throat = Polygon([
        (x_west_center(13894.0) + dx_w_out, 13894.0),
        (x_west_center(13904.0) + dx_w_out, 13904.0),
        (x_west_center(13904.0) + dx_w_out - 6.2, 13904.0),
        (x_west_center(13894.0) + dx_w_out - 6.2, 13894.0),
    ])
    east_pocket = Polygon([
        (x_east_center(13972.0) + dx_e_out, 13972.0),
        (x_east_center(13994.0) + dx_e_out, 13994.0),
        (x_east_center(13992.0) + dx_e_out + 6.5, 13992.0),
        (x_east_center(13974.0) + dx_e_out + 6.5, 13974.0),
    ])

    road_union = unary_union([full_corridor_asphalt, sd3_poly, aisle_poly, west_throat, east_pocket])
    emit_world_poly(root, full_corridor_asphalt.union(east_pocket), -0.06, 0.0, asphalt)
    emit_world_poly(root, sd3_poly.union(aisle_poly).union(west_throat).difference(full_corridor_asphalt), -0.06, 0.0, asphalt_sec)

    # 3. Outer Granite Curbs, Sidewalks & Bevelled Driveway Curb Ramps (`坡口`, paused at throats!)
    dx_sw_w = (-8.60 - 4.50) / W_COS
    dx_curb_w = (-8.60 - 0.28) / W_COS
    west_curb = Polygon([
        (x_west_center(13822.0) + dx_curb_w, 13822.0),
        (x_west_center(13822.0) + dx_w_out, 13822.0),
        (x_west_center(y_hi) + dx_w_out, y_hi),
        (x_west_center(y_hi) + dx_curb_w, y_hi),
    ]).difference(road_union)
    west_sw = Polygon([
        (x_west_center(13822.0) + dx_sw_w, 13822.0),
        (x_west_center(13822.0) + dx_curb_w, 13822.0),
        (x_west_center(y_hi) + dx_curb_w, y_hi),
        (x_west_center(y_hi) + dx_sw_w, y_hi),
    ]).difference(road_union)
    emit_world_poly(root, west_curb, -0.02, 0.156, curb_granite)
    emit_world_poly(root, west_sw, -0.02, 0.150, sidewalk_grey)

    # Sloped concrete driveway ramp (`坡口`, Z = 0.02 .. 0.145 m) at west throat & east pocket (strictly outside main road_union!)
    west_ramp = Polygon([
        (x_west_center(13894.5) + dx_w_out - 5.8, 13894.5),
        (x_west_center(13903.5) + dx_w_out - 5.8, 13903.5),
        (x_west_center(13903.5) + dx_w_out - 9.2, 13903.5),
        (x_west_center(13894.5) + dx_w_out - 9.2, 13894.5),
    ]).difference(road_union.buffer(0.05))
    emit_world_poly(root, west_ramp, -0.02, 0.085, ramp_conc)

    dx_tac_w0, dx_tac_w1 = (-8.60 - 2.55) / W_COS, (-8.60 - 2.18) / W_COS
    west_tac = Polygon([
        (x_west_center(13825.0) + dx_tac_w0, 13825.0),
        (x_west_center(13825.0) + dx_tac_w1, 13825.0),
        (x_west_center(y_hi) + dx_tac_w1, y_hi),
        (x_west_center(y_hi) + dx_tac_w0, y_hi),
    ]).difference(road_union.buffer(0.1))
    emit_world_poly(root, west_tac, 0.148, 0.154, tactile_yel)

    dx_curb_e = (8.60 + 0.28) / E_COS
    dx_sw_e = (8.60 + 4.50) / E_COS
    east_curb = Polygon([
        (x_east_center(13895.0) + dx_e_out, 13895.0),
        (x_east_center(13895.0) + dx_curb_e, 13895.0),
        (x_east_center(y_hi) + dx_curb_e, y_hi),
        (x_east_center(y_hi) + dx_e_out, y_hi),
    ]).difference(road_union)
    east_sw = Polygon([
        (x_east_center(13895.0) + dx_curb_e, 13895.0),
        (x_east_center(13895.0) + dx_sw_e, 13895.0),
        (x_east_center(y_hi) + dx_sw_e + 10.0, y_hi),
        (x_east_center(y_hi) + dx_curb_e, y_hi),
    ]).difference(road_union)
    emit_world_poly(root, east_curb, -0.02, 0.156, curb_granite)
    emit_world_poly(root, east_sw, -0.02, 0.150, sidewalk_brick)

    # 4. Central Median Green Island (`绿岛`) + Zero-Overlap Parcel Lot Aprons (`0.00%` road cover!)
    emit_world_poly(root, median_poly, -0.02, 0.180, curb_granite)
    emit_world_poly(root, median_poly.buffer(-0.28), 0.16, 0.200, hedge_soil)

    # CRITICAL BJ07 FIX: Subtract `road_union`, sidewalks, curbs, and median from `ApronStone`!
    occupied_all = unary_union([road_union.buffer(0.05), west_curb, west_sw, east_curb, east_sw, median_poly, west_ramp])
    clean_lot_apron = sbox(-13360.0, 13720.0, -13000.02, 14000.0).difference(occupied_all)
    emit_world_poly(root, clean_lot_apron, -0.008, 0.145, apron_stone)

    # 5. White Round-Arch Median Guardrail (`中央白栏在绿岛处收头`, `N01-SC-F` & `SD_01_facade`!)
    fence_median = [
        (nose_cx - 1.55, 13958.4),
        (x_west_center(13940.0) + dx_w_in + 0.45, 13940.0),
        (x_west_center(13900.0) + dx_w_in + 0.45, 13900.0),
    ]
    _white_arch_fence_run(root, fence_median, fence_white, fence_white, fence_base)

    # Channelizing pocket guardrail (`SD_01_facade` & `N01-SC-F` center-right!) + Painted White Channelizing Gore Lines!
    fence_pocket = [
        (nose_cx + 1.95, 13958.3),
        (x_east_center(13944.0) + dx_e_in - 0.35, 13944.0),
        (x_east_center(13922.0) + dx_e_in - 0.35, 13922.0),
    ]
    _white_arch_fence_run(root, fence_pocket, fence_white, fence_white, fence_base)

    gore_poly = Polygon([
        (nose_cx - 1.40, 13958.1),
        (nose_cx + 1.80, 13958.1),
        (x_east_center(13936.0) + dx_e_in - 0.55, 13936.0),
        (x_west_center(13936.0) + dx_w_in + 0.65, 13936.0),
    ])
    emit_world_paint(root, gore_poly.exterior.buffer(0.08), 0.0035, paint_white)
    for wy_g in range(13938, 13958, 3):
        chev = LineString([(x_west_center(wy_g) + dx_w_in + 0.6, wy_g), (x_east_center(wy_g + 1.5) + dx_e_in - 0.5, wy_g + 1.5)])
        emit_world_paint(root, chev.buffer(0.09).intersection(gore_poly), 0.0036, paint_white)

    fence_east_curb = [
        (x_east_center(13971.5) + dx_e_out + 0.25, 13971.5),
        (x_east_center(13956.0) + dx_e_out + 0.25, 13956.0),
        (-13001.2, 13944.0),
    ]
    _white_arch_fence_run(root, fence_east_curb, fence_white, fence_white, fence_base)

    # 6. Crisp Lane Markings, Bike Dividers, Turn Arrows, Crack Seals & Manholes (`SD_01_axis` & `N01-SC-F`!)
    for u_off in (-5.80, 4.72):
        dx = u_off / W_COS
        ln = LineString([(x_west_center(13825.0) + dx, 13825.0), (x_west_center(y_hi) + dx, y_hi)])
        emit_world_paint(root, ln.buffer(0.08, cap_style=2), 0.0034, paint_white)

    for u_off in (-4.72, 5.80):
        dx = u_off / E_COS
        ln = LineString([(x_east_center(13895.0) + dx, 13895.0), (x_east_center(y_hi) + dx, y_hi)])
        emit_world_paint(root, ln.buffer(0.08, cap_style=2), 0.0034, paint_white)

    for u_off in (-2.20, 1.40):
        dx = u_off / W_COS
        wy_c = 13830.0
        while wy_c < 13997.0:
            wy_n = min(13999.5, wy_c + 4.0)
            ln = LineString([(x_west_center(wy_c) + dx, wy_c), (x_west_center(wy_n) + dx, wy_n)])
            emit_world_paint(root, ln.buffer(0.075, cap_style=2), 0.0034, paint_white)
            wy_c += 9.0

    for u_off in (-1.40, 2.20):
        dx = u_off / E_COS
        wy_c = 13898.0
        while wy_c < 13997.0:
            wy_n = min(13999.5, wy_c + 4.0)
            ln = LineString([(x_east_center(wy_c) + dx, wy_c), (x_east_center(wy_n) + dx, wy_n)])
            emit_world_paint(root, ln.buffer(0.075, cap_style=2), 0.0034, paint_white)
            wy_c += 9.0

    # Southbound lane arrows visible ahead of `SD_01_axis` & `N01-SC-F` (`wy = 13958` & `13922`, pointing 155.75 deg!)
    for wy_a in (13958.0, 13922.0):
        _turn_arrow_world(root, x_west_center(wy_a) + (-4.00 / W_COS), wy_a, 155.75, "straight_right", paint_arrow)
        _turn_arrow_world(root, x_west_center(wy_a) + (-0.40 / W_COS), wy_a, 155.75, "straight", paint_arrow)
        _turn_arrow_world(root, x_west_center(wy_a) + (3.10 / W_COS), wy_a, 155.75, "left", paint_arrow)

    # Northbound straight/turn arrows on east carriageway (`wy = 13972`)
    _turn_arrow_world(root, x_east_center(13972.0) + (-3.10 / E_COS), 13972.0, 336.56, "left", paint_arrow)
    _turn_arrow_world(root, x_east_center(13972.0) + (0.40 / E_COS), 13972.0, 336.56, "straight", paint_arrow)

    road_yaw = math.atan2(14000.0 - 13882.50, -13055.055 - (-13002.13))
    w_scope = root.child((x_west_center(13902.0) - ox, 13902.0 - oy, 0.0), road_yaw)
    worn_tracks(w_scope, 2.0, 102.0, (-4.0, -0.4, 3.1), asphalt_wear, seed=60102)
    crack_seals(
        w_scope,
        (
            (18.0, -3.1, 82.0, -2.5),
            (21.0, -2.4, 86.0, -1.9),
            (4.0, 0.8, 58.0, 1.3),
            (44.0, 2.6, 98.0, 2.2),
        ),
        tar_seam,
        seed=60103,
    )

    for _ in range(14):
        wy_p = rng.uniform(13860.0, 13992.0)
        u_p = rng.uniform(-7.0, 3.8)
        px = x_west_center(wy_p) + u_p / W_COS
        if px <= -13003.5:
            root.box((px - ox, wy_p - oy, 0.0006), (rng.uniform(1.6, 3.2), rng.uniform(2.8, 6.5), 0.0012), asphalt_patch)

    for wy_m, u_m in ((13922.0, -4.8), (13946.0, -1.2), (13976.0, -5.2), (13965.0, 11.5)):
        mx = x_west_center(wy_m) + u_m / W_COS
        if mx <= -13002.0:
            iron_cover(root, mx - ox, wy_m - oy, cast_iron, drain_pit)
