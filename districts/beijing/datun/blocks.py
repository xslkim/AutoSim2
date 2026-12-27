"""Datunludong Elevated Metro Station, 3-Segment Turning Skybridge & Streetscape (datun).

Clean-room procedural DistrictIR architecture in local axis-aligned ENU metres:
  origin = (-3920.0, 10102.0, 0.0), rotation_deg = 0.0
  +X = East (m), +Y = North (m), +Z = Up (m, parcel datum = +0.15 m).
  HARD TILE [-4, 10] BOUNDS: x in [-78.5, +265.0], y in [-100.5, +210.0].

Coordinated interfaces with road.py:
  - Metro Line 5 concrete viaduct girder: x in [+72.8, +82.2], soffit Z = +8.35 m, deck ~+10.35 m;
    piers at (77.5, -15.2), (77.5, +16.2), (77.5, +48.0), (77.5, +80.0).
  - Central white U-arch guardrail: y = +1.55, x in [-76.5, +25.0].

Landmarks & Architectural Signatures (calibrated to YYC_02_axis & YYC_02_facade):
  1. Datunludong Elevated Station & 3-Segment Turning Glass Transfer Skybridge (Signatures 1 & 2):
     - Elevated main station concourse north of y=+54 (x in [+62,+93], y in [+54,+138], Z=10.5..18.8 m)
       with curved silver arched roof & exposed dark steel roof trusses straddling the viaduct.
     - Segment 1: NW sloped dark-teal glass escalator gallery descending SE from (32.5, 45.5)
       (Z=9.8..15.6 m) to transfer corner (44.5, 24.3) (Z=5.45..9.85 m).
     - Segment 2 (Turn #1): Horizontal E-W 8-bay glass transfer gallery (x in [+42.5, +72.55],
       y in [+20.5, +28.1], Z=5.45..9.85 m) supported on 4 pairs of dark X-braced columns.
     - Segment 3 (Turn #2 & Separate Landing): Kinks SE under viaduct soffit (Z_roof=8.12 m < 8.35 m)
       and spans 64 m diagonally across cross-street lanes to Line 15 transfer headhouse at
       (x in [+136.5, +149.5], y in [-6.5, +5.5]) on 2 independent median piers at (96.5, 16.0)
       and (121.0, 7.8) completely separate from the Datun Rd central guardrail.
  2. Northwest Foreground Streetscape (YYC_02_facade left & center):
     - 1F Police Patrol Booth ("巡逻警务站", x in [+18.5,+33.2], y in [+21.0,+26.8], Z=0.15..3.85 m).
     - 3F Charcoal Perforated-Metal "QM" Commercial Box (x in [-1.5,+17.0], y in [+24.2,+46.5],
       Z=0.15..14.8 m) with exposed West black steel fire-escape stair & glowing red "QM" sign.
     - 3.0 m dark-green corrugated site hoarding with yellow/black hazard baseboard (x in [-64,-2.8]),
       16F olive-green safety-netted scaffolding building, and curved glass office mid-rise behind.
  3. East-of-Viaduct & SE Park Corner (YYC_02_axis center-right & right):
     - NE 5F modern staggered-window grey office complex + distant 23F grey residential tower.
     - SE 10F pale-cream curved-canopy hotel/office building + SE park orange-red ribbon sculpture.
"""

from __future__ import annotations

import math
from random import Random


Z0 = 0.15


def _palette(ir):
    def m(name, color, kind="plain", rough=0.58, metal=0.0, emit=0.0):
        return ir.mat("DT_B_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        # Parcel ground pads & curbs
        "parcel_pave": m("parcel_pave", "#91908a", "stone", 0.76),
        "parcel_dark": m("parcel_dark", "#6b6c67", "stone", 0.78),
        "park_pave": m("park_pave", "#9e9c95", "stone", 0.74),
        # Elevated Metro Station & 3-Segment Glass Transfer Skybridge
        "st_silver": m("station_silver_panel", "#c7ccd1", "metal", 0.33, 0.56),
        "st_silver_trim": m("station_mullion_silver", "#aeb5bc", "metal", 0.30, 0.68),
        "st_soffit": m("station_dark_soffit", "#4e545b", "metal", 0.44, 0.42),
        "st_truss": m("station_charcoal_steel", "#2e3238", "metal", 0.42, 0.52),
        "st_glass": m("station_teal_glass", "#355356", "facade_glass", 0.088, 0.40),
        "st_glass_alt": m("station_teal_glass2", "#3e5f62", "facade_glass", 0.105, 0.38),
        "pier_concrete": m("skybridge_pier_concrete", "#b9b8b2", "concrete", 0.72),
        "red_marker": m("fire_marker_red", "#c82924", "paint", 0.30, 0.08, 0.08),
        # Police Booth, Black QM Box & Green Hoarding / Scaffolding Tower
        "police_white": m("police_wall_white", "#ecebe5", "concrete", 0.62),
        "police_navy": m("police_fascia_navy", "#272746", "paint", 0.32, 0.12),
        "police_gold": m("police_badge_gold", "#d4a63e", "metal", 0.28, 0.62, 0.08),
        "sign_blue": m("traffic_notice_blue", "#255ca8", "paint", 0.30, 0.08),
        "qm_charcoal": m("qm_body_charcoal", "#232529", "metal", 0.52, 0.35),
        "qm_mesh_rib": m("qm_perforated_rib", "#32353b", "metal", 0.46, 0.42),
        "qm_stair": m("qm_black_steel", "#1b1d21", "metal", 0.44, 0.50),
        "qm_red": m("qm_logo_red", "#d6251f", "paint", 0.24, 0.08, 0.18),
        "hoard_green": m("hoarding_dark_green", "#2a4a24", "metal", 0.46, 0.22),
        "haz_yellow": m("hazard_yellow", "#deb322", "paint", 0.34, 0.06),
        "haz_black": m("hazard_black", "#202225", "paint", 0.42, 0.06),
        "scaff_net": m("scaffold_olive_net", "#4a5b3c", "plain", 0.82),
        "scaff_concrete": m("scaffold_raw_concrete", "#6e6c66", "concrete", 0.80),
        "scaff_pole": m("scaffold_ledger_pole", "#827c6c", "metal", 0.52, 0.36),
        # East-of-Viaduct & SE Park Corner buildings
        "ne_grey_mid": m("ne_office_grey", "#7d8084", "stone", 0.68),
        "ne_grey_dark": m("ne_office_charcoal", "#45494f", "stone", 0.70),
        "ne_Window": m("ne_office_glass", "#2b3740", "facade_glass", 0.11, 0.40),
        "se_cream": m("se_hotel_cream", "#dfdcd4", "stone", 0.64),
        "se_canopy": m("se_curved_canopy", "#d6dade", "metal", 0.30, 0.58),
        "far_res_grey": m("far_23f_grey", "#94979b", "concrete", 0.74),
        "far_res_trim": m("far_23f_trim", "#c2c4c6", "concrete", 0.68),
        "mid_glass": m("curved_midrise_glass", "#526c7a", "facade_glass", 0.095, 0.42),
        "sculp_orange": m("park_sculpture_orange", "#c95327", "paint", 0.32, 0.18),
        "clear_glass": m("clear_glass", "#9bb7c3", "glass", 0.07, 0.05),
        "interior_dark": m("interior_dark", "#1c2127", "plain", 0.84),
        "sign_white": m("sign_white", "#f3f5f7", "paint", 0.25, 0.04, 0.14),
    }
    return p


