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
        "brg_fascia_cream": ir.mat("NYB_L_BridgeFasciaCream", "#d8d1c5", kind="stone", rough=0.68),
        "brg_conc_dk": ir.mat("NYB_L_BridgeShadow", "#52555a", kind="stone", rough=0.78),
        "brg_soffit_shadow": ir.mat("NYB_L_BridgeSoffitShadow", "#35393f", kind="stone", rough=0.84),
        "brg_spandrel_grey": ir.mat("NYB_L_BridgeSpandrelGrey", "#9c9e9a", kind="stone", rough=0.76),
        "brg_wall_charcoal": ir.mat("NYB_L_BridgeCharcoalWall", "#2c333b", kind="paint", rough=0.66),
        "brg_cheek_bluegrey": ir.mat("NYB_L_BridgeCheekBlueGrey", "#8d9aa6", kind="stone", rough=0.64),
        "brg_door_grey": ir.mat("NYB_L_BridgeMaintDoor", "#6a737c", kind="metal", rough=0.45, metal=0.38),
        "brg_stair_red": ir.mat("NYB_L_BridgeTerracotta", "#a25b45", kind="plain", rough=0.70),
        "brg_rail": ir.mat("NYB_L_BridgeRail", "#a6adb5", kind="metal", rough=0.34, metal=0.66),
        "brt_sky_blue": ir.mat("NYB_L_BrtSkyBlue", "#1d6ec9", kind="paint", rough=0.31, metal=0.16),
        "brt_blue_cap": ir.mat("NYB_L_BrtBlueCap", "#2b7ed8", kind="paint", rough=0.29, metal=0.20),
        "brt_plinth_dk": ir.mat("NYB_L_BrtPlinthDark", "#67655f", kind="stone", rough=0.82),
        "brt_steel_dk": ir.mat("NYB_L_BrtSteelDark", "#2d353e", kind="metal", rough=0.44, metal=0.48),
        "brt_stainless": ir.mat("NYB_L_BrtStainless", "#aeb5bc", kind="metal", rough=0.32, metal=0.55),
        "brt_soffit_seam": ir.mat("NYB_L_BrtSoffitSeam", "#b6bec7", kind="metal", rough=0.42, metal=0.36),
        "brt_booth_clad": ir.mat("NYB_L_BrtBoothClad", "#9ca4ad", kind="metal", rough=0.38, metal=0.42),
        "brt_booth_interior": ir.mat("NYB_L_BrtBoothInterior", "#cfc5b4", kind="plain", rough=0.72),
        "brt_booth_ceil": ir.mat("NYB_L_BrtBoothCeil", "#f2e5cb", kind="plain", rough=0.36, emit=0.38),
        "brt_flap_red": ir.mat("NYB_L_BrtFlapRed", "#b8322b", kind="paint", rough=0.28),
        "brt_led_green": ir.mat("NYB_L_BrtLedGreen", "#2ea658", kind="plain", rough=0.30, emit=0.45),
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
    """Standard Beijing railway level-crossing X-crossbuck + 3-lamp signal post with two-tier concrete pedestal base & control cabinet
    (`F01-TL-F/R`, `Q35-TL-F/R` & `F01-JM-F/R`)."""
    sx, sy = w2l(wx, wy)
    # Two-tier precast concrete signal pedestal base (`信号基座`, `0.54 x 0.54 m` footing + `0.42 x 0.42 m` collar, `Z = -0.05..0.40 m`)
    root.box((sx, sy, 0.105), (0.54, 0.54, 0.31), p["brg_conc"])
    root.box((sx, sy, 0.31), (0.42, 0.42, 0.10), p["plat_granite"])
    root.box((sx, sy, 0.38), (0.28, 0.28, 0.04), p["cat_steel"])
    root.cylinder((sx, sy, -0.04), (sx, sy, 4.08), 0.092, p["sign_white"], segments=10)
    root.cylinder((sx, sy, 0.72), (sx, sy, 1.32), 0.096, p["brt_trim_gold"], segments=10)
    # Mast-mounted grey steel electrical junction cabinet on rear side (`Z = 1.24..1.72 m`)
    cab_dy = 0.15 if face_sign < 0 else -0.15
    root.box((sx, sy + cab_dy, 1.48), (0.30, 0.20, 0.46), p["ac_unit"])
    root.box((sx, sy + cab_dy, 1.72), (0.33, 0.23, 0.035), p["cat_steel"])
    if with_ladder:
        lx_b = sx + ladder_dx
        root.cylinder((lx_b, sy - 0.13, -0.02), (sx + (0.08 if ladder_dx > 0 else -0.08), sy - 0.13, 3.32), 0.017, p["cat_steel"], segments=6)
        root.cylinder((lx_b, sy + 0.13, -0.02), (sx + (0.08 if ladder_dx > 0 else -0.08), sy + 0.13, 3.32), 0.017, p["cat_steel"], segments=6)
        for rk in range(1, 9):
            ur = rk / 9.0
            rx_r = lx_b + ur * (sx + (0.08 if ladder_dx > 0 else -0.08) - lx_b)
            rz_r = -0.02 + ur * 3.34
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
    root.box((sx, sy + face_dy, 2.30), (0.68, 0.04, 0.44), p["sign_white"])
    root.box((sx, sy + face_dy * 0.92, 2.30), (0.70, 0.03, 0.46), p["rail_hood_blk"])
    yaw_txt = 0.0 if face_sign < 0 else math.pi
    root.text_3d("红灯停车", (sx, sy + face_dy * 1.45, 2.39), 0.115, p["rail_hood_blk"], local_yaw=yaw_txt, max_width=0.58, bold=True, depth=0.015)
    root.text_3d("灭灯勿抢", (sx, sy + face_dy * 1.45, 2.21), 0.115, p["sign_red"], local_yaw=yaw_txt, max_width=0.58, bold=True, depth=0.015)


def _build_brt_guardrail_seg(
    st,
    p,
    x0: float,
    y0: float,
    z0: float,
    x1: float,
    y1: float,
    z1: float,
    h: float = 1.06,
    post_key: str = "brt_col_blue",
    end_cap_0: bool = False,
    end_cap_1: bool = False,
) -> None:
    """Modular blue-stanchion or stainless transparent guardrail segment with U-loop end-closures."""
    horiz = math.hypot(x1 - x0, y1 - y0)
    if horiz < 0.30:
        return
    dx_u = (x1 - x0) / horiz
    dy_u = (y1 - y0) / horiz
    n_bays = max(1, int(math.ceil(horiz / 1.75)))
    for idx in range(n_bays + 1):
        u = idx / n_bays
        px, py, pz = x0 + u * (x1 - x0), y0 + u * (y1 - y0), z0 + u * (z1 - z0)
        st.box((px, py, pz + 0.02), (0.13, 0.13, 0.04), p["brt_steel_dk"])
        st.box((px, py, pz + 0.5 * h), (0.072, 0.072, h), p[post_key])
    st.beam((x0, y0, z0 + h), (x1, y1, z1 + h), 0.056, 0.046, p["brt_stainless"])
    mid_mat = p["brt_stainless"] if post_key == "brt_stainless" else p["brt_blue_cap"]
    st.beam((x0, y0, z0 + h - 0.17), (x1, y1, z1 + h - 0.17), 0.032, 0.030, mid_mat)
    st.beam((x0, y0, z0 + 0.14), (x1, y1, z1 + 0.14), 0.036, 0.032, p["brt_stainless"])
    for idx in range(n_bays):
        ua, ub = idx / n_bays, (idx + 1) / n_bays
        n_bal = max(2, int(round((horiz / n_bays) / 0.20)))
        for b_i in range(1, n_bal):
            ut = ua + (b_i / n_bal) * (ub - ua)
            bx, by, bz = x0 + ut * (x1 - x0), y0 + ut * (y1 - y0), z0 + ut * (z1 - z0)
            st.cylinder((bx, by, bz + 0.14), (bx, by, bz + h - 0.17), 0.011, p["brt_stainless"], segments=6, caps=False)
    # Closed U-loop rounded end-closures (`护栏弧形弯头收口`)
    for is_end, ex, ey, ez, sgn in ((end_cap_0, x0, y0, z0, -1.0), (end_cap_1, x1, y1, z1, 1.0)):
        if is_end:
            nx, ny = ex + sgn * 0.22 * dx_u, ey + sgn * 0.22 * dy_u
            st.beam((ex, ey, ez + h), (nx, ny, ez + h - 0.06), 0.052, 0.044, p["brt_stainless"])
            st.cylinder((nx, ny, ez + 0.14), (nx, ny, ez + h - 0.05), 0.024, p["brt_stainless"], segments=8)
            st.beam((ex, ey, ez + 0.14), (nx, ny, ez + 0.14), 0.042, 0.036, p["brt_stainless"])


def _build_brt_blue_apron_seg(st, p, side: float, y0: float, y1: float, z_plat: float = 0.36, z_top: float = 1.54) -> None:
    """Half-height (`Z = 1.54 m`) modular bright sky-blue waist barrier with vertical pilaster seams & stainless cap."""
    span = y1 - y0
    if span < 0.25:
        return
    xw = side * 2.58
    n_mod = max(1, int(math.ceil(span / 1.95)))
    dy = span / n_mod
    body_z0, body_z1 = z_plat + 0.10, z_top - 0.06
    body_h = body_z1 - body_z0
    for idx in range(n_mod):
        ya, yb = y0 + idx * dy, y0 + (idx + 1) * dy
        ym = 0.5 * (ya + yb)
        st.box((xw, ym, z_plat + 0.05), (0.115, dy, 0.10), p["brt_steel_dk"])
        st.box((xw + side * 0.054, ym, z_plat + 0.045), (0.016, max(0.10, dy - 0.04), 0.09), p["brt_stainless"])
        st.box((xw - side * 0.010, ym, 0.5 * (body_z0 + body_z1)), (0.092, dy, body_h - 0.02), p["brt_blue_dk"])
        st.box((xw + side * 0.014, ym, 0.5 * (body_z0 + body_z1)), (0.096, max(0.12, dy - 0.055), body_h), p["brt_sky_blue"])
        st.box((xw, ym, z_top - 0.042), (0.142, dy, 0.036), p["brt_blue_cap"])
        st.box((xw, ym, z_top - 0.013), (0.152, dy + 0.004, 0.026), p["brt_stainless"])
    for idx in range(n_mod + 1):
        yj = y0 + idx * dy
        st.box((xw, yj, z_plat + 0.5 * (z_top - z_plat - 0.02)), (0.126, 0.048, z_top - z_plat - 0.02), p["brt_steel_dk"])


def _build_brt_half_glass_gate(st, p, side: float, yc: float, bay_len: float = 3.24, z_plat: float = 0.36, z_top: float = 1.54) -> None:
    """Strictly half-height (`Z <= 1.54 m`) automatic sliding glass boarding gate with pinch strips & tactile threshold."""
    xw = side * 2.58
    h_gate = z_top - z_plat
    post_w = 0.20
    # Brushed-stainless sill track + inner yellow tactile boarding threshold strip
    st.box((xw, yc, z_plat + 0.018), (0.15, bay_len, 0.036), p["brt_stainless"])
    st.box((xw - side * 0.24, yc, z_plat + 0.004), (0.28, bay_len - 0.24, 0.008), p["plat_edge"])
    # Twin actuator end pilasters (`Z <= 1.54 m`) with dark sensor caps
    for sgn in (-1.0, 1.0):
        yp = yc + sgn * (0.5 * bay_len - 0.5 * post_w)
        st.box((xw, yp, z_plat + 0.5 * (h_gate - 0.07)), (0.155, post_w, h_gate - 0.07), p["brt_stainless"])
        st.box((xw, yp, z_top - 0.035), (0.168, post_w + 0.02, 0.07), p["brt_steel_dk"])
        st.box((xw + side * 0.082, yp, z_top - 0.09), (0.012, 0.08, 0.032), p["led_amber"])
    clear_span = bay_len - 2.0 * post_w
    leaf_len = 0.5 * (clear_span - 0.056)
    gz0, gz1 = z_plat + 0.11, z_top - 0.075
    for sgn in (-1.0, 1.0):
        yl = yc + sgn * (0.028 + 0.5 * leaf_len)
        # Bottom stainless kick rail & top sliding carrier rail
        st.box((xw, yl, z_plat + 0.072), (0.062, leaf_len, 0.076), p["brt_stainless"])
        st.box((xw, yl, z_top - 0.045), (0.066, leaf_len, 0.062), p["brt_stainless"])
        # Outer vertical stile, clear glass pane, mid safety stripe & central dark rubber anti-pinch edge
        st.box((xw, yc + sgn * (0.028 + leaf_len - 0.024), 0.5 * (gz0 + gz1)), (0.048, 0.042, gz1 - gz0), p["brt_stainless"])
        st.box((xw, yl, 0.5 * (gz0 + gz1)), (0.024, leaf_len - 0.05, gz1 - gz0), p["brt_glass"])
        st.box((xw, yl, z_plat + 0.66), (0.030, leaf_len - 0.06, 0.032), p["brt_trim_gold"])
        st.box((xw, yc + sgn * 0.036, 0.5 * (gz0 + gz1)), (0.048, 0.022, gz1 - gz0 + 0.05), p["rail_hood_blk"])


def _build_brt_open_baffle_seg(st, p, side: float, y0: float, y1: float, z_plat: float = 0.36, z_top: float = 1.56) -> None:
    """Open-air southern platform half-height blue dado + silver-sash framed transparent glass safety baffle (`Q01-F01-F`)."""
    span = y1 - y0
    if span < 0.30:
        return
    xw = side * 2.58
    n_mod = max(1, int(math.ceil(span / 2.05)))
    dy = span / n_mod
    z_dado_top = z_plat + 0.46
    z_glass_bot = z_dado_top + 0.04
    z_glass_top = z_top - 0.06
    gh = z_glass_top - z_glass_bot
    gzc = 0.5 * (z_glass_bot + z_glass_top)
    for idx in range(n_mod):
        ya, yb = y0 + idx * dy, y0 + (idx + 1) * dy
        ym = 0.5 * (ya + yb)
        inner_w = max(0.16, dy - 0.10)
        # Base kickplate & lower sky-blue steel dado panel
        st.box((xw, ym, z_plat + 0.045), (0.115, dy, 0.09), p["brt_steel_dk"])
        st.box((xw + side * 0.054, ym, z_plat + 0.04), (0.014, max(0.10, dy - 0.06), 0.08), p["brt_stainless"])
        st.box((xw, ym, 0.5 * (z_plat + 0.09 + z_dado_top)), (0.096, max(0.12, dy - 0.07), z_dado_top - z_plat - 0.09), p["brt_sky_blue"])
        # Brushed-stainless 4-sided inner glazing sash frame + clear glass half-height baffle + sky-blue top cap rail
        st.box((xw, ym, z_dado_top + 0.02), (0.112, inner_w, 0.04), p["brt_stainless"])
        st.box((xw, ym, z_glass_top - 0.018), (0.072, inner_w, 0.036), p["brt_stainless"])
        for s_st in (-1.0, 1.0):
            st.box((xw, ym + s_st * (0.5 * inner_w - 0.022), gzc), (0.068, 0.042, gh), p["brt_stainless"])
        st.box((xw, ym, gzc), (0.026, max(0.10, inner_w - 0.08), gh - 0.04), p["brt_glass"])
        st.box((xw, ym, z_glass_bot + 0.34), (0.032, max(0.10, inner_w - 0.09), 0.026), p["brt_trim_gold"])
        st.box((xw, ym, z_top - 0.03), (0.138, dy + 0.004, 0.06), p["brt_col_blue"])
    for idx in range(n_mod + 1):
        yj = y0 + idx * dy
        st.box((xw, yj, z_plat + 0.5 * (z_top - z_plat)), (0.128, 0.078, z_top - z_plat), p["brt_col_blue"])
        st.box((xw, yj, z_plat + 0.02), (0.15, 0.12, 0.04), p["brt_steel_dk"])


