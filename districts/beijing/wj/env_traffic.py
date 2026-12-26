"""Cantilever signboard rear truss, bus shelters, trees, and parked cars for BJ03 C05 wj.

Local frame:
  origin = (908.5, 9661.8, 0.0), rotation_deg = 50.57
  +Y = 309.43 deg NW along Wangjing St (WJ_04_axis)
  -X = 219.43 deg SW toward Koreatown 2F retail podium & Wangjing Xiyuan Zone 4 towers
  Safe local bounds: lx in [-140.0, +65.0], ly in [-45.0, +210.0].
"""

from math import cos, pi, sin, tau
from random import Random


def _rear_truss_cantilever_sign(root, galv_mat, alum_back, dark_clamp, sign_blue, sign_white):
    """Signature SW-curb cantilever directional signboard showing 3D rear steel truss & ribs (WJ_detail_03)."""
    # Mast stands on SW sidewalk edge at lx = -14.65, ly = 24.8, cantilevering right (+X) over SW lanes!
    g = root.child((-14.65, 24.8, 0.15))
    g.box((0.0, 0.0, 0.04), (0.58, 0.58, 0.08), galv_mat)
    g.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 7.35), 0.185, galv_mat, 14, r2=0.15)
    # Twin horizontal tubular chords reaching +X to +6.15 m (lx = -8.50)
    z_lo, z_hi = 5.38, 6.72
    for za in (z_lo, z_hi):
        g.cylinder((0.0, 0.0, za), (6.18, 0.0, za), 0.092, galv_mat, 12)
        g.box((0.20, 0.0, za), (0.28, 0.34, 0.28), dark_clamp)
    # Diagonal & vertical tubular truss web bracing between chords
    for k in range(4):
        xa = 0.55 + k * 1.35
        xb = xa + 1.35
        g.beam((xa, 0.0, z_lo), (xb, 0.0, z_hi), 0.048, 0.048, galv_mat)
        g.beam((xb, 0.0, z_lo), (xb, 0.0, z_hi), 0.052, 0.052, galv_mat)

    # Signboard centered at x = +4.15 (lx = -10.50), Z = 6.05:
    # BACK SIDE faces -Y (toward Main & Offset cameras!) with exposed vertical channel ribs & clamps!
    bw, bh, zc = 4.10, 2.28, 6.05
    # Aluminum back skin (at y = +0.13) + blue front face (at y = +0.17 facing +Y inbound traffic)
    g.box((4.15, 0.135, zc), (bw, 0.026, bh), alum_back)
    g.box((4.15, 0.156, zc), (bw - 0.08, 0.018, bh - 0.08), sign_blue)
    # Horizontal panel lap seams on back of aluminum signboard
    for zs in (zc - 0.56, zc, zc + 0.56):
        g.box((4.15, 0.118, zs), (bw + 0.02, 0.016, 0.032), dark_clamp)
    # 5 vertical galvanized C-channel stiffening ribs bolted across the back face & chord clamps!
    for xr in (2.35, 3.25, 4.15, 5.05, 5.95):
        g.box((xr, 0.082, zc), (0.075, 0.088, bh + 0.06), galv_mat)
        for za in (z_lo, z_hi):
            g.box((xr, 0.045, za), (0.14, 0.15, 0.16), dark_clamp)
    # Front non-mirrored white traffic legend (facing +Y, local_yaw=pi for completeness)
    g.text_3d("阜通西大街", (4.15, 0.175, zc + 0.58), 0.34, sign_white, local_yaw=pi, max_width=2.8, depth=0.02)
    g.text_3d("北四环 / 望京桥", (4.15, 0.175, zc - 0.36), 0.28, sign_white, local_yaw=pi, max_width=3.2, depth=0.02)


