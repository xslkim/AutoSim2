"""National Stadium North Rd & Beijing Olympic Axis (oly-axis) landmarks & urban blocks.

Clean-room procedural DistrictIR architecture in local axis-aligned ENU metres:
  origin = (-5950.0, 9560.0, 0.0), rotation_deg = 0.0
  +X = East (m), +Y = North (m), +Z = Up (m, plaza/podium datum = +0.15 m).
  HARD TILE [-6, 9] BOUNDS: x in [-48.5, +490.0], y in [-557.5, +130.0].
  Keep National Stadium North Rd y in [-16.0, +24.0] and SW camera plaza
  x in [-48.5, +24.0], y in [-557.5, -16.0] 100% clear!

Iconic Landmarks (calibrated by 2-camera triangulation to OLY_01_axis & OLY_01_facade):
  1. Linglong Tower (奥林匹克多功能演播塔 / 玲珑塔, center=(+76.0, -70.0), Z=+0.15..+126.0 m):
     - Equilateral triangular plan (R_circum = 12.6 m) oriented with NE (left) and SW (right)
       open-web 3-chord steel ladder-truss mega-columns framing the NW glass facade.
     - 7 stacked triangular glass-prism broadcast pods (Z_base = 11.5..80.5 m) each with an
       inverted triangular silver metallic soffit cone, 5.25 m blue-green reflective glass prism,
       and upper tapered roof frustum, topped by VIP observation drum & 126 m antenna spire.
     - Sloped-roof broadcast base podium (Z=+0.15..+8.2 m) and 5 white conical pagoda-peaked
       event tents along the SW plaza edge (x=73.0..93.8, y=-88.5).
  2. National Stadium "Bird's Nest" (国家体育场“鸟巢”, center=(+140.0, -240.0), Z=+0.15..+67.5 m):
     - Elliptical saddle envelope (rx=105 m, ry=128 m, z_rim(theta) = 56.5 + 11.0*cos(2*theta))
       with outward-bulging curved wall profile rolling seamlessly over the rounded roof shoulder.
     - Stepped granite stadium plinth, SW crimson/white barrier fence & white canopy pavilions.
     - Multi-tiered Chinese crimson-red concrete spectator bowl & dark shadowed concourse rings.
     - Genuine 3D open-weave silver box-girder steel lattice: 24 counter-inclined helical primary
       portal pairs + multi-angle wrapping "twig" girdle girders + interstitial struts + floodlights.
  3. Contextual Blocks:
     - NW China National Convention Center (国家会议中心, x in [-47.8,+16.0], y in [+34,+115])
       with champagne stone colonnade & concave sweeping eaves roof.
     - North-of-road 2F park service pavilion (x in [+56,+86], y in [+26,+44]) + white diamond fence.
     - ENE distant 14-21F skyline (x in [+340,+478], y in [-245,-35]) & 北京奥运博物馆 podium.
"""

from __future__ import annotations

import math
from random import Random


Z0 = 0.15


def _palette(ir):
    def m(name, color, kind="plain", rough=0.58, metal=0.0, emit=0.0):
        return ir.mat("OA_B_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        # Ground plinths & north/east parcel pads
        "plinth_granite": m("plinth_granite", "#b3b2ab", "stone", 0.72),
        "plinth_dark": m("plinth_dark", "#787872", "stone", 0.76),
        "parcel_pave": m("parcel_pave", "#9c9b94", "stone", 0.76),
        "lawn_winter": m("lawn_winter", "#576246", "leaf", 0.86),
        # Linglong Tower (玲珑塔)
        "ll_steel": m("ll_mega_steel", "#b5bcc3", "metal", 0.34, 0.66),
        "ll_soffit": m("ll_soffit_cone", "#848d96", "metal", 0.38, 0.56),
        "ll_roof": m("ll_roof_frustum", "#bcc4cc", "metal", 0.32, 0.60),
        "ll_core": m("ll_inner_core", "#45525c", "metal", 0.42, 0.48),
        "ll_glass": [
            m("ll_glass_0", "#4b6673", "facade_glass", 0.085, 0.42),
            m("ll_glass_1", "#597583", "facade_glass", 0.100, 0.40),
            m("ll_glass_2", "#415b68", "facade_glass", 0.115, 0.44),
        ],
        "ll_slab": m("ll_floor_slab", "#9aa3ab", "concrete", 0.64),
        "tent_white": m("pagoda_tent_canvas", "#efeee9", "paint", 0.36, 0.04, 0.03),
        "tent_shade": m("pagoda_tent_inner", "#363b42", "plain", 0.82),
        # National Stadium "Bird's Nest" (鸟巢)
        "bn_primary": m("bn_primary_steel", "#c8ced4", "metal", 0.35, 0.52),
        "bn_secondary": m("bn_secondary_steel", "#b5bcc3", "metal", 0.37, 0.52),
        "bn_tertiary": m("bn_tertiary_steel", "#a8b0b8", "metal", 0.39, 0.50),
        "bn_roof_etfe": m("bn_roof_membrane", "#cfd5dc", "paint", 0.26, 0.14, 0.02),
        "bn_red": m("bn_china_red_bowl", "#79312a", "concrete", 0.66),
        "bn_red_deep": m("bn_china_red_deep", "#562123", "concrete", 0.70),
        "bn_void": m("bn_concourse_void", "#1e2229", "plain", 0.84),
        "bn_slab": m("bn_concourse_slab", "#c2bfb6", "concrete", 0.70),
        "fence_red": m("bn_fence_red", "#c4342d", "paint", 0.34, 0.12),
        "canopy_white": m("bn_canopy_white", "#f1f2f0", "paint", 0.28, 0.10),
        "flood_light": m("flood_lamp_head", "#eef2f6", "paint", 0.20, 0.10, 0.35),
        # CNCC, Park Pavilion, Museum & ENE Skyline
        "cncc_stone": m("cncc_champagne_stone", "#d2cabe", "stone", 0.64),
        "cncc_eave": m("cncc_eave_metal", "#ded9ce", "metal", 0.33, 0.38),
        "cncc_glass": m("cncc_dark_glass", "#374652", "facade_glass", 0.11, 0.40),
        "pav_teal": m("pavilion_blue_grey", "#435c6b", "metal", 0.40, 0.36),
        "pav_charcoal": m("pavilion_charcoal", "#2c3239", "metal", 0.44, 0.46),
        "clear_glass": m("clear_glass", "#9bb7c3", "glass", 0.07, 0.05),
        "museum_stone": m("museum_stone", "#c8c2b6", "stone", 0.68),
        "sign_gold": m("museum_gold_sign", "#cfa044", "metal", 0.28, 0.64, 0.10),
        "sky_white": m("skyline_white", "#e6e5df", "stone", 0.60),
        "sky_beige": m("skyline_beige", "#cfc9bc", "concrete", 0.70),
        "sky_grey": m("skyline_grey", "#9da2a7", "concrete", 0.72),
        "sky_glass": m("skyline_glass", "#3b4e5e", "facade_glass", 0.11, 0.42),
    }
    return p


