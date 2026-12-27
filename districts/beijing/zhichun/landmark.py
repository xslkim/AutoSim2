"""Zhichun Road Line 13 subway viaduct station, 7 arched vaults, rear railway bridge & piers.

Local ENU coordinate contract (`origin = (-10519.5, 7159.9, 0.0)`, `rotation_deg = 0.0`):
  +X = East (along Zhichun Rd view axis), +Y = North (left of Main), -Y = South (right of Main).
  All geometry in this module stays strictly inside x in [+22.0, +64.0], y in [-30.0, +48.0].
"""

from math import asin, cos, pi, sin, sqrt
from shapely.geometry import Polygon, box as sbox
import shapely

from ir_model import triangulate_shapely_polygon


def _emit_yz_band(root, x_plane, normal_sign, poly_2d, mat):
    """Triangulate a 2D (y, z) Shapely polygon onto plane x = x_plane facing normal_sign * (+X)."""
    if poly_2d is None or poly_2d.is_empty:
        return
    for part in shapely.get_parts(poly_2d):
        if not isinstance(part, Polygon) or part.area < 1e-4:
            continue
        coords, tris, _ = triangulate_shapely_polygon(part)
        if len(tris) == 0:
            continue
        verts = [(x_plane, y, z) for y, z in coords]
        if normal_sign > 0:
            # In YZ plane, CCW (y, z) has normal (+1, 0, 0) = +X
            faces = [tuple(t) for t in tris.tolist()]
        else:
            # Reverse winding so normal points (-1, 0, 0) = -X (facing Main camera)
            faces = [tuple(reversed(t)) for t in tris.tolist()]
        root.mesh(verts, faces, mat, smooth=False)


def _emit_xz_band(root, y_plane, normal_sign, poly_2d, mat):
    """Triangulate a 2D (x, z) Shapely polygon onto plane y = y_plane facing normal_sign * (+Y)."""
    if poly_2d is None or poly_2d.is_empty:
        return
    for part in shapely.get_parts(poly_2d):
        if not isinstance(part, Polygon) or part.area < 1e-4:
            continue
        coords, tris, _ = triangulate_shapely_polygon(part)
        if len(tris) == 0:
            continue
        verts = [(x, y_plane, z) for x, z in coords]
        # In XZ plane: (dx1, 0, dz1) x (dx2, 0, dz2) = (0, -(dx1*dz2 - dz1*dx2), 0) = -Y for CCW!
        if normal_sign < 0:
            faces = [tuple(t) for t in tris.tolist()]
        else:
            faces = [tuple(reversed(t)) for t in tris.tolist()]
        root.mesh(verts, faces, mat, smooth=False)


