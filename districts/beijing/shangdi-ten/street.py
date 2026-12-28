"""Shangdi 10th St (上地十街 w174581525) IT Commuter Corridor, Crosswalk & Bike Separators (`shangdi-ten`).

World-aligned metric frame (`ORIGIN = (-13800.0, 15620.0, 0.0)`, `rotation_deg = 0.0`):
  wx = -13800.0 + lx, wy = 15620.0 + ly
  Tile bounds `[-14000, 15000, -13000, 16000]` -> `lx in [-200.0, +800.0]`, `ly in [-620.0, +380.0]`.

Follows `BJ06-ports.md`:
  - Models the verified Shangdi 10th St (`w174581525`) corridor, its west T/loop junction with Xinxi North Rd
    (`信息北路 w174649370` southbound one-way & `w691135604` north loop at `(-13876.83, 15593.21)`), and its
    east branch road (`w366767330` at `(-13748.34, 15632.83)`).
  - Does NOT extrapolate a fake straight road across the ~580 m unphotographed 8th-to-10th St gap down to `Y = 15000`.
  - Registered `SD_02_axis` (`(-13810.4, 15608.5)`, heading `72.93 deg`) sits at `(s = 57.12 m, v = -4.96 m)`
    in the outer eastbound motor lane, `+4.96 m` right (south) of the double-yellow centerline (`YellowLine`
    at `v = +/-0.18 m`), crossing the white zebra crosswalk (`s in [54.6, 60.6]`) with non-motorized bike
    lanes (`v in [-10.4, -7.0]` & `[+7.0, +10.4]`) and dark-green winter frost-cloth hedge boxes (`SD_02_axis`!).
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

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
    # Forward white arrow ahead of bicycle icon
    b.quad((1.15, -0.08, z), (2.05, -0.08, z), (2.05, 0.08, z), (1.15, 0.08, z), mat)
    b.poly3d(((2.05, -0.26, z), (2.65, 0.0, z), (2.05, 0.26, z)), mat)


def build_street(ir, root) -> None:
    rng = Random(60301)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SD10_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#46494e", rough=0.84, kind="asphalt")
    asphalt_lot = mat("AsphaltLot", "#505358", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3a3d42", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#404247", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#26282a", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#86837c", rough=0.82)
    sidewalk_paver = mat("SidewalkPaver", "#948e86", rough=0.79)
    curb_granite = mat("CurbGranite", "#908d86", rough=0.75)
    frost_cloth = mat("WinterFrostClothGreen", "#21483b", rough=0.74)
    frost_trim = mat("WinterFrostClothFrame", "#19382e", rough=0.68)

    paint_white = mat("WhiteLine", "#e2dfd5", rough=0.60, kind="paint")
    paint_yellow = mat("YellowLine", "#d4a034", rough=0.60, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade & Commuter District Ground Seal around Shangdi 10th St (`Y in [15320, 15880]`, no fake line to Y=15000!)
    emit_world_poly(root, sbox(-13999.6, 15320.0, -13360.0, 15880.0), -0.32, -0.008, subgrade)
    emit_world_poly(root, sbox(-13999.6, 15340.0, -13380.0, 15860.0), -0.008, 0.145, apron_stone)

    # 2. Shangdi 10th St (`上地十街 w174581525`) Full 20.8 m Curb-to-Curb Asphalt Corridor (`v in [-10.40, +10.40]`)
    # Reaches West boundary X = -14000 (`s = -145`) and East to `s = +450` (`X ~ -13436`)
    sd10_road = Polygon([pt10(-150.0, -10.40), pt10(450.0, -10.40), pt10(450.0, 10.40), pt10(-150.0, 10.40)])
    emit_world_poly(root, sd10_road, -0.06, 0.0, asphalt)

    # Intersecting local branches (short local stubs only, respecting one-way w174649370 & no fake bridge to 5th St!):
    # - Xinxi North Rd (`信息北路 w174649370` southbound stub to Y=15440 & `w691135604` north loop around Huihuang!)
    xinxi_n_south = LineString([(-13876.83, 15593.21), (-13848.71, 15500.0), (-13830.0, 15440.0)])
    emit_world_poly(root, xinxi_n_south.buffer(6.0, cap_style=2), -0.06, 0.0, asphalt_lot)
    xinxi_n_loop = LineString([
        (-13876.83, 15593.21), (-13884.53, 15636.12), (-13875.96, 15680.76), (-13851.51, 15724.62),
        (-13810.15, 15756.48), (-13756.28, 15770.43), (-13702.41, 15765.28), (-13651.47, 15737.91),
        (-13621.71, 15692.79), (-13614.90, 15671.71),
    ])
    emit_world_poly(root, xinxi_n_loop.buffer(5.5, cap_style=2), -0.06, 0.0, asphalt_lot)
    # - South branch road between Baidu Campus & Digital Tech Plaza (`w366767330` at `s = 123.6 m`)
    baidu_branch = LineString([(-13748.34, 15632.83), (-13707.65, 15515.48), (-13688.0, 15458.0)])
    emit_world_poly(root, baidu_branch.buffer(5.5, cap_style=2), -0.06, 0.0, asphalt_lot)

    # 3. Local Scope along Shangdi 10th St (`s10`: +X eastbound 72.86 deg, +Y NNW toward Huihuang Plaza)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    # Huihuang International Plaza Forecourt Surface Parking Lot (`s in [58.0, 178.0]`, `v in [15.8, 32.5]`, `SD_02_facade`!)
    s10.box((118.0, 24.15, 0.065), (120.0, 16.7, 0.135), asphalt_lot)
    # Driveway throat connecting parking lot across north sidewalk (`s in [64.2, 74.8]`, `v in [10.4, 16.2]`)
    s10.box((69.5, 13.3, 0.045), (10.6, 5.8, 0.095), asphalt_lot)
    for kp_h in range(18):
        sp_h = 77.0 + kp_h * 5.2
        s10.box((sp_h, 20.5, 0.136), (0.10, 4.8, 0.004), paint_white)

    # North & South Granite Curbs, Sidewalks & Dark-Green Winter Frost-Cloth Hedge Boxes (`墨绿防寒布绿篱带`, `SD_02_axis`!)
    # North curb (`v in [10.40, 16.0]`, interrupted at west junction `[-16..-4]`, driveway `[64.2..74.8]`, east throat `[178..188]`)
    for sn0, sn1 in ((-115.0, -18.0), (-2.0, 64.2), (74.8, 178.0), (188.0, 390.0)):
        ln_s = sn1 - sn0
        cm_s = 0.5 * (sn0 + sn1)
        s10.box((cm_s, 10.55, 0.075), (ln_s, 0.30, 0.155), curb_granite)
        s10.box((cm_s, 13.35, 0.072), (ln_s, 5.30, 0.148), sidewalk_paver)
        s10.box((cm_s, 13.85, 0.148), (ln_s - 0.6, 0.34, 0.006), tactile_yel)

    # South curb (`v in [-16.0, -10.40]`, interrupted at south branch `[117.5..129.5]`)
    for ss0, ss1 in ((-115.0, -18.0), (-2.0, 117.5), (129.5, 390.0)):
        ln_s = ss1 - ss0
        cm_s = 0.5 * (ss0 + ss1)
        s10.box((cm_s, -10.55, 0.075), (ln_s, 0.30, 0.155), curb_granite)
        s10.box((cm_s, -13.35, 0.072), (ln_s, 5.30, 0.148), sidewalk_paver)
        s10.box((cm_s, -13.85, 0.148), (ln_s - 0.6, 0.34, 0.006), tactile_yel)

    # Signature Dark-Green Winter Frost-Cloth Wrapped Roadside Hedge Boxes (`SD_02_axis` left & right, `SD_02_facade` right!)
    # Paused cleanly at the zebra crosswalk (`s in [53.2, 63.8]`) and parking throat (`s in [63.8, 76.2]`)!
    for vh_c in (-11.05, 11.05):
        segs = ((-95.0, -20.0), (2.0, 53.0), (76.5, 116.5), (131.0, 176.5), (190.0, 320.0)) if vh_c < 0 else (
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

    # 4. Double-Yellow Centerline (`YellowLine`), Lane Markings, Bike Icons & Foreground Zebra Crosswalk!
    z_m = 0.0035
    # Double-yellow centerline at `v = -0.18` and `v = +0.18` (width 0.13 m each -> camera at v = -4.96 m is +4.96 m right!)
    for s_y0, s_y1 in ((-115.0, -16.0), (2.0, 54.4), (61.4, 385.0)):
        for vy_off in (-0.18, 0.18):
            s10.quad((s_y0, vy_off - 0.065, z_m), (s_y1, vy_off - 0.065, z_m),
                     (s_y1, vy_off + 0.065, z_m), (s_y0, vy_off + 0.065, z_m), paint_yellow)

    # Transverse white stop lines flanking the zebra crosswalk (`SD_02_axis` foreground!)
    s10.quad((54.1, -10.2, z_m), (54.45, -10.2, z_m), (54.45, -0.12, z_m), (54.1, -0.12, z_m), paint_white)
    s10.quad((61.15, 0.12, z_m), (61.50, 0.12, z_m), (61.50, 10.2, z_m), (61.15, 10.2, z_m), paint_white)

    # Prominent White Zebra Crosswalk right under/ahead of `SD_02_axis` (`s in [55.0, 60.5]`, `v in [-9.8, +9.8]`)!
    v_z = -9.6
    while v_z <= 9.2:
        s10.quad((55.0, v_z, z_m + 0.0002), (60.5, v_z, z_m + 0.0002),
                 (60.5, v_z + 0.52, z_m + 0.0002), (55.0, v_z + 0.52, z_m + 0.0002), paint_white)
        v_z += 1.04

    # Solid white motor/bike separator lines (`v = -7.00` & `v = +7.00`)
    for s_b0, s_b1 in ((-115.0, 54.0), (61.5, 64.2), (74.8, 385.0)):
        s10.quad((s_b0, 6.93, z_m), (s_b1, 6.93, z_m), (s_b1, 7.07, z_m), (s_b0, 7.07, z_m), paint_white)
    for s_b0, s_b1 in ((-115.0, 54.0), (61.5, 117.5), (129.5, 385.0)):
        s10.quad((s_b0, -7.07, z_m), (s_b1, -7.07, z_m), (s_b1, -6.93, z_m), (s_b0, -6.93, z_m), paint_white)

    # Dashed white motor-lane lines (`v = -3.50` eastbound & `v = +3.50` westbound)
    for vd_l in (-3.50, 3.50):
        sd_cur = -108.0
        while sd_cur < 380.0:
            if not (51.0 <= sd_cur <= 63.0):
                s10.quad((sd_cur, vd_l - 0.07, z_m), (sd_cur + 3.6, vd_l - 0.07, z_m),
                         (sd_cur + 3.6, vd_l + 0.07, z_m), (sd_cur, vd_l + 0.07, z_m), paint_white)
            sd_cur += 9.0

    # Non-motorized white bicycle pavement symbols (`SD_02_axis` right foreground `s = 65.5, v = -8.6` & left `s = 67.0, v = +8.6`!)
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

    for _ in range(18):
        sp = rng.uniform(-60.0, 280.0)
        vp = rng.uniform(-9.2, 9.2)
        s10.box((sp, vp, 0.0006), (rng.uniform(2.4, 6.0), rng.uniform(1.0, 2.2), 0.0012), asphalt_patch)
