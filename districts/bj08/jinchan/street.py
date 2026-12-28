"""BJ08 C13 `jinchan` street extension — Exact `Y = -5000` 4-lane seam alignment & southern extension to `Y = -5470`.

Preserves `PLAZA_Z = 0.16` and `build_street(ir, root)` for `districts/beijing/jinchan/build.py`
(`origin = (3500.0, -5500.0, 0.0), rotation_deg = 0.0`, so `lx = X - 3500.0`, `ly = Y + 5500.0`).

Key BJ08 upgrades:
  1. Fixes the BJ07 north boundary shortfall (`Y = -5000.15`) and lateral offset by smoothly tapering the 4
     Jinchan West Rd carriageways north of `Y = -5034` (`ly = 466`) onto the exact `configs/beijing_bj08.json`
     seam rays at `Y = -5000.000` (`ly = 500.000`):
       - `jc-w-aux`:  `X = 3183.672`, bearing `180.52 deg`, width `7.2 m` (`w1058131092`)
       - `jc-w-main`: `X = 3196.807`, bearing `180.44 deg`, width `11.6 m` (`w1058131090`)
       - `jc-e-main`: `X = 3212.959`, bearing `0.29 deg`,   width `11.2 m` (`w173183461`)
       - `jc-e-aux`:  `X = 3226.091`, bearing `359.88 deg`, width `6.6 m` (`w173183460`)
     Extended past `Y = -5000` and clipped cleanly at `Y = -5000.000` (`ly = 500.000`).
  2. Preserves the Happy Valley plaza & under-overpass driving cross-section around `E14_axis` & `E14_facade`.
  3. Extends all 4 carriageways south across the signalized Jinchan South Rd (`金蝉南路`, `Y ≈ -5284.6`, `ly ≈ 215.4`)
     junction (`w33615559`, `w1052210011`, `w1052210052`, `w937424120`) to `Y = -5470.0` (`ly = 30.0`) along
     `w1052210009` & `w1052210053`, with separate branch throats, right-turn corner flares, 4 pedestrian zebra
     crosswalks, tactile ramps, and clean median/roadside guardrail end-terminals (`护栏收头`).
  4. Subtracts the full Shapely `road_union` from all plaza/apron surfaces (`covered_m2 = 0.0 m2`).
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

# Exact BJ08 shared north-seam specification at Y = -5000.0
NORTH_SEAM_LANES = (
    ("jc-w-aux", 3183.672, 180.52, 7.2),
    ("jc-w-main", 3196.807, 180.44, 11.6),
    ("jc-e-main", 3212.959, 0.29, 11.2),
    ("jc-e-aux", 3226.091, 359.88, 6.6),
)


def _w2l_poly(poly_world):
    """Clip world polygon to C13 active corridor bounds `[3002, -5470, 3998, -5000]` and translate to local."""
    clipped = poly_world.intersection(sg.box(3002.0, -5470.0, 3998.0, -5000.0))
    return sa.translate(clipped, xoff=-_OX, yoff=-_OY)


def _seam_pt(cx_5000: float, bearing_deg: float, dy_from_5000: float) -> tuple[float, float]:
    """Point along the exact seam ray at `Y = -5000.0 + dy_from_5000`."""
    rad = math.radians(bearing_deg)
    # Unit vector is (sin(rad), cos(rad)); parameter t along unit vector for delta_Y = dy_from_5000 is dy / cos(rad)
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

    curb_granite = mat("CurbGranite", "#949189", rough=0.76)
    curb_warm = mat("CurbWarmStone", "#a69e8e", rough=0.74)
    plaza_lt = mat("PlazaGraniteLt", "#a29e95", rough=0.75)
    plaza_mid = mat("PlazaGraniteMid", "#908c84", rough=0.78)
    plaza_warm = mat("PlazaWarmBand", "#aba08e", rough=0.74)
    apron = mat("EastApron", "#78756f", rough=0.85)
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

    # 1. Subgrade base below road datum (`Y in [-5470, -5000]`, i.e. `ly in [30.0, 500.0]`)
    box_xy(-492.0, -55.0, 30.0, 500.0, -0.36, -0.008, subgrade)

    # 2. Continuous World-Coordinate Road Polylines (`Y = -5475 -> -4995`, clipped cleanly to `[-5470.0, -5000.0]`)
    #    - South (`Y = -5470 -> -5235`): matches OSM `w937424121`, `w1052210009`, `w1052210053`, `w173183460` & BJ08 `paths`!
    #    - Mid (`Y = -5145 -> -5034`, `ly in [355, 466]`): preserves exact BJ07 plaza & E14 camera cross-section!
    #    - North (`Y = -5011 -> -5000`, `ly in [489, 500]`): matches exact BJ08 4-port seam centers, widths & bearings!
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

    # Cross-streets & junction throats:
    # A) Northern east residential branch mouth (`Y in [-5025, -5013]`, `ly in [475, 487]` — preserved from BJ07!)
    poly_north_branch = so.unary_union([
        sg.box(3227.5, -5025.0, 3385.0, -5013.0),
        sg.box(3219.5, -5024.0, 3228.0, -5014.0),
    ])

    # B) Jinchan South Rd (`金蝉南路`) signalized 4-arm junction at `Y ≈ -5284.6` (`ly ≈ 215.4`):
    #    - `w1052210011` + `w1052210052` central & main-to-aux intersection table (`X in [3177.5, 3228.2], Y in [-5293.0, -5276.2]`)
    #    - `w33615559` Jinchan South Rd east arm (`X in [3224.0, 3435.0], Y in [-5291.6, -5277.4]`, width `14.2 m`)
    #    - `w937424120` west Happy Valley south service road (`X in [3128.0, 3181.5], Y in [-5289.8, -5279.8]`, width `10.0 m`)
    #    - 4 dedicated right-turn corner flares (`右转`) for smooth turning radii!
    jc_south_east = _lane_world_poly([(3224.0, -5284.2), (3387.0, -5284.8), (3435.0, -5295.9)], 14.2)
    jc_south_west = _lane_world_poly([(3128.0, -5280.0), (3165.3, -5284.9), (3182.0, -5285.0)], 10.0)
    jc_south_box = sg.box(3177.5, -5293.0, 3228.2, -5276.2)
    # Right-turn chamfer flares at all 4 corners of Jinchan South Rd intersection
    rt_flares = so.unary_union([
        sg.Polygon([(3170.0, -5280.0), (3180.0, -5270.0), (3180.0, -5280.0)]),  # NW southbound-to-west right turn
        sg.Polygon([(3170.0, -5290.0), (3180.0, -5299.5), (3180.0, -5290.0)]),  # SW eastbound-to-south right turn
        sg.Polygon([(3227.5, -5291.5), (3227.5, -5301.0), (3238.5, -5291.5)]),  # SE northbound-to-east right turn
        sg.Polygon([(3227.5, -5277.2), (3227.5, -5268.0), (3238.5, -5277.2)]),  # NE westbound-to-north right turn
    ])
    # Mid-south main-to-service slip openings (`Y ≈ -5182` & `Y ≈ -5395`)
    mid_slips = so.unary_union([
        sg.box(3216.5, -5186.0, 3227.5, -5177.0),
        sg.box(3183.0, -5396.0, 3192.0, -5387.0),
    ])

    main_asphalt_local = _w2l_poly(so.unary_union([poly_w_main, poly_e_main, jc_south_box, jc_south_east]))
    aux_asphalt_local = _w2l_poly(
        so.unary_union([poly_w_aux, poly_e_aux, poly_north_branch, jc_south_west, rt_flares, mid_slips]).difference(
            so.unary_union([poly_w_main, poly_e_main, jc_south_box, jc_south_east])
        )
    )
    road_union_local = so.unary_union([main_asphalt_local, aux_asphalt_local])

    root.extrude_shapely(main_asphalt_local, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(aux_asphalt_local, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)

    # 3. Dividers, Central Median & Guardrail End-Terminals (`护栏收头`), all subtracted by `road_union_local`!
    # A) West Grass Verge (`between jc-w-aux and jc-w-main`) from `ly = 30.0` to `500.0`, interrupted at Jinchan South Rd `[206.5, 224.2]` & slip `[104, 113]`!
    verge_w_world = sg.Polygon(
        [(_seam_pt(3183.672, 180.52, +2.0)[0] + 3.6, -4998.0),
         (3188.2, -5034.0), (3188.2, -5145.0), (3185.6, -5235.0), (3184.8, -5285.0), (3186.0, -5472.0),
         (3189.7, -5472.0), (3189.4, -5285.0), (3189.5, -5235.0), (3193.2, -5145.0), (3193.2, -5034.0),
         (_seam_pt(3196.807, 180.44, +2.0)[0] - 5.8, -4998.0)]
    )
    verge_w_local = _w2l_poly(verge_w_world).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(verge_w_local, -0.01, 0.160, curb_granite, top_mat=verge_grass)

    # Dedicated stone tree-pit surrounds inside the west verge
    for ty_p in (374.0, 392.0, 414.2, 434.0, 456.5, 474.0):
        box_xy(-310.15, -308.65, ty_p - 0.75, ty_p + 0.75, 0.15, 0.19, curb_granite)
        box_xy(-309.98, -308.82, ty_p - 0.58, ty_p + 0.58, 0.15, 0.175, median_soil)

    # Olive-green roadside fence (`护栏收头` cleanly stopped with terminal end-posts & sloped end-rails at Jinchan South Rd & slips!)
    def green_fence_run(pts_xy: list[tuple[float, float]], detailed: bool = False) -> None:
        for (x_a, y_a), (x_b, y_b) in zip(pts_xy, pts_xy[1:]):
            seg_len = math.hypot(x_b - x_a, y_b - y_a)
            n_b = max(1, int(seg_len // 2.8))
            for bi in range(n_b + 1):
                u = bi / n_b
                px = x_a + (x_b - x_a) * u
                py = y_a + (y_b - y_a) * u
                is_end = (bi == 0 and (x_a, y_a) == pts_xy[0]) or (bi == n_b and (x_b, y_b) == pts_xy[-1])
                # End-terminal post (`护栏收头`) is thicker with rounded top cap
                pw = 0.09 if is_end else 0.05
                box_xy(px - pw, px + pw, py - pw, py + pw, 0.15, 1.20 if is_end else 1.16, fence_green)
                if bi < n_b:
                    u1 = (bi + 1) / n_b
                    qx = x_a + (x_b - x_a) * u1
                    qy = y_a + (y_b - y_a) * u1
                    # Taper top rail down slightly on terminal end bay (`护栏收头`)
                    z_hi_0 = 0.88 if (bi == 0 and (x_a, y_a) == pts_xy[0]) else 1.12
                    z_hi_1 = 0.88 if (bi == n_b - 1 and (x_b, y_b) == pts_xy[-1]) else 1.12
                    root.beam((px, py, z_hi_0), (qx, qy, z_hi_1), 0.045, 0.045, fence_green)
                    root.beam((px, py, 0.30), (qx, qy, 0.30), 0.04, 0.04, fence_green)
                    if not (bi == 0 or bi == n_b - 1):
                        root.beam((px, py, 0.94), (qx, qy, 0.94), 0.035, 0.035, fence_green)
                    n_pk = 9 if (detailed and 395.0 <= py <= 485.0) else 3
                    for pk in range(1, n_pk):
                        v = pk / n_pk
                        kx, ky = px + (qx - px) * v, py + (qy - py) * v
                        box_xy(kx - 0.015, kx + 0.015, ky - 0.015, ky + 0.015, 0.30, min(z_hi_0, z_hi_1) - 0.02, fence_green)

    # North & Mid fence run (`ly = 225.8 -> 499.6`, terminating cleanly at Jinchan South Rd north crosswalk!)
    green_fence_run([(-311.2, 226.2), (-311.1, 265.0), (-307.25, 355.0), (-307.25, 466.0), (-309.5, 489.0), (-309.55, 499.6)], detailed=True)
    # South of Jinchan South Rd fence run (`ly = 115.0 -> 205.2` and `32.0 -> 102.0`, terminating at crosswalk & slip!)
    green_fence_run([(-311.2, 115.0), (-311.3, 205.0)], detailed=False)
    green_fence_run([(-311.1, 32.0), (-311.2, 102.0)], detailed=False)

    # B) Central Wide Median (`between jc-w-main and jc-e-main`) split cleanly at Jinchan South Rd (`Y in [-5293.0, -5276.2]`, `ly in [207.0, 223.8]`)!
    med_world = sg.Polygon(
        [(_seam_pt(3196.807, 180.44, +2.0)[0] + 5.8, -4998.0),
         (3204.8, -5034.0), (3204.8, -5145.0), (3201.1, -5235.0), (3201.1, -5472.0),
         (3207.7, -5472.0), (3205.9, -5296.0), (3207.0, -5235.0), (3211.6, -5145.0), (3211.6, -5034.0),
         (_seam_pt(3212.959, 0.29, +2.0)[0] - 5.6, -4998.0)]
    )
    med_local = _w2l_poly(med_world).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(med_local, -0.01, 0.200, curb_granite, top_mat=median_soil)

    # Central Median Guardrail End-Terminals & Hazard Nose Bollards (`护栏收头`) at Jinchan South Rd (`ly = 224.8` & `ly = 205.8`)!
    for ny_nose, dir_s in ((224.8, 1.0), (205.8, -1.0)):
        nx_c = -296.2 if dir_s > 0 else -296.5
        box_xy(nx_c - 1.7, nx_c + 1.7, ny_nose - 0.5, ny_nose + 0.5, 0.0, 0.24, curb_warm)
        # Yellow-and-black reflective impact bollard + tapered white terminal guardrail (`6.0 m` transition)
        root.cylinder((nx_c, ny_nose, 0.24), (nx_c, ny_nose, 1.02), 0.12, amber_line, 12)
        for kg in range(4):
            y_g0 = ny_nose + dir_s * (0.6 + kg * 1.6)
            y_g1 = y_g0 + dir_s * 1.6
            z_g0 = 0.68 if kg == 0 else 0.96
            root.cylinder((nx_c, y_g0, 0.20), (nx_c, y_g0, z_g0 + 0.06), 0.04, fence_white, 8)
            root.beam((nx_c, y_g0, z_g0), (nx_c, y_g1, 0.96), 0.05, 0.05, fence_white)
            root.beam((nx_c, y_g0, 0.42), (nx_c, y_g1, 0.42), 0.04, 0.04, fence_white)

    # C) East Main-to-Service Divider Island (`between jc-e-main and jc-e-aux`), automatically opened at all junctions & slips!
    ediv_world = sg.Polygon(
        [(_seam_pt(3212.959, 0.29, +2.0)[0] + 5.6, -4998.0),
         (3222.8, -5034.0), (3222.8, -5145.0), (3218.2, -5235.0), (3217.2, -5296.0), (3219.1, -5472.0),
         (3220.9, -5472.0), (3221.3, -5296.0), (3221.8, -5235.0), (3224.6, -5145.0), (3224.6, -5034.0),
         (_seam_pt(3226.091, 359.88, +2.0)[0] - 3.3, -4998.0)]
    )
    ediv_local = _w2l_poly(ediv_world).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(ediv_local, -0.01, 0.175, curb_granite, top_mat=curb_granite)

    # 4. EastApron & West Happy Valley Plaza + South Park Sidewalk, all cut cleanly by `road_union_local` (`0.0 m2` overlap!)
    east_apron_poly = sg.box(-273.5, 30.0, -60.0, 500.0).difference(road_union_local.buffer(0.08))
    root.extrude_shapely(east_apron_poly, -0.007, 0.150, apron, top_mat=apron)
    # East pedestrian sidewalk strip along `jc-e-aux` & along `Jinchan South Rd` (`ly in [202, 229]`)
    east_walk_poly = so.unary_union([
        sg.box(-271.0, 30.0, -264.5, 500.0),
        sg.box(-272.0, 222.8, -75.0, 227.2),
        sg.box(-272.0, 203.6, -75.0, 208.0),
    ]).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(east_walk_poly, -0.005, 0.156, curb_granite, top_mat=plaza_mid)

    plaza_poly = sg.box(-490.0, 30.0, -317.5, 500.0).difference(road_union_local.buffer(0.06))
    root.extrude_shapely(plaza_poly, -0.01, PLAZA_Z - 0.004, curb_granite, top_mat=plaza_mid)

    # Decorative Happy Valley Plaza paving bands, tactile strip, raised planter islands (`分层绿带`) & bollards (`ly in [380, 496]`)
    for ky_b in range(388, 492, 8):
        box_xy(-396.0, -322.5, float(ky_b), float(ky_b) + 4.2, PLAZA_Z - 0.003, PLAZA_Z + 0.001, plaza_lt)
    for kx_b in (-332.0, -350.0, -368.0, -384.0):
        box_xy(kx_b, kx_b + 2.2, 390.0, 488.0, PLAZA_Z - 0.002, PLAZA_Z + 0.002, plaza_warm)
    flat_quad(-321.5, -321.14, 228.0, 498.5, PLAZA_Z + 0.003, tactile_yel)
    flat_quad(-322.2, -321.84, 32.0, 203.0, PLAZA_Z + 0.003, tactile_yel)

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

    # 5. Road Wear, Crack Seals, Manhole Covers & Complete North-to-South Markings (`ly in [30, 500]`)
    road_ns = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_ns, 360.0, 468.0, (297.1, 300.8, 304.6, 280.8, 284.6), asphalt_wear, seed=81302)
    worn_tracks(road_ns, 34.0, 206.0, (301.2, 304.6, 308.0, 284.8, 288.6), asphalt_wear, seed=81305)
    worn_tracks(road_ns, 225.0, 275.0, (301.5, 304.9, 286.4, 290.0), asphalt_wear, seed=81306)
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
    for _ in range(28):
        py = rng.uniform(38.0, 466.0)
        if 206.0 <= py <= 226.0:
            continue
        px = rng.uniform(-306.0, -296.5) if py > 350.0 else rng.uniform(-308.5, -301.0)
        box_xy(px - 0.9, px + 0.9, py - 3.2, py + 3.2, 0.0, 0.001, asphalt_patch)
    for mx, my in ((-304.2, 460.5), (-301.2, 424.0), (-314.6, 418.0), (-303.5, 248.0), (-305.5, 182.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Middle Happy Valley zone lane markings (`ly in [355, 466]`) + Northern tapered seam markings (`ly in [488, 499.8]`)
    for sx_e in (-306.45, -295.55, -288.05, -277.55):
        flat_quad(sx_e - 0.07, sx_e + 0.07, 355.0, 466.0, 0.0034, white_line)
    for lx_d in (-302.85, -299.05, -284.5, -281.0):
        for kd in range(12):
            yd = 356.0 + kd * 9.5
            if yd + 3.8 <= 466.0:
                flat_quad(lx_d - 0.07, lx_d + 0.07, yd, yd + 3.8, 0.0034, white_line)
    # Seam-aligned north dashed lane lines (`ly in [489.0, 499.6]`) matching `C14` across `Y = -5000`!
    for lx_n in (-305.12, -301.26, -288.90, -285.18):
        flat_quad(lx_n - 0.07, lx_n + 0.07, 490.2, 494.0, 0.0034, white_line)
        flat_quad(lx_n - 0.07, lx_n + 0.07, 496.5, 499.8, 0.0034, white_line)
    for sx_n in (-308.65, -297.75, -292.30, -281.78):
        flat_quad(sx_n - 0.07, sx_n + 0.07, 489.5, 499.9, 0.0034, white_line)

    # North-east side-street crosswalk (`ly in [476, 487]`) & `E14_facade` foreground arrow (`ly = 408`)
    for kz_m in range(7):
        yz_m = 476.1 + kz_m * 1.52
        flat_quad(-268.2, -265.0, yz_m, yz_m + 0.68, 0.0035, white_line)
    flat_quad(-304.8, -300.6, 407.85, 408.45, 0.0036, faded_arrow)
    root.poly3d([(-304.8, 407.2, 0.0036), (-306.1, 408.15, 0.0036), (-304.8, 409.1, 0.0036)], faded_arrow)
    flat_quad(-303.1, -302.3, 408.45, 410.2, 0.0036, faded_arrow)

    # Southern corridor (`ly in [32, 205]` & `[226, 275]`) lane lines, Jinchan South Rd stop lines, turn arrows & 4 zebra crosswalks (`人行过街`)!
    for seg_y0, seg_y1 in ((32.0, 202.0), (228.0, 275.0)):
        for sx_s in (-310.2, -299.3, -293.8, -283.2):
            flat_quad(sx_s - 0.07, sx_s + 0.07, seg_y0, seg_y1, 0.0034, white_line)
        for lx_ds in (-306.6, -302.9, -290.2, -286.6):
            n_d = int((seg_y1 - seg_y0) // 9.5)
            for kd in range(n_d):
                yd = seg_y0 + 1.5 + kd * 9.5
                flat_quad(lx_ds - 0.07, lx_ds + 0.07, yd, yd + 3.8, 0.0034, white_line)

    # Southbound approach arrows directly in front of `Route_01` (`eye = [-304.0, 265.0]`, looking south to `215.0`)!
    for ax_s, turn_dx in ((-308.2, -0.55), (-304.7, 0.0), (-301.1, 0.55)):
        flat_quad(ax_s - 0.13, ax_s + 0.13, 232.0, 236.2, 0.0036, faded_arrow)
        root.poly3d([(ax_s - 0.45, 232.0, 0.0036), (ax_s + 0.45, 232.0, 0.0036), (ax_s, 230.3, 0.0036)], faded_arrow)
        if abs(turn_dx) > 0.1:
            flat_quad(min(ax_s, ax_s + turn_dx), max(ax_s, ax_s + turn_dx), 233.2, 233.7, 0.0036, faded_arrow)

    # Stop lines & 4 Pedestrian Zebra Crosswalks at Jinchan South Rd (`金蝉南路`, `ly ≈ 215.4`)!
    flat_quad(-310.3, -299.2, 226.2, 226.65, 0.0036, white_line)   # Northbound-facing? Southbound stop line!
    flat_quad(-293.9, -283.1, 204.2, 204.65, 0.0036, white_line)   # Northbound stop line
    flat_quad(-270.8, -270.35, 215.8, 222.2, 0.0036, white_line)   # Westbound stop line on Jinchan South Rd
    # North & South across-Jinchan-West-Rd zebra crosswalks (`ly in [222.6, 225.6]` & `[205.2, 208.2]`)
    for x_zb in [round(-321.5 + k * 1.45, 2) for k in range(35)]:
        if (-321.8 <= x_zb <= -315.4) or (-310.2 <= x_zb <= -299.5) or (-293.6 <= x_zb <= -283.4) or (-278.8 <= x_zb <= -273.0):
            flat_quad(x_zb, x_zb + 0.65, 222.6, 225.6, 0.0035, white_line)
            flat_quad(x_zb, x_zb + 0.65, 205.2, 208.2, 0.0035, white_line)
    # East (`Jinchan South Rd`, `lx in [-270.0, -266.8]`) & West (`w937424120`, `lx in [-326.5, -323.5]`) zebra crosswalks
    for kz_e in range(9):
        yz_e = 209.2 + kz_e * 1.45
        flat_quad(-270.0, -266.8, yz_e, yz_e + 0.65, 0.0035, white_line)
    for kz_w in range(6):
        yz_w = 211.2 + kz_w * 1.45
        flat_quad(-326.5, -323.5, yz_w, yz_w + 0.65, 0.0035, white_line)
    # Jinchan South Rd (`w33615559`) central amber divider line (`ly ≈ 215.5`)
    flat_quad(-265.0, -115.0, 215.42, 215.58, 0.0035, amber_line)
