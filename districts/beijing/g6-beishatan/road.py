"""G6 Jingzang Expressway Beishatan multi-level corridor for BJ03 B02 g6-beishatan.

Unified local metric ENU frame: `origin = (-7807.8, 9755.3, 0.0)`, `rotation_deg = 35.56`
(+Y = NW along G6 heading 324.44 deg, +X = NE perpendicular right, -X = SW perpendicular left).
Elevated G6 main carriageway datum is Z = 0.0 m; lower West & East service roads are at
Z = -2.60 m (sidewalks & eastern building forecourts at Z = -2.45 m; west parking apron at Z = -2.48 m).
Nominal unshifted section bounds `x in [-75.5, +107.5]` and `y in [-87.5, +207.5]`.
"""

from __future__ import annotations

import math
from random import Random
from beijing_assets.road import crack_seals, worn_tracks

# Estimated registration from QH_02_axis. Keep the western bridge edge and
# the review cameras. The fourth lane is inferred from the adjacent frames,
# NOT a measured lane count or a surveyed tie point to the northern segment.
EAST_SHIFT = 4.8


def _dashed_y(
    root,
    x: float,
    y_start: float,
    y_end: float,
    dash: float,
    gap: float,
    width: float,
    z: float,
    mat: int,
) -> None:
    """Longitudinal dashed lane marking line along +Y."""
    period = dash + gap
    y = y_start
    while y < y_end - 0.3:
        ya = y
        yb = min(y + dash, y_end)
        root.box((x, 0.5 * (ya + yb), z - 0.001), (width, yb - ya, 0.002), mat)
        y += period


def _w_beam_y(
    root,
    x_face: float,
    side_sign: float,
    y0: float,
    y1: float,
    z_low: float,
    z_high: float,
    post_step: float,
    z_ground: float,
    steel_mat: int,
    dark_mat: int,
) -> None:
    """Corrugated W-beam galvanized steel highway guardrail running along Y."""
    zc = 0.5 * (z_low + z_high)
    span = y1 - y0
    # Two formed corrugations with curled lips, block-outs and tube posts.
    profile = ((-.15, .0),(-.13, .046),(-.089,.067),(-.049,.059),
               (-.016,-.014),(.016,-.014),(.049,.059),(.089,.067),
               (.13,.046),(.15,.0))
    for (z0, dx0), (z1, dx1) in zip(profile,profile[1:]):
        p = (x_face+side_sign*dx0, y0, zc+z0)
        q = (x_face+side_sign*dx1, y0, zc+z1)
        verts = (p,(p[0],y1,p[2]), (q[0],y1,q[2]),q)
        root.quad(*(verts if side_sign>0 else verts[::-1]), steel_mat)
    n = round(span/post_step)
    for i in range(n+1):
        y = y0+span*i/n
        px = x_face-side_sign*.15
        root.cylinder((px,y,z_ground),(px,y,z_high),.067,steel_mat,8)
        root.box((x_face-side_sign*.069,y,zc),(.12,.19,.22),dark_mat)
        if -12 < y < 70:
            root.cylinder((x_face,y,zc),(x_face+side_sign*.022,y,zc),.023,steel_mat,6)


def _glare_panel(scope, paint, trim, steel, near):
    # Paired securing feet and a curved blade with a radiused upper edge.
    scope.box((0.,0.,.735),(.13,.19,.054),trim)
    if near:
        for side in (-1,1):
            scope.cylinder((side*.048,0.,.759),(side*.048,0.,.785),.014,steel,6)
    rows = ((.75,.095),(.81,.109),(1.42,.109),(1.478,.092),(1.51,.052),(1.52,.017))
    v,f = [],[]
    for i,(z, half) in enumerate(rows):
        for k,(x,d) in enumerate(((.039,-1.),(.018,0.),(.039,1.),(-.006,1.),(-.035,0.),(-.006,-1.))):
            v.append((x,half*d,z))
            if i:
                a=(i-1)*6+k
                b=(i-1)*6+(k+1)%6
                f.append((a,b,b+6,a+6))
    f.extend(((5,4,3,2,1,0), (30,31,32,33,34,35)))
    scope.mesh(v, f, paint)


def _portal(root, y, steel, dark):
    """The neighbouring survey only informs the section, not a location."""
    left, right = -11.8, EAST_SHIFT+1.10
    for x, d, z in ((left,1,.84),(right,-1,.22)):
        root.box((x,y,z+.13),(.42,.52,.26),dark)
        root.cylinder((x,y,z+.25),(x,y,6.44),.151,steel,12,r2=.118)
        for h in (z+.31,5.84,6.27):
            root.cylinder((x,y,h),(x,y,h+.09),.186,dark,12)
        prev=(x,y,6.44)
        for i in range(1,6):
            a = i*math.pi/10
            end = (x+d*.57*(1.-math.cos(a)),y,6.44+.57*math.sin(a))
            root.cylinder(prev,end,.116,steel,10)
            prev=end
    for z, inset in ((6.18,0.),(7.01,.56)):
        root.cylinder((left+inset,y,z),(right-inset,y,z),.096,steel,10)
    for i in range(21):
        x=left+.78+(right-left-1.56)*i/20.
        root.cylinder((x,y,6.18),(x,y,7.01),.047,steel,8)
    root.box((-.92,y-.11,6.18),(.47,.39,.24),dark)
    root.box((-.92,y-.32,6.18),(.32,.034,.15),steel)


