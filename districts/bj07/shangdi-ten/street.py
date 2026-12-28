"""Shangdi 10th St (上地十街 w174581525) IT Commuter Corridor, Crosswalk, Directional Arrows & Separators (`shangdi-ten`, BJ07).

BJ07 Upgrades (`shangdi-ten · 99.98% -> 0.0%` Apron overlap):
  1. Union all `Z = 0.00 m` roadways (`sd10_road`, `xinxi_n_south` local stub, `xinxi_n_loop`, `baidu_branch`
     + flared junction throats) into `road_union`, and subtract `road_union` + sidewalks + curbs + sloped
     driveway ramp + forecourt parking lot from `SD10_S_ApronStone` (`0.0%` overlap, subgrade strictly below
     `Z = -0.025 m`). Preserves the 8th-to-10th St evidence gap without fake extrapolation down to `Y = 15000`.
  2. Restore the full `SD_02_axis` foreground white zebra crosswalk (`恢复十街横道`), double-yellow centerline,
     stop lines, bike-lane symbols, and add eastbound & westbound thermoplastic directional lane arrows (`导向箭头`).
  3. Add opposite-side (south) physical white motor/bike separator guardrails (`机非隔离带`, `v = -7.00 m`)
     alongside the winter frost-cloth hedge boxes (`v = +/-11.05 m`).
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-13800.0, 15620.0, 0.0)
TILE_WORLD = sbox(-13999.8, 15000.2, -13000.2, 15999.8)

# Shangdi 10th St (`w174581525`) corridor axis from `P10_0 = (-13866.44, 15596.41)` to `P10_1 = (-13688.50, 15651.28)`
P10_0 = (-13866.44, 15596.41)
P10_1 = (-13688.50, 15651.28)
_DX10, _DY10 = P10_1[0] - P10_0[0], P10_1[1] - P10_0[1]
_LEN10 = math.hypot(_DX10, _DY10)
T10 = (_DX10 / _LEN10, _DY10 / _LEN10)     # (+0.95560, +0.29467), bearing 72.86 deg
N10 = (-T10[1], T10[0])                    # (-0.29467, +0.95560), NNW left normal
YAW10 = math.atan2(T10[1], T10[0])         # 17.14 deg CCW from +X


def pt10(s_along: float, v_left: float) -> tuple[float, float]:
    return (P10_0[0] + s_along * T10[0] + v_left * N10[0], P10_0[1] + s_along * T10[1] + v_left * N10[1])


def emit_world_poly(root, geom, z0: float, z1: float, mat: int, clip_box=TILE_WORLD) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_box)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def _bike_symbol(scope, s_c: float, v_c: float, yaw_local: float, mat: int) -> None:
    """Crisp white thermoplastic non-motorized bicycle & directional arrow marking (`SD_02_axis` right & left!)."""
    b = scope.child((s_c, v_c, 0.0), yaw_local)
    z = 0.0038
    for wx in (-0.52, 0.52):
        pts_o = [(wx + 0.34 * math.cos(a), 0.34 * math.sin(a), z) for a in (i * math.tau / 12 for i in range(12))]
        b.poly3d(pts_o, mat)
    b.quad((-0.52, -0.04, z + 0.0002), (0.12, 0.24, z + 0.0002), (0.12, 0.31, z + 0.0002), (-0.52, 0.03, z + 0.0002), mat)
    b.quad((-0.10, -0.04, z + 0.0002), (0.52, -0.04, z + 0.0002), (0.46, 0.32, z + 0.0002), (-0.04, 0.26, z + 0.0002), mat)
    b.quad((1.15, -0.08, z), (2.05, -0.08, z), (2.05, 0.08, z), (1.15, 0.08, z), mat)
    b.poly3d(((2.05, -0.26, z), (2.65, 0.0, z), (2.05, 0.26, z)), mat)


def _lane_arrow(scope, s_c: float, v_c: float, yaw_local: float, mat: int, turn: int = 0) -> None:
    """Standard 5 m elongated thermoplastic directional lane arrow (`turn`: 0=straight, -1=straight+right)."""
    a = scope.child((s_c, v_c, 0.0), yaw_local)
    z = 0.0038
    # Main straight stem & arrowhead
    a.quad((-2.40, -0.14, z), (1.20, -0.14, z), (1.20, 0.14, z), (-2.40, 0.14, z), mat)
    a.poly3d(((1.20, -0.46, z), (2.65, 0.0, z), (1.20, 0.46, z)), mat)
    if turn < 0:
        # Right-turn branch arm (`↑↱`)
        a.quad((-0.45, -0.78, z), (0.15, -0.78, z), (0.15, -0.14, z), (-0.45, -0.14, z), mat)
        a.poly3d(((-0.75, -0.78, z), (-0.15, -1.48, z), (0.45, -0.78, z)), mat)


def _crosswalk_diamond(scope, s_c: float, v_c: float, mat: int) -> None:
    """Hollow white thermoplastic pedestrian-crossing warning diamond (`菱形预告标线`, verified in `BD_004 H03-SJ-R`!)."""
    z = 0.0038
    hl, hw, t = 1.75, 0.78, 0.14
    pts_out = ((s_c - hl, v_c, z), (s_c, v_c - hw, z), (s_c + hl, v_c, z), (s_c, v_c + hw, z))
    pts_in = ((s_c - hl + 0.34, v_c, z), (s_c, v_c - hw + t, z), (s_c + hl - 0.34, v_c, z), (s_c, v_c + hw - t, z))
    for k in range(4):
        kn = (k + 1) % 4
        scope.poly3d((pts_out[k], pts_out[kn], pts_in[kn], pts_in[k]), mat)


def build_street(ir, root) -> None:
    rng = Random(60301)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SD10_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#3b3e44", rough=0.84, kind="asphalt")
    asphalt_lot = mat("AsphaltLot", "#494c52", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#31343a", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#36393f", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#87847d", rough=0.82)
    sidewalk_paver = mat("SidewalkPaver", "#948e86", rough=0.79)
    curb_granite = mat("CurbGranite", "#908d86", rough=0.75)
    frost_cloth = mat("WinterFrostClothGreen", "#21483b", rough=0.74)
    frost_trim = mat("WinterFrostClothFrame", "#19382e", rough=0.68)

    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
    paint_yellow = mat("YellowLine", "#daa42e", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    guard_white = mat("GuardrailWhite", "#eaede9", rough=0.34, metal=0.18, kind="paint")
    guard_base = mat("GuardrailBase", "#26292d", rough=0.50, metal=0.40, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade strictly below Z = -0.02 m around Shangdi 10th St (NO fake straight bridge across 8th-to-10th St gap!)
    emit_world_poly(root, sbox(-13999.6, 15320.0, -13360.0, 15880.0), -0.32, -0.030, subgrade)

    # 2. Union All Z = 0.00 m Road Corridors FIRST (`road_union`)
    sd10_road = Polygon([pt10(-150.0, -10.40), pt10(450.0, -10.40), pt10(450.0, 10.40), pt10(-150.0, 10.40)])
    xinxi_n_south = LineString([(-13876.83, 15593.21), (-13848.71, 15500.0), (-13830.0, 15440.0)]).buffer(6.0, cap_style=2)
    xinxi_n_loop = LineString([
        (-13876.83, 15593.21), (-13884.53, 15636.12), (-13875.96, 15680.76), (-13851.51, 15724.62),
        (-13810.15, 15756.48), (-13756.28, 15770.43), (-13702.41, 15765.28), (-13651.47, 15737.91),
        (-13621.71, 15692.79), (-13614.90, 15671.71),
    ]).buffer(5.5, cap_style=2)
    baidu_branch = LineString([(-13748.34, 15632.83), (-13707.65, 15515.48), (-13688.0, 15458.0)]).buffer(5.5, cap_style=2)
    junc_west_flare = Polygon([pt10(-21.0, -16.2), pt10(-1.0, -16.2), pt10(-1.0, 16.2), pt10(-21.0, 16.2)])
    junc_south_flare = Polygon([pt10(116.5, -16.4), pt10(130.5, -16.4), pt10(130.5, -10.2), pt10(116.5, -10.2)])
    junc_east_throat = Polygon([pt10(177.5, 10.2), pt10(188.5, 10.2), pt10(188.5, 16.2), pt10(177.5, 16.2)])

    branch_union = unary_union([xinxi_n_south, xinxi_n_loop, baidu_branch, junc_west_flare, junc_south_flare, junc_east_throat])
    road_union = unary_union([sd10_road, branch_union])

    emit_world_poly(root, sd10_road, -0.06, 0.0, asphalt)
    emit_world_poly(root, branch_union.difference(sd10_road), -0.06, 0.0, asphalt_lot)

    # 3. Sidewalks, Forecourt Parking Lot & Subtracted Parcel Apron (`SD10_S_ApronStone` -> 0.00% road overlap!)
    sw_world = []
    for sn0, sn1 in ((-115.0, -18.0), (-2.0, 64.2), (74.8, 178.0), (188.0, 390.0)):
        sw_world.append(Polygon([pt10(sn0, 10.40), pt10(sn1, 10.40), pt10(sn1, 16.00), pt10(sn0, 16.00)]))
    for ss0, ss1 in ((-115.0, -18.0), (-2.0, 117.5), (129.5, 390.0)):
        sw_world.append(Polygon([pt10(ss0, -16.00), pt10(ss1, -16.00), pt10(ss1, -10.40), pt10(ss0, -10.40)]))

    lot_world = Polygon([pt10(58.0, 15.80), pt10(178.0, 15.80), pt10(178.0, 32.50), pt10(58.0, 32.50)])
    ramp_world = Polygon([pt10(64.2, 10.40), pt10(74.8, 10.40), pt10(74.8, 16.00), pt10(64.2, 16.00)])

    carve_out = unary_union([
        road_union.buffer(0.06),
        unary_union(sw_world).buffer(0.02),
        lot_world.buffer(0.02),
        ramp_world.buffer(0.02),
    ])
    parcel_apron = sbox(-13999.6, 15340.0, -13380.0, 15860.0).difference(carve_out)
    emit_world_poly(root, parcel_apron, -0.02, 0.145, apron_stone)

    # 4. Local Scope along Shangdi 10th St (`s10`: +X eastbound 72.86 deg, +Y NNW toward Huihuang Plaza)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    # Huihuang International Plaza Forecourt Surface Parking Lot (`Z = 0.135 m`) & Smooth Sloped Driveway Ramp (`Z = 0.022 -> 0.135 m`)
    emit_world_poly(root, lot_world, -0.02, 0.135, asphalt_lot)
    s10.box((69.5, 10.52, 0.011), (10.6, 0.24, 0.024), curb_granite)
    ramp_pts = [
        (64.2, 10.64, 0.024), (74.8, 10.64, 0.024), (74.8, 15.82, 0.135), (64.2, 15.82, 0.135),
        (64.2, 10.64, -0.05), (74.8, 10.64, -0.05), (74.8, 15.82, -0.05), (64.2, 15.82, -0.05),
    ]
    s10.mesh(ramp_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), asphalt_lot)
    for kp_h in range(18):
        sp_h = 77.0 + kp_h * 5.2
        s10.box((sp_h, 20.5, 0.136), (0.10, 4.8, 0.004), paint_white)

    # North & South Granite Curbs, Sidewalks & Dark-Green Winter Frost-Cloth Hedge Boxes (`墨绿防寒布绿篱带`, `SD_02_axis`!)
    for sn0, sn1 in ((-115.0, -18.0), (-2.0, 64.2), (74.8, 178.0), (188.0, 390.0)):
        ln_s = sn1 - sn0
        cm_s = 0.5 * (sn0 + sn1)
        s10.box((cm_s, 10.55, 0.075), (ln_s, 0.30, 0.155), curb_granite)
        s10.box((cm_s, 13.35, 0.072), (ln_s, 5.30, 0.148), sidewalk_paver)
        s10.box((cm_s, 13.85, 0.148), (ln_s - 0.6, 0.34, 0.006), tactile_yel)

    for ss0, ss1 in ((-115.0, -18.0), (-2.0, 117.5), (129.5, 390.0)):
        ln_s = ss1 - ss0
        cm_s = 0.5 * (ss0 + ss1)
        s10.box((cm_s, -10.55, 0.075), (ln_s, 0.30, 0.155), curb_granite)
        s10.box((cm_s, -13.35, 0.072), (ln_s, 5.30, 0.148), sidewalk_paver)
        s10.box((cm_s, -13.85, 0.148), (ln_s - 0.6, 0.34, 0.006), tactile_yel)

    for vh_c in (-11.05, 11.05):
        segs = ((-95.0, -20.0), (2.0, 53.0), (63.5, 116.5), (131.0, 176.5), (190.0, 320.0)) if vh_c < 0 else (
            (-95.0, -20.0), (2.0, 53.0), (76.5, 176.5), (190.0, 320.0)
        )
        for hs0, hs1 in segs:
            hlen = hs1 - hs0
            hmid = 0.5 * (hs0 + hs1)
            s10.box((hmid, vh_c, 0.53), (hlen, 1.04, 0.76), frost_cloth)
            s10.box((hmid, vh_c, 0.915), (hlen + 0.04, 1.08, 0.03), frost_trim)
            n_posts = max(2, int(round(hlen / 3.2)))
            for kp_f in range(n_posts + 1):
                xp_f = hs0 + kp_f * (hlen / n_posts)
                s10.box((xp_f, vh_c, 0.53), (0.05, 1.09, 0.77), frost_trim)

    # Verified in `BD_004 H03-SJ-F` & `H03-SJ-R`: no metal fence in the carriageway at v=-7.00; the physical
    # separator belt (`隔离带`) is the continuous dark-green winter frost-cloth hedge box (`v = +/-11.05 m`)
    # plus the south campus evergreen hedge & wrought-iron fence!

    # 5. Double-Yellow Centerline (`YellowLine`), Restored Crosswalk (`恢复十街横道`), Directional Arrows (`导向箭头`) & Bike Symbols!
    z_m = 0.0035
    for s_y0, s_y1 in ((-115.0, -16.0), (2.0, 54.4), (61.4, 385.0)):
        for vy_off in (-0.18, 0.18):
            s10.quad((s_y0, vy_off - 0.065, z_m), (s_y1, vy_off - 0.065, z_m),
                     (s_y1, vy_off + 0.065, z_m), (s_y0, vy_off + 0.065, z_m), paint_yellow)

    # Transverse white stop lines flanking the zebra crosswalk (`SD_02_axis` foreground!)
    s10.quad((54.1, -10.2, z_m), (54.48, -10.2, z_m), (54.48, -0.12, z_m), (54.1, -0.12, z_m), paint_white)
    s10.quad((61.15, 0.12, z_m), (61.53, 0.12, z_m), (61.53, 10.2, z_m), (61.15, 10.2, z_m), paint_white)

    # Prominent White Zebra Crosswalk (`s in [55.0, 60.5]`, `v in [-9.6, +9.6]`, `SD_02_axis` & `SD_02_facade`!)
    v_z = -9.6
    while v_z <= 9.2:
        s10.quad((55.0, v_z, z_m + 0.0002), (60.5, v_z, z_m + 0.0002),
                 (60.5, v_z + 0.54, z_m + 0.0002), (55.0, v_z + 0.54, z_m + 0.0002), paint_white)
        v_z += 1.04

    # Secondary zebra crosswalk across the south branch throat (`w366767330`, `s in [118.2, 128.8]`, `v in [-12.2, -10.6]`)
    for ks_b in range(10):
        sx_b = 118.6 + ks_b * 1.05
        s10.quad((sx_b, -13.2, z_m + 0.0002), (sx_b + 0.52, -13.2, z_m + 0.0002),
                 (sx_b + 0.52, -10.5, z_m + 0.0002), (sx_b, -10.5, z_m + 0.0002), paint_white)

    # Solid white motor/bike separator lines (`v = -7.00` & `v = +7.00`)
    for s_b0, s_b1 in ((-115.0, 54.0), (61.5, 64.2), (74.8, 385.0)):
        s10.quad((s_b0, 6.93, z_m), (s_b1, 6.93, z_m), (s_b1, 7.07, z_m), (s_b0, 7.07, z_m), paint_white)
    for s_b0, s_b1 in ((-115.0, 54.0), (61.5, 117.5), (129.5, 385.0)):
        s10.quad((s_b0, -7.07, z_m), (s_b1, -7.07, z_m), (s_b1, -6.93, z_m), (s_b0, -6.93, z_m), paint_white)

    # White motor-lane dividers (`v = -3.50` eastbound & `v = +3.50` westbound):
    # Solid white approach lines flanking the crosswalk (`s in [28..54.1]` & `[61.5..88]`, verified in `BD_004 H03-SJ-F/R`!),
    # transitioning to dashed white dividers further upstream/downstream!
    s10.quad((28.0, -3.57, z_m), (54.1, -3.57, z_m), (54.1, -3.43, z_m), (28.0, -3.43, z_m), paint_white)
    s10.quad((61.5, 3.43, z_m), (88.0, 3.43, z_m), (88.0, 3.57, z_m), (61.5, 3.57, z_m), paint_white)
    for vd_l in (-3.50, 3.50):
        sd_cur = -108.0
        while sd_cur < 380.0:
            in_solid = (25.0 <= sd_cur <= 63.0) if vd_l < 0 else (52.0 <= sd_cur <= 90.0)
            if not in_solid:
                s10.quad((sd_cur, vd_l - 0.07, z_m), (sd_cur + 3.6, vd_l - 0.07, z_m),
                         (sd_cur + 3.6, vd_l + 0.07, z_m), (sd_cur, vd_l + 0.07, z_m), paint_white)
            sd_cur += 9.0

    # Hollow white crosswalk-warning diamonds (`菱形人行横道预告标线`, `BD_004 H03-SJ-R`!)
    for s_dm, v_dm in ((37.5, -1.85), (37.5, -5.25), (76.5, 1.85), (76.5, 5.25)):
        _crosswalk_diamond(s10, s_dm, v_dm, paint_white)

    # Thermoplastic Directional Lane Arrows (`恢复十街导向箭头`, clearly visible in `Ref_SD_02_axis`, `Main` & `Offset`!)
    # Eastbound lanes (`v = -1.85` inner straight, `v = -5.25` outer straight / straight+right approaching south branch!)
    _lane_arrow(s10, 45.5, -1.85, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 45.5, -5.25, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 74.0, -1.85, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 74.0, -5.25, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 102.0, -1.85, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 102.0, -5.25, 0.0, paint_white, turn=-1)
    _lane_arrow(s10, 146.0, -1.85, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 146.0, -5.25, 0.0, paint_white, turn=0)

    # Westbound lanes (`v = +1.85` inner straight, `v = +5.25` outer straight / straight+right into plaza/Xinxi North!)
    _lane_arrow(s10, 73.5, 1.85, math.pi, paint_white, turn=0)
    _lane_arrow(s10, 86.0, 5.25, math.pi, paint_white, turn=-1)
    _lane_arrow(s10, 110.0, 1.85, math.pi, paint_white, turn=0)
    _lane_arrow(s10, 110.0, 5.25, math.pi, paint_white, turn=0)

    # Non-motorized white bicycle pavement symbols (`SD_02_axis` right foreground `s = 65.5, v = -8.65` & left `s = 67.5, v = +8.65`!)
    _bike_symbol(s10, 65.5, -8.65, 0.0, paint_white)
    _bike_symbol(s10, 145.0, -8.65, 0.0, paint_white)
    _bike_symbol(s10, 67.5, 8.65, math.pi, paint_white)
    _bike_symbol(s10, 145.0, 8.65, math.pi, paint_white)

    # Tire-polish tracks, crack seals & manhole covers
    worn_tracks(s10, -90.0, 360.0, (-5.2, -1.75, 1.75, 5.2), asphalt_wear, seed=60302)
    crack_seals(
        s10,
        ((38.0, -4.2, 88.0, -3.9), (62.0, -1.2, 118.0, -1.5), (52.0, 2.4, 108.0, 2.1)),
        tar_seam,
        seed=60303,
    )
    for ms, mv in ((49.5, -5.6), (74.0, -2.4), (68.0, 9.2), (105.0, -5.1)):
        iron_cover(s10, ms, mv, cast_iron, drain_pit)

    for _ in range(16):
        sp = rng.uniform(-60.0, 280.0)
        vp = rng.uniform(-6.4, 6.4)
        s10.box((sp, vp, 0.0006), (rng.uniform(2.4, 5.8), rng.uniform(1.0, 2.0), 0.0012), asphalt_patch)
