"""751 D-Park (C02 art751) — 4 South Flagpoles, Valve Hydrants, Winter Foliage & Shared Traffic.

Separates 2016-01 winter 751 North Road (`751北路`, `Main`/`Offset`/`Ref_ART_01_facade`, `C02-F`/`R`/`D`)
from the 2017-07 summer 751 Middle Street closeup (`751中街`, `Ref_ART_02_closeup`):
  - 751 North Road (`2016-01` winter): 4 tall brushed stainless-steel flagpoles (`lx = 2.75, 4.28, 5.77, 7.34`,
    `ly = -3.95`, so #2–#4 appear on the right of `Main`/`Ref_ART_01_facade` while all 4 appear from west in
    `C02-R`), corner cast-iron handwheel valve hydrant (`lx = 9.30`), `beijing_assets.foliage`
    `winter_street_tree`, `evergreen_cypress`, and `hedge_fringe`, plus `beijing_assets.traffic` parked/moving
    sedans, SUVs, bicycles, and winter pedestrians alongside the signature angled silver microvan (`lx = 19.65`)
    and yellow 3-wheel cargo tricycle (`lx = 30.2`).
  - 751 Middle Street (`2017-07` summer closeup): 3-stake wooden-propped young summer tree (`summer_sophora`
    foliage) and low summer verge hedge (`hedge_fringe`) isolated inside `MIDDLE_ST` (`Ref_ART_02_closeup`).
"""

from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, summer_sophora, winter_street_tree
from beijing_assets.traffic import car as shared_car
from beijing_assets.traffic import cycle as shared_cycle
from beijing_assets.traffic import palette as traffic_palette
from beijing_assets.traffic import pedestrian as shared_pedestrian
from street import MIDDLE_ST_ORIGIN, MIDDLE_ST_YAW


def _flagpoles(root, steel_bright: int, steel_dark: int, rope_mat: int) -> None:
    """Four tall brushed stainless-steel flagpoles along the south curb (`C02-R` & `ART_01_facade`).

    Flagpole #1 at `lx = 2.75` sits naturally just outside the right frustum edge (`lx = 3.63`) of
    `Main`/`Ref_ART_01_facade` (showing 3 poles), while completing the 4-pole row seen in `C02-R`!
    """
    for lx in (2.75, 4.28, 5.77, 7.34):
        p = root.child((lx, -3.95, 0.16))
        p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.045), 0.145, steel_dark, 14)
        p.cylinder((0.0, 0.0, 0.045), (0.0, 0.0, 0.16), 0.105, steel_bright, 14, r2=0.082)
        p.cylinder((0.0, 0.0, 0.16), (0.0, 0.0, 5.20), 0.078, steel_bright, 14, r2=0.060)
        p.cylinder((0.0, 0.0, 5.20), (0.0, 0.0, 11.85), 0.060, steel_bright, 12, r2=0.038)
        p.cylinder((0.0, 0.0, 2.18), (0.0, 0.0, 2.26), 0.074, steel_dark, 12)
        p.box((0.0, 0.078, 1.38), (0.028, 0.045, 0.18), steel_dark)
        p.cylinder((0.018, 0.078, 1.38), (0.012, 0.048, 11.60), 0.0045, rope_mat, 5)


