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


def _prism8(
    node,
    b0: tuple[float, float, float],
    b1: tuple[float, float, float],
    b2: tuple[float, float, float],
    b3: tuple[float, float, float],
    t0: tuple[float, float, float],
    t1: tuple[float, float, float],
    t2: tuple[float, float, float],
    t3: tuple[float, float, float],
    side_mat: int,
    bot_mat: int | None = None,
    top_mat: int | None = None,
    front_mat: int | None = None,
    back_mat: int | None = None,
    emit_left: bool = True,
    emit_right: bool = True,
    emit_bot: bool = True,
    emit_top: bool = True,
    emit_front: bool = True,
    emit_back: bool = True,
) -> None:
    """Emit a convex hexahedron with outward CCW normals and optional shared-seam face suppression (`P14` duplicate-face elimination)."""
    if emit_bot:
        node.quad(b0, b3, b2, b1, side_mat if bot_mat is None else bot_mat)
    if emit_top:
        node.quad(t0, t1, t2, t3, side_mat if top_mat is None else top_mat)
    if emit_front:
        node.quad(b0, b1, t1, t0, side_mat if front_mat is None else front_mat)
    if emit_right:
        node.quad(b1, b2, t2, t1, side_mat)
    if emit_back:
        node.quad(b2, b3, t3, t2, side_mat if back_mat is None else back_mat)
    if emit_left:
        node.quad(b3, b0, t0, t3, side_mat)


def _qinghe_beveled_stele(root_stn, p: dict, lx: float, ly: float, yaw_deg: float = 0.0) -> None:
    """Authentic 6.08m flat-topped, beveled-bottom white vertical '清河站' plaza monolith (`Q36-QZ-F/R`, `H06-QH-F`, `H06-GJ-F`, `Q26-MT-R`):
    Top cap (`Z_world = 6.22 m`) aligns flush/slightly below the background G7 acoustic barrier skyline (`Eval_QZ_F` & `Q36-QZ-F`),
    with an asymmetric chamfered narrow pedestal foot (`z = 0.16..1.52 m`) and crisp dark side-return shadow contrast.
    """
    st = root_stn.child((lx, ly, 0.145), math.radians(yaw_deg))
    # Stepped granite curb border (`缘石底座`) + dark granite anchor pad
    st.box((0.0, 0.0, 0.045), (2.02, 1.26, 0.09), p["stn_stone"])
    st.box((0.0, 0.0, 0.12), (1.58, 0.90, 0.12), p["viaduct_pier"])
    # Lower beveled-chamfer pedestal (z = 0.16 .. 1.52: narrow asymmetric foot flaring up into 1.34 x 0.62 m shaft!)
    _prism8(
        st,
        (-0.20, -0.26, 0.16), (0.52, -0.26, 0.16), (0.52, 0.26, 0.16), (-0.20, 0.26, 0.16),
        (-0.67, -0.31, 1.52), (0.67, -0.31, 1.52), (0.67, 0.31, 1.52), (-0.67, 0.31, 1.52),
        side_mat=p["stn_stone"],
        bot_mat=p["viaduct_pier"],
        top_mat=p["stn_roof"],
        front_mat=p["white_wall"],
        back_mat=p["white_wall"],
    )
    # Upper crisp rectangular flat-topped white monolith shaft (z = 1.52 .. 6.02, Z_world = 6.165m!) + side thickness contrast & panel joints
    st.box((0.0, 0.0, 3.77), (1.34, 0.62, 4.50), p["white_wall"])
    for sx_ret in (-0.665, 0.665):
        st.box((sx_ret, 0.0, 3.77), (0.024, 0.58, 4.48), p["stn_stone"])
    for z_jt in (2.56, 3.68, 4.82):
        st.box((0.0, 0.0, z_jt), (1.35, 0.63, 0.022), p["stn_stone"])
    st.box((0.0, 0.0, 6.05), (1.38, 0.66, 0.06), p["hub_silver"])
    # Vertical side accent groove & dual-face vertical station signage
    st.box((-0.50, -0.32, 3.82), (0.09, 0.025, 3.96), p["hub_blue"])
    st.box((-0.50, 0.32, 3.82), (0.09, 0.025, 3.96), p["hub_blue"])
    for idx_ch, ch_txt in enumerate(("清", "河", "站")):
        zc = 5.26 - idx_ch * 0.72
        st.text_3d(ch_txt, (0.07, -0.335, zc), 0.45, p["hub_dark"], local_yaw=0.0, max_width=0.84, bold=True, depth=0.025)
        st.text_3d(ch_txt, (-0.07, 0.335, zc), 0.45, p["hub_dark"], local_yaw=math.pi, max_width=0.84, bold=True, depth=0.025)
    for idx_bar in range(4):
        zb = 2.66 - idx_bar * 0.31
        st.box((0.05, -0.325, zb), (0.76, 0.022, 0.16), p["hub_blue"] if idx_bar == 0 else p["alu_silver"])


def _sw_glass_elevator_pavilion(root_stn, p: dict, lx: float, ly: float) -> None:
    """4.85m white-grid-framed clear-glass vertical metro elevator pavilion at South-West Square (`H06-QH-F` right foreground)."""
    ev = root_stn.child((lx, ly, 0.145), 0.0)
    wx, wy = 3.85, 3.65
    # Stepped granite plinth
    ev.box((0.0, 0.0, 0.14), (wx + 0.56, wy + 0.56, 0.28), p["stn_stone"])
    # 2-tier clear-glass enclosure (z = 0.28 .. 4.64) + inner metallic lift shaft core
    ev.box((0.0, 0.0, 2.46), (wx - 0.16, wy - 0.16, 4.36), p["clear_glass"])
    ev.box((0.0, 0.18, 2.38), (1.80, 1.72, 4.10), p["alu_silver"])
    # Crisp white structural corner columns + intermediate 3x2 grid mullions
    for cx in (-0.5 * wx, -0.165 * wx, 0.165 * wx, 0.5 * wx):
        for cy in (-0.5 * wy, 0.5 * wy):
            w_post = 0.22 if abs(abs(cx) - 0.5 * wx) < 0.05 else 0.13
            ev.box((cx, cy, 2.48), (w_post, 0.20, 4.44), p["white_wall"])
    for cy in (-0.5 * wy, 0.0, 0.5 * wy):
        for cx in (-0.5 * wx, 0.5 * wx):
            ev.box((cx, cy, 2.48), (0.20, 0.18, 4.44), p["white_wall"])
    # Mid-level & upper white horizontal transoms + flat overhanging white roof cornice (Z_top = 4.88 m, aligned below G7 sound barrier!)
    for zr, hr in ((2.42, 0.18), (3.56, 0.14)):
        ev.box((0.0, 0.0, zr), (wx + 0.08, wy + 0.08, hr), p["white_wall"])
    ev.box((0.0, 0.0, 4.74), (wx + 0.42, wy + 0.42, 0.24), p["white_wall"])
    ev.box((0.0, 0.0, 4.89), (wx + 0.28, wy + 0.28, 0.06), p["hub_silver"])
    # West-facing elevator lobby doorway frame & dark threshold aperture
    ev.box((0.0, -0.5 * wy - 0.10, 1.24), (1.48, 0.20, 2.18), p["white_wall"])
    ev.box((0.0, -0.5 * wy - 0.15, 1.15), (1.14, 0.12, 1.96), p["shop_glass"])
    ev.box((0.0, -0.5 * wy - 0.13, 2.38), (1.40, 0.15, 0.24), p["hub_blue"])


