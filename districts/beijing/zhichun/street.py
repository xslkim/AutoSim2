"""Zhichun Road (A02) street decks, sunken underpass, decorative iron fence, Y-mast lamp & tree pits.

Covers two distinct evidence sectors without false facade gluing:
  1. East Viaduct Sector (x in [-50, +164]): ZGC_04_axis & ZGC_detail_02 around origin (0, 0).
  2. West Old-Building Sector (x in [-354, -190]): ZGC_04_facade & ZGC_detail_03 around x = -278.4.
All geometry stays strictly inside x in [-355, +165], y in [-75, +68].
"""
from math import cos, pi, sin, tau
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks


def _smoothstep(t):
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    return t * t * (3.0 - 2.0 * t)


def service_road_z(x):
    """East-sector South Service Road elevation: 0.0 -> -0.25m under twin bridges -> +0.58m exit."""
    if x <= 8.0:
        return 0.0
    if x < 24.0:
        return -0.25 * _smoothstep((x - 8.0) / 16.0)
    if x <= 56.0:
        return -0.25
    if x < 92.0:
        return -0.25 + 0.80 * _smoothstep((x - 56.0) / 36.0)
    return 0.55 + 0.14 * _smoothstep((x - 92.0) / 70.0)


def main_road_z(x):
    """East-sector sunken North Main Road elevation: -0.55m under bridges -> +0.65m sunlit ramp."""
    if x <= 48.0:
        return -0.55
    if x < 78.0:
        return -0.55 + 1.08 * _smoothstep((x - 48.0) / 30.0)
    return 0.53 + 0.14 * _smoothstep((x - 78.0) / 64.0)


def south_walk_z(x):
    """South sidewalk stays at Z=+0.15m through the bridge portal, then climbs with the east ramp."""
    if x <= 56.0:
        return 0.15
    return max(0.15, service_road_z(x) + 0.18)


def _strip_deck(root, xs, y0, y1, z_fn, thick, mat_top, mat_side=None):
    """Build a smooth profile-following quad/box ribbon along X, merging coplanar flat runs."""
    ms = mat_top if mat_side is None else mat_side
    yc = 0.5 * (y0 + y1)
    yw = y1 - y0
    flat_start = None
    flat_z = None
    for xa, xb in zip(xs, xs[1:]):
        za, zb = z_fn(xa), z_fn(xb)
        if abs(za - zb) < 1e-4:
            if flat_start is None:
                flat_start, flat_z = xa, za
            elif abs(za - flat_z) >= 1e-4:
                root.box((0.5 * (flat_start + xa), yc, flat_z - 0.5 * thick), (xa - flat_start, yw, thick), mat_top)
                flat_start, flat_z = xa, za
        else:
            if flat_start is not None:
                root.box((0.5 * (flat_start + xa), yc, flat_z - 0.5 * thick), (xa - flat_start, yw, thick), mat_top)
                flat_start = None
            pts = (
                (xa, y0, za - thick), (xb, y0, zb - thick), (xb, y1, zb - thick), (xa, y1, za - thick),
                (xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za),
            )
            root.mesh(pts, ((4, 5, 6, 7), (0, 3, 2, 1)), mat_top)
            root.mesh(pts, ((0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)), ms)
    if flat_start is not None:
        xb = xs[-1]
        root.box((0.5 * (flat_start + xb), yc, flat_z - 0.5 * thick), (xb - flat_start, yw, thick), mat_top)


