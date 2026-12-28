"""BJ08 New Cell H06 `shangdi-hub` (`[-13, 14]`, ENU bounds `[-13000, 14000, -12000, 15000]`, origin `(0,0,0)`).

Implements the five required BJ08 entrypoints:
  - `build_road(ir, root)`
  - `build_blocks(ir, root)`
  - `build_greenery(ir, root)`
  - `build_traffic(ir, root)`
  - `build_context(ir, root)`

Key Spatial & Topology Responsibilities (`docs/parallel/BJ08.md` & `configs/beijing_bj08.json`):
  1. Exact `X = -13000.0` West Seam with H02 `shangdi-five` (extended before clipping, `Z = 0.00 m`):
     - `sd4` (`上地四街 w26388408`): `(-13000.0, 14073.862)`, `246.94 deg` westbound one-way, width `10.40 m`,
       connecting from Shangdi East Rd (`w1171296741` at `(-12753.292, 14186.043)`) across Chuangye Rd
       (`(-12919.985, 14107.929)`).
     - `chuangye` (`创业路 w25873850`): `(-13000.0, 14283.769)`, `155.53 deg` southbound one-way per OSM
       node order (pending field sign check), width `11.00 m`, connecting through 4th St `(-12919.985, 14107.929)`
       to south cell edge `Y = 14000.0`.
     - `sd5` (`上地五街 w27209719`): `(-13000.0, 14403.108)`, `66.09 deg` eastbound one-way, width `10.40 m`,
       connecting into Shangdi East Rd (`w139542967` / `w667642421` at `(-12901.200, 14447.053)`).
  2. Divided Shangdi East Rd (`上地东路`):
     - West Southbound Carriageway (`w139542967` -> `w1171296741`, `oneway=yes` SSE ~149.2 deg).
     - Planted Central Median Island with signalized turn openings at 5th St, mid-turn `w1171296742`, and 4th St.
     - East Northbound Carriageway (`w1171296744` -> `w1172167563`, `oneway=yes` NNW ~329.2 deg) + verified
       West Square Drop-Off Lay-By Loop (`落客前场`, `w1002010672` + `w1186231713` + `w1171296756..58`).
  3. Landmarks & Shichuang Footprint Reservation:
     - Qinghe West Transit Hub (`清河交通枢纽 w817111080`) with cantilevered drop-off canopy & concourse glazing.
     - Qinghe High-Speed Railway Station (`清河站 w684153440`) visible outer curved roof & colonnade envelope
       (no fabricated station interior or assumed internal ramps).
     - Reserves exact footprint of Shichuang Tower (`w283044146 + w915791974` in SW corner `(-13000..-12904,
       14001..14077)`): clean `Z = 0.14 m` plaza plinth only, ZERO duplicate building/trees/obstacles!
"""

from __future__ import annotations

import math
from random import Random
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.storefront import display as shop_display
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian

TILE_BOX = sbox(-13000.0, 14000.0, -12000.0, 15000.0)
CORE_SAFE = sbox(-12999.85, 14000.15, -12000.15, 14999.85)
CTX_BOX = sbox(-13079.0, 13921.0, -11921.0, 15079.0)

# Exact Shichuang Tower + 2F White Podium reservation polygon (loaded once by coordinator from H01!)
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

# Verified OSM West Hub Drop-Off Auxiliary & Curbside Lay-By Loop (`落客区`: `w1002010672` + `w667642421` + `w1186231713` + `w1171296756..58`)
HUB_DROPOFF_AUX = LineString([
    (-12728.2, 14191.9),
    (-12772.0, 14266.0),
    (-12824.0, 14355.0),
    (-12872.5, 14445.0),
    (-12882.0, 14464.0),
    (-12942.0, 14580.0),
])