def _build_qinghe_station_and_west_square_hierarchy(root, p: dict) -> None:
    """Qinghe Station West Facade & West Square (`round02 detail02`: 4.8m Colonnade Gap, Smooth-Crown Double-Bevel Fascia, Deep Dark Vestibule & Forecourt Layers)."""
    stn_yaw = math.radians(-61.23)
    stn = root.child((-12668.0, 14372.0, 0.0), stn_yaw)

    # --- 1. West Square Forecourt Anchors (`Q36-QZ-F/R`, `H06-QH-F/R`, `H06-GJ-F/R`, `Q26-QH-F/R`) ---
    # Calibrated pair of 6.08m flat-topped, beveled-bottom white vertical '清河站' steles (`84.8 m` span across 4 main structural bays):
    # North Stele #1 opposite Col 2 (`-34.0, -132.0`); South Stele #2 opposite Col 6-7 (`51.0, -125.8`, just south/right of `d_e=292` lamp pole!)
    _qinghe_beveled_stele(stn, p, -34.0, -132.0, yaw_deg=0.0)
    _qinghe_beveled_stele(stn, p, 51.0, -125.8, yaw_deg=0.0)

    # South-West 4.85m white-grid-framed clear-glass vertical metro elevator pavilion + Sunken Metro Exit Court (`Q36-QZ-F/R` Group 4: `先做轮廓再做台阶`!)
    _sw_glass_elevator_pavilion(stn, p, 83.5, -124.0)
    sw_par = stn.child((75.8, -123.4, 0.145), 0.0)
    # (1) Contour (`轮廓`): 10.6m x 5.4m perimeter curb (`x_local in [-5.3, +5.3], y_local in [-2.7, +2.7]`) reaching right next to SW glass elevator!
    sw_par.box((0.0, 0.0, 0.055), (10.88, 5.64, 0.11), p["viaduct_pier"])
    # West & North split-jointed light-grey granite low parapet walls (`Z_world = 0.145..1.185 m`, `Q36-QZ-F` `x/W = 0.528..0.605`)
    sw_par.box((-1.55, -2.52, 0.56), (7.50, 0.38, 1.00), p["stn_stone"])
    sw_par.box((-1.55, -2.52, 1.09), (7.68, 0.48, 0.08), p["white_wall"])
    sw_par.box((-5.12, 0.0, 0.56), (0.38, 5.42, 1.00), p["stn_stone"])
    sw_par.box((-5.12, 0.0, 1.09), (0.48, 5.52, 0.08), p["white_wall"])
    sw_par.box((-3.10, 2.52, 0.56), (4.40, 0.38, 1.00), p["stn_stone"])
    sw_par.box((-3.10, 2.52, 1.09), (4.54, 0.48, 0.08), p["white_wall"])
    # Stepped higher inner-west stairwell stone headwall (`Z_world = 0.145..1.46m`, `Q36-QZ-R` & `H06-QH-F` stepped sunken-exit profile!)
    sw_par.box((-4.15, -2.52, 0.72), (2.32, 0.42, 1.24), p["stn_stone"])
    sw_par.box((-4.15, -2.52, 1.37), (2.44, 0.52, 0.08), p["white_wall"])
    sw_par.box((-5.12, -1.15, 0.72), (0.42, 3.12, 1.24), p["stn_stone"])
    sw_par.box((-5.12, -1.15, 1.37), (0.52, 3.22, 0.08), p["white_wall"])
    for px_jt in (-5.12, -3.25, -1.35, 0.55, 2.20):
        sw_par.box((px_jt, -2.53, 0.57), (0.28, 0.42, 1.02), p["cream_trim"])
        if px_jt < 2.0:
            sw_par.box((px_jt, -2.74, 0.56), (0.03, 0.02, 0.96), p["viaduct_pier"])
    # South-East (`x_local in [+2.20, +5.15], y=-2.52`) & East-Back (`y=+2.52, x in [-0.90, +5.15]` + `x=+5.15`) open stainless-steel post-and-rail balustrade (`Q36-QZ-F/R`!)
    for rx0, ry0, rx1, ry1 in (
        (2.20, -2.52, 5.12, -2.52),
        (-0.90, 2.52, 5.12, 2.52),
        (5.12, 0.95, 5.12, 2.52),
    ):
        r_len = math.hypot(rx1 - rx0, ry1 - ry0)
        for zr_b, hr_b in ((1.02, 0.055), (0.64, 0.035), (0.26, 0.035)):
            sw_par.beam((rx0, ry0, zr_b), (rx1, ry1, zr_b), 0.045, hr_b, p["hub_silver"])
        n_st = max(2, int(round(r_len / 1.05)))
        for ks_b in range(n_st + 1):
            ts_b = ks_b / n_st
            sx_b, sy_b = rx0 + ts_b * (rx1 - rx0), ry0 + ts_b * (ry1 - ry0)
            sw_par.cylinder((sx_b, sy_b, 0.11), (sx_b, sy_b, 1.05), 0.028, p["hub_silver"], 8)
            if 0 < ks_b <= n_st:
                px_prev, py_prev = rx0 + ((ks_b - 0.5) / n_st) * (rx1 - rx0), ry0 + ((ks_b - 0.5) / n_st) * (ry1 - ry0)
                sw_par.cylinder((px_prev, py_prev, 0.26), (px_prev, py_prev, 0.99), 0.014, p["alu_silver"], 6)
    # (2) Steps & Dark Stairwell Throat (`台阶与梯口暗部`, strictly grounded `Z_world >= 0.15m`, descending east-to-west inside the parapet!)
    sw_par.box((-0.65, 0.0, 0.14), (7.60, 4.46, 0.10), p["gate_granite"])  # Deep dark recessed stairwell throat shadow
    sw_par.box((-2.25, 0.0, 0.42), (4.30, 4.28, 0.48), p["interior_wall"])  # Inner stairwell bulkhead shadow wall
    for idx_tr, (xt_s, zt_s) in enumerate(((4.55, 0.24), (3.80, 0.19), (3.05, 0.14), (2.30, 0.09))):
        sw_par.box((xt_s, -0.78, 0.5 * zt_s + 0.04), (0.76, 3.16, zt_s), p["stn_stone"] if idx_tr % 2 == 0 else p["cream_trim"])
        sw_par.box((xt_s - 0.36, -0.78, zt_s + 0.045), (0.06, 3.14, 0.02), p["viaduct_pier"])
    for yh_st in (-2.28, -0.78, 0.72):
        sw_par.beam((4.85, yh_st, 1.00), (1.85, yh_st, 0.62), 0.045, 0.045, p["hub_silver"])
        for xh_st, zh_st in ((4.70, 0.24), (3.30, 0.15), (1.95, 0.09)):
            sw_par.cylinder((xh_st, yh_st, zh_st), (xh_st, yh_st, zh_st + 0.72), 0.022, p["hub_silver"], 6)

    # Under-Bridge South-Plaza Toe L-Shaped Solid Light-Grey Retaining Wall (`Q36-QZ-F` right foreground `x/W = 0.838..1.000`, continuous back to south ramp toe!)
    sw_toe = stn.child((101.5, -119.5, 0.145), 0.0)
    sw_toe.box((0.0, -3.20, 0.07), (15.8, 0.82, 0.14), p["viaduct_pier"])
    sw_toe.box((0.0, -3.20, 0.62), (15.4, 0.52, 1.08), p["stn_stone"])
    sw_toe.box((0.0, -3.20, 1.20), (15.7, 0.64, 0.09), p["white_wall"])
    sw_toe.box((-7.45, 16.50, 0.07), (0.82, 40.0, 0.14), p["viaduct_pier"])
    sw_toe.box((-7.45, 16.50, 0.62), (0.52, 39.6, 1.08), p["stn_stone"])
    sw_toe.box((-7.45, 16.50, 1.20), (0.64, 39.9, 0.09), p["white_wall"])
    for ky_tj in (4.0, 12.0, 20.0, 28.0):
        sw_toe.box((-7.72, ky_tj, 0.62), (0.04, 0.04, 1.04), p["viaduct_pier"])
    for kx_tj in (-5.2, -1.8, 1.8, 5.2):
        sw_toe.box((kx_tj, -3.47, 0.62), (0.04, 0.02, 1.04), p["viaduct_pier"])
    sw_toe.box((-6.75, -3.48, 0.74), (0.62, 0.03, 0.44), p["sign_white"])
    sw_toe.cylinder((-6.75, -3.50, 0.74), (-6.75, -3.49, 0.74), 0.14, p["fascia_red"], 12)
    # Cream-white outdoor electrical distribution cabinet on SW plaza forecourt (`H06-QH-F` x/W=0.72 & `Q36-QZ-R` between South Stele & sunken exit!)
    sw_cab = stn.child((67.6, -128.2, 0.145), 0.0)
    sw_cab.box((0.0, 0.0, 0.12), (1.68, 0.80, 0.24), p["viaduct_pier"])
    sw_cab.box((0.0, 0.0, 1.10), (1.54, 0.68, 1.74), p["cream_trim"])
    sw_cab.box((0.0, 0.0, 2.00), (1.62, 0.74, 0.07), p["hub_silver"])
    sw_cab.box((0.0, -0.35, 1.10), (0.04, 0.02, 1.62), p["hub_dark"])

    # North-West forecourt stepped white entrance retaining low wall (`矮石墙: 清河站西广场`, `Q26-MT-R` left & `H06-GJ-R` bottom-left!)
    nw_sign = stn.child((-57.5, -122.5, 0.145), math.radians(-6.0))
    nw_sign.box((0.0, 0.0, 0.08), (10.35, 0.82, 0.16), p["stn_stone"])  # Stepped granite curb footing (`缘石`)
    nw_sign.box((0.0, 0.0, 0.80), (9.8, 0.54, 1.44), p["white_wall"])
    nw_sign.box((-3.6, -0.05, 0.56), (3.9, 0.62, 0.96), p["stn_stone"])
    # Angled NW embankment return wing wall (`Q26-MT-R` far left & `H06-GJ-R` left!)
    nw_sign.beam((4.75, 0.0, 0.74), (7.65, 1.85, 0.54), 0.48, 1.24, p["stn_stone"])
    nw_sign.beam((4.75, 0.0, 1.40), (7.65, 1.85, 1.18), 0.56, 0.09, p["hub_dark"])
    nw_sign.box((0.0, 0.0, 1.56), (10.05, 0.64, 0.09), p["hub_dark"])
    nw_sign.text_3d("清河站西广场", (1.1, -0.30, 0.98), 0.32, p["hub_dark"], local_yaw=0.0, max_width=6.4, bold=True, depth=0.025)
    nw_sign.text_3d("Qinghe Station", (1.1, -0.30, 0.58), 0.17, p["hub_dark"], local_yaw=0.0, max_width=5.8, bold=False, depth=0.015)
    for kx_nb in (-3.6, -1.2, 1.2, 3.6):
        nw_sign.cylinder((kx_nb, -0.95, 0.0), (kx_nb, -0.95, 0.62), 0.065, p["hub_dark"], 8)
        nw_sign.cylinder((kx_nb, -0.95, 0.62), (kx_nb, -0.95, 0.78), 0.067, p["amber_screen"], 8)
    nw_booth = stn.child((-64.2, -124.8, 0.145), math.radians(-6.0))
    nw_booth.box((0.0, 0.0, 0.48), (2.30, 1.82, 0.96), p["stn_stone"])
    nw_booth.box((0.0, 0.0, 1.66), (2.22, 1.74, 1.40), p["shop_glass"])
    for bx_c in (-1.08, 1.08):
        for by_c in (-0.84, 0.84):
            nw_booth.box((bx_c, by_c, 1.22), (0.14, 0.14, 2.38), p["hub_dark"])
    nw_booth.box((0.0, 0.0, 2.44), (2.52, 2.02, 0.16), p["hub_dark"])
    nw_psign = stn.child((-68.2, -127.6, 0.145), 0.05)
    nw_psign.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.58), 0.048, p["hub_silver"], 8)
    nw_psign.box((0.0, -0.05, 2.22), (0.68, 0.05, 0.76), p["hub_blue"])
    nw_psign.text_3d("P", (0.0, -0.09, 2.28), 0.34, p["sign_white"], local_yaw=0.0, max_width=0.48, bold=True, depth=0.015)

    # Group 4 (`Q26-MT-R` far left & `Q36-NB-F` foreground/midground, `Col 1-2` north forecourt):
    # (a) North stepped stone sunken-underpass retaining wall & white/silver post-and-rail balustrade (`Q26-MT-R` far left `x/W = 0.00..0.11`!)
    nw_sunk = stn.child((-71.8, -125.6, 0.145), math.radians(-6.0))
    nw_sunk.box((0.0, 0.0, 0.06), (8.6, 4.4, 0.12), p["viaduct_pier"])
    nw_sunk.box((0.0, -1.96, 0.56), (8.4, 0.40, 1.00), p["stn_stone"])
    nw_sunk.box((0.0, -1.96, 1.09), (8.56, 0.50, 0.08), p["white_wall"])
    nw_sunk.box((4.05, 0.0, 0.68), (0.42, 4.28, 1.24), p["stn_stone"])
    nw_sunk.box((4.05, 0.0, 1.33), (0.52, 4.38, 0.08), p["white_wall"])
    nw_sunk.box((-0.4, 0.1, 0.22), (7.2, 3.3, 0.24), p["gate_granite"])
    for zr_nw in (1.42, 1.20):
        nw_sunk.beam((-4.1, 1.96, zr_nw), (3.85, 1.96, zr_nw), 0.045, 0.045, p["white_wall"])
    for kx_nwr in range(-4, 4):
        nw_sunk.box((kx_nwr * 1.05, 1.96, 0.74), (0.06, 0.06, 1.36), p["white_wall"])
    # Sloped stone/planted embankment berm behind `nw_sign` & `nw_sunk` (`Q26-MT-R` left behind `清河站西广场` wall!)
    _prism8(
        stn,
        (-77.5, -118.5, 0.15), (-52.5, -118.5, 0.15), (-52.5, -106.5, 0.15), (-77.5, -106.5, 0.15),
        (-75.5, -115.2, 2.35), (-54.0, -115.2, 1.85), (-54.0, -107.0, 2.45), (-75.5, -107.0, 2.85),
        side_mat=p["stn_stone"],
        top_mat=p["plaza_hedge"],
        front_mat=p["stn_stone"],
    )
    # (b) North non-motorized parking apron low white U-rail, dark box-type transformer substation (`箱式变电站`), & low `3.0m` north walkway/bike shelter (`Q36-NB-F`!)
    for (ura0, ura1) in ((-97.5, -83.5), (-79.5, -65.5)):
        n_ub = max(2, int(round((ura1 - ura0) / 2.15)))
        ub_w = (ura1 - ura0) / n_ub
        for ku_b in range(n_ub + 1):
            ux_p = ura0 + ku_b * ub_w
            stn.box((ux_p, -145.6, 0.18), (0.24, 0.28, 0.07), p["gate_granite"])
            stn.box((ux_p, -145.6, 0.56), (0.06, 0.06, 0.76), p["white_wall"])
            if ku_b < n_ub:
                stn.box((ux_p + 0.5 * ub_w, -145.6, 0.86), (ub_w, 0.04, 0.045), p["white_wall"])
                stn.box((ux_p + 0.5 * ub_w, -145.6, 0.28), (ub_w, 0.04, 0.04), p["white_wall"])
                for ka_u in (0.25, 0.50, 0.75):
                    stn.box((ux_p + ka_u * ub_w, -145.6, 0.57), (0.03, 0.03, 0.56), p["white_wall"])
    nw_xfmr = stn.child((-94.2, -143.2, 0.145), 0.0)
    nw_xfmr.box((0.0, 0.0, 0.12), (3.96, 2.34, 0.24), p["stn_stone"])
    nw_xfmr.box((0.0, 0.0, 1.30), (3.72, 2.12, 2.16), p["interior_wall"])
    nw_xfmr.box((0.0, 0.0, 2.42), (3.98, 2.36, 0.10), p["hub_dark"])
    nw_xfmr.box((0.0, 0.0, 2.49), (4.04, 2.42, 0.04), p["campus_terra"])
    for sx_tr in (-0.78, 0.78):
        nw_xfmr.box((sx_tr, -1.07, 1.30), (1.36, 0.03, 1.84), p["gate_granite"])
        nw_xfmr.poly3d(((sx_tr - 0.16, -1.10, 1.24), (sx_tr + 0.16, -1.10, 1.24), (sx_tr, -1.10, 1.50)), p["sign_white"])
    nw_corr = stn.child((-98.2, -118.5, 0.145), 0.0)
    nw_corr.box((0.0, 0.0, 0.04), (14.8, 3.20, 0.08), p["stn_stone"])
    nw_corr.box((0.0, 0.0, 2.86), (15.0, 3.35, 0.12), p["hub_dark"])
    nw_corr.box((0.0, 0.0, 2.95), (15.2, 3.45, 0.06), p["alu_silver"])
    nw_corr.box((0.0, 1.48, 1.50), (14.2, 0.10, 2.52), p["stn_stone"])
    for kx_nc in (-6.8, -3.4, 0.0, 3.4, 6.8):
        for ky_nc in (-1.46, 1.46):
            nw_corr.box((kx_nc, ky_nc, 1.44), (0.14, 0.14, 2.80), p["hub_dark"])
    nw_corr.box((5.0, -1.50, 1.52), (0.86, 0.05, 1.38), p["amber_screen"])

    # Slim Plaza Wayfinding Totems positioned strictly outside the central concourse portal sightline
    for wx_wf, wy_wf, hd_txt, l1_txt, l2_txt in (
        (21.5, -96.0, "清河站西广场", "↑ 高铁进站口", "→ 地铁13号线"),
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

    # --- P10: West Square Granite-Curbed Planter Beds (`花池与缘石`) & Open Pedestrian Pass-Through Gaps (`通行缺口`) ---
    # Preserves: (1) 22.0m North-Central Plaza Entrance Gap (`x in [-28.5, -6.5]`, `Q26-MT-R` center),
    #            (2) Central Shelter-Back Planter (`x in [-4.2, +13.8], y = -128.0` behind East Bus Shelter),
    #            (3) 15.0m South Plaza Entrance Gap (`x in [+14.8, +29.8]`, centered on `d=336.5` red-lantern lamp `x=22.35` in `Q26-MT-F`!),
    #            (4) 34.8m Central Concourse Axis (`x in [-25.4, +27.4]`) + 13.8m lateral East-West cross-walkways (`y = -115, -90.5, -65.5`)!
    def _granite_planter_bed(px_c: float, py_c: float, pw: float, pd: float) -> None:
        # Outer flush granite gutter curb (`外缘石`) + raised chamfered stone coping (`花池台明压顶`) + inner soil/hedge & low dark rail
        stn.box((px_c, py_c, 0.19), (pw + 0.52, pd + 0.52, 0.09), p["viaduct_pier"])
        stn.box((px_c, py_c, 0.31), (pw, pd, 0.28), p["stn_stone"])
        stn.box((px_c, py_c, 0.47), (pw + 0.16, pd + 0.16, 0.06), p["cream_trim"])
        stn.box((px_c, py_c, 0.49), (pw - 0.92, pd - 0.92, 0.10), p["plaza_hedge"])
        hx, hy = 0.5 * pw - 0.38, 0.5 * pd - 0.38
        for ry_s in (-hy, hy):
            stn.beam((px_c - hx, py_c + ry_s, 0.58), (px_c + hx, py_c + ry_s, 0.58), 0.045, 0.045, p["hub_dark"])
        for rx_p in (-hx, 0.0, hx):
            for ry_p in (-hy, hy):
                stn.box((px_c + rx_p, py_c + ry_p, 0.52), (0.065, 0.065, 0.16), p["hub_dark"])

    # Outer plaza frontage planter beds flanking the two wide pedestrian plaza entrance gaps (`Q26-MT-F/R`)
    _granite_planter_bed(-44.1, -126.5, 13.6, 9.8)   # North-Front bed (between NW low wall `-57.5` & North Stele `-34.0`)
    _granite_planter_bed(4.8, -128.0, 17.6, 9.6)     # Shelter-Back bed (directly behind East Bus Shelter `x=0.4..11.4`, `Q26-MT-F/R`!)
    _granite_planter_bed(38.8, -126.5, 15.2, 9.8)    # South-Front bed (between South Entrance Gap `29.8` & South Stele `50.5`)

    # Low flush granite walkway border curbs (`步道导引缘石`) framing both pedestrian plaza entrance aprons (`Q26-MT-F` & `Q26-MT-R`)
    for x_curb in (-28.9, -6.1, 14.4, 30.2):
        stn.box((x_curb, -129.8, 0.175), (0.34, 11.2, 0.06), p["stn_stone"])

    # Inner flanking planter beds along North & South sides of the 34.8m central concourse pedestrian axis + South `Col 6-8` forecourt landscape beds (`Q36-QZ-R` & `H06-QH-F`!)
    for sx_pl in (-34.5, 36.5, 58.2):
        for ky_bed in (-103.0, -78.0, -53.0):
            _granite_planter_bed(sx_pl, ky_bed, 16.4 if sx_pl > 50.0 else 18.2, 11.2)
    _granite_planter_bed(76.2, -92.0, 12.6, 10.4)
    _granite_planter_bed(76.2, -66.0, 12.6, 10.4)

    for ky_pl in (-112.0, -94.0, -76.0, -56.0, -38.0):
        for sx_lp in (-16.2, 16.2, 48.0):
            if sx_lp > 40.0 and ky_pl in (-112.0, -38.0):
                continue
            stn.cylinder((sx_lp, ky_pl, 0.145), (sx_lp, ky_pl, 4.45), 0.08, p["hub_dark"], 8)
            stn.box((sx_lp - (0.38 if sx_lp > 0 else -0.38), ky_pl, 4.42), (0.82, 0.20, 0.10), p["hub_dark"])
            stn.box((sx_lp - (0.42 if sx_lp > 0 else -0.42), ky_pl, 4.35), (0.65, 0.14, 0.03), p["interior_light"])
    # Frontage dark L-head plaza lamps flanking both North-Central & South pedestrian entrance gaps (`Q26-MT-F/R`!)
    for ox_lp, oy_lp in ((-28.2, -133.5), (-6.6, -133.5), (15.0, -133.2), (29.6, -133.2), (47.5, -131.5)):
        stn.box((ox_lp, oy_lp, 2.28), (0.15, 0.15, 4.28), p["hub_dark"])
        stn.box((ox_lp, oy_lp - 0.36, 4.38), (0.16, 0.78, 0.09), p["hub_dark"])
        stn.box((ox_lp, oy_lp - 0.38, 4.32), (0.11, 0.62, 0.03), p["interior_light"])
    # Spaced granite perimeter bollards with generous 5.2m wide barrier-free center pass-through mouths at both entrance gaps!
    for kx_bl in (-26.5, -23.5, -11.5, -8.5, 16.8, 27.8):
        stn.cylinder((kx_bl, -134.2, 0.145), (kx_bl, -134.2, 0.88), 0.12, p["stn_stone"], 10)

    # Curbside blue highway guide sign `出口 ↑80m G7 京新高速` (`H06-GJ-F` x/W=0.20)
    g7s = stn.child((-45.0, -138.0, 0.145), 0.10)
    g7s.cylinder((-0.85, 0.0, 0.0), (-0.85, 0.0, 4.9), 0.08, p["hub_silver"], 8)
    g7s.cylinder((0.85, 0.0, 0.0), (0.85, 0.0, 4.9), 0.08, p["hub_silver"], 8)
    g7s.box((0.0, -0.05, 3.85), (2.35, 0.07, 2.55), p["hub_blue"])
    g7s.text_3d("出口", (0.0, -0.10, 4.62), 0.28, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.02)
    g7s.text_3d("↑ 80m", (0.0, -0.10, 4.10), 0.24, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.02)
    g7s.text_3d("G7", (0.0, -0.10, 3.45), 0.40, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.02)

    # Slender High-Mast Plaza Floodlights (`高杆投光灯塔`, compact open floodlight crown)
    for mx_t, my_t in ((-54.0, -60.0), (64.0, -44.0)):
        stn.cylinder((mx_t, my_t, 0.145), (mx_t, my_t, 30.2), 0.30, p["hub_silver"], 12, r2=0.13)
        for ang_i in range(8):
            ang = ang_i * (0.25 * math.pi)
            ang2 = (ang_i + 1) * (0.25 * math.pi)
            r_ring = 0.88
            stn.beam(
                (mx_t + r_ring * math.cos(ang), my_t + r_ring * math.sin(ang), 29.75),
                (mx_t + r_ring * math.cos(ang2), my_t + r_ring * math.sin(ang2), 29.75),
                0.08, 0.08, p["hub_dark"],
            )
            stn.box((mx_t + 0.94 * math.cos(ang), my_t + 0.94 * math.sin(ang), 29.86), (0.26, 0.22, 0.16), p["stn_roof"])

    # --- 2. Continuous G7 Expressway Viaduct & Authentic 3-Tier Segmented Sound Barrier (`x in [-132, +126]`) ---
    v_xc, v_len = -3.0, 258.0
    # Clean concrete box girder (Z=6.00..7.18) + cantilevered deck slab (Z=7.18..7.46)
    stn.box((v_xc, -20.5, 6.59), (v_len, 11.2, 1.18), p["viaduct_conc"])
    stn.box((v_xc, -20.5, 7.32), (v_len + 0.4, 12.8, 0.28), p["viaduct_conc"])
    # Concrete jersey parapets (Z=7.36..8.14)
    stn.box((v_xc, -26.62, 7.75), (v_len + 0.4, 0.62, 0.78), p["stn_stone"])
    stn.box((v_xc, -14.38, 7.75), (v_len + 0.4, 0.56, 0.78), p["stn_stone"])
    # 3-tier segmented acoustic barrier along West face:
    #   Tier 1: Lower light-grey solid acoustic panel (Z=8.14..8.58)
    stn.box((v_xc, -26.58, 8.36), (v_len, 0.18, 0.44), p["alu_silver"])
    #   Tier 2: Middle pale-blue translucent acoustic window band (Z=8.58..9.48) + slim mid-rail
    stn.box((v_xc, -26.58, 9.03), (v_len - 0.2, 0.14, 0.90), p["clear_glass"])
    stn.box((v_xc, -26.60, 9.03), (v_len, 0.20, 0.07), p["hub_silver"])
    #   Tier 3: Continuous bright-yellow upper acoustic fascia band (Z=9.48..9.98) + silver top cap (Z=9.98..10.08)
    stn.box((v_xc, -26.58, 9.73), (v_len, 0.20, 0.50), p["amber_screen"])
    stn.box((v_xc, -26.58, 10.03), (v_len + 0.4, 0.28, 0.10), p["hub_silver"])
    # Vertical dark-grey steel H-posts every 3.20 m across full 258 m viaduct span
    for kp_v in range(-41, 40):
        xv_post = kp_v * 3.20
        if -131.6 <= xv_post <= 125.6:
            stn.box((xv_post, -26.60, 9.08), (0.14, 0.28, 1.94), p["hub_dark"])

    # Paired rectangular bridge piers & bent caps (preserving the wide 42.8 m central portal span x in [-20.2, +20.2])
    for kx_vp in (-116.0, -92.0, -68.0, -46.0, -21.4, 21.4, 46.0, 68.0, 92.0, 116.0):
        pw = 2.35 if abs(abs(kx_vp) - 21.4) < 1.0 else 1.65
        for vy_p in (-23.8, -17.2):
            stn.box((kx_vp, vy_p, 2.90), (pw, 1.55, 5.55), p["viaduct_pier"])
        stn.box((kx_vp, -20.5, 5.68), (pw + 0.48, 11.4, 0.64), p["viaduct_conc"])

    # Sweeping North-West & South-West Elevated Drop-Off Ramps (`Group 5 匝道折墙`: true sloped-grade folded stone retaining embankment wall tapering cleanly to 0.36m nose!)
    n_ramp_pts = [(-76.0, -22.5, 6.65), (-88.0, -58.0, 4.70), (-104.0, -98.0, 2.55), (-115.0, -142.0, 0.42)]
    s_ramp_pts = [(76.0, -22.5, 6.65), (90.0, -33.0, 4.65), (112.0, -47.0, 2.45), (134.0, -62.5, 0.48)]
    for is_north_r, ramp_seq in ((True, n_ramp_pts), (False, s_ramp_pts)):
        for idx_r, ((x0, y0, z0), (x1, y1, z1)) in enumerate(zip(ramp_seq, ramp_seq[1:])):
            dx_rp, dy_rp = x1 - x0, y1 - y0
            seg_l = max(1e-6, math.hypot(dx_rp, dy_rp))
            r_yaw = math.atan2(dy_rp, dx_rp)
            # Local `+X` along ramp `(x0,y0)->(x1,y1)`; outward West/Plaza cheek face is `y_local = -4.15m` for South ramp, `+4.15m` for North ramp!
            sgn_out = 1.0 if is_north_r else -1.0
            if idx_r == 0:
                stn.beam((x0, y0, z0), (x1, y1, z1), 8.6, 1.18, p["viaduct_conc"])
                stn.beam((x0, y0 - 4.1, z0 + 0.82), (x1, y1 - 4.1, z1 + 0.82), 0.44, 0.84, p["stn_stone"])
                stn.beam((x0, y0 - 4.1, z0 + 1.26), (x1, y1 - 4.1, z1 + 1.26), 0.52, 0.08, p["white_wall"])
                stn.beam((x0, y0 - 4.1, z0 + 1.54), (x1, y1 - 4.1, z1 + 1.54), 0.14, 0.52, p["clear_glass"])
                stn.beam((x0, y0 - 4.1, z0 + 1.90), (x1, y1 - 4.1, z1 + 1.90), 0.18, 0.30, p["amber_screen"])
                stn.beam((x0, y0 + 4.15, z0 + 0.72), (x1, y1 + 4.15, z1 + 0.72), 0.16, 0.36, p["hub_silver"])
                xm, ym, zm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
                stn.box((xm, ym, 0.5 * (zm - 0.3)), (1.85, 6.2, max(1.0, zm - 0.4)), p["viaduct_pier"])
                if is_north_r:
                    r0_sc = stn.child((xm, ym, 0.145), r_yaw)
                    r0_sc.box((0.0, 3.65, 0.5 * max(1.0, zm - 0.35)), (seg_l + 0.3, 0.62, max(1.0, zm - 0.35)), p["viaduct_conc"])
            else:
                # Tapered Solid Folded Stone-Clad Retaining Embankment (`匝道折墙`: follows exact ramp slope `z0 -> z1`, zero blunt horizontal box!)
                r_sc = stn.child((x0, y0, 0.145), r_yaw)
                zt_a = max(0.30, z0 - 0.145)
                zt_b = max(0.24, z1 - 0.145)
                zp_a = zt_a + (0.96 if idx_r == 1 else 0.72)
                zp_b = zt_b + (0.72 if idx_r == 1 else 0.42)
                # Embankment core (`y in [-4.15, +4.15]`, top sloped from `zt_a` down to `zt_b`)
                _prism8(
                    r_sc,
                    (0.0, -4.12, 0.0), (0.0, 4.12, 0.0), (seg_l, 4.12, 0.0), (seg_l, -4.12, 0.0),
                    (0.0, -4.12, zt_a), (0.0, 4.12, zt_a), (seg_l, 4.12, zt_b), (seg_l, -4.12, zt_b),
                    side_mat=p["stn_stone"],
                    top_mat=p["viaduct_conc"],
                )
                # Sloped outer & inner stone parapet cheek-walls + crisp overhanging white stone coping ribbon (`折墙压顶白檐`)!
                for sgn_side_w in (-1.0, 1.0):
                    yw_lo = min(sgn_side_w * 3.74, sgn_side_w * 4.18)
                    yw_hi = max(sgn_side_w * 3.74, sgn_side_w * 4.18)
                    pa = zp_a if sgn_side_w == sgn_out else zt_a + 0.56
                    pb = zp_b if sgn_side_w == sgn_out else zt_b + 0.36
                    _prism8(
                        r_sc,
                        (0.0, yw_lo, zt_a), (0.0, yw_hi, zt_a), (seg_l, yw_hi, zt_b), (seg_l, yw_lo, zt_b),
                        (0.0, yw_lo, pa), (0.0, yw_hi, pa), (seg_l, yw_hi, pb), (seg_l, yw_lo, pb),
                        side_mat=p["stn_stone"],
                        top_mat=p["white_wall"],
                    )
                    r_sc.beam((0.0, sgn_side_w * 4.02, pa + 0.05), (seg_l, sgn_side_w * 4.02, pb + 0.05), 0.54, 0.10, p["white_wall"])
                if idx_r == 1 and is_north_r:
                    r_sc.beam((0.0, sgn_out * 4.02, zp_a + 0.26), (seg_l, sgn_out * 4.02, zp_b + 0.26), 0.14, 0.34, p["clear_glass"])
                    r_sc.beam((0.0, sgn_out * 4.02, zp_a + 0.50), (seg_l, sgn_out * 4.02, zp_b + 0.50), 0.18, 0.20, p["amber_screen"])
                for frac_rj in (0.25, 0.50, 0.75):
                    xr_j = frac_rj * seg_l
                    zr_j = (1.0 - frac_rj) * zp_a + frac_rj * zp_b
                    r_sc.box((xr_j, sgn_out * 4.20, 0.5 * zr_j), (0.05, 0.04, zr_j - 0.06), p["viaduct_pier"])
                # Sealed fold-knuckle pilaster at bend (`idx_r == 1 -> 2` fold corner)
                if idx_r == 1:
                    r_sc.box((seg_l, 0.0, 0.5 * zp_b), (1.16, 8.36, zp_b), p["stn_stone"])
                    r_sc.box((seg_l, 0.0, zp_b + 0.05), (1.28, 8.52, 0.10), p["white_wall"])

    # --- 3. Ground-Floor Concourse Podium Wings, 3-Span Wide Slim Entrance Canopy & Deep Recessed Porch (`P08`, verified in `Q26-MT-F/R`!) ---
    # Underside shadow recess on G7 girder soffit (`y = -20.5, Z = 5.96m`) distinguishing bridge soffit shadow from the station porch 8.6m behind!
    stn.box((v_xc, -20.5, 5.98), (v_len - 0.6, 10.6, 0.05), p["viaduct_pier"])

    # Outer ground-floor concourse wings (`x in [-81.4, -43.0]` and `[+43.0, +81.4]`) recessed behind stone pilasters
    # Group 4: Stepped granite podium plinth apron (`y = -2.2..+6.0m, Z = 0.15..0.38m`) + crisp `1.22m` light-stone dado course (`站房基座高差与重叠`)!
    for sgn_w in (-1.0, 1.0):
        xc_w = sgn_w * 62.20
        stn.box((xc_w, 21.4, 3.65), (38.4, 29.8, 7.05), p["interior_wall"])
        stn.box((xc_w, 21.0, 6.20), (38.8, 31.2, 1.80), p["stn_stone"])
        stn.box((xc_w, 1.95, 0.22), (39.0, 8.30, 0.15), p["stn_stone"])
        stn.box((xc_w, 2.35, 0.33), (38.8, 7.50, 0.10), p["cream_trim"])
        stn.box((xc_w, 5.76, 0.72), (38.8, 0.96, 0.88), p["stn_stone"])
        stn.box((xc_w, 5.70, 1.19), (39.0, 1.08, 0.09), p["white_wall"])
        stn.box((xc_w, 6.45, 3.16), (37.8, 0.16, 3.92), p["shop_glass"])
        stn.box((xc_w, 6.75, 3.16), (37.6, 0.24, 3.88), p["gate_granite"])
        for kp_w in range(6):
            xp_w = sgn_w * (43.4 + kp_w * 7.52)
            stn.box((xp_w, 5.42, 0.68), (1.16, 1.32, 0.96), p["cream_trim"])
            stn.box((xp_w, 5.65, 3.45), (0.96, 1.05, 6.62), p["stn_stone"])
            stn.box((xp_w, 5.12, 3.16), (0.28, 0.24, 3.98), p["hub_dark"])

    # Deep Shaded 3-Span Central Ground-Floor Concourse Vestibule (`x in [-43.2, +43.2], y in [6.8, 33.5]`)
    stn.box((0.0, 20.2, 0.172), (86.4, 27.2, 0.05), p["gate_granite"])
    stn.box((0.0, 32.8, 3.65), (86.6, 1.2, 7.00), p["gate_granite"])
    for sx_cw in (-43.0, 43.0):
        stn.box((sx_cw, 20.2, 3.65), (1.1, 27.2, 7.00), p["gate_granite"])
    stn.box((0.0, 20.2, 6.55), (86.0, 27.2, 0.24), p["gate_granite"])
    # Deep central hall warm ceiling glow (`y = 18..29m, x in [-5.8, +5.8]`) shining through the central transparent doorway (`Q26-MT-F/R`!)
    stn.box((0.0, 23.5, 6.32), (11.2, 10.5, 0.08), p["concourse_glow"])
    stn.box((0.0, 24.5, 3.20), (10.6, 0.25, 5.60), p["concourse_stone"])
    for cy_in in (15.5, 24.0):
        for cx_in in (-26.0, -11.5, 11.5, 26.0):
            stn.cylinder((cx_in, cy_in, 0.18), (cx_in, cy_in, 6.42), 0.46, p["interior_wall"], 12)
    stn.box((0.0, 31.8, 4.25), (18.4, 0.35, 2.20), p["gate_granite"])
    stn.box((0.0, 31.58, 4.78), (16.4, 0.08, 0.56), p["led_blue"])
    stn.text_3d("G2455  呼和浩特东  检票中", (0.0, 31.50, 4.78), 0.34, p["sign_white"], local_yaw=0.0, max_width=15.2, bold=True, depth=0.02)
    for kx_gt in (-13.5, -10.5, -3.5, -0.5, 2.5, 9.5, 12.5):
        stn.box((kx_gt, 12.2, 0.70), (0.28, 1.45, 1.00), p["gate_granite"])
        stn.box((kx_gt + 0.16, 12.2, 0.66), (0.05, 0.85, 0.68), p["fascia_red"])

    # Column-Aligned 3-Bay Slim Horizontal Ground-Floor Entrance Porch Canopy (`Col 3` `-36.6m` to `Col 6` `+36.6m`, `x in [-37.6, +37.6]` per `Q26-MT-F/R`!)
    # Preserves genuine open outer column bays `Col 1-3` & `Col 6-8` (`保留真实开口，不加无据雨棚`), with crisp silver-white fascia (`Z = 4.68..5.10m`) below G7 `6.00m` soffit!
    stn.box((0.0, 1.05, 4.86), (74.8, 13.0, 0.26), p["alu_silver"])
    stn.box((0.0, -5.36, 4.92), (75.2, 0.36, 0.34), p["stn_roof"])
    stn.box((0.0, 1.00, 5.05), (75.2, 13.3, 0.08), p["stn_roof"])
    stn.box((0.0, 1.15, 4.70), (74.2, 12.6, 0.06), p["gate_granite"])
    for sx_cp in (-36.6, -12.2, 12.2, 36.6):
        stn.box((sx_cp, -4.6, 2.42), (0.58, 0.58, 4.54), p["hub_dark"])
        stn.box((sx_cp, -4.6, 0.36), (0.78, 0.78, 0.44), p["stn_stone"])

    # --- P10: Main Entrance 3-Step Granite Podium Terrace (`Col 3` to `Col 6`, `x in [-37.6, +37.6]`) + 24.0m Flush Barrier-Free Central Concourse Threshold ---
    # Central `x in [-12.0, +12.0]` remains flush (`Z=0.145..0.176m`) so all porch pedestrians (`x in [-6.5, +5.5]`) walk obstruction-free!
    stn.box((0.0, 0.20, 0.162), (24.0, 13.6, 0.032), p["stn_stone"])
    for sgn_st in (-1.0, 1.0):
        xc_st = sgn_st * 25.10  # Wing step terrace `x in [12.6, 37.6]` & `[-37.6, -12.6]` (`25.0m` wide each side, aligned to `Col 3` & `Col 6`!)
        stn.box((xc_st, 0.10, 0.185), (25.0, 13.4, 0.08), p["stn_stone"])     # Step 1 (`y = -6.6..+6.8, Z_top = 0.225m`)
        stn.box((xc_st, 0.48, 0.265), (24.8, 12.64, 0.08), p["cream_trim"])   # Step 2 (`y = -5.84..+6.8, Z_top = 0.305m`)
        stn.box((xc_st, 0.86, 0.345), (24.6, 11.88, 0.08), p["stn_stone"])    # Step 3 (`y = -5.08..+6.8, Z_top = 0.385m`)
        for ys_ns, zs_ns in ((-6.58, 0.225), (-5.82, 0.305), (-5.06, 0.385)):
            stn.box((xc_st, ys_ns, zs_ns), (24.6, 0.06, 0.018), p["gate_granite"])
        # Low granite cheek-curb walls (`台阶侧向抱鼓缘石`) & mid-span stainless accessibility handrail
        for x_chk in (sgn_st * 12.45, sgn_st * 37.55):
            stn.box((x_chk, -2.80, 0.30), (0.36, 7.60, 0.31), p["stn_stone"])
            stn.box((x_chk, -2.80, 0.47), (0.42, 7.68, 0.04), p["cream_trim"])
        xh_r = sgn_st * 24.8
        stn.beam((xh_r, -6.55, 0.92), (xh_r, -4.95, 1.16), 0.05, 0.05, p["hub_silver"])
        for yh_p, zh_p in ((-6.50, 0.22), (-5.75, 0.30), (-5.00, 0.38)):
            stn.cylinder((xh_r, yh_p, zh_p), (xh_r, yh_p, zh_p + 0.74), 0.026, p["hub_silver"], 8)

    # Deep Recessed Porch Portal Frame (`y = 6.8..7.6m`), Open Warm-Lit Center Vestibule (`x in [-5.1, +5.1]`), & Multi-Bay Glazed Door Groups (`4-6` leaf range!)
    stn.box((0.0, 6.75, 4.38), (86.4, 1.30, 0.64), p["gate_granite"])
    stn.text_3d("西 进 站 口   West Entrance", (0.0, 6.06, 4.36), 0.30, p["sign_white"], local_yaw=0.0, max_width=12.4, bold=True, depth=0.02)
    portal_piers_x = (-42.6, -31.8, -21.2, -13.2, -5.2, 5.2, 13.2, 21.2, 31.8, 42.6)
    for xp_p in portal_piers_x:
        stn.box((xp_p, 6.85, 2.18), (0.86, 1.28, 4.06), p["stn_stone"] if abs(xp_p) > 20.0 else p["gate_granite"])
    door_bays = (
        (-42.0, -32.4, 5), (-31.2, -21.8, 5), (-20.6, -13.8, 4), (-12.6, -5.8, 4),
        (5.8, 12.6, 4), (13.8, 20.6, 4), (21.8, 31.2, 5), (32.4, 42.0, 5),
    )
    for xb_d0, xb_d1, n_leaves in door_bays:
        xc_d = 0.5 * (xb_d0 + xb_d1)
        wd_d = xb_d1 - xb_d0
        stn.box((xc_d, 7.52, 2.04), (wd_d, 0.16, 3.78), p["gate_granite"])
        stn.box((xc_d, 7.30, 2.04), (wd_d - 0.16, 0.08, 3.70), p["shop_glass"])
        stn.box((xc_d, 7.18, 2.96), (wd_d, 0.18, 0.11), p["hub_dark"])
        for kl_d in range(1, n_leaves):
            xd_m = xb_d0 + (kl_d / n_leaves) * wd_d
            stn.box((xd_m, 7.22, 1.52), (0.07, 0.14, 2.76), p["hub_dark"])

    # Forecourt Blue-and-White Passenger Service / Guide Kiosk in front of North-Central G7 Pier (`Q26-MT-F/R` & `H06-GJ-F`!)
    svc_k = stn.child((-12.4, -35.5, 0.145), 0.0)
    svc_k.box((0.0, 0.0, 0.46), (2.75, 1.95, 0.92), p["sign_white"])
    svc_k.box((0.0, 0.0, 0.88), (2.78, 1.98, 0.16), p["hub_blue"])
    svc_k.box((0.0, 0.0, 1.62), (2.66, 1.86, 1.32), p["clear_glass"])
    svc_k.box((0.0, 0.0, 2.38), (2.92, 2.12, 0.22), p["hub_blue"])
    for kx_sk in (-1.30, 1.30):
        for ky_sk in (-0.90, 0.90):
            svc_k.box((kx_sk, ky_sk, 1.24), (0.12, 0.12, 2.36), p["sign_white"])

    # --- 4. Trapezoidal Inclined Station Hall (`P06`: Inverse-Calibrated Graded 7-Bay Rhythm & Authentic 11.2m Wing Cantilever!) ---
    def _camber(xv: float) -> float:
        return 0.68 * max(0.0, 1.0 - min(1.0, abs(xv) / 84.0) ** 1.65)

    # Graded 7-bay structural rhythm anchored to G7 central portal piers (+-21.4m):
    # Central 3 concourse bays (`清·河·站`) = 24.4m, transitional bays 2 & 6 = 23.0m, outer bays 1 & 7 = 21.8m (total base span = 162.8m)
    _bay_spans_bot = (21.8, 23.0, 24.4, 24.4, 24.4, 23.0, 21.8)
    x_col_bot = [-81.4]
    for _sp in _bay_spans_bot:
        x_col_bot.append(round(x_col_bot[-1] + _sp, 3))
    x_col_knee = [round(xb * (76.2 / 81.4), 3) for xb in x_col_bot]   # 152.4 m at Z~27.3
    x_col_eave = [round(xb * (80.2 / 81.4), 3) for xb in x_col_bot]   # 160.4 m at front eave rafters

    y_wall_bot = 6.45
    y_wall_slope = 2.65 / 20.60  # Planar inclined West Curtain Wall recessed ~4.8-5.5m behind the 8 white structural columns!
    y_rear = 37.20
    z_wall_bot = 7.00
    z_rear_top = 23.05

    def _y_wall(z_val: float, _z_top_unused: float = 28.0) -> float:
        return y_wall_bot + (z_val - z_wall_bot) * y_wall_slope

    def _x_at_z(kb_idx: int, frac_u: float, z_val: float, z_top_val: float) -> float:
        t_w = (z_val - z_wall_bot) / max(1e-3, z_top_val - z_wall_bot)
        xb_u = x_col_bot[kb_idx] + frac_u * (x_col_bot[kb_idx + 1] - x_col_bot[kb_idx])
        xt_u = x_col_knee[kb_idx] + frac_u * (x_col_knee[kb_idx + 1] - x_col_knee[kb_idx])
        return xb_u + t_w * (xt_u - xb_u)

    # --- P09: Trapezoidal Tapered Interior Backing Core, Full-Span Slabs, Recessed Interior Shading & Ceiling Glow ---
    # Closes the 3.2-8.4m North/South gable void leaks of the old 146m box while keeping emissive light planes 5-10m inside the curtain wall!
    _prism8(
        stn,
        (-77.8, 15.2, 7.05), (77.8, 15.2, 7.05), (77.8, 34.8, 7.05), (-77.8, 34.8, 7.05),
        (-73.4, 15.8, 22.85), (73.4, 15.8, 22.85), (73.4, 34.8, 22.85), (-73.4, 34.8, 22.85),
        side_mat=p["interior_wall"],
        bot_mat=p["interior_wall"],
        top_mat=p["interior_wall"],
        front_mat=p["interior_wall"],
        back_mat=p["interior_wall"],
    )
    # Full-width elevated concourse floor slab (`Z = 13.26..13.66m`) & upper mezzanine gallery (`Z = 22.20..22.54m`) reaching both gables
    _prism8(
        stn,
        (-78.8, _y_wall(13.26) + 0.14, 13.26), (78.8, _y_wall(13.26) + 0.14, 13.26),
        (78.8, 36.8, 13.26), (-78.8, 36.8, 13.26),
        (-78.6, _y_wall(13.66) + 0.14, 13.66), (78.6, _y_wall(13.66) + 0.14, 13.66),
        (78.6, 36.8, 13.66), (-78.6, 36.8, 13.66),
        side_mat=p["stn_stone"],
        top_mat=p["concourse_stone"],
        bot_mat=p["interior_wall"],
    )
    _prism8(
        stn,
        (-75.2, _y_wall(22.20) + 0.16, 22.20), (75.2, _y_wall(22.20) + 0.16, 22.20),
        (75.2, 23.5, 22.20), (-75.2, 23.5, 22.20),
        (-75.0, _y_wall(22.54) + 0.16, 22.54), (75.0, _y_wall(22.54) + 0.16, 22.54),
        (75.0, 23.5, 22.54), (-75.0, 23.5, 22.54),
        side_mat=p["tan_band"],
        top_mat=p["interior_wall"],
        bot_mat=p["interior_wall"],
    )
    # Recessed interior concourse ceiling light coves (`y = 13.6..16.2m`, strictly 5.2m+ behind outer glass!)
    for xc_gl in (-52.0, -25.0, 0.0, 25.0, 52.0):
        stn.box((xc_gl, 13.8, 13.20), (16.5, 1.4, 0.06), p["interior_light"])
        stn.box((xc_gl, 14.6, 22.14), (17.5, 1.6, 0.06), p["concourse_glow"] if abs(xc_gl) <= 26.0 else p["interior_light"])

    # Closed hall bottom & sloped ceiling envelope + single-layer Eastern Rear Facade (`y_rear = 37.20m`, closing back-side void leaks)
    stn.quad(
        (x_col_bot[0], y_wall_bot, z_wall_bot), (x_col_bot[0], y_rear, z_wall_bot),
        (x_col_bot[7], y_rear, z_wall_bot), (x_col_bot[7], y_wall_bot, z_wall_bot),
        p["interior_wall"],
    )
    stn.quad(
        (x_col_bot[7], y_rear, z_wall_bot), (x_col_bot[0], y_rear, z_wall_bot),
        (x_col_knee[0], y_rear, z_rear_top), (x_col_knee[7], y_rear, z_rear_top),
        p["hub_glass"],
    )
    for z_rb, h_rb, m_rb in ((7.35, 0.70, "stn_stone"), (13.45, 0.56, "alu_silver"), (18.20, 0.42, "alu_silver"), (22.75, 0.56, "hub_dark")):
        tr_b = (z_rb - z_wall_bot) / (z_rear_top - z_wall_bot)
        xr_span = (1.0 - tr_b) * (x_col_bot[7] - x_col_bot[0]) + tr_b * (x_col_knee[7] - x_col_knee[0])
        stn.box((0.0, y_rear + 0.12, z_rb), (xr_span + 0.2, 0.24, h_rb), p[m_rb])
    for kr_m in range(8):
        stn.beam(
            (x_col_bot[kr_m], y_rear + 0.14, z_wall_bot),
            (x_col_knee[kr_m], y_rear + 0.14, z_rear_top),
            0.34, 0.28, p["hub_dark"],
        )

    for kb in range(7):
        xb0, xb1 = x_col_bot[kb], x_col_bot[kb + 1]
        xt0, xt1 = x_col_knee[kb], x_col_knee[kb + 1]
        zt0 = 27.28 + _camber(xt0)
        zt1 = 27.28 + _camber(xt1)
        yt0, yt1 = _y_wall(zt0), _y_wall(zt1)

        # Sloped hall top cap for this bay (`yt -> y_rear`, no internal vertical duplicate side-glass walls!)
        stn.quad((xt0, yt0, zt0), (xt1, yt1, zt1), (xt1, y_rear, z_rear_top), (xt0, y_rear, z_rear_top), p["interior_wall"])

        # --- Single-Layer Non-Overlapping West Curtain Wall Elevation Bands (`0` duplicate glass!) ---
        z_apron_hi = 9.36
        z_cl_lo, z_cl_hi = 9.36, 13.18
        z_sp1_hi = 13.72
        z_sp2_lo = 22.14 + 0.55 * _camber(0.5 * (xt0 + xt1))
        z_fr_lo = 22.58 + 0.55 * _camber(0.5 * (xt0 + xt1))

        def _quad_band(za: float, zb: float, y_off: float, mat_id: int) -> None:
            stn.quad(
                (_x_at_z(kb, 0.0, za, zt0), _y_wall(za) + y_off, za),
                (_x_at_z(kb, 1.0, za, zt1), _y_wall(za) + y_off, za),
                (_x_at_z(kb, 1.0, zb, zt1), _y_wall(zb) + y_off, zb),
                (_x_at_z(kb, 0.0, zb, zt0), _y_wall(zb) + y_off, zb),
                mat_id,
            )

        # 1) Lower podium apron spandrel (`Z = 7.00..9.36m`, behind G7 girder)
        _quad_band(z_wall_bot, z_apron_hi, 0.0, p["gate_granite"])
        stn.beam(
            (_x_at_z(kb, 0.01, z_apron_hi, zt0), _y_wall(z_apron_hi) - 0.14, z_apron_hi),
            (_x_at_z(kb, 0.99, z_apron_hi, zt1), _y_wall(z_apron_hi) - 0.14, z_apron_hi),
            0.30, 0.22, p["hub_dark"],
        )

        # 2) Zone C: Recessed 2nd-layer lower clear concourse clerestory glass (`柱后第二道下层明玻璃`, `y = _y_wall + 0.85m`, `Z = 9.36..13.18m`)
        _quad_band(z_cl_lo, z_cl_hi, 0.85, p["clear_glass"])
        # Intermediate horizontal transom in Zone C (`Z = 11.30m`)
        stn.beam(
            (_x_at_z(kb, 0.015, 11.30, zt0), _y_wall(11.30) + 0.72, 11.30),
            (_x_at_z(kb, 0.985, 11.30, zt1), _y_wall(11.30) + 0.72, 11.30),
            0.24, 0.16, p["hub_dark"],
        )

        # 3) Spandrel Band 1 (`层间带 1`, `Z = 13.18..13.72m`): 3D projecting concourse floor-slab silver-white fascia + dark shadow soffit return to 2nd-layer glass!
        _quad_band(z_cl_hi, z_sp1_hi, -0.06, p["alu_silver"])
        stn.beam(
            (_x_at_z(kb, 0.01, 13.48, zt0), _y_wall(13.48) - 0.24, 13.48),
            (_x_at_z(kb, 0.99, 13.48, zt1), _y_wall(13.48) - 0.24, 13.48),
            0.48, 0.36, p["stn_roof"],
        )
        stn.quad(
            (_x_at_z(kb, 0.01, z_cl_hi, zt0), _y_wall(z_cl_hi) - 0.10, z_cl_hi),
            (_x_at_z(kb, 0.99, z_cl_hi, zt1), _y_wall(z_cl_hi) - 0.10, z_cl_hi),
            (_x_at_z(kb, 0.99, z_cl_hi, zt1), _y_wall(z_cl_hi) + 0.95, z_cl_hi),
            (_x_at_z(kb, 0.01, z_cl_hi, zt0), _y_wall(z_cl_hi) + 0.95, z_cl_hi),
            p["gate_granite"],
        )

        # 4) Zone B: Recessed 2nd-layer upper main waiting-hall glass (`柱后第二道玻璃`, `y = _y_wall + 1.05m`, `Z = z_sp1_hi..z_sp2_lo`) behind exterior louver frame!
        _quad_band(z_sp1_hi, z_sp2_lo, 1.05, p["stn_glass"])
        _quad_band(18.25, z_sp2_lo - 0.08, 1.85, p["interior_wall"])
        # Structural horizontal 2nd-layer curtain-wall transoms (`第二道幕墙横梁`, `Z = 16.52, 19.34m`) on the recessed glass plane + outer louver carrier beams
        for z_tr in (16.52, 19.34):
            stn.beam(
                (_x_at_z(kb, 0.015, z_tr, zt0), _y_wall(z_tr) + 0.88, z_tr),
                (_x_at_z(kb, 0.985, z_tr, zt1), _y_wall(z_tr) + 0.88, z_tr),
                0.28, 0.18, p["hub_dark"],
            )

        # 5) Spandrel Band 2 (`层间带 2 / 檐下暗带下压顶梁`, `Z = z_sp2_lo..z_fr_lo`): Projecting silver-white louver cap cornice + deep dark soffit return!
        _quad_band(z_sp2_lo, z_fr_lo, -0.08, p["hub_dark"])
        stn.beam(
            (_x_at_z(kb, 0.008, z_fr_lo - 0.04, zt0), _y_wall(z_fr_lo) - 0.36, z_fr_lo - 0.04),
            (_x_at_z(kb, 0.992, z_fr_lo - 0.04, zt1), _y_wall(z_fr_lo) - 0.36, z_fr_lo - 0.04),
            0.54, 0.28, p["stn_roof"],
        )
        # Horizontal dark shadow soffit shelf stepping `1.55m` back from the louver cornice into the deep under-eave recess (`檐下进深退台`)!
        stn.quad(
            (_x_at_z(kb, 0.008, z_fr_lo, zt0), _y_wall(z_fr_lo) - 0.10, z_fr_lo),
            (_x_at_z(kb, 0.992, z_fr_lo, zt1), _y_wall(z_fr_lo) - 0.10, z_fr_lo),
            (_x_at_z(kb, 0.992, z_fr_lo, zt1), _y_wall(z_fr_lo) + 1.48, z_fr_lo),
            (_x_at_z(kb, 0.008, z_fr_lo, zt0), _y_wall(z_fr_lo) + 1.48, z_fr_lo),
            p["gate_granite"],
        )

        # Primary outer louver-frame structural mullions (`y_wall - 0.16`) + recessed 2nd-layer glass mullions (`y_wall + 0.92`) aligned behind each column line
        stn.beam((xb0, y_wall_bot - 0.16, z_wall_bot), (xt0, yt0 - 0.16, zt0 - 1.20), 0.38, 0.34, p["hub_dark"])
        stn.beam((xb0, y_wall_bot - 0.30, z_wall_bot + 0.2), (xt0, yt0 - 0.30, zt0 - 1.25), 0.13, 0.13, p["alu_silver"])
        stn.beam((xb0, y_wall_bot + 0.90, z_cl_lo), (xt0, yt0 + 0.90, z_fr_lo), 0.32, 0.28, p["gate_granite"])
        if kb == 6:
            stn.beam((xb1, y_wall_bot - 0.16, z_wall_bot), (xt1, yt1 - 0.16, zt1 - 1.20), 0.38, 0.34, p["hub_dark"])
            stn.beam((xb1, y_wall_bot - 0.30, z_wall_bot + 0.2), (xt1, yt1 - 0.30, zt1 - 1.25), 0.13, 0.13, p["alu_silver"])
            stn.beam((xb1, y_wall_bot + 0.90, z_cl_lo), (xt1, yt1 + 0.90, z_fr_lo), 0.32, 0.28, p["gate_granite"])

        # Deep Soffit-Root Shadow Cornice Pocket (`檐根深暗带`, `z = zt - 1.52 .. zt`, `y = _y_wall + 1.62m`, cleanly separating wood soffit from hall depth!)
        z_sh_lo0, z_sh_lo1 = zt0 - 1.52, zt1 - 1.52
        stn.quad(
            (_x_at_z(kb, 0.008, z_sh_lo0, zt0), _y_wall(z_sh_lo0) + 1.62, z_sh_lo0),
            (_x_at_z(kb, 0.992, z_sh_lo1, zt1), _y_wall(z_sh_lo1) + 1.62, z_sh_lo1),
            (_x_at_z(kb, 0.992, zt1 - 0.02, zt1), yt1 + 1.62, zt1 - 0.02),
            (_x_at_z(kb, 0.008, zt0 - 0.02, zt0), yt0 + 1.62, zt0 - 0.02),
            p["gate_granite"],
        )
        stn.beam(
            (_x_at_z(kb, 0.01, z_sh_lo0, zt0), _y_wall(z_sh_lo0) + 1.38, z_sh_lo0),
            (_x_at_z(kb, 0.99, z_sh_lo1, zt1), _y_wall(z_sh_lo1) + 1.38, z_sh_lo1),
            0.34, 0.20, p["gate_granite"],
        )

        # 6) Zone A: Deeply Recessed Shaded Under-Eave Dark Band (`檐下暗带`, `y = _y_wall + 1.45m`, `z = z_fr_lo .. zt - 1.52`)
        #    Dark bronze-umber recessed backing (`interior_wall`) + fine warm-bronze vertical acoustic slats (`tan_band`), never flushing with wood soffit!
        yf_lo0 = _y_wall(z_fr_lo) + 1.45
        yf_hi0, yf_hi1 = _y_wall(z_sh_lo0) + 1.45, _y_wall(z_sh_lo1) + 1.45
        xf_lo0 = _x_at_z(kb, 0.015, z_fr_lo, zt0)
        xf_lo1 = _x_at_z(kb, 0.985, z_fr_lo, zt1)
        xf_hi0 = _x_at_z(kb, 0.015, z_sh_lo0, zt0)
        xf_hi1 = _x_at_z(kb, 0.985, z_sh_lo1, zt1)
        _prism8(
            stn,
            (xf_lo0, yf_lo0, z_fr_lo),
            (xf_lo1, yf_lo0, z_fr_lo),
            (xf_lo1, yf_lo0 + 0.22, z_fr_lo),
            (xf_lo0, yf_lo0 + 0.22, z_fr_lo),
            (xf_hi0, yf_hi0, z_sh_lo0),
            (xf_hi1, yf_hi1, z_sh_lo1),
            (xf_hi1, yf_hi1 + 0.22, z_sh_lo1),
            (xf_hi0, yf_hi0 + 0.22, z_sh_lo0),
            side_mat=p["interior_wall"],
            front_mat=p["interior_wall"],
            back_mat=p["gate_granite"],
        )
        for ks_f in range(1, 16):
            uf = ks_f / 16.0
            zt_u = zt0 + uf * (zt1 - zt0)
            z_sh_u = zt_u - 1.52
            xs_lo = _x_at_z(kb, uf, z_fr_lo + 0.10, zt_u)
            xs_hi = _x_at_z(kb, uf, z_sh_u - 0.08, zt_u)
            stn.beam((xs_lo, _y_wall(z_fr_lo + 0.10) + 1.32, z_fr_lo + 0.10), (xs_hi, _y_wall(z_sh_u - 0.08) + 1.32, z_sh_u - 0.08), 0.10, 0.16, p["tan_band"])

        # 5 Vertical Sub-Mullions (outer silver louver carrier ribs at `y_wall - 0.22` + recessed 2nd-layer dark glass mullions at `y_wall + 0.94`)
        for jm in range(1, 6):
            um = jm / 6.0
            zt_m = zt0 + um * (zt1 - zt0)
            z_m_top = 22.52 + 0.55 * _camber(_x_at_z(kb, um, 22.52, zt_m))
            xm_b = _x_at_z(kb, um, 8.20, zt_m)
            xm_t = _x_at_z(kb, um, z_m_top, zt_m)
            stn.beam((xm_b, _y_wall(8.20) - 0.18, 8.20), (xm_t, _y_wall(z_m_top) - 0.18, z_m_top), 0.16, 0.18, p["hub_dark"])
            stn.beam((xm_b, _y_wall(8.20) - 0.28, 8.20), (xm_t, _y_wall(z_m_top) - 0.28, z_m_top), 0.09, 0.11, p["alu_silver"])
            stn.beam((xm_b, _y_wall(8.20) + 0.94, 9.38), (xm_t, _y_wall(z_m_top) + 0.94, z_m_top - 0.08), 0.22, 0.22, p["gate_granite"])

        for kl in range(10):
            z_lv = 14.04 + kl * ((z_sp2_lo - 0.34 - 14.04) / 9.0)
            xl0 = _x_at_z(kb, 0.020, z_lv, zt0)
            xl1 = _x_at_z(kb, 0.980, z_lv, zt1)
            ylv = _y_wall(z_lv) - 0.40
            lv_mat = p["stn_roof"] if kl % 2 == 0 else p["hub_silver"]
            stn.beam((xl0, ylv, z_lv), (xl1, ylv, z_lv), 0.42, 0.26, lv_mat)

    # Group 5: Recessed Exterior North & South Sloped Gable Curtain Walls (`0.78m` inward of `Col 1`/`Col 8` so end white slanted columns read in full 3D relief from NW/SW,
    # with wrap-around `Zone C` `9.36..16.52m` pale-silver-blue transparent concourse daylight band & horizontal sun-louver returns!)
    for sgn_g, xb_raw, xt_raw in ((-1.0, x_col_bot[0], x_col_knee[0]), (1.0, x_col_bot[7], x_col_knee[7])):
        zt_g = 27.28 + _camber(xt_raw)
        yt_g = _y_wall(zt_g)
        xb_g = xb_raw - sgn_g * 0.78
        xt_g = xt_raw - sgn_g * 0.74

        def _xg_at(z_v: float) -> float:
            return xb_g + ((z_v - z_wall_bot) / max(1e-3, zt_g - z_wall_bot)) * (xt_g - xb_g)

        def _yg_rear_cap(z_v: float) -> float:
            if z_v <= z_rear_top:
                return y_rear
            return yt_g + ((zt_g - z_v) / max(0.2, zt_g - z_rear_top)) * (y_rear - yt_g)

        def _gable_band(za: float, zb: float, mat_g: int) -> None:
            p0 = (_xg_at(za), _y_wall(za), za)
            p1 = (_xg_at(za), _yg_rear_cap(za), za)
            p2 = (_xg_at(zb), _yg_rear_cap(zb), zb)
            p3 = (_xg_at(zb), _y_wall(zb), zb)
            if sgn_g < 0:
                stn.quad(p1, p0, p3, p2, mat_g)
            else:
                stn.quad(p0, p1, p2, p3, mat_g)

        # (1) Lower podium apron (`7.00..9.36m`)
        _gable_band(z_wall_bot, 9.36, p["gate_granite"])
        # (2) Wrap-around Concourse Transparent Band (`站厅通透带`: `9.36..13.18m` & `13.72..16.52m` clear daylight glass separated by `13.45m` silver concourse slab!)
        _gable_band(9.36, 13.18, p["clear_glass"])
        _gable_band(13.18, 13.72, p["alu_silver"])
        _gable_band(13.72, 16.52, p["clear_glass"])
        # (3) Upper waiting-hall shaded louver glass (`16.52..23.05m`) & triangular apex (`23.05..zt_g`)
        _gable_band(16.52, z_rear_top, p["stn_glass"])
        p_ap0 = (_xg_at(z_rear_top), _y_wall(z_rear_top), z_rear_top)
        p_ap1 = (_xg_at(z_rear_top), y_rear, z_rear_top)
        p_ap2 = (xt_g, yt_g, zt_g)
        if sgn_g < 0:
            stn.poly3d((p_ap1, p_ap0, p_ap2), p["tan_band"])
        else:
            stn.poly3d((p_ap0, p_ap1, p_ap2), p["tan_band"])

        stn.beam((_xg_at(13.48) + sgn_g * 0.14, _y_wall(13.48), 13.48), (_xg_at(13.48) + sgn_g * 0.14, y_rear, 13.48), 0.36, 0.46, p["stn_roof"])
        for jm in range(1, 8):
            ty = jm / 8.0
            ym = yt_g + ty * (y_rear - yt_g)
            z_top_m = zt_g + ty * (z_rear_top - zt_g)
            stn.beam((xb_g + sgn_g * 0.12, ym, z_wall_bot + 0.2), (_xg_at(z_top_m) + sgn_g * 0.12, ym, z_top_m - 0.12), 0.20, 0.22, p["hub_dark"])
        for z_gt, m_gt, h_gt in ((9.36, "hub_dark", 0.18), (11.30, "hub_silver", 0.16), (15.10, "stn_roof", 0.20), (16.52, "alu_silver", 0.22), (18.40, "stn_roof", 0.20), (20.30, "hub_silver", 0.20), (22.20, "hub_dark", 0.22)):
            xg_t = _xg_at(z_gt) + sgn_g * 0.16
            stn.beam((xg_t, _y_wall(z_gt), z_gt), (xg_t, _yg_rear_cap(z_gt), z_gt), 0.26, h_gt, p[m_gt])

    # --- 5. Iconic Deep-Cantilevered Flying Roof (`P06`: Authentic 11.2m Wing Cantilever +-91.40m & Inverse-Calibrated Eave Height 31.88m!) ---
    # Strictly collinear North & South Gable edges (`yf=-17.25 -> yk=+9.10 -> yr=+38.50`):
    #   t_k = (9.10 - (-17.25)) / (38.50 - (-17.25)) = 26.35 / 55.75 = 0.47265 -> xk_end = 91.40 + 0.47265*(77.20 - 91.40) = 84.69!
    crown_profile = [0.00, 0.05, 0.15, 0.30, 0.36, 0.36, 0.30, 0.15, 0.05, 0.00]
    roof_stations = [
        {"xf": -91.40, "yf": -17.25, "zf": 32.16, "xk": -84.69, "yk": 9.10, "zk": 27.32, "xr": -77.20, "yr": 38.50, "zr": 23.12, "cr": crown_profile[0]}
    ]
    for k in range(8):
        xk = x_col_knee[k]
        xf = x_col_eave[k]
        xr = -72.8 + k * (145.6 / 7.0)
        roof_stations.append({
            "xf": xf, "yf": -17.25, "zf": 31.88 + _camber(xf),
            "xk": xk, "yk": 9.10,   "zk": 27.25 + _camber(xk),
            "xr": xr, "yr": 38.50,  "zr": 23.10 + 0.35 * _camber(xk),
            "cr": crown_profile[k + 1],
        })
    roof_stations.append(
        {"xf": 91.40, "yf": -17.25, "zf": 32.16, "xk": 84.69, "yk": 9.10, "zk": 27.32, "xr": 77.20, "yr": 38.50, "zr": 23.12, "cr": crown_profile[9]}
    )

    wing_taper = [0.00, 0.55, 0.88, 1.00, 1.00, 1.00, 1.00, 0.88, 0.55, 0.00]
    for seg_i in range(9):
        s0, s1 = roof_stations[seg_i], roof_stations[seg_i + 1]
        # Graded eave thickness (`P07 檐口厚薄`): 0.76m crisp wing tips -> 0.94m main bays -> 1.30m central 3-bay crown!
        fh0 = 0.76 + 0.18 * wing_taper[seg_i] + s0["cr"]
        fh1 = 0.76 + 0.18 * wing_taper[seg_i + 1] + s1["cr"]

        def _lerp_station(st: dict, frac_y: float) -> tuple[float, float, float]:
            return (
                st["xf"] + frac_y * (st["xk"] - st["xf"]),
                st["yf"] + frac_y * (st["yk"] - st["yf"]),
                st["zf"] + frac_y * (st["zk"] - st["zf"]),
            )

        f0_bevel = _lerp_station(s0, 0.026)
        f1_bevel = _lerp_station(s1, 0.026)
        f0_in = _lerp_station(s0, 0.058)
        f1_in = _lerp_station(s1, 0.058)

        # (a1) Lower 45-deg beveled metallic grey chin (`viaduct_conc`/`alu_silver` contrast against upper white fascia) + dark drip shadow groove!
        is_l_end, is_r_end = (seg_i == 0), (seg_i == 8)
        _prism8(
            stn,
            (f0_bevel[0], f0_bevel[1], s0["zf"] - 0.18),
            (f1_bevel[0], f1_bevel[1], s1["zf"] - 0.18),
            (f1_in[0], f1_in[1], f1_in[2] + 0.12),
            (f0_in[0], f0_in[1], f0_in[2] + 0.12),
            (s0["xf"], s0["yf"], s0["zf"] + 0.26),
            (s1["xf"], s1["yf"], s1["zf"] + 0.26),
            (f1_in[0], f1_in[1], f1_in[2] + 0.28),
            (f0_in[0], f0_in[1], f0_in[2] + 0.28),
            side_mat=p["viaduct_conc"],
            bot_mat=p["viaduct_conc"],
            top_mat=p["stn_roof"],
            front_mat=p["viaduct_conc"],
            back_mat=p["gate_granite"],
            emit_left=is_l_end,
            emit_right=is_r_end,
            emit_top=False,
        )
        # (a2) Upper crisp silver-white vertical/canted fascia band (smoothly tapered wing-to-crown fh0 -> fh1, zero step notches & zero internal seam duplicates!)
        _prism8(
            stn,
            (s0["xf"], s0["yf"], s0["zf"] + 0.26),
            (s1["xf"], s1["yf"], s1["zf"] + 0.26),
            (f1_in[0], f1_in[1], f1_in[2] + 0.28),
            (f0_in[0], f0_in[1], f0_in[2] + 0.28),
            (s0["xf"] * 1.001, s0["yf"] - 0.06, s0["zf"] + fh0 - 0.14),
            (s1["xf"] * 1.001, s1["yf"] - 0.06, s1["zf"] + fh1 - 0.14),
            (f1_in[0], f1_in[1], f1_in[2] + fh1 - 0.16),
            (f0_in[0], f0_in[1], f0_in[2] + fh0 - 0.16),
            side_mat=p["white_wall"],
            bot_mat=p["alu_silver"],
            top_mat=p["stn_roof"],
            front_mat=p["white_wall"],
            back_mat=p["hub_dark"],
            emit_left=is_l_end,
            emit_right=is_r_end,
            emit_bot=False,
        )
        # Continuous dark perimeter shadow reveal separating the white double-bevel fascia from the warm wood soffit!
        stn.beam(
            (f0_in[0], f0_in[1] + 0.08, f0_in[2] + 0.06),
            (f1_in[0], f1_in[1] + 0.08, f1_in[2] + 0.06),
            0.26, 0.14, p["gate_granite"],
        )

        # (b) Continuous sloped warm-wood soffit cantilever slab (`P07/P14`: bay-segmented acoustic coffers with deduplicated internal bulkheads!)
        _prism8(
            stn,
            (f0_in[0], f0_in[1], f0_in[2] + 0.16),
            (f1_in[0], f1_in[1], f1_in[2] + 0.16),
            (s1["xk"], s1["yk"], s1["zk"]),
            (s0["xk"], s0["yk"], s0["zk"]),
            (f0_in[0], f0_in[1], f0_in[2] + fh0 - 0.16),
            (f1_in[0], f1_in[1], f1_in[2] + fh1 - 0.16),
            (s1["xk"], s1["yk"], s1["zk"] + 0.76 + s1["cr"]),
            (s0["xk"], s0["yk"], s0["zk"] + 0.76 + s0["cr"]),
            side_mat=p["stn_roof"],
            bot_mat=p["stn_soffit"],
            top_mat=p["stn_roof"],
            front_mat=p["gate_granite"],
            back_mat=p["stn_roof"],
            emit_left=is_l_end,
            emit_right=is_r_end,
            emit_back=False,
        )

        # Segmented wood soffit coffer grid: 5 longitudinal purlin seams + 3 secondary transverse sub-ribs + dark bay-edge reveal grooves!
        for kp_sof in (0.17, 0.34, 0.51, 0.68, 0.85):
            p0_s = _lerp_station(s0, kp_sof)
            p1_s = _lerp_station(s1, kp_sof)
            stn.beam((p0_s[0], p0_s[1], p0_s[2] - 0.09), (p1_s[0], p1_s[1], p1_s[2] - 0.09), 0.24, 0.11, p["tan_band"])
        if 1 <= seg_i <= 7:
            for ku_sof in (0.25, 0.50, 0.75):
                q_fr = (
                    f0_in[0] + ku_sof * (f1_in[0] - f0_in[0]),
                    f0_in[1] + ku_sof * (f1_in[1] - f0_in[1]),
                    f0_in[2] + ku_sof * (f1_in[2] - f0_in[2]) + 0.08,
                )
                q_bk = (
                    s0["xk"] + ku_sof * (s1["xk"] - s0["xk"]),
                    s0["yk"],
                    s0["zk"] + ku_sof * (s1["zk"] - s0["zk"]) - 0.08,
                )
                stn.beam(q_fr, q_bk, 0.18, 0.09, p["tan_band"])

        # (c) Main sloped hall roof deck (`y = +9.10 .. +38.50`, deduplicated internal seam faces!)
        _prism8(
            stn,
            (s0["xk"], s0["yk"], s0["zk"]),
            (s1["xk"], s1["yk"], s1["zk"]),
            (s1["xr"], s1["yr"], s1["zr"]),
            (s0["xr"], s0["yr"], s0["zr"]),
            (s0["xk"], s0["yk"], s0["zk"] + 0.78 + s0["cr"]),
            (s1["xk"], s1["yk"], s1["zk"] + 0.78 + s1["cr"]),
            (s1["xr"], s1["yr"], s1["zr"] + 0.64),
            (s0["xr"], s0["yr"], s0["zr"] + 0.64),
            side_mat=p["stn_roof"],
            bot_mat=p["stn_soffit"],
            top_mat=p["stn_roof"],
            front_mat=p["stn_roof"],
            back_mat=p["stn_roof"],
            emit_left=is_l_end,
            emit_right=is_r_end,
            emit_front=False,
        )

    # Group 5: Crisp Shallow-Wing Collinear North & South Gable Double-Bevel Fascia (`0.72m` total edge matching `fh0=0.76m`, eliminating bulky NW bar!)
    for end_s, sgn_e in ((roof_stations[0], -1.0), (roof_stations[-1], 1.0)):
        stn.beam(
            (end_s["xf"] - sgn_e * 0.18, end_s["yf"] + 0.06, end_s["zf"] + 0.41),
            (end_s["xr"] - sgn_e * 0.18, end_s["yr"], end_s["zr"] + 0.44),
            0.52, 0.36, p["white_wall"],
        )
        stn.beam(
            (end_s["xf"] - sgn_e * 0.34, end_s["yf"] + 0.20, end_s["zf"] + 0.10),
            (end_s["xr"] - sgn_e * 0.34, end_s["yr"], end_s["zr"] + 0.14),
            0.56, 0.26, p["viaduct_conc"],
        )
        stn.beam(
            (end_s["xf"] - sgn_e * 0.68, end_s["yf"] + 0.56, end_s["zf"] - 0.03),
            (end_s["xr"] - sgn_e * 0.68, end_s["yr"], end_s["zr"] - 0.01),
            0.30, 0.18, p["gate_granite"],
        )

    # --- 6. 8 Grounded Single-Limb Bent White Columns (`P07`: Grounded Pedestal Feet, Sculpted Knee Haunch & Tapered Soffit Rafters!) ---
    for k in range(8):
        xb = x_col_bot[k]
        xk = x_col_knee[k]
        xf = x_col_eave[k]
        zk = 27.25 + _camber(xk)
        zf = 31.88 + _camber(xf)

        # Grounded stone-clad column landing pedestal (`可见斜柱落点基座`, `Z=0.15..2.15m`, `y=+0.24..0.38m`, strictly 14.6m BEHIND G7 viaduct!)
        x_foot = xb * 1.012
        stn.box((x_foot, 0.20, 0.28), (2.02, 2.12, 0.26), p["gate_granite"])
        stn.box((x_foot * 0.999, 0.26, 1.16), (1.76, 1.86, 1.52), p["stn_stone"])
        stn.box((x_foot * 0.997, 0.32, 2.02), (1.58, 1.68, 0.20), p["white_wall"])

        p_foot = (x_foot * 0.996, 0.36, 2.10)
        p_base = (xb, 0.90, 6.55)
        p_knee_lo = (xb + 0.88 * (xk - xb), 3.25, zk - 1.65)
        p_knee_mid = (xk + 0.12 * (xf - xk), 1.72, zk + 0.04)
        p_knee_hi = (xk + 0.26 * (xf - xk), -1.05, zk + 0.66)
        p_rafter_mid = (xk + 0.62 * (xf - xk), -8.25, 0.5 * (zk + 0.66 + zf - 0.20))
        p_eave_tip = (xf * 0.994, -15.75, zf - 0.20)

        # Lower ground-floor column shaft (visible beneath G7 bridge spans!) + main inclined upper column shaft + oblique 3D silver cheek chamfers (`斜柱读数`)!
        stn.beam(p_foot, p_base, 1.34, 1.46, p["white_wall"])
        stn.beam(p_base, p_knee_lo, 1.28, 1.38, p["white_wall"])
        stn.beam(p_knee_lo, p_knee_mid, 1.24, 1.22, p["white_wall"])
        stn.beam(p_knee_mid, p_knee_hi, 1.16, 1.02, p["white_wall"])
        for sgn_fl in (-0.66, 0.66):
            stn.beam(
                (p_base[0] + sgn_fl, p_base[1] + 0.14, p_base[2]),
                (p_knee_lo[0] + sgn_fl * 0.96, p_knee_lo[1] + 0.14, p_knee_lo[2]),
                0.10, 1.12, p["alu_silver"],
            )
        # Two-stage tapering soffit spine rafter (`1.04x0.78m -> 0.88x0.56m -> 0.72x0.38m` slim tip at eave!) + dark flanking shadow channels!
        stn.beam(p_knee_hi, p_rafter_mid, 1.02, 0.74, p["white_wall"])
        stn.beam(p_rafter_mid, p_eave_tip, 0.80, 0.44, p["white_wall"])
        for sgn_ch in (-0.64, 0.64):
            stn.beam(
                (p_knee_hi[0] + sgn_ch, p_knee_hi[1], p_knee_hi[2] + 0.22),
                (p_eave_tip[0] + sgn_ch * 0.82, p_eave_tip[1], p_eave_tip[2] + 0.14),
                0.14, 0.12, p["gate_granite"],
            )

        # Sculpted beam-column haunch node (`梁柱交接`) & structural tie-girders spanning across the `5.5-6.9m` colonnade back into the recessed curtain wall!
        stn.beam(p_knee_lo, (xk, _y_wall(zk) + 1.45, zk - 0.28), 0.86, 0.78, p["white_wall"])
        stn.beam((p_knee_lo[0], p_knee_lo[1] + 0.4, p_knee_lo[2] - 0.42), (xk, _y_wall(zk) + 1.40, zk - 0.68), 0.52, 0.32, p["gate_granite"])
        xm_mid = xb + 0.32 * (xk - xb)
        stn.beam((xm_mid, 1.65, 13.40), (xm_mid, _y_wall(13.40) + 0.85, 13.40), 0.50, 0.42, p["alu_silver"])
        stn.box((xm_mid, _y_wall(13.40) - 0.22, 13.40), (0.76, 0.34, 0.62), p["hub_dark"])

        for tr_lt in (0.28, 0.58, 0.86):
            lx_lt = p_knee_hi[0] + tr_lt * (p_eave_tip[0] - p_knee_hi[0])
            ly_lt = p_knee_hi[1] + tr_lt * (p_eave_tip[1] - p_knee_hi[1])
            lz_lt = p_knee_hi[2] + tr_lt * (p_eave_tip[2] - p_knee_hi[2]) - 0.42
            stn.box((lx_lt, ly_lt, lz_lt), (0.34, 0.34, 0.06), p["concourse_glow"])

    # --- 7. 3-Bay Station Name Signage (`清 · 河 · 站`: Mounted inside the Recessed `1.45m` Under-Eave Dark Shadow Band!) ---
    for bay_idx, ch_stn in ((2, "清"), (3, "河"), (4, "站")):
        zt_b = 27.28 + 0.5 * (_camber(x_col_knee[bay_idx]) + _camber(x_col_knee[bay_idx + 1]))
        z_ch = 24.32 + 0.55 * _camber(0.5 * (x_col_knee[bay_idx] + x_col_knee[bay_idx + 1]))
        x_ch = _x_at_z(bay_idx, 0.50, z_ch, zt_b)
        y_ch = _y_wall(z_ch) + 0.82
        stn.box((x_ch, y_ch + 0.36, z_ch), (4.20, 0.42, 0.24), p["gate_granite"])
        stn.text_3d(ch_stn, (x_ch, y_ch + 0.06, z_ch), 3.38, p["sign_white"], local_yaw=0.0, max_width=5.7, bold=True, depth=0.14)
        stn.text_3d(ch_stn, (x_ch, y_ch, z_ch), 3.28, p["fascia_red"], local_yaw=0.0, max_width=5.5, bold=True, depth=0.22)

    # Low Eastern Track Platform Canopy strictly behind the station hall (`y in [37.2, 46.2]`)
    stn.box((0.0, 41.6, 9.2), (168.0, 9.5, 2.8), p["hub_silver"])
    stn.box((0.0, 41.8, 11.1), (170.0, 10.2, 0.45), p["stn_roof"])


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
    """North Qinghe Transit Hub (`BD_009 H06-SN-F/R`, `P11`):
    Anchored to G7 northern viaduct piers (`(-12730.25, 14442.78)` & `(-12741.80, 14463.81)`), separating:
      - NW 2-story white wing (`清河交通枢纽`) & 2-story main hub pavilion with ground-floor white pier colonnade + recessed dark lobby,
      - East 1-story (`Z=5.0-5.7m`) crisp-white flat-fascia covered at-grade bus terminal opening + slender white cylindrical colonnade,
      - Physical concrete divider wall + W-beam guardrail keeping the at-grade bus portal (`Y=14454..14485`) 100% separate from the rising G7 ramp (`Y=14405..14428`)!
    """
    # 0. Relocated Compact Glass Passenger Waiting Shelter inside the North Hub Bus Boarding Island (`0` false NW-plaza wall in `Review_H06_GJ_R`!)
    _transparent_walkway_shelter(root, p, -12845.0, 14477.4, 13.5, length=8.8)

    # 1A. North-West 2-Story Crisp Pure-White Wing carrying `清河交通枢纽` (`H06-SN-F` far left `x/W = 0.01..0.17` & `Q36-NB-F` pure white cornice!)
    hub_nw_pts = [
        (-12905.78, 14580.06), (-12901.60, 14556.50), (-12883.80, 14526.50),
        (-12863.50, 14537.50), (-12872.00, 14593.50),
    ]
    hub_nw_poly = Polygon(hub_nw_pts).buffer(-1.1, join_style=1).buffer(1.1, join_style=1, quad_segs=5)
    _emit(root, hub_nw_poly, 0.145, 1.15, p["stn_stone"], CORE_SAFE)
    _emit(root, hub_nw_poly.buffer(-0.32), 1.15, 3.85, p["office_glass"], CORE_SAFE)
    # Predominantly solid pure-white 2F cladding (`white_wall`) with discrete narrow punched windows instead of dark office stripes!
    _emit(root, hub_nw_poly, 3.85, 8.82, p["white_wall"], CORE_SAFE)
    nw_w_yaw = math.atan2(14526.50 - 14556.50, -12883.80 - (-12901.60))
    nw_w_sc = root.child((-12892.7, 14541.5, 0.145), nw_w_yaw)
    for kx_nw_win in (-11.2, -5.6, 0.0, 5.6, 11.2):
        nw_w_sc.box((kx_nw_win, -0.04, 6.15), (1.72, 0.24, 1.48), p["hub_glass"])
    # Double-tier crisp white upper cornice band (`北枢纽双层白檐带`, `Z = 8.82..10.30m`)
    _emit(root, hub_nw_poly.buffer(-0.22), 8.82, 9.02, p["gate_granite"], CORE_SAFE)
    _emit(root, hub_nw_poly.buffer(0.22), 9.02, 10.12, p["white_wall"], CORE_SAFE)
    _emit(root, hub_nw_poly.buffer(0.30), 10.12, 10.30, p["stn_roof"], CORE_SAFE)

    nw_yaw = math.atan2(14526.50 - 14556.50, -12883.80 - (-12901.60))
    hs = root.child((-12892.5, 14541.5, 0.145), nw_yaw)
    hs.text_3d("清河交通枢纽", (0.0, -0.32, 8.15), 0.66, p["hub_dark"], local_yaw=0.0, max_width=13.5, bold=True, depth=0.05)
    hs.text_3d("Qinghe Public Transport Hub", (0.0, -0.32, 7.42), 0.28, p["hub_dark"], local_yaw=0.0, max_width=13.5, bold=False, depth=0.03)

    # 1B. Central 2-Story Rounded-Corner Crisp Pure-White Main Hub Pavilion behind Glass Elevator (`Q36-NB-F/R` & `H06-SN-F`!)
    hub_main_pts = [
        (-12885.80, 14517.50), (-12879.20, 14492.50), (-12870.50, 14484.80),
        (-12848.20, 14486.50), (-12841.50, 14491.50), (-12839.20, 14518.50),
        (-12854.50, 14542.00),
    ]
    hub_main_poly = Polygon(hub_main_pts).buffer(-1.45, join_style=1).buffer(1.45, join_style=1, quad_segs=6)
    # Deeply recessed ground-floor dark open bus-lobby core (`Z = 0.15..4.68m`) + outer ground-floor white pier colonnade
    _emit(root, hub_main_poly, 0.145, 0.34, p["stn_stone"], CORE_SAFE)
    _emit(root, hub_main_poly.buffer(-2.85), 0.34, 4.68, p["gate_granite"], CORE_SAFE)
    _emit(root, hub_main_poly.buffer(-2.45), 0.80, 4.10, p["shop_glass"], CORE_SAFE)
    _emit(root, hub_main_poly.buffer(-0.14), 4.54, 4.72, p["gate_granite"], CORE_SAFE)
    for px_hc, py_hc in (
        (-12883.8, 14512.5), (-12880.6, 14500.5), (-12877.6, 14491.8),
        (-12870.8, 14485.8), (-12863.2, 14486.2), (-12855.6, 14486.6), (-12848.2, 14487.2),
        (-12842.0, 14493.2),
    ):
        root.box((px_hc, py_hc, 0.40), (0.98, 0.98, 0.52), p["stn_stone"])
        root.box((px_hc, py_hc, 2.60), (0.84, 0.84, 3.92), p["white_wall"])
    # Upper 2nd-floor crisp pure-white architectural volume (`Z = 4.68..9.32m`) with localized SW corner window & narrow punched apertures (`Q36-NB-F` & `H06-SN-F`!)
    _emit(root, hub_main_poly, 4.68, 5.95, p["white_wall"], CORE_SAFE)
    sw_corner_win = hub_main_poly.buffer(-0.22).intersection(Point(-12875.5, 14489.5).buffer(7.8))
    _emit(root, hub_main_poly.difference(Point(-12875.5, 14489.5).buffer(7.5)), 5.95, 8.22, p["white_wall"], CORE_SAFE)
    _emit(root, sw_corner_win, 5.95, 8.22, p["hub_glass"], CORE_SAFE)
    _emit(root, hub_main_poly, 8.22, 9.32, p["white_wall"], CORE_SAFE)
    # Discrete recessed punched rectangular 2F windows along South (`Y ~ 14486`) & West (`X ~ -12883`) white walls
    s_hub_yaw = math.atan2(14486.50 - 14484.80, -12848.20 - (-12870.50))
    s_hub_sc = root.child((-12858.5, 14485.8, 0.145), s_hub_yaw)
    for kx_hw in (-6.8, -1.6, 3.6, 8.8):
        s_hub_sc.box((kx_hw, 0.04, 6.95), (1.85, 0.28, 1.56), p["hub_glass"])
    w_hub_yaw = math.atan2(14492.50 - 14517.50, -12879.20 - (-12885.80))
    w_hub_sc = root.child((-12882.5, 14505.0, 0.145), w_hub_yaw)
    for kx_ww in (-6.5, -1.5, 3.5):
        w_hub_sc.box((kx_ww, -0.04, 6.95), (1.75, 0.28, 1.56), p["hub_glass"])
    for xm_c, ym_c in ((-12877.8, 14492.2), (-12874.2, 14488.0), (-12870.4, 14485.6)):
        root.cylinder((xm_c, ym_c, 5.94), (xm_c, ym_c, 8.24), 0.08, p["hub_dark"], 8)
    # Sculpted projecting double-tier pure-white upper cornice parapet (`北枢纽白檐`, `Z_top = 10.74m`, towering ~2.38m ABOVE the `8.36m` North Glass Elevator!)
    _emit(root, hub_main_poly.buffer(-0.24), 9.32, 9.52, p["gate_granite"], CORE_SAFE)
    _emit(root, hub_main_poly.buffer(0.26), 9.52, 10.56, p["white_wall"], CORE_SAFE)
    _emit(root, hub_main_poly.buffer(0.34), 10.56, 10.74, p["stn_roof"], CORE_SAFE)

    # 2. Street-Front White-Grid Clear-Glass Vertical Elevator & Stepped Granite Ramp Base (`Q36-NB-R` `0.195..0.288` & `H06-SN-F` `0.545..0.605`!)
    #    Group 6: Lowered to `Z_top = 8.36 m` (strictly below `10.68 m` 2F white hub roof!) with crisp 3x3 white structural grid mullions & granite accessible ramp!
    el_yaw = math.radians(-148.5)
    elev = root.child((-12877.5, 14474.5, 0.145), el_yaw)
    elev.box((0.0, 0.0, 0.24), (5.36, 5.36, 0.48), p["stn_stone"])
    elev.box((0.0, 0.0, 0.51), (4.72, 4.72, 0.08), p["white_wall"])
    elev.box((0.0, 0.0, 4.28), (3.76, 3.76, 7.46), p["clear_glass"])
    elev.box((0.0, 0.26, 4.10), (1.92, 1.84, 7.10), p["alu_silver"])
    for cx_el in (-1.88, -0.63, 0.63, 1.88):
        for cy_el in (-1.88, 1.88):
            w_el = 0.24 if abs(abs(cx_el) - 1.88) < 0.05 else 0.13
            elev.box((cx_el, cy_el, 4.30), (w_el, 0.20, 7.54), p["white_wall"])
    for cy_el in (-1.88, -0.63, 0.63, 1.88):
        for cx_el in (-1.88, 1.88):
            w_el = 0.24 if abs(abs(cy_el) - 1.88) < 0.05 else 0.13
            elev.box((cx_el, cy_el, 4.30), (0.20, w_el, 7.54), p["white_wall"])
    for ze_r, he_r in ((2.65, 0.18), (5.35, 0.16), (7.88, 0.18)):
        elev.box((0.0, 0.0, ze_r), (3.94, 3.94, he_r), p["white_wall"])
    elev.box((0.0, 0.0, 8.10), (4.26, 4.26, 0.22), p["white_wall"])
    elev.box((0.0, 0.0, 8.24), (4.10, 4.10, 0.06), p["hub_silver"])
    # Accessible sloped granite ramp plinth + cheek curbs + twin stainless handrails (`H06-SN-F` & `Q36-NB-R`!)
    elev.beam((-3.95, -2.05, 0.04), (-0.35, -2.05, 0.46), 2.04, 0.24, p["stn_stone"])
    for uy_r in (-3.02, -1.08):
        elev.beam((-3.95, uy_r, 0.16), (-0.35, uy_r, 0.56), 0.16, 0.22, p["cream_trim"])
        elev.beam((-3.90, uy_r, 0.96), (-0.30, uy_r, 1.34), 0.05, 0.05, p["hub_silver"])
        elev.beam((-3.90, uy_r, 0.60), (-0.30, uy_r, 0.98), 0.035, 0.035, p["alu_silver"])
        for xr_p, zr_b in ((-3.75, 0.12), (-2.65, 0.23), (-1.55, 0.35), (-0.45, 0.46)):
            elev.cylinder((xr_p, uy_r, zr_b), (xr_p, uy_r, zr_b + 0.88), 0.025, p["hub_silver"], 6)

    # 3. L-Turned Light-Grey Coped Concrete Channel Side Wall (`通道侧墙`) & 90-deg Dark-Green Fence Corner (`围栏转角`, `H06-SN-F`!)
    n_chan_wall = LineString([
        (-12874.5, 14473.2), (-12872.2, 14468.2), (-12848.0, 14474.2), (-12819.0, 14481.2),
    ]).buffer(0.28, cap_style=2, join_style=2)
    _emit(root, n_chan_wall, 0.145, 1.48, p["viaduct_conc"], CORE_SAFE)
    _emit(root, n_chan_wall.buffer(0.07), 1.48, 1.60, p["stn_roof"], CORE_SAFE)

    _green_mesh_low_wall(
        root,
        [(-12877.8, 14464.2), (-12867.5, 14466.6), (-12870.2, 14473.8)],
        p["stn_stone"],
        p["green_mesh"],
        p["green_post"],
    )

    # 4. Physical Divider Wall & Extended W-Beam Corrugated Guardrail Separating At-Grade Bus Portal (`Y=14454..14485`) from Rising Ramp (`Y=14405..14428`)!
    s_chan_wall = LineString([(-12880.5, 14443.8), (-12852.0, 14450.5), (-12821.0, 14457.5)]).buffer(0.32, cap_style=2)
    _emit(root, s_chan_wall, 0.145, 1.54, p["viaduct_conc"], CORE_SAFE)
    _emit(root, s_chan_wall.buffer(0.07), 1.54, 1.66, p["stn_roof"], CORE_SAFE)

    w_guard_pts = [(-12880.0, 14435.5), (-12862.0, 14438.2), (-12842.0, 14435.8), (-12826.0, 14431.2)]
    for (gx0, gy0), (gx1, gy1) in zip(w_guard_pts, w_guard_pts[1:]):
        g_len = math.hypot(gx1 - gx0, gy1 - gy0)
        g_yaw = math.atan2(gy1 - gy0, gx1 - gx0)
        g_sc = root.child((gx0, gy0, 0.16), g_yaw)
        g_sc.beam((0.0, 0.0, 0.58), (g_len, 0.0, 0.58), 0.12, 0.32, p["hub_silver"])
        for kp_g in range(int(round(g_len / 2.2)) + 1):
            xp_g = min(g_len, kp_g * 2.2)
            g_sc.cylinder((xp_g, 0.10, 0.0), (xp_g, 0.10, 0.76), 0.06, p["hub_silver"], 8)

    # 5. Inner-Courtyard East 1-Story Covered Bus Terminal Canopy & Slender White Cylindrical Colonnade (`H06-SN-F` `x/W = 0.675..0.815`!)
    #    Group 6 (`Q36-NB-R` vs `Eval_NB_R`): Strictly retracted to `X >= -12848.5` (east inner courtyard ONLY, never sticking out in front of 2F white hub or slicing glass elevator,
    #    opening a clean sky & rising-ramp separation gap so North Hub and Qinghe Station never fuse into one wall!)
    bus_canopy = Polygon([
        (-12848.5, 14485.8), (-12817.5, 14492.8), (-12822.5, 14514.5), (-12853.5, 14507.2),
    ])
    _emit(root, bus_canopy.buffer(-0.18), 4.56, 4.72, p["gate_granite"], CORE_SAFE)
    _emit(root, bus_canopy, 4.72, 5.26, p["white_wall"], CORE_SAFE)
    _emit(root, bus_canopy.buffer(0.10), 5.26, 5.34, p["stn_roof"], CORE_SAFE)
    bus_back_core = Polygon([
        (-12843.0, 14501.5), (-12819.5, 14506.8), (-12822.0, 14515.5), (-12844.5, 14509.8),
    ])
    _emit(root, bus_back_core, 0.15, 4.62, p["gate_granite"], CORE_SAFE)
    for cx_p, cy_p in (
        (-12845.5, 14487.8), (-12833.2, 14490.6), (-12820.5, 14493.5),
        (-12846.8, 14498.8), (-12834.2, 14501.8), (-12821.8, 14504.6),
    ):
        root.cylinder((cx_p, cy_p, 0.15), (cx_p, cy_p, 0.54), 0.27, p["gate_granite"], 12)
        root.cylinder((cx_p, cy_p, 0.54), (cx_p, cy_p, 4.64), 0.21, p["white_wall"], 12)
    # Group 5 (`辨清天际缺口，院内不可见部分不建，保留客车通道`): Removed unverified inner-yard brown box `depot_annex` that falsely blocked the skyline gap!


def _build_hub_distant_skyline_and_south_overpass(root, p: dict, bldg_keepout) -> None:
    """Enrich sparse northern & southern hub horizon (`BJ12/acceptance.md`: `枢纽远景仍稀疏`, verified in `H06-SN` & `H06-ZY`!)."""
    # 1. Iconic 13F Vertical-Finned High-Rise Office Tower (`带竖鳍高楼: 站位、宽度与冠部`, `P12` 5-camera triangulated!)
    #    Triangulated to `(-12655.0, 14510.0)` (`37.6m x 27.0m`, yaw `28.8 deg`):
    #      - `Test03_H06_SN_F` (`H06-SN-F`): `x/W = 0.56..0.62` directly right of glass elevator above the 1F white bus canopy!
    #      - `Review_H06_GJ_R` (`H06-GJ-R`): `x/W = 0.125..0.158` peeking right underneath Qinghe Station's North Flying Eave!
    #      - `Test_H06_GJ_F` & `Audit_H06_QH` & `Test03_Q26_MT_F`: cleanly occluded behind Qinghe Station's North Roof (`0` false West-Square sky block!)
    tw_cx, tw_cy, tw_hx, tw_hy, tw_ang = -12628.5, 14488.5, 16.2, 12.2, 28.8
    ne_tower = Point_box(tw_cx, tw_cy, tw_hx, tw_hy, tw_ang).difference(bldg_keepout)
    _emit(root, ne_tower, 0.14, 4.6, p["stn_stone"], CORE_SAFE)
    for fi_t in range(10):
        z0_t = 4.6 + fi_t * 3.52
        _emit(root, ne_tower, z0_t, z0_t + 0.50, p["alu_silver"], CORE_SAFE)
        _emit(root, ne_tower.buffer(-0.24), z0_t + 0.50, z0_t + 3.35, p["hub_glass"], CORE_SAFE)
        _emit(root, ne_tower, z0_t + 3.35, z0_t + 3.52, p["stn_roof"], CORE_SAFE)
    # Architectural Crown (`冠部`: glazed louver parapet `Z = 39.8..43.2m`, tucked 100% beneath Qinghe North Flying Eave in `Review_H06_GJ_R`!)
    _emit(root, ne_tower.buffer(-0.12), 39.80, 42.65, p["hub_glass"], CORE_SAFE)
    for z_cr in (40.35, 41.15, 41.95):
        _emit(root, ne_tower.buffer(0.08), z_cr, z_cr + 0.20, p["stn_roof"], CORE_SAFE)
    _emit(root, ne_tower.buffer(0.30), 42.65, 43.22, p["stn_roof"], CORE_SAFE)
    _emit(root, ne_tower.buffer(-2.90), 43.22, 45.45, p["alu_silver"], CORE_SAFE)
    # Projecting Vertical Silver-White Facade Fins (`竖鳍`, `H06-SN-F` & `H06-GJ-R` signature vertical mullion blades!)
    tw_node = root.child((tw_cx, tw_cy, 0.14), math.radians(tw_ang))
    for kf_x in range(-4, 5):
        xf_fin = kf_x * 3.45
        for yf_face in (-tw_hy - 0.22, tw_hy + 0.22):
            tw_node.box((xf_fin, yf_face, 23.8), (0.30, 0.54, 38.6), p["stn_roof"])
    for kf_y in range(-3, 4):
        yf_fin = kf_y * 3.35
        for xf_face in (-tw_hx - 0.22, tw_hx + 0.22):
            tw_node.box((xf_face, yf_fin, 23.8), (0.54, 0.30, 38.6), p["stn_roof"])
    # Right-side rooftop architectural spire mast (`H06-SN-F` right edge of tower crown!)
    tw_node.cylinder((-tw_hx + 2.8, -tw_hy + 2.6, 43.1), (-tw_hx + 2.8, -tw_hy + 2.6, 50.8), 0.34, p["stn_roof"], 8, r2=0.10)

    # 2. Sweeping Curved Concrete Southern Overpass Ramp Viaduct east of Shangdi East Rd (`P13-P16`, `H06-ZY-R` center & `Q36-CY-R` upper-right!)
    #    Strictly preserves existing 7 `(X, Y)` polyline coordinates & mileage (`0.000 m^2` road overlap), using continuous mitered curved box-girder + overhanging coping + single-shaft T-hammerhead piers!
    s_ov_xy = [
        (-12662.0, 14232.0),
        (-12698.0, 14218.0),
        (-12718.5, 14198.0),
        (-12709.5, 14176.5),
        (-12693.5, 14144.5),
        (-12675.0, 14113.5),
        (-12655.5, 14081.0),
    ]
    # Calibrated `trial02_viaduct_fit`: realistic continuous overpass clearance (`z_soffit = 6.74..6.04m`, `Z_top = 9.42..8.72m` < G7 `10.08m` barrier)
    s_ov_z_soffit = [6.74, 6.66, 6.56, 6.46, 6.34, 6.20, 6.04]
    seg_norms: list[tuple[float, float]] = []
    seg_yaws: list[float] = []
    for (x0, y0), (x1, y1) in zip(s_ov_xy, s_ov_xy[1:]):
        dx_s, dy_s = x1 - x0, y1 - y0
        ln_s = max(1e-6, math.hypot(dx_s, dy_s))
        seg_norms.append((dy_s / ln_s, -dx_s / ln_s))  # Outward west normal (`+u` faces Shangdi East Rd)
        seg_yaws.append(math.atan2(dy_s, dx_s))

    vtx_miters: list[tuple[float, float]] = []
    for iv in range(len(s_ov_xy)):
        if iv == 0:
            vtx_miters.append(seg_norms[0])
        elif iv == len(s_ov_xy) - 1:
            vtx_miters.append(seg_norms[-1])
        else:
            n_prev, n_curr = seg_norms[iv - 1], seg_norms[iv]
            bx_m, by_m = n_prev[0] + n_curr[0], n_prev[1] + n_curr[1]
            bl_m = max(1e-6, math.hypot(bx_m, by_m))
            ux_m, uy_m = bx_m / bl_m, by_m / bl_m
            scale_m = min(1.35, 1.0 / max(0.45, ux_m * n_curr[0] + uy_m * n_curr[1]))
            vtx_miters.append((ux_m * scale_m, uy_m * scale_m))

    n_ov_segs = len(s_ov_xy) - 1
    h_belly, h_wing, h_para, h_cope = 1.16, 0.24, 1.10, 0.18  # `trial02` calibrated `2.68m` girder + cantilevered wing + white parapet + coping
    for idx_ov in range(n_ov_segs):
        x0, y0 = s_ov_xy[idx_ov]
        x1, y1 = s_ov_xy[idx_ov + 1]
        zs0, zs1 = s_ov_z_soffit[idx_ov], s_ov_z_soffit[idx_ov + 1]
        m0x, m0y = vtx_miters[idx_ov]
        m1x, m1y = vtx_miters[idx_ov + 1]
        is_first, is_last = (idx_ov == 0), (idx_ov == n_ov_segs - 1)

        def _ov_ribbon(
            u0_bot: float, u1_bot: float, dz_bot: float,
            u0_top: float, u1_top: float, dz_top: float,
            side_m: int, bot_m: int | None = None, top_m: int | None = None,
            sub_n: int = 4,
        ) -> None:
            for ks_ov in range(sub_n):
                ta = ks_ov / sub_n
                tb = (ks_ov + 1) / sub_n
                xa, ya, zsa = x0 + ta * (x1 - x0), y0 + ta * (y1 - y0), zs0 + ta * (zs1 - zs0)
                xb_s, yb_s, zsb = x0 + tb * (x1 - x0), y0 + tb * (y1 - y0), zs0 + tb * (zs1 - zs0)
                max_a, may_a = m0x + ta * (m1x - m0x), m0y + ta * (m1y - m0y)
                max_b, may_b = m0x + tb * (m1x - m0x), m0y + tb * (m1y - m0y)
                _prism8(
                    root,
                    (xa + u0_bot * max_a, ya + u0_bot * may_a, zsa + dz_bot),
                    (xa + u1_bot * max_a, ya + u1_bot * may_a, zsa + dz_bot),
                    (xb_s + u1_bot * max_b, yb_s + u1_bot * may_b, zsb + dz_bot),
                    (xb_s + u0_bot * max_b, yb_s + u0_bot * may_b, zsb + dz_bot),
                    (xa + u0_top * max_a, ya + u0_top * may_a, zsa + dz_top),
                    (xa + u1_top * max_a, ya + u1_top * may_a, zsa + dz_top),
                    (xb_s + u1_top * max_b, yb_s + u1_top * may_b, zsb + dz_top),
                    (xb_s + u0_top * max_b, yb_s + u0_top * may_b, zsb + dz_top),
                    side_mat=side_m,
                    bot_mat=bot_m,
                    top_mat=top_m,
                    emit_front=(is_first and ks_ov == 0),
                    emit_back=(is_last and ks_ov == sub_n - 1),
                )

        # (a) Trapezoidal recessed dark-shaded concrete box-girder belly (`梁腹暗面`)
        _ov_ribbon(-2.48, 2.48, 0.0, -2.82, 2.82, h_belly, p["viaduct_conc"], bot_m=p["viaduct_pier"], top_m=p["viaduct_conc"])
        # (b) Cantilevered deck slab wings overhanging `1.48m` past box-girder web (`翼板挑出折影`)
        z_w0, z_w1 = h_belly, h_belly + h_wing
        _ov_ribbon(-4.28, 4.28, z_w0, -4.32, 4.32, z_w1, p["viaduct_conc"], bot_m=p["viaduct_pier"], top_m=p["viaduct_conc"])
        # (c) Continuous mitered off-white concrete parapets + overhanging crisp white upper coping cornice (`外挑白檐边`, zero V-notches!)
        z_p1 = z_w1 + h_para
        z_c1 = z_p1 + h_cope
        for sgn_p in (-1.0, 1.0):
            u_in = sgn_p * 3.90
            u_out = sgn_p * 4.32
            u_c_in = sgn_p * 3.86
            u_c_out = sgn_p * 4.48
            _ov_ribbon(min(u_in, u_out), max(u_in, u_out), z_w1, min(u_in, u_out), max(u_in, u_out), z_p1, p["cream_trim"], top_m=p["white_wall"])
            _ov_ribbon(min(u_c_in, u_c_out), max(u_c_in, u_c_out), z_p1, min(u_c_in, u_c_out), max(u_c_in, u_c_out), z_c1, p["white_wall"], bot_m=p["stn_stone"], top_m=p["stn_roof"])

        # Stout Single-Shaft T-Shaped Hammerhead Concrete Pier (`独柱T形大悬臂盖梁墩`, `Q36-CY-R` & `H06-ZY-R`!)
        xm, ym, zsm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (zs0 + zs1)
        nx_w, ny_w = seg_norms[idx_ov]
        yaw_ov = seg_yaws[idx_ov]
        pier_sc = root.child((xm, ym, 0.14), yaw_ov)
        z_cap_top = max(2.2, zsm - 0.28)  # Bearing pad space (`0.14m` above `0.14m` ground base)
        z_cap_root = max(1.4, z_cap_top - 1.24)
        z_cap_tip = max(1.6, z_cap_top - 0.62)
        # Central stout chamfered single pier shaft (`1.74m` longitudinal x `1.98m` transverse) + footing plinth
        pier_sc.box((0.0, 0.0, 0.12), (2.12, 2.34, 0.24), p["stn_stone"])
        pier_sc.box((0.0, 0.0, 0.5 * z_cap_root), (1.74, 1.98, z_cap_root), p["viaduct_pier"])
        # Central hammerhead block (`y in [-1.14, +1.14]`) + symmetric flared trapezoidal cantilevered T-arms (`y in [+-1.14, +-3.76]`)
        pier_sc.box((0.0, 0.0, 0.5 * (z_cap_root + z_cap_top)), (1.88, 2.28, z_cap_top - z_cap_root), p["viaduct_conc"])
        for sgn_arm in (-1.0, 1.0):
            ya_in, ya_out = sgn_arm * 1.14, sgn_arm * 3.76
            ylo0, yhi0 = min(ya_in, ya_out), max(ya_in, ya_out)
            z_b_lo = z_cap_root if sgn_arm > 0 else z_cap_tip
            z_b_hi = z_cap_tip if sgn_arm > 0 else z_cap_root
            _prism8(
                pier_sc,
                (-0.92, ylo0, z_b_lo), (0.92, ylo0, z_b_lo), (0.92, yhi0, z_b_hi), (-0.92, yhi0, z_b_hi),
                (-0.92, ylo0, z_cap_top), (0.92, ylo0, z_cap_top), (0.92, yhi0, z_cap_top), (-0.92, yhi0, z_cap_top),
                side_mat=p["viaduct_conc"],
                bot_mat=p["viaduct_pier"],
                top_mat=p["viaduct_conc"],
            )
            # Light-stone T-cap outer end fascia (`盖梁端头浅色收口`) & dark elastomeric bearing pads (`支座垫石`)
            pier_sc.box((0.0, sgn_arm * 3.70, z_cap_top - 0.31), (1.92, 0.16, 0.62), p["cream_trim"])
            pier_sc.box((0.0, sgn_arm * 1.82, z_cap_top + 0.07), (1.08, 0.88, 0.14), p["gate_granite"])
        # Parapet expansion-joint collar block + white PVC under-cap drainage pipe (`Q36-CY-R` foreground pier detail!)
        pier_sc.box((0.0, -4.18, zsm - 0.14 + 0.66 * (h_belly + h_wing + h_para)), (0.86, 0.56, h_para + h_wing + 0.32), p["white_wall"])
        pier_sc.beam((0.96, -3.50, z_cap_tip - 0.08), (0.96, -1.06, z_cap_root - 0.10), 0.12, 0.12, p["white_wall"])
        pier_sc.cylinder((0.96, -1.02, 0.10), (0.96, -1.02, z_cap_root - 0.06), 0.072, p["white_wall"], 8)

        # Curved bridge-deck lamp pole mounted above parapet collar
        lx_ov, ly_ov = xm + 4.14 * nx_w, ym + 4.14 * ny_w
        z_lamp_base = zsm + z_c1
        root.cylinder((lx_ov, ly_ov, z_lamp_base), (lx_ov, ly_ov, z_lamp_base + 6.50), 0.09, p["hub_silver"], 8, r2=0.055)
        root.beam((lx_ov, ly_ov, z_lamp_base + 6.46), (lx_ov - 1.35 * nx_w, ly_ov - 1.35 * ny_w, z_lamp_base + 6.76), 0.08, 0.08, p["hub_silver"])

        # `Q36-CY-R`: Blue 3-lane directional arrow sign (`↰↑ | ↑ | ↑`) mounted ahead of Pier #3 (`idx_ov == 3`, `x/W = 0.56..0.63`) facing SSE!
        if idx_ov == 3:
            sx_sg = x0 + 0.72 * (x1 - x0) + 4.44 * nx_w
            sy_sg = y0 + 0.72 * (y1 - y0) + 4.44 * ny_w
            sz_sg = zs0 + 0.72 * (zs1 - zs0) + 0.42
            sg_ov = root.child((sx_sg, sy_sg, sz_sg), yaw_ov - 0.5 * math.pi)
            sg_ov.box((0.0, 0.0, 0.0), (2.26, 0.08, 1.46), p["hub_silver"])
            sg_ov.box((0.0, 0.05, 0.0), (2.16, 0.04, 1.36), p["hub_blue"])
            for dx_dv, is_left_turn in ((0.70, True), (0.0, False), (-0.70, False)):
                if abs(dx_dv) > 0.1:
                    for kz_d in (-0.44, -0.15, 0.15, 0.44):
                        sg_ov.box((dx_dv * 0.5, 0.08, kz_d), (0.04, 0.02, 0.16), p["sign_white"])
                sg_ov.box((dx_dv, 0.08, -0.10), (0.075, 0.02, 0.58), p["sign_white"])
                if is_left_turn:
                    sg_ov.box((dx_dv + 0.12, 0.08, 0.06), (0.24, 0.02, 0.07), p["sign_white"])
                    sg_ov.poly3d(((dx_dv + 0.30, 0.08, 0.06), (dx_dv + 0.16, 0.08, 0.20), (dx_dv + 0.16, 0.08, -0.08)), p["sign_white"])
                sg_ov.poly3d(((dx_dv - 0.17, 0.08, 0.18), (dx_dv, 0.08, 0.44), (dx_dv + 0.17, 0.08, 0.18)), p["sign_white"])

    # Group 7 (`Q36-CY-F` left `x/W = 0.135..0.245`): Under-Bridge Non-Motorized Bicycle Parking Shelter (`0.000 m^2` road touch, tucked under `s_ov_pts`!)
    bk_sh = root.child((-12708.5, 14196.5, 0.145), math.radians(-59.5))
    bk_sh.box((0.0, 0.0, 0.04), (10.6, 3.1, 0.08), p["viaduct_conc"])
    bk_sh.box((0.0, 0.0, 2.56), (10.4, 2.95, 0.08), p["clear_glass"])
    bk_sh.box((0.0, -1.44, 2.58), (10.5, 0.14, 0.18), p["stn_roof"])
    bk_sh.box((0.0, 1.44, 2.58), (10.5, 0.14, 0.18), p["hub_dark"])
    for kx_bs in (-4.8, -1.6, 1.6, 4.8):
        for ky_bs in (-1.32, 1.32):
            bk_sh.box((kx_bs, ky_bs, 1.28), (0.12, 0.12, 2.52), p["hub_dark"])
        bk_sh.beam((kx_bs, -1.38, 2.52), (kx_bs, 1.38, 2.52), 0.10, 0.12, p["alu_silver"])

    # 3. West-of-SDE North-Corridor (`H06-SN-R`) & True Far-South Horizon (`H06-ZY-R` `x/W = 0.50..0.58`) R&D / Residential Blocks
    #    Group 5 (`Q36-NB-F` & `H06-SN-F`): Removed the two unverified `Y = 14628..14706` east-side 8F-9F blocks that falsely stacked above North Hub's pure-white 2F cornice!
    far_blocks = [
        ([(-12976.0, 14566.0), (-12948.0, 14580.0), (-12972.0, 14632.0), (-12998.0, 14618.0)], 26.5, 8, "campus_beige"),
        ([(-12646.0, 14032.0), (-12598.0, 14054.0), (-12614.0, 14088.0), (-12662.0, 14066.0)], 32.5, 10, "campus_beige"),
        ([(-12628.0, 14002.0), (-12582.0, 14022.0), (-12596.0, 14052.0), (-12642.0, 14032.0)], 35.5, 11, "campus_grey"),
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
        "campus_sage": ir.mat("SDH_B_CampusSage", "#aeb5a6", rough=0.70),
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

    # Open Steel-and-Glass Entrance Canopy on `nw_east_white` (`P13`, `H06-CY-F`: open steel portal + glass roof instead of opaque 4.2m dark box!)
    porch = root.child((-12961.5, 14119.2, 0.14), s_edge_yaw)
    porch.box((0.0, -0.32, 1.88), (8.2, 0.45, 3.65), p["shop_glass"])
    porch.box((0.0, -2.05, 3.84), (10.1, 4.10, 0.10), p["clear_glass"])
    porch.box((0.0, -4.08, 3.90), (10.4, 0.22, 0.26), p["hub_dark"])
    for sx_pr in (-5.08, 5.08):
        porch.box((sx_pr, -2.05, 3.90), (0.20, 4.16, 0.24), p["hub_dark"])
    for px_p in (-4.6, -1.55, 1.55, 4.6):
        porch.box((px_p, -3.95, 1.92), (0.18, 0.18, 3.84), p["hub_dark"])
        porch.beam((px_p, 0.0, 3.86), (px_p, -3.95, 3.86), 0.14, 0.16, p["hub_dark"])

    gate_ksk = root.child((-12954.2, 14104.5, 0.14), s_edge_yaw)
    gate_ksk.box((0.0, 0.0, 1.35), (2.6, 2.2, 2.65), p["hub_glass"])
    gate_ksk.box((0.0, 0.0, 2.75), (3.2, 2.7, 0.22), p["hub_dark"])
    gate_ksk.beam((-1.5, 0.0, 2.86), (0.0, 0.0, 3.35), 2.7, 0.16, p["hub_dark"])
    gate_ksk.beam((1.5, 0.0, 2.86), (0.0, 0.0, 3.35), 2.7, 0.16, p["hub_dark"])

    # SE 4th St x Chuangye Rd Silver-Aluminum R&D Building (`P13`, `H06-CY-R`: vertical aluminum cladding pilasters + full-height dark corner glass!)
    se_alu_poly = Polygon([(-12902.0, 14084.5), (-12891.5, 14061.5), (-12832.0, 14088.0), (-12842.5, 14111.5)])
    _emit(root, se_alu_poly, 0.14, 1.10, p["alu_silver"], CORE_SAFE)
    for fi_a in range(4):
        zfa = 1.10 + fi_a * 3.80
        _emit(root, se_alu_poly.buffer(-0.18), zfa, zfa + 1.95, p["office_glass"], CORE_SAFE)
        _emit(root, se_alu_poly, zfa + 1.95, zfa + 3.80, p["hub_dark"] if fi_a == 0 else p["alu_silver"], CORE_SAFE)
    _emit(root, se_alu_poly.buffer(0.15), 16.3, 16.85, p["hub_dark"], CORE_SAFE)
    se_n_yaw = math.atan2(14111.5 - 14084.5, -12842.5 - (-12902.0))
    se_n_fac = root.child((-12902.0, 14084.5, 0.14), se_n_yaw)
    for km_a in range(2, 14):
        se_n_fac.box((km_a * 4.6, -0.10, 8.2), (1.35, 0.28, 16.0), p["alu_silver"])
    se_w_yaw = math.atan2(14061.5 - 14084.5, -12891.5 - (-12902.0))
    se_w_fac = root.child((-12902.0, 14084.5, 0.14), se_w_yaw)
    for km_w in range(2, 6):
        se_w_fac.box((km_w * 4.4, 0.10, 8.2), (1.30, 0.28, 16.0), p["alu_silver"])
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
          (-12883.13, 14328.03), (-12913.37, 14390.74), (-12922.53, 14410.58)], 22.8, 6, "campus_sage"),
        ([(-13038.0, 14416.0), (-13029.0, 14397.5), (-12980.0, 14419.5), (-12989.0, 14438.5)], 22.4, 6, "campus_beige"),
        ([(-12972.0, 14424.0), (-12926.0, 14444.5), (-12944.0, 14484.0), (-12990.0, 14463.5)], 22.4, 6, "campus_grey"),
        ([(-13128.9, 14640.1), (-13059.7, 14485.6), (-13032.9, 14482.7), (-12980.5, 14498.4), (-13048.0, 14656.0)], 29.0, 8, "campus_grey"),
        ([(-13037.3, 14201.9), (-13029.8, 14184.2), (-12997.3, 14198.7), (-13005.7, 14216.1)], 21.5, 6, "campus_terra"),
        ([(-12904.9, 14318.1), (-12885.4, 14277.6), (-12862.7, 14286.8), (-12883.1, 14328.0)], 22.0, 6, "campus_beige"),
        ([(-12951.8, 14249.1), (-12943.5, 14227.8), (-12851.5, 14265.6), (-12860.0, 14286.6)], 24.5, 7, "campus_grey"),
        ([(-12896.7, 14222.2), (-12885.0, 14203.7), (-12818.0, 14232.0), (-12828.0, 14251.0)], 24.5, 7, "campus_terra"),
        ([(-12944.3, 14201.2), (-12934.4, 14178.4), (-12906.3, 14190.6), (-12917.3, 14213.3)], 21.0, 6, "white_wall"),
        ([(-12895.6, 14167.5), (-12887.6, 14150.0), (-12847.9, 14168.7), (-12856.1, 14186.2)], 25.0, 7, "campus_beige"),
        ([(-12831.8, 14051.8), (-12821.3, 14028.5), (-12730.1, 14069.4), (-12740.6, 14092.7)], 20.2, 5, "campus_terra"),
    ]
    for pts, z_h, n_fl, col_k in osm_blocks[1:]:
        poly = Polygon(pts).difference(bldg_keepout).intersection(x_seam_clip)
        if poly.is_empty or poly.area < 45.0:
            continue  # Filter boundary-clipped sliver fragments (e.g. 9.2 m^2 sliver at `(-12999.1, 14200.2)` in `Audit_H06_CY`!)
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

    # Group 6 (`Q36-WS-F` & `Q36-WS-R`, verified in `Eval_WS_F` & `Road04_Q36_WS_R`):
    # Authentic Stepped & Recessed Massing of Overseas Scholars Development Park (`海淀留学人员发展园`, strictly inside `osm_blocks[0]` footprint, `0.000 m^2` road overlap!):
    #   - North `0..21.5m` Forecourt Setback Courtyard behind `d_w = 341.5` 4-bay West Shelter + 5th-St SW-corner white-grid glass underpass elevator & sunken stair,
    #   - `21.5..36.2m` East-Projecting 4F Sage-Cream Punched-Window Gable Nose #1 (`Z=16.4m`) + white rooftop stair/water-tank box (`Z=19.5m`),
    #   - `36.2..49.5m` Central `13.3m` Recessed Evergreen Courtyard Pocket breaking the flat streetwall,
    #   - `49.5..91.5m` South 5F Sage-Green Main Wing (`Z=19.6m`) with projecting windowless cream-beige stair core + silver exhaust riser (`67.8..74.8m`),
    #     1F gatehouse podium link, and double-height (`Z=0.14..7.45m`) deep dark recessed entrance portal (`81.2..89.0m`)!
    dev0_allow = Polygon(osm_blocks[0][0]).difference(bldg_keepout).intersection(x_seam_clip)
    dev_ox, dev_oy = -12922.53, 14410.58
    dev_e_yaw = math.atan2(14328.03 - dev_oy, -12883.13 - dev_ox)
    ca_dv, sa_dv = math.cos(dev_e_yaw), math.sin(dev_e_yaw)

    def _dev_poly(u0: float, u1: float, y_in: float, y_out: float):
        pts_w = []
        for ul, yl in ((u0, y_in), (u1, y_in), (u1, y_out), (u0, y_out)):
            pts_w.append((dev_ox + ul * ca_dv - yl * sa_dv, dev_oy + ul * sa_dv + yl * ca_dv))
        return Polygon(pts_w).intersection(dev0_allow)

    def _emit_punched_sage_wing(wing_geom, z_top_w: float, n_floors_w: int, body_mat: int) -> None:
        if wing_geom.is_empty or wing_geom.area < 8.0:
            return
        _emit(root, wing_geom, 0.14, 1.08, p["stn_stone"], x_seam_clip)
        _emit(root, wing_geom.buffer(-0.20), 1.08, 3.02, p["office_glass"], x_seam_clip)
        _emit(root, wing_geom, 3.02, 3.72, body_mat, x_seam_clip)
        fh_w = (z_top_w - 3.72) / max(1, n_floors_w - 1)
        for fi_dv in range(max(1, n_floors_w - 1)):
            z0_dv = 3.72 + fi_dv * fh_w
            _emit(root, wing_geom, z0_dv, z0_dv + 1.18, body_mat, x_seam_clip)
            _emit(root, wing_geom.buffer(-0.22), z0_dv + 1.18, z0_dv + fh_w - 0.34, p["office_glass"], x_seam_clip)
            _emit(root, wing_geom, z0_dv + fh_w - 0.34, z0_dv + fh_w, body_mat, x_seam_clip)
        _emit(root, wing_geom.buffer(0.10), z_top_w, z_top_w + 0.48, p["cream_trim"], CORE_SAFE)

    # (1) Deep West Rear 5F Courtyard Backing Wing (`y_local in [-86.0, -18.2]`, `u in [3.5, 90.0]`, `Z = 19.3m`)
    _emit_punched_sage_wing(_dev_poly(3.5, 90.0, -86.0, -18.2), 19.30, 5, p["campus_sage"])
    # North Forecourt paved courtyard apron (`u in [0.0, 21.5], y_local in [-18.2, 0.0]`)
    _emit(root, _dev_poly(0.0, 21.5, -18.2, 0.2), 0.14, 0.18, p["stn_stone"], x_seam_clip)

    # (2) East-Projecting North 4F Gable Nose #1 (`u in [21.5, 36.2], y_local in [-18.2, -1.0]`, `Z = 16.45m`) + White Rooftop Tank/Stair Box!
    dev_nose1 = _dev_poly(21.5, 36.2, -18.2, -1.0)
    _emit(root, dev_nose1, 0.14, 16.45, p["campus_sage"], x_seam_clip)
    _emit(root, dev_nose1.buffer(0.10), 16.45, 16.88, p["cream_trim"], CORE_SAFE)
    _emit(root, _dev_poly(23.0, 28.2, -7.2, -2.2), 16.88, 19.85, p["white_wall"], CORE_SAFE)
    _emit(root, _dev_poly(22.9, 28.3, -7.3, -2.1), 19.85, 20.02, p["stn_roof"], CORE_SAFE)

    # (3) Central Recessed Courtyard (`u in [36.2, 49.5]`) + 1F Inner Link Lobby (`y_local in [-18.2, -13.2], Z = 4.10m`)
    _emit(root, _dev_poly(36.2, 49.5, -18.2, -13.2), 0.14, 3.85, p["hub_dark"], x_seam_clip)
    _emit(root, _dev_poly(36.2, 49.5, -18.2, -13.0), 3.85, 4.12, p["alu_silver"], CORE_SAFE)

    # (4) South Main 5F Wing: North Half (`u in [49.5, 67.8], y_local in [-18.2, -1.8]`, `Z = 19.55m`),
    #     Projecting Solid Cream-Beige Stair Core (`u in [67.8, 74.8], y_local in [-15.0, +0.45]`, `Z = 20.45m`),
    #     and South Half (`u in [74.8, 91.2], y_local in [-18.2, -0.5]`, `Z = 19.75m`) with Double-Height (`Z = 0.14..7.45m`) Recessed Entrance Portal (`u in [81.0, 88.8]`)!
    _emit_punched_sage_wing(_dev_poly(49.5, 67.8, -18.2, -1.8), 19.55, 5, p["campus_sage"])
    dev_stair_core = _dev_poly(67.8, 74.8, -15.0, 0.55)
    _emit(root, dev_stair_core, 0.14, 20.45, p["cream_trim"], x_seam_clip)
    _emit(root, dev_stair_core.buffer(0.08), 20.45, 20.72, p["white_wall"], CORE_SAFE)

    # South Half split around the double-height (`Z = 0.14..7.45m`) deep dark entrance portal (`u in [81.0, 88.8], y_local in [-8.6, -0.5]`)!
    _emit_punched_sage_wing(_dev_poly(74.8, 81.0, -18.2, -0.5), 19.75, 5, p["campus_sage"])
    _emit_punched_sage_wing(_dev_poly(88.8, 91.3, -18.2, -0.5), 19.75, 5, p["campus_sage"])
    _emit_punched_sage_wing(_dev_poly(81.0, 88.8, -18.2, -8.6), 19.75, 5, p["campus_sage"])
    # Deep dark double-height portal cavity (`Z = 0.14..7.45m`) + upper 3F-5F sage-green bridging floors (`Z = 7.45..19.75m`)!
    dev_portal_void = _dev_poly(81.0, 88.8, -8.6, -0.5)
    _emit(root, _dev_poly(81.0, 88.8, -8.8, -6.4), 0.14, 7.45, p["gate_granite"], x_seam_clip)
    _emit(root, _dev_poly(81.6, 88.2, -6.4, -6.1), 0.30, 4.20, p["shop_glass"], x_seam_clip)
    _emit(root, dev_portal_void, 7.25, 7.55, p["gate_granite"], x_seam_clip)
    fh_sp = (19.75 - 7.55) / 3.0
    for fi_sp in range(3):
        z0_sp = 7.55 + fi_sp * fh_sp
        _emit(root, dev_portal_void, z0_sp, z0_sp + 1.15, p["campus_sage"], x_seam_clip)
        _emit(root, dev_portal_void.buffer(-0.22), z0_sp + 1.15, z0_sp + fh_sp - 0.32, p["office_glass"], x_seam_clip)
        _emit(root, dev_portal_void, z0_sp + fh_sp - 0.32, z0_sp + fh_sp, p["campus_sage"], x_seam_clip)
    _emit(root, dev_portal_void.buffer(0.10), 19.75, 20.23, p["cream_trim"], CORE_SAFE)

    # 1F Dark-Capped Gatehouse Podium Link (`u in [68.2, 80.6], y_local in [-2.5, +2.6]`, `Z = 0.14..3.68m`) behind `dv_gt`
    dev_gate_link = _dev_poly(68.2, 80.6, -2.5, 2.6)
    _emit(root, dev_gate_link, 0.14, 3.32, p["cream_trim"], x_seam_clip)
    _emit(root, dev_gate_link.buffer(0.12), 3.32, 3.68, p["hub_dark"], CORE_SAFE)

    # Facade Architectural Details in `dev_e` Local Frame (`+X` = SSE along SDE, `+Y` = outward ENE, `-Y` = inward WSW)
    dev_e = root.child((dev_ox, dev_oy, 0.14), dev_e_yaw)
    # (a) 5th-St SW-Corner White-Grid Clear-Glass Underpass Elevator Pavilion & Stainless Sunken Stair (`Q36-WS-F` right foreground `x/W = 0.61..0.96`!)
    ws_ev = dev_e.child((3.6, -2.8, 0.04), 0.0)
    ws_ev.box((0.0, 0.0, 0.12), (3.80, 3.50, 0.24), p["stn_stone"])
    ws_ev.box((0.0, 0.0, 2.28), (3.44, 3.16, 4.08), p["clear_glass"])
    ws_ev.box((0.0, -0.16, 2.18), (1.66, 1.56, 3.84), p["alu_silver"])
    for cx_we in (-1.72, -0.57, 0.57, 1.72):
        for cy_we in (-1.58, 1.58):
            ws_ev.box((cx_we, cy_we, 2.30), (0.18 if abs(cx_we) > 1.5 else 0.11, 0.16, 4.14), p["white_wall"])
    for cy_we in (-1.58, 0.0, 1.58):
        for cx_we in (-1.72, 1.72):
            ws_ev.box((cx_we, cy_we, 2.30), (0.16, 0.16, 4.14), p["white_wall"])
    ws_ev.box((0.0, 0.0, 2.24), (3.54, 3.26, 0.15), p["white_wall"])
    ws_ev.box((0.0, 0.0, 4.42), (3.82, 3.52, 0.20), p["white_wall"])
    # Sunken underpass stair balustrade immediately south of the glass elevator (`u = 6.2..13.4m, y_local = -2.8m`)
    dev_e.box((9.8, -2.8, 0.14), (7.2, 2.6, 0.22), p["stn_stone"])
    dev_e.box((9.8, -2.8, 0.27), (6.6, 2.0, 0.06), p["gate_granite"])
    for sy_wsr in (-4.0, -1.6):
        dev_e.beam((6.3, sy_wsr, 1.02), (13.3, sy_wsr, 1.02), 0.045, 0.045, p["hub_silver"])
        dev_e.beam((6.3, sy_wsr, 0.62), (13.3, sy_wsr, 0.62), 0.035, 0.035, p["alu_silver"])
        for ku_r in range(8):
            ur_p = 6.3 + ku_r * 1.0
            dev_e.cylinder((ur_p, sy_wsr, 0.22), (ur_p, sy_wsr, 1.05), 0.025, p["hub_silver"], 6)

    # (b) Punched windows & white downspouts on North 4F Gable Nose #1 (`u in [21.5, 36.2], y_local = -1.0m` & north return `u = 21.5m`)
    for fl_n1 in range(4):
        zn1 = 2.15 + fl_n1 * 3.85
        for un1 in (25.0, 29.0, 33.0):
            dev_e.box((un1, -1.02, zn1), (2.25, 0.26, 1.52), p["office_glass"])
            dev_e.box((un1, -0.88, zn1 - 0.84), (2.42, 0.14, 0.12), p["cream_trim"])
        for yn1 in (-5.2, -9.8, -14.4):
            dev_e.box((21.52, yn1, zn1), (0.26, 2.35, 1.52), p["office_glass"])
    dev_e.cylinder((22.1, -0.88, 0.2), (22.1, -0.88, 16.3), 0.08, p["white_wall"], 8)
    dev_e.cylinder((35.6, -0.88, 0.2), (35.6, -0.88, 16.3), 0.08, p["white_wall"], 8)

    # (c) Central Recessed Courtyard Evergreen Cypress Pair (`u = 40.4, 44.8, y_local = -4.6m`, `Q36-WS-R` `x/W = 0.35..0.37`!)
    for uc_cy in (40.4, 44.8):
        dev_e.cylinder((uc_cy, -4.6, 0.05), (uc_cy, -4.6, 1.6), 0.18, p["interior_wall"], 8)
        dev_e.cylinder((uc_cy, -4.6, 1.4), (uc_cy, -4.6, 7.6), 1.42, p["plaza_hedge"], 10, r2=0.22)

    # (d) Vertical Sage-Green Wall Piers, Silver Exhaust Riser Duct (`u = 74.4, y_local = +0.62`), & A/C Condensers on South 5F Wing (`Q36-WS-R` left!)
    for up_s in (52.5, 57.5, 62.5, 67.2):
        dev_e.box((up_s, -1.72, 10.0), (1.35, 0.34, 19.2), p["campus_sage"])
    for up_s2 in (75.2, 80.6, 84.9, 89.2):
        z_lo_p = 7.45 if 81.2 < up_s2 < 88.6 else 0.20
        dev_e.box((up_s2, -0.44, 0.5 * (z_lo_p + 19.6)), (1.28, 0.34, 19.6 - z_lo_p), p["campus_sage"])
    for fl_ac in range(1, 5):
        zac = 3.85 + fl_ac * 3.85
        for u_ac, y_ac in ((55.0, -1.68), (60.0, -1.68), (78.0, -0.40), (83.2, -0.40), (87.0, -0.40)):
            if fl_ac == 1 and u_ac > 80.8:
                continue
            dev_e.box((u_ac, y_ac, zac), (0.86, 0.42, 0.62), p["white_wall"])
    # Iconic silver stainless vertical exhaust riser duct & curved gooseneck hood on SE corner of cream stair tower (`Q36-WS-R` `x/W = 0.21..0.24`!)
    dev_e.box((74.35, 0.68, 12.2), (1.12, 0.88, 15.8), p["alu_silver"])
    dev_e.beam((74.35, 0.68, 20.1), (73.45, 0.10, 21.15), 1.04, 0.86, p["white_wall"])

    # West-side campus perimeter white-pier fence from south of 5th-St glass elevator (`d_w = 330`) to Development Park East Gate (`d_w = 417.5`)
    w_dev_fence = [_pose_on_polyline(SDE_WEST_SB, d_wf, lat_left_m=-11.35)[:2] for d_wf in (330.0, 358.0, 388.0, 417.5)]
    _courtyard_wall(root, w_dev_fence, p["white_wall"], p["stn_roof"], p["iron_fence"])
    # Red safety/campus notice banners mounted on the 3 fence bays immediately north of the East Gate (`Q36-WS-R` `x/W = 0.19..0.32`!)
    for d_bn in (406.5, 411.5, 415.5):
        bx_bn, by_bn, byaw_bn = _pose_on_polyline(SDE_WEST_SB, d_bn, lat_left_m=-11.20)
        bn_sc = root.child((bx_bn, by_bn, 0.14), byaw_bn)
        bn_sc.box((0.0, 0.0, 1.16), (2.45, 0.05, 0.92), p["campus_terra"])
        bn_sc.box((0.0, 0.03, 1.56), (2.48, 0.06, 0.14), p["cream_trim"])
    # Development Park East Gate (`发展园东门车口`: recessed black flat-roof guard booth + red/white barrier arm at `d_w = 420.8`, `Q36-WS-R` left foreground!)
    gx_dv, gy_dv, gyaw_dv = _pose_on_polyline(SDE_WEST_SB, 420.8, lat_left_m=-14.15)
    dv_gt = root.child((gx_dv, gy_dv, 0.14), gyaw_dv)
    dv_gt.box((3.2, -1.2, 0.02), (9.6, 5.8, 0.04), p["viaduct_conc"])
    dv_gt.box((0.0, 0.0, 1.34), (3.10, 2.15, 2.68), p["gate_granite"])
    dv_gt.box((0.0, 0.0, 1.50), (2.92, 1.98, 1.42), p["shop_glass"])
    dv_gt.box((0.0, 0.0, 2.74), (3.56, 2.55, 0.22), p["hub_dark"])
    dv_gt.box((1.95, 0.75, 0.54), (0.32, 0.32, 1.08), p["fascia_red"])
    dv_gt.beam((1.95, 0.75, 0.94), (6.45, 0.75, 0.94), 0.08, 0.08, p["sign_white"])
    for kb_r in (2.8, 4.1, 5.4):
        dv_gt.box((kb_r, 0.75, 0.94), (0.56, 0.09, 0.09), p["fascia_red"])
    for kx_bol in (2.0, 3.6, 5.2, 6.8):
        dv_gt.cylinder((kx_bol, 1.85, 0.02), (kx_bol, 1.85, 0.78), 0.055, p["fascia_red"], 8)
    # Group 7 (`Q36-CY-F/R` & `H06-ZY-R`): Authentic SW Corner R&D Complex on exact existing `osm_blocks[10]` footprint (`0` footprint expansion!):
    #   (A) North-East 5F Cream-White Classical Rounded-Corner Wing (`Z = 19.8m`, 4F vertical circular porthole windows on ENE return + 4th St 1F shopfront),
    #   (B) South-East 7F Dark Silver-Grey Dense-Vertical-Mullion Glass Curtain-Wall Wing (`Z = 25.8m`, `Q36-CY-F` `0.682..0.778` & `Q36-CY-R` `0.228..0.340`),
    #   (C) South-West 6F Beige Grid-Window Courtyard Wing (`Z = 22.2m`, `Q36-CY-R` `0.042..0.235`).
    sw10_base = Polygon([
        (-12819.2, 14127.9), (-12811.6, 14111.5), (-12762.1, 14131.2), (-12775.1, 14154.7),
    ]).difference(bldg_keepout).intersection(x_seam_clip)
    sw10_north_mask = Polygon([
        (-12801.5, 14138.8), (-12794.0, 14124.2), (-12767.8, 14141.0), (-12774.2, 14156.0),
    ])
    sw10_south_mask = Polygon([
        (-12794.2, 14124.5), (-12787.2, 14111.0), (-12760.5, 14130.5), (-12767.8, 14141.0),
    ])
    sw10_cream = sw10_base.intersection(sw10_north_mask).buffer(-1.35, join_style=1).buffer(1.35, join_style=1, quad_segs=5).difference(bldg_keepout)
    sw10_curtain = sw10_base.intersection(sw10_south_mask).difference(bldg_keepout)
    sw10_west = sw10_base.difference(sw10_north_mask.union(sw10_south_mask)).difference(bldg_keepout)

    if not sw10_cream.is_empty:
        # 5F Cream-White Classical Rounded-Corner Wing (`Z = 0.14..20.15m`)
        _emit(root, sw10_cream, 0.14, 1.02, p["gate_granite"], CORE_SAFE)
        _emit(root, sw10_cream.buffer(-0.20), 1.02, 3.28, p["shop_glass"], CORE_SAFE)
        _emit(root, sw10_cream, 3.28, 3.96, p["hub_dark"], CORE_SAFE)
        _emit(root, sw10_cream.buffer(0.08), 3.96, 4.18, p["cream_trim"], CORE_SAFE)
        fh_cr = (19.62 - 4.18) / 4.0
        for fi_cr in range(4):
            z_cr0 = 4.18 + fi_cr * fh_cr
            _emit(root, sw10_cream, z_cr0, z_cr0 + 1.02, p["white_wall"], CORE_SAFE)
            _emit(root, sw10_cream.buffer(-0.22), z_cr0 + 1.02, z_cr0 + fh_cr - 0.26, p["office_glass"], CORE_SAFE)
            _emit(root, sw10_cream, z_cr0 + fh_cr - 0.26, z_cr0 + fh_cr, p["white_wall"], CORE_SAFE)
            _emit(root, sw10_cream.buffer(0.10), z_cr0 + fh_cr - 0.14, z_cr0 + fh_cr + 0.04, p["cream_trim"], CORE_SAFE)
        _emit(root, sw10_cream.buffer(0.22), 19.62, 20.16, p["cream_trim"], CORE_SAFE)
        _emit(root, sw10_cream.buffer(0.10), 20.16, 20.34, p["white_wall"], CORE_SAFE)

        # ENE Return Wall Solid Cream Masonry Face (`+Y_local` = outward ENE!) + 4-Story Circular Porthole Window Columns (`Q36-CY-F` `x/W = 0.775..0.818`!)
        ene_yaw = math.atan2(14131.2 - 14154.7, -12762.1 - (-12775.1))
        ene_sc = root.child((-12775.1, 14154.7, 0.14), ene_yaw)
        ene_sc.box((7.35, -0.12, 11.78), (11.40, 0.42, 15.36), p["white_wall"])
        for fi_p in range(4):
            zp_c = (4.18 - 0.14) + (fi_p + 0.54) * fh_cr
            ene_sc.box((7.35, -0.06, (4.18 - 0.14) + (fi_p + 1.0) * fh_cr - 0.06), (11.60, 0.50, 0.18), p["cream_trim"])
            for xp_col in (4.55, 9.75):
                ene_sc.cylinder((xp_col, -0.04, zp_c), (xp_col, 0.24, zp_c), 0.92, p["cream_trim"], 16)
                ene_sc.cylinder((xp_col, -0.02, zp_c), (xp_col, 0.27, zp_c), 0.68, p["office_glass"], 16)
                ene_sc.box((xp_col, 0.26, zp_c), (1.32, 0.04, 0.07), p["white_wall"])
        # NNW Shangdi 4th St Facade (`-Y_local` = outward NNW!) Vertical Classical Pilasters & 1F Neutral Retail Fascia Panels (`Q36-CY-F` `0.825..1.000`!)
        nnw_yaw = math.atan2(14127.9 - 14154.7, -12819.2 - (-12775.1))
        nnw_sc = root.child((-12775.1, 14154.7, 0.14), nnw_yaw)
        for km_cr in range(1, 7):
            nnw_sc.box((km_cr * 4.25, -0.10, 11.80), (1.26, 0.32, 15.40), p["white_wall"])
        for xf_sh, wf_sh, mf_sh in ((6.2, 5.4, p["green_post"]), (13.2, 6.2, p["hub_dark"]), (20.6, 5.8, p["tan_band"])):
            nnw_sc.box((xf_sh, -0.14, 3.48), (wf_sh, 0.24, 0.68), mf_sh)
            nnw_sc.box((xf_sh, -0.25, 3.48), (wf_sh - 1.1, 0.04, 0.24), p["cream_trim"])

    if not sw10_curtain.is_empty:
        # 7F Dark Silver-Grey Dense-Vertical-Mullion Glass Curtain-Wall Wing (`Z = 0.14..25.85m`, `+5.6m` taller than 5F porthole wing!)
        _emit(root, sw10_curtain, 0.14, 3.85, p["hub_dark"], CORE_SAFE)
        _emit(root, sw10_curtain.buffer(-0.14), 3.85, 25.05, p["stn_glass"], CORE_SAFE)
        for fi_ct in range(6):
            z_sp_ct = 3.85 + fi_ct * 3.52
            _emit(root, sw10_curtain.buffer(-0.04), z_sp_ct, z_sp_ct + 0.42, p["alu_silver"], CORE_SAFE)
        _emit(root, sw10_curtain.buffer(0.08), 25.05, 25.85, p["alu_silver"], CORE_SAFE)
        _emit(root, sw10_curtain.buffer(-2.20), 25.85, 27.15, p["campus_grey"], CORE_SAFE)
        # Dense vertical silver-aluminum mullion fins (`+Y_local` = outward ENE on `ct_e_sc` & outward SSE on `ct_s_sc`!)
        ct_e_yaw = math.atan2(14131.2 - 14154.7, -12762.1 - (-12775.1))
        ct_e_sc = root.child((-12767.8, 14141.0, 0.14), ct_e_yaw)
        for kf_ce in range(1, 10):
            ct_e_sc.box((kf_ce * 1.48, 0.12, 14.50), (0.24, 0.40, 21.60), p["hub_silver"])
        ct_s_yaw = math.atan2(14111.5 - 14131.2, -12811.6 - (-12762.1))
        ct_s_sc = root.child((-12762.1, 14131.2, 0.14), ct_s_yaw)
        for kf_cs in range(1, 19):
            ct_s_sc.box((kf_cs * 1.62, 0.12, 14.50), (0.24, 0.38, 21.60), p["hub_silver"])

    if not sw10_west.is_empty:
        # 6F Warm Beige Grid-Window Courtyard Wing (`Z = 0.14..22.15m`, `Q36-CY-R` left `x/W = 0.042..0.235`)
        _emit(root, sw10_west, 0.14, 3.60, p["tan_band"], x_seam_clip)
        fh_w10 = (21.60 - 3.60) / 5.0
        for fi_w10 in range(5):
            zw10 = 3.60 + fi_w10 * fh_w10
            _emit(root, sw10_west, zw10, zw10 + 1.15, p["campus_beige"], x_seam_clip)
            _emit(root, sw10_west.buffer(-0.18), zw10 + 1.15, zw10 + fh_w10 - 0.22, p["office_glass"], x_seam_clip)
            _emit(root, sw10_west, zw10 + fh_w10 - 0.22, zw10 + fh_w10, p["cream_trim"], x_seam_clip)
        _emit(root, sw10_west.buffer(0.12), 21.60, 22.15, p["cream_trim"], CORE_SAFE)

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
    # Upper-floor vertical beige masonry window pilasters & recessed rooftop penthouse (`P13`, `H06-ZY-R` & `BJ12_H06_01` right, `0` ground/circulation touch!)
    for kx_cb in range(-14, 15, 4):
        for ky_cbf in (-11.7, 0.5):
            cb.box((float(kx_cb), ky_cbf, 12.8), (1.05, 0.28, 17.0), p["campus_beige"])
    for ky_cbs in (-9.6, -5.6, -1.6):
        for kx_cbf in (-16.1, 16.1):
            cb.box((kx_cbf, ky_cbs, 12.8), (0.28, 1.05, 17.0), p["campus_beige"])
    cb.box((-4.5, -6.2, 22.4), (9.6, 6.4, 2.2), p["campus_beige"])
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