def _chevron_pier(root, cx, cy, dx, dy, z_bot, z_top_shaft, z_girder, mats, has_downpipe=True):
    """Grounded rectangular concrete pier with diagonal black/yellow chevron hazard jacket."""
    z_haz_top = 1.60
    z_haz_bot = max(z_bot, -0.56)
    # Main concrete shaft above hazard sleeve (and recessed core below so zero Z-fighting)
    root.box((cx, cy, 0.5 * (z_bot + z_haz_top)), (dx - 0.016, dy - 0.016, z_haz_top - z_bot), mats["pier_dark"])
    upper_h = z_top_shaft - z_haz_top
    if upper_h > 0.05:
        root.box((cx, cy, z_haz_top + 0.5 * upper_h), (dx, dy, upper_h), mats["pier"])
        # Chamfered corner vertical reveal strips on upper concrete shaft
        for sx in (-1, 1):
            for sy in (-1, 1):
                root.box(
                    (cx + sx * (0.5 * dx - 0.035), cy + sy * (0.5 * dy - 0.035), z_haz_top + 0.5 * upper_h),
                    (0.075, 0.075, upper_h - 0.02),
                    mats["pier_dark"],
                )

    # Pier cap crosshead & elastomeric bearing pads under girder soffit
    cap_h = 0.24
    pad_h = max(0.06, z_girder - (z_top_shaft + cap_h))
    root.box((cx, cy, z_top_shaft + 0.5 * cap_h), (dx + 0.26, dy + 0.24, cap_h), mats["pier_cap"])
    for sy in (-0.28 * dy, 0.28 * dy):
        root.box((cx, cy + sy, z_top_shaft + cap_h + 0.5 * pad_h), (dx * 0.68, 0.24, pad_h), mats["bearing"])

    # Exact non-overlapping diagonal chevron hazard bands on all 4 faces (Z = z_haz_bot..1.86m)
    hx = 0.5 * dx + 0.004
    hy = 0.5 * dy + 0.004
    band_pitch = 0.27
    slope = 0.58

    # West (-X) and East (+X) faces: single-direction diagonal hazard bands (matching ZGC_04_axis & detail_02!)
    z_haz_top = 1.60
    rect_front = sbox(cy - hy, z_haz_bot, cy + hy, z_haz_top)
    for x_face, n_sign in ((cx - hx, -1), (cx + hx, 1)):
        sl = -0.52 if n_sign < 0 else 0.52
        for k in range(-8, 12):
            c0 = z_haz_bot + k * band_pitch
            c1 = c0 + band_pitch
            u0, u1 = cy - hy - 0.1, cy + hy + 0.1
            z00 = c0 + sl * (u0 - cy)
            z01 = c0 + sl * (u1 - cy)
            z11 = c1 + sl * (u1 - cy)
            z10 = c1 + sl * (u0 - cy)
            stripe = rect_front.intersection(Polygon([(u0, z00), (u1, z01), (u1, z11), (u0, z10)]))
            if not stripe.is_empty:
                mat_c = mats["haz_yellow"] if (k % 2 == 0) else mats["haz_black"]
                _emit_yz_band(root, x_face, n_sign, stripe, mat_c)

    # South (-Y) and North (+Y) side faces: continuous diagonal hazard stripes
    rect_side = sbox(cx - hx, z_haz_bot, cx + hx, z_haz_top)
    for y_face, n_sign in ((cy - hy, -1), (cy + hy, 1)):
        for k in range(-8, 14):
            c0 = z_haz_bot + k * band_pitch
            c1 = c0 + band_pitch
            u0, u1 = cx - hx - 0.1, cx + hx + 0.1
            sl_x = slope * 0.75
            z00 = c0 + sl_x * (u0 - (cx - hx))
            z01 = c0 + sl_x * (u1 - (cx - hx))
            z11 = c1 + sl_x * (u1 - (cx - hx))
            z10 = c1 + sl_x * (u0 - (cx - hx))
            stripe = rect_side.intersection(Polygon([(u0, z00), (u1, z01), (u1, z11), (u0, z10)]))
            if not stripe.is_empty:
                mat_c = mats["haz_yellow"] if (k % 2 == 0) else mats["haz_black"]
                _emit_xz_band(root, y_face, n_sign, stripe, mat_c)

    # Thin concrete plinth collar at ground base + PVC rainwater drainage pipe on west face
    root.box((cx, cy, z_haz_bot + 0.04), (dx + 0.08, dy + 0.08, 0.08), mats["pier_dark"])
    if has_downpipe:
        px = cx - hx - 0.058
        root.cylinder((px, cy + 0.04, z_haz_bot + 0.06), (px, cy + 0.04, z_girder - 0.18), 0.052, mats["pvc"], 10)
        root.cylinder((px, cy + 0.04, z_girder - 0.18), (cx - 0.25, cy + 0.04, z_girder + 0.02), 0.050, mats["pvc"], 10)
        for zk in (0.35, 1.30, 2.25, 3.20, 4.10):
            if zk < z_girder - 0.25:
                root.box((px + 0.025, cy + 0.04, zk), (0.09, 0.14, 0.032), mats["steel_dark"])


def _station_sign_plaque(root, mats):
    """West-facing Beijing Subway Zhichunlu Station plaque ([B] 地铁知春路站 10|13)."""
    # Positioned on lower yellow girder web above south service road (x=29.32, y=-3.8, Z=5.31m)
    x_back = 29.35
    x_face = 29.255
    zc = 5.31

    # Backing frame mounting bracket
    root.box((0.5 * (x_back + x_face) + 0.01, -3.82, zc), (0.09, 3.34, 0.78), mats["steel_dark"])

    # 1. Left (+Y) Beijing Subway circular white/navy [B] emblem at y = -2.56 (protruding slightly top/bottom)
    ey = -2.56
    root.cylinder((x_back, ey, zc), (x_face, ey, zc), 0.44, mats["sign_white"], 24)
    root.cylinder((x_face + 0.005, ey, zc), (x_face - 0.010, ey, zc), 0.39, mats["sign_navy"], 24)
    root.cylinder((x_face - 0.004, ey, zc), (x_face - 0.016, ey, zc), 0.29, mats["sign_white"], 22)
    # White gap on right (-Y) side of navy C-ring + blue center pill with bold white 'B'
    root.box((x_face - 0.011, ey - 0.33, zc), (0.016, 0.16, 0.13), mats["sign_white"])
    root.box((x_face - 0.015, ey, zc), (0.018, 0.33, 0.40), mats["sign_navy"])
    root.text_3d(
        "B",
        (x_face - 0.025, ey, zc - 0.005),
        0.31,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        bold=True,
        depth=0.018,
    )

    # 2. Middle dark-navy station name board (y in [-4.78, -2.98])
    root.box((x_face + 0.02, -3.88, zc), (0.06, 1.80, 0.74), mats["sign_navy"])
    # Dual-line colored rule bar (cyan + yellow) separating Chinese and English
    root.box((x_face - 0.013, -3.46, zc - 0.075), (0.012, 0.80, 0.022), mats["line10_cyan"])
    root.box((x_face - 0.013, -4.28, zc - 0.075), (0.012, 0.80, 0.022), mats["girder_hi"])
    # West-facing (-X) 3D typography: local_yaw = -pi/2 reads +Y (left on screen) -> -Y (right on screen)!
    root.text_3d(
        "地铁知春路站",
        (x_face - 0.012, -3.88, zc + 0.105),
        0.215,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=1.64,
        bold=True,
        depth=0.020,
    )
    root.text_3d(
        "ZHICHUNLU Station",
        (x_face - 0.012, -3.88, zc - 0.185),
        0.078,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=1.60,
        bold=False,
        depth=0.015,
    )

    # 3. Right (-Y) Line 10 (cyan) and Line 13 (golden-yellow) square/vertical route badges
    root.box((x_face + 0.015, -4.95, zc), (0.065, 0.30, 0.72), mats["line10_cyan"])
    root.text_3d(
        "10",
        (x_face - 0.018, -4.95, zc),
        0.20,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=0.25,
        bold=True,
        depth=0.018,
    )
    root.box((x_face + 0.015, -5.27, zc), (0.065, 0.30, 0.72), mats["girder_hi"])
    root.text_3d(
        "13",
        (x_face - 0.018, -5.27, zc),
        0.20,
        mats["sign_navy"],
        local_yaw=-pi * 0.5,
        max_width=0.25,
        bold=True,
        depth=0.018,
    )


