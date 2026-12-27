"""Anli Rd BRT Corridor & Huizhong Beili High-Rise District (anli) urban blocks.

Clean-room procedural DistrictIR architecture in local axis-aligned ENU metres:
  origin = (-4691.4, 10219.2, 0.0), rotation_deg = 0.0
  +X = East (m), +Y = North (m), +Z = Up (m, parcel ground datum = +0.15 m).
  Tile [-5, 10] bounds: keep all vertices inside x in [-175.0, +175.0], y in [-145.0, +335.0],
  and keep the entire Anli Rd corridor x in [-27.4, +29.4] 100% free of geometry (0 vertices).

Landmarks & Architectural Signatures (calibrated to YYC_01_axis & YYC_01_facade):
  1. West Foreground/Midground (x in [-145, -27.48]) — Signature 2 Podium Setback & Balcony Rhythm:
     - Forward 3-story flamed-grey granite commercial podium (x in [-52.0, -27.6], y in [-38, +60],
       Z = 0.15..13.8 m) stepping ~19 m East ahead of the residential/hotel high-rises: navy-blue
       "浦发银行 SPD BANK" bank fascia, 4x4 white-mullioned dark-olive glass bays, central stepped
       granite portal pier (Z = 14.65 m) with sculpted 4.0 m colorful circular "全聚德" medallion
       and 3 rooftop flags (crimson Chinese flag + 2 white flags), plus north corner glass atrium
       and golden-yellow framed vertical billboard (y in [+49, +58.5]).
     - SW 24-story 1990s sand-beige residential tower (慧忠北里高层住宅楼, x in [-84, -46.8],
       y in [-46, -7], Z = 0.15..82.0 m) with full-height curved teal-green sun-room bay-window
       column and staggered white 3D split-AC condenser boxes.
     - NW 25-story Comfort Suites balcony hotel/residential tower (凯富全套房酒店, x in [-79, -45.5],
       y in [+25, +57.5], Z = 13.6..88.5 m) with 21-story curved half-round projecting balcony
       stacks, terracotta-brown top 3-story crown & rounded NE turret, and vertical red 3D
       characters "凯富全套房酒店".
     - Mid-West 22F cream residential backdrop towers (x in [-126, -92], Z = 0.15..76.0 m) with
       terracotta pitched roof caps peeking above the Quanjude podium & flags.
  2. East Foreground/Midground (x in [+29.48, +135.0], YYC_01_axis right):
     - 4-story pale-grey stone hotel/commercial podium (名人广场, x in [+29.6, +64.0], y in [+4, +82],
       Z = 0.15..18.2 m) with 3-tier recessed window grid, SW corner vertical gold characters, and
       colonnaded hotel drop-off fascia ("GRAND METRO PARK HOTEL · 名人国际大酒店").
     - 17-story dark charcoal-brown egg-crate hotel main wing (名人国际大酒店主楼, Z = 18.0..69.5 m).
     - 24-story charcoal-glass office tower with tall pale-grey SW stone shear-wall spine
       (安立花园/名人写字楼, x in [+44, +84], y in [+94, +136], Z = 0.15..86.5 m).
  3. Northern Avenue Receding Residential Corridor (y in [+68, +330]):
     - West 4F commercial podium + 4 staggered 19-23F cream-ivory residential towers.
     - East 4 distinctive 22-25F salmon-terracotta & cream vertical-striped residential towers.
"""

from __future__ import annotations

import math
from random import Random
from beijing_assets.storefront import display


Z0 = 0.15


def _palette(ir):
    def m(name, color, kind="plain", rough=0.58, metal=0.0, emit=0.0):
        return ir.mat("ANLI_B_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        # Parcel ground & sitework
        "parcel_pave": m("parcel_pave", "#92918b", "stone", 0.76),
        "parcel_dark": m("parcel_dark", "#6d6d68", "stone", 0.78),
        "service_lane": m("service_lane", "#46494d", "asphalt", 0.84),
        # West 3F Grey Granite Commercial Podium (浦发银行 / 全聚德)
        "granite_mid": m("flamed_grey_granite", "#94918b", "stone", 0.66),
        "granite_dark": m("dark_grey_granite", "#7d7a74", "stone", 0.70),
        "granite_light": m("light_grey_granite", "#aca9a2", "stone", 0.62),
        "olive_glass": m("podium_olive_glass", "#384644", "facade_glass", 0.11, 0.38),
        "mullion_white": m("mullion_white", "#ecece8", "paint", 0.30, 0.08),
        "spd_navy": m("spd_bank_navy", "#183878", "paint", 0.28, 0.10, 0.05),
        "spd_red": m("spd_bank_red", "#c42626", "paint", 0.28, 0.08, 0.08),
        "canopy_bronze": m("canopy_bronze", "#7c613d", "metal", 0.34, 0.54),
        "med_red": m("medallion_red", "#b93329", "paint", 0.30, 0.12, 0.05),
        "med_gold": m("medallion_gold", "#d6a137", "metal", 0.28, 0.62, 0.08),
        "med_blue": m("medallion_blue", "#264e86", "paint", 0.32, 0.10),
        "flag_red": m("china_flag_red", "#cc2522", "paint", 0.34, 0.04, 0.06),
        "flag_white": m("brand_flag_white", "#f2f3f1", "paint", 0.34, 0.04, 0.04),
        "bill_yellow": m("billboard_yellow", "#dfb22b", "paint", 0.28, 0.14, 0.06),
        "bill_dark": m("billboard_dark", "#272a30", "plain", 0.62),
        # West 24F 1990s Tower & 25F Comfort Suites Balcony Tower
        "tile_sand": m("res_1990s_sand", "#c9bea9", "stone", 0.70),
        "tile_sand_trim": m("res_1990s_trim", "#dcd4c3", "stone", 0.66),
        "sunroom_teal": m("sunroom_teal_glass", "#4e706e", "facade_glass", 0.095, 0.38),
        "ac_white": m("ac_box_white", "#dfdfd9", "metal", 0.44, 0.24),
        "ac_grille": m("ac_fan_grille", "#2f3338", "metal", 0.52, 0.40),
        "comfort_cream": m("comfort_cream", "#e1dad0", "concrete", 0.68),
        "comfort_crown": m("comfort_terracotta", "#8c5d46", "stone", 0.68),
        "comfort_rail": m("comfort_rail_dark", "#342d2a", "metal", 0.40, 0.48),
        "roof_terracotta": m("roof_terracotta", "#b44a3e", "stone", 0.60),
        # East Celebrity Hotel & Office Complex (名人广场 / 名人国际大酒店)
        "east_stone": m("parkside_pale_stone", "#bcb9b1", "stone", 0.64),
        "east_spine": m("office_spine_stone", "#c4c2bb", "stone", 0.62),
        "eggcrate_brown": m("hotel_charcoal_brown", "#55524f", "stone", 0.70),
        "eggcrate_glass": m("hotel_dark_glass", "#2c353d", "facade_glass", 0.11, 0.38),
        "office_charcoal": m("office_curtain_glass", "#323f49", "facade_glass", 0.09, 0.44),
        "silver_metal": m("silver_metal", "#adb5bc", "metal", 0.30, 0.68),
        "fascia_charcoal": m("fascia_charcoal", "#24282e", "metal", 0.38, 0.45),
        # Northern Receding Residential Towers
        "north_cream": m("north_res_cream", "#dfd9ce", "concrete", 0.70),
        "north_salmon": m("north_salmon_red", "#b96d57", "stone", 0.72),
        "north_grey": m("north_podium_grey", "#9a9993", "stone", 0.72),
        "win_dark": m("apt_win_dark", "#313e48", "facade_glass", 0.12, 0.36),
        "clear_glass": m("clear_glass", "#9ab6c2", "glass", 0.07, 0.05),
        "interior_dark": m("interior_dark", "#1e2329", "plain", 0.84),
        "sign_white": m("sign_white", "#f4f5f7", "paint", 0.25, 0.05, 0.14),
        "sign_red": m("sign_red", "#be2523", "paint", 0.27, 0.08, 0.10),
        "sign_bronze": m("sign_dark_bronze", "#3a332d", "metal", 0.34, 0.52),
    }
    return p


