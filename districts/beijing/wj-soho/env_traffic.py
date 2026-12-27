"""GTA / zgc / R72 1080p64 Environment & Traffic for BJ03 C06 wj-soho (Wangjing SOHO & Futong East Ave).

Eliminates 100% of Wave-1 voxel cypress boxes, green cube hedges, Y-stick trees, and boxy cars:
- 24–28 whorl organic 3D-sprig winter thuja/cypress bushes (WJ_01_facade right, step_43_se2 center-right & SE plaza)
- Thousands-of-blades 3D folded-pentagon winter boxwood hedge ribbon with double-layered end caps
- Multi-joint crooked whitewashed pollarded & full-crown winter ash/Sophora trees with cast-iron grates
- Galvanized rear-truss cantilever directional sign, curved twin-arm boulevard lamps & 3-tier cell tower
- Showroom-grade smooth-lofted Tesla Model Y fastback, V-shield dark-chrome Toyota Alphard luxury MPV with
  privacy rear cabin glass, 3-box BMW 5-Series & turquoise/obsidian SE-curb saloons, red-silver Beijing city bus,
  14-spoke shared cyan bikes & winter CBD pedestrians.

Local frame:
  origin = (1788.0, 9372.6, 0.0), rotation_deg = 22.37
  +Y = 337.63 deg NNW along Futong East Ave; -Y = 157.63 deg SSE (WJ_01_axis)
  -X = 247.63 deg WSW into Wangjing SOHO three pebble towers
  Safe local bounds: lx in [-214.0, +110.0], ly in [-184.0, +174.0].
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


# ==============================================================================
# 1. ORGANIC CONIFERS, 3D-BLADE HEDGES, POLLARDED WINTER TREES & CBD STREET KIT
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
    """Recursive multi-joint crooked 3D woody winter branch (zero straight Y-sticks!)."""
    n_segs = 3 if depth >= 2 else 2
    cur, cur_az, cur_p, cur_r = p0, az, pitch, r0
    seg_l = length / n_segs
    for s in range(n_segs):
        cur_az += rng.uniform(-0.34, 0.34)
        cur_p = max(-0.28, min(1.34, cur_p + rng.uniform(-0.20, 0.28)))
        dl = seg_l * rng.uniform(0.84, 1.16)
        nxt = (
            cur[0] + dl * cos(cur_az) * cos(cur_p),
            cur[1] + dl * sin(cur_az) * cos(cur_p),
            cur[2] + dl * sin(cur_p),
        )
        nxt_r = cur_r * (0.72 if depth > 0 else 0.45)
        sides = 6 if cur_r > 0.024 else (5 if cur_r > 0.011 else 4)
        _append_tube(verts, faces, mats, cur, nxt, cur_r, max(0.0023, nxt_r), sides, wood_mat if cur_r > 0.014 else twig_mat)
        if depth > 0 and (s > 0 or rng.random() < 0.76):
            side = 1.0 if ((s + depth) % 2 == 0) else -1.0
            _grow_crooked_limb(
                verts, faces, mats, nxt,
                cur_az + side * rng.uniform(0.38, 0.88),
                cur_p + rng.uniform(-0.22, 0.32),
                length * rng.uniform(0.52, 0.74),
                nxt_r * 0.78, depth - 1, rng, wood_mat, twig_mat,
            )
        cur, cur_r = nxt, nxt_r
    if depth > 0:
        for side in (-1.0, 1.0):
            _grow_crooked_limb(
                verts, faces, mats, cur,
                cur_az + side * rng.uniform(0.28, 0.68),
                cur_p + rng.uniform(-0.20, 0.30),
                length * rng.uniform(0.46, 0.66),
                cur_r * 0.80, depth - 1, rng, wood_mat, twig_mat,
            )


def _pollarded_or_leader_tree(
    scope, rng, bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, grate_mat,
    *, tall_leader=False, scale=1.0, with_pit=True, detail=2,
):
    """Authentic Beijing whitewashed pollarded ash (截干萌条白蜡, WJ_detail_01) or full-crown winter leader tree."""
    if with_pit:
        scope.box((0.0, 0.0, 0.008), (1.16, 1.16, 0.016), soil)
        for s in (-1.0, 1.0):
            scope.box((s * 0.62, 0.0, 0.026), (0.085, 1.30, 0.052), kerb)
            scope.box((0.0, s * 0.62, 0.026), (1.16, 0.085, 0.052), kerb)
        for gx in (-0.40, -0.24, 0.24, 0.40):
            scope.box((gx, 0.0, 0.019), (0.042, 1.08, 0.012), grate_mat)

    sc = scale * rng.uniform(0.93, 1.08)
    az = rng.random() * tau
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.03 * cos(az), 0.03 * sin(az), 0.58 * sc)
    p2 = (0.07 * cos(az), 0.07 * sin(az), 1.16 * sc)
    p3 = (0.11 * cos(az + 0.2), 0.11 * sin(az + 0.2), 2.34 * sc)
    scope.cylinder(p0, p1, 0.195 * sc, bark_wash, 10, r2=0.165 * sc)
    scope.cylinder(p1, p2, 0.165 * sc, bark_wash, 10, r2=0.142 * sc)
    scope.cylinder(p2, (p2[0], p2[1], p2[2] + 0.042), 0.144 * sc, red_band, 10, r2=0.141 * sc)
    scope.cylinder((p2[0], p2[1], p2[2] + 0.042), p3, 0.140 * sc, bark_dark, 9, r2=0.116 * sc)

    tv, tf, tm = [], [], []
    if tall_leader:
        h = 12.2 * sc
        p4 = (0.14, -0.06, h * 0.62)
        p5 = (0.18, -0.09, h * 0.90)
        scope.cylinder(p3, p4, 0.116 * sc, bark_dark, 8, r2=0.074 * sc)
        scope.cylinder(p4, p5, 0.074 * sc, wood_mat, 7, r2=0.024 * sc)
        n_limbs = 11 if detail >= 2 else (7 if detail == 1 else 5)
        for i in range(n_limbs):
            t = (i + 0.4) / n_limbs
            zb = h * (0.22 + 0.66 * t)
            a = az + 2.39996 * i + rng.uniform(-0.24, 0.24)
            bx, by = 0.16 * t, -0.08 * t
            _grow_crooked_limb(
                tv, tf, tm, (bx, by, zb), a, rng.uniform(0.38, 0.88),
                sc * (2.65 - 1.05 * t), max(0.022, (0.064 - 0.032 * t) * sc),
                depth=max(1, detail), rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
            )
    else:
        # Natural asymmetric 3-to-5 bent scaffold boughs (r=0.088 -> 0.056) + 6-7 slender winter whips per bough!
        n_boughs = rng.choice((3, 4, 4, 5))
        for i in range(n_boughs):
            a = az + i * tau / n_boughs + rng.uniform(-0.36, 0.36)
            r_reach = rng.uniform(0.46, 0.78) * sc
            z_reach = rng.uniform(0.88, 1.48) * sc
            bend_a = a + rng.uniform(-0.28, 0.28)
            j1 = (p3[0] + 0.38 * r_reach * cos(a), p3[1] + 0.38 * r_reach * sin(a), p3[2] + 0.44 * z_reach)
            j2 = (j1[0] + 0.36 * r_reach * cos(bend_a), j1[1] + 0.36 * r_reach * sin(bend_a), p3[2] + 0.82 * z_reach)
            knuckle = (j2[0] + 0.26 * r_reach * cos(bend_a + 0.16), j2[1] + 0.26 * r_reach * sin(bend_a + 0.16), p3[2] + z_reach)
            _append_tube(tv, tf, tm, p3, j1, 0.088 * sc, 0.072 * sc, 7, bark_dark)
            _append_tube(tv, tf, tm, j1, j2, 0.072 * sc, 0.060 * sc, 7, bark_dark)
            _append_tube(tv, tf, tm, j2, knuckle, 0.060 * sc, 0.056 * sc, 6, wood_mat)
            n_whips = 6 if detail >= 2 else 4
            for w_i in range(n_whips):
                src = j2 if (w_i == 0 and n_whips >= 6) else knuckle
                wa = bend_a + rng.uniform(-0.92, 0.92)
                wp = rng.uniform(0.76, 1.34)
                _grow_crooked_limb(
                    tv, tf, tm, src, wa, wp,
                    sc * rng.uniform(1.85, 2.95), rng.uniform(0.019, 0.026) * sc,
                    depth=max(1, detail - 1), rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
                )
    if tf:
        scope.mesh(tv, tf, tm)


def _organic_thuja_cypress(scope, rng, bark, pine_mats, *, scale=1.0, n_whorls=26):
    """Lush organic winter thuja/cypress bush (ZERO voxel cubes! WJ_01_facade right & step_43_se2 center-right!)."""
    h = 5.30 * scale
    scope.cylinder((0.0, 0.0, 0.0), (0.04, -0.02, h * 0.66), 0.16 * scale, bark, 9, r2=0.072 * scale)
    scope.cylinder((0.04, -0.02, h * 0.66), (0.02, 0.01, h * 0.93), 0.072 * scale, bark, 7, r2=0.020 * scale)
    verts, faces, mats = [], [], []
    for k in range(n_whorls):
        t = k / n_whorls
        zc = h * (0.10 + 0.86 * t)
        belly = sin(pi * min(1.0, 0.18 + 0.82 * t)) ** 0.65
        rad = (0.35 + 1.28 * belly * (1.0 - 0.55 * (t ** 1.4))) * scale * rng.uniform(0.88, 1.12)
        n_sprays = 10 if t < 0.72 else 6
        base_az = rng.random() * tau
        for j in range(n_sprays):
            az = base_az + j * tau / n_sprays + rng.uniform(-0.24, 0.24)
            for ring_f in (0.52, 0.95):
                cx = rad * ring_f * cos(az)
                cy = rad * ring_f * sin(az)
                cz = zc + rng.uniform(-0.12, 0.16) * scale
                for sub in range(3):
                    sa_az = az + (sub - 1) * 0.52 + rng.uniform(-0.15, 0.15)
                    span = rng.uniform(0.28, 0.48) * scale * (1.08 - 0.35 * t)
                    ux, uy = cos(sa_az), sin(sa_az)
                    wx, wy = -uy, ux
                    ox, oy, oz = cx + 0.10 * ux, cy + 0.10 * uy, cz + 0.04 * sub
                    v0 = len(verts)
                    verts.extend((
                        (ox - 0.26 * span * ux, oy - 0.26 * span * uy, oz - 0.14 * span),
                        (ox + 0.32 * span * ux + 0.50 * span * wx, oy + 0.32 * span * uy + 0.50 * span * wy, oz + 0.06 * span),
                        (ox + 0.86 * span * ux, oy + 0.86 * span * uy, oz + rng.uniform(0.04, 0.28) * span),
                        (ox + 0.30 * span * ux - 0.50 * span * wx, oy + 0.30 * span * uy - 0.50 * span * wy, oz + 0.05 * span),
                        (ox + 0.18 * span * ux, oy + 0.18 * span * uy, oz + 0.40 * span),
                    ))
                    faces.extend(((v0, v0 + 1, v0 + 2), (v0, v0 + 2, v0 + 3), (v0 + 1, v0 + 4, v0 + 2), (v0 + 2, v0 + 4, v0 + 3)))
                    mp = pine_mats[(k + j + sub) % len(pine_mats)]
                    mats.extend((mp, mp, pine_mats[(k + j + sub + 1) % len(pine_mats)], mp))
    scope.mesh(verts, faces, mats)


def _organic_hedge_y(root, rng, leaf_mats, x_mid, y0, y1, z_base=0.15, width=0.96, height=0.88, step_y=0.15):
    """Thousands of 3D folded pentagon winter boxwood leaf sprigs along Y + double-layered end caps (ZERO green cubes!)."""
    length = y1 - y0
    root.box((x_mid, 0.5 * (y0 + y1), z_base + 0.40 * height), (max(0.2, width - 0.36), max(0.2, length - 0.36), height * 0.66), leaf_mats[0])
    verts, faces, tones = [], [], []
    ny = max(10, int(length / step_y))
    nz = max(4, int(height / 0.12))
    nx = max(4, int(width / 0.13))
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

    for iy in range(ny):
        yy = y0 + (iy + 0.5) * (length / ny) + rng.uniform(-0.04, 0.04)
        top_jit = 0.045 * sin(iy * 0.39) + rng.uniform(-0.03, 0.03)
        for side, baz in ((-1.0, pi), (1.0, 0.0)):
            for iz in range(nz):
                zz = z_base + 0.05 + (iz + 0.5) * ((height + top_jit - 0.05) / nz)
                add_sprig(x_mid + side * (hw - 0.06) + rng.uniform(-0.03, 0.03), yy, zz, baz + rng.uniform(-0.65, 0.65), rng.uniform(-0.2, 0.45), rng.uniform(0.12, 0.18), 1)
        for ix in range(nx):
            xx = x_mid - hw + 0.06 + (ix + 0.5) * ((width - 0.12) / nx)
            add_sprig(xx, yy, z_base + height + top_jit - 0.04, rng.random() * tau, rng.uniform(0.2, 0.72), rng.uniform(0.12, 0.18), 2)

    for end_y, baz in ((y0 + 0.04, -0.5 * pi), (y1 - 0.04, 0.5 * pi)):
        for ix in range(nx + 2):
            xx = x_mid - hw + (ix + 0.5) * (width / (nx + 2))
            for iz in range(nz + 1):
                zz = z_base + 0.04 + (iz + 0.5) * ((height - 0.04) / (nz + 1))
                for _ in range(2):
                    add_sprig(xx, end_y + rng.uniform(-0.03, 0.03), zz, baz + rng.uniform(-0.7, 0.7), rng.uniform(-0.15, 0.55), rng.uniform(0.13, 0.19), 2)
    root.mesh(verts, faces, tones)


def _right_cantilever_sign(root, galv_mat, alum_back, dark_clamp, sign_blue, sign_white):
    """High-craft right-foreground cantilever directional signboard seen from behind in WJ_01_facade."""
    g = root.child((-12.95, 18.2, 0.15))
    g.box((0.0, 0.0, 0.025), (0.62, 0.62, 0.05), galv_mat)
    for k in range(8):
        ang = k * tau / 8.0
        ca, sa = cos(ang), sin(ang)
        g.beam((0.17 * ca, 0.17 * sa, 0.22), (0.26 * ca, 0.26 * sa, 0.05), 0.020, 0.08, galv_mat)
        g.cylinder((0.25 * ca, 0.25 * sa, 0.05), (0.25 * ca, 0.25 * sa, 0.085), 0.016, dark_clamp, 6)
    g.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 7.22), 0.182, galv_mat, 18, r2=0.148)
    z_lo, z_hi = 5.25, 6.58
    for za in (z_lo, z_hi):
        g.cylinder((0.0, 0.0, za - 0.14), (0.0, 0.0, za + 0.14), 0.20, galv_mat, 18)
        g.cylinder((-0.22, 0.0, za), (5.72, 0.0, za), 0.088, galv_mat, 14)
    bw, bh, zc = 3.82, 2.18, 5.91
    g.box((3.65, 0.125, zc), (bw, 0.024, bh), alum_back)
    g.box((3.65, 0.145, zc), (bw - 0.08, 0.016, bh - 0.08), sign_blue)
    for zs in (zc - 1.06, zc - 0.35, zc + 0.35, zc + 1.06):
        g.box((3.65, 0.110, zs), (bw + 0.02, 0.016, 0.028), dark_clamp)
    for xr in (1.98, 2.81, 3.65, 4.49, 5.32):
        g.box((xr, 0.078, zc), (0.068, 0.082, bh + 0.05), galv_mat)
        for za in (z_lo, z_hi):
            g.box((xr, 0.04, za), (0.135, 0.145, 0.155), dark_clamp)
    g.text_3d("阜通东大街", (3.65, 0.165, zc + 0.48), 0.32, sign_white, local_yaw=pi, max_width=2.6, depth=0.02)


def _curved_boulevard_lamp(root, pole_mat, dark_mat, lamp_mat, x, y, arm_dir=1.0):
    """Graceful dual-height curved silver boulevard lamppost (prominent in step_43_se2 & SV30!)."""
    p = root.child((x, y, 0.15))
    p.box((0.0, 0.0, 0.025), (0.36, 0.36, 0.05), dark_mat)
    p.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 10.6), 0.138, pole_mat, 14, r2=0.074)
    for side, z_r, reach, z_t in ((arm_dir, 9.5, 2.35, 11.45), (-arm_dir, 8.9, 1.35, 10.15)):
        pts = (
            (0.0, 0.0, z_r),
            (side * 0.36 * reach, 0.0, z_r + 0.52 * (z_t - z_r)),
            (side * 0.72 * reach, 0.0, z_r + 0.88 * (z_t - z_r)),
            (side * reach, 0.0, z_t),
        )
        for a, c in zip(pts, pts[1:]):
            p.cylinder(a, c, 0.044, pole_mat, 8, r2=0.032)
        p.box((side * (reach + 0.18), 0.0, z_t + 0.02), (0.52, 0.22, 0.09), dark_mat)
        p.box((side * (reach + 0.18), 0.0, z_t - 0.03), (0.42, 0.16, 0.022), lamp_mat)


def _three_tier_telecom_monopole(root, galv_mat, dark_mat, white_mat, x, y):
    """Tall 3-platform cellular telecom monopole tower on east side of Futong East Ave (WJ_01_axis & SV30 right!)."""
    t = root.child((x, y, 0.15))
    t.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 29.5), 0.34, galv_mat, 16, r2=0.17)
    for zp, rp in ((20.5, 0.82), (24.2, 0.76), (27.8, 0.70)):
        t.cylinder((0.0, 0.0, zp), (0.0, 0.0, zp + 0.10), rp, dark_mat, 14)
        for k in range(6):
            ang = k * tau / 6.0
            t.beam((0.20 * cos(ang), 0.20 * sin(ang), zp - 0.35), (rp * 0.92 * cos(ang), rp * 0.92 * sin(ang), zp), 0.04, 0.04, galv_mat)
            t.box(((rp + 0.06) * cos(ang), (rp + 0.06) * sin(ang), zp + 0.35), (0.16, 0.26, 1.45), white_mat, local_yaw=ang)


def _detailed_shared_bike(scope, frame_mat, rubber, alloy, chrome):
    """14-spoke cyan/blue shared bicycle behind the west boxwood hedge (WJ_01_facade bottom-left!)."""
    r = 0.295
    zc = r + 0.020
    for y_w in (-0.50, 0.50):
        for i in range(20):
            a0, a1 = i * tau / 20.0, (i + 1) * tau / 20.0
            scope.cylinder((0.0, y_w + r * cos(a0), zc + r * sin(a0)), (0.0, y_w + r * cos(a1), zc + r * sin(a1)), 0.020, rubber, 6)
            ri = r - 0.022
            scope.cylinder((0.0, y_w + ri * cos(a0), zc + ri * sin(a0)), (0.0, y_w + ri * cos(a1), zc + ri * sin(a1)), 0.010, alloy, 5)
        for sp in range(14):
            sa = sp * tau / 14.0
            scope.cylinder((0.016 if sp % 2 == 0 else -0.016, y_w, zc), (0.0, y_w + (r - 0.024) * cos(sa), zc + (r - 0.024) * sin(sa)), 0.0032, chrome, 4)
    scope.cylinder((0.0, -0.50, zc), (0.0, -0.34, 0.92), 0.016, frame_mat, 8)
    scope.cylinder((-0.22, -0.33, 0.94), (0.22, -0.33, 0.94), 0.013, chrome, 8)
    scope.cylinder((0.0, -0.35, 0.70), (0.0, 0.08, 0.33), 0.022, frame_mat, 8)
    scope.cylinder((0.0, 0.08, 0.33), (0.0, 0.18, 0.82), 0.016, frame_mat, 8)
    scope.cylinder((0.0, 0.08, 0.33), (0.0, 0.50, zc), 0.015, frame_mat, 8)
    scope.box((0.0, 0.19, 0.84), (0.13, 0.23, 0.045), rubber)
    scope.box((0.0, -0.44, 0.76), (0.24, 0.20, 0.16), alloy)


def build_env(ir, root):
    """Build 3D-blade SOHO hedges, organic thuja cypresses, whitewashed pollarded trees, lamps & cell tower."""
    galv = ir.mat("WS_E_Galv", "#bcc2c8", kind="metal", rough=0.30, metal=0.74)
    alum_back = ir.mat("WS_E_AlumBack", "#cfd4d9", kind="metal", rough=0.36, metal=0.56)
    dark_clamp = ir.mat("WS_E_DarkSteel", "#2a2f35", kind="metal", rough=0.44, metal=0.54)
    sign_blue = ir.mat("WS_E_SignBlue", "#1953a2", kind="paint", rough=0.30)
    sign_white = ir.mat("WS_E_SignWhite", "#f3f4f0", kind="paint", rough=0.32)
    lamp_emit = ir.mat("WS_E_Lamp", "#f7efd8", rough=0.22, emit=0.95)
    chrome = ir.mat("WS_E_Chrome", "#d8e0e5", kind="metal", rough=0.15, metal=0.86)

    bark_dark = ir.mat("WS_E_Bark", "#544b41", rough=0.90)
    bark_wash = ir.mat("WS_E_BarkWash", "#dfdcd1", rough=0.86)
    red_band = ir.mat("WS_E_WashBand", "#9c382f", rough=0.78)
    wood_mat = ir.mat("WS_E_Wood", "#64594c", rough=0.86)
    twig_mat = ir.mat("WS_E_Twig", "#494138", rough=0.85)
    soil = ir.mat("WS_E_Soil", "#433b31", rough=0.94)
    kerb = ir.mat("WS_E_Kerb", "#8e8c85", rough=0.78)

    hedge_leaves = [
        ir.mat("WS_E_Hedge0", "#27331f", kind="leaf", rough=0.78),
        ir.mat("WS_E_Hedge1", "#3a492c", kind="leaf", rough=0.76),
        ir.mat("WS_E_Hedge2", "#4c5a37", kind="leaf", rough=0.76),
        ir.mat("WS_E_Hedge3", "#5e643f", kind="leaf", rough=0.79),
        ir.mat("WS_E_Hedge4", "#324127", kind="leaf", rough=0.77),
    ]
    pines = [
        ir.mat("WS_E_Pine0", "#1f301e", kind="leaf", rough=0.75),
        ir.mat("WS_E_Pine1", "#2c4128", kind="leaf", rough=0.73),
        ir.mat("WS_E_Pine2", "#3b5231", kind="leaf", rough=0.72),
        ir.mat("WS_E_Pine3", "#4c5b33", kind="leaf", rough=0.74),
        ir.mat("WS_E_Pine4", "#253823", kind="leaf", rough=0.76),
    ]
    bike_cyan = ir.mat("WS_E_BikeCyan", "#2297be", kind="paint", rough=0.26, metal=0.18)
    rubber = ir.mat("WS_E_Rubber", "#1e2022", rough=0.78)

    # 1. Right-foreground cantilever signboard + organic winter thuja/cypresses (WJ_01_facade right + step_43_se2 center-right!)
    _right_cantilever_sign(root, galv, alum_back, dark_clamp, sign_blue, sign_white)
    _organic_thuja_cypress(root.child((-14.7, 22.6, 0.15)), Random(91015), bark_dark, pines, scale=1.08, n_whorls=26)
    # Conical dark thuja at (-15.0, -9.5) framing Offset.png center-right beside lamppost (-13.6, -7.5) per step_43_se2!
    _organic_thuja_cypress(root.child((-15.0, -9.5, 0.15)), Random(91018), bark_dark, pines, scale=1.06, n_whorls=24)
    # SE plaza evergreens visible in SV30 & Offset.png far-left
    for idx, (px, py, psc) in enumerate(((-29.0, -35.5, 0.94), (-35.0, -41.0, 1.02))):
        _organic_thuja_cypress(root.child((px, py, 0.16)), Random(91020 + idx), bark_dark, pines, scale=psc, n_whorls=16)

    # 2. Thousands-of-blades 3D winter boxwood hedge ribbon along west separator (-13.85, ly=-38..+52 — ZERO green cubes!)
    _organic_hedge_y(root, Random(91008), hedge_leaves, -13.85, -38.0, 13.8, z_base=0.15, width=0.96, height=0.88, step_y=0.155)
    _organic_hedge_y(root, Random(91009), hedge_leaves, -13.85, 19.6, 52.0, z_base=0.15, width=0.96, height=0.88, step_y=0.165)
    _organic_hedge_y(root, Random(91010), hedge_leaves, -23.5, 18.0, 34.0, z_base=0.16, width=0.85, height=0.68, step_y=0.17)

    # 3. Whitewashed pollarded winter ash trees + central tall leader tree matching WJ_01_facade, WJ_detail_01 & step_43_se2!
    west_trees = (
        (-14.2, -26.5, True, 1.02, 2),
        (-14.2, -16.5, False, 1.04, 2),
        (-14.2, -5.8, False, 1.02, 2),
        (-14.2, 2.2, False, 1.05, 2),
        (-14.2, 7.6, False, 1.00, 2),
        (-14.2, 12.6, True, 1.06, 2),  # Hero tall central winter tree right in front of T2 S-curve prow!
        (-14.2, 17.2, False, 0.96, 2),
        (-14.2, 27.8, False, 1.00, 2),
        (-14.2, 38.5, True, 0.98, 1),
        (-14.2, 50.5, False, 1.00, 1),
    )
    for idx, (tx, ty, is_tall, sc, det) in enumerate(west_trees):
        _pollarded_or_leader_tree(
            root.child((tx, ty, 0.15)), Random(91030 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_clamp,
            tall_leader=is_tall, scale=sc, with_pit=True, detail=det,
        )

    # Dense bare winter sapling grove on far-left SE plaza margin (WJ_01_facade & step_43_se2 left!)
    for idx, (gx, gy, gsc) in enumerate((
        (-19.5, -26.0, 0.92), (-24.5, -19.5, 0.98), (-19.8, -13.5, 0.90), (-27.0, -11.0, 1.04),
        (-21.5, -7.2, 0.88), (-33.0, -16.5, 1.08), (-38.0, -8.5, 1.06), (-29.0, -3.2, 0.94),
        (-44.0, -24.0, 1.10), (-20.0, 74.0, 0.96),
    )):
        _pollarded_or_leader_tree(
            root.child((gx, gy, 0.16)), Random(91070 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_clamp,
            tall_leader=(idx % 3 != 1), scale=gsc, with_pit=False, detail=(2 if -22.0 < gy < 10.0 else 1),
        )

    # Behind-camera East-side boulevard winter trees (coarse detail=0 behind both W-looking cameras!)
    for idx, ty in enumerate(range(-100, 105, 25)):
        _pollarded_or_leader_tree(
            root.child((16.8, float(ty), 0.15)), Random(91100 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_clamp,
            tall_leader=(idx % 2 == 0), scale=0.95, with_pit=False, detail=0,
        )

    # 4. 14-spoke cyan shared bikes behind west hedge (WJ_01_facade bottom-left!), curved boulevard lamps & 3-tier cell tower
    for idx, by in enumerate((-1.0, 0.1, 1.2)):
        _detailed_shared_bike(root.child((-12.75, by, 0.15), 0.22 * idx - 0.12), bike_cyan, rubber, galv, chrome)
    for yl in (-110.0, -60.0, -7.5, 44.0, 94.0):
        _curved_boulevard_lamp(root, galv, dark_clamp, lamp_emit, -13.6, yl, arm_dir=1.0)
        if abs(yl) <= 65.0:
            _curved_boulevard_lamp(root, galv, dark_clamp, lamp_emit, 16.4, yl, arm_dir=-1.0)
    _three_tier_telecom_monopole(root, galv, dark_clamp, sign_white, 19.2, -58.0)


# ==============================================================================
# 2. GTA / zgc-GRADE LUXURY FLEET (TESLA MODEL Y, ALPHARD MPV, BMW 5, CITY BUS)
# ==============================================================================

def _traffic_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("obsidian", "#15181d", 0.14, 0.48, "paint"),
        ("pearl_white", "#f1f0ea", 0.17, 0.16, "paint"),
        ("silver", "#c5cacf", 0.20, 0.54, "paint"),
        ("turquoise", "#268a9c", 0.18, 0.38, "paint"),
        ("bus_crimson", "#8f2226", 0.22, 0.20, "paint"),
        ("bus_silver", "#c4c8cc", 0.24, 0.44, "paint"),
        ("rubber", "#1d1f21", 0.78, 0.015, "plain"),
        ("liner", "#12161b", 0.48, 0.06, "plain"),
        ("plastic_trim", "#23272c", 0.54, 0.08, "plain"),
        ("alloy", "#9aa1a8", 0.24, 0.76, "metal"),
        ("chrome", "#e1e7ec", 0.12, 0.90, "metal"),
        ("dark_chrome", "#7e8790", 0.16, 0.86, "metal"),
        ("disc", "#686d73", 0.36, 0.66, "metal"),
        ("headlamp", "#eef5f9", 0.07, 0.38, "plain"),
        ("taillamp", "#c61e1b", 0.14, 0.16, "paint"),
        ("amber", "#e27b1d", 0.20, 0.16, "paint"),
        ("plate_blue", "#1d4b8f", 0.32, 0.14, "paint"),
        ("plate_ev", "#2da44e", 0.30, 0.14, "paint"),
        ("plate_white", "#f2f2ee", 0.42, 0.04, "plain"),
        ("seat", "#23282f", 0.68, 0.03, "plain"),
        ("seat_cream", "#9a9183", 0.65, 0.02, "plain"),
        ("dash", "#181d22", 0.52, 0.05, "plain"),
        ("privacy_glass", "#0f171e", 0.06, 0.38, "facade_glass"),
        ("skin", "#c68f6e", 0.63, 0.0, "plain"),
        ("coat_dark", "#232932", 0.79, 0.0, "plain"),
        ("coat_camel", "#9e7d5b", 0.75, 0.0, "plain"),
        ("scarf", "#cfc9bc", 0.81, 0.0, "plain"),
        ("denim", "#344254", 0.81, 0.0, "plain"),
        ("hair", "#221d1b", 0.58, 0.0, "plain"),
    ):
        p[name] = ir.mat("WS_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WS_T_glass", "#1c2e38", kind="glass", rough=0.072, metal=0.12)
    p["bus_led"] = ir.mat("WS_T_busled", "#ff941d", rough=0.20, emit=1.60)
    return p


def _shell(b, mat, rows, corners=6):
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


def _wheels(b, m, axles, w, r, width=0.22):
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


def _skirt(b, m, paint, arch_trim, ends, w, axles, r, z_belt, z_sill=0.16, front_drop=0.28):
    front_raw, rear_raw = ends
    front, rear = front_raw + 0.10, rear_raw - 0.09
    cut = r + 0.032
    knots = [front, front + 0.06, front + 0.16, rear - 0.16, rear - 0.06, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 20.0) for j in range(21))
        knots.extend((y - cut - 0.016, y + cut + 0.016))
    stations = sorted(y for y in knots if front - 1e-4 <= y <= rear + 1e-4)
    inset = 0.25
    b.box(
        (0.0, 0.5 * (front + 0.35 + rear - 0.30), z_sill + 0.11),
        (2.0 * (w - inset), max(0.40, (rear - front) - 0.65), 0.22),
        m["liner"],
    )
    # Recessed wheelhouse inner boxes capped safely below hood & fender surfaces!
    for y_ax in axles:
        zh_top = r + cut - 0.025
        b.box((0.0, y_ax, 0.5 * (z_sill + zh_top)), (2.0 * (w - 0.24), 2.0 * cut - 0.10, max(0.16, zh_top - z_sill)), m["liner"])
    for d in (-1, 1):
        verts, faces = [], []
        for i, y in enumerate(stations):
            dist = min(abs(y - v) for v in axles)
            z_low = (r - 0.005 + sqrt(max(0.0, cut * cut - dist * dist))) if dist <= cut + 1e-4 else z_sill
            end_d = min(max(0.0, y - front), max(0.0, rear - y))
            taper = max(0.0, 1.0 - end_d / 0.30)
            outer = w - 0.125 * (taper ** 2.0)
            f_hood = max(0.0, (axles[0] + 0.06 - y) / max(0.22, (axles[0] + 0.06) - front)) if y < axles[0] + 0.06 else 0.0
            z_top_y = max(z_low + 0.115, z_belt - 0.020 - 0.16 * (f_hood ** 1.6))
            verts.extend(
                (d * x, y, h)
                for x, h in (
                    (w - inset - 0.008, z_low),
                    (outer - 0.036, z_low),
                    (outer - 0.012, z_low + 0.014),
                    (outer, z_low + 0.040),
                    (outer - 0.003, z_top_y - 0.028),
                    (outer - 0.016, z_top_y),
                )
            )
            if i:
                for j in range(5):
                    k = (i - 1) * 6 + j
                    f = (k, k + 6, k + 7, k + 1)
                    faces.append(f if d > 0 else f[::-1])
        b.mesh(verts, faces, paint, smooth=True)
        for axle in axles:
            edge = [(d * (w - 0.022), axle + cut * cos(j * pi / 20.0), r - 0.005 + cut * sin(j * pi / 20.0)) for j in range(21)]
            for a, c in zip(edge, edge[1:]):
                b.cylinder(a, c, 0.009, arch_trim, 6)
            b.box((d * (w - 0.14), axle + cut + 0.014, z_sill + 0.018), (0.17, 0.024, 0.15), m["rubber"])
    _wheels(b, m, axles, w, r)


def _license_plate(b, m, y_pos, z_pos, facing_front=True, ev=False):
    sgn = -1.0 if facing_front else 1.0
    b.box((0.0, y_pos, z_pos), (0.44, 0.022, 0.135), m["liner"])
    b.box((0.0, y_pos + sgn * 0.010, z_pos), (0.43, 0.012, 0.130), m["plate_ev" if ev else "plate_blue"])
    txt_m = m["liner" if ev else "plate_white"]
    for k, dx in enumerate((-0.15, -0.09, -0.02, 0.04, 0.10, 0.155)):
        b.box((dx, y_pos + sgn * 0.017, z_pos), (0.032 if k > 0 else 0.040, 0.006, 0.070), txt_m)


def _luxury_auto(b, m, paint, *, kind="sedan", ev=False):
    """Showroom-grade smooth-lofted Tesla Model Y fastback, V-shield Toyota Alphard MPV, or 3-box BMW 5-Series."""
    if kind == "alphard":
        w, half, r_w, z_sill, z_belt, z_top = 0.93, 2.48, 0.345, 0.18, 1.05, 1.88
        axles, hood_y, w_top, rear_belt, rear_roof, f_drop = (-1.50, 1.48), -1.78, -0.92, 2.42, 2.26, 0.30
        _skirt(b, m, paint, paint, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=f_drop)

        # Smooth one-motion raked Alphard front fascia & sculpted lower body
        _shell(
            b,
            paint,
            (
                (z_sill + 0.14, w - 0.040, -half + 0.04, half - 0.02, 0.24),
                (0.45, w - 0.014, -half, half + 0.01, 0.24),
                (0.68, w - 0.020, -half + 0.04, half, 0.22),
                (0.88, w - 0.036, -half + 0.20, half - 0.02, 0.20),
                (z_belt + 0.03, w - 0.062, hood_y, rear_belt + 0.02, 0.18),
            ),
            corners=6,
        )
        # Front transmissive cockpit glass (y in [hood_y, -0.10]) + dark charcoal cockpit seats/dash
        for sx in (-0.36, 0.36):
            b.box((sx, -0.42, z_belt + 0.08), (0.38, 0.12, 0.36), m["seat"])
            b.box((sx, -0.40, z_belt + 0.31), (0.19, 0.07, 0.11), m["liner"])
        b.box((0.0, hood_y + 0.30, z_belt + 0.02), (1.44, 0.34, 0.19), m["dash"])

        z_g0, z_g2 = z_belt + 0.03, z_top - 0.055
        front_rows = []
        rear_rows = []
        for f in (0.0, 0.36, 0.70, 1.0):
            zz = z_g0 + f * (z_g2 - z_g0)
            ww = (w - 0.074) + f * ((w - 0.155) - (w - 0.074))
            fy = (hood_y - 0.01) + f * (w_top - (hood_y - 0.01)) + 0.02 * sin(pi * f)
            by_div = -0.06 - 0.18 * f
            ry = (rear_belt - 0.08) + f * ((rear_roof - 0.10) - (rear_belt - 0.08))
            front_rows.append((zz, ww, fy, by_div + 0.04, 0.15))
            rear_rows.append((zz, ww - 0.008, by_div - 0.02, ry, 0.14))
        _shell(b, m["glass"], front_rows, corners=6)
        # Deep factory privacy-tinted rear VIP cabin glass (strictly inset inside D-pillars!)
        _shell(b, m["privacy_glass"], rear_rows, corners=6)
        # Full-length sculpted roof + rear overhanging roof spoiler
        _shell(
            b,
            paint,
            (
                (z_top - 0.068, w - 0.148, w_top - 0.03, rear_roof + 0.06, 0.15),
                (z_top - 0.022, w - 0.175, w_top + 0.04, rear_roof + 0.01, 0.14),
                (z_top, w - 0.245, w_top + 0.16, rear_roof - 0.10, 0.12),
            ),
            corners=6,
        )
        for d in (-1, 1):
            wb, wt = d * (w - 0.068), d * (w - 0.148)
            b.beam((wb, hood_y + 0.02, z_g0), (wt, w_top - 0.01, z_g2), 0.074, 0.084, paint)
            # Signature forward-slanted Toyota Alphard painted B-pillar shark-fin + chrome upper drip rail!
            b.beam((wb, -0.04, z_g0), (wt, -0.24, z_g2), 0.155, 0.135, paint)
            b.beam((wb, -0.10, z_g0), (wt, -0.27, z_g2), 0.115, 0.095, paint)
            b.beam((d * (w - 0.140), rear_belt - 0.13, z_g0), (d * (w - 0.200), rear_roof - 0.11, z_g2), 0.13, 0.11, paint)
            b.beam((wt, -0.24, z_g2 + 0.008), (wt, rear_roof + 0.02, z_g2 + 0.008), 0.028, 0.028, m["chrome"])
            b.beam((wb, hood_y + 0.04, z_g0 + 0.004), (wb, rear_belt - 0.03, z_g0 + 0.004), 0.020, 0.018, m["chrome"])
            for yh in (-0.30, 0.34):
                b.box((d * (w - 0.005), yh, z_belt - 0.09), (0.018, 0.16, 0.028), m["chrome"])
            b.beam((d * (w - 0.045), hood_y + 0.32, z_belt + 0.07), (d * (w + 0.105), hood_y + 0.34, z_belt + 0.15), 0.046, 0.044, m["liner"])
            b.cylinder((d * (w - 0.015), hood_y + 0.32, z_belt + 0.16), (d * (w + 0.155), hood_y + 0.30, z_belt + 0.166), 0.056, paint, 10, r2=0.046)
            # Split twin-tier Alphard LED projector headlamps + chrome outer bumper fangs (proud of raked nose!)
            b.beam((d * 0.54, -half + 0.15, 0.85), (d * (w - 0.07), -half + 0.29, 0.89), 0.068, 0.082, m["liner"])
            b.beam((d * 0.55, -half + 0.132, 0.86), (d * (w - 0.075), -half + 0.275, 0.895), 0.048, 0.034, m["headlamp"])
            b.beam((d * 0.53, -half + 0.095, 0.77), (d * (w - 0.08), -half + 0.24, 0.80), 0.034, 0.024, m["headlamp"])
            b.beam((d * 0.62, -half + 0.04, 0.72), (d * 0.74, -half + 0.11, 0.34), 0.038, 0.032, m["chrome"])
            b.beam((d * 0.30, half - 0.03, 1.18), (d * (w - 0.08), half - 0.08, 1.24), 0.085, 0.145, m["taillamp"])

        # Signature Tapered V / Hourglass Dark-Chrome Diamond-Armor Grille (sloped proud of front shell!)
        b.beam((0.0, -half + 0.015, 0.34), (0.0, -half + 0.195, 0.89), 0.98, 0.036, m["liner"])
        b.box((0.0, -half + 0.165, 0.89), (1.14, 0.038, 0.044), m["chrome"])
        for d in (-1, 1):
            b.beam((d * 0.57, -half + 0.165, 0.89), (d * 0.41, -half + 0.025, 0.56), 0.038, 0.038, m["chrome"])
            b.beam((d * 0.41, -half + 0.025, 0.56), (d * 0.45, -half - 0.005, 0.33), 0.034, 0.032, m["chrome"])
        for r_i in range(6):
            tf = r_i / 5.0
            zr = 0.37 + tf * 0.47
            y_g = (-half - 0.006) + (tf ** 1.35) * 0.165
            half_gw = 0.37 + 0.15 * (tf ** 1.3)
            n_cols = 7 if r_i >= 2 else 5
            for c_i in range(n_cols):
                xc = -half_gw + (c_i + 0.5) * (2.0 * half_gw / n_cols)
                b.box((xc, y_g, zr), (0.068, 0.026, 0.044), m["chrome" if (r_i + c_i) % 2 == 0 else "dark_chrome"])
        _license_plate(b, m, -half + 0.005, 0.38, facing_front=True, ev=False)
        _license_plate(b, m, half - 0.010, 0.78, facing_front=False, ev=False)
        return

    # Tesla Model Y fastback crossover OR 3-box BMW 5-Series executive saloon:
    if kind == "model_y":
        w, half, r_w, z_sill, z_belt, z_top = 0.95, 2.36, 0.355, 0.175, 0.92, 1.60
        axles, hood_y, w_top, rear_roof, rear_belt, deck_end, f_drop = (-1.44, 1.40), -1.32, -0.62, 1.36, 2.18, 2.30, 0.32
        arch_m = m["plastic_trim"]
    else:
        w, half, r_w, z_sill, z_belt, z_top = 0.92, 2.44, 0.335, 0.155, 0.865, 1.445
        axles, hood_y, w_top, rear_roof, rear_belt, deck_end, f_drop = (-1.45, 1.41), -1.32, -0.58, 1.18, 1.74, 2.35, 0.27
        arch_m = paint

    _skirt(b, m, paint, arch_m, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=f_drop)

    # Smooth continuous nose-to-cowl & rear-decklid lower body loft (ZERO vertical hood cliff!)
    _shell(
        b,
        paint,
        (
            (z_sill + 0.14, w - 0.045, -half + 0.04, half - 0.03, 0.28),
            (0.54, w - 0.015, -half, half + 0.01, 0.27),
            (0.67, w - 0.025, -half + 0.18, half, 0.25),
            (0.79, w - 0.042, -half + 0.55, half - 0.03, 0.22),
            (z_belt + 0.045, w - 0.070, hood_y, deck_end, 0.18),
        ),
        corners=6,
    )
    seat_mat = m["seat_cream"] if kind == "sedan" else m["seat"]
    for sy in (-0.10, 0.78):
        for sx in (-0.36, 0.36):
            b.box((sx, sy, z_belt + 0.09), (0.38, 0.12, 0.36), seat_mat)
            b.box((sx, sy + 0.02, z_belt + 0.32), (0.19, 0.07, 0.11), m["liner"])
    b.box((0.0, hood_y + 0.30, z_belt + 0.01), (1.40, 0.34, 0.18), m["dash"])

    # Smooth 5-station arched greenhouse glass (strictly inset inside C-pillar line at every height!)
    z_g0, z_g2 = z_belt + 0.040, z_top - 0.052
    glass_rows = []
    for f in (0.0, 0.34, 0.66, 0.88, 1.0):
        zz = z_g0 + f * (z_g2 - z_g0)
        ww = (w - 0.080) + (f ** 1.15) * ((w - 0.178) - (w - 0.080))
        fy = (hood_y - 0.01) + f * (w_top - (hood_y - 0.01)) + 0.015
        ry = (rear_belt - 0.02) + f * ((rear_roof - 0.02) - (rear_belt - 0.02)) - 0.030 * sin(pi * f)
        glass_rows.append((zz, ww, fy, ry, 0.155))
    _shell(b, m["glass"], glass_rows, corners=6)

    roof_mat = m["glass"] if kind == "model_y" else paint
    _shell(
        b,
        roof_mat,
        (
            (z_top - 0.068, w - 0.166, w_top - 0.03, rear_roof + 0.04, 0.15),
            (z_top - 0.022, w - 0.196, w_top + 0.05, rear_roof - 0.04, 0.14),
            (z_top, w - 0.280, w_top + 0.18, rear_roof - 0.16, 0.11),
        ),
        corners=6,
    )
    for d in (-1, 1):
        wb, wt = d * (w - 0.073), d * (w - 0.170)
        b.beam((wb, hood_y + 0.02, z_g0), (wt, w_top - 0.01, z_g2), 0.074, 0.084, paint)
        b.beam((wb, 0.24, z_g0), (wt, 0.22, z_g2), 0.105, 0.072, m["liner"])
        # Sculpted C-pillar tucked cleanly inside the rounded rear glass/roof corner radius!
        b.beam((d * (w - 0.120), rear_belt - 0.07, z_g0), (d * (w - 0.215), rear_roof - 0.04, z_g2), 0.14, 0.12, paint)
        b.beam((wt, w_top - 0.01, z_g2), (wt, rear_roof - 0.02, z_g2), 0.054, 0.060, paint)
        trim_m = m["chrome" if kind == "sedan" else "liner"]
        b.beam((wb, hood_y + 0.04, z_g0 + 0.005), (wb, rear_belt - 0.05, z_g0 + 0.005), 0.020, 0.018, trim_m)
        for yh in (0.10, 0.94):
            b.box((d * (w - 0.004), yh, z_belt - 0.08), (0.018, 0.15, 0.026), trim_m)
        b.beam((d * (w - 0.045), hood_y + 0.24, z_belt + 0.07), (d * (w + 0.105), hood_y + 0.26, z_belt + 0.15), 0.046, 0.044, m["liner"])
        b.cylinder((d * (w - 0.015), hood_y + 0.24, z_belt + 0.16), (d * (w + 0.155), hood_y + 0.22, z_belt + 0.166), 0.054, paint, 10, r2=0.044)
        # Flush wrap-around crystal LED projector headlamps aligned to the 0.54->0.67 curved nose!
        b.beam((d * 0.46, -half + 0.09, 0.600), (d * (w - 0.08), -half + 0.27, 0.655), 0.068, 0.076, m["liner"])
        b.beam((d * 0.47, -half + 0.078, 0.614), (d * (w - 0.085), -half + 0.26, 0.666), 0.048, 0.024, m["headlamp"])
        b.cylinder((d * 0.58, -half + 0.135, 0.606), (d * 0.58, -half + 0.095, 0.606), 0.025, m["headlamp"], 10)
        b.beam((d * 0.32, half - 0.04, z_belt - 0.04), (d * (w - 0.12), half - 0.09, z_belt - 0.01), 0.075, 0.115, m["taillamp"])
        b.beam((d * (w - 0.11), half - 0.09, z_belt - 0.01), (d * (w - 0.04), half - 0.28, z_belt + 0.01), 0.065, 0.105, m["taillamp"])

    if kind == "sedan":
        for sx in (-0.21, 0.21):
            b.box((sx, -half + 0.012, 0.52), (0.35, 0.036, 0.155), m["chrome"])
            b.box((sx, -half + 0.005, 0.52), (0.31, 0.028, 0.125), m["liner"])
        b.box((0.0, -half + 0.02, 0.32), (1.10, 0.045, 0.095), m["liner"])
    else:
        b.box((0.0, -half + 0.02, 0.32), (0.96, 0.045, 0.090), m["liner"])

    _license_plate(b, m, -half - 0.012, 0.38, facing_front=True, ev=ev)
    _license_plate(b, m, half - 0.010, 0.72, facing_front=False, ev=ev)


def _red_silver_beijing_bus(b, m):
    """Beijing Public Transport crimson-and-silver transit bus heading SSE on Futong East Ave (WJ_01_axis!)."""
    w, half, r_w = 1.25, 5.75, 0.49
    axles = (-3.20, 2.90)
    cut = r_w + 0.055
    b.box((0.0, 0.0, 0.68), (2.06, 11.1, 0.88), m["liner"])
    for y_ax in axles:
        b.box((0.0, y_ax, 0.68), (2.16, 2.0 * cut + 0.04, 0.88), m["liner"])
    _wheels(b, m, axles, w, r_w, width=0.28)
    _shell(
        b,
        m["bus_crimson"],
        ((0.26, w - 0.03, -half + 0.04, half - 0.03, 0.22), (0.72, w - 0.005, -half, half, 0.22)),
        corners=6,
    )
    _shell(
        b,
        m["bus_silver"],
        ((0.72, w - 0.006, -half + 0.01, half - 0.01, 0.21), (1.18, w - 0.008, -half + 0.02, half - 0.01, 0.20)),
        corners=6,
    )
    _shell(
        b,
        m["glass"],
        ((1.18, w - 0.008, -half + 0.02, half - 0.02, 0.20), (2.76, w - 0.045, -half + 0.12, half - 0.07, 0.21)),
        corners=6,
    )
    _shell(
        b,
        m["bus_silver"],
        ((2.75, w - 0.040, -half + 0.11, half - 0.06, 0.21), (3.10, w - 0.175, -half + 0.28, half - 0.20, 0.20)),
        corners=6,
    )
    b.box((0.0, half - 0.08, 2.54), (1.10, 0.06, 0.26), m["liner"])
    b.text_3d("536 望京", (0.0, half - 0.04, 2.53), 0.15, m["bus_led"], local_yaw=pi, max_width=0.92, depth=0.015)
    for side in (-1, 1):
        b.box((side * (w - 0.16), half - 0.006, 0.88), (0.17, 0.042, 0.60), m["taillamp"])
    _license_plate(b, m, half + 0.012, 0.40, facing_front=False, ev=False)


def _winter_pedestrian(b, m, index, scale, coat_key):
    coat = m[coat_key]
    trouser = m["denim" if index % 2 else "coat_dark"]
    lead = 1 if index % 2 else -1

    def link(a, z, r0, r1, cloth, n=8):
        b.cylinder(tuple(q * scale for q in a), tuple(q * scale for q in z), r0 * scale, cloth, n, r2=r1 * scale)

    def shell(mat, rows):
        _shell(b, mat, [tuple(scale * u for u in row) for row in rows], 4)

    for d in (-1, 1):
        y = d * lead * (0.055 + 0.020 * (index % 3))
        link((d * 0.090, 0.0, 0.87), (d * 0.092, y * 0.52 - 0.048, 0.475), 0.098, 0.074, trouser)
        link((d * 0.092, y * 0.52 - 0.048, 0.475), (d * 0.110, y, 0.090), 0.076, 0.054, trouser)
        b.box((scale * d * 0.110, scale * (y - 0.055), scale * 0.045), (scale * 0.112, scale * 0.250, scale * 0.090), m["rubber"])
        sh, el, hd = (d * 0.182, -0.02, 1.355), (d * 0.232, 0.03 if d == lead else -0.07, 1.10), (d * 0.238, -0.05 if d == lead else -0.15, 0.85)
        link(sh, el, 0.084, 0.060, coat)
        link(el, hd, 0.058, 0.038, coat)
    shell(coat, ((0.75, 0.205, -0.135, 0.135, 0.085), (1.19, 0.195, -0.170, 0.122, 0.096), (1.40, 0.165, -0.118, 0.078, 0.080)))
    shell(m["scarf"], ((1.37, 0.118, -0.115, 0.092, 0.062), (1.45, 0.092, -0.102, 0.072, 0.052)))
    link((0.0, -0.03, 1.42), (0.0, -0.05, 1.54), 0.056, 0.058, m["skin"])
    shell(m["skin"], ((1.48, 0.052, -0.155, -0.018, 0.042), (1.64, 0.084, -0.160, 0.036, 0.072)))
    shell(m["hair"], ((1.59, 0.094, -0.060, 0.054, 0.042), (1.71, 0.082, -0.140, 0.024, 0.072)))


def build_traffic(ir, root):
    """Place hero luxury trio (WJ_01_facade) + SE curb queue (step_43_se2) + Futong East Ave transit bus."""
    m = _traffic_palette(ir)

    # 1. Hero foreground trio in WJ_01_facade (Main.png):
    _luxury_auto(root.child((-8.4, 2.2, 0.0), -0.38), m, m["obsidian"], kind="model_y", ev=True)
    _luxury_auto(root.child((-6.7, 7.8, 0.0), 0.28), m, m["obsidian"], kind="alphard")
    _luxury_auto(root.child((-10.1, 17.2, 0.0), 0.10), m, m["pearl_white"], kind="sedan")
    _luxury_auto(root.child((-10.2, 23.4, 0.0), 0.04), m, m["obsidian"], kind="sedan")

    # 2. SE-shifted curb parked queue visible in Offset.png (matching step_43_shot_1_c06_se2.png!)
    _luxury_auto(root.child((-10.2, -5.8, 0.0), 0.02), m, m["turquoise"], kind="sedan", ev=True)
    _luxury_auto(root.child((-10.25, -12.4, 0.0), 0.0), m, m["pearl_white"], kind="sedan")
    _luxury_auto(root.child((-10.30, -19.0, 0.0), -0.03), m, m["obsidian"], kind="sedan")

    # 3. Inner SOHO dropoff bay parked sedans peeking above the 3D boxwood hedge (WJ_01_facade!)
    _luxury_auto(root.child((-18.2, 16.5, 0.16), 0.0), m, m["silver"], kind="sedan")
    _luxury_auto(root.child((-18.5, 25.0, 0.16), 0.0), m, m["pearl_white"], kind="sedan")
    _luxury_auto(root.child((-18.0, -8.5, 0.16), 0.0), m, m["silver"], kind="sedan")

    # 4. Futong East Ave boulevard traffic + crimson-silver Beijing transit bus (WJ_01_axis)
    _red_silver_beijing_bus(root.child((6.8, -52.0, 0.0), 0.0), m)
    _luxury_auto(root.child((5.4, -18.0, 0.0), pi), m, m["pearl_white"], kind="model_y", ev=True)
    _luxury_auto(root.child((8.8, 36.0, 0.0), pi), m, m["silver"], kind="sedan")

    # 5. Articulated winter CBD pedestrians walking along Wangjing SOHO forecourt
    for idx, (px, py, pyaw, pcoat) in enumerate((
        (-16.2, 4.5, 0.12, "coat_dark"),
        (-21.5, 11.2, -0.45, "coat_camel"),
        (-17.8, -14.5, 1.55, "coat_dark"),
        (-24.0, -4.0, 2.85, "coat_camel"),
    )):
        _winter_pedestrian(root.child((px, py, 0.16), pyaw), m, idx, 0.99, pcoat)
