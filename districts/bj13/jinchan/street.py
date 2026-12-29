"""BJ13 C13 `jinchan` street — Completes the south-to-east right-turn receiving section into Jinchan South Rd East Branch
(`BD_009 C13-CK-F/R` + `Audit_C13_JN` + `BJ13_C13_01`):
1. Enriches the actual receiving transition from South Approach (`11.2 -> 12.9 -> 14.6 m`, `1左转兼掉头 + 3直行`, ZERO
   5th main lane & ZERO physical right-turn splitter island) around the smooth SE radius into `金蝉南路` East Branch:
   - Continuous twin double-amber centerlines + central white U-shaped guardrail terminating before the east zebra
     crosswalk with a sloped white end-frame, thickened yellow-black reflective terminal post (`白栏端柱`), and blue
     keep-right plaque;
   - Complete L/T-framed curbside parallel-parking bays (`临停边带`, `lx = -253..-168`) starting downstream of the
     SE receiving flare;
   - Three-part flush dropped granite curb ramps with yellow tactile blister warning pads (`街角坡口`) and warm-stone
     bordered pedestrian crosswalk waiting refuge zones (`过街行人等候区`, with protective granite bollards) at SE & NE corners.
2. Preserves exact `Y = -5000.0` 4-carriageway seam (`jc-w-aux`, `jc-w-main`, `jc-e-main`, `jc-e-aux`) with `C14`.
"""
from __future__ import annotations

import math
from random import Random
import shapely.affinity as sa
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_OX, _OY = 3500.0, -5500.0
_LX_MIN, _LX_MAX = -498.0, 498.0
_LY_MIN, _LY_MAX = 28.0, 500.0
PLAZA_Z = 0.16

NORTH_SEAM_LANES = (
    ("jc-w-aux", 3183.672, 180.52, 7.2),
    ("jc-w-main", 3196.807, 180.44, 11.6),
    ("jc-e-main", 3212.959, 0.29, 11.2),
    ("jc-e-aux", 3226.091, 359.88, 6.6),
)

SOUTH_APPROACH_SECTIONS = {
    "upstream_Y_-5400": {
        "y_world_m": -5400.0,
        "jc_w_aux": [3178.40, 3185.60],
        "w_verge": [3185.68, 3189.82],
        "jc_w_main": [3189.90, 3201.50],
        "central_median": [3201.58, 3207.62],
        "jc_e_main": [3207.70, 3218.90],
        "jc_e_main_width_m": 11.20,
        "jc_e_main_lanes": ["直行1 (3.73m)", "直行2 (3.74m)", "直行3 (3.73m)"],
        "e_divider": [3218.98, 3220.92],
        "jc_e_aux_service_bike_park": [3221.00, 3230.40],
    },
    "taper_diverge_Y_-5345": {
        "y_world_m": -5345.0,
        "jc_w_aux": [3177.80, 3185.00],
        "w_verge": [3185.08, 3189.52],
        "jc_w_main": [3189.60, 3201.20],
        "central_median": [3201.28, 3206.52],
        "jc_e_main": [3206.60, 3219.50],
        "jc_e_main_width_m": 12.90,
        "jc_e_main_lanes": ["内侧左转掉头展宽渐变", "直行1", "直行2", "直行3 (不计外侧分流区)"],
        "diverge_weave_throat": [3219.50, 3222.60],
        "dark_red_bike_and_curb_parking": [3225.20, 3230.40],
    },
    "stopline_Y_-5300": {
        "y_world_m": -5300.0,
        "jc_w_aux": [3177.45, 3184.65],
        "w_verge": [3184.73, 3189.32],
        "jc_w_main": [3189.40, 3201.00],
        "central_median": [3201.08, 3205.42],
        "jc_e_main": [3205.50, 3220.10],
        "jc_e_main_width_m": 14.60,
        "jc_e_main_lanes": [
            "第1道 内侧左转兼掉头 [3205.50, 3209.00] (3.50m)",
            "第2道 直行1 [3209.00, 3212.70] (3.70m)",
            "第3道 直行2 [3212.70, 3216.40] (3.70m)",
            "第4道 直行3 [3216.40, 3220.10] (3.70m)",
        ],
        "e_divider_island": [3220.18, 3222.12],
        "jc_e_aux_and_red_bike": [3222.20, 3230.40],
    },
}


def _w2l_poly(poly_world):
    clipped = poly_world.intersection(sg.box(3002.0, -5470.0, 3998.0, -5000.0))
    return sa.translate(clipped, xoff=-_OX, yoff=-_OY)


def _seam_pt(cx_5000: float, bearing_deg: float, dy_from_5000: float) -> tuple[float, float]:
    rad = math.radians(bearing_deg)
    t = dy_from_5000 / math.cos(rad)
    return (cx_5000 + t * math.sin(rad), -5000.0 + dy_from_5000)


def _lane_world_poly(pts_world: list[tuple[float, float]], width: float):
    return sg.LineString(pts_world).buffer(width * 0.5, cap_style=2, join_style=2)


def _east_branch_cy_local(lx: float) -> float:
    u = max(0.0, min(1.0, (lx - (-276.0)) / (-113.0 - (-276.0))))
    return 215.80 + (215.20 - 215.80) * u


