"""GTA / zgc / R72 1080p64 Environment & Traffic for BJ03 C02 art751 (751 D·Park Steam-Pipe Corridor).

Upgrades Wave-1 to smooth lofted vehicles (silver Wuling microvan with sloped curved nose & open
22-seg wheel arches, west-facing yellow 3-wheel electric cargo tricycle with spoked front wheel,
red winter handlebar mitts & strapped rooftop parcel boxes/tarp sack per live Baidu f1 capture,
metallic-navy saloon, 16-spoke bikes & 8 winter visitors), 5 tapered stainless flagpoles, bolted
cast-iron spoked gate-valve hydrants, recursive crooked whitewashed winter trees, 22-whorl organic
conifers, 3-stake burlap-wrapped saplings (ART_02_closeup), and 3D-blade winter grass/hedge verges.

Local frame:
  origin = (3145.0, 8278.0, 0.0), rotation_deg = 0.0 (+X East, +Y North, +Z Up)
  Safe local bounds: lx in [-126.0, +228.0], ly in [-110.0, +110.0].
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


# ==============================================================================
# 1. INDUSTRIAL STREET KIT, BOTANICAL TREES, CONIFERS & 3-STAKE SAPLINGS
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
    """Recursive multi-joint crooked 3D woody winter branch (zero straight poles or detached triangles)."""
    n_segs = 3 if depth >= 2 else 2
    cur, cur_az, cur_p, cur_r = p0, az, pitch, r0
    seg_l = length / n_segs
    for s in range(n_segs):
        cur_az += rng.uniform(-0.34, 0.34)
        cur_p = max(-0.50, min(1.22, cur_p + rng.uniform(-0.25, 0.28)))
        dl = seg_l * rng.uniform(0.84, 1.16)
        nxt = (
            cur[0] + dl * cos(cur_az) * cos(cur_p),
            cur[1] + dl * sin(cur_az) * cos(cur_p),
            cur[2] + dl * sin(cur_p),
        )
        nxt_r = cur_r * (0.72 if depth > 0 else 0.48)
        sides = 6 if cur_r > 0.028 else (5 if cur_r > 0.012 else 4)
        _append_tube(verts, faces, mats, cur, nxt, cur_r, max(0.0025, nxt_r), sides, wood_mat if cur_r > 0.015 else twig_mat)
        if depth > 0 and (s > 0 or rng.random() < 0.78):
            side = 1.0 if ((s + depth) % 2 == 0) else -1.0
            _grow_crooked_limb(
                verts, faces, mats, nxt,
                cur_az + side * rng.uniform(0.44, 0.94),
                cur_p + rng.uniform(-0.30, 0.36),
                length * rng.uniform(0.54, 0.75),
                nxt_r * 0.78, depth - 1, rng, wood_mat, twig_mat,
            )
        cur, cur_r = nxt, nxt_r
    if depth > 0:
        for side in (-1.0, 1.0):
            _grow_crooked_limb(
                verts, faces, mats, cur,
                cur_az + side * rng.uniform(0.32, 0.72),
                cur_p + rng.uniform(-0.26, 0.34),
                length * rng.uniform(0.48, 0.68),
                cur_r * 0.82, depth - 1, rng, wood_mat, twig_mat,
            )


def _botanical_winter_tree(scope, rng, bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil_mat, kerb_mat, *, scale=1.0, with_pit=True, detail=2):
    if with_pit:
        scope.box((0.0, 0.0, 0.008), (1.24, 1.24, 0.016), soil_mat)
        for s in (-1.0, 1.0):
            scope.box((s * 0.66, 0.0, 0.028), (0.09, 1.38, 0.056), kerb_mat)
            scope.box((0.0, s * 0.66, 0.028), (1.20, 0.09, 0.056), kerb_mat)
    sc = scale * rng.uniform(0.92, 1.10)
    az = rng.random() * tau
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.04 * cos(az), 0.04 * sin(az), 0.62 * sc)
    p2 = (0.08 * cos(az), 0.08 * sin(az), 1.18 * sc)
    p3 = (0.14 * cos(az + 0.3), 0.14 * sin(az + 0.3), rng.uniform(2.65, 3.15) * sc)
    scope.cylinder(p0, p1, 0.22 * sc, bark_wash, 10, r2=0.18 * sc)
    scope.cylinder(p1, p2, 0.18 * sc, bark_wash, 10, r2=0.155 * sc)
    scope.cylinder(p2, (p2[0], p2[1], p2[2] + 0.045), 0.157 * sc, red_band, 10, r2=0.154 * sc)
    scope.cylinder((p2[0], p2[1], p2[2] + 0.045), p3, 0.153 * sc, bark_dark, 10, r2=0.122 * sc)
    for k in range(5):
        ra = az + k * tau / 5.0
        scope.cylinder((0.38 * sc * cos(ra), 0.38 * sc * sin(ra), 0.01), (0.05 * sc * cos(ra), 0.05 * sc * sin(ra), 0.32 * sc), 0.024 * sc, bark_wash, 6, r2=0.078 * sc)

    tv, tf, tm = [], [], []
    last = p3
    n_boughs = 7 if detail >= 2 else 5
    for i in range(n_boughs):
        hf = (i + 0.5) / n_boughs
        a = az + 2.39996 * i + rng.uniform(-0.22, 0.22)
        joint = (last[0] + 0.10 * cos(a * 0.5), last[1] + 0.10 * sin(a * 0.5), p3[2] + sc * (0.16 + 2.55 * hf))
        scope.cylinder(last, joint, max(0.036, (0.115 - 0.070 * hf) * sc), bark_dark, 8, r2=max(0.028, (0.102 - 0.068 * hf) * sc))
        last = joint
        _grow_crooked_limb(
            tv, tf, tm, joint, a, rng.uniform(0.28, 0.76),
            sc * (2.30 - 0.75 * hf) * rng.uniform(0.88, 1.12),
            max(0.028, (0.078 - 0.032 * hf) * sc),
            depth=detail, rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
        )
    if tf:
        scope.mesh(tv, tf, tm)


def _flagpoles(root, steel_bright, steel_dark, brass_mat, rope_mat):
    """5 staggered tapered brushed-stainless flagpoles along South curb (3 in Main foreground + 2 behind per r1!)."""
    for idx, lx in enumerate((-0.85, 1.75, 4.28, 5.77, 7.34)):
        # Keep lx=-0.85 at y=-5.15 well outside Main camera (-0.3,-0.1) forward frustum while visible in r1 context!
        ly = -5.15 if lx < 2.5 else -3.95
        p = root.child((lx, ly, 0.16))
        p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.028), 0.165, steel_dark, 20)
        for b_i in range(6):
            ba = b_i * tau / 6.0
            p.cylinder((0.125 * cos(ba), 0.125 * sin(ba), 0.028), (0.125 * cos(ba), 0.125 * sin(ba), 0.044), 0.012, steel_dark, 6)
        p.cylinder((0.0, 0.0, 0.028), (0.0, 0.0, 0.17), 0.115, steel_bright, 20, r2=0.084)
        p.cylinder((0.0, 0.0, 0.17), (0.0, 0.0, 5.20), 0.080, steel_bright, 20, r2=0.060)
        p.cylinder((0.0, 0.0, 5.20), (0.0, 0.0, 11.90), 0.060, steel_bright, 16, r2=0.036)
        p.cylinder((0.0, 0.0, 11.90), (0.0, 0.0, 12.06), 0.052, brass_mat, 16, r2=0.018)
        for z_ring, r_ring in ((2.18, 0.076), (5.18, 0.065)):
            p.cylinder((0.0, 0.0, z_ring), (0.0, 0.0, z_ring + 0.07), r_ring, steel_dark, 16)
        # Halyard tie-off cleat, pulley & double halyard lines
        p.box((0.0, 0.082, 1.38), (0.026, 0.048, 0.20), steel_dark)
        p.cylinder((0.018, 0.082, 1.38), (0.012, 0.046, 11.82), 0.0045, rope_mat, 6)
        p.cylinder((-0.018, 0.082, 1.38), (-0.012, 0.046, 11.82), 0.0042, rope_mat, 6)


def _valve_hydrant(root, cast_iron, rust_iron, brass_mat, x, y, z0=0.16):
    """High-detail bolted cast-iron rising-stem gate-valve hydrant behind the rounded south curb bullnose."""
    v = root.child((x, y, z0))
    v.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.045), 0.24, cast_iron, 22)
    for b_i in range(8):
        ba = b_i * tau / 8.0
        v.cylinder((0.195 * cos(ba), 0.195 * sin(ba), 0.045), (0.195 * cos(ba), 0.195 * sin(ba), 0.065), 0.013, rust_iron, 6)
    v.cylinder((0.0, 0.0, 0.045), (0.0, 0.0, 0.39), 0.138, cast_iron, 18, r2=0.116)
    # Horizontal flanged side outlets with 6 flange bolts each
    v.cylinder((-0.22, 0.0, 0.24), (0.22, 0.0, 0.24), 0.086, cast_iron, 16)
    for sx in (-0.22, 0.22):
        sgn = 1.0 if sx > 0 else -1.0
        v.cylinder((sx, 0.0, 0.24), (sx + sgn * 0.028, 0.0, 0.24), 0.132, rust_iron, 18)
        v.cylinder((sx + sgn * 0.028, 0.0, 0.24), (sx + sgn * 0.046, 0.0, 0.24), 0.095, cast_iron, 16)
        for fb in range(6):
            fa = fb * tau / 6.0
            v.cylinder(
                (sx + sgn * 0.028, 0.105 * cos(fa), 0.24 + 0.105 * sin(fa)),
                (sx + sgn * 0.042, 0.105 * cos(fa), 0.24 + 0.105 * sin(fa)),
                0.010, rust_iron, 6,
            )
    # Bolted bonnet, brass rising stem & 24-chord spoked handwheel
    v.cylinder((0.0, 0.0, 0.39), (0.0, 0.0, 0.44), 0.165, rust_iron, 18)
    v.cylinder((0.0, 0.0, 0.44), (0.0, 0.0, 0.50), 0.058, cast_iron, 14)
    v.cylinder((0.0, 0.0, 0.50), (0.0, 0.0, 0.67), 0.024, brass_mat, 12)
    r_w = 0.195
    for i in range(24):
        a0, a1 = i * tau / 24.0, (i + 1) * tau / 24.0
        v.cylinder((r_w * cos(a0), r_w * sin(a0), 0.635), (r_w * cos(a1), r_w * sin(a1), 0.635), 0.018, cast_iron, 8)
    for sp in range(5):
        sa = sp * tau / 5.0
        v.cylinder((0.0, 0.0, 0.635), (r_w * cos(sa), r_w * sin(sa), 0.635), 0.014, cast_iron, 6)
    v.cylinder((0.0, 0.0, 0.615), (0.0, 0.0, 0.655), 0.042, cast_iron, 12)


def _propped_sapling(scope, rng, bark, wood_mat, twig, stake_wood, burlap_mat, leaf_mats, *, with_leaves=True):
    """3-stake wooden-propped young tree with burlap trunk wrap & 3D folded foliage sprays (ART_02_closeup!)."""
    sc = rng.uniform(0.94, 1.12)
    scope.cylinder((0.0, 0.0, 0.0), (0.02, -0.02, 0.45 * sc), 0.082 * sc, bark, 10, r2=0.072 * sc)
    # Authentic Beijing burlap/straw rope winter trunk wrap from Z=0.45..1.48 m!
    for w_i in range(11):
        za = (0.45 + w_i * 0.092) * sc
        zb = za + 0.088 * sc
        scope.cylinder((0.015, -0.015, za), (0.018, -0.018, zb), (0.074 - 0.0012 * w_i) * sc, burlap_mat, 10)
    top = (0.02, -0.02, 2.38 * sc)
    scope.cylinder((0.018, -0.018, 1.46 * sc), top, 0.062 * sc, bark, 9, r2=0.052 * sc)

    # Rope collar + 3 diagonal wooden support poles
    scope.cylinder((0.018, -0.018, 1.38 * sc), (0.018, -0.018, 1.49 * sc), 0.078 * sc, stake_wood, 10)
    for k in range(3):
        ang = k * tau / 3.0 + 0.35
        foot = (0.74 * sc * cos(ang), 0.74 * sc * sin(ang), 0.0)
        tie = (0.065 * cos(ang), 0.065 * sin(ang), 1.44 * sc)
        scope.cylinder(foot, tie, 0.030 * sc, stake_wood, 7, r2=0.025 * sc)

    tv, tf, tm = [], [], []
    lv, lf, lm = [], [], []
    for i in range(6):
        ang = i * tau / 6.0 + rng.uniform(-0.24, 0.24)
        _grow_crooked_limb(tv, tf, tm, top, ang, rng.uniform(0.45, 0.88), 1.75 * sc, 0.038 * sc, depth=2, rng=rng, wood_mat=wood_mat, twig_mat=twig)
        if with_leaves and leaf_mats:
            for sp in range(18):
                rad = rng.uniform(0.35, 1.35) * sc
                la = ang + rng.uniform(-0.55, 0.55)
                px = top[0] + rad * cos(la)
                py = top[1] + rad * sin(la)
                pz = top[2] + rng.uniform(0.25, 1.55) * sc
                span = rng.uniform(0.14, 0.24)
                ca, sa = cos(la), sin(la)
                wx, wy = -0.38 * span * sa, 0.38 * span * ca
                k0 = len(lv)
                for f, w, sag in ((0.0, 0.0, 0.0), (0.36, -0.92, 0.07), (0.54, 0.94, 0.09), (0.78, -0.56, 0.10), (1.0, 0.06, -0.14)):
                    lv.append((px + span * ca * f + wx * w, py + span * sa * f + wy * w, pz + span * (0.28 * f + 0.18 * w + sag)))
                lf.extend(((k0, k0 + 1, k0 + 2), (k0 + 1, k0 + 3, k0 + 2), (k0 + 2, k0 + 3, k0 + 4)))
                mp = leaf_mats[(i + sp) % len(leaf_mats)]
                lm.extend((mp, mp, leaf_mats[(i + sp + 1) % len(leaf_mats)]))
    if tf:
        scope.mesh(tv, tf, tm)
    if lf:
        scope.mesh(lv, lf, lm)


def _organic_conifer(scope, rng, bark, pine_mats):
    """24-whorl organic winter juniper/pine rising behind the 751 pipe corridor & BAZAAR pavilion."""
    h = rng.uniform(6.8, 8.9)
    scope.cylinder((0.0, 0.0, 0.0), (0.04, -0.03, h * 0.62), 0.17, bark, 9, r2=0.078)
    scope.cylinder((0.04, -0.03, h * 0.62), (0.02, 0.02, h * 0.95), 0.078, bark, 7, r2=0.022)
    verts, faces, mats = [], [], []
    n_whorls = 24
    for k in range(n_whorls):
        t = k / n_whorls
        zc = h * (0.18 + 0.79 * t)
        rad = (1.45 - 1.02 * t) * rng.uniform(0.84, 1.15)
        n_sprays = 8 if t < 0.68 else 5
        base_az = rng.random() * tau
        for j in range(n_sprays):
            az = base_az + j * tau / n_sprays + rng.uniform(-0.26, 0.26)
            r_mid = rad * rng.uniform(0.45, 0.98)
            cx, cy = r_mid * cos(az), r_mid * sin(az)
            cz = zc + rng.uniform(-0.16, 0.20)
            scope.cylinder((0.0, 0.0, zc - 0.10), (cx * 0.84, cy * 0.84, cz), 0.032 * (1.1 - 0.5 * t), bark, 5, r2=0.010)
            for sub in range(3):
                sa_az = az + (sub - 1) * 0.48
                span = rng.uniform(0.28, 0.52) * (1.12 - 0.45 * t)
                ux, uy = cos(sa_az), sin(sa_az)
                wx, wy = -uy, ux
                ox, oy, oz = cx + 0.16 * ux, cy + 0.16 * uy, cz + 0.05 * sub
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


def _dormant_verge_tufts(root, rng, grass_mats, leaf_mats, x0, x1, y0, y1, z_base=0.16, count=650):
    """3D dormant winter grass blades & curled fallen leaf litter across the under-pipe soil/moss verge (R73!)."""
    verts, faces, mats = [], [], []
    for i in range(count):
        px = rng.uniform(x0, x1)
        py = rng.uniform(y0, y1)
        # Skip paved second doorway walkway [41.7, 45.9]
        if 41.6 <= px <= 46.0:
            continue
        for b in range(3):
            ang = rng.random() * tau
            ln = rng.uniform(0.06, 0.15)
            ht = rng.uniform(0.05, 0.13)
            ca, sa = cos(ang), sin(ang)
            wx, wy = -0.012 * sa, 0.012 * ca
            k = len(verts)
            verts.extend((
                (px - wx, py - wy, z_base),
                (px + wx, py + wy, z_base),
                (px + 0.55 * ln * ca, py + 0.55 * ln * sa, z_base + 0.68 * ht),
                (px + ln * ca, py + ln * sa, z_base + ht),
            ))
            faces.extend(((k, k + 1, k + 2), (k + 1, k + 3, k + 2)))
            gm = grass_mats[(i + b) % len(grass_mats)]
            mats.extend((gm, gm))
        if i % 3 == 0:
            la = rng.random() * tau
            ls = rng.uniform(0.05, 0.09)
            k2 = len(verts)
            verts.extend((
                (px, py, z_base + 0.004),
                (px + ls * cos(la), py + ls * sin(la), z_base + 0.018),
                (px + 0.7 * ls * cos(la + 1.05), py + 0.7 * ls * sin(la + 1.05), z_base + 0.011),
            ))
            faces.append((k2, k2 + 1, k2 + 2))
            mats.append(leaf_mats[i % len(leaf_mats)])
    if faces:
        root.mesh(verts, faces, mats)


def _floodlight_mast(root, dark_steel, galv, lamp_mat, x, y, z0=0.16):
    m = root.child((x, y, z0))
    m.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.9), 0.135, dark_steel, 14, r2=0.105)
    m.cylinder((0.0, 0.0, 0.9), (0.0, 0.0, 14.6), 0.104, dark_steel, 12, r2=0.058)
    m.beam((0.0, -0.62, 14.55), (0.0, 0.62, 14.55), 0.08, 0.08, galv)
    for sy in (-0.44, 0.44):
        m.box((-0.08, sy, 14.75), (0.26, 0.38, 0.30), dark_steel, local_yaw=0.18)
        m.box((-0.21, sy, 14.73), (0.03, 0.32, 0.24), lamp_mat, local_yaw=0.18)


def _park_lamp(root, dark_steel, galv, lamp_mat, x, y, side=1.0, z0=0.16):
    p = root.child((x, y, z0))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.85), 0.105, dark_steel, 12, r2=0.080)
    p.cylinder((0.0, 0.0, 0.85), (0.0, 0.0, 5.95), 0.076, dark_steel, 12, r2=0.048)
    pts = [(0.0, 0.0, 5.75), (0.0, side * 0.38, 6.02), (0.0, side * 0.82, 6.12), (0.0, side * 1.12, 6.06)]
    for a, c in zip(pts, pts[1:]):
        p.cylinder(a, c, 0.024, dark_steel, 8)
    p.box((0.0, side * 1.20, 6.05), (0.24, 0.46, 0.085), galv)
    p.box((0.0, side * 1.20, 6.00), (0.18, 0.38, 0.024), lamp_mat)


def _organic_hedge_strip(root, rng, leaf_mats, x0, x1, y_mid, z_base=0.16, width=0.72, height=0.76):
    """3D folded-blade winter boxwood hedge along South gallery annex wall (visible in live Baidu r1 capture!)."""
    length = x1 - x0
    root.box((0.5 * (x0 + x1), y_mid, z_base + 0.42 * height), (max(0.2, length - 0.30), max(0.2, width - 0.28), height * 0.70), leaf_mats[0])
    verts, faces, tones = [], [], []
    nx = max(8, int(length / 0.10))
    nz = max(4, int(height / 0.11))
    ny = max(4, int(width / 0.11))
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
        xx = x0 + (ix + 0.5) * (length / nx) + rng.uniform(-0.03, 0.03)
        for side, baz in ((-1.0, -0.5 * pi), (1.0, 0.5 * pi)):
            for iz in range(nz):
                zz = z_base + 0.05 + (iz + 0.5) * ((height - 0.05) / nz)
                add_sprig(xx, y_mid + side * (hw - 0.05), zz, baz + rng.uniform(-0.6, 0.6), rng.uniform(-0.2, 0.45), rng.uniform(0.11, 0.17), 1)
        for iy in range(ny):
            yy = y_mid - hw + 0.05 + (iy + 0.5) * ((width - 0.10) / ny)
            add_sprig(xx, yy, z_base + height - 0.03, rng.random() * tau, rng.uniform(0.2, 0.7), rng.uniform(0.11, 0.17), 2)
    root.mesh(verts, faces, tones)


def _rusted_plaza_pipe_artifacts(root, rust_iron, cast_iron, x, y, z0=0.16):
    """Industrial heritage flanged pipe spool & chevron bollard on south brick plaza (live Baidu r1 capture!)."""
    a = root.child((x, y, z0))
    a.cylinder((-0.28, 0.0, 0.22), (0.28, 0.0, 0.22), 0.14, rust_iron, 18)
    for sx in (-0.28, 0.28):
        a.cylinder((sx, 0.0, 0.22), (sx + (0.03 if sx > 0 else -0.03), 0.0, 0.22), 0.21, cast_iron, 20)
    t = root.child((x - 1.35, y - 0.15, z0))
    t.cylinder((-0.38, 0.0, 0.0), (0.0, 0.0, 0.46), 0.032, rust_iron, 10)
    t.cylinder((0.38, 0.0, 0.0), (0.0, 0.0, 0.46), 0.032, rust_iron, 10)


def build_env(ir, root):
    """Build 751 D·Park stainless flagpoles, cast-iron valve hydrants, botanical trees, conifers & saplings."""
    steel_bright = ir.mat("A751_E_Stainless", "#d4d9dd", kind="metal", rough=0.17, metal=0.90)
    steel_dark = ir.mat("A751_E_DarkIron", "#292e33", kind="metal", rough=0.44, metal=0.62)
    cast_iron = ir.mat("A751_E_CastValve", "#24272a", kind="metal", rough=0.52, metal=0.54)
    rust_iron = ir.mat("A751_E_RustIron", "#6f432d", kind="metal", rough=0.65, metal=0.38)
    brass = ir.mat("A751_E_Brass", "#bc984a", kind="metal", rough=0.26, metal=0.80)
    rope_mat = ir.mat("A751_E_Halyard", "#ccc8be", rough=0.72)
    lamp_emit = ir.mat("A751_E_Lamp", "#f7eed6", rough=0.24, emit=1.10)

    bark_dark = ir.mat("A751_E_Bark", "#544a3f", rough=0.90)
    bark_wash = ir.mat("A751_E_BarkWash", "#dedbd0", rough=0.87)
    red_band = ir.mat("A751_E_WashBand", "#9c382f", rough=0.78)
    wood_mat = ir.mat("A751_E_Wood", "#64594c", rough=0.86)
    twig = ir.mat("A751_E_Twig", "#463e35", rough=0.84)
    stake_wood = ir.mat("A751_E_Stake", "#826546", rough=0.80)
    burlap = ir.mat("A751_E_Burlap", "#9d8560", rough=0.90)
    soil = ir.mat("A751_E_Soil", "#41382e", rough=0.95)
    kerb = ir.mat("A751_E_Kerb", "#8a8881", rough=0.78)

    pines = [
        ir.mat("A751_E_Pine0", "#1f3220", kind="leaf", rough=0.75),
        ir.mat("A751_E_Pine1", "#2b4229", kind="leaf", rough=0.73),
        ir.mat("A751_E_Pine2", "#365031", kind="leaf", rough=0.72),
        ir.mat("A751_E_Pine3", "#253927", kind="leaf", rough=0.76),
    ]
    sapling_leaves = [
        ir.mat("A751_E_SapLeaf0", "#3a542b", kind="leaf", rough=0.71),
        ir.mat("A751_E_SapLeaf1", "#4b6735", kind="leaf", rough=0.70),
        ir.mat("A751_E_SapLeaf2", "#5d743b", kind="leaf", rough=0.72),
        ir.mat("A751_E_SapLeaf3", "#78693c", kind="leaf", rough=0.75),
    ]
    verge_grass = [
        ir.mat("A751_E_Grass0", "#455532", kind="leaf", rough=0.84),
        ir.mat("A751_E_Grass1", "#5a663b", kind="leaf", rough=0.83),
        ir.mat("A751_E_Grass2", "#786c45", kind="leaf", rough=0.85),
    ]

    # 1. Five tapered stainless flagpoles, cast-iron spoked valve hydrants & r1 rusted pipe-spool artifacts
    _flagpoles(root, steel_bright, steel_dark, brass, rope_mat)
    _valve_hydrant(root, cast_iron, rust_iron, brass, 9.30, -3.88, z0=0.16)
    _valve_hydrant(root, cast_iron, rust_iron, brass, 63.5, 4.55, z0=0.16)
    _rusted_plaza_pipe_artifacts(root, rust_iron, cast_iron, -2.6, -4.35, z0=0.16)
    _organic_hedge_strip(root, Random(75108), pines + sapling_leaves[:2], -20.5, -5.8, -11.4, z_base=0.16, width=0.75, height=0.82)
    _organic_hedge_strip(root, Random(75109), pines + sapling_leaves[:2], 65.5, 84.0, -11.5, z_base=0.16, width=0.75, height=0.82)

    # 2. High-mast twin floodlight above 2F glass atrium & park streetlamps
    _floodlight_mast(root, steel_dark, steel_bright, lamp_emit, 36.8, -11.4, z0=0.16)
    for lx_l in (52.0, 82.0, 112.0):
        _park_lamp(root, steel_dark, steel_bright, lamp_emit, lx_l, -4.15, side=1.0, z0=0.16)

    # 3. Under-pipe grass/litter verge + 3-stake burlap-wrapped saplings (ART_02_closeup!)
    _dormant_verge_tufts(root, Random(75105), verge_grass, sapling_leaves[2:], 36.0, 102.0, 4.35, 8.55, z_base=0.155, count=720)
    for idx, lx_t in enumerate((41.2, 55.2, 68.8, 81.5, 93.5)):
        root.box((lx_t, 4.82, 0.162), (0.96, 0.96, 0.02), soil)
        _propped_sapling(
            root.child((lx_t, 4.82, 0.16)),
            Random(75110 + idx),
            bark_dark, wood_mat, twig, stake_wood, burlap, sapling_leaves,
            with_leaves=(idx in (0, 2, 4)),
        )

    # 4. 24-whorl dark conifers rising behind BAZAAR & pipe corridor + botanical whitewashed winter trees
    for idx, (cx, cy) in enumerate(((33.2, 7.65), (36.4, 8.10), (59.5, 8.05), (63.2, 7.90), (96.0, 7.85))):
        _organic_conifer(root.child((cx, cy, 0.15)), Random(75130 + idx), bark_dark, pines)

    winter_locs = (
        (98.0, -5.8, 1.18, 2),
        (106.5, 5.35, 1.68, 2),
        (114.5, 5.2, 1.32, 2),
        (118.5, 4.65, 1.82, 2),
        (115.5, -4.85, 1.72, 2),
        (121.0, -6.4, 1.30, 2),
        (72.0, -5.6, 1.08, 2),
        (-16.5, -6.0, 1.10, 2),
        (-34.0, -5.8, 1.06, 1),
        (-28.0, 5.5, 1.08, 1),
    )
    for idx, (wx, wy, sc, det) in enumerate(winter_locs):
        _botanical_winter_tree(
            root.child((wx, wy, 0.16)), Random(75150 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig, soil, kerb,
            scale=sc, with_pit=True, detail=det,
        )


# ==============================================================================
# 2. GTA / zgc-GRADE SMOOTH LOFTED VEHICLES, WEST-FACING CARGO TRIKE & VISITORS
# ==============================================================================

def _traffic_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("silver", "#c8cdd2", 0.21, 0.54, "paint"),
        ("pearl_white", "#efeee8", 0.20, 0.16, "paint"),
        ("navy", "#1f3554", 0.20, 0.44, "paint"),
        ("slate", "#3d4650", 0.21, 0.48, "paint"),
        ("yellow", "#d59f1d", 0.36, 0.10, "paint"),
        ("yellow_dark", "#a67914", 0.42, 0.12, "paint"),
        ("courier_blue", "#1e5aa8", 0.30, 0.14, "paint"),
        ("mitt_red", "#b33642", 0.76, 0.0, "plain"),
        ("cardboard", "#bfa074", 0.84, 0.0, "plain"),
        ("cardboard_lt", "#dfd8c8", 0.80, 0.0, "plain"),
        ("tape_tan", "#c8a96e", 0.52, 0.0, "plain"),
        ("tarp_green", "#78806c", 0.84, 0.0, "plain"),
        ("bike_cyan", "#1f9bb6", 0.26, 0.22, "paint"),
        ("rubber", "#1d1f21", 0.78, 0.015, "plain"),
        ("liner", "#14181d", 0.46, 0.06, "plain"),
        ("plastic_trim", "#23262a", 0.54, 0.08, "plain"),
        ("alloy", "#8e959b", 0.26, 0.72, "metal"),
        ("chrome", "#d5dde2", 0.15, 0.85, "metal"),
        ("disc", "#686d72", 0.38, 0.65, "metal"),
        ("headlamp_housing", "#2a3137", 0.28, 0.45, "metal"),
        ("headlamp", "#eef5f8", 0.08, 0.38, "plain"),
        ("taillamp", "#c0221e", 0.16, 0.14, "paint"),
        ("amber", "#e27a1d", 0.20, 0.16, "paint"),
        ("plate_blue", "#1e4b8f", 0.32, 0.14, "paint"),
        ("plate_white", "#f2f2ee", 0.42, 0.04, "plain"),
        ("seat", "#272d34", 0.66, 0.03, "plain"),
        ("dash", "#1d2228", 0.54, 0.05, "plain"),
        ("skin", "#c68f6e", 0.63, 0.0, "plain"),
        ("coat_dark", "#232932", 0.79, 0.0, "plain"),
        ("coat_grey", "#5e646b", 0.77, 0.0, "plain"),
        ("coat_camel", "#9e7d5b", 0.75, 0.0, "plain"),
        ("coat_crimson", "#8f312c", 0.74, 0.0, "plain"),
        ("scarf", "#cfc9bc", 0.81, 0.0, "plain"),
        ("denim", "#344254", 0.81, 0.0, "plain"),
        ("hair", "#221d1b", 0.58, 0.0, "plain"),
    ):
        p[name] = ir.mat("A751_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("A751_T_glass", "#243842", kind="glass", rough=0.082, metal=0.10)
    p["lamp_glass"] = ir.mat("A751_T_lampglass", "#c8dce2", kind="glass", rough=0.06, metal=0.06)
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


def _wheels(b, m, axles, w, r, width=0.205, utility_steel=False):
    n = 28
    angles = sorted([tau * i / n for i in range(n)] + [1.5 * pi - 0.122, 1.5 * pi + 0.122])
    n = len(angles)
    rim_mat = m["alloy"] if utility_steel else m["chrome"]
    for y in axles:
        for d in (-1, 1):
            outside = w - 0.025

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
            band(rim_mat, ((0.64, 0.042), (0.61, 0.008), (0.575, 0.008), (0.54, 0.068)))
            b.cylinder(pt(0.0, 0.0, width * 0.92), pt(0.0, 0.0, 0.032), r * 0.56, m["liner"], 18)
            b.cylinder(pt(0.0, 0.0, 0.072), pt(0.0, 0.0, 0.052), r * 0.43, m["disc"], 18)
            if utility_steel:
                b.cylinder(pt(0.0, 0.0, 0.040), pt(0.0, 0.0, 0.010), r * 0.53, m["alloy"], 20, r2=r * 0.46)
                b.cylinder(pt(0.0, 0.0, 0.028), pt(0.0, 0.0, 0.003), r * 0.23, m["alloy"], 16, r2=r * 0.18)
                for i in range(8):
                    a = i * tau / 8.0 + 0.15 * y
                    b.cylinder(pt(a, r * 0.36, 0.020), pt(a, r * 0.36, 0.006), 0.020, m["liner"], 8)
                for i in range(4):
                    a = i * tau / 4.0
                    b.cylinder(pt(a, r * 0.12, 0.010), pt(a, r * 0.12, 0.001), 0.012, m["liner"], 6)
            else:
                b.cylinder(pt(0.0, 0.0, 0.034), pt(0.0, 0.0, 0.002), r * 0.21, m["alloy"], 16, r2=r * 0.17)
                for i in range(5):
                    a = i * tau / 5.0 + 0.21 * y
                    b.cylinder(pt(a, r * 0.125, 0.012), pt(a, r * 0.125, 0.002), 0.012, m["liner"], 6)
                    for off in (-0.11, 0.11):
                        b.beam(pt(a + off * 0.45, r * 0.17, 0.006), pt(a + off, r * 0.57, 0.010), 0.028, 0.017, m["chrome"])


def _skirt(b, m, paint, arch_trim, ends, w, axles, r, z_belt, z_sill=0.165, front_drop=0.23, utility_steel=False):
    front_raw, rear_raw = ends
    front, rear = front_raw + 0.11, rear_raw - 0.09
    cut = r + 0.048
    knots = [front, front + 0.06, front + 0.16, rear - 0.16, rear - 0.06, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 20.0) for j in range(21))
        knots.extend((y - cut - 0.016, y + cut + 0.016))
    stations = sorted(y for y in knots if front - 1e-4 <= y <= rear + 1e-4)
    inset = 0.24
    # Continuous full-length dark underbody & closed wheelhouse tubs (zero light leak through wheel arches!)
    b.box(
        (0.0, 0.5 * (front + 0.08 + rear - 0.08), 0.5 * (z_sill + z_belt - 0.12)),
        (2.0 * (w - inset), (rear - front) - 0.16, max(0.18, z_belt - 0.12 - z_sill)),
        m["liner"],
    )
    for y_ax in axles:
        b.cylinder((-w + 0.045, y_ax, r - 0.005), (w - 0.045, y_ax, r - 0.005), cut + 0.015, m["liner"], 20)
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
    _wheels(b, m, axles, w, r, utility_steel=utility_steel)


def _license_plate(b, m, y_pos, z_pos, facing_front=True):
    sgn = -1.0 if facing_front else 1.0
    b.box((0.0, y_pos, z_pos), (0.44, 0.022, 0.14), m["liner"])
    b.box((0.0, y_pos + sgn * 0.010, z_pos), (0.43, 0.012, 0.135), m["plate_blue"])
    for k, dx in enumerate((-0.145, -0.085, -0.01, 0.05, 0.108, 0.162)):
        b.box((dx, y_pos + sgn * 0.017, z_pos), (0.034 if k > 0 else 0.042, 0.006, 0.075), m["plate_white"])


def _wuling_microvan(b, m, paint):
    """Hero silver Wuling Hongguang S microvan in ART_01_facade with closed wheelhouses, flush pillars & detailed tailgate."""
    w, half, r_w, z_sill, z_belt, z_top = 0.835, 2.08, 0.305, 0.20, 1.00, 1.87
    axles = (-1.26, 1.22)
    _skirt(b, m, paint, paint, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.28, utility_steel=True)

    # Smooth downward-sloped short microvan hood, lower body & rear bumper step (zero vertical flat front cliff!)
    _shell(
        b,
        paint,
        (
            (z_sill + 0.02, w - 0.05, -half + 0.08, half - 0.02, 0.22),
            (0.45, w - 0.015, -half, half + 0.015, 0.24),
            (0.66, w - 0.018, -half + 0.06, half - 0.01, 0.23),
            (0.84, w - 0.030, -half + 0.26, half - 0.02, 0.20),
            (z_belt + 0.025, w - 0.042, -1.50, half - 0.03, 0.18),
        ),
        corners=6,
    )
    b.box((0.0, -half - 0.008, 0.35), (0.98, 0.045, 0.14), m["liner"])
    b.box((0.0, -half - 0.008, 0.65), (0.76, 0.045, 0.14), m["liner"])
    for dz in (-0.03, 0.02):
        b.box((0.0, -half - 0.024, 0.65 + dz), (0.72, 0.014, 0.016), m["chrome"])
    # Rear bumper lower black diffuser strip + twin red reflectors
    b.box((0.0, half + 0.008, 0.31), (1.34, 0.032, 0.085), m["plastic_trim"])
    for sx in (-0.52, 0.52):
        b.box((sx, half + 0.020, 0.31), (0.16, 0.014, 0.032), m["taillamp"])

    # 3D interior floor, 3 rows of seats + headrests, dashboard & steering wheel
    b.box((0.0, 0.15, z_belt - 0.14), (1.36, 3.10, 0.10), m["dash"])
    b.box((0.0, -1.22, z_belt + 0.02), (1.38, 0.34, 0.22), m["dash"])
    b.cylinder((-0.34, -1.02, z_belt + 0.14), (-0.34, -0.95, z_belt + 0.20), 0.15, m["liner"], 14)
    for sy in (-0.72, 0.12, 0.96):
        b.box((0.0, sy, z_belt + 0.04), (1.28, 0.38, 0.12), m["seat"])
        b.beam((0.0, sy + 0.14, z_belt + 0.06), (0.0, sy + 0.20, z_belt + 0.42), 1.24, 0.10, m["seat"])
        for hx in (-0.36, 0.36):
            b.box((hx, sy + 0.21, z_belt + 0.50), (0.20, 0.07, 0.13), m["seat"])

    # Slightly recessed transmissive curved glass greenhouse + flush wrap-over painted roof cap
    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.018, w - 0.062, -1.48, half - 0.07, 0.16),
            (z_top - 0.13, w - 0.108, -1.14, half - 0.12, 0.16),
            (z_top - 0.048, w - 0.140, -1.02, half - 0.16, 0.14),
        ),
        corners=6,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.065, w - 0.114, -1.06, half - 0.11, 0.15),
            (z_top - 0.020, w - 0.152, -0.98, half - 0.16, 0.14),
            (z_top, w - 0.215, -0.90, half - 0.22, 0.12),
        ),
        corners=6,
    )
    # Rear tailgate upper header, D-pillar corners, chrome license garnish & rear wiper (hero view in ART_01_facade!)
    b.box((0.0, half - 0.115, z_top - 0.06), (2.0 * (w - 0.13), 0.11, 0.065), paint)
    b.box((0.0, half - 0.045, z_belt + 0.01), (2.0 * (w - 0.06), 0.065, 0.075), paint)
    b.box((0.0, half - 0.008, 0.87), (0.64, 0.026, 0.048), m["chrome"])
    b.beam((0.02, half - 0.038, z_belt + 0.07), (0.34, half - 0.048, z_belt + 0.13), 0.018, 0.018, m["liner"])
    for side in (-1, 1):
        for yp, yt, pw, pmat in (
            (-1.46, -1.03, 0.115, paint),
            (-0.44, -0.42, 0.135, paint),
            (0.48, 0.48, 0.125, paint),
            (1.24, 1.22, 0.085, m["liner"]),
            (half - 0.06, half - 0.13, 0.185, paint),
        ):
            b.beam((side * (w - 0.044), yp, z_belt + 0.01), (side * (w - 0.114), yt, z_top - 0.052), 0.068, pw, pmat)
        # Continuous proud body-colored roof cant-rail & lower window belt trim
        b.beam((side * (w - 0.112), -1.03, z_top - 0.056), (side * (w - 0.112), half - 0.12, z_top - 0.056), 0.058, 0.068, paint)
        b.beam((side * (w - 0.045), -1.42, z_belt + 0.012), (side * (w - 0.045), half - 0.06, z_belt + 0.012), 0.032, 0.028, m["plastic_trim"])
        # Sliding door track, pull handles, wing mirrors, proud headlamps & tall 3-chamber vertical ruby/clear tail lamps!
        b.box((side * (w - 0.004), 0.64, 0.91), (0.016, 1.08, 0.022), m["liner"])
        for yh in (-0.64, 0.04):
            b.box((side * w, yh, 0.93), (0.020, 0.135, 0.028), m["liner"])
        b.beam((side * (w - 0.04), -1.24, z_belt + 0.06), (side * (w + 0.10), -1.22, z_belt + 0.14), 0.04, 0.04, m["liner"])
        b.box((side * (w + 0.11), -1.20, z_belt + 0.15), (0.09, 0.13, 0.15), paint)
        b.beam((side * 0.40, -half + 0.01, 0.67), (side * (w - 0.06), -half + 0.18, 0.74), 0.10, 0.155, m["headlamp"])
        b.beam((side * (w - 0.088), half - 0.028, z_belt - 0.06), (side * (w - 0.112), half - 0.068, z_belt + 0.48), 0.135, 0.072, m["taillamp"])
        b.box((side * (w - 0.096), half - 0.016, z_belt + 0.16), (0.105, 0.032, 0.11), m["headlamp"])
        b.box((side * (w - 0.096), half - 0.016, z_belt + 0.05), (0.105, 0.030, 0.075), m["amber"])
    _license_plate(b, m, -half - 0.02, 0.36, facing_front=True)
    _license_plate(b, m, half + 0.008, 0.73, facing_front=False)


def _cargo_tricycle_west(scope, m):
    """Yellow 3-wheel electric cargo tricycle facing West (-X) with spoked front wheel, red handlebar mitts & rooftop parcels (live Baidu f1!)."""
    # Spoked front motorcycle wheel at y=-1.24 + curved front mudguard
    rf = 0.265
    zf = rf + 0.036
    for i in range(22):
        a0, a1 = i * tau / 22.0, (i + 1) * tau / 22.0
        scope.cylinder((0.0, -1.24 + rf * cos(a0), zf + rf * sin(a0)), (0.0, -1.24 + rf * cos(a1), zf + rf * sin(a1)), 0.036, m["rubber"], 8)
        ri = rf - 0.032
        scope.cylinder((0.0, -1.24 + ri * cos(a0), zf + ri * sin(a0)), (0.0, -1.24 + ri * cos(a1), zf + ri * sin(a1)), 0.014, m["alloy"], 6)
    scope.cylinder((-0.045, -1.24, zf), (0.045, -1.24, zf), 0.042, m["chrome"], 12)
    for sp in range(14):
        sa = sp * tau / 14.0
        scope.cylinder((0.02 if sp % 2 == 0 else -0.02, -1.24, zf), (0.0, -1.24 + (rf - 0.034) * cos(sa), zf + (rf - 0.034) * sin(sa)), 0.004, m["chrome"], 4)
    # Curved front fender mudguard + twin telescopic chrome shock forks
    for i in range(5, 14):
        a0, a1 = i * pi / 14.0, (i + 1) * pi / 14.0
        rm = rf + 0.045
        scope.cylinder((0.0, -1.24 + rm * cos(a0), zf + rm * sin(a0)), (0.0, -1.24 + rm * cos(a1), zf + rm * sin(a1)), 0.042, m["yellow_dark"], 8)
    for sx in (-0.085, 0.085):
        scope.cylinder((sx, -1.24, zf), (sx * 0.85, -0.95, 0.96), 0.024, m["chrome"], 8)
    # Round chrome headlamp, steering head, handlebars & fuller quilted winter handlebar mitts (step_10_f1!)
    scope.cylinder((0.0, -1.06, 0.78), (0.0, -1.14, 0.78), 0.078, m["liner"], 14, r2=0.084)
    scope.cylinder((0.0, -1.13, 0.78), (0.0, -1.15, 0.78), 0.072, m["headlamp"], 14)
    scope.cylinder((-0.38, -0.92, 1.02), (0.38, -0.92, 1.02), 0.016, m["chrome"], 8)
    for sx in (-1.0, 1.0):
        scope.cylinder((sx * 0.24, -0.94, 1.03), (sx * 0.44, -0.82, 0.99), 0.086, m["mitt_red"], 12, r2=0.068)
        scope.cylinder((sx * 0.40, -0.84, 0.99), (sx * 0.46, -0.78, 0.97), 0.066, m["mitt_red"], 10, r2=0.045)
        scope.cylinder((sx * 0.24, -0.92, 1.03), (sx * 0.34, -0.94, 1.20), 0.008, m["chrome"], 6)
        scope.box((sx * 0.36, -0.95, 1.22), (0.09, 0.03, 0.065), m["liner"])

    # Rear axle & dual 28-seg pneumatic cargo wheels
    _wheels(scope, m, (0.76,), 0.62, 0.275, width=0.145)
    scope.cylinder((-0.52, 0.76, 0.27), (0.52, 0.76, 0.27), 0.038, m["liner"], 10)
    # Lower frame, driver footwell, battery box & padded saddle bench
    scope.box((0.0, -0.52, 0.32), (0.68, 0.82, 0.10), m["yellow_dark"])
    scope.box((0.0, -0.34, 0.46), (0.64, 0.44, 0.22), m["yellow"])
    scope.box((0.0, -0.34, 0.60), (0.66, 0.40, 0.09), m["seat"])
    scope.box((0.0, -0.13, 0.78), (0.64, 0.07, 0.26), m["seat"])

    # Corrugated golden-yellow steel cargo box with blue side courier decal panels (step_10_f1!)
    scope.box((0.0, 0.64, 0.38), (1.16, 1.66, 0.10), m["liner"])
    scope.box((0.0, 0.64, 0.96), (1.18, 1.68, 1.08), m["yellow"])
    scope.box((0.0, 0.64, 1.51), (1.22, 1.72, 0.045), m["yellow_dark"])
    for side in (-1.0, 1.0):
        scope.box((side * 0.595, 0.72, 1.02), (0.015, 0.48, 0.58), m["courier_blue"])
        for rib in range(6):
            ry = -0.06 + rib * 0.28
            scope.box((side * 0.592, ry, 0.96), (0.018, 0.032, 1.02), m["yellow_dark"])
        scope.box((side * 0.46, 1.49, 0.48), (0.14, 0.04, 0.08), m["taillamp"])

    # Front tubular steel headboard rack (前龙门架) + asymmetric stacked taped cardboard cartons & tied woven sack (step_10_f1!)
    for sx in (-0.56, 0.56):
        scope.cylinder((sx, -0.18, 1.52), (sx, -0.18, 1.82), 0.018, m["yellow_dark"], 8)
    for zr in (1.66, 1.81):
        scope.cylinder((-0.57, -0.18, zr), (0.57, -0.18, zr), 0.016, m["yellow_dark"], 8)
    # Street-side & rear stacked buff/white courier parcel cartons with cross packing tape
    cartons = (
        (0.20, 0.42, 1.71, 0.62, 0.66, 0.36, 0.05, "cardboard_lt"),
        (0.16, 1.06, 1.73, 0.68, 0.62, 0.40, -0.04, "cardboard"),
        (-0.26, 1.02, 1.70, 0.44, 0.58, 0.34, 0.07, "cardboard_lt"),
        (0.18, 0.54, 2.04, 0.54, 0.54, 0.30, -0.06, "cardboard"),
        (0.12, 1.08, 2.08, 0.56, 0.50, 0.30, 0.05, "cardboard_lt"),
        (-0.18, 0.96, 2.01, 0.38, 0.44, 0.26, -0.08, "cardboard"),
    )
    for cx, cy, cz, cw, cl, ch, cyaw, cmat in cartons:
        scope.box((cx, cy, cz), (cw, cl, ch), m[cmat], local_yaw=cyaw)
        scope.box((cx, cy, cz + 0.5 * ch + 0.003), (cw + 0.006, 0.055, 0.006), m["tape_tan"], local_yaw=cyaw)
        scope.box((cx, cy, cz + 0.5 * ch + 0.003), (0.055, cl + 0.006, 0.006), m["tape_tan"], local_yaw=cyaw)
    # Asymmetric knotted olive-grey woven courier sack on front-north corner (-X = North curb side at yaw=-pi/2)
    sack = scope.child((-0.22, 0.26, 0.0), 0.22)
    _shell(
        sack,
        m["tarp_green"],
        (
            (1.53, 0.31, -0.34, 0.34, 0.14),
            (1.70, 0.34, -0.36, 0.32, 0.16),
            (1.89, 0.24, -0.24, 0.24, 0.12),
            (2.02, 0.09, -0.08, 0.10, 0.05),
        ),
        corners=5,
    )
    sack.cylinder((0.0, 0.01, 2.00), (0.02, 0.02, 2.11), 0.075, m["tarp_green"], 8, r2=0.11)
    # Criss-crossing elastic bungee tie-down ropes anchored to roof rail
    for y_rope, z_peak in ((0.44, 2.21), (1.04, 2.25)):
        scope.cylinder((-0.58, y_rope, 1.52), (-0.18, y_rope, z_peak - 0.12), 0.008, m["liner"], 6)
        scope.cylinder((-0.18, y_rope, z_peak - 0.12), (0.44, y_rope, z_peak), 0.008, m["liner"], 6)
        scope.cylinder((0.44, y_rope, z_peak), (0.58, y_rope, 1.52), 0.008, m["liner"], 6)


def _smooth_saloon(b, m, paint, *, hatchback=False):
    w, half, r_w, z_sill, z_belt, z_top = 0.902, (2.10 if hatchback else 2.27), 0.323, 0.156, 0.845, (1.51 if hatchback else 1.458)
    axles = (-1.34, 1.24 if hatchback else 1.315)
    _skirt(b, m, paint, paint, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.23)
    _shell(
        b,
        paint,
        (
            (0.40, w - 0.03, -half + 0.01, half - 0.025, 0.32),
            (0.58, w - 0.018, -half + 0.06, half - 0.03, 0.30),
            (0.71, w - 0.035, -half + 0.26, half - 0.06, 0.26),
            (0.80, w - 0.055, -1.62, half - 0.10, 0.22),
            (z_belt + 0.085, w - 0.075, -1.16, (half - 0.14 if hatchback else 1.78), 0.18),
        ),
        corners=5,
    )
    for sy in (-0.08, 0.82):
        for sx in (-0.36, 0.36):
            b.box((sx, sy, z_belt + 0.12), (0.40, 0.12, 0.38), m["seat"])
            b.box((sx, sy + 0.02, z_belt + 0.34), (0.21, 0.08, 0.13), m["liner"])
    b.box((0.0, -0.88, z_belt + 0.02), (1.42, 0.36, 0.20), m["dash"])
    rear_r = (half - 0.22) if hatchback else 0.96
    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.082, w - 0.086, -1.19, (half - 0.12 if hatchback else 1.76), 0.16),
            (z_top - 0.185, w - 0.132, -0.68, (half - 0.17 if hatchback else 1.36), 0.18),
            (z_top - 0.065, w - 0.192, -0.39, rear_r, 0.18),
        ),
        corners=5,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.082, w - 0.180, -0.42, rear_r + 0.03, 0.18),
            (z_top - 0.035, w - 0.205, -0.35, rear_r - 0.03, 0.17),
            (z_top, w - 0.340, -0.22, rear_r - 0.16, 0.11),
        ),
        corners=5,
    )
    for d in (-1, 1):
        wb, wt = d * (w - 0.080), d * (w - 0.187)
        b.beam((wb, -1.15, z_belt + 0.09), (wt, -0.42, z_top - 0.058), 0.078, 0.075, paint)
        b.beam((wb, 0.33, z_belt + 0.085), (wt, 0.31, z_top - 0.060), 0.105, 0.066, m["liner"])
        b.beam((wb, (half - 0.16 if hatchback else 1.62), z_belt + 0.09), (wt, rear_r - 0.05, z_top - 0.056), 0.124, 0.115, paint)
        b.beam((wb, -1.14, z_belt + 0.086), (wb, (half - 0.18 if hatchback else 1.64), z_belt + 0.086), 0.020, 0.016, m["chrome"])
        b.beam((d * (w - 0.045), -0.97, z_belt + 0.09), (d * (w + 0.10), -0.96, z_belt + 0.17), 0.046, 0.044, m["liner"])
        b.cylinder((d * (w - 0.015), -0.97, z_belt + 0.18), (d * (w + 0.155), -0.99, z_belt + 0.186), 0.054, paint, 10, r2=0.044)
        for yh in (0.16, 1.02):
            b.box((d * w, yh, z_belt - 0.09), (0.022, 0.15, 0.026), m["chrome"])
        for end, lmat in ((-1, "headlamp"), (1, "taillamp")):
            zl = 0.61 if end < 0 else z_belt - 0.08
            yo = end * (half - 0.02) if end < 0 else end * (half + 0.01)
            b.beam((d * 0.38, yo, zl), (d * (w - 0.14), yo - end * 0.16, zl + 0.03), 0.095, 0.135, m[lmat])
            b.beam((d * (w - 0.14), yo - end * 0.16, zl + 0.03), (d * (w - 0.015), yo - end * 0.36, zl + 0.055), 0.075, 0.12, m["amber" if end < 0 else lmat])
    b.box((0.0, -half + 0.01, 0.59), (0.78, 0.055, 0.16), m["liner"])
    for k in range(4):
        b.box((0.0, -half - 0.022, 0.53 + k * 0.038), (0.74, 0.014, 0.014), m["chrome"])
    b.box((0.0, -half - 0.005, 0.31), (0.96, 0.045, 0.11), m["liner"])
    _license_plate(b, m, -half - 0.022, 0.36, facing_front=True)
    _license_plate(b, m, half + 0.012, 0.48, facing_front=False)


def _detailed_bicycle(scope, m, frame_mat):
    r = 0.315
    zc = r + 0.021
    for y_w in (-0.53, 0.53):
        for i in range(22):
            a0, a1 = i * tau / 22.0, (i + 1) * tau / 22.0
            scope.cylinder((0.0, y_w + r * cos(a0), zc + r * sin(a0)), (0.0, y_w + r * cos(a1), zc + r * sin(a1)), 0.021, m["rubber"], 6)
            ri = r - 0.022
            scope.cylinder((0.0, y_w + ri * cos(a0), zc + ri * sin(a0)), (0.0, y_w + ri * cos(a1), zc + ri * sin(a1)), 0.010, m["alloy"], 5)
        scope.cylinder((-0.028, y_w, zc), (0.028, y_w, zc), 0.025, m["chrome"], 10)
        for sp in range(14):
            sa = sp * tau / 14.0
            scope.cylinder((0.018 if sp % 2 == 0 else -0.018, y_w, zc), (0.0, y_w + (r - 0.024) * cos(sa), zc + (r - 0.024) * sin(sa)), 0.0032, m["chrome"], 4)
    scope.cylinder((0.0, -0.53, zc), (0.0, -0.35, 0.96), 0.016, m["chrome"], 8)
    scope.cylinder((-0.24, -0.34, 0.98), (0.24, -0.34, 0.98), 0.013, m["chrome"], 8)
    scope.cylinder((0.0, -0.36, 0.76), (0.0, 0.16, 0.74), 0.016, frame_mat, 8)
    scope.cylinder((0.0, -0.37, 0.72), (0.0, 0.08, 0.34), 0.018, frame_mat, 8)
    scope.cylinder((0.0, 0.08, 0.34), (0.0, 0.18, 0.86), 0.016, frame_mat, 8)
    scope.cylinder((0.0, 0.08, 0.34), (0.0, 0.53, zc), 0.014, frame_mat, 8)
    scope.box((0.0, 0.19, 0.88), (0.13, 0.24, 0.045), m["rubber"])
    scope.box((0.0, -0.46, 0.78), (0.28, 0.22, 0.18), m["liner"])


def _winter_visitor(b, m, index, scale, coat_key):
    coat = m[coat_key]
    trouser = m["denim" if index % 3 else "coat_dark"]
    lead = 1 if index % 2 else -1

    def link(a, z, r0, r1, cloth, n=8):
        b.cylinder(tuple(q * scale for q in a), tuple(q * scale for q in z), r0 * scale, cloth, n, r2=r1 * scale)

    def shell(mat, rows):
        _shell(b, mat, [tuple(scale * u for u in row) for row in rows], 4)

    for d in (-1, 1):
        y = d * lead * (0.055 + 0.022 * (index % 3))
        link((d * 0.090, 0.0, 0.87), (d * 0.092, y * 0.52 - 0.048, 0.475), 0.098, 0.074, trouser)
        link((d * 0.092, y * 0.52 - 0.048, 0.475), (d * 0.110, y, 0.090), 0.076, 0.054, trouser)
        b.box((scale * d * 0.110, scale * (y - 0.055), scale * 0.045), (scale * 0.112, scale * 0.250, scale * 0.090), m["rubber"])
        sh = (d * 0.182, -0.02, 1.355)
        el = (d * 0.232, 0.03 if d == lead else -0.07, 1.10)
        hd = (d * 0.238, -0.05 if d == lead else -0.15, 0.85 + 0.015 * (index % 4))
        link(sh, el, 0.084, 0.060, coat)
        link(el, hd, 0.058, 0.038, coat)
        link(hd, (hd[0], hd[1] - 0.02, hd[2] - 0.07), 0.036, 0.028, m["skin"])

    shell(coat, ((0.75, 0.205, -0.135, 0.135, 0.085), (0.92, 0.185, -0.138, 0.122, 0.078), (1.19, 0.195, -0.170, 0.122, 0.096), (1.35, 0.222, -0.165, 0.102, 0.094), (1.41, 0.165, -0.118, 0.078, 0.080)))
    shell(m["scarf"], ((1.37, 0.118, -0.115, 0.092, 0.062), (1.45, 0.092, -0.102, 0.072, 0.052)))
    link((0.0, -0.03, 1.42), (0.0, -0.05, 1.54), 0.056, 0.058, m["skin"])
    shell(m["skin"], ((1.48, 0.052, -0.155, -0.018, 0.042), (1.55, 0.088, -0.170, 0.038, 0.068), (1.64, 0.084, -0.160, 0.036, 0.072), (1.68, 0.056, -0.132, 0.006, 0.048)))
    shell(m["hair"], ((1.59, 0.094, -0.060, 0.054, 0.042), (1.65, 0.098, -0.174, 0.052, 0.074), (1.71, 0.082, -0.140, 0.024, 0.072)))
    if index % 2 == 0:
        b.box((0.0, 0.155 * scale, 1.13 * scale), (0.27 * scale, 0.135 * scale, 0.37 * scale), m["liner"])


def build_traffic(ir, root):
    """Place smooth lofted Wuling microvan, west-facing yellow cargo tricycle, navy saloon, bikes & visitors."""
    m = _traffic_palette(ir)

    # 1. Silver Wuling microvan parked nose-in NNE toward north factory doorway (driver flank + rear tailgate & vertical red tail-lights facing street/camera per ART_01_facade & step_6_c02_seed!)
    _wuling_microvan(root.child((19.85, 5.92, 0.14), pi - 0.34), m, m["silver"])

    # 2. Yellow 3-wheel electric cargo tricycle parked facing WEST (-X -> yaw = -pi/2) next to Trestle #2 (live Baidu f1!)
    _cargo_tricycle_west(root.child((29.8, 2.35, 0.0), -pi * 0.5), m)

    # 3. Approaching dark metallic-navy saloon (yaw = -pi/2 -> nose facing West -X toward camera!) & far white van
    _smooth_saloon(root.child((46.5, 1.72, 0.0), -pi * 0.5), m, m["navy"])
    _wuling_microvan(root.child((92.0, -1.68, 0.0), pi * 0.5), m, m["pearl_white"])

    # 4. West courtyard parked pearl-white hatchback & dark-slate saloon behind Trestle #1 (live Baidu r1!)
    _smooth_saloon(root.child((-6.5, 5.8, 0.14), 0.12), m, m["pearl_white"], hatchback=True)
    _smooth_saloon(root.child((-2.4, 6.2, 0.14), 0.12), m, m["slate"])

    # 5. Parked 16-spoke bicycles in the south tubular bike rack recess
    for bx, byaw, bcol in ((18.4, 0.08, "liner"), (20.1, -0.06, "bike_cyan"), (23.6, 0.12, "yellow")):
        _detailed_bicycle(root.child((bx, -4.45, 0.018), byaw), m, m[bcol])

    # 6. Grounded 751 D·Park winter design visitors clear of primary pipe supports
    visitors = (
        (22.5, -6.25, 0.16, 1.52, 1.00, "coat_dark"),
        (23.8, -6.55, 0.16, 1.62, 0.96, "coat_camel"),
        (36.2, -5.15, 0.16, -0.45, 0.98, "coat_crimson"),
        (54.0, -5.25, 0.16, -1.55, 1.01, "coat_grey"),
        (74.5, -5.45, 0.16, 1.58, 0.97, "coat_dark"),
        (43.2, 5.10, 0.156, 0.05, 0.99, "coat_camel"),
    )
    for idx, (vx, vy, vz, vyaw, vsc, vcoat) in enumerate(visitors):
        _winter_visitor(root.child((vx, vy, vz), vyaw), m, idx, vsc, vcoat)
