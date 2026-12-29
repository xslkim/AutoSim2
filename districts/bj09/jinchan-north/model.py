"""BJ09 C14 `jinchan-north` cell `[3, -5]` (`[3000, -5000, 4000, -4000]`) in World ENU metres.

BJ09 revisions against `BD_005 C14-JB` & BJ08 joint acceptance:
1. True East-side T-junction (`东侧 T 口`) at Jinchan North Rd (`Y ≈ -4912`): preserves continuous west
   auxiliary bike/service road (`jc-w-aux`) and continuous west main-to-aux isolation curb + white arched
   guardrail (`保留西辅路连续性`), with internal OCT service driveway connecting only outside `jc-w-aux`.
2. Strengthened OCT Grand Theatre north glazed wing & multi-layered west park woodland belt (`强化大剧院北侧与树带`),
   keeping OCT Grand Theatre uniquely owned in `C14` `core`.
3. Varied east-side architecture (`改善右侧重复楼面`): Mediterranean OCT Viggo Plaza + square clock tower &
   exterior grand steps south of Jinchan North Rd; 3F dark-brown/white-pilaster corner podium + 24F mahogany
   residential tower at NE corner; varied 7–15F punched-window brick/ochre/sandstone community buildings northward.
4. Articulated 6–12F northern residential skyline (`改善北段空白`) across `Y ≈ -4612..-4465` without crossing
   or fabricating the unverified Houfeng Bridge (`厚俸桥`, `Y ≈ -4592.6`) bridgehead (`core` road ends at `-4618`).
"""
from __future__ import annotations

import math
from math import pi
from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from oct_theatre import build_oct_theatre_unique

# Active core road clipping box inside `[3000, -5000, 4000, -4000]`, terminating cleanly at `Y = -4618.0`
# (25 m south of the unverified `Y = -4592.6` Houfeng Bridge / G1 Jingha Expressway gap!).
_CORE_ROAD_CLIP = sg.box(3001.0, -5000.0, 3999.0, -4618.0)
_PLAZA_Z = 0.16


def _seam_pt(cx_5000: float, bearing_deg: float, dy_from_5000: float) -> tuple[float, float]:
    rad = math.radians(bearing_deg)
    t = dy_from_5000 / math.cos(rad)
    return (cx_5000 + t * math.sin(rad), -5000.0 + dy_from_5000)


def _lane_poly(pts: list[tuple[float, float]], width: float):
    return sg.LineString(pts).buffer(width * 0.5, cap_style=2, join_style=2)


