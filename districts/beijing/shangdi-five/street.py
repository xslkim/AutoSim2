"""Information Rd (Y=14000..15000), Shangdi 4th St & Shangdi 5th St East-Mouth Turn (`shangdi-five`).

World-aligned metric frame (`ORIGIN = (-13150.0, 14350.0, 0.0)`, `rotation_deg = 0.0`):
  wx = -13150.0 + lx, wy = 14350.0 + ly
  Tile bounds `[-14000, 14000, -13000, 15000]` -> `lx in [-850.0, +150.0]`, `ly in [-350.0, +650.0]`.

1. Exact Y = 14000.0 South Seam (0.000 m / 0.00 deg locked to H01 `shangdi-info`):
   - `w22800022` (`信息路西幅南行`): `(-13055.055, 14000.0)`, `155.75 deg`, `width_m = 13.60`,
     `left_curb_xy = [-13049.571, 14000.0]`, `right_curb_xy = [-13064.487, 14000.0]`.
   - Central green median island: `X in [-13049.571, -13041.195]` at `Y = 14000.0` (`Z = 0.18 m`).
   - `w40367328` (`信息路东幅北行`): `(-13035.745, 14000.0)`, `336.56 deg`, `width_m = 13.60`,
     `left_curb_xy = [-13041.195, 14000.0]`, `right_curb_xy = [-13026.372, 14000.0]`.
2. 4th St to 5th St East-Mouth Turn (`明确四街至五街东口转向`):
   - Northbound vehicles on `w40367328` pass Shangdi 4th St (`w26388408`, one-way westbound at
     `(-13057.21, 14049.50)` — no eastbound entry) and continue to Shangdi 5th St East Mouth
     `(-13179.42, 14322.06)`, turning right (`+89.1 deg` CW -> `65.56 deg` ENE) onto one-way
     eastbound Shangdi 5th St (`w27209719`) directly past `SD_03_axis` `(-13139.0, 14340.5)`.
3. Exact Y = 15000.0 North Seam (`BJ06-ports.md`):
   - `w25659856` (`信息路西幅南行`): `(-13502.868, 15000.0)`, `155.73 deg`.
   - `w25659843` (`信息路东幅北行`): `(-13486.822, 15000.0)`, `337.22 deg`.
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-13150.0, 14350.0, 0.0)
TILE_WORLD = sbox(-13999.8, 14000.0, -13000.02, 15000.0)

# Exact Y=14000 seam geometry shared verbatim with H01 `shangdi-info`
W_SLOPE_S = -72.29 / 160.49
E_SLOPE_S = -69.71 / 160.75
W_COS = math.cos(math.radians(155.75 - 180.0))
E_COS = math.cos(math.radians(360.0 - 336.56))

# Shangdi 5th St (`w27209719`) local axis from 5th St East Mouth `P5_0 = (-13179.42, 14322.06)`
P5_0 = (-13179.42, 14322.06)
P5_1 = (-13045.19, 14383.07)  # Chuangye Rd intersection
_DX5, _DY5 = P5_1[0] - P5_0[0], P5_1[1] - P5_0[1]
_LEN5 = math.hypot(_DX5, _DY5)
T5 = (_DX5 / _LEN5, _DY5 / _LEN5)          # (+0.91042, +0.41369) ENE along 5th St
N5 = (-T5[1], T5[0])                       # (-0.41369, +0.91042) NNW left normal
YAW5 = math.atan2(T5[1], T5[0])            # ~24.44 deg CCW from +X


def pt5(s_along: float, v_left: float) -> tuple[float, float]:
    return (P5_0[0] + s_along * T5[0] + v_left * N5[0], P5_0[1] + s_along * T5[1] + v_left * N5[1])


def emit_world_poly(root, geom, z0: float, z1: float, mat: int, clip_box=TILE_WORLD) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_box)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def emit_world_paint(root, geom, z: float, mat: int, clip_box=TILE_WORLD) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_box)
    if c.is_empty:
        return
    root.paint_shapely(translate(c, xoff=-ox, yoff=-oy), z, mat)


# OSM polylines for Information Rd from Y=14000 to Y=15000
INFO_WEST_PTS = [
    (-13055.055, 14000.0),
    (-13074.42, 14042.99),
    (-13163.61, 14242.13),
    (-13196.17, 14314.82),
    (-13257.95, 14453.40),
    (-13502.868, 15000.0),
]

INFO_EAST_PTS = [
    (-13035.745, 14000.0),
    (-13057.21, 14049.50),
    (-13133.56, 14219.77),
    (-13179.42, 14322.06),
    (-13241.66, 14460.00),
    (-13486.822, 15000.0),
]


def _offset_corridor(pts: list[tuple[float, float]], u_right: float, u_left: float) -> Polygon:
    """Build exact ribbon polygon between perp offsets [u_right, u_left] (u > 0 ENE, u < 0 WSW)."""
    left_side, right_side = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy)
        # Unit ENE normal (since pts run south -> north, dy > 0, ENE normal is (+dy/ln, -dx/ln))
        nx, ny = dy / ln, -dx / ln
        # Project onto horizontal line at exact seam endpoints y=14000 / y=15000 so curb X matches H01 to 0.001 m!
        if i in (0, len(pts) - 1):
            cos_a = ny  # dy / ln
            left_side.append((x + u_right / cos_a, y))
            right_side.append((x + u_left / cos_a, y))
        else:
            left_side.append((x + u_right * nx, y + u_right * ny))
            right_side.append((x + u_left * nx, y + u_left * ny))
    return Polygon(left_side + list(reversed(right_side)))


def build_street(ir, root) -> None:
    rng = Random(60201)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SD5_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4a4d52", rough=0.84, kind="asphalt")
    asphalt_info = mat("AsphaltInfo", "#484b50", rough=0.84, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3d4045", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#43454a", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#27292b", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("ApronConc", "#9b9992", rough=0.78)
    apron_lot = mat("ApronLot", "#84817a", rough=0.83)
    courtyard_asph = mat("CourtyardAsphalt", "#55585d", rough=0.82, kind="asphalt")
    brick_red = mat("PermeableRedBrick", "#98695e", rough=0.80)
    sidewalk_grey = mat("SidewalkGrey", "#96938c", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e2dfd5", rough=0.60, kind="paint")
    paint_yellow = mat("NoParkYellow", "#d3a132", rough=0.60, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade & Campus Block Ground Seal across [-14, 14]
    emit_world_poly(root, sbox(-13620.0, 14000.0, -13000.02, 15000.0), -0.32, -0.008, subgrade)
    emit_world_poly(root, sbox(-13580.0, 14000.0, -13000.02, 15000.0), -0.008, 0.140, apron_lot)

    # 2. Information Rd (信息路) Dual Carriageway + Central Median Green Island (Y = 14000.0 .. 15000.0)
    west_carr = _offset_corridor(INFO_WEST_PTS, -8.60, 5.00)
    east_carr = _offset_corridor(INFO_EAST_PTS, -5.00, 8.60)
    emit_world_poly(root, west_carr, -0.06, 0.0, asphalt_info)
    emit_world_poly(root, east_carr, -0.06, 0.0, asphalt_info)

    # Sidewalks & granite curbs seamlessly continuing H01 across Y = 14000.0
    emit_world_poly(root, _offset_corridor(INFO_WEST_PTS, -8.88, -8.60), -0.02, 0.156, curb_granite)
    emit_world_poly(root, _offset_corridor(INFO_WEST_PTS, -13.00, -8.88), -0.02, 0.150, sidewalk_grey)
    emit_world_poly(root, _offset_corridor(INFO_EAST_PTS, 8.60, 8.88), -0.02, 0.156, curb_granite)
    emit_world_poly(root, _offset_corridor(INFO_EAST_PTS, 8.88, 13.00), -0.02, 0.150, brick_red)

    # Junction crossovers at Shangdi 4th St (Y ~ 14046) & Shangdi 5th St (Y ~ 14318)
    sd4_line = LineString([(-13206.567, 14000.0), (-13074.42, 14042.99), (-13057.21, 14049.50), (-13000.02, 14073.85)])
    emit_world_poly(root, sd4_line.buffer(5.2, cap_style=2), -0.06, 0.0, asphalt)

    # Central Median Island (`绿岛`): broken cleanly at 4th St [14034, 14058] and 5th St [14304, 14332]!
    median_full = Polygon(
        [(_offset_corridor(INFO_WEST_PTS, 5.00, 5.10).exterior.coords[k]) for k in range(len(INFO_WEST_PTS))]
        + list(reversed([(_offset_corridor(INFO_EAST_PTS, -5.10, -5.00).exterior.coords[k]) for k in range(len(INFO_EAST_PTS))]))
    )
    # Build clean band-clipped median islands so Y=14000.0 and Y=15000.0 seams are exact
    med_corridor = Polygon(
        [(x + 5.00 / W_COS, y) for x, y in INFO_WEST_PTS]
        + list(reversed([(x - 5.00 / E_COS, y) for x, y in INFO_EAST_PTS]))
    )
    for y_m0, y_m1 in ((14000.0, 14034.5), (14058.5, 14304.0), (14333.0, 15000.0)):
        mp = med_corridor.intersection(sbox(-13600.0, y_m0, -13000.1, y_m1))
        emit_world_poly(root, mp, -0.02, 0.180, curb_granite)
        emit_world_poly(root, mp.buffer(-0.28), 0.16, 0.200, hedge_soil)

    # Information Rd lane markings near Y=14000..14350 (matching H01!)
    for u_off in (-5.80, 4.72):
        emit_world_paint(root, _offset_corridor(INFO_WEST_PTS[:4], u_off - 0.075, u_off + 0.075), 0.0034, paint_white)
    for u_off in (-4.72, 5.80):
        emit_world_paint(root, _offset_corridor(INFO_EAST_PTS[:4], u_off - 0.075, u_off + 0.075), 0.0034, paint_white)

    # 3. Shangdi 5th St (`上地五街 w27209719`, one-way eastbound) + Flared East-Mouth Right-Turn Throat!
    sd5_west = LineString([(-13360.0, 14241.1), (-13196.17, 14314.82), P5_0])
    emit_world_poly(root, sd5_west.buffer(5.2, cap_style=2), -0.06, 0.0, asphalt)

    # East segment from 5th St East Mouth P5_0 (s = 0) past SD_03_axis (s = 44.43) to X = -13000 (s = 197.1)
    sd5_east_poly = Polygon([pt5(-4.0, -5.40), pt5(205.0, -5.40), pt5(205.0, 5.00), pt5(-4.0, 5.00)])
    emit_world_poly(root, sd5_east_poly, -0.06, 0.0, asphalt)
    # Flared right-turn corner fillet at 5th St East Mouth (`(-13179.42, 14322.06)`) from northbound `w40367328`!
    fillet_poly = Polygon([
        (-13168.0, 14296.0),
        (-13158.0, 14301.0),
        pt5(18.0, -5.40),
        P5_0,
    ])
    emit_world_poly(root, fillet_poly, -0.06, 0.0, asphalt)

    # Chuangye Rd (`创业路 w25873850`, NNW-SSE cross street at s = 147.4 m, `(-13045.19, 14383.07)`) & Kaituo Rd (`w200959832`)
    chuangye_ln = LineString([(-13000.02, 14283.77), (-13045.19, 14383.07), (-13098.0, 14500.0)])
    emit_world_poly(root, chuangye_ln.buffer(5.5, cap_style=2), -0.06, 0.0, asphalt)
    kaituo_ln = LineString([(-13220.92, 14000.0), (-13360.0, 14311.0)])
    emit_world_poly(root, kaituo_ln.buffer(5.0, cap_style=2), -0.06, 0.0, asphalt)

    # 4. Shangdi 5th St Red Permeable-Brick Sidewalks, Granite Curbs & Gaoli 2000 Gate Driveway Apron!
    # South sidewalk (`v in [-9.20, -5.40]`): continuous red permeable brick (`SD_03_axis` right!)
    for s0_sw, s1_sw in ((6.0, 141.0), (153.5, 202.0)):
        emit_world_poly(root, Polygon([pt5(s0_sw, -5.68), pt5(s1_sw, -5.68), pt5(s1_sw, -5.40), pt5(s0_sw, -5.40)]), -0.02, 0.155, curb_granite)
        emit_world_poly(root, Polygon([pt5(s0_sw, -9.20), pt5(s1_sw, -9.20), pt5(s1_sw, -5.68), pt5(s0_sw, -5.68)]), -0.02, 0.148, brick_red)
        emit_world_poly(root, Polygon([pt5(s0_sw, -7.45), pt5(s1_sw, -7.45), pt5(s1_sw, -7.12), pt5(s0_sw, -7.12)]), 0.147, 0.152, tactile_yel)

    # North sidewalk (`v in [+5.00, +8.60]`): paused at Gaoli 2000 Campus Gate Driveway Apron (`s in [45.0, 62.6]`, `SD_03_facade` & `SD_detail_02`!)
    for s0_nw, s1_nw in ((4.0, 45.0), (62.6, 141.0), (153.5, 202.0)):
        emit_world_poly(root, Polygon([pt5(s0_nw, 5.00), pt5(s1_nw, 5.00), pt5(s1_nw, 5.28), pt5(s0_nw, 5.28)]), -0.02, 0.155, curb_granite)
        emit_world_poly(root, Polygon([pt5(s0_nw, 5.28), pt5(s1_nw, 5.28), pt5(s1_nw, 8.60), pt5(s0_nw, 8.60)]), -0.02, 0.148, brick_red)

    # Gaoli 2000 Light-Grey Permeable Paver Campus Gate Driveway Apron (`s in [45.0, 62.6]`, `v in [4.95, 11.5]`)
    # Plus Interior Campus Asphalt Courtyard (`s in [42.0, 98.0]`, `v in [11.5, 36.0]`, `SD_03_facade` & `SD_detail_02`!)
    s5_scope = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    # Dropped granite curb transition (`Z = 0.035 m`) + sloped concrete/paver apron (`Z = 0.04 -> 0.14 m`)
    s5_scope.box((53.8, 5.10, 0.018), (17.6, 0.28, 0.038), curb_granite)
    apron_pts = [
        (45.0, 5.22, 0.038), (62.6, 5.22, 0.038), (62.6, 11.50, 0.142), (45.0, 11.50, 0.142),
        (45.0, 5.22, -0.06), (62.6, 5.22, -0.06), (62.6, 11.50, -0.06), (45.0, 11.50, -0.06),
    ]
    s5_scope.mesh(apron_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), apron_conc)
    # Subtle expansion joints on the light-grey driveway apron (`SD_detail_02` foreground!)
    for sj_ap in (49.4, 53.8, 58.2):
        s5_scope.box((sj_ap, 8.35, 0.095), (0.04, 6.1, 0.055), curb_granite)
    # Inner Gaoli 2000 asphalt campus courtyard & parking loop behind boom gate
    s5_scope.box((68.0, 20.5, 0.070), (54.0, 18.0, 0.144), courtyard_asph)
    for kp_in in range(6):
        s5_scope.box((60.0 + kp_in * 2.7, 25.0, 0.144), (0.10, 4.8, 0.004), paint_white)

    # 5. Shangdi 5th St Roadway Markings: Right White Parking Bays & Left/Right Yellow Cross-Hatched No-Parking Zones!
    # Right-side white parallel parking stalls (`s in [34.0, 70.0]`, `v in [-5.32, -2.82]`, `SD_03_axis` right foreground!)
    s5_scope.quad((34.0, -2.86, 0.0035), (70.0, -2.86, 0.0035), (70.0, -2.74, 0.0035), (34.0, -2.74, 0.0035), paint_white)
    for kp_r in range(7):
        sp_r = 34.0 + kp_r * 6.0
        s5_scope.quad((sp_r - 0.06, -5.32, 0.0035), (sp_r + 0.06, -5.32, 0.0035),
                      (sp_r + 0.06, -2.74, 0.0035), (sp_r - 0.06, -2.74, 0.0035), paint_white)

    # Yellow cross-hatched no-parking boxes (`黄色禁停网格线`, `SD_03_axis` midground left & right!)
    def yellow_hatch_box(s_a: float, s_b: float, v_a: float, v_b: float) -> None:
        z_y = 0.0036
        for va, vb in ((v_a, v_a + 0.10), (v_b - 0.10, v_b)):
            s5_scope.quad((s_a, va, z_y), (s_b, va, z_y), (s_b, vb, z_y), (s_a, vb, z_y), paint_yellow)
        step_h = 6.0
        cur = s_a
        while cur < s_b - 0.5:
            nxt = min(s_b, cur + step_h)
            s5_scope.quad((cur, v_a, z_y), (cur + 0.12, v_a, z_y), (cur + 0.12, v_b, z_y), (cur, v_b, z_y), paint_yellow)
            # X diagonals inside box
            s5_scope.poly3d(((cur, v_a + 0.06, z_y), (cur + 0.14, v_a + 0.06, z_y), (nxt, v_b - 0.06, z_y), (nxt - 0.14, v_b - 0.06, z_y)), paint_yellow)
            s5_scope.poly3d(((cur, v_b - 0.06, z_y), (nxt - 0.14, v_a + 0.06, z_y), (nxt, v_a + 0.06, z_y), (cur + 0.14, v_b - 0.06, z_y)), paint_yellow)
            cur = nxt

    yellow_hatch_box(70.5, 106.5, -5.30, -2.82)   # Right side ahead of white Peugeot!
    yellow_hatch_box(63.2, 99.2, 2.75, 4.92)      # Left side ahead of campus gate apron!

    # Right-turn arrow at 5th St East Mouth (`s = 8.5, v = -1.2`) & eastbound straight arrow (`s = 128.0, v = 0.0`)
    for s_ar in (16.0, 128.0):
        s5_scope.quad((s_ar - 1.8, -0.13, 0.0036), (s_ar + 0.9, -0.13, 0.0036), (s_ar + 0.9, 0.13, 0.0036), (s_ar - 1.8, 0.13, 0.0036), paint_white)
        s5_scope.poly3d(((s_ar + 0.9, -0.42, 0.0036), (s_ar + 2.2, 0.0, 0.0036), (s_ar + 0.9, 0.42, 0.0036)), paint_white)

    # Tire wear, crack seals & exact manhole covers (`SD_03_axis` center lane + `SD_detail_02` twin apron covers!)
    worn_tracks(s5_scope, 6.0, 185.0, (-0.2,), asphalt_wear, seed=60202)
    crack_seals(
        s5_scope,
        ((28.0, 1.2, 68.0, 0.9), (48.0, -1.8, 95.0, -1.5), (102.0, 0.4, 138.0, 0.7)),
        tar_seam,
        seed=60203,
    )
    # Center-lane manhole cover right ahead of `SD_03_axis` (`s = 50.8, v = -0.35`)!
    iron_cover(s5_scope, 50.8, -0.35, cast_iron, drain_pit)
    iron_cover(s5_scope, 56.2, 4.35, cast_iron, drain_pit)
    # Twin manhole covers on the sloping concrete campus gate apron (`SD_03_facade` & `SD_detail_02`!)
    for am_s, am_v, am_z in ((48.2, 9.6, 0.118), (57.2, 6.2, 0.058), (57.8, 7.3, 0.078)):
        mc = s5_scope.child((am_s, am_v, am_z))
        iron_cover(mc, 0.0, 0.0, cast_iron, drain_pit)

    for _ in range(12):
        sp = rng.uniform(15.0, 175.0)
        vp = rng.uniform(-3.8, 3.4)
        s5_scope.box((sp, vp, 0.0006), (rng.uniform(2.2, 5.5), rng.uniform(1.0, 2.0), 0.0012), asphalt_patch)