def _ne_hongchang_signal_sign(root, galv_mat, sign_blue, sign_white, dark_mat, amber_emit, red_emit):
    """NE-curb overhead traffic signal & blue '宏昌路 HONGCHANG Rd' signboard (WJ_04_axis right side)."""
    s = root.child((12.25, 17.5, 0.15))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.25), 0.18, galv_mat, 12, r2=0.145)
    for za in (5.35, 6.65):
        s.cylinder((0.0, 0.0, za), (-6.4, 0.0, za), 0.085, galv_mat, 10)
    # Blue signboard facing -Y (oncoming outbound NW traffic, local_yaw=0!)
    bw, bh, zc = 3.65, 2.20, 5.95
    s.box((-3.15, -0.11, zc), (bw + 0.08, 0.05, bh + 0.08), dark_mat)
    s.box((-3.15, -0.145, zc), (bw, 0.03, bh), sign_white)
    s.box((-3.15, -0.168, zc), (bw - 0.10, 0.02, bh - 0.10), sign_blue)
    s.text_3d("宏昌路", (-4.05, -0.185, zc + 0.65), 0.34, sign_white, local_yaw=0.0, max_width=1.45, depth=0.024)
    s.text_3d("HONGCHANG Rd", (-4.05, -0.185, zc + 0.32), 0.14, sign_white, local_yaw=0.0, max_width=1.55, depth=0.018)
    s.text_3d("宏昌路", (-2.25, -0.185, zc + 0.65), 0.34, sign_white, local_yaw=0.0, max_width=1.45, depth=0.024)
    s.text_3d("宏昌路口", (-3.15, -0.185, zc - 0.72), 0.25, sign_white, local_yaw=0.0, max_width=1.65, depth=0.022)
    # T-junction schematic graphic bar in center
    s.box((-3.15, -0.185, zc - 0.14), (1.35, 0.018, 0.10), sign_white)
    s.box((-3.15, -0.185, zc - 0.32), (0.11, 0.018, 0.32), sign_white)
    # Traffic signal heads on upper chord
    for xs in (-5.2, -1.2):
        s.box((xs, -0.16, 6.72), (0.34, 0.26, 0.88), dark_mat)
        s.cylinder((xs, -0.29, 6.96), (xs, -0.32, 6.96), 0.095, red_emit, 12)
        s.cylinder((xs, -0.29, 6.72), (xs, -0.32, 6.72), 0.095, amber_emit, 12)


def _bus_shelter(root, dark_steel, roof_glass, ad_cream, ad_red, bench_metal, y_center):
    """SW sidewalk Beijing transit bus stop shelter with lightbox panels (WJ_04_facade bottom-left & WJ_04_axis)."""
    b = root.child((-15.35, y_center, 0.15), pi * 0.5)  # Front faces +X toward street!
    span = 7.4
    b.box((0.0, 0.15, 2.86), (span, 1.65, 0.10), dark_steel)
    b.box((0.0, 0.10, 2.93), (span - 0.16, 1.55, 0.04), roof_glass)
    for sx in (-3.35, -1.10, 1.15, 3.35):
        b.cylinder((sx, 0.55, 0.0), (sx, 0.55, 2.84), 0.062, dark_steel, 10)
    # Illuminated ad lightboxes & waiting bench
    for bx, col in ((-2.22, ad_cream), (0.02, ad_red), (2.25, ad_cream)):
        b.box((bx, 0.55, 1.42), (1.82, 0.14, 1.96), dark_steel)
        b.box((bx, 0.46, 1.42), (1.66, 0.03, 1.78), col)
    b.box((0.0, 0.22, 0.46), (3.6, 0.38, 0.06), bench_metal)
    for lx_leg in (-1.4, 0.0, 1.4):
        b.box((lx_leg, 0.22, 0.23), (0.08, 0.30, 0.46), dark_steel)


def _cctv_streetlamp(root, pole_mat, lamp_mat, dark_mat, x, y, arm_dir=1.0):
    """Tall silver streetlamp with mid-height security CCTV dome camera arm (WJ_04_facade & WJ_detail_03)."""
    p = root.child((x, y, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.6), 0.13, pole_mat, 10, r2=0.072)
    p.beam((0.0, 0.0, 10.2), (arm_dir * 2.15, 0.0, 11.25), 0.065, 0.065, pole_mat)
    p.box((arm_dir * 2.32, 0.0, 11.26), (0.56, 0.24, 0.10), pole_mat)
    p.box((arm_dir * 2.32, 0.0, 11.20), (0.46, 0.18, 0.024), lamp_mat)
    # Mid-pole utility control box & CCTV dome bracket (prominent in WJ_detail_03!)
    p.box((0.0, -0.14, 2.45), (0.32, 0.22, 0.54), pole_mat)
    p.beam((0.0, 0.0, 4.45), (arm_dir * 0.72, 0.0, 4.45), 0.04, 0.04, pole_mat)
    p.cylinder((arm_dir * 0.70, 0.0, 4.45), (arm_dir * 0.70, 0.0, 4.26), 0.075, pole_mat, 10)
    p.cylinder((arm_dir * 0.70, 0.0, 4.26), (arm_dir * 0.70, 0.0, 4.18), 0.065, dark_mat, 10, r2=0.02)