def _quad_face(scope, x, y, z, w, h, mat):
    """Vertical quad in local XZ plane at Y=y facing -Y (CCW from -Y)."""
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _pagoda_tent(root, p, cx, cy, z_base=Z0, size=4.8):
    """White conical pagoda-peaked event tent (白色尖顶活动帐篷) with curved tensile spire."""
    hs = 0.5 * size
    z_eave = z_base + 2.40
    z_waist = z_base + 3.45
    z_peak = z_base + 4.72

    # Recessed dark interior shadow + crisp white canvas perimeter drapes & corner poles
    root.box((cx, cy, z_base + 1.15), (size - 0.55, size - 0.55, 2.30), p["tent_shade"])
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = cx + sx * (hs - 0.06), cy + sy * (hs - 0.06)
            root.cylinder((px, py, z_base), (px, py, z_eave), 0.045, p["ll_steel"], segments=6)
    # White canvas side skirts & arched/valance header band
    root.box((cx, cy, z_eave - 0.22), (size + 0.06, size + 0.06, 0.44), p["tent_white"])
    for sx in (-1.0, 1.0):
        root.box((cx + sx * (hs - 0.04), cy, z_base + 1.10), (0.08, size - 0.1, 2.20), p["tent_white"])
    root.box((cx, cy + hs - 0.04, z_base + 1.10), (size - 0.1, 0.08, 2.20), p["tent_white"])

    # 2-tier concave tensile pagoda canopy spire (eave -> concave waist -> sharp finial tip)
    hw_e = hs + 0.10
    hw_w = hs * 0.42
    verts = [
        (cx - hw_e, cy - hw_e, z_eave),
        (cx + hw_e, cy - hw_e, z_eave),
        (cx + hw_e, cy + hw_e, z_eave),
        (cx - hw_e, cy + hw_e, z_eave),
        (cx - hw_w, cy - hw_w, z_waist),
        (cx + hw_w, cy - hw_w, z_waist),
        (cx + hw_w, cy + hw_w, z_waist),
        (cx - hw_w, cy + hw_w, z_waist),
        (cx, cy, z_peak),
    ]
    faces = [
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
        (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8),
    ]
    root.mesh(verts, faces, p["tent_white"], smooth=[True] * 8)
    root.cylinder((cx, cy, z_peak - 0.05), (cx, cy, z_peak + 0.28), 0.03, p["ll_steel"], segments=6)


