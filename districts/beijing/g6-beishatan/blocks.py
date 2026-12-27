"""G6 Beijing-Tibet Expressway at Beishatan (g6-beishatan) urban blocks.

Clean-room procedural DistrictIR architecture in local rotated ENU coordinates:
  origin = (-7807.8, 9755.3, 0.0), rotation_deg = 35.56
  +Y = G6 Expressway Northwest (heading 324.44 deg)
  +X = Northeast (East parcel, right of camera)
  -X = Southwest (West parcel, left of camera)
  Z = 0.0 m on elevated G6 main roadbed; building parcels sit at lower datum z0 = -2.45 m.

Key architectural masses (matching QH_02_axis & QH_02_facade):
  1. Ya'ao International Hotel (亚奥国际酒店): 17-story pale ivory-cream concave curved slab
     tower (z0 = -2.45 m to Z = +53.5..54.0 m) on East parcel with 15 rows of paired recessed
     guestroom windows, chamfered top cornice, full-height vertical glazed stairwell ribbon
     on the eastern/right wing, and bold red 3D characters "亚奥国际酒店" at Z ~ +47.8 m.
  2. Foreground 6-story dark charcoal-grey brick apartments (#4a4d52) with crisp white PVC
     window frames, enclosed balconies, AC units, and 2.8 m bright crimson-red pitched hipped
     roofs (Z = +15.8..+18.6 m) with gable dormers standing ~1/3 up Ya'ao Hotel behind them.
  3. Red Star Macalline (红星美凯龙): 5-story mega-retail box (z0 = -2.45 m to Z = +19.5 m)
     with 3D diamond-quilted cream upper facade, dark blue-green glazed recessed SW corner
     atrium, and golden-bronze rooftop sign "M 红星美凯龙" at Z = +20.6 m.
  4. Far-North (20F, Z = +52 m), Far-East (17F, Z = +44 m), and SE rear (8F, Z = +24 m)
     horizon closure blocks.
  5. West-side low 3-5 story campus/institutional brick & cream buildings (z0 = -2.45 m to
     Z = +10.5..+13.4 m) behind a compound perimeter wall & winter tree line.
"""

from __future__ import annotations

import math
from random import Random


Z_GROUND = -2.45


def _palette(ir):
    def m(name, color, kind="plain", rough=0.60, metal=0.0, emit=0.0):
        return ir.mat("G6BS_B_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        # Parcel ground, curbs & winter vegetation
        "parcel_pave": m("parcel_pave", "#8a8983", "stone", 0.78),
        "parcel_dark": m("parcel_dark", "#666763", "stone", 0.76),
        "service_asphalt": m("service_asphalt", "#45484c", "asphalt", 0.84),
        "curb": m("curb_stone", "#9c9b94", "stone", 0.70),
        "hedge": m("winter_hedge", "#46533b", "leaf", 0.82),
        "bark": m("winter_bark", "#594e43", "stone", 0.85),
        # Ya'ao International Hotel (亚奥国际酒店)
        "yaao_cream": m("yaao_cream", "#e4dfd4", "stone", 0.68),
        "yaao_trim": m("yaao_trim", "#efeae0", "stone", 0.60),
        "yaao_base": m("yaao_base", "#cbc3b3", "stone", 0.70),
        "yaao_shadow": m("yaao_shadow", "#bfb8a8", "stone", 0.72),
        "yaao_glass": m("yaao_glass", "#445564", "facade_glass", 0.11, 0.38),
        "yaao_glass_alt": m("yaao_glass_alt", "#4e6172", "facade_glass", 0.13, 0.36),
        "stair_glass": m("stair_glass", "#4b6069", "facade_glass", 0.10, 0.35),
        # 6F Dark Charcoal-Grey Brick Red-Roofed Apartment
        "brick_dark": m("charcoal_brick", "#4a4d52", "stone", 0.82),
        "brick_plinth": m("brick_plinth", "#3a3d42", "stone", 0.84),
        "pvc_white": m("pvc_white", "#eceef0", "concrete", 0.46),
        "eave_grey": m("eave_grey", "#c4c6c4", "concrete", 0.68),
        "crimson_roof": m("crimson_roof", "#b83535", "stone", 0.58),
        "crimson_ridge": m("crimson_ridge", "#cc4040", "stone", 0.54),
        "ac_unit": m("ac_unit", "#c5c8ca", "metal", 0.46, 0.30),
        # Red Star Macalline (红星美凯龙)
        "mac_cream": m("mac_cream", "#dcd9ce", "stone", 0.58),
        "mac_highlight": m("mac_highlight", "#e7e4da", "stone", 0.50),
        "mac_tan": m("mac_tan_stone", "#bfa98b", "stone", 0.66),
        "mac_atrium": m("mac_atrium_glass", "#334849", "facade_glass", 0.09, 0.42),
        "mac_atrium_dark": m("mac_atrium_frame", "#243334", "metal", 0.38, 0.48),
        "mac_shop_dark": m("mac_shop_frame", "#2b2f34", "metal", 0.40, 0.45),
        "clear_glass": m("clear_glass", "#9ab6c2", "glass", 0.07, 0.05),
        "silver_metal": m("silver_metal", "#aeb5bc", "metal", 0.30, 0.68),
        "steel_truss": m("steel_truss", "#6e747a", "metal", 0.40, 0.56),
        # Horizon & West Campus buildings
        "res_beige": m("res_beige", "#bfb8aa", "concrete", 0.72),
        "res_sand": m("res_sand", "#ccc5b6", "concrete", 0.70),
        "res_grey": m("res_grey", "#9b9d9a", "concrete", 0.74),
        "campus_brick": m("campus_brick", "#8e5b4d", "stone", 0.78),
        "campus_cream": m("campus_cream", "#d8d3c6", "concrete", 0.72),
        "campus_grey": m("campus_grey", "#b5b6b0", "concrete", 0.74),
        "poster_green": m("poster_green", "#5a7d63", "paint", 0.42),
        "concrete": m("roof_concrete", "#92938e", "concrete", 0.78),
        "win_dark": m("win_dark", "#34434e", "facade_glass", 0.12, 0.36),
        "interior_dark": m("interior_dark", "#1f252c", "plain", 0.84),
        "interior_warm": m("interior_warm", "#d8ccb4", "plain", 0.58, 0.0, 0.18),
        # Signage
        "sign_red": m("yaao_red", "#b92b27", "paint", 0.27, 0.08, 0.10),
        "sign_gold": m("mac_gold", "#c5963e", "metal", 0.28, 0.62, 0.08),
        "sign_blue": m("mac_blue", "#355582", "paint", 0.32, 0.08, 0.05),
        "sign_white": m("sign_white", "#f2f4f6", "paint", 0.26, 0.05, 0.10),
    }
    return p


