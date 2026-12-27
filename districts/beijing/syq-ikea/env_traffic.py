"""GTA / zgc / R72 1080p64 Environment & Traffic for BJ03 C04 syq-ikea (Siyuanqiao & IKEA Megastore).

Upgrades Wave-1 to smooth plan-section lofted vehicles (gloss-black Audi A6L saloon, metallic
burgundy-maroon SUV, champagne-silver MPV, high-roof white transit van & multi-lane underpass
stream — zero box cars!), thousands-of-blades 3D folded-sprig winter boxwood hedges (zero cube
hedges!), multi-joint crooked whitewashed winter deciduous trees, 22-whorl organic pines/junipers,
foreground SW-island Dongfengbeiqiao/G101/Siyuanqiao schematic interchange cantilever sign gantry,
cell-tower monopole + diagonal overhead telecom cable bundle, and curved twin-arm highway lamps.

Local frame:
  origin = (-135.0, 7191.0, 0.0), rotation_deg = -42.0
  +X = 132 deg SE along North 4th Ring Rd toward Siyuan West Bridge
  +Y = 42 deg NE across North 4th Ring Rd toward IKEA megastore
  Safe local bounds: lx in [-146.0, +91.2], ly in [-27.5, +79.8] (max wx <= -13.8 m < 0.0).
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


# ==============================================================================
# 1. RING-ROAD GANTRY, LAMPS, TELECOM MONOPOLE/WIRES, 3D HEDGES & WINTER TREES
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


def _grow_crooked_limb(verts, faces, mats, p0, az, pitch, length, r0, depth, rng, wood_mat, twig_mat):
    """Recursive multi-joint crooked 3D woody winter branch (zero straight sticks)."""
    n_segs = 3 if depth >= 2 else 2
    cur, cur_az, cur_p, cur_r = p0, az, pitch, r0
    seg_l = length / n_segs
    for s in range(n_segs):
        cur_az += rng.uniform(-0.32, 0.32)
        cur_p = max(-0.38, min(1.24, cur_p + rng.uniform(-0.22, 0.28)))
        dl = seg_l * rng.uniform(0.85, 1.15)
        nxt = (
            cur[0] + dl * cos(cur_az) * cos(cur_p),
            cur[1] + dl * sin(cur_az) * cos(cur_p),
            cur[2] + dl * sin(cur_p),
        )
        nxt_r = cur_r * (0.72 if depth > 0 else 0.46)
        sides = 6 if cur_r > 0.026 else (5 if cur_r > 0.012 else 4)
        _append_tube(verts, faces, mats, cur, nxt, cur_r, max(0.0024, nxt_r), sides, wood_mat if cur_r > 0.015 else twig_mat)
        if depth > 0 and (s > 0 or rng.random() < 0.75):
            side = 1.0 if ((s + depth) % 2 == 0) else -1.0
            _grow_crooked_limb(
                verts, faces, mats, nxt,
                cur_az + side * rng.uniform(0.40, 0.88),
                cur_p + rng.uniform(-0.24, 0.32),
                length * rng.uniform(0.52, 0.74),
                nxt_r * 0.78, depth - 1, rng, wood_mat, twig_mat,
            )
        cur, cur_r = nxt, nxt_r
    if depth > 0:
        for side in (-1.0, 1.0):
            _grow_crooked_limb(
                verts, faces, mats, cur,
                cur_az + side * rng.uniform(0.30, 0.68),
                cur_p + rng.uniform(-0.22, 0.32),
                length * rng.uniform(0.46, 0.66),
                cur_r * 0.80, depth - 1, rng, wood_mat, twig_mat,
            )


def _whitewashed_winter_tree(scope, rng, bark_dark, bark_wash, red_band, wood_mat, twig_mat, *, scale=1.0, detail=2):
    """Beijing winter street tree with whitewashed lower trunk (涂白树干) & lacy crooked upper crown."""
    sc = scale * rng.uniform(0.92, 1.08)
    az = rng.random() * tau
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.04 * cos(az), 0.04 * sin(az), 0.65 * sc)
    p2 = (0.09 * cos(az), 0.09 * sin(az), 1.24 * sc)
    p3 = (0.16 * cos(az + 0.25), 0.16 * sin(az + 0.25), rng.uniform(2.95, 3.65) * sc)
    scope.cylinder(p0, p1, 0.21 * sc, bark_wash, 10, r2=0.175 * sc)
    scope.cylinder(p1, p2, 0.175 * sc, bark_wash, 10, r2=0.152 * sc)
    scope.cylinder(p2, (p2[0], p2[1], p2[2] + 0.045), 0.154 * sc, red_band, 10, r2=0.150 * sc)
    scope.cylinder((p2[0], p2[1], p2[2] + 0.045), p3, 0.148 * sc, bark_dark, 9, r2=0.115 * sc)
    for k in range(4):
        ra = az + k * tau / 4.0
        scope.cylinder((0.34 * sc * cos(ra), 0.34 * sc * sin(ra), 0.01), (0.05 * sc * cos(ra), 0.05 * sc * sin(ra), 0.28 * sc), 0.024 * sc, bark_wash, 6, r2=0.072 * sc)

    tv, tf, tm = [], [], []
    last = p3
    n_boughs = 7 if detail >= 2 else 5
    for i in range(n_boughs):
        hf = (i + 0.5) / n_boughs
        a = az + 2.39996 * i + rng.uniform(-0.22, 0.22)
        joint = (last[0] + 0.10 * cos(a * 0.5), last[1] + 0.10 * sin(a * 0.5), p3[2] + sc * (0.20 + 2.95 * hf))
        scope.cylinder(last, joint, max(0.034, (0.110 - 0.066 * hf) * sc), bark_dark, 8, r2=max(0.026, (0.098 - 0.064 * hf) * sc))
        last = joint
        _grow_crooked_limb(
            tv, tf, tm, joint, a, rng.uniform(0.36, 0.86),
            sc * (2.55 - 0.78 * hf) * rng.uniform(0.88, 1.12),
            max(0.026, (0.074 - 0.030 * hf) * sc),
            depth=detail, rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
        )
    if tf:
        scope.mesh(tv, tf, tm)


def _organic_conifer(scope, rng, bark, pine_mats, *, scale=1.0):
    """20-whorl organic winter pine/juniper clump screening lower IKEA tree belt (step_22 & step_30!)."""
    h = rng.uniform(4.4, 6.4) * scale
    scope.cylinder((0.0, 0.0, 0.0), (0.03, -0.02, h * 0.65), 0.14 * scale, bark, 8, r2=0.065 * scale)
    scope.cylinder((0.03, -0.02, h * 0.65), (0.01, 0.01, h * 0.94), 0.065 * scale, bark, 6, r2=0.018 * scale)
    verts, faces, mats = [], [], []
    n_whorls = 20
    for k in range(n_whorls):
        t = k / n_whorls
        zc = h * (0.16 + 0.80 * t)
        rad = (1.38 - 0.96 * t) * scale * rng.uniform(0.84, 1.16)
        n_sprays = 7 if t < 0.68 else 5
        base_az = rng.random() * tau
        for j in range(n_sprays):
            az = base_az + j * tau / n_sprays + rng.uniform(-0.25, 0.25)
            r_mid = rad * rng.uniform(0.45, 0.98)
            cx, cy = r_mid * cos(az), r_mid * sin(az)
            cz = zc + rng.uniform(-0.14, 0.18) * scale
            for sub in range(3):
                sa_az = az + (sub - 1) * 0.48
                span = rng.uniform(0.28, 0.50) * scale * (1.12 - 0.42 * t)
                ux, uy = cos(sa_az), sin(sa_az)
                wx, wy = -uy, ux
                ox, oy, oz = cx + 0.14 * ux, cy + 0.14 * uy, cz + 0.04 * sub
                v0 = len(verts)
                verts.extend((
                    (ox - 0.28 * span * ux, oy - 0.28 * span * uy, oz - 0.14 * span),
                    (ox + 0.32 * span * ux + 0.48 * span * wx, oy + 0.32 * span * uy + 0.48 * span * wy, oz + 0.06 * span),
                    (ox + 0.88 * span * ux, oy + 0.88 * span * uy, oz + rng.uniform(-0.08, 0.22) * span),
                    (ox + 0.30 * span * ux - 0.48 * span * wx, oy + 0.30 * span * uy - 0.48 * span * wy, oz + 0.05 * span),
                    (ox + 0.18 * span * ux, oy + 0.18 * span * uy, oz + 0.38 * span),
                ))
                faces.extend(((v0, v0 + 1, v0 + 2), (v0, v0 + 2, v0 + 3), (v0 + 1, v0 + 4, v0 + 2), (v0 + 2, v0 + 4, v0 + 3)))
                mp = pine_mats[(k + j + sub) % len(pine_mats)]
                mats.extend((mp, mp, pine_mats[(k + j + sub + 1) % len(pine_mats)], mp))
    scope.mesh(verts, faces, mats)


def _organic_hedge_strip(root, rng, leaf_mats, x0, x1, y_mid, z_base=0.18, width=0.88, height=0.74, step_x=0.12):
    """Thousands of 3D folded pentagon winter boxwood leaf sprigs + double-layered end caps (ZERO cube hedges!)."""
    length = x1 - x0
    # Recessed dark inner core completely hidden inside 3D foliage mantle
    root.box((0.5 * (x0 + x1), y_mid, z_base + 0.40 * height), (max(0.2, length - 0.36), max(0.2, width - 0.34), height * 0.66), leaf_mats[0])
    verts, faces, tones = [], [], []
    nx = max(10, int(length / step_x))
    nz = max(4, int(height / 0.12))
    ny = max(4, int(width / 0.13))
    hw = 0.5 * width

    def add_sprig(px, py, pz, az, tilt, span, tb=0):
        ca, sa = cos(az), sin(az)
        wx, wy = -0.38 * span * sa, 0.38 * span * ca
        k = len(verts)
        for f, w, sag in ((0.0, 0.0, 0.0), (0.35, -0.92, 0.07), (0.54, 0.94, 0.09), (0.78, -0.58, 0.10), (1.0, 0.08, -0.14)):
            verts.append((px + span * ca * f + wx * w, py + span * sa * f + wy * w, pz + span * (tilt * f + 0.22 * w + sag)))
        faces.extend(((k, k + 1, k + 2), (k + 1, k + 3, k + 2), (k + 2, k + 3, k + 4)))
        m0 = leaf_mats[(tb + rng.randrange(2)) % len(leaf_mats)]
        m1 = leaf_mats[(tb + 1 + rng.randrange(2)) % len(leaf_mats)]
        tones.extend((m0, m0, m1))

    for ix in range(nx):
        xx = x0 + (ix + 0.5) * (length / nx) + rng.uniform(-0.04, 0.04)
        top_jit = 0.05 * sin(ix * 0.37) + rng.uniform(-0.03, 0.03)
        for side, baz in ((-1.0, -0.5 * pi), (1.0, 0.5 * pi)):
            for iz in range(nz):
                zz = z_base + 0.05 + (iz + 0.5) * ((height + top_jit - 0.05) / nz)
                add_sprig(xx, y_mid + side * (hw - 0.06) + rng.uniform(-0.03, 0.03), zz, baz + rng.uniform(-0.65, 0.65), rng.uniform(-0.2, 0.45), rng.uniform(0.12, 0.18), 1)
        for iy in range(ny):
            yy = y_mid - hw + 0.06 + (iy + 0.5) * ((width - 0.12) / ny)
            add_sprig(xx, yy, z_base + height + top_jit - 0.04, rng.random() * tau, rng.uniform(0.2, 0.72), rng.uniform(0.12, 0.18), 2)

    # Double-layered end caps completely hiding inner core at both x0 and x1!
    for end_x, baz in ((x0 + 0.04, pi), (x1 - 0.04, 0.0)):
        for iy in range(ny + 2):
            yy = y_mid - hw + (iy + 0.5) * (width / (ny + 2))
            for iz in range(nz + 1):
                zz = z_base + 0.04 + (iz + 0.5) * ((height - 0.04) / (nz + 1))
                for _ in range(2):
                    add_sprig(end_x + rng.uniform(-0.03, 0.03), yy, zz, baz + rng.uniform(-0.7, 0.7), rng.uniform(-0.15, 0.55), rng.uniform(0.13, 0.19), 2)
    root.mesh(verts, faces, tones)


def _curved_twin_lamp(root, pole_mat, dark_mat, lamp_mat, x, y, z0=0.20, yaw=0.0, height=11.8, single_arm=False):
    """Tapered galvanized curved highway lamppost (foreground SW island hero pole in step_22 & step_28!)."""
    p = root.child((x, y, z0), yaw)
    p.box((0.0, 0.0, 0.025), (0.44, 0.44, 0.05), dark_mat)
    for k in range(4):
        ang = (k + 0.5) * tau / 4.0
        p.cylinder((0.16 * cos(ang), 0.16 * sin(ang), 0.05), (0.16 * cos(ang), 0.16 * sin(ang), 0.08), 0.015, dark_mat, 6)
    p.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, height - 1.65), 0.148, pole_mat, 16, r2=0.080)
    sides = (1.0,) if single_arm else (-1.0, 1.0)
    for side in sides:
        pts = (
            (0.0, 0.0, height - 1.90),
            (0.0, side * 0.62, height - 0.86),
            (0.0, side * 1.62, height - 0.20),
            (0.0, side * 2.52, height),
        )
        for a, b in zip(pts, pts[1:]):
            p.cylinder(a, b, 0.056, pole_mat, 10, r2=0.044)
        p.box((0.0, side * 2.74, height + 0.01), (0.28, 0.68, 0.10), dark_mat)
        p.box((0.0, side * 2.74, height - 0.045), (0.22, 0.56, 0.024), lamp_mat)


def _foreground_interchange_gantry(root, steel_galv, steel_dark, sign_blue, sign_red, sign_white):
    """Galvanized cantilever schematic interchange sign on central median at (39.5, 19.3) framing right of Main & Offset!

    At yaw = -pi/2: local (-X) -> +Y_world NE over NW-bound mainline (ly=19.3..25.0);
    local (-Y) -> -X_world facing oncoming Main & Offset cameras!
    """
    g = root.child((39.5, 19.30, 0.20), -pi * 0.5)
    # Heavy base plate + 8 triangular radial anchor stiffener gussets + bolts (step_28_f2!)
    g.box((0.0, 0.0, 0.025), (0.72, 0.72, 0.05), steel_galv)
    for k in range(8):
        ang = k * tau / 8.0
        ca, sa = cos(ang), sin(ang)
        g.beam((0.18 * ca, 0.18 * sa, 0.26), (0.29 * ca, 0.29 * sa, 0.05), 0.022, 0.10, steel_galv)
        g.cylinder((0.28 * ca, 0.28 * sa, 0.05), (0.28 * ca, 0.28 * sa, 0.09), 0.018, steel_dark, 6)

    g.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 7.85), 0.205, steel_galv, 20, r2=0.165)
    g.cylinder((0.0, 0.0, 7.85), (0.0, 0.0, 7.92), 0.18, steel_galv, 18, r2=0.06)

    # Twin horizontal cantilever arms reaching left in local frame (-X -> +Y_world NE over mainline!)
    for z_arm in (5.68, 7.18):
        g.cylinder((0.0, 0.0, z_arm - 0.16), (0.0, 0.0, z_arm + 0.16), 0.22, steel_galv, 20)
        for sy in (-0.24, 0.24):
            g.box((0.0, sy, z_arm), (0.14, 0.08, 0.28), steel_galv)
        g.cylinder((0.35, 0.0, z_arm), (-5.65, 0.0, z_arm), 0.098, steel_galv, 16)
        g.cylinder((0.35, 0.0, z_arm), (0.40, 0.0, z_arm), 0.11, steel_dark, 14)

    for xp in (-1.45, -2.45, -3.45, -4.45, -5.35):
        g.box((xp, -0.105, 6.42), (0.075, 0.055, 2.58), steel_galv)
        for z_arm in (5.68, 7.18):
            g.box((xp, -0.04, z_arm), (0.15, 0.14, 0.16), steel_dark)

    # Highway-blue schematic interchange board facing -Y_local (= -X_world oncoming cameras!)
    bw, bh, zc, xc = 4.35, 2.68, 6.42, -3.40
    g.box((xc, -0.142, zc), (bw + 0.06, 0.028, bh + 0.06), steel_dark)
    g.box((xc, -0.162, zc), (bw, 0.022, bh), sign_white)
    g.box((xc, -0.176, zc), (bw - 0.11, 0.016, bh - 0.11), sign_blue)

    # Top destination, G101 red highway shields, schematic cloverleaf diagram & bottom "前方100m 四元桥" (step_28_f2!)
    g.text_3d("东风北桥", (xc, -0.192, zc + 0.98), 0.30, sign_white, local_yaw=0.0, max_width=1.45, depth=0.020)
    # Red G101 shields on left & right
    for sx, zy in ((xc - 1.48, zc - 0.05), (xc + 1.38, zc + 0.38)):
        g.box((sx, -0.188, zy), (0.82, 0.012, 0.36), sign_white)
        g.box((sx, -0.193, zy), (0.76, 0.010, 0.30), sign_red)
        g.text_3d("G101", (sx, -0.200, zy - 0.02), 0.20, sign_white, local_yaw=0.0, max_width=0.70, depth=0.016)
    g.text_3d("机场高速", (xc - 1.45, -0.192, zc + 0.38), 0.22, sign_white, local_yaw=0.0, max_width=1.10, depth=0.018)
    g.text_3d("霄云路", (xc + 1.38, -0.192, zc - 0.18), 0.24, sign_white, local_yaw=0.0, max_width=1.05, depth=0.018)
    g.text_3d("前方 100m 四元桥", (xc, -0.192, zc - 1.02), 0.27, sign_white, local_yaw=0.0, max_width=2.55, depth=0.020)

    # White cloverleaf interchange trunk, cross-over & loop ramps in center of board
    g.box((xc, -0.190, zc - 0.02), (0.11, 0.014, 1.45), sign_white)
    g.box((xc, -0.190, zc + 0.06), (1.45, 0.014, 0.09), sign_white)
    for loop_cx, loop_cz in ((xc - 0.28, zc + 0.32), (xc + 0.28, zc - 0.24)):
        for i in range(14):
            a0, a1 = i * tau / 14.0, (i + 1) * tau / 14.0
            rl = 0.22
            g.beam(
                (loop_cx + rl * cos(a0), -0.190, loop_cz + rl * sin(a0)),
                (loop_cx + rl * cos(a1), -0.190, loop_cz + rl * sin(a1)),
                0.045, 0.014, sign_white,
            )


def _telecom_monopole_and_diagonal_cables(root, steel_galv, antenna_white, wire_mat):
    """Cell-tower monopole near IKEA ramp + diagonal overhead telecom cable bundle across upper sky (step_22 & step_30!)."""
    # Slender galvanized telecom monopole with 3 white sector antennas at (17.8, 48.2)
    m = root.child((17.8, 48.2, 0.16))
    m.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 17.5), 0.20, steel_galv, 14, r2=0.11)
    for z_plat in (15.4, 16.8):
        m.cylinder((0.0, 0.0, z_plat), (0.0, 0.0, z_plat + 0.08), 0.42, steel_galv, 12)
    for k in range(3):
        ang = k * tau / 3.0 + 0.3
        m.box((0.36 * cos(ang), 0.36 * sin(ang), 16.2), (0.18, 0.24, 1.55), antenna_white, local_yaw=ang)

    # Diagonal overhead multi-wire telecom bundle sweeping from upper-right sky (14.2, 8.2, Z=13.5) to NE pole (12.4, 44.5, Z=10.1) per SYQ_01_facade!
    npole = root.child((12.4, 44.5, 0.16))
    npole.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.4), 0.14, steel_galv, 10, r2=0.095)
    npole.beam((-0.55, 0.0, 9.95), (0.55, 0.0, 9.95), 0.06, 0.07, steel_galv)

    wv, wf, wm = [], [], []
    for idx, (dx, dz) in enumerate(((-0.18, 0.14), (-0.06, 0.04), (0.06, -0.02), (0.18, -0.10))):
        p_start = (14.2 + dx, 8.2, 13.55 + dz)
        p_end = (12.4 + dx, 44.5, 10.02 + dz)
        prev = None
        n_seg = 16
        for s in range(n_seg + 1):
            f = s / n_seg
            sag = 0.58 * 4.0 * f * (1.0 - f)
            cur = (
                p_start[0] * (1.0 - f) + p_end[0] * f,
                p_start[1] * (1.0 - f) + p_end[1] * f,
                p_start[2] * (1.0 - f) + p_end[2] * f - sag,
            )
            if prev is not None:
                _append_tube(wv, wf, wm, prev, cur, 0.011 + 0.003 * (idx == 1), 0.011 + 0.003 * (idx == 1), 4, wire_mat)
            prev = cur
    if wf:
        root.mesh(wv, wf, wm)


def build_env(ir, root):
    """Build foreground highway lamps & G101 gantry, 3D-blade hedges, whitewashed winter trees & telecom cables."""
    rng = Random(71004)
    steel_galv = ir.mat("SI_E_Galv", "#bcc2c8", kind="metal", rough=0.30, metal=0.74)
    steel_dark = ir.mat("SI_E_DarkSteel", "#2c3137", kind="metal", rough=0.45, metal=0.56)
    sign_blue = ir.mat("SI_E_SignBlue", "#174f9c", kind="paint", rough=0.30)
    sign_red = ir.mat("SI_E_SignRed", "#b82924", kind="paint", rough=0.32)
    sign_white = ir.mat("SI_E_SignWhite", "#f2f3ef", kind="paint", rough=0.32)
    lamp_emit = ir.mat("SI_E_Lamp", "#f7efd8", rough=0.22, emit=0.95)
    wire_mat = ir.mat("SI_E_Cable", "#1e2125", rough=0.54)

    bark_dark = ir.mat("SI_E_Bark", "#585045", rough=0.89)
    bark_wash = ir.mat("SI_E_BarkWash", "#dfdcd1", rough=0.86)
    red_band = ir.mat("SI_E_WashBand", "#9c382f", rough=0.78)
    wood_mat = ir.mat("SI_E_Wood", "#665b4e", rough=0.86)
    twig_mat = ir.mat("SI_E_Twig", "#4c443b", rough=0.85)
    soil = ir.mat("SI_E_Soil", "#463e33", rough=0.94)
    kerb = ir.mat("SI_E_Kerb", "#8e8c85", rough=0.78)

    hedge_leaves = [
        ir.mat("SI_E_Hedge0", "#2f3825", kind="leaf", rough=0.79),
        ir.mat("SI_E_Hedge1", "#475034", kind="leaf", rough=0.77),
        ir.mat("SI_E_Hedge2", "#5c5d3f", kind="leaf", rough=0.78),
        ir.mat("SI_E_Hedge3", "#6d6647", kind="leaf", rough=0.80),
        ir.mat("SI_E_Hedge4", "#3d482e", kind="leaf", rough=0.76),
    ]
    pines = [
        ir.mat("SI_E_Pine0", "#223522", kind="leaf", rough=0.75),
        ir.mat("SI_E_Pine1", "#2f462c", kind="leaf", rough=0.73),
        ir.mat("SI_E_Pine2", "#3b5434", kind="leaf", rough=0.72),
        ir.mat("SI_E_Pine3", "#293c28", kind="leaf", rough=0.76),
    ]

    # 1. Prominent foreground-right curved twin-arm highway lamppost on SW separator island (at lx=11.5 -> inside Main right foreground while behind Offset eye=[13.5,4.8]!)
    _curved_twin_lamp(root, steel_galv, steel_dark, lamp_emit, 11.5, 5.4, z0=0.20, yaw=0.0, height=11.6)
    for lx_l in (-26.0, -68.0, 58.0):
        _curved_twin_lamp(root, steel_galv, steel_dark, lamp_emit, lx_l, 5.4, z0=0.20, yaw=0.0, height=11.8)
    # Single-arm tall streetlight poles along NE separator / IKEA frontage (shifted -4.8 -> -0.6 so zero pole crosses 'IKEA'!)
    for lx_r in (-32.0, -0.6, 16.5, 38.5):
        _curved_twin_lamp(root, steel_galv, steel_dark, lamp_emit, lx_r, 32.7, z0=0.18, yaw=0.0, height=11.5, single_arm=(lx_r < 20.0))
    # Overpass deck twin-arm highway light poles (step_22 & step_28!)
    for ly_b in (2.0, 28.0, 54.0):
        _curved_twin_lamp(root, steel_galv, steel_dark, lamp_emit, 55.8, ly_b, z0=8.95, yaw=pi * 0.5, height=8.6)

    # 2. Central-median schematic interchange cantilever sign (东风北桥 / G101 / 四元桥 framing right of Main & Offset!)
    _foreground_interchange_gantry(root, steel_galv, steel_dark, sign_blue, sign_red, sign_white)

    # 3. Telecom monopole mast + diagonal overhead 4-wire telecom bundle across upper sky (step_22 & step_30!)
    _telecom_monopole_and_diagonal_cables(root, steel_galv, sign_white, wire_mat)

    # 4. Taller 3D-blade winter boxwood hedge ribbons along NE separator (height=1.08m clearly visible above W-beam rail per step_22 & step_30!)
    _organic_hedge_strip(root, Random(71011), hedge_leaves, -48.0, 4.8, 32.7, z_base=0.18, width=0.92, height=1.08, step_x=0.13)
    _organic_hedge_strip(root, Random(71012), hedge_leaves, 22.5, 36.2, 32.7, z_base=0.18, width=0.88, height=0.98, step_x=0.14)

    # 5. Tall airy whitewashed winter deciduous trees (Z=11..14m!) along IKEA frontage + grove behind white-railed bike ramp (step_22 & step_28!)
    tree_x = (
        -52.0, -42.0, -33.0, -25.5, -19.8, -15.2, -10.4, -5.4,
        -0.8, 3.6, 8.2, 13.0, 18.2, 23.8, 29.5, 35.2, 41.0,
    )
    for idx, tx in enumerate(tree_x):
        ty = 44.8 + (idx % 3) * 1.65
        root.box((tx, ty, 0.162), (1.18, 1.18, 0.036), kerb)
        root.box((tx, ty, 0.182), (1.02, 1.02, 0.018), soil)
        # Tall airy winter crowns (1.22..1.52) rising to IKEA parapet while lacy bare twigs let yellow IKEA letters read through!
        sc = rng.uniform(1.16, 1.30) if -15.5 <= tx <= -3.0 else rng.uniform(1.32, 1.56)
        det = 2 if -28.0 <= tx <= 36.0 else 1
        _whitewashed_winter_tree(
            root.child((tx, ty, 0.17)),
            Random(71030 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat,
            scale=sc, detail=det,
        )
    # Additional winter deciduous trees behind the curved white-railed bicycle ramp (replacing deleted boxy mid-rise buildings per step_22 & step_28_f2!)
    for idx, (rx, ry, rsc) in enumerate((
        (14.5, 53.5, 1.48), (22.0, 54.8, 1.42), (30.5, 53.8, 1.36), (38.8, 54.5, 1.32), (46.5, 53.2, 1.28),
    )):
        _whitewashed_winter_tree(
            root.child((rx, ry, 0.16)),
            Random(71120 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat,
            scale=rsc, detail=1,
        )
    # Dark evergreen pine/juniper clumps nestled at base of IKEA tree belt & behind ramp (step_22 & step_28!)
    for idx, (px, py, psc) in enumerate((
        (-22.0, 47.4, 1.02), (-16.2, 48.0, 0.96), (-11.8, 47.6, 0.88),
        (-2.8, 48.2, 0.94), (5.5, 47.8, 1.00), (16.2, 50.8, 1.08),
        (20.6, 51.4, 1.04), (26.8, 51.2, 1.02), (34.5, 50.8, 0.98), (42.5, 50.6, 0.96),
    )):
        _organic_conifer(root.child((px, py, 0.16)), Random(71080 + idx), bark_dark, pines, scale=psc)


# ==============================================================================
# 2. GTA / zgc-GRADE SMOOTH LOFTED RING-ROAD TRAFFIC (AUDI A6L, PRADO SUV, MPV)
# ==============================================================================

def _traffic_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("obsidian", "#181c21", 0.16, 0.44, "paint"),
        ("burgundy", "#5f1620", 0.18, 0.38, "paint"),
        ("pearl_white", "#efeee8", 0.19, 0.16, "paint"),
        ("champagne", "#b9b1a1", 0.21, 0.48, "paint"),
        ("silver", "#c5cacf", 0.20, 0.54, "paint"),
        ("crimson", "#b42525", 0.21, 0.26, "paint"),
        ("graphite", "#3a424c", 0.20, 0.46, "paint"),
        ("rubber", "#1d1f21", 0.78, 0.015, "plain"),
        ("liner", "#13171c", 0.46, 0.06, "plain"),
        ("plastic_trim", "#23272c", 0.54, 0.08, "plain"),
        ("alloy", "#959ca3", 0.25, 0.74, "metal"),
        ("chrome", "#d8e0e5", 0.14, 0.86, "metal"),
        ("disc", "#686d73", 0.36, 0.66, "metal"),
        ("headlamp", "#eef5f9", 0.07, 0.38, "plain"),
        ("taillamp", "#c61e1b", 0.14, 0.16, "paint"),
        ("amber", "#e27b1d", 0.20, 0.16, "paint"),
        ("plate_blue", "#1d4b8f", 0.32, 0.14, "paint"),
        ("plate_white", "#f2f2ee", 0.42, 0.04, "plain"),
        ("seat", "#262c33", 0.66, 0.03, "plain"),
        ("dash", "#1b2026", 0.52, 0.05, "plain"),
    ):
        p[name] = ir.mat("SI_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("SI_T_glass", "#223640", kind="glass", rough=0.08, metal=0.10)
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
    cut = r + 0.032
    knots = [front, front + 0.06, front + 0.16, rear - 0.16, rear - 0.06, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 20.0) for j in range(21))
        knots.extend((y - cut - 0.016, y + cut + 0.016))
    stations = sorted(y for y in knots if front - 1e-4 <= y <= rear + 1e-4)
    inset = 0.24
    # Full-length dark underbody & closed upper wheelhouse boxes (min_z >= z_sill > 0.0!)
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
            edge = [(d * (w - 0.018), axle + cut * cos(j * pi / 20.0), r - 0.005 + cut * sin(j * pi / 20.0)) for j in range(21)]
            for a, c in zip(edge, edge[1:]):
                b.cylinder(a, c, 0.010, m["liner"] if arch_trim == paint else arch_trim, 6)
            b.box((d * (w - 0.12), axle + cut + 0.016, z_sill + 0.018), (0.19, 0.026, 0.16), m["rubber"])
    _wheels(b, m, axles, w, r)


def _license_plate(b, m, y_pos, z_pos, facing_front=True):
    sgn = -1.0 if facing_front else 1.0
    b.box((0.0, y_pos, z_pos), (0.44, 0.022, 0.135), m["liner"])
    b.box((0.0, y_pos + sgn * 0.010, z_pos), (0.43, 0.012, 0.130), m["plate_blue"])
    for k, dx in enumerate((-0.145, -0.085, -0.01, 0.05, 0.108, 0.162)):
        b.box((dx, y_pos + sgn * 0.017, z_pos), (0.034 if k > 0 else 0.042, 0.006, 0.072), m["plate_white"])


def _executive_saloon(b, m, paint):
    """Hero smooth-lofted Audi A6L executive saloon (foreground left of SYQ_01_facade, zero square front fin!)."""
    w, half, r_w, z_sill, z_belt, z_top = 0.92, 2.42, 0.332, 0.155, 0.86, 1.455
    axles = (-1.44, 1.40)
    _skirt(b, m, paint, paint, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.24)
    _shell(
        b,
        paint,
        (
            (0.39, w - 0.03, -half + 0.01, half - 0.015, 0.32),
            (0.58, w - 0.015, -half + 0.06, half + 0.01, 0.30),
            (0.72, w - 0.032, -half + 0.28, half - 0.03, 0.26),
            (0.81, w - 0.052, -1.68, half - 0.06, 0.22),
            (z_belt + 0.085, w - 0.076, -1.20, 1.94, 0.18),
        ),
        corners=6,
    )
    for sy in (-0.08, 0.84):
        for sx in (-0.36, 0.36):
            b.box((sx, sy, z_belt + 0.11), (0.40, 0.12, 0.38), m["seat"])
            b.box((sx, sy + 0.02, z_belt + 0.34), (0.21, 0.08, 0.13), m["liner"])
    b.box((0.0, -0.92, z_belt + 0.02), (1.44, 0.36, 0.20), m["dash"])
    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.082, w - 0.088, -1.22, 1.86, 0.16),
            (z_top - 0.180, w - 0.138, -0.70, 1.36, 0.18),
            (z_top - 0.062, w - 0.198, -0.38, 0.96, 0.18),
        ),
        corners=6,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.078, w - 0.184, -0.41, 0.99, 0.18),
            (z_top - 0.032, w - 0.210, -0.34, 0.92, 0.17),
            (z_top, w - 0.340, -0.22, 0.78, 0.11),
        ),
        corners=6,
    )
    b.beam((0.0, 0.76, z_top - 0.01), (0.0, 0.90, z_top + 0.065), 0.038, 0.045, paint)
    for d in (-1, 1):
        wb, wt = d * (w - 0.080), d * (w - 0.188)
        b.beam((wb, -1.18, z_belt + 0.09), (wt, -0.40, z_top - 0.056), 0.078, 0.075, paint)
        b.beam((wb, 0.34, z_belt + 0.085), (wt, 0.32, z_top - 0.058), 0.105, 0.066, m["liner"])
        b.beam((wb, 1.84, z_belt + 0.09), (wt, 0.94, z_top - 0.054), 0.155, 0.135, paint)
        b.beam((wb, -1.16, z_belt + 0.086), (wb, 1.80, z_belt + 0.086), 0.020, 0.018, m["chrome"])
        b.beam((wb, -1.16, z_belt + 0.092), (wt, -0.40, z_top - 0.048), 0.016, 0.016, m["chrome"])
        b.beam((wt, -0.40, z_top - 0.048), (wt, 0.92, z_top - 0.048), 0.016, 0.016, m["chrome"])
        b.beam((d * (w - 0.045), -0.98, z_belt + 0.09), (d * (w + 0.10), -0.97, z_belt + 0.17), 0.046, 0.044, m["liner"])
        b.cylinder((d * (w - 0.015), -0.98, z_belt + 0.18), (d * (w + 0.155), -1.00, z_belt + 0.186), 0.054, paint, 10, r2=0.044)
        for yh in (0.16, 1.06):
            b.box((d * w, yh, z_belt - 0.08), (0.022, 0.15, 0.026), m["chrome"])
        b.beam((d * 0.38, -half + 0.02, 0.61), (d * (w - 0.12), -half + 0.18, 0.65), 0.095, 0.135, m["headlamp"])
        # Flush tucked Audi rear LED tail-lamps (zero protruding red fin above trunk!)
        b.beam((d * 0.34, half - 0.032, 0.74), (d * (w - 0.14), half - 0.085, 0.76), 0.065, 0.092, m["taillamp"])
        b.beam((d * (w - 0.13), half - 0.085, 0.76), (d * (w - 0.045), half - 0.28, 0.775), 0.055, 0.088, m["taillamp"])
        b.cylinder((d * 0.56, half - 0.06, 0.28), (d * 0.56, half + 0.02, 0.28), 0.044, m["chrome"], 14)
    b.box((0.0, -half + 0.01, 0.55), (0.86, 0.055, 0.24), m["liner"])
    for k in range(5):
        b.box((0.0, -half - 0.022, 0.46 + k * 0.042), (0.80, 0.014, 0.014), m["chrome"])
    _license_plate(b, m, -half - 0.022, 0.38, facing_front=True)
    _license_plate(b, m, half - 0.002, 0.72, facing_front=False)


def _prado_suv(b, m, paint):
    """Hero smooth-lofted burgundy-maroon crossover SUV (raked D-pillar, curved crown & horizontal wrap LED tail clusters!)."""
    w, half, r_w, z_sill, z_belt, z_top = 0.95, 2.38, 0.365, 0.21, 1.00, 1.74
    axles = (-1.40, 1.36)
    _skirt(b, m, paint, m["plastic_trim"], (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.25)
    _shell(
        b,
        paint,
        (
            (0.44, w - 0.03, -half + 0.01, half - 0.02, 0.28),
            (0.66, w - 0.015, -half + 0.06, half + 0.01, 0.27),
            (0.82, w - 0.028, -half + 0.22, half - 0.03, 0.24),
            (0.93, w - 0.045, -1.64, half - 0.06, 0.21),
            (z_belt + 0.06, w - 0.065, -1.20, half - 0.12, 0.18),
        ),
        corners=6,
    )
    for sy in (-0.12, 0.80):
        for sx in (-0.36, 0.36):
            b.box((sx, sy, z_belt + 0.10), (0.38, 0.12, 0.38), m["seat"])
            b.box((sx, sy + 0.02, z_belt + 0.34), (0.20, 0.07, 0.13), m["liner"])
    b.box((0.0, -0.94, z_belt + 0.02), (1.44, 0.34, 0.20), m["dash"])

    # Raked SUV greenhouse (rear D-pillar rakes smoothly forward from half-0.13 at beltline to half-0.68 at roof!)
    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.056, w - 0.076, -1.22, half - 0.13, 0.16),
            (z_top - 0.19, w - 0.132, -0.68, half - 0.44, 0.17),
            (z_top - 0.062, w - 0.178, -0.40, half - 0.68, 0.16),
        ),
        corners=6,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.078, w - 0.164, -0.44, half - 0.64, 0.16),
            (z_top - 0.028, w - 0.195, -0.36, half - 0.72, 0.15),
            (z_top, w - 0.285, -0.24, half - 0.84, 0.11),
        ),
        corners=6,
    )
    # Sculpted rear tailgate upper roof spoiler, lower garnish & rear wiper
    b.box((0.0, half - 0.60, z_top - 0.052), (2.0 * (w - 0.18), 0.20, 0.055), paint)
    b.box((0.0, half - 0.035, 0.90), (0.62, 0.024, 0.045), m["chrome"])
    b.beam((0.02, half - 0.24, z_belt + 0.14), (0.32, half - 0.28, z_belt + 0.20), 0.018, 0.018, m["liner"])
    for d in (-1, 1):
        wb, wt = d * (w - 0.070), d * (w - 0.170)
        for yb, yt, pmat, pw in (
            (-1.18, -0.42, paint, 0.095),
            (0.24, 0.22, m["liner"], 0.115),
            (1.12, 1.00, m["liner"], 0.095),
            (half - 0.15, half - 0.66, paint, 0.215),
        ):
            b.beam((wb, yb, z_belt + 0.058), (wt, yt, z_top - 0.056), 0.068, pw, pmat)
        b.beam((wt, -0.42, z_top - 0.058), (wt, half - 0.65, z_top - 0.058), 0.056, 0.064, paint)
        b.beam((d * (w - 0.28), -0.22, z_top + 0.024), (d * (w - 0.28), half - 0.76, z_top + 0.024), 0.032, 0.022, m["alloy"])
        b.beam((wb, -1.16, z_belt + 0.060), (wb, half - 0.16, z_belt + 0.060), 0.022, 0.020, m["chrome"])
        for yh in (-0.02, 0.90):
            b.box((d * w, yh, z_belt - 0.08), (0.022, 0.15, 0.028), m["chrome"])
        b.beam((d * (w - 0.045), -0.96, z_belt + 0.08), (d * (w + 0.11), -0.94, z_belt + 0.16), 0.05, 0.05, m["liner"])
        b.box((d * (w + 0.12), -0.93, z_belt + 0.18), (0.11, 0.14, 0.14), paint)
        # Proud front headlamps & sleek horizontal wrap-around ruby LED SUV tail-lamps!
        b.beam((d * 0.44, -half + 0.02, 0.78), (d * (w - 0.08), -half + 0.18, 0.82), 0.105, 0.16, m["headlamp"])
        b.beam((d * 0.30, half - 0.048, z_belt - 0.04), (d * (w - 0.12), half - 0.095, z_belt - 0.01), 0.085, 0.135, m["taillamp"])
        b.beam((d * (w - 0.11), half - 0.095, z_belt - 0.01), (d * (w - 0.035), half - 0.34, z_belt + 0.02), 0.075, 0.135, m["taillamp"])
        b.beam((d * 0.34, half - 0.040, z_belt - 0.07), (d * (w - 0.15), half - 0.085, z_belt - 0.045), 0.032, 0.032, m["headlamp"])
    b.box((0.0, -half + 0.01, 0.78), (0.90, 0.055, 0.22), m["liner"])
    for gx in (-0.30, -0.15, 0.0, 0.15, 0.30):
        b.box((gx, -half - 0.020, 0.78), (0.032, 0.018, 0.20), m["chrome"])
    b.box((0.0, half - 0.015, 0.33), (1.36, 0.045, 0.10), m["plastic_trim"])
    _license_plate(b, m, -half - 0.024, 0.46, facing_front=True)
    _license_plate(b, m, half - 0.018, 0.80, facing_front=False)


def _mpv_or_transit_van(b, m, paint, *, high_roof=False):
    """Smooth-lofted champagne Buick GL8 MPV (step_22 right) or white Ford Transit panel van (solid cargo flanks!)."""
    w = 0.92 if not high_roof else 0.95
    half = 2.46 if not high_roof else 2.64
    r_w = 0.325 if not high_roof else 0.345
    z_sill, z_belt = 0.19, (0.98 if not high_roof else 1.06)
    z_top = 1.78 if not high_roof else 2.14
    axles = (-1.46, 1.44) if not high_roof else (-1.60, 1.54)
    _skirt(b, m, paint, paint, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.28)
    _shell(
        b,
        paint,
        (
            (z_sill + 0.02, w - 0.05, -half + 0.08, half - 0.02, 0.22),
            (0.46, w - 0.015, -half, half + 0.01, 0.24),
            (0.68, w - 0.020, -half + 0.08, half - 0.01, 0.23),
            (0.86, w - 0.032, -half + 0.30, half - 0.02, 0.20),
            (z_belt + 0.03, w - 0.045, -1.62 if not high_roof else -1.78, half - 0.03, 0.18),
        ),
        corners=6,
    )
    for sy in ((-0.72, 0.20, 1.10) if not high_roof else (-0.82,)):
        b.box((0.0, sy, z_belt + 0.05), (1.36, 0.38, 0.14), m["seat"])
        b.box((0.0, sy + 0.16, z_belt + 0.28), (1.30, 0.10, 0.36), m["seat"])
    if high_roof:
        # Solid sculpted white cargo panel-van body behind B-pillar (-0.42..half-0.05) + front cab glass!
        _shell(
            b,
            m["glass"],
            (
                (z_belt + 0.025, w - 0.060, -1.76, -0.36, 0.16),
                (z_top - 0.26, w - 0.112, -1.24, -0.36, 0.16),
                (z_top - 0.10, w - 0.148, -1.06, -0.36, 0.14),
            ),
            corners=6,
        )
        _shell(
            b,
            paint,
            (
                (z_belt + 0.02, w - 0.046, -0.44, half - 0.04, 0.16),
                (z_top - 0.18, w - 0.092, -0.44, half - 0.09, 0.16),
                (z_top - 0.05, w - 0.135, -1.10, half - 0.14, 0.15),
                (z_top, w - 0.220, -0.96, half - 0.22, 0.12),
            ),
            corners=6,
        )
        for d in (-1, 1):
            b.beam((d * (w - 0.048), -1.74, z_belt + 0.02), (d * (w - 0.122), -1.08, z_top - 0.08), 0.072, 0.11, paint)
            b.beam((d * (w - 0.048), -0.44, z_belt + 0.02), (d * (w - 0.115), -0.44, z_top - 0.07), 0.072, 0.14, paint)
            # Subtle pressed panel recess lines on cargo van flanks
            b.box((d * (w - 0.065), 0.98, z_belt + 0.42), (0.012, 2.20, 0.56), paint)
            b.box((d * (w - 0.042), 0.85, 0.92), (0.016, 1.25, 0.024), m["liner"])
            b.beam((d * 0.42, -half + 0.02, 0.68), (d * (w - 0.07), -half + 0.18, 0.74), 0.10, 0.155, m["headlamp"])
            b.beam((d * (w - 0.095), half - 0.04, z_belt - 0.04), (d * (w - 0.118), half - 0.08, z_belt + 0.48), 0.135, 0.072, m["taillamp"])
    else:
        _shell(
            b,
            m["glass"],
            (
                (z_belt + 0.025, w - 0.062, -1.60, half - 0.12, 0.16),
                (z_top - 0.20, w - 0.114, -1.08, half - 0.28, 0.16),
                (z_top - 0.06, w - 0.154, -0.88, half - 0.42, 0.14),
            ),
            corners=6,
        )
        _shell(
            b,
            paint,
            (
                (z_top - 0.076, w - 0.132, -0.92, half - 0.38, 0.15),
                (z_top - 0.022, w - 0.168, -0.82, half - 0.44, 0.14),
                (z_top, w - 0.235, -0.72, half - 0.54, 0.12),
            ),
            corners=6,
        )
        for d in (-1, 1):
            for yb, yt, pw, pmat in (
                (-1.58, -0.90, 0.11, paint),
                (-0.44, -0.42, 0.13, paint),
                (0.54, 0.52, 0.11, m["liner"]),
                (1.42, 1.32, 0.10, m["liner"]),
                (half - 0.13, half - 0.40, 0.19, paint),
            ):
                b.beam((d * (w - 0.048), yb, z_belt + 0.02), (d * (w - 0.132), yt, z_top - 0.06), 0.068, pw, pmat)
            b.beam((d * (w - 0.128), -0.90, z_top - 0.065), (d * (w - 0.128), half - 0.40, z_top - 0.065), 0.058, 0.070, paint)
            b.beam((d * 0.42, -half + 0.02, 0.68), (d * (w - 0.07), -half + 0.18, 0.74), 0.10, 0.155, m["headlamp"])
            b.beam((d * (w - 0.095), half - 0.04, z_belt - 0.04), (d * (w - 0.118), half - 0.09, z_belt + 0.36), 0.135, 0.072, m["taillamp"])
    _license_plate(b, m, -half - 0.02, 0.38, facing_front=True)
    _license_plate(b, m, half - 0.01, 0.74, facing_front=False)


def build_traffic(ir, root):
    """Place smooth-lofted North 4th Ring Rd & IKEA service-road vehicles matching SYQ_01_facade & step_28_f2."""
    m = _traffic_palette(ir)

    # 1. SE-bound main ring road (ly in [6.6, 18.2], yaw = +pi/2 driving SE toward Siyuan West Bridge!)
    _executive_saloon(root.child((2.4, 15.0, 0.0), pi * 0.5), m, m["obsidian"])
    _prado_suv(root.child((21.2, 14.2, 0.0), pi * 0.5), m, m["burgundy"])
    _mpv_or_transit_van(root.child((33.4, 9.6, 0.0), pi * 0.5), m, m["champagne"], high_roof=False)
    _executive_saloon(root.child((31.2, 14.4, 0.0), pi * 0.5), m, m["pearl_white"])
    _prado_suv(root.child((39.5, 14.2, 0.0), pi * 0.5), m, m["pearl_white"])
    # Vehicles actively passing UNDERNEATH Siyuan West Bridge (lx = 55..74)
    _executive_saloon(root.child((57.5, 10.6, 0.0), pi * 0.5), m, m["pearl_white"])
    _executive_saloon(root.child((65.5, 14.4, 0.0), pi * 0.5), m, m["silver"])

    # 2. NW-bound main ring road (ly in [20.4, 31.8], yaw = -pi/2 driving NW toward left!)
    _executive_saloon(root.child((-8.5, 28.2, 0.0), -pi * 0.5), m, m["pearl_white"])
    _executive_saloon(root.child((14.5, 24.4, 0.0), -pi * 0.5), m, m["obsidian"])
    _prado_suv(root.child((42.5, 24.8, 0.0), -pi * 0.5), m, m["graphite"])
    _executive_saloon(root.child((61.0, 28.0, 0.0), -pi * 0.5), m, m["pearl_white"])

    # 3. NE IKEA frontage service road (ly in [33.6, 41.5], yaw = -pi/2, white high-roof Transit van + red car per step_22!)
    _mpv_or_transit_van(root.child((5.4, 37.2, 0.0), -pi * 0.5), m, m["pearl_white"], high_roof=True)
    _executive_saloon(root.child((11.8, 37.4, 0.0), -pi * 0.5), m, m["crimson"])
    _executive_saloon(root.child((26.5, 37.0, 0.0), -pi * 0.5), m, m["obsidian"])

    # 4. Upper Siyuan West Bridge deck traffic (Z = 8.88, lx = 61..65, driving NE +Y -> yaw = pi)
    _executive_saloon(root.child((61.8, 20.0, 8.88), pi), m, m["pearl_white"])
    _prado_suv(root.child((64.8, 36.0, 8.88), 0.0), m, m["obsidian"])
