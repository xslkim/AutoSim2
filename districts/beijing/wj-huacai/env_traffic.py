"""Multi-tier greenbelts (`beijing_assets.foliage`), bus shelters & grounded traffic (`beijing_assets.traffic`) for BJ04 C08 `wj-huacai`.

Local frame (`origin = (399.2, 10947.9, 0.0)`, `rotation_deg = -90.0`):
  wx = 399.2 + ly, wy = 10947.9 - lx
  +X = South (right in `WJ_03_facade`), -X = North (left, `lx >= -49.5` keeps `wy <= 10997.4 < 11000`!)
  +Y = East (forward toward Wangjing Huacai Center / Holiday Inn Express).

Key R1 Upgrades (`WJ_03_facade`, `C08-F`, `C08-R`, `C08-D`):
  1. Multi-layer greenbelts reusing `beijing_assets.foliage` (`hedge_fringe` over clipped boxwood hedge cores
     in both the foreground median `ly = 6.18` and outer roadside greenbelt `ly = 22.9`, `evergreen_cypress`
     dark-green winter conifer grove framing Huacai's left forecourt, and `winter_street_tree` with
     `fine_branches=True, trunk_sides=14` near cameras).
  2. Complete Bus Stop Zone (`公交停靠区`: northbound recessed bay & platform `lx in [19.8, 48.5], ly in [22.35, 25.4]`
     with route totem pole `站牌` and twin Beijing transit bus shelters `C08-R` right foreground, plus opposing
     southbound bus stop shelters `C08-R` left!).
  3. Grounded vehicles, e-bikes & winter pedestrians via `beijing_assets.traffic` (`palette`, `car`, `cycle`,
     `pedestrian(..., winter=True)`), including the elevated `Z = 1.05 m` forecourt parking fleet (`C08-D`),
     service-lane e-bike rider & sedans (`C08-D` foreground), and the iconic blue-and-white Beijing double-decker
     bus + white-and-lime-green electric buses along the dedicated bus lane (`WJ_03_facade`).
"""

from __future__ import annotations

from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import TERRACE_Z


def _curved_avenue_lamp(root, white_pole, dark_trim, lamp_emit, x, y, z0=0.15, yaw=0.0):
    """Curved twin-arm white avenue lamppost along Guangshun North Street (`WJ_03_facade` & `C08-R`)."""
    p = root.child((x, y, z0), yaw)
    p.box((0.0, 0.0, 0.03), (0.34, 0.34, 0.06), dark_trim)
    p.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, 10.4), 0.13, white_pole, 12, r2=0.070)
    for side, reach, dz in ((-1.0, 2.25, 1.12), (1.0, 1.75, 0.88)):
        p0 = (0.0, 0.0, 9.75)
        p1 = (0.0, side * reach * 0.36, 9.75 + dz * 0.48)
        p2 = (0.0, side * reach * 0.72, 9.75 + dz * 0.84)
        p3 = (0.0, side * reach, 9.75 + dz)
        p.cylinder(p0, p1, 0.042, white_pole, 8, r2=0.036)
        p.cylinder(p1, p2, 0.036, white_pole, 8, r2=0.031)
        p.cylinder(p2, p3, 0.031, white_pole, 8, r2=0.026)
        p.cylinder((0.0, side * (reach - 0.02), 9.75 + dz), (0.0, side * (reach + 0.46), 9.85 + dz), 0.09, dark_trim, 10, r2=0.052)
        p.box((0.0, side * (reach + 0.22), 9.76 + dz), (0.16, 0.40, 0.024), lamp_emit)


def _road_guide_sign_back(root, galv, sign_back, sign_blue, sign_white, x, y):
    """Twin-post directional traffic signboard seen from rear-oblique on right side of `WJ_03_facade` & `C08-F`."""
    s = root.child((x, y, 0.15))
    for dy in (-1.35, 1.35):
        s.cylinder((0.0, dy, 0.0), (0.0, dy, 5.65), 0.085, galv, 10)
    # Faces +X (South, for northbound -X drivers); grey aluminum back with horizontal ribs faces -X/-Y!
    s.box((-0.04, 0.0, 4.55), (0.05, 3.45, 2.05), sign_back)
    s.box((0.02, 0.0, 4.55), (0.03, 3.38, 1.98), sign_blue)
    for z_rail in (3.95, 4.55, 5.15):
        s.box((-0.08, 0.0, z_rail), (0.07, 3.40, 0.07), galv)
    s.text_3d("望京北路 / 京承高速", (0.05, 0.0, 4.95), 0.26, sign_white, local_yaw=pi * 0.5, max_width=2.9, depth=0.02)


