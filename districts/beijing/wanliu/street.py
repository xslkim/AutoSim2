"""Bagou Road (WL_01) & Wanliu Middle Road (WL_02) street decks, bike fence & hairpin median.

Strict coordinate & tile-edge compliance (origin = (-14298.1, 6932.9, 0.0)):
  - North tile edge 7000.0 is at y_local = +67.1m; all vertices stay strictly at y_local <= +59.5m
    and x_local in [-124.5, +234.0], y_local in [-434.0, +59.5].
  - Zone 1 (Bagou Rd, WL_01_axis & WL_01_facade): rotated -2.43 deg around (0, 0, 0).
  - Zone 2 (Wanliu Middle Rd, WL_02_axis & WL_02_facade): child scope at (111.7, -358.5, 0.0),
    rotated -7.43 deg so +Y_wl2 aligns with heading 7.43 deg NNE.
"""
from math import cos, pi, radians, sin


def _double_arch_bike_fence(scope, u0, u1, v, z0, rail_mat, post_mat, step=2.85):
    """White tubular double-arch wire-mesh non-motorized bicycle parking fence (WL_01_facade!)."""
    span = u1 - u0
    if span < 0.8:
        return
    n = max(1, round(span / step))
    du = span / n
    for k in range(n + 1):
        uk = u0 + k * du
        scope.box((uk, v, z0 + 0.025), (0.11, 0.11, 0.05), post_mat)
        scope.box((uk, v, z0 + 0.54), (0.048, 0.048, 1.04), rail_mat)
        scope.box((uk, v, z0 + 1.07), (0.062, 0.062, 0.03), rail_mat)
    for k in range(n):
        ua = u0 + k * du
        ub = ua + du
        um = 0.5 * (ua + ub)
        # Horizontal tie bars (bottom, mid-grid, upper arch shoulder)
        for hz, th in ((0.12, 0.024), (0.48, 0.018), (0.84, 0.024)):
            scope.box((um, v, z0 + hz), (du - 0.04, 0.022, th), rail_mat)
        # Individual rounded arch-top picket loops every ~0.23m
        loops = max(5, round((du - 0.08) / 0.235))
        lu = (du - 0.08) / loops
        r_a = 0.5 * (lu - 0.035)
        for i in range(loops):
            uc = ua + 0.04 + (i + 0.5) * lu
            for s in (-1, 1):
                scope.box((uc + s * r_a, v, z0 + 0.49), (0.015, 0.015, 0.74), rail_mat)
            # 4-segment arch crown rising to Z = z0 + 0.99m
            if abs(um) < 38.0:
                pts = [
                    (uc - r_a, v, z0 + 0.86),
                    (uc - 0.62 * r_a, v, z0 + 0.955),
                    (uc, v, z0 + 0.99),
                    (uc + 0.62 * r_a, v, z0 + 0.955),
                    (uc + r_a, v, z0 + 0.86),
                ]
                for p0, p1 in zip(pts, pts[1:]):
                    scope.beam(p0, p1, 0.015, 0.015, rail_mat)
            else:
                scope.box((uc, v, z0 + 0.96), (2.0 * r_a, 0.015, 0.018), rail_mat)


def _civic_fence_banner(scope, uc, v, z0, w, h, bg_mat, border_mat, accent_mat, text=None, txt_mat=None):
    """Public-service civic banner mounted on the street side of the Bagou Rd bike fence."""
    scope.box((uc, v + 0.022, z0 + 0.52), (w, 0.018, h), border_mat)
    scope.box((uc, v + 0.028, z0 + 0.52), (w - 0.08, 0.014, h - 0.08), bg_mat)
    scope.box((uc - w * 0.28, v + 0.034, z0 + 0.52), (w * 0.34, 0.012, h - 0.16), accent_mat)
    if text and txt_mat is not None:
        # Front face points +V_wl1 (North, toward road & Mall/Main cameras) -> local_yaw = pi!
        scope.text_3d(text, (uc + w * 0.15, v + 0.036, z0 + 0.55), 0.16, txt_mat,
                      local_yaw=pi, max_width=w * 0.52, depth=0.012)


