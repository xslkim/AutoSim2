"""BJ12 F01 `nanyuan-brt` landmarks — `F01-TL` West railway signals, West compound rail gate, `F01-JM` & `F01-BK` walls.

Key BJ12 Upgrades (`docs/parallel/BJ12-work.md`, `BD_009 F01-TL-F/R`, `BD_007 F01-BK-F/R` & `BD_007 F01-JM-F/R`):
  1. Adds the verified `F01-TL` West-side railway crossing signal posts & roadside context (`Y ≈ -10358`):
     - Twin railway X-crossbuck + 3-lamp flashing signal posts (`道口交叉标志与红白闪光信号灯杆`) on the south and north
       noses of the West Main-Service Divider (`west_div_cx(-10363.2)` & `west_div_cx(-10352.8)`), paired directly with
       the white twin-arm red-lantern lamppost (`F01-TL-F` & `F01-TL-R`).
     - West sidewalk railway X-crossbuck signal post with steel maintenance ladder, black steel sidewalk bollards,
       recessed West compound railway-spur double iron gate (`ws_outer - 8.2 m`, without inferring railway operating
       status), West compound wall/railing along `Y = -10485 .. -10310`, and West Main cantilever road-guide gantry
       at `Y = -10428.0` (`F01-TL-F`).
     - Red-white warning marker post on the East Main-Service Divider railway break nose (`east_div_cx`).
  2. Preserves all BJ11 `F01-JM` (`Y = -10514 .. -10305`), `F01-BK` (`Y = -10305 .. -10006`), `S16_axis` BRT1 island
     station, trolleybus overhead catenary, Heyi Farm pedestrian overpass, and 3 registered storefronts (`blocked = 0`).
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import (
    CX_EAST_MAIN,
    CX_EAST_SERVICE,
    CX_WEST_MAIN,
    CX_WEST_SERVICE,
    F01_BK_GATE_Y0,
    F01_BK_GATE_Y1,
    OX,
    OY,
    RAIL_CROSSING_Y,
    W_EAST_SERVICE,
    W_WEST_SERVICE,
    east_div_cx,
    interp_cx,
    rail_wy_at_wx,
    w2l,
    west_div_cx,
)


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
        "sign_red": ir.mat("NYB_L_SignRed", "#c73128", kind="paint", rough=0.38),
        "post_green": ir.mat("NYB_L_ChinaPostGreen", "#1c6e3d", kind="paint", rough=0.40),
        "res_coral": ir.mat("NYB_L_ResCoralRed", "#c27462", kind="plain", rough=0.74),
        "res_pink_brick": ir.mat("NYB_L_ResPinkBrick", "#b86b5b", kind="brick", rough=0.78),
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
        "bk_tile_beige": ir.mat("NYB_L_BkTileBeige", "#e5d5bf", kind="stone", rough=0.58),
        "bk_relief": ir.mat("NYB_L_BkReliefCream", "#efe7d9", kind="stone", rough=0.62),
        "bk_dado_dark": ir.mat("NYB_L_BkDadoDarkBrick", "#3e3734", kind="brick", rough=0.80),
        "bk_coping": ir.mat("NYB_L_BkCoping", "#4a4b4f", kind="stone", rough=0.72),
        "bk_blue_gate": ir.mat("NYB_L_BkBlueGate", "#1c5ec4", kind="paint", rough=0.36, metal=0.30),
        "bk_stone_block": ir.mat("NYB_L_BkStoneBollard", "#d8ccb8", kind="stone", rough=0.78),
        "jm_salmon_wall": ir.mat("NYB_L_JmSalmonPlaster", "#dfb195", kind="plain", rough=0.78),
        "jm_pink_pier": ir.mat("NYB_L_JmPinkBrickPier", "#c87f69", kind="brick", rough=0.80),
        "jm_stone_base": ir.mat("NYB_L_JmStoneBase", "#a49c91", kind="stone", rough=0.80),
        "jm_iron_gate": ir.mat("NYB_L_JmSheetIronGate", "#c7cbc9", kind="metal", rough=0.48, metal=0.52),
        "jm_dark_fence": ir.mat("NYB_L_JmDarkIronFence", "#2b2e31", kind="metal", rough=0.45, metal=0.55),
        "rail_hood_blk": ir.mat("NYB_L_RailSignalBlack", "#1e2023", kind="metal", rough=0.50, metal=0.40),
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


def _build_railway_signal_post(root, p, wx: float, wy: float, face_sign: float, with_ladder: bool = True, ladder_dx: float = 0.52) -> None:
    """Standard Beijing railway level-crossing X-crossbuck + 3-lamp signal post (`F01-TL-F/R` & `F01-JM-F/R`)."""
    sx, sy = w2l(wx, wy)
    root.cylinder((sx, sy, 0.12), (sx, sy, 4.08), 0.092, p["sign_white"], segments=10)
    root.cylinder((sx, sy, 0.72), (sx, sy, 1.32), 0.096, p["brt_trim_gold"], segments=10)
    if with_ladder:
        lx_b = sx + ladder_dx
        root.cylinder((lx_b, sy - 0.13, 0.15), (sx + (0.08 if ladder_dx > 0 else -0.08), sy - 0.13, 3.32), 0.017, p["cat_steel"], segments=6)
        root.cylinder((lx_b, sy + 0.13, 0.15), (sx + (0.08 if ladder_dx > 0 else -0.08), sy + 0.13, 3.32), 0.017, p["cat_steel"], segments=6)
        for rk in range(1, 9):
            ur = rk / 9.0
            rx_r = lx_b + ur * (sx + (0.08 if ladder_dx > 0 else -0.08) - lx_b)
            rz_r = 0.15 + ur * 3.17
            root.beam((rx_r, sy - 0.13, rz_r), (rx_r, sy + 0.13, rz_r), 0.02, 0.02, p["cat_steel"])
    face_dy = -0.11 if face_sign < 0 else 0.11
    root.beam((sx - 0.46, sy + face_dy, 3.54), (sx + 0.46, sy + face_dy, 4.06), 0.03, 0.13, p["sign_white"])
    root.beam((sx - 0.46, sy + face_dy, 4.06), (sx + 0.46, sy + face_dy, 3.54), 0.03, 0.13, p["sign_white"])
    root.beam((sx - 0.23, sy + face_dy * 1.15, 3.67), (sx + 0.23, sy + face_dy * 1.15, 3.93), 0.032, 0.11, p["sign_red"])
    root.beam((sx - 0.23, sy + face_dy * 1.15, 3.93), (sx + 0.23, sy + face_dy * 1.15, 3.67), 0.032, 0.11, p["sign_red"])
    root.beam((sx - 0.35, sy + face_dy, 3.16), (sx + 0.35, sy + face_dy, 3.16), 0.05, 0.05, p["rail_hood_blk"])
    for lx_off, z_lamp, lmat in ((-0.31, 3.16, p["sign_red"]), (0.31, 3.16, p["sign_red"]), (0.0, 2.77, p["lightbox_white"])):
        root.cylinder((sx + lx_off, sy + face_dy - 0.13, z_lamp), (sx + lx_off, sy + face_dy + 0.13, z_lamp), 0.165, p["rail_hood_blk"], segments=12)
        root.cylinder((sx + lx_off, sy + face_dy * 2.05, z_lamp), (sx + lx_off, sy + face_dy * 2.25, z_lamp), 0.115, lmat, segments=10)
    root.box((sx, sy + face_dy, 2.31), (0.62, 0.04, 0.40), p["sign_white"])
    root.text_3d("红灯停", (sx, sy + face_dy * 1.45, 2.34), 0.14, p["rail_hood_blk"], local_yaw=0.0 if face_sign < 0 else math.pi, max_width=0.54, bold=True, depth=0.015)


def _build_brt_island_station(root, p):
    st_wx, st_wy = -5175.4, -10577.0
    st = root.child((*w2l(st_wx, st_wy), 0.0), 0.0385)

    st.box((0.0, 0.0, 0.18), (5.60, 68.0, 0.36), p["plat_granite"])
    for side in (-1.0, 1.0):
        st.box((side * 2.71, 0.0, 0.364), (0.18, 67.6, 0.010), p["plat_edge"])
    st.box((0.0, 0.0, 0.364), (0.28, 66.0, 0.008), p["plat_edge"])

    st.prism([(-1.75, -40.6), (1.75, -40.6), (2.75, -34.0), (-2.75, -34.0)], 0.0, 0.24, p["plat_granite"])
    st.box((0.0, -40.65, 0.56), (1.45, 0.12, 0.58), p["brt_trim_gold"])
    st.box((0.0, -40.72, 0.56), (0.95, 0.04, 0.22), p["brt_kiosk_dark"])
    st.cylinder((0.0, -39.6, 0.24), (0.0, -39.6, 2.35), 0.045, p["brg_rail"], segments=8)
    st.box((0.0, -39.68, 2.02), (0.58, 0.06, 0.72), p["sign_blue"])
    for side in (-1.0, 1.0):
        st.box((side * 1.85, -34.1, 0.88), (1.70, 0.16, 1.04), p["brt_blue"])
        st.box((side * 2.38, -36.5, 0.68), (0.10, 4.80, 0.92), p["brt_blue_dk"])
        st.cylinder((side * 1.02, -34.1, 0.36), (side * 1.02, -34.1, 1.48), 0.06, p["brt_col_blue"], segments=8)

    st.box((1.35, 38.2, 0.11), (8.30, 8.6, 0.22), p["plat_granite"])
    st.box((0.0, 35.2, 0.18), (5.40, 2.6, 0.36), p["plat_granite"])
    st.box((1.20, 44.5, 0.06), (6.20, 4.2, 0.12), p["plat_granite"])
    st.box((1.35, 38.2, 0.224), (0.32, 8.2, 0.008), p["plat_edge"])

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

    for by_i in (-20.0, -8.0, 4.0, 13.0):
        st.box((0.0, by_i, 1.45), (0.22, 2.10, 1.65), p["brt_kiosk_dark"])
        st.box((0.0, by_i, 1.52), (0.26, 1.90, 1.25), p["lightbox_white"])
        st.box((0.0, by_i + 2.8, 0.62), (0.95, 2.20, 0.08), p["brg_rail"])
        st.box((-0.32, by_i + 2.8, 0.48), (0.08, 1.80, 0.24), p["brt_kiosk_dark"])
        st.box((0.32, by_i + 2.8, 0.48), (0.08, 1.80, 0.24), p["brt_kiosk_dark"])

    for cy in (-25.5, -17.0, -8.5, 0.0, 8.5, 17.0):
        for side in (-1.0, 1.0):
            st.cylinder((side * 1.92, cy, 0.36), (side * 1.92, cy, 5.18), 0.145, p["brt_col_blue"], segments=12)
            st.beam((side * 1.92, cy, 5.06), (side * 3.45, cy, 4.46), 0.032, 0.032, p["brg_rail"])
            st.beam((side * 1.92, cy, 5.06), (side * 0.45, cy, 4.46), 0.028, 0.028, p["brg_rail"])
        st.box((0.0, cy, 4.18), (7.10, 0.22, 0.20), p["brt_kiosk_dark"])

    st.box((0.0, -4.95, 4.35), (7.50, 47.1, 0.12), p["brt_roof_soffit"])
    st.box((0.0, -4.95, 4.44), (7.64, 47.3, 0.08), p["brt_roof_top"])
    for side in (-1.0, 1.0):
        st.box((side * 3.79, -4.95, 4.39), (0.08, 47.3, 0.18), p["brt_roof_fascia"])
        st.box((side * 1.35, -4.95, 4.28), (0.14, 45.0, 0.03), p["lightbox_white"])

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
    mast_ys = (
        -10968.0, -10922.0, -10876.0, -10830.0, -10784.0, -10738.0, -10692.0,
        -10648.0, -10610.0, -10572.0, -10536.5, -10505.5, -10468.0, -10425.0,
        -10378.0, -10330.0, -10282.0, -10234.0, -10186.0, -10138.0, -10092.0, -10048.0, -10006.0,
    )
    for wy in mast_ys:
        em_cx = interp_cx(CX_EAST_MAIN, wy)
        wm_cx = interp_cx(CX_WEST_MAIN, wy)
        cx_world = (em_cx - 6.05) if (-10655.0 <= wy <= -10500.0) else (0.5 * (wm_cx + 5.5 + em_cx - 5.5))
        mx, my = w2l(cx_world, wy)
        near_bridge = abs(wy - (-10521.0)) < 20.0
        z_arm = 5.42 if near_bridge else 6.18
        z_wire = 5.06 if near_bridge else 5.56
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


def _build_pedestrian_overpass_and_signs(root, p):
    wy_brg = -10521.0
    es_outer_brg = interp_cx(CX_EAST_SERVICE, wy_brg) + 0.5 * W_EAST_SERVICE
    wx_west = -5211.0
    wx_east = es_outer_brg + 3.45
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

    for wx_pier in (-5208.5, -5198.2, -5182.8, -5171.2, east_div_cx(wy_brg), es_outer_brg + 2.25):
        px, py = w2l(wx_pier, wy_brg)
        root.cylinder((px, py, -0.05), (px, py, 5.20), 0.44, p["brg_conc"], segments=14)
        root.box((px, py, 5.02), (1.20, 3.15, 0.40), p["brg_conc_dk"])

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

    rx_w_top = es_outer_brg + 2.25
    rx_w_bot = interp_cx(CX_EAST_SERVICE, -10563.0) + 0.5 * W_EAST_SERVICE + 2.45
    rx0_l, ry_bot = w2l(rx_w_bot, -10563.0)
    rx1_l, ry_top = w2l(rx_w_top, -10522.8)
    root.beam((rx0_l, ry_bot, 0.45), (rx1_l, ry_top, 5.58), 2.20, 0.56, p["brg_conc"])
    for side_r in (-1.02, 1.02):
        root.beam((rx0_l + side_r, ry_bot, 1.18), (rx1_l + side_r, ry_top, 6.32), 0.06, 0.06, p["brg_rail"])
    for ky_p in (-10550.0, -10536.5):
        u_p = (-10563.0 - ky_p) / (-10563.0 - (-10522.8))
        rpx = rx0_l + u_p * (rx1_l - rx0_l)
        _, rpy = w2l(0.0, ky_p)
        rz_top = 0.45 + u_p * 5.13
        root.cylinder((rpx, rpy, -0.05), (rpx, rpy, max(0.6, rz_top - 0.25)), 0.28, p["brg_conc"], segments=10)

    wx_st, wy_st0 = w2l(-5209.6, -10542.0)
    _, wy_st1 = w2l(-5209.6, -10522.8)
    root.beam((wx_st, wy_st0, 0.40), (wx_st, wy_st1, 5.62), 2.20, 0.62, p["brg_stair_red"])
    root.beam((wx_st + 1.02, wy_st0, 1.08), (wx_st + 1.02, wy_st1, 6.28), 0.05, 0.05, p["brg_rail"])

    sb_wx, sb_wy = -5160.8, wy_brg - 1.98
    _box_w(root, sb_wx - 2.45, sb_wx + 2.45, sb_wy - 0.08, sb_wy, 5.55, 7.65, p["sign_blue"])
    _box_w(root, sb_wx - 2.50, sb_wx + 2.50, sb_wy - 0.04, sb_wy + 0.06, 5.50, 7.70, p["brg_rail"])
    sx_l, sy_l = w2l(sb_wx, sb_wy - 0.10)
    root.text_3d("↑ ↑ ↑ ↑ ↱", (sx_l, sy_l, 6.55), 0.86, p["sign_white"], local_yaw=0.0, max_width=4.4, bold=True, depth=0.04)

    dx_s, dy_s = w2l(east_div_cx(-10564.2), -10564.2)
    root.cylinder((dx_s, dy_s, -0.04), (dx_s, dy_s, 3.85), 0.065, p["brg_rail"], segments=8)
    root.box((dx_s, dy_s - 0.06, 3.10), (1.10, 0.06, 1.55), p["sign_cyan"])
    root.text_3d("辅路 ↱", (dx_s, dy_s - 0.10, 3.15), 0.34, p["sign_white"], local_yaw=0.0, max_width=0.98, bold=True, depth=0.03)

    # `F01-BK` verified Main-Road Entrance Sign (`南苑路 入口 ENTRANCE ↖`) + overhead cantilever blue lane-allocation gantry
    ex_l, ey_l = w2l(east_div_cx(-10074.4), -10074.4)
    root.cylinder((ex_l, ey_l, 0.05), (ex_l, ey_l, 3.95), 0.062, p["brg_rail"], segments=8)
    root.box((ex_l, ey_l - 0.06, 3.56), (1.02, 0.06, 0.44), p["sign_white"])
    root.text_3d("南苑路", (ex_l, ey_l - 0.10, 3.58), 0.20, p["sign_red"], local_yaw=0.0, max_width=0.88, bold=True, depth=0.02)
    root.box((ex_l, ey_l - 0.06, 2.95), (1.02, 0.06, 0.72), p["sign_blue"])
    root.text_3d("入口 ↖", (ex_l, ey_l - 0.10, 3.00), 0.24, p["sign_white"], local_yaw=0.0, max_width=0.90, bold=True, depth=0.02)
    root.box((ex_l, ey_l - 0.06, 2.38), (1.02, 0.06, 0.38), p["sign_white"])
    for sx_c in (-0.25, 0.25):
        root.cylinder((ex_l + sx_c, ey_l - 0.095, 2.38), (ex_l + sx_c, ey_l - 0.075, 2.38), 0.13, p["sign_red"], segments=12)

    cx_g, cy_g = w2l(east_div_cx(-10071.2), -10071.2)
    root.cylinder((cx_g, cy_g, 0.05), (cx_g, cy_g, 5.75), 0.095, p["brg_rail"], segments=10, r2=0.080)
    root.beam((cx_g, cy_g, 5.56), (cx_g + 5.20, cy_g, 5.56), 0.08, 0.08, p["brg_rail"])
    root.beam((cx_g, cy_g, 5.18), (cx_g + 5.20, cy_g, 5.18), 0.06, 0.06, p["brg_rail"])
    root.box((cx_g + 2.35, cy_g - 0.06, 5.36), (1.18, 0.06, 0.96), p["sign_blue"])
    root.text_3d("机动车", (cx_g + 2.35, cy_g - 0.10, 5.36), 0.24, p["sign_white"], local_yaw=0.0, max_width=1.0, bold=True, depth=0.02)
    root.box((cx_g + 3.68, cy_g - 0.06, 5.36), (1.18, 0.06, 0.96), p["sign_blue"])
    root.text_3d("非机动车", (cx_g + 3.68, cy_g - 0.10, 5.36), 0.22, p["sign_white"], local_yaw=0.0, max_width=1.05, bold=True, depth=0.02)

    gx_l, gy_l = w2l(east_div_cx(-10032.0), -10032.0)
    root.box((gx_l, gy_l, 0.08), (0.38, 0.38, 0.22), p["res_plinth"])
    root.cylinder((gx_l, gy_l, 0.16), (gx_l, gy_l, 6.60), 0.14, p["brg_rail"], segments=10, r2=0.115)
    root.beam((gx_l, gy_l, 6.20), (gx_l - 7.4, gy_l, 6.20), 0.14, 0.14, p["brg_rail"])
    root.box((gx_l - 4.1, gy_l - 0.08, 5.95), (4.60, 0.08, 2.05), p["sign_blue"])
    root.text_3d("↑ 南四环  大红门", (gx_l - 4.1, gy_l - 0.14, 6.32), 0.34, p["sign_white"], local_yaw=0.0, max_width=4.2, bold=True, depth=0.03)
    root.text_3d("通久路  久敬庄路 →", (gx_l - 4.1, gy_l - 0.14, 5.56), 0.30, p["sign_white"], local_yaw=0.0, max_width=4.2, bold=True, depth=0.03)

    # Southbound West Main cantilever lane-guide gantry (`F01-TL-F` background right-center at `Y = -10428`)
    wg_x, wg_y = w2l(west_div_cx(-10428.0), -10428.0)
    root.box((wg_x, wg_y, 0.08), (0.40, 0.40, 0.22), p["res_plinth"])
    root.cylinder((wg_x, wg_y, 0.16), (wg_x, wg_y, 6.55), 0.14, p["brg_rail"], segments=10, r2=0.115)
    root.beam((wg_x, wg_y, 6.22), (wg_x + 7.2, wg_y, 6.22), 0.14, 0.14, p["brg_rail"])
    root.box((wg_x + 4.0, wg_y + 0.08, 5.98), (4.50, 0.08, 1.85), p["sign_blue"])
    root.text_3d("↑ ↑ ↑ ↑  南五环", (wg_x + 4.0, wg_y + 0.14, 6.02), 0.34, p["sign_white"], local_yaw=math.pi, max_width=4.1, bold=True, depth=0.03)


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
    white_stair_bands: bool = False,
):
    z_ground = 3.60 if (with_shops or podium_shop) else 0.45
    fh = 2.90
    z_top = z_ground + n_floors * fh
    face_east = wx1 < -5185.0

    _box_w(root, wx0, wx1, wy0, wy1, 0.0, 0.45, p["res_plinth"])
    ym = 0.5 * (wy0 + wy1)
    if not with_shops and not podium_shop and not face_east:
        _box_w(root, wx0 - 1.15, wx0 + 0.05, ym - 2.4, ym + 2.4, 0.13, 0.28, p["plat_granite"])
        _box_w(root, wx0 - 1.35, wx0 + 0.10, ym - 2.5, ym + 2.5, 3.35, 3.55, p["shop_frame"])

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
                sx_t, sy_t = w2l(wx0 - 0.12, ym)
                root.text_3d(sign_label, (sx_t, sy_t, z_ground - 0.42), 0.32, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=min(10.0, wy1 - wy0 - 2.0), bold=True, depth=0.02)

    _box_w(root, wx0 + 0.15, wx1 - 0.15, wy0 + 0.12, wy1 - 0.12, z_ground, z_top, p[body_key])
    if gable_key:
        if face_east:
            _box_w(root, wx1 - 3.4, wx1, wy0, wy1, z_ground, z_top + 0.35, p[gable_key])
        else:
            _box_w(root, wx0, wx0 + 3.4, wy0, wy1, z_ground, z_top + 0.35, p[gable_key])
    gx = wx1 + 0.20 if face_east else wx0 - 0.20
    if white_stair_bands:
        for sb_y in (wy0 + 0.28 * (wy1 - wy0), wy0 + 0.72 * (wy1 - wy0)):
            _box_w(root, wx0 - 0.34, wx0 + 1.25, sb_y - 1.55, sb_y + 1.55, z_ground, z_top + 0.30, p["res_white"])
        for sb_x in (wx0 + 0.28 * (wx1 - wx0), wx0 + 0.68 * (wx1 - wx0)):
            _box_w(root, sb_x - 1.85, sb_x + 1.85, wy1 - 1.2, wy1 + 0.35, z_ground, z_top + 0.30, p["res_white"])
    else:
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
            if abs(wy_w - ym) < 1.1 and not white_stair_bands:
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


def _build_f01_tl_west_railway(root, p) -> None:
    """`F01-TL` West-side railway crossing warning signals, West divider anchors, sidewalk bollards & West rail-spur gate (`BD_009 F01-TL-F/R`)."""
    def ws_out(wy: float) -> float:
        return interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE

    wy_rail_wdiv = rail_wy_at_wx(west_div_cx(-10358.0))
    wy_rail_ws = rail_wy_at_wx(ws_out(-10358.0))
    wy_rail_ediv = rail_wy_at_wx(east_div_cx(-10360.0))

    # 1. Twin railway X-crossbuck + 3-lamp flashing signal posts on the West Main-Service Divider south & north noses (`F01-TL-F` & `F01-TL-R`)
    _build_railway_signal_post(root, p, west_div_cx(wy_rail_wdiv - 4.7), wy_rail_wdiv - 4.7, face_sign=-1.0, with_ladder=False)
    _build_railway_signal_post(root, p, west_div_cx(wy_rail_wdiv + 4.7), wy_rail_wdiv + 4.7, face_sign=1.0, with_ladder=False)
    # Overhead auxiliary crossarm truss behind the northern West-divider signal (`F01-TL-R` center-left)
    tx_n, ty_n = w2l(west_div_cx(wy_rail_wdiv + 6.4), wy_rail_wdiv + 6.4)
    root.cylinder((tx_n, ty_n, 0.15), (tx_n, ty_n, 5.20), 0.072, p["brg_rail"], segments=8)
    root.beam((tx_n - 1.35, ty_n, 4.95), (tx_n + 1.35, ty_n, 4.95), 0.06, 0.06, p["brg_rail"])
    root.box((tx_n + 0.55, ty_n + 0.05, 4.95), (1.35, 0.05, 0.72), p["res_trim"])

    # 2. West Sidewalk railway X-crossbuck signal post with steel ladder (`F01-TL-R` far-left), pedestrian bypass guardrails & bollards
    _build_railway_signal_post(
        root,
        p,
        ws_out(wy_rail_ws + 4.8) - 0.86,
        wy_rail_ws + 4.8,
        face_sign=1.0,
        with_ladder=True,
        ladder_dx=-0.52,
    )
    for dy_bol in (-7.2, -5.2, 5.2, 7.2):
        wy_b = wy_rail_ws + dy_bol
        bx_w, by_w = w2l(ws_out(wy_b) - 0.55, wy_b)
        root.cylinder((bx_w, by_w, 0.15), (bx_w, by_w, 0.90), 0.058, p["rail_hood_blk"], segments=10)
        root.cylinder((bx_w, by_w, 0.71), (bx_w, by_w, 0.79), 0.061, p["sign_white"], segments=10)

    # Outer pedestrian bypass funneling guardrails & `"小心火车 · 人行平交"` sign (`西侧道口外缘与人行绕行`, `ws_out - 4.45 .. ws_out - 7.80`)
    for sgn_by in (-1.0, 1.0):
        x_by0, y_by0 = w2l(ws_out(wy_rail_ws) - 4.45, wy_rail_ws + sgn_by * 1.95)
        x_by1, y_by1 = w2l(ws_out(wy_rail_ws) - 7.85, wy_rail_ws + sgn_by * 2.15)
        root.beam((x_by0, y_by0, 0.96), (x_by1, y_by1, 0.96), 0.05, 0.05, p["brt_trim_gold"])
        root.beam((x_by0, y_by0, 0.48), (x_by1, y_by1, 0.48), 0.04, 0.04, p["rail_hood_blk"])
        for kb_p in range(4):
            ub = kb_p / 3.0
            px_b = x_by0 + ub * (x_by1 - x_by0)
            py_b = y_by0 + ub * (y_by1 - y_by0)
            root.cylinder((px_b, py_b, 0.03), (px_b, py_b, 1.00), 0.032, p["brt_trim_gold"] if kb_p % 2 == 0 else p["rail_hood_blk"], segments=8)
    ws_sg_x, ws_sg_y = w2l(ws_out(wy_rail_ws + 4.3) - 3.35, wy_rail_ws + 4.3)
    root.cylinder((ws_sg_x, ws_sg_y, 0.14), (ws_sg_x, ws_sg_y, 2.35), 0.038, p["cat_steel"], segments=8)
    root.box((ws_sg_x, ws_sg_y, 2.02), (0.78, 0.05, 0.48), p["sign_white"])
    root.box((ws_sg_x, ws_sg_y + 0.028, 2.16), (0.72, 0.01, 0.16), p["sign_red"])
    root.text_3d("铁路道口 · 行人慢行", (ws_sg_x, ws_sg_y + 0.04, 1.98), 0.10, p["rail_hood_blk"], local_yaw=math.pi, max_width=0.70, bold=True, depth=0.012)

    # 3. East Main-Service Divider tall red-white warning end posts flanking the bollard clusters (`F01-TL-R` far right)
    for dy_ed in (-4.95, 4.95):
        wy_ed = wy_rail_ediv + dy_ed
        ex_p, ey_p = w2l(east_div_cx(wy_ed), wy_ed)
        for bi in range(6):
            za = 0.08 + bi * 0.18
            root.cylinder((ex_p, ey_p, za), (ex_p, ey_p, za + 0.18), 0.058, p["sign_red"] if bi % 2 == 0 else p["sign_white"], segments=10)

    # 4. West-Side Open Fence / Wall & Recessed Railway Spur Gate (`Y = -10482 .. -10310`, matching `F01-TL-F/R` wooded west edge)
    spur_s, spur_n = wy_rail_ws - 4.2, wy_rail_ws + 4.2
    for seg_y0, seg_y1 in ((-10482.0, spur_s), (spur_n, -10310.0)):
        yc = seg_y0
        step_w = 5.4
        while yc + step_w <= seg_y1 + 0.01:
            yn = min(seg_y1, yc + step_w)
            x0, y0 = w2l(ws_out(yc) - 3.72, yc)
            x1, y1 = w2l(ws_out(yn) - 3.72, yn)
            root.beam((x0, y0, 0.34), (x1, y1, 0.34), 0.34, 0.42, p["jm_stone_base"])
            root.box((x0, y0, 1.06), (0.42, 0.42, 1.84), p["res_sand"])
            root.beam((x0, y0, 1.82), (x1, y1, 1.82), 0.05, 0.05, p["jm_dark_fence"])
            root.beam((x0, y0, 0.64), (x1, y1, 0.64), 0.05, 0.05, p["jm_dark_fence"])
            for kp in range(1, 8):
                u = kp / 8.0
                px, py = x0 + u * (x1 - x0), y0 + u * (y1 - y0)
                root.cylinder((px, py, 0.56), (px, py, 1.85), 0.016, p["jm_dark_fence"], segments=6)
            yc += step_w

    # Recessed West railway-spur return wing walls, brick piers, lattice steel double gate & guard cabin (`ws_outer - 8.2 m`)
    wx_rg = ws_out(wy_rail_ws) - 8.20
    wy_rg = rail_wy_at_wx(wx_rg)
    for sgn_w in (-1.0, 1.0):
        wy_ret_w = wy_rail_ws + sgn_w * 4.2
        rx_a, ry_a = w2l(ws_out(wy_ret_w) - 3.72, wy_ret_w)
        rx_b, ry_b = w2l(wx_rg, wy_rg + sgn_w * 3.4)
        root.beam((rx_a, ry_a, 0.34), (rx_b, ry_b, 0.34), 0.34, 0.42, p["jm_stone_base"])
        root.beam((rx_a, ry_a, 1.82), (rx_b, ry_b, 1.82), 0.05, 0.05, p["jm_dark_fence"])
        root.beam((rx_a, ry_a, 0.64), (rx_b, ry_b, 0.64), 0.05, 0.05, p["jm_dark_fence"])
        for kp_w in range(1, 7):
            uw = kp_w / 7.0
            root.cylinder((rx_a + uw * (rx_b - rx_a), ry_a + uw * (ry_b - ry_a), 0.56), (rx_a + uw * (rx_b - rx_a), ry_a + uw * (ry_b - ry_a), 1.85), 0.016, p["jm_dark_fence"], segments=6)
    for gy_p in (wy_rg - 3.4, wy_rg + 3.4):
        px, py = w2l(wx_rg, gy_p)
        root.box((px, py, 1.28), (0.58, 0.58, 2.32), p["jm_pink_pier"])
        root.box((px, py, 2.50), (0.68, 0.68, 0.12), p["bk_coping"])
    gx_s, gy_s = w2l(wx_rg, wy_rg - 3.1)
    gx_n, gy_n = w2l(wx_rg, wy_rg + 3.1)
    root.beam((gx_s, gy_s, 1.92), (gx_n, gy_n, 1.92), 0.06, 0.06, p["jm_dark_fence"])
    root.beam((gx_s, gy_s, 0.42), (gx_n, gy_n, 0.42), 0.06, 0.06, p["jm_dark_fence"])
    for kp in range(1, 16):
        u = kp / 16.0
        px, py = gx_s + u * (gx_n - gx_s), gy_s + u * (gy_n - gy_s)
        root.cylinder((px, py, 0.36), (px, py, 1.96), 0.018, p["jm_iron_gate"], segments=6)
    _box_w(root, wx_rg - 4.6, wx_rg - 0.8, wy_rg - 7.8, wy_rg - 4.2, 0.14, 3.05, p["res_ivory"])
    _box_w(root, wx_rg - 4.8, wx_rg - 0.6, wy_rg - 8.0, wy_rg - 4.0, 3.05, 3.24, p["bk_coping"])


def _build_f01_jm_segment(root, p) -> None:
    """`F01-JM` East-side open iron-fence + rear 6-storey pink-brick residences, salmon-pink wall with stepped pink-brick
    piers & iron gate, and railway spur level-crossing warning signals (`Y = -10514 .. -10305`)."""
    def es_out(wy: float) -> float:
        return interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE

    yc = -10514.0
    step_f = 5.4
    while yc + step_f <= -10396.0:
        x0, y0 = w2l(es_out(yc) + 3.65, yc)
        x1, y1 = w2l(es_out(yc + step_f) + 3.65, yc + step_f)
        root.beam((x0, y0, 0.36), (x1, y1, 0.36), 0.36, 0.44, p["jm_stone_base"])
        root.box((x0, y0, 1.10), (0.44, 0.44, 1.92), p["jm_pink_pier"])
        root.beam((x0, y0, 1.88), (x1, y1, 1.88), 0.05, 0.05, p["jm_dark_fence"])
        root.beam((x0, y0, 0.66), (x1, y1, 0.66), 0.05, 0.05, p["jm_dark_fence"])
        for kp in range(1, 9):
            u = kp / 9.0
            px, py = x0 + u * (x1 - x0), y0 + u * (y1 - y0)
            root.cylinder((px, py, 0.58), (px, py, 1.92), 0.016, p["jm_dark_fence"], segments=6)
        yc += step_f

    for by0, by1, setback_m in ((-10506.0, -10456.0, 11.6), (-10446.0, -10398.5, 12.2)):
        wx0 = es_out(0.5 * (by0 + by1)) + setback_m
        _build_residential_slab(
            root,
            p,
            wx0,
            wx0 + 46.0,
            by0,
            by1,
            n_floors=6,
            body_key="res_pink_brick",
            gable_key="res_coral",
            white_stair_bands=True,
        )

    gate_s, gate_n = -10381.3, -10376.7
    for seg_y0, seg_y1 in ((-10396.0, gate_s), (gate_n, -10364.2)):
        n_bays = max(2, int(round((seg_y1 - seg_y0) / 4.2)))
        dy_b = (seg_y1 - seg_y0) / n_bays
        for bi in range(n_bays):
            ya, yb = seg_y0 + bi * dy_b, seg_y0 + (bi + 1) * dy_b
            xa, ya_l = w2l(es_out(ya) + 3.65, ya)
            xb, yb_l = w2l(es_out(yb) + 3.65, yb)
            txa, _ = w2l(es_out(ya) + 3.18, ya)
            txb, _ = w2l(es_out(yb) + 3.18, yb)
            root.beam((txa, ya_l, 0.34), (txb, yb_l, 0.34), 0.52, 0.42, p["jm_stone_base"])
            root.beam((xa, ya_l, 0.72), (xb, yb_l, 0.72), 0.30, 0.42, p["jm_pink_pier"])
            root.beam((xa, ya_l, 1.72), (xb, yb_l, 1.72), 0.26, 1.62, p["jm_salmon_wall"])
            root.beam((xa, ya_l, 2.57), (xb, yb_l, 2.57), 0.34, 0.10, p["jm_pink_pier"])
            if bi > 0:
                root.box((xa, ya_l, 1.56), (0.38, 0.38, 2.10), p["jm_salmon_wall"])

    for wy_pier in (gate_s, gate_n):
        px, py = w2l(es_out(wy_pier) + 3.65, wy_pier)
        root.box((px, py, 1.42), (0.64, 0.64, 2.56), p["jm_pink_pier"])
        root.box((px, py, 2.75), (0.74, 0.74, 0.12), p["jm_pink_pier"])
        root.box((px, py, 2.86), (0.54, 0.54, 0.11), p["jm_pink_pier"])
        root.box((px, py, 2.96), (0.34, 0.34, 0.10), p["jm_pink_pier"])

    gs_x, gs_y = w2l(es_out(gate_s) + 3.85, gate_s + 0.25)
    gn_x, gn_y = w2l(es_out(gate_n) + 3.85, gate_n - 0.25)
    gm_x, gm_y = 0.5 * (gs_x + gn_x), 0.5 * (gs_y + gn_y)
    root.beam((gs_x, gs_y, 1.34), (gm_x, gm_y - 0.03, 1.34), 0.08, 2.16, p["jm_iron_gate"])
    root.beam((gm_x, gm_y + 0.03, 1.34), (gn_x, gn_y, 1.34), 0.08, 2.16, p["jm_iron_gate"])
    root.box((gm_x - 0.05, gm_y, 1.34), (0.04, 0.14, 2.18), p["jm_dark_fence"])

    bw_x0 = es_out(-10384.0) + 6.2
    _box_w(root, bw_x0, bw_x0 + 9.5, -10391.5, -10374.5, 0.14, 3.18, p["res_white"])
    _box_w(root, bw_x0 - 0.3, bw_x0 + 9.8, -10391.8, -10374.2, 3.18, 3.36, p["res_plinth"])

    for side_s, wy_off in ((-1.0, -4.6), (1.0, 4.6)):
        wx_sig = es_out(RAIL_CROSSING_Y + wy_off) + 0.72
        wy_sig = rail_wy_at_wx(wx_sig) + wy_off
        _build_railway_signal_post(root, p, wx_sig, wy_sig, face_sign=side_s, with_ladder=True, ladder_dx=0.55)

        bx_p, by_p = w2l(wx_sig - 0.12, wy_sig + side_s * 3.2)
        root.cylinder((bx_p, by_p, 0.14), (bx_p, by_p, 0.92), 0.065, p["rail_hood_blk"], segments=10)
        root.cylinder((bx_p, by_p, 0.72), (bx_p, by_p, 0.80), 0.068, p["sign_white"], segments=10)
        fx_p, fy_p = w2l(wx_sig + 0.25, wy_sig + side_s * 1.8)
        root.cylinder((fx_p, fy_p, 0.14), (fx_p, fy_p, 6.20), 0.075, p["brg_rail"], segments=8, r2=0.055)
        root.beam((fx_p, fy_p, 6.18), (fx_p - 0.65, fy_p, 6.38), 0.05, 0.05, p["brg_rail"])
        root.box((fx_p - 0.72, fy_p, 6.36), (0.34, 0.22, 0.14), p["rail_hood_blk"])

    # East Street Wall Railway-Spur Return Wing Walls, Stepped Pink-Brick Piers, Recessed Iron Gate & Duty Room (`沿横轨核东侧街墙`, `F01-TL-R` & `F01-JM-F/R`!)
    es_rg_x = es_out(RAIL_CROSSING_Y) + 8.15
    es_rg_y = rail_wy_at_wx(es_rg_x)
    for wy_c_e, wy_g_e in ((-10364.2, es_rg_y - 3.6), (-10355.6, es_rg_y + 3.6)):
        wx_c_e = es_out(wy_c_e) + 3.65
        cx_l, cy_l = w2l(wx_c_e, wy_c_e)
        gx_l, gy_l = w2l(es_rg_x, wy_g_e)
        # Stepped pink-brick corner & gate piers matching `F01-JM`!
        for px_e, py_e in ((cx_l, cy_l), (gx_l, gy_l)):
            root.box((px_e, py_e, 1.44), (0.64, 0.64, 2.60), p["jm_pink_pier"])
            root.box((px_e, py_e, 2.79), (0.74, 0.74, 0.12), p["jm_pink_pier"])
            root.box((px_e, py_e, 2.90), (0.54, 0.54, 0.10), p["jm_pink_pier"])
        root.beam((cx_l, cy_l, 0.44), (gx_l, gy_l, 0.44), 0.30, 0.60, p["jm_stone_base"])
        root.beam((cx_l, cy_l, 1.76), (gx_l, gy_l, 1.76), 0.24, 2.04, p["jm_salmon_wall"])
        root.beam((cx_l, cy_l, 2.82), (gx_l, gy_l, 2.82), 0.32, 0.10, p["jm_pink_pier"])
    eg_s_x, eg_s_y = w2l(es_rg_x, es_rg_y - 3.3)
    eg_n_x, eg_n_y = w2l(es_rg_x, es_rg_y + 3.3)
    eg_m_x, eg_m_y = 0.5 * (eg_s_x + eg_n_x), 0.5 * (eg_s_y + eg_n_y)
    root.beam((eg_s_x, eg_s_y, 1.38), (eg_m_x, eg_m_y - 0.04, 1.38), 0.08, 2.24, p["jm_iron_gate"])
    root.beam((eg_m_x, eg_m_y + 0.04, 1.38), (eg_n_x, eg_n_y, 1.38), 0.08, 2.24, p["jm_iron_gate"])
    _box_w(root, es_rg_x + 0.8, es_rg_x + 7.2, es_rg_y + 4.1, es_rg_y + 9.6, 0.14, 3.22, p["res_white"])
    _box_w(root, es_rg_x + 0.6, es_rg_x + 7.4, es_rg_y + 3.9, es_rg_y + 9.8, 3.22, 3.40, p["res_plinth"])

    yc = -10355.6
    while yc + 4.8 <= -10305.0:
        xa, ya_l = w2l(es_out(yc) + 3.65, yc)
        xb, yb_l = w2l(es_out(yc + 4.8) + 3.65, yc + 4.8)
        root.beam((xa, ya_l, 0.44), (xb, yb_l, 0.44), 0.30, 0.60, p["jm_stone_base"])
        root.beam((xa, ya_l, 1.78), (xb, yb_l, 1.78), 0.24, 2.08, p["jm_salmon_wall"])
        root.beam((xa, ya_l, 2.86), (xb, yb_l, 2.86), 0.32, 0.10, p["bk_coping"])
        root.box((xa, ya_l, 1.50), (0.36, 0.36, 2.74), p["jm_pink_pier"])
        yc += 4.8


def _build_f01_bk_segment(root, p) -> None:
    """`F01-BK` tall light-beige ceramic-tile compound wall with dark brick dado, relief medallions, 90° entrance return,
    recessed bright royal-blue double metal gate, stone/steel bollards, and set-back park buildings (`Y = -10305 .. -10006`)."""
    def es_out(wy: float) -> float:
        return interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE

    wall_off = 3.72

    def _beige_wall_run(wy0: float, wy1: float) -> None:
        n_bays = max(2, int(round((wy1 - wy0) / 5.2)))
        dy = (wy1 - wy0) / n_bays
        for bi in range(n_bays):
            ya, yb = wy0 + bi * dy, wy0 + (bi + 1) * dy
            xa, ya_l = w2l(es_out(ya) + wall_off, ya)
            xb, yb_l = w2l(es_out(yb) + wall_off, yb)
            xm, ym_l = 0.5 * (xa + xb), 0.5 * (ya_l + yb_l)
            root.beam((xa, ya_l, 0.44), (xb, yb_l, 0.44), 0.32, 0.62, p["bk_dado_dark"])
            root.beam((xa, ya_l, 1.90), (xb, yb_l, 1.90), 0.26, 2.30, p["bk_tile_beige"])
            root.beam((xa, ya_l, 3.10), (xb, yb_l, 3.10), 0.34, 0.10, p["bk_coping"])
            root.box((xa, ya_l, 1.62), (0.38, 0.36, 2.98), p["bk_tile_beige"])
            root.box((xa, ya_l, 0.44), (0.40, 0.38, 0.62), p["bk_dado_dark"])
            if bi % 2 == 0:
                root.box((xm - 0.15, ym_l, 1.96), (0.06, 1.55, 0.82), p["bk_relief"])
                root.box((xm - 0.17, ym_l, 1.96), (0.04, 1.10, 1.10), p["bk_relief"])
            else:
                root.box((xm - 0.14, ym_l, 1.96), (0.05, 0.72, 0.52), p["bk_relief"])

    _beige_wall_run(-10305.0, -10190.0)
    gx_c = es_out(-10184.0) + wall_off + 1.8
    _box_w(root, gx_c, gx_c + 4.8, -10189.2, -10183.0, 0.14, 2.88, p["sign_white"])
    _box_w(root, gx_c - 0.1, gx_c + 4.9, -10189.3, -10182.9, 2.88, 3.00, p["brt_col_blue"])
    _beige_wall_run(-10178.0, F01_BK_GATE_Y0)
    _beige_wall_run(F01_BK_GATE_Y1, -10006.0)

    ret_depth = 8.90
    for wy_ret in (F01_BK_GATE_Y0, F01_BK_GATE_Y1):
        wx_w = es_out(wy_ret) + wall_off
        wx_e = wx_w + ret_depth
        xa, ya_l = w2l(wx_w, wy_ret)
        xb, yb_l = w2l(wx_e, wy_ret)
        root.beam((xa, ya_l, 0.44), (xb, yb_l, 0.44), 0.32, 0.62, p["bk_dado_dark"])
        root.beam((xa, ya_l, 1.90), (xb, yb_l, 1.90), 0.26, 2.30, p["bk_tile_beige"])
        root.beam((xa, ya_l, 3.10), (xb, yb_l, 3.10), 0.34, 0.10, p["bk_coping"])
        xm_r = 0.5 * (xa + xb)
        root.box((xm_r, ya_l, 1.96), (1.45, 0.32, 0.86), p["bk_relief"])
        root.box((xa, ya_l, 1.62), (0.42, 0.42, 3.00), p["bk_tile_beige"])
        root.box((xa, ya_l, 0.44), (0.44, 0.44, 0.62), p["bk_dado_dark"])

    cx_sw, cy_sw = w2l(es_out(F01_BK_GATE_Y1) + wall_off - 0.55, F01_BK_GATE_Y1 - 0.35)
    root.cylinder((cx_sw, cy_sw, 0.14), (cx_sw, cy_sw, 2.65), 0.045, p["brg_rail"], segments=8)
    root.cylinder((cx_sw - 0.06, cy_sw, 1.72), (cx_sw + 0.04, cy_sw, 1.72), 0.26, p["sign_red"], segments=12)

    wx_gate = es_out(0.5 * (F01_BK_GATE_Y0 + F01_BK_GATE_Y1)) + wall_off + ret_depth - 0.15
    _box_w(root, wx_gate - 0.10, wx_gate + 0.10, F01_BK_GATE_Y0 + 0.15, F01_BK_GATE_Y1 - 0.15, 0.06, 3.02, p["bk_blue_gate"])
    n_ribs = 14
    for ri in range(n_ribs):
        yr = F01_BK_GATE_Y0 + 0.55 + ri * ((F01_BK_GATE_Y1 - F01_BK_GATE_Y0 - 1.1) / max(1, n_ribs - 1))
        _box_w(root, wx_gate - 0.14, wx_gate + 0.14, yr - 0.08, yr + 0.08, 0.08, 2.98, p["brt_blue_dk"])
    _box_w(root, wx_gate - 0.22, wx_gate - 0.11, F01_BK_GATE_Y1 - 2.6, F01_BK_GATE_Y1 - 0.4, 1.85, 2.45, p["sign_white"])
    px_t, py_t = w2l(wx_gate - 0.24, F01_BK_GATE_Y1 - 1.5)
    root.text_3d("诚盛德电商产业园", (px_t, py_t, 2.15), 0.20, p["brt_blue_dk"], local_yaw=-math.pi * 0.5, max_width=1.9, bold=True, depth=0.02)

    for kb_i, wy_st in enumerate((-10087.2, -10085.4, -10083.6, -10081.8, -10080.0)):
        wx_st = es_out(wy_st) + 3.45 - 0.52 * max(0, 2 - kb_i)
        sx_b, sy_b = w2l(wx_st, wy_st)
        root.box((sx_b, sy_b, 0.36), (0.48, 0.48, 0.44), p["bk_stone_block"])
    for wy_bol in (-10084.2, -10080.8, -10077.4, -10074.0, -10070.6):
        bx_s, by_s = w2l(es_out(wy_bol) + 0.52, wy_bol)
        root.cylinder((bx_s, by_s, 0.15), (bx_s, by_s, 0.88), 0.052, p["rail_hood_blk"], segments=10)
        root.cylinder((bx_s, by_s, 0.72), (bx_s, by_s, 0.79), 0.055, p["brt_trim_gold"], segments=10)

    np_x, np_y = w2l(es_out(-10071.5) + 0.68, -10071.5)
    root.cylinder((np_x, np_y, 0.15), (np_x, np_y, 2.55), 0.042, p["brg_rail"], segments=8)
    root.cylinder((np_x, np_y - 0.04, 2.42), (np_x, np_y + 0.04, 2.42), 0.28, p["sign_red"], segments=14)
    root.cylinder((np_x, np_y - 0.05, 2.42), (np_x, np_y + 0.05, 2.42), 0.21, p["sign_blue"], segments=14)

    for by0, by1, setback_m, nfl, bkey in (
        (-10286.0, -10218.0, 18.5, 4, "res_sand"),
        (-10172.0, -10112.0, 19.5, 4, "res_ivory"),
        (-10080.0, -10018.0, 18.0, 4, "res_sand"),
    ):
        wx0 = es_out(0.5 * (by0 + by1)) + setback_m
        _build_residential_slab(root, p, wx0, wx0 + 44.0, by0, by1, n_floors=nfl, body_key=bkey, gable_key="", podium_shop=False)


def _build_west_courtyard_wall(root, p, wy0: float, wy1: float) -> None:
    step = 5.5
    yc = wy0
    while yc + step <= wy1:
        x0 = interp_cx(CX_WEST_SERVICE, yc) - 7.5
        x1 = interp_cx(CX_WEST_SERVICE, yc + step) - 7.5
        px0, py0 = w2l(x0, yc)
        px1, py1 = w2l(x1, yc + step)
        root.box((px0, py0, 1.18), (0.42, 0.42, 2.15), p["res_sand"])
        root.beam((px0, py0, 0.35), (px1, py1, 0.35), 0.24, 0.42, p["res_plinth"])
        root.beam((px0, py0, 1.32), (px1, py1, 1.32), 0.12, 1.55, p["res_ivory"])
        yc += step


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_brt_island_station(root, p)
    _build_trolleybus_catenary(root, p)
    _build_pedestrian_overpass_and_signs(root, p)

    # 1. Foreground & Midground East-Side Heyi Dongli Residential & Retail Blocks (`S16_axis` & `BD_004 F01-BR-F/R`!)
    #    Retains all 3 registered `storefront_display` shops (`shop_base=1`, `blocked=0`)!
    _build_residential_slab(root, p, -5139.8, -5120.5, -10587.8, -10572.4, n_floors=2, with_shops=True, shop_base=1)
    _build_residential_slab(root, p, -5138.0, -5102.0, -10668.0, -10644.0, n_floors=5, podium_shop=True, fascia_mat=p["post_green"], sign_label="中国邮政 · 和义支局")
    _build_residential_slab(root, p, -5142.8, -5123.6, -10549.8, -10533.4, n_floors=2, body_key="res_ivory", gable_key="res_sand", podium_shop=True, fascia_mat=p["shop_ochre"], sign_label="和义便民生活超市")
    _build_residential_slab(root, p, -5137.5, -5095.0, -10570.5, -10554.8, n_floors=6, body_key="res_pink_brick", gable_key="res_coral", white_stair_bands=True)
    _build_residential_slab(root, p, -5118.5, -5048.5, -10533.6, -10519.0, n_floors=6, body_key="res_pink_brick", gable_key="res_coral", white_stair_bands=True)
    _build_residential_slab(root, p, -5116.0, -5047.5, -10603.0, -10588.3, n_floors=6, body_key="res_white", gable_key="res_sand")
    _build_residential_slab(root, p, -5115.0, -5038.0, -10637.2, -10622.5, n_floors=6, body_key="res_ivory", gable_key="res_coral")

    # 2. Differentiated Northern Regimes (`F01-TL` West railway, `F01-JM` `Y = -10514..-10305` & `F01-BK` `Y = -10305..-10006`)
    _build_f01_tl_west_railway(root, p)
    _build_f01_jm_segment(root, p)
    _build_f01_bk_segment(root, p)
    _build_west_courtyard_wall(root, p, -10106.0, -10052.0)

    # 3. West-Side Heyi Xili / Shijia Lijing Residential Blocks & Southern Context Blocks
    west_north_blocks = (
        (-5264.0, -5214.0, -10592.0, -10575.0, 6, "res_white", "res_coral", False),
        (-5266.0, -5216.0, -10548.0, -10531.0, 5, "res_ivory", "res_sand", True),
        (-5268.0, -5215.5, -10510.0, -10498.0, 2, "res_sand", "", True),
        (-5272.0, -5218.5, -10480.0, -10463.0, 6, "res_ivory", "res_coral", False),
        (-5275.0, -5221.0, -10440.0, -10423.0, 5, "res_grey", "res_sand", True),
        (-5278.0, -5224.0, -10400.0, -10383.0, 6, "res_white", "res_coral", False),
        (-5282.0, -5228.0, -10342.0, -10324.0, 5, "res_sand", "res_ivory", True),
        (-5286.0, -5231.0, -10290.0, -10272.0, 6, "res_ivory", "res_sand", False),
        (-5290.0, -5235.0, -10234.0, -10216.0, 4, "res_white", "", True),
        (-5292.0, -5238.0, -10188.0, -10164.0, 5, "res_sand", "res_ivory", True),
        (-5296.0, -5244.0, -10140.0, -10112.0, 4, "res_ivory", "", False),
        (-5298.0, -5246.0, -10036.0, -10009.0, 4, "res_sand", "", True),
        (-5385.0, -5342.0, -10298.0, -10214.0, 4, "res_ivory", "", False),
        (-5385.0, -5342.0, -10196.0, -10010.0, 4, "res_ivory", "", False),
    )
    for bx0, bx1, by0, by1, nfl, bkey, gkey, pshop in west_north_blocks:
        _build_residential_slab(root, p, bx0, bx1, by0, by1, n_floors=nfl, body_key=bkey, gable_key=gkey, podium_shop=pshop)

    for bx0, bx1, by0, by1, nfl, bkey, pshop in (
        (-5114.5, -5071.0, -10984.5, -10924.0, 4, "res_ivory", True),
        (-5126.0, -5078.0, -10885.0, -10862.0, 6, "res_white", True),
        (-5130.0, -5082.0, -10815.0, -10795.0, 5, "res_sand", False),
        (-5255.0, -5202.0, -10975.0, -10956.0, 6, "res_white", False),
        (-5258.0, -5206.0, -10882.0, -10862.0, 5, "res_ivory", True),
        (-5260.0, -5208.0, -10808.0, -10788.0, 6, "res_sand", False),
    ):
        _build_residential_slab(root, p, bx0, bx1, by0, by1, n_floors=nfl, body_key=bkey, podium_shop=pshop)