def _teal_divider_fence(root, x0, x1, y, z_fn, fence_mat, post_mat, ring_detail_max_x=28.0):
    """Dark teal-grey Beijing municipal divider fence with vertical bars & bottom decorative rings."""
    span = x1 - x0
    if span < 0.8:
        return
    n = max(1, round(span / 2.35))
    dx = span / n
    h = 1.06
    for k in range(n + 1):
        xk = x0 + k * dx
        zk = z_fn(xk)
        root.box((xk, y, zk + 0.025), (0.13, 0.14, 0.05), post_mat)
        root.box((xk, y, zk + 0.54), (0.068, 0.068, h), post_mat)
        root.box((xk, y, zk + h + 0.025), (0.086, 0.086, 0.035), post_mat)
    for k in range(n):
        xa = x0 + k * dx
        xb = xa + dx
        xm = 0.5 * (xa + xb)
        za, zb = z_fn(xa), z_fn(xb)
        # 4 horizontal rails: bottom, ring-top, upper-frieze, top cap
        for r_z, r_h in ((0.09, 0.034), (0.28, 0.032), (0.89, 0.032), (1.02, 0.044)):
            root.beam((xa, y, za + r_z), (xb, y, zb + r_z), 0.044, r_h, fence_mat)
        # Vertical pickets
        bars = max(5, int(dx / 0.145))
        for i in range(1, bars):
            t = i / bars
            xi = xa + dx * t
            zi = za + (zb - za) * t
            root.box((xi, y, zi + 0.585), (0.018, 0.018, 0.59), fence_mat)
            root.box((xi, y, zi + 0.955), (0.016, 0.016, 0.11), fence_mat)
        # Signature bottom decorative circle rings visible in ZGC_04_axis foreground-left!
        if xm <= ring_detail_max_x:
            n_rings = max(4, int(dx / 0.21))
            r_ring = 0.072
            segs = 8
            for ri in range(n_rings):
                tr = (ri + 0.5) / n_rings
                xr = xa + dx * tr
                zr = za + (zb - za) * tr + 0.185
                for si in range(segs):
                    a0 = si * tau / segs
                    a1 = (si + 1) * tau / segs
                    p0 = (xr + r_ring * cos(a0), y, zr + r_ring * sin(a0))
                    p1 = (xr + r_ring * cos(a1), y, zr + r_ring * sin(a1))
                    root.beam(p0, p1, 0.014, 0.015, fence_mat)


def _white_picket_fence(root, x0, x1, y, z_fn, rail_mat, plinth_mat, height=0.92, step=2.5):
    """White municipal arched-picket median/shoulder guardrail inside sunken main road."""
    span = x1 - x0
    if span < 1.0:
        return
    n = max(1, round(span / step))
    dx = span / n
    for k in range(n + 1):
        xk = x0 + k * dx
        zk = z_fn(xk)
        root.box((xk, y, zk + 0.045), (0.24, 0.22, 0.09), plinth_mat)
        root.box((xk, y, zk + 0.5 * height + 0.04), (0.06, 0.06, height), rail_mat)
    for k in range(n):
        xa = x0 + k * dx
        xb = xa + dx
        za, zb = z_fn(xa), z_fn(xb)
        for rz in (0.16, height - 0.04):
            root.beam((xa, y, za + rz), (xb, y, zb + rz), 0.04, 0.038, rail_mat)
        bars = max(4, int(dx / 0.18))
        for i in range(1, bars):
            t = i / bars
            xi = xa + dx * t
            zi = za + (zb - za) * t
            root.box((xi, y, zi + 0.5 * height + 0.03), (0.020, 0.020, height - 0.18), rail_mat)