def _quad_face(scope, x, y, z, w, h, mat):
    """Vertical quad in local XZ plane at Y=y facing -Y (CCW from -Y)."""
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _hipped_roof(scope, cx, cy, z0, w, d, height, roof_mat, soffit_mat=None):
    hx, hy = 0.5 * w, 0.5 * d
    z1 = z0 + height
    if hx >= hy:
        rx = max(0.08, hx - hy * 0.80)
        verts = [
            (cx - hx, cy - hy, z0), (cx + hx, cy - hy, z0),
            (cx + hx, cy + hy, z0), (cx - hx, cy + hy, z0),
            (cx - rx, cy, z1), (cx + rx, cy, z1),
        ]
        faces = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]
    else:
        ry = max(0.08, hy - hx * 0.80)
        verts = [
            (cx - hx, cy - hy, z0), (cx + hx, cy - hy, z0),
            (cx + hx, cy + hy, z0), (cx - hx, cy + hy, z0),
            (cx, cy - ry, z1), (cx, cy + ry, z1),
        ]
        faces = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]
    scope.mesh(verts, faces, roof_mat)
    if soffit_mat is not None:
        scope.mesh(verts[:4], [(3, 2, 1, 0)], soffit_mat)


def _build_parcel_grounds(root, p):
    """West (x <= -27.46) and East (x >= +29.46) grounded parcel aprons keeping [-27.4,+29.4] empty."""
    # West parcel apron: x in [-170.0, -27.46], y in [-140.0, +330.0]
    w_cx, w_w = 0.5 * (-170.0 + (-28.5)), -28.5 - (-170.0)
    cy, tot_l = 0.5 * (-140.0 + 330.0), 330.0 - (-140.0)
    root.box((w_cx, cy, -0.04), (w_w, tot_l, 0.38), p["parcel_pave"])
    root.box((-27.70, cy, -0.13), (0.46, tot_l, 0.22), p["parcel_dark"])
    for sy in (-52.0, 64.0, 134.0, 186.0, 242.0):
        root.box((-95.0, sy, Z0 + 0.01), (130.0, 5.2, 0.02), p["service_lane"])

    # East parcel apron: x in [+29.46, +170.0], y in [-140.0, +330.0]
    e_cx, e_w = 0.5 * (29.50 + 170.0), 170.0 - 29.50
    root.box((e_cx, cy, -0.04), (e_w, tot_l, 0.38), p["parcel_pave"])
    root.box((29.70, cy, -0.13), (0.46, tot_l, 0.22), p["parcel_dark"])
    for sy in (-2.0, 92.0, 148.0, 193.0, 233.0, 273.0):
        root.box((98.0, sy, Z0 + 0.01), (132.0, 5.2, 0.02), p["service_lane"])


def _waving_flag(root, pole_x, pole_y, z_lo, z_hi, flag_mat, pole_mat):
    """Grounded rooftop flagpole with 3-chord waving fabric mesh (extending westward into -X)."""
    root.cylinder((pole_x, pole_y, z_lo), (pole_x, pole_y, z_hi), 0.055, pole_mat, segments=8)
    fh = 1.28
    fz0 = z_hi - 0.12 - fh
    # Flag streams westward/NW (-X, +Y) so it stays strictly <= pole_x < -27.45!
    pts_bot = [
        (pole_x - 0.04, pole_y, fz0),
        (pole_x - 0.65, pole_y + 0.22, fz0 + 0.04),
        (pole_x - 1.30, pole_y + 0.06, fz0 - 0.03),
        (pole_x - 1.92, pole_y + 0.26, fz0 + 0.02),
    ]
    pts_top = [(px, py, pz + fh) for px, py, pz in pts_bot]
    faces = []
    for i in range(3):
        faces.append((i, i + 1, 4 + i + 1, 4 + i))

    root.mesh(pts_bot + pts_top, faces, flag_mat, smooth=True)


