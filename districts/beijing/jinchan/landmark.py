"""Happy Valley Themed Pedestrian Overpass, Red Roller-Coaster, Wonder Mountain & OCT Grand Theatre Proposal (`jinchan`).

Stereo-verified across BOTH `E14_axis` `(3200.1, -5047.7)` & `E14_facade` `(3200.0, -5089.3)` (41.6 m baseline):
  1. Happy Valley Mediterranean / European Themed Pedestrian Overpass (`欢乐谷欧式主题过街天桥`, `ly in [492.4, 499.2]`,
     `43.5 m` north of `E14_axis`, 100% inside `core`!):
     - Clear vehicular headroom `Z_clear = 5.45 m` across both carriageways; piers strictly on dividers (zero lane intrusion!).
     - 2-story arched warm-ochre west pavilion tower (`lx in [-329.5, -319.2], Z = 0..11.4 m`), 3-arch central
       bridge gallery (`欢天喜地`), stepped coral/cream European facade bays, and blue 4-lane arrow sign (`↑↑↑↱`) on east span.
  2. Happy Valley Entrance Plaza, Soaring Crimson Tubular Steel Roller-Coaster Arch (`红色过山车轨道`, `Z = 6..31.5 m`)
     & Golden Craggy Wonder Mountain (`奇观雕塑建筑`, `Z = 0..27.5 m`) at `lx in [-455, -395], ly in [408, 462]`
     (100% inside `core`, centered in `E14_facade`!).
  3. Two-Station Stereo Anchor — Festive Red-Drum Mascot Platform & 4 Tall Silver Flagpoles (`lx in [-356, -330], ly in [454, 488]`):
     simultaneously visible in `E14_axis` left-foreground AND `E14_facade` right-midground!
  4. Single-call `build_oct_theatre_world(ir, world_root)` constructor for cross-boundary OCT Grand Theatre
     (`华侨城大剧院`, OSM `w630718939` in `[3007.8, -5004.5, 3111.5, -4884.5]`), invoked solely from `context.py`
     at its true geographic north-cell position (never dragged south into `[3, -6]`). Underground `layer < 0`
     footprints (`w1329825173`, `w1329825148`) are excluded from above-ground extrusion.
"""
from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import PLAZA_Z


def _palette(ir):
    return {
        # Mediterranean Themed Pedestrian Overpass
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
        # Happy Valley Roller-Coaster, Wonder Mountain & Entrance Plaza
        "coaster_red": ir.mat("JC_L_CoasterCrimson", "#c92424", kind="paint", rough=0.30, metal=0.35),
        "coaster_col": ir.mat("JC_L_CoasterSupport", "#8d7e73", kind="metal", rough=0.44, metal=0.48),
        "rock_gold": ir.mat("JC_L_WonderRockGold", "#b58f5a", kind="plain", rough=0.84),
        "rock_dark": ir.mat("JC_L_WonderRockShadow", "#7a5e3c", kind="plain", rough=0.88),
        "gate_dark": ir.mat("JC_L_GateSteel", "#2c3238", kind="metal", rough=0.42, metal=0.45),
        "fest_red": ir.mat("JC_L_FestiveRed", "#c92825", kind="paint", rough=0.42, emit=0.18),
        "fest_pink": ir.mat("JC_L_FestivePink", "#d96a8c", kind="paint", rough=0.46),
        "fest_cyan": ir.mat("JC_L_FestiveCyan", "#2e7ab8", kind="paint", rough=0.44),
        "flag_silver": ir.mat("JC_L_FlagSilver", "#c5cbd0", kind="metal", rough=0.26, metal=0.75),
        # OCT Grand Theatre & East Residential/Commercial Blocks
        "oct_silver": ir.mat("JC_L_OctSilverShell", "#b9bfc5", kind="metal", rough=0.32, metal=0.58),
        "oct_silver_dk": ir.mat("JC_L_OctSilverRib", "#848b93", kind="metal", rough=0.38, metal=0.52),
        "oct_fly_white": ir.mat("JC_L_OctFlyWhite", "#e4e3de", kind="plain", rough=0.58),
        "oct_glass": ir.mat("JC_L_OctCurtainGlass", "#263847", kind="facade_glass", rough=0.09, metal=0.28),
        "oct_green": ir.mat("JC_L_OctLogoGreen", "#2e8b47", kind="paint", rough=0.36, emit=0.20),
        "oct_navy": ir.mat("JC_L_OctLogoNavy", "#1b3668", kind="paint", rough=0.36),
        "east_tower_dk": ir.mat("JC_L_EastTowerBrown", "#4f433d", kind="plain", rough=0.66),
        "east_tower_gl": ir.mat("JC_L_EastTowerGlass", "#314554", kind="facade_glass", rough=0.10, metal=0.22),
        "shop_glass": ir.mat("JC_L_EastShopGlass", "#24333d", kind="glass", rough=0.06),
    }


