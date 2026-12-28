"""Fengke Road (丰科路) Tech-Park Boulevard & Waihuan West Road (外环西路) Real Junction (`fengke`).

World / local coordinate frame (`origin = (-14112.6, -9518.7, 0.0)`, `rotation_deg = 0.0`):
  wx = -14112.6 + lx,  wy = -9518.7 + ly
  Tile bounds `bounds_xy_m = [-15000, -10000, -14000, -9000]` ->
    `lx in [-887.4, +112.6]`,  `ly in [-481.3, +518.7]`.

Key Topological & Seam Rules (`BJ06-ports.md`):
  1. Excludes underground subway station `w126858727` (`layer = -2`) from generating any above-ground massing (`ir.skip_osm_way(126858727)`).
  2. Models Waihuan West Road (`外环西路 w1193270374`, 14.0 m two-way surface road) continuously from the West tile seam
     `X = -15000.0, Y = -9861.688` (`bearing = 100.98 deg` EB / `280.98 deg` WB, `Y_curbs = [-9854.557, -9868.819]`, shared 1:1
     with F04 `fengtai-abp`) eastward along its OSM polyline to `(-14115.10, -9886.31)`, joining Fengke Rd Southbound (`w654645991`)
     as a real right-in/right-out T-junction while keeping the ~15.8 m central median to Fengke Rd Northbound (`w992239087` at
     `(-14099.29, -9886.22)`) unbroken pending median-opening field survey.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -14112.6, -9518.7

# Fengke Rd world-Y stations from South boundary Y = -10000.0 to North boundary Y = -9000.0
FK_WY = (-10000.0, -9945.0, -9886.31, -9750.0, -9616.45, -9598.88, -9518.70, -9349.24, -9000.0)
# Southbound 3-lane main (`w1266347469 -> w654645991`, width = 11.1 m)
FK_SB_CX = (-14105.121, -14110.13, -14115.10, -14124.50, -14131.79, -14131.20, -14131.00, -14126.64, -14118.45)
# Northbound 3-lane main (`w992239087 -> w1167293766 -> w1167293768`, width = 11.1 m; at -9518.7 right lane centers on -14112.6!)
FK_NB_CX = (-14088.814, -14093.78, -14099.29, -14109.70, -14116.20, -14116.10, -14116.05, -14112.40, -14102.00)

W_MAIN = 11.10
W_DIV = 2.70
W_SERVICE = 5.80

# Waihuan West Rd (`w1193270374`) exact OSM polyline from X = -15000.0 seam to Fengke Rd SB junction (-14115.10, -9886.31)
WAIHUAN_PTS = (
    (-15000.000, -9861.688),
    (-14897.110, -9881.650),
    (-14756.940, -9887.200),
    (-14713.250, -9887.560),
    (-14573.040, -9888.330),
    (-14422.460, -9889.180),
    (-14126.680, -9886.420),
    (-14115.100, -9886.310),
)
W_WAIHUAN = 14.00


def interp_fk(table: tuple[float, ...], wy: float) -> float:
    if wy <= FK_WY[0]:
        return table[0]
    if wy >= FK_WY[-1]:
        return table[-1]
    for i in range(len(FK_WY) - 1):
        y0, y1 = FK_WY[i], FK_WY[i + 1]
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


def waihuan_strip(scope, pts: tuple[tuple[float, float], ...], off_n: float, off_s: float, z0: float, z1: float, mat: int, clip_x_min: float = -15000.0) -> None:
    """Build offset strip along Waihuan West Rd polyline with exact X = clip_x_min vertical seam cut."""
    north_edge = []
    south_edge = []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            dx, dy = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length  # Unit normal pointing North (+Y) for Eastbound (+X) polyline
        if i == 0 and abs(px - clip_x_min) < 1e-3:
            # Exact vertical intersection along X = -15000.0 grid boundary (`dy_seam = offset / cos(10.98 deg)`)!
            cos_a = dx / length
            north_edge.append(w2l(clip_x_min, py + off_n / cos_a))
            south_edge.append(w2l(clip_x_min, py + off_s / cos_a))
        else:
            north_edge.append(w2l(px + nx * off_n, py + ny * off_n))
            south_edge.append(w2l(px + nx * off_s, py + ny * off_s))
    scope.prism(north_edge + list(reversed(south_edge)), z0, z1, mat, cap_bottom=False, cap_top=True)


def build_street(ir, root) -> None:
    # Explicitly mark underground subway station `w126858727` (`layer=-2`) skipped!
    ir.skip_osm_way(126858727)
    rng = Random(260403)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"FK_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#54575c", rough=0.83, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#5b5e63", rough=0.84, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#7d4a42", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#474a4f", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#404348", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#292a2c", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7a7771", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#96928b", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    winter_turf = mat("WinterDryGrass", "#9d8864", rough=0.90)
    hedge_soil = mat("HedgeSoil", "#453c31", rough=0.91)
    paint_white = mat("PaintWhite", "#e3e0d6", rough=0.60, kind="paint")
    paint_yellow = mat("PaintDividerYellow", "#d8a636", rough=0.60, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    fence_black = mat("MedianFenceBlack", "#1e2124", rough=0.45, metal=0.52, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1d1e20", rough=0.90)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-15000.0, min(wx0, wx1)) - OX
        xb = min(-14000.0, max(wx0, wx1)) - OX
        ya = max(-10000.0, min(wy0, wy1)) - OY
        yb = min(-9000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa = max(-15000.0, min(wx0, wx1)) - OX
        xb = min(-14000.0, max(wx0, wx1)) - OX
        ya = max(-10000.0, min(wy0, wy1)) - OY
        yb = min(-9000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Ground subgrade & parcel aprons across Fengke corridor (`[-14380, -14000] x [-10000, -9000]`) & Waihuan corridor
    box_w(-14380.0, -14000.2, -10000.0, -9000.0, -0.36, -0.008, subgrade)
    box_w(-15000.0, -14380.0, -9940.0, -9820.0, -0.36, -0.008, subgrade)
    ys = list(FK_WY)
    gap_y(
        root,
        lambda wy: -14375.0,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 4.5,
        ys,
        -0.006,
        0.140,
        apron_conc,
    )
    gap_y(
        root,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 4.5,
        lambda wy: -14000.4,
        ys,
        -0.006,
        0.140,
        apron_conc,
    )

    # 2. Fengke Road Dual 3-Lane Main Carriageways + East & West Service/Bike Lanes (`Z = 0.00 m`)
    ribbon_y(root, lambda wy: interp_fk(FK_SB_CX, wy), 0.5 * W_MAIN, ys, -0.05, 0.0, asphalt)
    ribbon_y(root, lambda wy: interp_fk(FK_NB_CX, wy), 0.5 * W_MAIN, ys, -0.05, 0.0, asphalt)
    ribbon_y(
        root,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - 0.5 * W_SERVICE,
        0.5 * W_SERVICE,
        ys,
        -0.05,
        0.0,
        asphalt_service,
    )
    ribbon_y(
        root,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + 0.5 * W_SERVICE,
        0.5 * W_SERVICE,
        ys,
        -0.05,
        0.0,
        asphalt_service,
    )
    # Red cycle-lane warning box marking on East bike/service lane (`S18_axis` center-right!)
    box_w(-14107.4, -14102.2, -9498.0, -9488.0, -0.04, 0.0012, asphalt_bike_red)

    # Cross avenues: Wuquan Rd / Zhonghuan West Rd (`五圈路/中环西路`, Y ~ -9608) & Auto Museum S Rd (`汽车博物馆南路`, Y ~ -9348)
    for wy_cross in (-9608.0, -9348.0):
        box_w(-14375.0, -14000.4, wy_cross - 10.0, wy_cross + 10.0, -0.045, 0.0, asphalt)

    # 3. Waihuan West Road (`外环西路 w1193270374`) Real T-Junction at `(-14115.10, -9886.31)` & `X = -15000.0` Seam!
    waihuan_strip(root, WAIHUAN_PTS, 0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN, -0.05, 0.0, asphalt, clip_x_min=-15000.0)
    waihuan_strip(root, WAIHUAN_PTS, 0.5 * W_WAIHUAN + 3.5, 0.5 * W_WAIHUAN, -0.01, 0.15, sidewalk_paver, clip_x_min=-15000.0)
    waihuan_strip(root, WAIHUAN_PTS, -0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN - 3.5, -0.01, 0.15, sidewalk_paver, clip_x_min=-15000.0)
    # Smooth right-in / right-out junction apron connecting Waihuan West Rd east end `(-14115.10, -9886.31)` to Fengke SB
    # WITHOUT crossing the unbroken central median (`[-14109.55, -14104.84]`) to Fengke NB (`-14099.29`)!
    box_w(-14132.0, -14115.0, -9896.5, -9876.0, -0.048, 0.0, asphalt)
    # Single yellow centerline dashes along Waihuan West Rd (not near `S18_axis`)
    for i_w in range(len(WAIHUAN_PTS) - 1):
        x0, y0 = WAIHUAN_PTS[i_w]
        x1, y1 = WAIHUAN_PTS[i_w + 1]
        seg_l = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / seg_l, (y1 - y0) / seg_l
        s = 2.0
        while s + 4.0 < seg_l - 2.0:
            xa, ya = w2l(x0 + ux * s, y0 + uy * s)
            xb, yb = w2l(x0 + ux * (s + 4.0), y0 + uy * (s + 4.0))
            root.beam((xa, ya, 0.003), (xb, yb, 0.003), 0.15, 0.003, paint_yellow)
            s += 9.0

    # 4. Central Landscaped Median (Unbroken at Y=-9886.31!), Main-Service Dividers (`S18_axis` tan winter grass!) & Sidewalks
    for seg_ys in ([-10000.0, -9620.0], [-9596.0, -9360.0], [-9336.0, -9000.0]):
        # Central median between FK_SB east curb and FK_NB west curb (`Z = 0.16 m`)
        gap_y(
            root,
            lambda wy: interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN,
            lambda wy: interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN,
            seg_ys,
            -0.01,
            0.16,
            curb_granite,
        )
        gap_y(
            root,
            lambda wy: interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN + 0.26,
            lambda wy: interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN - 0.26,
            seg_ys,
            0.0,
            0.185,
            hedge_soil,
        )
        # East main-service divider (`S18_axis` prominent right foreground tan dry-grass verge!)
        gap_y(
            root,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV,
            seg_ys,
            -0.01,
            0.16,
            curb_granite,
        )
        gap_y(
            root,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + 0.24,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV - 0.24,
            seg_ys,
            0.0,
            0.185,
            winter_turf,
        )
        # East sidewalk
        gap_y(
            root,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 4.6,
            seg_ys,
            -0.01,
            0.15,
            sidewalk_paver,
        )
        gap_y(
            root,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.8,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 2.15,
            seg_ys,
            0.15,
            0.154,
            tactile_yellow,
        )

    # West main-service divider & west sidewalk (paused across Waihuan West Rd real T-junction `[-9896.5, -9876.0]`!)
    for seg_ys in ([-10000.0, -9897.0], [-9875.5, -9620.0], [-9596.0, -9360.0], [-9336.0, -9000.0]):
        gap_y(
            root,
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV,
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN,
            seg_ys,
            -0.01,
            0.16,
            curb_granite,
        )
        gap_y(
            root,
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV + 0.24,
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - 0.24,
            seg_ys,
            0.0,
            0.185,
            winter_turf,
        )
        gap_y(
            root,
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 4.6,
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE,
            seg_ys,
            -0.01,
            0.15,
            sidewalk_paver,
        )

    # Black Wrought-Iron Anti-Glare Fence down the center of the Fengke Rd Median (`S18_axis` prominent left fence!)
    for wy_f in range(-9592, -9364, 4):
        wy0, wy1 = float(wy_f), float(wy_f + 4)
        mx0 = 0.5 * (interp_fk(FK_SB_CX, wy0) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, wy0) - 0.5 * W_MAIN)
        mx1 = 0.5 * (interp_fk(FK_SB_CX, wy1) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, wy1) - 0.5 * W_MAIN)
        x0_l, y0_l = w2l(mx0, wy0)
        x1_l, y1_l = w2l(mx1, wy1)
        root.cylinder((x0_l, y0_l, 0.18), (x0_l, y0_l, 1.38), 0.032, fence_black, 6)
        root.beam((x0_l, y0_l, 1.28), (x1_l, y1_l, 1.28), 0.035, 0.035, fence_black)
        root.beam((x0_l, y0_l, 0.48), (x1_l, y1_l, 0.48), 0.030, 0.030, fence_black)
        if wy0 <= -9430.0:
            for kp in range(1, 8):
                t = kp / 8.0
                px, py = x0_l + t * (x1_l - x0_l), y0_l + t * (y1_l - y0_l)
                root.box((px, py, 0.88), (0.018, 0.018, 0.82), fence_black)

    # 5. Road Wear (`beijing_assets.road`), Manhole Covers & Crisp 3-Lane White Boulevard Markings (`S18_axis`!)
    road_nb = root.child((*w2l(-14116.05, -9518.7), 0.0), math.pi * 0.5)
    worn_tracks(road_nb, -75.0, 160.0, (-3.70, 0.0, 3.70, 11.2), asphalt_wear, seed=26045)
    crack_seals(
        road_nb,
        (
            (-30.0, -1.8, 18.0, -1.6),
            (-12.0, 2.2, 34.0, 2.4),
            (18.0, -3.5, 65.0, -3.2),
        ),
        tar_seam,
        seed=26046,
    )
    for _ in range(22):
        wy_p = rng.uniform(-9590.0, -9365.0)
        wx_p = interp_fk(FK_NB_CX, wy_p) + rng.uniform(-5.0, 5.0)
        box_w(wx_p - 0.9, wx_p + 0.9, wy_p - 2.6, wy_p + 2.6, 0.0, 0.0011, asphalt_patch)
    for wx_m, wy_m in ((-14111.5, -9504.0), (-14118.2, -9488.0), (-14105.0, -9509.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # White solid edge lines + 3-lane white dashed lane dividers along Fengke NB & SB (`S18_axis` foreground!)
    for k_ed in range(48):
        wy0 = -9996.0 + k_ed * 20.6
        wy1 = min(-9002.0, wy0 + 20.6)
        ym = 0.5 * (wy0 + wy1)
        if abs(ym - (-9608.0)) < 11.0 or abs(ym - (-9348.0)) < 11.0:
            continue
        nb_c = interp_fk(FK_NB_CX, ym)
        sb_c = interp_fk(FK_SB_CX, ym)
        for off in (-5.32, 5.20, 5.38):  # Double white gutter line on right curb of NB (`S18_axis` right foreground!)
            quad_w(nb_c + off - 0.065, nb_c + off + 0.065, wy0, wy1, 0.0034, paint_white)
        for off in (-5.32, 5.32):
            quad_w(sb_c + off - 0.065, sb_c + off + 0.065, wy0, wy1, 0.0034, paint_white)

    for k_d in range(108):
        wy_a = -9992.0 + k_d * 9.2
        wy_b = wy_a + 3.6
        if wy_b > -9004.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if abs(ym - (-9608.0)) < 11.0 or abs(ym - (-9348.0)) < 11.0:
            continue
        nb_c = interp_fk(FK_NB_CX, ym)
        sb_c = interp_fk(FK_SB_CX, ym)
        for off in (-1.85, 1.85):
            quad_w(nb_c + off - 0.075, nb_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
            quad_w(sb_c + off - 0.075, sb_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
        # Single white dashed divider down East bike/service lane (`S18_axis` right!)
        eb_c = nb_c + 0.5 * W_MAIN + W_DIV + 0.5 * W_SERVICE
        quad_w(eb_c - 0.065, eb_c + 0.065, wy_a, wy_b, 0.0034, paint_white)