def _jersey_parapet_segment_y(
    root,
    ya: float,
    yb: float,
    side: int,
    parapet_mat: int,
) -> None:
    """Extruded 5-vertex sloped New-Jersey concrete highway parapet along [ya, yb].

    side = -1: Left/SW outer parapet (x in [-12.00, -11.35], Z in [0.0, 0.84]).
    side = +1: Right/NE outer parapet (x in [+13.80, +14.50], Z in [0.0, 0.84]).
    """
    if side < 0:
        prof = (
            (-12.00, 0.00),
            (-11.35, 0.00),
            (-11.43, 0.18),
            (-11.64, 0.84),
            (-12.00, 0.84),
        )
    else:
        prof = (
            (13.80, 0.00),
            (14.50, 0.00),
            (14.50, 0.84),
            (14.12, 0.84),
            (13.88, 0.18),
        )
    n = len(prof)
    verts = [(px, ya, pz) for px, pz in prof] + [(px, yb, pz) for px, pz in prof]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    root.mesh(verts, faces, parapet_mat)


def _median_twin_lamp(
    root,
    x: float,
    y: float,
    z_base: float,
    pole_mat: int,
    base_mat: int,
    lens_mat: int,
) -> None:
    """Slender tapered twin-arm highway steel light pole (Z = 0.22..11.8 m, 3.6 m arm reach)."""
    root.cylinder((x, y, z_base), (x, y, z_base + 0.12), 0.24, base_mat, 10)
    root.cylinder((x, y, z_base + 0.12), (x, y, z_base + 1.15), 0.185, base_mat, 10, r2=0.152)
    root.cylinder((x, y, z_base + 1.15), (x, y, 10.45), 0.148, pole_mat, 10, r2=0.080)
    root.cylinder((x, y, 10.45), (x, y, 10.75), 0.082, pole_mat, 8, r2=0.064)

    for side in (-1.0, 1.0):
        p0 = (x + side * 0.05, y, 10.28)
        p1 = (x + side * 1.25, y, 11.15)
        p2 = (x + side * 2.55, y, 11.62)
        p3 = (x + side * 3.42, y, 11.78)
        root.beam(p0, p1, 0.082, 0.090, pole_mat)
        root.beam(p1, p2, 0.072, 0.078, pole_mat)
        root.beam(p2, p3, 0.062, 0.068, pole_mat)
        root.beam((x + side * 0.06, y, 9.55), p1, 0.045, 0.050, pole_mat)

        lx = x + side * 3.65
        root.box((lx, y, 11.80), (0.82, 0.34, 0.11), base_mat)
        root.box((lx + side * 0.04, y, 11.735), (0.62, 0.26, 0.026), lens_mat)


def _sign_border_south(
    root,
    xc: float,
    y_face: float,
    zc: float,
    width: float,
    height: float,
    inset: float,
    stroke: float,
    white_mat: int,
) -> None:
    """White border frame on a -Y facing signboard (viewed looking +Y)."""
    yf = y_face - 0.008
    w_in = width - 2.0 * inset
    h_in = height - 2.0 * inset
    root.box((xc, yf, zc + 0.5 * (h_in - stroke)), (w_in, 0.016, stroke), white_mat)
    root.box((xc, yf, zc - 0.5 * (h_in - stroke)), (w_in, 0.016, stroke), white_mat)
    root.box((xc + 0.5 * (w_in - stroke), yf, zc), (stroke, 0.016, h_in), white_mat)
    root.box((xc - 0.5 * (w_in - stroke), yf, zc), (stroke, 0.016, h_in), white_mat)