def _build_brt_island_station(root, p):
    """Two-part Heyi Farm BRT1 island station (`detail02` calibrated across `Q01-F01-F/R`, `S16_axis`, `F01-BR-F/R`):
      - Southern half (`ly = -21.80 .. -3.00 m`): unroofed open-air granite platform with south blue-frame ramp (`-21.8..-16.8`)
        and half-height blue dado + silver-framed glass safety baffles & boarding doors (`-16.8..-3.0`).
      - Northern half (`ly = -3.00 .. +19.20 m`): 2-span (`2 x 8.70 m`), 3-column-pair (`-0.60, +8.10, +16.80`) elevated thin
        sloped canopy (`22.20 m` long x `5.68 m` wide) with under-canopy knee-braces, followed by west-offset service booth
        (`+19.35..+24.45`, recessed ticket window opening, solid west back wall), single tall sky-blue portal arch (`+24.80`),
        `0.90 m` accessible passage, and `13.4 m` open north throat (`+24.95..+38.10`) to the overpass central stair.
    """
    st_wx, st_wy = -5175.4, -10577.0
    st = root.child((*w2l(st_wx, st_wy), 0.0), 0.0385)

    plat_w = 5.50
    half_pw = 0.5 * plat_w
    z_ground = -0.05
    z_plat = 0.36
    z_apron = 0.22
    # Group 3 (`g3_canopy` refined 8-bay modular canopy):
    #   - 4 single central square sky-blue steel columns (`lx = 0.00 m`, `C1..C4 = -0.56, +5.00, +10.56, +16.12`, 3 x 5.56 m spans)
    #   - Half-span curved upward-swept North & South cantilevers (`2.78 m` each -> `8 x 2.78 m = 22.24 m`, `ly = -3.34 .. +18.90 m`)
    col_ys = (-0.56, 5.00, 10.56, 16.12)
    y_canopy_s, y_canopy_n = -3.34, 18.90
    y_ramp_s0, y_plat_s = -21.80, -16.80
    y_plat_n = 25.40
    y_ramp_n, y_throat_n = 29.80, 38.10

    # 1. Modular segmented granite platform (`<= 3.70 m` slabs across `ly = -18.80 .. +25.40 m`, watertight `Z = -0.05 m` plinths)
    n_plat_segs = 12
    dy_plat = (y_plat_n - y_plat_s) / n_plat_segs
    plinth_h = (z_plat - 0.055) - z_ground
    plinth_zc = 0.5 * (z_ground + z_plat - 0.055)
    for k_s in range(n_plat_segs):
        ya = y_plat_s + k_s * dy_plat
        yb = ya + dy_plat
        ym = 0.5 * (ya + yb)
        st.box((0.0, ym, plinth_zc), (plat_w - 0.08, dy_plat - 0.008, plinth_h), p["brt_plinth_dk"])
        st.box((0.0, ym, z_plat - 0.028), (plat_w, dy_plat - 0.004, 0.056), p["plat_granite"])
        for side in (-1.0, 1.0):
            st.box((side * (half_pw - 0.18), ym, z_plat + 0.003), (0.18, dy_plat - 0.02, 0.006), p["plat_edge"])

    # North 1:31 accessible ramp (`ly = 25.40 -> 29.80, Z = 0.36 -> 0.22 m`) & coaxial north transition apron (`ly = 29.80 -> 38.20`, flush stair-toe apron!)
    st.box((0.0, 0.5 * (y_plat_n + y_ramp_n), 0.5 * (z_ground + z_apron)), (plat_w - 0.06, y_ramp_n - y_plat_n, z_apron - z_ground), p["brt_plinth_dk"])
    st.beam((0.0, y_plat_n, z_plat - 0.045), (0.0, y_ramp_n, z_apron - 0.045), plat_w, 0.09, p["plat_granite"])
    apron_poly = [
        (-half_pw, y_ramp_n),
        (half_pw, y_ramp_n),
        (half_pw + 0.04, 35.60),
        (1.48, y_throat_n + 0.15),
        (-1.68, y_throat_n + 0.15),
        (-half_pw, 35.20),
    ]
    st.prism(apron_poly, z_ground, z_apron - 0.045, p["brt_plinth_dk"], cap_bottom=False, cap_top=False)
    st.prism(apron_poly, z_apron - 0.045, z_apron, p["plat_granite"], cap_bottom=False, cap_top=True)
    # Flush north toe transition threshold (`ly = 38.05..38.95, Z = -0.05..0.18 m`) meeting central stair south toe (`wy = -10538.80`) with zero gap
    st.box((-0.10, y_throat_n + 0.48, 0.5 * (z_ground + 0.18)), (2.86, 0.78, 0.18 - z_ground), p["plat_granite"])
    # Continuous yellow tactile guidance path from north apron up the ramp through the 0.90 m wheelchair accessible gate (`lx = 1.85`)
    st.box((1.85, 33.50, z_apron + 0.004), (0.30, 6.80, 0.008), p["plat_edge"])
    st.beam((1.85, y_ramp_n, z_apron + 0.005), (1.85, y_plat_n, z_plat + 0.005), 0.30, 0.010, p["plat_edge"])
    st.box((1.85, 23.80, z_plat + 0.004), (0.30, 3.20, 0.008), p["plat_edge"])

    # P07 South gentle tapered island ramp (`ly = -16.80 -> -21.80 m`, `Z = 0.36 -> 0.08 m` flush nose toe!) + sky-blue square-frame end-railing (`Q01-F01-F`)
    bull_poly = [(-2.36, y_ramp_s0), (2.36, y_ramp_s0), (half_pw, y_plat_s), (-half_pw, y_plat_s)]
    st.prism(bull_poly, z_ground, 0.06, p["brt_plinth_dk"], cap_bottom=False, cap_top=False)
    st.prism(bull_poly, 0.06, 0.10, p["plat_granite"], cap_bottom=False, cap_top=True)
    st.beam((0.0, y_plat_s, z_plat - 0.04), (0.0, y_ramp_s0 + 0.18, 0.10 - 0.04), 4.64, 0.08, p["plat_granite"])
    y_end_r = y_ramp_s0 + 0.16
    _build_brt_guardrail_seg(st, p, -2.22, y_end_r, 0.10, -0.58, y_end_r, 0.10, h=1.10, post_key="brt_col_blue", end_cap_1=True)
    _build_brt_guardrail_seg(st, p, 0.58, y_end_r, 0.10, 2.22, y_end_r, 0.10, h=1.10, post_key="brt_col_blue", end_cap_0=True)
    for sgn_s in (-1.0, 1.0):
        st.box((sgn_s * 1.40, y_end_r - 0.03, 0.10 + 0.58), (1.04, 0.035, 0.58), p["sign_white"])
        st.box((sgn_s * 1.40, y_end_r - 0.04, 0.10 + 0.80), (1.04, 0.02, 0.12), p["sign_blue"])
        _build_brt_guardrail_seg(st, p, sgn_s * 2.22, y_end_r, 0.10, sgn_s * 2.58, y_plat_s, z_plat, h=1.10, post_key="brt_col_blue")
    for bx_s in (-0.36, 0.36):
        st.cylinder((bx_s, y_end_r + 0.12, 0.10), (bx_s, y_end_r + 0.12, 0.10 + 0.88), 0.044, p["brt_stainless"], segments=8)

    # 2. Group 3 Waist Barrier Calibration (`Q35-SG-F/R`, `Q35-ST-R`, `Q01-F01-F`):
    #    - South nose (`-16.80..-14.76`): framed transparent baffle; South & North open-air sliding glass doors (`-13.36, -8.36`)
    #      flanked by solid bright sky-blue metal waist panels (`-11.96..-9.76` & `-6.96..-3.66`, `Q35-SG-R` left half!).
    #    - Under South upturned cantilever (`-3.66..-0.56`, just south of `C1`): 2-bay lower blue open vertical-picket railing
    #      transition (`Z_top = 1.38 m`, `Q35-SG-F` x/W=0.31..0.39 & `Q35-SG-R` x/W=0.48..0.53!).
    #    - Under canopy (`-0.56..+18.75`): solid bright sky-blue metal waist panels broken by 1 half-height glass sliding boarding door
    #      centered in middle span `C2-C3` (`ly = +7.78 m`, `bay_len = 2.80 m`, `Q35-SG-F` x/W=0.545..0.598!), stopping at `+18.75 m`
    #      so the ticket booth East wall & open blue grid railing (`+18.75..+24.85`) remain unobstructed (`Q35-ST-R`!).
    half_gate = 1.40
    y_open_rail_s, y_open_rail_n = -3.66, -0.56
    for side in (-1.0, 1.0):
        _build_brt_open_baffle_seg(st, p, side, y_plat_s, -13.36 - half_gate, z_plat=z_plat)
        _build_brt_half_glass_gate(st, p, side, -13.36, bay_len=2.0 * half_gate, z_plat=z_plat)
        _build_brt_blue_apron_seg(st, p, side, -13.36 + half_gate, -8.36 - half_gate, z_plat=z_plat)
        _build_brt_half_glass_gate(st, p, side, -8.36, bay_len=2.0 * half_gate, z_plat=z_plat)
        _build_brt_blue_apron_seg(st, p, side, -8.36 + half_gate, y_open_rail_s, z_plat=z_plat)
        # 2-bay lower sky-blue open picket railing transition right under South cantilever (`-3.66..-0.56`)
        xw_r = side * 2.58
        h_tr = 1.00
        for bi_t in range(2):
            ya_t = y_open_rail_s + (bi_t / 2.0) * (y_open_rail_n - y_open_rail_s)
            yb_t = y_open_rail_s + ((bi_t + 1) / 2.0) * (y_open_rail_n - y_open_rail_s)
            st.box((xw_r, ya_t, z_plat + 0.02), (0.12, 0.10, 0.04), p["brt_steel_dk"])
            st.box((xw_r, ya_t, z_plat + 0.5 * h_tr), (0.068, 0.068, h_tr), p["brt_col_blue"])
            if bi_t == 1:
                st.box((xw_r, yb_t, z_plat + 0.02), (0.12, 0.10, 0.04), p["brt_steel_dk"])
                st.box((xw_r, yb_t, z_plat + 0.5 * h_tr), (0.068, 0.068, h_tr), p["brt_col_blue"])
            st.beam((xw_r, ya_t, z_plat + h_tr), (xw_r, yb_t, z_plat + h_tr), 0.056, 0.046, p["brt_col_blue"])
            st.beam((xw_r, ya_t, z_plat + h_tr - 0.16), (xw_r, yb_t, z_plat + h_tr - 0.16), 0.034, 0.030, p["brt_col_blue"])
            st.beam((xw_r, ya_t, z_plat + 0.14), (xw_r, yb_t, z_plat + 0.14), 0.040, 0.034, p["brt_col_blue"])
            for kv_t in range(1, 7):
                vy_t = ya_t + (kv_t / 7.0) * (yb_t - ya_t)
                st.cylinder((xw_r, vy_t, z_plat + 0.14), (xw_r, vy_t, z_plat + h_tr - 0.16), 0.012, p["brt_stainless"], segments=5)
        # Covered solid sky-blue waist apron + middle-span (`C2-C3`, `ly = +7.78 m`) glass sliding boarding door
        gc_cov = 7.78
        _build_brt_blue_apron_seg(st, p, side, y_open_rail_n, gc_cov - half_gate, z_plat=z_plat)
        _build_brt_half_glass_gate(st, p, side, gc_cov, bay_len=2.0 * half_gate, z_plat=z_plat)
        _build_brt_blue_apron_seg(st, p, side, gc_cov + half_gate, 18.75, z_plat=z_plat)

    # 3. Group 3 Single Central Column Spine (`lx = 0.00 m`, 4 square sky-blue steel columns `C1..C4` + coaxial protruding roof heads),
    #    central yellow longitudinal tie-beam (`C1..C4` only, zero cantilever protrusion), and T-shaped transverse cantilever steel girders!
    roof_w = 5.66
    half_rw = 0.5 * roof_w
    z_eave_bot, z_eave_top = 4.18, 4.33
    z_spine_bot, z_spine_top = 4.08, 4.24
    z_mast_top = 5.14
    col_w = 0.25
    # Single central yellow longitudinal steel tie-beam (`Z = 3.38 m`), strictly spanning between inner faces of `C1` and `C4`!
    st.beam((0.0, col_ys[0] + 0.12, 3.38), (0.0, col_ys[-1] - 0.12, 3.38), 0.15, 0.17, p["brt_trim_gold"])
    for cy in col_ys:
        # Tapered dark-grey transverse T-cantilever main steel girders radiating East & West (`lx = 0 -> ±half_rw`, zero outer columns!)
        st.beam((-half_rw + 0.06, cy, z_eave_bot - 0.03), (-0.12, cy, z_spine_bot - 0.11), 0.16, 0.19, p["brt_roof_fascia"])
        st.beam((0.12, cy, z_spine_bot - 0.11), (half_rw - 0.06, cy, z_eave_bot - 0.03), 0.16, 0.19, p["brt_roof_fascia"])
        # Central sky-blue square steel column (`0.25 x 0.25 m`) piercing straight through roof ridge to `Z = 5.14 m`
        st.box((0.0, cy, z_plat + 0.035), (col_w + 0.10, col_w + 0.10, 0.07), p["brt_steel_dk"])
        st.box((0.0, cy, 0.5 * (z_plat + 0.07 + z_mast_top)), (col_w, col_w, z_mast_top - (z_plat + 0.07)), p["brt_col_blue"])
        st.box((0.0, cy, z_mast_top + 0.022), (col_w + 0.03, col_w + 0.03, 0.044), p["brt_stainless"])
        # Yellow tie-beam bolted collar gusset around each central column (`Z = 3.38 m`)
        st.box((0.0, cy, 3.38), (col_w + 0.04, col_w + 0.06, 0.20), p["brt_col_blue"])
        # Delicate stainless roof stay-rods (`Q35-SG-R` `C1` sky silhouette)
        for side in (-1.0, 1.0):
            st.beam((side * 0.13, cy, z_mast_top - 0.10), (side * (half_rw - 0.12), cy, z_eave_top + 0.24), 0.016, 0.016, p["brt_stainless"])

    # 4. 8-Bay (`1+2+2+2+1`) Dual-Cantilever Canopy Roof with Curved Upward-Swept North & South Eaves (`两端弧形微翘飞檐`),
    #    dark-grey lower eave fascia band (`檐下深灰折边带`), clean light-grey grid soffit (legacy `lx = ±2.18` blue beams removed!),
    #    and rooftop hollow silver-grey double-rail perimeter guardrail frame (`Q35-SG-F/R` & `Q25-BK-R`)!
    def _roof_lift(ly_v: float) -> float:
        if ly_v < col_ys[0]:
            u_s = min(1.0, (col_ys[0] - ly_v) / max(0.1, col_ys[0] - y_canopy_s))
            return 0.24 * (u_s ** 1.55)
        if ly_v > col_ys[-1]:
            u_n = min(1.0, (ly_v - col_ys[-1]) / max(0.1, y_canopy_n - col_ys[-1]))
            return 0.24 * (u_n ** 1.55)
        return 0.0

    # Subdivide the 2 end cantilevers into 3 curved strips each, and each of the 6 inner half-spans into 1 strip (`12` strips total)
    bay_pitch = 2.78
    y_strips = [
        y_canopy_s,
        y_canopy_s + bay_pitch / 3.0,
        y_canopy_s + 2.0 * bay_pitch / 3.0,
        col_ys[0],
        col_ys[0] + bay_pitch,
        col_ys[1],
        col_ys[1] + bay_pitch,
        col_ys[2],
        col_ys[2] + bay_pitch,
        col_ys[3],
        col_ys[3] + bay_pitch / 3.0,
        col_ys[3] + 2.0 * bay_pitch / 3.0,
        y_canopy_n,
    ]
    x_soffit_out = half_rw - 0.04
    x_top_out = half_rw - 0.012
    for ya, yb in zip(y_strips[:-1], y_strips[1:]):
        ym = 0.5 * (ya + yb)
        dy_s = yb - ya
        dza, dzb = _roof_lift(ya), _roof_lift(yb)
        dzm = 0.5 * (dza + dzb)
        st.quad(
            (0.0, ya, z_spine_bot + dza),
            (0.0, yb, z_spine_bot + dzb),
            (x_soffit_out, yb, z_eave_bot + dzb),
            (x_soffit_out, ya, z_eave_bot + dza),
            p["brt_roof_soffit"],
        )
        st.quad(
            (-x_soffit_out, ya, z_eave_bot + dza),
            (-x_soffit_out, yb, z_eave_bot + dzb),
            (0.0, yb, z_spine_bot + dzb),
            (0.0, ya, z_spine_bot + dza),
            p["brt_roof_soffit"],
        )
        st.quad(
            (0.0, ya, z_spine_top + dza),
            (x_top_out, ya, z_eave_top + dza),
            (x_top_out, yb, z_eave_top + dzb),
            (0.0, yb, z_spine_top + dzb),
            p["brt_roof_top"],
        )
        st.quad(
            (-x_top_out, ya, z_eave_top + dza),
            (0.0, ya, z_spine_top + dza),
            (0.0, yb, z_spine_top + dzb),
            (-x_top_out, yb, z_eave_top + dzb),
            p["brt_roof_top"],
        )
        # Central dark-grey spine girder directly under the ridge
        st.beam((0.0, ya, z_spine_bot - 0.055 + dza), (0.0, yb, z_spine_bot - 0.055 + dzb), 0.16, 0.11, p["brt_roof_fascia"])
        for side in (-1.0, 1.0):
            # Curved dark-grey eave fascia + crisp lower shadow drip edge (`檐下灰带`, following upturned飞檐 curve!)
            xf = side * (half_rw - 0.036)
            st.beam((xf, ya, 0.5 * (z_eave_bot + z_eave_top) + dza), (xf, yb, 0.5 * (z_eave_bot + z_eave_top) + dzb), 0.072, 0.165, p["brt_roof_fascia"])
            st.beam((xf, ya, z_eave_bot - 0.015 + dza), (xf, yb, z_eave_bot - 0.015 + dzb), 0.076, 0.032, p["brt_steel_dk"])
            # Rooftop hollow double-rail silver-grey perimeter guardrail frame (`顶部银灰镂空护栏`)
            x_rail = side * (half_rw - 0.10)
            st.beam((x_rail, ya, z_eave_top + 0.25 + dza), (x_rail, yb, z_eave_top + 0.25 + dzb), 0.044, 0.040, p["brt_stainless"])
            st.beam((x_rail, ya, z_eave_top + 0.11 + dza), (x_rail, yb, z_eave_top + 0.11 + dzb), 0.034, 0.030, p["brt_stainless"])
            # Subtle silver soffit longitudinal purlin ribs (`lx = ±0.94, ±1.88`, zero blue edge beams!)
            for x_pur in (0.94, 1.88):
                zp_a = z_spine_bot + (x_pur / x_soffit_out) * (z_eave_bot - z_spine_bot) - 0.016
                st.beam((side * x_pur, ya, zp_a + dza), (side * x_pur, yb, zp_a + dzb), 0.042, 0.032, p["brt_soffit_seam"])
            if dy_s > 1.2:
                z_lum = z_spine_bot + (1.28 / x_soffit_out) * (z_eave_bot - z_spine_bot) - 0.012 + dzm
                st.box((side * 1.28, ym, z_lum), (0.13, dy_s - 0.24, 0.016), p["lightbox_white"])

    # 8-bay secondary transverse soffit ribs (`+2.22, +7.78, +13.34`) & rooftop guardrail vertical stanchions every `1.39 m`
    for y_sec in (col_ys[0] + bay_pitch, col_ys[1] + bay_pitch, col_ys[2] + bay_pitch):
        st.beam((-x_soffit_out, y_sec, z_eave_bot - 0.02), (0.0, y_sec, z_spine_bot - 0.04), 0.08, 0.07, p["brt_soffit_seam"])
        st.beam((0.0, y_sec, z_spine_bot - 0.04), (x_soffit_out, y_sec, z_eave_bot - 0.02), 0.08, 0.07, p["brt_soffit_seam"])
    for kp_r in range(17):
        yp_r = y_canopy_s + kp_r * (0.5 * bay_pitch)
        dz_r = _roof_lift(yp_r)
        for side in (-1.0, 1.0):
            st.box((side * (half_rw - 0.10), yp_r, z_eave_top + 0.125 + dz_r), (0.040, 0.044, 0.25), p["brt_stainless"])
    for y_end in (y_canopy_s, y_canopy_n):
        dz_e = _roof_lift(y_end)
        st.beam((-half_rw, y_end, 0.5 * (z_eave_bot + z_eave_top) + dz_e), (0.0, y_end, 0.5 * (z_spine_bot + z_spine_top) + dz_e), 0.08, 0.165, p["brt_roof_fascia"])
        st.beam((0.0, y_end, 0.5 * (z_spine_bot + z_spine_top) + dz_e), (half_rw, y_end, 0.5 * (z_eave_bot + z_eave_top) + dz_e), 0.08, 0.165, p["brt_roof_fascia"])
        st.beam((-half_rw + 0.10, y_end, z_eave_top + 0.25 + dz_e), (half_rw - 0.10, y_end, z_eave_top + 0.25 + dz_e), 0.044, 0.040, p["brt_stainless"])
        st.beam((-half_rw + 0.10, y_end, z_eave_top + 0.11 + dz_e), (half_rw - 0.10, y_end, z_eave_top + 0.11 + dz_e), 0.034, 0.030, p["brt_stainless"])

    # Transverse double-sided hanging dark-grey electronic arrival LED sign at `C2` (`ly = col_ys[1] = +5.00 m`, `Q35-SG-F` x/W=0.501..0.519!)
    y_led = col_ys[1]
    for dx_led in (-0.54, 0.54):
        st.cylinder((dx_led, y_led, 3.84), (dx_led, y_led, z_spine_bot - 0.04), 0.020, p["brt_stainless"], segments=8)
    st.box((0.0, y_led, 3.71), (1.48, 0.17, 0.26), p["brt_steel_dk"])
    for s_led in (-0.088, 0.088):
        st.box((0.0, y_led + s_led, 3.71), (1.32, 0.012, 0.17), p["rail_hood_blk"])
        st.box((0.0, y_led + s_led * 1.07, 3.71), (1.18, 0.008, 0.065), p["led_amber"])

    # 5. Platform Furniture (`Q35-SG-F/R`):
    #    - 2 double-sided curved-blue-arch-top + red-header standing route lightboxes (`ly = -5.30 m` open-air & `ly = +2.22 m` mid `C1-C2`,
    #      leaving all 4 columns `C1..C4` completely unobstructed in side & oblique views!)
    #    - Low stainless waiting benches (`ly = -10.86 m` & `+13.34 m`) + compact stainless bin (`+17.45 m`)
    for ry_b in (-5.30, 2.22):
        st.box((0.0, ry_b, z_plat + 0.045), (0.28, 1.12, 0.09), p["brt_steel_dk"])
        for s_lp in (-0.50, 0.50):
            st.box((0.0, ry_b + s_lp, z_plat + 0.94), (0.14, 0.075, 1.74), p["brt_col_blue"])
        st.box((0.0, ry_b, z_plat + 1.02), (0.16, 0.94, 1.38), p["brt_steel_dk"])
        st.box((0.0, ry_b, z_plat + 1.04), (0.174, 0.90, 1.34), p["brt_glass"])
        st.box((0.0, ry_b, z_plat + 0.96), (0.186, 0.88, 1.14), p["lightbox_white"])
        # Signature red route-number header band (`红底站名眉带`, `Q35-SG-F` x/W=0.448 & `Q35-SG-R` x/W=0.31..0.34, 0.55)
        st.box((0.0, ry_b, z_plat + 1.54), (0.194, 0.88, 0.19), p["sign_red"])
        # Stepped/curved sky-blue arch top cap (`弧顶蓝帽`, `Z_top = 2.24 m`, 1.14 m clear below yellow beam!)
        st.box((0.0, ry_b, z_plat + 1.76), (0.21, 1.10, 0.10), p["brt_col_blue"])
        st.box((0.0, ry_b, z_plat + 1.83), (0.19, 0.84, 0.08), p["brt_sky_blue"])
        st.box((0.0, ry_b, z_plat + 1.88), (0.17, 0.54, 0.05), p["brt_sky_blue"])
    for bc_y in (-10.86, 13.34):
        st.box((0.0, bc_y, z_plat + 0.43), (0.64, 1.92, 0.045), p["brt_stainless"])
        st.box((0.0, bc_y, z_plat + 0.64), (0.05, 1.84, 0.30), p["brt_stainless"])
        for dy_leg in (-0.70, 0.70):
            st.box((0.0, bc_y + dy_leg, z_plat + 0.21), (0.46, 0.075, 0.42), p["brt_steel_dk"])
    st.box((0.0, 17.45, z_plat + 0.36), (0.32, 0.58, 0.72), p["brt_stainless"])
    st.box((0.0, 17.45, z_plat + 0.72), (0.34, 0.60, 0.045), p["brt_steel_dk"])

    # 6. Group 4 & R05 Group 6 Calibrated West-Offset Dark-Charcoal Ticket/Service Booth (`Q35-ST-R`, `Q35-SG-F`, `Q25-BK-F/R`):
    #    - Clean `0.65 m` open sky gap (`ly = 18.90 -> 19.55 m`) between upturned canopy north eave and booth south wall (zero collision!).
    #    - West back wall (`bx0 = -2.52`): 3 tall narrow vertical silver-framed windows (north 2 Venetian blinds, 3rd divided glass, zero doors),
    #      with brushed-stainless base kickplate, vertical dark panel seams & recessed under-eave shadow groove (`票亭暗面层次`).
    bx, by0, blen, bw, btop = -1.42, 19.55, 4.95, 2.20, 3.06
    by1 = by0 + blen  # 24.50
    by_mid = 0.5 * (by0 + by1)
    bx0, bx1 = bx - 0.5 * bw, bx + 0.5 * bw  # -2.52, -0.32
    z_dado = z_plat + 0.86
    z_win_top = 2.60
    z_frieze_top = 2.94
    st.box((bx, by_mid, z_plat + 0.06), (bw + 0.04, blen + 0.04, 0.12), p["brt_steel_dk"])
    st.box((bx0 - 0.008, by_mid, z_plat + 0.055), (0.018, blen + 0.02, 0.10), p["brt_stainless"])
    st.box((bx, by_mid, z_frieze_top - 0.03), (bw + 0.06, blen + 0.06, 0.06), p["brg_soffit_shadow"])

    # West exterior wall (`bx0 = -2.52`): solid dark-charcoal cladding broken ONLY by 3 verified tall vertical windows (`Q25-BK-F`)
    w_wins = ((23.86, True), (22.90, True), (21.94, False))
    w_win_w = 0.56
    wz_b0, wz_b1 = z_plat + 0.14, 2.58
    west_solid_spans = [
        (by0, w_wins[2][0] - 0.5 * w_win_w),
        (w_wins[2][0] + 0.5 * w_win_w, w_wins[1][0] - 0.5 * w_win_w),
        (w_wins[1][0] + 0.5 * w_win_w, w_wins[0][0] - 0.5 * w_win_w),
        (w_wins[0][0] + 0.5 * w_win_w, by1),
    ]
    for wya, wyb in west_solid_spans:
        if wyb > wya + 0.02:
            st.box((bx0 + 0.09, 0.5 * (wya + wyb), 0.5 * (z_plat + 0.12 + z_frieze_top)), (0.18, wyb - wya, z_frieze_top - (z_plat + 0.12)), p["brt_kiosk_dark"])
    st.box((bx0 + 0.09, by_mid, 0.5 * (wz_b1 + z_frieze_top)), (0.18, blen, z_frieze_top - wz_b1), p["brt_kiosk_dark"])
    for wyc_w, has_blinds in w_wins:
        wzc = 0.5 * (wz_b0 + wz_b1)
        wzh = wz_b1 - wz_b0
        st.box((bx0 + 0.04, wyc_w, wz_b0 + 0.022), (0.09, w_win_w, 0.044), p["brt_stainless"])
        st.box((bx0 + 0.04, wyc_w, wz_b1 - 0.022), (0.09, w_win_w, 0.044), p["brt_stainless"])
        for s_wf in (-1.0, 1.0):
            st.box((bx0 + 0.04, wyc_w + s_wf * (0.5 * w_win_w - 0.022), wzc), (0.09, 0.044, wzh), p["brt_stainless"])
        st.box((bx0 + 0.055, wyc_w, wzc), (0.026, w_win_w - 0.08, wzh - 0.08), p["res_glass"] if not has_blinds else p["brt_glass"])
        if has_blinds:
            for bi_s in range(12):
                zb_s = wz_b0 + 0.14 + bi_s * ((wzh - 0.28) / 11.0)
                st.box((bx0 + 0.036, wyc_w, zb_s), (0.022, w_win_w - 0.10, 0.045), p["sign_white"])
        else:
            st.box((bx0 + 0.035, wyc_w, wz_b0 + 0.46 * wzh), (0.08, w_win_w - 0.04, 0.048), p["brt_stainless"])

    # South half of booth (`ly = 19.55 .. 22.90`): solid dark-charcoal south & east walls (`04_F01_booth_ramp_bridge.md`: zero wide south glass!)
    # + recessed grey metal staff door (`20.44..21.32`) near SE corner
    y_chamf0 = 22.90
    st.box((bx + 0.08, 0.5 * (by0 + y_chamf0), 0.5 * (z_plat + 0.12 + z_frieze_top)), (bw - 0.16, y_chamf0 - by0, z_frieze_top - (z_plat + 0.12)), p["brt_kiosk_dark"])
    win_zc = 0.5 * (z_dado + 0.04 + z_win_top)
    win_h = z_win_top - (z_dado + 0.04)
    # East wall recessed dark-grey metal staff door (`Q35-ST-R` x/W=0.402..0.415 & `Q35-SG-F` x/W=0.88..0.92!)
    dy_dr_c, dr_w, dr_z1 = 20.88, 0.88, 2.34
    st.box((bx1 + 0.012, dy_dr_c, 0.5 * (z_plat + 0.12 + dr_z1 + 0.06)), (0.045, dr_w + 0.10, dr_z1 + 0.06 - (z_plat + 0.12)), p["brt_steel_dk"])
    st.box((bx1 + 0.024, dy_dr_c, 0.5 * (z_plat + 0.14 + dr_z1)), (0.032, dr_w, dr_z1 - (z_plat + 0.14)), p["brg_door_grey"])
    st.box((bx1 + 0.038, dy_dr_c, 1.88), (0.022, 0.28, 0.30), p["res_glass"])
    st.box((bx1 + 0.044, dy_dr_c + 0.30, 1.28), (0.025, 0.04, 0.14), p["brt_stainless"])
    # East frieze white-backed unlettered station notice plaque (`Q35-SG-F` x/W=0.85..0.91)
    st.box((bx1 + 0.06, 20.95, 2.86), (0.06, 1.62, 0.24), p["brt_steel_dk"])
    st.box((bx1 + 0.09, 20.95, 2.86), (0.025, 1.52, 0.18), p["sign_white"])

    # North-East chamfered ticket counter zone (`ly = 22.90 .. 24.50`):
    #   - Lower dark-charcoal counter base + diagonal slanted white-trimmed NE wing buttress (`Q35-ST-R` x/W=0.455..0.495!)
    #   - White-framed North & NE clear glass ticket window + warm lit booth interior
    st.box((bx + 0.08, 0.5 * (y_chamf0 + by1), 0.5 * (z_plat + 0.12 + z_dado)), (bw - 0.16, by1 - y_chamf0, z_dado - (z_plat + 0.12)), p["brt_kiosk_dark"])
    st.box((bx - 0.28, 0.5 * (y_chamf0 + by1 - 0.15), 0.5 * (z_dado + z_frieze_top - 0.06)), (0.16, by1 - y_chamf0 - 0.20, z_frieze_top - z_dado - 0.06), p["brt_booth_interior"])
    st.box((bx + 0.04, 0.5 * (y_chamf0 + by1 - 0.10), z_frieze_top - 0.05), (bw - 0.36, by1 - y_chamf0 - 0.15, 0.05), p["brt_booth_ceil"])
    # Signature diagonal slanted white-edged wing trim rising from `(bx1 + 0.02, 22.65, z_plat + 0.42)` to `(bx1 + 0.04, 24.18, 2.74)` (`Q35-ST-R`!)
    st.beam((bx1 + 0.02, 22.65, z_plat + 0.42), (bx1 + 0.04, 24.18, 2.74), 0.11, 0.14, p["sign_white"])
    st.quad(
        (bx1 - 0.02, 22.65, z_plat + 0.12),
        (bx1 + 0.02, 22.65, z_plat + 0.42),
        (bx1 + 0.04, 24.18, 2.74),
        (bx1 - 0.02, 22.90, 2.74),
        p["brt_kiosk_dark"],
    )
    # East & North white-framed ticket transaction glass windows (`23.05..24.48`)
    st.box((bx1 - 0.02, 23.76, z_dado + 0.025), (0.20, 1.44, 0.05), p["sign_white"])
    st.box((bx1 - 0.05, 23.76, win_zc), (0.032, 1.38, win_h), p["brt_glass"])
    st.box((bx1 - 0.03, 24.44, win_zc), (0.08, 0.07, win_h + 0.06), p["sign_white"])
    st.box((bx1 - 0.03, 23.76, z_win_top + 0.02), (0.08, 1.46, 0.06), p["sign_white"])
    st.box((bx + 0.10, by1 - 0.05, z_dado + 0.025), (bw - 0.28, 0.18, 0.05), p["sign_white"])
    st.box((bx + 0.10, by1 - 0.06, win_zc), (bw - 0.30, 0.032, win_h), p["brt_glass"])
    st.box((bx + 0.10, by1 - 0.04, z_win_top + 0.02), (bw - 0.26, 0.07, 0.06), p["sign_white"])
    st.box((bx, by_mid, 0.5 * (z_win_top + 0.04 + z_frieze_top)), (bw + 0.02, blen + 0.02, z_frieze_top - (z_win_top + 0.04)), p["brt_kiosk_dark"])

    # L-shaped flat sky-blue roof overhang (`Z = 2.94..3.08 m`): covers booth (`-2.66..+0.02, 19.38..25.18`) AND cantilevers
    # eastward (`+0.02..+2.58, 21.85..25.18`) over the turnstile concourse (`Q35-ST-R` x/W=0.39..0.57 & `Q25-BK-F` x/W=0.472!)
    st.box((-1.32, 22.28, btop - 0.065), (2.68, 5.80, 0.13), p["brt_col_blue"])
    st.box((-1.32, 22.28, btop - 0.14), (2.58, 5.68, 0.024), p["brt_roof_soffit"])
    st.box((1.30, 23.52, btop - 0.065), (2.56, 3.34, 0.13), p["brt_col_blue"])
    st.box((1.30, 23.52, btop - 0.14), (2.48, 3.22, 0.024), p["brt_roof_soffit"])
    # Rooftop AC condenser unit on steel skids (`Q25-BK-F` x/W=0.605 & `Q35-ST-R` x/W=0.432)
    for dx_sk in (-0.18, 0.18):
        st.box((bx - 0.16 + dx_sk, by0 + 1.45, btop + 0.025), (0.06, 0.52, 0.05), p["brt_steel_dk"])
    st.box((bx - 0.16, by0 + 1.45, btop + 0.20), (0.50, 0.48, 0.30), p["ac_unit"])

    # 7. Signature East-Curb Longitudinal Shallow-V Sky-Blue Portal Frame (`东路缘纵向浅V顶天蓝门架`, 4-view triangulated across
    #    `Q35-ST-R` x/W=0.419..0.548, `Q35-SG-F` x/W=0.963, `S16_axis` x/W=0.287..0.343, and `Q25-BK-F` zero West post!):
    #    Two sky-blue square steel columns along the East platform curb (`lx = +2.54 m`) at `ly_s = 20.68 m` and `ly_n = 24.92 m`,
    #    rising to `Z = 3.68 m` and joined by a single clean shallow-V sky-blue beam (`Z_mid = 3.58 m` at `ly = 22.80 m`)!
    px_p = 2.54
    py_port_s, py_port_n = 20.68, 24.92
    py0 = py_port_n
    ptop_end, ptop_mid = 3.68, 3.58
    ph_col = ptop_end - z_plat
    for py_col_p in (py_port_s, py_port_n):
        st.box((px_p, py_col_p, z_plat + 0.03), (0.28, 0.28, 0.06), p["brt_steel_dk"])
        st.box((px_p, py_col_p, z_plat + 0.5 * ph_col), (0.22, 0.22, ph_col), p["brt_col_blue"])
    py_port_m = 0.5 * (py_port_s + py_port_n)
    st.beam((px_p, py_port_s - 0.11, ptop_end - 0.09), (px_p, py_port_m, ptop_mid - 0.09), 0.22, 0.19, p["brt_col_blue"])
    st.beam((px_p, py_port_m, ptop_mid - 0.09), (px_p, py_port_n + 0.11, ptop_end - 0.09), 0.22, 0.19, p["brt_col_blue"])
    # Subtle transverse tie-rod from north portal column (`2.54, 24.92, 3.01`) into the flat sky-blue turnstile roof corner
    st.box((px_p - 0.10, py_port_n, btop - 0.065), (0.20, 0.22, 0.13), p["brt_col_blue"])

    # 8. Calibrated fare-gate turnstile array under the flat sky-blue east roof (`ly = 24.35 m`, sealed between booth NE corner `-0.32`
    #    and East portal post `+2.54`: 2 standard `0.54 m` lanes + 1 wide `0.92 m` wheelchair accessible lane at `lx = 1.76`)
    gate_peds = (-0.18, 0.52, 1.22, 2.30)
    yg = 24.35
    for gp_x in gate_peds:
        st.box((gp_x, yg, z_plat + 0.48), (0.16, 1.26, 0.96), p["brt_stainless"])
        st.box((gp_x, yg, z_plat + 0.97), (0.17, 1.22, 0.04), p["rail_hood_blk"])
        st.box((gp_x, yg + 0.53, z_plat + 0.995), (0.12, 0.16, 0.015), p["led_amber"])
        st.box((gp_x, yg + 0.635, z_plat + 0.72), (0.11, 0.016, 0.11), p["brt_led_green"])
    # Stainless side closure bar between eastmost pedestal (`2.30`) and east portal post (`2.54`)
    st.box((2.42, yg, z_plat + 0.48), (0.12, 0.08, 0.90), p["brt_stainless"])
    for xa_l, xb_l, flap_w in ((-0.18, 0.52, 0.22), (0.52, 1.22, 0.22), (1.22, 2.30, 0.40)):
        st.box((xa_l + 0.085 + 0.5 * flap_w, yg, z_plat + 0.50), (flap_w, 0.026, 0.64), p["brt_flap_red"])
        st.box((xb_l - 0.085 - 0.5 * flap_w, yg, z_plat + 0.50), (flap_w, 0.026, 0.64), p["brt_flap_red"])
    for wx_b in (1.22, 2.30):
        st.box((wx_b, yg + 0.638, z_plat + 0.48), (0.13, 0.016, 0.15), p["sign_blue"])
        st.box((wx_b, yg + 0.648, z_plat + 0.48), (0.075, 0.008, 0.085), p["sign_white"])

    # 9. P10 Modular 8-bay deep sky-blue rectangular-frame wire-grid & blue-white guide railings along `13.4 m` north transition platform (`Q25-BK-F` x/W=0.22..0.48 & `F01-BR-R`)
    def _throat_blue_box_rail(x0_r: float, y0_r: float, z0_r: float, x1_r: float, y1_r: float, z1_r: float, n_bays_r: int, with_white_boards: bool = False) -> None:
        h_r = 1.08
        for bi_r in range(n_bays_r):
            ua, ub = bi_r / n_bays_r, (bi_r + 1) / n_bays_r
            xa, ya, za = x0_r + ua * (x1_r - x0_r), y0_r + ua * (y1_r - y0_r), z0_r + ua * (z1_r - z0_r)
            xb, yb, zb = x0_r + ub * (x1_r - x0_r), y0_r + ub * (y1_r - y0_r), z0_r + ub * (z1_r - z0_r)
            st.box((xa, ya, za + 0.02), (0.12, 0.12, 0.04), p["brt_steel_dk"])
            st.box((xa, ya, za + 0.5 * h_r), (0.068, 0.068, h_r), p["brt_col_blue"])
            if bi_r == n_bays_r - 1:
                st.box((xb, yb, zb + 0.02), (0.12, 0.12, 0.04), p["brt_steel_dk"])
                st.box((xb, yb, zb + 0.5 * h_r), (0.068, 0.068, h_r), p["brt_col_blue"])
            # Outer sky-blue rectangular frame rails
            st.beam((xa, ya, za + h_r), (xb, yb, zb + h_r), 0.056, 0.048, p["brt_col_blue"])
            st.beam((xa, ya, za + h_r - 0.16), (xb, yb, zb + h_r - 0.16), 0.036, 0.032, p["brt_col_blue"])
            st.beam((xa, ya, za + 0.15), (xb, yb, zb + 0.15), 0.042, 0.036, p["brt_col_blue"])
            xm_r, ym_r, zm_r = 0.5 * (xa + xb), 0.5 * (ya + yb), 0.5 * (za + zb)
            bay_l = math.hypot(xb - xa, yb - ya)
            if with_white_boards and bi_r in (1, 3):
                # Blue-bordered white guidance panel bay (`蓝白导流栏分段`, `F01-BR-R`)
                st.box((xm_r, ym_r, zm_r + 0.53), (0.032, max(0.2, bay_l - 0.14), 0.64), p["sign_white"])
                st.box((xm_r, ym_r, zm_r + 0.78), (0.036, max(0.2, bay_l - 0.14), 0.12), p["sign_blue"])
            else:
                # Rectangular wire-grid infill (`深蓝金属方框网格护栏`, `Q25-BK-F`)
                for z_g_bar in (0.39, 0.65):
                    st.beam((xa, ya, za + z_g_bar), (xb, yb, zb + z_g_bar), 0.018, 0.018, p["brt_col_blue"])
                for kv_r in range(1, 6):
                    uv = kv_r / 6.0
                    vx_r, vy_r, vz_r = xa + uv * (xb - xa), ya + uv * (yb - ya), za + uv * (zb - za)
                    st.cylinder((vx_r, vy_r, vz_r + 0.15), (vx_r, vy_r, vz_r + h_r - 0.16), 0.011, p["brt_stainless"], segments=5)

    # West transition railing: 3 ramp bays (`25.00->29.80`) + 4 apron bays (`29.80->35.30`) + 2 taper bays (`35.30->38.25`) = 9/8 visible blue-frame bays into central stair!
    _throat_blue_box_rail(-px_p, py0 + 0.15, z_plat, -px_p, y_ramp_n, z_apron, 3, with_white_boards=False)
    _throat_blue_box_rail(-px_p, y_ramp_n, z_apron, -px_p, 35.20, z_apron, 4, with_white_boards=False)
    _throat_blue_box_rail(-px_p, 35.20, z_apron, -1.66, y_throat_n + 0.15, z_apron, 2, with_white_boards=False)
    # East transition railing: 1 south bay (`18.75->20.54`) + 2 portal-span bays (`20.82->24.78`, `Q35-ST-R`!) + 3 ramp bays + 3 apron bays stopping at `ly = 33.90`
    _throat_blue_box_rail(px_p, 18.75, z_plat, px_p, py_port_s - 0.14, z_plat, 1, with_white_boards=False)
    _throat_blue_box_rail(px_p, py_port_s + 0.14, z_plat, px_p, py_port_n - 0.14, z_plat, 2, with_white_boards=False)
    _throat_blue_box_rail(px_p, py0 + 0.15, z_plat, px_p, y_ramp_n, z_apron, 3, with_white_boards=True)
    _throat_blue_box_rail(px_p, y_ramp_n, z_apron, px_p, 33.90, z_apron, 3, with_white_boards=True)
    st.box((px_p + 0.035, y_ramp_n + 0.15, z_apron + 0.62), (0.03, 0.34, 0.34), p["sign_blue"])
    st.box((px_p + 0.050, y_ramp_n + 0.15, z_apron + 0.62), (0.015, 0.20, 0.20), p["sign_white"])


