"""BJ12 F03 `fengke` environment & traffic — `BD_008 F03-ZD` bilateral boxwood + purple-leaf median hedges, symmetrical island lamps & `"↗ 辅路"` signs.

Key BJ12 Revisions (`docs/parallel/BJ12-work.md`, `BD_008 F03-ZD-F/R`, `BJ11_F03_01`, `BD_006 F03-YZ-F/R`, `BD_005 F03-WH-F/R`):
  1. Replaces the single-block green median hedge with authentic **bilateral multi-height trimmed boxwood (`黄杨`, lower
     `Z = 0.18 .. 0.76 m`) and reddish-purple barberry/loropetalum (`紫叶灌木`, taller `Z = 0.18 .. 1.02 m`) shrub belts**
     flanking **BOTH sides** of the central black iron picket fence (`med_cx ± 0.16 .. ± 1.24 m`), textured with organic
     `hedge_fringe` across the entire `BJ11_F03_01` and `S18_axis` views!
  2. Keeps **ZERO lampposts inside the central median**; places symmetrical silver gull-wing arched twin-arm lampposts
     strictly on the East & West main-service divider island heads (`Y = -9978..-9110`, including paired island-head
     lamps at `Y = -9626.0, -9589.5, -9444.5, -9366.5, -9329.5`), accompanied by blue vertical **`"↗ 辅路"` / `"↖ 辅路"`**
     auxiliary-road entrance signs and golden-yellow spring forsythia island-head beds (`F03-ZD-F/R`)!
  3. Preserves all `15` motor vehicles (`traffic.json`: `issues = []`, `warnings = []`) centered on their interpolated
     lane centerlines and aligned to exact local road tangents.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import (
    FK_NB_CX,
    FK_SB_CX,
    W_DIV,
    W_MAIN,
    W_SERVICE,
    fk_med_cx,
    fk_tangent_yaw,
    interp_fk,
    interp_wh_y,
    w2l,
    wh_tangent_yaw,
)


def _twin_arm_boulevard_lamp(root, pole_mat, base_conc, trim_mat, emit_mat, wx: float, wy: float, lamp_yaw: float = 0.0):
    """Symmetrical gull-wing arched gooseneck twin-arm boulevard lamppost on East & West main-service dividers (`F03-ZD-F/R`)."""
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.16), lamp_yaw)
    p.box((0.0, 0.0, -0.06), (0.44, 0.44, 0.22), base_conc)
    p.box((0.0, 0.0, 0.06), (0.34, 0.34, 0.05), pole_mat)
    p.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 10.55), 0.128, pole_mat, 12, r2=0.072)
    arch_pts = (
        (0.00, 10.15),
        (0.45, 11.05),
        (1.18, 11.58),
        (1.92, 11.72),
        (2.52, 11.62),
    )
    for side in (-1.0, 1.0):
        for (x0, z0), (x1, z1) in zip(arch_pts, arch_pts[1:]):
            p.cylinder((side * x0, 0.0, z0), (side * x1, 0.0, z1), 0.038, pole_mat, 8, r2=0.030)
        p.box((side * 2.68, 0.0, 11.60), (0.50, 0.21, 0.075), trim_mat)
        p.box((side * 2.68, 0.0, 11.55), (0.42, 0.16, 0.025), emit_mat)


def _aux_road_island_sign(root, pole_mat: int, base_conc: int, sign_blue: int, sign_white: int, wx: float, wy: float, face_north: bool, arrow_txt: str = "↗") -> None:
    """Blue vertical `"↗ 辅路"` auxiliary-road entrance signpost on main-service divider island heads (`BD_008 F03-ZD-R`!)."""
    lx, ly = w2l(wx, wy)
    yaw_s = math.pi if face_north else 0.0
    s = root.child((lx, ly, 0.16), yaw_s)
    s.box((0.0, 0.0, -0.04), (0.28, 0.28, 0.16), base_conc)
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.65), 0.048, pole_mat, 10)
    s.box((0.0, -0.05, 2.95), (0.94, 0.05, 1.48), sign_white)
    s.box((0.0, -0.07, 2.95), (0.86, 0.03, 1.40), sign_blue)
    s.text_3d(arrow_txt, (0.0, -0.095, 3.25), 0.36, sign_white, local_yaw=0.0, max_width=0.72, bold=True, depth=0.015)
    s.text_3d("辅路", (0.0, -0.095, 2.62), 0.28, sign_white, local_yaw=0.0, max_width=0.76, bold=True, depth=0.015)


def _no_stopping_sign_post(
    root,
    pole_mat: int,
    base_conc: int,
    sign_blue: int,
    sign_red: int,
    sign_white: int,
    wx: float,
    wy: float,
    yaw_rad: float,
    sub_label: str = "主辅路",
    with_right_turn_plate: bool = False,
) -> None:
    lx, ly = w2l(wx, wy)
    s = root.child((lx, ly, 0.15), yaw_rad)
    s.box((0.0, 0.0, -0.05), (0.26, 0.26, 0.16), base_conc)
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.18), 0.040, pole_mat, 10)
    s.cylinder((0.0, -0.035, 2.86), (0.0, -0.055, 2.86), 0.31, sign_red, 18)
    s.cylinder((0.0, -0.056, 2.86), (0.0, -0.066, 2.86), 0.235, sign_blue, 18)
    s.beam((-0.17, -0.070, 3.03), (0.17, -0.070, 2.69), 0.055, 0.015, sign_red)
    s.beam((-0.17, -0.070, 2.69), (0.17, -0.070, 3.03), 0.055, 0.015, sign_red)
    s.box((0.0, -0.048, 2.38), (0.46, 0.028, 0.22), sign_white)
    if sub_label:
        s.text_3d(sub_label, (0.0, -0.068, 2.38), 0.10, sign_blue, local_yaw=0.0, max_width=0.38, bold=True, depth=0.012)
    if with_right_turn_plate:
        s.box((0.0, -0.048, 1.98), (0.52, 0.030, 0.42), sign_white)
        s.box((0.0, -0.062, 1.98), (0.47, 0.018, 0.37), sign_blue)
        s.text_3d("右转 ↱", (0.0, -0.076, 1.98), 0.14, sign_white, local_yaw=0.0, max_width=0.40, bold=True, depth=0.012)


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
    lx, ly = w2l(wx, wy)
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
    sign_red = ir.mat("FK_E_SignRed", "#c92b27", kind="paint", rough=0.40)
    sign_green = ir.mat("FK_E_SignGreen", "#266847", kind="paint", rough=0.45)
    fence_green = ir.mat("FK_E_ParkFenceGreen", "#235c3b", kind="metal", rough=0.46, metal=0.35)
    sign_white = ir.mat("FK_E_SignWhite", "#f0f2f5", kind="paint", rough=0.38)
    util_green = ir.mat("FK_E_UtilCabinet", "#364b3d", kind="metal", rough=0.52, metal=0.30)
    curb_pit = ir.mat("FK_E_TreePitCurb", "#8f8c85", rough=0.76)
    bark = ir.mat("FK_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("FK_E_Twig", "#716658", rough=0.84)
    lime = ir.mat("FK_E_LimeWhite", "#e6e4dc", rough=0.82)
    forsythia_mats = (
        ir.mat("FK_E_Forsythia0", "#9c8730", kind="leaf", rough=0.85),
        ir.mat("FK_E_Forsythia1", "#b2992c", kind="leaf", rough=0.83),
        ir.mat("FK_E_Forsythia2", "#6c6533", kind="leaf", rough=0.86),
    )
    boxwood_mats = (
        ir.mat("FK_E_Hedge0", "#3a4d27", kind="leaf", rough=0.84),
        ir.mat("FK_E_Hedge1", "#4b6131", kind="leaf", rough=0.81),
        ir.mat("FK_E_Hedge2", "#5d733c", kind="leaf", rough=0.78),
    )
    purple_mats = (
        ir.mat("FK_E_PurpleShrub0", "#492b31", kind="leaf", rough=0.85),
        ir.mat("FK_E_PurpleShrub1", "#5c353d", kind="leaf", rough=0.82),
        ir.mat("FK_E_PurpleShrub2", "#3d2429", kind="leaf", rough=0.86),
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

    # 1. Symmetrical Silver Arched Twin-Arm Boulevard Lampposts strictly on East & West Main-Service Divider Islands
    #    (ZERO lampposts in central median, paired on island heads per `BD_008 F03-ZD-F/R`!)
    west_lamp_ys = (
        -9978.0, -9942.0, -9906.8, -9865.5, -9824.0, -9774.0, -9720.0, -9672.0, -9626.5,
        -9589.5, -9540.0, -9490.0, -9445.5, -9418.0, -9366.5, -9329.5, -9276.0, -9220.0, -9160.0, -9100.0,
    )
    east_lamp_ys = (
        -9960.0, -9916.0, -9872.0, -9824.0, -9774.0, -9720.0, -9672.0, -9626.5,
        -9589.5, -9540.0, -9490.0, -9438.0, -9375.0, -9329.5, -9276.0, -9220.0, -9160.0, -9100.0,
    )
    for wy_l in west_lamp_ys:
        wx_w = interp_fk(FK_SB_CX, wy_l) - 0.5 * W_MAIN - 0.5 * W_DIV
        lyaw = fk_tangent_yaw(FK_SB_CX, wy_l, northbound=True) - math.pi * 0.5
        _twin_arm_boulevard_lamp(root, pole_silver, base_conc, dark_trim, lamp_emit, wx_w, wy_l, lamp_yaw=lyaw)
    for wy_l in east_lamp_ys:
        wx_e = interp_fk(FK_NB_CX, wy_l) + 0.5 * W_MAIN + 0.5 * W_DIV
        lyaw = fk_tangent_yaw(FK_NB_CX, wy_l, northbound=True) - math.pi * 0.5
        _twin_arm_boulevard_lamp(root, pole_silver, base_conc, dark_trim, lamp_emit, wx_e, wy_l, lamp_yaw=lyaw)

    # Blue vertical `"↗ 辅路"` / `"↖ 辅路"` auxiliary-road entrance signs on the main-service divider island heads (`F03-ZD-R`!)
    for wy_ax, is_west, f_north, arr in (
        (-9444.2, True, True, "↗"),
        (-9590.5, True, True, "↗"),
        (-9330.5, True, True, "↗"),
        (-9376.0, False, False, "↗"),
        (-9365.5, False, False, "↗"),
    ):
        wx_ax = (
            interp_fk(FK_SB_CX, wy_ax) - 0.5 * W_MAIN - 0.5 * W_DIV
            if is_west
            else interp_fk(FK_NB_CX, wy_ax) + 0.5 * W_MAIN + 0.5 * W_DIV
        )
        _aux_road_island_sign(root, pole_silver, base_conc, sign_blue, sign_white, wx_ax, wy_ax, face_north=f_north, arrow_txt=arr)

    # Organic `hedge_fringe` golden-yellow early-spring forsythia & green boxwood beds on main-service divider island heads (`F03-ZD-F/R` & `F03-YZ-F/R`)
    for idx_f, (fy0, fy1, is_west) in enumerate((
        (-9930.0, -9912.2, True),
        (-9860.8, -9843.0, True),
        (-9458.0, -9444.5, True),
        (-9378.0, -9366.2, True),
        (-9412.0, -9400.2, False),
        (-9376.0, -9366.2, False),
    )):
        fx0 = (interp_fk(FK_SB_CX, fy0) - 0.5 * W_MAIN - 0.5 * W_DIV) if is_west else (interp_fk(FK_NB_CX, fy0) + 0.5 * W_MAIN + 0.5 * W_DIV)
        fx1 = (interp_fk(FK_SB_CX, fy1) - 0.5 * W_MAIN - 0.5 * W_DIV) if is_west else (interp_fk(FK_NB_CX, fy1) + 0.5 * W_MAIN + 0.5 * W_DIV)
        lx0, ly0 = w2l(fx0, fy0)
        seg_f = math.hypot(fx1 - fx0, fy1 - fy0)
        yaw_f = math.atan2(fy1 - fy0, fx1 - fx0)
        hedge_fringe(root.child((lx0, ly0, 0.18), yaw_f), Random(26910 + idx_f), twig, forsythia_mats, seg_f, 1.25, 0.72)

    _cantilever_sign_gantry(root, pole_silver, base_conc, sign_blue, sign_white, interp_fk(FK_NB_CX, -9368.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9368.0)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, interp_fk(FK_NB_CX, -9499.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9499.0, "丰科路", yaw_txt=0.0)

    # 2. T-Junction Real Corner No-Stopping & Traffic Sign Posts
    _no_stopping_sign_post(root, pole_silver, base_conc, sign_blue, sign_red, sign_white, -14133.8, -9898.0, yaw_rad=-0.45, sub_label="主辅路", with_right_turn_plate=False)
    _no_stopping_sign_post(root, pole_silver, base_conc, sign_blue, sign_red, sign_white, -14134.8, -9875.8, yaw_rad=-math.pi * 0.45, sub_label="禁停路段", with_right_turn_plate=True)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, -14139.6, -9876.4, "外环西路", yaw_txt=0.0)

    # 3. Waihuan West Rd Streetlamps, Guide Gantries & Upstream Signal Masts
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

    for sx_w in (-14909.5, -14748.5, -14441.0):
        _grounded_signal_mast(root, dark_trim, base_conc, red_emit, amber_emit, green_emit, sx_w, interp_wh_y(sx_w) - 7.8, arm_dy=5.8)

    _green_park_fence(root, fence_green, [(-14154.0, -9898.5), (-14139.0, -9901.5), (-14133.5, -9907.5), (-14132.0, -9948.0)])
    _green_park_fence(root, fence_green, [(-14154.0, -9874.2), (-14139.0, -9871.5), (-14134.8, -9865.0), (-14136.0, -9825.0)])

    for wx_u, wy_u in (
        (interp_fk(FK_NB_CX, -9479.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9479.0),
        (interp_fk(FK_SB_CX, -9482.0) - 0.5 * W_MAIN - 0.5 * W_DIV, -9482.0),
    ):
        ux, uy = w2l(wx_u, wy_u)
        root.box((ux, uy, 0.72), (0.62, 0.95, 1.08), util_green)
        root.box((ux, uy, 0.21), (0.72, 1.05, 0.08), dark_trim)

    # 4. `BD_008 F03-ZD-F/R` Bilateral Multi-Height Boxwood (`黄杨`) + Purple-Leaf Barberry (`紫叶灌木`) Central Median Hedges
    #    Flanking BOTH West (`med_cx - 0.68`) and East (`med_cx + 0.68`) sides of the central black iron picket fence!
    def _build_bilateral_median_run(wy_start: float, wy_end: float, fine_fringe: bool, seed_base: int) -> None:
        seg_len = 13.5
        n_b = max(2, int(round((wy_end - wy_start) / seg_len)))
        dy_b = (wy_end - wy_start) / n_b
        for bi in range(n_b):
            ya = wy_start + bi * dy_b
            yb = ya + dy_b
            is_purple = (bi % 2 == 1)
            z_top = 1.00 if is_purple else 0.74
            p_mats = purple_mats if is_purple else boxwood_mats
            for side_sgn, s_idx in ((-1.0, 0), (1.0, 1)):
                c_off = side_sgn * 0.66
                hw = 0.52
                pts_l = [w2l(fk_med_cx(ya) + c_off - hw, ya), w2l(fk_med_cx(yb) + c_off - hw, yb)]
                pts_r = [w2l(fk_med_cx(yb) + c_off + hw, yb), w2l(fk_med_cx(ya) + c_off + hw, ya)]
                root.prism(pts_l + pts_r, 0.18, z_top, p_mats[(bi + s_idx) % 3], cap_bottom=False, cap_top=True)
                if fine_fringe:
                    hx0, hy0 = w2l(fk_med_cx(ya) + c_off, ya)
                    dx_h = fk_med_cx(yb) - fk_med_cx(ya)
                    yaw_h = math.atan2(yb - ya, dx_h)
                    hedge_fringe(
                        root.child((hx0, hy0, 0.18), yaw_h),
                        Random(seed_base + bi * 2 + s_idx),
                        twig,
                        p_mats,
                        math.hypot(dx_h, yb - ya),
                        0.96,
                        z_top - 0.18,
                    )

    _build_bilateral_median_run(-9990.0, -9624.5, fine_fringe=False, seed_base=26500)
    _build_bilateral_median_run(-9591.5, -9364.5, fine_fringe=True, seed_base=26600)
    _build_bilateral_median_run(-9331.5, -9012.0, fine_fringe=False, seed_base=26750)

    # 5. Double-Side Roadside Winter Tree Rows & Continuous Clipped Campus Setback Hedges (`接续 F04 绿篱与转角园区退距`!)
    #    Bridges seamlessly from `X = -14999.0` (`F04` seam) eastward along Waihuan West Rd (`yc ± 10.45 m`), pausing at gates & junctions!
    wh_hedge_breaks = (
        (-15000.0, -14990.5, 1),
        (-14933.5, -14916.0, 1),
        (-14957.0, -14939.0, -1),
        (-14910.0, -14884.0, 0),
        (-14828.0, -14811.0, 1),
        (-14834.0, -14816.0, -1),
        (-14752.0, -14706.0, 0),
        (-14659.0, -14641.0, 1),
        (-14582.0, -14564.0, 1),
        (-14482.0, -14463.0, -1),
        (-14443.0, -14412.0, 0),
        (-14320.0, -14302.0, 0),
        (-14275.0, -14257.0, 0),
        (-14225.0, -14207.0, 0),
    )
    hx_cur = -14999.0
    h_idx = 0
    while hx_cur + 12.0 <= -14156.0:
        hx_nxt = hx_cur + 11.5
        h_xm = 0.5 * (hx_cur + hx_nxt)
        h_yaw = wh_tangent_yaw(h_xm, eastbound=True)
        for s_sgn in (1, -1):
            if any(b0 <= h_xm <= b1 and (bs == 0 or bs == s_sgn) for b0, b1, bs in wh_hedge_breaks):
                continue
            hy_m = interp_wh_y(h_xm) + s_sgn * 10.45
            lx_h, ly_h = w2l(h_xm, hy_m)
            root.box((lx_h, ly_h, 0.46), (11.0, 0.96, 0.64), shrub_winter[(h_idx + (0 if s_sgn > 0 else 1)) % 3], local_yaw=h_yaw)
        hx_cur += 12.0
        h_idx += 1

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

    # 6. Fengke Rd Main-Service Divider & Sidewalk Trees (skipping all divider throats & island heads!)
    for idx, wy_t in enumerate([*range(-9966, -9760, 18), *range(-9550, -9220, 16)]):
        wy_f = float(wy_t)
        if abs(wy_f - (-9608.0)) < 18.0 or abs(wy_f - (-9348.0)) < 19.0 or (-9910.5 <= wy_f <= -9861.5):
            continue
        fine = (-9530.0 <= wy_f <= -9365.0) or (-9925.0 <= wy_f <= -9845.0)
        if not (-9401.0 <= wy_f <= -9374.0):
            ex_w = interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV
            ex, ey = w2l(ex_w, wy_f)
            winter_street_tree(root.child((ex, ey, 0.18)), Random(26620 + idx), bark, twig, scale=0.84, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime)
            if -9550.0 <= wy_f < -9232.0 and not (-9406.0 <= wy_f + 8.0 <= -9364.0) and abs((wy_f + 8.0) - (-9348.0)) > 18.0:
                sx_m, sy_m = w2l(interp_fk(FK_NB_CX, wy_f + 8.0) + 0.5 * W_MAIN + 0.5 * W_DIV, wy_f + 8.0)
                root.box((sx_m, sy_m, 0.37), (0.96, 7.6, 0.36), shrub_winter[idx % 3])
                if fine:
                    fx0, fy0 = w2l(interp_fk(FK_NB_CX, wy_f + 4.2) + 0.5 * W_MAIN + 0.5 * W_DIV, wy_f + 4.2)
                    hedge_fringe(root.child((fx0, fy0, 0.18), math.pi * 0.5), Random(26800 + idx), twig, shrub_winter, 7.6, 0.96, 0.38)
        wy_wd = wy_f + 3.0
        if not (-9911.5 <= wy_wd <= -9861.5) and not (-9446.0 <= wy_wd <= -9419.0) and abs(wy_wd - (-9348.0)) > 19.0:
            wx_d, wy_d = w2l(interp_fk(FK_SB_CX, wy_wd) - 0.5 * W_MAIN - 0.5 * W_DIV, wy_wd)
            winter_street_tree(root.child((wx_d, wy_d, 0.18)), Random(26650 + idx), bark, twig, scale=0.88, fine_branches=fine, lime=lime)
        sx_e, sy_e = w2l(interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.1, wy_f + 7.0)
        winter_street_tree(root.child((sx_e, sy_e, 0.15)), Random(26680 + idx), bark, twig, scale=0.95)
        sx_w, sy_w = w2l(interp_fk(FK_SB_CX, wy_f) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 1.1, wy_f + 5.0)
        winter_street_tree(root.child((sx_w, sy_w, 0.15)), Random(26950 + idx), bark, twig, scale=0.94, lime=lime)

    for idx, (px, py, ht, rad) in enumerate((
        (-14092.5, -9484.0, 5.8, 1.55), (-14090.0, -9476.0, 6.4, 1.65),
        (-14091.5, -9462.0, 6.0, 1.55), (-14089.5, -9448.0, 5.6, 1.45),
        (-14933.0, -9856.0, 5.6, 1.45), (-14225.0, -9872.0, 5.8, 1.50),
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

    # Preserves all 15 motor vehicles (`0 issues`, `0 warnings` in `traffic.json`), centered on interpolated lanes!
    cars = (
        (interp_fk(FK_SB_CX, -9501.0), -9501.0, fk_tangent_yaw(FK_SB_CX, -9501.0, False), "charcoal_car", False),
        (interp_fk(FK_SB_CX, -9458.0) - 3.65, -9458.0, fk_tangent_yaw(FK_SB_CX, -9458.0, False), "silver_warm", False),
        (interp_fk(FK_NB_CX, -9415.0), -9415.0, fk_tangent_yaw(FK_NB_CX, -9415.0, True), "pearl", False),
        (interp_fk(FK_NB_CX, -9388.0) - 3.55, -9388.0, fk_tangent_yaw(FK_NB_CX, -9388.0, True), "charcoal_car", True),
        (interp_fk(FK_NB_CX, -9318.0), -9318.0, fk_tangent_yaw(FK_NB_CX, -9318.0, True), "silver_warm", False),
        (interp_fk(FK_NB_CX, -9452.0) + 0.5 * W_MAIN + W_DIV + 1.70, -9452.0, fk_tangent_yaw(FK_NB_CX, -9452.0, True), "pearl", False),
        (-14936.0, interp_wh_y(-14936.0) - 2.3, wh_tangent_yaw(-14936.0, True), "pearl", False),
        (-14918.0, interp_wh_y(-14918.0) + 2.3, wh_tangent_yaw(-14918.0, False), "charcoal_car", True),
        (-14862.0, interp_wh_y(-14862.0) - 2.3, wh_tangent_yaw(-14862.0, True), "silver_warm", False),
        (-14252.0, interp_wh_y(-14252.0) - 2.3, wh_tangent_yaw(-14252.0, True), "pearl", False),
        (-14226.0, interp_wh_y(-14226.0) + 2.3, wh_tangent_yaw(-14226.0, False), "silver_warm", True),
        (-14162.0, interp_wh_y(-14162.0) + 2.4, wh_tangent_yaw(-14162.0, False), "charcoal_car", False),
        (interp_fk(FK_SB_CX, -9934.0) + 3.65, -9934.0, fk_tangent_yaw(FK_SB_CX, -9934.0, False), "pearl", False),
        (interp_fk(FK_SB_CX, -9862.0) - 1.85, -9862.0, fk_tangent_yaw(FK_SB_CX, -9862.0, False), "pearl", False),
        (interp_fk(FK_NB_CX, -9898.0), -9898.0, fk_tangent_yaw(FK_NB_CX, -9898.0, True), "silver_warm", True),
    )
    for wx_c, wy_c, cyaw, col, is_tall in cars:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=is_tall)

    for wx_r, wy_r, ryaw, bike_col, coat_col in (
        (interp_fk(FK_NB_CX, -9474.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 1.25, -9474.0, nb_yaw, "blue", "ink"),
        (interp_fk(FK_NB_CX, -9422.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 1.15, -9422.0, nb_yaw, "charcoal_car", "clay"),
        (-14946.0, interp_wh_y(-14946.0) - 5.5, wh_tangent_yaw(-14946.0, True), "blue", "ink"),
        (-14262.0, interp_wh_y(-14262.0) - 5.5, wh_tangent_yaw(-14262.0, True), "red", "clay"),
        (interp_fk(FK_SB_CX, -9922.0) - 0.5 * W_MAIN - W_DIV - 2.65, -9922.0, sb_yaw, "charcoal_car", "ink"),
    ):
        rx, ry = w2l(wx_r, wy_r)
        cycle(root.child((rx, ry, 0.0), ryaw), m, m[bike_col], electric=True, rider=m[coat_col], basket=True)

    scooter_cols = (m["charcoal_car"], m["pearl"], m["blue"], m["red"], m["ink"])
    for ks in range(8):
        sx_w = -14145.4 + ks * 1.22
        sy_w = -9880.60 + (sx_w - (-14146.2)) * 0.22
        lx_s, ly_s = w2l(sx_w, sy_w)
        cycle(root.child((lx_s, ly_s, 0.0), -math.pi * 0.42 + 0.05 * ((ks % 3) - 1)), m, scooter_cols[ks % len(scooter_cols)], electric=True, rider=None, basket=True)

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
        (-14133.2, -9902.5, sb_yaw, "charcoal_car", "denim"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, 0.15), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