def build_road(ir, root) -> None:
    """Build the multi-level G6 Expressway Beishatan embankment, service roads, and streetscape."""
    rng = Random(20260401)
    base = root
    east = base.child((EAST_SHIFT,0.,0.))

    # --- Materials ---
    sub_ground = ir.mat("G6B_R_SubDatum", "#575550", kind="concrete", rough=0.90)
    asphalt_hwy = ir.mat("G6B_R_AsphaltHwy", "#4a4e54", kind="asphalt", rough=0.80)
    asphalt_srv = ir.mat("G6B_R_AsphaltSrv", "#42464c", kind="asphalt", rough=0.83)
    asphalt_dark = ir.mat("G6B_R_AsphaltDark", "#3c4046", kind="asphalt", rough=0.85)
    asphalt_light = ir.mat("G6B_R_AsphaltLight", "#555960", kind="asphalt", rough=0.86)
    asphalt_polish = ir.mat("G6B_R_AsphaltPolish", "#40444a", kind="asphalt", rough=0.68)
    asphalt_lot = ir.mat("G6B_R_ParkingApron", "#52555a", kind="asphalt", rough=0.86)
    tar_seam = ir.mat("G6B_R_TarSeam", "#25282c", kind="asphalt", rough=0.62)

    paint_white = ir.mat("G6B_R_WhiteLine", "#dfdcd2", kind="paint", rough=0.45)
    paint_yellow = ir.mat("G6B_R_AmberLine", "#de9836", kind="paint", rough=0.45)

    parapet_conc = ir.mat("G6B_R_ParapetConc", "#8d9093", kind="concrete", rough=0.76)
    retain_conc = ir.mat("G6B_R_RetainWall", "#838689", kind="concrete", rough=0.80)
    retain_stain = ir.mat("G6B_R_RetainStain", "#696c6f", kind="concrete", rough=0.86)
    median_conc = ir.mat("G6B_R_MedianConc", "#888a86", kind="concrete", rough=0.78)

    kerb_a = ir.mat("G6B_R_KerbA", "#8e8c86", kind="stone", rough=0.68)
    kerb_b = ir.mat("G6B_R_KerbB", "#817f79", kind="stone", rough=0.72)
    pavers = (
        ir.mat("G6B_R_Paver0", "#97948e", kind="stone", rough=0.76),
        ir.mat("G6B_R_Paver1", "#8d8a84", kind="stone", rough=0.78),
        ir.mat("G6B_R_Paver2", "#a09c95", kind="stone", rough=0.74),
    )
    forecourt_stone = ir.mat("G6B_R_EastForecourt", "#8e8c86", kind="stone", rough=0.78)
    tactile_yellow = ir.mat("G6B_R_TactileYellow", "#c3993a", kind="stone", rough=0.65)

    galv_steel = ir.mat("G6B_R_GalvSteel", "#969da3", kind="metal", rough=0.42, metal=0.62)
    galv_dark = ir.mat("G6B_R_GalvDark", "#525960", kind="metal", rough=0.48, metal=0.56)
    rail_charcoal = ir.mat("G6B_R_ParapetRail", "#484e55", kind="metal", rough=0.40, metal=0.58)
    glare_green = ir.mat("G6B_R_GlareGreen", "#1e6b4b", kind="paint", rough=0.46, metal=0.06)

    lamp_pole = ir.mat("G6B_R_LampPole", "#8e969d", kind="metal", rough=0.38, metal=0.64)
    lamp_base = ir.mat("G6B_R_LampBase", "#464d54", kind="metal", rough=0.46, metal=0.55)
    lamp_lens = ir.mat("G6B_R_LampLens", "#e7eef3", kind="glass", rough=0.16, emit=0.12)

    util_pole = ir.mat("G6B_R_UtilPole", "#7d7b75", kind="concrete", rough=0.82)
    cable_black = ir.mat("G6B_R_PowerCable", "#222529", kind="metal", rough=0.55, metal=0.35)
    wall_white = ir.mat("G6B_R_WallWhite", "#dbd8cf", kind="concrete", rough=0.74)
    wall_green = ir.mat("G6B_R_WallGreen", "#2e5c42", kind="paint", rough=0.44, metal=0.18)
    poster_red = ir.mat("G6B_R_PosterRed", "#b3352c", kind="paint", rough=0.42)
    poster_blue = ir.mat("G6B_R_PosterBlue", "#2d679c", kind="paint", rough=0.42)
    poster_cream = ir.mat("G6B_R_PosterCream", "#ece6d8", kind="paint", rough=0.44)
    poster_gold = ir.mat("G6B_R_PosterGold", "#d9a238", kind="paint", rough=0.40)

    sign_blue = ir.mat("G6B_R_SignBlue", "#1d4e8f", kind="paint", rough=0.34, metal=0.12)
    sign_white = ir.mat("G6B_R_SignWhite", "#eeece6", kind="paint", rough=0.30, metal=0.06)
    sign_back = ir.mat("G6B_R_SignBack", "#7c838a", kind="metal", rough=0.44, metal=0.60)

    cast_iron = ir.mat("G6B_R_CastIron", "#36393d", kind="metal", rough=0.56, metal=0.65)
    drain_slot = ir.mat("G6B_R_DrainSlot", "#1b1d20", kind="concrete", rough=0.92)

    # =========================================================================
    # 0. CONTINUOUS UNDERLYING SUB-DATUM SLAB (Z = -2.75 m top, thickness 0.30 m)
    # =========================================================================
    x_sub_edges = (-75.5, -35.0, 0.0, 35.0, 72.0, 107.5)
    y_sub_edges = (-87.5, -28.5, 30.5, 89.5, 148.5, 207.5)
    for xa, xb in zip(x_sub_edges[:-1], x_sub_edges[1:]):
        for ya, yb in zip(y_sub_edges[:-1], y_sub_edges[1:]):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), -2.90), (xb - xa, yb - ya, 0.30), sub_ground)

    # =========================================================================
    # 1. ELEVATED G6 MAIN EXPRESSWAY EMBANKMENT & DECK (x in [-12.0, +14.5], Z = 0.0 m)
    # =========================================================================
    y0_hwy, y1_hwy = -86.0, 206.0
    hwy_len = y1_hwy - y0_hwy
    hwy_ym = 0.5 * (y0_hwy + y1_hwy)

    # Solid structural embankment core (x in [-11.96, +14.46], Z in [-2.68, -0.06])
    root.box((1.25+EAST_SHIFT*.5, hwy_ym, -1.37), (26.42+EAST_SHIFT, hwy_len, 2.62), retain_conc)

    # Segmented elevated highway asphalt carriageway panels (top strictly at Z = 0.0 m)
    n_hwy_seg = 12
    dy_hwy = hwy_len / n_hwy_seg
    for i in range(n_hwy_seg):
        ya = y0_hwy + i * dy_hwy
        ym = ya + 0.5 * dy_hwy
        # Left inbound deck extends as far as the shifted median
        root.box((-5.50+EAST_SHIFT*.5, ym, -0.03), (11.90+EAST_SHIFT, dy_hwy, 0.06), asphalt_hwy)
        # Right (NE) Outbound NW-bound carriageway (x in [+1.75, +13.85])
        east.box((7.80, ym, -0.03), (12.10, dy_hwy, 0.06), asphalt_hwy)

    # Tonal highway asphalt repair patches & longitudinal paver seams
    hwy_patches = (
        (-9.1, -38.0, 3.3, 18.0, asphalt_dark),
        (-.75, 14.0, 3.4, 21.0, asphalt_dark),
        (3.1, 46.0, 3.2, 19.5, asphalt_dark),
        (-9.0, 82.0, 3.4, 24.0, asphalt_light),
        (-5.5, 134.0, 3.4, 22.0, asphalt_dark),
        (3.9, 9.0, 3.3, 20.0, asphalt_dark),
        (7.5, 58.0, 3.4, 25.0, asphalt_light),
        (11.1, 104.0, 3.3, 22.0, asphalt_dark),
        (3.9, 156.0, 3.4, 24.0, asphalt_light),
    )
    for px, py, pw, pl, pmat in hwy_patches:
        target = east if px >= 3.9 else root
        target.box((px, py, 0.0007), (pw, pl, 0.0014), pmat)

    for x_joint in (-6.9, -2.85, 1.15, 5.7+EAST_SHIFT, 9.3+EAST_SHIFT):
        for k in range(13):
            jy = -74.0 + k * 22.0
            if rng.random() < 0.75:
                root.box((x_joint + 0.12, jy, 0.0009), (0.032, 19.8, 0.0014), asphalt_dark)

    wear = root.child((0.,0.,.00065), math.pi*.5)
    worn_tracks(wear, -78., 197., (8.92,4.85,.82,-3.1,-8.7,-12.3,-15.9),
                asphalt_polish, seed=60402)
    crack_seals(root, ((-6.2,4.,-5.46,21.),(-3.8,12.,-4.15,26.),
                       (1.35,9.,.85,17.),(-7.4,29.,-3.7,29.4),
                       (4.2,22.,4.52,37.)),tar_seam,seed=4104)

    # Main expressway white lane markings (4.0 m dash / 6.0 m gap + solid edge lines)
    for x_dash in (-6.9, -2.85, 1.15, 5.7+EAST_SHIFT, 9.3+EAST_SHIFT):
        _dashed_y(root, x_dash, -84.0, 204.0, 4.0, 6.0, 0.15, 0.0044, paint_white)
    for x_edge in (-10.9, .1+EAST_SHIFT, 2.1+EAST_SHIFT, 12.9+EAST_SHIFT):
        root.box((x_edge, hwy_ym, 0.0034), (0.18, hwy_len - 2.0, 0.0020), paint_white)

    # Flush cast-iron deck drainage scupper grates along inner parapet shoulders
    for sy_g in range(-72, 200, 18):
        for gx in (-11.16, 13.56+EAST_SHIFT):
            root.box((gx, float(sy_g), 0.002), (0.34, 0.68, 0.004), drain_slot)
            for b in range(7):
                root.box((gx, sy_g - 0.24 + b * 0.08, 0.006), (0.30, 0.028, 0.005), cast_iron)

    # =========================================================================
    # 2. SIGNATURE 1 — CENTRAL MEDIAN, W-BEAM RAILS & 1.60 M GREEN ANTI-GLARE PADDLES
    # =========================================================================
    # Raised concrete median curb: x in [+0.45, +1.75], Z = 0.0..0.22 m (6.0 m blocks)
    root = east
    n_med = 48
    med_dy = (205.0 - (-85.0)) / n_med
    for i in range(n_med):
        ya = -85.0 + i * med_dy + 0.015
        yb = ya + med_dy - 0.030
        ym = 0.5 * (ya + yb)
        root.box((1.10, ym, 0.11), (1.30, yb - ya, 0.22), median_conc if i % 2 == 0 else kerb_a)

    # Double-sided corrugated W-beam steel highway guardrails (x = +0.58 & +1.62, Z = 0.44..0.74 m, posts @ 2.0 m)
    _w_beam_y(root, 0.58, -1.0, -84.5, 204.5, 0.44, 0.74, 2.0, 0.22, galv_steel, galv_dark)
    _w_beam_y(root, 1.62, 1.0, -84.5, 204.5, 0.44, 0.74, 2.0, 0.22, galv_steel, galv_dark)

    # Continuous center mounting steel spine along x = +1.10 (Z = 0.65..0.71 m)
    for a,b in zip((-84.5,-54.8,-11.8,32.2,76.2,120.2,142.25,164.2,198.47,202.2),
                   (-55.2,-12.2,31.8,75.8,119.8,141.75,163.8,197.53,201.8,204.5)):
        root.box((1.10, .5*(a+b), 0.68), (0.14, b-a, 0.06), galv_dark)

    # Cross ties between the tube posts physically support the glare spine.
    for i in range(round(289./2.)+1):
        y = -84.5+289.*i/round(289./2.)
        root.box((1.10,y,.635),(.79,.086,.065),galv_dark)

    # Closely spaced dark-green anti-glare paddles (#1e6b4b) every 1.60 m along x = +1.10 (Z = 0.68..1.52 m)
    lamp_ys = (-55.0, -12.0, 32.0, 76.0, 120.0, 164.0, 202.0)
    paddle_yaw = math.radians(18.0)
    py_pad = -84.0
    while py_pad <= 204.001:
        if not any(abs(py_pad - ly) < 0.55 for ly in lamp_ys):
            if abs(py_pad-142.) > .48 and abs(py_pad-198.) > .65:
                panel = root.child((1.10,py_pad,0.),paddle_yaw)
                _glare_panel(panel, glare_green, galv_dark, galv_steel, -14 < py_pad < 72)
        py_pad += 1.60

    # =========================================================================
    # 3. OUTER NEW-JERSEY PARAPETS (Z = 0..0.84 m), STEEL RAILS & RETAINING WALLS (Z = -2.60..0 m)
    # =========================================================================
    root = base
    n_par = 48
    par_dy = hwy_len / n_par
    for i in range(n_par):
        ya = y0_hwy + i * par_dy
        yb = ya + par_dy - 0.035
        ym = 0.5 * (ya + yb)
        seg_l = yb - ya

        # Sloped New-Jersey concrete parapet walls on Left (-1) & Right (+1)
        _jersey_parapet_segment_y(root, ya, yb, -1, parapet_conc)
        _jersey_parapet_segment_y(east, ya, yb, 1, parapet_conc)

        # Paneled vertical concrete retaining walls dropping from Z = 0.0 m down to Z = -2.60 m
        # Left outer retaining face at x = -12.00; Right outer retaining face at x = +14.50
        root.box((-11.98, ym, -0.02), (0.14, seg_l + 0.02, 0.10), parapet_conc)
        east.box((14.48, ym, -0.02), (0.14, seg_l + 0.02, 0.10), parapet_conc)
        root.box((-11.96, ym, -1.33), (0.10, seg_l - 0.14, 2.54), retain_conc)
        east.box((14.46, ym, -1.33), (0.10, seg_l - 0.14, 2.54), retain_conc)
        # Vertical expansion-joint pilasters & lower splash toe plinth
        root.box((-11.97, ya + 0.08, -1.30), (0.13, 0.18, 2.60), parapet_conc)
        east.box((14.47, ya + 0.08, -1.30), (0.13, 0.18, 2.60), parapet_conc)
        root.box((-12.00, ym, -2.47), (0.16, seg_l + 0.03, 0.26), kerb_b)
        east.box((14.50, ym, -2.47), (0.16, seg_l + 0.03, 0.26), kerb_b)
        # Subtle rain-drip stain streaks below parapet expansion joints
        if i % 2 == 0:
            root.box((-12.015, ya + 0.02, -0.95), (0.015, 0.22, 1.75), retain_stain)
            east.box((14.515, ya + 0.02, -0.95), (0.015, 0.22, 1.75), retain_stain)

    # Continuous dark-grey steel box-tube top handrails (Z = 0.84..1.08 m, posts every 2.5 m)
    for x_rail in (-11.82, 14.32+EAST_SHIFT):
        root.box((x_rail, hwy_ym, 1.045), (0.085, hwy_len, 0.068), rail_charcoal)
        root.box((x_rail, hwy_ym, 0.940), (0.045, hwy_len, 0.036), rail_charcoal)
        n_rp = int(round(hwy_len / 2.5))
        for k in range(n_rp + 1):
            ry = y0_hwy + hwy_len * (k / n_rp)
            root.box((x_rail, ry, 0.855), (0.15, 0.15, 0.03), galv_dark)
            root.box((x_rail, ry, 0.955), (0.072, 0.072, 0.22), rail_charcoal)

    # =========================================================================
    # 4. SIGNATURE 2 — LOWER WEST SERVICE ROAD, BUS LANE, POLES, FENCE & PARKING
    # =========================================================================
    # West Service Road asphalt (x in [-28.5, -12.0], y in [-86.5, +206.5], top Z = -2.60 m)
    for i in range(n_hwy_seg):
        ya = -86.5 + i * ((206.5 - (-86.5)) / n_hwy_seg)
        dy_s = (206.5 - (-86.5)) / n_hwy_seg
        root.box((-20.25, ya + 0.5 * dy_s, -2.64), (16.50, dy_s, 0.08), asphalt_srv)

    # Dedicated bus lane (centered x = -15.5): solid yellow bus-lane line @ x = -17.45 + white lane lines
    root.box((-12.45, hwy_ym, -2.5966), (0.15, hwy_len, 0.0020), paint_white)
    root.box((-17.45, hwy_ym, -2.5966), (0.18, hwy_len, 0.0020), paint_yellow)
    _dashed_y(root, -22.80, -84.0, 204.0, 3.6, 5.4, 0.15, -2.5956, paint_white)
    root.box((-28.18, hwy_ym, -2.5966), (0.15, hwy_len, 0.0020), paint_white)
    for wy_patch in (-28.0, 24.0, 74.0, 136.0):
        root.box((-15.5, wy_patch, -2.599), (3.3, 18.0, 0.0016), asphalt_dark)

    # West sidewalk (x in [-34.5, -28.5], Z = -2.45 m) + inner tree verge (x in [-37.8, -34.5], Z = -2.45 m)
    for i in range(n_hwy_seg):
        dy_s = (206.5 - (-86.5)) / n_hwy_seg
        ym = -86.5 + (i + 0.5) * dy_s
        root.box((-31.50, ym, -2.525), (6.00, dy_s, 0.150), pavers[i % 3])
        root.box((-36.15, ym, -2.525), (3.30, dy_s, 0.150), pavers[(i + 1) % 3])
    for k in range(145):
        ky = -85.0 + k * 2.0
        km = kerb_a if k % 2 == 0 else kerb_b
        root.box((-28.62, ky, -2.524), (0.24, 1.97, 0.152), km)
        if k % 10 == 3:
            root.box((-28.30, ky, -2.597), (0.36, 0.72, 0.005), cast_iron)
    # Yellow tactile blind-path on West sidewalk (x = -30.85, clear of x = -29.8 trees & x = -31.8 hedge)
    root.box((-30.85, hwy_ym, -2.447), (0.38, hwy_len, 0.004), tactile_yellow)

    # Utility poles along West sidewalk (x = -29.4, every 40 m midway between y = 6 mod 10 poplars, top Z = +5.8 m)
    pole_ys = (-81.0, -59.0, -19.0, 21.0, 61.0, 101.0, 141.0, 181.0, 203.0)
    wire_xs = (-29.95, -29.58, -29.22, -28.85)
    for idx, uy in enumerate(pole_ys):
        root.cylinder((-29.40, uy, -2.45), (-29.40, uy, 5.82), 0.165, util_pole, 10, r2=0.105)
        # Double galvanized steel cross-arms & ceramic insulator pins
        for z_arm in (5.05, 5.58):
            root.box((-29.40, uy, z_arm), (1.36, 0.08, 0.09), galv_dark)
            root.beam((-29.40, uy, z_arm - 0.36), (-28.92, uy, z_arm), 0.035, 0.035, galv_dark)
            root.beam((-29.40, uy, z_arm - 0.36), (-29.88, uy, z_arm), 0.035, 0.035, galv_dark)
            for wx in wire_xs:
                root.cylinder((wx, uy, z_arm + 0.04), (wx, uy, z_arm + 0.15), 0.035, wall_white, 8)
        if idx in (3, 6):
            # Pole-mounted distribution box / transformer housing
            root.box((-29.40, uy - 0.28, 3.35), (0.52, 0.44, 0.72), galv_steel)

    # Black overhead sagging power & telecom cables linking utility poles
    for ya_p, yb_p in zip(pole_ys[:-1], pole_ys[1:]):
        for wx in wire_xs:
            for z_wire, sag in ((5.70, 0.38), (5.16, 0.34)):
                n_sag = 4
                for s_i in range(n_sag):
                    t0, t1 = s_i / n_sag, (s_i + 1) / n_sag
                    yy0 = ya_p + (yb_p - ya_p) * t0
                    yy1 = ya_p + (yb_p - ya_p) * t1
                    zz0 = z_wire - 4.0 * sag * t0 * (1.0 - t0)
                    zz1 = z_wire - 4.0 * sag * t1 * (1.0 - t1)
                    root.beam((wx, yy0, zz0), (wx, yy1, zz1), 0.022, 0.022, cable_black)
        # Lower bundled telecom fiber cable
        root.beam((-29.32, ya_p, 3.95), (-29.32, yb_p, 3.95), 0.032, 0.032, cable_black)

    # Low white/green paneled compound perimeter fence (x = -33.8, Z = -2.45..-0.55 m) with poster panels
    poster_mats = (poster_red, poster_blue, poster_gold)
    n_fence = 68
    f_dy = hwy_len / n_fence
    for i in range(n_fence):
        ya = y0_hwy + i * f_dy
        yb = ya + f_dy
        ym = 0.5 * (ya + yb)
        # White masonry plinth (Z = -2.45..-1.92 m) & square pier with green cap (Z = -2.45..-0.52 m)
        root.box((-33.80, ym, -2.185), (0.26, f_dy, 0.53), wall_white)
        root.box((-33.80, ya, -1.50), (0.36, 0.36, 1.90), wall_white)
        root.box((-33.80, ya, -0.52), (0.42, 0.42, 0.07), wall_green)
        if i % 3 == 1:
            # Community propaganda display lightbox / poster bay facing +X
            root.box((-33.80, ym, -1.24), (0.16, f_dy - 0.38, 1.32), wall_white)
            root.box((-33.80, ym, -0.55), (0.34, f_dy - 0.26, 0.08), wall_green)
            root.box((-33.70, ym, -1.24), (0.03, f_dy - 0.56, 1.10), poster_cream)
            p_acc = poster_mats[(i // 3) % len(poster_mats)]
            root.box((-33.68, ym - 0.55, -1.04), (0.02, (f_dy - 0.8) * 0.46, 0.62), p_acc)
            root.box((-33.68, ym + 0.65, -1.46), (0.02, (f_dy - 0.8) * 0.42, 0.24), p_acc)
        else:
            # Green decorative metal grille panel (top/bottom rails + vertical pickets)
            root.box((-33.80, ym, -0.64), (0.07, f_dy - 0.34, 0.06), wall_green)
            root.box((-33.80, ym, -1.86), (0.07, f_dy - 0.34, 0.06), wall_green)
            for p_k in range(1, 10):
                py_k = ya + 0.18 + (f_dy - 0.36) * (p_k / 10.0)
                root.box((-33.80, py_k, -1.25), (0.035, 0.035, 1.18), wall_green)

    # West surface parking apron (x in [-75.0, -37.8], y in [-86.5, +206.5], top Z = -2.48 m)
    for xa_p, xb_p in ((-75.0, -56.4), (-56.4, -37.8)):
        for i in range(6):
            dy_p = (206.5 - (-86.5)) / 6.0
            ym = -86.5 + (i + 0.5) * dy_p
            root.box((0.5 * (xa_p + xb_p), ym, -2.59), (xb_p - xa_p, dy_p, 0.22), asphalt_lot)
    # Crisp white parking stall lines along the east & mid parking aisles (matching scene.py cars @ x = -42.5)
    for py_stall in range(-60, 185, 3):
        root.box((-42.6, float(py_stall), -2.477), (5.4, 0.11, 0.004), paint_white)
        root.box((-60.0, float(py_stall), -2.477), (5.4, 0.11, 0.004), paint_white)

    # =========================================================================
    # 5. LOWER EAST SERVICE ROAD (Z = -2.60 m) & EASTERN FORECOURT APRON (Z = -2.45 m)
    # =========================================================================
    root = east
    # East Service Road asphalt (x in [+14.5, +29.5], y in [-86.5, +206.5], top Z = -2.60 m)
    for i in range(n_hwy_seg):
        dy_s = (206.5 - (-86.5)) / n_hwy_seg
        ym = -86.5 + (i + 0.5) * dy_s
        root.box((22.00, ym, -2.64), (15.00, dy_s, 0.08), asphalt_srv)

    root.box((15.05, hwy_ym, -2.5966), (0.15, hwy_len, 0.0020), paint_white)
    _dashed_y(root, 19.50, -84.0, 204.0, 3.6, 5.4, 0.15, -2.5956, paint_white)
    _dashed_y(root, 24.30, -84.0, 204.0, 3.6, 5.4, 0.15, -2.5956, paint_white)
    root.box((29.15, hwy_ym, -2.5966), (0.15, hwy_len, 0.0020), paint_white)

    # East granite curb, tiled sidewalk & building forecourt apron (x in [+29.5, +107.0], top Z = -2.45 m)
    for k in range(145):
        ky = -85.0 + k * 2.0
        root.box((29.62, ky, -2.524), (0.24, 1.97, 0.152), kerb_a if k % 2 == 0 else kerb_b)
        if k % 10 == 6:
            root.box((29.30, ky, -2.597), (0.36, 0.72, 0.005), cast_iron)

    for i in range(n_hwy_seg):
        dy_s = (206.5 - (-86.5)) / n_hwy_seg
        ym = -86.5 + (i + 0.5) * dy_s
        # Sidewalk promenade strip (x in [+29.5, +37.5])
        # The lot slab already provides the rest of this sidewalk and forecourt.
        root.box((29.91, ym, -2.575), (.34, dy_s, .250), pavers[i%3])
    root.box((30.55, hwy_ym, -2.447), (.28, hwy_len, .004), tactile_yellow)

    # =========================================================================
    # 6. HIGHWAY MEDIAN LIGHTING & BLUE ROADSIDE SIGN ("北沙滩 / 清华东路")
    # =========================================================================
    for ly in lamp_ys:
        _median_twin_lamp(root, 1.10, ly, 0.22, lamp_pole, lamp_base, lamp_lens)

    # Blue highway exit/direction sign on right parapet shoulder (x = +14.1, y = +68.0, Z = 1.1..3.4 m)
    # Facing -Y (local_yaw = 0.0) so it reads cleanly left-to-right (+X) from both Main & Offset views!
    sx_c, sy_c = 14.10, 68.00
    # Widened concrete mounting blister on right parapet + twin galvanized steel posts
    root.box((14.28, sy_c + 0.14, 0.43), (1.45, 0.72, 0.86), parapet_conc)
    for px_post in (sx_c - 0.74, sx_c + 0.74):
        if px_post > 13.75:
            root.cylinder((px_post, sy_c + 0.14, 0.84), (px_post, sy_c + 0.14, 3.44), 0.088, galv_steel, 12)
        else:
            # Inner post cantilevers cleanly from a steel bracket off the parapet top (zero shoulder obstruction)
            root.beam((13.95, sy_c + 0.14, 0.90), (px_post, sy_c + 0.14, 1.22), 0.10, 0.10, galv_dark)
            root.cylinder((px_post, sy_c + 0.14, 1.18), (px_post, sy_c + 0.14, 3.44), 0.085, galv_steel, 12)
    for z_ch in (1.42, 2.25, 3.08):
        root.box((sx_c, sy_c + 0.06, z_ch), (2.42, 0.06, 0.08), galv_dark)

    # Sign panel (width 2.52 m, height 2.22 m, Z in [1.14, 3.36])
    sw, sh, sz_c = 2.52, 2.22, 2.25
    root.box((sx_c, sy_c + 0.01, sz_c), (sw, 0.05, sh), sign_back)
    root.box((sx_c, sy_c - 0.025, sz_c), (sw - 0.02, 0.026, sh - 0.02), sign_blue)
    yf_sign = sy_c - 0.038
    _sign_border_south(root, sx_c, yf_sign, sz_c, sw - 0.02, sh - 0.02, 0.075, 0.052, sign_white)
    # Horizontal divider separating destinations from exit distance footer
    root.box((sx_c, yf_sign - 0.008, 1.72), (sw - 0.28, 0.016, 0.036), sign_white)
    # Up-right (+X, +Z) exit directional arrow on right side of footer
    af_y = yf_sign - 0.010
    root.quad(
        (sx_c + 0.62, af_y, 1.30),
        (sx_c + 0.72, af_y, 1.30),
        (sx_c + 0.98, af_y, 1.56),
        (sx_c + 0.88, af_y, 1.56),
        sign_white,
    )
    root.poly3d(
        ((sx_c + 1.04, af_y, 1.62), (sx_c + 0.76, af_y, 1.60), (sx_c + 1.02, af_y, 1.35)),
        sign_white,
    )
    # 3D Chinese labels facing -Y (local_yaw = 0.0)
    root.text_3d("北沙滩", (sx_c, yf_sign + 0.002, 2.84), 0.39, sign_white, local_yaw=0.0, max_width=2.05, depth=0.024)
    root.text_3d("清华东路", (sx_c, yf_sign + 0.002, 2.18), 0.34, sign_white, local_yaw=0.0, max_width=2.18, depth=0.024)
    root.text_3d("出口 500m", (sx_c - 0.26, yf_sign + 0.002, 1.44), 0.24, sign_white, local_yaw=0.0, max_width=1.55, depth=0.022)

    # Retain the distant implied crossing, with an open gantry upstream.
    # The gantry is not brought near the registered view: the close-up is
    # from a neighbouring span, and does not establish the camera distance.
    root = base
    _portal(root, 142., galv_steel, galv_dark)
    root.box((3.4,198.,5.53),(68.,4.6,1.08),parapet_conc)
    for y in (195.75,200.25):
        root.box((3.4,y,6.22),(68.,.21,.36),retain_conc)
        root.box((3.4,y,6.93),(68.,.065,.082),galv_steel)
        for k in range(53):
            root.box((-30.4+k*1.30,y,6.64),(.053,.055,.58),galv_dark)
    for x in (-29.6,-11.8,5.9,19.1,35.1):
        z0 = -2.45 if x < -12. or x > 20. else 0.
        root.cylinder((x,198.,z0),(x,198.,4.52),.42,retain_conc,12)
        root.cylinder((x,198.,4.52),(x,198.,5.04),.42,retain_conc,12,r2=.89)


build = build_road
