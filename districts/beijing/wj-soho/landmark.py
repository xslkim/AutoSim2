"""Wangjing SOHO (望京 SOHO) — Zaha Hadid Streamlined Three Pebble Towers & Rounded Pavilion Landmarks.

Authored in the rotated local metric frame:
  origin = (1788.0, 9372.6, 0.0), rotation_deg = 22.37
  -Y = SSE (157.63 deg) down Futong East St, -X = WSW into Wangjing SOHO forecourt & three towers,
  +X = ENE across Futong East St.

Implements:
- Smooth high-segment (72 pts/ring on Tower 3 & Pavilion, 60 pts/ring on Towers 1 & 2, smooth=True)
  parametric pebble-curve lofting for all 3 staggered Wangjing SOHO towers with fine Zaha Hadid
  laminar floor rhythm (Tower 3: 35 ribbons Z=0.16..83.4m with cleanly spaced curved '望京 SOHO'
  crown signage; Tower 2: 23 ribbons Z=0.16..43.8m; Tower 1: 18 ribbons Z=0.16..39.2m) + low
  3-story rounded white-ribbon commercial pavilion in front-right + milky frosted structural-glass
  sunken-plaza canopy monolith in front-left with softly diffused internal diagonal X-truss.
- Continuous satin-white aluminum horizontal ribbon spandrels (#eef1f5, rough=0.25) wrapping
  seamlessly around all curved corners, overhanging proud of deeply recessed dark curved strip
  glazing backed by dark interior cores & floor-slab rings.
- Complete low park/retail horizon seals on both right (ly=94..174) and far-left (lx=-204..-166)
  preserving pure open blue sky behind all three pebble towers, strictly inside safe local bounds
  lx in [-220.0, +115.0], ly in [-190.0, +180.0].
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.74, metal=0.0, emit=0.0):
        return ir.mat(
            f"WJSOHO_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Signature Wangjing SOHO continuous white aluminum horizontal ribbons (rough < 0.32 -> smooth satin!)
        "alu_ribbon": make("alu_ribbon", "#eef1f5", "paint", rough=0.25, metal=0.16),
        "alu_upper": make("alu_upper", "#e2e7ee", "paint", rough=0.27, metal=0.18),
        "alu_soffit": make("alu_soffit", "#9ba4af", "metal", rough=0.36, metal=0.32),
        "alu_coping": make("alu_coping", "#cfd5dc", "metal", rough=0.30, metal=0.48),
        "mullion_dark": make("mullion_dark", "#1d242c", "metal", rough=0.40, metal=0.52),
        "sign_soho": make("sign_soho", "#1c222a", "metal", rough=0.33, metal=0.46),
        # Milky frosted structural-glass sunken-plaza canopy monolith & subtle recessed X-truss
        "glass_frosted": make("glass_frosted", "#b7c4c1", "glass", rough=0.21, metal=0.05),
        "glass_diffuser": make("glass_diffuser", "#c4cfcc", "glass", rough=0.21, metal=0.04),
        "glass_pavilion": make("glass_pavilion", "#5b7485", "glass", rough=0.09, metal=0.08),
        "truss_subtle": make("truss_subtle", "#566064", "metal", rough=0.48, metal=0.28),
        "baffle_milky": make("baffle_milky", "#8c9795", rough=0.66),
        # Interior backing rooms & slabs (zero coplanar opaque walls on glass!)
        "interior_dark": make("interior_dark", "#141920", rough=0.84),
        "interior_slab": make("interior_slab", "#43484e", rough=0.72),
        "interior_warm": make("interior_warm", "#e8d9bc", rough=0.42, emit=0.48),
        # Surrounding Wangjing CBD context & low park/retail horizon closure
        "apt_espresso": make("apt_espresso", "#48423e", rough=0.80),
        "apt_brown_lt": make("apt_brown_lt", "#5c544e", rough=0.78),
        "apt_trim": make("apt_trim", "#c9c4bc", rough=0.74),
        "retail_stone": make("retail_stone", "#ccb094", rough=0.74),
        "retail_white": make("retail_white", "#e8e5de", rough=0.68),
        "park_pavilion": make("park_pavilion", "#95989b", rough=0.78),
        "cbd_frame": make("cbd_frame", "#9aa4ae", "metal", rough=0.36, metal=0.58),
        "cbd_dark": make("cbd_dark", "#313c47", "metal", rough=0.42, metal=0.45),
        "horizon_park": make("horizon_park", "#676b6e", rough=0.84),
        "plinth": make("plinth", "#505458", rough=0.80),
        "roof_dark": make("roof_dark", "#3d4146", rough=0.84),
    }
    p["soho_glass"] = [
        make(f"soho_glass_{i}", col, "facade_glass", rough=0.10 + 0.012 * i, metal=0.45)
        for i, col in enumerate(("#213240", "#293d4e", "#1c2b37", "#314759"))
    ]
    p["cbd_glass"] = [
        make(f"cbd_glass_{i}", col, "facade_glass", rough=0.13 + 0.015 * i, metal=0.42)
        for i, col in enumerate(("#4b667c", "#58758c", "#3f586b", "#648299"))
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


def _pebble_ring(cx, cy, a, b, yaw_rad, asym=0.22, bend=0.0, n_pts=60):
    """Generate a smooth C^inf closed CCW streamlined pebble/airfoil curve and outward unit normals."""
    c_yaw = math.cos(yaw_rad)
    s_yaw = math.sin(yaw_rad)
    pts = []
    for k in range(n_pts):
        th = 2.0 * math.pi * k / n_pts
        cu = math.cos(th)
        sv = math.sin(th)
        u = a * cu
        v = b * sv * (1.0 - asym * cu) + bend * (cu * cu - 0.5)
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


def _add_smooth_band(scope, ring_lo, ring_hi, z_lo, z_hi, mat, smooth=True):
    n = len(ring_lo)
    verts = [(x, y, z_lo) for x, y in ring_lo] + [(x, y, z_hi) for x, y in ring_hi]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    scope.mesh(verts, faces, mat, smooth=smooth)


def _add_horizontal_annulus(scope, ring_in, ring_out, z_val, mat, face_up=True):
    n = len(ring_in)
    verts = [(x, y, z_val) for x, y in ring_in] + [(x, y, z_val) for x, y in ring_out]
    if face_up:
        faces = [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]
    else:
        faces = [(n + k, k, (k + 1) % n, n + (k + 1) % n) for k in range(n)]
    scope.mesh(verts, faces, mat, smooth=False)


def _sample_ring_arc(ring_pts, ring_nrms, frac_k):
    """Smooth fractional index interpolation along a closed CCW pebble ring."""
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


def _place_curved_ring_text(
    scope, text_items, ring_pts, ring_nrms, z_val, outward_proud, mat, target_dir
):
    """Place non-mirrored 3D characters at exact arc-length intervals along a smooth curved ring."""
    n = len(ring_pts)
    tx_d, ty_d = target_dir
    best_k = max(range(n), key=lambda k: ring_nrms[k][0] * tx_d + ring_nrms[k][1] * ty_d)
    # Local segment arc length around best_k
    p_a = ring_pts[(best_k - 1) % n]
    p_b = ring_pts[(best_k + 1) % n]
    seg_arc = max(0.35, 0.5 * math.hypot(p_b[0] - p_a[0], p_b[1] - p_a[1]))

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
            depth=0.10,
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
    taper_pow=1.75,
    taper_end=0.34,
    recess_m=0.40,
    n_pts=60,
    sign_spec=None,
    transparent_glass=False,
    seed=0,
):
    """Loft a Zaha Hadid Wangjing SOHO pebble tower or rounded pavilion with fine laminar white ribbons."""
    rng = Random(seed)
    yaw_rad = math.radians(yaw_deg)
    fl_h = (z_top - z_base) / n_floors

    def ring_at_z(z_val):
        s = max(0.0, min(1.0, (z_val - z_base) / max(0.1, z_top - z_base)))
        scale = taper_end + (1.0 - taper_end) * max(0.0, 1.0 - (s ** taper_pow)) ** 0.68
        drift = s ** 1.25
        cx = cx0 + (cx_top - cx0) * drift
        cy = cy0 + (cy_top - cy0) * drift
        rot = yaw_rad + math.radians(4.0) * s
        return _pebble_ring(cx, cy, a0 * scale, b0 * scale, rot, asym=asym, bend=bend * scale, n_pts=n_pts)

    pts_g0, nrm_g0 = ring_at_z(z_base)
    pts_g0_in = _inset_ring(pts_g0, nrm_g0, -recess_m)
    _add_smooth_band(scope, pts_g0_in, pts_g0_in, 0.0, z_base + 0.32, p["plinth"], smooth=True)

    for fl in range(n_floors):
        z0 = z_base + fl * fl_h
        win_h = fl_h * 0.56
        z_win0 = z0
        z_win1 = z0 + win_h
        z_rib0 = z_win1
        z_rib1 = z0 + fl_h
        z_rib_mid = 0.55 * z_rib0 + 0.45 * z_rib1

        pts_w0, nrm_w0 = ring_at_z(z_win0)
        pts_w1, nrm_w1 = ring_at_z(z_win1)
        pts_rm, nrm_rm = ring_at_z(z_rib_mid)
        pts_r1, nrm_r1 = ring_at_z(z_rib1)

        gl_w0 = _inset_ring(pts_w0, nrm_w0, -recess_m)
        gl_w1 = _inset_ring(pts_w1, nrm_w1, -recess_m)
        core_w0 = _inset_ring(pts_w0, nrm_w0, -(recess_m + 0.50))
        core_w1 = _inset_ring(pts_w1, nrm_w1, -(recess_m + 0.50))

        # 1) Deep dark interior core wall + floor slab ring behind glass
        _add_smooth_band(scope, core_w0, core_w1, z_win0, z_win1, p["interior_dark"], smooth=True)
        _add_horizontal_annulus(scope, core_w0, gl_w0, z_win0 + 0.02, p["interior_slab"], face_up=True)

        # 2) Recessed curved dark strip glazing
        g_mat = p["glass_pavilion"] if transparent_glass else p["soho_glass"][(fl + rng.randrange(2)) % 4]
        _add_smooth_band(scope, gl_w0, gl_w1, z_win0 + 0.015, z_win1 - 0.015, g_mat, smooth=True)

        mull_step = 2 if n_floors <= 20 else 3
        for k in range(0, n_pts, mull_step):
            mx = 0.5 * (gl_w0[k][0] + gl_w1[k][0]) + 0.03 * nrm_w0[k][0]
            my = 0.5 * (gl_w0[k][1] + gl_w1[k][1]) + 0.03 * nrm_w0[k][1]
            scope.box((mx, my, 0.5 * (z_win0 + z_win1)), (0.06, 0.06, win_h - 0.02), p["mullion_dark"])

        # 3) Continuous White Aluminum Horizontal Ribbon Spandrel
        rib_nose0 = _inset_ring(pts_w1, nrm_w1, -0.03)
        rib_nose_peak = _inset_ring(pts_rm, nrm_rm, +0.04)
        rib_top_edge = _inset_ring(pts_r1, nrm_r1, -0.03)
        gl_r1 = _inset_ring(pts_r1, nrm_r1, -recess_m)

        _add_horizontal_annulus(scope, gl_w1, rib_nose0, z_rib0, p["alu_soffit"], face_up=False)
        _add_smooth_band(scope, rib_nose0, rib_nose_peak, z_rib0, z_rib_mid, p["alu_ribbon"], smooth=True)
        _add_smooth_band(scope, rib_nose_peak, rib_top_edge, z_rib_mid, z_rib1, p["alu_upper"], smooth=True)
        _add_horizontal_annulus(scope, gl_r1, rib_top_edge, z_rib1, p["alu_coping"], face_up=True)

        # Cleanly spaced curved 3D signage!
        if sign_spec and fl == sign_spec["floor_idx"]:
            _place_curved_ring_text(
                scope,
                sign_spec["items"],
                gl_w0 if transparent_glass else rib_nose_peak,
                nrm_w0 if transparent_glass else nrm_rm,
                z_val=0.5 * (z_win0 + z_win1) if transparent_glass else z_rib0,
                outward_proud=0.10 if transparent_glass else 0.16,
                mat=p["sign_soho"],
                target_dir=sign_spec["target_dir"],
            )

    pts_top, nrm_top = ring_at_z(z_top)
    r_c1 = _inset_ring(pts_top, nrm_top, -0.50)
    r_c2 = _inset_ring(pts_top, nrm_top, -1.75)
    _add_smooth_band(scope, r_c1, r_c2, z_top, z_top + 0.65, p["alu_ribbon"], smooth=True)
    scope.poly3d([(x, y, z_top + 0.65) for x, y in r_c2], p["alu_upper"])


def _build_sunken_plaza_frosted_glass_canopy(root, p):
    """Front-left milky frosted structural-glass sunken-plaza monolith (WJ_01_facade & WJ_detail_01!).

    Uses an outer frosted-glass skin + pale milky translucent inner diffuser 0.08 m behind + deeper
    (0.55 m) recessed medium-dark internal X-truss so the truss reads as a soft ghostly shadow!
    """
    scope = root
    y0, y1 = -2.40, 16.20
    x_bot = -26.40
    x_top = -25.85
    x_back = -33.20
    z0, z1 = 0.16, 6.32

    # Milky backlit inner chamber (0.88 m behind glass — zero coplanarity!)
    scope.box((-30.2, 0.5 * (y0 + y1), 0.12), (6.4, y1 - y0, 0.20), p["interior_dark"])
    scope.box((-30.0, 0.5 * (y0 + y1), z1 - 0.14), (6.8, y1 - y0 - 0.2, 0.20), p["interior_slab"])
    scope.box((-27.38, 0.5 * (y0 + y1), 0.5 * (z0 + z1)), (0.16, y1 - y0 - 0.4, z1 - z0 - 0.24), p["baffle_milky"])
    scope.box((x_back + 0.2, 0.5 * (y0 + y1), 0.5 * (z0 + z1)), (0.35, y1 - y0, z1 - z0), p["interior_dark"])

    # Deeper recessed (0.56 m behind outer glass) subtle medium-dark structural steel X-truss
    n_bays = 6
    dy = (y1 - y0) / n_bays
    for b in range(n_bays):
        ya = y0 + b * dy
        yb = ya + dy
        xb_lo = x_bot - 0.56
        xb_hi = x_top - 0.56
        xm_mid = 0.5 * (xb_lo + xb_hi)
        zm = 0.5 * (z0 + z1)
        scope.beam((xb_lo, ya, z0 + 0.12), (xb_hi, ya, z1 - 0.12), 0.14, 0.14, p["truss_subtle"])
        scope.beam((xm_mid, ya, zm), (xm_mid, yb, zm), 0.12, 0.12, p["truss_subtle"])
        scope.beam((xb_lo, ya + 0.12, z0 + 0.16), (xb_hi, yb - 0.12, z1 - 0.16), 0.12, 0.12, p["truss_subtle"])
        scope.beam((xb_lo, yb - 0.12, z0 + 0.16), (xb_hi, ya + 0.12, z1 - 0.16), 0.12, 0.12, p["truss_subtle"])
    scope.beam((x_bot - 0.56, y1, z0 + 0.12), (x_top - 0.56, y1, z1 - 0.12), 0.14, 0.14, p["truss_subtle"])

    # Inner milky translucent frosted diffuser layer 0.085 m behind outer frosted glass skin
    scope.quad(
        (x_bot - 0.085, y0 + 0.05, z0 + 0.04),
        (x_bot - 0.085, y1 - 0.05, z0 + 0.04),
        (x_top - 0.085, y1 - 0.05, z1 - 0.04),
        (x_top - 0.085, y0 + 0.05, z1 - 0.04),
        p["glass_diffuser"],
    )

    # Outer sleek frosted structural-glass skin (+X front, -Y south return, +Y north return)
    scope.quad((x_bot, y0, z0), (x_bot, y1, z0), (x_top, y1, z1), (x_top, y0, z1), p["glass_frosted"])
    scope.quad((x_back, y0, z0), (x_bot, y0, z0), (x_top, y0, z1), (x_back, y0, z1), p["glass_frosted"])
    scope.quad((x_bot, y1, z0), (x_back, y1, z0), (x_back, y1, z1), (x_top, y1, z1), p["glass_frosted"])
    scope.box((0.5 * (x_back + x_top), 0.5 * (y0 + y1), z1 + 0.07), (x_top - x_back + 0.14, y1 - y0 + 0.14, 0.14), p["alu_coping"])
    for b in range(1, n_bays):
        ym = y0 + b * dy
        scope.beam((x_bot + 0.015, ym, z0), (x_top + 0.015, ym, z1), 0.028, 0.028, p["alu_coping"])


def _build_wangjing_soho_complex(root, p):
    """Build all 3 staggered Wangjing SOHO pebble towers, 3F rounded corner pavilion & frosted glass canopy."""
    scope = root

    # 1. Front-Left Milky Frosted Structural-Glass Sunken-Plaza Canopy Monolith
    _build_sunken_plaza_frosted_glass_canopy(scope, p)

    # 2. Low 3-Story Rounded White-Ribbon Commercial Pavilion in Front-Right (低矮圆角裙房在前!)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-31.2,
        cy0=34.0,
        cx_top=-31.8,
        cy_top=33.6,
        a0=15.2,
        b0=8.8,
        yaw_deg=-68.0,
        z_base=0.16,
        z_top=10.96,
        n_floors=3,
        asym=0.26,
        bend=1.4,
        taper_pow=2.4,
        taper_end=0.86,
        recess_m=0.52,
        n_pts=72,
        sign_spec={
            "floor_idx": 2,
            "target_dir": (0.86, 0.51),
            "items": (("S", -2.1, 0.96), ("O", -0.7, 0.96), ("H", 0.7, 0.96), ("O", 2.1, 0.96)),
        },
        transparent_glass=True,
        seed=601,
    )
    for pz_g in (3.3, 6.9, 10.2):
        scope.cylinder((-31.2, 34.0, pz_g - 0.12), (-31.2, 34.0, pz_g), 4.8, p["interior_warm"], segments=18)

    # 3. Tower 2 — Foreground-Center Sweeping Asymmetric Mountain-Ridge Pebble (23 fine laminar ribbons!)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-61.5,
        cy0=35.5,
        cx_top=-63.5,
        cy_top=33.0,
        a0=28.5,
        b0=14.6,
        yaw_deg=-52.0,
        z_base=0.16,
        z_top=43.80,
        n_floors=23,
        asym=0.28,
        bend=2.6,
        taper_pow=1.55,
        taper_end=0.28,
        recess_m=0.40,
        n_pts=60,
        seed=602,
    )

    # 4. Tower 3 — Tallest Back-Left Hero Pebble Tower (35 fine laminar ribbons + spaced '望京 SOHO' crown!)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-114.0,
        cy0=36.0,
        cx_top=-115.0,
        cy_top=36.8,
        a0=28.2,
        b0=18.4,
        yaw_deg=-24.0,
        z_base=0.16,
        z_top=83.20,
        n_floors=35,
        asym=0.20,
        bend=1.5,
        taper_pow=1.82,
        taper_end=0.34,
        recess_m=0.42,
        n_pts=72,
        sign_spec={
            "floor_idx": 30,  # ~86% height across broad upper forehead so glyphs have wide arc room!
            "target_dir": (0.94, -0.34),
            "items": (
                ("望", -7.8, 2.55),
                ("京", -4.7, 2.55),
                ("S", -1.2, 2.25),
                ("O", 1.5, 2.25),
                ("H", 4.3, 2.25),
                ("O", 7.0, 2.25),
            ),
        },
        seed=603,
    )

    # 5. Tower 1 — Back-Right Third Streamlined Pebble Dome (18 fine laminar ribbons!)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-73.0,
        cy0=93.5,
        cx_top=-74.0,
        cy_top=92.5,
        a0=25.0,
        b0=15.2,
        yaw_deg=-38.0,
        z_base=0.16,
        z_top=39.20,
        n_floors=18,
        asym=0.22,
        bend=1.6,
        taper_pow=1.65,
        taper_end=0.30,
        recess_m=0.40,
        n_pts=60,
        seed=604,
    )


def _cbd_curtain_tower(scope, p, x0, x1, y0, y1, h, seed=0):
    """Modern Wangjing CBD glass-and-aluminum office tower with horizontal floor fins & mullions."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p["cbd_dark"])
    scope.box((cx, cy, 0.22), (w + 0.24, d + 0.24, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.25), (w + 0.32, d + 0.32, 0.50), p["cbd_frame"])
    scope.box((cx, cy, h + 1.25), (w * 0.56, d * 0.52, 1.50), p["cbd_dark"])

    fl_h = 3.60
    n_fl = max(4, int((h - 1.0) // fl_h))
    for fl in range(n_fl):
        zf0 = 0.90 + fl * fl_h
        if zf0 + 2.75 < h - 0.3:
            gmat = p["cbd_glass"][(fl + rng.randrange(2)) % 4]
            _quad_x(scope, x0 - 0.06, y0 + 0.4, y1 - 0.4, zf0, zf0 + 2.65, gmat, face_east=False)
            _quad_x(scope, x1 + 0.06, y0 + 0.4, y1 - 0.4, zf0, zf0 + 2.65, gmat, face_east=True)
            _quad_y(scope, x0 + 0.4, x1 - 0.4, y0 - 0.06, zf0, zf0 + 2.65, gmat, face_south=True)
            _quad_y(scope, x0 + 0.4, x1 - 0.4, y1 + 0.06, zf0, zf0 + 2.65, gmat, face_south=False)
            scope.box((cx, cy, zf0 + 2.85), (w + 0.18, d + 0.18, 0.22), p["cbd_frame"])

    for k in range(max(4, int(d // 2.4)) + 1):
        my = y0 + d * k / max(4, int(d // 2.4))
        scope.box((x0 - 0.08, my, 0.5 * h), (0.12, 0.09, h), p["cbd_frame"])
    for k in range(max(4, int(w // 2.4)) + 1):
        mx = x0 + w * k / max(4, int(w // 2.4))
        scope.box((mx, y0 - 0.08, 0.5 * h), (0.09, 0.12, h), p["cbd_frame"])


def _build_wangjing_cbd_context(root, p):
    """East-side stepped dark-brown apartments (WJ_01_axis), CBD towers & 100% pure-sky right/left horizon seals."""
    scope = root

    # 1. East Side of Futong East St (lx in [+22.5, +54.0], WJ_01_axis left side!)
    scope.box((30.0, -22.0, 4.30), (14.5, 24.0, 8.60), p["retail_stone"])
    scope.box((23.1, -22.0, 2.15), (1.2, 22.0, 4.10), p["retail_white"])
    scope.box((30.0, -22.0, 8.75), (14.9, 24.4, 0.30), p["apt_trim"])
    for ry in (-30.0, -24.5, -19.0, -13.5):
        _quad_x(scope, 22.44, ry - 2.1, ry + 2.1, 0.45, 3.85, p["glass_pavilion"], face_east=False)
        _quad_x(scope, 22.68, ry - 2.1, ry + 2.1, 4.75, 7.85, p["cbd_glass"][1], face_east=False)

    east_apts = (
        (24.0, 42.0, -92.0, -38.0, 38.4),
        (25.5, 43.5, -132.0, -95.0, 34.8),
        (26.5, 44.5, -162.0, -135.0, 31.2),
    )
    for x0, x1, y0, y1, h in east_apts:
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        w, d = x1 - x0, y1 - y0
        scope.box((cx, cy, 0.5 * h), (w, d, h), p["apt_espresso"])
        scope.box((cx, cy, h + 0.18), (w + 0.24, d + 0.24, 0.36), p["apt_trim"])
        n_cores = max(2, int(d // 16.0))
        for kc in range(n_cores):
            core_y = y0 + (kc + 0.5) * (d / n_cores)
            scope.box((x0 + 2.4, core_y, 0.5 * (h + 3.2)), (5.2, 4.2, h + 3.2), p["apt_brown_lt"])
            scope.box((x0 + 2.4, core_y, h + 3.32), (5.5, 4.5, 0.24), p["apt_trim"])
        n_wy = max(5, int(d // 3.6))
        step_y = d / n_wy
        n_fl = int((h - 1.5) // 2.85)
        for kw in range(n_wy):
            wy = y0 + (kw + 0.5) * step_y
            for fl in range(n_fl):
                zf = 1.40 + fl * 2.85
                scope.box((x0 - 0.04, wy, zf + 0.75), (0.08, 1.55, 1.50), p["apt_trim"])
                _quad_x(scope, x0 - 0.09, wy - 0.68, wy + 0.68, zf + 0.08, zf + 1.42, p["soho_glass"][(fl + kw) % 4], face_east=False)

    _cbd_curtain_tower(scope, p, 24.5, 52.0, 8.0, 46.0, 48.0, seed=701)
    _cbd_curtain_tower(scope, p, 25.5, 56.0, 58.0, 98.0, 54.0, seed=702)
    _cbd_curtain_tower(scope, p, 26.0, 58.0, 112.0, 154.0, 44.0, seed=703)
    _cbd_curtain_tower(scope, p, 64.0, 98.0, -35.0, 25.0, 52.0, seed=704)

    # 2. Far SSE (-Y) Boulevard Horizon Closure
    _cbd_curtain_tower(scope, p, -56.0, -20.0, -172.0, -132.0, 46.0, seed=705)
    _cbd_curtain_tower(scope, p, -48.0, -18.0, -118.0, -68.0, 38.0, seed=706)
    _cbd_curtain_tower(scope, p, 22.0, 54.0, -183.0, -165.0, 36.0, seed=707)
    scope.box((-2.0, -184.7, 1.80), (62.0, 2.00, 3.60), p["horizon_park"])
    scope.box((-2.0, 174.7, 1.90), (68.0, 2.00, 3.80), p["horizon_park"])

    # 3. Continuous Low Right-Horizon Seal (ly in [94.0, 174.0], lx in [-162.0, -18.5], Z = 0..4.2 m)
    # Replaces seed=708 so 100% of the right ground horizon is sealed while PURE OPEN BLUE SKY frames
    # the right of Tower 1 & the rounded pavilion just like WJ_01_facade!
    scope.box((-32.5, 105.0, 1.75), (22.0, 18.0, 3.50), p["park_pavilion"])
    scope.box((-32.5, 105.0, 3.60), (22.4, 18.4, 0.22), p["apt_trim"])
    scope.box((-88.0, 144.5, 2.10), (138.0, 57.5, 4.20), p["park_pavilion"])
    scope.box((-88.0, 144.5, 4.32), (138.4, 57.9, 0.24), p["apt_trim"])
    for py_r in range(118, 172, 9):
        _quad_x(scope, -18.92, py_r - 2.6, py_r + 2.6, 0.85, 3.45, p["soho_glass"][1], face_east=True)

    # 4. Varied Low Far-Left & WSW Park/Urban Roofs behind Winter Trees (lx in [-205.0, -162.0], Z = 0..6.4 m)
    # Articulates the far-left horizon into stepped low pavilions instead of a single flat grey wall!
    wsw_pavilions = (
        (-204.0, -172.0, -142.0, -72.0, 10.5, "cbd_dark"),
        (-196.0, -166.0, -66.0, -34.0, 4.6, "park_pavilion"),
        (-202.0, -172.0, -32.0, -10.0, 6.2, "cbd_dark"),
        (-192.0, -164.0, -8.0, 14.0, 4.4, "retail_stone"),
        (-204.0, -174.0, 16.0, 96.0, 5.8, "horizon_park"),
        (-204.0, -168.0, 98.0, 165.0, 6.8, "cbd_dark"),
    )
    for x0, x1, y0, y1, h, mk in wsw_pavilions:
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        scope.box((cx, cy, 0.5 * h), (x1 - x0, y1 - y0, h), p[mk])
        scope.box((cx, cy, h + 0.14), (x1 - x0 + 0.3, y1 - y0 + 0.3, 0.28), p["apt_trim"])
        if -68.0 <= y0 <= 15.0:
            _quad_x(scope, x1 + 0.06, y0 + 2.0, y1 - 2.0, 1.2, h - 0.8, p["soho_glass"][2], face_east=True)


def build_landmark(ir, root):
    """Build all C06 wj-soho Wangjing SOHO three pebble towers, rounded pavilion, and CBD context."""
    p = _palette(ir)
    _build_wangjing_soho_complex(root, p)
    _build_wangjing_cbd_context(root, p)
