"""Camera gantries, curved white lampposts, limewashed winter tree rows & arterial traffic for F05 `xingong`."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import HF_EAST_CX, HF_WEST_CX, W_CARRIAGE, interp_hf, w2l


def _camera_gantry(root, steel_mat, wx: float, wy: float, span_x: float = 10.2, dir_sign: float = -1.0):
    """Galvanized traffic-monitoring L-gantry pole (`S17_axis` center-left & right-midground overhead poles!)."""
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

    # 1. Galvanized Traffic-Camera L-Gantries & Curved White Streetlamps (`S17_axis` center & right!)
    _camera_gantry(root, galv_steel, interp_hf(HF_EAST_CX, -10845.0) + 0.5 * W_CARRIAGE + 0.8, -10845.0, span_x=9.8, dir_sign=-1.0)
    _camera_gantry(root, galv_steel, interp_hf(HF_EAST_CX, -10802.0) - 0.5 * W_CARRIAGE - 0.8, -10802.0, span_x=9.5, dir_sign=1.0)
    _camera_gantry(root, galv_steel, interp_hf(HF_WEST_CX, -10815.0) - 0.5 * W_CARRIAGE - 0.8, -10815.0, span_x=9.5, dir_sign=1.0)

    for wy_l in range(-10965, -10520, 38):
        wy_f = float(wy_l)
        _curved_white_lamp(root, white_pole, lamp_emit, interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + 0.9, wy_f, arm_dir=-1.0)
        _curved_white_lamp(root, white_pole, lamp_emit, interp_hf(HF_WEST_CX, wy_f) - 0.5 * W_CARRIAGE - 0.9, wy_f, arm_dir=1.0)
        # Small festive red street-lamp lanterns visible along Huaifang West Rd in `S17_axis`!
        lx_r, ly_r = w2l(interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + 0.9, wy_f)
        root.cylinder((lx_r - 0.35, ly_r, 5.8), (lx_r - 0.35, ly_r, 6.2), 0.16, lantern_red, 8)

    # 2. Limewashed Winter Deciduous Tree Rows in Central Median & Both Sidewalks (`S17_axis` prominent white-trunk rows!)
    for idx, wy_t in enumerate(range(-10975, -10505, 15)):
        wy_f = float(wy_t)
        fine = -10900.0 <= wy_f <= -10810.0
        # Central median double staggered winter trees (pausing at U-turn & junction openings)
        if not (-10873.0 <= wy_f <= -10857.0 or -10815.0 <= wy_f <= -10781.0 or -10730.0 <= wy_f <= -10714.0):
            mx_c = 0.5 * (interp_hf(HF_WEST_CX, wy_f) + 0.5 * W_CARRIAGE + interp_hf(HF_EAST_CX, wy_f) - 0.5 * W_CARRIAGE)
            for dx_m, s_off in ((-1.6, 0.0), (1.6, 6.5)):
                lx_m, ly_m = w2l(mx_c + dx_m, wy_f + s_off)
                winter_street_tree(
                    root.child((lx_m, ly_m, 0.18)),
                    Random(26910 + idx * 2 + (1 if dx_m > 0 else 0)),
                    bark,
                    twig,
                    scale=0.98,
                    fine_branches=fine and dx_m > 0,
                    trunk_sides=14 if (fine and dx_m > 0) else 9,
                    lime=lime,
                )
        # East & West sidewalk winter street trees
        if not (-10874.0 <= wy_f <= -10855.0 or -10730.0 <= wy_f <= -10713.0):
            ex_s, ey_s = w2l(interp_hf(HF_EAST_CX, wy_f) + 0.5 * W_CARRIAGE + 3.1, wy_f)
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
            wx_s, wy_s = w2l(interp_hf(HF_WEST_CX, wy_f) - 0.5 * W_CARRIAGE - 3.1, wy_f + 4.0)
            winter_street_tree(root.child((wx_s, wy_s, 0.15)), Random(27110 + idx), bark, twig, scale=1.04, lime=lime)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="XG_T_")

    nb_yaw = math.pi * 0.5 + 0.115   # ~353.4 deg NNW northbound along East carriageway
    sb_yaw = -math.pi * 0.5 + 0.115  # ~173.4 deg SSE southbound along West carriageway

    # 1. Northbound & Southbound Sedans along Huaifang West Rd (`S17_axis` white & bronze cars ahead, keeping cameras clear!)
    fleet = (
        (interp_hf(HF_EAST_CX, -10832.0) - 3.8, -10832.0, nb_yaw, "pearl", False),
        (interp_hf(HF_EAST_CX, -10826.0) - 0.2, -10826.0, nb_yaw, "champagne", False),
        (interp_hf(HF_EAST_CX, -10785.0) - 3.6, -10785.0, nb_yaw, "pearl", True),
        (interp_hf(HF_WEST_CX, -10835.0) - 0.4, -10835.0, nb_yaw, "pearl", False),
        (interp_hf(HF_WEST_CX, -10815.0) + 3.2, -10815.0, sb_yaw, "charcoal_car", False),
        (interp_hf(HF_WEST_CX, -10930.0) - 2.2, -10930.0, sb_yaw, "silver_warm", True),
    )
    for wx_c, wy_c, cyaw, col, tall in fleet:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=tall)

    # 2. E-Bikes & Winter Pedestrians near the Bus Stop Shelter (`S17_axis` right!)
    for idx_e, wy_e in enumerate((-10858.0, -10846.5, -10844.5)):
        lx_e, ly_e = w2l(interp_hf(HF_EAST_CX, wy_e) + 0.5 * W_CARRIAGE + 4.3, wy_e)
        cycle(root.child((lx_e, ly_e, 0.15), 0.3 * (idx_e - 1)), m, m["pearl" if idx_e != 1 else "charcoal_car"], electric=True, rider=None)

    for pidx, (wx_p, wy_p, pyaw, coat, tr) in enumerate((
        (interp_hf(HF_EAST_CX, -10863.0) + 0.5 * W_CARRIAGE + 4.5, -10863.0, nb_yaw, "ink", "ink"),
        (interp_hf(HF_EAST_CX, -10850.5) + 0.5 * W_CARRIAGE + 1.1, -10850.5, math.pi, "clay", "denim"),
        (interp_hf(HF_WEST_CX, -10846.0) - 0.5 * W_CARRIAGE - 1.2, -10846.0, 0.0, "sage", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, 0.15), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
