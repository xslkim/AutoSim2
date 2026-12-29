"""BJ09 F01 `nanyuan-brt` landmarks — Authentic BRT1 canopy tie-rods, bullnoses, grounded catenary & varied Heyi street wall.

Key BJ09 Visual Revisions (`docs/parallel/BJ09.md`, checked against `S16_axis`, `BD_004 F01-BR-F/R` & `BD_005 F06-JJ-R`):
  1. BRT1 Heyi Farm Island Station (`站棚、岛头`):
       - Replaces the bright gold outer roof trim with authentic silver-grey steel fascia (`S16_axis` & `F01-BR-R`),
         extends the cobalt-blue steel structural columns `0.58 m` above the canopy slab with diagonal steel suspension
         tie-rods supporting the cantilevered eaves, adds recessed soffit lighting strips, passenger waiting benches,
         illuminated route map lightboxes, and yellow/black hazard chevron plates on both north & south island heads.
  2. Trolleybus Overhead Catenary (`接触网`):
       - Adds grounded concrete/steel flange pedestals (`Z = -0.04 .. 0.20 m`) to every central T-mast, dual suspension
         cross-spans, under-bridge insulated hanger brackets (`Z = 4.90 m` below `Z = 5.22 m` overpass beam), and aligns
         the `Y = -10001.0` contact wire geometry seamlessly with `F06 nanyuan-north`.
  3. Varied Street Wall & Everyday Neighborhood Details (`增强站台至远端的街墙和树列变化`):
       - Breaks up uniform coral slabs with authentic Heyi Dongli / Xili architectural variety (recessed glazed balconies,
         AC condenser units on brackets, `中国邮政` / pharmacy / convenience / grocery shop fascias, low 2–4F commercial
         pavilions, and brick-pier green courtyard walls near `Y in [-10110, -10006]` transitioning naturally into F06!).
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import CX_EAST_MAIN, CX_EAST_SERVICE, CX_WEST_MAIN, CX_WEST_SERVICE, OX, OY, interp_cx, w2l


def _palette(ir):
    return {
        "brt_blue": ir.mat("NYB_L_BrtBlue", "#1463ba", kind="paint", rough=0.33, metal=0.18),
        "brt_blue_dk": ir.mat("NYB_L_BrtBlueDark", "#0d4688", kind="paint", rough=0.39, metal=0.22),
        "brt_col_blue": ir.mat("NYB_L_BrtColBlue", "#2573c4", kind="metal", rough=0.34, metal=0.45),
        "brt_roof_top": ir.mat("NYB_L_BrtRoofTop", "#929ba5", kind="metal", rough=0.40, metal=0.56),
        "brt_roof_fascia": ir.mat("NYB_L_BrtRoofFascia", "#5c6570", kind="metal", rough=0.42, metal=0.52),
        "brt_roof_soffit": ir.mat("NYB_L_BrtRoofSoffit", "#dce1e7", kind="metal", rough=0.44, metal=0.32),
        "brt_trim_gold": ir.mat("NYB_L_BrtTrimYellow", "#dca92c", kind="paint", rough=0.40),
        "brt_kiosk_dark": ir.mat("NYB_L_BrtKioskSlate", "#293543", kind="metal", rough=0.45, metal=0.38),
        "brt_glass": ir.mat("NYB_L_BrtGlass", "#678698", kind="glass", rough=0.07),
        "led_amber": ir.mat("NYB_L_BrtLedAmber", "#f2b838", kind="plain", rough=0.30, emit=0.55),
        "lightbox_white": ir.mat("NYB_L_LightboxEmit", "#eef3f7", kind="plain", rough=0.32, emit=0.45),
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
        "post_green": ir.mat("NYB_L_ChinaPostGreen", "#1c6e3d", kind="paint", rough=0.40),
        "hoard_green": ir.mat("NYB_L_ParkHoardGreen", "#265e40", kind="paint", rough=0.58),
        "res_coral": ir.mat("NYB_L_ResCoralRed", "#c47967", kind="plain", rough=0.74),
        "res_sand": ir.mat("NYB_L_ResWarmSand", "#cfc2ae", kind="plain", rough=0.73),
        "res_ivory": ir.mat("NYB_L_ResWarmIvory", "#dfd8cb", kind="plain", rough=0.72),
        "res_white": ir.mat("NYB_L_ResWhite", "#e5e1d8", kind="plain", rough=0.70),
        "res_grey": ir.mat("NYB_L_ResCoolGrey", "#c6c8c6", kind="plain", rough=0.72),
        "res_trim": ir.mat("NYB_L_ResTrim", "#b5b0a5", kind="plain", rough=0.76),
        "res_plinth": ir.mat("NYB_L_ResPlinth", "#5a5854", kind="stone", rough=0.82),
        "res_glass": ir.mat("NYB_L_ResWinGlass", "#374b5a", kind="facade_glass", rough=0.10),
        "ac_unit": ir.mat("NYB_L_AcUnit", "#d4d2cb", kind="metal", rough=0.52, metal=0.20),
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
    st_wx, st_wy = -5175.4, -10577.0
    st = root.child((*w2l(st_wx, st_wy), 0.0), 0.0385)

    # Raised granite island platform + yellow tactile safety edge lines
    st.box((0.0, 0.0, 0.18), (5.60, 68.0, 0.36), p["plat_granite"])
    for side in (-1.0, 1.0):
        st.box((side * 2.71, 0.0, 0.364), (0.18, 67.6, 0.010), p["plat_edge"])
    st.box((0.0, 0.0, 0.364), (0.28, 66.0, 0.008), p["plat_edge"])

    # South bullnose island head (`岛头`, tapered granite curb + yellow/dark reflective warning sign + keep-right blue sign!)
    st.prism([(-1.75, -40.6), (1.75, -40.6), (2.75, -34.0), (-2.75, -34.0)], 0.0, 0.24, p["plat_granite"])
    st.box((0.0, -40.65, 0.56), (1.45, 0.12, 0.58), p["brt_trim_gold"])
    st.box((0.0, -40.72, 0.56), (0.95, 0.04, 0.22), p["brt_kiosk_dark"])
    st.cylinder((0.0, -39.6, 0.24), (0.0, -39.6, 2.35), 0.045, p["brg_rail"], segments=8)
    st.box((0.0, -39.68, 2.02), (0.58, 0.06, 0.72), p["sign_blue"])
    for side in (-1.0, 1.0):
        st.box((side * 1.85, -34.1, 0.88), (1.70, 0.16, 1.04), p["brt_blue"])
        st.box((side * 2.38, -36.5, 0.68), (0.10, 4.80, 0.92), p["brt_blue_dk"])
        st.cylinder((side * 1.02, -34.1, 0.36), (side * 1.02, -34.1, 1.48), 0.06, p["brt_col_blue"], segments=8)

    # North island landing connecting station north portal (`y=+33.4`) to pedestrian overpass central stair (`y=+38..46`)
    st.box((1.35, 38.2, 0.11), (8.30, 8.6, 0.22), p["plat_granite"])
    st.box((0.0, 35.2, 0.18), (5.40, 2.6, 0.36), p["plat_granite"])
    st.box((1.20, 44.5, 0.06), (6.20, 4.2, 0.12), p["plat_granite"])
    st.box((1.35, 38.2, 0.224), (0.32, 8.2, 0.008), p["plat_edge"])

    # Cobalt-blue waist panels & automatic glass sliding screen doors (`S16_axis` & `F01-BR-R`!)
    for side in (-1.0, 1.0):
        xw = side * 2.58
        st.box((xw, -4.6, 0.44), (0.18, 45.6, 0.16), p["brt_kiosk_dark"])
        for bay_i in range(11):
            yb0 = -27.2 + bay_i * 4.10
            yb1 = yb0 + 4.02
            ym = 0.5 * (yb0 + yb1)
            if bay_i % 2 == 0:
                st.box((xw, ym, 1.04), (0.16, 3.88, 1.08), p["brt_blue"])
                st.box((xw + side * 0.025, ym - 0.96, 1.04), (0.14, 1.66, 0.86), p["brt_blue_dk"])
                st.box((xw + side * 0.025, ym + 0.96, 1.04), (0.14, 1.66, 0.86), p["brt_blue_dk"])
                st.box((xw, ym, 1.60), (0.20, 3.92, 0.07), p["brt_kiosk_dark"])
            else:
                st.box((xw, yb0 + 0.22, 1.30), (0.17, 0.38, 1.88), p["brt_blue"])
                st.box((xw, yb1 - 0.22, 1.30), (0.17, 0.38, 1.88), p["brt_blue"])
                st.box((xw, ym, 2.15), (0.20, 3.94, 0.22), p["brt_blue_dk"])
                st.box((xw + side * 0.08, ym, 2.15), (0.05, 1.45, 0.08), p["led_amber"])
                st.box((xw, ym - 0.80, 1.22), (0.05, 1.50, 1.68), p["brt_glass"])
                st.box((xw, ym + 0.80, 1.22), (0.05, 1.50, 1.68), p["brt_glass"])
                st.box((xw, ym, 1.22), (0.07, 0.08, 1.68), p["brt_kiosk_dark"])

    # Interior passenger benches & illuminated route-map lightboxes (`沿线生活与候车细节`)
    for by_i in (-20.0, -8.0, 4.0, 13.0):
        st.box((0.0, by_i, 1.45), (0.22, 2.10, 1.65), p["brt_kiosk_dark"])
        st.box((0.0, by_i, 1.52), (0.26, 1.90, 1.25), p["lightbox_white"])
        st.box((0.0, by_i + 2.8, 0.62), (0.95, 2.20, 0.08), p["brg_rail"])
        st.box((-0.32, by_i + 2.8, 0.48), (0.08, 1.80, 0.24), p["brt_kiosk_dark"])
        st.box((0.32, by_i + 2.8, 0.48), (0.08, 1.80, 0.24), p["brt_kiosk_dark"])

    # Authentic suspended steel canopy (`站棚` in `S16_axis` & `F01-BR-R`: blue steel columns protrude ABOVE the silver-white
    # roof slab to `Z = 5.18 m` with diagonal tension tie-rods supporting the wide cantilevered eaves, silver-grey fascia!)
    for cy in (-25.5, -17.0, -8.5, 0.0, 8.5, 17.0):
        for side in (-1.0, 1.0):
            st.cylinder((side * 1.92, cy, 0.36), (side * 1.92, cy, 5.18), 0.145, p["brt_col_blue"], segments=12)
            # Diagonal steel suspension tie-rods from upper mast (`Z=5.06`) out to canopy eave (`x = side * 3.45, Z=4.46`)!
            st.beam((side * 1.92, cy, 5.06), (side * 3.45, cy, 4.46), 0.032, 0.032, p["brg_rail"])
            st.beam((side * 1.92, cy, 5.06), (side * 0.45, cy, 4.46), 0.028, 0.028, p["brg_rail"])
        st.box((0.0, cy, 4.18), (7.10, 0.22, 0.20), p["brt_kiosk_dark"])

    st.box((0.0, -4.95, 4.35), (7.50, 47.1, 0.12), p["brt_roof_soffit"])
    st.box((0.0, -4.95, 4.44), (7.64, 47.3, 0.08), p["brt_roof_top"])
    for side in (-1.0, 1.0):
        st.box((side * 3.79, -4.95, 4.39), (0.08, 47.3, 0.18), p["brt_roof_fascia"])
        st.box((side * 1.35, -4.95, 4.28), (0.14, 45.0, 0.03), p["lightbox_white"])

    # North ticket booth & signature cobalt-blue rectangular entry portal frame (`S16_axis` mid-left & `F01-BR-R` center!)
    st.box((-0.55, 23.6, 1.82), (3.95, 7.40, 2.92), p["brt_kiosk_dark"])
    st.box((0.0, 24.4, 3.36), (5.60, 9.60, 0.18), p["brt_roof_top"])
    st.box((1.42, 23.6, 1.72), (0.08, 6.60, 2.25), p["brt_glass"])
    for tx_g in (-1.10, 0.10, 1.30):
        st.box((tx_g, 31.8, 0.84), (0.24, 1.35, 0.96), p["brg_rail"])
    for side in (-1.0, 1.0):
        st.box((side * 2.48, 33.4, 2.15), (0.28, 0.32, 3.58), p["brt_col_blue"])
        st.box((side * 2.48, 30.2, 0.88), (0.12, 5.80, 1.04), p["brt_blue"])
    st.box((0.0, 33.4, 3.82), (5.24, 0.32, 0.30), p["brt_col_blue"])
    st.text_3d("和义农场站 BRT1", (0.0, 33.60, 3.82), 0.24, p["sign_white"], local_yaw=0.0, max_width=4.4, bold=True, depth=0.03)
    st.text_3d("和义农场站 BRT1", (2.52, 16.5, 3.92), 0.34, p["sign_white"], local_yaw=math.pi * 0.5, max_width=4.6, depth=0.04)


def _build_trolleybus_catenary(root, p):
    """Grounded dual-wire trolleybus overhead contact catenary from Y=-10985 to Y=-10002 (meeting F06 seamlessly!)."""
    mast_ys = (
        -10968.0, -10922.0, -10876.0, -10830.0, -10784.0, -10738.0, -10692.0,
        -10648.0, -10610.0, -10572.0, -10536.5, -10505.5, -10468.0, -10425.0,
        -10378.0, -10330.0, -10282.0, -10234.0, -10186.0, -10138.0, -10092.0, -10048.0, -10006.0,
    )
    for wy in mast_ys:
        em_cx = interp_cx(CX_EAST_MAIN, wy)
        wm_cx = interp_cx(CX_WEST_MAIN, wy)
        # Transition mast X smoothly from `-6.05` beside BRT station to central median midpoint north of `-10468` (matching F06!)
        cx_world = (em_cx - 6.05) if (-10655.0 <= wy <= -10500.0) else (0.5 * (wm_cx + 5.5 + em_cx - 5.5))
        mx, my = w2l(cx_world, wy)
        near_bridge = abs(wy - (-10521.0)) < 20.0
        z_arm = 5.42 if near_bridge else 6.18
        z_wire = 5.06 if near_bridge else 5.56
        # Grounded concrete/steel flange pedestal (`Z = -0.04 .. 0.22 m`)
        root.box((mx, my, 0.08), (0.46, 0.46, 0.24), p["res_plinth"])
        root.box((mx, my, 0.21), (0.34, 0.34, 0.05), p["cat_steel"])
        root.cylinder((mx, my, 0.20), (mx, my, z_arm + 1.35), 0.13, p["cat_steel"], segments=10, r2=0.085)
        arm_l = -5.2 if (-10655.0 <= wy <= -10500.0) else -5.8
        arm_r = 6.8 if (-10655.0 <= wy <= -10500.0) else 5.8
        root.beam((mx + arm_l, my, z_arm), (mx + arm_r, my, z_arm), 0.075, 0.09, p["cat_steel"])
        root.beam((mx, my, z_arm + 0.92), (mx + arm_r - 0.8, my, z_arm + 0.03), 0.035, 0.035, p["cat_steel"])
        root.beam((mx, my, z_arm + 0.92), (mx + arm_l + 0.8, my, z_arm + 0.03), 0.035, 0.035, p["cat_steel"])
        tr_offsets = (2.85, -3.65) if (-10655.0 <= wy <= -10500.0) else (3.25, -3.25)
        for tr_dx in tr_offsets:
            root.beam((mx + tr_dx - 0.45, my, z_wire + 0.16), (mx + tr_dx + 0.45, my, z_wire + 0.16), 0.032, 0.032, p["cat_insul"])
            root.cylinder((mx + tr_dx, my, z_wire + 0.16), (mx + tr_dx, my, z_arm), 0.020, p["cat_steel"], segments=6)
            for pair_dx in (-0.30, 0.30):
                root.cylinder((mx + tr_dx + pair_dx, my, z_wire), (mx + tr_dx + pair_dx, my, z_wire + 0.17), 0.028, p["cat_insul"], segments=6)

    for wy_ub in (-10522.7, -10519.3):
        em_cx = interp_cx(CX_EAST_MAIN, wy_ub)
        mx_u, my_u = w2l(em_cx - 6.05, wy_ub)
        for tr_dx in (2.85, -3.65):
            root.box((mx_u + tr_dx, my_u, 5.14), (1.05, 0.18, 0.16), p["cat_steel"])
            for pair_dx in (-0.30, 0.30):
                root.cylinder((mx_u + tr_dx + pair_dx, my_u, 4.90), (mx_u + tr_dx + pair_dx, my_u, 5.10), 0.032, p["cat_insul"], segments=6)

    wire_profile = [
        (-10995.0, 5.56), (-10876.0, 5.56), (-10738.0, 5.56), (-10648.0, 5.56),
        (-10610.0, 5.56), (-10572.0, 5.56), (-10536.5, 5.06), (-10522.7, 4.90),
        (-10519.3, 4.90), (-10505.5, 5.06), (-10468.0, 5.56), (-10378.0, 5.56),
        (-10282.0, 5.56), (-10186.0, 5.56), (-10092.0, 5.56), (-10001.5, 5.56),
    ]
    for side_idx in (0, 1):
        pts_3d = []
        for wy_w, zw in wire_profile:
            em_c = interp_cx(CX_EAST_MAIN, wy_w)
            wm_c = interp_cx(CX_WEST_MAIN, wy_w)
            in_island = -10655.0 <= wy_w <= -10500.0
            cx_w = (em_c - 6.05) if in_island else (0.5 * (wm_c + em_c))
            tdx = (2.85 if side_idx == 0 else -3.65) if in_island else (3.25 if side_idx == 0 else -3.25)
            lx_w, ly_w = w2l(cx_w + tdx, wy_w)
            pts_3d.append((lx_w, ly_w, zw))
        for (x0, y0, z0), (x1, y1, z1) in zip(pts_3d, pts_3d[1:]):
            for pair_dx in (-0.30, 0.30):
                root.cylinder((x0 + pair_dx, y0, z0), (x1 + pair_dx, y1, z1), 0.014, p["cat_wire"], segments=5, caps=False)
            if z0 > 5.0 and z1 > 5.0:
                root.cylinder((x0, y0, z0 + 0.44), (x1, y1, z1 + 0.44), 0.010, p["cat_steel"], segments=5, caps=False)


def _build_pedestrian_overpass(root, p):
    wy_brg = -10521.0
    wx_west, wx_east = -5211.0, -5143.5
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
        root.cylinder((px, py, -0.05), (px, py, 5.20), 0.48, p["brg_conc"], segments=14)
        root.box((px, py, 5.02), (1.40, 3.15, 0.40), p["brg_conc_dk"])

    sx0, sx1 = -5172.8, -5169.8
    sy_top, sy_mid, sy_bot = -10522.8, -10530.8, -10539.2
    _box_w(root, sx0, sx1, sy_mid - 1.25, sy_mid + 1.25, 2.65, 2.98, p["brg_conc"])
    _box_w(root, sx0 - 0.08, sx1 + 0.08, sy_mid - 1.28, sy_mid + 1.28, 2.98, 3.42, p["brg_stair_red"])
    pmx, pmy = w2l(0.5 * (sx0 + sx1), sy_mid)
    root.cylinder((pmx, pmy, -0.05), (pmx, pmy, 2.68), 0.34, p["brg_conc"], segments=12)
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

    rx_l, ry_top = w2l(-5145.0, -10522.8)
    _, ry_bot = w2l(-5143.2, -10563.0)
    root.beam((rx_l, ry_bot, 0.45), (rx_l, ry_top, 5.58), 2.55, 0.56, p["brg_conc"])
    for side_r in (-1.18, 1.18):
        root.beam((rx_l + side_r, ry_bot, 1.18), (rx_l + side_r, ry_top, 6.32), 0.06, 0.06, p["brg_rail"])
    for ky_p in (-10550.0, -10536.5):
        rpx, rpy = w2l(-5144.1, ky_p)
        rz_top = 0.45 + ((-10563.0 - ky_p) / (-10563.0 - (-10522.8))) * 5.13
        root.cylinder((rpx, rpy, -0.05), (rpx, rpy, max(0.6, rz_top - 0.25)), 0.30, p["brg_conc"], segments=10)
    wx_st, wy_st0 = w2l(-5209.6, -10542.0)
    _, wy_st1 = w2l(-5209.6, -10522.8)
    root.beam((wx_st, wy_st0, 0.40), (wx_st, wy_st1, 5.62), 2.20, 0.62, p["brg_stair_red"])
    root.beam((wx_st + 1.02, wy_st0, 1.08), (wx_st + 1.02, wy_st1, 6.28), 0.05, 0.05, p["brg_rail"])

    sb_wx, sb_wy = -5160.8, wy_brg - 1.98
    _box_w(root, sb_wx - 2.45, sb_wx + 2.45, sb_wy - 0.08, sb_wy, 5.55, 7.65, p["sign_blue"])
    _box_w(root, sb_wx - 2.50, sb_wx + 2.50, sb_wy - 0.04, sb_wy + 0.06, 5.50, 7.70, p["brg_rail"])
    sx_l, sy_l = w2l(sb_wx, sb_wy - 0.10)
    root.text_3d("↑ ↑ ↑ ↑ ↱", (sx_l, sy_l, 6.55), 0.86, p["sign_white"], local_yaw=0.0, max_width=4.4, bold=True, depth=0.04)

    for wx_sg, wy_sg, txt in ((-5155.8, -10564.2, "辅路 ↱"), (interp_cx(CX_EAST_MAIN, -10074.5) + 5.85, -10074.5, "辅路 ↱")):
        dx_l, dy_l = w2l(wx_sg, wy_sg)
        root.cylinder((dx_l, dy_l, -0.04), (dx_l, dy_l, 3.85), 0.065, p["brg_rail"], segments=8)
        root.box((dx_l, dy_l - 0.06, 3.10), (1.28, 0.06, 1.65), p["sign_cyan"])
        root.text_3d(txt, (dx_l, dy_l - 0.10, 3.15), 0.36, p["sign_white"], local_yaw=0.0, max_width=1.1, bold=True, depth=0.03)

    gx_l, gy_l = w2l(interp_cx(CX_EAST_MAIN, -10042.0) + 5.95, -10042.0)
    root.box((gx_l, gy_l, 0.08), (0.46, 0.46, 0.22), p["res_plinth"])
    root.cylinder((gx_l, gy_l, 0.16), (gx_l, gy_l, 6.60), 0.15, p["brg_rail"], segments=10, r2=0.12)
    root.beam((gx_l, gy_l, 6.20), (gx_l - 7.4, gy_l, 6.20), 0.14, 0.14, p["brg_rail"])
    root.box((gx_l - 4.1, gy_l - 0.08, 5.95), (4.60, 0.08, 2.05), p["sign_blue"])
    root.text_3d("↑ 南四环  大红门", (gx_l - 4.1, gy_l - 0.14, 6.32), 0.34, p["sign_white"], local_yaw=0.0, max_width=4.2, bold=True, depth=0.03)
    root.text_3d("通久路  久敬庄路 →", (gx_l - 4.1, gy_l - 0.14, 5.56), 0.30, p["sign_white"], local_yaw=0.0, max_width=4.2, bold=True, depth=0.03)


def _build_residential_slab(
    root,
    p,
    wx0: float,
    wx1: float,
    wy0: float,
    wy1: float,
    n_floors: int = 6,
    with_shops: bool = False,
    shop_base: int = 0,
    body_key: str = "res_white",
    gable_key: str = "res_coral",
    podium_shop: bool = False,
    fascia_mat: int | None = None,
    sign_label: str = "",
):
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
        shop_titles = ("中国邮政  和义邮政所", "便民超市 · 生鲜果蔬", "百姓大药房 · 早餐")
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
            f_m = p["post_green"] if s_i == 0 else (p["shop_red"] if s_i == 2 else p["shop_ochre"])
            _box_w(root, wx0 - 0.08, wx0 + 0.35, by_c - 0.48 * span_y, by_c + 0.48 * span_y, z_ground - 0.76, z_ground - 0.05, f_m)
            sx_t, sy_t = w2l(wx0 - 0.10, by_c)
            root.text_3d(shop_titles[s_i], (sx_t, sy_t, z_ground - 0.42), 0.28, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=span_y - 0.8, bold=True, depth=0.02)
    elif podium_shop:
        _box_w(root, wx0 + 0.25, wx1 - 0.25, wy0 + 0.25, wy1 - 0.25, 0.45, z_ground, p["shop_wall"])
        f_mat = fascia_mat if fascia_mat is not None else (p["shop_red"] if face_east else p["brt_blue_dk"])
        if face_east:
            _box_w(root, wx1 - 0.32, wx1 + 0.10, wy0, wy1, z_ground - 0.78, z_ground - 0.04, f_mat)
            _quad_v_w(root, wx1 - 0.18, wy0 + 0.8, wx1 - 0.18, wy1 - 0.8, 0.45, z_ground - 0.80, p["shop_glass"])
        else:
            _box_w(root, wx0 - 0.10, wx0 + 0.32, wy0, wy1, z_ground - 0.78, z_ground - 0.04, f_mat)
            _quad_v_w(root, wx0 + 0.18, wy1 - 0.8, wx0 + 0.18, wy0 + 0.8, 0.45, z_ground - 0.80, p["shop_glass"])
            _quad_v_w(root, wx0 + 0.8, wy0 + 0.18, wx1 - 0.8, wy0 + 0.18, 0.45, z_ground - 0.80, p["shop_glass"])
            if sign_label:
                sx_t, sy_t = w2l(wx0 - 0.12, 0.5 * (wy0 + wy1))
                root.text_3d(sign_label, (sx_t, sy_t, z_ground - 0.42), 0.32, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=min(10.0, wy1 - wy0 - 2.0), bold=True, depth=0.02)

    _box_w(root, wx0 + 0.15, wx1 - 0.15, wy0 + 0.12, wy1 - 0.12, z_ground, z_top, p[body_key])
    if gable_key:
        if face_east:
            _box_w(root, wx1 - 3.4, wx1, wy0, wy1, z_ground, z_top + 0.35, p[gable_key])
        else:
            _box_w(root, wx0, wx0 + 3.4, wy0, wy1, z_ground, z_top + 0.35, p[gable_key])
    ym = 0.5 * (wy0 + wy1)
    gx = wx1 + 0.20 if face_east else wx0 - 0.20
    _box_w(root, gx - 0.12, gx + 0.12, ym - 1.4, ym + 1.4, z_ground, z_top + 0.15, p["res_white"])
    _box_w(root, wx0 - 0.18, wx1 + 0.18, wy0 - 0.18, wy1 + 0.18, z_top, z_top + 0.32, p["res_trim"])

    n_cols = max(3, int((wx1 - wx0 - 3.0) / 4.0))
    dx_c = (wx1 - wx0 - 3.2) / n_cols
    n_wy = max(3, int((wy1 - wy0 - 2.4) / 3.8))
    dy_w = (wy1 - wy0 - 2.4) / n_wy
    for fi in range(n_floors):
        fz0 = z_ground + fi * fh
        _box_w(root, wx0 - 0.06, wx1 + 0.06, wy0 - 0.08, wy1 + 0.08, fz0 + fh - 0.20, fz0 + fh, p["res_trim"])
        for ky in range(n_wy):
            wy_w = wy0 + 1.2 + (ky + 0.5) * dy_w
            if abs(wy_w - ym) < 1.1:
                continue
            if face_east:
                _quad_v_w(root, wx1 + 0.26, wy_w - 0.85, wx1 + 0.26, wy_w + 0.85, fz0 + 0.85, fz0 + 2.25, p["res_glass"])
                if (fi + ky) % 2 == 0 and n_floors >= 4:
                    _box_w(root, wx1 + 0.05, wx1 + 0.45, wy_w + 0.95, wy_w + 1.55, fz0 + 0.90, fz0 + 1.42, p["ac_unit"])
            else:
                _quad_v_w(root, wx0 - 0.26, wy_w + 0.85, wx0 - 0.26, wy_w - 0.85, fz0 + 0.85, fz0 + 2.25, p["res_glass"])
                if (fi + ky) % 2 == 0 and n_floors >= 4:
                    _box_w(root, wx0 - 0.45, wx0 - 0.05, wy_w + 0.95, wy_w + 1.55, fz0 + 0.90, fz0 + 1.42, p["ac_unit"])
        for ci in range(n_cols):
            cx_w = wx0 + 1.8 + (ci + 0.5) * dx_c
            _box_w(root, cx_w - 1.35, cx_w + 1.35, wy0 - 0.40, wy0, fz0 + 0.10, fz0 + 1.05, p["res_white"])
            _quad_v_w(root, cx_w - 1.25, wy0 - 0.42, cx_w + 1.25, wy0 - 0.42, fz0 + 1.05, fz0 + 2.45, p["res_glass"])
            _quad_v_w(root, cx_w + 1.25, wy1 + 0.16, cx_w - 1.25, wy1 + 0.16, fz0 + 0.95, fz0 + 2.35, p["res_glass"])


def _build_courtyard_wall(root, p, is_east: bool, wy0: float, wy1: float, green_panel: bool = True) -> None:
    """Residential / park compound courtyard wall with buff-stone piers (`沿线生活细节 & 向北开敞过渡`)."""
    step = 5.5
    yc = wy0
    while yc + step <= wy1:
        x0 = (interp_cx(CX_EAST_SERVICE, yc) + 7.6) if is_east else (interp_cx(CX_WEST_SERVICE, yc) - 7.4)
        x1 = (interp_cx(CX_EAST_SERVICE, yc + step) + 7.6) if is_east else (interp_cx(CX_WEST_SERVICE, yc + step) - 7.4)
        px0, py0 = w2l(x0, yc)
        px1, py1 = w2l(x1, yc + step)
        root.box((px0, py0, 1.18), (0.42, 0.42, 2.15), p["res_sand"])
        root.beam((px0, py0, 0.35), (px1, py1, 0.35), 0.24, 0.42, p["res_plinth"])
        root.beam((px0, py0, 1.32), (px1, py1, 1.32), 0.12, 1.55, p["hoard_green"] if green_panel else p["res_ivory"])
        yc += step


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_brt_island_station(root, p)
    _build_trolleybus_catenary(root, p)
    _build_pedestrian_overpass(root, p)

    # 1. Foreground & Midground East-Side Heyi Dongli Residential & Retail Blocks (`S16_axis` & `BD_004 F01-BR-F/R`!)
    _build_residential_slab(root, p, -5139.8, -5120.5, -10587.8, -10572.4, n_floors=2, with_shops=True, shop_base=1)
    _build_residential_slab(root, p, -5138.0, -5102.0, -10668.0, -10644.0, n_floors=5, podium_shop=True, fascia_mat=p["post_green"], sign_label="中国邮政 · 和义支局")
    _build_residential_slab(root, p, -5144.5, -5125.3, -10549.8, -10533.4, n_floors=2, body_key="res_ivory", gable_key="res_sand", podium_shop=True, fascia_mat=p["shop_ochre"], sign_label="和义便民生活超市")
    _build_residential_slab(root, p, -5137.5, -5095.0, -10570.5, -10554.8, n_floors=6, body_key="res_white", gable_key="res_coral")
    _build_residential_slab(root, p, -5118.5, -5048.5, -10533.6, -10519.0, n_floors=6, body_key="res_ivory", gable_key="res_coral")
    _build_residential_slab(root, p, -5116.0, -5047.5, -10603.0, -10588.3, n_floors=6, body_key="res_white", gable_key="res_sand")
    _build_residential_slab(root, p, -5115.0, -5038.0, -10637.2, -10622.5, n_floors=6, body_key="res_ivory", gable_key="res_coral")

    # 2. Varied Mid-to-North Street Wall (`Y = -10506 -> -10006`): steps down in height & adds varied sand/grey/ivory
    #    tones + courtyard walls toward `Y = -10000` so `Route_01` transitions naturally into F06 `nanyuan-north`!
    east_north_blocks = (
        (-5148.5, -5104.0, -10506.0, -10496.5, 2, "res_ivory", "res_sand", True, p["post_green"], "社区卫生服务站"),
        (-5152.0, -5106.0, -10482.0, -10465.0, 6, "res_white", "res_coral", False, None, ""),
        (-5156.5, -5108.0, -10444.0, -10427.0, 5, "res_sand", "res_ivory", True, p["brt_blue_dk"], "五金建材 · 汽修"),
        (-5159.5, -5110.0, -10406.0, -10388.0, 6, "res_grey", "res_sand", False, None, ""),
        (-5162.0, -5114.0, -10344.0, -10326.0, 5, "res_ivory", "res_coral", True, p["shop_red"], "餐饮美食 · 家常菜"),
        (-5165.0, -5116.0, -10294.0, -10275.0, 6, "res_white", "res_sand", False, None, ""),
        (-5167.0, -5118.0, -10240.0, -10221.0, 4, "res_sand", "res_ivory", True, p["shop_ochre"], ""),
        (-5168.5, -5120.0, -10190.0, -10166.0, 5, "res_ivory", "res_sand", True, p["post_green"], ""),
        (-5174.0, -5126.0, -10138.0, -10112.0, 4, "res_sand", "", True, p["brt_blue_dk"], "南苑机电市场"),
        (-5178.0, -5130.0, -10038.0, -10009.0, 3, "res_ivory", "", True, p["post_green"], "和义北社区便民中心"),
    )
    for bx0, bx1, by0, by1, nfl, bkey, gkey, pshop, fmat, slbl in east_north_blocks:
        _build_residential_slab(root, p, bx0, bx1, by0, by1, n_floors=nfl, body_key=bkey, gable_key=gkey, podium_shop=pshop, fascia_mat=fmat, sign_label=slbl)

    _build_courtyard_wall(root, p, True, -10104.0, -10052.0, green_panel=True)
    _build_courtyard_wall(root, p, False, -10106.0, -10052.0, green_panel=False)

    west_north_blocks = (
        (-5264.0, -5214.0, -10592.0, -10575.0, 6, "res_white", "res_coral", False),
        (-5266.0, -5216.0, -10548.0, -10531.0, 5, "res_ivory", "res_sand", True),
        (-5268.0, -5215.5, -10510.0, -10497.5, 2, "res_sand", "", True),
        (-5272.0, -5218.5, -10480.0, -10463.0, 6, "res_ivory", "res_coral", False),
        (-5275.0, -5221.0, -10440.0, -10423.0, 5, "res_grey", "res_sand", True),
        (-5278.0, -5224.0, -10400.0, -10383.0, 6, "res_white", "res_coral", False),
        (-5282.0, -5228.0, -10342.0, -10324.0, 5, "res_sand", "res_ivory", True),
        (-5286.0, -5231.0, -10290.0, -10272.0, 6, "res_ivory", "res_sand", False),
        (-5290.0, -5235.0, -10234.0, -10216.0, 4, "res_white", "", True),
        (-5292.0, -5238.0, -10188.0, -10164.0, 5, "res_sand", "res_ivory", True),
        (-5296.0, -5244.0, -10140.0, -10112.0, 4, "res_ivory", "", False),
        (-5298.0, -5246.0, -10036.0, -10009.0, 4, "res_sand", "", True),
        (-5385.0, -5340.0, -10298.0, -10010.0, 4, "res_ivory", "", False),
    )
    for bx0, bx1, by0, by1, nfl, bkey, gkey, pshop in west_north_blocks:
        _build_residential_slab(root, p, bx0, bx1, by0, by1, n_floors=nfl, body_key=bkey, gable_key=gkey, podium_shop=pshop)

    # 3. South-to-Mid Corridor Neighborhood Blocks (`wy in [-10984, -10750]`, matching F02 Heyi South!)
    for bx0, bx1, by0, by1, nfl, bkey, pshop in (
        (-5114.5, -5071.0, -10984.5, -10924.0, 4, "res_ivory", True),
        (-5126.0, -5078.0, -10885.0, -10862.0, 6, "res_white", True),
        (-5130.0, -5082.0, -10815.0, -10795.0, 5, "res_sand", False),
        (-5255.0, -5202.0, -10975.0, -10956.0, 6, "res_white", False),
        (-5258.0, -5206.0, -10882.0, -10862.0, 5, "res_ivory", True),
        (-5260.0, -5208.0, -10808.0, -10788.0, 6, "res_sand", False),
    ):
        _build_residential_slab(root, p, bx0, bx1, by0, by1, n_floors=nfl, body_key=bkey, podium_shop=pshop)
