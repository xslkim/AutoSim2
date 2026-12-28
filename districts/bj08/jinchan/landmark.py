"""BJ08 C13 `jinchan` landmarks — Seam-clear overpass piers, preserved Happy Valley/coaster occlusion & Jinchan South Rd street-wall.

Key BJ08 upgrades:
  1. Aligns the 4 themed pedestrian overpass piers (`yc = 495.8`, `Y = -5004.2`) cleanly into the seam-aligned
     dividers (`lx = -310.85`, `-295.02`, `-279.32`, `-263.50`) so ALL 4 carriageways (`jc-w-aux`, `jc-w-main`,
     `jc-e-main`, `jc-e-aux`) have 100% unobstructed `5.45 m` vehicular clearance right up to the `Y = -5000` seam!
  2. Preserves the Happy Valley entrance colonnade, security tents, Wonder Mountain, red roller-coaster occlusion,
     and all 3 east `storefront.display` bays (`0 / 3` blocked).
  3. Adds authentic southern corridor street-walls (`Y = -5140 -> -5470`, `ly in [30, 360]`) flanking `Route_01`
     and Jinchan South Rd (`金蝉南路`): Happy Valley south park perimeter wall & south service gatehouse on the west,
     and real OSM Beijing OCT residential apartment towers (`w173053060`, `w173183380`, `w173183422`, `w173183406`) +
     2F corner commercial podiums on the east!
  4. Keeps `build_oct_theatre_world` out of `C13` `core` (`C14` is sole `core` owner; `C13` only previews it in `context`).
"""
from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import PLAZA_Z


