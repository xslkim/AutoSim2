"""798 Art Zone (C01 art798) — Multi-Season Environment & Shared Beijing Traffic Assets.

Strictly separates seasonal & temporal evidence across the three georeferenced sectors
using shared `beijing_assets.foliage` and `beijing_assets.traffic`:
  1. Sector A (`Main` / `Offset` / `Ref_ART_03_798Bauhaus`, 2016-01 winter baseline + C01-F/C01-R spatial
     tree anchor):
     - Hero tall winter Sophora (`winter_street_tree` + overhanging NE boughs) rooted on the multi-step
       red-brick terrace platform at `(-9.60, +2.65, PLAZA_Z = 0.34)`, casting crisp winter branch shadows
       onto the perforated brick gable in `ART_03` while realizing the exact `C01-F` / `C01-R` gable vs
       tree vs east bent-pipe gantry occlusion order (zero solidified temporary umbrellas or BMW boards).
     - `hedge_fringe` winter boxwood planter beds, alley winter trees, grounded `beijing_assets.traffic`
       foreground white SUV (`(1.58, 11.55, 0.0)` facing South `-pi/2 + 0.03`), alley sedans, cyclist &
       winter gallery visitors.
  2. Sector B (`Ref_ART_04_798GallerySt`, 2013-07 summer baseline, `uc` scope):
     - Spreading `summer_sophora` colonnade & `hedge_fringe` in the permanent stone planters, left-side
       UCCA evergreen conifer & summer trees, oncoming Beijing taxi, and summer pedestrians.
  3. Sector C (`Ref_ART_01_axis`, 2019-02 winter baseline, `jx` scope):
     - Bare `winter_street_tree` rows alternating on the north verge with dark `evergreen_cypress` cones,
       foreground-right Beijing navy-gold taxi, 798 North vehicular-gate white SUV, bike-corral shared
       cycles, traffic signals, streetlights, and winter pedestrians.
"""

from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, summer_sophora, winter_street_tree
from beijing_assets.traffic import car as shared_car
from beijing_assets.traffic import cycle as shared_cycle
from beijing_assets.traffic import palette as traffic_palette
from beijing_assets.traffic import pedestrian as shared_pedestrian
from street import PLAZA_Z, SECTOR_B_ORIGIN, SECTOR_B_YAW, SECTOR_C_ORIGIN, SECTOR_C_YAW


def _overhanging_winter_boughs(scope, rng: Random, bark_mat: int, twig_mat: int) -> None:
    """Crooked overarching NE winter limbs from the platform tree casting diagonal shadows across ART_03."""
    origin = (0.12, 0.18, 3.35)
    for az0, pitch0, reach, r0 in (
        (0.92, 0.38, 5.20, 0.072),
        (1.18, 0.44, 4.85, 0.066),
        (0.68, 0.30, 4.95, 0.060),
    ):
        cur = origin
        az, pt, rad = az0, pitch0, r0
        for seg in range(4):
            az += rng.uniform(-0.22, 0.22)
            pt = max(-0.18, pt + rng.uniform(-0.14, 0.16))
            dl = (reach / 4.0) * rng.uniform(0.90, 1.12)
            nxt = (cur[0] + dl * cos(az) * cos(pt), cur[1] + dl * sin(az) * cos(pt), cur[2] + dl * sin(pt))
            nxt_r = max(0.012, rad * 0.72)
            scope.cylinder(cur, nxt, rad, bark_mat if seg < 2 else twig_mat, 6, r2=nxt_r)
            if seg >= 1:
                for side in (-1.0, 1.0):
                    fa = az + side * rng.uniform(0.45, 0.85)
                    fl = dl * rng.uniform(0.75, 1.15)
                    tip = (nxt[0] + fl * cos(fa), nxt[1] + fl * sin(fa), nxt[2] + fl * rng.uniform(0.05, 0.38))
                    scope.cylinder(nxt, tip, nxt_r * 0.75, twig_mat, 5, r2=0.006)
            cur, rad = nxt, nxt_r


