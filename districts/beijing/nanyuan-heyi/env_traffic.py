"""Roadside utility poles, overhead wires, bus shelter, winter trees & grounded 2020 traffic for F02 `nanyuan-heyi`."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import CX_EAST_MAIN, CX_WEST_MAIN, interp_cx, w2l


def _utility_pole(root, conc_mat, steel_mat, wx: float, wy: float, with_strut: bool = False):
    """Concrete roadside utility/telecom pole with twin cross-arms & cable bundle (`S16_facade` priority feature!)."""
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.6), 0.15, conc_mat, 10, r2=0.105)
    for z_arm in (7.85, 8.85):
        p.box((0.0, 0.0, z_arm), (1.75, 0.10, 0.10), steel_mat)
        for dx_i in (-0.72, -0.26, 0.26, 0.72):
            p.cylinder((dx_i, 0.0, z_arm + 0.05), (dx_i, 0.0, z_arm + 0.22), 0.032, conc_mat, 6)
    # Dark telecom splice coil box at mid-height (`Z = 5.1 m`, clearly visible on both poles in `S16_facade`!)
    p.box((0.0, 0.0, 5.15), (0.48, 0.75, 0.42), steel_mat)
    if with_strut:
        p.cylinder((0.0, -0.10, 6.4), (0.35, -2.55, 0.0), 0.085, conc_mat, 8)


def _green_bus_shelter(root, frame_mat, glass_mat, green_ad, white_mat, wx: float, wy: float):
    """3-bay Beijing roadside bus shelter with green ad lightboxes (`S16_facade` right foreground across road!)."""
    lx, ly = w2l(wx, wy)
    s = root.child((lx, ly, 0.15), -math.pi * 0.5)
    s.box((0.0, 0.0, 2.76), (9.20, 1.55, 0.10), frame_mat)
    s.box((0.0, -0.05, 2.83), (9.00, 1.45, 0.04), glass_mat)
    for px in (-4.2, -1.4, 1.4, 4.2):
        s.cylinder((px, 0.45, 0.0), (px, 0.45, 2.74), 0.058, frame_mat, 8)
    for bx in (-2.8, 0.0, 2.8):
        s.box((bx, 0.45, 1.42), (2.25, 0.12, 1.78), frame_mat)
        s.box((bx, 0.37, 1.42), (2.08, 0.03, 1.60), green_ad)
    # Bus route totem pole at head of shelter
    s.cylinder((-5.1, -0.25, 0.0), (-5.1, -0.25, 2.65), 0.042, frame_mat, 8)
    s.box((-5.1, -0.25, 1.85), (0.52, 0.07, 1.35), white_mat)


def build_env(ir, root) -> None:
    pole_white = ir.mat("NYH_E_PoleWhite", "#e9ece7", kind="paint", rough=0.32, metal=0.20)
    conc_pole = ir.mat("NYH_E_PoleConc", "#8e8c86", rough=0.78)
    dark_steel = ir.mat("NYH_E_DarkSteel", "#262a2e", kind="metal", rough=0.45, metal=0.48)
    wire_dark = ir.mat("NYH_E_CableDark", "#202326", kind="metal", rough=0.50, metal=0.40)
    green_ad = ir.mat("NYH_E_BusAdGreen", "#3d6b35", kind="paint", rough=0.42, emit=0.18)
    sign_green = ir.mat("NYH_E_StreetNameGreen", "#1c6e42", kind="paint", rough=0.40)
    sign_white = ir.mat("NYH_E_SignWhite", "#f0efe9", kind="paint", rough=0.35)
    shelter_glass = ir.mat("NYH_E_ShelterGlass", "#5d7884", kind="glass", rough=0.12)
    bark = ir.mat("NYH_E_Bark", "#5a5146", rough=0.88)
    twig = ir.mat("NYH_E_Twig", "#6f6456", rough=0.84)

    # 1. Foreground Tall White Avenue Lamppost on median strip (`(-5169.3, -11039.8)`, `S16_facade` prominent left pole!)
    for wy_l in (-11039.8, -11082.0, -11124.0):
        lx_l, ly_l = w2l(interp_cx(CX_WEST_MAIN, wy_l) + 6.45, wy_l)
        root.cylinder((lx_l, ly_l, 0.15), (lx_l, ly_l, 10.8), 0.135, pole_white, 12, r2=0.075)
        root.beam((lx_l, ly_l, 10.3), (lx_l - 2.1, ly_l, 11.0), 0.06, 0.06, pole_white)
        root.beam((lx_l, ly_l, 10.3), (lx_l + 2.1, ly_l, 11.0), 0.06, 0.06, pole_white)

    # 2. East-Roadside Concrete Utility Poles, Traffic Signal & Overhead Cable Spans (`S16_facade` key anchor!)
    pole_ys = (-11012.0, -11034.2, -11060.5, -11083.5, -11112.0)
    pole_nodes = []
    for idx, wy_u in enumerate(pole_ys):
        wx_u = -5129.6
        _utility_pole(root, conc_pole, dark_steel, wx_u, wy_u, with_strut=(idx in (1, 3)))
        pole_nodes.append(w2l(wx_u, wy_u))
    for (x0, y0), (x1, y1) in zip(pole_nodes, pole_nodes[1:]):
        for z_w, dx_w in ((8.95, -0.45), (8.95, 0.45), (7.95, -0.35), (7.95, 0.35), (5.25, 0.05)):
            root.cylinder((x0 + dx_w, y0, z_w), (x1 + dx_w, y1, z_w), 0.016 if z_w > 6.0 else 0.028, wire_dark, 5, caps=False)

    # Pedestrian traffic light & green street-name sign at lane mouth (`(-5131.0, -11034.8)`, `S16_facade` left!)
    tx_l, ty_l = w2l(-5131.0, -11034.8)
    root.cylinder((tx_l, ty_l, 0.15), (tx_l, ty_l, 4.45), 0.075, dark_steel, 8)
    root.box((tx_l - 0.12, ty_l, 3.65), (0.24, 0.24, 0.92), dark_steel)
    sx_n, sy_n = w2l(-5128.5, -11039.8)
    root.cylinder((sx_n, sy_n, 0.15), (sx_n, sy_n, 2.55), 0.04, pole_white, 8)
    root.box((sx_n, sy_n, 2.38), (0.08, 1.18, 0.36), sign_green)
    root.text_3d("和义东里", (sx_n - 0.06, sy_n, 2.38), 0.20, sign_white, local_yaw=-math.pi * 0.5, max_width=1.0, depth=0.02)

    # 3. East-Side 3-Bay Green-Ad Bus Shelter (`(-5130.6, -11071.5)`, `S16_facade` right!)
    _green_bus_shelter(root, dark_steel, shelter_glass, green_ad, sign_white, -5130.6, -11071.5)

    # 4. Tall Bare Early-Spring/Winter Tree at lane corner (`(-5124.5, -11038.5)`) + Pruned Young Median Saplings!
    cx_t, cy_t = w2l(-5124.5, -11038.5)
    winter_street_tree(root.child((cx_t, cy_t, 0.15)), Random(26501), bark, twig, scale=1.28, fine_branches=True, trunk_sides=14)
    # Pruned young saplings in foreground median strip (`S16_facade` right behind the white sedan!)
    for idx, wy_s in enumerate((-11056.0, -11049.2, -11036.0, -11026.0, -11066.0)):
        sx_m, sy_m = w2l(interp_cx(CX_WEST_MAIN, wy_s) + 6.55, wy_s)
        root.cylinder((sx_m, sy_m, 0.17), (sx_m, sy_m, 1.38), 0.052, bark, 7, r2=0.038)
        for ang, dx_b, dy_b in ((0.4, 0.22, 0.28), (-0.4, -0.20, -0.26), (1.1, 0.15, -0.22)):
            root.cylinder((sx_m, sy_m, 1.25), (sx_m + dx_b, sy_m + dy_b, 1.78), 0.024, twig, 6, r2=0.014)

    for idx, wy_r in enumerate((-11018.0, -11096.0, -11116.0, -11138.0)):
        ex_t, ey_t = w2l(-5129.0, wy_r)
        winter_street_tree(root.child((ex_t, ey_t, 0.15)), Random(26520 + idx), bark, twig, scale=0.95)
        wx_t, wy_wt = w2l(interp_cx(CX_WEST_MAIN, wy_r) - 6.45, wy_r)
        winter_street_tree(root.child((wx_t, wy_wt, 0.15)), Random(26540 + idx), bark, twig, scale=0.96)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="NYH_T_")

    # Directions (`traffic.car / cycle / pedestrian` face local +X):
    sb_yaw = -math.pi * 0.5 + 0.038   # Southbound (~178 deg, right-to-left across `S16_facade`!)
    nb_yaw = math.pi * 0.5 + 0.038    # Northbound (~358 deg, left-to-right across far carriageway!)
    east_yaw = 0.0                    # Facing East into supermarket forecourt
    west_yaw = math.pi                # Facing West toward Nanyuan Rd

    # 1. Two Iconic White Southbound Sedans in immediate foreground of `S16_facade` (`(-5173.8, -11042.5)` & `(-5172.0, -11047.8)`)
    for wx_f, wy_f, col in ((-5174.1, -11042.2, "pearl"), (-5172.2, -11048.0, "pearl"), (-5172.5, -11068.0, "charcoal_car")):
        lx_f, ly_f = w2l(wx_f, wy_f)
        car(root.child((lx_f, ly_f, 0.0), sb_yaw), m, m[col], tall=False)

    # 2. Northbound sedans on East Main & Forecourt Parked Cars/Vans in front of the White Supermarket (`S16_facade`!)
    for wx_n, wy_n, col, tall in ((-5143.8, -11036.0, "silver_warm", False), (-5144.2, -11076.0, "pearl", True)):
        lx_n, ly_n = w2l(wx_n, wy_n)
        car(root.child((lx_n, ly_n, 0.0), nb_yaw), m, m[col], tall=tall)

    forecourt_cars = (
        (-5123.5, -11048.2, east_yaw, "pearl", True),
        (-5118.2, -11052.4, west_yaw, "pearl", False),
        (-5116.5, -11058.5, east_yaw, "charcoal_car", True),
        (-5119.0, -11065.2, west_yaw, "pearl", True),
        (-5121.0, -11082.5, nb_yaw, "bone", False),
        (-5133.5, -11035.5, nb_yaw, "pearl", False),
    )
    for wx_p, wy_p, pyaw, col, is_tall in forecourt_cars:
        lx_p, ly_p = w2l(wx_p, wy_p)
        car(root.child((lx_p, ly_p, 0.15 if wx_p > -5128.0 else 0.0), pyaw), m, m[col], tall=is_tall)

    # 3. Roadside Bikes / E-Bikes & Community Shoppers (`S16_facade` lively neighborhood sidewalk!)
    for idx, wy_b in enumerate((-11046.0, -11051.5, -11053.0, -11063.5)):
        lx_b, ly_b = w2l(-5128.9, wy_b)
        cycle(root.child((lx_b, ly_b, 0.15), 0.25 * (idx - 1.5)), m, m["pearl" if idx % 2 == 0 else "blue"], electric=(idx % 2 == 0), rider=None)
    cx_r, cy_r = w2l(-5134.8, -11043.0)
    cycle(root.child((cx_r, cy_r, 0.0), nb_yaw), m, m["red"], electric=True, rider=m["cotton"], summer=False)

    peds = (
        (-5129.6, -11030.2, 0.15, sb_yaw, "ink", "denim", 0),
        (-5128.2, -11033.5, 0.15, sb_yaw, "clay", "ink", 1),
        (-5125.0, -11055.8, 0.15, east_yaw, "red", "ink", 2),
        (-5121.5, -11060.0, 0.15, west_yaw, "ink", "denim", 3),
        (-5130.2, -11069.5, 0.15, west_yaw, "sage", "ink", 4),
    )
    for wx_h, wy_h, hz, hyaw, coat, tr, pidx in peds:
        lx_h, ly_h = w2l(wx_h, wy_h)
        pedestrian(root.child((lx_h, ly_h, hz), hyaw), m, m[coat], m[tr], index=pidx, winter=True)
