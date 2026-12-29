"""BJ10 F03 `fengke` environment & traffic — Bullnose arched twin-arm lampposts, real No-Stopping posts & signal mast audit.

Key BJ10 Revisions (`docs/parallel/BJ10.md` & `outputs/beijing_local/BJ09/acceptance.md`, checked against `BD_006 F03-YZ-F/R` & `BD_005 F03-WH-F/R`):
  1. Distinguishes **actually absent (`实际缺失`)** vs **out-of-frame (`未入镜`)** signal poles:
       - Both `F03-YZ-F` (looking SW across the T-mouth) and `F03-WH-F` (looking N across both corners) directly cover
         the SW corner of the unsignalized right-in/right-out Waihuan × Fengke T-junction (`(-14136.80, -9898.20)`) and
         confirm that **no cantilevered black signal mast exists at this T-mouth** (`实际缺失`); removes the erroneous 4th
         cantilevered signal mast and the headless bullnose stub pipe.
       - Keeps the 3 upstream Waihuan West Rd signalized-intersection masts (`X = -14909.5, -14748.5, -14441.0`) and adds
         a signal mast at the distant northern Fengke Rd 4-way crossroad (`Y = -9608`), which are **out-of-frame / far-field (`未入镜 / 远景`)** in `F03-YZ`.
  2. Replaces the SW & NW corner signal mast with the authentic **galvanized No-Stopping & supplementary plate posts (`禁停标志杆`)**
     directly visible in `F03-YZ-F`, `F03-WH-F`, and `F03-WH-R`.
  3. Upgrades `_twin_arm_boulevard_lamp` to a 4-segment symmetrical gull-wing arched gooseneck twin-arm pole (`银灰弧臂双挑路灯`)
     and grounds it directly on the **south paved bullnose island head (`Y = -9906.8`)** and **north bullnose island head (`Y = -9865.5`)**
     per `F03-YZ-R` and `F03-WH-F`, paired with golden-yellow early-spring forsythia shrubs (`连翘灌木`) behind the paved bullnose aprons.
  4. Adds parked e-bikes/scooters inside the north-curb brick-red parking bay (`F03-YZ-F` right side) while keeping the
     Waihuan EB -> Fengke SB main-road right-turn trajectory (`F03_RIGHT_TURN_PATH`) 100% clear.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import FK_NB_CX, FK_SB_CX, W_DIV, W_MAIN, W_SERVICE, interp_fk, interp_wh_y, w2l


def _twin_arm_boulevard_lamp(root, pole_mat, base_conc, trim_mat, emit_mat, wx: float, wy: float):
    """Symmetrical gull-wing arched gooseneck twin-arm boulevard lamppost (`银灰弧臂双挑路灯`, `F03-YZ-F/R` & `F03-WH-F/R`)."""
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.16))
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
    """Galvanized curb sign post with circular red/blue No-Stopping disc + supplementary plates (`F03-YZ-F` & `F03-WH-F`)."""
    lx, ly = w2l(wx, wy)
    s = root.child((lx, ly, 0.15), yaw_rad)
    s.box((0.0, 0.0, -0.05), (0.26, 0.26, 0.16), base_conc)
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.18), 0.040, pole_mat, 10)
    # Circular No-Stopping sign (`Z = 2.86 m`, red outer ring, blue inner face, red diagonal slash/cross)
    s.cylinder((0.0, -0.035, 2.86), (0.0, -0.055, 2.86), 0.31, sign_red, 18)
    s.cylinder((0.0, -0.056, 2.86), (0.0, -0.066, 2.86), 0.235, sign_blue, 18)
    s.beam((-0.17, -0.070, 3.03), (0.17, -0.070, 2.69), 0.055, 0.015, sign_red)
    s.beam((-0.17, -0.070, 2.69), (0.17, -0.070, 3.03), 0.055, 0.015, sign_red)
    # White rectangular supplementary plate (`主辅路` / `禁停路段`)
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
    """Grounded cantilever signal mast at signalized 4-way intersections (`Z=-0.05..0.21` foundation + bolted flange)."""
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
    """Green steel-mesh park/campus fence seen at the NW & SW Hanwei corners in `F03-YZ-F/R` & `F03-WH-F/R`."""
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
    forsythia_yel = ir.mat("FK_E_ForsythiaGold", "#b89628", kind="leaf", rough=0.82)
    forsythia_olive = ir.mat("FK_E_ForsythiaTwig", "#7d7232", kind="leaf", rough=0.85)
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

    # 1. Fengke Rd Symmetrical Arched Twin-Arm Boulevard Lampposts (`F03-YZ-R`, `F03-YZ-F`, `F03-WH-F`!):
    #    On the west main-service divider, the twin-arm lampposts stand directly on the paved south (`-9906.8`)
    #    and north (`-9865.5`) bullnose island heads (`F03-YZ-R` foreground!), spaced every ~35-42 m beyond.
    west_lamp_ys = (-9978.0, -9942.0, -9906.8, -9865.5, -9828.0, -9774.0, -9720.0, -9562.0, -9490.0, -9432.0, -9376.0, -9310.0, -9250.0, -9180.0, -9110.0)
    east_lamp_ys = (-9960.0, -9916.0, -9872.0, -9828.0, -9774.0, -9720.0, -9562.0, -9490.0, -9432.0, -9376.0, -9310.0, -9250.0, -9180.0, -9110.0)
    for wy_l in west_lamp_ys:
        wx_w = interp_fk(FK_SB_CX, wy_l) - 0.5 * W_MAIN - 0.5 * W_DIV
        _twin_arm_boulevard_lamp(root, pole_silver, base_conc, dark_trim, lamp_emit, wx_w, wy_l)
    for wy_l in east_lamp_ys:
        wx_e = interp_fk(FK_NB_CX, wy_l) + 0.5 * W_MAIN + 0.5 * W_DIV
        _twin_arm_boulevard_lamp(root, pole_silver, base_conc, dark_trim, lamp_emit, wx_e, wy_l)

    # Golden-yellow early-spring forsythia shrubs (`连翘灌木`) in the south/north divider soil beds just behind the paved bullnoses (`F03-YZ-R` & `F03-YZ-F`!)
    for idx_f, wy_fs in enumerate((-9913.8, -9917.2, -9920.8, -9924.4, -9859.2, -9855.6)):
        fx_c = interp_fk(FK_SB_CX, wy_fs) - 0.5 * W_MAIN - 0.5 * W_DIV
        for dx_f in (-0.38, 0.36):
            lx_f, ly_f = w2l(fx_c + dx_f, wy_fs + (0.25 if dx_f > 0 else -0.25))
            root.cylinder((lx_f, ly_f, 0.18), (lx_f, ly_f, 1.18), 0.44, forsythia_yel if idx_f % 2 == 0 else forsythia_olive, 8, r2=0.58)
            root.cylinder((lx_f, ly_f, 0.95), (lx_f, ly_f, 1.48), 0.52, forsythia_yel, 8, r2=0.34)

    _cantilever_sign_gantry(root, pole_silver, base_conc, sign_blue, sign_white, interp_fk(FK_NB_CX, -9372.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9372.0)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, interp_fk(FK_NB_CX, -9499.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9499.0, "丰科路", yaw_txt=0.0)

    # 2. T-Junction Real Corner No-Stopping & Traffic Sign Posts (`F03-YZ-F`, `F03-WH-F` & `F03-WH-R`):
    #    Replaces the absent cantilevered signal mast on the SW corner (`(-14136.80, -9898.20)`)!
    #    - SW granite sidewalk corner (`(-14133.8, -9898.0)`): No-Stopping sign post (`禁停标志牌 + 主辅路辅牌`, `F03-YZ-F` left-center!)
    _no_stopping_sign_post(root, pole_silver, base_conc, sign_blue, sign_red, sign_white, -14133.8, -9898.0, yaw_rad=-0.45, sub_label="主辅路", with_right_turn_plate=False)
    #    - NW granite sidewalk corner (`(-14134.8, -9875.8)`): No-Stopping + Right-Turn sign post (`F03-WH-F` left edge & `F03-WH-R`!)
    _no_stopping_sign_post(root, pole_silver, base_conc, sign_blue, sign_red, sign_white, -14134.8, -9875.8, yaw_rad=-math.pi * 0.45, sub_label="禁停路段", with_right_turn_plate=True)
    #    - NW secondary street-name & campus sign post behind the north scooter bay (`(-14139.6, -9876.4)`, `F03-YZ-F` right-center!)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, -14139.6, -9876.4, "外环西路", yaw_txt=0.0)

    # 3. Waihuan West Rd Streetlamps, Overhead Guide Gantries & Signalized-Crossroad Masts (`未入镜` upstream poles preserved!)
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

    # Preserve the 3 upstream signalized-intersection poles along Waihuan West Rd (`-14909.5, -14748.5, -14441.0`, out of frame in `F03-YZ`)
    # while leaving the unsignalized Fengke right-in/right-out T-mouth free of any signal mast!
    for sx_w in (-14909.5, -14748.5, -14441.0):
        _grounded_signal_mast(root, dark_trim, base_conc, red_emit, amber_emit, green_emit, sx_w, interp_wh_y(sx_w) - 7.8, arm_dy=5.8)

    # Green steel-mesh perimeter park fences at the SW & NW Hanwei International corners (`F03-YZ-F/R` & `F03-WH-F/R`!)
    _green_park_fence(root, fence_green, [(-14154.0, -9898.5), (-14139.0, -9901.5), (-14133.5, -9907.5), (-14132.0, -9948.0)])
    _green_park_fence(root, fence_green, [(-14154.0, -9874.2), (-14139.0, -9871.5), (-14134.8, -9865.0), (-14136.0, -9825.0)])

    for wx_u, wy_u in (
        (interp_fk(FK_NB_CX, -9479.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9479.0),
        (interp_fk(FK_SB_CX, -9482.0) - 0.5 * W_MAIN - 0.5 * W_DIV, -9482.0),
    ):
        ux, uy = w2l(wx_u, wy_u)
        root.box((ux, uy, 0.72), (0.62, 0.95, 1.08), util_green)
        root.box((ux, uy, 0.21), (0.72, 1.05, 0.08), dark_trim)

    # 4. Fengke Rd Central Median Winter Boxwood Hedge Belt (curved with FK_WY so it stays 100% inside central median!)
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

    # 5. Double-Side Roadside Winter Tree Rows along Waihuan West Rd (`X=-14990..-14150`)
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

    # 6. Fengke Rd Divider & Sidewalk Trees + Hanwei SW/NW Corner Landscaping (`F03-YZ-F/R` & `F03-WH-F/R`!)
    for idx, wy_t in enumerate([*range(-9966, -9760, 18), *range(-9550, -9220, 16)]):
        wy_f = float(wy_t)
        if abs(wy_f - (-9348.0)) < 15.0 or (-9910.5 <= wy_f <= -9861.5):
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
                hedge_fringe(root.child((fx0, fy0, 0.18), math.pi * 0.5), Random(26800 + idx), twig, shrub_winter, 8.6, 1.05, 0.38)
        wx_d, wy_d = w2l(interp_fk(FK_SB_CX, wy_f) - 0.5 * W_MAIN - 0.5 * W_DIV, wy_f + 3.0)
        if not (-9911.5 <= wy_f + 3.0 <= -9861.5):
            winter_street_tree(root.child((wx_d, wy_d, 0.18)), Random(26650 + idx), bark, twig, scale=0.88, fine_branches=fine, lime=lime)
        sx_e, sy_e = w2l(interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.1, wy_f + 7.0)
        winter_street_tree(root.child((sx_e, sy_e, 0.15)), Random(26680 + idx), bark, twig, scale=0.95)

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

    # Keep >= 22 m clear of X = -15000.0 seam, clear of `path-1`, AND 100% clear of the Waihuan EB -> Fengke SB
    # main-road right-turn swept trajectory (`F03_RIGHT_TURN_PATH`)!
    cars = (
        (-14129.0, -9501.0, sb_yaw, "charcoal_car", False),
        (-14132.5, -9458.0, sb_yaw, "silver_warm", False),
        (-14116.0, -9415.0, nb_yaw, "pearl", False),
        (-14119.6, -9388.0, nb_yaw, "charcoal_car", True),
        (-14112.5, -9318.0, nb_yaw, "silver_warm", False),
        (-14106.2, -9452.0, nb_yaw, "pearl", False),
        (-14936.0, interp_wh_y(-14936.0) - 2.3, -0.19, "pearl", False),
        (-14918.0, interp_wh_y(-14918.0) + 2.3, math.pi - 0.19, "charcoal_car", True),
        (-14862.0, interp_wh_y(-14862.0) - 2.3, -0.04, "silver_warm", False),
        (-14252.0, interp_wh_y(-14252.0) - 2.3, 0.01, "pearl", False),
        (-14226.0, interp_wh_y(-14226.0) + 2.3, math.pi + 0.01, "silver_warm", True),
        (-14162.0, interp_wh_y(-14162.0) + 2.4, math.pi + 0.01, "charcoal_car", False),
        (interp_fk(FK_SB_CX, -9934.0) + 3.65, -9934.0, sb_yaw, "pearl", False),
        (interp_fk(FK_SB_CX, -9862.0) - 1.85, -9862.0, sb_yaw, "pearl", False),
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
        (interp_fk(FK_SB_CX, -9922.0) - 0.5 * W_MAIN - W_DIV - 1.55, -9922.0, sb_yaw, "charcoal_car", "ink"),
    ):
        rx, ry = w2l(wx_r, wy_r)
        cycle(root.child((rx, ry, 0.0), ryaw), m, m[bike_col], electric=True, rider=m[coat_col], basket=True)

    # Parked electric scooters / motorcycles inside the north-curb brick-red parking box (`X in [-14145.4, -14136.6]`, `F03-YZ-F` right side!)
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