def _distant_lane_arrow_sign(root, galv_mat, sign_blue, sign_white, dark_mat):
    """Distant overhead blue 3-arrow lane-direction sign gantry around ly=122 (WJ_04_axis depth cue)."""
    s = root.child((12.25, 122.0, 0.15))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.15), 0.16, galv_mat, 10, r2=0.13)
    for za in (5.45, 6.65):
        s.cylinder((0.0, 0.0, za), (-8.8, 0.0, za), 0.08, galv_mat, 8)
    s.box((-5.8, -0.09, 6.05), (3.4, 0.05, 1.65), dark_mat)
    s.box((-5.8, -0.13, 6.05), (3.3, 0.025, 1.55), sign_white)
    s.box((-5.8, -0.15, 6.05), (3.18, 0.02, 1.43), sign_blue)
    for dx, turn in ((-0.95, -0.32), (0.0, 0.0), (0.95, 0.32)):
        ax = -5.8 + dx
        s.box((ax, -0.17, 5.92), (0.11, 0.015, 0.78), sign_white)
        if abs(turn) > 0.01:
            s.beam((ax, -0.17, 6.26), (ax + turn, -0.17, 6.46), 0.10, 0.018, sign_white)
        else:
            s.box((ax, -0.17, 6.38), (0.24, 0.015, 0.18), sign_white)


def _sophora_winter(scope, rng, bark, twig, soil, kerb, scale=1.0, with_pit=True):
    """Multi-order lacy winter Sophora street tree with 3rd/4th-order fine bare twigs (WJ_04_facade)."""
    if with_pit:
        scope.box((0.0, 0.0, 0.012), (1.16, 1.16, 0.024), soil)
        for s in (-1.0, 1.0):
            scope.box((s * 0.61, 0.0, 0.03), (0.08, 1.24, 0.06), kerb)
            scope.box((0.0, s * 0.61, 0.03), (1.10, 0.08, 0.06), kerb)
    sc = scale * rng.uniform(0.92, 1.12)
    az = rng.random() * tau
    p1 = (0.06 * cos(az), 0.06 * sin(az), 1.32 * sc)
    p2 = (0.13 * cos(az), 0.13 * sin(az), 2.72 * sc)
    scope.cylinder((0.0, 0.0, 0.02), p1, 0.185 * sc, bark, 9, r2=0.145 * sc)
    scope.cylinder(p1, p2, 0.145 * sc, bark, 8, r2=0.11 * sc)
    for i in range(8):
        a = az + i * tau / 8.0 + rng.uniform(-0.24, 0.24)
        el = rng.uniform(0.58, 0.96)
        l1 = rng.uniform(1.85, 2.85) * sc
        j1 = (p2[0] + l1 * cos(a) * cos(el), p2[1] + l1 * sin(a) * cos(el), p2[2] + l1 * sin(el))
        scope.cylinder(p2, j1, 0.075 * sc, bark, 7, r2=0.040 * sc)
        for s in (-1, 1):
            a2 = a + s * rng.uniform(0.32, 0.68)
            e2 = rng.uniform(0.36, 0.85)
            l2 = rng.uniform(1.45, 2.25) * sc
            j2 = (j1[0] + l2 * cos(a2) * cos(e2), j1[1] + l2 * sin(a2) * cos(e2), j1[2] + l2 * sin(e2))
            scope.cylinder(j1, j2, 0.038 * sc, twig, 5, r2=0.015 * sc)
            for f in (-1, 0, 1):
                a3 = a2 + f * 0.38 + rng.uniform(-0.14, 0.14)
                l3 = rng.uniform(0.95, 1.65) * sc
                j3 = (j2[0] + l3 * cos(a3) * 0.72, j2[1] + l3 * sin(a3) * 0.72, j2[2] + l3 * rng.uniform(0.45, 0.85))
                scope.cylinder(j2, j3, 0.014 * sc, twig, 4, r2=0.005 * sc)
                if f != 0:
                    a4 = a3 + f * 0.34
                    l4 = rng.uniform(0.55, 0.98) * sc
                    tip = (j3[0] + l4 * cos(a4) * 0.68, j3[1] + l4 * sin(a4) * 0.68, j3[2] + l4 * rng.uniform(0.42, 0.78))
                    scope.cylinder(j3, tip, 0.005 * sc, twig, 4, r2=0.0025 * sc)