HUB_DROPOFF_LOOP = LineString([
    (-12901.2, 14447.05),
    (-12883.7, 14453.5),
    (-12858.2, 14460.1),
    (-12793.3, 14474.1),
    (-12800.8, 14487.5),
    (-12816.0, 14517.9),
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


def _road_geometries():
    sd4_p = SD4_LINE.buffer(5.20, cap_style=2, join_style=2)
    cy_p = CHUANGYE_LINE.buffer(5.50, cap_style=2, join_style=2)
    sd5_p = SD5_LINE.buffer(5.20, cap_style=2, join_style=2)

    sde_w = SDE_WEST_SB.buffer(5.80, cap_style=2, join_style=2)
    sde_e = SDE_EAST_NB.buffer(5.80, cap_style=2, join_style=2)
    aux_e = HUB_DROPOFF_AUX.buffer(4.20, cap_style=2, join_style=2)
    loop_e = HUB_DROPOFF_LOOP.buffer(4.60, cap_style=2, join_style=2)

    # Signalized intersection throats & median crossovers (`5th x Shangdi East`, `4th x Shangdi East`, `4th x Chuangye`, `mid U-turn`)
    junc_5th_sde = Point_box(-12901.2, 14447.05, 16.5, 14.0, 25.0)
    junc_4th_sde = Point_box(-12746.5, 14185.2, 17.5, 14.5, 28.0)
    junc_4th_cy = Point_box(-12919.985, 14107.929, 13.0, 13.0, 24.5)
    junc_mid_turn = LineString([(-12854.0, 14364.0), (-12836.8, 14346.5)]).buffer(4.5, cap_style=2)

    # Campus access driveway throats (all strictly clear of Shichuang Reserve!)
    campus_throats = unary_union([
        LineString([(-12958.0, 14192.0), (-12944.0, 14198.0)]).buffer(3.8, cap_style=2),
        LineString([(-12856.0, 14140.0), (-12848.0, 14156.0)]).buffer(3.8, cap_style=2),
        LineString([(-12798.0, 14258.0), (-12814.0, 14250.0)]).buffer(4.0, cap_style=2),
    ])

    main_arterial = unary_union([sde_w, sde_e, junc_5th_sde, junc_4th_sde, junc_mid_turn])
    branch_streets = unary_union([sd4_p, cy_p, sd5_p, junc_4th_cy, aux_e, loop_e, campus_throats])
    road_union = unary_union([main_arterial, branch_streets])

    # Central Median Ribbon between `SDE_WEST_SB` and `SDE_EAST_NB`, broken cleanly at intersections!
    med_ribbon = Polygon(list(SDE_WEST_SB.coords) + list(reversed(SDE_EAST_NB.coords))).buffer(0)
    med_islands = med_ribbon.difference(road_union.buffer(0.35)).intersection(sbox(-12998.0, 14002.0, -12600.0, 14675.0))
    # Drop-off separator island between `SDE_EAST_NB` and `HUB_DROPOFF_AUX` / `HUB_DROPOFF_LOOP`
    hub_island = Polygon(list(SDE_EAST_NB.coords[3:13]) + list(reversed(HUB_DROPOFF_AUX.coords))).buffer(0)
    hub_islands = hub_island.difference(road_union.buffer(0.35)).intersection(sbox(-12960.0, 14200.0, -12720.0, 14580.0))

    return main_arterial, branch_streets, road_union, med_islands, hub_islands


def Point_box(cx: float, cy: float, hx: float, hy: float, deg_ccw: float) -> Polygon:
    rad = math.radians(deg_ccw)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for sx, sy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
        pts.append((cx + sx * ca - sy * sa, cy + sx * sa + sy * ca))
    return Polygon(pts)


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
    apron_plaza = mat("PlazaPaver", "#96928a", rough=0.78)
    apron_lot = mat("ApronLot", "#87847d", rough=0.83)
    brick_red = mat("PermeableRedBrick", "#98695e", rough=0.80)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)
    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
    paint_yellow = mat("YellowLine", "#daa42e", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade across active corridor (`[-13000..-12380, 14000..14820]`, strictly below Z = -0.02 m)
    active_ground = sbox(-13000.0, 14000.0, -12380.0, 14820.0)
    _emit(root, active_ground, -0.32, -0.030, subgrade)

    # 2. Zero-Overlap Z = 0.00 m Asphalt Network
    main_arterial, branch_streets, road_union, med_islands, hub_islands = _road_geometries()
    _emit(root, main_arterial, -0.06, 0.0, asphalt_main)
    _emit(root, branch_streets.difference(main_arterial), -0.06, 0.0, asphalt_res)

    # 3. Continuous Granite Curbs, Permeable-Brick Sidewalks & Median Islands (flush at X = -13000.0 with H02!)
    all_islands = unary_union([med_islands, hub_islands])
    _emit(root, all_islands, -0.02, 0.180, curb_granite)
    _emit(root, all_islands.buffer(-0.28), 0.16, 0.200, hedge_soil)

    curb_list, sw_list = [], []
    # Exact seam-matching curbs & sidewalks on `sd4`, `chuangye`, `sd5` + Shangdi East Rd & Hub loop
    for ln_c, hw_c in (
        (SD4_LINE, 5.20),
        (CHUANGYE_LINE, 5.50),
        (SD5_LINE, 5.20),
        (SDE_WEST_SB, 5.80),
        (SDE_EAST_NB, 5.80),
        (HUB_DROPOFF_AUX, 4.20),
        (HUB_DROPOFF_LOOP, 4.60),
    ):
        cr = ln_c.buffer(hw_c + 0.28, cap_style=2, join_style=2).difference(road_union.buffer(0.02)).difference(all_islands.buffer(0.05))
        sr = ln_c.buffer(hw_c + 3.80, cap_style=2, join_style=2).difference(ln_c.buffer(hw_c + 0.28, cap_style=2, join_style=2)).difference(road_union.buffer(0.02)).difference(all_islands.buffer(0.05))
        _emit(root, cr, -0.02, 0.155, curb_granite)
        _emit(root, sr, -0.02, 0.148, brick_red)
        curb_list.append(cr)
        sw_list.append(sr)

    # Tactile paving along Shangdi 5th St, 4th St & Shangdi East Rd sidewalks
    for ln_t, off_t in ((SD5_LINE, 7.1), (SD4_LINE, 7.1), (SDE_WEST_SB, 7.6)):
        for side_t in ("left", "right"):
            tl = ln_t.parallel_offset(off_t, side_t).buffer(0.17, cap_style=2).difference(road_union.buffer(0.35)).difference(all_islands.buffer(0.35))
            _emit(root, tl, 0.147, 0.153, tactile_yel)

    # Qinghe West Transit Hub Pedestrian Forecourt Plaza (`Z = 0.145 m`, subtracting all roads/curbs/sidewalks!)
    hub_forecourt = sbox(-12910.0, 14405.0, -12520.0, 14710.0)
    carve_out = unary_union([
        road_union.buffer(0.06),
        all_islands.buffer(0.02),
        unary_union(curb_list).buffer(0.01),
        unary_union(sw_list).buffer(0.01),
    ])
    _emit(root, hub_forecourt.difference(carve_out), -0.02, 0.145, apron_plaza)
    # Remaining campus parcel ground (including clean Z = 0.140 m plinth under reserved Shichuang Tower!)
    _emit(root, active_ground.difference(hub_forecourt).difference(carve_out), -0.02, 0.140, apron_lot)

    # 4. Crisp Lane Markings, Crosswalks, Yellow Drop-Off Curb Lines & Directional Arrows!
    junc_mask = unary_union([
        Point_box(-12901.2, 14447.05, 18.0, 15.0, 25.0),
        Point_box(-12746.5, 14185.2, 19.0, 16.0, 28.0),
        Point_box(-12919.985, 14107.929, 14.5, 14.5, 24.5),
    ])

    # Seam-continuous edge & center markings on `sd5`, `sd4`, and `chuangye`!
    for ln_m, off_m in ((SD5_LINE, 2.70), (SD4_LINE, 2.70), (CHUANGYE_LINE, 3.00)):
        for sd_m in ("left", "right"):
            _paint(root, ln_m.parallel_offset(off_m, sd_m).buffer(0.065, cap_style=2).difference(junc_mask), 0.0035, paint_white)

    # Dashed center lane dividers on Chuangye Rd, Shangdi 4th St & Shangdi East Rd
    for ln_d in (CHUANGYE_LINE, SD4_LINE, SDE_WEST_SB, SDE_EAST_NB):
        rib_d = ln_d.buffer(0.065, cap_style=2).difference(junc_mask)
        b_min_y, b_max_y = int(ln_d.bounds[1]) - 2, int(ln_d.bounds[3]) + 2
        for yd in range(max(14002, b_min_y), min(14996, b_max_y), 10):
            _paint(root, rib_d.intersection(sbox(-13000.0, float(yd), -12000.0, float(yd + 4))), 0.0035, paint_white)

    # Shangdi East Rd bike/motor edge lines & yellow drop-off curb markings in front of Qinghe West Hub!
    for ln_sde in (SDE_WEST_SB, SDE_EAST_NB):
        for sd_s in ("left", "right"):
            _paint(root, ln_sde.parallel_offset(3.30, sd_s).buffer(0.07, cap_style=2).difference(junc_mask), 0.0035, paint_white)
    _paint(root, HUB_DROPOFF_LOOP.parallel_offset(3.8, "right").buffer(0.08, cap_style=2).difference(junc_mask), 0.0036, paint_yellow)

    # Signalized Zebra Crosswalks at `5th St x Shangdi East` (`Main` foreground!), `4th St x Shangdi East` (`Offset`!), and `4th St x Chuangye` (`Route_03`!)
    def zebra_across(cx: float, cy: float, road_bearing_deg: float, half_w: float, count: int) -> None:
        yaw = 0.5 * math.pi - math.radians(road_bearing_deg)
        sc = root.child((cx, cy, 0.0), yaw)
        for kz in range(-count, count + 1):
            vy = kz * 1.05
            if abs(vy) <= half_w:
                sc.quad((-1.9, vy - 0.24, 0.0037), (1.9, vy - 0.24, 0.0037), (1.9, vy + 0.24, 0.0037), (-1.9, vy + 0.24, 0.0037), paint_white)
        sc.quad((-3.1, -half_w, 0.0037), (-2.72, -half_w, 0.0037), (-2.72, half_w, 0.0037), (-3.1, half_w, 0.0037), paint_white)

    zebra_across(-12912.5, 14441.9, 66.09, 4.6, 4)    # 5th St east end (`Main` foreground!)
    zebra_across(-12909.5, 14461.2, 149.2, 5.2, 5)    # Shangdi East Rd north of 5th St (`Main` left!)
    zebra_across(-12893.5, 14433.8, 149.2, 5.2, 5)    # Shangdi East Rd south of 5th St (`Main` right!)
    zebra_across(-12761.5, 14199.5, 149.2, 5.2, 5)    # Shangdi East Rd north of 4th St (`Offset` foreground!)
    zebra_across(-12765.0, 14180.5, 246.94, 4.6, 4)   # 4th St east mouth (`Offset` right!)
    zebra_across(-12908.0, 14113.3, 246.94, 4.6, 4)   # 4th St east of Chuangye Rd (`Route_03` midground!)
    zebra_across(-12931.5, 14103.0, 246.94, 4.6, 4)   # 4th St west of Chuangye Rd
    zebra_across(-12925.5, 14120.2, 155.53, 4.9, 4)   # Chuangye Rd north of 4th St

    # Directional Lane Arrows verifying `sd5` eastbound, `sd4` westbound, `chuangye` southbound `155.53°`, and Shangdi East Rd!
    _arrow(root, -12966.0, 14418.2, 66.09, paint_white, turn=0)
    _arrow(root, -12932.0, 14433.2, 66.09, paint_white, turn=-1)
    _arrow(root, -12770.5, 14231.5, 149.20, paint_white, turn=-1)   # `Offset` foreground!
    _arrow(root, -12785.0, 14256.0, 149.20, paint_white, turn=0)
    _arrow(root, -12804.0, 14271.0, 329.20, paint_white, turn=0)
    _arrow(root, -12842.0, 14145.0, 246.94, paint_white, turn=0)    # `Route_03` foreground!
    _arrow(root, -12885.0, 14125.0, 246.94, paint_white, turn=0)
    _arrow(root, -12964.0, 14089.5, 246.94, paint_white, turn=0)
    _arrow(root, -12978.0, 14235.0, 155.53, paint_white, turn=0)    # Chuangye Rd southbound `155.53°`!
    _arrow(root, -12944.0, 14161.0, 155.53, paint_white, turn=-1)

    # Tire wear, crack seals & manhole covers along `Main`, `Offset`, and `Route_03`
    sc_m = root.child((-12985.0, 14409.8, 0.0), math.radians(90.0 - 66.09))
    worn_tracks(sc_m, 4.0, 76.0, (-1.3, 1.3), asphalt_wear, seed=60602)
    crack_seals(sc_m, ((12.0, -1.6, 52.0, -1.2), (24.0, 1.4, 66.0, 1.0)), tar_seam, seed=60603)
    iron_cover(sc_m, 46.0, -0.8, cast_iron, drain_pit)

    sc_o = root.child((-12814.76, 14289.66, 0.0), math.radians(90.0 - 149.2))
    worn_tracks(sc_o, 4.0, 110.0, (-1.7, 1.7), asphalt_wear, seed=60604)
    iron_cover(sc_o, 56.0, -1.2, cast_iron, drain_pit)

    sc_r = root.child((-12760.0, 14182.9, 0.0), math.radians(90.0 - 246.94))
    worn_tracks(sc_r, 6.0, 225.0, (-1.3, 1.3), asphalt_wear, seed=60605)
    for _ in range(14):
        tx = rng.uniform(-12975.0, -12760.0)
        ty = 14080.0 + (tx - (-12985.0)) * 0.44
        if -12990.0 <= tx <= -12755.0 and 14075.0 <= ty <= 14445.0:
            p_cand = Point_box(tx, ty, 1.8, 0.8, 24.0)
            if road_union.contains(p_cand):
                _emit(root, p_cand, 0.0, 0.0012, asphalt_patch)


def build_blocks(ir, root) -> None:
    """Qinghe West Transit Hub (`w817111080`), Qinghe HSR Station (`w684153440`), & Shangdi East R&D Blocks.

    Strictly leaves `SHICHUANG_RESERVE` (`w283044146 + w915791974`) free of duplicate buildings!
    """
    p = {
        "hub_silver": ir.mat("SDH_B_HubSilver", "#d6dbe0", kind="metal", rough=0.34, metal=0.45),
        "hub_dark": ir.mat("SDH_B_HubDark", "#353b43", kind="metal", rough=0.42, metal=0.40),
        "hub_glass": ir.mat("SDH_B_HubGlass", "#2f485b", kind="facade_glass", rough=0.08, metal=0.22),
        "hub_blue": ir.mat("SDH_B_HubBlue", "#1c5aa6", kind="paint", rough=0.36),
        "stn_roof": ir.mat("SDH_B_StationRoof", "#e3e6e9", kind="metal", rough=0.32, metal=0.38),
        "stn_soffit": ir.mat("SDH_B_StationWoodSoffit", "#b7885d", rough=0.62),
        "stn_stone": ir.mat("SDH_B_StationStone", "#c9c4ba", rough=0.66),
        "stn_glass": ir.mat("SDH_B_StationGlass", "#344e61", kind="facade_glass", rough=0.08, metal=0.20),
        "campus_terra": ir.mat("SDH_B_CampusTerra", "#a66452", rough=0.72),
        "campus_beige": ir.mat("SDH_B_CampusBeige", "#b4aa9a", rough=0.70),
        "campus_grey": ir.mat("SDH_B_CampusGrey", "#92969b", rough=0.68),
        "tan_band": ir.mat("SDH_B_TanBand", "#9e7758", rough=0.75),
        "cream_trim": ir.mat("SDH_B_CreamTrim", "#d8d1c3", rough=0.66),
        "office_glass": ir.mat("SDH_B_OfficeGlass", "#334650", kind="facade_glass", rough=0.09, metal=0.15),
        "shop_glass": ir.mat("SDH_B_ShopGlass", "#364b53", kind="glass", rough=0.08),
        "sign_white": ir.mat("SDH_B_SignWhite", "#f3f2ec", rough=0.34, emit=0.32),
        "fascia_red": ir.mat("SDH_B_FasciaRed", "#b62c24", kind="paint", rough=0.40, emit=0.22),
        "iron_fence": ir.mat("SDH_B_IronFence", "#23262a", kind="metal", rough=0.42, metal=0.52),
        "interior_wall": ir.mat("SDH_B_InteriorWall", "#363430", rough=0.82),
        "interior_light": ir.mat("SDH_B_InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat("SDH_B_Shelf", "#c4baa6", rough=0.66),
    }

    # 1. Qinghe West Transit Hub (`清河交通枢纽 w817111080`, hero landmark directly ahead of `Main`!)
    hub_pts = [
        (-12905.78, 14580.06), (-12904.40, 14570.93), (-12881.96, 14526.25), (-12861.81, 14535.37),
        (-12849.90, 14510.29), (-12869.26, 14501.39), (-12858.27, 14480.06), (-12855.52, 14474.72),
        (-12838.35, 14472.19), (-12819.68, 14463.86), (-12792.08, 14441.07), (-12772.61, 14415.76),
        (-12726.81, 14436.16), (-12735.57, 14483.14), (-12767.30, 14551.54), (-12862.26, 14595.56),
    ]
    hub_poly = Polygon(hub_pts)
    _emit(root, hub_poly, 0.145, 1.25, p["stn_stone"], CORE_SAFE)
    for fi_h, z0_h in enumerate((1.25, 6.05, 10.65)):
        _emit(root, hub_poly.buffer(-0.25), z0_h, z0_h + 3.95, p["hub_glass"], CORE_SAFE)
        _emit(root, hub_poly, z0_h + 3.95, z0_h + 4.80, p["hub_silver"], CORE_SAFE)
    # Sweeping cantilevered West Hub roof overhang & drop-off canopy (`落客区雨棚`, `Z = 5.45..6.10 m`)
    _emit(root, hub_poly.buffer(2.2), 15.45, 16.35, p["hub_silver"], CORE_SAFE)
    canopy_arc = LineString([
        (-12862.0, 14478.0), (-12838.0, 14473.0), (-12814.0, 14462.0), (-12789.0, 14441.0), (-12772.0, 14420.0),
    ]).buffer(4.8, cap_style=2)
    _emit(root, canopy_arc, 5.45, 5.95, p["hub_silver"], CORE_SAFE)
    _emit(root, canopy_arc.buffer(-0.4), 5.38, 5.45, p["interior_light"], CORE_SAFE)
    for kx_c, ky_c in ((-12858.0, 14475.5), (-12836.0, 14470.5), (-12814.0, 14459.5), (-12791.0, 14440.0), (-12774.5, 14421.0)):
        root.cylinder((kx_c - 1.6, ky_c - 1.2, 0.145), (kx_c, ky_c, 5.45), 0.24, p["hub_dark"], 10)
        root.cylinder((kx_c - 1.6, ky_c - 1.2, 0.145), (kx_c - 2.6, ky_c - 2.0, 5.45), 0.22, p["hub_dark"], 10)

    # Illuminated `清河站交通枢纽 · 落客区` West Facade Sign facing Shangdi 5th St & Shangdi East Rd (`Main` center!)
    hub_sign = root.child((-12842.0, 14471.5, 0.145), math.radians(-148.0))
    hub_sign.box((0.0, 0.0, 15.95), (26.0, 0.45, 1.35), p["hub_blue"])
    hub_sign.text_3d("清河站西广场交通枢纽", (0.0, -0.28, 15.95), 0.72, p["sign_white"], local_yaw=0.0, max_width=23.0, bold=True, depth=0.05)

    # 2. Qinghe High-Speed Railway Station Visible Outer Envelope (`清河站 w684153440`, exterior silhouette only!)
    stn_pts = [
        (-12804.75, 14686.27), (-12778.80, 14634.19), (-12713.38, 14525.89), (-12742.02, 14499.25),
        (-12606.12, 14251.70), (-12589.59, 14262.46), (-12545.66, 14190.53), (-12428.93, 14262.10),
        (-12631.37, 14595.55), (-12696.05, 14672.39), (-12738.16, 14727.26),
    ]
    stn_poly = Polygon(stn_pts)
    _emit(root, stn_poly, 0.145, 3.20, p["stn_stone"], CORE_SAFE)
    _emit(root, stn_poly.buffer(-1.8), 3.20, 24.20, p["stn_glass"], CORE_SAFE)
    for z_band in (9.8, 16.8):
        _emit(root, stn_poly.buffer(-1.2), z_band, z_band + 0.95, p["hub_silver"], CORE_SAFE)
    # Iconic sweeping Qinghe HSR overhanging curved-eave roof (`Z = 24.2..30.6 m`) with warm wood-toned soffit!
    _emit(root, stn_poly.buffer(4.5), 24.20, 25.40, p["stn_soffit"], CORE_SAFE)
    _emit(root, stn_poly.buffer(5.2), 25.40, 27.60, p["stn_roof"], CORE_SAFE)
    _emit(root, stn_poly.buffer(-8.0), 27.60, 30.80, p["stn_roof"], CORE_SAFE)
    # West facade V-shaped monumental colonnade piers along `(-12740, 14496) -> (-12550, 14196)` (`Main` & `Offset`!)
    for kt_p in range(13):
        tf = kt_p / 12.0
        px_s = -12738.0 + tf * (-12552.0 - (-12738.0))
        py_s = 14494.0 + tf * (14198.0 - 14494.0)
        root.cylinder((px_s - 2.2, py_s - 1.2, 0.145), (px_s - 0.5, py_s + 1.8, 24.3), 0.58, p["stn_roof"], 10)
        root.cylinder((px_s - 2.2, py_s - 1.2, 0.145), (px_s - 3.6, py_s - 3.8, 24.3), 0.58, p["stn_roof"], 10)
    stn_sign = root.child((-12674.0, 14375.0, 0.145), math.radians(-121.0))
    stn_sign.text_3d("清 河 站", (0.0, -4.2, 28.4), 2.8, p["fascia_red"], local_yaw=0.0, max_width=22.0, bold=True, depth=0.14)

    # 3. Authentic OSM Shangdi East R&D Campus Blocks (strictly disjoint from `SHICHUANG_RESERVE`!)
    # Notice `w915670820`, NE 5th St block, `w911133302`, `w915670816`, and `w915670817` use exact same heights/colors
    # as H02 `shangdi-five` across `X = -13000.0` so cross-tile building cuts join seamlessly!
    x_seam_clip = sbox(-13000.0, 14000.15, -12000.15, 14999.85)
    osm_blocks = [
        # Cross-seam `w915670820` (8F on south side of 5th St, right of `Main`!)
        (
            [(-13005.21, 14372.73), (-12995.75, 14351.62), (-12966.96, 14289.50), (-12904.85, 14318.05),
             (-12883.13, 14328.03), (-12913.37, 14390.74), (-12922.53, 14410.58)],
            28.8, 8, "campus_terra",
        ),
        # Cross-seam NE 5th St block & north-of-5th-St R&D wing (left of `Main`!)
        ([(-13038.0, 14416.0), (-13029.0, 14397.5), (-12980.0, 14419.5), (-12989.0, 14438.5)], 22.4, 6, "campus_beige"),
        ([(-12972.0, 14424.0), (-12926.0, 14444.5), (-12944.0, 14484.0), (-12990.0, 14463.5)], 22.4, 6, "campus_grey"),
        ([(-13128.9, 14640.1), (-13059.7, 14485.6), (-13032.9, 14482.7), (-12980.5, 14498.4), (-13048.0, 14656.0)], 29.0, 8, "campus_grey"),
        # Cross-seam `w915670816` & `w915670817` along Chuangye Rd
        ([(-13072.38, 14142.43), (-13017.17, 14096.14), (-12957.20, 14122.40), (-12967.70, 14145.80), (-13011.91, 14168.65)], 22.0, 6, "campus_grey"),
        ([(-13037.3, 14201.9), (-13029.8, 14184.2), (-12997.3, 14198.7), (-13005.7, 14216.1)], 21.5, 6, "campus_terra"),
        # Interior `[-13, 14]` OSM Campus Blocks framing `Offset` & `Route_03`:
        ([(-12904.9, 14318.1), (-12885.4, 14277.6), (-12862.7, 14286.8), (-12883.1, 14328.0)], 22.0, 6, "campus_beige"),
        ([(-12951.8, 14249.1), (-12943.5, 14227.8), (-12851.5, 14265.6), (-12860.0, 14286.6)], 24.5, 7, "campus_grey"),
        ([(-12896.7, 14222.2), (-12885.0, 14203.7), (-12818.0, 14232.0), (-12828.0, 14251.0)], 24.5, 7, "campus_terra"),
        ([(-12944.3, 14201.2), (-12934.4, 14178.4), (-12906.3, 14190.6), (-12917.3, 14213.3)], 24.5, 7, "campus_beige"),
        ([(-12926.8, 14161.8), (-12902.0, 14144.8), (-12888.1, 14150.8), (-12900.0, 14176.8)], 24.5, 7, "campus_grey"),
        ([(-12895.6, 14167.5), (-12887.6, 14150.0), (-12847.9, 14168.7), (-12856.1, 14186.2)], 28.0, 8, "campus_terra"),
        ([(-12888.9, 14089.9), (-12880.2, 14068.4), (-12829.3, 14091.0), (-12838.0, 14114.5)], 22.0, 6, "campus_beige"),
        ([(-12856.5, 14038.8), (-12846.4, 14016.1), (-12833.4, 14022.1), (-12843.8, 14044.7)], 9.5, 2, "campus_grey"),
        ([(-12819.2, 14127.9), (-12811.6, 14111.5), (-12762.1, 14131.2), (-12775.1, 14154.7)], 22.0, 6, "campus_grey"),
        ([(-12831.8, 14051.8), (-12821.3, 14028.5), (-12730.1, 14069.4), (-12740.6, 14092.7)], 20.2, 5, "campus_terra"),
    ]
    for pts, z_h, n_fl, col_k in osm_blocks:
        poly = Polygon(pts).difference(SHICHUANG_RESERVE.buffer(1.5))
        if poly.is_empty:
            continue
        _emit(root, poly, 0.14, 3.6, p["tan_band"], x_seam_clip)
        fh_b = (z_h - 3.6) / max(1, n_fl - 1)
        for fi in range(max(1, n_fl - 1)):
            zf = 3.6 + fi * fh_b
            _emit(root, poly, zf, zf + 1.1, p[col_k], x_seam_clip)
            _emit(root, poly.buffer(-0.18), zf + 1.1, zf + fh_b - 0.2, p["office_glass"], x_seam_clip)
            _emit(root, poly, zf + fh_b - 0.2, zf + fh_b, p["cream_trim"], x_seam_clip)
        _emit(root, poly.buffer(0.12), z_h, z_h + 0.65, p["cream_trim"], CORE_SAFE)

    # 4. Corner Commercial/Office Block `w283048442` at NW Corner of 4th St x Shangdi East Rd (`Offset` right & `Route_03`!)
    #    Includes 2 ground-floor `storefront.display` retail bays (`0 / 2` blocked!)
    c_yaw = math.radians(90.0 - 246.94)  # facing SSE onto Shangdi 4th St!
    cb = root.child((-12804.0, 14191.5, 0.14), c_yaw)
    cb.box((0.0, -7.2, 2.15), (32.0, 8.8, 4.30), p["interior_wall"])
    for fi_c in range(5):
        zfc = 4.30 + fi_c * 3.4
        cb.box((0.0, -5.6, zfc + 0.55), (32.2, 12.2, 1.10), p["campus_beige"])
        cb.box((0.0, -5.6, zfc + 2.10), (31.6, 11.7, 2.00), p["office_glass"])
        cb.box((0.0, -5.6, zfc + 3.25), (32.4, 12.4, 0.30), p["cream_trim"])
    # Note: in `cb`, `+Y` is SSE toward 4th St, Wait: `90 - 246.94 = -156.94 deg`, so `+X` is WSW (`246.94°`), `+Y` is SSE (`156.94°`, toward 4th St!)
    # `shop_display` expects `+Y` into the shop and `-Y` facing the street! So rotate shop scope by `c_yaw + math.pi`!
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


def _avenue_lamp(root, pole_mat: int, emit_mat: int, wx: float, wy: float, arm_bearing_deg: float) -> None:
    if not (-12996.0 <= wx <= -12004.0 and 14004.0 <= wy <= 14996.0):
        return
    yaw = 0.5 * math.pi - math.radians(arm_bearing_deg)
    p = root.child((wx, wy, 0.15), yaw)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.4), 0.11, pole_mat, 10, r2=0.065)
    p.cylinder((0.0, 0.0, 8.9), (1.85, 0.0, 9.65), 0.042, pole_mat, 8, r2=0.030)
    p.box((1.95, 0.0, 9.67), (0.46, 0.24, 0.08), pole_mat)
    p.box((1.95, 0.0, 9.61), (0.36, 0.18, 0.02), emit_mat)


def build_greenery(ir, root) -> None:
    """Winter street-tree rows, hub median pines, transit drop-off shelters & directional signs (`H06`)."""
    _, _, road_union, _, _ = _road_geometries()
    road_keepout = road_union.buffer(0.95)
    shichuang_keepout = SHICHUANG_RESERVE.buffer(1.2)
    safe_tree_box = sbox(-12994.5, 14005.5, -12005.5, 14994.5)

    bark = ir.mat("SDH_G_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SDH_G_Twig", "#6d6254", rough=0.84)
    lime = ir.mat("SDH_G_Lime", "#e3e2da", rough=0.82)
    yellow_band = ir.mat("SDH_G_BandYel", "#d5a326", kind="paint", rough=0.58)
    soil = ir.mat("SDH_G_Soil", "#433a30", rough=0.93)
    pine_mats = (
        ir.mat("SDH_G_Pine0", "#223426", kind="leaf", rough=0.82),
        ir.mat("SDH_G_Pine1", "#2e4432", kind="leaf", rough=0.79),
        ir.mat("SDH_G_Pine2", "#3b563d", kind="leaf", rough=0.76),
    )
    galv = ir.mat("SDH_G_Galv", "#b0b6be", kind="metal", rough=0.34, metal=0.68)
    shelter_dark = ir.mat("SDH_G_ShelterDark", "#2b3036", kind="metal", rough=0.40, metal=0.50)
    sign_blue = ir.mat("SDH_G_SignBlue", "#1c5ba8", kind="paint", rough=0.34)
    sign_white = ir.mat("SDH_G_SignWhite", "#f1f1ec", kind="paint", rough=0.34)
    lamp_emit = ir.mat("SDH_G_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    def place_trees_along(line: LineString, lat_off: float, step_m: float, seed0: int, scale: float = 1.0) -> None:
        for side_i, side_name in enumerate(("left", "right")):
            off_ln = line.parallel_offset(lat_off, side_name)
            if off_ln.is_empty:
                continue
            geoms = [off_ln] if off_ln.geom_type == "LineString" else list(off_ln.geoms)
            idx = 0
            for gl in geoms:
                d = 8.0
                while d < gl.length - 6.0:
                    pt = gl.interpolate(d)
                    if safe_tree_box.contains(pt) and not road_keepout.contains(pt) and not shichuang_keepout.contains(pt):
                        tsc = root.child((pt.x, pt.y, 0.15))
                        tsc.box((0.0, 0.0, 0.015), (1.12, 1.12, 0.03), soil)
                        tsc.cylinder((0.0, 0.0, 0.96), (0.0, 0.0, 1.08), 0.18, yellow_band, 12)
                        winter_street_tree(
                            tsc,
                            Random(seed0 + side_i * 500 + idx),
                            bark,
                            twig,
                            scale=scale,
                            fine_branches=(-12990.0 <= pt.x <= -12735.0 and 14090.0 <= pt.y <= 14480.0),
                            trunk_sides=12,
                            lime=lime,
                        )
                    d += step_m
                    idx += 1

    # 1. Sidewalk Winter Street-Tree Belts along 5th St, 4th St, Chuangye Rd & Shangdi East Rd!
    place_trees_along(SD5_LINE, 6.65, 13.5, 66100, scale=1.02)
    place_trees_along(SD4_LINE, 6.65, 14.5, 66200, scale=1.00)
    place_trees_along(CHUANGYE_LINE, 6.95, 16.0, 66300, scale=0.98)
    place_trees_along(SDE_WEST_SB, 7.20, 15.0, 66400, scale=1.04)
    place_trees_along(HUB_DROPOFF_AUX, 5.80, 18.0, 66500, scale=0.98)

    # 2. Evergreen Cedars in Shangdi East Rd Central Median & West Hub Forecourt Plaza (`Main` & `Offset`!)
    for idx_p, (px, py) in enumerate((
        (-12926.0, 14502.0), (-12916.0, 14483.0), (-12875.0, 14410.0), (-12865.0, 14392.0),
        (-12816.0, 14306.0), (-12798.0, 14274.0), (-12776.0, 14236.0), (-12722.0, 14145.0),
        (-12848.0, 14486.0), (-12804.0, 14454.0), (-12764.0, 14424.0),
    )):
        pt_c = LineString([(px, py), (px + 0.01, py)]).interpolate(0)
        if not road_keepout.contains(pt_c):
            evergreen_cypress(root.child((px, py, 0.18)), Random(66700 + idx_p), bark, pine_mats, height=7.8, radius=1.65)

    # 3. Directional Guide Signs (`清河站交通枢纽 / 上地东路 / 上地四街 / 创业路`), Drop-Off Bus Shelters & Streetlamps!
    _hub_guide_sign(root, galv, sign_blue, sign_white, -12926.0, 14428.5, 246.09, "← 上地东路 →", "清河站西广场 落客区 ↑")
    _hub_guide_sign(root, galv, sign_blue, sign_white, -12772.0, 14215.5, 329.20, "上地东路 ↑   上地四街 →", "← 清河站南落客区")
    _hub_guide_sign(root, galv, sign_blue, sign_white, -12894.0, 14127.0, 66.94, "上地四街 ↑   信息路", "← 创业路 (南行)")

    # Two Transit Hub Bus / Kiss-&-Ride Waiting Shelters on the Drop-Off Island (`Main` center-right!)
    for wx_sh, wy_sh, deg_sh in ((-12862.0, 14466.5, -58.0), (-12812.0, 14486.5, -62.0)):
        sh_sc = root.child((wx_sh, wy_sh, 0.16), math.radians(deg_sh))
        sh_sc.box((0.0, 0.0, 2.55), (7.6, 1.85, 0.14), shelter_dark)
        sh_sc.box((0.0, 0.72, 1.35), (7.0, 0.10, 2.25), sign_blue)
        for sx_p in (-3.3, 0.0, 3.3):
            sh_sc.cylinder((sx_p, 0.72, 0.0), (sx_p, 0.72, 2.50), 0.065, galv, 8)
        sh_sc.box((0.0, 0.25, 0.46), (4.8, 0.44, 0.08), galv)

    for kl_s in range(6):
        tl = (kl_s + 0.5) / 6.0
        pt_l = SDE_WEST_SB.interpolate(tl * SDE_WEST_SB.length)
        if -12990.0 <= pt_l.x <= -12660.0 and 14020.0 <= pt_l.y <= 14650.0:
            _avenue_lamp(root, galv, lamp_emit, pt_l.x - 6.5, pt_l.y - 3.2, 59.0)


def build_traffic(ir, root) -> None:
    """Hub drop-off buses/taxis, arterial cars & pedestrians (`>= 18 m` clear of X=-13000 seams & cameras!)."""
    tm = traffic_palette(ir, prefix="SDH_T_")

    yaw_sd5_eb = math.radians(90.0 - 66.09)
    yaw_sd4_wb = math.radians(90.0 - 246.94)
    yaw_cy_sb = math.radians(90.0 - 155.53)
    yaw_sde_sb = math.radians(90.0 - 149.20)
    yaw_sde_nb = math.radians(90.0 - 329.20)

    # 1. Qinghe West Transit Hub Drop-Off Forecourt (`Main` center-right!): transit city bus + drop-off taxis & sedans!
    bus(root.child((-12846.0, 14464.2, 0.0), math.radians(-18.0)), tm, tm["blue"], tm["bone"], tm["blue"], length=11.2)
    car(root.child((-12804.5, 14480.2, 0.0), math.radians(118.0)), tm, tm["blue"], tall=False, taxi_gold=tm["sun"])
    car(root.child((-12818.5, 14510.5, 0.0), math.radians(120.0)), tm, tm["pearl"], tall=True)

    # 2. Shangdi 5th St Eastbound (`Main` eye at `(-12948, 14426)`; place cars `>= 22 m` east of X=-13000 & clear of eye!)
    car(root.child((-12922.0, 14436.2, 0.0), yaw_sd5_eb), tm, tm["charcoal_car"], tall=False)
    car(root.child((-12974.0, 14413.0, 0.0), yaw_sd5_eb), tm, tm["silver_warm"], tall=True)

    # 3. Shangdi East Rd Divided Traffic (`Offset` eye at `(-12777, 14245)` looking SSE!)
    car(root.child((-12760.5, 14215.0, 0.0), yaw_sde_sb), tm, tm["pearl"], tall=False)
    car(root.child((-12838.0, 14334.0, 0.0), yaw_sde_sb), tm, tm["slate"], tall=True)
    car(root.child((-12764.0, 14224.0, 0.0), yaw_sde_nb), tm, tm["blue"], tall=False, taxi_gold=tm["sun"])
    car(root.child((-12872.0, 14413.5, 0.0), yaw_sde_nb), tm, tm["pearl"], tall=False)
    bus(root.child((-12718.0, 14150.0, 0.0), yaw_sde_nb), tm, tm["red"], tm["bone"], tm["red"], length=11.0)

    # 4. Shangdi 4th St Westbound (`Route_03` eye at `(-12822, 14154)` looking WSW!) & Chuangye Rd Southbound (`155.53°`)
    car(root.child((-12862.0, 14135.2, 0.0), yaw_sd4_wb), tm, tm["pearl"], tall=False)
    car(root.child((-12954.0, 14094.8, 0.0), yaw_sd4_wb), tm, tm["charcoal_car"], tall=True)
    car(root.child((-12966.0, 14212.0, 0.0), yaw_cy_sb), tm, tm["silver_warm"], tall=False)
    car(root.child((-12942.0, 14159.0, 0.0), yaw_cy_sb), tm, tm["slate"], tall=True)

    # 5. Cyclists & Transit Hub Pedestrians (all strictly outside `SHICHUANG_RESERVE`!)
    cycle(root.child((-12928.0, 14441.5, 0.0), yaw_sd5_eb), tm, tm["blue"], electric=True, rider=tm["ink"], summer=False)
    cycle(root.child((-12852.0, 14143.5, 0.0), yaw_sd4_wb), tm, tm["charcoal_car"], electric=False, rider=tm["clay"], summer=False)
    pedestrian(root.child((-12848.0, 14472.5, 0.15), yaw_sde_sb), tm, tm["ink"], tm["denim"], index=0, winter=True)
    pedestrian(root.child((-12834.0, 14469.5, 0.15), yaw_sd5_eb), tm, tm["clay"], tm["ink"], index=2, winter=True)
    pedestrian(root.child((-12788.0, 14212.0, 0.15), yaw_sde_sb), tm, tm["olive"], tm["denim"], index=1, winter=True)
    pedestrian(root.child((-12886.0, 14131.5, 0.15), yaw_sd4_wb), tm, tm["ink"], tm["ink"], index=3, winter=True)


def build_context(ir, root) -> None:
    """Preview-only 80 m outer margin (`[-13080, 13920, -11920, 15080]`), strictly outside `[-13, 14]` core!"""
    asphalt = ir.mat("SDH_C_Asphalt", "#3b3e44", kind="asphalt", rough=0.84)
    apron = ir.mat("SDH_C_Apron", "#86837c", rough=0.84)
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
        SDE_WEST_SB.buffer(5.80, cap_style=2),
        SDE_EAST_NB.buffer(5.80, cap_style=2),
    ])
    emit_ctx(ctx_roads, -0.06, 0.0, asphalt)
    emit_ctx(outer.difference(ctx_roads.buffer(0.08)), -0.02, 0.140, apron)

    # Neighboring `[-13, 13]` Chuangye Tower (`w283044073` south of Y=14000) & `[-14, 14]` western slice of `w915670820`
    emit_ctx(Polygon([(-12967.8, 13925.0), (-12887.2, 13925.0), (-12909.4, 13941.4), (-12950.8, 13926.4)]), 0.14, 18.0, bldg_beige)
    emit_ctx(Polygon([(-13065.0, 14335.0), (-13000.1, 14305.0), (-13000.1, 14373.0), (-13055.0, 14388.0)]), 0.14, 24.0, bldg_terra)