def _build_west_granite_podium(root, p):
    """1A. Forward 3F Flamed-Grey Granite Commercial Podium (浦发银行 / 全聚德, x in [-52,-27.48])."""
    x0, x1 = -52.0, -28.05  # Main wall at -28.05; pilasters/cornice/emblem reach <= -27.48 < -27.40!
    y0, y1 = -38.0, 35.8
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w_x, l_y = x1 - x0, y1 - y0
    z_top = 13.75
    h = z_top - Z0

    # Main flamed-grey granite commercial volume + multi-stepped classical granite cornice
    # Separate upper stone body and recessed stalls. Leave an actual 3.2 m
    # ground-floor reveal at the glazed plinth, not glass over a solid wall.
    root.box((cx, cy, (4.43+z_top)*.5), (w_x, l_y, z_top-4.43), p["granite_mid"])
    root.box((cx-1.6, cy, (Z0+4.43)*.5), (w_x-3.2, l_y, 4.43-Z0), p["interior_dark"])
    root.box((cx + 0.14, cy, 12.95), (w_x + 0.36, l_y + 0.40, 0.44), p["granite_dark"])
    root.box((cx + 0.22, cy, 13.48), (w_x + 0.54, l_y + 0.60, 0.54), p["granite_light"])
    root.box((cx, cy, 4.55), (w_x + 0.26, l_y + 0.24, 0.34), p["granite_light"])

    # 7 Structural Bays along East frontage (y in [-36.2, +35.0]); central bay idx=4 is Quanjude portal!
    bay_edges = [-36.2, -26.0, -15.8, -5.6, 5.8, 15.6, 25.4, 35.2]
    east_s = root.child((x1, 0.0, 0.0), 0.5 * math.pi)
    for b_i in range(len(bay_edges) - 1):
        ya, yb = bay_edges[b_i], bay_edges[b_i + 1]
        ym, bw = 0.5 * (ya + yb), yb - ya
        # Broad grey granite structural pilaster at bay boundary
        east_s.box((ya, -0.14, Z0 + 0.5 * h), (1.40, 0.28, h - 0.5), p["granite_light"])
        if b_i==4:
            continue
        # Split the ground-floor openings into a centre lobby and two displays.
        bay=east_s.child((ym,0.,Z0))
        bay.box((-.5*bw,1.61,2.06),(1.33,3.24,4.12),p["granite_mid"])
        for sign in (-1,1):
            bay.box((sign*1.20,.82,1.69),(.075,.14,3.36),p["silver_metal"])
            bay.box((sign*.096,.71,1.10),(.044,.072,.79),p["canopy_bronze"])
        bay.box((0.,.82,1.34),(.06,.12,2.68),p["fascia_charcoal"])
        bay.box((0.,.82,2.68),(2.4,.12,.09),p["fascia_charcoal"])
        _quad_face(bay,0.,.78,0.,bw-1.3,3.35,p["clear_glass"])
        bay.box((0.,.46,.043),(bw-1.35,.87,.086),p["granite_light"])
        bay.box((0.,1.58,3.42),(bw-1.36,3.26,.14),p["granite_dark"])
        for sign in (-1,1):
            offset = (bw*.5-.69+1.2)*.5
            width=bw*.5-1.92
            if b_i in (0,5):
                display(bay.child((sign*offset,.95,0.)),width,2*b_i+int(sign>0),
                        p["silver_metal"],p["sign_white"],p["tile_sand"],
                        (p["med_red"],p["bill_dark"],p["comfort_cream"],p["med_gold"]),clear_depth=2.25)
            else:
                # Teller windows and counters behind the two banks.
                bay.box((sign*offset,2.,.55),(width-.05,.67,1.1),p["tile_sand_trim"])
                bay.box((sign*offset,1.62,1.09),(width,.12,.12),p["granite_dark"])
                bay.box((sign*offset,1.73,2.38),(width-.24,.11,.37),p["spd_navy" if b_i>1 else "spd_red"])
                bay.box((sign*offset,1.65,3.29),(width*.69,.15,.05),p["sign_white"])

        # 2F-3F 4x4 white-mullioned dark-olive reflective glass window grid (Z = 4.95 .. 12.35 m)
        win_w = bw - 1.85
        win_z0, win_h = 4.95, 7.35
        _quad_face(east_s, ym, -0.02, win_z0, win_w, win_h, p["olive_glass"])
        for c_k in range(5):
            ux = ym - 0.5 * win_w + c_k * (win_w / 4.0)
            east_s.box((ux, -0.06, win_z0 + 0.5 * win_h), (0.11, 0.12, win_h + 0.1), p["mullion_white"])
        for r_k in range(5):
            rz = win_z0 + r_k * (win_h / 4.0)
            east_s.box((ym, -0.06, rz), (win_w + 0.12, 0.12, 0.11), p["mullion_white"])

    east_s.box((bay_edges[-1], -0.14, Z0 + 0.5 * h), (1.40, 0.28, h - 0.5), p["granite_light"])
    # Pair of rooftop/ledge white HVAC equipment boxes visible on lower-left of YYC_01_facade
    for hy in (-32.5, -28.0):
        root.box((-28.55, hy, 5.35), (0.95, 2.10, 1.35), p["ac_white"])
        east_s.box((hy, -0.05, 5.35), (1.75, 0.10, 1.05), p["ac_grille"])

    # The F/R pair distinguishes the southern Bank of Beijing door from
    # SPD to its north. Keep Quanjude on the separate raised central bay.
    for ya,yb,surface,letters,label in (
        (-36.9,-26.3,"bill_dark","med_gold","宝 岛 眼 镜"),
        (-26.1,-15.85,"sign_white","spd_red","北京银行  BANK OF BEIJING"),
        (-15.7,4.45,"spd_navy","sign_white","浦发银行   SPD BANK")):
        u=(ya+yb)*.5
        east_s.box((u,.16,4.00),(yb-ya,.88,.9),p[surface])
        east_s.text_3d(label,(u,-.292,4.0),.565,p[letters],max_width=yb-ya-1.3,depth=.04)
        east_s.box((u,-.31,3.54),(yb-ya+.04,.21,.065),p["silver_metal"])
    for mid,width in ((-37.12,1.74),(5.78,1.36),(35.2,1.28)):
        east_s.box((mid,1.59,2.2),(width,3.22,4.11),p["granite_mid"])

    # --- Central Stepped Granite Portal Pier, 4.0 m Circular 全聚德 Medallion & 3 Roof Flags ---
    port_ym, port_w = 10.7, 9.8  # y in [+5.8, +15.6]
    root.box((-29.0, port_ym,9.25), (2.35, port_w, 10.8), p["granite_light"])
    for x in (-3.6,-1.25,0.,1.25,3.6):
        east_s.box((port_ym+x,.26,1.94),(.11,.14,3.29),p["canopy_bronze"])
    east_s.box((port_ym,.97,2.17),(7.46,.18,.12),p["sign_white"])
    # Stepped fluted side moldings keeping max X <= -27.50
    for sy in (-1.0, 1.0):
        root.box((-27.82, port_ym + sy * 4.25, Z0 + 7.25), (0.36, 1.15, 14.50), p["granite_mid"])
    root.box((-28.85, port_ym, 14.55), (2.60, port_w + 0.70, 0.45), p["granite_dark"])

    # Overhanging bronze-gold Quanjude entrance canopy & recessed glass restaurant lobby
    root.box((-28.55, port_ym, 3.88), (1.95, 10.6, 0.32), p["canopy_bronze"])
    _quad_face(east_s, port_ym, 0.30, Z0 + 0.15, 7.6, 3.45, p["clear_glass"])
    east_s.box((port_ym, -0.10, 3.55), (8.4, 0.22, 0.38), p["med_red"])

    # Sculpted 4.0 m-diameter colorful circular 全聚德 medallion ring at Z = +9.05 m (max X = -27.49!)
    cz_med = 9.05
    root.cylinder((-27.84, port_ym, cz_med), (-27.64, port_ym, cz_med), 2.04, p["med_gold"], segments=28)
    root.cylinder((-27.66, port_ym, cz_med), (-27.56, port_ym, cz_med), 1.82, p["med_red"], segments=28)
    root.cylinder((-27.58, port_ym, cz_med), (-27.52, port_ym, cz_med), 1.48, p["med_blue"], segments=28)
    east_s.box((port_ym, -0.54, cz_med), (2.85, 0.06, 0.92), p["med_red"])
    east_s.text_3d("全聚德", (port_ym, -0.56, cz_med + 0.02), 0.74, p["med_gold"], max_width=2.65, depth=0.04)

    # 3 Rooftop Flagpoles (Z = +14.6 .. +19.2 m): center bright crimson Chinese flag + 2 white flags
    _waving_flag(root, -28.15, port_ym - 2.35, 14.55, 18.75, p["flag_white"], p["silver_metal"])
    _waving_flag(root, -28.10, port_ym, 14.55, 19.35, p["flag_red"], p["silver_metal"])
    _waving_flag(root, -28.15, port_ym + 2.35, 14.55, 18.75, p["flag_white"], p["silver_metal"])

    # --- North Corner Stepped Atrium & Golden-Yellow Framed Billboard (y in [+35.8, +60.0], H = 16.2 m) ---
    nc_y0, nc_y1 = 35.8, 60.0
    nc_ym, nc_ly = 0.5 * (nc_y0 + nc_y1), nc_y1 - nc_y0
    nc_h = 16.05
    root.box((-39.9, nc_ym, Z0 + 0.5 * nc_h), (23.7, nc_ly, nc_h), p["granite_light"])
    root.box((-39.8, nc_ym, Z0 + nc_h + 0.24), (24.1, nc_ly + 0.5, 0.48), p["granite_dark"])

    # Fine-mullioned multi-story glass curtain-wall bay (y in [+36.6, +48.0], Z = +4.6 .. +15.1 m)
    _quad_face(east_s, 42.3, -0.04, 4.65, 11.2, 10.45, p["olive_glass"])
    for gx in range(37, 49, 2):
        east_s.box((float(gx), -0.09, 9.88), (0.08, 0.14, 10.50), p["silver_metal"])
    for gz in (4.65, 7.25, 9.85, 12.45, 15.10):
        east_s.box((42.3, -0.09, gz), (11.3, 0.14, 0.09), p["silver_metal"])

    # Large golden-yellow rectangular frame billboard (y in [+49.2, +58.8], Z = +5.4 .. +14.9 m)
    bb_ym, bb_w = 54.0, 9.6
    bb_zm, bb_h = 10.15, 9.5
    east_s.box((bb_ym, -0.22, bb_zm), (bb_w, 0.36, bb_h), p["bill_yellow"])
    east_s.box((bb_ym, -0.32, bb_zm), (bb_w - 1.15, 0.22, bb_h - 1.15), p["bill_dark"])
    east_s.text_3d("蓝调国际", (bb_ym, -0.44, bb_zm + 1.2), 1.05, p["med_gold"], max_width=7.4, depth=0.05)
    east_s.text_3d("SPA · 养生会馆", (bb_ym, -0.44, bb_zm - 1.1), 0.68, p["sign_white"], max_width=7.6, depth=0.04)