def _column_pin_clevis(root, x_face, y_col, side_sign, mats):
    """Brushed-silver cylindrical station column (Z=6.85..9.55m) with conical pin-joint bracket."""
    cx = x_face + side_sign * 0.06
    # Embedded steel pin-lug clevis biting into yellow steel girder web (Z = 6.02..6.22m)
    root.box((x_face + side_sign * 0.04, y_col, 6.10), (0.14, 0.16, 0.22), mats["steel_dark"])
    root.cylinder(
        (cx, y_col - 0.12, 6.08),
        (cx, y_col + 0.12, 6.08),
        0.042,
        mats["silver_col"],
        10,
    )
    # Tapered conical bracket flaring from Z=6.08 (r=0.065) to Z=6.84 (r=0.252) with 3 collar ribs
    root.cylinder((cx, y_col, 6.08), (cx, y_col, 6.84), 0.065, mats["silver_col"], 18, r2=0.252)
    for zr, rr in ((6.26, 0.118), (6.48, 0.172), (6.70, 0.228)):
        root.cylinder((cx, y_col, zr - 0.018), (cx, y_col, zr + 0.018), rr + 0.018, mats["steel_dark"], 18)
    # Main cylindrical brushed-metal column shaft (Z = 6.84..9.36m)
    root.cylinder((cx, y_col, 6.84), (cx, y_col, 9.36), 0.252, mats["silver_col"], 20)
    root.cylinder((cx, y_col, 6.84), (cx, y_col, 6.90), 0.268, mats["steel_dark"], 20)
    root.cylinder((cx, y_col, 9.30), (cx, y_col, 9.37), 0.268, mats["steel_dark"], 20)
    # Upper twin-ear U-clevis saddle & rain-valley leader strip between adjacent barrel vaults
    root.box((cx, y_col, 9.52), (0.34, 0.38, 0.30), mats["steel_dark"])
    for sy in (-0.16, 0.16):
        root.box((cx + side_sign * 0.03, y_col + sy, 9.64), (0.28, 0.055, 0.46), mats["silver_col"])
    root.cylinder((cx, y_col - 0.19, 9.72), (cx, y_col + 0.19, 9.72), 0.048, mats["silver_col"], 10)
    root.box((x_face - side_sign * 0.08, y_col, 10.12), (0.18, 0.22, 0.92), mats["alu_panel"])


