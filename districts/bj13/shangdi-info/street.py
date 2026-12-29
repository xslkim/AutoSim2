"""BJ13 H01 `shangdi-info`: Full-Boundary `X=-13000 / Y=14000` Closure, 3rd St Divergence Throat & 3-Lane + Bike Band.

BJ13 Upgrades (`BD_010 H01-SJ-F/R`, `docs/parallel/BJ13-work.md` #3):
  1. Preserves exact `Y = 14000.0` dual-carriageway cross-section (`[-13064.487, -13049.571]` and `[-13041.195, -13026.371]`)
     and `8.376 m` central median island (`< 0.001 m` match with frozen BJ13 `H02 shangdi-five`).
  2. Extends all inside-tile (`[-14000, 13000, -13000, 14000]`) roads, curbs, sidewalks, Shichuang west forecourt plinths,
     white central U-arch guardrail, 3 northbound motor lanes + `#6f3c37` dark-red slow lane (`三股北行加慢行带`), and the
     Shangdi 3rd St right-turn divergence throat (`分流口`, `w174646967` V-chevron gore + curbed triangular island) cleanly
     right up to the `X = -13000.0` east boundary and `Y = 14000.0` north boundary (`TILE_WORLD` zero-gap clip).
  3. Verifies via `H01-SJ-F/R` that the central white U-arch guardrail runs continuously to `X = -13000.0` inside `core`
     and terminates cleanly at the Shangdi 3rd St north zebra crosswalk (`Y = 13835.2`), paired with the NE triangular
     green island (`东北绿岛`).
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-13050.0, 13950.0, 0.0)
TILE_WORLD = sbox(-13999.98, 13000.02, -13000.01, 13999.99)

W_SLOPE = -72.29 / 160.49
E_SLOPE = -69.71 / 160.75
W_COS = math.cos(math.radians(155.75 - 180.0))
E_COS = math.cos(math.radians(360.0 - 336.56))

SD3_WB_PTS = [(-12979.04, 13827.78), (-13030.77, 13811.00), (-13136.25, 13776.73), (-13295.25, 13730.12)]
SD3_EB_PTS = [(-13290.96, 13714.74), (-13132.43, 13764.92), (-13030.23, 13797.42), (-12974.71, 13815.07)]
SLIP_W_3RD_PTS = [(-12999.80, 13898.50), (-13004.50, 13888.00), (-13016.20, 13850.50), (-13030.77, 13811.00)]
SLIP_S_3RD_PTS = [(-13030.23, 13797.42), (-12992.38, 13779.79), (-12973.50, 13760.00)]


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
    """Emit Beijing white round-arch road guardrail clipped cleanly right up to `X = -13000.0` (`<= -13000.04`)."""
    ox, oy, _ = ORIGIN
    core_box = sbox(-13999.5, 13000.5, -13000.26, 13999.6)
    for (wx0, wy0), (wx1, wy1) in zip(pts_world, pts_world[1:]):
        clipped_ln = LineString([(wx0, wy0), (wx1, wy1)]).intersection(core_box)
        if clipped_ln.is_empty or clipped_ln.length < 0.35:
            continue
        c_pts = list(clipped_ln.coords)
        cx0, cy0 = c_pts[0]
        cx1, cy1 = c_pts[-1]
        seg_len = math.hypot(cx1 - cx0, cy1 - cy0)
        yaw = math.atan2(cy1 - cy0, cx1 - cx0)
        n_bays = max(1, int(round(seg_len / 2.15)))
        bay_l = seg_len / n_bays
        for bi in range(n_bays + 1):
            t = bi / n_bays
            px, py = cx0 + t * (cx1 - cx0), cy0 + t * (cy1 - cy0)
            sc = root.child((px - ox, py - oy, 0.0), yaw)
            sc.box((0.0, 0.0, 0.032), (0.28, 0.34, 0.064), base_mat)
            sc.box((0.0, 0.0, 0.48), (0.065, 0.065, 0.88), post_mat)
            if bi < n_bays:
                sc.box((0.5 * bay_l, 0.0, 0.84), (bay_l, 0.042, 0.045), rail_mat)
                sc.box((0.5 * bay_l, 0.0, 0.18), (bay_l, 0.040, 0.040), rail_mat)
                n_arch = max(3, int(round(bay_l / 0.30)))
                step_a = (bay_l - 0.14) / n_arch
                for ai in range(n_arch):
                    ax = 0.07 + (ai + 0.5) * step_a
                    sc.cylinder((ax - 0.32 * step_a, 0.0, 0.18), (ax - 0.32 * step_a, 0.0, 0.77), 0.013, rail_mat, 6)
                    sc.cylinder((ax + 0.32 * step_a, 0.0, 0.18), (ax + 0.32 * step_a, 0.0, 0.77), 0.013, rail_mat, 6)
                    sc.box((ax, 0.0, 0.78), (0.66 * step_a, 0.026, 0.028), rail_mat)


def _turn_arrow_world(root, wx: float, wy: float, heading_deg: float, kind: str, mat: int) -> None:
    if not (-13996.0 <= wx <= -13002.6 and 13004.0 <= wy <= 13996.0):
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


def _bike_symbol_world(root, wx: float, wy: float, heading_deg: float, mat: int) -> None:
    if not (-13996.0 <= wx <= -13002.2 and 13004.0 <= wy <= 13997.0):
        return
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(heading_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0037
    for cx_w in (-0.56, 0.56):
        sc.cylinder((cx_w, 0.0, z - 0.0005), (cx_w, 0.0, z), 0.32, mat, 12)
    sc.quad((-0.56, -0.05, z), (0.05, 0.22, z), (0.05, 0.29, z), (-0.56, 0.02, z), mat)
    sc.quad((0.05, 0.22, z), (0.56, -0.03, z), (0.56, 0.04, z), (0.05, 0.29, z), mat)
    sc.quad((1.15, -0.08, z), (2.05, -0.08, z), (2.05, 0.08, z), (1.15, 0.08, z), mat)
    sc.poly3d(((2.05, -0.24, z), (2.65, 0.0, z), (2.05, 0.24, z)), mat)


def build_road_geometry():
    """Return `(full_corridor_asphalt, east_pocket, sec_roads, road_union, median_poly, sd3_med_poly, slip_island_poly)`."""
    y_lo, y_hi = 13812.0, 14000.0
    dx_w_out, dx_w_in = -8.60 / W_COS, 5.00 / W_COS
    dx_e_in, dx_e_out = -5.00 / E_COS, 8.60 / E_COS

    y_nose = 13961.2
    nose_cx = 0.5 * (x_west_center(y_nose) + dx_w_in + x_east_center(y_nose) + dx_e_in)
    nose_arc = [
        (nose_cx + 3.65 * math.cos(a), y_nose - 2.85 * math.sin(a))
        for a in (math.pi * k / 8.0 for k in range(9))
    ]
    median_poly = Polygon(
        [(x_west_center(y_hi) + dx_w_in, y_hi), (x_west_center(y_nose) + dx_w_in, y_nose)]
        + list(reversed(nose_arc))
        + [(x_east_center(y_nose) + dx_e_in, y_nose), (x_east_center(y_hi) + dx_e_in, y_hi)]
    )

    slip_w_3rd = LineString(SLIP_W_3RD_PTS).buffer(5.2, cap_style=2, join_style=2)
    slip_s_3rd = LineString(SLIP_S_3RD_PTS).buffer(5.1, cap_style=2, join_style=2)
    # Channelized 3rd St right-turn divergence island (`分流口三角绿岛`), extending cleanly right across `X = -13000.0`!
    slip_island_raw = Polygon([
        (-13008.6, 13860.5),
        (-12998.0, 13838.0),
        (-12998.0, 13824.5),
        (-13021.0, 13818.0),
    ])

    sd3_wb = LineString(SD3_WB_PTS).buffer(6.0, cap_style=2, join_style=2)
    sd3_eb = LineString(SD3_EB_PTS).buffer(6.0, cap_style=2, join_style=2)
    sd3_junc_openings = unary_union([
        sbox(-13024.0, 13788.0, -12970.0, 13834.0),
        LineString([(-13136.25, 13776.73), (-13132.43, 13764.92)]).buffer(6.5),
    ])

    # Exact `median_poly` subtraction keeps Y = 13999.9 profile 1:1 with H02 (<0.001 m)!
    info_corridor_raw = Polygon([
        (x_west_center(y_lo) + dx_w_out, y_lo),
        (x_east_center(y_lo) + dx_e_out + 4.0, y_lo),
        (x_east_center(y_hi) + dx_e_out, y_hi),
        (x_west_center(y_hi) + dx_w_out, y_hi),
    ])
    slip_island_poly = (
        slip_island_raw.difference(slip_w_3rd.buffer(0.35))
        .difference(sd3_wb.buffer(0.35))
        .difference(
            Polygon([
                (x_west_center(13820.0) - 2.0, 13820.0),
                (x_east_center(13820.0) + dx_e_out + 4.0, 13820.0),
                (x_east_center(13890.0) + dx_e_out, 13890.0),
                (x_west_center(13890.0) - 2.0, 13890.0),
            ])
        )
        .buffer(-0.45, join_style=1)
        .buffer(0.45, join_style=1)
    )
    full_corridor_asphalt = info_corridor_raw.union(slip_w_3rd).difference(median_poly).difference(slip_island_poly)

    aisle_poly = LineString([(-13138.1, 13782.0), (-13073.6, 13808.0), (-13073.6, 13823.8), (-13107.6, 13937.7), (-13132.0, 14000.0)]).buffer(3.8, cap_style=2)
    aisle_south_w = LineString([(-13245.7, 13763.9), (-13176.0, 13783.6), (-13142.2, 13798.5)]).buffer(3.6, cap_style=2)
    sdw_west = LineString([(-13295.25, 13730.12), (-13316.90, 13802.16), (-13368.44, 13952.46)]).buffer(7.0, cap_style=2)

    west_throat = Polygon([
        (x_west_center(13894.0) + dx_w_out, 13894.0),
        (x_west_center(13904.0) + dx_w_out, 13904.0),
        (x_west_center(13904.0) + dx_w_out - 7.5, 13904.0),
        (x_west_center(13894.0) + dx_w_out - 7.5, 13894.0),
    ])
    south_west_throat = Polygon([
        (x_west_center(13861.5) + dx_w_out, 13861.5),
        (x_west_center(13870.5) + dx_w_out, 13870.5),
        (x_west_center(13870.5) + dx_w_out - 7.5, 13870.5),
        (x_west_center(13861.5) + dx_w_out - 7.5, 13861.5),
    ])
    sd3_campus_throat = LineString([(-13070.5, 13798.0), (-13075.5, 13825.0)]).buffer(4.6, cap_style=2)

    # Shichuang forecourt service throat & east drop-off pocket brought cleanly to `X = -13000.0`!
    east_pocket = Polygon([
        (x_east_center(13972.0) + dx_e_out, 13972.0),
        (x_east_center(13991.5) + dx_e_out, 13991.5),
        (x_east_center(13990.0) + dx_e_out + 7.2, 13990.0),
        (x_east_center(13974.0) + dx_e_out + 7.2, 13974.0),
    ])

    sec_roads = unary_union([
        sd3_wb, sd3_eb, sd3_junc_openings, slip_s_3rd,
        aisle_poly, aisle_south_w, sdw_west,
        west_throat, south_west_throat, sd3_campus_throat,
    ]).difference(median_poly).difference(slip_island_poly)

    road_union = unary_union([full_corridor_asphalt, east_pocket, sec_roads])
    sd3_med_poly = Polygon(list(SD3_WB_PTS) + list(reversed(SD3_EB_PTS))).buffer(0).difference(road_union.buffer(0.08))
    return full_corridor_asphalt, east_pocket, sec_roads, road_union, median_poly, sd3_med_poly, slip_island_poly


def build_street(ir, root) -> None:
    rng = Random(60101)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SDI_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#393c41", rough=0.84, kind="asphalt")
    asphalt_sec = mat("AsphaltSec", "#43464c", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#2f3237", rough=0.72, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#33363b", rough=0.78, kind="asphalt")
    bike_red = mat("BikeLaneDarkRed", "#6f3c37", rough=0.80, kind="asphalt")
    tar_seam = mat("TarSeam", "#1f2123", rough=0.54)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#8b8881", rough=0.82)
    forecourt_granite = mat("ShichuangForecourtGranite", "#9c978e", rough=0.74, kind="stone")
    forecourt_asph = mat("ShichuangForecourtLot", "#4c4f56", rough=0.82, kind="asphalt")
    ramp_conc = mat("DrivewayRampConc", "#96938c", rough=0.78)
    sidewalk_brick = mat("SidewalkBrick", "#986f64", rough=0.80)
    bus_paver = mat("BusPlatformBrick", "#a8776a", rough=0.76)
    sidewalk_grey = mat("SidewalkGrey", "#98958e", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)
    island_hedge = mat("IslandHedge", "#324428", rough=0.82, kind="leaf")
    park_lawn = mat("SouthGardenLawn", "#5f6447", rough=0.90, kind="leaf")

    paint_white = mat("WhiteLine", "#e6e3d8", rough=0.58, kind="paint")
    paint_yel = mat("BusBayYellow", "#dca92c", rough=0.56, kind="paint")
    paint_arrow = mat("FadedArrow", "#dfdcd2", rough=0.62, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    fence_white = mat("FenceWhite", "#ecefeb", rough=0.33, metal=0.18, kind="paint")
    fence_base = mat("FenceRubberBase", "#27292c", rough=0.82)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    emit_world_poly(root, sbox(-13480.0, 13520.0, -13000.0, 14000.0), -0.34, -0.022, subgrade)

    y_hi = 14000.0
    dx_w_out, dx_w_in = -8.60 / W_COS, 5.00 / W_COS
    dx_e_in, dx_e_out = -5.00 / E_COS, 8.60 / E_COS
    full_corridor_asphalt, east_pocket, sec_roads, road_union, median_poly, sd3_med_poly, slip_island_poly = build_road_geometry()

    emit_world_poly(root, full_corridor_asphalt.union(east_pocket), -0.06, 0.0, asphalt)
    emit_world_poly(root, sec_roads.difference(full_corridor_asphalt.union(east_pocket)), -0.06, 0.0, asphalt_sec)

    # Verified Outer Dark-Red Non-Motorized Bicycle Band (`三股北行加慢行带`, `BD_010 H01-SJ-F` & matching H02 at `Y = 14000.0`!)
    # Runs all the way from Shangdi 3rd St north crosswalk (`Y = 13835.2`, clipped cleanly at `X = -13000.0`) to `Y = 14000.0`!
    east_bus_gap = sbox(-13050.0, 13947.5, -13000.0, 13966.0)
    east_bike_band = Polygon([
        (x_east_center(13835.2) + 5.86 / E_COS, 13835.2),
        (x_east_center(13835.2) + 8.54 / E_COS, 13835.2),
        (x_east_center(y_hi) + 8.54 / E_COS, y_hi),
        (x_east_center(y_hi) + 5.86 / E_COS, y_hi),
    ]).intersection(road_union).difference(east_bus_gap)
    emit_world_paint(root, east_bike_band, 0.0022, bike_red)

    # Also paint dark-red bike band along the right-turn divergence throat (`分流口慢行边带`, `H01-SJ-F` foreground left!)
    slip_bike_band = (
        LineString(SLIP_W_3RD_PTS).parallel_offset(3.65, "right").buffer(1.15, cap_style=2)
        .intersection(road_union)
        .intersection(sbox(-13040.0, 13824.0, -13000.0, 13888.0))
    )
    emit_world_paint(root, slip_bike_band, 0.0022, bike_red)
    for wy_bs in (13936.0, 13984.0):
        _bike_symbol_world(root, x_east_center(wy_bs) + 7.20 / E_COS, wy_bs, 336.56, paint_white)
    _bike_symbol_world(root, -13018.8, 13845.5, 199.0, paint_white)

    # 3. Outer Granite Curbs, Set-Back South-of-3rd-St West Promenade (`H01-SJ-R`), Bus Platforms & Shichuang Forecourt to `X = -13000.0`!
    dx_sw_w = (-8.60 - 4.60) / W_COS
    dx_curb_w = (-8.60 - 0.28) / W_COS
    west_curb_n = Polygon([
        (x_west_center(13880.0) + dx_curb_w, 13880.0),
        (x_west_center(13880.0) + dx_w_out, 13880.0),
        (x_west_center(y_hi) + dx_w_out, y_hi),
        (x_west_center(y_hi) + dx_curb_w, y_hi),
    ])
    west_sw_n = Polygon([
        (x_west_center(13880.0) + dx_sw_w, 13880.0),
        (x_west_center(13880.0) + dx_curb_w, 13880.0),
        (x_west_center(y_hi) + dx_curb_w, y_hi),
        (x_west_center(y_hi) + dx_sw_w, y_hi),
    ])
    slip_and_sd3 = unary_union([
        LineString(SLIP_W_3RD_PTS).buffer(5.2, cap_style=2),
        LineString(SD3_WB_PTS).buffer(6.0, cap_style=2),
        LineString(SD3_EB_PTS).buffer(6.0, cap_style=2),
        LineString(SLIP_S_3RD_PTS).buffer(5.1, cap_style=2),
    ])
    sw_3rd_south_setback = Polygon([
        (-13042.0, 13788.0), (-13000.0, 13772.0), (-13000.0, 13792.0), (-13034.0, 13802.0),
    ]).difference(road_union.buffer(0.32))

    south_curb_ring = slip_and_sd3.buffer(0.32).difference(road_union.buffer(0.05)).difference(sd3_med_poly.buffer(0.05)).difference(slip_island_poly.buffer(0.05))
    south_sw_ring = slip_and_sd3.buffer(5.40).difference(slip_and_sd3.buffer(0.32)).union(sw_3rd_south_setback).difference(
        road_union.buffer(0.06)
    ).difference(sd3_med_poly.buffer(0.10)).difference(slip_island_poly.buffer(0.10))

    west_curb = west_curb_n.union(south_curb_ring).difference(road_union.buffer(0.05))
    west_sw = west_sw_n.union(south_sw_ring).difference(road_union.buffer(0.06)).difference(west_curb)
    emit_world_poly(root, west_curb, -0.02, 0.156, curb_granite)
    emit_world_poly(root, west_sw, -0.02, 0.150, sidewalk_grey)

    sw_garden_setback = Polygon([
        (-13085.0, 13764.0), (-13000.0, 13734.0), (-13000.0, 13776.0), (-13075.0, 13792.0),
    ]).difference(road_union.buffer(0.4)).difference(west_curb).difference(west_sw)
    emit_world_poly(root, sw_garden_setback, -0.01, 0.155, park_lawn)

    for y_rp0, y_rp1 in ((13894.5, 13903.5), (13862.0, 13870.0)):
        w_ramp = Polygon([
            (x_west_center(y_rp0) + dx_w_out - 7.3, y_rp0),
            (x_west_center(y_rp1) + dx_w_out - 7.3, y_rp1),
            (x_west_center(y_rp1) + dx_w_out - 10.5, y_rp1),
            (x_west_center(y_rp0) + dx_w_out - 10.5, y_rp0),
        ]).difference(road_union.buffer(0.05))
        emit_world_poly(root, w_ramp, -0.02, 0.085, ramp_conc)

    dx_tac_w0, dx_tac_w1 = (-8.60 - 2.55) / W_COS, (-8.60 - 2.18) / W_COS
    west_tac = Polygon([
        (x_west_center(13880.0) + dx_tac_w0, 13880.0),
        (x_west_center(13880.0) + dx_tac_w1, 13880.0),
        (x_west_center(y_hi) + dx_tac_w1, y_hi),
        (x_west_center(y_hi) + dx_tac_w0, y_hi),
    ]).union(
        slip_and_sd3.buffer(2.35).difference(slip_and_sd3.buffer(2.00)).intersection(sbox(-13250.0, 13700.0, -13000.0, 13882.0))
    ).difference(road_union.buffer(0.25))
    emit_world_poly(root, west_tac, 0.148, 0.154, tactile_yel)

    dx_curb_e = (8.60 + 0.28) / E_COS
    dx_sw_e = (8.60 + 4.80) / E_COS
    east_curb = Polygon([
        (x_east_center(13824.0) + dx_e_out, 13824.0),
        (x_east_center(13824.0) + dx_curb_e, 13824.0),
        (x_east_center(y_hi) + dx_curb_e, y_hi),
        (x_east_center(y_hi) + dx_e_out, y_hi),
    ]).difference(road_union.buffer(0.05))
    east_sw = Polygon([
        (x_east_center(13824.0) + dx_curb_e, 13824.0),
        (x_east_center(13824.0) + dx_sw_e, 13824.0),
        (x_east_center(y_hi) + dx_sw_e, y_hi),
        (x_east_center(y_hi) + dx_curb_e, y_hi),
    ]).difference(road_union.buffer(0.06))
    emit_world_poly(root, east_curb, -0.02, 0.156, curb_granite)
    emit_world_poly(root, east_sw, -0.02, 0.150, sidewalk_brick)

    dx_tac_e0, dx_tac_e1 = (8.60 + 2.15) / E_COS, (8.60 + 2.52) / E_COS
    east_tac = Polygon([
        (x_east_center(13940.0) + dx_tac_e0, 13940.0),
        (x_east_center(13940.0) + dx_tac_e1, 13940.0),
        (x_east_center(y_hi) + dx_tac_e1, y_hi),
        (x_east_center(y_hi) + dx_tac_e0, y_hi),
    ]).difference(road_union.buffer(0.25))
    emit_world_poly(root, east_tac, 0.148, 0.154, tactile_yel)

    # Shichuang Open Forecourt Granite Plaza & Off-Road Surface Parking Apron brought cleanly to `X = -13000.0, Y = 14000.0`!
    shichuang_forecourt_plaza = sbox(-13025.0, 13942.0, -13000.0, 14000.0).difference(
        unary_union([road_union.buffer(0.08), east_curb.buffer(0.02), east_sw.buffer(0.02)])
    )
    shichuang_forecourt_lot = Polygon([
        (-13012.5, 13948.0), (-13000.0, 13948.0), (-13000.0, 13992.0), (-13017.0, 13992.0),
    ]).intersection(shichuang_forecourt_plaza)
    emit_world_poly(root, shichuang_forecourt_plaza.difference(shichuang_forecourt_lot), -0.01, 0.148, forecourt_granite)
    emit_world_poly(root, shichuang_forecourt_lot, -0.01, 0.146, forecourt_asph)
    for wy_st in (13954.0, 13959.2, 13964.4, 13975.0, 13980.2, 13985.4):
        st_ln = LineString([(-13012.0, wy_st), (-13000.2, wy_st)]).buffer(0.06).intersection(shichuang_forecourt_lot)
        emit_world_paint(root, st_ln, 0.148, paint_white)

    west_bus_plat = Polygon([
        (x_west_center(13908.0) + (-12.8 / W_COS), 13908.0),
        (x_west_center(13908.0) + dx_curb_w, 13908.0),
        (x_west_center(13926.0) + dx_curb_w, 13926.0),
        (x_west_center(13926.0) + (-12.8 / W_COS), 13926.0),
    ]).difference(road_union.buffer(0.05))
    east_bus_plat = Polygon([
        (x_east_center(13947.5) + dx_curb_e, 13947.5),
        (x_east_center(13947.5) + (12.8 / E_COS), 13947.5),
        (x_east_center(13965.5) + (12.8 / E_COS), 13965.5),
        (x_east_center(13965.5) + dx_curb_e, 13965.5),
    ]).difference(road_union.buffer(0.05))
    emit_world_poly(root, west_bus_plat, 0.149, 0.157, bus_paver)
    emit_world_poly(root, east_bus_plat, 0.149, 0.157, bus_paver)

    # 4. Central Median Green Island, 3rd St Median, Divergence Slip Island (`分流口绿岛` to `X = -13000.0`) & Parcel Aprons
    emit_world_poly(root, median_poly, -0.02, 0.180, curb_granite)
    emit_world_poly(root, median_poly.buffer(-0.28), 0.16, 0.200, hedge_soil)

    for isl_p in (sd3_med_poly, slip_island_poly):
        isl_safe = isl_p.difference(road_union.buffer(0.06))
        emit_world_poly(root, isl_safe, -0.02, 0.165, curb_granite)
        emit_world_poly(root, isl_safe.buffer(-0.32), 0.165, 0.78, park_lawn if isl_p is slip_island_poly else island_hedge)

    occupied_all = unary_union([
        road_union.buffer(0.06), west_curb, west_sw, sw_garden_setback, east_curb, east_sw,
        shichuang_forecourt_plaza, median_poly, sd3_med_poly, slip_island_poly,
    ])
    clean_lot_apron = sbox(-13450.0, 13580.0, -13000.0, 14000.0).difference(occupied_all)
    emit_world_poly(root, clean_lot_apron, -0.008, 0.145, apron_stone)

    # 5. White Round-Arch Median, Gore & East Motor/Bike Guardrails (`白栏止于北斑马线`, clipped cleanly at `X = -13000.0`)
    y_nose = 13961.2
    nose_cx = 0.5 * (x_west_center(y_nose) + dx_w_in + x_east_center(y_nose) + dx_e_in)
    fence_median = [
        (nose_cx - 1.55, 13958.4),
        (x_west_center(13940.0) + dx_w_in + 0.45, 13940.0),
        (x_west_center(13835.2) + dx_w_in + 0.45, 13835.2),
    ]
    _white_arch_fence_run(root, fence_median, fence_white, fence_white, fence_base)

    fence_pocket = [
        (nose_cx + 1.95, 13958.3),
        (x_east_center(13944.0) + dx_e_in - 0.35, 13944.0),
        (x_east_center(13918.0) + dx_e_in - 0.35, 13918.0),
    ]
    _white_arch_fence_run(root, fence_pocket, fence_white, fence_white, fence_base)

    fence_east_bike = [
        (x_east_center(13945.5) + 5.80 / E_COS, 13945.5),
        (x_east_center(13910.0) + 5.80 / E_COS, 13910.0),
    ]
    _white_arch_fence_run(root, fence_east_bike, fence_white, fence_white, fence_base)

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

    # Painted White V-Chevron Divergence Gore (`分流口导流斑马角`, `Y = 13860..13882` right up to `X = -13000.0`!)
    div_gore = Polygon([
        (-13006.4, 13882.0),
        (-13004.8, 13882.0),
        (-13000.0, 13862.5),
        (-13008.6, 13861.2),
    ]).intersection(road_union.buffer(-0.2))
    emit_world_paint(root, div_gore.exterior.buffer(0.08), 0.0035, paint_white)
    for wy_dg in range(13863, 13881, 3):
        dg_ln = LineString([(-13008.5, float(wy_dg)), (-13000.0, float(wy_dg + 1.6))]).buffer(0.085).intersection(div_gore)
        emit_world_paint(root, dg_ln, 0.0036, paint_white)

    fence_east_curb_n = [
        (x_east_center(13971.5) + dx_e_out + 0.25, 13971.5),
        (x_east_center(13966.2) + dx_e_out + 0.25, 13966.2),
    ]
    _white_arch_fence_run(root, fence_east_curb_n, fence_white, fence_white, fence_base)

    # 6. Seam-Aligned Lane Markings (`3` NB motor lanes + `3` SB motor lanes + 3rd St & Divergence Throat to `X = -13000.0`)
    for u_off in (-5.80, 4.72):
        dx = u_off / W_COS
        ln = LineString([(x_west_center(13834.0) + dx, 13834.0), (x_west_center(y_hi) + dx, y_hi)])
        emit_world_paint(root, ln.buffer(0.08, cap_style=2), 0.0034, paint_white)

    for u_off in (-4.72, 5.80):
        dx = u_off / E_COS
        ln = LineString([(x_east_center(13835.2) + dx, 13835.2), (x_east_center(y_hi) + dx, y_hi)])
        emit_world_paint(root, ln.buffer(0.08, cap_style=2), 0.0034, paint_white)

    for u_off in (-2.20, 1.40):
        dx = u_off / W_COS
        wy_c = 13862.0
        while wy_c < 13998.0:
            wy_n = min(13999.8, wy_c + 4.0)
            ln = LineString([(x_west_center(wy_c) + dx, wy_c), (x_west_center(wy_n) + dx, wy_n)])
            emit_world_paint(root, ln.buffer(0.075, cap_style=2), 0.0034, paint_white)
            wy_c += 9.0
        ln_sol = LineString([(x_west_center(13835.5) + dx, 13835.5), (x_west_center(13860.0) + dx, 13860.0)])
        emit_world_paint(root, ln_sol.buffer(0.075, cap_style=2), 0.0034, paint_white)

    for u_off in (-1.40, 2.20):
        dx = u_off / E_COS
        wy_c = 13842.0
        while wy_c < 13998.0:
            wy_n = min(13999.8, wy_c + 4.0)
            ln = LineString([(x_east_center(wy_c) + dx, wy_c), (x_east_center(wy_n) + dx, wy_n)])
            emit_world_paint(root, ln.buffer(0.075, cap_style=2), 0.0034, paint_white)
            wy_c += 9.0

    for pts_3 in (SD3_WB_PTS, SD3_EB_PTS):
        cl3 = LineString(pts_3)
        emit_world_paint(root, cl3.parallel_offset(3.2, "right").buffer(0.075, cap_style=2), 0.0034, paint_white)
        d3 = 8.0
        while d3 < cl3.length - 10.0:
            emit_world_paint(root, LineString([cl3.interpolate(d3), cl3.interpolate(d3 + 4.0)]).buffer(0.07, cap_style=2), 0.0034, paint_white)
            d3 += 10.0
    slip_cl = LineString(SLIP_W_3RD_PTS)
    emit_world_paint(root, slip_cl.parallel_offset(3.05, "right").buffer(0.075, cap_style=2).intersection(road_union), 0.0034, paint_white)
    for ds in (6.0, 18.0, 30.0, 42.0, 54.0, 66.0):
        if ds + 3.6 < slip_cl.length:
            emit_world_paint(root, LineString([slip_cl.interpolate(ds), slip_cl.interpolate(ds + 3.6)]).buffer(0.07, cap_style=2), 0.0034, paint_white)
    slip_s_cl = LineString(SLIP_S_3RD_PTS)
    emit_world_paint(root, slip_s_cl.parallel_offset(2.6, "right").buffer(0.075, cap_style=2), 0.0034, paint_white)

    _turn_arrow_world(root, -13008.2, 13874.5, 196.0, "right", paint_arrow)
    _turn_arrow_world(root, -13013.4, 13858.0, 198.0, "right", paint_arrow)
    _turn_arrow_world(root, -13021.8, 13834.0, 200.0, "right", paint_arrow)
    _turn_arrow_world(root, -13052.0, 13804.2, 252.0, "straight", paint_arrow)
    _turn_arrow_world(root, -13050.0, 13791.2, 72.0, "straight", paint_arrow)

    for kz_r in range(-4, 5):
        ang_r = math.radians(199.0)
        nx_r, ny_r = -math.cos(ang_r), math.sin(ang_r)
        tx_r, ty_r = math.sin(ang_r), math.cos(ang_r)
        cx_r, cy_r = -13025.8 + kz_r * 1.05 * nx_r, 13822.5 + kz_r * 1.05 * ny_r
        emit_world_paint(root, LineString([(cx_r - 1.8 * tx_r, cy_r - 1.8 * ty_r), (cx_r + 1.8 * tx_r, cy_r + 1.8 * ty_r)]).buffer(0.24, cap_style=2), 0.0036, paint_white)

    for cy_3 in (13808.2, 13794.5):
        for kz_3 in range(-5, 5):
            ang_3 = math.radians(252.0)
            nx_3, ny_3 = -math.cos(ang_3), math.sin(ang_3)
            tx_3, ty_3 = math.sin(ang_3), math.cos(ang_3)
            cx_3, cy_3p = -13040.0 + kz_3 * 1.05 * nx_3, cy_3 + kz_3 * 1.05 * ny_3
            emit_world_paint(root, LineString([(cx_3 - 2.0 * tx_3, cy_3p - 2.0 * ty_3), (cx_3 + 2.0 * tx_3, cy_3p + 2.0 * ty_3)]).buffer(0.24, cap_style=2), 0.0036, paint_white)

    west_bus_box = Polygon([
        (x_west_center(13908.5) + dx_w_out + 0.15, 13908.5),
        (x_west_center(13908.5) + (-5.92 / W_COS), 13908.5),
        (x_west_center(13925.5) + (-5.92 / W_COS), 13925.5),
        (x_west_center(13925.5) + dx_w_out + 0.15, 13925.5),
    ])
    east_bus_box = Polygon([
        (x_east_center(13948.0) + (5.92 / E_COS), 13948.0),
        (x_east_center(13948.0) + dx_e_out - 0.15, 13948.0),
        (x_east_center(13965.5) + dx_e_out - 0.15, 13965.5),
        (x_east_center(13965.5) + (5.92 / E_COS), 13965.5),
    ])
    emit_world_paint(root, west_bus_box.exterior.buffer(0.085), 0.0036, paint_yel)
    emit_world_paint(root, east_bus_box.exterior.buffer(0.085), 0.0036, paint_yel)
    emit_world_paint(root, LineString([(x_west_center(13908.5) + dx_w_out, 13908.5), (x_west_center(13925.5) + dx_w_out, 13925.5)]).buffer(0.12), 0.157, paint_yel)
    emit_world_paint(root, LineString([(x_east_center(13948.0) + dx_e_out, 13948.0), (x_east_center(13965.5) + dx_e_out, 13965.5)]).buffer(0.12), 0.157, paint_yel)

    for wy_a in (13958.0, 13922.0, 13878.0):
        _turn_arrow_world(root, x_west_center(wy_a) + (-4.00 / W_COS), wy_a, 155.75, "straight_right", paint_arrow)
        _turn_arrow_world(root, x_west_center(wy_a) + (-0.40 / W_COS), wy_a, 155.75, "straight", paint_arrow)
        _turn_arrow_world(root, x_west_center(wy_a) + (3.10 / W_COS), wy_a, 155.75, "left", paint_arrow)

    _turn_arrow_world(root, x_east_center(13972.0) + (-3.10 / E_COS), 13972.0, 336.56, "left", paint_arrow)
    _turn_arrow_world(root, x_east_center(13972.0) + (0.40 / E_COS), 13972.0, 336.56, "straight", paint_arrow)
    _turn_arrow_world(root, x_east_center(13972.0) + (4.00 / E_COS), 13972.0, 336.56, "straight_right", paint_arrow)
    for wy_nb in (13932.0, 13904.0):
        _turn_arrow_world(root, x_east_center(wy_nb) + (-3.10 / E_COS), wy_nb, 336.56, "left", paint_arrow)
        _turn_arrow_world(root, x_east_center(wy_nb) + (0.40 / E_COS), wy_nb, 336.56, "straight", paint_arrow)
        _turn_arrow_world(root, x_east_center(wy_nb) + (4.00 / E_COS), wy_nb, 336.56, "straight", paint_arrow)

    for wy_tr in range(13860, 13992, 22):
        for cx_tr, brg_tr in (
            (x_west_center(float(wy_tr)) - 0.40 / W_COS, 155.75),
            (x_east_center(float(wy_tr)) + 0.40 / E_COS, 336.56),
        ):
            if cx_tr <= -13004.5:
                sc_w = root.child((cx_tr - ox, float(wy_tr) - oy, 0.0), 0.5 * math.pi - math.radians(brg_tr))
                worn_tracks(sc_w, -9.0, 9.0, (-0.75, 0.75), asphalt_wear, seed=60110 + wy_tr)

    crack_seals(
        root.child((x_west_center(13950.0) - ox, 13950.0 - oy, 0.0), 0.5 * math.pi - math.radians(155.75)),
        ((-18.0, -1.5, 24.0, -1.1), (-8.0, 2.1, 32.0, 1.8)),
        tar_seam,
        seed=60103,
    )
    for wy_mh in (13914.0, 13946.0, 13982.0):
        mx_w = x_west_center(wy_mh) - 4.8 / W_COS
        if mx_w <= -13003.0:
            iron_cover(root.child((mx_w - ox, wy_mh - oy, 0.0)), 0.0, 0.0, cast_iron, drain_pit)

    for _ in range(10):
        wy_p = rng.uniform(13885.0, 13994.0)
        wx_p = x_west_center(wy_p) + rng.uniform(-4.5, 3.2)
        if wx_p <= -13004.0:
            root.box((wx_p - ox, wy_p - oy, 0.0006), (rng.uniform(1.8, 3.8), rng.uniform(1.2, 2.6), 0.0012), asphalt_patch)
