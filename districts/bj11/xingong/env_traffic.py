"""BJ11 F05 `xingong` environment & traffic — Walkway/forecourt trees, packed bicycle shelters, bus-island bus & clear cameras.

Key BJ11 Upgrades (`docs/parallel/BJ11.md`, `BD_004 F05-XG-F/R`, `BD_006 F05-XL-F/R`):
  1. Adds tree-lined winter deciduous rows & clipped evergreen hedges along BOTH the open East-West ground-level pedestrian
     walkway to Wanda SW Entrance (`Y ≈ -10942 / -10923`) and Huaifang South Rd (`Y ≈ -10725.5` & `-10707.5`), keeping the
     central pedestrian promenade (`Y = -10933`, `BJ11_F05_02`) and north entrance axis (`X = -8085`, `BJ11_F05_01`) wide open!
  2. Populates the 3 new bicycle parking shelters (`停车棚`) with organized rows of parked e-bikes & bicycles, adds a lime-green
     Beijing city bus serving the East station-front bus island (`站前公交岛` at `Y = -10970`, matching `F05-XL-F`!), adds
     realistic Huaifang South Rd curbside cars & e-bikes (`F05-XG`), and keeps all 6 single-segment + 2 joint cameras clear.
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


def _curved_white_lamp(root, white_pole, lamp_emit, wx: float, wy: float, arm_dir: float = -1.0, yaw: float = 0.115):
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.15), yaw)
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

    # 1. Galvanized Traffic-Camera L-Gantries & Curved White Streetlamps (Huaifang West Rd + Huaifang South Rd!)
    _camera_gantry(root, galv_steel, interp_hf(HF_EAST_CX, -10845.0) + 0.5 * W_CARRIAGE + 0.8, -10845.0, span_x=9.8, dir_sign=-1.0)
    _camera_gantry(root, galv_steel, interp_hf(HF_EAST_CX, -10802.0) - 0.5 * W_CARRIAGE - 0.8, -10802.0, span_x=9.5, dir_sign=1.0)
    _camera_gantry(root, galv_steel, interp_hf(HF_WEST_CX, -10815.0) - 0.5 * W_CARRIAGE - 0.8, -10815.0, span_x=9.5, dir_sign=1.0)
    _camera_gantry(root, galv_steel, interp_hf(HF_EAST_CX, -10738.0) + 0.5 * W_CARRIAGE + 0.8, -10738.0, span_x=9.8, dir_sign=-1.0)

    for wy_l in range(-10965, -10480, 36):
        wy_f = float(wy_l)
        if abs(wy_f - (-10865.0)) < 12.0 or abs(wy_f - (-10722.0)) < 12.0 or abs(wy_f - (-10933.0)) < 9.0:
            continue
        _curved_white_lamp(root, white_pole, lamp_emit, interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + 1.1, wy_f, arm_dir=-1.0)
        _curved_white_lamp(root, white_pole, lamp_emit, interp_hf(HF_WEST_CX, wy_f) - 0.5 * W_CARRIAGE - 0.9, wy_f, arm_dir=1.0)
        lx_r, ly_r = w2l(interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + 1.1, wy_f)
        root.cylinder((lx_r - 0.35, ly_r, 5.8), (lx_r - 0.35, ly_r, 6.2), 0.16, lantern_red, 8)

    # Huaifang South Rd streetlamps (`F05-XG-F` & `F05-XG-R`)
    for wx_hs in (-8285.0, -8240.0, -8195.0, -8150.0, -8108.0, -8055.0, -8012.0):
        t_h = (wx_hs - (-8324.0)) / 324.0
        yc_h = -10721.0 + t_h * 4.6
        _curved_white_lamp(root, white_pole, lamp_emit, wx_hs, yc_h - 6.2, arm_dir=1.0, yaw=math.pi * 0.5)
        _curved_white_lamp(root, white_pole, lamp_emit, wx_hs, yc_h + 6.2, arm_dir=-1.0, yaw=math.pi * 0.5)

    # 2. Multi-Layer Clipped Winter Boxwood Hedge Strips inside Central Median & Outer Tree Verges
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

    for wy_eh0, wy_eh1 in ((-10820.0, -10738.0), (-10705.0, -10620.0)):
        ym = 0.5 * (wy_eh0 + wy_eh1)
        ex_h, ey_h = w2l(interp_hf(HF_EAST_CX, ym) + 0.5 * W_CARRIAGE + 3.15, ym)
        wx_h, wy_h = w2l(interp_hf(HF_WEST_CX, ym) - 0.5 * W_CARRIAGE - 3.15, ym)
        root.box((ex_h, ey_h, 0.36), (1.10, wy_eh1 - wy_eh0, 0.42), hedge_mats[1], local_yaw=0.115)
        root.box((wx_h, wy_h, 0.36), (1.10, wy_eh1 - wy_eh0, 0.42), hedge_mats[0], local_yaw=0.115)

    # Planter shrubs along the open East-West pedestrian walkway (`Y = -10941.5 / -10923.8`) & Huaifang South Rd south curb (`F05-XG-R`)
    for k_pl in range(6):
        wx_pl = -8216.0 + k_pl * 19.0
        for wy_pl in (-10941.5, -10923.8):
            px_l, py_l = w2l(wx_pl, wy_pl)
            root.box((px_l, py_l, 0.72), (5.8, 1.4, 0.38), hedge_mats[k_pl % 3])
    for kh_f in range(11):
        wx_hf = -8205.0 + kh_f * 18.0
        if abs(wx_hf - (-8083.0)) < 11.0 or wx_hf > -8012.0:
            continue
        t_h = (wx_hf - (-8324.0)) / 324.0
        yc_h = -10721.0 + t_h * 4.6 - 5.8
        hx_l, hy_l = w2l(wx_hf, yc_h)
        root.box((hx_l, hy_l, 0.40), (7.6, 1.15, 0.48), hedge_mats[(kh_f + 1) % 3])

    # 3. Winter Deciduous Street Trees (Huaifang West Rd, Open Walkway Promenade & Huaifang South Rd Forecourt!)
    for idx, wy_t in enumerate(range(-10986, -10480, 12)):
        wy_f = float(wy_t)
        fine = (-10955.0 <= wy_f <= -10800.0)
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
        if not (-10879.0 <= wy_f <= -10853.0 or -10831.0 <= wy_f <= -10818.0 or -10734.0 <= wy_f <= -10710.0 or -10941.0 <= wy_f <= -10925.0):
            # In the southern bus-island zone (`wy_f < -10894`), plant trees on the plaza edge (`+7.6 m`) east of the slow channel!
            east_tree_off = 7.6 if wy_f < -10894.0 else 3.1
            ex_s, ey_s = w2l(interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + east_tree_off, wy_f)
            winter_street_tree(
                root.child((ex_s, ey_s, 0.15)),
                Random(27010 + idx),
                bark,
                twig,
                scale=1.08,
                fine_branches=fine,
                trunk_sides=14 if fine else 9,
                lime=lime,
            )
            wx_s, wy_s = w2l(interp_hf(HF_WEST_CX, wy_f) - 0.5 * W_CARRIAGE - 3.1, wy_f + 3.0)
            winter_street_tree(root.child((wx_s, wy_s, 0.15)), Random(27110 + idx), bark, twig, scale=1.06, lime=lime)

    # Promenade tree rows flanking the open walkway to Wanda SW Entrance (`Y = -10942.0` & `-10923.5`)
    for idx_w, wx_wt in enumerate(range(-8218, -8108, 16)):
        for wy_wt, sd_off in ((-10942.2, 0), (-10923.2, 50)):
            tx_w, ty_w = w2l(float(wx_wt), wy_wt)
            winter_street_tree(
                root.child((tx_w, ty_w, 0.15)),
                Random(27400 + idx_w + sd_off),
                bark,
                twig,
                scale=0.98,
                fine_branches=(idx_w < 4),
                trunk_sides=12,
                lime=lime,
            )

    # Huaifang South Rd curbside winter street trees (`F05-XG-F` & `F05-XG-R` & `BJ11_F05_01`)
    for idx_h, wx_ht in enumerate(range(-8215, -8010, 13)):
        if abs(wx_ht - (-8085)) < 8:
            continue
        t_h = (wx_ht - (-8324.0)) / 324.0
        yc_h = -10721.0 + t_h * 4.6
        for dy_s in (-6.0, 6.0):
            hx_t, hy_t = w2l(float(wx_ht), yc_h + dy_s)
            winter_street_tree(root.child((hx_t, hy_t, 0.15)), Random(27500 + idx_h * 2 + (1 if dy_s > 0 else 0)), bark, twig, scale=0.96, fine_branches=True, lime=lime)

    # Evergreen cypress accents framing transfer plazas & residential gatehouse
    for idx_p, (px, py, ht) in enumerate((
        (-8286.0, -10808.5, 6.4),
        (-8283.0, -10805.0, 6.8),
        (-8258.0, -10990.0, 5.8),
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
    bus_green = ir.mat("XG_T_BeijingBusLime", "#7dc242", kind="paint", rough=0.30, metal=0.16)

    nb_yaw = math.pi * 0.5 + 0.115
    sb_yaw = -math.pi * 0.5 + 0.115

    # 1. Beijing City Transit Buses — including lime-green bus serving the East station-front bus island (`Y = -10970`, clear of `BJ11_F05_02`!)
    bx_s, by_s = w2l(interp_hf(HF_EAST_CX, -10970.0) + 4.3, -10970.0)
    bus(root.child((bx_s, by_s, 0.0), nb_yaw), m, bus_green, m["pearl"], bus_green, length=11.6)
    bx_e, by_e = w2l(interp_hf(HF_EAST_CX, -10832.0) + 3.9, -10832.0)
    bus(root.child((bx_e, by_e, 0.0), nb_yaw), m, bus_red, m["pearl"], bus_red, length=11.6)
    bx_w, by_w = w2l(interp_hf(HF_WEST_CX, -10845.0) - 3.9, -10845.0)
    bus(root.child((bx_w, by_w, 0.0), sb_yaw), m, bus_blue, m["pearl"], bus_blue, length=11.6)

    # 2. Grounded Two-Way Sedans & SUVs along Huaifang West Rd & Huaifang South Rd (`Z = 0.00 m`, all cameras 100% clear!)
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
        (-8281.5, -10887.5, -0.78, "bone", False),
        # Huaifang South Rd cars (`F05-XG-F` & `F05-XG-R`, strictly clear of `(-8165,-10714)` & `(-8085,-10718)`!)
        (-8142.0, -10722.2, 0.02, "pearl", False),
        (-8126.0, -10722.0, 0.02, "charcoal_car", True),
        (-8058.0, -10721.2, 0.02, "pearl", False),
        (-8108.0, -10715.2, math.pi + 0.02, "charcoal_car", False),
    )
    for wx_c, wy_c, cyaw, col, tall in fleet:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=tall)

    # 3. Active E-Bike Riders in Slow Channels + Organized Parked E-Bikes/Bikes inside the 3 New Bicycle Parking Shelters (`停车棚`)!
    for wx_r, wy_r, r_yaw, bcol, ccol, z_r in (
        (interp_hf(HF_EAST_CX, -10948.0) + 0.5 * W_CARRIAGE + 4.8, -10948.0, nb_yaw, "blue", "ink", 0.035),
        (interp_hf(HF_EAST_CX, -10918.0) + 0.5 * W_CARRIAGE + 4.8, -10918.0, nb_yaw, "red", "clay", 0.035),
        (interp_hf(HF_EAST_CX, -10866.0) + 4.3, -10866.0, nb_yaw, "blue", "ink", 0.0),
        (interp_hf(HF_EAST_CX, -10812.0) + 4.3, -10812.0, nb_yaw, "red", "clay", 0.0),
        (interp_hf(HF_WEST_CX, -10828.0) - 4.3, -10828.0, sb_yaw, "pearl", "ink", 0.0),
    ):
        rx, ry = w2l(wx_r, wy_r)
        cycle(root.child((rx, ry, z_r), r_yaw), m, m[bcol], electric=True, rider=m[ccol], summer=False, basket=True)

    bike_cols = ("sun", "red", "honey", "blue", "pearl")
    for sh_idx, (sx_c, sy_c, n_bk) in enumerate((
        (-8263.5, -10976.0, 11),
        (-8266.0, -10953.0, 10),
        (-8268.5, -10911.0, 9),
    )):
        for kb in range(n_bk):
            dy_k = -0.42 * n_bk * 1.35 + kb * 1.35
            wx_k = sx_c - dy_k * math.sin(0.115)
            wy_k = sy_c + dy_k * math.cos(0.115)
            lx_k, ly_k = w2l(wx_k, wy_k)
            cycle(
                root.child((lx_k, ly_k, 0.15), 0.115 + math.pi + 0.08 * ((kb % 3) - 1)),
                m,
                m[bike_cols[(sh_idx + kb) % len(bike_cols)]],
                electric=(kb % 2 == 0),
                rider=None,
                basket=True,
            )

    for idx_e in range(12):
        wy_e = -10861.5 + idx_e * 1.45
        if -10857.5 <= wy_e <= -10853.2:
            continue
        lx_e, ly_e = w2l(interp_hf(HF_EAST_CX, wy_e) + 0.5 * W_CARRIAGE + 4.35, wy_e)
        cycle(
            root.child((lx_e, ly_e, 0.15), math.pi + 0.12 * ((idx_e % 3) - 1)),
            m,
            m[bike_cols[idx_e % len(bike_cols)]],
            electric=(idx_e % 3 == 0),
            rider=None,
            basket=True,
        )

    # 4. Pedestrians on Station-Front Bus Island, Open Walkway to Wanda SW Entrance & Huaifang South Rd North Forecourt!
    for pidx, (wx_p, wy_p, pz, pyaw, coat, tr) in enumerate((
        (interp_hf(HF_EAST_CX, -10938.2) + 0.5 * W_CARRIAGE + 1.6, -10938.2, 0.16, 0.0, "ink", "denim"),
        (interp_hf(HF_EAST_CX, -10928.8) + 0.5 * W_CARRIAGE + 1.7, -10928.8, 0.16, math.pi, "clay", "ink"),
        (-8264.0, -10933.8, 0.15, 0.0, "red", "ink"),
        (-8246.5, -10931.6, 0.15, 0.0, "navy_bus", "denim"),
        (-8212.0, -10932.5, 0.15, math.pi, "sage", "ink"),
        (-8145.0, -10933.0, 0.15, 0.0, "ink", "denim"),
        (-8088.0, -10730.2, 0.16, -math.pi * 0.5, "clay", "ink"),
        (-8079.5, -10729.8, 0.16, 0.0, "red", "denim"),
        (interp_hf(HF_EAST_CX, -10863.0) + 0.5 * W_CARRIAGE + 4.5, -10863.0, 0.15, nb_yaw, "ink", "ink"),
        (interp_hf(HF_EAST_CX, -10849.5) + 0.5 * W_CARRIAGE + 1.1, -10849.5, 0.16, math.pi, "clay", "denim"),
        (interp_hf(HF_WEST_CX, -10846.0) - 0.5 * W_CARRIAGE - 1.2, -10846.0, 0.16, 0.0, "sage", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