def _road_geometries():
    """Shared world-coordinate road polygons for `build_road` so aprons/dividers have `0.0 m2` overlap."""
    # 1. Four Jinchan West Rd N-S carriageways starting 6 m south of `Y = -5000` along exact seam bearings
    w_aux = _lane_poly([
        _seam_pt(3183.672, 180.52, -6.0),
        _seam_pt(3183.672, 180.52, 0.0),
        _seam_pt(3183.672, 180.52, +12.0),
        (3184.35, -4924.71),
        (3184.47, -4910.31),
        (3185.52, -4893.55),
        (3183.15, -4804.58),
        (3180.19, -4777.07),
        (3177.93, -4691.92),
        (3176.20, -4616.0),
    ], 7.2)

    w_main = _lane_poly([
        _seam_pt(3196.807, 180.44, -6.0),
        _seam_pt(3196.807, 180.44, 0.0),
        _seam_pt(3196.807, 180.44, +12.0),
        (3197.48, -4911.21),
        (3197.62, -4894.28),
        (3197.87, -4863.44),
        (3197.21, -4793.81),
        (3200.18, -4652.39),
        (3199.20, -4616.0),
    ], 11.6)

    e_main = _lane_poly([
        _seam_pt(3212.959, 0.29, -6.0),
        _seam_pt(3212.959, 0.29, 0.0),
        _seam_pt(3212.959, 0.29, +12.0),
        (3213.31, -4930.42),
        (3213.13, -4912.30),
        (3212.33, -4893.05),
        (3211.46, -4820.36),
        (3214.24, -4645.92),
        (3213.50, -4616.0),
    ], 11.2)

    e_aux = _lane_poly([
        _seam_pt(3226.091, 359.88, -6.0),
        _seam_pt(3226.091, 359.88, 0.0),
        _seam_pt(3226.091, 359.88, +12.0),
        (3225.71, -4930.61),
        (3225.61, -4913.27),
        (3224.50, -4886.05),
        (3224.29, -4779.20),
        (3224.18, -4716.83),
        (3223.78, -4664.00),
        (3225.10, -4616.0),
    ], 6.6)

    # 2. East-Side T-Junction at Jinchan North Rd (`金蝉北路 w33615646`, `Y ≈ -4912`, width `15.8 m`)
    #    Note: `jc_north_table` starts at `X = 3191.8` (`jc-w-main` west edge), keeping the west main-to-aux
    #    divider (`X in [3188.0, 3191.6]`) and `jc-w-aux` 100% continuous (`东侧 T 口，保留西辅路连续性`)!
    jc_north_east = _lane_poly([
        (3197.48, -4911.21),
        (3213.13, -4912.30),
        (3225.61, -4913.27),
        (3324.92, -4914.20),
        (3362.79, -4914.99),
        (3482.00, -4915.30),
    ], 15.8)
    jc_north_table = sg.box(3191.8, -4920.8, 3229.2, -4903.4)
    jc_north_flares = so.unary_union([
        sg.Polygon([(3228.5, -4920.8), (3228.5, -4931.5), (3240.5, -4920.8)]),
        sg.Polygon([(3228.5, -4905.5), (3228.5, -4895.0), (3240.5, -4905.5)]),
    ])
    # Internal OCT park service lane (`w630718938`) connects ONLY to outer west curb of `jc-w-aux` (`X <= 3181.2`)
    oct_north_drive = _lane_poly([
        (3181.20, -4888.50),
        (3164.00, -4888.50),
        (3114.91, -4890.00),
        (3103.46, -4870.00),
        (3116.75, -4795.04),
    ], 6.8)

    # B) Main-to-service slip link `w902157699` (`[3211.46, -4820.36] -> [3224.29, -4779.20]`, width `5.4 m`)
    slip_east = _lane_poly([(3211.46, -4820.36), (3224.29, -4779.20)], 5.4)

    # C) Northern West Park Service Road `w630718937` (`Y ≈ -4692`, width `7.2 m`)
    park_north_srv = _lane_poly([
        (3178.5, -4691.92),
        (3153.47, -4694.10),
        (3131.32, -4697.96),
        (3072.0, -4696.80),
    ], 7.2)

    # D) Northern East Branch Road `w42344298` (`Y ≈ -4664`, width `11.6 m`) + N-S neighborhood connector `w630718979`
    north_east_branch = _lane_poly([
        (3223.0, -4664.00),
        (3327.30, -4665.76),
        (3455.0, -4669.50),
    ], 11.6)
    nbhd_ns = _lane_poly([
        (3327.30, -4665.76),
        (3327.63, -4792.00),
        (3361.87, -4792.95),
        (3362.79, -4914.99),
    ], 9.2)

    main_poly = so.unary_union([w_main, e_main, jc_north_east, jc_north_table]).intersection(_CORE_ROAD_CLIP)
    aux_poly = (
        so.unary_union([w_aux, e_aux, oct_north_drive, jc_north_flares, slip_east, park_north_srv, north_east_branch, nbhd_ns])
        .intersection(_CORE_ROAD_CLIP)
        .difference(main_poly)
    )
    road_union = so.unary_union([main_poly, aux_poly])
    return main_poly, aux_poly, road_union


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _hip_roof(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int, ridge_ratio: float = 0.35) -> None:
    """Create a 4-sloped Mediterranean/residential tiled hip roof over `[x0, x1] x [y0, y1]`."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    if wx >= wy:
        rx0, rx1 = cx - 0.5 * wx * ridge_ratio, cx + 0.5 * wx * ridge_ratio
        pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (rx0, cy, z1), (rx1, cy, z1)]
        faces = ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4))
    else:
        ry0, ry1 = cy - 0.5 * wy * ridge_ratio, cy + 0.5 * wy * ridge_ratio
        pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (cx, ry0, z1), (cx, ry1, z1)]
        faces = ((0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5))
    scope.mesh(pts, faces, mat)


def _white_arched_guardrail(root, fence_white: int, base_dark: int, x0: float, y0: float, x1: float, y1: float, z_base: float) -> None:
    """Continuous Beijing white arched/picket main-to-aux isolation guardrail (`C14-JB-F` left & `C14-JB-R` right)."""
    flen = math.hypot(x1 - x0, y1 - y0)
    nb = max(1, int(flen // 2.4))
    for bi in range(nb + 1):
        u = bi / nb
        px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        root.box((px, py, z_base + 0.03), (0.16, 0.22, 0.06), base_dark)
        root.box((px, py, z_base + 0.48), (0.065, 0.065, 0.88), fence_white)
        if bi < nb:
            u1 = (bi + 1) / nb
            qx, qy = x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1
            root.beam((px, py, z_base + 0.88), (qx, qy, z_base + 0.88), 0.045, 0.045, fence_white)
            root.beam((px, py, z_base + 0.22), (qx, qy, z_base + 0.22), 0.040, 0.040, fence_white)
            for pk in (1, 2, 3, 4):
                vp = pk / 5.0
                root.box((px + (qx - px) * vp, py + (qy - py) * vp, z_base + 0.54), (0.024, 0.024, 0.64), fence_white)


def build_road(ir, root) -> None:
    """World-ENU roadways (`Z = 0`), East T-junction islands, continuous west isolation & plaza slabs (`covered_m2 = 0.0`)."""
    rng = Random(81401)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JCN_R_{name}", color, kind=kind, rough=rough, metal=metal)

    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    asphalt = mat("AsphaltMain", "#4c4f55", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltAux", "#53565c", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)

    curb_granite = mat("CurbGranite", "#98958d", rough=0.74)
    curb_warm = mat("CurbWarmStone", "#a69e8e", rough=0.74)
    plaza_lt = mat("PlazaGraniteLt", "#a5a198", rough=0.75)
    plaza_mid = mat("PlazaGraniteMid", "#918d85", rough=0.78)
    apron = mat("ParcelApron", "#78756f", rough=0.85)
    verge_grass = mat("VergeTurf", "#4b5a3c", rough=0.88)
    median_soil = mat("MedianSoil", "#463e33", rough=0.92)

    white_line = mat("WhiteLine", "#e6e3da", rough=0.60, kind="paint")
    amber_line = mat("AmberLine", "#d99b2e", rough=0.60, kind="paint")
    faded_arrow = mat("FadedArrow", "#d4d1c7", rough=0.64, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")
    fence_green = mat("FenceOliveGreen", "#2c4530", rough=0.42, metal=0.25, kind="paint")
    fence_white = mat("GuardrailWhite", "#eaeced", rough=0.34, metal=0.18, kind="paint")
    bollard_stone = mat("BollardGranite", "#a9a59d", rough=0.72)
    cast_iron = mat("CastIron", "#3a3836", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f21", rough=0.90)

    # 1. Continuous Subgrade (`X in [3002, 3490], Y in [-5000, -4596]`, Z < 0)
    root.box((3246.0, -4798.0, -0.184), (488.0, 404.0, 0.352), subgrade)

    # 2. Ground-Level `Z = 0.000 m` Main & Auxiliary Asphalt Surfaces
    main_poly, aux_poly, road_union = _road_geometries()
    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(aux_poly, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)

    # 3. Continuous West Main-to-Aux Divider (`保留西辅路连续性`, low granite curb + turf strip + white guardrail)
    #    Leaves narrow flush pedestrian crosswalk passages (`Y in [-4924.2, -4920.8]` and `[-4903.0, -4899.6]`)
    #    while blocking ALL motor cross-traffic on the west side (`东侧 T 口`)!
    w_ped_cuts = so.unary_union([
        sg.box(3186.5, -4924.2, 3192.5, -4920.8),
        sg.box(3186.5, -4903.0, 3192.5, -4899.6),
    ])
    w_verge_poly = (
        sg.Polygon([
            (3187.27, -5000.0), (3188.1, -4910.0), (3189.1, -4893.5), (3186.8, -4804.0), (3181.6, -4692.0), (3179.9, -4618.0),
            (3193.3, -4618.0), (3194.2, -4652.0), (3191.3, -4794.0), (3191.9, -4894.0), (3191.6, -4911.0), (3191.01, -5000.0),
        ])
        .intersection(_CORE_ROAD_CLIP)
        .difference(so.unary_union([road_union.buffer(0.07), w_ped_cuts]))
    )
    root.extrude_shapely(w_verge_poly, -0.01, 0.135, curb_granite, top_mat=verge_grass)

    # Continuous white arched guardrail along the west main-to-aux divider (`C14-JB-F` left & `C14-JB-R` right!)
    # Seamless olive-green transition over first 8 m (`-4999.8 -> -4991.8`) from `C13`, then continuous white guardrail
    # across the East T-junction (`-4920.6 -> -4903.2`) and north (`-4899.4 -> -4620.0`)!
    _white_arched_guardrail(root, fence_green, cast_iron, 3190.45, -4999.8, 3190.52, -4991.8, 0.135)
    _white_arched_guardrail(root, fence_white, cast_iron, 3190.52, -4991.6, 3190.95, -4924.5, 0.135)
    _white_arched_guardrail(root, fence_white, cast_iron, 3191.00, -4920.5, 3191.15, -4903.3, 0.135)
    _white_arched_guardrail(root, fence_white, cast_iron, 3191.20, -4899.3, 3190.65, -4794.0, 0.135)
    _white_arched_guardrail(root, fence_white, cast_iron, 3190.65, -4794.0, 3192.60, -4620.0, 0.135)

    # B) Central Shrub Median (`between jc-w-main and jc-e-main`, split cleanly at East T-junction `Y in [-4920.8, -4903.4]`)
    med_poly = sg.Polygon([
        (3202.61, -5000.0), (3203.3, -4911.0), (3203.5, -4894.0), (3203.1, -4794.0), (3206.0, -4652.0), (3205.1, -4618.0),
        (3207.8, -4618.0), (3208.6, -4646.0), (3205.8, -4820.0), (3206.7, -4893.0), (3207.5, -4912.0), (3207.36, -5000.0),
    ]).intersection(_CORE_ROAD_CLIP).difference(road_union.buffer(0.08))
    root.extrude_shapely(med_poly, -0.01, 0.180, curb_granite, top_mat=median_soil)

    # Median bullnose terminals (`Y = -4921.8` & `-4902.4`)
    for ny_nose, dir_s in ((-4921.8, -1.0), (-4902.4, 1.0)):
        nx_c = 3205.2
        root.box((nx_c, ny_nose, 0.10), (3.3, 0.8, 0.20), curb_warm)
        root.cylinder((nx_c, ny_nose, 0.20), (nx_c, ny_nose, 0.92), 0.11, amber_line, 12)
        _white_arched_guardrail(root, fence_white, cast_iron, nx_c, ny_nose + dir_s * 0.6, nx_c, ny_nose + dir_s * 8.2, 0.18)

    # C) East Main-to-Service Divider (`between jc-e-main and jc-e-aux`, opened at `Y ≈ -4912` & slip `w902157699`)
    ediv_poly = sg.Polygon([
        (3218.56, -5000.0), (3218.8, -4912.0), (3218.0, -4893.0), (3217.1, -4820.0), (3219.9, -4646.0), (3219.2, -4618.0),
        (3221.7, -4618.0), (3220.4, -4664.0), (3220.9, -4779.0), (3221.2, -4886.0), (3222.3, -4913.0), (3222.79, -5000.0),
    ]).intersection(_CORE_ROAD_CLIP).difference(road_union.buffer(0.08))
    root.extrude_shapely(ediv_poly, -0.01, 0.165, curb_granite, top_mat=verge_grass)
    # Dark-iron fence along East Main-to-Service Divider matching `C14-JB-F` right-center island & `C14-JB-R` left!
    _white_arched_guardrail(root, fence_green, cast_iron, 3220.6, -4998.5, 3220.5, -4925.0, 0.165)
    _white_arched_guardrail(root, fence_green, cast_iron, 3219.7, -4898.5, 3219.0, -4824.0, 0.165)
    _white_arched_guardrail(root, fence_green, cast_iron, 3220.3, -4774.0, 3220.4, -4622.0, 0.165)

    # D) OCT Grand Theatre Plaza Outer Edge (`广场外缘`, `X in [3002, 3181], Y in [-5000, -4903.5]`) & Sidewalks/Aprons
    oct_plaza_poly = sg.box(3002.0, -5000.0, 3181.0, -4903.5).difference(road_union.buffer(0.08))
    root.extrude_shapely(oct_plaza_poly, -0.01, _PLAZA_Z - 0.004, curb_granite, top_mat=plaza_mid)
    for ky_p in range(-4994, -4912, 8):
        root.box((3146.0, float(ky_p) + 2.0, _PLAZA_Z), (62.0, 3.8, 0.004), plaza_lt)
    for by_p in range(-4997, -4913, 3):
        if -4962 <= by_p <= -4950:
            continue
        root.box((3178.4, float(by_p), _PLAZA_Z + 0.31), (0.46, 0.46, 0.62), bollard_stone)
    for py0_b, py1_b in ((-4994.0, -4970.0), (-4942.0, -4916.0)):
        ym_b, ysp_b = 0.5 * (py0_b + py1_b), py1_b - py0_b
        root.box((3169.5, ym_b, 0.30), (3.8, ysp_b, 0.28), curb_warm)
        root.box((3169.5, ym_b, 0.31), (3.2, ysp_b - 0.6, 0.26), median_soil)

    # West park & woodland apron north of `-4903.5` (`X in [3002, 3181.5], Y in [-4903.5, -4596.0]`)
    west_north_apron = sg.box(3002.0, -4903.5, 3181.5, -4596.0).difference(road_union.buffer(0.08))
    root.extrude_shapely(west_north_apron, -0.007, 0.150, curb_granite, top_mat=verge_grass)
    # West pedestrian sidewalk ribbon between `jc-w-aux` and park woodland (`X in [3171.5, 3180.2]`)
    west_walk_poly = sg.box(3171.8, -4903.5, 3181.2, -4618.0).difference(road_union.buffer(0.08))
    root.extrude_shapely(west_walk_poly, -0.005, 0.155, curb_granite, top_mat=plaza_lt)

    # East sidewalks & residential/commercial parcel aprons (`X in [3228, 3490], Y in [-5000, -4596]`)
    east_walk_poly = so.unary_union([
        sg.box(3227.5, -5000.0, 3235.2, -4618.0),
        sg.box(3228.0, -4926.0, 3480.0, -4921.2),
        sg.box(3228.0, -4905.2, 3480.0, -4900.8),
    ]).difference(road_union.buffer(0.07))
    root.extrude_shapely(east_walk_poly, -0.005, 0.156, curb_granite, top_mat=plaza_lt)

    east_apron_poly = sg.box(3235.2, -5000.0, 3490.0, -4596.0).difference(
        so.unary_union([road_union.buffer(0.08), east_walk_poly])
    )
    root.extrude_shapely(east_apron_poly, -0.007, 0.145, apron, top_mat=apron)

    # Clean northern corridor terminus curb across `Y in [-4618.0, -4596.0]` (25 m south of `厚俸桥` bridge gap)
    north_cap_poly = sg.box(3170.0, -4618.0, 3236.0, -4596.0).difference(road_union.buffer(0.05))
    root.extrude_shapely(north_cap_poly, -0.007, 0.145, curb_granite, top_mat=verge_grass)

    # Tactile yellow sidewalk strips
    for ty0, ty1 in ((-4998.0, -4922.0), (-4896.0, -4702.0), (-4686.0, -4622.0)):
        root.quad((3177.2, ty0, 0.163), (3177.56, ty0, 0.163), (3174.56 if ty0 > -4700 else 3177.56, ty1, 0.163), (3174.2 if ty0 > -4700 else 3177.2, ty1, 0.163), tactile_yel)
    for ty0, ty1 in ((-4998.0, -4925.5), (-4900.0, -4672.0), (-4655.0, -4622.0)):
        root.quad((3231.2, ty0, 0.160), (3231.56, ty0, 0.160), (3231.56, ty1, 0.160), (3231.2, ty1, 0.160), tactile_yel)

    # 4. Road Wear, Crack Seals, Manhole Covers & Complete East T-Junction Markings (`Y in [-5000, -4620]`)
    road_ns = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_ns, -4998.0, -4924.0, (-3193.5, -3197.0, -3200.4, -3210.0, -3213.2, -3216.5), asphalt_wear, seed=81402)
    worn_tracks(road_ns, -4900.0, -4624.0, (-3194.5, -3198.2, -3201.6, -3209.5, -3212.8, -3216.0), asphalt_wear, seed=81403)
    crack_seals(
        root,
        (
            (3212.2, -4978.0, 3212.6, -4934.0),
            (3197.4, -4882.0, 3197.9, -4830.0),
            (3211.8, -4765.0, 3212.4, -4715.0),
            (3213.4, -4695.0, 3213.9, -4648.0),
        ),
        tar_seam,
        seed=81404,
    )
    for _ in range(22):
        py = rng.uniform(-4992.0, -4628.0)
        if -4925.0 <= py <= -4899.0:
            continue
        px = rng.choice((rng.uniform(3192.5, 3201.5), rng.uniform(3208.5, 3217.0)))
        root.box((px, py, 0.0005), (rng.uniform(1.1, 2.0), rng.uniform(3.0, 7.0), 0.001), asphalt_patch)
    for mx, my in ((3214.2, -4945.0), (3196.4, -4852.0), (3212.5, -4742.0), (3210.2, -4682.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Edge lines & dashed/solid 3-lane dividers south & north of Jinchan North Rd (`Y ≈ -4912`)
    for y_s0, y_s1 in ((-4999.8, -4925.0), (-4899.0, -4622.0)):
        for x_ed in (3191.3, 3202.3, 3207.7, 3218.2):
            root.quad((x_ed - 0.07, y_s0, 0.0034), (x_ed + 0.07, y_s0, 0.0034), (x_ed + 0.07, y_s1, 0.0034), (x_ed - 0.07, y_s1, 0.0034), white_line)
        # Solid white lane guides in the final 16 m before the intersection stop lines (`C14-JB-F`!)
        if y_s0 < -4950.0:
            for lx_d in (3194.9, 3198.7, 3211.2, 3214.8):
                root.quad((lx_d - 0.07, -4941.0, 0.0035), (lx_d + 0.07, -4941.0, 0.0035), (lx_d + 0.07, -4925.0, 0.0035), (lx_d - 0.07, -4925.0, 0.0035), white_line)
            y_d_end = -4942.0
            y_d_start = y_s0
        else:
            for lx_d in (3194.9, 3198.7, 3211.2, 3214.8):
                root.quad((lx_d - 0.07, -4899.0, 0.0035), (lx_d + 0.07, -4899.0, 0.0035), (lx_d + 0.07, -4883.0, 0.0035), (lx_d - 0.07, -4883.0, 0.0035), white_line)
            y_d_start = -4882.0
            y_d_end = y_s1
        n_d = int((y_d_end - y_d_start) // 9.5)
        for lx_d in (3194.9, 3198.7, 3211.2, 3214.8):
            for kd in range(n_d):
                yd = y_d_start + 1.5 + kd * 9.5
                root.quad((lx_d - 0.07, yd, 0.0034), (lx_d + 0.07, yd, 0.0034), (lx_d + 0.07, yd + 3.8, 0.0034), (lx_d - 0.07, yd + 3.8, 0.0034), white_line)

    # Continuous dashed center marking inside west bike/service road (`jc-w-aux`) proving unbroken N-S continuity!
    for ky_aux in range(-4996, -4626, 9):
        xw_a = 3184.2 if ky_aux < -4810 else 3178.4
        root.quad((xw_a - 0.05, float(ky_aux), 0.0034), (xw_a + 0.05, float(ky_aux), 0.0034),
                  (xw_a + 0.05, float(ky_aux) + 3.2, 0.0034), (xw_a - 0.05, float(ky_aux) + 3.2, 0.0034), white_line)

    # East T-Junction Directional Lane Arrows (`直行` + `直行+右转` northbound; `东侧左转` + `直行` southbound per `C14-JB-F`!):
    # Northbound `jc-e-main` (`3209.5` straight, `3213.0` straight, `3216.4` straight + right-turn into Jinchan North Rd!)
    for ax_n in (3209.5, 3213.0, 3216.4):
        for ay_n in (-4936.5, -4686.0):
            root.quad((ax_n - 0.13, ay_n, 0.0036), (ax_n + 0.13, ay_n, 0.0036), (ax_n + 0.13, ay_n + 3.8, 0.0036), (ax_n - 0.13, ay_n + 3.8, 0.0036), faded_arrow)
            root.poly3d([(ax_n - 0.44, ay_n + 3.8, 0.0036), (ax_n + 0.44, ay_n + 3.8, 0.0036), (ax_n, ay_n + 5.4, 0.0036)], faded_arrow)
            if ax_n > 3215.5 and ay_n < -4900.0:  # Right-turn spur into Jinchan North Rd (`东侧 T 口`, NO left-turn arrow!)
                root.quad((ax_n + 0.13, ay_n + 2.0, 0.0036), (ax_n + 0.85, ay_n + 2.4, 0.0036), (ax_n + 0.85, ay_n + 2.8, 0.0036), (ax_n + 0.13, ay_n + 2.4, 0.0036), faded_arrow)
                root.poly3d([(ax_n + 0.85, ay_n + 2.1, 0.0036), (ax_n + 0.85, ay_n + 3.1, 0.0036), (ax_n + 1.45, ay_n + 2.6, 0.0036)], faded_arrow)
    # Southbound `jc-w-main` (`3193.2` & `3196.8` straight; `3200.5` Eastbound Left-Turn arrow into Jinchan North Rd, visible in `C14-JB-F`!)
    for ay_s in (-4892.5, -4878.0):
        for ax_s in (3193.2, 3196.8):
            root.quad((ax_s - 0.13, ay_s, 0.0036), (ax_s + 0.13, ay_s, 0.0036), (ax_s + 0.13, ay_s + 3.8, 0.0036), (ax_s - 0.13, ay_s + 3.8, 0.0036), faded_arrow)
            root.poly3d([(ax_s - 0.44, ay_s, 0.0036), (ax_s + 0.44, ay_s, 0.0036), (ax_s, ay_s - 1.6, 0.0036)], faded_arrow)
        # Inner lane (`3200.5`) dedicated Left-Turn east into Jinchan North Rd (`C14-JB-F` center!)
        lx_t = 3200.5
        root.quad((lx_t - 0.13, ay_s + 0.6, 0.0036), (lx_t + 0.13, ay_s + 0.6, 0.0036), (lx_t + 0.13, ay_s + 3.8, 0.0036), (lx_t - 0.13, ay_s + 3.8, 0.0036), faded_arrow)
        root.quad((lx_t + 0.13, ay_s + 0.4, 0.0036), (lx_t + 0.95, ay_s + 0.4, 0.0036), (lx_t + 0.95, ay_s + 0.8, 0.0036), (lx_t + 0.13, ay_s + 0.8, 0.0036), faded_arrow)
        root.poly3d([(lx_t + 0.95, ay_s + 0.05, 0.0036), (lx_t + 0.95, ay_s + 1.15, 0.0036), (lx_t + 1.60, ay_s + 0.6, 0.0036)], faded_arrow)

    # Stop lines & Zebra Crosswalks at Jinchan North Rd (`金蝉北路`, `Y ≈ -4912`) + `Y = -4664` east branch crosswalk
    root.quad((3207.6, -4925.2, 0.0036), (3218.3, -4925.2, 0.0036), (3218.3, -4924.75, 0.0036), (3207.6, -4924.75, 0.0036), white_line)
    root.quad((3191.2, -4899.4, 0.0036), (3202.4, -4899.4, 0.0036), (3202.4, -4898.95, 0.0036), (3191.2, -4898.95, 0.0036), white_line)
    for x_zb in [round(3181.2 + k * 1.45, 2) for k in range(34)]:
        if (3181.2 <= x_zb <= 3187.0) or (3191.4 <= x_zb <= 3202.0) or (3207.8 <= x_zb <= 3218.0) or (3222.8 <= x_zb <= 3228.5):
            root.quad((x_zb, -4924.0, 0.0035), (x_zb + 0.68, -4924.0, 0.0035), (x_zb + 0.68, -4920.8, 0.0035), (x_zb, -4920.8, 0.0035), white_line)
            root.quad((x_zb, -4902.9, 0.0035), (x_zb + 0.68, -4902.9, 0.0035), (x_zb + 0.68, -4899.7, 0.0035), (x_zb, -4899.7, 0.0035), white_line)
    for kz_e in range(9):
        yz_e = -4919.5 + kz_e * 1.45
        root.quad((3230.2, yz_e, 0.0035), (3233.6, yz_e, 0.0035), (3233.6, yz_e + 0.65, 0.0035), (3230.2, yz_e + 0.65, 0.0035), white_line)
    for kz_ne in range(6):
        yz_ne = -4668.5 + kz_ne * 1.45
        root.quad((3228.8, yz_ne, 0.0035), (3231.8, yz_ne, 0.0035), (3231.8, yz_ne + 0.62, 0.0035), (3228.8, yz_ne + 0.62, 0.0035), white_line)
    # Jinchan North Rd (`w33615646`) double-amber center divider (`Y ≈ -4913.8`)
    for dy_am in (-0.12, 0.12):
        root.quad((3234.5, -4913.8 + dy_am - 0.05, 0.0035), (3478.0, -4914.9 + dy_am - 0.05, 0.0035),
                  (3478.0, -4914.9 + dy_am + 0.05, 0.0035), (3234.5, -4913.8 + dy_am + 0.05, 0.0035), amber_line)


def _blocks_palette(ir):
    return {
        "stone_plinth": ir.mat("JCN_B_StonePlinth", "#aba59a", kind="plain", rough=0.72),
        "oct_silver": ir.mat("JCN_B_OctSilverShell", "#b9bfc5", kind="metal", rough=0.32, metal=0.58),
        "oct_silver_dk": ir.mat("JCN_B_OctSilverRib", "#848b93", kind="metal", rough=0.38, metal=0.52),
        "oct_fly_white": ir.mat("JCN_B_OctFlyWhite", "#e4e3de", kind="plain", rough=0.58),
        "oct_glass": ir.mat("JCN_B_OctCurtainGlass", "#263847", kind="facade_glass", rough=0.09, metal=0.28),
        "oct_blue_glass": ir.mat("JCN_B_OctBlueAtrium", "#27546b", kind="facade_glass", rough=0.10, metal=0.30),
        "oct_green": ir.mat("JCN_B_OctLogoGreen", "#2e8b47", kind="paint", rough=0.36, emit=0.20),
        "oct_navy": ir.mat("JCN_B_OctLogoNavy", "#1b3668", kind="paint", rough=0.36),
        "ocean_blue": ir.mat("JCN_B_OceanWaveBlue", "#2d6494", kind="paint", rough=0.42, metal=0.20),
        "ocean_cyan": ir.mat("JCN_B_OceanCyan", "#4b8cb8", kind="paint", rough=0.44),
        "vil_cream": ir.mat("JCN_B_VillageCream", "#e0d5be", kind="plain", rough=0.66),
        "vil_ochre": ir.mat("JCN_B_VillageOchre", "#cfa66e", kind="plain", rough=0.67),
        "vil_coral": ir.mat("JCN_B_VillageCoral", "#c27455", kind="plain", rough=0.68),
        "vil_roof": ir.mat("JCN_B_VillageRoof", "#7c3f2e", kind="plain", rough=0.72),
        "pod_espresso": ir.mat("JCN_B_PodiumEspresso", "#48342d", kind="plain", rough=0.64),
        "res_mahogany": ir.mat("JCN_B_ResMahogany", "#684339", kind="plain", rough=0.65),
        "res_brick": ir.mat("JCN_B_ResBrickRed", "#84483c", kind="plain", rough=0.68),
        "res_brown": ir.mat("JCN_B_ResBrown", "#544740", kind="plain", rough=0.66),
        "res_sand": ir.mat("JCN_B_ResSandstone", "#c5b59d", kind="plain", rough=0.68),
        "res_taupe": ir.mat("JCN_B_ResTaupe", "#9d8e7e", kind="plain", rough=0.68),
        "res_trim": ir.mat("JCN_B_ResTrim", "#eeeae0", kind="plain", rough=0.54),
        "res_crown": ir.mat("JCN_B_ResCrownCeladon", "#b8c7be", kind="plain", rough=0.58),
        "res_glass": ir.mat("JCN_B_ResGlass", "#2b4050", kind="facade_glass", rough=0.10, metal=0.22),
        "slate_roof": ir.mat("JCN_B_SlateRoof", "#494d54", kind="plain", rough=0.74),
        "shop_glass": ir.mat("JCN_B_ShopGlass", "#22313b", kind="glass", rough=0.07),
        "shop_warm": ir.mat("JCN_B_ShopWarm", "#dfae68", kind="plain", rough=0.48, emit=0.28),
        "sign_red": ir.mat("JCN_B_SignRed", "#c22b27", kind="paint", rough=0.42, emit=0.20),
        "sign_white": ir.mat("JCN_B_SignWhite", "#f4f4f0", kind="plain", rough=0.32, emit=0.32),
        "sign_gold": ir.mat("JCN_B_SignGold", "#ebb93e", kind="plain", rough=0.35, emit=0.35),
        "park_fence": ir.mat("JCN_B_ParkIron", "#2b382e", kind="metal", rough=0.44, metal=0.35),
        "flag_silver": ir.mat("JCN_B_FlagSilver", "#c5cbd0", kind="metal", rough=0.26, metal=0.75),
    }


def _punched_windows_4sides(
    scope,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    z_start: float,
    z_top: float,
    floor_h: float,
    bay_m: float,
    win_w: float,
    win_h: float,
    glass_m: int,
    sill_m: int | None = None,
) -> None:
    """Render discrete residential punched windows on ALL 4 sides (eliminates office-stripe look & blank side walls)."""
    wx, wy = x1 - x0, y1 - y0
    nx = max(2, int((wx - 1.6) // bay_m))
    ny = max(2, int((wy - 1.6) // bay_m))
    z = z_start
    row_i = 0
    while z + win_h + 0.35 <= z_top:
        if sill_m is not None and row_i % 2 == 0:
            scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), z - 0.10), (wx + 0.14, wy + 0.14, 0.14), sill_m)
        for ix in range(nx):
            cx = x0 + 0.5 * wx + (ix - 0.5 * (nx - 1)) * (wx - 2.0) / max(1, nx - 1 if nx > 1 else 1)
            if nx == 2:
                cx = x0 + (0.30 if ix == 0 else 0.70) * wx
            _quad_v(scope, cx - 0.5 * win_w, y0 - 0.05, cx + 0.5 * win_w, y0 - 0.05, z, z + win_h, glass_m)
            _quad_v(scope, cx + 0.5 * win_w, y1 + 0.05, cx - 0.5 * win_w, y1 + 0.05, z, z + win_h, glass_m)
        for iy in range(ny):
            cy = y0 + 0.5 * wy + (iy - 0.5 * (ny - 1)) * (wy - 2.0) / max(1, ny - 1 if ny > 1 else 1)
            if ny == 2:
                cy = y0 + (0.30 if iy == 0 else 0.70) * wy
            _quad_v(scope, x0 - 0.05, cy + 0.5 * win_w, x0 - 0.05, cy - 0.5 * win_w, z, z + win_h, glass_m)
            _quad_v(scope, x1 + 0.05, cy - 0.5 * win_w, x1 + 0.05, cy + 0.5 * win_w, z, z + win_h, glass_m)
        z += floor_h
        row_i += 1


def _articulated_res_building(
    root,
    p: dict[str, int],
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    zt: float,
    wall_m: int,
    accent_m: int,
    *,
    pitched_roof: int | None = None,
    crown_m: int | None = None,
) -> None:
    """Varied Beijing residential apartment massing with vertical balcony bays, 4-sided punched windows & distinct crown."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    root.box((cx, cy, 1.9), (wx + 0.3, wy + 0.3, 3.8), p["stone_plinth"])
    root.box((cx, cy, 0.5 * (3.8 + zt)), (wx, wy, zt - 3.8), wall_m)
    # Vertical projecting bay/balcony piers on front/back & sides so no two towers read as flat striped boxes
    for frac in (-0.28, 0.28):
        if wy >= 18.0:
            root.box((x0 - 0.35, cy + frac * wy, 0.5 * (4.0 + zt - 1.2)), (0.70, 3.6, zt - 5.2), accent_m)
            root.box((x1 + 0.35, cy + frac * wy, 0.5 * (4.0 + zt - 1.2)), (0.70, 3.6, zt - 5.2), accent_m)
        if wx >= 18.0:
            root.box((cx + frac * wx, y0 - 0.35, 0.5 * (4.0 + zt - 1.2)), (3.6, 0.70, zt - 5.2), accent_m)
            root.box((cx + frac * wx, y1 + 0.35, 0.5 * (4.0 + zt - 1.2)), (3.6, 0.70, zt - 5.2), accent_m)
    _punched_windows_4sides(root, x0, y0, x1, y1, 4.4, zt - 0.8, 3.0, 4.2, 1.9, 1.75, p["res_glass"], p["res_trim"])
    root.box((cx, cy, zt + 0.30), (wx + 0.65, wy + 0.65, 0.60), p["res_trim"])
    if pitched_roof is not None:
        _hip_roof(root, x0 - 0.35, y0 - 0.35, x1 + 0.35, y1 + 0.35, zt + 0.60, zt + 3.10, pitched_roof)
    elif crown_m is not None:
        root.box((cx, cy, zt + 1.65), (wx - 0.8, wy - 0.8, 2.10), crown_m)
        root.box((cx, cy, zt + 2.85), (wx + 0.4, wy + 0.4, 0.40), p["res_trim"])
    else:
        root.box((cx, cy, zt + 1.40), (0.45 * wx, 0.50 * wy, 1.60), accent_m)