def _catenary_corridor_cx(wy: float) -> float:
    """True centerline of the 20.17 m central BRT corridor (`0.5 * (wm_inner + em_inner)`)."""
    return 0.5 * (interp_cx(CX_WEST_MAIN, wy) + interp_cx(CX_EAST_MAIN, wy))


def _build_trolleybus_catenary(root, p):
    # Outside `[-10655, -10498]`, emit bit-for-bit identical BJ13 geometry (zero diff on `F06`, `F01-TL`, `Route_01`, `F02`);
    # inside the station zone `[-10655, -10498]`, confine masts & cross-arms strictly inside the central BRT corridor
    # (`S16_axis` north-throat mast & `F01-BR-F` south-of-island mast, eliminating the `+6.8 m` East Main overhang).
    mast_ys = (
        -10968.0, -10922.0, -10876.0, -10830.0, -10784.0, -10738.0, -10692.0,
        -10644.0, -10599.8, -10587.0, -10545.8, -10496.5, -10468.0, -10425.0,
        -10378.0, -10330.0, -10282.0, -10234.0, -10186.0, -10138.0, -10092.0, -10048.0, -10006.0,
    )
    for wy in mast_ys:
        in_station_zone = -10655.0 <= wy <= -10495.0
        if not in_station_zone:
            em_cx = interp_cx(CX_EAST_MAIN, wy)
            wm_cx = interp_cx(CX_WEST_MAIN, wy)
            cx_world = 0.5 * (wm_cx + 5.5 + em_cx - 5.5)
            mx, my = w2l(cx_world, wy)
            z_arm, z_wire = 6.18, 5.56
            root.box((mx, my, 0.08), (0.46, 0.46, 0.24), p["res_plinth"])
            root.box((mx, my, 0.21), (0.34, 0.34, 0.05), p["cat_steel"])
            root.cylinder((mx, my, 0.20), (mx, my, z_arm + 1.35), 0.13, p["cat_steel"], segments=10, r2=0.085)
            root.beam((mx - 5.8, my, z_arm), (mx + 5.8, my, z_arm), 0.075, 0.09, p["cat_steel"])
            root.beam((mx, my, z_arm + 0.92), (mx + 5.0, my, z_arm + 0.03), 0.035, 0.035, p["cat_steel"])
            root.beam((mx, my, z_arm + 0.92), (mx - 5.0, my, z_arm + 0.03), 0.035, 0.035, p["cat_steel"])
            for tr_dx in (3.25, -3.25):
                root.beam((mx + tr_dx - 0.45, my, z_wire + 0.16), (mx + tr_dx + 0.45, my, z_wire + 0.16), 0.032, 0.032, p["cat_insul"])
                root.cylinder((mx + tr_dx, my, z_wire + 0.16), (mx + tr_dx, my, z_arm), 0.020, p["cat_steel"], segments=6)
                for pair_dx in (-0.30, 0.30):
                    root.cylinder((mx + tr_dx + pair_dx, my, z_wire), (mx + tr_dx + pair_dx, my, z_wire + 0.17), 0.028, p["cat_insul"], segments=6)
            continue

        c_corr = _catenary_corridor_cx(wy)
        is_open_plat = abs(wy - (-10587.0)) < 1.0
        is_north_throat = abs(wy - (-10545.8)) < 1.0
        is_brg_north = abs(wy - (-10496.5)) < 1.0
        if is_open_plat:
            # Group 5 Verified by `Q35-SG-R` (`M_south` x/W=0.242 right south of open-air north sliding door `ly=-8.36 m`) & `Q01-F01-F`:
            # stands on open-air platform axis (`ly=-10.00 m`, 6.66 m south of canopy south eave, zero canopy collision & zero lane intrusion!)
            cx_world = -5175.4 - (-10587.0 - (-10577.0)) * math.sin(0.0385)
            arm_l, arm_r = -6.85, 3.15
            z_arm, z_wire = 5.96, 5.52
            tr_offsets = ((c_corr + 4.35) - cx_world, (c_corr - 4.25) - cx_world)
        elif is_north_throat:
            # Verified by `Q25-BK-F` (x/W=0.422) & `Q25-BK-R` (x/W=0.395): inside north transition platform (`ly=+31.2 m`)
            cx_world = -5175.4 - (-10545.8 - (-10577.0)) * math.sin(0.0385) - 0.42
            arm_l, arm_r = -5.55, 5.85
            z_arm, z_wire = 5.64, 5.16
            tr_offsets = ((c_corr + 4.35) - cx_world, (c_corr - 4.25) - cx_world)
        elif is_brg_north:
            # Unified bridge-north BRT median mast (`Q01-F01-R` top-left: carries BOTH catenary cross-arm AND `快速公交 ↓` sign!)
            cx_world = c_corr
            arm_l, arm_r = -5.55, 5.35
            z_arm, z_wire = 5.86, 5.26
            tr_offsets = (4.35, -4.25)
        else:
            cx_world = c_corr
            z_arm, z_wire = 6.18, 5.56
            arm_l, arm_r = -5.60, 5.60
            tr_offsets = (4.35, -4.25)

        mx, my = w2l(cx_world, wy)
        z_pole_top = 7.65 if is_north_throat else (6.55 if is_brg_north else (z_arm + 1.22))
        z_base_col = 0.36 if is_open_plat else (0.22 if is_north_throat else 0.065)
        root.box((mx, my, 0.5 * (-0.05 + z_base_col + 0.06)), (0.44, 0.44, z_base_col + 0.11), p["res_plinth"])
        root.box((mx, my, z_base_col + 0.07), (0.34, 0.34, 0.05), p["cat_steel"])
        root.cylinder((mx, my, z_base_col + 0.06), (mx, my, z_pole_top), 0.132, p["cat_steel"], segments=10, r2=0.085)
        root.beam((mx + arm_l, my, z_arm), (mx + arm_r, my, z_arm), 0.075, 0.09, p["cat_steel"])
        if arm_r > 1.2 and not is_brg_north:
            brace_z = (z_arm + 0.72) if is_north_throat else (z_arm + 0.88)
            brace_x = mx + arm_r - 0.55
            root.beam((mx, my, brace_z), (brace_x, my, z_arm + 0.03), 0.032, 0.032, p["cat_steel"])
        if arm_l < -1.2 and not is_brg_north:
            brace_z = (z_arm + 0.72) if is_north_throat else (z_arm + 0.88)
            brace_x = mx + arm_l + 0.55
            root.beam((mx, my, brace_z), (brace_x, my, z_arm + 0.03), 0.032, 0.032, p["cat_steel"])
        for tr_dx in tr_offsets:
            # Triangular insulated suspension dropper yoke (`三角绝缘吊点`, `Q25-BK-F` x/W=0.33..0.38)
            root.beam((mx + tr_dx - 0.48, my, z_wire + 0.17), (mx + tr_dx + 0.48, my, z_wire + 0.17), 0.034, 0.034, p["cat_insul"])
            root.cylinder((mx + tr_dx, my, z_wire + 0.17), (mx + tr_dx, my, z_arm), 0.022, p["cat_steel"], segments=6)
            for pair_dx in (-0.30, 0.30):
                root.beam((mx + tr_dx, my, z_arm - 0.04), (mx + tr_dx + pair_dx, my, z_wire + 0.17), 0.018, 0.018, p["cat_steel"])
                root.cylinder((mx + tr_dx + pair_dx, my, z_wire), (mx + tr_dx + pair_dx, my, z_wire + 0.18), 0.028, p["cat_insul"], segments=6)

    # P11 Under-bridge insulated fiberglass guide troughs & soffit brackets (`wy = -10522.7..-10519.3`, contact wire Z = 4.900 m below 5.180 m soffit)
    c_corr_ub = _catenary_corridor_cx(-10521.0)
    mx_ub0, my_ub0 = w2l(c_corr_ub, -10522.7)
    _, my_ub1 = w2l(c_corr_ub, -10519.3)
    for tr_dx in (4.35, -4.25):
        for my_u in (my_ub0, my_ub1):
            root.box((mx_ub0 + tr_dx, my_u, 5.13), (1.06, 0.18, 0.12), p["cat_steel"])
            for pair_dx in (-0.30, 0.30):
                root.cylinder((mx_ub0 + tr_dx + pair_dx, my_u, 4.90), (mx_ub0 + tr_dx + pair_dx, my_u, 5.09), 0.032, p["cat_insul"], segments=6)
        for pair_dx in (-0.30, 0.30):
            root.beam((mx_ub0 + tr_dx + pair_dx, my_ub0 - 0.18, 4.95), (mx_ub0 + tr_dx + pair_dx, my_ub1 + 0.18, 4.95), 0.09, 0.04, p["cat_insul"])

    wire_profile = [
        (-10995.0, 5.56), (-10876.0, 5.56), (-10738.0, 5.56),
        (-10644.0, 5.56), (-10622.0, 5.56), (-10599.8, 5.56), (-10587.0, 5.52),
        (-10545.8, 5.16), (-10522.7, 4.90), (-10519.3, 4.90), (-10496.5, 5.26),
        (-10468.0, 5.56), (-10378.0, 5.56), (-10282.0, 5.56), (-10186.0, 5.56),
        (-10092.0, 5.56), (-10001.5, 5.56),
    ]
    for side_idx in (0, 1):
        pts_3d = []
        for wy_w, zw in wire_profile:
            c_corr = _catenary_corridor_cx(wy_w)
            in_island = -10655.0 <= wy_w <= -10495.0
            tdx = (4.35 if side_idx == 0 else -4.25) if in_island else (3.25 if side_idx == 0 else -3.25)
            lx_w, ly_w = w2l(c_corr + tdx, wy_w)
            pts_3d.append((lx_w, ly_w, zw))
        for (x0, y0, z0), (x1, y1, z1) in zip(pts_3d, pts_3d[1:]):
            for pair_dx in (-0.30, 0.30):
                root.cylinder((x0 + pair_dx, y0, z0), (x1 + pair_dx, y1, z1), 0.014, p["cat_wire"], segments=5, caps=False)
            if z0 > 5.0 and z1 > 5.0:
                root.cylinder((x0, y0, z0 + 0.44), (x1, y1, z1 + 0.44), 0.010, p["cat_steel"], segments=5, caps=False)


