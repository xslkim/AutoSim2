"""BJ09 C13 `jinchan` street — Preserves `Y = -5000` 4-lane seam, upgrades Jinchan South Rd 4-way junction & west parking entrance (`BD_005 C13-JN`).

Local frame: `origin = (3500.0, -5500.0, 0.0), rotation_deg = 0.0` (`lx = X - 3500.0`, `ly = Y + 5500.0`).
BJ09 revisions:
  1. Preserves exact `Y = -5000.0` (`ly = 500.0`) 4-carriageway seam (`jc-w-aux`, `jc-w-main`, `jc-e-main`, `jc-e-aux`).
  2. Refines Jinchan South Rd (`金蝉南路`, `Y ≈ -5285`, `ly ≈ 215.4`) true 4-way junction + expanded West Happy Valley
     South Surface Parking Lot entrance apron & parking aisles (`lx in [-408, -320], ly in [208, 305]`) matching `C13-JN-R`.
  3. Replaces the stiff concrete/white-pipe central median nose at Jinchan South Rd (`修中央分隔过硬`) with a low
     `0.15 m` granite curb + full-width lush dark-green winter hedge bed right to the intersection stop lines.
  4. Adds realistic approach solid lane-guide lines, northbound straight/left/right arrows (`Audit_C13_JN` foreground),
     and ensures `covered_m2 = 0.0 m2` via Shapely `road_union_local` subtraction.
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
    faded_arrow = mat("FadedArrow", "#d2cfc5", rough=0.64, kind="paint")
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

    # 2. Continuous World-Coordinate 4-Carriageway Polylines (`Y = -5476 -> -4994`, clipped to `[-5470.0, -5000.0]`)
    w_aux_pts = [
        (3181.8, -5476.0),
        (3182.4, -5414.5),
        (3180.5, -5321.5),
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
        (3195.5, -5380.0),
        (3195.22, -5284.79),
        (3195.3, -5235.0),
        (3199.0, -5145.0),
        (3199.0, -5034.0),
        _seam_pt(3196.807, 180.44, -11.0),
        _seam_pt(3196.807, 180.44, 0.0),
        _seam_pt(3196.807, 180.44, +6.0),
    ]
    e_main_pts = [
        (3213.45, -5476.0),
        (3213.2, -5440.0),
        (3211.55, -5296.35),
        (3211.51, -5284.56),
        (3212.6, -5235.0),
        (3217.2, -5145.0),
        (3217.2, -5034.0),
        _seam_pt(3212.959, 0.29, -11.0),
        _seam_pt(3212.959, 0.29, 0.0),
        _seam_pt(3212.959, 0.29, +6.0),
    ]
    e_aux_pts = [
        (3224.2, -5476.0),
        (3224.3, -5350.0),
        (3224.58, -5284.08),
        (3225.1, -5235.0),
        (3227.9, -5145.0),
        (3227.9, -5034.0),
        _seam_pt(3226.091, 359.88, -11.0),
        _seam_pt(3226.091, 359.88, 0.0),
        _seam_pt(3226.091, 359.88, +6.0),
    ]

    poly_w_aux = _lane_world_poly(w_aux_pts, 7.2)
    poly_w_main = _lane_world_poly(w_main_pts, 11.6)
    poly_e_main = _lane_world_poly(e_main_pts, 11.2)
    poly_e_aux = _lane_world_poly(e_aux_pts, 6.6)

    # Cross-streets, 4-Way Jinchan South Rd Junction & West Happy Valley Surface Parking Lot Entrance (`BD_005 C13-JN-R`)!
    poly_north_branch = so.unary_union([
        sg.box(3227.5, -5025.0, 3385.0, -5013.0),
        sg.box(3219.5, -5024.0, 3228.0, -5014.0),
    ])

    # True 4-Way Junction at Jinchan South Rd (`金蝉南路`, `Y ≈ -5284.6`, `ly ≈ 215.4`):
    #  - East arm: Jinchan South Rd (`w33615559`, width `15.4 m`)
    #  - West arm: Happy Valley South Surface Parking Lot Wide Entrance Throat + Tour-Coach Parking Lot Apron (`C13-JN-R` left!)
    jc_south_east = _lane_world_poly([(3224.0, -5284.2), (3387.0, -5284.8), (3445.0, -5295.9)], 15.4)
    jc_south_west = _lane_world_poly([(3098.0, -5280.5), (3156.0, -5284.8), (3182.0, -5285.0)], 14.4)
    hv_parking_lot = sg.box(3095.0, -5292.0, 3168.0, -5218.0)  # Open surface tour-bus/visitor parking lot (`Z = 0`)!
    jc_south_box = sg.box(3177.2, -5294.2, 3228.6, -5275.4)
    rt_flares = so.unary_union([
        sg.Polygon([(3166.0, -5277.5), (3180.0, -5265.5), (3180.0, -5277.5)]),  # Wide NW parking exit/entry flare (`C13-JN-R`!)
        sg.Polygon([(3168.0, -5291.5), (3180.0, -5302.0), (3180.0, -5291.5)]),  # SW flare
        sg.Polygon([(3227.5, -5292.0), (3227.5, -5303.5), (3241.0, -5292.0)]),  # SE flare (`C13-JN-R` right!)
        sg.Polygon([(3227.5, -5276.5), (3227.5, -5265.5), (3241.0, -5276.5)]),  # NE flare
    ])
    mid_slips = so.unary_union([
        sg.box(3216.5, -5186.0, 3227.5, -5177.0),
        sg.box(3183.0, -5396.0, 3192.0, -5387.0),
    ])

    main_asphalt_local = _w2l_poly(so.unary_union([poly_w_main, poly_e_main, jc_south_box, jc_south_east]))
    aux_asphalt_local = _w2l_poly(
        so.unary_union([poly_w_aux, poly_e_aux, poly_north_branch, jc_south_west, hv_parking_lot, rt_flares, mid_slips]).difference(
            so.unary_union([poly_w_main, poly_e_main, jc_south_box, jc_south_east])
        )
    )
    road_union_local = so.unary_union([main_asphalt_local, aux_asphalt_local])

    root.extrude_shapely(main_asphalt_local, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(aux_asphalt_local, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)

    # Red-tinted non-motorized bike-lane pavement accent at SE corner of Jinchan South Rd (`C13-JN-R` bottom-right!)
    flat_quad(-276.6, -272.6, 182.0, 204.5, 0.0022, red_bike)

    # 3. Dividers & Softened Green-Hedge Central Median (`修中央分隔过硬`), all subtracted by `road_union_local`!
    verge_w_world = sg.Polygon(
        [(_seam_pt(3183.672, 180.52, +2.0)[0] + 3.6, -4998.0),
         (3188.2, -5034.0), (3188.2, -5145.0), (3185.6, -5235.0), (3184.8, -5285.0), (3186.0, -5472.0),
         (3189.7, -5472.0), (3189.4, -5285.0), (3189.5, -5235.0), (3193.2, -5145.0), (3193.2, -5034.0),
         (_seam_pt(3196.807, 180.44, +2.0)[0] - 5.8, -4998.0)]
    )
    verge_w_local = _w2l_poly(verge_w_world).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(verge_w_local, -0.01, 0.145, curb_granite, top_mat=verge_grass)

    for ty_p in (374.0, 392.0, 414.2, 434.0, 456.5, 474.0):
        box_xy(-310.15, -308.65, ty_p - 0.75, ty_p + 0.75, 0.14, 0.185, curb_granite)
        box_xy(-309.98, -308.82, ty_p - 0.58, ty_p + 0.58, 0.14, 0.170, median_soil)

    # Olive-green west main-to-aux fence (`C13-JN-F` right & `E14_facade` foreground!), cleanly stopped at 4-way junction!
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

    green_fence_run([(-311.2, 227.0), (-311.1, 265.0), (-307.25, 355.0), (-307.25, 466.0), (-309.5, 489.0), (-309.55, 499.6)], detailed=True)
    green_fence_run([(-311.2, 115.0), (-311.3, 204.2)], detailed=False)
    green_fence_run([(-311.1, 32.0), (-311.2, 102.0)], detailed=False)

    # B) Softened Low-Curb Central Green Median (`修中央分隔过硬`, `Z = 0.145 m` grey granite curb, NO stiff white pipe fence at nose!)
    med_world = sg.Polygon(
        [(_seam_pt(3196.807, 180.44, +2.0)[0] + 5.8, -4998.0),
         (3204.8, -5034.0), (3204.8, -5145.0), (3201.1, -5235.0), (3201.1, -5472.0),
         (3207.7, -5472.0), (3205.9, -5296.0), (3207.0, -5235.0), (3211.6, -5145.0), (3211.6, -5034.0),
         (_seam_pt(3212.959, 0.29, +2.0)[0] - 5.6, -4998.0)]
    )
    med_local = _w2l_poly(med_world).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(med_local, -0.01, 0.145, curb_granite, top_mat=median_soil)
    # Rounded low granite bullnose aprons (`Z = 0.145 m`, matching `C13-JN-R` left foreground!)
    root.cylinder((-296.3, 204.6, 0.0), (-296.3, 204.6, 0.145), 2.1, curb_granite, 14)
    root.cylinder((-296.0, 226.0, 0.0), (-296.0, 226.0, 0.145), 2.1, curb_granite, 14)

    # C) East Main-to-Service Divider Island (`Z = 0.155 m`)
    ediv_world = sg.Polygon(
        [(_seam_pt(3212.959, 0.29, +2.0)[0] + 5.6, -4998.0),
         (3222.8, -5034.0), (3222.8, -5145.0), (3218.2, -5235.0), (3217.2, -5296.0), (3219.1, -5472.0),
         (3220.9, -5472.0), (3221.3, -5296.0), (3221.8, -5235.0), (3224.6, -5145.0), (3224.6, -5034.0),
         (_seam_pt(3226.091, 359.88, +2.0)[0] - 3.3, -4998.0)]
    )
    ediv_local = _w2l_poly(ediv_world).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(ediv_local, -0.01, 0.155, curb_granite, top_mat=curb_granite)

    # 4. EastApron, Sidewalks & West Happy Valley Plaza + Parking Lot Perimeter Islands (`0.0 m2` overlap!)
    east_apron_poly = sg.box(-273.5, 30.0, -55.0, 500.0).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(east_apron_poly, -0.007, 0.150, apron, top_mat=apron)
    east_walk_poly = so.unary_union([
        sg.box(-271.2, 30.0, -264.2, 500.0),
        sg.box(-272.0, 223.4, -58.0, 228.0),
        sg.box(-272.0, 202.8, -58.0, 207.4),
    ]).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(east_walk_poly, -0.005, 0.156, curb_granite, top_mat=plaza_mid)

    plaza_poly = sg.box(-490.0, 30.0, -317.5, 500.0).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(plaza_poly, -0.01, PLAZA_Z - 0.004, curb_granite, top_mat=plaza_mid)
    # Green park lawn/tree-belt ground south of the west parking entrance (`lx in [-490, -323.5], ly in [30, 205]`)
    sw_green_poly = sg.box(-490.0, 30.0, -323.5, 205.5).difference(road_union_local.buffer(0.10))
    root.extrude_shapely(sw_green_poly, -0.005, PLAZA_Z + 0.002, curb_granite, top_mat=verge_grass)
    # Tree-island strips separating the West Parking Lot from Jinchan West Rd auxiliary bike lane (`lx in [-331, -322.8], ly in [235, 308]`)
    nw_island_poly = sg.box(-331.5, 235.5, -322.8, 312.0).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(nw_island_poly, -0.005, PLAZA_Z + 0.02, curb_granite, top_mat=verge_grass)

    # Decorative Happy Valley Main Plaza paving bands, planters & bollards (`ly in [380, 496]`)
    for ky_b in range(388, 492, 8):
        box_xy(-396.0, -322.5, float(ky_b), float(ky_b) + 4.2, PLAZA_Z - 0.003, PLAZA_Z + 0.001, plaza_lt)
    for kx_b in (-332.0, -350.0, -368.0, -384.0):
        box_xy(kx_b, kx_b + 2.2, 390.0, 488.0, PLAZA_Z - 0.002, PLAZA_Z + 0.002, plaza_warm)
    flat_quad(-321.5, -321.14, 234.0, 498.5, PLAZA_Z + 0.003, tactile_yel)
    flat_quad(-322.2, -321.84, 32.0, 201.5, PLAZA_Z + 0.003, tactile_yel)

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

    # 5. Road Wear, Crack Seals, Manhole Covers, Parking Bay Stripes & 4-Way Intersection Markings!
    road_ns = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_ns, 360.0, 468.0, (297.1, 300.8, 304.6, 280.8, 284.6), asphalt_wear, seed=81302)
    worn_tracks(road_ns, 34.0, 204.0, (301.2, 304.6, 308.0, 284.8, 288.6, 292.0), asphalt_wear, seed=81305)
    worn_tracks(road_ns, 226.0, 275.0, (301.5, 304.9, 286.4, 290.0), asphalt_wear, seed=81306)
    crack_seals(
        root,
        (
            (-303.2, 395.0, -302.9, 435.0),
            (-299.4, 438.0, -299.1, 468.0),
            (-304.8, 232.0, -305.1, 268.0),
            (-304.5, 118.0, -304.2, 178.0),
            (-287.8, 75.0, -288.2, 145.0),
        ),
        tar_seam,
        seed=81303,
    )
    for _ in range(24):
        py = rng.uniform(38.0, 466.0)
        if 176.0 <= py <= 268.0:  # Keep `Audit_C13_JN` & `Route_01` foreground free of dark rectangular patches!
            continue
        px = rng.uniform(-306.0, -296.5) if py > 350.0 else rng.uniform(-308.5, -301.0)
        box_xy(px - 0.9, px + 0.9, py - 3.0, py + 3.0, 0.0, 0.001, asphalt_patch)
    for mx, my in ((-304.2, 460.5), (-301.2, 424.0), (-314.6, 418.0), (-303.5, 248.0), (-288.5, 196.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # White coach/car parking stall lines inside Happy Valley South Surface Parking Lot (`lx in [-398, -338], ly in [234, 278]`)
    for kx_pk in range(-394, -338, 4):
        flat_quad(float(kx_pk), float(kx_pk) + 0.12, 236.0, 248.0, 0.0032, white_line)
        flat_quad(float(kx_pk), float(kx_pk) + 0.12, 262.0, 274.0, 0.0032, white_line)
    flat_quad(-394.0, -338.0, 248.0, 248.14, 0.0032, white_line)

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

    # Southern corridor (`ly in [32, 203.5]` & `[227.5, 275]`) solid approach lane dividers + dashed mid-block lines!
    for seg_y0, seg_y1 in ((32.0, 203.5), (227.5, 275.0)):
        for sx_s in (-310.2, -299.3, -293.8, -283.2):
            flat_quad(sx_s - 0.07, sx_s + 0.07, seg_y0, seg_y1, 0.0034, white_line)
        if seg_y1 < 210.0:
            # Solid white approach lane guides (`ly in [178.0, 203.5]`, directly matching `C13-JN-R` foreground!)
            for lx_ds in (-306.6, -302.9, -290.2, -286.6):
                flat_quad(lx_ds - 0.07, lx_ds + 0.07, 178.0, 203.5, 0.0035, white_line)
            d0, d1 = seg_y0, 176.0
        else:
            for lx_ds in (-306.6, -302.9, -290.2, -286.6):
                flat_quad(lx_ds - 0.07, lx_ds + 0.07, 227.5, 246.0, 0.0035, white_line)
            d0, d1 = 247.0, seg_y1
        for lx_ds in (-306.6, -302.9, -290.2, -286.6):
            n_d = int((d1 - d0) // 9.5)
            for kd in range(n_d):
                yd = d0 + 1.5 + kd * 9.5
                flat_quad(lx_ds - 0.07, lx_ds + 0.07, yd, yd + 3.8, 0.0034, white_line)

    # Northbound 4-Way Intersection Lane Arrows directly visible in `Audit_C13_JN` (`C13-JN-R.png` foreground!):
    #   - `-292.0`: Dedicated Left-Turn west into Happy Valley South Parking Lot!
    #   - `-288.4`: Straight-ahead north!
    #   - `-284.8`: Straight + Right-Turn east into Jinchan South Rd!
    for ay_nb in (192.5, 179.0):
        # Inner lane (`-292.0`): Left-turn west into parking lot (`四向交口`)
        lx_lt = -292.0
        flat_quad(lx_lt - 0.13, lx_lt + 0.13, ay_nb, ay_nb + 3.4, 0.0036, faded_arrow)
        flat_quad(lx_lt - 0.92, lx_lt - 0.13, ay_nb + 3.0, ay_nb + 3.4, 0.0036, faded_arrow)
        root.poly3d([(lx_lt - 0.92, ay_nb + 2.65, 0.0036), (lx_lt - 0.92, ay_nb + 3.75, 0.0036), (lx_lt - 1.55, ay_nb + 3.2, 0.0036)], faded_arrow)
        # Middle & outer lanes (`-288.4`, `-284.8`): Straight + outer right-turn spur
        for ax_nb in (-288.4, -284.8):
            flat_quad(ax_nb - 0.13, ax_nb + 0.13, ay_nb, ay_nb + 3.8, 0.0036, faded_arrow)
            root.poly3d([(ax_nb - 0.44, ay_nb + 3.8, 0.0036), (ax_nb + 0.44, ay_nb + 3.8, 0.0036), (ax_nb, ay_nb + 5.4, 0.0036)], faded_arrow)
        flat_quad(-284.67, -283.90, ay_nb + 2.1, ay_nb + 2.5, 0.0036, faded_arrow)
        root.poly3d([(-283.90, ay_nb + 1.8, 0.0036), (-283.90, ay_nb + 2.8, 0.0036), (-283.35, ay_nb + 2.3, 0.0036)], faded_arrow)

    # Southbound 4-Way Intersection Lane Arrows in front of `Route_01` (`[-304, 265]` -> `215`)!
    for ax_s, turn_dx in ((-308.2, -0.75), (-304.7, 0.0), (-301.1, 0.75)):
        flat_quad(ax_s - 0.13, ax_s + 0.13, 232.0, 236.2, 0.0036, faded_arrow)
        root.poly3d([(ax_s - 0.45, 232.0, 0.0036), (ax_s + 0.45, 232.0, 0.0036), (ax_s, 230.3, 0.0036)], faded_arrow)
        if abs(turn_dx) > 0.1:
            flat_quad(min(ax_s, ax_s + turn_dx), max(ax_s, ax_s + turn_dx), 233.2, 233.7, 0.0036, faded_arrow)

    # Stop lines & 4 Zebra Crosswalks at Jinchan South Rd 4-Way Junction (`ly ≈ 215.4`)!
    flat_quad(-310.3, -299.2, 226.8, 227.25, 0.0036, white_line)
    flat_quad(-293.9, -283.1, 203.4, 203.85, 0.0036, white_line)
    flat_quad(-270.6, -270.15, 215.8, 222.8, 0.0036, white_line)
    flat_quad(-324.2, -323.75, 208.5, 215.0, 0.0036, white_line)
    for x_zb in [round(-321.5 + k * 1.45, 2) for k in range(35)]:
        if (-321.8 <= x_zb <= -315.4) or (-310.2 <= x_zb <= -299.5) or (-293.6 <= x_zb <= -283.4) or (-278.8 <= x_zb <= -273.0):
            flat_quad(x_zb, x_zb + 0.65, 223.2, 226.2, 0.0035, white_line)
            flat_quad(x_zb, x_zb + 0.65, 204.2, 207.2, 0.0035, white_line)
    for kz_e in range(10):
        yz_e = 208.4 + kz_e * 1.45
        flat_quad(-269.8, -266.5, yz_e, yz_e + 0.65, 0.0035, white_line)
    for kz_w in range(9):
        yz_w = 209.0 + kz_w * 1.45
        flat_quad(-323.4, -320.2, yz_w, yz_w + 0.65, 0.0035, white_line)
    flat_quad(-265.0, -105.0, 215.42, 215.58, 0.0035, amber_line)
