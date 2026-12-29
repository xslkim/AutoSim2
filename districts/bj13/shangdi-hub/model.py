"""BJ13 H06 `shangdi-hub` (`[-13, 14]`, ENU bounds `[-13000, 14000, -12000, 15000]`, origin `(0,0,0)`).

BJ13 Upgrades (`BD_009 H06-SN-F/R` & `BD_008 H06-ZY-F/R`, `docs/parallel/BJ13-work.md` #4):
  1. Builds the continuous Northward Pedestrian Walking Path from Qinghe Station Hall to the North Hub Glass Elevator
     (`沿站厅往北补一段从透明候车棚到通道侧墙、围栏转角和直梯基座的步行路径`):
     - Links the Station Hall north concourse apron (`Y ≈ 14345`) via a dedicated granite-bordered & tactile-guided
       pedestrian promenade (`Z = 0.150 m`) past a **transparent glass-roofed West Square north waiting canopy (`透明候车棚`,
       `(-12804, 14384)`)** and the transparent curbside bus shelter (`(-12839, 14353)`),
     - Continues northward across the dropped-curb tactile ramps & zebra crosswalk spanning the at-grade bus channel
       entrance (`(-12881, 14450)`), wraps smoothly along the **L-turned light-grey coped concrete channel side wall
       (`通道侧墙`)** and **90-deg dark-green picket fence corner (`围栏转角`, `H06-SN-F` center-right)**, and leads directly
       onto the accessible sloped granite ramp & stone plinth of the **street-front glass vertical elevator (`直梯基座`,
       `(-12877.5, 14474.5)`)**!
  2. Physically separates the At-Grade Bus Opening & Flat Lanes from the Rising Elevated Drop-Off Ramp
     (`公交开口和平层车道与上升匝道分离`):
     - Re-anchors the northern foot of Qinghe Station's rising drop-off ramp (`上升匝道`) cleanly south of `Y = 14436`
       (`(-12860, 14424, Z = 0.18 m) -> station viaduct Z = 6.65 m`) with its own south approach throat, separated from
       the flat at-grade North Hub bus entrance & loop (`平层公交开口与车道`, `Y = 14448..14476, Z = 0.00 m`) by a raised
       granite/concrete divider island, coped retaining wall, corrugated silver W-beam guardrail, green ramp/bus split
       signpost, and dual red-circle no-pedestrian/no-cycle ramp signs (`H06-SN-F` right!).
  3. Ensures Lightboxes Never Block Station Hall Sightlines (`灯箱不封死站房视线`, verified in `Audit_H06_QH`):
     - Keeps all curbside & north-walkway waiting canopies transparent clear glass (`3` open glass bays + `0.12 m` edge-on
       slim end frame) and offsets plaza wayfinding totems clear of the `40 m` station portal & concourse sightline.
  4. Enriches Hub Distant Skyline (`BJ12/acceptance.md`: `枢纽远景仍稀疏`, verified in `BJ12_H06_01` & `Main`):
     - Adds the 13F glass-and-fin tower north-east of North Hub (`H06-SN-F` upper-right), northern Shangdi East Rd
       `7F-9F` background blocks (`H06-SN-R`), and south-east Shangdi East Rd curved overpass ramp viaduct & `7F-10F`
       urban streetwall (`H06-ZY-R`, closing the left horizon of `BJ12_H06_01` with `0.0 m^2` road cover).
"""

from __future__ import annotations

import math
from random import Random
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.storefront import display as shop_display
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian

TILE_BOX = sbox(-13000.0, 14000.0, -12000.0, 15000.0)
CORE_SAFE = sbox(-12999.85, 14000.15, -12000.15, 14999.85)
CTX_BOX = sbox(-13079.0, 13921.0, -11921.0, 15079.0)

SHICHUANG_RESERVE = Polygon([
    (-13000.0, 14000.5),
    (-12930.0, 14000.5),
    (-12902.0, 14050.0),
    (-12914.0, 14078.0),
    (-13000.0, 14050.0),
])

SD4_LINE = LineString([
    (-13057.211, 14049.503),
    (-12919.985, 14107.929),
    (-12753.292, 14186.043),
])

CHUANGYE_LINE = LineString([
    (-13045.188, 14383.074),
    (-12919.985, 14107.929),
    (-12848.000, 13994.000),
])

SD5_LINE = LineString([
    (-13045.188, 14383.074),
    (-12918.858, 14439.080),
    (-12910.148, 14442.944),
    (-12901.200, 14447.053),
])

SDE_WEST_SB = LineString([
    (-13028.794, 14702.078),
    (-12991.540, 14626.307),
    (-12948.393, 14538.534),
    (-12911.062, 14464.008),
    (-12901.200, 14447.053),
    (-12891.944, 14431.152),
    (-12860.094, 14374.402),
    (-12826.102, 14310.835),
    (-12814.762, 14289.660),
    (-12765.289, 14205.762),
    (-12753.292, 14186.043),
    (-12726.873, 14140.985),
    (-12703.964, 14105.198),
    (-12636.000, 13988.500),
])

SDE_EAST_NB = LineString([
    (-12621.000, 13988.500),
    (-12653.841, 14047.793),
    (-12685.452, 14099.902),
    (-12739.109, 14184.288),
    (-12753.685, 14206.440),
    (-12786.226, 14261.202),
    (-12836.835, 14346.499),
    (-12863.561, 14397.209),
    (-12884.319, 14435.438),
    (-12892.866, 14450.295),
    (-12903.164, 14468.205),
    (-12935.910, 14530.440),
    (-12955.831, 14570.179),
    (-12987.600, 14635.700),
    (-13008.000, 14678.000),
])

# At-grade North Transit Hub Bus Channel (`平层公交开口与车道`, `Y = 14452..14585`, strictly NORTH of the `Y = 14438..14446` divider island!)
HUB_DROPOFF_LOOP = LineString([
    (-12896.5, 14453.5),
    (-12878.5, 14457.8),
    (-12852.0, 14463.2),
    (-12798.0, 14475.5),
    (-12808.0, 14499.0),
    (-12827.0, 14540.1),
    (-12852.2, 14590.4),
    (-12915.0, 14555.0),
])

# Dedicated Rising Elevated Ramp Ground-Approach Throat (`上升匝道独立接入口`, `Y = 14414..14430`, strictly SOUTH of divider island!)
RAMP_APPROACH_THROAT = LineString([
    (-12877.0, 14422.0),
    (-12856.0, 14423.5),
])

# Continuous Northward Pedestrian Path Polyline (`站厅北口 -> 西广场北透明候车棚 -> 公交口斑马线 -> 通道侧墙 & 围栏转角 -> 直梯基座`!)
NORTH_PED_WALK_LINE = LineString([
    (-12756.0, 14352.0),
    (-12786.0, 14372.0),
    (-12818.0, 14394.0),
    (-12854.0, 14420.0),
    (-12874.5, 14438.5),
    (-12881.5, 14468.5),
    (-12878.5, 14473.5),
])


def _orient_ccw(geom):
    if geom.is_empty:
        return geom
    if isinstance(geom, Polygon):
        return orient(geom, sign=1.0)
    if isinstance(geom, MultiPolygon):
        return MultiPolygon([orient(g, sign=1.0) for g in geom.geoms if not g.is_empty])
    return geom


def _x_at_y(line: LineString, wy: float) -> float:
    pts = list(line.coords)
    if pts[0][1] > pts[-1][1]:
        pts = list(reversed(pts))
    if wy <= pts[0][1]:
        return pts[0][0]
    if wy >= pts[-1][1]:
        return pts[-1][0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 <= wy <= y1:
            t = (wy - y0) / max(1e-6, y1 - y0)
            return x0 + t * (x1 - x0)
    return pts[-1][0]


def _sde_median_x(wy: float) -> float:
    return 0.5 * (_x_at_y(SDE_WEST_SB, wy) + _x_at_y(SDE_EAST_NB, wy))


def _pose_on_polyline(line: LineString, dist_m: float, lat_left_m: float = 0.0, forward_sign: float = 1.0) -> tuple[float, float, float]:
    d = max(3.0, min(line.length - 3.0, dist_m))
    p0 = line.interpolate(d - 2.2)
    p1 = line.interpolate(d + 2.2)
    pc = line.interpolate(d)
    dx, dy = p1.x - p0.x, p1.y - p0.y
    ln = max(1e-6, math.hypot(dx, dy))
    tx, ty = dx / ln, dy / ln
    nx_left, ny_left = -ty, tx
    wx = pc.x + lat_left_m * nx_left
    wy = pc.y + lat_left_m * ny_left
    yaw = math.atan2(ty * forward_sign, tx * forward_sign)
    return wx, wy, yaw


def _emit(root, geom, z0: float, z1: float, mat: int, clip_box=TILE_BOX) -> None:
    c = _orient_ccw(geom.intersection(clip_box))
    if c.is_empty:
        return
    root.extrude_shapely(c, z0, z1, wall_mat=mat, top_mat=mat)


def _paint(root, geom, z: float, mat: int, clip_box=TILE_BOX) -> None:
    c = geom.intersection(clip_box)
    if c.is_empty:
        return
    root.paint_shapely(c, z, mat)


def Point_box(cx: float, cy: float, hx: float, hy: float, deg_ccw: float) -> Polygon:
    rad = math.radians(deg_ccw)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for sx, sy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
        pts.append((cx + sx * ca - sy * sa, cy + sx * sa + sy * ca))
    return Polygon(pts)


def _arrow(root, wx: float, wy: float, bearing_deg: float, mat: int, turn: int = 0, turn_only: bool = False) -> None:
    if not (-12995.0 <= wx <= -12005.0 and 14005.0 <= wy <= 14995.0):
        return
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx, wy, 0.0), yaw)
    z = 0.0038
    if not turn_only:
        sc.quad((-2.1, -0.14, z), (1.0, -0.14, z), (1.0, 0.14, z), (-2.1, 0.14, z), mat)
        sc.poly3d(((1.0, -0.46, z), (2.4, 0.0, z), (1.0, 0.46, z)), mat)
    else:
        sc.quad((-2.1, -0.14, z), (0.16, -0.14, z), (0.16, 0.14, z), (-2.1, 0.14, z), mat)
    if turn != 0:
        sg = 1.0 if turn > 0 else -1.0
        sc.quad((-0.4, min(0.14 * sg, 0.86 * sg), z), (0.16, min(0.14 * sg, 0.86 * sg), z),
                (0.16, max(0.14 * sg, 0.86 * sg), z), (-0.4, max(0.14 * sg, 0.86 * sg), z), mat)
        sc.poly3d(((-0.74, 0.86 * sg, z), (-0.12, 1.54 * sg, z), (0.48, 0.86 * sg, z)), mat)


def _bike_symbol(root, wx: float, wy: float, bearing_deg: float, mat: int) -> None:
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx, wy, 0.0), yaw)
    z = 0.0038
    for cx_w in (-0.58, 0.58):
        sc.cylinder((cx_w, 0.0, z - 0.001), (cx_w, 0.0, z + 0.001), 0.34, mat, 12)
    sc.quad((-0.55, -0.05, z), (0.45, 0.22, z), (0.45, 0.30, z), (-0.55, 0.03, z), mat)
    sc.quad((0.35, -0.25, z), (0.45, -0.25, z), (0.52, 0.38, z), (0.42, 0.38, z), mat)


def _white_arch_guardrail(root, pts: list[tuple[float, float]], fence_mat: int, base_mat: int, prominent_south_foot: bool = False) -> None:
    n_seg_total = len(pts) - 1
    for seg_i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 0.6:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.25)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-12998.0 <= px <= -12002.0 and 14002.0 <= py <= 14998.0):
                continue
            sc = root.child((px, py, 0.0), yaw)
            is_end_foot = prominent_south_foot and (seg_i == n_seg_total and bi == nb)
            if is_end_foot:
                sc.box((0.0, 0.0, 0.045), (0.38, 0.48, 0.09), base_mat)
                sc.box((0.0, 0.0, 0.095), (0.24, 0.32, 0.04), base_mat)
                sc.box((0.0, 0.0, 0.48), (0.085, 0.085, 0.88), fence_mat)
            else:
                sc.box((0.0, 0.0, 0.035), (0.28, 0.34, 0.07), base_mat)
                sc.box((0.0, 0.0, 0.46), (0.06, 0.06, 0.84), fence_mat)
            if bi < nb:
                sc.box((0.5 * bl, 0.0, 0.82), (bl, 0.042, 0.045), fence_mat)
                sc.box((0.5 * bl, 0.0, 0.18), (bl, 0.040, 0.040), fence_mat)
                for ka in range(6):
                    ax = 0.15 + (ka + 0.5) * ((bl - 0.30) / 6.0)
                    sc.cylinder((ax - 0.10, 0.0, 0.18), (ax - 0.10, 0.0, 0.78), 0.013, fence_mat, 6)
                    sc.cylinder((ax + 0.10, 0.0, 0.18), (ax + 0.10, 0.0, 0.78), 0.013, fence_mat, 6)
                    sc.box((ax, 0.0, 0.78), (0.22, 0.025, 0.026), fence_mat)


def _road_geometries():
    sd4_p = SD4_LINE.buffer(5.20, cap_style=2, join_style=2)
    cy_p = CHUANGYE_LINE.buffer(5.50, cap_style=2, join_style=2)
    sd5_p = SD5_LINE.buffer(5.20, cap_style=2, join_style=2)

    sde_w = SDE_WEST_SB.buffer(7.10, cap_style=2, join_style=2)
    sde_e = SDE_EAST_NB.buffer(7.10, cap_style=2, join_style=2)
    sde_center_fill = Polygon(list(SDE_WEST_SB.coords[3:12]) + list(reversed(SDE_EAST_NB.coords[3:11]))).buffer(0.2)

    # Physical Separation Island (`公交开口和平层车道与上升匝道分离岛`, `Y = 14431..14446`, `X = -12883..-12816`)
    ramp_bus_sep_island = Polygon([
        (-12881.5, 14434.5), (-12824.0, 14448.0), (-12820.0, 14456.5), (-12883.5, 14445.0),
    ])

    loop_e = HUB_DROPOFF_LOOP.buffer(4.50, cap_style=2, join_style=2).difference(ramp_bus_sep_island.buffer(0.15))
    ramp_throat = RAMP_APPROACH_THROAT.buffer(4.20, cap_style=2, join_style=2).difference(ramp_bus_sep_island.buffer(0.15))

    junc_5th_sde = Point_box(-12901.2, 14447.05, 17.5, 15.0, 25.0)
    junc_4th_sde = Point_box(-12746.5, 14185.2, 18.5, 15.5, 28.0)
    junc_4th_cy = unary_union([sd4_p, cy_p]).intersection(Point(-12919.985, 14107.929).buffer(18.0)).buffer(3.5, join_style=1).buffer(-3.5, join_style=1)

    campus_throats = unary_union([
        LineString([(-12958.0, 14192.0), (-12944.0, 14198.0)]).buffer(3.8, cap_style=2),
        LineString([(-12856.0, 14140.0), (-12848.0, 14156.0)]).buffer(3.8, cap_style=2),
        LineString([(-12798.0, 14258.0), (-12814.0, 14250.0)]).buffer(4.0, cap_style=2),
    ])

    main_arterial = unary_union([sde_w, sde_e, sde_center_fill, junc_5th_sde, junc_4th_sde])
    branch_streets = unary_union([sd4_p, cy_p, sd5_p, junc_4th_cy, loop_e, ramp_throat, campus_throats])
    road_union = unary_union([main_arterial, branch_streets])

    med_ribbon = Polygon(list(SDE_WEST_SB.coords) + list(reversed(SDE_EAST_NB.coords))).buffer(0)
    med_islands = med_ribbon.difference(road_union.buffer(0.25)).intersection(
        unary_union([sbox(-12998.0, 14472.0, -12880.0, 14675.0), sbox(-12740.0, 14002.0, -12600.0, 14165.0)])
    )
    hub_island = unary_union([
        Polygon([(-12888.0, 14468.5), (-12818.0, 14484.5), (-12845.0, 14552.0), (-12915.0, 14528.0)]),
        ramp_bus_sep_island,
    ]).difference(road_union.buffer(0.32))

    return main_arterial, branch_streets, road_union, med_islands, hub_island