def _bus_stop_shelter_and_totem(root, dark_steel, roof_glass, ad_crimson, ad_map, bench_metal, sign_white, x_center, y_pos, face_west=True):
    """Beijing transit bus shelter + illuminated ad lightbox + waiting bench (`C08-R` right foreground & left!).

    In `wj-huacai` local frame: `yaw = 0.0` has `-Y` facing West (toward road for east-side northbound stop);
    `yaw = pi` has `-Y` facing East (toward road for west-side southbound stop).
    """
    yaw = 0.0 if face_west else pi
    b = root.child((x_center, y_pos, 0.15), yaw)
    # 1. Main glass-roofed transit shelter (`5.4 m` span) with map lightbox & stainless passenger bench
    span = 5.4
    b.box((0.0, 0.10, 2.84), (span, 1.62, 0.10), dark_steel)
    b.box((0.0, 0.04, 2.91), (span - 0.16, 1.52, 0.04), roof_glass)
    for sx in (-2.42, -0.78, 0.82, 2.42):
        b.cylinder((sx, 0.52, 0.0), (sx, 0.52, 2.82), 0.060, dark_steel, 10)
    for bx, col in ((-1.60, ad_map), (0.80, ad_crimson)):
        b.box((bx, 0.52, 1.44), (1.46, 0.14, 1.90), dark_steel)
        b.box((bx, 0.43, 1.44), (1.32, 0.03, 1.72), col)
    b.box((-0.40, 0.18, 0.46), (2.80, 0.36, 0.06), bench_metal)
    for lx_leg in (-1.50, -0.40, 0.70):
        b.box((lx_leg, 0.18, 0.23), (0.08, 0.28, 0.46), dark_steel)

    # 2. Standalone crimson advertising kiosk panel (`4.6 m` north of main shelter, prominent in `C08-R` right!)
    k = b.child((-4.8, 0.42, 0.0))
    k.box((0.0, 0.0, 1.38), (2.30, 0.16, 1.96), dark_steel)
    k.box((0.0, -0.09, 1.38), (2.10, 0.03, 1.76), ad_crimson)
    k.box((0.0, 0.0, 2.42), (2.52, 0.54, 0.08), dark_steel)
    for kx in (-1.02, 1.02):
        k.cylinder((kx, 0.0, 0.0), (kx, 0.0, 0.42), 0.055, dark_steel, 8)

    # 3. Vertical Beijing Bus Stop Route Totem Flag (`公交站牌` at arrival head of bay!)
    t = b.child((-6.9, -0.35, 0.0))
    t.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.78), 0.045, bench_metal, 8)
    t.box((0.0, 0.0, 1.88), (0.58, 0.08, 1.48), sign_white)
    t.box((0.0, 0.0, 2.48), (0.60, 0.10, 0.32), ad_crimson)


def _hedge_belt(root, rng, twig, hedge_mats, x0: float, x1: float, y_mid: float, depth: float, z_base: float, height: float, fine_fringe: bool = True):
    """Clipped dark-green winter boxwood hedge core + shared `beijing_assets.foliage.hedge_fringe` organic shoots."""
    length = x1 - x0
    if length < 0.6:
        return
    cx = 0.5 * (x0 + x1)
    root.box((cx, y_mid, z_base + 0.46 * height), (length, depth * 0.90, height * 0.92), hedge_mats[0])
    root.box((cx, y_mid, z_base + 0.88 * height), (length - 0.08, depth * 0.74, height * 0.20), hedge_mats[1])
    if fine_fringe:
        # `hedge_fringe` walks +X from 0..length with front face on -Y (West toward camera when yaw=0.0!)
        hedge_fringe(root.child((x0, y_mid, z_base), 0.0), rng, twig, hedge_mats, length, depth, height)


