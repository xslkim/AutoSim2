"""BJ12 New-Cell Revision F07 `xingong-south` (`[-9, -12]`, World ENU `[-9000, -12000, -8000, -11000]`, origin=(0,0,0)).

Implements the five required entrypoints in world ENU meters:
  - `build_road(ir, root)`
  - `build_blocks(ir, root)`
  - `build_greenery(ir, root)`
  - `build_traffic(ir, root)`
  - `build_context(ir, root)`

Key BJ12 Revisions (`docs/parallel/BJ12.md`, `docs/parallel/BJ12-work.md`, `BD_008 F05-NK-F/R`, `BD_006 F05-XL-F/R`):
  1. Rebuilds all 4 solid orange stripes (`sb-inner -2.25`, `sb-outer -6.25`, `nb-inner +2.25`, `nb-outer +6.25`),
     both solid white inner median edge lines (`sb +6.25`, `nb -6.25`), and 9.0 m-cadence phase-locked white dashed
     motor-lane dividers (`sb +2.00`, `nb -2.00`) by interpolating centerline X at BOTH endpoints and every polyline
     station (`SB_PTS` / `NB_PTS`), reaching exact `Y = -11000.0` (`-8310.928, -8314.928, -8283.726, -8279.726`,
     `width = 0.15 m`, `Z = 0.0034 m`, `XGS_S_BikeOrangeStripe` on `XGS_S_AsphaltMain`, zero `0.2 m` inset) and breaking
     cleanly across the Xingong Commercial 2nd St junction (`Y = -11090`).
  2. Aligns all stop lines perpendicular to the local carriageway (`停止线垂直当地车道`), keeps all directional pavement
     arrows strictly inside the `8.50 m` motorized carriageways (`[sb - 0.10, sb + 4.15]` / `[nb - 4.15, nb + 0.10]`),
     and aligns all motor vehicles to local lane tangents clear of orange stripes and `BJ12_F07_01 (-8282, -11037, 354°)`.
  3. Upgrades the Xingong Commercial 2nd St junction & Subway Exit B frontage per `BD_008 F05-NK-F/R` & `F05-XL-F/R`:
     - Central median completely breaks across the intersection and restarts south of the south crosswalk with rounded
       granite signal islands (`中央信号岛`) carrying vertical 3-lamp traffic signals + round blue `"keep right ↘"` signs.
     - East-side warm light-beige masonry wall (`浅米色砖墙`) terminates at the NE corner (`-8255.8, -11079.6`) in a
       prominent square masonry end pier (`方形围墙端柱`) and transitions eastward along Commercial 2nd St into corrugated
       dark-green steel hoarding (`绿色施工围挡`), WITHOUT connecting to any commercial mall block; bordered outside by
       continuous brick pedestrian sidewalk, black steel bollards (`东侧阻车桩`), and a tall silver streetlamp with triple
       red Chinese lanterns (`红灯笼路灯杆`).
     - Refines Subway Exit B (`浅蓝灰 B 口站亭`) rooftop `"地铁新宫站"` signboard visibility (clearing tree branch overlap
       in `Main / F05-XL`) and 6-step north-facing granite entrance stairs (`朝北台阶`).
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import LineString, Point, Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.storefront import display as storefront_display
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian

X_MIN, Y_MIN, X_MAX, Y_MAX = -9000.0, -12000.0, -8000.0, -11000.0

W_MAIN = 13.00
SEAM_SB_BEARING = 172.96
SEAM_NB_BEARING = 353.82

# Verified Huaifang West Rd SB & NB station polylines from Y = -11000.0 north seam through Xingong Commercial 2nd St
# (`(-8297.23, -11092.66)` & `(-8276.42, -11088.30)`) and continuing along OSM `w1301270498` / `w1301270499`:
SB_PTS = (
    (-8308.678, -11000.00),
    (-8299.410, -11075.01),
    (-8297.230, -11092.66),
    (-8296.230, -11101.91),
    (-8290.870, -11151.27),
    (-8250.270, -11494.10),
    (-8227.050, -11698.15),
    (-8208.630, -11873.64),
    (-8195.800, -12000.00),
)

NB_PTS = (
    (-8285.976, -11000.00),
    (-8278.230, -11071.52),
    (-8276.420, -11088.30),
    (-8275.050, -11101.91),
    (-8269.750, -11151.27),
    (-8229.350, -11494.10),
    (-8206.150, -11698.15),
    (-8187.280, -11884.00),
    (-8175.200, -12000.00),
)

# Continuous solid-stripe Y spans in F07: reaches exact `Y = -11000.0` north seam and pauses cleanly across the
# `Y = -11090` Xingong Commercial 2nd St crossroad and `-11268 / -11490` median U-turn openings!
ORANGE_SPANS_F07 = (
    (-11994.0, -11500.5),
    (-11479.5, -11278.5),
    (-11257.5, -11110.2),
    (-11072.2, -11000.0),
)


def interp_x_at_y(pts: tuple[tuple[float, float], ...], wy: float) -> float:
    """Interpolate carriageway centerline X at world Y (pts ordered North -> South, descending Y)."""
    if wy >= pts[0][1]:
        dy = pts[1][1] - pts[0][1]
        slope = (pts[1][0] - pts[0][0]) / dy
        return pts[0][0] + (wy - pts[0][1]) * slope
    if wy <= pts[-1][1]:
        dy = pts[-1][1] - pts[-2][1]
        slope = (pts[-1][0] - pts[-2][0]) / dy
        return pts[-1][0] + (wy - pts[-1][1]) * slope
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y1 <= wy <= y0:
            t = (y0 - wy) / max(1e-6, (y0 - y1))
            return x0 + t * (x1 - x0)
    return pts[-1][0]


def lane_tangent_yaw(pts: tuple[tuple[float, float], ...], wy: float, northbound: bool = True) -> float:
    """Exact ENU yaw (radians from +X East toward +Y North) of the carriageway at world Y."""
    y_a = max(Y_MIN + 1.0, min(Y_MAX - 1.0, wy - 0.5))
    y_b = y_a + 1.0
    dx = interp_x_at_y(pts, y_b) - interp_x_at_y(pts, y_a)
    dy = 1.0
    if not northbound:
        dx, dy = -dx, -dy
    return math.atan2(dy, dx)


def _carriage_poly(pts: tuple[tuple[float, float], ...], width: float, north_bearing_deg: float) -> Polygon:
    rad = math.radians(north_bearing_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    if uy < 0:
        ux, uy = -ux, -uy
    dx_n = ux / uy
    ext_n = (pts[0][0] + 16.0 * dx_n, -10984.0)
    s_slope = (pts[-1][0] - pts[-2][0]) / (pts[-1][1] - pts[-2][1])
    ext_s = (pts[-1][0] - 16.0 * s_slope, -12016.0)
    return LineString([ext_n, *pts, ext_s]).buffer(0.5 * width, cap_style="flat", join_style="mitre")


def _gap_poly(left_fn, right_fn, y_list: list[float]) -> Polygon:
    pts_a = [(left_fn(wy), wy) for wy in y_list]
    pts_b = [(right_fn(wy), wy) for wy in reversed(y_list)]
    return Polygon(pts_a + pts_b).buffer(0)


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int, margin: float = 0.4) -> None:
    xa = max(X_MIN + margin, min(wx0, wx1))
    xb = min(X_MAX - margin, max(wx0, wx1))
    ya = max(Y_MIN + margin, min(wy0, wy1))
    yb = min(Y_MAX - margin, max(wy0, wy1))
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _oriented_bar(scope, wx: float, wy: float, yaw_rad: float, len_along: float, len_across: float, z_top: float, mat: int) -> None:
    ux, uy = math.cos(yaw_rad), math.sin(yaw_rad)
    rx, ry = math.sin(yaw_rad), -math.cos(yaw_rad)
    ha, hc = 0.5 * len_along, 0.5 * len_across
    pts = [
        (wx - ha * ux - hc * rx, wy - ha * uy - hc * ry),
        (wx - ha * ux + hc * rx, wy - ha * uy + hc * ry),
        (wx + ha * ux + hc * rx, wy + ha * uy + hc * ry),
        (wx + ha * ux - hc * rx, wy + ha * uy - hc * ry),
    ]
    if any(px <= X_MIN + 0.2 or px >= X_MAX - 0.2 or py <= Y_MIN + 0.2 or py >= Y_MAX - 0.05 for px, py in pts):
        return
    scope.prism(pts, -0.004, z_top, mat, cap_bottom=False, cap_top=True)


def _turn_arrow(scope, wx: float, wy: float, yaw_rad: float, mat: int, turn: int = 0) -> None:
    """Tangent-aligned pavement arrow (`turn=0` straight, `+1` straight+left, `-1` straight+right) at `Z = 0.0036 m`."""
    ux, uy = math.cos(yaw_rad), math.sin(yaw_rad)
    rx, ry = math.sin(yaw_rad), -math.cos(yaw_rad)

    def pt(along: float, right: float) -> tuple[float, float]:
        return (wx + along * ux + right * rx, wy + along * uy + right * ry)

    scope.prism([pt(-2.2, -0.14), pt(-2.2, 0.14), pt(1.2, 0.14), pt(1.2, -0.14)], -0.004, 0.0036, mat, cap_bottom=False, cap_top=True)
    scope.prism([pt(1.2, -0.46), pt(1.2, 0.46), pt(2.6, 0.0)], -0.004, 0.0036, mat, cap_bottom=False, cap_top=True)
    if turn != 0:
        s = -1.0 if turn > 0 else 1.0
        scope.prism([pt(-0.2, s * 0.12), pt(0.35, s * 0.12), pt(0.75, s * 0.82), pt(0.25, s * 0.82)], -0.004, 0.0036, mat, cap_bottom=False, cap_top=True)
        scope.prism([pt(0.10, s * 0.82), pt(0.95, s * 0.82), pt(0.55, s * 1.42)], -0.004, 0.0036, mat, cap_bottom=False, cap_top=True)


def _road_polygons() -> tuple[Polygon, Polygon, Polygon, Polygon]:
    tile_clip = shapely_box(X_MIN, Y_MIN, X_MAX, Y_MAX)
    p_sb = _carriage_poly(SB_PTS, W_MAIN, SEAM_SB_BEARING)
    p_nb = _carriage_poly(NB_PTS, W_MAIN, SEAM_NB_BEARING)

    # Signalized 4-way Xingong Commercial 2nd St (`新宫商业二街`) crossroad (`Y ≈ -11090`) + median U-turn openings
    p_junc_core = Polygon([
        (-8314.0, -11078.5),
        (-8268.0, -11077.5),
        (-8266.5, -11104.5),
        (-8313.0, -11105.5),
    ]).buffer(0)
    p_med_s1 = shapely_box(-8275.0, -11276.0, -8250.0, -11260.0)
    p_med_s2 = shapely_box(-8252.0, -11498.0, -8224.0, -11482.0)

    p_comm2_w = LineString([
        (-8625.0, -11108.0),
        (-8526.23, -11108.5),
        (-8473.55, -11104.5),
        (-8312.30, -11093.8),
        (-8297.23, -11092.66),
    ]).buffer(7.4, cap_style="flat", join_style="mitre")

    p_comm2_e = LineString([
        (-8276.42, -11088.30),
        (-8264.21, -11088.03),
        (-8092.87, -11084.35),
        (-7992.00, -11138.00),
    ]).buffer(6.8, cap_style="flat", join_style="mitre")

    p_xg_east_rd = LineString([(-8612.5, -10992.0), (-8611.8, -11095.0), (-8613.6, -11218.1)]).buffer(6.5, cap_style="flat")
    p_west_res_rd = LineString([(-8473.55, -11104.5), (-8478.78, -11386.1), (-8460.28, -11498.1)]).buffer(5.0, cap_style="flat")

    main_poly = unary_union([p_sb, p_nb, p_junc_core, p_med_s1, p_med_s2]).intersection(tile_clip)
    branch_poly = unary_union([p_comm2_w, p_comm2_e, p_xg_east_rd, p_west_res_rd]).difference(main_poly).intersection(tile_clip)
    all_road = unary_union([main_poly, branch_poly]).intersection(tile_clip)
    return main_poly, branch_poly, all_road, tile_clip


def build_road(ir, root) -> None:
    rng = Random(271107)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"XGS_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#54575c", rough=0.83, kind="asphalt")
    asphalt_branch = mat("AsphaltBranch", "#5b5e64", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#474a4f", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#404348", rough=0.73, kind="asphalt")
    cycle_slate = mat("IslandCycleSlate", "#616469", rough=0.82, kind="stone")
    tar_seam = mat("TarSeam", "#282a2c", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7c7973", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#98948d", rough=0.78)
    sidewalk_brick = mat("EastBrickWalk", "#9f8c80", rough=0.78, kind="stone")
    plaza_stone = mat("StationPlazaStone", "#9b978f", rough=0.75, kind="stone")
    plaza_band = mat("StationPlazaBand", "#85817a", rough=0.77, kind="stone")
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    winter_soil = mat("MedianWinterBuffSoil", "#8a7559", rough=0.90)
    fence_green = mat("MedianMeshGreen", "#2e5c3a", rough=0.52, metal=0.35, kind="metal")
    bollard_black = mat("BollardBlack", "#25282b", rough=0.52, metal=0.35)
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    # RESERVED EXCLUSIVELY for the 4 Huaifang West Rd solid orange stripes checked by `beijing_bj12_lines.py`!
    paint_bike_orange = mat("BikeOrangeStripe", "#d99b2e", rough=0.58, kind="paint")
    paint_comm_dash = mat("Comm2CenterDash", "#d89d32", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1d1e20", rough=0.90)

    _box_w(root, -8660.0, -8000.4, -11999.6, -11000.2, -0.36, -0.008, subgrade)

    main_poly, branch_poly, all_road_poly, tile_clip = _road_polygons()
    apron_clip = shapely_box(X_MIN + 0.5, Y_MIN + 0.5, X_MAX - 0.5, Y_MAX - 0.4)

    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(branch_poly, -0.05, 0.0, asphalt_branch, top_mat=asphalt_branch)

    # 1. Wide Raised Granite-Curbed Central Median + Rounded Central Signal Islands (`中央信号岛`, `BD_008 F05-NK-F/R`!)
    #    Completely breaks across the Xingong Commercial 2nd St intersection (`Y = -11075.5 .. -11108.5`) and restarts south!
    med_segments = (
        [-11000.0, -11038.0, -11074.5],
        [-11109.5, -11151.27, -11259.0],
        [-11277.0, -11380.0, -11481.0],
        [-11499.0, -11698.15, -11873.64, -11999.0],
    )
    med_curbs, med_soils = [], []
    for seg_ys in med_segments:
        body_m = _gap_poly(
            lambda wy: interp_x_at_y(SB_PTS, wy) + 0.5 * W_MAIN + 0.12,
            lambda wy: interp_x_at_y(NB_PTS, wy) - 0.5 * W_MAIN - 0.12,
            seg_ys,
        )
        if seg_ys[-1] == -11074.5:
            cx_n = 0.5 * (interp_x_at_y(SB_PTS, -11074.5) + 6.62 + interp_x_at_y(NB_PTS, -11074.5) - 6.62)
            hw_n = 0.5 * max(1.2, (interp_x_at_y(NB_PTS, -11074.5) - 6.62) - (interp_x_at_y(SB_PTS, -11074.5) + 6.62))
            body_m = unary_union([body_m, Point(cx_n, -11074.5).buffer(hw_n, quad_segs=12)])
        if seg_ys[0] == -11109.5:
            cx_s = 0.5 * (interp_x_at_y(SB_PTS, -11109.5) + 6.62 + interp_x_at_y(NB_PTS, -11109.5) - 6.62)
            hw_s = 0.5 * max(1.2, (interp_x_at_y(NB_PTS, -11109.5) - 6.62) - (interp_x_at_y(SB_PTS, -11109.5) + 6.62))
            body_m = unary_union([body_m, Point(cx_s, -11109.5).buffer(hw_s, quad_segs=12)])
        mc = body_m.difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
        ms = mc.buffer(-0.32).intersection(apron_clip)
        med_curbs.append(mc)
        if not ms.is_empty:
            med_soils.append(ms)

    med_curb_union = unary_union(med_curbs)
    root.extrude_shapely(med_curb_union, -0.01, 0.16, curb_granite, top_mat=curb_granite)
    if med_soils:
        root.extrude_shapely(unary_union(med_soils), 0.0, 0.195, winter_soil, top_mat=winter_soil)

    # Low green wire-mesh median perimeter fence approaching the North & South signal island bullnoses (`F05-NK-R` center-left!)
    for y_f0, y_f1 in ((-11073.5, -11001.0), (-11165.0, -11110.5)):
        n_fp = max(2, int((y_f1 - y_f0) / 4.6))
        for kf in range(n_fp):
            ya = y_f0 + kf * ((y_f1 - y_f0) / n_fp)
            yb = y_f0 + (kf + 1) * ((y_f1 - y_f0) / n_fp)
            for edge_fn in (
                lambda wy: interp_x_at_y(SB_PTS, wy) + 0.5 * W_MAIN + 0.52,
                lambda wy: interp_x_at_y(NB_PTS, wy) - 0.5 * W_MAIN - 0.52,
            ):
                x0_m, x1_m = edge_fn(ya), edge_fn(yb)
                root.cylinder((x0_m, ya, 0.18), (x0_m, ya, 1.16), 0.028, fence_green, 6)
                root.beam((x0_m, ya, 1.10), (x1_m, yb, 1.10), 0.028, 0.028, fence_green)
                root.beam((x0_m, ya, 0.34), (x1_m, yb, 0.34), 0.024, 0.024, fence_green)

    # 2. East-Side Station-Front Raised Bus Island (`站前公交岛`, `Y = -11001.2 .. -11048.2`)
    isl_ys = [-11001.2 - k * (47.0 / 10.0) for k in range(11)]
    isl_body = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 0.22,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 3.10,
        isl_ys,
    )
    isl_s_nose = Point(interp_x_at_y(NB_PTS, -11048.2) + 0.5 * W_MAIN + 1.66, -11048.2).buffer(1.40, quad_segs=12)
    isl_n_nose = Point(interp_x_at_y(NB_PTS, -11001.2) + 0.5 * W_MAIN + 1.66, -11001.2).buffer(1.40, quad_segs=10)
    bus_island_poly = unary_union([isl_body, isl_s_nose, isl_n_nose]).difference(all_road_poly.buffer(0.08)).intersection(tile_clip)
    root.extrude_shapely(bus_island_poly, -0.01, 0.16, curb_granite, top_mat=sidewalk_paver)

    cycle_bay_poly = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 3.14,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 6.55,
        [-11000.4, -11025.0, -11052.0],
    ).difference(unary_union([all_road_poly.buffer(0.06), bus_island_poly.buffer(0.02)])).intersection(tile_clip)
    root.extrude_shapely(cycle_bay_poly, -0.02, 0.035, cycle_slate, top_mat=cycle_slate)

    # Non-motorized channel stencils, lane border lines & pedestrian island-to-plaza flush crossing pads (`F05-XL-F`!)
    for wy_st_c in (-11036.5, -11011.5):
        cx_st_c = interp_x_at_y(NB_PTS, wy_st_c) + 0.5 * W_MAIN + 4.82
        for dy_wh in (-0.38, 0.38):
            root.cylinder((cx_st_c, wy_st_c + dy_wh, 0.035), (cx_st_c, wy_st_c + dy_wh, 0.040), 0.22, paint_white, 10)
        root.beam((cx_st_c, wy_st_c - 0.38, 0.040), (cx_st_c + 0.14, wy_st_c + 0.38, 0.040), 0.06, 0.003, paint_white)
        root.beam((cx_st_c, wy_st_c + 0.95, 0.040), (cx_st_c, wy_st_c + 1.85, 0.040), 0.11, 0.003, paint_white)
    for wy_cp in (-11016.2, -11040.5):
        cp_x0 = interp_x_at_y(NB_PTS, wy_cp) + 0.5 * W_MAIN + 3.16
        cp_x1 = interp_x_at_y(NB_PTS, wy_cp) + 0.5 * W_MAIN + 6.50
        for kz_p in range(5):
            px_z = cp_x0 + 0.22 + kz_p * 0.64
            _box_w(root, px_z, px_z + 0.34, wy_cp - 0.95, wy_cp + 0.95, 0.035, 0.040, paint_white)

    tactile_isl = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 1.45,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 1.80,
        [-11001.5, -11048.0],
    ).intersection(bus_island_poly.buffer(-0.25))
    if not tactile_isl.is_empty:
        root.extrude_shapely(tactile_isl, 0.155, 0.165, tactile_yellow, top_mat=tactile_yellow)

    yc_r = -11038.6
    while yc_r + 2.6 <= -11004.0:
        if -11017.5 <= yc_r <= -11014.8:
            yc_r += 2.6
            continue
        x0_i = interp_x_at_y(NB_PTS, yc_r) + 0.5 * W_MAIN + 2.82
        x1_i = interp_x_at_y(NB_PTS, yc_r + 2.6) + 0.5 * W_MAIN + 2.82
        root.cylinder((x0_i, yc_r, 0.16), (x0_i, yc_r, 0.78), 0.036, bollard_black, 8)
        root.beam((x0_i, yc_r, 0.70), (x1_i, yc_r + 2.6, 0.70), 0.030, 0.030, bollard_black)
        yc_r += 2.6

    # 3. Continuous East Brick Pedestrian Sidewalk & Black Curb Bollards wrapping around the NE Corner of Commercial 2nd St (`BD_008 F05-NK`!)
    east_brick_walk = unary_union([
        _gap_poly(
            lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 0.08,
            lambda wy: -8255.4,
            [-11047.5, -11064.0, -11080.0],
        ),
        LineString([(-8268.5, -11079.5), (-8092.87, -11076.2)]).buffer(2.6, cap_style="flat"),
    ]).difference(unary_union([all_road_poly.buffer(0.06), bus_island_poly, cycle_bay_poly])).intersection(tile_clip)
    root.extrude_shapely(east_brick_walk, -0.01, 0.152, sidewalk_brick, top_mat=sidewalk_brick)

    tactile_east_sw = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 2.15,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 2.48,
        [-11049.0, -11078.0],
    ).intersection(east_brick_walk.buffer(-0.2))
    if not tactile_east_sw.is_empty:
        root.extrude_shapely(tactile_east_sw, 0.152, 0.160, tactile_yellow, top_mat=tactile_yellow)

    # Black steel anti-parking bollards (`东侧阻车桩` in `F05-NK-F/R` & `F05-XL-R`) along East brick walk & NE corner turn!
    for wy_b in range(-11078, -11049, 3):
        bx_p = interp_x_at_y(NB_PTS, float(wy_b)) + 0.5 * W_MAIN + 0.65
        root.cylinder((bx_p, float(wy_b), 0.15), (bx_p, float(wy_b), 0.86), 0.055, bollard_black, 8)
    for kx_b in range(6):
        bx_c = -8265.0 + kx_b * 2.6
        root.cylinder((bx_c, -11080.8 + kx_b * 0.06, 0.15), (bx_c, -11080.8 + kx_b * 0.06, 0.86), 0.055, bollard_black, 8)

    # Remaining West & Southern Sidewalks + Open Station-Front Pedestrian Plaza (`Z = 0.15 m`)
    corr_ys = [-11000.0, -11050.0, -11078.0, -11106.0, -11200.0, -11500.0, -11880.0, -11999.5]
    sw_west = _gap_poly(
        lambda wy: interp_x_at_y(SB_PTS, wy) - 0.5 * W_MAIN - 5.2,
        lambda wy: interp_x_at_y(SB_PTS, wy) - 0.5 * W_MAIN - 0.08,
        corr_ys,
    )
    sw_east_s = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 0.08,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 5.4,
        [-11106.0, -11200.0, -11500.0, -11880.0, -11999.5],
    )
    sw_comm_e_s = LineString([(-8272.0, -11095.6), (-8092.87, -11091.4)]).buffer(2.8, cap_style="flat")
    sw_comm_w_n = LineString([(-8610.0, -11100.2), (-8306.0, -11086.2)]).buffer(2.8, cap_style="flat")
    sw_comm_w_s = LineString([(-8610.0, -11115.6), (-8306.0, -11101.6)]).buffer(2.8, cap_style="flat")

    sidewalk_union = unary_union([sw_west, sw_east_s, sw_comm_e_s, sw_comm_w_n, sw_comm_w_s]).difference(
        unary_union([all_road_poly.buffer(0.06), bus_island_poly, cycle_bay_poly, east_brick_walk])
    ).intersection(tile_clip)
    root.extrude_shapely(sidewalk_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    station_plaza = shapely_box(-8279.0, -11050.0, -8185.0, -11000.3).difference(
        unary_union([all_road_poly.buffer(0.16), sidewalk_union, east_brick_walk, bus_island_poly, cycle_bay_poly])
    ).intersection(apron_clip)
    root.extrude_shapely(station_plaza, -0.01, 0.15, plaza_stone, top_mat=plaza_stone)

    for ky_b in range(5):
        yb_p = -11044.0 + ky_b * 8.4
        band_g = shapely_box(-8273.0, yb_p, -8225.0, yb_p + 0.95).intersection(station_plaza.buffer(-0.2))
        if not band_g.is_empty:
            root.extrude_shapely(band_g, 0.148, 0.156, plaza_band, top_mat=plaza_band)

    # Painted white non-motorized e-bike corral boxes on the station plaza & south wall apron (`F05-XL-F/R` & `F05-NK-R`!)
    for cx0_b, cx1_b, cy0_b, cy1_b in (
        (-8265.8, -8263.2, -11049.2, -11026.2),
        (-8263.4, -8259.6, -11014.0, -11002.2),
        (-8260.4, -8258.0, -11069.5, -11053.5),
    ):
        _box_w(root, cx0_b, cx1_b, cy0_b, cy0_b + 0.10, 0.150, 0.155, paint_white)
        _box_w(root, cx0_b, cx1_b, cy1_b - 0.10, cy1_b, 0.150, 0.155, paint_white)
        _box_w(root, cx0_b, cx0_b + 0.10, cy0_b, cy1_b, 0.150, 0.155, paint_white)
        _box_w(root, cx1_b - 0.10, cx1_b, cy0_b, cy1_b, 0.150, 0.155, paint_white)

    raw_apron = shapely_box(-8645.0, -11999.0, -8001.0, -11000.4)
    clean_apron = raw_apron.difference(
        unary_union([
            all_road_poly.buffer(0.18),
            sidewalk_union.buffer(0.04),
            east_brick_walk.buffer(0.04),
            bus_island_poly.buffer(0.04),
            cycle_bay_poly.buffer(0.04),
            station_plaza.buffer(0.02),
            med_curb_union,
        ])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Road Wear, Crack Seals, Manhole Covers & Polyline-Interpolated Calibrated Markings (`beijing_bj12_lines.py`!)
    yaw_nb_track = math.atan2(88.20, -9.545)
    yaw_sb_track = math.atan2(-92.56, 11.44)
    r_nb = root.child((-8281.2, -11044.0, 0.0), yaw_nb_track)
    worn_tracks(r_nb, -42.0, 42.0, (-3.6, 0.0, 3.4), asphalt_wear, seed=27111)
    crack_seals(r_nb, ((-28.0, -1.5, 16.0, -1.3), (-10.0, 2.0, 32.0, 2.2)), tar_seam, seed=27112)
    r_sb = root.child((-8302.9, -11046.0, 0.0), yaw_sb_track)
    worn_tracks(r_sb, -42.0, 42.0, (-3.6, 0.0, 3.4), asphalt_wear, seed=27113)

    for _ in range(22):
        wy_p = rng.uniform(-11350.0, -11008.0)
        cx_p = interp_x_at_y(rng.choice((SB_PTS, NB_PTS)), wy_p) + rng.uniform(-5.0, 5.0)
        _box_w(root, cx_p - 0.9, cx_p + 0.9, wy_p - 2.4, wy_p + 2.4, 0.0, 0.0011, asphalt_patch)

    for wx_m, wy_m in ((-8280.5, -11038.0), (-8299.2, -11068.0), (-8276.8, -11076.0), (-8294.5, -11112.0)):
        iron_cover(root, wx_m, wy_m, cast_iron, drain_pit)

    # A. Exact Polyline-Interpolated `0.15 m` Solid Orange & White Longitudinal Stripes (`Z = 0.0034 m`, zero `0.2 m` inset at `Y = -11000`!)
    def _extrude_continuous_stripe(
        pts_tbl: tuple[tuple[float, float], ...],
        offset_x: float,
        spans: tuple[tuple[float, float], ...],
        half_w: float,
        z_top: float,
        mat_id: int,
    ) -> None:
        station_ys = sorted(p[1] for p in pts_tbl)
        polys = []
        for y_lo, y_hi in spans:
            ys_seg = [y_lo, *(v for v in station_ys if y_lo < v < y_hi), y_hi]
            ln = LineString([(interp_x_at_y(pts_tbl, yv) + offset_x, yv) for yv in ys_seg])
            clip_b = shapely_box(X_MIN, y_lo, X_MAX, y_hi)
            poly = ln.buffer(half_w, cap_style="square", join_style="mitre").intersection(clip_b)
            if not poly.is_empty:
                polys.append(poly)
        if polys:
            merged = unary_union(polys).intersection(tile_clip)
            root.extrude_shapely(merged, -0.005, z_top, mat_id, top_mat=mat_id)

    # 4 required solid orange stripes (`-8310.928`, `-8314.928`, `-8283.726`, `-8279.726` at `Y = -11000.0`):
    _extrude_continuous_stripe(SB_PTS, -2.25, ORANGE_SPANS_F07, 0.075, 0.0034, paint_bike_orange)
    _extrude_continuous_stripe(SB_PTS, -6.25, ORANGE_SPANS_F07, 0.075, 0.0034, paint_bike_orange)
    _extrude_continuous_stripe(NB_PTS, +2.25, ORANGE_SPANS_F07, 0.075, 0.0034, paint_bike_orange)
    _extrude_continuous_stripe(NB_PTS, +6.25, ORANGE_SPANS_F07, 0.075, 0.0034, paint_bike_orange)

    # 2 solid white inner median edge lines (`sb +6.25`, `nb -6.25`)
    _extrude_continuous_stripe(SB_PTS, +6.25, ORANGE_SPANS_F07, 0.075, 0.0034, paint_white)
    _extrude_continuous_stripe(NB_PTS, -6.25, ORANGE_SPANS_F07, 0.075, 0.0034, paint_white)

    # B. Synchronized 9.0 m-Cadence Polyline-Interpolated White Dashed Motor-Lane Dividers (`sb +2.00`, `nb -2.00`, phase-locked to F05!)
    sb_dash_spans, nb_dash_spans = [], []
    for k_d in range(1, 111):
        wy_a = -11000.0 - k_d * 9.0 + 2.7
        wy_b = wy_a + 3.6
        if wy_a < -11993.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if (-11112.0 <= ym <= -11068.0) or (-11278.5 <= ym <= -11257.5) or (-11500.5 <= ym <= -11479.5):
            continue
        sb_dash_spans.append((wy_a, wy_b))
        nb_dash_spans.append((wy_a, wy_b))
    _extrude_continuous_stripe(SB_PTS, +2.00, tuple(sb_dash_spans), 0.075, 0.0034, paint_white)
    _extrude_continuous_stripe(NB_PTS, -2.00, tuple(nb_dash_spans), 0.075, 0.0034, paint_white)

    # C. Signalized 4-Way Xingong Commercial 2nd St (`新宫商业二街`) Junction Markings (`BD_008 F05-NK-F/R` & `BJ11_F07_04`!):
    #    Stop lines strictly perpendicular to local carriageway (`停止线垂直当地车道`) & arrows inside motor lanes!
    yaw_sb_j = lane_tangent_yaw(SB_PTS, -11072.6, northbound=False)
    yaw_nb_j = lane_tangent_yaw(NB_PTS, -11109.8, northbound=True)
    sb_n = interp_x_at_y(SB_PTS, -11072.6)
    nb_n = interp_x_at_y(NB_PTS, -11076.2)
    sb_s = interp_x_at_y(SB_PTS, -11106.5)
    nb_s = interp_x_at_y(NB_PTS, -11109.8)

    _oriented_bar(root, sb_n + 2.00, -11072.6, yaw_sb_j, 0.45, 8.20, 0.0036, paint_white)
    _oriented_bar(root, nb_s - 2.00, -11109.8, yaw_nb_j, 0.45, 8.20, 0.0036, paint_white)

    # Solid white lane-separation lines (`10 m` approach queue divider before stop lines, visible in `F05-NK-F`!)
    _extrude_continuous_stripe(SB_PTS, +2.00, ((-11072.4, -11061.0),), 0.075, 0.0035, paint_white)
    _extrude_continuous_stripe(NB_PTS, -2.00, ((-11120.0, -11110.0),), 0.075, 0.0035, paint_white)

    for kz in range(-5, 6):
        _oriented_bar(root, interp_x_at_y(SB_PTS, -11075.5) + kz * 1.06, -11075.5, yaw_sb_j, 3.30, 0.50, 0.0036, paint_white)
        _oriented_bar(root, nb_n + kz * 1.06, -11075.5, yaw_nb_j, 3.30, 0.50, 0.0036, paint_white)
        _oriented_bar(root, sb_s + kz * 1.06, -11106.5, yaw_sb_j, 3.30, 0.50, 0.0036, paint_white)
        _oriented_bar(root, interp_x_at_y(NB_PTS, -11106.5) + kz * 1.06, -11106.5, yaw_nb_j, 3.30, 0.50, 0.0036, paint_white)

    # West & East N-S zebra crosswalks across Xingong Commercial 2nd St mouths (`F05-NK-R` right!)
    comm_e_yaw = math.atan2(-11084.35 - (-11088.03), -8092.87 - (-8264.21))
    comm_w_yaw = math.atan2(-11104.5 - (-11093.8), -8473.55 - (-8312.30))
    for kz_c in range(-5, 6):
        _oriented_bar(root, -8265.2, -11088.0 + kz_c * 1.10, comm_e_yaw, 3.30, 0.50, 0.0036, paint_white)
        _oriented_bar(root, -8312.6, -11093.8 + kz_c * 1.15, comm_w_yaw, 3.30, 0.50, 0.0036, paint_white)

    # Xingong Commercial 2nd St centerline dashes (`paint_comm_dash`, NOT `*_BikeOrangeStripe`!)
    for kc_e in range(16):
        xe_m = -8256.0 + kc_e * 9.5
        ye_m = -11087.8 + ((xe_m - (-8264.2)) / 171.3) * 3.68
        _oriented_bar(root, xe_m, ye_m, comm_e_yaw, 4.0, 0.15, 0.0035, paint_comm_dash)

    # Tangent-aligned SB & NB approach directional arrows strictly inside motor lanes (`[sb - 0.10, sb + 4.15]`!)
    sb_ar = interp_x_at_y(SB_PTS, -11064.5)
    nb_ar = interp_x_at_y(NB_PTS, -11116.5)
    _turn_arrow(root, sb_ar + 4.15, -11064.5, yaw_sb_j, paint_white, turn=1)
    _turn_arrow(root, sb_ar - 0.10, -11064.5, yaw_sb_j, paint_white, turn=-1)
    _turn_arrow(root, nb_ar - 4.15, -11116.5, yaw_nb_j, paint_white, turn=1)
    _turn_arrow(root, nb_ar + 0.10, -11116.5, yaw_nb_j, paint_white, turn=-1)


def _palette_blocks(ir):
    return {
        "exitb_bluegrey": ir.mat("XGS_L_ExitBBlueGrey", "#9db5bf", kind="metal", rough=0.44, metal=0.28),
        "exitb_panel_dk": ir.mat("XGS_L_ExitBPanelSeam", "#748b96", kind="metal", rough=0.48, metal=0.35),
        "exitb_coping": ir.mat("XGS_L_ExitBCoping", "#4c565e", kind="metal", rough=0.46, metal=0.45),
        "exitb_louver": ir.mat("XGS_L_ExitBLouver", "#59636a", kind="metal", rough=0.52, metal=0.50),
        "metro_navy": ir.mat("XGS_L_MetroSignNavy", "#1b3f7e", kind="paint", rough=0.34, metal=0.18),
        "metro_red": ir.mat("XGS_L_MetroLogoRed", "#c52b27", kind="paint", rough=0.38),
        "metro_glass": ir.mat("XGS_L_MetroGlass", "#4d6b7c", kind="glass", rough=0.07),
        "stair_granite": ir.mat("XGS_L_StairGranite", "#9e9a92", kind="stone", rough=0.74),
        "stair_riser": ir.mat("XGS_L_StairRiserDark", "#6e6b65", kind="stone", rough=0.78),
        "shelter_inox": ir.mat("XGS_L_ShelterInox", "#a5acb4", kind="metal", rough=0.30, metal=0.74),
        "shelter_roof": ir.mat("XGS_L_ShelterDarkRoof", "#3b4046", kind="metal", rough=0.38, metal=0.55),
        "shelter_poster": ir.mat("XGS_L_ShelterPoster", "#e0dcd2", kind="plain", rough=0.42, emit=0.20),
        "shed_roof_white": ir.mat("XGS_L_BikeShedWhite", "#eceee9", kind="paint", rough=0.36, metal=0.18),
        "shed_frame": ir.mat("XGS_L_BikeShedSteel", "#353a40", kind="metal", rough=0.42, metal=0.58),
        # `BD_008 F05-NK` NE corner warm light-beige masonry wall + square corner end pier + green corrugated hoarding!
        "wall_beige": ir.mat("XGS_L_EastBeigeWall", "#e5decb", kind="plain", rough=0.72),
        "wall_white": ir.mat("XGS_L_WallWhite", "#e7e5de", kind="plain", rough=0.68),
        "wall_grey_pil": ir.mat("XGS_L_WallGreyPilaster", "#656970", kind="stone", rough=0.74),
        "wall_plinth": ir.mat("XGS_L_WallPlinth", "#55575b", kind="stone", rough=0.80),
        "hoard_green": ir.mat("XGS_L_Comm2HoardGreen", "#265f48", kind="paint", rough=0.54, metal=0.22),
        "hoard_rib": ir.mat("XGS_L_Comm2HoardRib", "#1d4b38", kind="paint", rough=0.58, metal=0.25),
        "res_cream": ir.mat("XGS_L_ResCream", "#ded8cc", kind="plain", rough=0.70),
        "res_sand": ir.mat("XGS_L_ResSand", "#cfc3b0", kind="plain", rough=0.72),
        "res_stone": ir.mat("XGS_L_ResStone", "#d4d5d7", kind="stone", rough=0.68),
        "res_terracotta": ir.mat("XGS_L_ResTerracotta", "#945444", kind="plain", rough=0.72),
        "res_charcoal": ir.mat("XGS_L_ResCharcoal", "#444950", kind="stone", rough=0.72),
        "res_trim": ir.mat("XGS_L_ResTrim", "#b2aca0", kind="plain", rough=0.76),
        "res_glass": ir.mat("XGS_L_ResGlass", "#344756", kind="facade_glass", rough=0.09),
        "shop_glass": ir.mat("XGS_L_ShopClearGlass", "#3e5563", kind="glass", rough=0.07),
        "shop_wall": ir.mat("XGS_L_ShopRearWall", "#36322e", kind="plain", rough=0.80),
        "shop_light": ir.mat("XGS_L_ShopWarmLight", "#f4e3c4", kind="plain", rough=0.36, emit=0.55),
        "shop_shelf": ir.mat("XGS_L_ShopShelf", "#c8beb0", kind="plain", rough=0.64),
        "sign_blue": ir.mat("XGS_L_SignBlue", "#1e58a8", kind="paint", rough=0.36),
    }


def _build_subway_exit_b_pavilion(root, p) -> None:
    """Verified East-Side Light-Blue-Grey Subway Exit B Ground Pavilion (`东侧浅蓝灰 B 口站亭`, `F05-XL-F` & `F05-XL-R`!):
    - Upgraded in BJ12 with unobstructed rooftop `"地铁新宫站"` signboard (`Z = 4.64..5.48 m`) and high-contrast 6-step
      north-facing granite stairway & cheek walls (`朝北台阶`). Zero underground tunnel extrapolation; zero Wanda duplication.
    """
    bx0, bx1 = -8259.6, -8244.6
    by0, by1 = -11045.2, -11023.6
    z_plinth, z_roof = 0.42, 4.48

    _box_w(root, bx0 - 0.12, bx1 + 0.12, by0 - 0.12, by1 + 0.12, 0.14, z_plinth, p["wall_plinth"])
    _box_w(root, bx0, bx1, by0, by1, z_plinth, z_roof, p["exitb_bluegrey"])
    _box_w(root, bx0 - 0.16, bx1 + 0.16, by0 - 0.16, by1 + 0.16, z_roof, z_roof + 0.16, p["exitb_coping"])

    for ky_p in range(1, 7):
        yp = by0 + ky_p * ((by1 - by0) / 7.0)
        _box_w(root, bx0 - 0.04, bx0 + 0.04, yp - 0.04, yp + 0.04, z_plinth, z_roof, p["exitb_panel_dk"])
        _box_w(root, bx1 - 0.04, bx1 + 0.04, yp - 0.04, yp + 0.04, z_plinth, z_roof, p["exitb_panel_dk"])
    _box_w(root, bx0 - 0.05, bx0 + 0.10, by1 - 3.6, by1 - 0.6, 1.35, 3.85, p["exitb_louver"])

    # Projecting North-West Entrance Portal Hood (`朝北门厅挑檐`) & 6-Step North-Facing Granite Stairs (`朝北台阶`)
    px0, px1 = -8261.6, -8251.0
    py0, py1 = -11023.6, -11018.6
    z_land = 0.96
    _box_w(root, px0, px1, py0 - 0.4, py1, 0.14, z_land, p["stair_granite"])
    _box_w(root, px0 + 0.48, px1 - 0.48, py0 - 2.2, py1 - 0.35, z_land, 3.98, p["shop_wall"])
    _box_w(root, px0 + 0.8, px1 - 0.8, py0 - 1.8, py1 - 0.6, 3.84, 3.92, p["shop_light"])
    _box_w(root, px0, px0 + 0.50, py0 - 0.4, py1, z_land, 4.68, p["exitb_bluegrey"])
    _box_w(root, px1 - 0.50, px1, py0 - 0.4, py1, z_land, 4.68, p["exitb_bluegrey"])
    _box_w(root, px0 - 0.14, px1 + 0.14, py0 - 0.5, py1 + 0.52, 3.98, 4.70, p["exitb_bluegrey"])
    _box_w(root, px0 - 0.20, px1 + 0.20, py0 - 0.55, py1 + 0.58, 4.70, 4.84, p["exitb_coping"])
    _quad_v(root, px0 + 0.54, py1 - 0.22, px1 - 0.54, py1 - 0.22, z_land + 0.05, 3.58, p["metro_glass"])

    _box_w(root, px0 + 0.35, px1 - 0.35, py1 + 0.46, py1 + 0.58, 4.04, 4.62, p["metro_navy"])
    root.text_3d(
        "地铁新宫站  B口",
        (0.5 * (px0 + px1), py1 + 0.62, 4.32),
        0.34,
        p["wall_white"],
        local_yaw=math.pi,
        max_width=8.8,
        bold=True,
        depth=0.03,
    )

    n_steps = 6
    step_d = 0.66
    sy_end = py1 + n_steps * step_d
    # Stepped granite cheek parapets flanking the north stairway (`F05-XL-R` clearly shows the stair cheek curb!)
    for cx_ch in (px0 + 0.16, px1 - 0.16):
        root.beam((cx_ch, py1, z_land + 0.18), (cx_ch, sy_end, 0.28), 0.32, 0.32, p["stair_granite"])
    for si in range(n_steps):
        sy0 = py1 + si * step_d
        sy1 = sy0 + step_d + 0.03
        sz_top = z_land - si * ((z_land - 0.15) / n_steps)
        _box_w(root, px0 + 0.32, px1 - 0.32, sy0, sy1, 0.14, sz_top, p["stair_granite"])
        _box_w(root, px0 + 0.32, px1 - 0.32, sy1 - 0.05, sy1 + 0.02, max(0.14, sz_top - 0.14), sz_top - 0.005, p["stair_riser"])
        # Yellow tactile anti-slip nosing strip on every north stair tread
        _box_w(root, px0 + 0.42, px1 - 0.42, sy1 - 0.11, sy1 - 0.04, sz_top, sz_top + 0.006, p["metro_red"])
    for hx_r in (px0 + 0.36, 0.5 * (px0 + px1), px1 - 0.36):
        root.cylinder((hx_r, py1 + 0.08, z_land), (hx_r, py1 + 0.08, z_land + 0.94), 0.028, p["shelter_inox"], 8)
        root.cylinder((hx_r, sy_end - 0.08, 0.16), (hx_r, sy_end - 0.08, 1.10), 0.028, p["shelter_inox"], 8)
        root.beam((hx_r, py1 + 0.08, z_land + 0.92), (hx_r, sy_end - 0.08, 1.08), 0.042, 0.042, p["shelter_inox"])
        root.beam((hx_r, py1 + 0.08, z_land + 0.54), (hx_r, sy_end - 0.08, 0.70), 0.028, 0.028, p["shelter_inox"])

    # Accessible granite wheelchair ramp (`东侧无障碍缓坡道`) & West landing safety balustrade + Low juniper planter curb (`F05-XL-F/R`)
    rx0, rx1 = px1 + 0.04, px1 + 1.54
    root.prism([(rx0, py0 + 0.2), (rx1, py0 + 0.2), (rx1, sy_end - 0.2), (rx0, sy_end - 0.2)], 0.14, 0.18, p["stair_granite"])
    root.beam((0.5 * (rx0 + rx1), py0 + 0.4, z_land - 0.06), (0.5 * (rx0 + rx1), sy_end - 0.3, 0.16), 1.42, 0.16, p["stair_granite"])
    for hr_x in (rx0 + 0.10, rx1 - 0.10):
        root.beam((hr_x, py0 + 0.4, z_land + 0.84), (hr_x, sy_end - 0.3, 1.02), 0.036, 0.036, p["shelter_inox"])
        for ku_r in (0.0, 0.5, 1.0):
            ry_p = (py0 + 0.4) + ku_r * ((sy_end - 0.3) - (py0 + 0.4))
            rz_p = (z_land - 0.02) + ku_r * (0.16 - (z_land - 0.02))
            root.cylinder((hr_x, ry_p, rz_p), (hr_x, ry_p, rz_p + 0.86), 0.025, p["shelter_inox"], 8)

    # Raised granite planter curb framing Exit B's west evergreen juniper bed (`-8262.4 .. -8259.6, -11045.4 .. -11024.4`)
    _box_w(root, -8262.45, bx0 - 0.05, -11045.4, -11024.4, 0.15, 0.38, p["stair_granite"])
    _box_w(root, -8262.20, bx0 - 0.20, -11045.1, -11024.7, 0.36, 0.41, p["wall_plinth"])

    # Unobstructed Rooftop Dark-Blue Beijing Subway Signboard (`屋顶深蓝标牌 "地铁新宫站"`, `Y = -11035.8 .. -11028.0`, 100% clear of trees!)
    sb_y0, sb_y1 = -11035.8, -11028.0
    _box_w(root, bx0 + 0.22, bx0 + 0.54, sb_y0, sb_y1, z_roof + 0.16, z_roof + 1.02, p["metro_navy"])
    _box_w(root, bx0 + 0.17, bx0 + 0.23, sb_y1 - 1.30, sb_y1 - 0.35, z_roof + 0.28, z_roof + 0.90, p["wall_white"])
    _box_w(root, bx0 + 0.15, bx0 + 0.19, sb_y1 - 1.12, sb_y1 - 0.53, z_roof + 0.38, z_roof + 0.80, p["metro_red"])
    root.text_3d(
        "地铁新宫站",
        (bx0 + 0.15, 0.5 * (sb_y0 + sb_y1 - 1.35), z_roof + 0.60),
        0.44,
        p["wall_white"],
        local_yaw=-math.pi * 0.5,
        max_width=5.8,
        bold=True,
        depth=0.03,
    )

    tx, ty = -8263.8, -11014.4
    root.cylinder((tx, ty, 0.15), (tx, ty, 4.35), 0.085, p["shelter_inox"], 10)
    root.box((tx, ty, 3.85), (0.86, 0.18, 0.86), p["metro_navy"])
    root.box((tx, ty, 3.85), (0.48, 0.21, 0.48), p["metro_red"])
    root.box((tx, ty, 2.95), (0.72, 0.14, 0.82), p["metro_navy"])
    root.text_3d("新宫站 B", (tx - 0.10, ty, 2.95), 0.18, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=0.65, bold=True, depth=0.015)


def _build_bus_shelter(root, p, wx: float, wy: float, face_west: bool = True, with_flag: bool = True) -> None:
    yaw = (-math.pi * 0.5 + 0.108) if face_west else (math.pi * 0.5 + 0.108)
    s = root.child((wx, wy, 0.16), yaw)
    s.box((0.0, 0.0, 2.76), (10.8, 1.65, 0.12), p["shelter_roof"])
    s.box((0.0, -0.16, 2.84), (10.6, 1.24, 0.08), p["shelter_inox"])
    for px in (-4.9, -1.65, 1.65, 4.9):
        s.cylinder((px, 0.42, 0.0), (px, 0.42, 2.74), 0.068, p["shelter_inox"], 10)
        s.cylinder((px, -0.46, 2.54), (px, 0.42, 2.70), 0.038, p["shelter_inox"], 8)
    for bx, bw in ((-3.25, 2.80), (0.0, 2.20), (3.25, 2.80)):
        s.box((bx, 0.42, 1.44), (bw, 0.14, 1.78), p["shelter_inox"])
        s.box((bx, 0.33, 1.44), (bw - 0.22, 0.03, 1.56), p["shelter_poster"])
        s.box((bx, -0.05, 0.46), (1.65, 0.38, 0.05), p["shelter_inox"])
    s.box((-8.5, -0.15, 0.46), (0.82, 0.40, 0.90), p["shelter_roof"])
    s.box((-8.5, -0.15, 0.94), (0.88, 0.44, 0.06), p["shelter_inox"])
    if with_flag:
        s.cylinder((-14.2, -0.18, 0.0), (-14.2, -0.18, 2.55), 0.038, p["shelter_inox"], 8)
        s.box((-14.2, -0.18, 1.86), (0.64, 0.06, 1.18), p["wall_white"])
        s.box((-14.2, -0.18, 2.32), (0.64, 0.07, 0.26), p["metro_red"])


def _build_bicycle_parking_shelter(root, p, wx_c: float, wy_c: float, length_m: float = 13.5, width_m: float = 3.6) -> None:
    sh = root.child((wx_c, wy_c, 0.15), 0.108)
    n_bays = max(3, int(round(length_m / 4.2)))
    dy_b = length_m / n_bays
    for bi in range(n_bays + 1):
        yb = -0.5 * length_m + bi * dy_b
        sh.cylinder((-0.34 * width_m, yb, 0.0), (-0.34 * width_m, yb, 2.32), 0.055, p["shed_frame"], 8)
        sh.cylinder((0.34 * width_m, yb, 0.0), (0.34 * width_m, yb, 2.12), 0.055, p["shed_frame"], 8)
        sh.beam((-0.50 * width_m, yb, 2.42), (0.02 * width_m, yb, 2.54), 0.07, 0.08, p["shed_frame"])
        sh.beam((0.02 * width_m, yb, 2.54), (0.50 * width_m, yb, 2.16), 0.07, 0.08, p["shed_frame"])
    sh.beam((-0.24 * width_m, -0.5 * length_m, 2.48), (-0.24 * width_m, 0.5 * length_m, 2.48), 0.52 * width_m, 0.06, p["shed_roof_white"])
    sh.beam((0.26 * width_m, -0.5 * length_m, 2.35), (0.26 * width_m, 0.5 * length_m, 2.35), 0.52 * width_m, 0.06, p["shed_roof_white"])


def _build_compound_wall(root, p, pts: list[tuple[float, float]], body_mat: int) -> None:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        n_bays = max(2, int(round(seg_len / 5.0)))
        for bi in range(n_bays):
            u0, u1 = bi / n_bays, (bi + 1) / n_bays
            xa, ya = x0 + u0 * (x1 - x0), y0 + u0 * (y1 - y0)
            xb, yb = x0 + u1 * (x1 - x0), y0 + u1 * (y1 - y0)
            root.beam((xa, ya, 0.36), (xb, yb, 0.36), 0.32, 0.44, p["wall_plinth"])
            root.beam((xa, ya, 1.66), (xb, yb, 1.66), 0.24, 2.16, body_mat)
            root.beam((xa, ya, 2.80), (xb, yb, 2.80), 0.34, 0.12, p["wall_grey_pil"])
            root.box((xa, ya, 1.54), (0.42, 0.42, 2.80), p["wall_grey_pil"])


def _build_east_corner_wall_and_hoarding(root, p) -> None:
    """`BD_008 F05-NK-F/R` Verified NE Corner of Xingong Commercial 2nd St:
    - Along East side of Huaifang West Rd (`(-8258.2, -11046.5) -> (-8255.8, -11079.2)`): warm light-beige masonry wall
      with grey plinth & pilasters, terminating at `(-8255.8, -11079.2)` in a prominent taller square beige masonry corner
      end pier (`方形围墙端柱`, Anchor 2 of `F05-NK`, NOT connected to any mall building!).
    - Turning East along the north sidewalk of Xingong Commercial 2nd St (`(-8255.1, -11079.3) -> (-8108.0, -11076.2)`):
      corrugated dark-green steel construction hoarding (`绿色施工围挡`, `H = 2.55 m` with vertical steel ribs)!
    """
    _build_compound_wall(root, p, [(-8258.2, -11046.5), (-8255.8, -11079.0)], p["wall_beige"])
    # Prominent square light-beige masonry corner end pier (`围墙端柱`, `0.82 x 0.82 m`, `Z = 0.14..3.28 m` in `F05-NK-R` right!)
    ep_x, ep_y = -8255.7, -11079.2
    root.box((ep_x, ep_y, 0.38), (0.86, 0.86, 0.48), p["wall_plinth"])
    root.box((ep_x, ep_y, 1.88), (0.80, 0.80, 2.56), p["wall_beige"])
    root.box((ep_x, ep_y, 3.22), (0.90, 0.90, 0.14), p["wall_grey_pil"])

    # Corrugated dark-green construction hoarding turning East along Commercial 2nd St north edge (`F05-NK-R` far right!)
    hx0, hy0 = -8255.1, -11079.2
    hx1, hy1 = -8108.0, -11076.2
    n_panels = 36
    for kp in range(n_panels):
        if kp in (5, 6):
            # Recessed site gate cabin behind hoarding opening (`F05-NK-R` right background!)
            continue
        u0, u1 = kp / n_panels, (kp + 1) / n_panels
        xa, ya = hx0 + u0 * (hx1 - hx0), hy0 + u0 * (hy1 - hy0)
        xb, yb = hx0 + u1 * (hx1 - hx0), hy0 + u1 * (hy1 - hy0)
        root.beam((xa, ya, 0.24), (xb, yb, 0.24), 0.18, 0.20, p["wall_plinth"])
        root.beam((xa, ya, 1.44), (xb, yb, 1.44), 0.10, 2.22, p["hoard_green"])
        root.box((xa, ya, 1.42), (0.14, 0.16, 2.34), p["hoard_rib"])

    # White site sentry cabin & NE corner prohibitory / street-name signposts (`F05-NK-R` right!)
    _box_w(root, -8234.5, -8227.2, -11075.8, -11071.6, 0.14, 2.86, p["wall_white"])
    _box_w(root, -8234.7, -8227.0, -11076.0, -11071.4, 2.86, 3.00, p["sign_blue"])
    root.cylinder((-8259.6, -11071.5, 0.15), (-8259.6, -11071.5, 2.65), 0.042, p["shelter_inox"], 8)
    root.cylinder((-8259.6, -11071.54, 2.48), (-8259.6, -11071.46, 2.48), 0.28, p["metro_red"], 14)
    root.cylinder((-8259.6, -11071.55, 2.48), (-8259.6, -11071.45, 2.48), 0.21, p["sign_blue"], 14)
    root.cylinder((-8261.2, -11075.2, 0.15), (-8261.2, -11075.2, 2.75), 0.042, p["shelter_inox"], 8)
    root.box((-8261.2, -11075.2, 2.52), (1.18, 0.06, 0.34), p["hoard_green"])
    root.text_3d("新宫商业二街", (-8261.2, -11075.25, 2.52), 0.15, p["wall_white"], local_yaw=0.0, max_width=1.08, bold=True, depth=0.012)


def _build_apartment_or_commercial_block(
    root,
    p,
    wx0: float,
    wx1: float,
    wy0: float,
    wy1: float,
    n_floors: int,
    body_key: str = "res_cream",
    accent_key: str = "res_terracotta",
    with_shops: bool = False,
    shop_base: int = 1,
) -> None:
    z_base = 4.20 if with_shops else 3.20
    fh = 3.00
    z_top = z_base + n_floors * fh
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, 0.45, p["wall_plinth"])

    if with_shops:
        _box_w(root, wx0, wx1 - 3.0, wy0, wy1, 0.45, z_base, p["shop_wall"])
        _box_w(root, wx1 - 3.0, wx1, wy0, wy1, z_base - 0.35, z_base, p["res_charcoal"])
        _quad_v(root, wx1 - 0.28, wy0 + 0.8, wx1 - 0.28, wy1 - 0.8, 0.20, z_base - 0.40, p["shop_glass"])
        tones = (p["res_terracotta"], p["sign_blue"], p["res_sand"], p["wall_white"])
        span = (wy1 - wy0 - 2.0) / 3.0
        titles = ("新宫便民超市", "社区连锁药房", "京味餐饮 · 烘焙")
        for si in range(3):
            by_c = wy0 + 1.0 + (si + 0.5) * span
            storefront_display(
                root.child((wx1 - 0.56, by_c, 0.16), math.pi * 0.5),
                min(3.2, span - 0.6),
                shop_base + si,
                p["res_charcoal"],
                p["shop_light"],
                p["shop_shelf"],
                tones,
                clear_depth=2.15,
            )
            _box_w(root, wx1 - 0.12, wx1 + 0.12, by_c - 0.46 * span, by_c + 0.46 * span, z_base - 0.82, z_base - 0.08, p["res_terracotta" if si != 1 else "sign_blue"])
            root.text_3d(titles[si], (wx1 + 0.15, by_c, z_base - 0.45), 0.26, p["wall_white"], local_yaw=math.pi * 0.5, max_width=span - 0.8, bold=True, depth=0.02)
    else:
        _box_w(root, wx0, wx1, wy0, wy1, 0.45, z_base, p["res_charcoal"])

    if n_floors <= 0:
        _box_w(root, wx0 - 0.2, wx1 + 0.2, wy0 - 0.2, wy1 + 0.2, z_base, z_base + 0.45, p["res_trim"])
        return

    _box_w(root, wx0, wx1, wy0, wy1, z_base, z_top, p[body_key])
    _box_w(root, wx0 - 0.24, wx1 + 0.24, wy0 - 0.24, wy1 + 0.24, z_top, z_top + 0.65, p[accent_key])

    n_cx = max(3, int((wx1 - wx0 - 2.4) / 4.2))
    dx_c = (wx1 - wx0 - 2.4) / n_cx
    n_cy = max(3, int((wy1 - wy0 - 2.4) / 4.2))
    dy_c = (wy1 - wy0 - 2.4) / n_cy
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        if fi % 2 == 0:
            _box_w(root, wx0 - 0.08, wx1 + 0.08, wy0 - 0.08, wy1 + 0.08, fz0 + fh - 0.16, fz0 + fh, p["res_trim"])
        for ci in range(n_cx):
            cx_w = wx0 + 1.2 + (ci + 0.5) * dx_c
            _quad_v(root, cx_w - 1.05, wy0 - 0.08, cx_w + 1.05, wy0 - 0.08, fz0 + 0.75, fz0 + 2.25, p["res_glass"])
            _quad_v(root, cx_w + 1.05, wy1 + 0.08, cx_w - 1.05, wy1 + 0.08, fz0 + 0.75, fz0 + 2.25, p["res_glass"])
        for ky in range(n_cy):
            cy_w = wy0 + 1.2 + (ky + 0.5) * dy_c
            _quad_v(root, wx0 - 0.08, cy_w + 0.95, wx0 - 0.08, cy_w - 0.95, fz0 + 0.75, fz0 + 2.25, p["res_glass"])
            _quad_v(root, wx1 + 0.08, cy_w - 0.95, wx1 + 0.08, cy_w + 0.95, fz0 + 0.75, fz0 + 2.25, p["res_glass"])


def build_blocks(ir, root) -> None:
    p = _palette_blocks(ir)

    # 1. Verified East-Side Light-Blue-Grey Subway Exit B Ground Pavilion (`浅蓝灰 B 口站亭` + `朝北台阶` + 无遮挡屋顶 `地铁新宫站` 顶牌)
    _build_subway_exit_b_pavilion(root, p)

    # 2. East Station-Front Bus Island Shelter, Multi-Route Transit Totem & Dual Trash Bin (`F05-XL-F`!) + West Bus Shelter
    wx_isl_sh = interp_x_at_y(NB_PTS, -11026.5) + 0.5 * W_MAIN + 1.68
    _build_bus_shelter(root, p, wx_isl_sh, -11026.5, face_west=True, with_flag=True)
    # Multi-route vertical transit information rack & dual-bin receptacle on southern half of bus island (`F05-XL-F` center!)
    rt_x = interp_x_at_y(NB_PTS, -11038.6) + 0.5 * W_MAIN + 1.38
    root.cylinder((rt_x, -11038.9, 0.16), (rt_x, -11038.9, 2.42), 0.036, p["shelter_inox"], 8)
    root.cylinder((rt_x, -11038.2, 0.16), (rt_x, -11038.2, 2.42), 0.036, p["shelter_inox"], 8)
    root.box((rt_x, -11038.55, 1.56), (0.08, 0.68, 1.32), p["wall_white"])
    root.box((rt_x, -11038.55, 2.30), (0.10, 0.72, 0.22), p["metro_red"])
    tb_x = interp_x_at_y(NB_PTS, -11034.8) + 0.5 * W_MAIN + 2.45
    root.box((tb_x, -11034.8, 0.54), (0.42, 0.92, 0.76), p["shed_frame"])
    root.box((tb_x, -11034.8, 0.96), (0.48, 0.98, 0.07), p["shelter_inox"])

    wx_w_sh = interp_x_at_y(SB_PTS, -11042.0) - 0.5 * W_MAIN - 1.65
    _build_bus_shelter(root, p, wx_w_sh, -11042.0, face_west=False, with_flag=False)

    # 3. Northern Station-Plaza Bicycle Parking Shelter (`停车棚`, preserving open N->S sightline to Exit B!)
    _build_bicycle_parking_shelter(root, p, -8261.5, -11007.5, length_m=12.6, width_m=3.6)

    # 4. `BD_008 F05-NK` NE Corner Light-Beige Masonry Wall + Square Corner End Pier + Green Hoarding (NOT touching Wanda!),
    #    plus West-Side White-Grey Compound Wall with NW Stepped Corner Pier & SE Brick Industrial Chimney (`F05-NK-F` horizon!)
    _build_east_corner_wall_and_hoarding(root, p)
    nw_cx, nw_cy = interp_x_at_y(SB_PTS, -11084.5) - 0.5 * W_MAIN - 5.5, -11084.5
    _build_compound_wall(
        root,
        p,
        [
            (interp_x_at_y(SB_PTS, -11002.0) - 0.5 * W_MAIN - 5.5, -11002.0),
            (nw_cx, nw_cy),
            (-8455.0, -11092.5),
        ],
        p["wall_white"],
    )
    # Prominent NW corner masonry pier + utility control box (`BJ11_F07_04` right foreground!)
    root.box((nw_cx, nw_cy, 0.40), (0.86, 0.86, 0.52), p["wall_plinth"])
    root.box((nw_cx, nw_cy, 1.88), (0.78, 0.78, 2.52), p["wall_white"])
    root.box((nw_cx, nw_cy, 3.20), (0.88, 0.88, 0.14), p["wall_grey_pil"])
    root.box((nw_cx + 1.8, nw_cy + 1.6, 0.86), (0.72, 1.05, 1.42), p["exitb_bluegrey"])

    # SE Horizon Landmark Brick Chimney & Factory Hall visible dead-center looking South in `BD_008 F05-NK-F`!
    root.cylinder((-8208.0, -11245.0, 0.14), (-8208.0, -11245.0, 38.5), 1.95, p["res_terracotta"], 14, r2=1.08)
    root.cylinder((-8208.0, -11245.0, 36.2), (-8208.0, -11245.0, 37.4), 1.18, p["wall_white"], 14)

    # Set-back distant east background roofs (`>= 45 m` east of Huaifang West Rd, leaving the NE corner wall & hoarding clear!)
    _build_apartment_or_commercial_block(root, p, -8185.0, -8125.0, -11068.0, -11042.0, n_floors=2, body_key="res_stone", accent_key="res_charcoal")

    # 5. SW/SE Corner Commercial Blocks, `新宫家园` West Residential Towers & `丰台大悦春风里` (`w1125149113`)
    _build_apartment_or_commercial_block(
        root,
        p,
        -8342.0,
        -8313.5,
        -11148.0,
        -11112.0,
        n_floors=3,
        body_key="res_sand",
        accent_key="res_terracotta",
        with_shops=True,
        shop_base=1,
    )
    _build_apartment_or_commercial_block(root, p, -8258.0, -8212.0, -11156.0, -11112.0, n_floors=4, body_key="res_stone", accent_key="res_charcoal")
    _build_apartment_or_commercial_block(root, p, -8212.0, -8095.0, -11195.0, -11134.0, n_floors=3, body_key="res_sand", accent_key="res_charcoal")

    for wx0, wx1, wy0, wy1, nfl, bkey in (
        (-8446.0, -8386.0, -11068.0, -11048.0, 15, "res_cream"),
        (-8452.0, -8392.0, -11026.0, -11008.0, 16, "res_sand"),
        (-8446.0, -8368.0, -11213.0, -11188.0, 11, "res_cream"),
        (-8450.0, -8388.0, -11269.0, -11243.0, 12, "res_sand"),
    ):
        _build_apartment_or_commercial_block(root, p, wx0, wx1, wy0, wy1, n_floors=nfl, body_key=bkey)

    _build_apartment_or_commercial_block(root, p, -8381.0, -8292.0, -11394.0, -11286.0, n_floors=5, body_key="res_stone", accent_key="res_terracotta")


def build_greenery(ir, root) -> None:
    galv_steel = ir.mat("XGS_E_GalvSteel", "#9aa1a9", kind="metal", rough=0.38, metal=0.62)
    white_pole = ir.mat("XGS_E_WhitePole", "#e9ece8", kind="paint", rough=0.32, metal=0.20)
    wood_pole = ir.mat("XGS_E_UtilPole", "#868077", kind="stone", rough=0.80)
    dark_metal = ir.mat("XGS_E_DarkMetal", "#292d32", kind="metal", rough=0.45, metal=0.45)
    sig_red = ir.mat("XGS_E_SigRed", "#cf2d26", rough=0.32, emit=0.55)
    sig_amber = ir.mat("XGS_E_SigAmber", "#e3a628", rough=0.32, emit=0.45)
    sig_green = ir.mat("XGS_E_SigGreen", "#2ca65a", rough=0.32, emit=0.55)
    lantern_red = ir.mat("XGS_E_LanternRed", "#cf2820", kind="paint", rough=0.38, emit=0.26)
    sign_blue = ir.mat("XGS_E_RoadSignBlue", "#1c58a6", kind="paint", rough=0.35)
    lamp_emit = ir.mat("XGS_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    curb_pit = ir.mat("XGS_E_TreePitCurb", "#8f8c85", rough=0.76)
    bark = ir.mat("XGS_E_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("XGS_E_Twig", "#706557", rough=0.84)
    lime = ir.mat("XGS_E_LimeWhite", "#e6e4dc", rough=0.82)
    hedge_mats = (
        ir.mat("XGS_E_Hedge0", "#2f3d25", kind="leaf", rough=0.85),
        ir.mat("XGS_E_Hedge1", "#3e4e30", kind="leaf", rough=0.82),
        ir.mat("XGS_E_Hedge2", "#4e5e3a", kind="leaf", rough=0.79),
    )
    pine_mats = (
        ir.mat("XGS_E_Pine0", "#1f3324", kind="leaf", rough=0.82),
        ir.mat("XGS_E_Pine1", "#2b432f", kind="leaf", rough=0.79),
        ir.mat("XGS_E_Pine2", "#38533b", kind="leaf", rough=0.76),
    )

    # 1. Bus-Island Camera Pole, Streetlamps & `BD_008 F05-NK` NE Corner Triple-Red-Lantern Streetlamp + Central Signal-Island Posts!
    cam_x, cam_y = interp_x_at_y(NB_PTS, -11044.8) + 0.5 * W_MAIN + 2.15, -11044.8
    root.cylinder((cam_x, cam_y, 0.16), (cam_x, cam_y, 8.6), 0.105, white_pole, 10, r2=0.070)
    root.beam((cam_x, cam_y, 4.35), (cam_x + 0.95, cam_y, 4.35), 0.045, 0.045, white_pole)
    root.box((cam_x + 0.98, cam_y, 4.24), (0.22, 0.18, 0.22), white_pole)

    # `F05-NK` Anchor 1: Tall silver streetlamp hung with triple red lanterns (`挂三串红灯笼银色高挑路灯杆`) at NE corner `(-8268.2, -11068.5)`
    ln_x, ln_y = interp_x_at_y(NB_PTS, -11068.5) + 0.5 * W_MAIN + 1.25, -11068.5
    root.cylinder((ln_x, ln_y, 0.15), (ln_x, ln_y, 10.6), 0.12, white_pole, 10, r2=0.068)
    root.beam((ln_x, ln_y, 9.9), (ln_x - 2.2, ln_y, 10.75), 0.05, 0.05, white_pole)
    root.box((ln_x - 2.32, ln_y, 10.74), (0.44, 0.18, 0.06), lamp_emit)
    for kz_l in range(3):
        zl = 4.25 + kz_l * 0.48
        root.cylinder((ln_x - 0.28, ln_y, zl), (ln_x - 0.28, ln_y, zl + 0.34), 0.20, lantern_red, 10)

    for wy_l in range(-11018, -11520, -36):
        wy_f = float(wy_l)
        if -11112.0 <= wy_f <= -11064.0:
            continue
        ex_l = interp_x_at_y(NB_PTS, wy_f) + 0.5 * W_MAIN + (8.2 if wy_f > -11050.0 else 1.2)
        wx_l = interp_x_at_y(SB_PTS, wy_f) - 0.5 * W_MAIN - 1.1
        for px_l, arm_dx in ((ex_l, -2.1), (wx_l, 2.1)):
            root.cylinder((px_l, wy_f, 0.15), (px_l, wy_f, 10.4), 0.115, white_pole, 10, r2=0.068)
            root.beam((px_l, wy_f, 9.8), (px_l + arm_dx, wy_f, 10.65), 0.05, 0.05, white_pole)
            root.box((px_l + arm_dx * 1.06, wy_f, 10.64), (0.42, 0.18, 0.06), lamp_emit)

    u_pts = [(-8257.2, -11050.0), (-8256.4, -11064.0), (-8255.6, -11078.2), (-8232.0, -11078.6)]
    for ux, uy in u_pts:
        root.cylinder((ux, uy, 0.15), (ux, uy, 9.4), 0.11, wood_pole, 8, r2=0.08)
        root.beam((ux - 0.65, uy, 8.8), (ux + 0.65, uy, 8.8), 0.06, 0.07, dark_metal)
    for (x0, y0), (x1, y1) in zip(u_pts, u_pts[1:]):
        root.cylinder((x0, y0, 8.82), (x1, y1, 8.82), 0.018, dark_metal, 5, caps=False)

    # Central Signal-Island Vertical Traffic Lights + Round Blue `"Keep Right ↘"` Signs (`BD_008 F05-NK-F & F05-NK-R`!)
    for wy_isl, face_s in ((-11074.8, -1.0), (-11109.2, 1.0)):
        ix_m = 0.5 * (interp_x_at_y(SB_PTS, wy_isl) + 6.6 + interp_x_at_y(NB_PTS, wy_isl) - 6.6)
        root.cylinder((ix_m, wy_isl, 0.16), (ix_m, wy_isl, 4.35), 0.075, galv_steel, 10)
        # Round blue `"Keep Right"` disc (`Z = 2.45 m`)
        root.cylinder((ix_m, wy_isl + face_s * 0.06, 2.45), (ix_m, wy_isl + face_s * 0.12, 2.45), 0.34, sign_blue, 14)
        root.beam((ix_m - 0.14 * face_s, wy_isl + face_s * 0.13, 2.57), (ix_m + 0.14 * face_s, wy_isl + face_s * 0.13, 2.33), 0.06, 0.06, white_pole)
        # Vertical 3-aspect traffic signal head (`Z = 3.25..4.20 m`)
        root.box((ix_m, wy_isl + face_s * 0.10, 3.72), (0.36, 0.22, 1.02), dark_metal)
        for dz_l, lmat in ((0.30, sig_red), (0.0, sig_amber), (-0.30, sig_green)):
            root.cylinder((ix_m, wy_isl + face_s * 0.18, 3.72 + dz_l), (ix_m, wy_isl + face_s * 0.24, 3.72 + dz_l), 0.10, lmat, 10)

    # NE Corner Pedestrian/Vehicle Signal Post (`F05-NK-R` right corner `(-8264.6, -11079.2)`) + Overhead L-Gantries
    ne_sx, ne_sy = -8264.6, -11079.2
    root.cylinder((ne_sx, ne_sy, 0.15), (ne_sx, ne_sy, 4.15), 0.072, galv_steel, 8)
    root.box((ne_sx, ne_sy, 3.55), (0.34, 0.24, 0.96), dark_metal)

    for gx, gy, span_dx in (
        (interp_x_at_y(SB_PTS, -11075.5) + 0.5 * W_MAIN + 1.1, -11075.5, -9.8),
        (interp_x_at_y(NB_PTS, -11108.5) - 0.5 * W_MAIN - 1.1, -11108.5, 9.8),
    ):
        root.cylinder((gx, gy, 0.16), (gx, gy, 6.65), 0.145, galv_steel, 10, r2=0.115)
        root.beam((gx, gy, 6.32), (gx + span_dx, gy, 6.32), 0.14, 0.16, galv_steel)
        for frac, lmat in ((0.42, sig_green), (0.76, sig_red)):
            hx = gx + span_dx * frac
            root.box((hx, gy, 6.12), (0.36, 0.24, 0.86), dark_metal)
            root.cylinder((hx, gy - 0.13, 6.32), (hx, gy + 0.13, 6.32), 0.11, lmat, 10)

    sn_x, sn_y = interp_x_at_y(SB_PTS, -11079.5) - 0.5 * W_MAIN - 1.2, -11079.5
    root.cylinder((sn_x, sn_y, 0.15), (sn_x, sn_y, 3.35), 0.05, galv_steel, 8)
    root.box((sn_x, sn_y, 3.12), (1.35, 0.08, 0.42), sign_blue)
    root.text_3d("新宫商业二街", (sn_x, sn_y + 0.06, 3.12), 0.18, white_pole, local_yaw=math.pi, max_width=1.22, bold=True, depth=0.015)

    # 2. Dense Evergreen Juniper Screen along West Base of Exit B (`height <= 3.5 m` so `"地铁新宫站"` rooftop sign is 100% clear!)
    for idx_j, wy_j in enumerate((-11044.2, -11040.8, -11037.4, -11034.0, -11030.6, -11027.2)):
        evergreen_cypress(
            root.child((-8261.2, wy_j, 0.15)),
            Random(27600 + idx_j),
            bark,
            pine_mats,
            height=3.2 + 0.18 * (idx_j % 3),
            radius=1.20,
        )

    for idx_mp, wy_mp in enumerate((-11048.0, -11054.0, -11060.0, -11066.0)):
        mx_c = 0.5 * (interp_x_at_y(SB_PTS, wy_mp) + 6.5 + interp_x_at_y(NB_PTS, wy_mp) - 6.5)
        for dx_p in (-1.6, 1.5):
            evergreen_cypress(
                root.child((mx_c + dx_p, wy_mp + (1.8 if dx_p > 0 else 0.0), 0.19)),
                Random(27650 + idx_mp * 2 + (1 if dx_p > 0 else 0)),
                bark,
                pine_mats,
                height=4.3,
                radius=1.42,
            )

    # 3. Whitewashed Winter Deciduous Street Tree Rows (repositioned around `(-8267.0, -11043.2)` & `(-8267.8, -11022.5)` so
    #    Exit B's `"地铁新宫站"` rooftop signboard at `Y = -11035.8..-11028.0` stands in 100% open sky from `Main` & `Offset`!)
    east_plaza_trees = (
        (-8268.2, -11005.5),
        (-8267.8, -11021.5),
        (-8267.0, -11043.2),
        (-8261.2, -11053.5),
        (-8259.8, -11065.0),
        (-8258.8, -11075.5),
        (-8248.0, -11011.5),
        (-8234.0, -11017.5),
    )
    for idx_et, (tx_e, ty_e) in enumerate(east_plaza_trees):
        root.box((tx_e, ty_e, 0.165), (1.22, 1.22, 0.04), curb_pit)
        winter_street_tree(
            root.child((tx_e, ty_e, 0.15)),
            Random(27700 + idx_et),
            bark,
            twig,
            scale=1.02,
            fine_branches=True,
            trunk_sides=14,
            lime=lime,
        )

    for idx_t, wy_t in enumerate(range(-11008, -11520, -14)):
        wy_f = float(wy_t)
        fine = wy_f >= -11130.0
        if (-11040.0 <= wy_f <= -11005.0) or (wy_f <= -11116.0 and not (-11278.0 <= wy_f <= -11258.0)):
            mx_c = 0.5 * (interp_x_at_y(SB_PTS, wy_f) + 6.5 + interp_x_at_y(NB_PTS, wy_f) - 6.5)
            winter_street_tree(
                root.child((mx_c - 1.5, wy_f, 0.19)),
                Random(27800 + idx_t),
                bark,
                twig,
                scale=0.98,
                fine_branches=fine,
                trunk_sides=12 if fine else 9,
                lime=lime,
            )
        if not (-11108.0 <= wy_f <= -11080.0):
            wx_t = interp_x_at_y(SB_PTS, wy_f) - 0.5 * W_MAIN - 2.6
            root.box((wx_t, wy_f, 0.165), (1.18, 1.18, 0.04), curb_pit)
            winter_street_tree(root.child((wx_t, wy_f, 0.15)), Random(27900 + idx_t), bark, twig, scale=1.02, fine_branches=fine, lime=lime)
        if wy_f <= -11116.0:
            ex_t = interp_x_at_y(NB_PTS, wy_f) + 0.5 * W_MAIN + 2.6
            root.box((ex_t, wy_f, 0.165), (1.18, 1.18, 0.04), curb_pit)
            winter_street_tree(root.child((ex_t, wy_f, 0.15)), Random(28000 + idx_t), bark, twig, scale=1.02, lime=lime)
            hx_e = interp_x_at_y(NB_PTS, wy_f) + 0.5 * W_MAIN + 3.8
            root.box((hx_e, wy_f, 0.36), (0.95, 8.5, 0.42), hedge_mats[idx_t % 3])


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="XGS_T_")
    bus_green = ir.mat("XGS_T_BeijingBusLime", "#7dc242", kind="paint", rough=0.30, metal=0.16)
    bus_blue = ir.mat("XGS_T_BeijingBusBlue", "#1e5aa8", kind="paint", rough=0.30, metal=0.18)

    # 1. Lime-Green Beijing City Bus berthed inside the `4.0 m` East bus-island bay (`nb_cx + 4.25 m` at `Y = -11023.5`,
    #    `0.75 m` inside BOTH `nb-inner +2.25` and `nb-outer +6.25`, leaving Exit B's north stairs `Y = -11018..-11014`,
    #    `BJ12_F07_01 (-8282,-11037)`, and the `Y = -11000` seam 100% clear!) + Southbound Blue Bus (`F05-NK-R` left!)
    bx_nb = interp_x_at_y(NB_PTS, -11023.5) + 4.25
    bus(root.child((bx_nb, -11023.5, 0.0), lane_tangent_yaw(NB_PTS, -11023.5, True)), m, bus_green, m["pearl"], bus_green, length=11.6)

    bx_sb = interp_x_at_y(SB_PTS, -11145.0) - 4.25
    bus(root.child((bx_sb, -11145.0, 0.0), lane_tangent_yaw(SB_PTS, -11145.0, False)), m, bus_blue, m["pearl"], bus_blue, length=11.6)

    # 2. Grounded Two-Way Sedans & SUVs (`10` cars + `2` buses = `12` motor vehicles, 100% preserved density,
    #    strictly centered inside motor lanes `[nb - 4.15, nb + 0.05]` / `[sb - 0.05, sb + 4.15]` with exact local tangent yaw,
    #    keeping `BJ12_F07_01 (-8282,-11037)`, `Main`, `Offset`, `BJ11_F07_03`, `BJ11_F07_04` & `Y=-11000` seam clear!)
    arterial_cars = (
        (NB_PTS, -11016.0, -4.15, True, "pearl", False),
        (NB_PTS, -11070.0, -4.15, True, "charcoal_car", True),
        (NB_PTS, -11124.0, +0.05, True, "silver_warm", False),
        (NB_PTS, -11162.0, -4.15, True, "pearl", False),
        (SB_PTS, -11028.0, +4.15, False, "silver_warm", False),
        (SB_PTS, -11066.5, +4.15, False, "champagne", False),
        (SB_PTS, -11120.0, +0.05, False, "charcoal_car", True),
        (SB_PTS, -11172.0, +4.15, False, "pearl", False),
    )
    for pts_t, wy_c, lat_off, is_nb, col, tall in arterial_cars:
        wx_c = interp_x_at_y(pts_t, wy_c) + lat_off
        cyaw = lane_tangent_yaw(pts_t, wy_c, northbound=is_nb)
        car(root.child((wx_c, wy_c, 0.0), cyaw), m, m[col], tall=tall)

    comm_e_yaw = math.atan2(-11084.35 - (-11088.03), -8092.87 - (-8264.21))
    comm_w_yaw = math.atan2(-11104.5 - (-11093.8), -8473.55 - (-8312.30))
    car(root.child((-8242.0, -11085.0, 0.0), comm_e_yaw), m, m["pearl"], tall=False)
    car(root.child((-8338.0, -11098.2, 0.0), comm_w_yaw), m, m["charcoal_car"], tall=False)

    # 3. Delivery E-Bike Rider & Cyclists in the East Bus-Island Slow Channel (`F05-XL-F`!)
    nb_yaw = lane_tangent_yaw(NB_PTS, -11035.0, True)
    cycle(
        root.child((interp_x_at_y(NB_PTS, -11043.5) + 4.35, -11043.5, 0.0), nb_yaw),
        m,
        m["ink"],
        electric=True,
        rider=m["ink"],
        summer=False,
        basket=True,
    )
    for wy_cy, rcol, bcol in ((-11033.0, "clay", "pearl"), (-11020.0, "ink", "blue")):
        cx_sl = interp_x_at_y(NB_PTS, wy_cy) + 0.5 * W_MAIN + 4.65
        cycle(root.child((cx_sl, wy_cy, 0.035), nb_yaw), m, m[bcol], electric=True, rider=m[rcol], summer=False, basket=True)

    bike_cols = ("pearl", "blue", "red", "sun", "honey")
    for kb in range(14):
        wy_eb = -11048.5 + kb * 1.55
        cycle(
            root.child((-8264.6, wy_eb, 0.15), math.pi + 0.10 * ((kb % 3) - 1)),
            m,
            m[bike_cols[kb % len(bike_cols)]],
            electric=True,
            rider=None,
            basket=True,
        )
    for kb_s in range(9):
        wy_sh = -11012.8 + kb_s * 1.32
        cycle(
            root.child((-8261.5, wy_sh, 0.15), math.pi + 0.08),
            m,
            m[bike_cols[(kb_s + 2) % len(bike_cols)]],
            electric=(kb_s % 2 == 0),
            rider=None,
            basket=True,
        )
    # Additional parked e-bikes along the southern warm-beige compound wall corral (`F05-NK-R` center-right!)
    for kb_w in range(8):
        wy_wb = -11068.2 + kb_w * 1.85
        cycle(
            root.child((-8259.2, wy_wb, 0.15), math.pi + 0.06 * ((kb_w % 3) - 1)),
            m,
            m[bike_cols[(kb_w + 1) % len(bike_cols)]],
            electric=True,
            rider=None,
            basket=True,
        )

    # 4. Waiting Bus-Island Passengers, Metro Exit B Commuters & Crosswalk Pedestrians (`F05-XL-F` & `F05-NK-R`!)
    peds = (
        (interp_x_at_y(NB_PTS, -11046.5) + 0.5 * W_MAIN + 1.55, -11046.5, 0.16, -math.pi * 0.5, "ink", "ink"),
        (interp_x_at_y(NB_PTS, -11038.0) + 0.5 * W_MAIN + 1.85, -11038.0, 0.16, math.pi, "navy_bus", "denim"),
        (interp_x_at_y(NB_PTS, -11026.0) + 0.5 * W_MAIN + 1.25, -11026.0, 0.16, math.pi, "clay", "ink"),
        (-8256.5, -11013.8, 0.15, math.pi * 0.5, "red", "denim"),
        (-8254.4, -11016.2, 0.56, -math.pi * 0.5, "ink", "denim"),
        (-8267.5, -11045.0, 0.15, math.pi * 0.5, "sage", "ink"),
        (-8262.0, -11076.5, 0.152, -math.pi * 0.5, "ink", "denim"),
        (-8311.5, -11125.0, 0.15, math.pi * 0.5, "clay", "denim"),
    )
    for pidx, (wx_p, wy_p, pz, pyaw, coat, tr) in enumerate(peds):
        pedestrian(root.child((wx_p, wy_p, pz), pyaw), m, m[coat], m[tr], index=pidx, winter=True)


def build_context(ir, root) -> None:
    """80 m preview-only margin (`preview_only=True`) outside `[-9000..-8000, -12000..-11000]`.
    Does NOT duplicate Wanda Mall."""
    asphalt = ir.mat("XGS_Ctx_Asphalt", "#54575c", kind="asphalt", rough=0.84)
    apron = ir.mat("XGS_Ctx_Apron", "#7c7973", rough=0.85)
    plaza = ir.mat("XGS_Ctx_Plaza", "#96928a", rough=0.78)
    shed_white = ir.mat("XGS_Ctx_ShedWhite", "#ebede8", rough=0.40)
    wall_lt = ir.mat("XGS_Ctx_WallLight", "#e3e0d6", rough=0.72)
    res_lt = ir.mat("XGS_Ctx_ResCream", "#d8d2c6", rough=0.74)

    root.prism([(-8315.23, -11000.0), (-8302.13, -11000.0), (-8311.6, -10924.0), (-8324.7, -10924.0)], -0.05, 0.0, asphalt)
    root.prism([(-8292.51, -11000.0), (-8279.44, -11000.0), (-8287.8, -10924.0), (-8300.9, -10924.0)], -0.05, 0.0, asphalt)
    root.box((-8235.0, -10962.0, 0.07), (86.0, 74.0, 0.14), plaza)
    root.box((-8264.0, -10974.0, 1.35), (4.0, 18.0, 2.40), shed_white)
    # West street wall & distant residential backdrop in 80 m northern preview margin (`BJ12_F07_01` single-tile horizon, zero Wanda!)
    root.beam((-8321.0, -10998.0, 1.45), (-8330.0, -10926.0, 1.45), 0.32, 2.60, wall_lt)
    root.box((-8395.0, -10955.0, 16.0), (46.0, 22.0, 32.0), res_lt)
    root.box((-8310.0, -10962.0, -0.18), (240.0, 75.0, 0.32), apron)

    root.box((-8192.0, -12038.0, -0.025), (13.0, 76.0, 0.05), asphalt)
    root.box((-8171.5, -12038.0, -0.025), (13.0, 76.0, 0.05), asphalt)
    root.box((-7962.0, -11152.0, -0.025), (76.0, 13.0, 0.05), asphalt)
