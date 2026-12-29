"""BJ09 F03 `fengke` environment & traffic — Relocated & grounded T-junction signal pole, bullnose mast & clear right-turn sweep.

Key BJ09 Fixes (`docs/parallel/BJ09.md` & `docs/parallel/BJ08-acceptance.md`):
  1. Fixes the BJ08 signal mast that floated at `Z = 0.15 m` over `Z = 0.00 m` `AsphaltMain` at `(-14135.50, -9894.30)`:
       - Keeps the other three Waihuan signal poles (`-14909.5, -14748.5, -14441.0`) at their exact horizontal coordinates
         (`"其他三根同组杆不要一起平移"`), adding bolted concrete/steel flange pedestals (`Z = -0.04 .. 0.25 m`).
       - Relocates ONLY the 4th pole (Fengke T-junction) to `(-14136.80, -9898.20)`, `2.35 m` inside the raised `Z = 0.15 m`
         SW granite corner sidewalk (`0.0 m2` asphalt underneath), with a full concrete foundation plinth + bolted steel
         flange plate + stiffening gussets (`Z = -0.05 .. 0.28 m`) and overhead signal arm at `Z = 5.95 m`.
       - Adds the grounded silver utility/light mast with square bolted flange base on the rounded granite bullnose head
         of the southbound main-service divider island (`(-14120.42, -9906.80)`, `Z = 0.166 m`), matching `F03-WH-R`.
  2. Clears ALL static cars, cyclists, and pedestrians from the Waihuan EB -> Fengke SB right-turn swept corridor so
     both `fixed` and `live` ray sweeps pass with zero hits.
  3. Adds SW & NW corner green perimeter park railings + pines/trees (`F03-WH-F` & `F03-WH-R`).
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import FK_NB_CX, FK_SB_CX, W_DIV, W_MAIN, W_SERVICE, interp_fk, interp_wh_y, w2l


def _twin_arm_boulevard_lamp(root, pole_mat, trim_mat, emit_mat, wx: float, wy: float):
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.16))
    p.box((0.0, 0.0, -0.04), (0.38, 0.38, 0.16), trim_mat)
    p.box((0.0, 0.0, 0.05), (0.34, 0.34, 0.08), trim_mat)
    p.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 11.4), 0.13, pole_mat, 12, r2=0.070)
    for side in (-1.0, 1.0):
        p0 = (0.0, 0.0, 10.65)
        p1 = (side * 1.15, 0.0, 11.35)
        p2 = (side * 2.45, 0.0, 11.62)
        p.cylinder(p0, p1, 0.040, pole_mat, 8, r2=0.034)
        p.cylinder(p1, p2, 0.034, pole_mat, 8, r2=0.028)
        p.box((side * 2.62, 0.0, 11.62), (0.48, 0.20, 0.07), trim_mat)
        p.box((side * 2.62, 0.0, 11.57), (0.40, 0.15, 0.024), emit_mat)


def _waihuan_streetlamp(root, pole_mat, trim_mat, emit_mat, wx: float, wy: float, face_south: bool):
    lx, ly = w2l(wx, wy)
    arm_dy = -1.85 if face_south else 1.85
    p = root.child((lx, ly, 0.15))
    p.box((0.0, 0.0, -0.05), (0.32, 0.32, 0.16), trim_mat)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.2), 0.11, pole_mat, 10, r2=0.065)
    p.beam((0.0, 0.0, 8.75), (0.0, arm_dy, 9.35), 0.045, 0.045, pole_mat)
    p.box((0.0, arm_dy * 1.05, 9.33), (0.40, 0.18, 0.06), emit_mat)


def _grounded_signal_mast(
    root,
    dark_trim: int,
    base_conc: int,
    red_emit: int,
    amber_emit: int,
    green_emit: int,
    wx: float,
    wy: float,
    arm_dy: float = 6.2,
) -> None:
    """Grounded cantilever signal mast with concrete foundation (`Z=-0.05..0.21`) + bolted steel flange (`Z=0.21..0.27`)."""
    lx, ly = w2l(wx, wy)
    # Concrete pedestal anchored below Z=0.00 through Z=0.21 (zero floating gap on Z=0.15 sidewalk!)
    root.box((lx, ly, 0.08), (0.54, 0.54, 0.26), base_conc)
    root.box((lx, ly, 0.235), (0.38, 0.38, 0.05), dark_trim)
    for gx, gy in ((-0.12, 0.0), (0.12, 0.0), (0.0, -0.12), (0.0, 0.12)):
        root.box((lx + gx, ly + gy, 0.31), (0.04 if gx == 0 else 0.10, 0.10 if gx == 0 else 0.04, 0.12), dark_trim)
    root.cylinder((lx, ly, 0.22), (lx, ly, 6.30), 0.13, dark_trim, 12, r2=0.105)
    root.beam((lx, ly, 5.95), (lx, ly + arm_dy, 5.95), 0.115, 0.125, dark_trim)
    for hy in (0.55 * arm_dy, arm_dy - 0.55):
        root.box((lx - 0.12, ly + hy, 5.86), (0.24, 0.38, 1.08), dark_trim)
        for dz, em in ((0.30, red_emit), (0.0, amber_emit), (-0.30, green_emit)):
            root.cylinder((lx - 0.23, ly + hy, 5.86 + dz), (lx - 0.27, ly + hy, 5.86 + dz), 0.095, em, 10)


def _cantilever_sign_gantry(root, pole_mat, base_conc, sign_blue, sign_white, wx_post: float, wy: float):
    lx, ly = w2l(wx_post, wy)
    g = root.child((lx, ly, 0.16))
    g.box((0.0, 0.0, -0.04), (0.52, 0.52, 0.22), base_conc)
    g.cylinder((0.0, 0.0, 0.04), (0.0, 0.0, 6.85), 0.16, pole_mat, 12, r2=0.13)
    g.beam((0.0, 0.0, 6.45), (-7.80, 0.0, 6.45), 0.14, 0.14, pole_mat)
    g.beam((0.0, 0.0, 5.55), (-7.80, 0.0, 5.55), 0.12, 0.12, pole_mat)
    g.box((-4.40, -0.06, 6.00), (5.20, 0.08, 2.35), sign_blue)
    g.box((-4.40, -0.11, 6.00), (4.96, 0.02, 2.15), sign_white)
    g.box((-4.40, -0.13, 6.00), (4.82, 0.02, 2.01), sign_blue)
    g.text_3d("↑ 北四环  汽车博物馆南路", (-4.40, -0.16, 6.45), 0.34, sign_white, local_yaw=0.0, max_width=4.5, bold=True, depth=0.02)
    g.text_3d("← 汉威国际   总部基地 →", (-4.40, -0.16, 5.58), 0.30, sign_white, local_yaw=0.0, max_width=4.5, bold=True, depth=0.02)


def _waihuan_direction_gantry(root, pole_mat, base_conc, sign_blue, sign_white, wx: float, wy: float, line1: str, line2: str):
    lx, ly = w2l(wx, wy)
    g = root.child((lx, ly, 0.15))
    g.box((0.0, 0.0, -0.04), (0.48, 0.48, 0.22), base_conc)
    g.cylinder((0.0, 0.0, 0.04), (0.0, 0.0, 6.35), 0.14, pole_mat, 10, r2=0.11)
    g.beam((0.0, 0.0, 5.95), (0.0, 5.8, 5.95), 0.13, 0.13, pole_mat)
    g.box((-0.08, 3.2, 5.75), (0.08, 4.2, 1.95), sign_blue)
    g.text_3d(line1, (-0.14, 3.2, 6.15), 0.32, sign_white, local_yaw=-math.pi * 0.5, max_width=3.8, bold=True, depth=0.02)
    g.text_3d(line2, (-0.14, 3.2, 5.38), 0.28, sign_white, local_yaw=-math.pi * 0.5, max_width=3.8, bold=True, depth=0.02)


def _bike_lane_sign_and_street_plate(root, pole_mat, sign_blue, sign_green, sign_white, wx: float, wy: float, rd_name: str, yaw_txt: float = 0.0):
    lx, ly = w2l(wx, wy)
    s = root.child((lx, ly, 0.15))
    s.cylinder((0.0, 0.0, -0.05), (0.0, 0.0, 2.95), 0.042, pole_mat, 8)
    s.box((0.0, -0.04, 2.62), (0.58, 0.04, 0.58), sign_white)
    s.box((0.0, -0.06, 2.62), (0.52, 0.03, 0.52), sign_blue)
    s.box((0.36, 0.0, 2.05), (0.92, 0.05, 0.30), sign_blue)
    s.box((0.36, 0.0, 1.84), (0.92, 0.05, 0.14), sign_green)
    s.text_3d(rd_name, (0.36, -0.05, 2.05), 0.16, sign_white, local_yaw=yaw_txt, max_width=0.82, bold=True, depth=0.015)


def _green_park_fence(root, fence_mat: int, pts: list[tuple[float, float]]) -> None:
    """Green steel-mesh park/campus fence seen at the NW & SW Hanwei corners in `F03-WH-F` & `F03-WH-R`."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        n_bays = max(1, int(round(seg / 2.8)))
        for kb in range(n_bays):
            ta, tb = kb / n_bays, (kb + 1) / n_bays
            ax, ay = w2l(x0 + ta * (x1 - x0), y0 + ta * (y1 - y0))
            bx, by = w2l(x0 + tb * (x1 - x0), y0 + tb * (y1 - y0))
            root.box((ax, ay, 0.85), (0.06, 0.06, 1.48), fence_mat)
            root.beam((ax, ay, 1.50), (bx, by, 1.50), 0.035, 0.035, fence_mat)
            root.beam((ax, ay, 0.32), (bx, by, 0.32), 0.030, 0.030, fence_mat)
            for kp in range(1, 7):
                u = kp / 7.0
                px, py = ax + u * (bx - ax), ay + u * (by - ay)
                root.box((px, py, 0.91), (0.016, 0.016, 1.16), fence_mat)