def _sidewalk_union(road_union, all_islands):
    sd4_cy_core = unary_union([
        SD4_LINE.buffer(5.20, cap_style=2, join_style=2),
        CHUANGYE_LINE.buffer(5.50, cap_style=2, join_style=2),
    ]).buffer(3.5, join_style=1).buffer(-3.5, join_style=1)
    sw_list = [
        sd4_cy_core.buffer(4.00, join_style=1).difference(sd4_cy_core.buffer(0.28, join_style=1)).difference(road_union.buffer(0.02)).difference(all_islands.buffer(0.05))
    ]
    for ln_c, hw_c in (
        (SD5_LINE, 5.20),
        (SDE_WEST_SB, 7.10),
        (SDE_EAST_NB, 7.10),
        (HUB_DROPOFF_LOOP, 4.50),
    ):
        sr = ln_c.buffer(hw_c + 4.00, cap_style=2, join_style=2).difference(ln_c.buffer(hw_c + 0.28, cap_style=2, join_style=2)).difference(road_union.buffer(0.02)).difference(all_islands.buffer(0.05))
        sw_list.append(sr)
    return unary_union(sw_list)


def build_road(ir, root) -> None:
    rng = Random(60601)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SDH_R_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt_main = mat("AsphaltArterial", "#3a3d43", rough=0.84, kind="asphalt")
    asphalt_res = mat("AsphaltBranch", "#3e4147", rough=0.84, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#303338", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#35383e", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#222427", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    plaza_light = mat("WestSquareGranite", "#aba69c", rough=0.74)
    plaza_axis = mat("WestSquareAxis", "#979288", rough=0.72)
    plaza_walk = mat("NorthPedWalkPaver", "#bab4a8", rough=0.70)
    plaza_band = mat("WestSquareBand", "#7c7972", rough=0.78)
    apron_lot = mat("ApronLot", "#87847d", rough=0.83)
    courtyard_lane = mat("CourtyardLane", "#52555c", rough=0.82, kind="asphalt")
    brick_red = mat("PermeableRedBrick", "#9b6b60", rough=0.80)
    curb_granite = mat("CurbGranite", "#96938c", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)
    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
    paint_yellow = mat("YellowLine", "#daa42e", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    fence_white = mat("GuardrailWhite", "#ecefeb", rough=0.33, metal=0.18, kind="paint")
    fence_base = mat("GuardrailBase", "#25282c", rough=0.82)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    active_ground = sbox(-13000.0, 14000.0, -12380.0, 14840.0)
    _emit(root, active_ground, -0.32, -0.030, subgrade)

    main_arterial, branch_streets, road_union, med_islands, hub_island = _road_geometries()
    _emit(root, main_arterial, -0.06, 0.0, asphalt_main)
    _emit(root, branch_streets.difference(main_arterial), -0.06, 0.0, asphalt_res)

    all_islands = unary_union([med_islands, hub_island])
    _emit(root, all_islands, -0.02, 0.180, curb_granite)
    _emit(root, all_islands.buffer(-0.28), 0.16, 0.200, hedge_soil)

    curb_list, sw_list = [], []
    sd4_cy_core = unary_union([
        SD4_LINE.buffer(5.20, cap_style=2, join_style=2),
        CHUANGYE_LINE.buffer(5.50, cap_style=2, join_style=2),
    ]).buffer(3.5, join_style=1).buffer(-3.5, join_style=1)
    cr_4cy = sd4_cy_core.buffer(0.28, join_style=1).difference(road_union.buffer(0.02)).difference(all_islands.buffer(0.05))
    sr_4cy = sd4_cy_core.buffer(4.00, join_style=1).difference(sd4_cy_core.buffer(0.28, join_style=1)).difference(road_union.buffer(0.02)).difference(all_islands.buffer(0.05))
    _emit(root, cr_4cy, -0.02, 0.155, curb_granite)
    _emit(root, sr_4cy, -0.02, 0.148, brick_red)
    curb_list.append(cr_4cy)
    sw_list.append(sr_4cy)

    for ln_c, hw_c in (
        (SD5_LINE, 5.20),
        (SDE_WEST_SB, 7.10),
        (SDE_EAST_NB, 7.10),
        (HUB_DROPOFF_LOOP, 4.50),
    ):
        cr = ln_c.buffer(hw_c + 0.28, cap_style=2, join_style=2).difference(road_union.buffer(0.02)).difference(all_islands.buffer(0.05))
        sr = ln_c.buffer(hw_c + 4.00, cap_style=2, join_style=2).difference(ln_c.buffer(hw_c + 0.28, cap_style=2, join_style=2)).difference(road_union.buffer(0.02)).difference(all_islands.buffer(0.05))
        _emit(root, cr, -0.02, 0.155, curb_granite)
        _emit(root, sr, -0.02, 0.148, brick_red)
        curb_list.append(cr)
        sw_list.append(sr)

    for ln_t, off_t in ((SD5_LINE, 7.1), (SD4_LINE, 7.05), (CHUANGYE_LINE, 7.35), (SDE_WEST_SB, 8.8), (SDE_EAST_NB, 8.8)):
        for side_t in ("left", "right"):
            tl = ln_t.parallel_offset(off_t, side_t).buffer(0.18, cap_style=2).difference(road_union.buffer(0.40)).difference(all_islands.buffer(0.35))
            _emit(root, tl, 0.147, 0.153, tactile_yel)

    hub_forecourt = sbox(-12915.0, 14195.0, -12420.0, 14710.0)
    carve_out = unary_union([
        road_union.buffer(0.06),
        all_islands.buffer(0.02),
        unary_union(curb_list).buffer(0.01),
        unary_union(sw_list).buffer(0.01),
    ])
    plaza_clean = hub_forecourt.difference(carve_out)
    _emit(root, plaza_clean, -0.02, 0.145, plaza_light)

    # North Hub Glass-Elevator Forecourt Pedestrian Plaza (`直梯基座前场步行铺装`, `(-12894, 14467)..(-12865, 14494)`)
    lift_plaza = Polygon([
        (-12892.0, 14466.5), (-12870.5, 14471.0), (-12875.5, 14494.0), (-12898.0, 14485.0),
    ]).difference(road_union.buffer(0.25))
    _emit(root, lift_plaza, 0.144, 0.151, plaza_walk)

    # Continuous Northward Pedestrian Walking Path from Station Hall -> Transparent Waiting Canopy -> Channel Wall -> Fence Corner -> Glass Lift Base!
    north_walk_ribbon = NORTH_PED_WALK_LINE.buffer(2.35, cap_style=1, join_style=1).difference(road_union.buffer(0.22))
    north_walk_edges = (
        NORTH_PED_WALK_LINE.buffer(2.65, cap_style=1, join_style=1)
        .difference(NORTH_PED_WALK_LINE.buffer(2.25, cap_style=1, join_style=1))
        .difference(road_union.buffer(0.22))
    )
    north_walk_tactile = NORTH_PED_WALK_LINE.buffer(0.18, cap_style=2, join_style=1).difference(road_union.buffer(0.28))
    _paint(root, north_walk_ribbon, 0.1475, plaza_walk)
    _paint(root, north_walk_edges, 0.1480, plaza_band)
    _emit(root, north_walk_tactile, 0.1475, 0.1535, tactile_yel)

    central_axis_ln = LineString([(-12790.0, 14304.8), (-12650.0, 14382.0)])
    central_walk = central_axis_ln.buffer(15.0, cap_style=2).intersection(plaza_clean.buffer(-0.20))
    _paint(root, central_walk, 0.1462, plaza_axis)
    for sd_cw in ("left", "right"):
        _paint(root, central_axis_ln.parallel_offset(15.0, sd_cw).buffer(0.48).intersection(plaza_clean.buffer(-0.20)), 0.1468, plaza_band)

    for kg_p in range(-4, 9):
        band_ln = LineString([(-12820.0 + kg_p * 18.0, 14210.0), (-12680.0 + kg_p * 18.0, 14460.0)])
        _paint(root, band_ln.buffer(0.28).intersection(plaza_clean.buffer(-0.4)), 0.1465, plaza_band)

    _emit(root, active_ground.difference(hub_forecourt).difference(carve_out), -0.02, 0.140, apron_lot)

    in_yard_lane = LineString([(-13005.0, 14090.5), (-12948.0, 14114.8)]).buffer(2.6, cap_style=2).difference(carve_out.buffer(1.2))
    _emit(root, in_yard_lane, 0.138, 0.146, courtyard_lane)

    # Exact Geometric Midpoint White U-Arch Median Guardrail + Double Yellow Centerline (`BD_008 H06-ZY`)
    sde_mid_n = [(_sde_median_x(y), y) for y in (14432.5, 14385.8, 14328.7, 14289.5)]
    sde_mid_s = [(_sde_median_x(y), y) for y in (14273.5, 14238.0, 14203.4)]
    for idx_seg, seg_pts in enumerate((sde_mid_n, sde_mid_s)):
        seg_ln = LineString(seg_pts)
        for dy_off in (-0.18, 0.18):
            _paint(root, seg_ln.parallel_offset(abs(dy_off), "left" if dy_off > 0 else "right").buffer(0.06), 0.0036, paint_yellow)
        _white_arch_guardrail(root, seg_pts, fence_white, fence_base, prominent_south_foot=(idx_seg == 1))

    junc_mask = unary_union([
        Point_box(-12901.2, 14447.05, 18.5, 16.0, 25.0),
        Point_box(-12746.5, 14185.2, 17.5, 13.5, 28.0),
        Point_box(-12919.985, 14107.929, 14.5, 14.5, 24.5),
    ])

    for ln_m, off_m in ((SD5_LINE, 2.70), (SD4_LINE, 2.70), (CHUANGYE_LINE, 3.00)):
        for sd_m in ("left", "right"):
            _paint(root, ln_m.parallel_offset(off_m, sd_m).buffer(0.065, cap_style=2).difference(junc_mask), 0.0035, paint_white)

    sd4_north_stalls_ln = SD4_LINE.parallel_offset(3.95, "left")
    for d0_st in range(62, 118, 6):
        p_st = sd4_north_stalls_ln.interpolate(float(d0_st + 3))
        if -12997.0 <= p_st.x <= -12938.0:
            stall_box = Point_box(p_st.x, p_st.y, 2.95, 1.05, 23.06)
            _paint(root, stall_box.exterior.buffer(0.055).difference(junc_mask), 0.0036, paint_white)

    p_yel = SD4_LINE.parallel_offset(3.85, "right").interpolate(86.0)
    yel_box = Point_box(p_yel.x, p_yel.y, 5.2, 1.15, 23.06)
    _paint(root, yel_box.exterior.buffer(0.065), 0.0037, paint_yellow)
    _paint(root, LineString(list(yel_box.exterior.coords)[0:3:2]).buffer(0.055), 0.0037, paint_yellow)
    _paint(root, LineString(list(yel_box.exterior.coords)[1:4:2]).buffer(0.055), 0.0037, paint_yellow)

    bike_stall = Point_box(-12938.3, 14092.4, 1.6, 0.75, 23.06)
    _paint(root, bike_stall.exterior.buffer(0.045), 0.1495, paint_white)

    for ln_d in (CHUANGYE_LINE, SD4_LINE, SDE_EAST_NB):
        rib_d = ln_d.buffer(0.065, cap_style=2).difference(junc_mask)
        b_min_y, b_max_y = int(ln_d.bounds[1]) - 2, int(ln_d.bounds[3]) + 2
        for yd in range(max(14002, b_min_y), min(14996, b_max_y), 10):
            _paint(root, rib_d.intersection(sbox(-13000.0, float(yd), -12000.0, float(yd + 4))), 0.0035, paint_white)

    for sd_s in ("left", "right"):
        _paint(root, SDE_EAST_NB.parallel_offset(3.55, sd_s).buffer(0.07, cap_style=2).difference(junc_mask), 0.0035, paint_white)

    # `BD_008 H06-ZY-F/R`: 3 Southbound Motor Lanes + Outer West Bicycle Lane on `SDE_WEST_SB`
    sb_stop_mask = sbox(-13000.0, 14000.0, -12000.0, 14202.5)
    sb_cross_mid = sbox(-12835.0, 14275.0, -12780.0, 14288.0)
    sb_gaps = unary_union([junc_mask, sb_stop_mask, sb_cross_mid])

    sb_bike_ln = SDE_WEST_SB.parallel_offset(4.40, "right").buffer(0.075, cap_style=2).difference(sb_gaps)
    _paint(root, sb_bike_ln, 0.0036, paint_white)

    sb_approach_box = sbox(-12830.0, 14202.6, -12740.0, 14254.0)
    for lat_div, sd_div in ((1.90, "left"), (1.25, "right")):
        div_curve = SDE_WEST_SB.parallel_offset(lat_div, sd_div)
        _paint(root, div_curve.buffer(0.075, cap_style=2).intersection(sb_approach_box).difference(sb_gaps), 0.0036, paint_white)
        rib_sb = div_curve.buffer(0.068, cap_style=2).difference(sb_gaps).difference(sb_approach_box)
        for yd_sb in range(14258, 14690, 10):
            _paint(root, rib_sb.intersection(sbox(-13000.0, float(yd_sb), -12000.0, float(yd_sb + 4))), 0.0035, paint_white)

    nb_bus_ln = SDE_EAST_NB.parallel_offset(0.15, "left").buffer(0.07, cap_style=2).intersection(sbox(-13000.0, 14468.0, -12880.0, 14660.0))
    for yd_bl in range(14470, 14650, 7):
        _paint(root, nb_bus_ln.intersection(sbox(-13000.0, float(yd_bl), -12880.0, float(yd_bl + 3.5))), 0.0036, paint_yellow)
    bx_txt, by_txt, byaw_txt = _pose_on_polyline(SDE_EAST_NB, 575.0, lat_left_m=-1.80)
    bt_sc = root.child((bx_txt, by_txt, 0.004), byaw_txt - 0.5 * math.pi)
    bt_sc.text_3d("公交专用", (0.0, 0.0, 0.0), 0.72, paint_yellow, local_yaw=0.0, max_width=2.6, bold=True, depth=0.004)
    bt_sc.text_3d("17-19", (0.0, 2.4, 0.0), 0.66, paint_white, local_yaw=0.0, max_width=2.4, bold=True, depth=0.004)

    _paint(root, HUB_DROPOFF_LOOP.parallel_offset(3.6, "right").buffer(0.08, cap_style=2).difference(junc_mask), 0.0036, paint_yellow)

    # White V-chevron gore nose on asphalt marking the split between the rising ramp throat (`Y ~ 14423`) & at-grade bus portal (`Y ~ 14454`)!
    sep_gore = Polygon([(-12884.5, 14434.0), (-12879.0, 14435.0), (-12880.8, 14444.5), (-12886.2, 14442.5)]).intersection(road_union.buffer(-0.15))
    _paint(root, sep_gore.exterior.buffer(0.08), 0.0036, paint_white)

    def zebra_across(cx: float, cy: float, road_bearing_deg: float, half_w: float, count: int, with_stop: bool = True) -> None:
        yaw = 0.5 * math.pi - math.radians(road_bearing_deg)
        sc = root.child((cx, cy, 0.0), yaw)
        for kz in range(-count, count + 1):
            vy = kz * 1.05
            if abs(vy) <= half_w:
                sc.quad((-1.9, vy - 0.24, 0.0037), (1.9, vy - 0.24, 0.0037), (1.9, vy + 0.24, 0.0037), (-1.9, vy + 0.24, 0.0037), paint_white)
        if with_stop:
            sc.quad((-3.1, -half_w, 0.0037), (-2.72, -half_w, 0.0037), (-2.72, half_w, 0.0037), (-3.1, half_w, 0.0037), paint_white)

    zebra_across(-12912.5, 14441.9, 66.09, 4.6, 4)
    zebra_across(-12904.0, 14462.5, 149.2, 11.2, 10)
    zebra_across(-12889.0, 14434.5, 149.2, 11.2, 10)
    # Dedicated North-Path Pedestrian Zebra Crosswalk across the At-Grade Bus Entrance Mouth (`(-12879.5, 14456.8)`, `H06-SN-F`!)
    zebra_across(-12881.2, 14456.8, 76.5, 4.2, 4, with_stop=True)

    zebra_across(_sde_median_x(14197.5), 14197.5, 149.47, 11.8, 11, with_stop=False)
    st4_yaw = 0.5 * math.pi - math.radians(149.47)
    st4_sc = root.child((_sde_median_x(14202.6), 14202.6, 0.0), st4_yaw)
    st4_sc.quad((-0.22, -12.0, 0.0038), (0.22, -12.0, 0.0038), (0.22, -0.15, 0.0038), (-0.22, -0.15, 0.0038), paint_white)
    for vy_lr, txt_lr in ((-2.2, "礼让行人"), (-5.4, "礼让行人"), (-8.6, "礼让行人")):
        st4_sc.text_3d(txt_lr, (1.35, vy_lr, 0.004), 0.42, paint_yellow, local_yaw=-0.5 * math.pi, max_width=2.5, bold=True, depth=0.004)

    zebra_across(_sde_median_x(14281.5), 14281.5, 149.2, 12.2, 11)
    zebra_across(-12765.0, 14180.5, 246.94, 4.6, 4)
    zebra_across(-12908.0, 14113.3, 246.94, 4.6, 4)
    zebra_across(-12931.5, 14103.0, 246.94, 4.6, 4)
    zebra_across(-12925.5, 14120.2, 155.53, 4.9, 4)
    zebra_across(-12914.2, 14095.5, 155.53, 4.9, 4)

    for d_ar in (514.0, 544.0):
        ax_l, ay_l, _ = _pose_on_polyline(SDE_WEST_SB, d_ar, lat_left_m=3.35)
        ax_m, ay_m, _ = _pose_on_polyline(SDE_WEST_SB, d_ar, lat_left_m=0.32)
        ax_r, ay_r, _ = _pose_on_polyline(SDE_WEST_SB, d_ar, lat_left_m=-2.82)
        _arrow(root, ax_l, ay_l, 149.47, paint_white, turn=1, turn_only=True)
        _arrow(root, ax_m, ay_m, 149.47, paint_white, turn=0)
        _arrow(root, ax_r, ay_r, 149.47, paint_white, turn=-1, turn_only=(d_ar > 530.0))
        bx_s, by_s, _ = _pose_on_polyline(SDE_WEST_SB, d_ar + 4.0, lat_left_m=-5.75)
        _bike_symbol(root, bx_s, by_s, 149.47, paint_white)

    _arrow(root, -12966.0, 14418.2, 66.09, paint_white, turn=0)
    _arrow(root, -12932.0, 14433.2, 66.09, paint_white, turn=-1)
    _arrow(root, -12770.5, 14231.5, 329.20, paint_white, turn=0)
    _arrow(root, -12792.0, 14271.0, 329.20, paint_white, turn=0)
    _arrow(root, -12842.0, 14145.0, 246.94, paint_white, turn=0)
    _arrow(root, -12885.0, 14125.0, 246.94, paint_white, turn=0)
    _arrow(root, -12964.0, 14089.5, 246.94, paint_white, turn=0)
    _arrow(root, -12978.0, 14235.0, 155.53, paint_white, turn=0)
    _arrow(root, -12944.0, 14161.0, 155.53, paint_white, turn=-1)

    sc_m = root.child((-12985.0, 14409.8, 0.0), math.radians(90.0 - 66.09))
    worn_tracks(sc_m, 4.0, 76.0, (-1.3, 1.3), asphalt_wear, seed=60602)
    crack_seals(sc_m, ((12.0, -1.6, 52.0, -1.2), (24.0, 1.4, 66.0, 1.0)), tar_seam, seed=60603)
    iron_cover(sc_m, 46.0, -0.8, cast_iron, drain_pit)

    sc_o = root.child((-12814.76, 14289.66, 0.0), math.radians(90.0 - 149.2))
    worn_tracks(sc_o, 4.0, 110.0, (-2.8, 0.3, 3.3), asphalt_wear, seed=60604)
    iron_cover(sc_o, 56.0, -1.2, cast_iron, drain_pit)

    sc_r = root.child((-12760.0, 14182.9, 0.0), math.radians(90.0 - 246.94))
    worn_tracks(sc_r, 6.0, 225.0, (-1.3, 1.3), asphalt_wear, seed=60605)
    for _ in range(12):
        tx = rng.uniform(-12975.0, -12760.0)
        ty = 14080.0 + (tx - (-12985.0)) * 0.44
        if -12990.0 <= tx <= -12755.0 and 14075.0 <= ty <= 14445.0:
            p_cand = Point_box(tx, ty, 1.8, 0.8, 24.0)
            if road_union.contains(p_cand):
                _emit(root, p_cand, 0.0, 0.0012, asphalt_patch)


def _green_mesh_low_wall(root, pts: list[tuple[float, float]], plinth_mat: int, mesh_mat: int, post_mat: int) -> None:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 0.8:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.80)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-12999.7 <= px <= -12002.0 and 14002.0 <= py <= 14998.0):
                continue
            sc = root.child((px, py, 0.14), yaw)
            sc.box((0.0, 0.0, 0.86), (0.06, 0.06, 1.72), post_mat)
            if bi < nb and (x0 + (bi + 1) / nb * (x1 - x0)) >= -12999.7:
                sc.box((0.5 * bl, 0.0, 0.19), (bl, 0.24, 0.38), plinth_mat)
                sc.box((0.5 * bl, 0.0, 1.68), (bl, 0.04, 0.04), post_mat)
                sc.box((0.5 * bl, 0.0, 1.04), (bl, 0.03, 0.03), post_mat)
                sc.box((0.5 * bl, 0.0, 0.44), (bl, 0.04, 0.04), post_mat)
                n_w = max(5, int(round(bl / 0.24)))
                for kw in range(1, n_w):
                    xw = kw * (bl / n_w)
                    sc.cylinder((xw, 0.0, 0.42), (xw, 0.0, 1.68), 0.011, mesh_mat, 5)