def _build_linglong_tower(root, p):
    """1. Linglong Tower (奥林匹克多功能演播塔 / 玲珑塔): center=(+76,-70), Z=+0.15..+126.0 m."""
    cx, cy = 76.0, -70.0
    r_circum = 12.6

    # Equilateral triangle corners: C0 = NE (+75 deg, left spine), C1 = SW (-165 deg, right spine), C2 = SE (-45 deg, rear apex)
    phis = (5.0 * math.pi / 12.0, -11.0 * math.pi / 12.0, -0.25 * math.pi)

    def tri_pts(radius):
        return [(cx + radius * math.cos(ph), cy + radius * math.sin(ph)) for ph in phis]

    # --- Base Sloped-Roof Broadcast Podium (x in [+56,+94], y in [-84,-54], Z = +0.15..+8.2 m) ---
    pod_cx, pod_cy = 75.0, -69.0
    root.box((pod_cx, pod_cy, 0.05), (38.8, 30.8, 0.52), p["plinth_granite"])
    root.box((pod_cx, pod_cy, Z0 + 2.30), (31.8, 23.6, 4.30), p["ll_core"])
    # Glazed ground lobby bands facing NW & SW
    for fy, fyaw, fspan in ((-55.15, math.pi, 33.0), (-82.85, 0.0, 33.0)):
        ls = root.child((pod_cx, fy, 0.0), fyaw)
        _quad_face(ls, 0.0, 0.0, Z0 + 0.25, fspan, 3.85, p["ll_glass"][0])
        for mx in range(-15, 16, 3):
            ls.box((float(mx), -0.06, Z0 + 2.18), (0.10, 0.14, 3.90), p["ll_steel"])
    west_lob = root.child((57.15, pod_cy, 0.0), -0.5 * math.pi)
    _quad_face(west_lob, 0.0, 0.0, Z0 + 0.25, 25.0, 3.85, p["ll_glass"][1])

    for j in range(-12,13,2):
        west_lob.box((j,-.08,2.25),(.11,.19,3.98),p["ll_steel"])
    for x in (57.15,92.85):
        for y in (-55.15,-82.85):
            root.box((x,y,2.3),(.45,.45,4.1),p["ll_core"])
    # Signature angular sloped silver-white broadcast podium roof (rising from Z=4.4 m at outer edge to Z=8.2 m at core!)
    p_out = [(56.0, -84.0, 4.45), (94.0, -84.0, 4.45), (94.0, -54.0, 4.45), (56.0, -54.0, 4.45)]
    p_top = [(66.5, -76.5, 8.20), (84.5, -76.5, 8.20), (84.5, -61.5, 8.20), (66.5, -61.5, 8.20)]
    root.mesh(
        p_out + p_top,
        [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)],
        p["ll_roof"],
    )
    root.box((pod_cx, pod_cy, 4.35), (38.2, 30.2, 0.28), p["ll_steel"])

    # 5 White Conical Pagoda-Peaked Event Tents on SE plaza flank of Linglong Tower (visible in OLY_01_axis!)
    for tx in (77., 82.4, 87.8, 93.2, 98.6):
        _pagoda_tent(root, p, tx, -89., z_base=Z0, size=5.0)

    # Recessed service spine leaves sky between the triangular pods.
    root.cylinder((cx+1.9, cy-1.9, Z0), (cx+1.9, cy-1.9, 116.0), 1.38, p["ll_core"], segments=12, smooth=False)

    # --- Three Open-Web Steel Lattice Corner Mega-Columns (Z = +0.15 .. +120.2 m) ---
    z_col_top = 120.2
    rung_step = 2.35
    n_rungs = int((z_col_top - Z0) // rung_step)
    for ph in phis:
        # 3 tubular steel chords per corner spine (1 outer apex chord + 2 inner flanking chords)
        chords = [
            (cx + (r_circum + 0.55) * math.cos(ph), cy + (r_circum + 0.55) * math.sin(ph)),
            (cx + (r_circum - 1.15) * math.cos(ph - 0.088), cy + (r_circum - 1.15) * math.sin(ph - 0.088)),
            (cx + (r_circum - 1.15) * math.cos(ph + 0.088), cy + (r_circum - 1.15) * math.sin(ph + 0.088)),
        ]
        for ch_x, ch_y in chords:
            root.cylinder((ch_x, ch_y, Z0), (ch_x, ch_y, z_col_top), 0.23, p["ll_steel"], segments=8)

        # Horizontal ladder rungs & diagonal steel X-braces every 2.35 m vertically
        for r_idx in range(1, n_rungs + 1):
            zr = Z0 + r_idx * rung_step
            z_prev = zr - rung_step
            for a_i in range(3):
                b_i = (a_i + 1) % 3
                ax, ay = chords[a_i]
                bx, by = chords[b_i]
                root.beam((ax, ay, zr), (bx, by, zr), 0.18, 0.20, p["ll_steel"])
                if r_idx % 2 == a_i % 2:
                    root.beam((ax, ay, z_prev), (bx, by, zr), 0.10, 0.10, p["ll_steel"])
                else:
                    root.beam((bx, by, z_prev), (ax, ay, zr), 0.10, 0.10, p["ll_steel"])

    # --- 7 Stacked Triangular Glass-Prism Broadcast Pods (Z_base = 11.5, 23.0, ..., 80.5 m) ---
    r_inner = 3.85
    r_pod = 11.45
    pts_in = tri_pts(r_inner)
    pts_out = tri_pts(r_pod)

    for k in range(7):
        zb = 11.5 + k * 11.5
        z_flr = zb + 2.60      # Top of inverted silver soffit cone
        z_eav = z_flr + 5.25   # Top of 5.25 m triangular glass curtain-wall prism
        z_cap = z_eav + 1.85   # Top of upper tapered silver roof frustum

        # 1) Inverted triangular pyramidal silver metallic soffit cone (zb -> z_flr)
        v_sof = [(x, y, zb) for x, y in pts_in] + [(x, y, z_flr) for x, y in pts_out]
        # Note: pts_in/out are CW in XY (+75 -> -165 -> -45? Let's check CCW!):
        # +75 deg -> -165 deg (+120 deg CCW!) -> -45 deg (+120 deg CCW!) -> +75 deg!
        # Wait: +75 + 120 = +195 = -165 deg! -165 + 120 = -45 deg! -45 + 120 = +75 deg!
        # So phis = (+75, -165, -45) IS COUNTER-CLOCKWISE (CCW) IN XY!!
        # Verify outward normal of side quad (i_in, j_in, j_out, i_out) where j = (i+1)%3:
        # Edge i->j is CCW, z increases from zb to z_flr -> (j_in - i_in) x (i_out - i_in) points OUTWARD & DOWNWARD!
        root.mesh(
            v_sof,
            [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (2, 1, 0)],
            p["ll_soffit"],
        )
        # Radial soffit rib seams
        for i in range(3):
            root.beam((pts_in[i][0], pts_in[i][1], zb), (pts_out[i][0], pts_out[i][1], z_flr), 0.14, 0.14, p["ll_steel"])
            mx_i = 0.5 * (pts_in[i][0] + pts_in[(i + 1) % 3][0])
            my_i = 0.5 * (pts_in[i][1] + pts_in[(i + 1) % 3][1])
            mx_o = 0.5 * (pts_out[i][0] + pts_out[(i + 1) % 3][0])
            my_o = 0.5 * (pts_out[i][1] + pts_out[(i + 1) % 3][1])
            root.beam((mx_i, my_i, zb), (mx_o, my_o, z_flr), 0.11, 0.11, p["ll_steel"])

        # Internal triangular floor slab silhouette inside the glass pod
        pts_slab = tri_pts(r_pod - 0.35)
        for z_sl in (z_flr + 0.12, 0.5 * (z_flr + z_eav), z_eav - 0.12):
            root.prism(pts_slab, z_sl - 0.12, z_sl + 0.12, p["ll_slab"])

        # 2) 5.25 m-tall triangular blue-green reflective glass curtain-wall prism
        g_mat = p["ll_glass"][k % 3]
        for i in range(3):
            ax, ay = pts_out[i]
            bx, by = pts_out[(i + 1) % 3]
            seg_len = math.hypot(bx - ax, by - ay)
            yaw = math.atan2(by - ay, bx - ax)
            fs = root.child((ax, ay, 0.0), yaw)
            _quad_face(fs, 0.5 * seg_len, 0.0, z_flr + 0.16, seg_len - 0.25, z_eav - z_flr - 0.32, g_mat)
            # Horizontal silver spandrel/transom trims & fine vertical mullions
            for zt in (z_flr + 0.10, 0.5 * (z_flr + z_eav), z_eav - 0.10):
                fs.box((0.5 * seg_len, -0.06, zt), (seg_len + 0.08, 0.16, 0.18), p["ll_roof"])
            n_m = 9
            for m_i in range(1, n_m):
                um = m_i * (seg_len / n_m)
                fs.box((um, -0.05, 0.5 * (z_flr + z_eav)), (0.08, 0.13, z_eav - z_flr), p["ll_steel"])
            # Diagonal structural accent brace behind glass (alternating per pod!)
            if (k + i) % 2 == 0:
                fs.beam((0.4, 0.12, z_flr + 0.2), (seg_len - 0.4, 0.12, z_eav - 0.2), 0.14, 0.14, p["ll_steel"])
            else:
                fs.beam((seg_len - 0.4, 0.12, z_flr + 0.2), (0.4, 0.12, z_eav - 0.2), 0.14, 0.14, p["ll_steel"])

        # 3) Upper tapered silver roof frustum (z_eav -> z_cap)
        v_cap = [(x, y, z_eav) for x, y in pts_out] + [(x, y, z_cap) for x, y in pts_in]
        root.mesh(
            v_cap,
            [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 5)],
            p["ll_roof"],
        )

    # --- Top VIP Observation Drum, Crown Ring & 126 m Broadcast Spire (Z = +92.0 .. +126.0 m) ---
    root.cylinder((cx, cy, 92.0), (cx, cy, 94.4), 5.2, p["ll_soffit"], segments=18, r2=9.2)
    root.cylinder((cx, cy, 94.4), (cx, cy, 102.5), 9.2, p["ll_glass"][0], segments=18)
    for zr in (94.5, 98.4, 102.4):
        root.cylinder((cx, cy, zr - 0.14), (cx, cy, zr + 0.14), 9.45, p["ll_roof"], segments=18)
    root.cylinder((cx, cy, 102.5), (cx, cy, 105.0), 9.2, p["ll_roof"], segments=18, r2=4.6)

    # Top triangular tie crown uniting the 3 mega-columns at Z = 118.2 .. 120.2 m + 126.0 m antenna spire
    pts_crown = tri_pts(r_circum + 0.45)
    for zc in (118.2, 120.0):
        for i in range(3):
            ax, ay = pts_crown[i]
            bx, by = pts_crown[(i + 1) % 3]
            root.beam((ax, ay, zc), (bx, by, zc), 0.55, 0.65, p["ll_steel"])
    root.cylinder((cx, cy, 103.0), (cx, cy, 126.0), 0.55, p["ll_roof"], segments=10, r2=0.12)