def _build_themed_pedestrian_overpass(root, p) -> None:
    """Happy Valley Mediterranean 3-Arch Themed Pedestrian Overpass (`ly in [492.4, 499.2], Z_clear = 5.45 m`)."""
    yc = 495.8
    wy_span = 5.8
    z_clear = 5.45  # Clear vehicular headroom >= 5.45 m across all traffic lanes!

    # 1. Support Piers strictly on Roadside Dividers (`lx = -310.2`, `-291.8`, `-276.3`, `-261.5` — zero lane blockage!)
    for px_pier, pw_x in ((-310.2, 1.8), (-291.8, 3.2), (-276.3, 1.6), (-261.5, 2.4)):
        root.box((px_pier, yc, 0.5 * z_clear), (pw_x, 4.6, z_clear), p["ovp_pier"])
        root.box((px_pier, yc, z_clear - 0.18), (pw_x + 0.45, 5.0, 0.36), p["ovp_trim"])

    # 2. Continuous Bridge Box Deck & Shaded Underside Soffit (`lx in [-320.0, -256.0], Z = 5.45..6.35 m`)
    root.box((-288.0, yc, 5.62), (64.0, wy_span - 0.3, 0.34), p["ovp_soffit"])
    root.box((-288.0, yc, 6.04), (64.4, wy_span, 0.62), p["ovp_cream"])
    root.box((-288.0, yc, 6.38), (64.8, wy_span + 0.35, 0.16), p["ovp_trim"])

    # 3. 2-Story Arched Mediterranean West Pavilion Tower (`lx in [-330.0, -319.6], ly in [491.2, 499.6], Z = 0.16..11.4 m`, `E14_axis` left-center!)
    wx_c, wy_c = -324.8, 495.4
    # Ground-floor arched colonnade piers (leaving arched portals open!)
    for dx_p in (-4.4, -1.5, 1.5, 4.4):
        for dy_p in (-3.6, 3.6):
            root.box((wx_c + dx_p, wy_c + dy_p, 2.6), (1.15, 1.15, 4.9), p["ovp_ochre"])
    root.box((wx_c, wy_c, 4.65), (10.2, 8.2, 1.10), p["ovp_ochre"])
    # Upper 2F stucco pavilion body (`Z = 5.20..9.95 m`) with dark windows & terracotta hipped tile roof (`Z = 9.95..11.55 m`)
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

    # 4. Stepped European Bridge Superstructure Bays (`Z = 6.35..10.55 m`, `E14_axis` centerpiece!)
    # West Coral Turret (`lx in [-319.6, -311.5]`), Ochre Bay (`[-311.5, -305.8]`),
    # Central 3-Arch Open Gallery (`[-305.8, -293.8]` directly over camera carriageway!),
    # East Ochre Window Bay (`[-293.8, -284.5]`), East Coral Turret (`[-284.5, -277.5]`), East Ramp Gallery (`[-277.5, -256.5]`)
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

    # Central 3-Arch Open Sightseeing Gallery (`lx in [-306.2, -293.4], Z = 6.35..10.35 m`, seeing winter sky through arches!)
    ax0, ax1 = -306.2, -293.4
    acx, awx = 0.5 * (ax0 + ax1), ax1 - ax0
    # Upper entablature frieze & cornice above arches (`Z = 9.05..10.35 m`)
    root.box((acx, yc, 9.70), (awx, wy_span - 0.2, 1.30), p["ovp_cream"])
    root.box((acx, yc, 10.42), (awx + 2.2, wy_span + 0.3, 0.26), p["ovp_trim"])
    # 4 Arcade Pillars framing the 3 Open Arches + decorative wrought-iron balustrades!
    arch_xs = [ax0 + k * (awx / 3.0) for k in range(4)]
    for px_a in arch_xs:
        for side_y in (-1.0, 1.0):
            root.box((px_a, yc + side_y * 2.55, 7.70), (0.88, 0.65, 2.70), p["ovp_cream"])
    for k_a in range(3):
        cx_a = 0.5 * (arch_xs[k_a] + arch_xs[k_a + 1])
        # Arch spandrel haunches & iron railing
        for side_y in (-1.0, 1.0):
            yy = yc + side_y * 2.55
            root.box((cx_a, yy, 8.88), (3.4, 0.55, 0.36), p["ovp_ochre"])
            root.box((cx_a, yy, 6.92), (3.3, 0.06, 0.95), p["ovp_iron"])

    # Rooftop Festive Sign (`北京欢乐谷 · 欢天喜地 TOO`, `Z = 10.55..11.55 m`, `E14_axis` top of bridge!)
    # Facing South (`-Y`, toward `E14_axis`!) => `local_yaw = 0.0`!
    root.text_3d("北京欢乐谷 · 欢天喜地", (acx + 2.0, yc - 2.85, 11.05), 0.78, p["sign_gold"], local_yaw=0.0, max_width=13.5, bold=True, depth=0.08)

    # Blue 4-Lane Traffic Direction Signboard mounted on East Span (`lx = -270.8, Z = 7.45..9.65 m`, `E14_axis` right!)
    root.box((-270.8, yc - 3.05, 8.55), (5.2, 0.14, 2.25), p["sign_white"])
    root.box((-270.8, yc - 3.13, 8.55), (4.96, 0.08, 2.02), p["sign_blue"])
    root.text_3d("↑ ↑ ↑ ↱", (-270.8, yc - 3.20, 8.55), 0.95, p["sign_white"], local_yaw=0.0, max_width=4.5, bold=True, depth=0.04)