def _valve_hydrant(root, cast_iron: int, rust_iron: int, x: float, y: float, z0: float = 0.16) -> None:
    """Dark cast-iron industrial steam/water gate-valve hydrant with horizontal spoked handwheel."""
    v = root.child((x, y, z0))
    v.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.06), 0.23, cast_iron, 14)
    v.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, 0.38), 0.135, cast_iron, 12, r2=0.115)
    v.cylinder((-0.21, 0.0, 0.24), (0.21, 0.0, 0.24), 0.085, cast_iron, 10)
    for sx in (-0.21, 0.21):
        v.cylinder((sx, 0.0, 0.24), (sx + (0.03 if sx > 0 else -0.03), 0.0, 0.24), 0.125, rust_iron, 10)
    v.cylinder((0.0, 0.0, 0.38), (0.0, 0.0, 0.44), 0.16, rust_iron, 12)
    v.cylinder((0.0, 0.0, 0.44), (0.0, 0.0, 0.64), 0.032, cast_iron, 8)
    r_wheel = 0.19
    for i in range(14):
        a0, a1 = i * tau / 14.0, (i + 1) * tau / 14.0
        v.cylinder((r_wheel * cos(a0), r_wheel * sin(a0), 0.63),
                   (r_wheel * cos(a1), r_wheel * sin(a1), 0.63), 0.018, cast_iron, 6)
    for sp in range(2):
        sa = sp * pi * 0.5
        v.cylinder((-r_wheel * cos(sa), -r_wheel * sin(sa), 0.63),
                   (r_wheel * cos(sa), r_wheel * sin(sa), 0.63), 0.014, cast_iron, 6)


def _floodlight_mast(root, dark_steel: int, lamp_mat: int, x: float, y: float, z0: float = 0.16) -> None:
    m = root.child((x, y, z0))
    m.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 14.6), 0.105, dark_steel, 10, r2=0.058)
    m.beam((0.0, -0.58, 14.55), (0.0, 0.58, 14.55), 0.08, 0.08, dark_steel)
    for sy in (-0.42, 0.42):
        m.box((-0.08, sy, 14.74), (0.24, 0.36, 0.28), dark_steel, local_yaw=0.18)
        m.box((-0.20, sy, 14.72), (0.03, 0.30, 0.22), lamp_mat, local_yaw=0.18)


def _park_lamp(root, dark_steel: int, lamp_mat: int, x: float, y: float, side: float = 1.0, z0: float = 0.15) -> None:
    p = root.child((x, y, z0))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.8), 0.075, dark_steel, 9, r2=0.048)
    p.beam((0.0, 0.0, 5.65), (0.0, side * 0.95, 5.95), 0.05, 0.05, dark_steel)
    p.box((0.0, side * 1.05, 5.94), (0.24, 0.42, 0.08), dark_steel)
    p.box((0.0, side * 1.05, 5.89), (0.18, 0.34, 0.02), lamp_mat)