def build_blocks(ir, root) -> None:
    """Unique `core` OCT Grand Theatre (`w630718939`), West Park Pavilions & Varied East Street-Walls."""
    p = _blocks_palette(ir)

    # 1. Unique `core` OCT Grand Theatre (`华侨城大剧院 w630718939`, `[3012..3116, -4999.4..-4884]`)
    build_oct_theatre_unique(ir, root, p)
    for fy_p in (-4988.0, -4976.0, -4940.0, -4928.0):
        root.cylinder((3160.5, fy_p, _PLAZA_Z), (3160.5, fy_p, _PLAZA_Z + 18.0), 0.13, p["flag_silver"], 10, r2=0.05)
    root.box((3152.0, -4956.0, _PLAZA_Z + 0.35), (6.5, 10.5, 0.70), p["sign_red"])
    root.box((3152.0, -4956.0, _PLAZA_Z + 2.20), (1.6, 4.2, 3.00), p["oct_silver"])
    root.text_3d("华侨城大剧院广场", (3152.9, -4956.0, _PLAZA_Z + 2.25), 0.42, p["sign_gold"], local_yaw=1.5707963, max_width=3.8, bold=True, depth=0.04)

    # 2. West Side North of OCT Grand Theatre: Fantasy Oceanarium (`w630718932`), Open Park Iron Fence & Setback Garden Pavilions
    #    Replaces the stark continuous beige boundary wall with a low open dark-iron park railing (`X = 3172.8`)
    #    so the dense west woodland belt (`build_greenery`) and OCT Grand Theatre NE glazed wing dominate!
    root.box((3044.0, -4848.0, 9.4), (78.0, 64.0, 18.8), p["ocean_blue"])
    root.box((3048.0, -4848.0, 19.6), (68.0, 56.0, 2.2), p["oct_silver"])
    for ky_w in range(-4874, -4820, 8):
        root.box((3083.0, float(ky_w), 9.6), (1.2, 4.8, 16.5), p["ocean_cyan"])
        _quad_v(root, 3083.65, float(ky_w) - 1.9, 3083.65, float(ky_w) + 1.9, 2.0, 15.6, p["oct_blue_glass"])
    root.text_3d("奇幻海洋馆", (3083.8, -4848.0, 16.8), 1.15, p["sign_white"], local_yaw=1.5707963, max_width=14.0, bold=True, depth=0.09)

    for wy0, wy1 in ((-4902.0, -4892.0), (-4882.0, -4698.0), (-4684.0, -4620.0)):
        wym, wysp = 0.5 * (wy0 + wy1), wy1 - wy0
        root.box((3172.8, wym, 0.28), (0.42, wysp, 0.28), p["stone_plinth"])
        root.beam((3172.8, wy0, 1.24), (3172.8, wy1, 1.24), 0.05, 0.05, p["park_fence"])
        root.beam((3172.8, wy0, 0.52), (3172.8, wy1, 0.52), 0.04, 0.04, p["park_fence"])
        n_fp = max(1, int(wysp // 3.5))
        for kfp in range(n_fp + 1):
            py_f = wy0 + kfp * (wysp / n_fp)
            root.box((3172.8, py_f, 0.78), (0.14, 0.14, 1.08), p["park_fence"])

    # Setback articulated 2–3F park cultural pavilions (`X in [3120, 3152]`, behind the multi-row tree belt!)
    for cy_pv, wy_pv, z_pv, wm_pv in ((-4750.0, 38.0, 9.6, p["vil_cream"]), (-4656.0, 30.0, 10.4, p["vil_ochre"])):
        root.box((3136.0, cy_pv, 0.5 * z_pv), (26.0, wy_pv, z_pv), wm_pv)
        _punched_windows_4sides(root, 3123.0, cy_pv - 0.5 * wy_pv, 3149.0, cy_pv + 0.5 * wy_pv, 1.4, z_pv - 0.6, 3.6, 4.4, 2.2, 2.1, p["oct_glass"], p["res_trim"])
        _hip_roof(root, 3122.2, cy_pv - 0.5 * wy_pv - 0.8, 3149.8, cy_pv + 0.5 * wy_pv + 0.8, z_pv, z_pv + 2.6, p["slate_roof"])

    # 3. East-Side SE Block (`Y in [-4999.0, -4925.5]`): Mediterranean OCT Viggo Plaza (`维吉奥广场`) + Iconic Square Clock Tower!
    #    Matches `C14-JB-R.png` left: Tuscan ochre/coral/sandstone 3–4F village volumes, pitched red-tile hip roofs,
    #    grand outdoor stone stairs (`Y = -4964..-4954`), 21.5 m square campanile clock tower (`Y = -4952`), and 4-sided windows!
    viggo_vols = (
        (3242.0, -4995.0, 3266.0, -4966.0, 12.6, "vil_ochre", "维吉奥商业广场"),
        (3244.0, -4950.0, 3268.0, -4927.0, 13.4, "vil_coral", "意式风情餐饮街"),
        (3264.0, -4972.0, 3284.0, -4934.0, 15.6, "vil_cream", ""),
    )
    for x0_v, y0_v, x1_v, y1_v, z_v, m_key, s_txt in viggo_vols:
        cx_v, cy_v = 0.5 * (x0_v + x1_v), 0.5 * (y0_v + y1_v)
        wx_v, wy_v = x1_v - x0_v, y1_v - y0_v
        root.box((cx_v, cy_v, 0.5 * z_v), (wx_v, wy_v, z_v), p[m_key])
        _punched_windows_4sides(root, x0_v, y0_v, x1_v, y1_v, 5.2, z_v - 0.6, 3.6, 4.0, 1.8, 2.1, p["res_glass"], p["res_trim"])
        _hip_roof(root, x0_v - 0.6, y0_v - 0.6, x1_v + 0.6, y1_v + 0.6, z_v, z_v + 2.5, p["vil_roof"])
        if s_txt:
            _quad_v(root, x0_v - 0.06, cy_v + 0.38 * wy_v, x0_v - 0.06, cy_v - 0.38 * wy_v, 0.25, 3.95, p["shop_glass"])
            root.box((x0_v + 0.55, cy_v, 2.1), (0.8, 0.76 * wy_v, 3.3), p["shop_warm"])
            root.box((x0_v - 0.22, cy_v, 4.45), (0.28, min(11.5, 0.70 * wy_v), 0.82), p["sign_red"])
            root.text_3d(s_txt, (x0_v - 0.40, cy_v, 4.45), 0.38, p["sign_white"], local_yaw=-1.5707963, max_width=10.2, bold=True, depth=0.04)

    # Viggo Plaza Grand Exterior Stone Staircase (`X = 3236.5..3246.5, Y = -4965.0..-4955.0`, visible in `C14-JB-R`!)
    for ks in range(9):
        sx_s = 3236.8 + ks * 1.1
        sz_s = 0.16 + (ks + 1) * 0.52
        root.box((sx_s + 0.55, -4960.0, 0.5 * sz_s), (1.15, 9.4, sz_s), p["stone_plinth"])
    # Viggo Plaza Iconic 5-Story Square Terracotta Campanile / Clock Tower (`X = 3241..3249.5, Y = -4954.5..-4946.0, Z = 0..21.8 m`)!
    root.box((3245.2, -4950.2, 9.8), (8.4, 8.4, 19.6), p["vil_coral"])
    root.box((3245.2, -4950.2, 15.2), (8.9, 8.9, 0.45), p["res_trim"])
    root.box((3245.2, -4950.2, 19.6), (9.1, 9.1, 0.50), p["res_trim"])
    _punched_windows_4sides(root, 3241.0, -4954.4, 3249.4, -4946.0, 6.2, 19.0, 4.2, 3.2, 1.5, 2.4, p["shop_glass"])
    _hip_roof(root, 3240.4, -4955.0, 3250.0, -4945.4, 19.85, 22.4, p["vil_roof"], ridge_ratio=0.05)

    # Setback SE Dark-Brown Residential High-Rises (`w1329825129`, `w1329825132`, visible behind Viggo Plaza in `C14-JB-R`!)
    _articulated_res_building(root, p, 3292.0, -4992.0, 3334.0, -4964.0, 62.0, p["res_brown"], p["res_taupe"], crown_m=p["res_sand"])
    _articulated_res_building(root, p, 3348.0, -4972.0, 3396.0, -4946.0, 58.0, p["res_mahogany"], p["res_sand"])

    # 4. East-Side NE Corner of Jinchan North Rd (`Y in [-4900.0, -4840.0]`):
    #    Matches `C14-JB-F.png` right: 3F Espresso-Brown Podium with Crisp Full-Height Vertical White Stone Pilasters
    #    on BOTH West & South faces (zero blank concrete end-wall!) + 24F Mahogany Residential Tower (`北京华侨城 1号院`)!
    px0, py0, px1, py1, pzt = 3238.0, -4899.2, 3266.0, -4842.0, 11.8
    root.box((0.5 * (px0 + px1), 0.5 * (py0 + py1), 0.5 * pzt), (px1 - px0, py1 - py0, pzt), p["pod_espresso"])
    root.box((0.5 * (px0 + px1), 0.5 * (py0 + py1), pzt + 0.30), (px1 - px0 + 0.7, py1 - py0 + 0.7, 0.60), p["res_trim"])
    # Vertical white stone pilasters on West (`X = 3238`) & South (`Y = -4899.2`) & North (`Y = -4842.0`) faces!
    for py_rib in range(-4897, -4842, 4):
        root.box((px0 - 0.18, float(py_rib), 0.5 * pzt + 0.2), (0.42, 0.72, pzt - 0.4), p["res_trim"])
    for px_rib in range(3240, 3266, 4):
        root.box((float(px_rib), py0 - 0.18, 0.5 * pzt + 0.2), (0.72, 0.42, pzt - 0.4), p["res_trim"])
        root.box((float(px_rib), py1 + 0.18, 0.5 * pzt + 0.2), (0.72, 0.42, pzt - 0.4), p["res_trim"])
    _punched_windows_4sides(root, px0, py0, px1, py1, 4.8, 10.9, 3.2, 4.0, 2.1, 2.0, p["res_glass"])
    _quad_v(root, px0 - 0.06, -4846.0, px0 - 0.06, -4895.5, 0.22, 3.85, p["shop_glass"])
    _quad_v(root, 3240.5, py0 - 0.06, 3263.5, py0 - 0.06, 0.22, 3.85, p["shop_glass"])
    root.box((px0 + 0.6, -4870.5, 2.05), (0.8, 46.0, 3.3), p["shop_warm"])
    root.box((px0 - 0.26, -4874.0, 4.25), (0.28, 15.0, 0.85), p["oct_navy"])
    root.text_3d("华侨城一号院商业中心", (px0 - 0.44, -4874.0, 4.25), 0.40, p["sign_white"], local_yaw=-1.5707963, max_width=13.5, bold=True, depth=0.04)

    # 24F Tall Mahogany Residential Tower (`w550798753`) rising above the espresso-and-white corner podium (`C14-JB-F` upper right!)
    _articulated_res_building(root, p, 3268.0, -4890.0, 3318.0, -4848.0, 68.0, p["res_mahogany"], p["res_sand"], crown_m=p["res_crown"])
    _articulated_res_building(root, p, 3342.0, -4892.0, 3398.0, -4868.0, 54.0, p["res_sand"], p["res_taupe"])

    # 5. Varied Mid-North & Far-North East Residential & Neighborhood Street-Wall (`Y in [-4832, -4620]`, ZERO repeated clones!)
    # A) `Y = -4830..-4782`: 2F Warm Sandstone Neighborhood Shops (4-sided windows!) + 15F Ochre/Cream Stepped Apartment
    root.box((3246.5, -4806.0, 4.2), (17.0, 46.0, 8.4), p["res_sand"])
    root.box((3246.5, -4806.0, 8.65), (17.8, 46.8, 0.50), p["res_trim"])
    _punched_windows_4sides(root, 3238.0, -4829.0, 3255.0, -4783.0, 4.8, 7.8, 3.0, 4.2, 2.2, 1.9, p["res_glass"])
    _quad_v(root, 3237.94, -4786.0, 3237.94, -4826.0, 0.22, 3.75, p["shop_glass"])
    _quad_v(root, 3240.0, -4829.06, 3253.0, -4829.06, 0.22, 3.75, p["shop_glass"])
    root.box((3238.6, -4806.0, 2.0), (0.7, 38.0, 3.2), p["shop_warm"])
    root.box((3237.74, -4806.0, 4.15), (0.26, 13.5, 0.78), p["sign_red"])
    root.text_3d("生鲜超市 · 社区便民药房", (3237.54, -4806.0, 4.15), 0.36, p["sign_white"], local_yaw=-1.5707963, max_width=12.0, bold=True, depth=0.04)
    _articulated_res_building(root, p, 3268.0, -4822.0, 3316.0, -4786.0, 46.0, p["vil_ochre"], p["vil_cream"], pitched_roof=p["vil_roof"])
    _articulated_res_building(root, p, 3364.0, -4820.0, 3426.0, -4798.0, 50.0, p["res_taupe"], p["res_sand"])

    # B) `Y = -4774..-4674`: Landscaped Residential Courtyard Railing + 2F Brick Gatehouse + Two 11F Brick-Red & Cream Apartments!
    for gy0, gy1 in ((-4774.0, -4734.0), (-4714.0, -4674.0)):
        gym, gysp = 0.5 * (gy0 + gy1), gy1 - gy0
        root.box((3238.5, gym, 0.35), (0.48, gysp, 0.42), p["res_brick"])
        root.beam((3238.5, gy0, 1.55), (3238.5, gy1, 1.55), 0.05, 0.05, p["park_fence"])
        for kgp in range(0, int(gysp), 5):
            root.box((3238.5, gy0 + float(kgp), 0.98), (0.62, 0.62, 1.68), p["res_brick"])
            root.box((3238.5, gy0 + float(kgp), 1.88), (0.74, 0.74, 0.14), p["res_trim"])
    # 2F Community Gatehouse (`Y = -4733..-4715`)
    root.box((3244.0, -4724.0, 3.8), (11.0, 17.0, 7.6), p["res_brick"])
    _punched_windows_4sides(root, 3238.5, -4732.5, 3249.5, -4715.5, 1.2, 7.0, 2.9, 3.8, 1.9, 1.8, p["res_glass"], p["res_trim"])
    _hip_roof(root, 3238.0, -4733.0, 3250.0, -4715.0, 7.6, 9.5, p["slate_roof"])
    # Setback 11–12F Brick-Red & Cream Courtyard Apartment Buildings (`Route_03` right midground!)
    _articulated_res_building(root, p, 3254.0, -4770.0, 3294.0, -4736.0, 35.0, p["res_brick"], p["vil_cream"], pitched_roof=p["slate_roof"])
    _articulated_res_building(root, p, 3256.0, -4712.0, 3298.0, -4676.0, 38.0, p["vil_cream"], p["res_brick"], pitched_roof=p["vil_roof"])
    _articulated_res_building(root, p, 3328.5, -4726.0, 3376.8, -4704.0, 42.0, p["res_brown"], p["res_sand"])

    # C) `Y = -4655..-4620` (north of `w42344298` branch, right foreground of `Route_03` — full 4-sided articulation, ZERO blank south wall!):
    root.box((3250.0, -4638.0, 7.1), (24.0, 33.0, 14.2), p["res_brick"])
    root.box((3250.0, -4638.0, 3.9), (24.5, 33.5, 0.36), p["res_trim"])
    root.box((3250.0, -4638.0, 14.45), (24.8, 33.8, 0.50), p["res_trim"])
    _punched_windows_4sides(root, 3238.0, -4654.5, 3262.0, -4621.5, 4.6, 13.6, 3.1, 4.0, 2.0, 1.85, p["res_glass"], p["res_trim"])
    _quad_v(root, 3237.94, -4624.0, 3237.94, -4652.0, 0.22, 3.65, p["shop_glass"])
    _quad_v(root, 3240.0, -4654.56, 3260.0, -4654.56, 0.22, 3.65, p["shop_glass"])
    root.box((3238.6, -4638.0, 1.95), (0.7, 26.0, 3.1), p["shop_warm"])
    root.box((3237.74, -4638.0, 4.10), (0.26, 12.0, 0.78), p["oct_navy"])
    root.text_3d("金蝉西路北段社区服务大厦", (3237.54, -4638.0, 4.10), 0.34, p["sign_white"], local_yaw=-1.5707963, max_width=11.0, bold=True, depth=0.04)
    _articulated_res_building(root, p, 3272.0, -4652.0, 3318.0, -4621.0, 36.0, p["res_sand"], p["res_brick"], pitched_roof=p["slate_roof"])

    # 6. Core-Edge Off-Road Northern Mid-Rise Apartments (`Y in [-4615, -4596]`, east & west of corridor, south of `-4592.6` bridgehead!)
    _articulated_res_building(root, p, 3132.0, -4614.0, 3168.0, -4596.5, 24.5, p["vil_cream"], p["vil_ochre"], pitched_roof=p["vil_roof"])
    _articulated_res_building(root, p, 3240.0, -4614.0, 3278.0, -4596.5, 27.5, p["res_brick"], p["res_sand"], pitched_roof=p["slate_roof"])


def _signal_mast(root, pole_m, dark_m, red_m, grn_m, x: float, y: float, dx: float, dy: float = 0.0) -> None:
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.5), 0.13, pole_m, 10, r2=0.095)
    s.beam((0.0, 0.0, 6.10), (dx, dy, 6.10), 0.14, 0.18, pole_m)
    for frac in (0.48, 0.85):
        hx, hy = dx * frac, dy * frac
        s.box((hx, hy, 6.10), (0.85 if abs(dx) > abs(dy) else 0.24, 0.24 if abs(dx) > abs(dy) else 0.85, 0.36), dark_m)
        s.box((hx - 0.18, hy, 6.10), (0.14, 0.28, 0.14), red_m)
        s.box((hx + 0.18, hy, 6.10), (0.14, 0.28, 0.14), grn_m)