def _build_happy_valley_plaza_and_coaster(root, p) -> None:
    """Happy Valley Entrance Gate, Crimson Roller-Coaster Arch, Wonder Mountain & Stereo Plaza Sculptures (`core`)."""
    bz = PLAZA_Z  # 0.16 m

    # 1. South-West Ticket Building & Striped Theme Pavilion (`lx in [-378, -338], ly in [360, 400]`, `E14_facade` far left!)
    root.box((-352.0, 386.0, 6.2), (24.0, 22.0, 12.2), p["ovp_cream"])
    root.box((-346.0, 391.0, 8.4), (10.5, 10.5, 16.5), p["ovp_ochre"])
    for kz_s, m_st in enumerate(("fest_red", "sign_gold", "fest_cyan", "fest_red")):
        root.box((-374.0, 372.0, 2.2 + kz_s * 2.1), (18.0, 22.0, 1.8), p[m_st])

    # 2. Wide Happy Valley Entrance Gate Canopy (`欢乐谷检票门庭`, `lx in [-406, -392], ly in [402, 464]`, `E14_facade` center!)
    root.box((-399.0, 433.0, 6.2), (12.0, 60.0, 1.15), p["gate_dark"])
    for gy_p in range(405, 463, 8):
        root.cylinder((-394.5, float(gy_p), bz), (-394.5, float(gy_p), 5.7), 0.32, p["gate_dark"], 10)
    root.text_3d("北京欢乐谷 HAPPY VALLEY", (-392.8, 433.0, 7.35), 1.15, p["fest_red"], local_yaw=1.5707963, max_width=24.0, bold=True, depth=0.10)

    # 3. Craggy Golden-Ochre Wonder Mountain Sculpture (`奇观假山雕塑峰`, `(-422.0, 435.0), Z = 0..28.0 m`, dead-center of `E14_facade`!)
    mountain_spires = (
        (-422.0, 435.0, 11.5, 2.8, 28.0, "rock_gold"),
        (-420.0, 439.5, 8.5, 2.4, 21.5, "rock_dark"),
        (-424.5, 429.5, 9.2, 2.6, 22.8, "rock_gold"),
        (-417.5, 432.5, 7.5, 3.0, 16.5, "rock_dark"),
        (-426.0, 442.0, 8.0, 2.8, 18.0, "rock_gold"),
    )
    for mx, my, r_base, r_top, z_pk, rk_m in mountain_spires:
        root.cylinder((mx, my, bz), (mx, my, z_pk), r_base, p[rk_m], segments=7, r2=r_top, smooth=False)

    # 4. Soaring Crimson-Red Tubular Steel Roller-Coaster Track Arch (`红色过山车轨道`, `lx in [-452, -412], ly in [408, 456], Z = 6..32.0 m`!)
    # Sweeping 3D parabolic coaster hill curving immediately left/south of the Wonder Mountain peak in `E14_facade`!
    n_seg = 24
    prev_spine = prev_l = prev_r = None
    for i in range(n_seg + 1):
        u = i / n_seg  # 0 -> 1
        ang = (u - 0.5) * 2.35
        cx_t = -430.0 + 14.0 * math.sin(ang)
        cy_t = 423.0 + 28.0 * (u - 0.5)
        cz_t = 7.5 + 24.5 * (math.cos(ang * 0.66) ** 1.65)
        spine = (cx_t, cy_t, cz_t)
        rail_l = (cx_t + 0.55, cy_t - 0.35, cz_t + 0.55)
        rail_r = (cx_t + 0.55, cy_t + 0.35, cz_t + 0.55)
        if prev_spine is not None:
            root.cylinder(prev_spine, spine, 0.24, p["coaster_red"], 8)
            root.cylinder(prev_l, rail_l, 0.11, p["coaster_red"], 6)
            root.cylinder(prev_r, rail_r, 0.11, p["coaster_red"], 6)
            root.beam(spine, rail_l, 0.10, 0.10, p["coaster_red"])
            root.beam(spine, rail_r, 0.10, 0.10, p["coaster_red"])
        if i in (3, 7, 11, 13, 17, 21):
            root.cylinder((cx_t - 1.8, cy_t, bz), spine, 0.28, p["coaster_col"], 8)
            if cz_t > 18.0:
                root.cylinder((cx_t + 2.4, cy_t, bz), spine, 0.24, p["coaster_col"], 8)
        prev_spine, prev_l, prev_r = spine, rail_l, rail_r

    # 5. Stereo Two-Station Plaza Anchor: Festive Red-Drum Mascot Platform & 4 Tall Silver Flagpoles (`lx in [-354, -330], ly in [456, 488]`)
    # Seen in `E14_axis` left-foreground AND `E14_facade` right-midground!
    root.box((-344.0, 468.0, bz + 0.45), (14.0, 22.0, 0.90), p["fest_red"])
    # Giant festive crimson drum (`红鼓`) & colorful cartoon mascot sculptures
    root.cylinder((-342.5, 467.0, bz + 2.35), (-340.2, 467.0, bz + 2.35), 1.65, p["fest_red"], 14)
    root.cylinder((-342.6, 467.0, bz + 2.35), (-342.5, 467.0, bz + 2.35), 1.50, p["sign_gold"], 14)
    for sy_m, col_m in ((458.5, "fest_pink"), (463.0, "fest_cyan"), (472.5, "sign_gold"), (476.5, "fest_cyan")):
        root.cylinder((-341.0, sy_m, bz + 0.90), (-341.0, sy_m, bz + 2.85), 1.05, p[col_m], 10, r2=0.72)
        root.cylinder((-341.0, sy_m, bz + 2.85), (-341.0, sy_m, bz + 3.75), 0.65, p[col_m], 10, r2=0.45)

    # 4 Tall Tapered Silver Flagpoles (`lx = -333.5, ly = 456.0, 464.5, 473.0, 481.5, Z = 0.16..19.5 m`)!
    for fy_fl in (456.0, 464.5, 473.0, 481.5):
        root.cylinder((-333.5, fy_fl, bz), (-333.5, fy_fl, bz + 19.2), 0.14, p["flag_silver"], 10, r2=0.055)

    # Southern edge of OCT Grand Theatre forecourt plinth inside `core` (`ly in [493.5, 499.6]`)
    root.box((-425.0, 496.5, bz + 0.35), (86.0, 6.0, 0.70), p["ovp_trim"])

    # 6. East Side In-Tile Commercial Kiosks & Apartments (`lx in [-254, -140], ly in [320, 498]`, OSM `w173183398`, `w173183374`, `w1329825164`)
    # 1F roadside commercial pavilion with 3 `storefront.display` bays (`lx = -251.8`, solid rear wall recessed to `lx = -248.0`!)
    root.box((-242.0, 435.0, 4.2), (12.0, 42.0, 8.4), p["ovp_cream"])
    root.box((-250.0, 435.0, 6.3), (4.1, 42.0, 4.2), p["ovp_cream"])
    root.quad((-252.05, 416.0, 0.16), (-252.05, 454.0, 0.16), (-252.05, 454.0, 4.2), (-252.05, 416.0, 4.2), p["shop_glass"])
    disp_tones = (p["fest_red"], p["sign_gold"], p["sign_white"], p["fest_cyan"])
    for idx_s, sy_s in enumerate((423.0, 435.0, 447.0)):
        # `local_yaw = -pi/2` points local `+Y` East (`+X`) into the `16 m`-deep pavilion (`clear_depth = 2.60 m`)!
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
    # In-tile East Residential Slabs (`w173183398` at `ly in [462, 479]`, `w173183374` at `ly in [390, 407]`)
    for ay_c in (471.0, 398.5, 329.0):
        root.box((-192.0, ay_c, 27.0), (56.0, 17.0, 54.0), p["east_tower_dk"])