def _bus_stop_shelter(
    root,
    pole_dark: int,
    galv: int,
    glass_mat: int,
    red_mat: int,
    blue_mat: int,
    white_mat: int,
    wx: float,
    wy: float,
    yaw_rad: float,
    poster_sky: int | None = None,
    poster_map: int | None = None,
    gold_mat: int | None = None,
    green_mat: int | None = None,
    four_bay: bool = False,
) -> None:
    """Authentic Haidian curbside bus shelter:
    - `four_bay=False` (East curb `SDE_EAST_NB d=353.0`, verified in `Q26-MT-F/R` & `Q26-QH-F/R`):
      10.68m symmetric canopy, 6 rear H-columns, dual 2.90m ad lightboxes flanking centered 1.08m green-header route cabinet.
    - `four_bay=True` (West curb `SDE_WEST_SB`, verified in `Q36-WS-F` & `Q36-WS-R`):
      Continuous 12.08m 4-bay flat dark-charcoal canopy (`4 x 2.84m` structural bays, 5 rear H-columns) with open flush end portals!
    """
    sky_m = poster_sky if poster_sky is not None else blue_mat
    map_m = poster_map if poster_map is not None else white_mat
    gld_m = gold_mat if gold_mat is not None else red_mat
    grn_m = green_mat if green_mat is not None else blue_mat
    bs = root.child((wx, wy, 0.15), yaw_rad)

    if four_bay:
        # Continuous 4-bay flat dark-grey canopy (`12.08m x 1.84m`, `4` continuous bays of `2.84m` = `11.36m`, zero roof gap!)
        c_len = 12.08
        bs.box((0.0, 0.18, 2.93), (c_len, 1.84, 0.11), pole_dark)
        bs.box((0.0, 0.18, 2.85), (c_len - 0.24, 1.66, 0.04), galv)
        bs.box((0.0, 1.08, 2.93), (c_len + 0.04, 0.09, 0.14), pole_dark)
        bs.box((0.0, -0.72, 2.93), (c_len + 0.04, 0.09, 0.14), pole_dark)
        bs.box((0.0, -0.54, 2.76), (11.48, 0.14, 0.12), pole_dark)
        for kb_lt in (-4.26, -1.42, 1.42, 4.26):
            bs.box((kb_lt, 0.24, 2.82), (2.36, 0.10, 0.02), white_mat)
        # Clean flush vertical end-frame trim portals (`x = +-5.76m`, open ends without wide opaque side-glass baffles per `Q36-WS-F/R`)
        for sgn_end in (-1.0, 1.0):
            xe_p = sgn_end * 5.76
            bs.box((xe_p, 0.20, 2.84), (0.08, 1.72, 0.12), pole_dark)
            bs.box((xe_p, -0.54, 1.43), (0.10, 0.18, 2.86), pole_dark)
        # 5 rear structural steel H-columns dividing 4 equal 2.84m bays (`-5.68, -2.84, 0.0, +2.84, +5.68`)
        for sx_p in (-5.68, -2.84, 0.0, 2.84, 5.68):
            bs.box((sx_p, -0.54, 1.43), (0.12, 0.16, 2.86), pole_dark)
            bs.box((sx_p, -0.63, 1.42), (0.05, 0.04, 2.68), galv)
            bs.box((sx_p, -0.54, 0.06), (0.21, 0.25, 0.12), galv)
            bs.box((sx_p, 0.22, 2.81), (0.10, 1.66, 0.09), pole_dark)
            bs.beam((sx_p, -0.48, 2.54), (sx_p, 0.24, 2.80), 0.07, 0.07, pole_dark)
        # Outer Bays 1 & 4 (`+-4.26m`): 2.54m double-sided ad lightboxes; Inner Bays 2 & 3 (`+-1.42m`): centered schedule box + open slatted benches
        for sgn_lb, face_m in ((1.0, sky_m), (-1.0, gld_m)):
            xc_lb = sgn_lb * 4.26
            bs.box((xc_lb, -0.54, 1.38), (2.54, 0.22, 1.72), pole_dark)
            bs.box((xc_lb, -0.54, 1.38), (2.38, 0.24, 1.54), galv)
            for sy_f in (-0.415, -0.665):
                bs.box((xc_lb + sgn_lb * 0.42, sy_f, 1.38), (1.38, 0.02, 1.42), face_m)
                bs.box((xc_lb - sgn_lb * 0.72, sy_f, 1.38), (0.82, 0.02, 1.42), red_mat)
            for x_lg in (xc_lb - 1.32, xc_lb + 1.32):
                for z_lg in (0.72, 2.04):
                    bs.box((x_lg, -0.54, z_lg), (0.13, 0.18, 0.07), galv)
        # Schedule cabinet centered in Bay 3 (`x = -0.82m`) + two open slatted waiting benches (`x = +1.42m` and `-2.02m`)
        bs.box((-0.78, -0.54, 1.38), (1.06, 0.18, 1.72), pole_dark)
        bs.box((-0.78, -0.54, 1.38), (0.92, 0.20, 1.54), galv)
        for sy_m, sgn_m in ((-0.435, 1.0), (-0.645, -1.0)):
            bs.box((-0.78, sy_m, 1.32), (0.84, 0.02, 1.34), map_m)
            bs.box((-0.78, sy_m + sgn_m * 0.006, 1.95), (0.84, 0.01, 0.20), grn_m)
        for xc_b, bw_b in ((1.42, 1.56), (-2.05, 1.04)):
            for dy_sl in (-0.30, -0.19, -0.08):
                bs.box((xc_b, dy_sl, 0.45), (bw_b, 0.085, 0.04), galv)
            bs.box((xc_b, -0.44, 0.76), (bw_b + 0.08, 0.05, 0.07), galv)
            for dx_leg in (-0.36 * bw_b, 0.36 * bw_b):
                bs.box((xc_b + dx_leg, -0.19, 0.22), (0.07, 0.30, 0.44), pole_dark)
                bs.box((xc_b + dx_leg, -0.19, 0.02), (0.13, 0.36, 0.04), galv)
        # Compact grounded trash bin (`+6.38m`) & freestanding vertical route totem (`-6.28m`)
        bs.box((6.38, -0.34, 0.06), (0.96, 0.42, 0.12), galv)
        for dx_bin in (-0.24, 0.24):
            bs.box((6.38 + dx_bin, -0.34, 0.48), (0.34, 0.30, 0.68), galv)
            bs.box((6.38 + dx_bin, -0.34, 0.86), (0.36, 0.33, 0.07), pole_dark)
        bs.box((-6.28, -0.16, 0.08), (0.58, 0.26, 0.16), galv)
        bs.box((-6.28, -0.16, 1.36), (0.44, 0.12, 2.32), pole_dark)
        bs.box((-6.28, -0.16, 2.26), (0.40, 0.14, 0.26), grn_m)
        bs.box((-6.28, -0.16, 1.42), (0.38, 0.14, 1.18), white_mat)
        return

    # 1. 10.68m x 1.86m Cantilevered Dark Charcoal-Grey Flat Metal Roof Canopy (`Z = 2.84..2.99 m`) + Under-Canopy Light Strip
    bs.box((0.0, 0.18, 2.93), (10.68, 1.86, 0.11), pole_dark)
    bs.box((0.0, 0.18, 2.85), (10.44, 1.68, 0.04), galv)
    bs.box((0.0, 1.09, 2.93), (10.72, 0.09, 0.14), pole_dark)
    bs.box((0.0, -0.73, 2.93), (10.72, 0.09, 0.14), pole_dark)
    bs.box((0.0, -0.54, 2.76), (9.84, 0.14, 0.12), pole_dark)
    bs.box((0.0, 0.24, 2.82), (9.40, 0.10, 0.02), white_mat)

    # Symmetric 0.44m slim framed end wind-baffles on BOTH +X (north) and -X (south) ends (`P04`)
    for sgn_end in (-1.0, 1.0):
        xe_b = sgn_end * 5.04
        bs.box((xe_b, -0.26, 1.44), (0.06, 0.44, 2.78), pole_dark)
        bs.box((xe_b, -0.24, 1.46), (0.03, 0.36, 1.86), glass_mat)
        bs.box((xe_b, -0.26, 2.41), (0.08, 0.46, 0.05), galv)
        bs.box((xe_b, -0.26, 0.51), (0.08, 0.46, 0.05), galv)
        bs.box((xe_b, -0.26, 0.06), (0.16, 0.52, 0.12), galv)

    # 2. 6 Rear Structural Dark Steel Back-Columns (`背柱`, `y = -0.54 m`) + Tapered Overhead Cantilever Arms & Diagonal Knee Braces (`棚顶悬臂`, `P05`)
    col_xs = (-4.82, -1.76, -0.62, 0.62, 1.76, 4.82)
    for sx_p in col_xs:
        bs.box((sx_p, -0.54, 1.43), (0.12, 0.16, 2.86), pole_dark)
        bs.box((sx_p, -0.63, 1.42), (0.05, 0.04, 2.68), galv)  # rear spine flange visible from plaza back!
        bs.box((sx_p, -0.54, 0.06), (0.21, 0.25, 0.12), galv)
        bs.box((sx_p, 0.22, 2.81), (0.10, 1.68, 0.09), pole_dark)
        bs.beam((sx_p, -0.48, 2.54), (sx_p, 0.24, 2.80), 0.07, 0.07, pole_dark)

    # Lateral steel mounting lug brackets (`连接件`) bolting all three cabinets to their flanking columns
    for x_lug in (-4.75, -1.83, -0.56, 0.56, 1.83, 4.75):
        for z_lug in (0.72, 2.04):
            bs.box((x_lug, -0.54, z_lug), (0.14, 0.18, 0.07), galv)

    # 3. North Wide Landscape Ad Lightbox (`x in [+1.84, +4.74]`, width 2.90m, thickness 0.22m, double-sided front & plaza-back framing!)
    bs.box((3.29, -0.54, 1.38), (2.90, 0.22, 1.74), pole_dark)
    bs.box((3.29, -0.54, 1.38), (2.72, 0.24, 1.56), galv)
    for sy_f, sgn_y in ((-0.415, 1.0), (-0.665, -1.0)):
        bs.box((3.81, sy_f, 1.38), (1.62, 0.02, 1.44), sky_m)
        bs.box((3.81, sy_f + sgn_y * 0.006, 0.96), (1.58, 0.01, 0.40), white_mat)
        bs.box((3.81, sy_f + sgn_y * 0.010, 0.78), (1.58, 0.01, 0.15), blue_mat)
        bs.box((2.46, sy_f, 1.38), (1.00, 0.02, 1.44), red_mat)
        for zr_bar in (1.70, 1.46, 1.22):
            bs.box((2.46, sy_f + sgn_y * 0.006, zr_bar), (0.60, 0.01, 0.055), white_mat)
    bs.box((3.29, -0.68, 1.38), (0.04, 0.02, 1.56), pole_dark)  # rear double-door inspection mullion

    # 4. Centered Vertical Green-Header Transit Route Schedule Cabinet (`中间站牌`, `x in [-0.54, +0.54]`, width 1.08m, thickness 0.18m)
    bs.box((0.0, -0.54, 1.38), (1.08, 0.18, 1.74), pole_dark)
    bs.box((0.0, -0.54, 1.38), (0.94, 0.20, 1.56), galv)
    for sy_m, sgn_m in ((-0.435, 1.0), (-0.645, -1.0)):
        bs.box((0.0, sy_m, 1.32), (0.86, 0.02, 1.36), map_m)
        bs.box((0.0, sy_m + sgn_m * 0.006, 1.96), (0.86, 0.01, 0.20), grn_m)
        bs.box((0.0, sy_m + sgn_m * 0.008, 0.76), (0.82, 0.01, 0.12), gld_m)

    # 5. South Wide Landscape Ad Lightbox (`x in [-4.74, -1.84]`, IDENTICAL symmetric width 2.90m, thickness 0.22m, warm amber + crimson!)
    bs.box((-3.29, -0.54, 1.38), (2.90, 0.22, 1.74), pole_dark)
    bs.box((-3.29, -0.54, 1.38), (2.72, 0.24, 1.56), galv)
    for sy_s, sgn_s in ((-0.415, 1.0), (-0.665, -1.0)):
        bs.box((-3.81, sy_s, 1.38), (1.62, 0.02, 1.44), gld_m)
        bs.box((-3.81, sy_s + sgn_s * 0.006, 1.02), (1.56, 0.01, 0.56), white_mat)
        bs.box((-2.46, sy_s, 1.38), (1.00, 0.02, 1.44), red_mat)
        for zr_bar in (1.70, 1.46, 1.22):
            bs.box((-2.46, sy_s + sgn_s * 0.006, zr_bar), (0.60, 0.01, 0.055), white_mat)
    bs.box((-3.29, -0.68, 1.38), (0.04, 0.02, 1.56), pole_dark)

    # 6. Symmetric Dual Open Pass-Through Slatted Waiting Benches (`坐凳`, `x = -1.19 m` & `+1.19 m`, 3 slats + armrests + backrest bar!)
    for xc_b in (-1.19, 1.19):
        for dy_sl in (-0.30, -0.19, -0.08):
            bs.box((xc_b, dy_sl, 0.45), (0.98, 0.085, 0.04), galv)
        bs.box((xc_b, -0.44, 0.76), (1.08, 0.05, 0.07), galv)  # backrest bar anchored to flanking columns
        for dx_leg in (-0.38, 0.38):
            bs.box((xc_b + dx_leg, -0.19, 0.22), (0.07, 0.30, 0.44), pole_dark)
            bs.box((xc_b + dx_leg, -0.19, 0.02), (0.13, 0.36, 0.04), galv)

    # 7. Adjacent Curbside Dual-Bin Stainless Waste Receptacle on Grounded Stone/Steel Pedestal Plinth (`x = +6.32 m`)
    bs.box((6.32, -0.34, 0.06), (1.06, 0.44, 0.12), galv)
    bs.box((6.32, -0.34, 0.13), (0.98, 0.38, 0.04), pole_dark)
    bs.box((6.32, -0.34, 0.54), (0.14, 0.36, 0.86), pole_dark)
    for dx_bin in (-0.28, 0.28):
        bs.box((6.32 + dx_bin, -0.34, 0.50), (0.38, 0.32, 0.70), galv)
        bs.box((6.32 + dx_bin, -0.34, 0.90), (0.40, 0.35, 0.08), pole_dark)

    # 8. Freestanding Dark Vertical Bus-Stop Route Sign on Stepped Pedestal Base (`x = -5.92 m`)
    bs.box((-5.92, -0.16, 0.08), (0.64, 0.28, 0.16), galv)
    bs.box((-5.92, -0.16, 0.20), (0.54, 0.20, 0.10), pole_dark)
    bs.box((-5.92, -0.16, 1.38), (0.46, 0.12, 2.34), pole_dark)
    bs.box((-5.92, -0.16, 2.58), (0.48, 0.14, 0.08), galv)
    bs.box((-5.92, -0.16, 2.28), (0.42, 0.14, 0.28), grn_m)
    bs.box((-5.92, -0.16, 1.44), (0.40, 0.14, 1.20), white_mat)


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
    # Grounded octagonal anchor flange & lower maintenance hatch sleeve (`P05`)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.14), 0.22, pole_mat, 8)
    sc.cylinder((0.0, 0.0, 0.14), (0.0, 0.0, 0.85), 0.155, pole_mat, 10, r2=0.135)
    sc.cylinder((0.0, 0.0, 0.85), (0.0, 0.0, 10.1), 0.125, pole_mat, 10, r2=0.072)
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
            sc.box((0.0, 0.0, zl + 0.23), (0.05, 0.82, 0.035), gold_mat)  # horizontal lantern hanger arm clamping pole!
            for sgn_l in (-0.38, 0.38):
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
    poster_sky = ir.mat("SDH_G_PosterSky", "#5b9bd5", kind="paint", rough=0.36, emit=0.14)
    poster_map = ir.mat("SDH_G_PosterMap", "#dce5d8", kind="paint", rough=0.36, emit=0.12)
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

    # Calibrated East-Curb Twin-Cantilever Streetlamps (`Q26-MT-F` & `H06-GJ-F`: d=363.5 plain NO lanterns, d=397.0 north lanterns, d=336.5 south lanterns!)
    for d_lp, has_ltn in (
        (248.0, False),
        (292.0, False),
        (336.5, True),
        (363.5, False),
        (397.0, True),
        (452.0, False),
        (532.0, True),
    ):
        lx, ly, lyaw = _pose_on_polyline(SDE_EAST_NB, d_lp, lat_left_m=-7.85)
        _asymmetric_twin_cantilever_lamp(
            root, galv, sign_red, yellow_band, lamp_emit, lx, ly, lyaw, with_lanterns=has_ltn,
        )

    # Calibrated West-Curb Streetlamps (`H06-QH-R` right side confirms d=481.5 beside southbound bus stop carries red lanterns!)
    for d_wl, has_wltn in ((360.0, False), (428.0, False), (481.5, True)):
        wx_l, wy_l, wyaw_l = _pose_on_polyline(SDE_WEST_SB, d_wl, lat_left_m=-7.85)
        _asymmetric_twin_cantilever_lamp(root, galv, sign_red, yellow_band, lamp_emit, wx_l, wy_l, wyaw_l, with_lanterns=has_wltn)

    for d_sg in (244.0, 321.5, 528.0):
        sig_x, sig_y, sig_yaw = _pose_on_polyline(SDE_EAST_NB, d_sg, lat_left_m=-8.05)
        sig_qh = root.child((sig_x, sig_y, 0.15), sig_yaw)
        sig_qh.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.3), 0.14, galv, 10)
        if abs(d_sg - 321.5) < 1.0:
            # Twin-arm silver surveillance/lane-sign gantry (`H06-QH-F` x/W~0.33 & `H06-ZY-F`)
            sig_qh.beam((0.0, -3.6, 5.95), (0.0, 6.8, 5.95), 0.14, 0.14, galv)
            sig_qh.box((-0.10, 2.2, 5.85), (0.08, 1.15, 1.45), sign_blue)
            sig_qh.box((-0.15, 2.2, 5.42), (0.03, 1.08, 0.42), sign_white)
            for cy_cam in (-2.4, 4.8):
                sig_qh.box((-0.14, cy_cam, 6.14), (0.26, 0.16, 0.16), sign_white)
        else:
            sig_qh.beam((0.0, 0.0, 6.1), (0.0, 7.8, 6.1), 0.15, 0.15, galv)
            sig_qh.box((0.12, 4.5, 6.1), (0.18, 0.42, 0.96), pole_dark)

    # Calibrated East-Curb Northbound (`SDE_EAST_NB d=353.0`) & West-Curb Southbound (`SDE_WEST_SB d=468.0`) Bus Stop Shelters (`lat=-9.62m` behind bike lane & tactile strip, P04-P05!)
    bx_e, by_e, byaw_e = _pose_on_polyline(SDE_EAST_NB, 353.0, lat_left_m=-9.62)
    _bus_stop_shelter(
        root, pole_dark, galv, shelter_glass, sign_red, sign_blue, sign_white, bx_e, by_e, byaw_e,
        poster_sky=poster_sky, poster_map=poster_map, gold_mat=yellow_band, green_mat=sign_green,
    )
    bx_w, by_w, byaw_w = _pose_on_polyline(SDE_WEST_SB, 341.5, lat_left_m=-9.62)
    _bus_stop_shelter(
        root, pole_dark, galv, shelter_glass, sign_red, sign_blue, sign_white, bx_w, by_w, byaw_w,
        poster_sky=poster_sky, poster_map=poster_map, gold_mat=yellow_band, green_mat=sign_green,
        four_bay=True,
    )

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