def _cantilever_sign_gantry(scope, u_pole, v_pole, z0, steel_mat, panel_mat, dark_mat):
    """Silver cantilevered directional traffic-sign gantry pole & panel back (WL_01_facade top-right!)."""
    # Flange base & tapered galvanized steel mast (Z = z0..5.85m)
    scope.cylinder((u_pole, v_pole, z0), (u_pole, v_pole, z0 + 0.08), 0.22, dark_mat, 10)
    scope.cylinder((u_pole, v_pole, z0 + 0.08), (u_pole, v_pole, z0 + 5.85), 0.125, steel_mat, 12, r2=0.105)
    # Twin horizontal cantilevered arms reaching North (+V) over Bagou Rd carriageway
    for arm_z in (4.82, 5.56):
        scope.cylinder((u_pole, v_pole, z0 + arm_z), (u_pole, v_pole + 5.35, z0 + arm_z),
                       0.058, steel_mat, 10)
        scope.box((u_pole, v_pole + 0.02, z0 + arm_z), (0.28, 0.30, 0.22), dark_mat)
    # Large directional traffic sign plate (3.55m wide x 1.38m tall, facing West -U on front,
    # so Mall camera on +U side sees twin horizontal round arms, 4 vertical stiffening ribs & dark clamps!)
    vc_sign = v_pole + 3.45
    zc_sign = z0 + 5.19
    scope.box((u_pole - 0.095, vc_sign, zc_sign), (0.024, 3.55, 1.38), panel_mat)
    for k in range(4):
        vk = vc_sign - 1.32 + k * 0.88
        scope.box((u_pole - 0.064, vk, zc_sign), (0.044, 0.078, 1.36), steel_mat)
        for az in (-0.37, 0.37):
            scope.box((u_pole - 0.018, vk, zc_sign + az), (0.12, 0.14, 0.11), dark_mat)


def _wanliu_hairpin_median(wl2, x, y0, y1, rail_mat, plinth_mat, reflector_mat, detailed_max_y=52.0):
    """Signature Wanliu Middle Rd white round-arched steel hairpin median barrier (住宅大道隔离栏)."""
    span = y1 - y0
    if span < 1.0:
        return
    step = 3.05
    n = max(1, round(span / step))
    dy = span / n
    for k in range(n + 1):
        yk = y0 + k * dy
        # Cast-iron trapezoidal base block sitting on Z = 0.00m asphalt
        wl2.box((x, yk, 0.042), (0.34, 0.24, 0.084), plinth_mat)
        wl2.box((x, yk, 0.45), (0.075, 0.075, 0.82), rail_mat)
        if k == 0 or k == n or k % 3 == 0:
            wl2.box((x, yk, 0.56), (0.082, 0.082, 0.24), reflector_mat)
    for k in range(n):
        ya = y0 + k * dy
        yb = ya + dy
        ym = 0.5 * (ya + yb)
        # Continuous bottom twin rail bar
        wl2.box((x, ym, 0.155), (0.052, dy - 0.06, 0.042), rail_mat)
        loops = max(5, round((dy - 0.12) / 0.31))
        ly = (dy - 0.12) / loops
        r_loop = 0.5 * (ly - 0.065)
        for i in range(loops):
            yc = ya + 0.06 + (i + 0.5) * ly
            for s in (-1, 1):
                wl2.box((x, yc + s * r_loop, 0.44), (0.032, 0.028, 0.56), rail_mat)
            if ym <= detailed_max_y:
                # 6-segment sculpted round semi-circular arch top (Z = 0.72..0.84m)
                segs = 6
                for si in range(segs):
                    a0 = pi * si / segs
                    a1 = pi * (si + 1) / segs
                    p0 = (x, yc - r_loop * cos(a0), 0.71 + r_loop * 1.05 * sin(a0))
                    p1 = (x, yc - r_loop * cos(a1), 0.71 + r_loop * 1.05 * sin(a1))
                    wl2.beam(p0, p1, 0.032, 0.028, rail_mat)
            else:
                wl2.box((x, yc, 0.81), (0.032, 2.0 * r_loop + 0.02, 0.030), rail_mat)