def build_oct_theatre_world(ir, world_root) -> None:
    """Single-call world-coordinate constructor for cross-boundary OCT Grand Theatre (`华侨城大剧院`, OSM `w630718939`).

    Footprint `wx in [3015, 3118], wy in [-5003, -4923]` lies ~95% in north neighbor cell `[3, -5]`
    (within the 80 m northern preview margin of `jinchan` `[3, -6]`). Invoked once by `context.py` and
    proposed for Coordinator (Agent 1) single-instance cross-cell loading without moving the building south.
    """
    p = _palette(ir)
    # 1. Sculpted Multi-Shell Metallic Silver Curved Facade (`wx in [3020, 3116], wy in [-4998, -4924], Z = 0.2..24.5 m`)
    # Three overlapping sweeping silver architectural shells + recessed dark glazed foyers (`E14_axis` left & `E14_facade` right!)
    shells = (
        (3082.0, -4964.0, 58.0, 48.0, 22.8),
        (3052.0, -4950.0, 52.0, 44.0, 24.2),
        (3104.0, -4980.0, 30.0, 32.0, 17.6),
    )
    for sx, sy, wx, wy, zt in shells:
        # Curved/faceted metallic shell with outward-tilted silver ribs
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
        # Dark glazed foyer band at base (`Z = 0.5..6.8 m`)
        world_root.box((sx + 0.50 * wx - 0.3, sy, 3.6), (0.8, 0.72 * wy, 6.2), p["oct_glass"])
        world_root.box((sx, sy - 0.50 * wy + 0.3, 3.6), (0.72 * wx, 0.8, 6.2), p["oct_glass"])
        for rz in (8.5, 13.5, 18.5):
            if rz < zt - 1.5:
                world_root.box((sx + 0.51 * wx, sy, rz), (0.35, 0.85 * wy, 0.22), p["oct_silver_dk"])
                world_root.box((sx, sy - 0.51 * wy, rz), (0.85 * wx, 0.35, 0.22), p["oct_silver_dk"])

    # 2. Higher White Stepped Stage Fly-Tower rising behind the silver shells (`Z = 22.0..33.8 m`, `E14_axis` left & `E14_facade` right!)
    world_root.box((3064.0, -4954.0, 27.8), (34.0, 30.0, 12.0), p["oct_fly_white"])
    world_root.box((3082.0, -4954.0, 31.2), (6.0, 29.6, 5.2), p["oct_silver_dk"])

    # 3. `OCT 华侨城·大剧院` Sign mounted on SE Silver Shell (`facing ESE/SSE` toward plaza & Jinchan West Rd!)
    world_root.text_3d("OCT", (3084.0, -4988.4, 15.2), 1.45, p["oct_green"], local_yaw=0.45, max_width=6.0, bold=True, depth=0.12)
    world_root.text_3d("华侨城·大剧院", (3095.5, -4983.0, 14.8), 1.55, p["oct_navy"], local_yaw=0.45, max_width=16.5, bold=True, depth=0.12)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_themed_pedestrian_overpass(root, p)
    _build_happy_valley_plaza_and_coaster(root, p)