def _courtyard_wall(
    root,
    pts: list[tuple[float, float]],
    pier_mat: int,
    cap_mat: int,
    rail_mat: int,
    gate_spans_m: list[tuple[float, float]] | None = None,
    gate_pier_mat: int | None = None,
) -> None:
    g_mat = gate_pier_mat if gate_pier_mat is not None else pier_mat
    cum = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 1.0:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 3.20)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            s_global = cum + t * seg
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-12999.6 <= px <= -12002.0 and 14002.0 <= py <= 14998.0):
                continue
            in_gate_interior = gate_spans_m is not None and any(g0 + 0.35 < s_global < g1 - 0.35 for g0, g1 in gate_spans_m)
            at_gate_edge = gate_spans_m is not None and any(abs(s_global - g0) <= 1.65 or abs(s_global - g1) <= 1.65 for g0, g1 in gate_spans_m)
            if not in_gate_interior:
                sc = root.child((px, py, 0.14), yaw)
                if at_gate_edge:
                    sc.box((0.0, 0.0, 1.06), (0.60, 0.60, 2.12), g_mat)
                    sc.box((0.0, 0.0, 2.16), (0.72, 0.72, 0.09), cap_mat)
                else:
                    sc.box((0.0, 0.0, 0.92), (0.42, 0.42, 1.84), pier_mat)
                    sc.box((0.0, 0.0, 1.88), (0.50, 0.50, 0.08), cap_mat)
            if bi < nb:
                s_mid = cum + (bi + 0.5) * bl
                if gate_spans_m is not None and any(g0 - 0.10 <= s_mid <= g1 + 0.10 for g0, g1 in gate_spans_m):
                    continue
                nx_p = x0 + (bi + 1) / nb * (x1 - x0)
                if nx_p >= -12999.6:
                    sc = root.child((px, py, 0.14), yaw)
                    sc.box((0.5 * bl, 0.0, 0.22), (bl, 0.26, 0.44), pier_mat)
                    sc.box((0.5 * bl, 0.0, 1.66), (bl, 0.045, 0.045), rail_mat)
                    sc.box((0.5 * bl, 0.0, 0.54), (bl, 0.045, 0.045), rail_mat)
                    n_pk = max(4, int(round(bl / 0.22)))
                    for kp in range(1, n_pk):
                        xk = kp * (bl / n_pk)
                        sc.cylinder((xk, 0.0, 0.44), (xk, 0.0, 1.72), 0.014, rail_mat, 6)
        cum += seg


def _campus_lobby_portal(root, p: dict, wx: float, wy: float, yaw_deg: float, width: float = 6.2) -> None:
    sc = root.child((wx, wy, 0.14), math.radians(yaw_deg))
    sc.box((0.0, -0.80, 0.05), (width + 1.0, 2.0, 0.10), p["cream_trim"])
    sc.box((0.0, -0.30, 1.70), (width, 0.70, 3.30), p["hub_dark"])
    sc.box((0.0, -0.95, 3.34), (width + 1.0, 2.05, 0.18), p["hub_dark"])
    sc.box((0.0, -0.95, 3.45), (width + 0.8, 1.85, 0.05), p["alu_silver"])
    for dx_p in (-0.5 * width + 0.20, 0.5 * width - 0.20):
        sc.box((dx_p, -1.70, 1.65), (0.16, 0.16, 3.30), p["hub_dark"])
    for dx_g in (-0.25 * width, 0.0, 0.25 * width):
        sc.quad((dx_g - 0.11 * width, -0.68, 0.14), (dx_g + 0.11 * width, -0.68, 0.14),
                (dx_g + 0.11 * width, -0.68, 3.05), (dx_g - 0.11 * width, -0.68, 3.05), p["shop_glass"])
    sc.box((0.0, -0.25, 2.98), (width - 0.8, 0.42, 0.08), p["interior_light"])