def _build_pedestrian_overpass_and_signs(root, p):
    wy_brg = -10521.0
    es_outer_brg = interp_cx(CX_EAST_SERVICE, wy_brg) + 0.5 * W_EAST_SERVICE
    ws_outer_brg = interp_cx(CX_WEST_SERVICE, wy_brg) - 0.5 * W_WEST_SERVICE
    wx_west = ws_outer_brg - 4.05
    wx_east = es_outer_brg + 3.45
    sx0, sx1 = -5177.68, -5175.42
    stair_open_x0, stair_open_x1 = sx0 + 0.12, sx1 - 0.12

    # Round 05 Group 2 Trapezoidal Box-Girder with Deep Dark Sloped Webs & Recessed Soffit (`Q25-BR-R/F` & `F01-BR-R` thick dark soffit band!):
    #   - Preserves `Z_soffit >= 5.165 m` vehicle & contact-wire clearance 100%;
    #   - Bottom soffit (`wy_brg ± 1.30 m, Z = 5.18 m`) flares via dark sloped trapezoidal webs (`Z = 5.18 -> 5.56 m`) out to `wy_brg ± 1.66 m`,
    #     underneath the sunlit cantilevered cream-white upper deck fascia (`wy_brg ± 1.78 m, Z = 5.55..5.92 m`) + overhanging cornice (`5.90..6.14 m`)!
    half_d = 1.78
    half_d_bot = 1.30
    half_d_web = 1.66
    n_gbays = max(16, int(math.ceil((wx_east - wx_west) / 3.8)))
    _, y_bot_s = w2l(wx_west, wy_brg - half_d_bot)
    _, y_bot_n = w2l(wx_west, wy_brg + half_d_bot)
    _, y_web_s = w2l(wx_west, wy_brg - half_d_web)
    _, y_web_n = w2l(wx_west, wy_brg + half_d_web)
    for gb_i in range(n_gbays):
        gxa = wx_west + (gb_i / n_gbays) * (wx_east - wx_west)
        gxb = wx_west + ((gb_i + 1) / n_gbays) * (wx_east - wx_west)
        _box_w(root, gxa, gxb, wy_brg - half_d_bot, wy_brg + half_d_bot, 5.18, 5.30, p["brg_soffit_shadow"])
        _box_w(root, gxa, gxb, wy_brg - half_d_web, wy_brg + half_d_web, 5.50, 5.57, p["brg_soffit_shadow"])
        _box_w(root, gxa, gxb, wy_brg - half_d, wy_brg + half_d, 5.55, 5.92, p["brg_fascia_cream"])
        qxa, _ = w2l(gxa, wy_brg)
        qxb, _ = w2l(gxb, wy_brg)
        # South & North inward-sloping dark trapezoidal box-girder webs (`斜腹板暗带`)
        root.quad((qxa, y_bot_s, 5.18), (qxb, y_bot_s, 5.18), (qxb, y_web_s, 5.55), (qxa, y_web_s, 5.55), p["brg_soffit_shadow"])
        root.quad((qxb, y_bot_n, 5.18), (qxa, y_bot_n, 5.18), (qxa, y_web_n, 5.55), (qxb, y_web_n, 5.55), p["brg_soffit_shadow"])
        if gb_i > 0:
            _box_w(root, gxa - 0.08, gxa + 0.08, wy_brg - half_d_bot + 0.06, wy_brg + half_d_bot - 0.06, 5.166, 5.24, p["brg_conc_dk"])
    # Upper overhanging south & north deck curbs & drip cornices (`Q25-BR-R` & `Q35-RP-R`), leaving open portals at West T-junction & Central stair!
    w_t_open0, w_t_open1 = ws_outer_brg - 3.38, ws_outer_brg - 1.32
    for cxa, cxb in ((wx_west, w_t_open0), (w_t_open1, wx_east)):
        n_cbn = max(1, int(math.ceil((cxb - cxa) / 3.8)))
        for cb_i in range(n_cbn):
            ca = cxa + (cb_i / n_cbn) * (cxb - cxa)
            cb = cxa + ((cb_i + 1) / n_cbn) * (cxb - cxa)
            _box_w(root, ca, cb, wy_brg + (half_d - 0.14), wy_brg + (half_d + 0.08), 5.88, 6.14, p["brg_conc"])
    for cxa, cxb in ((wx_west, w_t_open0), (w_t_open1, stair_open_x0), (stair_open_x1, wx_east)):
        n_cb = max(1, int(math.ceil((cxb - cxa) / 3.8)))
        for cb_i in range(n_cb):
            ca = cxa + (cb_i / n_cb) * (cxb - cxa)
            cb = cxa + ((cb_i + 1) / n_cb) * (cxb - cxa)
            _box_w(root, ca, cb, wy_brg - (half_d + 0.08), wy_brg - (half_d - 0.14), 5.88, 6.14, p["brg_conc"])
    # Box-girder lower scupper drainpipes (`泄水管`, `Q25-BR-R` x/W=0.365, 0.565 along south & north lower fascia)
    for wx_dr in (-5206.5, -5197.2, -5188.4, -5181.6, -5171.8, -5163.2, -5154.5):
        for sgn_dr in (-1.0, 1.0):
            dx_l, dy_l = w2l(wx_dr, wy_brg + sgn_dr * (half_d - 0.04))
            root.cylinder((dx_l, dy_l, 5.26), (dx_l, dy_l + sgn_dr * 0.19, 5.20), 0.042, p["brg_conc_dk"], segments=6)

    # Dense vertical-baluster silver pedestrian bridge railings (`桥面密竖杆扶栏`, ~0.24 m baluster pitch, open at West T-arms & Central stair!)
    x0_l, y_s = w2l(wx_west, wy_brg - half_d)
    x1_l, _ = w2l(wx_east, wy_brg - half_d)
    xw_open0, _ = w2l(w_t_open0, wy_brg - half_d)
    xw_open1, _ = w2l(w_t_open1, wy_brg - half_d)
    xs_open0, _ = w2l(stair_open_x0, wy_brg - half_d)
    xs_open1, _ = w2l(stair_open_x1, wy_brg - half_d)
    _, y_n = w2l(wx_west, wy_brg + half_d)
    for xa_r, xb_r in ((x0_l, xw_open0), (xw_open1, xs_open0), (xs_open1, x1_l)):
        if xb_r - xa_r < 0.20:
            continue
        n_rb = max(1, int(math.ceil((xb_r - xa_r) / 3.8)))
        for rb_i in range(n_rb):
            ra = xa_r + (rb_i / n_rb) * (xb_r - xa_r)
            rb = xa_r + ((rb_i + 1) / n_rb) * (xb_r - xa_r)
            root.beam((ra, y_s, 7.06), (rb, y_s, 7.06), 0.058, 0.058, p["brg_rail"])
            root.beam((ra, y_s, 6.92), (rb, y_s, 6.92), 0.036, 0.036, p["brg_rail"])
            root.beam((ra, y_s, 6.22), (rb, y_s, 6.22), 0.038, 0.038, p["brg_rail"])
        n_p = max(2, int(round((xb_r - xa_r) / 0.24)))
        for kp in range(n_p + 1):
            xp = xa_r + (kp / n_p) * (xb_r - xa_r)
            r_bal = 0.024 if kp % 8 == 0 else 0.013
            z_b0 = 6.12 if kp % 8 == 0 else 6.22
            root.cylinder((xp, y_s, z_b0), (xp, y_s, 7.05), r_bal, p["brg_rail"], segments=6)
    for xa_r, xb_r in ((x0_l, xw_open0), (xw_open1, x1_l)):
        if xb_r - xa_r < 0.20:
            continue
        n_rbn = max(1, int(math.ceil((xb_r - xa_r) / 3.8)))
        for rb_i in range(n_rbn):
            ra = xa_r + (rb_i / n_rbn) * (xb_r - xa_r)
            rb = xa_r + ((rb_i + 1) / n_rbn) * (xb_r - xa_r)
            root.beam((ra, y_n, 7.06), (rb, y_n, 7.06), 0.058, 0.058, p["brg_rail"])
            root.beam((ra, y_n, 6.92), (rb, y_n, 6.92), 0.036, 0.036, p["brg_rail"])
            root.beam((ra, y_n, 6.22), (rb, y_n, 6.22), 0.038, 0.038, p["brg_rail"])
        n_pn = max(2, int(round((xb_r - xa_r) / 0.24)))
        for kp in range(n_pn + 1):
            xp = xa_r + (kp / n_pn) * (xb_r - xa_r)
            r_bal = 0.024 if kp % 8 == 0 else 0.013
            z_b0 = 6.12 if kp % 8 == 0 else 6.22
            root.cylinder((xp, y_n, z_b0), (xp, y_n, 7.05), r_bal, p["brg_rail"], segments=6)

    # All 5 circular bridge piers (`r = 0.52 m`) + deeper sculptural hammerhead cap beams (`锤形深盖梁 Z = 4.34..5.18 m`, `Q25-BR-R` & `Q25-BR-F`!)
    for wx_pier in (ws_outer_brg - 2.35, west_div_cx(wy_brg), -5177.52, east_div_cx(wy_brg), es_outer_brg + 2.25):
        px, py = w2l(wx_pier, wy_brg)
        root.cylinder((px, py, -0.05), (px, py, 0.24), 0.60, p["brg_conc_dk"], segments=14)
        root.cylinder((px, py, 0.22), (px, py, 4.42), 0.52, p["brg_fascia_cream"], segments=16)
        # Deep flared hammerhead cap beam (`Z = 4.34 -> 5.18 m`, `2.68 m` N-S span tucked cleanly under `2.60 m` dark soffit!)
        root.box((px, py, 4.54), (1.14, 1.48, 0.40), p["brg_conc"])
        root.beam((px, py - 0.62, 4.40), (px, py - 1.32, 4.98), 1.16, 0.38, p["brg_conc"])
        root.beam((px, py + 0.62, 4.40), (px, py + 1.32, 4.98), 1.16, 0.38, p["brg_conc"])
        root.box((px, py, 5.06), (1.24, 2.68, 0.26), p["brg_conc_dk"])

    # P05 Bridge-north dark-charcoal management kiosk + continuous sky-blue square-grid fence (`Q25-BR-R` x/W=0.600..0.635 & `Q01-F01-R`)
    kx0, kx1, ky0, ky1 = -5180.95, -5178.55, wy_brg - 0.35, wy_brg + 2.35
    _box_w(root, kx0 - 0.08, kx1 + 0.08, ky0 - 0.08, ky1 + 0.08, -0.05, 0.16, p["brg_conc"])
    _box_w(root, kx0, kx1, ky0, ky1, 0.16, 2.64, p["brt_kiosk_dark"])
    _box_w(root, kx0 - 0.14, kx1 + 0.14, ky0 - 0.14, ky1 + 0.14, 2.64, 2.78, p["brg_cheek_bluegrey"])
    # White-framed vertical windows on east (`Q01-F01-R`) AND west (`Q25-BR-R` x/W=0.605) walls + north service door
    for wx_kw in (kx0, kx1):
        _box_w(root, wx_kw - 0.03, wx_kw + 0.03, ky0 + 0.85, ky0 + 1.65, 1.12, 2.12, p["sign_white"])
        _box_w(root, wx_kw - 0.04, wx_kw + 0.04, ky0 + 0.94, ky0 + 1.56, 1.22, 2.02, p["res_glass"])
        _box_w(root, wx_kw - 0.045, wx_kw + 0.045, ky0 + 0.92, ky0 + 1.58, 1.60, 1.65, p["sign_white"])
    _box_w(root, kx0 + 0.72, kx0 + 1.56, ky1 - 0.02, ky1 + 0.03, 0.22, 2.24, p["brt_steel_dk"])

    def _blue_grid_fence_run(fxa: float, fya: float, fxb: float, fyb: float) -> None:
        seg_len = math.hypot(fxb - fxa, fyb - fya)
        n_bays = max(1, int(round(seg_len / 1.55)))
        for bi_f in range(n_bays):
            u0, u1 = bi_f / n_bays, (bi_f + 1) / n_bays
            p0x, p0y = w2l(fxa + u0 * (fxb - fxa), fya + u0 * (fyb - fya))
            p1x, p1y = w2l(fxa + u1 * (fxb - fxa), fya + u1 * (fyb - fya))
            root.cylinder((p0x, p0y, -0.02), (p0x, p0y, 1.20), 0.026, p["brt_col_blue"], segments=6)
            if bi_f == n_bays - 1:
                root.cylinder((p1x, p1y, -0.02), (p1x, p1y, 1.20), 0.026, p["brt_col_blue"], segments=6)
            for z_bar, th_b in ((1.16, 0.045), (0.96, 0.026), (0.20, 0.036)):
                root.beam((p0x, p0y, z_bar), (p1x, p1y, z_bar), th_b, th_b, p["brt_col_blue"])
            for k_v in range(1, 6):
                uv = k_v / 6.0
                vx, vy = p0x + uv * (p1x - p0x), p0y + uv * (p1y - p0y)
                root.cylinder((vx, vy, 0.20), (vx, vy, 0.96), 0.011, p["brt_col_blue"], segments=5)
            for z_h in (0.45, 0.70):
                root.beam((p0x, p0y, z_h), (p1x, p1y, z_h), 0.016, 0.016, p["brt_col_blue"])

    # Continuous sky-blue square-grid fence enclosing bridge-north kiosk AND running along central stair west toe (`Q25-BR-R` & `Q25-BK-R`)
    fx0, fx1, fy1 = kx0 - 0.42, sx1 - 0.12, ky1 + 0.55
    _blue_grid_fence_run(fx0, fy1, fx1, fy1)
    _blue_grid_fence_run(fx1, wy_brg - 0.95, fx1, fy1)
    _blue_grid_fence_run(fx0, wy_brg - 1.15, fx0, fy1)
    _blue_grid_fence_run(fx0, wy_brg - 1.15, sx0 - 0.34, -10523.0)
    _blue_grid_fence_run(sx0 - 0.34, -10523.0, sx0 - 0.34, -10538.80)

    # Round 05 Group 2 Coaxial Dark-Charcoal Central Staircase with Upper Bridge-Head Landing (`-10522.78..-10523.95`),
    # Continuous Stepped Z-Cheek Stringer Band (`0.44 m` deep), Grounded Concrete Base Plinth (`Z = -0.05..0.28 m`), & Flush Toe Return!
    sy_top = -10521.95
    sy_head_s = -10523.95
    sy_mid_n, sy_mid_s = -10529.65, -10531.55
    sy_mid = 0.5 * (sy_mid_n + sy_mid_s)
    sy_toe_n, sy_bot = -10537.95, -10538.85
    z_g = -0.05
    # Continuous grounded light-grey concrete base plinth (`Z = -0.05..0.28 m`, `F01-BR-R` & `Q35-ST-R`)
    _box_w(root, sx0 - 0.06, sx1 + 0.06, sy_bot - 0.06, sy_top + 0.04, z_g, 0.28, p["brg_conc"])
    _box_w(root, sx0, sx1, sy_bot, sy_toe_n + 0.15, z_g, 0.64, p["brg_wall_charcoal"])
    _box_w(root, sx0, sx1, sy_mid_s, sy_mid_n, z_g, 2.66, p["brg_wall_charcoal"])
    _box_w(root, sx0, sx1, sy_head_s, sy_top, z_g, 5.48, p["brg_wall_charcoal"])
    for x_side, normal_out in ((sx0, -1.0), (sx1, 1.0)):
        xl, yl_bot = w2l(x_side, sy_bot)
        _, yl_toe = w2l(x_side, sy_toe_n)
        _, yl_ms = w2l(x_side, sy_mid_s)
        _, yl_mn = w2l(x_side, sy_mid_n)
        _, yl_hs = w2l(x_side, sy_head_s)
        _, yl_top = w2l(x_side, sy_top)
        if normal_out > 0:
            root.quad((xl, yl_bot, 0.26), (xl, yl_toe, 0.26), (xl, yl_toe, 0.68), (xl, yl_bot, 0.68), p["brg_wall_charcoal"])
            root.quad((xl, yl_toe, 0.26), (xl, yl_ms, 0.26), (xl, yl_ms, 2.84), (xl, yl_toe, 0.68), p["brg_wall_charcoal"])
            root.quad((xl, yl_ms, 0.26), (xl, yl_mn, 0.26), (xl, yl_mn, 2.84), (xl, yl_ms, 2.84), p["brg_wall_charcoal"])
            root.quad((xl, yl_mn, 0.26), (xl, yl_hs, 0.26), (xl, yl_hs, 5.56), (xl, yl_mn, 2.84), p["brg_wall_charcoal"])
            root.quad((xl, yl_hs, 0.26), (xl, yl_top, 0.26), (xl, yl_top, 5.56), (xl, yl_hs, 5.56), p["brg_wall_charcoal"])
        else:
            root.quad((xl, yl_toe, 0.26), (xl, yl_bot, 0.26), (xl, yl_bot, 0.68), (xl, yl_toe, 0.68), p["brg_wall_charcoal"])
            root.quad((xl, yl_ms, 0.26), (xl, yl_toe, 0.26), (xl, yl_toe, 0.68), (xl, yl_ms, 2.84), p["brg_wall_charcoal"])
            root.quad((xl, yl_mn, 0.26), (xl, yl_ms, 0.26), (xl, yl_ms, 2.84), (xl, yl_mn, 2.84), p["brg_wall_charcoal"])
            root.quad((xl, yl_hs, 0.26), (xl, yl_mn, 0.26), (xl, yl_mn, 2.84), (xl, yl_hs, 5.56), p["brg_wall_charcoal"])
            root.quad((xl, yl_top, 0.26), (xl, yl_hs, 0.26), (xl, yl_hs, 5.56), (xl, yl_top, 5.56), p["brg_wall_charcoal"])
        if normal_out < 0:
            # West wall single 2-pane white-framed casement maintenance window (`Q35-ST-F` & `Q25-BR-R` x/W=0.77..0.79)
            wy_win, z_win = -10528.9, 2.16
            wx_wf = x_side + normal_out * 0.03
            _box_w(root, wx_wf - 0.035, wx_wf + 0.035, wy_win - 0.38, wy_win + 0.38, z_win - 0.32, z_win + 0.32, p["sign_white"])
            _box_w(root, wx_wf - 0.045, wx_wf + 0.045, wy_win - 0.30, wy_win + 0.30, z_win - 0.24, z_win + 0.24, p["res_glass"])
            _box_w(root, wx_wf - 0.052, wx_wf + 0.052, wy_win - 0.03, wy_win + 0.03, z_win - 0.26, z_win + 0.26, p["sign_white"])
        else:
            # East wall verified `1 + 2` tall white-framed windows + ground AC condenser (`Q35-ST-R` x/W=0.846..0.917!)
            wx_wf = x_side + normal_out * 0.03
            for wy_win, z_win, hw_y in ((-10530.4, 2.02, 0.34), (-10526.8, 2.06, 0.34), (-10525.3, 2.06, 0.34)):
                _box_w(root, wx_wf - 0.035, wx_wf + 0.035, wy_win - hw_y, wy_win + hw_y, z_win - 0.40, z_win + 0.40, p["sign_white"])
                _box_w(root, wx_wf - 0.045, wx_wf + 0.045, wy_win - hw_y + 0.07, wy_win + hw_y - 0.07, z_win - 0.32, z_win + 0.32, p["res_glass"])
                _box_w(root, wx_wf - 0.052, wx_wf + 0.052, wy_win - hw_y + 0.05, wy_win + hw_y - 0.05, z_win + 0.06, z_win + 0.11, p["sign_white"])
            _box_w(root, sx1, sx1 + 0.32, -10527.0, -10526.2, 0.28, 0.76, p["ac_unit"])
    # Four recessed light-grey steel maintenance & equipment doors on West dark-charcoal wall (`Q25-BR-R` & `Q35-ST-F`)
    for dy0_d, dy1_d, dz1_d, is_double in (
        (-10526.6, -10524.0, 2.14, True),
        (-10533.6, -10531.9, 2.06, False),
        (-10535.8, -10534.2, 1.62, False),
    ):
        _box_w(root, sx0 - 0.035, sx0 + 0.01, dy0_d - 0.06, dy1_d + 0.06, 0.26, dz1_d + 0.06, p["brt_steel_dk"])
        _box_w(root, sx0 - 0.050, sx0 - 0.01, dy0_d, dy1_d, 0.28, dz1_d, p["brg_door_grey"])
        dym = 0.5 * (dy0_d + dy1_d)
        if is_double:
            _box_w(root, sx0 - 0.058, sx0 - 0.02, dym - 0.02, dym + 0.02, 0.28, dz1_d, p["brt_steel_dk"])
            _box_w(root, sx0 - 0.065, sx0 - 0.03, dym - 0.12, dym + 0.12, 1.04, 1.18, p["brt_stainless"])
        else:
            _box_w(root, sx0 - 0.065, sx0 - 0.03, dy0_d + 0.18, dy0_d + 0.26, 0.98, 1.12, p["brt_stainless"])
    # Small wall-mounted light-grey electrical cabinet under east mid-landing jog (`F01-BR-R` x/W=0.742)
    _box_w(root, sx1, sx1 + 0.14, sy_mid - 0.45, sy_mid + 0.35, 1.15, 1.72, p["ac_unit"])
    _box_w(root, sx1 + 0.02, sx1 + 0.15, sy_mid - 0.47, sy_mid + 0.37, 1.70, 1.75, p["brt_steel_dk"])

    # Horizontal upper bridge-head deck landing (`sy_head_s..sy_top`), mid-landing (`sy_mid_s..sy_mid_n`), and flush toe block (`sy_bot..sy_toe_n`)
    _box_w(root, sx0 + 0.16, sx1 - 0.16, sy_head_s, sy_top + 0.05, 5.56, 5.85, p["brg_conc"])
    _box_w(root, sx0 + 0.16, sx1 - 0.16, sy_head_s, sy_top + 0.05, 5.85, 5.88, p["brg_stair_red"])
    _box_w(root, sx0 + 0.16, sx1 - 0.16, sy_mid_s, sy_mid_n, 2.58, 2.83, p["brg_conc"])
    _box_w(root, sx0 + 0.16, sx1 - 0.16, sy_mid_s, sy_mid_n, 2.83, 2.86, p["brg_stair_red"])
    _box_w(root, sx0 + 0.16, sx1 - 0.16, sy_bot, sy_toe_n + 0.06, 0.02, 0.22, p["brg_conc"])

    for flight_y0, flight_y1, fz0, fz1, cz0, cz1, n_st in (
        (sy_toe_n, sy_mid_s, 0.22, 2.86, 0.86, 3.12, 11),
        (sy_mid_n, sy_head_s, 2.86, 5.88, 3.12, 6.14, 13),
    ):
        for si in range(n_st):
            t0, t1 = si / n_st, (si + 1) / n_st
            ya = flight_y0 + t0 * (flight_y1 - flight_y0)
            yb = flight_y0 + t1 * (flight_y1 - flight_y0)
            za = fz0 + t0 * (fz1 - fz0)
            zb = fz0 + t1 * (fz1 - fz0)
            _box_w(root, sx0 + 0.18, sx1 - 0.18, ya, yb + 0.05, max(0.04, za - 0.20), zb - 0.03, p["brg_conc"])
            _box_w(root, sx0 + 0.18, sx1 - 0.18, ya, yb + 0.05, zb - 0.03, zb, p["brg_stair_red"])
        for x_cheek in (sx0 + 0.07, sx1 - 0.07):
            cx_l, cy0_l = w2l(x_cheek, flight_y0)
            _, cy1_l = w2l(x_cheek, flight_y1)
            # Deeper `0.44 m` continuous blue-grey stepped cheek stringer + under-stringer dark shadow drip reveal (`桥梯暗面`, `Q35-ST-F/R` & `Q25-BR-R`)
            root.beam((cx_l, cy0_l, cz0 - 0.34), (cx_l, cy1_l, cz1 - 0.34), 0.20, 0.14, p["brg_soffit_shadow"])
            root.beam((cx_l, cy0_l, cz0 - 0.18), (cx_l, cy1_l, cz1 - 0.18), 0.30, 0.44, p["brg_cheek_bluegrey"])
            root.beam((cx_l, cy0_l, cz0 + 0.86), (cx_l, cy1_l, cz1 + 0.86), 0.055, 0.055, p["brg_rail"])
            root.beam((cx_l, cy0_l, cz0 + 0.50), (cx_l, cy1_l, cz1 + 0.50), 0.036, 0.036, p["brg_rail"])
            n_posts = max(7, int(round(abs(cy1_l - cy0_l) / 0.26)))
            for kp_s in range(n_posts + 1):
                u = kp_s / n_posts
                py_s = cy0_l + u * (cy1_l - cy0_l)
                pz_c = cz0 + u * (cz1 - cz0)
                root.cylinder((cx_l, py_s, pz_c + 0.04), (cx_l, py_s, pz_c + 0.86), 0.022 if kp_s % 6 == 0 else 0.013, p["brg_rail"], segments=6)
    # Horizontal cheek & handrail segments at upper bridge-head shelf (`sy_head_s..-10522.78`), mid-landing (`sy_mid_s..sy_mid_n`), and bottom toe return (`sy_bot..sy_toe_n`)
    for x_cheek in (sx0 + 0.07, sx1 - 0.07):
        _box_w(root, x_cheek - 0.15, x_cheek + 0.15, sy_head_s - 0.06, -10522.74, 5.70, 6.14, p["brg_cheek_bluegrey"])
        _box_w(root, x_cheek - 0.15, x_cheek + 0.15, sy_mid_s - 0.06, sy_mid_n + 0.06, 2.68, 3.12, p["brg_cheek_bluegrey"])
        _box_w(root, x_cheek - 0.15, x_cheek + 0.15, sy_bot - 0.02, sy_toe_n + 0.08, -0.04, 0.86, p["brg_cheek_bluegrey"])
        for h_ya, h_yb, h_zc in (
            (sy_head_s, -10522.78, 6.14),
            (sy_mid_s, sy_mid_n, 3.12),
            (sy_bot + 0.08, sy_toe_n, 0.86),
        ):
            cx_l, cy_a = w2l(x_cheek, h_ya)
            _, cy_b = w2l(x_cheek, h_yb)
            root.beam((cx_l, cy_a, h_zc + 0.86), (cx_l, cy_b, h_zc + 0.86), 0.055, 0.055, p["brg_rail"])
            root.beam((cx_l, cy_a, h_zc + 0.50), (cx_l, cy_b, h_zc + 0.50), 0.036, 0.036, p["brg_rail"])
            n_hp = max(3, int(round(abs(cy_b - cy_a) / 0.26)))
            for km_c in range(n_hp + 1):
                um_c = km_c / n_hp
                root.cylinder((cx_l, cy_a + um_c * (cy_b - cy_a), h_zc + 0.02), (cx_l, cy_a + um_c * (cy_b - cy_a), h_zc + 0.86), 0.015, p["brg_rail"], segments=6)

    # East sidewalk sloped concrete overpass ramp (`wy = -10522.8 -> -10563.0`):
    #   Group 2 upgrade: cream-white side fascia + dark shadow soffit on upper elevated span, and solid grounded concrete lower abutment (`ks_e = 0..2`)!
    rx_w_top = es_outer_brg + 2.25
    rx_w_bot = interp_cx(CX_EAST_SERVICE, -10563.0) + 0.5 * W_EAST_SERVICE + 2.45
    rx0_l, ry_bot = w2l(rx_w_bot, -10563.0)
    rx1_l, ry_top = w2l(rx_w_top, -10522.8)
    _box_w(root, rx_w_top - 1.12, wx_east, -10523.4, wy_brg - half_d + 0.06, 5.26, 5.56, p["brg_soffit_shadow"])
    _box_w(root, rx_w_top - 1.12, wx_east, -10523.4, wy_brg - half_d + 0.06, 5.55, 5.92, p["brg_fascia_cream"])
    _box_w(root, rx_w_bot - 1.12, rx_w_bot + 1.12, -10564.8, -10561.2, -0.05, 0.48, p["brg_conc"])
    _box_w(root, rx_w_bot - 1.10, rx_w_bot + 1.10, -10566.0, -10564.6, -0.05, 0.18, p["brg_conc"])
    for ks_e in range(12):
        ue0, ue1 = ks_e / 12.0, (ks_e + 1) / 12.0
        exa, eya = rx0_l + ue0 * (rx1_l - rx0_l), ry_bot + ue0 * (ry_top - ry_bot)
        exb, eyb = rx0_l + ue1 * (rx1_l - rx0_l), ry_bot + ue1 * (ry_top - ry_bot)
        if ks_e < 3:
            # Grounded solid lower concrete ramp abutment (`wy = -10563.0 -> -10552.95`, sealing lower soffit wedge gap!)
            ey_wa = -10563.0 + ue0 * (-10522.8 - (-10563.0))
            ey_wb = -10563.0 + ue1 * (-10522.8 - (-10563.0))
            ex_wa = rx_w_bot + 0.5 * (ue0 + ue1) * (rx_w_top - rx_w_bot)
            ez_m = 0.42 + 0.5 * (ue0 + ue1) * 5.12
            _box_w(root, ex_wa - 1.08, ex_wa + 1.08, ey_wa - 0.04, ey_wb + 0.04, -0.05, ez_m, p["brg_conc"])
        else:
            root.beam((exa, eya, 0.28 + ue0 * 5.12), (exb, eyb, 0.28 + ue1 * 5.12), 1.96, 0.30, p["brg_soffit_shadow"])
        root.beam((exa, eya, 0.52 + ue0 * 5.12), (exb, eyb, 0.52 + ue1 * 5.12), 2.24, 0.36, p["brg_fascia_cream"])
        for side_r in (-1.04, 1.04):
            root.beam((exa + side_r, eya, 1.32 + ue0 * 5.14), (exb + side_r, eyb, 1.32 + ue1 * 5.14), 0.055, 0.055, p["brg_rail"])
            root.beam((exa + side_r, eya, 0.96 + ue0 * 5.14), (exb + side_r, eyb, 0.96 + ue1 * 5.14), 0.036, 0.036, p["brg_rail"])
    for side_r in (-1.04, 1.04):
        for kp_e in range(25):
            ue = kp_e / 24.0
            epx = rx0_l + side_r + ue * (rx1_l - rx0_l)
            epy = ry_bot + ue * (ry_top - ry_bot)
            epz = 0.58 + ue * 5.14
            root.cylinder((epx, epy, epz), (epx, epy, epz + 0.74), 0.016, p["brg_rail"], segments=6)
    for ky_p in (-10550.0, -10536.5):
        u_p = (-10563.0 - ky_p) / (-10563.0 - (-10522.8))
        rpx = rx0_l + u_p * (rx1_l - rx0_l)
        _, rpy = w2l(0.0, ky_p)
        rz_top = 0.45 + u_p * 5.13
        root.cylinder((rpx, rpy, -0.05), (rpx, rpy, 0.18), 0.35, p["brg_conc_dk"], segments=12)
        root.cylinder((rpx, rpy, 0.16), (rpx, rpy, max(0.6, rz_top - 0.18)), 0.28, p["brg_conc"], segments=10)

    # Group 4 Verified West Sidewalk Bridge-Level T-Junction Overpass Access (`Q35-RP-F` & `Q35-RP-R` direct evidence!):
    #   - Eliminates Round 03 mid-height switchback stair (`-10536`);
    #   - South Arm (`wy = -10522.78 -> -10563.20`): single straight continuous gentle ramp (`wx_c = ws_out(wy) - 2.35 m`, `2.16 m` wide,
    #     `>= 1.27 m` clear sidewalk buffer from West Service Road!), with upper cream-grey girder on 2 rectangular concrete piers
    #     (`-10530.8, -10539.0`) and lower solid light-grey sloped concrete retaining wall base (`-10547.0 -> -10563.2`, `Z = -0.05..Z_deck`),
    #     plus the foreground brown bus-stop totem pole (`-10566.4`) & 4 black-yellow sidewalk bollards (`Q35-RP-F` x/W=0.19..0.42!);
    #   - North Arm (`wy = -10519.22 -> -10500.40`): single straight terracotta-stepped staircase descending directly NORTHWARD
    #     with a mid-flight landing (`-10510.7..-10508.9, Z = 2.96 m`) on a circular pier (`Q35-RP-R` x/W=0.635..0.765!);
    #   - West Service Road F-type cantilever double blue lane signs (`机动车道` / `非机动车道` at `wy = -10505.5, bottom Z = 5.23 m >= 5.05 m`).
    def _ws_out_at(wy_v: float) -> float:
        return interp_cx(CX_WEST_SERVICE, wy_v) - 0.5 * W_WEST_SERVICE

    wr_off = 2.35
    wr_w = 2.16
    half_wr = 0.5 * wr_w
    # 1) South Arm: straight continuous gentle ramp (`wy = -10522.78 -> -10563.20, Z_deck = 5.88 -> 0.10 m`),
    #    with upper elevated span on 1 square/rectangular concrete pier (`-10530.8`) and ~60% lower solid sloped concrete retaining wall (`-10539.2 -> -10563.2`)!
    wy_wr_top, wy_wr_wall, wy_wr_bot = -10522.78, -10539.20, -10563.20
    z_wr_top, z_wr_wall, z_wr_bot = 5.88, 3.55, 0.10
    n_wr_up = 6
    for ks_u in range(n_wr_up):
        ua, ub = ks_u / n_wr_up, (ks_u + 1) / n_wr_up
        ya = wy_wr_top + ua * (wy_wr_wall - wy_wr_top)
        yb = wy_wr_top + ub * (wy_wr_wall - wy_wr_top)
        za = z_wr_top + ua * (z_wr_wall - z_wr_top)
        zb = z_wr_top + ub * (z_wr_wall - z_wr_top)
        xa_l, ya_l = w2l(_ws_out_at(ya) - wr_off, ya)
        xb_l, yb_l = w2l(_ws_out_at(yb) - wr_off, yb)
        root.beam((xa_l, ya_l, za - 0.24), (xb_l, yb_l, zb - 0.24), wr_w - 0.10, 0.28, p["brg_conc_dk"])
        root.beam((xa_l, ya_l, za - 0.04), (xb_l, yb_l, zb - 0.04), wr_w, 0.34, p["brg_fascia_cream"])
        for s_r in (-half_wr + 0.07, half_wr - 0.07):
            root.beam((xa_l + s_r, ya_l, za + 0.88), (xb_l + s_r, yb_l, zb + 0.88), 0.052, 0.052, p["brg_rail"])
            root.beam((xa_l + s_r, ya_l, za + 0.52), (xb_l + s_r, yb_l, zb + 0.52), 0.034, 0.034, p["brg_rail"])
    for wy_wp in (-10530.8,):
        u_wp = (wy_wp - wy_wr_top) / (wy_wr_wall - wy_wr_top)
        z_wp = z_wr_top + u_wp * (z_wr_wall - z_wr_top) - 0.26
        px_w, py_w = w2l(_ws_out_at(wy_wp) - wr_off, wy_wp)
        root.box((px_w, py_w, 0.06), (0.76, 0.64, 0.22), p["brg_conc_dk"])
        root.box((px_w, py_w, 0.5 * (0.16 + z_wp)), (0.64, 0.54, z_wp - 0.16), p["brg_fascia_cream"])
    # Lower ~60% solid sloped concrete retaining-wall abutment (`wy = -10539.20 -> -10563.20`, subdivided into 8 grounded bays!)
    n_wr_low = 8
    for ks_l in range(n_wr_low):
        ua, ub = ks_l / n_wr_low, (ks_l + 1) / n_wr_low
        ya = wy_wr_wall + ua * (wy_wr_bot - wy_wr_wall)
        yb = wy_wr_wall + ub * (wy_wr_bot - wy_wr_wall)
        za = z_wr_wall + ua * (z_wr_bot - z_wr_wall)
        zb = z_wr_wall + ub * (z_wr_bot - z_wr_wall)
        zm = 0.5 * (za + zb)
        wxc_a, wxc_b = _ws_out_at(ya) - wr_off, _ws_out_at(yb) - wr_off
        _box_w(root, min(wxc_a, wxc_b) - half_wr + 0.04, max(wxc_a, wxc_b) + half_wr - 0.04, yb, ya + 0.03, -0.05, zm, p["brg_conc"])
        xa_l, ya_l = w2l(wxc_a, ya)
        xb_l, yb_l = w2l(wxc_b, yb)
        root.beam((xa_l, ya_l, za + 0.04), (xb_l, yb_l, zb + 0.04), wr_w + 0.04, 0.22, p["brg_fascia_cream"])
        for s_r in (-half_wr + 0.07, half_wr - 0.07):
            root.beam((xa_l + s_r, ya_l, za + 0.88), (xb_l + s_r, yb_l, zb + 0.88), 0.052, 0.052, p["brg_rail"])
            root.beam((xa_l + s_r, ya_l, za + 0.52), (xb_l + s_r, yb_l, zb + 0.52), 0.034, 0.034, p["brg_rail"])
    wxc_toe = _ws_out_at(wy_wr_bot) - wr_off
    _box_w(root, wxc_toe - half_wr, wxc_toe + half_wr, -10564.6, wy_wr_bot + 0.05, -0.05, 0.12, p["brg_conc"])
    n_bal_wr = 52
    for s_r in (-half_wr + 0.07, half_wr - 0.07):
        for kb_w in range(n_bal_wr + 1):
            uw = kb_w / n_bal_wr
            yw_b = wy_wr_top + uw * (wy_wr_bot - wy_wr_top)
            zw_b = z_wr_top + uw * (z_wr_bot - z_wr_top)
            bx_w, by_w = w2l(_ws_out_at(yw_b) - wr_off, yw_b)
            root.cylinder((bx_w + s_r, by_w, zw_b + 0.08), (bx_w + s_r, by_w, zw_b + 0.88), 0.022 if kb_w % 6 == 0 else 0.013, p["brg_rail"], segments=6)

    # Foreground West sidewalk brown bus-stop totem sign & short black-yellow bollards (`Q35-RP-F` x/W=0.05..0.23, strictly on sidewalk!)
    wy_bus_tot = -10566.4
    bt_x, bt_y = w2l(_ws_out_at(wy_bus_tot) - 1.18, wy_bus_tot)
    root.cylinder((bt_x, bt_y, -0.04), (bt_x, bt_y, 0.72), 0.048, p["rail_hood_blk"], segments=8)
    root.box((bt_x, bt_y, 1.42), (0.62, 0.09, 1.36), p["bk_dado_dark"])
    root.box((bt_x, bt_y - 0.05, 1.42), (0.54, 0.02, 1.18), p["res_ivory"])
    root.box((bt_x, bt_y - 0.06, 1.88), (0.54, 0.015, 0.22), p["shop_red"])
    root.cylinder((bt_x, bt_y - 0.04, 2.28), (bt_x, bt_y + 0.04, 2.28), 0.21, p["shop_red"], segments=14)
    for wy_sb in (-10574.2, -10571.8, -10569.4, -10567.2):
        sb_x, sb_y = w2l(_ws_out_at(wy_sb) - 0.52, wy_sb)
        root.cylinder((sb_x, sb_y, -0.03), (sb_x, sb_y, 0.72), 0.048, p["rail_hood_blk"], segments=8)
        root.cylinder((sb_x, sb_y, 0.54), (sb_x, sb_y, 0.63), 0.051, p["brt_trim_gold"], segments=8)

    # 2) North Arm: straight northward-descending terracotta-stepped staircase (`wy = -10519.22 -> -10500.40, Z = 5.88 -> 0.08 m`, `Q35-RP-R`!)
    wy_ns_top, wy_ns_m0, wy_ns_m1, wy_ns_bot = -10519.22, -10510.70, -10508.90, -10500.40
    z_ns_top, z_ns_mid, z_ns_bot = 5.88, 2.96, 0.08
    ns_w = 2.20
    half_ns = 0.5 * ns_w
    # Mid-landing slab (`-10510.70..-10508.90, Z = 2.66..2.96 m`) + circular concrete support column (`Q35-RP-R` x/W=0.655)
    wxc_nm = _ws_out_at(-10509.8) - wr_off
    _box_w(root, wxc_nm - half_ns, wxc_nm + half_ns, wy_ns_m0, wy_ns_m1, z_ns_mid - 0.30, z_ns_mid - 0.03, p["brg_fascia_cream"])
    _box_w(root, wxc_nm - half_ns + 0.14, wxc_nm + half_ns - 0.14, wy_ns_m0, wy_ns_m1, z_ns_mid - 0.03, z_ns_mid, p["brg_stair_red"])
    npx_m, npy_m = w2l(wxc_nm + 0.42, -10509.8)
    root.cylinder((npx_m, npy_m, -0.05), (npx_m, npy_m, 0.18), 0.32, p["brg_conc_dk"], segments=10)
    root.cylinder((npx_m, npy_m, 0.16), (npx_m, npy_m, z_ns_mid - 0.28), 0.26, p["brg_fascia_cream"], segments=12)
    wxc_nb = _ws_out_at(wy_ns_bot) - wr_off
    _box_w(root, wxc_nb - half_ns, wxc_nb + half_ns, wy_ns_bot - 0.10, wy_ns_bot + 1.25, -0.05, 0.12, p["brg_conc"])
    # Grounded light-grey solid sloped spandrel base under lower north stair flight (`wy = -10508.90 -> -10500.40`, `Q35-RP-R`!)
    for ks_nb in range(5):
        ua_n, ub_n = ks_nb / 5.0, (ks_nb + 1) / 5.0
        yna = wy_ns_m1 + ua_n * (wy_ns_bot - wy_ns_m1)
        ynb = wy_ns_m1 + ub_n * (wy_ns_bot - wy_ns_m1)
        znm = z_ns_mid + 0.5 * (ua_n + ub_n) * (z_ns_bot - z_ns_mid) - 0.18
        wx_n_m = _ws_out_at(0.5 * (yna + ynb)) - wr_off
        _box_w(root, wx_n_m - half_ns + 0.06, wx_n_m + half_ns - 0.06, yna - 0.03, ynb, -0.05, max(0.14, znm), p["brg_conc"])
    for fy0, fy1, fz0, fz1, n_st_w in (
        (wy_ns_top, wy_ns_m0, z_ns_top, z_ns_mid, 13),
        (wy_ns_m1, wy_ns_bot, z_ns_mid, z_ns_bot, 13),
    ):
        fxa_l, fya_l = w2l(_ws_out_at(fy0) - wr_off, fy0)
        fxb_l, fyb_l = w2l(_ws_out_at(fy1) - wr_off, fy1)
        if fz1 > 1.0:
            root.beam((fxa_l, fya_l, fz0 - 0.32), (fxb_l, fyb_l, fz1 - 0.32), ns_w - 0.16, 0.28, p["brg_conc_dk"])
        for si_n in range(n_st_w):
            tn0, tn1 = si_n / n_st_w, (si_n + 1) / n_st_w
            sya = fy0 + tn0 * (fy1 - fy0)
            syb = fy0 + tn1 * (fy1 - fy0)
            sz_top = fz0 + (tn0 + 0.5 / n_st_w) * (fz1 - fz0)
            swxc = _ws_out_at(0.5 * (sya + syb)) - wr_off
            _box_w(root, swxc - half_ns + 0.14, swxc + half_ns - 0.14, sya - 0.04, syb + 0.04, max(0.02, sz_top - 0.24), sz_top - 0.03, p["brg_conc"])
            _box_w(root, swxc - half_ns + 0.14, swxc + half_ns - 0.14, sya - 0.04, syb + 0.04, max(0.05, sz_top - 0.03), max(0.08, sz_top), p["brg_stair_red"])
        for s_chk in (-half_ns + 0.07, half_ns - 0.07):
            root.beam((fxa_l + s_chk, fya_l, fz0 + 0.04), (fxb_l + s_chk, fyb_l, fz1 + 0.04), 0.16, 0.34, p["brg_fascia_cream"])
            root.beam((fxa_l + s_chk, fya_l, fz0 + 0.96), (fxb_l + s_chk, fyb_l, fz1 + 0.96), 0.052, 0.052, p["brg_rail"])
            root.beam((fxa_l + s_chk, fya_l, fz0 + 0.58), (fxb_l + s_chk, fyb_l, fz1 + 0.58), 0.034, 0.034, p["brg_rail"])
            for kb_n in range(21):
                un = kb_n / 20.0
                px_n = fxa_l + s_chk + un * (fxb_l - fxa_l)
                py_n = fya_l + un * (fyb_l - fya_l)
                pz_n = fz0 + 0.14 + un * (fz1 - fz0)
                root.cylinder((px_n, py_n, pz_n), (px_n, py_n, pz_n + 0.82), 0.022 if kb_n % 5 == 0 else 0.013, p["brg_rail"], segments=6)
    _, nmy0 = w2l(wxc_nm, wy_ns_m0)
    _, nmy1 = w2l(wxc_nm, wy_ns_m1)
    nmx_c, _ = w2l(wxc_nm, -10509.8)
    for s_chk in (-half_ns + 0.07, half_ns - 0.07):
        root.beam((nmx_c + s_chk, nmy0, z_ns_mid + 0.96), (nmx_c + s_chk, nmy1, z_ns_mid + 0.96), 0.052, 0.052, p["brg_rail"])
        root.beam((nmx_c + s_chk, nmy0, z_ns_mid + 0.58), (nmx_c + s_chk, nmy1, z_ns_mid + 0.58), 0.034, 0.034, p["brg_rail"])
        for km_n in range(7):
            un_m = km_n / 6.0
            root.cylinder((nmx_c + s_chk, nmy0 + un_m * (nmy1 - nmy0), z_ns_mid + 0.08), (nmx_c + s_chk, nmy0 + un_m * (nmy1 - nmy0), z_ns_mid + 0.96), 0.014, p["brg_rail"], segments=6)

    # 3) Group 5 Co-located West Service Road F-type cantilever double blue lane-allocation arm (`机动车` / `非机动车`, `Q35-RP-R` x/W=0.53..0.63):
    #    Mounted directly on the `-10502.0` pre-bridge L-gantry mast (`wy = -10502.0`, eliminating any duplicate pole in `Q25-BR-F`!),
    #    cantilevering westward over West Service Road with sign bottom `Z = 5.23 m >= 5.05 m` full vehicle clearance.
    wfg_x, wfg_y = w2l(west_div_cx(-10502.0), -10502.0)
    root.beam((wfg_x - 0.14, wfg_y, 6.06), (wfg_x - 4.10, wfg_y, 6.06), 0.070, 0.070, p["brg_rail"])
    root.beam((wfg_x - 0.14, wfg_y, 5.42), (wfg_x - 4.10, wfg_y, 5.42), 0.062, 0.062, p["brg_rail"])
    for dx_ws_s, lbl_ws in ((-1.92, "机动车"), (-3.28, "非机动车")):
        root.box((wfg_x + dx_ws_s, wfg_y + 0.055, 5.74), (1.14, 0.035, 1.02), p["sign_blue"])
        root.box((wfg_x + dx_ws_s, wfg_y + 0.022, 5.74), (1.16, 0.025, 1.04), p["brt_stainless"])
        root.box((wfg_x + dx_ws_s, wfg_y + 0.078, 5.84), (0.48, 0.014, 0.26), p["sign_white"])
        root.text_3d(lbl_ws, (wfg_x + dx_ws_s, wfg_y + 0.082, 5.48), 0.19, p["sign_white"], local_yaw=math.pi, max_width=0.98, bold=True, depth=0.016)

    # P06 Pre-bridge L-shaped static West Main cantilevered traffic-signal & street-name gantry (`Q01-F01-R`, `Q25-BR-F` front & `Q25-BR-R` back!)
    wy_sig = -10502.0
    sx_g, sy_g = w2l(west_div_cx(wy_sig), wy_sig)
    root.box((sx_g, sy_g, 0.05), (0.54, 0.54, 0.22), p["res_plinth"])
    root.cylinder((sx_g, sy_g, 0.16), (sx_g, sy_g, 0.24), 0.22, p["cat_steel"], segments=12)
    root.cylinder((sx_g, sy_g, 0.22), (sx_g, sy_g, 6.14), 0.165, p["brg_rail"], segments=12, r2=0.145)
    # L-shaped bolted flange elbow & gusset connection (`L形悬臂主梁与法兰腋板`, `Q25-BR-R` x/W=0.278)
    root.box((sx_g + 0.16, sy_g, 5.95), (0.36, 0.26, 0.34), p["cat_steel"])
    root.beam((sx_g + 0.14, sy_g, 5.74), (sx_g + 0.56, sy_g, 5.92), 0.06, 0.14, p["cat_steel"])
    root.beam((sx_g + 0.05, sy_g, 5.95), (sx_g + 10.72, sy_g, 5.95), 0.15, 0.16, p["brg_rail"])
    # Slim luminaire/CCTV pole on `west_div_cx(-10516.8)` right before West bridge pier (`Q25-BR-F` x/W=0.76, `Test03_Drive_WM_01` right foreground)
    cx_cam, cy_cam = w2l(west_div_cx(-10516.8), -10516.8)
    root.box((cx_cam, cy_cam, 0.04), (0.30, 0.30, 0.16), p["res_plinth"])
    root.cylinder((cx_cam, cy_cam, -0.04), (cx_cam, cy_cam, 5.62), 0.068, p["brg_rail"], segments=8)
    root.box((cx_cam + 0.05, cy_cam + 0.06, 2.65), (0.24, 0.18, 0.36), p["ac_unit"])
    root.beam((cx_cam, cy_cam, 5.52), (cx_cam + 0.54, cy_cam + 0.24, 5.46), 0.04, 0.04, p["brg_rail"])
    root.box((cx_cam + 0.54, cy_cam + 0.26, 5.42), (0.15, 0.22, 0.12), p["ac_unit"])
    # Lower post-mounted bicycle/pedestrian vertical 3-aspect signal head + small blue plate (with grey aluminum backplate)
    root.box((sx_g + 0.08, sy_g + 0.13, 3.25), (0.28, 0.16, 0.88), p["rail_hood_blk"])
    root.box((sx_g + 0.08, sy_g + 0.12, 4.02), (0.38, 0.03, 0.44), p["sign_blue"])
    root.box((sx_g + 0.08, sy_g + 0.095, 4.02), (0.39, 0.02, 0.45), p["ac_unit"])
    # Two outer blue non-motorized / right-turn lane-allocation sign plates (`wx_post + 1.42, + 2.40`) + rear silver aluminum backplates & straps
    for dx_pl in (1.42, 2.40):
        root.box((sx_g + dx_pl, sy_g + 0.115, 5.95), (0.78, 0.03, 1.18), p["sign_blue"])
        root.box((sx_g + dx_pl, sy_g + 0.085, 5.95), (0.79, 0.025, 1.19), p["ac_unit"])
        for s_ch in (-0.24, 0.24):
            root.box((sx_g + dx_pl + s_ch, sy_g + 0.055, 5.95), (0.045, 0.045, 1.12), p["cat_steel"])
        root.box((sx_g + dx_pl, sy_g + 0.135, 5.95), (0.70, 0.012, 1.10), p["sign_white"])
        root.box((sx_g + dx_pl, sy_g + 0.145, 6.07), (0.62, 0.012, 0.76), p["sign_blue"])
        root.box((sx_g + dx_pl, sy_g + 0.145, 5.53), (0.62, 0.012, 0.24), p["sign_blue"])
    # Three 3-aspect vertical static traffic signal heads with sun-visor hoods & rear bracket clamps (`wx_post + 4.35, + 7.35, + 10.30`)
    for dx_sh, top_mat, bot_mat in (
        (4.35, p["rail_hood_blk"], p["brt_led_green"]),
        (7.35, p["rail_hood_blk"], p["brt_led_green"]),
        (10.30, p["sign_red"], p["rail_hood_blk"]),
    ):
        root.box((sx_g + dx_sh, sy_g + 0.12, 5.95), (0.35, 0.15, 1.04), p["rail_hood_blk"])
        root.box((sx_g + dx_sh, sy_g + 0.02, 5.95), (0.12, 0.08, 0.56), p["cat_steel"])
        for dz_l, l_mat in ((0.32, top_mat), (0.0, p["rail_hood_blk"]), (-0.32, bot_mat)):
            root.cylinder((sx_g + dx_sh, sy_g + 0.17, 5.95 + dz_l), (sx_g + dx_sh, sy_g + 0.29, 5.95 + dz_l), 0.125, p["rail_hood_blk"], segments=10)
            root.cylinder((sx_g + dx_sh, sy_g + 0.19, 5.95 + dz_l), (sx_g + dx_sh, sy_g + 0.25, 5.95 + dz_l), 0.102, l_mat, segments=10)
    # Circular blue Motor-Vehicle Lane disc (`蓝底机动车圆牌`, `wx_post + 6.32`) with grey aluminum rear disc
    root.cylinder((sx_g + 6.32, sy_g + 0.075, 5.95), (sx_g + 6.32, sy_g + 0.105, 5.95), 0.425, p["ac_unit"], segments=16)
    root.cylinder((sx_g + 6.32, sy_g + 0.105, 5.95), (sx_g + 6.32, sy_g + 0.14, 5.95), 0.42, p["sign_blue"], segments=16)
    root.box((sx_g + 6.32, sy_g + 0.05, 5.95), (0.08, 0.05, 0.72), p["cat_steel"])
    root.box((sx_g + 6.32, sy_g + 0.15, 5.91), (0.42, 0.015, 0.18), p["sign_white"])
    root.box((sx_g + 6.32, sy_g + 0.15, 6.04), (0.28, 0.015, 0.12), p["sign_white"])
    # Readable bilingual `↑ 南苑路 / NANYUAN Rd` blue street-name sign (`Q25-BR-F` front + `Q25-BR-R` grey aluminum backplate & twin U-channels, bottom Z=5.22m)
    for dx_h in (8.25, 9.25):
        root.box((sx_g + dx_h, sy_g + 0.06, 5.63), (0.05, 0.06, 0.74), p["cat_steel"])
    root.box((sx_g + 8.75, sy_g + 0.085, 5.50), (1.64, 0.025, 0.56), p["ac_unit"])
    root.box((sx_g + 8.75, sy_g + 0.115, 5.50), (1.62, 0.03, 0.55), p["sign_blue"])
    root.text_3d("↑ 南苑路", (sx_g + 8.75, sy_g + 0.145, 5.58), 0.19, p["sign_white"], local_yaw=math.pi, max_width=1.44, bold=True, depth=0.018)
    root.text_3d("NANYUAN Rd", (sx_g + 8.82, sy_g + 0.145, 5.36), 0.10, p["sign_white"], local_yaw=math.pi, max_width=1.22, bold=True, depth=0.015)

    # Unified bridge-north West-BRT `快速公交 ↓` overhead sign mounted on `-10496.5` BRT median mast (with rear aluminum backplate)
    wy_brt_g = -10496.5
    bg_x, bg_y = w2l(_catenary_corridor_cx(wy_brt_g), wy_brt_g)
    root.beam((bg_x, bg_y, 5.44), (bg_x - 5.50, bg_y, 5.44), 0.065, 0.065, p["cat_steel"])
    root.box((bg_x - 4.75, bg_y + 0.065, 5.65), (1.29, 0.025, 1.25), p["ac_unit"])
    root.box((bg_x - 4.75, bg_y + 0.095, 5.65), (1.28, 0.03, 1.24), p["sign_blue"])
    root.text_3d("快速公交", (bg_x - 4.75, bg_y + 0.125, 6.00), 0.18, p["sign_white"], local_yaw=math.pi, max_width=1.10, bold=True, depth=0.02)
    root.box((bg_x - 4.75, bg_y + 0.125, 5.65), (0.76, 0.02, 0.28), p["sign_white"])
    root.text_3d("↓", (bg_x - 4.75, bg_y + 0.125, 5.27), 0.22, p["sign_white"], local_yaw=math.pi, max_width=0.40, bold=True, depth=0.02)

    # Red-white striped warning bollard + `快速公交专用车道` sign on BRT side of West guardrail start (`wy = -10492.5`, grounded to Z=-0.04m)
    wy_nose_n = -10492.5
    nx_b, ny_b = w2l(interp_cx(CX_WEST_MAIN, wy_nose_n) + 5.64, wy_nose_n)
    root.box((nx_b, ny_b, 0.02), (0.28, 0.28, 0.12), p["res_plinth"])
    for bi_n in range(6):
        za_n = 0.04 + bi_n * 0.15
        root.cylinder((nx_b, ny_b, za_n), (nx_b, ny_b, za_n + 0.15), 0.078, p["sign_red"] if bi_n % 2 == 0 else p["sign_white"], segments=10)
    sx_bs = nx_b + 0.24
    root.cylinder((sx_bs, ny_b - 0.18, -0.04), (sx_bs, ny_b - 0.18, 2.58), 0.038, p["brg_rail"], segments=8)
    root.box((sx_bs, ny_b - 0.16, 2.16), (0.61, 0.02, 0.89), p["ac_unit"])
    root.box((sx_bs, ny_b - 0.13, 2.16), (0.60, 0.03, 0.88), p["sign_blue"])
    root.text_3d("快速公交", (sx_bs, ny_b - 0.10, 2.38), 0.11, p["sign_white"], local_yaw=math.pi, max_width=0.52, bold=True, depth=0.015)
    root.text_3d("专用车道", (sx_bs, ny_b - 0.10, 2.16), 0.11, p["sign_white"], local_yaw=math.pi, max_width=0.52, bold=True, depth=0.015)
    root.text_3d("↙", (sx_bs, ny_b - 0.10, 1.90), 0.16, p["sign_white"], local_yaw=math.pi, max_width=0.36, bold=True, depth=0.015)

    sb_wx, sb_wy = -5160.8, wy_brg - 1.98
    _box_w(root, sb_wx - 2.45, sb_wx + 2.45, sb_wy - 0.08, sb_wy, 5.55, 7.65, p["sign_blue"])
    _box_w(root, sb_wx - 2.50, sb_wx + 2.50, sb_wy - 0.04, sb_wy + 0.06, 5.50, 7.70, p["brg_rail"])
    sx_l, sy_l = w2l(sb_wx, sb_wy - 0.10)
    root.text_3d("↑ ↑ ↑ ↑ ↱", (sx_l, sy_l, 6.55), 0.86, p["sign_white"], local_yaw=0.0, max_width=4.4, bold=True, depth=0.04)

    dx_s, dy_s = w2l(east_div_cx(-10564.2), -10564.2)
    root.cylinder((dx_s, dy_s, -0.04), (dx_s, dy_s, 3.85), 0.065, p["brg_rail"], segments=8)
    root.box((dx_s, dy_s - 0.06, 3.10), (1.10, 0.06, 1.55), p["sign_cyan"])
    root.text_3d("辅路 ↱", (dx_s, dy_s - 0.10, 3.15), 0.34, p["sign_white"], local_yaw=0.0, max_width=0.98, bold=True, depth=0.03)

    # `F01-BK` verified Main-Road Entrance Sign (`南苑路 入口 ENTRANCE ↖`) + overhead cantilever blue lane-allocation gantry (`F01-BK-F/R`)
    ex_l, ey_l = w2l(east_div_cx(-10074.4), -10074.4)
    root.cylinder((ex_l, ey_l, -0.05), (ex_l, ey_l, 3.98), 0.064, p["brg_rail"], segments=8)
    root.box((ex_l, ey_l - 0.06, 3.58), (1.04, 0.04, 0.44), p["sign_white"])
    root.text_3d("南苑路", (ex_l, ey_l - 0.095, 3.63), 0.18, p["sign_red"], local_yaw=0.0, max_width=0.90, bold=True, depth=0.02)
    root.text_3d("NANYUAN Rd", (ex_l, ey_l - 0.095, 3.45), 0.09, p["rail_hood_blk"], local_yaw=0.0, max_width=0.90, bold=True, depth=0.015)
    root.box((ex_l, ey_l - 0.06, 2.95), (1.04, 0.04, 0.74), p["sign_blue"])
    root.text_3d("入 口", (ex_l, ey_l - 0.095, 3.12), 0.21, p["sign_white"], local_yaw=0.0, max_width=0.90, bold=True, depth=0.02)
    root.text_3d("ENTRANCE ↖", (ex_l, ey_l - 0.095, 2.80), 0.12, p["sign_white"], local_yaw=0.0, max_width=0.92, bold=True, depth=0.015)
    root.box((ex_l, ey_l - 0.06, 2.36), (1.04, 0.04, 0.38), p["sign_white"])
    for sx_c in (-0.25, 0.25):
        root.cylinder((ex_l + sx_c, ey_l - 0.095, 2.36), (ex_l + sx_c, ey_l - 0.075, 2.36), 0.13, p["sign_red"], segments=12)
        root.cylinder((ex_l + sx_c, ey_l - 0.098, 2.36), (ex_l + sx_c, ey_l - 0.088, 2.36), 0.095, p["sign_white"], segments=12)
    # Aluminum rear backing plate & clamp straps (`F01-BK-R` x/W=0.64..0.67)
    root.box((ex_l, ey_l - 0.025, 2.98), (1.06, 0.025, 1.66), p["brt_stainless"])
    for z_cl in (2.42, 3.00, 3.56):
        root.box((ex_l, ey_l + 0.01, z_cl), (1.08, 0.05, 0.045), p["cat_steel"])

    cx_g, cy_g = w2l(east_div_cx(-10071.2), -10071.2)
    root.cylinder((cx_g, cy_g, -0.05), (cx_g, cy_g, 5.78), 0.095, p["brg_rail"], segments=10, r2=0.080)
    root.beam((cx_g - 1.65, cy_g, 5.56), (cx_g + 5.20, cy_g, 5.56), 0.08, 0.08, p["brg_rail"])
    root.beam((cx_g - 1.65, cy_g, 5.18), (cx_g + 5.20, cy_g, 5.18), 0.06, 0.06, p["brg_rail"])
    root.box((cx_g + 2.35, cy_g - 0.06, 5.36), (1.18, 0.04, 0.96), p["sign_blue"])
    root.box((cx_g + 2.35, cy_g - 0.03, 5.36), (1.20, 0.025, 0.98), p["brt_stainless"])
    root.text_3d("机动车", (cx_g + 2.35, cy_g - 0.10, 5.36), 0.24, p["sign_white"], local_yaw=0.0, max_width=1.0, bold=True, depth=0.02)
    root.box((cx_g + 3.68, cy_g - 0.06, 5.36), (1.18, 0.04, 0.96), p["sign_blue"])
    root.box((cx_g + 3.68, cy_g - 0.03, 5.36), (1.20, 0.025, 0.98), p["brt_stainless"])
    root.text_3d("非机动车", (cx_g + 3.68, cy_g - 0.10, 5.36), 0.22, p["sign_white"], local_yaw=0.0, max_width=1.05, bold=True, depth=0.02)
    # West-cantilever round sign backplate on the same gantry (`F01-BK-R` x/W=0.728, bottom Z = 5.03m > 4.90m) + slim mast back-panel inside divider
    root.cylinder((cx_g - 1.48, cy_g - 0.06, 5.37), (cx_g - 1.48, cy_g - 0.03, 5.37), 0.34, p["brt_stainless"], segments=14)
    root.cylinder((cx_g - 1.48, cy_g - 0.075, 5.37), (cx_g - 1.48, cy_g - 0.055, 5.37), 0.33, p["sign_red"], segments=14)
    root.cylinder((cx_g - 1.48, cy_g - 0.082, 5.37), (cx_g - 1.48, cy_g - 0.068, 5.37), 0.25, p["sign_white"], segments=14)
    root.box((cx_g + 0.10, cy_g + 0.06, 3.65), (0.36, 0.03, 1.38), p["brt_stainless"])

    gx_l, gy_l = w2l(east_div_cx(-10032.0), -10032.0)
    root.box((gx_l, gy_l, 0.08), (0.38, 0.38, 0.26), p["res_plinth"])
    root.cylinder((gx_l, gy_l, 0.16), (gx_l, gy_l, 6.60), 0.14, p["brg_rail"], segments=10, r2=0.115)
    root.beam((gx_l, gy_l, 6.20), (gx_l - 7.4, gy_l, 6.20), 0.14, 0.14, p["brg_rail"])
    root.box((gx_l - 4.1, gy_l - 0.08, 5.95), (4.60, 0.05, 2.05), p["sign_blue"])
    root.box((gx_l - 4.1, gy_l - 0.04, 5.95), (4.64, 0.03, 2.08), p["brt_stainless"])
    root.text_3d("↑ 南四环  大红门", (gx_l - 4.1, gy_l - 0.14, 6.32), 0.34, p["sign_white"], local_yaw=0.0, max_width=4.2, bold=True, depth=0.03)
    root.text_3d("通久路  久敬庄路 →", (gx_l - 4.1, gy_l - 0.14, 5.56), 0.30, p["sign_white"], local_yaw=0.0, max_width=4.2, bold=True, depth=0.03)

    # Southbound West Main cantilever lane-guide gantry (`F01-TL-F` background right-center at `Y = -10428`)
    wg_x, wg_y = w2l(west_div_cx(-10428.0), -10428.0)
    root.box((wg_x, wg_y, 0.08), (0.40, 0.40, 0.22), p["res_plinth"])
    root.cylinder((wg_x, wg_y, 0.16), (wg_x, wg_y, 6.55), 0.14, p["brg_rail"], segments=10, r2=0.115)
    root.beam((wg_x, wg_y, 6.22), (wg_x + 7.2, wg_y, 6.22), 0.14, 0.14, p["brg_rail"])
    root.box((wg_x + 4.0, wg_y + 0.08, 5.98), (4.50, 0.08, 1.85), p["sign_blue"])
    root.text_3d("↑ ↑ ↑ ↑  南五环", (wg_x + 4.0, wg_y + 0.14, 6.02), 0.34, p["sign_white"], local_yaw=math.pi, max_width=4.1, bold=True, depth=0.03)