def _quad_face(scope, x, y, z, w, h, mat):
    """Vertical quad in local XZ plane at Y=y facing -Y (CCW from -Y)."""
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _build_parcel_grounds(root, p):
    """Grounded parcel aprons keeping Datun Rd [-19.5,+20.8] and cross-street [+67.5,+115.2] clear."""
    # NW Station & QM Parcel Pad: x in [-78.0, +67.2], y in [+20.85, +185.0]
    root.box((-5.4, 102.925, -0.04), (145.2, 164.15, 0.38), p["parcel_pave"])
    # NE Office & Far Tower Parcel Pad: x in [+115.4, +260.0], y in [+21.5, +185.0]
    root.box((187.7, 103.25, -0.04), (144.6, 163.5, 0.38), p["parcel_pave"])
    # Far-East Background Apron behind cross-street: x in [+188.0, +260.0], y in [-19.5, +21.5]
    root.box((224.0, 1.0, -0.04), (72.0, 41.0, 0.38), p["parcel_pave"])
    # SE Hotel Parcel Pad: x in [+115.4, +260.0], y in [-96.0, -19.5]
    root.box((187.7, -57.75, -0.04), (144.6, 76.5, 0.38), p["parcel_pave"])
    # East Transfer Island Pad for Line 15 Escalator Headhouse: x in [+134.5, +154.0], y in [-9.0, +7.2]
    root.box((144.25, -0.9, -0.04), (19.5, 16.2, 0.38), p["park_pave"])
    # Foreground SE Park Corner Pad: x in [+32.0, +67.2], y in [-96.0, -19.5]
    root.box((49.6, -57.75, -0.04), (35.2, 76.5, 0.38), p["park_pave"])
    # SW Rear Reflection Parcel Pad: x in [-78.0, -18.0], y in [-96.0, -20.5]
    root.box((-48.0, -58.25, -0.04), (60.0, 75.5, 0.38), p["parcel_pave"])


