"""BJ07 multi-layer winter tree & evergreen hedge belts, camera gantries, transit buses & traffic (`xingong`).

Enhancements over BJ06 (`BJ07.md`):
  1. Multi-Layer Tree & Hedge Belts (`增强树带`):
     - Adds clipped winter boxwood hedge strips + `hedge_fringe` inside the central fenced greenbelt median and along
       both East & West roadside tree-pit verges, denser double-staggered limewashed deciduous trees, and dark
       evergreen pine/cypress clusters framing the transit transfer plaza & residential gatehouse.
  2. Richer Grounded Two-Way Traffic & Transit Buses (`增强车流与公交接驳`):
     - Adds Beijing city transit buses (`traffic.bus`) approaching/serving the East & West bus hubs, richer grounded
       two-way sedans/SUVs along Huaifang West Rd and turning onto Nanyuan West Rd / Huaifang South Rd, active cyclists
       in the non-motorized lane, and organized shared-bicycle transfer rows (`Z = 0.15 m`), while keeping both
       registered cameras (`Ref_S17_axis` & `Ref_S17_facade`) 100% clear!
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import HF_EAST_CX, HF_WEST_CX, W_CARRIAGE, interp_hf, w2l


def _camera_gantry(root, steel_mat, wx: float, wy: float, span_x: float = 10.2, dir_sign: float = -1.0):
    lx, ly = w2l(wx, wy)
    g = root.child((lx, ly, 0.16), 0.115)
    g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.65), 0.14, steel_mat, 10, r2=0.11)
    g.beam((0.0, 0.0, 6.35), (dir_sign * span_x, 0.0, 6.35), 0.14, 0.16, steel_mat)
    for k_c in (0.45, 0.85):
        g.box((dir_sign * span_x * k_c, -0.14, 6.12), (0.24, 0.32, 0.24), steel_mat)


def _curved_white_lamp(root, white_pole, lamp_emit, wx: float, wy: float, arm_dir: float = -1.0):
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.15), 0.115)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.5), 0.12, white_pole, 10, r2=0.068)
    p.beam((0.0, 0.0, 9.9), (arm_dir * 2.15, 0.0, 10.75), 0.05, 0.05, white_pole)
    p.box((arm_dir * 2.28, 0.0, 10.74), (0.42, 0.18, 0.06), lamp_emit)


def build_env(ir, root) -> None:
    galv_steel = ir.mat("XG_E_GalvSteel", "#9ba2aa", kind="metal", rough=0.38, metal=0.62)
    white_pole = ir.mat("XG_E_WhitePole", "#e9ece8", kind="paint", rough=0.32, metal=0.20)
    lamp_emit = ir.mat("XG_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    lantern_red = ir.mat("XG_E_LanternRed", "#c82822", kind="paint", rough=0.40, emit=0.22)
    bark = ir.mat("XG_E_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("XG_E_Twig", "#706557", rough=0.84)
    lime = ir.mat("XG_E_LimeWhite", "#e6e4dc", rough=0.82)
    hedge_mats = (
        ir.mat("XG_E_Hedge0", "#2f3d25", kind="leaf", rough=0.85),
        ir.mat("XG_E_Hedge1", "#3e4e30", kind="leaf", rough=0.82),
        ir.mat("XG_E_Hedge2", "#4e5e3a", kind="leaf", rough=0.79),
    )
    pine_mats = (
        ir.mat("XG_E_Pine0", "#1f3324", kind="leaf", rough=0.82),
        ir.mat("XG_E_Pine1", "#2b432f", kind="leaf", rough=0.79),
        ir.mat("XG_E_Pine2", "#38533b", kind="leaf", rough=0.76),
    )

    # 1. Galvanized Traffic-Camera L-Gantries & Curved White Streetlamps
    _camera_gantry(root, galv_steel, interp_hf(HF_EAST_CX, -10845.0) + 0.5 * W_CARRIAGE + 0.8, -10845.0, span_x=9.8, dir_sign=-1.0)
    _camera_gantry(root, galv_steel, interp_hf(HF_EAST_CX, -10802.0) - 0.5 * W_CARRIAGE - 0.8, -10802.0, span_x=9.5, dir_sign=1.0)
    _camera_gantry(root, galv_steel, interp_hf(HF_WEST_CX, -10815.0) - 0.5 * W_CARRIAGE - 0.8, -10815.0, span_x=9.5, dir_sign=1.0)
    _camera_gantry(root, galv_steel, interp_hf(HF_EAST_CX, -10738.0) + 0.5 * W_CARRIAGE + 0.8, -10738.0, span_x=9.8, dir_sign=-1.0)

    for wy_l in range(-10965, -10480, 36):
        wy_f = float(wy_l)
        if abs(wy_f - (-10865.0)) < 12.0 or abs(wy_f - (-10722.0)) < 12.0:
            continue
        _curved_white_lamp(root, white_pole, lamp_emit, interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + 0.9, wy_f, arm_dir=-1.0)
        _curved_white_lamp(root, white_pole, lamp_emit, interp_hf(HF_WEST_CX, wy_f) - 0.5 * W_CARRIAGE - 0.9, wy_f, arm_dir=1.0)
        lx_r, ly_r = w2l(interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + 0.9, wy_f)
        root.cylinder((lx_r - 0.35, ly_r, 5.8), (lx_r - 0.35, ly_r, 6.2), 0.16, lantern_red, 8)

    # 2. Multi-Layer Clipped Winter Boxwood Hedge Strips inside Central Median & Outer Tree Belts (`增强树带层次`!)
    for hy0, hy1, fine in ((-10992.0, -10876.0, True), (-10854.0, -10815.0, True), (-10781.0, -10733.0, False), (-10710.0, -10460.0, False)):
        n_sub = max(1, int((hy1 - hy0) / 36.0))
        for ks in range(n_sub):
            ya = hy0 + ks * ((hy1 - hy0) / n_sub)
            yb = hy0 + (ks + 1) * ((hy1 - hy0) / n_sub) - 0.6
            ym = 0.5 * (ya + yb)
            mx_c = 0.5 * (interp_hf(HF_WEST_CX, ym) + 0.5 * W_CARRIAGE + interp_hf(HF_EAST_CX, ym) - 0.5 * W_CARRIAGE)
            for dx_h in (-2.05, 2.05):
                lx_h, ly_h = w2l(mx_c + dx_h, ym)
                root.box((lx_h, ly_h, 0.44), (1.35, yb - ya, 0.52), hedge_mats[(ks + (1 if dx_h > 0 else 0)) % 3], local_yaw=0.115)
            if fine and ks == n_sub - 1:
                fx0, fy0 = w2l(mx_c + 2.05, ya)
                hedge_fringe(root.child((fx0, fy0, 0.19), math.pi * 0.5 + 0.115), Random(26901 + ks), twig, hedge_mats, yb - ya, 1.35, 0.54)

    # Outer East & West tree-verge low winter hedge strips
    for wy_eh0, wy_eh1 in ((-10920.0, -10880.0), (-10820.0, -10738.0), (-10705.0, -10620.0)):
        ym = 0.5 * (wy_eh0 + wy_eh1)
        ex_h, ey_h = w2l(interp_hf(HF_EAST_CX, ym) + 0.5 * W_CARRIAGE + 3.15, ym)
        wx_h, wy_h = w2l(interp_hf(HF_WEST_CX, ym) - 0.5 * W_CARRIAGE - 3.15, ym)
        root.box((ex_h, ey_h, 0.36), (1.10, wy_eh1 - wy_eh0, 0.42), hedge_mats[1], local_yaw=0.115)
        root.box((wx_h, wy_h, 0.36), (1.10, wy_eh1 - wy_eh0, 0.42), hedge_mats[0], local_yaw=0.115)

    # 3. Denser Double-Row Limewashed Winter Deciduous Street Trees + Evergreen Cypress Accents!
    for idx, wy_t in enumerate(range(-10982, -10480, 12)):
        wy_f = float(wy_t)
        fine = -10905.0 <= wy_f <= -10800.0
        # Central median double staggered winter trees
        if not (-10875.0 <= wy_f <= -10855.0 or -10815.0 <= wy_f <= -10781.0 or -10733.0 <= wy_f <= -10711.0):
            mx_c = 0.5 * (interp_hf(HF_WEST_CX, wy_f) + 0.5 * W_CARRIAGE + interp_hf(HF_EAST_CX, wy_f) - 0.5 * W_CARRIAGE)
            for dx_m, s_off in ((-1.7, 0.0), (1.7, 5.5)):
                if -10875.0 <= (wy_f + s_off) <= -10855.0 or -10733.0 <= (wy_f + s_off) <= -10711.0:
                    continue
                lx_m, ly_m = w2l(mx_c + dx_m, wy_f + s_off)
                winter_street_tree(
                    root.child((lx_m, ly_m, 0.18)),
                    Random(26910 + idx * 2 + (1 if dx_m > 0 else 0)),
                    bark,
                    twig,
                    scale=1.02,
                    fine_branches=fine and dx_m > 0,
                    trunk_sides=14 if (fine and dx_m > 0) else 9,
                    lime=lime,
                )
        # East & West sidewalk winter street trees + secondary inner landscaping row!
        if not (-10879.0 <= wy_f <= -10853.0 or -10831.0 <= wy_f <= -10818.0 or -10734.0 <= wy_f <= -10710.0):
            ex_s, ey_s = w2l(interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + 3.1, wy_f)
            winter_street_tree(
                root.child((ex_s, ey_s, 0.15)),
                Random(27010 + idx),
                bark,
                twig,
                scale=1.10,
                fine_branches=fine,
                trunk_sides=14 if fine else 9,
                lime=lime,
            )
            wx_s, wy_s = w2l(interp_hf(HF_WEST_CX, wy_f) - 0.5 * W_CARRIAGE - 3.1, wy_f + 3.0)
            winter_street_tree(root.child((wx_s, wy_s, 0.15)), Random(27110 + idx), bark, twig, scale=1.06, lime=lime)

    # Dark evergreen cypress clusters at the transit transfer plaza & West compound gatehouse
    for idx_p, (px, py, ht) in enumerate((
        (-8286.0, -10808.5, 6.4),
        (-8283.0, -10805.0, 6.8),
        (-8353.5, -10833.5, 6.2),
        (-8354.5, -10814.5, 6.5),
        (-8302.0, -10704.0, 6.4),
    )):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.15)), Random(27300 + idx_p), bark, pine_mats, height=ht, radius=1.55)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="XG_T_")
    bus_red = ir.mat("XG_T_BeijingBusRed", "#b82925", kind="paint", rough=0.30, metal=0.18)
    bus_blue = ir.mat("XG_T_BeijingBusBlue", "#1e5aa8", kind="paint", rough=0.30, metal=0.18)

    nb_yaw = math.pi * 0.5 + 0.115
    sb_yaw = -math.pi * 0.5 + 0.115

    # 1. Beijing City Transit Buses (`增强公交与车流`: berthed near East & West bus hubs, keeping cameras 100% clear!)
    bx_e, by_e = w2l(interp_hf(HF_EAST_CX, -10832.0) + 3.9, -10832.0)
    bus(root.child((bx_e, by_e, 0.0), nb_yaw), m, bus_red, m["pearl"], bus_red, length=11.6)
    bx_w, by_w = w2l(interp_hf(HF_WEST_CX, -10845.0) - 3.9, -10845.0)
    bus(root.child((bx_w, by_w, 0.0), sb_yaw), m, bus_blue, m["pearl"], bus_blue, length=11.6)

    # 2. Denser Grounded Two-Way Sedans & SUVs along Huaifang West Rd + Branch Traffic (`Z = 0.00 m`)
    #    Note: `Ref_S17_axis` is at `(-8321.8, -10884.4)` & `Ref_S17_facade` is at `(-8335.2, -10769.4)` — kept 100% clear!
    fleet = (
        (interp_hf(HF_EAST_CX, -10858.0) - 4.1, -10858.0, nb_yaw, "pearl", False),
        (interp_hf(HF_EAST_CX, -10842.0) - 0.3, -10842.0, nb_yaw, "champagne", False),
        (interp_hf(HF_EAST_CX, -10818.0) - 4.0, -10818.0, nb_yaw, "charcoal_car", True),
        (interp_hf(HF_EAST_CX, -10790.0) - 0.2, -10790.0, nb_yaw, "pearl", True),
        (interp_hf(HF_EAST_CX, -10755.0) - 4.0, -10755.0, nb_yaw, "silver_warm", False),
        (interp_hf(HF_EAST_CX, -10685.0) - 0.4, -10685.0, nb_yaw, "pearl", False),
        (interp_hf(HF_WEST_CX, -10862.0) + 3.8, -10862.0, sb_yaw, "silver_warm", False),
        (interp_hf(HF_WEST_CX, -10834.0) + 0.2, -10834.0, sb_yaw, "pearl", False),
        (interp_hf(HF_WEST_CX, -10808.0) + 3.9, -10808.0, sb_yaw, "charcoal_car", False),
        (interp_hf(HF_WEST_CX, -10744.0) + 3.8, -10744.0, sb_yaw, "pearl", True),
        (interp_hf(HF_WEST_CX, -10930.0) + 0.4, -10930.0, sb_yaw, "silver_warm", True),
        (-8281.5, -10887.5, -0.78, "bone", False),      # Car turning SE down Nanyuan West Rd
        (-8288.0, -10719.0, 0.02, "pearl", False),      # Car travelling East on Huaifang South Rd
    )
    for wx_c, wy_c, cyaw, col, tall in fleet:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=tall)

    # 3. Active E-Bike Riders in Bike Lane (`Z = 0.00 m`) + Dense Shared-Bike Transfer Rack (`Z = 0.15 m`) near Station Canopy!
    for wx_r, wy_r, r_yaw, bcol, ccol in (
        (interp_hf(HF_EAST_CX, -10866.0) + 4.3, -10866.0, nb_yaw, "blue", "ink"),
        (interp_hf(HF_EAST_CX, -10812.0) + 4.3, -10812.0, nb_yaw, "red", "clay"),
        (interp_hf(HF_WEST_CX, -10828.0) - 4.3, -10828.0, sb_yaw, "pearl", "ink"),
    ):
        rx, ry = w2l(wx_r, wy_r)
        cycle(root.child((rx, ry, 0.0), r_yaw), m, m[bcol], electric=True, rider=m[ccol], summer=False, basket=True)

    bike_cols = ("sun", "red", "honey", "blue", "pearl")
    for idx_e in range(14):
        wy_e = -10861.5 + idx_e * 1.45
        if -10857.5 <= wy_e <= -10853.2:
            continue  # Leave station transfer canopy entrance portal unobstructed!
        lx_e, ly_e = w2l(interp_hf(HF_EAST_CX, wy_e) + 0.5 * W_CARRIAGE + 4.35, wy_e)
        cycle(
            root.child((lx_e, ly_e, 0.15), math.pi + 0.12 * ((idx_e % 3) - 1)),
            m,
            m[bike_cols[idx_e % len(bike_cols)]],
            electric=(idx_e % 3 == 0),
            rider=None,
            basket=True,
        )

    # 4. Transit Commuters & Winter Pedestrians (`Z = 0.15 m`)
    for pidx, (wx_p, wy_p, pyaw, coat, tr) in enumerate((
        (interp_hf(HF_EAST_CX, -10863.0) + 0.5 * W_CARRIAGE + 4.5, -10863.0, nb_yaw, "ink", "ink"),
        (interp_hf(HF_EAST_CX, -10849.5) + 0.5 * W_CARRIAGE + 1.1, -10849.5, math.pi, "clay", "denim"),
        (interp_hf(HF_EAST_CX, -10833.5) + 0.5 * W_CARRIAGE + 1.2, -10833.5, math.pi, "red", "ink"),
        (-8288.2, -10855.2, 0.115, "ink", "denim"),
        (interp_hf(HF_WEST_CX, -10846.0) - 0.5 * W_CARRIAGE - 1.2, -10846.0, 0.0, "sage", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, 0.15), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
