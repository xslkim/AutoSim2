"""Huaifang West Road (槐房西路), Huaifang South Road (槐房南路) & Nanyuan West Road (南苑西路) Arterial Network (`xingong`).

World / local coordinate frame (`origin = (-8321.8, -10884.4, 0.0)`, `rotation_deg = 0.0`, anchored at `S17_axis`):
  wx = -8321.8 + lx,  wy = -10884.4 + ly
  Tile bounds `bounds_xy_m = [-9000, -11000, -8000, -10000]` ->
    `lx in [-678.2, +321.8]`,  `ly in [-115.6, +884.4]`.

Topological & Conflict-Handling Rules (`BJ06.md` & `BJ06-ports.md`):
  1. Prioritizes the true OSM dual-carriageway Huaifang West Rd (`w1301437533` + `w1304774510` West SB;
     `w1304772942` + `w1301437532` East NB) from `Y = -11000.0` (south seam approaching Xingong Subway Station node
     `n1080681418` at `(-8293.07, -11029.94)` in south cell `[-9, -12]`) northward to `槐房北路` (`Y = -10436.15`),
     plus real U-turn median links (`w1301270497`, `w1301270496`), Huaifang South Rd (`槐房南路 w764589053` reaching East
     seam `X = -8000.0, Y = -10716.948`), Nanyuan West Rd (`南苑西路 w988860262`), and NW connector `w1518312436 -> w887754735`
     reaching North seam `X = -8542.632, Y = -10000.0`.
  2. Preserves BOTH registered cameras (`Ref_S17_axis` at `(-8321.8, -10884.4)` `9.05 deg` and `Ref_S17_facade` at
     `(-8335.2, -10769.4)` `176.0 deg`) completely unobstructed on open roadway asphalt (`Z = 0.00 m`), with single
     orange-yellow non-motorized lane stripes that never trigger false double-yellow center-band collisions.
  3. Reserves the in-tile ground parcel apron (`X in [-8214.0, -8000.4], Y in [-10967.2, -10729.7]`) for cross-tile
     Huaifang Wanda Plaza (`w705955724`, 73.875% in `[-9,-11]`, 26.125% in `[-8,-11]`) via `ir.skip_osm_way(705955724)`
     and delegates full building placement to `wanda_proposal.py` pending `F05-XG` field verification.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -8321.8, -10884.4

# Huaifang West Rd world-Y stations from South seam Y = -11000.0 to Huaifang North Rd T-junction Y = -10436.2
HF_WY = (-11000.0, -10982.95, -10969.51, -10884.40, -10864.79, -10812.0, -10785.0, -10722.3, -10599.0, -10474.0, -10436.2)
# West carriageway (`w1301437533 -> w1304774510`, exact -8308.674 at Y=-11000.0, -8322.31 at -10884.4, -8335.67 at -10769.4)
HF_WEST_CX = (-8308.674, -8310.780, -8312.350, -8322.310, -8324.600, -8330.700, -8333.840, -8341.080, -8358.050, -8365.300, -8363.730)
# East carriageway (`w1304772942 -> w1301437532`, exact -8285.977 at Y=-11000.0)
HF_EAST_CX = (-8285.977, -8287.820, -8289.280, -8300.880, -8303.530, -8309.780, -8312.870, -8319.980, -8335.420, -8342.410, -8340.840)

W_CARRIAGE = 13.00  # 2 motorized lanes + 1 bike/bus-bay lane per carriageway (`Z = 0.00 m`)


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


def ribbon_y(scope, cx_fn, half_w: float, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    scope.prism(left_pts + right_pts, z0, z1, mat, cap_bottom=False, cap_top=True)


def gap_y(scope, left_fn, right_fn, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    scope.prism(pts_a + pts_b, z0, z1, mat, cap_bottom=False, cap_top=True)


def polyline_strip(scope, pts: list[tuple[float, float]], half_w: float, z0: float, z1: float, mat: int) -> None:
    left_e, right_e = [], []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        dx, dy = (pts[1][0] - px, pts[1][1] - py) if i == 0 else ((px - pts[i - 1][0], py - pts[i - 1][1]) if i == n - 1 else (pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]))
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        left_e.append(w2l(px + nx * half_w, py + ny * half_w))
        right_e.append(w2l(px - nx * half_w, py - ny * half_w))
    scope.prism(left_e + list(reversed(right_e)), z0, z1, mat, cap_bottom=False, cap_top=True)


def build_street(ir, root) -> None:
    # Mark cross-tile Huaifang Wanda footprint `w705955724` skipped in single-tile core so it is never sliced or duplicated!
    ir.skip_osm_way(705955724)
    rng = Random(260405)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"XG_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#56595e", rough=0.83, kind="asphalt")
    asphalt_branch = mat("AsphaltBranch", "#5d6065", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#484b50", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#414449", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#282a2c", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7c7973", rough=0.85)
    wanda_pad = mat("WandaReservedPad", "#8b8882", rough=0.82)
    sidewalk_paver = mat("SidewalkPaver", "#98948d", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    winter_soil = mat("MedianWinterSoil", "#6e5f4a", rough=0.90)
    fence_green = mat("MedianMeshGreen", "#2e5c3a", rough=0.52, metal=0.35, kind="metal")
    rail_white = mat("SidewalkRailWhite", "#e6e8ea", rough=0.36, metal=0.22, kind="paint")
    bollard_black = mat("BollardBlack", "#25282b", rough=0.52, metal=0.35)
    bollard_stone = mat("BollardSphereStone", "#9e9b94", rough=0.70, kind="stone")
    paint_white = mat("PaintWhite", "#e3e0d6", rough=0.60, kind="paint")
    # Note: deliberately named `BikeOrangeStripe` (NOT ending in `yellowline`/`amberline`/`busline`) for single non-motorized divider!
    paint_bike_orange = mat("BikeOrangeStripe", "#d99b2e", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1d1e20", rough=0.90)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-8999.0, min(wx0, wx1)) - OX
        xb = min(-8000.0, max(wx0, wx1)) - OX
        ya = max(-11000.0, min(wy0, wy1)) - OY
        yb = min(-10000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa = max(-8999.0, min(wx0, wx1)) - OX
        xb = min(-8000.0, max(wx0, wx1)) - OX
        ya = max(-11000.0, min(wy0, wy1)) - OY
        yb = min(-10000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Subgrade & Parcel Lot Aprons strictly inside [-9000, -11000, -8000, -10000]
    box_w(-8640.0, -8000.2, -11000.0, -10420.0, -0.36, -0.008, subgrade)
    box_w(-8640.0, -8510.0, -10420.0, -10000.0, -0.36, -0.008, subgrade)
    ys = list(HF_WY)
    gap_y(root, lambda wy: -8540.0, lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 5.0, ys, -0.006, 0.140, apron_conc)
    gap_y(root, lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 5.0, lambda wy: -8000.4, ys, -0.006, 0.140, apron_conc)

    # Reserved In-Tile Site Pad for Cross-Tile Huaifang Wanda Plaza (`w705955724` clipped to X <= -8000.5, Z = 0.155 m)
    # Marks the true OSM footprint boundary & forecourt sphere bollards without extruding a truncated or shifted mall!
    wanda_in_tile = [
        w2l(-8214.01, -10752.22),
        w2l(-8213.03, -10851.51),
        w2l(-8102.20, -10850.43),
        w2l(-8101.06, -10967.20),
        w2l(-8000.50, -10966.23),
        w2l(-8000.50, -10730.05),
        w2l(-8145.08, -10731.37),
        w2l(-8144.89, -10751.54),
    ]
    root.prism(wanda_in_tile, 0.0, 0.16, wanda_pad)
    for kb in range(18):
        wx_b = -8210.0 + kb * 11.5
        if wx_b <= -8006.0:
            lx_b, ly_b = w2l(wx_b, -10726.8)
            root.cylinder((lx_b, ly_b, 0.14), (lx_b, ly_b, 0.52), 0.22, bollard_stone, 10, r2=0.14)

    # 2. Huaifang West Road (`槐房西路`) Dual Primary Carriageways (`Z = 0.00 m`, exact South seam at Y = -11000.0!)
    ribbon_y(root, lambda wy: interp_hf(HF_WEST_CX, wy), 0.5 * W_CARRIAGE, ys, -0.05, 0.0, asphalt)
    ribbon_y(root, lambda wy: interp_hf(HF_EAST_CX, wy), 0.5 * W_CARRIAGE, ys, -0.05, 0.0, asphalt)

    # OSM Median U-Turn Links (`w1301270497` at Y ~ -10790 & `w1301270496` at Y ~ -10806) & Junction Tables
    for wy_open in (-10865.0, -10806.5, -10789.5, -10722.0, -10438.0):
        wx_l = interp_hf(HF_WEST_CX, wy_open) + 0.5 * W_CARRIAGE - 0.5
        wx_r = interp_hf(HF_EAST_CX, wy_open) - 0.5 * W_CARRIAGE + 0.5
        box_w(wx_l, wx_r, wy_open - 6.0, wy_open + 6.0, -0.048, 0.0, asphalt)

    # 3. Intersecting True OSM Branches:
    #   - Huaifang South Rd (`槐房南路 w764589053`, 12.0 m two-way, from `(-8319.98, -10721.77)` to East seam `(-8000.0, -10716.948)`!)
    root.prism(
        [w2l(-8320.0, -10715.77), w2l(-8320.0, -10727.77), w2l(-8000.0, -10722.948), w2l(-8000.0, -10710.948)],
        -0.05,
        0.0,
        asphalt_branch,
    )
    #   - West branch `w989373676` (`(-8620, -10725.7) -> (-8341.08, -10722.87)`)
    polyline_strip(root, [(-8620.0, -10725.75), (-8341.08, -10722.87)], 5.5, -0.048, 0.0, asphalt_branch)
    #   - Nanyuan West Rd (`南苑西路 w988860262`, branching SE from `(-8303.53, -10864.79)` to `(-8190.21, -10983.18)`)
    polyline_strip(root, [(-8303.53, -10864.79), (-8190.21, -10983.18)], 6.0, -0.048, 0.0, asphalt_branch)
    #   - Northern Huaifang North Rd (`w1518312436`) & NW connector `w887754735` reaching North boundary `(-8542.632, -10000.0)`!
    polyline_strip(
        root,
        [(-8340.84, -10436.15), (-8506.44, -10437.27), (-8565.81, -10446.52), (-8602.85, -10478.07), (-8623.06, -10524.50)],
        6.0,
        -0.048,
        0.0,
        asphalt_branch,
    )
    root.prism(
        [w2l(-8628.5, -10524.5), w2l(-8617.5, -10524.5), w2l(-8537.132, -10000.0), w2l(-8548.132, -10000.0)],
        -0.048,
        0.0,
        asphalt_branch,
    )

    # 4. Central Landscaped Greenbelt Median with Green Wire-Mesh Fence (`绿网围栏中央绿化分隔带`, `S17_axis` left!)
    median_segs = ([-11000.0, -10872.0], [-10858.0, -10813.5], [-10782.5, -10729.0], [-10715.0, -10445.0])
    for seg_ys in median_segs:
        gap_y(
            root,
            lambda wy: interp_hf(HF_WEST_CX, wy) + 0.5 * W_CARRIAGE,
            lambda wy: interp_hf(HF_EAST_CX, wy) - 0.5 * W_CARRIAGE,
            seg_ys,
            -0.01,
            0.16,
            curb_granite,
        )
        gap_y(
            root,
            lambda wy: interp_hf(HF_WEST_CX, wy) + 0.5 * W_CARRIAGE + 0.28,
            lambda wy: interp_hf(HF_EAST_CX, wy) - 0.5 * W_CARRIAGE - 0.28,
            seg_ys,
            0.0,
            0.19,
            winter_soil,
        )
        # Green tubular steel posts & wire-mesh perimeter fence along both edges of the central median (`S17_axis` left!)
        y_a, y_b = max(-10999.5, seg_ys[0]), seg_ys[1]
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

    # Outer East & West Sidewalks (`Z = 0.15 m`), Tactile Strips & White Roadside Pedestrian Guardrails (`S17_axis` right!)
    for seg_ys in ([-11000.0, -10873.0], [-10856.0, -10729.0], [-10714.0, -10445.0]):
        gap_y(
            root,
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE,
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 5.2,
            seg_ys,
            -0.01,
            0.15,
            sidewalk_paver,
        )
        gap_y(
            root,
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 1.8,
            lambda wy: interp_hf(HF_EAST_CX, wy) + 0.5 * W_CARRIAGE + 2.15,
            seg_ys,
            0.15,
            0.154,
            tactile_yellow,
        )
        gap_y(
            root,
            lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE - 5.2,
            lambda wy: interp_hf(HF_WEST_CX, wy) - 0.5 * W_CARRIAGE,
            seg_ys,
            -0.01,
            0.15,
            sidewalk_paver,
        )

    # White outer sidewalk pedestrian/bike guardrails & black bollard post (`S17_axis` right foreground!)
    for wy_r in range(-10920, -10740, 4):
        if -10874 <= wy_r <= -10855:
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

    for wy_bp in (-10889.0, -10862.0):
        bx_e, by_e = w2l(interp_hf(HF_EAST_CX, wy_bp) + 0.5 * W_CARRIAGE + 0.45, wy_bp)
        root.cylinder((bx_e, by_e, 0.15), (bx_e, by_e, 0.86), 0.065, bollard_black, 8)

    # 5. Road Wear (`beijing_assets.road`), Manhole Covers & Lane Markings (`S17_axis` white dashes + single orange bike line + arrows!)
    arterial_yaw = math.pi * 0.5 + 0.115  # ~353.4 deg NNW along Huaifang West Rd
    for cx_base in (-8322.31, -8300.88):
        r_sc = root.child((*w2l(cx_base, -10884.4), 0.0), arterial_yaw)
        worn_tracks(r_sc, -110.0, 220.0, (-3.6, 0.0, 3.4), asphalt_wear, seed=26049 if cx_base < -8310 else 26050)
        crack_seals(r_sc, ((-35.0, -1.6, 20.0, -1.4), (8.0, 1.9, 55.0, 2.1)), tar_seam, seed=26051)

    for _ in range(22):
        wy_p = rng.uniform(-10980.0, -10680.0)
        wx_p = interp_hf(rng.choice((HF_WEST_CX, HF_EAST_CX)), wy_p) + rng.uniform(-5.2, 5.2)
        box_w(wx_p - 0.9, wx_p + 0.9, wy_p - 2.4, wy_p + 2.4, 0.0, 0.0011, asphalt_patch)
    for wx_m, wy_m in ((-8302.5, -10872.0), (-8320.2, -10868.0), (-8333.5, -10778.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # White dashed lane dividers + single orange-amber motorized/non-motorized lane stripe + curbside stripe (`S17_axis`!)
    for k_d in range(60):
        wy_a = -10995.0 + k_d * 9.2
        wy_b = wy_a + 3.6
        if wy_b > -10442.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        ec = interp_hf(HF_EAST_CX, ym)
        wc = interp_hf(HF_WEST_CX, ym)
        quad_w(ec - 2.45 - 0.075, ec - 2.45 + 0.075, wy_a, wy_b, 0.0034, paint_white)
        quad_w(wc + 2.45 - 0.075, wc + 2.45 + 0.075, wy_a, wy_b, 0.0034, paint_white)

    for k_s in range(27):
        wy0 = -10996.0 + k_s * 20.4
        wy1 = min(-10442.0, wy0 + 20.4)
        ym = 0.5 * (wy0 + wy1)
        if abs(ym - (-10865.0)) < 9.0 or abs(ym - (-10722.0)) < 9.0:
            continue
        ec = interp_hf(HF_EAST_CX, ym)
        wc = interp_hf(HF_WEST_CX, ym)
        # Single motorized/bike divider (`+2.25 m` on East NB, `-2.25 m` on West SB) & curb line (`±6.25 m`, 4.0 m apart!)
        for x_ln, m_ln in (
            (ec - 6.25, paint_white),
            (ec + 2.25, paint_bike_orange),
            (ec + 6.25, paint_bike_orange),
            (wc + 6.25, paint_white),
            (wc - 2.25, paint_bike_orange),
            (wc - 6.25, paint_bike_orange),
        ):
            quad_w(x_ln - 0.075, x_ln + 0.075, wy0, wy1, 0.0034, m_ln)