def _build_heyi_brick_slab(
    root,
    p,
    wx0: float,
    wx1: float,
    wy0: float,
    wy1: float,
    n_floors: int = 6,
    brick_key: str = "res_pink_brick",
    gable_key: str = "res_coral",
    z_ground: float = 0.72,
    variant_seed: int = 0,
    west_center_white_band: bool = False,
) -> None:
    """Authentic 1980s-90s Heyi Dongli East-West 6-storey coral-red brick residential slab (`F01-BR-F/R`, `S16_axis`, `Q35-RP-R`, `Q35-JM-F/R`):
    - Narrow West gable (`wx0`, ~14.2 m wide) facing Nanyuan Rd: solid coral-red brick with grounded stone/brick plinth,
      dark under-eave shadow band, and a single central column of small toilet/stair casement windows + staggered AC units
      (NO wide vertical white boxes and NO giant horizontal dark stripes on the West gable!).
    - Long South facade (`wy0`, ~46-58 m): 6 storeys of cantilevered 3-mullion white-sash enclosed glass sun-balconies (`0.56 m` projection)
      with lived-in dado variation (white/ivory panels, 1F dark security grilles, occasional upper sun-hoods) separated by brick piers.
    - Long North facade (`wy1`): alternating full-height white-plastered stair/kitchen vertical bays and coral-red brick bedroom bays.
    """
    fh = 2.86
    z_top = z_ground + n_floors * fh
    ym = 0.5 * (wy0 + wy1)

    # Grounded dark plinth (`墙脚`) + concrete drip sill
    _box_w(root, wx0 - 0.06, wx1 + 0.06, wy0 - 0.06, wy1 + 0.06, -0.05, z_ground, p["res_plinth"])
    _box_w(root, wx0 - 0.08, wx1 + 0.08, wy0 - 0.08, wy1 + 0.08, z_ground, z_ground + 0.08, p["res_trim"])

    # Main coral-red brick slab volume + slightly warmer coral-red West gable face
    _box_w(root, wx0 + 0.14, wx1 - 0.10, wy0 + 0.08, wy1 - 0.08, z_ground + 0.08, z_top - 0.22, p[brick_key])
    _box_w(root, wx0, wx0 + 2.80, wy0 + 0.04, wy1 - 0.04, z_ground + 0.08, z_top - 0.22, p[gable_key])
    # Subtle brick corner pilasters on West gable corners
    for wy_cn in (wy0 + 0.22, wy1 - 0.22):
        _box_w(root, wx0 - 0.04, wx0 + 0.36, wy_cn - 0.22, wy_cn + 0.22, z_ground + 0.08, z_top - 0.22, p[gable_key])

    # Dark under-eave shadow band (`檐下暗带`) + overhanging cream-grey roof cornice & dark coping cap
    _box_w(root, wx0 - 0.10, wx1 + 0.10, wy0 - 0.12, wy1 + 0.12, z_top - 0.22, z_top, p["brg_soffit_shadow"])
    _box_w(root, wx0 - 0.22, wx1 + 0.22, wy0 - 0.22, wy1 + 0.22, z_top, z_top + 0.24, p["res_trim"])
    _box_w(root, wx0 - 0.24, wx1 + 0.24, wy0 - 0.24, wy1 + 0.24, z_top + 0.24, z_top + 0.31, p["bk_coping"])

    # West Gable: optional `2.4 m` central vertical white stair/window band (ONLY on `18#` & `19#` per `Q25-BK-F/R` & `F01-BR-R`;
    # `20#`, `15#` & `14#` remain pure coral-red brick per `F01-BR-F` & `Q35-JM-F/R`!) + single center column of casement windows & AC units
    if west_center_white_band:
        _box_w(root, wx0 - 0.03, wx0 + 0.32, ym - 1.24, ym + 1.24, z_ground + 0.08, z_top - 0.22, p["res_white"])
    for fi in range(n_floors):
        fz0 = z_ground + fi * fh
        wz0, wz1 = fz0 + 1.02, fz0 + 2.06
        _box_w(root, wx0 - 0.06, wx0 + 0.06, ym - 0.58, ym + 0.58, wz0 - 0.07, wz0, p["res_trim"])
        _box_w(root, wx0 - 0.04, wx0 + 0.05, ym - 0.54, ym + 0.54, wz0, wz1, p["sign_white"])
        _quad_v_w(root, wx0 - 0.055, ym + 0.46, wx0 - 0.055, ym - 0.46, wz0 + 0.06, wz1 - 0.06, p["res_glass"])
        _box_w(root, wx0 - 0.06, wx0 + 0.02, ym - 0.025, ym + 0.025, wz0 + 0.05, wz1 - 0.05, p["sign_white"])
        if (fi + variant_seed) % 3 != 1:
            ac_sgn = 1.0 if (fi + variant_seed) % 2 == 0 else -1.0
            ac_y = ym + ac_sgn * 1.18
            _box_w(root, wx0 - 0.42, wx0 + 0.02, ac_y - 0.38, ac_y + 0.38, fz0 + 0.92, fz0 + 1.44, p["ac_unit"])
            _box_w(root, wx0 - 0.44, wx0 - 0.40, ac_y - 0.26, ac_y + 0.26, fz0 + 1.00, fz0 + 1.36, p["brt_steel_dk"])

    # South & North Long Facades (`n_bays` along East-West length)
    span_x = wx1 - wx0 - 2.4
    n_bays = max(6, int(round(span_x / 4.55)))
    dx_b = span_x / n_bays
    hood_mats = (p["brt_roof_top"], p["post_green"], p["shop_red"], p["brg_cheek_bluegrey"])
    for bi in range(n_bays):
        cx_b = wx0 + 1.2 + (bi + 0.5) * dx_b
        bw_half = min(1.74, 0.40 * dx_b)
        is_stair_bay = (bi % 3 == 1)

        # North facade full-height white-plastered stair/kitchen vertical band (`Q35-JM-R`, `Q35-RP-R`, `F01-BR-R`)
        if is_stair_bay:
            _box_w(root, cx_b - bw_half, cx_b + bw_half, wy1 - 0.35, wy1 + 0.24, z_ground + 0.08, z_top - 0.06, p["res_white"])
            # Ground-floor north courtyard unit entrance canopy
            _box_w(root, cx_b - 1.05, cx_b + 1.05, wy1 - 0.05, wy1 + 0.95, z_ground + 2.15, z_ground + 2.30, p["res_trim"])
            _box_w(root, cx_b - 0.72, cx_b + 0.72, wy1 + 0.02, wy1 + 0.26, 0.05, z_ground + 2.14, p["brt_steel_dk"])

        for fi in range(n_floors):
            fz0 = z_ground + fi * fh
            # 1) South Long Facade: cantilevered enclosed white-sash glass sun-balcony (`wy0 - 0.58 .. wy0`)
            by_out = wy0 - 0.56 + (0.04 if (bi + fi + variant_seed) % 4 == 0 else 0.0)
            if fi == 0:
                dado_mat = p["brt_steel_dk"] if (bi + variant_seed) % 2 == 0 else p["res_plinth"]
            else:
                dado_sel = (fi * 3 + bi + variant_seed) % 5
                dado_mat = p["res_white"] if dado_sel < 3 else (p["res_ivory"] if dado_sel == 3 else p["res_grey"])
            # Balcony floor slab, dado spandrel, dark room backing, glass & 3-pane white mullions
            _box_w(root, cx_b - bw_half - 0.04, cx_b + bw_half + 0.04, by_out - 0.03, wy0 + 0.06, fz0, fz0 + 0.14, p["res_trim"])
            _box_w(root, cx_b - bw_half, cx_b + bw_half, by_out, wy0 + 0.05, fz0 + 0.14, fz0 + 1.02, dado_mat)
            _box_w(root, cx_b - bw_half + 0.08, cx_b + bw_half - 0.08, by_out + 0.10, wy0 + 0.04, fz0 + 1.02, fz0 + 2.54, p["shop_wall"])
            _quad_v_w(root, cx_b - bw_half + 0.06, by_out - 0.01, cx_b + bw_half - 0.06, by_out - 0.01, fz0 + 1.04, fz0 + 2.50, p["res_glass"])
            # Side return glass/frames on projecting balcony cheeks
            _box_w(root, cx_b - bw_half, cx_b - bw_half + 0.08, by_out - 0.01, wy0 + 0.04, fz0 + 1.02, fz0 + 2.54, p["sign_white"])
            _box_w(root, cx_b + bw_half - 0.08, cx_b + bw_half, by_out - 0.01, wy0 + 0.04, fz0 + 1.02, fz0 + 2.54, p["sign_white"])
            _box_w(root, cx_b - bw_half, cx_b + bw_half, by_out - 0.02, by_out + 0.06, fz0 + 2.46, fz0 + 2.56, p["sign_white"])
            for m_u in (-0.33, 0.33):
                mx_w = cx_b + m_u * (2.0 * bw_half)
                _box_w(root, mx_w - 0.035, mx_w + 0.035, by_out - 0.02, by_out + 0.04, fz0 + 1.02, fz0 + 2.50, p["sign_white"])
            # Occasional upper balcony rain hood & inter-bay AC unit (`F01-BR-F` & `Q35-JM-F`)
            if fi >= 1 and (fi + bi * 2 + variant_seed) % 4 == 0:
                h_mat = hood_mats[(fi + bi + variant_seed) % len(hood_mats)]
                _box_w(root, cx_b - bw_half - 0.06, cx_b + bw_half + 0.06, by_out - 0.22, wy0 + 0.02, fz0 + 2.55, fz0 + 2.63, h_mat)
            if (fi + bi + variant_seed) % 2 == 0 and bi < n_bays - 1:
                ac_x = cx_b + bw_half + 0.36
                _box_w(root, ac_x - 0.32, ac_x + 0.32, wy0 - 0.38, wy0 + 0.02, fz0 + 0.85, fz0 + 1.36, p["ac_unit"])

            # 2) North Long Facade: stair/kitchen white-band windows vs coral-red brick casement windows
            if is_stair_bay:
                sz_off = 0.42 if fi < n_floors - 1 else 0.0
                _quad_v_w(root, cx_b + 0.95, wy1 + 0.26, cx_b - 0.95, wy1 + 0.26, fz0 + 0.92 + sz_off, fz0 + 2.08 + sz_off * 0.5, p["res_glass"])
                _box_w(root, cx_b - 0.03, cx_b + 0.03, wy1 + 0.23, wy1 + 0.28, fz0 + 0.92 + sz_off, fz0 + 2.08 + sz_off * 0.5, p["sign_white"])
            else:
                _box_w(root, cx_b - 1.12, cx_b + 1.12, wy1 - 0.02, wy1 + 0.10, fz0 + 0.88, fz0 + 0.96, p["res_trim"])
                _box_w(root, cx_b - 1.08, cx_b + 1.08, wy1 - 0.02, wy1 + 0.06, fz0 + 0.96, fz0 + 2.18, p["sign_white"])
                _quad_v_w(root, cx_b + 1.00, wy1 + 0.08, cx_b - 1.00, wy1 + 0.08, fz0 + 1.02, fz0 + 2.12, p["res_glass"])
                _box_w(root, cx_b - 0.03, cx_b + 0.03, wy1 + 0.04, wy1 + 0.10, fz0 + 0.98, fz0 + 2.16, p["sign_white"])
                if (fi + bi + variant_seed) % 3 == 0:
                    _box_w(root, cx_b + 1.18, cx_b + 1.72, wy1 + 0.02, wy1 + 0.40, fz0 + 0.92, fz0 + 1.40, p["ac_unit"])


