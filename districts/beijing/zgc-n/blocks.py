"""North 4th Ring West Rd at Zhongguancun Bridge No. 1 (zgc-n) urban blocks.

Clean-room procedural DistrictIR architecture in local metric ENU coordinates:
  +X = East (m), +Y = North (m), +Z = Up (m, motor road datum = 0.0 m, sidewalk = +0.15 m).

South skyline (ZGC_01_facade & ZGC_01_axis right):
  - Ideal International Plaza (理想国际大厦, 19F, 75.5 m) at SW corner of T-junction
    with stepped double-shaft corners, recessed EV showroom colonnade, white corner
    emblem plaques, forecourt electrical distribution cabinet, ramp canopy, and 11F white annex.
  - 12F Cylindrical Curved Glass Drum Tower (圆弧玻璃转角大厦, 46.5 m) with open circular
    rooftop steel pergola ring at SE corner of T-junction.
  - 17F SPIC Dark Bronze Curtain-Wall Tower (国家电投大厦, 66.5 m) with vertical NW corner sign.
  - 18F White L-Frame Modern Glass Innovation Tower (70.0 m) with vertical dark-glass slots.
  - 23F Tall Silver Vertical-Fin Skyscraper (89.0 m) over 4F dark podium band.
  - Distant east & second-row south mid-rise tech park blocks closing horizon gaps.

North streetscape (ZGC_01_axis left, y > +54 m):
  - Row of 6F cream-white residential apartment slabs with bright terracotta-red hipped
    roofs and white gable dormers behind a compound fence and winter evergreen hedge.
  - Classical Chinese double-eave pagoda-crowned stone high-rise backdrop.
"""

from __future__ import annotations

import math
from random import Random
from beijing_assets.storefront import display


def _palette(ir):
    def m(name, color, kind="plain", rough=0.58, metal=0.0, emit=0.0):
        return ir.mat("ZGCN_B_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        # Ground & sitework
        "plaza": m("plaza_granite", "#8c8b86", "stone", 0.76),
        "plaza_dark": m("plaza_border", "#6b6c68", "stone", 0.74),
        "service_road": m("service_asphalt", "#43464a", "asphalt", 0.84),
        "curb_stone": m("curb_stone", "#9c9b95", "stone", 0.70),
        "hedge": m("winter_hedge", "#435239", "leaf", 0.82),
        "hedge_ochre": m("winter_shrub", "#7b6a4a", "leaf", 0.84),
        "bark": m("winter_bark", "#564b40", "stone", 0.85),
        # Structural metals & mullions
        "silver_bright": m("silver_pilaster", "#bcc4ca", "metal", 0.27, 0.72),
        "silver_fin": m("silver_fin", "#c8d0d7", "metal", 0.25, 0.76),
        "silver_mullion": m("silver_mullion", "#9da5ac", "metal", 0.34, 0.64),
        "charcoal_metal": m("charcoal_metal", "#2e3338", "metal", 0.42, 0.48),
        "spic_bronze": m("spic_bronze", "#383d44", "metal", 0.38, 0.56),
        "dark_frame": m("dark_frame", "#292f36", "metal", 0.44, 0.46),
        "steel_ring": m("pergola_steel", "#b2bac0", "metal", 0.31, 0.68),
        "cab_grey": m("cabinet_grey", "#c4c9cc", "metal", 0.44, 0.34),
        "cab_cap": m("cabinet_cap", "#9fa6ab", "metal", 0.38, 0.46),
        "blue_fascia": m("blue_fascia", "#2d4769", "metal", 0.39, 0.28),
        # Architectural stones, plasters & tiles
        "dark_granite": m("dark_granite", "#2c3136", "stone", 0.60),
        "podium_navy": m("podium_navy", "#25313d", "facade_glass", 0.14, 0.42),
        "spandrel_dark": m("spandrel_dark", "#323c45", "metal", 0.37, 0.42),
        "spandrel_blue": m("spandrel_blue", "#394c5c", "metal", 0.36, 0.40),
        "white_lframe": m("white_lframe", "#d8dad6", "stone", 0.54),
        "annex_white": m("annex_white", "#d5d4cf", "stone", 0.64),
        "warm_stone": m("warm_stone", "#c7c1b3", "stone", 0.66),
        "grey_stone": m("grey_stone", "#83878a", "stone", 0.68),
        "concrete": m("roof_concrete", "#949590", "concrete", 0.78),
        "res_cream": m("res_cream", "#dedad0", "concrete", 0.73),
        "res_trim": m("res_trim", "#ece9e1", "concrete", 0.64),
        "res_ochre": m("res_ochre", "#c29c78", "concrete", 0.72),
        "red_roof": m("terracotta_roof", "#b54038", "stone", 0.60),
        "red_ridge": m("terracotta_ridge", "#c84d44", "stone", 0.56),
        "pagoda_stone": m("pagoda_stone", "#c9c3b5", "stone", 0.64),
        "pagoda_trim": m("pagoda_trim", "#b3ac9d", "stone", 0.68),
        "pagoda_tile": m("pagoda_tile", "#4d5359", "stone", 0.56),
        "pagoda_soffit": m("pagoda_soffit", "#31353a", "stone", 0.72),
        # Clear glass, interior depth & blinds
        "clear_glass": m("showroom_glass", "#9bb7c4", "glass", 0.07, 0.05),
        "interior_dark": m("interior_dark", "#1d232a", "plain", 0.82),
        "interior_lit": m("interior_lit", "#d8ceb8", "plain", 0.55, 0.0, 0.20),
        "slab_strip": m("floor_slab_strip", "#848d94", "concrete", 0.68),
        "blind": m("roller_blind", "#a3a6a4", "plain", 0.76),
        "win_dark": m("punched_window", "#33424d", "facade_glass", 0.13, 0.35),
        # Signage & emblems
        "sign_red": m("sign_red", "#be282a", "paint", 0.27, 0.08, 0.10),
        "sign_white": m("sign_white", "#f1f3f5", "paint", 0.24, 0.06, 0.14),
        "sign_green": m("sign_green", "#2b8454", "paint", 0.30, 0.08, 0.06),
        "warn_yellow": m("warn_yellow", "#deb12a", "paint", 0.34, 0.05),
    }

    glass_sets = {
        "ideal": ("#4d6272", "#587082", "#455866", "#627b8d"),
        "drum": ("#566a75", "#607581", "#4d606b", "#687e8a"),
        "spic": ("#3c4f5c", "#455a68", "#334450", "#4d6372"),
        "sky": ("#5b778e", "#66849c", "#4f6b82", "#708fa8"),
        "fin": ("#4c6b86", "#567794", "#425f78", "#6183a0"),
    }
    for key, tones in glass_sets.items():
        p[key] = [
            m(f"{key}_glass_{i}", col, "facade_glass", 0.078 + 0.018 * i, 0.42)
            for i, col in enumerate(tones)
        ]
    return p


def _quad_face(scope, x, y, z, w, h, mat):
    """Vertical quad in local XZ plane at Y=y facing -Y (CCW from -Y)."""
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _hipped_roof(scope, cx, cy, z0, w, d, height, roof_mat, soffit_mat=None, ridge_mat=None):
    """Outward-normal 3D hipped roof centered at (cx, cy) spanning [z0, z0+height]."""
    hx, hy = 0.5 * w, 0.5 * d
    rx = max(0.05, hx - hy * 0.85) if hx >= hy else 0.05
    ry = 0.05 if hx >= hy else max(0.05, hy - hx * 0.85)
    z1 = z0 + height
    if hx >= hy:
        verts = [
            (cx - hx, cy - hy, z0),
            (cx + hx, cy - hy, z0),
            (cx + hx, cy + hy, z0),
            (cx - hx, cy + hy, z0),
            (cx - rx, cy, z1),
            (cx + rx, cy, z1),
        ]
        faces = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]
    else:
        verts = [
            (cx - hx, cy - hy, z0),
            (cx + hx, cy - hy, z0),
            (cx + hx, cy + hy, z0),
            (cx - hx, cy + hy, z0),
            (cx, cy - ry, z1),
            (cx, cy + ry, z1),
        ]
        faces = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]
    scope.mesh(verts, faces, roof_mat)
    if soffit_mat is not None:
        scope.mesh(verts[:4], [(3, 2, 1, 0)], soffit_mat)
    if ridge_mat is not None and hx >= hy and rx > 0.25:
        scope.box((cx, cy, z1 + 0.06), (2.0 * rx + 0.16, 0.24, 0.14), ridge_mat)


def _frustum_eave(scope, cx, cy, z0, z1, w0, d0, w1, d1, tile_mat, soffit_mat=None):
    """Truncated hipped skirt eave tapering from (w0, d0) at z0 to (w1, d1) at z1."""
    hx0, hy0 = 0.5 * w0, 0.5 * d0
    hx1, hy1 = 0.5 * w1, 0.5 * d1
    verts = [
        (cx - hx0, cy - hy0, z0),
        (cx + hx0, cy - hy0, z0),
        (cx + hx0, cy + hy0, z0),
        (cx - hx0, cy + hy0, z0),
        (cx - hx1, cy - hy1, z1),
        (cx + hx1, cy - hy1, z1),
        (cx + hx1, cy + hy1, z1),
        (cx - hx1, cy + hy1, z1),
    ]
    scope.mesh(verts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], tile_mat)
    if soffit_mat is not None:
        scope.mesh(verts[:4], [(3, 2, 1, 0)], soffit_mat)