def _y_fork_streetlight(root, x, y, z0, pole_mat, dark_mat, lens_mat):
    """Signature tall Y-forked twin-arm silver-white streetlight pole at (17.2, 3.62) in ZGC_04_axis."""
    # Octagonal flange base & lower collar
    root.cylinder((x, y, z0), (x, y, z0 + 0.10), 0.21, dark_mat, 8)
    root.cylinder((x, y, z0 + 0.10), (x, y, z0 + 1.35), 0.135, pole_mat, 12, r2=0.122)
    root.box((x - 0.115, y, z0 + 0.85), (0.02, 0.09, 0.34), dark_mat)
    # Main tapered mast up to fork node (Z = 9.35m)
    root.cylinder((x, y, z0 + 1.35), (x, y, 9.35), 0.122, pole_mat, 12, r2=0.078)

    # Mid-pole traffic sensor / camera bracket arm (Z ~ 5.05m, prominent in ZGC_detail_02!)
    root.cylinder((x, y, 4.72), (x, y, 5.26), 0.096, dark_mat, 10)
    root.box((x - 0.06, y - 0.14, 4.78), (0.16, 0.14, 0.22), pole_mat)
    root.beam((x, y, 5.20), (x, y - 0.68, 5.20), 0.035, 0.035, pole_mat)
    root.beam((x, y + 0.26, 5.20), (x, y, 5.20), 0.032, 0.032, pole_mat)
    root.beam((x, y, 4.92), (x, y - 0.44, 5.19), 0.024, 0.024, pole_mat)
    # Black traffic camera / radar unit hanging at end of south bracket
    root.box((x - 0.04, y - 0.58, 5.02), (0.26, 0.22, 0.24), dark_mat, local_yaw=0.18)
    root.box((x - 0.16, y - 0.58, 5.12), (0.10, 0.24, 0.05), dark_mat)

    # Graceful curved Y-fork twin luminaire arms spreading North (+Y) & South (-Y)
    for sy in (-1.0, 1.0):
        pts = (
            (x, y, 9.25),
            (x, y + sy * 0.32, 9.88),
            (x, y + sy * 0.92, 10.52),
            (x, y + sy * 1.66, 10.98),
            (x, y + sy * 2.38, 11.24),
        )
        rads = (0.068, 0.058, 0.048, 0.040, 0.033)
        for i in range(len(pts) - 1):
            root.cylinder(pts[i], pts[i + 1], rads[i], pole_mat, 10, r2=rads[i + 1])
        # Inner V-brace strut inside the Y-fork (visible against sky in ZGC_04_axis!)
        root.cylinder((x, y + sy * 0.30, 9.84), (x, y, 10.36), 0.026, pole_mat, 8, r2=0.022)
        # Sleek tapered cobrahead LED luminaire housing
        lx, ly, lz = x, y + sy * 2.62, 11.31
        root.beam((x, y + sy * 2.34, 11.23), (lx, ly, lz), 0.16, 0.08, dark_mat)
        root.box((lx, ly + sy * 0.12, lz + 0.02), (0.28, 0.64, 0.11), dark_mat)
        root.box((lx, ly + sy * 0.12, lz - 0.038), (0.22, 0.52, 0.022), lens_mat)