def _curved_balcony_stack(scope, u_center, z_base, floors, f_h, width, proj_d, apron_mat, trim_mat, rail_mat, door_mat):
    """Vertical stack of 5-facet curved projecting half-round balconies on a -Y-facing scope."""
    n_seg = 5
    pts_arc = [
        (
            u_center - 0.5 * width * math.cos(math.pi * i / n_seg),
            -proj_d * math.sin(math.pi * i / n_seg),
        )
        for i in range(n_seg + 1)
    ]
    for f in range(floors):
        zf = z_base + f * f_h
        # Recessed dark sliding glass balcony door on main wall
        _quad_face(scope, u_center, -0.03, zf + 0.16, width * 0.72, f_h - 0.42, door_mat)
        # Floor slab & curved solid lower spandrel apron + curved dark metal top handrail
        scope.prism(pts_arc, zf, zf + 0.18, trim_mat)
        for i in range(n_seg):
            ax, ay = pts_arc[i]
            bx, by = pts_arc[i + 1]
            # Outward quad for solid curved balcony apron (zf + 0.18 .. zf + 1.06)
            scope.quad((ax, ay, zf + 0.18), (bx, by, zf + 0.18), (bx, by, zf + 1.06), (ax, ay, zf + 1.06), apron_mat)
            scope.beam((ax, ay, zf + 1.20), (bx, by, zf + 1.20), 0.07, 0.07, rail_mat)