def build_env(ir, root):
    """Build rear-truss cantilever signboard, bus shelters, CCTV lamps, NE signal gantry, and winter trees."""
    galv = ir.mat("WJ_E_Galv", "#b7bdc2", kind="metal", rough=0.33, metal=0.70)
    alum_back = ir.mat("WJ_E_SignAlumBack", "#8d9399", kind="metal", rough=0.40, metal=0.58)
    dark_clamp = ir.mat("WJ_E_DarkSteel", "#2b3036", kind="metal", rough=0.46, metal=0.52)
    sign_blue = ir.mat("WJ_E_SignBlue", "#1b54a2", kind="paint", rough=0.32)
    sign_white = ir.mat("WJ_E_SignWhite", "#f2f3ef", kind="paint", rough=0.34)
    roof_glass = ir.mat("WJ_E_BusGlass", "#5d7c86", kind="glass", rough=0.14)
    ad_cream = ir.mat("WJ_E_AdCream", "#eae3cf", rough=0.38, emit=0.35)
    ad_red = ir.mat("WJ_E_AdRed", "#9e2b2b", kind="paint", rough=0.36, emit=0.22)
    lamp_emit = ir.mat("WJ_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    amber_emit = ir.mat("WJ_E_Amber", "#f5a623", rough=0.24, emit=1.10)
    red_emit = ir.mat("WJ_E_RedSig", "#d62828", rough=0.24, emit=0.85)
    bark = ir.mat("WJ_E_Bark", "#584f45", rough=0.89)
    twig = ir.mat("WJ_E_Twig", "#4a433a", rough=0.85)
    soil = ir.mat("WJ_E_Soil", "#443c32", rough=0.94)
    kerb = ir.mat("WJ_E_Kerb", "#8e8c86", rough=0.78)

    # 1. Signature #2: Rear-truss cantilever signboard at (-14.65, 24.8)
    _rear_truss_cantilever_sign(root, galv, alum_back, dark_clamp, sign_blue, sign_white)

    # 2. NE-curb '宏昌路 HONGCHANG Rd' directional signboard & signal mast + distant lane-arrow sign (WJ_04_axis)
    _ne_hongchang_signal_sign(root, galv, sign_blue, sign_white, dark_clamp, amber_emit, red_emit)
    _distant_lane_arrow_sign(root, galv, sign_blue, sign_white, dark_clamp)

    # 3. SW bus stop shelters (bottom-left of WJ_04_facade & left of WJ_04_axis)
    _bus_shelter(root, dark_clamp, roof_glass, ad_cream, ad_red, galv, 2.5)
    _bus_shelter(root, dark_clamp, roof_glass, ad_cream, ad_red, galv, -9.5)

    # 4. Tall CCTV streetlamp at (-14.55, 18.2) right beside the signboard (WJ_detail_03!) + avenue lamps
    _cctv_streetlamp(root, galv, lamp_emit, dark_clamp, -14.55, 18.2, arm_dir=1.0)
    for yl in (-22.0, 58.0, 98.0, 138.0, 178.0):
        _cctv_streetlamp(root, galv, lamp_emit, dark_clamp, -14.55, yl, arm_dir=1.0)
    for yr in (-12.0, 34.0, 76.0, 118.0, 160.0):
        _cctv_streetlamp(root, galv, lamp_emit, dark_clamp, 12.35, yr, arm_dir=-1.0)

    # 5. SW & NE winter deciduous Sophora street tree rows + courtyard tree grove beyond ly=66
    sw_trees = (-26.0, -16.5, 8.8, 14.8, 21.2, 28.0, 35.2, 42.5, 50.0, 57.5, 65.5, 74.0, 83.0, 93.0, 104.0, 116.0, 130.0, 146.0)
    for idx, ty in enumerate(sw_trees):
        _sophora_winter(root.child((-15.45, ty, 0.15)), Random(90410 + idx), bark, twig, soil, kerb, scale=1.02)
    # Courtyard tree grove behind the low community wall at ly=68..154 (matching right third of WJ_04_facade!)
    for idx, ty in enumerate(range(68, 156, 9)):
        tx = -23.5 - (idx % 2) * 3.2
        _sophora_winter(root.child((tx, float(ty), 0.15)), Random(90520 + idx), bark, twig, soil, kerb, scale=1.12, with_pit=False)
    ne_trees = (-18.0, -4.0, 9.5, 25.0, 40.0, 56.0, 72.0, 88.0, 106.0, 126.0, 148.0)
    for idx, ty in enumerate(ne_trees):
        _sophora_winter(root.child((12.85, ty, 0.15)), Random(90460 + idx), bark, twig, soil, kerb, scale=1.02)


# ---------------------------------------------------------------------------
# Curbside Parallel-Parked Fleet + Green City Bus + Pedestrians
# ---------------------------------------------------------------------------

def _veh_mats(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("white", "#efeee9", 0.22, 0.14, "paint"),
        ("espresso", "#342722", 0.22, 0.34, "paint"),
        ("gunmetal", "#4c535c", 0.21, 0.52, "paint"),
        ("black", "#1c2026", 0.20, 0.38, "paint"),
        ("silver", "#c3c7cb", 0.25, 0.48, "paint"),
        ("bus_green", "#63a92c", 0.26, 0.18, "paint"),
        ("bus_white", "#ecece6", 0.28, 0.12, "paint"),
        ("rubber", "#1e2022", 0.78, 0.02, "plain"),
        ("liner", "#15181c", 0.46, 0.08, "plain"),
        ("alloy", "#9ca2a8", 0.28, 0.70, "metal"),
        ("chrome", "#d6dce0", 0.18, 0.80, "metal"),
        ("headlamp", "#ecf2f6", 0.10, 0.35, "plain"),
        ("taillamp", "#c4221e", 0.16, 0.12, "paint"),
        ("plate", "#214b8a", 0.34, 0.12, "paint"),
        ("plate_ev", "#38a852", 0.32, 0.12, "paint"),
        ("seat", "#282e35", 0.68, 0.03, "plain"),
        ("skin", "#c28c6c", 0.64, 0.0, "plain"),
        ("coat_dark", "#252b34", 0.78, 0.0, "plain"),
        ("coat_teal", "#386b72", 0.75, 0.0, "plain"),
        ("denim", "#364456", 0.80, 0.0, "plain"),
    ):
        p[name] = ir.mat("WJ_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WJ_T_glass", "#1e303a", kind="glass", rough=0.08, metal=0.08)
    return p


def _shell(scope, mat, rows, corners=5):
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


def _wheel(scope, m, x_out, y_axle, radius, width=0.21, side=1):
    n = 24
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
    scope.cylinder(pt(0.0, 0.0, width * 0.85), pt(0.0, 0.0, 0.018), radius * 0.58, m["alloy"], 16)
    scope.cylinder(pt(0.0, 0.0, 0.02), pt(0.0, 0.0, 0.004), radius * 0.22, m["chrome"], 12)


def _car(scope, m, paint, *, kind="suv", ev=False):
    """Grounded SUV, crossover hatchback, MPV, or sedan with tapered fenders & separate glass."""
    if kind == "mpv":
        w, half, r_w, z_sill, z_belt, z_top = 0.91, 2.44, 0.34, 0.19, 0.98, 1.78
        axles, hood_y, rear_c, roof_r = (-1.45, 1.44), -1.48, 2.24, 2.06
    elif kind == "suv":
        w, half, r_w, z_sill, z_belt, z_top = 0.93, 2.34, 0.36, 0.21, 0.97, 1.68
        axles, hood_y, rear_c, roof_r = (-1.38, 1.35), -1.20, 1.98, 1.74
    elif kind == "hatch":
        w, half, r_w, z_sill, z_belt, z_top = 0.89, 2.16, 0.33, 0.17, 0.90, 1.50
        axles, hood_y, rear_c, roof_r = (-1.30, 1.28), -1.10, 1.84, 1.54
    else:
        w, half, r_w, z_sill, z_belt, z_top = 0.90, 2.32, 0.325, 0.16, 0.88, 1.45
        axles, hood_y, rear_c, roof_r = (-1.36, 1.33), -1.18, 1.56, 1.02

    cut = r_w + 0.06
    scope.box((0.0, 0.0, 0.5 * (z_sill + z_belt)), (2.0 * (w - 0.22), 2.0 * half - 0.24, z_belt - z_sill), m["liner"])
    for side in (-1, 1):
        for ya in axles:
            _wheel(scope, m, w - 0.026, ya, r_w, side=side)
        knots = sorted(
            [-half + 0.14, axles[0] - cut - 0.03, axles[0] + cut + 0.03, axles[1] - cut - 0.03, axles[1] + cut + 0.03, half - 0.12]
            + [ya + cut * cos(pi * j / 14.0) for ya in axles for j in range(15)]
        )
        verts, faces = [], []
        for idx, yy in enumerate(knots):
            d_ax = min(abs(yy - ya) for ya in axles)
            z_arch = (r_w + 0.005 + (max(0.0, cut * cut - d_ax * d_ax) ** 0.5)) if d_ax <= cut + 1e-4 else z_sill
            f_taper = max(0.0, (hood_y - yy) / max(0.25, hood_y - (-half + 0.14))) if yy < hood_y else 0.0
            r_taper = max(0.0, (yy - rear_c) / max(0.25, (half - 0.12) - rear_c)) if yy > rear_c else 0.0
            z_sk = max(z_arch + 0.03, z_belt - 0.04 - 0.22 * f_taper - 0.14 * r_taper)
            w_tp = w - 0.05 * (f_taper ** 1.5 + r_taper ** 1.5)
            verts.extend(((side * (w - 0.21), yy, z_arch), (side * (w_tp - 0.015), yy, z_arch + 0.01), (side * w_tp, yy, z_sk)))
            if idx:
                k = (idx - 1) * 3
                f1, f2 = (k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)
                faces.extend((f1, f2) if side > 0 else (f1[::-1], f2[::-1]))
        scope.mesh(verts, faces, paint, smooth=True)

    _shell(
        scope,
        paint,
        (
            (z_sill + 0.03, w - 0.08, -half + 0.18, half - 0.12, 0.28),
            (z_belt - 0.24, w - 0.02, -half + 0.03, half - 0.03, 0.30),
            (z_belt - 0.06, w - 0.03, -half + 0.22, half - 0.05, 0.28),
            (z_belt + 0.05, w - 0.065, hood_y, half - 0.08, 0.22),
        ),
        corners=6,
    )
    scope.box((0.0, 0.22, z_belt + 0.16), (2.0 * (w - 0.22), 1.55, 0.34), m["seat"])
    _shell(
        scope,
        m["glass"],
        (
            (z_belt + 0.04, w - 0.08, hood_y, rear_c, 0.17),
            (z_top - 0.055, w - 0.18, -0.42 if kind != "mpv" else -0.88, roof_r, 0.16),
        ),
    )
    _shell(
        scope,
        paint,
        (
            (z_top - 0.065, w - 0.17, -0.45 if kind != "mpv" else -0.92, roof_r + 0.03, 0.16),
            (z_top, w - 0.26, -0.32 if kind != "mpv" else -0.78, roof_r - 0.10, 0.12),
        ),
    )
    for side in (-1, 1):
        scope.beam((side * (w - 0.08), hood_y + 0.04, z_belt + 0.05), (side * (w - 0.175), -0.42 if kind != "mpv" else -0.88, z_top - 0.05), 0.08, 0.08, paint)
        scope.beam((side * (w - 0.08), 0.30, z_belt + 0.05), (side * (w - 0.175), 0.28, z_top - 0.05), 0.09, 0.07, m["liner"])
        scope.beam((side * (w - 0.08), rear_c - 0.06, z_belt + 0.05), (side * (w - 0.175), roof_r - 0.04, z_top - 0.05), 0.11, 0.10, paint)
        # Sleek swept wraparound headlamps following rounded nose
        scope.beam((side * 0.42, -half + 0.06, z_belt - 0.22), (side * (w - 0.08), -half + 0.24, z_belt - 0.14), 0.09, 0.11, m["headlamp"])
        scope.box((side * (w - 0.24), half - 0.04, z_belt - 0.08), (0.34, 0.08, 0.14 if kind == "sedan" else 0.24), m["taillamp"])
    scope.box((0.0, -half + 0.04, z_belt - 0.25), (0.80, 0.06, 0.17), m["liner"])
    pl = m["plate_ev" if ev else "plate"]
    for end_s, yo in ((-1, -half + 0.014), (1, half + 0.005)):
        scope.box((0.0, yo, z_sill + 0.20), (0.42, 0.03, 0.13), pl)


def _city_bus(scope, m):
    """Grounded green-white-black modern Beijing electric city bus with open wheel arches, diagonal white flash & rear louvers (WJ_04_axis)."""
    w, half, r_w = 1.24, 5.75, 0.49
    axles = (-3.15, 2.85)
    cut = r_w + 0.07
    scope.box((0.0, 0.0, 0.68), (1.96, 11.1, 0.88), m["liner"])
    for side in (-1, 1):
        for ya in axles:
            _wheel(scope, m, w - 0.03, ya, r_w, width=0.25, side=side)
        # Sculpted side skirt curving cleanly OVER open wheel wells so tyres are exposed!
        knots = sorted(
            [-half + 0.16, axles[0] - cut - 0.04, axles[0] + cut + 0.04, axles[1] - cut - 0.04, axles[1] + cut + 0.04, half - 0.16]
            + [ya + cut * cos(pi * j / 14.0) for ya in axles for j in range(15)]
        )
        verts, faces = [], []
        for idx, yy in enumerate(knots):
            d_ax = min(abs(yy - ya) for ya in axles)
            z_arch = (r_w + 0.01 + (max(0.0, cut * cut - d_ax * d_ax) ** 0.5)) if d_ax <= cut + 1e-4 else 0.27
            verts.extend(((side * (w - 0.24), yy, z_arch), (side * (w - 0.01), yy, z_arch + 0.01), (side * w, yy, 1.18)))
            if idx:
                k = (idx - 1) * 3
                f1, f2 = (k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)
                faces.extend((f1, f2) if side > 0 else (f1[::-1], f2[::-1]))
        scope.mesh(verts, faces, m["bus_green"], smooth=True)
        # Diagonal white side livery polygon + black rear-quarter cooling louvers (WJ_04_axis!)
        scope.quad(
            (side * (w + 0.006), -2.45, 0.30),
            (side * (w + 0.006), 0.85, 0.30),
            (side * (w + 0.006), 1.95, 1.16),
            (side * (w + 0.006), -1.45, 1.16),
            m["bus_white"],
        )
        for lv in range(7):
            zl = 1.26 + lv * 0.065
            scope.box((side * (w + 0.008), half - 1.35, zl), (0.016, 1.85, 0.035), m["liner"])
            scope.box((side * (w + 0.008), half - 0.85, 0.45 + lv * 0.095), (0.016, 0.92, 0.045), m["liner"])

    # Front & rear end caps, dark rear upper glass & rear engine louvers
    for end_s in (-1, 1):
        scope.box((0.0, end_s * (half - 0.06), 0.72), (2.36, 0.12, 0.90), m["bus_green"])
    scope.box((0.0, half - 0.02, 1.48), (2.32, 0.08, 0.62), m["bus_green"])
    for lv in range(8):
        scope.box((0.0, half + 0.025, 0.46 + lv * 0.085), (1.72, 0.03, 0.042), m["liner"])
    scope.box((0.0, 0.2, 1.55), (2.05, 9.6, 0.48), m["seat"])
    _shell(scope, m["glass"], ((1.18, w - 0.01, -half + 0.02, half - 0.02, 0.18), (2.82, w - 0.04, -half + 0.10, half - 0.04, 0.20)))
    _shell(scope, m["bus_green"], ((2.82, w - 0.03, -half + 0.08, half - 0.05, 0.19), (3.12, w - 0.12, -half + 0.22, half - 0.18, 0.22)))
    scope.box((0.0, 0.4, 3.22), (1.58, 4.6, 0.22), m["bus_white"])
    for side in (-1, 1):
        for i in range(8):
            yp = -half + 0.35 + i * 1.52
            scope.beam((side * (w - 0.02), yp, 1.18), (side * (w - 0.05), yp, 2.84), 0.07, 0.09, m["liner"])
        scope.box((side * 0.98, half + 0.01, 0.88), (0.16, 0.06, 0.62), m["taillamp"])
        scope.box((side * 0.92, -half + 0.03, 0.74), (0.28, 0.08, 0.22), m["headlamp"])
    scope.box((0.0, half + 0.025, 0.38), (0.44, 0.03, 0.14), m["plate_ev"])


def _ped(scope, m, coat_key):
    coat = m[coat_key]
    for s in (-1, 1):
        scope.box((s * 0.10, s * 0.04, 0.042), (0.10, 0.24, 0.084), m["rubber"])
        scope.cylinder((s * 0.10, s * 0.05, 0.084), (s * 0.09, 0.0, 0.86), 0.062, m["denim"], 7, r2=0.084)
        scope.cylinder((s * 0.18, 0.0, 1.34), (s * 0.21, -0.04 * s, 0.88), 0.060, coat, 7, r2=0.038)
    _shell(scope, coat, ((0.78, 0.19, -0.12, 0.12, 0.08), (1.34, 0.21, -0.14, 0.11, 0.08)), 3)
    _shell(scope, m["skin"], ((1.46, 0.065, -0.10, 0.04, 0.045), (1.62, 0.075, -0.11, 0.04, 0.055)), 3)


def build_traffic(ir, root):
    """Place continuous curbside parallel-parked cars/SUVs (WJ_04_facade) + NE lanes traffic (WJ_04_axis)."""
    m = _veh_mats(ir)
    # 1. Signature #2: Bumper-to-bumper curbside parallel-parked fleet along SW retail frontage (yaw = 0.0 facing -Y SE!)
    # Matches exact foreground-to-background sequence in WJ_04_facade & WJ_detail_03:
    _car(root.child((-8.45, 7.2, 0.0), 0.05), m, m["espresso"], kind="hatch")
    _car(root.child((-12.45, 9.8, 0.0), 0.02), m, m["white"], kind="sedan")
    _car(root.child((-11.35, 13.6, 0.0), 0.0), m, m["white"], kind="suv")
    _car(root.child((-8.95, 16.4, 0.0), -0.04), m, m["gunmetal"], kind="hatch", ev=True)
    _car(root.child((-10.25, 22.4, 0.0), 0.0), m, m["white"], kind="suv")
    _car(root.child((-10.35, 28.8, 0.0), 0.0), m, m["white"], kind="sedan", ev=True)
    _car(root.child((-10.40, 35.6, 0.0), 0.0), m, m["white"], kind="mpv")
    _car(root.child((-10.40, 42.4, 0.0), 0.0), m, m["white"], kind="sedan")
    _car(root.child((-10.45, 49.4, 0.0), 0.0), m, m["black"], kind="suv")
    _car(root.child((-10.45, 56.6, 0.0), 0.0), m, m["silver"], kind="sedan")
    _car(root.child((-10.45, 64.0, 0.0), 0.0), m, m["white"], kind="suv")

    # 2. NE-side outbound traffic (WJ_04_axis: green-white electric bus in right lane + white hatchback in middle lane)
    _city_bus(root.child((6.45, 10.5, 0.0), pi), m)
    _car(root.child((2.15, 25.5, 0.0), pi), m, m["white"], kind="hatch")
    _car(root.child((-0.15, 68.0, 0.0), pi), m, m["black"], kind="sedan")

    # 3. Grounded sidewalk & bus-stop pedestrians (Z = 0.15)
    _ped(root.child((-15.0, -2.2, 0.15), 1.45), m, "coat_teal")
    _ped(root.child((-17.6, 21.5, 0.15), 0.15), m, "coat_dark")
    _ped(root.child((-17.8, 33.0, 0.15), 3.05), m, "coat_dark")
