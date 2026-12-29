"""BJ10 H06 `shangdi-hub` (`[-13, 14]`, ENU bounds `[-13000, 14000, -12000, 15000]`, origin `(0,0,0)`).

BJ10 Upgrades (`结合 H06-GJ、QH、CY 补清河站桥下中央开口、匝道、竖碑、站亭和挑檐遮挡。核四街门口、花钵和静态车，不重复建实创大厦`):
  1. Qinghe Station Under-Bridge Central Opening, Approach Ramps, Vertical Stele, Bus Shelters & Overhang Occlusion
     (`BD_006 H06-GJ-F/R` + `BD_005 H06-QH-F/R` across `Audit_H06_QH` & `Main`/`Offset`):
     - Carves a clear `32 m`-wide pier-free **under-bridge central opening (`桥下中央开口`)** beneath the foreground
       elevated drop-off viaduct (`y_local = -20.5 m`), aligned with a patterned central ceremonial walkway and a
       deeply recessed, warmly lit ground-floor glazed station entrance concourse (`首层中央进站口`) so multi-angle
       views (`Audit_H06_QH` & `Offset`) read true depth through the viaduct portal.
     - Builds complete **north-west entrance & south-west exit approach ramps (`南北进出站匝道`)** sloping smoothly
       from the `Z = 6.35 m` viaduct deck down to ground level with stone-clad retaining walls, parapet screens,
       and the north-side blue `出口 G7` highway guide sign (`H06-GJ-F`).
     - Repositions & sculpts the tall white tapered **West Square vertical monument stele (`清河站` 站前竖碑)** at
       the front-left edge of the central plaza axis (`y_local = -92 m`), adds a dark-steel glass **curbside bus
       shelter with red/blue ad lightboxes (`公交站亭`)** directly on the Shangdi East Rd east sidewalk in the right
       foreground of `Audit_H06_QH` (`H06-GJ-F`), adds low glass underpass pavilions, and deepens the flying-wing
       roof overhang (`22 m` cantilever to `y_local = -16.8 m`) for authentic multi-angle upper-facade occlusion.
  2. Shangdi 4th St & Chuangye Rd Entrances, Sidewalk Flower Urns & Static Car Setbacks (`H06-CY-F/R`):
     - Fixes `nw_white_poly` (`w915670816`) & `se_alu_poly` per-floor spandrel + recessed `office_glass` window
       bands (eliminating BJ09's full-height `white_wall` shell that hid the windows, and matching H02 across `X=-13000`).
     - Opens authentic **4th St north & south courtyard gates (`四街门口`)** with stone gate piers, dark-framed
       pedestrian turnstile canopy (`H06-CY-F`), and Chuangye Rd campus entrance lobbies.
     - Relocates and geometrically validates every **stone flower-urn bollard (`花钵`)** strictly onto the red-brick
       sidewalks (`0` urns on asphalt/crosswalks!) and shifts the `Audit_H06_QH` northbound car off the east curb
       onto true lane asphalt while keeping `path-1..3` and `X = -13000` seams `100%` clear (`SHICHUANG_RESERVE` untouched).
"""

from __future__ import annotations

import math
from random import Random
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.storefront import display as shop_display
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian

TILE_BOX = sbox(-13000.0, 14000.0, -12000.0, 15000.0)
CORE_SAFE = sbox(-12999.85, 14000.15, -12000.15, 14999.85)
CTX_BOX = sbox(-13079.0, 13921.0, -11921.0, 15079.0)

# Exact Shichuang Tower + 2F White Podium reservation polygon (loaded once by coordinator from H01; NEVER rebuilt here!)
SHICHUANG_RESERVE = Polygon([
    (-13000.0, 14000.5),
    (-12930.0, 14000.5),
    (-12902.0, 14050.0),
    (-12914.0, 14078.0),
    (-13000.0, 14050.0),
])

# Exact OSM polylines shared across X = -13000.0 with H02 `shangdi-five` (extended west of -13000 before clipping!)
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

# Shangdi East Rd West Carriageway (Southbound `w139542967` + `w1171296741`, `oneway=yes` SSE)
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

# Shangdi East Rd East Carriageway (Northbound `w1171296744` + `w1172167563`, `oneway=yes` NNW)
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

# North Transit Hub Drop-Off Loop (`Y >= 14445`, leaving the West Square `Y = 14210..14435` wide open!)
HUB_DROPOFF_LOOP = LineString([
    (-12901.2, 14447.05),
    (-12883.7, 14453.5),
    (-12858.2, 14460.1),
    (-12798.0, 14474.5),
    (-12808.0, 14498.0),
    (-12827.0, 14540.1),
    (-12852.2, 14590.4),
    (-12915.0, 14555.0),
])


def _emit(root, geom, z0: float, z1: float, mat: int, clip_box=TILE_BOX) -> None:
    c = geom.intersection(clip_box)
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


def _arrow(root, wx: float, wy: float, bearing_deg: float, mat: int, turn: int = 0) -> None:
    if not (-12995.0 <= wx <= -12005.0 and 14005.0 <= wy <= 14995.0):
        return
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx, wy, 0.0), yaw)
    z = 0.0038
    sc.quad((-2.1, -0.14, z), (1.0, -0.14, z), (1.0, 0.14, z), (-2.1, 0.14, z), mat)
    sc.poly3d(((1.0, -0.46, z), (2.4, 0.0, z), (1.0, 0.46, z)), mat)
    if turn != 0:
        sg = 1.0 if turn > 0 else -1.0
        sc.quad((-0.4, min(0.14 * sg, 0.80 * sg), z), (0.16, min(0.14 * sg, 0.80 * sg), z),
                (0.16, max(0.14 * sg, 0.80 * sg), z), (-0.4, max(0.14 * sg, 0.80 * sg), z), mat)
        sc.poly3d(((-0.72, 0.80 * sg, z), (-0.12, 1.46 * sg, z), (0.46, 0.80 * sg, z)), mat)