def _build_west_highrise_towers(root, p):
    """1B-1D. SW 24F 1990s Tower, NW 25F Comfort Suites Balcony Tower & Mid-West 22F Towers."""
    # --- 1B) SW 24-Story 1990s High-Rise Residential Tower (x in [-84.0,-46.8], y in [-46.0,-7.0], H=82 m) ---
    rng_sw = Random(6101)
    sw_x0, sw_x1 = -84.0, -46.8
    sw_y0, sw_y1 = -46.0, -7.0
    sw_cx, sw_cy = 0.5 * (sw_x0 + sw_x1), 0.5 * (sw_y0 + sw_y1)
    sw_w, sw_l = sw_x1 - sw_x0, sw_y1 - sw_y0
    sw_h = 81.85  # Z = +0.15 .. +82.0 m (24 stories)
    sw_flrs = 24
    sw_fh = (sw_h - 4.8) / sw_flrs  # 3.21 m

    # Articulated stepped 1990s ceramic-tile residential mass
    root.box((sw_cx, sw_cy, Z0 + 0.5 * sw_h), (sw_w, sw_l - 6.0, sw_h), p["tile_sand"])
    root.box((sw_cx - 3.5, sw_cy, Z0 + 0.5 * (sw_h - 1.5)), (sw_w - 7.0, sw_l, sw_h - 1.5), p["tile_sand"])
    root.box((sw_cx, sw_cy, Z0 + sw_h + 0.25), (sw_w + 0.6, sw_l - 5.4, 0.50), p["tile_sand_trim"])
    root.box((sw_cx - 2.0, sw_cy, Z0 + sw_h + 1.8), (14.0, 15.0, 2.8), p["tile_sand"])

    # Full-height curved 5-facet teal-green glass sun-room bay-window column on East face (y in [-24.2, -16.6])!
    sw_east = root.child((sw_x1, sw_cy, 0.0), 0.5 * math.pi)
    bay_u = -20.4 - sw_cy  # +6.1 m in sw_east local X
    bay_w, bay_proj = 7.6, 1.65
    arc_pts = [
        (bay_u - 0.5 * bay_w * math.cos(math.pi * i / 5.0), -bay_proj * math.sin(math.pi * i / 5.0))
        for i in range(6)
    ]
    for f in range(3, sw_flrs):
        zf = Z0 + 4.8 + f * sw_fh
        sw_east.prism(arc_pts, zf, zf + 0.82, p["tile_sand_trim"])
        for i in range(5):
            ax, ay = arc_pts[i]
            bx, by = arc_pts[i + 1]
            sw_east.box((ax,ay,zf+.41+.5*sw_fh),(.066,.082,sw_fh-.82),p["silver_metal"])
            sw_east.beam((ax,ay,zf+1.58),(bx,by,zf+1.58),.062,.046,p["tile_sand_trim"])
            sw_east.quad((ax, ay, zf + 0.82), (bx, by, zf + 0.82), (bx, by, zf + sw_fh), (ax, ay, zf + sw_fh), p["sunroom_teal"])

    # Punched dark apartment windows + staggered white 3D split-AC condenser boxes on East & North faces
    for s_scope, cols in (
        (sw_east, (-12.5, -7.8, -3.2, 12.2, 15.6)),
        (root.child((sw_cx - 3.5, sw_y1, 0.0), math.pi), (-11.0, -5.5, 0.0, 5.5, 11.0)),
    ):
        for cu in cols:
            for f in range(3, sw_flrs):
                zf = Z0 + 4.8 + f * sw_fh
                _quad_face(s_scope, cu, -0.04, zf + 0.92, 2.05, 1.58, p["win_dark"])
                s_scope.box((cu, -0.08, zf + 0.84), (2.22, 0.16, 0.12), p["tile_sand_trim"])
                # Rhythmic staggered white outdoor AC condenser boxes with dark fan grilles!
                if rng_sw.random() < 0.62:
                    ac_x = cu + (1.48 if f % 2 == 0 else -1.48)
                    s_scope.box((ac_x, -0.22, zf + 1.05), (0.82, 0.36, 0.56), p["ac_white"])
                    _quad_face(s_scope, ac_x - 0.12, -0.41, zf + 0.86, 0.38, 0.38, p["ac_grille"])

    # --- 1C) NW 25-Story Landmark Balcony Hotel/Residential Tower (凯富全套房酒店: x in [-79,-45.5], y in [+25,+57.5]) ---
    nw_x0, nw_x1 = -79.0, -45.5
    nw_y0, nw_y1 = 25.0, 57.5
    nw_cx, nw_cy = 0.5 * (nw_x0 + nw_x1), 0.5 * (nw_y0 + nw_y1)
    nw_w, nw_l = nw_x1 - nw_x0, nw_y1 - nw_y0
    z_nw_base = 13.60
    z_crown0 = 79.20
    z_nw_top = 88.50
    balc_flrs = 21
    balc_fh = (z_crown0 - 14.95) / balc_flrs  # 3.06 m

    # Main cream-ivory shaft (Z = 13.60 .. 79.20 m)
    shaft_h = z_crown0 - z_nw_base
    root.box((nw_cx, nw_cy, z_nw_base + 0.5 * shaft_h), (nw_w, nw_l, shaft_h), p["comfort_cream"])

    # Top 3-story warm terracotta-brown stepped crown & rounded NE corner turret (Z = 79.20 .. 88.50 m)!
    crown_h = z_nw_top - 1.1 - z_crown0
    root.box((nw_cx, nw_cy, z_crown0 + 0.5 * crown_h), (nw_w + 0.45, nw_l + 0.45, crown_h), p["comfort_crown"])
    root.box((nw_cx, nw_cy, z_nw_top - 0.85), (nw_w + 1.15, nw_l + 1.15, 0.58), p["tile_sand_trim"])
    # Rounded cylindrical NE corner turret drum (prominent top-right crown in YYC_01_facade!)
    tur_x, tur_y = nw_x1 - 2.6, nw_y1 - 2.6
    root.cylinder((tur_x, tur_y, z_crown0 - 0.4), (tur_x, tur_y, z_nw_top + 0.35), 4.05, p["comfort_crown"], segments=18)
    root.cylinder((tur_x, tur_y, z_nw_top + 0.15), (tur_x, tur_y, z_nw_top + 0.65), 4.35, p["tile_sand_trim"], segments=18)
    root.box((nw_cx - 2.0, nw_cy - 1.5, z_nw_top + 0.85), (12.5, 13.0, 2.20), p["comfort_cream"])

    # East face (x = -45.5, facing +X): 2 central 21-story curved balcony stacks + NE corner curved balcony stack
    nw_east = root.child((nw_x1, nw_cy, 0.0), 0.5 * math.pi)
    for bu, bw in ((-9.2, 3.8), (-3.8, 3.8), (12.8, 3.6)):
        _curved_balcony_stack(
            nw_east, bu, 14.95, balc_flrs, balc_fh, bw, 1.38,
            p["comfort_crown"], p["comfort_cream"], p["comfort_rail"], p["win_dark"],
        )
    # Recessed bedroom windows & crown windows on East face
    for wu in (-13.6, 0.8):
        for f in range(balc_flrs):
            zf = 14.95 + f * balc_fh
            _quad_face(nw_east, wu, -0.04, zf + 0.90, 1.85, 1.52, p["win_dark"])
    for cf in range(3):
        cz = z_crown0 + 0.75 + cf * 2.60
        for wu in (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5):
            _quad_face(nw_east, wu, -0.26, cz, 1.95, 1.45, p["win_dark"])

    # Vertical Red 3D Characters "凯富全套房酒店" on broad plain NE cream pier of East face (y ~ +47.5, Z = 63.8..80.0 m)
    sign_u = 47.5 - nw_cy  # +6.25 m in nw_east
    for idx, ch in enumerate("凯富全套房酒店"):
        zc = 79.8 - idx * 2.65
        nw_east.text_3d(ch, (sign_u, -0.26, zc), 2.02, p["sign_red"], max_width=2.3, depth=0.16)
    nw_east.text_3d("COMFORT", (-3.5, -0.62, z_nw_top + 0.35), 1.35, p["sign_white"], max_width=10.5, depth=0.12)

    # South face (y = +25.0, facing -Y, prominent in YYC_01_facade!): 2 21-story curved balcony stacks + windows
    nw_south = root.child((nw_cx, nw_y0, 0.0), 0.0)
    for bu in (-6.8, 4.2):
        _curved_balcony_stack(
            nw_south, bu, 14.95, balc_flrs, balc_fh, 3.8, 1.35,
            p["comfort_crown"], p["comfort_cream"], p["comfort_rail"], p["win_dark"],
        )
    for wu in (-12.5, -1.3, 9.8, 13.6):
        for f in range(balc_flrs):
            zf = 14.95 + f * balc_fh
            _quad_face(nw_south, wu, -0.04, zf + 0.90, 1.90, 1.52, p["win_dark"])
    for cf in range(3):
        cz = z_crown0 + 0.75 + cf * 2.60
        for wu in (-11.5, -5.8, 0.0, 5.8, 11.5):
            _quad_face(nw_south, wu, -0.26, cz, 1.95, 1.45, p["win_dark"])

    # --- 1D) Mid-West 22F Background Towers peeking above Quanjude podium & flags in YYC_01_facade! ---
    for bx0, bx1, by0, by1, z_wall in ((-126.0, -92.0, 1.0, 31.0, 72.5), (-124.0, -95.0, -34.0, -8.0, 68.0)):
        bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
        bw, bl = bx1 - bx0, by1 - by0
        root.box((bcx, bcy, Z0 + 0.5 * z_wall), (bw, bl, z_wall), p["comfort_cream"])
        root.box((bcx, bcy, Z0 + z_wall + 0.25), (bw + 0.8, bl + 0.8, 0.50), p["mullion_white"])
        _hipped_roof(root, bcx, bcy, Z0 + z_wall + 0.50, bw + 1.1, bl + 1.1, 3.40, p["roof_terracotta"], soffit_mat=p["mullion_white"])
        bs = root.child((bx1, bcy, 0.0), 0.5 * math.pi)
        for f in range(4, 22):
            zf = Z0 + f * (z_wall / 22.5)
            for cu in (-0.30 * bl, -0.10 * bl, 0.10 * bl, 0.30 * bl):
                _quad_face(bs, cu, -0.04, zf, 2.1, 1.55, p["win_dark"])