def _avenue_lamp(root, pole_m, emit_m, x: float, y: float) -> None:
    p = root.child((x, y, 0.18))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.12, pole_m, 10, r2=0.07)
    for sx in (-1.0, 1.0):
        p.beam((0.0, 0.0, 9.7), (sx * 2.1, 0.0, 10.8), 0.05, 0.06, pole_m)
        p.box((sx * 2.2, 0.0, 10.78), (0.42, 0.18, 0.05), emit_m)


def build_greenery(ir, root) -> None:
    """Dense west park woodland belt (`树带`), street-tree colonnades, East T-junction signals & roadside signage."""
    bark = ir.mat("JCN_G_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JCN_G_Twig", "#706558", rough=0.84)
    pole_silver = ir.mat("JCN_G_PoleSilver", "#b8bec4", kind="metal", rough=0.34, metal=0.62)
    dark_sig = ir.mat("JCN_G_DarkSig", "#25292e", kind="metal", rough=0.45, metal=0.45)
    sig_red = ir.mat("JCN_G_SigRed", "#d9322a", rough=0.32, emit=0.65)
    sig_grn = ir.mat("JCN_G_SigGrn", "#2ebc66", rough=0.32, emit=0.65)
    sign_blue = ir.mat("JCN_G_SignBlue", "#1b56a8", kind="paint", rough=0.34)
    sign_park = ir.mat("JCN_G_SignParkGreen", "#275838", kind="paint", rough=0.40)
    sign_white = ir.mat("JCN_G_SignWhite", "#f2f2ee", kind="paint", rough=0.32, emit=0.25)
    lamp_emit = ir.mat("JCN_G_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    shrub_mats = (
        ir.mat("JCN_G_WinterShrub0", "#3a4c2d", kind="leaf", rough=0.84),
        ir.mat("JCN_G_WinterShrub1", "#495c39", kind="leaf", rough=0.82),
        ir.mat("JCN_G_WinterShrub2", "#596b45", kind="leaf", rough=0.80),
    )
    hedge_green = (
        ir.mat("JCN_G_PlazaHedge0", "#263b23", kind="leaf", rough=0.84),
        ir.mat("JCN_G_PlazaHedge1", "#344e2e", kind="leaf", rough=0.80),
        ir.mat("JCN_G_PlazaHedge2", "#425f3a", kind="leaf", rough=0.78),
    )
    pine_mats = (
        ir.mat("JCN_G_Pine0", "#1f3422", kind="leaf", rough=0.82),
        ir.mat("JCN_G_Pine1", "#2b452e", kind="leaf", rough=0.79),
        ir.mat("JCN_G_Pine2", "#38563c", kind="leaf", rough=0.76),
    )

    # 1. Central Median & East/West Divider Clipped Green Hedges
    root.box((3205.0, -4964.0, 0.56), (3.4, 66.0, 0.76), shrub_mats[0])
    hedge_fringe(root.child((3205.0, -4995.0, 0.18), pi * 0.5), Random(81411), twig, shrub_mats, 62.0, 3.4, 0.80)
    for ky_n in range(17):
        ym0 = -4896.0 + ky_n * 16.0
        if ym0 + 15.0 <= -4622.0:
            xm_n = 3205.0 if ym0 < -4780.0 else 3206.4
            root.box((xm_n, ym0 + 7.5, 0.56), (2.3, 15.2, 0.76), shrub_mats[0 if ky_n % 2 == 0 else 1])

    # East main-to-service divider island green hedges (`C14-JB-F` right-center island!)
    root.box((3220.5, -4960.0, 0.48), (2.2, 68.0, 0.62), hedge_green[1])
    root.box((3219.6, -4862.0, 0.48), (2.0, 72.0, 0.62), hedge_green[1])
    root.box((3220.3, -4700.0, 0.48), (1.8, 146.0, 0.62), hedge_green[0])

    # OCT Grand Theatre Plaza outer-edge green hedges (`广场外缘`)
    for idx_h, (py0_b, py1_b) in enumerate(((-4993.5, -4970.5), (-4941.5, -4916.5))):
        hlen = py1_b - py0_b
        root.box((3169.5, 0.5 * (py0_b + py1_b), 0.72), (3.0, hlen, 0.58), hedge_green[0])
        hedge_fringe(root.child((3169.5, py0_b, 0.42), pi * 0.5), Random(81415 + idx_h), twig, hedge_green, hlen, 3.2, 0.62)

    # 2. Strengthened Multi-Layered West Park Woodland Belt (`强化大剧院北侧与树带`, `X in [3135, 3176], Y in [-4930, -4618]`)!
    #    Combines dense evergreen shrubs, multi-row cypresses & winter trees, and the SW corner green park plaque (`C14-JB-F` left!)
    for wy0_b, wy1_b in ((-4922.0, -4892.0), (-4882.0, -4700.0), (-4684.0, -4618.0)):
        blen = wy1_b - wy0_b
        root.box((3170.2, 0.5 * (wy0_b + wy1_b), 0.58), (3.8, blen, 0.86), hedge_green[0])
        hedge_fringe(root.child((3170.2, wy0_b, 0.16), pi * 0.5), Random(81420 + int(abs(wy0_b))), twig, hedge_green, min(blen, 88.0), 3.8, 0.90)

    # Green Park Sign Plaque (`华侨城生态绿廊`) at `X = 3175.4, Y = -4916.2` matching `C14-JB-F.png` left!
    for dx_p in (-0.75, 0.75):
        root.cylinder((3175.4, -4916.2 + dx_p, 0.16), (3175.4, -4916.2 + dx_p, 2.65), 0.055, dark_sig, 8)
    root.box((3175.45, -4916.2, 2.25), (0.12, 2.10, 0.72), sign_park)
    root.text_3d("华侨城生态绿廊", (3175.54, -4916.2, 2.25), 0.24, sign_white, local_yaw=1.5707963, max_width=1.85, bold=True, depth=0.03)

    # Dense 2-row evergreen cypress + deciduous park woodland along west edge (`Y in [-4936, -4618]`)
    for idx_w, wy_t in enumerate(range(-4934, -4618, 11)):
        if -4891 <= wy_t <= -4884 or -4697 <= wy_t <= -4686:
            continue
        evergreen_cypress(
            root.child((3166.5 - (idx_w % 2) * 5.5, float(wy_t), 0.15)),
            Random(81600 + idx_w),
            bark,
            pine_mats,
            height=7.8 + (idx_w % 3) * 0.9,
            radius=1.75 + (idx_w % 2) * 0.25,
        )
        if idx_w % 2 == 0:
            winter_street_tree(
                root.child((3174.6, float(wy_t) + 3.5, 0.16)),
                Random(81650 + idx_w),
                bark,
                twig,
                scale=0.96,
                fine_branches=(wy_t > -4938),
                trunk_sides=10,
            )
    # Additional evergreen grove directly north of OCT Grand Theatre (`X in [3116, 3154], Y in [-4922, -4872]`)
    for idx_nt, (gx_nt, gy_nt) in enumerate(((3122.0, -4918.0), (3134.0, -4912.0), (3146.0, -4915.0), (3126.0, -4898.0), (3142.0, -4896.0), (3154.0, -4902.0))):
        evergreen_cypress(root.child((gx_nt, gy_nt, 0.15)), Random(81700 + idx_nt), bark, pine_mats, height=8.6, radius=1.9)

    # 3. Bilateral Avenue Winter Street-Tree Colonnades (strictly in verges/sidewalks, ZERO trunks on roadways!)
    for idx, ty in enumerate(range(-4992, -4620, 14)):
        if -4924 <= ty <= -4898 or -4702 <= ty <= -4686 or -4672 <= ty <= -4656:
            continue
        near_cam = (-4968 <= ty <= -4910) or (-4875 <= ty <= -4815) or (-4718 <= ty <= -4645)
        wx_t = 3189.2 if ty < -4895 else (3188.6 if ty < -4780 else 3185.6)
        winter_street_tree(
            root.child((wx_t, float(ty), 0.14)),
            Random(81430 + idx),
            bark,
            twig,
            scale=0.94 if near_cam else 0.88,
            fine_branches=near_cam,
            trunk_sides=12 if near_cam else 9,
        )
        winter_street_tree(
            root.child((3232.6, float(ty), 0.16)),
            Random(81470 + idx),
            bark,
            twig,
            scale=0.94 if near_cam else 0.88,
            fine_branches=near_cam,
            trunk_sides=12 if near_cam else 9,
        )

    # Jinchan North Rd (`金蝉北路`) east arm trees & northern corridor screen trees (`Y = -4614..-4600`)
    for idx, tx_jn in enumerate(range(3244, 3450, 16)):
        winter_street_tree(root.child((float(tx_jn), -4923.4, 0.16)), Random(81510 + idx), bark, twig, scale=0.88)
        winter_street_tree(root.child((float(tx_jn), -4903.0, 0.16)), Random(81530 + idx), bark, twig, scale=0.88)
    for idx, cx_end in enumerate((3176.0, 3188.0, 3222.0, 3234.0)):
        evergreen_cypress(root.child((cx_end, -4606.0, 0.15)), Random(81560 + idx), bark, pine_mats, height=7.4, radius=1.60)

    # 4. Streetlamps, East T-Junction Signals (matching `C14-JB-F`!) & Roadside Guide Sign (behind `Audit_C14_JB`, visible in `Main`!)
    for ly_l in (-4982.0, -4942.0, -4882.0, -4840.0, -4798.0, -4754.0, -4712.0, -4674.0, -4634.0):
        xm_l = 3205.0 if ly_l < -4780.0 else 3206.4
        _avenue_lamp(root, pole_silver, lamp_emit, xm_l, ly_l)

    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3219.8, -4899.5, -9.2, 0.0)
    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3190.2, -4924.8, 9.2, 0.0)
    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3233.2, -4902.5, 0.0, -8.2)
    # Iconic vertical signal post + round blue non-motorized lane disk on East Divider south nose (`(3220.5, -4924.8)`, right-center of `C14-JB-F`!)
    root.cylinder((3220.5, -4924.8, 0.17), (3220.5, -4924.8, 4.35), 0.085, dark_sig, 10)
    root.box((3220.5, -4924.92, 3.85), (0.34, 0.24, 0.92), dark_sig)
    root.box((3220.5, -4925.05, 4.10), (0.16, 0.06, 0.16), sig_red)
    root.box((3220.5, -4925.05, 3.62), (0.16, 0.06, 0.16), sig_grn)
    root.cylinder((3220.5, -4924.94, 2.55), (3220.5, -4925.00, 2.55), 0.30, sign_blue, 14)

    # Roadside dual-post blue directional sign on east sidewalk/divider at `Y = -4951.2` (`south of Audit_C14_JB [3213,-4948]`, clear sky in `Audit_C14_JB`, readable on right of `Main [3213,-4960]`!)
    for sx_p in (3219.4, 3221.8):
        root.cylinder((sx_p, -4951.2, 0.17), (sx_p, -4951.2, 4.25), 0.075, pole_silver, 10)
    root.box((3220.6, -4951.28, 3.45), (3.4, 0.09, 1.55), sign_white)
    root.box((3220.6, -4951.33, 3.45), (3.26, 0.06, 1.42), sign_blue)
    root.text_3d("↑ 金蝉西路  金蝉北路 →", (3220.6, -4951.38, 3.74), 0.26, sign_white, local_yaw=0.0, max_width=3.05, bold=True, depth=0.03)
    root.text_3d("← 华侨城大剧院", (3220.6, -4951.38, 3.16), 0.28, sign_white, local_yaw=0.0, max_width=2.85, bold=True, depth=0.03)