def _quad_face(scope, x, y, z, w, h, mat):
    """Vertical quad in local XZ plane at Y=y facing -Y (CCW from -Y)."""
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _hipped_roof(scope, cx, cy, z0, w, d, height, roof_mat, soffit_mat=None, ridge_mat=None):
    """Outward-normal 3D hipped roof centered at (cx, cy) spanning [z0, z0+height]."""
    hx, hy = 0.5 * w, 0.5 * d
    z1 = z0 + height
    if hx >= hy:
        rx = max(0.06, hx - hy * 0.82)
        verts = [
            (cx - hx, cy - hy, z0),
            (cx + hx, cy - hy, z0),
            (cx + hx, cy + hy, z0),
            (cx - hx, cy + hy, z0),
            (cx - rx, cy, z1),
            (cx + rx, cy, z1),
        ]
        faces = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]
        if ridge_mat is not None and rx > 0.2:
            scope.box((cx, cy, z1 + 0.06), (2.0 * rx + 0.14, 0.22, 0.14), ridge_mat)
    else:
        ry = max(0.06, hy - hx * 0.82)
        verts = [
            (cx - hx, cy - hy, z0),
            (cx + hx, cy - hy, z0),
            (cx + hx, cy + hy, z0),
            (cx - hx, cy + hy, z0),
            (cx, cy - ry, z1),
            (cx, cy + ry, z1),
        ]
        faces = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]
        if ridge_mat is not None and ry > 0.2:
            scope.box((cx, cy, z1 + 0.06), (0.22, 2.0 * ry + 0.14, 0.14), ridge_mat)
    scope.mesh(verts, faces, roof_mat)
    if soffit_mat is not None:
        scope.mesh(verts[:4], [(3, 2, 1, 0)], soffit_mat)