def build_env(ir, root) -> None:
    """Build 751 D-Park 4 stainless flagpoles, valve hydrants, winter street foliage & Middle St sapling."""
    rng = Random(751201)
    steel_bright = ir.mat("A751_E_Stainless", "#d2d7db", kind="metal", rough=0.19, metal=0.88)
    steel_dark = ir.mat("A751_E_DarkIron", "#2b3035", kind="metal", rough=0.46, metal=0.62)
    cast_iron = ir.mat("A751_E_CastValve", "#26282a", kind="metal", rough=0.54, metal=0.52)
    rust_iron = ir.mat("A751_E_RustIron", "#6d422d", kind="metal", rough=0.66, metal=0.36)
    rope_mat = ir.mat("A751_E_Halyard", "#c8c5bc", rough=0.72)
    lamp_emit = ir.mat("A751_E_Lamp", "#f7eed6", rough=0.25, emit=0.72)
    bark = ir.mat("A751_E_Bark", "#544a3f", rough=0.90)
    twig = ir.mat("A751_E_Twig", "#494037", rough=0.86)
    stake_wood = ir.mat("A751_E_Stake", "#856746", rough=0.80)
    pines = [
        ir.mat("A751_E_Pine0", "#263a28", kind="leaf", rough=0.76),
        ir.mat("A751_E_Pine1", "#324a31", kind="leaf", rough=0.74),
        ir.mat("A751_E_Pine2", "#3e5838", kind="leaf", rough=0.75),
    ]
    winter_hedge = [
        ir.mat("A751_E_Box0", "#263c20", kind="leaf", rough=0.74),
        ir.mat("A751_E_Box1", "#364f2b", kind="leaf", rough=0.72),
        ir.mat("A751_E_Box2", "#466035", kind="leaf", rough=0.73),
    ]
    summer_leaves = [
        ir.mat("A751_E_Sum0", "#2c4c23", kind="leaf", rough=0.70),
        ir.mat("A751_E_Sum1", "#3d6230", kind="leaf", rough=0.69),
        ir.mat("A751_E_Sum2", "#51783d", kind="leaf", rough=0.71),
    ]

    # 1. Four tall brushed stainless-steel flagpoles & corner cast-iron valve hydrant (`C02-R` & `ART_01_facade`)
    _flagpoles(root, steel_bright, steel_dark, rope_mat)
    _valve_hydrant(root, cast_iron, rust_iron, 9.30, -3.88, z0=0.16)
    # Small west-plaza industrial cast-iron wheelset & bracket (`lx = -1.6, ly = -4.2`, `C02-R` right foreground!)
    root.cylinder((-1.95, -4.35, 0.34), (-1.45, -4.35, 0.34), 0.18, cast_iron, 12)
    root.beam((-1.20, -4.20, 0.16), (-0.75, -4.20, 0.56), 0.06, 0.06, rust_iron)
    root.beam((-0.30, -4.20, 0.16), (-0.75, -4.20, 0.56), 0.06, 0.06, rust_iron)

    # 2. Tall yard floodlight mast above 2F glass atrium & park streetlamps
    _floodlight_mast(root, steel_dark, lamp_emit, 36.8, -11.4, z0=0.16)
    for lx_l in (-22.0, 52.0, 82.0, 112.0):
        _park_lamp(root, steel_dark, lamp_emit, lx_l, -4.15, side=1.0, z0=0.16)

    # 3. 751 North Rd (`2016-01` winter): dark `evergreen_cypress` behind north annex & `winter_street_tree`s!
    for cx, cy, ch in ((28.2, 7.8, 8.2), (42.2, 8.0, 7.8), (61.5, 8.0, 8.4), (96.0, 7.8, 8.0)):
        evergreen_cypress(root.child((cx, cy, 0.15), rng.random() * pi), rng, bark, pines, height=ch, radius=1.55)

    for wx, wy, sc, fine in (
        (98.0, -5.8, 1.15, False),
        (115.5, 5.2, 1.24, False),
        (119.5, -6.5, 1.16, False),
        (-11.5, -14.8, 1.25, True),
        (-24.0, -14.5, 1.22, True),
        (-36.0, 5.0, 1.14, False),
    ):
        winter_street_tree(
            root.child((wx, wy, 0.15), rng.random() * tau), rng, bark, twig,
            scale=sc, fine_branches=fine, trunk_sides=14 if fine else 9,
        )

    # Trimmed winter boxwood hedge along far-west south arcade (`lx in [-22.0, -6.5], ly = -6.8`, `C02-R` right!)
    root.box((-14.25, -6.80, 0.44), (15.0, 0.55, 0.52), winter_hedge[0])
    hedge_fringe(root.child((-21.8, -6.80, 0.16), 0.0), rng, twig, winter_hedge, 15.1, 0.85, 0.72)

    # 4. Isolated 751 Middle Street (`751中街`, `Ref_ART_02_closeup` — `2017-07` SUMMER):
    #    3-stake wooden-propped young summer tree (`u = 9.8, v = +1.48`) & low hedge behind bottom pipe!
    zj = root.child(MIDDLE_ST_ORIGIN, MIDDLE_ST_YAW)
    sap = zj.child((9.85, 1.48, 0.15), 0.4)
    summer_sophora(sap, rng, bark, twig, summer_leaves, scale=0.66)
    for k in range(3):
        ang = k * tau / 3.0 + 0.32
        sap.cylinder((0.68 * cos(ang), 0.68 * sin(ang), 0.0),
                     (0.06 * cos(ang), 0.06 * sin(ang), 1.28), 0.026, stake_wood, 6)
    sap.cylinder((0.0, 0.0, 1.24), (0.0, 0.0, 1.32), 0.09, stake_wood, 8)
    hedge_fringe(zj.child((16.2, -6.0, 0.15), pi * 0.5), rng, twig, summer_leaves, 12.0, 0.90, 0.62)