def _barrel_vault_bay(root, ya, yb, mats):
    """One 6.8m scalloped barrel-vaulted station bay: corrugated white lunettes + radial louver brow."""
    yc = 0.5 * (ya + yb)
    half_span = 0.5 * (yb - ya) - 0.22  # 3.18 m clear arch half-span between columns
    rise = 2.42
    # Exact circular arc geometry: R = (a^2 + h^2) / (2h)
    rad = (half_span * half_span + rise * rise) / (2.0 * rise)
    z_spring = 9.36
    zc = z_spring - (rad - rise)
    alpha = asin(min(0.999, half_span / rad))

    # 1. White horizontal-corrugated metal end-lunette walls on West (x=29.44) & East (x=33.16)
    n_arc = 22
    arc_pts_yz = [(ya + 0.22, 9.24), (yb - 0.22, 9.24)]
    for k in range(n_arc + 1):
        th = -alpha + 2.0 * alpha * (k / n_arc)
        # k=0 -> +half_span (yb), k=n_arc -> -half_span (ya)
        arc_pts_yz.append((yc - rad * sin(th), zc + rad * cos(th)))
    lunette_poly = Polygon(arc_pts_yz).buffer(0)

    for x_wall, n_sign in ((29.45, -1), (33.15, 1)):
        _emit_yz_band(root, x_wall, n_sign, lunette_poly, mats["lunette_base"])
        # Horizontal 3D corrugated white aluminum slats analytically clipped to circular arch
        z_cur = 9.31
        z_peak = zc + rad - 0.06
        while z_cur < z_peak:
            dz = z_cur - zc
            hw = min(half_span - 0.02, sqrt(max(0.0, rad * rad - dz * dz)))
            if hw > 0.16:
                root.box(
                    (x_wall + n_sign * 0.022, yc, z_cur),
                    (0.036, 2.0 * hw, 0.084),
                    mats["lunette_white"],
                )
            z_cur += 0.135
        # 3 vertical silver aluminum mullions dividing lunette into 4 vertical panels
        for dy_m in (-1.58, 0.0, 1.58):
            z_top_m = zc + sqrt(max(0.0, rad * rad - dy_m * dy_m))
            h_m = z_top_m - 9.24
            root.box(
                (x_wall + n_sign * 0.034, yc + dy_m, 9.24 + 0.5 * h_m),
                (0.048, 0.055, h_m),
                mats["silver_col"],
            )

    # 2. Curved barrel-vault metal roof shell spanning x in [28.94, 33.66]
    x0, x1 = 28.94, 33.66
    r_in = rad
    r_out = rad + 0.105
    verts = []
    for xv in (x0, x1):
        for rr in (r_in, r_out):
            for k in range(n_arc + 1):
                th = alpha * (1.0 - 2.0 * k / n_arc)
                verts.append((xv, yc - rr * sin(th), zc + rr * cos(th)))
    m_ring = n_arc + 1
    # Ring offsets: 0 = (x0, r_in), 1 = (x0, r_out), 2 = (x1, r_in), 3 = (x1, r_out)
    o_x0_in, o_x0_out, o_x1_in, o_x1_out = 0, m_ring, 2 * m_ring, 3 * m_ring
    faces, f_mats, smooth = [], [], []
    for k in range(n_arc):
        # Top standing-seam roof surface (normal +R / +Z)
        faces.append((o_x0_out + k, o_x1_out + k, o_x1_out + k + 1, o_x0_out + k + 1))
        f_mats.append(mats["roof_silver"])
        smooth.append(True)
        # Shaded soffit underside (normal -R / -Z)
        faces.append((o_x0_in + k, o_x0_in + k + 1, o_x1_in + k + 1, o_x1_in + k))
        f_mats.append(mats["soffit_dark"])
        smooth.append(True)
        # West (-X) and East (+X) curved arch fascia edges
        faces.append((o_x0_in + k, o_x0_out + k, o_x0_out + k + 1, o_x0_in + k + 1))
        f_mats.append(mats["steel_dark"])
        smooth.append(False)
        faces.append((o_x1_in + k, o_x1_in + k + 1, o_x1_out + k + 1, o_x1_out + k))
        f_mats.append(mats["steel_dark"])
        smooth.append(False)
    root.mesh(verts, faces, f_mats, smooth=smooth)

    # Gutter valley troughs between adjacent bays
    for y_gut in (ya + 0.11, yb - 0.11):
        root.box((0.5 * (x0 + x1), y_gut, 9.32), (x1 - x0 + 0.12, 0.24, 0.14), mats["steel_dark"])

    # 3. Signature projecting radial sunshade louver ribs & curved tubular brow arch!
    n_ribs = 15
    for x_root, x_tip in ((29.38, 28.52), (33.22, 34.02)):
        brow_pts = []
        mid1_pts = []
        mid2_pts = []
        for j in range(n_ribs):
            th = alpha * 0.94 * (1.0 - 2.0 * j / (n_ribs - 1))
            uy, uz = -sin(th), cos(th)
            p_in = (x_root, yc + (rad + 0.03) * uy, zc + (rad + 0.03) * uz)
            p_out = (x_tip, yc + (rad + 0.38) * uy, zc + (rad + 0.38) * uz)
            root.beam(p_in, p_out, 0.052, 0.13, mats["louver_rib"])
            brow_pts.append(p_out)
            mid1_pts.append((
                x_root + 0.36 * (x_tip - x_root),
                yc + (rad + 0.16) * uy,
                zc + (rad + 0.16) * uz,
            ))
            mid2_pts.append((
                x_root + 0.70 * (x_tip - x_root),
                yc + (rad + 0.28) * uy,
                zc + (rad + 0.28) * uz,
            ))
        for a, b in zip(brow_pts, brow_pts[1:]):
            root.cylinder(a, b, 0.056, mats["alu_panel"], 8)
        for pts_p in (mid1_pts, mid2_pts):
            for a, b in zip(pts_p, pts_p[1:]):
                root.cylinder(a, b, 0.024, mats["silver_col"], 6)