def _build_parcel_grounds(root, p):
    """East (x >= +30.08) and West (x <= -33.58) lower ground parcels at z0 = -2.45 m."""
    from road import EAST_SHIFT
    west = root
    root = west.child((EAST_SHIFT,0.,0.))
    # East parcel ground slab: x in [+30.08, +107.6], y in [-87.6, +207.6], top Z = -2.45 m
    e_cx, e_w = 0.5 * (30.08 + 107.6), 107.6 - 30.08
    cy, tot_l = 0.5 * (-87.6 + 207.6), 207.6 - (-87.6)
    root.box((e_cx, cy, Z_GROUND - 0.22), (e_w, tot_l, 0.44), p["parcel_pave"])
    # Forecourt parking/access apron along East service-road frontage & cross driveways
    root.box((35.5, 136.0, Z_GROUND + 0.01), (9.6, 62.0, 0.02), p["parcel_dark"])
    for dy in (2.0, 40.0, 103.5, 173.5):
        root.box((66.0, dy, Z_GROUND + 0.01), (70.0, 4.8, 0.02), p["service_asphalt"])
    # Low evergreen hedge strips along East parcel frontage
    for y0, y1 in ((6.0, 38.0), (62.0, 101.0), (174.0, 204.0)):
        ym, yl = 0.5 * (y0 + y1), y1 - y0
        root.box((31.2, ym, Z_GROUND + 0.14), (1.3, yl, 0.28), p["curb"])
        root.box((31.2, ym, Z_GROUND + 0.58), (1.0, yl - 0.3, 0.72), p["hedge"])

    root = west
    # West parcel ground slab: x in [-75.6, -33.58], y in [-87.6, +207.6], top Z = -2.45 m
    w_cx, w_w = 0.5 * (-75.6 + (-33.58)), -33.58 - (-75.6)
    root.box((w_cx, cy, Z_GROUND - 0.22), (w_w, tot_l, 0.44), p["parcel_pave"])
    root.box((-40.5, cy, Z_GROUND + 0.01), (5.2, tot_l - 4.0, 0.02), p["service_asphalt"])

    # West campus compound perimeter wall & framed community display boards (seen on left of QH_02_axis!)
    wall_x = -34.35
    root.box((wall_x, 45.0, Z_GROUND + 0.45), (0.36, 240.0, 0.90), p["campus_cream"])
    for py in range(-72, 168, 8):
        root.box((wall_x, float(py), Z_GROUND + 1.32), (0.48, 0.52, 2.64), p["campus_cream"])
        if py + 8 <= 168:
            ym = py + 4.0
            if (py // 8) % 2 == 0:
                # Community display bulletin board panel visible behind parked vehicles on left of QH_02_axis
                root.box((wall_x + 0.04, ym, Z_GROUND + 1.55), (0.14, 5.4, 1.35), p["pvc_white"])
                root.box((wall_x + 0.12, ym, Z_GROUND + 1.55), (0.04, 4.9, 1.05), p["poster_green"])
                root.box((wall_x + 0.06, ym, Z_GROUND + 2.30), (0.44, 5.8, 0.14), p["crimson_roof"])
            else:
                root.box((wall_x, ym, Z_GROUND + 2.15), (0.08, 7.4, 0.08), p["mac_shop_dark"])
                root.box((wall_x, ym, Z_GROUND + 1.15), (0.08, 7.4, 0.08), p["mac_shop_dark"])
    root.box((wall_x - 1.1, 45.0, Z_GROUND + 0.65), (1.2, 236.0, 1.10), p["hedge"])


def _build_yaao_hotel(root, p):
    """1. Ya'ao International Hotel (亚奥国际酒店): Pale curved 17F slab tower (z0=-2.45 to Z=+54.0 m)."""
    rng = Random(2101)
    # Concave front arc sweeping from NW (left in view: x=42.6, y=97.2) to SE knuckle (x=59.8, y=79.2),
    # bowing gently toward (+X, +Y) so the curved facade is concave toward (-X, -Y) facing the G6 camera!
    n_arc = 10
    p_nw = (42.6, 97.2)
    p_ctrl = (53.2, 90.0)  # Quadratic Bezier control point creating authentic concave sweep
    p_se = (59.8, 79.2)
    slab_thick = 16.2

    front_pts = []
    for i in range(n_arc + 1):
        t = i / n_arc
        u = 1.0 - t
        fx = u * u * p_nw[0] + 2.0 * u * t * p_ctrl[0] + t * t * p_se[0]
        fy = u * u * p_nw[1] + 2.0 * u * t * p_ctrl[1] + t * t * p_se[1]
        front_pts.append((fx, fy))

    # Right-third / SE return wing from knuckle (59.8, 79.2) to (78.6, 84.4) carrying the vertical stairwell ribbon
    p_east_end = (78.6, 84.4)

    # Compute inward offset (+X, +Y direction) back wall polygon for closed curved slab extrusion
    back_pts = []
    all_front = front_pts + [p_east_end]
    for i, (fx, fy) in enumerate(all_front):
        if i < len(front_pts):
            # Inward normal opposite to (-X, -Y) front normal
            i0 = max(0, i - 1)
            i1 = min(len(front_pts) - 1, i + 1)
            tx, ty = front_pts[i1][0] - front_pts[i0][0], front_pts[i1][1] - front_pts[i0][1]
            tl = max(1e-5, math.hypot(tx, ty))
            # Front normal points (-X, -Y): (+ty, -tx)/tl -> inward is (-ty, +tx)/tl
            inx, iny = -ty / tl, tx / tl
            back_pts.append((min(96.2, fx + slab_thick * inx), min(97.8, fy + slab_thick * iny)))
        else:
            # East end back corner staying strictly <= x=96.5, y=97.8
            back_pts.append((83.2, 97.6))

    z_podium_top = 4.65  # 2-story hotel podium base (Z = -2.45 .. +4.65 m, 7.10 m tall)
    guest_floors = 15
    f_h = 2.72
    z_guest_top = z_podium_top + guest_floors * f_h  # 4.65 + 40.80 = +45.45 m
    z_frieze_top = 51.35  # Tall upper sign frieze (Z = +45.45 .. +51.35 m)
    z_attic_top = 52.80  # Attic vent band (Z = +51.35 .. +52.80 m)
    z_cornice_top = 54.00  # Chamfered projecting top cornice (Z = +52.80 .. +54.00 m)

    # Closed 2D footprint of the curved slab + SE stairwell wing (all within x in [42.6, 83.2], y in [79.2, 97.8])
    slab_poly = all_front + list(reversed(back_pts))
    root.prism(slab_poly, Z_GROUND, z_podium_top, p["yaao_base"])
    root.prism(slab_poly, z_podium_top, z_attic_top, p["yaao_cream"])

    # Chamfered projecting top cornice (stepped 2-tier overhang Z = +52.80 .. +54.00 m)
    cx_ref, cy_ref = 61.0, 90.0
    cornice_mid = [(cx_ref + (px - cx_ref) * 1.022, min(97.9, cy_ref + (py - cy_ref) * 1.022)) for px, py in slab_poly]
    cornice_hi = [(cx_ref + (px - cx_ref) * 1.036, min(97.95, cy_ref + (py - cy_ref) * 1.036)) for px, py in slab_poly]
    root.prism(cornice_mid, z_attic_top, z_attic_top + 0.55, p["yaao_shadow"], cap_bottom=True, cap_top=True)
    root.prism(cornice_hi, z_attic_top + 0.55, z_cornice_top, p["yaao_trim"], cap_bottom=True, cap_top=True)
    # Recessed rooftop mechanical penthouse
    root.box((58.5, 91.5, z_cornice_top + 1.15), (16.0, 7.5, 2.30), p["yaao_cream"])

    # Populate each of the 10 concave front facets with paired recessed guestroom windows, belt courses & attic vents
    sign_chars = {1: "亚", 2: "奥", 4: "国", 5: "际", 7: "酒", 8: "店"}
    for i in range(n_arc):
        ax, ay = front_pts[i]
        bx, by = front_pts[i + 1]
        dx, dy = bx - ax, by - ay
        seg_w = math.hypot(dx, dy)
        # Outward normal towards (-X, -Y) is (+dy, -dx)/seg_w; yaw = atan2(dy, dx) aligns -Y outward & +X left-to-right!
        yaw = math.atan2(dy, dx)
        f_scope = root.child((ax, ay, 0.0), yaw)

        # Subtle vertical pilaster rib between curved facets
        f_scope.box((0.0, -0.08, 0.5 * (z_podium_top + z_frieze_top)), (0.28, 0.16, z_frieze_top - z_podium_top), p["yaao_trim"])
        # Continuous horizontal stone belt courses
        for zb in (z_podium_top, z_podium_top + 5 * f_h, z_podium_top + 10 * f_h, z_guest_top, z_frieze_top):
            f_scope.box((0.5 * seg_w, -0.10, zb), (seg_w + 0.05, 0.20, 0.22), p["yaao_trim"])

        # Podium windows
        _quad_face(f_scope, 0.5 * seg_w, -0.03, Z_GROUND + 1.1, seg_w * 0.68, 2.4, p["yaao_glass"])
        _quad_face(f_scope, 0.5 * seg_w, -0.03, Z_GROUND + 4.2, seg_w * 0.68, 2.1, p["yaao_glass"])

        # 15 rows of paired rectangular recessed hotel guestroom windows
        win_w = min(1.12, seg_w * 0.34)
        win_h = 1.54
        for f in range(guest_floors):
            zf = z_podium_top + f * f_h + 0.58
            for u_off in (0.28 * seg_w, 0.72 * seg_w):
                gmat = p["yaao_glass_alt"] if rng.random() < 0.28 else p["yaao_glass"]
                _quad_face(f_scope, u_off, -0.02, zf, win_w, win_h, gmat)
                # Pale stone window sill & crisp white casement mullion bar
                f_scope.box((u_off, -0.08, zf - 0.06), (win_w + 0.16, 0.16, 0.11), p["yaao_trim"])
                f_scope.box((u_off, -0.04, zf + 0.5 * win_h), (0.06, 0.06, win_h), p["pvc_white"])
                f_scope.box((u_off, -0.04, zf + 0.68 * win_h), (win_w, 0.06, 0.06), p["pvc_white"])

        # Pair of small dark square attic vent windows right under the chamfered cornice (Z = +51.7 m)
        for u_off in (0.30 * seg_w, 0.70 * seg_w):
            _quad_face(f_scope, u_off, -0.02, z_frieze_top + 0.42, 0.62, 0.62, p["win_dark"])

        # Large bold red 3D rooftop/upper-frieze characters "亚奥国际酒店" (height 3.1 m, Z ~ +48.3 m)
        if i in sign_chars:
            f_scope.text_3d(
                sign_chars[i],
                (0.5 * seg_w, -0.06, 48.35),
                3.10,
                p["sign_red"],
                max_width=3.3,
                depth=0.24,
            )

    # Prominent corner knuckle pilaster right after "店" at (59.8, 79.2)
    root.box((59.8, 79.2, 0.5 * (Z_GROUND + z_attic_top)), (0.75, 0.75, z_attic_top - Z_GROUND), p["yaao_trim"])

    # SE Return Wing face (from (59.8, 79.2) to (78.6, 84.4)) with full-height vertical glazed stairwell ribbon!
    se_dx, se_dy = p_east_end[0] - p_se[0], p_east_end[1] - p_se[1]
    se_len = math.hypot(se_dx, se_dy)
    se_yaw = math.atan2(se_dy, se_dx)
    se_scope = root.child((p_se[0], p_se[1], 0.0), se_yaw)
    stair_u = 0.54 * se_len
    stair_h = z_attic_top - Z_GROUND
    # Projecting pale cream stairwell shaft cheek walls + tall glazed landing ribbon + rooftop elevator cap
    se_scope.box((stair_u, -0.38, Z_GROUND + 0.5 * stair_h), (3.85, 0.76, stair_h), p["yaao_cream"])
    _quad_face(se_scope, stair_u, -0.78, z_podium_top + 0.4, 2.55, z_frieze_top - z_podium_top - 1.2, p["stair_glass"])
    se_scope.box((stair_u, -0.81, 0.5 * (z_podium_top + z_frieze_top)), (0.10, 0.10, z_frieze_top - z_podium_top - 1.2), p["pvc_white"])
    for f in range(guest_floors + 1):
        zf = z_podium_top + f * f_h
        se_scope.box((stair_u, -0.81, zf), (2.58, 0.12, 0.12), p["pvc_white"])
    # Small stairwell/elevator headhouse popping slightly above cornice (visible in QH_02_axis!)
    se_scope.box((stair_u, 1.4, z_cornice_top + 0.85), (4.4, 4.6, 1.70), p["yaao_cream"])
    # Attic vent openings along SE wing cornice
    for k in range(5):
        se_scope.box(((k + 0.5) * se_len / 5.0, -0.10, z_guest_top), (se_len / 5.0, 0.18, 0.20), p["yaao_trim"])
        _quad_face(se_scope, (k + 0.5) * se_len / 5.0, -0.02, z_frieze_top + 0.42, 0.62, 0.62, p["win_dark"])

    # NW gable end wall (at (42.6, 97.2), facing NW toward Macalline)
    nw_back = back_pts[0]
    nw_scope = root.child((nw_back[0], nw_back[1], 0.0), math.atan2(p_nw[1] - nw_back[1], p_nw[0] - nw_back[0]))
    nw_len = math.hypot(p_nw[0] - nw_back[0], p_nw[1] - nw_back[1])
    for f in range(guest_floors):
        zf = z_podium_top + f * f_h + 0.60
        _quad_face(nw_scope, 0.5 * nw_len, -0.03, zf, 2.2, 1.48, p["yaao_glass"])

    # Lower 4-story hotel conference & banquet podium annex (x in [58.5, 93.5], y in [48.5, 77.5], Z = -2.45..+10.8 m)
    pod_h = 13.25
    root.box((76.0, 63.0, Z_GROUND + 0.5 * pod_h), (35.0, 29.0, pod_h), p["yaao_base"])
    root.box((76.0, 63.0, Z_GROUND + pod_h + 0.24), (35.8, 29.8, 0.48), p["yaao_trim"])
    pod_w_s = root.child((58.5, 63.0, 0.0), -0.5 * math.pi)
    for f in range(4):
        zf = Z_GROUND + 1.0 + f * 3.1
        for wy in (-9.5, -3.2, 3.2, 9.5):
            _quad_face(pod_w_s, wy, -0.04, zf, 3.8, 1.95, p["yaao_glass"])


def _charcoal_brick_apartment(root, p, x0, x1, y0, y1, seed=0):
    """6F dark charcoal-grey brick apartment (#4a4d52) with white PVC windows & 2.8 m crimson roof."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    plinth_h = 0.75
    z_wall_top = 15.80  # 6 floors above z0 = -2.45 m -> wall height = 18.25 m
    wall_h = z_wall_top - Z_GROUND
    floors = 6
    f_h = (wall_h - plinth_h) / floors  # 2.917 m

    root.box((cx, cy, Z_GROUND + 0.5 * plinth_h), (w + 0.16, d + 0.16, plinth_h), p["brick_plinth"])
    root.box((cx, cy, Z_GROUND + plinth_h + 0.5 * (wall_h - plinth_h)), (w, d, wall_h - plinth_h), p["brick_dark"])
    root.box((cx, cy, z_wall_top - 0.15), (w + 0.72, d + 0.72, 0.30), p["eave_grey"])

    # Populate all 4 elevations with crisp white PVC multi-pane windows, enclosed dark-brick balconies & AC units
    elevs = (
        (x0, cy, d, -0.5 * math.pi, True),
        (cx, y0, w, 0.0, True),
        (cx, y1, w, math.pi, True),
        (x1, cy, d, 0.5 * math.pi, False),
    )
    for fx, fy, span, yaw, has_balc in elevs:
        s = root.child((fx, fy, 0.0), yaw)
        n_bays = max(3, round((span - 1.6) / 3.9))
        pitch = (span - 1.6) / n_bays
        for j in range(n_bays):
            uc = -0.5 * (span - 1.6) + (j + 0.5) * pitch
            is_balc = has_balc and (j % 2 == 1)
            if is_balc:
                bw = min(2.65, pitch * 0.76)
                s.box((uc, -0.26, Z_GROUND + plinth_h + 0.5 * (wall_h - plinth_h)), (bw, 0.52, wall_h - plinth_h), p["brick_dark"])
                for f in range(floors):
                    zf = Z_GROUND + plinth_h + f * f_h
                    wh = 1.48
                    wz = zf + 1.02
                    # Crisp white PVC outer window frame + 3-pane vertical muntins
                    s.box((uc, -0.50, wz + 0.5 * wh), (bw - 0.18, 0.08, wh + 0.14), p["pvc_white"])
                    _quad_face(s, uc, -0.55, wz, bw - 0.32, wh, p["win_dark"])
                    for m_off in (-0.24 * bw, 0.0, 0.24 * bw):
                        s.box((uc + m_off, -0.56, wz + 0.5 * wh), (0.06, 0.04, wh), p["pvc_white"])
                    s.box((uc, -0.56, wz + 0.68 * wh), (bw - 0.30, 0.04, 0.06), p["pvc_white"])
            else:
                ww = min(1.85, pitch * 0.56)
                for f in range(floors):
                    zf = Z_GROUND + plinth_h + f * f_h
                    wh = 1.38
                    wz = zf + 0.96
                    s.box((uc, -0.03, wz + 0.5 * wh), (ww + 0.16, 0.09, wh + 0.16), p["pvc_white"])
                    _quad_face(s, uc, -0.085, wz, ww, wh, p["win_dark"])
                    s.box((uc, -0.095, wz + 0.5 * wh), (0.06, 0.04, wh), p["pvc_white"])
                    s.box((uc, -0.095, wz + 0.66 * wh), (ww, 0.04, 0.06), p["pvc_white"])
                    if rng.random() < 0.48:
                        ac_u = uc + (0.5 * ww + 0.42) * (1.0 if j % 2 == 0 else -1.0)
                        if abs(ac_u) < 0.5 * span - 0.6:
                            s.box((ac_u, -0.20, wz + 0.28), (0.76, 0.34, 0.52), p["ac_unit"])

    # 2.8 m-tall bright crimson-red pitched hipped roof (Z = +15.80 .. +18.60 m)
    _hipped_roof(
        root,
        cx,
        cy,
        z_wall_top,
        w + 0.80,
        d + 0.80,
        2.80,
        p["crimson_roof"],
        soffit_mat=p["eave_grey"],
        ridge_mat=p["crimson_ridge"],
    )

    # Characteristic roof dormer gables facing G6 (-X) and approaching camera (-Y)
    dormer_specs = [
        (x0 + 1.35, cy - 0.24 * d, -0.5 * math.pi),
        (x0 + 1.35, cy + 0.24 * d, -0.5 * math.pi),
        (cx - 0.18 * w, y0 + 1.35, 0.0),
        (cx + 0.18 * w, y0 + 1.35, 0.0),
    ]
    for dx, dy, dyaw in dormer_specs:
        ds = root.child((dx, dy, 0.0), dyaw)
        ds.box((0.0, 0.25, z_wall_top + 0.92), (2.30, 2.10, 1.55), p["brick_dark"])
        ds.box((0.0, -0.78, z_wall_top + 0.95), (1.35, 0.10, 1.05), p["pvc_white"])
        _quad_face(ds, 0.0, -0.84, z_wall_top + 0.48, 1.18, 0.90, p["win_dark"])
        _hipped_roof(root, dx, dy, z_wall_top + 1.65, 2.65, 2.55, 0.72, p["crimson_roof"], soffit_mat=p["pvc_white"])


def _build_foreground_brick_apartments(root, p):
    """2. Foreground 6F Dark Charcoal-Grey Brick Apartments with Bright Red Pitched Roofs."""
    # Primary block at x in [+32.5, +56.0], y in [+10.0, +38.5] + twin north compound wing at y in [+41.5, +58.5]
    # standing directly in front of Ya'ao Hotel in both Main (86 deg) and Offset (82 deg) views at ~1/3 height!
    _charcoal_brick_apartment(root, p, 32.5, 56.0, 10.0, 38.5, seed=2201)
    _charcoal_brick_apartment(root, p, 32.8, 54.2, 41.5, 58.5, seed=2202)


def _diamond_panel_grid(scope, u0, u1, z0, z1, pitch, mat_hi, mat_shadow):
    """Procedural 3D 45-degree diamond-quilted facade relief matching Red Star Macalline."""
    cols = max(2, int((u1 - u0) // pitch))
    rows = max(2, int((z1 - z0) // pitch))
    du = (u1 - u0) / cols
    dz = (z1 - z0) / rows
    diag_s = min(du, dz) * 0.66
    q_pi = 0.25 * math.pi
    for r in range(rows):
        zc = z0 + (r + 0.5) * dz
        for c in range(cols):
            uc = u0 + (c + 0.5) * du
            scope.box((uc, -0.09, zc), (diag_s, 0.14, diag_s), mat_hi, local_yaw=q_pi)
            if (r + c) % 2 == 0:
                scope.box((uc, -0.17, zc), (0.20, 0.05, 0.20), mat_shadow)


def _build_red_star_macalline(root, p):
    """3. Red Star Macalline (红星美凯龙): x in [+33,+88], y in [+108,+168], z0=-2.45 to Z=+19.5 m."""
    x0, x1 = 33.0, 88.0
    y0, y1 = 108.0, 168.0
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)  # (60.5, 138.0)
    w, d = x1 - x0, y1 - y0  # 55.0 x 60.0 m
    z_top = 19.50
    tot_h = z_top - Z_GROUND  # 21.95 m (5 commercial levels)
    z_ground_band = 2.65  # Retail showroom base Z = -2.45 .. +2.65 m

    # Core commercial box
    root.box((cx, cy, Z_GROUND + 0.5 * tot_h), (w, d, tot_h), p["mac_cream"])
    root.box((cx, cy, z_top + 0.18), (w + 0.40, d + 0.40, 0.36), p["silver_metal"])

    # Dark blue-green glazed recessed SW corner atrium (#334849, prominent in QH_02_axis!)
    # Carving visual depth on South face (x in [33.2, 57.5], y = 108.0) & SW West corner (y in [108.2, 117.5])
    z_atr_top = 15.10
    atr_h = z_atr_top - (Z_GROUND + 0.35)
    south_atr = root.child((45.5, y0, 0.0), 0.0)
    _quad_face(south_atr, 0.0, -0.06, Z_GROUND + 0.35, 24.0, atr_h, p["mac_atrium"])
    for mu in range(-12, 13, 3):
        south_atr.box((float(mu), -0.14, Z_GROUND + 0.35 + 0.5 * atr_h), (0.14, 0.22, atr_h), p["mac_atrium_dark"])
    for mz in (1.8, 6.2, 10.6, z_atr_top):
        south_atr.box((0.0, -0.14, mz), (24.2, 0.24, 0.20), p["mac_atrium_dark"])

    west_atr = root.child((x0, 112.8, 0.0), -0.5 * math.pi)
    _quad_face(west_atr, 0.0, -0.06, Z_GROUND + 0.35, 9.2, atr_h, p["mac_atrium"])
    for mu in (-4.5, -1.5, 1.5, 4.5):
        west_atr.box((mu, -0.14, Z_GROUND + 0.35 + 0.5 * atr_h), (0.14, 0.22, atr_h), p["mac_atrium_dark"])

    # 3D diamond-patterned pale cream upper facade along South (y=108) & West service road (x=33)
    south_s = root.child((cx, y0, 0.0), 0.0)
    _diamond_panel_grid(south_s, -0.5 * w + 0.6, -3.0, z_atr_top + 0.3, z_top - 0.3, 2.15, p["mac_highlight"], p["mac_atrium_dark"])
    _diamond_panel_grid(south_s, -3.0, 0.5 * w - 0.6, z_ground_band + 0.3, z_top - 0.3, 2.25, p["mac_highlight"], p["mac_atrium_dark"])

    west_s = root.child((x0, cy, 0.0), -0.5 * math.pi)
    _diamond_panel_grid(west_s, -0.5 * d + 0.6, 0.5 * d - 9.8, z_ground_band + 0.4, z_top - 0.3, 2.20, p["mac_highlight"], p["mac_atrium_dark"])
    _diamond_panel_grid(west_s, 0.5 * d - 9.8, 0.5 * d - 0.6, z_atr_top + 0.3, z_top - 0.3, 2.15, p["mac_highlight"], p["mac_atrium_dark"])

    # Ground-floor dark brand storefronts, glass entrance canopy & warm tan-stone wing (QH_02_facade)
    west_s.box((-4.0, -0.15, Z_GROUND + 0.5 * (z_ground_band - Z_GROUND)), (38.0, 0.34, z_ground_band - Z_GROUND), p["mac_shop_dark"])
    _quad_face(west_s, -4.0, -0.34, Z_GROUND + 0.25, 35.5, 3.65, p["clear_glass"])
    root.box((32.5, 118.5, Z_GROUND + 2.85), (1.4, 15.0, 5.70), p["mac_tan"])
    # Glass & steel entrance canopy projecting to x = +31.1 (> +30.0)
    root.box((31.95, 141.0, 2.55), (2.1, 24.0, 0.22), p["clear_glass"])
    for cy_b in range(130, 153, 4):
        root.beam((33.0, float(cy_b), 3.35), (31.0, float(cy_b), 2.60), 0.09, 0.12, p["silver_metal"])
    # Three forecourt stainless flagpoles at x = +30.9 (> +30.0)
    for idx, fy in enumerate((131.5, 134.5, 137.5)):
        root.cylinder((30.9, fy, Z_GROUND), (30.9, fy, 9.8), 0.08, p["silver_metal"], segments=8)
        if idx == 1:
            root.box((31.45, fy + 0.2, 8.95), (1.05, 0.06, 0.72), p["sign_red"])

    # Golden-bronze rooftop sign "M 红星美凯龙" facing -X / -Y at Z = +20.6 m (seen in QH_02_axis!)
    roof_sign = root.child((44.2, y0 + 0.45, 0.0), -0.24)
    for tx in (-8.0, -4.0, 0.0, 4.0, 8.0):
        roof_sign.beam((tx, 0.35, z_top + 0.2), (tx, 1.35, z_top + 0.2), 0.12, 0.14, p["steel_truss"])
        roof_sign.box((tx, 0.35, z_top + 1.15), (0.12, 0.12, 2.1), p["steel_truss"])
    roof_sign.box((0.0, 0.28, 20.65), (18.4, 0.12, 0.14), p["steel_truss"])
    roof_sign.text_3d("M", (-7.8, 0.0, 20.75), 2.55, p["sign_gold"], max_width=3.2, depth=0.22)
    roof_sign.text_3d("红星美凯龙", (1.4, 0.0, 20.62), 1.98, p["sign_gold"], max_width=13.5, depth=0.20)

    # Service-road West upper facade signage "红星美凯龙 MACALLINE" (seen in QH_02_facade)
    west_s.text_3d("红星美凯龙 · MACALLINE", (-2.0, -0.26, 17.15), 1.85, p["sign_blue"], max_width=32.0, depth=0.14)


def _highrise_slab(root, p, x0, x1, y0, y1, z_top, body_key, trim_key, seed=0):
    """Distant residential/office slab tower grounded at z0 = -2.45 m."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    tot_h = z_top - Z_GROUND
    floors = max(6, round((tot_h - 3.2) / 2.85))
    f_h = (tot_h - 3.2) / floors

    root.box((cx, cy, Z_GROUND + 0.5 * tot_h), (w, d, tot_h), p[body_key])
    root.box((cx, cy, z_top + 0.25), (w + 0.55, d + 0.55, 0.50), p[trim_key])
    root.box((cx, cy, z_top + 1.45), (0.44 * w, 0.42 * d, 1.90), p[body_key])

    for fx, fy, span, yaw in (
        (cx, y0, w, 0.0),
        (x0, cy, d, -0.5 * math.pi),
        (cx, y1, w, math.pi),
        (x1, cy, d, 0.5 * math.pi),
    ):
        s = root.child((fx, fy, 0.0), yaw)
        n_cols = max(3, round((span - 2.0) / 3.8))
        pitch = (span - 2.0) / n_cols
        for j in range(n_cols):
            uc = -0.5 * (span - 2.0) + (j + 0.5) * pitch
            # Alternating vertical recessed balcony/window stacks
            if j % 2 == 1:
                s.box((uc, -0.22, Z_GROUND + 0.5 * tot_h), (pitch * 0.64, 0.44, tot_h - 0.8), p[trim_key])
            for f in range(1, floors + 1):
                zf = Z_GROUND + 1.2 + (f - 1) * f_h
                _quad_face(
                    s,
                    uc,
                    -0.46 if j % 2 == 1 else -0.04,
                    zf + 0.82,
                    pitch * 0.52,
                    f_h - 1.15,
                    p["win_dark" if rng.random() > 0.2 else "yaao_glass"],
                )


def _build_horizon_closures(root, p):
    """4. Far-North (20F, Z=+52 m), Far-East (17F, Z=+44 m) & SE rear (8F, Z=+24 m) horizon blocks."""
    # Far-North 20F residential slab tower visible beyond Red Star Macalline in QH_02_axis!
    _highrise_slab(root, p, 38.0, 72.0, 180.0, 204.0, 52.0, "res_beige", "res_sand", seed=2401)
    # Far-East 17F residential slab tower behind Red Star Macalline
    _highrise_slab(root, p, 76.0, 104.0, 125.0, 168.0, 44.0, "res_sand", "yaao_trim", seed=2402)
    # SE block behind/beside camera closing reverse & oblique reflections
    _highrise_slab(root, p, 34.0, 68.0, -75.0, -5.0, 24.0, "res_grey", "eave_grey", seed=2403)


def _campus_low_block(root, p, x0, x1, y0, y1, floors, body_key, trim_key, *, pitched_red=False):
    """Low 3-5 story institutional/residential building on West parcel (z0 = -2.45 m)."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    f_h = 3.15
    tot_h = 0.65 + floors * f_h  # Z_top in [+7.6 .. +13.3 m]
    z_top = Z_GROUND + tot_h

    root.box((cx, cy, Z_GROUND + 0.5 * tot_h), (w, d, tot_h), p[body_key])
    root.box((cx, cy, z_top + 0.16), (w + 0.50, d + 0.50, 0.32), p[trim_key])
    if pitched_red:
        _hipped_roof(root, cx, cy, z_top + 0.32, w + 0.70, d + 0.70, 1.85, p["crimson_roof"], soffit_mat=p[trim_key])

    # East face (x = x1, facing +X toward G6 through bare winter tree trunks!) & North/South ends
    for fx, fy, span, yaw in (
        (x1, cy, d, 0.5 * math.pi),
        (cx, y0, w, 0.0),
        (cx, y1, w, math.pi),
    ):
        s = root.child((fx, fy, 0.0), yaw)
        n_bays = max(3, round((span - 2.0) / 3.6))
        pitch = (span - 2.0) / n_bays
        for f in range(floors):
            zf = Z_GROUND + 0.65 + f * f_h
            s.box((0.0, -0.06, zf + 0.10), (span + 0.08, 0.14, 0.18), p[trim_key])
            for j in range(n_bays):
                uc = -0.5 * (span - 2.0) + (j + 0.5) * pitch
                _quad_face(s, uc, -0.04, zf + 0.92, pitch * 0.56, 1.55, p["win_dark"])
                s.box((uc, -0.05, zf + 1.70), (pitch * 0.60, 0.08, 0.08), p["pvc_white"])


def _build_west_campus_buildings(root, p):
    """5. West Side Low 3-5F Campus/Compound Buildings (x in [-74.0, -44.0], z0=-2.45..Z=+13.5 m)."""
    _campus_low_block(root, p, -72.0, -46.0, -38.0, 10.0, 4, "campus_grey", "campus_cream")
    _campus_low_block(root, p, -73.5, -44.5, 22.0, 68.0, 5, "campus_brick", "campus_cream")
    _campus_low_block(root, p, -74.0, -45.5, 78.0, 122.0, 4, "campus_cream", "yaao_trim", pitched_red=True)
    # Low terracotta-roofed campus gatehouse pavilion peeking through winter trees at x = -41.5, y = +94.0
    root.box((-41.5, 94.0, Z_GROUND + 2.15), (5.2, 8.6, 4.30), p["campus_cream"])
    _hipped_roof(root, -41.5, 94.0, Z_GROUND + 4.30, 6.0, 9.4, 1.35, p["crimson_roof"], soffit_mat=p["pvc_white"])
    _campus_low_block(root, p, -73.0, -46.5, 132.0, 165.0, 4, "campus_grey", "eave_grey")


def build_blocks(ir, root):
    """Assemble all urban blocks and architectural landmarks for g6-beishatan in local metres."""
    p = _palette(ir)
    _build_parcel_grounds(root, p)
    from road import EAST_SHIFT
    east = root.child((EAST_SHIFT,0.,0.))
    _build_yaao_hotel(east, p)
    _build_foreground_brick_apartments(east, p)
    _build_red_star_macalline(east, p)
    _build_horizon_closures(east, p)
    _build_west_campus_buildings(root, p)


build = build_blocks