def _build_qinghe_station_and_west_square_hierarchy(root, p: dict) -> None:
    """Qinghe Station West Square: Deep 40m Portal-to-Concourse Hall, Unblocked Sightlines & Separated Rising Ramp!"""
    stn_yaw = math.radians(-61.23)
    stn = root.child((-12668.0, 14372.0, 0.0), stn_yaw)

    stele = stn.child((-18.0, -94.0, 0.145), 0.0)
    stele.box((0.0, 0.0, 0.30), (2.90, 1.95, 0.60), p["viaduct_pier"])
    stele.box((0.0, 0.0, 4.15), (1.58, 0.82, 7.20), p["stn_roof"])
    stele.cylinder((0.0, -0.41, 7.72), (0.0, 0.41, 7.72), 0.79, p["stn_roof"], 14)
    stele.box((-0.60, -0.43, 4.30), (0.15, 0.05, 6.40), p["hub_blue"])
    for idx_ch, ch_txt in enumerate(("清", "河", "站")):
        stele.text_3d(ch_txt, (0.10, -0.45, 6.45 - idx_ch * 0.82), 0.56, p["hub_blue"], local_yaw=0.0, max_width=1.05, bold=True, depth=0.04)

    # Slim Plaza Wayfinding Totems positioned strictly outside the `Audit_H06_QH` concourse portal cone (`灯箱不封死站房视线`!)
    for wx_wf, wy_wf, hd_txt, l1_txt, l2_txt in (
        (21.5, -112.0, "清河站西广场", "↑ 高铁进站口", "→ 地铁13号线"),
        (-22.5, -115.0, "交通导视", "← 公交枢纽", "↑ 西进站大厅"),
        (21.5, -68.0, "西进站口 60m", "↑ 售票 · 安检", "→ 地下出站厅"),
    ):
        wf = stn.child((wx_wf, wy_wf, 0.145), 0.0)
        wf.box((0.0, 0.0, 0.16), (1.08, 0.42, 0.32), p["viaduct_pier"])
        wf.box((0.0, 0.0, 1.55), (0.86, 0.18, 2.46), p["hub_dark"])
        wf.box((0.0, -0.10, 2.52), (0.84, 0.03, 0.42), p["hub_blue"])
        wf.text_3d(hd_txt, (0.0, -0.13, 2.52), 0.14, p["sign_white"], local_yaw=0.0, max_width=0.78, bold=True, depth=0.015)
        wf.text_3d(l1_txt, (0.0, -0.13, 1.95), 0.13, p["sign_white"], local_yaw=0.0, max_width=0.76, bold=True, depth=0.015)
        wf.text_3d(l2_txt, (0.0, -0.13, 1.55), 0.12, p["amber_screen"], local_yaw=0.0, max_width=0.76, bold=True, depth=0.015)

    for sx_pl in (-32.0, 32.0):
        for ky_bed in (-104.0, -78.0, -52.0):
            stn.box((sx_pl, ky_bed, 0.32), (18.0, 11.5, 0.36), p["stn_stone"])
            stn.box((sx_pl, ky_bed, 0.54), (16.8, 10.3, 0.14), p["plaza_hedge"])
    for ky_pl in (-108.0, -90.0, -72.0, -54.0, -36.0):
        for sx_lp in (-15.4, 15.4):
            stn.cylinder((sx_lp, ky_pl, 0.145), (sx_lp, ky_pl, 4.45), 0.08, p["hub_dark"], 8)
            stn.box((sx_lp - (0.38 if sx_lp > 0 else -0.38), ky_pl, 4.42), (0.82, 0.20, 0.10), p["hub_dark"])
            stn.box((sx_lp - (0.42 if sx_lp > 0 else -0.42), ky_pl, 4.35), (0.65, 0.14, 0.03), p["interior_light"])
    for kx_bl in range(-14, 15, 3):
        if abs(kx_bl) >= 3:
            stn.cylinder((float(kx_bl), -118.0, 0.145), (float(kx_bl), -118.0, 0.90), 0.12, p["stn_stone"], 10)

    g7s = stn.child((-42.0, -98.0, 0.145), 0.18)
    g7s.cylinder((-0.85, 0.0, 0.0), (-0.85, 0.0, 4.9), 0.08, p["hub_silver"], 8)
    g7s.cylinder((0.85, 0.0, 0.0), (0.85, 0.0, 4.9), 0.08, p["hub_silver"], 8)
    g7s.box((0.0, -0.05, 3.85), (2.35, 0.07, 2.45), p["hub_blue"])
    g7s.text_3d("出口", (0.0, -0.10, 4.55), 0.30, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.02)
    g7s.text_3d("↑ G7", (0.0, -0.10, 3.75), 0.38, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.02)

    for px_k, py_k, wx_k, wy_k in ((-48.0, -78.0, 9.5, 4.6), (48.0, -56.0, 5.4, 4.8)):
        ksk = stn.child((px_k, py_k, 0.145), 0.0)
        ksk.box((0.0, 0.0, 1.85), (wx_k, wy_k, 3.55), p["clear_glass"])
        ksk.box((0.0, 0.0, 3.68), (wx_k + 0.9, wy_k + 0.9, 0.22), p["hub_dark"])
        for cx_k in (-0.5 * wx_k + 0.18, 0.0, 0.5 * wx_k - 0.18):
            for cy_k in (-0.5 * wy_k + 0.18, 0.5 * wy_k - 0.18):
                ksk.box((cx_k, cy_k, 1.85), (0.18, 0.18, 3.55), p["stn_roof"])
    stn.box((72.0, -43.0, 4.65), (20.0, 9.0, 1.15), p["stn_roof"])
    stn.box((72.0, -43.0, 2.35), (17.5, 7.4, 3.60), p["hub_glass"])

    for mx_t, my_t in ((-38.0, -64.0), (58.0, -34.0)):
        stn.cylinder((mx_t, my_t, 0.145), (mx_t, my_t, 29.2), 0.40, p["hub_silver"], 12, r2=0.20)
        stn.cylinder((mx_t, my_t, 28.5), (mx_t, my_t, 29.0), 1.95, p["hub_dark"], 16)
        stn.cylinder((mx_t, my_t, 28.35), (mx_t, my_t, 28.55), 1.75, p["interior_light"], 16)

    stn.box((0.0, -20.5, 6.72), (146.0, 12.8, 1.44), p["viaduct_conc"])
    stn.box((0.0, -26.65, 7.72), (146.4, 0.68, 1.00), p["stn_stone"])
    stn.box((0.0, -26.55, 9.05), (145.0, 0.20, 1.68), p["amber_screen"])
    stn.box((0.0, -26.55, 9.94), (145.4, 0.28, 0.14), p["hub_silver"])
    for kp_v in range(-20, 21):
        stn.box((kp_v * 3.55, -26.60, 9.05), (0.13, 0.30, 1.78), p["hub_dark"])

    for kx_vp in (-68.0, -46.0, -21.4, 21.4, 46.0, 68.0):
        pw = 2.40 if abs(abs(kx_vp) - 21.4) < 1.0 else 1.60
        for vy_p in (-23.8, -17.2):
            stn.box((kx_vp, vy_p, 3.05), (pw, 1.55, 5.85), p["viaduct_pier"])
        stn.box((kx_vp, -20.5, 5.65), (pw + 0.45, 11.8, 0.76), p["viaduct_conc"])

    stn.box((0.0, -20.5, 5.96), (39.6, 12.4, 0.08), p["stn_roof"])
    for kx_lt in (-14.0, -7.0, 0.0, 7.0, 14.0):
        stn.box((kx_lt, -20.5, 5.90), (4.2, 8.6, 0.06), p["concourse_glow"])
    stn.box((0.0, -25.8, 5.52), (16.5, 0.36, 0.88), p["hub_blue"])
    stn.text_3d("清河站 · 西进站口 ↑", (0.0, -26.04, 5.52), 0.48, p["sign_white"], local_yaw=0.0, max_width=14.8, bold=True, depth=0.03)

    # Sweeping North-West & South-West Elevated Drop-Off Ramps (`公交开口和平层车道与上升匝道分离`!):
    # North ramp foot (`(-115.0, -142.0, 0.35)` -> world `(-12848, 14424)`) lands strictly SOUTH of the `Y = 14438..14446` divider island,
    # NEVER overlapping the flat at-grade North Hub bus loop (`Y = 14453..14585`)!
    n_ramp_pts = [(-68.0, -21.5, 6.65), (-88.0, -58.0, 4.70), (-104.0, -98.0, 2.55), (-115.0, -142.0, 0.32)]
    s_ramp_pts = [(68.0, -21.5, 6.65), (90.0, -33.0, 4.65), (112.0, -47.0, 2.45), (134.0, -62.5, 0.35)]
    for ramp_seq in (n_ramp_pts, s_ramp_pts):
        for idx_r, ((x0, y0, z0), (x1, y1, z1)) in enumerate(zip(ramp_seq, ramp_seq[1:])):
            stn.beam((x0, y0, z0), (x1, y1, z1), 8.6, 1.20, p["viaduct_conc"])
            stn.beam((x0, y0 - 4.1, z0 + 0.84), (x1, y1 - 4.1, z1 + 0.84), 0.44, 0.92, p["stn_stone"])
            stn.beam((x0, y0 - 4.1, z0 + 1.62), (x1, y1 - 4.1, z1 + 1.62), 0.16, 0.72, p["amber_screen"])
            stn.beam((x0, y0 + 4.15, z0 + 0.70), (x1, y1 + 4.15, z1 + 0.70), 0.14, 0.34, p["hub_silver"])
            xm, ym, zm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
            if idx_r == 0:
                stn.box((xm, ym, 0.5 * (zm - 0.3)), (1.75, 6.0, max(1.0, zm - 0.4)), p["viaduct_pier"])
            else:
                seg_l = math.hypot(x1 - x0, y1 - y0)
                r_sc = stn.child((xm, ym, 0.145), math.atan2(y1 - y0, x1 - x0))
                r_sc.box((0.0, 0.0, 0.5 * max(0.55, zm - 0.15)), (seg_l + 0.4, 8.2, max(0.55, zm - 0.15)), p["stn_stone"])
                r_sc.box((0.0, -4.15, max(0.55, zm - 0.10)), (seg_l + 0.4, 0.22, 0.18), p["stn_roof"])

    for sx_plinth in (-54.0, 54.0):
        stn.box((sx_plinth, 18.0, 3.65), (68.0, 32.0, 7.05), p["stn_stone"])

    stn.box((0.0, 14.0, 0.175), (40.0, 34.0, 0.06), p["concourse_stone"])
    stn.box((0.0, 28.8, 3.65), (40.4, 1.2, 7.00), p["concourse_stone"])
    for sx_cw in (-20.0, 20.0):
        stn.box((sx_cw, 15.5, 3.65), (0.9, 27.0, 7.00), p["concourse_stone"])
    stn.box((0.0, 16.0, 6.65), (39.6, 25.0, 0.20), p["stn_roof"])
    for kx_cl in (-14.0, -7.0, 0.0, 7.0, 14.0):
        stn.box((kx_cl, 15.5, 6.52), (3.6, 22.0, 0.08), p["concourse_glow"])
    for cy_in in (10.5, 19.5):
        for cx_in in (-11.5, 0.0, 11.5):
            stn.cylinder((cx_in, cy_in, 0.18), (cx_in, cy_in, 6.55), 0.52, p["stn_roof"], 12)
            stn.cylinder((cx_in, cy_in, 0.18), (cx_in, cy_in, 1.05), 0.56, p["hub_silver"], 12)
    stn.box((0.0, 27.8, 4.25), (18.5, 0.35, 2.35), p["hub_dark"])
    stn.box((0.0, 27.58, 4.85), (17.6, 0.08, 0.72), p["led_blue"])
    stn.text_3d("G2455  呼和浩特东  检票中", (0.0, 27.50, 4.85), 0.42, p["sign_white"], local_yaw=0.0, max_width=16.5, bold=True, depth=0.02)
    stn.box((0.0, 27.58, 3.85), (17.6, 0.08, 0.92), p["amber_screen"])
    for kx_gt in range(-12, 14, 3):
        stn.box((float(kx_gt), 8.2, 0.72), (0.32, 1.65, 1.05), p["hub_silver"])
        stn.box((float(kx_gt) + 0.18, 8.2, 0.68), (0.06, 0.95, 0.75), p["fascia_red"])
    stn.box((0.0, 3.5, 6.25), (39.6, 1.4, 0.95), p["stn_roof"])
    for kx_m in (-18.0, -13.5, -4.5, 4.5, 13.5, 18.0):
        stn.box((kx_m, 3.6, 3.00), (0.32, 0.38, 5.70), p["stn_roof"])
    for kx_gl in (-15.75, -6.75, 6.75, 15.75):
        stn.box((kx_gl, 3.6, 3.00), (4.1, 0.10, 5.65), p["clear_glass"])

    stn.box((0.0, 20.0, 16.2), (166.0, 29.0, 17.4), p["stn_glass"])
    for kz_lv in range(11):
        z_lv = 9.4 + kz_lv * 1.40
        stn.box((0.0, 5.32, z_lv), (165.6, 0.48, 0.18), p["hub_silver"])
    for kb_m in range(-3, 4):
        stn.box((kb_m * 23.5, 5.15, 16.2), (0.65, 0.75, 17.2), p["hub_dark"])

    for kb_col in range(8):
        xc = -80.5 + kb_col * 23.0
        stn.beam((xc, 2.2, 6.8), (xc, -12.6, 24.9), 1.36, 1.46, p["stn_roof"])
        stn.beam((xc, 2.2, 6.8), (xc, 5.4, 24.6), 0.90, 0.98, p["hub_silver"])
        if kb_col > 0:
            stn.beam((xc, -5.6, 16.8), (xc - 5.8, -12.2, 24.8), 0.54, 0.60, p["stn_roof"])
        if kb_col < 7:
            stn.beam((xc, -5.6, 16.8), (xc + 5.8, -12.2, 24.8), 0.54, 0.60, p["stn_roof"])

    for kz_rf in range(7):
        t_rf = kz_rf / 6.0
        z0_r = 24.65 + t_rf * 2.55
        z1_r = z0_r + 0.46
        w_flare = 172.0 + t_rf * 28.0
        y_front = -13.8 - t_rf * 3.0
        mat_r = p["stn_soffit"] if kz_rf < 4 else p["stn_roof"]
        stn.box((0.0, 0.5 * (y_front + 36.0), 0.5 * (z0_r + z1_r)), (w_flare, 36.0 - y_front, z1_r - z0_r), mat_r)
    for kb_rib in range(8):
        x_rib = -80.5 + kb_rib * 23.0
        stn.beam((x_rib, 5.2, 24.55), (x_rib, -14.2, 25.05), 0.95, 0.55, p["stn_roof"])
    stn.box((0.0, -16.7, 27.45), (201.5, 1.9, 0.74), p["stn_roof"])
    stn.beam((-85.5, -13.6, 24.65), (-100.2, -16.6, 27.45), 2.3, 0.88, p["stn_roof"])
    stn.beam((85.5, -13.6, 24.65), (100.2, -16.6, 27.45), 2.3, 0.88, p["stn_roof"])
    stn.box((0.0, 14.0, 28.8), (148.0, 32.0, 1.9), p["stn_roof"])
    stn.text_3d("清  河  站", (0.0, 4.30, 21.4), 2.55, p["fascia_red"], local_yaw=0.0, max_width=24.0, bold=True, depth=0.14)

    for sx_wing in (-122.0, 122.0):
        stn.box((sx_wing, 10.0, 9.2), (68.0, 34.0, 3.8), p["hub_silver"])
        stn.box((sx_wing, -4.0, 8.8), (66.0, 8.0, 2.6), p["hub_glass"])


def _transparent_walkway_shelter(root, p: dict, wx: float, wy: float, yaw_deg: float, length: float = 13.5) -> None:
    """See-through clear-glass pedestrian waiting canopy along the northward walking path (`透明候车棚`, `0` sightline blockage!)."""
    sc = root.child((wx, wy, 0.15), math.radians(yaw_deg))
    for kx_p in (-0.42 * length, -0.14 * length, 0.14 * length, 0.42 * length):
        sc.box((kx_p, 1.15, 1.62), (0.14, 0.14, 3.24), p["hub_dark"])
    # Transparent clear-glass roof & clear-glass back windscreen (`灯箱不封死站房视线`!)
    sc.box((0.0, 0.15, 3.28), (length, 2.65, 0.08), p["clear_glass"])
    sc.box((0.0, 1.18, 3.30), (length + 0.2, 0.18, 0.16), p["hub_dark"])
    sc.box((0.0, -1.12, 3.30), (length + 0.2, 0.16, 0.14), p["hub_silver"])
    for kx_g in (-0.28 * length, 0.0, 0.28 * length):
        sc.box((kx_g, 1.15, 1.65), (0.26 * length, 0.04, 2.35), p["clear_glass"])
    sc.box((0.0, 0.72, 0.46), (0.55 * length, 0.42, 0.06), p["hub_silver"])
    for kx_b in (-0.22 * length, 0.0, 0.22 * length):
        sc.box((kx_b, 0.72, 0.23), (0.08, 0.34, 0.44), p["hub_dark"])


