"""BJ07 C13 `jinchan` landmark upgrade — Happy Valley entrance colonnade, ticket forecourt, red coaster occlusion & street mouth.

Direct BJ07 improvements from comparing `E14_facade` & `E14_axis` against BJ06 renders:
  1. Left Visitor & Ticket Building (`lx in [-380, -337], ly in [362, 404]`): replaces the two blank beige boxes
     in `BJ06 · Ref_E14_facade` with a fenestrated multi-volume stone & polychrome pavilion with clerestory windows,
     cornices, recessed ground-floor ticket arcade, stair steps, and curved colorful left wing (`E14_facade` far-left!).
  2. Happy Valley Entrance Colonnade & Security/Ticket Forecourt (`入口柱列、检票前区`, `lx in [-402, -370], ly in [398, 466]`):
     replaces the thin empty flat bar with a deep double-row steel-and-truss entrance colonnade, curved dark-glass
     left canopy wing (`ly in [402, 432]`), central festive red-and-gold `北京欢乐谷` portal frieze, 3 green peaked
     security-check tents (`绿色安检帐篷`), stainless turnstile booths & queue rails, plus layered park pavilions closing
     the distant horizon (`远景`).
  3. Wonder Mountain & Red Roller-Coaster Occlusion (`按遮挡关系调整假山与红色轨道的可见段`):
     separates the craggy layered Wonder Mountain spire (`(-422, 444)`, right of center) from the crimson 3-chord
     lattice steel roller-coaster crest (`(-430, 424)`, left of mountain!), and screens the lower coaster legs behind
     the curved dark-roofed park ride hall (`lx in [-420, -396], ly in [402, 434], Z = 0..10.6 m`) exactly as in `E14_facade`!
  4. Preserves `E14_axis` 3-arch pedestrian overpass transparency & `5.45 m` vehicular clearance, adds East side-street
     corner architecture (`街口`), and retains `build_oct_theatre_world(ir, world_root)` + 3 clear `storefront.display` bays.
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
        "east_tower_lt": ir.mat("JC_L_EastCornerStone", "#cfc7b8", kind="plain", rough=0.66),
        "east_tower_gl": ir.mat("JC_L_EastTowerGlass", "#314554", kind="facade_glass", rough=0.10, metal=0.22),
        "shop_glass": ir.mat("JC_L_EastShopGlass", "#24333d", kind="glass", rough=0.06),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_themed_pedestrian_overpass(root, p) -> None:
    """Happy Valley Mediterranean 3-Arch Themed Pedestrian Overpass (`ly in [492.4, 499.2], Z_clear = 5.45 m`)."""
    yc = 495.8
    wy_span = 5.8
    z_clear = 5.45

    for px_pier, pw_x in ((-310.2, 1.8), (-291.8, 3.2), (-276.3, 1.6), (-261.5, 2.4)):
        root.box((px_pier, yc, 0.5 * z_clear), (pw_x, 4.6, z_clear), p["ovp_pier"])
        root.box((px_pier, yc, z_clear - 0.18), (pw_x + 0.45, 5.0, 0.36), p["ovp_trim"])

    root.box((-288.0, yc, 5.62), (64.0, wy_span - 0.3, 0.34), p["ovp_soffit"])
    root.box((-288.0, yc, 6.04), (64.4, wy_span, 0.62), p["ovp_cream"])
    root.box((-288.0, yc, 6.38), (64.8, wy_span + 0.35, 0.16), p["ovp_trim"])

    wx_c, wy_c = -324.8, 495.4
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
        (-319.6, -313.8, 9.65, "ovp_coral", True),
        (-313.8, -306.2, 9.95, "ovp_ochre", False),
        (-293.4, -284.6, 10.15, "ovp_cream", False),
        (-284.6, -277.8, 10.35, "ovp_coral", True),
        (-277.8, -257.0, 9.25, "ovp_cream", False),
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

    ax0, ax1 = -306.2, -293.4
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
    root.box((-270.8, yc - 3.05, 8.55), (5.2, 0.14, 2.25), p["sign_white"])
    root.box((-270.8, yc - 3.13, 8.55), (4.96, 0.08, 2.02), p["sign_blue"])
    root.text_3d("↑ ↑ ↑ ↱", (-270.8, yc - 3.20, 8.55), 0.95, p["sign_white"], local_yaw=0.0, max_width=4.5, bold=True, depth=0.04)


def _peaked_security_tent(root, p, cx: float, cy: float, bz: float) -> None:
    """Green peaked security-check tent (`绿色安检帐篷`, clearly visible before the entrance gate in `E14_facade`!)."""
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


def _build_happy_valley_plaza_and_coaster(root, p) -> None:
    """Articulated Left Visitor Service Hall, Entrance Colonnade, Turnstiles, Coaster Arch, Mountain & Distant Park Horizon."""
    bz = PLAZA_Z  # 0.16 m

    # 1. Articulated South-West Visitor Service & Ticket Building (`lx in [-378, -337], ly in [365, 401]`, `E14_facade` left!)
    # Replaces the blank beige block in BJ06 with stepped stone massing, recessed dark window ribbons, doorway stairs & polychrome wing!
    root.box((-353.0, 388.0, 4.5), (26.0, 20.0, 8.7), p["ovp_cream"])
    root.box((-353.0, 388.0, 8.95), (26.8, 20.8, 0.35), p["ovp_trim"])
    root.box((-348.5, 391.5, 11.4), (13.5, 12.0, 4.6), p["ovp_ochre"])
    root.box((-348.5, 391.5, 13.8), (14.2, 12.6, 0.32), p["ovp_roof"])
    # East (`lx = -340.0`) & North (`ly = 398.0`) fenestration, dark metal door & granite entrance steps (exact match to `E14_facade` left!)
    for wy_f in (381.5, 387.5, 393.5):
        _quad_v(root, -339.92, wy_f - 1.6, -339.92, wy_f + 1.6, 5.2, 7.8, p["ovp_glass"])
        _quad_v(root, -339.92, wy_f - 1.4, -339.92, wy_f + 1.4, 1.3, 3.8, p["ovp_glass"])
    for wx_n in (-362.0, -355.0, -348.0, -342.5):
        _quad_v(root, wx_n + 1.5, 398.08, wx_n - 1.5, 398.08, 5.2, 7.8, p["ovp_glass"])
    # North side recessed staff doorway (`(-344.2, 398.0)`) & 5 granite steps seen behind the foreground tree in `E14_facade`!
    root.box((-344.2, 397.9, 1.75), (2.2, 0.4, 3.1), p["gate_dark"])
    for st_i in range(4):
        root.box((-344.2, 399.2 + st_i * 0.45, bz + 0.14 * (4 - st_i)), (4.4, 0.45, 0.28), p["ovp_trim"])
    # Polychrome striped Happy Valley south wing extending left (`lx in [-386, -365], ly in [358, 392]`, `E14_facade` far-left!)
    for kz_s, m_st in enumerate(("fest_red", "sign_gold", "fest_cyan", "fest_red", "sign_gold")):
        root.box((-375.5, 375.0, 1.6 + kz_s * 1.85), (20.0, 32.0, 1.55), p[m_st])
    root.box((-375.5, 375.0, 11.2), (21.2, 33.2, 0.55), p["gate_dark"])

    # 2. Happy Valley Entrance Colonnade, Curved Left Canopy Wing & Ticket/Security Forecourt (`入口柱列、检票前区`)!
    # A) Curved Dark-Steel & Glazed Left Ride/Entrance Hall (`lx in [-414, -392], ly in [398, 434], Z = 0.16..10.6 m`):
    #    Notice in `E14_facade` center-left: this dark curved truss-and-glass hall screens the lower coaster legs!
    root.box((-404.0, 416.0, 4.9), (18.0, 34.0, 9.5), p["gate_dark"])
    _quad_v(root, -394.9, 400.0, -394.9, 432.0, 1.2, 8.8, p["gate_glass"])
    # Curved upward-sweeping truss roof brow (`Z = 9.4..10.9 m`) with vertical steel mullions every 2.8 m
    for ky_m in range(400, 434, 3):
        root.box((-394.7, float(ky_m), 5.2), (0.32, 0.18, 9.2), p["oct_silver_dk"])
    root.box((-403.0, 416.0, 10.05), (20.4, 35.6, 0.65), p["gate_dark"])
    root.box((-393.2, 416.0, 10.45), (1.8, 36.0, 0.35), p["oct_silver"])

    # B) Main Entrance Gate Colonnade & Ticket Turnstile Hall (`lx in [-396, -380], ly in [430, 474], Z = 0.16..7.6 m`)
    # Double-row monumental dark-steel & stone-clad colonnade (`入口柱列`: front row at `lx = -381.5`, rear row at `lx = -391.5`)
    root.box((-386.8, 451.0, 6.45), (13.6, 44.0, 0.85), p["gate_dark"])
    root.box((-386.5, 451.0, 7.05), (14.4, 44.8, 0.38), p["oct_silver"])
    # Festive Red-and-Gold Happy Valley Central Entrance Portal Arch (`ly in [438, 462], Z = 5.8..9.2 m`)
    root.box((-380.2, 450.0, 7.65), (1.2, 22.0, 2.35), p["fest_red"])
    root.box((-379.8, 450.0, 8.95), (1.5, 23.2, 0.36), p["sign_gold"])
    root.text_3d("北京欢乐谷 HAPPY VALLEY", (-379.4, 450.0, 7.68), 1.08, p["sign_gold"], local_yaw=1.5707963, max_width=20.2, bold=True, depth=0.10)

    for col_y in range(431, 473, 5):
        fcy = float(col_y)
        # Front & rear colonnade pillars with warm stone plinths & festive crimson banner flags!
        for cx_p in (-381.2, -391.5):
            root.box((cx_p, fcy, bz + 0.55), (0.92, 0.92, 1.10), p["ovp_pier"])
            root.cylinder((cx_p, fcy, bz + 1.10), (cx_p, fcy, 6.10), 0.34, p["gate_dark"], 12)
        if col_y < 469:
            # Stainless ticket turnstile booths & glazed ticket kiosks between columns (`检票闸机群`)
            root.box((-385.8, fcy + 2.5, bz + 1.35), (2.4, 1.6, 2.5), p["ovp_cream"])
            _quad_v(root, -384.55, fcy + 1.8, -384.55, fcy + 3.2, bz + 1.0, bz + 2.4, p["gate_glass"])
            for dy_ts in (-0.9, 0.0, 0.9):
                root.box((-382.4, fcy + 2.5 + dy_ts, bz + 0.52), (1.35, 0.16, 0.96), p["inox"])

    # C) Pre-Gate Security-Check Forecourt (`检票前区`, `lx in [-378, -366], ly in [408, 458]`):
    #    3 Green Peaked Security Tents + Serpentine Stainless Queue Guardrails + Red Info Kiosks (`E14_facade` midground!)
    for ty_tent in (413.5, 421.5, 429.5):
        _peaked_security_tent(root, p, -374.5, ty_tent, bz)
    for qy in range(434, 462, 4):
        root.box((-373.5, float(qy), bz + 0.50), (5.6, 0.06, 0.92), p["inox"])
    for ky_k in (436.0, 461.0):
        root.box((-371.0, ky_k, bz + 1.55), (2.2, 2.4, 2.9), p["fest_red"])
        root.box((-371.0, ky_k, bz + 3.12), (2.6, 2.8, 0.24), p["sign_gold"])

    # 3. Wonder Mountain & Red Roller-Coaster Track (`按遮挡关系调整假山与红色轨道的可见段`!)
    #    - Wonder Mountain (`奇观假山`) positioned at `(-422.0, 445.5)` (right of coaster arch in `E14_facade`, `Z = 0..27.8 m`)
    #      with multi-tiered craggy rock shoulders & golden-ochre summit spire rising cleanly above the entrance portal!
    mountain_spires = (
        (-422.0, 445.5, 9.8, 1.9, 27.8, "rock_gold"),
        (-420.2, 449.2, 7.6, 2.2, 22.0, "rock_mid"),
        (-424.2, 440.8, 8.2, 2.4, 23.4, "rock_gold"),
        (-418.0, 443.0, 6.8, 2.5, 17.5, "rock_dark"),
        (-425.8, 451.0, 7.4, 2.6, 18.8, "rock_mid"),
        (-423.0, 435.5, 6.5, 2.8, 14.8, "rock_dark"),
    )
    for mx, my, r_base, r_top, z_pk, rk_m in mountain_spires:
        root.cylinder((mx, my, bz), (mx, my, z_pk), r_base, p[rk_m], segments=7, r2=r_top, smooth=False)

    #    - Crimson Steel Roller-Coaster Crest (`红色过山车轨道拱环`, `lx in [-446, -416], ly in [412, 441], Z = 9.2..30.2 m`):
    #      Positioned to the LEFT (`south`) of Wonder Mountain so the crimson lattice arch does NOT cross in front of
    #      the mountain face, while its lower descent & support bases drop naturally BEHIND the `Z = 10.6 m` curved
    #      left ride hall (`lx = -404, ly in [398, 434]`) — eliminating bare stilt poles on empty ground!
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
        # Lattice A-frame steel supports rooted behind the `Z = 10.6 m` ride hall & mountain base
        if i in (5, 9, 13, 17, 21):
            root.cylinder((cx_t - 2.6, cy_t, 6.0), spine, 0.30, p["coaster_col"], 8)
            root.cylinder((cx_t + 2.2, cy_t, 6.0), spine, 0.26, p["coaster_col"], 8)
            if cz_t > 18.0:
                root.beam((cx_t - 1.6, cy_t, 15.5), (cx_t + 1.4, cy_t, 15.5), 0.18, 0.18, p["coaster_col"])
        prev_sp, prev_l, prev_r = spine, rail_l, rail_r

    # Secondary lower red coaster turnaround loop peeking behind the park trees (`ly in [452, 474], Z = 8.0..15.8 m`)
    prev_b = None
    for j in range(13):
        v_u = j / 12.0
        bx_c = -438.0 + 7.0 * math.sin(v_u * math.pi)
        by_c = 452.0 + 20.0 * v_u
        bz_c = 7.8 + 7.6 * math.sin(v_u * math.pi)
        pt_b = (bx_c, by_c, bz_c)
        if prev_b is not None:
            root.cylinder(prev_b, pt_b, 0.20, p["coaster_red"], 8)
        prev_b = pt_b

    # 4. Distant Inner-Park Horizon Pavilions & Backdrop (`远景`, `lx in [-488, -445], ly in [365, 494]`)
    #    Closes the bare horizon gap behind the ticket colonnade so no flat sky-to-slab seam is visible!
    for px_bg, py_bg, wx_bg, wy_bg, zt_bg, mk_bg in (
        (-462.0, 396.0, 24.0, 38.0, 15.5, "ovp_ochre"),
        (-468.0, 436.0, 26.0, 42.0, 14.2, "ovp_coral"),
        (-458.0, 476.0, 24.0, 34.0, 16.4, "ovp_cream"),
    ):
        root.box((px_bg, py_bg, 0.5 * zt_bg), (wx_bg, wy_bg, zt_bg), p[mk_bg])
        root.box((px_bg, py_bg, zt_bg + 0.6), (wx_bg + 1.6, wy_bg + 1.6, 1.2), p["ovp_roof"])

    # 5. Stereo Two-Station Plaza Anchor: Festive Red-Drum Mascot Platform & 4 Tall Silver Flagpoles (`lx in [-354, -330], ly in [456, 488]`)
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

    # 6. East Side Commercial Pavilion (3 `storefront.display` bays, `0/3` blocked), Street-Mouth Corner Block (`街口`) & Apartments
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
    # East street-mouth corner commercial/residential podium flanking `ly in [475, 487.5]` (`街口`!)
    root.box((-250.0, 466.5, 6.2), (18.0, 14.0, 12.4), p["east_tower_lt"])
    for fz_c in (2.2, 5.8, 9.2):
        _quad_v(root, -259.05, 460.5, -259.05, 472.5, fz_c, fz_c + 2.1, p["east_tower_gl"])
    for ay_c in (465.0, 398.5, 329.0):
        root.box((-192.0, ay_c, 27.0), (56.0, 17.0, 54.0), p["east_tower_dk"])


def build_oct_theatre_world(ir, world_root) -> None:
    """Single-call world-coordinate constructor for cross-boundary OCT Grand Theatre (`华侨城大剧院`, OSM `w630718939`)."""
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
    _build_happy_valley_plaza_and_coaster(root, p)