def _white_arch_guardrail(root, pts: list[tuple[float, float]], fence_mat: int, base_mat: int) -> None:
    """Beijing white U-arch central median guardrail (`H06-GJ-F/R` & `H06-QH-F/R` foreground!), grounded at Z=0."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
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
    loop_e = HUB_DROPOFF_LOOP.buffer(4.60, cap_style=2, join_style=2)

    junc_5th_sde = Point_box(-12901.2, 14447.05, 17.5, 15.0, 25.0)
    junc_4th_sde = Point_box(-12746.5, 14185.2, 18.5, 15.5, 28.0)
    # Authentic `R = 3.5 m` rounded curb fillets at 4th St x Chuangye Rd (`H06-CY-F` & `H06-CY-R` curved brick corners!)
    junc_4th_cy = unary_union([sd4_p, cy_p]).intersection(Point(-12919.985, 14107.929).buffer(18.0)).buffer(3.5, join_style=1).buffer(-3.5, join_style=1)

    campus_throats = unary_union([
        LineString([(-12958.0, 14192.0), (-12944.0, 14198.0)]).buffer(3.8, cap_style=2),
        LineString([(-12856.0, 14140.0), (-12848.0, 14156.0)]).buffer(3.8, cap_style=2),
        LineString([(-12798.0, 14258.0), (-12814.0, 14250.0)]).buffer(4.0, cap_style=2),
    ])

    main_arterial = unary_union([sde_w, sde_e, sde_center_fill, junc_5th_sde, junc_4th_sde])
    branch_streets = unary_union([sd4_p, cy_p, sd5_p, junc_4th_cy, loop_e, campus_throats])
    road_union = unary_union([main_arterial, branch_streets])

    med_ribbon = Polygon(list(SDE_WEST_SB.coords) + list(reversed(SDE_EAST_NB.coords))).buffer(0)
    med_islands = med_ribbon.difference(road_union.buffer(0.25)).intersection(
        unary_union([sbox(-12998.0, 14472.0, -12880.0, 14675.0), sbox(-12740.0, 14002.0, -12600.0, 14165.0)])
    )
    hub_island = Polygon([
        (-12888.0, 14462.0), (-12818.0, 14482.0), (-12845.0, 14552.0), (-12915.0, 14528.0),
    ]).difference(road_union.buffer(0.35))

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
        (HUB_DROPOFF_LOOP, 4.60),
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
    plaza_band = mat("WestSquareBand", "#7c7972", rough=0.78)
    apron_lot = mat("ApronLot", "#87847d", rough=0.83)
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

    active_ground = sbox(-13000.0, 14000.0, -12380.0, 14820.0)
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
        (HUB_DROPOFF_LOOP, 4.60),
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

    # Open Qinghe Station West Square Forecourt (`清河站西广场`, `Y = 14195..14700`) + Ceremonial Central Axis Walkway (`H06-GJ-F`!)
    hub_forecourt = sbox(-12910.0, 14195.0, -12420.0, 14710.0)
    carve_out = unary_union([
        road_union.buffer(0.06),
        all_islands.buffer(0.02),
        unary_union(curb_list).buffer(0.01),
        unary_union(sw_list).buffer(0.01),
    ])
    plaza_clean = hub_forecourt.difference(carve_out)
    _emit(root, plaza_clean, -0.02, 0.145, plaza_light)

    # Wide Ceremonial Central Pedestrian Axis (`H06-GJ-F` center!) leading straight from Shangdi East Rd into the Under-Bridge Central Opening!
    central_walk = LineString([(-12798.0, 14300.5), (-12655.0, 14379.2)]).buffer(14.0, cap_style=2).intersection(plaza_clean.buffer(-0.25))
    _paint(root, central_walk, 0.1462, plaza_axis)
    for sd_cw in ("left", "right"):
        _paint(root, LineString([(-12798.0, 14300.5), (-12655.0, 14379.2)]).parallel_offset(14.0, sd_cw).buffer(0.45).intersection(plaza_clean.buffer(-0.25)), 0.1468, plaza_band)

    for kg_p in range(-4, 9):
        band_ln = LineString([(-12820.0 + kg_p * 18.0, 14210.0), (-12680.0 + kg_p * 18.0, 14460.0)])
        _paint(root, band_ln.buffer(0.28).intersection(plaza_clean.buffer(-0.4)), 0.1465, plaza_band)

    _emit(root, active_ground.difference(hub_forecourt).difference(carve_out), -0.02, 0.140, apron_lot)

    # Continuous White U-Arch Median Guardrail + Double Yellow Center Lines along Shangdi East Rd (`H06-GJ-F/R` & `H06-QH-F/R`!)
    # Break cleanly at the `(-12775, 14275)` pedestrian crossing & keep continuous across `Y = 14206..14432`
    sde_mid_n = [(-12888.0, 14432.5), (-12861.8, 14385.8), (-12831.5, 14328.7), (-12789.0, 14289.0)]
    sde_mid_s = [(-12780.5, 14274.5), (-12759.5, 14206.1)]
    for seg_pts in (sde_mid_n, sde_mid_s):
        seg_ln = LineString(seg_pts)
        for dy_off in (-0.18, 0.18):
            _paint(root, seg_ln.parallel_offset(abs(dy_off), "left" if dy_off > 0 else "right").buffer(0.06), 0.0036, paint_yellow)
        _white_arch_guardrail(root, seg_pts, fence_white, fence_base)

    # Crisp Lane Markings, Curbside Parking Stalls (`H06-CY-F/R`), Crosswalks & Arrows
    junc_mask = unary_union([
        Point_box(-12901.2, 14447.05, 18.5, 16.0, 25.0),
        Point_box(-12746.5, 14185.2, 19.5, 16.5, 28.0),
        Point_box(-12919.985, 14107.929, 14.5, 14.5, 24.5),
    ])

    for ln_m, off_m in ((SD5_LINE, 2.70), (SD4_LINE, 2.70), (CHUANGYE_LINE, 3.00)):
        for sd_m in ("left", "right"):
            _paint(root, ln_m.parallel_offset(off_m, sd_m).buffer(0.065, cap_style=2).difference(junc_mask), 0.0035, paint_white)

    sd4_n_stalls = SD4_LINE.parallel_offset(3.95, "right").buffer(1.05, cap_style=2).intersection(sbox(-12978.0, 14080.0, -12938.0, 14112.0))
    _paint(root, sd4_n_stalls.exterior.buffer(0.055).difference(junc_mask), 0.0036, paint_white)

    for ln_d in (CHUANGYE_LINE, SD4_LINE, SDE_WEST_SB, SDE_EAST_NB):
        rib_d = ln_d.buffer(0.065, cap_style=2).difference(junc_mask)
        b_min_y, b_max_y = int(ln_d.bounds[1]) - 2, int(ln_d.bounds[3]) + 2
        for yd in range(max(14002, b_min_y), min(14996, b_max_y), 10):
            _paint(root, rib_d.intersection(sbox(-13000.0, float(yd), -12000.0, float(yd + 4))), 0.0035, paint_white)

    for ln_sde in (SDE_WEST_SB, SDE_EAST_NB):
        for sd_s in ("left", "right"):
            _paint(root, ln_sde.parallel_offset(3.55, sd_s).buffer(0.07, cap_style=2).difference(junc_mask), 0.0035, paint_white)
    _paint(root, HUB_DROPOFF_LOOP.parallel_offset(3.8, "right").buffer(0.08, cap_style=2).difference(junc_mask), 0.0036, paint_yellow)

    def zebra_across(cx: float, cy: float, road_bearing_deg: float, half_w: float, count: int) -> None:
        yaw = 0.5 * math.pi - math.radians(road_bearing_deg)
        sc = root.child((cx, cy, 0.0), yaw)
        for kz in range(-count, count + 1):
            vy = kz * 1.05
            if abs(vy) <= half_w:
                sc.quad((-1.9, vy - 0.24, 0.0037), (1.9, vy - 0.24, 0.0037), (1.9, vy + 0.24, 0.0037), (-1.9, vy + 0.24, 0.0037), paint_white)
        sc.quad((-3.1, -half_w, 0.0037), (-2.72, -half_w, 0.0037), (-2.72, half_w, 0.0037), (-3.1, half_w, 0.0037), paint_white)

    zebra_across(-12912.5, 14441.9, 66.09, 4.6, 4)
    zebra_across(-12909.5, 14461.2, 149.2, 5.8, 5)
    zebra_across(-12893.5, 14433.8, 149.2, 5.8, 5)
    zebra_across(-12761.5, 14199.5, 149.2, 5.8, 5)
    zebra_across(-12784.5, 14281.5, 149.2, 11.2, 10)
    zebra_across(-12765.0, 14180.5, 246.94, 4.6, 4)
    zebra_across(-12908.0, 14113.3, 246.94, 4.6, 4)
    zebra_across(-12931.5, 14103.0, 246.94, 4.6, 4)
    zebra_across(-12925.5, 14120.2, 155.53, 4.9, 4)
    zebra_across(-12914.2, 14095.5, 155.53, 4.9, 4)

    _arrow(root, -12966.0, 14418.2, 66.09, paint_white, turn=0)
    _arrow(root, -12932.0, 14433.2, 66.09, paint_white, turn=-1)
    _arrow(root, -12783.5, 14253.5, 149.20, paint_white, turn=0)
    _arrow(root, -12770.5, 14231.5, 149.20, paint_white, turn=-1)
    _arrow(root, -12804.0, 14271.0, 329.20, paint_white, turn=0)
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
    worn_tracks(sc_o, 4.0, 110.0, (-1.7, 1.7), asphalt_wear, seed=60604)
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


def _courtyard_wall(
    root,
    pts: list[tuple[float, float]],
    pier_mat: int,
    cap_mat: int,
    rail_mat: int,
    gate_spans_m: list[tuple[float, float]] | None = None,
    gate_pier_mat: int | None = None,
) -> None:
    """Stone-pier & wrought-iron picket courtyard wall (`H06-CY-F/R`) with clean campus entrance gate openings!"""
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
    """Grounded 1F glazed campus entrance lobby canopy along 4th St & Chuangye Rd."""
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
    """Rebuild Qinghe Station West Square, Under-Bridge Central Opening, Ramps, Vertical Stele & Big Overhang (`H06-GJ` + `H06-QH`)."""
    # Station local frame centered at `(-12668.0, 14372.0)`, oriented SSE (`-61.23 deg`) so local `-Y` faces WSW (`241.2 deg`) toward Shangdi East Rd!
    stn_yaw = math.radians(-61.23)
    stn = root.child((-12668.0, 14372.0, 0.0), stn_yaw)

    # --- LAYER A: Open West Square Forecourt Monuments, Pavilions & Highway Sign (`y_local in [-112, -32]`) ---
    # 1. Prominent White Tapered Vertical Monument Stele (`清河站` 站前竖碑, `H06-GJ-F` & `H06-GJ-R` front-left of central walk!)
    #    Placed at `(x_local = -18.5, y_local = -92.0)` so it stands cleanly in the open forecourt in BOTH `Audit_H06_QH` & `Offset`!
    stele = stn.child((-18.5, -92.0, 0.145), 0.0)
    stele.box((0.0, 0.0, 0.28), (2.75, 1.85, 0.56), p["viaduct_pier"])
    stele.box((0.0, 0.0, 3.95), (1.48, 0.76, 6.90), p["stn_roof"])
    stele.cylinder((0.0, -0.38, 7.38), (0.0, 0.38, 7.38), 0.74, p["stn_roof"], 14)
    stele.box((-0.56, -0.40, 4.10), (0.14, 0.04, 6.10), p["hub_blue"])
    stele.text_3d("清", (0.08, -0.42, 6.15), 0.52, p["hub_blue"], local_yaw=0.0, max_width=1.0, bold=True, depth=0.03)
    stele.text_3d("河", (0.08, -0.42, 5.40), 0.52, p["hub_blue"], local_yaw=0.0, max_width=1.0, bold=True, depth=0.03)
    stele.text_3d("站", (0.08, -0.42, 4.65), 0.52, p["hub_blue"], local_yaw=0.0, max_width=1.0, bold=True, depth=0.03)

    # 2. Blue `出口 G7 ↑ 80m` Expressway Guide Sign & North Underpass Kiosk (`H06-GJ-F` left-midground!)
    g7s = stn.child((-44.0, -96.0, 0.145), 0.18)
    g7s.cylinder((-0.85, 0.0, 0.0), (-0.85, 0.0, 4.9), 0.08, p["hub_silver"], 8)
    g7s.cylinder((0.85, 0.0, 0.0), (0.85, 0.0, 4.9), 0.08, p["hub_silver"], 8)
    g7s.box((0.0, -0.05, 3.85), (2.25, 0.07, 2.35), p["hub_blue"])
    g7s.text_3d("出口", (0.0, -0.10, 4.55), 0.30, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.02)
    g7s.text_3d("↑ G7", (0.0, -0.10, 3.75), 0.36, p["sign_white"], local_yaw=0.0, max_width=1.9, bold=True, depth=0.02)

    # Low dark-framed glazed metro/underpass entrance pavilions flanking the north & south plaza (`H06-GJ-F` left & `H06-QH-F` right!)
    for px_k, py_k, wx_k, wy_k in ((-52.0, -78.0, 9.5, 4.6), (52.0, -54.0, 5.2, 4.8)):
        ksk = stn.child((px_k, py_k, 0.145), 0.0)
        ksk.box((0.0, 0.0, 1.85), (wx_k, wy_k, 3.55), p["stn_glass"])
        ksk.box((0.0, 0.0, 3.68), (wx_k + 0.9, wy_k + 0.9, 0.22), p["hub_dark"])
        for cx_k in (-0.5 * wx_k + 0.18, 0.0, 0.5 * wx_k - 0.18):
            for cy_k in (-0.5 * wy_k + 0.18, 0.5 * wy_k - 0.18):
                ksk.box((cx_k, cy_k, 1.85), (0.18, 0.18, 3.55), p["hub_silver"])
    stn.box((78.0, -41.0, 4.65), (22.0, 9.5, 1.15), p["stn_roof"])
    stn.box((78.0, -41.0, 2.35), (19.5, 7.8, 3.60), p["hub_glass"])

    # Ceremonial central walkway low dark-frame plaza bollards & sleek dark post lamps (`H06-GJ-F` center!)
    for ky_pl in (-98.0, -82.0, -66.0, -50.0, -35.0):
        for sx_pl in (-14.2, 14.2):
            stn.cylinder((sx_pl, ky_pl, 0.145), (sx_pl, ky_pl, 4.25), 0.075, p["hub_dark"], 8)
            stn.box((sx_pl - (0.35 if sx_pl > 0 else -0.35), ky_pl, 4.22), (0.75, 0.18, 0.10), p["hub_dark"])
    for kx_bl in range(-12, 13, 3):
        stn.cylinder((float(kx_bl), -104.0, 0.145), (float(kx_bl), -104.0, 0.92), 0.11, p["stn_stone"], 10)

    # 3. Tall 29 m High-Mast Stadium Plaza Floodlight Towers (`H06-GJ-F` left & `H06-QH-F` right!)
    for mx_t, my_t in ((-38.0, -62.0), (62.0, -32.0)):
        stn.cylinder((mx_t, my_t, 0.145), (mx_t, my_t, 29.2), 0.40, p["hub_silver"], 12, r2=0.20)
        stn.cylinder((mx_t, my_t, 28.5), (mx_t, my_t, 29.0), 1.95, p["hub_dark"], 16)
        stn.cylinder((mx_t, my_t, 28.35), (mx_t, my_t, 28.55), 1.75, p["interior_light"], 16)

    # --- LAYER B: Foreground Elevated Viaduct, 32 m Under-Bridge Central Opening & Approach Ramps (`桥下中央开口 + 匝道`) ---
    # Main elevated viaduct deck (`y_local = -20.5 m, Z = 5.65..7.25 m`) spanning smoothly over the central portal!
    stn.box((0.0, -20.5, 6.42), (248.0, 12.8, 1.52), p["viaduct_conc"])
    stn.box((0.0, -26.65, 7.48), (248.4, 0.68, 1.02), p["stn_stone"])
    # Warm amber-yellow translucent wind/noise barrier panels along viaduct front & rear parapets (`H06-GJ-F/R` & `H06-QH-F/R`)
    stn.box((0.0, -26.55, 8.85), (246.0, 0.20, 1.72), p["amber_screen"])
    stn.box((0.0, -26.55, 9.76), (246.4, 0.28, 0.14), p["hub_silver"])
    for kp_v in range(-34, 35):
        stn.box((kp_v * 3.55, -26.60, 8.85), (0.13, 0.30, 1.82), p["hub_dark"])

    # Wide Pier-Free **Under-Bridge Central Opening (`x_local in [-16.5, +16.5]`, `33 m` clear portal!)**:
    # Monumental twin portal piers at `x_local = ±17.8 m`, plus outer viaduct piers at `±42, ±66, ±90, ±114 m` (NO piers in `[-16.5, +16.5]`!)
    for kx_vp in (-114, -90, -66, -42, -17.8, 17.8, 42, 66, 90, 114):
        pw = 2.15 if abs(abs(kx_vp) - 17.8) < 1.0 else 1.50
        for vy_p in (-23.6, -17.4):
            stn.box((float(kx_vp), vy_p, 2.85), (pw, 1.45, 5.45), p["viaduct_pier"])
        stn.box((float(kx_vp), -20.5, 5.38), (pw + 0.35, 11.6, 0.82), p["viaduct_conc"])
    # Bright soffit downlights & portal fascia beam framing the Under-Bridge Central Opening (`H06-GJ-F` center!)
    stn.box((0.0, -20.5, 5.62), (33.0, 12.2, 0.12), p["stn_stone"])
    for kx_lt in (-10.0, -3.5, 3.5, 10.0):
        stn.box((kx_lt, -21.5, 5.54), (2.4, 1.2, 0.06), p["interior_light"])

    # **North-West Approach Ramp (`北侧进站匝道`, `x_local = -112 -> -172`, descending continuously from `Z = 6.42 m` to `Z = 0.25 m`!)**
    n_ramp_pts = [(-112.0, -21.5, 6.42), (-132.0, -30.5, 4.65), (-152.0, -42.5, 2.45), (-172.0, -56.0, 0.35)]
    # **South-West Departure Ramp (`南侧出站匝道`, `x_local = +112 -> +172`, descending continuously from `Z = 6.42 m` to `Z = 0.25 m`!)**
    s_ramp_pts = [(112.0, -21.5, 6.42), (132.0, -31.0, 4.55), (152.0, -43.5, 2.35), (172.0, -57.5, 0.35)]
    for ramp_seq in (n_ramp_pts, s_ramp_pts):
        for idx_r, ((x0, y0, z0), (x1, y1, z1)) in enumerate(zip(ramp_seq, ramp_seq[1:])):
            stn.beam((x0, y0, z0), (x1, y1, z1), 8.8, 1.25, p["viaduct_conc"])
            stn.beam((x0, y0 - 4.2, z0 + 0.85), (x1, y1 - 4.2, z1 + 0.85), 0.45, 0.95, p["stn_stone"])
            stn.beam((x0, y0 - 4.2, z0 + 1.65), (x1, y1 - 4.2, z1 + 1.65), 0.16, 0.72, p["amber_screen"])
            xm, ym, zm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
            if idx_r == 0:
                stn.box((xm, ym, 0.5 * (zm - 0.4)), (1.6, 5.8, max(0.8, zm - 0.5)), p["viaduct_pier"])
            else:
                # Stone-clad solid ramp retaining abutment wall near toe (`H06-GJ-R` & `H06-GJ-F`!)
                seg_l = math.hypot(x1 - x0, y1 - y0)
                r_sc = stn.child((xm, ym, 0.145), math.atan2(y1 - y0, x1 - x0))
                r_sc.box((0.0, 0.0, 0.5 * max(0.5, zm - 0.2)), (seg_l + 0.4, 8.4, max(0.5, zm - 0.2)), p["stn_stone"])

    # --- LAYER C: Qinghe HSR Station Ground-Floor Open Entrance Concourse, Slanted Columns & Deep Flying-Wing Roof ---
    # 1. Ground Base Plinth SPLIT left & right of `x_local in [-16.0, +16.0]` to open the **Ground-Floor Central Entrance Hall (`首层中央进站大厅`)**!
    for sx_plinth in (-51.5, 51.5):
        stn.box((sx_plinth, 18.0, 3.65), (71.0, 32.0, 7.05), p["stn_stone"])
    # Recessed Central Ground-Floor Glazed Entrance Concourse (`x_local in [-16.0, +16.0], y_local = +4.5..+22.0, Z = 0.145..6.85 m`)
    stn.box((0.0, 25.0, 3.65), (34.0, 18.0, 7.05), p["interior_wall"])
    stn.box((0.0, 11.0, 0.17), (32.0, 24.0, 0.06), p["stn_stone"])
    stn.box((0.0, 10.5, 5.45), (31.6, 12.0, 0.18), p["interior_light"])
    # Entrance portal canopy fascia & multi-bay glass sliding entrance doors visible straight through the Under-Bridge Central Opening!
    stn.box((0.0, 3.8, 5.85), (32.4, 3.2, 1.45), p["hub_dark"])
    stn.text_3d("清河站 · 进站口", (0.0, 2.12, 5.82), 0.72, p["sign_white"], local_yaw=0.0, max_width=14.0, bold=True, depth=0.05)
    for kx_dr in range(-12, 15, 4):
        stn.box((float(kx_dr), 5.2, 2.65), (3.4, 0.22, 4.95), p["shop_glass"])
        stn.box((float(kx_dr) - 1.85, 5.15, 2.65), (0.24, 0.36, 5.00), p["hub_dark"])
    for kx_gl in (-12.0, -4.0, 4.0, 12.0):
        stn.box((kx_gl, 8.5, 5.15), (2.2, 4.5, 0.10), p["interior_light"])

    # 2. Deeply Recessed Upper Louvered Glass Curtain Wall (`y_local = +5.5 m`, `22.3 m` behind `-16.8 m` upper roof knife-edge!)
    stn.box((0.0, 20.0, 16.0), (166.0, 29.0, 17.8), p["stn_glass"])
    for kz_lv in range(11):
        z_lv = 9.2 + kz_lv * 1.42
        stn.box((0.0, 5.32, z_lv), (165.6, 0.48, 0.18), p["hub_silver"])
    for kb_m in range(-3, 4):
        stn.box((kb_m * 23.5, 5.15, 16.0), (0.65, 0.75, 17.6), p["hub_dark"])

    # 3. Monumental Inclined White Steel Slanted Columns (`大斜柱`, 8 piers leaning boldly forward WSW to `-12.6 m`!)
    for kb_col in range(8):
        xc = -80.5 + kb_col * 23.0
        stn.beam((xc, 2.2, 6.8), (xc, -12.6, 24.9), 1.36, 1.46, p["stn_roof"])
        stn.beam((xc, 2.2, 6.8), (xc, 5.4, 24.6), 0.90, 0.98, p["hub_silver"])
        if kb_col > 0:
            stn.beam((xc, -5.6, 16.8), (xc - 5.8, -12.2, 24.8), 0.54, 0.60, p["stn_roof"])
        if kb_col < 7:
            stn.beam((xc, -5.6, 16.8), (xc + 5.8, -12.2, 24.8), 0.54, 0.60, p["stn_roof"])

    # 4. Deep Winged Trapezoidal Big-Overhang Roof (`挑檐遮挡`, `y_local = -16.8 .. +36.0 m`, `22 m` cantilever!)
    #    Casts authentic deep overhang occlusion across `清 河 站` characters & upper facade across `Audit_H06_QH` & `Offset`!
    for kz_rf in range(7):
        t_rf = kz_rf / 6.0
        z0_r = 24.65 + t_rf * 2.55
        z1_r = z0_r + 0.46
        w_flare = 172.0 + t_rf * 28.0
        y_front = -13.8 - t_rf * 3.0
        mat_r = p["stn_soffit"] if kz_rf < 4 else p["stn_roof"]
        stn.box((0.0, 0.5 * (y_front + 36.0), 0.5 * (z0_r + z1_r)), (w_flare, 36.0 - y_front, z1_r - z0_r), mat_r)
    # Structural white soffit ribs projecting along the 7 mega-column bays (`H06-GJ-F` & `H06-GJ-R` roof coffers!)
    for kb_rib in range(8):
        x_rib = -80.5 + kb_rib * 23.0
        stn.beam((x_rib, 5.2, 24.55), (x_rib, -14.2, 25.05), 0.95, 0.55, p["stn_roof"])
    stn.box((0.0, -16.7, 27.45), (201.5, 1.9, 0.74), p["stn_roof"])
    stn.beam((-85.5, -13.6, 24.65), (-100.2, -16.6, 27.45), 2.3, 0.88, p["stn_roof"])
    stn.beam((85.5, -13.6, 24.65), (100.2, -16.6, 27.45), 2.3, 0.88, p["stn_roof"])
    stn.box((0.0, 14.0, 28.8), (148.0, 32.0, 1.9), p["stn_roof"])

    # Glowing Red/Gold `清 河 站` Characters mounted on the upper louvered facade UNDER the deep `22 m` roof overhang (`挑檐遮挡`!)
    stn.text_3d("清  河  站", (0.0, 4.30, 21.4), 2.55, p["fascia_red"], local_yaw=0.0, max_width=24.0, bold=True, depth=0.14)

    # Lower Track-Shed Platform Canopies extending north & south behind the approach ramps (`Z = 7.2..11.2 m`)
    for sx_wing in (-122.0, 122.0):
        stn.box((sx_wing, 10.0, 9.2), (68.0, 34.0, 3.8), p["hub_silver"])
        stn.box((sx_wing, -4.0, 8.8), (66.0, 8.0, 2.6), p["hub_glass"])


def build_blocks(ir, root) -> None:
    """Qinghe Station 4-Layer West Square + Under-Bridge Portal, North Hub (`w817111080`), & `H06-CY` Streetwalls."""
    p = {
        "hub_silver": ir.mat("SDH_B_HubSilver", "#cfd5dc", kind="metal", rough=0.34, metal=0.45),
        "hub_dark": ir.mat("SDH_B_HubDark", "#323840", kind="metal", rough=0.42, metal=0.42),
        "hub_glass": ir.mat("SDH_B_HubGlass", "#2f485b", kind="facade_glass", rough=0.08, metal=0.22),
        "hub_blue": ir.mat("SDH_B_HubBlue", "#1c5aa6", kind="paint", rough=0.36),
        "stn_roof": ir.mat("SDH_B_StationRoof", "#eaedf0", kind="metal", rough=0.30, metal=0.32),
        "stn_soffit": ir.mat("SDH_B_StationWoodSoffit", "#b68759", rough=0.60),
        "stn_stone": ir.mat("SDH_B_StationStone", "#c6c1b7", rough=0.68),
        "stn_glass": ir.mat("SDH_B_StationGlass", "#2b3e4e", kind="facade_glass", rough=0.09, metal=0.20),
        "viaduct_conc": ir.mat("SDH_B_ViaductConc", "#94928b", rough=0.74),
        "viaduct_pier": ir.mat("SDH_B_ViaductPier", "#838079", rough=0.78),
        "amber_screen": ir.mat("SDH_B_AmberScreen", "#d5b24a", kind="glass", rough=0.18, metal=0.10),
        "white_wall": ir.mat("SDH_B_WhiteWall", "#e5e6e1", rough=0.62),
        "alu_silver": ir.mat("SDH_B_AluSilver", "#b5bbc2", kind="metal", rough=0.38, metal=0.35),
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
        "gate_granite": ir.mat("SDH_B_GateGranite", "#1f2328", rough=0.40),
        "interior_wall": ir.mat("SDH_B_InteriorWall", "#363430", rough=0.82),
        "interior_light": ir.mat("SDH_B_InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat("SDH_B_Shelf", "#c4baa6", rough=0.66),
    }

    # 1. Rebuilt Multi-Layer Qinghe Station, Under-Bridge Central Opening, Ramps & Open West Square
    _build_qinghe_station_and_west_square_hierarchy(root, p)

    # 2. Qinghe North-West Bus Transit Hub (`清河交通枢纽 w817111080`, north of `Y = 14450`, ahead of `Main`!)
    hub_pts = [
        (-12905.78, 14580.06), (-12904.40, 14570.93), (-12881.96, 14526.25), (-12861.81, 14535.37),
        (-12849.90, 14510.29), (-12869.26, 14501.39), (-12858.27, 14480.06), (-12855.52, 14474.72),
        (-12838.35, 14472.19), (-12819.68, 14463.86), (-12798.00, 14458.00),
        (-12755.00, 14488.00), (-12775.00, 14555.00), (-12862.26, 14595.56),
    ]
    hub_poly = Polygon(hub_pts)
    _emit(root, hub_poly, 0.145, 1.15, p["stn_stone"], CORE_SAFE)
    for z0_h in (1.15, 5.75):
        _emit(root, hub_poly.buffer(-0.25), z0_h, z0_h + 3.80, p["hub_glass"], CORE_SAFE)
        _emit(root, hub_poly, z0_h + 3.80, z0_h + 4.60, p["hub_silver"], CORE_SAFE)
    _emit(root, hub_poly.buffer(2.0), 10.35, 11.20, p["hub_silver"], CORE_SAFE)
    canopy_arc = LineString([(-12862.0, 14478.0), (-12838.0, 14473.0), (-12812.0, 14464.0)]).buffer(4.5, cap_style=2)
    _emit(root, canopy_arc, 5.35, 5.85, p["hub_silver"], CORE_SAFE)
    for kx_c, ky_c in ((-12858.0, 14475.5), (-12836.0, 14470.5), (-12814.0, 14462.5)):
        root.cylinder((kx_c - 1.5, ky_c - 1.1, 0.145), (kx_c, ky_c, 5.35), 0.22, p["hub_dark"], 10)
    hub_sign = root.child((-12842.0, 14471.5, 0.145), math.radians(-148.0))
    hub_sign.box((0.0, 0.0, 10.85), (24.0, 0.42, 1.25), p["hub_blue"])
    hub_sign.text_3d("清河站公交枢纽", (0.0, -0.26, 10.85), 0.68, p["sign_white"], local_yaw=0.0, max_width=21.0, bold=True, depth=0.05)

    # 3. `H06-CY` Verified Buildings, True Per-Floor Window Bands & 4th St Courtyard Gates (`Audit_H06_CY` & `Route_03`!)
    x_seam_clip = sbox(-13000.0, 14000.15, -12000.15, 14999.85)
    _, _, road_union, med_islands, hub_island = _road_geometries()
    bldg_keepout = unary_union([road_union.buffer(3.90), med_islands, hub_island, SHICHUANG_RESERVE.buffer(1.5)])

    # 3a. NW Corner of 4th St x Chuangye Rd (`w915670816`, exact 5F `19.5 m` crisp white research block synchronized with H02!)
    #     Fixes BJ09 solid-wall bug by extruding spandrels (`white_wall`) and recessed window bands (`buffer(-0.18)` `office_glass`)
    #     separately per floor, plus vertical white mullion piers along south & east walls (`H06-CY-F`)!
    nw_white_poly = Polygon([
        (-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02), (-13017.17, 14096.14),
        (-12945.00, 14127.50), (-12957.00, 14153.50), (-12996.79, 14133.77), (-13011.91, 14168.65),
    ])
    _emit(root, nw_white_poly, 0.14, 1.05, p["white_wall"], x_seam_clip)
    _emit(root, nw_white_poly.buffer(-0.18), 1.05, 2.95, p["office_glass"], x_seam_clip)
    _emit(root, nw_white_poly, 2.95, 3.60, p["white_wall"], x_seam_clip)
    fh_nw = (19.5 - 3.6) / 4.0
    for fi_w in range(4):
        zfw = 3.60 + fi_w * fh_nw
        _emit(root, nw_white_poly, zfw, zfw + 1.10, p["white_wall"], x_seam_clip)
        _emit(root, nw_white_poly.buffer(-0.18), zfw + 1.10, zfw + fh_nw - 0.20, p["office_glass"], x_seam_clip)
        _emit(root, nw_white_poly, zfw + fh_nw - 0.20, zfw + fh_nw, p["white_wall"], x_seam_clip)
    _emit(root, nw_white_poly.buffer(0.12), 19.5, 20.15, p["cream_trim"], CORE_SAFE)

    # Vertical white facade piers dividing `nw_white_poly` south & east window bands into multi-pane casements (`H06-CY-F`!)
    s_edge_yaw = math.atan2(14127.50 - 14096.14, -12945.00 - (-13017.17))
    s_fac = root.child((-13000.0, 14103.60, 0.14), s_edge_yaw)
    for ks_m in range(1, 13):
        s_fac.box((ks_m * 4.6, 0.12, 9.6), (0.85, 0.28, 19.1), p["white_wall"])
    e_edge_yaw = math.atan2(14153.50 - 14127.50, -12957.00 - (-12945.00))
    e_fac = root.child((-12945.00, 14127.50, 0.14), e_edge_yaw)
    for ke_m in range(1, 6):
        e_fac.box((ke_m * 4.6, 0.12, 9.6), (0.85, 0.28, 19.1), p["white_wall"])

    # Dark-steel glazed entrance porch canopy & pitched-roof pedestrian gatehouse on south facade (`H06-CY-F` center-left!)
    porch = root.child((-12961.5, 14119.2, 0.14), s_edge_yaw)
    porch.box((0.0, -1.8, 1.95), (9.6, 4.2, 3.85), p["hub_glass"])
    porch.box((0.0, -1.8, 3.96), (10.3, 4.6, 0.24), p["hub_dark"])
    for px_p in (-4.6, -1.5, 1.5, 4.6):
        porch.box((px_p, -3.95, 1.95), (0.18, 0.18, 3.85), p["hub_dark"])
    # Pedestrian turnstile kiosk with dark gable canopy at the 4th St north courtyard gate (`H06-CY-F` center!)
    gate_ksk = root.child((-12955.0, 14104.2, 0.14), s_edge_yaw)
    gate_ksk.box((0.0, 0.0, 1.35), (2.8, 2.2, 2.65), p["hub_glass"])
    gate_ksk.box((0.0, 0.0, 2.75), (3.4, 2.7, 0.22), p["hub_dark"])
    gate_ksk.beam((-1.6, 0.0, 2.86), (0.0, 0.0, 3.35), 2.7, 0.16, p["hub_dark"])
    gate_ksk.beam((1.6, 0.0, 2.86), (0.0, 0.0, 3.35), 2.7, 0.16, p["hub_dark"])

    # 3b. SE Block across 4th St x Chuangye Rd (`H06-CY-R` 4F silver-grey aluminum tech building with true layered window bays!)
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

    # 3c. Courtyard Perimeter Walls (`院墙`) with Open **4th St & Chuangye Rd Courtyard Entrances (`四街门口`)**!
    #     North-of-4th-St fence starts at `(-12999.6, 14084.3)` to meet H02 `(-13000.4, 14084.0)` seamlessly at `X=-13000`,
    #     with a `7.8 m` open courtyard entrance gate at `s in [43.5, 51.5]` facing `nw_white_poly`'s glazed porch & kiosk!
    _courtyard_wall(
        root,
        [(-12999.6, 14084.3), (-12933.5, 14113.2), (-12948.5, 14147.0)],
        p["stn_stone"],
        p["cream_trim"],
        p["iron_fence"],
        gate_spans_m=[(43.5, 51.5), (84.0, 91.5)],
        gate_pier_mat=p["gate_granite"],
    )
    # South-east of 4th St courtyard wall with a `7.5 m` open 4th St south entrance gate (`s in [28.0, 35.5]`)!
    _courtyard_wall(
        root,
        [(-12906.0, 14090.2), (-12842.0, 14118.2)],
        p["stn_stone"],
        p["cream_trim"],
        p["iron_fence"],
        gate_spans_m=[(28.0, 35.5)],
        gate_pier_mat=p["gate_granite"],
    )
    # South-west of 4th St x Chuangye Rd fence (strictly north-east of `SHICHUANG_RESERVE`, with open gate `[22.0, 29.5]`)!
    _courtyard_wall(
        root,
        [(-12998.0, 14062.0), (-12933.5, 14090.2), (-12918.0, 14056.5)],
        p["stn_stone"],
        p["cream_trim"],
        p["iron_fence"],
        gate_spans_m=[(22.0, 29.5)],
        gate_pier_mat=p["gate_granite"],
    )

    # 4. Remaining Cross-Seam & Interior R&D Campus Blocks (strictly clear of `SHICHUANG_RESERVE` & road+sidewalk keepout!)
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

    # Campus ground-floor entrance portals along Chuangye Rd & 4th St (`chuangye` & `Route_03` views!)
    _campus_lobby_portal(root, p, -12980.5, 14319.5, -155.5, width=6.2)
    _campus_lobby_portal(root, p, -12938.5, 14190.2, -155.5, width=5.6)
    _campus_lobby_portal(root, p, -12868.5, 14159.5, 23.1, width=6.0)

    # 5. Corner Commercial/Office Block `w283048442` (`0 / 2` blocked storefronts preserved!)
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
    yaw = 0.5 * math.pi - math.radians(face_bearing_deg)
    sc = root.child((wx, wy, 0.15), yaw)
    sc.cylinder((0.0, -1.35, 0.0), (0.0, -1.35, 5.2), 0.09, galv, 10)
    sc.cylinder((0.0, 1.35, 0.0), (0.0, 1.35, 5.2), 0.09, galv, 10)
    sc.box((-0.04, 0.0, 4.25), (0.08, 3.5, 1.85), galv)
    sc.box((-0.09, 0.0, 4.25), (0.03, 3.4, 1.75), blue)
    sc.text_3d(line1, (-0.12, 0.0, 4.65), 0.25, white, local_yaw=-math.pi * 0.5, max_width=3.1, bold=True, depth=0.02)
    sc.text_3d(line2, (-0.12, 0.0, 3.90), 0.22, white, local_yaw=-math.pi * 0.5, max_width=3.1, bold=True, depth=0.02)


def _oneway_and_nopark_signs(root, galv: int, blue: int, red: int, white: int) -> None:
    """Blue vertical `单行路` one-way arrow signs & round no-parking signs (`H06-CY-F` & `H06-CY-R`), strictly on sidewalks!"""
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


def _stone_flower_urns(root, stone_mat: int, sw_safe, road_union) -> None:
    """Carved stone flower-urn bollards sampled directly along the 4 rounded brick curb arcs of 4th St x Chuangye Rd (`0` on asphalt!)."""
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


def _bus_stop_shelter(root, pole_dark: int, galv: int, glass_mat: int, red_mat: int, blue_mat: int, white_mat: int, wx: float, wy: float, road_deg: float) -> None:
    """Modern dark-steel glass bus stop shelter with red/blue backlit ad lightboxes & bench (`H06-GJ-F` right foreground!)."""
    yaw = 0.5 * math.pi - math.radians(road_deg)
    bs = root.child((wx, wy, 0.15), yaw)
    # Flat cantilevered dark metal canopy roof (`Z = 2.76 m`)
    bs.box((0.0, -0.10, 2.76), (7.6, 1.85, 0.12), pole_dark)
    bs.box((0.0, -0.10, 2.84), (7.4, 1.70, 0.04), galv)
    for sx_p in (-3.4, -1.1, 1.1, 3.4):
        bs.box((sx_p, 0.55, 1.38), (0.11, 0.11, 2.76), pole_dark)
    # Left backlit red advertisement lightbox (`H06-GJ-F` right!) + central glass windscreen + right route map panel
    bs.box((-2.25, 0.55, 1.42), (2.15, 0.16, 1.85), pole_dark)
    bs.box((-2.25, 0.45, 1.42), (1.95, 0.03, 1.65), red_mat)
    bs.box((-2.25, 0.65, 1.42), (1.95, 0.03, 1.65), red_mat)
    bs.box((0.0, 0.55, 1.42), (2.05, 0.06, 1.85), glass_mat)
    bs.box((2.25, 0.55, 1.42), (2.15, 0.14, 1.85), pole_dark)
    bs.box((2.25, 0.46, 1.52), (1.92, 0.03, 1.35), white_mat)
    bs.box((2.25, 0.45, 2.12), (1.92, 0.04, 0.24), blue_mat)
    # Passenger waiting bench & twin dark-grey trash bins beside shelter (`H06-GJ-F` right!)
    bs.box((0.0, 0.18, 0.46), (3.4, 0.42, 0.06), galv)
    for bx_l in (-1.3, 0.0, 1.3):
        bs.box((bx_l, 0.18, 0.23), (0.08, 0.34, 0.44), pole_dark)
    bs.box((-4.35, 0.35, 0.48), (0.78, 0.42, 0.96), pole_dark)
    bs.box((-4.35, 0.35, 0.98), (0.84, 0.48, 0.06), galv)


def _festive_lantern_avenue_lamp(root, pole_mat: int, red_mat: int, gold_mat: int, emit_mat: int, wx: float, wy: float, road_deg: float) -> None:
    """Double-arm Shangdi East Rd streetlight with triple red Chinese lanterns (`H06-GJ-F/R` & `H06-QH-F/R`!)."""
    yaw = 0.5 * math.pi - math.radians(road_deg)
    sc = root.child((wx, wy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.13, pole_mat, 10, r2=0.075)
    for sgn in (-1.0, 1.0):
        sc.cylinder((0.0, 0.0, 9.5), (0.0, sgn * 2.1, 10.45), 0.045, pole_mat, 8, r2=0.030)
        sc.box((0.0, sgn * 2.2, 10.47), (0.26, 0.52, 0.09), pole_mat)
        sc.box((0.0, sgn * 2.2, 10.41), (0.18, 0.40, 0.02), emit_mat)
    for zl in (5.25, 5.85, 6.45):
        for sgn_l in (-0.36, 0.36):
            sc.cylinder((0.0, sgn_l, zl - 0.20), (0.0, sgn_l, zl + 0.20), 0.24, red_mat, 12)
            sc.cylinder((0.0, sgn_l, zl + 0.20), (0.0, sgn_l, zl + 0.25), 0.12, gold_mat, 10)
            sc.cylinder((0.0, sgn_l, zl - 0.25), (0.0, sgn_l, zl - 0.20), 0.12, gold_mat, 10)


def build_greenery(ir, root) -> None:
    """Natural-bark yellow-banded street trees (`H06-CY`), West Square saplings, Bus Shelters & Lantern Poles (`H06-GJ`/`QH`)."""
    _, _, road_union, med_islands, hub_island = _road_geometries()
    all_islands = unary_union([med_islands, hub_island])
    sw_union = _sidewalk_union(road_union, all_islands)
    sw_safe = sw_union.buffer(-0.25)
    road_keepout = road_union.buffer(1.05)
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
    galv = ir.mat("SDH_G_Galv", "#aeb5bd", kind="metal", rough=0.34, metal=0.68)
    pole_dark = ir.mat("SDH_G_PoleDark", "#2d3238", kind="metal", rough=0.40, metal=0.50)
    shelter_glass = ir.mat("SDH_G_ShelterGlass", "#374c54", kind="glass", rough=0.10)
    sign_blue = ir.mat("SDH_G_SignBlue", "#1c5ba8", kind="paint", rough=0.34)
    sign_red = ir.mat("SDH_G_SignRed", "#c92b22", kind="paint", rough=0.34, emit=0.18)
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
                    if safe_tree_box.contains(pt) and not road_keepout.contains(pt) and not shichuang_keepout.contains(pt):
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

    # 1. Natural-Bark Yellow-Banded Winter Street Trees along 5th St, 4th St & Chuangye Rd (`H06-CY-F/R`!)
    place_trees_along(SD5_LINE, 6.65, 13.5, 66100, scale=1.02)
    place_trees_along(SD4_LINE, 6.60, 12.5, 66200, scale=1.05)
    place_trees_along(CHUANGYE_LINE, 6.95, 14.5, 66300, scale=1.00)
    place_trees_along(SDE_WEST_SB, 8.60, 18.0, 66400, scale=0.96, sides=("right",))

    # 2. Young Sapling Rows on Qinghe Station West Square, parted cleanly left & right of the central ceremonial axis
    #    and vertical monument stele so the Under-Bridge Central Opening & `清 河 站` overhang stay unobstructed!
    central_axis_keepout = LineString([(-12798.0, 14300.5), (-12655.0, 14379.2)]).buffer(17.5, cap_style=2)
    for idx_sq, k_sq in enumerate(range(10)):
        tf = k_sq / 9.0
        px_sq = -12838.0 + tf * (-12732.0 - (-12838.0))
        py_sq = 14406.0 + tf * (14228.0 - 14406.0)
        pt_sq = Point(px_sq, py_sq)
        if not road_keepout.contains(pt_sq) and not central_axis_keepout.contains(pt_sq):
            tsc_q = root.child((px_sq, py_sq, 0.15))
            tsc_q.box((0.0, 0.0, 0.02), (1.25, 1.25, 0.04), soil)
            winter_street_tree(tsc_q, Random(66600 + idx_sq), bark, twig, scale=0.66, fine_branches=True, trunk_sides=10)

    # Courtyard pines at 4th St x Chuangye Rd SW & SE green yards (`H06-CY-R` left!)
    for idx_p, (px, py) in enumerate((
        (-12942.0, 14084.5), (-12950.0, 14080.5), (-12902.0, 14090.0),
        (-12926.0, 14502.0), (-12916.0, 14483.0), (-12722.0, 14145.0),
    )):
        if not road_keepout.contains(Point(px, py)) and not shichuang_keepout.contains(Point(px, py)):
            evergreen_cypress(root.child((px, py, 0.16)), Random(66700 + idx_p), bark, pine_mats, height=6.4, radius=1.45)

    # 3. Festive Red-Lantern Streetlamps, Overhead Signal Mast & Curbside Bus Stop Shelters (`站亭`, `H06-GJ-F/R` & `H06-QH-F/R`!)
    for lx, ly in ((-12858.0, 14415.0), (-12824.0, 14356.0), (-12790.0, 14298.5), (-12752.0, 14232.0)):
        _festive_lantern_avenue_lamp(root, galv, sign_red, yellow_band, lamp_emit, lx, ly, 149.2)

    # Signal mast positioned at the north curb of the West Square crosswalk so it frames (not splits!) `Audit_H06_QH`!
    sig_qh = root.child((-12779.0, 14289.5, 0.15), math.radians(90.0 - 329.2))
    sig_qh.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.4), 0.14, galv, 10)
    sig_qh.beam((0.0, 0.0, 6.1), (0.0, -7.8, 6.1), 0.15, 0.15, galv)
    sig_qh.box((-0.12, -4.5, 6.1), (0.18, 0.42, 0.96), pole_dark)

    # Three Modern Curbside Bus Stop Shelters (`公交站亭`) along Shangdi East Rd East Sidewalk:
    # - `(-12767.5, 14266.2)` stands directly in the right foreground of `Audit_H06_QH` (`H06-GJ-F` right!) AND mid-left of `Offset`!
    # - `(-12832.0, 14372.0)` (north West Square bus bay) & `(-12744.5, 14219.0)` (south West Square bus bay, `H06-GJ-R`!)
    for wx_bs, wy_bs in ((-12832.0, 14372.0), (-12767.5, 14266.2), (-12744.5, 14219.0)):
        _bus_stop_shelter(root, pole_dark, galv, shelter_glass, sign_red, sign_blue, sign_white, wx_bs, wy_bs, 329.2)

    # 4. Chuangye Rd & 4th St One-Way Signs (`单行牌`), No-Parking Signs, Validated Sidewalk Stone Flower Urns & Guide Signs (`H06-CY`!)
    _oneway_and_nopark_signs(root, galv, sign_blue, sign_red, sign_white)
    _stone_flower_urns(root, stone_urn, sw_safe, road_union)
    _hub_guide_sign(root, galv, sign_blue, sign_white, -12926.0, 14428.5, 246.09, "← 上地东路 →", "清河站西广场 落客区 ↑")
    _hub_guide_sign(root, galv, sign_blue, sign_white, -12772.0, 14215.5, 329.20, "上地东路 ↑   上地四街 →", "← 清河站西广场")
    _hub_guide_sign(root, galv, sign_blue, sign_white, -12892.0, 14128.5, 66.94, "上地四街 ↑   信息路", "← 创业路 (南行)")


def build_traffic(ir, root) -> None:
    """Curbside-parked & arterial traffic (`0` curb clips, `0` hits on `path-1`, `path-2`, `path-3`, or `X=-13000` seams!)."""
    tm = traffic_palette(ir, prefix="SDH_T_")

    yaw_sd5_eb = math.radians(90.0 - 66.09)
    yaw_sd4_wb = math.radians(90.0 - 246.94)
    yaw_cy_sb = math.radians(90.0 - 155.53)
    yaw_sde_sb = math.radians(90.0 - 149.20)
    yaw_sde_nb = math.radians(90.0 - 329.20)

    # 1. North Transit Hub Drop-Off Loop (`Y >= 14464`, completely off `path-1`!)
    bus(root.child((-12846.0, 14464.2, 0.0), math.radians(-18.0)), tm, tm["blue"], tm["bone"], tm["blue"], length=11.2)
    car(root.child((-12806.5, 14484.0, 0.0), math.radians(118.0)), tm, tm["blue"], tall=False, taxi_gold=tm["sun"])

    # 2. Shangdi East Rd Divided Stream (`H06-GJ-R` white sedan + Beijing taxi + blue bus, all centered cleanly inside lanes!)
    #    Replaces BJ09's `(-12776.2, 14258.8)` curb-clipping car with lane-centered vehicles (`>= 2.2 m` clear of east curb!)
    car(root.child((-12769.2, 14237.5, 0.0), yaw_sde_nb), tm, tm["pearl"], tall=False)
    car(root.child((-12796.2, 14284.5, 0.0), yaw_sde_nb), tm, tm["blue"], tall=False, taxi_gold=tm["sun"])
    bus(root.child((-12808.5, 14276.0, 0.0), yaw_sde_sb), tm, tm["blue"], tm["bone"], tm["blue"], length=11.0)
    car(root.child((-12762.5, 14215.0, 0.0), yaw_sde_sb), tm, tm["charcoal_car"], tall=False)
    car(root.child((-12838.0, 14334.0, 0.0), yaw_sde_sb), tm, tm["slate"], tall=True)
    car(root.child((-12872.0, 14413.5, 0.0), yaw_sde_nb), tm, tm["pearl"], tall=False)

    # 3. Curbside Parked White Sedans & SUVs along 4th St & Chuangye Rd (`H06-CY-F` & `H06-CY-R`!)
    #    Offset `>= 3.95 m` from centerline (`closest edge >= 3.0 m >> 1.05 m` ray band -> `0` hits on `path-1..3`!)
    for d_s4, side_s4, col_k, is_tall in (
        (114.0, "right", "pearl", False),
        (102.0, "right", "bone", True),
        (178.0, "left", "pearl", True),
    ):
        ln_p = SD4_LINE.parallel_offset(3.98, side_s4)
        pt_p = ln_p.interpolate(min(ln_p.length - 4.0, d_s4))
        if pt_p.x >= -12980.0:
            car(root.child((pt_p.x, pt_p.y, 0.0), yaw_sd4_wb), tm, tm[col_k], tall=is_tall)

    ln_cy_p = CHUANGYE_LINE.parallel_offset(4.15, "left")
    pt_cy_p = ln_cy_p.interpolate(135.0)
    if pt_cy_p.x >= -12980.0:
        car(root.child((pt_cy_p.x, pt_cy_p.y, 0.0), yaw_cy_sb), tm, tm["silver_warm"], tall=False)

    ln_s5_p = SD5_LINE.parallel_offset(3.90, "right")
    pt_s5_p = ln_s5_p.interpolate(92.0)
    car(root.child((pt_s5_p.x, pt_s5_p.y, 0.0), yaw_sd5_eb), tm, tm["charcoal_car"], tall=False)

    # 4. Shared Bike Cluster at 4th St x Chuangye Rd SW Rounded Sidewalk Corner (`H06-CY-R` left!) & Pedestrians
    for bx, by, byaw, bcol in (
        (-12929.8, 14096.6, 0.4, "sun"),
        (-12930.6, 14096.2, 0.45, "sun"),
        (-12931.4, 14095.8, 0.35, "blue"),
    ):
        cycle(root.child((bx, by, 0.15), byaw), tm, tm[bcol], electric=False, rider=None)

    pedestrian(root.child((-12771.5, 14288.0, 0.15), yaw_sde_sb), tm, tm["ink"], tm["ink"], index=0, winter=True)
    pedestrian(root.child((-12764.0, 14286.5, 0.15), yaw_sde_nb), tm, tm["clay"], tm["denim"], index=2, winter=True)
    pedestrian(root.child((-12848.0, 14472.5, 0.15), yaw_sde_sb), tm, tm["olive"], tm["denim"], index=1, winter=True)
    pedestrian(root.child((-12886.0, 14131.5, 0.15), yaw_sd4_wb), tm, tm["ink"], tm["ink"], index=3, winter=True)


def build_context(ir, root) -> None:
    """Preview-only 80 m outer margin (`[-13080, 13920, -11920, 15080]`), strictly outside `[-13, 14]` core!"""
    asphalt = ir.mat("SDH_C_Asphalt", "#3b3e44", kind="asphalt", rough=0.84)
    apron = ir.mat("SDH_C_Apron", "#86837c", rough=0.84)
    bldg_white = ir.mat("SDH_C_White", "#e4e5e0", rough=0.64)
    bldg_glass = ir.mat("SDH_C_Glass", "#30424c", kind="facade_glass", rough=0.10, metal=0.15)
    bldg_beige = ir.mat("SDH_C_Beige", "#b2a899", rough=0.70)
    bldg_terra = ir.mat("SDH_C_Terra", "#a66452", rough=0.72)

    west_band = sbox(-13079.0, 14000.0, -13000.01, 14680.0)
    south_band = sbox(-13079.0, 13921.0, -12550.0, 13999.99)
    outer = west_band.union(south_band)

    def emit_ctx(geom, z0: float, z1: float, mat: int) -> None:
        c = geom.intersection(outer).intersection(CTX_BOX)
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

    # Preview western continuation of white 5F `w915670816` with matching window bands (`Audit_H06_CY` single-tile preview!)
    w915_ctx = Polygon([
        (-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02),
        (-13017.17, 14096.14), (-13000.02, 14103.6), (-13000.02, 14163.5), (-13011.91, 14168.65),
    ])
    emit_ctx(w915_ctx, 0.14, 1.05, bldg_white)
    emit_ctx(w915_ctx.buffer(-0.18), 1.05, 2.95, bldg_glass)
    emit_ctx(w915_ctx, 2.95, 3.60, bldg_white)
    fh_c = (19.5 - 3.6) / 4.0
    for fi_c in range(4):
        zc = 3.60 + fi_c * fh_c
        emit_ctx(w915_ctx, zc, zc + 1.10, bldg_white)
        emit_ctx(w915_ctx.buffer(-0.18), zc + 1.10, zc + fh_c - 0.20, bldg_glass)
        emit_ctx(w915_ctx, zc + fh_c - 0.20, zc + fh_c, bldg_white)
    emit_ctx(Polygon([(-12967.8, 13925.0), (-12887.2, 13925.0), (-12909.4, 13941.4), (-12950.8, 13926.4)]), 0.14, 18.0, bldg_beige)
    emit_ctx(Polygon([(-13065.0, 14335.0), (-13000.1, 14305.0), (-13000.1, 14373.0), (-13055.0, 14388.0)]), 0.14, 24.0, bldg_terra)