def _build_north_qinghe_transit_hub(root, p: dict) -> None:
    """North Qinghe Transit Hub (`BD_009 H06-SN-F/R`): North Walking Path -> Channel Wall -> Fence Corner -> Glass Lift Base!"""
    # 0. Transparent Passenger Waiting Canopy along the West Square North Walking Path (`透明候车棚`, `(-12804.0, 14384.0)`)
    _transparent_walkway_shelter(root, p, -12804.0, 14384.0, 145.5, length=14.0)

    # 1. Multi-Story Crisp White Modular Hub Building (`白墙`, `Y = 14485..14595`)
    hub_white_pts = [
        (-12905.78, 14580.06), (-12902.50, 14568.00), (-12883.00, 14526.00), (-12867.50, 14494.50),
        (-12848.00, 14487.50), (-12818.00, 14485.00), (-12764.00, 14502.00), (-12776.00, 14558.00),
        (-12862.26, 14595.56),
    ]
    hub_poly = Polygon(hub_white_pts)
    _emit(root, hub_poly, 0.145, 1.25, p["stn_stone"], CORE_SAFE)
    for z0_w, zh_w in ((1.25, 2.25), (4.85, 2.15), (8.25, 1.95)):
        _emit(root, hub_poly, z0_w - 0.85 if z0_w > 2.0 else 1.15, z0_w, p["white_wall"], CORE_SAFE)
        _emit(root, hub_poly.buffer(-0.28), z0_w, z0_w + zh_w, p["office_glass"], CORE_SAFE)
        _emit(root, hub_poly, z0_w + zh_w, z0_w + zh_w + 1.15, p["white_wall"], CORE_SAFE)
    _emit(root, hub_poly.buffer(0.35), 11.35, 11.95, p["stn_roof"], CORE_SAFE)

    hs_yaw = math.atan2(14487.50 - 14526.00, -12848.00 - (-12883.00))
    hs = root.child((-12868.5, 14502.5, 0.145), hs_yaw)
    hs.text_3d("清河交通枢纽", (0.0, -0.35, 9.55), 0.72, p["hub_dark"], local_yaw=0.0, max_width=14.0, bold=True, depth=0.05)
    hs.text_3d("Qinghe Transport Hub", (0.0, -0.35, 8.65), 0.34, p["hub_dark"], local_yaw=0.0, max_width=14.0, bold=False, depth=0.03)

    # 2. Street-Front Glass Vertical Elevator & Stepped Stone Plinth Base (`直梯基座`, `(-12877.5, 14474.5)`, `H06-SN-F/R`!)
    el_yaw = math.radians(-148.5)
    elev = root.child((-12877.5, 14474.5, 0.145), el_yaw)
    # Articulated stone plinth base (`直梯基座`) + tactile threshold + dual-side stainless handrails linking the walking path!
    elev.box((0.0, 0.0, 0.22), (5.20, 5.20, 0.44), p["stn_stone"])
    elev.box((0.0, 0.0, 0.46), (4.60, 4.60, 0.10), p["stn_roof"])
    elev.box((0.0, 0.0, 5.25), (3.65, 3.65, 9.55), p["clear_glass"])
    elev.box((0.0, 0.0, 10.15), (4.20, 4.20, 0.30), p["stn_roof"])
    for sx_e in (-1.82, 1.82):
        for sy_e in (-1.82, 1.82):
            elev.box((sx_e, sy_e, 5.25), (0.24, 0.24, 9.60), p["stn_roof"])
    for ze_r in (3.45, 6.65, 9.85):
        elev.box((0.0, 0.0, ze_r), (3.82, 3.82, 0.18), p["stn_roof"])
    elev.box((0.0, 0.35, 1.75), (2.15, 2.05, 2.55), p["hub_silver"])
    # Accessible sloped granite ramp & stainless handrails connecting the north pedestrian walkway directly onto `直梯基座`!
    elev.beam((-3.6, -2.1, 0.03), (-0.4, -2.1, 0.44), 1.90, 0.20, p["stn_stone"])
    for uy_r in (-2.98, -1.22):
        elev.beam((-3.6, uy_r, 0.94), (-0.3, uy_r, 1.28), 0.05, 0.05, p["hub_silver"])
        for xr_p in (-3.4, -2.4, -1.4, -0.4):
            elev.cylinder((xr_p, uy_r, 0.08), (xr_p, uy_r, 1.08), 0.024, p["hub_silver"], 6)

    # 3. L-Turned Light-Grey Coped Concrete Channel Side Wall (`通道侧墙`) & 90-deg Dark-Green Fence Corner (`围栏转角`, `H06-SN-F`!)
    #    - `n_chan_wall` turns a crisp 90-deg L-corner from `(-12874.2, 14472.2)` southward to `(-12871.8, 14467.8)` then east to `(-12819.0, 14480.5)`,
    #      framing the planted earth terrace right beside the pedestrian walkway into the glass elevator base (`H06-SN-F` center!)
    n_chan_wall = LineString([
        (-12874.5, 14473.2), (-12872.2, 14468.2), (-12848.0, 14474.2), (-12819.0, 14481.2),
    ]).buffer(0.28, cap_style=2, join_style=2)
    _emit(root, n_chan_wall, 0.145, 1.48, p["viaduct_conc"], CORE_SAFE)
    _emit(root, n_chan_wall.buffer(0.07), 1.48, 1.60, p["stn_roof"], CORE_SAFE)

    #    - 90-deg Dark-Green Picket Fence Corner (`围栏转角`, `H06-SN-F` right of the concrete channel wall!)
    #      Wraps cleanly around the terrace corner `(-12876.2, 14464.6) -> (-12867.5, 14466.8) -> (-12870.2, 14473.8)`!
    _green_mesh_low_wall(
        root,
        [(-12877.8, 14464.2), (-12867.5, 14466.6), (-12870.2, 14473.8)],
        p["stn_stone"],
        p["green_mesh"],
        p["green_post"],
    )

    # 4. Physical Divider Wall & W-Beam Corrugated Guardrail Separating At-Grade Bus Portal from Rising Ramp (`公交开口和平层车道与上升匝道分离`!)
    s_chan_wall = LineString([(-12880.5, 14443.8), (-12852.0, 14450.5), (-12821.0, 14457.5)]).buffer(0.32, cap_style=2)
    _emit(root, s_chan_wall, 0.145, 1.54, p["viaduct_conc"], CORE_SAFE)
    _emit(root, s_chan_wall.buffer(0.07), 1.54, 1.66, p["stn_roof"], CORE_SAFE)

    # Corrugated silver W-beam steel guardrail along the south edge of the separation island facing the rising ramp throat (`H06-SN-F` far right!)
    w_guard_pts = [(-12880.0, 14435.5), (-12862.0, 14439.5), (-12836.0, 14445.5)]
    for (gx0, gy0), (gx1, gy1) in zip(w_guard_pts, w_guard_pts[1:]):
        g_len = math.hypot(gx1 - gx0, gy1 - gy0)
        g_yaw = math.atan2(gy1 - gy0, gx1 - gx0)
        g_sc = root.child((gx0, gy0, 0.16), g_yaw)
        g_sc.beam((0.0, 0.0, 0.58), (g_len, 0.0, 0.58), 0.12, 0.32, p["hub_silver"])
        for kp_g in range(int(round(g_len / 2.2)) + 1):
            xp_g = min(g_len, kp_g * 2.2)
            g_sc.cylinder((xp_g, 0.10, 0.0), (xp_g, 0.10, 0.76), 0.06, p["hub_silver"], 8)

    # 5. Covered At-Grade Bus Waiting & Dispatch Canopy (`有顶公交候车棚`, `Z = 4.95..5.45 m`)
    bus_canopy = Polygon([
        (-12869.0, 14471.5), (-12817.0, 14483.0), (-12824.0, 14506.0), (-12875.0, 14492.5),
    ])
    _emit(root, bus_canopy, 4.95, 5.18, p["stn_roof"], CORE_SAFE)
    _emit(root, bus_canopy.buffer(0.18), 5.18, 5.45, p["hub_dark"], CORE_SAFE)
    for cx_p, cy_p in (
        (-12866.0, 14474.0), (-12850.0, 14477.6), (-12834.0, 14481.2), (-12820.0, 14484.4),
        (-12871.0, 14489.2), (-12854.0, 14493.8), (-12837.0, 14498.2),
    ):
        root.cylinder((cx_p, cy_p, 0.18), (cx_p, cy_p, 4.98), 0.18, p["stn_roof"], 10)


def _build_hub_distant_skyline_and_south_overpass(root, p: dict, bldg_keepout) -> None:
    """Enrich sparse northern & southern hub horizon (`BJ12/acceptance.md`: `枢纽远景仍稀疏`, verified in `H06-SN` & `H06-ZY`!)."""
    # 1. Iconic 13F Glass-and-Fin High-Rise Tower behind North Transit Hub (`H06-SN-F` upper-right `(-12748, 14598)`, `Z = 43 m`!)
    ne_tower = Point_box(-12748.0, 14598.0, 18.0, 13.5, 25.0).difference(bldg_keepout)
    _emit(root, ne_tower, 0.14, 4.5, p["stn_stone"], CORE_SAFE)
    for fi_t in range(11):
        z0_t = 4.5 + fi_t * 3.45
        _emit(root, ne_tower, z0_t, z0_t + 0.75, p["alu_silver"], CORE_SAFE)
        _emit(root, ne_tower.buffer(-0.22), z0_t + 0.75, z0_t + 3.25, p["hub_glass"], CORE_SAFE)
        _emit(root, ne_tower, z0_t + 3.25, z0_t + 3.45, p["stn_roof"], CORE_SAFE)
    root.cylinder((-12742.0, 14596.0, 42.5), (-12742.0, 14596.0, 49.5), 0.32, p["hub_silver"], 8, r2=0.10)

    # 2. Sweeping Concrete Southern Overpass Ramp Viaduct east of Shangdi East Rd south of 4th St (`H06-ZY-R` center & `BJ12_H06_01` left!)
    #    Strictly east (`>= 9.5 m`) of `SDE_EAST_NB` so `0.000 m^2` road cover on `road_union`!
    s_ov_pts = [(-12702.0, 14138.0, 5.8), (-12668.0, 14154.0, 6.8), (-12622.0, 14170.0, 7.2), (-12575.0, 14180.0, 7.2)]
    for (x0, y0, z0), (x1, y1, z1) in zip(s_ov_pts, s_ov_pts[1:]):
        root.beam((x0, y0, z0), (x1, y1, z1), 8.2, 1.25, p["viaduct_conc"])
        root.beam((x0, y0 + 3.9, z0 + 0.85), (x1, y1 + 3.9, z1 + 0.85), 0.40, 0.90, p["stn_stone"])
        xm, ym, zm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        root.cylinder((xm, ym, 0.14), (xm, ym, zm - 0.6), 0.78, p["viaduct_pier"], 12)

    # 3. Additional North-Corridor (`H06-SN-R`) & South-East (`BJ12_H06_01` left horizon) R&D / Residential Blocks
    far_blocks = [
        ([(-12976.0, 14566.0), (-12948.0, 14580.0), (-12972.0, 14632.0), (-12998.0, 14618.0)], 26.5, 8, "campus_beige"),
        ([(-12942.0, 14628.0), (-12892.0, 14650.0), (-12914.0, 14698.0), (-12964.0, 14676.0)], 31.0, 9, "white_wall"),
        ([(-12878.0, 14636.0), (-12824.0, 14660.0), (-12844.0, 14706.0), (-12898.0, 14682.0)], 28.0, 8, "campus_grey"),
        ([(-12676.0, 14098.0), (-12632.0, 14118.0), (-12648.0, 14148.0), (-12692.0, 14128.0)], 28.5, 8, "campus_beige"),
        ([(-12646.0, 14038.0), (-12598.0, 14060.0), (-12616.0, 14098.0), (-12664.0, 14076.0)], 34.0, 10, "campus_grey"),
    ]
    for pts_f, zh_f, nfl_f, ck_f in far_blocks:
        pf = Polygon(pts_f).difference(bldg_keepout)
        if pf.is_empty:
            continue
        _emit(root, pf, 0.14, 3.8, p["stn_stone"], CORE_SAFE)
        fh_f = (zh_f - 3.8) / max(1, nfl_f - 1)
        for fi in range(max(1, nfl_f - 1)):
            zf = 3.8 + fi * fh_f
            _emit(root, pf, zf, zf + 1.1, p[ck_f], CORE_SAFE)
            _emit(root, pf.buffer(-0.20), zf + 1.1, zf + fh_f - 0.20, p["office_glass"], CORE_SAFE)
            _emit(root, pf, zf + fh_f - 0.20, zf + fh_f, p["cream_trim"], CORE_SAFE)
        _emit(root, pf.buffer(0.14), zh_f, zh_f + 0.60, p["cream_trim"], CORE_SAFE)

    # West-curb low coped campus perimeter wall & iron fence behind the shared-bike row (`H06-ZY-F` left & `BJ12_H06_01` right!)
    w_sde_wall = [
        _pose_on_polyline(SDE_WEST_SB, d_w, lat_left_m=-11.25)[:2]
        for d_w in (485.0, 512.0, 542.0)
    ]
    _courtyard_wall(root, w_sde_wall, p["white_wall"], p["stn_roof"], p["iron_fence"])


