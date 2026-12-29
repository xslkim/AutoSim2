"""BJ13 C14 `jinchan-north` cell `[3, -5]` (`[3000, -5000, 4000, -4000]`) in World ENU metres.

BJ13 upgrades against `BD_010 C14-BD-F / C14-BD-R` (`2023-01`), `BD_008 C14-DT-F / C14-DT-R`, and `BD_009 C14-XF-F / C14-XF-R`:
1. Northern Bridgehead Touchdown, White V-Chevron Gore, Flat East Aux, Bullnose & Red-Brown Brick Streetwall
   (`BD_010 C14-BD-F/R`, `Y in [-4476.0, -4238.0]`):
   - Models the evidenced ground-level northern touchdown ramp (`北侧落坡`) along OSM `w173183457` (NB main descending
     smoothly from `Z = +1.95 m` at `Y = -4476.0` to `Z = 0.000 m` at `Y = -4422.0`, continuing flat north to `-4240`)
     and `w29171445` (SB main rising gently south to `Y = -4475.9`), with concrete north retaining-wall toe, steel pipe
     handrail, and single curved-arm streetlamp with electrical cabinet (`C14-BD-R` center).
   - Models the flat ground-level northern East Auxiliary Road (`东辅平坡`, `w173183354`, `Z = 0.000 m`) with `禁停` sign,
     separated from NB main by the shrub-planted East Main-Aux Divider Island terminating at its northern bullnose
     (`岛鼻`, `(3221.6, -4368.0)`) with twin-arm high-mast streetlamp, blue diverge sign, and painted white V-shaped
     chevron gore markings (`白色 V 形导流标线`, `Y in [-4367.5, -4345.0]`).
   - Builds the east-side wrought-iron fence & 2-story red-brown brick-and-glass commercial streetwall (`红褐砖沿街楼` —
     `酷车小镇` frontage, `X in [3238.5, 3264.5], Y in [-4472, -4336]`) and the west-side `紫南家园南区` arched stone
     commercial podium + 6-story orange-and-white residential blocks (`X in [3114, 3176], Y in [-4462, -4296]`).
   - **Strictly leaves the unverified G1 Jingha Expressway elevated main bridge span (`Y in [-4584.5, -4476.0]`),
     main-span slope, and height-limit digits unmodeled** (`不得凭南北照片补猜整个 G1 主跨、坡度和限高数字`).
2. Independently verifies & refines the `w701080269` Under-Bridge Ground U-Turn Passage (`C14-DT`) & West Auxiliary Road
   (`C14-XF`), keeping `w701080269` (`Y ≈ -4585.0`) completely separated (`79.14 m`) from `厚俸街 (3223.78, -4664.00)`
   and ensuring an unobstructed east-to-west vista from new diagnostic camera `BJ13_C14_01 [3231.0, -4585.0, 1.7] -> 269.55°`.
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

_PLAZA_Z = 0.16

# South bridgehead ramps (evidenced by `C14-HF`, `C14-DT`, `C14-XF`)
_E_RAMP_Y0, _E_RAMP_Y1, _E_RAMP_Z1 = -4645.0, -4592.5, 2.60
_W_RAMP_Y0, _W_RAMP_Y1, _W_RAMP_Z1 = -4629.0, -4592.7, 2.15
_SOUTH_END_Y = -4577.0

# North bridgehead touchdown & merge corridor (evidenced by `BD_010 C14-BD-F/R`; G1 main span `[-4584.5, -4476.0]` NOT fabricated!)
_N_ABUT_Y, _N_TOE_Y, _N_ABUT_Z = -4476.0, -4422.0, 1.95
_NORTH_END_Y = -4238.0

FOUR_CARRIAGEWAY_PROFILES = {
    "jc-w-aux": {
        "osm": ["w1058131092", "w42713098", "w146612950(north_of_G1)"],
        "south_y_range_m": [-5000.0, _SOUTH_END_Y],
        "north_y_range_m": [_N_ABUT_Y, _NORTH_END_Y],
        "unmodeled_g1_span_y_m": [_SOUTH_END_Y, _N_ABUT_Y],
        "grade_type": "ground_level_auxiliary_2motor_dashed_1bike_solid_no_metal_fence",
    },
    "jc-w-main": {
        "osm": ["w1058131090", "w29171448", "w29171445(north_of_G1)"],
        "south_y_range_m": [-5000.0, _W_RAMP_Y1],
        "north_y_range_m": [_N_ABUT_Y, _NORTH_END_Y],
        "unmodeled_g1_span_y_m": [_W_RAMP_Y1, _N_ABUT_Y],
        "south_abutment_z_m": _W_RAMP_Z1,
        "north_touchdown_toe_y_m": _N_TOE_Y,
    },
    "jc-e-main": {
        "osm": ["w173183461", "w173183457(north_of_G1)"],
        "south_y_range_m": [-5000.0, _E_RAMP_Y1],
        "north_y_range_m": [_N_ABUT_Y, _NORTH_END_Y],
        "unmodeled_g1_span_y_m": [_E_RAMP_Y1, _N_ABUT_Y],
        "south_abutment_z_m": _E_RAMP_Z1,
        "north_touchdown_toe_y_m": _N_TOE_Y,
    },
    "jc-e-aux": {
        "osm": ["w173183460", "w173183354(north_of_G1)"],
        "south_y_range_m": [-5000.0, _SOUTH_END_Y],
        "north_y_range_m": [-4478.0, -4342.0],
        "verified_east_branch": {"osm": "w42344298", "name": "厚俸街（厚金路）", "mouth_xy_m": [3223.78, -4664.00]},
        "verified_underbridge_uturn": {"osm": "w701080269", "coords_xy_m": [[3230.28, -4584.86], [3173.48, -4585.31]], "offset_north_of_houfengjie_m": 79.14},
        "verified_north_island_nose_xy_m": [3221.6, -4368.0],
    },
}


def _ramp_z(y: float, y0: float, y1: float, z1: float) -> float:
    if y <= y0:
        return 0.0
    if y >= y1:
        return z1
    u = (y - y0) / (y1 - y0)
    return z1 * (u * u * (2.2 - 1.2 * u))


def _north_ramp_z(y: float) -> float:
    """Smooth northern touchdown elevation (`Z = 1.95 m` at `Y = -4476.0` descending to `Z = 0.0` at `Y = -4422.0`)."""
    if y >= _N_TOE_Y:
        return 0.0
    if y <= _N_ABUT_Y:
        return _N_ABUT_Z
    u = (_N_TOE_Y - y) / (_N_TOE_Y - _N_ABUT_Y)
    return _N_ABUT_Z * (u * u * (2.2 - 1.2 * u))


def _interp_x(pts: list[tuple[float, float]], y: float) -> float:
    if y <= pts[0][0]:
        return pts[0][1]
    if y >= pts[-1][0]:
        return pts[-1][1]
    for (ya, xa), (yb, xb) in zip(pts, pts[1:]):
        if ya <= y <= yb:
            return xa + (xb - xa) * ((y - ya) / (yb - ya))
    return pts[-1][1]


def _e_main_cx(y: float) -> float:
    u = max(0.0, min(1.0, (y - (-4645.92)) / (-4592.46 - (-4645.92))))
    return 3214.24 + (3212.14 - 3214.24) * u


def _w_main_cx(y: float) -> float:
    u = max(0.0, min(1.0, (y - (-4652.39)) / (-4592.66 - (-4652.39))))
    return 3200.18 + (3198.73 - 3200.18) * u


def _n_e_main_cx(y: float) -> float:
    """OSM `w173183457` NB main centerline north of G1 (`Y in [-4476, -4238]`)."""
    return _interp_x([
        (-4476.04, 3212.20),
        (-4452.97, 3212.71),
        (-4410.29, 3213.59),
        (-4370.26, 3215.61),
        (-4330.42, 3225.62),
        (-4241.33, 3258.16),
    ], y)


def _n_w_main_cx(y: float) -> float:
    """OSM `w29171445` SB main centerline north of G1 (`Y in [-4476, -4238]`)."""
    return _interp_x([
        (-4475.90, 3198.22),
        (-4407.93, 3198.70),
        (-4382.34, 3200.42),
        (-4338.68, 3208.23),
        (-4238.51, 3242.75),
    ], y)


def _n_e_aux_cx(y: float) -> float:
    """OSM `w173183354` flat East Aux centerline north of G1 (`Y in [-4478, -4340]`)."""
    return _interp_x([
        (-4478.0, 3227.60),
        (-4418.68, 3226.40),
        (-4372.00, 3226.85),
        (-4340.00, 3231.20),
    ], y)


def _n_w_aux_cx(y: float) -> float:
    """OSM `w146612950` flat West Aux centerline north of G1 (`Y in [-4476, -4240]`)."""
    return _interp_x([
        (-4476.0, 3185.60),
        (-4408.0, 3186.20),
        (-4375.0, 3188.60),
        (-4335.0, 3196.80),
        (-4240.0, 3230.80),
    ], y)


def _e_aux_cx(y: float) -> float:
    return _interp_x([
        (-5000.0, 3226.091),
        (-4930.61, 3225.71),
        (-4913.27, 3225.61),
        (-4886.05, 3224.50),
        (-4779.20, 3224.29),
        (-4716.83, 3224.25),
        (-4664.00, 3224.10),
        (-4624.00, 3227.50),
        (-4585.00, 3230.48),
        (_SOUTH_END_Y, 3230.95),
    ], y)


def _w_aux_north_cx(y: float) -> float:
    return _interp_x([
        (-4885.0, 3183.30),
        (-4804.6, 3182.05),
        (-4777.1, 3179.09),
        (-4691.9, 3176.83),
        (-4634.0, 3174.50),
        (-4585.3, 3172.38),
        (_SOUTH_END_Y, 3172.02),
    ], y)


def _seam_pt(cx_5000: float, bearing_deg: float, dy_from_5000: float) -> tuple[float, float]:
    rad = math.radians(bearing_deg)
    t = dy_from_5000 / math.cos(rad)
    return (cx_5000 + t * math.sin(rad), -5000.0 + dy_from_5000)


def _lane_poly(pts: list[tuple[float, float]], width: float):
    return sg.LineString(pts).buffer(width * 0.5, cap_style=2, join_style=2)


def _road_geometries():
    south_clip = sg.box(3001.0, -5000.0, 3999.0, _SOUTH_END_Y)
    north_clip = sg.box(3001.0, -4478.0, 3999.0, _NORTH_END_Y)

    # 1. South Section (`Y in [-5000, -4577]`)
    w_aux_south = _lane_poly([
        _seam_pt(3183.672, 180.52, -6.0),
        _seam_pt(3183.672, 180.52, 0.0),
        _seam_pt(3183.672, 180.52, +12.0),
        (3184.35, -4924.71),
        (3184.47, -4910.31),
        (3185.00, -4888.00),
    ], 7.2)
    w_aux_north = _lane_poly([
        (3183.30, -4890.00),
        (3183.30, -4885.00),
        (3182.05, -4804.58),
        (3179.09, -4777.07),
        (3176.83, -4691.92),
        (3174.50, -4634.00),
        (3172.38, -4585.31),
        (3172.02, _SOUTH_END_Y),
    ], 9.4)
    w_aux = so.unary_union([w_aux_south, w_aux_north]).intersection(south_clip)

    e_aux_south = _lane_poly([
        _seam_pt(3226.091, 359.88, -6.0),
        _seam_pt(3226.091, 359.88, 0.0),
        _seam_pt(3226.091, 359.88, +12.0),
        (3225.71, -4930.61),
        (3225.61, -4913.27),
        (3224.50, -4886.05),
        (3224.29, -4775.00),
    ], 6.6)
    e_aux_north = _lane_poly([
        (3224.29, -4782.00),
        (3224.25, -4716.83),
        (3224.10, -4664.00),
        (3227.50, -4624.00),
        (3230.48, -4585.00),
        (3230.95, _SOUTH_END_Y),
    ], 6.85)
    e_aux = so.unary_union([e_aux_south, e_aux_north]).intersection(south_clip)

    # `w701080269` Under-Bridge Ground U-Turn Passage (`79.14 m` north of `厚俸街`, wide clear east mouth for `BJ13_C14_01`)
    uturn_w701 = _lane_poly([
        (3232.20, -4584.85),
        (3205.00, -4585.06),
        (3171.80, -4585.31),
    ], 7.1)
    uturn_fillets = so.unary_union([
        sg.Polygon([(3227.0, -4594.0), (3227.2, -4588.2), (3220.8, -4588.3)]),
        sg.Polygon([(3177.2, -4594.0), (3177.0, -4588.6), (3183.5, -4588.6)]),
    ])

    w_main_ground = _lane_poly([
        _seam_pt(3196.807, 180.44, -6.0),
        _seam_pt(3196.807, 180.44, 0.0),
        _seam_pt(3196.807, 180.44, +12.0),
        (3197.48, -4911.21),
        (3197.62, -4894.28),
        (3197.87, -4863.44),
        (3197.21, -4793.81),
        (3200.18, -4652.39),
        (_w_main_cx(_W_RAMP_Y0), _W_RAMP_Y0),
        (_w_main_cx(_W_RAMP_Y0 + 3.0), _W_RAMP_Y0 + 3.0),
    ], 11.6).intersection(sg.box(3001.0, -5000.0, 3999.0, _W_RAMP_Y0))

    e_main_ground = _lane_poly([
        _seam_pt(3212.959, 0.29, -6.0),
        _seam_pt(3212.959, 0.29, 0.0),
        _seam_pt(3212.959, 0.29, +12.0),
        (3213.31, -4930.42),
        (3213.13, -4912.30),
        (3212.33, -4893.05),
        (3211.46, -4820.36),
        (3214.24, -4645.92),
        (_e_main_cx(_E_RAMP_Y0 + 3.0), _E_RAMP_Y0 + 3.0),
    ], 11.2).intersection(sg.box(3001.0, -5000.0, 3999.0, _E_RAMP_Y0))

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
    oct_north_drive = _lane_poly([
        (3181.20, -4888.50),
        (3164.00, -4888.50),
        (3114.91, -4890.00),
        (3103.46, -4870.00),
        (3116.75, -4795.04),
    ], 6.8)
    slip_east = _lane_poly([(3211.46, -4820.36), (3224.29, -4779.20)], 5.4)

    park_north_srv = _lane_poly([
        (3177.2, -4691.92),
        (3153.47, -4694.10),
        (3131.32, -4697.96),
        (3072.0, -4696.80),
    ], 8.2)
    west_branch_flares = so.unary_union([
        sg.Polygon([(3172.3, -4687.8), (3172.6, -4679.2), (3163.5, -4688.2)]),
        sg.Polygon([(3172.0, -4696.0), (3171.8, -4704.6), (3163.5, -4696.2)]),
    ])

    north_east_branch = _lane_poly([
        (3223.0, -4664.00),
        (3327.30, -4665.76),
        (3455.0, -4669.50),
    ], 11.6)
    houfengjie_flares = so.unary_union([
        sg.Polygon([(3227.3, -4669.6), (3227.3, -4675.2), (3234.5, -4669.8)]),
        sg.Polygon([(3227.5, -4658.4), (3227.9, -4652.8), (3234.8, -4658.2)]),
    ])
    nbhd_ns = _lane_poly([
        (3327.30, -4665.76),
        (3327.63, -4792.00),
        (3361.87, -4792.95),
        (3362.79, -4914.99),
    ], 9.2)

    # 2. North of G1 Ground-Level Touchdown & Merge Corridor (`BD_010 C14-BD-F/R`, `Y in [-4422..-4238]`, flat `Z = 0.0`)
    #    (Note: `Y in [-4476, -4422]` sloped touchdown ramps are built as 3D sloped quads, excluded from flat `Z=0` asphalt via `ramp_footprint`!)
    n_e_main_flat = _lane_poly([
        (_n_e_main_cx(_N_TOE_Y - 2.0), _N_TOE_Y - 2.0),
        (3213.59, -4410.29),
        (3215.61, -4370.26),
        (3225.62, -4330.42),
        (3258.16, -4241.33),
    ], 11.2).intersection(sg.box(3001.0, _N_TOE_Y, 3999.0, _NORTH_END_Y))

    n_w_main_flat = _lane_poly([
        (3242.75, -4238.51),
        (3208.23, -4338.68),
        (3200.42, -4382.34),
        (3198.70, -4407.93),
        (_n_w_main_cx(_N_TOE_Y - 2.0), _N_TOE_Y - 2.0),
    ], 11.4).intersection(sg.box(3001.0, _N_TOE_Y, 3999.0, _NORTH_END_Y))

    # Flat East Auxiliary Road (`东辅平坡`, `Z = 0.0` all the way from `Y = -4478.0` north past the `-4368` bullnose into merge!)
    n_e_aux_flat = _lane_poly([
        (3227.60, -4478.0),
        (3226.40, -4418.68),
        (3226.85, -4372.00),
        (3229.80, -4340.00),
        (3233.20, -4326.00),
    ], 7.0).intersection(north_clip)

    # Flat West Auxiliary Road north of G1 (`w146612950`, `Z = 0.0`)
    n_w_aux_flat = _lane_poly([
        (3185.60, -4476.0),
        (3186.20, -4408.0),
        (3188.60, -4375.0),
        (3196.80, -4335.0),
        (3230.80, -4240.0),
    ], 6.6).intersection(north_clip)

    # East Main-Aux Shrub Divider Island north of G1 (`岛鼻` at `(3221.6, -4368.0)`) — kept out of flat asphalt!
    n_east_island_keepout = sg.Polygon([
        (3218.2, -4476.5), (3223.8, -4476.5),
        (3222.8, -4418.0), (3223.1, -4371.0),
        (3221.6, -4368.0),
        (3220.4, -4371.0), (3219.2, -4410.0),
    ])

    ramp_footprint = so.unary_union([
        # South ramps & south abutment (`Y in [-4645, -4589.15]`)
        _lane_poly([(_e_main_cx(_E_RAMP_Y0), _E_RAMP_Y0), (_e_main_cx(_E_RAMP_Y1), _E_RAMP_Y1)], 12.2),
        _lane_poly([(_w_main_cx(_W_RAMP_Y0), _W_RAMP_Y0), (_w_main_cx(_W_RAMP_Y1), _W_RAMP_Y1)], 12.6),
        sg.box(3203.0, _E_RAMP_Y0, 3209.0, _E_RAMP_Y1),
        sg.box(3192.2, -4592.8, 3220.6, -4589.15),
        # North touchdown sloped ramps (`Y in [-4476.0, -4422.0]`, strictly NO G1 main span in `[-4584.5, -4476.0]`!)
        _lane_poly([(_n_e_main_cx(_N_ABUT_Y), _N_ABUT_Y), (_n_e_main_cx(_N_TOE_Y), _N_TOE_Y)], 12.2),
        _lane_poly([(_n_w_main_cx(_N_ABUT_Y), _N_ABUT_Y), (_n_w_main_cx(_N_TOE_Y), _N_TOE_Y)], 12.4),
        sg.box(3203.5, _N_ABUT_Y, 3207.0, _N_TOE_Y),
    ])

    main_south = so.unary_union([w_main_ground, e_main_ground, jc_north_east, jc_north_table]).intersection(south_clip)
    main_north = so.unary_union([n_e_main_flat, n_w_main_flat]).difference(n_east_island_keepout).intersection(north_clip)
    main_poly = so.unary_union([main_south, main_north])

    aux_south = (
        so.unary_union([
            w_aux, e_aux, uturn_w701, uturn_fillets, oct_north_drive, jc_north_flares, slip_east,
            park_north_srv, west_branch_flares, north_east_branch, houfengjie_flares, nbhd_ns,
        ])
        .intersection(south_clip)
    )
    aux_north = so.unary_union([n_e_aux_flat, n_w_aux_flat]).difference(n_east_island_keepout).intersection(north_clip)
    aux_poly = so.unary_union([aux_south, aux_north]).difference(so.unary_union([main_poly, ramp_footprint]))

    road_union = so.unary_union([main_poly, aux_poly])
    return main_poly, aux_poly, road_union, ramp_footprint, n_east_island_keepout


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _hip_roof(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int, ridge_ratio: float = 0.35) -> None:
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


def _build_houfeng_south_and_north_touchdowns(
    root,
    asphalt: int,
    wall_conc: int,
    wall_joint: int,
    curb_granite: int,
    rail_steel: int,
    mesh_green: int,
    white_line: int,
    median_soil: int,
    verge_grass: int,
    pvc_pipe: int,
) -> None:
    """Builds:
    1) South Houfeng Bridge approach ramps (`-4645 -> -4592.5`), south abutment corner (`C14-DT`), and north curb wall
       of `w701080269` (`Y = -4581.0`, framing `BJ13_C14_01` without fabricating the G1 expressway main span!).
    2) North Houfeng Bridge touchdown ramps (`BD_010 C14-BD-F/R`, `Y = -4476.0 -> -4422.0`, descending `Z = 1.95 -> 0.0 m`)
       with retaining walls, handrails, and stepped north toe blocks (`北侧落坡`).
    """
    # --- A. South Ramps & South Abutment (`Y in [-4645.0, -4585.2]`) ---
    n_e = 21
    hw_e = 5.60
    for k in range(n_e):
        ya = _E_RAMP_Y0 + (_E_RAMP_Y1 - _E_RAMP_Y0) * (k / n_e)
        yb = _E_RAMP_Y0 + (_E_RAMP_Y1 - _E_RAMP_Y0) * ((k + 1) / n_e)
        za = _ramp_z(ya, _E_RAMP_Y0, _E_RAMP_Y1, _E_RAMP_Z1)
        zb = _ramp_z(yb, _E_RAMP_Y0, _E_RAMP_Y1, _E_RAMP_Z1)
        cxa, cxb = _e_main_cx(ya), _e_main_cx(yb)

        root.quad((cxa - hw_e, ya, za), (cxa + hw_e, ya, za), (cxb + hw_e, yb, zb), (cxb - hw_e, yb, zb), asphalt)
        for lat_e in (-hw_e + 0.35, hw_e - 0.35):
            root.quad(
                (cxa + lat_e - 0.07, ya, za + 0.005), (cxa + lat_e + 0.07, ya, za + 0.005),
                (cxb + lat_e + 0.07, yb, zb + 0.005), (cxb + lat_e - 0.07, yb, zb + 0.005), white_line,
            )
        if k % 3 != 2:
            for lat_d in (-1.85, 1.85):
                root.quad(
                    (cxa + lat_d - 0.07, ya, za + 0.005), (cxa + lat_d + 0.07, ya, za + 0.005),
                    (cxb + lat_d + 0.07, yb, zb + 0.005), (cxb + lat_d - 0.07, yb, zb + 0.005), white_line,
                )

        wx0_a, wx1_a = cxa + hw_e, cxa + hw_e + 0.50
        wx0_b, wx1_b = cxb + hw_e, cxb + hw_e + 0.50
        wa_top, wb_top = za + 0.54, zb + 0.54
        root.quad((wx1_a, ya, -0.04), (wx1_b, yb, -0.04), (wx1_b, yb, wb_top), (wx1_a, ya, wa_top), wall_conc)
        root.quad((wx0_a, ya, za), (wx0_a, ya, wa_top), (wx0_b, yb, wb_top), (wx0_b, yb, zb), wall_conc)
        root.quad((wx0_a, ya, wa_top), (wx1_a, ya, wa_top), (wx1_b, yb, wb_top), (wx0_b, yb, wb_top), curb_granite)
        root.box((wx1_a + 0.015, ya, 0.5 * wa_top), (0.04, 0.12, wa_top), wall_joint)

        px_a, px_b = cxa + hw_e + 0.25, cxb + hw_e + 0.25
        root.cylinder((px_a, ya, wa_top), (px_a, ya, wa_top + 0.56), 0.04, rail_steel, 8)
        root.beam((px_a, ya, wa_top + 0.54), (px_b, yb, wb_top + 0.54), 0.055, 0.055, rail_steel)
        root.beam((px_a, ya, wa_top + 0.28), (px_b, yb, wb_top + 0.28), 0.042, 0.042, rail_steel)

    cx_toe = _e_main_cx(_E_RAMP_Y0) + hw_e + 0.25
    root.box((cx_toe, -4646.8, 0.27), (0.52, 3.6, 0.54), wall_conc)
    root.box((cx_toe, -4649.6, 0.18), (0.50, 2.2, 0.36), curb_granite)

    n_w = 16
    hw_w = 5.80
    for k in range(n_w):
        ya = _W_RAMP_Y0 + (_W_RAMP_Y1 - _W_RAMP_Y0) * (k / n_w)
        yb = _W_RAMP_Y0 + (_W_RAMP_Y1 - _W_RAMP_Y0) * ((k + 1) / n_w)
        za = _ramp_z(ya, _W_RAMP_Y0, _W_RAMP_Y1, _W_RAMP_Z1)
        zb = _ramp_z(yb, _W_RAMP_Y0, _W_RAMP_Y1, _W_RAMP_Z1)
        cxa, cxb = _w_main_cx(ya), _w_main_cx(yb)

        root.quad((cxa - hw_w, ya, za), (cxa + hw_w, ya, za), (cxb + hw_w, yb, zb), (cxb - hw_w, yb, zb), asphalt)
        for lat_e in (-hw_w + 0.35, hw_w - 0.35):
            root.quad(
                (cxa + lat_e - 0.07, ya, za + 0.005), (cxa + lat_e + 0.07, ya, za + 0.005),
                (cxb + lat_e + 0.07, yb, zb + 0.005), (cxb + lat_e - 0.07, yb, zb + 0.005), white_line,
            )
        if k % 3 != 2:
            for lat_d in (-1.92, 1.92):
                root.quad(
                    (cxa + lat_d - 0.07, ya, za + 0.005), (cxa + lat_d + 0.07, ya, za + 0.005),
                    (cxb + lat_d + 0.07, yb, zb + 0.005), (cxb + lat_d - 0.07, yb, zb + 0.005), white_line,
                )

        wx0_a, wx1_a = cxa - hw_w - 0.48, cxa - hw_w
        wx0_b, wx1_b = cxb - hw_w - 0.48, cxb - hw_w
        wa_top, wb_top = za + 0.52, zb + 0.52
        root.quad((wx0_a, ya, -0.04), (wx0_a, ya, wa_top), (wx0_b, yb, wb_top), (wx0_b, yb, -0.04), wall_conc)
        root.quad((wx1_a, ya, za), (wx1_b, yb, zb), (wx1_b, yb, wb_top), (wx1_a, ya, wa_top), wall_conc)
        root.quad((wx0_a, ya, wa_top), (wx1_a, ya, wa_top), (wx1_b, yb, wb_top), (wx0_b, yb, wb_top), curb_granite)
        root.box((wx0_a - 0.015, ya, 0.5 * wa_top), (0.04, 0.12, wa_top), wall_joint)
        px_a, px_b = cxa - hw_w - 0.24, cxb - hw_w - 0.24
        root.cylinder((px_a, ya, wa_top), (px_a, ya, wa_top + 0.56), 0.04, rail_steel, 8)
        root.beam((px_a, ya, wa_top + 0.54), (px_b, yb, wb_top + 0.54), 0.055, 0.055, rail_steel)
        root.beam((px_a, ya, wa_top + 0.28), (px_b, yb, wb_top + 0.28), 0.042, 0.042, rail_steel)

        emb_x0_a = _w_aux_north_cx(ya) + 5.15
        emb_x0_b = _w_aux_north_cx(yb) + 5.15
        emb_za = min(1.32, za + 0.22)
        emb_zb = min(1.38, zb + 0.22)
        root.quad((emb_x0_a, ya, 0.14), (wx0_a, ya, emb_za), (wx0_b, yb, emb_zb), (emb_x0_b, yb, 0.14), verge_grass)

    cx_w_toe = _w_main_cx(_W_RAMP_Y0) - hw_w - 0.24
    root.box((cx_w_toe, -4630.8, 0.26), (0.50, 3.6, 0.52), wall_conc)
    root.box((cx_w_toe, -4633.6, 0.18), (0.48, 2.2, 0.36), curb_granite)

    n_m = 21
    for k in range(n_m):
        ya = _E_RAMP_Y0 + (_E_RAMP_Y1 - _E_RAMP_Y0) * (k / n_m)
        yb = min(_W_RAMP_Y1, _E_RAMP_Y0 + (_E_RAMP_Y1 - _E_RAMP_Y0) * ((k + 1) / n_m))
        if yb <= ya + 0.05:
            continue
        mx0_a, mx1_a = _w_main_cx(ya) + hw_w, _e_main_cx(ya) - hw_e
        mx0_b, mx1_b = _w_main_cx(yb) + hw_w, _e_main_cx(yb) - hw_e
        za_top = max(_ramp_z(ya, _W_RAMP_Y0, _W_RAMP_Y1, _W_RAMP_Z1), _ramp_z(ya, _E_RAMP_Y0, _E_RAMP_Y1, _E_RAMP_Z1)) + 0.22
        zb_top = max(_ramp_z(yb, _W_RAMP_Y0, _W_RAMP_Y1, _W_RAMP_Z1), _ramp_z(yb, _E_RAMP_Y0, _E_RAMP_Y1, _E_RAMP_Z1)) + 0.22
        root.quad((mx0_a, ya, -0.04), (mx0_a, ya, za_top), (mx0_b, yb, zb_top), (mx0_b, yb, -0.04), wall_conc)
        root.quad((mx1_a, ya, -0.04), (mx1_b, yb, -0.04), (mx1_b, yb, zb_top), (mx1_a, ya, za_top), wall_conc)
        root.quad((mx0_a, ya, za_top), (mx1_a, ya, za_top), (mx1_b, yb, zb_top), (mx0_b, yb, zb_top), median_soil)
        mc_a, mc_b = 0.5 * (mx0_a + mx1_a), 0.5 * (mx0_b + mx1_b)
        root.cylinder((mc_a, ya, za_top), (mc_a, ya, za_top + 1.25), 0.04, mesh_green, 8)
        root.beam((mc_a, ya, za_top + 1.20), (mc_b, yb, zb_top + 1.20), 0.045, 0.045, mesh_green)
        root.beam((mc_a, ya, za_top + 0.65), (mc_b, yb, zb_top + 0.65), 0.035, 0.035, mesh_green)
        root.beam((mc_a, ya, za_top + 0.18), (mc_b, yb, zb_top + 0.18), 0.035, 0.035, mesh_green)

    # South Abutment Corner (`桥台转角`) + PVC Drainpipe (`排水管`) + Under-bridge U-turn North Curb Plinth (`C14-DT-F/R`, `BJ13_C14_01`!)
    ab_x0, ab_x1 = 3192.35, 3220.45
    ab_y0, ab_y1 = -4592.75, -4589.25
    root.box((0.5 * (ab_x0 + ab_x1), 0.5 * (ab_y0 + ab_y1), 1.90), (ab_x1 - ab_x0, ab_y1 - ab_y0, 3.88), wall_conc)
    for rx_j in range(3194, 3220, 2):
        root.box((float(rx_j), ab_y1 + 0.02, 1.90), (0.08, 0.04, 3.80), wall_joint)
    root.box((0.5 * (ab_x0 + ab_x1), -4589.0, 4.20), (ab_x1 - ab_x0 + 0.9, 7.60, 0.70), wall_conc)
    root.box((0.5 * (ab_x0 + ab_x1), -4585.35, 4.82), (ab_x1 - ab_x0 + 0.9, 0.36, 0.55), curb_granite)
    root.cylinder((3219.65, -4589.14, 0.05), (3219.65, -4589.14, 4.45), 0.085, pvc_pipe, 10)
    for zb_cl in (0.85, 1.85, 2.85, 3.75):
        root.box((3219.65, -4589.18, zb_cl), (0.24, 0.12, 0.06), rail_steel)

    # North curb wall along `w701080269` U-turn passage (`Y = -4580.95`, `C14-DT-F` right side of U-turn throat — NO G1 span!)
    root.box((3202.0, -4580.85, 0.44), (47.0, 0.55, 0.88), wall_conc)
    root.box((3202.0, -4580.85, 0.92), (47.2, 0.65, 0.10), curb_granite)

    # --- B. North Houfeng Bridge Touchdown Ramps (`BD_010 C14-BD-F/R`, `Y in [-4476.0, -4422.0]`) ---
    n_nt = 18
    for k in range(n_nt):
        ya = _N_ABUT_Y + (_N_TOE_Y - _N_ABUT_Y) * (k / n_nt)
        yb = _N_ABUT_Y + (_N_TOE_Y - _N_ABUT_Y) * ((k + 1) / n_nt)
        za = _north_ramp_z(ya)
        zb = _north_ramp_z(yb)

        # NB Touchdown (`w173183457`)
        ea, eb = _n_e_main_cx(ya), _n_e_main_cx(yb)
        root.quad((ea - hw_e, ya, za), (ea + hw_e, ya, za), (eb + hw_e, yb, zb), (eb - hw_e, yb, zb), asphalt)
        for lat_e in (-hw_e + 0.35, hw_e - 0.35):
            root.quad(
                (ea + lat_e - 0.07, ya, za + 0.005), (ea + lat_e + 0.07, ya, za + 0.005),
                (eb + lat_e + 0.07, yb, zb + 0.005), (eb + lat_e - 0.07, yb, zb + 0.005), white_line,
            )
        if k % 3 != 2:
            for lat_d in (-1.85, 1.85):
                root.quad(
                    (ea + lat_d - 0.07, ya, za + 0.005), (ea + lat_d + 0.07, ya, za + 0.005),
                    (eb + lat_d + 0.07, yb, zb + 0.005), (eb + lat_d - 0.07, yb, zb + 0.005), white_line,
                )
        # East retaining wall & pipe handrail (`C14-BD-R` center-right!)
        ex0_a, ex1_a = ea + hw_e, ea + hw_e + 0.48
        ex0_b, ex1_b = eb + hw_e, eb + hw_e + 0.48
        ewa_t, ewb_t = za + 0.48, zb + 0.48
        root.quad((ex1_a, ya, -0.04), (ex1_b, yb, -0.04), (ex1_b, yb, ewb_t), (ex1_a, ya, ewa_t), wall_conc)
        root.quad((ex0_a, ya, za), (ex0_a, ya, ewa_t), (ex0_b, yb, ewb_t), (ex0_b, yb, zb), wall_conc)
        root.quad((ex0_a, ya, ewa_t), (ex1_a, ya, ewa_t), (ex1_b, yb, ewb_t), (ex0_b, yb, ewb_t), curb_granite)
        ep_a, ep_b = ea + hw_e + 0.24, eb + hw_e + 0.24
        root.cylinder((ep_a, ya, ewa_t), (ep_a, ya, ewa_t + 0.54), 0.04, rail_steel, 8)
        root.beam((ep_a, ya, ewa_t + 0.52), (ep_b, yb, ewb_t + 0.52), 0.05, 0.05, rail_steel)
        root.beam((ep_a, ya, ewa_t + 0.26), (ep_b, yb, ewb_t + 0.26), 0.04, 0.04, rail_steel)

        # SB North Climb (`w29171445`)
        wa, wb = _n_w_main_cx(ya), _n_w_main_cx(yb)
        hw_nw = 5.70
        root.quad((wa - hw_nw, ya, za), (wa + hw_nw, ya, za), (wb + hw_nw, yb, zb), (wb - hw_nw, yb, zb), asphalt)
        for lat_e in (-hw_nw + 0.35, hw_nw - 0.35):
            root.quad(
                (wa + lat_e - 0.07, ya, za + 0.005), (wa + lat_e + 0.07, ya, za + 0.005),
                (wb + lat_e + 0.07, yb, zb + 0.005), (wb + lat_e - 0.07, yb, zb + 0.005), white_line,
            )
        if k % 3 != 2:
            for lat_d in (-1.90, 1.90):
                root.quad(
                    (wa + lat_d - 0.07, ya, za + 0.005), (wa + lat_d + 0.07, ya, za + 0.005),
                    (wb + lat_d + 0.07, yb, zb + 0.005), (wb + lat_d - 0.07, yb, zb + 0.005), white_line,
                )
        wx0_a, wx1_a = wa - hw_nw - 0.48, wa - hw_nw
        wx0_b, wx1_b = wb - hw_nw - 0.48, wb - hw_nw
        wwa_t, wwb_t = za + 0.48, zb + 0.48
        root.quad((wx0_a, ya, -0.04), (wx0_a, ya, wwa_t), (wx0_b, yb, wwb_t), (wx0_b, yb, -0.04), wall_conc)
        root.quad((wx1_a, ya, za), (wx1_b, yb, zb), (wx1_b, yb, wwb_t), (wx1_a, ya, wwa_t), wall_conc)
        root.quad((wx0_a, ya, wwa_t), (wx1_a, ya, wwa_t), (wx1_b, yb, wwb_t), (wx0_b, yb, wwb_t), curb_granite)
        wp_a, wp_b = wa - hw_nw - 0.24, wb - hw_nw - 0.24
        root.cylinder((wp_a, ya, wwa_t), (wp_a, ya, wwa_t + 0.54), 0.04, rail_steel, 8)
        root.beam((wp_a, ya, wwa_t + 0.52), (wp_b, yb, wwb_t + 0.52), 0.05, 0.05, rail_steel)

        # Central median along north touchdown
        mx0_a, mx1_a = wa + hw_nw, ea - hw_e
        mx0_b, mx1_b = wb + hw_nw, eb - hw_e
        mza_t, mzb_t = za + 0.20, zb + 0.20
        root.quad((mx0_a, ya, -0.04), (mx0_a, ya, mza_t), (mx0_b, yb, mzb_t), (mx0_b, yb, -0.04), wall_conc)
        root.quad((mx1_a, ya, -0.04), (mx1_b, yb, -0.04), (mx1_b, yb, mzb_t), (mx1_a, ya, mza_t), wall_conc)
        root.quad((mx0_a, ya, mza_t), (mx1_a, ya, mza_t), (mx1_b, yb, mzb_t), (mx0_b, yb, mzb_t), median_soil)

    # Clean structural cut end-wall at `_N_ABUT_Y = -4476.0` + north retaining-wall toe block at `_N_TOE_Y = -4422.0`
    root.box((3205.2, _N_ABUT_Y - 0.35, 1.05), (26.2, 0.70, 2.15), wall_conc)
    root.box((_n_e_main_cx(_N_TOE_Y) + hw_e + 0.24, _N_TOE_Y + 1.4, 0.20), (0.50, 2.8, 0.40), curb_granite)


def build_road(ir, root) -> None:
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
    wall_conc = mat("RampRetainingConc", "#aba89f", rough=0.78)
    wall_joint = mat("RampRetainingJoint", "#7c7971", rough=0.84)
    pvc_pipe = mat("DrainPipeGrey", "#8f949a", rough=0.52, metal=0.15)
    rail_steel = mat("RampParapetSteel", "#9ca2a8", rough=0.38, metal=0.58, kind="metal")
    plaza_lt = mat("PlazaGraniteLt", "#a5a198", rough=0.75)
    plaza_mid = mat("PlazaGraniteMid", "#918d85", rough=0.78)
    apron = mat("ParcelApron", "#78756f", rough=0.85)
    verge_grass = mat("VergeTurf", "#4b5a3c", rough=0.88)
    median_soil = mat("MedianSoil", "#463e33", rough=0.92)

    white_line = mat("WhiteLine", "#e6e3da", rough=0.60, kind="paint")
    amber_line = mat("AmberLine", "#d99b2e", rough=0.60, kind="paint")
    faded_arrow = mat("FadedArrow", "#d4d1c7", rough=0.64, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")
    gantry_yel = mat("GantryYellow", "#e2ad22", rough=0.42, metal=0.22, kind="paint")
    gantry_blk = mat("GantryBlack", "#23262a", rough=0.48, metal=0.25, kind="paint")
    sign_red_rim = mat("ProhibitRed", "#c92d26", rough=0.38, kind="paint")
    fence_green = mat("FenceOliveGreen", "#2c4530", rough=0.42, metal=0.25, kind="paint")
    fence_white = mat("GuardrailWhite", "#eaeced", rough=0.34, metal=0.18, kind="paint")
    bollard_stone = mat("BollardGranite", "#a9a59d", rough=0.72)
    cast_iron = mat("CastIron", "#3a3836", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f21", rough=0.90)

    # Full-corridor subgrade strictly inside `[3000, -5000, 4000, -4000]` (`Y in [-4999.5, -4220.5]`, `core_miss = 0` for `BJ13_C14_01`!)
    root.box((3248.0, -4610.0, -0.184), (492.0, 779.0, 0.352), subgrade)

    main_poly, aux_poly, road_union, ramp_footprint, n_east_island = _road_geometries()
    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(aux_poly, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)

    _build_houfeng_south_and_north_touchdowns(
        root, asphalt, wall_conc, wall_joint, curb_granite, rail_steel, fence_green, white_line, median_soil, verge_grass, pvc_pipe
    )

    exclude_ground = so.unary_union([road_union.buffer(0.08), ramp_footprint.buffer(0.05)])

    # Natural ground apron across the unmodeled G1 right-of-way (`Y in [-4580.5, -4476.5]`, `Z = 0.08 m` earth/grass, NO fake G1 road!)
    g1_row_earth = sg.box(3002.0, -4580.5, 3490.0, -4476.5).difference(exclude_ground)
    root.extrude_shapely(g1_row_earth, -0.01, 0.08, apron, top_mat=verge_grass)

    # --- North of G1 Dividers, East Bullnose (`岛鼻`), White V-Shaped Chevron Gore (`白色 V 形导流`) & Sidewalks (`BD_010 C14-BD`) ---
    # 1) East Main-Aux Shrub Divider Island (`Y in [-4476.0, -4368.0]`) & Rounded Stone Bullnose (`岛鼻` at `(3221.6, -4368.0)`)
    n_east_isl_poly = n_east_island.difference(exclude_ground)
    root.extrude_shapely(n_east_isl_poly, -0.01, 0.175, curb_granite, top_mat=median_soil)
    root.cylinder((3221.6, -4368.0, -0.01), (3221.6, -4368.0, 0.19), 0.72, curb_warm, 14)
    root.cylinder((3221.6, -4368.0, 0.19), (3221.6, -4368.0, 0.88), 0.12, gantry_yel, 12)
    root.cylinder((3221.6, -4368.0, 0.52), (3221.6, -4368.0, 0.72), 0.126, gantry_blk, 12)

    # 2) Painted White V-Shaped Chevron Gore Markings (`白色 V 形导流标线`, `Y in [-4367.2, -4344.5]`, `C14-BD-F` center!)
    gore_l0, gore_r0 = (3220.85, -4367.2), (3223.15, -4367.2)
    gore_tip = (3227.60, -4344.5)
    for p_ga, p_gb in ((gore_l0, gore_tip), (gore_r0, gore_tip), (gore_l0, gore_r0)):
        dx_g, dy_g = p_gb[0] - p_ga[0], p_gb[1] - p_ga[1]
        Lg = math.hypot(dx_g, dy_g)
        nx_g, ny_g = -dy_g / Lg * 0.08, dx_g / Lg * 0.08
        root.quad(
            (p_ga[0] - nx_g, p_ga[1] - ny_g, 0.004), (p_gb[0] - nx_g, p_gb[1] - ny_g, 0.004),
            (p_gb[0] + nx_g, p_gb[1] + ny_g, 0.004), (p_ga[0] + nx_g, p_ga[1] + ny_g, 0.004), white_line,
        )
    for kv in range(6):
        t_v = (kv + 0.6) / 6.6
        t_v0 = max(0.02, t_v - 0.10)
        xl = gore_l0[0] + (gore_tip[0] - gore_l0[0]) * t_v0
        yl = gore_l0[1] + (gore_tip[1] - gore_l0[1]) * t_v0
        xr = gore_r0[0] + (gore_tip[0] - gore_r0[0]) * t_v0
        yr = gore_r0[1] + (gore_tip[1] - gore_r0[1]) * t_v0
        xm = 0.5 * (gore_l0[0] + gore_r0[0]) + (gore_tip[0] - 0.5 * (gore_l0[0] + gore_r0[0])) * min(0.96, t_v + 0.05)
        ym = 0.5 * (gore_l0[1] + gore_r0[1]) + (gore_tip[1] - 0.5 * (gore_l0[1] + gore_r0[1])) * min(0.96, t_v + 0.05)
        for ax_v, ay_v in ((xl, yl), (xr, yr)):
            root.quad(
                (ax_v, ay_v - 0.20, 0.0042), (xm, ym - 0.20, 0.0042),
                (xm, ym + 0.20, 0.0042), (ax_v, ay_v + 0.20, 0.0042), white_line,
            )

    # 3) North Central Median & North West Main-Aux Verge + North Sidewalks (`Y in [-4478, -4238]`)
    n_med_pts_l = [(_n_w_main_cx(y) + 5.75, float(y)) for y in range(-4422, -4238, 12)]
    n_med_pts_r = [(_n_e_main_cx(y) - 5.65, float(y)) for y in reversed(range(-4422, -4238, 12))]
    n_med_poly = sg.Polygon(n_med_pts_l + n_med_pts_r).difference(exclude_ground)
    root.extrude_shapely(n_med_poly, -0.01, 0.180, curb_granite, top_mat=median_soil)

    n_wverge_l = [(_n_w_aux_cx(y) + 3.4, float(y)) for y in range(-4475, -4242, 14)]
    n_wverge_r = [(_n_w_main_cx(y) - 5.8, float(y)) for y in reversed(range(-4475, -4242, 14))]
    n_wverge_poly = sg.Polygon(n_wverge_l + n_wverge_r).difference(exclude_ground)
    root.extrude_shapely(n_wverge_poly, -0.01, 0.145, curb_granite, top_mat=verge_grass)

    n_east_walk = sg.box(3229.8, -4478.0, 3236.5, -4322.0).difference(exclude_ground)
    n_east_apron = sg.box(3235.5, -4478.0, 3420.0, -4238.0).difference(so.unary_union([exclude_ground, n_east_walk]))
    n_west_apron = sg.box(3040.0, -4478.0, 3192.0, -4238.0).difference(so.unary_union([exclude_ground, n_wverge_poly]))
    root.extrude_shapely(n_east_walk, -0.005, 0.156, curb_granite, top_mat=plaza_lt)
    root.extrude_shapely(n_east_apron, -0.007, 0.145, apron, top_mat=apron)
    root.extrude_shapely(n_west_apron, -0.007, 0.150, curb_granite, top_mat=verge_grass)

    # 4) North Corridor Lane Markings (`Y in [-4420, -4246]`)
    for ky_nm in range(-4418, -4250, 10):
        ya_n, yb_n = float(ky_nm), float(ky_nm) + 4.0
        for shf_e in (-1.85, +1.85):
            xa_e, xb_e = _n_e_main_cx(ya_n) + shf_e, _n_e_main_cx(yb_n) + shf_e
            root.quad((xa_e - 0.07, ya_n, 0.0035), (xa_e + 0.07, ya_n, 0.0035), (xb_e + 0.07, yb_n, 0.0035), (xb_e - 0.07, yb_n, 0.0035), white_line)
        for shf_w in (-1.90, +1.90):
            xa_w, xb_w = _n_w_main_cx(ya_n) + shf_w, _n_w_main_cx(yb_n) + shf_w
            root.quad((xa_w - 0.07, ya_n, 0.0035), (xa_w + 0.07, ya_n, 0.0035), (xb_w + 0.07, yb_n, 0.0035), (xb_w - 0.07, yb_n, 0.0035), white_line)
    # East Aux edge & motor-bike white stripe (`东辅平坡`, `C14-BD-F/R`)
    for ky_na in range(-4472, -4352, 12):
        ya_a, yb_a = float(ky_na), float(ky_na) + 12.0
        xa_a, xb_a = _n_e_aux_cx(ya_a) + 0.85, _n_e_aux_cx(yb_a) + 0.85
        root.quad((xa_a - 0.07, ya_a, 0.0035), (xa_a + 0.07, ya_a, 0.0035), (xb_a + 0.07, yb_a, 0.0035), (xb_a - 0.07, yb_a, 0.0035), white_line)

    # --- South Section Dividers, Plazas, Bollards, Gantry & Markings (Preserved & Verified) ---
    w_ped_cuts = so.unary_union([
        sg.box(3186.5, -4924.2, 3192.5, -4920.8),
        sg.box(3186.5, -4903.0, 3192.5, -4899.6),
    ])
    w_verge_poly = (
        sg.Polygon([
            (3187.27, -5000.0), (3188.1, -4910.0), (3189.1, -4893.5), (3186.8, -4804.0),
            (3181.6, -4692.0), (3179.3, -4634.0), (3177.2, -4589.0),
            (3192.8, -4589.0), (3193.5, -4629.0), (3194.2, -4652.0), (3191.3, -4794.0),
            (3191.9, -4894.0), (3191.6, -4911.0), (3191.01, -5000.0),
        ])
        .difference(so.unary_union([exclude_ground, w_ped_cuts]))
    )
    root.extrude_shapely(w_verge_poly, -0.01, 0.135, curb_granite, top_mat=verge_grass)

    _white_arched_guardrail(root, fence_green, cast_iron, 3190.45, -4999.5, 3190.52, -4991.8, 0.135)
    _white_arched_guardrail(root, fence_white, cast_iron, 3190.52, -4991.6, 3190.95, -4924.5, 0.135)
    _white_arched_guardrail(root, fence_white, cast_iron, 3191.00, -4920.5, 3191.15, -4903.3, 0.135)
    _white_arched_guardrail(root, fence_white, cast_iron, 3191.20, -4899.3, 3190.65, -4794.0, 0.135)
    _white_arched_guardrail(root, fence_white, cast_iron, 3190.65, -4794.0, 3193.20, -4635.2, 0.135)

    med_poly = sg.Polygon([
        (3202.61, -5000.0), (3203.3, -4911.0), (3203.5, -4894.0), (3203.1, -4794.0), (3206.0, -4652.0), (3205.8, _E_RAMP_Y0),
        (3208.5, _E_RAMP_Y0), (3208.6, -4646.0), (3205.8, -4820.0), (3206.7, -4893.0), (3207.5, -4912.0), (3207.36, -5000.0),
    ]).difference(exclude_ground)
    root.extrude_shapely(med_poly, -0.01, 0.180, curb_granite, top_mat=median_soil)

    for ny_nose, dir_s in ((-4921.8, -1.0), (-4902.4, 1.0)):
        nx_c = 3205.2
        root.box((nx_c, ny_nose, 0.10), (3.3, 0.8, 0.20), curb_warm)
        root.cylinder((nx_c, ny_nose, 0.20), (nx_c, ny_nose, 0.92), 0.11, amber_line, 12)
        _white_arched_guardrail(root, fence_white, cast_iron, nx_c, ny_nose + dir_s * 0.6, nx_c, ny_nose + dir_s * 8.2, 0.18)

    ediv_poly = sg.Polygon([
        (3218.56, -5000.0), (3218.8, -4912.0), (3218.0, -4893.0), (3217.1, -4820.0),
        (3219.9, -4646.0), (3218.2, -4589.2),
        (3226.8, -4589.2), (3223.9, -4624.0), (3220.4, -4664.0), (3220.9, -4779.0),
        (3221.2, -4886.0), (3222.3, -4913.0), (3222.79, -5000.0),
    ]).difference(exclude_ground)
    root.extrude_shapely(ediv_poly, -0.01, 0.165, curb_granite, top_mat=verge_grass)
    _white_arched_guardrail(root, fence_green, cast_iron, 3220.6, -4998.5, 3220.5, -4925.0, 0.165)
    _white_arched_guardrail(root, fence_green, cast_iron, 3219.7, -4898.5, 3219.0, -4824.0, 0.165)
    _white_arched_guardrail(root, fence_green, cast_iron, 3220.3, -4774.0, 3220.4, -4652.0, 0.165)

    e_aux_fence_runs = [
        [(-4771.0, _e_aux_cx(-4771.0) + 0.40), (-4716.8, _e_aux_cx(-4716.8) + 0.40), (-4672.0, _e_aux_cx(-4672.0) + 0.40)],
        [(-4656.0, _e_aux_cx(-4656.0) + 0.40), (-4624.0, _e_aux_cx(-4624.0) + 0.40), (-4590.4, _e_aux_cx(-4590.4) + 0.40)],
    ]
    for run_pts in e_aux_fence_runs:
        for (ya_f, xa_f), (yb_f, xb_f) in zip(run_pts, run_pts[1:]):
            _white_arched_guardrail(root, fence_white, cast_iron, xa_f, ya_f, xb_f, yb_f, 0.004)
            root.quad((xa_f - 0.07, ya_f, 0.0035), (xa_f + 0.07, ya_f, 0.0035), (xb_f + 0.07, yb_f, 0.0035), (xb_f - 0.07, yb_f, 0.0035), white_line)
    for y_eb in (-4590.05, -4589.45):
        x_eb = _e_aux_cx(y_eb) + 0.40
        root.cylinder((x_eb, y_eb, 0.0), (x_eb, y_eb, 0.68), 0.16, bollard_stone, 10, r2=0.09)
        root.cylinder((x_eb, y_eb, 0.42), (x_eb, y_eb, 0.54), 0.13, gantry_yel, 10)

    # Yellow-and-Black Steel Truss Height-Limit Gantry (`X = 3222.4` across `w701080269`, blank digits!)
    gx = 3222.4
    gy_s, gy_n = -4588.95, -4581.25
    for gy_p in (gy_s, gy_n):
        root.box((gx, gy_p, 0.16), (0.58, 0.58, 0.32), wall_conc)
        for kb_h in range(9):
            zb0 = 0.32 + kb_h * 0.38
            root.box((gx, gy_p, zb0 + 0.19), (0.28, 0.28, 0.38), gantry_yel if kb_h % 2 == 0 else gantry_blk)
    n_tr = 16
    for kt_g in range(n_tr):
        ya_g = gy_s - 0.15 + (gy_n - gy_s + 0.30) * (kt_g / n_tr)
        yb_g = gy_s - 0.15 + (gy_n - gy_s + 0.30) * ((kt_g + 1) / n_tr)
        ym_g = 0.5 * (ya_g + yb_g)
        root.box((gx, ym_g, 3.63), (0.34, yb_g - ya_g, 0.46), gantry_yel if kt_g % 2 == 0 else gantry_blk)
    gy_mid = 0.5 * (gy_s + gy_n)
    root.cylinder((gx + 0.19, gy_mid, 3.63), (gx + 0.23, gy_mid, 3.63), 0.48, sign_red_rim, 18)
    root.cylinder((gx + 0.231, gy_mid, 3.63), (gx + 0.245, gy_mid, 3.63), 0.35, white_line, 18)

    oct_plaza_poly = sg.box(3002.0, -5000.0, 3181.0, -4903.5).difference(exclude_ground)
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

    west_north_apron = sg.box(3002.0, -4903.5, 3176.0, _SOUTH_END_Y).difference(exclude_ground)
    root.extrude_shapely(west_north_apron, -0.007, 0.150, curb_granite, top_mat=verge_grass)
    west_walk_poly = sg.box(3161.0, -4903.5, 3179.0, _SOUTH_END_Y).difference(exclude_ground)
    root.extrude_shapely(west_walk_poly, -0.005, 0.155, curb_granite, top_mat=plaza_lt)

    for wy_bol in range(-4878, -4590, 6):
        if -4705 <= wy_bol <= -4679:
            continue
        wx_bol = _w_aux_north_cx(float(wy_bol)) - 5.38
        root.cylinder((wx_bol, float(wy_bol), 0.155), (wx_bol, float(wy_bol), 0.76), 0.135, bollard_stone, 10)

    east_walk_poly = so.unary_union([
        sg.box(3227.5, -5000.0, 3239.5, _SOUTH_END_Y),
        sg.box(3228.0, -4926.0, 3480.0, -4921.2),
        sg.box(3228.0, -4905.2, 3480.0, -4900.8),
        sg.box(3228.0, -4674.0, 3452.0, -4669.8),
        sg.box(3228.0, -4658.2, 3452.0, -4654.0),
    ]).difference(exclude_ground)
    root.extrude_shapely(east_walk_poly, -0.005, 0.156, curb_granite, top_mat=plaza_lt)

    east_apron_poly = sg.box(3235.2, -5000.0, 3490.0, _SOUTH_END_Y).difference(
        so.unary_union([exclude_ground, east_walk_poly])
    )
    root.extrude_shapely(east_apron_poly, -0.007, 0.145, apron, top_mat=apron)

    for ty0, ty1 in ((-4998.0, -4922.0), (-4878.0, -4706.0), (-4678.0, -4590.0)):
        x_tw0 = 3177.2 if ty0 < -4900 else (_w_aux_north_cx(ty0) - 6.15)
        x_tw1 = 3177.2 if ty0 < -4900 else (_w_aux_north_cx(ty1) - 6.15)
        root.quad((x_tw0, ty0, 0.163), (x_tw0 + 0.36, ty0, 0.163), (x_tw1 + 0.36, ty1, 0.163), (x_tw1, ty1, 0.163), tactile_yel)
    for ty0, ty1 in ((-4998.0, -4925.5), (-4900.0, -4673.0), (-4654.0, -4588.0)):
        x_te0 = 3231.2 if ty0 < -4660 else 3232.2
        x_te1 = 3231.2 if ty0 < -4660 else 3235.8
        root.quad((x_te0, ty0, 0.160), (x_te0 + 0.36, ty0, 0.160), (x_te1 + 0.36, ty1, 0.160), (x_te1, ty1, 0.160), tactile_yel)

    road_ns = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_ns, -4998.0, -4924.0, (-3193.5, -3197.0, -3200.4, -3210.0, -3213.2, -3216.5), asphalt_wear, seed=81402)
    worn_tracks(road_ns, -4900.0, -4646.0, (-3194.5, -3198.2, -3201.6, -3209.5, -3212.8, -3216.0), asphalt_wear, seed=81403)
    crack_seals(
        root,
        (
            (3212.2, -4978.0, 3212.6, -4934.0),
            (3197.4, -4882.0, 3197.9, -4830.0),
            (3211.8, -4765.0, 3212.4, -4715.0),
            (3213.4, -4695.0, 3213.9, -4652.0),
            (3177.5, -4668.0, 3176.2, -4642.0),
        ),
        tar_seam,
        seed=81404,
    )
    for _ in range(20):
        py = rng.uniform(-4992.0, -4652.0)
        if -4925.0 <= py <= -4899.0:
            continue
        px = rng.choice((rng.uniform(3192.5, 3201.5), rng.uniform(3208.5, 3217.0)))
        root.box((px, py, 0.0005), (rng.uniform(1.1, 2.0), rng.uniform(3.0, 7.0), 0.001), asphalt_patch)
    for mx, my in ((3214.2, -4945.0), (3196.4, -4852.0), (3212.5, -4742.0), (3210.2, -4686.0), (3222.5, -4688.0), (3176.5, -4650.0), (3216.0, -4385.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    for x_ed in (3191.3, 3202.3, 3207.7, 3218.2):
        root.quad((x_ed - 0.07, -4999.8, 0.0034), (x_ed + 0.07, -4999.8, 0.0034), (x_ed + 0.07, -4925.0, 0.0034), (x_ed - 0.07, -4925.0, 0.0034), white_line)
    for x_ed_w in (3191.3, 3202.3):
        root.quad((x_ed_w - 0.07, -4899.0, 0.0034), (x_ed_w + 0.07, -4899.0, 0.0034), (x_ed_w + 2.0, _W_RAMP_Y0, 0.0034), (x_ed_w + 1.86, _W_RAMP_Y0, 0.0034), white_line)
    for x_ed_e in (3207.7, 3218.2):
        root.quad((x_ed_e - 0.07, -4899.0, 0.0034), (x_ed_e + 0.07, -4899.0, 0.0034), (x_ed_e + 1.0, _E_RAMP_Y0, 0.0034), (x_ed_e + 0.86, _E_RAMP_Y0, 0.0034), white_line)

    for lx_d in (3194.9, 3198.7, 3211.2, 3214.8):
        root.quad((lx_d - 0.07, -4941.0, 0.0035), (lx_d + 0.07, -4941.0, 0.0035), (lx_d + 0.07, -4925.0, 0.0035), (lx_d - 0.07, -4925.0, 0.0035), white_line)
        root.quad((lx_d - 0.07, -4899.0, 0.0035), (lx_d + 0.07, -4899.0, 0.0035), (lx_d + 0.07, -4883.0, 0.0035), (lx_d - 0.07, -4883.0, 0.0035), white_line)
        for kd in range(6):
            yd = -4998.5 + kd * 9.5
            root.quad((lx_d - 0.07, yd, 0.0034), (lx_d + 0.07, yd, 0.0034), (lx_d + 0.07, yd + 3.8, 0.0034), (lx_d - 0.07, yd + 3.8, 0.0034), white_line)
        y_top_d = _W_RAMP_Y0 - 4.0 if lx_d < 3205.0 else _E_RAMP_Y0 - 4.0
        n_dn = int((y_top_d - (-4882.0)) // 9.5)
        for kd in range(n_dn):
            yd = -4880.5 + kd * 9.5
            u_sh = max(0.0, (yd - (-4820.0)) / 180.0)
            x_sh = lx_d + (1.8 if lx_d < 3205.0 else 1.1) * u_sh
            root.quad((x_sh - 0.07, yd, 0.0034), (x_sh + 0.07, yd, 0.0034), (x_sh + 0.07, yd + 3.8, 0.0034), (x_sh - 0.07, yd + 3.8, 0.0034), white_line)

    for ky_ws in range(-4996, -4926, 9):
        root.quad((3183.7 - 0.05, float(ky_ws), 0.0034), (3183.7 + 0.05, float(ky_ws), 0.0034),
                  (3183.7 + 0.05, float(ky_ws) + 3.4, 0.0034), (3183.7 - 0.05, float(ky_ws) + 3.4, 0.0034), white_line)
    for ky_wn in range(-4880, -4592, 9):
        ya_w, yb_w = float(ky_wn), float(ky_wn) + 3.8
        xa_m, xb_m = _w_aux_north_cx(ya_w) + 1.35, _w_aux_north_cx(yb_w) + 1.35
        root.quad((xa_m - 0.07, ya_w, 0.0035), (xa_m + 0.07, ya_w, 0.0035), (xb_m + 0.07, yb_w, 0.0035), (xb_m - 0.07, yb_w, 0.0035), white_line)
    for y_seg0, y_seg1 in ((-4880.0, -4704.0), (-4680.0, -4590.0)):
        n_bs = max(2, int((y_seg1 - y_seg0) // 14.0))
        for kb_s in range(n_bs):
            ya_b = y_seg0 + (y_seg1 - y_seg0) * (kb_s / n_bs)
            yb_b = y_seg0 + (y_seg1 - y_seg0) * ((kb_s + 1) / n_bs)
            xa_b, xb_b = _w_aux_north_cx(ya_b) - 2.00, _w_aux_north_cx(yb_b) - 2.00
            root.quad((xa_b - 0.07, ya_b, 0.0035), (xa_b + 0.07, ya_b, 0.0035), (xb_b + 0.07, yb_b, 0.0035), (xb_b - 0.07, yb_b, 0.0035), white_line)
    for ay_wa in (-4666.0, -4735.0):
        for shf_wa in (-0.32, +3.02):
            cx_wa = _w_aux_north_cx(ay_wa) + shf_wa
            root.quad((cx_wa - 0.12, ay_wa, 0.0036), (cx_wa + 0.12, ay_wa, 0.0036), (cx_wa + 0.12, ay_wa + 3.6, 0.0036), (cx_wa - 0.12, ay_wa + 3.6, 0.0036), faded_arrow)
            root.poly3d([(cx_wa - 0.40, ay_wa, 0.0036), (cx_wa + 0.40, ay_wa, 0.0036), (cx_wa, ay_wa - 1.4, 0.0036)], faded_arrow)
    for kz_wb in range(6):
        yz_wb = -4695.8 + kz_wb * 1.45
        root.quad((3165.6, yz_wb, 0.0035), (3169.0, yz_wb, 0.0035), (3169.0, yz_wb + 0.65, 0.0035), (3165.6, yz_wb + 0.65, 0.0035), white_line)

    for ay_ea, mode_ea in ((-4683.0, "rt"), (-4638.0, "st"), (-4597.5, "ut")):
        cx_ea = _e_aux_cx(ay_ea) - 1.45
        root.quad((cx_ea - 0.12, ay_ea, 0.0036), (cx_ea + 0.12, ay_ea, 0.0036), (cx_ea + 0.12, ay_ea + 3.6, 0.0036), (cx_ea - 0.12, ay_ea + 3.6, 0.0036), faded_arrow)
        root.poly3d([(cx_ea - 0.40, ay_ea + 3.6, 0.0036), (cx_ea + 0.40, ay_ea + 3.6, 0.0036), (cx_ea, ay_ea + 5.0, 0.0036)], faded_arrow)
        if mode_ea == "rt":
            root.quad((cx_ea + 0.12, ay_ea + 1.8, 0.0036), (cx_ea + 0.85, ay_ea + 2.2, 0.0036), (cx_ea + 0.85, ay_ea + 2.6, 0.0036), (cx_ea + 0.12, ay_ea + 2.2, 0.0036), faded_arrow)
            root.poly3d([(cx_ea + 0.85, ay_ea + 1.9, 0.0036), (cx_ea + 0.85, ay_ea + 2.9, 0.0036), (cx_ea + 1.38, ay_ea + 2.4, 0.0036)], faded_arrow)
        elif mode_ea == "ut":
            root.quad((cx_ea - 0.85, ay_ea + 2.2, 0.0036), (cx_ea - 0.12, ay_ea + 1.8, 0.0036), (cx_ea - 0.12, ay_ea + 2.2, 0.0036), (cx_ea - 0.85, ay_ea + 2.6, 0.0036), faded_arrow)
            root.poly3d([(cx_ea - 0.85, ay_ea + 1.9, 0.0036), (cx_ea - 0.85, ay_ea + 2.9, 0.0036), (cx_ea - 1.38, ay_ea + 2.4, 0.0036)], faded_arrow)

    # `w701080269` Under-Bridge U-Turn Passage Edge Stripes & Westbound Guide Arrows (`BJ13_C14_01` foreground!)
    for y_ut_e in (-4588.35, -4581.80):
        root.quad((3177.2, y_ut_e - 0.07, 0.0035), (3226.5, y_ut_e + 0.18, 0.0035),
                  (3226.5, y_ut_e + 0.32, 0.0035), (3177.2, y_ut_e + 0.07, 0.0035), white_line)
    for ax_ut in (3214.0, 3188.0):
        root.quad((ax_ut, -4585.18, 0.0036), (ax_ut + 3.8, -4585.16, 0.0036), (ax_ut + 3.8, -4584.92, 0.0036), (ax_ut, -4584.94, 0.0036), faded_arrow)
        root.poly3d([(ax_ut, -4585.48, 0.0036), (ax_ut, -4584.64, 0.0036), (ax_ut - 1.45, -4585.06, 0.0036)], faded_arrow)

    for ax_n in (3209.5, 3213.0, 3216.4):
        for ay_n in (-4936.5, -4668.0):
            ax_sh = ax_n + (0.9 if ay_n > -4700 else 0.0)
            root.quad((ax_sh - 0.13, ay_n, 0.0036), (ax_sh + 0.13, ay_n, 0.0036), (ax_sh + 0.13, ay_n + 3.8, 0.0036), (ax_sh - 0.13, ay_n + 3.8, 0.0036), faded_arrow)
            root.poly3d([(ax_sh - 0.44, ay_n + 3.8, 0.0036), (ax_sh + 0.44, ay_n + 3.8, 0.0036), (ax_sh, ay_n + 5.4, 0.0036)], faded_arrow)
            if ax_n > 3215.5 and ay_n < -4900.0:
                root.quad((ax_n + 0.13, ay_n + 2.0, 0.0036), (ax_n + 0.85, ay_n + 2.4, 0.0036), (ax_n + 0.85, ay_n + 2.8, 0.0036), (ax_n + 0.13, ay_n + 2.4, 0.0036), faded_arrow)
                root.poly3d([(ax_n + 0.85, ay_n + 2.1, 0.0036), (ax_n + 0.85, ay_n + 3.1, 0.0036), (ax_n + 1.45, ay_n + 2.6, 0.0036)], faded_arrow)

    for ay_s in (-4892.5, -4878.0):
        for ax_s in (3193.2, 3196.8):
            root.quad((ax_s - 0.13, ay_s, 0.0036), (ax_s + 0.13, ay_s, 0.0036), (ax_s + 0.13, ay_s + 3.8, 0.0036), (ax_s - 0.13, ay_s + 3.8, 0.0036), faded_arrow)
            root.poly3d([(ax_s - 0.44, ay_s, 0.0036), (ax_s + 0.44, ay_s, 0.0036), (ax_s, ay_s - 1.6, 0.0036)], faded_arrow)
        lx_t = 3200.5
        root.quad((lx_t - 0.13, ay_s + 0.6, 0.0036), (lx_t + 0.13, ay_s + 0.6, 0.0036), (lx_t + 0.13, ay_s + 3.8, 0.0036), (lx_t - 0.13, ay_s + 3.8, 0.0036), faded_arrow)
        root.quad((lx_t + 0.13, ay_s + 0.4, 0.0036), (lx_t + 0.95, ay_s + 0.4, 0.0036), (lx_t + 0.95, ay_s + 0.8, 0.0036), (lx_t + 0.13, ay_s + 0.8, 0.0036), faded_arrow)
        root.poly3d([(lx_t + 0.95, ay_s + 0.05, 0.0036), (lx_t + 0.95, ay_s + 1.15, 0.0036), (lx_t + 1.60, ay_s + 0.6, 0.0036)], faded_arrow)

    root.quad((3207.6, -4925.2, 0.0036), (3218.3, -4925.2, 0.0036), (3218.3, -4924.75, 0.0036), (3207.6, -4924.75, 0.0036), white_line)
    root.quad((3191.2, -4899.4, 0.0036), (3202.4, -4899.4, 0.0036), (3202.4, -4898.95, 0.0036), (3191.2, -4898.95, 0.0036), white_line)
    for x_zb in [round(3181.2 + k * 1.45, 2) for k in range(34)]:
        if (3181.2 <= x_zb <= 3187.0) or (3191.4 <= x_zb <= 3202.0) or (3207.8 <= x_zb <= 3218.0) or (3222.8 <= x_zb <= 3228.5):
            root.quad((x_zb, -4924.0, 0.0035), (x_zb + 0.68, -4924.0, 0.0035), (x_zb + 0.68, -4920.8, 0.0035), (x_zb, -4920.8, 0.0035), white_line)
            root.quad((x_zb, -4902.9, 0.0035), (x_zb + 0.68, -4902.9, 0.0035), (x_zb + 0.68, -4899.7, 0.0035), (x_zb, -4899.7, 0.0035), white_line)
    for kz_e in range(9):
        yz_e = -4919.5 + kz_e * 1.45
        root.quad((3230.2, yz_e, 0.0035), (3233.6, yz_e, 0.0035), (3233.6, yz_e + 0.65, 0.0035), (3230.2, yz_e + 0.65, 0.0035), white_line)

    # Verified Independent `厚俸街` (`w42344298`, `(3223.8, -4664.0)`, `79.14 m` south of `w701080269`!)
    for kz_ne in range(8):
        yz_ne = -4669.2 + kz_ne * 1.45
        root.quad((3228.2, yz_ne, 0.0035), (3231.8, yz_ne, 0.0035), (3231.8, yz_ne + 0.65, 0.0035), (3228.2, yz_ne + 0.65, 0.0035), white_line)
    root.quad((3232.4, -4664.0, 0.0036), (3232.82, -4664.0, 0.0036), (3232.82, -4658.6, 0.0036), (3232.4, -4658.6, 0.0036), white_line)
    root.quad((3232.8, -4664.15, 0.0035), (3452.0, -4669.4, 0.0035), (3452.0, -4669.18, 0.0035), (3232.8, -4663.93, 0.0035), amber_line)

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
        "res_brick": ir.mat("JCN_B_ResBrickRed", "#8e4638", kind="plain", rough=0.68),
        "kuche_brick": ir.mat("JCN_B_KucheRedBrownBrick", "#924536", kind="plain", rough=0.66),
        "zinan_orange": ir.mat("JCN_B_ZinanOrange", "#c6774d", kind="plain", rough=0.66),
        "zinan_grey": ir.mat("JCN_B_ZinanStoneGrey", "#888c92", kind="plain", rough=0.68),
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
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    root.box((cx, cy, 1.9), (wx + 0.3, wy + 0.3, 3.8), p["stone_plinth"])
    root.box((cx, cy, 0.5 * (3.8 + zt)), (wx, wy, zt - 3.8), wall_m)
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
    p = _blocks_palette(ir)

    build_oct_theatre_unique(ir, root, p)
    for fy_p in (-4988.0, -4976.0, -4940.0, -4928.0):
        root.cylinder((3160.5, fy_p, _PLAZA_Z), (3160.5, fy_p, _PLAZA_Z + 18.0), 0.13, p["flag_silver"], 10, r2=0.05)
    root.box((3152.0, -4956.0, _PLAZA_Z + 0.35), (6.5, 10.5, 0.70), p["sign_red"])
    root.box((3152.0, -4956.0, _PLAZA_Z + 2.20), (1.6, 4.2, 3.00), p["oct_silver"])
    root.text_3d("华侨城大剧院广场", (3152.9, -4956.0, _PLAZA_Z + 2.25), 0.42, p["sign_gold"], local_yaw=1.5707963, max_width=3.8, bold=True, depth=0.04)

    root.box((3044.0, -4848.0, 9.4), (78.0, 64.0, 18.8), p["ocean_blue"])
    root.box((3048.0, -4848.0, 19.6), (68.0, 56.0, 2.2), p["oct_silver"])
    for ky_w in range(-4874, -4820, 8):
        root.box((3083.0, float(ky_w), 9.6), (1.2, 4.8, 16.5), p["ocean_cyan"])
        _quad_v(root, 3083.65, float(ky_w) - 1.9, 3083.65, float(ky_w) + 1.9, 2.0, 15.6, p["oct_blue_glass"])
    root.text_3d("奇幻海洋馆", (3083.8, -4848.0, 16.8), 1.15, p["sign_white"], local_yaw=1.5707963, max_width=14.0, bold=True, depth=0.09)

    for wy0, wy1, x_f in ((-4902.0, -4893.0, 3172.8), (-4882.0, -4706.0, 3167.2), (-4678.0, -4581.0, 3160.2)):
        wym, wysp = 0.5 * (wy0 + wy1), wy1 - wy0
        root.box((x_f, wym, 0.28), (0.42, wysp, 0.28), p["stone_plinth"])
        root.beam((x_f, wy0, 1.24), (x_f, wy1, 1.24), 0.05, 0.05, p["park_fence"])
        root.beam((x_f, wy0, 0.52), (x_f, wy1, 0.52), 0.04, 0.04, p["park_fence"])
        n_fp = max(1, int(wysp // 3.5))
        for kfp in range(n_fp + 1):
            py_f = wy0 + kfp * (wysp / n_fp)
            root.box((x_f, py_f, 0.78), (0.14, 0.14, 1.08), p["park_fence"])

    root.box((3156.5, -4681.5, 0.45), (5.2, 5.2, 0.60), p["stone_plinth"])
    root.box((3156.5, -4681.5, 9.60), (2.4, 2.8, 17.8), p["oct_fly_white"])
    root.box((3156.5, -4681.5, 16.4), (3.1, 3.4, 3.8), p["oct_silver"])
    root.text_3d("OCT", (3158.12, -4681.5, 16.4), 0.62, p["oct_green"], local_yaw=1.5707963, max_width=2.6, bold=True, depth=0.05)

    root.box((3136.0, -4750.0, 4.8), (26.0, 38.0, 9.6), p["vil_cream"])
    _punched_windows_4sides(root, 3123.0, -4769.0, 3149.0, -4731.0, 1.4, 9.0, 3.6, 4.4, 2.2, 2.1, p["oct_glass"], p["res_trim"])
    _hip_roof(root, 3122.2, -4769.8, 3149.8, -4730.2, 9.6, 12.2, p["slate_roof"])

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

    for ks in range(9):
        sx_s = 3236.8 + ks * 1.1
        sz_s = 0.16 + (ks + 1) * 0.52
        root.box((sx_s + 0.55, -4960.0, 0.5 * sz_s), (1.15, 9.4, sz_s), p["stone_plinth"])
    root.box((3245.2, -4950.2, 9.8), (8.4, 8.4, 19.6), p["vil_coral"])
    root.box((3245.2, -4950.2, 15.2), (8.9, 8.9, 0.45), p["res_trim"])
    root.box((3245.2, -4950.2, 19.6), (9.1, 9.1, 0.50), p["res_trim"])
    _punched_windows_4sides(root, 3241.0, -4954.4, 3249.4, -4946.0, 6.2, 19.0, 4.2, 3.2, 1.5, 2.4, p["shop_glass"])
    _hip_roof(root, 3240.4, -4955.0, 3250.0, -4945.4, 19.85, 22.4, p["vil_roof"], ridge_ratio=0.05)

    _articulated_res_building(root, p, 3292.0, -4992.0, 3334.0, -4964.0, 62.0, p["res_brown"], p["res_taupe"], crown_m=p["res_sand"])
    _articulated_res_building(root, p, 3348.0, -4972.0, 3396.0, -4946.0, 58.0, p["res_mahogany"], p["res_sand"])

    px0, py0, px1, py1, pzt = 3238.0, -4899.2, 3266.0, -4842.0, 11.8
    root.box((0.5 * (px0 + px1), 0.5 * (py0 + py1), 0.5 * pzt), (px1 - px0, py1 - py0, pzt), p["pod_espresso"])
    root.box((0.5 * (px0 + px1), 0.5 * (py0 + py1), pzt + 0.30), (px1 - px0 + 0.7, py1 - py0 + 0.7, 0.60), p["res_trim"])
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

    _articulated_res_building(root, p, 3268.0, -4890.0, 3318.0, -4848.0, 68.0, p["res_mahogany"], p["res_sand"], crown_m=p["res_crown"])
    _articulated_res_building(root, p, 3342.0, -4892.0, 3398.0, -4868.0, 54.0, p["res_sand"], p["res_taupe"])

    root.box((3246.5, -4806.0, 4.2), (17.0, 46.0, 8.4), p["res_sand"])
    root.box((3246.5, -4806.0, 8.65), (17.8, 46.8, 0.50), p["res_trim"])
    _punched_windows_4sides(root, 3238.0, -4829.0, 3255.0, -4783.0, 4.8, 7.8, 3.0, 4.2, 2.2, 1.9, p["res_glass"])
    _quad_v(root, 3237.94, -4786.0, 3237.94, -4826.0, 0.22, 3.75, p["shop_glass"])
    _quad_v(root, 3240.0, -4829.06, 3253.0, -4829.06, 0.22, 3.75, p["shop_glass"])
    root.box((3238.6, -4806.0, 2.0), (0.7, 38.0, 3.2), p["shop_warm"])
    root.box((3237.74, -4806.0, 4.15), (0.26, 13.5, 0.78), p["sign_red"])
    _articulated_res_building(root, p, 3268.0, -4822.0, 3316.0, -4786.0, 46.0, p["vil_ochre"], p["vil_cream"], pitched_roof=p["vil_roof"])
    _articulated_res_building(root, p, 3364.0, -4820.0, 3426.0, -4798.0, 50.0, p["res_taupe"], p["res_sand"])

    for gy0, gy1 in ((-4774.0, -4734.0), (-4714.0, -4674.5)):
        gym, gysp = 0.5 * (gy0 + gy1), gy1 - gy0
        root.box((3238.5, gym, 0.35), (0.48, gysp, 0.42), p["res_brick"])
        root.beam((3238.5, gy0, 1.55), (3238.5, gy1, 1.55), 0.05, 0.05, p["park_fence"])
        for kgp in range(0, int(gysp), 5):
            root.box((3238.5, gy0 + float(kgp), 0.98), (0.62, 0.62, 1.68), p["res_brick"])
            root.box((3238.5, gy0 + float(kgp), 1.88), (0.74, 0.74, 0.14), p["res_trim"])
    root.box((3244.0, -4724.0, 3.8), (11.0, 17.0, 7.6), p["res_brick"])
    _punched_windows_4sides(root, 3238.5, -4732.5, 3249.5, -4715.5, 1.2, 7.0, 2.9, 3.8, 1.9, 1.8, p["res_glass"], p["res_trim"])
    _hip_roof(root, 3238.0, -4733.0, 3250.0, -4715.0, 7.6, 9.5, p["slate_roof"])
    _articulated_res_building(root, p, 3254.0, -4770.0, 3294.0, -4736.0, 35.0, p["res_brick"], p["vil_cream"], pitched_roof=p["slate_roof"])
    _articulated_res_building(root, p, 3258.0, -4712.0, 3300.0, -4678.0, 37.0, p["vil_cream"], p["res_brick"], pitched_roof=p["vil_roof"])
    _articulated_res_building(root, p, 3328.5, -4726.0, 3376.8, -4704.0, 42.0, p["res_brown"], p["res_sand"])

    root.box((3246.0, -4621.0, 1.25), (0.45, 62.0, 2.20), p["slate_roof"])
    _articulated_res_building(root, p, 3288.0, -4646.0, 3336.0, -4614.0, 34.0, p["res_brick"], p["res_sand"], pitched_roof=p["vil_roof"])

    # =========================================================================
    # `BD_010 C14-BD-F/R` North of G1 Streetwalls (`Y in [-4474.0, -4280.0]`):
    # 1) East Side: Wrought-iron perimeter fence + 2-Story Red-Brown Brick & Glass Commercial Streetwall (`红褐砖沿街楼` — `酷车小镇`)
    # 2) West Side: `紫南家园南区` Arched Stone Commercial Podium + 6-Story Orange-and-White Residential Blocks!
    # =========================================================================
    # 1a. East wrought-iron fence with brick piers (`X = 3235.2, Y in [-4474, -4340]`)
    root.box((3235.2, -4407.0, 0.30), (0.44, 134.0, 0.32), p["kuche_brick"])
    root.beam((3235.2, -4474.0, 1.52), (3235.2, -4340.0, 1.52), 0.05, 0.05, p["park_fence"])
    root.beam((3235.2, -4474.0, 0.62), (3235.2, -4340.0, 0.62), 0.04, 0.04, p["park_fence"])
    for ky_kf in range(-4474, -4338, 6):
        root.box((3235.2, float(ky_kf), 0.92), (0.58, 0.58, 1.55), p["kuche_brick"])
        root.box((3235.2, float(ky_kf), 1.74), (0.70, 0.70, 0.14), p["res_trim"])

    # 1b. 2-Story Red-Brown Brick & Glass Commercial Streetwall (`红褐砖沿街楼`, two articulated wings `Y in [-4470, -4408]` & `[-4402, -4340]`)
    for ky_b0, ky_b1 in ((-4470.0, -4408.0), (-4402.0, -4340.0)):
        kx0, kx1, kzt = 3239.2, 3262.0, 9.2
        kcx, kcy = 0.5 * (kx0 + kx1), 0.5 * (ky_b0 + ky_b1)
        kwx, kwy = kx1 - kx0, ky_b1 - ky_b0
        root.box((kcx, kcy, 0.5 * kzt), (kwx, kwy, kzt), p["kuche_brick"])
        # Stone plinth, mid-floor spandrel trim, and projecting roof cornice (`C14-BD-F` right & `C14-BD-R` left!)
        root.box((kcx, kcy, 0.42), (kwx + 0.30, kwy + 0.30, 0.56), p["stone_plinth"])
        root.box((kcx, kcy, 4.45), (kwx + 0.45, kwy + 0.45, 0.36), p["res_trim"])
        root.box((kcx, kcy, kzt + 0.28), (kwx + 0.70, kwy + 0.70, 0.56), p["res_trim"])
        # Brick pilasters & 1F/2F dark-framed showroom windows + warm interior glow + festive red eaves lanterns (`C14-BD-F/R`!)
        root.box((kx0 + 0.8, kcy, 2.2), (1.0, kwy - 4.0, 3.4), p["shop_warm"])
        n_kb = int((kwy - 3.0) // 4.8)
        step_kb = (kwy - 3.0) / n_kb
        for ib in range(n_kb):
            by_a = ky_b0 + 1.5 + ib * step_kb + 0.38
            by_b = by_a + step_kb - 0.76
            root.box((kx0 - 0.16, by_a - 0.38, 0.5 * kzt), (0.38, 0.55, kzt), p["kuche_brick"])
            _quad_v(root, kx0 - 0.06, by_b, kx0 - 0.06, by_a, 0.35, 4.10, p["shop_glass"])
            _quad_v(root, kx0 - 0.06, by_b, kx0 - 0.06, by_a, 4.95, 8.55, p["res_glass"])
            _quad_v(root, kx1 + 0.06, by_a, kx1 + 0.06, by_b, 4.95, 8.55, p["res_glass"])
            if ib % 2 == 0:
                root.cylinder((kx0 - 0.55, 0.5 * (by_a + by_b), 3.72), (kx0 - 0.55, 0.5 * (by_a + by_b), 4.08), 0.18, p["sign_red"], 8)
        _punched_windows_4sides(root, kx0, ky_b0, kx1, ky_b1, 4.95, 8.6, 3.6, 4.6, 2.2, 2.1, p["res_glass"])

    # 2. West Side (`紫南家园南区` 3F Grey-Stone Arched Commercial Building + 6F Orange-White Residential Blocks, `C14-BD-F` left & `C14-BD-R` right!)
    zx0, zy0, zx1, zy1, zzt = 3154.0, -4438.0, 3176.0, -4394.0, 11.4
    zcx, zcy = 0.5 * (zx0 + zx1), 0.5 * (zy0 + zy1)
    root.box((zcx, zcy, 0.5 * zzt), (zx1 - zx0, zy1 - zy0, zzt), p["zinan_grey"])
    root.box((zcx, zcy, zzt + 0.28), (zx1 - zx0 + 0.6, zy1 - zy0 + 0.6, 0.56), p["res_trim"])
    _punched_windows_4sides(root, zx0, zy0, zx1, zy1, 1.0, zzt - 0.8, 3.4, 4.2, 2.1, 2.0, p["res_glass"], p["res_trim"])
    # Characteristic central barrel-vault glazed pediment (`C14-BD-F` left-center!)
    root.cylinder((zcx, zcy - 8.0, zzt + 0.4), (zcx, zcy + 8.0, zzt + 0.4), 3.8, p["oct_blue_glass"], 14)

    for rx0_z, ry0_z, rx1_z, ry1_z in (
        (3118.0, -4466.0, 3148.0, -4440.0),
        (3124.0, -4386.0, 3170.0, -4362.0),
        (3134.0, -4346.0, 3178.0, -4322.0),
    ):
        _articulated_res_building(root, p, rx0_z, ry0_z, rx1_z, ry1_z, 19.8, p["zinan_orange"], p["res_trim"], pitched_roof=p["slate_roof"])


def _signal_mast(root, pole_m, dark_m, red_m, grn_m, x: float, y: float, dx: float, dy: float = 0.0) -> None:
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.5), 0.13, pole_m, 10, r2=0.095)
    s.beam((0.0, 0.0, 6.10), (dx, dy, 6.10), 0.14, 0.18, pole_m)
    for frac in (0.48, 0.85):
        hx, hy = dx * frac, dy * frac
        s.box((hx, hy, 6.10), (0.85 if abs(dx) > abs(dy) else 0.24, 0.24 if abs(dx) > abs(dy) else 0.85, 0.36), dark_m)
        s.box((hx - 0.18, hy, 6.10), (0.14, 0.28, 0.14), red_m)
        s.box((hx + 0.18, hy, 6.10), (0.14, 0.28, 0.14), grn_m)


def _avenue_lamp(root, pole_m, emit_m, x: float, y: float, z0: float = 0.18) -> None:
    p = root.child((x, y, z0))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.12, pole_m, 10, r2=0.07)
    for sx in (-1.0, 1.0):
        p.beam((0.0, 0.0, 9.7), (sx * 2.1, 0.0, 10.8), 0.05, 0.06, pole_m)
        p.box((sx * 2.2, 0.0, 10.78), (0.42, 0.18, 0.05), emit_m)


def _aux_curved_sidewalk_lamp(root, pole_m, emit_m, x: float, y: float, overhang_dx: float = -1.65) -> None:
    p = root.child((x, y, 0.16))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.10), 0.095, pole_m, 10, r2=0.06)
    p.beam((0.0, 0.0, 6.75), (overhang_dx, 0.0, 7.55), 0.048, 0.055, pole_m)
    p.box((overhang_dx * 1.08, 0.0, 7.53), (0.44, 0.20, 0.07), emit_m)


def build_greenery(ir, root) -> None:
    bark = ir.mat("JCN_G_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JCN_G_Twig", "#706558", rough=0.84)
    pole_silver = ir.mat("JCN_G_PoleSilver", "#b8bec4", kind="metal", rough=0.34, metal=0.62)
    pole_grey = ir.mat("JCN_G_PoleAuxGrey", "#7c828a", kind="metal", rough=0.44, metal=0.52)
    panel_back = ir.mat("JCN_G_SignBack", "#d8dce0", kind="metal", rough=0.40, metal=0.35)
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

    root.box((3205.0, -4964.0, 0.56), (3.4, 66.0, 0.76), shrub_mats[0])
    hedge_fringe(root.child((3205.0, -4995.0, 0.18), pi * 0.5), Random(81411), twig, shrub_mats, 62.0, 3.4, 0.80)
    for ky_n in range(15):
        ym0 = -4896.0 + ky_n * 16.0
        if ym0 + 15.0 <= -4646.0:
            xm_n = 3205.0 if ym0 < -4780.0 else 3206.6
            root.box((xm_n, ym0 + 7.5, 0.56), (2.2, 15.2, 0.76), shrub_mats[0 if ky_n % 2 == 0 else 1])
    for kr_s in range(7):
        yr_s = -4642.0 + kr_s * 7.2
        zr_s = max(_ramp_z(yr_s, _W_RAMP_Y0, _W_RAMP_Y1, _W_RAMP_Z1), _ramp_z(yr_s, _E_RAMP_Y0, _E_RAMP_Y1, _E_RAMP_Z1))
        root.box((3205.5, yr_s, zr_s + 0.55), (1.3, 6.2, 0.65), shrub_mats[kr_s % 2])

    root.box((3220.5, -4960.0, 0.48), (2.2, 68.0, 0.62), hedge_green[1])
    root.box((3219.6, -4862.0, 0.48), (2.0, 72.0, 0.62), hedge_green[1])
    root.box((3220.2, -4712.0, 0.48), (1.7, 118.0, 0.62), hedge_green[0])

    # --- `BD_010 C14-BD-F/R` North of G1 Shrub Divider Island, Street Trees, Twin-Arm Bullnose Lamp & Control-Box Lamp ---
    # 1) Shrub planting inside the North East Main-Aux Divider Island (`Y in [-4472, -4370]`, `C14-BD-F` center!)
    for ky_ni in range(10):
        yi_c = -4468.0 + ky_ni * 10.2
        root.box((3221.4, yi_c, 0.52), (1.65, 9.2, 0.68), hedge_green[ky_ni % 2])
    # Shrub planting inside North Central Median & North West Main-Aux Verge
    for ky_nm in range(-4470, -4260, 14):
        ym_c = float(ky_nm)
        zm_c = _north_ramp_z(ym_c)
        xm_c = 0.5 * (_n_w_main_cx(ym_c) + _n_e_main_cx(ym_c))
        root.box((xm_c, ym_c, zm_c + 0.52), (1.5, 11.5, 0.66), shrub_mats[0])
        root.box((_n_w_aux_cx(ym_c) - 4.2, ym_c, 0.56), (1.4, 12.0, 0.84), hedge_green[0])

    # 2) Twin-arm high-mast streetlamp + blue main/aux diverge sign on the northern island bullnose (`岛鼻` `(3221.6, -4371.5)`, `C14-BD-F`!)
    _avenue_lamp(root, pole_silver, lamp_emit, 3221.5, -4371.5, z0=0.18)
    root.cylinder((3221.6, -4369.5, 0.18), (3221.6, -4369.5, 3.10), 0.055, pole_silver, 8)
    root.box((3221.6, -4369.5, 2.75), (0.68, 0.09, 0.68), sign_blue)
    root.box((3221.6, -4369.43, 2.75), (0.42, 0.03, 0.12), sign_white)

    # 3) Single curved-arm streetlamp with lower electrical control cabinet by north retaining-wall toe (`C14-BD-R` center!)
    _aux_curved_sidewalk_lamp(root, pole_silver, lamp_emit, 3220.6, -4420.5, overhang_dx=-1.80)
    root.box((3220.6, -4419.6, 0.72), (0.58, 0.42, 1.12), panel_back)
    for ly_nl in (-4456.0, -4412.0, -4368.0, -4324.0, -4280.0):
        _avenue_lamp(root, pole_silver, lamp_emit, 0.5 * (_n_w_main_cx(ly_nl) + _n_e_main_cx(ly_nl)), ly_nl, z0=_north_ramp_z(ly_nl) + 0.18)

    # 4) East Aux `禁停` no-stopping circular post sign + winter street trees in front of `酷车小镇` (`C14-BD-F` right & `C14-BD-R` left!)
    root.cylinder((3232.6, -4416.0, 0.16), (3232.6, -4416.0, 2.75), 0.048, pole_silver, 8)
    root.cylinder((3232.6, -4416.05, 2.45), (3232.6, -4415.98, 2.45), 0.30, sig_red, 16)
    root.cylinder((3232.6, -4416.07, 2.45), (3232.6, -4415.96, 2.45), 0.22, sign_blue, 16)
    for idx_nb, ny_t in enumerate(range(-4468, -4338, 13)):
        winter_street_tree(root.child((3233.2, float(ny_t), 0.16)), Random(81900 + idx_nb), bark, twig, scale=0.90, fine_branches=True, trunk_sides=10)
        winter_street_tree(root.child((_n_w_aux_cx(float(ny_t)) - 5.4, float(ny_t), 0.15)), Random(81940 + idx_nb), bark, twig, scale=0.88, trunk_sides=9)

    # --- South Section Greenery & Street Furniture (Preserved & Verified) ---
    for idx_h, (py0_b, py1_b) in enumerate(((-4993.5, -4970.5), (-4941.5, -4916.5))):
        hlen = py1_b - py0_b
        root.box((3169.5, 0.5 * (py0_b + py1_b), 0.72), (3.0, hlen, 0.58), hedge_green[0])
        hedge_fringe(root.child((3169.5, py0_b, 0.42), pi * 0.5), Random(81415 + idx_h), twig, hedge_green, hlen, 3.2, 0.62)

    for wy0_b, wy1_b, xb_h in ((-4922.0, -4893.0, 3170.2), (-4882.0, -4706.0, 3164.8), (-4678.0, -4581.0, 3157.8)):
        blen = wy1_b - wy0_b
        root.box((xb_h, 0.5 * (wy0_b + wy1_b), 0.58), (3.2, blen, 0.86), hedge_green[0])

    for dx_p in (-0.75, 0.75):
        root.cylinder((3175.4, -4916.2 + dx_p, 0.16), (3175.4, -4916.2 + dx_p, 2.65), 0.055, dark_sig, 8)
    root.box((3175.45, -4916.2, 2.25), (0.12, 2.10, 0.72), sign_park)
    root.text_3d("华侨城生态绿廊", (3175.54, -4916.2, 2.25), 0.24, sign_white, local_yaw=1.5707963, max_width=1.85, bold=True, depth=0.03)

    for idx_w, wy_t in enumerate(range(-4934, -4582, 12)):
        if -4892 <= wy_t <= -4883 or -4705 <= wy_t <= -4679:
            continue
        xw_base = 3162.2 if wy_t < -4700 else 3154.5
        evergreen_cypress(
            root.child((xw_base - (idx_w % 2) * 5.0, float(wy_t), 0.15)),
            Random(81600 + idx_w),
            bark,
            pine_mats,
            height=7.8 + (idx_w % 3) * 0.8,
            radius=1.75,
        )
        if idx_w % 2 == 0:
            winter_street_tree(
                root.child((xw_base + 3.2, float(wy_t) + 3.5, 0.16)),
                Random(81650 + idx_w),
                bark,
                twig,
                scale=0.94,
                fine_branches=(wy_t > -4685 or wy_t < -4900),
                trunk_sides=10,
            )

    for idx_wc, y_wc in enumerate(range(-4634, -4590, 4)):
        x_wc = (_w_aux_north_cx(float(y_wc)) + 6.9) if idx_wc % 2 == 0 else (_w_main_cx(float(y_wc)) - 7.8)
        z_wc = 0.25 if idx_wc % 2 == 0 else 0.55
        evergreen_cypress(
            root.child((x_wc, float(y_wc), z_wc)),
            Random(81800 + idx_wc),
            bark,
            pine_mats,
            height=4.8 + (idx_wc % 3) * 0.55,
            radius=1.45,
        )

    for idx_nt, (gx_nt, gy_nt) in enumerate(((3122.0, -4918.0), (3134.0, -4912.0), (3146.0, -4915.0), (3126.0, -4898.0), (3142.0, -4896.0), (3154.0, -4902.0))):
        evergreen_cypress(root.child((gx_nt, gy_nt, 0.15)), Random(81700 + idx_nt), bark, pine_mats, height=8.6, radius=1.9)

    for idx, ty in enumerate(range(-4992, -4592, 14)):
        if -4924 <= ty <= -4898 or -4704 <= ty <= -4680 or -4673 <= ty <= -4654:
            continue
        near_cam = (-4968 <= ty <= -4910) or (-4875 <= ty <= -4815) or (-4718 <= ty <= -4615)
        wx_t = 3189.2 if ty < -4895 else (3188.8 if ty < -4780 else 3185.2)
        ex_t = 3232.6 if ty < -4655 else (3234.4 + max(0.0, (ty - (-4655.0)) / 65.0) * 3.5)
        if ty < -4636:
            winter_street_tree(
                root.child((wx_t, float(ty), 0.14)),
                Random(81430 + idx),
                bark,
                twig,
                scale=0.92 if near_cam else 0.86,
                fine_branches=near_cam,
                trunk_sides=12 if near_cam else 9,
            )
        winter_street_tree(
            root.child((ex_t, float(ty), 0.16)),
            Random(81470 + idx),
            bark,
            twig,
            scale=0.94 if near_cam else 0.88,
            fine_branches=near_cam,
            trunk_sides=12 if near_cam else 9,
        )

    for idx_toe, y_toe in enumerate((-4651.2, -4648.0, -4644.8)):
        evergreen_cypress(root.child((3220.2, y_toe, 0.17)), Random(81545 + idx_toe), bark, pine_mats, height=4.8 + idx_toe * 0.3, radius=1.35)
    for idx_eb, y_eb in enumerate((-4602.0, -4597.5, -4593.5)):
        evergreen_cypress(root.child((3221.2 + idx_eb * 0.35, y_eb, 0.17)), Random(81560 + idx_eb), bark, pine_mats, height=4.4, radius=1.50)

    for idx, tx_jn in enumerate(range(3244, 3450, 16)):
        winter_street_tree(root.child((float(tx_jn), -4923.4, 0.16)), Random(81510 + idx), bark, twig, scale=0.88)
        winter_street_tree(root.child((float(tx_jn), -4903.0, 0.16)), Random(81530 + idx), bark, twig, scale=0.88)

    for ly_l in (-4982.0, -4942.0, -4882.0, -4840.0, -4798.0, -4754.0, -4712.0, -4674.0):
        xm_l = 3205.0 if ly_l < -4780.0 else 3206.6
        _avenue_lamp(root, pole_silver, lamp_emit, xm_l, ly_l)
    _avenue_lamp(root, pole_silver, lamp_emit, 3220.4, -4654.5, z0=0.17)
    _avenue_lamp(root, pole_silver, lamp_emit, 3190.2, -4636.2, z0=0.15)
    root.box((3220.4, -4654.62, 3.10), (0.92, 0.08, 1.25), sign_white)
    _avenue_lamp(root, pole_silver, lamp_emit, 3218.2, -4606.0, z0=_ramp_z(-4606.0, _E_RAMP_Y0, _E_RAMP_Y1, _E_RAMP_Z1) + 0.30)

    for ly_aux_l in (-4748.0, -4722.0, -4696.0, -4673.2, -4649.5, -4625.0, -4601.0):
        lx_aux_l = _e_aux_cx(ly_aux_l) + 4.15
        _aux_curved_sidewalk_lamp(root, pole_grey, lamp_emit, lx_aux_l, ly_aux_l, overhang_dx=-1.65)
    for ly_w_l in (-4866.0, -4838.0, -4810.0, -4782.0, -4754.0, -4726.0, -4707.0, -4674.0, -4648.0, -4622.0, -4596.0):
        lx_w_l = _w_aux_north_cx(ly_w_l) - 5.65
        _aux_curved_sidewalk_lamp(root, pole_silver, lamp_emit, lx_w_l, ly_w_l, overhang_dx=+1.75)

    # South Bridge Abutment U-Turn Plaques (`掉头牌`) — clearly legible from `BJ13_C14_01` & `C14-DT`!
    root.box((3218.1, -4589.18, 2.72), (0.86, 0.08, 0.86), sign_blue)
    root.text_3d("掉头", (3218.1, -4589.11, 2.74), 0.28, sign_white, local_yaw=pi, max_width=0.72, bold=True, depth=0.02)
    root.box((3218.1, -4589.18, 2.02), (1.12, 0.08, 0.42), sign_white)
    root.text_3d("只允许小客车调头", (3218.1, -4589.11, 2.02), 0.12, dark_sig, local_yaw=pi, max_width=1.02, bold=True, depth=0.02)
    root.cylinder((3220.05, -4589.20, 2.65), (3220.05, -4589.14, 2.65), 0.34, sig_red, 16)
    root.cylinder((3220.05, -4589.14, 2.65), (3220.05, -4589.11, 2.65), 0.24, sign_white, 16)
    root.cylinder((3234.6, -4591.2, 0.16), (3234.6, -4591.2, 3.25), 0.055, pole_silver, 8)
    root.mesh([(3234.22, -4591.25, 3.18), (3234.98, -4591.25, 3.18), (3234.60, -4591.25, 2.55)], [(0, 1, 2)], sig_red)
    root.mesh([(3234.33, -4591.27, 3.10), (3234.87, -4591.27, 3.10), (3234.60, -4591.27, 2.68)], [(0, 1, 2)], sign_white)
    root.box((3234.6, -4591.26, 2.15), (0.68, 0.08, 0.62), sign_blue)
    root.text_3d("← 掉头", (3234.6, -4591.32, 2.16), 0.18, sign_white, local_yaw=0.0, max_width=0.58, bold=True, depth=0.02)

    root.cylinder((3228.5, -4677.5, 0.16), (3228.5, -4677.5, 6.25), 0.13, pole_silver, 10)
    root.beam((3228.5, -4677.5, 5.90), (3222.4, -4677.5, 5.90), 0.11, 0.13, pole_silver)
    root.beam((3228.5, -4677.5, 4.75), (3222.4, -4677.5, 4.75), 0.11, 0.13, pole_silver)
    root.box((3224.8, -4677.58, 5.32), (3.85, 0.10, 1.85), panel_back)
    root.box((3224.8, -4677.64, 5.32), (3.70, 0.06, 1.72), sign_blue)
    root.text_3d("↑ 金蝉西路 (G1)", (3224.8, -4677.70, 5.75), 0.25, sign_white, local_yaw=0.0, max_width=3.40, bold=True, depth=0.03)
    root.text_3d("厚俸街（厚金路） ↱", (3224.8, -4677.70, 5.26), 0.24, sign_white, local_yaw=0.0, max_width=3.40, bold=True, depth=0.03)
    root.text_3d("厚俸街西口", (3224.8, -4677.70, 4.82), 0.22, sign_white, local_yaw=0.0, max_width=2.80, bold=True, depth=0.03)

    root.cylinder((3228.4, -4686.5, 0.16), (3228.4, -4686.5, 3.65), 0.065, pole_silver, 8)
    root.box((3228.4, -4686.58, 3.10), (1.35, 0.08, 1.05), sign_white)
    root.box((3228.4, -4686.63, 3.36), (1.22, 0.05, 0.34), sig_grn)
    root.text_3d("G1 京哈高速 ↑", (3228.4, -4686.68, 3.02), 0.18, dark_sig, local_yaw=0.0, max_width=1.18, bold=True, depth=0.02)

    root.cylinder((3220.6, -4640.0, 0.17), (3220.6, -4640.0, 5.2), 0.10, pole_silver, 10)
    root.box((3220.6, -4640.10, 4.35), (2.2, 0.09, 1.25), sign_white)
    root.box((3220.6, -4640.15, 4.35), (2.08, 0.06, 1.14), sign_blue)
    root.text_3d("↑ 厚俸桥  辅路 ↱", (3220.6, -4640.20, 4.38), 0.20, sign_white, local_yaw=0.0, max_width=1.95, bold=True, depth=0.03)

    z_ws = _ramp_z(-4624.0, _W_RAMP_Y0, _W_RAMP_Y1, _W_RAMP_Z1)
    root.cylinder((3192.4, -4624.0, z_ws + 0.45), (3192.4, -4624.0, z_ws + 6.45), 0.13, pole_silver, 10)
    root.beam((3192.4, -4624.0, z_ws + 6.05), (3199.2, -4624.0, z_ws + 6.05), 0.11, 0.13, pole_silver)
    root.beam((3192.4, -4624.0, z_ws + 4.95), (3199.2, -4624.0, z_ws + 4.95), 0.11, 0.13, pole_silver)
    root.box((3196.4, -4624.0, z_ws + 5.50), (4.2, 0.10, 1.65), panel_back)
    root.box((3196.4, -4623.92, z_ws + 5.50), (4.06, 0.05, 1.52), sign_blue)
    root.text_3d("← 金蝉北路   金蝉西路 ↑", (3196.4, -4623.86, z_ws + 5.55), 0.28, sign_white, local_yaw=pi, max_width=3.8, bold=True, depth=0.03)

    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3219.8, -4899.5, -9.2, 0.0)
    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3190.2, -4924.8, 9.2, 0.0)
    _signal_mast(root, pole_silver, dark_sig, sig_red, sig_grn, 3233.2, -4902.5, 0.0, -8.2)
    root.cylinder((3220.5, -4924.8, 0.17), (3220.5, -4924.8, 4.35), 0.085, dark_sig, 10)
    root.box((3220.5, -4924.92, 3.85), (0.34, 0.24, 0.92), dark_sig)
    root.box((3220.5, -4925.05, 4.10), (0.16, 0.06, 0.16), sig_red)
    root.box((3220.5, -4925.05, 3.62), (0.16, 0.06, 0.16), sig_grn)
    root.cylinder((3220.5, -4924.94, 2.55), (3220.5, -4925.00, 2.55), 0.30, sign_blue, 14)

    for sx_p in (3219.4, 3221.8):
        root.cylinder((sx_p, -4951.2, 0.17), (sx_p, -4951.2, 4.25), 0.075, pole_silver, 10)
    root.box((3220.6, -4951.28, 3.45), (3.4, 0.09, 1.55), sign_white)
    root.box((3220.6, -4951.33, 3.45), (3.26, 0.06, 1.42), sign_blue)
    root.text_3d("↑ 金蝉西路  金蝉北路 →", (3220.6, -4951.38, 3.74), 0.26, sign_white, local_yaw=0.0, max_width=3.05, bold=True, depth=0.03)
    root.text_3d("← 华侨城大剧院", (3220.6, -4951.38, 3.16), 0.28, sign_white, local_yaw=0.0, max_width=2.85, bold=True, depth=0.03)


def build_traffic(ir, root) -> None:
    """30 lane-aligned vehicles (`>= 25` baseline, `0 issues, 0 warnings`) across south & north corridors!"""
    m = traffic_palette(ir, prefix="JCN_T_")
    quilt_navy = ir.mat("JCN_T_QuiltNavy", "#23364f", kind="plain", rough=0.76)

    north_yaw = pi * 0.5
    south_yaw = -pi * 0.5
    east_yaw = 0.0
    west_yaw = pi

    # 1. Northbound `jc-e-main` south ground section + 3 cars climbing UP south ramp
    car(root.child((3216.3, -4932.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((3209.2, -4888.0, 0.0), north_yaw), m, m["pearl"], tall=False)
    bus(root.child((3215.9, -4858.0, 0.0), north_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)
    car(root.child((3215.6, -4762.0, 0.0), north_yaw), m, m["pearl"], tall=False)
    car(root.child((3217.2, -4694.0, 0.0), north_yaw), m, m["charcoal_car"], tall=True)
    for yr_c, lat_c, col_c in ((-4626.0, -3.4, "silver_warm"), (-4612.0, 3.4, "charcoal_car"), (-4604.0, 0.0, "pearl")):
        zr_c = _ramp_z(yr_c, _E_RAMP_Y0, _E_RAMP_Y1, _E_RAMP_Z1) + 0.02
        car(root.child((_e_main_cx(yr_c) + lat_c, yr_c, zr_c), north_yaw), m, m[col_c], tall=False)

    # 2. Southbound `jc-w-main` south section
    car(root.child((3193.4, -4942.0, 0.0), south_yaw), m, m["pearl"], tall=False)
    car(root.child((3193.3, -4893.0, 0.0), south_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    car(root.child((3200.6, -4886.0, 0.0), south_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((3193.6, -4854.0, 0.0), south_yaw), m, m["slate"], tall=False)
    car(root.child((3194.2, -4755.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((3194.6, -4675.0, 0.0), south_yaw), m, m["pearl"], tall=True)
    zw_c = _ramp_z(-4612.0, _W_RAMP_Y0, _W_RAMP_Y1, _W_RAMP_Z1) + 0.02
    car(root.child((_w_main_cx(-4612.0) - 3.4, -4612.0, zw_c), south_yaw), m, m["charcoal_car"], tall=False)

    # 3. Ground-Level `jc-e-aux`, `w701080269` U-Turn (`BJ13_C14_01` unobstructed east-to-west vista!), and `jc-w-aux`
    car(root.child((3238.5, -4909.6, 0.0), west_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    car(root.child((3254.0, -4917.2, 0.0), east_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((3225.4, -4896.0, 0.0), north_yaw), m, m["bone"], tall=False)
    car(root.child((3219.2, -4795.0, 0.0), north_yaw - 0.28), m, m["pearl"], tall=False)
    car(root.child((_e_aux_cx(-4704.0) - 1.45, -4704.0, 0.0), north_yaw), m, m["silver_warm"], tall=False)
    car(root.child((_e_aux_cx(-4622.0) - 1.45, -4622.0, 0.0), north_yaw - 0.08), m, m["pearl"], tall=False)
    car(root.child((3236.5, -4661.4, 0.0), west_yaw), m, m["charcoal_car"], tall=False)
    # Small passenger car completing westbound U-turn near west mouth `(3192.5, -4586.1)` — keeps `BJ13_C14_01` center sightline open!
    car(root.child((3192.5, -4586.15, 0.0), west_yaw), m, m["pearl"], tall=False)
    car(root.child((_w_aux_north_cx(-4725.0) + 3.00, -4725.0, 0.0), south_yaw + 0.04), m, m["silver_warm"], tall=False)
    car(root.child((_w_aux_north_cx(-4654.0) - 0.30, -4654.0, 0.0), south_yaw + 0.04), m, m["slate"], tall=False)

    # 4. `BD_010 C14-BD-F/R` North of G1 Touchdown & Flat East Aux Vehicles (`5` added vehicles -> `30` total!)
    car(root.child((_n_e_main_cx(-4396.0), -4396.0, 0.0), north_yaw - 0.05), m, m["pearl"], tall=False)
    car(root.child((_n_e_main_cx(-4358.0) - 3.4, -4358.0, 0.0), north_yaw - 0.22), m, m["charcoal_car"], tall=True)
    car(root.child((_n_w_main_cx(-4390.0), -4390.0, 0.0), south_yaw + 0.05), m, m["silver_warm"], tall=False)
    car(root.child((_n_e_aux_cx(-4432.0) - 0.9, -4432.0, 0.0), north_yaw), m, m["slate"], tall=False)
    car(root.child((_n_e_aux_cx(-4392.0) - 0.9, -4392.0, 0.0), north_yaw), m, m["bone"], tall=False)

    cycle(root.child((_e_aux_cx(-4680.0) + 1.85, -4680.0, 0.0), north_yaw), m, m["blue"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((_e_aux_cx(-4648.0) + 1.85, -4648.0, 0.0), north_yaw - 0.08), m, m["blue"], electric=False, rider=m["ink"], summer=False)
    cycle(root.child((_e_aux_cx(-4614.0) + 1.85, -4614.0, 0.0), north_yaw - 0.08), m, m["sun"], electric=True, rider=m["denim"], summer=False)
    cycle(root.child((3184.6, -4928.0, 0.0), south_yaw), m, m["blue"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((3184.8, -4908.0, 0.0), south_yaw), m, m["pearl"], electric=True, rider=m["denim"], summer=False)
    cycle(root.child((_w_aux_north_cx(-4632.0) - 3.35, -4632.0, 0.0), south_yaw + 0.04), m, m["clay"], electric=True, rider=m["denim"], summer=False)
    cycle(root.child((3225.4, -4938.0, 0.0), north_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((3224.4, -4855.0, 0.0), north_yaw), m, m["blue"], electric=False, rider=m["clay"], summer=False)

    for idx_b, by_k in enumerate((-4974.0, -4972.4, -4970.8, -4919.0, -4917.4, -4915.8)):
        c_sc = root.child((3179.4, by_k, _PLAZA_Z if by_k < -4950 else 0.16), 2.95)
        cycle(c_sc, m, m["sun" if idx_b % 2 == 0 else "blue"], electric=(idx_b >= 4), rider=None)
        if idx_b >= 4:
            c_sc.box((0.24, 0.0, 0.66), (0.40, 0.50, 0.52), quilt_navy)

    pedestrian(root.child((3174.0, -4956.0, _PLAZA_Z), east_yaw), m, m["ink"], m["denim"], index=0, winter=True)
    pedestrian(root.child((3179.2, -4922.5, 0.16), east_yaw), m, m["clay"], m["ink"], index=1, winter=True)
    pedestrian(root.child((3231.8, -4932.0, 0.16), north_yaw), m, m["sage"], m["denim"], index=2, winter=True)
    pedestrian(root.child((_w_aux_north_cx(-4855.0) - 5.9, -4855.0, 0.16), south_yaw), m, m["ink"], m["ink"], index=3, winter=True)
    pedestrian(root.child((3234.0, -4642.0, 0.16), north_yaw), m, m["sand"], m["denim"], index=4, winter=True)


def build_context(ir, root) -> None:
    """South `Y = -5000` seam preview (`preview_only`); NO fabricated G1 expressway main span!"""
    asphalt = ir.mat("JCN_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    apron = ir.mat("JCN_Ctx_Apron", "#78756f", rough=0.85)
    cream = ir.mat("JCN_Ctx_Cream", "#dfd3bc", rough=0.68)
    pier_stone = ir.mat("JCN_Ctx_PierStone", "#b89f7d", rough=0.72)
    ochre = ir.mat("JCN_Ctx_Ochre", "#c9a87a", rough=0.68)
    brick = ir.mat("JCN_Ctx_BrickRed", "#8a463a", rough=0.68)
    trim = ir.mat("JCN_Ctx_Trim", "#ece7dc", rough=0.58)
    roof_red = ir.mat("JCN_Ctx_RoofRed", "#7a3e2e", rough=0.74)
    roof_slate = ir.mat("JCN_Ctx_RoofSlate", "#494d54", rough=0.74)
    glass = ir.mat("JCN_Ctx_Glass", "#2c4152", kind="facade_glass", rough=0.12, metal=0.20)
    shrub = ir.mat("JCN_Ctx_Shrub", "#3c4e2f", kind="leaf", rough=0.86)

    sy0, sy1 = -5076.0, -5000.0
    sym, ssp = 0.5 * (sy0 + sy1), sy1 - sy0
    root.box((3205.0, sym, -0.10), (260.0, ssp, 0.18), apron)
    root.box((3183.67, sym, -0.05), (7.2, ssp, 0.10), asphalt)
    root.box((3196.81, sym, -0.05), (11.6, ssp, 0.10), asphalt)
    root.box((3212.96, sym, -0.05), (11.2, ssp, 0.10), asphalt)
    root.box((3226.09, sym, -0.05), (6.6, ssp, 0.10), asphalt)
    root.box((3205.0, sym, 0.55), (4.5, ssp - 2.0, 0.80), shrub)
    root.box((3208.0, -5004.2, 7.9), (60.0, 4.8, 3.6), cream)
    for px_ovp, pw_ovp in ((3189.15, 1.55), (3204.98, 2.50), (3220.68, 1.50), (3236.50, 2.20)):
        root.box((px_ovp, -5004.2, 3.05), (pw_ovp, 4.4, 6.10), pier_stone)

    off_corridor_blocks = (
        (3272.0, -4458.0, 3308.0, -4434.0, 32.0, brick, roof_red),
        (3276.0, -4398.0, 3316.0, -4372.0, 34.0, ochre, roof_slate),
        (3082.0, -4446.0, 3114.0, -4422.0, 26.0, cream, roof_slate),
    )
    for hx0, hy0, hx1, hy1, hzt, hm, hroof in off_corridor_blocks:
        hcx, hcy = 0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1)
        hwx, hwy = hx1 - hx0, hy1 - hy0
        root.box((hcx, hcy, 0.5 * hzt), (hwx, hwy, hzt), hm)
        root.box((hcx, hcy, hzt + 0.25), (hwx + 0.5, hwy + 0.5, 0.5), trim)
        _punched_windows_4sides(root, hx0, hy0, hx1, hy1, 3.6, hzt - 0.8, 3.2, 4.4, 2.0, 1.8, glass, trim)
        _hip_roof(root, hx0 - 0.3, hy0 - 0.3, hx1 + 0.3, hy1 + 0.3, hzt + 0.5, hzt + 2.7, hroof)
