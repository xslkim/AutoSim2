"""GTA / zgc / R72 1080p64 Environment & Traffic for BJ03 C01 art798 (798 Art Zone).

Upgrades Wave-1 to true smooth lofted vehicles with 24-seg circular open wheel wells,
28-seg tyres, 5-twin-spoke rims, and occupied 3D cabins; 5-order whitewashed-trunk
Beijing winter Sophora trees casting real twig shadows; and 2,600+ folded-blade
organic winter boxwood hedges (zero box cars, zero cube hedges, zero bare sticks).

All coordinates in art798 local ENU frame:
  origin = (2894.0, 8257.0, 0.0), rotation_deg = 0.0
  Safe local bounds: lx in [-168.0, +92.0], ly in [-70.0, +226.0].
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


# ==============================================================================
# 1. BOTANICAL WINTER TREES, ORGANIC LEAF-SPRAY HEDGES & 798 STREET FURNITURE
# ==============================================================================

def _append_tube(verts, faces, mats, p0, p1, r0, r1, sides, mat):
    """Fast batched n-sided tapered woody branch segment into shared mesh buffers."""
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
    bx = uy * az - uz * ay
    by = uz * ax - ux * az
    bz = ux * ay - uy * ax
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
    """Recursive multi-joint crooked 3D woody Beijing winter Sophora branch (zero straight poles or starbursts)."""
    n_segs = 3 if depth >= 2 else 2
    cur = p0
    cur_az = az
    cur_p = pitch
    cur_r = r0
    seg_l = length / n_segs
    for s in range(n_segs):
        cur_az += rng.uniform(-0.34, 0.34)
        cur_p = max(-0.55, min(1.22, cur_p + rng.uniform(-0.26, 0.28)))
        dl = seg_l * rng.uniform(0.84, 1.16)
        nxt = (
            cur[0] + dl * cos(cur_az) * cos(cur_p),
            cur[1] + dl * sin(cur_az) * cos(cur_p),
            cur[2] + dl * sin(cur_p),
        )
        nxt_r = cur_r * (0.72 if depth > 0 else 0.48)
        sides = 6 if cur_r > 0.028 else (5 if cur_r > 0.012 else 4)
        mat = wood_mat if cur_r > 0.015 else twig_mat
        _append_tube(verts, faces, mats, cur, nxt, cur_r, max(0.0024, nxt_r), sides, mat)
        # Alternating crooked lateral fork at internode
        if depth > 0 and (s > 0 or rng.random() < 0.78):
            side = 1.0 if ((s + depth) % 2 == 0) else -1.0
            f_az = cur_az + side * rng.uniform(0.44, 0.96)
            f_p = cur_p + rng.uniform(-0.32, 0.38)
            f_len = length * rng.uniform(0.54, 0.76)
            _grow_crooked_limb(verts, faces, mats, nxt, f_az, f_p, f_len, nxt_r * 0.78, depth - 1, rng, wood_mat, twig_mat)
        cur = nxt
        cur_r = nxt_r
    # Terminal crooked twin fork
    if depth > 0:
        for side in (-1.0, 1.0):
            t_az = cur_az + side * rng.uniform(0.32, 0.74)
            t_p = cur_p + rng.uniform(-0.28, 0.34)
            t_len = length * rng.uniform(0.48, 0.68)
            _grow_crooked_limb(verts, faces, mats, cur, t_az, t_p, t_len, cur_r * 0.82, depth - 1, rng, wood_mat, twig_mat)


def _botanical_winter_tree(
    scope,
    rng,
    bark_dark,
    bark_wash,
    red_band,
    wood_mat,
    twig_mat,
    soil_mat,
    kerb_mat,
    grate_mat,
    pod_mats,
    *,
    scale=1.0,
    lean_x=0.0,
    lean_y=0.0,
    with_pit=True,
    whitewash=True,
    hero_detail=False,
):
    """5-order Beijing winter Sophora (国槐) with whitewashed trunk, tree grate, litter & crooked twig canopy."""
    if with_pit:
        # Recessed dark soil + 4 chamfered granite tree-pit kerbs with mortar gaps
        scope.box((0.0, 0.0, 0.154), (1.30, 1.30, 0.014), soil_mat)
        for s in (-1.0, 1.0):
            scope.box((s * 0.69, 0.0, 0.176), (0.10, 1.46, 0.056), kerb_mat)
            scope.box((0.0, s * 0.69, 0.176), (1.26, 0.10, 0.056), kerb_mat)
        # Cast-iron 2-half slotted tree grate with circular trunk collar
        for sx in (-0.33, 0.33):
            scope.box((sx, 0.0, 0.163), (0.56, 1.22, 0.010), grate_mat)
        for k in range(-4, 5):
            if abs(k) >= 2:
                scope.box((0.0, k * 0.125, 0.169), (1.16, 0.028, 0.008), soil_mat)
        # Fallen winter leaves & dormant grass tufts in pit corners (R73 detail)
        lv, lf, lm = [], [], []
        for _ in range(18):
            ang = rng.random() * tau
            rad = rng.uniform(0.24, 0.56)
            lx, ly = rad * cos(ang), rad * sin(ang)
            la = rng.random() * tau
            ls = rng.uniform(0.045, 0.085)
            idx = len(lv)
            lv.extend((
                (lx, ly, 0.168),
                (lx + ls * cos(la), ly + ls * sin(la), 0.176),
                (lx + 0.7 * ls * cos(la + 1.1), ly + 0.7 * ls * sin(la + 1.1), 0.172),
            ))
            lf.append((idx, idx + 1, idx + 2))
            lm.append(pod_mats[rng.randrange(len(pod_mats))])
        scope.mesh(lv, lf, lm)

    sc = scale * rng.uniform(0.92, 1.10)
    az = rng.random() * tau
    lower_mat = bark_wash if whitewash else bark_dark

    # Sinuous 10-sided trunk with root flares + Beijing winter whitewash up to Z=1.22 m
    p0 = (0.0, 0.0, 0.155)
    p_wash_mid = (0.04 * cos(az) + 0.08 * lean_x, 0.04 * sin(az) + 0.08 * lean_y, 0.68 * min(1.05, sc))
    p_wash_top = (0.08 * cos(az) + 0.18 * lean_x, 0.08 * sin(az) + 0.18 * lean_y, 1.22 * min(1.06, sc))
    p_crotch = (
        0.15 * cos(az + 0.4) + 0.38 * lean_x,
        0.15 * sin(az + 0.4) + 0.38 * lean_y,
        rng.uniform(2.55, 3.05) * sc,
    )
    scope.cylinder(p0, p_wash_mid, 0.225 * sc, lower_mat, 10, r2=0.182 * sc)
    scope.cylinder(p_wash_mid, p_wash_top, 0.182 * sc, lower_mat, 10, r2=0.158 * sc)
    if whitewash:
        p_band = (
            p_wash_top[0] + 0.01 * lean_x,
            p_wash_top[1] + 0.01 * lean_y,
            p_wash_top[2] + 0.045,
        )
        scope.cylinder(p_wash_top, p_band, 0.160 * sc, red_band, 10, r2=0.157 * sc)
        scope.cylinder(p_band, p_crotch, 0.156 * sc, bark_dark, 10, r2=0.122 * sc)
    else:
        scope.cylinder(p_wash_top, p_crotch, 0.158 * sc, bark_dark, 10, r2=0.122 * sc)

    # 5 root flares gripping the soil collar
    for k in range(5):
        ra = az + k * tau / 5.0 + rng.uniform(-0.22, 0.22)
        scope.cylinder(
            (0.42 * sc * cos(ra), 0.42 * sc * sin(ra), 0.162),
            (0.06 * sc * cos(ra), 0.06 * sc * sin(ra), 0.38 * sc),
            0.024 * sc,
            lower_mat,
            6,
            r2=0.082 * sc,
        )

    # Batched crooked recursive winter branches for the entire crown
    t_verts, t_faces, t_mats = [], [], []
    n_boughs = 7 if hero_detail else 5
    last = p_crotch
    for i in range(n_boughs):
        h_frac = (i + 0.5) / n_boughs
        a = az + 2.39996 * i + rng.uniform(-0.24, 0.24)
        joint = (
            last[0] + 0.12 * cos(a * 0.5) + 0.08 * lean_x,
            last[1] + 0.12 * sin(a * 0.5) + 0.08 * lean_y,
            p_crotch[2] + sc * (0.16 + 2.55 * h_frac),
        )
        r_l0 = max(0.038, (0.116 - 0.072 * h_frac) * sc)
        r_l1 = max(0.030, (0.104 - 0.070 * h_frac) * sc)
        scope.cylinder(last, joint, r_l0, bark_dark, 8, r2=r_l1)
        last = joint

        b_len = sc * (2.35 - 0.78 * h_frac) * rng.uniform(0.88, 1.12)
        b_pitch = rng.uniform(0.28, 0.76)
        r_b0 = max(0.030, (0.080 - 0.034 * h_frac) * sc)
        _grow_crooked_limb(
            t_verts, t_faces, t_mats, joint, a, b_pitch, b_len, r_b0,
            depth=(2 if hero_detail else 1), rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
        )

    if t_faces:
        scope.mesh(t_verts, t_faces, t_mats)


def _overhanging_hero_sophora(root, bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil_mat, kerb_mat, grate_mat, pod_mats):
    """Hero foreground SW winter Sophora with gnarled crooked 3D woody boughs framing sky & casting shadows (ART_03!)."""
    rng = Random(79899)
    s = root.child((-6.65, -1.65, 0.0))
    _botanical_winter_tree(
        s, rng, bark_dark, bark_wash, red_band, wood_mat, twig_mat,
        soil_mat, kerb_mat, grate_mat, pod_mats,
        scale=1.20, lean_x=0.32, lean_y=0.52, with_pit=True, whitewash=True, hero_detail=True,
    )
    # Gnarled multi-joint crooked overarching limbs reaching NE into upper-left frame & casting dappled forecourt shadows
    tv, tf, tm = [], [], []
    base = (0.32, 0.74, 3.45)
    for az_init, p_init, ln_init, r_init in (
        (1.26, 0.44, 4.85, 0.074),   # overarching upper-left sky bough
        (0.98, 0.36, 5.35, 0.070),   # eastward forecourt shadow-casting bough
        (1.52, 0.50, 4.25, 0.064),   # west-north-east upper frame bough
        (0.72, 0.30, 4.60, 0.058),   # lower-east dappled plaza shadow bough
    ):
        _grow_crooked_limb(tv, tf, tm, base, az_init, p_init, ln_init, r_init, depth=3, rng=rng, wood_mat=wood_mat, twig_mat=twig_mat)
    if tf:
        s.mesh(tv, tf, tm)


def _organic_boxwood_hedge(root, rng, leaf_mats, stem_mat, x_center, y0, y1, z_base=0.17, width=0.68, height=0.72):
    """Organic winter boxwood hedge clothed in hundreds of 3D folded pentagon leaf sprigs (zero green boxes!)."""
    length = y1 - y0
    ym = 0.5 * (y0 + y1)
    # Deeply recessed dark forest-shadow foliage core so zero pale core box ever peeks out of end-caps!
    root.box((x_center, ym, z_base + 0.44 * height), (max(0.18, width - 0.30), max(0.24, length - 0.34), height * 0.72), leaf_mats[0])
    n_stems = max(3, int(length / 0.65))
    for k in range(n_stems):
        sy = y0 + 0.18 + (k + 0.5) * max(0.2, length - 0.36) / n_stems
        sx = x_center + rng.uniform(-0.07, 0.07)
        root.cylinder((sx, sy, z_base), (sx + rng.uniform(-0.05, 0.05), sy, z_base + 0.68 * height), 0.020, stem_mat, 5, r2=0.008)

    verts, faces, tones = [], [], []

    def add_sprig(px, py, pz, az, tilt, span, tone_bias=0):
        ca, sa = cos(az), sin(az)
        wx, wy = -0.38 * span * sa, 0.38 * span * ca
        k = len(verts)
        # Folded 5-vertex 3D botanical leaf cluster (zgc/trees.py _spray geometry)
        for f, w, sag in ((0.0, 0.0, 0.0), (0.35, -0.92, 0.07), (0.54, 0.94, 0.09), (0.78, -0.58, 0.10), (1.0, 0.08, -0.14)):
            verts.append((
                px + span * ca * f + wx * w,
                py + span * sa * f + wy * w,
                pz + span * (tilt * f + 0.22 * w + sag),
            ))
        faces.extend(((k, k + 1, k + 2), (k + 1, k + 3, k + 2), (k + 2, k + 3, k + 4)))
        m0 = leaf_mats[(tone_bias + rng.randrange(3)) % len(leaf_mats)]
        m1 = leaf_mats[min(len(leaf_mats) - 1, (tone_bias + 1 + rng.randrange(3)) % len(leaf_mats))]
        tones.extend((m0, m0, m1))

    hw = 0.5 * width
    # Dense stratified leaf sprigs across West face (-X), East face (+X), Top crown (+Z), and double-layered End Caps
    ny_steps = max(9, int(length / 0.095))
    nz_steps = max(5, int(height / 0.095))
    nx_steps = max(5, int(width / 0.095))

    for iy in range(ny_steps):
        yy = y0 + (iy + 0.5) * (length / ny_steps) + rng.uniform(-0.03, 0.03)
        crown_wave = 0.035 * sin(yy * 1.9) + rng.uniform(-0.025, 0.025)
        # Side faces
        for side, base_az, t_bias in ((-1.0, pi, 0), (1.0, 0.0, 1)):
            for iz in range(nz_steps):
                zz = z_base + 0.06 + (iz + 0.5) * ((height - 0.06) / nz_steps) + rng.uniform(-0.025, 0.025)
                bulge = 0.03 * sin(pi * (iz + 0.5) / nz_steps)
                px = x_center + side * (hw - 0.06 + bulge) + rng.uniform(-0.02, 0.02)
                add_sprig(
                    px, yy, zz,
                    base_az + rng.uniform(-0.65, 0.65),
                    rng.uniform(-0.25, 0.48),
                    rng.uniform(0.105, 0.165),
                    tone_bias=t_bias + (1 if iz >= nz_steps - 2 else 0),
                )
        # Top crown tufts (sunlit upper winter boxwood tones)
        for ix in range(nx_steps):
            xx = x_center - hw + 0.06 + (ix + 0.5) * ((width - 0.12) / nx_steps) + rng.uniform(-0.025, 0.025)
            zz = z_base + height - 0.04 + crown_wave
            add_sprig(
                xx, yy, zz,
                rng.random() * tau,
                rng.uniform(0.18, 0.72),
                rng.uniform(0.11, 0.17),
                tone_bias=2,
            )

    # Double-dense layered end caps at y0 (facing Offset camera!) and y1 so zero core ever shows
    for end_y, sgn, base_az in ((y0 + 0.02, -1.0, -0.5 * pi), (y1 - 0.02, 1.0, 0.5 * pi)):
        for layer_off in (0.0, 0.055):
            for ix in range(nx_steps + 2):
                xx = x_center - hw + 0.03 + (ix + 0.5) * ((width - 0.06) / (nx_steps + 2)) + rng.uniform(-0.02, 0.02)
                for iz in range(nz_steps + 1):
                    zz = z_base + 0.04 + (iz + 0.5) * ((height - 0.04) / (nz_steps + 1)) + rng.uniform(-0.02, 0.02)
                    add_sprig(
                        xx, end_y - sgn * layer_off, zz,
                        base_az + rng.uniform(-0.65, 0.65),
                        rng.uniform(-0.20, 0.52),
                        rng.uniform(0.115, 0.170),
                        tone_bias=1 + (1 if iz >= nz_steps - 1 else 0),
                    )

    root.mesh(verts, faces, tones)


def _winter_bamboo_grove(root, rng, culm_mat, node_mat, leaf_mats, x0, x1, y_mid, z_base=0.46):
    """Authentic Beijing winter bamboo grove (翠竹丛) inside the west annex grey-brick planter (ART_03 far-left!)."""
    verts, faces, tones = [], [], []
    n_culms = max(14, int((x1 - x0) * 3.4))
    for i in range(n_culms):
        cx = x0 + (i + 0.5) * (x1 - x0) / n_culms + rng.uniform(-0.12, 0.12)
        cy = y_mid + rng.uniform(-0.34, 0.34)
        h_tot = rng.uniform(2.65, 3.85)
        lean_x = rng.uniform(-0.18, 0.18)
        lean_y = rng.uniform(-0.22, 0.14)
        # Segmented green bamboo culm with pale nodal rings
        n_seg = 6
        prev = (cx, cy, z_base)
        for s in range(1, n_seg + 1):
            t = s / n_seg
            cur = (cx + lean_x * (t ** 1.6), cy + lean_y * (t ** 1.6), z_base + h_tot * t)
            r0 = 0.022 * (1.0 - 0.45 * ((s - 1) / n_seg))
            r1 = 0.022 * (1.0 - 0.45 * t)
            root.cylinder(prev, cur, r0, culm_mat, 6, r2=r1)
            if s < n_seg:
                ring_top = (cur[0], cur[1], cur[2] + 0.014)
                root.cylinder(cur, ring_top, r1 * 1.18, node_mat, 6)
            # Lanceolate 3D bamboo leaf clusters at upper nodes
            if s >= 2:
                for b in range(5):
                    az = rng.random() * tau
                    ca, sa = cos(az), sin(az)
                    wx, wy = -sa, ca
                    for lf in range(3):
                        la = az + (lf - 1) * 0.42
                        lca, lsa = cos(la), sin(la)
                        span = rng.uniform(0.18, 0.29)
                        droop = rng.uniform(-0.14, 0.08)
                        k = len(verts)
                        verts.extend((
                            cur,
                            (cur[0] + 0.42 * span * lca - 0.026 * wx, cur[1] + 0.42 * span * lsa - 0.026 * wy, cur[2] + 0.04),
                            (cur[0] + 0.42 * span * lca + 0.026 * wx, cur[1] + 0.42 * span * lsa + 0.026 * wy, cur[2] + 0.03),
                            (cur[0] + span * lca, cur[1] + span * lsa, cur[2] + droop),
                        ))
                        faces.extend(((k, k + 1, k + 3), (k, k + 3, k + 2)))
                        lm = leaf_mats[(i + s + lf) % len(leaf_mats)]
                        tones.extend((lm, lm))
            prev = cur
    if faces:
        root.mesh(verts, faces, tones)


def _no_parking_sign(root, pole_mat, dark_steel, blue_mat, red_mat, white_mat, x, y, z0=0.16):
    """High-detail corner traffic regulatory sign with base flange, rear channels & U-bolt clamps (ART_03)."""
    s = root.child((x, y, z0))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.018), 0.095, dark_steel, 14)
    s.cylinder((0.0, 0.0, 0.018), (0.0, 0.0, 2.34), 0.030, pole_mat, 14)
    s.cylinder((0.0, 0.0, 2.34), (0.0, 0.0, 2.365), 0.035, dark_steel, 14)
    plate = s.child((0.0, -0.038, 2.02), -0.22)
    # Rear stiffening ribs & U-bolt clamps
    for cz in (-0.18, 0.18):
        plate.box((0.0, 0.024, cz), (0.46, 0.018, 0.032), pole_mat)
        plate.cylinder((0.0, 0.020, cz), (0.0, 0.048, cz), 0.042, dark_steel, 12)
    plate.box((0.0, 0.010, 0.0), (0.52, 0.010, 0.64), white_mat)
    plate.box((0.0, 0.002, 0.085), (0.48, 0.008, 0.43), blue_mat)
    plate.box((0.0, 0.002, -0.195), (0.48, 0.008, 0.125), blue_mat)
    plate.cylinder((0.0, -0.002, 0.095), (0.0, -0.008, 0.095), 0.155, red_mat, 28)
    plate.cylinder((0.0, -0.009, 0.095), (0.0, -0.013, 0.095), 0.114, blue_mat, 28)
    plate.beam((-0.096, -0.015, 0.191), (0.096, -0.015, -0.001), 0.034, 0.010, red_mat)


def _street_name_tsign(root, pole_mat, blue_mat, green_mat, white_mat, x, y, z0=0.16):
    """Authentic Beijing municipal bilingual street-name T-sign (706北一街 东/西)."""
    s = root.child((x, y, z0))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.02), 0.09, pole_mat, 12)
    s.cylinder((0.0, 0.0, 0.02), (0.0, 0.0, 2.58), 0.034, pole_mat, 12)
    s.box((0.0, 0.0, 2.42), (1.12, 0.045, 0.30), pole_mat)
    s.box((0.0, -0.024, 2.47), (1.08, 0.012, 0.19), blue_mat)
    s.box((0.0, -0.024, 2.32), (1.08, 0.012, 0.10), white_mat)
    s.box((0.0, 0.024, 2.47), (1.08, 0.012, 0.19), blue_mat)
    s.box((0.0, 0.024, 2.32), (1.08, 0.012, 0.10), white_mat)
    s.text_3d("706北一街", (0.0, -0.033, 2.47), 0.115, white_mat, local_yaw=0.0, max_width=0.78, depth=0.010)
    s.text_3d("西 W       E 东", (0.0, -0.033, 2.32), 0.068, green_mat, local_yaw=0.0, max_width=0.92, depth=0.008)


def _aframe_chalkboard(root, wood_mat, brass_mat, dark_mat, chalk_mat, accent_mat, x, y, z0=0.15, yaw=0.0):
    """Detailed gallery wooden A-frame exhibition/cafe board with brass spreader chain (ART_03 right sidewalk)."""
    b = root.child((x, y, z0), yaw)
    for side in (-1.0, 1.0):
        yb = side * 0.23
        for sx in (-0.26, 0.26):
            b.beam((sx, yb, 0.0), (sx, 0.0, 1.02), 0.040, 0.034, wood_mat)
        b.box((0.0, 0.5 * yb, 0.56), (0.48, 0.024, 0.72), wood_mat)
        b.box((0.0, 0.5 * yb + side * 0.014, 0.56), (0.42, 0.012, 0.62), dark_mat)
        b.box((0.0, 0.5 * yb + side * 0.021, 0.77), (0.32, 0.008, 0.055), accent_mat)
        for row in range(4):
            b.box((0.0, 0.5 * yb + side * 0.021, 0.65 - row * 0.11), (0.33 - 0.03 * (row % 2), 0.008, 0.026), chalk_mat)
    for sx in (-0.24, 0.24):
        b.cylinder((sx, -0.14, 0.34), (sx, 0.14, 0.34), 0.006, brass_mat, 6)
        b.cylinder((sx - 0.02, 0.0, 1.01), (sx + 0.02, 0.0, 1.01), 0.014, brass_mat, 8)


def _industrial_alley_lamp(root, cast_iron, galv, lamp_emit, glass_mat, x, y, side=-1.0, z0=0.15):
    """798 industrial cast-iron streetlamp with fluted plinth, curved gooseneck & ribbed bell luminaire."""
    p = root.child((x, y, z0))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.16), 0.145, cast_iron, 14, r2=0.125)
    p.cylinder((0.0, 0.0, 0.16), (0.0, 0.0, 1.05), 0.112, cast_iron, 12, r2=0.086)
    p.cylinder((0.0, 0.0, 1.05), (0.0, 0.0, 1.12), 0.098, cast_iron, 12)
    p.cylinder((0.0, 0.0, 1.12), (0.0, 0.0, 6.15), 0.072, cast_iron, 12, r2=0.048)
    # Smooth 4-chord gooseneck bracket + diagonal scroll brace
    pts = [
        (0.0, 0.0, 5.95),
        (side * 0.34, 0.0, 6.26),
        (side * 0.76, 0.0, 6.42),
        (side * 1.12, 0.0, 6.38),
        (side * 1.30, 0.0, 6.26),
    ]
    for a, c in zip(pts, pts[1:]):
        p.cylinder(a, c, 0.024, cast_iron, 8)
    p.cylinder((0.0, 0.0, 5.48), (side * 0.62, 0.0, 6.36), 0.016, cast_iron, 8)
    # Industrial bell reflector hood + warm glowing lens
    hx = side * 1.30
    p.cylinder((hx, 0.0, 6.30), (hx, 0.0, 6.18), 0.08, galv, 14, r2=0.22)
    p.cylinder((hx, 0.0, 6.18), (hx, 0.0, 6.13), 0.22, cast_iron, 16, r2=0.25)
    p.cylinder((hx, 0.0, 6.14), (hx, 0.0, 6.08), 0.14, lamp_emit, 14, r2=0.11)
    p.cylinder((hx, 0.0, 6.12), (hx, 0.0, 6.06), 0.18, glass_mat, 14, r2=0.16)


def _dual_recycling_bin(root, stainless, dark_metal, blue_tag, green_tag, x, y, z0=0.15, yaw=0.0):
    """Beijing/798 brushed-stainless dual recycling receptacle."""
    b = root.child((x, y, z0), yaw)
    b.box((0.0, 0.0, 0.03), (0.86, 0.36, 0.06), dark_metal)
    for sx, tag in ((-0.22, blue_tag), (0.22, green_tag)):
        b.cylinder((sx, 0.0, 0.06), (sx, 0.0, 0.78), 0.165, stainless, 16)
        b.cylinder((sx, 0.0, 0.78), (sx, 0.0, 0.82), 0.172, dark_metal, 16)
        b.box((sx, -0.166, 0.48), (0.16, 0.012, 0.22), tag)
    b.box((0.0, 0.0, 0.94), (0.92, 0.40, 0.035), dark_metal)
    for sx in (-0.42, 0.42):
        b.cylinder((sx, 0.0, 0.06), (sx, 0.0, 0.93), 0.022, dark_metal, 8)


def _gallery_cafe_terrace(root, dark_steel, wood_mat, canvas_red, stone_base, x0, y0, z0=0.16):
    """798 gallery outdoor bistro tables, chairs & folded winter canvas market umbrellas (ART_04 motif)."""
    for idx, dx in enumerate((0.0, 3.1, 6.2)):
        t = root.child((x0 + dx, y0, z0))
        t.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.035), 0.26, dark_steel, 14)
        t.cylinder((0.0, 0.0, 0.035), (0.0, 0.0, 0.72), 0.032, dark_steel, 10)
        t.cylinder((0.0, 0.0, 0.72), (0.0, 0.0, 0.755), 0.44, wood_mat, 18)
        for side in (-1.0, 1.0):
            ch = t.child((side * 0.66, 0.08 * side, 0.0), -side * pi * 0.5)
            ch.box((0.0, 0.0, 0.43), (0.42, 0.42, 0.035), wood_mat)
            ch.box((0.0, 0.19, 0.66), (0.42, 0.035, 0.42), wood_mat)
            for lx in (-0.18, 0.18):
                for ly in (-0.18, 0.18):
                    ch.cylinder((lx, ly, 0.0), (lx, ly, 0.42), 0.016, dark_steel, 6)
        if idx in (0, 2):
            u = root.child((x0 + dx + 1.45, y0 + 0.35, z0))
            u.box((0.0, 0.0, 0.05), (0.48, 0.48, 0.10), stone_base)
            u.cylinder((0.0, 0.0, 0.10), (0.0, 0.0, 2.38), 0.024, dark_steel, 10)
            u.cylinder((0.0, 0.0, 0.92), (0.0, 0.0, 2.32), 0.19, canvas_red, 12, r2=0.045)


def _art_sculpture(root, red_steel, brushed_steel, dark_base, x, y, z0=0.16):
    """Contemporary folded geometric steel sculpture on dark granite plinth (798 signature street art)."""
    s = root.child((x, y, z0), 0.35)
    s.box((0.0, 0.0, 0.16), (1.42, 1.22, 0.32), dark_base)
    s.box((0.0, 0.0, 0.33), (1.28, 1.08, 0.03), brushed_steel)
    s.beam((-0.34, -0.18, 0.34), (0.16, 0.14, 1.72), 0.25, 0.18, red_steel)
    s.beam((0.16, 0.14, 1.62), (-0.30, 0.28, 2.68), 0.22, 0.16, red_steel)
    s.beam((-0.26, 0.24, 2.58), (0.38, -0.16, 3.18), 0.18, 0.14, red_steel)
    s.cylinder((0.05, 0.02, 1.76), (0.05, 0.02, 1.98), 0.38, red_steel, 24)
    s.cylinder((0.05, 0.02, 1.74), (0.05, 0.02, 2.00), 0.18, brushed_steel, 20)


def build_env(ir, root):
    """Build botanical winter Sophora trees, 2,600-blade boxwood hedges, signage, lamps & 798 gallery props."""
    rng = Random(79801)
    bark_dark = ir.mat("A798_E_BarkDark", "#52483e", rough=0.91)
    bark_wash = ir.mat("A798_E_BarkWash", "#dfdCD2", rough=0.87)  # Beijing winter lime-whitewashed trunk!
    red_band = ir.mat("A798_E_WashBand", "#9c382f", rough=0.78)
    wood_mat = ir.mat("A798_E_LimbWood", "#62574a", rough=0.86)
    twig_mat = ir.mat("A798_E_FineTwig", "#463e35", rough=0.84)
    soil = ir.mat("A798_E_Soil", "#3f362c", rough=0.95)
    kerb = ir.mat("A798_E_PitKerb", "#8d8a83", rough=0.77)
    grate = ir.mat("A798_E_TreeGrate", "#3a3836", kind="metal", rough=0.56, metal=0.54)

    # 6 stratified winter boxwood leaf tones + 3 dry seed-pod / winter leaf litter tones
    hedge_leaves = [
        ir.mat(f"A798_E_BoxLeaf{i}", col, kind="leaf", rough=0.68 + 0.02 * (i % 3))
        for i, col in enumerate(("#1d3018", "#273e1f", "#324c26", "#3e5b2e", "#4b6835", "#586a38"))
    ]
    pod_mats = [
        ir.mat("A798_E_Pod0", "#6e5c3d", kind="leaf", rough=0.80),
        ir.mat("A798_E_Pod1", "#856e47", kind="leaf", rough=0.78),
        ir.mat("A798_E_Pod2", "#594a32", kind="leaf", rough=0.83),
    ]

    pole_galv = ir.mat("A798_E_SignPole", "#cfd4d8", kind="metal", rough=0.33, metal=0.62)
    sign_blue = ir.mat("A798_E_SignBlue", "#1c54a3", kind="paint", rough=0.32)
    sign_green = ir.mat("A798_E_SignGreen", "#216b43", kind="paint", rough=0.34)
    sign_red = ir.mat("A798_E_SignRed", "#c72a26", kind="paint", rough=0.32)
    sign_white = ir.mat("A798_E_SignWhite", "#f2f1eb", kind="paint", rough=0.35)
    wood = ir.mat("A798_E_Wood", "#734e33", rough=0.68)
    brass = ir.mat("A798_E_Brass", "#b99649", kind="metal", rough=0.28, metal=0.78)
    slate = ir.mat("A798_E_ChalkBg", "#202326", rough=0.82)
    chalk = ir.mat("A798_E_Chalk", "#e6e2d7", rough=0.75)
    cast_iron = ir.mat("A798_E_CastIron", "#292d31", kind="metal", rough=0.42, metal=0.58)
    stainless = ir.mat("A798_E_Stainless", "#b8bec3", kind="metal", rough=0.28, metal=0.76)
    lamp_emit = ir.mat("A798_E_Lamp", "#f7ecd2", rough=0.24, emit=1.15)
    lamp_glass = ir.mat("A798_E_LampGlass", "#9db1b8", kind="glass", rough=0.10, metal=0.05)
    sculp_orange = ir.mat("A798_E_Sculpt", "#c64628", kind="paint", rough=0.30, metal=0.22)
    plinth_dark = ir.mat("A798_E_Plinth", "#383735", rough=0.74)

    # 1. Organic folded-blade winter boxwood hedges along East alley planter beds + mid-alley planter
    _organic_boxwood_hedge(root, Random(79805), hedge_leaves, wood_mat, 4.95, 6.48, 14.22, z_base=0.17, width=0.68, height=0.70)
    _organic_boxwood_hedge(root, Random(79806), hedge_leaves, wood_mat, 4.95, 16.18, 34.00, z_base=0.17, width=0.68, height=0.72)
    _organic_boxwood_hedge(root, Random(79807), hedge_leaves, wood_mat, 4.95, 39.80, 49.40, z_base=0.15, width=0.64, height=0.68)
    _aframe_chalkboard(root, wood, brass, slate, chalk, sculp_orange, 5.02, 15.22, z0=0.158, yaw=-0.36)

    # Winter bamboo grove inside west annex grey-brick planter wall (exact ART_03 far-left green bamboo!)
    _winter_bamboo_grove(root, Random(79808), hedge_leaves[3], bark_wash, hedge_leaves[2:], -46.8, -34.4, 16.3, z_base=0.46)
    _winter_bamboo_grove(root, Random(79809), hedge_leaves[2], bark_wash, hedge_leaves[1:5], -33.4, -28.8, 16.55, z_base=0.46)

    # 2. Corner regulatory No-Parking sign + 706 North 1st St bilingual street-name T-sign + recycling bins
    _no_parking_sign(root, pole_galv, cast_iron, sign_blue, sign_red, sign_white, -3.32, 18.05, z0=0.16)
    _street_name_tsign(root, pole_galv, sign_blue, sign_green, sign_white, -12.4, 2.22, z0=0.16)
    _dual_recycling_bin(root, stainless, cast_iron, sign_blue, sign_green, 5.25, 35.2, z0=0.15, yaw=pi * 0.5)
    _dual_recycling_bin(root, stainless, cast_iron, sign_blue, sign_green, -27.4, 2.45, z0=0.16, yaw=0.0)

    # 3. Hero overhanging SW winter Sophora (casting dappled twig shadows on plaza & gable!) + alley/street trees
    _overhanging_hero_sophora(root, bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, grate, pod_mats)
    _botanical_winter_tree(
        root.child((-30.8, 8.6, 0.01)), Random(79812),
        bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, grate, pod_mats,
        scale=1.14, lean_x=0.16, whitewash=True, hero_detail=True,
    )

    alley_trees = (
        (5.02, 37.2, 1.15, -0.24, True),
        (5.02, 51.8, 1.22, -0.28, True),
        (-3.55, 63.5, 1.08, 0.22, False),
        (5.02, 74.2, 1.18, -0.22, False),
        (-3.55, 92.0, 1.12, 0.18, False),
        (5.02, 106.0, 1.16, -0.20, False),
        (5.02, 134.0, 1.14, -0.16, False),
        (-3.55, 152.0, 1.10, 0.15, False),
    )
    for idx, (tx, ty, sc, lx_bias, hi) in enumerate(alley_trees):
        _botanical_winter_tree(
            root.child((tx, ty, 0.0)), Random(79820 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, grate, pod_mats,
            scale=sc, lean_x=lx_bias, whitewash=True, hero_detail=hi,
        )

    for idx, (tx, ty) in enumerate(((-86.0, -13.4), (-64.0, -13.4), (-44.0, -13.4), (-23.5, -13.4), (16.5, -13.4), (38.0, -13.4), (62.0, -13.4), (21.5, 2.85), (46.0, 2.85))):
        _botanical_winter_tree(
            root.child((tx, ty, 0.0)), Random(79850 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, grate, pod_mats,
            scale=1.08, whitewash=True, hero_detail=(idx in (3, 4, 7)),
        )

    # 4. Industrial cast-iron streetlamps, gallery cafe terrace (ART_04) & folded steel sculpture
    for ly_lamp in (31.2, 60.5, 95.5, 136.0):
        _industrial_alley_lamp(root, cast_iron, stainless, lamp_emit, lamp_glass, 4.78, ly_lamp, side=-1.0, z0=0.15)
    for lx_lamp in (-38.0, -14.5, 24.0, 52.0):
        _industrial_alley_lamp(root.child((lx_lamp, -12.65, 0.0), pi * 0.5), cast_iron, stainless, lamp_emit, lamp_glass, 0.0, 0.0, side=-1.0, z0=0.15)

    _gallery_cafe_terrace(root, cast_iron, wood, sign_red, kerb, -42.5, 13.8, z0=0.16)
    _art_sculpture(root, sculp_orange, stainless, plinth_dark, -29.8, 11.8, z0=0.16)


# ==============================================================================
# 2. GTA / zgc-GRADE SMOOTH LOFTED VEHICLES, 20-SPOKE BIKES & WINTER VISITORS
# ==============================================================================

def _car_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("pearl_white", "#f0efe9", 0.19, 0.18, "paint"),
        ("pure_white", "#eae9e2", 0.22, 0.14, "paint"),
        ("silver", "#c2c7cc", 0.22, 0.56, "paint"),
        ("slate", "#3a4652", 0.21, 0.48, "paint"),
        ("taxi_yellow", "#e8ad21", 0.22, 0.18, "paint"),
        ("taxi_navy", "#1c3352", 0.22, 0.36, "paint"),
        ("bike_cyan", "#1f9bb6", 0.26, 0.22, "paint"),
        ("bike_red", "#b3302a", 0.26, 0.24, "paint"),
        ("rubber", "#1d1f21", 0.78, 0.015, "plain"),
        ("liner", "#14181d", 0.46, 0.06, "plain"),
        ("plastic_trim", "#23262a", 0.54, 0.08, "plain"),
        ("alloy", "#8c9398", 0.26, 0.72, "metal"),
        ("chrome", "#d4dce0", 0.15, 0.85, "metal"),
        ("disc", "#686d72", 0.38, 0.65, "metal"),
        ("headlamp_housing", "#2b3238", 0.28, 0.45, "metal"),
        ("headlamp", "#eef5f8", 0.08, 0.38, "plain"),
        ("taillamp", "#be221e", 0.16, 0.14, "paint"),
        ("amber", "#e27a1d", 0.20, 0.16, "paint"),
        ("plate_blue", "#1e4b8f", 0.32, 0.14, "paint"),
        ("plate_white", "#f2f2ee", 0.42, 0.04, "plain"),
        ("seat", "#272d34", 0.66, 0.03, "plain"),
        ("dash", "#1d2228", 0.54, 0.05, "plain"),
        ("skin", "#c68f6e", 0.63, 0.0, "plain"),
        ("coat_dark", "#222831", 0.79, 0.0, "plain"),
        ("coat_olive", "#4b5845", 0.77, 0.0, "plain"),
        ("coat_camel", "#9e7d5b", 0.75, 0.0, "plain"),
        ("coat_crimson", "#8f312c", 0.74, 0.0, "plain"),
        ("coat_cream", "#d8d3c8", 0.80, 0.0, "plain"),
        ("scarf_plaid", "#7b2d26", 0.82, 0.0, "plain"),
        ("denim", "#344254", 0.81, 0.0, "plain"),
        ("hair", "#221d1b", 0.58, 0.0, "plain"),
    ):
        p[name] = ir.mat("A798_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("A798_T_glass", "#243842", kind="glass", rough=0.082, metal=0.10)
    p["lamp_glass"] = ir.mat("A798_T_lampglass", "#c8dce2", kind="glass", rough=0.06, metal=0.06)
    p["taxi_sign"] = ir.mat("A798_T_taxisign", "#fff3cf", rough=0.32, emit=0.75)
    return p


def _shell(b, mat, rows, corners=5):
    """Smooth rounded plan-section loft (z, half_w, front_y, rear_y, corner_r) from zgc/traffic.py."""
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
    """28-seg rounded-shoulder rubber tyre with Z=0.000 compressed contact patch, brake rotor & 5-twin-spoke rim."""
    n = 28
    angles = sorted([tau * i / n for i in range(n)] + [1.5 * pi - 0.122, 1.5 * pi + 0.122])
    n = len(angles)
    for y in axles:
        for d in (-1, 1):
            outside = w - 0.026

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

            band(
                m["rubber"],
                (
                    (0.62, 1.0),
                    (0.88, 1.04),
                    (0.975, 0.93),
                    (1.0, 0.80),
                    (1.0, 0.20),
                    (0.977, 0.10),
                    (0.896, 0.018),
                    (0.75, 0.0),
                    (0.635, 0.026),
                ),
            )
            band(m["chrome"], ((0.64, 0.042), (0.61, 0.008), (0.575, 0.008), (0.54, 0.068)))
            # Inner dark barrel, ventilated brake disc & caliper
            b.cylinder(pt(0.0, 0.0, width * 0.90), pt(0.0, 0.0, 0.032), r * 0.54, m["liner"], 20)
            b.cylinder(pt(0.0, 0.0, 0.075), pt(0.0, 0.0, 0.055), r * 0.44, m["disc"], 20)
            b.box(pt(0.45, r * 0.31, 0.058), (0.045, 0.13, 0.09), m["alloy"])
            # Dished center hub + 5 lug recesses + 5 twin-spoke alloy blades
            b.cylinder(pt(0.0, 0.0, 0.035), pt(0.0, 0.0, 0.002), r * 0.21, m["alloy"], 16, r2=r * 0.17)
            b.cylinder(pt(0.0, 0.0, 0.003), pt(0.0, 0.0, -0.003), r * 0.075, m["chrome"], 12)
            for i in range(5):
                a = i * tau / 5.0 + 0.21 * y
                b.cylinder(pt(a, r * 0.125, 0.012), pt(a, r * 0.125, 0.002), 0.012, m["liner"], 6)
                for off in (-0.11, 0.11):
                    b.beam(pt(a + off * 0.45, r * 0.17, 0.006), pt(a + off, r * 0.575, 0.010), 0.030, 0.018, m["chrome"])


def _skirt(b, m, paint, arch_trim, ends, w, axles, r, z_belt, z_sill=0.165, front_drop=0.25):
    """Continuous smooth outer lower body skin around real 22-seg open circular wheel arches with sloped front fender!"""
    front_raw, rear_raw = ends
    front = front_raw + 0.12  # Terminate side skirt cleanly behind rounded front bumper wrap!
    rear = rear_raw - 0.10
    cut = r + 0.062  # Generous open wheel-arch gap so dark wheel well & tyre shoulder read clearly!
    knots = [front, front + 0.06, front + 0.16, rear - 0.16, rear - 0.06, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 20.0) for j in range(21))
        knots.extend((y - cut - 0.016, y + cut + 0.016))
    stations = sorted(y for y in knots if front - 1e-4 <= y <= rear + 1e-4)
    inset = 0.255
    # Recessed dark wheel-well liner kept strictly below sloped front hood!
    b.box(
        (0.0, 0.5 * (axles[0] - 0.18 + axles[1] + 0.25), 0.5 * (z_sill + z_belt - 0.22)),
        (2.0 * (w - inset), (axles[1] - axles[0]) + 0.43, max(0.15, z_belt - 0.22 - z_sill)),
        m["liner"],
    )
    for d in (-1, 1):
        verts, faces = [], []
        for i, y in enumerate(stations):
            dist = min(abs(y - v) for v in axles)
            z_low = (r - 0.005 + sqrt(max(0.0, cut * cut - dist * dist))) if dist <= cut + 1e-4 else z_sill
            end_d = min(max(0.0, y - front), max(0.0, rear - y))
            taper = max(0.0, 1.0 - end_d / 0.34)
            outer = w - 0.145 * (taper ** 2.0)
            # Slope front fender smoothly down toward headlamps ahead of front axle!
            f_hood = max(0.0, (axles[0] + 0.10 - y) / max(0.25, (axles[0] + 0.10) - front)) if y < axles[0] + 0.10 else 0.0
            r_deck = max(0.0, (y - (axles[1] - 0.05)) / max(0.25, rear - (axles[1] - 0.05))) if y > axles[1] - 0.05 else 0.0
            z_top_y = max(z_low + 0.032, z_belt - 0.025 - front_drop * (f_hood ** 1.35) - 0.09 * (r_deck ** 1.5))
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
                b.cylinder(a, c, 0.014, arch_trim, 6)
            b.box((d * (w - 0.13), axle + cut + 0.016, z_sill + 0.018), (0.20, 0.028, 0.17), m["rubber"])
    _wheels(b, m, axles, w, r)


def _license_plate(b, m, y_pos, z_pos, facing_front=True):
    """Crisp Beijing blue registration plate with raised white glyph bars."""
    sgn = -1.0 if facing_front else 1.0
    b.box((0.0, y_pos, z_pos), (0.45, 0.024, 0.145), m["liner"])
    b.box((0.0, y_pos + sgn * 0.010, z_pos), (0.44, 0.012, 0.140), m["plate_blue"])
    for k, dx in enumerate((-0.15, -0.09, -0.01, 0.05, 0.11, 0.165)):
        b.box((dx, y_pos + sgn * 0.017, z_pos), (0.036 if k > 0 else 0.044, 0.006, 0.078), m["plate_white"])


def _cabin_occupant(b, m, x_seat, y_seat, z_hip, coat_mat, is_driver=False):
    """3D seated driver or front passenger visible through transmissive SUV/car windshield (ART_03!)."""
    s = b.child((x_seat, y_seat, z_hip))
    _shell(s, coat_mat, ((0.02, 0.18, -0.11, 0.12, 0.07), (0.26, 0.19, -0.12, 0.11, 0.08), (0.44, 0.15, -0.10, 0.09, 0.07)), 3)
    _shell(s, m["skin"], ((0.47, 0.06, -0.08, 0.05, 0.04), (0.57, 0.078, -0.10, 0.06, 0.06), (0.65, 0.065, -0.08, 0.04, 0.05)), 3)
    _shell(s, m["hair"], ((0.58, 0.082, -0.05, 0.07, 0.05), (0.67, 0.072, -0.09, 0.05, 0.05)), 3)
    if is_driver:
        for side in (-1, 1):
            s.cylinder((side * 0.17, -0.02, 0.36), (side * 0.13, -0.34, 0.24), 0.046, coat_mat, 6, r2=0.034)


def _hero_honda_crv(b, m, paint):
    """Foreground-right white 3rd-gen Honda CR-V SUV in ART_03 with downward-sloped curved hood & proud crystal lamps."""
    w, half, r_w, z_sill, z_belt, z_top = 0.915, 2.27, 0.352, 0.195, 0.965, 1.685
    axles = (-1.34, 1.32)
    _skirt(b, m, paint, m["plastic_trim"], (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.26)

    # True downward-sloping curved CR-V hood & rounded front bumper (z steps smoothly rearward from 0.48 -> 0.97 m!)
    _shell(
        b,
        paint,
        (
            (z_sill + 0.02, w - 0.10, -half + 0.14, half - 0.10, 0.34),
            (0.46, w - 0.03, -half + 0.01, half - 0.03, 0.38),
            (0.66, w - 0.02, -half + 0.06, half - 0.02, 0.36),
            (0.79, w - 0.035, -half + 0.25, half - 0.04, 0.31),
            (0.89, w - 0.055, -1.66, half - 0.08, 0.26),
            (z_belt + 0.072, w - 0.078, -1.21, half - 0.16, 0.21),
        ),
        corners=6,
    )
    # Proud matte dark-charcoal lower CR-V bumper air-dam, honeycomb intake & brushed alloy skid plate
    _shell(
        b,
        m["plastic_trim"],
        (
            (z_sill + 0.01, w - 0.08, -half + 0.06, -half + 0.60, 0.34),
            (0.45, w - 0.025, -half - 0.015, -half + 0.54, 0.38),
        ),
        corners=6,
    )
    b.box((0.0, -half - 0.012, 0.35), (0.98, 0.05, 0.16), m["liner"])
    b.box((0.0, -half - 0.018, 0.24), (0.84, 0.05, 0.07), m["alloy"])

    # Detailed 3D Interior Cabin (floor, seats + headrests, dash, steering wheel, 2 seated people!)
    b.box((0.0, 0.32, z_belt - 0.12), (1.42, 2.55, 0.12), m["dash"])
    for sy in (-0.12, 0.84):
        for sx in (-0.37, 0.37):
            b.box((sx, sy, z_belt + 0.04), (0.44, 0.44, 0.12), m["seat"])
            b.beam((sx, sy + 0.16, z_belt + 0.06), (sx, sy + 0.24, z_belt + 0.42), 0.40, 0.11, m["seat"])
            b.box((sx, sy + 0.25, z_belt + 0.50), (0.22, 0.08, 0.14), m["seat"])
    b.box((0.0, -0.88, z_belt + 0.04), (1.48, 0.42, 0.24), m["dash"])
    b.cylinder((-0.36, -0.64, z_belt + 0.16), (-0.36, -0.56, z_belt + 0.22), 0.16, m["liner"], 16)
    b.cylinder((-0.36, -0.62, z_belt + 0.18), (-0.36, -0.58, z_belt + 0.20), 0.115, m["dash"], 14)
    b.box((0.0, -0.56, z_belt + 0.48), (0.22, 0.04, 0.06), m["liner"])
    _cabin_occupant(b, m, -0.36, -0.10, z_belt + 0.06, m["coat_dark"], is_driver=True)
    _cabin_occupant(b, m, 0.36, -0.08, z_belt + 0.06, m["denim"], is_driver=False)

    # Separate curved refractive glass greenhouse & sculpted pearl-white roof cap
    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.072, w - 0.086, -1.21, 1.98, 0.17),
            (z_top - 0.165, w - 0.138, -0.64, 1.88, 0.18),
            (z_top - 0.058, w - 0.192, -0.36, 1.74, 0.17),
        ),
        corners=6,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.072, w - 0.180, -0.39, 1.77, 0.17),
            (z_top - 0.022, w - 0.215, -0.31, 1.69, 0.16),
            (z_top, w - 0.310, -0.22, 1.56, 0.12),
        ),
        corners=6,
    )
    b.box((0.0, 0.08, z_top + 0.004), (0.76, 0.66, 0.012), m["liner"])
    for side in (-1, 1):
        b.beam((side * (w - 0.235), -0.20, z_top + 0.020), (side * (w - 0.235), 1.52, z_top + 0.018), 0.034, 0.030, m["alloy"])

    # Pillars, chrome window beltline, wing mirrors, handles & PROUD multi-chamber crystal projector headlamps!
    for side in (-1, 1):
        wb, wt = side * (w - 0.082), side * (w - 0.188)
        b.beam((wb, -1.18, z_belt + 0.08), (wt, -0.38, z_top - 0.055), 0.076, 0.074, paint)
        b.beam((wb, 0.30, z_belt + 0.08), (wt, 0.28, z_top - 0.055), 0.098, 0.064, m["liner"])
        b.beam((wb, 1.08, z_belt + 0.08), (wt, 1.04, z_top - 0.055), 0.078, 0.058, m["liner"])
        b.beam((wb, 1.92, z_belt + 0.08), (wt, 1.70, z_top - 0.055), 0.125, 0.110, paint)
        b.beam((wb, -1.14, z_belt + 0.076), (wb, 1.90, z_belt + 0.076), 0.020, 0.018, m["chrome"])
        # Dual-tone aerodynamic wing mirrors
        b.beam((side * (w - 0.055), -0.98, z_belt + 0.085), (side * (w + 0.11), -0.95, z_belt + 0.16), 0.044, 0.042, m["liner"])
        b.cylinder((side * (w - 0.01), -0.96, z_belt + 0.175), (side * (w + 0.165), -0.98, z_belt + 0.182), 0.058, paint, 12, r2=0.046)
        for yh in (0.12, 0.96):
            b.box((side * w, yh, z_belt - 0.095), (0.024, 0.155, 0.028), m["chrome"])
        b.box((side * (w - 0.004), 0.0, z_sill + 0.055), (0.024, 1.66, 0.065), m["plastic_trim"])

        # Proud 3D swept-back Honda CR-V crystal headlamp housing (z=0.63..0.81, clearly proud of sloped nose!)
        b.beam((side * 0.43, -half + 0.02, 0.69), (side * (w - 0.09), -half + 0.22, 0.75), 0.12, 0.175, m["headlamp_housing"])
        b.beam((side * (w - 0.09), -half + 0.22, 0.75), (side * (w - 0.01), -half + 0.46, 0.78), 0.085, 0.145, m["amber"])
        for px, py, pz in ((0.50, -half + 0.03, 0.70), (0.67, -half + 0.11, 0.73)):
            b.cylinder((side * px, py, pz), (side * px, py - 0.045, pz), 0.054, m["headlamp"], 14)
            b.cylinder((side * px, py - 0.01, pz), (side * px, py - 0.052, pz), 0.032, m["chrome"], 12)
        b.beam((side * 0.42, -half - 0.005, 0.695), (side * (w - 0.07), -half + 0.20, 0.755), 0.045, 0.18, m["lamp_glass"])
        # Lower fog-lamp bezel & bright fog lens
        b.cylinder((side * 0.64, -half + 0.06, 0.35), (side * 0.64, -half + 0.015, 0.35), 0.062, m["liner"], 14)
        b.cylinder((side * 0.64, -half + 0.04, 0.35), (side * 0.64, -half + 0.008, 0.35), 0.044, m["headlamp"], 12)
        # Vertical CR-V D-pillar ruby tail clusters
        b.box((side * (w - 0.14), half - 0.05, z_belt + 0.24), (0.14, 0.08, 0.56), m["taillamp"])

    # Windshield wipers + PROUD 3-chrome-bar Honda V-grille + H emblem + Beijing blue plates
    for wx0, wx1 in ((-0.48, 0.04), (0.02, 0.52)):
        b.beam((wx0, -1.20, z_belt + 0.09), (wx1, -1.14, z_belt + 0.12), 0.016, 0.014, m["liner"])
    for side in (-1, 1):
        b.beam((0.0, -half - 0.015, 0.68), (side * 0.43, -half + 0.035, 0.72), 0.075, 0.175, m["liner"])
        for dz in (-0.045, 0.005, 0.052):
            b.beam((0.0, -half - 0.032, 0.68 + dz), (side * 0.41, -half + 0.018, 0.72 + dz), 0.028, 0.022, m["chrome"])
    b.box((0.0, -half - 0.038, 0.69), (0.085, 0.026, 0.072), m["chrome"])
    _license_plate(b, m, -half - 0.025, 0.36, facing_front=True)
    _license_plate(b, m, half - 0.005, z_belt - 0.08, facing_front=False)


def _smooth_saloon(b, m, paint, *, taxi=False):
    """zgc/traffic.py-grade smooth lofted saloon with sloped hood & proud headlamps (or Beijing yellow-navy taxi)."""
    w, half, r_w, z_sill, z_belt, z_top = 0.902, 2.27, 0.323, 0.156, 0.845, 1.458
    axles = (-1.35, 1.315)
    lower_mat = m["taxi_yellow"] if taxi else paint
    upper_mat = m["taxi_navy"] if taxi else paint
    _skirt(b, m, lower_mat, lower_mat, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=0.23)
    _shell(
        b,
        upper_mat if taxi else paint,
        (
            (0.40, w - 0.03, -half + 0.01, half - 0.025, 0.32),
            (0.58, w - 0.018, -half + 0.06, half - 0.03, 0.30),
            (0.71, w - 0.035, -half + 0.26, half - 0.06, 0.26),
            (0.80, w - 0.055, -1.62, half - 0.10, 0.22),
            (z_belt + 0.085, w - 0.075, -1.16, 1.78, 0.18),
        ),
        corners=5,
    )
    # Interior seats & dash
    for sy in (-0.08, 0.86):
        for sx in (-0.36, 0.36):
            b.box((sx, sy, z_belt + 0.12), (0.40, 0.12, 0.38), m["seat"])
            b.box((sx, sy + 0.02, z_belt + 0.34), (0.21, 0.08, 0.13), m["liner"])
    b.box((0.0, -0.88, z_belt + 0.02), (1.42, 0.36, 0.20), m["dash"])
    _cabin_occupant(b, m, -0.35, -0.08, z_belt - 0.02, m["coat_dark"], is_driver=True)

    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.082, w - 0.086, -1.19, 1.76, 0.16),
            (z_top - 0.185, w - 0.132, -0.68, 1.36, 0.18),
            (z_top - 0.065, w - 0.192, -0.39, 0.96, 0.18),
        ),
        corners=5,
    )
    _shell(
        b,
        lower_mat if taxi else paint,
        (
            (z_top - 0.082, w - 0.180, -0.42, 0.99, 0.18),
            (z_top - 0.035, w - 0.205, -0.35, 0.92, 0.17),
            (z_top, w - 0.340, -0.22, 0.76, 0.11),
        ),
        corners=5,
    )
    if taxi:
        b.box((0.0, 0.15, z_top + 0.045), (0.62, 0.22, 0.09), m["liner"])
        b.box((0.0, 0.15, z_top + 0.052), (0.56, 0.19, 0.075), m["taxi_sign"])
    for d in (-1, 1):
        wb, wt = d * (w - 0.080), d * (w - 0.187)
        b.beam((wb, -1.15, z_belt + 0.09), (wt, -0.42, z_top - 0.058), 0.078, 0.075, upper_mat)
        b.beam((wb, 0.33, z_belt + 0.085), (wt, 0.31, z_top - 0.060), 0.105, 0.066, m["liner"])
        b.beam((wb, 1.62, z_belt + 0.09), (wt, 0.90, z_top - 0.056), 0.124, 0.115, upper_mat)
        b.beam((wb, -1.14, z_belt + 0.086), (wb, 1.64, z_belt + 0.086), 0.020, 0.016, m["chrome"])
        b.beam((d * (w - 0.045), -0.97, z_belt + 0.09), (d * (w + 0.10), -0.96, z_belt + 0.17), 0.046, 0.044, m["liner"])
        b.cylinder((d * (w - 0.015), -0.97, z_belt + 0.18), (d * (w + 0.155), -0.99, z_belt + 0.186), 0.054, upper_mat, 10, r2=0.044)
        for yh in (0.16, 1.06):
            b.box((d * w, yh, z_belt - 0.09), (0.022, 0.15, 0.026), m["chrome"])
        for end, lmat in ((-1, "headlamp"), (1, "taillamp")):
            zl = 0.61 if end < 0 else z_belt - 0.09
            yo = end * (half - 0.02) if end < 0 else end * (half + 0.01)
            b.beam((d * 0.38, yo, zl), (d * (w - 0.14), yo - end * 0.16, zl + 0.03), 0.095, 0.135, m[lmat])
            b.beam((d * (w - 0.14), yo - end * 0.16, zl + 0.03), (d * (w - 0.015), yo - end * 0.36, zl + 0.055), 0.075, 0.12, m["amber" if end < 0 else lmat])
    b.box((0.0, -half + 0.01, 0.59), (0.78, 0.055, 0.16), m["liner"])
    for k in range(4):
        b.box((0.0, -half - 0.022, 0.53 + k * 0.038), (0.74, 0.014, 0.014), m["chrome"])
    b.box((0.0, -half - 0.005, 0.31), (0.96, 0.045, 0.11), m["liner"])
    _license_plate(b, m, -half - 0.022, 0.36, facing_front=True)
    _license_plate(b, m, half + 0.012, 0.48, facing_front=False)


def _smooth_service_van(b, m, paint):
    """Smooth lofted gallery transport minibus/van visible in the mid-far N-S alley of ART_03."""
    w, half, r_w, z_sill, z_belt, z_top = 0.875, 2.22, 0.318, 0.175, 0.98, 1.92
    axles = (-1.28, 1.26)
    _skirt(b, m, paint, paint, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill)
    _shell(
        b,
        paint,
        (
            (z_belt - 0.04, w - 0.006, -half + 0.03, half - 0.02, 0.18),
            (z_belt + 0.07, w - 0.045, -1.86, half - 0.05, 0.19),
        ),
        corners=5,
    )
    b.box((0.0, 0.15, z_belt + 0.26), (1.42, 3.30, 0.44), m["seat"])
    _shell(
        b,
        m["glass"],
        (
            (z_belt + 0.065, w - 0.052, -1.85, 2.10, 0.16),
            (z_top - 0.12, w - 0.115, -1.36, 2.02, 0.16),
        ),
        corners=5,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.135, w - 0.105, -1.39, 2.05, 0.16),
            (z_top, w - 0.22, -1.20, 1.92, 0.14),
        ),
        corners=5,
    )
    for d in (-1, 1):
        for yp in (-1.80, -0.82, 0.18, 1.15, 2.02):
            b.beam((d * (w - 0.05), yp, z_belt + 0.07), (d * (w - 0.11), yp + 0.16, z_top - 0.11), 0.065, 0.055, paint if yp in (-1.80, 2.02) else m["liner"])
        b.beam((d * 0.42, -half + 0.04, z_belt - 0.18), (d * (w - 0.08), -half + 0.16, z_belt - 0.12), 0.095, 0.14, m["headlamp"])
        b.box((d * (w - 0.12), half - 0.03, z_belt + 0.08), (0.12, 0.06, 0.38), m["taillamp"])
    b.box((0.0, -half - 0.008, z_belt - 0.22), (0.86, 0.04, 0.22), m["liner"])
    _license_plate(b, m, -half - 0.010, 0.42, facing_front=True)
    _license_plate(b, m, half + 0.010, 0.46, facing_front=False)


def _detailed_bicycle(scope, m, frame_mat, *, with_basket=True):
    """24-chord pneumatic bicycle with 16 radial steel spokes per wheel, chainstay, saddle & front wire basket."""
    r = 0.315
    zc = r + 0.021
    for y_w in (-0.53, 0.53):
        for i in range(24):
            a0, a1 = i * tau / 24.0, (i + 1) * tau / 24.0
            p0 = (0.0, y_w + r * cos(a0), zc + r * sin(a0))
            p1 = (0.0, y_w + r * cos(a1), zc + r * sin(a1))
            scope.cylinder(p0, p1, 0.021, m["rubber"], 6)
            r_in = r - 0.022
            q0 = (0.0, y_w + r_in * cos(a0), zc + r_in * sin(a0))
            q1 = (0.0, y_w + r_in * cos(a1), zc + r_in * sin(a1))
            scope.cylinder(q0, q1, 0.010, m["alloy"], 5)
        scope.cylinder((-0.028, y_w, zc), (0.028, y_w, zc), 0.026, m["chrome"], 10)
        for sp in range(16):
            sa = sp * tau / 16.0
            hx = 0.018 if sp % 2 == 0 else -0.018
            scope.cylinder((hx, y_w, zc), (0.0, y_w + (r - 0.024) * cos(sa), zc + (r - 0.024) * sin(sa)), 0.0032, m["chrome"], 4)
    # Tubular diamond frame, fork, handlebars, crank & saddle
    for sx in (-0.032, 0.032):
        scope.cylinder((sx, -0.53, r), (0.0, -0.37, 0.72), 0.013, frame_mat, 6)
        scope.cylinder((sx, 0.53, r), (0.0, 0.08, 0.32), 0.011, frame_mat, 6)
        scope.cylinder((sx, 0.53, r), (0.0, 0.16, 0.74), 0.010, frame_mat, 6)
    scope.cylinder((0.0, -0.37, 0.72), (0.0, -0.33, 0.96), 0.016, m["chrome"], 8)
    scope.cylinder((-0.25, -0.34, 0.98), (0.25, -0.34, 0.98), 0.013, m["chrome"], 8)
    for sx in (-0.23, 0.23):
        scope.cylinder((sx, -0.34, 0.98), (sx, -0.26, 0.96), 0.016, m["rubber"], 8)
    scope.cylinder((0.0, -0.36, 0.76), (0.0, 0.16, 0.74), 0.016, frame_mat, 8)
    scope.cylinder((0.0, -0.37, 0.72), (0.0, 0.08, 0.32), 0.018, frame_mat, 8)
    scope.cylinder((0.0, 0.08, 0.32), (0.0, 0.18, 0.86), 0.016, frame_mat, 8)
    scope.box((0.0, 0.19, 0.88), (0.13, 0.24, 0.045), m["rubber"])
    scope.cylinder((-0.05, 0.08, 0.32), (0.05, 0.08, 0.32), 0.075, m["alloy"], 14)
    if with_basket:
        scope.box((0.0, -0.46, 0.78), (0.28, 0.22, 0.18), m["liner"])


def _cyclist(scope, m):
    """Grounded cyclist riding along the mid-far N-S gallery alley (ART_03)."""
    _detailed_bicycle(scope, m, m["slate"], with_basket=False)
    for side in (-1, 1):
        scope.cylinder((side * 0.09, 0.17, 0.90), (side * 0.10, -0.02, 0.54), 0.068, m["denim"], 8, r2=0.054)
        scope.cylinder((side * 0.10, -0.02, 0.54), (side * 0.10, 0.06, 0.22), 0.052, m["denim"], 8, r2=0.040)
        scope.box((side * 0.10, 0.03, 0.19), (0.09, 0.21, 0.07), m["rubber"])
        scope.cylinder((side * 0.17, 0.02, 1.34), (side * 0.22, -0.32, 0.98), 0.056, m["coat_dark"], 8, r2=0.038)
    _shell(scope, m["coat_dark"], ((0.86, 0.17, -0.06, 0.26, 0.07), (1.16, 0.195, -0.10, 0.22, 0.08), (1.38, 0.16, -0.08, 0.16, 0.07)), 4)
    _shell(scope, m["scarf_plaid"], ((1.36, 0.11, -0.10, 0.10, 0.06), (1.43, 0.09, -0.09, 0.08, 0.05)), 4)
    _shell(scope, m["skin"], ((1.44, 0.068, -0.09, 0.05, 0.05), (1.56, 0.082, -0.10, 0.06, 0.06)), 4)
    _shell(scope, m["hair"], ((1.52, 0.088, -0.06, 0.08, 0.05), (1.62, 0.076, -0.09, 0.06, 0.05)), 4)


def _winter_visitor(b, m, index, scale, coat_key):
    """zgc/traffic.py _passenger-grade winter gallery visitor with layered coat, scarf, stride & bag/phone."""
    coat = m[coat_key]
    trouser = m["denim" if index % 3 else "coat_dark"]
    lead = 1 if index % 2 else -1

    def link(a, z, r0, r1, cloth, n=8):
        b.cylinder(tuple(q * scale for q in a), tuple(q * scale for q in z), r0 * scale, cloth, n, r2=r1 * scale)

    def shell(mat, rows):
        _shell(b, mat, [tuple(scale * u for u in row) for row in rows], 4)

    for d in (-1, 1):
        y = d * lead * (0.055 + 0.022 * (index % 3))
        hip = (d * 0.090, 0.0, 0.87)
        knee = (d * 0.092, y * 0.52 - 0.048, 0.475)
        ankle = (d * 0.110, y, 0.090)
        link(hip, knee, 0.098, 0.074, trouser)
        link(knee, ankle, 0.076, 0.054, trouser)
        # Planted shoe sole touching Z = 0.000
        b.box((scale * d * 0.110, scale * (y - 0.055), scale * 0.045), (scale * 0.112, scale * 0.250, scale * 0.090), m["rubber"])
        shoulder = (d * 0.182, -0.02, 1.355)
        elbow = (d * 0.232, 0.03 if d == lead else -0.07, 1.10)
        if d == lead and index % 3 == 1:
            hand = (d * 0.085, -0.27, 1.27)
            b.box(tuple(scale * u for u in (hand[0], hand[1] - 0.02, hand[2] + 0.04)), (0.075, 0.016, 0.135), m["liner"])
        else:
            hand = (d * 0.238, -0.05 if d == lead else -0.15, 0.85 + 0.015 * (index % 4))
        link(shoulder, elbow, 0.084, 0.060, coat)
        link(elbow, hand, 0.058, 0.038, coat)
        link(hand, (hand[0], hand[1] - 0.02, hand[2] - 0.07), 0.036, 0.028, m["skin"])

    # Layered winter wool/puffer coat + warm knitted scarf + sculpted head & hair
    shell(
        coat,
        (
            (0.75, 0.205, -0.135, 0.135, 0.085),
            (0.92, 0.185, -0.138, 0.122, 0.078),
            (1.19, 0.195, -0.170, 0.122, 0.096),
            (1.35, 0.222, -0.165, 0.102, 0.094),
            (1.41, 0.165, -0.118, 0.078, 0.080),
        ),
    )
    shell(m["scarf_plaid" if index % 2 == 0 else "coat_cream"], ((1.37, 0.118, -0.115, 0.092, 0.062), (1.45, 0.092, -0.102, 0.072, 0.052)))
    link((0.0, -0.03, 1.42), (0.0, -0.05, 1.54), 0.056, 0.058, m["skin"])
    shell(m["skin"], ((1.48, 0.052, -0.155, -0.018, 0.042), (1.55, 0.088, -0.170, 0.038, 0.068), (1.64, 0.084, -0.160, 0.036, 0.072), (1.68, 0.056, -0.132, 0.006, 0.048)))
    shell(m["hair"], ((1.59, 0.094, -0.060, 0.054, 0.042), (1.65, 0.098, -0.174, 0.052, 0.074), (1.71, 0.082, -0.140, 0.024, 0.072)))
    if index % 2 == 0:
        b.box((0.0, 0.155 * scale, 1.13 * scale), (0.27 * scale, 0.135 * scale, 0.37 * scale), m["liner"])


def build_traffic(ir, root):
    """Place GTA/zgc-grade smooth lofted alley vehicles, bikes, cyclist, and 10 winter gallery visitors."""
    m = _car_palette(ir)

    # 1. Hero foreground-right white Honda CR-V SUV behind the ly=7.38 speed bump (exact ART_03 pose!)
    _hero_honda_crv(root.child((1.58, 11.55, 0.0), -0.03), m, m["pearl_white"])

    # 2. Mid-alley parked white saloon behind the CR-V (ART_03)
    _smooth_saloon(root.child((2.42, 25.4, 0.0), 0.0), m, m["pure_white"])

    # 3. Two mid-far white gallery delivery vans in the narrow N-S alley (ART_03 vanishing vista)
    _smooth_service_van(root.child((1.85, 58.0, 0.0), 0.0), m, m["pure_white"])
    _smooth_service_van(root.child((-1.35, 73.5, 0.0), pi), m, m["pure_white"])

    # 4. E-W 706 North 1st St vehicles: classic Beijing yellow-navy taxi (ART_04 / ART_01_axis) & slate/silver cars
    _smooth_saloon(root.child((-22.5, -8.2, 0.0), pi * 0.5), m, m["taxi_yellow"], taxi=True)
    _smooth_saloon(root.child((-42.0, -3.4, 0.0), -pi * 0.5), m, m["slate"])
    _smooth_saloon(root.child((26.5, -3.3, 0.0), -pi * 0.5), m, m["silver"])

    # 5. Parked 20-spoke gallery bicycles (SE brick corner in ART_03 + West ramp) & mid-alley cyclist
    _detailed_bicycle(root.child((-3.78, 21.05, 0.15), 0.05), m, m["liner"], with_basket=True)
    _detailed_bicycle(root.child((-26.2, 3.4, 0.16), 0.42), m, m["bike_cyan"], with_basket=True)
    _detailed_bicycle(root.child((-25.5, 3.5, 0.16), 0.36), m, m["bike_red"], with_basket=True)
    _cyclist(root.child((0.45, 40.5, 0.0), 0.0), m)

    # 6. 10 Grounded winter gallery visitors & cafe patrons (kept clear of perforated brick screen!)
    visitors = (
        (-18.6, 16.4, 0.16, 2.55, 1.00, "coat_camel"),
        (-17.4, 15.8, 0.16, 2.85, 0.95, "coat_dark"),
        (-21.8, 12.4, 0.16, 0.42, 0.98, "coat_cream"),
        (-3.58, 25.8, 0.15, 1.55, 0.98, "coat_crimson"),
        (5.18, 18.8, 0.15, 0.12, 1.02, "coat_olive"),
        (5.12, 29.4, 0.15, 3.05, 0.96, "coat_camel"),
        (-25.4, 9.2, 0.16, 0.65, 0.97, "coat_dark"),
        (-38.2, 11.6, 0.16, 1.85, 1.01, "coat_crimson"),
        (-14.2, -13.8, 0.15, 1.52, 0.99, "coat_olive"),
        (14.8, 3.15, 0.15, -1.55, 0.97, "coat_cream"),
    )
    for idx, (vx, vy, vz, vyaw, vsc, vcoat) in enumerate(visitors):
        _winter_visitor(root.child((vx, vy, vz), vyaw), m, idx, vsc, vcoat)