def build_blocks(ir, root) -> None:
    """Qinghe Station Deep Concourse Portal, `H06-SN` North Walking Path & Hub, & Enriched Distant Skyline."""
    p = {
        "hub_silver": ir.mat("SDH_B_HubSilver", "#cfd5dc", kind="metal", rough=0.34, metal=0.45),
        "hub_dark": ir.mat("SDH_B_HubDark", "#323840", kind="metal", rough=0.42, metal=0.42),
        "hub_glass": ir.mat("SDH_B_HubGlass", "#2f485b", kind="facade_glass", rough=0.08, metal=0.22),
        "clear_glass": ir.mat("SDH_B_ClearGlass", "#7a98a8", kind="glass", rough=0.06),
        "hub_blue": ir.mat("SDH_B_HubBlue", "#1c5aa6", kind="paint", rough=0.36),
        "led_blue": ir.mat("SDH_B_LedBlue", "#1e66c8", rough=0.28, emit=0.85),
        "stn_roof": ir.mat("SDH_B_StationRoof", "#eaedf0", kind="metal", rough=0.30, metal=0.32),
        "stn_soffit": ir.mat("SDH_B_StationWoodSoffit", "#b68759", rough=0.60),
        "stn_stone": ir.mat("SDH_B_StationStone", "#c6c1b7", rough=0.68),
        "concourse_stone": ir.mat("SDH_B_ConcourseWarmStone", "#dad4c8", rough=0.58, emit=0.18),
        "concourse_glow": ir.mat("SDH_B_ConcourseGlow", "#fbf2dc", rough=0.25, emit=0.92),
        "plaza_hedge": ir.mat("SDH_B_PlazaHedge", "#36482b", kind="leaf", rough=0.82),
        "stn_glass": ir.mat("SDH_B_StationGlass", "#2b3e4e", kind="facade_glass", rough=0.09, metal=0.20),
        "viaduct_conc": ir.mat("SDH_B_ViaductConc", "#94928b", rough=0.74),
        "viaduct_pier": ir.mat("SDH_B_ViaductPier", "#838079", rough=0.78),
        "amber_screen": ir.mat("SDH_B_AmberScreen", "#d5b24a", kind="glass", rough=0.18, metal=0.10),
        "white_wall": ir.mat("SDH_B_WhiteWall", "#eceee9", rough=0.58),
        "alu_silver": ir.mat("SDH_B_AluSilver", "#bfc5cc", kind="metal", rough=0.38, metal=0.32),
        "campus_terra": ir.mat("SDH_B_CampusTerra", "#a66452", rough=0.72),
        "campus_beige": ir.mat("SDH_B_CampusBeige", "#b4aa9a", rough=0.70),
        "campus_grey": ir.mat("SDH_B_CampusGrey", "#92969b", rough=0.68),
        "tan_band": ir.mat("SDH_B_TanBand", "#9e7758", rough=0.75),
        "cream_trim": ir.mat("SDH_B_CreamTrim", "#d8d1c3", rough=0.66),
        "office_glass": ir.mat("SDH_B_OfficeGlass", "#30424c", kind="facade_glass", rough=0.09, metal=0.15),
        "shop_glass": ir.mat("SDH_B_ShopGlass", "#364b53", kind="glass", rough=0.08),
        "sign_white": ir.mat("SDH_B_SignWhite", "#f3f2ec", rough=0.34, emit=0.32),
        "fascia_red": ir.mat("SDH_B_FasciaRed", "#bd2b22", kind="paint", rough=0.38, emit=0.25),
        "iron_fence": ir.mat("SDH_B_IronFence", "#35393e", kind="metal", rough=0.42, metal=0.52),
        "green_mesh": ir.mat("SDH_B_GreenWireMesh", "#2b4d3b", kind="metal", rough=0.48, metal=0.35),
        "green_post": ir.mat("SDH_B_GreenFencePost", "#234031", kind="metal", rough=0.44, metal=0.42),
        "gate_granite": ir.mat("SDH_B_GateGranite", "#1f2328", rough=0.40),
        "interior_wall": ir.mat("SDH_B_InteriorWall", "#363430", rough=0.82),
        "interior_light": ir.mat("SDH_B_InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat("SDH_B_Shelf", "#c4baa6", rough=0.66),
    }

    _build_qinghe_station_and_west_square_hierarchy(root, p)
    _build_north_qinghe_transit_hub(root, p)

    x_seam_clip = sbox(-13000.0, 14000.15, -12000.15, 14999.85)
    _, _, road_union, med_islands, hub_island = _road_geometries()
    bldg_keepout = unary_union([road_union.buffer(3.90), med_islands, hub_island, SHICHUANG_RESERVE.buffer(1.5)])

    _build_hub_distant_skyline_and_south_overpass(root, p, bldg_keepout)

    w915_full = Polygon([
        (-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02), (-13017.17, 14096.14),
        (-12945.00, 14127.50), (-12957.00, 14153.50), (-12996.79, 14133.77), (-13011.91, 14168.65),
    ])
    nw_east_white = w915_full.intersection(sbox(-12982.0, 14090.0, -12935.0, 14175.0))
    nw_west_grey = w915_full.intersection(sbox(-13080.0, 14090.0, -12982.0, 14175.0))

    _emit(root, nw_east_white, 0.14, 1.05, p["white_wall"], x_seam_clip)
    _emit(root, nw_east_white.buffer(-0.18), 1.05, 2.95, p["office_glass"], x_seam_clip)
    _emit(root, nw_east_white, 2.95, 3.60, p["white_wall"], x_seam_clip)
    fh_nw = (19.5 - 3.6) / 4.0
    for fi_w in range(4):
        zfw = 3.60 + fi_w * fh_nw
        _emit(root, nw_east_white, zfw, zfw + 1.10, p["white_wall"], x_seam_clip)
        _emit(root, nw_east_white.buffer(-0.18), zfw + 1.10, zfw + fh_nw - 0.20, p["office_glass"], x_seam_clip)
        _emit(root, nw_east_white, zfw + fh_nw - 0.20, zfw + fh_nw, p["white_wall"], x_seam_clip)
    _emit(root, nw_east_white.buffer(0.12), 19.5, 20.10, p["cream_trim"], CORE_SAFE)

    _emit(root, nw_west_grey, 0.14, 1.10, p["alu_silver"], x_seam_clip)
    _emit(root, nw_west_grey.buffer(-0.18), 1.10, 3.00, p["office_glass"], x_seam_clip)
    _emit(root, nw_west_grey, 3.00, 4.15, p["hub_dark"], x_seam_clip)
    for fi_g in range(3):
        zfg = 4.15 + fi_g * 3.60
        _emit(root, nw_west_grey, zfg, zfg + 1.15, p["alu_silver"], x_seam_clip)
        _emit(root, nw_west_grey.buffer(-0.18), zfg + 1.15, zfg + 3.05, p["office_glass"], x_seam_clip)
        _emit(root, nw_west_grey, zfg + 3.05, zfg + 3.60, p["alu_silver"], x_seam_clip)
    _emit(root, nw_west_grey.buffer(-0.22), 14.95, 17.35, p["stn_glass"], x_seam_clip)
    _emit(root, nw_west_grey, 17.35, 17.65, p["alu_silver"], x_seam_clip)

    s_edge_yaw = math.atan2(14127.50 - 14096.14, -12945.00 - (-13017.17))
    s_fac = root.child((-13000.0, 14103.60, 0.14), s_edge_yaw)
    for ks_m in range(5, 13):
        s_fac.box((ks_m * 4.6, 0.12, 9.6), (0.85, 0.28, 19.1), p["white_wall"])
    e_edge_yaw = math.atan2(14153.50 - 14127.50, -12957.00 - (-12945.00))
    e_fac = root.child((-12945.00, 14127.50, 0.14), e_edge_yaw)
    for ke_m in range(1, 6):
        e_fac.box((ke_m * 4.6, 0.12, 9.6), (0.85, 0.28, 19.1), p["white_wall"])

    porch = root.child((-12961.5, 14119.2, 0.14), s_edge_yaw)
    porch.box((0.0, -1.8, 1.95), (9.6, 4.2, 3.85), p["hub_glass"])
    porch.box((0.0, -1.8, 3.96), (10.3, 4.6, 0.24), p["hub_dark"])
    for px_p in (-4.6, -1.5, 1.5, 4.6):
        porch.box((px_p, -3.95, 1.95), (0.18, 0.18, 3.85), p["hub_dark"])

    gate_ksk = root.child((-12954.2, 14104.5, 0.14), s_edge_yaw)
    gate_ksk.box((0.0, 0.0, 1.35), (2.6, 2.2, 2.65), p["hub_glass"])
    gate_ksk.box((0.0, 0.0, 2.75), (3.2, 2.7, 0.22), p["hub_dark"])
    gate_ksk.beam((-1.5, 0.0, 2.86), (0.0, 0.0, 3.35), 2.7, 0.16, p["hub_dark"])
    gate_ksk.beam((1.5, 0.0, 2.86), (0.0, 0.0, 3.35), 2.7, 0.16, p["hub_dark"])

    se_alu_poly = Polygon([(-12902.0, 14084.5), (-12891.5, 14061.5), (-12832.0, 14088.0), (-12842.5, 14111.5)])
    _emit(root, se_alu_poly, 0.14, 1.10, p["alu_silver"], CORE_SAFE)
    for fi_a in range(4):
        zfa = 1.10 + fi_a * 3.80
        _emit(root, se_alu_poly.buffer(-0.18), zfa, zfa + 1.95, p["office_glass"], CORE_SAFE)
        _emit(root, se_alu_poly, zfa + 1.95, zfa + 3.80, p["hub_dark"] if fi_a == 0 else p["alu_silver"], CORE_SAFE)
    _emit(root, se_alu_poly.buffer(0.15), 16.3, 16.85, p["hub_dark"], CORE_SAFE)
    atr = Point_box(-12898.5, 14083.5, 4.8, 4.6, 24.5)
    _emit(root, atr, 0.14, 16.6, p["stn_glass"], CORE_SAFE)
    _campus_lobby_portal(root, p, -12872.0, 14098.2, 113.1, width=6.0)

    _green_mesh_low_wall(
        root,
        [(-12999.7, 14084.3), (-12972.0, 14096.2)],
        p["stn_stone"],
        p["green_mesh"],
        p["green_post"],
    )
    _courtyard_wall(
        root,
        [(-12972.0, 14096.2), (-12933.5, 14113.2), (-12948.5, 14147.0)],
        p["stn_stone"],
        p["cream_trim"],
        p["iron_fence"],
        gate_spans_m=[(18.0, 20.8)],
        gate_pier_mat=p["stn_stone"],
    )
    _courtyard_wall(
        root,
        [(-12906.0, 14090.2), (-12842.0, 14118.2)],
        p["stn_stone"],
        p["cream_trim"],
        p["iron_fence"],
    )
    _courtyard_wall(
        root,
        [(-12998.0, 14062.0), (-12933.5, 14090.2), (-12918.0, 14056.5)],
        p["stn_stone"],
        p["cream_trim"],
        p["iron_fence"],
        gate_spans_m=[(20.0, 27.5)],
        gate_pier_mat=p["gate_granite"],
    )

    osm_blocks = [
        ([(-13005.21, 14372.73), (-12995.75, 14351.62), (-12966.96, 14289.50), (-12904.85, 14318.05),
          (-12883.13, 14328.03), (-12913.37, 14390.74), (-12922.53, 14410.58)], 28.8, 8, "campus_terra"),
        ([(-13038.0, 14416.0), (-13029.0, 14397.5), (-12980.0, 14419.5), (-12989.0, 14438.5)], 22.4, 6, "campus_beige"),
        ([(-12972.0, 14424.0), (-12926.0, 14444.5), (-12944.0, 14484.0), (-12990.0, 14463.5)], 22.4, 6, "campus_grey"),
        ([(-13128.9, 14640.1), (-13059.7, 14485.6), (-13032.9, 14482.7), (-12980.5, 14498.4), (-13048.0, 14656.0)], 29.0, 8, "campus_grey"),
        ([(-13037.3, 14201.9), (-13029.8, 14184.2), (-12997.3, 14198.7), (-13005.7, 14216.1)], 21.5, 6, "campus_terra"),
        ([(-12904.9, 14318.1), (-12885.4, 14277.6), (-12862.7, 14286.8), (-12883.1, 14328.0)], 22.0, 6, "campus_beige"),
        ([(-12951.8, 14249.1), (-12943.5, 14227.8), (-12851.5, 14265.6), (-12860.0, 14286.6)], 24.5, 7, "campus_grey"),
        ([(-12896.7, 14222.2), (-12885.0, 14203.7), (-12818.0, 14232.0), (-12828.0, 14251.0)], 24.5, 7, "campus_terra"),
        ([(-12944.3, 14201.2), (-12934.4, 14178.4), (-12906.3, 14190.6), (-12917.3, 14213.3)], 21.0, 6, "white_wall"),
        ([(-12895.6, 14167.5), (-12887.6, 14150.0), (-12847.9, 14168.7), (-12856.1, 14186.2)], 25.0, 7, "campus_beige"),
        ([(-12819.2, 14127.9), (-12811.6, 14111.5), (-12762.1, 14131.2), (-12775.1, 14154.7)], 22.0, 6, "campus_grey"),
        ([(-12831.8, 14051.8), (-12821.3, 14028.5), (-12730.1, 14069.4), (-12740.6, 14092.7)], 20.2, 5, "campus_terra"),
    ]
    for pts, z_h, n_fl, col_k in osm_blocks:
        poly = Polygon(pts).difference(bldg_keepout)
        if poly.is_empty:
            continue
        base_m = p["white_wall"] if col_k == "white_wall" else p["tan_band"]
        _emit(root, poly, 0.14, 1.05, base_m, x_seam_clip)
        _emit(root, poly.buffer(-0.18), 1.05, 2.95, p["office_glass"], x_seam_clip)
        _emit(root, poly, 2.95, 3.60, base_m, x_seam_clip)
        fh_b = (z_h - 3.6) / max(1, n_fl - 1)
        for fi in range(max(1, n_fl - 1)):
            zf = 3.6 + fi * fh_b
            _emit(root, poly, zf, zf + 1.1, p[col_k], x_seam_clip)
            _emit(root, poly.buffer(-0.18), zf + 1.1, zf + fh_b - 0.2, p["office_glass"], x_seam_clip)
            _emit(root, poly, zf + fh_b - 0.2, zf + fh_b, p["cream_trim"], x_seam_clip)
        _emit(root, poly.buffer(0.12), z_h, z_h + 0.65, p["cream_trim"], CORE_SAFE)

    _campus_lobby_portal(root, p, -12980.5, 14319.5, -155.5, width=6.2)
    _campus_lobby_portal(root, p, -12938.5, 14190.2, -155.5, width=5.6)
    _campus_lobby_portal(root, p, -12868.5, 14159.5, 23.1, width=6.0)

    c_yaw = math.radians(90.0 - 246.94)
    cb = root.child((-12804.0, 14191.5, 0.14), c_yaw)
    cb.box((0.0, -7.2, 2.15), (32.0, 8.8, 4.30), p["interior_wall"])
    for fi_c in range(5):
        zfc = 4.30 + fi_c * 3.4
        cb.box((0.0, -5.6, zfc + 0.55), (32.2, 12.2, 1.10), p["campus_beige"])
        cb.box((0.0, -5.6, zfc + 2.10), (31.6, 11.7, 2.00), p["office_glass"])
        cb.box((0.0, -5.6, zfc + 3.25), (32.4, 12.4, 0.30), p["cream_trim"])
    cb_shop = root.child((-12804.0, 14186.2, 0.14), c_yaw + math.pi)
    cb_shop.quad((-14.5, 0.28, 0.22), (14.5, 0.28, 0.22), (14.5, 0.28, 3.55), (-14.5, 0.28, 3.55), p["shop_glass"])
    cb_shop.box((0.0, -0.04, 3.92), (30.5, 0.34, 0.78), p["fascia_red"])
    cb_shop.text_3d("上地东路商务便利 · 咖啡简餐", (0.0, -0.24, 3.92), 0.36, p["sign_white"], local_yaw=0.0, max_width=26.0, bold=True, depth=0.03)
    cb_shop.box((0.0, 1.85, 4.10), (28.0, 2.8, 0.10), p["interior_light"])
    tones = [p["fascia_red"], p["hub_blue"], p["cream_trim"]]
    for idx_s, sx_s in enumerate((-6.5, 6.5), start=1):
        shop_display(cb_shop.child((sx_s, 0.55, 0.02), 0.0), 3.60, idx_s, p["cream_trim"], p["interior_light"], p["shelf"], tones, clear_depth=2.15)


def _hub_guide_sign(root, galv: int, blue: int, white: int, wx: float, wy: float, face_bearing_deg: float, line1: str, line2: str) -> None:
    """Blue overhead traffic guide sign with face correctly oriented toward `face_bearing_deg` + ribbed aluminum back!"""
    yaw = 0.5 * math.pi - math.radians(face_bearing_deg)
    sc = root.child((wx, wy, 0.15), yaw)
    sc.cylinder((0.0, -1.35, 0.0), (0.0, -1.35, 5.2), 0.09, galv, 10)
    sc.cylinder((0.0, 1.35, 0.0), (0.0, 1.35, 5.2), 0.09, galv, 10)
    sc.box((0.0, 0.0, 4.25), (0.06, 3.5, 1.85), galv)
    for zb_c in (3.65, 4.25, 4.85):
        sc.box((-0.05, 0.0, zb_c), (0.06, 3.48, 0.09), galv)
    # `+X_local` faces `face_bearing_deg`!
    sc.box((0.05, 0.0, 4.25), (0.03, 3.4, 1.75), blue)
    sc.text_3d(line1, (0.08, 0.0, 4.65), 0.25, white, local_yaw=math.pi * 0.5, max_width=3.1, bold=True, depth=0.02)
    sc.text_3d(line2, (0.08, 0.0, 3.90), 0.22, white, local_yaw=math.pi * 0.5, max_width=3.1, bold=True, depth=0.02)


def _oneway_and_nopark_signs(root, galv: int, blue: int, red: int, orange: int, green: int, white: int) -> None:
    for wx, wy, face_deg in (
        (-12927.5, 14098.2, 75.0),
        (-12915.2, 14119.5, 246.94),
        (-12929.8, 14112.2, 335.53),
    ):
        yaw = 0.5 * math.pi - math.radians(face_deg)
        sc = root.child((wx, wy, 0.15), yaw)
        sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.85), 0.042, galv, 8)
        sc.box((0.04, 0.0, 2.45), (0.03, 0.48, 0.86), blue)
        sc.box((0.06, 0.0, 2.38), (0.02, 0.11, 0.44), white)
        sc.poly3d(((0.06, -0.20, 2.58), (0.06, 0.20, 2.58), (0.06, 0.0, 2.80)), white)

    for wx, wy, face_deg in ((-12941.2, 14106.2, 110.0), (-12906.8, 14105.5, 65.0)):
        yaw = 0.5 * math.pi - math.radians(face_deg)
        sc = root.child((wx, wy, 0.15), yaw)
        sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.45), 0.038, galv, 8)
        sc.cylinder((-0.03, 0.0, 2.22), (0.04, 0.0, 2.22), 0.28, red, 16)
        sc.cylinder((-0.04, 0.0, 2.22), (0.05, 0.0, 2.22), 0.21, white, 16)
        sc.box((0.055, 0.0, 2.22), (0.02, 0.36, 0.07), red)

    px_p, py_p, _ = _pose_on_polyline(SD4_LINE, 82.0, lat_left_m=5.75)
    psc = root.child((px_p, py_p, 0.15), math.radians(90.0 - 246.94))
    psc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.55), 0.038, galv, 8)
    psc.box((0.04, 0.0, 2.15), (0.03, 0.52, 0.92), orange)
    psc.text_3d("P", (0.07, 0.0, 2.42), 0.24, white, local_yaw=-math.pi * 0.5, max_width=0.4, bold=True, depth=0.015)

    # `BD_009 H06-SN-F/R` Separation Island Entrance Sign Base (`分开平层公交开口与上升落客匝道`!):
    # Twin-post white regulatory + green `公交枢纽 ← | 落客平台 ↑` guide sign + dual red-rimmed prohibition signs on the ramp nose!
    sn_sc = root.child((-12877.8, 14441.2, 0.18), math.radians(90.0 - 246.0))
    sn_sc.box((0.0, 0.0, 0.18), (0.65, 2.55, 0.36), galv)
    for dy_sp in (-0.88, 0.88):
        sn_sc.cylinder((0.0, dy_sp, 0.36), (0.0, dy_sp, 4.35), 0.075, galv, 8)
    sn_sc.box((0.08, -0.88, 3.45), (0.06, 0.98, 1.40), white)
    sn_sc.cylinder((0.12, -0.88, 3.82), (0.14, -0.88, 3.82), 0.26, red, 12)
    sn_sc.box((0.08, 0.88, 3.55), (0.06, 1.25, 1.75), green)
    sn_sc.text_3d("← 公交枢纽", (0.13, 0.88, 3.92), 0.17, white, local_yaw=0.5 * math.pi, max_width=1.1, bold=True, depth=0.015)
    sn_sc.text_3d("落客平台 ↑", (0.13, 0.88, 3.32), 0.17, white, local_yaw=0.5 * math.pi, max_width=1.1, bold=True, depth=0.015)
    # Dual red-rimmed round no-pedestrian / no-bicycle ramp prohibition signs (`H06-SN-F` upper-right!)
    sn_sc.beam((0.0, 0.88, 4.25), (0.0, 2.35, 4.25), 0.07, 0.07, galv)
    for dy_pr in (1.65, 2.25):
        sn_sc.cylinder((0.06, dy_pr, 4.25), (0.11, dy_pr, 4.25), 0.27, red, 14)
        sn_sc.cylinder((0.07, dy_pr, 4.25), (0.12, dy_pr, 4.25), 0.20, white, 14)
        sn_sc.box((0.125, dy_pr, 4.25), (0.02, 0.34, 0.06), red)

    gn_sc = root.child((-12883.5, 14483.5, 0.15), math.radians(90.0 - 240.0))
    gn_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.25), 0.045, galv, 8)
    gn_sc.box((0.04, 0.0, 2.15), (0.05, 1.10, 0.42), green)
    gn_sc.text_3d("清河交通枢纽", (0.08, 0.0, 2.15), 0.15, white, local_yaw=0.5 * math.pi, max_width=0.95, bold=True, depth=0.015)


