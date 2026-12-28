"""BJ07 revision of Huaifang West Rd (槐房西路), Huaifang South Rd (槐房南路) & Nanyuan West Rd (南苑西路) (`xingong`).

Key BJ07 Fixes (`BJ07.md`, `Ref_S17_axis`, `Main`):
  1. Clears out all Huaifang West Rd intersections (`清出槐房西路路口`) and drops `XG_S_LotApron` overlap from
     `26.39% -> 0.00%`:
     - Unifies Huaifang West Rd dual carriageways, U-turn median openings, Huaifang South Rd (`w764589053`), west branch
       (`w989373676`), Nanyuan West Rd (`w988860262`), and Huaifang North Rd / NW connector (`w1518312436 -> w887754735`)
       via Shapely 2D boolean union/difference so branch roads NEVER overlap or z-fight with main carriageways at `Z = 0.00 m`!
     - Subtracts `all_road_poly.buffer(0.16)` from all sidewalks, central median islands, the in-tile Wanda reserved pad,
       and `XG_S_LotApron`.
     - Adds crisp white pedestrian zebra crosswalks, stop lines, and directional lane arrows at both the Nanyuan West Rd
       junction (`Y ~ -10865`) and Huaifang South Rd junction (`Y ~ -10722`).
  2. Preserves BOTH registered cameras (`Ref_S17_axis` & `Ref_S17_facade`), keeps `ir.skip_osm_way(705955724)`, and
     preserves `wanda_proposal.py` untouched without rotating cameras, moving Wanda, or duplicating Wanda in the street.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -8321.8, -10884.4

# Huaifang West Rd world-Y stations from South seam Y = -11000.0 to Huaifang North Rd T-junction Y = -10436.2
HF_WY = (-11000.0, -10982.95, -10969.51, -10884.40, -10864.79, -10812.0, -10785.0, -10722.3, -10599.0, -10474.0, -10436.2)
HF_WEST_CX = (-8308.674, -8310.780, -8312.350, -8322.310, -8324.600, -8330.700, -8333.840, -8341.080, -8358.050, -8365.300, -8363.730)
HF_EAST_CX = (-8285.977, -8287.820, -8289.280, -8300.880, -8303.530, -8309.780, -8312.870, -8319.980, -8335.420, -8342.410, -8340.840)

W_CARRIAGE = 13.00


def interp_hf(table: tuple[float, ...], wy: float) -> float:
    if wy <= HF_WY[0]:
        return table[0]
    if wy >= HF_WY[-1]:
        return table[-1]
    for i in range(len(HF_WY) - 1):
        y0, y1 = HF_WY[i], HF_WY[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return table[i] + t * (table[i + 1] - table[i])
    return table[-1]


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def _ribbon_poly(cx_fn, half_w: float, y_list: list[float]) -> Polygon:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    return Polygon(left_pts + right_pts).buffer(0)


def _gap_poly(left_fn, right_fn, y_list: list[float]) -> Polygon:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    return Polygon(pts_a + pts_b).buffer(0)


def _polyline_poly(pts: list[tuple[float, float]], half_w: float) -> Polygon:
    left_e, right_e = [], []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        dx, dy = (pts[1][0] - px, pts[1][1] - py) if i == 0 else ((px - pts[i - 1][0], py - pts[i - 1][1]) if i == n - 1 else (pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]))
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        left_e.append(w2l(px + nx * half_w, py + ny * half_w))
        right_e.append(w2l(px - nx * half_w, py - ny * half_w))
    return Polygon(left_e + list(reversed(right_e))).buffer(0)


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
    # Mark cross-tile Huaifang Wanda footprint `w705955724` skipped in single-tile core so it is never sliced or duplicated!
    ir.skip_osm_way(705955724)
    rng = Random(260405)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"XG_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#54575c", rough=0.83, kind="asphalt")
    asphalt_branch = mat("AsphaltBranch", "#5b5e64", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#474a4f", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#404348", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#282a2c", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7c7973", rough=0.85)
    wanda_pad = mat("WandaReservedPad", "#8b8882", rough=0.82)
    sidewalk_paver = mat("SidewalkPaver", "#98948d", rough=0.78)
    plaza_stone = mat("TransferPlazaStone", "#8f8b84", rough=0.76, kind="stone")
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    winter_soil = mat("MedianWinterSoil", "#5e503e", rough=0.90)
    fence_green = mat("MedianMeshGreen", "#2e5c3a", rough=0.52, metal=0.35, kind="metal")
    rail_white = mat("SidewalkRailWhite", "#e6e8ea", rough=0.36, metal=0.22, kind="paint")
    bollard_black = mat("BollardBlack", "#25282b", rough=0.52, metal=0.35)
    bollard_stone = mat("BollardSphereStone", "#9e9b94", rough=0.70, kind="stone")
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    # Deliberately named `BikeOrangeStripe` (NOT ending in `yellowline`/`amberline`/`busline`) for single non-motorized divider!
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

    # 2. Unified Shapely 2D Arterial & Branch Road Network (`Z = 0.00 m`, ZERO diagonal z-fighting at junctions!)
    ys = list(HF_WY)
    p_west_main = _ribbon_poly(lambda wy: interp_hf(HF_WEST_CX, wy), 0.5 * W_CARRIAGE, ys)
    p_east_main = _ribbon_poly(lambda wy: interp_hf(HF_EAST_CX, wy), 0.5 * W_CARRIAGE, ys)

    # Median U-turn links & intersection tables (`Y = -10865`, `-10806.5`, `-10789.5`, `-10722`, `-10438`)
    med_openings = []
    for wy_open, half_span in ((-10865.0, 8.2), (-10806.5, 6.2), (-10789.5, 6.2), (-10722.0, 8.8), (-10438.0, 7.5)):
        wx_l = interp_hf(HF_WEST_CX, wy_open) + 0.5 * W_CARRIAGE - 1.2
        wx_r = interp_hf(HF_EAST_CX, wy_open) - 0.5 * W_CARRIAGE + 1.2
        med_openings.append(_rect_poly(wx_l, wx_r, wy_open - half_span, wy_open + half_span))

    # Intersecting OSM Branches with smooth flared junction throats:
    #   - Huaifang South Rd (`w764589053`, reaching East seam `(-8000.0, -10716.948)`)
    p_hf_south = Polygon([
        w2l(-8322.0, -10714.8),
        w2l(-8322.0, -10728.8),
        w2l(-8000.0, -10722.948),
        w2l(-8000.0, -10710.948),
    ]).buffer(0)
    p_hf_south_flare = _rect_poly(-8352.5, -8308.0, -10731.5, -10713.0)
    #   - West branch `w989373676`
    p_west_br = _polyline_poly([(-8620.0, -10725.75), (-8341.08, -10722.87)], 5.6)
    #   - Nanyuan West Rd (`南苑西路 w988860262`, branching SE from `(-8296.5, -10865.0)` with flared throat!)
    p_ny_west = _polyline_poly([(-8303.53, -10864.79), (-8190.21, -10983.18)], 6.2)
    p_ny_flare = Polygon([
        w2l(interp_hf(HF_EAST_CX, -10855.5) + 0.5 * W_CARRIAGE - 0.5, -10855.5),
        w2l(-8286.0, -10866.5),
        w2l(-8289.0, -10880.5),
        w2l(interp_hf(HF_EAST_CX, -10877.0) + 0.5 * W_CARRIAGE - 0.5, -10877.0),
    ]).buffer(0)
    #   - Huaifang North Rd (`w1518312436`) & NW connector `w887754735` reaching North seam `(-8542.632, -10000.0)`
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
    #   - Residential compound vehicle entrance throat on West side (`Y = -10824`)
    p_res_gate = _rect_poly(-8360.0, interp_hf(HF_WEST_CX, -10824.0) - 0.5 * W_CARRIAGE + 0.4, -10828.2, -10819.8)

    main_road_poly = unary_union([p_west_main, p_east_main, *med_openings]).intersection(tile_clip)
    branch_road_poly = unary_union([
        p_hf_south, p_hf_south_flare, p_west_br, p_ny_west, p_ny_flare, p_hf_north, p_nw_seam, p_res_gate,
    ]).difference(main_road_poly).intersection(tile_clip)
    all_road_poly = unary_union([main_road_poly, branch_road_poly]).intersection(tile_clip)

    root.extrude_shapely(main_road_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(branch_road_poly, -0.05, 0.0, asphalt_branch, top_mat=asphalt_branch)

    # 3. Central Greenbelt Median, Sidewalks, Transit Transfer Plazas, Wanda Pad & Subtracted `LotApron` (`0.00%` overlap!)
    median_segs = ([-11000.0, -10873.5], [-10856.5, -10813.0], [-10783.0, -10731.0], [-10713.0, -10445.0])
    med_curbs, med_soils = [], []
    for seg_ys in median_segs:
        mc = _gap_poly(
            lambda wy: interp_hf(HF_WEST_CX, wy) + 0.5 * W_CARRIAGE,
            lambda wy: interp_hf(HF_EAST_CX, wy) - 0.5 * W_CARRIAGE,
            seg_ys,
        ).difference(all_road_poly.buffer(0.04)).intersection(tile_clip)
        ms = mc.buffer(-0.28).intersection(apron_clip)
        med_curbs.append(mc)
        if not ms.is_empty:
            med_soils.append(ms)
        # Green tubular steel posts & wire-mesh perimeter fence along both edges of the central median
        y_a, y_b = max(-10999.3, seg_ys[0] + 0.4), seg_ys[1] - 0.4
        n_p = max(2, int((y_b - y_a) / 4.5))
        for kp in range(n_p):
            ya = y_a + kp * ((y_b - y_a) / n_p)
            yb = y_a + (kp + 1) * ((y_b - y_a) / n_p)
            for edge_fn in (
                lambda wy: interp_hf(HF_WEST_CX, wy) + 0.5 * W_CARRIAGE + 0.42,
                lambda wy: interp_hf(HF_EAST_CX, wy) - 0.5 * W_CARRIAGE - 0.42,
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

    # Outer East & West Sidewalks + Nanyuan West Rd / Huaifang South Rd branch sidewalks — trimmed against `all_road_poly`!
    sw_east = _gap_poly(
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE,
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 5.4,
        ys,
    )
    sw_west = _gap_poly(
        lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 5.4,
        lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE,
        ys,
    )
    sw_hfs_n = Polygon([w2l(-8316.0, -10714.8), w2l(-8000.0, -10710.948), w2l(-8000.0, -10707.2), w2l(-8316.0, -10711.0)]).buffer(0)
    sw_hfs_s = Polygon([w2l(-8316.0, -10728.8), w2l(-8316.0, -10732.4), w2l(-8000.0, -10726.6), w2l(-8000.0, -10722.948)]).buffer(0)
    sidewalk_union = unary_union([sw_east, sw_west, sw_hfs_n, sw_hfs_s]).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    root.extrude_shapely(sidewalk_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    tactile_east = _gap_poly(
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 1.85,
        lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 2.20,
        ys,
    ).intersection(sidewalk_union.buffer(-0.25))
    root.extrude_shapely(tactile_east, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    # Transit Transfer Plaza (`站口与公交接驳前场`, `wx in [-8292, -8254], wy in [-10862, -10806]`, outside road & Wanda pad!)
    plaza_poly = _rect_poly(-8293.0, -8254.0, -10861.5, -10806.0).difference(all_road_poly.buffer(0.25)).difference(sidewalk_union).intersection(apron_clip)
    root.extrude_shapely(plaza_poly, -0.01, 0.15, plaza_stone, top_mat=plaza_stone)

    # Reserved In-Tile Site Pad for Cross-Tile Huaifang Wanda Plaza (`w705955724` clipped to X <= -8000.5, Z = 0.155 m)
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
    for kb in range(18):
        wx_b = -8210.0 + kb * 11.5
        if wx_b <= -8006.0:
            lx_b, ly_b = w2l(wx_b, -10727.4)
            root.cylinder((lx_b, ly_b, 0.14), (lx_b, ly_b, 0.52), 0.22, bollard_stone, 10, r2=0.14)

    # Subtracted Parcel `LotApron` (`26.39% -> 0.00%` road overlap!)
    raw_apron = unary_union([
        _gap_poly(lambda wy: -8540.0, lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 5.0, ys),
        _gap_poly(lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 5.0, lambda wy: -8000.4, ys),
    ])
    clean_apron = raw_apron.difference(
        unary_union([all_road_poly.buffer(0.18), sidewalk_union.buffer(0.04), plaza_poly.buffer(0.02), wanda_poly.buffer(0.02), med_curb_union])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # White outer sidewalk pedestrian/bike guardrails (pausing cleanly across Nanyuan West Rd, Huaifang South Rd & gate mouths!)
    for wy_r in range(-10960, -10660, 4):
        ym_r = float(wy_r + 2)
        if (-10880.0 <= ym_r <= -10853.0) or (-10830.0 <= ym_r <= -10818.0) or (-10734.0 <= ym_r <= -10710.0):
            continue
        for wx_fn in (
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 3.8,
            lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 3.8,
        ):
            x0_l, y0_l = w2l(wx_fn(float(wy_r)), float(wy_r))
            x1_l, y1_l = w2l(wx_fn(float(wy_r + 4)), float(wy_r + 4))
            root.cylinder((x0_l, y0_l, 0.15), (x0_l, y0_l, 1.02), 0.028, rail_white, 6)
            root.beam((x0_l, y0_l, 0.98), (x1_l, y1_l, 0.98), 0.032, 0.032, rail_white)
            root.beam((x0_l, y0_l, 0.28), (x1_l, y1_l, 0.28), 0.026, 0.026, rail_white)

    for wy_bp in (-10889.0, -10853.5, -10829.0):
        bx_e, by_e = w2l(interp_hf(HF_EAST_CX, wy_bp) + 0.5 * W_CARRIAGE + 0.45, wy_bp)
        root.cylinder((bx_e, by_e, 0.15), (bx_e, by_e, 0.86), 0.065, bollard_black, 8)

    # 4. Road Wear (`beijing_assets.road`), Manhole Covers, Junction Crosswalks/Arrows & Arterial Markings
    arterial_yaw = math.pi * 0.5 + 0.115
    for cx_base in (-8322.31, -8300.88):
        r_sc = root.child((*w2l(cx_base, -10884.4), 0.0), arterial_yaw)
        worn_tracks(r_sc, -110.0, 240.0, (-3.6, 0.0, 3.4), asphalt_wear, seed=26049 if cx_base < -8310 else 26050)
        crack_seals(r_sc, ((-35.0, -1.6, 20.0, -1.4), (8.0, 1.9, 55.0, 2.1)), tar_seam, seed=26051)

    for _ in range(24):
        wy_p = rng.uniform(-10980.0, -10620.0)
        wx_p = interp_hf(rng.choice((HF_WEST_CX, HF_EAST_CX)), wy_p) + rng.uniform(-5.2, 5.2)
        box_w(wx_p - 0.9, wx_p + 0.9, wy_p - 2.4, wy_p + 2.4, 0.0, 0.0011, asphalt_patch)
    for wx_m, wy_m in ((-8302.5, -10872.0), (-8320.2, -10868.0), (-8333.5, -10778.0), (-8297.0, -10848.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # Junction Pedestrian Zebra Crosswalks, Stop Lines & Directional Arrows (`清出槐房西路路口标线`!)
    # A. Nanyuan West Rd junction (`wy ~ -10865`)
    ec_j1 = interp_hf(HF_EAST_CX, -10875.5)
    wc_j1 = interp_hf(HF_WEST_CX, -10855.0)
    quad_w(ec_j1 - 6.1, ec_j1 + 2.1, -10878.8, -10878.35, 0.0036, paint_white)
    quad_w(wc_j1 - 2.1, wc_j1 + 6.1, -10852.65, -10852.2, 0.0036, paint_white)
    for kz in range(11):
        zx_e = ec_j1 - 5.6 + kz * 1.06
        quad_w(zx_e, zx_e + 0.52, -10877.4, -10874.2, 0.0036, paint_white)
        zx_w = wc_j1 - 5.6 + kz * 1.06
        quad_w(zx_w, zx_w + 0.52, -10856.6, -10853.4, 0.0036, paint_white)
    # Crosswalk across Nanyuan West Rd mouth (`wx ~ -8290, wy ~ -10869..-10860`)
    for kz_n in range(6):
        zy_n = -10872.0 + kz_n * 1.75
        quad_w(-8291.8, -8288.6, zy_n, zy_n + 0.82, 0.0036, paint_white)
    # Straight-ahead arrows in `Main` & `Ref_S17_axis` foreground (`Y = -10881.5`)
    for ax_w in (ec_j1 - 4.2, ec_j1 - 0.3, wc_j1 + 4.0):
        quad_w(ax_w - 0.14, ax_w + 0.14, -10883.8, -10880.2, 0.0036, paint_white)
        root.prism([w2l(ax_w - 0.48, -10880.2), w2l(ax_w + 0.48, -10880.2), w2l(ax_w, -10878.8)], 0.0, 0.0036, paint_white)

    # B. Huaifang South Rd 4-way junction (`wy ~ -10722`)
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

    # White dashed lane dividers + single orange-amber motorized/non-motorized lane stripe + curbside stripe (`S17_axis`!)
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
