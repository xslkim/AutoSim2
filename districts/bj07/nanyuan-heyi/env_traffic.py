"""BJ07 continuous roadside winter tree rows, utility poles, non-motorized bike parking & grounded traffic (`nanyuan-heyi`).

Fixes BJ06 visual gaps (`BJ07.md` & `S16_facade`):
  1. Continuous Row of Roadside Street Trees (`成排行道树`):
     - Plants a full rhythmic colonnade of 11 winter deciduous street trees (`wx ~ -5129.9`) in granite tree pits right
       across the supermarket & residential frontage (`wy = -11094 .. -11004.5`, eliminating BJ06's 78 m bare tree gap!),
       plus fuller winter saplings & low hedges on the foreground West median and East main-service divider.
  2. Dense Non-Motorized Bicycle & E-Bike Parking (`非机动车停放`):
     - Populates 22 parked bicycles, electric scooters, and delivery e-bikes in the painted forecourt bike corrals
       and under the street-tree strip, plus active cyclists on the red East Auxiliary/Bike Service Lane.
  3. Complete Roof & Tire Grounding on Foreground White Cars (`近车车顶和轮胎完整接地`):
     - Positions the foreground southbound white sedans at `Z = 0.00 m` inside the `Ref_S16_facade` (`pitch = +7.61 deg`)
       and `Offset` frustums so BOTH roofs and all 4 tires + asphalt contact zones sit cleanly inside the frame without
       bottom-edge clipping, and grounds forecourt cars on the `Z = 0.04 m` marked parking aisle!
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import CX_EAST_MAIN, CX_EAST_SERVICE, CX_WEST_MAIN, W_EAST_SERVICE, interp_cx, w2l


def _utility_pole(root, conc_mat, steel_mat, wx: float, wy: float, with_strut: bool = False):
    """Concrete roadside utility/telecom pole with twin cross-arms & cable bundle (`S16_facade` feature!)."""
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.6), 0.15, conc_mat, 10, r2=0.105)
    for z_arm in (7.85, 8.85):
        p.box((0.0, 0.0, z_arm), (1.75, 0.10, 0.10), steel_mat)
        for dx_i in (-0.72, -0.26, 0.26, 0.72):
            p.cylinder((dx_i, 0.0, z_arm + 0.05), (dx_i, 0.0, z_arm + 0.22), 0.032, conc_mat, 6)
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
    s.cylinder((-5.1, -0.25, 0.0), (-5.1, -0.25, 2.65), 0.042, frame_mat, 8)
    s.box((-5.1, -0.25, 1.85), (0.52, 0.07, 1.35), white_mat)


def build_env(ir, root) -> None:
    pole_white = ir.mat("NYH_E_PoleWhite", "#e9ece7", kind="paint", rough=0.32, metal=0.20)
    conc_pole = ir.mat("NYH_E_PoleConc", "#8e8c86", rough=0.78)
    dark_steel = ir.mat("NYH_E_DarkSteel", "#262a2e", kind="metal", rough=0.45, metal=0.48)
    wire_dark = ir.mat("NYH_E_CableDark", "#202326", kind="metal", rough=0.50, metal=0.40)
    green_ad = ir.mat("NYH_E_BusAdGreen", "#3d6b35", kind="paint", rough=0.42, emit=0.18)
    sign_green = ir.mat("NYH_E_StreetNameGreen", "#1c6e42", kind="paint", rough=0.40)
    sign_blue = ir.mat("NYH_E_SignBlue", "#1f5394", kind="paint", rough=0.40)
    sign_white = ir.mat("NYH_E_SignWhite", "#f0efe9", kind="paint", rough=0.35)
    shelter_glass = ir.mat("NYH_E_ShelterGlass", "#5d7884", kind="glass", rough=0.12)
    bark = ir.mat("NYH_E_Bark", "#5a5146", rough=0.88)
    twig = ir.mat("NYH_E_Twig", "#6f6456", rough=0.84)
    lime = ir.mat("NYH_E_LimeWhite", "#e6e3da", rough=0.82)
    hedge_mats = (
        ir.mat("NYH_E_Hedge0", "#3a452b", kind="leaf", rough=0.86),
        ir.mat("NYH_E_Hedge1", "#4b5736", kind="leaf", rough=0.83),
        ir.mat("NYH_E_Hedge2", "#5d6641", kind="leaf", rough=0.80),
    )

    # 1. Foreground Tall White Avenue Lampposts on median strip (`S16_facade` prominent left pole!)
    for wy_l in (-11039.8, -11082.0, -11124.0):
        lx_l, ly_l = w2l(interp_cx(CX_WEST_MAIN, wy_l) + 6.45, wy_l)
        root.cylinder((lx_l, ly_l, 0.15), (lx_l, ly_l, 10.8), 0.135, pole_white, 12, r2=0.075)
        root.beam((lx_l, ly_l, 10.3), (lx_l - 2.1, ly_l, 11.0), 0.06, 0.06, pole_white)
        root.beam((lx_l, ly_l, 10.3), (lx_l + 2.1, ly_l, 11.0), 0.06, 0.06, pole_white)

    # 2. East-Roadside Concrete Utility Poles, Auxiliary-Lane Sign, Traffic Signal & Overhead Cable Spans
    pole_ys = (-11010.5, -11033.8, -11060.8, -11083.8, -11112.0)
    pole_nodes = []
    for idx, wy_u in enumerate(pole_ys):
        wx_u = -5129.3
        _utility_pole(root, conc_pole, dark_steel, wx_u, wy_u, with_strut=(idx in (1, 3)))
        pole_nodes.append(w2l(wx_u, wy_u))
    for (x0, y0), (x1, y1) in zip(pole_nodes, pole_nodes[1:]):
        for z_w, dx_w in ((8.95, -0.45), (8.95, 0.45), (7.95, -0.35), (7.95, 0.35), (5.25, 0.05)):
            root.cylinder((x0 + dx_w, y0, z_w), (x1 + dx_w, y1, z_w), 0.016 if z_w > 6.0 else 0.028, wire_dark, 5, caps=False)

    # Pedestrian traffic light, non-motorized auxiliary lane sign & green street-name sign
    tx_l, ty_l = w2l(-5131.0, -11034.8)
    root.cylinder((tx_l, ty_l, 0.15), (tx_l, ty_l, 4.45), 0.075, dark_steel, 8)
    root.box((tx_l - 0.12, ty_l, 3.65), (0.24, 0.24, 0.92), dark_steel)
    ax_s, ay_s = w2l(interp_cx(CX_EAST_MAIN, -11044.5) + 6.05, -11044.5)
    root.cylinder((ax_s, ay_s, 0.15), (ax_s, ay_s, 3.05), 0.042, pole_white, 8)
    root.box((ax_s - 0.04, ay_s, 2.65), (0.04, 0.62, 0.62), sign_blue)
    root.text_3d("辅路", (ax_s - 0.07, ay_s, 2.65), 0.22, sign_white, local_yaw=-math.pi * 0.5, max_width=0.50, bold=True, depth=0.015)

    sx_n, sy_n = w2l(-5128.5, -11039.8)
    root.cylinder((sx_n, sy_n, 0.15), (sx_n, sy_n, 2.55), 0.04, pole_white, 8)
    root.box((sx_n, sy_n, 2.38), (0.08, 1.18, 0.36), sign_green)
    root.text_3d("和义东里", (sx_n - 0.06, sy_n, 2.38), 0.20, sign_white, local_yaw=-math.pi * 0.5, max_width=1.0, depth=0.02)

    # 3. East-Side 3-Bay Green-Ad Bus Shelter (`(-5130.6, -11071.5)`, `S16_facade` right!)
    _green_bus_shelter(root, dark_steel, shelter_glass, green_ad, sign_white, -5130.6, -11071.5)

    # 4. Continuous Row of Roadside Winter Street Trees (`成排行道树`, 11 trees right across the East Sidewalk!)
    east_tree_ys = (-11094.0, -11086.0, -11078.0, -11070.0, -11062.2, -11050.5, -11043.2, -11028.0, -11020.0, -11012.0, -11004.5)
    for idx, wy_tp in enumerate(east_tree_ys):
        tx_w = interp_cx(CX_EAST_SERVICE, wy_tp) + 0.5 * W_EAST_SERVICE + 1.15
        ex_t, ey_t = w2l(tx_w, wy_tp)
        in_view = -11088.0 <= wy_tp <= -11026.0
        winter_street_tree(
            root.child((ex_t, ey_t, 0.18)),
            Random(26510 + idx),
            bark,
            twig,
            scale=0.96 if in_view else 0.92,
            fine_branches=in_view,
            trunk_sides=14 if in_view else 9,
            lime=lime,
        )

    # Tall landmark early-spring corner tree at lane mouth (`(-5124.5, -11038.5)`) + southern & western street trees
    cx_t, cy_t = w2l(-5124.5, -11038.5)
    winter_street_tree(root.child((cx_t, cy_t, 0.15)), Random(26501), bark, twig, scale=1.26, fine_branches=True, trunk_sides=14, lime=lime)
    for idx, wy_r in enumerate((-11104.0, -11118.0, -11134.0, -11150.0)):
        ex_t, ey_t = w2l(-5128.0, wy_r)
        winter_street_tree(root.child((ex_t, ey_t, 0.15)), Random(26530 + idx), bark, twig, scale=0.95, lime=lime)
        wx_t, wy_wt = w2l(interp_cx(CX_WEST_MAIN, wy_r) - 6.45, wy_r + 36.0)
        winter_street_tree(root.child((wx_t, wy_wt, 0.15)), Random(26550 + idx), bark, twig, scale=0.96, lime=lime)

    # Foreground West Median low winter boxwood shrub strip + realistic young winter trees (`S16_facade` behind white cars!)
    for hy0, hy1 in ((-11084.0, -11058.6), (-11050.4, -11014.0)):
        ym = 0.5 * (hy0 + hy1)
        mx = interp_cx(CX_WEST_MAIN, ym) + 6.55
        lx_h, ly_h = w2l(mx, ym)
        root.box((lx_h, ly_h, 0.36), (1.15, hy1 - hy0, 0.38), hedge_mats[0], local_yaw=0.038)
    hx0, hy0 = w2l(interp_cx(CX_WEST_MAIN, -11050.2) + 6.55, -11050.2)
    hedge_fringe(root.child((hx0, hy0, 0.17), math.pi * 0.5 + 0.038), Random(26588), twig, hedge_mats, 20.0, 1.15, 0.40)
    for idx, wy_s in enumerate((-11064.0, -11048.8, -11035.5, -11022.0)):
        sx_m, sy_m = w2l(interp_cx(CX_WEST_MAIN, wy_s) + 6.55, wy_s)
        winter_street_tree(root.child((sx_m, sy_m, 0.17)), Random(26570 + idx), bark, twig, scale=0.56, lime=lime)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="NYH_T_")

    sb_yaw = -math.pi * 0.5 + 0.038
    nb_yaw = math.pi * 0.5 + 0.038
    east_yaw = 0.0
    west_yaw = math.pi

    # 1. Foreground White Cars with 100% Visible Roof & Grounded Tires (`近车车顶和轮胎完整接地`, Z = 0.00 m!):
    #    Placed at forward distance >= 7.8 m in `Ref_S16_facade` (`pitch = +7.61 deg`) so neither tires nor roof clip the frame!
    fg_cars = (
        (-5171.75, -11051.2, sb_yaw, "pearl", False),      # Foreground right-center white SB sedan (full roof + 4 tires grounded!)
        (-5166.90, -11044.6, sb_yaw, "pearl", False),      # Mid-foreground left-center white SB sedan (full roof + 4 tires grounded!)
        (-5172.80, -11069.5, sb_yaw, "charcoal_car", False),
        (-5155.80, -11058.5, nb_yaw, "silver_warm", True), # Central corridor MPV breaking up asphalt expanse
        (-5143.80, -11037.5, nb_yaw, "silver_warm", False),
        (-5144.20, -11076.0, nb_yaw, "pearl", True),
        (-5136.40, -11052.0, nb_yaw, "bone", False),       # Car travelling in East Auxiliary Road (`辅道`)!
        (-5133.50, -11035.5, nb_yaw, "pearl", False),
    )
    for wx_f, wy_f, cyaw, col, is_tall in fg_cars:
        lx_f, ly_f = w2l(wx_f, wy_f)
        car(root.child((lx_f, ly_f, 0.0), cyaw), m, m[col], tall=is_tall)

    # 2. Forecourt Parked Cars grounded cleanly at `Z = 0.04 m` inside the marked parking aisle (`wx in [-5123.5, -5117.8]`)!
    forecourt_cars = (
        (-5120.2, -11046.6, east_yaw, "pearl", True),
        (-5120.0, -11052.1, west_yaw, "pearl", False),
        (-5120.1, -11063.1, east_yaw, "charcoal_car", True),
        (-5120.2, -11068.6, west_yaw, "pearl", True),
        (-5120.4, -11082.4, east_yaw, "bone", False),
    )
    for wx_p, wy_p, pyaw, col, is_tall in forecourt_cars:
        lx_p, ly_p = w2l(wx_p, wy_p)
        car(root.child((lx_p, ly_p, 0.04), pyaw), m, m[col], tall=is_tall)

    # 3. Dense Non-Motorized Bicycles & E-Bikes (`非机动车停放`: 22 parked units in corrals + under street trees, plus 3 active riders!)
    bike_cols = ("pearl", "blue", "red", "honey", "sun", "charcoal_car")
    # Corral A & B on `Z = 0.15 m` storefront promenade (strictly between the 4 `storefront.display` rays!)
    for idx_a, wy_b in enumerate((-11044.0, -11045.1, -11049.6, -11050.6, -11051.6, -11056.4, -11057.4, -11063.6, -11064.6, -11071.4, -11072.4)):
        lx_b, ly_b = w2l(-5115.2, wy_b)
        cycle(
            root.child((lx_b, ly_b, 0.15), 0.15 * ((idx_a % 3) - 1)),
            m,
            m[bike_cols[idx_a % len(bike_cols)]],
            electric=(idx_a % 2 == 0),
            rider=None,
            basket=True,
        )
    # Corral C & Curbside tree-belt bike row (`Z = 0.15 m` along outer sidewalk `wx = -5128.9`)
    for idx_c, wy_b in enumerate((-11044.6, -11047.5, -11048.8, -11052.2, -11053.4, -11063.8, -11065.2, -11077.5, -11079.0, -11081.2, -11084.5)):
        lx_b, ly_b = w2l(-5128.8, wy_b)
        cycle(
            root.child((lx_b, ly_b, 0.15), math.pi * 0.5 + 0.18 * ((idx_c % 3) - 1)),
            m,
            m[bike_cols[(idx_c + 2) % len(bike_cols)]],
            electric=(idx_c % 3 != 1),
            rider=None,
            basket=True,
        )

    # Active cyclists / delivery e-bikes riding in the red East Auxiliary/Bike Lane (`Z = 0.00 m`)
    for wx_r, wy_r, bcol, rcol in (
        (-5133.4, -11043.2, "red", "cotton"),
        (-5133.2, -11061.5, "blue", "ink"),
        (-5133.6, -11074.0, "sun", "clay"),
    ):
        cx_r, cy_r = w2l(wx_r, wy_r)
        cycle(root.child((cx_r, cy_r, 0.0), nb_yaw), m, m[bcol], electric=True, rider=m[rcol], summer=False, basket=True)

    # 4. Community Shoppers & Pedestrians (grounded on `Z = 0.15 m` sidewalk/terrace and `Z = 0.04 m` aisle)
    peds = (
        (-5129.6, -11030.2, 0.15, sb_yaw, "ink", "denim", 0),
        (-5128.2, -11033.5, 0.15, sb_yaw, "clay", "ink", 1),
        (-5124.5, -11056.2, 0.04, east_yaw, "red", "ink", 2),
        (-5113.8, -11058.8, 0.15, west_yaw, "ink", "denim", 3),
        (-5113.6, -11048.4, 0.15, sb_yaw, "cotton", "denim", 4),
        (-5130.2, -11069.5, 0.15, west_yaw, "sage", "ink", 5),
    )
    for wx_h, wy_h, hz, hyaw, coat, tr, pidx in peds:
        lx_h, ly_h = w2l(wx_h, wy_h)
        pedestrian(root.child((lx_h, ly_h, hz), hyaw), m, m[coat], m[tr], index=pidx, winter=True)
