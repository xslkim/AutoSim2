"""Beichen West Rd Pangu Plaza & National Aquatics Center "Water Cube" (oly) urban blocks.

Clean-room procedural DistrictIR architecture in local axis-aligned ENU metres:
  origin = (-6450.0, 8880.0, 0.0), rotation_deg = 0.0
  +X = East (m), +Y = North (m), +Z = Up (m, plaza/podium datum = +0.15 m).
  HARD TILE [-7, 8] BOUNDS: x in [-135.0, +345.0], y in [-160.0, +118.5] (Y=9000 is y=+120.0!).

Landmarks & Architectural Signatures:
  1. West Zone (x in [-118, -24.3]) — Pangu Plaza (盘古大观, OLY_02_facade & OLY_02_axis left):
     - Monumental 4-story fluted ivory-white granite colonnade (y in [-126, +112], Z = 0.15..17.5 m)
       with 6.8 m pier spacing, north hotel/office drop-off dark portico (y in [+23.8, +37.4]),
       recessed dark purple-violet reflective glass overlaid with 3D white steel diagonal diamond
       lattices (5x11 diamond trellis per bay), ceremonial white diamond-grilled doors, and
       sculpted white granite entablature cornice.
     - Three luxury white granite towers (Tower South y in [-42,+12], dramatic 12 m sky-canyon
       gap y in [+12,+24], Tower North y in [+24,+78] at Z = 17.45..84.5 m, plus South-3 tower
       y in [-112,-56]) with 10x18 sky-blue reflective window grids and sweeping 3.3 m-overhanging
       upward-flared Chinese flying-eave crowns over open dark attic colonnades (Z = 84.5..90.8 m).
  2. East of Beichen West Rd (OLY_02_axis midground-right):
     - Digital Beijing four monumental vertical travertine-stone monolith slabs (x in [+42,+80],
       y in [+38,+104], Z = 0.15..34.5 m) separated by full-height dark-glazed vertical slots.
     - National Indoor Stadium curved wave-roof glass pavilion (x in [+54,+104], y in [-55,+18],
       Z = 0.15..22.5 m) with undulating silver metallic roof fascia.
  3. East Zone (x in [+108.5, +237.3], y in [-85.5, +87.5]) — Water Cube (国家游泳中心“水立方”):
     - Deterministic multi-scale Voronoi / Weaire-Phelan cellular tiling (~165 irregular 5/6/7-sided
       soap-bubble cells clipped cleanly via Shapely 2.2) across the 170 m x 29.8 m East facade,
       North/South returns, and roof rim, with dark-silver steel space-frame channel ribs and
       3D multi-ring smooth-shaded puffed ETFE membrane pillow domes (+0.52 m outward relief).
     - Asymmetric sky-blue cantilevered East 1 Gate portal frame (x out to +237.2, y in [-14.5,+19.5],
       Z = 0.15..5.45 m) with white soffit, intermediate white pier, glazed turnstile lobby,
       white queue guardrails, and "国家游泳中心 · WATER CUBE" fascia emblem.
     - Distant eastern apartment horizon silhouettes (x in [+328,+343], y in [+45,+112]).
"""

from __future__ import annotations

import math
from random import Random

import shapely
from shapely.geometry import MultiPoint, Polygon, box as shapely_box


Z0 = 0.15


def _palette(ir):
    def m(name, color, kind="plain", rough=0.58, metal=0.0, emit=0.0):
        return ir.mat("OLY_B_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        # Ground & park slabs
        "west_plaza": m("west_granite_plaza", "#aba9a2", "stone", 0.74),
        "east_park": m("east_park_pave", "#a2a099", "stone", 0.76),
        "plaza_dark": m("plaza_skirt", "#73736e", "stone", 0.78),
        "park_lawn": m("winter_park_lawn", "#556046", "leaf", 0.86),
        # Pangu Plaza granite, diamond lattice & glass
        "pangu_granite": m("pangu_white_granite", "#eceae4", "stone", 0.62),
        "pangu_trim": m("pangu_bright_granite", "#f2f0ea", "stone", 0.56),
        "pangu_shadow": m("pangu_granite_shade", "#dad7cf", "stone", 0.66),
        "pangu_eave_metal": m("pangu_flying_eave_cap", "#d6dce0", "metal", 0.30, 0.52),
        "pangu_violet": m("pangu_purple_glass", "#3c2d42", "facade_glass", 0.085, 0.42),
        "pangu_violet_alt": m("pangu_purple_glass2", "#47354f", "facade_glass", 0.10, 0.40),
        "lattice_white": m("diamond_steel_white", "#efeee9", "paint", 0.30, 0.16),
        "pangu_sky": [
            m("pangu_sky_0", "#55748e", "facade_glass", 0.085, 0.42),
            m("pangu_sky_1", "#60809b", "facade_glass", 0.105, 0.40),
            m("pangu_sky_2", "#4b6982", "facade_glass", 0.120, 0.42),
            m("pangu_sky_3", "#6989a4", "facade_glass", 0.095, 0.38),
        ],
        "attic_dark": m("pangu_attic_void", "#1b2027", "plain", 0.84),
        "portico_warm": m("portico_ceiling_glow", "#d8cab0", "plain", 0.55, 0.0, 0.22),
        # Digital Beijing Monoliths & National Indoor Stadium Wave Pavilion
        "travertine": m("monolith_travertine", "#cfc8ba", "stone", 0.68),
        "travertine_dark": m("monolith_groove", "#9c9689", "stone", 0.74),
        "slot_glass": m("monolith_slot_glass", "#2f3d47", "facade_glass", 0.11, 0.40),
        "stadium_glass": m("stadium_curtain_glass", "#4a636d", "facade_glass", 0.10, 0.42),
        "stadium_silver": m("stadium_wave_roof", "#c8cfd6", "metal", 0.28, 0.70),
        "stadium_soffit": m("stadium_warm_soffit", "#c8b79e", "metal", 0.38, 0.35),
        # Water Cube ETFE pillows, space-frame ribs, concrete moat & sky-blue portal
        # Note: rough < 0.32 with kind="paint" preserves smooth=True membrane normals + clearcoat sky sheen!
        "etfe": [
            m("etfe_pillow_0", "#7992ab", "paint", 0.21, 0.15, 0.02),
            m("etfe_pillow_1", "#859fb8", "paint", 0.23, 0.14, 0.02),
            m("etfe_pillow_2", "#6e87a0", "paint", 0.25, 0.16, 0.015),
            m("etfe_pillow_3", "#8ea8c1", "paint", 0.19, 0.13, 0.025),
        ],
        "etfe_rib": m("etfe_spaceframe_rib", "#4c5661", "metal", 0.42, 0.55),
        "etfe_backing": m("etfe_core_backing", "#374656", "plain", 0.72),
        "wc_plinth": m("wc_moat_concrete", "#c8c6be", "concrete", 0.72),
        "wc_louver": m("wc_base_louver", "#4a5056", "metal", 0.46, 0.42),
        "portal_blue": m("wc_portal_skyblue", "#4fb0dc", "paint", 0.27, 0.18, 0.03),
        "portal_cyan": m("wc_portal_lightcyan", "#7ac7e8", "paint", 0.26, 0.14, 0.04),
        "portal_soffit": m("wc_portal_soffit", "#eaeeef", "paint", 0.30, 0.06, 0.06),
        "wc_lobby_glass": m("wc_lobby_teal_glass", "#1c3847", "facade_glass", 0.09, 0.38),
        "clear_glass": m("clear_glass", "#9bb7c3", "glass", 0.07, 0.05),
        "rail_white": m("queue_rail_white", "#eff2f4", "metal", 0.28, 0.32),
        "sign_navy": m("wc_sign_navy", "#1c3b68", "paint", 0.28, 0.10),
        "sign_white": m("sign_white", "#f4f6f8", "paint", 0.25, 0.05, 0.12),
        # Distant horizon blocks
        "dist_grey": m("distant_apt_grey", "#9da2a6", "concrete", 0.76),
        "dist_beige": m("distant_apt_beige", "#b8b4aa", "concrete", 0.74),
        "silver_mullion": m("silver_mullion", "#a7afb6", "metal", 0.32, 0.65),
    }
    return p


