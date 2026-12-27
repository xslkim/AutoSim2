"""GTA / zgc / R72 1080p64 Environment & Traffic for BJ03 C05 wj (Wangjing St Koreatown & Xiyuan Zone 4).

Upgrades Wave-1 to smooth plan-section lofted vehicles (espresso BMW crossover hatchback, sleek
gunmetal-grey aero EV crossover with green NEV plate, pearl-white Mercedes GLC SUV, aero EV saloon,
GL8 MPV, and high-craft diagonal lime-white Beijing Foton electric transit bus with flush black
window ribbon, interior seats/grab-poles/LED strips, rear louvers & route matrix — zero box cars!),
galvanized rear-truss cantilever directional sign, NE Hongchang Rd T-junction signal gantry with
visored 3-aspect LED heads, dual-height V-arm CCTV streetlamps, illuminated transit shelters,
articulated winter pedestrians, and multi-joint crooked whitewashed winter Sophora trees.

Local frame:
  origin = (908.5, 9661.8, 0.0), rotation_deg = 50.57
  +Y = 309.43 deg NW along Wangjing St (WJ_04_axis)
  -X = 219.43 deg SW toward Koreatown 2F retail podium & Wangjing Xiyuan Zone 4 towers
  Safe local bounds: lx in [-136.0, +62.0], ly in [-42.0, +206.0].
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


# ==============================================================================
# 1. REAR-TRUSS CANTILEVER SIGN, SIGNAL GANTRY, BUS SHELTERS, CCTV LAMPS & TREES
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
    """Recursive multi-joint crooked 3D woody winter Sophora branch (zero straight Y-sticks)."""
    n_segs = 3 if depth >= 2 else 2
    cur, cur_az, cur_p, cur_r = p0, az, pitch, r0
    seg_l = length / n_segs
    for s in range(n_segs):
        cur_az += rng.uniform(-0.34, 0.34)
        cur_p = max(-0.42, min(1.24, cur_p + rng.uniform(-0.24, 0.28)))
        dl = seg_l * rng.uniform(0.84, 1.16)
        nxt = (
            cur[0] + dl * cos(cur_az) * cos(cur_p),
            cur[1] + dl * sin(cur_az) * cos(cur_p),
            cur[2] + dl * sin(cur_p),
        )
        nxt_r = cur_r * (0.72 if depth > 0 else 0.46)
        sides = 6 if cur_r > 0.026 else (5 if cur_r > 0.012 else 4)
        _append_tube(verts, faces, mats, cur, nxt, cur_r, max(0.0024, nxt_r), sides, wood_mat if cur_r > 0.015 else twig_mat)
        if depth > 0 and (s > 0 or rng.random() < 0.76):
            side = 1.0 if ((s + depth) % 2 == 0) else -1.0
            _grow_crooked_limb(
                verts, faces, mats, nxt,
                cur_az + side * rng.uniform(0.42, 0.92),
                cur_p + rng.uniform(-0.26, 0.34),
                length * rng.uniform(0.52, 0.74),
                nxt_r * 0.78, depth - 1, rng, wood_mat, twig_mat,
            )
        cur, cur_r = nxt, nxt_r
    if depth > 0:
        for side in (-1.0, 1.0):
            _grow_crooked_limb(
                verts, faces, mats, cur,
                cur_az + side * rng.uniform(0.32, 0.70),
                cur_p + rng.uniform(-0.22, 0.34),
                length * rng.uniform(0.46, 0.66),
                cur_r * 0.80, depth - 1, rng, wood_mat, twig_mat,
            )


def _whitewashed_sophora(scope, rng, bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, grate_mat, *, scale=1.0, with_pit=True, detail=2):
    """Beijing winter Sophora street tree with whitewashed lower trunk (涂白树干), cast-iron grate & crooked crown."""
    if with_pit:
        scope.box((0.0, 0.0, 0.008), (1.18, 1.18, 0.016), soil)
        for s in (-1.0, 1.0):
            scope.box((s * 0.63, 0.0, 0.026), (0.085, 1.32, 0.052), kerb)
            scope.box((0.0, s * 0.63, 0.026), (1.18, 0.085, 0.052), kerb)
        for gx in (-0.42, -0.26, 0.26, 0.42):
            scope.box((gx, 0.0, 0.019), (0.045, 1.12, 0.012), grate_mat)
        for gy in (-0.42, 0.42):
            scope.box((0.0, gy, 0.019), (1.12, 0.045, 0.012), grate_mat)

    sc = scale * rng.uniform(0.92, 1.08)
    az = rng.random() * tau
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.04 * cos(az), 0.04 * sin(az), 0.62 * sc)
    p2 = (0.09 * cos(az), 0.09 * sin(az), 1.18 * sc)
    p3 = (0.16 * cos(az + 0.3), 0.16 * sin(az + 0.3), rng.uniform(2.65, 3.15) * sc)
    scope.cylinder(p0, p1, 0.205 * sc, bark_wash, 10, r2=0.172 * sc)
    scope.cylinder(p1, p2, 0.172 * sc, bark_wash, 10, r2=0.148 * sc)
    scope.cylinder(p2, (p2[0], p2[1], p2[2] + 0.045), 0.150 * sc, red_band, 10, r2=0.147 * sc)
    scope.cylinder((p2[0], p2[1], p2[2] + 0.045), p3, 0.146 * sc, bark_dark, 9, r2=0.114 * sc)
    for k in range(4):
        ra = az + k * tau / 4.0
        scope.cylinder((0.34 * sc * cos(ra), 0.34 * sc * sin(ra), 0.01), (0.05 * sc * cos(ra), 0.05 * sc * sin(ra), 0.28 * sc), 0.024 * sc, bark_wash, 6, r2=0.070 * sc)

    tv, tf, tm = [], [], []
    last = p3
    n_boughs = 7 if detail >= 2 else 5
    for i in range(n_boughs):
        hf = (i + 0.5) / n_boughs
        a = az + 2.39996 * i + rng.uniform(-0.22, 0.22)
        joint = (last[0] + 0.10 * cos(a * 0.5), last[1] + 0.10 * sin(a * 0.5), p3[2] + sc * (0.18 + 2.55 * hf))
        scope.cylinder(last, joint, max(0.034, (0.110 - 0.068 * hf) * sc), bark_dark, 8, r2=max(0.026, (0.098 - 0.064 * hf) * sc))
        last = joint
        _grow_crooked_limb(
            tv, tf, tm, joint, a, rng.uniform(0.32, 0.82),
            sc * (2.38 - 0.72 * hf) * rng.uniform(0.88, 1.12),
            max(0.026, (0.074 - 0.030 * hf) * sc),
            depth=detail, rng=rng, wood_mat=wood_mat, twig_mat=twig_mat,
        )
    if tf:
        scope.mesh(tv, tf, tm)


def _rear_truss_cantilever_sign(root, galv_mat, alum_back, dark_clamp, sign_blue, sign_white):
    """High-craft SW-curb cantilever directional signboard showing 3D rear steel purlins, saddle collars & clamps (WJ_detail_03!)."""
    g = root.child((-14.65, 24.8, 0.15))
    g.box((0.0, 0.0, 0.025), (0.66, 0.66, 0.05), galv_mat)
    for k in range(8):
        ang = k * tau / 8.0
        ca, sa = cos(ang), sin(ang)
        g.beam((0.18 * ca, 0.18 * sa, 0.24), (0.28 * ca, 0.28 * sa, 0.05), 0.022, 0.09, galv_mat)
        g.cylinder((0.27 * ca, 0.27 * sa, 0.05), (0.27 * ca, 0.27 * sa, 0.09), 0.017, dark_clamp, 6)

    g.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 7.42), 0.192, galv_mat, 20, r2=0.155)
    g.cylinder((0.0, 0.0, 7.42), (0.0, 0.0, 7.48), 0.17, galv_mat, 18, r2=0.05)

    z_lo, z_hi = 5.38, 6.72
    for za in (z_lo, z_hi):
        g.cylinder((0.0, 0.0, za - 0.15), (0.0, 0.0, za + 0.15), 0.21, galv_mat, 20)
        for sy in (-0.23, 0.23):
            g.box((0.0, sy, za), (0.13, 0.08, 0.26), galv_mat)
        g.cylinder((-0.25, 0.0, za), (6.22, 0.0, za), 0.092, galv_mat, 16)
        g.cylinder((6.22, 0.0, za), (6.26, 0.0, za), 0.102, dark_clamp, 14)

    # Signboard centered at x = +4.15 (lx = -10.50), Z = 6.05:
    # BACK SIDE faces -Y (toward Main & Offset cameras!) with horizontal aluminum panel seams & 6 vertical C-channel ribs!
    bw, bh, zc = 4.16, 2.30, 6.05
    g.box((4.15, 0.135, zc), (bw, 0.024, bh), alum_back)
    g.box((4.15, 0.154, zc), (bw - 0.08, 0.016, bh - 0.08), sign_blue)
    # Perimeter frame + 3 horizontal aluminum sheet lap ribs on back
    for zs in (zc - 1.12, zc - 0.38, zc + 0.38, zc + 1.12):
        g.box((4.15, 0.118, zs), (bw + 0.02, 0.018, 0.030), dark_clamp)
    # 6 vertical galvanized C-channel stiffening purlins + U-bolt chord saddle clamps (exact WJ_detail_03 match!)
    for xr in (2.22, 2.99, 3.76, 4.54, 5.31, 6.08):
        g.box((xr, 0.086, zc), (0.068, 0.082, bh + 0.05), galv_mat)
        for za in (z_lo, z_hi):
            g.box((xr, 0.042, za), (0.145, 0.155, 0.165), dark_clamp)
    g.text_3d("阜通西大街", (4.15, 0.172, zc + 0.58), 0.34, sign_white, local_yaw=pi, max_width=2.8, depth=0.02)
    g.text_3d("北四环 / 望京桥", (4.15, 0.172, zc - 0.36), 0.28, sign_white, local_yaw=pi, max_width=3.2, depth=0.02)


def _ne_hongchang_signal_sign(root, galv_mat, sign_blue, sign_white, dark_mat, amber_emit, red_emit, green_dark):
    """High-craft NE-curb overhead traffic signal & '宏昌路 HONGCHANG Rd' T-junction signboard (WJ_04_axis top-right!)."""
    s = root.child((12.25, 17.5, 0.15))
    s.box((0.0, 0.0, 0.025), (0.64, 0.64, 0.05), galv_mat)
    s.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 7.35), 0.185, galv_mat, 18, r2=0.148)
    for za in (5.32, 6.68):
        s.cylinder((0.0, 0.0, za - 0.14), (0.0, 0.0, za + 0.14), 0.20, galv_mat, 16)
        s.cylinder((0.25, 0.0, za), (-6.45, 0.0, za), 0.088, galv_mat, 14)

    # Highway-blue signboard facing -Y (oncoming outbound NW traffic, local_yaw=0.0!)
    bw, bh, zc, xc = 3.74, 2.24, 5.95, -3.15
    s.box((xc, -0.115, zc), (bw + 0.07, 0.036, bh + 0.07), dark_mat)
    s.box((xc, -0.142, zc), (bw, 0.024, bh), sign_white)
    s.box((xc, -0.160, zc), (bw - 0.10, 0.016, bh - 0.10), sign_blue)

    for sx_off, sub_rd in ((-0.95, "(广顺北大街)"), (0.95, "(宏泰西街)")):
        s.text_3d("宏昌路", (xc + sx_off, -0.176, zc + 0.72), 0.31, sign_white, local_yaw=0.0, max_width=1.42, depth=0.020)
        s.text_3d("HONGCHANG Rd", (xc + sx_off, -0.176, zc + 0.41), 0.135, sign_white, local_yaw=0.0, max_width=1.52, depth=0.016)
        s.text_3d(sub_rd, (xc + sx_off, -0.176, zc + 0.12), 0.16, sign_white, local_yaw=0.0, max_width=1.52, depth=0.016)
    # T-junction schematic diagram + bottom "宏昌路口"
    s.box((xc, -0.174, zc - 0.24), (1.42, 0.016, 0.095), sign_white)
    s.box((xc, -0.174, zc - 0.40), (0.105, 0.016, 0.28), sign_white)
    s.text_3d("宏昌路口", (xc, -0.176, zc - 0.76), 0.24, sign_white, local_yaw=0.0, max_width=1.60, depth=0.020)

    # Visored 3-aspect LED traffic signal heads flanking the signboard on upper chord (WJ_04_axis top-right!)
    for xs in (-5.35, -0.95):
        s.box((xs, -0.18, 6.72), (0.36, 0.24, 0.96), dark_mat)
        for idx_l, (zl, lmat) in enumerate(((7.02, red_emit), (6.72, amber_emit), (6.42, green_dark))):
            s.cylinder((xs, -0.29, zl), (xs, -0.32, zl), 0.105, lmat, 14)
            # Hooded upper sun visor arc
            for v_i in range(2, 9):
                a0, a1 = v_i * pi / 10.0, (v_i + 1) * pi / 10.0
                rv = 0.118
                s.beam(
                    (xs + rv * cos(a0), -0.36, zl + rv * sin(a0)),
                    (xs + rv * cos(a1), -0.36, zl + rv * sin(a1)),
                    0.015, 0.12, dark_mat,
                )


def _distant_lane_arrow_sign(root, galv_mat, sign_blue, sign_white, dark_mat):
    """Distant overhead blue 3-arrow lane-direction sign gantry around ly=118 (WJ_04_axis depth cue)."""
    s = root.child((12.25, 118.0, 0.15))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.15), 0.165, galv_mat, 12, r2=0.13)
    for za in (5.45, 6.65):
        s.cylinder((0.0, 0.0, za), (-8.8, 0.0, za), 0.08, galv_mat, 10)
    s.box((-5.8, -0.09, 6.05), (3.4, 0.05, 1.65), dark_mat)
    s.box((-5.8, -0.13, 6.05), (3.3, 0.025, 1.55), sign_white)
    s.box((-5.8, -0.15, 6.05), (3.18, 0.02, 1.43), sign_blue)
    for dx, turn in ((-0.95, -0.32), (0.0, 0.0), (0.95, 0.32)):
        ax = -5.8 + dx
        s.box((ax, -0.17, 5.92), (0.11, 0.015, 0.78), sign_white)
        if abs(turn) > 0.01:
            s.beam((ax, -0.17, 6.26), (ax + turn, -0.17, 6.46), 0.10, 0.018, sign_white)
        else:
            s.box((ax, -0.17, 6.38), (0.24, 0.015, 0.18), sign_white)


def _bus_shelter(root, dark_steel, roof_glass, board_parch, map_sage, map_slate, photo_warm, bench_metal, ad_red, y_center):
    """High-craft Beijing transit bus shelter with realistic muted daytime transit schedule & editorial posters behind glass (WJ_04_facade!)."""
    b = root.child((-15.35, y_center, 0.15), pi * 0.5)  # Front faces +X toward street!
    span = 7.6
    b.box((0.0, 0.12, 2.86), (span, 1.72, 0.09), dark_steel)
    b.box((0.0, 0.08, 2.92), (span - 0.14, 1.62, 0.035), roof_glass)
    for sx in (-3.45, -1.15, 1.15, 3.45):
        b.cylinder((sx, 0.56, 0.0), (sx, 0.56, 2.84), 0.064, dark_steel, 12)
        b.beam((sx, 0.56, 2.78), (sx, -0.68, 2.84), 0.055, 0.065, dark_steel)

    # 3 daytime muted glass-covered Beijing transit route-map & editorial lightboxes (ZERO loud primary UI blocks!)
    posters = ((-2.30, board_parch, map_sage), (0.0, photo_warm, map_slate), (2.30, board_parch, map_slate))
    for idx_p, (bx, bg_mat, sub_mat) in enumerate(posters):
        b.box((bx, 0.56, 1.42), (1.88, 0.14, 2.02), dark_steel)
        b.box((bx, 0.482, 1.42), (1.70, 0.020, 1.82), bg_mat)
        # Subtle transit header band & route-grid columns / muted landscape band
        b.box((bx, 0.470, 2.16), (1.62, 0.008, 0.18), sub_mat)
        if idx_p != 1:
            for col_i in range(5):
                cx = bx - 0.60 + col_i * 0.30
                b.box((cx, 0.470, 1.36), (0.22, 0.006, 1.24), sub_mat if col_i % 2 == 0 else board_parch)
        else:
            b.box((bx, 0.470, 1.18), (1.58, 0.008, 0.92), sub_mat)
            b.box((bx, 0.468, 1.82), (1.12, 0.008, 0.24), board_parch)
        # Reflective front tempered glass cover pane catching winter street reflections!
        b.box((bx, 0.460, 1.42), (1.76, 0.012, 1.88), roof_glass)

    # Perforated stainless waiting bench + standalone Beijing bus-stop route totem flag at shelter head
    b.box((0.0, 0.18, 0.46), (3.8, 0.38, 0.05), bench_metal)
    for lx_leg in (-1.5, 0.0, 1.5):
        b.cylinder((lx_leg, 0.18, 0.0), (lx_leg, 0.18, 0.44), 0.036, dark_steel, 8)
    b.cylinder((4.25, -0.35, 0.0), (4.25, -0.35, 2.75), 0.042, bench_metal, 10)
    b.box((4.25, -0.35, 2.15), (0.06, 0.52, 1.15), board_parch)
    b.box((4.25, -0.35, 2.58), (0.07, 0.53, 0.26), ad_red)


def _dual_v_cctv_streetlamp(root, pole_mat, lamp_mat, dark_mat, cam_white, x, y, arm_dir=1.0, with_cctv=False):
    """Beijing arterial dual-height V-arm silver streetlamp + white spherical CCTV dome arm (WJ_04_facade & WJ_detail_03!)."""
    p = root.child((x, y, 0.15))
    p.box((0.0, 0.0, 0.025), (0.36, 0.36, 0.05), dark_mat)
    p.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 10.7), 0.135, pole_mat, 14, r2=0.072)
    # Long high road-side curved V-arm + shorter lower sidewalk-side V-arm (exact WJ_04_facade silhouette!)
    for side, z_root, reach, z_tip in ((arm_dir, 9.65, 2.35, 11.45), (-arm_dir, 9.15, 1.35, 10.25)):
        pts = (
            (0.0, 0.0, z_root),
            (side * 0.42 * reach, 0.0, z_root + 0.58 * (z_tip - z_root)),
            (side * reach, 0.0, z_tip),
        )
        for a, c in zip(pts, pts[1:]):
            p.cylinder(a, c, 0.044, pole_mat, 8, r2=0.032)
        p.box((side * (reach + 0.18), 0.0, z_tip + 0.02), (0.52, 0.22, 0.09), dark_mat)
        p.box((side * (reach + 0.18), 0.0, z_tip - 0.03), (0.42, 0.16, 0.022), lamp_mat)

    if with_cctv:
        # Mid-pole utility control cabinet & horizontal CCTV dome camera arm (prominent in WJ_detail_03!)
        p.box((0.0, -0.15, 2.45), (0.30, 0.20, 0.52), pole_mat)
        p.beam((0.0, 0.0, 4.52), (-arm_dir * 0.68, -0.15, 4.52), 0.036, 0.036, cam_white)
        p.cylinder((-arm_dir * 0.66, -0.15, 4.52), (-arm_dir * 0.66, -0.15, 4.35), 0.078, cam_white, 12)
        p.cylinder((-arm_dir * 0.66, -0.15, 4.35), (-arm_dir * 0.66, -0.15, 4.26), 0.068, dark_mat, 12, r2=0.022)


def build_env(ir, root):
    """Build rear-truss cantilever signboard, Hongchang signal gantry, shelters, V-arm CCTV lamps & Sophora rows."""
    galv = ir.mat("WJ_E_Galv", "#bcc2c8", kind="metal", rough=0.30, metal=0.72)
    alum_back = ir.mat("WJ_E_SignAlumBack", "#90979e", kind="metal", rough=0.38, metal=0.60)
    dark_clamp = ir.mat("WJ_E_DarkSteel", "#282d33", kind="metal", rough=0.44, metal=0.54)
    sign_blue = ir.mat("WJ_E_SignBlue", "#1953a2", kind="paint", rough=0.30)
    sign_white = ir.mat("WJ_E_SignWhite", "#f3f4f0", kind="paint", rough=0.32)
    roof_glass = ir.mat("WJ_E_BusGlass", "#4d6874", kind="glass", rough=0.08, metal=0.12)
    board_parch = ir.mat("WJ_E_BoardParch", "#cfc8b6", rough=0.58, emit=0.22)
    map_sage = ir.mat("WJ_E_MapSage", "#8c9684", rough=0.62, emit=0.16)
    map_slate = ir.mat("WJ_E_MapSlate", "#6d7882", rough=0.60, emit=0.15)
    photo_warm = ir.mat("WJ_E_PhotoWarm", "#9e7c64", rough=0.58, emit=0.20)
    ad_red = ir.mat("WJ_E_AdRed", "#8c3030", kind="paint", rough=0.40)
    lamp_emit = ir.mat("WJ_E_Lamp", "#f7efd8", rough=0.22, emit=0.95)
    amber_emit = ir.mat("WJ_E_Amber", "#ffaa1d", rough=0.20, emit=1.55)
    red_emit = ir.mat("WJ_E_RedSig", "#e02424", rough=0.22, emit=1.15)
    green_dark = ir.mat("WJ_E_GreenOff", "#163524", rough=0.45)

    bark_dark = ir.mat("WJ_E_Bark", "#554c42", rough=0.90)
    bark_wash = ir.mat("WJ_E_BarkWash", "#dfdcd1", rough=0.86)
    red_band = ir.mat("WJ_E_WashBand", "#9c382f", rough=0.78)
    wood_mat = ir.mat("WJ_E_Wood", "#655a4d", rough=0.86)
    twig_mat = ir.mat("WJ_E_Twig", "#494138", rough=0.85)
    soil = ir.mat("WJ_E_Soil", "#433b31", rough=0.94)
    kerb = ir.mat("WJ_E_Kerb", "#8d8b84", rough=0.78)

    # 1. Signature SW-curb rear-truss cantilever signboard at (-14.65, 24.8)
    _rear_truss_cantilever_sign(root, galv, alum_back, dark_clamp, sign_blue, sign_white)

    # 2. NE-curb '宏昌路 HONGCHANG Rd' T-junction signal gantry + distant lane-arrow sign (WJ_04_axis!)
    _ne_hongchang_signal_sign(root, galv, sign_blue, sign_white, dark_clamp, amber_emit, red_emit, green_dark)
    _distant_lane_arrow_sign(root, galv, sign_blue, sign_white, dark_clamp)

    # 3. SW daytime-muted glass-covered transit bus shelters (bottom-left of WJ_04_facade & left of WJ_04_axis)
    _bus_shelter(root, dark_clamp, roof_glass, board_parch, map_sage, map_slate, photo_warm, galv, ad_red, 2.5)
    _bus_shelter(root, dark_clamp, roof_glass, board_parch, map_sage, map_slate, photo_warm, galv, ad_red, -9.5)

    # 4. Dual-height V-arm streetlamps + hero CCTV dome pole at (-14.55, 18.2) (WJ_04_facade & WJ_detail_03!)
    _dual_v_cctv_streetlamp(root, galv, lamp_emit, dark_clamp, sign_white, -14.55, 18.2, arm_dir=1.0, with_cctv=True)
    for yl in (-22.0, 58.0, 98.0, 138.0, 178.0):
        _dual_v_cctv_streetlamp(root, galv, lamp_emit, dark_clamp, sign_white, -14.55, yl, arm_dir=1.0, with_cctv=(yl == 58.0))
    for yr in (-12.0, 34.0, 76.0, 118.0, 160.0):
        _dual_v_cctv_streetlamp(root, galv, lamp_emit, dark_clamp, sign_white, 12.35, yr, arm_dir=-1.0, with_cctv=False)

    # 5. Taller multi-joint crooked whitewashed winter Sophora street tree rows (Z_top=11..13m rising 2.5-4m above 2F podium parapet per WJ_04_facade & WJ_detail_03!)
    sw_trees = (-25.0, -16.0, 8.8, 14.8, 21.2, 28.0, 35.2, 42.5, 50.0, 57.5, 65.5, 74.5, 84.5, 96.0, 110.0, 126.0)
    for idx, ty in enumerate(sw_trees):
        det = 2 if -18.0 <= ty <= 66.0 else 1
        sc = 1.32 if 6.0 <= ty <= 66.0 else 1.18
        _whitewashed_sophora(
            root.child((-15.45, ty, 0.15)),
            Random(90410 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_clamp,
            scale=sc, with_pit=True, detail=det,
        )
    for idx, ty in enumerate(range(68, 142, 10)):
        tx = -23.5 - (idx % 2) * 3.2
        _whitewashed_sophora(
            root.child((tx, float(ty), 0.15)),
            Random(90520 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_clamp,
            scale=1.28, with_pit=False, detail=(2 if ty <= 88 else 1),
        )
    ne_trees = (-18.0, -4.0, 9.5, 25.0, 40.0, 56.0, 74.0, 94.0, 116.0, 140.0)
    for idx, ty in enumerate(ne_trees):
        _whitewashed_sophora(
            root.child((12.85, ty, 0.15)),
            Random(90460 + idx),
            bark_dark, bark_wash, red_band, wood_mat, twig_mat, soil, kerb, dark_clamp,
            scale=1.24, with_pit=True, detail=(2 if -6.0 <= ty <= 42.0 else 1),
        )


# ==============================================================================
# 2. GTA / zgc-GRADE PARALLEL-PARKED FLEET, BEIJING ELECTRIC BUS & PEDESTRIANS
# ==============================================================================

def _traffic_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("pearl_white", "#efeee8", 0.18, 0.16, "paint"),
        ("espresso", "#33241e", 0.18, 0.38, "paint"),
        ("gunmetal", "#4c545e", 0.17, 0.56, "paint"),
        ("obsidian", "#181c21", 0.16, 0.44, "paint"),
        ("silver", "#c5cacf", 0.20, 0.54, "paint"),
        ("bus_lime", "#6fb92c", 0.20, 0.16, "paint"),
        ("bus_white", "#efefe9", 0.24, 0.10, "paint"),
        ("bus_pole", "#e5b822", 0.28, 0.24, "paint"),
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
        ("plate_ev", "#2da44e", 0.30, 0.14, "paint"),
        ("plate_white", "#f2f2ee", 0.42, 0.04, "plain"),
        ("seat", "#262c33", 0.66, 0.03, "plain"),
        ("dash", "#1b2026", 0.52, 0.05, "plain"),
        ("skin", "#c68f6e", 0.63, 0.0, "plain"),
        ("coat_dark", "#232932", 0.79, 0.0, "plain"),
        ("coat_teal", "#346970", 0.75, 0.0, "plain"),
        ("coat_camel", "#9e7d5b", 0.75, 0.0, "plain"),
        ("scarf", "#cfc9bc", 0.81, 0.0, "plain"),
        ("denim", "#344254", 0.81, 0.0, "plain"),
        ("hair", "#221d1b", 0.58, 0.0, "plain"),
    ):
        p[name] = ir.mat("WJ_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WJ_T_glass", "#20343e", kind="glass", rough=0.08, metal=0.10)
    p["bus_glass"] = ir.mat("WJ_T_busglass", "#16242b", kind="glass", rough=0.07, metal=0.14)
    p["bus_led"] = ir.mat("WJ_T_busled", "#ff961e", rough=0.20, emit=1.65)
    p["bus_interior_led"] = ir.mat("WJ_T_businled", "#f5eedc", rough=0.25, emit=1.15)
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
    cut = r + 0.034
    knots = [front, front + 0.06, front + 0.16, rear - 0.16, rear - 0.06, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 20.0) for j in range(21))
        knots.extend((y - cut - 0.016, y + cut + 0.016))
    stations = sorted(y for y in knots if front - 1e-4 <= y <= rear + 1e-4)
    inset = 0.24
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


def _license_plate(b, m, y_pos, z_pos, facing_front=True, ev=False):
    sgn = -1.0 if facing_front else 1.0
    b.box((0.0, y_pos, z_pos), (0.44, 0.022, 0.135), m["liner"])
    b.box((0.0, y_pos + sgn * 0.010, z_pos), (0.43, 0.012, 0.130), m["plate_ev" if ev else "plate_blue"])
    txt_m = m["liner" if ev else "plate_white"]
    for k, dx in enumerate((-0.15, -0.09, -0.02, 0.04, 0.10, 0.155)):
        b.box((dx, y_pos + sgn * 0.017, z_pos), (0.032 if k > 0 else 0.040, 0.006, 0.070), txt_m)


def _smooth_auto(b, m, paint, *, kind="sedan", ev=False):
    """GTA/zgc smooth-lofted sedan, fastback coupe-crossover/hatchback, SUV, or GL8 MPV (zero D-pillar glass bulge or white block lamps!)."""
    if kind == "mpv":
        w, half, r_w, z_sill, z_belt, z_top = 0.92, 2.46, 0.33, 0.19, 0.98, 1.77
        axles, hood_y, rear_belt, rear_roof, f_drop = (-1.46, 1.44), -1.60, half - 0.12, half - 0.46, 0.30
    elif kind == "suv":
        w, half, r_w, z_sill, z_belt, z_top = 0.94, 2.34, 0.36, 0.21, 0.97, 1.68
        axles, hood_y, rear_belt, rear_roof, f_drop = (-1.38, 1.35), -1.18, half - 0.14, half - 0.78, 0.28
    elif kind == "crossover":
        # Sleek low-slung fastback coupe-crossover / BMW hatchback (WJ_04_facade & WJ_detail_03 foreground heroes!)
        w, half, r_w, z_sill, z_belt, z_top = 0.93, 2.22, 0.342, 0.165, 0.87, 1.465
        axles, hood_y, rear_belt, rear_roof, f_drop = (-1.34, 1.30), -1.14, half - 0.16, half - 0.94, 0.30
    else:
        w, half, r_w, z_sill, z_belt, z_top = 0.91, 2.34, 0.328, 0.155, 0.855, 1.445
        axles, hood_y, rear_belt, rear_roof, f_drop = (-1.38, 1.35), -1.18, 1.84, 0.92, 0.26

    arch_m = m["plastic_trim"] if kind in ("suv", "crossover") else paint
    _skirt(b, m, paint, arch_m, (-half, half), w, axles, r_w, z_belt, z_sill=z_sill, front_drop=f_drop)
    # Deeply downward-sloping front hood & rounded nose (z_tip = 0.56..0.61m — zero vertical front cliff!)
    z_nose = 0.55 if kind in ("sedan", "crossover") else 0.62
    _shell(
        b,
        paint,
        (
            (z_sill + 0.18, w - 0.04, -half + 0.03, half - 0.02, 0.30),
            (z_nose, w - 0.015, -half, half + 0.01, 0.29),
            (z_nose + 0.13, w - 0.032, -half + 0.22, half - 0.03, 0.26),
            (z_belt - 0.04, w - 0.054, -half + 0.64, half - 0.06, 0.22),
            (z_belt + 0.062, w - 0.074, hood_y, rear_belt + 0.03, 0.18),
        ),
        corners=6,
    )
    for sy in (-0.10, 0.80):
        for sx in (-0.36, 0.36):
            b.box((sx, sy, z_belt + 0.10), (0.39, 0.12, 0.36), m["seat"])
            b.box((sx, sy + 0.02, z_belt + 0.32), (0.20, 0.07, 0.12), m["liner"])
    b.box((0.0, hood_y + 0.28, z_belt + 0.02), (1.40, 0.34, 0.19), m["dash"])

    w_top = -0.36 if kind != "mpv" else -0.88
    z_g0, z_g1, z_g2 = z_belt + 0.060, z_top - 0.18, z_top - 0.058
    t_mid = (z_g1 - z_g0) / max(0.08, z_g2 - z_g0)
    # Strictly linear-inset rear glass coordinate so dark glass NEVER bulges behind the straight painted C/D-pillar!
    rear_mid = rear_belt + t_mid * (rear_roof - rear_belt) - 0.035
    front_mid = (hood_y - 0.02) + t_mid * (w_top - (hood_y - 0.02)) + 0.025
    _shell(
        b,
        m["glass"],
        (
            (z_g0, w - 0.084, hood_y - 0.02, rear_belt - 0.01, 0.16),
            (z_g1, w - 0.138, front_mid, rear_mid, 0.17),
            (z_g2, w - 0.184, w_top, rear_roof - 0.01, 0.16),
        ),
        corners=6,
    )
    _shell(
        b,
        paint,
        (
            (z_top - 0.074, w - 0.168, w_top - 0.03, rear_roof + 0.04, 0.16),
            (z_top - 0.024, w - 0.198, w_top + 0.04, rear_roof - 0.03, 0.15),
            (z_top, w - 0.295, w_top + 0.16, rear_roof - 0.14, 0.11),
        ),
        corners=6,
    )
    for d in (-1, 1):
        wb, wt = d * (w - 0.076), d * (w - 0.174)
        b.beam((wb, hood_y + 0.02, z_belt + 0.064), (wt, w_top - 0.02, z_top - 0.054), 0.075, 0.085, paint)
        b.beam((wb, 0.26, z_belt + 0.060), (wt, 0.24, z_top - 0.056), 0.105, 0.068, m["liner"])
        b.beam((wb, rear_belt - 0.02, z_belt + 0.064), (wt, rear_roof + 0.01, z_top - 0.052), 0.175, 0.155, paint)
        b.beam((wt, w_top - 0.01, z_top - 0.056), (wt, rear_roof + 0.01, z_top - 0.056), 0.054, 0.062, paint)
        b.beam((wb, hood_y + 0.04, z_belt + 0.066), (wb, rear_belt - 0.03, z_belt + 0.066), 0.020, 0.018, m["chrome"])
        for yh in (0.12, 0.96):
            b.box((d * w, yh, z_belt - 0.08), (0.020, 0.15, 0.026), m["chrome" if not ev else "liner"])
        b.beam((d * (w - 0.045), hood_y + 0.22, z_belt + 0.08), (d * (w + 0.105), hood_y + 0.24, z_belt + 0.16), 0.046, 0.044, m["liner"])
        b.cylinder((d * (w - 0.015), hood_y + 0.22, z_belt + 0.17), (d * (w + 0.155), hood_y + 0.20, z_belt + 0.176), 0.054, paint, 10, r2=0.044)
        # Recessed dark multi-chamber projector headlamp housing + slim crystal LED DRL brow (ZERO chunky white blocks!)
        zl_f = z_nose + 0.035
        b.beam((d * 0.44, -half + 0.035, zl_f), (d * (w - 0.085), -half + 0.22, zl_f + 0.055), 0.085, 0.095, m["liner"])
        b.beam((d * 0.45, -half + 0.022, zl_f + 0.028), (d * (w - 0.09), -half + 0.21, zl_f + 0.072), 0.055, 0.024, m["headlamp"])
        b.cylinder((d * 0.58, -half + 0.085, zl_f + 0.012), (d * 0.58, -half + 0.045, zl_f + 0.012), 0.028, m["headlamp"], 10)
        b.beam((d * 0.44, -half + 0.016, zl_f + 0.006), (d * (w - 0.085), -half + 0.205, zl_f + 0.055), 0.055, 0.088, m["glass"])
        # Horizontal wrap-around ruby LED tail-lamps
        b.beam((d * 0.32, half - 0.04, z_belt - 0.05), (d * (w - 0.13), half - 0.09, z_belt - 0.02), 0.070, 0.105, m["taillamp"])
        b.beam((d * (w - 0.12), half - 0.09, z_belt - 0.02), (d * (w - 0.04), half - 0.28, z_belt), 0.060, 0.095, m["taillamp"])
    if not ev:
        zg = z_nose - 0.02
        if kind == "crossover":
            # Twin BMW kidney grille chrome surrounds + vertical slats (foreground brown BMW!)
            for sx in (-0.21, 0.21):
                b.box((sx, -half - 0.005, zg), (0.34, 0.036, 0.16), m["chrome"])
                b.box((sx, -half - 0.012, zg), (0.30, 0.028, 0.13), m["liner"])
        else:
            b.box((0.0, -half + 0.01, zg + 0.02), (0.84, 0.055, 0.19), m["liner"])
            for gz in (-0.045, 0.0, 0.045):
                b.box((0.0, -half - 0.018, zg + 0.02 + gz), (0.78, 0.014, 0.016), m["chrome"])
        b.box((0.0, -half + 0.01, 0.33), (1.02, 0.045, 0.10), m["liner"])
    else:
        # Aero EV continuous slim LED front lightbar & lower sport intake (gunmetal HiPhi/NIO crossover!)
        b.box((0.0, -half - 0.008, z_nose + 0.055), (0.86, 0.016, 0.020), m["headlamp"])
        b.box((0.0, -half + 0.01, 0.34), (1.04, 0.048, 0.11), m["liner"])
    _license_plate(b, m, -half - 0.020, 0.38, facing_front=True, ev=ev)
    _license_plate(b, m, half - 0.012, 0.70, facing_front=False, ev=ev)


def _beijing_electric_bus(b, m):
    """High-craft Beijing Foton AUV 12m lime-green/white/black electric transit bus (WJ_04_axis right foreground hero!)."""
    w, half, r_w = 1.25, 5.85, 0.495
    axles = (-3.25, 2.95)
    cut = r_w + 0.055

    # Closed dark underbody & upper wheelhouse tubs (min_z >= 0.24!)
    b.box((0.0, 0.0, 0.68), (2.06, 11.3, 0.88), m["liner"])
    for y_ax in axles:
        b.box((0.0, y_ax, 0.68), (2.38, 2.0 * cut + 0.08, 0.88), m["liner"])

    # 28-seg heavy commercial bus tyres (grounded at Z=0.000!) + deep dished bus alloy/steel hubs
    _wheels(b, m, axles, w, r_w, width=0.28)

    for side in (-1, 1):
        knots = sorted(
            [-half + 0.18, axles[0] - cut - 0.04, axles[0] + cut + 0.04, axles[1] - cut - 0.04, axles[1] + cut + 0.04, half - 0.18]
            + [ya + cut * cos(pi * j / 20.0) for ya in axles for j in range(21)]
        )
        verts, faces = [], []
        for idx, yy in enumerate(knots):
            d_ax = min(abs(yy - ya) for ya in axles)
            z_arch = (r_w - 0.004 + sqrt(max(0.0, cut * cut - d_ax * d_ax))) if d_ax <= cut + 1e-4 else 0.26
            verts.extend((
                (side * (w - 0.24), yy, z_arch),
                (side * (w - 0.015), yy, z_arch + 0.012),
                (side * w, yy, z_arch + 0.04),
                (side * w, yy, 1.18),
            ))
            if idx:
                for j in range(3):
                    k = (idx - 1) * 4 + j
                    f = (k, k + 4, k + 5, k + 1)
                    faces.append(f if side > 0 else f[::-1])
        b.mesh(verts, faces, m["bus_lime"], smooth=True)
        for axle in axles:
            edge = [(side * (w - 0.008), axle + cut * cos(j * pi / 20.0), r_w - 0.004 + cut * sin(j * pi / 20.0)) for j in range(21)]
            for a, c in zip(edge, edge[1:]):
                b.cylinder(a, c, 0.016, m["rubber"], 6)

        # Signature diagonal white side livery flash + rear-quarter black cooling louver grilles (WJ_04_axis!)
        p0, p1, p2, p3 = (
            (side * (w + 0.005), -2.55, 0.28),
            (side * (w + 0.005), 0.95, 0.28),
            (side * (w + 0.005), 2.08, 1.17),
            (side * (w + 0.005), -1.48, 1.17),
        )
        b.quad(*( (p0, p1, p2, p3) if side > 0 else (p1, p0, p3, p2) ), m["bus_white"])
        # Black rear-quarter side cooling grilles, lower battery louvers & 5 silver horizontal trim stripes on upper black glass band (WJ_04_axis right edge!)
        b.box((side * (w - 0.002), half - 1.38, 1.38), (0.022, 2.05, 0.42), m["liner"])
        for lv in range(7):
            b.box((side * (w + 0.008), half - 1.38, 1.21 + lv * 0.056), (0.014, 1.98, 0.024), m["alloy"])
            b.box((side * (w + 0.008), half - 0.86, 0.38 + lv * 0.088), (0.016, 0.94, 0.036), m["liner"])
        for st_i in range(5):
            b.box((side * (w - 0.014), half - 1.15, 1.88 + st_i * 0.072), (0.014, 1.65, 0.022), m["silver"])

    # Smooth rounded lower front & rear bumpers + rear lime-green engine tailgate with recessed louver grille
    _shell(
        b,
        m["bus_lime"],
        (
            (0.26, w - 0.03, -half + 0.04, half - 0.03, 0.22),
            (0.72, w - 0.005, -half, half, 0.22),
            (1.18, w - 0.008, -half + 0.02, half - 0.01, 0.20),
        ),
        corners=6,
    )
    b.box((0.0, half - 0.01, 0.78), (1.76, 0.04, 0.64), m["liner"])
    for lv in range(9):
        b.box((0.0, half + 0.012, 0.48 + lv * 0.072), (1.68, 0.016, 0.028), m["bus_lime"])

    # 3D interior passenger deck, 24 blue transit seats, yellow vertical grab poles & glowing LED ceiling strips!
    b.box((0.0, 0.0, 1.12), (2.28, 11.1, 0.10), m["dash"])
    for sy in (-4.0, -3.1, -2.2, -1.3, 0.5, 1.4, 2.3, 3.2, 4.1, 4.9):
        for sx in (-0.82, 0.82):
            b.box((sx, sy, 1.42), (0.52, 0.42, 0.10), m["plate_blue"])
            b.beam((sx, sy + 0.16, 1.45), (sx, sy + 0.22, 1.92), 0.48, 0.08, m["plate_blue"])
    for py in (-3.6, -1.8, 0.2, 2.0, 3.8):
        for px in (-0.46, 0.46):
            b.cylinder((px, py, 1.16), (px, py, 2.74), 0.018, m["bus_pole"], 6)
    for sx in (-0.52, 0.52):
        b.box((sx, 0.0, 2.76), (0.12, 9.4, 0.03), m["bus_interior_led"])

    # Continuous flush gloss-black & dark-tinted panoramic window ribbon (Z=1.18..2.76m) + rounded lime roof cap!
    _shell(
        b,
        m["bus_glass"],
        (
            (1.18, w - 0.008, -half + 0.02, half - 0.02, 0.20),
            (2.42, w - 0.022, -half + 0.06, half - 0.04, 0.20),
            (2.76, w - 0.045, -half + 0.12, half - 0.07, 0.21),
        ),
        corners=6,
    )
    _shell(
        b,
        m["bus_lime"],
        (
            (2.75, w - 0.040, -half + 0.11, half - 0.06, 0.21),
            (2.98, w - 0.085, -half + 0.18, half - 0.12, 0.22),
            (3.12, w - 0.185, -half + 0.30, half - 0.22, 0.20),
        ),
        corners=6,
    )
    # Rounded white rooftop battery/HVAC shroud
    _shell(
        b,
        m["bus_white"],
        (
            (3.10, 0.86, -2.6, 3.2, 0.24),
            (3.26, 0.80, -2.4, 3.0, 0.22),
            (3.32, 0.66, -2.1, 2.7, 0.18),
        ),
        corners=5,
    )

    # Flush gloss-black window mullions, wide gloss-black rear bonded-glass perimeter bezel, 4-lamp LED tail clusters & high brake bar!
    b.box((0.0, half - 0.035, 2.02), (2.26, 0.04, 0.14), m["liner"])
    b.box((0.0, half - 0.055, 2.82), (2.18, 0.04, 0.12), m["liner"])
    b.box((0.0, half - 0.038, 2.83), (0.76, 0.025, 0.045), m["taillamp"])
    for side in (-1, 1):
        for i in range(8):
            yp = -half + 0.55 + i * 1.48
            b.beam((side * (w - 0.012), yp, 1.18), (side * (w - 0.046), yp, 2.76), 0.035, 0.095, m["liner"])
        b.beam((side * (w - 0.06), half - 0.10, 1.18), (side * (w - 0.10), half - 0.14, 2.82), 0.18, 0.18, m["bus_lime"])
        b.beam((side * (w - 0.22), half - 0.04, 1.20), (side * (w - 0.25), half - 0.08, 2.82), 0.18, 0.05, m["liner"])
        # Recessed 4-lamp circular/oval LED rear tail cluster in dark bezel (eliminating flat orange slab!)
        b.box((side * (w - 0.16), half - 0.006, 0.88), (0.17, 0.042, 0.62), m["liner"])
        for lz, lcol in ((1.10, "taillamp"), (0.97, "amber"), (0.84, "taillamp"), (0.71, "headlamp")):
            b.cylinder((side * (w - 0.16), half - 0.002, lz), (side * (w - 0.16), half + 0.022, lz), 0.048, m[lcol], 12)
        b.box((side * 0.94, -half + 0.01, 0.74), (0.30, 0.06, 0.22), m["headlamp"])
        # Bus horn-style cantilevered front wing mirrors
        b.beam((side * (w - 0.10), -half + 0.16, 2.55), (side * (w + 0.22), -half - 0.22, 2.35), 0.04, 0.04, m["liner"])
        b.box((side * (w + 0.23), -half - 0.24, 2.12), (0.10, 0.14, 0.38), m["liner"])

    # Glowing amber LED route matrix ("538") inside upper rear glass & green EV plate
    b.box((0.0, half - 0.12, 2.56), (0.96, 0.08, 0.26), m["liner"])
    b.text_3d("538 望京", (0.0, half - 0.07, 2.55), 0.15, m["bus_led"], local_yaw=pi, max_width=0.86, depth=0.015)
    _license_plate(b, m, -half - 0.018, 0.42, facing_front=True, ev=True)
    _license_plate(b, m, half + 0.012, 0.40, facing_front=False, ev=True)


def _winter_commuter(b, m, index, scale, coat_key):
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
        sh = (d * 0.182, -0.02, 1.355)
        el = (d * 0.232, 0.03 if d == lead else -0.07, 1.10)
        hd = (d * 0.238, -0.05 if d == lead else -0.15, 0.85)
        link(sh, el, 0.084, 0.060, coat)
        link(el, hd, 0.058, 0.038, coat)
        link(hd, (hd[0], hd[1] - 0.02, hd[2] - 0.07), 0.036, 0.028, m["skin"])

    shell(coat, ((0.75, 0.205, -0.135, 0.135, 0.085), (0.92, 0.185, -0.138, 0.122, 0.078), (1.19, 0.195, -0.170, 0.122, 0.096), (1.35, 0.222, -0.165, 0.102, 0.094), (1.41, 0.165, -0.118, 0.078, 0.080)))
    shell(m["scarf"], ((1.37, 0.118, -0.115, 0.092, 0.062), (1.45, 0.092, -0.102, 0.072, 0.052)))
    link((0.0, -0.03, 1.42), (0.0, -0.05, 1.54), 0.056, 0.058, m["skin"])
    shell(m["skin"], ((1.48, 0.052, -0.155, -0.018, 0.042), (1.55, 0.088, -0.170, 0.038, 0.068), (1.64, 0.084, -0.160, 0.036, 0.072), (1.68, 0.056, -0.132, 0.006, 0.048)))
    shell(m["hair"], ((1.59, 0.094, -0.060, 0.054, 0.042), (1.65, 0.098, -0.174, 0.052, 0.074), (1.71, 0.082, -0.140, 0.024, 0.072)))


def build_traffic(ir, root):
    """Place continuous curbside parallel-parked fleet (WJ_04_facade & WJ_detail_03) + NE Beijing electric bus (WJ_04_axis)."""
    m = _traffic_palette(ir)

    # 1. Bumper-to-bumper curbside & apron-parked fleet along SW Koreatown frontage (yaw = 0.0 -> nose facing -Y SE!)
    _smooth_auto(root.child((-8.50, 7.0, 0.0), 0.06), m, m["espresso"], kind="crossover")
    _smooth_auto(root.child((-12.50, 9.5, 0.02), 0.02), m, m["pearl_white"], kind="sedan")
    _smooth_auto(root.child((-11.35, 13.5, 0.0), 0.0), m, m["pearl_white"], kind="suv")
    _smooth_auto(root.child((-9.05, 16.4, 0.0), -0.04), m, m["gunmetal"], kind="crossover", ev=True)
    _smooth_auto(root.child((-10.25, 22.5, 0.0), 0.0), m, m["pearl_white"], kind="suv")
    _smooth_auto(root.child((-10.35, 28.8, 0.0), 0.0), m, m["pearl_white"], kind="sedan", ev=True)
    _smooth_auto(root.child((-10.40, 35.6, 0.0), 0.0), m, m["pearl_white"], kind="mpv")
    _smooth_auto(root.child((-10.40, 42.4, 0.0), 0.0), m, m["pearl_white"], kind="sedan")
    _smooth_auto(root.child((-10.45, 49.4, 0.0), 0.0), m, m["obsidian"], kind="suv")
    _smooth_auto(root.child((-10.45, 56.6, 0.0), 0.0), m, m["silver"], kind="sedan")
    _smooth_auto(root.child((-10.45, 64.0, 0.0), 0.0), m, m["pearl_white"], kind="suv")
    _smooth_auto(root.child((-10.45, 72.5, 0.0), 0.0), m, m["silver"], kind="sedan")

    # 2. NE-side outbound traffic (WJ_04_axis: diagonal lime-white Beijing electric bus + white VW Golf hatchback)
    _beijing_electric_bus(root.child((6.45, 10.5, 0.0), pi), m)
    _smooth_auto(root.child((2.15, 25.5, 0.0), pi), m, m["pearl_white"], kind="crossover")
    _smooth_auto(root.child((-0.15, 68.0, 0.0), pi), m, m["obsidian"], kind="sedan")

    # 3. Articulated winter bus-stop & Koreatown sidewalk commuters (Z = 0.15)
    for idx, (px, py, pyaw, pcoat) in enumerate((
        (-15.05, -1.8, 1.48, "coat_teal"),
        (-17.4, 19.8, 0.18, "coat_dark"),
        (-17.9, 27.5, 3.02, "coat_camel"),
        (-17.6, 36.5, 0.10, "coat_dark"),
    )):
        _winter_commuter(root.child((px, py, 0.15), pyaw), m, idx, 0.99, pcoat)
