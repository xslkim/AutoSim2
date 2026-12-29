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
        "brg_spandrel_grey": ir.mat("NYB_L_BridgeSpandrelGrey", "#9c9e9a", kind="stone", rough=0.76),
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
    col_ys = (-0.60, 8.10, 16.80)  # Verified 2 spans x 8.70 m = 17.40 m, 3 pairs of protruding sky-blue columns!
    y_canopy_s, y_canopy_n = -3.00, 19.20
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

    # North 1:31 accessible ramp (`ly = 25.40 -> 29.80, Z = 0.36 -> 0.22 m`) & coaxial north throat apron (`ly = 29.80 -> 38.10`)
    st.box((0.0, 0.5 * (y_plat_n + y_ramp_n), 0.5 * (z_ground + z_apron)), (plat_w - 0.06, y_ramp_n - y_plat_n, z_apron - z_ground), p["brt_plinth_dk"])
    st.beam((0.0, y_plat_n, z_plat - 0.045), (0.0, y_ramp_n, z_apron - 0.045), plat_w, 0.09, p["plat_granite"])
    apron_poly = [
        (-half_pw, y_ramp_n),
        (half_pw, y_ramp_n),
        (half_pw + 0.08, 35.90),
        (1.50, y_throat_n),
        (-1.50, y_throat_n),
        (-half_pw, 34.40),
    ]
    st.prism(apron_poly, z_ground, z_apron - 0.045, p["brt_plinth_dk"], cap_bottom=False, cap_top=False)
    st.prism(apron_poly, z_apron - 0.045, z_apron, p["plat_granite"], cap_bottom=False, cap_top=True)
    # Continuous yellow tactile guidance path from north apron up the ramp through the 0.90 m accessible gate (`lx = 1.82`)
    st.box((1.82, 33.40, z_apron + 0.004), (0.30, 6.60, 0.008), p["plat_edge"])
    st.beam((1.82, y_ramp_n, z_apron + 0.005), (1.82, y_plat_n, z_plat + 0.005), 0.30, 0.010, p["plat_edge"])
    st.box((1.82, 23.80, z_plat + 0.004), (0.30, 3.20, 0.008), p["plat_edge"])

    # South gentle tapered ramp (`ly = -16.80 -> -21.80 m`, `Z = 0.36 -> 0.18 m`) + sky-blue rectangular frame end-railing (`Q01-F01-F` x/W=0.270..0.334)
    bull_poly = [(-2.32, y_ramp_s0), (2.32, y_ramp_s0), (half_pw, y_plat_s), (-half_pw, y_plat_s)]
    st.prism(bull_poly, z_ground, 0.14, p["brt_plinth_dk"], cap_bottom=False, cap_top=False)
    st.prism(bull_poly, 0.14, 0.18, p["plat_granite"], cap_bottom=False, cap_top=True)
    st.beam((0.0, y_plat_s, z_plat - 0.04), (0.0, y_ramp_s0 + 0.26, 0.18 - 0.04), 4.56, 0.08, p["plat_granite"])
    y_end_r = y_ramp_s0 + 0.15
    _build_brt_guardrail_seg(st, p, -2.20, y_end_r, 0.18, -0.56, y_end_r, 0.18, h=1.08, post_key="brt_col_blue", end_cap_1=True)
    _build_brt_guardrail_seg(st, p, 0.56, y_end_r, 0.18, 2.20, y_end_r, 0.18, h=1.08, post_key="brt_col_blue", end_cap_0=True)
    for sgn_s in (-1.0, 1.0):
        st.box((sgn_s * 1.38, y_end_r - 0.03, 0.18 + 0.56), (1.02, 0.035, 0.58), p["sign_white"])
        st.box((sgn_s * 1.38, y_end_r - 0.04, 0.18 + 0.78), (1.02, 0.02, 0.12), p["sign_blue"])
        _build_brt_guardrail_seg(st, p, sgn_s * 2.20, y_end_r, 0.18, sgn_s * 2.58, y_plat_s, z_plat, h=1.10, post_key="brt_col_blue")
    for bx_s in (-0.36, 0.36):
        st.cylinder((bx_s, y_end_r + 0.12, 0.18), (bx_s, y_end_r + 0.12, 0.18 + 0.86), 0.044, p["brt_stainless"], segments=8)

    # 2. Platform perimeter walls & half-height boarding doors:
    #    - Open-air southern zone (`ly = -16.80 .. -9.20`): blue posts + blue dado + silver-framed glass safety baffles + 1 sliding door (`yc = -13.00`)
    #    - Transition + covered northern zone (`ly = -9.20 .. +19.32/+24.55`): bright sky-blue waist cassettes + 3 sliding doors (`-5.20, +3.75, +12.45`)
    half_gate = 1.60
    open_gate_c = -13.00
    covered_gates = (-5.20, 3.75, 12.45)
    for side in (-1.0, 1.0):
        _build_brt_open_baffle_seg(st, p, side, y_plat_s, open_gate_c - half_gate, z_plat=z_plat)
        _build_brt_half_glass_gate(st, p, side, open_gate_c, bay_len=2.0 * half_gate, z_plat=z_plat)
        _build_brt_open_baffle_seg(st, p, side, open_gate_c + half_gate, -9.20, z_plat=z_plat)
        cur_y = -9.20
        for gc in covered_gates:
            if gc - half_gate > cur_y + 0.20:
                _build_brt_blue_apron_seg(st, p, side, cur_y, gc - half_gate, z_plat=z_plat)
            _build_brt_half_glass_gate(st, p, side, gc, bay_len=2.0 * half_gate, z_plat=z_plat)
            cur_y = gc + half_gate
        end_y = 24.55 if side > 0 else 19.32
        if end_y > cur_y + 0.20:
            _build_brt_blue_apron_seg(st, p, side, cur_y, end_y, z_plat=z_plat)

    # 3. Three pairs of edge-inset sky-blue circular steel columns (`lx = ±2.18 m`, `col_ys = -0.60, 8.10, 16.80`)
    #    protruding to `Z = 5.32 m`, with under-canopy diagonal knee-brace supports, transverse portal I-beams & longitudinal spine!
    roof_w = 5.68
    half_rw = 0.5 * roof_w
    z_eave_bot, z_eave_top = 4.15, 4.30
    z_spine_bot, z_spine_top = 4.24, 4.39
    z_mast_top = 5.32
    for c_idx, cy in enumerate(col_ys):
        st.box((0.0, cy, z_eave_bot - 0.08), (4.36, 0.18, 0.20), p["brt_col_blue"])
        st.box((0.0, cy, z_eave_bot - 0.185), (4.24, 0.22, 0.024), p["brt_steel_dk"])
        for side in (-1.0, 1.0):
            cx = side * 2.18
            # Tapered cantilevered eave outrigger + under-canopy diagonal knee-braces (`雨篷下支撑`, Priority 3!)
            st.beam((cx, cy, z_eave_bot - 0.09), (side * (half_rw - 0.08), cy, z_eave_bot - 0.02), 0.15, 0.13, p["brt_col_blue"])
            st.beam((cx - side * 0.10, cy, z_eave_bot - 0.56), (side * 1.42, cy, z_eave_bot - 0.12), 0.075, 0.085, p["brt_col_blue"])
            st.beam((cx + side * 0.10, cy, z_eave_bot - 0.44), (side * (half_rw - 0.14), cy, z_eave_bot - 0.04), 0.065, 0.075, p["brt_col_blue"])
            if cy > y_canopy_s + 2.0:
                st.beam((cx, cy, z_eave_bot - 0.48), (cx, cy - 0.62, z_eave_bot - 0.22), 0.055, 0.055, p["brt_col_blue"])
            if cy < y_canopy_n - 2.0:
                st.beam((cx, cy, z_eave_bot - 0.48), (cx, cy + 0.62, z_eave_bot - 0.22), 0.055, 0.055, p["brt_col_blue"])
            st.cylinder((cx, cy, z_plat), (cx, cy, z_plat + 0.045), 0.205, p["brt_steel_dk"], segments=12)
            st.cylinder((cx, cy, z_plat + 0.045), (cx, cy, z_plat + 0.11), 0.172, p["brt_steel_dk"], segments=12)
            st.cylinder((cx, cy, z_plat + 0.11), (cx, cy, z_mast_top), 0.145, p["brt_col_blue"], segments=14)
            st.cylinder((cx, cy, z_eave_bot - 0.21), (cx, cy, z_eave_bot - 0.15), 0.165, p["brt_steel_dk"], segments=12)
            st.cylinder((cx, cy, z_eave_top - 0.02), (cx, cy, z_eave_top + 0.07), 0.172, p["brt_steel_dk"], segments=12)
            st.cylinder((cx, cy, z_mast_top - 0.18), (cx, cy, z_mast_top - 0.11), 0.160, p["brt_stainless"], segments=12)
            st.cylinder((cx, cy, z_mast_top), (cx, cy, z_mast_top + 0.05), 0.164, p["brt_stainless"], segments=14)
            z_lug = z_mast_top - 0.145
            st.box((cx + side * 0.14, cy, z_lug), (0.10, 0.024, 0.09), p["brt_stainless"])
            st.box((cx - side * 0.14, cy, z_lug), (0.10, 0.024, 0.09), p["brt_stainless"])
            st.beam((cx + side * 0.15, cy, z_lug), (side * (half_rw - 0.08), cy, z_eave_top + 0.02), 0.028, 0.028, p["brt_stainless"])
            st.beam((cx - side * 0.15, cy, z_lug), (side * 0.70, cy, z_spine_top + 0.01), 0.026, 0.026, p["brt_stainless"])
            if c_idx in (0, 2):
                x_dp = cx - side * 0.185
                st.cylinder((x_dp, cy, z_plat), (x_dp, cy, z_eave_bot - 0.12), 0.032, p["brt_stainless"], segments=8)
                for z_cl in (z_plat + 0.85, z_plat + 2.05, z_plat + 3.20):
                    st.box((cx - side * 0.10, cy, z_cl), (0.18, 0.05, 0.032), p["brt_steel_dk"])

    # 4. Bay-segmented smooth dual-pitch aluminum soffit & roof cassettes (`12 x 1.85 m` over `ly = -3.00 .. +19.20 m`)
    n_roof_bays = 12
    dy_roof = (y_canopy_n - y_canopy_s) / n_roof_bays
    x_soffit_out = half_rw - 0.04
    x_top_out = half_rw - 0.015
    for kb in range(n_roof_bays):
        ya = y_canopy_s + kb * dy_roof
        yb = ya + dy_roof
        ym = 0.5 * (ya + yb)
        st.quad(
            (0.0, ya, z_spine_bot),
            (0.0, yb, z_spine_bot),
            (x_soffit_out, yb, z_eave_bot),
            (x_soffit_out, ya, z_eave_bot),
            p["brt_roof_soffit"],
        )
        st.quad(
            (-x_soffit_out, ya, z_eave_bot),
            (-x_soffit_out, yb, z_eave_bot),
            (0.0, yb, z_spine_bot),
            (0.0, ya, z_spine_bot),
            p["brt_roof_soffit"],
        )
        st.quad(
            (0.0, ya, z_spine_top),
            (x_top_out, ya, z_eave_top),
            (x_top_out, yb, z_eave_top),
            (0.0, yb, z_spine_top),
            p["brt_roof_top"],
        )
        st.quad(
            (-x_top_out, ya, z_eave_top),
            (0.0, ya, z_spine_top),
            (0.0, yb, z_spine_top),
            (-x_top_out, yb, z_eave_top),
            p["brt_roof_top"],
        )
        for side in (-1.0, 1.0):
            st.box((side * (half_rw - 0.032), ym, 0.5 * (z_eave_bot + z_eave_top)), (0.064, dy_roof + 0.004, 0.15), p["brt_roof_fascia"])
            x_rail = side * (half_rw - 0.09)
            st.beam((x_rail, ya, z_eave_top + 0.20), (x_rail, yb, z_eave_top + 0.20), 0.030, 0.028, p["brt_stainless"])
            st.cylinder((x_rail, ya, z_eave_top), (x_rail, ya, z_eave_top + 0.20), 0.014, p["brt_stainless"], segments=6)
            z_lum = z_eave_bot + (1.0 - 1.10 / x_soffit_out) * (z_spine_bot - z_eave_bot) - 0.014
            st.box((side * 1.10, ym, z_lum + 0.006), (0.15, dy_roof - 0.08, 0.016), p["brt_stainless"])
            st.box((side * 1.10, ym, z_lum - 0.002), (0.10, dy_roof - 0.14, 0.012), p["lightbox_white"])
            if ya >= col_ys[0] - 0.2 and yb <= col_ys[-1] + 0.2:
                st.box((side * 2.18, ym, z_eave_bot - 0.25), (0.048, dy_roof, 0.048), p["brt_trim_gold"])
        # Longitudinal central under-canopy spine girder (`雨篷下纵向主脊梁`)
        st.box((0.0, ym, z_spine_bot - 0.055), (0.14, dy_roof, 0.10), p["brt_col_blue"])
        if kb > 0 and all(abs(ya - cy) > 0.25 for cy in col_ys):
            st.beam((0.0, ya, z_spine_bot - 0.005), (x_soffit_out, ya, z_eave_bot - 0.005), 0.035, 0.010, p["brt_soffit_seam"])
            st.beam((-x_soffit_out, ya, z_eave_bot - 0.005), (0.0, ya, z_spine_bot - 0.005), 0.035, 0.010, p["brt_soffit_seam"])
    for y_end in (y_canopy_s, y_canopy_n):
        st.box((0.0, y_end, 0.5 * (z_eave_bot + z_spine_top)), (roof_w, 0.08, 0.18), p["brt_roof_fascia"])

    # 5. Central waiting benches, waste bins & double-sided glazed route boards under the canopy (`3.75` & `12.45`) and south concourse (`-6.20`)
    for gc in (-6.20, 3.75, 12.45):
        st.box((0.0, gc, z_plat + 0.43), (0.68, 2.04, 0.05), p["brt_stainless"])
        st.box((0.0, gc, z_plat + 0.66), (0.06, 1.96, 0.34), p["brt_stainless"])
        for dy_leg in (-0.74, 0.74):
            st.box((0.0, gc + dy_leg, z_plat + 0.22), (0.48, 0.08, 0.38), p["brt_steel_dk"])
        for dy_arm in (-0.98, 0.98):
            st.box((0.0, gc + dy_arm, z_plat + 0.53), (0.56, 0.045, 0.16), p["brt_steel_dk"])
        if gc > 0.0:
            ry_b = gc + 1.68
            st.box((0.0, ry_b, z_plat + 0.56), (0.14, 0.92, 1.12), p["brt_steel_dk"])
            st.box((0.0, ry_b, z_plat + 0.60), (0.155, 0.80, 0.82), p["sign_white"])
            st.box((0.0, ry_b, z_plat + 0.92), (0.162, 0.78, 0.12), p["sign_blue"])
            st.box((0.0, ry_b, z_plat + 0.60), (0.168, 0.82, 0.84), p["brt_glass"])
            st.box((0.0, gc - 1.52, z_plat + 0.38), (0.34, 0.58, 0.76), p["brt_stainless"])
            st.box((0.0, gc - 1.52, z_plat + 0.75), (0.36, 0.60, 0.05), p["brt_steel_dk"])

    # 6. West-offset compact ticket/service booth (`ly = 19.35 .. 24.45 m`, solid unpierced west back wall per evidence rule!)
    bx, by0, blen, bw, btop = -1.32, 19.35, 5.10, 2.24, 3.06
    by1 = by0 + blen
    by_mid = 0.5 * (by0 + by1)
    bx0, bx1 = bx - 0.5 * bw, bx + 0.5 * bw
    z_dado = z_plat + 0.86
    z_win_top = 2.54
    z_frieze_top = 2.92
    st.box((bx, by_mid, z_plat + 0.06), (bw + 0.02, blen + 0.02, 0.12), p["brt_steel_dk"])
    st.box((bx, by_mid, 0.5 * (z_plat + 0.12 + z_dado)), (bw, blen, z_dado - (z_plat + 0.12)), p["brt_booth_clad"])
    st.box((bx + 0.10, by_mid, z_dado + 0.025), (bw - 0.16, blen - 0.16, 0.05), p["brt_stainless"])
    # Continuous solid metallic-clad west exterior wall (`no unproven west back door!`)
    st.box((bx0 + 0.11, by_mid, 0.5 * (z_dado + z_frieze_top)), (0.22, blen, z_frieze_top - z_dado), p["brt_booth_clad"])
    # Interior warm rear partition wall & glowing warm ceiling soffit visible through recessed south/east/north windows
    st.box((bx - 0.38, by_mid, 0.5 * (z_dado + 0.05 + z_frieze_top - 0.08)), (0.20, blen - 0.90, z_frieze_top - z_dado - 0.13), p["brt_booth_interior"])
    st.box((bx + 0.08, by_mid, z_frieze_top - 0.06), (bw - 0.36, blen - 0.36, 0.06), p["brt_booth_ceil"])
    for px_c in (bx0 + 0.11, bx1 - 0.11):
        for py_c in (by0 + 0.11, by1 - 0.11):
            st.box((px_c, py_c, 0.5 * (z_dado + z_frieze_top)), (0.22, 0.22, z_frieze_top - z_dado), p["brt_booth_clad"])
    win_zc = 0.5 * (z_dado + 0.04 + z_win_top)
    win_h = z_win_top - (z_dado + 0.04)
    # South observation/ticket window (`by0 + 0.12`) with recessed transaction shelf & pass-through opening frame (`售票窗开口`)
    st.box((bx + 0.06, by0 + 0.04, z_dado + 0.03), (bw - 0.44, 0.22, 0.045), p["brt_stainless"])
    st.box((bx + 0.05, by0 + 0.13, win_zc), (bw - 0.38, 0.030, win_h), p["brt_glass"])
    st.box((bx + 0.05, by0 + 0.105, z_win_top - 0.34), (bw - 0.38, 0.05, 0.045), p["brt_stainless"])
    st.box((bx + 0.05, by0 + 0.105, z_dado + 0.24), (0.56, 0.055, 0.38), p["brt_stainless"])
    st.box((bx + 0.05, by0 + 0.12, z_dado + 0.11), (0.44, 0.07, 0.12), p["rail_hood_blk"])
    # East concourse ticket window (`bx1 - 0.12`, 3 bays with central recessed ticket transaction window opening & counter!)
    st.box((bx1 - 0.03, by_mid, z_dado + 0.03), (0.24, blen - 0.46, 0.045), p["brt_stainless"])
    st.box((bx1 - 0.13, by_mid, win_zc), (0.030, blen - 0.42, win_h), p["brt_glass"])
    st.box((bx1 - 0.105, by_mid, z_win_top - 0.34), (0.05, blen - 0.42, 0.045), p["brt_stainless"])
    for ym_e in (by0 + 1.72, by0 + 3.38):
        st.box((bx1 - 0.105, ym_e, win_zc), (0.055, 0.048, win_h), p["brt_stainless"])
    st.box((bx1 - 0.10, by_mid, z_dado + 0.23), (0.06, 0.78, 0.36), p["brt_stainless"])
    st.box((bx1 - 0.12, by_mid, z_dado + 0.11), (0.08, 0.62, 0.12), p["rail_hood_blk"])
    # North window (`by1 - 0.12`, visible in `F01-BR-R`)
    st.box((bx + 0.05, by1 - 0.12, win_zc), (bw - 0.38, 0.032, win_h), p["brt_glass"])
    st.box((bx + 0.05, by1 - 0.10, z_win_top - 0.34), (bw - 0.38, 0.05, 0.045), p["brt_stainless"])
    st.box((bx, by_mid, 0.5 * (z_win_top + z_frieze_top)), (bw + 0.02, blen + 0.02, z_frieze_top - z_win_top), p["brt_kiosk_dark"])
    st.box((bx, by_mid, btop - 0.07), (bw + 0.20, blen + 0.20, 0.14), p["res_white"])
    st.box((bx, by_mid, btop - 0.145), (bw + 0.16, blen + 0.16, 0.025), p["brt_steel_dk"])
    # Twin compact rooftop exhaust/HVAC boxes observed in `F01-BR-R` (`x/W = 0.558, y/H = 0.440`) & `S16_axis`
    for vy_off in (by0 + 1.05, by1 - 1.15):
        st.box((bx - 0.26, vy_off, btop + 0.13), (0.48, 0.52, 0.26), p["ac_unit"])
    st.box((bx + 0.26, by0 - 0.08, btop + 0.14), (1.58, 0.08, 0.28), p["brt_steel_dk"])
    st.box((bx + 0.26, by0 - 0.12, btop + 0.14), (1.48, 0.035, 0.20), p["sign_white"])

    # 7. Signature single hollow-header sky-blue portal arch (`ly = 24.80 m, Z = 3.74 m`, leaving `13.4 m` gap to central stair!)
    py0, px_p, ptop = 24.80, 2.54, 3.74
    ph = ptop - z_plat
    for side in (-1.0, 1.0):
        st.box((side * px_p, py0, z_plat + 0.03), (0.30, 0.32, 0.06), p["brt_steel_dk"])
        st.box((side * px_p, py0, z_plat + 0.5 * ph), (0.24, 0.26, ph), p["brt_col_blue"])
    st.box((0.0, py0, ptop - 0.11), (2.0 * px_p + 0.26, 0.26, 0.22), p["brt_col_blue"])
    st.box((0.0, py0, ptop - 0.54), (2.0 * px_p - 0.22, 0.20, 0.15), p["brt_col_blue"])
    for x_web in (-1.52, 0.0, 1.52):
        st.box((x_web, py0, ptop - 0.34), (0.14, 0.16, 0.26), p["brt_col_blue"])

    # 8. Fare-gate turnstile array (2 standard 0.52 m lanes + 1 wide 0.90 m accessible wheelchair gate at `lx = 1.82`)
    gate_peds = (-0.04, 0.64, 1.32, 2.38)
    yg = py0 - 0.22
    for gp_x in gate_peds:
        st.box((gp_x, yg, z_plat + 0.48), (0.17, 1.28, 0.96), p["brt_stainless"])
        st.box((gp_x, yg, z_plat + 0.97), (0.18, 1.24, 0.04), p["rail_hood_blk"])
        st.box((gp_x, yg + 0.54, z_plat + 0.995), (0.12, 0.16, 0.015), p["led_amber"])
        st.box((gp_x, yg + 0.645, z_plat + 0.72), (0.11, 0.016, 0.11), p["brt_led_green"])
    for xa_l, xb_l, flap_w in ((-0.04, 0.64, 0.21), (0.64, 1.32, 0.21), (1.32, 2.38, 0.38)):
        st.box((xa_l + 0.09 + 0.5 * flap_w, yg, z_plat + 0.50), (flap_w, 0.026, 0.64), p["brt_flap_red"])
        st.box((xb_l - 0.09 - 0.5 * flap_w, yg, z_plat + 0.50), (flap_w, 0.026, 0.64), p["brt_flap_red"])
    # Accessible wheelchair passage blue symbol badges on the wide `0.90 m` gate pedestals & north ramp post (`无障碍通道`)
    for wx_b in (1.32, 2.38):
        st.box((wx_b, yg + 0.648, z_plat + 0.48), (0.13, 0.016, 0.15), p["sign_blue"])
        st.box((wx_b, yg + 0.658, z_plat + 0.48), (0.075, 0.008, 0.085), p["sign_white"])

    # 9. Waist-high blue-framed pedestrian guide railings + framed glass/white infill panels along `13.4 m` open north throat (`F01-BR-R`)
    _build_brt_guardrail_seg(st, p, -px_p, py0 + 0.16, z_plat, -px_p, y_ramp_n, z_apron, post_key="brt_col_blue")
    _build_brt_guardrail_seg(st, p, -px_p, y_ramp_n, z_apron, -px_p, 34.40, z_apron, post_key="brt_col_blue")
    _build_brt_guardrail_seg(st, p, -px_p, 34.40, z_apron, -1.50, y_throat_n, z_apron, post_key="brt_col_blue", end_cap_1=True)
    _build_brt_guardrail_seg(st, p, px_p, py0 + 0.16, z_plat, px_p, y_ramp_n, z_apron, post_key="brt_col_blue")
    _build_brt_guardrail_seg(st, p, px_p, y_ramp_n, z_apron, px_p, 33.90, z_apron, post_key="brt_col_blue", end_cap_1=True)
    # Framed glass & white signboard infill cassettes inside the north throat railings (`F01-BR-R` x/W=0.595..0.665)
    for side_g in (-1.0, 1.0):
        st.box((side_g * px_p, 31.05, z_apron + 0.52), (0.028, 1.65, 0.58), p["sign_white"])
        st.box((side_g * px_p, 32.85, z_apron + 0.52), (0.024, 1.45, 0.58), p["brt_glass"])
    st.box((px_p + 0.03, y_ramp_n + 0.15, z_apron + 0.62), (0.03, 0.34, 0.34), p["sign_blue"])
    st.box((px_p + 0.045, y_ramp_n + 0.15, z_apron + 0.62), (0.015, 0.20, 0.20), p["sign_white"])