def _industrial_alley_lamp(scope, cast_iron: int, galv: int, lamp_emit: int, x: float, y: float, side: float = -1.0, z0: float = 0.15) -> None:
    p = scope.child((x, y, z0))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.05), 0.11, cast_iron, 10, r2=0.085)
    p.cylinder((0.0, 0.0, 1.05), (0.0, 0.0, 6.10), 0.070, cast_iron, 10, r2=0.048)
    pts = ((0.0, 0.0, 5.92), (side * 0.42, 0.0, 6.32), (side * 0.96, 0.0, 6.40), (side * 1.26, 0.0, 6.24))
    for a, c in zip(pts, pts[1:]):
        p.cylinder(a, c, 0.024, cast_iron, 7)
    hx = side * 1.26
    p.cylinder((hx, 0.0, 6.28), (hx, 0.0, 6.14), 0.08, galv, 12, r2=0.23)
    p.cylinder((hx, 0.0, 6.15), (hx, 0.0, 6.10), 0.14, lamp_emit, 12, r2=0.11)


def _boulevard_lamp(scope, pole_mat: int, dark_mat: int, lens_mat: int, u: float, v: float, arm_dv: float, z0: float = 0.15) -> None:
    scope.cylinder((u, v, z0), (u, v, 8.2), 0.105, pole_mat, 9, r2=0.065)
    scope.cylinder((u, v, 8.1), (u, v + 0.55 * arm_dv, 9.2), 0.055, pole_mat, 7, r2=0.042)
    scope.cylinder((u, v + 0.55 * arm_dv, 9.2), (u, v + arm_dv, 9.55), 0.042, pole_mat, 7, r2=0.032)
    scope.box((u, v + arm_dv * 1.05, 9.56), (0.24, 0.48, 0.09), dark_mat)
    scope.box((u, v + arm_dv * 1.05, 9.51), (0.18, 0.38, 0.02), lens_mat)


def _no_parking_sign(root, pole_mat: int, dark_steel: int, blue_mat: int, red_mat: int, white_mat: int, x: float, y: float, z0: float) -> None:
    s = root.child((x, y, z0))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.24), 0.030, pole_mat, 12)
    plate = s.child((0.0, -0.035, 1.94), -0.22)
    plate.box((0.0, 0.010, 0.0), (0.50, 0.012, 0.62), white_mat)
    plate.box((0.0, 0.001, 0.08), (0.46, 0.008, 0.42), blue_mat)
    plate.box((0.0, 0.001, -0.19), (0.46, 0.008, 0.12), blue_mat)
    plate.cylinder((0.0, -0.003, 0.09), (0.0, -0.009, 0.09), 0.15, red_mat, 22)
    plate.cylinder((0.0, -0.010, 0.09), (0.0, -0.014, 0.09), 0.11, blue_mat, 22)
    plate.beam((-0.095, -0.016, 0.185), (0.095, -0.016, -0.005), 0.034, 0.010, red_mat)


def _street_name_tsign(root, pole_mat: int, blue_mat: int, green_mat: int, white_mat: int, x: float, y: float, z0: float) -> None:
    s = root.child((x, y, z0))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.52), 0.034, pole_mat, 10)
    s.box((0.0, 0.0, 2.36), (1.10, 0.044, 0.30), pole_mat)
    for sy_f in (-0.024, 0.024):
        s.box((0.0, sy_f, 2.41), (1.06, 0.010, 0.19), blue_mat)
        s.box((0.0, sy_f, 2.26), (1.06, 0.010, 0.10), white_mat)
    s.text_3d("706北一街", (0.0, -0.032, 2.41), 0.11, white_mat, local_yaw=0.0, max_width=0.76, depth=0.010)
    s.text_3d("西 W     E 东", (0.0, -0.032, 2.26), 0.066, green_mat, local_yaw=0.0, max_width=0.90, depth=0.008)


