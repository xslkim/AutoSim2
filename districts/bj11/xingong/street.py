"""BJ11 F05 `xingong` — Exact Y=-11000 2x13m seam, East station-front bus island, open walkway to Wanda SW & Huaifang S Rd forecourt.

Key BJ11 Upgrades (`docs/parallel/BJ11.md`, `BD_004 F05-XG-F/R`, `BD_006 F05-XL-F/R`):
  1. Aligns Huaifang West Rd dual carriageways at `Y = -11000.0` (`Z = 0.00 m`) to the exact BJ11 seam convention with F07:
     - `xg-sb`: center `X = -8308.678`, bearing `172.96°`, perpendicular width `13.00 m`.
     - `xg-nb`: center `X = -8285.976`, bearing `353.82°`, perpendicular width `13.00 m`.
  2. Preserves BJ07's 4 cameras (`Main`, `Offset`, `Ref_S17_axis`, `Ref_S17_facade` untouched!) and keeps `ir.skip_osm_way(705955724)`
     with ZERO `XG_Wanda_*` materials or duplicate Wanda Mall building in `core` (loaded once by coordinator via `wanda_proposal.py`).
  3. Adds the verified Huaifang West Rd east-side station-front bus island (`站前公交岛`, `Y = -10997 .. -10904`) + separated dark-slate
     non-motorized slow channel, plus the wide open ground-level granite pedestrian plaza & tree-lined walkway (`通往万达西南入口的地面开敞步道`)
     crossing Nanyuan West Rd via a zebra crosswalk directly to Wanda Plaza's SW entrance forecourt (`BJ11_F05_02`).
  4. Upgrades the Huaifang South Rd north entrance forecourt & markings (`BJ11_F05_01` & `F05-XG`).
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import LineString, Point, Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -8321.8, -10884.4

# Huaifang West Rd world-Y stations from South seam Y = -11000.0 to Huaifang North Rd T-junction Y = -10436.2
HF_WY = (-11000.0, -10982.95, -10969.51, -10884.40, -10864.79, -10812.0, -10785.0, -10722.3, -10599.0, -10474.0, -10436.2)
HF_WEST_CX = (-8308.678, -8310.784, -8312.350, -8322.310, -8324.600, -8330.700, -8333.840, -8341.080, -8358.050, -8365.300, -8363.730)
HF_EAST_CX = (-8285.976, -8287.822, -8289.280, -8300.880, -8303.530, -8309.780, -8312.870, -8319.980, -8335.420, -8342.410, -8340.840)

W_CARRIAGE = 13.00
SEAM_SB_BEARING = 172.96
SEAM_NB_BEARING = 353.82


def interp_hf(table: tuple[float, ...], wy: float) -> float:
    if wy <= HF_WY[0]:
        dy = wy - HF_WY[0]
        slope = (table[1] - table[0]) / (HF_WY[1] - HF_WY[0])
        return table[0] + dy * slope
    if wy >= HF_WY[-1]:
        dy = wy - HF_WY[-1]
        slope = (table[-1] - table[-2]) / (HF_WY[-1] - HF_WY[-2])
        return table[-1] + dy * slope
    for i in range(len(HF_WY) - 1):
        y0, y1 = HF_WY[i], HF_WY[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return table[i] + t * (table[i + 1] - table[i])
    return table[-1]


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def _carriage_poly_extended(table: tuple[float, ...], width: float, south_bearing_deg: float) -> Polygon:
    rad = math.radians(south_bearing_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    if uy > 0:
        ux, uy = -ux, -uy
    dx_s = ux / uy  # dX / dY going south (dY < 0)
    pts = [w2l(table[0] - 16.0 * dx_s, -11016.0)]
    for wy, cx in zip(HF_WY, table):
        pts.append(w2l(cx, wy))
    n_slope = (table[-1] - table[-2]) / (HF_WY[-1] - HF_WY[-2])
    pts.append(w2l(table[-1] + 6.0 * n_slope, HF_WY[-1] + 6.0))
    return LineString(pts).buffer(0.5 * width, cap_style="flat", join_style="mitre")


def _gap_poly(left_fn, right_fn, y_list: list[float]) -> Polygon:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    return Polygon(pts_a + pts_b).buffer(0)


def _polyline_poly(pts: list[tuple[float, float]], half_w: float) -> Polygon:
    return LineString([w2l(px, py) for px, py in pts]).buffer(half_w, cap_style="flat", join_style="mitre")


def _rect_poly(wx0: float, wx1: float, wy0: float, wy1: float) -> Polygon:
    x0, y0 = w2l(min(wx0, wx1), min(wy0, wy1))
    x1, y1 = w2l(max(wx0, wx1), max(wy0, wy1))
    return shapely_box(x0, y0, x1, y1)


def ribbon_y(scope, cx_fn, half_w: float, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    scope.prism(left_pts + right_pts, z0, z1, mat, cap_bottom=False, cap_top=True)


def gap_y(scope, left_fn, right_fn, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    scope.prism(pts_a + pts_b, z0, z1, mat, cap_bottom=False, cap_top=True)


def polyline_strip(scope, pts: list[tuple[float, float]], half_w: float, z0: float, z1: float, mat: int) -> None:
    poly = _polyline_poly(pts, half_w)
    scope.extrude_shapely(poly, z0, z1, mat, top_mat=mat)


def build_street(ir, root) -> None:
    # Skip cross-tile Huaifang Wanda footprint `w705955724` in single-tile core (loaded once by coordinator via `wanda_proposal.py`!)
    ir.skip_osm_way(705955724)
    rng = Random(260405)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"XG_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#54575c", rough=0.83, kind="asphalt")
    asphalt_branch = mat("AsphaltBranch", "#5b5e64", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#474a4f", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#404348", rough=0.73, kind="asphalt")
    cycle_slate = mat("IslandCycleSlate", "#616469", rough=0.82, kind="stone")
    tar_seam = mat("TarSeam", "#282a2c", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7c7973", rough=0.85)
    wanda_pad = mat("CommercialReservedPad", "#949088", rough=0.80, kind="stone")
    walkway_granite_lt = mat("WalkwayGraniteLight", "#aba69d", rough=0.72, kind="stone")
    walkway_granite_dk = mat("WalkwayGraniteBand", "#86827b", rough=0.76, kind="stone")
    sidewalk_paver = mat("SidewalkPaver", "#98948d", rough=0.78)
    plaza_stone = mat("TransferPlazaStone", "#938f88", rough=0.76, kind="stone")
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    winter_soil = mat("MedianWinterSoil", "#5e503e", rough=0.90)
    fence_green = mat("MedianMeshGreen", "#2e5c3a", rough=0.52, metal=0.35, kind="metal")
    rail_white = mat("SidewalkRailWhite", "#e6e8ea", rough=0.36, metal=0.22, kind="paint")
    bollard_black = mat("BollardBlack", "#25282b", rough=0.52, metal=0.35)
    bollard_stone = mat("BollardSphereStone", "#a39f97", rough=0.68, kind="stone")
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    paint_bike_orange = mat("BikeOrangeStripe", "#d99b2e", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1d1e20", rough=0.90)

    tile_clip = _rect_poly(-9000.0, -8000.0, -11000.0, -10000.0)
    apron_clip = _rect_poly(-8999.4, -8000.4, -10999.5, -10000.4)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-8999.2, min(wx0, wx1)) - OX
        xb = min(-8000.2, max(wx0, wx1)) - OX
        ya = max(-10999.8, min(wy0, wy1)) - OY
        yb = min(-10000.2, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa = max(-8999.2, min(wx0, wx1)) - OX
        xb = min(-8000.2, max(wx0, wx1)) - OX
        ya = max(-10999.8, min(wy0, wy1)) - OY
        yb = min(-10000.2, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Subgrade strictly below road level (`Z < -0.008 m`)
    box_w(-8640.0, -8000.2, -10999.8, -10420.0, -0.36, -0.008, subgrade)
    box_w(-8640.0, -8510.0, -10420.0, -10000.2, -0.36, -0.008, subgrade)

    # 2. Unified Shapely 2D Arterial & Branch Road Network (`Z = 0.00 m`, exact perpendicular 13.0 m width at Y=-11000!)
    ys = list(HF_WY)
    p_west_main = _carriage_poly_extended(HF_WEST_CX, W_CARRIAGE, SEAM_SB_BEARING)
    p_east_main = _carriage_poly_extended(HF_EAST_CX, W_CARRIAGE, SEAM_NB_BEARING)

    med_openings = []
    for wy_open, half_span in ((-10865.0, 8.2), (-10806.5, 6.2), (-10789.5, 6.2), (-10722.0, 8.8), (-10438.0, 7.5)):
        wx_l = interp_hf(HF_WEST_CX, wy_open) + 0.5 * W_CARRIAGE - 1.2
        wx_r = interp_hf(HF_EAST_CX, wy_open) - 0.5 * W_CARRIAGE + 1.2
        med_openings.append(_rect_poly(wx_l, wx_r, wy_open - half_span, wy_open + half_span))

    # Huaifang South Rd (`槐房南路 w764589053`, widened cleanly to ~14.4 m as verified in `F05-XG-F` & `F05-XG-R`!)
    p_hf_south = Polygon([
        w2l(-8324.0, -10713.6),
        w2l(-8324.0, -10728.4),
        w2l(-8000.0, -10723.2),
        w2l(-8000.0, -10709.6),
    ]).buffer(0)
    p_hf_south_flare = _rect_poly(-8352.5, -8308.0, -10731.5, -10712.5)
    p_west_br = _polyline_poly([(-8620.0, -10725.75), (-8341.08, -10722.87)], 5.6)
    p_ny_west = _polyline_poly([(-8303.53, -10864.79), (-8190.21, -10983.18)], 5.8)
    p_ny_flare = Polygon([
        w2l(interp_hf(HF_EAST_CX, -10855.5) + 0.5 * W_CARRIAGE - 0.5, -10855.5),
        w2l(-8286.0, -10866.5),
        w2l(-8289.0, -10880.5),
        w2l(interp_hf(HF_EAST_CX, -10877.0) + 0.5 * W_CARRIAGE - 0.5, -10877.0),
    ]).buffer(0)
    p_hf_north = _polyline_poly(
        [(-8334.0, -10436.15), (-8506.44, -10437.27), (-8565.81, -10446.52), (-8602.85, -10478.07), (-8623.06, -10524.50)],
        6.2,
    )
    p_nw_seam = Polygon([
        w2l(-8628.6, -10524.5),
        w2l(-8617.4, -10524.5),
        w2l(-8537.132, -10000.0),
        w2l(-8548.132, -10000.0),
    ]).buffer(0)
    p_res_gate = _rect_poly(-8360.0, interp_hf(HF_WEST_CX, -10824.0) - 0.5 * W_CARRIAGE + 0.4, -10828.2, -10819.8)

    main_road_poly = unary_union([p_west_main, p_east_main, *med_openings]).intersection(tile_clip)
    branch_road_poly = unary_union([
        p_hf_south, p_hf_south_flare, p_west_br, p_ny_west, p_ny_flare, p_hf_north, p_nw_seam, p_res_gate,
    ]).difference(main_road_poly).intersection(tile_clip)
    all_road_poly = unary_union([main_road_poly, branch_road_poly]).intersection(tile_clip)

    root.extrude_shapely(main_road_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(branch_road_poly, -0.05, 0.0, asphalt_branch, top_mat=asphalt_branch)

    # 3. Central Greenbelt Median (`Z = 0.16 m`)
    median_segs = ([-11000.0, -10873.5], [-10856.5, -10813.0], [-10783.0, -10731.0], [-10713.0, -10445.0])
    med_curbs, med_soils = [], []
    for seg_ys in median_segs:
        mc = _gap_poly(
            lambda wy: interp_hf(HF_WEST_CX, wy) + 0.5 * W_CARRIAGE + 0.06,
            lambda wy: interp_hf(HF_EAST_CX, wy) - 0.5 * W_CARRIAGE - 0.06,
            seg_ys,
        ).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
        ms = mc.buffer(-0.28).intersection(apron_clip)
        med_curbs.append(mc)
        if not ms.is_empty:
            med_soils.append(ms)
        y_a, y_b = max(-10999.3, seg_ys[0] + 0.4), seg_ys[1] - 0.4
        n_p = max(2, int((y_b - y_a) / 4.5))
        for kp in range(n_p):
            ya = y_a + kp * ((y_b - y_a) / n_p)
            yb = y_a + (kp + 1) * ((y_b - y_a) / n_p)
            for edge_fn in (
                lambda wy: interp_hf(HF_WEST_CX, wy) + 0.5 * W_CARRIAGE + 0.45,
                lambda wy: interp_hf(HF_EAST_CX, wy) - 0.5 * W_CARRIAGE - 0.45,
            ):
                x0_l, y0_l = w2l(edge_fn(ya), ya)
                x1_l, y1_l = w2l(edge_fn(yb), yb)
                root.cylinder((x0_l, y0_l, 0.18), (x0_l, y0_l, 1.48), 0.032, fence_green, 6)
                root.beam((x0_l, y0_l, 1.42), (x1_l, y1_l, 1.42), 0.032, 0.032, fence_green)
                root.beam((x0_l, y0_l, 0.35), (x1_l, y1_l, 0.35), 0.028, 0.028, fence_green)
                if ya >= -10905.0 and yb <= -10790.0:
                    root.beam((x0_l, y0_l, 0.88), (x1_l, y1_l, 0.88), 0.020, 0.020, fence_green)

    med_curb_union = unary_union(med_curbs)
    root.extrude_shapely(med_curb_union, -0.01, 0.16, curb_granite, top_mat=curb_granite)
    if med_soils:
        root.extrude_shapely(unary_union(med_soils), 0.0, 0.19, winter_soil, top_mat=winter_soil)

    # 4. East-Side Station-Front Bus Island (`槐房西路东侧站前公交岛`, `Y = -10998.5 .. -10896.0`) & Slow-Traffic Channel!
    #    Split at `Y = -10939.5 .. -10927.5` with rounded granite bullnose heads to form a direct pedestrian opening into
    #    the open ground-level walkway toward Wanda Plaza's SW entrance (`BJ11_F05_02` at `(-8290, -10933)` looking East!).
    bus_islands = []
    for iy0, iy1 in ((-10998.5, -10939.5), (-10927.5, -10896.0)):
        i_ys = [iy0 + k * (iy1 - iy0) / 8.0 for k in range(9)]
        body_i = _gap_poly(
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 0.18,
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 3.08,
            i_ys,
        )
        n0 = Point(*w2l(interp_hf(HF_EAST_CX, iy0) + 0.5 * W_CARRIAGE + 1.63, iy0)).buffer(1.42, quad_segs=10)
        n1 = Point(*w2l(interp_hf(HF_EAST_CX, iy1) + 0.5 * W_CARRIAGE + 1.63, iy1)).buffer(1.42, quad_segs=10)
        isl = unary_union([body_i, n0, n1]).difference(all_road_poly.buffer(0.08)).intersection(tile_clip)
        bus_islands.append(isl)
    bus_island_union = unary_union(bus_islands)
    root.extrude_shapely(bus_island_union, -0.01, 0.16, curb_granite, top_mat=sidewalk_paver)

    # Separated non-motorized bicycle/e-bike slow channel (`东侧岛内非机动慢行道`, `Z = 0.035 m` slate surface) behind the bus island
    cycle_bay_ys = [-10999.5, -10970.0, -10933.0, -10892.0]
    cycle_bay_poly = _gap_poly(
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 3.12,
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 6.55,
        cycle_bay_ys,
    ).difference(unary_union([all_road_poly.buffer(0.06), bus_island_union.buffer(0.02)])).intersection(tile_clip)
    root.extrude_shapely(cycle_bay_poly, -0.02, 0.035, cycle_slate, top_mat=cycle_slate)

    # Outer Sidewalks (East north of `-10892`, West full length, Huaifang South Rd north & south)
    ys_north_sw = [-10892.0, -10884.4, -10864.79, -10812.0, -10785.0, -10722.3, -10599.0, -10474.0, -10436.2]
    sw_east = _gap_poly(
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 0.06,
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 5.4,
        ys_north_sw,
    )
    sw_west = _gap_poly(
        lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 5.4,
        lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 0.06,
        ys,
    )
    sw_hfs_n = Polygon([w2l(-8316.0, -10713.6), w2l(-8000.0, -10709.6), w2l(-8000.0, -10704.8), w2l(-8316.0, -10709.0)]).buffer(0)
    sw_hfs_s = Polygon([w2l(-8316.0, -10728.4), w2l(-8316.0, -10733.5), w2l(-8000.0, -10729.6), w2l(-8000.0, -10723.2)]).buffer(0)
    sidewalk_union = unary_union([sw_east, sw_west, sw_hfs_n, sw_hfs_s]).difference(
        unary_union([all_road_poly.buffer(0.06), bus_island_union, cycle_bay_poly])
    ).intersection(tile_clip)
    root.extrude_shapely(sidewalk_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    tactile_east = unary_union([
        _gap_poly(
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 1.45,
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 1.80,
            [-10998.0, -10896.5],
        ).intersection(bus_island_union.buffer(-0.25)),
        _gap_poly(
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 1.85,
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 2.20,
            ys_north_sw,
        ).intersection(sidewalk_union.buffer(-0.25)),
    ])
    if not tactile_east.is_empty:
        root.extrude_shapely(tactile_east, 0.152, 0.164, tactile_yellow, top_mat=tactile_yellow)

    # 5. Open Ground-Level Pedestrian Plaza & Walkway to Wanda SW Entrance (`通往万达西南入口的地面开敞步道`, `Z = 0.15 m`)!
    #    Connects from the East bus-island opening (`X ≈ -8275, Y ∈ [-10999, -10890]`) across Nanyuan West Rd directly into
    #    Wanda Plaza's SW L-shaped re-entrant open forecourt (`X ∈ [-8225, -8101.4], Y ∈ [-10975, -10851.0]`), strictly outside
    #    `w705955724` so Wanda's standalone load sits seamlessly on its `Z = 0.16 m` granite pad!
    wanda_poly = Polygon([
        w2l(-8214.01, -10752.22),
        w2l(-8213.03, -10851.51),
        w2l(-8102.20, -10850.43),
        w2l(-8101.06, -10967.20),
        w2l(-8000.50, -10966.23),
        w2l(-8000.50, -10730.05),
        w2l(-8145.08, -10731.37),
        w2l(-8144.89, -10751.54),
    ]).buffer(0).difference(all_road_poly.buffer(0.25)).intersection(apron_clip)
    root.extrude_shapely(wanda_poly, 0.0, 0.16, wanda_pad, top_mat=wanda_pad)

    sw_open_plaza = unary_union([
        _rect_poly(-8282.0, -8098.0, -10999.4, -10850.2),
        _rect_poly(-8242.0, -8213.2, -10851.5, -10729.0),
        _rect_poly(-8293.0, -8254.0, -10861.5, -10806.0),
    ]).difference(
        unary_union([all_road_poly.buffer(0.20), sidewalk_union, bus_island_union, cycle_bay_poly, wanda_poly.buffer(0.02)])
    ).intersection(apron_clip)
    root.extrude_shapely(sw_open_plaza, -0.01, 0.15, plaza_stone, top_mat=plaza_stone)

    # Decorative two-tone light/dark granite pedestrian promenade bands leading due East (`Y = -10939 .. -10926`) to Wanda SW Entrance!
    walk_corridor = _rect_poly(-8276.0, -8101.5, -10939.2, -10926.2).intersection(sw_open_plaza.buffer(-0.15))
    if not walk_corridor.is_empty:
        root.extrude_shapely(walk_corridor, 0.148, 0.156, walkway_granite_lt, top_mat=walkway_granite_lt)
    for kb_st in range(18):
        wx_st = -8272.0 + kb_st * 9.4
        band_p = _rect_poly(wx_st, wx_st + 1.15, -10939.2, -10926.2).intersection(sw_open_plaza.buffer(-0.15))
        if not band_p.is_empty:
            root.extrude_shapely(band_p, 0.150, 0.158, walkway_granite_dk, top_mat=walkway_granite_dk)
    # North-South promenade linking Wanda West Plaza (`X = -8224..-8215, Y = -10852..-10731`) down to SW Entrance (`X = -8114..-8102.5, Y = -10965..-10851`)
    ns_prom = unary_union([
        _rect_poly(-8224.0, -8214.5, -10858.0, -10731.0),
        _rect_poly(-8214.5, -8102.5, -10862.0, -10851.6),
        _rect_poly(-8114.5, -8102.4, -10966.0, -10851.6),
    ]).intersection(sw_open_plaza.buffer(-0.15))
    if not ns_prom.is_empty:
        root.extrude_shapely(ns_prom, 0.148, 0.156, walkway_granite_lt, top_mat=walkway_granite_lt)

    # Stone sphere bollards lining Wanda's North forecourt (`F05-XG` & `BJ11_F05_01`) and SW pedestrian walkway throat!
    for kb in range(24):
        wx_b = -8212.0 + kb * 8.8
        if wx_b <= -8006.0:
            lx_b, ly_b = w2l(wx_b, -10728.6)
            root.cylinder((lx_b, ly_b, 0.15), (lx_b, ly_b, 0.50), 0.21, bollard_stone, 10, r2=0.14)
    for wy_sb in (-10939.6, -10937.0, -10928.8, -10926.2):
        for wx_sb in (-8241.5, -8224.5):
            lx_s, ly_s = w2l(wx_sb, wy_sb)
            root.cylinder((lx_s, ly_s, 0.15), (lx_s, ly_s, 0.48), 0.19, bollard_stone, 10, r2=0.13)

    # Subtracted Parcel `LotApron` (`0.00%` road overlap!)
    raw_apron = unary_union([
        _gap_poly(lambda wy: -8540.0, lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 5.0, ys),
        _gap_poly(lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 5.0, lambda wy: -8000.4, ys),
    ])
    clean_apron = raw_apron.difference(
        unary_union([
            all_road_poly.buffer(0.18),
            sidewalk_union.buffer(0.04),
            bus_island_union.buffer(0.04),
            cycle_bay_poly.buffer(0.04),
            sw_open_plaza.buffer(0.02),
            wanda_poly.buffer(0.02),
            med_curb_union,
        ])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # Low black tubular perimeter posts on the East Station-Front Bus Island (`黑色矮栏杆` in `F05-XL-F`!)
    for iy0_r, iy1_r in ((-10996.0, -10942.0), (-10925.0, -10899.0)):
        yc_r = iy0_r
        while yc_r + 2.8 <= iy1_r:
            x0_i, y0_i = w2l(interp_hf(HF_EAST_CX, yc_r) + 0.5 * W_CARRIAGE + 2.82, yc_r)
            x1_i, y1_i = w2l(interp_hf(HF_EAST_CX, yc_r + 2.8) + 0.5 * W_CARRIAGE + 2.82, yc_r + 2.8)
            root.cylinder((x0_i, y0_i, 0.16), (x0_i, y0_i, 0.78), 0.036, bollard_black, 8)
            root.beam((x0_i, y0_i, 0.70), (x1_i, y1_i, 0.70), 0.030, 0.030, bollard_black)
            yc_r += 2.8

    # White outer sidewalk pedestrian/bike guardrails (north of `-10885` on East, full length on West)
    for wy_r in range(-10960, -10660, 4):
        ym_r = float(wy_r + 2)
        if (-10880.0 <= ym_r <= -10853.0) or (-10830.0 <= ym_r <= -10818.0) or (-10734.0 <= ym_r <= -10710.0):
            continue
        x0_w, y0_w = w2l(interp_hf(HF_WEST_CX, float(wy_r)) - 0.5 * W_CARRIAGE - 3.8, float(wy_r))
        x1_w, y1_w = w2l(interp_hf(HF_WEST_CX, float(wy_r + 4)) - 0.5 * W_CARRIAGE - 3.8, float(wy_r + 4))
        root.cylinder((x0_w, y0_w, 0.15), (x0_w, y0_w, 1.02), 0.028, rail_white, 6)
        root.beam((x0_w, y0_w, 0.98), (x1_w, y1_w, 0.98), 0.032, 0.032, rail_white)
        root.beam((x0_w, y0_w, 0.28), (x1_w, y1_w, 0.28), 0.026, 0.026, rail_white)
        if ym_r >= -10852.0:
            x0_e, y0_e = w2l(interp_hf(HF_EAST_CX, float(wy_r)) + 0.5 * W_CARRIAGE + 3.8, float(wy_r))
            x1_e, y1_e = w2l(interp_hf(HF_EAST_CX, float(wy_r + 4)) + 0.5 * W_CARRIAGE + 3.8, float(wy_r + 4))
            root.cylinder((x0_e, y0_e, 0.15), (x0_e, y0_e, 1.02), 0.028, rail_white, 6)
            root.beam((x0_e, y0_e, 0.98), (x1_e, y1_e, 0.98), 0.032, 0.032, rail_white)
            root.beam((x0_e, y0_e, 0.28), (x1_e, y1_e, 0.28), 0.026, 0.026, rail_white)

    for wy_bp in (-10889.0, -10853.5, -10829.0):
        bx_e, by_e = w2l(interp_hf(HF_EAST_CX, wy_bp) + 0.5 * W_CARRIAGE + 0.45, wy_bp)
        root.cylinder((bx_e, by_e, 0.15), (bx_e, by_e, 0.86), 0.065, bollard_black, 8)

    # 6. Road Wear, Manhole Covers, Junction Crosswalks/Arrows, Walkway Zebra & Huaifang South Rd Markings!
    arterial_yaw = math.pi * 0.5 + 0.115
    for cx_base in (-8322.31, -8300.88):
        r_sc = root.child((*w2l(cx_base, -10884.4), 0.0), arterial_yaw)
        worn_tracks(r_sc, -110.0, 240.0, (-3.6, 0.0, 3.4), asphalt_wear, seed=26049 if cx_base < -8310 else 26050)
        crack_seals(r_sc, ((-35.0, -1.6, 20.0, -1.4), (8.0, 1.9, 55.0, 2.1)), tar_seam, seed=26051)

    for _ in range(24):
        wy_p = rng.uniform(-10980.0, -10620.0)
        wx_p = interp_hf(rng.choice((HF_WEST_CX, HF_EAST_CX)), wy_p) + rng.uniform(-5.2, 5.2)
        box_w(wx_p - 0.9, wx_p + 0.9, wy_p - 2.4, wy_p + 2.4, 0.0, 0.0011, asphalt_patch)
    for wx_m, wy_m in ((-8302.5, -10872.0), (-8320.2, -10868.0), (-8333.5, -10778.0), (-8297.0, -10848.0), (-8090.0, -10716.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # Pedestrian zebra crosswalk carrying the open walkway (`Y ≈ -10933`) cleanly across Nanyuan West Rd (`X ≈ -8238..-8228`)!
    for kz_w in range(7):
        zy_w = -10937.8 + kz_w * 1.65
        quad_w(-8239.2, -8227.5, zy_w, zy_w + 0.76, 0.0036, paint_white)

    # Huaifang South Rd (`槐房南路`, `F05-XG` & `BJ11_F05_01`) centerline dashed orange-yellow divider & curbside parking bays
    for kh_s in range(32):
        xa_h = -8306.0 + kh_s * 9.4
        xb_h = min(-8002.0, xa_h + 4.2)
        if xa_h >= -8003.0:
            break
        t_h = (0.5 * (xa_h + xb_h) - (-8324.0)) / 324.0
        yc_h = -10721.0 + t_h * 4.6
        quad_w(xa_h, xb_h, yc_h - 0.075, yc_h + 0.075, 0.0035, paint_bike_orange)
        quad_w(xa_h, min(-8002.0, xa_h + 9.2), yc_h - 4.70, yc_h - 4.56, 0.0035, paint_white)
        quad_w(xa_h, min(-8002.0, xa_h + 9.2), yc_h + 4.56, yc_h + 4.70, 0.0035, paint_white)

    # Junction A: Nanyuan West Rd junction (`wy ~ -10865`)
    ec_j1 = interp_hf(HF_EAST_CX, -10875.5)
    wc_j1 = interp_hf(HF_WEST_CX, -10855.0)
    quad_w(ec_j1 - 6.1, ec_j1 + 2.1, -10878.8, -10878.35, 0.0036, paint_white)
    quad_w(wc_j1 - 2.1, wc_j1 + 6.1, -10852.65, -10852.2, 0.0036, paint_white)
    for kz in range(11):
        zx_e = ec_j1 - 5.6 + kz * 1.06
        quad_w(zx_e, zx_e + 0.52, -10877.4, -10874.2, 0.0036, paint_white)
        zx_w = wc_j1 - 5.6 + kz * 1.06
        quad_w(zx_w, zx_w + 0.52, -10856.6, -10853.4, 0.0036, paint_white)
    for kz_n in range(6):
        zy_n = -10872.0 + kz_n * 1.75
        quad_w(-8291.8, -8288.6, zy_n, zy_n + 0.82, 0.0036, paint_white)
    for ax_w in (ec_j1 - 4.2, ec_j1 - 0.3, wc_j1 + 4.0):
        quad_w(ax_w - 0.14, ax_w + 0.14, -10883.8, -10880.2, 0.0036, paint_white)
        root.prism([w2l(ax_w - 0.48, -10880.2), w2l(ax_w + 0.48, -10880.2), w2l(ax_w, -10878.8)], 0.0, 0.0036, paint_white)

    # Junction B: Huaifang South Rd 4-way junction (`wy ~ -10722`)
    for sgn_j, wy_cw in ((-1.0, -10733.5), (1.0, -10710.5)):
        ec_j2 = interp_hf(HF_EAST_CX, wy_cw)
        wc_j2 = interp_hf(HF_WEST_CX, wy_cw)
        if sgn_j < 0:
            quad_w(ec_j2 - 6.1, ec_j2 + 2.1, wy_cw - 2.4, wy_cw - 1.95, 0.0036, paint_white)
        else:
            quad_w(wc_j2 - 2.1, wc_j2 + 6.1, wy_cw + 1.95, wy_cw + 2.4, 0.0036, paint_white)
        for kz in range(11):
            zx_e = ec_j2 - 5.6 + kz * 1.06
            zx_w = wc_j2 - 5.6 + kz * 1.06
            quad_w(zx_e, zx_e + 0.52, wy_cw - 1.6, wy_cw + 1.6, 0.0036, paint_white)
            quad_w(zx_w, zx_w + 0.52, wy_cw - 1.6, wy_cw + 1.6, 0.0036, paint_white)

    for k_d in range(60):
        wy_a = -10995.0 + k_d * 9.2
        wy_b = wy_a + 3.6
        if wy_b > -10442.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if abs(ym - (-10865.0)) < 14.5 or abs(ym - (-10722.0)) < 14.5:
            continue
        ec = interp_hf(HF_EAST_CX, ym)
        wc = interp_hf(HF_WEST_CX, ym)
        quad_w(ec - 2.45 - 0.075, ec - 2.45 + 0.075, wy_a, wy_b, 0.0034, paint_white)
        quad_w(wc + 2.45 - 0.075, wc + 2.45 + 0.075, wy_a, wy_b, 0.0034, paint_white)

    for k_s in range(27):
        wy0 = -10996.0 + k_s * 20.4
        wy1 = min(-10442.0, wy0 + 20.4)
        ym = 0.5 * (wy0 + wy1)
        if abs(ym - (-10865.0)) < 14.0 or abs(ym - (-10722.0)) < 14.0:
            continue
        ec = interp_hf(HF_EAST_CX, ym)
        wc = interp_hf(HF_WEST_CX, ym)
        for x_ln, m_ln in (
            (ec - 6.25, paint_white),
            (ec + 2.25, paint_bike_orange),
            (ec + 6.25, paint_bike_orange),
            (wc + 6.25, paint_white),
            (wc - 2.25, paint_bike_orange),
            (wc - 6.25, paint_bike_orange),
        ):
            quad_w(x_ln - 0.075, x_ln + 0.075, wy0, wy1, 0.0034, m_ln)
