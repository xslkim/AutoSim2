"""BJ07 upgraded BRT1 island portals, under-bridge trolleybus catenary, overpass stairs & northern street wall (`nanyuan-brt`).

Key Visual & Topological Fixes over BJ06 (`BJ07.md` & `Ref_S16_axis`):
  1. BRT Island North & South End Openings + Platform Blue Barriers (`校正岛站两端开口，区分站台蓝栏`):
     - Calibrates the North turnstile entrance portal (`wy ~ -10543.5`) with a bridged granite landing plaza & tactile
       path directly linking to the pedestrian overpass central staircase landing (`wy ~ -10539.2`) and `Y = -10530.5`
       crosswalk, plus a calibrated South ramp gate portal (`wy ~ -10615.0`) with twin cobalt-blue safety barriers.
     - Distinguishes the station's framed cobalt-blue modular waist barrier panels, dark mullions, yellow edge band,
       and automatic glass sliding boarding doors from the roadside white round-arch guardrail.
  2. Dual-Wire Trolleybus Catenary Under-Bridge Routing (`区分无轨接触网，消除穿天桥箱梁`):
     - Fixes BJ06's `Z = 5.86 m` contact wires piercing the `Z = 5.22..5.84 m` concrete overpass girder by smoothly
       grading the paired positive/negative contact wires (`with ceramic insulators & messenger droppers`) down to
       `Z = 4.90 m` beneath the `Z = 5.22 m` bridge soffit via insulated under-bridge suspension troughs!
  3. Overpass Staircase & Northern Street-Wall Closure (`天桥楼梯与补远端街墙`):
     - Articulates the central terracotta-cheek staircase with intermediate landing railings, brushed steel handrails,
       and clear step flights; adds full fenestration to the right-foreground 2F coral building; and builds a complete
       receding 6-story residential/retail street wall on BOTH sides north of the overpass (`wy in [-10506, -10175]`)
       closing the bare under-bridge horizon in `Main`, `Ref_S16_axis`, and `Offset`!
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import CX_EAST_MAIN, OX, OY, interp_cx, w2l


def _palette(ir):
    return {
        "brt_blue": ir.mat("NYB_L_BrtBlue", "#1463ba", kind="paint", rough=0.33, metal=0.18),
        "brt_blue_dk": ir.mat("NYB_L_BrtBlueDark", "#0d4688", kind="paint", rough=0.39, metal=0.22),
        "brt_col_blue": ir.mat("NYB_L_BrtColBlue", "#2876c7", kind="metal", rough=0.35, metal=0.42),
        "brt_roof_top": ir.mat("NYB_L_BrtRoofTop", "#9aa2ab", kind="metal", rough=0.42, metal=0.55),
        "brt_roof_soffit": ir.mat("NYB_L_BrtRoofSoffit", "#d2d7dd", kind="metal", rough=0.46, metal=0.35),
        "brt_trim_gold": ir.mat("NYB_L_BrtTrimYellow", "#dca92c", kind="paint", rough=0.40),
        "brt_kiosk_dark": ir.mat("NYB_L_BrtKioskSlate", "#293543", kind="metal", rough=0.45, metal=0.38),
        "brt_glass": ir.mat("NYB_L_BrtGlass", "#678698", kind="glass", rough=0.07),
        "led_amber": ir.mat("NYB_L_BrtLedAmber", "#f2b838", kind="plain", rough=0.30, emit=0.55),
        "plat_granite": ir.mat("NYB_L_PlatGranite", "#8d8a83", kind="stone", rough=0.75),
        "plat_edge": ir.mat("NYB_L_PlatYellow", "#d6a430", kind="paint", rough=0.60),
        "cat_steel": ir.mat("NYB_L_CatenarySteel", "#737b84", kind="metal", rough=0.42, metal=0.66),
        "cat_insul": ir.mat("NYB_L_CatenaryInsulator", "#7c3b2e", kind="plain", rough=0.36),
        "cat_wire": ir.mat("NYB_L_CatenaryWire", "#25292d", kind="metal", rough=0.36, metal=0.74),
        "brg_conc": ir.mat("NYB_L_BridgeConc", "#bab5ac", kind="stone", rough=0.74),
        "brg_conc_dk": ir.mat("NYB_L_BridgeShadow", "#8f8b83", kind="stone", rough=0.78),
        "brg_stair_red": ir.mat("NYB_L_BridgeTerracotta", "#a25b45", kind="plain", rough=0.70),
        "brg_rail": ir.mat("NYB_L_BridgeRail", "#a6adb5", kind="metal", rough=0.34, metal=0.66),
        "sign_blue": ir.mat("NYB_L_SignBlue", "#1858a8", kind="paint", rough=0.34),
        "sign_cyan": ir.mat("NYB_L_SignCyan", "#3b8ed6", kind="paint", rough=0.36),
        "sign_white": ir.mat("NYB_L_SignWhite", "#f0efe9", kind="paint", rough=0.34),
        "res_coral": ir.mat("NYB_L_ResCoralRed", "#c47967", kind="plain", rough=0.74),
        "res_ivory": ir.mat("NYB_L_ResWarmIvory", "#dfd8cb", kind="plain", rough=0.72),
        "res_white": ir.mat("NYB_L_ResWhite", "#e5e1d8", kind="plain", rough=0.70),
        "res_trim": ir.mat("NYB_L_ResTrim", "#b5b0a5", kind="plain", rough=0.76),
        "res_plinth": ir.mat("NYB_L_ResPlinth", "#5a5854", kind="stone", rough=0.82),
        "res_glass": ir.mat("NYB_L_ResWinGlass", "#374b5a", kind="facade_glass", rough=0.10),
        "shop_frame": ir.mat("NYB_L_ShopFrame", "#272b30", kind="metal", rough=0.40, metal=0.42),
        "shop_glass": ir.mat("NYB_L_ShopGlass", "#4c6675", kind="glass", rough=0.08),
        "shop_wall": ir.mat("NYB_L_ShopRearWall", "#3b3631", kind="plain", rough=0.80),
        "shop_light": ir.mat("NYB_L_ShopLight", "#f2dfc0", kind="plain", rough=0.40, emit=0.52),
        "shop_shelf": ir.mat("NYB_L_ShopShelf", "#c9bea9", kind="plain", rough=0.65),
        "shop_red": ir.mat("NYB_L_ShopSignRed", "#a82e26", kind="paint", rough=0.46),
        "shop_ochre": ir.mat("NYB_L_ShopToneOchre", "#d89b32", kind="paint", rough=0.48),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-5999.5, min(wx0, wx1)) - OX
    xb = min(-5000.5, max(wx0, wx1)) - OX
    ya = max(-10999.6, min(wy0, wy1)) - OY
    yb = min(-10000.5, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_v_w(scope, wx0: float, wy0: float, wx1: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    x0, y0 = w2l(wx0, wy0)
    x1, y1 = w2l(wx1, wy1)
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_brt_island_station(root, p):
    """Build Heyi Nongchang BRT1 island station with calibrated North/South openings & distinct cobalt-blue barriers."""
    st_wx, st_wy = -5175.4, -10577.0
    st = root.child((*w2l(st_wx, st_wy), 0.0), 0.0385)

    # Island platform deck: width 5.6 m (x in [-2.8, +2.8]), length 68.0 m (y in [-34.0, +34.0]), Z = 0.0..0.36 m
    st.box((0.0, 0.0, 0.18), (5.60, 68.0, 0.36), p["plat_granite"])
    for side in (-1.0, 1.0):
        st.box((side * 2.71, 0.0, 0.364), (0.18, 67.6, 0.010), p["plat_edge"])
    st.box((0.0, 0.0, 0.364), (0.28, 66.0, 0.008), p["plat_edge"])

    # Calibrated South Opening Ramp (`y in [-39.2, -34.0]`) with blue end-gate cheeks & central 2.2 m access opening!
    st.prism([(-2.3, -39.2), (2.3, -39.2), (2.7, -34.0), (-2.7, -34.0)], 0.0, 0.22, p["plat_granite"])
    for side in (-1.0, 1.0):
        st.box((side * 1.85, -34.1, 0.88), (1.70, 0.16, 1.04), p["brt_blue"])
        st.box((side * 2.38, -36.5, 0.68), (0.10, 4.80, 0.92), p["brt_blue_dk"])
        st.cylinder((side * 1.02, -34.1, 0.36), (side * 1.02, -34.1, 1.48), 0.06, p["brt_col_blue"], segments=8)

    # Calibrated North Opening Apron & Pedestrian Transfer Landing (`y in [+34.0, +46.5]`), bridging directly east
    # to the pedestrian overpass central staircase bottom (`wx in [-5172.8, -5169.8], wy = -10539.5`) & `Y=-10530.5` crosswalk!
    st.box((1.35, 38.2, 0.11), (8.30, 8.6, 0.22), p["plat_granite"])
    st.box((0.0, 35.2, 0.18), (5.40, 2.6, 0.36), p["plat_granite"])
    st.box((1.20, 44.5, 0.06), (6.20, 4.2, 0.12), p["plat_granite"])  # Dropped ramp to Y=-10530.5 crosswalk!
    st.box((1.35, 38.2, 0.224), (0.32, 8.2, 0.008), p["plat_edge"])

    # East & West Cobalt-Blue Platform Screen Boarding Barriers (`区分站台蓝栏` vs white roadside arch fence!)
    for side in (-1.0, 1.0):
        xw = side * 2.58
        # Continuous dark-slate plinth kickboard along base of blue screen wall
        st.box((xw, -4.6, 0.44), (0.18, 45.6, 0.16), p["brt_kiosk_dark"])
        for bay_i in range(11):
            yb0 = -27.2 + bay_i * 4.10
            yb1 = yb0 + 4.02
            ym = 0.5 * (yb0 + yb1)
            if bay_i % 2 == 0:
                # Framed cobalt-blue solid waist barrier (`Z = 0.50..1.58 m`) with dark trim cap & yellow accent band
                st.box((xw, ym, 1.04), (0.16, 3.88, 1.08), p["brt_blue"])
                st.box((xw + side * 0.025, ym - 0.96, 1.04), (0.14, 1.66, 0.86), p["brt_blue_dk"])
                st.box((xw + side * 0.025, ym + 0.96, 1.04), (0.14, 1.66, 0.86), p["brt_blue_dk"])
                st.box((xw, ym, 1.60), (0.20, 3.92, 0.07), p["brt_kiosk_dark"])
                st.box((xw + side * 0.03, ym, 0.58), (0.14, 3.82, 0.06), p["brt_trim_gold"])
            else:
                # Automatic glass sliding BRT boarding gate (`Z = 0.36..2.22 m`) with blue header & amber LED indicator
                st.box((xw, yb0 + 0.22, 1.30), (0.17, 0.38, 1.88), p["brt_blue"])
                st.box((xw, yb1 - 0.22, 1.30), (0.17, 0.38, 1.88), p["brt_blue"])
                st.box((xw, ym, 2.15), (0.20, 3.94, 0.22), p["brt_blue_dk"])
                st.box((xw + side * 0.08, ym, 2.15), (0.05, 1.45, 0.08), p["led_amber"])
                st.box((xw, ym - 0.80, 1.22), (0.05, 1.50, 1.68), p["brt_glass"])
                st.box((xw, ym + 0.80, 1.22), (0.05, 1.50, 1.68), p["brt_glass"])
                st.box((xw, ym, 1.22), (0.07, 0.08, 1.68), p["brt_kiosk_dark"])

    # Twin-Row Blue Steel Canopy Columns rising above the flat cantilevered roof as finials
    for cy in (-25.5, -17.0, -8.5, 0.0, 8.5, 17.0):
        for side in (-1.0, 1.0):
            st.cylinder((side * 1.92, cy, 0.36), (side * 1.92, cy, 4.92), 0.14, p["brt_col_blue"], segments=12)
        st.box((0.0, cy, 4.16), (6.60, 0.24, 0.22), p["brt_kiosk_dark"])

    # Flat Cantilevered Silver-Grey BRT Canopy Roof with warm-yellow fascia trim
    st.box((0.0, -4.95, 4.35), (7.45, 47.1, 0.14), p["brt_roof_soffit"])
    st.box((0.0, -4.95, 4.45), (7.55, 47.3, 0.08), p["brt_roof_top"])
    for side in (-1.0, 1.0):
        st.box((side * 3.68, -4.95, 4.36), (0.10, 47.1, 0.16), p["brt_trim_gold"])
        st.box((side * 2.25, -4.95, 4.02), (0.08, 46.5, 0.12), p["brt_trim_gold"])

    # North-End Ticket Kiosk, Turnstile Channels & Open Blue Entrance Portal Frame (`y in [+19.2, +34.2]`)
    st.box((-0.65, 23.6, 1.82), (3.85, 7.40, 2.92), p["brt_kiosk_dark"])
    st.box((0.0, 24.4, 3.36), (5.55, 9.50, 0.18), p["brt_roof_top"])
    st.box((1.30, 23.6, 1.65), (0.08, 6.60, 2.35), p["brt_glass"])
    # 3 stainless fare turnstile waist cabinets inside the north entrance throat (`y = +31.8`)
    for tx_g in (-1.10, 0.10, 1.30):
        st.box((tx_g, 31.8, 0.84), (0.24, 1.35, 0.96), p["brg_rail"])
    for side in (-1.0, 1.0):
        st.box((side * 2.45, 33.4, 2.10), (0.26, 0.30, 3.48), p["brt_col_blue"])
        st.box((side * 2.45, 30.2, 0.88), (0.12, 5.80, 1.04), p["brt_blue"])
    st.box((0.0, 33.4, 3.74), (5.16, 0.30, 0.28), p["brt_col_blue"])
    st.text_3d("和义农场站 BRT1", (0.0, 33.58, 3.74), 0.24, p["sign_white"], local_yaw=0.0, max_width=4.4, bold=True, depth=0.03)
    st.text_3d("和义农场站 BRT1", (2.52, 16.5, 3.92), 0.34, p["sign_white"], local_yaw=math.pi * 0.5, max_width=4.6, depth=0.04)


def _build_trolleybus_catenary(root, p):
    """Build dual-wire trolleybus overhead contact catenary gliding CLEANLY BENEATH the Z=5.22 m overpass soffit!"""
    # Masts along median (`wy` avoids the bridge girder at `-10521.0 +/- 2.0`)
    mast_ys = (-10648.0, -10610.0, -10572.0, -10536.5, -10505.5, -10468.0, -10425.0)
    for wy in mast_ys:
        em_cx = interp_cx(CX_EAST_MAIN, wy)
        mx, my = w2l(em_cx - 6.05, wy)
        near_bridge = abs(wy - (-10521.0)) < 20.0
        z_arm = 5.42 if near_bridge else 6.18
        z_wire = 5.06 if near_bridge else 5.56
        root.cylinder((mx, my, 0.0), (mx, my, z_arm + 1.35), 0.13, p["cat_steel"], segments=10, r2=0.085)
        root.beam((mx - 5.2, my, z_arm), (mx + 6.8, my, z_arm), 0.075, 0.09, p["cat_steel"])
        root.beam((mx, my, z_arm + 0.92), (mx + 5.6, my, z_arm + 0.03), 0.035, 0.035, p["cat_steel"])
        root.beam((mx, my, z_arm + 0.92), (mx - 4.4, my, z_arm + 0.03), 0.035, 0.035, p["cat_steel"])
        # Insulated horizontal spreader bar & brown ceramic insulators for paired (+/-) contact wires!
        for tr_dx in (2.85, -3.65):
            root.beam((mx + tr_dx - 0.45, my, z_wire + 0.16), (mx + tr_dx + 0.45, my, z_wire + 0.16), 0.032, 0.032, p["cat_insul"])
            root.cylinder((mx + tr_dx, my, z_wire + 0.16), (mx + tr_dx, my, z_arm), 0.020, p["cat_steel"], segments=6)
            for pair_dx in (-0.30, 0.30):
                root.cylinder((mx + tr_dx + pair_dx, my, z_wire), (mx + tr_dx + pair_dx, my, z_wire + 0.17), 0.028, p["cat_insul"], segments=6)

    # Under-bridge soffit insulated contact-wire suspension brackets (`wy = -10522.7` & `-10519.3`, `Z_wire = 4.90 m < 5.22 m`!)
    for wy_ub in (-10522.7, -10519.3):
        em_cx = interp_cx(CX_EAST_MAIN, wy_ub)
        mx_u, my_u = w2l(em_cx - 6.05, wy_ub)
        for tr_dx in (2.85, -3.65):
            root.box((mx_u + tr_dx, my_u, 5.14), (1.05, 0.18, 0.16), p["cat_steel"])
            for pair_dx in (-0.30, 0.30):
                root.cylinder((mx_u + tr_dx + pair_dx, my_u, 4.90), (mx_u + tr_dx + pair_dx, my_u, 5.10), 0.032, p["cat_insul"], segments=6)

    # Continuous piecewise-graded wire profile (`Z = 5.56 -> 5.06 -> 4.90 -> 4.90 -> 5.06 -> 5.56`) — ZERO girder clipping!
    wire_profile = (
        (-10648.0, 5.56),
        (-10610.0, 5.56),
        (-10572.0, 5.56),
        (-10536.5, 5.06),
        (-10522.7, 4.90),
        (-10519.3, 4.90),
        (-10505.5, 5.06),
        (-10468.0, 5.56),
        (-10425.0, 5.56),
    )
    for tr_dx in (2.85, -3.65):
        pts_3d = []
        for wy_w, zw in wire_profile:
            mx_w, my_w = w2l(interp_cx(CX_EAST_MAIN, wy_w) - 6.05, wy_w)
            pts_3d.append((mx_w + tr_dx, my_w, zw))
        for (x0, y0, z0), (x1, y1, z1) in zip(pts_3d, pts_3d[1:]):
            for pair_dx in (-0.30, 0.30):
                root.cylinder((x0 + pair_dx, y0, z0), (x1 + pair_dx, y1, z1), 0.014, p["cat_wire"], segments=5, caps=False)
            # Upper messenger wire (`承力索`) outside the under-bridge trough span
            if z0 > 5.0 and z1 > 5.0:
                root.cylinder((x0, y0, z0 + 0.44), (x1, y1, z1 + 0.44), 0.010, p["cat_steel"], segments=5, caps=False)


def _build_pedestrian_overpass(root, p):
    """Build cross-street pedestrian overpass (`Y ~ -10521 m`), detailed terracotta median staircase & 5-lane blue sign."""
    wy_brg = -10521.0
    wx_west, wx_east = -5211.0, -5143.5
    # Box girder with shadow reveal & expansion joints (`soffit Z = 5.22 m`, clear above Z = 4.90 m trolleybus wires!)
    _box_w(root, wx_west, wx_east, wy_brg - 1.85, wy_brg + 1.85, 5.22, 5.84, p["brg_conc"])
    _box_w(root, wx_west, wx_east, wy_brg - 1.65, wy_brg + 1.65, 5.18, 5.23, p["brg_conc_dk"])
    _box_w(root, wx_west, wx_east, wy_brg - 1.92, wy_brg - 1.74, 5.84, 6.24, p["brg_conc"])
    _box_w(root, wx_west, wx_east, wy_brg + 1.74, wy_brg + 1.92, 5.84, 6.24, p["brg_conc"])
    x0_l, y_s = w2l(wx_west, wy_brg - 1.83)
    x1_l, _ = w2l(wx_east, wy_brg - 1.83)
    _, y_n = w2l(wx_west, wy_brg + 1.83)
    for yr in (y_s, y_n):
        root.beam((x0_l, yr, 6.95), (x1_l, yr, 6.95), 0.06, 0.06, p["brg_rail"])
        root.beam((x0_l, yr, 6.56), (x1_l, yr, 6.56), 0.04, 0.04, p["brg_rail"])
        for kp in range(28):
            xp = x0_l + kp * ((x1_l - x0_l) / 27.0)
            root.cylinder((xp, yr, 6.22), (xp, yr, 6.95), 0.025, p["brg_rail"], segments=6)

    for wx_pier in (-5208.5, -5198.2, -5182.8, -5171.2, -5156.9, -5145.0):
        px, py = w2l(wx_pier, wy_brg)
        root.cylinder((px, py, 0.0), (px, py, 5.20), 0.48, p["brg_conc"], segments=14)
        root.box((px, py, 5.02), (1.40, 3.15, 0.40), p["brg_conc_dk"])

    # Detailed Central Median Staircase (`天桥楼梯`: terracotta-red cheek plates, intermediate landing & steel handrails!)
    sx0, sx1 = -5172.8, -5169.8
    sy_top, sy_mid, sy_bot = -10522.8, -10530.8, -10539.2
    _box_w(root, sx0, sx1, sy_mid - 1.25, sy_mid + 1.25, 2.65, 2.98, p["brg_conc"])
    _box_w(root, sx0 - 0.08, sx1 + 0.08, sy_mid - 1.28, sy_mid + 1.28, 2.98, 3.42, p["brg_stair_red"])
    pmx, pmy = w2l(0.5 * (sx0 + sx1), sy_mid)
    root.cylinder((pmx, pmy, 0.0), (pmx, pmy, 2.68), 0.34, p["brg_conc"], segments=12)
    for flight_y0, flight_y1, fz0, fz1 in ((sy_bot, sy_mid - 1.1, 0.22, 2.98), (sy_mid + 1.1, sy_top, 2.98, 5.84)):
        n_st = 12
        for si in range(n_st):
            t0, t1 = si / n_st, (si + 1) / n_st
            ya = flight_y0 + t0 * (flight_y1 - flight_y0)
            yb = flight_y0 + t1 * (flight_y1 - flight_y0)
            za = fz0 + t0 * (fz1 - fz0)
            zb = fz0 + t1 * (fz1 - fz0)
            _box_w(root, sx0 + 0.20, sx1 - 0.20, ya, yb + 0.06, za - 0.24, zb, p["brg_conc"])
        for x_cheek in (sx0 + 0.09, sx1 - 0.09):
            cx_l, cy0_l = w2l(x_cheek, flight_y0)
            _, cy1_l = w2l(x_cheek, flight_y1)
            root.beam((cx_l, cy0_l, fz0 + 0.36), (cx_l, cy1_l, fz1 + 0.36), 0.18, 0.86, p["brg_stair_red"])
            root.beam((cx_l, cy0_l, fz0 + 1.02), (cx_l, cy1_l, fz1 + 1.02), 0.055, 0.055, p["brg_rail"])
            for kp_s in range(1, 5):
                u = kp_s / 5.0
                py_s = cy0_l + u * (cy1_l - cy0_l)
                pz_s = fz0 + u * (fz1 - fz0)
                root.cylinder((cx_l, py_s, pz_s + 0.68), (cx_l, py_s, pz_s + 1.02), 0.022, p["brg_rail"], segments=6)

    # East-Side Sloped Concrete Pedestrian Overpass Ramp + West-Side Staircase Descent
    rx_l, ry_top = w2l(-5145.0, -10522.8)
    _, ry_bot = w2l(-5143.2, -10563.0)
    root.beam((rx_l, ry_bot, 0.45), (rx_l, ry_top, 5.58), 2.55, 0.56, p["brg_conc"])
    for side_r in (-1.18, 1.18):
        root.beam((rx_l + side_r, ry_bot, 1.18), (rx_l + side_r, ry_top, 6.32), 0.06, 0.06, p["brg_rail"])
    for ky_p in (-10550.0, -10536.5):
        rpx, rpy = w2l(-5144.1, ky_p)
        rz_top = 0.45 + ((-10563.0 - ky_p) / (-10563.0 - (-10522.8))) * 5.13
        root.cylinder((rpx, rpy, 0.15), (rpx, rpy, max(0.6, rz_top - 0.25)), 0.30, p["brg_conc"], segments=10)
    wx_st, wy_st0 = w2l(-5209.6, -10542.0)
    _, wy_st1 = w2l(-5209.6, -10522.8)
    root.beam((wx_st, wy_st0, 0.40), (wx_st, wy_st1, 5.62), 2.20, 0.62, p["brg_stair_red"])
    root.beam((wx_st + 1.02, wy_st0, 1.08), (wx_st + 1.02, wy_st1, 6.28), 0.05, 0.05, p["brg_rail"])

    # 5-Lane Blue Overhead Directional Signboard mounted on bridge south face (`S16_axis` center sky!)
    sb_wx, sb_wy = -5160.8, wy_brg - 1.98
    _box_w(root, sb_wx - 2.45, sb_wx + 2.45, sb_wy - 0.08, sb_wy, 5.55, 7.65, p["sign_blue"])
    _box_w(root, sb_wx - 2.50, sb_wx + 2.50, sb_wy - 0.04, sb_wy + 0.06, 5.50, 7.70, p["brg_rail"])
    sx_l, sy_l = w2l(sb_wx, sb_wy - 0.10)
    root.text_3d("↑ ↑ ↑ ↑ ↱", (sx_l, sy_l, 6.55), 0.86, p["sign_white"], local_yaw=0.0, max_width=4.4, bold=True, depth=0.04)

    dx_l, dy_l = w2l(-5155.8, -10564.2)
    root.cylinder((dx_l, dy_l, 0.15), (dx_l, dy_l, 3.85), 0.065, p["brg_rail"], segments=8)
    root.box((dx_l, dy_l - 0.06, 3.10), (1.28, 0.06, 1.65), p["sign_cyan"])
    root.text_3d("辅路 ↱", (dx_l, dy_l - 0.10, 3.15), 0.36, p["sign_white"], local_yaw=0.0, max_width=1.1, bold=True, depth=0.03)


def _build_residential_slab(root, p, wx0: float, wx1: float, wy0: float, wy1: float, n_floors: int = 6, with_shops: bool = False, shop_base: int = 0, body_key: str = "res_white", podium_shop: bool = False):
    """Build 1990s Beijing 6-story coral-red gable & white/ivory enclosed-balcony residential apartment block."""
    z_ground = 3.60 if (with_shops or podium_shop) else 0.45
    fh = 2.90
    z_top = z_ground + n_floors * fh
    face_east = wx1 < -5185.0

    _box_w(root, wx0, wx1, wy0, wy1, 0.0, 0.45, p["res_plinth"])
    if with_shops:
        _box_w(root, wx0 + 2.95, wx1, wy0, wy1, 0.45, z_ground, p["shop_wall"])
        _box_w(root, wx0, wx0 + 2.95, wy0, wy1, z_ground - 0.22, z_ground, p["res_plinth"])
        _quad_v_w(root, wx0 + 0.32, wy1 - 0.6, wx0 + 0.32, wy0 + 0.6, 0.18, z_ground - 0.24, p["shop_glass"])
        span_y = (wy1 - wy0 - 1.6) / 3.0
        tones = (p["shop_red"], p["shop_ochre"], p["brt_blue"], p["res_white"])
        for s_i in range(3):
            by_c = wy0 + 0.8 + (s_i + 0.5) * span_y
            bx_l, by_l = w2l(wx0 + 0.52, by_c)
            storefront_display(
                root.child((bx_l, by_l, 0.16), -math.pi * 0.5),
                min(3.2, span_y - 0.5),
                shop_base + s_i,
                p["shop_frame"],
                p["shop_light"],
                p["shop_shelf"],
                tones,
                clear_depth=2.15,
            )
            _box_w(root, wx0 - 0.08, wx0 + 0.35, by_c - 0.48 * span_y, by_c + 0.48 * span_y, z_ground - 0.72, z_ground - 0.05, p["shop_red"] if s_i % 2 == 0 else p["shop_frame"])
    elif podium_shop:
        _box_w(root, wx0 + 0.25, wx1 - 0.25, wy0 + 0.25, wy1 - 0.25, 0.45, z_ground, p["shop_wall"])
        if face_east:
            _box_w(root, wx1 - 0.32, wx1 + 0.10, wy0, wy1, z_ground - 0.78, z_ground - 0.04, p["shop_red"])
            _quad_v_w(root, wx1 - 0.18, wy0 + 0.8, wx1 - 0.18, wy1 - 0.8, 0.45, z_ground - 0.80, p["shop_glass"])
        else:
            _box_w(root, wx0 - 0.10, wx0 + 0.32, wy0, wy1, z_ground - 0.78, z_ground - 0.04, p["brt_blue_dk"])
            _quad_v_w(root, wx0 + 0.18, wy1 - 0.8, wx0 + 0.18, wy0 + 0.8, 0.45, z_ground - 0.80, p["shop_glass"])
            _quad_v_w(root, wx0 + 0.8, wy0 + 0.18, wx1 - 0.8, wy0 + 0.18, 0.45, z_ground - 0.80, p["shop_glass"])

    _box_w(root, wx0 + 0.15, wx1 - 0.15, wy0 + 0.12, wy1 - 0.12, z_ground, z_top, p[body_key])
    if face_east:
        _box_w(root, wx1 - 3.4, wx1, wy0, wy1, z_ground, z_top + 0.35, p["res_coral"])
    else:
        _box_w(root, wx0, wx0 + 3.4, wy0, wy1, z_ground, z_top + 0.35, p["res_coral"])
    ym = 0.5 * (wy0 + wy1)
    gx = wx1 + 0.20 if face_east else wx0 - 0.20
    _box_w(root, gx - 0.12, gx + 0.12, ym - 1.4, ym + 1.4, z_ground, z_top + 0.15, p["res_white"])
    _box_w(root, wx0 - 0.18, wx1 + 0.18, wy0 - 0.18, wy1 + 0.18, z_top, z_top + 0.32, p["res_trim"])

    n_cols = max(3, int((wx1 - wx0 - 3.0) / 4.0))
    dx_c = (wx1 - wx0 - 3.2) / n_cols
    for fi in range(n_floors):
        fz0 = z_ground + fi * fh
        _box_w(root, wx0 - 0.06, wx1 + 0.06, wy0 - 0.08, wy1 + 0.08, fz0 + fh - 0.20, fz0 + fh, p["res_trim"])
        for wy_w in (wy0 + 2.4, ym, wy1 - 2.4):
            if wy0 + 1.1 < wy_w < wy1 - 1.1:
                if face_east:
                    _quad_v_w(root, wx1 + 0.28, wy_w - 0.85, wx1 + 0.28, wy_w + 0.85, fz0 + 0.85, fz0 + 2.25, p["res_glass"])
                else:
                    _quad_v_w(root, wx0 - 0.28, wy_w + 0.85, wx0 - 0.28, wy_w - 0.85, fz0 + 0.85, fz0 + 2.25, p["res_glass"])
        for ci in range(n_cols):
            cx_w = wx0 + 1.8 + (ci + 0.5) * dx_c
            _box_w(root, cx_w - 1.35, cx_w + 1.35, wy0 - 0.40, wy0, fz0 + 0.10, fz0 + 1.05, p["res_white"])
            _quad_v_w(root, cx_w - 1.25, wy0 - 0.42, cx_w + 1.25, wy0 - 0.42, fz0 + 1.05, fz0 + 2.45, p["res_glass"])
            _quad_v_w(root, cx_w + 1.25, wy1 + 0.16, cx_w - 1.25, wy1 + 0.16, fz0 + 0.95, fz0 + 2.35, p["res_glass"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_brt_island_station(root, p)
    _build_trolleybus_catenary(root, p)
    _build_pedestrian_overpass(root, p)

    # 1. Foreground & Midground East-Side Heyi Dongli Residential & Retail Blocks (`S16_axis` right!)
    _build_residential_slab(root, p, -5139.8, -5120.5, -10587.8, -10572.4, n_floors=2, with_shops=True, shop_base=1)
    # Foreground right 2-story coral building behind overpass ramp — upgraded with ground-floor shop podium & full south windows!
    _build_residential_slab(root, p, -5144.5, -5125.3, -10549.8, -10533.4, n_floors=2, with_shops=False, podium_shop=True)
    _build_residential_slab(root, p, -5137.5, -5095.0, -10570.5, -10554.8, n_floors=6, with_shops=False)
    _build_residential_slab(root, p, -5118.5, -5048.5, -10533.6, -10519.0, n_floors=6, with_shops=False)
    _build_residential_slab(root, p, -5116.0, -5047.5, -10603.0, -10588.3, n_floors=6, with_shops=False)
    _build_residential_slab(root, p, -5115.0, -5038.0, -10637.2, -10622.5, n_floors=6, with_shops=False)

    # 2. Complete Far-End Northern Street Wall on BOTH East & West of Nanyuan Rd (`补远端街墙`, `wy in [-10506, -10185]`)!
    #    Eliminates the empty under-bridge horizon gap in `Ref_S16_axis`, `Main`, and `Offset`!
    east_north_blocks = (
        (-5148.5, -5104.0, -10506.0, -10496.5, 3, "res_ivory", True),
        (-5151.0, -5106.0, -10482.0, -10465.0, 6, "res_white", False),
        (-5154.5, -5108.0, -10446.0, -10429.0, 6, "res_ivory", True),
        (-5157.5, -5110.0, -10408.0, -10391.0, 6, "res_white", False),
        (-5161.0, -5114.0, -10346.0, -10328.0, 7, "res_ivory", True),
        (-5165.0, -5118.0, -10296.0, -10278.0, 7, "res_white", False),
        (-5169.0, -5120.0, -10242.0, -10224.0, 8, "res_ivory", False),
    )
    for bx0, bx1, by0, by1, nfl, bkey, pshop in east_north_blocks:
        _build_residential_slab(root, p, bx0, bx1, by0, by1, n_floors=nfl, body_key=bkey, podium_shop=pshop)

    west_north_blocks = (
        (-5264.0, -5214.0, -10592.0, -10575.0, 6, "res_white", False),
        (-5266.0, -5216.0, -10548.0, -10531.0, 6, "res_ivory", True),
        (-5268.0, -5215.5, -10510.0, -10497.5, 3, "res_white", True),
        (-5270.0, -5217.5, -10480.0, -10463.0, 6, "res_ivory", False),
        (-5273.0, -5220.0, -10442.0, -10425.0, 6, "res_white", True),
        (-5276.0, -5223.0, -10402.0, -10385.0, 6, "res_ivory", False),
        (-5280.0, -5226.0, -10344.0, -10326.0, 7, "res_white", True),
        (-5284.0, -5229.0, -10292.0, -10274.0, 7, "res_ivory", False),
        (-5288.0, -5232.0, -10236.0, -10218.0, 8, "res_white", False),
    )
    for bx0, bx1, by0, by1, nfl, bkey, pshop in west_north_blocks:
        _build_residential_slab(root, p, bx0, bx1, by0, by1, n_floors=nfl, body_key=bkey, podium_shop=pshop)

    # 3. South Heyi neighborhood blocks inside [-6, -11] (north of Y = -11000.0)
    _build_residential_slab(root, p, -5114.5, -5071.0, -10984.5, -10924.0, n_floors=4, podium_shop=True)
    _build_residential_slab(root, p, -5255.0, -5202.0, -10975.0, -10956.0, n_floors=6)
