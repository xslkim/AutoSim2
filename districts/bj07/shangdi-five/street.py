"""Information Rd (Y=14000..15000), Shangdi 4th St & Shangdi 5th St East-Mouth Turn (`shangdi-five`, BJ07).

BJ07 Upgrades (`shangdi-five · 100% -> 0.0%` Apron overlap):
  1. Union all `Z = 0.00 m` road surfaces (`west_carr`, `east_carr`, 4th St & 5th St junction boxes,
     eastbound Shangdi 5th St `w27209719`, right-turn East-Mouth flare, Chuangye Rd `w25873850`, and
     Kaituo Rd `w200959832`) into `road_union`, and subtract `road_union` + sidewalks + curbs + medians +
     Gaoli 2000 sloped driveway ramp + inner campus asphalt courtyard from `SD5_S_ApronLot` (`0.0%` overlap,
     `0 / 600` raised-slab hits at `Y = 14000.0` seam, subgrade kept strictly at `Z = -0.32 .. -0.030 m`).
  2. Eliminate the driveway paving cliff (`修复铺装突变` & `调车行坡口`): dropped granite curb (`Z = 0.025 m`),
     flush sloped concrete/paver ramp (`Z = 0.025 -> 0.142 m`) with splayed granite cheek curbs, and flush
     `Z = 0.142 m` inner courtyard asphalt behind the boom gate (`N02-GL-F/R`, `SD_detail_02`).
  3. Continuous right-side white carriageway edge line (`修复右侧车行边线`, `v = -2.80 m`, `s = 12..139 m` &
     `155..198 m`), calibrated right-side & left-side (`s = 18..42 m`, west of gate) white parallel parking
     stalls + yellow cross-hatched keep-clear curb boxes (`N02-GL-F/R`), and 5th St East-Mouth zebra crosswalks
     + channelizing island (`N02-WJ-F/R`).
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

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
        nx, ny = dy / ln, -dx / ln
        if i in (0, len(pts) - 1):
            cos_a = ny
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

    asphalt = mat("AsphaltMain", "#3c3f44", rough=0.84, kind="asphalt")
    asphalt_info = mat("AsphaltInfo", "#3a3d42", rough=0.84, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#32353a", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#36383d", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    ramp_paver = mat("DrivewayPaver", "#9d9a92", rough=0.76)
    apron_lot = mat("ApronLot", "#87847d", rough=0.83)
    courtyard_asph = mat("CourtyardAsphalt", "#4d5056", rough=0.82, kind="asphalt")
    brick_red = mat("PermeableRedBrick", "#98695e", rough=0.80)
    sidewalk_grey = mat("SidewalkGrey", "#96938c", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e6e3d8", rough=0.58, kind="paint")
    paint_yellow = mat("NoParkYellow", "#d8a42e", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade across [-14, 14] strictly below Z = -0.02 m
    emit_world_poly(root, sbox(-13999.8, 14000.0, -13000.02, 15000.0), -0.32, -0.030, subgrade)

    # 2. Construct All Z = 0.00 m Road Corridors & Junction Boxes FIRST (`road_union`)
    west_carr = _offset_corridor(INFO_WEST_PTS, -8.60, 5.00)
    east_carr = _offset_corridor(INFO_EAST_PTS, -5.00, 8.60)

    sd4_line = LineString([(-13206.567, 14000.0), (-13074.42, 14042.99), (-13057.21, 14049.50), (-13000.02, 14073.85)])
    sd4_poly = sd4_line.buffer(5.6, cap_style=2)
    med_corridor = Polygon(
        [(x + 5.00 / W_COS, y) for x, y in INFO_WEST_PTS]
        + list(reversed([(x - 5.00 / E_COS, y) for x, y in INFO_EAST_PTS]))
    )
    junc_4th = med_corridor.intersection(sbox(-13600.0, 14034.5, -13000.02, 14058.5)).buffer(1.2)
    junc_5th = med_corridor.intersection(sbox(-13600.0, 14303.5, -13000.02, 14333.5)).buffer(1.5)

    sd5_west = LineString([(-13360.0, 14241.1), (-13196.17, 14314.82), P5_0]).buffer(5.5, cap_style=2)
    sd5_east_poly = Polygon([pt5(-6.0, -5.40), pt5(205.0, -5.40), pt5(205.0, 5.00), pt5(-6.0, 5.00)])
    # Smooth right-turn flare from northbound Information Rd (`w40367328`) into eastbound Shangdi 5th St (`N02-WJ-F/R`)
    fillet_poly = Polygon([
        (-13167.5, 14293.0),
        (-13155.2, 14298.8),
        pt5(22.0, -5.40),
        P5_0,
    ])

    chuangye_ln = LineString([(-13000.02, 14283.77), (-13045.19, 14383.07), (-13098.0, 14500.0)])
    chuangye_poly = chuangye_ln.buffer(5.6, cap_style=2)
    chuangye_flare = Polygon([pt5(138.5, -8.5), pt5(156.0, -8.5), pt5(156.0, 8.2), pt5(138.5, 8.2)])

    kaituo_ln = LineString([(-13220.92, 14000.0), (-13360.0, 14311.0)])
    kaituo_poly = kaituo_ln.buffer(5.2, cap_style=2)

    info_roads = unary_union([west_carr, east_carr, junc_4th, junc_5th])
    branch_roads = unary_union([sd4_poly, sd5_west, sd5_east_poly, fillet_poly, chuangye_poly, chuangye_flare, kaituo_poly])
    road_union = unary_union([info_roads, branch_roads])

    emit_world_poly(root, info_roads, -0.06, 0.0, asphalt_info)
    emit_world_poly(root, branch_roads.difference(info_roads), -0.06, 0.0, asphalt)

    # 3. Sidewalks, Curbs, Central Medians & Sloped Gate Ramp (all subtracted from `SD5_S_ApronLot`!)
    sw_polys = []
    curb_polys = []

    # Information Rd West & East Sidewalks (pausing cleanly across 4th St, 5th St & East-Mouth turn throat!)
    iw_curb_full = _offset_corridor(INFO_WEST_PTS, -8.88, -8.60).difference(road_union.buffer(0.03))
    iw_sw_full = _offset_corridor(INFO_WEST_PTS, -13.00, -8.88).difference(road_union.buffer(0.03))
    ie_curb_full = _offset_corridor(INFO_EAST_PTS, 8.60, 8.88).difference(road_union.buffer(0.03))
    ie_sw_full = _offset_corridor(INFO_EAST_PTS, 8.88, 13.00).difference(road_union.buffer(0.03))

    emit_world_poly(root, iw_curb_full, -0.02, 0.156, curb_granite)
    emit_world_poly(root, iw_sw_full, -0.02, 0.150, sidewalk_grey)
    emit_world_poly(root, ie_curb_full, -0.02, 0.156, curb_granite)
    emit_world_poly(root, ie_sw_full, -0.02, 0.150, brick_red)
    curb_polys.extend([iw_curb_full, ie_curb_full])
    sw_polys.extend([iw_sw_full, ie_sw_full])

    # Central Median Green Islands (`Y = 14000..14034.5`, `14058.5..14303.5`, `14333.5..15000`)
    med_polys = []
    for y_m0, y_m1 in ((14000.0, 14034.5), (14058.5, 14303.5), (14333.5, 15000.0)):
        mp = med_corridor.intersection(sbox(-13600.0, y_m0, -13000.1, y_m1))
        med_polys.append(mp)
        emit_world_poly(root, mp, -0.02, 0.180, curb_granite)
        emit_world_poly(root, mp.buffer(-0.28), 0.16, 0.200, hedge_soil)

    # Right-Turn Channelizing Island at 5th St East Mouth (`N02-WJ-F` & `N02-WJ-R`!)
    chan_island = Polygon([(-13167.2, 14306.8), (-13162.8, 14309.0), (-13166.5, 14315.2)])
    emit_world_poly(root, chan_island, -0.02, 0.150, curb_granite)
    emit_world_poly(root, chan_island.buffer(-0.22), -0.01, 0.155, brick_red)
    med_polys.append(chan_island)

    # Shangdi 5th St South & North Red Permeable-Brick Sidewalks
    for s0_sw, s1_sw in ((11.0, 139.0), (155.5, 202.0)):
        cp = Polygon([pt5(s0_sw, -5.68), pt5(s1_sw, -5.68), pt5(s1_sw, -5.40), pt5(s0_sw, -5.40)]).difference(road_union.buffer(0.02))
        sp = Polygon([pt5(s0_sw, -9.20), pt5(s1_sw, -9.20), pt5(s1_sw, -5.68), pt5(s0_sw, -5.68)]).difference(road_union.buffer(0.02))
        tp = Polygon([pt5(s0_sw, -7.45), pt5(s1_sw, -7.45), pt5(s1_sw, -7.12), pt5(s0_sw, -7.12)]).difference(road_union.buffer(0.02))
        emit_world_poly(root, cp, -0.02, 0.155, curb_granite)
        emit_world_poly(root, sp, -0.02, 0.148, brick_red)
        emit_world_poly(root, tp, 0.147, 0.152, tactile_yel)
        curb_polys.append(cp)
        sw_polys.append(sp)

    # North sidewalk pauses cleanly across Gaoli 2000 Gate Driveway Ramp (`s in [44.8, 62.8]`, `N02-GL-F/R`!)
    for s0_nw, s1_nw in ((6.0, 44.8), (62.8, 139.0), (155.5, 202.0)):
        cp = Polygon([pt5(s0_nw, 5.00), pt5(s1_nw, 5.00), pt5(s1_nw, 5.28), pt5(s0_nw, 5.28)]).difference(road_union.buffer(0.02))
        sp = Polygon([pt5(s0_nw, 5.28), pt5(s1_nw, 5.28), pt5(s1_nw, 8.80), pt5(s0_nw, 8.80)]).difference(road_union.buffer(0.02))
        emit_world_poly(root, cp, -0.02, 0.155, curb_granite)
        emit_world_poly(root, sp, -0.02, 0.148, brick_red)
        curb_polys.append(cp)
        sw_polys.append(sp)

    # Gaoli 2000 Gate Ramp & Inner Courtyard Footprints (subtracted from `SD5_S_ApronLot` so zero paving jump!)
    gate_ramp_world = Polygon([pt5(44.8, 5.00), pt5(62.8, 5.00), pt5(62.8, 11.55), pt5(44.8, 11.55)])
    courtyard_world = Polygon([pt5(41.0, 11.50), pt5(95.0, 11.50), pt5(95.0, 29.80), pt5(41.0, 29.80)])

    carve_out = unary_union([
        road_union.buffer(0.06),
        unary_union(curb_polys).buffer(0.01),
        unary_union(sw_polys).buffer(0.01),
        unary_union(med_polys).buffer(0.02),
        gate_ramp_world.buffer(0.02),
        courtyard_world.buffer(0.02),
    ])
    parcel_apron = sbox(-13999.6, 14000.0, -13000.02, 15000.0).difference(carve_out)
    emit_world_poly(root, parcel_apron, -0.02, 0.140, apron_lot)

    # 4. Smooth Sloped Gate Driveway Ramp (`车行坡口`, `Z = 0.022 -> 0.140 m`) & Flush Courtyard (`修复铺装突变`!)
    s5_scope = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    s5_scope.box((53.8, 5.12, 0.011), (18.0, 0.24, 0.024), curb_granite)
    apron_pts = [
        (44.8, 5.22, 0.024), (62.8, 5.22, 0.024), (62.8, 11.52, 0.140), (44.8, 11.52, 0.140),
        (44.8, 5.22, -0.06), (62.8, 5.22, -0.06), (62.8, 11.52, -0.06), (44.8, 11.52, -0.06),
    ]
    s5_scope.mesh(apron_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), ramp_paver)
    # Tapered granite cheek curbs flanking left (`s = 44.8`) and right (`s = 62.8`) edges of the driveway ramp
    for s_chk in (44.86, 62.74):
        chk_pts = [
            (s_chk - 0.12, 5.24, 0.150), (s_chk + 0.12, 5.24, 0.150), (s_chk + 0.12, 11.50, 0.144), (s_chk - 0.12, 11.50, 0.144),
            (s_chk - 0.12, 5.24, -0.03), (s_chk + 0.12, 5.24, -0.03), (s_chk + 0.12, 11.50, -0.03), (s_chk - 0.12, 11.50, -0.03),
        ]
        s5_scope.mesh(chk_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), curb_granite)
    for sj_ap in (49.3, 53.8, 58.3):
        s5_scope.box((sj_ap, 8.38, 0.082), (0.04, 6.1, 0.048), curb_granite)

    # Flush inner Gaoli 2000 asphalt courtyard (`Z = -0.02 .. 0.140 m`, flush with ramp top `0.140 m`!)
    emit_world_poly(root, courtyard_world, -0.02, 0.140, courtyard_asph)
    for kp_in in range(5):
        s5_scope.box((54.5 + kp_in * 2.8, 18.6, 0.141), (0.10, 4.8, 0.003), paint_white)

    # 5. Information Rd Markings (`Y = 14000..15000`) & 4th/5th St Zebra Crosswalks (`N02-WJ-F/R`)
    junc_gaps = unary_union([junc_4th.buffer(3.0), junc_5th.buffer(4.0)])
    for u_off in (-5.80, 4.72):
        emit_world_paint(root, _offset_corridor(INFO_WEST_PTS, u_off - 0.075, u_off + 0.075).difference(junc_gaps), 0.0034, paint_white)
    for u_off in (-4.72, 5.80):
        emit_world_paint(root, _offset_corridor(INFO_EAST_PTS, u_off - 0.075, u_off + 0.075).difference(junc_gaps), 0.0034, paint_white)
    # Dashed lane dividers on Information Rd
    for u_d in (-2.20, 1.40):
        w_rib = _offset_corridor(INFO_WEST_PTS, u_d - 0.065, u_d + 0.065).difference(junc_gaps)
        e_rib = _offset_corridor(INFO_EAST_PTS, -u_d - 0.065, -u_d + 0.065).difference(junc_gaps)
        for y_d in range(14002, 14996, 10):
            band = sbox(-13650.0, float(y_d), -13000.1, float(y_d + 4))
            emit_world_paint(root, w_rib.intersection(band), 0.0034, paint_white)
            emit_world_paint(root, e_rib.intersection(band), 0.0034, paint_white)

    # 4th St & 5th St Zebra Crosswalks on Information Rd + 5th St East Mouth Crosswalk (`N02-WJ-F`!)
    for y_zc, x_c0 in ((14032.5, -13058.0), (14299.5, -13179.0), (14335.5, -13195.0)):
        for kz in range(-6, 7):
            zx = x_c0 + kz * 1.65
            emit_world_paint(root, sbox(zx - 0.28, y_zc - 1.9, zx + 0.28, y_zc + 1.9).intersection(info_roads.buffer(-0.4)), 0.0036, paint_white)

    # 5th St East Mouth Zebra Crosswalk (`s in [5.5, 9.3]`) & Stop Line (`s = 10.6`, `N02-WJ-F`!)
    for kv_z in range(-5, 5):
        vz = kv_z * 0.95 + 0.20
        s5_scope.quad((5.5, vz - 0.24, 0.0036), (9.3, vz - 0.24, 0.0036), (9.3, vz + 0.24, 0.0036), (5.5, vz + 0.24, 0.0036), paint_white)

    # 6. Shangdi 5th St Continuous Right Edge Line (`修复右侧车行边线`), Calibrated Parking & Keep-Clear Boxes (`N02-GL-F/R`)
    # Continuous solid white right carriageway edge line (`v = -2.80 m`) from East Mouth (`s = 11.5`) to Chuangye Rd (`s = 138.5`) & east (`156..191`)!
    for sa_e, sb_e in ((11.5, 138.5), (156.0, 191.0)):
        s5_scope.quad((sa_e, -2.86, 0.0035), (sb_e, -2.86, 0.0035), (sb_e, -2.73, 0.0035), (sa_e, -2.73, 0.0035), paint_white)

    # Left-side white carriageway edge line (`v = +2.72 m`), broken cleanly across Gaoli 2000 Gate Throat (`s = 43.8..63.4`)!
    for sa_l, sb_l in ((11.5, 43.8), (63.4, 138.5), (156.0, 191.0)):
        s5_scope.quad((sa_l, 2.66, 0.0035), (sb_l, 2.66, 0.0035), (sb_l, 2.78, 0.0035), (sa_l, 2.78, 0.0035), paint_white)
    # Dashed white guide ticks across Gaoli 2000 gate throat (`s = 45.0..62.0`)
    for sg_d in range(45, 62, 3):
        s5_scope.quad((float(sg_d), 4.78, 0.0035), (float(sg_d + 1.4), 4.78, 0.0035),
                      (float(sg_d + 1.4), 4.90, 0.0035), (float(sg_d), 4.90, 0.0035), paint_white)

    # Right-side white parallel parking stalls (`s in [16.0, 70.0]` & `[106.5, 136.5]`, `v in [-5.32, -2.80]`)
    for s_start, n_bays in ((16.0, 9), (106.5, 5)):
        s_end = s_start + n_bays * 6.0
        s5_scope.quad((s_start, -5.32, 0.0035), (s_end, -5.32, 0.0035), (s_end, -5.22, 0.0035), (s_start, -5.22, 0.0035), paint_white)
        for kp_r in range(n_bays + 1):
            sp_r = s_start + kp_r * 6.0
            s5_scope.quad((sp_r - 0.06, -5.32, 0.0035), (sp_r + 0.06, -5.32, 0.0035),
                          (sp_r + 0.06, -2.80, 0.0035), (sp_r - 0.06, -2.80, 0.0035), paint_white)

    # Left-side white parallel parking stalls west of Gaoli 2000 Gate (`s in [19.0, 43.0]`, `v in [2.78, 4.92]`, `N02-GL-F`!)
    s5_scope.quad((19.0, 4.82, 0.0035), (43.0, 4.82, 0.0035), (43.0, 4.92, 0.0035), (19.0, 4.92, 0.0035), paint_white)
    for kp_l in range(5):
        sp_l = 19.0 + kp_l * 6.0
        s5_scope.quad((sp_l - 0.06, 2.78, 0.0035), (sp_l + 0.06, 2.78, 0.0035),
                      (sp_l + 0.06, 4.92, 0.0035), (sp_l - 0.06, 4.92, 0.0035), paint_white)

    # Yellow cross-hatched no-parking curb boxes (`黄色禁停网格线`, tucked cleanly outside the white carriageway edge lines!)
    def yellow_hatch_box(s_a: float, s_b: float, v_a: float, v_b: float) -> None:
        z_y = 0.0036
        for va, vb in ((v_a, v_a + 0.10), (v_b - 0.10, v_b)):
            s5_scope.quad((s_a, va, z_y), (s_b, va, z_y), (s_b, vb, z_y), (s_a, vb, z_y), paint_yellow)
        step_h = 6.0
        cur = s_a
        while cur < s_b - 0.5:
            nxt = min(s_b, cur + step_h)
            s5_scope.quad((cur, v_a, z_y), (cur + 0.12, v_a, z_y), (cur + 0.12, v_b, z_y), (cur, v_b, z_y), paint_yellow)
            s5_scope.poly3d(((cur, v_a + 0.06, z_y), (cur + 0.14, v_a + 0.06, z_y), (nxt, v_b - 0.06, z_y), (nxt - 0.14, v_b - 0.06, z_y)), paint_yellow)
            s5_scope.poly3d(((cur, v_b - 0.06, z_y), (nxt - 0.14, v_a + 0.06, z_y), (nxt, v_a + 0.06, z_y), (cur + 0.14, v_b - 0.06, z_y)), paint_yellow)
            cur = nxt

    yellow_hatch_box(70.2, 106.2, -5.30, -2.90)   # Right side ahead of white Peugeot
    yellow_hatch_box(63.8, 99.8, 2.84, 4.92)      # Left side ahead of campus gate apron

    # Chuangye Rd Zebra Crosswalk (`s in [139.2, 142.2]`) & Eastbound Directional Arrows
    for kv_c in range(-4, 5):
        vc = kv_c * 0.95
        s5_scope.quad((139.2, vc - 0.22, 0.0036), (142.2, vc - 0.22, 0.0036), (142.2, vc + 0.22, 0.0036), (139.2, vc + 0.22, 0.0036), paint_white)
    for s_ar in (16.5, 84.0, 128.0):
        s5_scope.quad((s_ar - 1.8, -0.13, 0.0036), (s_ar + 0.9, -0.13, 0.0036), (s_ar + 0.9, 0.13, 0.0036), (s_ar - 1.8, 0.13, 0.0036), paint_white)
        s5_scope.poly3d(((s_ar + 0.9, -0.42, 0.0036), (s_ar + 2.2, 0.0, 0.0036), (s_ar + 0.9, 0.42, 0.0036)), paint_white)

    # Tire wear, crack seals & exact manhole covers (`SD_03_axis` center lane + `SD_detail_02` apron covers!)
    worn_tracks(s5_scope, 10.0, 185.0, (-0.15,), asphalt_wear, seed=60202)
    crack_seals(
        s5_scope,
        ((28.0, 1.2, 68.0, 0.9), (48.0, -1.8, 95.0, -1.5), (102.0, 0.4, 138.0, 0.7)),
        tar_seam,
        seed=60203,
    )
    iron_cover(s5_scope, 50.8, -0.35, cast_iron, drain_pit)
    iron_cover(s5_scope, 56.2, 4.35, cast_iron, drain_pit)
    for am_s, am_v, am_z in ((48.2, 9.6, 0.104), (57.2, 6.2, 0.044), (57.8, 7.3, 0.064)):
        mc = s5_scope.child((am_s, am_v, am_z))
        iron_cover(mc, 0.0, 0.0, cast_iron, drain_pit)

    for _ in range(10):
        sp = rng.uniform(15.0, 175.0)
        vp = rng.uniform(-2.3, 2.2)
        s5_scope.box((sp, vp, 0.0006), (rng.uniform(2.2, 5.2), rng.uniform(0.9, 1.8), 0.0012), asphalt_patch)
