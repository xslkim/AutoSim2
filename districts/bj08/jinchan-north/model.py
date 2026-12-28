"""BJ08 C14 `jinchan-north` new cell `[3, -5]` (`[3000, -5000, 4000, -4000]`) in World ENU metres.

Connects seamlessly at `Y = -5000.0` with `C13 jinchan` across all 4 Jinchan West Rd carriageways
(`jc-w-aux`, `jc-w-main`, `jc-e-main`, `jc-e-aux`), models the signalized Jinchan North Rd (`金蝉北路 w33615646`)
intersection (`Y ≈ -4912`), unique `core` OCT Grand Theatre (`华侨城大剧院 w630718939`) & plaza outer edge,
Fantasy Oceanarium (`奇幻海洋馆 w630718932`, clipped strictly inside `X >= 3001`), east-side OCT commercial
village & residential street-walls (`w1329825129..153`, `w550798753`, `w1303736706`), main-to-service slip
(`w902157699`), northern branch mouths (`w630718937`, `w42344298`), and continues north to `Y = -4618.0`
without crossing the unverified `厚俸桥` bridge gap north of `Y ≈ -4592`.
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

# Active core clipping box inside `[3000, -5000, 4000, -4000]`, terminating cleanly at `Y = -4618.0`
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

    # 2. Cross-streets, intersection tables, slip links & park service branches
    # A) Jinchan North Rd (`金蝉北路 w33615646`, `Y ≈ -4912`, width `15.2 m`) + intersection table + right-turn flares
    jc_north_east = _lane_poly([
        (3197.48, -4911.21),
        (3213.13, -4912.30),
        (3225.61, -4913.27),
        (3324.92, -4914.20),
        (3362.79, -4914.99),
        (3465.00, -4915.25),
    ], 15.2)
    jc_north_table = sg.box(3181.0, -4920.8, 3229.2, -4903.4)
    # West service driveway north of OCT Grand Theatre (`w1058131091` + `w630718938`, width `7.6 m`)
    oct_north_drive = _lane_poly([
        (3197.48, -4911.21),
        (3184.47, -4910.31),
        (3168.90, -4904.90),
        (3162.49, -4902.68),
        (3114.91, -4902.43),
        (3103.46, -4874.63),
        (3116.75, -4795.04),
    ], 7.6)
    jc_north_flares = so.unary_union([
        sg.Polygon([(3228.5, -4920.8), (3228.5, -4930.5), (3239.5, -4920.8)]),
        sg.Polygon([(3228.5, -4905.5), (3228.5, -4896.0), (3239.5, -4905.5)]),
        sg.Polygon([(3180.5, -4915.5), (3180.5, -4924.0), (3171.5, -4913.5)]),
    ])

    # B) Main-to-service slip link `w902157699` (`[3211.46, -4820.36] -> [3224.29, -4779.20]`, width `5.4 m`)
    slip_east = _lane_poly([(3211.46, -4820.36), (3224.29, -4779.20)], 5.4)

    # C) Northern West Park Service Road `w630718937` (`Y ≈ -4692`, width `7.2 m`)
    park_north_srv = _lane_poly([
        (3178.5, -4691.92),
        (3153.47, -4694.10),
        (3131.32, -4697.96),
        (3072.0, -4696.80),
    ], 7.2)

    # D) Northern East Branch Road `w42344298` (`Y ≈ -4664`, width `11.5 m`) + N-S neighborhood connector `w630718979`
    north_east_branch = _lane_poly([
        (3223.0, -4664.00),
        (3327.30, -4665.76),
        (3440.0, -4669.50),
    ], 11.5)
    nbhd_ns = _lane_poly([
        (3327.30, -4665.76),
        (3327.63, -4792.00),
        (3361.87, -4792.95),
        (3362.79, -4914.99),
    ], 9.0)

    main_poly = so.unary_union([w_main, e_main, jc_north_east, jc_north_table]).intersection(_CORE_ROAD_CLIP)
    aux_poly = (
        so.unary_union([w_aux, e_aux, oct_north_drive, jc_north_flares, slip_east, park_north_srv, north_east_branch, nbhd_ns])
        .intersection(_CORE_ROAD_CLIP)
        .difference(main_poly)
    )
    road_union = so.unary_union([main_poly, aux_poly])
    return main_poly, aux_poly, road_union


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def build_road(ir, root) -> None:
    """World-ENU roadways (`Z = 0`), dividers, guardrails, crosswalks & plaza/sidewalk slabs (`covered_m2 = 0.0`)."""
    rng = Random(81401)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JCN_R_{name}", color, kind=kind, rough=rough, metal=metal)

    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    asphalt = mat("AsphaltMain", "#4c4f55", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltAux", "#53565c", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)

    curb_granite = mat("CurbGranite", "#949189", rough=0.76)
    curb_warm = mat("CurbWarmStone", "#a69e8e", rough=0.74)
    plaza_lt = mat("PlazaGraniteLt", "#a29e95", rough=0.75)
    plaza_mid = mat("PlazaGraniteMid", "#908c84", rough=0.78)
    apron = mat("ParcelApron", "#78756f", rough=0.85)
    verge_grass = mat("WinterVergeGrass", "#786f52", rough=0.90)
    median_soil = mat("MedianSoil", "#483f34", rough=0.92)

    white_line = mat("WhiteLine", "#e4e1d8", rough=0.62, kind="paint")
    amber_line = mat("AmberLine", "#d99b2e", rough=0.60, kind="paint")
    faded_arrow = mat("FadedArrow", "#ccc9bf", rough=0.66, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")
    fence_green = mat("FenceOliveGreen", "#2e4632", rough=0.42, metal=0.25, kind="paint")
    fence_white = mat("GuardrailWhite", "#e6e8ea", rough=0.36, metal=0.18, kind="paint")
    bollard_stone = mat("BollardGranite", "#a9a59d", rough=0.72)
    cast_iron = mat("CastIron", "#45423f", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f21", rough=0.90)

    # 1. Continuous Subgrade (`X in [3002, 3485], Y in [-5000, -4598]`, Z < 0)
    root.box((3243.5, -4799.0, -0.184), (483.0, 402.0, 0.352), subgrade)

    # 2. Ground-Level `Z = 0.000 m` Main & Auxiliary Asphalt Surfaces
    main_poly, aux_poly, road_union = _road_geometries()
    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(aux_poly, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)

    # 3. Dividers, Central Median & Plaza/Parcel Slabs (all subtracted by `road_union.buffer(0.08)` -> 0.0 m2 overlap!)
    # A) West Grass Verge (`between jc-w-aux and jc-w-main`)
    w_verge_poly = sg.Polygon([
        (3187.27, -5000.0), (3188.1, -4910.0), (3189.1, -4893.5), (3186.8, -4804.0), (3181.6, -4692.0), (3179.9, -4618.0),
        (3193.3, -4618.0), (3194.2, -4652.0), (3191.3, -4794.0), (3191.9, -4894.0), (3191.6, -4911.0), (3191.01, -5000.0),
    ]).intersection(_CORE_ROAD_CLIP).difference(road_union.buffer(0.07))
    root.extrude_shapely(w_verge_poly, -0.01, 0.160, curb_granite, top_mat=verge_grass)

    # B) Central Shrub Median (`between jc-w-main and jc-e-main`, split cleanly across Jinchan North Rd `Y in [-4920.8, -4903.4]`)
    med_poly = sg.Polygon([
        (3202.61, -5000.0), (3203.3, -4911.0), (3203.5, -4894.0), (3203.1, -4794.0), (3206.0, -4652.0), (3205.1, -4618.0),
        (3207.8, -4618.0), (3208.6, -4646.0), (3205.8, -4820.0), (3206.7, -4893.0), (3207.5, -4912.0), (3207.36, -5000.0),
    ]).intersection(_CORE_ROAD_CLIP).difference(road_union.buffer(0.08))
    root.extrude_shapely(med_poly, -0.01, 0.200, curb_granite, top_mat=median_soil)

    # Median bullnose hazard bollards & white guardrail end-terminals (`护栏收头`) at Jinchan North Rd (`Y = -4922.0` & `-4902.2`)
    for ny_nose, dir_s in ((-4922.0, -1.0), (-4902.2, 1.0)):
        nx_c = 3205.2
        root.box((nx_c, ny_nose, 0.12), (3.4, 0.9, 0.24), curb_warm)
        root.cylinder((nx_c, ny_nose, 0.24), (nx_c, ny_nose, 1.02), 0.12, amber_line, 12)
        for kg in range(4):
            y_g0 = ny_nose + dir_s * (0.6 + kg * 1.6)
            y_g1 = y_g0 + dir_s * 1.6
            z_g0 = 0.68 if kg == 0 else 0.96
            root.cylinder((nx_c, y_g0, 0.20), (nx_c, y_g0, z_g0 + 0.06), 0.04, fence_white, 8)
            root.beam((nx_c, y_g0, z_g0), (nx_c, y_g1, 0.96), 0.05, 0.05, fence_white)
            root.beam((nx_c, y_g0, 0.42), (nx_c, y_g1, 0.42), 0.04, 0.04, fence_white)

    # C) East Main-to-Service Divider (`between jc-e-main and jc-e-aux`, opened at `Y ≈ -4912` & slip `w902157699`)
    ediv_poly = sg.Polygon([
        (3218.56, -5000.0), (3218.8, -4912.0), (3218.0, -4893.0), (3217.1, -4820.0), (3219.9, -4646.0), (3219.2, -4618.0),
        (3221.7, -4618.0), (3220.4, -4664.0), (3220.9, -4779.0), (3221.2, -4886.0), (3222.3, -4913.0), (3222.79, -5000.0),
    ]).intersection(_CORE_ROAD_CLIP).difference(road_union.buffer(0.08))
    root.extrude_shapely(ediv_poly, -0.01, 0.175, curb_granite, top_mat=curb_granite)

    # Olive-green west roadside fence continuing seamlessly from `C13` (`(3190.45, -5000.0)`) to Jinchan North Rd (`-4922`) & north (`-4895 -> -4700`)!
    for fy0, fy1, fx0, fx1 in (
        (-4999.8, -4922.5, 3190.45, 3190.95),
        (-4894.0, -4700.0, 3191.0, 3188.8),
        (-4684.0, -4620.0, 3188.2, 3187.4),
    ):
        flen = abs(fy1 - fy0)
        nb = max(1, int(flen // 2.8))
        for bi in range(nb + 1):
            u = bi / nb
            px = fx0 + (fx1 - fx0) * u
            py = fy0 + (fy1 - fy0) * u
            is_end = bi in (0, nb)
            pw = 0.08 if is_end else 0.045
            root.box((px, py, 0.67), (2 * pw, 2 * pw, 1.04), fence_green)
            if bi < nb:
                u1 = (bi + 1) / nb
                qx = fx0 + (fx1 - fx0) * u1
                qy = fy0 + (fy1 - fy0) * u1
                zh0 = 0.88 if bi == 0 else 1.12
                zh1 = 0.88 if bi == nb - 1 else 1.12
                root.beam((px, py, zh0), (qx, qy, zh1), 0.045, 0.045, fence_green)
                root.beam((px, py, 0.30), (qx, qy, 0.30), 0.04, 0.04, fence_green)
                for pk in (1, 2, 3):
                    vp = pk / 4.0
                    root.box((px + (qx - px) * vp, py + (qy - py) * vp, 0.68), (0.025, 0.025, 0.72), fence_green)

    # D) OCT Grand Theatre Eastern Ceremonial Plaza Outer Edge (`广场外缘`, `X in [3002, 3181], Y in [-5000, -4904]`)
    #    & West/East Sidewalks + Off-Street Parcel Aprons (`Y in [-5000, -4598]`)!
    oct_plaza_poly = sg.box(3002.0, -5000.0, 3181.0, -4903.5).difference(road_union.buffer(0.08))
    root.extrude_shapely(oct_plaza_poly, -0.01, _PLAZA_Z - 0.004, curb_granite, top_mat=plaza_mid)
    # Decorative granite axial bands & stone bollards along OCT Grand Theatre plaza outer edge (`X = 3178.4`)
    for ky_p in range(-4994, -4912, 8):
        root.box((3146.0, float(ky_p) + 2.0, _PLAZA_Z), (62.0, 3.8, 0.004), plaza_lt)
    for by_p in range(-4997, -4913, 3):
        if -4962 <= by_p <= -4950:  # Open pedestrian portal facing OCT Grand Theatre foyer!
            continue
        root.box((3178.4, float(by_p), _PLAZA_Z + 0.31), (0.46, 0.46, 0.62), bollard_stone)
    # Raised warm-stone planter beds framing the OCT Grand Theatre forecourt (`广场外缘绿岛`)
    for py0_b, py1_b in ((-4994.0, -4970.0), (-4942.0, -4918.0)):
        ym_b, ysp_b = 0.5 * (py0_b + py1_b), py1_b - py0_b
        root.box((3169.5, ym_b, 0.30), (3.8, ysp_b, 0.28), curb_warm)
        root.box((3169.5, ym_b, 0.31), (3.2, ysp_b - 0.6, 0.26), median_soil)

    # West park & sidewalk apron north of `-4903.5` (`X in [3002, 3181], Y in [-4903.5, -4598.0]`)
    west_north_apron = sg.box(3002.0, -4903.5, 3181.5, -4598.0).difference(road_union.buffer(0.08))
    root.extrude_shapely(west_north_apron, -0.007, 0.150, curb_granite, top_mat=plaza_mid)

    # East sidewalks & residential/commercial parcel aprons (`X in [3228, 3485], Y in [-5000, -4598]`)
    east_walk_poly = so.unary_union([
        sg.box(3227.5, -5000.0, 3234.8, -4618.0),
        sg.box(3228.0, -4925.5, 3465.0, -4921.0),
        sg.box(3228.0, -4905.5, 3465.0, -4901.0),
    ]).difference(road_union.buffer(0.07))
    root.extrude_shapely(east_walk_poly, -0.005, 0.156, curb_granite, top_mat=plaza_lt)

    east_apron_poly = sg.box(3234.8, -5000.0, 3485.0, -4598.0).difference(
        so.unary_union([road_union.buffer(0.08), east_walk_poly])
    )
    root.extrude_shapely(east_apron_poly, -0.007, 0.145, apron, top_mat=apron)
    # Clean northern corridor terminus curb across `Y in [-4618.0, -4598.0]` (25 m south of `厚俸桥` bridge gap)
    north_cap_poly = sg.box(3170.0, -4618.0, 3236.0, -4598.0).difference(road_union.buffer(0.05))
    root.extrude_shapely(north_cap_poly, -0.007, 0.145, curb_granite, top_mat=verge_grass)

    # Tactile yellow sidewalk strips along both sides of Jinchan West Rd
    for ty0, ty1 in ((-4998.0, -4922.0), (-4896.0, -4702.0), (-4686.0, -4622.0)):
        root.quad((3177.2, ty0, 0.163), (3177.56, ty0, 0.163), (3175.56 if ty0 > -4700 else 3177.56, ty1, 0.163), (3175.2 if ty0 > -4700 else 3177.2, ty1, 0.163), tactile_yel)
    for ty0, ty1 in ((-4998.0, -4925.0), (-4900.0, -4672.0), (-4655.0, -4622.0)):
        root.quad((3231.2, ty0, 0.160), (3231.56, ty0, 0.160), (3231.56, ty1, 0.160), (3231.2, ty1, 0.160), tactile_yel)

    # 4. Road Wear, Crack Seals, Manhole Covers & Complete Markings (`Y in [-5000, -4620]`)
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
    for _ in range(24):
        py = rng.uniform(-4992.0, -4628.0)
        if -4924.0 <= py <= -4900.0:
            continue
        px = rng.choice((rng.uniform(3192.5, 3201.5), rng.uniform(3208.5, 3217.0)))
        root.box((px, py, 0.0005), (rng.uniform(1.1, 2.1), rng.uniform(3.0, 7.5), 0.001), asphalt_patch)
    for mx, my in ((3214.2, -4946.0), (3196.4, -4852.0), (3212.5, -4742.0), (3210.2, -4682.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Edge lines & dashed 3-lane dividers south & north of Jinchan North Rd (`Y ≈ -4912`)
    for y_s0, y_s1 in ((-4999.8, -4925.0), (-4899.0, -4622.0)):
        for x_ed in (3191.3, 3202.3, 3207.7, 3218.2):
            root.quad((x_ed - 0.07, y_s0, 0.0034), (x_ed + 0.07, y_s0, 0.0034), (x_ed + 0.07, y_s1, 0.0034), (x_ed - 0.07, y_s1, 0.0034), white_line)
        n_d = int((y_s1 - y_s0) // 9.5)
        for lx_d in (3194.9, 3198.7, 3211.2, 3214.8):
            for kd in range(n_d):
                yd = y_s0 + 1.5 + kd * 9.5
                root.quad((lx_d - 0.07, yd, 0.0034), (lx_d + 0.07, yd, 0.0034), (lx_d + 0.07, yd + 3.8, 0.0034), (lx_d - 0.07, yd + 3.8, 0.0034), white_line)

    # Approach arrows visible in `Main` (`[3213, -4960]` looking north to `-4910`), `Offset` (`[3198, -4820]` looking south) & `Route_03` (`[3211, -4710]` looking north)!
    for ax_n in (3209.5, 3213.0, 3216.4):
        for ay_n in (-4938.0, -4686.0):
            root.quad((ax_n - 0.13, ay_n, 0.0036), (ax_n + 0.13, ay_n, 0.0036), (ax_n + 0.13, ay_n + 3.8, 0.0036), (ax_n - 0.13, ay_n + 3.8, 0.0036), faded_arrow)
            root.poly3d([(ax_n - 0.44, ay_n + 3.8, 0.0036), (ax_n + 0.44, ay_n + 3.8, 0.0036), (ax_n, ay_n + 5.4, 0.0036)], faded_arrow)
    for ax_s in (3193.2, 3196.8, 3200.4):
        root.quad((ax_s - 0.13, -4890.0, 0.0036), (ax_s + 0.13, -4890.0, 0.0036), (ax_s + 0.13, -4886.2, 0.0036), (ax_s - 0.13, -4886.2, 0.0036), faded_arrow)
        root.poly3d([(ax_s - 0.44, -4890.0, 0.0036), (ax_s + 0.44, -4890.0, 0.0036), (ax_s, -4891.6, 0.0036)], faded_arrow)

    # Stop lines & 4 Zebra Crosswalks at Jinchan North Rd (`金蝉北路`, `Y ≈ -4912`) + `Y = -4664` east branch crosswalk!
    root.quad((3207.6, -4925.2, 0.0036), (3218.3, -4925.2, 0.0036), (3218.3, -4924.75, 0.0036), (3207.6, -4924.75, 0.0036), white_line)
    root.quad((3191.2, -4899.4, 0.0036), (3202.4, -4899.4, 0.0036), (3202.4, -4898.95, 0.0036), (3191.2, -4898.95, 0.0036), white_line)
    for x_zb in [round(3181.0 + k * 1.45, 2) for k in range(34)]:
        if (3181.0 <= x_zb <= 3187.0) or (3191.4 <= x_zb <= 3202.0) or (3207.8 <= x_zb <= 3218.0) or (3222.8 <= x_zb <= 3228.5):
            root.quad((x_zb, -4924.0, 0.0035), (x_zb + 0.65, -4924.0, 0.0035), (x_zb + 0.65, -4921.0, 0.0035), (x_zb, -4921.0, 0.0035), white_line)
            root.quad((x_zb, -4902.8, 0.0035), (x_zb + 0.65, -4902.8, 0.0035), (x_zb + 0.65, -4899.8, 0.0035), (x_zb, -4899.8, 0.0035), white_line)
    for kz_e in range(9):
        yz_e = -4919.5 + kz_e * 1.45
        root.quad((3230.2, yz_e, 0.0035), (3233.4, yz_e, 0.0035), (3233.4, yz_e + 0.65, 0.0035), (3230.2, yz_e + 0.65, 0.0035), white_line)
    for kz_ne in range(6):
        yz_ne = -4668.5 + kz_ne * 1.45
        root.quad((3228.8, yz_ne, 0.0035), (3231.8, yz_ne, 0.0035), (3231.8, yz_ne + 0.62, 0.0035), (3228.8, yz_ne + 0.62, 0.0035), white_line)
    # Jinchan North Rd (`w33615646`) double-amber center divider (`Y ≈ -4913.8`)
    for dy_am in (-0.12, 0.12):
        root.quad((3234.5, -4913.8 + dy_am - 0.05, 0.0035), (3462.0, -4914.9 + dy_am - 0.05, 0.0035),
                  (3462.0, -4914.9 + dy_am + 0.05, 0.0035), (3234.5, -4913.8 + dy_am + 0.05, 0.0035), amber_line)


def _blocks_palette(ir):
    return {
        "stone_plinth": ir.mat("JCN_B_StonePlinth", "#aba59a", kind="plain", rough=0.72),
        "oct_silver": ir.mat("JCN_B_OctSilverShell", "#b9bfc5", kind="metal", rough=0.32, metal=0.58),
        "oct_silver_dk": ir.mat("JCN_B_OctSilverRib", "#848b93", kind="metal", rough=0.38, metal=0.52),
        "oct_fly_white": ir.mat("JCN_B_OctFlyWhite", "#e4e3de", kind="plain", rough=0.58),
        "oct_glass": ir.mat("JCN_B_OctCurtainGlass", "#263847", kind="facade_glass", rough=0.09, metal=0.28),
        "oct_green": ir.mat("JCN_B_OctLogoGreen", "#2e8b47", kind="paint", rough=0.36, emit=0.20),
        "oct_navy": ir.mat("JCN_B_OctLogoNavy", "#1b3668", kind="paint", rough=0.36),
        "ocean_blue": ir.mat("JCN_B_OceanWaveBlue", "#2d6494", kind="paint", rough=0.42, metal=0.20),
        "ocean_cyan": ir.mat("JCN_B_OceanCyan", "#4b8cb8", kind="paint", rough=0.44),
        "vil_cream": ir.mat("JCN_B_VillageCream", "#ded4be", kind="plain", rough=0.66),
        "vil_ochre": ir.mat("JCN_B_VillageOchre", "#cdb284", kind="plain", rough=0.68),
        "vil_coral": ir.mat("JCN_B_VillageCoral", "#c47d63", kind="plain", rough=0.68),
        "vil_roof": ir.mat("JCN_B_VillageRoof", "#7a4435", kind="plain", rough=0.74),
        "res_brown": ir.mat("JCN_B_ResBrown", "#544740", kind="plain", rough=0.66),
        "res_sand": ir.mat("JCN_B_ResSandstone", "#c2b39e", kind="plain", rough=0.68),
        "res_taupe": ir.mat("JCN_B_ResTaupe", "#9e8f80", kind="plain", rough=0.68),
        "res_trim": ir.mat("JCN_B_ResTrim", "#ede9e0", kind="plain", rough=0.56),
        "res_glass": ir.mat("JCN_B_ResGlass", "#2d4252", kind="facade_glass", rough=0.10, metal=0.22),
        "shop_glass": ir.mat("JCN_B_ShopGlass", "#22313b", kind="glass", rough=0.07),
        "shop_warm": ir.mat("JCN_B_ShopWarm", "#dfae68", kind="plain", rough=0.48, emit=0.28),
        "sign_red": ir.mat("JCN_B_SignRed", "#c22b27", kind="paint", rough=0.42, emit=0.20),
        "sign_white": ir.mat("JCN_B_SignWhite", "#f4f4f0", kind="plain", rough=0.32, emit=0.32),
        "sign_gold": ir.mat("JCN_B_SignGold", "#ebb93e", kind="plain", rough=0.35, emit=0.35),
        "flag_silver": ir.mat("JCN_B_FlagSilver", "#c5cbd0", kind="metal", rough=0.26, metal=0.75),
    }


def _res_tower(root, p, x0: float, y0: float, x1: float, y1: float, zt: float, wall_m: int) -> None:
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    root.box((cx, cy, 2.1), (wx, wy, 4.2), p["oct_silver_dk"])
    root.box((cx, cy, 0.5 * (4.2 + zt)), (wx - 0.2, wy - 0.2, zt - 4.2), wall_m)
    root.box((cx, cy, zt + 0.4), (wx + 0.5, wy + 0.5, 0.8), p["res_trim"])
    root.box((cx, cy, zt + 1.5), (0.46 * wx, 0.54 * wy, 1.4), p["vil_cream"])
    for fz in range(5, int(zt) - 2, 3):
        root.box((cx, cy, float(fz) - 0.14), (wx + 0.18, wy + 0.18, 0.20), p["res_trim"])
        _quad_v(root, x0 - 0.06, y1 - 1.4, x0 - 0.06, y0 + 1.4, float(fz) + 0.2, float(fz) + 2.1, p["res_glass"])
        _quad_v(root, x1 + 0.06, y0 + 1.4, x1 + 0.06, y1 - 1.4, float(fz) + 0.2, float(fz) + 2.1, p["res_glass"])
        _quad_v(root, x0 + 1.6, y0 - 0.06, x1 - 1.6, y0 - 0.06, float(fz) + 0.2, float(fz) + 2.1, p["res_glass"])
        _quad_v(root, x1 - 1.6, y1 + 0.06, x0 + 1.6, y1 + 0.06, float(fz) + 0.2, float(fz) + 2.1, p["res_glass"])


def build_blocks(ir, root) -> None:
    """Unique `core` OCT Grand Theatre (`w630718939`), Fantasy Oceanarium (`w630718932`) & East Street-Walls."""
    p = _blocks_palette(ir)

    # 1. Unique `core` OCT Grand Theatre (`华侨城大剧院 w630718939`, `[3012..3116, -4999.4..-4888]`)
    build_oct_theatre_unique(ir, root, p)
    # Ceremonial plaza silver flagpoles & sculpture totems along the OCT plaza outer edge (`X = 3158, Y in [-4992, -4924]`)
    for fy_p in (-4988.0, -4976.0, -4940.0, -4928.0):
        root.cylinder((3160.5, fy_p, _PLAZA_Z), (3160.5, fy_p, _PLAZA_Z + 18.0), 0.13, p["flag_silver"], 10, r2=0.05)
    root.box((3152.0, -4956.0, _PLAZA_Z + 0.35), (6.5, 10.5, 0.70), p["sign_red"])
    root.box((3152.0, -4956.0, _PLAZA_Z + 2.20), (1.6, 4.2, 3.00), p["oct_silver"])
    root.text_3d("华侨城大剧院广场", (3152.9, -4956.0, _PLAZA_Z + 2.25), 0.42, p["sign_gold"], local_yaw=1.5707963, max_width=3.8, bold=True, depth=0.04)

    # 2. Fantasy Oceanarium / Happy Valley North Wing (`奇幻海洋馆 w630718932`, clipped strictly to `X in [3003, 3076], Y in [-4885, -4816]`)
    #    & West Park Landscape Wall (`X = 3168`, `Y in [-4890, -4624]`) flanking `Offset` & `Route_03`!
    root.box((3039.5, -4850.0, 9.2), (72.0, 68.0, 18.4), p["ocean_blue"])
    root.box((3044.0, -4850.0, 19.3), (62.0, 58.0, 2.2), p["oct_silver"])
    for ky_w in range(-4878, -4820, 9):
        root.box((3075.8, float(ky_w), 9.6), (1.2, 5.2, 16.5), p["ocean_cyan"])
        _quad_v(root, 3076.45, float(ky_w) - 2.0, 3076.45, float(ky_w) + 2.0, 2.0, 15.2, p["oct_glass"])
    root.text_3d("奇幻海洋馆", (3076.6, -4850.0, 16.8), 1.15, p["sign_white"], local_yaw=1.5707963, max_width=14.0, bold=True, depth=0.09)

    # West-side architectural park boundary colonnade & north cultural pavilion (`X in [3125, 3172], Y in [-4890, -4624]`)
    for wy0, wy1 in ((-4892.0, -4702.0), (-4686.0, -4622.0)):
        wym, wysp = 0.5 * (wy0 + wy1), wy1 - wy0
        root.box((3169.5, wym, 0.72), (0.65, wysp, 1.15), p["vil_ochre"])
        n_cp = int(wysp // 6.5)
        for kp in range(n_cp + 1):
            py_c = wy0 + kp * (wysp / max(1, n_cp))
            root.box((3169.5, py_c, 1.55), (0.90, 0.90, 2.80), p["stone_plinth"])
            root.box((3169.5, py_c, 3.05), (1.08, 1.08, 0.18), p["vil_roof"])
    # Northern park administration & visitor pavilion (`[3128..3164, -4775..-4715]`, left of `Route_03`!)
    root.box((3146.0, -4745.0, 5.8), (32.0, 52.0, 11.6), p["vil_cream"])
    root.box((3146.0, -4745.0, 12.0), (33.2, 53.2, 0.8), p["vil_roof"])
    for ky_pv in range(-4766, -4722, 8):
        _quad_v(root, 3162.06, float(ky_pv) - 2.4, 3162.06, float(ky_pv) + 2.4, 1.5, 9.6, p["oct_glass"])
    root.box((3148.0, -4662.0, 6.4), (28.0, 38.0, 12.8), p["vil_ochre"])
    root.box((3148.0, -4662.0, 13.1), (29.2, 39.2, 0.7), p["vil_roof"])

    # 3. East-Side Street-Wall South of Jinchan North Rd (`Y in [-4999.2, -4926.0]`, OSM `w1329825153`, `w1329825126..132`)
    #    OCT Commercial Village (`维吉奥广场`) 3F Mediterranean retail street-wall + setback residential high-rises!
    for cy_v, wy_v, m_v, s_txt in (
        (-4984.0, 28.0, "vil_cream", "维吉奥商业广场"),
        (-4954.0, 26.0, "vil_coral", "金蝉北路餐饮街"),
        (-4934.5, 11.0, "vil_ochre", "精品咖啡 · 烘焙"),
    ):
        root.box((3252.0, cy_v, 6.2), (24.0, wy_v, 12.4), p[m_v])
        root.box((3252.0, cy_v, 12.6), (24.8, wy_v + 0.8, 0.5), p["vil_roof"])
        _quad_v(root, 3239.94, cy_v + 0.42 * wy_v, 3239.94, cy_v - 0.42 * wy_v, 0.25, 4.1, p["shop_glass"])
        root.box((3240.6, cy_v, 2.2), (0.8, 0.80 * wy_v, 3.5), p["shop_warm"])
        _quad_v(root, 3239.94, cy_v + 0.40 * wy_v, 3239.94, cy_v - 0.40 * wy_v, 5.4, 10.6, p["res_glass"])
        root.box((3239.75, cy_v, 4.55), (0.30, min(12.0, 0.75 * wy_v), 0.85), p["sign_red"])
        root.text_3d(s_txt, (3239.55, cy_v, 4.55), 0.40, p["sign_white"], local_yaw=-1.5707963, max_width=10.5, bold=True, depth=0.04)
    # Setback OCT commercial/apartment slabs (`w1329825129`, `w1329825132`) matching `E14_axis` NE skyline!
    _res_tower(root, p, 3282.0, -4988.0, 3328.0, -4964.0, 58.0, p["res_brown"])
    _res_tower(root, p, 3340.0, -4968.0, 3392.0, -4944.0, 62.0, p["res_sand"])

    # 4. East-Side Street-Wall North of Jinchan North Rd (`Y in [-4898.0, -4622.0]`, flanking `Main`, `Offset` & `Route_03`!)
    #    - 2F continuous community commercial podiums along `X in [3237, 3254]` + real OSM apartment slabs `w550798753`, `w550798755`, `w550798754`, `w1303736706`!
    for cy_n, wy_n, stxt_n in (
        (-4866.0, 56.0, "华侨城北区生活街"),
        (-4796.0, 58.0, "生鲜超市 · 便民药房"),
        (-4718.0, 68.0, "社区文化服务中心"),
        (-4642.0, 32.0, "金蝉西路商务楼"),
    ):
        z_pod = 14.5 if cy_n > -4655.0 else 9.4
        root.box((3246.5, cy_n, 0.5 * z_pod), (17.0, wy_n, z_pod), p["vil_cream"] if int(abs(cy_n)) % 2 == 0 else p["res_sand"])
        root.box((3246.5, cy_n, z_pod + 0.25), (17.6, wy_n + 0.6, 0.5), p["res_trim"])
        _quad_v(root, 3237.94, cy_n + 0.44 * wy_n, 3237.94, cy_n - 0.44 * wy_n, 0.22, 3.85, p["shop_glass"])
        root.box((3238.5, cy_n, 2.0), (0.7, 0.82 * wy_n, 3.3), p["shop_warm"])
        _quad_v(root, 3237.94, cy_n + 0.42 * wy_n, 3237.94, cy_n - 0.42 * wy_n, 5.1, z_pod - 1.2, p["res_glass"])
        root.box((3237.75, cy_n, 4.35), (0.28, min(13.0, 0.65 * wy_n), 0.82), p["oct_navy"])
        root.text_3d(stxt_n, (3237.55, cy_n, 4.35), 0.38, p["sign_white"], local_yaw=-1.5707963, max_width=11.5, bold=True, depth=0.04)

    # Real OSM Residential High-Rises east of Jinchan West Rd (`w550798753`, `w550798755`, `w550798754`, `w1303736706` + north blocks)
    _res_tower(root, p, 3260.0, -4879.0, 3348.0, -4840.0, 56.0, p["res_brown"])   # w550798753
    _res_tower(root, p, 3373.0, -4888.0, 3433.0, -4870.0, 52.0, p["res_sand"])    # w550798755
    _res_tower(root, p, 3368.0, -4819.5, 3438.0, -4801.0, 54.0, p["res_taupe"])   # w550798754
    _res_tower(root, p, 3264.0, -4795.0, 3318.0, -4765.0, 50.0, p["res_sand"])
    _res_tower(root, p, 3328.5, -4725.5, 3376.8, -4706.6, 46.0, p["res_brown"])   # w1303736706
    _res_tower(root, p, 3262.0, -4656.0, 3316.0, -4626.0, 48.0, p["res_taupe"])   # Framing `Route_03` right ahead!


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
    p = root.child((x, y, 0.20))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.12, pole_m, 10, r2=0.07)
    for sx in (-1.0, 1.0):
        p.beam((0.0, 0.0, 9.7), (sx * 2.1, 0.0, 10.8), 0.05, 0.06, pole_m)
        p.box((sx * 2.2, 0.0, 10.78), (0.42, 0.18, 0.05), emit_m)


def build_greenery(ir, root) -> None:
    """Street-tree colonnades, median shrubs, plaza planters, signals & `金蝉北路` direction signage."""
    bark = ir.mat("JCN_G_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JCN_G_Twig", "#706558", rough=0.84)
    pole_silver = ir.mat("JCN_G_PoleSilver", "#b8bec4", kind="metal", rough=0.34, metal=0.62)
    dark_sig = ir.mat("JCN_G_DarkSig", "#25292e", kind="metal", rough=0.45, metal=0.45)
    sig_red = ir.mat("JCN_G_SigRed", "#d9322a", rough=0.32, emit=0.65)
    sig_grn = ir.mat("JCN_G_SigGrn", "#2ebc66", rough=0.32, emit=0.65)
    sign_blue = ir.mat("JCN_G_SignBlue", "#1b56a8", kind="paint", rough=0.34)
    sign_white = ir.mat("JCN_G_SignWhite", "#f2f2ee", kind="paint", rough=0.32, emit=0.25)
    lamp_emit = ir.mat("JCN_G_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    shrub_mats = (
        ir.mat("JCN_G_WinterShrub0", "#4d4332", kind="leaf", rough=0.86),
        ir.mat("JCN_G_WinterShrub1", "#5f533e", kind="leaf", rough=0.83),
        ir.mat("JCN_G_WinterShrub2", "#6e6149", kind="leaf", rough=0.80),
    )
    hedge_green = (
        ir.mat("JCN_G_PlazaHedge0", "#293b25", kind="leaf", rough=0.84),
        ir.mat("JCN_G_PlazaHedge1", "#364c30", kind="leaf", rough=0.80),
        ir.mat("JCN_G_PlazaHedge2", "#435c3b", kind="leaf", rough=0.78),
    )
    pine_mats = (
        ir.mat("JCN_G_Pine0", "#213324", kind="leaf", rough=0.82),
        ir.mat("JCN_G_Pine1", "#2c432f", kind="leaf", rough=0.79),
        ir.mat("JCN_G_Pine2", "#38533b", kind="leaf", rough=0.76),
    )

    # 1. Central Median Shrub Belt (south & north of Jinchan North Rd `Y ≈ -4912`)
    root.box((3205.0, -4964.0, 0.60), (3.6, 66.0, 0.84), shrub_mats[0])
    hedge_fringe(root.child((3205.0, -4995.0, 0.20), pi * 0.5), Random(81411), twig, shrub_mats, 62.0, 3.6, 0.90)
    for ky_n in range(17):
        ym0 = -4896.0 + ky_n * 16.0
        if ym0 + 15.0 <= -4622.0:
            xm_n = 3205.0 if ym0 < -4780.0 else 3206.4
            root.box((xm_n, ym0 + 7.5, 0.60), (2.4, 15.2, 0.82), shrub_mats[0 if ky_n % 2 == 0 else 1])

    # OCT Grand Theatre Plaza outer-edge green hedges (`广场外缘`)
    for idx_h, (py0_b, py1_b) in enumerate(((-4993.5, -4970.5), (-4941.5, -4918.5))):
        hlen = py1_b - py0_b
        root.box((3169.5, 0.5 * (py0_b + py1_b), 0.72), (3.0, hlen, 0.58), hedge_green[0])
        hedge_fringe(root.child((3169.5, py0_b, 0.42), pi * 0.5), Random(81415 + idx_h), twig, hedge_green, hlen, 3.2, 0.62)

    # 2. Bilateral Winter Street-Tree Colonnades (strictly in verges/sidewalks, ZERO trunks on roadways!)
    for idx, ty in enumerate(range(-4990, -4622, 16)):
        if -4924 <= ty <= -4896 or -4702 <= ty <= -4686 or -4672 <= ty <= -4656:
            continue
        near_cam = (-4968 <= ty <= -4915) or (-4875 <= ty <= -4815) or (-4718 <= ty <= -4655)
        wx_t = 3189.2 if ty < -4895 else (3188.6 if ty < -4780 else 3185.6)
        winter_street_tree(
            root.child((wx_t, float(ty), 0.16)),
            Random(81430 + idx),
            bark,
            twig,
            scale=0.92 if near_cam else 0.86,
            fine_branches=near_cam,
            trunk_sides=12 if near_cam else 9,
        )
        winter_street_tree(
            root.child((3232.6, float(ty), 0.16)),
            Random(81470 + idx),
            bark,
            twig,
            scale=0.92 if near_cam else 0.86,
            fine_branches=near_cam,
            trunk_sides=12 if near_cam else 9,
        )

    # Jinchan North Rd (`金蝉北路`) east arm trees & northern terminus winter trees/conifers screening the `Y = -4592` horizon
    for idx, tx_jn in enumerate(range(3246, 3440, 18)):
        winter_street_tree(root.child((float(tx_jn), -4923.2, 0.16)), Random(81510 + idx), bark, twig, scale=0.86)
        winter_street_tree(root.child((float(tx_jn), -4903.2, 0.16)), Random(81530 + idx), bark, twig, scale=0.86)
    for idx, cx_end in enumerate((3182.0, 3194.0, 3206.0, 3218.0, 3230.0)):
        evergreen_cypress(root.child((cx_end, -4605.0, 0.15)), Random(81560 + idx), bark, pine_mats, height=7.6, radius=1.65)
    for idx, cy_oct in enumerate((-4984.0, -4932.0, -4878.0, -4830.0)):
        evergreen_cypress(root.child((3126.0, cy_oct, _PLAZA_Z)), Random(81580 + idx), bark, pine_mats, height=8.0, radius=1.70)

    # 3. Avenue Streetlamps, Jinchan North Rd Traffic Signals & Municipal Blue Guide Signboards (`Main` & `Route_03`!)
    for ly_l in (-4982.0, -4942.0, -4882.0, -4840.0, -4798.0, -4754.0, -4712.0, -4674.0, -4634.0):
        xm_l = 3205.0 if ly_l < -4780.0 else 3206.4
        _avenue_lamp(root, pole_silver, lamp_emit, xm_l, ly_l)

    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3219.8, -4901.5, -9.2, 0.0)
    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3190.2, -4923.5, 9.2, 0.0)
    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3232.0, -4903.0, 0.0, -8.2)

    # Municipal blue guide board at `Y = -4940` (`20 m` ahead of `Main` `[3213, -4960]`!)
    root.cylinder((3220.2, -4940.0, 0.18), (3220.2, -4940.0, 6.2), 0.13, pole_silver, 10)
    root.beam((3220.2, -4940.0, 5.85), (3211.8, -4940.0, 5.85), 0.12, 0.15, pole_silver)
    root.box((3215.4, -4940.12, 5.85), (4.8, 0.10, 2.05), sign_white)
    root.box((3215.4, -4940.18, 5.85), (4.62, 0.06, 1.88), sign_blue)
    root.text_3d("↑ 金蝉西路   金蝉北路 →", (3215.4, -4940.25, 6.18), 0.36, sign_white, local_yaw=0.0, max_width=4.3, bold=True, depth=0.03)
    root.text_3d("← 华侨城大剧院", (3215.4, -4940.25, 5.48), 0.38, sign_white, local_yaw=0.0, max_width=4.0, bold=True, depth=0.03)


def build_traffic(ir, root) -> None:
    """Grounded vehicles, non-motorized riders & pedestrians — strictly ZERO within 15 m of `Y = -5000` (`Y in [-5000, -4985]`)!"""
    m = traffic_palette(ir, prefix="JCN_T_")
    quilt_navy = ir.mat("JCN_T_QuiltNavy", "#23364f", kind="plain", rough=0.76)

    north_yaw = pi * 0.5
    south_yaw = -pi * 0.5
    east_yaw = 0.0
    west_yaw = pi

    # 1. Northbound `jc-e-main` & `jc-e-aux` (`all at Y >= -4976`, >= 24 m north of `Y = -5000` seam, clear of `Main` `[3213, -4960]` & `Route_03` `[3211, -4710]`!)
    car(root.child((3216.2, -4936.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((3209.6, -4928.0, 0.0), north_yaw), m, m["pearl"], tall=True)
    bus(root.child((3215.8, -4868.0, 0.0), north_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)
    car(root.child((3209.4, -4848.0, 0.0), north_yaw), m, m["silver_warm"], tall=False)
    car(root.child((3215.5, -4762.0, 0.0), north_yaw), m, m["pearl"], tall=False)
    car(root.child((3216.6, -4682.0, 0.0), north_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((3210.2, -4654.0, 0.0), north_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])

    # 2. Southbound `jc-w-main` (`all at Y >= -4976`, clear of `Offset` `[3198, -4820]`!)
    car(root.child((3193.6, -4946.0, 0.0), south_yaw), m, m["pearl"], tall=False)
    car(root.child((3200.4, -4886.0, 0.0), south_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((3193.8, -4854.0, 0.0), south_yaw), m, m["slate"], tall=False)
    car(root.child((3200.6, -4755.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((3194.2, -4675.0, 0.0), south_yaw), m, m["pearl"], tall=True)

    # 3. Jinchan North Rd (`金蝉北路`) Cross-Traffic & Auxiliary Service / Non-Motorized Flow (`辅路与非机动车流`)!
    car(root.child((3244.0, -4910.2, 0.0), west_yaw), m, m["bone"], tall=False)
    car(root.child((3258.0, -4917.2, 0.0), east_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((3219.2, -4795.0, 0.0), north_yaw - 0.28), m, m["pearl"], tall=False)  # Slip `w902157699`!

    # Auxiliary bike/e-bike riders (`jc-e-aux` & `jc-w-aux`, all `>= 24 m` from `Y = -5000`)
    cycle(root.child((3225.4, -4938.0, 0.0), north_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((3224.4, -4855.0, 0.0), north_yaw), m, m["blue"], electric=False, rider=m["clay"], summer=False)
    cycle(root.child((3224.0, -4680.0, 0.0), north_yaw), m, m["pearl"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((3184.2, -4858.0, 0.0), south_yaw), m, m["clay"], electric=True, rider=m["denim"], summer=False)

    # Parked shared bikes & winter e-bikes along OCT Grand Theatre plaza outer edge (`X = 3179.4, Y in [-4974, -4964]`)
    for idx_b, by_k in enumerate((-4974.0, -4972.4, -4970.8, -4969.2, -4967.6)):
        c_sc = root.child((3179.5, by_k, _PLAZA_Z), 2.95)
        cycle(c_sc, m, m["sun" if idx_b < 3 else "pearl"], electric=(idx_b >= 3), rider=None)
        if idx_b >= 3:
            c_sc.box((0.24, 0.0, 0.66), (0.40, 0.50, 0.52), quilt_navy)

    # Grounded Winter Pedestrians along OCT Plaza, Jinchan North Rd & Northern Sidewalks
    pedestrian(root.child((3174.0, -4956.0, _PLAZA_Z), east_yaw), m, m["ink"], m["denim"], index=0, winter=True)
    pedestrian(root.child((3165.0, -4952.0, _PLAZA_Z), north_yaw), m, m["clay"], m["ink"], index=1, winter=True)
    pedestrian(root.child((3231.8, -4932.0, 0.16), north_yaw), m, m["sage"], m["denim"], index=2, winter=True)
    pedestrian(root.child((3176.8, -4855.0, 0.15), south_yaw), m, m["ink"], m["ink"], index=3, winter=True)
    pedestrian(root.child((3231.5, -4682.0, 0.16), north_yaw), m, m["sand"], m["denim"], index=4, winter=True)


def build_context(ir, root) -> None:
    """Preview-only 80 m margin (`[2920, -5080, 4080, -3920]`) — minimal south seam road & distant horizon without duplicating landmarks."""
    asphalt = ir.mat("JCN_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    apron = ir.mat("JCN_Ctx_Apron", "#78756f", rough=0.85)
    cream = ir.mat("JCN_Ctx_Cream", "#dfd2b2", rough=0.68)
    brown = ir.mat("JCN_Ctx_Brown", "#594c45", rough=0.70)
    shrub = ir.mat("JCN_Ctx_Shrub", "#4d4332", kind="leaf", rough=0.86)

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
    # Simple distant overpass beam silhouette at `Y = -5004.2` so `Offset` (`184 m` away) sees horizon continuity
    root.box((3206.0, -5004.2, 8.0), (58.0, 4.8, 3.8), cream)

    # 2. Far Northern Distant Horizon Backdrop (`Y in [-4545, -4515]`, well beyond the `Y = -4618` road stop, no bridge jump!)
    root.box((3205.0, -4560.0, -0.10), (240.0, 76.0, 0.18), apron)
    root.box((3175.0, -4525.0, 22.0), (32.0, 18.0, 44.0), brown)
    root.box((3242.0, -4528.0, 24.0), (34.0, 18.0, 48.0), cream)
