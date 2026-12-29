"""BJ12 F03 `fengke` landmarks — Articulated Nord / China Railway northern podium facades (`F03-ZD-F`), Hanwei `4` pylon & 3 shops.

Key BJ12 Revisions (`docs/parallel/BJ12-work.md`, `BD_008 F03-ZD-F/R` & `BJ11_F03_01`):
  1. Articulates the previously blank `12.5–21.5 m` East-side podium walls at `Y = -9432.5 .. -9356.0` (seen directly on
     the right of `BJ11_F03_01` and in `BD_008 F03-ZD-F`) into authentic vertical-pilaster cream-stone & dark-glass
     office/commercial facades (`北京诺德中心 / 中国中铁建工集团`), with `"中国中铁建工集团"` rooftop red corporate signage
     on the NE monument HQ block (`Y = -9328 .. -9274`).
  2. Preserves all 3 clear `storefront_display` bays (`shop_base = 1`, `blocked = 0`), Hanwei International Zone 3/4
     curtain-wall cubes, crimson-red `4` pylon, and Waihuan West Rd street wall.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, interp_wh_y, w2l


def _palette(ir):
    return {
        "fin_stone": ir.mat("FK_L_FinLightStone", "#cfccc4", kind="stone", rough=0.55),
        "fin_trim": ir.mat("FK_L_FinDarkTrim", "#383e46", kind="metal", rough=0.38, metal=0.46),
        "office_glass_dk": ir.mat("FK_L_OfficeDarkGlass", "#202d39", kind="facade_glass", rough=0.07),
        "corner_glass": ir.mat("FK_L_CornerCurtainGlass", "#334b5e", kind="facade_glass", rough=0.05, metal=0.26),
        "cube_glass_ice": ir.mat("FK_L_IceSilverGlass", "#6b7e8d", kind="facade_glass", rough=0.05, metal=0.34),
        "cube_glass_char": ir.mat("FK_L_CharcoalGlass", "#1d2833", kind="facade_glass", rough=0.06, metal=0.28),
        "spandrel_dk": ir.mat("FK_L_SpandrelShadow", "#182028", kind="metal", rough=0.34, metal=0.42),
        "ribbon_alum": ir.mat("FK_L_RibbonAlum", "#c9cfd5", kind="metal", rough=0.30, metal=0.58),
        "cube_mullion": ir.mat("FK_L_SilverMullion", "#aeb5bc", kind="metal", rough=0.32, metal=0.62),
        "hq_beige": ir.mat("FK_L_HqCreamStone", "#d4cbbe", kind="stone", rough=0.65),
        "hq_beige_dk": ir.mat("FK_L_HqWarmShadow", "#978e81", kind="stone", rough=0.72),
        "hq_terracotta": ir.mat("FK_L_HqWarmTerra", "#b59681", kind="stone", rough=0.68),
        "abp_brick": ir.mat("FK_L_AbpRedBrick", "#8b473a", kind="stone", rough=0.72),
        "abp_stone": ir.mat("FK_L_AbpWarmStone", "#cbbda9", kind="stone", rough=0.66),
        "abp_frame": ir.mat("FK_L_AbpDarkMullion", "#2e333a", kind="metal", rough=0.42, metal=0.42),
        "hanwei_red": ir.mat("FK_L_HanweiPylonRed", "#ba2822", kind="paint", rough=0.36),
        "wanda_red": ir.mat("FK_L_WandaSignRed", "#b8242a", kind="paint", rough=0.38),
        "gate_wood": ir.mat("FK_L_GateBronzeWood", "#6e4b36", kind="plain", rough=0.64),
        "gate_yel": ir.mat("FK_L_BarrierYellow", "#e2ad28", kind="paint", rough=0.42),
        "gate_red": ir.mat("FK_L_BarrierRed", "#c83228", kind="paint", rough=0.42),
        "banner_navy": ir.mat("FK_L_BannerNavy", "#23345c", kind="paint", rough=0.44),
        "banner_white": ir.mat("FK_L_BannerWhite", "#eef1f6", kind="paint", rough=0.34),
        "led_screen": ir.mat("FK_L_MallLedScreen", "#3b658c", kind="plain", rough=0.32, emit=0.35),
        "hoard_purple": ir.mat("FK_L_HoardPurple", "#38293a", kind="paint", rough=0.62),
        "hoard_frame": ir.mat("FK_L_HoardFrame", "#cfd3d8", kind="metal", rough=0.46, metal=0.35),
        "mesh_green": ir.mat("FK_L_DustMeshGreen", "#3e6e53", kind="plain", rough=0.84),
        "earth_soil": ir.mat("FK_L_MoundSoil", "#594b3b", kind="plain", rough=0.92),
        "lawn_turf": ir.mat("FK_L_ForecourtTurf", "#687250", kind="plain", rough=0.88),
        "plaza_stone": ir.mat("FK_L_ForecourtStone", "#9e9a92", kind="stone", rough=0.72),
        "plinth_granite": ir.mat("FK_L_PlinthGranite", "#55585c", kind="stone", rough=0.74),
        "lobby_glass": ir.mat("FK_L_LobbyClearGlass", "#3f5563", kind="glass", rough=0.07),
        "lobby_wall": ir.mat("FK_L_LobbyInteriorWall", "#343230", kind="plain", rough=0.78),
        "lobby_light": ir.mat("FK_L_LobbyWarmLight", "#f2e2c6", kind="plain", rough=0.38, emit=0.52),
        "lobby_shelf": ir.mat("FK_L_LobbyDeskStone", "#c5bdb0", kind="plain", rough=0.60),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-14999.4, min(wx0, wx1)) - OX
    xb = min(-14000.5, max(wx0, wx1)) - OX
    ya = max(-9999.0, min(wy0, wy1)) - OY
    yb = min(-9001.0, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_v_w(scope, wx0: float, wy0: float, wx1: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    x0, y0 = w2l(wx0, wy0)
    x1, y1 = w2l(wx1, wy1)
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_abp_villa(root, p, wx0: float, wx1: float, wy0: float, wy1: float, n_fl: int = 7, brick_primary: bool = True):
    fh = 3.55
    z_pod = 4.10
    z_top = z_pod + (n_fl - 1) * fh
    main_m = p["abp_brick"] if brick_primary else p["abp_stone"]
    trim_m = p["abp_stone"] if brick_primary else p["abp_brick"]

    _box_w(root, wx0, wx1, wy0, wy1, 0.14, 0.55, p["plinth_granite"])
    _box_w(root, wx0 + 0.25, wx1 - 0.25, wy0 + 0.25, wy1 - 0.25, 0.55, z_pod, p["abp_frame"])
    _box_w(root, wx0, wx1, wy0, wy1, z_pod, z_top, main_m)
    _box_w(root, wx0 - 0.24, wx1 + 0.24, wy0 - 0.24, wy1 + 0.24, z_top, z_top + 0.58, trim_m)
    _box_w(root, wx0 + 2.8, wx1 - 2.8, wy0 + 2.8, wy1 - 2.8, z_top + 0.58, z_top + 2.30, p["abp_frame"])

    c_w = min(4.2, 0.24 * (wx1 - wx0))
    c_d = min(4.2, 0.24 * (wy1 - wy0))
    _box_w(root, wx0 - 0.05, wx0 + c_w, wy0 - 0.05, wy0 + c_d, 0.55, z_top - 0.1, p["corner_glass"])
    _box_w(root, wx1 - c_w, wx1 + 0.05, wy0 - 0.05, wy0 + c_d, 0.55, z_top - 0.1, p["corner_glass"])

    _quad_v_w(root, wx0 + 0.8, wy0 + 0.18, wx1 - 0.8, wy0 + 0.18, 0.60, z_pod - 0.25, p["lobby_glass"])
    _quad_v_w(root, wx1 - 0.8, wy1 - 0.18, wx0 + 0.8, wy1 - 0.18, 0.60, z_pod - 0.25, p["lobby_glass"])
    _quad_v_w(root, wx0 + 0.18, wy1 - 0.8, wx0 + 0.18, wy0 + 0.8, 0.60, z_pod - 0.25, p["lobby_glass"])
    _quad_v_w(root, wx1 - 0.18, wy0 + 0.8, wx1 - 0.18, wy1 - 0.8, 0.60, z_pod - 0.25, p["lobby_glass"])

    nx = max(3, int((wx1 - wx0 - 2 * c_w) / 3.4))
    ny = max(3, int((wy1 - wy0 - c_d) / 3.4))
    for fi in range(n_fl - 1):
        fz0 = z_pod + fi * fh
        _box_w(root, wx0 - 0.12, wx1 + 0.12, wy0 - 0.12, wy1 + 0.12, fz0 - 0.15, fz0 + 0.12, trim_m)
        gz0, gz1 = fz0 + 0.42, fz0 + fh - 0.42
        for ix in range(nx):
            xa = wx0 + c_w + 0.4 + ix * ((wx1 - wx0 - 2 * c_w - 0.8) / nx)
            xb = xa + 0.68 * ((wx1 - wx0 - 2 * c_w - 0.8) / nx)
            if xb > xa + 0.35:
                _quad_v_w(root, xa, wy0 - 0.06, xb, wy0 - 0.06, gz0, gz1, p["office_glass_dk"])
                _quad_v_w(root, xb, wy1 + 0.06, xa, wy1 + 0.06, gz0, gz1, p["office_glass_dk"])
        for iy in range(ny):
            ya = wy0 + c_d + 0.4 + iy * ((wy1 - wy0 - c_d - 1.0) / ny)
            yb = ya + 0.68 * ((wy1 - wy0 - c_d - 1.0) / ny)
            if yb > ya + 0.35:
                _quad_v_w(root, wx0 - 0.06, yb, wx0 - 0.06, ya, gz0, gz1, p["office_glass_dk"])
                _quad_v_w(root, wx1 + 0.06, ya, wx1 + 0.06, yb, gz0, gz1, p["office_glass_dk"])


def _build_campus_gate_and_fence(root, p, wx_gate: float, is_north: bool, fence_x0: float, fence_x1: float, title: str):
    sgn = 1.0 if is_north else -1.0
    yc_gate = interp_wh_y(wx_gate) + sgn * 11.8
    _box_w(root, wx_gate - 7.8, wx_gate - 3.6, yc_gate - 0.45, yc_gate + 0.45, 0.14, 2.75, p["gate_wood"])
    _box_w(root, wx_gate - 8.0, wx_gate - 3.4, yc_gate - 0.55, yc_gate + 0.55, 2.75, 3.05, p["abp_stone"])
    tx_l, ty_l = w2l(wx_gate - 5.7, yc_gate - sgn * 0.50)
    root.text_3d(title, (tx_l, ty_l, 1.75), 0.32, p["banner_white"], local_yaw=(0.0 if is_north else math.pi), max_width=3.8, bold=True, depth=0.03)

    _box_w(root, wx_gate + 3.8, wx_gate + 7.2, yc_gate - 1.5, yc_gate + 1.5, 0.14, 3.15, p["abp_stone"])
    _box_w(root, wx_gate + 3.5, wx_gate + 7.5, yc_gate - 1.7, yc_gate + 1.7, 3.15, 3.45, p["abp_frame"])
    _box_w(root, wx_gate + 3.75, wx_gate + 6.8, yc_gate - sgn * 1.54, yc_gate - sgn * 1.44, 0.95, 2.45, p["lobby_glass"])
    _box_w(root, wx_gate + 3.1, wx_gate + 3.5, yc_gate - 0.25, yc_gate + 0.25, 0.02, 1.08, p["gate_yel"])
    _box_w(root, wx_gate - 2.6, wx_gate + 3.1, yc_gate - 0.05, yc_gate + 0.05, 0.88, 0.98, p["gate_red"])

    x_cur = fence_x0
    while x_cur + 5.5 <= fence_x1:
        xm = x_cur + 2.75
        if abs(xm - wx_gate) < 8.4:
            x_cur += 5.5
            continue
        yf0 = interp_wh_y(x_cur) + sgn * 11.6
        yf1 = interp_wh_y(x_cur + 5.5) + sgn * 11.6
        ym_f = 0.5 * (yf0 + yf1)
        _box_w(root, x_cur - 0.24, x_cur + 0.24, yf0 - 0.24, yf0 + 0.24, 0.14, 2.05, p["abp_stone"])
        _box_w(root, x_cur + 0.24, x_cur + 5.26, ym_f - 0.14, ym_f + 0.14, 0.14, 0.58, p["plinth_granite"])
        p0x, p0y = w2l(x_cur + 0.24, yf0)
        p1x, p1y = w2l(x_cur + 5.26, yf1)
        root.beam((p0x, p0y, 1.82), (p1x, p1y, 1.82), 0.05, 0.05, p["abp_frame"])
        root.beam((p0x, p0y, 0.72), (p1x, p1y, 0.72), 0.04, 0.04, p["abp_frame"])
        for kp in range(1, 8):
            u = kp / 8.0
            gx, gy = p0x + u * (p1x - p0x), p0y + u * (p1y - p0y)
            root.box((gx, gy, 1.27), (0.025, 0.025, 1.12), p["abp_frame"])
        x_cur += 5.5


def _build_vertical_fin_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float, with_banner: bool = False, shop_base: int = 0):
    z_pod = 4.60
    corner_span = 6.20
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, 0.55, p["plinth_granite"])
    if shop_base > 0:
        _box_w(root, wx0 + 3.25, wx1, wy0, wy1, 0.55, z_pod, p["lobby_wall"])
        _box_w(root, wx0, wx0 + 3.25, wy0, wy1, z_pod - 0.26, z_pod, p["plinth_granite"])
        _quad_v_w(root, wx0 + 0.30, wy1 - 1.2, wx0 + 0.30, wy0 + 1.2, 0.22, z_pod - 0.28, p["lobby_glass"])
        _box_w(root, wx0 - 2.10, wx0 + 0.10, wy0 + 16.5, wy0 + 27.5, z_pod + 0.08, z_pod + 0.30, p["cube_mullion"])
        _box_w(root, wx0 - 1.95, wx0 - 0.05, wy0 + 16.8, wy0 + 27.2, z_pod + 0.02, z_pod + 0.09, p["corner_glass"])
        tones = (p["fin_stone"], p["banner_navy"], p["hq_beige"], p["banner_white"])
        for bi in range(3):
            by_c = wy0 + 9.0 + bi * 11.5
            dx_l, dy_l = w2l(wx0 + 0.58, by_c)
            storefront_display(
                root.child((dx_l, dy_l, 0.18), -math.pi * 0.5),
                3.40,
                shop_base + bi,
                p["fin_trim"],
                p["lobby_light"],
                p["lobby_shelf"],
                tones,
                clear_depth=2.25,
            )
    else:
        _box_w(root, wx0 + 0.35, wx1, wy0 + 0.35, wy1 - 0.35, 0.55, z_pod, p["fin_trim"])

    _box_w(root, wx0 + 0.42, wx1 - 0.40, wy0 + 0.42, wy1 - 0.42, z_pod, z_top - 0.9, p["office_glass_dk"])
    _box_w(root, wx0 + 0.06, wx0 + corner_span, wy0 + 0.06, wy0 + corner_span, z_pod, z_top + 0.45, p["corner_glass"])
    _box_w(root, wx0 + 0.06, wx0 + corner_span, wy1 - corner_span, wy1 - 0.06, z_pod, z_top - 0.35, p["corner_glass"])
    _box_w(root, wx0 - 0.15, wx1 + 0.15, wy0 + corner_span - 0.2, wy1 - 0.15, z_top - 0.9, z_top, p["fin_stone"])
    _box_w(root, wx0 + 4.5, wx1 - 5.0, wy0 + 7.0, wy1 - 7.0, z_top, z_top + 2.8, p["fin_trim"])
    _box_w(root, wx0 + 4.2, wx1 - 4.7, wy0 + 6.7, wy1 - 6.7, z_top + 2.6, z_top + 3.05, p["fin_stone"])

    n_fins_y = max(6, int((wy1 - wy0) / 2.25))
    for kf in range(n_fins_y + 1):
        fy = wy0 + kf * ((wy1 - wy0) / n_fins_y)
        if fy < wy0 + corner_span - 0.2 or fy > wy1 - corner_span + 0.2:
            _box_w(root, wx0 + 0.02, wx0 + 0.16, fy - 0.05, fy + 0.05, z_pod, z_top + 0.35, p["cube_mullion"])
            continue
        z_lo = 0.55 if kf % 4 == 0 else z_pod
        _box_w(root, wx0 - 0.14, wx0 + 0.50, fy - 0.22, fy + 0.22, z_lo, z_top - 0.85, p["fin_stone"])

    n_fins_x = max(6, int((wx1 - wx0) / 2.35))
    for kf in range(n_fins_x + 1):
        fx = wx0 + kf * ((wx1 - wx0) / n_fins_x)
        if fx < wx0 + corner_span - 0.2:
            _box_w(root, fx - 0.05, fx + 0.05, wy0 + 0.02, wy0 + 0.16, z_pod, z_top + 0.35, p["cube_mullion"])
            continue
        _box_w(root, fx - 0.22, fx + 0.22, wy0 - 0.14, wy0 + 0.50, z_pod, z_top - 0.85, p["fin_stone"])

    n_fl = max(4, int((z_top - z_pod) / 3.75))
    fh = (z_top - 0.9 - z_pod) / n_fl
    for fi in range(1, n_fl + 1):
        fz = z_pod + fi * fh
        _box_w(root, wx0 + 0.22, wx1 - 0.22, wy0 + 0.22, wy1 - 0.22, fz - 0.17, fz + 0.17, p["fin_trim"])
        _box_w(root, wx0 + 0.02, wx0 + corner_span + 0.05, wy0 + 0.02, wy0 + corner_span + 0.05, fz - 0.07, fz + 0.07, p["cube_mullion"])

    if with_banner:
        by_a, by_b = wy0 + 7.5, wy1 - 8.0
        _box_w(root, wx0 - 0.34, wx0 - 0.14, by_a, by_b, 6.30, 13.30, p["fin_stone"])
        _box_w(root, wx0 - 0.42, wx0 - 0.30, by_a + 0.6, by_b - 0.6, 6.75, 12.85, p["banner_navy"])
        bx_l, by_l = w2l(wx0 - 0.44, 0.5 * (by_a + by_b))
        root.text_3d("科技创新 · 智慧园区商务中心", (bx_l, by_l, 9.80), 0.72, p["banner_white"], local_yaw=-math.pi * 0.5, max_width=(by_b - by_a - 3.0), bold=True, depth=0.05)


def _build_glass_cube_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float, glass_mat: int, all_side_mullions: bool = False):
    c_notch = 4.6
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, 0.60, p["plinth_granite"])
    _box_w(root, wx0 + 0.08, wx1 - 1.35, wy0 + 0.08, wy1 - 0.08, 0.60, z_top, glass_mat)
    _box_w(root, wx1 - 1.45, wx1 - 0.08, wy0 + c_notch, wy1 - c_notch, 0.60, z_top + 0.55, glass_mat)
    _box_w(root, wx1 - 2.20, wx1 - 0.95, wy0 + 0.25, wy0 + c_notch + 0.2, 0.60, z_top - 0.8, p["corner_glass"])
    _box_w(root, wx1 - 2.20, wx1 - 0.95, wy1 - c_notch - 0.2, wy1 - 0.25, 0.60, z_top - 0.8, p["corner_glass"])
    mid_y = 0.5 * (wy0 + wy1)
    _box_w(root, wx1 - 0.10, wx1 + 2.20, mid_y - 4.8, mid_y + 4.8, 4.40, 4.75, p["ribbon_alum"])
    _box_w(root, wx1 - 0.10, wx1 + 1.80, mid_y - 4.2, mid_y + 4.2, 0.55, 4.40, p["lobby_glass"])

    _box_w(root, wx0, wx1 - 1.25, wy0, wy1, z_top - 0.35, z_top + 0.22, p["ribbon_alum"])
    _box_w(root, wx1 - 1.50, wx1 + 0.05, wy0 + c_notch - 0.1, wy1 - c_notch + 0.1, z_top + 0.35, z_top + 0.85, p["ribbon_alum"])
    _box_w(root, wx0 + 4.5, wx1 - 5.5, wy0 + 5.5, wy1 - 5.5, z_top + 0.2, z_top + 2.6, p["spandrel_dk"])

    ny = max(4, int((wy1 - wy0 - 2 * c_notch) / 2.8))
    for ky in range(ny + 1):
        my = wy0 + c_notch + ky * ((wy1 - wy0 - 2 * c_notch) / ny)
        _box_w(root, wx1 - 0.22, wx1 + 0.04, my - 0.065, my + 0.065, 0.60, z_top + 0.55, p["cube_mullion"])
        if all_side_mullions:
            _box_w(root, wx0 - 0.04, wx0 + 0.22, my - 0.065, my + 0.065, 0.60, z_top, p["cube_mullion"])
    nx = max(5, int((wx1 - wx0) / 2.9))
    for kx in range(nx + 1):
        mx = wx0 + kx * ((wx1 - wx0) / nx)
        _box_w(root, mx - 0.065, mx + 0.065, wy0 - 0.04, wy0 + 0.18, 0.60, z_top, p["cube_mullion"])
        if all_side_mullions:
            _box_w(root, mx - 0.065, mx + 0.065, wy1 - 0.18, wy1 + 0.04, 0.60, z_top, p["cube_mullion"])
    n_fl = max(5, int(z_top / 3.85))
    for fi in range(1, n_fl):
        fz = fi * (z_top / n_fl)
        _box_w(root, wx0 + 0.02, wx1 - 0.02, wy0 + 0.02, wy1 - 0.02, fz - 0.24, fz + 0.12, p["spandrel_dk"])
        _box_w(root, wx0 - 0.03, wx1 + 0.03, wy0 - 0.03, wy1 + 0.03, fz + 0.10, fz + 0.22, p["cube_mullion"])


def _build_hanwei_red_4_pylon(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float = 27.6) -> None:
    _box_w(root, wx0 - 0.2, wx1 + 0.2, wy0 - 0.2, wy1 + 0.2, 0.14, 0.62, p["plinth_granite"])
    _box_w(root, wx0, wx1, wy0, wy1, 0.62, z_top, p["hanwei_red"])
    _box_w(root, wx0 - 0.14, wx1 + 0.14, wy0 - 0.14, wy1 + 0.14, z_top - 0.30, z_top + 0.20, p["ribbon_alum"])
    cx_w = 0.5 * (wx0 + wx1)
    cy_w = 0.5 * (wy0 + wy1)
    ex_l, ey_l = w2l(wx1 + 0.12, cy_w)
    root.text_3d("4", (ex_l, ey_l, z_top - 4.5), 4.6, p["banner_white"], local_yaw=math.pi * 0.5, max_width=4.8, bold=True, depth=0.22)
    root.text_3d("汉威国际", (ex_l, ey_l, z_top - 9.2), 0.92, p["spandrel_dk"], local_yaw=math.pi * 0.5, max_width=5.4, bold=True, depth=0.08)

    nx_l, ny_l = w2l(cx_w, wy1 + 0.12)
    root.text_3d("4", (nx_l, ny_l, z_top - 4.5), 4.6, p["banner_white"], local_yaw=math.pi, max_width=4.8, bold=True, depth=0.22)
    root.text_3d("汉威国际", (nx_l, ny_l, z_top - 9.2), 0.92, p["spandrel_dk"], local_yaw=math.pi, max_width=5.4, bold=True, depth=0.08)


def _build_landmark_ribbon_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float):
    _box_w(root, wx1 - 2.0, wx1 + 10.5, wy0 - 8.0, wy0 + 18.0, 0.14, 19.8, p["cube_glass_char"])
    _box_w(root, wx1 - 2.2, wx1 + 10.7, wy0 - 8.2, wy0 + 18.2, 19.5, 20.2, p["ribbon_alum"])
    for fp in range(1, 5):
        _box_w(root, wx1 - 2.1, wx1 + 10.6, wy0 - 8.1, wy0 + 18.1, fp * 3.9 - 0.14, fp * 3.9 + 0.14, p["ribbon_alum"])

    _box_w(root, wx0 + 6.0, wx1 + 3.0, wy1 - 2.0, wy1 + 22.0, 0.14, 54.0, p["office_glass_dk"])
    _box_w(root, wx0 + 5.8, wx1 + 3.2, wy1 - 2.2, wy1 + 22.2, 53.4, 54.6, p["ribbon_alum"])
    for fw in range(1, 14):
        z_w = fw * 3.85
        _box_w(root, wx0 + 5.85, wx1 + 3.15, wy1 - 2.1, wy1 + 22.1, z_w - 0.25, z_w + 0.25, p["ribbon_alum"])

    _box_w(root, wx0, wx1, wy0, wy1, 0.14, z_top, p["office_glass_dk"])
    _box_w(root, wx1 - 5.8, wx1 + 0.35, wy0 - 0.35, wy0 + 7.5, 0.60, z_top + 1.4, p["corner_glass"])
    n_fl = 20
    fh = (z_top - 2.0) / n_fl
    for fi in range(1, n_fl + 1):
        fz = 2.0 + fi * fh
        _box_w(root, wx0 - 0.18, wx1 + 0.18, wy0 - 0.18, wy1 + 0.18, fz - 0.36, fz + 0.18, p["ribbon_alum"])
    _box_w(root, wx0 - 0.35, wx1 + 0.45, wy0 - 0.35, wy1 + 0.35, z_top, z_top + 1.6, p["ribbon_alum"])
    _box_w(root, wx0 + 5.0, wx1 - 4.0, wy0 + 6.0, wy1 - 6.0, z_top + 1.6, z_top + 4.8, p["spandrel_dk"])
    _box_w(root, wx0 + 4.6, wx1 - 3.6, wy0 + 5.6, wy1 - 5.6, z_top + 4.5, z_top + 5.2, p["ribbon_alum"])


def _build_gridded_hq_block(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float, stone_key: str = "hq_beige", podium_h: float = 0.0, roof_sign: str = ""):
    stone_m = p[stone_key]
    face_west = wx0 > -14115.0
    if podium_h > 4.0:
        px0 = wx0 - 5.5 if wx0 > -14110.0 else wx0
        px1 = wx1 + 5.5 if wx0 < -14110.0 else wx1
        py0, py1 = wy0 - 3.0, wy1 + 3.0
        _box_w(root, px0, px1, py0, py1, 0.14, 0.58, p["plinth_granite"])
        _box_w(root, px0, px1, py0, py1, 0.58, podium_h, stone_m)
        _box_w(root, px0 - 0.2, px1 + 0.2, py0 - 0.2, py1 + 0.2, podium_h - 0.35, podium_h + 0.25, p["hq_beige_dk"])
        _box_w(root, px0 + 0.4, px0 + 5.2, py0 + 0.2, py0 + 5.2, 0.58, podium_h - 0.35, p["corner_glass"])
        # Articulate podium facade with multi-storey recessed glass bays & vertical stone pilasters (`fixes blank grey wall in BJ11_F03_01`!)
        n_pod_y = max(4, int((py1 - py0 - 6.0) / 3.8))
        n_pod_fl = max(2, int((podium_h - 1.0) / 3.8))
        pfh = (podium_h - 1.0) / n_pod_fl
        for pfi in range(n_pod_fl):
            pz0 = 0.8 + pfi * pfh + 0.28
            pz1 = 0.8 + (pfi + 1) * pfh - 0.36
            for pci in range(n_pod_y):
                ya = py0 + 5.6 + pci * ((py1 - py0 - 6.6) / n_pod_y)
                yb = ya + 0.68 * ((py1 - py0 - 6.6) / n_pod_y)
                if face_west:
                    _quad_v_w(root, px0 - 0.06, yb, px0 - 0.06, ya, pz0, pz1, p["office_glass_dk"])
                else:
                    _quad_v_w(root, px1 + 0.06, ya, px1 + 0.06, yb, pz0, pz1, p["office_glass_dk"])

    _box_w(root, wx0, wx1, wy0, wy1, 0.14, z_top, stone_m)
    _box_w(root, wx0 - 0.25, wx1 + 0.25, wy0 - 0.25, wy1 + 0.25, z_top - 0.2, z_top + 0.65, p["hq_beige_dk"])
    _box_w(root, wx0 + 3.5, wx1 - 3.5, wy0 + 3.5, wy1 - 3.5, z_top + 0.65, z_top + 2.8, p["hq_beige_dk"])

    cx_a, cx_b = (wx0 - 0.08, wx0 + 4.8) if face_west else (wx1 - 4.8, wx1 + 0.08)
    _box_w(root, cx_a, cx_b, wy0 - 0.08, wy0 + 5.2, 0.60, z_top - 0.3, p["corner_glass"])

    n_fl = max(5, int((z_top - 3.6) / 3.65))
    fh = (z_top - 4.0) / n_fl
    n_cx = max(4, int((wx1 - wx0) / 3.9))
    n_cy = max(4, int((wy1 - wy0) / 3.9))
    for fi in range(n_fl):
        gz0, gz1 = 3.8 + fi * fh + 0.42, 3.8 + (fi + 1) * fh - 0.48
        if fi > 0 and fi % 4 == 0:
            _box_w(root, wx0 - 0.14, wx1 + 0.14, wy0 - 0.14, wy1 + 0.14, gz0 - 0.32, gz0 - 0.08, p["hq_beige_dk"])
        for ci in range(n_cy):
            ya = wy0 + 1.4 + ci * ((wy1 - wy0 - 2.8) / n_cy)
            yb = ya + 0.64 * ((wy1 - wy0 - 2.8) / n_cy)
            if ya >= wy0 + 4.8:
                _quad_v_w(root, wx0 - 0.06, yb, wx0 - 0.06, ya, gz0, gz1, p["office_glass_dk"])
                _quad_v_w(root, wx1 + 0.06, ya, wx1 + 0.06, yb, gz0, gz1, p["office_glass_dk"])
        for ci in range(n_cx):
            xa = wx0 + 1.4 + ci * ((wx1 - wx0 - 2.8) / n_cx)
            xb = xa + 0.64 * ((wx1 - wx0 - 2.8) / n_cx)
            if not ((face_west and xa < wx0 + 4.8) or ((not face_west) and xb > wx1 - 4.8)):
                _quad_v_w(root, xa, wy0 - 0.06, xb, wy0 - 0.06, gz0, gz1, p["office_glass_dk"])
            _quad_v_w(root, xb, wy1 + 0.06, xa, wy1 + 0.06, gz0, gz1, p["office_glass_dk"])

    if roof_sign:
        sx_l, sy_l = w2l(wx0 - 0.25, 0.5 * (wy0 + wy1))
        root.text_3d(roof_sign, (sx_l, sy_l, z_top + 1.45), 1.45, p["wanda_red"], local_yaw=-math.pi * 0.5, max_width=(wy1 - wy0 - 6.0), bold=True, depth=0.10)


def _build_office_entry_canopy_and_forecourt(
    root,
    p,
    wx_face: float,
    wy_c: float,
    face_dir_x: float = -1.0,
    span_y: float = 10.6,
    proj_x: float = 3.2,
    walk_x_end: float | None = None,
    totem_title: str = "",
) -> None:
    """Articulated commercial/office lobby entrance canopy, glass vestibule, granite steps & forecourt walkway (`商办入口与地面转角`)."""
    x_a = min(wx_face, wx_face + face_dir_x * proj_x)
    x_b = max(wx_face, wx_face + face_dir_x * proj_x)
    # Two-step granite entrance landing & forecourt stone walkway
    _box_w(root, x_a - 0.35, x_b + 0.15, wy_c - 0.5 * span_y - 0.6, wy_c + 0.5 * span_y + 0.6, 0.14, 0.26, p["plaza_stone"])
    _box_w(root, min(wx_face, wx_face + face_dir_x * 1.65), max(wx_face, wx_face + face_dir_x * 1.65), wy_c - 0.42 * span_y, wy_c + 0.42 * span_y, 0.26, 0.38, p["fin_stone"])
    if walk_x_end is not None:
        _box_w(root, min(x_a, walk_x_end), max(x_b, walk_x_end), wy_c - 0.38 * span_y, wy_c + 0.38 * span_y, 0.14, 0.195, p["plaza_stone"])
        for sgn_p in (-1.0, 1.0):
            py_p = wy_c + sgn_p * (0.38 * span_y + 1.05)
            _box_w(root, min(x_a, walk_x_end) + 0.4, max(x_a, walk_x_end) - 0.4, py_p - 0.72, py_p + 0.72, 0.15, 0.54, p["hq_beige_dk"])
            _box_w(root, min(x_a, walk_x_end) + 0.3, max(x_a, walk_x_end) - 0.3, py_p - 0.80, py_p + 0.80, 0.54, 0.60, p["fin_stone"])
    # Projecting glass vestibule & brushed-aluminum canopy with tension tie-rods + warm soffit lighting
    vx_a = min(wx_face, wx_face + face_dir_x * 1.15)
    vx_b = max(wx_face, wx_face + face_dir_x * 1.15)
    _box_w(root, vx_a, vx_b, wy_c - 2.4, wy_c + 2.4, 0.38, 3.65, p["lobby_glass"])
    _box_w(root, vx_a - 0.04, vx_b + 0.04, wy_c - 0.08, wy_c + 0.08, 0.38, 3.65, p["ribbon_alum"])
    _box_w(root, x_a, x_b, wy_c - 0.5 * span_y, wy_c + 0.5 * span_y, 3.92, 4.24, p["fin_trim"])
    _box_w(root, x_a - 0.08, x_b + 0.08, wy_c - 0.5 * span_y - 0.08, wy_c + 0.5 * span_y + 0.08, 4.22, 4.34, p["ribbon_alum"])
    _box_w(root, x_a + 0.25, x_b - 0.25, wy_c - 0.44 * span_y, wy_c + 0.44 * span_y, 3.87, 3.93, p["lobby_light"])
    for dy_r in (-0.34 * span_y, 0.34 * span_y):
        p0x, p0y = w2l(wx_face, wy_c + dy_r)
        p1x, p1y = w2l(wx_face + face_dir_x * (proj_x - 0.35), wy_c + dy_r)
        root.beam((p0x, p0y, 5.35), (p1x, p1y, 4.32), 0.04, 0.04, p["ribbon_alum"])
    if totem_title and walk_x_end is not None:
        tx_w = walk_x_end - face_dir_x * 0.95
        ty_w = wy_c - 0.5 * span_y - 2.2
        tx_l, ty_l = w2l(tx_w, ty_w)
        root.box((tx_l, ty_l, 0.25), (0.68, 1.12, 0.22), p["plinth_granite"])
        root.box((tx_l, ty_l, 1.95), (0.44, 0.92, 3.20), p["fin_trim"])
        root.box((tx_l, ty_l, 3.72), (0.48, 0.96, 0.42), p["wanda_red"])
        yaw_t = -math.pi * 0.5 if face_dir_x < 0 else math.pi * 0.5
        root.text_3d(totem_title, (tx_l + face_dir_x * 0.26, ty_l, 2.35), 0.18, p["banner_white"], local_yaw=yaw_t, max_width=0.80, bold=True, depth=0.015)


def build_landmark(ir, root) -> None:
    p = _palette(ir)

    # =========================================================================
    # A. Fengke Rd Main Boulevard Towers (`S18_axis`, `BJ11_F03_01` + `BD_008 F03-ZD-F/R`)
    # =========================================================================
    _box_w(root, -14096.2, -14030.0, -9555.0, -9506.5, 0.14, 0.21, p["lawn_turf"])
    _box_w(root, -14096.2, -14030.0, -9497.5, -9441.8, 0.14, 0.21, p["lawn_turf"])
    _box_w(root, -14095.8, -14083.8, -9480.0, -9466.0, 0.14, 0.22, p["plaza_stone"])

    _build_vertical_fin_tower(root, p, -14084.0, -14032.0, -9548.0, -9508.0, z_top=41.5, with_banner=False, shop_base=0)
    _build_vertical_fin_tower(root, p, -14084.0, -14030.0, -9496.0, -9444.0, z_top=40.0, with_banner=True, shop_base=1)

    # Articulated Nord Center northern podium (`Y = -9432.5 .. -9392.0`, right foreground of `BJ11_F03_01`!)
    _build_gridded_hq_block(root, p, -14083.0, -14020.0, -9432.5, -9392.0, z_top=22.0, stone_key="hq_beige", podium_h=0.0)
    _box_w(root, -14083.45, -14082.85, -9422.0, -9404.0, 8.8, 16.8, p["led_screen"])

    _build_gridded_hq_block(root, p, -14078.0, -14014.0, -9384.0, -9356.0, z_top=39.0, stone_key="hq_beige", podium_h=12.5)
    # China Railway Construction Group HQ (`中国中铁建工集团` monumental colonnade block seen in `BD_008 F03-ZD-F` right!)
    _build_gridded_hq_block(root, p, -14074.0, -14008.0, -9328.0, -9274.0, z_top=46.5, stone_key="hq_beige", podium_h=15.0, roof_sign="中国中铁建工集团")
    _build_gridded_hq_block(root, p, -14056.0, -14004.0, -9256.0, -9202.0, z_top=55.0, stone_key="hq_terracotta", podium_h=14.0)

    # Verified Commercial & Office Entrances + Ground-Corner Forecourt Plazas (`商办入口和地面转角`, 100% clear of the 3 `shop_base=1` bays at `-9487..-9464`!)
    _build_office_entry_canopy_and_forecourt(root, p, -14084.0, -9528.0, face_dir_x=-1.0, span_y=10.8, proj_x=3.0, walk_x_end=-14097.2, totem_title="诺德中心")
    _build_office_entry_canopy_and_forecourt(root, p, -14083.0, -9412.5, face_dir_x=-1.0, span_y=11.4, proj_x=3.1, walk_x_end=-14094.9, totem_title="诺德商业")
    _build_office_entry_canopy_and_forecourt(root, p, -14083.5, -9370.0, face_dir_x=-1.0, span_y=9.8, proj_x=2.8, walk_x_end=-14094.0, totem_title="总部广场")
    _build_office_entry_canopy_and_forecourt(root, p, -14079.5, -9301.0, face_dir_x=-1.0, span_y=13.6, proj_x=3.4, walk_x_end=-14092.1, totem_title="中铁建工")
    # West-side Hanwei International Zone 2/3 office entrance canopies & ground-corner plazas (`S18_axis`, `BJ11_F03_01`, `Audit_F03_WH`)
    _build_office_entry_canopy_and_forecourt(root, p, -14164.0, -9386.0, face_dir_x=1.0, span_y=10.8, proj_x=3.0, walk_x_end=-14146.5, totem_title="汉威二区")

    _box_w(root, -14154.0, -14151.2, -9512.0, -9395.0, 0.15, 2.55, p["hoard_purple"])
    _box_w(root, -14154.1, -14151.0, -9512.2, -9394.8, 2.50, 2.66, p["hoard_frame"])
    for wy_post in range(-9512, -9394, 6):
        _box_w(root, -14154.15, -14151.05, float(wy_post) - 0.10, float(wy_post) + 0.10, 0.15, 2.66, p["hoard_frame"])
    for idx_m, (my0, my1, mh) in enumerate(((-9512.0, -9488.0, 4.4), (-9488.0, -9458.0, 5.1), (-9458.0, -9422.0, 3.8))):
        _box_w(root, -14166.0, -14153.5, my0, my1, 0.15, mh - 0.35, p["earth_soil"])
        _box_w(root, -14164.5, -14153.2, my0 + 0.4, my1 - 0.4, mh - 1.4, mh, p["mesh_green"] if idx_m < 2 else p["earth_soil"])

    _build_glass_cube_tower(root, p, -14218.0, -14168.0, -9526.0, -9490.0, z_top=43.5, glass_mat=p["cube_glass_ice"])
    _build_glass_cube_tower(root, p, -14216.0, -14166.0, -9466.0, -9426.0, z_top=39.5, glass_mat=p["cube_glass_char"])
    _build_glass_cube_tower(root, p, -14222.0, -14164.0, -9408.0, -9364.0, z_top=24.0, glass_mat=p["cube_glass_char"], all_side_mullions=True)
    _build_landmark_ribbon_tower(root, p, -14220.0, -14164.0, -9326.0, -9268.0, z_top=78.0)

    _build_gridded_hq_block(root, p, -14072.0, -14010.0, -9178.0, -9122.0, z_top=52.0, stone_key="hq_beige", podium_h=14.0)
    _build_gridded_hq_block(root, p, -14068.0, -14006.0, -9096.0, -9012.0, z_top=64.0, stone_key="hq_terracotta", podium_h=16.0)
    _build_glass_cube_tower(root, p, -14216.0, -14154.0, -9188.0, -9132.0, z_top=58.0, glass_mat=p["cube_glass_char"])
    _build_gridded_hq_block(root, p, -14212.0, -14148.0, -9104.0, -9014.0, z_top=66.0, stone_key="hq_beige", podium_h=16.5)

    # =========================================================================
    # B. Waihuan West Rd Corridor (`X = -15000 -> -14115`): Seamless Setback Continuity with F04 (`转角园区退距`)!
    # =========================================================================
    # Set back the NW seam gatehouse (`X = -14991.2..-14987.4`) to `yc + 11.8 m` (`Y = -9850.5..-9847.2`), eliminating
    # the windowless beige box on the `-9854` sidewalk in `waihuan-west-seam-E.png` and aligning 1:1 with F04's campus fence!
    _box_w(root, -14991.0, -14987.2, -9850.6, -9847.4, 0.14, 3.05, p["abp_stone"])
    _box_w(root, -14991.3, -14986.9, -9850.8, -9847.2, 3.05, 3.36, p["abp_frame"])
    _box_w(root, -14990.8, -14987.5, -9850.68, -9850.52, 0.92, 2.42, p["lobby_glass"])
    _box_w(root, -14991.35, -14990.95, -9849.4, -9848.8, 0.02, 1.08, p["gate_yel"])
    _box_w(root, -14997.4, -14992.2, -9849.15, -9849.05, 0.88, 0.98, p["gate_red"])
    _build_campus_gate_and_fence(root, p, -14924.5, True, -14986.5, -14909.0, "总部基地东区")
    _build_campus_gate_and_fence(root, p, -14948.0, False, -14999.0, -14910.0, "科技园南园")
    _build_campus_gate_and_fence(root, p, -14819.5, True, -14884.0, -14756.0, "创新研发港")
    _build_campus_gate_and_fence(root, p, -14825.0, False, -14884.0, -14756.0, "智造企业园")

    first_250m_villas = (
        (-14986.6, -14966.5, -9849.0, -9828.0, 7, True),
        (-14964.5, -14945.5, -9854.5, -9833.5, 7, False),
        (-14938.0, -14914.0, -9857.5, -9836.0, 7, True),
        (-14993.0, -14969.0, -9798.8, -9774.9, 7, False),
        (-14974.6, -14952.0, -9807.9, -9784.7, 7, True),
        (-14880.0, -14834.0, -9868.5, -9838.0, 8, True),
        (-14812.0, -14760.0, -9871.5, -9840.0, 8, False),
        (-14990.0, -14956.0, -9918.0, -9886.0, 7, False),
        (-14940.0, -14909.0, -9926.0, -9894.0, 7, True),
        (-14882.0, -14833.0, -9932.0, -9899.0, 8, True),
        (-14816.0, -14760.0, -9935.0, -9902.0, 8, False),
        (-14982.0, -14925.0, -9974.0, -9940.0, 8, True),
        (-14875.0, -14805.0, -9980.0, -9948.0, 8, False),
    )
    for bx0, bx1, by0, by1, nfl, b_prim in first_250m_villas:
        _build_abp_villa(root, p, bx0, bx1, by0, by1, n_fl=nfl, brick_primary=b_prim)

    _build_campus_gate_and_fence(root, p, -14650.5, True, -14706.0, -14582.0, "丰科科技园")
    _build_campus_gate_and_fence(root, p, -14472.5, False, -14564.0, -14442.0, "总部孵化港")
    _build_campus_gate_and_fence(root, p, -14266.0, True, -14335.0, -14232.0, "汉威国际三区")
    _build_campus_gate_and_fence(root, p, -14266.0, False, -14335.0, -14232.0, "汉威国际四区")

    _box_w(root, -14230.0, -14132.5, -9962.0, -9901.5, 0.14, 0.19, p["lawn_turf"])
    _box_w(root, -14230.0, -14135.0, -9871.0, -9815.0, 0.14, 0.19, p["lawn_turf"])

    _build_glass_cube_tower(root, p, -14228.0, -14188.0, -9864.0, -9830.0, z_top=44.5, glass_mat=p["cube_glass_ice"], all_side_mullions=True)
    _build_glass_cube_tower(root, p, -14181.0, -14144.0, -9863.0, -9824.0, z_top=46.5, glass_mat=p["cube_glass_ice"], all_side_mullions=True)
    hx_s, hy_s = w2l(-14143.8, -9832.0)
    root.text_3d("汉威国际", (hx_s, hy_s, 44.2), 1.15, p["spandrel_dk"], local_yaw=math.pi * 0.5, max_width=9.0, bold=True, depth=0.08)

    _build_glass_cube_tower(root, p, -14232.0, -14147.2, -9956.0, -9908.5, z_top=43.0, glass_mat=p["cube_glass_ice"], all_side_mullions=True)
    _build_hanwei_red_4_pylon(root, p, -14147.0, -14140.2, -9915.2, -9908.2, z_top=27.6)

    # Waihuan–Fengke T-Junction NW & SW Corner Office Forecourt Plazas & South-Facing/North-Facing Canopies (`商办入口和地面转角`, `Route_02` & `Audit_F03_WH`)
    _box_w(root, -14168.0, -14136.5, -9873.5, -9863.2, 0.14, 0.21, p["plaza_stone"])
    _box_w(root, -14168.0, -14145.5, -9866.2, -9863.0, 3.85, 4.22, p["fin_trim"])
    _box_w(root, -14168.2, -14145.3, -9866.3, -9862.9, 4.20, 4.32, p["ribbon_alum"])
    _box_w(root, -14198.0, -14180.0, -9908.6, -9900.2, 0.14, 0.21, p["plaza_stone"])
    _box_w(root, -14196.0, -14182.0, -9908.6, -9905.4, 3.85, 4.22, p["fin_trim"])
    _box_w(root, -14196.2, -14181.8, -9908.7, -9905.3, 4.20, 4.32, p["ribbon_alum"])

    mid_east_blocks = (
        (-14670.1, -14629.3, -9866.4, -9837.2, 27.5, "hq_beige", 0.0, ""),
        (-14613.4, -14582.0, -9867.0, -9838.0, 25.0, "hq_terracotta", 0.0, ""),
        (-14543.1, -14518.4, -9865.2, -9847.7, 24.5, "hq_beige", 0.0, ""),
        (-14492.6, -14451.8, -9870.5, -9841.3, 28.0, "hq_terracotta", 0.0, ""),
        (-14408.0, -14356.0, -9868.0, -9838.0, 30.0, "hq_beige", 0.0, ""),
        (-14338.9, -14287.8, -9864.0, -9837.0, 32.0, "hq_terracotta", 0.0, ""),
        (-14340.2, -14289.1, -9800.9, -9773.8, 36.0, "hq_beige", 0.0, ""),
        (-14238.2, -14187.5, -9784.7, -9751.7, 38.0, "hq_beige", 0.0, ""),
        (-14678.6, -14637.7, -9945.5, -9912.0, 27.5, "hq_terracotta", 0.0, ""),
        (-14613.8, -14574.3, -9941.0, -9911.0, 25.5, "hq_beige", 0.0, ""),
        (-14541.5, -14516.8, -9932.7, -9910.5, 25.0, "hq_terracotta", 0.0, ""),
        (-14490.0, -14446.0, -9938.0, -9908.0, 28.5, "hq_beige", 0.0, ""),
        (-14486.6, -14445.7, -9985.8, -9956.5, 30.0, "hq_terracotta", 0.0, ""),
        (-14406.0, -14354.0, -9938.0, -9908.0, 29.5, "hq_terracotta", 0.0, ""),
        (-14332.3, -14281.7, -9962.5, -9908.0, 32.5, "hq_beige", 0.0, ""),
        (-14250.0, -14196.0, -9992.0, -9966.0, 32.0, "hq_beige", 0.0, ""),
    )
    for bx0, bx1, by0, by1, bh, skey, pod, sign in mid_east_blocks:
        _build_gridded_hq_block(root, p, bx0, bx1, by0, by1, z_top=bh, stone_key=skey, podium_h=pod, roof_sign=sign)

    _build_vertical_fin_tower(root, p, -14074.0, -14012.0, -9912.0, -9864.0, z_top=43.5)
    _build_glass_cube_tower(root, p, -14072.0, -14010.0, -9954.0, -9916.0, z_top=40.0, glass_mat=p["cube_glass_char"], all_side_mullions=True)
    _build_gridded_hq_block(root, p, -14070.0, -14006.0, -9994.0, -9958.0, z_top=38.0, stone_key="hq_beige", podium_h=12.0)
    _build_gridded_hq_block(root, p, -14068.0, -14006.0, -9854.0, -9792.0, z_top=41.0, stone_key="hq_terracotta", podium_h=16.5, roof_sign="万达广场")
    _build_glass_cube_tower(root, p, -14056.0, -14005.0, -9786.0, -9734.0, z_top=58.0, glass_mat=p["cube_glass_ice"], all_side_mullions=True)
