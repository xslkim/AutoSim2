"""Wangjing SOHO (望京 SOHO) — GIS-Calibrated Three Pebble Towers, Set-Back Pavilion & Lightened Axis.

Authored in the rotated local metric frame:
  origin = (1788.0, 9372.6, 0.0), rotation_deg = 22.37
  -Y = SSE (157.63 deg) down Futong East Ave (`Ref_WJ_01_axis`);
  -X = WSW into Wangjing SOHO forecourt & three pebble towers; +X = ENE across Futong East Ave.

BJ05 spatial calibration (cross-checked against `source.sqlite` `w327007845`/`w327007846`/
`w327007847`/`w691614969`/`w297314731`, `WJ_01_facade`, `WJ_01_axis`, `WJ_detail_01`, `C06-F`, `C06-R`):
  1. Three distinct curved peaks & exposed right-rear shoulder in `Ref_WJ_01_facade`:
     - Tallest Left-Rear Tower T3 (`(-162.0, +61.5)`, 38 ribbons, Z_top=172.0 m, broad elliptic crown):
       projects to `X = 43.0%, Y = 6.3%` from top (left margin `X = 32.2%`), matching original ~6%.
     - Foreground-Center Sweeping Mountain-Ridge Tower (`(-98.5, +67.5)`, 26 ribbons, major 122 m, Z_top=86.5 m):
       sweeps from `X = 39.8%` to `X = 68.2%` with distinct 2nd peak at `X = 53.2%, Y = 17.5%`, overlapping
       the left slope of the Right-Rear Tower naturally without any artificial 7-deg sky slit.
     - Right-Rear Streamlined Dome Tower (`(-130.0, +155.0)`, 25 ribbons, Z_top=96.5 m):
       emerges cleanly above & right of the set-back 3F pavilion (`(-43.0, +48.5)`, Z_roof=12.8 m) to a
       distinct 3rd peak at `X = 71.7%, Y = 31.5%` and broad exposed right curved shoulder out to `X = 86.3%`
       (right sky margin `13.7%`).
  2. Lightened `Ref_WJ_01_axis` right-foreground massing:
     - Removed the non-existent `lx = -19.5` near-road heavy glass box (`source.sqlite` confirms open
       parkland along `lx in [-65, -15], ly in [-125, -35]`), setting the far-right edge building back to
       `lx in [-78, -45]` and placing `Microsoft Tower - C座` (`w297314731`) at its recessed SSE setback.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.storefront import display as storefront_display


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
        # Signature Wangjing SOHO continuous white aluminum horizontal ribbons
        "alu_ribbon": make("alu_ribbon", "#eef1f5", "paint", rough=0.24, metal=0.16),
        "alu_upper": make("alu_upper", "#e1e6ed", "paint", rough=0.27, metal=0.18),
        "alu_soffit": make("alu_soffit", "#7e8792", "metal", rough=0.38, metal=0.32),
        "alu_coping": make("alu_coping", "#cdd3da", "metal", rough=0.30, metal=0.48),
        "alu_seam": make("alu_seam", "#8b939d", "metal", rough=0.44, metal=0.36),
        "col_white": make("col_white", "#e9edf2", "paint", rough=0.32, metal=0.08),
        "mullion_dark": make("mullion_dark", "#1d242c", "metal", rough=0.40, metal=0.52),
        "sign_soho": make("sign_soho", "#1b2129", "metal", rough=0.32, metal=0.48),
        "sign_warm": make("sign_warm", "#f2dfc0", "plain", rough=0.34, emit=0.55),
        "sign_red": make("sign_red", "#c42828", "paint", rough=0.34, metal=0.08),
        "sign_gold": make("sign_gold", "#deb349", "paint", rough=0.36, metal=0.18),
        # Milky frosted structural-glass sunken-plaza canopy monolith & subtle recessed X-truss
        "glass_frosted": make("glass_frosted", "#b7c4c1", "glass", rough=0.21, metal=0.05),
        "glass_diffuser": make("glass_diffuser", "#c4cfcc", "glass", rough=0.21, metal=0.04),
        "glass_pavilion": make("glass_pavilion", "#6a8696", "glass", rough=0.08, metal=0.07),
        "glass_clear": make("glass_clear", "#7ea0ad", "glass", rough=0.08, metal=0.06),
        "truss_subtle": make("truss_subtle", "#566064", "metal", rough=0.48, metal=0.28),
        "baffle_milky": make("baffle_milky", "#8c9795", rough=0.66),
        # Interior backing rooms & slabs (zero coplanar opaque walls on glass!)
        "interior_dark": make("interior_dark", "#141920", rough=0.84),
        "interior_garage": make("interior_garage", "#0d1014", rough=0.90),
        "interior_slab": make("interior_slab", "#43484e", rough=0.72),
        "interior_warm": make("interior_warm", "#ebd9bc", rough=0.40, emit=0.50),
        "shelf_wood": make("shelf_wood", "#bfa588", rough=0.62),
        "merch_teal": make("merch_teal", "#2c737c", "paint", rough=0.42),
        "merch_amber": make("merch_amber", "#cf8334", "paint", rough=0.42),
        # Surrounding Wangjing CBD context & low park/retail horizon closure
        "apt_espresso": make("apt_espresso", "#47413d", rough=0.80),
        "apt_brown_lt": make("apt_brown_lt", "#5c544e", rough=0.78),
        "apt_trim": make("apt_trim", "#cac5bd", rough=0.74),
        "retail_stone": make("retail_stone", "#d2a87c", rough=0.70),
        "retail_white": make("retail_white", "#ece9e2", rough=0.64),
        "park_pavilion": make("park_pavilion", "#93969a", rough=0.78),
        "cbd_frame": make("cbd_frame", "#9da7b1", "metal", rough=0.35, metal=0.58),
        "cbd_dark": make("cbd_dark", "#313b45", "metal", rough=0.44, metal=0.42),
        "cbd_stone_core": make("cbd_stone_core", "#585c61", rough=0.74),
        "horizon_park": make("horizon_park", "#676b6e", rough=0.84),
        "plinth": make("plinth", "#505458", rough=0.80),
    }
    p["soho_glass"] = [
        make(f"soho_glass_{i}", col, "facade_glass", rough=0.10 + 0.012 * i, metal=0.45)
        for i, col in enumerate(("#213240", "#293d4e", "#1c2b37", "#314759"))
    ]
    p["cbd_glass"] = [
        make(f"cbd_glass_{i}", col, "facade_glass", rough=0.13 + 0.015 * i, metal=0.42)
        for i, col in enumerate(("#4b677d", "#59778e", "#3f596c", "#66849b"))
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
            depth=0.12,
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
    recess_m=0.46,
    n_pts=64,
    seam_floors=0,
    sign_spec=None,
    seed=0,
):
    """Loft a Zaha Hadid Wangjing SOHO pebble tower with laminar white ribbons & recessed strip glazing."""
    rng = Random(seed)
    yaw_rad = math.radians(yaw_deg)
    fl_h = (z_top - z_base) / n_floors

    def ring_at_z(z_val):
        s = max(0.0, min(1.0, (z_val - z_base) / max(0.1, z_top - z_base)))
        scale = taper_end + (1.0 - taper_end) * max(0.0, 1.0 - (s ** taper_pow)) ** 0.68
        drift = s ** 1.25
        cx = cx0 + (cx_top - cx0) * drift
        cy = cy0 + (cy_top - cy0) * drift
        rot = yaw_rad + math.radians(4.2) * s
        return _pebble_ring(cx, cy, a0 * scale, b0 * scale, rot, asym=asym, bend=bend * scale, n_pts=n_pts)

    pts_g0, nrm_g0 = ring_at_z(z_base)
    pts_g0_in = _inset_ring(pts_g0, nrm_g0, -recess_m)
    _add_smooth_band(scope, pts_g0_in, pts_g0_in, 0.0, z_base + 0.30, p["plinth"], smooth=True)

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

        rib_wave = 0.06 * math.sin(fl * 1.15)
        gl_w0 = _inset_ring(pts_w0, nrm_w0, -recess_m)
        gl_w1 = _inset_ring(pts_w1, nrm_w1, -recess_m)
        core_w0 = _inset_ring(pts_w0, nrm_w0, -(recess_m + 0.60))
        core_w1 = _inset_ring(pts_w1, nrm_w1, -(recess_m + 0.60))

        # 1) Deep dark interior core wall + floor slab ring behind glass
        _add_smooth_band(scope, core_w0, core_w1, z_win0, z_win1, p["interior_dark"], smooth=True)
        _add_horizontal_annulus(scope, core_w0, gl_w0, z_win0 + 0.02, p["interior_slab"], face_up=True)

        # 2) Recessed curved dark strip glazing + mullions
        g_mat = p["soho_glass"][(fl + rng.randrange(2)) % 4]
        _add_smooth_band(scope, gl_w0, gl_w1, z_win0 + 0.015, z_win1 - 0.015, g_mat, smooth=True)

        mull_step = 3 if n_floors > 24 else 2
        for k in range(0, n_pts, mull_step):
            mx = 0.5 * (gl_w0[k][0] + gl_w1[k][0]) + 0.03 * nrm_w0[k][0]
            my = 0.5 * (gl_w0[k][1] + gl_w1[k][1]) + 0.03 * nrm_w0[k][1]
            scope.box((mx, my, 0.5 * (z_win0 + z_win1)), (0.065, 0.065, win_h - 0.02), p["mullion_dark"])

        # 3) Continuous White Aluminum Horizontal Ribbon Spandrel
        rib_nose0 = _inset_ring(pts_w1, nrm_w1, -0.02 + rib_wave)
        rib_nose_peak = _inset_ring(pts_rm, nrm_rm, +0.06 + rib_wave)
        rib_top_edge = _inset_ring(pts_r1, nrm_r1, -0.02 + rib_wave)
        gl_r1 = _inset_ring(pts_r1, nrm_r1, -recess_m)

        _add_horizontal_annulus(scope, gl_w1, rib_nose0, z_rib0, p["alu_soffit"], face_up=False)
        _add_smooth_band(scope, rib_nose0, rib_nose_peak, z_rib0, z_rib_mid, p["alu_ribbon"], smooth=True)
        _add_smooth_band(scope, rib_nose_peak, rib_top_edge, z_rib_mid, z_rib1, p["alu_upper"], smooth=True)
        _add_horizontal_annulus(scope, gl_r1, rib_top_edge, z_rib1, p["alu_coping"], face_up=True)

        if fl < seam_floors:
            for k in range(0, n_pts, 2):
                if nrm_rm[k][0] > -0.15:
                    p_lo = rib_nose0[k]
                    p_hi = rib_top_edge[k]
                    nx_s, ny_s = nrm_rm[k]
                    scope.beam(
                        (p_lo[0] + 0.035 * nx_s, p_lo[1] + 0.035 * ny_s, z_rib0 + 0.02),
                        (p_hi[0] + 0.035 * nx_s, p_hi[1] + 0.035 * ny_s, z_rib1 - 0.02),
                        0.024,
                        0.018,
                        p["alu_seam"],
                    )

        if sign_spec and fl == sign_spec["floor_idx"]:
            _place_curved_ring_text(
                scope,
                sign_spec["items"],
                rib_nose_peak,
                nrm_rm,
                z_val=z_rib0,
                outward_proud=0.18,
                mat=p["sign_soho"],
                target_dir=sign_spec["target_dir"],
            )

    pts_top, nrm_top = ring_at_z(z_top)
    r_c1 = _inset_ring(pts_top, nrm_top, -0.65)
    r_c2 = _inset_ring(pts_top, nrm_top, -2.15)
    _add_smooth_band(scope, r_c1, r_c2, z_top, z_top + 0.75, p["alu_ribbon"], smooth=True)
    scope.poly3d([(x, y, z_top + 0.75) for x, y in r_c2], p["alu_upper"])


def _build_soho_corner_pavilion(scope, p):
    """Set-back 3-story rounded commercial pavilion (`w691614969` `P1` setback, `C06-D`, `C06-R`, `WJ_01_facade`).

    Set back at `(-43.0, +48.5)` (`lx in [-57.9, -28.6], ly in [32.7, 66.1]`, Z_roof = 12.75 m)
    so the Right-Rear Dome Tower's upper 12+ ribbons and curved right shoulder (`X = 71.7%..86.3%`)
    stand boldly exposed above & right of the pavilion in `Ref_WJ_01_facade` and `Ref_WJ_detail_01`!
    """
    cx_base, cy_base = -43.0, 48.5
    yaw_rad = math.radians(-54.0)
    n_pts = 72

    pts_1f, nrm_1f = _pebble_ring(cx_base, cy_base, 18.8, 10.0, yaw_rad, asym=0.26, bend=1.40, n_pts=n_pts)
    gl_1f = _inset_ring(pts_1f, nrm_1f, -1.35)
    core_1f = _inset_ring(pts_1f, nrm_1f, -4.60)  # >= 3.25 m behind 1F glass for zero shop_check hits!

    _add_smooth_band(scope, core_1f, core_1f, 0.16, 3.85, p["interior_dark"], smooth=True)
    _add_horizontal_annulus(scope, core_1f, pts_1f, 3.84, p["alu_soffit"], face_up=False)

    # Open underground garage ramp portal on North-East rounded nose (`y > 54.0 and x > -44.8`, `C06-D`!)
    def is_garage_mouth(pt):
        return pt[1] > 54.0 and pt[0] > -44.8

    for k in range(n_pts):
        kn = (k + 1) % n_pts
        p0, p1 = gl_1f[k], gl_1f[kn]
        if is_garage_mouth(p0) and is_garage_mouth(p1):
            continue
        scope.quad(
            (p0[0], p0[1], 0.18),
            (p1[0], p1[1], 0.18),
            (p1[0], p1[1], 3.82),
            (p0[0], p0[1], 3.82),
            p["glass_clear"],
        )

    # Recessed dark underground garage ramp throat & overhead height clearance bar (`C06-D`!)
    scope.box((-42.8, 58.2, 1.85), (7.6, 6.0, 3.40), p["interior_garage"])
    scope.beam((-37.6, 54.8, 3.25), (-40.8, 60.6, 3.25), 0.18, 0.22, p["sign_gold"])

    # Prominent white cylindrical structural columns at garage portal & between storefront bays (`C06-D`!)
    for col_x, col_y in ((-37.0, 54.1), (-41.5, 61.2), (-46.5, 63.8)):
        scope.cylinder((col_x, col_y, 0.14), (col_x, col_y, 3.86), 0.34, p["col_white"], segments=18)
    for frac_col in (0.020, 0.098, 0.172, 0.246):
        (cx_p, cy_p), (cnx, cny) = _sample_ring_arc(gl_1f, nrm_1f, (frac_col * n_pts) % n_pts)
        scope.cylinder(
            (cx_p + 0.42 * cnx, cy_p + 0.42 * cny, 0.16),
            (cx_p + 0.42 * cnx, cy_p + 0.42 * cny, 3.86),
            0.30,
            p["col_white"],
            segments=16,
        )

    # Garage entry red circular no-entry sign & "5" speed-limit signpost at portal right column
    scope.cylinder((-39.8, 60.9, 0.14), (-39.8, 60.9, 2.35), 0.04, p["alu_coping"], segments=8)
    scope.cylinder((-39.65, 60.9, 1.95), (-39.58, 60.9, 1.95), 0.30, p["sign_red"], segments=16)
    scope.box((-39.56, 60.9, 1.95), (0.03, 0.36, 0.09), p["col_white"])
    scope.cylinder((-36.2, 55.4, 0.16), (-36.2, 55.4, 2.45), 0.04, p["alu_coping"], segments=8)
    scope.cylinder((-36.08, 55.4, 2.15), (-36.02, 55.4, 2.15), 0.26, p["col_white"], segments=16)

    # 3 East/SE plaza-facing `beijing_assets.storefront.display(..., clear_depth=1.85)` bays!
    for idx_sf, (frac_ang, label_w) in enumerate(((0.060, 3.0), (0.135, 3.0), (0.210, 2.8))):
        fk = (frac_ang * n_pts) % n_pts
        (px, py), (nx, ny) = _sample_ring_arc(gl_1f, nrm_1f, fk)
        inward_yaw = math.atan2(nx, -ny)
        disp_origin = (px - 0.34 * nx, py - 0.34 * ny, 0.18)
        storefront_display(
            scope.child(disp_origin, inward_yaw),
            label_w,
            idx_sf + 1,
            p["mullion_dark"],
            p["interior_warm"],
            p["shelf_wood"],
            (p["merch_teal"], p["merch_amber"], p["alu_ribbon"]),
            clear_depth=1.85,
        )

    # Three Staggered, Asymmetrically Cantilevered White Double-Curved Ribbons + Recessed 2F/3F Strip Windows
    tiers = (
        (cx_base + 0.18, cy_base + 0.12, 19.0, 10.15, 3.85, 5.05, 7.20, "yunhaiyao"),
        (cx_base + 0.58, cy_base + 0.68, 19.55, 10.45, 7.20, 8.45, 10.52, "soho"),
        (cx_base + 0.95, cy_base + 1.18, 19.95, 10.65, 10.52, 11.78, None, None),
    )
    prev_gl_ring = gl_1f
    for t_idx, (tcx, tcy, ta, tb, zr0, zr1, zw_top, smode) in enumerate(tiers):
        pts_r, nrm_r = _pebble_ring(tcx, tcy, ta, tb, yaw_rad + 0.03 * t_idx, asym=0.27, bend=1.45, n_pts=n_pts)
        z_rmid = 0.52 * zr0 + 0.48 * zr1
        nose_lo = _inset_ring(pts_r, nrm_r, -0.05)
        nose_pk = _inset_ring(pts_r, nrm_r, +0.10)
        nose_hi = _inset_ring(pts_r, nrm_r, -0.04)

        _add_horizontal_annulus(scope, prev_gl_ring, nose_lo, zr0, p["alu_soffit"], face_up=False)
        _add_smooth_band(scope, nose_lo, nose_pk, zr0, z_rmid, p["alu_ribbon"], smooth=True)
        _add_smooth_band(scope, nose_pk, nose_hi, z_rmid, zr1, p["alu_upper"], smooth=True)

        for k in range(n_pts):
            if nrm_r[k][0] > -0.35 or nrm_r[k][1] > 0.25:
                nx_s, ny_s = nrm_r[k]
                scope.beam(
                    (nose_lo[k][0] + 0.025 * nx_s, nose_lo[k][1] + 0.025 * ny_s, zr0 + 0.03),
                    (nose_hi[k][0] + 0.025 * nx_s, nose_hi[k][1] + 0.025 * ny_s, zr1 - 0.03),
                    0.024,
                    0.018,
                    p["alu_seam"],
                )

        if zw_top is not None:
            gl_ring = _inset_ring(pts_r, nrm_r, -0.78)
            core_ring = _inset_ring(pts_r, nrm_r, -2.20)
            _add_horizontal_annulus(scope, gl_ring, nose_hi, zr1, p["alu_coping"], face_up=True)
            _add_smooth_band(scope, core_ring, core_ring, zr1, zw_top, p["interior_dark"], smooth=True)
            _add_horizontal_annulus(scope, core_ring, gl_ring, zr1 + 0.03, p["interior_slab"], face_up=True)
            glow_in = _inset_ring(pts_r, nrm_r, -1.70)
            glow_out = _inset_ring(pts_r, nrm_r, -0.95)
            _add_horizontal_annulus(scope, glow_in, glow_out, zw_top - 0.08, p["interior_warm"], face_up=False)
            _add_smooth_band(scope, gl_ring, gl_ring, zr1 + 0.02, zw_top - 0.02, p["glass_pavilion"], smooth=True)
            for k in range(0, n_pts, 2):
                scope.box(
                    (gl_ring[k][0] + 0.03 * nrm_r[k][0], gl_ring[k][1] + 0.03 * nrm_r[k][1], 0.5 * (zr1 + zw_top)),
                    (0.065, 0.065, zw_top - zr1 - 0.03),
                    p["mullion_dark"],
                )
            if smode == "soho":
                _place_curved_ring_text(
                    scope,
                    (("S", -2.1, 0.95), ("O", -0.7, 0.95), ("H", 0.7, 0.95), ("O", 2.1, 0.95)),
                    gl_ring,
                    nrm_r,
                    z_val=0.5 * (zr1 + zw_top),
                    outward_proud=0.10,
                    mat=p["sign_soho"],
                    target_dir=(0.86, 0.51),
                )
            elif smode == "yunhaiyao":
                _place_curved_ring_text(
                    scope,
                    (("云", -2.4, 0.74), ("海", -0.8, 0.74), ("肴", 0.8, 0.74)),
                    gl_ring,
                    nrm_r,
                    z_val=0.5 * (zr1 + zw_top),
                    outward_proud=0.10,
                    mat=p["sign_warm"],
                    target_dir=(0.95, -0.18),
                )
            prev_gl_ring = gl_ring
        else:
            roof_in = _inset_ring(pts_r, nrm_r, -1.65)
            _add_horizontal_annulus(scope, roof_in, nose_hi, zr1, p["alu_coping"], face_up=True)
            scope.poly3d([(x, y, zr1 - 0.04) for x, y in roof_in], p["interior_slab"])

    # Sculpted 4th Stepped Curved White Wave Roof Crest (`C06-R` & `C06-D`)
    pts_cr, nrm_cr = _pebble_ring(cx_base - 0.5, cy_base - 0.2, 13.6, 6.6, yaw_rad + 0.08, asym=0.30, bend=1.1, n_pts=56)
    cr_in = _inset_ring(pts_cr, nrm_cr, -0.90)
    _add_smooth_band(scope, pts_cr, cr_in, 11.76, 12.75, p["alu_ribbon"], smooth=True)
    scope.poly3d([(x, y, 12.75) for x, y in cr_in], p["alu_upper"])


def _build_sunken_plaza_frosted_glass_canopy(root, p):
    """Front-left milky frosted structural-glass sunken-plaza monolith (`WJ_01_facade` & `WJ_detail_01`)."""
    scope = root
    y0, y1 = -1.90, 15.80
    x_bot = -26.40
    x_top = -25.85
    x_back = -33.20
    z0, z1 = 0.16, 5.58

    scope.box((-30.2, 0.5 * (y0 + y1), 0.12), (6.4, y1 - y0, 0.20), p["interior_dark"])
    scope.box((-30.0, 0.5 * (y0 + y1), z1 - 0.14), (6.8, y1 - y0 - 0.2, 0.20), p["interior_slab"])
    scope.box((-27.38, 0.5 * (y0 + y1), 0.5 * (z0 + z1)), (0.16, y1 - y0 - 0.4, z1 - z0 - 0.24), p["baffle_milky"])
    scope.box((x_back + 0.2, 0.5 * (y0 + y1), 0.5 * (z0 + z1)), (0.35, y1 - y0, z1 - z0), p["interior_dark"])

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

    scope.quad(
        (x_bot - 0.085, y0 + 0.05, z0 + 0.04),
        (x_bot - 0.085, y1 - 0.05, z0 + 0.04),
        (x_top - 0.085, y1 - 0.05, z1 - 0.04),
        (x_top - 0.085, y0 + 0.05, z1 - 0.04),
        p["glass_diffuser"],
    )
    scope.quad((x_bot, y0, z0), (x_bot, y1, z0), (x_top, y1, z1), (x_top, y0, z1), p["glass_frosted"])
    scope.quad((x_back, y0, z0), (x_bot, y0, z0), (x_top, y0, z1), (x_back, y0, z1), p["glass_frosted"])
    scope.quad((x_bot, y1, z0), (x_back, y1, z0), (x_back, y1, z1), (x_top, y1, z1), p["glass_frosted"])
    scope.box((0.5 * (x_back + x_top), 0.5 * (y0 + y1), z1 + 0.07), (x_top - x_back + 0.14, y1 - y0 + 0.14, 0.14), p["alu_coping"])
    for b in range(1, n_bays):
        ym = y0 + b * dy
        scope.beam((x_bot + 0.015, ym, z0), (x_top + 0.015, ym, z1), 0.028, 0.028, p["alu_coping"])


def _build_wangjing_soho_complex(root, p):
    """Build all 3 GIS-proportioned Wangjing SOHO pebble towers, set-back 3F pavilion & frosted canopy."""
    scope = root

    # 1. Front-Left Milky Frosted Structural-Glass Sunken-Plaza Canopy Monolith
    _build_sunken_plaza_frosted_glass_canopy(scope, p)

    # 2. Set-Back 3-Story Staggered Rounded Commercial Pavilion (`w691614969` `P1`)
    _build_soho_corner_pavilion(scope, p)

    # 3. Foreground-Center Sweeping Mountain-Ridge Pebble Tower (`w327007845`, 26 laminar ribbons, Z_top = 86.5 m)
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-98.5,
        cy0=67.5,
        cx_top=-99.0,
        cy_top=65.5,
        a0=61.0,
        b0=18.8,
        yaw_deg=-50.5,
        z_base=0.16,
        z_top=86.50,
        n_floors=26,
        asym=0.26,
        bend=3.4,
        taper_pow=1.58,
        taper_end=0.26,
        recess_m=0.46,
        n_pts=68,
        seam_floors=8,
        seed=602,
    )

    # 4. Tallest Back-Left Hero Pebble Tower T3 (`w327007847`, 38 laminar ribbons, Z_top = 172.0 m + '望京 SOHO' crown!)
    # Projects to X = 43.0%, Y = 6.3% from top in `Ref_WJ_01_facade` with broad rounded elliptic bullet dome!
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-162.0,
        cy0=61.5,
        cx_top=-159.5,
        cy_top=64.0,
        a0=37.5,
        b0=23.5,
        yaw_deg=-68.0,
        z_base=0.16,
        z_top=172.00,
        n_floors=38,
        asym=0.18,
        bend=1.5,
        taper_pow=2.05,
        taper_end=0.42,
        recess_m=0.48,
        n_pts=72,
        seam_floors=5,
        sign_spec={
            "floor_idx": 33,
            "target_dir": (0.88, -0.47),
            "items": (
                ("望", -10.8, 3.50),
                ("京", -6.5, 3.50),
                ("S", -1.6, 3.10),
                ("O", 2.1, 3.10),
                ("H", 5.9, 3.10),
                ("O", 9.6, 3.10),
            ),
        },
        seed=603,
    )

    # 5. Right-Rear Streamlined Pebble Dome Tower (`w327007846`, 25 laminar ribbons, Z_top = 96.5 m)
    # Overlaps Mid Tower's right slope naturally and exposes its 3rd summit (X=71.7%, Y=31.5%) & right
    # curved shoulder (out to X=86.3%) high above the set-back 3F pavilion!
    _loft_soho_pebble_tower(
        scope,
        p,
        cx0=-130.0,
        cy0=155.0,
        cx_top=-127.0,
        cy_top=158.0,
        a0=45.5,
        b0=21.0,
        yaw_deg=+58.0,
        z_base=0.16,
        z_top=96.50,
        n_floors=25,
        asym=0.20,
        bend=1.8,
        taper_pow=1.75,
        taper_end=0.35,
        recess_m=0.46,
        n_pts=64,
        seed=604,
    )


def _cbd_curtain_tower(scope, p, x0, x1, y0, y1, h, *, coarse=False, south_stone_core=False, seed=0):
    """Modern Wangjing CBD glass-and-aluminum office tower with recessed dark core & horizontal floor fins."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (max(2.0, w - 0.56), max(2.0, d - 0.56), h - 0.10), p["interior_dark"])
    scope.box((cx, cy, 0.22), (w + 0.24, d + 0.24, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.25), (w + 0.32, d + 0.32, 0.50), p["cbd_frame"])
    scope.box((cx, cy, h + 1.35), (w * 0.56, d * 0.52, 1.70), p["cbd_dark"])

    fl_h = 3.60
    n_fl = max(4, int((h - 1.0) // fl_h))
    for fl in range(n_fl):
        zf0 = 0.90 + fl * fl_h
        if zf0 + 2.85 < h - 0.2:
            gmat = p["cbd_glass"][(fl + rng.randrange(2)) % 4]
            _quad_x(scope, x0, y0 + 0.3, y1 - 0.3, zf0, zf0 + 2.75, gmat, face_east=False)
            _quad_x(scope, x1, y0 + 0.3, y1 - 0.3, zf0, zf0 + 2.75, gmat, face_east=True)
            _quad_y(scope, x0 + 0.3, x1 - 0.3, y0, zf0, zf0 + 2.75, gmat, face_south=True)
            _quad_y(scope, x0 + 0.3, x1 - 0.3, y1, zf0, zf0 + 2.75, gmat, face_south=False)
            scope.box((cx, cy, zf0 + 3.12), (w + 0.16, d + 0.16, 0.74), p["cbd_dark"])
            scope.box((cx, cy, zf0 + 2.82), (w + 0.26, d + 0.26, 0.18), p["cbd_frame"])

    mull_div = 3.8 if coarse else 2.4
    n_my = max(3, int(d // mull_div))
    for k in range(n_my + 1):
        my = y0 + d * k / n_my
        scope.box((x0 - 0.05, my, 0.5 * h), (0.12, 0.09, h), p["cbd_frame"])
    n_mx = max(3, int(w // mull_div))
    for k in range(n_mx + 1):
        mx = x0 + w * k / n_mx
        scope.box((mx, y0 - 0.05, 0.5 * h), (0.09, 0.12, h), p["cbd_frame"])

    if south_stone_core:
        scope.box((x0 + 3.2, y0 - 1.6, 0.5 * (h + 4.2)), (7.2, 4.4, h + 4.2), p["cbd_stone_core"])
        scope.box((x0 + 3.2, y0 - 1.6, h + 4.35), (7.5, 4.7, 0.30), p["cbd_frame"])


def _build_east_retail_podium(scope, p):
    """East-side 2-story warm-terracotta & white-frame commercial building (`WJ_01_axis` left!) with `storefront.display`."""
    ym, d = -21.75, 24.5
    scope.box((33.8, ym, 2.30), (10.8, d, 4.30), p["interior_dark"])
    scope.box((32.0, ym, 6.55), (14.4, d, 4.30), p["retail_stone"])
    scope.box((32.0, ym, 8.82), (14.8, d + 0.4, 0.32), p["retail_white"])
    scope.box((25.05, ym, 8.38), (0.75, d + 0.2, 0.48), p["retail_stone"])
    scope.box((25.15, ym, 4.22), (1.10, d - 0.6, 0.72), p["retail_white"])
    scope.box((26.60, ym, 0.16), (3.60, d - 0.4, 0.06), p["interior_slab"])
    scope.box((26.60, ym, 3.84), (3.60, d - 0.4, 0.10), p["interior_slab"])

    bays_y = (-29.2, -21.8, -14.4)
    for idx_b, by in enumerate(bays_y):
        for sy in (-3.55, 3.55):
            scope.box((25.10, by + sy, 2.15), (0.90, 0.48, 3.95), p["retail_white"])
            scope.box((24.78, by + sy, 6.45), (0.36, 0.44, 3.55), p["retail_white"])
        _quad_x(scope, 24.92, by - 3.25, by + 3.25, 0.20, 3.82, p["glass_clear"], face_east=False)
        storefront_display(
            scope.child((25.25, by, 0.18), -math.pi * 0.5),
            5.2,
            10 + idx_b,
            p["mullion_dark"],
            p["interior_warm"],
            p["shelf_wood"],
            (p["merch_amber"], p["retail_white"], p["merch_teal"]),
            clear_depth=1.85,
        )
        _quad_x(scope, 24.74, by - 2.95, by + 2.95, 4.85, 8.02, p["cbd_glass"][1], face_east=False)
        for sub_m in (-1.45, 0.0, 1.45):
            scope.box((24.71, by + sub_m, 6.44), (0.12, 0.12, 3.16), p["retail_white"])


def _build_wangjing_cbd_context(root, p):
    """East-side stepped dark-brown apartments (`WJ_01_axis`), modern CBD towers (`C06-F`) & lightened axis West side."""
    scope = root

    # 1. East Side of Futong East Ave (lx >= +24.8): 2F retail podium + 14F dark-brown stepped apartments (`WJ_01_axis` left!)
    _build_east_retail_podium(scope, p)

    east_apts = (
        (26.8, 44.8, -93.0, -38.0, 39.2),
        (28.0, 46.0, -132.0, -96.0, 35.4),
        (29.0, 47.0, -164.0, -135.0, 31.8),
    )
    for x0, x1, y0, y1, h in east_apts:
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        w, d = x1 - x0, y1 - y0
        scope.box((cx, cy, 0.5 * h), (w, d, h), p["apt_espresso"])
        scope.box((cx, cy, h + 0.18), (w + 0.28, d + 0.28, 0.36), p["apt_trim"])
        n_cores = max(2, int(d // 15.0))
        for kc in range(n_cores):
            core_y = y0 + (kc + 0.5) * (d / n_cores)
            scope.box((x0 + 2.4, core_y, 0.5 * (h + 3.4)), (5.2, 4.4, h + 3.4), p["apt_brown_lt"])
            scope.box((x0 + 2.4, core_y, h + 3.52), (5.6, 4.8, 0.24), p["apt_trim"])
        n_wy = max(4, int(d // 4.2))
        step_y = d / n_wy
        n_fl = int((h - 1.5) // 2.95)
        for kw in range(n_wy):
            wy = y0 + (kw + 0.5) * step_y
            scope.box((x0 - 0.03, wy, 0.5 * h), (0.06, 1.58, h - 1.6), p["apt_trim"])
            for fl in range(n_fl):
                zf = 1.45 + fl * 2.95
                _quad_x(scope, x0 - 0.08, wy - 0.70, wy + 0.70, zf + 0.10, zf + 1.52, p["soho_glass"][(fl + kw) % 4], face_east=False)

    # Modern 18F blue-grey glass curtain-wall tower with tall charcoal stone end-core (`C06-F.png` right foreground!)
    _cbd_curtain_tower(scope, p, 26.5, 54.5, 10.0, 52.0, 54.0, south_stone_core=True, seed=701)
    _cbd_curtain_tower(scope, p, 27.5, 58.0, 62.0, 98.0, 58.0, coarse=True, seed=702)
    _cbd_curtain_tower(scope, p, 28.0, 60.0, 112.0, 154.0, 46.0, coarse=True, seed=703)
    _cbd_curtain_tower(scope, p, 66.0, 102.0, -35.0, 26.0, 52.0, coarse=True, seed=704)

    # 2. Lightened West-South & SSE CBD Massing (`Ref_WJ_01_axis` right side — matching `source.sqlite`!):
    #    - Open parkland strip preserved along lx in [-43, -15], ly in [-132, -35] (zero heavy near-road glass box!)
    #    - Far-right peripheral glass tower recessed to lx in [-76, -44], ly in [-82, -46] (grazes X=86..100% edge only!)
    #    - `Microsoft Tower - C座` (`w297314731`) recessed across SSE intersection at lx in [-92, -52], ly in [-182, -140]!
    _cbd_curtain_tower(scope, p, -76.0, -44.0, -82.0, -46.0, 48.0, coarse=True, seed=706)
    _cbd_curtain_tower(scope, p, -92.0, -52.0, -182.0, -140.0, 56.0, coarse=True, seed=705)
    _cbd_curtain_tower(scope, p, 26.0, 58.0, -182.0, -166.0, 38.0, coarse=True, seed=707)

    # 3. Low Right-Horizon Park/Commercial Seal (clear of Right-Rear Tower `R` at lx in [-162, -102], ly in [114, 195]!)
    scope.box((-38.0, 110.0, 2.00), (24.0, 22.0, 4.00), p["park_pavilion"])
    scope.box((-38.0, 110.0, 4.10), (24.4, 22.4, 0.22), p["apt_trim"])
    scope.box((-54.0, 158.0, 2.20), (52.0, 62.0, 4.40), p["park_pavilion"])
    scope.box((-54.0, 158.0, 4.50), (52.4, 62.4, 0.22), p["apt_trim"])
    for py_r in range(132, 186, 11):
        _quad_x(scope, -27.92, py_r - 2.8, py_r + 2.8, 0.85, 3.55, p["soho_glass"][1], face_east=True)

    # 4. Stepped Low Far-Left & WSW Park/Urban Pavilions behind Winter Trees (lx in [-212.0, -186.0], clear of T3!)
    wsw_pavilions = (
        (-212.0, -186.0, -142.0, -72.0, 10.5, "cbd_dark"),
        (-208.0, -184.0, -66.0, -34.0, 4.8, "park_pavilion"),
        (-210.0, -186.0, -32.0, -10.0, 6.4, "cbd_dark"),
        (-206.0, -184.0, -8.0, 18.0, 4.6, "retail_stone"),
        (-212.0, -194.0, 22.0, 104.0, 5.6, "horizon_park"),
        (-210.0, -184.0, 108.0, 188.0, 6.6, "cbd_dark"),
    )
    for x0, x1, y0, y1, h, mk in wsw_pavilions:
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        scope.box((cx, cy, 0.5 * h), (x1 - x0, y1 - y0, h), p[mk])
        scope.box((cx, cy, h + 0.14), (x1 - x0 + 0.3, y1 - y0 + 0.3, 0.28), p["apt_trim"])


def build_landmark(ir, root):
    """Build all C06 `wj-soho` Wangjing SOHO three pebble towers, set-back pavilion, and CBD blocks."""
    p = _palette(ir)
    _build_wangjing_soho_complex(root, p)
    _build_wangjing_cbd_context(root, p)