def _build_east_south_1f_podiums(root, p, shop_base: int = 1) -> None:
    """Strictly 1-storey ground-floor retail podiums in front of `20#` and `19#` south of the East overpass ramp
    (`F01-BR-F`, `F01-BR-R`, `S16_axis`):
    - Eliminates the fake 3-storey boxes that hid `20#` & `19#`'s 6-storey coral-red brick West gables;
    - Preserves all 3 registered `storefront_display` openings (`shop_base=1`, `blocked=0`) at their exact coordinates;
    - Places a single authentic `中国邮政` bright-green fascia & awning bay at the south foreground corner (`-10601.2..-10587.8`),
      followed by 3 varied, non-repetitive neighborhood shops (`-10587.8..-10572.4`), and a low 1F roller-shutter/awning shop
      tucked behind the East overpass ramp (`-10551.6..-10537.8`).
    """
    wx0, wx1 = -5139.8, -5131.6

    # 1) South Corner `中国邮政` 1-Storey Projecting Podium Bay (`wy = -10601.2 .. -10587.8`, `Z_top = 3.94 m`, `F01-BR-F` x/W=0.85..1.00)
    py_s0, py_s1 = -10601.2, -10587.8
    _box_w(root, wx0 - 0.55, wx1, py_s0 - 0.15, py_s1 + 0.05, -0.05, 0.22, p["res_plinth"])
    _box_w(root, wx0 + 0.24, wx1, py_s0, py_s1, 0.22, 3.74, p["shop_wall"])
    # Low forecourt brick boundary curb & dark recessed window/grille bay + roller-shutter service bay
    _box_w(root, wx0 - 0.52, wx0 + 0.12, py_s0, py_s0 + 0.34, 0.22, 3.74, p["res_ivory"])
    _box_w(root, wx0 - 0.06, wx0 + 0.26, py_s0 + 0.34, py_s0 + 3.20, 0.22, 2.74, p["ac_unit"])
    for kz_r in range(9):
        zr = 0.34 + kz_r * 0.26
        _box_w(root, wx0 - 0.09, wx0 - 0.04, py_s0 + 0.42, py_s0 + 3.12, zr, zr + 0.05, p["brg_door_grey"])
    _quad_v_w(root, wx0 + 0.16, py_s1 - 0.45, wx0 + 0.16, py_s0 + 3.45, 0.24, 2.72, p["shop_glass"])
    for ky_m in range(4):
        ym_g = py_s0 + 4.1 + ky_m * 2.25
        _box_w(root, wx0 + 0.04, wx0 + 0.20, ym_g - 0.05, ym_g + 0.05, 0.22, 2.74, p["shop_frame"])
    _box_w(root, wx0 - 0.72, wx0 + 0.06, py_s0 + 5.2, py_s0 + 8.6, -0.05, 0.18, p["plat_granite"])
    # Under-eave dark shadow reveal + projecting postal-green rain awning + signature green fascia with white/yellow trim stripes
    _box_w(root, wx0 - 0.58, wx0 + 0.24, py_s0 - 0.08, py_s1 + 0.04, 2.74, 2.86, p["post_green"])
    _box_w(root, wx0 - 0.18, wx0 + 0.26, py_s0, py_s1, 2.86, 2.98, p["brg_soffit_shadow"])
    _box_w(root, wx0 - 0.28, wx0 + 0.28, py_s0 - 0.10, py_s1 + 0.04, 2.98, 3.88, p["post_green"])
    _box_w(root, wx0 - 0.30, wx0 - 0.24, py_s0 - 0.10, py_s1 + 0.04, 3.05, 3.12, p["brt_trim_gold"])
    _box_w(root, wx0 - 0.30, wx0 - 0.24, py_s0 - 0.10, py_s1 + 0.04, 3.15, 3.21, p["sign_white"])
    _box_w(root, wx0 - 0.32, wx1 + 0.10, py_s0 - 0.14, py_s1 + 0.06, 3.88, 3.98, p["bk_coping"])
    px_t, py_t = w2l(wx0 - 0.30, 0.5 * (py_s0 + py_s1) + 0.6)
    root.text_3d("中国邮政  CHINA POST", (px_t, py_t, 3.50), 0.32, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=8.6, bold=True, depth=0.02)

    # 2) North 3 Registered Neighborhood Shop Bays (`wy = -10587.8 .. -10572.4`, preserving exact 3 `storefront_display` openings!)
    wy0, wy1 = -10587.8, -10572.4
    _box_w(root, wx0, wx1, wy0, wy1, -0.05, 0.20, p["res_plinth"])
    _box_w(root, wx0 + 2.95, wx1, wy0, wy1, 0.20, 3.68, p["shop_wall"])
    _box_w(root, wx0, wx0 + 2.95, wy0, wy1, 3.42, 3.66, p["res_plinth"])
    _quad_v_w(root, wx0 + 0.32, wy1 - 0.6, wx0 + 0.32, wy0 + 0.6, 0.18, 3.36, p["shop_glass"])
    span_y = (wy1 - wy0 - 1.6) / 3.0
    for p_i in range(4):
        py_col = wy0 + 0.8 + p_i * span_y
        _box_w(root, wx0 - 0.04, wx0 + 0.40, py_col - 0.16, py_col + 0.16, -0.05, 3.56, p["res_ivory"])
        _box_w(root, wx0 - 0.06, wx0 + 0.42, py_col - 0.18, py_col + 0.18, -0.05, 0.44, p["res_plinth"])
    tones = (p["shop_red"], p["shop_ochre"], p["brt_blue"], p["res_white"])
    bay_specs = (
        (p["shop_ochre"], 3.74, "便民超市", p["sign_white"]),
        (p["res_ivory"], 3.60, "", p["shop_frame"]),
        (p["shop_red"], 3.80, "烟酒百货", p["sign_white"]),
    )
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
        dr_y0 = by_c + 1.34
        dr_y1 = by_c + 0.5 * span_y - 0.18
        if dr_y1 - dr_y0 >= 0.62:
            _box_w(root, wx0 - 0.36, wx0 + 0.04, dr_y0 - 0.06, dr_y1 + 0.06, -0.05, 0.16, p["plat_granite"])
            for dy_j in (dr_y0, dr_y1):
                _box_w(root, wx0 + 0.24, wx0 + 0.36, dy_j - 0.035, dy_j + 0.035, 0.16, 2.82, p["shop_frame"])
            _box_w(root, wx0 + 0.23, wx0 + 0.36, dr_y0, dr_y1, 2.26, 2.34, p["shop_frame"])
        _box_w(root, wx0 + 0.25, wx0 + 0.36, by_c - 0.5 * span_y + 0.18, by_c + 1.32, -0.05, 0.20, p["res_plinth"])
        f_mat, z_top_b, s_lbl, txt_mat = bay_specs[s_i]
        # Under-eave dark shadow band (`Z >= 2.78 m`, well above display ray cone) + stepped fascia parapet
        _box_w(root, wx0 - 0.06, wx0 + 0.34, by_c - 0.48 * span_y, by_c + 0.48 * span_y, 2.78, 2.92, p["brg_soffit_shadow"])
        _box_w(root, wx0 - 0.10, wx0 + 0.35, by_c - 0.48 * span_y, by_c + 0.48 * span_y, 2.92, z_top_b, f_mat)
        _box_w(root, wx0 - 0.13, wx1 + 0.08, by_c - 0.49 * span_y, by_c + 0.49 * span_y, z_top_b, z_top_b + 0.08, p["bk_coping"])
        if s_lbl:
            sx_t, sy_t = w2l(wx0 - 0.12, by_c)
            root.text_3d(s_lbl, (sx_t, sy_t, 0.5 * (2.94 + z_top_b)), 0.24, txt_mat, local_yaw=-math.pi * 0.5, max_width=span_y - 1.0, bold=True, depth=0.02)

    # 3) Low 1-Storey Recessed Service/Shop Shed Behind East Overpass Ramp (`wy = -10551.8 .. -10537.8`, `Z_top = 3.44 m`,
    #    replacing the fake 3F grey box so `19#`'s 6F coral-red brick West gable rises in full view!)
    r_wx0, r_wx1 = -5140.4, -5133.6
    r_wy0, r_wy1 = -10551.8, -10537.8
    _box_w(root, r_wx0, r_wx1, r_wy0, r_wy1, -0.05, 0.26, p["res_plinth"])
    _box_w(root, r_wx0 + 0.22, r_wx1, r_wy0 + 0.08, r_wy1 - 0.08, 0.26, 3.34, p["res_ivory"])
    # South bay: light-grey horizontal-slat corrugated roller-shutter (`卷帘门`); North bay: recessed dark-framed glass shopfront
    _box_w(root, r_wx0 + 0.04, r_wx0 + 0.24, r_wy0 + 0.65, r_wy0 + 5.65, 0.24, 2.66, p["ac_unit"])
    for kz_s in range(8):
        zs = 0.36 + kz_s * 0.27
        _box_w(root, r_wx0 + 0.01, r_wx0 + 0.06, r_wy0 + 0.72, r_wy0 + 5.58, zs, zs + 0.05, p["brg_door_grey"])
    _box_w(root, r_wx0 + 0.16, r_wx0 + 0.55, r_wy0 + 6.40, r_wy1 - 0.70, 0.24, 2.66, p["shop_wall"])
    _quad_v_w(root, r_wx0 + 0.18, r_wy1 - 0.75, r_wx0 + 0.18, r_wy0 + 6.45, 0.24, 2.64, p["shop_glass"])
    _box_w(root, r_wx0 - 0.42, r_wx0 + 0.24, r_wy0 + 0.20, r_wy1 - 0.20, 2.68, 2.78, p["brt_kiosk_dark"])
    _box_w(root, r_wx0 - 0.08, r_wx0 + 0.24, r_wy0, r_wy1, 2.78, 2.94, p["brg_soffit_shadow"])
    _box_w(root, r_wx0 - 0.10, r_wx1 + 0.08, r_wy0 - 0.08, r_wy1 + 0.08, 2.94, 3.38, p["res_trim"])
    _box_w(root, r_wx0 - 0.14, r_wx1 + 0.10, r_wy0 - 0.10, r_wy1 + 0.10, 3.38, 3.46, p["bk_coping"])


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
        # Structural bay pilasters dividing the 3 retail bays (strictly outside storefront_display clear widths)
        for p_i in range(4):
            py_col = wy0 + 0.8 + p_i * span_y
            _box_w(root, wx0 - 0.04, wx0 + 0.40, py_col - 0.16, py_col + 0.16, 0.0, z_ground - 0.05, p["res_ivory"])
            _box_w(root, wx0 - 0.06, wx0 + 0.42, py_col - 0.18, py_col + 0.18, 0.0, 0.46, p["res_plinth"])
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
            # Side entrance doorway frame & Z=2.28m transom (placed at north edge of bay, outside ±1.28m display window)
            dr_y0 = by_c + 1.34
            dr_y1 = by_c + 0.5 * span_y - 0.18
            if dr_y1 - dr_y0 >= 0.62:
                _box_w(root, wx0 - 0.36, wx0 + 0.04, dr_y0 - 0.06, dr_y1 + 0.06, 0.0, 0.16, p["plat_granite"])
                for dy_j in (dr_y0, dr_y1):
                    _box_w(root, wx0 + 0.24, wx0 + 0.36, dy_j - 0.035, dy_j + 0.035, 0.16, z_ground - 0.78, p["shop_frame"])
                _box_w(root, wx0 + 0.23, wx0 + 0.36, dr_y0, dr_y1, 2.26, 2.34, p["shop_frame"])
                _box_w(root, wx0 + 0.20, wx0 + 0.25, dr_y0 + 0.14, dr_y0 + 0.18, 0.96, 1.34, p["brt_stainless"])
            # Window-wall sill & upper transom bar outside display view
            _box_w(root, wx0 + 0.25, wx0 + 0.36, by_c - 0.5 * span_y + 0.18, by_c + 1.32, 0.0, 0.20, p["res_plinth"])
            f_m = p["post_green"] if s_i == 0 else (p["shop_red"] if s_i == 2 else p["shop_ochre"])
            _box_w(root, wx0 - 0.08, wx0 + 0.35, by_c - 0.48 * span_y, by_c + 0.48 * span_y, z_ground - 0.76, z_ground - 0.05, f_m)
            _box_w(root, wx0 - 0.10, wx0 + 0.36, by_c - 0.48 * span_y, by_c + 0.48 * span_y, z_ground - 0.80, z_ground - 0.74, p["sign_white"])
            sx_t, sy_t = w2l(wx0 - 0.10, by_c)
            root.text_3d(shop_titles[s_i], (sx_t, sy_t, z_ground - 0.40), 0.28, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=span_y - 0.8, bold=True, depth=0.02)
    elif podium_shop:
        _box_w(root, wx0 + 0.25, wx1 - 0.25, wy0 + 0.25, wy1 - 0.25, 0.45, z_ground, p["shop_wall"])
        f_mat = fascia_mat if fascia_mat is not None else (p["shop_red"] if face_east else p["brt_blue_dk"])
        n_pbays = max(2, int(round((wy1 - wy0 - 1.2) / 4.4)))
        dy_pb = (wy1 - wy0 - 1.2) / n_pbays
        if face_east:
            _box_w(root, wx1 - 0.32, wx1 + 0.10, wy0, wy1, z_ground - 0.78, z_ground - 0.04, f_mat)
            _box_w(root, wx1 - 0.33, wx1 + 0.12, wy0, wy1, z_ground - 0.83, z_ground - 0.77, p["sign_white"])
            _quad_v_w(root, wx1 - 0.18, wy0 + 0.6, wx1 - 0.18, wy1 - 0.6, 0.45, z_ground - 0.82, p["shop_glass"])
            for p_i in range(n_pbays + 1):
                pyc = wy0 + 0.6 + p_i * dy_pb
                _box_w(root, wx1 - 0.30, wx1 + 0.04, pyc - 0.16, pyc + 0.16, 0.0, z_ground - 0.80, p["res_ivory"])
                if p_i < n_pbays:
                    ym_b = pyc + 0.5 * dy_pb
                    _box_w(root, wx1 - 0.24, wx1 - 0.12, ym_b - 0.03, ym_b + 0.03, 0.45, z_ground - 0.82, p["shop_frame"])
                    _box_w(root, wx1 - 0.24, wx1 - 0.12, pyc + 0.16, pyc + dy_pb - 0.16, 2.28, 2.35, p["shop_frame"])
        else:
            _box_w(root, wx0 - 0.10, wx0 + 0.32, wy0, wy1, z_ground - 0.78, z_ground - 0.04, f_mat)
            _box_w(root, wx0 - 0.12, wx0 + 0.33, wy0, wy1, z_ground - 0.83, z_ground - 0.77, p["sign_white"])
            _quad_v_w(root, wx0 + 0.18, wy1 - 0.6, wx0 + 0.18, wy0 + 0.6, 0.45, z_ground - 0.82, p["shop_glass"])
            _quad_v_w(root, wx0 + 0.8, wy0 + 0.18, wx1 - 0.8, wy0 + 0.18, 0.45, z_ground - 0.82, p["shop_glass"])
            for p_i in range(n_pbays + 1):
                pyc = wy0 + 0.6 + p_i * dy_pb
                _box_w(root, wx0 - 0.04, wx0 + 0.30, pyc - 0.16, pyc + 0.16, 0.0, z_ground - 0.80, p["res_ivory"])
                if p_i < n_pbays:
                    ym_b = pyc + 0.5 * dy_pb
                    _box_w(root, wx0 + 0.12, wx0 + 0.24, ym_b - 0.03, ym_b + 0.03, 0.45, z_ground - 0.82, p["shop_frame"])
                    _box_w(root, wx0 + 0.12, wx0 + 0.24, pyc + 0.16, pyc + dy_pb - 0.16, 2.28, 2.35, p["shop_frame"])
                    if p_i % 2 == 1:
                        _box_w(root, wx0 - 0.48, wx0 + 0.02, ym_b - 0.65, ym_b + 0.65, 0.0, 0.24, p["plat_granite"])
            if sign_label:
                sx_t, sy_t = w2l(wx0 - 0.12, ym)
                root.text_3d(sign_label, (sx_t, sy_t, z_ground - 0.40), 0.32, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=min(10.0, wy1 - wy0 - 2.0), bold=True, depth=0.02)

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
    # F-type cantilever railway-crossing directional warning gantry ~34 m north of crossing (`wy = -10324.0`: behind `F01-TL-F` & `BJ13_F01_01`,
    # matching apparent scale & silver backplate in `F01-TL-R` x/W=0.245..0.318, raised so sign bottom Z = 5.10 m >= 4.90 m West Main clearance!)
    wy_gant_tl = -10324.0
    tx_n, ty_n = w2l(west_div_cx(wy_gant_tl), wy_gant_tl)
    root.box((tx_n, ty_n, 0.05), (0.38, 0.38, 0.18), p["res_plinth"])
    root.cylinder((tx_n, ty_n, -0.04), (tx_n, ty_n, 6.32), 0.095, p["brg_rail"], segments=10, r2=0.078)
    root.beam((tx_n, ty_n, 6.08), (tx_n + 3.45, ty_n, 6.08), 0.072, 0.072, p["brg_rail"])
    root.beam((tx_n, ty_n, 5.44), (tx_n + 3.45, ty_n, 5.44), 0.066, 0.066, p["brg_rail"])
    root.box((tx_n + 2.02, ty_n + 0.055, 5.76), (2.56, 0.04, 1.26), p["sign_blue"])
    root.box((tx_n + 2.02, ty_n + 0.020, 5.76), (2.60, 0.03, 1.30), p["brt_stainless"])
    for dx_cl in (1.16, 2.88):
        root.box((tx_n + dx_cl, ty_n - 0.01, 5.76), (0.06, 0.045, 1.32), p["cat_steel"])
    root.text_3d("铁路道口", (tx_n + 2.02, ty_n + 0.09, 5.98), 0.25, p["sign_white"], local_yaw=math.pi, max_width=2.25, bold=True, depth=0.02)
    root.text_3d("减速慢行", (tx_n + 2.02, ty_n + 0.09, 5.52), 0.23, p["brt_trim_gold"], local_yaw=math.pi, max_width=2.25, bold=True, depth=0.02)

    # Advance railway-crossing yellow warning sign on West Main-Service Divider (`wy = -10331.5`, north of `BJ13_F01_01`, visible in `F01-TL-R`)
    wx_tw, wy_tw = w2l(west_div_cx(-10331.5), -10331.5)
    root.cylinder((wx_tw, wy_tw, -0.04), (wx_tw, wy_tw, 2.65), 0.042, p["brg_rail"], segments=8)
    root.box((wx_tw, wy_tw + 0.04, 2.38), (0.58, 0.03, 0.52), p["brt_trim_gold"])
    root.box((wx_tw, wy_tw + 0.015, 2.38), (0.60, 0.025, 0.54), p["brt_stainless"])

    # 2. West Sidewalk railway X-crossbuck signal post with steel ladder (`F01-TL-R` far-left, set back `0.94 m` West of curb so `0.54 m`
    #    concrete base stays `>= 0.67 m` clear of West Service Road!), black-and-white horizontal-striped electric barrier-gate motor
    #    cabinets (`Q35-TL-F` x/W=0.49..0.52 & `Q35-TL-R` x/W=0.38!), pedestrian bypass guardrails & bollards
    _build_railway_signal_post(
        root,
        p,
        ws_out(wy_rail_ws + 4.8) - 0.94,
        wy_rail_ws + 4.8,
        face_sign=1.0,
        with_ladder=True,
        ladder_dx=-0.52,
    )
    for dy_cab in (-4.45, 4.45):
        wy_cab = wy_rail_ws + dy_cab
        cb_x, cb_y = w2l(ws_out(wy_cab) - 2.15, wy_cab)
        root.box((cb_x, cb_y, 0.04), (0.86, 0.58, 0.16), p["res_plinth"])
        for kb_c in range(6):
            zc0 = 0.12 + kb_c * 0.165
            root.box((cb_x, cb_y, zc0 + 0.082), (0.76, 0.48, 0.165), p["rail_hood_blk"] if kb_c % 2 == 0 else p["sign_white"])
        root.box((cb_x, cb_y, 1.14), (0.82, 0.54, 0.06), p["cat_steel"])
    for dy_bol in (-7.2, -5.2, 5.2, 7.2):
        wy_b = wy_rail_ws + dy_bol
        bx_w, by_w = w2l(ws_out(wy_b) - 0.55, wy_b)
        root.cylinder((bx_w, by_w, -0.03), (bx_w, by_w, 0.90), 0.058, p["rail_hood_blk"], segments=10)
        root.cylinder((bx_w, by_w, 0.71), (bx_w, by_w, 0.79), 0.061, p["sign_white"], segments=10)

    # Tall red-white warning marker posts flanking the West sidewalk railway-spur throat (`ws_out - 3.45, wy_rail_ws ± 4.15`)
    for dy_wp in (-4.15, 4.15):
        wy_wp = wy_rail_ws + dy_wp
        wx_p, wy_p = w2l(ws_out(wy_wp) - 3.45, wy_wp)
        root.box((wx_p, wy_p, 0.04), (0.28, 0.28, 0.14), p["res_plinth"])
        for bi in range(6):
            za = 0.08 + bi * 0.18
            root.cylinder((wx_p, wy_p, za), (wx_p, wy_p, za + 0.18), 0.054, p["sign_red"] if bi % 2 == 0 else p["sign_white"], segments=10)

    # West sidewalk paired concrete utility poles (`wy_rail_ws + 10.6` & `wy_rail_ws - 11.8`, `ws_out - 2.35 m` clear sidewalk setback!),
    # angled guy-struts, twin cross-arms, porcelain insulators & high `Z = 8.68 m` 3-wire overhead power span (`F01-TL-F` & `Q35-TL-F/R`)
    w_pole_tops = []
    for p_dy, g_dy in ((10.6, 6.2), (-11.8, -7.4)):
        wp_wy = wy_rail_ws + p_dy
        wp_wx = ws_out(wp_wy) - 2.35
        wp_x, wp_y = w2l(wp_wx, wp_wy)
        root.cylinder((wp_x, wp_y, -0.05), (wp_x, wp_y, 8.90), 0.142, p["brg_conc"], segments=10, r2=0.096)
        for k_wb in range(4):
            zwb = 0.76 + k_wb * 0.13
            root.cylinder((wp_x, wp_y, zwb), (wp_x, wp_y, zwb + 0.13), 0.146, p["brt_trim_gold"] if k_wb % 2 == 0 else p["rail_hood_blk"], segments=10)
        wgs_x, wgs_y = w2l(wp_wx - 0.15, wy_rail_ws + g_dy)
        root.cylinder((wgs_x, wgs_y, -0.05), (wp_x - 0.04, wp_y + (-0.06 if p_dy > 0 else 0.06), 6.42), 0.090, p["brg_conc"], segments=8, r2=0.078)
        root.beam((wp_x - 0.78, wp_y, 8.34), (wp_x + 0.78, wp_y, 8.34), 0.065, 0.065, p["cat_steel"])
        root.beam((wp_x - 0.78, wp_y, 8.68), (wp_x + 0.78, wp_y, 8.68), 0.065, 0.065, p["cat_steel"])
        for ins_dx in (-0.64, 0.0, 0.64):
            root.cylinder((wp_x + ins_dx, wp_y, 8.71), (wp_x + ins_dx, wp_y, 8.83), 0.032, p["cat_insul"], segments=6)
        w_pole_tops.append((wp_x, wp_y))
    for ins_dx in (-0.64, 0.0, 0.64):
        root.cylinder(
            (w_pole_tops[0][0] + ins_dx, w_pole_tops[0][1], 8.81),
            (w_pole_tops[1][0] + ins_dx, w_pole_tops[1][1], 8.81),
            0.012,
            p["cat_wire"],
            segments=5,
            caps=False,
        )

    # Outer pedestrian bypass funneling guardrails & `"铁路道口 · 行人慢行"` sign (`西侧道口外缘与人行绕行`, `ws_out - 4.45 .. ws_out - 7.80`)
    for sgn_by in (-1.0, 1.0):
        x_by0, y_by0 = w2l(ws_out(wy_rail_ws) - 4.45, wy_rail_ws + sgn_by * 1.95)
        x_by1, y_by1 = w2l(ws_out(wy_rail_ws) - 7.85, wy_rail_ws + sgn_by * 2.15)
        root.beam((x_by0, y_by0, 0.96), (x_by1, y_by1, 0.96), 0.05, 0.05, p["brt_trim_gold"])
        root.beam((x_by0, y_by0, 0.48), (x_by1, y_by1, 0.48), 0.04, 0.04, p["rail_hood_blk"])
        for kb_p in range(4):
            ub = kb_p / 3.0
            px_b = x_by0 + ub * (x_by1 - x_by0)
            py_b = y_by0 + ub * (y_by1 - y_by0)
            root.cylinder((px_b, py_b, -0.03), (px_b, py_b, 1.00), 0.032, p["brt_trim_gold"] if kb_p % 2 == 0 else p["rail_hood_blk"], segments=8)
    ws_sg_x, ws_sg_y = w2l(ws_out(wy_rail_ws + 4.3) - 3.35, wy_rail_ws + 4.3)
    root.cylinder((ws_sg_x, ws_sg_y, -0.03), (ws_sg_x, ws_sg_y, 2.35), 0.038, p["cat_steel"], segments=8)
    root.box((ws_sg_x, ws_sg_y, 2.02), (0.78, 0.05, 0.48), p["sign_white"])
    root.box((ws_sg_x, ws_sg_y + 0.028, 2.16), (0.72, 0.01, 0.16), p["sign_red"])
    root.text_3d("铁路道口 · 行人慢行", (ws_sg_x, ws_sg_y + 0.04, 1.98), 0.10, p["rail_hood_blk"], local_yaw=math.pi, max_width=0.70, bold=True, depth=0.012)

    # 3. East BRT Guardrail Nose Monitoring Mast (`F01-TL-R` x/W=0.708, centered on BRT side of guardrail nose `-5.76` with zero East Main intrusion)
    em_rail_wx = interp_cx(CX_EAST_MAIN, RAIL_CROSSING_Y) - 5.76
    wy_em_cam = rail_wy_at_wx(em_rail_wx) + 6.35
    cam_x, cam_y = w2l(interp_cx(CX_EAST_MAIN, wy_em_cam) - 5.76, wy_em_cam)
    root.box((cam_x, cam_y, 0.04), (0.30, 0.24, 0.14), p["res_plinth"])
    root.cylinder((cam_x, cam_y, -0.03), (cam_x, cam_y, 6.25), 0.068, p["brg_rail"], segments=8, r2=0.050)
    root.beam((cam_x, cam_y, 6.20), (cam_x - 0.72, cam_y - 0.15, 6.38), 0.045, 0.045, p["brg_rail"])
    root.box((cam_x - 0.78, cam_y - 0.18, 6.35), (0.28, 0.18, 0.14), p["sign_white"])

    for dy_ed in (-4.95, 4.95):
        wy_ed = wy_rail_ediv + dy_ed
        ex_p, ey_p = w2l(east_div_cx(wy_ed), wy_ed)
        root.box((ex_p, ey_p, 0.03), (0.30, 0.26, 0.12), p["res_plinth"])
        for bi in range(6):
            za = 0.08 + bi * 0.18
            root.cylinder((ex_p, ey_p, za), (ex_p, ey_p, za + 0.18), 0.058, p["sign_red"] if bi % 2 == 0 else p["sign_white"], segments=10)

    # 4. Group 7 Calibrated West-Side Open Fence / Wall Segmentation, Coping, Stepped Throat End Piers (`端柱`),
    #    & Recessed Railway Spur Double Lattice Gate (`Y = -10482 .. -10310`, `Q35-TL-F/R` & `F01-TL-F/R`, preserving real spur break!)
    spur_s, spur_n = wy_rail_ws - 4.2, wy_rail_ws + 4.2
    for seg_y0, seg_y1 in ((-10482.0, spur_s), (spur_n, -10310.0)):
        yc = seg_y0
        step_w = 5.4
        while yc + 0.35 < seg_y1:
            yn = min(seg_y1, yc + step_w)
            x0, y0 = w2l(ws_out(yc) - 3.72, yc)
            x1, y1 = w2l(ws_out(yn) - 3.72, yn)
            xm_f, ym_f = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            root.beam((x0, y0, 0.22), (x1, y1, 0.22), 0.34, 0.54, p["jm_stone_base"])
            root.beam((x0, y0, 0.52), (x1, y1, 0.52), 0.42, 0.07, p["plat_granite"])
            if yc > seg_y0 + 0.1 or abs(seg_y0 - (-10482.0)) < 0.1:
                root.box((x0, y0, 0.98), (0.44, 0.44, 2.06), p["res_sand"])
                root.box((x0, y0, 2.05), (0.52, 0.52, 0.08), p["bk_coping"])
            root.beam((x0, y0, 1.84), (x1, y1, 1.84), 0.05, 0.05, p["jm_dark_fence"])
            root.beam((x0, y0, 1.24), (x1, y1, 1.24), 0.036, 0.036, p["jm_dark_fence"])
            root.beam((x0, y0, 0.64), (x1, y1, 0.64), 0.05, 0.05, p["jm_dark_fence"])
            root.cylinder((xm_f, ym_f, 0.52), (xm_f, ym_f, 1.88), 0.024, p["jm_dark_fence"], segments=6)
            for kp in range(1, 8):
                if kp == 4:
                    continue
                u = kp / 8.0
                px, py = x0 + u * (x1 - x0), y0 + u * (y1 - y0)
                root.cylinder((px, py, 0.54), (px, py, 1.86), 0.016, p["jm_dark_fence"], segments=6)
            yc += step_w
        # Terminal end pier at far north `-10310.0`
        if abs(seg_y1 - (-10310.0)) < 0.1:
            xn_e, yn_e = w2l(ws_out(seg_y1) - 3.72, seg_y1)
            root.box((xn_e, yn_e, 1.04), (0.52, 0.52, 2.18), p["res_sand"])
            root.box((xn_e, yn_e, 2.17), (0.60, 0.60, 0.09), p["bk_coping"])
    # Prominent stepped brick/stone terminal end piers (`道口断口端柱`) framing both South & North corners of the railway spur throat!
    for wy_ep in (spur_s, spur_n):
        ep_x, ep_y = w2l(ws_out(wy_ep) - 3.72, wy_ep)
        root.box((ep_x, ep_y, 0.25), (0.66, 0.66, 0.60), p["jm_stone_base"])
        root.box((ep_x, ep_y, 1.38), (0.60, 0.60, 1.86), p["jm_pink_pier"])
        root.box((ep_x, ep_y, 2.36), (0.70, 0.70, 0.10), p["bk_coping"])
        root.box((ep_x, ep_y, 2.46), (0.50, 0.50, 0.10), p["jm_pink_pier"])

    # Recessed West railway-spur return wing walls, brick piers, 2-leaf lattice steel double gate & guard cabin (`ws_outer - 8.2 m`)
    wx_rg = ws_out(wy_rail_ws) - 8.20
    wy_rg = rail_wy_at_wx(wx_rg)
    for sgn_w in (-1.0, 1.0):
        wy_ret_w = wy_rail_ws + sgn_w * 4.2
        rx_a, ry_a = w2l(ws_out(wy_ret_w) - 3.72, wy_ret_w)
        rx_b, ry_b = w2l(wx_rg, wy_rg + sgn_w * 3.4)
        root.beam((rx_a, ry_a, 0.23), (rx_b, ry_b, 0.23), 0.34, 0.56, p["jm_stone_base"])
        root.beam((rx_a, ry_a, 1.82), (rx_b, ry_b, 1.82), 0.05, 0.05, p["jm_dark_fence"])
        root.beam((rx_a, ry_a, 0.64), (rx_b, ry_b, 0.64), 0.05, 0.05, p["jm_dark_fence"])
        for kp_w in range(1, 7):
            uw = kp_w / 7.0
            root.cylinder((rx_a + uw * (rx_b - rx_a), ry_a + uw * (ry_b - ry_a), 0.52), (rx_a + uw * (rx_b - rx_a), ry_a + uw * (ry_b - ry_a), 1.85), 0.016, p["jm_dark_fence"], segments=6)
    for gy_p in (wy_rg - 3.4, wy_rg + 3.4):
        px, py = w2l(wx_rg, gy_p)
        root.box((px, py, 1.20), (0.58, 0.58, 2.48), p["jm_pink_pier"])
        root.box((px, py, 2.50), (0.68, 0.68, 0.12), p["bk_coping"])
    gx_s, gy_s = w2l(wx_rg, wy_rg - 3.1)
    gx_n, gy_n = w2l(wx_rg, wy_rg + 3.1)
    gm_rx, gm_ry = 0.5 * (gx_s + gx_n), 0.5 * (gy_s + gy_n)
    for za_g in (1.96, 1.12, 0.34):
        root.beam((gx_s, gy_s, za_g), (gm_rx, gm_ry - 0.03, za_g), 0.06, 0.06, p["jm_dark_fence"])
        root.beam((gm_rx, gm_ry + 0.03, za_g), (gx_n, gy_n, za_g), 0.06, 0.06, p["jm_dark_fence"])
    root.beam((gx_s, gy_s, 0.36), (gm_rx, gm_ry - 0.04, 1.94), 0.04, 0.04, p["jm_dark_fence"])
    root.beam((gx_n, gy_n, 0.36), (gm_rx, gm_ry + 0.04, 1.94), 0.04, 0.04, p["jm_dark_fence"])
    for dy_st in (-0.04, 0.04):
        root.cylinder((gm_rx, gm_ry + dy_st, -0.02), (gm_rx, gm_ry + dy_st, 2.02), 0.026, p["jm_dark_fence"], segments=6)
    for kp in range(1, 18):
        if kp == 9:
            continue
        u = kp / 18.0
        px, py = gx_s + u * (gx_n - gx_s), gy_s + u * (gy_n - gy_s)
        root.cylinder((px, py, 0.32), (px, py, 2.02), 0.017, p["jm_dark_fence"], segments=6)
    # Southwest 1-storey white flat-roofed railway crossing guardhouse (`Q35-TL-R` x/W=0.335..0.448 & `Q35-TL-F`!)
    _box_w(root, wx_rg - 5.2, wx_rg - 0.8, wy_rg - 9.0, wy_rg - 4.4, -0.05, 2.96, p["sign_white"])
    _box_w(root, wx_rg - 5.4, wx_rg - 0.6, wy_rg - 9.2, wy_rg - 4.2, 2.96, 3.14, p["bk_coping"])
    for wy_sw_g in (wy_rg - 7.8, wy_rg - 5.6):
        _quad_v_w(root, wx_rg - 0.77, wy_sw_g - 0.58, wx_rg - 0.77, wy_sw_g + 0.58, 1.18, 2.24, p["res_glass"])
    _quad_v_w(root, wx_rg - 3.6, wy_rg - 4.37, wx_rg - 1.8, wy_rg - 4.37, 1.18, 2.24, p["res_glass"])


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
        root.beam((x0, y0, 0.24), (x1, y1, 0.24), 0.36, 0.58, p["jm_stone_base"])
        root.box((x0, y0, 1.01), (0.44, 0.44, 2.10), p["jm_pink_pier"])
        root.beam((x0, y0, 1.88), (x1, y1, 1.88), 0.05, 0.05, p["jm_dark_fence"])
        root.beam((x0, y0, 0.66), (x1, y1, 0.66), 0.05, 0.05, p["jm_dark_fence"])
        for kp in range(1, 9):
            u = kp / 9.0
            px, py = x0 + u * (x1 - x0), y0 + u * (y1 - y0)
            root.cylinder((px, py, 0.52), (px, py, 1.92), 0.016, p["jm_dark_fence"], segments=6)
        yc += step_f

    # Group 3 & 4 Multi-Station Ray-Closed `Q35-JM-F/R` + `Q25-BR-R` East-Side Heyi Dongli North 6-Storey Brick Slabs & 1F Courtyard Sheds:
    #   - Immediately north of the overpass (`wy = -10514 .. -10450`): community courtyard entry zone with a 1-storey courtyard
    #     gatehouse/service row (`Z_top = 3.24 m`, grounded dark plinth, under-eave shadow band, roller-shutter + glass bay),
    #     keeping 100% open sky above the central stair in `Test03_Q25_BR_R` (`x/W = 0.67..0.95`) while `15#` & `14#` appear
    #     cleanly through the under-bridge opening (`x/W = 0.55..0.64`) and along `Q35-JM-F/R` & `Test05_PostBridge_F4`!
    gw_x0 = es_out(-10492.0) + 7.6
    _box_w(root, gw_x0, gw_x0 + 6.4, -10498.8, -10485.2, -0.05, 0.32, p["res_plinth"])
    _box_w(root, gw_x0 + 0.24, gw_x0 + 6.4, -10498.6, -10485.4, 0.32, 3.12, p["res_ivory"])
    _box_w(root, gw_x0 + 0.04, gw_x0 + 0.26, -10497.6, -10492.6, 0.30, 2.58, p["ac_unit"])
    for kz_g in range(8):
        zg = 0.42 + kz_g * 0.26
        _box_w(root, gw_x0 + 0.01, gw_x0 + 0.06, -10497.5, -10492.7, zg, zg + 0.05, p["brg_door_grey"])
    _box_w(root, gw_x0 + 0.16, gw_x0 + 0.62, -10491.6, -10486.4, 0.30, 2.58, p["shop_wall"])
    _quad_v_w(root, gw_x0 + 0.18, -10486.5, gw_x0 + 0.18, -10491.5, 0.32, 2.54, p["shop_glass"])
    _box_w(root, gw_x0 - 0.36, gw_x0 + 0.26, -10498.4, -10485.6, 2.58, 2.68, p["brt_kiosk_dark"])
    _box_w(root, gw_x0 - 0.08, gw_x0 + 0.26, -10498.8, -10485.2, 2.68, 2.86, p["brg_soffit_shadow"])
    _box_w(root, gw_x0 - 0.12, gw_x0 + 6.52, -10499.0, -10485.0, 2.86, 3.16, p["res_trim"])
    _box_w(root, gw_x0 - 0.16, gw_x0 + 6.56, -10499.1, -10484.9, 3.16, 3.24, p["bk_coping"])

    for by0, by1, setback_m, len_x, v_seed in (
        (-10446.5, -10432.3, 11.2, 46.0, 7),
        (-10414.0, -10399.8, 9.2, 46.0, 8),
        (-10430.2, -10416.0, 33.5, 43.0, 9),
    ):
        wx0 = es_out(0.5 * (by0 + by1)) + setback_m
        _build_heyi_brick_slab(
            root,
            p,
            wx0,
            wx0 + len_x,
            by0,
            by1,
            n_floors=6,
            brick_key="res_pink_brick",
            gable_key="res_coral",
            variant_seed=v_seed,
        )
    # Low 1-storey dark/blue-grey roofed courtyard bicycle sheds behind the open iron fence (`Q35-JM-F` x/W=0.68..0.98!)
    for sy0_c, sy1_c, s_off in (
        (-10461.0, -10448.6, 5.4),
        (-10428.8, -10416.2, 5.0),
    ):
        sx0_c = es_out(0.5 * (sy0_c + sy1_c)) + s_off
        _box_w(root, sx0_c, sx0_c + 4.8, sy0_c, sy1_c, -0.05, 0.34, p["res_plinth"])
        _box_w(root, sx0_c + 0.08, sx0_c + 4.72, sy0_c + 0.08, sy1_c - 0.08, 0.34, 2.22, p["shop_wall"])
        _box_w(root, sx0_c - 0.14, sx0_c + 4.94, sy0_c - 0.10, sy1_c + 0.10, 2.22, 2.36, p["brg_soffit_shadow"])
        _box_w(root, sx0_c - 0.28, sx0_c + 5.08, sy0_c - 0.20, sy1_c + 0.20, 2.36, 2.54, p["brt_kiosk_dark"])

    # Junction pier at wy = -10396.0 where open iron-picket fence transitions to solid salmon-pink plaster wall (`F01-JM-F` right edge & `F01-JM-R`)
    jx_s, jy_s = w2l(es_out(-10396.0) + 3.65, -10396.0)
    root.box((jx_s, jy_s, 1.32), (0.54, 0.54, 2.74), p["jm_pink_pier"])
    root.box((jx_s, jy_s, 2.73), (0.62, 0.62, 0.10), p["bk_coping"])

    gate_s, gate_n = -10381.3, -10376.7
    for seg_y0, seg_y1 in ((-10396.0, gate_s), (gate_n, -10364.2)):
        n_bays = max(2, int(round((seg_y1 - seg_y0) / 4.2)))
        dy_b = (seg_y1 - seg_y0) / n_bays
        for bi in range(n_bays):
            ya, yb = seg_y0 + bi * dy_b, seg_y0 + (bi + 1) * dy_b
            xa, ya_l = w2l(es_out(ya) + 3.65, ya)
            xb, yb_l = w2l(es_out(yb) + 3.65, yb)
            txa, _ = w2l(es_out(ya) + 3.12, ya)
            txb, _ = w2l(es_out(yb) + 3.12, yb)
            # Raised stone retaining plinth (`Z = -0.05..0.52 m`) with stone coping overhang (`F01-JM-F` foreground)
            root.beam((txa, ya_l, 0.24), (txb, yb_l, 0.24), 0.62, 0.56, p["jm_stone_base"])
            root.beam((txa - 0.04, ya_l, 0.54), (txb - 0.04, yb_l, 0.54), 0.68, 0.07, p["plat_granite"])
            root.beam((xa, ya_l, 0.72), (xb, yb_l, 0.72), 0.30, 0.42, p["jm_pink_pier"])
            root.beam((xa, ya_l, 1.72), (xb, yb_l, 1.72), 0.26, 1.62, p["jm_salmon_wall"])
            root.beam((xa, ya_l, 2.57), (xb, yb_l, 2.57), 0.34, 0.10, p["jm_pink_pier"])
            if bi > 0:
                root.box((xa, ya_l, 1.56), (0.38, 0.38, 2.10), p["jm_salmon_wall"])

    # Sloped concrete driveway apron & wing transitions in front of the double sheet-iron gate (`F01-JM-F` x/W=0.36..0.46 & `F01-JM-R`)
    ap_w0, ap_w1 = es_out(gate_s) + 1.85, es_out(gate_s) + 3.88
    ap_x0, ap_ys = w2l(ap_w0, gate_s - 0.15)
    ap_x1, ap_yn = w2l(ap_w1, gate_n + 0.15)
    root.quad((ap_x0, ap_yn, 0.03), (ap_x0, ap_ys, 0.03), (ap_x1, ap_ys, 0.22), (ap_x1, ap_yn, 0.22), p["brg_conc"])
    for wy_cheek in (gate_s - 0.15, gate_n + 0.15):
        cx0, cy_c = w2l(ap_w0, wy_cheek)
        cx1, _ = w2l(ap_w1, wy_cheek)
        root.beam((cx0, cy_c, 0.08), (cx1, cy_c, 0.24), 0.16, 0.14, p["jm_stone_base"])

    for wy_pier in (gate_s, gate_n):
        px, py = w2l(es_out(wy_pier) + 3.65, wy_pier)
        root.box((px, py, 1.32), (0.64, 0.64, 2.74), p["jm_pink_pier"])
        root.box((px, py, 2.75), (0.74, 0.74, 0.12), p["jm_pink_pier"])
        root.box((px, py, 2.86), (0.54, 0.54, 0.11), p["jm_pink_pier"])
        root.box((px, py, 2.96), (0.34, 0.34, 0.10), p["jm_pink_pier"])

    # Double light-grey sheet-iron gate leaves with perimeter stiffener frames & center latch bar (`F01-JM-F` x/W=0.402..0.452)
    gs_x, gs_y = w2l(es_out(gate_s) + 3.85, gate_s + 0.22)
    gn_x, gn_y = w2l(es_out(gate_n) + 3.85, gate_n - 0.22)
    gm_x, gm_y = 0.5 * (gs_x + gn_x), 0.5 * (gs_y + gn_y)
    root.beam((gs_x, gs_y, 1.28), (gm_x, gm_y - 0.025, 1.28), 0.07, 2.12, p["jm_iron_gate"])
    root.beam((gm_x, gm_y + 0.025, 1.28), (gn_x, gn_y, 1.28), 0.07, 2.12, p["jm_iron_gate"])
    for z_gf in (0.28, 1.24, 2.30):
        root.beam((gs_x - 0.03, gs_y, z_gf), (gm_x - 0.03, gm_y - 0.03, z_gf), 0.04, 0.06, p["brg_door_grey"])
        root.beam((gm_x - 0.03, gm_y + 0.03, z_gf), (gn_x - 0.03, gn_y, z_gf), 0.04, 0.06, p["brg_door_grey"])
    root.box((gm_x - 0.05, gm_y, 1.28), (0.04, 0.10, 2.14), p["jm_dark_fence"])
    root.box((gm_x - 0.07, gm_y, 1.22), (0.05, 0.36, 0.08), p["brg_door_grey"])

    # Tall concrete utility pole + yellow-black base warning bands + angled concrete guy-strut (`F01-JM-F` x/W=0.468..0.556 & `F01-JM-R` x/W=0.35..0.43)
    up_wx, up_wy = es_out(-10382.3) + 2.68, -10382.3
    up_x, up_y = w2l(up_wx, up_wy)
    root.cylinder((up_x, up_y, -0.05), (up_x, up_y, 8.95), 0.145, p["brg_conc"], segments=10, r2=0.098)
    for k_yb in range(5):
        zb0 = 0.78 + k_yb * 0.13
        root.cylinder(
            (up_x, up_y, zb0),
            (up_x, up_y, zb0 + 0.13),
            0.148,
            p["brt_trim_gold"] if k_yb % 2 == 0 else p["rail_hood_blk"],
            segments=10,
        )
    root.beam((up_x - 0.10, up_y - 0.85, 8.35), (up_x - 0.10, up_y + 0.85, 8.35), 0.07, 0.07, p["cat_steel"])
    root.beam((up_x + 0.10, up_y - 0.72, 8.70), (up_x + 0.10, up_y + 0.72, 8.70), 0.06, 0.06, p["cat_steel"])
    gs_bx, gs_by = w2l(up_wx + 0.12, -10377.4)
    root.cylinder((gs_bx, gs_by, -0.05), (up_x + 0.04, up_y + 0.08, 6.75), 0.095, p["brg_conc"], segments=8, r2=0.082)

    # Poster board on northern salmon wall bay (`F01-JM-F` x/W=0.184..0.226, abstract color fields without fabricated text)
    pb_x, pb_y = w2l(es_out(-10369.5) + 3.49, -10369.5)
    root.box((pb_x, pb_y, 1.66), (0.04, 1.95, 0.90), p["sign_white"])
    root.box((pb_x - 0.02, pb_y - 0.35, 1.72), (0.02, 1.05, 0.56), p["sign_cyan"])
    root.box((pb_x - 0.02, pb_y + 0.52, 1.56), (0.02, 0.62, 0.38), p["brt_sky_blue"])

    # Compact set-back white courtyard duty room (`F01-JM-F` x/W=0.63..0.81 & `F01-JM-R` x/W=0.14..0.38) + distant blue-roofed low workshop
    bw_x0 = es_out(-10384.0) + 8.6
    _box_w(root, bw_x0, bw_x0 + 5.8, -10387.8, -10379.2, -0.05, 2.86, p["res_white"])
    _box_w(root, bw_x0 - 0.25, bw_x0 + 6.05, -10388.0, -10379.0, 2.86, 3.02, p["res_plinth"])
    for wy_dw in (-10385.6, -10381.4):
        _quad_v_w(root, bw_x0 - 0.03, wy_dw + 0.72, bw_x0 - 0.03, wy_dw - 0.72, 1.25, 2.32, p["res_glass"])
    _box_w(root, bw_x0 + 16.5, bw_x0 + 27.5, -10380.0, -10366.0, -0.05, 2.95, p["res_ivory"])
    _box_w(root, bw_x0 + 16.2, bw_x0 + 27.8, -10380.3, -10365.7, 2.95, 3.22, p["bk_blue_gate"])

    for side_s, wy_off in ((-1.0, -4.6), (1.0, 4.6)):
        wx_sig = es_out(RAIL_CROSSING_Y + wy_off) + 0.88
        wy_sig = rail_wy_at_wx(wx_sig) + wy_off
        _build_railway_signal_post(root, p, wx_sig, wy_sig, face_sign=side_s, with_ladder=True, ladder_dx=0.55)

        bx_p, by_p = w2l(wx_sig - 0.12, wy_sig + side_s * 3.2)
        root.cylinder((bx_p, by_p, -0.03), (bx_p, by_p, 0.92), 0.065, p["rail_hood_blk"], segments=10)
        root.cylinder((bx_p, by_p, 0.72), (bx_p, by_p, 0.80), 0.068, p["sign_white"], segments=10)
        fx_p, fy_p = w2l(wx_sig + 0.25, wy_sig + side_s * 1.8)
        root.box((fx_p, fy_p, 0.04), (0.28, 0.28, 0.16), p["res_plinth"])
        root.cylinder((fx_p, fy_p, -0.03), (fx_p, fy_p, 6.20), 0.075, p["brg_rail"], segments=8, r2=0.055)
        root.beam((fx_p, fy_p, 6.18), (fx_p - 0.65, fy_p, 6.38), 0.05, 0.05, p["brg_rail"])
        root.box((fx_p - 0.72, fy_p, 6.36), (0.34, 0.22, 0.14), p["rail_hood_blk"])

    # East Street Wall Railway-Spur Return Wing Walls, Stepped Pink-Brick Piers, Recessed Iron Gate & Duty Room (`沿横轨核东侧街墙`, `F01-TL-R` & `F01-JM-F/R`!)
    es_rg_x = es_out(RAIL_CROSSING_Y) + 8.15
    es_rg_y = rail_wy_at_wx(es_rg_x)
    for wy_c_e, wy_g_e in ((-10364.2, es_rg_y - 3.6), (-10355.6, es_rg_y + 3.6)):
        wx_c_e = es_out(wy_c_e) + 3.65
        cx_l, cy_l = w2l(wx_c_e, wy_c_e)
        gx_l, gy_l = w2l(es_rg_x, wy_g_e)
        # Stepped pink-brick corner & gate piers matching `F01-JM` (grounded to Z=-0.05m)!
        for px_e, py_e in ((cx_l, cy_l), (gx_l, gy_l)):
            root.box((px_e, py_e, 1.34), (0.64, 0.64, 2.78), p["jm_pink_pier"])
            root.box((px_e, py_e, 2.79), (0.74, 0.74, 0.12), p["jm_pink_pier"])
            root.box((px_e, py_e, 2.90), (0.54, 0.54, 0.10), p["jm_pink_pier"])
        root.beam((cx_l, cy_l, 0.34), (gx_l, gy_l, 0.34), 0.30, 0.78, p["jm_stone_base"])
        root.beam((cx_l, cy_l, 1.76), (gx_l, gy_l, 1.76), 0.24, 2.04, p["jm_salmon_wall"])
        root.beam((cx_l, cy_l, 2.82), (gx_l, gy_l, 2.82), 0.32, 0.10, p["jm_pink_pier"])
    eg_s_x, eg_s_y = w2l(es_rg_x, es_rg_y - 3.3)
    eg_n_x, eg_n_y = w2l(es_rg_x, es_rg_y + 3.3)
    eg_m_x, eg_m_y = 0.5 * (eg_s_x + eg_n_x), 0.5 * (eg_s_y + eg_n_y)
    root.beam((eg_s_x, eg_s_y, 1.32), (eg_m_x, eg_m_y - 0.04, 1.32), 0.08, 2.36, p["jm_iron_gate"])
    root.beam((eg_m_x, eg_m_y + 0.04, 1.32), (eg_n_x, eg_n_y, 1.32), 0.08, 2.36, p["jm_iron_gate"])
    _box_w(root, es_rg_x + 0.8, es_rg_x + 7.2, es_rg_y + 4.1, es_rg_y + 9.6, -0.05, 3.22, p["res_white"])
    _box_w(root, es_rg_x + 0.6, es_rg_x + 7.4, es_rg_y + 3.9, es_rg_y + 9.8, 3.22, 3.40, p["res_plinth"])

    yc = -10355.6
    while yc + 4.8 <= -10305.0:
        xa, ya_l = w2l(es_out(yc) + 3.65, yc)
        xb, yb_l = w2l(es_out(yc + 4.8) + 3.65, yc + 4.8)
        root.beam((xa, ya_l, 0.34), (xb, yb_l, 0.34), 0.30, 0.78, p["jm_stone_base"])
        root.beam((xa, ya_l, 1.78), (xb, yb_l, 1.78), 0.24, 2.08, p["jm_salmon_wall"])
        root.beam((xa, ya_l, 2.86), (xb, yb_l, 2.86), 0.32, 0.10, p["bk_coping"])
        root.box((xa, ya_l, 1.41), (0.36, 0.36, 2.92), p["jm_pink_pier"])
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
            # Grounded dark charcoal-brown brick dado (`Z = -0.05..0.68 m`) + light-beige ceramic-tile shaft + dark slate coping
            root.beam((xa, ya_l, 0.315), (xb, yb_l, 0.315), 0.34, 0.73, p["bk_dado_dark"])
            root.beam((xa, ya_l, 1.87), (xb, yb_l, 1.87), 0.26, 2.38, p["bk_tile_beige"])
            root.beam((xa, ya_l, 3.11), (xb, yb_l, 3.11), 0.36, 0.10, p["bk_coping"])
            root.box((xa, ya_l, 1.56), (0.38, 0.36, 3.00), p["bk_tile_beige"])
            root.box((xa, ya_l, 0.315), (0.40, 0.38, 0.73), p["bk_dado_dark"])
            if bi % 2 == 0:
                # Stepped cloud/fan-shaped relief medallion (`F01-BK-F` x/W=0.58 & 0.72)
                root.box((xm - 0.145, ym_l, 1.94), (0.055, 1.58, 0.76), p["bk_relief"])
                root.box((xm - 0.165, ym_l, 1.94), (0.045, 1.12, 1.06), p["bk_relief"])
                root.box((xm - 0.180, ym_l, 1.94), (0.030, 0.72, 0.64), p["sign_white"])
            else:
                root.box((xm - 0.145, ym_l, 1.94), (0.050, 0.78, 0.56), p["bk_relief"])
                root.box((xm - 0.165, ym_l, 1.94), (0.035, 0.52, 0.38), p["sign_white"])

    _beige_wall_run(-10305.0, -10190.0)
    gx_c = es_out(-10184.0) + wall_off + 1.8
    _box_w(root, gx_c, gx_c + 4.8, -10189.2, -10183.0, -0.05, 2.88, p["sign_white"])
    _box_w(root, gx_c - 0.1, gx_c + 4.9, -10189.3, -10182.9, 2.88, 3.00, p["brt_col_blue"])
    _beige_wall_run(-10178.0, F01_BK_GATE_Y0)
    _beige_wall_run(F01_BK_GATE_Y1, -10006.0)

    # Group 7 Symmetric 90° ceramic-tile return walls (`ret_depth = 15.20 m` per `Q35-WL-F` 0.705..0.935 & `Q35-WL-R` 0.305..0.495!)
    # connecting to the deeply recessed bright royal-blue corrugated double metal gate (`wx_gate ≈ -5141.5`, well inside `-5000` bound)
    ret_depth = 15.20
    wx_gate = max(es_out(F01_BK_GATE_Y0), es_out(F01_BK_GATE_Y1)) + wall_off + ret_depth
    for wy_ret in (F01_BK_GATE_Y0, F01_BK_GATE_Y1):
        wx_w = es_out(wy_ret) + wall_off
        ret_mat = p["bk_relief"] if wy_ret == F01_BK_GATE_Y1 else p["bk_tile_beige"]
        # Subdivide 15.2 m return wall into 3 bays (~5.07 m each) with relief medallions to prevent near-plane triangle culling
        for r_k in range(3):
            wa = wx_w + (r_k / 3.0) * (wx_gate - wx_w)
            wb = wx_w + ((r_k + 1) / 3.0) * (wx_gate - wx_w)
            xa, ya_l = w2l(wa, wy_ret)
            xb, yb_l = w2l(wb, wy_ret)
            root.beam((xa, ya_l, 0.315), (xb, yb_l, 0.315), 0.34, 0.73, p["bk_dado_dark"])
            root.beam((xa, ya_l, 1.87), (xb, yb_l, 1.87), 0.26, 2.38, ret_mat)
            root.beam((xa, ya_l, 3.11), (xb, yb_l, 3.11), 0.36, 0.10, p["bk_coping"])
            xm_r = 0.5 * (xa + xb)
            root.box((xm_r, ya_l, 1.94), (1.35, 0.32, 0.84), p["sign_white"])
        cx_c, cy_c = w2l(wx_w, wy_ret)
        root.box((cx_c, cy_c, 1.56), (0.44, 0.44, 3.02), ret_mat)
        root.box((cx_c, cy_c, 0.315), (0.46, 0.46, 0.73), p["bk_dado_dark"])
        gx_p, gy_p = w2l(wx_gate, wy_ret)
        root.box((gx_p, gy_p, 1.58), (0.54, 0.54, 3.06), ret_mat)
        root.box((gx_p, gy_p, 0.315), (0.56, 0.56, 0.73), p["bk_dado_dark"])
        root.box((gx_p, gy_p, 3.14), (0.62, 0.62, 0.10), p["bk_coping"])

    # South apron corner concrete utility pole + double cross-arms & insulators (`Q35-WL-F` right foreground x/W=0.78..0.85, `2.18 m` East of curb!)
    wl_p_wy = F01_BK_GATE_Y0 - 1.85
    wl_px, wl_py = w2l(es_out(wl_p_wy) + 2.18, wl_p_wy)
    root.cylinder((wl_px, wl_py, -0.05), (wl_px, wl_py, 8.95), 0.148, p["brg_conc"], segments=10, r2=0.100)
    for z_wlc in (8.18, 8.62):
        root.beam((wl_px - 0.10, wl_py - 0.82, z_wlc), (wl_px - 0.10, wl_py + 0.82, z_wlc), 0.068, 0.068, p["cat_steel"])
        for dy_ins in (-0.65, 0.0, 0.65):
            root.cylinder((wl_px - 0.10, wl_py + dy_ins, z_wlc + 0.03), (wl_px - 0.10, wl_py + dy_ins, z_wlc + 0.15), 0.032, p["cat_insul"], segments=6)
    for kb_r, wy_rb in enumerate((-10103.0, -10101.2, -10099.4, -10090.6, -10088.8, -10087.0)):
        wx_rb = es_out(wy_rb) + 4.35 + (kb_r % 3) * 1.15
        rbx_l, rby_l = w2l(wx_rb, wy_rb)
        root.box((rbx_l, rby_l, 0.23), (0.48, 0.48, 0.48), p["bk_stone_block"])
    wl_sg_x, wl_sg_y = w2l(es_out(-10122.0) + 0.72, -10122.0)
    for dy_sp in (-0.34, 0.34):
        root.cylinder((wl_sg_x, wl_sg_y + dy_sp, -0.03), (wl_sg_x, wl_sg_y + dy_sp, 2.52), 0.036, p["brg_rail"], segments=8)
    root.box((wl_sg_x - 0.02, wl_sg_y, 2.06), (0.04, 0.86, 0.92), p["sign_white"])
    root.box((wl_sg_x - 0.035, wl_sg_y, 2.34), (0.02, 0.80, 0.24), p["sign_blue"])

    # Corner convex traffic mirror post (`F01-BK-F` x/W=0.805: tan utility post + orange-red hood + silver convex mirror + upper sign back)
    cx_sw, cy_sw = w2l(es_out(F01_BK_GATE_Y1) + wall_off + 0.32, F01_BK_GATE_Y1 - 0.36)
    root.cylinder((cx_sw, cy_sw, -0.05), (cx_sw, cy_sw, 3.65), 0.068, p["res_sand"], segments=8)
    mx_p, my_p = cx_sw - 0.38, cy_sw + 0.05
    root.cylinder((mx_p, my_p, -0.05), (mx_p, my_p, 2.55), 0.042, p["brg_rail"], segments=8)
    root.cylinder((mx_p - 0.07, my_p - 0.02, 1.66), (mx_p + 0.03, my_p + 0.02, 1.66), 0.28, p["sign_red"], segments=14)
    root.cylinder((mx_p - 0.09, my_p - 0.03, 1.66), (mx_p - 0.05, my_p - 0.01, 1.66), 0.23, p["brt_stainless"], segments=14)
    root.box((cx_sw + 0.08, cy_sw - 0.06, 2.08), (0.04, 0.46, 0.46), p["brt_stainless"])

    # Subdivided modular bright royal-blue corrugated double metal gate (`F01-BK-F` x/W=0.945..1.00 — 1.0m panels prevent near-plane culling!)
    gate_span_y = F01_BK_GATE_Y1 - F01_BK_GATE_Y0 - 0.20
    n_gmod = 17
    dy_gm = gate_span_y / n_gmod
    for gm_i in range(n_gmod):
        gya = F01_BK_GATE_Y0 + 0.10 + gm_i * dy_gm
        gyb = gya + dy_gm
        _box_w(root, wx_gate - 0.08, wx_gate + 0.08, gya, gyb, 0.04, 3.04, p["bk_blue_gate"])
        for sub_r in (0.25, 0.75):
            yr = gya + sub_r * dy_gm
            _box_w(root, wx_gate - 0.11, wx_gate + 0.11, yr - 0.045, yr + 0.045, 0.06, 3.00, p["brt_blue_dk"])
    # Center double-leaf meeting stile & perimeter frame
    ym_gate = 0.5 * (F01_BK_GATE_Y0 + F01_BK_GATE_Y1)
    _box_w(root, wx_gate - 0.13, wx_gate + 0.13, ym_gate - 0.06, ym_gate + 0.06, 0.04, 3.05, p["brt_blue_dk"])
    for z_rail_g in (0.12, 1.54, 2.98):
        for gm_i in range(4):
            ra = F01_BK_GATE_Y0 + 0.10 + (gm_i / 4.0) * gate_span_y
            rb = F01_BK_GATE_Y0 + 0.10 + ((gm_i + 1) / 4.0) * gate_span_y
            _box_w(root, wx_gate - 0.12, wx_gate + 0.12, ra, rb, z_rail_g - 0.04, z_rail_g + 0.04, p["brt_col_blue"])

    # Curved square beige stone block bollards + black-and-yellow steel sidewalk bollards (`F01-BK-F` x/W=0.38..0.77)
    for kb_i, wy_st in enumerate((-10087.0, -10085.3, -10083.6, -10081.9, -10080.2, -10078.6)):
        wx_st = es_out(wy_st) + 3.42 - 0.44 * max(0, 3 - kb_i)
        sx_b, sy_b = w2l(wx_st, wy_st)
        root.box((sx_b, sy_b, 0.21), (0.46, 0.46, 0.44), p["bk_stone_block"])
    for wy_bol in (-10084.2, -10080.8, -10077.4, -10074.0, -10070.6):
        bx_s, by_s = w2l(es_out(wy_bol) + 0.52, wy_bol)
        root.cylinder((bx_s, by_s, -0.02), (bx_s, by_s, 0.88), 0.052, p["rail_hood_blk"], segments=10)
        root.cylinder((bx_s, by_s, 0.72), (bx_s, by_s, 0.79), 0.055, p["brt_trim_gold"], segments=10)

    # Sidewalk No-Parking Sign + white `"辅路"` supplementary sub-plate (`F01-BK-F` x/W=0.378 & `F01-BK-R` x/W=0.443)
    np_x, np_y = w2l(es_out(-10071.5) + 0.68, -10071.5)
    root.cylinder((np_x, np_y, -0.02), (np_x, np_y, 2.58), 0.042, p["brg_rail"], segments=8)
    root.cylinder((np_x, np_y - 0.05, 2.38), (np_x, np_y - 0.02, 2.38), 0.28, p["sign_red"], segments=14)
    root.cylinder((np_x, np_y - 0.06, 2.38), (np_x, np_y - 0.04, 2.38), 0.21, p["sign_blue"], segments=14)
    root.beam((np_x - 0.16, np_y - 0.065, 2.22), (np_x + 0.16, np_y - 0.065, 2.54), 0.02, 0.045, p["sign_red"])
    root.beam((np_x - 0.16, np_y - 0.065, 2.54), (np_x + 0.16, np_y - 0.065, 2.22), 0.02, 0.045, p["sign_red"])
    root.cylinder((np_x, np_y - 0.02, 2.38), (np_x, np_y + 0.02, 2.38), 0.285, p["brt_stainless"], segments=14)
    root.box((np_x, np_y - 0.04, 1.98), (0.38, 0.03, 0.20), p["sign_white"])
    root.box((np_x, np_y - 0.015, 1.98), (0.40, 0.02, 0.22), p["brt_stainless"])
    root.text_3d("辅路", (np_x, np_y - 0.065, 1.98), 0.10, p["rail_hood_blk"], local_yaw=0.0, max_width=0.32, bold=True, depth=0.012)

    # Sidewalk concrete utility pole + angled guy-strut at wy = -10076.6 (`F01-BK-F` x/W=0.42..0.47)
    bp_wx, bp_wy = es_out(-10076.6) + 2.25, -10076.6
    bp_x, bp_y = w2l(bp_wx, bp_wy)
    root.cylinder((bp_x, bp_y, -0.05), (bp_x, bp_y, 8.85), 0.14, p["brg_conc"], segments=10, r2=0.095)
    for k_yb in range(4):
        zb0 = 0.80 + k_yb * 0.13
        root.cylinder((bp_x, bp_y, zb0), (bp_x, bp_y, zb0 + 0.13), 0.144, p["brt_trim_gold"] if k_yb % 2 == 0 else p["rail_hood_blk"], segments=10)
    bgs_x, bgs_y = w2l(bp_wx + 0.15, -10080.8)
    root.cylinder((bgs_x, bgs_y, -0.05), (bp_x + 0.04, bp_y - 0.06, 6.45), 0.092, p["brg_conc"], segments=8, r2=0.080)

    # Twin-pole H-frame elevated outdoor distribution transformer platform on sidewalk (`F01-BK-R` left foreground x/W=0.08..0.24)
    tr_y0, tr_y1 = -10064.8, -10061.6
    tr_wx = es_out(-10063.2) + 2.15
    tx0, ty0 = w2l(tr_wx, tr_y0)
    tx1, ty1 = w2l(tr_wx, tr_y1)
    for px_t, py_t in ((tx0, ty0), (tx1, ty1)):
        root.cylinder((px_t, py_t, -0.05), (px_t, py_t, 8.90), 0.145, p["brg_conc"], segments=10, r2=0.098)
    for z_hb in (3.18, 5.35, 7.85):
        root.beam((tx0 - 0.28, ty0, z_hb), (tx1 - 0.28, ty1, z_hb), 0.08, 0.08, p["cat_steel"])
        root.beam((tx0 + 0.28, ty0, z_hb), (tx1 + 0.28, ty1, z_hb), 0.08, 0.08, p["cat_steel"])
    tm_x, tm_y = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
    root.box((tm_x, tm_y, 3.66), (0.76, 1.28, 0.88), p["cat_insul"])
    root.box((tm_x, tm_y, 3.24), (0.86, 2.85, 0.08), p["cat_steel"])
    root.box((tx1 + 0.36, ty1 + 0.18, 1.92), (0.42, 0.76, 1.15), p["brt_stainless"])

    # Set-back 3-storey park office buildings (`setback = 45.0..48.0 m` instead of `18.0 m`!) so open sky cleanly separates
    # the continuous 3.15 m beige ceramic-tile wall from the distant park building (`F01-BK-F` x/W=0.83..1.00 & `F01-BK-R`!)
    for by0, by1, setback_m, nfl, bkey in (
        (-10286.0, -10218.0, 46.0, 3, "res_sand"),
        (-10172.0, -10112.0, 48.0, 3, "res_ivory"),
        (-10084.0, -10018.0, 45.0, 3, "res_sand"),
    ):
        wx0 = es_out(0.5 * (by0 + by1)) + setback_m
        _build_residential_slab(root, p, wx0, wx0 + 38.0, by0, by1, n_floors=nfl, body_key=bkey, gable_key="", podium_shop=False)