def _build_parcel_grounds(root, p):
    """Ground parcel slabs outside the EW road [-28,+53] and South side street [-47.5,-22.5]."""
    # SW parcel ground: x in [-98.8, -47.55], y in [-137.8, -28.04]
    root.box((-73.175, -82.92, -0.05), (51.25, 109.76, 0.40), p["plaza"])
    # Subtle dark under-lip sealing any sub-centimeter gap at road boundary
    root.box((-73.0, -28.15, -0.14), (51.0, 0.60, 0.24), p["plaza_dark"])
    root.box((-47.70, -82.9, -0.14), (0.60, 109.5, 0.24), p["plaza_dark"])
    # Service lane between Ideal Plaza (y=-88) and 11F white annex (y=-94)
    root.box((-73.2, -91.0, 0.156), (50.8, 4.6, 0.02), p["service_road"])

    # SE parcel ground: x in [-22.45, +284.4], y in [-137.8, -28.04]
    for lo,hi in ((-22.45,208.),(238.,284.4)):
        root.box(((lo+hi)*.5,-82.92,-.05),(hi-lo,109.76,.4),p["plaza"])
    root.box((130.9, -28.15, -0.14), (306.5, 0.60, 0.24), p["plaza_dark"])
    root.box((-22.30, -82.9, -0.14), (0.60, 109.5, 0.24), p["plaza_dark"])
    # Internal east-west tech park campus lane & north-south court connectors
    root.box((93., -92.5, 0.156), (228., 5.4, 0.02), p["service_road"])
    for cx in (13.8, 65.0, 134.0, 196.5):
        root.box((cx, -62.0, 0.156), (6.2, 56.0, 0.02), p["service_road"])
    # Landscaped evergreen planting beds along south building forecourts
    for x0, x1 in ((-19.5, 10.0), (20.0, 56.0), (74.0, 124.0), (144.0, 186.0), (242.0, 270.0)):
        cx, w = 0.5 * (x0 + x1), x1 - x0
        root.box((cx, -29.35, 0.26), (w, 1.75, 0.22), p["curb_stone"])
        root.box((cx, -29.35, 0.62), (w - 0.28, 1.42, 0.62), p["hedge"])

    # North parcel ground: x in [-98.8, +284.4], y in [+53.04, +125.4]
    root.box((92.8, 89.22, -0.05), (383.2, 72.36, 0.40), p["plaza"])
    root.box((92.8, 53.15, -0.14), (383.0, 0.60, 0.24), p["plaza_dark"])
    root.box((92.0, 77.5, 0.156), (376.0, 5.5, 0.02), p["service_road"])

    # North residential compound perimeter wall, iron fence & winter hedge (y ~ +54.2..+56.5)
    root.box((88.0, 54.05, 0.36), (368.0, 0.42, 0.42), p["curb_stone"])
    root.box((88.0, 54.85, 0.78), (366.0, 1.15, 1.25), p["hedge"])
    for px in range(-92, 272, 8):
        root.box((float(px), 54.05, 0.98), (0.44, 0.48, 1.66), p["res_cream"])
        if px + 8 <= 272:
            root.box((px + 4.0, 54.05, 1.48), (7.56, 0.08, 0.07), p["dark_frame"])
            root.box((px + 4.0, 54.05, 0.72), (7.56, 0.08, 0.07), p["dark_frame"])
    # Winter courtyard shrubs / golden-ochre winter foliage accents in front of apartments
    rng = Random(401)
    for sx in range(-84, 224, 9):
        yy = 56.1 + rng.uniform(-0.45, 0.55)
        th = rng.uniform(2.8, 4.4)
        root.cylinder((sx, yy, 0.15), (sx + rng.uniform(-0.2, 0.2), yy, 0.15 + th * 0.52), 0.13, p["bark"], segments=6)
        for b in (-0.65, 0.0, 0.65):
            root.beam(
                (sx, yy, 0.15 + th * 0.42),
                (sx + b * 1.35, yy + rng.uniform(-0.7, 0.7), 0.15 + th),
                0.08,
                0.08,
                p["bark"],
            )
        root.box(
            (sx, yy, 0.15 + th * 0.76),
            (2.3 + rng.uniform(-0.3, 0.5), 1.9, 1.35),
            p["hedge_ochre" if sx % 18 == 0 else "hedge"],
            local_yaw=rng.uniform(-0.4, 0.4),
        )


def _white_emblem(scope, x, y, z, mat):
    """Clean geometric EV showroom emblem (curved top arc + split lower chevron) facing -Y."""
    scope.beam((x - 0.34, y, z + 0.26), (x, y, z + 0.42), 0.09, 0.08, mat)
    scope.beam((x, y, z + 0.42), (x + 0.34, y, z + 0.26), 0.09, 0.08, mat)
    scope.beam((x - 0.36, y, z - 0.30), (x - 0.07, y, z + 0.05), 0.10, 0.08, mat)
    scope.beam((x + 0.36, y, z - 0.30), (x + 0.07, y, z + 0.05), 0.10, 0.08, mat)


def _curtain_bay_strip(scope, u0, u1, z_base, floors, f_h, p, glass_key, rng, *, fine=True, vert_dominant=False):
    """Populate a curtain-wall segment [u0, u1] facing -Y in `scope` with depth, mullions & spandrels."""
    span = u1 - u0
    if span < 0.6:
        return
    n_bays = max(1, round(span / (1.80 if fine else 2.85)))
    pitch = span / n_bays
    total_h = floors * f_h
    spandrel_h = 0.64 if vert_dominant else 0.94
    pane_h = f_h - spandrel_h

    for j in range(n_bays + 1):
        uj = u0 + j * pitch
        if fine or j in (0, n_bays):
            mw = 0.095 if vert_dominant else 0.075
            md = 0.19 if vert_dominant else 0.14
            scope.box((uj, -0.5 * md, z_base + 0.5 * total_h), (mw, md, total_h), p["silver_mullion"])

    for j in range(n_bays):
        uc = u0 + (j + 0.5) * pitch
        pw = pitch - 0.08
        tint = rng.randrange(4)
        for f in range(floors):
            if rng.random() < 0.22:
                tint = rng.randrange(4)
            zf = z_base + f * f_h
            # Spandrel band + interior concrete floor-slab edge strip
            scope.box((uc, -0.035, zf + 0.5 * spandrel_h), (pw, 0.07, spandrel_h - 0.04), p["spandrel_dark"])
            scope.box((uc, -0.055, zf + 0.5 * spandrel_h), (pw, 0.05, 0.20), p["slab_strip"])
            pz0 = zf + spandrel_h
            # Selective transparent bays with recessed room & roller blind drop for true physical depth
            if fine and rng.random() < 0.13:
                _quad_face(scope, uc, -0.03, pz0, pw, pane_h, p["clear_glass"])
                scope.box((uc, 0.24, pz0 + 0.5 * pane_h), (pw - 0.04, 0.06, pane_h - 0.04), p["interior_dark"])
                drop = pane_h * rng.uniform(0.24, 0.62)
                _quad_face(scope, uc, 0.14, pz0 + pane_h - drop, pw - 0.08, drop, p["blind"])
            else:
                _quad_face(scope, uc, -0.025, pz0, pw, pane_h, p[glass_key][tint])

    for f in range(floors + 1):
        zf = z_base + f * f_h
        if not vert_dominant:
            scope.box((0.5 * (u0 + u1), -0.075, zf + 0.06), (span, 0.15, 0.11), p["silver_mullion"])
            if f < floors:
                scope.box((0.5 * (u0 + u1), -0.065, zf + spandrel_h - 0.05), (span, 0.13, 0.09), p["charcoal_metal"])
        else:
            scope.box((0.5 * (u0 + u1), -0.05, zf + 0.04), (span, 0.10, 0.08), p["charcoal_metal"])


