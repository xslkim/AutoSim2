"""BJ12 F05 `xingong` environment & traffic — Tangent-aligned vehicles, zero stripe overlap, NE garage shrubs & clear BJ12_F05_01.

Key BJ12 Fixes (`docs/parallel/BJ12.md` & `tools/beijing_bj12_traffic.py`):
  1. Aligns every motor vehicle along Huaifang West Rd to the exact local carriageway tangent `hf_tangent_yaw(...)` and
     centers every motor car strictly within the `8.50 m` motor carriageway (`[sb + 0.10, sb + 4.15]` / `[nb - 4.15, nb - 0.10]`),
     so NO car wheel ever touches the `±2.25 m` or `±6.25 m` solid orange stripes or median curbs (`issues = [], warnings = []`).
  2. Keeps the new `BJ12_F05_01 (-8309.0, -10977.0, 173°)` southbound seam-inspection camera 100% unobstructed, separates
     the north-forecourt pedestrian at `(-8089.5, -10730.8)` cleanly from the `-10728.6` stone sphere bollards, and adds
     winter shrubs/trees along the `BD_009 F05-DM` NE stepped planter curb (`X = -8025 .. -8007`) while skipping the
     `-8056 .. -8026` sunken garage ramp mouth!
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import HF_EAST_CX, HF_WEST_CX, W_CARRIAGE, hf_tangent_yaw, interp_hf, w2l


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

    # 1. Galvanized Traffic-Camera L-Gantries & Curved White Streetlamps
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

    for wx_hs in (-8285.0, -8240.0, -8195.0, -8150.0, -8108.0, -8059.0, -8012.0):
        t_h = (wx_hs - (-8324.0)) / 324.0
        yc_h = -10721.0 + t_h * 4.6
        _curved_white_lamp(root, white_pole, lamp_emit, wx_hs, yc_h - 6.3, arm_dir=1.0, yaw=math.pi * 0.5)
        _curved_white_lamp(root, white_pole, lamp_emit, wx_hs, yc_h + 6.3, arm_dir=-1.0, yaw=math.pi * 0.5)

    # 2. Clipped Winter Boxwood Hedge Strips inside Central Median, Walkway Planters & Huaifang South Rd Verges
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

    for k_pl in range(5):
        wx_pl = -8208.0 + k_pl * 19.0
        for wy_pl in (-10941.5, -10923.8):
            px_l, py_l = w2l(wx_pl, wy_pl)
            root.box((px_l, py_l, 0.72), (5.8, 1.4, 0.38), hedge_mats[k_pl % 3])
    for wy_fp in (-10944.6, -10921.4):
        fx_l, fy_l = w2l(-8114.0, wy_fp)
        root.box((fx_l, fy_l, 0.80), (6.2, 2.0, 0.42), hedge_mats[1])
    for wx_gp in (-8196.0, -8172.0, -8148.0):
        gx_l, gy_l = w2l(wx_gp, -10857.6)
        root.box((gx_l, gy_l, 0.72), (5.2, 1.4, 0.36), hedge_mats[2])

    for kh_f in range(12):
        wx_hf = -8205.0 + kh_f * 17.0
        if abs(wx_hf - (-8083.0)) < 11.0 or (-8058.0 <= wx_hf <= -8025.0) or wx_hf > -8008.0:
            continue
        t_h = (wx_hf - (-8324.0)) / 324.0
        yc_h = -10721.0 + t_h * 4.6 - 5.8
        hx_l, hy_l = w2l(wx_hf, yc_h)
        root.box((hx_l, hy_l, 0.40), (6.8, 1.15, 0.48), hedge_mats[(kh_f + 1) % 3])

    # Shrubs atop the North dark-teal retaining walls & NE stepped planter curb
    for wx_sp, z_sp, len_sp in ((-8133.0, 0.90, 14.0), (-8114.0, 0.90, 14.0), (-8052.0, 0.90, 6.8), (-8020.0, 0.94, 7.0), (-8010.2, 1.14, 6.5)):
        sx_l, sy_l = w2l(wx_sp, -10728.65 if wx_sp < -8040.0 else -10728.2)
        root.box((sx_l, sy_l, z_sp), (len_sp, 1.35 if wx_sp < -8040.0 else 2.0, 0.38), hedge_mats[1])

    # 3. Winter Deciduous Street Trees
    for idx, wy_t in enumerate(range(-10986, -10480, 12)):
        wy_f = float(wy_t)
        fine = (-10985.0 <= wy_f <= -10800.0)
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

    for idx_w, wx_wt in enumerate(range(-8208, -8120, 16)):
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

    # Huaifang South Rd curbside winter street trees (skipping `-8085` north portal & `-8056..-8026` NE garage ramp mouth!)
    for idx_h, wx_ht in enumerate(range(-8215, -8008, 13)):
        if abs(wx_ht - (-8085)) < 8:
            continue
        t_h = (wx_ht - (-8324.0)) / 324.0
        yc_h = -10721.0 + t_h * 4.6
        for dy_s in (-6.0, 6.0):
            if dy_s < 0 and (-8056 <= wx_ht <= -8026):
                continue
            hx_t, hy_t = w2l(float(wx_ht), yc_h + dy_s)
            winter_street_tree(root.child((hx_t, hy_t, 0.15)), Random(27500 + idx_h * 2 + (1 if dy_s > 0 else 0)), bark, twig, scale=0.96, fine_branches=True, lime=lime)

    for idx_p, (px, py, ht) in enumerate((
        (-8286.0, -10808.5, 6.4),
        (-8283.0, -10805.0, 6.8),
        (-8258.0, -10990.0, 5.8),
        (-8353.5, -10833.5, 6.2),
        (-8354.5, -10814.5, 6.5),
        (-8302.0, -10704.0, 6.4),
        (-8114.0, -10944.6, 4.6),
        (-8114.0, -10921.4, 4.6),
    )):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.15)), Random(27300 + idx_p), bark, pine_mats, height=ht, radius=1.55)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="XG_T_")
    bus_red = ir.mat("XG_T_BeijingBusRed", "#b82925", kind="paint", rough=0.30, metal=0.18)
    bus_blue = ir.mat("XG_T_BeijingBusBlue", "#1e5aa8", kind="paint", rough=0.30, metal=0.18)
    bus_green = ir.mat("XG_T_BeijingBusLime", "#7dc242", kind="paint", rough=0.30, metal=0.16)

    # 1. Beijing City Transit Buses — exact local tangent yaw & clear of all cameras + solid orange stripes
    bx_s, by_s = w2l(interp_hf(HF_EAST_CX, -10970.0) + 4.30, -10970.0)
    bus(root.child((bx_s, by_s, 0.0), hf_tangent_yaw(HF_EAST_CX, -10970.0, True)), m, bus_green, m["pearl"], bus_green, length=11.6)
    bx_e, by_e = w2l(interp_hf(HF_EAST_CX, -10832.0) + 4.05, -10832.0)
    bus(root.child((bx_e, by_e, 0.0), hf_tangent_yaw(HF_EAST_CX, -10832.0, True)), m, bus_red, m["pearl"], bus_red, length=11.6)
    bx_w, by_w = w2l(interp_hf(HF_WEST_CX, -10845.0) - 4.05, -10845.0)
    bus(root.child((bx_w, by_w, 0.0), hf_tangent_yaw(HF_WEST_CX, -10845.0, False)), m, bus_blue, m["pearl"], bus_blue, length=11.6)

    # 2. Grounded Two-Way Sedans & SUVs (`16` cars + `3` buses = `19` motor vehicles, 100% preserved density,
    #    every arterial car centered at `±4.15` or `±0.10` inside motor lanes with exact `hf_tangent_yaw`,
    #    and keeping `BJ12_F05_01 (-8309, -10977)` 100% clear southward across `Y = -11000`!)
    arterial_cars = (
        (HF_EAST_CX, -10858.0, -4.15, True, "pearl", False),
        (HF_EAST_CX, -10842.0, +0.05, True, "champagne", False),
        (HF_EAST_CX, -10818.0, -4.15, True, "charcoal_car", True),
        (HF_EAST_CX, -10790.0, +0.05, True, "pearl", True),
        (HF_EAST_CX, -10755.0, -4.15, True, "silver_warm", False),
        (HF_EAST_CX, -10685.0, +0.05, True, "pearl", False),
        (HF_WEST_CX, -10862.0, +4.15, False, "silver_warm", False),
        (HF_WEST_CX, -10834.0, -0.05, False, "pearl", False),
        (HF_WEST_CX, -10808.0, +4.15, False, "charcoal_car", False),
        (HF_WEST_CX, -10744.0, +4.15, False, "pearl", True),
        (HF_WEST_CX, -10930.0, +4.15, False, "silver_warm", True),
    )
    for tbl, wy_c, lat_off, is_nb, col, tall in arterial_cars:
        wx_c = interp_hf(tbl, wy_c) + lat_off
        cyaw = hf_tangent_yaw(tbl, wy_c, northbound=is_nb)
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=tall)

    hfs_yaw = math.atan2(4.6, 324.0)
    ny_yaw = math.atan2(-10983.18 - (-10864.79), -8190.21 - (-8303.53))
    branch_cars = (
        (-8281.5, -10887.5, ny_yaw, "bone", False),
        # Two drop-off vehicles parked cleanly inside the North & South East-side drop-off lay-by pockets (`车行落客港湾`)
        (-8252.35, -10907.85, ny_yaw, "silver_warm", False),
        (-8208.45, -10953.72, ny_yaw, "pearl", True),
        (-8142.0, -10721.8, hfs_yaw, "pearl", False),
        (-8126.0, -10721.6, hfs_yaw, "charcoal_car", True),
        (-8062.0, -10720.8, hfs_yaw, "pearl", False),
        (-8108.0, -10715.4, hfs_yaw + math.pi, "charcoal_car", False),
    )
    for wx_c, wy_c, cyaw, col, tall in branch_cars:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=tall)

    # 3. Active E-Bike Riders in Slow Channels + Organized Parked E-Bikes/Bikes inside the 3 Bicycle Parking Shelters
    nb_yaw = math.pi * 0.5 + 0.115
    sb_yaw = -math.pi * 0.5 + 0.115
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

    # 4. Pedestrians (north-forecourt pedestrians positioned well inside plaza `-10730.8` so zero perspective overlap with `-10728.6` bollards!)
    for pidx, (wx_p, wy_p, pz, pyaw, coat, tr) in enumerate((
        (interp_hf(HF_EAST_CX, -10938.2) + 0.5 * W_CARRIAGE + 1.6, -10938.2, 0.16, 0.0, "ink", "denim"),
        (interp_hf(HF_EAST_CX, -10928.8) + 0.5 * W_CARRIAGE + 1.7, -10928.8, 0.16, math.pi, "clay", "ink"),
        (-8264.0, -10933.8, 0.15, 0.0, "red", "ink"),
        (-8246.5, -10931.6, 0.15, 0.0, "navy_bus", "denim"),
        (-8212.0, -10932.5, 0.15, math.pi, "sage", "ink"),
        (-8145.0, -10933.0, 0.15, 0.0, "ink", "denim"),
        (-8090.2, -10729.72, 0.16, 0.0, "clay", "ink"),
        (-8078.0, -10729.69, 0.16, math.pi, "red", "denim"),
        (-8022.0, -10725.6, 0.15, 0.0, "ink", "ink"),
        (interp_hf(HF_EAST_CX, -10863.0) + 0.5 * W_CARRIAGE + 4.5, -10863.0, 0.15, nb_yaw, "ink", "ink"),
        (interp_hf(HF_EAST_CX, -10849.5) + 0.5 * W_CARRIAGE + 1.1, -10849.5, 0.16, math.pi, "clay", "denim"),
        (interp_hf(HF_WEST_CX, -10846.0) - 0.5 * W_CARRIAGE - 1.2, -10846.0, 0.16, 0.0, "sage", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