def _white_u_guardrail(root, fence_white: int, base_dark: int, x0: float, y0: float, x1: float, y1: float, z_base: float = 0.004) -> None:
    flen = math.hypot(x1 - x0, y1 - y0)
    if flen < 1.2:
        return
    nb = max(1, int(flen // 2.4))
    for bi in range(nb + 1):
        u = bi / nb
        px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        root.box((px, py, z_base + 0.03), (0.18, 0.16, 0.06), base_dark)
        root.box((px, py, z_base + 0.48), (0.062, 0.062, 0.88), fence_white)
        if bi < nb:
            u1 = (bi + 1) / nb
            qx, qy = x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1
            root.beam((px, py, z_base + 0.88), (qx, qy, z_base + 0.88), 0.045, 0.045, fence_white)
            root.beam((px, py, z_base + 0.22), (qx, qy, z_base + 0.22), 0.038, 0.038, fence_white)
            for pk in (1, 2, 3, 4):
                vp = pk / 5.0
                root.box((px + (qx - px) * vp, py + (qy - py) * vp, z_base + 0.53), (0.024, 0.024, 0.64), fence_white)


def build_street(ir, root) -> None:
    rng = Random(81301)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JC_S_{name}", color, kind=kind, rough=rough, metal=metal)

    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    asphalt = mat("AsphaltMain", "#4c4f55", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltBike", "#53565c", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)

    curb_granite = mat("CurbGranite", "#96938b", rough=0.75)
    curb_warm = mat("CurbWarmStone", "#a69e8e", rough=0.74)
    island_brick = mat("IslandBrick", "#8f6f5e", rough=0.78)
    plaza_lt = mat("PlazaGraniteLt", "#a8a49b", rough=0.73)
    plaza_mid = mat("PlazaGraniteMid", "#908c84", rough=0.78)
    plaza_warm = mat("PlazaWarmBand", "#aba08e", rough=0.74)
    apron = mat("EastApron", "#78756f", rough=0.85)
    verge_grass = mat("WinterVergeGrass", "#4c5a3d", rough=0.88)
    median_soil = mat("MedianSoil", "#3b4730", rough=0.90)
    red_bike = mat("BikeRedPavement", "#883f37", rough=0.80, kind="asphalt")

    white_line = mat("WhiteLine", "#e6e3da", rough=0.60, kind="paint")
    amber_line = mat("AmberLine", "#d99b2e", rough=0.60, kind="paint")
    faded_arrow = mat("FadedArrow", "#dbd8ce", rough=0.62, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")
    sign_blue = mat("KeepRightBlue", "#1a56a8", rough=0.38, kind="paint")
    warn_red = mat("PostReflectRed", "#c93028", rough=0.40, kind="paint")
    fence_green = mat("FenceOliveGreen", "#2e4632", rough=0.42, metal=0.25, kind="paint")
    fence_white = mat("FenceCenterWhite", "#eaeced", rough=0.35, metal=0.20, kind="paint")
    warn_black = mat("PostReflectBlack", "#25282c", rough=0.50, kind="paint")
    bollard_stone = mat("BollardGranite", "#a9a59d", rough=0.72)
    cast_iron = mat("CastIron", "#45423f", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f21", rough=0.90)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def flat_quad(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    box_xy(-492.0, -55.0, 30.0, 500.0, -0.36, -0.008, subgrade)

    w_aux_pts = [
        (3182.2, -5476.0), (3182.0, -5400.0), (3181.4, -5345.0), (3181.05, -5300.0),
        (3181.15, -5285.0), (3182.0, -5235.0), (3184.6, -5145.0), (3184.6, -5034.0),
        _seam_pt(3183.672, 180.52, -11.0), _seam_pt(3183.672, 180.52, 0.0), _seam_pt(3183.672, 180.52, +6.0),
    ]
    w_main_pts = [
        (3195.8, -5476.0), (3195.7, -5400.0), (3195.4, -5345.0), (3195.2, -5300.0),
        (3195.22, -5284.79), (3195.3, -5235.0), (3199.0, -5145.0), (3199.0, -5034.0),
        _seam_pt(3196.807, 180.44, -11.0), _seam_pt(3196.807, 180.44, 0.0), _seam_pt(3196.807, 180.44, +6.0),
    ]
    e_main_north = _lane_world_poly([
        (3211.6, -5284.56), (3212.6, -5235.0), (3217.2, -5145.0), (3217.2, -5034.0),
        _seam_pt(3212.959, 0.29, -11.0), _seam_pt(3212.959, 0.29, 0.0), _seam_pt(3212.959, 0.29, +6.0),
    ], 11.2)
    e_main_south_widened = sg.Polygon([
        (3207.75, -5476.0), (3207.70, -5365.0), (3206.60, -5345.0), (3205.50, -5325.0), (3205.50, -5294.0),
        (3220.10, -5294.0), (3220.10, -5325.0), (3219.50, -5345.0), (3218.90, -5365.0), (3218.95, -5476.0),
    ])

    e_aux_north = _lane_world_poly([
        (3225.00, -5280.0), (3225.10, -5235.0), (3227.90, -5145.0), (3227.90, -5034.0),
        _seam_pt(3226.091, 359.88, -11.0), _seam_pt(3226.091, 359.88, 0.0), _seam_pt(3226.091, 359.88, +6.0),
    ], 6.6)
    e_aux_south_corridor = sg.Polygon([
        (3221.00, -5476.0), (3221.00, -5368.0), (3222.20, -5323.0), (3222.20, -5294.0),
        (3230.40, -5294.0), (3230.40, -5476.0),
    ])
    e_diverge_weave = sg.Polygon([
        (3218.85, -5367.5), (3219.95, -5323.5), (3222.50, -5323.5), (3221.30, -5367.5),
    ])

    poly_w_aux = _lane_world_poly(w_aux_pts, 7.2)
    poly_w_main = _lane_world_poly(w_main_pts, 11.6)
    poly_e_main = so.unary_union([e_main_north, e_main_south_widened])
    poly_e_aux = so.unary_union([e_aux_north, e_aux_south_corridor, e_diverge_weave])

    poly_north_branch = so.unary_union([
        sg.box(3227.5, -5025.0, 3385.0, -5013.0),
        sg.box(3219.5, -5024.0, 3228.0, -5014.0),
    ])

    # 4-Way Junction at Jinchan South Rd + Smooth Circular SE Right-Turn Receiving Flare (NO physical splitter island, NO 5th lane!)
    jc_south_east = _lane_world_poly([(3224.0, -5284.2), (3387.0, -5284.8), (3445.0, -5295.9)], 15.6)
    jc_south_west = sg.box(3146.0, -5294.6, 3182.0, -5275.2)
    hv_parking_lot = sg.box(3094.0, -5295.0, 3168.0, -5214.0)
    jc_south_box = sg.box(3177.2, -5294.6, 3230.4, -5275.2)
    se_smooth_flare_pts = [(3230.0, -5292.0)]
    for k_arc in range(11):
        ang_c = math.pi * 0.5 + (k_arc / 10.0) * (0.5 * math.pi)
        se_smooth_flare_pts.append((3243.4 + 13.0 * math.cos(ang_c), -5305.0 + 13.0 * math.sin(ang_c)))
    se_smooth_flare = sg.Polygon(se_smooth_flare_pts)
    ne_smooth_flare_pts = [(3228.0, -5276.4)]
    for k_arc in range(11):
        ang_n = math.pi + (k_arc / 10.0) * (0.5 * math.pi)
        ne_smooth_flare_pts.append((3239.6 + 11.2 * math.cos(ang_n), -5265.2 + 11.2 * math.sin(ang_n)))
    ne_smooth_flare = sg.Polygon(ne_smooth_flare_pts)

    rt_flares = so.unary_union([
        sg.Polygon([(3164.0, -5275.2), (3178.5, -5265.0), (3178.5, -5275.2)]),
        sg.Polygon([(3166.0, -5294.6), (3178.5, -5304.2), (3178.5, -5294.6)]),
        se_smooth_flare,
        ne_smooth_flare,
    ])

    west_gate_island_w = sg.LineString([
        (3153.50, -5284.10), (3161.34, -5284.70), (3165.26, -5284.89), (3170.39, -5285.15),
    ]).buffer(1.42, cap_style=1, join_style=1)

    mid_slips = so.unary_union([
        sg.box(3216.5, -5186.0, 3227.5, -5177.0),
        sg.box(3183.0, -5396.0, 3192.0, -5387.0),
    ])

    main_asphalt_local = _w2l_poly(so.unary_union([poly_w_main, poly_e_main, jc_south_box, jc_south_east]))
    aux_asphalt_local = _w2l_poly(
        so.unary_union([poly_w_aux, poly_e_aux, poly_north_branch, jc_south_west, hv_parking_lot, rt_flares, mid_slips])
        .difference(west_gate_island_w)
        .difference(so.unary_union([poly_w_main, poly_e_main, jc_south_box, jc_south_east]))
    )
    road_union_local = so.unary_union([main_asphalt_local, aux_asphalt_local])

    root.extrude_shapely(main_asphalt_local, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(aux_asphalt_local, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)

    # Dark-red non-motorized bike lane continuing cleanly around the SE right-turn receiving margin (`暗红慢行转角连续`)
    flat_quad(-274.80, -272.25, 34.0, 176.5, 0.0022, red_bike)
    flat_quad(-277.75, -272.25, 176.5, 203.2, 0.0022, red_bike)

    verge_w_world = sg.Polygon(
        [(_seam_pt(3183.672, 180.52, +2.0)[0] + 3.6, -4998.0),
         (3188.2, -5034.0), (3188.2, -5145.0), (3185.6, -5235.0), (3184.7, -5285.0), (3185.8, -5472.0),
         (3189.8, -5472.0), (3189.3, -5300.0), (3189.5, -5235.0), (3193.2, -5145.0), (3193.2, -5034.0),
         (_seam_pt(3196.807, 180.44, +2.0)[0] - 5.8, -4998.0)]
    )
    verge_w_local = _w2l_poly(verge_w_world).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(verge_w_local, -0.01, 0.145, curb_granite, top_mat=verge_grass)

    for ty_p in (374.0, 392.0, 414.2, 434.0, 456.5, 474.0):
        box_xy(-310.15, -308.65, ty_p - 0.75, ty_p + 0.75, 0.14, 0.185, curb_granite)
        box_xy(-309.98, -308.82, ty_p - 0.58, ty_p + 0.58, 0.14, 0.170, median_soil)

    def green_fence_run(pts_xy: list[tuple[float, float]], detailed: bool = False) -> None:
        for (x_a, y_a), (x_b, y_b) in zip(pts_xy, pts_xy[1:]):
            seg_len = math.hypot(x_b - x_a, y_b - y_a)
            n_b = max(1, int(seg_len // 2.8))
            for bi in range(n_b + 1):
                u = bi / n_b
                px = x_a + (x_b - x_a) * u
                py = y_a + (y_b - y_a) * u
                is_end = (bi == 0 and (x_a, y_a) == pts_xy[0]) or (bi == n_b and (x_b, y_b) == pts_xy[-1])
                pw = 0.08 if is_end else 0.045
                box_xy(px - pw, px + pw, py - pw, py + pw, 0.145, 1.15 if is_end else 1.12, fence_green)
                if bi < n_b:
                    u1 = (bi + 1) / n_b
                    qx = x_a + (x_b - x_a) * u1
                    qy = y_a + (y_b - y_a) * u1
                    z_hi_0 = 0.86 if (bi == 0 and (x_a, y_a) == pts_xy[0]) else 1.08
                    z_hi_1 = 0.86 if (bi == n_b - 1 and (x_b, y_b) == pts_xy[-1]) else 1.08
                    root.beam((px, py, z_hi_0), (qx, qy, z_hi_1), 0.042, 0.042, fence_green)
                    root.beam((px, py, 0.28), (qx, qy, 0.28), 0.038, 0.038, fence_green)
                    n_pk = 9 if (detailed and 395.0 <= py <= 485.0) else 3
                    for pk in range(1, n_pk):
                        v = pk / n_pk
                        kx, ky = px + (qx - px) * v, py + (qy - py) * v
                        box_xy(kx - 0.015, kx + 0.015, ky - 0.015, ky + 0.015, 0.28, min(z_hi_0, z_hi_1) - 0.02, fence_green)

    green_fence_run([(-311.2, 227.5), (-311.1, 265.0), (-307.25, 355.0), (-307.25, 466.0), (-309.5, 489.0), (-309.55, 499.6)], detailed=True)
    green_fence_run([(-311.4, 115.0), (-311.6, 203.8)], detailed=False)
    green_fence_run([(-311.2, 32.0), (-311.4, 102.0)], detailed=False)

    med_world = sg.Polygon(
        [(_seam_pt(3196.807, 180.44, +2.0)[0] + 5.8, -4998.0),
         (3204.8, -5034.0), (3204.8, -5145.0), (3201.1, -5235.0), (3201.05, -5300.0), (3201.55, -5472.0),
         (3207.65, -5472.0), (3207.62, -5365.0), (3206.52, -5345.0), (3205.42, -5325.0), (3205.42, -5295.5),
         (3205.9, -5274.0), (3207.0, -5235.0), (3211.6, -5145.0), (3211.6, -5034.0),
         (_seam_pt(3212.959, 0.29, +2.0)[0] - 5.6, -4998.0)]
    )
    med_local = _w2l_poly(med_world).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(med_local, -0.01, 0.145, curb_granite, top_mat=median_soil)
    root.cylinder((-296.75, 204.5, 0.0), (-296.75, 204.5, 0.145), 2.05, curb_granite, 16)
    root.cylinder((-296.00, 226.2, 0.0), (-296.00, 226.2, 0.145), 2.05, curb_granite, 16)

    ediv_north_w = sg.Polygon([
        (_seam_pt(3212.959, 0.29, +2.0)[0] + 5.6, -4998.0),
        (3222.8, -5034.0), (3222.8, -5145.0), (3218.2, -5235.0), (3218.5, -5274.0),
        (3221.6, -5274.0), (3221.8, -5235.0), (3224.6, -5145.0), (3224.6, -5034.0),
        (_seam_pt(3226.091, 359.88, +2.0)[0] - 3.3, -4998.0),
    ])
    ediv_island_w = sg.LineString([(3221.15, -5323.0), (3221.15, -5297.2)]).buffer(0.92, cap_style=1, join_style=1)
    ediv_upstream_w = sg.LineString([(3219.95, -5472.0), (3219.95, -5368.3)]).buffer(0.90, cap_style=1, join_style=1)

    ediv_north_l = _w2l_poly(so.unary_union([ediv_north_w, ediv_upstream_w])).difference(road_union_local.buffer(0.08))
    ediv_island_l = _w2l_poly(ediv_island_w).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(ediv_north_l, -0.01, 0.155, curb_granite, top_mat=curb_granite)
    root.extrude_shapely(ediv_island_l, -0.01, 0.160, curb_granite, top_mat=island_brick)

    west_island_local = _w2l_poly(west_gate_island_w)
    root.extrude_shapely(west_island_local, -0.01, 0.165, curb_warm, top_mat=plaza_lt)

    # 4. Sidewalks, SE & NE Dropped Curb Ramps (`街角坡口`) & Pedestrian Crosswalk Waiting Zones (`过街行人等候区`)!
    east_apron_poly = sg.box(-273.5, 30.0, -55.0, 500.0).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(east_apron_poly, -0.007, 0.150, apron, top_mat=apron)

    # Cut clean curb-ramp notches out of `east_walk_poly` at SE & NE crosswalk landings so we can place sloped granite curb ramps!
    curb_ramp_notches = so.unary_union([
        sg.box(-266.8, 204.2, -264.6, 207.4),   # SE corner -> south crosswalk across `金蝉西路` (east landing)
        sg.box(-266.2, 205.8, -262.8, 208.2),   # SE corner -> east crosswalk across `金蝉南路` (south landing)
        sg.box(-270.4, 223.4, -267.0, 225.4),   # NE corner -> east crosswalk across `金蝉南路` (north landing)
        sg.box(-272.2, 223.2, -269.6, 226.2),   # NE corner -> north crosswalk across `金蝉西路` (east landing)
    ])
    east_walk_poly = (
        so.unary_union([
            sg.box(-271.2, 226.0, -264.0, 500.0),
            sg.box(-269.5, 30.0, -262.0, 203.0),
            sg.box(-271.5, 223.4, -58.0, 229.0),
            sg.box(-269.8, 198.0, -58.0, 208.1),
        ])
        .difference(road_union_local.buffer(0.06))
        .difference(curb_ramp_notches)
    )
    root.extrude_shapely(east_walk_poly, -0.005, 0.156, curb_granite, top_mat=plaza_mid)

    # Paved Warm/Light-Granite Pedestrian Crosswalk Waiting Zones (`过街行人等候区`) at SE & NE Corners (`BJ13_C13_01` & `Audit_C13_JN`!)
    se_wait_zone = sg.Polygon([(-267.2, 193.5), (-254.0, 193.5), (-254.0, 207.9), (-267.2, 207.9)]).difference(road_union_local.buffer(0.14)).difference(curb_ramp_notches)
    ne_wait_zone = sg.Polygon([(-271.4, 223.6), (-255.0, 223.6), (-255.0, 234.5), (-271.4, 234.5)]).difference(road_union_local.buffer(0.14)).difference(curb_ramp_notches)
    root.extrude_shapely(se_wait_zone, 0.0, 0.160, curb_warm, top_mat=plaza_lt)
    root.extrude_shapely(ne_wait_zone, 0.0, 0.160, curb_warm, top_mat=plaza_lt)

    # Sloped Granite Curb Ramps (`街角坡口`, `Z = 0.018 -> 0.158 m`) + Bright Yellow Tactile Blister Pads + Protective Corner Bollards!
    def _emit_curb_ramp(rx0: float, rx1: float, ry0: float, ry1: float, dir_mode: str) -> None:
        # `dir_mode`: 'W' slopes down toward `-X`, 'N' slopes down toward `+Y`, 'S' slopes down toward `-Y`
        z_lo, z_hi = 0.018, 0.158
        if dir_mode == "W":
            pts = [(rx0, ry0, z_lo), (rx1, ry0, z_hi), (rx1, ry1, z_hi), (rx0, ry1, z_lo)]
            tx0, tx1, ty0, ty1, tz = rx0 + 0.15, min(rx1, rx0 + 0.75), ry0 + 0.2, ry1 - 0.2, 0.055
        elif dir_mode == "N":
            pts = [(rx0, ry0, z_hi), (rx1, ry0, z_hi), (rx1, ry1, z_lo), (rx0, ry1, z_lo)]
            tx0, tx1, ty0, ty1, tz = rx0 + 0.2, rx1 - 0.2, max(ry0, ry1 - 0.75), ry1 - 0.15, 0.055
        else:  # 'S'
            pts = [(rx0, ry0, z_lo), (rx1, ry0, z_lo), (rx1, ry1, z_hi), (rx0, ry1, z_hi)]
            tx0, tx1, ty0, ty1, tz = rx0 + 0.2, rx1 - 0.2, ry0 + 0.15, min(ry1, ry0 + 0.75), 0.055
        root.mesh(pts, [(0, 1, 2, 3)], curb_granite)
        box_xy(rx0, rx1, ry0, ry1, -0.01, z_lo, curb_granite)
        flat_quad(tx0, tx1, ty0, ty1, tz, tactile_yel)

    _emit_curb_ramp(-266.2, -264.6, 204.3, 207.1, "W")   # SE corner west ramp
    _emit_curb_ramp(-266.0, -263.0, 205.8, 207.7, "N")   # SE corner north ramp (`east zebra south landing`)
    _emit_curb_ramp(-270.3, -267.1, 223.8, 225.4, "S")   # NE corner south ramp (`east zebra north landing`)
    _emit_curb_ramp(-271.8, -269.6, 223.4, 226.1, "W")   # NE corner west ramp

    # Tactile guide strips along `金蝉南路` East Branch north & south sidewalks + protective waiting-zone bollards!
    flat_quad(-262.5, -116.0, 205.8, 206.16, 0.163, tactile_yel)
    flat_quad(-266.0, -116.0, 226.1, 226.46, 0.163, tactile_yel)
    for bx_w, by_w in (
        (-262.4, 206.8), (-260.4, 205.6), (-258.2, 204.1), (-256.2, 202.0),   # SE waiting zone protective bollards along receiving curve
        (-266.4, 224.2), (-264.2, 224.8), (-268.8, 226.6),                    # NE waiting zone protective bollards
    ):
        root.cylinder((bx_w, by_w, 0.155), (bx_w, by_w, 0.76), 0.13, bollard_stone, 10)
        root.cylinder((bx_w, by_w, 0.56), (bx_w, by_w, 0.65), 0.134, tactile_yel, 10)

    plaza_poly = sg.box(-490.0, 30.0, -317.5, 500.0).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(plaza_poly, -0.01, PLAZA_Z - 0.004, curb_granite, top_mat=plaza_mid)
    sw_green_poly = sg.box(-490.0, 30.0, -323.5, 203.8).difference(road_union_local.buffer(0.10))
    root.extrude_shapely(sw_green_poly, -0.005, PLAZA_Z + 0.002, curb_granite, top_mat=verge_grass)
    nw_island_poly = sg.box(-332.0, 236.5, -323.0, 314.0).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(nw_island_poly, -0.005, PLAZA_Z + 0.02, curb_granite, top_mat=verge_grass)

    for ky_b in range(388, 492, 8):
        box_xy(-396.0, -322.5, float(ky_b), float(ky_b) + 4.2, PLAZA_Z - 0.003, PLAZA_Z + 0.001, plaza_lt)
    for kx_b in (-332.0, -350.0, -368.0, -384.0):
        box_xy(kx_b, kx_b + 2.2, 390.0, 488.0, PLAZA_Z - 0.002, PLAZA_Z + 0.002, plaza_warm)
    flat_quad(-321.5, -321.14, 235.5, 498.5, PLAZA_Z + 0.003, tactile_yel)
    flat_quad(-322.4, -322.04, 32.0, 199.5, PLAZA_Z + 0.003, tactile_yel)

    for px0, px1, py0, py1, z_top in (
        (-330.2, -326.8, 398.0, 417.0, 0.44),
        (-330.2, -326.8, 436.5, 452.0, 0.44),
        (-365.5, -360.0, 401.0, 418.5, 0.52),
        (-365.5, -360.0, 444.0, 460.5, 0.52),
    ):
        box_xy(px0, px1, py0, py1, PLAZA_Z, z_top, curb_warm)
        box_xy(px0 + 0.28, px1 - 0.28, py0 + 0.28, py1 - 0.28, PLAZA_Z + 0.02, z_top - 0.04, median_soil)

    for by_b in range(384, 494, 3):
        if 423 <= by_b <= 433:
            continue
        box_xy(-321.85, -321.35, float(by_b) - 0.22, float(by_b) + 0.22, PLAZA_Z, PLAZA_Z + 0.62, bollard_stone)

    # 5. Road Wear, Cracks, Manholes, Parking Stalls
    road_ns = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_ns, 360.0, 468.0, (297.1, 300.8, 304.6, 280.8, 284.6), asphalt_wear, seed=81302)
    worn_tracks(road_ns, 34.0, 172.0, (301.2, 304.6, 308.0, 283.2, 286.9, 290.5), asphalt_wear, seed=81305)
    worn_tracks(road_ns, 173.0, 203.0, (281.8, 285.5, 289.2, 292.8), asphalt_wear, seed=81308)
    worn_tracks(road_ns, 226.0, 275.0, (301.5, 304.9, 286.4, 290.0), asphalt_wear, seed=81306)
    worn_tracks(root, -264.0, -140.0, (213.7, 217.7), asphalt_wear, seed=81312)
    crack_seals(
        root,
        (
            (-303.2, 395.0, -302.9, 435.0), (-299.4, 438.0, -299.1, 468.0),
            (-304.8, 232.0, -305.1, 268.0), (-304.5, 118.0, -304.2, 178.0),
            (-286.5, 75.0, -286.9, 145.0), (-252.0, 213.5, -234.0, 213.3),
        ),
        tar_seam,
        seed=81303,
    )
    for _ in range(22):
        py = rng.uniform(38.0, 466.0)
        if 168.0 <= py <= 268.0:
            continue
        px = rng.uniform(-306.0, -296.5) if py > 350.0 else rng.uniform(-308.5, -301.0)
        box_xy(px - 0.9, px + 0.9, py - 3.0, py + 3.0, 0.0, 0.001, asphalt_patch)
    for mx, my in ((-304.2, 460.5), (-301.2, 424.0), (-314.6, 418.0), (-303.5, 248.0), (-288.5, 196.0), (-254.0, 217.6)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    flat_quad(-328.2, -324.4, 214.70, 215.00, 0.0035, amber_line)
    flat_quad(-331.5, -327.8, 209.88, 210.14, 0.0035, faded_arrow)
    root.poly3d([(-327.8, 209.55, 0.0035), (-327.8, 210.47, 0.0035), (-326.3, 210.01, 0.0035)], faded_arrow)
    flat_quad(-331.5, -327.8, 220.28, 220.54, 0.0035, faded_arrow)
    root.poly3d([(-331.5, 219.95, 0.0035), (-331.5, 220.87, 0.0035), (-333.0, 220.41, 0.0035)], faded_arrow)
    for kb_c in range(7):
        xb_c = -396.0 + kb_c * 3.8
        flat_quad(xb_c, xb_c + 0.14, 207.0, 219.5, 0.0033, amber_line)
    flat_quad(-396.0, -373.2, 207.0, 207.14, 0.0033, amber_line)
    for row_y0, row_y1, stop_y in ((237.0, 242.2, 241.5), (242.4, 247.6, 243.1), (263.0, 268.2, 267.5), (268.4, 273.6, 269.1)):
        for ks_p in range(13):
            xs_p = -396.0 + ks_p * 2.7
            flat_quad(xs_p, xs_p + 0.12, row_y0, row_y1, 0.0033, white_line)
            if ks_p < 12:
                box_xy(xs_p + 0.55, xs_p + 2.15, stop_y - 0.09, stop_y + 0.09, 0.0, 0.095, tactile_yel)
    flat_quad(-396.0, -363.6, 242.25, 242.38, 0.0033, white_line)
    flat_quad(-396.0, -363.6, 268.25, 268.38, 0.0033, white_line)

    flat_quad(-274.88, -274.74, 36.0, 176.2, 0.0035, white_line)
    flat_quad(-272.25, -272.12, 54.0, 192.5, 0.0035, white_line)
    for kp_ep in range(23):
        yp_ep = 56.0 + kp_ep * 6.2
        if yp_ep <= 193.0:
            flat_quad(-272.18, -269.70, yp_ep - 0.06, yp_ep + 0.06, 0.0035, white_line)
    for yb_st in (118.0, 148.0, 172.0, 192.0):
        xb_c = -273.55 if yb_st < 176.0 else -274.90
        flat_quad(xb_c - 0.65, xb_c + 0.65, yb_st - 1.10, yb_st - 1.00, 0.0036, white_line)
        flat_quad(xb_c - 0.65, xb_c + 0.65, yb_st + 1.00, yb_st + 1.10, 0.0036, white_line)
        flat_quad(xb_c - 0.65, xb_c - 0.55, yb_st - 1.10, yb_st + 1.10, 0.0036, white_line)
        flat_quad(xb_c + 0.55, xb_c + 0.65, yb_st - 1.10, yb_st + 1.10, 0.0036, white_line)
        flat_quad(xb_c - 0.25, xb_c + 0.25, yb_st - 0.55, yb_st - 0.15, 0.0036, white_line)
        flat_quad(xb_c - 0.25, xb_c + 0.25, yb_st + 0.15, yb_st + 0.55, 0.0036, white_line)

    for sx_e in (-306.45, -295.55, -288.05, -277.55):
        flat_quad(sx_e - 0.07, sx_e + 0.07, 355.0, 466.0, 0.0034, white_line)
    for lx_d in (-302.85, -299.05, -284.5, -281.0):
        for kd in range(12):
            yd = 356.0 + kd * 9.5
            if yd + 3.8 <= 466.0:
                flat_quad(lx_d - 0.07, lx_d + 0.07, yd, yd + 3.8, 0.0034, white_line)
    for lx_n in (-305.12, -301.26, -288.90, -285.18):
        flat_quad(lx_n - 0.07, lx_n + 0.07, 490.2, 494.0, 0.0034, white_line)
        flat_quad(lx_n - 0.07, lx_n + 0.07, 496.5, 499.8, 0.0034, white_line)
    for sx_n in (-308.65, -297.75, -292.30, -281.78):
        flat_quad(sx_n - 0.07, sx_n + 0.07, 489.5, 499.9, 0.0034, white_line)

    for kz_m in range(7):
        yz_m = 476.1 + kz_m * 1.52
        flat_quad(-268.2, -265.0, yz_m, yz_m + 0.68, 0.0035, white_line)
    flat_quad(-304.8, -300.6, 407.85, 408.45, 0.0036, faded_arrow)
    root.poly3d([(-304.8, 407.2, 0.0036), (-306.1, 408.15, 0.0036), (-304.8, 409.1, 0.0036)], faded_arrow)
    flat_quad(-303.1, -302.3, 408.45, 410.2, 0.0036, faded_arrow)

    # 6. Channelized South Approach Markings
    for seg_y0, seg_y1 in ((32.0, 203.5), (227.5, 275.0)):
        for sx_w in (-310.3, -299.1):
            flat_quad(sx_w - 0.07, sx_w + 0.07, seg_y0, seg_y1, 0.0034, white_line)
        if seg_y0 > 220.0:
            for sx_en in (-293.8, -283.2):
                flat_quad(sx_en - 0.07, sx_en + 0.07, seg_y0, seg_y1, 0.0034, white_line)
            for lx_dn in (-306.6, -302.9, -290.2, -286.6):
                flat_quad(lx_dn - 0.07, lx_dn + 0.07, 227.5, 245.0, 0.0035, white_line)
                for kd in range(3):
                    yd = 246.5 + kd * 9.5
                    flat_quad(lx_dn - 0.07, lx_dn + 0.07, yd, yd + 3.8, 0.0034, white_line)
        else:
            for lx_dw in (-306.6, -302.9):
                n_dw = int((seg_y1 - seg_y0) // 9.5)
                for kd in range(n_dw):
                    yd = seg_y0 + 1.5 + kd * 9.5
                    flat_quad(lx_dw - 0.07, lx_dw + 0.07, yd, yd + 3.8, 0.0034, white_line)

    def _line_seg(x0: float, y0: float, x1: float, y1: float, hw: float, m: int, dashed: bool = False) -> None:
        length = math.hypot(x1 - x0, y1 - y0)
        if not dashed:
            root.quad((x0 - hw, y0, 0.0035), (x0 + hw, y0, 0.0035), (x1 + hw, y1, 0.0035), (x1 - hw, y1, 0.0035), m)
            return
        n_d = max(1, int(length // 7.5))
        for k in range(n_d):
            u0 = (k * 7.5 + 0.8) / length
            u1 = min(0.98, (k * 7.5 + 3.8) / length)
            if u1 <= u0:
                continue
            xa, ya = x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0
            xb, yb = x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1
            root.quad((xa - hw, ya, 0.0034), (xa + hw, ya, 0.0034), (xb + hw, yb, 0.0034), (xb - hw, yb, 0.0034), m)

    _line_seg(-292.10, 32.0, -292.10, 135.0, 0.07, white_line)
    _line_seg(-292.10, 135.0, -294.30, 175.0, 0.07, white_line)
    _line_seg(-294.30, 175.0, -294.30, 203.6, 0.07, white_line)

    _line_seg(-281.30, 32.0, -281.30, 132.5, 0.07, white_line)
    for kg in range(11):
        yg0 = 133.2 + kg * 4.0
        if yg0 + 2.2 <= 176.2:
            ug0 = max(0.0, min(1.0, (yg0 - 135.0) / 40.0))
            ug1 = max(0.0, min(1.0, (yg0 + 2.2 - 135.0) / 40.0))
            xg0 = -281.30 + (-280.10 - (-281.30)) * ug0
            xg1 = -281.30 + (-280.10 - (-281.30)) * ug1
            root.quad((xg0 - 0.11, yg0, 0.0036), (xg0 + 0.11, yg0, 0.0036), (xg1 + 0.11, yg0 + 2.2, 0.0036), (xg1 - 0.11, yg0 + 2.2, 0.0036), white_line)
    _line_seg(-280.10, 176.5, -280.10, 203.6, 0.07, white_line)

    _line_seg(-288.57, 32.0, -288.57, 135.0, 0.07, white_line, dashed=True)
    _line_seg(-284.83, 32.0, -284.83, 135.0, 0.07, white_line, dashed=True)
    _line_seg(-292.10, 135.0, -291.00, 175.0, 0.07, white_line, dashed=True)
    _line_seg(-288.57, 135.0, -287.30, 175.0, 0.07, white_line, dashed=True)
    _line_seg(-284.83, 135.0, -283.60, 175.0, 0.07, white_line, dashed=True)
    for lx_sol in (-291.00, -287.30, -283.60):
        flat_quad(lx_sol - 0.075, lx_sol + 0.075, 175.0, 203.6, 0.0036, white_line)

    for ay_dv, cx_dv in ((143.5, -278.30), (159.5, -277.05)):
        flat_quad(cx_dv - 0.13, cx_dv + 0.13, ay_dv, ay_dv + 4.1, 0.0037, faded_arrow)
        root.poly3d([(cx_dv - 0.44, ay_dv + 4.1, 0.0037), (cx_dv + 0.44, ay_dv + 4.1, 0.0037), (cx_dv, ay_dv + 5.6, 0.0037)], faded_arrow)
        root.quad(
            (cx_dv + 0.12, ay_dv + 1.85, 0.0037), (cx_dv + 0.92, ay_dv + 2.55, 0.0037),
            (cx_dv + 0.92, ay_dv + 2.95, 0.0037), (cx_dv + 0.12, ay_dv + 2.25, 0.0037), faded_arrow,
        )
        root.poly3d([(cx_dv + 0.92, ay_dv + 2.25, 0.0037), (cx_dv + 0.92, ay_dv + 3.25, 0.0037), (cx_dv + 1.50, ay_dv + 2.75, 0.0037)], faded_arrow)

    for ay_nb in (191.5, 177.5):
        c1 = -292.65
        flat_quad(c1 - 0.12, c1 + 0.12, ay_nb, ay_nb + 4.2, 0.0037, faded_arrow)
        flat_quad(c1 - 0.88, c1 - 0.12, ay_nb + 3.65, ay_nb + 4.05, 0.0037, faded_arrow)
        root.poly3d([(c1 - 0.88, ay_nb + 3.32, 0.0037), (c1 - 0.88, ay_nb + 4.38, 0.0037), (c1 - 1.42, ay_nb + 3.85, 0.0037)], faded_arrow)
        flat_quad(c1 - 0.92, c1 - 0.12, ay_nb + 2.25, ay_nb + 2.60, 0.0037, faded_arrow)
        flat_quad(c1 - 1.04, c1 - 0.80, ay_nb + 1.15, ay_nb + 2.55, 0.0037, faded_arrow)
        root.poly3d([(c1 - 1.34, ay_nb + 1.15, 0.0037), (c1 - 0.50, ay_nb + 1.15, 0.0037), (c1 - 0.92, ay_nb + 0.35, 0.0037)], faded_arrow)

        for ax_st in (-289.15, -285.45, -281.85):
            flat_quad(ax_st - 0.13, ax_st + 0.13, ay_nb, ay_nb + 3.9, 0.0037, faded_arrow)
            root.poly3d([(ax_st - 0.44, ay_nb + 3.9, 0.0037), (ax_st + 0.44, ay_nb + 3.9, 0.0037), (ax_st, ay_nb + 5.5, 0.0037)], faded_arrow)

    for ay_up, xs_up in ((151.0, (-289.8, -286.1, -282.3)), (118.0, (-290.3, -286.7, -283.1))):
        for ax_up in xs_up:
            flat_quad(ax_up - 0.13, ax_up + 0.13, ay_up, ay_up + 3.8, 0.0036, faded_arrow)
            root.poly3d([(ax_up - 0.42, ay_up + 3.8, 0.0036), (ax_up + 0.42, ay_up + 3.8, 0.0036), (ax_up, ay_up + 5.3, 0.0036)], faded_arrow)

    for ax_s, turn_dx in ((-308.2, -0.75), (-304.7, 0.0), (-301.1, 0.75)):
        flat_quad(ax_s - 0.13, ax_s + 0.13, 232.0, 236.2, 0.0036, faded_arrow)
        root.poly3d([(ax_s - 0.45, 232.0, 0.0036), (ax_s + 0.45, 232.0, 0.0036), (ax_s, 230.3, 0.0036)], faded_arrow)
        if abs(turn_dx) > 0.1:
            flat_quad(min(ax_s, ax_s + turn_dx), max(ax_s, ax_s + turn_dx), 233.2, 233.7, 0.0036, faded_arrow)

    flat_quad(-310.3, -299.2, 226.8, 227.25, 0.0036, white_line)
    flat_quad(-294.4, -280.0, 203.4, 203.85, 0.0036, white_line)
    flat_quad(-266.2, -265.78, 215.9, 223.2, 0.0036, white_line)
    flat_quad(-324.4, -323.95, 206.4, 213.6, 0.0036, white_line)
    for x_zb in [round(-321.6 + k * 1.45, 2) for k in range(37)]:
        if (-321.8 <= x_zb <= -315.4) or (-310.2 <= x_zb <= -299.5) or (-294.4 <= x_zb <= -280.2) or (-277.6 <= x_zb <= -270.4):
            flat_quad(x_zb, x_zb + 0.65, 223.2, 226.2, 0.0035, white_line)
            flat_quad(x_zb, x_zb + 0.65, 204.2, 207.2, 0.0035, white_line)
    for kz_e in range(11):
        yz_e = 208.1 + kz_e * 1.45
        flat_quad(-270.6, -267.2, yz_e, yz_e + 0.68, 0.0035, white_line)
    for kz_w in range(12):
        yz_w = 206.8 + kz_w * 1.55
        if not (213.6 <= yz_w <= 216.6):
            flat_quad(-323.6, -320.4, yz_w, yz_w + 0.68, 0.0035, white_line)

    # =========================================================================
    # 7. `BD_009 C13-CK-F/R` JINCHAN SOUTH RD EAST BRANCH (`金蝉南路东支实际接收段`, `lx in [-266.2, -112.0]`)
    # =========================================================================
    # A) Twin Double-Amber Centerlines (`双黄线`) + Central White U-Guardrail + Sloped Reflective Terminal End Post (`白栏端柱`)!
    x_ck0, x_ck1 = -265.8, -112.0
    y_ck0, y_ck1 = _east_branch_cy_local(x_ck0), _east_branch_cy_local(x_ck1)
    for dy_am in (-0.15, 0.15):
        root.quad(
            (x_ck0 - 0.5, y_ck0 + dy_am - 0.06, 0.0035),
            (x_ck1, y_ck1 + dy_am - 0.06, 0.0035),
            (x_ck1, y_ck1 + dy_am + 0.06, 0.0035),
            (x_ck0 - 0.5, y_ck0 + dy_am + 0.06, 0.0035),
            amber_line,
        )
    _white_u_guardrail(root, fence_white, cast_iron, x_ck0 + 0.6, y_ck0, x_ck1, y_ck1, z_base=0.004)
    # Sloped white terminal ramp + thickened reflective yellow-red-black end post (`白栏端柱`, `BJ13_C13_01` center foreground!)
    root.box((x_ck0 + 0.15, y_ck0, 0.048), (0.95, 0.34, 0.096), cast_iron)
    root.beam((x_ck0 + 0.60, y_ck0, 0.88), (x_ck0 - 0.05, y_ck0, 0.28), 0.052, 0.052, fence_white)
    root.cylinder((x_ck0 - 0.28, y_ck0, 0.0), (x_ck0 - 0.28, y_ck0, 1.04), 0.105, tactile_yel, 12)
    for zs_p, zm_p in ((0.24, warn_black), (0.48, warn_red), (0.72, warn_black), (0.90, warn_red)):
        root.cylinder((x_ck0 - 0.28, y_ck0, zs_p), (x_ck0 - 0.28, y_ck0, zs_p + 0.09), 0.110, zm_p, 12)
    # Blue keep-right sign on the east branch guardrail west head
    root.cylinder((x_ck0 + 0.55, y_ck0, 0.05), (x_ck0 + 0.55, y_ck0, 1.72), 0.04, cast_iron, 8)
    root.box((x_ck0 + 0.50, y_ck0, 1.48), (0.07, 0.52, 0.52), sign_blue)
    root.box((x_ck0 + 0.46, y_ck0, 1.48), (0.03, 0.32, 0.10), white_line)

    # B) Continuous SE Right-Turn Receiving Trajectory & Edge Line (`沿南进口右转补到东支的实际接收段`)
    for k_rc in range(12):
        a0 = math.pi * 0.52 + (k_rc / 12.0) * (0.46 * math.pi)
        a1 = math.pi * 0.52 + ((k_rc + 0.72) / 12.0) * (0.46 * math.pi)
        rx0 = (3243.4 - _OX) + 12.25 * math.cos(a0)
        ry0 = (-5305.0 - _OY) + 12.25 * math.sin(a0)
        rx1 = (3243.4 - _OX) + 12.25 * math.cos(a1)
        ry1 = (-5305.0 - _OY) + 12.25 * math.sin(a1)
        L_rc = math.hypot(rx1 - rx0, ry1 - ry0)
        if L_rc > 0.08:
            nx_r, ny_r = -(ry1 - ry0) / L_rc * 0.085, (rx1 - rx0) / L_rc * 0.085
            root.quad((rx0 - nx_r, ry0 - ny_r, 0.0036), (rx1 - nx_r, ry1 - ny_r, 0.0036),
                      (rx1 + nx_r, ry1 + ny_r, 0.0036), (rx0 + nx_r, ry0 + ny_r, 0.0036), white_line)
    # Dashed right-turn receiving lane guide arc across the east crosswalk throat (`引导南进口右转进入东支内侧/接收道`)
    for k_gd in range(5):
        ag0 = math.pi * 0.56 + (k_gd / 5.0) * (0.38 * math.pi)
        ag1 = ag0 + 0.045 * math.pi
        gx0 = (3243.4 - _OX) + 15.8 * math.cos(ag0)
        gy0 = (-5305.0 - _OY) + 15.8 * math.sin(ag0)
        gx1 = (3243.4 - _OX) + 15.8 * math.cos(ag1)
        gy1 = (-5305.0 - _OY) + 15.8 * math.sin(ag1)
        Lg = math.hypot(gx1 - gx0, gy1 - gy0)
        if Lg > 0.08:
            nxg, nyg = -(gy1 - gy0) / Lg * 0.07, (gx1 - gx0) / Lg * 0.07
            root.quad((gx0 - nxg, gy0 - nyg, 0.0036), (gx1 - nxg, gy1 - nyg, 0.0036),
                      (gx1 + nxg, gy1 + nyg, 0.0036), (gx0 + nxg, gy0 + nyg, 0.0036), white_line)

    # Right-turn arrow at north end of `jc-e-aux` (`lx = -274.2, ly = 197.5`) + EB receiving arrows (`lx = -261.0` & `-245.0`)
    flat_quad(-274.32, -274.08, 195.8, 199.2, 0.0037, faded_arrow)
    flat_quad(-274.10, -272.75, 198.9, 199.25, 0.0037, faded_arrow)
    root.poly3d([(-272.75, 198.60, 0.0037), (-272.75, 199.55, 0.0037), (-271.75, 199.08, 0.0037)], faded_arrow)
    for ax_eb in (-262.8, -245.0):
        ey_eb = _east_branch_cy_local(ax_eb) - 1.92
        flat_quad(ax_eb, ax_eb + 3.6, ey_eb - 0.12, ey_eb + 0.12, 0.0037, faded_arrow)
        root.poly3d([(ax_eb + 3.6, ey_eb - 0.42, 0.0037), (ax_eb + 3.6, ey_eb + 0.42, 0.0037), (ax_eb + 5.0, ey_eb, 0.0037)], faded_arrow)

    # C) Bilateral Motor/Curbside-Strip Divider (`±3.75 m`) & Complete Parallel-Parking Strip Bays (`临停边带`, `±5.35..7.60 m`)!
    for shf_y in (-3.75, 3.75):
        for kd_ck in range(18):
            xa_d = -264.0 + kd_ck * 8.4
            xb_d = xa_d + 3.8
            if xb_d <= -114.0:
                ya_d = _east_branch_cy_local(xa_d) + shf_y
                yb_d = _east_branch_cy_local(xb_d) + shf_y
                root.quad((xa_d, ya_d - 0.07, 0.0035), (xb_d, yb_d - 0.07, 0.0035),
                          (xb_d, yb_d + 0.07, 0.0035), (xa_d, ya_d + 0.07, 0.0035), white_line)

    # Longitudinal outer border lines + transverse T-ticks of the north & south `临停边带` (`lx in [-253.0, -170.0]`)
    for sgn_p in (-1.0, 1.0):
        x_p0, x_p1 = -253.0, -176.2
        y_p0 = _east_branch_cy_local(x_p0) + sgn_p * 5.35
        y_p1 = _east_branch_cy_local(x_p1) + sgn_p * 5.35
        root.quad((x_p0, y_p0 - 0.06, 0.0035), (x_p1, y_p1 - 0.06, 0.0035),
                  (x_p1, y_p1 + 0.06, 0.0035), (x_p0, y_p0 + 0.06, 0.0035), white_line)
    for kp_ck in range(13):
        xp_ck = -253.0 + kp_ck * 6.4
        cy_ck = _east_branch_cy_local(xp_ck)
        flat_quad(xp_ck - 0.06, xp_ck + 0.06, cy_ck - 7.60, cy_ck - 5.35, 0.0035, white_line)
        flat_quad(xp_ck - 0.06, xp_ck + 0.06, cy_ck + 5.35, cy_ck + 7.60, 0.0035, white_line)

    # WB approach straight+left arrow (`ly = 217.7`) & outer right-turn arrow (`ly = 221.3`) before `-266.0` stop line
    flat_quad(-262.8, -259.0, 217.58, 217.82, 0.0037, faded_arrow)
    root.poly3d([(-262.8, 217.28, 0.0037), (-262.8, 218.12, 0.0037), (-264.2, 217.70, 0.0037)], faded_arrow)
    flat_quad(-262.6, -259.2, 221.18, 221.42, 0.0037, faded_arrow)
    flat_quad(-262.2, -261.9, 221.42, 222.25, 0.0037, faded_arrow)
    root.poly3d([(-262.48, 222.25, 0.0037), (-261.62, 222.25, 0.0037), (-262.05, 223.05, 0.0037)], faded_arrow)