def build_landmark(ir, root):
    """Build Zhichun Road Line 13 yellow steel viaduct station, rear railway bridge & piers."""
    mats = {
        "girder": ir.mat("ZC_L_GirderYellow", "#dfa022", kind="paint", rough=0.33, metal=0.20),
        "girder_hi": ir.mat("ZC_L_GirderUpper", "#e7ab29", kind="paint", rough=0.30, metal=0.18),
        "girder_seam": ir.mat("ZC_L_GirderSeam", "#7d540d", kind="paint", rough=0.48, metal=0.16),
        "girder_soffit": ir.mat("ZC_L_GirderSoffit", "#49391d", kind="metal", rough=0.52, metal=0.35),
        "silver_col": ir.mat("ZC_L_SilverCol", "#b7bec4", kind="metal", rough=0.29, metal=0.72),
        "alu_panel": ir.mat("ZC_L_AluPanel", "#adb4ba", kind="metal", rough=0.36, metal=0.58),
        "alu_seam": ir.mat("ZC_L_AluSeam", "#454b52", kind="metal", rough=0.50, metal=0.35),
        "white_strut": ir.mat("ZC_L_WhiteStrut", "#dedfda", kind="paint", rough=0.36, metal=0.15),
        "lunette_white": ir.mat("ZC_L_LunetteWhite", "#e3e6e9", kind="paint", rough=0.38, metal=0.18),
        "lunette_base": ir.mat("ZC_L_LunetteShade", "#b8c0c7", kind="metal", rough=0.44, metal=0.32),
        "roof_silver": ir.mat("ZC_L_VaultRoof", "#b3bbc2", kind="metal", rough=0.35, metal=0.62),
        "soffit_dark": ir.mat("ZC_L_VaultSoffit", "#515860", kind="metal", rough=0.48, metal=0.40),
        "louver_rib": ir.mat("ZC_L_LouverRib", "#7c848d", kind="metal", rough=0.38, metal=0.56),
        "steel_dark": ir.mat("ZC_L_SteelDark", "#363c43", kind="metal", rough=0.46, metal=0.46),
        "glass": ir.mat("ZC_L_GalleryGlass", "#829da8", kind="glass", rough=0.08, metal=0.08),
        "psd_white": ir.mat("ZC_L_PSDWhite", "#d8dad7", kind="paint", rough=0.34, metal=0.12),
        "train_silver": ir.mat("ZC_L_TrainSilver", "#aeb4b9", kind="metal", rough=0.30, metal=0.66),
        "train_window": ir.mat("ZC_L_TrainWin", "#222b33", kind="plain", rough=0.22, metal=0.18),
        "pier": ir.mat("ZC_L_PierConcrete", "#969894", kind="plain", rough=0.80, metal=0.0),
        "pier_dark": ir.mat("ZC_L_PierDark", "#747774", kind="plain", rough=0.84, metal=0.0),
        "pier_cap": ir.mat("ZC_L_PierCap", "#878985", kind="plain", rough=0.78, metal=0.0),
        "bearing": ir.mat("ZC_L_Bearing", "#292c30", kind="plain", rough=0.72, metal=0.12),
        "haz_yellow": ir.mat("ZC_L_HazYellow", "#dcb82e", kind="paint", rough=0.42, metal=0.05),
        "haz_black": ir.mat("ZC_L_HazBlack", "#232529", kind="paint", rough=0.48, metal=0.04),
        "pvc": ir.mat("ZC_L_DrainPVC", "#c2c2ba", kind="plain", rough=0.46, metal=0.04),
        "rail_conc": ir.mat("ZC_L_RailGirder", "#555752", kind="plain", rough=0.82, metal=0.0),
        "rail_soffit": ir.mat("ZC_L_RailSoffit", "#373937", kind="plain", rough=0.86, metal=0.0),
        "stair_stone": ir.mat("ZC_L_StairGranite", "#525558", kind="plain", rough=0.76, metal=0.0),
        "sign_navy": ir.mat("ZC_L_SignNavy", "#17396a", kind="paint", rough=0.30, metal=0.10),
        "sign_white": ir.mat("ZC_L_SignWhite", "#eaeae5", kind="paint", rough=0.28, metal=0.06),
        "line10_cyan": ir.mat("ZC_L_Line10Cyan", "#1380a4", kind="paint", rough=0.30, metal=0.10),
    }

    y_min_span, y_max_span = -26.0, 44.0
    span_len = y_max_span - y_min_span
    span_cy = 0.5 * (y_min_span + y_max_span)

    # =========================================================================
    # 1. LINE 13 GOLDEN-YELLOW STEEL BOX/PLATE GIRDER (x in [29.4, 33.2], Z=4.65..6.68m)
    # =========================================================================
    gx0, gx1 = 29.40, 33.20
    gcx, gdx = 0.5 * (gx0 + gx1), gx1 - gx0
    # Dark recessed seam core + two-tier warm golden-yellow painted steel web plates
    root.box((gcx, span_cy, 5.26), (gdx - 0.02, span_len, 1.06), mats["girder_seam"])
    root.box((gcx, span_cy, 6.24), (gdx - 0.02, span_len, 0.78), mats["girder_seam"])
    # Bottom flange plate (Z = 4.65..4.73m), mid horizontal flange (Z = 5.77..5.85m), top coping (Z = 6.61..6.68m)
    root.box((gcx, span_cy, 4.69), (gdx + 0.16, span_len + 0.06, 0.08), mats["girder"])
    root.box((gcx, span_cy, 5.81), (gdx + 0.18, span_len + 0.06, 0.08), mats["girder_hi"])
    root.box((gcx, span_cy, 6.645), (gdx + 0.20, span_len + 0.06, 0.07), mats["girder_hi"])

    # Modular steel web panels & rhythmic vertical T-stiffener ribs (every ~1.133m / 2.267m)
    # Aligned exactly with the 6.80m station bay grid (-21.0 + 6.8 * k)
    panel_step = 6.80 / 6.0  # 1.1333 m (3 stiffener bays of 2.267m per 6.8m roof vault)
    n_panels = int(round(span_len / panel_step))
    dy_p = span_len / n_panels
    for i in range(n_panels):
        ya_p = y_min_span + i * dy_p
        ym_p = ya_p + 0.5 * dy_p
        # Lower main girder web cassette (Z = 4.735..5.765m)
        root.box((gcx, ym_p, 5.25), (gdx, dy_p - 0.018, 1.02), mats["girder"])
        # Upper fascia web cassette (Z = 5.855..6.605m)
        root.box((gcx, ym_p, 6.23), (gdx, dy_p - 0.020, 0.74), mats["girder_hi"])
        # Primary vertical web stiffener ribs every ~2.27m + dark soffit cross-beams underneath!
        if i % 2 == 0:
            for s_face, x_f in ((-1, gx0), (1, gx1)):
                root.box((x_f + s_face * 0.024, ya_p, 5.25), (0.048, 0.046, 1.03), mats["girder"])
                root.box((x_f + s_face * 0.036, ya_p, 5.25), (0.016, 0.095, 1.02), mats["girder_hi"])
            # Dark soffit transverse floorbeam rib underneath girder (Z = 4.55..4.66m)
            root.box((gcx, ya_p, 4.60), (gdx - 0.14, 0.16, 0.11), mats["girder_soffit"])

    # Shaded soffit plating & longitudinal bottom girder ribs underneath Line 13
    root.box((gcx, span_cy, 4.645), (gdx - 0.08, span_len, 0.02), mats["girder_soffit"])
    for x_long in (29.85, 31.30, 32.75):
        root.box((x_long, span_cy, 4.59), (0.14, span_len, 0.10), mats["girder_soffit"])

    # Two small square grey louver vents on the right span upper fascia (ZGC_detail_02!)
    for y_vent in (-3.35, -1.85):
        root.box((gx0 - 0.012, y_vent, 6.22), (0.04, 0.44, 0.42), mats["alu_seam"])
        for sl_i in range(5):
            root.box((gx0 - 0.026, y_vent, 6.08 + sl_i * 0.07), (0.018, 0.39, 0.035), mats["alu_panel"])

    # Beijing Subway Zhichunlu Station sign plaque facing West (-X)
    _station_sign_plaque(root, mats)

    # =========================================================================
    # 2. REAR PARALLEL RAILWAY VIADUCT DECK (x in [46.5, 54.5], Z=4.50..6.35m)
    # =========================================================================
    rx0, rx1 = 46.50, 54.50
    rcx, rdx = 0.5 * (rx0 + rx1), rx1 - rx0
    # Main weathered concrete box-girder superstructure (Z = 4.58..5.74m)
    root.box((rcx, span_cy, 5.16), (rdx, span_len, 1.16), mats["rail_conc"])
    root.box((rcx, span_cy, 4.55), (rdx - 0.25, span_len, 0.08), mats["rail_soffit"])
    root.box((rcx, span_cy, 5.77), (rdx + 0.24, span_len + 0.06, 0.10), mats["pier_cap"])
    # A02-F looking west. Only the outward eastern fascia is observed
    # blue. Leave the west-facing concrete and underpass clearance intact.
    # Its southern end falls behind the abutment near the station stairs.
    blue = ir.mat("ZC_L_EastFascia", "#436698", kind="paint", rough=.54, metal=.13)
    flange = ir.mat("ZC_L_EastCap", "#587baa", kind="paint", rough=.48, metal=.18)
    for ya, yb, bays in ((-5.38, 3.68, 4), (3.68, 13.2, 4), (13.2, 22.4, 4), (22.4, 24.42, 1)):
        step = (yb - ya) / bays
        for i in range(bays):
            y = ya + (i + .5) * step
            root.box((rx1 + .022, y, 5.16), (.052, step - .024, 1.08), blue)
            root.box((rx1 + .055, y - step * .5, 5.16), (.11, .049, 1.03), flange)
        for z in (4.63, 5.68):
            root.box((rx1 + .07, (ya + yb) * .5, z), (.16, yb - ya, .068), flange)
    # Recessed fascia bays & dark soffit floorbeams every 2.8m
    n_rbays = 25
    r_dy = span_len / n_rbays
    for i in range(n_rbays):
        ym_r = y_min_span + (i + 0.5) * r_dy
        root.box((rx0 + 0.03, ym_r, 5.18), (0.09, r_dy - 0.32, 0.76), mats["rail_soffit"])
        root.box((rcx, y_min_span + i * r_dy, 4.52), (rdx - 0.30, 0.24, 0.12), mats["rail_soffit"])
    # Open concrete-and-steel balustrade parapet along rear bridge edges (Z = 5.82..6.35m)
    for x_par in (rx0 + 0.12, rx1 - 0.12):
        root.box((x_par, span_cy, 6.32), (0.18, span_len, 0.07), mats["pier_cap"])
        root.box((x_par, span_cy, 5.86), (0.18, span_len, 0.09), mats["pier_cap"])
        for k in range(int(span_len / 0.45)):
            yb_k = y_min_span + 0.22 + k * 0.45
            w_post = 0.15 if (k % 6 == 0) else 0.065
            root.box((x_par, yb_k, 6.09), (0.12, w_post, 0.42), mats["pier"])
    # Overhead railway electrification catenary portal frames behind station (Z = 6.35..9.85m)
    for y_cat in (-16.0, 4.5, 25.0):
        for x_m in (rx0 + 0.35, rx1 - 0.35):
            root.beam((x_m, y_cat, 6.32), (x_m, y_cat, 9.80), 0.16, 0.16, mats["steel_dark"])
        root.beam((rx0 + 0.30, y_cat, 9.55), (rx1 - 0.30, y_cat, 9.55), 0.14, 0.16, mats["steel_dark"])

    # =========================================================================
    # 3. CHEVRON-STRIPED BRIDGE PIERS & SOUTH UNDERPASS ABUTMENT WALL
    # =========================================================================
    for y_pier in (-6.60, 3.68, 13.20, 22.40):
        z_ground = -0.60
        # Front Line 13 yellow-girder pier at x = 31.30 (fits cleanly on 1.0m divider at y=3.68!)
        _chevron_pier(
            root,
            31.30,
            y_pier,
            dx=1.52,
            dy=0.90,
            z_bot=z_ground,
            z_top_shaft=4.34,
            z_girder=4.65,
            mats=mats,
            has_downpipe=(y_pier >= 0.0),
        )
        # Rear parallel railway viaduct pier at x = 50.20
        _chevron_pier(
            root,
            50.20,
            y_pier,
            dx=2.30,
            dy=0.94,
            z_bot=z_ground,
            z_top_shaft=4.22,
            z_girder=4.54,
            mats=mats,
            has_downpipe=False,
        )

    # South underpass retaining abutment wall closing tunnel right flank (y in [-7.18, -5.35])
    root.box((43.20, -6.28, 2.08), (24.40, 1.80, 4.76), mats["pier_dark"])
    for k in range(8):
        root.box((32.4 + k * 3.1, -5.36, 2.10), (0.16, 0.08, 4.68), mats["pier"])

    # =========================================================================
    # 4. UPPER GLAZED STATION GALLERY, 7 BARREL VAULTS & SOUTH EXIT TRANSFER BOX
    # =========================================================================
    col_ys = [-21.0 + 6.8 * k for k in range(8)]  # -21.0 .. +26.6

    # Interior platform slab, white half-height PSD cabinets & Line 13 metro train car inside glass
    gal_y0, gal_y1 = col_ys[0], col_ys[-1]
    gal_cy, gal_len = 0.5 * (gal_y0 + gal_y1), gal_y1 - gal_y0
    root.box((gcx, gal_cy, 6.75), (gdx - 0.16, gal_len, 0.14), mats["pier_cap"])
    root.box((gcx, gal_cy, 9.28), (gdx - 0.24, gal_len, 0.08), mats["soffit_dark"])
    # Half-height white Platform Screen Door (PSD) cabinets & lightboxes visible behind lower glass,
    # leaving the upper gallery glass open so real daylight & opposite mullions transmit through!
    for x_psd in (30.08, 32.52):
        root.box((x_psd, gal_cy, 7.22), (0.12, gal_len - 1.2, 0.86), mats["psd_white"])
        for m_i in range(28):
            ym_d = gal_y0 + 0.85 + m_i * 1.68
            if ym_d < gal_y1 - 0.6:
                root.box((x_psd, ym_d, 7.30), (0.15, 0.28, 1.04), mats["alu_panel"])
    # Subtle interior overhead signage & lighting beam along station centerline (Z = 8.92m)
    root.box((gcx, gal_cy, 8.92), (0.42, gal_len - 2.0, 0.16), mats["steel_dark"])

    # Framed clear-glass gallery curtain walls between columns (Z = 6.70..9.25m)
    for b_i in range(7):
        ya, yb = col_ys[b_i], col_ys[b_i + 1]
        ym = 0.5 * (ya + yb)
        bay_clear = (yb - ya) - 0.52
        for x_gl, s_gl in ((29.48, -1), (33.12, 1)):
            # Bottom sill, upper transom bar, and top eave header
            root.box((x_gl, ym, 6.76), (0.10, bay_clear, 0.14), mats["alu_panel"])
            root.box((x_gl, ym, 8.80), (0.09, bay_clear, 0.09), mats["alu_panel"])
            root.box((x_gl, ym, 9.21), (0.11, bay_clear, 0.10), mats["alu_panel"])
            # 5 panes per bay (on west face bay 1..2 where exit box connects, leave dark transfer portal)
            n_panes = 5
            pw = bay_clear / n_panes
            for p_i in range(n_panes):
                yp = (ya + 0.26) + (p_i + 0.5) * pw
                is_exit_overlap = (s_gl < 0) and (-15.4 < yp < -5.4)
                if not is_exit_overlap:
                    root.box((x_gl, yp, 7.80), (0.026, pw - 0.055, 1.94), mats["glass"])
                    root.box((x_gl, yp, 8.99), (0.026, pw - 0.055, 0.30), mats["glass"])
                if p_i > 0:
                    ymul = (ya + 0.26) + p_i * pw
                    root.box((x_gl + s_gl * 0.02, ymul, 7.98), (0.075, 0.058, 2.42), mats["alu_panel"])

        # Crown this 6.8m bay with its scalloped barrel-vault roof & radial louver brow
        _barrel_vault_bay(root, ya, yb, mats)

    # 8 pairs of silver brushed-metal cylindrical columns & tapered conical pin-joint brackets
    for y_col in col_ys:
        _column_pin_clevis(root, 29.34, y_col, -1, mats)
        _column_pin_clevis(root, 33.26, y_col, 1, mats)

    # South end cantilevered silver-grey station exit transfer box (x in [24.85, 29.42], y in [-15.5, -5.25])
    bx0, bx1 = 24.88, 29.44
    by0, by1 = -15.48, -5.26
    bz0, bz1 = 6.90, 9.60
    bcx, bcy, bcz = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1), 0.5 * (bz0 + bz1)
    bdx, bdy, bdz = bx1 - bx0, by1 - by0, bz1 - bz0
    # Dark joint core + modular 3-row brushed silver aluminum cladding cassettes
    root.box((bcx, bcy, bcz), (bdx - 0.03, bdy - 0.03, bdz - 0.03), mats["alu_seam"])
    root.box((bcx, bcy, bz0 + 0.06), (bdx + 0.02, bdy + 0.02, 0.12), mats["steel_dark"])
    root.box((bcx, bcy, bz1 - 0.05), (bdx + 0.06, bdy + 0.06, 0.10), mats["steel_dark"])
    rows_z = 3
    cols_y = 8
    cols_x = 4
    dz_c = (bdz - 0.22) / rows_z
    dy_c = bdy / cols_y
    dx_c = bdx / cols_x
    for rz in range(rows_z):
        zc_p = bz0 + 0.12 + (rz + 0.5) * dz_c
        for cy_i in range(cols_y):
            yc_p = by0 + (cy_i + 0.5) * dy_c
            root.box((bx0 + 0.01, yc_p, zc_p), (0.04, dy_c - 0.028, dz_c - 0.026), mats["alu_panel"])
        for cx_i in range(cols_x):
            xc_p = bx0 + (cx_i + 0.5) * dx_c
            root.box((xc_p, by1 - 0.01, zc_p), (dx_c - 0.028, 0.04, dz_c - 0.026), mats["alu_panel"])
            root.box((xc_p, by0 + 0.01, zc_p), (dx_c - 0.028, 0.04, dz_c - 0.026), mats["alu_panel"])

    # White V/Y-shaped tubular steel support struts beneath cantilevered transfer box
    for y_st in (-8.15, -13.10):
        sx = 27.18
        root.box((sx, y_st, 2.55), (0.56, 0.56, 4.90), mats["pier"])
        root.cylinder((sx, y_st, 4.85), (sx, y_st, 5.35), 0.18, mats["white_strut"], 14)
        for ox in (-1.52, 1.52):
            for oy in (-1.35, 1.35):
                root.cylinder(
                    (sx, y_st, 5.22),
                    (sx + ox, y_st + oy, bz0 + 0.04),
                    0.105,
                    mats["white_strut"],
                    12,
                )

    # South sidewalk station entrance staircase & concrete stairwell parapet (x in [24.45, 30.8], y in [-7.18, -4.28])
    # Concrete sidewall + dark wrought-iron grille fence along service road curb (y = -5.32..-4.28)
    root.box((27.62, -4.82, 0.98), (6.32, 0.96, 1.88), mats["pier"])
    root.box((27.62, -4.82, 1.94), (6.38, 1.02, 0.08), mats["pier_cap"])
    for fx_i in range(22):
        fx = 24.58 + fx_i * 0.285
        root.box((fx, -4.42, 2.30), (0.024, 0.024, 0.66), mats["steel_dark"])
    root.box((27.62, -4.42, 2.62), (6.24, 0.045, 0.04), mats["steel_dark"])

    # Stepped dark granite station entrance staircase ascending eastward (x = 24.50..29.90, y in [-7.16, -5.36])
    n_steps = 18
    st_x0, st_x1 = 24.52, 29.92
    st_z0, st_z1 = 0.15, 3.21
    step_dx = (st_x1 - st_x0) / n_steps
    step_dz = (st_z1 - st_z0) / n_steps
    for s_i in range(n_steps):
        tx = st_x0 + (s_i + 0.5) * step_dx
        tz_top = st_z0 + (s_i + 1) * step_dz
        root.box((tx, -6.26, 0.5 * (0.12 + tz_top)), (step_dx + 0.02, 1.76, tz_top - 0.12), mats["stair_stone"])
    # Upper mezzanine landing & dark glazed entrance hood under yellow girder
    root.box((30.45, -6.26, 1.66), (1.10, 1.80, 3.10), mats["stair_stone"])
    root.box((28.85, -6.26, 3.65), (2.40, 1.84, 1.95), mats["steel_dark"])
    root.box((27.66, -6.26, 3.55), (0.04, 1.56, 1.62), mats["glass"])
    for sy_r in (-7.06, -5.46):
        root.beam((st_x0 + 0.1, sy_r, st_z0 + 0.92), (st_x1, sy_r, st_z1 + 0.92), 0.045, 0.055, mats["silver_col"])