def build_env(ir, root) -> None:
    rng = Random(798501)
    bark = ir.mat("A798_E_Bark", "#50463c", rough=0.90)
    twig = ir.mat("A798_E_Twig", "#63574a", rough=0.87)
    lime_wash = ir.mat("A798_E_LimeWash", "#dcd9cf", rough=0.85)
    box_leaves = [
        ir.mat(f"A798_E_BoxLeaf{i}", c, kind="leaf", rough=0.72)
        for i, c in enumerate(("#23391d", "#314b27", "#425d32"))
    ]
    summer_leaves = [
        ir.mat(f"A798_E_SumLeaf{i}", c, kind="leaf", rough=0.70)
        for i, c in enumerate(("#274421", "#35582b", "#466c36", "#587e42"))
    ]
    pine_leaves = [
        ir.mat(f"A798_E_Pine{i}", c, kind="leaf", rough=0.77)
        for i, c in enumerate(("#213829", "#2d4632", "#3a5538"))
    ]
    pole_galv = ir.mat("A798_E_PoleGalv", "#c6ccd0", kind="metal", rough=0.34, metal=0.60)
    cast_iron = ir.mat("A798_E_CastIron", "#2a2e33", kind="metal", rough=0.42, metal=0.56)
    sign_blue = ir.mat("A798_E_SignBlue", "#1e55a2", kind="paint", rough=0.32)
    sign_green = ir.mat("A798_E_SignGreen", "#216b43", kind="paint", rough=0.34)
    sign_red = ir.mat("A798_E_SignRed", "#c72a26", kind="paint", rough=0.32)
    sign_white = ir.mat("A798_E_SignWhite", "#f1f0ea", kind="paint", rough=0.35)
    wood_mat = ir.mat("A798_E_Wood", "#744f34", rough=0.68)
    lamp_emit = ir.mat("A798_E_LampEmit", "#f6ebd0", rough=0.26, emit=0.95)
    sculp_red = ir.mat("A798_E_SculptRed", "#c44528", kind="paint", rough=0.30, metal=0.22)

    # =========================================================================
    # 1. SECTOR A (`706北一街` & Enjoy Art Museum — 2016-01 WINTER)
    # =========================================================================
    # Hero tall winter Sophora on the multi-step red-brick terrace platform at (-9.60, +2.65, PLAZA_Z)!
    hero_tree = root.child((-9.60, 2.65, PLAZA_Z), 0.35)
    winter_street_tree(
        hero_tree, rng, bark, twig, scale=1.34, fine_branches=True, trunk_sides=16, lime=lime_wash
    )
    _overhanging_winter_boughs(hero_tree, rng, bark, twig)

    # Secondary west-plaza winter tree & winter bamboo tufts in far-west grey-brick planter
    winter_street_tree(
        root.child((-30.6, 8.8, PLAZA_Z), 1.2), rng, bark, twig,
        scale=1.12, fine_branches=True, trunk_sides=16, lime=lime_wash,
    )
    root.box((-31.1, 16.6, PLAZA_Z + 0.58), (4.6, 0.75, 0.42), box_leaves[1])
    hedge_fringe(root.child((-33.4, 16.6, PLAZA_Z + 0.36), 0.0), rng, twig, box_leaves, 4.6, 1.05, 0.95)

    # East alley brick planter winter boxwood hedges (`hedge_fringe` + recessed dark foliage core)
    for hy0, hy1 in ((6.48, 14.22), (16.18, 34.00)):
        hlen = hy1 - hy0
        root.box((4.95, 0.5 * (hy0 + hy1), 0.44), (0.42, hlen - 0.24, 0.46), box_leaves[0])
        hedge_fringe(root.child((4.95, hy0, 0.19), pi * 0.5), rng, twig, box_leaves, hlen, 0.76, 0.68)

    # Low boxwood hedge under East-side industrial bent-pipe gantry (lx in [6.5, 27.0], ly = 2.52, C01-R!)
    root.box((16.8, 2.52, 0.56), (19.8, 0.52, 0.38), box_leaves[0])
    hedge_fringe(root.child((6.6, 2.52, 0.34), 0.0), rng, twig, box_leaves, 20.4, 0.80, 0.56)

    # Small wooden gallery A-frame chalkboard between the two East alley hedges (lx = 5.02, ly = 15.22, ART_03!)
    af = root.child((5.02, 15.22, 0.15), -0.35)
    af.box((0.0, -0.10, 0.46), (0.46, 0.04, 0.78), wood_mat)
    af.box((0.0, 0.10, 0.46), (0.46, 0.04, 0.78), wood_mat)

    # Alley & 797 Rd winter street trees (`winter_street_tree`)
    for tx, ty, sc, fine in (
        (5.10, 37.2, 1.16, True),
        (5.10, 51.8, 1.20, True),
        (-3.55, 63.5, 1.06, False),
        (5.10, 74.2, 1.15, False),
        (-3.55, 92.0, 1.08, False),
        (5.10, 112.0, 1.12, False),
        (-62.0, -13.4, 1.08, False),
        (-40.0, -13.4, 1.10, True),
        (-20.5, -13.4, 1.12, True),
        (18.5, -13.4, 1.10, True),
        (42.0, -13.4, 1.08, False),
        (23.5, 3.10, 1.10, False),
        (46.0, 3.10, 1.06, False),
    ):
        winter_street_tree(
            root.child((tx, ty, 0.15), rng.random() * tau), rng, bark, twig,
            scale=sc, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime_wash,
        )

    # Regulatory No-Parking sign (NE plaza pedestal), 706 North 1st St T-sign, alley lamps & plaza sculpture
    _no_parking_sign(root, pole_galv, cast_iron, sign_blue, sign_red, sign_white, -3.28, 18.05, PLAZA_Z)
    _street_name_tsign(root, pole_galv, sign_blue, sign_green, sign_white, -15.4, 2.45, PLAZA_Z)
    for ly_l in (31.2, 60.5, 96.0, 136.0):
        _industrial_alley_lamp(root, cast_iron, pole_galv, lamp_emit, 4.78, ly_l, side=-1.0, z0=0.15)
    sc = root.child((-29.6, 11.6, PLAZA_Z), 0.35)
    sc.box((0.0, 0.0, 0.16), (1.36, 1.16, 0.32), cast_iron)
    sc.beam((-0.30, -0.15, 0.32), (0.15, 0.12, 1.70), 0.24, 0.18, sculp_red)
    sc.beam((0.15, 0.12, 1.60), (-0.28, 0.24, 2.65), 0.20, 0.15, sculp_red)

    # =========================================================================
    # 2. SECTOR B (`798路` UCCA Gallery Pedestrian Street — 2013-07 SUMMER, `uc` scope)
    # =========================================================================
    uc = root.child(SECTOR_B_ORIGIN, SECTOR_B_YAW)

    # Right (-V, North) permanent stone-planter shrub beds (`hedge_fringe`) & tall spreading summer tree row!
    for pu0, pu1 in ((-7.6, 10.6), (21.0, 38.0), (46.0, 77.4)):
        plen = pu1 - pu0
        uc.box((0.5 * (pu0 + pu1), -4.64, 0.84), (plen - 0.5, 1.10, 0.32), summer_leaves[0])
        hedge_fringe(uc.child((pu0, -4.64, 0.68), 0.0), rng, twig, summer_leaves, plen, 1.45, 0.62)

    for idx, su in enumerate((4.5, 12.2, 20.5, 29.5, 39.5, 51.0, 64.0, 80.0, 98.0, 120.0)):
        summer_sophora(
            uc.child((su, -7.45, 0.15), rng.random() * tau),
            rng, bark, twig, summer_leaves,
            scale=rng.uniform(1.12, 1.28),
            overhang_se=(idx < 4),
            distant=(idx >= 6),
        )

    # Left (+V, South = UCCA frontage): tall conifer in front of brick windows + summer street trees (ART_04!)
    evergreen_cypress(uc.child((16.8, 5.2, 0.15), 0.4), rng, bark, pine_leaves, height=11.4, radius=1.85)
    for idx, lu in enumerate((33.5, 48.0, 65.0, 86.0, 112.0)):
        summer_sophora(
            uc.child((lu, 5.6, 0.15), rng.random() * tau),
            rng, bark, twig, summer_leaves,
            scale=rng.uniform(1.00, 1.16),
            distant=(idx >= 3),
        )
    for lu_l in (26.0, 56.0, 88.0):
        _industrial_alley_lamp(uc.child((lu_l, 4.15, 0.0), pi * 0.5), cast_iron, pole_galv, lamp_emit, 0.0, 0.0, side=1.0, z0=0.15)

    # =========================================================================
    # 3. SECTOR C (`酒仙桥北路` 798 North Outer Street — 2019-02 WINTER, `jx` scope)
    # =========================================================================
    jx = root.child(SECTOR_C_ORIGIN, SECTOR_C_YAW)

    # North (-V, right of camera) verge: alternating bare winter sophoras & dark evergreen cypresses (ART_01_axis!)
    for idx, nu in enumerate((7.8, 17.5, 29.0, 41.0, 54.0, 68.0, 84.0, 104.0, 128.0, 156.0, 188.0)):
        winter_street_tree(
            jx.child((nu, -7.05, 0.15), rng.random() * tau),
            rng, bark, twig,
            scale=1.18 if idx < 3 else rng.uniform(0.98, 1.12),
            fine_branches=(idx < 4),
            trunk_sides=16 if idx < 4 else 9,
        )
    for cu, ch in ((2.4, 7.8), (21.6, 7.2), (46.5, 8.0), (75.0, 7.6), (114.0, 7.8)):
        evergreen_cypress(jx.child((cu, -7.20, 0.15), rng.random() * pi), rng, bark, pine_leaves, height=ch, radius=1.55)

    # South (+V, left of camera = 798 North outer sidewalk) winter street trees (skipping 车行口 [15, 27]!)
    for idx, su in enumerate((5.2, 13.4, 29.2, 38.8, 49.5, 62.0, 78.0, 98.0, 122.0, 152.0)):
        winter_street_tree(
            jx.child((su, 14.55, 0.15), rng.random() * tau),
            rng, bark, twig,
            scale=1.22 if idx < 3 else rng.uniform(1.00, 1.14),
            fine_branches=(idx < 4),
            trunk_sides=16 if idx < 4 else 9,
        )

    # Boulevard streetlights, bike-corral regulatory blue signs & red traffic signal ahead (ART_01_axis left!)
    for lu_b in (16.0, 48.0, 82.0, 118.0, 156.0):
        _boulevard_lamp(jx, pole_galv, cast_iron, lamp_emit, lu_b, -6.55, 1.65, z0=0.15)
        _boulevard_lamp(jx, pole_galv, cast_iron, lamp_emit, lu_b + 14.0, 14.10, -1.65, z0=0.15)

    for su_sgn, sv_sgn in ((8.4, 14.2), (13.8, 14.4)):
        jx.cylinder((su_sgn, sv_sgn, 0.15), (su_sgn, sv_sgn, 2.55), 0.032, pole_galv, 8)
        jx.box((su_sgn, sv_sgn, 2.32), (0.04, 0.46, 0.54), sign_blue)
    # Traffic signal post ahead on left (u = 36.5, v = 10.6, showing red aspect in ART_01_axis!)
    jx.cylinder((36.5, 10.6, 0.02), (36.5, 10.6, 3.65), 0.065, pole_galv, 10)
    jx.box((36.4, 10.6, 3.25), (0.22, 0.28, 0.76), cast_iron)
    jx.cylinder((36.28, 10.6, 3.46), (36.25, 10.6, 3.46), 0.085, sign_red, 12)


