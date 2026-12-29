"""BJ11 New Cell F07 `xingong-south` (`[-9, -12]`, World ENU `[-9000, -12000, -8000, -11000]`, origin=(0,0,0)).

Implements the five required entrypoints in world ENU meters:
  - `build_road(ir, root)`
  - `build_blocks(ir, root)`
  - `build_greenery(ir, root)`
  - `build_traffic(ir, root)`
  - `build_context(ir, root)`

Key BJ11 Design & Visual Verification (`docs/parallel/BJ11.md` & `BD_006 F05-XL-F / F05-XL-R`):
  1. Connects Huaifang West Rd dual 13.0 m carriageways seamlessly from the `Y = -11000.0` north seam (`Z = 0.00 m`):
     - `xg-sb`: `X = -8308.678`, bearing `172.96°`, perpendicular width `13.00 m` -> `(-8297.23, -11092.66)` (`path-1`).
     - `xg-nb`: `X = -8285.976`, bearing `353.82°`, perpendicular width `13.00 m` -> `(-8276.42, -11088.30)` (`path-2`).
     Continues through the signalized 4-way Xingong Commercial 2nd St (`新宫商业二街`) junction and southward along the
     OSM primary dual-carriageway corridor (`w1301270498` / `w1301270499`).
  2. Verifies & uniquely places Subway Exit B ground pavilion (`东侧浅蓝灰 B 口站亭`):
     - Notes that OSM abstract station center node `n1080681418 (-8293.07, -11029.94)` lies inside the central median and
       is NOT the ground pavilion coordinate.
     - Cross-checking `F05-XL-F` (`Main`, `(-8279.8, -11057.0, 50°)`) and `F05-XL-R` (`BJ11_F07_03`, `(-8307.4, -11010.0, 112°)`),
       uniquely places the light-blue-grey modular aluminum Exit B ground pavilion strictly on the EAST station-front plaza
       (`X ∈ [-8260.5, -8244.5], Y ∈ [-11045.0, -11021.5]`), with its projecting NW entrance portal, 5-step north-facing
       granite stairs & stainless handrails (`朝北台阶`), rooftop dark-blue `"地铁新宫站"` signboard, freestanding Beijing
       Subway totem, and west-side evergreen juniper hedge screen — WITHOUT inferring any unverified underground direct
       tunnel to Wanda Mall and WITHOUT duplicating Wanda Mall in `core` (zero `XG_Wanda_*` materials).
  3. Models the East station-front raised granite bus island (`站前公交岛`, `Y = -11048.5 .. -11000.5`) with rounded south
     bullnose, stainless-steel glass bus shelter, multi-route flag sign, black low perimeter railing, and separated dark-slate
     slow channel; plus the north bicycle parking shelter (`停车棚`), southern white-and-grey compound wall (`白灰墙`) wrapping
     into Xingong Commercial 2nd St, and multi-row winter deciduous & pine tree belts.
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


def interp_x_at_y(pts: tuple[tuple[float, float], ...], wy: float) -> float:
    """Interpolate carriageway centerline X at world Y (note pts are ordered North -> South, descending Y)."""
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


def _carriage_poly(pts: tuple[tuple[float, float], ...], width: float, north_bearing_deg: float) -> Polygon:
    rad = math.radians(north_bearing_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    if uy < 0:
        ux, uy = -ux, -uy
    dx_n = ux / uy  # dX / dY going north (dY > 0)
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


def _quad_h(scope, wx0: float, wx1: float, wy0: float, wy1: float, z: float, mat: int) -> None:
    xa = max(X_MIN + 0.2, min(wx0, wx1))
    xb = min(X_MAX - 0.2, max(wx0, wx1))
    ya = max(Y_MIN + 0.2, min(wy0, wy1))
    yb = min(Y_MAX - 0.2, max(wy0, wy1))
    if xb - xa < 1e-4 or yb - ya < 1e-4:
        return
    scope.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), mat)


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _road_polygons() -> tuple[Polygon, Polygon, Polygon, Polygon]:
    tile_clip = shapely_box(X_MIN, Y_MIN, X_MAX, Y_MAX)
    p_sb = _carriage_poly(SB_PTS, W_MAIN, SEAM_SB_BEARING)
    p_nb = _carriage_poly(NB_PTS, W_MAIN, SEAM_NB_BEARING)

    # Signalized 4-way Xingong Commercial 2nd St (`新宫商业二街`) crossroad (`Y ≈ -11090`) + median U-turn openings
    p_junc_core = Polygon([
        (-8314.0, -11079.5),
        (-8268.0, -11078.0),
        (-8266.5, -11103.5),
        (-8313.0, -11104.5),
    ]).buffer(0)
    p_med_s1 = shapely_box(-8275.0, -11276.0, -8250.0, -11260.0)
    p_med_s2 = shapely_box(-8252.0, -11498.0, -8224.0, -11482.0)

    # West arm of Xingong Commercial 2nd St (`w1518312439` / `w1518312434`) + Xingong East Rd (`w668864995` / `w1518312437`)
    p_comm2_w = LineString([
        (-8625.0, -11108.0),
        (-8526.23, -11108.5),
        (-8473.55, -11104.5),
        (-8312.30, -11093.8),
        (-8297.23, -11092.66),
    ]).buffer(7.4, cap_style="flat", join_style="mitre")

    # East arm of Xingong Commercial 2nd St (`w1302552518`: `(-8276.42, -11088.30) -> (-8092.87, -11084.35)`) + Nanyuan West Rd SE (`w139831171`)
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
    plaza_stone = mat("StationPlazaStone", "#9b978f", rough=0.75, kind="stone")
    plaza_band = mat("StationPlazaBand", "#85817a", rough=0.77, kind="stone")
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    winter_soil = mat("MedianWinterBuffSoil", "#8a7559", rough=0.90)
    fence_green = mat("MedianMeshGreen", "#2e5c3a", rough=0.52, metal=0.35, kind="metal")
    bollard_black = mat("BollardBlack", "#25282b", rough=0.52, metal=0.35)
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    paint_bike_orange = mat("BikeOrangeStripe", "#d99b2e", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1d1e20", rough=0.90)

    _box_w(root, -8660.0, -8000.4, -11999.6, -11000.2, -0.36, -0.008, subgrade)

    main_poly, branch_poly, all_road_poly, tile_clip = _road_polygons()
    apron_clip = shapely_box(X_MIN + 0.5, Y_MIN + 0.5, X_MAX - 0.5, Y_MAX - 0.4)

    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(branch_poly, -0.05, 0.0, asphalt_branch, top_mat=asphalt_branch)

    # 1. Wide Raised Granite-Curbed Central Median (`冬日黄褐微地形土台`, verified in `F05-XL-R.png`!)
    #    Pauses cleanly across the Xingong Commercial 2nd St intersection (`Y = -11079.5 .. -11104.5`).
    med_segments = (
        [-11000.0, -11038.0, -11077.5],
        [-11106.5, -11185.0, -11259.0],
        [-11277.0, -11380.0, -11481.0],
        [-11499.0, -11750.0, -11999.0],
    )
    med_curbs, med_soils = [], []
    for seg_ys in med_segments:
        body_m = _gap_poly(
            lambda wy: interp_x_at_y(SB_PTS, wy) + 0.5 * W_MAIN + 0.10,
            lambda wy: interp_x_at_y(NB_PTS, wy) - 0.5 * W_MAIN - 0.10,
            seg_ys,
        )
        # Rounded bullnose heads at the Commercial 2nd St intersection (`-11077.5` & `-11106.5`)
        if seg_ys[-1] == -11077.5:
            cx_n = 0.5 * (interp_x_at_y(SB_PTS, -11077.0) + 6.6 + interp_x_at_y(NB_PTS, -11077.0) - 6.6)
            hw_n = 0.5 * max(1.2, (interp_x_at_y(NB_PTS, -11077.0) - 6.6) - (interp_x_at_y(SB_PTS, -11077.0) + 6.6))
            body_m = unary_union([body_m, Point(cx_n, -11077.0).buffer(hw_n, quad_segs=10)])
        if seg_ys[0] == -11106.5:
            cx_s = 0.5 * (interp_x_at_y(SB_PTS, -11107.0) + 6.6 + interp_x_at_y(NB_PTS, -11107.0) - 6.6)
            hw_s = 0.5 * max(1.2, (interp_x_at_y(NB_PTS, -11107.0) - 6.6) - (interp_x_at_y(SB_PTS, -11107.0) + 6.6))
            body_m = unary_union([body_m, Point(cx_s, -11107.0).buffer(hw_s, quad_segs=10)])
        mc = body_m.difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
        ms = mc.buffer(-0.30).intersection(apron_clip)
        med_curbs.append(mc)
        if not ms.is_empty:
            med_soils.append(ms)

    med_curb_union = unary_union(med_curbs)
    root.extrude_shapely(med_curb_union, -0.01, 0.16, curb_granite, top_mat=curb_granite)
    if med_soils:
        root.extrude_shapely(unary_union(med_soils), 0.0, 0.195, winter_soil, top_mat=winter_soil)

    # 2. East-Side Station-Front Raised Bus Island (`站前公交岛`, `Y = -11001.2 .. -11048.2`, directly verified in `F05-XL-F`!)
    isl_ys = [-11001.2 - k * (47.0 / 10.0) for k in range(11)]
    isl_body = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 0.18,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 3.08,
        isl_ys,
    )
    isl_s_nose = Point(interp_x_at_y(NB_PTS, -11048.2) + 0.5 * W_MAIN + 1.63, -11048.2).buffer(1.42, quad_segs=12)
    isl_n_nose = Point(interp_x_at_y(NB_PTS, -11001.2) + 0.5 * W_MAIN + 1.63, -11001.2).buffer(1.42, quad_segs=10)
    bus_island_poly = unary_union([isl_body, isl_s_nose, isl_n_nose]).difference(all_road_poly.buffer(0.08)).intersection(tile_clip)
    root.extrude_shapely(bus_island_poly, -0.01, 0.16, curb_granite, top_mat=sidewalk_paver)

    # Separated dark-slate non-motorized bicycle/e-bike channel (`岛内非机动慢行道`, `Z = 0.035 m`) behind the East bus island
    cycle_bay_poly = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 3.12,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 6.55,
        [-11000.4, -11025.0, -11052.0],
    ).difference(unary_union([all_road_poly.buffer(0.06), bus_island_poly.buffer(0.02)])).intersection(tile_clip)
    root.extrude_shapely(cycle_bay_poly, -0.02, 0.035, cycle_slate, top_mat=cycle_slate)

    # Tactile yellow strip & low black metal guardrail posts along the East bus island (`F05-XL-F`)
    tactile_isl = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 1.45,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 1.80,
        [-11001.5, -11048.0],
    ).intersection(bus_island_poly.buffer(-0.25))
    if not tactile_isl.is_empty:
        root.extrude_shapely(tactile_isl, 0.155, 0.165, tactile_yellow, top_mat=tactile_yellow)

    yc_r = -11036.0
    while yc_r + 2.6 <= -11004.0:
        x0_i = interp_x_at_y(NB_PTS, yc_r) + 0.5 * W_MAIN + 2.82
        x1_i = interp_x_at_y(NB_PTS, yc_r + 2.6) + 0.5 * W_MAIN + 2.82
        root.cylinder((x0_i, yc_r, 0.16), (x0_i, yc_r, 0.78), 0.036, bollard_black, 8)
        root.beam((x0_i, yc_r, 0.70), (x1_i, yc_r + 2.6, 0.70), 0.030, 0.030, bollard_black)
        yc_r += 2.6

    # Black perimeter bollards along the East sidewalk/plaza south of Exit B (`Y = -11050 .. -11080`, seen in `F05-XL-R`!)
    for wy_b in range(-11079, -11050, 4):
        bx_p = interp_x_at_y(NB_PTS, float(wy_b)) + 0.5 * W_MAIN + 0.65
        root.cylinder((bx_p, float(wy_b), 0.15), (bx_p, float(wy_b), 0.86), 0.055, bollard_black, 8)

    # 3. Sidewalks along Huaifang West Rd & Xingong Commercial 2nd St + Open Station-Front Pedestrian Plaza (`Z = 0.15 m`)!
    corr_ys = [-11000.0, -11050.0, -11078.0, -11106.0, -11200.0, -11500.0, -11880.0, -11999.5]
    sw_west = _gap_poly(
        lambda wy: interp_x_at_y(SB_PTS, wy) - 0.5 * W_MAIN - 5.2,
        lambda wy: interp_x_at_y(SB_PTS, wy) - 0.5 * W_MAIN - 0.06,
        corr_ys,
    )
    sw_east = _gap_poly(
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 0.06,
        lambda wy: interp_x_at_y(NB_PTS, wy) + 0.5 * W_MAIN + 5.4,
        [-11052.0, -11078.0, -11106.0, -11200.0, -11500.0, -11880.0, -11999.5],
    )
    sw_comm_e_n = LineString([(-8272.0, -11081.2), (-8092.87, -11077.5)]).buffer(2.8, cap_style="flat")
    sw_comm_e_s = LineString([(-8272.0, -11095.4), (-8092.87, -11091.2)]).buffer(2.8, cap_style="flat")
    sw_comm_w_n = LineString([(-8610.0, -11100.2), (-8306.0, -11086.2)]).buffer(2.8, cap_style="flat")
    sw_comm_w_s = LineString([(-8610.0, -11115.6), (-8306.0, -11101.6)]).buffer(2.8, cap_style="flat")

    sidewalk_union = unary_union([sw_west, sw_east, sw_comm_e_n, sw_comm_e_s, sw_comm_w_n, sw_comm_w_s]).difference(
        unary_union([all_road_poly.buffer(0.06), bus_island_poly, cycle_bay_poly])
    ).intersection(tile_clip)
    root.extrude_shapely(sidewalk_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    # Open Station-Front Pedestrian Plaza around Subway Exit B (`X ∈ [-8279, -8180], Y ∈ [-11081, -11000.3]`), linking north into F05!
    station_plaza = shapely_box(-8279.0, -11081.0, -8185.0, -11000.3).difference(
        unary_union([all_road_poly.buffer(0.16), sidewalk_union, bus_island_poly, cycle_bay_poly])
    ).intersection(apron_clip)
    root.extrude_shapely(station_plaza, -0.01, 0.15, plaza_stone, top_mat=plaza_stone)

    for ky_b in range(6):
        yb_p = -11048.0 + ky_b * 8.2
        band_g = shapely_box(-8273.0, yb_p, -8225.0, yb_p + 0.95).intersection(station_plaza.buffer(-0.2))
        if not band_g.is_empty:
            root.extrude_shapely(band_g, 0.148, 0.156, plaza_band, top_mat=plaza_band)

    # Clean Parcel `LotApron` (`0.00%` road overlap!)
    raw_apron = shapely_box(-8645.0, -11999.0, -8001.0, -11000.4)
    clean_apron = raw_apron.difference(
        unary_union([
            all_road_poly.buffer(0.18),
            sidewalk_union.buffer(0.04),
            bus_island_poly.buffer(0.04),
            cycle_bay_poly.buffer(0.04),
            station_plaza.buffer(0.02),
            med_curb_union,
        ])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Road Wear, Crack Seals, Manhole Covers, Lane Dividers & 4-Way Xingong Commercial 2nd St Crossroad Markings!
    nb_yaw = math.radians(90.0 - (SEAM_NB_BEARING - 360.0))  # ~ +1.6786 rad (~96.18 deg in ENU local X-east Y-north)
    # Note: worn_tracks advances along local +X, so yaw = atan2(dY, dX) = atan2(+88.20, -9.545) = +1.6786 rad!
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

    # Longitudinal lane dividers & orange non-motorized outer stripes (`F05-XL-F`!)
    for k_d in range(96):
        wy_b = -11003.0 - k_d * 9.2
        wy_a = wy_b - 3.6
        if wy_a < -11992.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if -11108.0 <= ym <= -11074.0 or -11278.0 <= ym <= -11258.0 or -11500.0 <= ym <= -11480.0:
            continue
        ec = interp_x_at_y(NB_PTS, ym)
        wc = interp_x_at_y(SB_PTS, ym)
        _quad_h(root, ec - 2.45 - 0.075, ec - 2.45 + 0.075, wy_a, wy_b, 0.0034, paint_white)
        _quad_h(root, wc + 2.45 - 0.075, wc + 2.45 + 0.075, wy_a, wy_b, 0.0034, paint_white)

    for k_s in range(46):
        wy1 = -11001.0 - k_s * 20.0
        wy0 = max(-11996.0, wy1 - 20.0)
        ym = 0.5 * (wy0 + wy1)
        if -11108.0 <= ym <= -11074.0:
            continue
        ec = interp_x_at_y(NB_PTS, ym)
        wc = interp_x_at_y(SB_PTS, ym)
        for x_ln, m_ln in (
            (ec - 6.25, paint_white),
            (ec + 2.25, paint_bike_orange),
            (ec + 6.25, paint_bike_orange),
            (wc + 6.25, paint_white),
            (wc - 2.25, paint_bike_orange),
            (wc - 6.25, paint_bike_orange),
        ):
            _quad_h(root, x_ln - 0.075, x_ln + 0.075, wy0, wy1, 0.0034, m_ln)

    # Signalized 4-Way Xingong Commercial 2nd St (`新宫商业二街`) Junction Markings (`Y ≈ -11076 .. -11107`, directly in `BJ11_F07_04`!):
    sb_n = interp_x_at_y(SB_PTS, -11076.5)
    nb_n = interp_x_at_y(NB_PTS, -11076.5)
    sb_s = interp_x_at_y(SB_PTS, -11106.5)
    nb_s = interp_x_at_y(NB_PTS, -11106.5)
    # SB stop line (`Y = -11074.2`) & NB stop line (`Y = -11108.8`)
    _quad_h(root, sb_n - 6.1, sb_n + 6.1, -11074.6, -11074.1, 0.0036, paint_white)
    _quad_h(root, nb_s - 6.1, nb_s + 6.1, -11109.1, -11108.6, 0.0036, paint_white)
    # North & South E-W zebra crosswalks across both carriageways
    for kz in range(11):
        zx_sb_n = sb_n - 5.6 + kz * 1.06
        zx_nb_n = nb_n - 5.6 + kz * 1.06
        _quad_h(root, zx_sb_n, zx_sb_n + 0.52, -11078.6, -11075.2, 0.0036, paint_white)
        _quad_h(root, zx_nb_n, zx_nb_n + 0.52, -11078.6, -11075.2, 0.0036, paint_white)
        zx_sb_s = sb_s - 5.6 + kz * 1.06
        zx_nb_s = nb_s - 5.6 + kz * 1.06
        _quad_h(root, zx_sb_s, zx_sb_s + 0.52, -11107.8, -11104.4, 0.0036, paint_white)
        _quad_h(root, zx_nb_s, zx_nb_s + 0.52, -11107.8, -11104.4, 0.0036, paint_white)
    # West & East N-S zebra crosswalks across Xingong Commercial 2nd St mouths
    for kz_c in range(7):
        zy_w = -11099.2 + kz_c * 1.72
        _quad_h(root, -8312.8, -8309.4, zy_w, zy_w + 0.80, 0.0036, paint_white)
        zy_e = -11094.2 + kz_c * 1.72
        _quad_h(root, -8267.8, -8264.4, zy_e, zy_e + 0.80, 0.0036, paint_white)
    # SB approach directional white arrows (`BJ11_F07_04` foreground at `Y = -11068.5`!)
    for ax_sb in (sb_n - 3.8, sb_n + 0.0, sb_n + 3.8):
        _quad_h(root, ax_sb - 0.14, ax_sb + 0.14, -11071.5, -11067.6, 0.0036, paint_white)
        root.prism([(ax_sb - 0.48, -11071.5), (ax_sb + 0.48, -11071.5), (ax_sb, -11073.1)], 0.0, 0.0036, paint_white)


def _palette_blocks(ir):
    return {
        # Light-blue-grey Subway Exit B pavilion (`东侧浅蓝灰 B 口站亭`, verified by `F05-XL-F` & `F05-XL-R`!)
        "exitb_bluegrey": ir.mat("XGS_L_ExitBBlueGrey", "#9db5bf", kind="metal", rough=0.44, metal=0.28),
        "exitb_panel_dk": ir.mat("XGS_L_ExitBPanelSeam", "#748b96", kind="metal", rough=0.48, metal=0.35),
        "exitb_coping": ir.mat("XGS_L_ExitBCoping", "#4c565e", kind="metal", rough=0.46, metal=0.45),
        "exitb_louver": ir.mat("XGS_L_ExitBLouver", "#59636a", kind="metal", rough=0.52, metal=0.50),
        "metro_navy": ir.mat("XGS_L_MetroSignNavy", "#1b3f7e", kind="paint", rough=0.34, metal=0.18),
        "metro_red": ir.mat("XGS_L_MetroLogoRed", "#c52b27", kind="paint", rough=0.38),
        "metro_glass": ir.mat("XGS_L_MetroGlass", "#4d6b7c", kind="glass", rough=0.07),
        "stair_granite": ir.mat("XGS_L_StairGranite", "#96938c", kind="stone", rough=0.74),
        "shelter_inox": ir.mat("XGS_L_ShelterInox", "#a5acb4", kind="metal", rough=0.30, metal=0.74),
        "shelter_roof": ir.mat("XGS_L_ShelterDarkRoof", "#3b4046", kind="metal", rough=0.38, metal=0.55),
        "shelter_poster": ir.mat("XGS_L_ShelterPoster", "#e0dcd2", kind="plain", rough=0.42, emit=0.20),
        "shed_roof_white": ir.mat("XGS_L_BikeShedWhite", "#eceee9", kind="paint", rough=0.36, metal=0.18),
        "shed_frame": ir.mat("XGS_L_BikeShedSteel", "#353a40", kind="metal", rough=0.42, metal=0.58),
        # White-and-grey compound wall (`白灰墙` in `F05-XL-R`) & residential/commercial blocks
        "wall_white": ir.mat("XGS_L_WallWhite", "#e7e5de", kind="plain", rough=0.68),
        "wall_grey_pil": ir.mat("XGS_L_WallGreyPilaster", "#656970", kind="stone", rough=0.74),
        "wall_plinth": ir.mat("XGS_L_WallPlinth", "#55575b", kind="stone", rough=0.80),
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
    - Unique east-plaza location: `X ∈ [-8260.5, -8244.5], Y ∈ [-11045.0, -11021.5]` (strictly east of Huaifang West Rd,
      NOT at the abstract OSM median node `n1080681418 (-8293.07, -11029.94)`, and with ZERO inferred underground direct
      connection to Wanda Mall).
    - Features modular light-blue-grey aluminum cladding, dark coping trim, ventilation louvers, projecting NW portal canopy,
      5-step NORTH-FACING granite stairs & stainless handrails (`朝北台阶` facing `Y = -11015`), rooftop dark-blue
      `"地铁新宫站"` signboard, lintel `"B 口"` plaque, and freestanding Beijing Subway totem post!
    """
    bx0, bx1 = -8259.6, -8244.6
    by0, by1 = -11045.2, -11023.6
    z_plinth, z_roof = 0.42, 4.48

    # Granite plinth & modular light-blue-grey main box (`浅蓝灰站亭主体`)
    _box_w(root, bx0 - 0.12, bx1 + 0.12, by0 - 0.12, by1 + 0.12, 0.14, z_plinth, p["wall_plinth"])
    _box_w(root, bx0, bx1, by0, by1, z_plinth, z_roof, p["exitb_bluegrey"])
    _box_w(root, bx0 - 0.16, bx1 + 0.16, by0 - 0.16, by1 + 0.16, z_roof, z_roof + 0.16, p["exitb_coping"])

    # Vertical modular panel seams & NW ventilation louver bay (`F05-XL-F` left end of pavilion!)
    for ky_p in range(1, 7):
        yp = by0 + ky_p * ((by1 - by0) / 7.0)
        _box_w(root, bx0 - 0.04, bx0 + 0.04, yp - 0.04, yp + 0.04, z_plinth, z_roof, p["exitb_panel_dk"])
        _box_w(root, bx1 - 0.04, bx1 + 0.04, yp - 0.04, yp + 0.04, z_plinth, z_roof, p["exitb_panel_dk"])
    _box_w(root, bx0 - 0.05, bx0 + 0.10, by1 - 3.6, by1 - 0.6, 1.35, 3.85, p["exitb_louver"])

    # Projecting North-West Entrance Portal Hood (`朝北门厅挑檐`, `X ∈ [-8261.4, -8251.2], Y ∈ [-11023.6, -11018.8]`, seen in `F05-XL-R`!)
    px0, px1 = -8261.4, -8251.2
    py0, py1 = -11023.6, -11018.8
    z_land = 0.85
    # Raised granite stair landing platform (`Z = 0.14..0.85 m`) + interior dark stair vestibule (NO underground tunnel extrapolation!)
    _box_w(root, px0, px1, py0 - 0.4, py1, 0.14, z_land, p["stair_granite"])
    _box_w(root, px0 + 0.45, px1 - 0.45, py0 - 2.2, py1 - 0.35, z_land, 3.95, p["shop_wall"])
    _box_w(root, px0 + 0.8, px1 - 0.8, py0 - 1.8, py1 - 0.6, 3.82, 3.90, p["shop_light"])
    # Side portal cheeks, glazed north entrance doors & stepped light-blue-grey upper brow (`Z = 3.95..4.76 m`)
    _box_w(root, px0, px0 + 0.48, py0 - 0.4, py1, z_land, 4.66, p["exitb_bluegrey"])
    _box_w(root, px1 - 0.48, px1, py0 - 0.4, py1, z_land, 4.66, p["exitb_bluegrey"])
    _box_w(root, px0 - 0.12, px1 + 0.12, py0 - 0.5, py1 + 0.45, 3.96, 4.68, p["exitb_bluegrey"])
    _box_w(root, px0 - 0.18, px1 + 0.18, py0 - 0.55, py1 + 0.52, 4.68, 4.82, p["exitb_coping"])
    _quad_v(root, px0 + 0.52, py1 - 0.25, px1 - 0.52, py1 - 0.25, z_land + 0.05, 3.55, p["metro_glass"])

    # North-facing portal header sign (`"地铁新宫站  B 口"` facing North `Y+` toward open walkway & Wanda SW!)
    _box_w(root, px0 + 0.35, px1 - 0.35, py1 + 0.38, py1 + 0.50, 4.02, 4.60, p["metro_navy"])
    root.text_3d(
        "地铁新宫站  B口",
        (0.5 * (px0 + px1), py1 + 0.54, 4.30),
        0.34,
        p["wall_white"],
        local_yaw=math.pi,
        max_width=8.6,
        bold=True,
        depth=0.03,
    )

    # 5-Step NORTH-FACING Granite Entrance Stairway (`朝北台阶`, `Y = -11018.8 -> -11015.3`, `Z = 0.85 -> 0.15 m`) + Stainless Handrails!
    n_steps = 5
    step_d = 0.68
    for si in range(n_steps):
        sy0 = py1 + si * step_d
        sy1 = sy0 + step_d + 0.04
        sz_top = z_land - si * ((z_land - 0.15) / n_steps)
        _box_w(root, px0 + 0.15, px1 - 0.15, sy0, sy1, 0.14, sz_top, p["stair_granite"])
    sy_end = py1 + n_steps * step_d
    for hx_r in (px0 + 0.32, 0.5 * (px0 + px1), px1 - 0.32):
        root.cylinder((hx_r, py1 + 0.08, z_land), (hx_r, py1 + 0.08, z_land + 0.92), 0.028, p["shelter_inox"], 8)
        root.cylinder((hx_r, sy_end - 0.08, 0.16), (hx_r, sy_end - 0.08, 0.16 + 0.92), 0.028, p["shelter_inox"], 8)
        root.beam((hx_r, py1 + 0.08, z_land + 0.90), (hx_r, sy_end - 0.08, 1.06), 0.042, 0.042, p["shelter_inox"])
        root.beam((hx_r, py1 + 0.08, z_land + 0.52), (hx_r, sy_end - 0.08, 0.68), 0.028, 0.028, p["shelter_inox"])

    # Rooftop Dark-Blue Beijing Subway Signboard (`屋顶深蓝标牌 "地铁新宫站"` facing West/SW toward `Main` / `F05-XL-F`!)
    sb_y0, sb_y1 = -11036.8, -11029.6
    _box_w(root, bx0 + 0.25, bx0 + 0.55, sb_y0, sb_y1, z_roof + 0.16, z_roof + 0.96, p["metro_navy"])
    _box_w(root, bx0 + 0.20, bx0 + 0.26, sb_y1 - 1.25, sb_y1 - 0.35, z_roof + 0.28, z_roof + 0.84, p["wall_white"])
    _box_w(root, bx0 + 0.18, bx0 + 0.22, sb_y1 - 1.08, sb_y1 - 0.52, z_roof + 0.38, z_roof + 0.74, p["metro_red"])
    root.text_3d(
        "地铁新宫站",
        (bx0 + 0.18, 0.5 * (sb_y0 + sb_y1 - 1.3), z_roof + 0.56),
        0.42,
        p["wall_white"],
        local_yaw=-math.pi * 0.5,
        max_width=5.4,
        bold=True,
        depth=0.03,
    )

    # Freestanding Beijing Subway Entry Totem Pole (`地铁导向标牌柱`) at `(-8263.6, -11015.0)` beside the north steps!
    tx, ty = -8263.6, -11015.0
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
    # Dual waste bin & standalone bus-stop route board on the southern island approach (`F05-XL-F`!)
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