def _utility_power_pole(wl2, x, y, concrete_mat, steel_mat, black_mat, yellow_mat):
    """Concrete utility power pole with double crossarms & insulators (WL_02_axis & WL_02_facade!)."""
    wl2.cylinder((x, y, 0.15), (x, y, 12.2), 0.175, concrete_mat, 12, r2=0.115)
    # Black-and-yellow hazard bands on lower pole shaft
    for b_i in range(6):
        zb = 0.35 + b_i * 0.24
        wl2.cylinder((x, y, zb), (x, y, zb + 0.23), 0.178,
                     yellow_mat if b_i % 2 == 0 else black_mat, 12)
    # Double steel crossarms + diagonal braces + ceramic pin insulators
    for cz in (10.55, 11.65):
        wl2.box((x, y, cz), (1.95, 0.08, 0.09), steel_mat)
        for sx in (-1, 1):
            wl2.beam((x, y, cz - 0.52), (x + sx * 0.65, y, cz - 0.03), 0.035, 0.035, steel_mat)
        for ix in (-0.82, -0.36, 0.36, 0.82):
            wl2.cylinder((x + ix, y, cz + 0.04), (x + ix, y, cz + 0.22), 0.045, steel_mat, 8)


def build_street(ir, root):
    def mat(name, color, kind="plain", rough=.75, metal=0., emit=0.):
        return ir.mat("WL_S_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    # Summer dusty light-grey asphalt for Bagou Rd vs crisp winter dark asphalt for Wanliu Middle Rd
    bagou_asphalt = mat("BagouAsphalt", "#585b60", "asphalt", .86)
    bagou_wear = mat("BagouWear", "#505358", "asphalt", .80)
    wanliu_asphalt = mat("WanliuAsphalt", "#43474d", "asphalt", .84)
    wanliu_wear = mat("WanliuWear", "#494d54", "asphalt", .79)
    base_earth = mat("BaseEarth", "#4c4e50", "plain", .88)
    urban_apron = mat("UrbanApron", "#8f918d", "plain", .78)
    paver_grey = mat("PaverGrey", "#9a9b96", "plain", .75)
    paver_warm = mat("PaverWarm", "#a4a199", "plain", .74)
    curb_stone = mat("CurbStone", "#878883", "plain", .77)
    white_line = mat("WhiteLine", "#dad6ca", "plain", .63)
    amber_line = mat("AmberLine", "#d79a38", "plain", .60)
    tactile = mat("Tactile", "#c49c36", "plain", .68)
    white_fence = mat("WhiteFence", "#d8dce0", "paint", .34, .22)
    steel = mat("GalvSteel", "#969ea4", "metal", .38, .58)
    panel_alu = mat("SignAlu", "#828990", "metal", .42, .52)
    iron_dark = mat("IronDark", "#2b3036", "metal", .44, .52)
    plinth_dark = mat("PlinthDark", "#3a3e44", "metal", .52, .35)
    hedge_green = mat("HedgeGreen", "#355829", "leaf", .74)
    grass_green = mat("GrassGreen", "#4a6f35", "leaf", .78)
    banner_sky = mat("BannerSky", "#3478b2", "paint", .42, .06)
    banner_navy = mat("BannerNavy", "#1f497d", "paint", .42, .08)
    banner_red = mat("BannerRed", "#b82d29", "paint", .40, .08)
    bollard_red = mat("BollardRed", "#c9342b", "paint", .34, .12)
    sign_blue = mat("SignBlue", "#1c57a6", "paint", .36, .12)
    poster_orange = mat("PosterOrange", "#d46a28", "plain", .38, emit=.28)
    lamp_emit = mat("LampEmit", "#ece6d6", "plain", .30, emit=.30)

    # Sub-datum base slab strictly inside x in [-124.0, +233.5], y in [-433.5, +57.5] (y <= +57.5 < +67.1!)
    root.box((54.75, -188.0, -0.32), (357.5, 491.0, 0.28), base_earth)
    # Low background ground collar (Z_top = -0.04m, safely below Z=0.0 roads & Z=+0.15/+0.16 plazas)
    root.box((54.75, -188.0, -0.11), (357.5, 491.0, 0.14), urban_apron)

    # =========================================================================
    # 1. ZONE 1 — BAGOU ROAD (WL_01_axis & WL_01_facade), rotated -2.43 deg
    # =========================================================================
    wl1 = root.child((0.0, 0.0, 0.0), radians(-2.43))

    # 14m weathered light-grey asphalt road (u in [-95, +155], v in [-7.0, +7.0], Z_top = 0.00m)
    wl1.box((30.0, 0.0, -0.08), (250.0, 14.0, 0.16), bagou_asphalt)
    for lv in (-1.85, 1.85):
        for dv in (-0.74, 0.74):
            wl1.box((30.0, lv + dv, 0.0018), (244.0, 0.36, 0.002), bagou_wear)

    # Dashed yellow centerline & continuous white bike-lane lines
    for k in range(28):
        wl1.box((-88.0 + k * 8.6, 0.0, 0.003), (3.8, 0.13, 0.003), amber_line)
    for sv in (-3.65, 3.65, -6.78, 6.78):
        wl1.box((30.0, sv, 0.003), (246.0, 0.12, 0.003), white_line)

    # Cast-iron manhole covers on Bagou Rd carriageway (visible in WL_01_axis right foreground!)
    for mu, mv in ((8.4, -2.45), (21.5, -2.10), (-7.5, -2.60)):
        wl1.cylinder((mu, mv, 0.002), (mu, mv, 0.006), 0.38, iron_dark, 20)
        wl1.cylinder((mu, mv, 0.006), (mu, mv, 0.009), 0.33, bagou_wear, 20)

    # North sidewalk & landscaped green verge (u in [-95, +155], v in [+7.0, +11.0], Z_top = +0.15m)
    # Check north bound: at u=-95, v=+11 -> y_local = -95*(-0.0424) + 11*0.999 = +15.0m << +61.0m!
    wl1.box((30.0, 9.0, 0.0), (250.0, 4.0, 0.30), paver_grey)
    wl1.box((30.0, 7.12, 0.08), (250.0, 0.24, 0.16), curb_stone)
    # Clipped green boxwood hedge & lawn verge east of the bus-depot entrance (u in [+17.0, +64.0])
    wl1.box((40.5, 8.15, 0.16), (47.0, 1.55, 0.04), grass_green)
    wl1.box((40.5, 8.35, 0.50), (46.4, 1.05, 0.68), hedge_green)
    # Wooden/concrete utility pole on north verge (u = +24.8, v = +8.4, WL_01_axis left!)
    wl1.cylinder((24.8, 8.4, 0.15), (24.8, 8.4, 10.6), 0.14, curb_stone, 10, r2=0.095)
    wl1.box((24.8, 8.4, 9.85), (0.08, 1.65, 0.09), steel)

    # South sidewalk & non-motorized bicycle parking strip (v in [-13.5, -7.0], Z_top = +0.15m)
    # Meets landmark.py open plaza (y <= -13.5, Z_top = +0.16m) cleanly!
    wl1.box((30.0, -10.25, 0.0), (250.0, 6.5, 0.30), paver_warm)
    wl1.box((30.0, -7.12, 0.08), (250.0, 0.24, 0.16), curb_stone)
    wl1.box((30.0, -12.15, 0.154), (244.0, 0.38, 0.006), tactile)
    for k in range(12):
        gu = -44.0 + k * 14.0
        wl1.box((gu, -6.82, 0.004), (0.68, 0.32, 0.008), iron_dark)

    # Continuous white double-arch wire-mesh bicycle parking fence along v = -7.35 (u in [-52, +48])
    # Leave two 2.4m pedestrian/bike entry gaps at u = +5.5 and u = +31.5
    _double_arch_bike_fence(wl1, -52.0, 4.3, -7.35, 0.15, white_fence, steel)
    _double_arch_bike_fence(wl1, 6.7, 30.3, -7.35, 0.15, white_fence, steel)
    _double_arch_bike_fence(wl1, 32.7, 48.5, -7.35, 0.15, white_fence, steel)

    # Civic public-service banners on the street face of the white bike fence!
    _civic_fence_banner(wl1, -1.6, -7.35, 0.15, 2.15, 0.84,
                        banner_sky, white_fence, banner_navy, "善行海淀 文明万柳", white_line)
    _civic_fence_banner(wl1, -22.5, -7.35, 0.15, 2.25, 0.82,
                        banner_red, white_fence, banner_sky, "共建和谐社区", white_line)
    _civic_fence_banner(wl1, 16.8, -7.35, 0.15, 2.05, 0.82,
                        banner_sky, white_fence, banner_red, "绿色出行", white_line)

    # Signature silver cantilevered traffic-sign gantry pole & panel (WL_01_facade upper-right!)
    _cantilever_sign_gantry(wl1, -5.6, -7.18, 0.15, steel, panel_alu, iron_dark)

    # =========================================================================
    # 2. ZONE 2 — WANLIU MIDDLE ROAD (WL_02_axis & WL_02_facade)
    # =========================================================================
    wl2 = root.child((111.7, -358.5, 0.0), radians(-7.43))

    # 22m clean dark winter asphalt avenue (x_wl2 in [-10.5, +11.5], y_wl2 in [-45, +152], Z_top = 0.0m)
    wl2.box((0.5, 53.5, -0.08), (22.0, 197.0, 0.16), wanliu_asphalt)
    for lx in (-4.8, -1.3, 4.2, 7.6):
        for dx in (-0.72, 0.72):
            wl2.box((lx + dx, 53.5, 0.0018), (0.34, 190.0, 0.002), wanliu_wear)

    # Median centerline at x_wl2 = +1.35m (so WanliuAve camera at x_wl2=0 sits in the left lane,
    # capturing the white round-arched hairpin median sweeping from bottom-right as in WL_02_axis!)
    xm = 1.35
    for dx_line in (-0.28, 0.28):
        wl2.box((xm + dx_line, -16.5, 0.0035), (0.12, 53.0, 0.003), amber_line)
        wl2.box((xm + dx_line, 84.5, 0.0035), (0.12, 127.0, 0.003), amber_line)

    # Solid white bike-lane lines & dashed white motor-lane dividers
    for bx_line in (-6.85, -10.22, 8.15, 11.22):
        wl2.box((bx_line, 53.5, 0.003), (0.12, 192.0, 0.003), white_line)
    for dx_dash in (-3.15, 4.85):
        for k in range(21):
            yd = -38.0 + k * 8.8
            if 11.0 < yd < 21.0:
                continue
            wl2.box((dx_dash, yd, 0.003), (0.13, 3.8, 0.003), white_line)

    # Zebra crosswalk stripes across x_wl2 in [-9.8, +10.8] at y_wl2 = +15.6 (WL_02_axis!)
    for k in range(13):
        xc = -9.0 + k * 1.58
        if abs(xc - xm) < 0.55:
            continue
        wl2.box((xc, 15.6, 0.004), (0.62, 3.5, 0.004), white_line)

    # Signature white round-arched steel hairpin median barrier (y_wl2 in [-40..+9.6] & [+21.0..+148])
    _wanliu_hairpin_median(wl2, xm, -40.0, 9.6, white_fence, plinth_dark, amber_line)
    _wanliu_hairpin_median(wl2, xm, 21.0, 148.0, white_fence, plinth_dark, amber_line)

    # 4 red-and-white striped warning bollards + blue square pedestrian-crossing sign in median gap!
    for by in (10.35, 11.45, 12.55, 13.65):
        wl2.cylinder((xm, by, 0.0), (xm, by, 0.04), 0.12, plinth_dark, 10)
        for seg in range(5):
            zs = 0.04 + seg * 0.145
            wl2.cylinder((xm, by, zs), (xm, by, zs + 0.142), 0.058,
                         bollard_red if seg % 2 == 0 else white_fence, 10)

    # Blue square pedestrian-crossing sign post at (xm, +14.1, Z = 0.0..2.55m) facing -Y_wl2 (South!)
    wl2.cylinder((xm, 14.1, 0.0), (xm, 14.1, 2.25), 0.042, white_fence, 10)
    wl2.box((xm, 14.1, 2.48), (0.66, 0.035, 0.66), white_fence)
    wl2.box((xm, 14.075, 2.48), (0.60, 0.018, 0.60), sign_blue)
    # White inner triangle pedestrian symbol on blue sign face
    wl2.poly3d(((xm - 0.22, 14.06, 2.26), (xm + 0.22, 14.06, 2.26), (xm, 14.06, 2.68)), white_line)
    wl2.cylinder((xm, 14.052, 2.50), (xm, 14.052, 2.55), 0.035, iron_dark, 8)
    wl2.box((xm, 14.052, 2.40), (0.05, 0.008, 0.14), iron_dark)

    # Raised West & East sidewalks & community verge pads (Z_top = +0.15m)
    # West sidewalk: x_wl2 in [-15.5, -10.5]; East sidewalk: x_wl2 in [+11.5, +16.5]
    wl2.box((-13.0, 53.5, 0.0), (5.0, 197.0, 0.30), paver_grey)
    wl2.box((14.0, 53.5, 0.0), (5.0, 197.0, 0.30), paver_grey)
    wl2.box((-10.62, 53.5, 0.08), (0.24, 197.0, 0.16), curb_stone)
    wl2.box((11.62, 53.5, 0.08), (0.24, 197.0, 0.16), curb_stone)
    wl2.box((-12.6, 53.5, 0.154), (0.36, 190.0, 0.005), tactile)
    wl2.box((13.1, 53.5, 0.154), (0.36, 190.0, 0.005), tactile)
    # Plot ground pads under blocks.py buildings (Z_top = +0.15m)
    wl2.box((-44.0, 53.5, 0.0), (57.0, 197.0, 0.30), paver_warm)
    wl2.box((49.5, 53.5, 0.0), (66.0, 197.0, 0.30), paver_warm)

    # Black cast-iron cylindrical sidewalk bollards on West & East curbs (WL_02_axis foreground!)
    for ky in (3.5, 7.2, 10.8, 22.5, 26.2, 29.8, 33.5):
        wl2.cylinder((-10.95, ky, 0.15), (-10.95, ky, 0.86), 0.055, iron_dark, 10)
        wl2.cylinder((-10.95, ky, 0.74), (-10.95, ky, 0.80), 0.057, amber_line, 10)
    for ky in (13.2, 18.8, 25.0, 28.8, 32.6, 36.4):
        wl2.cylinder((11.95, ky, 0.15), (11.95, ky, 0.86), 0.055, iron_dark, 10)
        wl2.cylinder((11.95, ky, 0.74), (11.95, ky, 0.80), 0.057, amber_line, 10)

    # Left foreground blue pedestrian sign & dark cylindrical waste bin (WL_02_axis bottom-left!)
    wl2.cylinder((-11.1, 5.4, 0.15), (-11.1, 5.4, 2.55), 0.045, iron_dark, 8)
    wl2.box((-11.1, 5.36, 2.32), (0.58, 0.03, 0.58), sign_blue)
    wl2.cylinder((-10.95, 11.8, 0.15), (-10.95, 11.8, 0.96), 0.22, plinth_dark, 12)

    # Concrete utility power poles with double crossarms (WL_02_axis & WL_02_facade right!)
    _utility_power_pole(wl2, 11.95, 17.4, curb_stone, steel, iron_dark, amber_line)
    _utility_power_pole(wl2, 11.95, 58.0, curb_stone, steel, iron_dark, amber_line)
    _utility_power_pole(wl2, -11.05, 42.0, curb_stone, steel, iron_dark, amber_line)

    # Curved single-arm galvanized streetlights along both sidewalks (including (+12.0, +11.0) in WL_02_facade!)
    for sx_l, arm_dir, ys in ((-11.1, 1.0, (26.0, 56.0, 86.0, 116.0)),
                              (12.05, -1.0, (11.0, 41.0, 71.0, 101.0, 131.0))):
        for ly in ys:
            wl2.cylinder((sx_l, ly, 0.15), (sx_l, ly, 8.2), 0.105, steel, 10, r2=0.068)
            pts = (
                (sx_l, ly, 8.15),
                (sx_l + arm_dir * 0.45, ly, 8.85),
                (sx_l + arm_dir * 1.25, ly, 9.35),
                (sx_l + arm_dir * 2.05, ly, 9.58),
            )
            for p0, p1 in zip(pts, pts[1:]):
                wl2.cylinder(p0, p1, 0.058, steel, 8, r2=0.042)
            wl2.box((sx_l + arm_dir * 2.22, ly, 9.60), (0.52, 0.24, 0.10), iron_dark)
            wl2.box((sx_l + arm_dir * 2.22, ly, 9.54), (0.42, 0.18, 0.02), lamp_emit)

    # Warm-orange roadside poster lightboxes on West & East sidewalks (WL_02_axis mid-distance!)
    for lx_box, ly_box in ((-11.8, 36.5), (12.6, 46.5)):
        wl2.box((lx_box, ly_box, 0.28), (0.30, 1.32, 0.26), plinth_dark)
        wl2.box((lx_box, ly_box, 1.48), (0.22, 1.26, 2.15), iron_dark)
        wl2.box((lx_box, ly_box - 0.02, 1.52), (0.24, 1.08, 1.88), poster_orange)