def _quad_face(scope, x, y, z, w, h, mat):
    """Vertical quad in local XZ plane at Y=y facing -Y (CCW from -Y)."""
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _build_parcel_grounds(root, p):
    """Grounded parcel aprons outside Beichen West Rd [-24,+33] and Water Cube East Plaza [237.5,342]."""
    # West Pangu Plaza parcel ground: x in [-132.0, -24.06], y in [-155.0, +117.2]
    root.box((-78.03, -18.9, -0.05), (107.94, 272.2, 0.40), p["west_plaza"])
    root.box((-24.25, -18.9, -0.14), (0.50, 272.0, 0.24), p["plaza_dark"])

    # East Olympic Park / Stadium / Water Cube base parcel: x in [+33.06, +237.44], y in [-155.0, +117.2]
    root.box((135.25, -18.9, -0.05), (204.38, 272.2, 0.40), p["east_park"])
    root.box((33.25, -18.9, -0.14), (0.50, 272.0, 0.24), p["plaza_dark"])
    # Manicured winter park lawn strips behind East Beichen West Rd tree row
    for y0, y1 in ((-130.0, -60.0), (-52.0, 22.0), (34.0, 110.0)):
        root.box((37.4, 0.5 * (y0 + y1), Z0 + 0.02), (6.2, y1 - y0, 0.04), p["park_lawn"])

    # Far-east horizon strip ground: x in [+327.0, +344.2], y in [+42.0, +115.0]
    root.box((335.6, 78.5, -0.05), (17.2, 73.0, 0.40), p["east_park"])


def _diamond_trellis_bay(root, x_lat, y0, y1, z0, z1, nx, nz, rib_mat):
    """Clipped 3D diagonal diamond white-steel lattice inside [y0, y1] x [z0, z1] at X = x_lat."""
    w = y1 - y0
    h = z1 - z0
    dy = w / nx
    dz = h / nz
    slope = dz / dy  # dz / dy for +diagonal: z - z0 = slope * (y - y_start)

    # Family 1 (+slope): z(y) = z0 + slope * (y - (y0 + k * dy)), k in range(-nz, nx + 1)
    # Family 2 (-slope): z(y) = z0 - slope * (y - (y0 + k * dy)), k in range(0, nx + nz + 1)
    for sgn in (1.0, -1.0):
        k_range = range(-nz, nx + 1) if sgn > 0 else range(0, nx + nz + 1)
        for k in k_range:
            yk = y0 + k * dy
            pts = []
            for yy in (y0, y1):
                zz = z0 + sgn * slope * (yy - yk)
                if z0 - 1e-4 <= zz <= z1 + 1e-4:
                    pts.append((yy, min(z1, max(z0, zz))))
            for zz in (z0, z1):
                yy = yk + (zz - z0) / (sgn * slope)
                if y0 + 1e-4 < yy < y1 - 1e-4:
                    pts.append((yy, zz))
            if len(pts) >= 2:
                pts.sort()
                ya, za = pts[0]
                yb, zb = pts[-1]
                if math.hypot(yb - ya, zb - za) > 0.25:
                    root.beam((x_lat, ya, za), (x_lat, yb, zb), 0.082, 0.095, rib_mat)


