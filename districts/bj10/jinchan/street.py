"""BJ10 C13 `jinchan` street — South approach 4-lane channelized widening (`左转兼掉头 + 三直行`), island noses & parking stalls.

Local frame: `origin = (3500.0, -5500.0, 0.0), rotation_deg = 0.0` (`lx = X - 3500.0`, `ly = Y + 5500.0`).
BJ10 revisions against `BD_005 C13-JN-R`:
  1. Preserves exact `Y = -5000.0` (`ly = 500.0`) 4-carriageway seam (`jc-w-aux`, `jc-w-main`, `jc-e-main`, `jc-e-aux`).
  2. Implements realistic 3-stage northbound south-approach channelization (`南进口`, `Y = -5470 -> -5296.4`, `ly = 30 -> 203.6`)
     without squeezing 4 lanes into the upstream `11.20 m` carriageway:
       - Upstream (`Y = -5470..-5365`, cut `Y = -5400` / `ly = 100`): `jc-e-main` = `11.20 m` (`X in [3207.70, 3218.90]`,
         3 lanes × `3.73 m`, 2 dashed white lane dividers), central green median = `6.04 m`, `ediv` = `1.94 m`, `jc-e-aux` = `6.60 m`.
       - Widening Taper (`Y = -5365..-5325`, `40 m` taper, cut `Y = -5345` / `ly = 155`): `jc-e-main` widens smoothly from
         `11.20 m` to `14.60 m` (`12.90 m` at `Y = -5345`, `X in [3206.60, 3219.50]`) by tapering the central median east edge
         `2.20 m` westward and shifting `ediv` + `jc-e-aux` `1.20 m` eastward, guided by diagonal dashed pocket-entry stripes.
       - Stop-Line Storage (`Y = -5325..-5296.4`, `28.6 m` bay, cut `Y = -5300` / `ly = 200`): `jc-e-main` = `14.60 m`
         (`X in [3205.50, 3220.10]`), divided by 3 solid white lines (`3209.00`, `3212.70`, `3216.40`) into 4 full-width lanes:
         `3.50 m` inner Left-Turn + U-Turn (`左转兼掉头`) + `3 × 3.70 m` Straight lanes (`三直行`), flanked by rounded median
         bullnose (`ctr 3203.25`) and rounded `ediv` bullnose (`ctr 3221.15`) + `6.60 m` red-paved `jc-e-aux` (`[3222.20, 3228.80]`).
  3. Upgrades West Happy Valley Parking Lot opening (`停车场开口和车位`): dual entry/exit throat with raised splitter island
     at `lx = -342`, structured 6 tour-coach stalls (`黄色大巴车位`) + 24 standard car stalls (`白色小客车位 + 挡车器`).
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

# Explicit BJ10 3-section cross-section specification (World ENU X intervals [x0, x1] in metres)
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
        "jc_e_aux": [3221.00, 3227.60],
    },
    "taper_Y_-5345": {
        "y_world_m": -5345.0,
        "jc_w_aux": [3177.80, 3185.00],
        "w_verge": [3185.08, 3189.52],
        "jc_w_main": [3189.60, 3201.20],
        "central_median": [3201.28, 3206.52],
        "jc_e_main": [3206.60, 3219.50],
        "jc_e_main_width_m": 12.90,
        "jc_e_main_lanes": ["内侧左转掉头展宽渐变", "直行1", "直行2", "直行3"],
        "e_divider": [3219.58, 3221.52],
        "jc_e_aux": [3221.60, 3228.20],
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
        "e_divider": [3220.18, 3222.12],
        "jc_e_aux": [3222.20, 3228.80],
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
    plaza_lt = mat("PlazaGraniteLt", "#a29e95", rough=0.75)
    plaza_mid = mat("PlazaGraniteMid", "#908c84", rough=0.78)
    plaza_warm = mat("PlazaWarmBand", "#aba08e", rough=0.74)
    apron = mat("EastApron", "#78756f", rough=0.85)
    verge_grass = mat("WinterVergeGrass", "#4c5a3d", rough=0.88)
    median_soil = mat("MedianSoil", "#3b4730", rough=0.90)
    red_bike = mat("BikeRedPavement", "#8c443c", rough=0.80, kind="asphalt")

    white_line = mat("WhiteLine", "#e6e3da", rough=0.60, kind="paint")
    amber_line = mat("AmberLine", "#d99b2e", rough=0.60, kind="paint")
    faded_arrow = mat("FadedArrow", "#dbd8ce", rough=0.62, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")
    fence_green = mat("FenceOliveGreen", "#2e4632", rough=0.42, metal=0.25, kind="paint")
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

    # 1. Subgrade base below road datum (`ly in [30.0, 500.0]`)
    box_xy(-492.0, -55.0, 30.0, 500.0, -0.36, -0.008, subgrade)

    # 2. Continuous World-Coordinate 4-Carriageway Polygons (`Y = -5476 -> -4994`, clipped to `[-5470.0, -5000.0]`)
    #    - `jc-w-aux` & `jc-w-main` preserved seamlessly;
    #    - `jc-e-main` explicitly sculpted as a variable-width polygon south of `-5275` (`11.20 m` upstream -> `14.60 m` stop line!)
    #      and exact `11.20 m` polyline north of `-5275` up to `Y = -5000.0` seam!
    w_aux_pts = [
        (3182.2, -5476.0),
        (3182.0, -5400.0),
        (3181.4, -5345.0),
        (3181.05, -5300.0),
        (3181.15, -5285.0),
        (3182.0, -5235.0),
        (3184.6, -5145.0),
        (3184.6, -5034.0),
        _seam_pt(3183.672, 180.52, -11.0),
        _seam_pt(3183.672, 180.52, 0.0),
        _seam_pt(3183.672, 180.52, +6.0),
    ]
    w_main_pts = [
        (3195.8, -5476.0),
        (3195.7, -5400.0),
        (3195.4, -5345.0),
        (3195.2, -5300.0),
        (3195.22, -5284.79),
        (3195.3, -5235.0),
        (3199.0, -5145.0),
        (3199.0, -5034.0),
        _seam_pt(3196.807, 180.44, -11.0),
        _seam_pt(3196.807, 180.44, 0.0),
        _seam_pt(3196.807, 180.44, +6.0),
    ]
    # North of Jinchan South Rd (`Y >= -5280`), `jc-e-main` is `11.20 m` wide; South of `-5295`, exact 3-stage flared polygon!
    e_main_north = _lane_world_poly([
        (3211.6, -5284.56),
        (3212.6, -5235.0),
        (3217.2, -5145.0),
        (3217.2, -5034.0),
        _seam_pt(3212.959, 0.29, -11.0),
        _seam_pt(3212.959, 0.29, 0.0),
        _seam_pt(3212.959, 0.29, +6.0),
    ], 11.2)
    e_main_south_widened = sg.Polygon([
        # West (inner) curb edge: `3207.70` upstream -> `40 m` taper (`-5365..-5325`) -> `3205.50` Left+U-turn pocket!
        (3207.75, -5476.0),
        (3207.70, -5365.0),
        (3206.60, -5345.0),
        (3205.50, -5325.0),
        (3205.50, -5294.0),
        # East (outer) curb edge: `3220.10` stop line -> `40 m` taper (`-5325..-5365`) -> `3218.90` upstream (`11.20 m` width)!
        (3220.10, -5294.0),
        (3220.10, -5325.0),
        (3219.50, -5345.0),
        (3218.90, -5365.0),
        (3218.95, -5476.0),
    ])

    # `jc-e-aux` (`6.60 m` wide): shifts smoothly `1.20 m` east along the `40 m` taper so `ediv` keeps `1.94 m` island width!
    e_aux_pts = [
        (3224.30, -5476.0),
        (3224.30, -5365.0),
        (3224.90, -5345.0),
        (3225.50, -5325.0),
        (3225.50, -5295.0),
        (3225.00, -5272.0),
        (3225.10, -5235.0),
        (3227.90, -5145.0),
        (3227.90, -5034.0),
        _seam_pt(3226.091, 359.88, -11.0),
        _seam_pt(3226.091, 359.88, 0.0),
        _seam_pt(3226.091, 359.88, +6.0),
    ]

    poly_w_aux = _lane_world_poly(w_aux_pts, 7.2)
    poly_w_main = _lane_world_poly(w_main_pts, 11.6)
    poly_e_main = so.unary_union([e_main_north, e_main_south_widened])
    poly_e_aux = _lane_world_poly(e_aux_pts, 6.6)

    poly_north_branch = so.unary_union([
        sg.box(3227.5, -5025.0, 3385.0, -5013.0),
        sg.box(3219.5, -5024.0, 3228.0, -5014.0),
    ])

    # 4-Way Junction at Jinchan South Rd (`金蝉南路`, `Y ≈ -5284.6`, `ly ≈ 215.4`) + Channelized West Parking Lot Opening!
    jc_south_east = _lane_world_poly([(3224.0, -5284.2), (3387.0, -5284.8), (3445.0, -5295.9)], 15.6)
    # West Happy Valley Parking Lot wide dual-lane entrance/exit throat (`Y in [-5293.0, -5273.6]`, `19.4 m` wide, split by raised toll island!)
    jc_south_west = sg.box(3146.0, -5293.0, 3182.0, -5273.6)
    hv_parking_lot = sg.box(3094.0, -5294.0, 3168.0, -5214.0)
    jc_south_box = sg.box(3177.2, -5294.4, 3229.6, -5275.2)
    rt_flares = so.unary_union([
        sg.Polygon([(3164.0, -5273.6), (3178.5, -5264.0), (3178.5, -5273.6)]),  # NW parking entry flare
        sg.Polygon([(3166.0, -5293.0), (3178.5, -5303.0), (3178.5, -5293.0)]),  # SW parking exit flare
        sg.Polygon([(3228.5, -5292.0), (3228.5, -5304.5), (3242.5, -5292.0)]),  # SE flare (`C13-JN-R` right!)
        sg.Polygon([(3228.0, -5276.5), (3228.0, -5265.0), (3241.5, -5276.5)]),  # NE flare
    ])
    # Subtract the raised west parking splitter island (`X in [3150.0, 3166.5], Y in [-5284.9, -5281.7]`) from parking throat asphalt!
    west_gate_island_w = sg.box(3150.0, -5284.9, 3166.5, -5281.7)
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

    # Red-tinted non-motorized bike-lane pavement along widened SE `jc-e-aux` (`lx in [-277.8, -271.3], ly in [176, 204.5]`, `C13-JN-R` right!)
    flat_quad(-277.75, -271.35, 176.0, 204.4, 0.0022, red_bike)

    # 3. Dividers, Tapered Central Green Median & Rounded Island Noses (`同步改展宽、岛头`), `0.0 m2` overlap!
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
    green_fence_run([(-311.4, 115.0), (-311.6, 204.2)], detailed=False)
    green_fence_run([(-311.2, 32.0), (-311.4, 102.0)], detailed=False)

    # B) Tapered Central Green Median (`6.04 m` upstream -> `4.34 m` along Left+U-turn pocket `Y in [-5325, -5295.4]`)!
    med_world = sg.Polygon(
        [(_seam_pt(3196.807, 180.44, +2.0)[0] + 5.8, -4998.0),
         (3204.8, -5034.0), (3204.8, -5145.0), (3201.1, -5235.0), (3201.05, -5300.0), (3201.55, -5472.0),
         (3207.65, -5472.0), (3207.62, -5365.0), (3206.52, -5345.0), (3205.42, -5325.0), (3205.42, -5295.5),
         (3205.9, -5274.0), (3207.0, -5235.0), (3211.6, -5145.0), (3211.6, -5034.0),
         (_seam_pt(3212.959, 0.29, +2.0)[0] - 5.6, -4998.0)]
    )
    med_local = _w2l_poly(med_world).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(med_local, -0.01, 0.145, curb_granite, top_mat=median_soil)
    # Rounded granite bullnose terminals (`岛头`): south nose shifted to `X = 3203.25` (`lx = -296.75, ly = 204.5`, radius `2.05 m`, clear of `3205.5` Left+U-turn lane!)
    root.cylinder((-296.75, 204.5, 0.0), (-296.75, 204.5, 0.145), 2.05, curb_granite, 16)
    root.cylinder((-296.00, 226.2, 0.0), (-296.00, 226.2, 0.145), 2.05, curb_granite, 16)

    # C) Shifted East Main-to-Service Divider Island (`ediv`, `X in [3218.98, 3220.92]` upstream -> `[3220.18, 3222.12]` at stop line!)
    ediv_world = sg.Polygon(
        [(_seam_pt(3212.959, 0.29, +2.0)[0] + 5.6, -4998.0),
         (3222.8, -5034.0), (3222.8, -5145.0), (3218.2, -5235.0), (3218.5, -5274.0),
         (3220.18, -5297.2), (3220.18, -5325.0), (3219.58, -5345.0), (3218.98, -5365.0), (3218.98, -5472.0),
         (3220.92, -5472.0), (3220.92, -5365.0), (3221.52, -5345.0), (3222.12, -5325.0), (3222.12, -5297.2),
         (3221.6, -5274.0), (3221.8, -5235.0), (3224.6, -5145.0), (3224.6, -5034.0),
         (_seam_pt(3226.091, 359.88, +2.0)[0] - 3.3, -4998.0)]
    )
    ediv_local = _w2l_poly(ediv_world).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(ediv_local, -0.01, 0.155, curb_granite, top_mat=curb_granite)
    # Rounded south bullnose on East Main-to-Aux Divider (`lx = -278.85, ly = 202.8`, carrying the streetlamp & trash bin in `C13-JN-R` right!)
    root.cylinder((-278.85, 202.8, 0.0), (-278.85, 202.8, 0.155), 0.90, curb_granite, 12)

    # Raised West Parking Gate Splitter Island (`lx in [-350.0, -333.5], ly in [215.1, 218.3]`)
    west_island_local = _w2l_poly(west_gate_island_w)
    root.extrude_shapely(west_island_local, -0.01, 0.165, curb_warm, top_mat=plaza_lt)
    root.cylinder((-333.5, 216.7, 0.0), (-333.5, 216.7, 0.165), 1.55, curb_warm, 14)

    # 4. EastApron, Sidewalks (shifted `1.2 m` east south of `-5295` to accommodate the 4-lane widening!) & West Plaza
    east_apron_poly = sg.box(-273.5, 30.0, -55.0, 500.0).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(east_apron_poly, -0.007, 0.150, apron, top_mat=apron)
    east_walk_poly = so.unary_union([
        sg.box(-271.2, 226.0, -264.0, 500.0),
        sg.box(-271.0, 30.0, -263.2, 202.5),
        sg.box(-271.5, 223.4, -58.0, 228.0),
        sg.box(-271.5, 201.5, -58.0, 206.8),
    ]).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(east_walk_poly, -0.005, 0.156, curb_granite, top_mat=plaza_mid)

    plaza_poly = sg.box(-490.0, 30.0, -317.5, 500.0).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(plaza_poly, -0.01, PLAZA_Z - 0.004, curb_granite, top_mat=plaza_mid)
    sw_green_poly = sg.box(-490.0, 30.0, -323.5, 204.5).difference(road_union_local.buffer(0.10))
    root.extrude_shapely(sw_green_poly, -0.005, PLAZA_Z + 0.002, curb_granite, top_mat=verge_grass)
    nw_island_poly = sg.box(-332.0, 236.5, -323.0, 314.0).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(nw_island_poly, -0.005, PLAZA_Z + 0.02, curb_granite, top_mat=verge_grass)

    for ky_b in range(388, 492, 8):
        box_xy(-396.0, -322.5, float(ky_b), float(ky_b) + 4.2, PLAZA_Z - 0.003, PLAZA_Z + 0.001, plaza_lt)
    for kx_b in (-332.0, -350.0, -368.0, -384.0):
        box_xy(kx_b, kx_b + 2.2, 390.0, 488.0, PLAZA_Z - 0.002, PLAZA_Z + 0.002, plaza_warm)
    flat_quad(-321.5, -321.14, 235.5, 498.5, PLAZA_Z + 0.003, tactile_yel)
    flat_quad(-322.4, -322.04, 32.0, 200.5, PLAZA_Z + 0.003, tactile_yel)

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

    # 5. Road Wear, Cracks, Manholes, Structured Coach/Car Parking Stalls (`车位`) & Channelized South-Approach Markings!
    road_ns = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_ns, 360.0, 468.0, (297.1, 300.8, 304.6, 280.8, 284.6), asphalt_wear, seed=81302)
    worn_tracks(road_ns, 34.0, 172.0, (301.2, 304.6, 308.0, 283.2, 286.9, 290.5), asphalt_wear, seed=81305)
    worn_tracks(road_ns, 173.0, 203.0, (281.8, 285.5, 289.2, 292.8), asphalt_wear, seed=81308)
    worn_tracks(road_ns, 226.0, 275.0, (301.5, 304.9, 286.4, 290.0), asphalt_wear, seed=81306)
    crack_seals(
        root,
        (
            (-303.2, 395.0, -302.9, 435.0),
            (-299.4, 438.0, -299.1, 468.0),
            (-304.8, 232.0, -305.1, 268.0),
            (-304.5, 118.0, -304.2, 178.0),
            (-286.5, 75.0, -286.9, 145.0),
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
    for mx, my in ((-304.2, 460.5), (-301.2, 424.0), (-314.6, 418.0), (-303.5, 248.0), (-288.5, 196.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Structured West Happy Valley Surface Parking Lot Bays (`停车场开口和车位`):
    # A) Dual entrance/exit lane markings & directional arrows in the west parking mouth (`lx in [-354, -324]`)
    flat_quad(-332.0, -324.4, 216.55, 216.85, 0.0035, amber_line)
    # Exit arrow (eastbound, `ly = 211.8`) & Entry arrow (westbound, `ly = 221.6`)
    flat_quad(-331.5, -327.8, 211.68, 211.94, 0.0035, faded_arrow)
    root.poly3d([(-327.8, 211.35, 0.0035), (-327.8, 212.27, 0.0035), (-326.3, 211.81, 0.0035)], faded_arrow)
    flat_quad(-331.5, -327.8, 221.48, 221.74, 0.0035, faded_arrow)
    root.poly3d([(-331.5, 221.15, 0.0035), (-331.5, 222.07, 0.0035), (-333.0, 221.61, 0.0035)], faded_arrow)
    # B) 6 Yellow Tour-Coach Stalls (`3.8 m x 12.5 m`) along south-west bay (`lx in [-396, -372.8], ly in [208, 221]`)
    for kb_c in range(7):
        xb_c = -396.0 + kb_c * 3.8
        flat_quad(xb_c, xb_c + 0.14, 208.5, 221.0, 0.0033, amber_line)
    flat_quad(-396.0, -373.2, 208.5, 208.64, 0.0033, amber_line)
    # C) 24 Standard Visitor Car Parking Stalls (`2.6 m x 5.2 m`, two double-loaded rows) + Yellow Wheel Stops (`挡车器`)!
    for row_y0, row_y1, stop_y in ((237.0, 242.2, 241.5), (242.4, 247.6, 243.1), (263.0, 268.2, 267.5), (268.4, 273.6, 269.1)):
        for ks_p in range(13):
            xs_p = -396.0 + ks_p * 2.7
            flat_quad(xs_p, xs_p + 0.12, row_y0, row_y1, 0.0033, white_line)
            if ks_p < 12:
                box_xy(xs_p + 0.55, xs_p + 2.15, stop_y - 0.09, stop_y + 0.09, 0.0, 0.095, tactile_yel)
    flat_quad(-396.0, -363.6, 242.25, 242.38, 0.0033, white_line)
    flat_quad(-396.0, -363.6, 268.25, 268.38, 0.0033, white_line)

    # Middle Happy Valley zone lane markings (`ly in [355, 466]`) + North seam markings (`ly in [489, 499.9]`)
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

    # 6. BJ10 Channelized South Approach Markings (`上游 -> 展宽段 -> 停止线`, `虚实线与左转兼掉头+三直行箭头`)!
    # A) West southbound carriageway (`jc-w-main`) south & north of Jinchan South Rd + Northbound north departure (`ly in [227.5, 275]`)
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

    # B) Northbound South Approach (`jc-e-main`, `ly = 32.0 -> 203.6`):
    #    1) Outer solid curb edge stripes following exact 3-stage widening polygon (`11.20 m -> 14.60 m`)!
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

    # Left & right edge white lines along Upstream (`32..135`), Taper (`135..175`), and Storage (`175..203.6`)
    _line_seg(-292.10, 32.0, -292.10, 135.0, 0.07, white_line)
    _line_seg(-292.10, 135.0, -294.30, 175.0, 0.07, white_line)
    _line_seg(-294.30, 175.0, -294.30, 203.6, 0.07, white_line)

    _line_seg(-281.30, 32.0, -281.30, 135.0, 0.07, white_line)
    _line_seg(-281.30, 135.0, -280.10, 175.0, 0.07, white_line)
    _line_seg(-280.10, 175.0, -280.10, 203.6, 0.07, white_line)

    #    2) Upstream (`ly = 32..135`, `11.20 m` wide): 2 dashed white lane lines dividing 3 standard `3.73 m` lanes!
    _line_seg(-288.57, 32.0, -288.57, 135.0, 0.07, white_line, dashed=True)
    _line_seg(-284.83, 32.0, -284.83, 135.0, 0.07, white_line, dashed=True)

    #    3) Taper (`ly = 135..175`, `11.20 m -> 14.60 m`): dashed transition guides + diagonal dashed pocket-opening line!
    _line_seg(-292.10, 135.0, -291.00, 175.0, 0.07, white_line, dashed=True)  # Opens inner Left+U-turn pocket bay!
    _line_seg(-288.57, 135.0, -287.30, 175.0, 0.07, white_line, dashed=True)  # Shifts Straight-1 / Straight-2 divider
    _line_seg(-284.83, 135.0, -283.60, 175.0, 0.07, white_line, dashed=True)  # Shifts Straight-2 / Straight-3 divider

    #    4) Stop-Line 4-Lane Storage (`ly = 175.0..203.6`, `14.60 m` wide): 3 crisp SOLID white lane guide lines (`实线导向车道线`)!
    for lx_sol in (-291.00, -287.30, -283.60):
        flat_quad(lx_sol - 0.075, lx_sol + 0.075, 175.0, 203.6, 0.0036, white_line)

    #    5) Northbound 4-Lane Arrows (`内侧第1道: 左转兼掉头` + `第2/3/4道: 三直行`, matching `BD_005 C13-JN-R`!):
    for ay_nb in (191.5, 177.5):
        # Lane 1 (`lx = -292.70`, width `3.50 m`): Left-Turn + U-Turn combined arrow (`左转兼掉头`)!
        c1 = -292.65
        # Main stem
        flat_quad(c1 - 0.12, c1 + 0.12, ay_nb, ay_nb + 4.2, 0.0037, faded_arrow)
        # Upper Left-Turn branch (`pointing West -X`)
        flat_quad(c1 - 0.88, c1 - 0.12, ay_nb + 3.65, ay_nb + 4.05, 0.0037, faded_arrow)
        root.poly3d([(c1 - 0.88, ay_nb + 3.32, 0.0037), (c1 - 0.88, ay_nb + 4.38, 0.0037), (c1 - 1.42, ay_nb + 3.85, 0.0037)], faded_arrow)
        # Mid U-Turn hook (`arching West then pointing South -Y` — unmistakable `掉头` hook!)
        flat_quad(c1 - 0.92, c1 - 0.12, ay_nb + 2.25, ay_nb + 2.60, 0.0037, faded_arrow)
        flat_quad(c1 - 1.04, c1 - 0.80, ay_nb + 1.15, ay_nb + 2.55, 0.0037, faded_arrow)
        root.poly3d([(c1 - 1.34, ay_nb + 1.15, 0.0037), (c1 - 0.50, ay_nb + 1.15, 0.0037), (c1 - 0.92, ay_nb + 0.35, 0.0037)], faded_arrow)

        # Lanes 2, 3, 4 (`lx = -289.15, -285.45, -281.85`, each `3.70 m` wide): THREE Straight-Ahead Arrows (`加三直行`)!
        for ax_st in (-289.15, -285.45, -281.85):
            flat_quad(ax_st - 0.13, ax_st + 0.13, ay_nb, ay_nb + 3.9, 0.0037, faded_arrow)
            root.poly3d([(ax_st - 0.44, ay_nb + 3.9, 0.0037), (ax_st + 0.44, ay_nb + 3.9, 0.0037), (ax_st, ay_nb + 5.5, 0.0037)], faded_arrow)

    # Upstream Straight-Ahead Arrow in `jc-e-main` (`ly = 152.0` & `116.0`) showing smooth transition from 3-lane upstream
    for ax_up in (-290.3, -286.7, -283.1):
        flat_quad(ax_up - 0.13, ax_up + 0.13, 118.0, 121.8, 0.0036, faded_arrow)
        root.poly3d([(ax_up - 0.42, 121.8, 0.0036), (ax_up + 0.42, 121.8, 0.0036), (ax_up, 123.3, 0.0036)], faded_arrow)

    # Southbound 4-Way Intersection Lane Arrows in front of `Route_01` (`[-304, 265]` -> `215`)
    for ax_s, turn_dx in ((-308.2, -0.75), (-304.7, 0.0), (-301.1, 0.75)):
        flat_quad(ax_s - 0.13, ax_s + 0.13, 232.0, 236.2, 0.0036, faded_arrow)
        root.poly3d([(ax_s - 0.45, 232.0, 0.0036), (ax_s + 0.45, 232.0, 0.0036), (ax_s, 230.3, 0.0036)], faded_arrow)
        if abs(turn_dx) > 0.1:
            flat_quad(min(ax_s, ax_s + turn_dx), max(ax_s, ax_s + turn_dx), 233.2, 233.7, 0.0036, faded_arrow)

    # Stop lines & 4 Zebra Crosswalks at Jinchan South Rd 4-Way Junction (`ly ≈ 215.4`, widened northbound stop line `[-294.4, -280.0]`)!
    flat_quad(-310.3, -299.2, 226.8, 227.25, 0.0036, white_line)
    flat_quad(-294.4, -280.0, 203.4, 203.85, 0.0036, white_line)  # Full 14.4 m 4-lane northbound stop line!
    flat_quad(-270.0, -269.55, 215.8, 222.8, 0.0036, white_line)
    flat_quad(-324.4, -323.95, 208.0, 215.2, 0.0036, white_line)  # West parking exit stop line!
    for x_zb in [round(-321.6 + k * 1.45, 2) for k in range(36)]:
        if (-321.8 <= x_zb <= -315.4) or (-310.2 <= x_zb <= -299.5) or (-294.4 <= x_zb <= -280.2) or (-277.6 <= x_zb <= -271.5):
            flat_quad(x_zb, x_zb + 0.65, 223.2, 226.2, 0.0035, white_line)
            flat_quad(x_zb, x_zb + 0.65, 204.2, 207.2, 0.0035, white_line)
    for kz_e in range(10):
        yz_e = 208.2 + kz_e * 1.45
        flat_quad(-269.2, -265.9, yz_e, yz_e + 0.65, 0.0035, white_line)
    for kz_w in range(11):
        yz_w = 208.4 + kz_w * 1.55
        if not (215.2 <= yz_w <= 217.8):
            flat_quad(-323.6, -320.4, yz_w, yz_w + 0.68, 0.0035, white_line)
    flat_quad(-264.5, -105.0, 215.42, 215.58, 0.0035, amber_line)