# ---------------------------------------------------------------------------
# Park Service Vehicles (`_microvan` & `_cargo_tricycle`) + Shared `beijing_assets.traffic`
# ---------------------------------------------------------------------------

def _shell(scope, mat, rows, corners=4):
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, w, front, rear, r) in enumerate(rows):
        for j, (x, y) in enumerate(((w - r, rear - r), (r - w, rear - r), (r - w, front + r), (w - r, front + r))):
            for k in range(corners + 1):
                phi = (j + k / corners) * pi * 0.5
                points.append((x + r * cos(phi), y + r * sin(phi), z))
        if i:
            for j in range(n):
                a = (i - 1) * n + j
                c = (i - 1) * n + (j + 1) % n
                faces.append((a, c, c + n, a + n))
                smooth.append(True)
    faces += [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    scope.mesh(points, faces, mat, smooth=smooth + [False, False])


def _wheel_simple(scope, tp, x_out: float, y_axle: float, radius: float, width: float = 0.18, side: int = 1) -> None:
    x0 = side * (x_out - width)
    x1 = side * x_out
    scope.cylinder((x0, y_axle, radius), (x1, y_axle, radius), radius, tp["rubber"], 20)
    scope.cylinder((side * (x_out - 0.03), y_axle, radius), (side * (x_out + 0.004), y_axle, radius), radius * 0.58, tp["alloy"], 14)


def _microvan(scope, tp, paint: int) -> None:
    """Grounded silver Wuling-style microvan (`ART_01_facade`, `C02-D`, `C02-F` signature north-apron van!)."""
    w, half, r_w, z_sill, z_belt, z_top = 0.81, 2.02, 0.30, 0.20, 1.02, 1.88
    for side in (-1, 1):
        for ya in (-1.22, 1.18):
            _wheel_simple(scope, tp, w - 0.02, ya, r_w, side=side)
    _shell(scope, paint, (
        (z_sill, w - 0.05, -half + 0.06, half - 0.04, 0.20),
        (0.66, w - 0.01, -half, half, 0.20),
        (z_belt + 0.02, w - 0.03, -1.52, half - 0.02, 0.18),
    ))
    scope.box((0.0, 0.10, z_belt + 0.18), (2.0 * (w - 0.20), 2.30, 0.42), tp["cabin"])
    _shell(scope, tp["windshield"], (
        (z_belt + 0.02, w - 0.05, -1.50, half - 0.05, 0.16),
        (z_top - 0.06, w - 0.13, -1.04, half - 0.14, 0.14),
    ))
    _shell(scope, paint, (
        (z_top - 0.07, w - 0.12, -1.07, half - 0.12, 0.14),
        (z_top, w - 0.20, -0.94, half - 0.22, 0.11),
    ))
    for side in (-1, 1):
        for yp, yt in ((-1.46, -1.04), (-0.45, -0.44), (0.46, 0.46), (half - 0.08, half - 0.15)):
            scope.beam((side * (w - 0.03), yp, z_belt + 0.02), (side * (w - 0.12), yt, z_top - 0.05), 0.065, 0.11, paint)
        scope.box((side * (w - 0.10), half - 0.02, z_belt + 0.22), (0.12, 0.06, 0.48), tp["tail"])
        scope.box((side * (w - 0.20), -half + 0.06, 0.62), (0.24, 0.10, 0.14), tp["lamp"])
    for end_s in (-1, 1):
        scope.box((0.0, end_s * (half + 0.01), 0.40), (0.40, 0.025, 0.13), tp["plate"])


def _cargo_tricycle(scope, tp) -> None:
    """Grounded yellow 3-wheel electric cargo tricycle (`ART_01_facade`, `C02-F`, `C02-R` north curb!)."""
    _wheel_simple(scope, tp, 0.06, -1.14, 0.24, width=0.12, side=1)
    for side in (-1, 1):
        _wheel_simple(scope, tp, 0.56, 0.72, 0.25, width=0.13, side=side)
    scope.beam((0.0, -1.14, 0.24), (0.0, -0.84, 0.96), 0.06, 0.06, tp["honey"])
    scope.box((0.0, -0.76, 0.62), (0.76, 0.14, 0.60), tp["sun"])
    scope.box((0.0, -0.75, 1.22), (0.74, 0.04, 0.60), tp["glass"])
    scope.box((0.0, -0.75, 1.56), (0.80, 0.54, 0.05), tp["sun"])
    scope.box((0.0, -0.38, 0.54), (0.66, 0.40, 0.18), tp["cabin"])
    scope.box((0.0, 0.60, 1.06), (1.16, 1.66, 1.32), tp["sun"])
    for rib in range(5):
        scope.box((0.0, -0.05 + rib * 0.33, 1.06), (1.18, 0.035, 1.26), tp["honey"])
    for side in (-1, 1):
        scope.box((side * 0.44, 1.44, 0.48), (0.14, 0.04, 0.08), tp["tail"])


def build_traffic(ir, root) -> None:
    """Place 751 North Rd microvan, cargo tricycle, and shared `beijing_assets.traffic` cars/bikes/walkers."""
    tp = traffic_palette(ir, "A751_T_")

    # 1. Signature angled silver microvan in north clear apron (`lx = 19.65, ly = 5.45`, red taillights ESE!)
    _microvan(root.child((19.65, 5.45, 0.15), -pi * 0.5 - 0.28), tp, tp["silver_warm"])
    # 2. Signature yellow 3-wheel electric cargo tricycle along north road edge (`lx = 30.2, ly = 2.35`)
    _cargo_tricycle(root.child((30.2, 2.35, 0.0), pi * 0.5), tp)

    # 3. Shared `beijing_assets.traffic` cars (Note: `shared_car` faces local +X!):
    #    - Parked black sedan in the `ly in [6.02, 8.80]` rear forecourt lane behind the grey-brick platform (`C02-D`!)
    shared_car(root.child((12.8, 7.25, 0.15), 0.0), tp, tp["charcoal_car"])
    #    - Parked cars under the west elevated steel catwalk (`C02-R` left foreground!)
    shared_car(root.child((-3.2, 6.10, 0.15), 0.12), tp, tp["slate"])
    shared_car(root.child((-8.2, 5.85, 0.15), 0.18), tp, tp["pearl"], tall=True)
    #    - Westbound approaching dark blue sedan (`lx = 46.5`, `yaw = pi` facing West `-X`, `ART_01_facade`!)
    shared_car(root.child((46.5, 1.68, 0.0), pi), tp, tp["navy_bus"])
    #    - Distant eastbound white SUV (`lx = 92.0`, `yaw = 0.0` facing East `+X`)
    shared_car(root.child((92.0, -1.62, 0.0), 0.0), tp, tp["pearl"], tall=True)

    # 4. Shared bicycles by south rack & grounded winter park visitors (`Z = 0.16` on south promenade!)
    shared_cycle(root.child((18.2, -4.15, 0.16), pi * 0.5), tp, tp["blue"], basket=True)
    shared_cycle(root.child((19.1, -4.15, 0.16), pi * 0.5 + 0.08), tp, tp["ink"], basket=True)
    shared_pedestrian(root.child((23.5, -5.85, 0.16), 0.0), tp, tp["ink"], tp["denim"], index=1, winter=True)
    shared_pedestrian(root.child((54.0, -5.25, 0.16), pi), tp, tp["slate"], tp["ink"], index=3, winter=True)
