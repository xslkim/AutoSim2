"""Futong East Ave & Zaha Hadid Wangjing SOHO Streamlined Three Pebble Towers (C06 wj-soho) Wave-2 GTA Landmarks.

Authored in the rotated local metric frame:
  origin = (1788.0, 9372.6, 0.0), rotation_deg = 22.37
  +Y = 337.63 deg NNW up Futong East Ave, -Y = 157.63 deg SSE down WJ_01_axis,
  -X = 247.63 deg WSW into Wangjing SOHO forecourt & 3 pebble towers,
  +X = 67.63 deg ENE across Futong East Ave.

SAFE LOCAL & WORLD BOUNDS (bounds_xy_m = [1000, 9000, 2000, 10000]):
  Every vertex is kept strictly inside lx in [-208.0, +104.0], ly in [-180.0, +170.0]
  (inside @lead's [-214.0, +110.0] x [-184.0, +174.0] safe box).

Wave-2 GTA / zgc / R72 1080p64 Multi-Angle Architectural Upgrades (WJ_01 + SV30 + step_41/43/45 + ref_01..04):
1. Zaha Hadid's Three Streamlined Pebble Towers (T3: 96-seg x 36 ribbons; T2: 96-seg x 25 ribbons
   with inflected S-curve prow nose & 5F dark mechanical louver band; T1: 72-seg x 20 ribbons):
   - Variable-height satin-white aluminum spandrel ribbons (#eef1f5, rough=0.23, thicker at sunlit
     prow noses & tapering along flanks) with 0.46 m overhanging silver-grey soffits and 10 mm dark
     vertical open-joint aluminum cassette seams every ~2.2 m (WJ_detail_01 & ref_02/03).
   - Per-pane 6-tone cold-bent Low-E IGU shimmer (#1e3140..#496980) with dark vertical mullions,
     backed by 2.8 m deep 3D floor/ceiling ring slabs, brushed champagne-silver cylindrical columns/cores
     (ref_04), warm office LED ceiling light strips (emit=1.25) on lower/mid floors & partial blinds.
   - Curved non-mirrored 3D '望京 SOHO' channel letters wrapped around T3's upper dome forehead PLUS
     freestanding ~2.3 m tall sculptural white 3D '望京 SOHO' plaza letters along the SE plaza lawn
     facing Futong East Ave (visible in Offset per SV30, step_43_se2 & ref_03!).
2. Foreground Rounded 3-Story Commercial Pavilion (P2) & Outward-Tilted Frosted-Glass Sunken-Plaza Canopy:
   - P2: 84-seg curved white aluminum cassette-seamed ribbon tiers, 6-tone transmissive curved glass
     storefronts & 4.6 m deep warm-lit restaurant/cafe interiors (emit=2.15 curved coves, globe pendants,
     tables/chairs & 3F 'SOHO' channel sign per ref_01 & WJ_detail_01).
   - Left Frosted-Glass Canopy: Rounded-bullnose outward-tilted milky frosted structural-glass monolith
     with butt-glazed silicone seams & stainless spider fittings softly revealing internal diagonal
     steel diagrid X-struts & sunken-plaza stairs.
3. Full 4-Sided Wangjing CBD & SSW Context (ZERO left empty concrete desert!):
   - Cantilevered overhanging-roof glass commercial building (SV30 & step_43_se2 left!) + 4-sided
     3D-windowed SSW/WSW Wangjing residential & office towers, plus 4-sided ENE 14F dark-espresso
     stepped apartment slabs, lit 1F stone retail corner & blue-silver CBD curtain-wall towers.
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.74, metal=0.0, emit=0.0):
        return ir.mat(
            f"WJSOHO_GTA_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Signature Zaha Hadid Satin-White Aluminum Cassette Ribbons & Open-Joint Seams
        "alu_rib_0": make("alu_rib_0", "#f1f4f8", "paint", rough=0.22, metal=0.16),
        "alu_rib_1": make("alu_rib_1", "#e8edf3", "paint", rough=0.24, metal=0.17),
        "alu_rib_2": make("alu_rib_2", "#e2e7ef", "paint", rough=0.26, metal=0.18),
        "alu_seam": make("alu_seam", "#2b323b", "metal", rough=0.48, metal=0.36),
        "alu_soffit": make("alu_soffit", "#97a1ac", "metal", rough=0.35, metal=0.34),
        "alu_coping": make("alu_coping", "#cdd4dc", "metal", rough=0.29, metal=0.52),
        "mullion_dark": make("mullion_dark", "#1c232b", "metal", rough=0.38, metal=0.54),
        "louver_mech": make("louver_mech", "#171d24", "metal", rough=0.50, metal=0.42),
        "sign_crown": make("sign_crown", "#1b222a", "metal", rough=0.32, metal=0.48),
        "plaza_letter": make("plaza_letter", "#f5f6f8", "paint", rough=0.24, metal=0.08),
        "champagne_core": make("champagne_core", "#b8afa0", "metal", rough=0.30, metal=0.62),
        # Outward-Tilted Milky Frosted Structural-Glass Sunken-Plaza Canopy
        "glass_frosted": make("glass_frosted", "#c6d1cf", "glass", rough=0.19, metal=0.05),
        "glass_diffuser": make("glass_diffuser", "#d2dcd9", "glass", rough=0.21, metal=0.04),
        "truss_subtle": make("truss_subtle", "#535d62", "metal", rough=0.46, metal=0.32),
        "spider_steel": make("spider_steel", "#c2c8ce", "metal", rough=0.26, metal=0.78),
        "baffle_milky": make("baffle_milky", "#9aa5a3", rough=0.64),
        # Occupied Office & Warm P2 Restaurant Interiors (ref_01 & ref_04!)
        "interior_dark": make("interior_dark", "#141920", rough=0.84),
        "interior_slab": make("interior_slab", "#464b52", rough=0.70),
        "travertine_wall": make("travertine_wall", "#cabaa0", rough=0.64, emit=0.28),
        "office_led": make("office_led", "#f5ead2", rough=0.28, emit=1.25),
        "office_blind": make("office_blind", "#aeb7bf", rough=0.72, emit=0.06),
        "cafe_cove": make("cafe_cove", "#fff0cf", rough=0.20, emit=2.48),
        "cafe_globe": make("cafe_globe", "#ffe3ac", rough=0.22, emit=2.55),
        "cafe_wood": make("cafe_wood", "#a87e53", rough=0.54, emit=0.08),
        # Surrounding 4-Sided Wangjing Residential & CBD Towers
        "apt_espresso": make("apt_espresso", "#4a433f", rough=0.78),
        "apt_brown_lt": make("apt_brown_lt", "#605751", rough=0.76),
        "apt_ivory": make("apt_ivory", "#dfd9cd", rough=0.73),
        "apt_tan": make("apt_tan", "#d4c6b0", rough=0.75),
        "apt_trim": make("apt_trim", "#c9c4bc", rough=0.74),
        "frame_white": make("frame_white", "#ecebe5", rough=0.46),
        "ac_body": make("ac_body", "#cbc9c2", "metal", rough=0.52, metal=0.20),
        "retail_stone": make("retail_stone", "#cdb296", rough=0.72),
        "retail_white": make("retail_white", "#eae7e0", rough=0.66),
        "park_pavilion": make("park_pavilion", "#7d8287", rough=0.78),
        "cbd_frame": make("cbd_frame", "#a8b1ba", "metal", rough=0.32, metal=0.66),
        "cbd_dark": make("cbd_dark", "#2d3843", "metal", rough=0.40, metal=0.46),
        "horizon_park": make("horizon_park", "#63686c", rough=0.84),
        "plinth": make("plinth", "#4e5257", "stone", rough=0.80),
        "roof_dark": make("roof_dark", "#3c4045", rough=0.84),
    }

    # 6-tone cold-bent Low-E reflective ribbon glass (upper tower floors)
    p["soho_fglass"] = [
        make(f"soho_fg_{i}", col, "facade_glass", rough=rgh, metal=0.44)
        for i, (col, rgh) in enumerate((
            ("#1f3140", 0.075),
            ("#283d4e", 0.095),
            ("#1b2b38", 0.115),
            ("#324a5d", 0.085),
            ("#243747", 0.130),
            ("#3b556a", 0.150),
        ))
    ]
    # 6-tone cold-bent Low-E transmissive IGU glass (lower/mid occupied tower floors & P2!)
    p["soho_igu"] = [
        make(f"soho_igu_{i}", col, "glass", rough=rgh, metal=0.14)
        for i, (col, rgh) in enumerate((
            ("#3c5669", 0.068),
            ("#334c5e", 0.082),
            ("#456175", 0.075),
            ("#2d4455", 0.094),
            ("#395366", 0.088),
            ("#4c697e", 0.105),
        ))
    ]
    p["pavilion_igu"] = [
        make(f"pav_igu_{i}", col, "glass", rough=0.050 + 0.008 * i, metal=0.14)
        for i, col in enumerate((
            "#233440", "#2b3e4c", "#1e2e39", "#354b5a", "#273946", "#304553"
        ))
    ]
    p["cbd_glass"] = [
        make(f"cbd_gl_{i}", col, "facade_glass", rough=0.10 + 0.015 * i, metal=0.42)
        for i, col in enumerate((
            "#466177", "#537087", "#3b5468", "#5f7d95", "#4c687f", "#58768e"
        ))
    ]
    return p


def _quad_x(scope, x, y0, y1, z0, z1, mat, face_east=True):
    if face_east:
        scope.quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), mat)
    else:
        scope.quad((x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1), mat)


def _quad_y(scope, x0, x1, y, z0, z1, mat, face_south=True):
    if face_south:
        scope.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), mat)
    else:
        scope.quad((x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), mat)


def _pebble_ring(cx, cy, a, b, yaw_rad, asym=0.22, bend=0.0, s_prow=0.0, n_pts=96):
    """Smooth C^inf closed CCW streamlined Zaha Hadid pebble/S-prow curve and outward unit normals."""
    c_yaw = math.cos(yaw_rad)
    s_yaw = math.sin(yaw_rad)
    pts = []
    for k in range(n_pts):
        th = 2.0 * math.pi * k / n_pts
        cu = math.cos(th)
        sv = math.sin(th)
        u = a * cu
        # Inflected S-curve prow modulation (s_prow * sin(2*th)) gives T2's signature pinched prow ridge!
        v = b * sv * (1.0 - asym * cu) + bend * (cu * cu - 0.5) + s_prow * math.sin(2.0 * th)
        wx = cx + c_yaw * u - s_yaw * v
        wy = cy + s_yaw * u + c_yaw * v
        pts.append((wx, wy))

    normals = []
    for k in range(n_pts):
        px_prev, py_prev = pts[(k - 1) % n_pts]
        px_next, py_next = pts[(k + 1) % n_pts]
        tx = px_next - px_prev
        ty = py_next - py_prev
        tlen = max(1e-6, math.hypot(tx, ty))
        normals.append((ty / tlen, -tx / tlen))
    return pts, normals


def _inset_ring(pts, normals, offset):
    return [(x + offset * nx, y + offset * ny) for (x, y), (nx, ny) in zip(pts, normals)]


def _add_smooth_band_varz(scope, ring_lo, z_lo_list, ring_hi, z_hi_list, mat, smooth=True):
    """Loft a smooth shared-vertex ring band with per-vertex Z lists and int or per-face mat sequence."""
    n = len(ring_lo)
    verts = [(ring_lo[k][0], ring_lo[k][1], z_lo_list[k]) for k in range(n)] + [
        (ring_hi[k][0], ring_hi[k][1], z_hi_list[k]) for k in range(n)
    ]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    scope.mesh(verts, faces, mat, smooth=smooth)


def _add_horizontal_annulus_varz(scope, ring_in, ring_out, z_list, mat, face_up=True):
    n = len(ring_in)
    verts = [(ring_in[k][0], ring_in[k][1], z_list[k]) for k in range(n)] + [
        (ring_out[k][0], ring_out[k][1], z_list[k]) for k in range(n)
    ]
    if face_up:
        faces = [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]
    else:
        faces = [(n + k, k, (k + 1) % n, n + (k + 1) % n) for k in range(n)]
    scope.mesh(verts, faces, mat, smooth=False)


def _sample_ring_arc(ring_pts, ring_nrms, frac_k):
    n = len(ring_pts)
    fk = frac_k % n
    k0 = int(math.floor(fk)) % n
    k1 = (k0 + 1) % n
    t = fk - math.floor(fk)
    px = (1.0 - t) * ring_pts[k0][0] + t * ring_pts[k1][0]
    py = (1.0 - t) * ring_pts[k0][1] + t * ring_pts[k1][1]
    nx = (1.0 - t) * ring_nrms[k0][0] + t * ring_nrms[k1][0]
    ny = (1.0 - t) * ring_nrms[k0][1] + t * ring_nrms[k1][1]
    nlen = max(1e-6, math.hypot(nx, ny))
    return (px, py), (nx / nlen, ny / nlen)


def _place_curved_ring_text(scope, text_items, ring_pts, ring_nrms, z_val, outward_proud, mat, target_dir):
    """Place strictly non-mirrored 3D characters along a smooth curved Zaha Hadid ribbon/glass ring."""
    n = len(ring_pts)
    tx_d, ty_d = target_dir
    best_k = max(range(n), key=lambda k: ring_nrms[k][0] * tx_d + ring_nrms[k][1] * ty_d)
    p_a = ring_pts[(best_k - 1) % n]
    p_b = ring_pts[(best_k + 1) % n]
    seg_arc = max(0.30, 0.5 * math.hypot(p_b[0] - p_a[0], p_b[1] - p_a[1]))

    for ch, arc_offset_m, ch_h in text_items:
        fk = best_k + (arc_offset_m / seg_arc)
        (px, py), (nx, ny) = _sample_ring_arc(ring_pts, ring_nrms, fk)
        yaw = math.atan2(nx, -ny)
        scope.text_3d(
            ch,
            (px + outward_proud * nx, py + outward_proud * ny, z_val),
            ch_h,
            mat,
            local_yaw=yaw,
            max_width=ch_h * 1.15,
            bold=True,
            depth=0.11,
        )


def _loft_soho_pebble_tower(
    scope,
    p,
    *,
    cx0,
    cy0,
    cx_top,
    cy_top,
    a0,
    b0,
    yaw_deg,
    z_base,
    z_top,
    n_floors,
    asym=0.22,
    bend=1.8,
    s_prow=0.0,
    taper_pow=1.75,
    taper_end=0.34,
    recess_m=0.46,
    n_pts=96,
    prow_dir=(0.88, -0.47),
    louver_floor=None,
    igu_floors=14,
    sign_spec=None,
    is_pavilion=False,
    seed=0,
):
    """Loft a 96-seg Zaha Hadid Wangjing SOHO pebble tower with variable-taper cassette ribbons & 6-tone IGU."""
    rng = Random(seed)
    yaw_rad = math.radians(yaw_deg)
    fl_h = (z_top - z_base) / n_floors
    rib_tones = (p["alu_rib_0"], p["alu_rib_1"], p["alu_rib_2"])

    def ring_at_z(z_val):
        s = max(0.0, min(1.0, (z_val - z_base) / max(0.1, z_top - z_base)))
        # Subtle lower-skirt waist pinch on T2 S-curve prow matching WJ_detail_01!
        pinch = 1.0 - (0.045 * math.exp(-((s - 0.16) / 0.11) ** 2) if s_prow != 0.0 else 0.0)
        scale = pinch * (taper_end + (1.0 - taper_end) * max(0.0, 1.0 - (s ** taper_pow)) ** 0.68)
        drift = s ** 1.25
        cx = cx0 + (cx_top - cx0) * drift
        cy = cy0 + (cy_top - cy0) * drift
        rot = yaw_rad + math.radians(4.5) * s
        return _pebble_ring(
            cx, cy, a0 * scale, b0 * scale, rot,
            asym=asym, bend=bend * scale, s_prow=s_prow * scale, n_pts=n_pts
        )

    pts_g0, nrm_g0 = ring_at_z(z_base)
    first_recess = 1.65 if is_pavilion else recess_m
    pts_g0_in = _inset_ring(pts_g0, nrm_g0, -first_recess)
    z0_const = [0.0] * n_pts
    zb_const = [z_base + 0.30] * n_pts
    _add_smooth_band_varz(scope, pts_g0_in, z0_const, pts_g0_in, zb_const, p["plinth"], smooth=True)

    col_count = 8 if is_pavilion else 8
    cas_step = 2
    for fl in range(n_floors):
        z0 = z_base + fl * fl_h
        z1 = z0 + fl_h
        z_mid_sample = 0.5 * (z0 + z1)
        pts_m, nrm_m = ring_at_z(z_mid_sample)
        # Deep 1.65 m 1F undercroft recess on P2 pavilion vs 0.55 m on 2F/3F (WJ_detail_01!)
        cur_recess = (1.65 if fl == 0 else 0.55) if is_pavilion else recess_m
        next_recess = (0.55 if is_pavilion else recess_m)

        # Variable white-ribbon height around perimeter: thicker (0.50*fl_h) at sunlit prow nose,
        # tapering smoothly to (0.37*fl_h) along side flanks (WJ_detail_01 & ref_02)!
        z_win0_l = [z0] * n_pts
        z_win1_l = []
        z_ribm_l = []
        z_rib1_l = [z1] * n_pts
        for k in range(n_pts):
            if is_pavilion:
                rib_frac = 0.38
            else:
                p_align = max(0.0, min(1.0, 0.5 + 0.5 * (nrm_m[k][0] * prow_dir[0] + nrm_m[k][1] * prow_dir[1])))
                rib_frac = 0.37 + 0.13 * (p_align ** 1.4)
            zw1 = z1 - rib_frac * fl_h
            z_win1_l.append(zw1)
            z_ribm_l.append(0.54 * zw1 + 0.46 * z1)

        pts_w0, nrm_w0 = ring_at_z(z0)
        pts_w1, nrm_w1 = ring_at_z(sum(z_win1_l) / n_pts)
        pts_rm, nrm_rm = ring_at_z(sum(z_ribm_l) / n_pts)
        pts_r1, nrm_r1 = ring_at_z(z1)

        # Per-floor inset champagne-silver interior columns anchored to EACH floor's tapered ring
        # (NEVER shooting vertically outside tapering upper ribbons!)
        if fl < min(n_floors, 7) and fl != louver_floor:
            for c_idx in range(col_count):
                ck = (c_idx * n_pts) // col_count
                col_in = cur_recess + (1.35 if is_pavilion else 1.55)
                c0x = pts_w0[ck][0] - col_in * nrm_w0[ck][0]
                c0y = pts_w0[ck][1] - col_in * nrm_w0[ck][1]
                c1x = pts_w1[ck][0] - col_in * nrm_w1[ck][0]
                c1y = pts_w1[ck][1] - col_in * nrm_w1[ck][1]
                scope.cylinder((c0x, c0y, z0 + 0.03), (c1x, c1y, z_win1_l[ck] - 0.03),
                               0.20 if is_pavilion else 0.26, p["champagne_core"], segments=8)

        gl_w0 = _inset_ring(pts_w0, nrm_w0, -cur_recess)
        gl_w1 = _inset_ring(pts_w1, nrm_w1, -cur_recess)
        room_depth = 3.20 if is_pavilion else (2.40 if fl < igu_floors else 0.75)
        core_w0 = _inset_ring(pts_w0, nrm_w0, -(cur_recess + room_depth))
        core_w1 = _inset_ring(pts_w1, nrm_w1, -(cur_recess + room_depth))

        # 1) Deep interior core wall + 3D floor & ceiling ring slabs + warm LED office/cafe lighting!
        core_mat = (p["interior_dark"] if (is_pavilion and fl == 0) else
                    (p["travertine_wall"] if is_pavilion else (p["champagne_core"] if fl < 2 else p["interior_dark"])))
        _add_smooth_band_varz(scope, core_w0, z_win0_l, core_w1, z_win1_l, core_mat, smooth=True)
        _add_horizontal_annulus_varz(scope, core_w0, gl_w0, [z + 0.03 for z in z_win0_l], p["interior_slab"], face_up=True)
        if fl < igu_floors + 6 or is_pavilion:
            _add_horizontal_annulus_varz(scope, core_w1, gl_w1, [z - 0.03 for z in z_win1_l], p["interior_slab"], face_up=False)
        if fl < igu_floors and not is_pavilion and fl % 2 == 1 and fl != louver_floor:
            led_in = _inset_ring(pts_w1, nrm_w1, -(cur_recess + 1.25))
            led_out = _inset_ring(pts_w1, nrm_w1, -(cur_recess + 0.80))
            _add_horizontal_annulus_varz(scope, led_in, led_out, [z - 0.06 for z in z_win1_l], p["office_led"], face_up=False)

        # 2) Per-Pane 6-Tone Cold-Bent Low-E IGU Glazing (or T2's 5F Dark Mechanical Louver Band!)
        is_louver = (louver_floor is not None and fl == louver_floor)
        if is_louver:
            glass_mats = [p["louver_mech"]] * n_pts
        elif is_pavilion:
            glass_mats = [p["pavilion_igu"][(fl * 2 + k + rng.randrange(2)) % 6] for k in range(n_pts)]
        elif fl < igu_floors:
            glass_mats = [
                p["office_blind"] if (rng.random() < 0.13) else p["soho_igu"][(fl * 2 + k + rng.randrange(2)) % 6]
                for k in range(n_pts)
            ]
        else:
            glass_mats = [p["soho_fglass"][(fl * 2 + k + rng.randrange(2)) % 6] for k in range(n_pts)]

        _add_smooth_band_varz(
            scope,
            gl_w0,
            [z + 0.015 for z in z_win0_l],
            gl_w1,
            [z - 0.015 for z in z_win1_l],
            glass_mats,
            smooth=True,
        )

        # Fine dark vertical window mullions (1.1 m pitch on P2 & lower 25F of T2/T3/T1!)
        mull_step = 1 if (is_louver or is_pavilion or fl < 25) else 2
        for k in range(0, n_pts, mull_step):
            if not is_pavilion and not is_louver and (nrm_w0[k][0] < -0.30 and fl > 4):
                continue
            mx = 0.5 * (gl_w0[k][0] + gl_w1[k][0]) + 0.028 * nrm_w0[k][0]
            my = 0.5 * (gl_w0[k][1] + gl_w1[k][1]) + 0.028 * nrm_w0[k][1]
            wh_k = max(0.25, z_win1_l[k] - z_win0_l[k] - 0.02)
            scope.box((mx, my, 0.5 * (z_win0_l[k] + z_win1_l[k])), (0.052, 0.052, wh_k), p["mullion_dark"])

        # 3) Continuous Satin-White Aluminum Horizontal Ribbon Spandrel + Silver Soffit + 10 mm Open-Joint Seams!
        rib_nose0 = _inset_ring(pts_w1, nrm_w1, -0.025)
        rib_nose_peak = _inset_ring(pts_rm, nrm_rm, +0.045)
        rib_top_edge = _inset_ring(pts_r1, nrm_r1, -0.025)
        gl_r1 = _inset_ring(pts_r1, nrm_r1, -next_recess)

        rib_mats_lo = [rib_tones[((k // cas_step) + fl) % 3] for k in range(n_pts)]
        rib_mats_hi = [rib_tones[((k // cas_step) + fl + 1) % 3] for k in range(n_pts)]

        _add_horizontal_annulus_varz(scope, gl_w1, rib_nose0, z_win1_l, p["alu_soffit"], face_up=False)
        _add_smooth_band_varz(scope, rib_nose0, z_win1_l, rib_nose_peak, z_ribm_l, rib_mats_lo, smooth=True)
        _add_smooth_band_varz(scope, rib_nose_peak, z_ribm_l, rib_top_edge, z_rib1_l, rib_mats_hi, smooth=True)
        _add_horizontal_annulus_varz(scope, gl_r1, rib_top_edge, z_rib1_l, p["alu_coping"], face_up=True)

        # True 10 mm dark vertical open-joint aluminum cassette seam reveals on lower/mid floors (<23F)!
        if is_pavilion or fl < 23:
            for k in range(0, n_pts, cas_step):
                if nrm_rm[k][0] < -0.30 and not is_pavilion:
                    continue
                tx = pts_rm[(k + 1) % n_pts][0] - pts_rm[(k - 1) % n_pts][0]
                ty = pts_rm[(k + 1) % n_pts][1] - pts_rm[(k - 1) % n_pts][1]
                tl = max(1e-5, math.hypot(tx, ty))
                ux, uy = 0.008 * tx / tl, 0.008 * ty / tl
                nx_k, ny_k = nrm_rm[k]
                p0x, p0y = rib_nose0[k][0] + 0.005 * nx_k, rib_nose0[k][1] + 0.005 * ny_k
                pmx, pmy = rib_nose_peak[k][0] + 0.005 * nx_k, rib_nose_peak[k][1] + 0.005 * ny_k
                p1x, p1y = rib_top_edge[k][0] + 0.005 * nx_k, rib_top_edge[k][1] + 0.005 * ny_k
                scope.mesh(
                    [
                        (p0x - ux, p0y - uy, z_win1_l[k] + 0.01),
                        (p0x + ux, p0y + uy, z_win1_l[k] + 0.01),
                        (pmx + ux, pmy + uy, z_ribm_l[k]),
                        (pmx - ux, pmy - uy, z_ribm_l[k]),
                        (p1x + ux, p1y + uy, z_rib1_l[k] - 0.01),
                        (p1x - ux, p1y - uy, z_rib1_l[k] - 0.01),
                    ],
                    [(0, 1, 2, 3), (3, 2, 4, 5)],
                    p["alu_seam"],
                    smooth=False,
                )

        # Curved non-mirrored 3D signage ('望京 SOHO' on T3 crown & 'SOHO' on P2)!
        if sign_spec and fl == sign_spec["floor_idx"]:
            _place_curved_ring_text(
                scope,
                sign_spec["items"],
                gl_w0 if is_pavilion else rib_nose_peak,
                nrm_w0 if is_pavilion else nrm_rm,
                z_val=(z0 + 0.48 * (z_win1_l[0] - z0)) if is_pavilion else (sum(z_win1_l) / n_pts + 0.04),
                outward_proud=0.10 if is_pavilion else 0.16,
                mat=p["sign_crown"],
                target_dir=sign_spec["target_dir"],
            )

    pts_top, nrm_top = ring_at_z(z_top)
    r_c1 = _inset_ring(pts_top, nrm_top, -0.45)
    r_c2 = _inset_ring(pts_top, nrm_top, -1.75)
    _add_smooth_band_varz(scope, r_c1, [z_top] * n_pts, r_c2, [z_top + 0.65] * n_pts, p["alu_rib_0"], smooth=True)
    scope.poly3d([(x, y, z_top + 0.65) for x, y in r_c2], p["alu_rib_1"])


def _build_sunken_plaza_frosted_glass_canopy(root, p):
    """Outward-tilted rounded-corner milky frosted structural-glass sunken-plaza canopy (Z_top=4.35 m, WJ_01_facade!)."""
    scope = root
    y0, y1 = -0.40, 16.40
    x_bot = -26.55
    x_top = -25.92  # Outward +0.63 m tilt below P2's 1F soffit matching WJ_01_facade & WJ_detail_01!
    x_back = -33.20
    z0, z1 = 0.16, 4.35
    r_c = 1.40

    # Sunken plaza chamber, stepped concrete stairs descending inside & milky translucent baffle
    scope.box((-30.2, 0.5 * (y0 + y1), 0.10), (6.2, y1 - y0 - 0.4, 0.20), p["interior_dark"])
    scope.box((-30.0, 0.5 * (y0 + y1), z1 - 0.14), (6.6, y1 - y0 - 0.4, 0.20), p["interior_slab"])
    scope.box((-27.55, 0.5 * (y0 + y1), 0.5 * (z0 + z1)), (0.14, y1 - y0 - 1.2, z1 - z0 - 0.26), p["baffle_milky"])
    for st_i in range(7):
        scope.box((-28.4, 2.8 + st_i * 0.65, 0.30 + st_i * 0.22), (2.2, 0.62, 0.20), p["interior_slab"])

    # Recessed diagonal steel diagrid X-struts softly visible through the milky frosted glass (WJ_detail_01!)
    n_bays = 7
    ya_flat, yb_flat = y0 + r_c, y1 - r_c
    dy = (yb_flat - ya_flat) / n_bays
    for b in range(n_bays):
        ya = ya_flat + b * dy
        yb = ya + dy
        xb_lo = x_bot - 0.54
        xb_hi = x_top - 0.54
        xm_mid = 0.5 * (xb_lo + xb_hi)
        zm = 0.5 * (z0 + z1)
        scope.beam((xb_lo, ya, z0 + 0.12), (xb_hi, ya, z1 - 0.12), 0.13, 0.13, p["truss_subtle"])
        scope.beam((xm_mid, ya, zm), (xm_mid, yb, zm), 0.11, 0.11, p["truss_subtle"])
        scope.beam((xb_lo, ya + 0.10, z0 + 0.16), (xb_hi, yb - 0.10, z1 - 0.16), 0.11, 0.11, p["truss_subtle"])
        scope.beam((xb_lo, yb - 0.10, z0 + 0.16), (xb_hi, ya + 0.10, z1 - 0.16), 0.11, 0.11, p["truss_subtle"])
    scope.beam((x_bot - 0.54, yb_flat, z0 + 0.12), (x_top - 0.54, yb_flat, z1 - 0.12), 0.13, 0.13, p["truss_subtle"])

    # Build continuous U-shaped rounded-bullnose outer frosted-glass skin + inner milky diffuser!
    arc_lo, arc_hi = [], []
    arc_lo.append((x_back, y0))
    arc_hi.append((x_back, y0))
    n_arc = 8
    for i in range(n_arc + 1):
        ang = -0.5 * math.pi + 0.5 * math.pi * (i / n_arc)
        arc_lo.append(((x_bot - r_c) + r_c * math.cos(ang), (y0 + r_c) + r_c * math.sin(ang)))
        arc_hi.append(((x_top - r_c) + r_c * math.cos(ang), (y0 + r_c) + r_c * math.sin(ang)))
    for b in range(1, n_bays):
        arc_lo.append((x_bot, ya_flat + b * dy))
        arc_hi.append((x_top, ya_flat + b * dy))
    for i in range(n_arc + 1):
        ang = 0.5 * math.pi * (i / n_arc)
        arc_lo.append(((x_bot - r_c) + r_c * math.cos(ang), (y1 - r_c) + r_c * math.sin(ang)))
        arc_hi.append(((x_top - r_c) + r_c * math.cos(ang), (y1 - r_c) + r_c * math.sin(ang)))
    arc_lo.append((x_back, y1))
    arc_hi.append((x_back, y1))

    for k in range(len(arc_lo) - 1):
        p0, p1 = arc_lo[k], arc_lo[k + 1]
        q0, q1 = arc_hi[k], arc_hi[k + 1]
        scope.quad((p0[0], p0[1], z0), (p1[0], p1[1], z0), (q1[0], q1[1], z1), (q0[0], q0[1], z1), p["glass_frosted"])
        scope.quad((p0[0] - 0.08, p0[1], z0 + 0.04), (p1[0] - 0.08, p1[1], z0 + 0.04),
                   (q1[0] - 0.08, q1[1], z1 - 0.04), (q0[0] - 0.08, q0[1], z1 - 0.04), p["glass_diffuser"])

    # Butt-glazed silicone vertical joint fins, 4-arm stainless spider fittings & silver top coping
    for b in range(n_bays + 1):
        ym = ya_flat + b * dy
        scope.beam((x_bot + 0.012, ym, z0), (x_top + 0.012, ym, z1), 0.022, 0.022, p["alu_coping"])
        for fz_sp in (0.28, 0.72):
            xz_sp = x_bot + fz_sp * (x_top - x_bot)
            zz_sp = z0 + fz_sp * (z1 - z0)
            scope.box((xz_sp + 0.02, ym, zz_sp), (0.04, 0.16, 0.16), p["spider_steel"])
    scope.poly3d([(x, y, z1 + 0.06) for x, y in arc_hi], p["alu_coping"])


def _build_wangjing_soho_complex(root, p):
    """Build Zaha Hadid's 3 pebble towers, rounded 3F pavilion, frosted canopy & plaza sculptural letters."""
    scope = root

    # 1. Front-Left Outward-Tilted Rounded-Corner Milky Frosted-Glass Sunken-Plaza Canopy
    _build_sunken_plaza_frosted_glass_canopy(scope, p)

    # 2. Pedestrian-Scale ~1.30 m Sculptural White 3D '望京 SOHO' Letters at SE Plaza Corner (SV30 & ref_03!)
    #    Relocated to SE plaza entrance (lx ≈ -23.0, ly in [-37.5, -29.5], angled local_yaw = 0.34*pi toward SE)
    #    so step_43_se2's foreground green anti-frost mesh lawn & winter grove stay open!
    yaw_plz = 0.34 * math.pi
    tx_plz, ty_plz = math.cos(yaw_plz), math.sin(yaw_plz)
    plz_cx, plz_cy = -23.0, -33.5
    scope.beam((plz_cx - 4.4 * tx_plz, plz_cy - 4.4 * ty_plz, 0.23),
               (plz_cx + 4.4 * tx_plz, plz_cy + 4.4 * ty_plz, 0.23), 0.62, 0.14, p["plinth"])
    plaza_glyphs = (
        ("望", -3.45, 1.30),
        ("京", -2.05, 1.30),
        ("S", -0.55, 1.18),
        ("O", 0.65, 1.18),
        ("H", 1.85, 1.18),
        ("O", 3.05, 1.18),
    )
    for ch_p, s_off, ch_hp in plaza_glyphs:
        scope.text_3d(
            ch_p,
            (plz_cx + s_off * tx_plz, plz_cy + s_off * ty_plz, 0.30 + 0.5 * ch_hp),
            ch_hp,
            p["plaza_letter"],
            local_yaw=yaw_plz,
            max_width=ch_hp * 1.08,
            bold=True,
            depth=0.22,
        )

    # 3. Foreground Rounded 3-Story Commercial Pavilion P2 (84-seg, deep 1.65 m 1F undercroft & warm coves!)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-31.0,
        cy0=34.2,
        cx_top=-31.6,
        cy_top=33.8,
        a0=15.3,
        b0=8.9,
        yaw_deg=-68.0,
        z_base=0.16,
        z_top=11.02,
        n_floors=3,
        asym=0.26,
        bend=1.4,
        taper_pow=2.4,
        taper_end=0.86,
        recess_m=0.55,
        n_pts=84,
        igu_floors=3,
        sign_spec={
            "floor_idx": 2,
            "target_dir": (0.86, 0.51),
            "items": (("S", -2.15, 0.98), ("O", -0.72, 0.98), ("H", 0.72, 0.98), ("O", 2.15, 0.98)),
        },
        is_pavilion=True,
        seed=601,
    )
    # Warm-lit restaurant ceiling coves, golden globe pendant lamps & dining tables inside P2 (ref_01!)
    for pz_fl in (0.20, 3.82, 7.44):
        scope.cylinder((-31.0, 34.2, pz_fl + 3.08), (-31.0, 34.2, pz_fl + 3.22), 7.5, p["cafe_cove"], segments=24)
        for ang_t in range(0, 360, 45):
            rad_t = math.radians(ang_t)
            tx_c = -31.0 + 7.2 * math.cos(rad_t)
            ty_c = 34.2 + 4.9 * math.sin(rad_t)
            scope.box((tx_c, ty_c, pz_fl + 0.76), (1.05, 0.85, 0.06), p["cafe_wood"])
            scope.cylinder((tx_c, ty_c, pz_fl + 2.32), (tx_c, ty_c, pz_fl + 2.56), 0.20, p["cafe_globe"], segments=10)

    # 4. Tower 2 — Foreground-Center Sweeping Inflected S-Curve Prow Pebble (z_top=51.5 m, 27 ribbons, 200:127:118 ratio!)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-61.5,
        cy0=35.4,
        cx_top=-63.6,
        cy_top=32.8,
        a0=28.6,
        b0=14.7,
        yaw_deg=-52.0,
        z_base=0.16,
        z_top=46.80,
        n_floors=27,
        asym=0.28,
        bend=2.7,
        s_prow=1.35,
        taper_pow=1.58,
        taper_end=0.29,
        recess_m=0.46,
        n_pts=96,
        prow_dir=(0.86, -0.51),
        louver_floor=4,
        igu_floors=14,
        seed=602,
    )

    # 5. Tower 3 — Tallest Back-Left Hero Pebble Tower (z_top=82.8 m, 36 ribbons + centered '望京 SOHO' crown!)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-113.8,
        cy0=35.8,
        cx_top=-114.8,
        cy_top=36.6,
        a0=28.2,
        b0=18.4,
        yaw_deg=-24.0,
        z_base=0.16,
        z_top=88.50,
        n_floors=36,
        asym=0.20,
        bend=1.5,
        s_prow=0.65,
        taper_pow=1.82,
        taper_end=0.34,
        recess_m=0.46,
        n_pts=96,
        prow_dir=(0.93, -0.36),
        igu_floors=14,
        sign_spec={
            "floor_idx": 31,
            "target_dir": (0.89, -0.20),
            "items": (
                ("望", -7.4, 2.85),
                ("京", -4.2, 2.85),
                ("S", -0.8, 2.45),
                ("O", 1.9, 2.45),
                ("H", 4.7, 2.45),
                ("O", 7.4, 2.45),
            ),
        },
        seed=603,
    )

    # 6. Tower 1 — Back-Right North Streamlined Pebble Dome (z_top=47.0 m, 22 ribbons, 200:127:118 ratio!)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-73.2,
        cy0=93.2,
        cx_top=-74.2,
        cy_top=92.2,
        a0=25.0,
        b0=15.2,
        yaw_deg=-38.0,
        z_base=0.16,
        z_top=43.20,
        n_floors=22,
        asym=0.22,
        bend=1.6,
        taper_pow=1.65,
        taper_end=0.30,
        recess_m=0.44,
        n_pts=72,
        prow_dir=(0.88, -0.47),
        igu_floors=10,
        seed=604,
    )