def build_traffic(ir, root) -> None:
    """Place grounded vehicles, shared cycles & seasonal pedestrians across all 3 sectors."""
    tp = traffic_palette(ir, "A798_T_")
    taxi_navy = ir.mat("A798_T_TaxiNavy", "#1d3556", kind="paint", rough=0.25, metal=0.34)
    taxi_gold = ir.mat("A798_T_TaxiGold", "#e3a71e", kind="paint", rough=0.26, metal=0.18)

    # =========================================================================
    # 1. SECTOR A (`706北一街` & Narrow Alley — 2016-01 WINTER)
    #    Note: `beijing_assets.traffic` faces local +X, so facing South (-Y) is yaw = -pi * 0.5!
    # =========================================================================
    # Hero foreground-right white Honda CR-V SUV north of ly=7.38 speed bump facing South (ART_03!)
    shared_car(root.child((1.58, 11.55, 0.0), -pi * 0.5 + 0.03), tp, tp["pearl"], tall=True)
    # Mid-alley parked white sedan & distant white gallery SUVs/vans in alley vista (ART_03!)
    shared_car(root.child((2.42, 25.4, 0.0), -pi * 0.5), tp, tp["bone"])
    shared_car(root.child((1.85, 58.0, 0.0), -pi * 0.5), tp, tp["pearl"], tall=True)
    shared_car(root.child((-1.35, 73.5, 0.0), pi * 0.5), tp, tp["bone"], tall=True)
    # E-W 797 Rd vehicles (kept clear of Main/Ref_ART_03 foreground, visible on flanks)
    shared_car(root.child((-24.0, -8.2, 0.0), 0.0), tp, taxi_navy, taxi_gold=taxi_gold)
    shared_car(root.child((24.5, -3.3, 0.0), pi), tp, tp["silver_warm"])

    # Mid-alley winter cyclist & parked bicycles (clear of Portal 2 & Studio shopfront ray probes!)
    shared_cycle(root.child((0.45, 40.5, 0.0), -pi * 0.5), tp, tp["slate"], rider=tp["ink"], summer=False, basket=False)
    shared_cycle(root.child((-3.72, 21.1, 0.15), pi * 0.5 + 0.08), tp, tp["ink"], basket=True)
    shared_cycle(root.child((-26.2, 3.8, PLAZA_Z), 0.40), tp, tp["blue"], basket=True)

    # Grounded winter gallery visitors (strictly on PLAZA_Z = 0.34 on terrace & 0.15 on sidewalks!)
    for idx, (vx, vy, vz, vyaw, coat_k) in enumerate((
        (-18.6, 15.8, PLAZA_Z, -0.45, "sand"),
        (-17.4, 15.2, PLAZA_Z, -0.75, "ink"),
        (-22.0, 11.8, PLAZA_Z, 0.42, "cotton"),
        (-3.62, 31.8, 0.15, -pi * 0.5, "clay"),
        (5.45, 19.6, 0.15, pi * 0.5, "olive"),
        (5.40, 29.5, 0.15, -pi * 0.5, "sand"),
        (15.2, 3.35, 0.15, pi, "slate"),
    )):
        shared_pedestrian(root.child((vx, vy, vz), vyaw), tp, tp[coat_k], tp["denim"], index=idx, winter=True)

    # =========================================================================
    # 2. SECTOR B (`798路` UCCA Pedestrian Street — 2013-07 SUMMER, `uc` scope)
    # =========================================================================
    uc = root.child(SECTOR_B_ORIGIN, SECTOR_B_YAW)
    # Oncoming Beijing two-tone taxi in center of 798 Rd (`yaw = pi` faces -U toward camera, ART_04!)
    shared_car(uc.child((36.5, 0.42, 0.0), pi), tp, taxi_navy, taxi_gold=taxi_gold)
    # Summer gallery visitors along UCCA brick promenade & north stone terrace walk (`Z = 0.15`, `winter=False`)
    for idx, (pu, pv, pyaw, coat_k) in enumerate((
        (4.2, 4.35, 0.25, "cotton"),
        (18.5, 5.10, 0.05, "sky_shirt"),
        (27.0, 4.80, pi, "clay"),
        (16.2, -6.40, 0.10, "sage"),
        (31.0, -5.80, pi, "sand"),
    )):
        shared_pedestrian(uc.child((pu, pv, 0.15), pyaw), tp, tp[coat_k], tp["denim"], index=idx + 1, winter=False)
    shared_cycle(uc.child((54.0, -1.2, 0.0), 0.0), tp, tp["blue"], rider=tp["sky_shirt"], summer=True, basket=False)

    # =========================================================================
    # 3. SECTOR C (`酒仙桥北路` 798 North Outer Street — 2019-02 WINTER, `jx` scope)
    # =========================================================================
    jx = root.child(SECTOR_C_ORIGIN, SECTOR_C_YAW)
    # Foreground-right Beijing two-tone navy-and-gold taxi in right curb lane (ART_01_axis hero right!)
    shared_car(jx.child((9.4, -3.55, 0.0), 0.07), tp, taxi_navy, taxi_gold=taxi_gold)
    # Left 798 North vehicular-gate white SUV/crossover at `车行口` (`u = 22.0, v = 13.5`, ART_01_axis left!)
    shared_car(jx.child((22.0, 13.5, 0.02), -0.24), tp, tp["pearl"], tall=True)
    # Ahead westbound traffic down Jiuxianqiao North Rd (white sedan, maroon sedan, distant taxi)
    shared_car(jx.child((35.5, -1.20, 0.0), 0.0), tp, tp["pearl"])
    shared_car(jx.child((53.0, 2.05, 0.0), 0.0), tp, tp["maroon"])
    shared_car(jx.child((72.0, -1.15, 0.0), 0.0), tp, taxi_navy, taxi_gold=taxi_gold)

    # Parked shared bicycles inside foreground-left U-hoop bike corral (`Z = 0.15`, ART_01_axis bottom-left!)
    for b_i, bu in enumerate((3.4, 5.1, 6.8, 8.6, 10.2, 11.8)):
        shared_cycle(
            jx.child((bu, 14.95, 0.15), pi * 0.5 + 0.10 * (b_i % 3 - 1)),
            tp, (tp["red"], tp["blue"], tp["sun"])[b_i % 3], basket=True,
        )
    # Winter pedestrians by the 798 North bike corral & north outer sidewalk
    shared_pedestrian(jx.child((5.6, 16.6, 0.15), -0.4), tp, tp["ink"], tp["ink"], index=2, winter=True)
    shared_pedestrian(jx.child((6.5, 16.9, 0.15), -0.6), tp, tp["slate"], tp["denim"], index=4, winter=True)
    shared_pedestrian(jx.child((42.0, -12.4, 0.15), 0.0), tp, tp["clay"], tp["ink"], index=1, winter=True)
