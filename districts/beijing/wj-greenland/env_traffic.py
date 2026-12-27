"""GTA / zgc / R72 1080p64 Environment & Traffic for BJ03 C07 wj-greenland (Wangjing Greenland Center).

Upgrades Wave-1 environment and traffic to Full-HD showroom / streetview craft:
- Thousands-of-blades 3D folded-pentagon winter boxwood hedge planters behind corner stone stacks & POSCO plaza
- 24-whorl organic dark conical winter thuja/cypresses along POSCO's cantilevered glass wedge podium (step_51_se2!)
- Multi-joint crooked whitewashed winter ash/Sophora street trees (13-bough broom crowns) + golden winter willow cluster
- Sleek white dual-curved-arm avenue lampposts, galvanized blue traffic guide sign, 14-spoke bicycle & detailed green e-moped
- Showroom-grade smooth-lofted pearl-white SUV with gloss-black floating contrast roof, metallic royal-blue crossover SUV,
  obsidian executive saloons, intersection burgundy crossover SUV, blue-uniformed delivery rider with rear insulated box,
  and winter CBD pedestrians (capped chassis/wheelhouse liners — zero hood punch-through!).

Local frame:
  origin = (2051.3, 9715.3, 0.0), rotation_deg = -43.09
  +X = 133.09 deg SE down Hongtai East St (WJ_02_axis)
  +Y = 43.09 deg NE up branch street & into Wangjing Greenland Center corner
  Safe local bounds: lx in [-36.0, +215.0], ly in [-20.0, +195.0].
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


# ==============================================================================
# 1. ORGANIC CONIFERS, 3D-BLADE HEDGES, BROOM-CROWN WINTER TREES & AVENUE LAMPS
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
        cur_az += rng.uniform(-0.32, 0.32)
        cur_p = max(-0.22, min(1.36, cur_p + rng.uniform(-0.18, 0.28)))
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
                cur_az + side * rng.uniform(0.36, 0.84),
                cur_p + rng.uniform(-0.20, 0.30),
                length * rng.uniform(0.54, 0.74),
                nxt_r * 0.78, depth - 1, rng, wood_mat, twig_mat,
            )
        cur, cur_r = nxt, nxt_r
    if depth > 0:
        for side in (-1.0, 1.0):
            _grow_crooked_limb(
                verts, faces, mats, cur,
                cur_az + side * rng.uniform(0.26, 0.64),
                cur_p + rng.uniform(-0.18, 0.28),
                length * rng.uniform(0.48, 0.68),
                cur_r * 0.80, depth - 1, rng, wood_mat, twig_mat,
            )


def _broom_crown_winter_tree(
    scope, rng, bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, grate_mat,
    *, scale=1.0, with_pit=True, detail=2, golden_willow=False, extra_boughs=0,
):
    """Beijing whitewashed winter ash/Sophora with dense 11-15 bough upright broom crown (WJ_02_facade & WJ_detail_02!)."""
    if with_pit:
        scope.box((0.0, 0.0, 0.008), (1.16, 1.16, 0.016), soil)
        for s in (-1.0, 1.0):
            scope.box((s * 0.62, 0.0, 0.026), (0.085, 1.30, 0.052), kerb)
            scope.box((0.0, s * 0.62, 0.026), (1.16, 0.085, 0.052), kerb)
        for gx in (-0.40, -0.24, 0.24, 0.40):
            scope.box((gx, 0.0, 0.019), (0.042, 1.08, 0.012), grate_mat)

    sc = scale * rng.uniform(0.93, 1.07)
    az = rng.random() * tau
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.03 * cos(az), 0.03 * sin(az), 0.56 * sc)
    p2 = (0.06 * cos(az), 0.06 * sin(az), 1.15 * sc)
    p3 = (0.10 * cos(az + 0.2), 0.10 * sin(az + 0.2), (2.25 if golden_willow else 2.55) * sc)
    scope.cylinder(p0, p1, 0.19 * sc, bark_wash, 10, r2=0.16 * sc)
    scope.cylinder(p1, p2, 0.16 * sc, bark_wash, 10, r2=0.138 * sc)
    scope.cylinder(p2, (p2[0], p2[1], p2[2] + 0.040), 0.140 * sc, red_band, 10, r2=0.137 * sc)
    scope.cylinder((p2[0], p2[1], p2[2] + 0.040), p3, 0.136 * sc, bark_dark, 9, r2=0.112 * sc)

    tv, tf, tm = [], [], []
    n_boughs = ((13 if golden_willow else 11) + extra_boughs) if detail >= 2 else (7 if detail == 1 else 5)
    for i in range(n_boughs):
        a = az + i * tau / n_boughs + rng.uniform(-0.26, 0.26)
        # Vase / broom-shaped ascending winter crown (characteristic of WJ_02_facade hoarding trees!)
        ring = 0.35 + 0.65 * ((i % 3) / 2.0)
        pitch = rng.uniform(0.62, 1.16) - 0.16 * ring
        blen = sc * rng.uniform(2.65, 3.65) * (1.06 if golden_willow else 1.0)
        _grow_crooked_limb(
            tv, tf, tm, p3, a, pitch,
            blen, rng.uniform(0.042, 0.060) * sc,
            depth=max(1, detail), rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
        )
    if tf:
        scope.mesh(tv, tf, tm)


def _organic_thuja_cypress(scope, rng, bark, pine_mats, *, scale=1.0, n_whorls=22):
    """Organic conical winter thuja/cypress tree (step_51_se2 far-right row in front of POSCO wedge podium!)."""
    h = 5.40 * scale
    scope.cylinder((0.0, 0.0, 0.0), (0.03, -0.02, h * 0.65), 0.15 * scale, bark, 8, r2=0.068 * scale)
    scope.cylinder((0.03, -0.02, h * 0.65), (0.01, 0.01, h * 0.93), 0.068 * scale, bark, 7, r2=0.020 * scale)
    verts, faces, mats = [], [], []
    for k in range(n_whorls):
        t = k / n_whorls
        zc = h * (0.10 + 0.86 * t)
        belly = sin(pi * min(1.0, 0.18 + 0.82 * t)) ** 0.65
        rad = (0.32 + 1.16 * belly * (1.0 - 0.58 * (t ** 1.35))) * scale * rng.uniform(0.88, 1.12)
        n_sprays = 9 if t < 0.72 else 6
        base_az = rng.random() * tau
        for j in range(n_sprays):
            az = base_az + j * tau / n_sprays + rng.uniform(-0.24, 0.24)
            for ring_f in (0.54, 0.95):
                cx, cy = rad * ring_f * cos(az), rad * ring_f * sin(az)
                cz = zc + rng.uniform(-0.11, 0.15) * scale
                for sub in range(3):
                    sa_az = az + (sub - 1) * 0.52 + rng.uniform(-0.15, 0.15)
                    span = rng.uniform(0.26, 0.45) * scale * (1.08 - 0.35 * t)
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


def _organic_hedge_box(root, rng, leaf_mats, x0, x1, y0, y1, z_base=0.15, height=0.82, step=0.14):
    """Thousands of 3D folded pentagon winter boxwood leaf sprigs on all 4 sides + top (ZERO green cubes!)."""
    xc, yc = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    sx, sy = max(0.35, x1 - x0), max(0.35, y1 - y0)
    root.box((xc, yc, z_base + 0.38 * height), (max(0.16, sx - 0.28), max(0.16, sy - 0.28), height * 0.64), leaf_mats[0])
    verts, faces, tones = [], [], []
    nx = max(4, int(sx / step))
    ny = max(4, int(sy / step))
    nz = max(4, int(height / 0.12))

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
        xx = x0 + (ix + 0.5) * (sx / nx)
        for side_y, baz in ((y0 + 0.05, -0.5 * pi), (y1 - 0.05, 0.5 * pi)):
            for iz in range(nz):
                zz = z_base + 0.04 + (iz + 0.5) * ((height - 0.04) / nz)
                add_sprig(xx + rng.uniform(-0.03, 0.03), side_y + rng.uniform(-0.03, 0.03), zz, baz + rng.uniform(-0.65, 0.65), rng.uniform(-0.2, 0.45), rng.uniform(0.12, 0.18), 1)
        for iy in range(ny):
            yy = y0 + (iy + 0.5) * (sy / ny)
            top_jit = 0.04 * sin(ix * 0.45 + iy * 0.37) + rng.uniform(-0.025, 0.025)
            add_sprig(xx, yy, z_base + height + top_jit - 0.04, rng.random() * tau, rng.uniform(0.2, 0.72), rng.uniform(0.12, 0.18), 2)
    for iy in range(ny):
        yy = y0 + (iy + 0.5) * (sy / ny)
        for side_x, baz in ((x0 + 0.05, pi), (x1 - 0.05, 0.0)):
            for iz in range(nz):
                zz = z_base + 0.04 + (iz + 0.5) * ((height - 0.04) / nz)
                add_sprig(side_x + rng.uniform(-0.03, 0.03), yy + rng.uniform(-0.03, 0.03), zz, baz + rng.uniform(-0.65, 0.65), rng.uniform(-0.2, 0.45), rng.uniform(0.12, 0.18), 1)
    root.mesh(verts, faces, tones)


def _white_curved_avenue_lamp(root, white_pole, dark_head, blue_base, lamp_emit, x, y, yaw=0.0, blue_sleeve=False):
    """Sleek white dual-curved-arm Hongtai East St avenue lamppost (foreground hero in WJ_02_facade & step_51_se2!)."""
    p = root.child((x, y, 0.15), yaw)
    p.box((0.0, 0.0, 0.025), (0.36, 0.36, 0.05), dark_head)
    if blue_sleeve:
        # Characteristic blue protective lower sleeve seen on the sidewalk sign/utility pole in step_51_se2!
        p.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 1.45), 0.152, blue_base, 14, r2=0.144)
    p.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 10.4), 0.142, white_pole, 14, r2=0.076)
    for side, z_r, reach, z_t in ((-1.0, 9.1, 2.45, 11.15), (1.0, 8.5, 1.55, 9.85)):
        pts = (
            (0.0, 0.0, z_r),
            (0.0, side * 0.35 * reach, z_r + 0.54 * (z_t - z_r)),
            (0.0, side * 0.72 * reach, z_r + 0.88 * (z_t - z_r)),
            (0.0, side * reach, z_t),
        )
        for a, c in zip(pts, pts[1:]):
            p.cylinder(a, c, 0.044, white_pole, 8, r2=0.032)
        p.box((0.0, side * (reach + 0.20), z_t + 0.02), (0.22, 0.54, 0.085), dark_head)
        p.box((0.0, side * (reach + 0.20), z_t - 0.028), (0.16, 0.42, 0.022), lamp_emit)


def _corner_blue_guide_sign(root, galv, sign_blue, sign_yellow, sign_white, dark_clamp, x, y):
    """Sidewalk blue-and-yellow parking/road guide sign on galvanized post (step_47_seed corner by bicycle!)."""
    s = root.child((x, y, 0.15))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.25), 0.048, galv, 10)
    s.box((0.0, -0.03, 2.68), (0.78, 0.024, 1.02), galv)
    s.box((0.0, -0.046, 2.82), (0.74, 0.014, 0.70), sign_blue)
    s.box((0.0, -0.046, 2.32), (0.74, 0.014, 0.28), sign_yellow)
    s.text_3d("宏泰东街", (0.0, -0.058, 2.88), 0.12, sign_white, local_yaw=0.0, max_width=0.64, depth=0.012)
    for zc in (2.35, 3.00):
        s.box((0.0, -0.01, zc), (0.12, 0.09, 0.06), dark_clamp)


def _detailed_bike_and_emoped(root, bike_mat, moped_green, rubber, alloy, chrome):
    """14-spoke sidewalk bicycle + detailed shared green electric moped parked by corner hoarding (step_47_seed!)."""
    # 1. 14-spoke bicycle at (10.9, 18.2)
    bk = root.child((10.9, 18.2, 0.15), 1.48)
    r = 0.295
    zc = r + 0.020
    for y_w in (-0.50, 0.50):
        for i in range(20):
            a0, a1 = i * tau / 20.0, (i + 1) * tau / 20.0
            bk.cylinder((0.0, y_w + r * cos(a0), zc + r * sin(a0)), (0.0, y_w + r * cos(a1), zc + r * sin(a1)), 0.020, rubber, 6)
            ri = r - 0.022
            bk.cylinder((0.0, y_w + ri * cos(a0), zc + ri * sin(a0)), (0.0, y_w + ri * cos(a1), zc + ri * sin(a1)), 0.010, alloy, 5)
        for sp in range(14):
            sa = sp * tau / 14.0
            bk.cylinder((0.015 if sp % 2 == 0 else -0.015, y_w, zc), (0.0, y_w + (r - 0.024) * cos(sa), zc + (r - 0.024) * sin(sa)), 0.0032, chrome, 4)
    bk.cylinder((0.0, -0.50, zc), (0.0, -0.34, 0.92), 0.016, bike_mat, 8)
    bk.cylinder((-0.22, -0.33, 0.94), (0.22, -0.33, 0.94), 0.013, chrome, 8)
    bk.cylinder((0.0, -0.35, 0.70), (0.0, 0.08, 0.33), 0.022, bike_mat, 8)
    bk.cylinder((0.0, 0.08, 0.33), (0.0, 0.18, 0.82), 0.016, bike_mat, 8)
    bk.cylinder((0.0, 0.08, 0.33), (0.0, 0.50, zc), 0.015, bike_mat, 8)
    bk.box((0.0, 0.19, 0.84), (0.13, 0.23, 0.045), rubber)

    # 2. Detailed green/black e-moped at (15.4, 18.4)
    mp = root.child((15.4, 18.4, 0.15), 1.62)
    rw = 0.215
    for y_w in (-0.54, 0.54):
        for i in range(18):
            a0, a1 = i * tau / 18.0, (i + 1) * tau / 18.0
            mp.cylinder((0.0, y_w + rw * cos(a0), rw + 0.02 + rw * sin(a0)), (0.0, y_w + rw * cos(a1), rw + 0.02 + rw * sin(a1)), 0.042, rubber, 6)
        mp.cylinder((-0.03, y_w, rw + 0.02), (0.03, y_w, rw + 0.02), 0.12, alloy, 12)
    mp.box((0.0, 0.0, 0.28), (0.28, 0.82, 0.11), moped_green)
    mp.beam((0.0, -0.36, 0.28), (0.0, -0.42, 0.86), 0.24, 0.16, moped_green)
    mp.cylinder((0.0, -0.42, 0.86), (0.0, -0.38, 1.04), 0.022, alloy, 8)
    mp.cylinder((-0.27, -0.38, 1.05), (0.27, -0.38, 1.05), 0.016, rubber, 8)
    mp.box((0.0, 0.24, 0.52), (0.26, 0.52, 0.26), moped_green)
    mp.box((0.0, 0.22, 0.68), (0.25, 0.48, 0.08), rubber)
    mp.box((0.0, -0.52, 0.72), (0.24, 0.20, 0.18), alloy)


def build_env(ir, root):
    """Build 3D-blade Greenland hedges, broom-crown winter ash trees, POSCO thuja row, avenue lamps & signs."""
    white_pole = ir.mat("WG_E_WhitePole", "#eceee9", kind="paint", rough=0.28, metal=0.18)
    galv = ir.mat("WG_E_Galv", "#bcc2c8", kind="metal", rough=0.30, metal=0.74)
    dark_steel = ir.mat("WG_E_DarkSteel", "#262b31", kind="metal", rough=0.44, metal=0.52)
    sign_blue = ir.mat("WG_E_SignBlue", "#1c56a6", kind="paint", rough=0.30)
    sign_yellow = ir.mat("WG_E_SignYellow", "#deb028", kind="paint", rough=0.34)
    sign_white = ir.mat("WG_E_SignWhite", "#f4f5f0", kind="paint", rough=0.32)
    lamp_emit = ir.mat("WG_E_Lamp", "#f8f0da", rough=0.22, emit=0.95)
    chrome = ir.mat("WG_E_Chrome", "#dce3e8", kind="metal", rough=0.15, metal=0.86)
    rubber = ir.mat("WG_E_Rubber", "#1d1f21", rough=0.78)
    bike_silver = ir.mat("WG_E_BikeSilver", "#6e7680", kind="metal", rough=0.28, metal=0.62)
    moped_green = ir.mat("WG_E_MopedGreen", "#2e9b4f", kind="paint", rough=0.26)

    bark_dark = ir.mat("WG_E_Bark", "#554c42", rough=0.90)
    bark_wash = ir.mat("WG_E_BarkWash", "#dfdcd2", rough=0.86)
    red_band = ir.mat("WG_E_WashBand", "#9c382f", rough=0.78)
    wood_mat = ir.mat("WG_E_Wood", "#665a4c", rough=0.86)
    twig_mat = ir.mat("WG_E_Twig", "#4b4339", rough=0.85)
    gold_wood = ir.mat("WG_E_GoldWood", "#8d7049", rough=0.82)
    gold_twig = ir.mat("WG_E_GoldTwig", "#a68453", rough=0.80)
    soil = ir.mat("WG_E_Soil", "#433b31", rough=0.94)
    kerb = ir.mat("WG_E_Kerb", "#8e8c85", rough=0.78)

    hedge_leaves = [
        ir.mat("WG_E_Hedge0", "#28341f", kind="leaf", rough=0.78),
        ir.mat("WG_E_Hedge1", "#3b4a2c", kind="leaf", rough=0.76),
        ir.mat("WG_E_Hedge2", "#4e5c37", kind="leaf", rough=0.76),
        ir.mat("WG_E_Hedge3", "#61663f", kind="leaf", rough=0.79),
        ir.mat("WG_E_Hedge4", "#334227", kind="leaf", rough=0.77),
    ]
    pines = [
        ir.mat("WG_E_Pine0", "#1f301e", kind="leaf", rough=0.75),
        ir.mat("WG_E_Pine1", "#2c4128", kind="leaf", rough=0.73),
        ir.mat("WG_E_Pine2", "#3b5231", kind="leaf", rough=0.72),
        ir.mat("WG_E_Pine3", "#4c5b33", kind="leaf", rough=0.74),
        ir.mat("WG_E_Pine4", "#253823", kind="leaf", rough=0.76),
    ]

    # 1. Thousands-of-blades 3D winter boxwood hedge planters (ZERO Wave-1 green cubes!)
    # Corner hedge behind stone pallet stacks & along NW corner return (step_47 & WJ_detail_02!)
    _organic_hedge_box(root, Random(72001), hedge_leaves, 5.2, 8.6, 20.6, 24.8, z_base=0.15, height=0.88, step=0.145)
    _organic_hedge_box(root, Random(72002), hedge_leaves, 9.8, 14.2, 20.4, 21.8, z_base=0.15, height=0.74, step=0.15)
    # POSCO plaza landscape hedges (step_51_se2 right!)
    _organic_hedge_box(root, Random(72003), hedge_leaves, 72.0, 118.0, 20.0, 21.6, z_base=0.15, height=0.82, step=0.18)

    # 2. Row of organic dark conical thuja/cypresses in front of POSCO's louvered glass wedge podium (step_51_se2 right!)
    for idx, (cx, cy, csc) in enumerate(((76.0, 23.0, 1.02), (83.5, 23.2, 1.08), (91.0, 23.2, 1.04), (98.5, 23.4, 1.00), (106.0, 23.5, 1.05))):
        _organic_thuja_cypress(root.child((cx, cy, 0.15)), Random(72010 + idx), bark_dark, pines, scale=csc, n_whorls=20)

    # 3. Whitewashed 11-15 bough broom-crown winter ash street trees along hoarding sidewalk (WJ_02_facade & step_51_se2!)
    for idx, (tx, ty, tsc, det, eb) in enumerate((
        (19.6, 19.1, 1.05, 2, 2),
        (28.2, 19.1, 1.10, 2, 4),
        (36.8, 19.1, 1.06, 2, 4),
        (45.4, 19.1, 1.04, 2, 2),
        (54.0, 19.1, 1.00, 2, 0),
        (63.0, 19.1, 0.98, 1, 0),
        (72.5, 19.1, 0.98, 1, 0),
        (86.0, 19.1, 0.96, 1, 0),
        (102.0, 19.1, 0.96, 1, 0),
    )):
        _broom_crown_winter_tree(
            root.child((tx, ty, 0.15)), Random(72030 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_steel,
            scale=tsc, with_pit=True, detail=det, extra_boughs=eb,
        )

    # Distant winter street tree screen across NE branch-street T-intersection end (ly ~ 181, step_47_seed!)
    for idx, bx in enumerate((-15.0, -5.5, 4.0)):
        _broom_crown_winter_tree(
            root.child((bx, 181.2, 0.15)), Random(72085 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_steel,
            scale=1.08, with_pit=False, detail=1,
        )

    # Golden-twigged winter willow / deciduous tree cluster along NE branch sidewalk left of podium (step_47_seed & step_55_nw2!)
    for idx, (wx, wy, wsc, is_gold) in enumerate((
        (4.8, 27.5, 1.06, True),
        (4.8, 36.5, 1.02, True),
        (4.8, 46.5, 1.00, False),
        (4.8, 58.0, 0.96, False),
        (4.8, 72.0, 0.95, False),
        (-16.2, 16.0, 0.98, False),
        (-16.2, 30.0, 0.96, False),
        (-16.2, 46.0, 0.95, False),
        (-16.2, 64.0, 0.94, False),
    )):
        _broom_crown_winter_tree(
            root.child((wx, wy, 0.15)), Random(72060 + idx),
            bark_dark, bark_wash, red_band,
            gold_wood if is_gold else wood_mat,
            gold_twig if is_gold else twig_mat,
            soil, kerb, dark_steel,
            scale=wsc, with_pit=(wy < 50.0), detail=(2 if wy < 42.0 and wx > 0 else 1), golden_willow=is_gold,
        )

    # Behind-camera SW Hongtai East St sidewalk trees (coarse detail=0 behind NE-looking cameras!)
    for idx, tx in enumerate(range(10, 145, 24)):
        _broom_crown_winter_tree(
            root.child((float(tx), -15.5, 0.15)), Random(72100 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_steel,
            scale=0.94, with_pit=False, detail=0,
        )

    # 4. Sleek white dual-curved-arm avenue lampposts (hero at (26.2, 12.4) & (66.5, 12.4) in Main & Offset!), guide sign & bikes
    for lx in (26.2, 66.5, 108.0, 150.0):
        _white_curved_avenue_lamp(root, white_pole, dark_steel, sign_blue, lamp_emit, lx, 12.4, yaw=0.0)
    # Blue-sleeved utility/signal post on sidewalk at (33.5, 18.2) visible in step_51_se2!
    p_util = root.child((33.5, 18.2, 0.15))
    p_util.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.35), 0.115, sign_blue, 12)
    p_util.cylinder((0.0, 0.0, 1.35), (0.0, 0.0, 5.10), 0.092, white_pole, 12, r2=0.078)
    for zb in (3.5, 4.1, 4.7):
        p_util.box((0.0, -0.10, zb), (0.16, 0.14, 0.36), white_pole)
    # NE branch street curved white lampposts
    for ly in (32.0, 68.0, 106.0):
        _white_curved_avenue_lamp(root, white_pole, dark_steel, sign_blue, lamp_emit, 3.6, ly, yaw=0.5 * pi)

    _corner_blue_guide_sign(root, galv, sign_blue, sign_yellow, sign_white, dark_steel, 11.6, 18.6)
    _detailed_bike_and_emoped(root, bike_silver, moped_green, rubber, galv, chrome)


# ==============================================================================
# 2. SHOWROOM-GRADE SMOOTH-LOFTED VEHICLES (CONTRAST-ROOF WHITE SUV, BLUE SUV,
#    OBSIDIAN SALOONS, BURGUNDY INTERSECTION SUV & BLUE DELIVERY RIDER)
# ==============================================================================

def _traffic_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("pearl_white", "#f1f0ea", 0.17, 0.16, "paint"),
        ("royal_blue", "#1e5bb8", 0.17, 0.44, "paint"),
        ("obsidian", "#15181d", 0.14, 0.48, "paint"),
        ("burgundy", "#48222e", 0.18, 0.38, "paint"),
        ("silver", "#c4c9ce", 0.20, 0.52, "paint"),
        ("rider_blue", "#1d68c4", 0.38, 0.08, "paint"),
        ("rubber", "#1d1f21", 0.78, 0.015, "plain"),
        ("liner", "#12161b", 0.48, 0.06, "plain"),
        ("plastic_trim", "#23272c", 0.54, 0.08, "plain"),
        ("alloy", "#9aa1a8", 0.24, 0.76, "metal"),
        ("chrome", "#e1e7ec", 0.12, 0.90, "metal"),
        ("disc", "#686d73", 0.36, 0.66, "metal"),
        ("headlamp", "#eef5f9", 0.07, 0.38, "plain"),
        ("taillamp", "#c61e1b", 0.14, 0.16, "paint"),
        ("plate_blue", "#1d4b8f", 0.32, 0.14, "paint"),
        ("plate_ev", "#2da44e", 0.30, 0.14, "paint"),
        ("plate_white", "#f2f2ee", 0.42, 0.04, "plain"),
        ("seat", "#23282f", 0.68, 0.03, "plain"),
        ("seat_cream", "#9a9183", 0.65, 0.02, "plain"),
        ("dash", "#181d22", 0.52, 0.05, "plain"),
        ("skin", "#c68f6e", 0.63, 0.0, "plain"),
        ("coat_dark", "#232932", 0.79, 0.0, "plain"),
        ("coat_camel", "#9e7d5b", 0.75, 0.0, "plain"),
        ("scarf", "#cfc9bc", 0.81, 0.0, "plain"),
        ("denim", "#344254", 0.81, 0.0, "plain"),
        ("hair", "#221d1b", 0.58, 0.0, "plain"),
    ):
        p[name] = ir.mat("WG_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WG_T_glass", "#1c2e38", kind="glass", rough=0.072, metal=0.12)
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


def _skirt(b, m, paint, arch_trim, ends, w, axles, r, z_belt, z_sill=0.16):
    front_raw, rear_raw = ends
    front, rear = front_raw + 0.10, rear_raw - 0.09
    cut = r + 0.032
    knots = [front, front + 0.06, front + 0.16, rear - 0.16, rear - 0.06, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 20.0) for j in range(21))
        knots.extend((y - cut - 0.016, y + cut + 0.016))
    stations = sorted(y for y in knots if front - 1e-4 <= y <= rear + 1e-4)
    inset = 0.25
    # Low chassis liner box capped strictly at z_sill + 0.22 (NEVER pokes through sloped hoods!)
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


def _showroom_auto(b, m, paint, *, kind="suv", contrast_black_roof=False, ev=False):
    """Showroom-grade smooth-lofted SUV (optional floating gloss-black contrast roof per WJ_02_facade!) or 3-box saloon.

    Uses 3-piece lower-body architecture (front nose cap ahead of front arch + rear bumper cap behind rear arch +
    upper shoulder loft strictly above wheel-arch apex z_arch) so ALL 4 wheel wells stay 100% open dark 3D cavities!
    """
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

    _skirt(b, m, paint, arch_m, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill)

    # 1) Front nose bumper cap strictly AHEAD of front wheel arch (never crosses wheel opening!)
    _shell(
        b,
        paint,
        (
            (z_sill + 0.08, w - 0.055, -half + 0.05, y_fcap, 0.24),
            (nose_z0, w - 0.015, -half, y_fcap + 0.01, 0.25),
            (z_arch + 0.015, w - 0.026, -half + 0.19, y_fcap + 0.03, 0.23),
        ),
        corners=6,
    )
    # 2) Rear bumper cap strictly BEHIND rear wheel arch (never crosses wheel opening!)
    _shell(
        b,
        paint,
        (
            (z_sill + 0.08, w - 0.055, y_rcap, half - 0.04, 0.22),
            (nose_z0 + 0.02, w - 0.016, y_rcap - 0.01, half + 0.01, 0.23),
            (z_arch + 0.015, w - 0.026, y_rcap - 0.03, half - 0.01, 0.21),
        ),
        corners=6,
    )
    # 3) Full-length upper hood/shoulder/decklid loft strictly ABOVE wheel-arch apex z_arch!
    _shell(
        b,
        paint,
        (
            (z_arch, w - 0.024, -half + 0.18, half - 0.01, 0.23),
            (0.5 * (z_arch + z_belt + 0.04), w - 0.044, -half + 0.54, half - 0.04, 0.20),
            (z_belt + 0.045, w - 0.070, hood_y, deck_end, 0.18),
        ),
        corners=6,
    )
    if kind == "suv":
        # Lower dark skid bumper skirt, side corner intakes & silver chin plate (matching white & blue SUVs in step_47_seed!)
        b.box((0.0, -half + 0.025, 0.35), (1.18, 0.055, 0.13), m["plastic_trim"])
        b.box((0.0, -half + 0.010, 0.29), (0.86, 0.038, 0.052), m["alloy"])
        for d in (-1, 1):
            b.box((d * 0.66, -half + 0.085, 0.44), (0.20, 0.05, 0.11), m["liner"])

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
    _shell(b, m["glass"], glass_rows, corners=6)

    roof_m = m["obsidian"] if contrast_black_roof else paint
    pillar_m = m["obsidian"] if contrast_black_roof else paint
    _shell(
        b,
        roof_m,
        (
            (z_top - 0.068, w - 0.164, w_top - 0.03, rear_roof + 0.04, 0.15),
            (z_top - 0.022, w - 0.194, w_top + 0.05, rear_roof - 0.04, 0.14),
            (z_top, w - 0.275, w_top + 0.18, rear_roof - 0.16, 0.11),
        ),
        corners=6,
    )
    for d in (-1, 1):
        wb, wt = d * (w - 0.073), d * (w - 0.168)
        b.beam((wb, hood_y + 0.02, z_g0), (wt, w_top - 0.01, z_g2), 0.072, 0.082, pillar_m)
        b.beam((wb, 0.24, z_g0), (wt, 0.22, z_g2), 0.105, 0.074, m["liner"])
        b.beam((d * (w - 0.125), rear_belt - 0.08, z_g0), (d * (w - 0.215), rear_roof - 0.05, z_g2), 0.14, 0.12, pillar_m)
        b.beam((wt, w_top - 0.01, z_g2), (wt, rear_roof - 0.02, z_g2), 0.054, 0.060, roof_m)
        if kind == "suv":
            # Silver roof rails
            b.beam((d * (w - 0.23), w_top + 0.18, z_top + 0.018), (d * (w - 0.24), rear_roof - 0.14, z_top + 0.015), 0.032, 0.026, m["alloy"])
        b.beam((wb, hood_y + 0.04, z_g0 + 0.005), (wb, rear_belt - 0.05, z_g0 + 0.005), 0.020, 0.018, m["chrome"])
        for yh in (0.08, 0.92):
            b.box((d * (w - 0.004), yh, z_belt - 0.08), (0.018, 0.15, 0.026), paint)
        b.beam((d * (w - 0.045), hood_y + 0.24, z_belt + 0.07), (d * (w + 0.105), hood_y + 0.26, z_belt + 0.15), 0.046, 0.044, m["liner"])
        b.cylinder((d * (w - 0.015), hood_y + 0.24, z_belt + 0.16), (d * (w + 0.155), hood_y + 0.22, z_belt + 0.166), 0.054, pillar_m, 10, r2=0.044)
        zl = nose_z0 + 0.06
        b.beam((d * 0.46, -half + 0.09, zl), (d * (w - 0.08), -half + 0.27, zl + 0.055), 0.068, 0.076, m["liner"])
        b.beam((d * 0.47, -half + 0.078, zl + 0.014), (d * (w - 0.085), -half + 0.26, zl + 0.066), 0.048, 0.024, m["headlamp"])
        b.cylinder((d * 0.58, -half + 0.135, zl + 0.006), (d * 0.58, -half + 0.095, zl + 0.006), 0.025, m["headlamp"], 10)
        b.beam((d * 0.32, half - 0.04, z_belt - 0.04), (d * (w - 0.12), half - 0.09, z_belt - 0.01), 0.075, 0.115, m["taillamp"])

    # Hexagonal dark chrome-rimmed grille with 3D horizontal mesh slats
    gz = nose_z0 - 0.01
    b.box((0.0, -half + 0.010, gz), (0.92, 0.036, 0.19), m["chrome"])
    b.box((0.0, -half + 0.002, gz), (0.86, 0.032, 0.155), m["liner"])
    for gs in (-0.045, 0.0, 0.045):
        b.box((0.0, -half - 0.008, gz + gs), (0.80, 0.016, 0.016), m["alloy"])
    _license_plate(b, m, -half - 0.012, 0.39, facing_front=True, ev=ev)
    _license_plate(b, m, half - 0.010, 0.74, facing_front=False, ev=ev)


def _delivery_rider_emoped(b, m):
    """Blue-uniformed Beijing instant-delivery rider on e-moped with blue rear insulated box (WJ_02_axis!)."""
    rw = 0.225
    zc = rw + 0.048
    for y_w in (-0.58, 0.58):
        for i in range(18):
            a0, a1 = i * tau / 18.0, (i + 1) * tau / 18.0
            b.cylinder((0.0, y_w + rw * cos(a0), zc + rw * sin(a0)), (0.0, y_w + rw * cos(a1), zc + rw * sin(a1)), 0.048, m["rubber"], 6)
        b.cylinder((-0.035, y_w, zc), (0.035, y_w, zc), 0.13, m["alloy"], 12)
    b.box((0.0, 0.0, 0.27), (0.30, 0.88, 0.12), m["liner"])
    b.beam((0.0, -0.38, 0.28), (0.0, -0.45, 0.90), 0.28, 0.18, m["obsidian"])
    b.cylinder((-0.30, -0.40, 1.04), (0.30, -0.40, 1.04), 0.018, m["rubber"], 8)
    b.box((0.0, 0.12, 0.68), (0.28, 0.52, 0.10), m["seat"])
    # Signature royal-blue rear insulated delivery cube box
    b.box((0.0, 0.56, 0.94), (0.44, 0.44, 0.42), m["rider_blue"])
    b.box((0.0, 0.56, 1.155), (0.46, 0.46, 0.035), m["plate_white"])
    # Articulated blue-jacketed rider with blue helmet
    for side in (-1, 1):
        b.cylinder((side * 0.13, 0.02, 0.72), (side * 0.16, -0.18, 0.46), 0.075, m["denim"], 8, r2=0.062)
        b.cylinder((side * 0.16, -0.18, 0.46), (side * 0.14, -0.14, 0.28), 0.060, m["denim"], 8, r2=0.048)
        b.cylinder((side * 0.19, -0.02, 1.18), (side * 0.26, -0.36, 1.04), 0.064, m["rider_blue"], 8, r2=0.046)
    _shell(b, m["rider_blue"], ((0.72, 0.19, -0.14, 0.16, 0.08), (1.02, 0.20, -0.16, 0.15, 0.09), (1.26, 0.16, -0.12, 0.10, 0.07)), 4)
    _shell(b, m["rider_blue"], ((1.34, 0.105, -0.16, 0.06, 0.08), (1.50, 0.112, -0.16, 0.06, 0.09), (1.57, 0.085, -0.13, 0.03, 0.07)), 4)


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
    """Place hero service-lane parked SUVs/saloons (WJ_02_facade & step_51_se2) + branch traffic + delivery rider."""
    m = _traffic_palette(ir)
    # In _showroom_auto, front nose is at local -Y: rotating by local_yaw maps (0, -1) -> (sin(yaw), -cos(yaw)),
    # so yaw_nw = -0.5*pi faces (-1, 0) = NW toward intersection, and yaw_se = +0.5*pi faces (+1, 0) = SE!
    yaw_nw = -0.5 * pi
    yaw_se = 0.5 * pi

    # 1. Service-lane parked lineup behind yellow-white separator island (noses facing NW toward intersection per step_47 & step_51!):
    # Hero pearl-white SUV with gloss-black floating contrast roof!
    _showroom_auto(root.child((21.2, 15.1, 0.0), yaw_nw), m, m["pearl_white"], kind="suv", contrast_black_roof=True)
    # Metallic royal-blue crossover SUV right behind it!
    _showroom_auto(root.child((29.2, 15.1, 0.0), yaw_nw), m, m["royal_blue"], kind="suv", ev=True)
    # Twin obsidian-black executive saloons (center of step_51_se2!)
    _showroom_auto(root.child((37.6, 15.1, 0.0), yaw_nw), m, m["obsidian"], kind="sedan")
    _showroom_auto(root.child((46.0, 15.1, 0.0), yaw_nw), m, m["obsidian"], kind="sedan")
    # Dark SUV parked further SE near POSCO entrance (step_51_se2 right!)
    _showroom_auto(root.child((63.5, 16.2, 0.0), yaw_nw - 0.10), m, m["obsidian"], kind="suv")

    # 2. NE branch-street parked/moving white/silver cars & intersection burgundy SUV (step_47_seed left & step_55_nw2!)
    _showroom_auto(root.child((-12.6, 28.5, 0.0), pi), m, m["pearl_white"], kind="suv")
    _showroom_auto(root.child((-12.6, 42.5, 0.0), pi), m, m["silver"], kind="sedan")
    _showroom_auto(root.child((0.4, 36.0, 0.0), 0.0), m, m["pearl_white"], kind="sedan")
    _showroom_auto(root.child((-16.5, 4.2, 0.0), yaw_se - 0.18), m, m["burgundy"], kind="suv")

    # 3. Hongtai East St main-carriageway traffic & blue-uniformed delivery rider (WJ_02_axis & step_51_se2!)
    _showroom_auto(root.child((78.0, 6.2, 0.0), yaw_nw), m, m["pearl_white"], kind="sedan")
    _showroom_auto(root.child((96.0, -3.8, 0.0), yaw_se), m, m["obsidian"], kind="suv")
    _delivery_rider_emoped(root.child((49.5, 13.6, 0.0), yaw_se), m)

    # 4. Articulated winter CBD pedestrians on sidewalks & POSCO plaza
    for idx, (px, py, pyaw, pcoat) in enumerate((
        (3.2, 23.8, 0.10, "coat_dark"),
        (68.5, 20.4, yaw_nw, "coat_camel"),
        (-15.2, 21.0, 0.05, "coat_dark"),
    )):
        _winter_pedestrian(root.child((px, py, 0.15), pyaw), m, idx, 0.99, pcoat)