def _build_birds_nest(root, p):
    """2. National Stadium 'Bird's Nest' (国家体育场“鸟巢”): center=(+162,-288), Z=+0.15..+67.5 m."""
    cx, cy = 162.0, -288.0
    rx, ry = 96.0, 116.0
    z_plinth = 1.35

    def z_rim(theta):
        return 56.5 + 11.0 * math.cos(2.0 * theta)

    def wall_pt(theta, t, dr=0.0):
        """Continuous saddle wall + rounded roof shoulder surface for t in [0.0, 1.36]."""
        zr = z_rim(theta)
        if t <= 1.0:
            sc = 0.90 + 0.13 * math.sin(math.pi * (0.12 + 0.78 * t)) + dr
            zz = z_plinth + t * (zr - z_plinth)
        else:
            # Smoothly roll over the rounded top saddle crest (t=1.0 -> 1.36) inward to roof oculus!
            u = min(1.0, (t - 1.0) / 0.36)
            sc = 0.940 - 0.30 * (u ** 0.88) + dr
            zz = zr + 1.15 * math.sin(math.pi * min(1.0, u * 1.4)) - 2.6 * (u ** 1.5)
        return (cx + rx * sc * math.cos(theta), cy + ry * sc * math.sin(theta), zz)

    # --- 1) Stepped Pale-Grey Granite Elliptical Stadium Plinth (Z = -0.20 .. +1.35 m) ---
    n_ell = 64
    for sc_step, z_lo, z_hi in ((0.995, -0.20, 0.75), (0.965, 0.75, z_plinth)):
        pts_step = [
            (
                cx + rx * sc_step * math.cos(2.0 * math.pi * i / n_ell),
                cy + ry * sc_step * math.sin(2.0 * math.pi * i / n_ell),
            )
            for i in range(n_ell)
        ]
        root.prism(pts_step, z_lo, z_hi, p["plinth_granite"])

    # Perimeter SW/West Crimson-Red & White Crowd Fence + Two White-Roofed Entry Canopy Pavilions (OLY_01_facade!)
    n_fence = 34
    for i in range(n_fence):
        th0 = 0.88 * math.pi + (i / n_fence) * (0.76 * math.pi)
        th1 = 0.88 * math.pi + ((i + 1) / n_fence) * (0.76 * math.pi)
        fx0, fy0 = cx + rx * 1.005 * math.cos(th0), cy + ry * 1.005 * math.sin(th0)
        fx1, fy1 = cx + rx * 1.005 * math.cos(th1), cy + ry * 1.005 * math.sin(th1)
        root.box((fx0,fy0,1.13),(.13,.13,2.0),p["canopy_white"])
        root.beam((fx0, fy0, 1.45), (fx1, fy1, 1.45), 0.16, 1.05, p["fence_red"])
        root.beam((fx0, fy0, 2.08), (fx1, fy1, 2.08), 0.20, 0.18, p["canopy_white"])

    for th_pav in (1.20 * math.pi, 1.34 * math.pi):
        px = cx + rx * 0.995 * math.cos(th_pav)
        py = cy + ry * 0.995 * math.sin(th_pav)
        # Tangent orientation facing outward from ellipse
        tx, ty = -rx * math.sin(th_pav), ry * math.cos(th_pav)
        pav_yaw = math.atan2(ty, tx)
        pav = root.child((px, py, z_plinth), pav_yaw)
        pav.box((0.0, 1.8, 1.65), (14.5, 3.4, 3.30), p["bn_void"])
        pav.box((0.0, 1.2, 3.45), (16.4, 5.2, 0.36), p["canopy_white"])
        pav.box((0.0, -1.35, 3.15), (16.5, 0.24, 0.55), p["fence_red"])
        for ux in (-6.8, -2.3, 2.3, 6.8):
            pav.box((ux, -0.95, 1.65), (0.24, 0.24, 3.30), p["canopy_white"])

        pav.box((0.,.75,-.6),(16.,5.,1.2),p["plinth_granite"])
        for i in range(7):
            pav.box((0.,-1.94-.34*i,-.67-.08*i),(16.,.37,1.06-.16*i),p["plinth_granite"])

    # --- 2) Multi-Tiered Inner Crimson-Red Concrete Spectator Bowl & Dark Concourse Galleries ---
    n_bowl = 48
    # Dark recessed ground & mid-level concourse shadow cylinder
    pts_void = [
        (
            cx + rx * 0.80 * math.cos(2.0 * math.pi * i / n_bowl),
            cy + ry * 0.80 * math.sin(2.0 * math.pi * i / n_bowl),
        )
        for i in range(n_bowl)
    ]
    root.prism(pts_void, z_plinth, 36.5, p["bn_void"])

    # Four sculpted elliptical tiers of glowing Chinese crimson-red bowl alternating with concourse rings!
    bowl_bands = (
        (0.04, 0.24, 0.825, 0.848, p["bn_red_deep"]),
        (0.27, 0.48, 0.842, 0.865, p["bn_red"]),
        (0.52, 0.73, 0.858, 0.880, p["bn_red"]),
        (0.76, 0.92, 0.870, 0.882, p["bn_red_deep"]),
    )
    for t_lo, t_hi, sc_lo, sc_hi, bmat in bowl_bands:
        v_band, f_band = [], []
        for i in range(n_bowl):
            th = 2.0 * math.pi * i / n_bowl
            zb_top = 44.0 + 7.5 * math.cos(2.0 * th)
            z_a = z_plinth + t_lo * (zb_top - z_plinth)
            z_b = z_plinth + t_hi * (zb_top - z_plinth)
            v_band.append((cx + rx * sc_lo * math.cos(th), cy + ry * sc_lo * math.sin(th), z_a))
            v_band.append((cx + rx * sc_hi * math.cos(th), cy + ry * sc_hi * math.sin(th), z_b))
        for i in range(n_bowl):
            j = (i + 1) % n_bowl
            # Outward normal: bottom_i -> bottom_j -> top_j -> top_i
            f_band.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        root.mesh(v_band, f_band, bmat, smooth=True)

        # Cantilevered horizontal concrete concourse promenade slab & dark shadow band between tiers
        v_sl, f_sl = [], []
        sc_slab = sc_hi + 0.022
        for i in range(n_bowl):
            th = 2.0 * math.pi * i / n_bowl
            zb_top = 44.0 + 7.5 * math.cos(2.0 * th)
            zs = z_plinth + (t_hi + 0.015) * (zb_top - z_plinth)
            v_sl.append((cx + rx * (sc_hi - 0.02) * math.cos(th), cy + ry * (sc_hi - 0.02) * math.sin(th), zs))
            v_sl.append((cx + rx * sc_slab * math.cos(th), cy + ry * sc_slab * math.sin(th), zs))
        for i in range(n_bowl):
            j = (i + 1) % n_bowl
            px0, py0, pz0 = v_sl[2 * i + 1]
            px1, py1, pz1 = v_sl[2 * j + 1]
            root.beam((px0, py0, pz0), (px1, py1, pz1), 1.6, 0.55, p["bn_slab"])

    # Inner roof translucent ETFE acoustic membrane canopy ring (t in [1.05, 1.35], recessed 1.1 m under top steel)
    v_mem, f_mem = [], []
    for i in range(n_bowl):
        th = 2.0 * math.pi * i / n_bowl
        p_out_m = wall_pt(th, 1.05, dr=-0.022)
        p_in_m = wall_pt(th, 1.34, dr=-0.022)
        v_mem.append((p_out_m[0], p_out_m[1], p_out_m[2] - 1.05))
        v_mem.append((p_in_m[0], p_in_m[1], p_in_m[2] - 1.05))
    for i in range(n_bowl):
        j = (i + 1) % n_bowl
        f_mem.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        f_mem.append((2 * i + 1, 2 * j + 1, 2 * j, 2 * i))
    root.mesh(v_mem, f_mem, p["bn_roof_etfe"], smooth=True)

    # Diagonal exterior concourse grand staircases slung inside the steel cage (visible in OLY_01_facade!)
    for k in range(12):
        th_s = 2.0 * math.pi * k / 12.0
        for sgn in (1.0, -1.0):
            n_st = 8
            for st in range(n_st):
                ta = 0.03 + 0.78 * (st / n_st)
                tb = 0.03 + 0.78 * ((st + 1) / n_st)
                pa = wall_pt(th_s + sgn * 0.28 * ta, ta, dr=-0.048)
                pb = wall_pt(th_s + sgn * 0.28 * tb, tb, dr=-0.048)
                root.beam(pa, pb, 1.65, 0.75, p["bn_slab"])

    # --- 3) Genuine 3D Woven Silver Box-Girder Steel Lattice (Signature 2!) ---
    def add_curved_girder(theta_fn, t0, t1, n_seg, gw, gh, mat, dr=0.0):
        prev = wall_pt(theta_fn(t0), t0, dr=dr)
        for s_i in range(1, n_seg + 1):
            tt = t0 + (t1 - t0) * (s_i / n_seg)
            curr = wall_pt(theta_fn(tt), tt, dr=dr)
            root.beam(prev, curr, gw, gh, mat)
            prev = curr

    # Family A: 28 Pairs of Counter-Inclined Helical Primary Portal Box-Girders (1.36 x 1.20 m)
    # Rolling continuously from 28 perimeter ground pedestals up the curved wall and over the roof shoulder!
    n_portals = 28
    for k in range(n_portals):
        th0 = 2.0 * math.pi * k / n_portals
        # Concrete/steel pedestal shoe at base
        bx, by, bz = wall_pt(th0, 0.0)
        root.box((bx, by, z_plinth + 0.85), (2.3, 2.3, 1.70), p["bn_primary"])
        add_curved_girder(lambda tt, b=th0: b + 0.44 * tt, 0.0, 1.35, 13, 1.36, 1.20, p["bn_primary"], dr=0.004)
        add_curved_girder(lambda tt, b=th0: b - 0.44 * tt, 0.0, 1.35, 13, 1.36, 1.20, p["bn_primary"], dr=-0.004)

    # Family B: Saddle-Crest Shoulder & Oculus Rim Tangent Box-Girders
    n_rim = 64
    for t_ring, gw, gh, rmat, dr_r in (
        (0.95, 1.15, 1.05, p["bn_primary"], 0.008),
        (1.04, 1.10, 1.00, p["bn_secondary"], 0.005),
        (1.35, 1.25, 1.15, p["bn_primary"], 0.0),
    ):
        for i in range(n_rim):
            tha = 2.0 * math.pi * i / n_rim
            thb = 2.0 * math.pi * (i + 1) / n_rim
            root.beam(wall_pt(tha, t_ring, dr=dr_r), wall_pt(thb, t_ring, dr=dr_r), gw, gh, rmat)

    # Family C: Shallow-Canted Wrapping "Bird's-Nest Twig" Girdle Box-Girders (~12-24 deg tilt, 0.96 x 0.88 m)
    rng = Random(2008)
    for g_idx in range(38):
        th_start = 2.0 * math.pi * (g_idx / 38.0) + rng.uniform(-0.10, 0.10)
        sgn = 1.0 if g_idx % 2 == 0 else -1.0
        sweep = sgn * rng.uniform(0.95, 1.55)
        t_a = rng.uniform(0.02, 0.42)
        t_b = rng.uniform(0.68, 1.14)
        bow = rng.uniform(-0.10, 0.12)
        dr_g = 0.011 if g_idx % 2 == 0 else -0.011

        def girdle_t(u_frac, ta=t_a, tb=t_b, bw=bow):
            return max(0.0, min(1.32, ta + (tb - ta) * u_frac + bw * math.sin(math.pi * u_frac)))

        prev_pt = wall_pt(th_start, girdle_t(0.0), dr=dr_g)
        n_ch = 14
        for c_i in range(1, n_ch + 1):
            uf = c_i / n_ch
            cur_pt = wall_pt(th_start + sweep * uf, girdle_t(uf), dr=dr_g)
            root.beam(prev_pt, cur_pt, 0.96, 0.88, p["bn_secondary"])
            prev_pt = cur_pt

    # Family D: Steep & Mid-Angle Chaotic Interstitial Secondary Box-Girders (0.86 x 0.80 m)
    for s_idx in range(62):
        th_base = 2.0 * math.pi * (s_idx / 62.0) + rng.uniform(-0.07, 0.07)
        d_th = rng.choice((-1.0, 1.0)) * rng.uniform(0.16, 0.34)
        t0_s = 0.0 if rng.random() < 0.72 else rng.uniform(0.12, 0.32)
        t1_s = 1.28 if rng.random() < 0.65 else rng.uniform(0.82, 1.04)
        dr_s = rng.uniform(-0.014, 0.010)
        add_curved_girder(
            lambda tt, b=th_base, dt=d_th, ta=t0_s: b + dt * (tt - ta),
            t0_s,
            t1_s,
            10,
            0.82,
            0.76,
            p["bn_tertiary"],
            dr=dr_s,
        )

    # Four Slender Stadium / Park High-Mast Floodlight Towers (Z = +42.0 m)
    for mx, my in ((50.0, -134.0), (230.0, -138.0), (46.0, -342.0), (308.0, -296.0)):
        root.cylinder((mx, my, Z0), (mx, my, 42.0), 0.36, p["ll_steel"], segments=8, r2=0.16)
        root.box((mx, my, 42.15), (3.4, 1.1, 1.25), p["pav_charcoal"])
        root.box((mx, my, 42.15), (3.1, 1.22, 0.92), p["flood_light"])


