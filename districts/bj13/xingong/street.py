"""BJ12 F05 `xingong` — Calibrated polyline-interpolated lane markings (`Y = -11000` 4-stripe seam) & Wanda NE garage ramp forecourt.

Key BJ12 Revisions (`docs/parallel/BJ12.md`, `docs/parallel/BJ12-work.md`, `BD_009 F05-DM-F/R`, `BD_004 F05-XG-F/R`):
  1. Rebuilds all 4 solid orange non-motorized stripes (`sb-inner -2.25`, `sb-outer -6.25`, `nb-inner +2.25`, `nb-outer +6.25`),
     both solid white inner median edge lines (`sb +6.25`, `nb -6.25`), and synchronized 9.0 m-cadence white dashed motor-lane
     dividers (`sb +2.00`, `nb -2.00`) by interpolating centerline X at BOTH endpoints and every polyline vertex (`HF_WY`),
     eliminating the 20 m axis-aligned vertical bars and the `0.2 m / 5 m` boundary gap at `Y = -11000.0`.
     Meets `Y = -11000.0` at the exact four X coordinates `(-8310.928, -8314.928, -8283.726, -8279.726)` (`width = 0.15 m`,
     `Z = 0.0034 m`, `XG_S_BikeOrangeStripe` on `XG_S_AsphaltMain`) and leaves clean junction openings at `Y = -10865` & `-10722`.
  2. Aligns all intersection stop lines, zebra crosswalks, and motor-lane directional arrows (`[sb - 0.10, sb + 4.15]` and
     `[nb - 4.15, nb + 0.10]`, strictly inside the motor carriageway and never crossing the `±2.25` orange stripe) to the
     true local road tangent & normal.
  3. Adds the `BD_009 F05-DM` north-east exterior forecourt elements along Huaifang South Rd (`X ∈ [-8054, -8001]`, strictly
     outside `w705955724` with ZERO duplicate Wanda Mall in `core`): underground garage sunken driveway ramp, light-beige
     stone ramp retaining wall with stainless top rail, blue-crowned `"P"` parking pylon, stepped landscape planter curb,
     accessible ramp handrails, and eastern Huaifang South Rd white arch motor/bike guardrails.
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

# Continuous solid-stripe Y spans in F05: reaches exact `Y = -11000.0` south seam and pauses cleanly across the
# `-10933` station walkway crossing, `-10865` Nanyuan West Rd junction, `-10824..-10785` gate/U-turns, and `-10722` Huaifang South Rd!
ORANGE_SPANS_F05 = (
    (-11000.0, -10941.2),
    (-10924.8, -10880.8),
    (-10849.2, -10830.2),
    (-10781.2, -10736.8),
    (-10707.2, -10446.5),
)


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


def hf_tangent_yaw(table: tuple[float, ...], wy: float, northbound: bool = True) -> float:
    """Exact ENU yaw (radians from +X East toward +Y North) of the carriageway at world Y."""
    y_a = max(HF_WY[0], min(HF_WY[-1] - 1.0, wy - 0.5))
    y_b = y_a + 1.0
    dx = interp_hf(table, y_b) - interp_hf(table, y_a)
    dy = 1.0
    if not northbound:
        dx, dy = -dx, -dy
    return math.atan2(dy, dx)


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def _carriage_poly_extended(table: tuple[float, ...], width: float, south_bearing_deg: float) -> Polygon:
    rad = math.radians(south_bearing_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    if uy > 0:
        ux, uy = -ux, -uy
    dx_s = ux / uy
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


def _turn_arrow(root, wx: float, wy: float, yaw_rad: float, mat: int, turn: int = 0) -> None:
    """Tangent-aligned pavement arrow (`turn=0` straight, `+1` straight+left, `-1` straight+right) at `Z = 0.0036 m`."""
    ux, uy = math.cos(yaw_rad), math.sin(yaw_rad)
    rx, ry = math.sin(yaw_rad), -math.cos(yaw_rad)  # local right normal

    def pt(along: float, right: float) -> tuple[float, float]:
        return w2l(wx + along * ux + right * rx, wy + along * uy + right * ry)

    # Straight stem & head (`4.8 m` total length)
    root.prism([pt(-2.2, -0.14), pt(-2.2, 0.14), pt(1.2, 0.14), pt(1.2, -0.14)], -0.004, 0.0036, mat, cap_bottom=False, cap_top=True)
    root.prism([pt(1.2, -0.46), pt(1.2, 0.46), pt(2.6, 0.0)], -0.004, 0.0036, mat, cap_bottom=False, cap_top=True)
    if turn != 0:
        s = -1.0 if turn > 0 else 1.0  # -1 = left, +1 = right
        root.prism([pt(-0.2, s * 0.12), pt(0.35, s * 0.12), pt(0.75, s * 0.82), pt(0.25, s * 0.82)], -0.004, 0.0036, mat, cap_bottom=False, cap_top=True)
        root.prism([pt(0.10, s * 0.82), pt(0.95, s * 0.82), pt(0.55, s * 1.42)], -0.004, 0.0036, mat, cap_bottom=False, cap_top=True)


def _oriented_bar(root, wx: float, wy: float, yaw_rad: float, len_along: float, len_across: float, z_top: float, mat: int) -> None:
    ux, uy = math.cos(yaw_rad), math.sin(yaw_rad)
    rx, ry = math.sin(yaw_rad), -math.cos(yaw_rad)
    ha, hc = 0.5 * len_along, 0.5 * len_across
    pts = [
        w2l(wx - ha * ux - hc * rx, wy - ha * uy - hc * ry),
        w2l(wx - ha * ux + hc * rx, wy - ha * uy + hc * ry),
        w2l(wx + ha * ux + hc * rx, wy + ha * uy + hc * ry),
        w2l(wx + ha * ux - hc * rx, wy + ha * uy - hc * ry),
    ]
    root.prism(pts, -0.004, z_top, mat, cap_bottom=False, cap_top=True)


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
    entry_court_warm = mat("EntryCourtWarmStone", "#bab3a7", rough=0.70, kind="stone")
    entry_court_border = mat("EntryCourtBorderStone", "#6c6963", rough=0.74, kind="stone")
    sidewalk_paver = mat("SidewalkPaver", "#98948d", rough=0.78)
    plaza_stone = mat("TransferPlazaStone", "#938f88", rough=0.76, kind="stone")
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    winter_soil = mat("MedianWinterSoil", "#5e503e", rough=0.90)
    fence_green = mat("MedianMeshGreen", "#2e5c3a", rough=0.52, metal=0.35, kind="metal")
    rail_white = mat("SidewalkRailWhite", "#e6e8ea", rough=0.36, metal=0.22, kind="paint")
    rail_base = mat("SidewalkRailBase", "#45494f", rough=0.72, metal=0.25)
    bollard_black = mat("BollardBlack", "#25282b", rough=0.52, metal=0.35)
    bollard_stone = mat("BollardSphereStone", "#a39f97", rough=0.68, kind="stone")
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    # RESERVED EXCLUSIVELY for the 4 Huaifang West Rd solid orange stripes checked by `beijing_bj12_lines.py`!
    paint_bike_orange = mat("BikeOrangeStripe", "#d99b2e", rough=0.58, kind="paint")
    # Separate material name for Huaifang South Rd centerline dashes so it never pollutes `*_BikeOrangeStripe` area!
    paint_hfs_dash = mat("HfsCenterDash", "#d89d32", rough=0.58, kind="paint")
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
    # Keep the sunken driveway open in the base layer too.
    box_w(-8640., -8045.8, -10999.8, -10420., -0.36, -0.008, subgrade)
    box_w(-8027., -8000.2, -10999.8, -10420., -0.36, -0.008, subgrade)
    box_w(-8045.8, -8027., -10999.8, -10729.2, -0.36, -0.008, subgrade)
    box_w(-8045.8, -8027., -10725.4, -10420., -0.36, -0.008, subgrade)
    box_w(-8640.0, -8510.0, -10420.0, -10000.2, -0.36, -0.008, subgrade)

    # 2. Unified Shapely 2D Arterial & Branch Road Network (`Z = 0.00 m`)
    ys = list(HF_WY)
    p_west_main = _carriage_poly_extended(HF_WEST_CX, W_CARRIAGE, SEAM_SB_BEARING)
    p_east_main = _carriage_poly_extended(HF_EAST_CX, W_CARRIAGE, SEAM_NB_BEARING)

    med_openings = []
    for wy_open, half_span in ((-10865.0, 8.2), (-10806.5, 6.2), (-10789.5, 6.2), (-10722.0, 8.8), (-10438.0, 7.5)):
        wx_l = interp_hf(HF_WEST_CX, wy_open) + 0.5 * W_CARRIAGE - 1.2
        wx_r = interp_hf(HF_EAST_CX, wy_open) - 0.5 * W_CARRIAGE + 1.2
        med_openings.append(_rect_poly(wx_l, wx_r, wy_open - half_span, wy_open + half_span))

    # Huaifang South Rd (`槐房南路 w764589053`) + `BD_009 F05-DM` NE underground garage driveway throat (`X = -8054..-8045`)!
    p_hf_south = Polygon([
        w2l(-8324.0, -10713.6),
        w2l(-8324.0, -10728.4),
        w2l(-8000.0, -10723.2),
        w2l(-8000.0, -10709.6),
    ]).buffer(0)
    p_hf_garage_throat = Polygon([
        w2l(-8055.5, -10723.0),
        w2l(-8047.6, -10723.0),
        w2l(-8045.85, -10725.60),
        w2l(-8045.85, -10729.02),
        w2l(-8052.5, -10728.6),
    ]).buffer(0)
    p_hf_south_flare = _rect_poly(-8352.5, -8308.0, -10731.5, -10712.5)
    p_west_br = _polyline_poly([(-8620.0, -10725.75), (-8341.08, -10722.87)], 5.6)
    p_ny_west = _polyline_poly([(-8303.53, -10864.79), (-8190.21, -10983.18)], 5.8)
    # East-side vehicular drop-off lay-by pockets along Wanda West/SW plaza (`车行落客港湾`, split cleanly around `-10933` zebra crossing!)
    ny_dx, ny_dy = -8190.21 - (-8303.53), -10983.18 - (-10864.79)
    ny_len = math.hypot(ny_dx, ny_dy)
    ny_ux, ny_uy = ny_dx / ny_len, ny_dy / ny_len
    ny_nx, ny_ny = -ny_uy, ny_ux  # +NE normal toward Wanda West forecourt

    def _ny_pt(s_m: float, n_m: float) -> tuple[float, float]:
        return (-8303.53 + s_m * ny_ux + n_m * ny_nx, -10864.79 + s_m * ny_uy + n_m * ny_ny)

    p_ny_dropoff_n = Polygon([
        w2l(*_ny_pt(49.0, 5.4)),
        w2l(*_ny_pt(55.0, 9.4)),
        w2l(*_ny_pt(78.0, 9.4)),
        w2l(*_ny_pt(84.0, 5.4)),
    ]).buffer(0)
    p_ny_dropoff_s = Polygon([
        w2l(*_ny_pt(113.0, 5.4)),
        w2l(*_ny_pt(119.0, 9.4)),
        w2l(*_ny_pt(137.0, 9.4)),
        w2l(*_ny_pt(143.0, 5.4)),
    ]).buffer(0)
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
        p_hf_south, p_hf_garage_throat, p_hf_south_flare, p_west_br, p_ny_west,
        p_ny_dropoff_n, p_ny_dropoff_s, p_ny_flare, p_hf_north, p_nw_seam, p_res_gate,
    ]).difference(main_road_poly).intersection(tile_clip)
    all_road_poly = unary_union([main_road_poly, branch_road_poly]).intersection(tile_clip)

    root.extrude_shapely(main_road_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(branch_road_poly, -0.05, 0.0, asphalt_branch, top_mat=asphalt_branch)

    # 3. Central Greenbelt Median (`Z = 0.16 m`)
    median_segs = ([-11000.0, -10969.51, -10884.4, -10873.5], [-10856.5, -10813.0], [-10783.0, -10731.0], [-10713.0, -10599.0, -10474.0, -10445.0])
    med_curbs, med_soils = [], []
    for seg_ys in median_segs:
        mc = _gap_poly(
            lambda wy: interp_hf(HF_WEST_CX, wy) + 0.5 * W_CARRIAGE + 0.08,
            lambda wy: interp_hf(HF_EAST_CX, wy) - 0.5 * W_CARRIAGE - 0.08,
            seg_ys,
        ).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
        ms = mc.buffer(-0.28).intersection(apron_clip)
        med_curbs.append(mc)
        if not ms.is_empty:
            med_soils.append(ms)
        y_a, y_b = max(-10999.3, seg_ys[0] + 0.4), seg_ys[-1] - 0.4
        n_p = max(2, int((y_b - y_a) / 4.5))
        for kp in range(n_p):
            ya = y_a + kp * ((y_b - y_a) / n_p)
            yb = y_a + (kp + 1) * ((y_b - y_a) / n_p)
            for edge_fn in (
                lambda wy: interp_hf(HF_WEST_CX, wy) + 0.5 * W_CARRIAGE + 0.48,
                lambda wy: interp_hf(HF_EAST_CX, wy) - 0.5 * W_CARRIAGE - 0.48,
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

    # 4. East-Side Station-Front Bus Island (`站前公交岛`, `Y = -10998.5 .. -10896.0`) & Slow-Traffic Channel
    bus_islands = []
    for iy0, iy1 in ((-10998.5, -10939.5), (-10927.5, -10896.0)):
        i_ys = [iy0 + k * (iy1 - iy0) / 8.0 for k in range(9)]
        body_i = _gap_poly(
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 0.22,
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 3.10,
            i_ys,
        )
        n0 = Point(*w2l(interp_hf(HF_EAST_CX, iy0) + 0.5 * W_CARRIAGE + 1.66, iy0)).buffer(1.40, quad_segs=10)
        n1 = Point(*w2l(interp_hf(HF_EAST_CX, iy1) + 0.5 * W_CARRIAGE + 1.66, iy1)).buffer(1.40, quad_segs=10)
        isl = unary_union([body_i, n0, n1]).difference(all_road_poly.buffer(0.08)).intersection(tile_clip)
        bus_islands.append(isl)
    bus_island_union = unary_union(bus_islands)
    root.extrude_shapely(bus_island_union, -0.01, 0.16, curb_granite, top_mat=sidewalk_paver)

    cycle_bay_ys = [-10999.5, -10970.0, -10933.0, -10892.0]
    cycle_bay_poly = _gap_poly(
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 3.14,
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 6.55,
        cycle_bay_ys,
    ).difference(unary_union([all_road_poly.buffer(0.06), bus_island_union.buffer(0.02)])).intersection(tile_clip)
    root.extrude_shapely(cycle_bay_poly, -0.02, 0.035, cycle_slate, top_mat=cycle_slate)

    ys_north_sw = [-10892.0, -10884.4, -10864.79, -10812.0, -10785.0, -10722.3, -10599.0, -10474.0, -10436.2]
    sw_east = _gap_poly(
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 0.08,
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 5.4,
        ys_north_sw,
    )
    sw_west = _gap_poly(
        lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 5.4,
        lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 0.08,
        ys,
    )
    sw_hfs_n = Polygon([w2l(-8316.0, -10713.6), w2l(-8000.0, -10709.6), w2l(-8000.0, -10704.8), w2l(-8316.0, -10709.0)]).buffer(0)
    sw_hfs_s = Polygon([w2l(-8316.0, -10728.4), w2l(-8316.0, -10733.5), w2l(-8000.0, -10729.8), w2l(-8000.0, -10723.2)]).buffer(0)
    # Subtract the `BD_009 F05-DM` sunken underground garage ramp slot (`X = -8045.8..-8027.0, Y = -10729.2..-10725.4`)!
    garage_ramp_hole = _rect_poly(-8045.8, -8027.0, -10729.2, -10725.4)
    sidewalk_union = unary_union([sw_east, sw_west, sw_hfs_n, sw_hfs_s]).difference(
        unary_union([all_road_poly.buffer(0.06), bus_island_union, cycle_bay_poly, garage_ramp_hole])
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

    # 5. Open Ground-Level Pedestrian Plaza & Walkway to Wanda SW Entrance + Reserved Wanda Pad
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

    walk_corridor = _rect_poly(-8276.0, -8101.5, -10939.2, -10926.2).intersection(sw_open_plaza.buffer(-0.15))
    if not walk_corridor.is_empty:
        root.extrude_shapely(walk_corridor, 0.148, 0.156, walkway_granite_lt, top_mat=walkway_granite_lt)
    for kb_st in range(18):
        wx_st = -8272.0 + kb_st * 9.4
        band_p = _rect_poly(wx_st, wx_st + 1.15, -10939.2, -10926.2).intersection(sw_open_plaza.buffer(-0.15))
        if not band_p.is_empty:
            root.extrude_shapely(band_p, 0.150, 0.158, walkway_granite_dk, top_mat=walkway_granite_dk)
    ns_prom = unary_union([
        _rect_poly(-8228.0, -8214.4, -10862.0, -10731.0),
        _rect_poly(-8214.5, -8102.5, -10863.5, -10851.6),
        _rect_poly(-8116.0, -8102.4, -10966.0, -10851.6),
    ]).intersection(sw_open_plaza.buffer(-0.15))
    if not ns_prom.is_empty:
        root.extrude_shapely(ns_prom, 0.148, 0.156, walkway_granite_lt, top_mat=walkway_granite_lt)

    # Wanda West & SW Entrance Forecourt Patterned Paving (`门前铺装`, strictly outside `wanda_poly`!)
    sw_entry_field = _rect_poly(-8127.5, -8102.45, -10948.5, -10917.5).intersection(sw_open_plaza.buffer(-0.12))
    if not sw_entry_field.is_empty:
        root.extrude_shapely(sw_entry_field, 0.150, 0.158, entry_court_warm, top_mat=entry_court_warm)
    sw_entry_frame = unary_union([
        _rect_poly(-8127.5, -8125.9, -10948.5, -10917.5),
        _rect_poly(-8127.5, -8102.45, -10948.5, -10947.0),
        _rect_poly(-8127.5, -8102.45, -10919.0, -10917.5),
        _rect_poly(-8119.0, -8117.6, -10946.0, -10920.0),
        _rect_poly(-8110.5, -8109.1, -10944.0, -10922.0),
        _rect_poly(-8127.5, -8102.45, -10935.4, -10934.3),
        _rect_poly(-8127.5, -8102.45, -10931.7, -10930.6),
    ]).intersection(sw_open_plaza.buffer(-0.12))
    if not sw_entry_frame.is_empty:
        root.extrude_shapely(sw_entry_frame, 0.152, 0.160, entry_court_border, top_mat=entry_court_border)

    # Golden Street West-Corner Forecourt Banded Paving (`X = -8228..-8214.5, Y = -10863..-10754` & `Y = -10863..-10851.7`)
    west_corner_bands = []
    for ky_b in range(11):
        wy_b0 = -10858.0 + ky_b * 9.6
        west_corner_bands.append(_rect_poly(-8227.5, -8214.45, wy_b0, wy_b0 + 1.15))
    for kx_b in range(10):
        wx_b0 = -8211.0 + kx_b * 10.6
        west_corner_bands.append(_rect_poly(wx_b0, wx_b0 + 1.15, -10863.2, -10851.7))
    wc_band_poly = unary_union(west_corner_bands).intersection(sw_open_plaza.buffer(-0.15))
    if not wc_band_poly.is_empty:
        root.extrude_shapely(wc_band_poly, 0.150, 0.158, walkway_granite_dk, top_mat=walkway_granite_dk)

    # Drop-off Curb Apron & Tactile Crossing Pads flanking `p_ny_west` at the `Y = -10933` station-to-Wanda walkway
    dropoff_apron = unary_union([
        Polygon([w2l(*_ny_pt(53.0, 9.55)), w2l(*_ny_pt(80.0, 9.55)), w2l(*_ny_pt(80.0, 12.6)), w2l(*_ny_pt(53.0, 12.6))]),
        Polygon([w2l(*_ny_pt(117.0, 9.55)), w2l(*_ny_pt(139.0, 9.55)), w2l(*_ny_pt(139.0, 12.6)), w2l(*_ny_pt(117.0, 12.6))]),
    ]).intersection(sw_open_plaza.buffer(-0.10))
    if not dropoff_apron.is_empty:
        root.extrude_shapely(dropoff_apron, 0.150, 0.159, entry_court_warm, top_mat=entry_court_warm)
    for n_tac in (-6.35, 6.35):
        tx_p, ty_p = _ny_pt(94.4, n_tac)
        tac_pad = Point(*w2l(tx_p, ty_p)).buffer(1.4, quad_segs=6).intersection(sw_open_plaza.buffer(-0.08))
        if not tac_pad.is_empty:
            root.extrude_shapely(tac_pad, 0.151, 0.161, tactile_yellow, top_mat=tactile_yellow)

    # Stone sphere bollards along Wanda's North main plaza (`X = -8102 .. -8058`, keeping North retaining walls & NE ramp clear)
    for kb in range(6):
        wx_b = -8101.5 + kb * 8.4
        if wx_b <= -8058.0:
            lx_b, ly_b = w2l(wx_b, -10728.6)
            root.cylinder((lx_b, ly_b, 0.15), (lx_b, ly_b, 0.50), 0.21, bollard_stone, 10, r2=0.14)
    # Stone sphere bollards guarding the walkway portals & SW entrance court (strictly outside `all_road_poly`!)
    for wy_sb in (-10939.4, -10936.8, -10929.0, -10926.4):
        for wx_sb in (-8252.5, -8222.0, -8125.2):
            if sw_open_plaza.contains(Point(*w2l(wx_sb, wy_sb))):
                lx_s, ly_s = w2l(wx_sb, wy_sb)
                root.cylinder((lx_s, ly_s, 0.15), (lx_s, ly_s, 0.48), 0.19, bollard_stone, 10, r2=0.13)
    for s_bl in (18.0, 26.0, 34.0, 42.0, 86.5, 102.5):
        bx_w, by_w = _ny_pt(s_bl, 6.75)
        if sw_open_plaza.contains(Point(*w2l(bx_w, by_w))):
            lx_s, ly_s = w2l(bx_w, by_w)
            root.cylinder((lx_s, ly_s, 0.15), (lx_s, ly_s, 0.48), 0.18, bollard_stone, 10, r2=0.12)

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
            garage_ramp_hole.buffer(0.02),
            med_curb_union,
        ])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # Low black tubular perimeter posts on the East Station-Front Bus Island
    for iy0_r, iy1_r in ((-10996.0, -10942.0), (-10925.0, -10899.0)):
        yc_r = iy0_r
        while yc_r + 2.8 <= iy1_r:
            x0_i, y0_i = w2l(interp_hf(HF_EAST_CX, yc_r) + 0.5 * W_CARRIAGE + 2.82, yc_r)
            x1_i, y1_i = w2l(interp_hf(HF_EAST_CX, yc_r + 2.8) + 0.5 * W_CARRIAGE + 2.82, yc_r + 2.8)
            root.cylinder((x0_i, y0_i, 0.16), (x0_i, y0_i, 0.78), 0.036, bollard_black, 8)
            root.beam((x0_i, y0_i, 0.70), (x1_i, y1_i, 0.70), 0.030, 0.030, bollard_black)
            yc_r += 2.8

    # White outer sidewalk pedestrian/bike guardrails + `BD_009 F05-DM-R` Huaifang South Rd East white motor/bike arch guardrail!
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

    # `BD_009 F05-DM-R` eastern Huaifang South Rd white U-arch motorized/non-motorized guardrail (`X = -8043 .. -8003`, east of garage mouth!)
    for kx_r in range(13):
        xa_r = -8043.0 + kx_r * 3.0
        xb_r = min(-8002.0, xa_r + 3.0)
        if xa_r >= -8003.0:
            break
        ya_c = -10721.0 + ((xa_r - (-8324.0)) / 324.0) * 4.6
        yb_c = -10721.0 + ((xb_r - (-8324.0)) / 324.0) * 4.6
        for dy_rl in (-4.45, 4.45):
            rx0, ry0 = w2l(xa_r, ya_c + dy_rl)
            rx1, ry1 = w2l(xb_r, yb_c + dy_rl)
            root.box((rx0, ry0, 0.045), (0.24, 0.30, 0.09), rail_base)
            root.cylinder((rx0, ry0, 0.09), (rx0, ry0, 0.96), 0.028, rail_white, 6)
            root.beam((rx0, ry0, 0.92), (rx1, ry1, 0.92), 0.036, 0.036, rail_white)
            root.beam((rx0, ry0, 0.22), (rx1, ry1, 0.22), 0.028, 0.028, rail_white)

    for wy_bp in (-10889.0, -10853.5, -10829.0):
        bx_e, by_e = w2l(interp_hf(HF_EAST_CX, wy_bp) + 0.5 * W_CARRIAGE + 0.45, wy_bp)
        root.cylinder((bx_e, by_e, 0.15), (bx_e, by_e, 0.86), 0.065, bollard_black, 8)

    # 6. Road Wear, Manhole Covers & Polyline-Interpolated Calibrated Markings (`beijing_bj12_lines.py` exact compliance!)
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

    # A. Exact Polyline-Interpolated `0.15 m` Solid Orange & White Longitudinal Stripes (`Z = 0.0034 m`, zero `0.2 m` inset at `Y = -11000`!)
    def _extrude_continuous_stripe(
        table: tuple[float, ...],
        offset_x: float,
        spans: tuple[tuple[float, float], ...],
        half_w: float,
        z_top: float,
        mat_id: int,
    ) -> None:
        polys = []
        for y_lo, y_hi in spans:
            ys_seg = [y_lo, *(v for v in HF_WY if y_lo < v < y_hi), y_hi]
            ln = LineString([w2l(interp_hf(table, yv) + offset_x, yv) for yv in ys_seg])
            clip_b = _rect_poly(-9000.0, -8000.0, y_lo, y_hi)
            poly = ln.buffer(half_w, cap_style="square", join_style="mitre").intersection(clip_b)
            if not poly.is_empty:
                polys.append(poly)
        if polys:
            merged = unary_union(polys).intersection(tile_clip)
            root.extrude_shapely(merged, -0.005, z_top, mat_id, top_mat=mat_id)

    # 4 required solid orange stripes (`-8310.928`, `-8314.928`, `-8283.726`, `-8279.726` at `Y = -11000.0`):
    _extrude_continuous_stripe(HF_WEST_CX, -2.25, ORANGE_SPANS_F05, 0.075, 0.0034, paint_bike_orange)
    _extrude_continuous_stripe(HF_WEST_CX, -6.25, ORANGE_SPANS_F05, 0.075, 0.0034, paint_bike_orange)
    _extrude_continuous_stripe(HF_EAST_CX, +2.25, ORANGE_SPANS_F05, 0.075, 0.0034, paint_bike_orange)
    _extrude_continuous_stripe(HF_EAST_CX, +6.25, ORANGE_SPANS_F05, 0.075, 0.0034, paint_bike_orange)

    # 2 solid white inner median edge lines (`sb +6.25`, `nb -6.25`), breaking across median openings (`-10865`, `-10806.5..-10789.5`, `-10722`)
    white_edge_spans = (
        (-11000.0, -10878.0),
        (-10852.0, -10813.0),
        (-10783.0, -10735.0),
        (-10709.0, -10446.5),
    )
    _extrude_continuous_stripe(HF_WEST_CX, +6.25, white_edge_spans, 0.075, 0.0034, paint_white)
    _extrude_continuous_stripe(HF_EAST_CX, -6.25, white_edge_spans, 0.075, 0.0034, paint_white)

    # B. Synchronized 9.0 m-Cadence Polyline-Interpolated White Dashed Motor-Lane Dividers (`sb +2.00`, `nb -2.00`, centered in `8.5 m` motor width!)
    #    Phase is locked to `Y = -11000.0`: dash `k` spans `[-11000 + k*9.0 + 2.7, -11000 + k*9.0 + 6.3]`, matching F07 1:1!
    sb_dash_spans, nb_dash_spans = [], []
    for k_d in range(62):
        wy_a = -11000.0 + k_d * 9.0 + 2.7
        wy_b = wy_a + 3.6
        if wy_b > -10446.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if abs(ym - (-10865.0)) < 14.5 or abs(ym - (-10722.0)) < 15.0:
            continue
        sb_dash_spans.append((wy_a, wy_b))
        nb_dash_spans.append((wy_a, wy_b))
    _extrude_continuous_stripe(HF_WEST_CX, +2.00, tuple(sb_dash_spans), 0.075, 0.0034, paint_white)
    _extrude_continuous_stripe(HF_EAST_CX, -2.00, tuple(nb_dash_spans), 0.075, 0.0034, paint_white)

    # C. Tangent-Aligned Junction Stop Lines, Zebra Crosswalks & Directional Motor-Lane Arrows (strictly inside motor lanes!)
    #    1) Nanyuan West Rd junction (`wy ~ -10865`)
    yaw_nb_j1 = hf_tangent_yaw(HF_EAST_CX, -10878.5, northbound=True)
    yaw_sb_j1 = hf_tangent_yaw(HF_WEST_CX, -10852.5, northbound=False)
    ec_j1 = interp_hf(HF_EAST_CX, -10878.5)
    wc_j1 = interp_hf(HF_WEST_CX, -10852.5)
    _oriented_bar(root, ec_j1 - 2.00, -10878.6, yaw_nb_j1, 0.45, 8.20, 0.0036, paint_white)
    _oriented_bar(root, wc_j1 + 2.00, -10852.4, yaw_sb_j1, 0.45, 8.20, 0.0036, paint_white)
    for kz in range(-5, 6):
        _oriented_bar(root, ec_j1 + kz * 1.06, -10875.8, yaw_nb_j1, 3.20, 0.50, 0.0036, paint_white)
        _oriented_bar(root, wc_j1 + kz * 1.06, -10855.0, yaw_sb_j1, 3.20, 0.50, 0.0036, paint_white)
    # Crosswalk across Nanyuan West Rd mouth & open walkway zebra at `X ≈ -8233, Y ≈ -10933`
    ny_yaw = math.atan2(-10983.18 - (-10864.79), -8190.21 - (-8303.53))
    for kz_n in range(-3, 4):
        _oriented_bar(root, -8291.5 + kz_n * 0.95, -10869.0 - kz_n * 0.98, ny_yaw, 0.50, 3.20, 0.0036, paint_white)
    for kz_w in range(7):
        zy_w = -10937.8 + kz_w * 1.65
        quad_w(-8243.5, -8231.5, zy_w, zy_w + 0.76, 0.0036, paint_white)
    # Vehicular drop-off lay-by pavement markings, yield stop bars & guide arrows along `p_ny_west` (`车行落客关系`)
    for s_stop in (86.8, 102.0):
        sx_p, sy_p = _ny_pt(s_stop, 0.0)
        _oriented_bar(root, sx_p, sy_p, ny_yaw, 0.42, 10.2, 0.0036, paint_white)
    for s_d0, s_d1 in ((54.0, 79.0), (118.0, 138.0)):
        sd = s_d0
        while sd + 2.4 <= s_d1:
            dx_p, dy_p = _ny_pt(sd + 1.1, 5.55)
            _oriented_bar(root, dx_p, dy_p, ny_yaw, 2.10, 0.15, 0.0035, paint_white)
            sd += 3.8
        # Outer white bay frame & center divider tick inside each drop-off pocket
        mx_p, my_p = _ny_pt(0.5 * (s_d0 + s_d1), 9.10)
        _oriented_bar(root, mx_p, my_p, ny_yaw, s_d1 - s_d0 - 1.2, 0.14, 0.0035, paint_white)
        tx_p, ty_p = _ny_pt(0.5 * (s_d0 + s_d1), 7.45)
        _oriented_bar(root, tx_p, ty_p, ny_yaw, 0.16, 3.10, 0.0035, paint_white)
    # Centerline dashed yellow/orange guide along `p_ny_west` (uses `paint_hfs_dash`, NOT `paint_bike_orange`!)
    for ks_ny in range(13):
        s_ny = 16.0 + ks_ny * 10.0
        if 84.0 <= s_ny <= 104.0:
            continue
        cx_ny, cy_ny = _ny_pt(s_ny, 0.0)
        _oriented_bar(root, cx_ny, cy_ny, ny_yaw, 4.0, 0.14, 0.0035, paint_hfs_dash)
    # Garage throat entry arrow at `X = -8050.5, Y = -10726.6` leading smoothly into the NE sunken ramp
    _turn_arrow(root, -8051.2, -10726.6, -0.18, paint_white, turn=0)

    # Motor-lane arrows in `Main` & `Ref_S17_axis` foreground (`Y = -10882.2`, centered at `ec - 4.15` & `ec + 0.10`, inside `[-6.25, +2.25]`!)
    ec_ar1 = interp_hf(HF_EAST_CX, -10882.2)
    wc_ar1 = interp_hf(HF_WEST_CX, -10847.5)
    _turn_arrow(root, ec_ar1 - 4.15, -10882.2, yaw_nb_j1, paint_white, turn=0)
    _turn_arrow(root, ec_ar1 + 0.10, -10882.2, yaw_nb_j1, paint_white, turn=-1)
    _turn_arrow(root, wc_ar1 + 4.15, -10847.5, yaw_sb_j1, paint_white, turn=1)
    _turn_arrow(root, wc_ar1 - 0.10, -10847.5, yaw_sb_j1, paint_white, turn=0)

    #    2) Huaifang South Rd 4-way junction (`wy ~ -10722`)
    yaw_nb_j2 = hf_tangent_yaw(HF_EAST_CX, -10735.5, northbound=True)
    yaw_sb_j2 = hf_tangent_yaw(HF_WEST_CX, -10708.5, northbound=False)
    ec_j2_s = interp_hf(HF_EAST_CX, -10735.5)
    wc_j2_n = interp_hf(HF_WEST_CX, -10708.5)
    _oriented_bar(root, ec_j2_s - 2.00, -10735.8, yaw_nb_j2, 0.45, 8.20, 0.0036, paint_white)
    _oriented_bar(root, wc_j2_n + 2.00, -10708.2, yaw_sb_j2, 0.45, 8.20, 0.0036, paint_white)
    for wy_cw, yaw_cw in ((-10733.0, yaw_nb_j2), (-10711.0, yaw_sb_j2)):
        ec_c = interp_hf(HF_EAST_CX, wy_cw)
        wc_c = interp_hf(HF_WEST_CX, wy_cw)
        for kz in range(-5, 6):
            _oriented_bar(root, ec_c + kz * 1.06, wy_cw, yaw_cw, 3.20, 0.50, 0.0036, paint_white)
            _oriented_bar(root, wc_c + kz * 1.06, wy_cw, yaw_cw, 3.20, 0.50, 0.0036, paint_white)
    _turn_arrow(root, interp_hf(HF_EAST_CX, -10740.0) - 4.15, -10740.0, yaw_nb_j2, paint_white, turn=1)
    _turn_arrow(root, interp_hf(HF_EAST_CX, -10740.0) + 0.10, -10740.0, yaw_nb_j2, paint_white, turn=-1)
    _turn_arrow(root, interp_hf(HF_WEST_CX, -10704.0) + 4.15, -10704.0, yaw_sb_j2, paint_white, turn=1)
    _turn_arrow(root, interp_hf(HF_WEST_CX, -10704.0) - 0.10, -10704.0, yaw_sb_j2, paint_white, turn=-1)

    #    3) Huaifang South Rd (`槐房南路`, `F05-XG` & `F05-DM` & `BJ11_F05_01`) slanted centerline dashes & bike-edge lines
    #       Uses `paint_hfs_dash` (NOT `*_BikeOrangeStripe`)!
    hfs_yaw = math.atan2(4.6, 324.0)
    for kh_s in range(33):
        xa_h = -8306.0 + kh_s * 9.4
        if xa_h + 9.2 >= -8000.5:
            break
        xm_h = xa_h + 2.1
        t_h = (xm_h - (-8324.0)) / 324.0
        yc_h = -10721.0 + t_h * 4.6
        _oriented_bar(root, xm_h, yc_h, hfs_yaw, 4.20, 0.15, 0.0035, paint_hfs_dash)
        xm_e = xa_h + 4.6
        t_e = (xm_e - (-8324.0)) / 324.0
        yc_e = -10721.0 + t_e * 4.6
        if not (-8056.0 <= xm_e <= -8043.0):
            _oriented_bar(root, xm_e, yc_e - 4.55, hfs_yaw, 9.20, 0.14, 0.0035, paint_white)
        _oriented_bar(root, xm_e, yc_e + 4.55, hfs_yaw, 9.20, 0.14, 0.0035, paint_white)