def _build_white_grey_compound_wall(root, p, pts: list[tuple[float, float]]) -> None:
    """White-painted masonry wall with dark-grey pilasters, grey base plinth & dark coping cap (`白灰墙` in `F05-XL-R`!)."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        n_bays = max(2, int(round(seg_len / 5.0)))
        for bi in range(n_bays):
            u0, u1 = bi / n_bays, (bi + 1) / n_bays
            xa, ya = x0 + u0 * (x1 - x0), y0 + u0 * (y1 - y0)
            xb, yb = x0 + u1 * (x1 - x0), y0 + u1 * (y1 - y0)
            root.beam((xa, ya, 0.36), (xb, yb, 0.36), 0.32, 0.44, p["wall_plinth"])
            root.beam((xa, ya, 1.66), (xb, yb, 1.66), 0.24, 2.16, p["wall_white"])
            root.beam((xa, ya, 2.80), (xb, yb, 2.80), 0.34, 0.12, p["wall_grey_pil"])
            root.box((xa, ya, 1.54), (0.42, 0.42, 2.80), p["wall_grey_pil"])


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
        # Ground-floor commercial podium facing East toward Huaifang West Rd (`wx1` streetfront) with 3 `storefront_display` bays!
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

    # 1. Verified East-Side Light-Blue-Grey Subway Exit B Ground Pavilion (`东侧浅蓝灰 B 口站亭` + `朝北台阶` + `地铁新宫站` 标牌)
    _build_subway_exit_b_pavilion(root, p)

    # 2. East Station-Front Bus Island Shelter (`站前公交岛候车亭` at `Y = -11026.5`, `F05-XL-F` & `F05-XL-R`!) + West Bus Shelter
    wx_isl_sh = interp_x_at_y(NB_PTS, -11026.5) + 0.5 * W_MAIN + 1.68
    _build_bus_shelter(root, p, wx_isl_sh, -11026.5, face_west=True, with_flag=True)
    wx_w_sh = interp_x_at_y(SB_PTS, -11042.0) - 0.5 * W_MAIN - 1.65
    _build_bus_shelter(root, p, wx_w_sh, -11042.0, face_west=False, with_flag=False)

    # 3. Northern Station-Plaza Bicycle Parking Shelter (`停车棚` at `(-8261.5, -11007.5)`, continuing F05's bike shelter row!)
    _build_bicycle_parking_shelter(root, p, -8261.5, -11007.5, length_m=12.6, width_m=3.6)

    # 4. East-Side White-and-Grey Compound Wall (`白灰墙`, `Y = -11046.5 -> -11080.2`, wrapping East along Xingong Commercial 2nd St,
    #    prominently visible in the right half of `F05-XL-R.png` / `BJ11_F07_03`!) + West-Side Compound Wall (`新宫家园` wall)
    _build_white_grey_compound_wall(
        root,
        p,
        [
            (-8258.2, -11046.5),
            (-8256.0, -11079.6),
            (-8248.0, -11080.2),
            (-8110.0, -11076.8),
        ],
    )
    _build_white_grey_compound_wall(
        root,
        p,
        [
            (interp_x_at_y(SB_PTS, -11002.0) - 0.5 * W_MAIN - 5.5, -11002.0),
            (interp_x_at_y(SB_PTS, -11084.5) - 0.5 * W_MAIN - 5.5, -11084.5),
            (-8455.0, -11092.5),
        ],
    )

    # Low industrial/utility compound buildings set well back behind the East white-grey wall (`F05-XL-R` background!)
    _build_apartment_or_commercial_block(root, p, -8232.0, -8188.0, -11074.0, -11054.0, n_floors=2, body_key="res_sand", accent_key="res_charcoal")
    _build_apartment_or_commercial_block(root, p, -8175.0, -8120.0, -11072.0, -11042.0, n_floors=3, body_key="res_stone", accent_key="res_charcoal")

    # 5. SW Corner Commercial Retail Podium (`Y = -11146 .. -11112`, 3 unobstructed `storefront_display` bays!) +
    #    Xingong Jiayuan West Residential Towers & Southern `丰台大悦春风里` (`w1125149113`) Commercial Horizon (`BJ11_F07_04`!)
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
    # SE Corner Commercial Building across Xingong Commercial 2nd St (`X = -8258..-8210, Y = -11155..-11112`)
    _build_apartment_or_commercial_block(root, p, -8258.0, -8212.0, -11156.0, -11112.0, n_floors=4, body_key="res_stone", accent_key="res_charcoal")
    _build_apartment_or_commercial_block(root, p, -8212.0, -8095.0, -11195.0, -11134.0, n_floors=3, body_key="res_sand", accent_key="res_charcoal")

    # West-side `新宫家园` high-rise residential blocks (`NW of Commercial 2nd St`)
    for wx0, wx1, wy0, wy1, nfl, bkey in (
        (-8446.0, -8386.0, -11068.0, -11048.0, 15, "res_cream"),
        (-8452.0, -8392.0, -11026.0, -11008.0, 16, "res_sand"),
        (-8446.0, -8368.0, -11213.0, -11188.0, 11, "res_cream"),
        (-8450.0, -8388.0, -11269.0, -11243.0, 12, "res_sand"),
    ):
        _build_apartment_or_commercial_block(root, p, wx0, wx1, wy0, wy1, n_floors=nfl, body_key=bkey)

    # Southern commercial landmark `丰台大悦春风里` (`OSM w1125149113`, `X = -8381..-8290, Y = -11395..-11285`) closing `BJ11_F07_04` south horizon!
    _build_apartment_or_commercial_block(root, p, -8381.0, -8292.0, -11394.0, -11286.0, n_floors=5, body_key="res_stone", accent_key="res_terracotta")


def build_greenery(ir, root) -> None:
    galv_steel = ir.mat("XGS_E_GalvSteel", "#9aa1a9", kind="metal", rough=0.38, metal=0.62)
    white_pole = ir.mat("XGS_E_WhitePole", "#e9ece8", kind="paint", rough=0.32, metal=0.20)
    wood_pole = ir.mat("XGS_E_UtilPole", "#868077", kind="stone", rough=0.80)
    dark_metal = ir.mat("XGS_E_DarkMetal", "#292d32", kind="metal", rough=0.45, metal=0.45)
    sig_red = ir.mat("XGS_E_SigRed", "#cf2d26", rough=0.32, emit=0.55)
    sig_green = ir.mat("XGS_E_SigGreen", "#2ca65a", rough=0.32, emit=0.55)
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

    # 1. Curved White Streetlamps, Bus-Island Camera Pole (`F05-XL-F`), East Wall Utility Poles & Commercial 2nd St Signal Gantries!
    #    - Prominent white surveillance/lighting mast on the East bus island at `(-8273.6, -11044.8)` (`F05-XL-F` center-right!)
    cam_x, cam_y = interp_x_at_y(NB_PTS, -11044.8) + 0.5 * W_MAIN + 2.15, -11044.8
    root.cylinder((cam_x, cam_y, 0.16), (cam_x, cam_y, 8.6), 0.105, white_pole, 10, r2=0.070)
    root.beam((cam_x, cam_y, 4.35), (cam_x + 0.95, cam_y, 4.35), 0.045, 0.045, white_pole)
    root.box((cam_x + 0.98, cam_y, 4.24), (0.22, 0.18, 0.22), white_pole)

    for wy_l in range(-11018, -11520, -36):
        wy_f = float(wy_l)
        if -11112.0 <= wy_f <= -11072.0:
            continue
        ex_l = interp_x_at_y(NB_PTS, wy_f) + 0.5 * W_MAIN + (8.2 if wy_f > -11050.0 else 1.2)
        wx_l = interp_x_at_y(SB_PTS, wy_f) - 0.5 * W_MAIN - 1.1
        for px_l, arm_dx in ((ex_l, -2.1), (wx_l, 2.1)):
            root.cylinder((px_l, wy_f, 0.15), (px_l, wy_f, 10.4), 0.115, white_pole, 10, r2=0.068)
            root.beam((px_l, wy_f, 9.8), (px_l + arm_dx, wy_f, 10.65), 0.05, 0.05, white_pole)
            root.box((px_l + arm_dx * 1.06, wy_f, 10.64), (0.42, 0.18, 0.06), lamp_emit)

    # Utility poles & overhead wires along the East white-grey compound wall (`Y = -11052 .. -11080`, `F05-XL-R`!)
    u_pts = [(-8257.2, -11050.0), (-8256.4, -11064.0), (-8255.6, -11078.0), (-8232.0, -11079.2)]
    for ux, uy in u_pts:
        root.cylinder((ux, uy, 0.15), (ux, uy, 9.4), 0.11, wood_pole, 8, r2=0.08)
        root.beam((ux - 0.65, uy, 8.8), (ux + 0.65, uy, 8.8), 0.06, 0.07, dark_metal)
    for (x0, y0), (x1, y1) in zip(u_pts, u_pts[1:]):
        root.cylinder((x0, y0, 8.82), (x1, y1, 8.82), 0.018, dark_metal, 5, caps=False)

    # Traffic Signal L-Gantries & Street Name Signs at the Xingong Commercial 2nd St 4-Way Intersection (`F05-XL-R` right & `BJ11_F07_04`!)
    for gx, gy, span_dx in (
        (interp_x_at_y(SB_PTS, -11076.0) + 0.5 * W_MAIN + 1.1, -11076.0, -9.8),  # SB approach signal gantry (`F05-XL-R` right & `BJ11_F07_04`!)
        (interp_x_at_y(NB_PTS, -11108.0) - 0.5 * W_MAIN - 1.1, -11108.0, 9.8),   # NB approach signal gantry
    ):
        root.cylinder((gx, gy, 0.16), (gx, gy, 6.65), 0.145, galv_steel, 10, r2=0.115)
        root.beam((gx, gy, 6.32), (gx + span_dx, gy, 6.32), 0.14, 0.16, galv_steel)
        for frac, lmat in ((0.42, sig_green), (0.76, sig_red)):
            hx = gx + span_dx * frac
            root.box((hx, gy, 6.12), (0.36, 0.24, 0.86), dark_metal)
            root.cylinder((hx, gy - 0.13, 6.32), (hx, gy + 0.13, 6.32), 0.11, lmat, 10)

    # Blue Street-Name Signpost (`新宫商业二街`) at SW/NE intersection corners
    sn_x, sn_y = interp_x_at_y(SB_PTS, -11079.5) - 0.5 * W_MAIN - 1.2, -11079.5
    root.cylinder((sn_x, sn_y, 0.15), (sn_x, sn_y, 3.35), 0.05, galv_steel, 8)
    root.box((sn_x, sn_y, 3.12), (1.35, 0.08, 0.42), sign_blue)
    root.text_3d("新宫商业二街", (sn_x, sn_y + 0.06, 3.12), 0.18, white_pole, local_yaw=math.pi, max_width=1.22, bold=True, depth=0.015)

    # 2. Dense Evergreen Juniper/Cypress Screen along West Base of Subway Exit B Pavilion (`F05-XL-F` & `F05-XL-R`!)
    #    + Southern Central-Median Dark Pine Grove (`F05-XL-R` right-foreground median!)
    for idx_j, wy_j in enumerate((-11044.2, -11040.8, -11037.4, -11034.0, -11030.6, -11027.2)):
        evergreen_cypress(
            root.child((-8261.2, wy_j, 0.15)),
            Random(27600 + idx_j),
            bark,
            pine_mats,
            height=3.4 + 0.25 * (idx_j % 3),
            radius=1.25,
        )

    # Central median greenery: sparse whitewashed winter trees on north half (`-11004 .. -11042`) transitioning to
    # dark evergreen pine cluster (`-11046 .. -11074`) right before Commercial 2nd St, matching `F05-XL-R.png`!
    for idx_mp, wy_mp in enumerate((-11048.0, -11054.0, -11060.0, -11066.0, -11072.0)):
        mx_c = 0.5 * (interp_x_at_y(SB_PTS, wy_mp) + 6.5 + interp_x_at_y(NB_PTS, wy_mp) - 6.5)
        for dx_p in (-1.6, 1.5):
            evergreen_cypress(
                root.child((mx_c + dx_p, wy_mp + (1.8 if dx_p > 0 else 0.0), 0.19)),
                Random(27650 + idx_mp * 2 + (1 if dx_p > 0 else 0)),
                bark,
                pine_mats,
                height=4.4,
                radius=1.45,
            )

    # 3. Whitewashed Winter Deciduous Street Tree Rows (`树列` along East Station Plaza, East White-Grey Wall, Central Median & West Sidewalk!)
    east_plaza_trees = (
        (-8268.2, -11006.0),
        (-8267.4, -11016.5),
        (-8266.6, -11027.0),
        (-8265.6, -11038.0),
        (-8262.0, -11052.0),
        (-8260.4, -11064.0),
        (-8259.2, -11075.5),
        (-8248.0, -11012.0),
        (-8234.0, -11018.0),
    )
    for idx_et, (tx_e, ty_e) in enumerate(east_plaza_trees):
        root.box((tx_e, ty_e, 0.165), (1.22, 1.22, 0.04), curb_pit)
        winter_street_tree(
            root.child((tx_e, ty_e, 0.15)),
            Random(27700 + idx_et),
            bark,
            twig,
            scale=1.06,
            fine_branches=True,
            trunk_sides=14,
            lime=lime,
        )

    for idx_t, wy_t in enumerate(range(-11008, -11520, -14)):
        wy_f = float(wy_t)
        fine = wy_f >= -11130.0
        # Central median deciduous trees (north `-11008..-11038` & south of Commercial 2nd St `-11116..-11500`)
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
        # West sidewalk tree row & southern East sidewalk tree row (`wy_f <= -11116`)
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

    nb_yaw = math.atan2(88.20, -9.545)    # Exact NB lane tangent (~96.18 deg)
    sb_yaw = math.atan2(-92.56, 11.44)   # Exact SB lane tangent (~-82.95 deg)

    # 1. Lime-Green Beijing City Bus berthed alongside the East Station-Front Bus Island (`Y = -11027.0`, directly matching
    #    the left-foreground green bus in `F05-XL-F.png`, while keeping `Main`, `Offset`, `path-2` centerline & north seam clear!)
    bx_nb = interp_x_at_y(NB_PTS, -11027.0) + 4.30
    bus(root.child((bx_nb, -11027.0, 0.0), nb_yaw), m, bus_green, m["pearl"], bus_green, length=11.6)

    bx_sb = interp_x_at_y(SB_PTS, -11145.0) - 3.85
    bus(root.child((bx_sb, -11145.0, 0.0), sb_yaw), m, bus_blue, m["pearl"], bus_blue, length=11.6)

    # 2. Grounded Two-Way Sedans & SUVs (strictly clear of `Main (-8279.8,-11057)`, `Offset (-8280.7,-11049)`,
    #    `BJ11_F07_03 (-8307.4,-11010)`, `BJ11_F07_04 (-8301.9,-11055)`, and the `Y = -11000` seam!)
    fleet = (
        (interp_x_at_y(NB_PTS, -11018.0) - 3.8, -11018.0, nb_yaw, "pearl", False),
        (interp_x_at_y(NB_PTS, -11070.0) - 3.8, -11070.0, nb_yaw, "charcoal_car", True),
        (interp_x_at_y(NB_PTS, -11124.0) - 0.2, -11124.0, nb_yaw, "silver_warm", False),
        (interp_x_at_y(NB_PTS, -11162.0) - 3.8, -11162.0, nb_yaw, "pearl", False),
        (interp_x_at_y(SB_PTS, -11028.0) + 3.7, -11028.0, sb_yaw, "silver_warm", False),
        (interp_x_at_y(SB_PTS, -11082.0) - 3.7, -11082.0, sb_yaw, "pearl", False),
        (interp_x_at_y(SB_PTS, -11118.0) + 0.2, -11118.0, sb_yaw, "charcoal_car", True),
        (interp_x_at_y(SB_PTS, -11172.0) + 3.7, -11172.0, sb_yaw, "champagne", False),
        (-8242.0, -11085.5, 0.02, "pearl", False),              # Eastbound on Xingong Commercial 2nd St
        (-8338.0, -11098.5, math.pi + 0.05, "charcoal_car", False),  # Westbound on Xingong Commercial 2nd St
    )
    for wx_c, wy_c, cyaw, col, tall in fleet:
        car(root.child((wx_c, wy_c, 0.0), cyaw), m, m[col], tall=tall)

    # 3. Delivery E-Bike Rider on NB outer lane & Cyclists in the East Bus-Island Slow Channel (`F05-XL-F` foreground!)
    cycle(
        root.child((interp_x_at_y(NB_PTS, -11038.5) + 4.95, -11038.5, 0.0), nb_yaw),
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

    # Neat rows of commuters' parked e-bikes/scooters in front of Subway Exit B & under the north bicycle parking shelter (`F05-XL-F/R`!)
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

    # 4. Waiting Bus-Island Passengers & Metro Exit B Commuters (`F05-XL-F`!)
    peds = (
        (interp_x_at_y(NB_PTS, -11046.5) + 0.5 * W_MAIN + 1.55, -11046.5, 0.16, -math.pi * 0.5, "ink", "ink"),
        (interp_x_at_y(NB_PTS, -11038.0) + 0.5 * W_MAIN + 1.85, -11038.0, 0.16, math.pi, "navy_bus", "denim"),
        (interp_x_at_y(NB_PTS, -11026.0) + 0.5 * W_MAIN + 1.25, -11026.0, 0.16, math.pi, "clay", "ink"),
        (-8256.5, -11014.2, 0.15, math.pi * 0.5, "red", "denim"),
        (-8254.2, -11016.5, 0.50, -math.pi * 0.5, "ink", "denim"),
        (-8267.5, -11043.0, 0.15, math.pi * 0.5, "sage", "ink"),
        (-8311.5, -11125.0, 0.15, math.pi * 0.5, "clay", "denim"),
    )
    for pidx, (wx_p, wy_p, pz, pyaw, coat, tr) in enumerate(peds):
        pedestrian(root.child((wx_p, wy_p, pz), pyaw), m, m[coat], m[tr], index=pidx, winter=True)


def build_context(ir, root) -> None:
    """80 m preview-only margin (`preview_only=True`) outside `[-9000..-8000, -12000..-11000]`.
    Does NOT duplicate Wanda Mall (which sits north of `Y = -10967.20` and is loaded once by `beijing_bj11_join.py`)."""
    asphalt = ir.mat("XGS_Ctx_Asphalt", "#54575c", kind="asphalt", rough=0.84)
    apron = ir.mat("XGS_Ctx_Apron", "#7c7973", rough=0.85)
    plaza = ir.mat("XGS_Ctx_Plaza", "#96928a", rough=0.78)
    shed_white = ir.mat("XGS_Ctx_ShedWhite", "#ebede8", rough=0.40)

    # North 76 m preview continuation across Y = -11000.0 into F05 (`[-11000, -10924]`) for single-pack preview renders (`Main`, `Offset`)
    root.prism([(-8315.23, -11000.0), (-8302.13, -11000.0), (-8311.6, -10924.0), (-8324.7, -10924.0)], -0.05, 0.0, asphalt)
    root.prism([(-8292.51, -11000.0), (-8279.44, -11000.0), (-8287.8, -10924.0), (-8300.9, -10924.0)], -0.05, 0.0, asphalt)
    root.box((-8235.0, -10962.0, 0.07), (86.0, 74.0, 0.14), plaza)
    root.box((-8264.0, -10974.0, 1.35), (4.0, 18.0, 2.40), shed_white)
    root.box((-8310.0, -10962.0, -0.18), (240.0, 75.0, 0.32), apron)

    # South 76 m preview continuation across Y = -12000.0 (`[-12076, -12000]`) & East 76 m across X = -8000.0
    root.box((-8192.0, -12038.0, -0.025), (13.0, 76.0, 0.05), asphalt)
    root.box((-8171.5, -12038.0, -0.025), (13.0, 76.0, 0.05), asphalt)
    root.box((-7962.0, -11152.0, -0.025), (76.0, 13.0, 0.05), asphalt)
