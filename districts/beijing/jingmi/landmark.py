"""Siyuanqiao North — Jingmi Rd (G101) & Airport Express Curved Viaduct Urban Skyline Landmarks.

Authored in the rotated local metric frame:
  origin = (859.2, 7035.6, 0.0), rotation_deg = -40.23
  +Y = NE outbound Jingmi Rd (40.23 deg bearing), +X = SE (viaduct side), -X = NW (left side).

Strictly obeys the Near-Border Two-Zone Safe Local Bounds so world coordinates stay >= 10 m inside
[0, 7000, 1000, 8000]:
  - Zone 1 (ly in [-2.5, +154.0]): lx in [-115.0, +40.5]
  - Zone 2 (ly in [154.0, +182.0]): lx in [-85.0, +18.0]
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.76, metal=0.0, emit=0.0):
        return ir.mat(
            f"JINGMI_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Left 12F off-white stepped hotel/office tower & NW urban blocks
        "hotel_ivory": make("hotel_ivory", "#e3dfd6", rough=0.72),
        "hotel_cream": make("hotel_cream", "#d5cfc3", rough=0.75),
        "hotel_trim": make("hotel_trim", "#bdb6a8", rough=0.78),
        "podium_granite": make("podium_granite", "#76594e", rough=0.76),
        "sand_stone": make("sand_stone", "#c6bba8", rough=0.77),
        "cool_stucco": make("cool_stucco", "#cfd2d4", rough=0.76),
        "warm_grey": make("warm_grey", "#9b9892", rough=0.80),
        # Foreground NW low auto-service / industrial workshop sheds & distant horizon seal
        "shed_grey": make("shed_grey", "#81858a", rough=0.79),
        "shed_dark": make("shed_dark", "#585c61", rough=0.82),
        "horizon_road": make("horizon_road", "#4c5056", rough=0.86),
        "brick_weathered": make("brick_weathered", "#8e6252", rough=0.84),
        "plinth": make("plinth", "#555658", rough=0.83),
        "roof_felt": make("roof_felt", "#47494c", rough=0.85),
        # Right SE skyline: dark blue-grey glass tower, curved white-ribbon apartments & drum tower
        "ribbon_white": make("ribbon_white", "#eae6dd", rough=0.68),
        "ribbon_shadow": make("ribbon_shadow", "#c7c1b6", rough=0.74),
        "apt_brown": make("apt_brown", "#4e3e36", rough=0.76),
        "drum_crown": make("drum_crown", "#7b483b", rough=0.72),
        "mullion_silver": make("mullion_silver", "#b2b8bd", "metal", rough=0.35, metal=0.64),
        "mullion_dark": make("mullion_dark", "#2a3037", "metal", rough=0.42, metal=0.52),
        "spandrel_navy": make("spandrel_navy", "#243240", "metal", rough=0.40, metal=0.46),
        # Glazing & deep recessed interiors (zero coplanar opaque walls on glass!)
        "glass_office": make("glass_office", "#476378", "glass", rough=0.09, metal=0.08),
        "glass_clear": make("glass_clear", "#859da8", "glass", rough=0.10, metal=0.05),
        "interior_dark": make("interior_dark", "#161a20", rough=0.84),
        "interior_wall": make("interior_wall", "#34373c", rough=0.79),
        "interior_slab": make("interior_slab", "#4b4d50", rough=0.72),
        "interior_glow": make("interior_glow", "#e8dcc4", rough=0.44, emit=0.45),
    }
    p["fglass_navy"] = [
        make(f"fglass_navy_{i}", col, "facade_glass", rough=0.12 + 0.015 * i, metal=0.40)
        for i, col in enumerate(("#2d3f4f", "#354a5c", "#283847", "#3d5366"))
    ]
    p["fglass_warm"] = [
        make(f"fglass_warm_{i}", col, "facade_glass", rough=0.15 + 0.015 * i, metal=0.32)
        for i, col in enumerate(("#3a3938", "#474440", "#323538", "#514d47"))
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


def _build_nw_sheds_and_stepped_hotel(root, p):
    """Left (NW, lx < -26.0) low sheds, open upper-left sky, and receded 12F off-white stepped hotel."""
    rng = Random(70101)
    scope = root

    # 1. Foreground Left Low Industrial / Auto-Service Sheds (pushed back & kept low to open upper-left sky!)
    # Block A pushed back to lx in [-58.0, -36.0], ly in [2.0, 16.0], Z = 0..5.1
    scope.box((-47.0, 9.0, 2.52), (22.0, 14.0, 5.04), p["brick_weathered"])
    scope.box((-47.0, 9.0, 0.16), (22.3, 14.3, 0.32), p["plinth"])
    scope.box((-47.0, 9.0, 5.14), (22.4, 14.4, 0.20), p["hotel_trim"])

    # Set-back grey industrial plant building behind winter trees (lx in [-82.0, -60.0], ly in [12.0, 30.0], Z=0..11.6)
    scope.box((-71.0, 21.0, 5.80), (22.0, 18.0, 11.60), p["warm_grey"])
    scope.box((-69.5, 20.5, 12.40), (9.5, 9.0, 1.60), p["shed_dark"])

    # Block B: Low long grey auto-service workshop shed (lx in [-46.5, -26.8], ly in [18.5, 55.5], Z = 0..5.25)
    # Peeks realistically above the Z=2.55 left green hoarding while leaving huge open winter sky above!
    scope.box((-36.65, 37.0, 2.58), (19.7, 37.0, 5.16), p["shed_grey"])
    scope.box((-36.65, 37.0, 0.16), (20.0, 37.3, 0.32), p["plinth"])
    scope.box((-36.65, 37.0, 5.25), (20.1, 37.4, 0.18), p["shed_dark"])
    for k in range(7):
        wy = 21.2 + k * 5.25
        scope.box((-26.74, wy - 2.6, 2.60), (0.12, 0.24, 5.10), p["shed_dark"])
        scope.box((-26.74, wy, 4.10), (0.10, 3.50, 0.86), p["mullion_dark"])
        _quad_x(scope, -26.67, wy - 1.64, wy + 1.64, 3.72, 4.48, p["fglass_warm"][k % 4], face_east=True)

    # 2. Mid-NW Setback Office/Residential Blocks (lowered & receded to ly in [82.0, 112.0], Z = 15.5..18.8 m)
    _articulated_urban_block(
        scope, p, -92.0, -72.0, 84.0, 110.0, 18.6, "cool_stucco", "hotel_trim", "fglass_navy", seed=11
    )
    _articulated_urban_block(
        scope, p, -69.5, -53.5, 80.0, 104.0, 16.2, "sand_stone", "hotel_trim", "fglass_warm", seed=12
    )

    # 3. HERO LEFT LANDMARK: 12-Story Off-White Stepped Hotel / Office Tower
    # Receded & scaled to lx in [-48.0, -30.5], ly in [88.0, 122.0], Z = 0..34.5 m so its entire stepped
    # crown sits cleanly framed in open winter sky matching center-left of SYQ_01_axis!
    hx0, hx1 = -43.8, -30.5
    hy0, hy1 = 88.0, 122.0
    podium_h = 5.30
    n_upper = 10
    fl_step = 2.66
    tower_top = podium_h + n_upper * fl_step  # 31.90 m

    # 2-Story Warm Granite & Glazed Podium Base (lx in [-48.0, -29.6], ly in [87.0, 122.6], Z = 0..5.30)
    scope.box((-38.8, 104.8, 2.65), (18.4, 35.6, podium_h), p["podium_granite"])
    scope.box((-38.8, 104.8, 0.18), (18.7, 35.9, 0.36), p["plinth"])
    scope.box((-38.8, 104.8, podium_h + 0.14), (18.9, 36.1, 0.28), p["hotel_trim"])
    scope.box((-29.1, 103.5, 3.65), (1.40, 10.5, 0.24), p["hotel_ivory"])
    for py_lob in (92.0, 97.8, 103.5, 109.2, 115.0):
        scope.box((-29.55, py_lob, 1.95), (0.12, 3.60, 3.10), p["mullion_dark"])
        _quad_x(scope, -29.47, py_lob - 1.65, py_lob + 1.65, 0.45, 3.45, p["fglass_warm"][1], face_east=True)

    # Stepped NW Narrow Side Wing (lx in [-48.0, -43.8], ly in [89.2, 118.5], Z = 5.30..30.6)
    scope.box((-45.9, 103.85, 0.5 * (podium_h + 30.6)), (4.2, 29.3, 30.6 - podium_h), p["hotel_cream"])
    scope.box((-45.9, 103.85, 30.74), (4.4, 29.5, 0.28), p["hotel_trim"])
    for fl in range(n_upper - 1):
        zf = podium_h + 0.75 + fl * fl_step
        scope.box((-45.9, 89.14, zf + 0.72), (2.10, 0.10, 1.44), p["mullion_dark"])
        _quad_y(scope, -46.85, -44.95, 89.07, zf + 0.06, zf + 1.38, p["fglass_warm"][fl % 4], face_south=True)

    # Main Off-White Tower Body (lx in [-43.8, -30.5], ly in [88.0, 122.0], Z = 5.30..31.90)
    tcx, tcy = 0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1)
    tw, td = hx1 - hx0, hy1 - hy0
    scope.box((tcx, tcy, 0.5 * (podium_h + tower_top)), (tw - 0.52, td - 0.52, tower_top - podium_h), p["interior_dark"])

    for px_c in (hx0 + 0.48, hx1 - 0.48):
        for py_c in (hy0 + 0.48, hy1 - 0.48):
            scope.box((px_c, py_c, 0.5 * (podium_h + tower_top)), (0.96, 0.96, tower_top - podium_h), p["hotel_ivory"])

    # SW Gable Facade (ly = 88.0, facing Main camera: 5 window columns x 10 floors with 0.25 m deep stone reveals!)
    n_sw_cols = 5
    sw_span = tw - 1.36
    sw_pitch = sw_span / n_sw_cols
    for c_i in range(n_sw_cols + 1):
        px = (hx0 + 0.68) + c_i * sw_pitch
        scope.box((px, hy0 + 0.15, 0.5 * (podium_h + tower_top)), (0.62, 0.30, tower_top - podium_h), p["hotel_ivory"])
    for fl in range(n_upper):
        zf0 = podium_h + fl * fl_step
        scope.box((tcx, hy0 + 0.15, zf0 + 0.42), (tw, 0.30, 0.84), p["hotel_ivory"])
        scope.box((tcx, hy0 + 0.04, zf0 + 0.84), (tw - 0.3, 0.12, 0.08), p["hotel_trim"])
        for c_i in range(n_sw_cols):
            wx = (hx0 + 0.68) + (c_i + 0.5) * sw_pitch
            ww = sw_pitch - 0.62
            _quad_y(
                scope,
                wx - 0.5 * ww,
                wx + 0.5 * ww,
                hy0 + 0.25,
                zf0 + 0.84,
                zf0 + fl_step,
                p["fglass_warm"][(fl + c_i + rng.randrange(2)) % 4],
                face_south=True,
            )
            scope.box((wx, hy0 + 0.22, zf0 + 1.75), (0.055, 0.055, fl_step - 0.84), p["mullion_dark"])
    scope.box((tcx, hy0 + 0.13, tower_top + 0.30), (tw + 0.20, 0.38, 0.60), p["hotel_ivory"])
    scope.box((tcx, hy1 - 0.15, 0.5 * (podium_h + tower_top)), (tw, 0.32, tower_top - podium_h), p["hotel_cream"])

    # SE Street-Facing Facade (lx = -30.5, facing +X toward Jingmi Rd: 9 window columns x 10 floors)
    n_se_cols = 9
    se_span = td - 1.60
    se_pitch = se_span / n_se_cols
    for c_i in range(n_se_cols + 1):
        py = (hy0 + 0.80) + c_i * se_pitch
        scope.box((hx1 - 0.15, py, 0.5 * (podium_h + tower_top)), (0.30, 0.68, tower_top - podium_h), p["hotel_ivory"])
    for fl in range(n_upper):
        zf0 = podium_h + fl * fl_step
        scope.box((hx1 - 0.15, tcy, zf0 + 0.42), (0.30, td, 0.84), p["hotel_ivory"])
        scope.box((hx1 - 0.04, tcy, zf0 + 0.84), (0.12, td - 0.3, 0.08), p["hotel_trim"])
        for c_i in range(n_se_cols):
            wy = (hy0 + 0.80) + (c_i + 0.5) * se_pitch
            ww = se_pitch - 0.68
            _quad_x(
                scope,
                hx1 - 0.25,
                wy - 0.5 * ww,
                wy + 0.5 * ww,
                zf0 + 0.84,
                zf0 + fl_step,
                p["fglass_warm"][(fl + c_i) % 4],
                face_east=True,
            )
            scope.box((hx1 - 0.22, wy, zf0 + 1.75), (0.055, 0.055, fl_step - 0.84), p["mullion_dark"])
    scope.box((hx1 - 0.13, tcy, tower_top + 0.30), (0.38, td + 0.20, 0.60), p["hotel_ivory"])
    scope.box((hx0 + 0.16, tcy, 0.5 * (podium_h + tower_top)), (0.32, td, tower_top - podium_h), p["hotel_cream"])
    scope.box((tcx, tcy, tower_top + 0.10), (tw, td, 0.20), p["roof_felt"])

    # Signature Stepped Penthouse Crown on top of 12F Off-White Tower (Z = 31.9..34.55 m!)
    scope.box((-38.2, 95.8, 33.15), (8.2, 13.6, 2.50), p["hotel_ivory"])
    scope.box((-38.2, 95.8, 34.50), (8.6, 14.0, 0.26), p["hotel_trim"])
    scope.box((-35.8, 107.0, 32.80), (7.0, 12.6, 1.80), p["hotel_cream"])

    # Adjacent Stepped Sister Wing immediately NE of hotel (lx in [-46.5, -31.0], ly in [123.5, 139.0], Z=0..25.8)
    _articulated_urban_block(
        scope, p, -46.5, -31.0, 123.5, 139.0, 25.8, "sand_stone", "hotel_trim", "fglass_warm", seed=15
    )

    # 4. Further NE Roadside Urban Blocks along Left Side of Jingmi Rd (ly in [142.0, 167.5], lx in [-64.0, -28.0])
    nw_far_blocks = (
        (-54.0, -28.5, 142.0, 155.5, 15.8, "cool_stucco", "hotel_trim", "fglass_navy"),
        (-58.0, -29.0, 157.5, 168.0, 13.6, "sand_stone", "hotel_trim", "fglass_warm"),
        (-88.0, -60.0, 118.0, 148.0, 18.5, "warm_grey", "hotel_trim", "fglass_navy"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, gk) in enumerate(nw_far_blocks):
        _articulated_urban_block(scope, p, x0, x1, y0, y1, h, wk, tk, gk, seed=20 + idx)


def _build_curved_ribbon_apartment(scope, p, x_front, x_back, y0, y1, floors=13, fl_h=1.88, seed=31):
    """Curved white-and-brown horizontal-ribbon high-rise apartment block (SYQ_01_axis & SYQ_01_closeup!).

    Finer 13-floor horizontal ribbon rhythm at receded setback x_front >= 30.6, strictly <= x_back <= 39.8!
    """
    rng = Random(seed)
    n_arc = 14
    ymid = 0.5 * (y0 + y1)
    yhalf = 0.5 * (y1 - y0)
    bulge_d = min(3.4, max(1.8, (x_back - x_front) * 0.48))
    arc_pts = []
    for i in range(n_arc + 1):
        ang = -0.5 * math.pi + math.pi * i / n_arc
        py = ymid + yhalf * math.sin(ang)
        bulge = math.cos(ang) ** 0.72
        px = (x_front + bulge_d) - bulge_d * bulge
        arc_pts.append((px, py))

    total_h = 0.85 + floors * fl_h
    for i in range(n_arc):
        ax, ay = arc_pts[i]
        bx, by = arc_pts[i + 1]
        dx, dy = bx - ax, by - ay
        seg_len = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / seg_len, dx / seg_len  # outward (-X / NW) unit normal

        c_ax, c_ay = ax - 0.26 * nx, ay - 0.26 * ny
        c_bx, c_by = bx - 0.26 * nx, by - 0.26 * ny
        scope.quad((c_bx, c_by, 0.0), (c_ax, c_ay, 0.0), (c_ax, c_ay, total_h), (c_bx, c_by, total_h), p["apt_brown"])

        rib_h = fl_h * 0.44
        for fl in range(floors):
            z_rib0 = 0.65 + fl * fl_h
            z_rib1 = z_rib0 + rib_h
            z_win0 = z_rib1
            z_win1 = z_rib0 + fl_h
            scope.quad((bx, by, z_rib0), (ax, ay, z_rib0), (ax, ay, z_rib1), (bx, by, z_rib1), p["ribbon_white"])
            scope.quad((ax, ay, z_rib0), (bx, by, z_rib0), (c_bx, c_by, z_rib0), (c_ax, c_ay, z_rib0), p["ribbon_shadow"])
            scope.quad((c_ax, c_ay, z_rib1), (c_bx, c_by, z_rib1), (bx, by, z_rib1), (ax, ay, z_rib1), p["ribbon_white"])
            g_ax, g_ay = ax - 0.19 * nx, ay - 0.19 * ny
            g_bx, g_by = bx - 0.19 * nx, by - 0.19 * ny
            gmat = p["fglass_warm"][(fl + i + rng.randrange(2)) % 4]
            scope.quad(
                (g_bx, g_by, z_win0 + 0.02),
                (g_ax, g_ay, z_win0 + 0.02),
                (g_ax, g_ay, z_win1 - 0.02),
                (g_bx, g_by, z_win1 - 0.02),
                gmat,
            )
            scope.box((g_ax + 0.02 * nx, g_ay + 0.02 * ny, 0.5 * (z_win0 + z_win1)), (0.06, 0.06, z_win1 - z_win0), p["mullion_dark"])

        scope.quad((bx, by, total_h - 0.08), (ax, ay, total_h - 0.08), (ax, ay, total_h + 0.72), (bx, by, total_h + 0.72), p["ribbon_white"])

    rear_x0 = x_front + bulge_d - 0.15
    if x_back > rear_x0 + 0.3:
        scope.box(
            (0.5 * (rear_x0 + x_back), ymid, 0.5 * (total_h + 0.6)),
            (x_back - rear_x0, y1 - y0 - 0.4, total_h + 0.6),
            p["ribbon_shadow"],
        )
    poly_top = [(px, py, total_h + 0.65) for px, py in reversed(arc_pts)] + [
        (x_back, y0 + 0.2, total_h + 0.65),
        (x_back, y1 - 0.2, total_h + 0.65),
    ]
    scope.poly3d(poly_top, p["roof_felt"])


def _build_navy_glass_office(scope, p, ox0, ox1, oy0, oy1, oh=24.8):
    """Dark navy-blue reflective glass office tower with dense 1.25 m silver mullions & recessed slabs."""
    ocx, ocy = 0.5 * (ox0 + ox1), 0.5 * (oy0 + oy1)
    ofl_h = 2.95
    n_ofl = max(4, int((oh - 0.6) // ofl_h))
    depth_room = min(4.2, (ox1 - ox0) * 0.45)

    scope.box((0.5 * (ox0 + depth_room + ox1), ocy, 0.5 * oh), (ox1 - (ox0 + depth_room), oy1 - oy0, oh), p["spandrel_navy"])
    scope.box((ox0 + depth_room - 0.12, ocy, 0.5 * oh), (0.22, oy1 - oy0 - 0.3, oh - 0.2), p["interior_dark"])
    for fl in range(n_ofl + 1):
        zf = min(oh - 0.15, 0.20 + fl * ofl_h)
        scope.box((ox0 + 0.5 * depth_room, ocy, zf), (depth_room - 0.15, oy1 - oy0 - 0.2, 0.20), p["interior_slab"])
        if fl < n_ofl and fl % 2 == 1:
            scope.box((ox0 + 0.45 * depth_room, ocy, zf + ofl_h - 0.30), (1.40, oy1 - oy0 - 2.4, 0.05), p["interior_glow"])

    for fl in range(n_ofl):
        z0 = 0.30 + fl * ofl_h
        z_gl1 = min(oh - 0.45, z0 + ofl_h - 0.48)
        _quad_x(scope, ox0 + 0.06, oy0 + 0.12, oy1 - 0.12, z0, z_gl1, p["glass_office"], face_east=False)
        _quad_y(scope, ox0 + 0.12, ox0 + depth_room, oy0 + 0.06, z0, z_gl1, p["glass_office"], face_south=True)
        scope.box((ox0 + 0.08, ocy, z_gl1 + 0.24), (0.16, oy1 - oy0, 0.48), p["spandrel_navy"])
        scope.box((ox0 + 0.5 * depth_room, oy0 + 0.08, z_gl1 + 0.24), (depth_room, 0.16, 0.48), p["spandrel_navy"])

    n_ym = max(6, int(round((oy1 - oy0) / 1.25)))
    for m_i in range(n_ym + 1):
        my = oy0 + (oy1 - oy0) * m_i / n_ym
        scope.box((ox0 + 0.02, my, 0.5 * oh), (0.11, 0.065, oh), p["mullion_silver"])
    n_xm = max(3, int(round(depth_room / 1.25)))
    for m_j in range(n_xm + 1):
        mx = ox0 + depth_room * m_j / n_xm
        scope.box((mx, oy0 + 0.02, 0.5 * oh), (0.065, 0.11, oh), p["mullion_silver"])
    scope.box((ocx, ocy, oh + 0.18), (ox1 - ox0 + 0.16, oy1 - oy0 + 0.16, 0.36), p["spandrel_navy"])


def _build_se_viaduct_backdrop_skyline(root, p):
    """Right (SE) urban skyline behind curving viaduct — STRICTLY lx in [28.6, 39.8], ly in [18.0, 147.5]!

    Receded & scaled so open winter sky & bare poplar twigs show beneath the viaduct soffit in Main & Offset,
    while framing Pier ly=38 with the dark navy silver-mullioned glass office on the right and the curved
    white-ribbon apartments + cylindrical drum tower on the center-left matching SYQ_01_axis & SYQ_01_closeup!
    """
    scope = root

    # 1. Dark Navy Silver-Mullioned Glass Office Building (right behind Pier ly=38's right cheek in Offset!)
    _build_navy_glass_office(scope, p, 28.8, 39.6, 20.0, 44.0, oh=24.6)

    # 2. Front Curved White-and-Brown Horizontal-Ribbon Apartment Tower (13 floors, fl_h=1.88, total_h ~ 25.3 m)
    _build_curved_ribbon_apartment(scope, p, 30.8, 39.8, 48.0, 77.5, floors=13, fl_h=1.88, seed=31)

    # 3. Cylindrical Dark-Glass & Warm-Crown Drum Tower at (34.8, 84.5), r=4.5 -> lx in [30.3, 39.3], Z=0..23.8 m
    dx_c, dy_c = 34.8, 84.5
    r_drum = 4.50
    drum_h = 22.4
    n_seg = 24
    scope.cylinder((dx_c, dy_c, 0.0), (dx_c, dy_c, drum_h), r_drum - 0.28, p["interior_dark"], segments=n_seg)
    ring_xy = [
        (dx_c + r_drum * math.cos(2.0 * math.pi * i / n_seg), dy_c + r_drum * math.sin(2.0 * math.pi * i / n_seg))
        for i in range(n_seg)
    ]
    for fl in range(10):
        zf0 = 0.35 + fl * 2.20
        zf1 = zf0 + 1.66
        scope.cylinder((dx_c, dy_c, zf1), (dx_c, dy_c, zf0 + 2.20), r_drum + 0.05, p["mullion_dark"], segments=n_seg)
        for i in range(n_seg):
            ax, ay = ring_xy[i]
            bx, by = ring_xy[(i + 1) % n_seg]
            scope.quad((bx, by, zf0), (ax, ay, zf0), (ax, ay, zf1), (bx, by, zf1), p["fglass_warm"][(fl + i) % 4])
    for i in range(n_seg):
        ax, ay = ring_xy[i]
        scope.box((ax, ay, 0.5 * drum_h), (0.075, 0.075, drum_h), p["mullion_silver"])
    scope.cylinder((dx_c, dy_c, drum_h), (dx_c, dy_c, drum_h + 1.18), r_drum + 0.12, p["drum_crown"], segments=n_seg)
    scope.cylinder((dx_c, dy_c, drum_h + 1.18), (dx_c, dy_c, drum_h + 1.40), r_drum + 0.20, p["hotel_trim"], segments=n_seg)

    # 4. Second Staggered Curved White-Ribbon Apartment Wing (ly in [91.5, 115.0], 11 floors, total_h ~ 21.2 m)
    _build_curved_ribbon_apartment(scope, p, 32.0, 39.8, 91.5, 115.0, floors=11, fl_h=1.85, seed=32)

    # 5. Further NE Stepped Mid-Rise Skyline behind Viaduct (ly in [120.0, 147.5], STRICTLY lx in [30.0, 39.4]!)
    _articulated_urban_block(
        scope, p, 30.2, 39.4, 120.0, 147.5, 19.2, "cool_stucco", "hotel_trim", "fglass_navy", seed=41
    )


def _articulated_urban_block(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, glass_k, seed=0):
    """Articulated Beijing urban commercial/office block with non-coplanar recessed window grids & roof plant."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.16), (w + 0.14, d + 0.14, 0.32), p["plinth"])
    scope.box((cx, cy, h + 0.14), (w + 0.20, d + 0.20, 0.28), p[trim_k])
    scope.box((cx, cy, h + 0.90), (w * 0.42, d * 0.40, 1.30), p[wall_k])

    fl_pitch = 2.85
    n_fl = max(3, int((h - 0.9) // fl_pitch))
    fx = x1 if cx < 0.0 else x0
    sgn_x = 1.0 if cx < 0.0 else -1.0
    face_e = cx < 0.0

    n_by = max(2, int(d // 3.8))
    step_y = d / n_by
    for kb in range(n_by):
        wy = y0 + (kb + 0.5) * step_y
        scope.box((fx + sgn_x * 0.05, wy - 0.5 * step_y, 0.5 * h), (0.10, 0.24, h), p[trim_k])
        for fl in range(n_fl):
            wz0 = 0.95 + fl * fl_pitch
            if wz0 + 1.65 < h - 0.30:
                scope.box((fx + sgn_x * 0.035, wy, wz0 + 0.80), (0.07, step_y * 0.64, 1.60), p["mullion_dark"])
                _quad_x(
                    scope,
                    fx + sgn_x * 0.08,
                    wy - step_y * 0.29,
                    wy + step_y * 0.29,
                    wz0 + 0.06,
                    wz0 + 1.54,
                    p[glass_k][(kb + fl + rng.randrange(2)) % 4],
                    face_east=face_e,
                )

    n_bx = max(2, int(w // 3.6))
    step_x = w / n_bx
    for kb in range(n_bx):
        wx = x0 + (kb + 0.5) * step_x
        scope.box((wx - 0.5 * step_x, y0 - 0.05, 0.5 * h), (0.24, 0.10, h), p[trim_k])
        for fl in range(n_fl):
            wz0 = 0.95 + fl * fl_pitch
            if wz0 + 1.65 < h - 0.30:
                scope.box((wx, y0 - 0.035, wz0 + 0.80), (step_x * 0.64, 0.07, 1.60), p["mullion_dark"])
                _quad_y(
                    scope,
                    wx - step_x * 0.29,
                    wx + step_x * 0.29,
                    y0 - 0.08,
                    wz0 + 0.06,
                    wz0 + 1.54,
                    p[glass_k][(kb + fl) % 4],
                    face_south=True,
                )


def _build_far_ne_horizon_closure(root, p):
    """Far NE road-end vista — STRICTLY inside Zone 2: ly in [168.0, 180.6], lx in [-60.0, +13.5]!

    Leaves open winter sky above the highway axis (lx in [-20.5, +8.8]) with only a low distant
    road/bridge crest seal (Z=0..2.2) + slim open overpass girder (Z=5.7..6.5), placing articulated
    windowed mid-rise buildings ONLY on the flanks!
    """
    scope = root

    # Low distant highway crest/ramp ground seal across lx in [-21.5, +9.4], ly in [178.8, 180.5], Z=0..2.15
    # Prevents any ground-edge break at 180 m while keeping wide open winter sky above the highway axis!
    scope.box((-6.05, 179.65, 0.95), (30.9, 1.70, 1.90), p["horizon_road"])
    scope.box((-6.05, 178.82, 2.12), (30.9, 0.22, 0.44), p["cool_stucco"])

    # Slim distant cross-highway overpass deck & piers at ly in [176.2, 177.8], lx in [-23.0, +13.2], Z=5.75..6.50
    scope.box((-4.90, 177.0, 6.02), (36.2, 1.60, 0.62), p["cool_stucco"])
    scope.box((-4.90, 176.15, 6.48), (36.2, 0.18, 0.36), p["warm_grey"])
    for px_pier in (-21.2, -6.5, 9.2):
        scope.box((px_pier, 177.0, 2.86), (0.85, 1.05, 5.72), p["warm_grey"])

    # Articulated windowed mid-rise buildings ONLY on the NW & SE flanks (zero wall across carriageway!)
    _articulated_urban_block(
        scope, p, -58.0, -39.0, 170.0, 180.4, 17.6, "cool_stucco", "hotel_trim", "fglass_navy", seed=51
    )
    _articulated_urban_block(
        scope, p, -36.5, -21.5, 171.0, 180.4, 14.2, "sand_stone", "hotel_trim", "fglass_warm", seed=52
    )
    _articulated_urban_block(
        scope, p, 9.4, 13.5, 169.5, 180.2, 13.5, "hotel_cream", "hotel_trim", "fglass_navy", seed=53
    )


def build_landmark(ir, root):
    """Build all C03 jingmi roadside buildings and Beijing urban skyline massing."""
    p = _palette(ir)
    _build_nw_sheds_and_stepped_hotel(root, p)
    _build_se_viaduct_backdrop_skyline(root, p)
    _build_far_ne_horizon_closure(root, p)