def _catenary_corridor_cx(wy: float) -> float:
    """True centerline of the 20.17 m central BRT corridor (`0.5 * (wm_inner + em_inner)`)."""
    return 0.5 * (interp_cx(CX_WEST_MAIN, wy) + interp_cx(CX_EAST_MAIN, wy))


def _build_trolleybus_catenary(root, p):
    # Outside `[-10655, -10498]`, emit bit-for-bit identical BJ13 geometry (zero diff on `F06`, `F01-TL`, `Route_01`, `F02`);
    # inside the station zone `[-10655, -10498]`, confine masts & cross-arms strictly inside the central BRT corridor
    # (`S16_axis` north-throat mast & `F01-BR-F` south-of-island mast, eliminating the `+6.8 m` East Main overhang).
    mast_ys = (
        -10968.0, -10922.0, -10876.0, -10830.0, -10784.0, -10738.0, -10692.0,
        -10644.0, -10599.8, -10574.5, -10545.8, -10496.5, -10468.0, -10425.0,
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
        if abs(wy - (-10574.5)) < 1.0:
            cx_world = interp_cx(CX_WEST_MAIN, wy) + 6.15
            arm_l, arm_r = -0.45, 11.40
            z_arm, z_wire = 5.96, 5.52
            tr_offsets = ((c_corr + 4.35) - cx_world, (c_corr - 4.25) - cx_world)
        elif abs(wy - (-10545.8)) < 1.0:
            cx_world = -5175.4 - (-10545.8 - (-10577.0)) * math.sin(0.0385) - 1.58
            arm_l, arm_r = -4.20, 7.20
            z_arm, z_wire = 5.64, 5.16
            tr_offsets = ((c_corr + 4.35) - cx_world, (c_corr - 4.25) - cx_world)
        elif abs(wy - (-10496.5)) < 1.0:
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
        is_north_throat = abs(wy - (-10545.8)) < 1.0
        is_brg_north = abs(wy - (-10496.5)) < 1.0
        z_pole_top = 7.85 if is_north_throat else (6.55 if is_brg_north else (z_arm + 1.25))
        root.box((mx, my, 0.065), (0.48, 0.48, 0.25), p["res_plinth"])
        root.box((mx, my, 0.21), (0.34, 0.34, 0.05), p["cat_steel"])
        root.cylinder((mx, my, 0.20), (mx, my, z_pole_top), 0.135, p["cat_steel"], segments=10, r2=0.085)
        root.beam((mx + arm_l, my, z_arm), (mx + arm_r, my, z_arm), 0.075, 0.09, p["cat_steel"])
        if arm_r > 1.2 and not is_brg_north:
            brace_z = (z_arm + 0.62) if is_north_throat else (z_arm + 0.90)
            brace_x = (mx + min(3.2, arm_r - 0.7)) if is_north_throat else (mx + arm_r - 0.7)
            root.beam((mx, my, brace_z), (brace_x, my, z_arm + 0.03), 0.032, 0.032, p["cat_steel"])
        if arm_l < -1.2 and not is_brg_north:
            brace_z = (z_arm + 0.62) if is_north_throat else (z_arm + 0.90)
            brace_x = (mx + max(-2.8, arm_l + 0.7)) if is_north_throat else (mx + arm_l + 0.7)
            root.beam((mx, my, brace_z), (brace_x, my, z_arm + 0.03), 0.032, 0.032, p["cat_steel"])
        for tr_dx in tr_offsets:
            root.beam((mx + tr_dx - 0.45, my, z_wire + 0.16), (mx + tr_dx + 0.45, my, z_wire + 0.16), 0.032, 0.032, p["cat_insul"])
            root.cylinder((mx + tr_dx, my, z_wire + 0.16), (mx + tr_dx, my, z_arm), 0.020, p["cat_steel"], segments=6)
            for pair_dx in (-0.30, 0.30):
                root.cylinder((mx + tr_dx + pair_dx, my, z_wire), (mx + tr_dx + pair_dx, my, z_wire + 0.17), 0.028, p["cat_insul"], segments=6)

    for wy_ub in (-10522.7, -10519.3):
        c_corr = _catenary_corridor_cx(wy_ub)
        mx_u, my_u = w2l(c_corr, wy_ub)
        for tr_dx in (4.35, -4.25):
            root.box((mx_u + tr_dx, my_u, 5.14), (1.05, 0.18, 0.16), p["cat_steel"])
            for pair_dx in (-0.30, 0.30):
                root.cylinder((mx_u + tr_dx + pair_dx, my_u, 4.90), (mx_u + tr_dx + pair_dx, my_u, 5.10), 0.032, p["cat_insul"], segments=6)

    wire_profile = [
        (-10995.0, 5.56), (-10876.0, 5.56), (-10738.0, 5.56),
        (-10644.0, 5.56), (-10622.0, 5.56), (-10599.8, 5.56), (-10574.5, 5.52),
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
    wx_west = ws_outer_brg - 3.35
    wx_east = es_outer_brg + 3.45
    sx0, sx1 = -5178.30, -5175.40
    stair_open_x0, stair_open_x1 = sx0 + 0.14, sx1 - 0.14

    _box_w(root, wx_west, wx_east, wy_brg - 1.85, wy_brg + 1.85, 5.22, 5.84, p["brg_conc"])
    _box_w(root, wx_west, wx_east, wy_brg - 1.65, wy_brg + 1.65, 5.18, 5.23, p["brg_conc_dk"])
    # South concrete parapet leaves a true 2.62 m pedestrian entry mouth (`stair_open_x0 .. stair_open_x1`) onto the central stair!
    _box_w(root, wx_west, stair_open_x0, wy_brg - 1.92, wy_brg - 1.74, 5.84, 6.24, p["brg_conc"])
    _box_w(root, stair_open_x1, wx_east, wy_brg - 1.92, wy_brg - 1.74, 5.84, 6.24, p["brg_conc"])
    _box_w(root, wx_west, wx_east, wy_brg + 1.74, wy_brg + 1.92, 5.84, 6.24, p["brg_conc"])

    x0_l, y_s = w2l(wx_west, wy_brg - 1.83)
    x1_l, _ = w2l(wx_east, wy_brg - 1.83)
    xs_open0, _ = w2l(stair_open_x0, wy_brg - 1.83)
    xs_open1, _ = w2l(stair_open_x1, wy_brg - 1.83)
    _, y_n = w2l(wx_west, wy_brg + 1.83)
    for xa_r, xb_r in ((x0_l, xs_open0), (xs_open1, x1_l)):
        root.beam((xa_r, y_s, 6.95), (xb_r, y_s, 6.95), 0.06, 0.06, p["brg_rail"])
        root.beam((xa_r, y_s, 6.56), (xb_r, y_s, 6.56), 0.04, 0.04, p["brg_rail"])
        n_p = max(2, int(round((xb_r - xa_r) / 2.25)))
        for kp in range(n_p + 1):
            xp = xa_r + (kp / n_p) * (xb_r - xa_r)
            root.cylinder((xp, y_s, 6.22), (xp, y_s, 6.95), 0.025, p["brg_rail"], segments=6)
    root.beam((x0_l, y_n, 6.95), (x1_l, y_n, 6.95), 0.06, 0.06, p["brg_rail"])
    root.beam((x0_l, y_n, 6.56), (x1_l, y_n, 6.56), 0.04, 0.04, p["brg_rail"])
    for kp in range(28):
        xp = x0_l + kp * ((x1_l - x0_l) / 27.0)
        root.cylinder((xp, y_n, 6.22), (xp, y_n, 6.95), 0.025, p["brg_rail"], segments=6)

    # All 5 bridge piers aligned strictly onto sidewalks & dividers (`Q01-F01-R` verified: zero West Main / West Service lane intrusion!)
    for wx_pier in (ws_outer_brg - 2.15, west_div_cx(wy_brg), -5176.85, east_div_cx(wy_brg), es_outer_brg + 2.25):
        px, py = w2l(wx_pier, wy_brg)
        root.cylinder((px, py, -0.05), (px, py, 5.20), 0.44, p["brg_conc"], segments=14)
        root.box((px, py, 5.02), (1.20, 3.15, 0.40), p["brg_conc_dk"])

    # Bridge-north under-deck dark-grey rectangular management kiosk + sky-blue vertical-picket perimeter fence (`Q01-F01-R` x/W=0.282..0.338)
    kx0, kx1, ky0, ky1 = -5181.20, -5178.75, wy_brg - 0.85, wy_brg + 2.25
    _box_w(root, kx0 - 0.08, kx1 + 0.08, ky0 - 0.08, ky1 + 0.08, -0.05, 0.16, p["brg_conc"])
    _box_w(root, kx0, kx1, ky0, ky1, 0.16, 2.66, p["brt_kiosk_dark"])
    _box_w(root, kx0 - 0.12, kx1 + 0.12, ky0 - 0.12, ky1 + 0.12, 2.66, 2.78, p["brt_steel_dk"])
    # White-framed vertical window on east wall (`Q01-F01-R` x/W=0.324) & flush north service panel
    _box_w(root, kx1 - 0.02, kx1 + 0.04, ky0 + 1.10, ky0 + 1.95, 1.16, 2.12, p["sign_white"])
    _box_w(root, kx1 - 0.01, kx1 + 0.05, ky0 + 1.20, ky0 + 1.85, 1.25, 2.03, p["res_glass"])
    _box_w(root, kx0 + 0.72, kx0 + 1.56, ky1 - 0.02, ky1 + 0.03, 0.22, 2.24, p["brt_steel_dk"])
    # Sky-blue vertical-picket steel enclosure fence around bridge-north management kiosk
    fx0, fx1, fy0, fy1 = kx0 - 0.55, sx1 - 0.15, wy_brg - 1.35, ky1 + 0.65
    for fxa, fya, fxb, fyb in ((fx0, fy1, fx1, fy1), (fx0, fy0, fx0, fy1), (fx1, fy0, fx1, fy1)):
        p0x, p0y = w2l(fxa, fya)
        p1x, p1y = w2l(fxb, fyb)
        root.beam((p0x, p0y, 1.28), (p1x, p1y, 1.28), 0.05, 0.05, p["brt_col_blue"])
        root.beam((p0x, p0y, 0.22), (p1x, p1y, 0.22), 0.04, 0.04, p["brt_col_blue"])
        seg_d = math.hypot(p1x - p0x, p1y - p0y)
        n_fp = max(2, int(round(seg_d / 0.24)))
        for k_f in range(n_fp + 1):
            uf = k_f / n_fp
            xf, yf = p0x + uf * (p1x - p0x), p0y + uf * (p1y - p0y)
            root.cylinder((xf, yf, 0.14 if k_f % 5 == 0 else 0.22), (xf, yf, 1.30), 0.022 if k_f % 5 == 0 else 0.013, p["brt_col_blue"], segments=6)

    # Coaxial grey solid-spandrel-wall central median staircase (`sy_top = -10522.8 -> sy_bot = -10538.8`, low mid-landing jog at `-10533.6` per `F01-BR-R`)
    sy_top, sy_mid, sy_bot = -10522.8, -10533.6, -10538.8
    z_g = -0.05
    _box_w(root, sx0 - 0.05, sx1 + 0.05, sy_bot - 0.04, sy_top + 0.16, z_g, 0.24, p["brg_conc"])
    _box_w(root, sx0, sx1, sy_bot, sy_bot + 0.26, z_g, 0.94, p["brg_spandrel_grey"])
    _box_w(root, sx0, sx1, sy_mid - 0.95, sy_mid + 0.95, z_g, 1.98, p["brg_spandrel_grey"])
    _box_w(root, sx0, sx1, sy_mid + 0.95, sy_top + 0.15, z_g, 2.98, p["brg_spandrel_grey"])
    for x_side, normal_out in ((sx0, -1.0), (sx1, 1.0)):
        xl, yl0 = w2l(x_side, sy_bot)
        _, yl1 = w2l(x_side, sy_mid - 0.95)
        _, yl2 = w2l(x_side, sy_mid + 0.95)
        _, yl3 = w2l(x_side, sy_top)
        if normal_out > 0:
            root.quad((xl, yl0, z_g), (xl, yl1, z_g), (xl, yl1, 2.38), (xl, yl0, 0.94), p["brg_spandrel_grey"])
            root.quad((xl, yl1, z_g), (xl, yl2, z_g), (xl, yl2, 2.38), (xl, yl1, 2.38), p["brg_spandrel_grey"])
            root.quad((xl, yl2, z_g), (xl, yl3, z_g), (xl, yl3, 6.24), (xl, yl2, 2.38), p["brg_spandrel_grey"])
        else:
            root.quad((xl, yl1, z_g), (xl, yl0, z_g), (xl, yl0, 0.94), (xl, yl1, 2.38), p["brg_spandrel_grey"])
            root.quad((xl, yl2, z_g), (xl, yl1, z_g), (xl, yl1, 2.38), (xl, yl2, 2.38), p["brg_spandrel_grey"])
            root.quad((xl, yl3, z_g), (xl, yl2, z_g), (xl, yl2, 2.38), (xl, yl3, 6.24), p["brg_spandrel_grey"])
        # Two-pane white-framed casement maintenance window on upper spandrel wall (`F01-BR-R` x/W=0.865..0.910)
        wy_win, z_win = -10526.8, 2.42
        wx_wf = x_side + normal_out * 0.03
        _box_w(root, wx_wf - 0.035, wx_wf + 0.035, wy_win - 0.50, wy_win + 0.50, z_win - 0.50, z_win + 0.50, p["sign_white"])
        _box_w(root, wx_wf - 0.045, wx_wf + 0.045, wy_win - 0.39, wy_win + 0.39, z_win - 0.39, z_win + 0.39, p["res_glass"])
        _box_w(root, wx_wf - 0.052, wx_wf + 0.052, wy_win - 0.035, wy_win + 0.035, z_win - 0.42, z_win + 0.42, p["sign_white"])
        _box_w(root, wx_wf - 0.06, wx_wf + 0.06, wy_win - 0.54, wy_win + 0.54, z_win - 0.53, z_win - 0.47, p["res_white"])
    # Small wall-mounted light-grey electrical cabinet under east mid-landing jog (`F01-BR-R` x/W=0.742, y/H=0.520)
    _box_w(root, sx1, sx1 + 0.14, sy_mid - 0.45, sy_mid + 0.35, 1.05, 1.62, p["ac_unit"])
    _box_w(root, sx1 + 0.02, sx1 + 0.15, sy_mid - 0.47, sy_mid + 0.37, 1.60, 1.65, p["brt_steel_dk"])

    _box_w(root, sx0, sx1, sy_top - 0.16, sy_top + 0.12, z_g, 5.84, p["brg_spandrel_grey"])
    for flight_y0, flight_y1, fz0, fz1, cz0, cz1, n_st in (
        (sy_bot, sy_mid - 0.95, 0.22, 1.74, 0.94, 2.38, 7),
        (sy_mid + 0.95, sy_top, 1.74, 5.84, 2.38, 6.24, 15),
    ):
        for si in range(n_st):
            t0, t1 = si / n_st, (si + 1) / n_st
            ya = flight_y0 + t0 * (flight_y1 - flight_y0)
            yb = flight_y0 + t1 * (flight_y1 - flight_y0)
            za = fz0 + t0 * (fz1 - fz0)
            zb = fz0 + t1 * (fz1 - fz0)
            _box_w(root, sx0 + 0.18, sx1 - 0.18, ya, yb + 0.05, za - 0.18, zb, p["brg_conc"])
        for x_cheek in (sx0 + 0.07, sx1 - 0.07):
            cx_l, cy0_l = w2l(x_cheek, flight_y0)
            _, cy1_l = w2l(x_cheek, flight_y1)
            root.beam((cx_l, cy0_l, cz0 + 0.02), (cx_l, cy1_l, cz1 + 0.02), 0.26, 0.14, p["res_white"])
            root.beam((cx_l, cy0_l, cz0 + 0.72), (cx_l, cy1_l, cz1 + 0.71), 0.055, 0.055, p["brg_rail"])
            root.beam((cx_l, cy0_l, cz0 + 0.38), (cx_l, cy1_l, cz1 + 0.37), 0.036, 0.036, p["brg_rail"])
            n_posts = max(3, int(round(abs(cy1_l - cy0_l) / 1.65)))
            for kp_s in range(n_posts + 1):
                u = kp_s / n_posts
                py_s = cy0_l + u * (cy1_l - cy0_l)
                pz_c = cz0 + u * (cz1 - cz0)
                root.cylinder((cx_l, py_s, pz_c + 0.06), (cx_l, py_s, pz_c + 0.72), 0.022, p["brg_rail"], segments=6)
    for x_cheek in (sx0 + 0.07, sx1 - 0.07):
        _box_w(root, x_cheek - 0.13, x_cheek + 0.13, sy_mid - 0.98, sy_mid + 0.98, 2.34, 2.48, p["res_white"])
        cx_l, cy_m0 = w2l(x_cheek, sy_mid - 0.95)
        _, cy_m1 = w2l(x_cheek, sy_mid + 0.95)
        root.beam((cx_l, cy_m0, 3.09), (cx_l, cy_m1, 3.09), 0.055, 0.055, p["brg_rail"])
        root.beam((cx_l, cy_m0, 2.75), (cx_l, cy_m1, 2.75), 0.036, 0.036, p["brg_rail"])

    # East sidewalk sloped concrete overpass ramp (`wy = -10522.8 -> -10563.0`, grounded intermediate piers + end landing)
    rx_w_top = es_outer_brg + 2.25
    rx_w_bot = interp_cx(CX_EAST_SERVICE, -10563.0) + 0.5 * W_EAST_SERVICE + 2.45
    rx0_l, ry_bot = w2l(rx_w_bot, -10563.0)
    rx1_l, ry_top = w2l(rx_w_top, -10522.8)
    _box_w(root, rx_w_bot - 1.12, rx_w_bot + 1.12, -10564.4, -10562.6, -0.05, 0.45, p["brg_conc"])
    root.beam((rx0_l, ry_bot, 0.45), (rx1_l, ry_top, 5.58), 2.20, 0.56, p["brg_conc"])
    for side_r in (-1.02, 1.02):
        root.beam((rx0_l + side_r, ry_bot, 1.18), (rx1_l + side_r, ry_top, 6.32), 0.06, 0.06, p["brg_rail"])
    for ky_p in (-10550.0, -10536.5):
        u_p = (-10563.0 - ky_p) / (-10563.0 - (-10522.8))
        rpx = rx0_l + u_p * (rx1_l - rx0_l)
        _, rpy = w2l(0.0, ky_p)
        rz_top = 0.45 + u_p * 5.13
        root.cylinder((rpx, rpy, -0.05), (rpx, rpy, max(0.6, rz_top - 0.25)), 0.28, p["brg_conc"], segments=10)

    # West sidewalk sloped concrete overpass ramp (`Q01-F01-R` right background: concrete grey on West sidewalk, zero West Service intrusion!)
    wx_r_top = ws_outer_brg - 2.15
    wx_r_bot = interp_cx(CX_WEST_SERVICE, -10558.0) - 0.5 * W_WEST_SERVICE - 2.25
    wx0_l, wy_st0 = w2l(wx_r_bot, -10558.0)
    wx1_l, wy_st1 = w2l(wx_r_top, -10522.8)
    _box_w(root, wx_r_bot - 1.12, wx_r_bot + 1.12, -10559.4, -10557.6, -0.05, 0.42, p["brg_conc"])
    root.beam((wx0_l, wy_st0, 0.42), (wx1_l, wy_st1, 5.58), 2.20, 0.58, p["brg_conc"])
    for side_w in (-1.02, 1.02):
        root.beam((wx0_l + side_w, wy_st0, 1.16), (wx1_l + side_w, wy_st1, 6.32), 0.06, 0.06, p["brg_rail"])
        root.beam((wx0_l + side_w, wy_st0, 0.82), (wx1_l + side_w, wy_st1, 5.98), 0.04, 0.04, p["brg_rail"])
    for ky_pw in (-10547.0, -10535.0):
        u_pw = (-10558.0 - ky_pw) / (-10558.0 - (-10522.8))
        wpx = wx0_l + u_pw * (wx1_l - wx0_l)
        _, wpy = w2l(0.0, ky_pw)
        wz_top = 0.42 + u_pw * 5.16
        root.cylinder((wpx, wpy, -0.05), (wpx, wpy, max(0.6, wz_top - 0.25)), 0.28, p["brg_conc"], segments=10)

    # Pre-bridge static West Main cantilevered traffic-signal & lane-allocation gantry (`Q01-F01-R` y/H=0.28 above bridge, wy=-10502.0)
    wy_sig = -10502.0
    sx_g, sy_g = w2l(west_div_cx(wy_sig), wy_sig)
    root.box((sx_g, sy_g, 0.06), (0.46, 0.46, 0.24), p["res_plinth"])
    root.cylinder((sx_g, sy_g, 0.16), (sx_g, sy_g, 6.42), 0.15, p["brg_rail"], segments=10, r2=0.12)
    root.beam((sx_g, sy_g, 5.95), (sx_g + 10.70, sy_g, 5.95), 0.12, 0.13, p["brg_rail"])
    root.beam((sx_g, sy_g, 6.32), (sx_g + 3.40, sy_g, 5.97), 0.045, 0.045, p["brg_rail"])
    # Slim CCTV camera pole on `west_div_cx(-10516.8)` right before the West bridge pier (`Q01-F01-R` x/W=0.818)
    cx_cam, cy_cam = w2l(west_div_cx(-10516.8), -10516.8)
    root.cylinder((cx_cam, cy_cam, 0.12), (cx_cam, cy_cam, 5.58), 0.065, p["brg_rail"], segments=8)
    root.beam((cx_cam, cy_cam, 5.50), (cx_cam + 0.52, cy_cam + 0.22, 5.46), 0.04, 0.04, p["brg_rail"])
    root.box((cx_cam + 0.52, cy_cam + 0.25, 5.42), (0.14, 0.22, 0.12), p["ac_unit"])
    # Lower post-mounted bicycle/pedestrian vertical 3-aspect signal head + small blue plate (`Q01-F01-R` right edge)
    root.box((sx_g + 0.08, sy_g + 0.13, 3.25), (0.28, 0.15, 0.88), p["rail_hood_blk"])
    root.box((sx_g + 0.08, sy_g + 0.11, 4.02), (0.38, 0.04, 0.44), p["sign_blue"])
    # Two outer blue non-motorized / right-turn lane-allocation sign plates (`wx_post + 1.42, + 2.40`)
    for dx_pl in (1.42, 2.40):
        root.box((sx_g + dx_pl, sy_g + 0.10, 5.95), (0.78, 0.06, 1.18), p["sign_blue"])
        root.box((sx_g + dx_pl, sy_g + 0.135, 5.95), (0.70, 0.015, 1.10), p["sign_white"])
        root.box((sx_g + dx_pl, sy_g + 0.145, 6.07), (0.62, 0.015, 0.76), p["sign_blue"])
        root.box((sx_g + dx_pl, sy_g + 0.145, 5.53), (0.62, 0.015, 0.24), p["sign_blue"])
    # Three 3-aspect vertical static traffic signal heads with sun-visor hoods (`黑壳三灯组`, `wx_post + 4.35, + 7.35, + 10.30`)
    for dx_sh, top_mat, bot_mat in (
        (4.35, p["rail_hood_blk"], p["brt_led_green"]),
        (7.35, p["rail_hood_blk"], p["brt_led_green"]),
        (10.30, p["sign_red"], p["rail_hood_blk"]),
    ):
        root.box((sx_g + dx_sh, sy_g + 0.11, 5.95), (0.35, 0.16, 1.04), p["rail_hood_blk"])
        for dz_l, l_mat in ((0.32, top_mat), (0.0, p["rail_hood_blk"]), (-0.32, bot_mat)):
            root.cylinder((sx_g + dx_sh, sy_g + 0.16, 5.95 + dz_l), (sx_g + dx_sh, sy_g + 0.28, 5.95 + dz_l), 0.125, p["rail_hood_blk"], segments=10)
            root.cylinder((sx_g + dx_sh, sy_g + 0.18, 5.95 + dz_l), (sx_g + dx_sh, sy_g + 0.24, 5.95 + dz_l), 0.102, l_mat, segments=10)
    # Circular blue Motor-Vehicle Lane disc (`蓝底机动车圆牌`, `wx_post + 6.32`)
    root.cylinder((sx_g + 6.32, sy_g + 0.08, 5.95), (sx_g + 6.32, sy_g + 0.14, 5.95), 0.42, p["sign_blue"], segments=16)
    root.box((sx_g + 6.32, sy_g + 0.15, 5.91), (0.42, 0.015, 0.18), p["sign_white"])
    root.box((sx_g + 6.32, sy_g + 0.15, 6.04), (0.28, 0.015, 0.12), p["sign_white"])
    # Readable `↑ 南苑路` blue street-name sign hung tightly below cantilever arm (`Q01-F01-R` x/W=0.495..0.572, bottom Z=5.20m >= 5.18m soffit)
    for dx_h in (8.25, 9.25):
        root.cylinder((sx_g + dx_h, sy_g + 0.08, 5.74), (sx_g + dx_h, sy_g + 0.08, 5.95), 0.018, p["brg_rail"], segments=6)
    root.box((sx_g + 8.75, sy_g + 0.10, 5.48), (1.58, 0.06, 0.56), p["sign_blue"])
    root.text_3d("↑ 南苑路", (sx_g + 8.75, sy_g + 0.145, 5.50), 0.22, p["sign_white"], local_yaw=math.pi, max_width=1.42, bold=True, depth=0.02)

    # Unified bridge-north West-BRT `快速公交 ↓` overhead sign mounted on the `-10496.5` BRT median mast (`Q01-F01-R` top-left!)
    wy_brt_g = -10496.5
    bg_x, bg_y = w2l(_catenary_corridor_cx(wy_brt_g), wy_brt_g)
    root.beam((bg_x, bg_y, 5.44), (bg_x - 5.50, bg_y, 5.44), 0.065, 0.065, p["cat_steel"])
    root.box((bg_x - 4.75, bg_y + 0.08, 5.65), (1.28, 0.06, 1.24), p["sign_blue"])
    root.text_3d("快速公交", (bg_x - 4.75, bg_y + 0.125, 6.00), 0.18, p["sign_white"], local_yaw=math.pi, max_width=1.10, bold=True, depth=0.02)
    root.box((bg_x - 4.75, bg_y + 0.125, 5.65), (0.76, 0.02, 0.28), p["sign_white"])
    root.text_3d("↓", (bg_x - 4.75, bg_y + 0.125, 5.27), 0.22, p["sign_white"], local_yaw=math.pi, max_width=0.40, bold=True, depth=0.02)

    # Red-white striped warning bollard + `快速公交专用车道` sign on the BRT side of the West guardrail north start (`wy = -10492.5`, zero West Main overhang!)
    wy_nose_n = -10492.5
    nx_b, ny_b = w2l(interp_cx(CX_WEST_MAIN, wy_nose_n) + 5.64, wy_nose_n)
    for bi_n in range(6):
        za_n = 0.04 + bi_n * 0.15
        root.cylinder((nx_b, ny_b, za_n), (nx_b, ny_b, za_n + 0.15), 0.078, p["sign_red"] if bi_n % 2 == 0 else p["sign_white"], segments=10)
    sx_bs = nx_b + 0.24
    root.cylinder((sx_bs, ny_b - 0.18, 0.04), (sx_bs, ny_b - 0.18, 2.58), 0.038, p["brg_rail"], segments=8)
    root.box((sx_bs, ny_b - 0.14, 2.16), (0.60, 0.05, 0.88), p["sign_blue"])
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