def _palette(ir):
    return {
        "ovp_cream": ir.mat("JC_L_OvpCream", "#e5d3a7", kind="plain", rough=0.64),
        "ovp_ochre": ir.mat("JC_L_OvpOchre", "#d4b475", kind="plain", rough=0.66),
        "ovp_coral": ir.mat("JC_L_OvpCoral", "#cf7f63", kind="plain", rough=0.66),
        "ovp_pier": ir.mat("JC_L_OvpPierStone", "#b89f7d", kind="plain", rough=0.72),
        "ovp_roof": ir.mat("JC_L_OvpTerracottaRoof", "#7d4536", kind="plain", rough=0.72),
        "ovp_trim": ir.mat("JC_L_OvpTrimWhite", "#efeae0", kind="plain", rough=0.56),
        "ovp_soffit": ir.mat("JC_L_OvpSoffit", "#6e6559", kind="plain", rough=0.80),
        "ovp_glass": ir.mat("JC_L_OvpWindow", "#293842", kind="facade_glass", rough=0.10),
        "ovp_iron": ir.mat("JC_L_OvpIron", "#24272b", kind="metal", rough=0.40, metal=0.55),
        "sign_blue": ir.mat("JC_L_TrafficBlue", "#1a57ab", kind="paint", rough=0.34),
        "sign_white": ir.mat("JC_L_SignWhite", "#f4f4f0", kind="paint", rough=0.32, emit=0.30),
        "sign_gold": ir.mat("JC_L_SignGold", "#f0c243", kind="plain", rough=0.35, emit=0.42),
        "coaster_red": ir.mat("JC_L_CoasterCrimson", "#cc2222", kind="paint", rough=0.28, metal=0.36),
        "coaster_col": ir.mat("JC_L_CoasterSupport", "#7d726a", kind="metal", rough=0.44, metal=0.48),
        "rock_gold": ir.mat("JC_L_WonderRockGold", "#ba9158", kind="plain", rough=0.84),
        "rock_mid": ir.mat("JC_L_WonderRockMid", "#9a7446", kind="plain", rough=0.86),
        "rock_dark": ir.mat("JC_L_WonderRockShadow", "#735536", kind="plain", rough=0.88),
        "gate_dark": ir.mat("JC_L_GateSteel", "#2a3036", kind="metal", rough=0.38, metal=0.48),
        "gate_glass": ir.mat("JC_L_GateCanopyGlass", "#2c404e", kind="facade_glass", rough=0.11, metal=0.24),
        "tent_green": ir.mat("JC_L_SecurityTentGreen", "#1f5b42", kind="plain", rough=0.62),
        "inox": ir.mat("JC_L_TurnstileInox", "#bcc2c7", kind="metal", rough=0.28, metal=0.76),
        "fest_red": ir.mat("JC_L_FestiveRed", "#c92825", kind="paint", rough=0.42, emit=0.18),
        "fest_pink": ir.mat("JC_L_FestivePink", "#d96a8c", kind="paint", rough=0.46),
        "fest_cyan": ir.mat("JC_L_FestiveCyan", "#2e7ab8", kind="paint", rough=0.44),
        "flag_silver": ir.mat("JC_L_FlagSilver", "#c5cbd0", kind="metal", rough=0.26, metal=0.75),
        "oct_silver": ir.mat("JC_L_OctSilverShell", "#b9bfc5", kind="metal", rough=0.32, metal=0.58),
        "oct_silver_dk": ir.mat("JC_L_OctSilverRib", "#848b93", kind="metal", rough=0.38, metal=0.52),
        "oct_fly_white": ir.mat("JC_L_OctFlyWhite", "#e4e3de", kind="plain", rough=0.58),
        "oct_glass": ir.mat("JC_L_OctCurtainGlass", "#263847", kind="facade_glass", rough=0.09, metal=0.28),
        "oct_green": ir.mat("JC_L_OctLogoGreen", "#2e8b47", kind="paint", rough=0.36, emit=0.20),
        "oct_navy": ir.mat("JC_L_OctLogoNavy", "#1b3668", kind="paint", rough=0.36),
        "east_tower_dk": ir.mat("JC_L_EastTowerBrown", "#4f433d", kind="plain", rough=0.66),
        "east_tower_warm": ir.mat("JC_L_EastTowerSand", "#b8a894", kind="plain", rough=0.68),
        "east_tower_lt": ir.mat("JC_L_EastCornerStone", "#cfc7b8", kind="plain", rough=0.66),
        "east_tower_gl": ir.mat("JC_L_EastTowerGlass", "#314554", kind="facade_glass", rough=0.10, metal=0.22),
        "shop_glass": ir.mat("JC_L_EastShopGlass", "#24333d", kind="glass", rough=0.06),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_themed_pedestrian_overpass(root, p) -> None:
    """Happy Valley Mediterranean 3-Arch Themed Pedestrian Overpass (`yc = 495.8, Z_clear = 5.45 m`), piers clear of all 4 seam lanes!"""
    yc = 495.8
    wy_span = 5.8
    z_clear = 5.45

    # Piers centered cleanly inside the 4 seam-aligned dividers/verges (ZERO intrusion into `jc-w-aux`, `jc-w-main`, `jc-e-main`, `jc-e-aux`!):
    #   - `-310.85`: west grass verge (`[-312.73, -308.99]`)
    #   - `-295.02`: central median (`[-297.39, -292.64]`)
    #   - `-279.32`: east main-to-aux divider (`[-281.44, -277.21]`)
    #   - `-263.50`: east sidewalk (`> -270.61`)
    for px_pier, pw_x in ((-310.85, 1.55), (-295.02, 2.50), (-279.32, 1.50), (-263.50, 2.20)):
        root.box((px_pier, yc, 0.5 * z_clear), (pw_x, 4.6, z_clear), p["ovp_pier"])
        root.box((px_pier, yc, z_clear - 0.18), (pw_x + 0.36, 5.0, 0.36), p["ovp_trim"])

    root.box((-289.2, yc, 5.62), (65.6, wy_span - 0.3, 0.34), p["ovp_soffit"])
    root.box((-289.2, yc, 6.04), (66.0, wy_span, 0.62), p["ovp_cream"])
    root.box((-289.2, yc, 6.38), (66.4, wy_span + 0.35, 0.16), p["ovp_trim"])

    wx_c, wy_c = -325.6, 495.4
    for dx_p in (-4.4, -1.5, 1.5, 4.4):
        for dy_p in (-3.6, 3.6):
            root.box((wx_c + dx_p, wy_c + dy_p, 2.6), (1.15, 1.15, 4.9), p["ovp_ochre"])
    root.box((wx_c, wy_c, 4.65), (10.2, 8.2, 1.10), p["ovp_ochre"])
    root.box((wx_c, wy_c, 7.58), (10.0, 8.0, 4.75), p["ovp_cream"])
    root.box((wx_c, wy_c, 9.95), (10.6, 8.6, 0.28), p["ovp_trim"])
    for wx_win in (-3.0, 0.0, 3.0):
        root.box((wx_c + wx_win, wy_c - 4.04, 7.65), (1.45, 0.12, 2.05), p["ovp_glass"])
    for wy_win in (-2.0, 2.0):
        root.box((wx_c + 5.04, wy_c + wy_win, 7.65), (0.12, 1.45, 2.05), p["ovp_glass"])
    pav_roof = [
        (wx_c - 5.6, wy_c - 4.6, 10.08), (wx_c + 5.6, wy_c - 4.6, 10.08),
        (wx_c + 5.6, wy_c + 4.6, 10.08), (wx_c - 5.6, wy_c + 4.6, 10.08),
        (wx_c - 1.8, wy_c, 11.55), (wx_c + 1.8, wy_c, 11.55),
    ]
    root.mesh(pav_roof, ((0, 3, 4), (1, 5, 2), (0, 4, 5, 1), (3, 2, 5, 4)), p["ovp_roof"])

    closed_bays = (
        (-320.4, -314.6, 9.65, "ovp_coral", True),
        (-314.6, -308.6, 9.95, "ovp_ochre", False),
        (-295.8, -286.6, 10.15, "ovp_cream", False),
        (-286.6, -279.6, 10.35, "ovp_coral", True),
        (-279.6, -257.5, 9.25, "ovp_cream", False),
    )
    for bx0, bx1, zt, m_k, has_hip in closed_bays:
        bcx, bwx = 0.5 * (bx0 + bx1), bx1 - bx0
        root.box((bcx, yc, 0.5 * (6.35 + zt)), (bwx, wy_span - 0.3, zt - 6.35), p[m_k])
        root.box((bcx, yc, zt + 0.14), (bwx + 0.3, wy_span + 0.15, 0.28), p["ovp_trim"])
        n_w = max(1, int(bwx // 3.4))
        for wi in range(n_w):
            xw_c = bx0 + (wi + 0.5) * (bwx / n_w)
            root.box((xw_c, yc - 0.5 * wy_span + 0.08, 7.95), (1.25, 0.14, 1.55), p["ovp_glass"])
        if has_hip:
            root.box((bcx, yc, zt + 0.52), (bwx - 0.4, wy_span - 0.4, 0.48), p["ovp_roof"])

    ax0, ax1 = -308.6, -295.8
    acx, awx = 0.5 * (ax0 + ax1), ax1 - ax0
    root.box((acx, yc, 9.70), (awx, wy_span - 0.2, 1.30), p["ovp_cream"])
    root.box((acx, yc, 10.42), (awx + 2.2, wy_span + 0.3, 0.26), p["ovp_trim"])
    arch_xs = [ax0 + k * (awx / 3.0) for k in range(4)]
    for px_a in arch_xs:
        for side_y in (-1.0, 1.0):
            root.box((px_a, yc + side_y * 2.55, 7.70), (0.88, 0.65, 2.70), p["ovp_cream"])
    for k_a in range(3):
        cx_a = 0.5 * (arch_xs[k_a] + arch_xs[k_a + 1])
        for side_y in (-1.0, 1.0):
            yy = yc + side_y * 2.55
            root.box((cx_a, yy, 8.88), (3.4, 0.55, 0.36), p["ovp_ochre"])
            root.box((cx_a, yy, 6.92), (3.3, 0.06, 0.95), p["ovp_iron"])

    root.text_3d("北京欢乐谷 · 欢天喜地", (acx + 2.0, yc - 2.85, 11.05), 0.78, p["sign_gold"], local_yaw=0.0, max_width=13.5, bold=True, depth=0.08)
    root.box((-272.2, yc - 3.05, 8.55), (5.2, 0.14, 2.25), p["sign_white"])
    root.box((-272.2, yc - 3.13, 8.55), (4.96, 0.08, 2.02), p["sign_blue"])
    root.text_3d("↑ ↑ ↑ ↱", (-272.2, yc - 3.20, 8.55), 0.95, p["sign_white"], local_yaw=0.0, max_width=4.5, bold=True, depth=0.04)


def _peaked_security_tent(root, p, cx: float, cy: float, bz: float) -> None:
    for dx in (-2.1, 2.1):
        for dy in (-2.1, 2.1):
            root.cylinder((cx + dx, cy + dy, bz), (cx + dx, cy + dy, bz + 2.55), 0.05, p["inox"], 6)
    root.box((cx, cy, bz + 2.68), (4.5, 4.5, 0.28), p["tent_green"])
    v = [
        (cx - 2.3, cy - 2.3, bz + 2.82),
        (cx + 2.3, cy - 2.3, bz + 2.82),
        (cx + 2.3, cy + 2.3, bz + 2.82),
        (cx - 2.3, cy + 2.3, bz + 2.82),
        (cx, cy, bz + 3.95),
    ]
    root.mesh(v, ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)), p["tent_green"])


def _oct_residential_tower(root, p, cx: float, cy: float, wx: float, wy: float, zt: float, wall_m: int) -> None:
    """Articulated Beijing OCT residential slab tower (`北京华侨城住区`) with window bands & cornice."""
    root.box((cx, cy, 2.0), (wx, wy, 4.0), p["gate_dark"])
    root.box((cx, cy, 0.5 * (4.0 + zt)), (wx - 0.2, wy - 0.2, zt - 4.0), wall_m)
    root.box((cx, cy, zt + 0.4), (wx + 0.5, wy + 0.5, 0.8), p["ovp_trim"])
    root.box((cx, cy, zt + 1.5), (0.45 * wx, 0.55 * wy, 1.5), p["east_tower_lt"])
    xw = cx - 0.5 * wx - 0.06
    yn = cy + 0.5 * wy + 0.06
    ys = cy - 0.5 * wy - 0.06
    for fz in range(5, int(zt) - 2, 3):
        root.box((cx, cy, float(fz) - 0.14), (wx + 0.18, wy + 0.18, 0.20), p["ovp_trim"])
        _quad_v(root, xw, cy + 0.36 * wy, xw, cy - 0.36 * wy, float(fz) + 0.2, float(fz) + 2.1, p["east_tower_gl"])
        for bx in (-0.30 * wx, 0.0, 0.30 * wx):
            _quad_v(root, cx + bx - 3.2, yn, cx + bx + 3.2, yn, float(fz) + 0.2, float(fz) + 2.1, p["east_tower_gl"])
            _quad_v(root, cx + bx + 3.2, ys, cx + bx - 3.2, ys, float(fz) + 0.2, float(fz) + 2.1, p["east_tower_gl"])


def _build_happy_valley_plaza_and_south_corridor(root, p) -> None:
    """Happy Valley Plaza, Red Coaster & Wonder Mountain (`preserved`), plus Southern Corridor to `Y = -5470` (`ly = 30`)."""
    bz = PLAZA_Z  # 0.16 m

    # 1. Articulated South-West Visitor Service & Ticket Building (`lx in [-378, -337], ly in [365, 401]`)
    root.box((-353.0, 388.0, 4.5), (26.0, 20.0, 8.7), p["ovp_cream"])
    root.box((-353.0, 388.0, 8.95), (26.8, 20.8, 0.35), p["ovp_trim"])
    root.box((-348.5, 391.5, 11.4), (13.5, 12.0, 4.6), p["ovp_ochre"])
    root.box((-348.5, 391.5, 13.8), (14.2, 12.6, 0.32), p["ovp_roof"])
    for wy_f in (381.5, 387.5, 393.5):
        _quad_v(root, -339.92, wy_f - 1.6, -339.92, wy_f + 1.6, 5.2, 7.8, p["ovp_glass"])
        _quad_v(root, -339.92, wy_f - 1.4, -339.92, wy_f + 1.4, 1.3, 3.8, p["ovp_glass"])
    for wx_n in (-362.0, -355.0, -348.0, -342.5):
        _quad_v(root, wx_n + 1.5, 398.08, wx_n - 1.5, 398.08, 5.2, 7.8, p["ovp_glass"])
    root.box((-344.2, 397.9, 1.75), (2.2, 0.4, 3.1), p["gate_dark"])
    for st_i in range(4):
        root.box((-344.2, 399.2 + st_i * 0.45, bz + 0.14 * (4 - st_i)), (4.4, 0.45, 0.28), p["ovp_trim"])
    for kz_s, m_st in enumerate(("fest_red", "sign_gold", "fest_cyan", "fest_red", "sign_gold")):
        root.box((-375.5, 375.0, 1.6 + kz_s * 1.85), (20.0, 32.0, 1.55), p[m_st])
    root.box((-375.5, 375.0, 11.2), (21.2, 33.2, 0.55), p["gate_dark"])

    # 2. Happy Valley Entrance Colonnade, Curved Left Canopy Wing & Security/Ticket Forecourt
    root.box((-404.0, 416.0, 4.9), (18.0, 34.0, 9.5), p["gate_dark"])
    _quad_v(root, -394.9, 400.0, -394.9, 432.0, 1.2, 8.8, p["gate_glass"])
    for ky_m in range(400, 434, 3):
        root.box((-394.7, float(ky_m), 5.2), (0.32, 0.18, 9.2), p["oct_silver_dk"])
    root.box((-403.0, 416.0, 10.05), (20.4, 35.6, 0.65), p["gate_dark"])
    root.box((-393.2, 416.0, 10.45), (1.8, 36.0, 0.35), p["oct_silver"])

    root.box((-386.8, 451.0, 6.45), (13.6, 44.0, 0.85), p["gate_dark"])
    root.box((-386.5, 451.0, 7.05), (14.4, 44.8, 0.38), p["oct_silver"])
    root.box((-380.2, 450.0, 7.65), (1.2, 22.0, 2.35), p["fest_red"])
    root.box((-379.8, 450.0, 8.95), (1.5, 23.2, 0.36), p["sign_gold"])
    root.text_3d("北京欢乐谷 HAPPY VALLEY", (-379.4, 450.0, 7.68), 1.08, p["sign_gold"], local_yaw=1.5707963, max_width=20.2, bold=True, depth=0.10)

    for col_y in range(431, 473, 5):
        fcy = float(col_y)
        for cx_p in (-381.2, -391.5):
            root.box((cx_p, fcy, bz + 0.55), (0.92, 0.92, 1.10), p["ovp_pier"])
            root.cylinder((cx_p, fcy, bz + 1.10), (cx_p, fcy, 6.10), 0.34, p["gate_dark"], 12)
        if col_y < 469:
            root.box((-385.8, fcy + 2.5, bz + 1.35), (2.4, 1.6, 2.5), p["ovp_cream"])
            _quad_v(root, -384.55, fcy + 1.8, -384.55, fcy + 3.2, bz + 1.0, bz + 2.4, p["gate_glass"])
            for dy_ts in (-0.9, 0.0, 0.9):
                root.box((-382.4, fcy + 2.5 + dy_ts, bz + 0.52), (1.35, 0.16, 0.96), p["inox"])

    for ty_tent in (413.5, 421.5, 429.5):
        _peaked_security_tent(root, p, -374.5, ty_tent, bz)
    for qy in range(434, 462, 4):
        root.box((-373.5, float(qy), bz + 0.50), (5.6, 0.06, 0.92), p["inox"])
    for ky_k in (436.0, 461.0):
        root.box((-371.0, ky_k, bz + 1.55), (2.2, 2.4, 2.9), p["fest_red"])
        root.box((-371.0, ky_k, bz + 3.12), (2.6, 2.8, 0.24), p["sign_gold"])

    # 3. Wonder Mountain & Red Roller-Coaster Track (exact preserved BJ07 occlusion!)
    for mx, my, r_base, r_top, z_pk, rk_m in (
        (-422.0, 445.5, 9.8, 1.9, 27.8, "rock_gold"),
        (-420.2, 449.2, 7.6, 2.2, 22.0, "rock_mid"),
        (-424.2, 440.8, 8.2, 2.4, 23.4, "rock_gold"),
        (-418.0, 443.0, 6.8, 2.5, 17.5, "rock_dark"),
        (-425.8, 451.0, 7.4, 2.6, 18.8, "rock_mid"),
        (-423.0, 435.5, 6.5, 2.8, 14.8, "rock_dark"),
    ):
        root.cylinder((mx, my, bz), (mx, my, z_pk), r_base, p[rk_m], segments=7, r2=r_top, smooth=False)

    n_seg = 26
    prev_sp = prev_l = prev_r = None
    for i in range(n_seg + 1):
        u = i / n_seg
        ang = (u - 0.5) * 2.25
        cx_t = -431.0 + 10.5 * math.sin(ang)
        cy_t = 425.5 + 29.0 * (u - 0.5)
        cz_t = 8.4 + 21.8 * (math.cos(ang * 0.68) ** 1.55)
        spine = (cx_t, cy_t, cz_t)
        rail_l = (cx_t + 0.62, cy_t - 0.42, cz_t + 0.62)
        rail_r = (cx_t + 0.62, cy_t + 0.42, cz_t + 0.62)
        if prev_sp is not None:
            root.cylinder(prev_sp, spine, 0.26, p["coaster_red"], 8)
            root.cylinder(prev_l, rail_l, 0.12, p["coaster_red"], 6)
            root.cylinder(prev_r, rail_r, 0.12, p["coaster_red"], 6)
            root.beam(spine, rail_l, 0.11, 0.11, p["coaster_red"])
            root.beam(spine, rail_r, 0.11, 0.11, p["coaster_red"])
            root.beam(prev_l, rail_r, 0.07, 0.07, p["coaster_red"])
        if i in (5, 9, 13, 17, 21):
            root.cylinder((cx_t - 2.6, cy_t, 6.0), spine, 0.30, p["coaster_col"], 8)
            root.cylinder((cx_t + 2.2, cy_t, 6.0), spine, 0.26, p["coaster_col"], 8)
            if cz_t > 18.0:
                root.beam((cx_t - 1.6, cy_t, 15.5), (cx_t + 1.4, cy_t, 15.5), 0.18, 0.18, p["coaster_col"])
        prev_sp, prev_l, prev_r = spine, rail_l, rail_r

    prev_b = None
    for j in range(13):
        v_u = j / 12.0
        pt_b = (-438.0 + 7.0 * math.sin(v_u * math.pi), 452.0 + 20.0 * v_u, 7.8 + 7.6 * math.sin(v_u * math.pi))
        if prev_b is not None:
            root.cylinder(prev_b, pt_b, 0.20, p["coaster_red"], 8)
        prev_b = pt_b

    for px_bg, py_bg, wx_bg, wy_bg, zt_bg, mk_bg in (
        (-462.0, 396.0, 24.0, 38.0, 15.5, "ovp_ochre"),
        (-468.0, 436.0, 26.0, 42.0, 14.2, "ovp_coral"),
        (-458.0, 476.0, 24.0, 34.0, 16.4, "ovp_cream"),
    ):
        root.box((px_bg, py_bg, 0.5 * zt_bg), (wx_bg, wy_bg, zt_bg), p[mk_bg])
        root.box((px_bg, py_bg, zt_bg + 0.6), (wx_bg + 1.6, wy_bg + 1.6, 1.2), p["ovp_roof"])

    root.box((-344.0, 468.0, bz + 0.45), (14.0, 22.0, 0.90), p["fest_red"])
    root.box((-344.0, 468.0, bz + 0.94), (14.4, 22.4, 0.10), p["sign_gold"])
    root.cylinder((-342.5, 467.0, bz + 2.35), (-340.2, 467.0, bz + 2.35), 1.65, p["fest_red"], 14)
    root.cylinder((-342.6, 467.0, bz + 2.35), (-342.5, 467.0, bz + 2.35), 1.50, p["sign_gold"], 14)
    for sy_m, col_m in ((458.5, "fest_pink"), (463.0, "fest_cyan"), (472.5, "sign_gold"), (476.5, "fest_cyan")):
        root.cylinder((-341.0, sy_m, bz + 0.90), (-341.0, sy_m, bz + 2.85), 1.05, p[col_m], 10, r2=0.72)
        root.cylinder((-341.0, sy_m, bz + 2.85), (-341.0, sy_m, bz + 3.75), 0.65, p[col_m], 10, r2=0.45)
    for fy_fl in (456.0, 464.5, 473.0, 481.5):
        root.cylinder((-333.5, fy_fl, bz), (-333.5, fy_fl, bz + 19.2), 0.14, p["flag_silver"], 10, r2=0.055)
    root.box((-425.0, 496.5, bz + 0.35), (86.0, 6.0, 0.70), p["ovp_trim"])

    # 4. East Side Commercial Pavilion (3 `storefront.display` bays, `0/3` blocked) & Northern Street-Mouth Corner
    root.box((-242.0, 435.0, 4.2), (12.0, 42.0, 8.4), p["ovp_cream"])
    root.box((-250.0, 435.0, 6.3), (4.1, 42.0, 4.2), p["ovp_cream"])
    root.quad((-252.05, 416.0, 0.16), (-252.05, 454.0, 0.16), (-252.05, 454.0, 4.2), (-252.05, 416.0, 4.2), p["shop_glass"])
    disp_tones = (p["fest_red"], p["sign_gold"], p["sign_white"], p["fest_cyan"])
    for idx_s, sy_s in enumerate((423.0, 435.0, 447.0)):
        storefront_display(
            root.child((-251.8, sy_s, 0.16), -1.5707963),
            3.40,
            idx_s + 1,
            p["gate_dark"],
            p["sign_gold"],
            p["ovp_ochre"],
            disp_tones,
            clear_depth=2.60,
        )
    root.box((-250.0, 466.5, 6.2), (18.0, 14.0, 12.4), p["east_tower_lt"])
    for fz_c in (2.2, 5.8, 9.2):
        _quad_v(root, -259.05, 460.5, -259.05, 472.5, fz_c, fz_c + 2.1, p["east_tower_gl"])

    # 5. Southern Corridor Street-Walls (`Y = -5140 -> -5470`, `ly in [30, 360]`) flanking `Route_01` & Jinchan South Rd!
    # A) West Side (`lx in [-395, -325]`): Happy Valley South Perimeter Themed Wall, South Gatehouse (`w937424120`) & Park Backdrop
    for wy0, wy1 in ((228.0, 355.0), (32.0, 203.0)):
        wym, wysp = 0.5 * (wy0 + wy1), wy1 - wy0
        root.box((-326.5, wym, bz + 0.55), (0.65, wysp, 1.10), p["ovp_ochre"])
        root.box((-326.5, wym, bz + 1.75), (0.14, wysp - 0.6, 1.30), p["ovp_iron"])
        n_wp = int(wysp // 6.0)
        for kp in range(n_wp + 1):
            py_w = wy0 + kp * (wysp / max(1, n_wp))
            root.box((-326.5, py_w, bz + 1.45), (0.88, 0.88, 2.90), p["ovp_pier"])
            root.box((-326.5, py_w, bz + 2.98), (1.05, 1.05, 0.18), p["ovp_roof"])
    # Happy Valley South Service Gatehouse flanking `w937424120` (`ly ≈ 215`, `lx = -334`)
    for sy_g in (203.2, 227.2):
        root.box((-333.5, sy_g, 3.2), (8.5, 5.8, 6.4), p["ovp_cream"])
        root.box((-333.5, sy_g, 6.6), (9.2, 6.4, 0.45), p["ovp_roof"])
    root.box((-333.5, 215.2, 5.8), (2.4, 19.0, 1.1), p["ovp_ochre"])
    root.text_3d("欢乐谷南工作门", (-332.2, 215.2, 5.8), 0.58, p["sign_gold"], local_yaw=1.5707963, max_width=11.0, bold=True, depth=0.05)
    # Inner-park southern themed halls peeking above perimeter trees (`Route_01` right background)
    root.box((-368.0, 275.0, 8.2), (32.0, 48.0, 16.4), p["ovp_coral"])
    root.box((-372.0, 138.0, 7.5), (34.0, 52.0, 15.0), p["ovp_ochre"])

    # B) East Side (`lx in [-258, -110]`): Real OSM Beijing OCT Commercial Promenade & Apartment Slabs (`w173053060`, `w173183380`, `w173183422`, `w173183406`)!
    # 2F/3F streetfront commercial podiums along Jinchan West Rd east sidewalk & Jinchan South Rd corners
    for cx_p, cy_p, wx_p, wy_p, z_p, sign_t in (
        (-248.0, 315.0, 18.0, 74.0, 9.6, "华侨城商业街"),
        (-247.0, 250.0, 18.0, 36.0, 10.4, "金蝉南路生活汇"),
        (-247.0, 174.0, 18.0, 48.0, 9.8, "社区便民中心"),
        (-247.0, 86.0, 18.0, 56.0, 9.6, "华侨城南区底商"),
    ):
        root.box((cx_p, cy_p, 0.5 * z_p), (wx_p, wy_p, z_p), p["east_tower_lt"])
        root.box((cx_p, cy_p, z_p + 0.25), (wx_p + 0.6, wy_p + 0.6, 0.5), p["ovp_trim"])
        xw_f = cx_p - 0.5 * wx_p - 0.06
        _quad_v(root, xw_f, cy_p - 0.44 * wy_p, xw_f, cy_p + 0.44 * wy_p, 0.2, 3.8, p["shop_glass"])
        _quad_v(root, xw_f, cy_p - 0.44 * wy_p, xw_f, cy_p + 0.44 * wy_p, 5.2, 7.8, p["east_tower_gl"])
        root.box((xw_f - 0.12, cy_p, 4.35), (0.28, min(14.0, 0.6 * wy_p), 0.85), p["fest_red"])
        root.text_3d(sign_t, (xw_f - 0.30, cy_p, 4.35), 0.42, p["sign_white"], local_yaw=-1.5707963, max_width=12.0, bold=True, depth=0.04)

    # Real OSM OCT residential high-rise apartment slabs (`X - 3500, Y + 5500`)
    _oct_residential_tower(root, p, -192.0, 465.0, 56.0, 17.0, 54.0, p["east_tower_dk"])
    _oct_residential_tower(root, p, -192.0, 398.5, 56.0, 17.0, 54.0, p["east_tower_warm"])
    _oct_residential_tower(root, p, -172.0, 329.0, 82.0, 17.0, 52.0, p["east_tower_dk"])    # w173053060
    _oct_residential_tower(root, p, -172.0, 258.4, 82.0, 17.0, 52.0, p["east_tower_warm"])  # w173183380 (north of Jinchan South Rd!)
    _oct_residential_tower(root, p, -200.0, 113.3, 86.0, 24.0, 56.0, p["east_tower_dk"])    # w173183422 (south of Jinchan South Rd!)
    _oct_residential_tower(root, p, -196.0, 50.6, 88.0, 22.0, 54.0, p["east_tower_warm"])   # w173183406 (near Y=-5450!)


def build_oct_theatre_world(ir, world_root) -> None:
    """World-coordinate constructor for OCT Grand Theatre (`华侨城大剧院 w630718939`).

    Called ONLY in `C13` preview `context` (disabled during multi-tile joint loading) and in `C14` `core`.
    """
    p = _palette(ir)
    shells = (
        (3082.0, -4964.0, 58.0, 48.0, 22.8),
        (3052.0, -4950.0, 52.0, 44.0, 24.2),
        (3104.0, -4980.0, 30.0, 32.0, 17.6),
    )
    for sx, sy, wx, wy, zt in shells:
        pts_b = [
            (sx - 0.5 * wx, sy - 0.5 * wy, 0.2),
            (sx + 0.5 * wx, sy - 0.5 * wy, 0.2),
            (sx + 0.5 * wx, sy + 0.5 * wy, 0.2),
            (sx - 0.5 * wx, sy + 0.5 * wy, 0.2),
            (sx - 0.44 * wx, sy - 0.43 * wy, zt),
            (sx + 0.54 * wx, sy - 0.44 * wy, zt - 1.2),
            (sx + 0.48 * wx, sy + 0.46 * wy, zt),
            (sx - 0.46 * wx, sy + 0.46 * wy, zt),
        ]
        world_root.mesh(pts_b, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)), p["oct_silver"])
        world_root.box((sx + 0.50 * wx - 0.3, sy, 3.6), (0.8, 0.72 * wy, 6.2), p["oct_glass"])
        world_root.box((sx, sy - 0.50 * wy + 0.3, 3.6), (0.72 * wx, 0.8, 6.2), p["oct_glass"])
        for rz in (8.5, 13.5, 18.5):
            if rz < zt - 1.5:
                world_root.box((sx + 0.51 * wx, sy, rz), (0.35, 0.85 * wy, 0.22), p["oct_silver_dk"])
                world_root.box((sx, sy - 0.51 * wy, rz), (0.85 * wx, 0.35, 0.22), p["oct_silver_dk"])

    world_root.box((3064.0, -4954.0, 27.8), (34.0, 30.0, 12.0), p["oct_fly_white"])
    world_root.box((3082.0, -4954.0, 31.2), (6.0, 29.6, 5.2), p["oct_silver_dk"])
    world_root.text_3d("OCT", (3084.0, -4988.4, 15.2), 1.45, p["oct_green"], local_yaw=0.45, max_width=6.0, bold=True, depth=0.12)
    world_root.text_3d("华侨城·大剧院", (3095.5, -4983.0, 14.8), 1.55, p["oct_navy"], local_yaw=0.45, max_width=16.5, bold=True, depth=0.12)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_themed_pedestrian_overpass(root, p)
    _build_happy_valley_plaza_and_south_corridor(root, p)
