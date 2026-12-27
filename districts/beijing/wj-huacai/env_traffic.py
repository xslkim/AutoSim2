"""GTA / zgc / R72 1080p64 Environment & Traffic for BJ03 C08 wj-huacai (Wangjing Huacai Center & Guangshun North St).

Replaces 100% of Wave-1 green domino blocks, voxel pine cubes, shoebox buses, and boxy cars with Full-HD craft:
- Extra-lush thousands-of-blades 3D folded-pentagon winter boxwood foreground median & outer roadside hedges
- 6-tree 22–26 whorl organic dark winter pine/cypress grove on north-left forecourt (strictly lx >= -44 -> wy < 10994)
- Multi-joint crooked whitewashed winter Sophora/ash boulevard trees & tall V-canyon deciduous grove
- White dual-curved-arm avenue streetlamps, blue guide sign (step_59_n2) & right dual-post grey signboard back-frame
- Showroom-grade tri-axle Beijing blue-and-white double-decker transit bus (open 3D circular wheel arches, 28-seg tyres,
  panoramic transmissive upper & lower glass decks, 3D blue passenger seats, internal staircase & amber '467' LED sign)
- White-and-green Beijing single-deck electric transit bus + 17 smooth-lofted 3-piece open-wheelhouse avenue & surface-lot cars!

Local frame:
  origin = (399.2, 10947.9, 0.0), rotation_deg = -90.0
  wx = 399.2 + ly  (+Y = DUE EAST 90 deg into Wangjing Huacai Center)
  wy = 10947.9 - lx (+X = DUE SOUTH 180 deg; -X = DUE NORTH 0 deg toward Y = 11000 border!)
  CRITICAL SAFE BOUNDS: lx in [-47.2, +205.0], ly in [-34.0, +220.0] (keeps wy <= 10995.1 < 11000.0!).
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


# ==============================================================================
# 1. LUSH 3D-BLADE DOUBLE HEDGES, ORGANIC PINE GROVE, WINTER TREES & STREET KIT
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
        cur_az += rng.uniform(-0.33, 0.33)
        cur_p = max(-0.24, min(1.35, cur_p + rng.uniform(-0.18, 0.28)))
        dl = seg_l * rng.uniform(0.85, 1.15)
        nxt = (
            cur[0] + dl * cos(cur_az) * cos(cur_p),
            cur[1] + dl * sin(cur_az) * cos(cur_p),
            cur[2] + dl * sin(cur_p),
        )
        nxt_r = cur_r * (0.72 if depth > 0 else 0.45)
        sides = 6 if cur_r > 0.024 else (5 if cur_r > 0.011 else 4)
        _append_tube(verts, faces, mats, cur, nxt, cur_r, max(0.0023, nxt_r), sides, wood_mat if cur_r > 0.014 else twig_mat)
        if depth > 0 and (s > 0 or rng.random() < 0.78):
            side = 1.0 if ((s + depth) % 2 == 0) else -1.0
            _grow_crooked_limb(
                verts, faces, mats, nxt,
                cur_az + side * rng.uniform(0.36, 0.86),
                cur_p + rng.uniform(-0.20, 0.30),
                length * rng.uniform(0.52, 0.74),
                nxt_r * 0.78, depth - 1, rng, wood_mat, twig_mat,
            )
        cur, cur_r = nxt, nxt_r
    if depth > 0:
        for side in (-1.0, 1.0):
            _grow_crooked_limb(
                verts, faces, mats, cur,
                cur_az + side * rng.uniform(0.28, 0.66),
                cur_p + rng.uniform(-0.18, 0.28),
                length * rng.uniform(0.46, 0.68),
                cur_r * 0.80, depth - 1, rng, wood_mat, twig_mat,
            )


def _median_young_sapling(scope, rng, bark_dark, wood_mat, twig_mat, stake_mat, *, scale=1.0, detail=2):
    """Slender young staked median sapling (r0=0.052m, H~5.8-6.3m, WJ_03_facade & step_59_n2 foreground hedge!)."""
    sc = scale * rng.uniform(0.94, 1.06)
    az = rng.random() * tau
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.02 * cos(az), 0.02 * sin(az), 1.15 * sc)
    p2 = (0.04 * cos(az + 0.2), 0.04 * sin(az + 0.2), 2.15 * sc)
    scope.cylinder(p0, p1, 0.054 * sc, bark_dark, 8, r2=0.046 * sc)
    scope.cylinder(p1, p2, 0.046 * sc, bark_dark, 8, r2=0.038 * sc)
    # Twin angled timber support stakes + dark tie band
    for side in (-1.0, 1.0):
        scope.cylinder((side * 0.24, 0.0, 0.0), (side * 0.05, 0.0, 1.22 * sc), 0.018, stake_mat, 6)
    scope.cylinder((0.02 * cos(az), 0.02 * sin(az), 1.20 * sc), (0.02 * cos(az), 0.02 * sin(az), 1.25 * sc), 0.052 * sc, twig_mat, 8)
    tv, tf, tm = [], [], []
    n_boughs = 7 if detail >= 2 else 5
    for i in range(n_boughs):
        a = az + i * tau / n_boughs + rng.uniform(-0.28, 0.28)
        _grow_crooked_limb(
            tv, tf, tm, p2, a, rng.uniform(0.68, 1.18),
            sc * rng.uniform(1.85, 2.55), rng.uniform(0.020, 0.028) * sc,
            depth=max(1, detail), rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
        )
    if tf:
        scope.mesh(tv, tf, tm)


def _winter_deciduous_tree(
    scope, rng, bark_dark, bark_wash, red_band, wood_mat, twig_mat,
    *, tall_canyon=False, scale=1.0, whitewashed=True, detail=2,
):
    """Multi-joint crooked Beijing winter Sophora/ash tree (planter sapling or tall 14m V-canyon leader)."""
    sc = scale * rng.uniform(0.93, 1.07)
    az = rng.random() * tau
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.03 * cos(az), 0.03 * sin(az), 0.58 * sc)
    p2 = (0.06 * cos(az), 0.06 * sin(az), 1.16 * sc)
    p3 = (0.10 * cos(az + 0.2), 0.10 * sin(az + 0.2), (2.85 if tall_canyon else 2.35) * sc)
    low_mat = bark_wash if whitewashed else bark_dark
    scope.cylinder(p0, p1, 0.185 * sc, low_mat, 10, r2=0.156 * sc)
    scope.cylinder(p1, p2, 0.156 * sc, low_mat, 10, r2=0.136 * sc)
    if whitewashed:
        scope.cylinder(p2, (p2[0], p2[1], p2[2] + 0.040), 0.138 * sc, red_band, 10, r2=0.135 * sc)
    scope.cylinder((p2[0], p2[1], p2[2] + (0.040 if whitewashed else 0.0)), p3, 0.134 * sc, bark_dark, 9, r2=0.108 * sc)

    tv, tf, tm = [], [], []
    if tall_canyon:
        h = 13.8 * sc
        p4 = (0.15, -0.05, h * 0.62)
        p5 = (0.20, -0.08, h * 0.90)
        scope.cylinder(p3, p4, 0.108 * sc, bark_dark, 8, r2=0.068 * sc)
        scope.cylinder(p4, p5, 0.068 * sc, wood_mat, 7, r2=0.022 * sc)
        n_limbs = 12 if detail >= 2 else 7
        for i in range(n_limbs):
            t = (i + 0.4) / n_limbs
            zb = h * (0.22 + 0.66 * t)
            a = az + 2.39996 * i + rng.uniform(-0.24, 0.24)
            _grow_crooked_limb(
                tv, tf, tm, (0.16 * t, -0.06 * t, zb), a, rng.uniform(0.42, 0.94),
                sc * (2.95 - 1.15 * t), max(0.022, (0.062 - 0.030 * t) * sc),
                depth=max(1, detail), rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
            )
    else:
        n_boughs = 9 if detail >= 2 else (6 if detail == 1 else 4)
        for i in range(n_boughs):
            a = az + i * tau / n_boughs + rng.uniform(-0.28, 0.28)
            _grow_crooked_limb(
                tv, tf, tm, p3, a, rng.uniform(0.58, 1.14),
                sc * rng.uniform(2.55, 3.45), rng.uniform(0.038, 0.054) * sc,
                depth=max(1, detail), rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
            )
    if tf:
        scope.mesh(tv, tf, tm)


def _organic_pine_tree(scope, rng, bark, pine_mats, *, scale=1.0, n_whorls=24):
    """Lush multi-whorl organic dark winter pine/cypress (ZERO Wave-1 Lego green cubes! WJ_03_facade left grove!)."""
    h = 6.20 * scale
    scope.cylinder((0.0, 0.0, 0.0), (0.04, -0.02, h * 0.66), 0.17 * scale, bark, 9, r2=0.078 * scale)
    scope.cylinder((0.04, -0.02, h * 0.66), (0.02, 0.01, h * 0.94), 0.078 * scale, bark, 7, r2=0.022 * scale)
    verts, faces, mats = [], [], []
    for k in range(n_whorls):
        t = k / n_whorls
        zc = h * (0.10 + 0.86 * t)
        belly = sin(pi * min(1.0, 0.16 + 0.84 * t)) ** 0.62
        rad = (0.42 + 1.55 * belly * (1.0 - 0.56 * (t ** 1.32))) * scale * rng.uniform(0.88, 1.12)
        n_sprays = 8 if t < 0.70 else 5
        base_az = rng.random() * tau
        for j in range(n_sprays):
            az = base_az + j * tau / n_sprays + rng.uniform(-0.24, 0.24)
            for ring_f in (0.50, 0.95):
                cx, cy = rad * ring_f * cos(az), rad * ring_f * sin(az)
                cz = zc + rng.uniform(-0.14, 0.18) * scale
                for sub in range(3):
                    sa_az = az + (sub - 1) * 0.52 + rng.uniform(-0.15, 0.15)
                    span = rng.uniform(0.36, 0.60) * scale * (1.10 - 0.34 * t)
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


def _organic_hedge_x(root, rng, leaf_mats, x0, x1, y_mid, z_base=0.18, width=1.56, height=0.78, step_x=0.125):
    """Thousands of 3D folded pentagon winter boxwood leaf sprigs along X (North-South boulevard axis, ZERO green dominoes!)."""
    length = x1 - x0
    root.box((0.5 * (x0 + x1), y_mid, z_base + 0.40 * height), (max(0.2, length - 0.34), max(0.2, width - 0.34), height * 0.66), leaf_mats[0])
    verts, faces, tones = [], [], []
    nx = max(10, int(length / step_x))
    nz = max(4, int(height / 0.115))
    ny = max(4, int(width / 0.135))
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
        top_jit = 0.045 * sin(ix * 0.43) + 0.025 * cos(ix * 0.91) + rng.uniform(-0.03, 0.03)
        for side, baz in ((-1.0, -0.5 * pi), (1.0, 0.5 * pi)):
            for iz in range(nz):
                zz = z_base + 0.04 + (iz + 0.5) * ((height + top_jit - 0.04) / nz)
                add_sprig(xx, y_mid + side * (hw - 0.06) + rng.uniform(-0.03, 0.03), zz, baz + rng.uniform(-0.65, 0.65), rng.uniform(-0.2, 0.45), rng.uniform(0.125, 0.185), 1)
        for iy in range(ny):
            yy = y_mid - hw + 0.06 + (iy + 0.5) * ((width - 0.12) / ny)
            add_sprig(xx, yy, z_base + height + top_jit - 0.04, rng.random() * tau, rng.uniform(0.22, 0.75), rng.uniform(0.13, 0.19), 2)

    for end_x, baz in ((x0 + 0.04, pi), (x1 - 0.04, 0.0)):
        for iy in range(ny + 2):
            yy = y_mid - hw + (iy + 0.5) * (width / (ny + 2))
            for iz in range(nz + 1):
                zz = z_base + 0.04 + (iz + 0.5) * ((height - 0.04) / (nz + 1))
                for _ in range(2):
                    add_sprig(end_x + rng.uniform(-0.03, 0.03), yy, zz, baz + rng.uniform(-0.7, 0.7), rng.uniform(-0.15, 0.55), rng.uniform(0.13, 0.19), 2)
    root.mesh(verts, faces, tones)


def _white_curved_boulevard_lamp(root, white_pole, dark_head, lamp_emit, x, y, arm_dir=-1.0):
    """Graceful white dual-curved-arm Guangshun North St avenue lamppost (WJ_03_facade left & right!)."""
    p = root.child((x, y, 0.15))
    p.box((0.0, 0.0, 0.025), (0.36, 0.36, 0.05), dark_head)
    p.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 10.6), 0.140, white_pole, 14, r2=0.076)
    for side, z_r, reach, z_t in ((arm_dir, 9.2, 2.35, 11.20), (-arm_dir, 8.6, 1.45, 9.90)):
        pts = (
            (0.0, 0.0, z_r),
            (0.0, side * 0.35 * reach, z_r + 0.54 * (z_t - z_r)),
            (0.0, side * 0.72 * reach, z_r + 0.88 * (z_t - z_r)),
            (0.0, side * reach, z_t),
        )
        for a, c in zip(pts, pts[1:]):
            p.cylinder(a, c, 0.044, white_pole, 8, r2=0.032)
        p.box((0.0, side * (reach + 0.18), z_t + 0.02), (0.22, 0.52, 0.085), dark_head)
        p.box((0.0, side * (reach + 0.18), z_t - 0.028), (0.16, 0.40, 0.022), lamp_emit)


def _roadside_traffic_signs(root, galv, alum_back, dark_clamp, sign_blue, sign_white):
    """Right dual-post galvanized signboard back-frame (step_57 bottom-right) + north blue guide sign (step_59_n2!)."""
    # 1. Right dual-post galvanized traffic directional signboard back-frame at (23.6, 22.4)
    s1 = root.child((23.6, 22.4, 0.15))
    for yp in (-0.95, 0.95):
        s1.cylinder((0.0, yp, 0.0), (0.0, yp, 4.95), 0.082, galv, 14)
    bw, bh, zc = 2.85, 1.75, 3.85
    s1.box((-0.09, 0.0, zc), (0.026, bw, bh), alum_back)
    s1.box((0.02, 0.0, zc), (0.016, bw - 0.08, bh - 0.08), sign_blue)
    for zs in (zc - 0.78, zc - 0.26, zc + 0.26, zc + 0.78):
        s1.box((-0.05, 0.0, zs), (0.055, bw + 0.04, 0.055), galv)
        for yp in (-0.95, 0.95):
            s1.box((-0.02, yp, zs), (0.14, 0.16, 0.12), dark_clamp)

    # 2. North blue guide signboard at (-15.2, 22.2) facing South (+X) seen in step_59_n2 left-center!
    s2 = root.child((-15.2, 22.2, 0.15))
    s2.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.15), 0.088, galv, 14)
    s2.box((0.08, 0.0, 4.10), (0.026, 2.30, 1.55), alum_back)
    s2.box((0.10, 0.0, 4.10), (0.016, 2.22, 1.47), sign_blue)
    for zs in (3.55, 4.10, 4.65):
        s2.box((0.04, 0.0, zs), (0.055, 2.32, 0.055), galv)
        s2.box((0.02, 0.0, zs), (0.15, 0.16, 0.12), dark_clamp)
    s2.text_3d("广顺北大街", (0.118, 0.0, 4.35), 0.22, sign_white, local_yaw=0.5 * pi, max_width=1.85, depth=0.015)


def build_env(ir, root):
    """Build 3D-blade double hedges, 6-tree organic dark pine grove, winter canyon trees, streetlamps & signs."""
    white_pole = ir.mat("WH_E_WhitePole", "#eceee9", kind="paint", rough=0.28, metal=0.18)
    galv = ir.mat("WH_E_Galv", "#bcc2c8", kind="metal", rough=0.30, metal=0.74)
    alum_back = ir.mat("WH_E_AlumBack", "#cfd4d9", kind="metal", rough=0.36, metal=0.56)
    dark_steel = ir.mat("WH_E_DarkSteel", "#262b31", kind="metal", rough=0.44, metal=0.52)
    sign_blue = ir.mat("WH_E_SignBlue", "#1953a2", kind="paint", rough=0.30)
    sign_white = ir.mat("WH_E_SignWhite", "#f4f5f0", kind="paint", rough=0.32)
    lamp_emit = ir.mat("WH_E_Lamp", "#f8f0da", rough=0.22, emit=0.95)

    bark_dark = ir.mat("WH_E_Bark", "#544b41", rough=0.90)
    bark_wash = ir.mat("WH_E_BarkWash", "#dfdcd2", rough=0.86)
    red_band = ir.mat("WH_E_WashBand", "#9c382f", rough=0.78)
    wood_mat = ir.mat("WH_E_Wood", "#65594b", rough=0.86)
    twig_mat = ir.mat("WH_E_Twig", "#4a4238", rough=0.85)

    hedge_leaves = [
        ir.mat("WH_E_Hedge0", "#25311d", kind="leaf", rough=0.78),
        ir.mat("WH_E_Hedge1", "#38472a", kind="leaf", rough=0.76),
        ir.mat("WH_E_Hedge2", "#4b5a36", kind="leaf", rough=0.76),
        ir.mat("WH_E_Hedge3", "#5e643e", kind="leaf", rough=0.79),
        ir.mat("WH_E_Hedge4", "#2f3e24", kind="leaf", rough=0.77),
    ]
    pines = [
        ir.mat("WH_E_Pine0", "#1c2c1b", kind="leaf", rough=0.75),
        ir.mat("WH_E_Pine1", "#283c24", kind="leaf", rough=0.73),
        ir.mat("WH_E_Pine2", "#364d2e", kind="leaf", rough=0.72),
        ir.mat("WH_E_Pine3", "#465630", kind="leaf", rough=0.74),
        ir.mat("WH_E_Pine4", "#223420", kind="leaf", rough=0.76),
    ]

    # 1. Foreground Central Median 3D-Blade Winter Boxwood Hedge atop raised slate-teal planter (z_base=0.48, top Z=1.22m!)
    _organic_hedge_x(root, Random(83001), hedge_leaves, -45.2, -26.0, 6.08, z_base=0.48, width=1.62, height=0.74, step_x=0.34)
    _organic_hedge_x(root, Random(83002), hedge_leaves, -26.0, 19.3, 6.08, z_base=0.48, width=1.62, height=0.74, step_x=0.145)
    _organic_hedge_x(root, Random(83003), hedge_leaves, 21.3, 52.0, 6.08, z_base=0.48, width=1.62, height=0.74, step_x=0.36)

    # 2. Outer Roadside Parking-Lot 3D-Blade Winter Boxwood Hedge (ly = 22.60)
    _organic_hedge_x(root, Random(83004), hedge_leaves, -45.0, 4.4, 22.60, z_base=0.15, width=1.06, height=0.86, step_x=0.205)
    _organic_hedge_x(root, Random(83005), hedge_leaves, 22.4, 52.0, 22.60, z_base=0.15, width=1.06, height=0.86, step_x=0.32)

    # 3. Lush 6-Tree Organic Dark Pine/Cypress Grove on Left (strictly lx >= -42.5 -> wy <= 10990.4 < 11000!)
    for idx, (px, py, psc, nw) in enumerate((
        (-23.0, 26.2, 1.20, 17),
        (-27.8, 28.5, 1.36, 18),
        (-33.5, 27.0, 1.26, 16),
        (-30.5, 34.8, 1.42, 17),
        (-38.5, 32.5, 1.28, 14),
        (-42.0, 26.8, 1.14, 13),
    )):
        _organic_pine_tree(root.child((px, py, 0.15)), Random(83015 + idx), bark_dark, pines, scale=psc, n_whorls=nw)

    # 4. Slender Staked Young Median Saplings (r0=0.054m, H~6m) & Tall V-Canyon Deciduous Grove
    stake_wood = ir.mat("WH_E_Stake", "#7d684c", rough=0.84)
    for idx, (tx, tsc, det) in enumerate((
        (-36.0, 0.96, 1),
        (-25.5, 1.00, 1),
        (-17.6, 1.02, 2),
        (-5.8, 0.98, 2),
        (6.8, 1.02, 2),
        (16.4, 0.98, 2),
        (28.0, 0.96, 1),
    )):
        _median_young_sapling(
            root.child((tx, 6.08, 0.50)), Random(83040 + idx),
            bark_dark, wood_mat, twig_mat, stake_wood, scale=tsc, detail=det,
        )

    # Outer roadside & forecourt winter trees + tall 14m V-canyon grove between Huacai curved wing & Donghuwan!
    for idx, (cx, cy, csc, is_tall, det) in enumerate((
        (-14.5, 23.2, 0.96, False, 2),
        (-2.2, 23.2, 0.98, False, 2),
        (7.8, 46.5, 1.08, True, 2),
        (11.8, 52.0, 1.14, True, 2),
        (16.2, 48.5, 1.06, True, 2),
        (20.5, 55.0, 1.10, True, 1),
        (25.5, 23.2, 1.00, False, 2),
        (36.0, 23.2, 0.96, False, 1),
    )):
        _winter_deciduous_tree(
            root.child((cx, cy, 0.15)), Random(83070 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat,
            tall_canyon=is_tall, scale=csc, whitewashed=True, detail=det,
        )

    # 5. White Dual-Curved-Arm Avenue Streetlamps & Roadside Directional Signboards
    for lx in (-23.5, 4.2, 31.5, 58.0):
        _white_curved_boulevard_lamp(root, white_pole, dark_steel, lamp_emit, lx, 22.1, arm_dir=-1.0)
    for lx in (-34.0, 18.0):
        _white_curved_boulevard_lamp(root, white_pole, dark_steel, lamp_emit, lx, -11.5, arm_dir=1.0)
    _roadside_traffic_signs(root, galv, alum_back, dark_steel, sign_blue, sign_white)


# ==============================================================================
# 2. SHOWROOM-GRADE TRI-AXLE BEIJING DOUBLE-DECKER BUS, GREEN-WHITE EV BUS,
#    AND 17 SMOOTH-LOFTED 3-PIECE OPEN-WHEELHOUSE AVENUE & PARKING-LOT CARS
# ==============================================================================

def _traffic_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("pearl_white", "#f1f0ea", 0.17, 0.16, "paint"),
        ("obsidian", "#15181d", 0.14, 0.48, "paint"),
        ("silver", "#c4c9ce", 0.20, 0.52, "paint"),
        ("cobalt_blue", "#1c57b2", 0.17, 0.42, "paint"),
        ("burgundy", "#5c202c", 0.18, 0.36, "paint"),
        ("champagne", "#b8ad99", 0.20, 0.44, "paint"),
        ("dd_blue", "#1554a6", 0.20, 0.24, "paint"),
        ("dd_white", "#eaedf0", 0.21, 0.16, "paint"),
        ("ev_green", "#5cb332", 0.22, 0.18, "paint"),
        ("rubber", "#1d1f21", 0.78, 0.015, "plain"),
        ("liner", "#12161b", 0.48, 0.06, "plain"),
        ("plastic_trim", "#23272c", 0.54, 0.08, "plain"),
        ("alloy", "#9aa1a8", 0.24, 0.76, "metal"),
        ("chrome", "#e1e7ec", 0.12, 0.90, "metal"),
        ("disc", "#686d73", 0.36, 0.66, "metal"),
        ("headlamp", "#eef5f9", 0.07, 0.38, "plain"),
        ("taillamp", "#c61e1b", 0.14, 0.16, "paint"),
        ("amber", "#e27b1d", 0.20, 0.16, "paint"),
        ("plate_blue", "#1d4b8f", 0.32, 0.14, "paint"),
        ("plate_ev", "#2da44e", 0.30, 0.14, "paint"),
        ("plate_white", "#f2f2ee", 0.42, 0.04, "plain"),
        ("bus_seat", "#1f5a9e", 0.58, 0.04, "plain"),
        ("seat", "#23282f", 0.68, 0.03, "plain"),
        ("seat_cream", "#9a9183", 0.65, 0.02, "plain"),
        ("dash", "#181d22", 0.52, 0.05, "plain"),
    ):
        p[name] = ir.mat("WH_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WH_T_glass", "#1c2e38", kind="glass", rough=0.072, metal=0.12)
    p["bus_glass"] = ir.mat("WH_T_busglass", "#172730", kind="glass", rough=0.065, metal=0.14)
    p["bus_led"] = ir.mat("WH_T_busled", "#ff961e", rough=0.20, emit=1.65)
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


def _wheels(b, m, axles, w, r, width=0.22, n_seg=28):
    angles = sorted([tau * i / n_seg for i in range(n_seg)] + [1.5 * pi - 0.122, 1.5 * pi + 0.122])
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
            b.cylinder(pt(0.0, 0.0, width * 0.92), pt(0.0, 0.0, 0.032), r * 0.56, m["liner"], 16)
            b.cylinder(pt(0.0, 0.0, 0.072), pt(0.0, 0.0, 0.052), r * 0.44, m["disc"], 16)
            b.cylinder(pt(0.0, 0.0, 0.034), pt(0.0, 0.0, 0.002), r * 0.21, m["alloy"], 14, r2=r * 0.17)
            for i in range(5):
                a = i * tau / 5.0 + 0.21 * y
                for off in (-0.11, 0.11):
                    b.beam(pt(a + off * 0.45, r * 0.17, 0.006), pt(a + off, r * 0.57, 0.010), 0.028, 0.017, m["chrome"])


def _skirt(b, m, paint, arch_trim, ends, w, axles, r, z_belt, z_sill=0.16, n_seg=28):
    front_raw, rear_raw = ends
    front, rear = front_raw + 0.10, rear_raw - 0.09
    cut = r + 0.032
    knots = [front, front + 0.06, front + 0.16, rear - 0.16, rear - 0.06, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 18.0) for j in range(19))
        knots.extend((y - cut - 0.016, y + cut + 0.016))
    stations = sorted(y for y in knots if front - 1e-4 <= y <= rear + 1e-4)
    inset = 0.25
    b.box(
        (0.0, 0.5 * (front + 0.35 + rear - 0.30), z_sill + 0.11),
        (2.0 * (w - inset), max(0.40, (rear - front) - 0.65), 0.22),
        m["liner"],
    )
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
            edge = [(d * (w - 0.022), axle + cut * cos(j * pi / 18.0), r - 0.005 + cut * sin(j * pi / 18.0)) for j in range(19)]
            for a, c in zip(edge, edge[1:]):
                b.cylinder(a, c, 0.009, arch_trim, 6)
    _wheels(b, m, axles, w, r, n_seg=n_seg)


def _license_plate(b, m, y_pos, z_pos, facing_front=True, ev=False):
    sgn = -1.0 if facing_front else 1.0
    b.box((0.0, y_pos, z_pos), (0.44, 0.022, 0.135), m["liner"])
    b.box((0.0, y_pos + sgn * 0.010, z_pos), (0.43, 0.012, 0.130), m["plate_ev" if ev else "plate_blue"])
    txt_m = m["liner" if ev else "plate_white"]
    for k, dx in enumerate((-0.15, -0.09, -0.02, 0.04, 0.10, 0.155)):
        b.box((dx, y_pos + sgn * 0.017, z_pos), (0.032 if k > 0 else 0.040, 0.006, 0.070), txt_m)


def _showroom_auto(b, m, paint, *, kind="sedan", ev=False, n_wheel_seg=24, corners=5):
    """3-piece lower-body smooth-lofted car/SUV with 100% open dark 3D wheelhouse cavities!"""
    if kind == "suv":
        w, half, r_w, z_sill, z_belt, z_top = 0.94, 2.28, 0.355, 0.195, 0.96, 1.65
        axles, hood_y, w_top, rear_roof, rear_belt, deck_end = (-1.38, 1.36), -1.24, -0.56, 1.56, 2.08, 2.21
        arch_m = m["plastic_trim"]
        nose_z0 = 0.58
    else:
        w, half, r_w, z_sill, z_belt, z_top = 0.92, 2.44, 0.335, 0.155, 0.865, 1.445
        axles, hood_y, w_top, rear_roof, rear_belt, deck_end = (-1.45, 1.41), -1.32, -0.58, 1.18, 1.74, 2.35
        arch_m = paint
        nose_z0 = 0.54

    cut = r_w + 0.032
    z_arch = r_w + cut + 0.012
    y_fcap = axles[0] - cut - 0.006
    y_rcap = axles[1] + cut + 0.006

    _skirt(b, m, paint, arch_m, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, n_seg=n_wheel_seg)

    _shell(
        b,
        paint,
        (
            (z_sill + 0.08, w - 0.055, -half + 0.05, y_fcap, 0.24),
            (nose_z0, w - 0.015, -half, y_fcap + 0.01, 0.25),
            (z_arch + 0.015, w - 0.026, -half + 0.19, y_fcap + 0.03, 0.23),
        ),
        corners=5,
    )
    _shell(
        b,
        paint,
        (
            (z_sill + 0.08, w - 0.055, y_rcap, half - 0.04, 0.22),
            (nose_z0 + 0.02, w - 0.016, y_rcap - 0.01, half + 0.01, 0.23),
            (z_arch + 0.015, w - 0.026, y_rcap - 0.03, half - 0.01, 0.21),
        ),
        corners=5,
    )
    _shell(
        b,
        paint,
        (
            (z_arch, w - 0.024, -half + 0.18, half - 0.01, 0.23),
            (0.5 * (z_arch + z_belt + 0.04), w - 0.044, -half + 0.54, half - 0.04, 0.20),
            (z_belt + 0.045, w - 0.070, hood_y, deck_end, 0.18),
        ),
        corners=5,
    )

    seat_mat = m["seat_cream"] if kind == "sedan" else m["seat"]
    for sy in (-0.10, 0.76):
        for sx in (-0.36, 0.36):
            b.box((sx, sy, z_belt + 0.09), (0.38, 0.12, 0.36), seat_mat)
            b.box((sx, sy + 0.02, z_belt + 0.32), (0.19, 0.07, 0.11), m["liner"])
    b.box((0.0, hood_y + 0.30, z_belt + 0.01), (1.40, 0.34, 0.18), m["dash"])

    z_g0, z_g2 = z_belt + 0.040, z_top - 0.052
    glass_rows = []
    for f in (0.0, 0.34, 0.66, 0.88, 1.0):
        zz = z_g0 + f * (z_g2 - z_g0)
        ww = (w - 0.080) + (f ** 1.15) * ((w - 0.175) - (w - 0.080))
        fy = (hood_y - 0.01) + f * (w_top - (hood_y - 0.01)) + 0.015
        ry = (rear_belt - 0.03) + f * ((rear_roof - 0.04) - (rear_belt - 0.03)) - 0.025 * sin(pi * f)
        glass_rows.append((zz, ww, fy, ry, 0.155))
    _shell(b, m["glass"], glass_rows, corners=5)

    _shell(
        b,
        paint,
        (
            (z_top - 0.068, w - 0.164, w_top - 0.03, rear_roof + 0.04, 0.15),
            (z_top - 0.022, w - 0.194, w_top + 0.05, rear_roof - 0.04, 0.14),
            (z_top, w - 0.275, w_top + 0.18, rear_roof - 0.16, 0.11),
        ),
        corners=5,
    )
    for d in (-1, 1):
        wb, wt = d * (w - 0.073), d * (w - 0.168)
        b.beam((wb, hood_y + 0.02, z_g0), (wt, w_top - 0.01, z_g2), 0.072, 0.082, paint)
        b.beam((wb, 0.24, z_g0), (wt, 0.22, z_g2), 0.105, 0.074, m["liner"])
        b.beam((d * (w - 0.125), rear_belt - 0.08, z_g0), (d * (w - 0.215), rear_roof - 0.05, z_g2), 0.14, 0.12, paint)
        b.beam((wt, w_top - 0.01, z_g2), (wt, rear_roof - 0.02, z_g2), 0.054, 0.060, paint)
        b.beam((wb, hood_y + 0.04, z_g0 + 0.005), (wb, rear_belt - 0.05, z_g0 + 0.005), 0.024, 0.020, m["liner"])
        b.beam((wt, w_top - 0.01, z_g2 - 0.008), (wt, rear_roof - 0.02, z_g2 - 0.008), 0.022, 0.022, m["liner"])
        for yh in (0.08, 0.92):
            b.box((d * (w - 0.004), yh, z_belt - 0.08), (0.018, 0.15, 0.026), m["chrome"])
        b.cylinder((d * (w - 0.015), hood_y + 0.24, z_belt + 0.16), (d * (w + 0.155), hood_y + 0.22, z_belt + 0.166), 0.054, paint, 8, r2=0.044)
        zl = nose_z0 + 0.06
        b.beam((d * 0.46, -half + 0.09, zl), (d * (w - 0.08), -half + 0.27, zl + 0.055), 0.068, 0.076, m["liner"])
        b.beam((d * 0.47, -half + 0.078, zl + 0.014), (d * (w - 0.085), -half + 0.26, zl + 0.066), 0.048, 0.024, m["headlamp"])
        b.beam((d * 0.32, half - 0.04, z_belt - 0.04), (d * (w - 0.12), half - 0.09, z_belt - 0.01), 0.075, 0.115, m["taillamp"])

    gz = nose_z0 - 0.01
    b.box((0.0, -half + 0.010, gz), (0.90, 0.036, 0.18), m["chrome"])
    b.box((0.0, -half + 0.002, gz), (0.84, 0.032, 0.145), m["liner"])
    for gs in (-0.04, 0.0, 0.04):
        b.box((0.0, -half - 0.008, gz + gs), (0.78, 0.016, 0.015), m["alloy"])
    b.box((0.0, -half + 0.025, 0.32), (1.12, 0.05, 0.095), m["liner"])
    _license_plate(b, m, -half - 0.012, 0.39, facing_front=True, ev=ev)
    _license_plate(b, m, half - 0.010, 0.74, facing_front=False, ev=ev)


def _beijing_double_decker_bus(b, m):
    """Showroom-grade tri-axle Beijing blue-and-white double-decker transit bus (step_57_seed right foreground!).

    Features true circular 28-seg open wheel arches, upper & lower panoramic transmissive glass decks,
    20 pairs of 3D blue passenger seats, internal staircase, stainless grab poles & amber LED route matrix!
    """
    w, half, r_w, z_sill = 1.26, 6.05, 0.50, 0.24
    axles = (-3.65, 2.38, 3.82)
    cut = r_w + 0.055
    z_arch = r_w + cut + 0.02

    # Open-wheel-arch side blue skirt + recessed dark wheelhouses + 28-seg tri-axle bus tyres!
    _skirt(b, m, m["dd_blue"], m["dd_blue"], (-half, half), w, axles, r_w, z_belt=1.10, z_sill=z_sill, n_seg=28)

    # Front & rear lower blue bumper caps strictly outside the wheel-arch cutouts
    y_fcap = axles[0] - cut - 0.02
    y_rcap = axles[-1] + cut + 0.02
    _shell(b, m["dd_blue"], ((z_sill, w - 0.03, -half + 0.04, y_fcap, 0.20), (z_arch, w - 0.01, -half, y_fcap + 0.02, 0.22), (1.10, w - 0.01, -half + 0.01, y_fcap + 0.04, 0.21)), corners=6)
    _shell(b, m["dd_blue"], ((z_sill, w - 0.03, y_rcap, half - 0.03, 0.18), (z_arch, w - 0.01, y_rcap - 0.02, half, 0.20), (1.10, w - 0.01, y_rcap - 0.04, half - 0.01, 0.19)), corners=6)

    # Lower-deck interior floor, driver cockpit, 8-step internal staircase & 3D blue passenger seats
    b.box((0.0, 0.0, 0.36), (2.22, 11.4, 0.10), m["dash"])
    b.box((-0.62, -5.25, 0.88), (0.72, 0.56, 0.54), m["dash"])
    for st in range(8):
        b.box((-0.68, -0.85 + st * 0.24, 0.48 + st * 0.24), (0.78, 0.26, 0.12), m["alloy"])
    for sy in (-4.1, -3.1, -2.1, 1.2, 2.2, 3.2, 4.3):
        for sx in (-0.78, 0.78):
            b.box((sx, sy, 0.76), (0.72, 0.16, 0.58), m["bus_seat"])
        b.cylinder((0.36, sy, 0.42), (0.36, sy, 2.22), 0.020, m["chrome"], 6)

    # White lower belt band (Z = 1.08..1.24)
    _shell(b, m["dd_white"], ((1.08, w - 0.008, -half + 0.01, half - 0.01, 0.21), (1.24, w - 0.008, -half + 0.01, half - 0.01, 0.21)), corners=6)

    # Lower-deck panoramic transmissive glass (Z = 1.24..2.22) + slim black window mullions, bonded bezels, doors & cooling louvers
    _shell(b, m["bus_glass"], ((1.24, w - 0.014, -half + 0.02, half - 0.02, 0.20), (2.22, w - 0.018, -half + 0.05, half - 0.03, 0.20)), corners=6)
    for d in (-1, 1):
        # Black bonded-glass perimeter header/sill bezels + stepped blue Beijing transit livery flash & amber LED side markers
        for zb_trim in (1.26, 2.20, 2.68, 3.71):
            b.box((d * (w - 0.018), 0.10, zb_trim), (0.026, 11.4, 0.055), m["liner"])
        b.beam((d * (w - 0.006), -3.2, 2.28), (d * (w - 0.006), -0.6, 2.62), 0.018, 0.16, m["dd_blue"])
        b.beam((d * (w - 0.006), 1.8, 2.62), (d * (w - 0.006), 4.8, 2.28), 0.018, 0.16, m["dd_blue"])
        for ym_mk in (-4.8, -1.8, 1.4, 4.7):
            b.box((d * (w + 0.003), ym_mk, 1.02), (0.012, 0.12, 0.042), m["amber"])
        # Rear-quarter engine radiator louver grilles
        for zl_v in (0.58, 0.68, 0.78, 0.88, 0.98):
            b.box((d * (w - 0.004), 5.10, zl_v), (0.018, 0.92, 0.036), m["liner"])
        for ym in (-4.6, -3.1, -1.6, -0.1, 1.4, 2.9, 4.4, 5.75):
            b.box((d * (w - 0.012), ym, 1.73), (0.024, 0.11, 0.98), m["liner"])
    # Starboard (+X) recessed black-framed glazed passenger double doors & port (-X) emergency door frame
    for yd in (-4.85, 0.65):
        b.box((w - 0.010, yd, 1.24), (0.032, 1.18, 1.92), m["liner"])
        b.box((w - 0.022, yd - 0.27, 1.24), (0.024, 0.48, 1.80), m["bus_glass"])
        b.box((w - 0.022, yd + 0.27, 1.24), (0.024, 0.48, 1.80), m["bus_glass"])
    b.box((-w + 0.008, 0.65, 1.72), (0.026, 0.92, 0.98), m["liner"])

    # Mid-deck crisp white aluminum spandrel band (Z = 2.22..2.66) + upper-deck floor slab & 3D blue seats!
    _shell(b, m["dd_white"], ((2.22, w - 0.010, -half + 0.04, half - 0.02, 0.20), (2.66, w - 0.012, -half + 0.07, half - 0.03, 0.20)), corners=6)
    b.box((0.0, 0.10, 2.46), (2.30, 11.4, 0.10), m["dash"])
    for sy in (-4.9, -3.9, -2.9, -1.9, -0.9, 0.2, 1.2, 2.2, 3.2, 4.2, 5.1):
        for sx in (-0.78, 0.78):
            b.box((sx, sy, 2.92), (0.72, 0.15, 0.62), m["bus_seat"])

    # Upper-deck panoramic transmissive sightseeing glass (Z = 2.66..3.74) + slim black mullions & corner pillars
    _shell(
        b,
        m["bus_glass"],
        (
            (2.66, w - 0.018, -half + 0.08, half - 0.04, 0.20),
            (3.25, w - 0.028, -half + 0.15, half - 0.06, 0.20),
            (3.74, w - 0.044, -half + 0.23, half - 0.09, 0.19),
        ),
        corners=6,
    )
    for d in (-1, 1):
        for ym in (-4.5, -3.0, -1.5, 0.0, 1.5, 3.0, 4.5, 5.70):
            b.box((d * (w - 0.026), ym, 3.20), (0.024, 0.11, 1.06), m["liner"])
        # Corner A-pillars & rear D-pillars in royal blue
        b.beam((d * (w - 0.10), -half + 0.10, 1.10), (d * (w - 0.14), -half + 0.26, 3.76), 0.12, 0.13, m["dd_blue"])
        b.beam((d * (w - 0.10), half - 0.06, 1.10), (d * (w - 0.14), half - 0.12, 3.76), 0.16, 0.16, m["dd_blue"])

    # Aerodynamic royal-blue & white roof crown (Z = 3.74..4.10) + HVAC pod
    _shell(
        b,
        m["dd_blue"],
        (
            (3.74, w - 0.038, -half + 0.22, half - 0.08, 0.19),
            (3.96, w - 0.095, -half + 0.34, half - 0.16, 0.18),
            (4.08, w - 0.240, -half + 0.55, half - 0.32, 0.15),
        ),
        corners=6,
    )
    b.box((0.0, 1.6, 4.12), (1.58, 3.40, 0.12), m["dd_white"])

    # Front/side amber LED route signs ("467 东湖渠"), twin long-arm mirrors, headlamps & vertical rear lamp clusters
    b.box((0.0, -half + 0.15, 2.44), (1.28, 0.06, 0.25), m["liner"])
    b.text_3d("467 东湖渠", (0.0, -half + 0.11, 2.43), 0.15, m["bus_led"], local_yaw=0.0, max_width=1.10, depth=0.015)
    b.box((-w + 0.02, -1.8, 2.44), (0.04, 0.96, 0.22), m["liner"])
    b.text_3d("467", (-w - 0.005, -1.8, 2.43), 0.14, m["bus_led"], local_yaw=-0.5 * pi, max_width=0.72, depth=0.012)
    for d in (-1, 1):
        b.beam((d * (w - 0.08), -half + 0.12, 2.18), (d * (w + 0.20), -half - 0.24, 2.12), 0.045, 0.040, m["liner"])
        b.box((d * (w + 0.21), -half - 0.26, 1.92), (0.09, 0.14, 0.36), m["liner"])
        b.box((d * (w - 0.26), -half + 0.005, 0.68), (0.32, 0.045, 0.18), m["headlamp"])
        b.box((d * (w - 0.16), half - 0.005, 0.92), (0.16, 0.042, 0.62), m["taillamp"])
    _license_plate(b, m, -half - 0.012, 0.44, facing_front=True, ev=True)
    _license_plate(b, m, half + 0.012, 0.48, facing_front=False, ev=True)


def _beijing_green_white_ev_bus(b, m):
    """Beijing white-and-green single-deck electric city bus (queued behind double-decker in step_57 & step_61_s2!)."""
    w, half, r_w, z_sill = 1.24, 5.65, 0.48, 0.24
    axles = (-3.15, 2.85)
    cut = r_w + 0.055
    z_arch = r_w + cut + 0.02
    _skirt(b, m, m["ev_green"], m["ev_green"], (-half, half), w, axles, r_w, z_belt=0.88, z_sill=z_sill, n_seg=26)
    y_fcap, y_rcap = axles[0] - cut - 0.02, axles[-1] + cut + 0.02
    _shell(b, m["ev_green"], ((z_sill, w - 0.03, -half + 0.04, y_fcap, 0.20), (0.88, w - 0.01, -half, y_fcap + 0.03, 0.21)), corners=6)
    _shell(b, m["ev_green"], ((z_sill, w - 0.03, y_rcap, half - 0.03, 0.18), (0.88, w - 0.01, y_rcap - 0.03, half, 0.19)), corners=6)
    _shell(b, m["dd_white"], ((0.86, w - 0.008, -half + 0.01, half - 0.01, 0.21), (1.22, w - 0.010, -half + 0.02, half - 0.01, 0.20)), corners=6)
    b.box((0.0, 0.0, 0.38), (2.20, 10.6, 0.10), m["dash"])
    for sy in (-3.6, -2.4, -1.2, 0.2, 1.5, 2.8, 4.0):
        for sx in (-0.76, 0.76):
            b.box((sx, sy, 0.80), (0.68, 0.15, 0.56), m["bus_seat"])
    _shell(b, m["bus_glass"], ((1.22, w - 0.014, -half + 0.02, half - 0.02, 0.20), (2.74, w - 0.042, -half + 0.12, half - 0.06, 0.20)), corners=6)
    for d in (-1, 1):
        b.beam((d * (w - 0.09), -half + 0.08, 0.88), (d * (w - 0.12), -half + 0.18, 2.78), 0.14, 0.14, m["ev_green"])
        b.beam((d * (w - 0.09), half - 0.06, 0.88), (d * (w - 0.12), half - 0.10, 2.78), 0.18, 0.18, m["ev_green"])
        for ym in (-3.8, -2.3, -0.8, 0.7, 2.2, 3.7):
            b.box((d * (w - 0.022), ym, 1.98), (0.024, 0.11, 1.48), m["liner"])
    _shell(b, m["dd_white"], ((2.74, w - 0.038, -half + 0.11, half - 0.05, 0.20), (3.06, w - 0.16, -half + 0.26, half - 0.18, 0.18)), corners=6)
    b.box((0.0, 0.2, 3.16), (1.56, 4.60, 0.22), m["dd_white"])


def build_traffic(ir, root):
    """Place showroom Beijing double-decker & EV buses, northbound avenue cars & 14 surface-parking-lot cars!"""
    m = _traffic_palette(ir)
    # In _showroom_auto & buses, front nose is at local -Y:
    # yaw_north = -0.5*pi faces (-1, 0) = DUE NORTH (right-to-left on east carriageway of Guangshun North St!)
    yaw_north = -0.5 * pi
    yaw_south = 0.5 * pi
    yaw_east = pi
    yaw_west = 0.0

    # 1. Signature Beijing blue-and-white tri-axle double-decker bus + white-green single-deck EV bus (step_57 & step_61_s2!)
    # Positioned cleanly at lx = +12.2 (in front of curved 4F wing) so Huacai ad wall & rabbit mascot stay 100% unobstructed!
    _beijing_double_decker_bus(root.child((12.2, 18.6, 0.0), yaw_north), m)
    _beijing_green_white_ev_bus(root.child((27.2, 18.6, 0.0), yaw_north), m)

    # 2. Guangshun North St northbound avenue cars (step_57 & step_59_n2 — spaced naturally with open dark 3D wheel wells!)
    _showroom_auto(root.child((-14.2, 11.4, 0.0), yaw_north), m, m["pearl_white"], kind="sedan", n_wheel_seg=28)
    _showroom_auto(root.child((-2.4, 14.8, 0.0), yaw_north), m, m["cobalt_blue"], kind="sedan", ev=True, n_wheel_seg=28)
    _showroom_auto(root.child((8.2, 11.2, 0.0), yaw_north), m, m["pearl_white"], kind="suv", n_wheel_seg=28)
    _showroom_auto(root.child((-26.5, 15.0, 0.0), yaw_north), m, m["obsidian"], kind="suv", ev=True, n_wheel_seg=24)

    # Behind-camera west-carriageway southbound traffic
    _showroom_auto(root.child((-18.0, -4.5, 0.0), yaw_south), m, m["silver"], kind="sedan", n_wheel_seg=18)
    _showroom_auto(root.child((14.0, -7.8, 0.0), yaw_south), m, m["obsidian"], kind="sedan", n_wheel_seg=18)

    # 3. 14 Parked Cars & SUVs across the Wangjing Huacai Surface Parking Lot (ly = 26.8..42.5, Z = 0.04, peeking over outer hedge!)
    lot_cars = (
        (-19.5, 27.6, yaw_west, "pearl_white", "suv", True),
        (-15.5, 27.6, yaw_east, "obsidian", "sedan", False),
        (-11.8, 27.6, yaw_west, "silver", "sedan", False),
        (-8.0, 27.6, yaw_west, "pearl_white", "sedan", True),
        (-4.2, 27.6, yaw_east, "cobalt_blue", "suv", True),
        (-0.4, 27.6, yaw_west, "obsidian", "suv", False),
        (3.2, 27.6, yaw_west, "champagne", "sedan", False),
        (-17.8, 38.2, yaw_east, "silver", "suv", False),
        (-13.8, 38.2, yaw_west, "pearl_white", "sedan", False),
        (-9.8, 38.2, yaw_east, "burgundy", "sedan", False),
        (-5.8, 38.2, yaw_west, "obsidian", "sedan", True),
        (-1.8, 38.2, yaw_east, "pearl_white", "suv", True),
        (2.2, 38.2, yaw_west, "silver", "sedan", False),
        (9.5, 34.0, yaw_north, "burgundy", "suv", False),
    )
    for lx_c, ly_c, cyaw, pkey, ckind, cev in lot_cars:
        _showroom_auto(root.child((lx_c, ly_c, 0.04), cyaw), m, m[pkey], kind=ckind, ev=cev, n_wheel_seg=12)
