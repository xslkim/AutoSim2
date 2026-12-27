"""Wudaokou Line 13 wavy cross-street metro viaduct station (五道口站) on Chengfu Road (A05).

Local ENU coordinate contract (`origin = (-10769.6, 8993.2, 0.0)`, `rotation_deg = 0.0`):
  +X = East (along Chengfu Rd view axis), +Y = North (left of Main), -Y = South (right of Main).
  EXTREME NEAR-BOUNDARY NORTH CLIP: North tile boundary Y_enu = 9000.0 is at y_local = +6.80 m!
  Every single vertex in this module is strictly clamped to y_local in [-52.50, +6.55] m
  and x_local in [+86.50, +116.00] m, terminating with a watertight north portal cap at y = +6.55 m.
"""

from math import pi

_Y_MAX = 6.55

# Smooth C1 cubic-Hermite roof wave control points (y_m, z_soffit_m):
# South dip -> South station crest -> SE trough in front of U-CENTER -> Central road crest -> North clip
_WAVE_CTRL = (
    (-48.00, 11.45),
    (-34.50, 13.85),
    (-18.50, 11.35),
    (-2.20, 14.55),
    (_Y_MAX, 12.75),
)


def _z_wave(y):
    """Smooth C1 undulating wave height of Wudaokou Line 13 station roof soffit at coordinate y."""
    if y <= _WAVE_CTRL[0][0]:
        return _WAVE_CTRL[0][1]
    if y >= _WAVE_CTRL[-1][0]:
        return _WAVE_CTRL[-1][1]
    for (y0, z0), (y1, z1) in zip(_WAVE_CTRL, _WAVE_CTRL[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            s = t * t * (3.0 - 2.0 * t)
            return z0 + (z1 - z0) * s
    return _WAVE_CTRL[-1][1]


def _cbox(root, x0, x1, y0, y1, z0, z1, mat):
    """Axis-aligned box helper with hard northern tile-boundary clamp at y <= +6.55 m."""
    yb = min(float(y1), _Y_MAX)
    ya = float(y0)
    if yb - ya < 0.008 or x1 - x0 < 0.008 or z1 - z0 < 0.008:
        return
    root.box(
        (0.5 * (x0 + x1), 0.5 * (ya + yb), 0.5 * (z0 + z1)),
        (x1 - x0, yb - ya, z1 - z0),
        mat,
    )


def _build_wavy_roof_canopy(root, mats, *, start=-48., end=_Y_MAX,
                            profile=_z_wave, ny=44, continue_from_cut=False):
    """Watertight 3D doubly-curved wavy silver-aluminum station roof canopy (x in [93.6, 113.4])."""
    x0, x1 = 93.60, 113.40
    xc = 0.5 * (x0 + x1)
    hx = 0.5 * (x1 - x0)
    y0, y1 = start, end
    nx = 12
    thick = 0.58

    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]

    def z_arch_x(xv):
        u = (xv - xc) / hx
        return 0.52 * (1.0 - u * u)

    # Vertex layout: first bottom grid (nx+1)*(ny+1), then top grid (nx+1)*(ny+1)
    stride_y = ny + 1
    n_grid = (nx + 1) * (ny + 1)
    verts = []
    for layer in (0, 1):
        dz = thick if layer == 1 else 0.0
        for xv in xs:
            za = z_arch_x(xv)
            for yv in ys:
                verts.append((xv, yv, profile(yv) + za + dz))

    def idx(layer, ix, iy):
        return layer * n_grid + ix * stride_y + iy

    faces, f_mats, smooth = [], [], []
    # Top silver standing-seam roof & shaded dark-silver soffit
    for ix in range(nx):
        for iy in range(ny):
            # Top face (+Z normal)
            faces.append((idx(1, ix, iy), idx(1, ix + 1, iy), idx(1, ix + 1, iy + 1), idx(1, ix, iy + 1)))
            f_mats.append(mats["roof_top"])
            smooth.append(True)
            # Bottom soffit (-Z normal)
            faces.append((idx(0, ix, iy), idx(0, ix, iy + 1), idx(0, ix + 1, iy + 1), idx(0, ix + 1, iy)))
            f_mats.append(mats["roof_soffit"])
            smooth.append(True)

    # West (-X) and East (+X) flowing wavy fascia brows
    for iy in range(ny):
        faces.append((idx(0, 0, iy), idx(1, 0, iy), idx(1, 0, iy + 1), idx(0, 0, iy + 1)))
        f_mats.append(mats["fascia_silver"])
        smooth.append(True)
        faces.append((idx(0, nx, iy), idx(0, nx, iy + 1), idx(1, nx, iy + 1), idx(1, nx, iy)))
        f_mats.append(mats["fascia_silver"])
        smooth.append(True)

    # The south package owns its entire cap. The preview continuation joins
    # at the same section without placing a second, coplanar face there.
    for ix in range(nx):
        if not continue_from_cut:
            faces.append((idx(0, ix, 0), idx(0, ix + 1, 0), idx(1, ix + 1, 0), idx(1, ix, 0)))
            f_mats.append(mats["fascia_silver"])
            smooth.append(False)
        faces.append((idx(0, ix, ny), idx(1, ix, ny), idx(1, ix + 1, ny), idx(0, ix + 1, ny)))
        f_mats.append(mats["steel_dark"])
        smooth.append(False)

    root.mesh(verts, faces, f_mats, smooth=smooth)

    # Continuous dark recessed reveal trim ribbon following the flowing West & East fascia curves
    for iy in range(ny):
        ya, yb = ys[iy], ys[iy + 1]
        za = profile(ya) + 0.29
        zb = profile(yb) + 0.29
        root.beam((x0 - 0.02, ya, za), (x0 - 0.02, yb, zb), 0.05, 0.11, mats["steel_dark"])
        root.beam((x1 + 0.02, ya, za), (x1 + 0.02, yb, zb), 0.05, 0.11, mats["steel_dark"])

    # Transverse dark-steel curved roof rafters under soffit every 2 stations (~2.48 m)
    for iy in range(2 if continue_from_cut else 0, ny + 1, 2):
        yv = min(y1 - 0.08, ys[iy])
        zw = profile(yv)
        for ix in range(nx):
            xa, xb = xs[ix], xs[ix + 1]
            root.beam(
                (xa, yv, zw + z_arch_x(xa) - 0.08),
                (xb, yv, zw + z_arch_x(xb) - 0.08),
                0.14,
                0.18,
                mats["steel_dark"],
            )


def _build_glazed_gallery_and_interior(root, mats):
    """Full-height clear-glass station gallery under wavy roof, H-columns, PSDs & Line 13 train."""
    gx0, gx1 = 95.05, 111.95
    gcx = 0.5 * (gx0 + gx1)
    y0, y1 = -47.80, _Y_MAX
    z_deck = 6.55

    # Platform floor slab, half-height white/glass PSDs, central concourse & Line 13 silver/yellow train
    _cbox(root, gx0 - 0.15, gx1 + 0.15, y0, y1, 6.40, 6.62, mats["conc_light"])
    for x_plat in (97.1, 109.9):
        _cbox(root, x_plat - 1.7, x_plat + 1.7, y0 + 0.2, y1 - 0.05, 6.62, 6.76, mats["conc_light"])
    for x_psd in (98.95, 108.05):
        _cbox(root, x_psd - 0.07, x_psd + 0.07, y0 + 1.0, y1 - 0.15, 6.76, 8.15, mats["psd_white"])
        for py_i in range(24):
            yp = y0 + 1.5 + py_i * 2.2
            if yp < y1 - 0.3:
                _cbox(root, x_psd - 0.10, x_psd + 0.10, yp - 0.18, yp + 0.18, 6.76, 8.35, mats["alu_mid"])

    # Warm overhead station lighting strips visible through the arched roadway windows
    for x_led in (97.2, 103.5, 109.8):
        _cbox(root, x_led - 0.18, x_led + 0.18, -44.0, _Y_MAX - 0.2, 10.65, 10.74, mats["warm_led"])

    # Beijing Subway Line 13 train car stopped inside southern/central platform (x in [99.8, 102.6])
    ty0, ty1 = -41.0, 2.5
    _cbox(root, 99.75, 102.45, ty0, ty1, 7.05, 9.52, mats["train_silver"])
    _cbox(root, 99.71, 102.49, ty0 + 0.1, ty1 - 0.1, 7.65, 7.92, mats["haz_yellow"])
    for wi in range(18):
        yw = ty0 + 1.2 + wi * 2.35
        if yw < ty1 - 0.8:
            _cbox(root, 99.69, 102.51, yw - 0.68, yw + 0.68, 8.12, 9.02, mats["train_win"])

    # Subdivide West (x=95.05) and East (x=111.95) clear-glass curtain walls along y to match Z_wave(y)!
    n_bays = 17
    dy_b = (y1 - y0) / n_bays
    for bi in range(n_bays):
        ya = y0 + bi * dy_b
        yb = min(_Y_MAX, ya + dy_b)
        ym = 0.5 * (ya + yb)
        za = _z_wave(ya) + 0.34
        zb = _z_wave(yb) + 0.34
        zm = _z_wave(ym) + 0.34

        for x_gl in (gx0, gx1):
            # Trapezoidal clear-glass pane reaching cleanly up into the curved roof soffit
            root.quad(
                (x_gl, ya + 0.09, z_deck),
                (x_gl, yb - 0.09, z_deck),
                (x_gl, yb - 0.09, zb),
                (x_gl, ya + 0.09, za),
                mats["clear_glass"],
            )
            # Bottom aluminum sill & two horizontal steel window transoms + curved top header beam
            _cbox(root, x_gl - 0.09, x_gl + 0.09, ya, yb, z_deck, z_deck + 0.18, mats["alu_mid"])
            for z_tr in (8.65, 10.75):
                if z_tr < min(za, zb) - 0.35:
                    _cbox(root, x_gl - 0.07, x_gl + 0.07, ya, yb, z_tr - 0.06, z_tr + 0.06, mats["steel_dark"])
            root.beam((x_gl, ya, za - 0.08), (x_gl, yb, zb - 0.08), 0.16, 0.18, mats["steel_dark"])

            # Vertical steel H-column at bay boundary ya (thicker structural valley piers at wave troughs!)
            is_major = any(abs(ya - y_p) < 1.8 for y_p in (-38.0, -25.5, -18.5, -13.2, 5.75))
            cw = 0.24 if is_major else 0.10
            cd = 0.26 if is_major else 0.14
            _cbox(root, x_gl - cd, x_gl + cd, ya - cw, ya + cw, z_deck, za + 0.05, mats["steel_dark"])

    # Watertight North Boundary Glazed End-Portal Wall at y = +6.50..+6.55 m!
    z_north = _z_wave(_Y_MAX) + 0.34
    _cbox(root, gx0, gx1, _Y_MAX - 0.08, _Y_MAX - 0.01, z_deck, z_north, mats["clear_glass"])
    for xm in (gx0 + 0.15, 99.2, gcx, 107.8, gx1 - 0.15):
        _cbox(root, xm - 0.15, xm + 0.15, _Y_MAX - 0.14, _Y_MAX, z_deck, z_north + 0.1, mats["steel_dark"])
    for zm_n in (8.65, 10.75, z_north - 0.10):
        _cbox(root, gx0, gx1, _Y_MAX - 0.12, _Y_MAX, zm_n - 0.08, zm_n + 0.08, mats["steel_dark"])


def _build_box_girder_and_portal_piers(root, mats):
    """Cross-street silver box girder, black/yellow clearance bar, blue signs & portal piers."""
    gx0, gx1 = 94.95, 112.05
    gcx = 0.5 * (gx0 + gx1)
    y0, y1 = -48.00, _Y_MAX

    # Main box-girder core (Z = 4.90..6.55m) + recessed seam grid + silver-grey cladding cassettes
    _cbox(root, gx0 + 0.05, gx1 - 0.05, y0, y1, 5.18, 6.55, mats["alu_seam"])
    _cbox(root, gx0 - 0.06, gx1 + 0.06, y0, y1, 6.46, 6.58, mats["alu_light"])
    _cbox(root, gx0 + 0.10, gx1 - 0.10, y0, y1, 4.86, 5.20, mats["soffit_dark"])
    # Watertight north box-girder bulkhead at y = +6.55m
    _cbox(root, gx0, gx1, _Y_MAX - 0.18, _Y_MAX, 4.86, 6.58, mats["alu_mid"])

    n_pan = 24
    dy_p = (y1 - y0) / n_pan
    for i in range(n_pan):
        ya = y0 + i * dy_p
        yb = min(_Y_MAX, ya + dy_p)
        for z_row in ((5.22, 5.84), (5.88, 6.45)):
            _cbox(root, gx0 - 0.02, gx0 + 0.06, ya + 0.02, yb - 0.02, z_row[0], z_row[1], mats["alu_light"])
            _cbox(root, gx1 - 0.06, gx1 + 0.02, ya + 0.02, yb - 0.02, z_row[0], z_row[1], mats["alu_light"])
        # Dark underpass transverse soffit ribs visible above road lanes
        _cbox(root, gx0 + 0.25, gx1 - 0.25, ya, min(_Y_MAX, ya + 0.22), 4.76, 4.90, mats["soffit_dark"])

    # SIGNATURE YELLOW-AND-BLACK CLEARANCE HAZARD BAR across roadway span (y in [-11.8, +5.15], Z=4.84..5.20m)
    hy0, hy1 = -11.80, 5.15
    n_stripes = 40
    ds = (hy1 - hy0) / n_stripes
    _cbox(root, gx0 - 0.05, gx0 + 0.22, hy0, hy1, 4.84, 5.20, mats["haz_black"])
    for si in range(n_stripes):
        if si % 2 == 0:
            sya = hy0 + si * ds
            _cbox(root, gx0 - 0.07, gx0 + 0.02, sya, sya + ds, 4.84, 5.20, mats["haz_yellow"])

    # West Girder Fascia Signage (facing -X West, local_yaw = -pi/2 -> unmirrored left-to-right!)
    xf = gx0 - 0.06
    # 1. Center Beijing Subway [B] 地铁五道口站 13 plaque (y in [-3.8, -0.4], Z = 5.88m)
    _cbox(root, xf - 0.05, xf + 0.04, -3.75, -0.55, 5.54, 6.20, mats["sign_navy"])
    root.cylinder((xf + 0.02, -0.88, 5.87), (xf - 0.065, -0.88, 5.87), 0.36, mats["sign_white"], 20)
    root.cylinder((xf - 0.05, -0.88, 5.87), (xf - 0.075, -0.88, 5.87), 0.28, mats["sign_navy"], 18)
    root.text_3d("B", (xf - 0.082, -0.88, 5.87), 0.27, mats["sign_white"], local_yaw=-pi * 0.5, bold=True, depth=0.02)
    root.text_3d(
        "地铁五道口站",
        (xf - 0.06, -2.18, 5.95),
        0.22,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=1.85,
        bold=True,
        depth=0.022,
    )
    root.text_3d(
        "WUDAOKOU Station",
        (xf - 0.06, -2.18, 5.71),
        0.129,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=1.80,
        bold=False,
        depth=0.016,
    )
    _cbox(root, xf - 0.065, xf - 0.02, -3.66, -3.28, 5.58, 6.16, mats["haz_yellow"])
    root.text_3d("13", (xf - 0.075, -3.47, 5.87), 0.21, mats["sign_navy"], local_yaw=-pi * 0.5, bold=True, depth=0.02)

    # 2. Municipal traffic-blue directional road guide plaque on right-center girder (y in [-8.6, -5.6])
    _cbox(root, xf - 0.05, xf + 0.03, -8.55, -5.65, 5.48, 6.24, mats["sign_white"])
    _cbox(root, xf - 0.06, xf - 0.03, -8.48, -5.72, 5.53, 6.19, mats["traffic_blue"])
    root.text_3d(
        "中关村东路  学院路",
        (xf - 0.068, -7.10, 5.88),
        0.227,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=2.55,
        bold=True,
        depth=0.02,
    )

    # 3. Left-center clearance height limit 4.5m circular badge (y = +2.15, Z = 5.86m)
    root.cylinder((xf + 0.01, 2.15, 5.86), (xf - 0.06, 2.15, 5.86), 0.38, mats["limit_red"], 20)
    root.cylinder((xf - 0.04, 2.15, 5.86), (xf - 0.07, 2.15, 5.86), 0.29, mats["sign_white"], 18)
    root.text_3d("4.5m", (xf - 0.078, 2.15, 5.86), 0.172, mats["haz_black"], local_yaw=-pi * 0.5, bold=True, depth=0.018)

    # Heavy rectangular concrete portal piers grounded at Z = 0.0m (leaving y in [-12.45, +5.15] 100% clear!)
    for yp, dy_pier, has_haz in ((-38.0, 1.35, False), (-25.5, 1.35, False), (-13.20, 1.30, True), (5.78, 1.15, True)):
        ya_p = yp - 0.5 * dy_pier
        yb_p = min(_Y_MAX, yp + 0.5 * dy_pier)
        # Crosshead beam under box girder
        _cbox(root, 95.35, 111.65, ya_p - 0.12, yb_p + 0.12, 4.38, 4.88, mats["conc_mid"])
        for xp in (96.55, 110.45):
            _cbox(root, xp - 0.95, xp + 0.95, ya_p, yb_p, -0.04, 4.40, mats["conc_light"])
            _cbox(root, xp - 1.05, xp + 1.05, ya_p - 0.08, yb_p + 0.08, -0.04, 0.26, mats["conc_dark"])
            if has_haz:
                # Alternating yellow/black horizontal/chevron warning collar on roadside piers
                for hz_i in range(6):
                    za_h = 0.26 + hz_i * 0.26
                    h_mat = mats["haz_yellow"] if (hz_i % 2 == 0) else mats["haz_black"]
                    _cbox(root, xp - 0.98, xp + 0.98, ya_p - 0.03, yb_p + 0.03, za_h, za_h + 0.26, h_mat)


def _build_south_concourse_podium(root, mats):
    """Ground-level pale-grey stone & glass Wudaokou Station ticket hall & Exit B arcade."""
    # Main station under-deck concourse hall (x in [95.0, 112.0], y in [-51.5, -14.2], Z = 0.15..4.88m)
    _cbox(root, 95.20, 111.80, -51.50, -14.25, 0.15, 4.86, mats["conc_dark"])
    _cbox(root, 95.05, 95.35, -51.20, -14.40, 0.15, 4.65, mats["clear_glass"])
    for y_mull in range(-50, -14, 3):
        _cbox(root, 94.95, 95.40, y_mull - 0.14, y_mull + 0.14, 0.15, 4.75, mats["alu_mid"])

    # Projecting West Exit B Ticket-Hall Pavilion flanking SE sidewalk (x in [88.4, 95.2], y in [-25.2, -14.3])
    ex0, ex1 = 88.40, 95.20
    ey0, ey1 = -25.20, -14.35
    _cbox(root, ex0, ex1, ey0, ey1, 0.15, 4.95, mats["alu_light"])
    _cbox(root, ex0 - 0.45, ex1 + 0.10, ey0 - 0.35, ey1 + 0.35, 4.62, 5.22, mats["steel_dark"])
    # Recessed glazed Exit B doors on West (x = 88.5) & North sidewalk face (y = -14.4)
    _cbox(root, ex0 - 0.04, ex0 + 0.18, ey0 + 1.1, ey1 - 1.1, 0.15, 3.85, mats["clear_glass"])
    _cbox(root, ex0 + 0.8, ex1 - 0.6, ey1 - 0.18, ey1 + 0.04, 0.15, 3.85, mats["clear_glass"])
    for dy_d in (-22.6, -19.8, -17.0):
        _cbox(root, ex0 - 0.08, ex0 + 0.22, dy_d - 0.09, dy_d + 0.09, 0.15, 3.90, mats["steel_dark"])
    # Exit B subway fascia sign facing West (-X, local_yaw = -pi/2)
    _cbox(root, ex0 - 0.52, ex0 - 0.40, -22.2, -17.2, 4.68, 5.16, mats["sign_navy"])
    root.text_3d(
        "五道口站  B口",
        (ex0 - 0.54, -19.7, 4.92),
        0.26,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=4.2,
        bold=True,
        depth=0.025,
    )

    # Secondary southern exit wing & east arcade apron (x in [111.8, 115.2], y in [-51.5, -15.0])
    _cbox(root, 111.80, 115.20, -51.20, -15.20, 0.15, 5.10, mats["alu_light"])
    _cbox(root, 111.70, 115.45, -51.40, -15.00, 4.75, 5.25, mats["steel_dark"])


def _palette(ir):
    return {
        "roof_top": ir.mat("WDK_L_WavyRoofTop", "#b8c0c7", kind="metal", rough=0.33, metal=0.64),
        "roof_soffit": ir.mat("WDK_L_WavySoffit", "#555e67", kind="metal", rough=0.46, metal=0.44),
        "fascia_silver": ir.mat("WDK_L_FasciaSilver", "#c4cbd1", kind="metal", rough=0.30, metal=0.68),
        "alu_light": ir.mat("WDK_L_AluLight", "#aeb5bc", kind="metal", rough=0.38, metal=0.52),
        "alu_mid": ir.mat("WDK_L_AluMid", "#868e96", kind="metal", rough=0.42, metal=0.48),
        "alu_seam": ir.mat("WDK_L_AluSeam", "#41474e", kind="metal", rough=0.52, metal=0.34),
        "steel_dark": ir.mat("WDK_L_SteelDark", "#333940", kind="metal", rough=0.44, metal=0.48),
        "soffit_dark": ir.mat("WDK_L_GirderSoffit", "#383d42", kind="plain", rough=0.72, metal=0.12),
        "clear_glass": ir.mat("WDK_L_StationGlass", "#85a0ab", kind="glass", rough=0.08, metal=0.08),
        "psd_white": ir.mat("WDK_L_PSDWhite", "#d8dad8", kind="paint", rough=0.34, metal=0.10),
        "train_silver": ir.mat("WDK_L_TrainSilver", "#adb4ba", kind="metal", rough=0.30, metal=0.66),
        "train_win": ir.mat("WDK_L_TrainWindow", "#222a32", kind="plain", rough=0.22, metal=0.18),
        "conc_light": ir.mat("WDK_L_PierConcrete", "#9a9c98", kind="plain", rough=0.78, metal=0.0),
        "conc_mid": ir.mat("WDK_L_PierCap", "#828582", kind="plain", rough=0.80, metal=0.0),
        "conc_dark": ir.mat("WDK_L_ConcDark", "#54585c", kind="plain", rough=0.82, metal=0.0),
        "haz_yellow": ir.mat("WDK_L_HazYellow", "#e1b625", kind="paint", rough=0.38, metal=0.06),
        "haz_black": ir.mat("WDK_L_HazBlack", "#22252a", kind="paint", rough=0.46, metal=0.04),
        "sign_navy": ir.mat("WDK_L_SubwayNavy", "#17396a", kind="paint", rough=0.30, metal=0.10),
        "traffic_blue": ir.mat("WDK_L_TrafficBlue", "#1c4e90", kind="paint", rough=0.32, metal=0.08),
        "limit_red": ir.mat("WDK_L_LimitRed", "#bd2826", kind="paint", rough=0.32, metal=0.08),
        "sign_white": ir.mat("WDK_L_SignWhite", "#eaeae5", kind="paint", rough=0.28, metal=0.06),
        "warm_led": ir.mat("WDK_L_StationLED", "#f0e4ca", kind="plain", rough=0.30, emit=0.58),
    }


def build_landmark(ir, root):
    """The permanent station mesh terminates inside its own parcel."""
    mats = _palette(ir)
    _build_box_girder_and_portal_piers(root, mats)
    _build_glazed_gallery_and_interior(root, mats)
    _build_wavy_roof_canopy(root, mats)
    _build_south_concourse_podium(root, mats)