def _stone_flower_urns(root, stone_mat: int, sw_safe, road_union) -> None:
    sd4_cy_core = unary_union([
        SD4_LINE.buffer(5.20, cap_style=2, join_style=2),
        CHUANGYE_LINE.buffer(5.50, cap_style=2, join_style=2),
    ]).buffer(3.5, join_style=1).buffer(-3.5, join_style=1)
    arc_ring = sd4_cy_core.buffer(1.45, join_style=1).exterior.intersection(Point(-12919.985, 14107.929).buffer(19.0))
    geoms = [arc_ring] if arc_ring.geom_type == "LineString" else list(getattr(arc_ring, "geoms", []))
    for gl in geoms:
        if gl.length < 3.0:
            continue
        for t_u in (0.18, 0.50, 0.82):
            pt = gl.interpolate(t_u * gl.length)
            if sw_safe.contains(pt) and road_union.distance(pt) >= 1.10:
                sc = root.child((pt.x, pt.y, 0.15))
                sc.box((0.0, 0.0, 0.10), (0.48, 0.48, 0.20), stone_mat)
                sc.cylinder((0.0, 0.0, 0.20), (0.0, 0.0, 0.42), 0.16, stone_mat, 10, r2=0.28)
                sc.cylinder((0.0, 0.0, 0.42), (0.0, 0.0, 0.62), 0.36, stone_mat, 12, r2=0.32)


def _bus_stop_shelter(root, pole_dark: int, galv: int, glass_mat: int, red_mat: int, blue_mat: int, white_mat: int, wx: float, wy: float, yaw_rad: float) -> None:
    """See-through 3-bay clear-glass curbside bus shelter (`灯箱不封死站房视线`)."""
    bs = root.child((wx, wy, 0.15), yaw_rad)
    bs.box((0.0, 0.15, 2.82), (8.2, 1.78, 0.08), glass_mat)
    bs.box((0.0, 0.82, 2.84), (8.2, 0.16, 0.16), blue_mat)
    bs.text_3d("清河站西广场", (0.0, 0.92, 2.84), 0.15, white_mat, local_yaw=math.pi, max_width=5.5, bold=True, depth=0.015)
    for sx_p in (-3.6, -1.2, 1.2, 3.6):
        bs.box((sx_p, -0.45, 1.41), (0.085, 0.085, 2.82), pole_dark)
    for sx_gl in (-2.4, 0.0, 2.4):
        bs.box((sx_gl, -0.45, 1.46), (2.28, 0.035, 1.98), glass_mat)
        bs.box((sx_gl, -0.45, 2.46), (2.30, 0.06, 0.045), galv)
        bs.box((sx_gl, -0.45, 0.46), (2.30, 0.06, 0.045), galv)
    # Ultra-slim `0.12 m` edge-on north end frame (`0%` blockage of station hall sightline!)
    bs.box((3.66, 0.02, 1.42), (0.12, 0.92, 1.78), pole_dark)
    bs.box((3.73, 0.02, 1.42), (0.02, 0.80, 1.58), red_mat)
    bs.box((-0.6, -0.08, 0.46), (4.2, 0.40, 0.05), galv)
    for bx_l in (-2.2, -0.6, 1.0):
        bs.box((bx_l, -0.08, 0.23), (0.07, 0.32, 0.44), pole_dark)
    bs.box((4.35, 0.35, 1.35), (0.34, 0.08, 2.60), galv)
    bs.box((4.35, 0.35, 2.25), (0.36, 0.10, 0.60), blue_mat)


def _asymmetric_twin_cantilever_lamp(
    root,
    pole_mat: int,
    red_mat: int,
    gold_mat: int,
    emit_mat: int,
    wx: float,
    wy: float,
    tangent_yaw_rad: float,
    with_lanterns: bool = False,
) -> None:
    sc = root.child((wx, wy, 0.15), tangent_yaw_rad)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.1), 0.125, pole_mat, 10, r2=0.072)
    sc.cylinder((0.0, 0.0, 9.35), (0.0, 1.15, 10.15), 0.048, pole_mat, 8, r2=0.036)
    sc.cylinder((0.0, 1.15, 10.15), (0.0, 2.35, 10.55), 0.036, pole_mat, 8, r2=0.028)
    sc.box((0.0, 2.46, 10.57), (0.24, 0.50, 0.08), pole_mat)
    sc.box((0.0, 2.46, 10.51), (0.18, 0.38, 0.02), emit_mat)
    sc.cylinder((0.0, 0.0, 7.85), (0.0, -0.75, 8.45), 0.042, pole_mat, 8, r2=0.032)
    sc.cylinder((0.0, -0.75, 8.45), (0.0, -1.45, 8.72), 0.032, pole_mat, 8, r2=0.025)
    sc.box((0.0, -1.55, 8.74), (0.20, 0.42, 0.07), pole_mat)
    sc.box((0.0, -1.55, 8.69), (0.15, 0.32, 0.02), emit_mat)
    if with_lanterns:
        for zl in (5.25, 5.85, 6.45):
            for sgn_l in (-0.36, 0.36):
                sc.cylinder((0.0, sgn_l, zl - 0.20), (0.0, sgn_l, zl + 0.20), 0.24, red_mat, 12)
                sc.cylinder((0.0, sgn_l, zl + 0.20), (0.0, sgn_l, zl + 0.25), 0.12, gold_mat, 10)
                sc.cylinder((0.0, sgn_l, zl - 0.25), (0.0, sgn_l, zl - 0.20), 0.12, gold_mat, 10)


def build_greenery(ir, root) -> None:
    """Street trees, North Walking Path Lighting & Bollards, `H06-ZY` Twin-Cantilever Poles & Transparent Bus Shelters."""
    _, _, road_union, med_islands, hub_island = _road_geometries()
    all_islands = unary_union([med_islands, hub_island])
    sw_union = _sidewalk_union(road_union, all_islands)
    sw_safe = sw_union.buffer(-0.25)
    road_keepout = road_union.buffer(1.15)
    junc_4cy_tree_keepout = Point(-12919.985, 14107.929).buffer(19.5)
    shichuang_keepout = SHICHUANG_RESERVE.buffer(1.2)
    safe_tree_box = sbox(-12994.5, 14005.5, -12005.5, 14994.5)

    bark = ir.mat("SDH_G_Bark", "#4f463d", rough=0.88)
    twig = ir.mat("SDH_G_Twig", "#655a4d", rough=0.84)
    yellow_band = ir.mat("SDH_G_BandYel", "#d8a422", kind="paint", rough=0.55)
    soil = ir.mat("SDH_G_Soil", "#433a30", rough=0.93)
    stone_urn = ir.mat("SDH_G_UrnStone", "#b9b3a8", rough=0.72)
    pine_mats = (
        ir.mat("SDH_G_Pine0", "#223426", kind="leaf", rough=0.82),
        ir.mat("SDH_G_Pine1", "#2e4432", kind="leaf", rough=0.79),
        ir.mat("SDH_G_Pine2", "#3b563d", kind="leaf", rough=0.76),
    )
    galv = ir.mat("SDH_G_Galv", "#b8bfc7", kind="metal", rough=0.34, metal=0.68)
    pole_dark = ir.mat("SDH_G_PoleDark", "#2d3238", kind="metal", rough=0.40, metal=0.50)
    shelter_glass = ir.mat("SDH_G_ShelterGlass", "#7996a4", kind="glass", rough=0.07)
    sign_blue = ir.mat("SDH_G_SignBlue", "#1c5ba8", kind="paint", rough=0.34)
    sign_green = ir.mat("SDH_G_SignGreen", "#1f6e46", kind="paint", rough=0.36)
    sign_red = ir.mat("SDH_G_SignRed", "#c92b22", kind="paint", rough=0.34, emit=0.18)
    sign_orange = ir.mat("SDH_G_SignOrange", "#d95b26", kind="paint", rough=0.38)
    sign_white = ir.mat("SDH_G_SignWhite", "#f1f1ec", kind="paint", rough=0.34)
    lamp_emit = ir.mat("SDH_G_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    def place_trees_along(line: LineString, lat_off: float, step_m: float, seed0: int, scale: float = 1.0, sides=("left", "right")) -> None:
        for side_i, side_name in enumerate(sides):
            off_ln = line.parallel_offset(lat_off, side_name)
            if off_ln.is_empty:
                continue
            geoms = [off_ln] if off_ln.geom_type == "LineString" else list(off_ln.geoms)
            idx = 0
            for gl in geoms:
                d = 9.0
                while d < gl.length - 7.0:
                    pt = gl.interpolate(d)
                    if (
                        safe_tree_box.contains(pt)
                        and not road_keepout.contains(pt)
                        and not junc_4cy_tree_keepout.contains(pt)
                        and not shichuang_keepout.contains(pt)
                    ):
                        tsc = root.child((pt.x, pt.y, 0.15))
                        tsc.box((0.0, 0.0, 0.015), (1.12, 1.12, 0.03), soil)
                        tsc.cylinder((0.0, 0.0, 1.02), (0.0, 0.0, 1.16), 0.185, yellow_band, 12)
                        winter_street_tree(
                            tsc,
                            Random(seed0 + side_i * 500 + idx),
                            bark,
                            twig,
                            scale=scale,
                            fine_branches=(-12990.0 <= pt.x <= -12725.0 and 14080.0 <= pt.y <= 14480.0),
                            trunk_sides=12,
                        )
                    d += step_m
                    idx += 1

    place_trees_along(SD5_LINE, 6.80, 13.5, 66100, scale=1.02)
    place_trees_along(SD4_LINE, 6.85, 12.5, 66200, scale=1.05)
    place_trees_along(CHUANGYE_LINE, 7.15, 14.5, 66300, scale=1.00)
    place_trees_along(SDE_WEST_SB, 8.70, 18.0, 66400, scale=0.96, sides=("right",))

    for d_bp in range(60, 118, 5):
        bx_p, by_p, _ = _pose_on_polyline(SD4_LINE, float(d_bp), lat_left_m=5.65)
        if -12998.0 <= bx_p <= -12938.0:
            root.cylinder((bx_p, by_p, 0.15), (bx_p, by_p, 0.82), 0.055, galv, 8)

    # Stainless-steel pedestrian guide bollards & low walkway lamps along the North Walking Path (`站厅 -> 透明候车棚 -> 直梯基座`)!
    for d_nw in (18.0, 42.0, 68.0, 96.0):
        px_n, py_n, pyaw_n = _pose_on_polyline(NORTH_PED_WALK_LINE, d_nw, lat_left_m=2.55)
        if not road_keepout.contains(Point(px_n, py_n)):
            pl_sc = root.child((px_n, py_n, 0.15), pyaw_n)
            pl_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.85), 0.075, pole_dark, 8)
            pl_sc.box((0.0, -0.28, 3.82), (0.18, 0.62, 0.09), pole_dark)
            pl_sc.box((0.0, -0.28, 3.76), (0.12, 0.48, 0.02), lamp_emit)
    for bx_n, by_n in (
        (-12877.5, 14448.2), (-12875.2, 14448.8),
        (-12883.8, 14464.6), (-12881.2, 14465.2),
        (-12883.2, 14471.5), (-12884.5, 14476.0),
    ):
        if not road_keepout.contains(Point(bx_n, by_n)):
            root.cylinder((bx_n, by_n, 0.15), (bx_n, by_n, 0.84), 0.065, galv, 8)
    # Stainless dual-bin waste receptacle next to the glass elevator walkway (`H06-SN-F` center-left!)
    bin_sc = root.child((-12884.8, 14472.5, 0.15), math.radians(-148.5))
    bin_sc.box((0.0, 0.0, 0.46), (0.96, 0.42, 0.92), galv)
    bin_sc.box((0.0, 0.0, 0.95), (1.04, 0.48, 0.06), pole_dark)

    central_axis_keepout = LineString([(-12790.0, 14304.8), (-12650.0, 14382.0)]).buffer(18.5, cap_style=2)
    for idx_sq, k_sq in enumerate(range(10)):
        tf = k_sq / 9.0
        px_sq = -12838.0 + tf * (-12732.0 - (-12838.0))
        py_sq = 14406.0 + tf * (14228.0 - 14406.0)
        pt_sq = Point(px_sq, py_sq)
        if not road_keepout.contains(pt_sq) and not central_axis_keepout.contains(pt_sq):
            tsc_q = root.child((px_sq, py_sq, 0.15))
            tsc_q.box((0.0, 0.0, 0.02), (1.25, 1.25, 0.04), soil)
            winter_street_tree(tsc_q, Random(66600 + idx_sq), bark, twig, scale=0.66, fine_branches=True, trunk_sides=10)

    for idx_p, (px, py) in enumerate((
        (-12944.0, 14083.5), (-12952.0, 14079.5), (-12902.0, 14090.0),
        (-12926.0, 14502.0), (-12916.0, 14483.0), (-12886.0, 14492.0),
        (-12842.0, 14441.5), (-12828.0, 14445.0), (-12722.0, 14145.0),
    )):
        if not road_keepout.contains(Point(px, py)) and not shichuang_keepout.contains(Point(px, py)):
            evergreen_cypress(root.child((px, py, 0.16)), Random(66700 + idx_p), bark, pine_mats, height=6.4, radius=1.45)

    for d_lp in (248.0, 304.0, 368.0, 432.0, 532.0):
        lx, ly, lyaw = _pose_on_polyline(SDE_EAST_NB, d_lp, lat_left_m=-7.85)
        _asymmetric_twin_cantilever_lamp(
            root, galv, sign_red, yellow_band, lamp_emit, lx, ly, lyaw, with_lanterns=(d_lp >= 360.0),
        )

    for d_wl in (360.0, 435.0, 505.0):
        wx_l, wy_l, wyaw_l = _pose_on_polyline(SDE_WEST_SB, d_wl, lat_left_m=-7.85)
        _asymmetric_twin_cantilever_lamp(root, galv, sign_red, yellow_band, lamp_emit, wx_l, wy_l, wyaw_l, with_lanterns=False)

    for d_sg in (244.0, 336.0, 528.0):
        sig_x, sig_y, sig_yaw = _pose_on_polyline(SDE_EAST_NB, d_sg, lat_left_m=-8.05)
        sig_qh = root.child((sig_x, sig_y, 0.15), sig_yaw)
        sig_qh.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.4), 0.14, galv, 10)
        sig_qh.beam((0.0, 0.0, 6.1), (0.0, 7.8, 6.1), 0.15, 0.15, galv)
        sig_qh.box((0.12, 4.5, 6.1), (0.18, 0.42, 0.96), pole_dark)

    # Curbside See-Through Bus Stop Shelters positioned strictly NORTH (`d = 372.0, 438.0`) of the `Audit_H06_QH` sightline!
    for d_bs in (372.0, 438.0):
        bx_s, by_s, byaw_s = _pose_on_polyline(SDE_EAST_NB, d_bs, lat_left_m=-8.75)
        _bus_stop_shelter(root, pole_dark, galv, shelter_glass, sign_red, sign_blue, sign_white, bx_s, by_s, byaw_s)

    _oneway_and_nopark_signs(root, galv, sign_blue, sign_red, sign_orange, sign_green, sign_white)
    _stone_flower_urns(root, stone_urn, sw_safe, road_union)
    # Oriented toward `Main` (`246.09°` faces WSW toward `SD5` eastbound drivers!) & shifted off the ramp sightline!
    _hub_guide_sign(root, galv, sign_blue, sign_white, -12932.0, 14424.2, 246.09, "← 上地东路 →", "清河交通枢纽 · 西广场 ↑")
    gx_sde, gy_sde, _ = _pose_on_polyline(SDE_EAST_NB, 264.0, lat_left_m=-8.35)
    _hub_guide_sign(root, galv, sign_blue, sign_white, gx_sde, gy_sde, 149.20, "上地东路 ↑   上地四街 →", "← 清河站西广场")
    _hub_guide_sign(root, galv, sign_blue, sign_white, -12892.0, 14128.5, 66.94, "上地四街 ↑   信息路", "← 创业路 (南行)")
    gx4, gy4, _ = _pose_on_polyline(SD4_LINE, 98.0, lat_left_m=-6.25)
    _hub_guide_sign(root, galv, sign_blue, sign_white, gx4, gy4, 66.94, "西 上地四街 ↑", "← 创业路 (三街 | 五街) →")