def _build_east_hotel_and_office_complex(root, p):
    """2A-2C. East 4F Stone Podium, 17F Charcoal Egg-Crate Hotel & 24F Office Tower w/ Pale Stone Spine."""
    # --- 2A) 4-Story Pale-Grey Stone Hotel/Commercial Podium (x in [+29.85,+64.0], y in [+4.0,+82.0], H=18.2 m) ---
    px0, px1 = 29.85, 64.0  # Keeps protruding fascia & 3D text strictly >= +29.58 > +29.40!
    py0, py1 = 4.0, 82.0
    pcx, pcy = 0.5 * (px0 + px1), 0.5 * (py0 + py1)
    pw, pl = px1 - px0, py1 - py0
    ph = 18.05  # Z = +0.15 .. +18.20 m

    root.box((pcx, pcy, Z0 + 0.5 * ph), (pw, pl, ph), p["east_stone"])
    root.box((pcx, pcy, Z0 + ph + 0.22), (pw + 0.30, pl + 0.30, 0.44), p["granite_light"])

    # South facade (y = +4.0, facing -Y toward Main!) & West SW wing (y in [+4, +34]): 3-tier recessed dark window grid
    pod_south = root.child((pcx, py0, 0.0), 0.0)
    for tier_z in (2.2, 6.8, 11.2):
        for ux in (-9.5, -1.5, 6.5, 13.5):
            pod_south.box((ux, 0.25, tier_z + 1.55), (5.6, 0.45, 2.95), p["interior_dark"])
            _quad_face(pod_south, ux, -0.04, tier_z + 0.1, 5.4, 2.80, p["eggcrate_glass"])
    # Glassy 4F corner penthouse meeting box at SW corner (Z = 14.5 .. 18.1 m, visible in YYC_01_axis right!)
    _quad_face(pod_south, -6.5, -0.05, 14.55, 18.5, 3.35, p["olive_glass"])

    pod_west = root.child((px0, pcy, 0.0), -0.5 * math.pi)
    for tier_z in (2.2, 6.8, 11.2):
        for uy in (18.5, 26.5, 34.5):  # South half of West face
            pod_west.box((uy, 0.28, tier_z + 1.45), (5.4, 0.48, 2.85), p["interior_dark"])
            _quad_face(pod_west, uy, -0.04, tier_z + 0.1, 5.2, 2.80, p["eggcrate_glass"])
    for uy in (-30.0, -22.0, -14.0, -6.0, 2.0, 10.0):
        pod_west.box((uy, 0.28, 14.85), (5.4, 0.48, 3.10), p["interior_dark"])
        _quad_face(pod_west, uy, -0.04, 13.35, 5.2, 3.00, p["eggcrate_glass"])
    _quad_face(pod_west, 26.5, -0.05, 14.55, 22.0, 3.35, p["olive_glass"])

    # Vertical gold restaurant characters "金鼎轩" on SW corner stone pier (x=32.2, y=3.95 facing -Y & x=29.55 facing -X)
    for idx, ch in enumerate("金鼎轩"):
        pod_south.text_3d(ch, (-14.2, -0.04, 11.4 - idx * 2.1), 1.48, p["med_gold"], max_width=1.8, depth=0.08)
        pod_west.text_3d(ch, (35.2, -0.04, 11.4 - idx * 2.1), 1.38, p["med_gold"], max_width=1.7, depth=0.06)

    # Double-height colonnaded dark-glass hotel drop-off entrance (y in [+36.0, +74.0]) + gold fascia
    root.box((33.5, 55.0, Z0 + 5.10), (7.2, 36.0, 10.20), p["interior_dark"])
    _quad_face(pod_west, -12.0, 1.45, Z0 + 0.25, 35.0, 9.60, p["eggcrate_glass"])
    for col_y in range(38, 75, 6):
        root.box((30.35, float(col_y), Z0 + 5.10), (1.35, 1.35, 10.20), p["east_stone"])
    # Dark charcoal fascia band at Z = 10.4 .. 12.1 m with gold hotel title
    pod_west.box((-12.0, -0.06, 11.25), (37.5, 0.20, 1.65), p["fascia_charcoal"])
    pod_west.text_3d(
        "GRAND METRO PARK HOTEL · 名人国际大酒店",
        (-12.0, -0.17, 11.25),
        0.92,
        p["med_gold"],
        max_width=35.0,
        depth=0.06,
    )

    # --- 2B) 17-Story Dark Charcoal-Brown Egg-Crate Hotel Main Wing (x in [+41,+78], y in [+26,+90], Z=18..69.5 m) ---
    hx0, hx1 = 41.0, 78.0
    hy0, hy1 = 26.0, 90.0
    hcx, hcy = 0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1)
    hw, hl = hx1 - hx0, hy1 - hy0
    z_hb = 18.0
    z_ht = 69.5
    hh = z_ht - z_hb
    h_flrs = 14
    h_fh = hh / h_flrs  # 3.68 m

    root.box((hcx, hcy, z_hb + 0.5 * hh), (hw - 0.5, hl - 0.5, hh), p["eggcrate_glass"])
    root.box((hcx, hcy, z_ht + 0.40), (hw + 0.8, hl + 0.8, 0.80), p["eggcrate_brown"])
    root.box((hcx + 2.0, hcy, z_ht + 1.95), (18.0, 34.0, 2.30), p["eggcrate_brown"])

    # Deep-set dark warm-charcoal egg-crate pilaster & spandrel grid (14 bays x 14 upper floors!)
    for fx, fy, span, yaw, nb in (
        (hx0, hcy, hl, -0.5 * math.pi, 14),
        (hcx, hy0, hw, 0.0, 8),
        (hx1, hcy, hl, 0.5 * math.pi, 14),
        (hcx, hy1, hw, math.pi, 8),
    ):
        hs = root.child((fx, fy, 0.0), yaw)
        pitch = span / nb
        for j in range(nb + 1):
            uj = -0.5 * span + j * pitch
            pw_j = 1.15 if j in (0, nb) else 0.72
            hs.box((uj, -0.18, z_hb + 0.5 * hh), (pw_j, 0.62, hh), p["eggcrate_brown"])
        for f in range(h_flrs + 1):
            zf = z_hb + f * h_fh
            hs.box((0.0, -0.16, zf), (span + 0.2, 0.56, 0.92), p["eggcrate_brown"])

    # --- 2C) 24-Story Charcoal Glass & Pale-Stone-Spine Office Tower (x in [+44,+84], y in [+94,+136], H=86.5 m) ---
    ox0, ox1 = 44.0, 84.0
    oy0, oy1 = 94.0, 136.0
    ocx, ocy = 0.5 * (ox0 + ox1), 0.5 * (oy0 + oy1)
    ow, ol = ox1 - ox0, oy1 - oy0
    oh = 86.35  # Z = +0.15 .. +86.50 m

    root.box((ocx, ocy, Z0 + 0.5 * oh), (ow, ol, oh), p["office_charcoal"])
    root.box((ocx, ocy, Z0 + oh + 0.30), (ow + 0.6, ol + 0.6, 0.60), p["silver_metal"])
    # Sleek vertical silver curtain-wall mullions & horizontal floor bands
    for fx, fy, span, yaw in (
        (ox0, ocy, ol, -0.5 * math.pi),
        (ocx, oy0, ow, 0.0),
        (ocx, oy1, ow, math.pi),
    ):
        os_s = root.child((fx, fy, 0.0), yaw)
        n_m = max(8, round(span / 2.1))
        for j in range(n_m + 1):
            um = -0.5 * span + j * (span / n_m)
            os_s.box((um, -0.09, Z0 + 0.5 * oh), (0.12, 0.20, oh), p["silver_metal"])
        for f in range(1, 24):
            os_s.box((0.0, -0.06, Z0 + f * 3.60), (span, 0.14, 0.22), p["fascia_charcoal"])

    # Signature Tall Pale-Grey SW Vertical Stone Shear-Wall Spine (x in [+43.6,+56.6], y in [+93.4,+97.0], Z=0.15..82.5 m)
    sp_cx, sp_w = 50.1, 13.0
    sp_h = 82.35
    root.box((sp_cx, 95.2, Z0 + 0.5 * sp_h), (sp_w, 3.8, sp_h), p["east_spine"])
    spine_south = root.child((sp_cx, 93.28, 0.0), 0.0)
    # Dark bronze corporate crown logo + vertical characters facing -Y directly toward Main (YYC_01_axis)!
    spine_south.box((0.0, -0.04, 75.8), (2.4, 0.12, 2.2), p["sign_bronze"])
    spine_south.text_3d("PARK PLAZA", (0.0, -0.05, 73.2), 0.92, p["sign_bronze"], max_width=9.5, depth=0.10)
    for idx, ch in enumerate("名人国际大酒店"):
        spine_south.text_3d(ch, (0.0, -0.05, 69.5 - idx * 2.85), 1.95, p["sign_bronze"], max_width=2.5, depth=0.14)