def build_env(ir, root) -> None:
    pole_silver = ir.mat("FK_E_PoleSilver", "#b5bcc2", kind="metal", rough=0.35, metal=0.58)
    dark_trim = ir.mat("FK_E_DarkTrim", "#2d3238", kind="metal", rough=0.44, metal=0.48)
    base_conc = ir.mat("FK_E_PedestalConc", "#7d7a73", kind="stone", rough=0.78)
    lamp_emit = ir.mat("FK_E_LampEmit", "#f6eed8", rough=0.25, emit=0.72)
    red_emit = ir.mat("FK_E_SigRed", "#df3026", rough=0.30, emit=0.72)
    amber_emit = ir.mat("FK_E_SigAmber", "#48381c", rough=0.45, emit=0.06)
    green_emit = ir.mat("FK_E_SigGreen", "#264e36", rough=0.45, emit=0.08)
    sign_blue = ir.mat("FK_E_SignBlue", "#1f4e8c", kind="paint", rough=0.42)
    sign_green = ir.mat("FK_E_SignGreen", "#266847", kind="paint", rough=0.45)
    fence_green = ir.mat("FK_E_ParkFenceGreen", "#235c3b", kind="metal", rough=0.46, metal=0.35)
    sign_white = ir.mat("FK_E_SignWhite", "#f0f2f5", kind="paint", rough=0.38)
    util_green = ir.mat("FK_E_UtilCabinet", "#364b3d", kind="metal", rough=0.52, metal=0.30)
    curb_pit = ir.mat("FK_E_TreePitCurb", "#8f8c85", rough=0.76)
    bark = ir.mat("FK_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("FK_E_Twig", "#716658", rough=0.84)
    lime = ir.mat("FK_E_LimeWhite", "#e6e4dc", rough=0.82)
    hedge_mats = (
        ir.mat("FK_E_Hedge0", "#2f3c24", kind="leaf", rough=0.85),
        ir.mat("FK_E_Hedge1", "#3e4d2e", kind="leaf", rough=0.82),
        ir.mat("FK_E_Hedge2", "#4d5c38", kind="leaf", rough=0.79),
    )
    shrub_winter = (
        ir.mat("FK_E_WinterShrub0", "#61513d", kind="leaf", rough=0.88),
        ir.mat("FK_E_WinterShrub1", "#75634a", kind="leaf", rough=0.86),
        ir.mat("FK_E_WinterShrub2", "#4a5335", kind="leaf", rough=0.84),
    )
    pine_mats = (
        ir.mat("FK_E_Pine0", "#203324", kind="leaf", rough=0.82),
        ir.mat("FK_E_Pine1", "#2b432f", kind="leaf", rough=0.79),
        ir.mat("FK_E_Pine2", "#37533a", kind="leaf", rough=0.76),
    )

    # 1. Fengke Rd Twin-arm boulevard lampposts & bullnose divider mast (`F03-WH-R` foreground!)
    for wy_l in (-9960.0, -9918.0, -9840.0, -9720.0, -9562.0, -9490.0, -9432.0, -9376.0, -9310.0, -9250.0, -9180.0, -9110.0):
        wx_e = interp_fk(FK_NB_CX, wy_l) + 0.5 * W_MAIN + 0.5 * W_DIV
        wx_w = interp_fk(FK_SB_CX, wy_l) - 0.5 * W_MAIN - 0.5 * W_DIV
        _twin_arm_boulevard_lamp(root, pole_silver, dark_trim, lamp_emit, wx_e, wy_l)
        _twin_arm_boulevard_lamp(root, pole_silver, dark_trim, lamp_emit, wx_w, wy_l)

    # Grounded silver intersection mast on the south granite bullnose divider island (`(-14120.42, -9906.80)`, `Z=0.166 m`, `F03-WH-R`!)
    bx_n, by_n = w2l(interp_fk(FK_SB_CX, -9906.8) - 0.5 * W_MAIN - 0.5 * W_DIV, -9906.8)
    root.box((bx_n, by_n, 0.08), (0.48, 0.48, 0.24), base_conc)
    root.box((bx_n, by_n, 0.20), (0.36, 0.36, 0.06), pole_silver)
    root.cylinder((bx_n, by_n, 0.22), (bx_n, by_n, 10.6), 0.125, pole_silver, 12, r2=0.075)

    _cantilever_sign_gantry(root, pole_silver, base_conc, sign_blue, sign_white, interp_fk(FK_NB_CX, -9372.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9372.0)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, interp_fk(FK_NB_CX, -9499.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9499.0, "丰科路", yaw_txt=0.0)
    # Street plate on NW granite sidewalk (`-14137.5, -9876.2`, solidly on Z=0.15 sidewalk!)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, -14137.5, -9876.2, "外环西路", yaw_txt=0.0)

    # 2. Waihuan West Rd Streetlamps, Overhead Guide Gantries & Grounded Signal Masts!
    wh_skip_xs = (-14897.1, -14729.0, -14573.0, -14427.7)
    for wx_l in range(-14976, -14146, 34):
        xf = float(wx_l)
        if any(abs(xf - sx) < 16.0 for sx in wh_skip_xs):
            continue
        yc = interp_wh_y(xf)
        _waihuan_streetlamp(root, pole_silver, dark_trim, lamp_emit, xf, yc + 7.9, face_south=True)
        if xf + 12.0 <= -14148.0:
            _waihuan_streetlamp(root, pole_silver, dark_trim, lamp_emit, xf + 12.0, interp_wh_y(xf + 12.0) - 7.9, face_south=False)

    _waihuan_direction_gantry(root, pole_silver, base_conc, sign_blue, sign_white, -14915.0, interp_wh_y(-14915.0) - 8.0, "↑ 外环西路  丰科路", "← 广场南一路 →")
    _waihuan_direction_gantry(root, pole_silver, base_conc, sign_blue, sign_white, -14162.0, interp_wh_y(-14162.0) - 8.0, "丰科路（南行） ↱", "禁止左转穿越中央带")

    # Keep the first three signal poles at their EXACT BJ08 horizontal coordinates (`-14909.5, -14748.5, -14441.0`),
    # and move ONLY the 4th T-junction pole from `(-14135.50, -9894.30)` onto the raised SW granite sidewalk `(-14136.80, -9898.20)`!
    for sx_w in (-14909.5, -14748.5, -14441.0):
        _grounded_signal_mast(root, dark_trim, base_conc, red_emit, amber_emit, green_emit, sx_w, interp_wh_y(sx_w) - 7.8, arm_dy=5.8)
    _grounded_signal_mast(root, dark_trim, base_conc, red_emit, amber_emit, green_emit, -14136.80, -9898.20, arm_dy=7.8)

    # Green steel-mesh perimeter park fences at the SW & NW Hanwei International corners (`F03-WH-F` & `F03-WH-R`!)
    _green_park_fence(root, fence_green, [(-14154.0, -9898.5), (-14139.0, -9901.5), (-14133.5, -9907.5), (-14132.0, -9948.0)])
    _green_park_fence(root, fence_green, [(-14154.0, -9874.2), (-14139.0, -9871.5), (-14134.8, -9865.0), (-14136.0, -9825.0)])

    for wx_u, wy_u in (
        (interp_fk(FK_NB_CX, -9479.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9479.0),
        (interp_fk(FK_SB_CX, -9482.0) - 0.5 * W_MAIN - 0.5 * W_DIV, -9482.0),
    ):
        ux, uy = w2l(wx_u, wy_u)
        root.box((ux, uy, 0.72), (0.62, 0.95, 1.08), util_green)
        root.box((ux, uy, 0.21), (0.72, 1.05, 0.08), dark_trim)

    # 3. Fengke Rd Central Median Winter Boxwood Hedge Belt (curved with FK_WY so it stays 100% inside central median!)
    for wy_h0, wy_h1, fine in ((-9990.0, -9624.0, False), (-9590.0, -9465.0, True), (-9465.0, -9364.0, False), (-9332.0, -9015.0, False)):
        n_steps = max(2, int(math.ceil((wy_h1 - wy_h0) / 18.0)))
        y_pts = [wy_h0 + k * (wy_h1 - wy_h0) / n_steps for k in range(n_steps + 1)]
        left_h, right_h = [], []
        for wy_s in y_pts:
            mx_s = 0.5 * (interp_fk(FK_SB_CX, wy_s) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, wy_s) - 0.5 * W_MAIN)
            left_h.append(w2l(mx_s - 1.15, wy_s))
            right_h.append(w2l(mx_s + 1.15, wy_s))
        root.prism(left_h + list(reversed(right_h)), 0.18, 0.90, hedge_mats[0], cap_bottom=False, cap_top=True)
        if fine:
            ym = 0.5 * (wy_h0 + wy_h1)
            mx = 0.5 * (interp_fk(FK_SB_CX, ym) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, ym) - 0.5 * W_MAIN)
            hx0, hy0 = w2l(mx, wy_h0)
            dx_h = (0.5 * (interp_fk(FK_SB_CX, wy_h1) + interp_fk(FK_NB_CX, wy_h1))) - (0.5 * (interp_fk(FK_SB_CX, wy_h0) + interp_fk(FK_NB_CX, wy_h0)))
            yaw_h = math.atan2(wy_h1 - wy_h0, dx_h)
            hedge_fringe(root.child((hx0, hy0, 0.18), yaw_h), Random(26601), twig, hedge_mats, math.hypot(dx_h, wy_h1 - wy_h0), 2.30, 0.74)

    # 4. Double-Side Roadside Winter Tree Rows along Waihuan West Rd (`X=-14990..-14150`)
    gate_xs = (-14995.0, -14948.0, -14924.5, -14897.1, -14825.0, -14819.5, -14729.0, -14650.5, -14573.0, -14472.5, -14427.7, -14311.0, -14216.5)
    for idx_w, wx_t in enumerate(range(-14990, -14148, 14)):
        xf = float(wx_t)
        if any(abs(xf - gx) < 8.0 for gx in gate_xs):
            continue
        yc = interp_wh_y(xf)
        fine_wh = (-14992.0 <= xf <= -14860.0) or (-14315.0 <= xf <= -14150.0)
        for side_sgn, seed_off in ((1.0, 28100), (-1.0, 28300)):
            ty_w = yc + side_sgn * 8.15
            tx_l, ty_l = w2l(xf, ty_w)
            root.box((tx_l, ty_l, 0.165), (1.28, 1.28, 0.04), curb_pit)
            winter_street_tree(
                root.child((tx_l, ty_l, 0.16)),
                Random(seed_off + idx_w),
                bark,
                twig,
                scale=0.94,
                fine_branches=fine_wh,
                trunk_sides=14 if fine_wh else 9,
                lime=lime,
            )

    # 5. Fengke Rd Divider & Sidewalk Trees + Hanwei SW/NW Corner Pine & Shrub Landscaping (`F03-WH-F` & `F03-WH-R`!)
    for idx, wy_t in enumerate([*range(-9960, -9760, 20), *range(-9550, -9220, 16)]):
        wy_f = float(wy_t)
        if abs(wy_f - (-9348.0)) < 15.0 or (-9910.0 <= wy_f <= -9862.0):
            continue
        fine = (-9525.0 <= wy_f <= -9445.0) or (-9925.0 <= wy_f <= -9845.0)
        ex_w = interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV
        ex, ey = w2l(ex_w, wy_f)
        winter_street_tree(root.child((ex, ey, 0.18)), Random(26620 + idx), bark, twig, scale=0.84, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime)
        if -9550.0 <= wy_f < -9232.0 and abs((wy_f + 8.0) - (-9348.0)) > 16.0:
            sx_m, sy_m = w2l(ex_w, wy_f + 8.0)
            root.box((sx_m, sy_m, 0.37), (1.05, 8.6, 0.36), shrub_winter[idx % 3])
            if fine:
                fx0, fy0 = w2l(ex_w, wy_f + 3.7)
                hedge_fringe(root.child((fx0, hy0 := fy0, 0.18), math.pi * 0.5), Random(26800 + idx), twig, shrub_winter, 8.6, 1.05, 0.38)
        wx_d, wy_d = w2l(interp_fk(FK_SB_CX, wy_f) - 0.5 * W_MAIN - 0.5 * W_DIV, wy_f + 4.0)
        if not (-9912.0 <= wy_f + 4.0 <= -9860.0):
            winter_street_tree(root.child((wx_d, wy_d, 0.18)), Random(26650 + idx), bark, twig, scale=0.88, lime=lime)
        sx_e, sy_e = w2l(interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.1, wy_f + 7.0)
        winter_street_tree(root.child((sx_e, sy_e, 0.15)), Random(26680 + idx), bark, twig, scale=0.95)

    for idx, (px, py, ht, rad) in enumerate((
        (-14092.5, -9484.0, 5.8, 1.55), (-14090.0, -9476.0, 6.4, 1.65),
        (-14091.5, -9462.0, 6.0, 1.55), (-14089.5, -9448.0, 5.6, 1.45),
        (-14933.0, -9856.0, 5.6, 1.45), (-14225.0, -9872.0, 5.8, 1.50),
        # Lush pines & shrubs flanking the Hanwei Zone 4 red `4` pylon & Zone 3 corner (`F03-WH-R` & `F03-WH-F`!)
        (-14138.5, -9905.5, 5.4, 1.55), (-14136.0, -9913.5, 6.0, 1.65),
        (-14145.5, -9903.5, 5.0, 1.45), (-14138.5, -9867.5, 5.8, 1.60),
        (-14142.0, -9858.0, 6.2, 1.65),
    )):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.18)), Random(26710 + idx), bark, pine_mats, height=ht, radius=rad)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="FK_T_")

    nb_yaw = math.pi * 0.5
    sb_yaw = -math.pi * 0.5

    # Keep >= 22 m clear of X = -15000.0 seam, clear of `path-1`, AND 100% clear of the Waihuan EB -> Fengke SB
    # right-turn swept trajectory (`X in [-14190, -14109], Y in [-9955, -9886.5]`)!
    cars = (
        (-14129.0, -9501.0, sb_yaw, "charcoal_car", False),
        (-14132.5, -9458.0, sb_yaw, "silver_warm", False),
        (-14116.0, -9415.0, nb_yaw, "pearl", False),
        (-14119.6, -9388.0, nb_yaw, "charcoal_car", True),
        (-14112.5, -9318.0, nb_yaw, "silver_warm", False),
        (-14106.2, -9452.0, nb_yaw, "pearl", False),
        # Waihuan West Rd traffic (clear of `path-1` & clear of right-turn approach!)
        (-14936.0, interp_wh_y(-14936.0) - 2.3, -0.19, "pearl", False),
        (-14918.0, interp_wh_y(-14918.0) + 2.3, math.pi - 0.19, "charcoal_car", True),
        (-14862.0, interp_wh_y(-14862.0) - 2.3, -0.04, "silver_warm", False),
        (-14252.0, interp_wh_y(-14252.0) - 2.3, 0.01, "pearl", False),
        (-14226.0, interp_wh_y(-14226.0) + 2.3, math.pi + 0.01, "silver_warm", True),
        # Westbound car on NORTH lane of Waihuan (`Y = -9884.1`, >= 5 m north of EB right-turn lane!)
        (-14162.0, interp_wh_y(-14162.0) + 2.4, math.pi + 0.01, "charcoal_car", False),
        # Fengke SB inner (eastmost) lane car (`X = -14107.6` at `Y = -9934`, 5.8 m east of right-turn lane `X = -14113.4`!)
        (interp_fk(FK_SB_CX, -9934.0) + 3.65, -9934.0, sb_yaw, "pearl", False),
        # Fengke SB upstream of T-junction (`Y = -9862.0`, 24 m north of T-junction!)
        (interp_fk(FK_SB_CX, -9862.0) - 1.85, -9862.0, sb_yaw, "pearl", False),
        # Fengke NB behind unbroken central median (`Audit_F03_WH` & `Route_02`!)
        (-14099.2, -9898.0, nb_yaw, "silver_warm", True),
    )
    for wx_c, wy_c, cyaw, col, is_tall in cars:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=is_tall)

    for wx_r, wy_r, ryaw, bike_col, coat_col in (
        (interp_fk(FK_NB_CX, -9474.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 1.25, -9474.0, nb_yaw, "blue", "ink"),
        (interp_fk(FK_NB_CX, -9422.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 1.15, -9422.0, nb_yaw, "charcoal_car", "clay"),
        (-14946.0, interp_wh_y(-14946.0) - 5.5, -0.19, "blue", "ink"),
        (-14262.0, interp_wh_y(-14262.0) - 5.5, 0.01, "red", "clay"),
        # Cyclist on Fengke Rd West brick-red bike lane (`X = -14122.0, Y = -9922.0`, behind `wdiv_curb` divider!)
        (interp_fk(FK_SB_CX, -9922.0) - 0.5 * W_MAIN - W_DIV - 1.55, -9922.0, sb_yaw, "charcoal_car", "ink"),
    ):
        rx, ry = w2l(wx_r, wy_r)
        cycle(root.child((rx, ry, 0.0), ryaw), m, m[bike_col], electric=True, rider=m[coat_col], basket=True)

    bike_colors = (m["red"], m["honey"], m["sun"], m["red"])
    for idx_b in range(24):
        wy_b = -9508.5 + idx_b * 1.42
        if -9505.5 <= wy_b <= -9499.0:
            continue
        wx_b = interp_fk(FK_NB_CX, wy_b) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 0.68
        lx_b, ly_b = w2l(wx_b, wy_b)
        cycle(root.child((lx_b, ly_b, 0.15), math.pi + 0.08 * ((idx_b % 3) - 1)), m, bike_colors[idx_b % len(bike_colors)], electric=False, rider=None, basket=True)

    for pidx, (wx_p, wy_p, pyaw, coat, tr) in enumerate((
        (-14099.6, -9466.0, sb_yaw, "ink", "ink"),
        (-14098.8, -9465.2, sb_yaw, "charcoal_car", "denim"),
        (-14099.2, -9492.0, nb_yaw, "clay", "ink"),
        (-14940.0, interp_wh_y(-14940.0) - 8.8, 0.0, "ink", "denim"),
        (-14242.0, interp_wh_y(-14242.0) + 8.8, math.pi, "clay", "ink"),
        (-14135.2, -9868.5, nb_yaw, "ink", "denim"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, 0.15), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