def _tree_pit(scope, soil, kerb):
    scope.box((0.0, 0.0, 0.012), (1.16, 1.16, 0.024), soil)
    for s in (-1.0, 1.0):
        scope.box((s * 0.60, 0.0, 0.03), (0.08, 1.24, 0.06), kerb)
        scope.box((0.0, s * 0.60, 0.03), (1.10, 0.08, 0.06), kerb)


def build_env(ir, root):
    """Build multi-layer greenbelts (`beijing_assets.foliage`), bus shelters, avenue lamps & signs."""
    white_pole = ir.mat("WH_E_WhitePole", "#eaede8", kind="paint", rough=0.30, metal=0.20)
    galv = ir.mat("WH_E_Galv", "#adb4bc", kind="metal", rough=0.36, metal=0.68)
    sign_back = ir.mat("WH_E_SignBack", "#8d959e", kind="metal", rough=0.44, metal=0.52)
    sign_blue = ir.mat("WH_E_SignBlue", "#1b56a4", kind="paint", rough=0.32)
    sign_white = ir.mat("WH_E_SignWhite", "#f2f2ee", kind="paint", rough=0.34)
    dark_trim = ir.mat("WH_E_DarkTrim", "#292e34", kind="metal", rough=0.44, metal=0.48)
    roof_glass = ir.mat("WH_E_BusGlass", "#597782", kind="glass", rough=0.14)
    ad_crimson = ir.mat("WH_E_AdCrimson", "#982626", kind="paint", rough=0.38, emit=0.24)
    ad_map = ir.mat("WH_E_AdMap", "#e5dec9", rough=0.40, emit=0.28)
    lamp_emit = ir.mat("WH_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)

    hedge_mats = (
        ir.mat("WH_E_HedgeDark", "#25341f", kind="leaf", rough=0.84),
        ir.mat("WH_E_HedgeMid", "#324428", kind="leaf", rough=0.80),
        ir.mat("WH_E_HedgeTop", "#3f5532", kind="leaf", rough=0.78),
    )
    pine_mats = (
        ir.mat("WH_E_Pine0", "#1f3023", kind="leaf", rough=0.82),
        ir.mat("WH_E_Pine1", "#2a3f2d", kind="leaf", rough=0.79),
        ir.mat("WH_E_Pine2", "#364f36", kind="leaf", rough=0.76),
    )
    bark = ir.mat("WH_E_Bark", "#5a5146", rough=0.88)
    twig = ir.mat("WH_E_Twig", "#6f6456", rough=0.84)
    soil = ir.mat("WH_E_Soil", "#433b31", rough=0.94)
    kerb = ir.mat("WH_E_Kerb", "#8e8c85", rough=0.78)

    # 1. Layer 1 — Foreground Median Trimmed Hedge Belt (`ly = 6.14`, `Z_base = 0.19 m`, `height = 0.84 m`)
    _hedge_belt(root, Random(93001), twig, hedge_mats, -48.5, -24.0, 6.14, 1.95, 0.19, 0.84, fine_fringe=False)
    _hedge_belt(root, Random(93002), twig, hedge_mats, -24.0, 32.0, 6.14, 1.95, 0.19, 0.84, fine_fringe=True)
    _hedge_belt(root, Random(93003), twig, hedge_mats, 32.0, 196.0, 6.14, 1.95, 0.19, 0.84, fine_fringe=False)
    # Keep near-lens zone lx in [-15, +18] free of close ly=6.14 trunks so Main & Offset have clean tower views
    for idx, tx in enumerate((-42.0, -31.0, -19.5, 20.5, 31.5, 43.5, 58.0, 74.0, 92.0, 114.0, 138.0, 164.0)):
        winter_street_tree(root.child((tx, 6.14, 0.19)), Random(93010 + idx), bark, twig, scale=0.66)

    # 2. Layer 2 — Outer Roadside Multi-Tier Greenbelt Hedge (`ly = 22.92`, pausing for recessed bus bay [19.8, 48.5]!)
    _hedge_belt(root, Random(93004), twig, hedge_mats, -48.5, -39.8, 22.92, 1.52, 0.18, 0.94, fine_fringe=False)
    _hedge_belt(root, Random(93005), twig, hedge_mats, -32.7, 9.2, 22.92, 1.52, 0.18, 0.94, fine_fringe=True)
    # Behind the recessed bus stop platform (`ly = 25.75, lx in [22.0, 48.5]`) & continuing south (`ly = 22.92, lx > 48.8`)
    _hedge_belt(root, Random(93006), twig, hedge_mats, 22.0, 48.5, 25.75, 0.68, 0.18, 0.88, fine_fringe=True)
    _hedge_belt(root, Random(93007), twig, hedge_mats, 48.8, 196.0, 22.92, 1.52, 0.18, 0.94, fine_fringe=False)

    # Young winter saplings along outer greenbelt (`WJ_03_facade` & `C08-D` foreground trees!)
    for idx, tx in enumerate((-21.5, -13.2, -4.8, 3.4)):
        winter_street_tree(
            root.child((tx, 22.9, 0.18)),
            Random(93060 + idx),
            bark,
            twig,
            scale=0.84,
            fine_branches=True,
            trunk_sides=14,
        )

    # Layer 3 — Dense Evergreen Cypress/Pine Grove screening left end of Huacai forecourt (`WJ_03_facade` & `C08-R` left!)
    # Kept strictly `lx >= -42.0` so crown radius stays > 8 m inside `Y = 11000` (`lx = -52.1`)!
    for idx, (px, py, pz, ht, rad) in enumerate((
        (-28.6, 24.8, 0.15, 7.8, 1.65),
        (-24.4, 24.4, 0.15, 8.6, 1.75),
        (-20.2, 24.8, 0.15, 7.4, 1.55),
        (-33.4, 30.8, 0.15, 7.5, 1.60),
        (-38.6, 31.2, 0.15, 7.2, 1.50),
        (-27.2, 35.8, TERRACE_Z, 7.6, 1.60),
    )):
        evergreen_cypress(root.child((px, py, pz)), Random(93100 + idx), bark, pine_mats, height=ht, radius=rad)

    # Tall lacy winter deciduous trees at E-W cross-street mouth, bus stop platform & Donghuwan frontage (`WJ_03_facade` & `C08-R`!)
    for idx, (tx, ty, sc, fine) in enumerate((
        (7.8, 23.4, 1.12, True),
        (7.2, 31.2, 1.08, True),
        (22.6, 24.6, 1.06, True),
        (30.8, 24.6, 1.05, True),
        (40.5, 24.6, 1.04, True),
        (22.4, 42.0, 1.02, False),
        (22.4, 60.0, 1.00, False),
    )):
        t_sc = root.child((tx, ty, 0.15))
        _tree_pit(t_sc, soil, kerb)
        winter_street_tree(t_sc, Random(93200 + idx), bark, twig, scale=sc, fine_branches=fine, trunk_sides=14 if fine else 9)

    for idx, tx in enumerate(range(52, 184, 13)):
        winter_street_tree(root.child((float(tx), 22.9, 0.18)), Random(93300 + idx), bark, twig, scale=0.96)
        winter_street_tree(root.child((float(tx) - 18.0, -13.6, 0.15)), Random(93400 + idx), bark, twig, scale=0.94)

    # 3. Recessed Bus Stop Shelters & Route Totem Poles (`公交停靠区候车亭`: Northbound east side & Southbound west side, `C08-R`!)
    _bus_stop_shelter_and_totem(root, dark_trim, roof_glass, ad_crimson, ad_map, galv, sign_white, x_center=35.8, y_pos=23.75, face_west=True)
    _bus_stop_shelter_and_totem(root, dark_trim, roof_glass, ad_crimson, ad_map, galv, sign_white, x_center=22.0, y_pos=-14.25, face_west=False)

    # 4. Curved White Twin-Arm Avenue Lampposts & Right-Side Directional Signboard (`WJ_03_facade` & `C08-F`!)
    for lx_l in (-37.5, -13.5, 17.2, 47.2, 78.0, 112.0, 148.0):
        _curved_avenue_lamp(root, white_pole, dark_trim, lamp_emit, lx_l, 21.8, z0=0.15)
    for lx_w in (-28.0, 10.0, 48.0, 88.0, 128.0):
        _curved_avenue_lamp(root, white_pole, dark_trim, lamp_emit, lx_w, -12.8, z0=0.15)
    _road_guide_sign_back(root, galv, sign_back, sign_blue, sign_white, 25.4, 22.9)


# ---------------------------------------------------------------------------
# Vehicles: Beijing Double-Decker Bus, White-Green Electric Bus & `beijing_assets.traffic`
# ---------------------------------------------------------------------------

def _bus_wheel(scope, m, x_out, y_axle, radius, width=0.26, side=1):
    n = 22
    angles = sorted([tau * i / n for i in range(n)] + [1.5 * pi - 0.13, 1.5 * pi + 0.13])
    n = len(angles)

    def pt(a, rho, recess):
        return side * (x_out - recess), y_axle + rho * cos(a), max(0.0, radius - 0.004 + rho * sin(a))

    profile = ((0.60, 1.0), (0.90, 1.02), (1.0, 0.80), (1.0, 0.18), (0.90, 0.02), (0.60, 0.03))
    pts = [pt(a, radius * rr, gap * width) for rr, gap in profile for a in angles]
    faces = []
    for j in range(len(profile) - 1):
        for k in range(n):
            a = j * n + k
            c = j * n + (k + 1) % n
            f = (a, c, c + n, a + n)
            faces.append(f if side > 0 else f[::-1])
    scope.mesh(pts, faces, m["rubber"], smooth=True)
    scope.cylinder(pt(0.0, 0.0, width * 0.85), pt(0.0, 0.0, 0.018), radius * 0.58, m["alloy"], 14)
    scope.cylinder(pt(0.0, 0.0, 0.02), pt(0.0, 0.0, 0.004), radius * 0.22, m["bright"], 10)


def _shell(scope, mat, rows, corners=4):
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, w, front, rear, r) in enumerate(rows):
        for j, (x, y) in enumerate(((w - r, rear - r), (r - w, rear - r), (r - w, front + r), (w - r, front + r))):
            for k in range(corners + 1):
                phi = (j + k / corners) * pi / 2.0
                points.append((x + r * cos(phi), y + r * sin(phi), z))
        if i:
            for j in range(n):
                a = (i - 1) * n + j
                c = (i - 1) * n + (j + 1) % n
                faces.append((a, c, c + n, a + n))
                smooth.append(True)
    faces += [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    scope.mesh(points, faces, mat, smooth=smooth + [False, False])


def _double_decker_bus(scope, m, bus_blue, bus_white):
    """Iconic Beijing blue-and-white double-decker city bus (nose at -Y, 12.2 m long x 4.14 m tall, `WJ_03_facade` center-right!)."""
    w, half, r_w = 1.26, 6.10, 0.51
    for side in (-1, 1):
        for ya in (-3.65, 2.55, 3.85):
            _bus_wheel(scope, m, w - 0.03, ya, r_w, width=0.28, side=side)
            scope.box((side * (w - 0.12), ya, 0.68), (0.24, 1.16, 0.64), m["liner"])
    scope.box((0.0, 0.0, 0.36), (2.34, 11.8, 0.08), m["cabin"])
    scope.box((0.0, 0.0, 2.10), (2.22, 11.50, 3.45), m["cabin"])
    scope.box((0.0, 0.0, 2.32), (2.34, 11.75, 0.18), m["liner"])
    _shell(scope, bus_blue, ((0.30, w, -half, half, 0.22), (1.08, w, -half, half, 0.22)))
    _shell(scope, m["windshield"], ((1.08, w - 0.025, -half + 0.04, half - 0.04, 0.18), (2.18, w - 0.025, -half + 0.04, half - 0.04, 0.18)))
    _shell(scope, bus_white, ((2.18, w, -half, half, 0.20), (2.84, w, -half, half, 0.20)))
    _shell(scope, m["windshield"], ((2.84, w - 0.025, -half + 0.06, half - 0.06, 0.18), (3.82, w - 0.025, -half + 0.06, half - 0.06, 0.18)))
    _shell(scope, bus_blue, ((3.82, w, -half + 0.04, half - 0.04, 0.20), (4.06, w - 0.08, -half + 0.18, half - 0.18, 0.18)))
    scope.box((0.0, 0.4, 4.12), (1.72, 6.4, 0.12), bus_white)
    for y_p in (-5.85, -4.3, -2.7, -1.1, 0.5, 2.1, 3.7, 5.3, 5.88):
        for s in (-1, 1):
            scope.box((s * (w - 0.012), y_p, 1.63), (0.03, 0.11, 1.10), m["liner"])
            scope.box((s * (w - 0.012), y_p, 3.33), (0.03, 0.10, 0.98), m["liner"])
    for s in (-1, 1):
        scope.box((s * 0.88, -half - 0.01, 0.72), (0.34, 0.05, 0.18), m["lamp"])
        scope.box((s * 0.92, half + 0.01, 0.92), (0.28, 0.05, 0.36), m["tail"])


def _electric_city_bus(scope, m, bus_green, bus_white):
    """Beijing white-and-lime-green single-deck electric city bus pulling into bus bay (`WJ_03_facade` right-center!)."""
    w, half, r_w = 1.24, 5.70, 0.49
    for side in (-1, 1):
        for ya in (-3.35, 3.15):
            _bus_wheel(scope, m, w - 0.03, ya, r_w, width=0.27, side=side)
            scope.box((side * (w - 0.12), ya, 0.66), (0.24, 1.12, 0.62), m["liner"])
    scope.box((0.0, 0.0, 0.35), (2.30, 11.1, 0.08), m["cabin"])
    scope.box((0.0, 0.0, 1.65), (2.18, 10.70, 2.35), m["cabin"])
    _shell(scope, bus_green, ((0.28, w, -half, half, 0.22), (0.78, w, -half, half, 0.22)))
    _shell(scope, bus_white, ((0.78, w, -half, half, 0.22), (1.16, w, -half, half, 0.22)))
    _shell(scope, m["windshield"], ((1.16, w - 0.025, -half + 0.04, half - 0.04, 0.18), (2.54, w - 0.025, -half + 0.04, half - 0.04, 0.18)))
    _shell(scope, bus_white, ((2.54, w, -half, half, 0.20), (2.94, w - 0.05, -half + 0.10, half - 0.10, 0.18)))
    for y_end in (-half + 0.75, half - 0.75):
        scope.box((0.0, y_end, 2.75), (2.49, 1.45, 0.36), bus_green)
    scope.box((0.0, -0.3, 3.08), (1.76, 6.8, 0.28), bus_white)
    for y_p in (-5.4, -3.8, -2.2, -0.6, 1.0, 2.6, 4.2, 5.42):
        for s in (-1, 1):
            scope.box((s * (w - 0.012), y_p, 1.85), (0.03, 0.11, 1.38), m["liner"])


def build_traffic(ir, root):
    """Place buses, `beijing_assets.traffic` avenue & service-lane cars/e-bikes, elevated terrace parking fleet, and pedestrians."""
    m = traffic_palette(ir, prefix="WH_T_")
    bus_blue = ir.mat("WH_T_bus_blue", "#174b8e", kind="paint", rough=0.26, metal=0.20)
    bus_green = ir.mat("WH_T_bus_green", "#5cb338", kind="paint", rough=0.26, metal=0.16)
    bus_white = ir.mat("WH_T_bus_white", "#efeee8", kind="paint", rough=0.24, metal=0.12)

    # Note: `traffic.car`, `cycle`, `pedestrian` face local +X!
    #   - Driving North (-X along Guangshun N St): yaw = pi
    #   - Driving South (+X along Guangshun N St): yaw = 0.0
    #   - Facing West (-Y toward Guangshun N St / camera): yaw = -pi / 2
    #   - Facing East (+Y toward Huacai Mall): yaw = +pi / 2
    north_yaw = pi
    south_yaw = 0.0
    west_yaw = -pi * 0.5
    east_yaw = pi * 0.5

    # 1. Guangshun North St Dedicated Bus Lane & Recessed Bus Stop Bay (`WJ_03_facade` & `C08-R`):
    #    - Blue-and-white double-decker bus departing northbound at (10.2, 19.6) in front of curved right podium wing
    #      (leaves white rabbit sculpture, 7-step staircase, and commercial ad band 100% unobstructed!)
    #    - White-and-green electric bus pulled into the recessed bus stop bay at (26.5, 20.85)!
    _double_decker_bus(root.child((10.2, 19.6, 0.0), -pi * 0.5), m, bus_blue, bus_white)
    _electric_city_bus(root.child((26.2, 20.75, 0.0), -pi * 0.5 + 0.04), m, bus_green, bus_white)
    _electric_city_bus(root.child((42.5, 20.85, 0.0), -pi * 0.5), m, bus_green, bus_white)

    # 2. Northbound & Southbound Main-Carriageway Cars (`WJ_03_facade`, `C08-F`, `C08-R`)
    car(root.child((-16.5, 15.2, 0.0), north_yaw), m, m["pearl"], tall=True)
    car(root.child((-8.2, 14.6, 0.0), north_yaw), m, m["bone"], tall=False)
    car(root.child((-1.4, 15.8, 0.0), north_yaw), m, m["blue"], tall=False)
    car(root.child((7.2, 14.8, 0.0), north_yaw), m, m["pearl"], tall=False)
    car(root.child((23.6, 14.8, 0.0), north_yaw), m, m["silver_warm"], tall=False)
    car(root.child((44.0, 14.4, 0.0), north_yaw), m, m["charcoal_car"], tall=True)
    # Southbound white SUV on west carriageway (`C08-R` left-center!)
    car(root.child((12.0, -2.6, 0.0), south_yaw), m, m["pearl"], tall=True)
    car(root.child((38.0, -6.2, 0.0), south_yaw), m, m["charcoal_car"], tall=False)

    # 3. East Service Lane (`辅路`, `Z = 0.0 m`) Sedans & E-Bike Riders (`C08-D` immediate foreground!)
    car(root.child((-22.8, 28.1, 0.0), north_yaw), m, m["pearl"], tall=True)
    car(root.child((-16.2, 27.6, 0.0), north_yaw), m, m["pearl"], tall=False)
    car(root.child((-8.6, 28.0, 0.0), north_yaw), m, m["charcoal_car"], tall=True)
    cycle(root.child((-10.2, 25.4, 0.0), north_yaw), m, m["pearl"], electric=True, rider=m["cotton"], summer=False)
    # Parked delivery e-bikes on lower sidewalk before the 7 granite steps (`C08-D`!)
    cycle(root.child((-19.2, 31.6, 0.15), -0.4), m, m["pearl"], electric=True, rider=None)
    cycle(root.child((-13.4, 31.7, 0.15), 0.3), m, m["sun"], electric=True, rider=None)

    # 4. Elevated Forecourt Terrace (`Z = 1.05 m`) Parked Cars (`C08-D` top of 7 granite steps!)
    terrace_fleet = (
        (-24.2, 37.3, west_yaw, "pearl", True),
        (-20.8, 37.3, west_yaw, "charcoal_car", False),
        (-16.5, 37.3, west_yaw, "charcoal_car", True),
        (-13.2, 37.3, west_yaw, "pearl", False),
        (-10.1, 37.3, west_yaw, "silver_warm", False),
        (-2.2, 37.3, west_yaw, "pearl", True),
        (-28.2, 47.6, east_yaw, "bone", True),
        (-21.6, 47.6, east_yaw, "slate", False),
        (-15.0, 47.6, east_yaw, "pearl", False),
    )
    for px, py, pyaw, col_key, is_tall in terrace_fleet:
        car(root.child((px, py, TERRACE_Z), pyaw), m, m[col_key], tall=is_tall)

    # 5. Winter Pedestrians waiting at the Bus Stop Platform (`Z = 0.15 m`) & walking on Huacai Terrace (`Z = 1.05 m`)
    pedestrian(root.child((25.5, 23.1, 0.15), west_yaw), m, m["ink"], m["denim"], index=0, winter=True)
    pedestrian(root.child((33.4, 23.2, 0.15), west_yaw), m, m["clay"], m["ink"], index=1, winter=True)
    pedestrian(root.child((36.8, 23.3, 0.15), north_yaw), m, m["sage"], m["denim"], index=2, winter=True)
    pedestrian(root.child((-10.8, 32.0, 0.15), north_yaw), m, m["ink"], m["ink"], index=3, winter=True)
    pedestrian(root.child((-14.5, 53.2, TERRACE_Z), south_yaw), m, m["sand"], m["denim"], index=4, winter=True)
    pedestrian(root.child((-8.4, 45.6, TERRACE_Z), east_yaw), m, m["clay"], m["ink"], index=5, winter=True)