def _enclosed_skybridge_span(root, p, p1, p2, width, z_sof1, z_roof1, z_sof2, z_roof2, n_bays, *, red_dots=True):
    """Lofted 3D enclosed silver-and-teal-glass transfer bridge from p1 to p2 (sloped or horizontal)."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    span = math.hypot(dx, dy)
    yaw = math.atan2(dy, dx)
    scope = root.child((x1, y1, 0.0), yaw)
    hw = 0.5 * width
    band_lo = 0.76
    band_hi = 0.78

    # Soffit deck, roof deck & recessed dark interior floor/core
    v_body = [
        (0.0, -hw, z_sof1), (span, -hw, z_sof2), (span, hw, z_sof2), (0.0, hw, z_sof1),
        (0.0, -hw - 0.14, z_roof1), (span, -hw - 0.14, z_roof2),
        (span, hw + 0.14, z_roof2), (0.0, hw + 0.14, z_roof1),
    ]
    # Bottom dark soffit + overhanging silver roof cap
    scope.mesh(v_body[:4], [(3, 2, 1, 0)], p["st_soffit"])
    scope.mesh(v_body[4:], [(0, 1, 2, 3)], p["st_silver"])
    scope.beam((0.0, 0.0, z_sof1 + 0.45), (span, 0.0, z_sof2 + 0.45), width - 0.6, 0.55, p["interior_dark"])

    # Both longitudinal walls (side = -1 faces right/-Y_local = South/SW toward cameras; side = +1 faces North/NE!)
    for sgn in (-1.0, 1.0):
        yw = sgn * hw
        # Lower & upper pale-silver aluminum fascia bands
        z_gl_lo1, z_gl_lo2 = z_sof1 + band_lo, z_sof2 + band_lo
        z_gl_hi1, z_gl_hi2 = z_roof1 - band_hi, z_roof2 - band_hi
        if sgn < 0:
            scope.quad((0.0, yw, z_sof1), (span, yw, z_sof2), (span, yw, z_gl_lo2), (0.0, yw, z_gl_lo1), p["st_silver"])
            scope.quad((0.0, yw, z_gl_hi1), (span, yw, z_gl_hi2), (span, yw - 0.12, z_roof2), (0.0, yw - 0.12, z_roof1), p["st_silver"])
        else:
            scope.quad((span, yw, z_sof2), (0.0, yw, z_sof1), (0.0, yw, z_gl_lo1), (span, yw, z_gl_lo2), p["st_silver"])
            scope.quad((span, yw, z_gl_hi2), (0.0, yw, z_gl_hi1), (0.0, yw + 0.12, z_roof1), (span, yw + 0.12, z_roof2), p["st_silver"])

        # Dark blue-green tinted structural glass bays + crisp silver mullions & upper transom bar
        for b in range(n_bays):
            t0, t1 = b / n_bays, (b + 1) / n_bays
            ua, ub = t0 * span, t1 * span
            za_lo = z_gl_lo1 + t0 * (z_gl_lo2 - z_gl_lo1)
            zb_lo = z_gl_lo1 + t1 * (z_gl_lo2 - z_gl_lo1)
            za_hi = z_gl_hi1 + t0 * (z_gl_hi2 - z_gl_hi1)
            zb_hi = z_gl_hi1 + t1 * (z_gl_hi2 - z_gl_hi1)
            gmat = p["st_glass_alt"] if b % 3 == 1 else p["st_glass"]
            yg = yw + sgn * (-0.04)  # Recessed 4 cm inside aluminum fascia!
            if sgn < 0:
                scope.quad((ua, yg, za_lo), (ub, yg, zb_lo), (ub, yg, zb_hi), (ua, yg, za_hi), gmat)
            else:
                scope.quad((ub, yg, zb_lo), (ua, yg, za_lo), (ua, yg, za_hi), (ub, yg, zb_hi), gmat)
            # Vertical silver structural mullion + mid-bay fine mullion + horizontal upper transom
            scope.beam((ua, yw, za_lo - 0.05), (ua, yw, za_hi + 0.05), 0.13, 0.15, p["st_silver_trim"])
            um = 0.5 * (ua + ub)
            zm_lo, zm_hi = 0.5 * (za_lo + zb_lo), 0.5 * (za_hi + zb_hi)
            scope.beam((um, yw, zm_lo), (um, yw, zm_hi), 0.07, 0.09, p["st_silver_trim"])
            scope.beam((ua, yw, za_hi - 0.58), (ub, yw, zb_hi - 0.58), 0.08, 0.09, p["st_silver_trim"])
            if red_dots and sgn < 0 and b % 2 == 1:
                scope.box((ub - 0.28, yw - 0.03, zb_lo + 0.20), (0.24, 0.04, 0.24), p["red_marker"])
        scope.beam((span, yw, z_gl_lo2 - 0.05), (span, yw, z_gl_hi2 + 0.05), 0.14, 0.16, p["st_silver_trim"])


def _build_station_and_skybridge(root, p):
    """1A-1D. Datunludong Elevated Station & 3-Segment Turning Enclosed Glass Transfer Skybridge."""
    # --- 1A) Elevated Main Station Concourse North of y=+54 (x in [+62,+93], y in [+54,+138], Z=10.5..18.8 m) ---
    # Straddles the Line 5 viaduct cleanly ABOVE Z = +10.45 m (> +10.35 m viaduct top!), outer columns at x=63.8 & 91.2
    st_x0, st_x1 = 62.0, 93.0
    st_y0, st_y1 = 54.0, 138.0
    st_cx, st_cy = 0.5 * (st_x0 + st_x1), 0.5 * (st_y0 + st_y1)
    st_w, st_l = st_x1 - st_x0, st_y1 - st_y0
    z_st_sof = 10.48
    z_st_eave = 16.15

    root.box((st_cx, st_cy, 0.5 * (z_st_sof + z_st_eave)), (st_w, st_l, z_st_eave - z_st_sof), p["st_silver"])
    # Side glass clerestory bands & outer grounded steel columns (strictly outside x in [72.8, 82.2]!)
    for sx, syaw in ((st_x0, -0.5 * math.pi), (st_x1, 0.5 * math.pi)):
        ss = root.child((sx, st_cy, 0.0), syaw)
        _quad_face(ss, 0.0, -0.05, 11.4, st_l - 4.0, 3.8, p["st_glass"])
    for cy_col in range(56, 137, 16):
        for cx_col in (63.8, 91.2):
            root.cylinder((cx_col, float(cy_col), Z0), (cx_col, float(cy_col), z_st_sof), 0.42, p["st_truss"], segments=10)

    # Curved silver metallic arched station roof (Z = +16.15 .. +18.85 m) + exposed dark steel truss ribs!
    n_arch = 10
    v_arch, f_arch = [], []
    for sy_end in (st_y0 - 1.5, st_y1 + 1.5):
        for i in range(n_arch + 1):
            u = -1.0 + 2.0 * (i / n_arch)
            ax = st_cx + u * (0.5 * st_w + 1.4)
            az = z_st_eave + 2.70 * (1.0 - u * u)
            v_arch.append((ax, sy_end, az))
    stride = n_arch + 1
    for i in range(n_arch):
        f_arch.append((i, i + 1, stride + i + 1, stride + i))
        f_arch.append((stride + i, stride + i + 1, i + 1, i))
    root.mesh(v_arch, f_arch, p["st_silver"], smooth=True)

    # Exposed dark steel arched roof truss ribs peeking above Segment 1 (visible in YYC_02_axis & YYC_02_facade!)
    West_concourse_cx, West_concourse_cy = 42.5, 53.5
    root.box((West_concourse_cx, West_concourse_cy, 13.0), (39.0, 12.5, 5.1), p["st_silver"])
    wc_south = root.child((31.5, 47.2, 0.0), 0.0)
    _quad_face(wc_south, 0.0, -0.05, 11.1, 17.5, 3.9, p["st_glass"])
    # Open dark truss monitor skylight on top of west station hall (Z = 15.6 .. 17.8 m)
    for tx in range(28, 56, 4):
        root.beam((float(tx), 49.0, 15.5), (float(tx), 55.0, 17.4), 0.24, 0.24, p["st_truss"])
        root.beam((float(tx), 49.0, 15.5), (float(tx), 49.0, 16.9), 0.20, 0.20, p["st_truss"])
    root.box((41.5, 52.0, 17.35), (29.0, 7.2, 0.28), p["st_soffit"])

    # --- 1B) Segment 1 — NW Sloped Glass Escalator Gallery (x in [+22,+45], y in [+24.3,+52.5]) ---
    # Upper glass lobby pavilion at (25.5, 46.5) + sloped SE escalator gallery descending to (44.5, 24.3)
    _enclosed_skybridge_span(
        root, p,
        p1=(22.5, 45.5), p2=(33.0, 44.5),
        width=7.6, z_sof1=9.85, z_roof1=15.65, z_sof2=9.85, z_roof2=15.65,
        n_bays=4, red_dots=False,
    )
    _enclosed_skybridge_span(
        root, p,
        p1=(32.5, 44.6), p2=(44.8, 24.3),
        width=7.6, z_sof1=9.85, z_roof1=15.55, z_sof2=5.45, z_roof2=9.85,
        n_bays=7, red_dots=False,
    )
    # Support columns under Segment 1 (placed clear of spring trees at (24.5,29.5), (32.0,29.2), (38.5,28.8)!)
    for cx_s1, cy_s1, z_top_s1 in ((25.0, 42.5, 9.85), (31.5, 41.2, 9.85), (37.5, 34.8, 7.85), (42.0, 28.5, 6.20)):
        root.box((cx_s1, cy_s1, 0.5 * (Z0 + z_top_s1)), (0.55, 0.55, z_top_s1 - Z0), p["st_truss"])

    # --- 1C) Segment 2 — Horizontal E-W Glass Gallery Over X-Braced Columns (x in [+43.0, +72.55], y in [+20.5, +28.1]) ---
    # Stops at x = +72.55 (0.25 m clear west of Line 5 viaduct girder at x = +72.80!)
    _enclosed_skybridge_span(
        root, p,
        p1=(43.0, 24.3), p2=(72.55, 24.3),
        width=7.6, z_sof1=5.45, z_roof1=9.85, z_sof2=5.45, z_roof2=9.85,
        n_bays=8, red_dots=True,
    )
    # Close West end of Segment 2 knuckle cleanly
    kn_west = root.child((43.0, 24.3, 0.0), -0.5 * math.pi)
    kn_west.box((0.0, 0.0, 7.65), (7.6, 0.24, 4.40), p["st_silver"])
    _quad_face(kn_west, 0.0, -0.14, 6.22, 6.4, 2.80, p["st_glass"])

    # Iconic X-Braced Undercroft (底部X形交叉斜撑支柱: 4 pairs of dark columns + bold diagonal X-braces!)
    col_xs = (46.0, 54.5, 63.0, 71.0)
    col_ys = (21.1, 27.5)
    for cx_b in col_xs:
        for cy_b in col_ys:
            root.box((cx_b, cy_b, 0.5 * (Z0 + 5.45)), (0.58, 0.58, 5.45 - Z0), p["st_truss"])
        # Transverse N-S X-brace across each bent
        root.beam((cx_b, col_ys[0], 0.45), (cx_b, col_ys[1], 5.30), 0.34, 0.34, p["st_truss"])
        root.beam((cx_b, col_ys[0], 5.30), (cx_b, col_ys[1], 0.45), 0.34, 0.34, p["st_truss"])
    # Longitudinal E-W X-braces visible straight-on in BOTH YYC_02_axis & YYC_02_facade!
    for idx_b in range(len(col_xs) - 1):
        xa, xb = col_xs[idx_b], col_xs[idx_b + 1]
        for cy_b in col_ys:
            root.beam((xa, cy_b, 0.45), (xb, cy_b, 5.30), 0.38, 0.38, p["st_truss"])
            root.beam((xa, cy_b, 5.30), (xb, cy_b, 0.45), 0.38, 0.38, p["st_truss"])

    # --- 1D) Segment 3 — Cross-Street Angled Enclosed Glass Transfer Skybridge (Signature 2 Turn #2 & Signature 1!) ---
    # Under-viaduct low-profile throat (x in [72.2, 82.6]): Z_roof = 8.12 m < 8.35 m viaduct soffit (ZERO collision!),
    # and y in [18.2, 25.0] clears the (77.5, +16.2) viaduct pier completely!
    root.box((72.2, 24.0, 8.95), (0.68, 7.2, 1.80), p["st_silver"])  # Vertical step-down bulkhead west of viaduct
    _enclosed_skybridge_span(
        root, p,
        p1=(71.8, 24.0), p2=(82.6, 20.8),
        width=5.6, z_sof1=5.15, z_roof1=7.98, z_sof2=5.15, z_roof2=7.98,
        n_bays=3, red_dots=False,
    )
    # 64 m Diagonal Cross-Street Span from (82.5, 20.8) through (110.0, 11.5) to (138.0, 2.0)
    _enclosed_skybridge_span(
        root, p,
        p1=(82.5, 20.8), p2=(138.2, 2.0),
        width=5.6, z_sof1=5.15, z_roof1=8.15, z_sof2=5.15, z_roof2=8.15,
        n_bays=16, red_dots=True,
    )

    # Signature 1 — Two Independent Skybridge Support Piers (completely separate from central guardrail x<=25!)
    sb_yaw = math.atan2(2.0 - 20.8, 138.2 - 82.5)
    for px_p, py_p in ((96.5, 16.0), (121.0, 7.8)):
        pier_s = root.child((px_p, py_p, 0.0), sb_yaw)
        pier_s.box((0.0, 0.0, 0.32), (1.75, 4.20, 0.64), p["pier_concrete"])
        for sy in (-1.45, 1.45):
            pier_s.cylinder((0.0, sy, 0.60), (0.0, sy, 5.15), 0.44, p["pier_concrete"], segments=12)
        pier_s.box((0.0, 0.0, 4.92), (1.35, 5.10, 0.48), p["pier_concrete"])

    # East Line 15 Metro Transfer Escalator Headhouse on east pedestrian island (x in [+136.5,+149.5], y in [-6.5,+5.5])
    hh_cx, hh_cy = 143.0, -0.5
    root.box((hh_cx, hh_cy, Z0 + 4.02), (12.8, 11.8, 8.05), p["st_silver"])
    for fx, fy, span, fyaw in (
        (136.6, hh_cy, 10.6, -0.5 * math.pi),
        (hh_cx, -6.4, 11.6, 0.0),
        (hh_cx, 5.4, 11.6, math.pi),
    ):
        hs = root.child((fx, fy, 0.0), fyaw)
        _quad_face(hs, 0.0, -0.05, Z0 + 0.35, span - 1.2, 6.65, p["st_glass"])
        for mu in (-0.3 * span, 0.0, 0.3 * span):
            hs.box((mu, -0.10, Z0 + 3.68), (0.12, 0.16, 6.70), p["st_silver_trim"])


def _build_northwest_foreground(root, p):
    """2A-2C. Police Patrol Booth, Charcoal Perforated 'QM' Box & Green Hoarding / Scaffolding Tower."""
    # --- 2A) 1F Police Patrol Booth ("巡逻警务站", x in [+18.5,+33.2], y in [+21.0,+26.8], Z = +0.15..+3.85 m) ---
    pb_x0, pb_x1 = 18.5, 33.2
    pb_y0, pb_y1 = 21.0, 26.8
    pb_cx, pb_cy = 0.5 * (pb_x0 + pb_x1), 0.5 * (pb_y0 + pb_y1)
    pb_w, pb_l = pb_x1 - pb_x0, pb_y1 - pb_y0
    pb_h = 3.70

    root.box((pb_cx, pb_cy, Z0 + 0.5 * pb_h), (pb_w, pb_l, pb_h), p["police_white"])
    root.box((pb_cx, pb_cy, Z0 + pb_h + 0.10), (pb_w + 0.55, pb_l + 0.55, 0.20), p["police_white"])
    # Wide dark-tinted sliding windows + dark navy-purple header fascia with gold badge & white 3D text!
    for fx, fy, span, fyaw in (
        (pb_cx, pb_y0, pb_w, 0.0),
        (pb_x1, pb_cy, pb_l, 0.5 * math.pi),
        (pb_x0, pb_cy, pb_l, -0.5 * math.pi),
    ):
        ps = root.child((fx, fy, 0.0), fyaw)
        _quad_face(ps, 0.0, -0.03, Z0 + 0.28, span - 1.8, 2.55, p["ne_Window"])
        for k in (-0.25 * span, 0.0, 0.25 * span):
            ps.box((k, -0.06, Z0 + 1.55), (0.10, 0.10, 2.58), p["police_white"])
        ps.box((0.0, -0.10, 3.38), (span + 0.22, 0.22, 0.66), p["police_navy"])
        if span > 10.0:
            ps.cylinder((-4.2, -0.16, 3.38), (-4.2, -0.24, 3.38), 0.24, p["police_gold"], segments=12)
            ps.text_3d("巡逻警务站", (1.2, -0.22, 3.38), 0.44, p["sign_white"], max_width=8.2, depth=0.04)
        elif fyaw > 0.0:
            ps.text_3d("巡逻警务站", (0.0, -0.22, 3.38), 0.38, p["sign_white"], max_width=4.6, depth=0.04)

    # Small blue notice sign board on twin silver posts at (x = +14.2, y = +21.5)
    for sx in (13.75, 14.65):
        root.cylinder((sx, 21.5, Z0), (sx, 21.5, 2.65), 0.045, p["st_silver_trim"], segments=6)
    root.box((14.2, 21.5, 2.25), (1.15, 0.08, 0.72), p["sign_blue"])

    # --- 2B) Iconic 3-Story Charcoal Perforated-Metal "QM" Commercial Box (x in [-1.5,+17.0], y in [+24.2,+46.5]) ---
    qm_x0, qm_x1 = -1.5, 17.0
    qm_y0, qm_y1 = 24.2, 46.5
    qm_cx, qm_cy = 0.5 * (qm_x0 + qm_x1), 0.5 * (qm_y0 + qm_y1)
    qm_w, qm_l = qm_x1 - qm_x0, qm_y1 - qm_y0
    qm_h = 14.65  # Z = +0.15 .. +14.80 m

    root.box((qm_cx, qm_cy, Z0 + 0.5 * qm_h), (qm_w, qm_l, qm_h), p["qm_charcoal"])
    # 3D Perforated-Metal Cassette Screen Ribs across South, West & East facades
    for fx, fy, span, fyaw in (
        (qm_cx, qm_y0, qm_w, 0.0),
        (qm_x0, qm_cy, qm_l, -0.5 * math.pi),
        (qm_x1, qm_cy, qm_l, 0.5 * math.pi),
    ):
        qs = root.child((fx, fy, 0.0), fyaw)
        # Subtle recessed window glow behind upper perforated screen panels
        for fz in (5.2, 9.4):
            _quad_face(qs, 0.0, -0.02, fz, span - 2.6, 2.4, p["ne_Window"])
        n_v = max(6, round(span / 1.55))
        for j in range(n_v + 1):
            ux = -0.5 * span + j * (span / n_v)
            qs.box((ux, -0.07, Z0 + 0.5 * qm_h), (0.09, 0.14, qm_h), p["qm_mesh_rib"])
        for rz in (4.1, 6.5, 8.9, 11.3, 13.7, 14.72):
            qs.box((0.0, -0.08, rz), (span + 0.08, 0.16, 0.10), p["qm_mesh_rib"])

    # Ground-floor recessed glass showroom entrance on South face (x in [+6.0, +13.8]) + glowing red "QM" letters!
    qm_south = root.child((qm_cx, qm_y0, 0.0), 0.0)
    root.box((9.9, qm_y0 + 1.1, Z0 + 1.85), (7.8, 2.2, 3.70), p["interior_dark"])
    _quad_face(qm_south, 9.9 - qm_cx, 0.35, Z0 + 0.12, 7.4, 3.55, p["clear_glass"])
    qm_south.text_3d("QM", (13.7 - qm_cx, -0.18, 12.25), 2.35, p["qm_red"], max_width=5.6, depth=0.24)

    # Exposed Black Steel External Fire-Escape Staircase on West flank (x in [-3.4,-1.5], y in [+28.8,+37.2])
    st_x_mid = -2.45
    for px_f in (-3.35, -1.58):
        for py_f in (28.8, 33.0, 37.2):
            root.box((px_f, py_f, Z0 + 5.85), (0.14, 0.14, 11.70), p["qm_stair"])
    for lz in (3.9, 7.6, 11.3):
        root.box((st_x_mid, 33.0, lz), (1.85, 8.5, 0.16), p["qm_stair"])
        root.beam((-3.35, 28.8, lz + 0.95), (-3.35, 37.2, lz + 0.95), 0.06, 0.06, p["qm_stair"])
        root.beam((st_x_mid, 29.0, lz - 3.65), (st_x_mid, 36.6, lz), 1.35, 0.14, p["qm_stair"])
    root.box((st_x_mid - 0.15, 33.0, 12.05), (2.25, 8.8, 0.18), p["qm_stair"])

    # --- 2C) Far-Left 3.0 m Dark-Green Site Hoarding + 16F Green-Netted Scaffolding Building ---
    # Continuous 3.0 m dark-green corrugated metal hoarding (x in [-64.0, -2.8], y = +21.6, Z = +0.15..+3.15 m)
    hd_x0, hd_x1, hd_y = -64.0, -2.8, 21.6
    hd_cx, hd_w = 0.5 * (hd_x0 + hd_x1), hd_x1 - hd_x0
    root.box((hd_cx, hd_y, Z0 + 1.76), (hd_w, 0.22, 2.48), p["hoard_green"])
    for rx in range(-64, -2, 2):
        root.box((float(rx), hd_y - 0.12, Z0 + 1.50), (0.10, 0.08, 3.00), p["hoard_green"])
    # Yellow-and-black hazard warning baseboard (Z = +0.15 .. +0.68 m)
    n_stripes = int(hd_w // 0.75)
    sw_st = hd_w / n_stripes
    for k in range(n_stripes):
        sx = hd_x0 + (k + 0.5) * sw_st
        root.box((sx, hd_y - 0.04, Z0 + 0.265), (sw_st, 0.26, 0.53), p["haz_yellow" if k % 2 == 0 else "haz_black"])

    # 16-Story Concrete Building Wrapped in Olive-Green Safety Mesh & Scaffolding (x in [-56,-16], y in [+26,+58], H=54 m)
    sc_x0, sc_x1 = -56.0, -16.0
    sc_y0, sc_y1 = 26.0, 58.0
    sc_cx, sc_cy = 0.5 * (sc_x0 + sc_x1), 0.5 * (sc_y0 + sc_y1)
    sc_w, sc_l, sc_h = sc_x1 - sc_x0, sc_y1 - sc_y0, 53.85
    # Inner raw grey concrete frame + outer semi-wrapping olive-green safety mesh & 2.8 m scaffold pole grid
    root.box((sc_cx, sc_cy, Z0 + 0.5 * sc_h), (sc_w - 0.9, sc_l - 0.9, sc_h - 0.4), p["scaff_concrete"])
    root.box((sc_cx, sc_cy, Z0 + 0.5 * sc_h), (sc_w, sc_l, sc_h), p["scaff_net"])
    for fx, fy, span, fyaw in (
        (sc_cx, sc_y0, sc_w, 0.0),
        (sc_x1, sc_cy, sc_l, 0.5 * math.pi),
        (sc_cx, sc_y1, sc_w, math.pi),
    ):
        ss = root.child((fx, fy, 0.0), fyaw)
        n_p = max(5, round(span / 2.8))
        dp = span / n_p
        for j in range(n_p + 1):
            up = -0.5 * span + j * dp
            ss.box((up, -0.08, Z0 + 0.5 * sc_h), (0.09, 0.14, sc_h + 0.8), p["scaff_pole"])
        n_lv = int(sc_h // 2.8)
        for lv in range(1, n_lv + 1):
            zl = Z0 + lv * 2.8
            ss.box((0.0, -0.08, zl), (span + 0.2, 0.14, 0.08), p["scaff_pole"])
            if lv % 3 == 1:
                for b_j in range(0, n_p, 3):
                    ua = -0.5 * span + b_j * dp
                    ub = min(0.5 * span, ua + 2.0 * dp)
                    ss.beam((ua, -0.14, zl - 2.8), (ub, -0.14, zl + 2.8), 0.07, 0.07, p["scaff_pole"])

    # Sleek Curved Glass Curtain-Wall Office Mid-Rise peeking behind between scaffolding & QM (y in [+56,+86], H=36 m)
    root.cylinder((-10.0, 68.0, Z0), (-10.0, 68.0, 36.2), 11.5, p["mid_glass"], segments=20)
    for zr in range(5, 37, 4):
        root.cylinder((-10.0, 68.0, float(zr) - 0.12), (-10.0, 68.0, float(zr) + 0.12), 11.65, p["st_silver_trim"], segments=20)
    root.box((-28.0, 76.0, Z0 + 18.0), (26.0, 24.0, 36.0), p["mid_glass"])


def _build_east_and_se_context(root, p):
    """3A-3C. NE 5F Staggered-Window Office, Far 23F Tower, SE 10F Curved-Canopy Hotel & Park Sculpture."""
    # --- 3A) NE 5-Story Modern Dark-Grey Staggered-Window Office Complex (x in [+116,+168], y in [+23,+62], H=21.5 m) ---
    ne_x0, ne_x1 = 116.0, 168.0
    ne_y0, ne_y1 = 23.0, 62.0
    ne_cx, ne_cy = 0.5 * (ne_x0 + ne_x1), 0.5 * (ne_y0 + ne_y1)
    ne_w, ne_l, ne_h = ne_x1 - ne_x0, ne_y1 - ne_y0, 21.35

    root.box((ne_cx, ne_cy, Z0 + 0.5 * ne_h), (ne_w, ne_l, ne_h), p["ne_grey_mid"])
    root.box((ne_cx, ne_cy, Z0 + ne_h + 0.20), (ne_w + 0.6, ne_l + 0.6, 0.40), p["ne_grey_dark"])
    # Low pale stone perimeter wall at base (seen under viaduct in YYC_02_axis!)
    root.box((140.0, 22.1, Z0 + 1.45), (50.0, 0.65, 2.90), p["pier_concrete"])

    rng_ne = Random(7301)
    for fx, fy, span, fyaw in (
        (ne_cx, ne_y0, ne_w, 0.0),
        (ne_x0, ne_cy, ne_l, -0.5 * math.pi),
    ):
        ns = root.child((fx, fy, 0.0), fyaw)
        n_c = max(5, round(span / 6.2))
        dc = (span - 3.0) / n_c
        for f in range(4):
            zf = 4.2 + f * 4.1
            for c_i in range(n_c):
                uc = -0.5 * (span - 3.0) + (c_i + 0.5) * dc + (0.9 if f % 2 == 1 else -0.6)
                if abs(uc) > 0.5 * span - 2.4:
                    continue
                ww = dc * (0.72 if (c_i + f) % 2 == 0 else 0.52)
                ns.box((uc, -0.14, zf + 1.45), (ww + 0.36, 0.32, 3.05), p["ne_grey_dark"])
                _quad_face(ns, uc, -0.31, zf, ww, 2.85, p["ne_Window"])
                if rng_ne.random() < 0.5:
                    ns.box((uc, -0.33, zf + 1.42), (0.10, 0.08, 2.85), p["st_silver_trim"])

    # Distant 15-Story Grey Residential High-Rise closing the central under-viaduct vista (x in [+232,+258], y in [+10,+36])
    ft_x0, ft_x1, ft_y0, ft_y1 = 232.0, 258.0, 10.0, 36.0
    ft_cx, ft_cy = 0.5 * (ft_x0 + ft_x1), 0.5 * (ft_y0 + ft_y1)
    ft_w, ft_l, ft_h = ft_x1 - ft_x0, ft_y1 - ft_y0, 46.5
    root.box((ft_cx, ft_cy, Z0 + 0.5 * ft_h), (ft_w, ft_l, ft_h), p["far_res_grey"])
    root.box((ft_cx, ft_cy, Z0 + ft_h + 0.30), (ft_w + 0.8, ft_l + 0.8, 0.60), p["far_res_trim"])
    root.box((ft_cx, ft_cy, Z0 + ft_h + 1.45), (12.0, 11.0, 1.80), p["far_res_grey"])
    ft_west = root.child((ft_x0, ft_cy, 0.0), -0.5 * math.pi)
    for col in (-8.5, -2.8, 2.8, 8.5):
        ft_west.box((col, -0.18, Z0 + 0.5 * ft_h), (2.2, 0.36, ft_h - 1.0), p["far_res_trim"])
        for f in range(2, 15):
            _quad_face(ft_west, col, -0.38, Z0 + f * 3.05, 1.80, 1.75, p["ne_Window"])

    # East-of-viaduct 5F dark-grey staggered-window office wing visible under the viaduct center-right!
    se_off_cx, se_off_cy = 142.0, -23.5
    root.box((se_off_cx, se_off_cy, Z0 + 9.2), (44.0, 14.0, 18.4), p["ne_grey_mid"])
    root.box((se_off_cx, se_off_cy, Z0 + 18.5), (44.6, 14.6, 0.36), p["ne_grey_dark"])
    se_off_w = root.child((120.0, se_off_cy, 0.0), -0.5 * math.pi)
    for f in range(4):
        for cu in (-4.2, 0.2, 4.4):
            _quad_face(se_off_w, cu + (0.5 if f % 2 else -0.4), -0.06, 2.4 + f * 3.8, 2.8, 2.5, p["ne_Window"])

    # --- 3B) SE 10-Story Pale-Cream Curved-Canopy Hotel/Office Building (x in [+102,+138], y in [-68,-34], H=37.5 m) ---
    se_x0, se_x1 = 102.0, 138.0
    se_y0, se_y1 = -68.0, -34.0
    se_cx, se_cy = 0.5 * (se_x0 + se_x1), 0.5 * (se_y0 + se_y1)
    se_w, se_l = se_x1 - se_x0, se_y1 - se_y0
    se_wall_h = 35.40  # Z = +0.15 .. +35.55 m + curved canopy to +38.5 m

    root.box((se_cx, se_cy, Z0 + 0.5 * se_wall_h), (se_w, se_l, se_wall_h), p["se_cream"])
    # Charcoal recessed NW corner glass shaft
    root.box((se_x0 + 2.2, se_y1 - 2.2, Z0 + 0.5 * se_wall_h), (4.6, 4.6, se_wall_h + 0.2), p["ne_Window"])

    for fx, fy, span, fyaw in (
        (se_x0, se_cy, se_l, -0.5 * math.pi),
        (se_cx, se_y1, se_w, math.pi),
    ):
        ss = root.child((fx, fy, 0.0), fyaw)
        n_w = max(4, round((span - 7.0) / 5.2))
        dw = (span - 7.0) / n_w
        for f in range(1, 10):
            zf = Z0 + f * 3.45
            for k in range(n_w):
                uw = -0.5 * (span - 7.0) + (k + 0.5) * dw
                _quad_face(ss, uw, -0.04, zf, 2.25, 1.95, p["ne_Window"])

    # Sweeping Arched/Curved Overhanging Silver-White Roof Canopy (Z = +35.3 .. +38.2 m) + open steel roof frame!
    n_c_seg = 10
    v_can, f_can = [], []
    for y_end in (se_y0 - 2.0, se_y1 + 2.2):
        for i in range(n_c_seg + 1):
            u = -1.0 + 2.0 * (i / n_c_seg)
            cx_i = se_cx + u * (0.5 * se_w + 2.4)
            cz_i = 35.4 + 2.45 * (1.0 - u * u)
            v_can.append((cx_i, y_end, cz_i))
    st_c = n_c_seg + 1
    for i in range(n_c_seg):
        f_can.append((i, i + 1, st_c + i + 1, st_c + i))
        f_can.append((st_c + i, st_c + i + 1, i + 1, i))
    root.mesh(v_can, f_can, p["se_canopy"], smooth=True)
    # Open rooftop rectangular steel crown frame on NE corner (visible above green tree crown in YYC_02_axis!)
    for fx_p in (124.0, 136.0):
        for fy_p in (-45.0, -35.5):
            root.box((fx_p, fy_p, 38.8), (0.35, 0.35, 4.2), p["st_silver_trim"])
    root.beam((124.0, -35.5, 40.8), (136.0, -35.5, 40.8), 0.38, 0.38, p["st_silver_trim"])
    root.beam((124.0, -45.0, 40.8), (124.0, -35.5, 40.8), 0.38, 0.38, p["st_silver_trim"])

    # --- 3C) Foreground SE Park Corner Abstract Orange-Red Sculpture & Low Park Wall (x=+48.5, y=-26.5) ---
    sc_x, sc_y = 48.5, -26.5
    root.box((sc_x, sc_y, Z0 + 0.28), (2.4, 2.0, 0.56), p["ne_grey_dark"])
    # Interlocking dynamic orange-terracotta abstract ribbon loops (visible far-right of YYC_02_axis!)
    n_lp = 12
    for i in range(n_lp):
        a0 = 2.0 * math.pi * i / n_lp
        a1 = 2.0 * math.pi * (i + 1) / n_lp
        p_a = (sc_x + 1.05 * math.cos(a0), sc_y + 0.45 * math.sin(2.0 * a0), Z0 + 1.75 + 0.95 * math.sin(a0))
        p_b = (sc_x + 1.05 * math.cos(a1), sc_y + 0.45 * math.sin(2.0 * a1), Z0 + 1.75 + 0.95 * math.sin(a1))
        root.beam(p_a, p_b, 0.24, 0.26, p["sculp_orange"])
    root.box((49.5, -34.0, Z0 + 0.55), (26.0, 0.55, 1.10), p["pier_concrete"])

    # Subtle SW rear mid-rise block (x in [-66,-26], y in [-82,-28]) for natural rear reflections
    root.box((-46.0, -55.0, Z0 + 16.0), (40.0, 54.0, 32.0), p["far_res_grey"])


def build_blocks(ir, root):
    """Assemble Datunludong elevated station, 3-segment turning skybridge & context for BJ03 B07 datun."""
    p = _palette(ir)
    _build_parcel_grounds(root, p)
    _build_station_and_skybridge(root, p)
    _build_northwest_foreground(root, p)
    _build_east_and_se_context(root, p)


build = build_blocks