def _pangu_flying_eave_tower(root, p, x0, x1, y0, y1, z_base, floors, f_h, seed=0):
    """Pangu Plaza white granite luxury tower with 10x18 window grid & flared Chinese flying-eave crown."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w_x, l_y = x1 - x0, y1 - y0
    body_h = floors * f_h
    z_neck = z_base + body_h

    # Main white granite shaft core
    root.box((cx, cy, z_base + 0.5 * body_h), (w_x, l_y, body_h), p["pangu_granite"])

    # Four elevations: regular white-granite pilaster/spandrel grid with recessed sky-blue windows
    sides = (
        (x1, cy, l_y, 0.5 * math.pi, 10),   # East primary facade (10 bays across 54 m)
        (cx, y0, w_x, 0.0, 8),              # South flank (8 bays across 43.5 m, prominent in OLY_02_facade!)
        (cx, y1, w_x, math.pi, 8),          # North flank
        (x0, cy, l_y, -0.5 * math.pi, 10),  # West rear facade
    )
    for fx, fy, span, yaw, n_bays in sides:
        s = root.child((fx, fy, 0.0), yaw)
        corner_margin = 1.9
        inner_span = span - 2.0 * corner_margin
        pitch = inner_span / n_bays
        win_w = pitch * 0.74
        win_h = f_h * 0.58

        # Corner broad white granite pilasters & intermediate vertical mullions
        for sgn in (-1.0, 1.0):
            s.box((sgn * (0.5 * span - 0.5 * corner_margin), -0.10, z_base + 0.5 * body_h), (corner_margin, 0.22, body_h), p["pangu_granite"])
        for j in range(n_bays + 1):
            up = -0.5 * inner_span + j * pitch
            s.box((up, -0.09, z_base + 0.5 * body_h), (pitch - win_w, 0.20, body_h), p["pangu_granite"])

        for j in range(n_bays):
            uc = -0.5 * inner_span + (j + 0.5) * pitch
            tint = rng.randrange(4)
            for f in range(floors):
                if rng.random() < 0.24:
                    tint = rng.randrange(4)
                zf = z_base + f * f_h + 0.88
                _quad_face(s, uc, -0.02, zf, win_w, win_h, p["pangu_sky"][tint])
                # Crisp pale granite sill & central vertical silver window mullion
                s.box((uc, -0.10, zf - 0.08), (win_w + 0.14, 0.22, 0.14), p["pangu_trim"])
                s.box((uc, -0.04, zf + 0.5 * win_h), (0.07, 0.08, win_h), p["silver_mullion"])

    # --- Iconic Sweeping Chinese Flying-Eave Crown (弧形大挑檐飞顶, Z = z_neck .. z_neck + 6.3 m) ---
    # 1) Stepped granite neck cornice
    root.box((cx, cy, z_neck + 0.32), (w_x + 0.90, l_y + 0.90, 0.64), p["pangu_trim"])

    # 2) Recessed dark attic gallery (3.35 m tall) with open perimeter white granite colonnade struts
    attic_h = 3.35
    z_attic0 = z_neck + 0.64
    z_eave0 = z_attic0 + attic_h
    root.box((cx, cy, z_attic0 + 0.5 * attic_h), (w_x - 4.4, l_y - 4.4, attic_h), p["attic_dark"])
    # Dark mechanical louver corner screen block (matching dark top-left attic bay of Tower North in OLY_02_facade!)
    root.box((x1 - 2.6, y0 + 5.8, z_attic0 + 0.5 * attic_h), (4.2, 9.6, attic_h), p["attic_dark"])

    # Open perimeter white granite colonnade piers around all 4 attic faces
    for py_idx in range(11):
        py = y0 + 1.2 + py_idx * ((l_y - 2.4) / 10.0)
        for px in (x0 + 0.75, x1 - 0.75):
            if px > cx and py < y0 + 10.2:
                continue  # Keep dark corner screen uninterrupted on SE corner
            root.box((px, py, z_attic0 + 0.5 * attic_h), (0.95, 0.95, attic_h), p["pangu_trim"])
    for px_idx in range(1, 8):
        px = x0 + 1.2 + px_idx * ((w_x - 2.4) / 8.0)
        for py in (y0 + 0.75, y1 - 0.75):
            if py < cy and px > x1 - 4.8:
                continue
            root.box((px, py, z_attic0 + 0.5 * attic_h), (0.95, 0.95, attic_h), p["pangu_trim"])

    # 3) Broad 3.3 m-overhanging upward-flared 3-tier Chinese cornice roof + underside radial rafters!
    tiers = (
        (0.00, 0.52, 1.25, p["pangu_shadow"]),
        (0.52, 1.18, 2.35, p["pangu_trim"]),
        (1.18, 1.85, 3.30, p["pangu_eave_metal"]),
    )
    for dz0, dz1, ovh, tmat in tiers:
        tw0, tl0 = w_x + 2.0 * max(0.3, ovh - 0.95), l_y + 2.0 * max(0.3, ovh - 0.95)
        tw1, tl1 = w_x + 2.0 * ovh, l_y + 2.0 * ovh
        hx0, hy0 = 0.5 * tw0, 0.5 * tl0
        hx1, hy1 = 0.5 * tw1, 0.5 * tl1
        za, zb = z_eave0 + dz0, z_eave0 + dz1
        verts = [
            (cx - hx0, cy - hy0, za),
            (cx + hx0, cy - hy0, za),
            (cx + hx0, cy + hy0, za),
            (cx - hx0, cy + hy0, za),
            (cx - hx1, cy - hy1, zb),
            (cx + hx1, cy - hy1, zb),
            (cx + hx1, cy + hy1, zb),
            (cx - hx1, cy + hy1, zb),
        ]
        # Outward flared soffit & fascia quads + top cap + bottom soffit
        root.mesh(
            verts,
            [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)],
            tmat,
        )

    # Exposed white granite underside flying rafters (椽子) visible looking up in OLY_02_facade!
    for py_idx in range(21):
        ry = y0 - 1.2 + py_idx * ((l_y + 2.4) / 20.0)
        root.beam((x1 - 0.4, ry, z_eave0 + 0.08), (x1 + 3.05, ry, z_eave0 + 1.45), 0.24, 0.22, p["pangu_trim"])
    for px_idx in range(17):
        rx = x0 - 1.2 + px_idx * ((w_x + 2.4) / 16.0)
        for sgn in (-1.0, 1.0):
            ry0 = y1 - 0.4 if sgn > 0 else y0 + 0.4
            ry1 = y1 + 3.05 if sgn > 0 else y0 - 3.05
            root.beam((rx, ry0, z_eave0 + 0.08), (rx, ry1, z_eave0 + 1.45), 0.24, 0.22, p["pangu_trim"])


def _build_pangu_plaza(root, p):
    """1. Pangu Plaza (盘古大观): Monumental 4F White Granite Colonnade + 3 Flying-Eave Towers."""
    col_y0, col_y1 = -126.0, 112.0  # Strictly <= +118.5!
    col_x0, col_x1 = -63.0, -24.8
    col_cx, col_cy = 0.5 * (col_x0 + col_x1), 0.5 * (col_y0 + col_y1)
    podium_h = 17.30  # Z = +0.15 .. +17.45 m

    # Recessed dark podium backing volume
    # Keep the north portico open behind its columns.
    for lo,hi,x in ((-125.4,24.4,-28.2),(24.4,36.4,-37.5),(36.4,111.4,-28.2)):
        root.box(((-63+x)/2,(lo+hi)/2,8.25),(63+x,hi-lo,16.2),p["attic_dark"])
    root.box((-31.6,30.4,.105),(13.6,11.98,.09),p["west_plaza"])
    for y in (26.5,30.4,34.3):
        root.box((-37.24,y,3.0),(.10,3.7,5.68),p["clear_glass"])
        root.box((-37.14,y,2.8),(.09,3.75,.094),p["silver_mullion"])
        root.box((-37.14,y-1.88,3.),(.09,.12,5.7),p["silver_mullion"])

    # Continuous sculpted white granite entablature frieze & multi-stepped cornice (Z = +16.15 .. +17.55 m)
    root.box((-43.9, col_cy, 16.55), (38.2, col_y1 - col_y0 + 0.4, 0.80), p["pangu_granite"])
    root.box((-43.75, col_cy, 17.15), (38.6, col_y1 - col_y0 + 0.9, 0.44), p["pangu_trim"])
    root.box((-43.65, col_cy, 17.47), (38.9, col_y1 - col_y0 + 1.2, 0.22), p["pangu_trim"])
    # Continuous granite base stylobate sill along x = -25.8
    for lo,hi in ((-126.,24.4),(36.4,112.)):
        for x,w,z in ((-25.9,2.4,.4),(-24.48,.45,.27),(-24.04,.45,.13)):
            root.box((x,(lo+hi)/2,Z0+.5*z),(w,hi-lo,z),p["pangu_granite"])

    # Massive chamfered/fluted ivory-white granite colonnade piers every 6.80 m (35 bays = 238.0 m)
    n_bays = 35
    bay_pitch = (col_y1 - col_y0) / n_bays  # 6.80 m exact!
    pier_wy, pier_dx = 1.65, 1.85
    pier_x = -25.45  # Front face at -24.525 < -24.0!

    for idx in range(n_bays + 1):
        py = col_y0 + idx * bay_pitch
        # Leave double-span open gap at y in [+23.8, +37.4] (skip pier at idx=23, py=+30.4!) for north portico
        if idx == 23:
            continue
        # Base pedestal, fluted main granite shaft, front vertical flute pilaster & stepped capital
        root.box((pier_x, py, Z0 + 0.48), (pier_dx + 0.16, pier_wy + 0.16, 0.96), p["pangu_shadow"])
        root.box((pier_x, py, Z0 + 8.05), (pier_dx, pier_wy, 15.10), p["pangu_granite"])
        root.box((pier_x + 0.52 * pier_dx, py, Z0 + 8.05), (0.24, pier_wy * 0.66, 14.90), p["pangu_trim"])
        root.box((pier_x, py, 15.90), (pier_dx + 0.22, pier_wy + 0.22, 0.58), p["pangu_trim"])
        # Subtle horizontal granite block drum joints
        for zj in (3.2, 6.2, 9.2, 12.2):
            root.box((pier_x + 0.45 * pier_dx, py, zj), (0.34, pier_wy + 0.04, 0.06), p["pangu_shadow"])

    # Populate each colonnade bay with recessed purple-violet reflective glass + 3D white steel diamond lattice
    rng = Random(4101)
    east_glass_scope = root.child((-26.52, 0.0, 0.0), 0.5 * math.pi)
    for idx in range(n_bays):
        by0 = col_y0 + idx * bay_pitch + 0.5 * pier_wy
        by1 = col_y0 + (idx + 1) * bay_pitch - 0.5 * pier_wy
        bym = 0.5 * (by0 + by1)
        bw = by1 - by0  # 5.15 m

        # Bays 22 & 23 (y in [+24.4, +36.4]): Grand North Drop-Off Portico & Glass Mezzanine (OLY_02_axis left!)
        if idx in (22, 23):
            if idx == 22:
                port_ym = col_y0 + 23.0 * bay_pitch  # +30.4 m
                port_w = 2.0 * bay_pitch - pier_wy   # 11.95 m clear opening
                # Deep dark drop-off vestibule + warm ceiling glow + upper clear-glass mezzanine box
                root.box((-32.5, port_ym, 10.15), (12.5, port_w + 0.8, 0.35), p["portico_warm"])
                for iy in (port_ym - 3.6, port_ym + 3.6):
                    root.box((-30.2, iy, Z0 + 5.0), (1.1, 1.1, 10.0), p["pangu_shadow"])
                _quad_face(east_glass_scope, port_ym, -1.15, 10.55, port_w, 5.45, p["pangu_sky"][0])
                root.box((-25.35, port_ym, 10.45), (1.6, port_w + 0.2, 0.38), p["pangu_trim"])
                for mu in (-3.8, 0.0, 3.8):
                    root.box((-25.32, port_ym + mu, 13.28), (0.18, 0.14, 5.50), p["pangu_shadow"])
            continue

        # Standard diamond-lattice colonnade bay (Z = +0.55 .. +16.10 m)
        gmat = p["pangu_violet_alt"] if rng.random() < 0.35 else p["pangu_violet"]
        _quad_face(east_glass_scope, bym, 0.0, 0.55, bw, 15.55, gmat)
        _diamond_trellis_bay(root, -26.38, by0, by1, 0.55, 16.10, nx=5, nz=11, rib_mat=p["lattice_white"])

        # Central ceremonial white diamond-grilled double doors at idx = 19 (bym ~ +6.6 m, seen in OLY_02_facade!)
        if idx == 19:
            root.box((-26.32, bym, Z0 + 1.95), (0.20, 2.75, 3.90), p["lattice_white"])
            root.box((-26.20, bym, Z0 + 1.95), (0.06, 0.08, 3.90), p["pangu_shadow"])

    # North & South colonnade return walls (y = +112.0 and y = -126.0, x in [-63.0, -24.8])
    for ry, ryaw in ((col_y1, math.pi), (col_y0, 0.0)):
        rs = root.child((-43.9, ry, 0.0), ryaw)
        _quad_face(rs, 0.0, 0.85, 0.55, 35.0, 15.55, p["pangu_violet"])
        for k in range(6):
            ux = -17.5 + k * 7.0
            rs.box((ux, 0.25, Z0 + 8.05), (1.55, 1.65, 15.8), p["pangu_granite"])

    # --- Signature B: Three White Granite Luxury Towers with Sweeping Chinese Flying-Eave Crowns ---
    # Tower South (y in [-42.0, +12.0], 14 upper floors Z = 17.45..64.35 m, flying-eave crown to 70.5 m)
    _pangu_flying_eave_tower(root, p, -74.5, -31.0, -42.0, 12.0, z_base=17.45, floors=14, f_h=3.35, seed=4201)
    # Tower North (y in [+24.0, +78.0], separated by dramatic 12 m sky-canyon gap y in [+12.0, +24.0]!)
    _pangu_flying_eave_tower(root, p, -74.5, -31.0, 24.0, 78.0, z_base=17.45, floors=14, f_h=3.35, seed=4202)
    # Third Southern Tower (y in [-112.0, -56.0], 14 upper floors Z = 17.45..64.07 m, crown to 70.2 m)
    _pangu_flying_eave_tower(root, p, -74.5, -31.0, -112.0, -56.0, z_base=17.45, floors=14, f_h=3.33, seed=4203)


def _build_east_olympic_boulevard_blocks(root, p):
    """2. Digital Beijing 4 Travertine Monolith Slabs + National Indoor Stadium Wave-Roof Pavilion."""
    # Four Monumental Vertical Travertine-Stone Monolith Slabs (x in [+42.0, +79.5], y in [+38.0, +104.0], H=34.2 m)
    # Four N-S sculpted circuit-board stone slabs separated by 3 full-height dark-glazed vertical slots
    # (matching the 4 vertical monolith faces & 3 dark slots seen in OLY_02_axis midground-right!)
    slab_h = 34.20
    y0_m, y1_m = 38.0, 104.0
    cy_m, len_m = 0.5 * (y0_m + y1_m), y1_m - y0_m
    slab_xs = (
        (42.0, 49.4),
        (52.0, 59.4),
        (62.0, 69.4),
        (72.0, 79.4),
    )
    # Recessed dark glazed atrium connectors inside the 3 vertical slots
    root.box((60.7, cy_m, Z0 + 0.5 * (slab_h - 1.4)), (32.0, len_m - 5.0, slab_h - 1.4), p["slot_glass"])
    for idx, (sx0, sx1) in enumerate(slab_xs):
        scx, sw = 0.5 * (sx0 + sx1), sx1 - sx0
        h_var = slab_h - 0.35 * (idx % 2)
        root.box((scx, cy_m, Z0 + 0.5 * h_var), (sw, len_m, h_var), p["travertine"])
        # Carved vertical & stepped circuit-board relief grooves along West & South stone faces
        for gy in (48.0, 62.0, 78.0, 92.0):
            root.box((sx0 - 0.04, gy, Z0 + 0.5 * h_var), (0.14, 0.45, h_var - 2.0), p["travertine_dark"])
        root.box((scx, y0_m - 0.04, Z0 + 0.5 * h_var), (0.38, 0.14, h_var - 3.0), p["travertine_dark"])
    # Transverse dark-glass slot mullions facing South (-Y) toward OLY_02_axis camera
    for slot_x in (50.7, 60.7, 70.7):
        slot_s = root.child((slot_x, y0_m + 2.4, 0.0), 0.0)
        _quad_face(slot_s, 0.0, -0.04, Z0 + 0.5, 2.55, slab_h - 2.0, p["slot_glass"])
        for zf in range(5, 33, 4):
            slot_s.box((0.0, -0.10, float(zf)), (2.6, 0.22, 0.20), p["travertine_dark"])

    # National Indoor Stadium Curved Wave-Roof Pavilion (x in [+54.0, +104.0], y in [-55.0, +18.0], Z = 0.15..22.5 m)
    st_x0, st_x1 = 56.5, 102.0
    st_y0, st_y1 = -55.0, 18.0
    st_cx, st_cy = 0.5 * (st_x0 + st_x1), 0.5 * (st_y0 + st_y1)
    st_w, st_l = st_x1 - st_x0, st_y1 - st_y0
    # Stepped stone podium & reflective blue-green glass curtain-wall body
    root.box((st_cx, st_cy, Z0 + 0.75), (st_w + 3.0, st_l + 3.0, 1.50), p["wc_plinth"])
    root.box((st_cx, st_cy, Z0 + 9.8), (st_w, st_l, 17.6), p["stadium_glass"])
    # Structural inclined V-columns along West & North glass curtain walls
    for ky in range(-50, 16, 10):
        root.beam((st_x0 - 1.2, float(ky), Z0 + 1.5), (st_x0 - 0.2, float(ky) + 3.5, 18.6), 0.34, 0.36, p["stadium_silver"])
        root.beam((st_x0 - 1.2, float(ky), Z0 + 1.5), (st_x0 - 0.2, float(ky) - 3.5, 18.6), 0.34, 0.36, p["stadium_silver"])

    # Undulating double-wave silver metallic overhanging roof fascia (Z = +18.4 .. +22.5 m)
    n_seg = 24
    rx0, rx1 = 54.0, 104.0
    for i in range(n_seg):
        ya = st_y0 - 2.0 + i * ((st_l + 4.0) / n_seg)
        yb = st_y0 - 2.0 + (i + 1) * ((st_l + 4.0) / n_seg)
        ta = 2.0 * math.pi * (i / n_seg) * 1.65
        tb = 2.0 * math.pi * ((i + 1) / n_seg) * 1.65
        za_lo = 18.8 + 1.45 * math.sin(ta)
        zb_lo = 18.8 + 1.45 * math.sin(tb)
        za_hi = za_lo + 1.95
        zb_hi = zb_lo + 1.95
        # West & East silver wave fascias + top roof deck + warm metallic soffit
        root.quad((rx0, ya, za_lo), (rx0, yb, zb_lo), (rx0, yb, zb_hi), (rx0, ya, za_hi), p["stadium_silver"])
        root.quad((rx1, yb, zb_lo), (rx1, ya, za_lo), (rx1, ya, za_hi), (rx1, yb, zb_hi), p["stadium_silver"])
        root.quad((rx0, ya, za_hi), (rx1, ya, za_hi), (rx1, yb, zb_hi), (rx0, yb, zb_hi), p["stadium_silver"])
        root.quad((rx0, yb, zb_lo), (rx1, yb, zb_lo), (rx1, ya, za_lo), (rx0, ya, za_lo), p["stadium_soffit"])
    # Close North & South wave-roof gable ends
    for i_end, y_end, flip in ((0, st_y0 - 2.0, False), (n_seg, st_y1 + 2.0, True)):
        te = 2.0 * math.pi * (i_end / n_seg) * 1.65
        zlo = 18.8 + 1.45 * math.sin(te)
        zhi = zlo + 1.95
        if flip:
            root.quad((rx1, y_end, zlo), (rx0, y_end, zlo), (rx0, y_end, zhi), (rx1, y_end, zhi), p["stadium_silver"])
        else:
            root.quad((rx0, y_end, zlo), (rx1, y_end, zlo), (rx1, y_end, zhi), (rx0, y_end, zhi), p["stadium_silver"])


def _voronoi_etfe_wall(scope, u0, u1, v0, v1, p, *, seed=0, exclude_rect=None):
    """Genuine 3D Voronoi / Weaire-Phelan puffed ETFE bubble pillow wall on a -Y-facing scope.

    Generates a deterministic multi-scale soap-bubble cellular tiling over [u0, u1] x [v0, v1],
    applies partial Lloyd centroid relaxation to mimic rotated Weaire-Phelan foam polygons,
    frames every cell with dark-silver steel space-frame channel ribs, and builds a smooth-shaded
    3-ring puffed ETFE membrane dome (+0.30..+0.55 m outward relief in -Y).
    """
    rng = Random(seed)
    span_u = u1 - u0
    span_v = v1 - v0
    env = shapely_box(u0, v0, u1, v1)

    # Bimodal macro + interstitial seed lattice producing large 6/7-gons & smaller 4/5-gons
    step_u, step_v = 9.4, 8.6
    nu = max(3, round(span_u / step_u))
    nv = max(2, round(span_v / step_v))
    du, dv = span_u / nu, span_v / nv
    raw_pts = []
    for r in range(nv + 1):
        for c in range(nu + 1):
            stag = 0.5 * du if (r % 2 == 1) else 0.0
            pu = u0 + c * du + stag + rng.uniform(-0.34 * du, 0.34 * du)
            pv = v0 + r * dv + rng.uniform(-0.34 * dv, 0.34 * dv)
            pu = min(u1 - 0.8, max(u0 + 0.8, pu))
            pv = min(v1 - 0.8, max(v0 + 0.8, pv))
            raw_pts.append((pu, pv))
            # Interstitial smaller Weaire-Phelan dodecahedral bubble cell at ~38% of junctions
            if c < nu and r < nv and rng.random() < 0.38:
                mu = min(u1 - 1.0, max(u0 + 1.0, pu + 0.48 * du + rng.uniform(-1.1, 1.1)))
                mv = min(v1 - 1.0, max(v0 + 1.0, pv + 0.48 * dv + rng.uniform(-1.0, 1.0)))
                raw_pts.append((mu, mv))

    # 1 pass of partial Lloyd relaxation (0.36 blend) for organic soap-foam equilibrium angles
    vor1 = shapely.voronoi_polygons(MultiPoint(raw_pts), extend_to=env)
    relaxed = []
    for part in shapely.get_parts(vor1):
        cp = part.intersection(env)
        if not cp.is_empty and cp.area > 0.6:
            ct = cp.centroid
            relaxed.append((ct.x, ct.y))
    relaxed.sort(key=lambda xy: (round(xy[0], 3), round(xy[1], 3)))
    # Gently blend relaxed centroids with small deterministic perturbation
    final_seeds = [
        (
            min(u1 - 0.7, max(u0 + 0.7, sx + rng.uniform(-0.55, 0.55))),
            min(v1 - 0.7, max(v0 + 0.7, sy + rng.uniform(-0.50, 0.50))),
        )
        for sx, sy in relaxed
    ]

    vor2 = shapely.voronoi_polygons(MultiPoint(final_seeds), extend_to=env)
    cells = []
    for part in shapely.get_parts(vor2):
        cp = part.intersection(env).simplify(0.14, preserve_topology=True)
        for sub in shapely.get_parts(cp):
            if isinstance(sub, Polygon) and sub.area > 0.8:
                cells.append(sub)
    cells.sort(key=lambda poly: (round(poly.centroid.x, 2), round(poly.centroid.y, 2)))

    rib_verts, rib_faces = [], []
    etfe_v = [[] for _ in range(4)]
    etfe_f = [[] for _ in range(4)]
    etfe_sm = [[] for _ in range(4)]

    for cell in cells:
        cx, cy = cell.centroid.x, cell.centroid.y
        if exclude_rect is not None:
            ex0, ex1, ev0, ev1 = exclude_rect
            if ex0 < cx < ex1 and ev0 < cy < ev1:
                continue

        # Ensure CCW ring in (u, v) plane
        ring = list(cell.exterior.coords)[:-1]
        if len(ring) < 3:
            continue
        area2 = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(ring, ring[1:] + ring[:1]))
        if area2 < 0.0:
            ring.reverse()
        k = len(ring)

        # Pillow inflation height proportional to cell size (0.28 m .. 0.56 m outward in -Y)
        eq_r = math.sqrt(cell.area / math.pi)
        puff = min(0.56, max(0.26, 0.52 * (eq_r / 4.2)))

        # Build perimeter space-frame steel channel rib (ring t=1.00 at y=0 -> ring t=0.945 at y=-0.035)
        r0_pts = [(u, 0.0, v) for u, v in ring]
        r1_pts = [(cx + (u - cx) * 0.942, -0.035, cy + (v - cy) * 0.942) for u, v in ring]
        rb = len(rib_verts)
        rib_verts.extend(r0_pts)
        rib_verts.extend(r1_pts)
        for i in range(k):
            j = (i + 1) % k
            # CCW from -Y: outer i -> outer j -> inner j -> inner i
            rib_faces.append((rb + i, rb + j, rb + k + j, rb + k + i))

        # Build 3-ring smooth-shaded puffed ETFE pillow dome (r1 -> r2 -> r3 -> apex)
        tint = rng.randrange(4)
        vb = len(etfe_v[tint])
        r2_pts = [(cx + (u - cx) * 0.70, -0.52 * puff, cy + (v - cy) * 0.70) for u, v in ring]
        r3_pts = [(cx + (u - cx) * 0.36, -0.87 * puff, cy + (v - cy) * 0.36) for u, v in ring]
        apex_pt = (cx, -puff, cy)

        etfe_v[tint].extend(r1_pts)
        etfe_v[tint].extend(r2_pts)
        etfe_v[tint].extend(r3_pts)
        etfe_v[tint].append(apex_pt)
        apex_idx = vb + 3 * k

        for i in range(k):
            j = (i + 1) % k
            etfe_f[tint].append((vb + i, vb + j, vb + k + j, vb + k + i))
            etfe_sm[tint].append(True)
            etfe_f[tint].append((vb + k + i, vb + k + j, vb + 2 * k + j, vb + 2 * k + i))
            etfe_sm[tint].append(True)
            etfe_f[tint].append((vb + 2 * k + i, vb + 2 * k + j, apex_idx))
            etfe_sm[tint].append(True)

    if rib_faces:
        scope.mesh(rib_verts, rib_faces, p["etfe_rib"], smooth=False)
    for tint in range(4):
        if etfe_f[tint]:
            scope.mesh(etfe_v[tint], etfe_f[tint], p["etfe"][tint], smooth=etfe_sm[tint])

    # Perimeter steel space-frame edge channel trim
    scope.box((0.5 * (u0 + u1), -0.04, v0 + 0.09), (span_u + 0.2, 0.12, 0.18), p["etfe_rib"])
    scope.box((0.5 * (u0 + u1), -0.04, v1 - 0.09), (span_u + 0.2, 0.12, 0.18), p["etfe_rib"])
    for eu in (u0 + 0.09, u1 - 0.09):
        scope.box((eu, -0.04, 0.5 * (v0 + v1)), (0.18, 0.12, span_v), p["etfe_rib"])


def _build_water_cube(root, p):
    """3. National Aquatics Center 'Water Cube' (国家游泳中心“水立方”): Voronoi ETFE + Sky-Blue Portal."""
    x0, x1 = 110.0, 232.0   # 122 m modeled E-W depth
    y0, y1 = -132.0, 17.8   # 149.8 m East facade ending at NE corner y=+17.8 right above East 1 Gate cantilever!
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)  # (171.0, -57.1)
    w_x, l_y = x1 - x0, y1 - y0
    z_plinth_top = 0.92
    z_etfe0 = 1.45
    z_etfe1 = 31.20

    # Pale architectural concrete plinth, dry moat kerb & recessed louvered ventilation clerestory band
    # Leave threshold break at East 1 Gate portal (y in [-14.8, +16.0] on East side)
    # Solid base and ETFE backing stop behind the entrance glazing.
    for ya,yb,right in ((y0-1.5,-14.8,233.5),(-14.8,15.5,228.),(15.5,y1+1.5,233.5)):
        root.box(((108.5+right)/2,(ya+yb)/2,.535),(right-108.5,yb-ya,.77),p["wc_plinth"])
    for my0, my1 in ((y0 - 1.5, -14.8), (15.5, y1 + 1.5)):
        ym, yl = 0.5 * (my0 + my1), my1 - my0
        root.box((x1 + 1.35, ym, Z0 + 0.42), (0.52, yl, 0.84), p["wc_plinth"])
        root.box((x1 + 1.35, ym, Z0 + 0.84), (0.68, yl + 0.1, 0.12), p["pangu_trim"])
    # Recessed dark vertical-louver clerestory band (Z = +0.92 .. +1.45 m)
    for lo,hi,right in ((y0,-14.8,231.95),(-14.8,15.5,228.),(15.5,y1,231.95)):
        root.box(((110.+right)/2,(lo+hi)/2,1.185),(right-110.,hi-lo,.53),p["wc_louver"])
    for ly in range(-130, 17, 2):
        if -15 <= ly <= 16:
            continue
        root.box((x1 - 0.02, float(ly), 1.18), (0.14, 0.12, 0.50), p["wc_plinth"])

    # Main space-frame backing core (Z = +1.45 .. +31.20 m) + subtle stepped southern roof skylight ridge
    etfe_h = z_etfe1 - z_etfe0
    root.box((cx,cy,(4.1+z_etfe1)/2),(w_x-.12,l_y-.12,z_etfe1-4.1),p["etfe_backing"])
    for lo,hi,right in ((y0,-14.8,231.94),(-14.8,15.5,228.),(15.5,y1,231.94)):
        root.box(((110.+right)/2,(lo+hi)/2,2.775),(right-110.,hi-lo,2.65),p["etfe_backing"])
    root.box((x1 - 14.0, -58.0, z_etfe1 + 0.42), (26.5, 84.0, 0.84), p["etfe"][1])

    # --- Signature C: Genuine 3D Voronoi / Weaire-Phelan Puffed ETFE Bubble Pillows ---
    # 1) Full 149.8 m x 29.75 m East Facade (x = +232.0, cy = -57.1 -> local u = y - cy)
    east_s = root.child((x1, cy, 0.0), 0.5 * math.pi)
    _voronoi_etfe_wall(
        east_s,
        -0.5 * l_y + 0.15,
        0.5 * l_y - 0.15,
        z_etfe0,
        z_etfe1,
        p,
        seed=4301,
        exclude_rect=(-14.5 - cy, 14.8 - cy, 1.4, 4.9),  # Exclude behind East 1 Gate lobby recess
    )

    # 2) Visible 42 m of North (y = +17.8) & South (y = -132.0) return walls + West Beichen-facing facade
    north_s = root.child((x1 - 21.0, y1, 0.0), math.pi)
    _voronoi_etfe_wall(north_s, -20.85, 20.85, z_etfe0, z_etfe1, p, seed=4302)
    south_s = root.child((x1 - 21.0, y0, 0.0), 0.0)
    _voronoi_etfe_wall(south_s, -20.85, 20.85, z_etfe0, z_etfe1, p, seed=4303)
    west_s = root.child((x0, cy, 0.0), -0.5 * math.pi)
    _voronoi_etfe_wall(west_s, -0.5 * l_y + 0.2, 0.5 * l_y - 0.2, z_etfe0, z_etfe1, p, seed=4304)

    # 3) Puffed rooftop cushion rim rows visible at shallow grazing angles
    for k in range(16):
        ry = y0 + 4.8 + k * 9.3
        root.box((x1 - 4.2, ry, z_etfe1 + 0.16), (7.8, 8.8, 0.32), p["etfe"][k % 4])

    # --- Signature D: Asymmetric Sky-Blue Cantilevered East 1 Gate Portal Frame (OLY_03_WaterCube center!) ---
    # Projecting eastward from x = +232.0 out to x = +237.2; asymmetric right (+Y) cantilever y in [-14.5, +19.5]!
    px0, px1 = 231.8, 237.2
    pcx, pw_x = 0.5 * (px0 + px1), px1 - px0  # (234.5, 5.4 m)
    # Pale granite entrance threshold apron (strictly x <= +237.4 < +237.5!)
    root.box((234.6, 0.5, Z0 + 0.04), (5.5, 31.5, 0.08), p["pangu_trim"])

    # Left vertical sky-blue portal pier (y in [-14.5, -12.6], Z = +0.15 .. +5.45 m)
    root.box((pcx, -13.55, Z0 + 2.65), (pw_x, 1.90, 5.30), p["portal_blue"])
    # Wide horizontal cantilevered sky-blue fascia beam (y in [-14.5, +19.5], Z = +4.18 .. +5.45 m)
    beam_cy, beam_ly = 2.50, 34.0
    root.box((pcx, beam_cy, 4.815), (pw_x, beam_ly, 1.27), p["portal_blue"])
    # Soft pale ice-cyan center gradient inset panel on front fascia (matching OLY_03_WaterCube!)
    portal_front = root.child((px1 + 0.02, 0.0, 0.0), 0.5 * math.pi)
    _quad_face(portal_front, 1.2, 0.0, 4.24, 19.5, 1.15, p["portal_cyan"])
    # Circular emblem & centered title "国家游泳中心 · WATER CUBE" facing +X
    portal_front.cylinder((0.2, 0.0, 4.98), (0.2, -0.06, 4.98), 0.28, p["sign_white"], segments=14)
    portal_front.text_3d(
        "国家游泳中心 · WATER CUBE",
        (0.2, -0.03, 4.52),
        0.38,
        p["sign_navy"],
        max_width=14.5,
        depth=0.05,
    )

    # Crisp white soffit ceiling (Z = +4.08 .. +4.18 m) & intermediate white structural pier (y = +6.8)
    root.box((pcx - 0.1, 3.3, 4.13), (pw_x - 0.25, 31.6, 0.10), p["portal_soffit"])
    root.box((234.8, 6.8, Z0 + 1.98), (1.35, 1.25, 3.96), p["portal_soffit"])
    root.box((235.50, 6.8, 2.55), (0.06, 0.36, 0.52), p["etfe_rib"])

    # Recessed dark glazed turnstile vestibule (y in [-12.5, +6.2]) & dark teal glass lobby wing (y in [+7.4, +14.8])
    root.box((228.28, 1.2, Z0 + 2.05), (.64, 28.0, 4.10), p["attic_dark"])
    root.box((230.1,1.2,.141),(4.3,28.,.043),p["wc_plinth"])
    for y in (-10.4,-7.3,-4.2,-1.1,2.,5.1):
        root.box((230.,y,1.12),(1.35,.27,1.89),p["silver_mullion"])
        root.box((230.,y,3.91),(2.,.1,.08),p["portico_warm"])
    vest_s = root.child((232.79, 0.0, 0.0), 0.5 * math.pi)
    _quad_face(vest_s, -3.15, 0.0, Z0 + 0.10, 18.4, 3.85, p["clear_glass"])
    for dy in (-10.5, -7.4, -4.3, -1.2, 1.9, 5.0):
        vest_s.box((dy, -0.06, Z0 + 1.95), (0.10, 0.14, 3.85), p["etfe_rib"])
    vest_s.box((-3.15, -0.08, 2.45), (18.4, 0.16, 0.28), p["portal_blue"])
    _quad_face(vest_s, 11.1, -0.25, Z0 + 0.10, 7.4, 3.85, p["wc_lobby_glass"])
    # South/North side glass returns of lobby under canopy
    root.box((233.4, 14.8, Z0 + 1.98), (3.1, 0.24, 3.96), p["wc_lobby_glass"])

    # Neat white stainless crowd-control queue guardrails under portal canopy (x in [+233.2, +236.8])
    for qy in (-11.8, -8.6, -5.4, -2.2, 1.0, 4.2):
        root.beam((233.0, qy, 1.02), (236.8, qy, 1.02), 0.05, 0.05, p["rail_white"])
        root.beam((233.0, qy, 0.56), (236.8, qy, 0.56), 0.04, 0.04, p["rail_white"])
        for qx in (233.0, 234.9, 236.8):
            root.cylinder((qx, qy, Z0), (qx, qy, 1.05), 0.035, p["rail_white"], segments=6)


def _build_distant_eastern_skyline(root, p):
    """Distant apartment silhouettes visible beyond Water Cube's NE corner + blue ticket pavilion."""
    blocks = (
        (132.0, 148.0, 74.0, 96.0, 26.0, "dist_beige"),
        (156.0, 172.0, 82.0, 106.0, 30.0, "dist_grey"),
        (182.0, 198.0, 78.0, 104.0, 24.0, "dist_beige"),
        (329.0, 341.5, 46.0, 62.0, 22.0, "dist_beige"),
        (331.0, 343.0, 66.0, 84.0, 26.0, "dist_grey"),
    )
    for x0, x1, y0, y1, h, bkey in blocks:
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        w, l = x1 - x0, y1 - y0
        root.box((cx, cy, Z0 + 0.5 * h), (w, l, h), p[bkey])
        root.box((cx, cy, Z0 + h + 0.20), (w + 0.4, l + 0.4, 0.40), p["wc_plinth"])
        es = root.child((x1, cy, 0.0), 0.5 * math.pi)
        for f in range(1, int(h // 3.2)):
            _quad_face(es, 0.0, -0.04, Z0 + f * 3.1, l - 2.2, 1.45, p["slot_glass"])

    # Blue-and-white visitor service pavilion beside the NE Water Cube grove (visible right of portal in OLY_03_WaterCube!)
    root.box((229.0, 31.5, Z0 + 1.55), (5.2, 7.6, 3.10), p["portal_soffit"])
    root.box((229.0, 31.5, Z0 + 3.26), (5.6, 8.0, 0.36), p["portal_blue"])


def build_blocks(ir, root):
    """Assemble Pangu Plaza, Olympic Boulevard monoliths/stadium, and Water Cube for BJ03 B04 oly."""
    p = _palette(ir)
    _build_parcel_grounds(root, p)
    _build_pangu_plaza(root, p)
    _build_east_olympic_boulevard_blocks(root, p)
    _build_water_cube(root, p)
    _build_distant_eastern_skyline(root, p)


build = build_blocks
