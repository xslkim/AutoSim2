"""Landmark structures for F01 `nanyuan-brt` (`S16_axis`, 2023-01):
  1. Heyi Nongchang Blue BRT1 Island Station (`和义农场蓝色BRT岛式站台`):
     - Raised central island platform (`Z = 0.34 m`), signature cobalt-blue platform screen boarding walls & glazed
       sliding gates, blue steel columns rising as finials above the flat cantilevered silver-grey canopy roof
       with warm-yellow trim fascia, and north-end dark-blue/slate ticket turnstile pavilion (`检票门亭`).
  2. Dual-Wire Trolleybus Overhead Catenary System (`无轨电车双线架空接触网`):
     - Steel catenary masts along the median & east verge, horizontal cross-span cantilever arms (`Z = 6.35 m`),
       insulator hangers, and continuous paired contact wires running over the BRT & main lanes.
  3. Cross-Street Pedestrian Overpass (`跨街人行天桥`, `Y ~ -10523 m`):
     - Box-girder span across all 4 carriageways (`soffit Z = 5.25 m`, clear of catenary & trucks), central
       terracotta-clad median staircase descending directly toward the BRT north entrance (`S16_axis` center-left!),
       5-lane blue directional sign (`↰ ↑ ↑ ↑ ↱`) on girder face, and east-side ramped walkway (`S16_axis` right!).
  4. East-Side 6-Story Red-Coral & White 1990s Residential Apartment Blocks (`路东六层红白住宅楼群`, OSM `w482359311`,
     `w482359304`, `w482359320`, `w482359333`, `w482359270`, `w482359290`) with 3 neighborhood ground-floor shops
     reusing `beijing_assets.storefront.display(..., clear_depth=2.15)`.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import CX_EAST_MAIN, OX, OY, interp_cx, w2l


def _palette(ir):
    return {
        "brt_blue": ir.mat("NYB_L_BrtBlue", "#1765ba", kind="paint", rough=0.34, metal=0.18),
        "brt_blue_dk": ir.mat("NYB_L_BrtBlueDark", "#104a8e", kind="paint", rough=0.40, metal=0.22),
        "brt_col_blue": ir.mat("NYB_L_BrtColBlue", "#2b78c8", kind="metal", rough=0.36, metal=0.42),
        "brt_roof_top": ir.mat("NYB_L_BrtRoofTop", "#9aa2ab", kind="metal", rough=0.42, metal=0.55),
        "brt_roof_soffit": ir.mat("NYB_L_BrtRoofSoffit", "#cfd4da", kind="metal", rough=0.48, metal=0.35),
        "brt_trim_gold": ir.mat("NYB_L_BrtTrimYellow", "#d9a92e", kind="paint", rough=0.42),
        "brt_kiosk_dark": ir.mat("NYB_L_BrtKioskSlate", "#2c3846", kind="metal", rough=0.46, metal=0.35),
        "brt_glass": ir.mat("NYB_L_BrtGlass", "#6b8899", kind="glass", rough=0.08),
        "plat_granite": ir.mat("NYB_L_PlatGranite", "#8c8982", kind="stone", rough=0.76),
        "plat_edge": ir.mat("NYB_L_PlatYellow", "#d6a430", kind="paint", rough=0.60),
        "cat_steel": ir.mat("NYB_L_CatenarySteel", "#767e87", kind="metal", rough=0.42, metal=0.66),
        "cat_wire": ir.mat("NYB_L_CatenaryWire", "#2b2f33", kind="metal", rough=0.38, metal=0.72),
        "brg_conc": ir.mat("NYB_L_BridgeConc", "#b8b3aa", kind="stone", rough=0.74),
        "brg_stair_red": ir.mat("NYB_L_BridgeTerracotta", "#9e5c47", kind="plain", rough=0.72),
        "brg_rail": ir.mat("NYB_L_BridgeRail", "#9da4ac", kind="metal", rough=0.36, metal=0.62),
        "sign_blue": ir.mat("NYB_L_SignBlue", "#1858a8", kind="paint", rough=0.34),
        "sign_cyan": ir.mat("NYB_L_SignCyan", "#3b8ed6", kind="paint", rough=0.36),
        "sign_white": ir.mat("NYB_L_SignWhite", "#f0efe9", kind="paint", rough=0.34),
        "res_coral": ir.mat("NYB_L_ResCoralRed", "#c57a68", kind="plain", rough=0.74),
        "res_white": ir.mat("NYB_L_ResWhite", "#e4e0d7", kind="plain", rough=0.70),
        "res_trim": ir.mat("NYB_L_ResTrim", "#b8b3a8", kind="plain", rough=0.76),
        "res_plinth": ir.mat("NYB_L_ResPlinth", "#5a5854", kind="stone", rough=0.82),
        "res_glass": ir.mat("NYB_L_ResWinGlass", "#394d5c", kind="facade_glass", rough=0.10),
        "shop_frame": ir.mat("NYB_L_ShopFrame", "#272b30", kind="metal", rough=0.40, metal=0.42),
        "shop_glass": ir.mat("NYB_L_ShopGlass", "#4c6675", kind="glass", rough=0.08),
        "shop_wall": ir.mat("NYB_L_ShopRearWall", "#3b3631", kind="plain", rough=0.80),
        "shop_light": ir.mat("NYB_L_ShopLight", "#f2dfc0", kind="plain", rough=0.40, emit=0.52),
        "shop_shelf": ir.mat("NYB_L_ShopShelf", "#c9bea9", kind="plain", rough=0.65),
        "shop_red": ir.mat("NYB_L_ShopSignRed", "#a82e26", kind="paint", rough=0.46),
        "shop_ochre": ir.mat("NYB_L_ShopToneOchre", "#d89b32", kind="paint", rough=0.48),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa, xb = min(wx0, wx1) - OX, max(wx0, wx1) - OX
    ya, yb = min(wy0, wy1) - OY, max(wy0, wy1) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_v_w(scope, wx0: float, wy0: float, wx1: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    x0, y0 = w2l(wx0, wy0)
    x1, y1 = w2l(wx1, wy1)
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_brt_island_station(root, p):
    """Build the Heyi Nongchang blue BRT1 island station (`Y in [-10612, -10542]`, left foreground of `S16_axis`!)."""
    # Align station parallel to Nanyuan Rd northbound trunk (~2.2 deg west of due north -> yaw = +0.0385 rad)
    st_wx, st_wy = -5175.4, -10577.0
    st = root.child((*w2l(st_wx, st_wy), 0.0), 0.0385)

    # Island platform deck: width 5.6 m (x in [-2.8, +2.8]), length 68.0 m (y in [-34.0, +34.0]), Z = 0.0..0.36 m
    st.box((0.0, 0.0, 0.18), (5.60, 68.0, 0.36), p["plat_granite"])
    for side in (-1.0, 1.0):
        st.box((side * 2.71, 0.0, 0.363), (0.18, 67.6, 0.008), p["plat_edge"])
    # South access ramp (`y in [-38.0, -34.0]`) & North access apron meeting pedestrian overpass stair (`y in [+34.0, +40.0]`)
    st.prism([(-2.2, -38.0), (2.2, -38.0), (2.6, -34.0), (-2.6, -34.0)], 0.0, 0.20, p["plat_granite"])
    st.box((0.0, 37.0, 0.18), (5.20, 6.0, 0.36), p["plat_granite"])

    # East & West Cobalt-Blue Platform Screen Boarding Barriers (`蓝色腰板与玻璃屏蔽门`, `S16_axis` prominent left!)
    # Canopy shelter covers `y in [-28.0, +18.0]` (46 m); open fenced queue deck with blue portal frame covers `[+18.0, +34.0]`
    for side in (-1.0, 1.0):
        xw = side * 2.58
        # Solid bright-blue modular waist panels alternating with glazed sliding BRT boarding doors
        for bay_i in range(11):
            yb0 = -27.2 + bay_i * 4.10
            yb1 = yb0 + 4.02
            ym = 0.5 * (yb0 + yb1)
            if bay_i % 2 == 0:
                # Double-panel cobalt-blue solid boarding barrier (`Z = 0.36..1.58 m`) with recessed bevel frame
                st.box((xw, ym, 0.97), (0.16, 3.88, 1.22), p["brt_blue"])
                st.box((xw + side * 0.02, ym - 0.94, 0.97), (0.15, 1.72, 1.02), p["brt_blue_dk"])
                st.box((xw + side * 0.02, ym + 0.94, 0.97), (0.15, 1.72, 1.02), p["brt_blue_dk"])
            else:
                # Automatic glass sliding boarding door bay (`Z = 0.36..2.18 m`) with blue header beam
                st.box((xw, yb0 + 0.22, 1.28), (0.16, 0.36, 1.84), p["brt_blue"])
                st.box((xw, yb1 - 0.22, 1.28), (0.16, 0.36, 1.84), p["brt_blue"])
                st.box((xw, ym, 2.12), (0.18, 3.92, 0.20), p["brt_blue"])
                st.box((xw, ym, 1.20), (0.05, 3.16, 1.66), p["brt_glass"])

    # Twin-Row Blue Steel Canopy Columns rising ABOVE the flat cantilevered roof as finials (`S16_axis` exact detail!)
    col_ys = (-25.5, -17.0, -8.5, 0.0, 8.5, 17.0)
    for cy in col_ys:
        for side in (-1.0, 1.0):
            st.cylinder((side * 1.92, cy, 0.36), (side * 1.92, cy, 4.92), 0.14, p["brt_col_blue"], segments=12)
        # Transverse steel cross-beam supporting the wide cantilevered canopy
        st.box((0.0, cy, 4.16), (6.60, 0.24, 0.22), p["brt_kiosk_dark"])

    # Flat Cantilevered Silver-Grey BRT Canopy Roof (`y in [-28.5, +18.6], width = 7.45 m, Z = 4.28..4.48 m`)
    st.box((0.0, -4.95, 4.35), (7.45, 47.1, 0.14), p["brt_roof_soffit"])
    st.box((0.0, -4.95, 4.45), (7.55, 47.3, 0.08), p["brt_roof_top"])
    # Warm yellow-gold longitudinal accent beam under canopy fascia (`S16_axis` left!)
    for side in (-1.0, 1.0):
        st.box((side * 3.68, -4.95, 4.36), (0.10, 47.1, 0.16), p["brt_trim_gold"])
        st.box((side * 2.25, -4.95, 4.02), (0.08, 46.5, 0.12), p["brt_trim_gold"])

    # North-End Ticket Kiosk, Turnstile Pavilion & Blue Entrance Portal Frame (`y in [+19.2, +33.6]`, `S16_axis` mid-left!)
    st.box((-0.55, 23.6, 1.82), (4.10, 7.60, 2.92), p["brt_kiosk_dark"])
    st.box((0.0, 24.4, 3.36), (5.50, 9.40, 0.18), p["brt_roof_top"])
    st.box((1.52, 23.6, 1.65), (0.08, 6.60, 2.35), p["brt_glass"])
    # Distinctive open blue rectangular portal frame at north entrance (`y = +32.8`, clearly visible before overpass stair!)
    for side in (-1.0, 1.0):
        st.box((side * 2.45, 32.8, 2.10), (0.24, 0.28, 3.48), p["brt_col_blue"])
        st.box((side * 2.45, 29.8, 0.88), (0.10, 5.80, 1.04), p["brt_blue"])
    st.box((0.0, 32.8, 3.74), (5.14, 0.28, 0.26), p["brt_col_blue"])
    st.text_3d("和义农场站 BRT1", (2.52, 16.5, 3.92), 0.34, p["sign_white"], local_yaw=math.pi * 0.5, max_width=4.6, depth=0.04)


def _build_trolleybus_catenary(root, p):
    """Build dual-wire trolleybus overhead contact catenary masts, cantilever cross-arms & twin contact wires."""
    mast_ys = (-10645.0, -10608.0, -10571.0, -10536.0, -10498.0, -10458.0)
    nb_Nodes = []
    sb_Nodes = []
    for wy in mast_ys:
        em_cx = interp_cx(CX_EAST_MAIN, wy)
        # Median catenary mast just inside BRT / guardrail line (`wx = em_cx - 6.05`)
        mx, my = w2l(em_cx - 6.05, wy)
        root.cylinder((mx, my, 0.0), (mx, my, 7.65), 0.13, p["cat_steel"], segments=10, r2=0.085)
        # Horizontal cantilever cross-arm reaching East across NB trolleybus/BRT lane & West across SB BRT lane
        root.beam((mx - 5.2, my, 6.25), (mx + 6.8, my, 6.25), 0.075, 0.09, p["cat_steel"])
        root.beam((mx, my, 7.15), (mx + 5.6, my, 6.28), 0.035, 0.035, p["cat_steel"])
        root.beam((mx, my, 7.15), (mx - 4.4, my, 6.28), 0.035, 0.035, p["cat_steel"])
        # Dropper bars for paired positive/negative trolleybus contact wires (`Z = 5.86 m`, passes cleanly above/under or around bridge)
        nb_Nodes.append((mx + 2.85, my))
        sb_Nodes.append((mx - 3.65, my))
        for wx_off in (2.55, 3.15, -3.35, -3.95):
            root.cylinder((mx + wx_off, my, 5.86), (mx + wx_off, my, 6.25), 0.018, p["cat_steel"], segments=6)

    for track in (nb_Nodes, sb_Nodes):
        for (x0, y0), (x1, y1) in zip(track, track[1:]):
            for pair_dx in (-0.30, 0.30):
                root.cylinder((x0 + pair_dx, y0, 5.86), (x1 + pair_dx, y1, 5.86), 0.014, p["cat_wire"], segments=5, caps=False)


def _build_pedestrian_overpass(root, p):
    """Build cross-street pedestrian overpass (`Y ~ -10521 m`), central terracotta median staircase & 5-lane blue sign."""
    wy_brg = -10521.0
    wx_west, wx_east = -5211.0, -5143.5
    # Main E-W bridge box girder (`soffit Z = 5.22 m`, `deck Z = 5.82 m`, parapet `Z = 6.90 m`)
    _box_w(root, wx_west, wx_east, wy_brg - 1.85, wy_brg + 1.85, 5.22, 5.84, p["brg_conc"])
    _box_w(root, wx_west, wx_east, wy_brg - 1.92, wy_brg - 1.74, 5.84, 6.22, p["brg_conc"])
    _box_w(root, wx_west, wx_east, wy_brg + 1.74, wy_brg + 1.92, 5.84, 6.22, p["brg_conc"])
    # Upper metal pedestrian railings along south & north deck edges
    x0_l, y_s = w2l(wx_west, wy_brg - 1.83)
    x1_l, _ = w2l(wx_east, wy_brg - 1.83)
    _, y_n = w2l(wx_west, wy_brg + 1.83)
    for yr in (y_s, y_n):
        root.beam((x0_l, yr, 6.92), (x1_l, yr, 6.92), 0.06, 0.06, p["brg_rail"])
        root.beam((x0_l, yr, 6.54), (x1_l, yr, 6.54), 0.04, 0.04, p["brg_rail"])
        for kp in range(28):
            xp = x0_l + kp * ((x1_l - x0_l) / 27.0)
            root.cylinder((xp, yr, 6.20), (xp, yr, 6.92), 0.025, p["brg_rail"], segments=6)

    # Reinforced concrete bridge piers positioned strictly inside divider islands (ZERO lane encroachment!)
    for wx_pier in (-5208.5, -5198.2, -5182.8, -5171.2, -5156.9, -5145.0):
        px, py = w2l(wx_pier, wy_brg)
        root.cylinder((px, py, 0.0), (px, py, 5.24), 0.48, p["brg_conc"], segments=14)
        root.box((px, py, 5.04), (1.35, 3.10, 0.42), p["brg_conc"])

    # Prominent Central Median Staircase (`天桥中央红褐侧板落梯`, `wx in [-5172.8, -5169.8], wy in [-10539.5, -10522.8]`)
    # Descends southward directly toward BRT north entrance (`S16_axis` center-left anchor!)
    sx0, sx1 = -5172.8, -5169.8
    sy_top, sy_mid, sy_bot = -10522.8, -10530.8, -10539.5
    # Half-landing pier & deck at `Z = 2.95 m`
    _box_w(root, sx0, sx1, sy_mid - 1.1, sy_mid + 1.1, 2.65, 2.98, p["brg_conc"])
    pmx, pmy = w2l(0.5 * (sx0 + sx1), sy_mid)
    root.cylinder((pmx, pmy, 0.0), (pmx, pmy, 2.70), 0.34, p["brg_conc"], segments=12)
    # Sloped terracotta/concrete cheek stringers & stepped flights (upper flight 5.82 -> 2.98, lower flight 2.98 -> 0.36)
    for flight_y0, flight_y1, fz0, fz1 in ((sy_bot, sy_mid - 0.9, 0.36, 2.98), (sy_mid + 0.9, sy_top, 2.98, 5.82)):
        n_st = 10
        for si in range(n_st):
            t0, t1 = si / n_st, (si + 1) / n_st
            ya = flight_y0 + t0 * (flight_y1 - flight_y0)
            yb = flight_y0 + t1 * (flight_y1 - flight_y0)
            za = fz0 + t0 * (fz1 - fz0)
            zb = fz0 + t1 * (fz1 - fz0)
            _box_w(root, sx0 + 0.18, sx1 - 0.18, ya, yb + 0.06, za - 0.26, zb, p["brg_conc"])
        for x_cheek in (sx0 + 0.09, sx1 - 0.09):
            cx_l, cy0_l = w2l(x_cheek, flight_y0)
            _, cy1_l = w2l(x_cheek, flight_y1)
            root.beam((cx_l, cy0_l, fz0 + 0.38), (cx_l, cy1_l, fz1 + 0.38), 0.18, 0.84, p["brg_stair_red"])
            root.beam((cx_l, cy0_l, fz0 + 0.96), (cx_l, cy1_l, fz1 + 0.96), 0.05, 0.05, p["brg_rail"])

    # East-Side Sloped Concrete Pedestrian Overpass Ramp (`右侧天桥斜坡道`, `wx in [-5146.5, -5143.6], wy in [-10564, -10522]`)
    rx_l, ry_top = w2l(-5145.0, -10522.8)
    _, ry_bot = w2l(-5143.2, -10563.0)
    root.beam((rx_l, ry_bot, 0.45), (rx_l, ry_top, 5.58), 2.55, 0.56, p["brg_conc"])
    for side_r in (-1.18, 1.18):
        root.beam((rx_l + side_r, ry_bot, 1.15), (rx_l + side_r, ry_top, 6.28), 0.06, 0.06, p["brg_rail"])
    for ky_p in (-10550.0, -10536.5):
        rpx, rpy = w2l(-5144.1, ky_p)
        rz_top = 0.45 + ((-10563.0 - ky_p) / (-10563.0 - (-10522.8))) * 5.13
        root.cylinder((rpx, rpy, 0.15), (rpx, rpy, max(0.6, rz_top - 0.25)), 0.30, p["brg_conc"], segments=10)

    # 5-Lane Blue Overhead Directional Signboard mounted on bridge south face (`S16_axis` center sky!)
    sb_wx, sb_wy = -5160.8, wy_brg - 1.98
    _box_w(root, sb_wx - 2.45, sb_wx + 2.45, sb_wy - 0.08, sb_wy, 5.55, 7.65, p["sign_blue"])
    _box_w(root, sb_wx - 2.50, sb_wx + 2.50, sb_wy - 0.04, sb_wy + 0.06, 5.50, 7.70, p["brg_rail"])
    sx_l, sy_l = w2l(sb_wx, sb_wy - 0.10)
    root.text_3d("↑ ↑ ↑ ↑ ↱", (sx_l, sy_l, 6.55), 0.86, p["sign_white"], local_yaw=0.0, max_width=4.4, bold=True, depth=0.04)

    # Roadside Blue-Cyan Main/Service Diverge Sign at divider nose (`(-5155.8, -10564.2)`, `S16_axis` right!)
    dx_l, dy_l = w2l(-5155.8, -10564.2)
    root.cylinder((dx_l, dy_l, 0.15), (dx_l, dy_l, 3.85), 0.065, p["brg_rail"], segments=8)
    root.box((dx_l, dy_l - 0.06, 3.10), (1.28, 0.06, 1.65), p["sign_cyan"])
    root.text_3d("辅路 ↱", (dx_l, dy_l - 0.10, 3.15), 0.36, p["sign_white"], local_yaw=0.0, max_width=1.1, bold=True, depth=0.03)


def _build_residential_slab(root, p, wx0: float, wx1: float, wy0: float, wy1: float, n_floors: int = 6, with_shops: bool = False, shop_base: int = 0):
    """Build 1990s Beijing 6-story coral-red gable & white enclosed-balcony residential apartment block."""
    z_ground = 3.60 if with_shops else 0.45
    fh = 2.90
    z_top = z_ground + n_floors * fh

    # Plinth & upper residential mass (white balcony main body + coral-red gable end walls on West/East!)
    _box_w(root, wx0, wx1, wy0, wy1, 0.0, 0.45, p["res_plinth"])
    if with_shops:
        # Recessed shop rear wall 2.95 m east of `wx0` so 3 `storefront.display` bays have > 2.4 m clear depth!
        _box_w(root, wx0 + 2.95, wx1, wy0, wy1, 0.45, z_ground, p["shop_wall"])
        _box_w(root, wx0, wx0 + 2.95, wy0, wy1, z_ground - 0.22, z_ground, p["res_plinth"])
        _quad_v_w(root, wx0 + 0.32, wy1 - 0.6, wx0 + 0.32, wy0 + 0.6, 0.18, z_ground - 0.24, p["shop_glass"])
        span_y = (wy1 - wy0 - 1.6) / 3.0
        tones = (p["shop_red"], p["shop_ochre"], p["brt_blue"], p["res_white"])
        for s_i in range(3):
            by_c = wy0 + 0.8 + (s_i + 0.5) * span_y
            bx_l, by_l = w2l(wx0 + 0.52, by_c)
            # `yaw = -pi/2` makes local +Y point +X East into the shop interior!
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

    # Main white residential body + distinctive coral-terracotta gable end walls (`S16_axis` right foreground!)
    _box_w(root, wx0 + 0.15, wx1 - 0.15, wy0 + 0.12, wy1 - 0.12, z_ground, z_top, p["res_white"])
    # West street-facing coral-red brick end wall (`wx0..wx0 + 3.6`) with central vertical white stairwell bay!
    _box_w(root, wx0, wx0 + 3.4, wy0, wy1, z_ground, z_top + 0.35, p["res_coral"])
    ym = 0.5 * (wy0 + wy1)
    _box_w(root, wx0 - 0.25, wx0 + 0.30, ym - 1.4, ym + 1.4, z_ground, z_top + 0.15, p["res_white"])
    _box_w(root, wx0 - 0.18, wx1 + 0.18, wy0 - 0.18, wy1 + 0.18, z_top, z_top + 0.32, p["res_trim"])

    # Fenestration & projecting enclosed white balcony strips on South (`wy0`), North (`wy1`) & West (`wx0`)
    n_cols = max(3, int((wx1 - wx0 - 4.0) / 4.2))
    dx_c = (wx1 - wx0 - 4.2) / n_cols
    for fi in range(n_floors):
        fz0 = z_ground + fi * fh
        _box_w(root, wx0 - 0.06, wx1 + 0.06, wy0 - 0.08, wy1 + 0.08, fz0 + fh - 0.20, fz0 + fh, p["res_trim"])
        # West gable windows
        for wy_w in (wy0 + 2.2, ym, wy1 - 2.2):
            if wy0 + 1.2 < wy_w < wy1 - 1.2:
                _quad_v_w(root, wx0 - 0.28, wy_w + 0.85, wx0 - 0.28, wy_w - 0.85, fz0 + 0.85, fz0 + 2.25, p["res_glass"])
        # South & North balcony bands
        for ci in range(n_cols):
            cx_w = wx0 + 3.8 + (ci + 0.5) * dx_c
            _box_w(root, cx_w - 1.45, cx_w + 1.45, wy0 - 0.42, wy0, fz0 + 0.10, fz0 + 1.05, p["res_white"])
            _quad_v_w(root, cx_w - 1.35, wy0 - 0.44, cx_w + 1.35, wy0 - 0.44, fz0 + 1.05, fz0 + 2.45, p["res_glass"])
            _quad_v_w(root, cx_w + 1.35, wy1 + 0.16, cx_w - 1.35, wy1 + 0.16, fz0 + 0.95, fz0 + 2.35, p["res_glass"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_brt_island_station(root, p)
    _build_trolleybus_catenary(root, p)
    _build_pedestrian_overpass(root, p)

    # East-side Heyi Dongli 6-story residential slabs & roadside retail pavilions matching OSM footprints & `S16_axis`!
    _build_residential_slab(root, p, -5139.8, -5120.5, -10587.8, -10572.4, n_floors=2, with_shops=True, shop_base=1)
    _build_residential_slab(root, p, -5144.5, -5125.3, -10549.8, -10533.4, n_floors=2, with_shops=False)
    # 6-story coral-red & white residential slabs right behind (`S16_axis` prominent upper-right building!)
    _build_residential_slab(root, p, -5137.5, -5095.0, -10570.5, -10554.8, n_floors=6, with_shops=False)
    _build_residential_slab(root, p, -5118.5, -5048.5, -10533.6, -10519.0, n_floors=6, with_shops=False)
    _build_residential_slab(root, p, -5116.0, -5047.5, -10603.0, -10588.3, n_floors=6, with_shops=False)
    _build_residential_slab(root, p, -5115.0, -5038.0, -10637.2, -10622.5, n_floors=6, with_shops=False)
    # Distant north block visible past the overpass in `S16_axis`
    _build_residential_slab(root, p, -5151.0, -5106.0, -10482.0, -10465.0, n_floors=6, with_shops=False)
    # West-side Heyi Xili residential blocks behind trees (`S16_axis` far left background)
    _build_residential_slab(root, p, -5265.0, -5218.0, -10592.0, -10575.0, n_floors=6, with_shops=False)
    _build_residential_slab(root, p, -5268.0, -5220.0, -10548.0, -10531.0, n_floors=6, with_shops=False)
    # South Heyi supermarket / neighborhood blocks inside [-6,-11] (north of Y=-11000, outside S16_facade direct center)
    _build_residential_slab(root, p, -5114.5, -5071.0, -10984.5, -10924.0, n_floors=4, with_shops=False)
    _build_residential_slab(root, p, -5255.0, -5202.0, -10975.0, -10956.0, n_floors=6, with_shops=False)
