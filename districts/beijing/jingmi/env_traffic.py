"""GTA / zgc / R72 1080p64 Environment & Traffic for BJ03 C03 jingmi (Siyuanqiao North Jingmi Rd G101).

Upgrades Wave-1 to high-craft galvanized highway cantilever gantry sign (bolted base gussets, saddle
collars, U-clamped rear purlins, front floodlight arms & 3D reflective Shunyi/Miyun/Chengde text),
dense 3D golden-tan dormant winter median reed/grass tufts, concrete utility poles with sagging
4-wire catenary power lines, 50+ multi-joint crooked white-bark winter poplars & Sophora trees,
14-spoke Meituan/Hellobike shared bicycles, smooth lofted hero pearl-white Audi A4L saloon (with
dual exhausts, shark-fin antenna & L-LED tail clusters), gloss-black Range Rover SUV, articulated
touring motorcyclist, and G101 arterial traffic stream.

Local frame:
  origin = (859.2, 7035.6, 0.0), rotation_deg = -40.23 (+Y = 40.23 deg NE along Jingmi Rd G101)
  Mandatory two-zone safe local bounds (keeps world X <= 1000, Y >= 7000 with >= 8m margin):
    Zone 1: ly in [-2.5, +154.0] -> lx in [-114.0, +39.8]
    Zone 2: ly in [154.0, +181.0] -> lx in [-84.0, +17.5]
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


# ==============================================================================
# 1. HIGHWAY GANTRY, CATENARY POWER LINES, MEDIAN GRASS & WINTER POPLAR GROVES
# ==============================================================================

def _append_tube(verts, faces, mats, p0, p1, r0, r1, sides, mat):
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-4:
        return
    ux, uy, uz = dx / ln, dy / ln, dz / ln
    if abs(uz) < 0.92:
        ax, ay, az = -uy, ux, 0.0
    else:
        ax, ay, az = 1.0, 0.0, 0.0
    al = sqrt(ax * ax + ay * ay + az * az)
    ax, ay, az = ax / al, ay / al, az / al
    bx, by, bz = uy * az - uz * ay, uz * ax - ux * az, ux * ay - uy * ax
    base = len(verts)
    for end_pt, rad in ((p0, r0), (p1, r1)):
        for k in range(sides):
            ang = k * tau / sides
            ca, sa = cos(ang), sin(ang)
            verts.append((
                end_pt[0] + rad * (ca * ax + sa * bx),
                end_pt[1] + rad * (ca * ay + sa * by),
                end_pt[2] + rad * (ca * az + sa * bz),
            ))
    for k in range(sides):
        kn = (k + 1) % sides
        faces.append((base + k, base + kn, base + sides + kn, base + sides + k))
        mats.append(mat)


def _grow_poplar_limb(verts, faces, mats, p0, az, pitch, length, r0, depth, rng, bark_mat, twig_mat, *, fastigiate=True):
    """Multi-joint crooked 3D woody winter branch (fastigiate upright for poplars, spreading for Sophora)."""
    n_segs = 3 if depth >= 2 else 2
    cur, cur_az, cur_p, cur_r = p0, az, pitch, r0
    seg_l = length / n_segs
    p_lo = 0.34 if fastigiate else -0.35
    p_hi = 1.30 if fastigiate else 1.15
    for s in range(n_segs):
        cur_az += rng.uniform(-0.28, 0.28)
        cur_p = max(p_lo, min(p_hi, cur_p + rng.uniform(-0.16, 0.24 if fastigiate else 0.20)))
        dl = seg_l * rng.uniform(0.86, 1.14)
        nxt = (
            cur[0] + dl * cos(cur_az) * cos(cur_p),
            cur[1] + dl * sin(cur_az) * cos(cur_p),
            cur[2] + dl * sin(cur_p),
        )
        nxt_r = cur_r * (0.72 if depth > 0 else 0.46)
        sides = 6 if cur_r > 0.026 else (5 if cur_r > 0.012 else 4)
        _append_tube(verts, faces, mats, cur, nxt, cur_r, max(0.0024, nxt_r), sides, bark_mat if cur_r > 0.016 else twig_mat)
        if depth > 0 and (s > 0 or rng.random() < 0.72):
            side = 1.0 if ((s + depth) % 2 == 0) else -1.0
            _grow_poplar_limb(
                verts, faces, mats, nxt,
                cur_az + side * rng.uniform(0.32, 0.76),
                cur_p + rng.uniform(-0.18, 0.28),
                length * rng.uniform(0.52, 0.72),
                nxt_r * 0.78, depth - 1, rng, bark_mat, twig_mat,
                fastigiate=fastigiate,
            )
        cur, cur_r = nxt, nxt_r
    if depth > 0:
        for side in (-1.0, 1.0):
            _grow_poplar_limb(
                verts, faces, mats, cur,
                cur_az + side * rng.uniform(0.26, 0.62),
                cur_p + rng.uniform(-0.16, 0.26),
                length * rng.uniform(0.46, 0.66),
                cur_r * 0.80, depth - 1, rng, bark_mat, twig_mat,
                fastigiate=fastigiate,
            )


def _white_bark_poplar(scope, rng, bark_base, bark_wash, bark_pale, twig_mat, *, scale=1.0, detail=2, fastigiate=True):
    """Beijing white-bark winter poplar (毛白杨) or spreading Sophora behind hoardings (SYQ_01_closeup!)."""
    sc = scale * rng.uniform(0.92, 1.10)
    h = (rng.uniform(11.4, 14.8) if fastigiate else rng.uniform(8.8, 11.4)) * sc
    lx = rng.uniform(-0.22, 0.22) * sc
    ly = rng.uniform(-0.22, 0.22) * sc
    # Furrowed dark lower bark + whitewashed/silvery-white upper trunk
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.12 * lx, 0.12 * ly, 1.25 * sc)
    p2 = (0.45 * lx, 0.45 * ly, h * 0.46)
    p3 = (0.85 * lx, 0.85 * ly, h * 0.78)
    p4 = (lx, ly, h * 0.96)
    scope.cylinder(p0, p1, 0.22 * sc, bark_wash if not fastigiate else bark_base, 10, r2=0.175 * sc)
    scope.cylinder(p1, p2, 0.175 * sc, bark_pale, 9, r2=0.125 * sc)
    scope.cylinder(p2, p3, 0.125 * sc, bark_pale, 8, r2=0.070 * sc)
    scope.cylinder(p3, p4, 0.070 * sc, twig_mat, 6, r2=0.018 * sc)

    tv, tf, tm = [], [], []
    n_limbs = (13 if detail >= 2 else 9) if fastigiate else (9 if detail >= 2 else 6)
    for i in range(n_limbs):
        t = (i + 0.35) / n_limbs
        zb = h * ((0.22 + 0.64 * t) if fastigiate else (0.28 + 0.54 * t))
        bx = lx * (0.15 + 0.80 * t)
        by = ly * (0.15 + 0.80 * t)
        az = i * 2.39996 + rng.uniform(-0.26, 0.26)
        pitch = rng.uniform(0.62, 1.08) if fastigiate else rng.uniform(0.28, 0.78)
        ln = sc * ((2.65 - 1.15 * t) if fastigiate else (3.05 - 0.95 * t))
        r_b = max(0.022, (0.072 - 0.038 * t) * sc)
        _grow_poplar_limb(
            tv, tf, tm, (bx, by, zb), az, pitch, ln, r_b,
            depth=detail, rng=rng, bark_mat=bark_pale, twig_mat=twig_mat,
            fastigiate=fastigiate,
        )
    if tf:
        scope.mesh(tv, tf, tm)


def _highway_cantilever_sign(root, steel_galv, steel_dark, sign_blue, sign_white, lamp_mat):
    """High-craft galvanized tubular cantilever highway gantry sign (SYQ_01_axis & SYQ_01_closeup left edge!)."""
    g = root.child((8.95, 23.5, 0.15))
    # Heavy circular/square base plate + 8 triangular radial gusset stiffeners + 8 hex anchor bolts
    g.box((0.0, 0.0, 0.024), (0.68, 0.68, 0.048), steel_galv)
    for k in range(8):
        ang = k * tau / 8.0
        ca, sa = cos(ang), sin(ang)
        g.beam((0.18 * ca, 0.18 * sa, 0.048), (0.28 * ca, 0.28 * sa, 0.048), 0.022, 0.36, steel_galv)
        g.cylinder((0.26 * ca, 0.26 * sa, 0.048), (0.26 * ca, 0.26 * sa, 0.088), 0.018, steel_dark, 6)
        g.beam((0.17 * ca, 0.17 * sa, 0.24), (0.27 * ca, 0.27 * sa, 0.05), 0.020, 0.09, steel_galv)

    # Tapered 20-seg hot-dip galvanized tubular steel post + domed top cap
    g.cylinder((0.0, 0.0, 0.048), (0.0, 0.0, 7.58), 0.195, steel_galv, 20, r2=0.158)
    g.cylinder((0.0, 0.0, 7.58), (0.0, 0.0, 7.64), 0.172, steel_galv, 20, r2=0.06)

    # Twin horizontal cantilever arms with bolted mast saddle collars & truss lacing
    for z_arm in (5.68, 6.96):
        # Mast clamp collar + side flange ears + bolts
        g.cylinder((0.0, 0.0, z_arm - 0.15), (0.0, 0.0, z_arm + 0.15), 0.205, steel_galv, 20)
        for sy in (-0.23, 0.23):
            g.box((0.0, sy, z_arm), (0.12, 0.08, 0.26), steel_galv)
            for bz in (-0.08, 0.08):
                g.cylinder((-0.08, sy, z_arm + bz), (0.08, sy, z_arm + bz), 0.014, steel_dark, 6)
        # Cantilever pipe arm + end cap
        g.cylinder((0.0, 0.0, z_arm), (-5.92, 0.0, z_arm), 0.092, steel_galv, 16)
        g.cylinder((-5.92, 0.0, z_arm), (-5.96, 0.0, z_arm), 0.102, steel_dark, 16)
        # Small white cantilevered inspection/floodlight bracket arms on right of sign (SYQ_01_axis detail!)
        g.beam((-1.25, 0.0, z_arm), (-1.25, -0.68, z_arm + 0.04), 0.045, 0.045, steel_galv)
        g.box((-1.25, -0.72, z_arm + 0.05), (0.20, 0.16, 0.10), sign_white)
        g.box((-1.25, -0.68, z_arm + 0.01), (0.16, 0.10, 0.03), lamp_mat)

    # 5 vertical galvanized back purlin channels + U-clamp brackets holding the aluminum signboard
    for xp in (-1.90, -2.82, -3.74, -4.66, -5.58):
        g.box((xp, -0.105, 6.32), (0.075, 0.055, 2.34), steel_galv)
        for z_arm in (5.68, 6.96):
            g.box((xp, -0.04, z_arm), (0.15, 0.14, 0.15), steel_dark)

    # Highway-blue reflective aluminum signboard facing oncoming drivers (-Y, local_yaw=0.0!)
    board_w, board_h, zc = 4.18, 2.36, 6.32
    g.box((-3.75, -0.142, zc), (board_w + 0.06, 0.028, board_h + 0.06), steel_dark)
    g.box((-3.75, -0.162, zc), (board_w, 0.022, board_h), sign_white)
    g.box((-3.75, -0.176, zc), (board_w - 0.11, 0.016, board_h - 0.11), sign_blue)
    for zd in (zc + 0.38, zc - 0.38):
        g.box((-3.75, -0.187, zd), (board_w - 0.15, 0.012, 0.030), sign_white)

    rows = (
        (zc + 0.80, "顺 义", "SHUNYI", "24 km"),
        (zc + 0.04, "密 云", "MIYUN", "64.5 km"),
        (zc - 0.72, "承 德", "CHENGDE", "231 km"),
    )
    for zr, zh, en, km in rows:
        g.text_3d(zh, (-4.94, -0.192, zr + 0.08), 0.34, sign_white, local_yaw=0.0, max_width=1.35, depth=0.022)
        g.text_3d(en, (-4.94, -0.192, zr - 0.19), 0.15, sign_white, local_yaw=0.0, max_width=1.25, depth=0.018)
        g.text_3d(km, (-2.68, -0.192, zr - 0.03), 0.32, sign_white, local_yaw=0.0, max_width=1.65, depth=0.022)


def _roadside_milepost_sign(root, steel_galv, sign_blue, sign_white, x, y, z0=0.16):
    """Small blue circular/rectangular G101 roadside traffic marker by right hoarding (SYQ_01_axis & step_18_f1)."""
    s = root.child((x, y, z0))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.38), 0.038, steel_galv, 10)
    s.cylinder((0.0, -0.03, 2.15), (0.0, -0.055, 2.15), 0.30, sign_white, 20)
    s.cylinder((0.0, -0.045, 2.15), (0.0, -0.068, 2.15), 0.27, sign_blue, 20)
    s.box((0.0, -0.072, 2.15), (0.06, 0.01, 0.30), sign_white)


def _median_winter_grass_tufts(root, rng, grass_mats, y_start=0.5, y_end=115.0, z_base=0.37):
    """Continuous tangled golden-straw dormant winter grass mat + taller reed tufts along central median (SYQ_01_axis!)."""
    verts, faces, mats = [], [], []
    # 1. Continuous dense basal dormant winter grass bed along foreground/midground median (ly=0.5..92.0)
    n_basal = 780
    for b_i in range(n_basal):
        t = (b_i + rng.random()) / n_basal
        # Bias density toward foreground/midground (0..92 m)
        yb = y_start + 91.5 * (t ** 1.35)
        xb = -6.50 + rng.uniform(-0.62, 0.62)
        for sub in range(3):
            az = rng.random() * tau
            reach = rng.uniform(0.14, 0.38)
            ht = rng.uniform(0.13, 0.36)
            ca, sa = cos(az), sin(az)
            wx, wy = -0.016 * sa, 0.016 * ca
            k = len(verts)
            verts.extend((
                (xb - wx, yb - wy, z_base - 0.01),
                (xb + wx, yb + wy, z_base - 0.01),
                (xb + 0.52 * reach * ca, yb + 0.52 * reach * sa, z_base + 0.66 * ht),
                (xb + reach * ca, yb + reach * sa, z_base + ht),
            ))
            faces.extend(((k, k + 1, k + 2), (k + 1, k + 3, k + 2)))
            gm = grass_mats[(b_i + sub) % len(grass_mats)]
            mats.extend((gm, gm))

    # 2. Taller feathery golden winter reed plumes rising through the basal grass mat
    n_clumps = 165
    for c in range(n_clumps):
        yc = y_start + (c + rng.uniform(0.1, 0.9)) * ((y_end - y_start) / n_clumps)
        xc = -6.50 + rng.uniform(-0.48, 0.48)
        n_blades = 14 if yc < 54.0 else (8 if yc < 92.0 else 4)
        for b in range(n_blades):
            az = rng.random() * tau
            reach = rng.uniform(0.14, 0.46)
            ht = rng.uniform(0.30, 0.70) * (1.08 if yc < 45.0 else 0.94)
            ca, sa = cos(az), sin(az)
            wx, wy = -0.014 * sa, 0.014 * ca
            bx = xc + rng.uniform(-0.09, 0.09)
            by = yc + rng.uniform(-0.12, 0.12)
            k = len(verts)
            verts.extend((
                (bx - wx, by - wy, z_base),
                (bx + wx, by + wy, z_base),
                (bx + 0.48 * reach * ca + 0.5 * wx, by + 0.48 * reach * sa + 0.5 * wy, z_base + 0.64 * ht),
                (bx + 0.48 * reach * ca - 0.5 * wx, by + 0.48 * reach * sa - 0.5 * wy, z_base + 0.64 * ht),
                (bx + reach * ca, by + reach * sa, z_base + ht),
            ))
            faces.extend(((k, k + 1, k + 2), (k, k + 2, k + 3), (k + 3, k + 2, k + 4)))
            gm = grass_mats[(c + b) % len(grass_mats)]
            mats.extend((gm, gm, grass_mats[(c + b + 1) % len(grass_mats)]))
    if faces:
        root.mesh(verts, faces, mats)


def _median_lamp(root, pole_mat, dark_mat, lamp_mat, y):
    """Tall twin-arm tapered arterial highway streetlamp along central median (lx = -6.50)."""
    p = root.child((-6.50, y, 0.37))
    p.box((0.0, 0.0, 0.03), (0.36, 0.36, 0.06), dark_mat)
    p.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, 11.6), 0.138, pole_mat, 12, r2=0.068)
    for side in (-1.0, 1.0):
        pts = [(0.0, 0.0, 11.05), (side * 0.95, 0.0, 11.62), (side * 2.35, 0.0, 12.12)]
        for a, c in zip(pts, pts[1:]):
            p.cylinder(a, c, 0.038, pole_mat, 8, r2=0.028)
        p.box((side * 2.58, 0.0, 12.14), (0.62, 0.24, 0.09), pole_mat)
        p.box((side * 2.58, 0.0, 12.08), (0.50, 0.18, 0.024), lamp_mat)


def _utility_poles_and_catenary_wires(root, pole_conc, steel_dark, insulator_mat, wire_mat):
    """Concrete utility poles & 4 sagging overhead power wires visible in upper-left sky (SYQ_01_axis & step_18_f1!)."""
    # Left roadside utility pole line + 1 median concrete utility pole seen in step_18_f1 at ly=33.5
    pole_ys = (-1.5, 22.0, 48.0, 76.0, 106.0, 136.0)
    wire_verts, wire_faces, wire_mats = [], [], []
    x_pole = -22.2
    offsets = ((-0.82, 9.92), (-0.30, 9.92), (0.30, 9.92), (0.82, 9.92))

    for idx, yp in enumerate(pole_ys):
        if yp >= 0.0:
            p = root.child((x_pole, yp, 0.15))
            p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.45), 0.165, pole_conc, 12, r2=0.102)
            p.beam((-0.98, 0.0, 9.76), (0.98, 0.0, 9.76), 0.075, 0.085, steel_dark)
            p.beam((-0.68, 0.0, 9.02), (0.68, 0.0, 9.02), 0.065, 0.075, steel_dark)
            for ox, oz in offsets:
                p.cylinder((ox, 0.0, 9.80), (ox, 0.0, oz + 0.04), 0.036, insulator_mat, 8)
        if idx > 0:
            y0, y1 = pole_ys[idx - 1], yp
            for ox, oz in offsets:
                n_seg = 10
                prev = None
                for s in range(n_seg + 1):
                    f = s / n_seg
                    yy = y0 + f * (y1 - y0)
                    sag = 0.42 * 4.0 * f * (1.0 - f)
                    cur = (x_pole + ox, yy, 0.15 + oz - sag)
                    if prev is not None:
                        _append_tube(wire_verts, wire_faces, wire_mats, prev, cur, 0.011, 0.011, 4, wire_mat)
                    prev = cur

    # Median concrete utility/lamp pole at ly=33.5 (step_18_f1!) with diagonal overhead feeder wires to left line
    mp = root.child((-6.50, 33.5, 0.37))
    mp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.6), 0.16, pole_conc, 12, r2=0.105)
    mp.beam((-0.72, 0.0, 9.85), (0.72, 0.0, 9.85), 0.07, 0.08, steel_dark)
    for side in (-1.0, 1.0):
        mp.cylinder((0.0, 0.0, 10.2), (side * 1.35, 0.0, 10.75), 0.030, steel_dark, 8)
    for dx_i, ox in ((-0.48, -0.82), (0.48, 0.30)):
        prev = None
        for s in range(11):
            f = s / 10.0
            xx = (-6.50 + dx_i) * (1.0 - f) + (x_pole + ox) * f
            yy = 33.5 * (1.0 - f) + 22.0 * f
            zz = (0.37 + 9.90) * (1.0 - f) + (0.15 + 9.92) * f - 0.34 * 4.0 * f * (1.0 - f)
            cur = (xx, yy, zz)
            if prev is not None:
                _append_tube(wire_verts, wire_faces, wire_mats, prev, cur, 0.010, 0.010, 4, wire_mat)
            prev = cur

    if wire_faces:
        root.mesh(wire_verts, wire_faces, wire_mats)


def _detailed_shared_bike(scope, frame_mat, rubber, alloy, chrome, basket_mat):
    """14-spoke shared Meituan-yellow / Hellobike-blue bicycle parked by right green hoarding (SYQ_01_axis!)."""
    r = 0.295
    zc = r + 0.020
    for y_w in (-0.50, 0.50):
        for i in range(20):
            a0, a1 = i * tau / 20.0, (i + 1) * tau / 20.0
            scope.cylinder((0.0, y_w + r * cos(a0), zc + r * sin(a0)), (0.0, y_w + r * cos(a1), zc + r * sin(a1)), 0.020, rubber, 6)
            ri = r - 0.022
            scope.cylinder((0.0, y_w + ri * cos(a0), zc + ri * sin(a0)), (0.0, y_w + ri * cos(a1), zc + ri * sin(a1)), 0.010, alloy, 5)
        scope.cylinder((-0.026, y_w, zc), (0.026, y_w, zc), 0.024, chrome, 8)
        for sp in range(14):
            sa = sp * tau / 14.0
            scope.cylinder((0.016 if sp % 2 == 0 else -0.016, y_w, zc), (0.0, y_w + (r - 0.024) * cos(sa), zc + (r - 0.024) * sin(sa)), 0.0032, chrome, 4)
    scope.cylinder((0.0, -0.50, zc), (0.0, -0.34, 0.92), 0.016, frame_mat, 8)
    scope.cylinder((-0.23, -0.33, 0.94), (0.23, -0.33, 0.94), 0.013, chrome, 8)
    scope.cylinder((0.0, -0.35, 0.70), (0.0, 0.08, 0.33), 0.022, frame_mat, 8)
    scope.cylinder((0.0, 0.08, 0.33), (0.0, 0.18, 0.82), 0.016, frame_mat, 8)
    scope.cylinder((0.0, 0.08, 0.33), (0.0, 0.50, zc), 0.015, frame_mat, 8)
    scope.box((0.0, 0.19, 0.84), (0.13, 0.23, 0.045), rubber)
    scope.box((0.0, -0.44, 0.76), (0.26, 0.22, 0.17), basket_mat)


def build_env(ir, root):
    """Build highway cantilever sign, catenary power lines, median winter reeds, poplar forest & shared bikes."""
    rng = Random(70103)
    steel_galv = ir.mat("JM_E_Galv", "#b9bfc4", kind="metal", rough=0.30, metal=0.72)
    steel_dark = ir.mat("JM_E_SteelDark", "#2d3238", kind="metal", rough=0.45, metal=0.58)
    pole_conc = ir.mat("JM_E_ConcPole", "#8d8e8a", rough=0.80)
    insulator = ir.mat("JM_E_Insulator", "#603c30", rough=0.36)
    wire_mat = ir.mat("JM_E_PowerWire", "#25282c", rough=0.55)
    sign_blue = ir.mat("JM_E_SignBlue", "#1956a6", kind="paint", rough=0.30)
    sign_white = ir.mat("JM_E_SignWhite", "#f3f4f0", kind="paint", rough=0.32)
    lamp_emit = ir.mat("JM_E_Lamp", "#f8f0da", rough=0.22, emit=0.95)

    bark_base = ir.mat("JM_E_BarkBase", "#4c463e", rough=0.91)
    bark_wash = ir.mat("JM_E_BarkWash", "#d9d6cb", rough=0.87)
    bark_pale = ir.mat("JM_E_PoplarPale", "#a4a095", rough=0.82)
    twig_mat = ir.mat("JM_E_Twig", "#595248", rough=0.85)

    grass_mats = [
        ir.mat("JM_E_Reed0", "#b29a6f", kind="leaf", rough=0.83),
        ir.mat("JM_E_Reed1", "#9b835b", kind="leaf", rough=0.84),
        ir.mat("JM_E_Reed2", "#c3ad82", kind="leaf", rough=0.81),
        ir.mat("JM_E_Reed3", "#7e6b4c", kind="leaf", rough=0.86),
    ]
    bike_yellow = ir.mat("JM_E_BikeYellow", "#e3a91c", kind="paint", rough=0.26, metal=0.14)
    bike_blue = ir.mat("JM_E_BikeBlue", "#1a75cf", kind="paint", rough=0.26, metal=0.16)
    rubber = ir.mat("JM_E_Rubber", "#1e2022", rough=0.78)
    chrome = ir.mat("JM_E_Chrome", "#d6dde2", kind="metal", rough=0.16, metal=0.85)

    # 1. Highway cantilever sign (ly=23.5) & roadside circular blue traffic marker (ly=45.2, step_18_f1!)
    _highway_cantilever_sign(root, steel_galv, steel_dark, sign_blue, sign_white, lamp_emit)
    _roadside_milepost_sign(root, steel_galv, sign_blue, sign_white, 9.72, 45.2, z0=0.15)

    # 2. Continuous tangled 3D golden-tan dormant winter reed/grass bed along central median
    _median_winter_grass_tufts(root, Random(70108), grass_mats, y_start=0.5, y_end=116.0, z_base=0.37)

    # 3. Median twin-arm highway streetlamps + concrete utility poles & sagging 4-wire power lines
    for yl in (46.0, 88.0, 130.0, 168.0):
        _median_lamp(root, steel_galv, steel_dark, lamp_emit, yl)
    _utility_poles_and_catenary_wires(root, pole_conc, steel_dark, insulator, wire_mat)

    # 4. Dense white-bark winter poplar forest behind right green hoarding (extra dense foreground veil at ly=16..56 per SYQ_01_closeup, pruned past ly=116 to keep vertex budget lean!)
    right_ys = [4, 8, 12, 16, 19, 22, 25, 28, 31, 34, 37, 40, 43, 46, 49, 52, 56, 60, 65, 70, 76, 82, 88, 95, 102, 110, 118]
    for idx, y_p in enumerate(right_ys):
        xv = 12.2 + 0.000155 * max(0.0, y_p - 15.0) ** 2
        row_off = 2.0 + (idx % 4) * 1.85 + rng.uniform(-0.30, 0.30)
        px = min(24.8, xv + row_off)
        det = 2 if y_p <= 52 else 1
        _white_bark_poplar(
            root.child((px, float(y_p) + rng.uniform(-0.6, 0.6), 0.14)),
            Random(70200 + idx),
            bark_base, bark_wash, bark_pale, twig_mat,
            scale=rng.uniform(0.88, 1.14), detail=det, fastigiate=True,
        )

    # 5. Left (NW) crooked winter Sophora & poplar trees behind left green hoarding (prominent spreading far-left crown at ly=10..17 per SYQ_01_axis!)
    left_trees = (
        (-24.2, 10.5, 1.32, 2, False),
        (-27.6, 15.5, 1.24, 2, False),
        (-23.8, 27.5, 1.06, 2, False),
        (-26.4, 39.5, 1.04, 2, True),
        (-23.6, 51.5, 1.00, 2, False),
        (-25.2, 63.5, 1.00, 1, True),
        (-24.0, 108.0, 1.00, 1, True),
    )
    for idx, (tx, ty, tsc, tdet, tfast) in enumerate(left_trees):
        _white_bark_poplar(
            root.child((tx, ty, 0.14)),
            Random(70300 + idx),
            bark_base, bark_wash, bark_pale, twig_mat,
            scale=tsc, detail=tdet, fastigiate=tfast,
        )

    # 6. Four 14-spoke shared Meituan-yellow & Hellobike-blue bikes parked beside gantry mast (SYQ_01_axis!)
    for bx, by, byaw, bmat in (
        (9.08, 21.45, 0.28, bike_yellow),
        (9.15, 22.35, -0.16, bike_yellow),
        (9.22, 24.45, 0.14, bike_blue),
        (9.28, 25.35, 0.32, bike_blue),
    ):
        _detailed_shared_bike(root.child((bx, by, 0.15), byaw), bmat, rubber, steel_galv, chrome, steel_dark)


# ==============================================================================
# 2. GTA / zgc-GRADE G101 ARTERIAL TRAFFIC (AUDI A4L, RANGE ROVER, MOTORCYCLIST)
# ==============================================================================

def _traffic_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("pearl_white", "#f0efe9", 0.18, 0.18, "paint"),
        ("obsidian", "#181c21", 0.16, 0.44, "paint"),
        ("silver", "#c5cacf", 0.20, 0.54, "paint"),
        ("graphite", "#3b444e", 0.20, 0.46, "paint"),
        ("rubber", "#1d1f21", 0.78, 0.015, "plain"),
        ("liner", "#13171c", 0.46, 0.06, "plain"),
        ("plastic_trim", "#23272c", 0.54, 0.08, "plain"),
        ("alloy", "#949ba2", 0.25, 0.74, "metal"),
        ("chrome", "#d8e0e5", 0.14, 0.86, "metal"),
        ("disc", "#686d73", 0.36, 0.66, "metal"),
        ("headlamp", "#eef5f9", 0.07, 0.38, "plain"),
        ("taillamp", "#c61e1b", 0.14, 0.16, "paint"),
        ("amber", "#e27b1d", 0.20, 0.16, "paint"),
        ("plate_blue", "#1d4b8f", 0.32, 0.14, "paint"),
        ("plate_white", "#f2f2ee", 0.42, 0.04, "plain"),
        ("seat", "#262c33", 0.66, 0.03, "plain"),
        ("dash", "#1b2026", 0.52, 0.05, "plain"),
        ("rider_jacket", "#c5cf68", 0.58, 0.04, "plain"),
        ("rider_pants", "#22272f", 0.76, 0.02, "plain"),
        ("helmet_white", "#ecece7", 0.18, 0.12, "paint"),
    ):
        p[name] = ir.mat("JM_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("JM_T_glass", "#223640", kind="glass", rough=0.08, metal=0.10)
    p["windscreen"] = ir.mat("JM_T_windscreen", "#9cb4be", kind="glass", rough=0.06, metal=0.05)
    return p


def _shell(b, mat, rows, corners=5):
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, w, front, rear, r) in enumerate(rows):
        rc = min(r, max(0.01, w - 0.01), max(0.01, 0.5 * (rear - front) - 0.01))
        for j, (x, y) in enumerate(((w - rc, rear - rc), (rc - w, rear - rc), (rc - w, front + rc), (w - rc, front + rc))):
            for k in range(corners + 1):
                phi = (j + k / corners) * pi * 0.5
                points.append((x + rc * cos(phi), y + rc * sin(phi), z))
        if i:
            for j in range(n):
                a = (i - 1) * n + j
                c = (i - 1) * n + (j + 1) % n
                faces.append((a, c, c + n, a + n))
                smooth.append(True)
    faces += [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    b.mesh(points, faces, mat, smooth=smooth + [False, False])


def _wheels(b, m, axles, w, r, width=0.215):
    n = 28
    angles = sorted([tau * i / n for i in range(n)] + [1.5 * pi - 0.122, 1.5 * pi + 0.122])
    n = len(angles)
    for y in axles:
        for d in (-1, 1):
            outside = w - 0.024

            def pt(a, rho, recess):
                return d * (outside - recess), y + rho * cos(a), max(0.0, r - 0.005 + rho * sin(a))

            def band(mat, profile):
                pts = [pt(a, r * rr, gap * width) for rr, gap in profile for a in angles]
                fcs = []
                for j in range(len(profile) - 1):
                    for k in range(n):
                        a0 = j * n + k
                        c0 = j * n + (k + 1) % n
                        f = (a0, c0, c0 + n, a0 + n)
                        fcs.append(f if d > 0 else f[::-1])
                b.mesh(pts, fcs, mat, smooth=True)

            band(m["rubber"], ((0.62, 1.0), (0.88, 1.04), (0.975, 0.93), (1.0, 0.80), (1.0, 0.20), (0.977, 0.10), (0.896, 0.018), (0.75, 0.0), (0.635, 0.026)))
            band(m["chrome"], ((0.64, 0.042), (0.61, 0.008), (0.575, 0.008), (0.54, 0.068)))
            b.cylinder(pt(0.0, 0.0, width * 0.92), pt(0.0, 0.0, 0.032), r * 0.56, m["liner"], 18)
            b.cylinder(pt(0.0, 0.0, 0.072), pt(0.0, 0.0, 0.052), r * 0.44, m["disc"], 18)
            b.cylinder(pt(0.0, 0.0, 0.034), pt(0.0, 0.0, 0.002), r * 0.21, m["alloy"], 16, r2=r * 0.17)
            for i in range(5):
                a = i * tau / 5.0 + 0.21 * y
                b.cylinder(pt(a, r * 0.125, 0.012), pt(a, r * 0.125, 0.002), 0.012, m["liner"], 6)
                for off in (-0.11, 0.11):
                    b.beam(pt(a + off * 0.45, r * 0.17, 0.006), pt(a + off, r * 0.57, 0.010), 0.028, 0.017, m["chrome"])


def _skirt(b, m, paint, arch_trim, ends, w, axles, r, z_belt, z_sill=0.16, front_drop=0.23):
    front_raw, rear_raw = ends
    front, rear = front_raw + 0.11, rear_raw - 0.09
    cut = r + 0.052
    knots = [front, front + 0.06, front + 0.16, rear - 0.16, rear - 0.06, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 20.0) for j in range(21))
        knots.extend((y - cut - 0.016, y + cut + 0.016))
    stations = sorted(y for y in knots if front - 1e-4 <= y <= rear + 1e-4)
    inset = 0.24
    # Closed full-length underbody & dark cylindrical wheelhouse tubs
    b.box(
        (0.0, 0.5 * (front + 0.08 + rear - 0.08), 0.5 * (z_sill + z_belt - 0.12)),
        (2.0 * (w - inset), (rear - front) - 0.16, max(0.18, z_belt - 0.12 - z_sill)),
        m["liner"],
    )
    for y_ax in axles:
        b.box((0.0, y_ax, 0.5 * (z_sill + r + cut + 0.02)), (2.0 * (w - 0.055), 2.0 * cut + 0.04, (r + cut + 0.02) - z_sill), m["liner"])
    for d in (-1, 1):
        verts, faces = [], []
        for i, y in enumerate(stations):
            dist = min(abs(y - v) for v in axles)
            z_low = (r - 0.005 + sqrt(max(0.0, cut * cut - dist * dist))) if dist <= cut + 1e-4 else z_sill
            end_d = min(max(0.0, y - front), max(0.0, rear - y))
            taper = max(0.0, 1.0 - end_d / 0.32)
            outer = w - 0.135 * (taper ** 2.0)
            f_hood = max(0.0, (axles[0] + 0.08 - y) / max(0.22, (axles[0] + 0.08) - front)) if y < axles[0] + 0.08 else 0.0
            z_top_y = max(z_low + 0.032, z_belt - 0.025 - front_drop * (f_hood ** 1.35))
            verts.extend(
                (d * x, y, h)
                for x, h in (
                    (w - inset - 0.008, z_low),
                    (outer - 0.036, z_low),
                    (outer - 0.012, z_low + 0.014),
                    (outer, z_low + 0.042),
                    (outer, max(z_low + 0.045, z_top_y - 0.020)),
                    (outer - 0.014, z_top_y),
                )
            )
            if i:
                for j in range(5):
                    k = (i - 1) * 6 + j
                    f = (k, k + 6, k + 7, k + 1)
                    faces.append(f if d > 0 else f[::-1])
        b.mesh(verts, faces, paint, smooth=True)
        for axle in axles:
            edge = [(d * (w - 0.007), axle + cut * cos(j * pi / 20.0), r - 0.005 + cut * sin(j * pi / 20.0)) for j in range(21)]
            for a, c in zip(edge, edge[1:]):
                b.cylinder(a, c, 0.013, arch_trim, 6)
            b.box((d * (w - 0.12), axle + cut + 0.016, z_sill + 0.018), (0.19, 0.026, 0.16), m["rubber"])
    _wheels(b, m, axles, w, r)


def _license_plate(b, m, y_pos, z_pos, facing_front=True):
    sgn = -1.0 if facing_front else 1.0
    b.box((0.0, y_pos, z_pos), (0.44, 0.022, 0.135), m["liner"])
    b.box((0.0, y_pos + sgn * 0.010, z_pos), (0.43, 0.012, 0.130), m["plate_blue"])
    for k, dx in enumerate((-0.145, -0.085, -0.01, 0.05, 0.108, 0.162)):
        b.box((dx, y_pos + sgn * 0.017, z_pos), (0.034 if k > 0 else 0.042, 0.006, 0.072), m["plate_white"])


def _audi_saloon(b, m, paint):
    """Hero smooth-lofted Audi A4L saloon (SYQ_01_axis foreground outbound car!) with shark-fin, L-LED tail clusters & dual exhausts."""
    w, half, r_w, z_sill, z_belt, z_top = 0.915, 2.34, 0.328, 0.155, 0.855, 1.445
    axles = (-1.38, 1.35)
    _skirt(b, m, paint, paint, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.23)

    # Smooth sculpted lower body, sloped front hood & subtle rear trunk decklid lip
    _shell(
        b,
        paint,
        (
            (0.39, w - 0.03, -half + 0.01, half - 0.015, 0.32),
            (0.58, w - 0.015, -half + 0.05, half + 0.01, 0.30),
            (0.72, w - 0.032, -half + 0.25, half - 0.03, 0.26),
            (0.81, w - 0.052, -1.62, half - 0.06, 0.22),
            (z_belt + 0.085, w - 0.076, -1.16, 1.90, 0.18),
        ),
        corners=6,
    )
    # Interior seats, headrests, dashboard & steering wheel visible through front/rear glass
    for sy in (-0.06, 0.82):
        for sx in (-0.36, 0.36):
            b.box((sx, sy, z_belt + 0.11), (0.40, 0.12, 0.38), m["seat"])
            b.box((sx, sy + 0.02, z_belt + 0.34), (0.21, 0.08, 0.13), m["liner"])
    b.box((0.0, -0.88, z_belt + 0.02), (1.42, 0.36, 0.20), m["dash"])
    b.box((0.0, 1.46, z_belt + 0.08), (1.36, 0.42, 0.06), m["dash"])

    # Transmissive fastback glass greenhouse + smooth painted roof + shark-fin antenna
    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.082, w - 0.088, -1.19, 1.82, 0.16),
            (z_top - 0.180, w - 0.138, -0.68, 1.32, 0.18),
            (z_top - 0.062, w - 0.198, -0.38, 0.92, 0.18),
        ),
        corners=6,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.078, w - 0.184, -0.41, 0.95, 0.18),
            (z_top - 0.032, w - 0.210, -0.34, 0.88, 0.17),
            (z_top, w - 0.340, -0.22, 0.74, 0.11),
        ),
        corners=6,
    )
    b.beam((0.0, 0.72, z_top - 0.01), (0.0, 0.86, z_top + 0.065), 0.038, 0.045, paint)

    for d in (-1, 1):
        wb, wt = d * (w - 0.080), d * (w - 0.188)
        b.beam((wb, -1.15, z_belt + 0.09), (wt, -0.40, z_top - 0.056), 0.078, 0.075, paint)
        b.beam((wb, 0.33, z_belt + 0.085), (wt, 0.31, z_top - 0.058), 0.105, 0.066, m["liner"])
        b.beam((wb, 1.72, z_belt + 0.09), (wt, 0.88, z_top - 0.054), 0.132, 0.120, paint)
        b.beam((wb, -1.14, z_belt + 0.086), (wb, 1.72, z_belt + 0.086), 0.020, 0.016, m["chrome"])
        b.beam((d * (w - 0.045), -0.97, z_belt + 0.09), (d * (w + 0.10), -0.96, z_belt + 0.17), 0.046, 0.044, m["liner"])
        b.cylinder((d * (w - 0.015), -0.97, z_belt + 0.18), (d * (w + 0.155), -0.99, z_belt + 0.186), 0.054, paint, 10, r2=0.044)
        for yh in (0.16, 1.02):
            b.box((d * w, yh, z_belt - 0.09), (0.022, 0.15, 0.026), m["chrome"])
        # Proud front projector headlamps
        b.beam((d * 0.38, -half + 0.02, 0.61), (d * (w - 0.12), -half + 0.18, 0.65), 0.095, 0.135, m["headlamp"])
        # Signature Audi A4L wide wrap-around L-shaped ruby-red LED tail-lamp clusters + clear reverse bar!
        b.beam((d * 0.32, half - 0.002, 0.78), (d * (w - 0.12), half - 0.05, 0.81), 0.085, 0.125, m["taillamp"])
        b.beam((d * (w - 0.11), half - 0.05, 0.81), (d * (w - 0.02), half - 0.28, 0.83), 0.078, 0.135, m["taillamp"])
        b.beam((d * 0.36, half + 0.008, 0.755), (d * (w - 0.16), half - 0.038, 0.775), 0.032, 0.032, m["headlamp"])
        # Dual chrome exhaust tailpipes & red bumper reflectors
        b.cylinder((d * 0.56, half - 0.06, 0.28), (d * 0.56, half + 0.02, 0.28), 0.044, m["chrome"], 14)
        b.cylinder((d * 0.56, half - 0.04, 0.28), (d * 0.56, half + 0.025, 0.28), 0.034, m["liner"], 12)
        b.box((d * 0.64, half + 0.004, 0.36), (0.20, 0.018, 0.028), m["taillamp"])

    # Audi hexagonal singleframe front grille + rear diffuser valence + trunk plate pocket & four-rings badge
    b.box((0.0, -half + 0.01, 0.55), (0.86, 0.055, 0.24), m["liner"])
    for k in range(5):
        b.box((0.0, -half - 0.022, 0.46 + k * 0.042), (0.80, 0.014, 0.014), m["chrome"])
    b.box((0.0, half - 0.01, 0.30), (1.26, 0.045, 0.11), m["plastic_trim"])
    b.box((0.0, half + 0.014, 0.34), (1.18, 0.014, 0.018), m["chrome"])
    for r_i in range(4):
        rx = -0.069 + r_i * 0.046
        b.cylinder((rx, half + 0.002, 0.86), (rx, half + 0.012, 0.86), 0.026, m["chrome"], 12)
    _license_plate(b, m, -half - 0.022, 0.38, facing_front=True)
    _license_plate(b, m, half - 0.002, 0.72, facing_front=False)


def _range_rover_suv(b, m, paint):
    """Smooth-lofted gloss-black Range Rover luxury SUV with clamshell sloped hood & floating roof pillars (SYQ_01_axis!)."""
    w, half, r_w, z_sill, z_belt, z_top = 0.96, 2.42, 0.375, 0.22, 1.04, 1.79
    axles = (-1.44, 1.40)
    _skirt(b, m, paint, m["plastic_trim"], (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.25)

    # Smooth downward-sloped clamshell Range Rover hood (zero flat front cliff!)
    _shell(
        b,
        paint,
        (
            (0.46, w - 0.03, -half + 0.01, half - 0.02, 0.30),
            (0.68, w - 0.015, -half + 0.06, half - 0.02, 0.28),
            (0.84, w - 0.030, -half + 0.22, half - 0.03, 0.25),
            (0.96, w - 0.048, -1.68, half - 0.05, 0.22),
            (z_belt + 0.07, w - 0.065, -1.24, half - 0.09, 0.19),
        ),
        corners=6,
    )
    # 3D interior seats, headrests, dashboard & steering wheel
    for sy in (-0.12, 0.84):
        for sx in (-0.38, 0.38):
            b.box((sx, sy, z_belt + 0.12), (0.42, 0.14, 0.42), m["seat"])
            b.box((sx, sy + 0.02, z_belt + 0.38), (0.22, 0.08, 0.14), m["liner"])
    b.box((0.0, -0.96, z_belt + 0.02), (1.48, 0.36, 0.22), m["dash"])

    # Signature Range Rover floating-pillar wraparound glass greenhouse + flat cantilevered roof
    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.068, w - 0.076, -1.25, half - 0.12, 0.16),
            (z_top - 0.16, w - 0.128, -0.68, half - 0.20, 0.16),
            (z_top - 0.055, w - 0.165, -0.46, half - 0.26, 0.15),
        ),
        corners=6,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.070, w - 0.148, -0.50, half - 0.22, 0.15),
            (z_top - 0.022, w - 0.178, -0.44, half - 0.26, 0.14),
            (z_top, w - 0.250, -0.34, half - 0.34, 0.11),
        ),
        corners=6,
    )
    for d in (-1, 1):
        wb, wt = d * (w - 0.072), d * (w - 0.158)
        for yb, yt in ((-1.22, -0.48), (0.24, 0.24), (1.16, 1.12), (half - 0.15, half - 0.25)):
            b.beam((wb, yb, z_belt + 0.07), (wt, yt, z_top - 0.055), 0.065, 0.095, m["liner"])
        b.beam((wb, -1.22, z_belt + 0.072), (wb, half - 0.13, z_belt + 0.072), 0.024, 0.022, m["chrome"])
        # Side gill trim on front doors
        b.box((d * w, -0.72, 0.78), (0.018, 0.22, 0.34), m["alloy"])
        b.beam((d * (w - 0.045), -0.98, z_belt + 0.08), (d * (w + 0.11), -0.96, z_belt + 0.16), 0.05, 0.05, m["liner"])
        b.box((d * (w + 0.12), -0.95, z_belt + 0.18), (0.11, 0.15, 0.14), paint)
        # Signature Range Rover rectangular crystal LED headlamps + vertical rear tail lamps
        b.beam((d * 0.46, -half + 0.02, 0.79), (d * (w - 0.08), -half + 0.18, 0.83), 0.11, 0.165, m["headlamp"])
        b.box((d * (w - 0.10), half - 0.03, 0.88), (0.14, 0.08, 0.36), m["taillamp"])

    # Perforated silver/chrome Range Rover grille + silver front skid plate
    b.box((0.0, -half + 0.01, 0.80), (0.92, 0.055, 0.18), m["liner"])
    for gz in (0.75, 0.80, 0.85):
        b.box((0.0, -half - 0.020, gz), (0.86, 0.016, 0.024), m["alloy"])
    b.box((0.0, -half - 0.008, 0.36), (1.08, 0.045, 0.12), m["alloy"])
    _license_plate(b, m, -half - 0.024, 0.52, facing_front=True)
    _license_plate(b, m, half + 0.010, 0.84, facing_front=False)


def _touring_motorcyclist(scope, m):
    """High-craft BMW R1250RT-style touring motorcycle & articulated rider inbound on left carriageway (SYQ_01_axis!)."""
    # 24-seg pneumatic front & rear tyres grounded at Z=0.000 (zc = r + r_tube!)
    r_rim, r_tube = 0.255, 0.058
    zc = r_rim + r_tube
    for yw in (-0.74, 0.72):
        for i in range(24):
            a0, a1 = i * tau / 24.0, (i + 1) * tau / 24.0
            scope.cylinder(
                (0.0, yw + r_rim * cos(a0), zc + r_rim * sin(a0)),
                (0.0, yw + r_rim * cos(a1), zc + r_rim * sin(a1)),
                r_tube, m["rubber"], 10,
            )
            ri = r_rim - 0.048
            scope.cylinder(
                (0.0, yw + ri * cos(a0), zc + ri * sin(a0)),
                (0.0, yw + ri * cos(a1), zc + ri * sin(a1)),
                0.018, m["alloy"], 6,
            )
        scope.cylinder((-0.055, yw, zc), (0.055, yw, zc), 0.055, m["alloy"], 12)
        for sx in (-0.042, 0.042):
            scope.cylinder((sx, yw, zc), (sx + (0.008 if sx > 0 else -0.008), yw, zc), 0.145, m["disc"], 16)
        for sp in range(5):
            sa = sp * tau / 5.0
            scope.beam((0.0, yw, zc), (0.0, yw + (r_rim - 0.05) * cos(sa), zc + (r_rim - 0.05) * sin(sa)), 0.024, 0.022, m["alloy"])

    # Front mudguard, twin telescopic chrome forks & boxer engine cylinder heads
    for i in range(5, 14):
        a0, a1 = i * pi / 14.0, (i + 1) * pi / 14.0
        rm = r_rim + r_tube + 0.025
        scope.cylinder((0.0, -0.74 + rm * cos(a0), zc + rm * sin(a0)), (0.0, -0.74 + rm * cos(a1), zc + rm * sin(a1)), 0.055, m["obsidian"], 8)
    for sx in (-0.095, 0.095):
        scope.cylinder((sx, -0.74, zc), (sx * 0.9, -0.40, 0.98), 0.026, m["chrome"], 8)
    scope.box((0.0, -0.08, 0.44), (0.64, 0.36, 0.24), m["alloy"])
    for side in (-1, 1):
        scope.cylinder((side * 0.33, -0.10, 0.43), (side * 0.38, -0.10, 0.45), 0.11, m["obsidian"], 10)
        scope.cylinder((side * 0.16, 0.10, 0.34), (side * 0.21, 0.86, 0.44), 0.044, m["chrome"], 10)

    # Sculpted aerodynamic touring fairing, fuel tank, clear tall windscreen, twin LED headlamps & hard panniers
    _shell(
        scope,
        m["obsidian"],
        (
            (0.36, 0.18, -0.48, 0.68, 0.08),
            (0.68, 0.28, -0.74, 0.82, 0.12),
            (0.94, 0.31, -0.76, 0.36, 0.13),
            (1.06, 0.20, -0.62, -0.04, 0.09),
        ),
        corners=5,
    )
    # Curved polycarbonate touring windscreen & twin crystal headlamps + mirrors
    scope.beam((0.0, -0.66, 1.00), (0.0, -0.48, 1.34), 0.42, 0.018, m["windscreen"])
    for side in (-1, 1):
        scope.cylinder((side * 0.11, -0.73, 0.86), (side * 0.12, -0.78, 0.86), 0.068, m["headlamp"], 12)
        scope.box((side * 0.36, -0.58, 0.98), (0.11, 0.08, 0.08), m["obsidian"])
        # Sculpted hard touring side panniers + silver trim
        _shell(
            scope.child((side * 0.29, 0.56, 0.0)),
            m["obsidian"],
            (
                (0.50, 0.11, -0.24, 0.24, 0.05),
                (0.68, 0.13, -0.28, 0.26, 0.06),
                (0.84, 0.10, -0.24, 0.24, 0.05),
            ),
            corners=4,
        )
        scope.box((side * 0.425, 0.56, 0.68), (0.012, 0.42, 0.05), m["silver"])
        scope.beam((0.0, -0.40, 0.98), (side * 0.36, -0.30, 1.03), 0.024, 0.024, m["chrome"])

    # Rear top trunk box + red tail lamp
    _shell(
        scope.child((0.0, 0.84, 0.0)),
        m["obsidian"],
        ((0.86, 0.22, -0.18, 0.20, 0.08), (1.02, 0.24, -0.20, 0.22, 0.09), (1.14, 0.19, -0.16, 0.18, 0.07)),
        corners=4,
    )
    scope.box((0.0, 1.05, 0.98), (0.24, 0.03, 0.07), m["taillamp"])

    # Articulated touring rider (boots on pegs, knees gripping tank, hi-vis winter jacket, arms to grips, white modular helmet + dark visor)
    for side in (-1, 1):
        scope.cylinder((side * 0.14, 0.08, 0.84), (side * 0.19, -0.12, 0.58), 0.082, m["rider_pants"], 8, r2=0.066)
        scope.cylinder((side * 0.19, -0.12, 0.58), (side * 0.18, 0.02, 0.35), 0.064, m["rider_pants"], 8, r2=0.050)
        scope.box((side * 0.18, -0.04, 0.32), (0.095, 0.21, 0.08), m["rubber"])
        sh = (side * 0.20, 0.02, 1.27)
        el = (side * 0.27, -0.14, 1.11)
        hd = (side * 0.33, -0.30, 1.03)
        scope.cylinder(sh, el, 0.072, m["rider_jacket"], 8, r2=0.056)
        scope.cylinder(el, hd, 0.054, m["rider_jacket"], 8, r2=0.038)
        scope.cylinder(hd, (hd[0], hd[1] - 0.03, hd[2]), 0.038, m["obsidian"], 8)

    _shell(
        scope,
        m["rider_jacket"],
        (
            (0.80, 0.185, -0.06, 0.24, 0.08),
            (1.04, 0.205, -0.10, 0.22, 0.09),
            (1.27, 0.220, -0.12, 0.18, 0.09),
            (1.34, 0.145, -0.09, 0.11, 0.06),
        ),
        corners=4,
    )
    # Reflective silver chest stripe + modular white full-face helmet & dark tinted shield
    scope.box((0.0, -0.115, 1.14), (0.34, 0.02, 0.05), m["silver"])
    _shell(
        scope,
        m["helmet_white"],
        (
            (1.35, 0.105, -0.14, 0.10, 0.075),
            (1.46, 0.122, -0.16, 0.12, 0.090),
            (1.56, 0.115, -0.14, 0.11, 0.085),
            (1.61, 0.075, -0.10, 0.07, 0.055),
        ),
        corners=5,
    )
    scope.box((0.0, -0.155, 1.47), (0.19, 0.035, 0.085), m["liner"])


def build_traffic(ir, root):
    """Place G101 outbound & inbound vehicles matching SYQ_01_axis, step_18_f1 & step_20_r1."""
    m = _traffic_palette(ir)

    # 1. Outbound (+Y, yaw=pi so detailed rear Audi tail-lamps, dual exhausts & plates face Main camera!)
    _audi_saloon(root.child((-2.85, 22.8, 0.0), pi), m, m["pearl_white"])
    _audi_saloon(root.child((-0.30, 66.5, 0.0), pi), m, m["pearl_white"])
    _range_rover_suv(root.child((-3.45, 108.0, 0.0), pi), m, m["silver"])
    _audi_saloon(root.child((2.85, 138.0, 0.0), pi), m, m["pearl_white"])

    # 2. Inbound (-Y, yaw=0.0 on left carriageway lx in [-19.6, -7.4], approaching Main camera!)
    _touring_motorcyclist(root.child((-12.45, 26.2, 0.0), 0.04), m)
    _range_rover_suv(root.child((-10.80, 38.5, 0.0), 0.0), m, m["obsidian"])
    _audi_saloon(root.child((-14.60, 74.0, 0.0), 0.0), m, m["pearl_white"])
    _audi_saloon(root.child((-10.65, 112.0, 0.0), 0.0), m, m["graphite"])