def build_traffic(ir, root) -> None:
    """Grounded vehicles, cyclists & pedestrians — `0` hits on `path-1`/`path-2`, `0` within 15 m of `Y = -5000`!"""
    m = traffic_palette(ir, prefix="JCN_T_")
    quilt_navy = ir.mat("JCN_T_QuiltNavy", "#23364f", kind="plain", rough=0.76)

    north_yaw = pi * 0.5
    south_yaw = -pi * 0.5
    east_yaw = 0.0
    west_yaw = pi

    # 1. Northbound `jc-e-main` (all `>= 2.8 m` outside `path-2` `[3212.96,-5000]->[3213,-4930]->[3211,-4820]->[3214,-4646]`)
    car(root.child((3216.3, -4932.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((3209.2, -4888.0, 0.0), north_yaw), m, m["pearl"], tall=False)
    bus(root.child((3215.9, -4858.0, 0.0), north_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)
    car(root.child((3215.6, -4762.0, 0.0), north_yaw), m, m["pearl"], tall=False)
    car(root.child((3216.7, -4682.0, 0.0), north_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((3209.6, -4654.0, 0.0), north_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])

    # 2. Southbound `jc-w-main` (all `>= 3.0 m` outside `path-1` `[3196.81,-5000]->[3197,-4911]->[3199,-4630]`, matching `C14-JB-F` queue!)
    car(root.child((3193.4, -4942.0, 0.0), south_yaw), m, m["pearl"], tall=False)
    car(root.child((3193.3, -4893.0, 0.0), south_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    car(root.child((3200.6, -4886.0, 0.0), south_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((3193.6, -4854.0, 0.0), south_yaw), m, m["slate"], tall=False)
    car(root.child((3194.2, -4755.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((3194.4, -4675.0, 0.0), south_yaw), m, m["pearl"], tall=True)

    # 3. Jinchan North Rd (`金蝉北路`) East T-Junction Traffic & Continuous West/East Auxiliary Non-Motorized Flow!
    car(root.child((3238.5, -4909.6, 0.0), west_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    car(root.child((3254.0, -4917.2, 0.0), east_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((3225.4, -4896.0, 0.0), north_yaw), m, m["bone"], tall=False)
    car(root.child((3219.2, -4795.0, 0.0), north_yaw - 0.28), m, m["pearl"], tall=False)

    # Continuous `jc-w-aux` cyclists & e-bikes rolling straight past `Y = -4912` (`保留西辅路连续性`, visible in `C14-JB-F` left!)
    cycle(root.child((3184.6, -4928.0, 0.0), south_yaw), m, m["blue"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((3184.8, -4908.0, 0.0), south_yaw), m, m["pearl"], electric=True, rider=m["denim"], summer=False)
    cycle(root.child((3184.2, -4858.0, 0.0), south_yaw), m, m["clay"], electric=True, rider=m["denim"], summer=False)
    cycle(root.child((3225.4, -4938.0, 0.0), north_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((3224.4, -4855.0, 0.0), north_yaw), m, m["blue"], electric=False, rider=m["clay"], summer=False)
    cycle(root.child((3224.0, -4680.0, 0.0), north_yaw), m, m["pearl"], electric=True, rider=m["ink"], summer=False)

    # Parked shared bikes along west sidewalk & OCT plaza outer edge (`C14-JB-F` far left!)
    for idx_b, by_k in enumerate((-4974.0, -4972.4, -4970.8, -4919.0, -4917.4, -4915.8)):
        c_sc = root.child((3179.4, by_k, _PLAZA_Z if by_k < -4950 else 0.16), 2.95)
        cycle(c_sc, m, m["sun" if idx_b % 2 == 0 else "blue"], electric=(idx_b >= 4), rider=None)
        if idx_b >= 4:
            c_sc.box((0.24, 0.0, 0.66), (0.40, 0.50, 0.52), quilt_navy)

    pedestrian(root.child((3174.0, -4956.0, _PLAZA_Z), east_yaw), m, m["ink"], m["denim"], index=0, winter=True)
    pedestrian(root.child((3179.2, -4922.5, 0.16), east_yaw), m, m["clay"], m["ink"], index=1, winter=True)
    pedestrian(root.child((3231.8, -4932.0, 0.16), north_yaw), m, m["sage"], m["denim"], index=2, winter=True)
    pedestrian(root.child((3175.8, -4855.0, 0.16), south_yaw), m, m["ink"], m["ink"], index=3, winter=True)
    pedestrian(root.child((3231.5, -4682.0, 0.16), north_yaw), m, m["sand"], m["denim"], index=4, winter=True)


def build_context(ir, root) -> None:
    """Preview-only 80 m margin — minimal south seam road & articulated 6–12F northern residential skyline (`改善北段空白`, NO fake bridge!)."""
    asphalt = ir.mat("JCN_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    apron = ir.mat("JCN_Ctx_Apron", "#78756f", rough=0.85)
    cream = ir.mat("JCN_Ctx_Cream", "#dfd3bc", rough=0.68)
    ochre = ir.mat("JCN_Ctx_Ochre", "#c9a87a", rough=0.68)
    brick = ir.mat("JCN_Ctx_BrickRed", "#82463a", rough=0.68)
    brown = ir.mat("JCN_Ctx_Brown", "#5c4a42", rough=0.70)
    trim = ir.mat("JCN_Ctx_Trim", "#ece7dc", rough=0.58)
    roof_red = ir.mat("JCN_Ctx_RoofRed", "#7a3e2e", rough=0.74)
    roof_slate = ir.mat("JCN_Ctx_RoofSlate", "#494d54", rough=0.74)
    glass = ir.mat("JCN_Ctx_Glass", "#2c4152", kind="facade_glass", rough=0.12, metal=0.20)
    shrub = ir.mat("JCN_Ctx_Shrub", "#3c4e2f", kind="leaf", rough=0.86)

    # 1. Minimal South Seam Continuation (`Y in [-5076.0, -5000.0]`) for `Offset` (`[3198, -4820]` looking south)
    #    Strictly NO duplication of OCT Grand Theatre or Happy Valley main structures!
    sy0, sy1 = -5076.0, -5000.0
    sym, ssp = 0.5 * (sy0 + sy1), sy1 - sy0
    root.box((3205.0, sym, -0.10), (260.0, ssp, 0.18), apron)
    root.box((3183.67, sym, -0.05), (7.2, ssp, 0.10), asphalt)
    root.box((3196.81, sym, -0.05), (11.6, ssp, 0.10), asphalt)
    root.box((3212.96, sym, -0.05), (11.2, ssp, 0.10), asphalt)
    root.box((3226.09, sym, -0.05), (6.6, ssp, 0.10), asphalt)
    root.box((3205.0, sym, 0.55), (4.5, ssp - 2.0, 0.80), shrub)
    root.box((3206.0, -5004.2, 8.0), (58.0, 4.8, 3.8), cream)

    # 2. Articulated Far-North Residential Skyline (`Y in [-4575, -4465]`, beyond the unmodeled `Y ≈ -4592.6` bridge gap!)
    #    Eliminates the blank sky gap in `Route_03`, `Main`, and `Audit_C14_JB`, matching `C14-JB-F` center-horizon apartments!
    root.box((3210.0, -4525.0, -0.10), (300.0, 130.0, 0.18), apron)
    root.box((3205.0, -4584.0, 0.85), (180.0, 8.0, 1.50), shrub)
    horizon_blocks = (
        (3138.0, -4548.0, 3168.0, -4530.0, 26.0, ochre, roof_red),
        (3170.0, -4536.0, 3196.0, -4518.0, 28.0, cream, roof_red),
        (3194.0, -4516.0, 3222.0, -4498.0, 31.0, cream, roof_slate),
        (3218.0, -4538.0, 3246.0, -4520.0, 27.0, brick, roof_slate),
        (3248.0, -4552.0, 3282.0, -4532.0, 34.0, brick, roof_red),
        (3156.0, -4496.0, 3190.0, -4476.0, 36.0, brown, roof_slate),
        (3232.0, -4494.0, 3270.0, -4474.0, 38.0, ochre, roof_red),
    )
    for hx0, hy0, hx1, hy1, hzt, hm, hroof in horizon_blocks:
        hcx, hcy = 0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1)
        hwx, hwy = hx1 - hx0, hy1 - hy0
        root.box((hcx, hcy, 0.5 * hzt), (hwx, hwy, hzt), hm)
        root.box((hcx, hcy, hzt + 0.25), (hwx + 0.5, hwy + 0.5, 0.5), trim)
        _punched_windows_4sides(root, hx0, hy0, hx1, hy1, 3.6, hzt - 0.8, 3.2, 4.4, 2.0, 1.8, glass, trim)
        _hip_roof(root, hx0 - 0.3, hy0 - 0.3, hx1 + 0.3, hy1 + 0.3, hzt + 0.5, hzt + 2.7, hroof)