def _build_ideal_plaza(root, p):
    """1. Ideal International Plaza (理想国际大厦): x in [-96.5,-50.0], y in [-88.0,-34.0], 19F (~75.5 m)."""
    rng = Random(101)
    x0, x1 = -96.5, -50.0
    y0, y1 = -88.0, -34.0
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)  # (-73.25, -61.0)
    w, d = x1 - x0, y1 - y0  # 46.5 m x 54.0 m
    z_ground = 0.15
    podium_h = 5.45  # Ground showroom colonnade Z = 0.15..5.60 m
    z_tower0 = z_ground + podium_h  # 5.60 m
    upper_floors = 18
    f_h = 3.88
    tower_h = upper_floors * f_h  # 69.84 m -> Z_top = 75.44 m
    z_top = z_tower0 + tower_h

    # Orthogonal 2-step corner polygon matching Ideal International Plaza's stepped vertical shafts
    sx, sy = 2.8, 2.6  # 2 steps = 5.6 m x 5.2 m corner articulation
    plan = [
        (x0 + 2 * sx, y0),
        (x1 - 2 * sx, y0),
        (x1 - 2 * sx, y0 + sy),
        (x1 - sx, y0 + sy),
        (x1 - sx, y0 + 2 * sy),
        (x1, y0 + 2 * sy),
        (x1, y1 - 2 * sy),
        (x1 - sx, y1 - 2 * sy),
        (x1 - sx, y1 - sy),
        (x1 - 2 * sx, y1 - sy),
        (x1 - 2 * sx, y1),
        (x0 + 2 * sx, y1),
        (x0 + 2 * sx, y1 - sy),
        (x0 + sx, y1 - sy),
        (x0 + sx, y1 - 2 * sy),
        (x0, y1 - 2 * sy),
        (x0, y0 + 2 * sy),
        (x0 + sx, y0 + 2 * sy),
        (x0 + sx, y0 + sy),
        (x0 + 2 * sx, y0 + sy),
    ]

    # Recessed dark backing core for upper tower (inset 0.28 m so glass & mullions sit proud)
    core_plan = [(cx + (px - cx) * 0.986, cy + (py - cy) * 0.988) for px, py in plan]
    root.prism(core_plan, z_tower0, z_top, p["dark_granite"])

    # Ground-floor dark showroom core + warm lit showroom ceiling & clear-glass colonnade
    in_x0, in_x1 = x0 + 2.0, x1 - 2.0
    in_y0, in_y1 = y0 + 2.0, y1 - 2.0
    root.box((cx, cy, z_ground + 0.5 * podium_h), (w - 8.2, d - 8.2, podium_h), p["interior_dark"])
    # Warm showroom soffit glow behind clear glass along North & East frontages
    root.box((cx, y1 - 3.0, z_ground + 4.65), (w - 13.0, 2.2, 0.14), p["interior_lit"])
    root.box((x1 - 3.0, cy, z_ground + 4.65), (2.2, d - 13.0, 0.14), p["interior_lit"])
    # Clear showroom glass planes (recessed 1.65 m behind outer colonnade face)
    north_show = root.child((cx, y1 - 1.65, z_ground), math.pi)
    _quad_face(north_show, 0.0, 0.0, 0.25, w - 12.2, 4.75, p["clear_glass"])
    for mx in range(-16, 17, 3):
        north_show.box((float(mx), -0.04, 2.62), (0.07, 0.12, 4.78), p["charcoal_metal"])
    east_show = root.child((x1 - 1.65, cy, z_ground), 0.5 * math.pi)
    _quad_face(east_show, 0.0, 0.0, 0.25, d - 11.4, 4.75, p["clear_glass"])
    for my in range(-19, 20, 3):
        east_show.box((float(my), -0.04, 2.62), (0.07, 0.12, 4.78), p["charcoal_metal"])
    # Recessed retail display bays only on the visible north and east
    # sides. Glass to core is 4.10 - 1.65 m on either elevation.
    for wall, stations in ((north_show, (-11.8, -5.9, 5.9, 11.8)),
                           (east_show, (-10., -3.3, 3.3, 10.))):
        for i,u in enumerate(stations):
            display(wall.child((u,.27,.02)),5.2,i+2,p["dark_frame"],p["interior_lit"],
                    p["slab_strip"],(p["silver_fin"],p["blue_fascia"],p["blind"]),clear_depth=2.18)
        wall.box((0., .68, 4.25), (28., .22, .085), p["interior_lit"])
        for u in (-2.1,0.,2.1):
            wall.box((u,-.06,1.68),(.083,.13,3.36),p["silver_mullion"])
        wall.box((0.,-.07,3.36),(4.31,.14,.074),p["silver_mullion"])
    # South & West ground podium cladding
    root.box((cx, y0 + 1.2, z_ground + 0.5 * podium_h), (w - 11.2, 2.4, podium_h), p["dark_granite"])
    root.box((x0 + 1.2, cy, z_ground + 0.5 * podium_h), (2.4, d - 10.4, podium_h), p["dark_granite"])

    # Dark charcoal-granite colonnade piers along North, East & stepped corners
    north_piers_x = [x0 + 2 * sx, -85.5, -79.4, -73.25, -67.1, -61.0, x1 - 2 * sx]
    for px in north_piers_x:
        root.box((px, y1 - 0.52, z_ground + 0.5 * podium_h), (0.98, 1.04, podium_h), p["charcoal_metal"])
    east_piers_y = [y0 + 2 * sy, -77.4, -70.8, -64.2, -57.6, -51.0, -44.6, y1 - 2 * sy]
    for py in east_piers_y:
        root.box((x1 - 0.52, py, z_ground + 0.5 * podium_h), (1.04, 0.98, podium_h), p["charcoal_metal"])
    # Stepped corner ground piers
    for px, py in (
        (x1 - sx, y1 - sy),
        (x1 - sx, y1 - 2 * sy),
        (x0 + sx, y1 - sy),
        (x1 - sx, y0 + sy),
    ):
        root.box((px, py, z_ground + 0.5 * podium_h), (0.96, 0.96, podium_h), p["charcoal_metal"])

    # Two crisp white geometric EV showroom emblem plaques on NE corner pillars
    ne_north_emblem = root.child((-55.6, y1 + 0.03, 4.25), math.pi)
    _white_emblem(ne_north_emblem, 0.0, 0.0, 0.0, p["sign_white"])
    ne_east_emblem = root.child((x1 + 0.03, -39.2, 4.25), 0.5 * math.pi)
    _white_emblem(ne_east_emblem, 0.0, 0.0, 0.0, p["sign_white"])

    # Projecting dark charcoal ground-floor canopy hood wrapping the perimeter
    canopy_plan = [(cx + (px - cx) * 1.018, cy + (py - cy) * 1.016) for px, py in plan]
    root.prism(canopy_plan, z_tower0 - 0.52, z_tower0 + 0.04, p["charcoal_metal"], cap_bottom=True, cap_top=True)

    # Upper curtain-wall facades on all 20 polygon edges + bright-silver corner pilasters
    n_pts = len(plan)
    for idx in range(n_pts):
        ax, ay = plan[idx]
        bx, by = plan[(idx + 1) % n_pts]
        dx, dy = bx - ax, by - ay
        seg_len = math.hypot(dx, dy)
        if seg_len < 0.5:
            continue
        # Outward normal for CCW polygon is (+dy, -dx)/seg_len; TransformScope front is -Y,
        # so yaw = atan2(dy, dx) aligns +X along edge (a -> b) and -Y with outward normal!
        yaw = math.atan2(dy, dx)
        edge_scope = root.child((ax, ay, 0.0), yaw)
        is_corner_step = seg_len < 6.0
        fine_face = (ay > y0 + 0.5) or (bx > x0 + 0.5)

        if seg_len > 30.0:
            # Main wide facade: flanking 5.4 m vertical corner shafts + horizontal-banded central field
            wing = 5.4
            _curtain_bay_strip(edge_scope, 0.0, wing, z_tower0, upper_floors, f_h, p, "ideal", rng, fine=fine_face, vert_dominant=True)
            _curtain_bay_strip(edge_scope, wing, seg_len - wing, z_tower0, upper_floors, f_h, p, "ideal", rng, fine=fine_face, vert_dominant=False)
            _curtain_bay_strip(edge_scope, seg_len - wing, seg_len, z_tower0, upper_floors, f_h, p, "ideal", rng, fine=fine_face, vert_dominant=True)
            # Thick bright-silver vertical pilasters framing the flanking shafts & central reveal
            for up in (0.24, wing, 0.5 * seg_len, seg_len - wing, seg_len - 0.24):
                pw = 0.34 if abs(up - 0.5 * seg_len) < 0.1 else 0.56
                edge_scope.box((up, -0.14, z_tower0 + 0.5 * tower_h), (pw, 0.28, tower_h), p["silver_bright"])
        else:
            # Stepped corner vertical glass shafts
            _curtain_bay_strip(edge_scope, 0.0, seg_len, z_tower0, upper_floors, f_h, p, "ideal", rng, fine=True, vert_dominant=True)
            edge_scope.box((0.20, -0.14, z_tower0 + 0.5 * tower_h), (0.44, 0.28, tower_h), p["silver_bright"])
            edge_scope.box((seg_len - 0.20, -0.14, z_tower0 + 0.5 * tower_h), (0.44, 0.28, tower_h), p["silver_bright"])

    # Crisp flat projecting roof cornice (Z = 75.44..75.92 m; x_min = -96.92 >= -99.0)
    cornice_plan = [(cx + (px - cx) * 1.018, cy + (py - cy) * 1.015) for px, py in plan]
    root.prism(cornice_plan, z_top, z_top + 0.46, p["silver_bright"], cap_bottom=True, cap_top=True)
    parapet_plan = [(cx + (px - cx) * 0.96, cy + (py - cy) * 0.96) for px, py in plan]
    root.prism(parapet_plan, z_top + 0.46, z_top + 1.10, p["charcoal_metal"])

    # Recessed mechanical penthouse (Z = 75.90..79.20 m)
    root.box((cx + 1.5, cy - 2.0, 77.55), (24.5, 27.0, 3.30), p["concrete"])
    root.box((cx + 1.5, cy - 2.0, 79.30), (25.1, 27.6, 0.22), p["silver_mullion"])
    for k in range(4):
        root.box((cx - 6.0 + k * 4.2, cy + 13.5, 77.35), (2.8, 1.8, 2.1), p["charcoal_metal"])

    # Red 3D rooftop characters "理想国际大厦" along upper North parapet (Z = 74.2 m)
    root.box((-73.25, y1 + 0.16, 74.22), (18.6, 0.16, 0.14), p["charcoal_metal"])
    root.box((-73.25, y1 + 0.16, 73.35), (18.6, 0.16, 0.12), p["charcoal_metal"])
    root.text_3d(
        "理想国际大厦",
        (-73.25, y1 + 0.34, 74.20),
        2.10,
        p["sign_red"],
        local_yaw=math.pi,
        max_width=17.8,
        depth=0.22,
    )

    # Forecourt clipped evergreen hedge & low security pavilion (strictly y <= -28.15)
    root.box((-63.5, -28.85, 0.28), (25.5, 1.10, 0.26), p["curb_stone"])
    root.box((-63.5, -28.85, 0.84), (25.1, 0.86, 1.05), p["hedge"])
    root.box((-49.0, -33.2, 0.84), (0.88, 9.2, 1.05), p["hedge"])
    # Small blue-fascia forecourt security/entry booth visible behind cabinet in ZGC_01_facade
    root.box((-61.4, -31.2, 1.55), (5.4, 2.8, 2.80), p["annex_white"])
    root.box((-61.4, -31.2, 3.08), (5.9, 3.3, 0.32), p["blue_fascia"])
    booth_front = root.child((-61.4, -29.78, 0.15), math.pi)
    _quad_face(booth_front, 0.0, 0.0, 0.85, 3.8, 1.65, p["win_dark"])

    # Light-grey outdoor electrical distribution cabinet (配电箱, 2.6 x 1.3 x 1.95 m) at (-54.5, -25.2, 0.15)
    cab = root.child((-54.5, -25.2, 0.15))
    cab.box((0.0, 0.0, 0.11), (2.76, 1.46, 0.22), p["concrete"])
    cab.box((0.0, 0.0, 1.08), (2.60, 1.30, 1.74), p["cab_grey"])
    cab.box((0.0, 0.0, 1.99), (2.74, 1.44, 0.10), p["cab_cap"])
    for side_yaw in (0.0, math.pi):
        door_s = cab.child((0.0, 0.655 if side_yaw > 1.0 else -0.655, 0.0), side_yaw)
        for dx in (-0.82, 0.0, 0.82):
            door_s.box((dx, -0.012, 1.10), (0.74, 0.024, 1.52), p["cab_cap"])
            door_s.box((dx, -0.026, 1.48), (0.48, 0.02, 0.24), p["charcoal_metal"])
        door_s.box((0.0, -0.03, 1.22), (0.18, 0.02, 0.16), p["warn_yellow"])

    # Low covered underground garage / pedestrian ramp canopy on far right (strictly y <= -28.08)
    ramp = root.child((-84.8, -30.2, 0.15))
    ramp.box((0.0, 0.0, 0.22), (14.6, 3.8, 0.44), p["plaza_dark"])
    # Sloped canopy roof rising gently westward + steel portal columns & clear glass side screens
    z_e, z_w = 2.45, 3.35
    ramp.beam((-7.1, -1.75, z_w), (7.1, -1.75, z_e), 0.22, 0.26, p["charcoal_metal"])
    ramp.beam((-7.1, 1.75, z_w), (7.1, 1.75, z_e), 0.22, 0.26, p["charcoal_metal"])
    ramp.mesh(
        [
            (-7.3, -1.95, z_w + 0.12),
            (7.3, -1.95, z_e + 0.12),
            (7.3, 1.95, z_e + 0.12),
            (-7.3, 1.95, z_w + 0.12),
        ],
        [(0, 1, 2, 3)],
        p["blue_fascia"],
    )
    for sx in (-6.5, -2.2, 2.2, 6.5):
        t = (sx + 7.1) / 14.2
        zt = z_w + t * (z_e - z_w)
        for sy in (-1.72, 1.72):
            ramp.box((sx, sy, 0.5 * zt), (0.16, 0.16, zt), p["charcoal_metal"])
    ramp_n = ramp.child((0.0, 1.74, 0.0), math.pi)
    _quad_face(ramp_n, 0.0, 0.0, 0.42, 13.2, 1.85, p["clear_glass"])