def build_street(ir, root):
    rng = Random(1302)

    def mat(name, color, kind="plain", rough=.76, metal=0., emit=0.):
        return ir.mat("ZC_S_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    asphalt = mat("Asphalt", "#45494f", "asphalt", .85)
    asphalt_dark = mat("AsphaltDark", "#3c4046", "asphalt", .80)
    asphalt_wear = mat("AsphaltWear", "#474b51", "asphalt", .81)
    crack = mat("Crack", "#25282c", "plain", .84)
    white_line = mat("WhiteLine", "#d9d6ca", "plain", .63)
    curb_granite = mat("CurbGranite", "#8c8d88", "plain", .77)
    divider_paver = mat("DividerPaver", "#808483", "plain", .75)
    # Distinct cool greenish-grey square sidewalk tiles in ZGC_04_axis right foreground
    green_tiles = [
        mat("GreenTile0", "#768581", "plain", .74),
        mat("GreenTile1", "#7f8e8a", "plain", .73),
        mat("GreenTile2", "#6f7d79", "plain", .76),
    ]
    west_bricks = [
        mat("WestBrick0", "#7e807e", "plain", .77),
        mat("WestBrick1", "#757776", "plain", .79),
        mat("WestBrick2", "#878885", "plain", .75),
    ]
    tactile = mat("Tactile", "#c49b38", "plain", .68)
    wall_conc = mat("WallConc", "#9fa19e", "plain", .74)
    wall_light = mat("WallLight", "#c7c8c4", "plain", .70)
    teal_fence = mat("TealFence", "#465b66", "metal", .42, .52)
    teal_post = mat("TealPost", "#3c4f59", "metal", .45, .50)
    white_rail = mat("WhiteRail", "#cfd4d8", "paint", .36, .24)
    lamp_pole = mat("LampPole", "#d4d8dc", "paint", .33, .35)
    iron_dark = mat("IronDark", "#2d3238", "metal", .44, .52)
    steel_grate = mat("SteelGrate", "#5c6268", "metal", .46, .58)
    soil = mat("Soil", "#4a4033", "plain", .93)
    lamp_lens = mat("LampLens", "#eae6da", "plain", .32, emit=.25)

    # Sub-datum base slab across entire corridor footprint (Z_top = -0.78m, zero void leaks)
    root.box((-95.0, -3.5, -0.98), (518.0, 141.0, 0.40), asphalt_dark)

    # =========================================================================
    # 1. EAST VIADUCT SECTOR (x in [-50.0, +164.0], ZGC_04_axis & ZGC_detail_02)
    # =========================================================================
    xs_east = [float(x) for x in range(-50, 166, 2)]

    # South Service Road carriageway (y in [-4.2, +3.2])
    _strip_deck(root, xs_east, -4.20, 3.20, service_road_z, 0.22, asphalt)

    # Interrupted tire-polish wear patches & irregular crack seals on flat foreground approach
    worn_tracks(root, -44.0, 9.5, (-1.95, 0.85), asphalt_wear, seed=1302)
    crack_seals(
        root,
        ((-12.0, -0.5, 7.6, -0.8), (-6.0, 1.3, 8.2, 1.55), (3.8, -2.6, 5.4, 0.9)),
        crack,
        seed=408,
    )
    iron_cover(root, 4.6, -2.65, steel_grate, iron_dark)

    # Service road white edge lines
    for ly in (-3.96, 2.98):
        _strip_deck(root, [float(x) for x in range(-44, 156, 4)],
                    ly - 0.055, ly + 0.055, lambda u: service_road_z(u) + 0.003, 0.002, white_line)

    # Raised North Divider Island (y in [+3.20, +4.20]) + retaining drop to sunken North Main Road
    def island_z(u):
        return service_road_z(u) + 0.15

    _strip_deck(root, xs_east, 3.20, 4.20, island_z, 0.85, divider_paver, curb_granite)
    _strip_deck(root, xs_east, 3.18, 3.36, lambda u: island_z(u) + 0.004, 0.16, curb_granite)
    _strip_deck(root, xs_east, 4.04, 4.22, lambda u: island_z(u) + 0.004, 0.86, curb_granite)
    # Brick transverse joint rhythm on foreground divider island (visible in ZGC_04_axis left!)
    for k in range(36):
        xk = -12.0 + k * 1.15
        zk = island_z(xk)
        root.box((xk, 3.70, zk + 0.002), (0.025, 0.72, 0.003), asphalt_dark)

    # Continuous dark teal-grey decorative iron fence along divider island (y = +3.58)
    # Stops cleanly for streetlight pole at x=17.2 and viaduct piers at x=31.3, 50.2
    _teal_divider_fence(root, -46.0, 16.75, 3.58, island_z, teal_fence, teal_post)
    _teal_divider_fence(root, 17.65, 29.75, 3.58, island_z, teal_fence, teal_post)
    _teal_divider_fence(root, 32.85, 48.65, 3.58, island_z, teal_fence, teal_post)
    _teal_divider_fence(root, 51.75, 148.0, 3.58, island_z, teal_fence, teal_post)

    # Signature Y-forked twin-arm silver-white streetlight pole at (17.2, 3.62)
    _y_fork_streetlight(root, 17.20, 3.62, island_z(17.20), lamp_pole, iron_dark, lamp_lens)

    # Sunken North Main Road underpass (y in [+4.20, +23.60], Z = -0.55m rising east of x=56)
    _strip_deck(root, xs_east, 4.20, 23.60, main_road_z, 0.22, asphalt_dark)
    for lane_y in (8.0, 11.4, 15.6, 19.4):
        for k in range(24):
            xd = -42.0 + k * 8.5
            zd = main_road_z(xd) + 0.004
            root.box((xd, lane_y, zd), (3.6, 0.13, 0.004), white_line)
    # White picket fences in sunken North Main Road: shoulder rail (y=5.12) & central median (y=13.2)
    for fy, h_f in ((5.12, 0.80), (13.20, 0.94)):
        _white_picket_fence(root, -44.0, 29.6, fy, main_road_z, white_rail, iron_dark, height=h_f)
        _white_picket_fence(root, 33.0, 48.5, fy, main_road_z, white_rail, iron_dark, height=h_f)
        _white_picket_fence(root, 51.9, 146.0, fy, main_road_z, white_rail, iron_dark, height=h_f)

    # North underpass retaining wall (y in [+23.60, +24.45], Z = -0.55..4.10m) & north urban ground pad
    root.box((57.0, 24.02, 1.78), (214.0, 0.85, 4.70), wall_conc)
    root.box((57.0, 23.96, 4.18), (214.0, 1.02, 0.16), wall_light)
    for k in range(36):
        xp = -46.0 + k * 6.0
        root.box((xp, 23.56, 1.78), (0.34, 0.18, 4.65), wall_light)
    _white_picket_fence(root, -46.0, 158.0, 23.85, lambda _u: 4.26, teal_fence, teal_post, height=0.88, step=3.0)
    root.box((57.0, 46.2, 0.0), (214.0, 43.6, 0.30), divider_paver)

    # South greenish-grey tiled sidewalk (y in [-7.20, -4.20], Z = +0.15m -> east exit ramp)
    _strip_deck(root, xs_east, -7.25, -4.20, south_walk_z, 0.44, green_tiles[0], curb_granite)
    _strip_deck(root, xs_east, -4.38, -4.18, lambda u: south_walk_z(u) + 0.004, 0.44, curb_granite)
    # Individual greenish-grey square tile grid in foreground/midground + storm grates
    for k in range(44):
        xt = -22.0 + k * 1.80
        zt = south_walk_z(xt) + 0.003
        for row, yt in enumerate((-4.82, -5.72, -6.62)):
            root.box((xt, yt, zt), (1.76, 0.86, 0.005), green_tiles[(k + row) % 3])
        if k % 8 == 2 and xt < 52.0:
            gz = service_road_z(xt) + 0.006
            root.box((xt, -3.98, gz), (0.68, 0.34, 0.010), iron_dark)
            for gi in range(9):
                root.box((xt - 0.27 + gi * 0.068, -3.98, gz + 0.006), (0.024, 0.30, 0.006), steel_grate)
    # Continuous yellow grooved tactile blind path on south sidewalk (y = -5.52)
    _strip_deck(root, xs_east, -5.72, -5.32, lambda u: south_walk_z(u) + 0.006, 0.006, tactile)

    # Sunlit white-grey portal retaining wall bridge segment under/just east of rear viaduct (x in [54.5, 68.5])
    # Connects landmark portal seamlessly into blocks.py east retaining wall so zero gap appears!
    root.box((61.5, -7.65, 2.15), (14.2, 0.82, 4.10), wall_light)
    root.box((61.5, -7.58, 4.24), (14.2, 0.96, 0.16), curb_granite)
    # South urban ground apron (y in [-74.0, -7.20], Z_top = +0.15m)
    root.box((57.0, -40.6, 0.0), (214.0, 66.8, 0.30), divider_paver)

    # Continuous ground & road datum ribbon across x in [-190.0, -50.0] (no fake buildings,
    # prevents any Z=-0.78m horizon step-down cliff on the far left of Facade.png!)
    root.box((-120.0, 11.0, -0.09), (140.2, 25.6, 0.18), asphalt)
    root.box((-120.0, -1.91, 0.078), (140.2, 0.22, 0.156), curb_granite)
    root.box((-120.0, -38.0, 0.0), (140.2, 72.0, 0.30), divider_paver)
    root.box((-120.0, 45.4, 0.0), (140.2, 43.2, 0.30), divider_paver)
    # Zhichun Rd South Service Road & main carriageway apron (y in [-1.80, +38.0], Z_top = 0.00m)
    root.box((-272.0, 18.1, -0.09), (164.0, 39.8, 0.18), asphalt)
    worn_tracks(root, -348.0, -194.0, (0.95, 4.95, 8.80), asphalt_wear, seed=2408)
    crack_seals(
        root,
        ((-284.0, 0.2, -261.0, -0.35), (-276.0, 2.3, -252.0, 2.05), (-271.5, -1.2, -270.4, 2.8)),
        crack,
        seed=2409,
    )
    root.box((-272.0, -1.52, 0.003), (160.0, 0.11, 0.003), white_line)
    for k in range(18):
        root.box((-346.0 + k * 8.8, 3.45, 0.003), (3.8, 0.13, 0.003), white_line)

    # Foreground cast-iron gutter storm grate at (-275.0, -1.55) (ZGC_04_facade bottom-right!)
    for gx in (-275.0, -258.5, -241.0):
        root.box((gx, -1.52, 0.004), (0.76, 0.42, 0.012), iron_dark)
        root.box((gx, -1.52, 0.011), (0.72, 0.03, 0.008), steel_grate)
        for gi in range(12):
            root.box((gx - 0.31 + gi * 0.056, -1.52, 0.011), (0.025, 0.36, 0.008), steel_grate)

    # Granite curb along y = -1.80 (Z = 0.00..0.155m) with weathered mortar joints
    for k in range(108):
        xc = -353.0 + k * 1.50
        root.box((xc, -1.91, 0.078), (1.47, 0.22, 0.156), curb_granite if k % 3 else divider_paver)

    # Wide brick-paved South Sidewalk & courtyard apron (y in [-18.5, -1.80], Z_top = +0.15m)
    root.box((-272.0, -10.15, 0.0), (164.0, 16.7, 0.30), west_bricks[0])
    # South building plot ground pad (y in [-74.0, -18.5], Z_top = +0.15m)
    root.box((-272.0, -46.25, 0.0), (164.0, 55.5, 0.30), divider_paver)

    # Brick paving texture bands & transverse seams across foreground sidewalk (x in [-294, -208])
    pits_x = (-286.8, -275.0, -264.8, -253.5, -241.5, -229.0, -216.0)
    for k in range(62):
        xb = -294.0 + k * 1.40
        for r_i, yb in enumerate((-2.75, -4.05, -5.25, -6.75)):
            if r_i == 0 and any(abs(xb - px) < 0.95 for px in pits_x):
                continue
            root.box((xb, yb, 0.1515), (1.36, 1.18, 0.003), west_bricks[(k + r_i) % 3])

    # Cast-iron manhole cover on brick sidewalk right foreground (matching ZGC_04_facade!)
    iron_cover(root.child((0.0, 0.0, 0.152)), -273.0, -4.80, steel_grate, iron_dark)

    # Clear walking line between the curb trees and parked scooters
    root.box((-272.0, -4.21, 0.154), (160.0, 0.38, 0.006), tactile)

    # Recessed curb tree pits at y = -2.75 (ZGC_04_facade foreground & curb line!)
    for px in pits_x:
        root.box((px, -2.75, 0.146), (1.34, 1.24, 0.016), soil)
        for sx in (-0.71, 0.71):
            root.box((px + sx, -2.75, 0.160), (0.09, 1.38, 0.028), curb_granite)
        for sy in (-0.65, 0.65):
            root.box((px, -2.75 + sy, 0.160), (1.32, 0.09, 0.028), curb_granite)

    # Weathered concrete municipal utility plinth behind curb motorcycles (ZGC_04_facade left-center)
    root.box((-267.53, -5.92, 0.24), (1.24, 0.92, 0.18), curb_granite)
    root.box((-267.53, -5.92, 0.58), (1.04, 0.74, 0.52), wall_conc)
    root.box((-267.53, -5.92, 0.86), (1.12, 0.82, 0.05), curb_granite)