def _cbd_curtain_tower_4sided(scope, p, x0, x1, y0, y1, h, roof_cantilever=0.35, seed=0):
    """4-sided Wangjing CBD glass-and-aluminum office tower (with optional cantilevered overhanging roof eave!)."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p["cbd_dark"])
    scope.box((cx, cy, 0.22), (w + 0.24, d + 0.24, 0.44), p["plinth"])
    # Overhanging flat roof cornice eave (bold 2.6 m cantilever on SV30/step_43 left commercial building!)
    scope.box((cx, cy, h + 0.18), (w + 2.0 * roof_cantilever, d + 2.0 * roof_cantilever, 0.36), p["cbd_frame"])
    if roof_cantilever > 1.0:
        scope.box((cx, cy, h - 0.04), (w + 1.85 * roof_cantilever, d + 1.85 * roof_cantilever, 0.10), p["alu_soffit"])
    scope.box((cx, cy, h + 1.15), (w * 0.52, d * 0.48, 1.40), p["cbd_dark"])

    fl_h = 3.55
    n_fl = max(4, int((h - 1.0) // fl_h))
    n_mx = max(4, int(round(w / 2.65)))
    n_my = max(4, int(round(d / 2.65)))
    dx_m, dy_m = w / n_mx, d / n_my

    for fl in range(n_fl):
        zf0 = 0.85 + fl * fl_h
        if zf0 + 2.75 < h - 0.28:
            scope.box((cx, cy, zf0 + 2.84), (w + 0.18, d + 0.18, 0.22), p["cbd_frame"])
            for i in range(n_mx):
                xa, xb = x0 + i * dx_m + 0.04, x0 + (i + 1) * dx_m - 0.04
                _quad_y(scope, xa, xb, y0 - 0.05, zf0, zf0 + 2.68, p["cbd_glass"][(fl + i + rng.randrange(2)) % 6], face_south=True)
                _quad_y(scope, xa, xb, y1 + 0.05, zf0, zf0 + 2.68, p["cbd_glass"][(fl + i) % 6], face_south=False)
            for j in range(n_my):
                ya, yb = y0 + j * dy_m + 0.04, y0 + (j + 1) * dy_m - 0.04
                _quad_x(scope, x0 - 0.05, ya, yb, zf0, zf0 + 2.68, p["cbd_glass"][(fl + j) % 6], face_east=False)
                _quad_x(scope, x1 + 0.05, ya, yb, zf0, zf0 + 2.68, p["cbd_glass"][(fl + j + 3) % 6], face_east=True)

    for k in range(n_my + 1):
        my = y0 + dy_m * k
        scope.box((x0 - 0.07, my, 0.5 * h), (0.12, 0.08, h), p["cbd_frame"])
        scope.box((x1 + 0.07, my, 0.5 * h), (0.12, 0.08, h), p["cbd_frame"])
    for k in range(n_mx + 1):
        mx = x0 + dx_m * k
        scope.box((mx, y0 - 0.07, 0.5 * h), (0.08, 0.12, h), p["cbd_frame"])
        scope.box((mx, y1 + 0.07, 0.5 * h), (0.08, 0.12, h), p["cbd_frame"])


def _modern_stepped_wangjing_tower(scope, p, x0, x1, y0, y1, h, body_k="apt_ivory", seed=0):
    """Modern stepped Wangjing residential/office tower with continuous 3D horizontal balcony bands & vertical glazing channels."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    # Dark recessed core so horizontal balcony/spandrel ribbons & vertical fins cast real 3D shadows!
    scope.box((cx, cy, 0.5 * h), (w - 0.36, d - 0.36, h), p["cbd_dark"])
    scope.box((cx, cy, 0.22), (w + 0.20, d + 0.20, 0.44), p["plinth"])
    # Corner & central vertical structural pilasters
    for sx in (-1.0, 0.0, 1.0):
        for sy in (-1.0, 1.0):
            if sx == 0.0:
                scope.box((cx, cy + sy * (0.5 * d - 0.22), 0.5 * (h + 1.8)), (w * 0.22, 0.54, h + 1.8), p[body_k])
            else:
                scope.box((cx + sx * (0.5 * w - 0.45), cy + sy * (0.5 * d - 0.45), 0.5 * h), (0.95, 0.95, h), p[body_k])
    # Stepped twin rooftop crown penthouses (step_32_seed & step_43_se2 far-right!)
    scope.box((cx, cy - 0.16 * d, h + 1.10), (w * 0.52, d * 0.36, 2.20), p[body_k])
    scope.box((cx, cy + 0.22 * d, h + 0.75), (w * 0.44, d * 0.28, 1.50), p["apt_trim"])
    scope.box((cx, cy, h + 0.18), (w + 0.36, d + 0.36, 0.36), p["apt_trim"])

    fl_h = 2.85
    n_fl = max(5, int((h - 1.1) // fl_h))
    n_bx = max(4, int(round(w / 2.8)))
    n_by = max(4, int(round(d / 2.8)))
    dx_b, dy_b = w / n_bx, d / n_by
    for fl in range(n_fl):
        zf0 = 0.85 + fl * fl_h
        # Continuous projecting 3D horizontal spandrel/balcony slab band wrapping all 4 sides!
        scope.box((cx, cy, zf0 - 0.16), (w + 0.22, d + 0.22, 0.34), p[body_k] if (fl % 2 == 0) else p["apt_trim"])
        if zf0 + 2.15 < h - 0.20:
            for i in range(n_bx):
                xa, xb = x0 + i * dx_b + 0.10, x0 + (i + 1) * dx_b - 0.10
                _quad_y(scope, xa, xb, y0 - 0.02, zf0 + 0.02, zf0 + 2.25,
                        p["cbd_glass"][(fl + i + rng.randrange(2)) % 6], face_south=True)
                _quad_y(scope, xa, xb, y1 + 0.02, zf0 + 0.02, zf0 + 2.25,
                        p["cbd_glass"][(fl + i) % 6], face_south=False)
            for j in range(n_by):
                ya, yb = y0 + j * dy_b + 0.10, y0 + (j + 1) * dy_b - 0.10
                _quad_x(scope, x0 - 0.02, ya, yb, zf0 + 0.02, zf0 + 2.25,
                        p["cbd_glass"][(fl + j) % 6], face_east=False)
                _quad_x(scope, x1 + 0.02, ya, yb, zf0 + 0.02, zf0 + 2.25,
                        p["cbd_glass"][(fl + j + 2) % 6], face_east=True)
    for i in range(1, n_bx):
        mx = x0 + i * dx_b
        scope.box((mx, y0 + 0.02, 0.5 * h), (0.14, 0.16, h), p["cbd_frame"])
        scope.box((mx, y1 - 0.02, 0.5 * h), (0.14, 0.16, h), p["cbd_frame"])
    for j in range(1, n_by):
        my = y0 + j * dy_b
        scope.box((x0 + 0.02, my, 0.5 * h), (0.16, 0.14, h), p["cbd_frame"])
        scope.box((x1 - 0.02, my, 0.5 * h), (0.16, 0.14, h), p["cbd_frame"])


def _wangjing_res_slab_4sided(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, detailed=True, seed=0):
    """4-sided Wangjing residential tower (lean mode for unseen behind-camera lx > +22 blocks to save ~18k verts!)."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.22), (w + 0.22, d + 0.22, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.18), (w + 0.28, d + 0.28, 0.36), p[trim_k])

    n_cores = max(1, int(d // 16.0))
    for kc in range(n_cores):
        core_y = y0 + (kc + 0.5) * (d / n_cores)
        scope.box((cx, core_y, 0.5 * (h + 2.6)), (min(5.6, w * 0.45), min(4.6, d * 0.30), h + 2.6),
                  p["apt_brown_lt"] if wall_k == "apt_espresso" else p[wall_k])
        scope.box((cx, core_y, h + 2.72), (min(5.9, w * 0.48), min(4.9, d * 0.33), 0.24), p[trim_k])

    fl_h = 2.85
    n_fl = max(4, int((h - 1.4) // fl_h))
    sash_mat = p["apt_trim"] if wall_k == "apt_espresso" else p["frame_white"]

    n_wy = max(3, int(round(d / (3.6 if detailed else 4.4))))
    step_y = d / n_wy
    for face_e, fx, sgn_x in ((False, x0, -1.0), (True, x1, 1.0)):
        for kw in range(n_wy):
            wy = y0 + (kw + 0.5) * step_y
            ww = step_y * 0.56
            for fl in range(n_fl):
                zf = 1.35 + fl * fl_h
                if zf + 1.50 > h - 0.28:
                    continue
                scope.box((fx + sgn_x * 0.06, wy, zf - 0.03), (0.12, ww + 0.14, 0.055), p[trim_k])
                if detailed:
                    scope.box((fx + sgn_x * 0.04, wy - 0.5 * ww, zf + 0.72), (0.08, 0.045, 1.46), sash_mat)
                    scope.box((fx + sgn_x * 0.04, wy + 0.5 * ww, zf + 0.72), (0.08, 0.045, 1.46), sash_mat)
                    scope.box((fx + sgn_x * 0.04, wy, zf + 0.72), (0.08, 0.040, 1.46), sash_mat)
                    scope.box((fx + sgn_x * 0.04, wy, zf + 1.44), (0.08, ww, 0.045), sash_mat)
                _quad_x(scope, fx + sgn_x * 0.055, wy - 0.48 * ww, wy + 0.48 * ww, zf + 0.02, zf + 1.42,
                        p["soho_fglass"][(fl + kw + rng.randrange(2)) % 6], face_east=face_e)
                if detailed and ((not face_e and cx > 0) or (face_e and cx < 0)) and (fl + kw) % 3 == 0:
                    scope.box((fx + sgn_x * 0.16, wy + 0.5 * ww + 0.20, zf + 0.30), (0.26, 0.56, 0.38), p["ac_body"])

    n_wx = max(2, int(round(w / (3.8 if detailed else 4.8))))
    step_x = w / n_wx
    for face_s, fy, sgn_y in ((True, y0, -1.0), (False, y1, 1.0)):
        for kw in range(n_wx):
            wx = x0 + (kw + 0.5) * step_x
            ww = step_x * 0.56
            for fl in range(n_fl):
                zf = 1.35 + fl * fl_h
                if zf + 1.50 > h - 0.28:
                    continue
                scope.box((wx, fy + sgn_y * 0.06, zf - 0.03), (ww + 0.14, 0.12, 0.055), p[trim_k])
                if detailed:
                    scope.box((wx, fy + sgn_y * 0.04, zf + 0.72), (0.040, 0.08, 1.46), sash_mat)
                _quad_y(scope, wx - 0.48 * ww, wx + 0.48 * ww, fy + sgn_y * 0.055, zf + 0.02, zf + 1.42,
                        p["soho_fglass"][(fl + kw * 2) % 6], face_south=face_s)


def _build_wangjing_cbd_context(root, p):
    """SSW cantilevered-roof glass building + stepped 3D Wangjing towers + behind-camera ENE context."""
    scope = root

    # 1. SSW / SW HORIZON (step_43_se2 far-left & WJ_01_facade far-left!):
    #    A) Cantilevered Overhanging-Roof Glass Commercial Building pushed SW so it frames Offset far-left without slicing Main!
    _cbd_curtain_tower_4sided(scope, p, -96.0, -60.0, -82.0, -46.0, 34.0, roof_cantilever=1.85, seed=690)

    #    B) Modern Stepped Wangjing Towers with 3D horizontal balcony bands & recessed dark glazing channels
    #       (replaces the flat beige punch-window box on the left of Main & Offset!)
    _modern_stepped_wangjing_tower(scope, p, -172.0, -144.0, -34.0, -4.0, 26.5, body_k="apt_ivory", seed=691)
    _modern_stepped_wangjing_tower(scope, p, -142.0, -110.0, -82.0, -48.0, 33.5, body_k="apt_tan", seed=692)
    _cbd_curtain_tower_4sided(scope, p, -168.0, -134.0, -122.0, -86.0, 36.0, roof_cantilever=0.45, seed=693)
    _cbd_curtain_tower_4sided(scope, p, -56.0, -24.0, -124.0, -78.0, 37.5, roof_cantilever=0.40, seed=706)
    _cbd_curtain_tower_4sided(scope, p, -56.0, -24.0, -170.0, -132.0, 43.5, roof_cantilever=0.40, seed=705)

    #    C) Low Glazed Park Commercial Arcade behind winter lawn trees on WSW horizon (lx in [-196, -164])
    for idx_p, (y0_p, y1_p, h_p) in enumerate(((-48.0, 26.0, 4.8), (28.0, 92.0, 5.2), (94.0, 162.0, 5.6))):
        cx_p, cy_p = -180.0, 0.5 * (y0_p + y1_p)
        scope.box((cx_p, cy_p, 0.5 * h_p), (26.0, y1_p - y0_p, h_p), p["cbd_dark"])
        scope.box((cx_p, cy_p, h_p + 0.14), (26.4, y1_p - y0_p + 0.4, 0.28), p["cbd_frame"])
        for py_gl in range(int(y0_p) + 4, int(y1_p) - 3, 7):
            _quad_x(scope, -166.94, py_gl - 2.6, py_gl + 2.6, 0.5, h_p - 0.7,
                    p["cbd_glass"][(idx_p + py_gl) % 6], face_east=True)

    # 2. East Side of Futong East Ave (lx > +22, behind both W-looking cameras -> lean 4-sided mode!):
    scope.box((30.0, -22.0, 4.30), (14.5, 24.0, 8.60), p["retail_stone"])
    scope.box((23.1, -22.0, 2.15), (1.2, 22.0, 4.10), p["retail_white"])
    scope.box((30.0, -22.0, 8.75), (14.9, 24.4, 0.30), p["apt_trim"])
    for ry in (-30.0, -24.5, -19.0, -13.5):
        _quad_x(scope, 22.44, ry - 2.1, ry + 2.1, 0.45, 3.85, p["pavilion_igu"][1], face_east=False)
        _quad_x(scope, 22.68, ry - 2.1, ry + 2.1, 4.75, 7.85, p["cbd_glass"][1], face_east=False)

    east_apts = (
        (24.0, 42.0, -92.0, -38.0, 38.4),
        (25.5, 43.5, -132.0, -95.0, 34.8),
        (26.5, 44.5, -162.0, -135.0, 31.2),
    )
    for idx_e, (x0, x1, y0, y1, h) in enumerate(east_apts):
        _wangjing_res_slab_4sided(scope, p, x0, x1, y0, y1, h, "apt_espresso", "apt_trim", detailed=(idx_e == 0), seed=710 + idx_e)

    _cbd_curtain_tower_4sided(scope, p, 24.5, 52.0, 8.0, 46.0, 48.0, seed=701)
    _cbd_curtain_tower_4sided(scope, p, 25.5, 56.0, 58.0, 98.0, 54.0, seed=702)
    _cbd_curtain_tower_4sided(scope, p, 26.0, 58.0, 112.0, 152.0, 44.0, seed=703)
    _cbd_curtain_tower_4sided(scope, p, 64.0, 96.0, -35.0, 25.0, 51.0, seed=704)
    _cbd_curtain_tower_4sided(scope, p, 22.0, 53.0, -176.0, -163.0, 35.5, seed=707)

    # 3. Right-Horizon Modern Stepped Wangjing Residential Cluster & Glazed Retail Arcade (step_32 & step_43_se2 far-right!)
    #    Replaces the flat punch-window ivory box & blank grey park_pavilion wall on the right of Main/Offset!
    _modern_stepped_wangjing_tower(scope, p, -56.0, -32.0, 128.0, 152.0, 25.5, body_k="apt_ivory", seed=720)
    _modern_stepped_wangjing_tower(scope, p, -86.0, -62.0, 136.0, 160.0, 29.0, body_k="apt_tan", seed=721)
    # Low glazed commercial arcade with silver mullions & coping (NO blank grey wall!)
    for ry_arc, rh_arc in ((104.0, 3.6), (138.0, 3.8)):
        scope.box((-48.0, ry_arc, 0.5 * rh_arc), (52.0, 24.0, rh_arc), p["cbd_dark"])
        scope.box((-48.0, ry_arc, rh_arc + 0.12), (52.4, 24.4, 0.24), p["cbd_frame"])
        for py_r in range(int(ry_arc) - 9, int(ry_arc) + 10, 4):
            _quad_x(scope, -21.94, py_r - 1.6, py_r + 1.6, 0.45, rh_arc - 0.55,
                    p["cbd_glass"][py_r % 6], face_east=True)
            scope.box((-21.92, py_r - 1.8, 0.5 * rh_arc), (0.10, 0.08, rh_arc), p["cbd_frame"])

    # Far SSE (-Y = -178.5) & NNW (+Y = +168.5) Boulevard Horizon Seals (strictly inside [-184, +174]!)
    scope.box((-2.0, -178.5, 1.65), (62.0, 2.00, 3.30), p["horizon_park"])
    scope.box((-2.0, 168.5, 1.75), (66.0, 2.00, 3.50), p["horizon_park"])


def build_landmark(ir, root):
    """Build all Wave-2 GTA-grade C06 wj-soho Zaha Hadid three pebble towers, podiums & Wangjing CBD skyline."""
    p = _palette(ir)
    _build_wangjing_soho_complex(root, p)
    _build_wangjing_cbd_context(root, p)