def _build_ideal_annex(root, p):
    """1B. 11F Stepped White/Light-Grey Office Annex behind Ideal Plaza: x in [-97,-54], y in [-134,-94]."""
    # Main white stone punched-window block (x in [-88.5, -54.0], y in [-134.0, -94.0], H = 42.0 m)
    z0 = 0.15
    floors = 11
    f_h = 3.78
    h_main = floors * f_h  # 41.58 m -> Z = 41.73 m
    cx_m, cy_m = -71.25, -114.0
    w_m, d_m = 34.5, 40.0
    root.box((cx_m, cy_m, z0 + 0.5 * h_main), (w_m, d_m, h_main), p["annex_white"])
    root.box((cx_m, cy_m, z0 + h_main + 0.22), (w_m + 0.48, d_m + 0.48, 0.44), p["res_trim"])
    root.box((cx_m + 2.0, cy_m - 2.0, z0 + h_main + 1.65), (14.0, 15.0, 2.5), p["annex_white"])

    # Punched dark square window grid on North, East, West & South faces
    faces = (
        (cx_m, -94.0, w_m, math.pi),
        (-54.0, cy_m, d_m, 0.5 * math.pi),
        (cx_m, -134.0, w_m, 0.0),
        (-88.5, cy_m, d_m, -0.5 * math.pi),
    )
    for fx, fy, span, yaw in faces:
        s = root.child((fx, fy, z0), yaw)
        nb = max(4, int(span // 3.8))
        step_u = (span - 3.2) / nb
        for j in range(nb):
            u = -0.5 * (span - 3.2) + (j + 0.5) * step_u
            for f in range(1, floors):
                zf = f * f_h + 0.95
                _quad_face(s, u, -0.04, zf, step_u * 0.60, 1.95, p["win_dark"])
                s.box((u, -0.08, zf - 0.06), (step_u * 0.66, 0.14, 0.12), p["grey_stone"])

    # Vertical glazed stairwell link + stepped 10F horizontal-ribbon west wing (x in [-97.0, -88.0])
    h_west = 10 * f_h  # 37.8 m
    root.box((-88.5, -113.5, z0 + 0.5 * (h_main + 1.2)), (2.6, 8.5, h_main + 1.2), p["spandrel_dark"])
    root.box((-92.75, -114.5, z0 + 0.5 * h_west), (8.5, 37.0, h_west), p["annex_white"])
    root.box((-92.75, -114.5, z0 + h_west + 0.20), (8.8, 37.3, 0.40), p["grey_stone"])
    for fy, yaw, span in ((-96.0, math.pi, 8.2), (-97.0, -0.5 * math.pi, 36.4)):
        fx = -92.75 if yaw > 1.0 else -97.0
        fy_use = -96.0 if yaw > 1.0 else -114.5
        ws = root.child((fx, fy_use, z0), yaw)
        for f in range(1, 10):
            _quad_face(ws, 0.0, -0.04, f * f_h + 1.05, span - 0.9, 1.85, p["win_dark"])


def _build_drum_tower(root, p):
    """2A. 12F Curved Cylindrical Glass Drum Tower: center=(-6,-56), R=15.5 m, H=46.5 m + pergola crown."""
    rng = Random(202)
    cx, cy = -6.0, -56.0
    radius = 15.5
    z0 = 0.15
    lobby_h = 4.40  # Z = 0.15..4.55 m
    z_up0 = z0 + lobby_h
    upper_floors = 11
    f_h = 3.80
    up_h = upper_floors * f_h  # 41.80 m -> Z_top = 46.35 m
    z_top = z_up0 + up_h
    n_seg = 24

    # Rectangular rear wing: x in [-20.5, +12.0], y in [-92.0, -56.0], H = 46.2 m
    rw_cx, rw_cy = -4.25, -74.0
    rw_w, rw_d = 32.5, 36.0
    root.box((rw_cx, rw_cy, z0 + 0.5 * (lobby_h + up_h)), (rw_w, rw_d, lobby_h + up_h), p["dark_granite"])
    for fx, fy, span, yaw in (
        (12.0, rw_cy, rw_d, 0.5 * math.pi),
        (-20.5, rw_cy, rw_d, -0.5 * math.pi),
        (rw_cx, -92.0, rw_w, 0.0),
    ):
        s = root.child((fx, fy, 0.0), yaw)
        _curtain_bay_strip(s, -0.5 * span + 0.6, 0.5 * span - 0.6, z_up0, upper_floors, f_h, p, "drum", rng, fine=True)
    root.box((rw_cx, rw_cy, z_top + 0.25), (rw_w + 0.5, rw_d + 0.5, 0.50), p["silver_mullion"])

    # Recessed curved ground lobby + 12 perimeter round stainless columns & curved canopy
    root.cylinder((cx, cy, z0), (cx, cy, z_up0), radius - 1.15, p["dark_granite"], segments=n_seg, smooth=True)
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        am = 0.5 * (a0 + a1)
        if math.sin(am) > -0.35 or math.cos(am) < 0.0:
            # Lobby clear glass facets facing North, West & East
            r_gl = radius - 0.85
            p0 = (cx + r_gl * math.cos(a0), cy + r_gl * math.sin(a0), z0 + 0.20)
            p1 = (cx + r_gl * math.cos(a1), cy + r_gl * math.sin(a1), z0 + 0.20)
            p2 = (p1[0], p1[1], z_up0 - 0.35)
            p3 = (p0[0], p0[1], z_up0 - 0.35)
            root.quad(p0, p1, p2, p3, p["clear_glass"])
        if i % 2 == 0:
            rc = radius - 0.32
            col_x, col_y = cx + rc * math.cos(a0), cy + rc * math.sin(a0)
            root.cylinder((col_x, col_y, z0), (col_x, col_y, z_up0), 0.32, p["silver_bright"], segments=10)
    # Curved lobby canopy ring
    root.cylinder((cx, cy, z_up0 - 0.28), (cx, cy, z_up0 + 0.06), radius + 0.36, p["silver_bright"], segments=n_seg, smooth=False)

    # 24-segment cylindrical curtain-wall drum shaft
    root.cylinder((cx, cy, z_up0), (cx, cy, z_top), radius - 0.14, p["spandrel_dark"], segments=n_seg, smooth=False)
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        am = 0.5 * (a0 + a1)
        x_a, y_a = cx + radius * math.cos(a0), cy + radius * math.sin(a0)
        x_b, y_b = cx + radius * math.cos(a1), cy + radius * math.sin(a1)
        x_m, y_m = 0.5 * (x_a + x_b), 0.5 * (y_a + y_b)
        seg_w = math.hypot(x_b - x_a, y_b - y_a)
        yaw = math.atan2(y_b - y_a, x_b - x_a)
        f_scope = root.child((x_a, y_a, 0.0), yaw)
        # Vertical anodized mullions at facet joints & mid-facet
        f_scope.box((0.0, -0.08, z_up0 + 0.5 * up_h), (0.09, 0.18, up_h), p["silver_mullion"])
        f_scope.box((0.5 * seg_w, -0.07, z_up0 + 0.5 * up_h), (0.07, 0.15, up_h), p["silver_mullion"])

        tint = (i + rng.randrange(2)) % 4
        for f in range(upper_floors):
            if rng.random() < 0.25:
                tint = rng.randrange(4)
            zf = z_up0 + f * f_h
            for half_idx in (0, 1):
                uc = (0.25 + 0.5 * half_idx) * seg_w
                _quad_face(f_scope, uc, -0.02, zf + 0.72, 0.5 * seg_w - 0.08, f_h - 0.78, p["drum"][tint])
            # Horizontal silver floor ring segment every 3.80 m
            f_scope.box((0.5 * seg_w, -0.10, zf + 0.22), (seg_w + 0.04, 0.22, 0.34), p["silver_bright"])
            f_scope.box((0.5 * seg_w, -0.05, zf + 0.54), (seg_w + 0.02, 0.12, 0.24), p["charcoal_metal"])

    # Roof parapet ring + recessed circular mechanical penthouse
    root.cylinder((cx, cy, z_top), (cx, cy, z_top + 0.55), radius + 0.18, p["silver_bright"], segments=n_seg, smooth=False)
    root.cylinder((cx, cy, z_top + 0.55), (cx, cy, 49.35), 9.6, p["concrete"], segments=16, smooth=False)

    # Signature open circular rooftop steel pergola ring (Z = 46.5..49.2 m; r_outer = 16.12 -> x_min = -22.12 > -22.5)
    z_perg = 49.15
    r_base = 14.85
    r_inner = 13.55
    r_mid = 14.85
    r_outer = 16.12
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        # Slender inclined perimeter steel strut from roof curb up to flying outer pergola ring
        root.beam(
            (cx + r_base * c0, cy + r_base * s0, z_top + 0.45),
            (cx + (r_outer - 0.28) * c0, cy + (r_outer - 0.28) * s0, z_perg),
            0.16,
            0.18,
            p["steel_ring"],
        )
        # Radial steel outrigger cantilever beam across pergola ring
        root.beam(
            (cx + (r_inner - 0.35) * c0, cy + (r_inner - 0.35) * s0, z_perg),
            (cx + r_outer * c0, cy + r_outer * s0, z_perg),
            0.15,
            0.22,
            p["steel_ring"],
        )
        # Three concentric circular steel ring purlins forming the open sky-lit lattice crown
        for rr, bw, bh in ((r_outer, 0.22, 0.28), (r_mid, 0.13, 0.16), (r_inner, 0.18, 0.24)):
            root.beam(
                (cx + rr * c0, cy + rr * s0, z_perg),
                (cx + rr * c1, cy + rr * s1, z_perg),
                bw,
                bh,
                p["steel_ring"],
            )


def _build_spic_tower(root, p):
    """2B. 17F SPIC Dark Bronze/Charcoal Tower (国家电投大厦): x in [+18,+58], y in [-78,-31], H=66.5 m."""
    rng = Random(303)
    x0, x1 = 18.0, 58.0
    y0, y1 = -78.0, -31.0
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)  # (38.0, -54.5)
    w, d = x1 - x0, y1 - y0  # 40.0 x 47.0 m
    z0 = 0.15
    podium_h = 5.25  # Z = 0.15..5.40 m
    z_up0 = z0 + podium_h
    upper_floors = 16
    f_h = 3.82
    up_h = upper_floors * f_h  # 61.12 m -> Z_top = 66.52 m
    z_top = z_up0 + up_h

    # Solid core & ground podium with bronze-granite piers and clear glass entrance lobby
    root.box((cx, cy, z0 + 0.5 * (podium_h + up_h)), (w - 0.28, d - 0.28, podium_h + up_h), p["dark_granite"])
    root.box((cx, y1 - 0.9, z_up0 - 0.30), (22.0, 2.6, 0.42), p["spic_bronze"])
    spic_lobby_n = root.child((cx, y1 - 0.65, z0), math.pi)
    _quad_face(spic_lobby_n, 0.0, 0.0, 0.20, 20.0, 4.65, p["clear_glass"])
    spic_lobby_w = root.child((x0 + 0.65, cy + 8.0, z0), -0.5 * math.pi)
    _quad_face(spic_lobby_w, 0.0, 0.0, 0.20, 18.0, 4.65, p["clear_glass"])

    # Heavy dark bronze-anthracite curtain-wall grid on all 4 elevations
    sides = (
        (cx, y1, w, math.pi, True),
        (x0, cy, d, -0.5 * math.pi, True),
        (x1, cy, d, 0.5 * math.pi, True),
        (cx, y0, w, 0.0, False),
    )
    for fx, fy, span, yaw, fine in sides:
        s = root.child((fx, fy, 0.0), yaw)
        # Corner bronze box pilasters
        for end_s in (-1.0, 1.0):
            s.box((end_s * (0.5 * span - 0.42), -0.14, z0 + 0.5 * (podium_h + up_h)), (0.84, 0.32, podium_h + up_h), p["spic_bronze"])
        n_bays = max(6, round((span - 1.6) / 2.65))
        pitch = (span - 1.6) / n_bays
        for j in range(n_bays + 1):
            uj = -0.5 * (span - 1.6) + j * pitch
            mw = 0.22 if j % 2 == 0 else 0.10
            md = 0.26 if j % 2 == 0 else 0.15
            s.box((uj, -0.5 * md, z_up0 + 0.5 * up_h), (mw, md, up_h), p["spic_bronze"])
        for j in range(n_bays):
            uc = -0.5 * (span - 1.6) + (j + 0.5) * pitch
            pw = pitch - 0.14
            tint = rng.randrange(4)
            for f in range(upper_floors):
                if rng.random() < 0.20:
                    tint = rng.randrange(4)
                zf = z_up0 + f * f_h
                s.box((uc, -0.04, zf + 0.44), (pw, 0.10, 0.82), p["spic_bronze"])
                s.box((uc, -0.07, zf + 0.44), (pw, 0.06, 0.18), p["slab_strip"])
                if fine and rng.random() < 0.11:
                    _quad_face(s, uc, -0.03, zf + 0.88, pw, f_h - 0.94, p["clear_glass"])
                    s.box((uc, 0.20, zf + 0.88 + 0.5 * (f_h - 0.94)), (pw - 0.05, 0.05, f_h - 0.98), p["interior_dark"])
                    drop = (f_h - 0.94) * rng.uniform(0.25, 0.55)
                    _quad_face(s, uc, 0.12, zf + f_h - 0.06 - drop, pw - 0.08, drop, p["blind"])
                else:
                    _quad_face(s, uc, -0.025, zf + 0.88, pw, f_h - 0.94, p["spic"][tint])
        for f in range(upper_floors + 1):
            zf = z_up0 + f * f_h
            s.box((0.0, -0.11, zf + 0.08), (span - 0.2, 0.24, 0.22), p["spic_bronze"])

    # Stepped bronze crown & recessed mechanical penthouse
    root.box((cx, cy, z_top + 0.38), (w + 0.55, d + 0.55, 0.76), p["spic_bronze"])
    root.box((cx, cy, z_top + 1.05), (w - 1.6, d - 1.6, 0.65), p["charcoal_metal"])
    root.box((cx + 1.0, cy - 2.0, z_top + 2.55), (20.0, 24.0, 2.45), p["concrete"])

    # Vertical red/white 3D upper-wall sign "国家电投" on NW corner facing -X (Z = 53.5..64.2 m) and +Y
    west_sign = root.child((x0 - 0.22, -34.8, 0.0), -0.5 * math.pi)
    west_sign.box((0.0, 0.10, 58.6), (2.45, 0.14, 11.4), p["spic_bronze"])
    # Red & green geometric corporate emblem above vertical characters
    west_sign.box((0.0, -0.02, 63.35), (1.75, 0.14, 0.85), p["sign_red"])
    west_sign.box((0.0, -0.02, 62.55), (1.75, 0.14, 0.52), p["sign_green"])
    for idx, ch in enumerate("国家电投"):
        zc = 60.65 - idx * 2.35
        west_sign.box((0.0, 0.03, zc), (2.05, 0.06, 2.05), p["sign_red"])
        west_sign.text_3d(ch, (0.0, -0.03, zc), 1.92, p["sign_white"], max_width=2.0, depth=0.18)

    # Matching NW upper-wall sign facing +Y North (Z = 62.6 m)
    north_sign = root.child((25.5, y1 + 0.24, 0.0), math.pi)
    north_sign.box((4.8, 0.10, 62.6), (1.6, 0.14, 1.5), p["sign_red"])
    north_sign.text_3d("国家电投", (-1.1, -0.02, 62.6), 1.95, p["sign_white"], max_width=9.6, depth=0.18)


def _build_white_lframe_tower(root, p):
    """2C. 18F White L-Frame Modern Glass Innovation Tower: x in [+72,+126], y in [-82,-31], H=70.0 m."""
    rng = Random(404)
    x0, x_split, x1 = 72.0, 104.0, 126.0
    y0, y1 = -82.0, -31.0
    z0 = 0.15
    h_total = 70.0  # Z_top = 70.15 m
    z_top = z0 + h_total
    podium_h = 5.10
    z_up0 = z0 + podium_h
    floors = 16  # Curtain wall inside portal Z = 5.25..66.05 m + 4.1 m monumental white top beam
    f_h = 3.80
    z_portal_top = z_up0 + floors * f_h  # 66.05 m

    # Main western mass (x in [72, 104], y in [-82, -31], Z = 0.15..70.15)
    w_main = x_split - x0  # 32.0 m
    d_main = y1 - y0  # 51.0 m
    cx_m, cy_m = 0.5 * (x0 + x_split), 0.5 * (y0 + y1)  # (88.0, -56.5)
    root.box((cx_m, cy_m, z0 + 0.5 * h_total), (w_main - 0.8, d_main - 0.8, h_total - 0.2), p["dark_granite"])

    # West facade (x = 72.0, facing -X): Monumental off-white frame around sleek sky-blue curtain wall
    west_s = root.child((x0, cy_m, 0.0), -0.5 * math.pi)
    pier_w = 3.8
    # Top architrave & north/south full-height white frame piers
    west_s.box((0.0, -0.22, 0.5 * (z_portal_top + z_top)), (d_main, 0.85, z_top - z_portal_top), p["white_lframe"])
    for sgn in (-1.0, 1.0):
        west_s.box((sgn * (0.5 * d_main - 0.5 * pier_w), -0.22, z0 + 0.5 * h_total), (pier_w, 0.85, h_total), p["white_lframe"])
    # Recessed sky-blue curtain-wall field inside white portal
    _curtain_bay_strip(
        west_s,
        -0.5 * d_main + pier_w,
        0.5 * d_main - pier_w,
        z_up0,
        floors,
        f_h,
        p,
        "sky",
        rng,
        fine=True,
        vert_dominant=True,
    )
    # West ground podium lobby glass
    _quad_face(west_s, 0.0, 0.15, z0 + 0.2, d_main - 2.0 * pier_w, podium_h - 0.35, p["clear_glass"])

    # North facade of main volume (x in [72, 104], y = -31.0): Monumental white wall with 2 tall vertical dark-glass slots
    # Slots at x in [87.0, 90.4] and [97.2, 100.2] matching ZGC_01_axis midground-right!
    white_strips_x = ((72.0, 87.0), (90.4, 97.2), (100.2, 104.0))
    for sx0, sx1 in white_strips_x:
        sw = sx1 - sx0
        scx = 0.5 * (sx0 + sx1)
        root.box((scx, y1 - 0.45, z0 + 0.5 * h_total), (sw, 0.90, h_total), p["white_lframe"])
        # Subtle stone panel joints every 3.80 m
        for f in range(1, floors + 1):
            zf = z_up0 + f * f_h
            root.box((scx, y1 - 0.02, zf), (sw - 0.08, 0.10, 0.07), p["grey_stone"])
    # Full-height top white fascia connecting across the vertical slots at Z = 66.05..70.15
    root.box((cx_m, y1 - 0.45, 0.5 * (z_portal_top + z_top)), (w_main, 0.92, z_top - z_portal_top), p["white_lframe"])
    # Recessed dark-glass vertical slots
    for sx0, sx1 in ((87.0, 90.4), (97.2, 100.2)):
        sw = sx1 - sx0
        slot_s = root.child((0.5 * (sx0 + sx1), y1 - 0.55, 0.0), math.pi)
        _quad_face(slot_s, 0.0, 0.0, z0 + 0.4, sw - 0.1, z_portal_top - z0 - 0.5, p["podium_navy"])
        for f in range(floors):
            zf = z_up0 + f * f_h
            slot_s.box((0.0, -0.10, zf), (sw, 0.24, 0.24), p["charcoal_metal"])

    # South facade of main volume (y = -82.0)
    south_s = root.child((cx_m, y0, 0.0), 0.0)
    _curtain_bay_strip(south_s, -0.5 * w_main + 1.8, 0.5 * w_main - 1.8, z_up0, floors, f_h, p, "sky", rng, fine=False)
    root.box((cx_m, y0 + 0.4, 0.5 * (z_portal_top + z_top)), (w_main, 0.85, z_top - z_portal_top), p["white_lframe"])

    # Stepped Horizontal-Ribbon East Side Wing (x in [104.0, 126.0], y in [-82.0, -32.2], H = 68.4 m)
    w_east = x1 - x_split  # 22.0 m
    y1_e = -32.2
    d_east = y1_e - y0  # 49.8 m
    cx_e, cy_e = 0.5 * (x_split + x1), 0.5 * (y0 + y1_e)  # (115.0, -57.1)
    h_east = 68.4
    root.box((cx_e, cy_e, z0 + 0.5 * h_east), (w_east, d_east, h_east), p["dark_granite"])
    # Bold horizontal off-white stone spandrel bands + recessed dark glass ribbons & structural columns
    east_north_s = root.child((cx_e, y1_e, 0.0), math.pi)
    for col_u in (-8.2, -2.7, 2.7, 8.2):
        east_north_s.box((col_u, 0.15, z0 + 0.5 * h_east), (0.75, 0.55, h_east - 0.5), p["grey_stone"])
    for f in range(17):
        zf = z0 + 4.4 + f * 3.74
        # Projecting white horizontal spandrel balcony beam
        root.box((cx_e, y1_e - 0.20, zf), (w_east + 0.1, 0.72, 1.28), p["white_lframe"])
        _quad_face(east_north_s, 0.0, 0.22, zf + 0.64, w_east - 1.2, 2.46, p["sky"][f % 4])
    # East end facade (x = +126.0) wrapped with white L-frame return
    east_end_s = root.child((x1, cy_e, 0.0), 0.5 * math.pi)
    east_end_s.box((0.0, -0.18, z0 + h_east - 1.6), (d_east, 0.70, 3.2), p["white_lframe"])
    for sgn in (-1.0, 1.0):
        east_end_s.box((sgn * (0.5 * d_east - 1.6), -0.18, z0 + 0.5 * h_east), (3.2, 0.70, h_east), p["white_lframe"])
    _curtain_bay_strip(east_end_s, -0.5 * d_east + 3.2, 0.5 * d_east - 3.2, z_up0, 16, 3.74, p, "sky", rng, fine=True)

    # Rooftop mechanical penthouses
    root.box((cx_m + 1.5, cy_m - 2.0, z_top + 1.4), (17.5, 24.0, 2.8), p["concrete"])


def _build_silver_fin_skyscraper(root, p):
    """2D. 23F Tall Silver Vertical-Fin Skyscraper: x in [+142,+188], y in [-86,-33], H=89.0 m."""
    rng = Random(505)
    x0, x1 = 142.0, 188.0
    y0, y1 = -86.0, -33.0
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)  # (165.0, -59.5)
    w, d = x1 - x0, y1 - y0  # 46.0 x 53.0 m
    z0 = 0.15
    # Dark 4-story podium/lower-shaft band (Z = 0.15..18.2 m) + 19F bright-silver vertical-fin upper shaft (Z = 18.2..89.15 m)
    podium_floors = 4
    pod_fh = 4.45
    podium_h = podium_floors * pod_fh  # 17.80 m -> Z = 17.95 m
    z_up0 = z0 + podium_h
    upper_floors = 19
    up_fh = 3.74
    up_h = upper_floors * up_fh  # 71.06 m -> Z_top = 89.01 m
    z_top = z_up0 + up_h

    # Backing mass
    root.box((cx, cy, z0 + 0.5 * podium_h), (w - 0.35, d - 0.35, podium_h), p["dark_granite"])
    root.box((cx, cy, z_up0 + 0.5 * up_h), (w - 0.30, d - 0.30, up_h), p["spandrel_blue"])

    sides = (
        (x0, cy, d, -0.5 * math.pi, True),
        (cx, y1, w, math.pi, True),
        (x1, cy, d, 0.5 * math.pi, True),
        (cx, y0, w, 0.0, False),
    )
    for fx, fy, span, yaw, fine in sides:
        s = root.child((fx, fy, 0.0), yaw)
        # 4-story dark podium glass & dark charcoal mullions
        n_pod = max(8, round(span / 2.8))
        p_pitch = span / n_pod
        for j in range(n_pod):
            uc = -0.5 * span + (j + 0.5) * p_pitch
            _quad_face(s, uc, -0.03, z0 + 0.35, p_pitch - 0.16, podium_h - 0.70, p["podium_navy"])
            s.box((uc - 0.5 * p_pitch, -0.08, z0 + 0.5 * podium_h), (0.14, 0.18, podium_h), p["dark_frame"])
        for pf in range(1, podium_floors + 1):
            s.box((0.0, -0.10, z0 + pf * pod_fh), (span, 0.22, 0.28), p["dark_frame"])

        # Upper 19-story deep sky-blue glass + dense bright-silver vertical aluminum fins (1.40 m pitch!)
        n_fins = max(10, round(span / 1.40))
        fin_pitch = span / n_fins
        for j in range(n_fins):
            uc = -0.5 * span + (j + 0.5) * fin_pitch
            tint = (j // 2 + rng.randrange(2)) % 4
            for f in range(upper_floors):
                if rng.random() < 0.15:
                    tint = rng.randrange(4)
                zf = z_up0 + f * up_fh
                _quad_face(s, uc, -0.03, zf + 0.42, fin_pitch - 0.06, up_fh - 0.46, p["fin"][tint])
                if fine and f % 2 == 0:
                    s.box((uc, -0.05, zf + 0.21), (fin_pitch - 0.06, 0.08, 0.34), p["spandrel_blue"])
        # Dense bright-silver vertical fins running full height of upper shaft
        for j in range(n_fins + 1):
            uf = -0.5 * span + j * fin_pitch
            fw = 0.26 if j in (0, n_fins) else 0.12
            fd = 0.38 if j in (0, n_fins) else 0.34
            s.box((uf, -0.5 * fd, z_up0 + 0.5 * up_h), (fw, fd, up_h + 0.35), p["silver_fin"])

    # Crisp bright-silver roof crown + recessed penthouse + upper-west white logo mark
    root.box((cx, cy, z_top + 0.28), (w + 0.50, d + 0.50, 0.56), p["silver_fin"])
    root.box((cx, cy, z_top + 1.85), (24.0, 29.0, 2.60), p["concrete"])
    west_logo = root.child((x0 - 0.24, -40.5, 0.0), -0.5 * math.pi)
    west_logo.text_3d("中科创新", (0.0, 0.0, 86.2), 1.65, p["sign_white"], max_width=8.2, depth=0.14)


def _tech_office_block(root, p, x0, x1, y0, y1, floors, f_h, body_key, glass_key, *, ribbon=False, seed=0):
    """Varied mid-rise / high-rise background urban block without uniform repetition."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    z0 = 0.15
    h = floors * f_h
    root.box((cx, cy, z0 + 0.5 * h), (w, d, h), p[body_key])
    root.box((cx, cy, z0 + h + 0.22), (w + 0.44, d + 0.44, 0.44), p["silver_mullion"])
    root.box((cx + 0.08 * w, cy - 0.06 * d, z0 + h + 1.45), (0.52 * w, 0.48 * d, 2.1), p["concrete"])

    for fx, fy, span, yaw in (
        (cx, y1, w, math.pi),
        (x0, cy, d, -0.5 * math.pi),
        (x1, cy, d, 0.5 * math.pi),
        (cx, y0, w, 0.0),
    ):
        s = root.child((fx, fy, 0.0), yaw)
        if ribbon:
            for f in range(1, floors):
                zf = z0 + f * f_h
                _quad_face(s, 0.0, -0.04, zf + 0.85, span - 1.8, f_h - 1.35, p[glass_key][f % 4])
                s.box((0.0, -0.09, zf + 0.42), (span + 0.06, 0.18, 0.78), p[body_key])
            for k in (-1.0, -0.33, 0.33, 1.0):
                s.box((k * (0.5 * span - 0.55), -0.10, z0 + 0.5 * h), (0.70, 0.20, h), p[body_key])
        else:
            _curtain_bay_strip(s, -0.5 * span + 0.9, 0.5 * span - 0.9, z0 + 3.9, floors - 1, f_h, p, glass_key, rng, fine=False)
            for sgn in (-1.0, 1.0):
                s.box((sgn * (0.5 * span - 0.45), -0.10, z0 + 0.5 * h), (0.90, 0.22, h), p[body_key])


def _build_south_and_east_background(root, p):
    """Distant East skyline blocks [205..272] and South second-row tech park blocks [-18..180]."""
    # East horizon stepped 16F & 12F office blocks along North 4th Ring
    _tech_office_block(root, p, 184.0, 205.0, -129.0, -97.0, 16, 3.86, "warm_stone", "sky", ribbon=False, seed=601)
    _tech_office_block(root, p, 241.0, 272.0, -88.0, -37.0, 12, 3.95, "grey_stone", "ideal", ribbon=True, seed=602)

    # South second-row mid-rise tech park buildings closing side-street & oblique gaps (y in [-134, -96])
    # Block S1 (x in [-18, +16], visible down T-junction side street on far left of ZGC_01_facade!)
    _tech_office_block(root, p, -18.0, 16.0, -133.5, -98.0, 9, 3.82, "grey_stone", "drum", ribbon=True, seed=611)
    _tech_office_block(root, p, 26.0, 68.0, -134.0, -96.0, 13, 3.95, "charcoal_metal", "spic", ribbon=False, seed=612)
    _tech_office_block(root, p, 80.0, 124.0, -133.0, -97.0, 11, 3.74, "warm_stone", "ideal", ribbon=True, seed=613)
    _tech_office_block(root, p, 136.0, 179.0, -134.0, -96.0, 14, 3.85, "spic_bronze", "sky", ribbon=False, seed=614)


def _residential_red_roof_block(root, p, cx, cy, width=46.0, depth=14.5, seed=0):
    """6-story cream/white Beijing apartment slab with balconies, bright red pitched roof & white dormers."""
    rng = Random(seed)
    z0 = 0.15
    plinth_h = 0.72
    wall_h = 18.80  # Total wall top Z = 0.15 + 18.80 = 18.95 m
    z_eave = z0 + wall_h
    floors = 6
    f_h = (wall_h - plinth_h) / floors  # 3.013 m

    # Plinth & main warm-cream plaster slab
    root.box((cx, cy, z0 + 0.5 * plinth_h), (width + 0.16, depth + 0.16, plinth_h), p["grey_stone"])
    root.box((cx, cy, z0 + plinth_h + 0.5 * (wall_h - plinth_h)), (width, depth, wall_h - plinth_h), p["res_cream"])
    # Subtle terracotta-ochre corner quoins & top frieze band
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            root.box((cx + sx * (0.5 * width - 0.35), cy + sy * (0.5 * depth - 0.35), z0 + 0.5 * wall_h), (0.76, 0.76, wall_h), p["res_trim"])
    root.box((cx, cy, z_eave - 0.42), (width + 0.14, depth + 0.14, 0.28), p["res_ochre"])
    # Crisp white overhanging roof cornice
    root.box((cx, cy, z_eave + 0.14), (width + 0.84, depth + 0.84, 0.28), p["res_trim"])

    # South & North residential elevations: projecting enclosed balcony stacks + recessed windows + AC boxes
    n_units = max(2, round(width / 7.6))
    u_pitch = (width - 1.6) / n_units
    for fy, yaw in ((cy - 0.5 * depth, 0.0), (cy + 0.5 * depth, math.pi)):
        s = root.child((cx, fy, 0.0), yaw)
        for u_idx in range(n_units):
            uc = -0.5 * (width - 1.6) + (u_idx + 0.5) * u_pitch
            # Projecting enclosed balcony stack (width 2.55 m, proud 0.48 m)
            bw = min(2.55, u_pitch * 0.40)
            bu = uc - 0.18 * u_pitch
            s.box((bu, -0.24, z0 + plinth_h + 0.5 * (wall_h - plinth_h)), (bw, 0.48, wall_h - plinth_h), p["res_cream"])
            for f in range(floors):
                zf = z0 + plinth_h + f * f_h
                # Balcony white slab trim & glazed upper casement
                s.box((bu, -0.26, zf + 0.08), (bw + 0.10, 0.54, 0.16), p["res_trim"])
                _quad_face(s, bu, -0.49, zf + 1.05, bw - 0.22, f_h - 1.28, p["win_dark"])
                # Two flanking recessed apartment windows per unit
                for wx in (uc + 0.16 * u_pitch, uc + 0.36 * u_pitch):
                    s.box((wx, -0.03, zf + 1.62), (1.36, 0.10, 1.44), p["res_trim"])
                    _quad_face(s, wx, -0.09, zf + 0.96, 1.18, 1.26, p["win_dark"])
                if rng.random() < 0.42:
                    s.box((uc + 0.04 * u_pitch, -0.20, zf + 0.95), (0.78, 0.34, 0.54), p["cab_grey"])

    # West & East gable end walls (prominent in oblique eastbound ZGC_01_axis view!)
    for fx, yaw in ((cx - 0.5 * width, -0.5 * math.pi), (cx + 0.5 * width, 0.5 * math.pi)):
        es = root.child((fx, cy, 0.0), yaw)
        for f in range(floors):
            zf = z0 + plinth_h + f * f_h
            for wy in (-3.2, 0.0, 3.2):
                es.box((wy, -0.03, zf + 1.60), (1.28, 0.10, 1.36), p["res_trim"])
                _quad_face(es, wy, -0.09, zf + 0.98, 1.08, 1.18, p["win_dark"])

    # 3.2 m-tall bright terracotta-red pitched hipped roof (#b54038)
    z_roof0 = z_eave + 0.28
    _hipped_roof(
        root,
        cx,
        cy,
        z_roof0,
        width + 0.92,
        depth + 0.92,
        3.20,
        p["red_roof"],
        soffit_mat=p["res_trim"],
        ridge_mat=p["red_ridge"],
    )

    # Small white gable-topped roof dormers popping out of south & north roof slopes
    n_dormers = max(2, min(4, round(width / 11.5)))
    d_span = width - 12.0
    for k in range(n_dormers):
        dx = cx - 0.5 * d_span + (k / max(1, n_dormers - 1)) * d_span if n_dormers > 1 else cx
        for sgn, yaw in ((-1.0, 0.0), (1.0, math.pi)):
            dy = cy + sgn * (0.5 * depth - 1.55)
            root.box((dx, dy, z_roof0 + 0.92), (2.15, 2.20, 1.55), p["res_trim"])
            ds = root.child((dx, cy + sgn * (0.5 * depth - 0.44), 0.0), yaw)
            _quad_face(ds, 0.0, -0.02, z_roof0 + 0.48, 1.25, 0.98, p["win_dark"])
            _hipped_roof(root, dx, dy, z_roof0 + 1.68, 2.45, 2.45, 0.68, p["red_roof"], soffit_mat=p["res_trim"])


def _pagoda_highrise(root, p, cx, cy, width=32.0, depth=30.0, shaft_top=56.0):
    """3B. Classical Chinese Pagoda-Crowned Stone High-Rise (远景中式重檐攒尖顶塔楼)."""
    z0 = 0.15
    neck_z0 = shaft_top - 4.6
    shaft_h = neck_z0 - z0

    # Corner-notched stone tower shaft (cruciform classical postmodern massing)
    notch = 3.2
    hx, hy = 0.5 * width, 0.5 * depth
    plan = [
        (cx - hx + notch, cy - hy),
        (cx + hx - notch, cy - hy),
        (cx + hx - notch, cy - hy + notch),
        (cx + hx, cy - hy + notch),
        (cx + hx, cy + hy - notch),
        (cx + hx - notch, cy + hy - notch),
        (cx + hx - notch, cy + hy),
        (cx - hx + notch, cy + hy),
        (cx - hx + notch, cy + hy - notch),
        (cx - hx, cy + hy - notch),
        (cx - hx, cy - hy + notch),
        (cx - hx + notch, cy - hy + notch),
    ]
    root.prism(plan, z0, neck_z0, p["pagoda_stone"])

    # Monumental vertical stone piers & recessed dark window bays along all 4 cardinal faces
    floors = max(10, round(shaft_h / 3.65))
    f_h = shaft_h / floors
    cardinals = (
        (cx, cy - hy, width - 2 * notch, 0.0),
        (cx + hx, cy, depth - 2 * notch, 0.5 * math.pi),
        (cx, cy + hy, width - 2 * notch, math.pi),
        (cx - hx, cy, depth - 2 * notch, -0.5 * math.pi),
    )
    for fx, fy, span, yaw in cardinals:
        s = root.child((fx, fy, 0.0), yaw)
        # 4 full-height vertical carved stone piers framing 3 recessed dark window bays
        for k in range(4):
            up = -0.5 * span + k * (span / 3.0)
            s.box((up, -0.22, z0 + 0.5 * shaft_h), (1.35, 0.48, shaft_h), p["pagoda_stone"])
        for k in range(3):
            ub = -0.5 * span + (k + 0.5) * (span / 3.0)
            bw = span / 3.0 - 1.45
            for f in range(1, floors):
                zf = z0 + f * f_h
                _quad_face(s, ub, -0.04, zf + 0.75, bw, f_h - 0.95, p["win_dark"])
                s.box((ub, -0.10, zf + 0.35), (bw + 0.1, 0.22, 0.55), p["pagoda_trim"])

    # Stepped classical bracketed gallery / architrave neck (Z = neck_z0 .. shaft_top)
    root.box((cx, cy, neck_z0 + 0.35), (width + 1.2, depth + 1.2, 0.70), p["pagoda_trim"])
    root.box((cx, cy, neck_z0 + 2.55), (width - 2.6, depth - 2.6, 3.80), p["pagoda_stone"])
    # Four corner turret pavilions around the neck
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tx, ty = cx + sx * (hx - 1.8), cy + sy * (hy - 1.8)
            root.box((tx, ty, neck_z0 + 2.45), (4.2, 4.2, 3.60), p["pagoda_stone"])
            _hipped_roof(root, tx, ty, neck_z0 + 4.25, 5.2, 5.2, 1.35, p["pagoda_tile"], soffit_mat=p["pagoda_soffit"])
    # Traditional dark-glazed gallery windows on neck
    for fx, fy, span, yaw in (
        (cx, cy - hy + 1.3, width - 8.5, 0.0),
        (cx + hx - 1.3, cy, depth - 8.5, 0.5 * math.pi),
        (cx, cy + hy - 1.3, width - 8.5, math.pi),
        (cx - hx + 1.3, cy, depth - 8.5, -0.5 * math.pi),
    ):
        ns = root.child((fx, fy, 0.0), yaw)
        _quad_face(ns, 0.0, -0.04, neck_z0 + 1.15, span, 2.75, p["win_dark"])
        for m_idx in range(-3, 4):
            ns.box((m_idx * (span / 7.0), -0.10, neck_z0 + 2.52), (0.32, 0.22, 2.85), p["pagoda_trim"])

    # Stepped Double-Eave Grey-Tiled Chinese Pavilion / Pagoda Roof (Z = shaft_top .. shaft_top + 8.4 m)
    # 1) Lower sweeping grey-tiled skirt eave (下檐)
    ew0, ed0 = width + 2.4, depth + 2.4
    ew1, ed1 = width - 7.2, depth - 7.2
    _frustum_eave(
        root,
        cx,
        cy,
        shaft_top,
        shaft_top + 2.35,
        ew0,
        ed0,
        ew1,
        ed1,
        p["pagoda_tile"],
        soffit_mat=p["pagoda_soffit"],
    )
    # Upturned corner flying eave hip ribs (翘角)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            root.beam(
                (cx + sx * 0.5 * ew1, cy + sy * 0.5 * ed1, shaft_top + 2.35),
                (cx + sx * (0.5 * ew0 + 0.55), cy + sy * (0.5 * ed0 + 0.55), shaft_top + 0.35),
                0.28,
                0.30,
                p["pagoda_tile"],
            )

    # 2) Upper clerestory drum wall (重檐腰墙)
    cw, cd = width - 8.4, depth - 8.4
    root.box((cx, cy, shaft_top + 3.25), (cw, cd, 1.85), p["pagoda_stone"])
    root.box((cx, cy, shaft_top + 4.10), (cw + 0.6, cd + 0.6, 0.36), p["pagoda_trim"])

    # 3) Monumental upper pitched hipped pagoda roof (上檐重檐攒尖/庑殿顶)
    uw0, ud0 = cw + 4.2, cd + 4.2
    _hipped_roof(
        root,
        cx,
        cy,
        shaft_top + 4.25,
        uw0,
        ud0,
        3.95,
        p["pagoda_tile"],
        soffit_mat=p["pagoda_soffit"],
        ridge_mat=p["pagoda_tile"],
    )
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            root.beam(
                (cx + sx * 2.2, cy + sy * 0.6, shaft_top + 8.05),
                (cx + sx * (0.5 * uw0 + 0.45), cy + sy * (0.5 * ud0 + 0.45), shaft_top + 4.55),
                0.26,
                0.28,
                p["pagoda_tile"],
            )
    # Traditional ridge finials (吻兽)
    for sx in (-1.0, 1.0):
        root.box((cx + sx * 3.1, cy, shaft_top + 8.42), (0.48, 0.42, 0.62), p["pagoda_tile"])


def _build_north_residential_and_pagoda(root, p):
    """3. North Side of North 4th Ring (y > +54 m): 6F Red-Roof Apartments + Pagoda-Crowned High-Rise."""
    # Four primary 6-story white/cream residential blocks with bright red pitched roofs
    # along y in [+58.0, +72.5] (cy = 65.25, depth = 14.5 m, width = 46.0 m)
    for idx, rx in enumerate((-45.0, 12.0, 68.0, 124.0)):
        _residential_red_roof_block(root, p, rx, 65.25, width=46.0, depth=14.5, seed=700 + idx)

    # Distant east & west continuation residential slabs tapering the street wall cleanly inside bounds
    _residential_red_roof_block(root, p, 179.0, 66.0, width=42.0, depth=14.5, seed=705)
    _residential_red_roof_block(root, p, -86.0, 65.5, width=20.0, depth=14.5, seed=706)
    _tech_office_block(root, p, 212.0, 254.0, 61.0, 77.0, 7, 3.35, "res_cream", "ideal", ribbon=True, seed=707)

    # Classical Chinese Pagoda-Crowned High-Rise at (x = +10.0, y = +102.0) (Z = 0.15..64.4 m)
    _pagoda_highrise(root, p, 10.0, 102.0, width=32.0, depth=30.0, shaft_top=56.0)
    # Companion classical-crowned campus high-rise further east along the north backdrop (y = +103.5)
    # closing the eastbound Main (ZGC_01_axis) left skyline behind the red-roofed apartments
    _pagoda_highrise(root, p, 138.0, 103.5, width=30.0, depth=28.0, shaft_top=55.5)

    # Subtle mid-rise university/residential background blocks on the north parcel (y in [93, 116])
    _tech_office_block(root, p, -58.0, -20.0, 94.0, 114.0, 8, 3.55, "warm_stone", "drum", ribbon=True, seed=711)
    _tech_office_block(root, p, 58.0, 96.0, 95.0, 115.0, 8, 3.50, "res_cream", "ideal", ribbon=True, seed=712)


def build_blocks(ir, root):
    """Assemble all urban blocks and architectural landmarks for zgc-n in local ENU metres."""
    p = _palette(ir)
    _build_parcel_grounds(root, p)
    _build_ideal_plaza(root, p)
    _build_ideal_annex(root, p)
    _build_drum_tower(root, p)
    _build_spic_tower(root, p)
    _build_white_lframe_tower(root, p)
    _build_silver_fin_skyscraper(root, p)
    _build_south_and_east_background(root, p)
    _build_north_residential_and_pagoda(root, p)



build = build_blocks