def _receding_res_tower(root, p, x0, x1, y0, y1, floors, z_top, main_key, stripe_key, seed=0):
    """High-rise Beijing residential tower with alternating vertical bays & stepped crown."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, l = x1 - x0, y1 - y0
    h = z_top - Z0
    f_h = (h - 3.6) / floors

    root.box((cx, cy, Z0 + 0.5 * h), (w, l, h), p[main_key])
    # Stepped classical residential crown & penthouse
    root.box((cx, cy, z_top + 0.28), (w + 0.9, l + 0.9, 0.56), p["north_cream"])
    root.box((cx, cy, z_top + 1.55), (0.54 * w, 0.54 * l, 2.00), p[stripe_key])
    _hipped_roof(root, cx, cy, z_top + 2.55, 0.60 * w, 0.60 * l, 1.85, p["roof_terracotta"], soffit_mat=p["north_cream"])

    for fx, fy, span, yaw in (
        (x0, cy, l, -0.5 * math.pi),
        (x1, cy, l, 0.5 * math.pi),
        (cx, y0, w, 0.0),
        (cx, y1, w, math.pi),
    ):
        s = root.child((fx, fy, 0.0), yaw)
        n_cols = max(3, round((span - 2.4) / 4.2))
        pitch = (span - 2.4) / n_cols
        for sgn in (-1.0, 1.0):
            s.box((sgn * (0.5 * span - 0.75), -0.14, Z0 + 0.5 * h), (1.50, 0.30, h), p["north_cream"])
        for j in range(n_cols):
            uc = -0.5 * (span - 2.4) + (j + 0.5) * pitch
            if j % 2 == 1:
                s.box((uc, -0.24, Z0 + 0.5 * h), (pitch * 0.70, 0.48, h - 0.6), p[stripe_key])
            for f in range(1, floors + 1):
                zf = Z0 + 3.2 + (f - 1) * f_h
                _quad_face(
                    s, uc, -0.50 if j % 2 == 1 else -0.04, zf + 0.75,
                    pitch * 0.54, f_h - 1.05,
                    p["win_dark" if rng.random() > 0.2 else "olive_glass"],
                )


def _build_northern_and_rear_corridor(root, p):
    """3. Northern Avenue Receding Cream & Salmon-Terracotta Towers (y in [+68, +328]) + South Rear."""
    # West 4F Grey Commercial Podium (x in [-50.0, -28.5], y in [+68.0, +145.0], Z = +0.15 .. +15.0 m)
    wp_cx, wp_cy = -39.25, 106.5
    wp_w, wp_l, wp_h = 21.5, 77.0, 14.85
    root.box((wp_cx, wp_cy, Z0 + 0.5 * wp_h), (wp_w, wp_l, wp_h), p["north_grey"])
    root.box((wp_cx, wp_cy, Z0 + wp_h + 0.22), (wp_w + 0.5, wp_l + 0.5, 0.44), p["granite_light"])
    wp_east = root.child((-28.5, wp_cy, 0.0), 0.5 * math.pi)
    for f in range(3):
        zf = Z0 + 1.2 + f * 4.3
        for wy in range(-32, 36, 8):
            _quad_face(wp_east, float(wy), -0.04, zf, 5.8, 2.8, p["olive_glass"])

    # West Receding 19-23F Cream-Ivory Residential Towers (set back behind Comfort Suites so its curved balconies & red sign stand proud against sky!)
    west_towers = (
        (-82.0, -52.0, 96.0, 124.0, 9, 34.0),
        (-78.0, -46.0, 156.0, 190.0, 22, 75.5),
        (-76.0, -45.0, 206.0, 240.0, 20, 70.0),
        (-78.0, -46.0, 256.0, 294.0, 18, 65.0),
    )
    for idx, (x0, x1, y0, y1, flrs, zt) in enumerate(west_towers):
        _receding_res_tower(root, p, x0, x1, y0, y1, flrs, zt, "north_cream", "tile_sand", seed=6300 + idx)

    # East Receding 22-25F Salmon-Terracotta & Cream Vertical-Striped High-Rise Towers (安立路东侧红白竖条纹高层群!)
    east_towers = (
        (35.0, 70.0, 158.0, 188.0, 24, 78.5),
        (36.0, 72.0, 198.0, 228.0, 23, 76.0),
        (35.0, 70.0, 238.0, 268.0, 22, 73.5),
        (36.0, 72.0, 278.0, 310.0, 22, 72.0),
    )
    for idx, (x0, x1, y0, y1, flrs, zt) in enumerate(east_towers):
        _receding_res_tower(root, p, x0, x1, y0, y1, flrs, zt, "north_salmon", "north_cream", seed=6400 + idx)

    # Far-north flanking horizon blocks (strictly x <= -28.5 and x >= +30.5 so Anli Rd [-27.4,+29.4] stays 100% open!)
    root.box((-45.0, 312.0, Z0 + 15.0), (32.0, 28.0, 30.0), p["north_grey"])
    root.box((48.0, 321.0, Z0 + 16.0), (34.0, 16.0, 32.0), p["north_cream"])

    # South-rear flanking context blocks (y in [-124, -62]) for realistic rear glass reflections
    _receding_res_tower(root, p, -76.0, -36.0, -118.0, -68.0, 16, 56.0, "tile_sand", "north_cream", seed=6501)
    _receding_res_tower(root, p, 36.0, 76.0, -114.0, -62.0, 15, 52.0, "east_stone", "north_grey", seed=6502)


def build_blocks(ir, root):
    """Assemble Anli Rd BRT corridor podiums and Huizhong Beili high-rises for BJ03 B06 anli."""
    p = _palette(ir)
    _build_parcel_grounds(root, p)
    _build_west_granite_podium(root, p)
    _build_west_highrise_towers(root, p)
    _build_east_hotel_and_office_complex(root, p)
    _build_northern_and_rear_corridor(root, p)


build = build_blocks