def build_traffic(ir, root) -> None:
    """Grounded 15-vehicle fleet (`>= 14` baseline, `0` issues/warnings/overlaps!) + North Walking Path Pedestrians."""
    tm = traffic_palette(ir, prefix="SDH_T_")

    # 1. North Transit Hub At-Grade Bus Channel (`平层公交开口与车道`, `Y = 14464..14486`, separated from rising ramp!)
    bus(root.child((-12846.0, 14464.8, 0.0), math.radians(14.0)), tm, tm["blue"], tm["bone"], tm["blue"], length=11.2)
    car(root.child((-12805.5, 14485.0, 0.0), math.radians(114.0)), tm, tm["blue"], tall=False, taxi_gold=tm["sun"])

    # 2. Shangdi East Rd Divided Stream
    sde_nb_specs = (
        (212.0, -1.75, "pearl", False, None),
        (356.0, 1.55, "blue", False, tm["sun"]),
        (488.0, -1.75, "pearl", False, None),
        (555.0, 1.55, "silver_warm", True, None),
    )
    for d_nb, lat_nb, col_k, is_tall, taxi_g in sde_nb_specs:
        vx, vy, vyaw = _pose_on_polyline(SDE_EAST_NB, d_nb, lat_left_m=lat_nb)
        car(root.child((vx, vy, 0.0), vyaw), tm, tm[col_k], tall=is_tall, taxi_gold=taxi_g)

    sde_sb_specs = (
        (372.0, 0.30, "slate", True),
        (536.0, 3.25, "charcoal_car", False),
        (548.0, -2.80, "silver_warm", True),
    )
    for d_sb, lat_sb, col_k, is_tall in sde_sb_specs:
        vx, vy, vyaw = _pose_on_polyline(SDE_WEST_SB, d_sb, lat_left_m=lat_sb)
        car(root.child((vx, vy, 0.0), vyaw), tm, tm[col_k], tall=is_tall)

    bx_sb, by_sb, byaw_sb = _pose_on_polyline(SDE_WEST_SB, 444.0, lat_left_m=-2.65)
    bus(root.child((bx_sb, by_sb, 0.0), byaw_sb), tm, tm["blue"], tm["bone"], tm["blue"], length=11.0)

    # 3. Shangdi 4th St, Chuangye Rd & 5th St Parked Cars
    for d_s4, lat_s4, col_k, is_tall in (
        (71.0, 3.95, "bone", True),
        (89.0, 3.95, "pearl", False),
        (194.0, -3.95, "pearl", True),
    ):
        vx, vy, vyaw = _pose_on_polyline(SD4_LINE, d_s4, lat_left_m=lat_s4, forward_sign=-1.0)
        car(root.child((vx, vy, 0.0), vyaw), tm, tm[col_k], tall=is_tall)

    cx_p, cy_p, cyaw_p = _pose_on_polyline(CHUANGYE_LINE, 138.0, lat_left_m=4.15)
    car(root.child((cx_p, cy_p, 0.0), cyaw_p), tm, tm["silver_warm"], tall=False)

    s5x_p, s5y_p, s5yaw_p = _pose_on_polyline(SD5_LINE, 88.0, lat_left_m=-3.90)
    car(root.child((s5x_p, s5y_p, 0.0), s5yaw_p), tm, tm["charcoal_car"], tall=False)

    # 4. Shared Bike Rows
    for bx, by, byaw, bcol in (
        (-12937.6, 14092.7, 0.40, "sun"),
        (-12938.3, 14092.4, 0.42, "sun"),
        (-12939.0, 14092.1, 0.38, "blue"),
    ):
        cycle(root.child((bx, by, 0.15), byaw), tm, tm[bcol], electric=False, rider=None)

    for idx_wb, d_wbk in enumerate((528.0, 530.0, 532.0, 534.0)):
        kx_w, ky_w, kyaw_w = _pose_on_polyline(SDE_WEST_SB, d_wbk, lat_left_m=-8.15)
        cycle(root.child((kx_w, ky_w, 0.15), kyaw_w + 0.5 * math.pi), tm, tm["sun" if idx_wb % 2 == 0 else "blue"], electric=False, rider=None)

    # 5. Multi-Layer West Square + Northward Walking Path Pedestrians (strictly on open `Z = 0.151` pavement, clear of glass/walls!)
    stn_yaw = math.radians(-61.23)
    stn_ped = root.child((-12668.0, 14372.0, 0.0), stn_yaw)
    coats = (tm["ink"], tm["clay"], tm["olive"], tm["denim"], tm["charcoal_car"])
    trousers = (tm["ink"], tm["denim"], tm["charcoal_car"])
    plaza_peds = (
        (-8.5, -112.0, 1.55, 0), (-6.8, -110.5, 1.50, 1), (13.5, -108.5, 1.65, 2), (-15.2, -96.0, 0.25, 3),
        (-3.5, -82.0, 1.57, 1), (-2.2, -80.8, 1.54, 2), (7.5, -72.0, -1.55, 0), (8.6, -70.5, -1.58, 3),
        (-10.5, -58.0, 1.52, 2), (4.2, -52.0, 1.60, 0),
        (-5.5, -24.0, 1.57, 3), (3.8, -19.5, 1.57, 1), (-1.8, -11.0, -1.57, 0),
        (0.5, 1.5, 1.57, 2), (-6.5, 6.0, 1.57, 1), (5.5, 12.5, -1.55, 3),
    )
    for idx_pp, (lx_p, ly_p, lyaw_p, p_idx) in enumerate(plaza_peds):
        pedestrian(
            stn_ped.child((lx_p, ly_p, 0.15), lyaw_p),
            tm, coats[idx_pp % len(coats)], trousers[idx_pp % len(trousers)], index=p_idx, winter=True,
        )

    # Pedestrians walking northward along `NORTH_PED_WALK_LINE` from the transparent canopy to the glass elevator base (`Z = 0.151`)
    for idx_np, (px_np, py_np, yaw_np) in enumerate((
        (-12801.0, 14382.5, 2.50),
        (-12838.0, 14408.5, 2.45),
        (-12872.0, 14436.0, 2.35),
        (-12880.8, 14469.8, 0.65),
    )):
        pedestrian(
            root.child((px_np, py_np, 0.151), yaw_np),
            tm, coats[(idx_np + 1) % len(coats)], trousers[idx_np % len(trousers)], index=idx_np % 4, winter=True,
        )

    bs1_x, bs1_y, bs1_yaw = _pose_on_polyline(SDE_EAST_NB, 374.0, lat_left_m=-8.35)
    pedestrian(root.child((bs1_x, bs1_y, 0.15), bs1_yaw + math.pi * 0.5), tm, tm["clay"], tm["ink"], index=2, winter=True)
    pedestrian(root.child((-12886.0, 14131.5, 0.15), math.radians(-156.9)), tm, tm["ink"], tm["ink"], index=3, winter=True)


def build_context(ir, root) -> None:
    """Preview-only 80 m outer margin (`[-13080, 13920, -11920, 15080]`), strictly outside `[-13, 14]` core!"""
    asphalt = ir.mat("SDH_C_Asphalt", "#3b3e44", kind="asphalt", rough=0.84)
    apron = ir.mat("SDH_C_Apron", "#86837c", rough=0.84)
    bldg_silver = ir.mat("SDH_C_AluSilver", "#bfc5cc", rough=0.45)
    bldg_dark = ir.mat("SDH_C_DarkBand", "#343a42", rough=0.48)
    bldg_glass = ir.mat("SDH_C_Glass", "#30424c", kind="facade_glass", rough=0.10, metal=0.15)
    bldg_beige = ir.mat("SDH_C_Beige", "#b2a899", rough=0.70)
    bldg_terra = ir.mat("SDH_C_Terra", "#a66452", rough=0.72)

    west_band = sbox(-13079.0, 14000.0, -13000.01, 14680.0)
    south_band = sbox(-13079.0, 13921.0, -12550.0, 13999.99)
    outer = west_band.union(south_band)

    def emit_ctx(geom, z0: float, z1: float, mat: int) -> None:
        c = _orient_ccw(geom.intersection(outer).intersection(CTX_BOX))
        if not c.is_empty:
            root.extrude_shapely(c, z0, z1, wall_mat=mat, top_mat=mat)

    emit_ctx(outer, -0.22, -0.025, apron)
    ctx_roads = unary_union([
        SD4_LINE.buffer(5.20, cap_style=2),
        CHUANGYE_LINE.buffer(5.50, cap_style=2),
        SD5_LINE.buffer(5.20, cap_style=2),
        SDE_WEST_SB.buffer(7.10, cap_style=2),
        SDE_EAST_NB.buffer(7.10, cap_style=2),
    ])
    emit_ctx(ctx_roads, -0.06, 0.0, asphalt)
    emit_ctx(outer.difference(ctx_roads.buffer(0.08)), -0.02, 0.140, apron)

    w915_ctx = Polygon([
        (-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02),
        (-13017.17, 14096.14), (-13000.02, 14103.6), (-13000.02, 14163.5), (-13011.91, 14168.65),
    ])
    emit_ctx(w915_ctx, 0.14, 1.10, bldg_silver)
    emit_ctx(w915_ctx.buffer(-0.18), 1.10, 3.00, bldg_glass)
    emit_ctx(w915_ctx, 3.00, 4.15, bldg_dark)
    for fi_c in range(3):
        zc = 4.15 + fi_c * 3.60
        emit_ctx(w915_ctx, zc, zc + 1.15, bldg_silver)
        emit_ctx(w915_ctx.buffer(-0.18), zc + 1.15, zc + 3.05, bldg_glass)
        emit_ctx(w915_ctx, zc + 3.05, zc + 3.60, bldg_silver)
    emit_ctx(w915_ctx.buffer(-0.22), 14.95, 17.35, bldg_glass)
    emit_ctx(w915_ctx, 17.35, 17.65, bldg_silver)
    emit_ctx(Polygon([(-12967.8, 13925.0), (-12887.2, 13925.0), (-12909.4, 13941.4), (-12950.8, 13926.4)]), 0.14, 18.0, bldg_beige)
    emit_ctx(Polygon([(-12655.0, 13925.0), (-12575.0, 13925.0), (-12575.0, 13996.0), (-12625.0, 13996.0)]), 0.14, 29.0, bldg_beige)
    emit_ctx(Polygon([(-13065.0, 14335.0), (-13000.1, 14305.0), (-13000.1, 14373.0), (-13055.0, 14388.0)]), 0.14, 24.0, bldg_terra)
