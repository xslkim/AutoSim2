"""2020-era Heyi South neighborhood retail & 1990s residential architecture for F02 `nanyuan-heyi` (`S16_facade`).

Strictly obeys `BJ06-ports.md`:
  - `S16_facade` (`2020-03-15`, eye `(-5178.3, -11045.2)`, heading `102.19 deg`, HFOV `86 deg` -> `59.19..145.19 deg`).
  - Does NOT misuse `w882311976` (`福源超市`, azimuth `27.69..60.25 deg`, located north of `Y = -11000` in F01).
  - Models the actual visible 2020 east-side structures inside `[-6000, -12000, -5000, -11000]` with explicit
    estimated-massing provenance:
    1. Stepped White Aluminum & Blue-Glass 3-Story Neighborhood Supermarket Complex (`世纪家家福生活广场` 2020-era
       period massing reference, `wy in [-11094, -11043], wx in [-5114, -5076]`) with rooftop metal parapet screen,
       2F/3F wide glazed bays, ground-floor terracotta/dark/green retail storefronts, and 4
       `beijing_assets.storefront.display(..., clear_depth=2.20)` bays (`0` blocked!).
    2. Left (north of the `wy = -11036` E-W community lane) 1990s 6-Story Red-and-White Brick-Concrete Residential
       Apartment Slab (`wy in [-11030, -11003], wx in [-5125, -5068]`, strictly `< -11000.0`!) with its 1-story
       sky-blue corner real-estate storefront (`蓝门头底商`) at the lane mouth.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, w2l


def _palette(ir):
    return {
        "mall_white": ir.mat("NYH_L_MallWhiteAlu", "#e3e5e8", kind="plain", rough=0.46),
        "mall_trim": ir.mat("NYH_L_MallTrimGrey", "#9aa0a8", kind="metal", rough=0.42, metal=0.38),
        "mall_glass_blue": ir.mat("NYH_L_MallBlueGlass", "#4c6d86", kind="facade_glass", rough=0.09),
        "mall_glass_lt": ir.mat("NYH_L_MallGridGlass", "#6b808c", kind="facade_glass", rough=0.12),
        "mall_screen": ir.mat("NYH_L_RoofMeshGrey", "#7a8086", kind="metal", rough=0.48, metal=0.45),
        "sign_red": ir.mat("NYH_L_SignRed", "#b6342a", kind="paint", rough=0.44),
        "sign_orange": ir.mat("NYH_L_SignTerracotta", "#b94a2c", kind="paint", rough=0.48),
        "sign_brown": ir.mat("NYH_L_SignDarkBrown", "#2b2422", kind="plain", rough=0.56),
        "sign_green": ir.mat("NYH_L_SignGreen", "#215c38", kind="paint", rough=0.46),
        "sign_blue": ir.mat("NYH_L_CornerEstateBlue", "#1e75b8", kind="paint", rough=0.40),
        "sign_white": ir.mat("NYH_L_SignWhite", "#f1f0eb", kind="paint", rough=0.36),
        "sign_gold": ir.mat("NYH_L_SignGold", "#e4b43c", kind="paint", rough=0.38),
        "shop_glass": ir.mat("NYH_L_ShopClearGlass", "#455d6b", kind="glass", rough=0.08),
        "shop_frame": ir.mat("NYH_L_ShopMullion", "#25292e", kind="metal", rough=0.38, metal=0.45),
        "shop_wall": ir.mat("NYH_L_ShopInteriorWall", "#38332e", kind="plain", rough=0.80),
        "shop_light": ir.mat("NYH_L_ShopWarmLight", "#f2dfc0", kind="plain", rough=0.40, emit=0.52),
        "shop_shelf": ir.mat("NYH_L_ShopShelf", "#cabfa8", kind="plain", rough=0.64),
        "res_red": ir.mat("NYH_L_ResBrickRed", "#7d3c34", kind="plain", rough=0.78),
        "res_white": ir.mat("NYH_L_ResPlasterWhite", "#dfdCD3", kind="plain", rough=0.72),
        "res_trim": ir.mat("NYH_L_ResTrim", "#afa99e", kind="plain", rough=0.78),
        "res_plinth": ir.mat("NYH_L_ResPlinth", "#585652", kind="stone", rough=0.82),
        "res_glass": ir.mat("NYH_L_ResWinGlass", "#374957", kind="facade_glass", rough=0.11),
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


def _build_heyi_commercial_plaza(root, p):
    """Build 2020-era white 3-story neighborhood supermarket & retail wing (`S16_facade` center-right!)."""
    # A. North/Center Supermarket Main Wing (`wx in [-5111.5, -5076.0], wy in [-11073.0, -11043.0], Z = 0.15..12.2 m`)
    wx0, wx1 = -5111.5, -5076.0
    wy_s, wy_n = -11073.0, -11043.0
    z_1f = 4.25
    z_top = 12.20

    # Ground-floor interior core recessed 3.2 m behind `wx0` (`wx0 + 3.20 = -5108.3`) so 4 storefront displays are 100% clear!
    _box_w(root, wx0 + 3.20, wx1, wy_s, wy_n, 0.15, z_1f, p["shop_wall"])
    _box_w(root, wx0, wx0 + 3.20, wy_s, wy_n, z_1f - 0.22, z_1f, p["res_plinth"])
    _quad_v_w(root, wx0 + 0.28, wy_n - 0.5, wx0 + 0.28, wy_s + 0.5, 0.18, z_1f - 0.85, p["shop_glass"])

    # 4 Ground-Floor Neighborhood Retail Bays (`橙红餐饮 / 深棕熟食 / 绿底超市主入口 / 深棕烘焙`, exact `S16_facade`!)
    bays = (
        (-11046.8, 6.6, p["sign_orange"], "社区便民餐饮", p["sign_white"]),
        (-11053.6, 6.4, p["sign_brown"], "和义熟食百货", p["sign_gold"]),
        (-11060.2, 6.2, p["sign_green"], "超市生鲜入口", p["sign_gold"]),
        (-11067.6, 7.6, p["sign_brown"], "烘焙 · 生活馆", p["sign_white"]),
    )
    tones = (p["sign_orange"], p["sign_gold"], p["sign_green"], p["sign_white"])
    for idx, (by_c, b_span, fascia_m, label, txt_m) in enumerate(bays):
        _box_w(root, wx0 - 0.18, wx0 + 0.32, by_c - 0.49 * b_span, by_c + 0.49 * b_span, 3.25, z_1f, fascia_m)
        for py_col in (by_c - 0.49 * b_span, by_c + 0.49 * b_span):
            _box_w(root, wx0 - 0.05, wx0 + 0.34, py_col - 0.18, py_col + 0.18, 0.15, z_1f, p["mall_white"])
        sx_l, sy_l = w2l(wx0 - 0.20, by_c)
        root.text_3d(label, (sx_l, sy_l, 3.74), 0.38, txt_m, local_yaw=-math.pi * 0.5, max_width=b_span - 0.8, bold=True, depth=0.04)
        dx_l, dy_l = w2l(wx0 + 0.55, by_c)
        storefront_display(
            root.child((dx_l, dy_l, 0.16), -math.pi * 0.5),
            3.20,
            idx + 1,
            p["shop_frame"],
            p["shop_light"],
            p["shop_shelf"],
            tones,
            clear_depth=2.20,
        )

    # Upper 2F-3F White Aluminum Frame & Wide Glazed Curtain Bays (`Z = 4.25..12.20 m`)
    _box_w(root, wx0 + 0.20, wx1, wy_s, wy_n, z_1f, z_top, p["mall_white"])
    for py_p in (-11072.8, -11063.0, -11056.8, -11043.2):
        _box_w(root, wx0 - 0.14, wx0 + 0.30, py_p - 0.42, py_p + 0.42, z_1f, z_top + 0.15, p["mall_white"])
    for hz0, hz1 in ((4.25, 4.75), (8.05, 8.55), (11.15, 12.22)):
        _box_w(root, wx0 - 0.16, wx0 + 0.30, wy_s, wy_n, hz0, hz1, p["mall_white"])
    for wy_g0, wy_g1 in ((-11072.2, -11063.6), (-11056.2, -11043.8)):
        _quad_v_w(root, wx0 + 0.08, wy_g1, wx0 + 0.08, wy_g0, 4.78, 8.02, p["mall_glass_lt"])
        _quad_v_w(root, wx0 + 0.08, wy_g1, wx0 + 0.08, wy_g0, 8.58, 11.12, p["mall_glass_lt"])
    # Central glazed atrium vertical bay (`wy in [-11062.5, -11057.3]`)
    _quad_v_w(root, wx0 + 0.06, -11057.3, wx0 + 0.06, -11062.5, 4.78, 11.12, p["mall_glass_blue"])

    # 2020-era Supermarket Header Band (`和义生活超市广场`, red channel letters on white top frieze) + Rooftop Guardrail Screen!
    tx_l, ty_l = w2l(wx0 - 0.18, -11051.5)
    root.text_3d("和义生活超市广场", (tx_l, ty_l, 11.66), 0.62, p["sign_red"], local_yaw=-math.pi * 0.5, max_width=13.5, bold=True, depth=0.05)
    for ks in range(15):
        ys_post = wy_s + 0.5 + ks * ((wy_n - wy_s - 1.0) / 14.0)
        _box_w(root, wx0 - 0.06, wx0 + 0.06, ys_post - 0.05, ys_post + 0.05, z_top, z_top + 1.35, p["mall_screen"])
    for zr in (z_top + 0.45, z_top + 0.90, z_top + 1.32):
        _box_w(root, wx0 - 0.05, wx0 + 0.05, wy_s + 0.4, wy_n - 0.4, zr - 0.03, zr + 0.03, p["mall_screen"])

    # B. Step-Forward Right Blue-Glass 3-Story Wing (`wx in [-5113.8, -5076.0], wy in [-11095.0, -11073.0], Z = 0.15..13.45 m`, `S16_facade` right!)
    wx_r0 = -5113.8
    wy_rs, wy_rn = -11095.0, -11073.0
    z_rtop = 13.45
    _box_w(root, wx_r0 + 0.22, wx1, wy_rs, wy_rn, 0.15, z_rtop, p["mall_white"])
    # Ground-floor dark retail fascia band under the 3 tall blue curtain-wall bays
    _box_w(root, wx_r0 - 0.12, wx_r0 + 0.28, wy_rs, wy_rn, 3.15, 4.15, p["sign_brown"])
    _quad_v_w(root, wx_r0 + 0.14, wy_rn - 0.6, wx_r0 + 0.14, wy_rs + 0.6, 0.18, 3.15, p["shop_glass"])
    # 4 white vertical piers framing 3 tall blue-tinted glass curtain-wall bays (`Z = 4.35..12.65 m`)
    bay_span_r = (wy_rn - wy_rs) / 3.0
    for kp_r in range(4):
        yp_r = wy_rs + kp_r * bay_span_r
        _box_w(root, wx_r0 - 0.16, wx_r0 + 0.30, yp_r - 0.45, yp_r + 0.45, 4.15, z_rtop, p["mall_white"])
    _box_w(root, wx_r0 - 0.18, wx_r0 + 0.32, wy_rs, wy_rn, 12.65, z_rtop, p["mall_white"])
    for kb_r in range(3):
        ya_r = wy_rs + kb_r * bay_span_r + 0.48
        yb_r = wy_rs + (kb_r + 1) * bay_span_r - 0.48
        _quad_v_w(root, wx_r0 + 0.04, yb_r, wx_r0 + 0.04, ya_r, 4.35, 12.62, p["mall_glass_blue"])
        for zm_r in (7.10, 9.85):
            _box_w(root, wx_r0 - 0.04, wx_r0 + 0.12, ya_r, yb_r, zm_r - 0.08, zm_r + 0.08, p["mall_trim"])


def _build_1990s_residential_and_blocks(root, p):
    """Build left 1990s 6-story red-and-white residential apartment block + blue corner shop (`S16_facade` left!)."""
    # 1. Sky-Blue 1-Story Corner Real-Estate / Service Pavilion at lane mouth (`wx in [-5126.5, -5115.5], wy in [-11030.8, -11019.5]`)
    _box_w(root, -5126.5, -5115.5, -11030.8, -11019.5, 0.15, 3.35, p["res_white"])
    _box_w(root, -5126.7, -5115.3, -11031.0, -11019.3, 3.35, 4.20, p["sign_blue"])
    _quad_v_w(root, -5126.54, -11020.4, -5126.54, -11029.8, 0.20, 3.25, p["shop_glass"])
    _quad_v_w(root, -5125.6, -11030.84, -5116.4, -11030.84, 0.20, 3.25, p["shop_glass"])

    # 2. Iconic 1990s 6-Story Red-and-White Brick-Concrete Residential Block (`wx in [-5123.0, -5064.0], wy in [-11028.0, -11012.5]`)
    # Strictly inside `wy <= -11000.0`! Visible directly above the blue corner shop & receding east along the lane (`S16_facade` left!)
    rx0, rx1 = -5123.0, -5064.0
    ry0, ry1 = -11028.0, -11012.5
    z_base, fh, n_fl = 3.50, 2.85, 5  # 1F podium + 5 upper stories = 6 stories (`Z_top = 17.75 m`)
    z_top = z_base + n_fl * fh
    _box_w(root, rx0, rx1, ry0, ry1, 0.15, z_base, p["res_plinth"])
    _box_w(root, rx0, rx1, ry0, ry1, z_base, z_top, p["res_white"])
    # Distinctive central vertical dark terracotta-red brick panel on West gable (`rx0`, exact `S16_facade` far-left!)
    _box_w(root, rx0 - 0.14, rx0 + 1.8, ry0 + 3.4, ry1 - 3.4, z_base, z_top - 0.3, p["res_red"])
    # Red brick vertical stair piers & white enclosed balcony bands along South lane facade (`ry0`)
    _box_w(root, rx0 - 0.18, rx1 + 0.18, ry0 - 0.18, ry1 + 0.18, z_top, z_top + 0.34, p["res_trim"])
    n_bays = 10
    dx_b = (rx1 - rx0 - 3.0) / n_bays
    for fi in range(n_fl):
        fz0 = z_base + fi * fh
        _box_w(root, rx0 - 0.08, rx1 + 0.08, ry0 - 0.10, ry1 + 0.10, fz0 + fh - 0.18, fz0 + fh, p["res_trim"])
        # West gable flanking windows on white plaster bands
        for wy_gw in (ry0 + 1.8, ry1 - 1.8):
            _quad_v_w(root, rx0 - 0.05, wy_gw + 0.75, rx0 - 0.05, wy_gw - 0.75, fz0 + 0.90, fz0 + 2.20, p["res_glass"])
        for bi in range(n_bays):
            bx_c = rx0 + 2.2 + (bi + 0.5) * dx_b
            if bi % 3 == 1:
                _box_w(root, bx_c - 0.8, bx_c + 0.8, ry0 - 0.16, ry0 + 0.2, fz0, fz0 + fh, p["res_red"])
            else:
                _box_w(root, bx_c - 1.35, bx_c + 1.35, ry0 - 0.38, ry0, fz0 + 0.10, fz0 + 1.05, p["res_white"])
                _quad_v_w(root, bx_c - 1.25, ry0 - 0.40, bx_c + 1.25, ry0 - 0.40, fz0 + 1.05, fz0 + 2.38, p["res_glass"])

    # Distant eastern slab down the E-W community lane (`S16_facade` deep gap between residential & supermarket!)
    _box_w(root, -5052.0, -5016.0, -11046.0, -11030.0, 0.15, 17.5, p["res_red"])
    _box_w(root, -5052.2, -5015.8, -11046.2, -11029.8, 17.5, 17.85, p["res_trim"])

    # Additional south & west neighborhood blocks inside F02 tile (`wy in [-11280, -11015]`)
    _box_w(root, -5112.0, -5068.0, -11138.0, -11108.0, 0.15, 16.8, p["res_white"])
    _box_w(root, -5108.0, -5058.0, -11168.0, -11150.0, 0.15, 17.2, p["res_red"])
    # West-side Heyi Xili market (`OSM w865293351` clipped strictly inside Y <= -11033.5) & residential blocks behind camera
    _box_w(root, -5354.0, -5312.0, -11077.5, -11034.0, 0.15, 8.2, p["mall_white"])
    _box_w(root, -5252.0, -5204.0, -11078.0, -11058.0, 0.15, 18.0, p["res_white"])
    _box_w(root, -5250.0, -5202.0, -11132.0, -11114.0, 0.15, 18.0, p["res_red"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_heyi_commercial_plaza(root, p)
    _build_1990s_residential_and_blocks(root, p)