def _build_contextual_blocks(root, p):
    """3. NW CNCC, North Park Service Pavilions, Beijing Olympic Museum & ENE Distant Skyline."""
    # North-of-Road park & convention parcel ground pad (x in [-48.0, +486.0], y in [+24.15, +128.5])
    root.box((219.0, 76.3, -0.04), (534.0, 104.3, 0.38), p["parcel_pave"])
    root.box((219.0, 25.8, Z0 + 0.02), (528.0, 2.8, 0.04), p["lawn_winter"])

    # --- A) NW China National Convention Center (国家会议中心: x in [-47.8,+16.0], y in [+34.0,+115.0], H=28 m) ---
    # Strictly keep all eaves x >= -47.9 > -48.5!
    cn_x0, cn_x1 = -45.4, 13.8
    cn_y0, cn_y1 = 35.5, 113.5
    cn_cx, cn_cy = 0.5 * (cn_x0 + cn_x1), 0.5 * (cn_y0 + cn_y1)
    cn_w, cn_l = cn_x1 - cn_x0, cn_y1 - cn_y0
    root.box((cn_cx, cn_cy, Z0 + 11.8), (cn_w - 2.6, cn_l - 2.6, 23.6), p["cncc_glass"])
    # Rhythmic flared champagne-stone bridge-arch colonnade piers along East & South frontages
    for py in range(37, 114, 5):
        root.box((cn_x1 - 0.5, float(py), Z0 + 9.5), (1.3, 1.35, 19.0), p["cncc_stone"])
        root.beam((cn_x1 - 0.4, float(py), 19.2), (cn_x1 + 1.9, float(py), 24.4), 1.25, 1.15, p["cncc_stone"])
    for px in range(-44, 14, 5):
        root.box((float(px), cn_y0 + 0.5, Z0 + 9.5), (1.35, 1.3, 19.0), p["cncc_stone"])
        root.beam((float(px), cn_y0 + 0.4, 19.2), (float(px), cn_y0 - 1.5, 24.4), 1.25, 1.15, p["cncc_stone"])
    # Sweeping overhanging concave eaves roof (x in [-47.8, +16.0], y in [+33.8, +115.0], Z = 24.2..28.0 m)
    eave_v = [
        (-45.8, 35.2, 24.2), (14.2, 35.2, 24.2), (14.2, 113.8, 24.2), (-45.8, 113.8, 24.2),
        (-47.8, 33.8, 27.9), (16.0, 33.8, 27.9), (16.0, 115.0, 27.9), (-47.8, 115.0, 27.9),
    ]
    root.mesh(eave_v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], p["cncc_eave"])

    # --- B) North-of-Road 2F Park Service Pavilion (OLY_01_axis left-center: x in [+56,+86], y in [+26,+44]) ---
    for px0, px1 in ((56.0, 86.0), (196.0, 228.0)):
        pcx, pw = 0.5 * (px0 + px1), px1 - px0
        root.box((pcx, 35.0, Z0 + 4.20), (pw, 18.0, 8.40), p["pav_teal"])
        root.box((pcx, 35.0, Z0 + 8.55), (pw + 0.8, 18.8, 0.36), p["pav_charcoal"])
        ps = root.child((pcx, 26.0, 0.0), 0.0)
        for ux in (-0.32 * pw, 0.0, 0.32 * pw):
            _quad_face(ps, ux, -0.05, Z0 + 0.35, 0.24 * pw, 3.30, p["clear_glass"])
            _quad_face(ps, ux, -0.05, Z0 + 4.45, 0.24 * pw, 3.10, p["ll_glass"][0])
            ps.box((ux, -0.14, Z0 + 4.20), (0.26 * pw, 0.28, 7.90), p["pav_charcoal"])

    # Crisp white diamond-lattice park fence along y = +24.8 (x in [+48.0, +245.0], Z = +0.15..+1.35 m)
    for fx in range(48, 244, 3):
        root.beam((float(fx), 24.8, 1.32), (float(fx + 3), 24.8, 1.32), 0.07, 0.07, p["canopy_white"])
        root.beam((float(fx), 24.8, 0.25), (float(fx + 3), 24.8, 0.25), 0.07, 0.07, p["canopy_white"])
        root.beam((float(fx), 24.8, 0.25), (float(fx + 1.5), 24.8, 1.32), 0.05, 0.05, p["canopy_white"])
        root.beam((float(fx + 1.5), 24.8, 1.32), (float(fx + 3), 24.8, 0.25), 0.05, 0.05, p["canopy_white"])

    # --- C) Beijing Olympic Museum Podium & Terrace Wall (x in [+252,+298], y in [-318,-304], Z=0.15..7.5 m) ---
    m_cx, m_cy = 275.0, -311.0
    root.box((m_cx, m_cy, Z0 + 3.65), (46.0, 14.0, 7.30), p["museum_stone"])
    root.box((m_cx, m_cy, Z0 + 7.45), (47.2, 15.2, 0.36), p["sky_white"])
    # Red celebration banner base & warm gold 3D "北京奥运博物馆" sign facing SW toward Offset camera!
    m_front = root.child((m_cx, -318.1, 0.0), -0.18 * math.pi)
    _quad_face(m_front, 0.0, 0.05, Z0 + 0.4, 38.0, 3.6, p["cncc_glass"])
    m_front.box((-12.0, -0.25, Z0 + 1.15), (18.0, 0.24, 1.35), p["fence_red"])
    m_front.text_3d("北京奥运博物馆", (2.5, -0.28, 5.55), 2.15, p["sign_gold"], max_width=28.0, depth=0.22)

    # Low stone park terrace wall & white vertical Olympic banner flags to the right (x in [+302,+358])
    root.box((330.0, -332.0, Z0 + 1.85), (56.0, 10.0, 3.70), p["museum_stone"])
    root.box((330.0, -332.0, Z0 + 3.85), (57.2, 11.2, 0.34), p["sky_white"])
    for fl_x in (318.0, 344.0):
        root.cylinder((fl_x, -338.5, Z0), (fl_x, -338.5, 11.2), 0.09, p["ll_steel"], segments=8)
        root.box((fl_x + 0.75, -338.5, 7.8), (1.4, 0.08, 4.8), p["canopy_white"])

    # --- D) ENE Distant 14-21F Horizontal-Banded Skyline (x in [+348,+478], y in [-315,-170], Z=0.15..74 m) ---
    root.box((412.0, -242.0, -0.04), (144.0, 165.0, 0.38), p["parcel_pave"])
    towers = (
        # Stepped corporate dark-glass & crisp white-gable complex right next to Bird's Nest in OLY_01_facade!
        (348.0, 382.0, -225.0, -178.0, 14, 3.55, "sky_white", "sky_glass", True),
        (362.0, 402.0, -212.0, -162.0, 21, 3.50, "sky_white", "sky_glass", True),
        # Three pale ivory/beige horizontal-banded commercial & apartment high-rises further right
        (396.0, 438.0, -268.0, -220.0, 16, 3.35, "sky_beige", "cncc_glass", True),
        (430.0, 476.0, -305.0, -250.0, 18, 3.30, "sky_white", "sky_glass", True),
        # Far-east low horizon anchor at end of National Stadium North Rd (x=445..476)
        (445.0, 476.0, 28.0, 56.0, 9, 3.30, "sky_beige", "cncc_glass", False),
    )
    for x0, x1, y0, y1, flrs, fh, body_k, gls_k, horiz_bands in towers:
        tcx, tcy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        tw, tl = x1 - x0, y1 - y0
        th = flrs * fh
        root.box((tcx, tcy, Z0 + 0.5 * th), (tw, tl, th), p[body_k])
        root.box((tcx, tcy, Z0 + th + 0.28), (tw + 0.8, tl + 0.8, 0.56), p["sky_white"])
        root.box((tcx, tcy, Z0 + th + 1.55), (0.45 * tw, 0.45 * tl, 2.0), p[body_k])
        for fx, fy, span, yaw in (
            (x0, tcy, tl, -0.5 * math.pi),
            (tcx, y0, tw, 0.0),
            (tcx, y1, tw, math.pi),
        ):
            ts = root.child((fx, fy, 0.0), yaw)
            if horiz_bands:
                # Bold dark glass curtain face framed by crisp white gable cheek piers & horizontal spandrel bands
                _quad_face(ts, 0.0, -0.04, Z0 + 2.5, span - 4.4, th - 3.2, p[gls_k])
                for f in range(1, flrs):
                    ts.box((0.0, -0.14, Z0 + f * fh), (span - 3.8, 0.28, 0.65), p[body_k])
            else:
                for col in (-0.32 * span, 0.0, 0.32 * span):
                    _quad_face(ts, col, -0.04, Z0 + 2.5, 0.22 * span, th - 3.4, p[gls_k])


def build_blocks(ir, root):
    """Assemble Linglong Tower, Bird's Nest, and Olympic Park blocks for BJ03 B05 oly-axis."""
    p = _palette(ir)
    _build_linglong_tower(root, p)
    _build_birds_nest(root, p)
    _build_contextual_blocks(root, p)


build = build_blocks
