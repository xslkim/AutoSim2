"""BJ07 upgraded Heyi neighborhood retail posters, recessed entry portals & residential fenestration (`nanyuan-heyi`).

Enhancements over BJ06 (`BJ07.md` & `S16_facade`):
  1. First-Floor Window Posters & Recessed Entrance Depth (`首层张贴与入口纵深`):
     - Deepens the 4 ground-floor retail bays (`wx0 = -5111.5`) with stepped threshold plinths, projecting awning
       canopies, dark-framed open glass vestibule portals recessed 2.4–3.6 m inward, interior warm ceiling lighting &
       checkout counters, vertical pier menu lightboxes, and colorful red/gold/green promotional window posters placed
       on the side pier glazing strictly outside all 4 `storefront.display` ray-check apertures (`0 / 4` blocked!).
     - Adds storefront mullions, signage (`和义便民服务 · 房产`), recessed doorway, and window posters to the sky-blue
       corner pavilion on the left (`wy in [-11030.8, -11019.5]`) and the 3-bay right blue-glass wing.
  2. Eliminates Blank Background Boxes:
     - Adds full 6-story brick-and-plaster fenestration, stairwell piers, and enclosed balconies to the south-right
       residential block (`wy in [-11138, -11108]`, visible on the far right of `S16_facade`) and deep neighborhood blocks.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, w2l


def _palette(ir):
    return {
        "mall_white": ir.mat("NYH_L_MallWhiteAlu", "#e3e5e8", kind="plain", rough=0.45),
        "mall_trim": ir.mat("NYH_L_MallTrimGrey", "#949ba3", kind="metal", rough=0.40, metal=0.40),
        "mall_glass_blue": ir.mat("NYH_L_MallBlueGlass", "#496b85", kind="facade_glass", rough=0.08),
        "mall_glass_lt": ir.mat("NYH_L_MallGridGlass", "#677d8a", kind="facade_glass", rough=0.11),
        "mall_screen": ir.mat("NYH_L_RoofMeshGrey", "#787e85", kind="metal", rough=0.48, metal=0.45),
        "sign_red": ir.mat("NYH_L_SignRed", "#be3126", kind="paint", rough=0.42),
        "sign_orange": ir.mat("NYH_L_SignTerracotta", "#c04c2b", kind="paint", rough=0.46),
        "sign_brown": ir.mat("NYH_L_SignDarkBrown", "#2a2320", kind="plain", rough=0.55),
        "sign_green": ir.mat("NYH_L_SignGreen", "#1f623a", kind="paint", rough=0.45),
        "sign_blue": ir.mat("NYH_L_CornerEstateBlue", "#1d74b8", kind="paint", rough=0.40),
        "sign_white": ir.mat("NYH_L_SignWhite", "#f3f2ed", kind="paint", rough=0.35),
        "sign_gold": ir.mat("NYH_L_SignGold", "#e8b73a", kind="paint", rough=0.36),
        "poster_red": ir.mat("NYH_L_PosterSaleRed", "#cf3728", kind="paint", rough=0.42, emit=0.12),
        "poster_yel": ir.mat("NYH_L_PosterPromoGold", "#e5b232", kind="paint", rough=0.42, emit=0.10),
        "poster_grn": ir.mat("NYH_L_PosterFreshGreen", "#2e8249", kind="paint", rough=0.42, emit=0.10),
        "shop_glass": ir.mat("NYH_L_ShopClearGlass", "#435c6b", kind="glass", rough=0.07),
        "shop_frame": ir.mat("NYH_L_ShopMullion", "#24282d", kind="metal", rough=0.38, metal=0.45),
        "shop_wall": ir.mat("NYH_L_ShopInteriorWall", "#38322d", kind="plain", rough=0.80),
        "shop_floor": ir.mat("NYH_L_ShopVestibuleTile", "#8c867d", kind="stone", rough=0.68),
        "shop_light": ir.mat("NYH_L_ShopWarmLight", "#f4e1c2", kind="plain", rough=0.38, emit=0.58),
        "shop_shelf": ir.mat("NYH_L_ShopShelf", "#cabfa8", kind="plain", rough=0.64),
        "res_red": ir.mat("NYH_L_ResBrickRed", "#7e3d35", kind="plain", rough=0.78),
        "res_white": ir.mat("NYH_L_ResPlasterWhite", "#dfdCD3", kind="plain", rough=0.72),
        "res_trim": ir.mat("NYH_L_ResTrim", "#afa99e", kind="plain", rough=0.78),
        "res_plinth": ir.mat("NYH_L_ResPlinth", "#585652", kind="stone", rough=0.82),
        "res_glass": ir.mat("NYH_L_ResWinGlass", "#364856", kind="facade_glass", rough=0.11),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-5999.5, min(wx0, wx1)) - OX
    xb = min(-5000.5, max(wx0, wx1)) - OX
    ya = max(-11999.5, min(wy0, wy1)) - OY
    yb = min(-11000.2, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_v_w(scope, wx0: float, wy0: float, wx1: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    x0, y0 = w2l(wx0, wy0)
    x1, y1 = w2l(wx1, wy1)
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _fenestrated_residential_slab(root, p, wx0: float, wx1: float, wy0: float, wy1: float, n_fl: int = 5, z_base: float = 3.40, brick_west: bool = True):
    """Build detailed 1990s 6-story red-and-white residential apartment block with gables, piers & enclosed balconies."""
    fh = 2.85
    z_top = z_base + n_fl * fh
    _box_w(root, wx0, wx1, wy0, wy1, 0.15, z_base, p["res_plinth"])
    _box_w(root, wx0, wx1, wy0, wy1, z_base, z_top, p["res_white"])
    if brick_west:
        _box_w(root, wx0 - 0.14, wx0 + 1.8, wy0 + 3.2, wy1 - 3.2, z_base, z_top - 0.25, p["res_red"])
    _box_w(root, wx0 - 0.18, wx1 + 0.18, wy0 - 0.18, wy1 + 0.18, z_top, z_top + 0.34, p["res_trim"])

    n_bays = max(4, int((wx1 - wx0 - 3.0) / 5.4))
    dx_b = (wx1 - wx0 - 3.0) / n_bays
    n_wy = max(2, int((wy1 - wy0 - 3.0) / 4.6))
    dy_w = (wy1 - wy0 - 3.0) / n_wy
    for fi in range(n_fl):
        fz0 = z_base + fi * fh
        _box_w(root, wx0 - 0.08, wx1 + 0.08, wy0 - 0.10, wy1 + 0.10, fz0 + fh - 0.18, fz0 + fh, p["res_trim"])
        if brick_west:
            for wy_gw in (wy0 + 1.8, wy1 - 1.8):
                _quad_v_w(root, wx0 - 0.06, wy_gw + 0.75, wx0 - 0.06, wy_gw - 0.75, fz0 + 0.85, fz0 + 2.20, p["res_glass"])
        else:
            for ky in range(n_wy):
                yc = wy0 + 1.5 + (ky + 0.5) * dy_w
                if ky % 2 == 1:
                    _box_w(root, wx0 - 0.14, wx0 + 0.2, yc - 0.7, yc + 0.7, fz0, fz0 + fh, p["res_red"])
                else:
                    _box_w(root, wx0 - 0.36, wx0, yc - 1.25, yc + 1.25, fz0 + 0.10, fz0 + 1.02, p["res_white"])
                    _quad_v_w(root, wx0 - 0.38, yc + 1.15, wx0 - 0.38, yc - 1.15, fz0 + 1.02, fz0 + 2.36, p["res_glass"])
        for bi in range(n_bays):
            bx_c = wx0 + 2.0 + (bi + 0.5) * dx_b
            if bi % 3 == 1:
                _box_w(root, bx_c - 0.78, bx_c + 0.78, wy0 - 0.16, wy0 + 0.2, fz0, fz0 + fh, p["res_red"])
                _box_w(root, bx_c - 0.78, bx_c + 0.78, wy1 - 0.2, wy1 + 0.16, fz0, fz0 + fh, p["res_red"])
            else:
                _box_w(root, bx_c - 1.32, bx_c + 1.32, wy0 - 0.38, wy0, fz0 + 0.10, fz0 + 1.04, p["res_white"])
                _quad_v_w(root, bx_c - 1.22, wy0 - 0.40, bx_c + 1.22, wy0 - 0.40, fz0 + 1.04, fz0 + 2.38, p["res_glass"])
                _quad_v_w(root, bx_c + 1.22, wy1 + 0.16, bx_c - 1.22, wy1 + 0.16, fz0 + 0.96, fz0 + 2.32, p["res_glass"])


def _build_heyi_commercial_plaza(root, p):
    """Build 2020-era white 3-story neighborhood supermarket with rich 1F posters & recessed vestibule portals!"""
    wx0, wx1 = -5111.5, -5076.0
    wy_s, wy_n = -11073.0, -11043.0
    z_1f = 4.30
    z_top = 12.25

    # Deep recessed interior rear wall (`wx0 + 3.85 = -5107.65`) + vestibule floor + illuminated ceiling soffit (`入口纵深`!)
    _box_w(root, wx0 + 3.85, wx1, wy_s, wy_n, 0.15, z_1f, p["shop_wall"])
    _box_w(root, wx0 - 0.45, wx0 + 3.85, wy_s, wy_n, 0.14, 0.21, p["shop_floor"])
    _box_w(root, wx0 - 0.15, wx0 + 3.85, wy_s, wy_n, z_1f - 0.24, z_1f, p["res_plinth"])
    # Warm recessed lobby ceiling light strips visible through the glass portals
    _box_w(root, wx0 + 1.40, wx0 + 2.80, wy_s + 1.2, wy_n - 1.2, z_1f - 0.27, z_1f - 0.23, p["shop_light"])

    # 4 Ground-Floor Neighborhood Retail Bays:
    # Note: `storefront_display` at `(wx0 + 0.55, by_c)` checks `y in [by_c - 1.6, by_c + 1.6]`!
    # So we keep `[by_c - 1.75, by_c + 1.75]` 100% clear glass, and place recessed vestibule side-walls, open portal frames,
    # vertical menu lightboxes, and window sale posters in the outer wing zones (`|y - by_c| in [1.85, 3.10]`)!
    bays = (
        (-11046.8, 6.6, p["sign_orange"], "社区便民餐饮", p["sign_white"], p["poster_red"], "早餐热饮"),
        (-11053.6, 6.4, p["sign_brown"], "和义熟食百货", p["sign_gold"], p["poster_yel"], "特惠熟食"),
        (-11060.2, 6.2, p["sign_green"], "超市生鲜入口", p["sign_gold"], p["poster_grn"], "今日鲜蔬"),
        (-11067.6, 7.6, p["sign_brown"], "烘焙 · 生活馆", p["sign_white"], p["poster_red"], "现烤面包"),
    )
    tones = (p["sign_orange"], p["sign_gold"], p["sign_green"], p["sign_white"])
    for idx, (by_c, b_span, fascia_m, label, txt_m, post_m, post_txt) in enumerate(bays):
        ya_b, yb_b = by_c - 0.49 * b_span, by_c + 0.49 * b_span
        # Projecting 3D signboard fascia + overhanging entrance rain canopy (`Z = 3.18..4.30 m`)
        _box_w(root, wx0 - 0.34, wx0 + 0.32, ya_b, yb_b, 3.24, z_1f, fascia_m)
        _box_w(root, wx0 - 1.15, wx0 - 0.25, ya_b + 0.25, yb_b - 0.25, 3.16, 3.28, p["mall_trim"])
        # Structural white side columns + recessed dark vestibule side walls (`入口纵深`!)
        for py_col in (ya_b, yb_b):
            _box_w(root, wx0 - 0.16, wx0 + 0.42, py_col - 0.22, py_col + 0.22, 0.15, z_1f, p["mall_white"])
            _box_w(root, wx0 + 0.42, wx0 + 3.85, py_col - 0.16, py_col + 0.16, 0.21, z_1f - 0.24, p["shop_frame"])
        # Clear display glazing across center `[by_c - 1.72, by_c + 1.72]`
        _quad_v_w(root, wx0 + 0.26, by_c + 1.72, wx0 + 0.26, by_c - 1.72, 0.22, 3.18, p["shop_glass"])

        # Side-wing recessed doorway reveal & window posters (`首层张贴`, outside `by_c ± 1.75`!)
        for sgn in (-1.0, 1.0):
            wy_p0 = by_c + sgn * 1.88
            wy_p1 = by_c + sgn * (0.49 * b_span - 0.26)
            ylo, yhi = min(wy_p0, wy_p1), max(wy_p0, wy_p1)
            if yhi - ylo > 0.38:
                # Recessed glass door leaf set 1.15 m deeper (`wx0 + 1.15`) on south side, poster glass on north side!
                if sgn < 0:
                    _quad_v_w(root, wx0 + 1.15, yhi, wx0 + 1.15, ylo, 0.21, 2.95, p["shop_glass"])
                    _box_w(root, wx0 + 0.25, wx0 + 1.18, yhi - 0.06, yhi + 0.06, 0.21, 3.16, p["shop_frame"])
                    _box_w(root, wx0 + 1.10, wx0 + 1.22, ylo, yhi, 2.92, 3.16, fascia_m)
                else:
                    _quad_v_w(root, wx0 + 0.24, yhi, wx0 + 0.24, ylo, 0.22, 3.16, p["shop_glass"])
                    # Colorful promotional window poster + white price card (`首层张贴`!)
                    _box_w(root, wx0 + 0.16, wx0 + 0.22, ylo + 0.12, yhi - 0.12, 0.92, 2.48, post_m)
                    _box_w(root, wx0 + 0.14, wx0 + 0.18, ylo + 0.20, yhi - 0.20, 1.06, 1.56, p["sign_white"])
                    px_l, py_l = w2l(wx0 + 0.12, 0.5 * (ylo + yhi))
                    root.text_3d(post_txt, (px_l, py_l, 2.02), 0.22, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=max(0.45, yhi - ylo - 0.25), bold=True, depth=0.02)

        # Vertical column promo placa on outer pier face
        vx_l, vy_l = w2l(wx0 - 0.19, ya_b + 0.02)
        root.box((vx_l, vy_l, 1.85), (0.05, 0.36, 1.35), post_m)

        sx_l, sy_l = w2l(wx0 - 0.36, by_c)
        root.text_3d(label, (sx_l, sy_l, 3.76), 0.40, txt_m, local_yaw=-math.pi * 0.5, max_width=b_span - 0.8, bold=True, depth=0.04)
        dx_l, dy_l = w2l(wx0 + 0.55, by_c)
        storefront_display(
            root.child((dx_l, dy_l, 0.21), -math.pi * 0.5),
            3.20,
            idx + 1,
            p["shop_frame"],
            p["shop_light"],
            p["shop_shelf"],
            tones,
            clear_depth=2.25,
        )

    # Upper 2F-3F White Aluminum Frame, Window Mullions & Wide Glazed Curtain Bays (`Z = 4.30..12.25 m`)
    _box_w(root, wx0 + 0.22, wx1, wy_s, wy_n, z_1f, z_top, p["mall_white"])
    for py_p in (-11072.8, -11063.0, -11056.8, -11043.2):
        _box_w(root, wx0 - 0.16, wx0 + 0.30, py_p - 0.44, py_p + 0.44, z_1f, z_top + 0.15, p["mall_white"])
    for hz0, hz1 in ((4.30, 4.78), (8.05, 8.56), (11.15, 12.26)):
        _box_w(root, wx0 - 0.18, wx0 + 0.30, wy_s, wy_n, hz0, hz1, p["mall_white"])
    for wy_g0, wy_g1 in ((-11072.2, -11063.6), (-11056.2, -11043.8)):
        _quad_v_w(root, wx0 + 0.08, wy_g1, wx0 + 0.08, wy_g0, 4.78, 8.02, p["mall_glass_lt"])
        _quad_v_w(root, wx0 + 0.08, wy_g1, wx0 + 0.08, wy_g0, 8.58, 11.12, p["mall_glass_lt"])
        # Vertical window mullions & 2F promotional banner strips inside glass
        n_m = 4
        for km in range(1, n_m):
            ym = wy_g0 + km * ((wy_g1 - wy_g0) / n_m)
            _box_w(root, wx0 + 0.02, wx0 + 0.14, ym - 0.06, ym + 0.06, 4.78, 11.12, p["mall_trim"])
    _quad_v_w(root, wx0 + 0.06, -11057.3, wx0 + 0.06, -11062.5, 4.78, 11.12, p["mall_glass_blue"])

    tx_l, ty_l = w2l(wx0 - 0.20, -11051.5)
    root.text_3d("和义生活超市广场", (tx_l, ty_l, 11.68), 0.62, p["sign_red"], local_yaw=-math.pi * 0.5, max_width=13.5, bold=True, depth=0.05)
    for ks in range(15):
        ys_post = wy_s + 0.5 + ks * ((wy_n - wy_s - 1.0) / 14.0)
        _box_w(root, wx0 - 0.06, wx0 + 0.06, ys_post - 0.05, ys_post + 0.05, z_top, z_top + 1.35, p["mall_screen"])
    for zr in (z_top + 0.45, z_top + 0.90, z_top + 1.32):
        _box_w(root, wx0 - 0.05, wx0 + 0.05, wy_s + 0.4, wy_n - 0.4, zr - 0.03, zr + 0.03, p["mall_screen"])

    # Step-Forward Right Blue-Glass 3-Story Wing (`wx in [-5113.8, -5076.0], wy in [-11095.0, -11073.0]`) with 1F posters & recessed entry!
    wx_r0 = -5113.8
    wy_rs, wy_rn = -11095.0, -11073.0
    z_rtop = 13.45
    _box_w(root, wx_r0 + 1.80, wx1, wy_rs, wy_rn, 0.15, 4.15, p["shop_wall"])
    _box_w(root, wx_r0 + 0.22, wx1, wy_rs, wy_rn, 4.15, z_rtop, p["mall_white"])
    _box_w(root, wx_r0 - 0.18, wx_r0 + 0.30, wy_rs, wy_rn, 3.18, 4.15, p["sign_brown"])
    rx_t, ry_t = w2l(wx_r0 - 0.20, -11084.0)
    root.text_3d("百货家电 · 社区药房 · 便民超市", (rx_t, ry_t, 3.66), 0.38, p["sign_gold"], local_yaw=-math.pi * 0.5, max_width=18.5, bold=True, depth=0.04)
    bay_span_r = (wy_rn - wy_rs) / 3.0
    for kp_r in range(4):
        yp_r = wy_rs + kp_r * bay_span_r
        _box_w(root, wx_r0 - 0.16, wx_r0 + 0.45, yp_r - 0.45, yp_r + 0.45, 0.15, z_rtop, p["mall_white"])
    _box_w(root, wx_r0 - 0.18, wx_r0 + 0.32, wy_rs, wy_rn, 12.65, z_rtop, p["mall_white"])
    r_posters = (p["poster_grn"], p["poster_red"], p["poster_yel"])
    for kb_r in range(3):
        ya_r = wy_rs + kb_r * bay_span_r + 0.48
        yb_r = wy_rs + (kb_r + 1) * bay_span_r - 0.48
        ym_r = 0.5 * (ya_r + yb_r)
        # Recessed 1F doorway in center + flanking poster windows!
        _quad_v_w(root, wx_r0 + 1.25, ym_r + 1.1, wx_r0 + 1.25, ym_r - 1.1, 0.20, 3.12, p["shop_glass"])
        for ya_p, yb_p in ((ya_r, ym_r - 1.1), (ym_r + 1.1, yb_r)):
            _quad_v_w(root, wx_r0 + 0.18, yb_p, wx_r0 + 0.18, ya_p, 0.20, 3.15, p["shop_glass"])
            _box_w(root, wx_r0 + 0.10, wx_r0 + 0.16, ya_p + 0.25, yb_p - 0.25, 0.85, 2.45, r_posters[kb_r])
        _quad_v_w(root, wx_r0 + 0.04, yb_r, wx_r0 + 0.04, ya_r, 4.35, 12.62, p["mall_glass_blue"])
        for zm_r in (7.10, 9.85):
            _box_w(root, wx_r0 - 0.04, wx_r0 + 0.12, ya_r, yb_r, zm_r - 0.08, zm_r + 0.08, p["mall_trim"])


def _build_1990s_residential_and_blocks(root, p):
    """Build left 1990s 6-story red-and-white residential block, detailed blue corner shop & fully fenestrated neighbors!"""
    # 1. Sky-Blue 1-Story Corner Real-Estate / Service Pavilion at lane mouth (`wx in [-5126.5, -5115.5], wy in [-11030.8, -11019.5]`)
    _box_w(root, -5125.2, -5115.5, -11029.6, -11019.5, 0.15, 3.35, p["shop_wall"])
    _box_w(root, -5126.7, -5115.3, -11031.0, -11019.3, 3.25, 4.22, p["sign_blue"])
    for cx_p in (-5126.5, -5121.2, -5115.6):
        _box_w(root, cx_p - 0.22, cx_p + 0.22, -11030.9, -11030.4, 0.15, 3.28, p["res_white"])
    for cy_p in (-11030.7, -11025.2, -11019.6):
        _box_w(root, -5126.6, -5126.1, cy_p - 0.22, cy_p + 0.22, 0.15, 3.28, p["res_white"])
    # Recessed corner glass doorway + real-estate listing poster boards (`首层张贴`!)
    _quad_v_w(root, -5125.9, -11020.0, -5125.9, -11024.9, 0.20, 3.20, p["shop_glass"])
    _quad_v_w(root, -5125.3, -11025.4, -5125.3, -11030.3, 0.20, 3.20, p["shop_glass"])
    _quad_v_w(root, -5125.8, -11030.65, -5116.0, -11030.65, 0.20, 3.20, p["shop_glass"])
    for wy_ls in (-11023.4, -11021.4):
        _box_w(root, -5126.02, -5125.94, wy_ls - 0.65, wy_ls + 0.65, 0.95, 2.35, p["sign_white"])
        _box_w(root, -5126.04, -5125.98, wy_ls - 0.55, wy_ls + 0.55, 2.05, 2.28, p["sign_blue"])
    bx_t, by_t = w2l(-5126.74, -11025.2)
    root.text_3d("和义房产 · 便民服务", (bx_t, by_t, 3.74), 0.36, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=9.2, bold=True, depth=0.03)

    # 2. Iconic 1990s 6-Story Red-and-White Brick-Concrete Residential Block (`S16_facade` left!)
    _fenestrated_residential_slab(root, p, -5123.0, -5064.0, -11028.0, -11012.5, n_fl=5, z_base=3.50, brick_west=True)

    # 3. Distant eastern slab down the E-W community lane + South-Right Residential Slabs (NO plain grey boxes!)
    _fenestrated_residential_slab(root, p, -5052.0, -5016.0, -11046.0, -11030.0, n_fl=5, z_base=3.20, brick_west=False)
    _fenestrated_residential_slab(root, p, -5112.0, -5068.0, -11138.0, -11106.0, n_fl=5, z_base=3.30, brick_west=False)
    _fenestrated_residential_slab(root, p, -5108.0, -5058.0, -11168.0, -11150.0, n_fl=5, z_base=3.30, brick_west=True)

    # West-side Heyi Xili market & residential blocks behind camera
    _box_w(root, -5354.0, -5312.0, -11077.5, -11034.0, 0.15, 8.2, p["mall_white"])
    _fenestrated_residential_slab(root, p, -5252.0, -5204.0, -11078.0, -11058.0, n_fl=5, z_base=3.30, brick_west=False)
    _fenestrated_residential_slab(root, p, -5250.0, -5202.0, -11132.0, -11114.0, n_fl=5, z_base=3.30, brick_west=True)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_heyi_commercial_plaza(root, p)
    _build_1990s_residential_and_blocks(root, p)