def _build_west_courtyard_wall(root, p, wy0: float, wy1: float) -> None:
    step = 5.5
    yc = wy0
    while yc + step <= wy1:
        x0 = interp_cx(CX_WEST_SERVICE, yc) - 7.5
        x1 = interp_cx(CX_WEST_SERVICE, yc + step) - 7.5
        px0, py0 = w2l(x0, yc)
        px1, py1 = w2l(x1, yc + step)
        root.box((px0, py0, 1.08), (0.42, 0.42, 2.26), p["res_sand"])
        root.beam((px0, py0, 0.24), (px1, py1, 0.24), 0.24, 0.58, p["res_plinth"])
        root.beam((px0, py0, 1.32), (px1, py1, 1.32), 0.12, 1.58, p["res_ivory"])
        yc += step


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_brt_island_station(root, p)
    _build_trolleybus_catenary(root, p)
    _build_pedestrian_overpass_and_signs(root, p)

    # 1. Foreground & Midground East-Side Heyi Dongli South 6F Red-Brick Residential Slabs & 1F Retail Podiums
    #    (`S16_axis`, `BD_004 F01-BR-F/R`, `Q35-RP-R` — retains all 3 registered `storefront_display` shops with `blocked=0`,
    #    removes fake 3F blocks that hid `20#` and `19#`'s coral-red brick West gables, and avoids duplicate shop signs!):
    _build_east_south_1f_podiums(root, p, shop_base=1)
    # `18#` (at East bridge head, `wx0=-5123.0` per `Q25-BR-R` x/W=0.95..1.00 & `Q25-BK-F`), `19#` (right behind East ramp, `Q25-BK-F` & `S16_axis`),
    # `20#` (directly behind 1F China Post & 3 shops, revealing South white balconies in `Review_F01_BR_F`), `21#` (south of `Review_F01_BR_F`) & inner slab:
    _build_heyi_brick_slab(root, p, -5123.0, -5066.0, -10531.6, -10517.4, n_floors=6, variant_seed=1, west_center_white_band=True)
    _build_heyi_brick_slab(root, p, -5134.2, -5075.0, -10558.2, -10543.8, n_floors=6, variant_seed=2, west_center_white_band=True)
    _build_heyi_brick_slab(root, p, -5133.2, -5074.0, -10593.6, -10579.2, n_floors=6, variant_seed=3, west_center_white_band=False)
    _build_heyi_brick_slab(root, p, -5133.5, -5074.0, -10636.6, -10622.4, n_floors=6, variant_seed=4, west_center_white_band=False)
    _build_heyi_brick_slab(root, p, -5098.0, -5038.5, -10576.0, -10561.6, n_floors=6, variant_seed=5, west_center_white_band=False)
    _build_residential_slab(root, p, -5138.0, -5102.0, -10668.0, -10644.0, n_floors=5, podium_shop=True, fascia_mat=p["brt_blue_dk"], sign_label="")

    # 2. Differentiated Northern Regimes (`F01-TL` West railway, `F01-JM` `Y = -10514..-10305` & `F01-BK` `Y = -10305..-10006`)
    _build_f01_tl_west_railway(root, p)
    _build_f01_jm_segment(root, p)
    _build_f01_bk_segment(root, p)
    _build_west_courtyard_wall(root, p, -10106.0, -10052.0)

    # 3. Group 7 Calibrated West-Side Frontage (`Q35-RP-F/R`, `Q35-SG-F/R`, `Q35-ST-R` & `04_F01_booth_ramp_bridge.md`):
    #    - Along the station & overpass (`wy = -10602 .. -10484`), West sidewalk opens onto a `12-14 m` parking forecourt
    #      backed by a 1-storey flat-roofed ground-floor retail strip (`Z_top = 4.36 m`, `wx = -5240.0 .. -5224.2`: dark/green/red
    #      shop fascias south of the bridge & warm ochre/green shop fascias north of the bridge — NO fake 5F/6F curbside blocks!),
    #      with the 6-storey Heyi Xili residential slabs set back in the true western distance (`wx = -5312 .. -5264`)!
    def _build_west_1f_retail_strip(
        wx0_r: float,
        wx1_r: float,
        wy0_r: float,
        wy1_r: float,
        bay_defs: tuple[tuple[str, float, str], ...],
    ) -> None:
        """Round 05 Group 4 West 1-storey retail strip (`Q35-RP-F/R`, `Q35-SG-R`, `Test05_PostStation_R3`):
        - Preserves exact existing footprint (`wx0_r..wx1_r, wy0_r..wy1_r`, zero building copying or street-wall extension);
        - Adds grounded dark granite wall plinths & entry thresholds (`墙脚`), stepped parapet heights (`3.96-4.48 m`),
          deep `0.52 m` ground-floor shopfront recesses (`首层退进`), recessed dark under-eave shadow bands (`檐下暗带`),
          projecting metal rain hoods, and alternating light-grey horizontal-slat corrugated roller-shutter bays (`卷帘门`,
          closed or half-open auto-care service bays) vs recessed dark-framed glazed shopfronts.
        """
        _box_w(root, wx0_r, wx1_r + 0.04, wy0_r, wy1_r, -0.05, 0.34, p["res_plinth"])
        _box_w(root, wx1_r - 0.05, wx1_r + 0.54, wy0_r + 0.10, wy1_r - 0.10, -0.05, 0.09, p["plat_granite"])
        _box_w(root, wx0_r + 0.16, wx1_r - 0.54, wy0_r + 0.12, wy1_r - 0.12, 0.34, 3.92, p["shop_wall"])
        n_sb = len(bay_defs)
        dy_sb = (wy1_r - wy0_r) / n_sb
        for si_r, (fkey, z_par, mode_r) in enumerate(bay_defs):
            ya_r = wy0_r + si_r * dy_sb
            yb_r = ya_r + dy_sb
            ym_r = 0.5 * (ya_r + yb_r)
            # Grounded structural bay pilaster (`墙脚` + ivory column shaft)
            _box_w(root, wx1_r - 0.56, wx1_r + 0.08, ya_r - 0.20, ya_r + 0.20, -0.05, 0.50, p["res_plinth"])
            _box_w(root, wx1_r - 0.54, wx1_r + 0.04, ya_r - 0.18, ya_r + 0.18, 0.50, z_par - 0.08, p["res_ivory"])
            if si_r == n_sb - 1:
                _box_w(root, wx1_r - 0.56, wx1_r + 0.08, yb_r - 0.20, yb_r + 0.20, -0.05, 0.50, p["res_plinth"])
                _box_w(root, wx1_r - 0.54, wx1_r + 0.04, yb_r - 0.18, yb_r + 0.18, 0.50, z_par - 0.08, p["res_ivory"])
            # Deep dark under-eave shadow band (`檐下暗带`, `Z = 2.74..2.98 m`) + projecting metal rain hood (`2.67..2.74 m`)
            _box_w(root, wx1_r - 0.54, wx1_r + 0.04, ya_r + 0.16, yb_r - 0.16, 2.74, 2.98, p["brg_soffit_shadow"])
            _box_w(root, wx1_r - 0.20, wx1_r + 0.34, ya_r + 0.22, yb_r - 0.22, 2.67, 2.74, p["brt_steel_dk"])
            # Stepped signboard fascia + abstract horizontal trim stripe + dark parapet coping
            _box_w(root, wx0_r + 0.12, wx1_r + 0.12, ya_r + 0.06, yb_r - 0.06, 2.98, z_par - 0.08, p[fkey])
            _box_w(root, wx1_r + 0.08, wx1_r + 0.15, ya_r + 0.12, yb_r - 0.12, 3.04, 3.12, p["sign_white"])
            _box_w(root, wx0_r - 0.06, wx1_r + 0.18, ya_r - 0.02, yb_r + 0.02, z_par - 0.08, z_par, p["bk_coping"])

            if mode_r == "shutter_closed":
                # Light-grey corrugated horizontal-slat closed roller-shutter bay (`卷帘门`, `Q35-RP-F/R`)
                _box_w(root, wx1_r - 0.44, wx1_r - 0.26, ya_r + 0.28, yb_r - 0.28, 0.10, 2.68, p["ac_unit"])
                for kz_w in range(9):
                    zw_s = 0.26 + kz_w * 0.26
                    _box_w(root, wx1_r - 0.27, wx1_r - 0.22, ya_r + 0.34, yb_r - 0.34, zw_s, zw_s + 0.05, p["brg_door_grey"])
                for yg_t in (ya_r + 0.26, yb_r - 0.26):
                    _box_w(root, wx1_r - 0.34, wx1_r - 0.20, yg_t - 0.04, yg_t + 0.04, 0.10, 2.68, p["shop_frame"])
            elif mode_r == "shutter_half":
                # Half-rolled-up auto-wash / repair service bay (`浩博车行` double garage openings in `Q35-RP-F` x/W=0.15..0.24!)
                for sub_y0, sub_y1 in ((ya_r + 0.28, ym_r - 0.14), (ym_r + 0.14, yb_r - 0.28)):
                    _box_w(root, wx1_r - 0.52, wx1_r - 0.18, sub_y0 - 0.06, sub_y1 + 0.06, 2.02, 2.68, p["ac_unit"])
                    for kz_h in range(3):
                        zh_s = 2.08 + kz_h * 0.19
                        _box_w(root, wx1_r - 0.20, wx1_r - 0.15, sub_y0, sub_y1, zh_s, zh_s + 0.04, p["brg_door_grey"])
                    _box_w(root, wx1_r - 1.45, wx1_r - 0.50, sub_y0, sub_y1, 0.10, 2.64, p["brg_soffit_shadow"])
                _box_w(root, wx1_r - 0.52, wx1_r - 0.16, ym_r - 0.14, ym_r + 0.14, 0.10, 2.68, p["res_ivory"])
            else:
                # Deeply recessed glazed shopfront (`wx1_r - 0.46`) with granite entry step & dark aluminum mullions
                _box_w(root, wx1_r - 0.44, wx1_r + 0.36, ym_r - 0.95, ym_r + 0.95, -0.05, 0.16, p["plat_granite"])
                _box_w(root, wx1_r - 0.50, wx1_r - 0.38, ya_r + 0.24, yb_r - 0.24, 0.10, 0.36, p["res_plinth"])
                _quad_v_w(root, wx1_r - 0.42, ya_r + 0.28, wx1_r - 0.42, yb_r - 0.28, 0.34, 2.66, p["shop_glass"])
                for xm_off in (-0.85, 0.0, 0.85):
                    _box_w(root, wx1_r - 0.46, wx1_r - 0.36, ym_r + xm_off - 0.035, ym_r + xm_off + 0.035, 0.16, 2.66, p["shop_frame"])
                _box_w(root, wx1_r - 0.46, wx1_r - 0.36, ya_r + 0.26, yb_r - 0.26, 2.18, 2.25, p["shop_frame"])

    _build_west_1f_retail_strip(
        -5239.8,
        -5224.2,
        -10602.0,
        -10527.5,
        (
            ("shop_ochre", 4.18, "glass"),
            ("shop_frame", 4.42, "glass"),
            ("post_green", 4.12, "glass"),
            ("shop_red", 4.48, "shutter_half"),
            ("shop_red", 4.32, "shutter_closed"),
            ("post_green", 4.04, "glass"),
            ("brt_blue_dk", 3.96, "shutter_closed"),
        ),
    )
    _build_west_1f_retail_strip(
        -5240.8,
        -5225.2,
        -10515.5,
        -10484.5,
        (
            ("post_green", 4.06, "shutter_closed"),
            ("shop_ochre", 4.36, "glass"),
            ("shop_ochre", 4.24, "shutter_half"),
            ("shop_red", 4.02, "glass"),
        ),
    )

    west_north_blocks = (
        (-5312.0, -5264.0, -10596.0, -10578.0, 6, "res_white", "res_coral", False),
        (-5314.0, -5266.0, -10556.0, -10538.0, 6, "res_ivory", "res_sand", False),
        (-5316.0, -5268.0, -10516.0, -10498.0, 6, "res_sand", "res_coral", False),
        # `Q35-TL-F/R` (`F01-CE2`): clear the southwest railway quadrant (`wy = -10482..-10358`) of any curbside 5F/6F slabs!
        (-5348.0, -5298.0, -10476.0, -10458.0, 5, "res_ivory", "res_coral", False),
        (-5348.0, -5298.0, -10402.0, -10384.0, 4, "res_white", "res_coral", False),
        (-5318.0, -5268.0, -10338.0, -10320.0, 4, "res_sand", "res_ivory", False),
        (-5306.0, -5254.0, -10292.0, -10274.0, 5, "res_ivory", "res_sand", False),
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
