"""Modern business-park office towers & street forecourts for F03 `fengke` (`S18_axis`, 2019-02).

Strictly obeys `BJ06-ports.md` & `BJ06-capture.md`:
  - Never extrudes underground subway station `w126858727` (`layer = -2`).
  - Models the distinct tower spacing, curtain-wall rhythms, and street forecourts directly visible in `S18_axis`:
    1. East Side (`X > -14093`, Jinfeng / Noble modern vertical-fin office towers):
       - Foreground-right stepped stone-fin office wing (`wy in [-9550, -9510]`).
       - Hero 10-story vertical stone-fin office building (`wy in [-9496, -9444], wx in [-14086, -14034], Z = 39.5 m`)
         with crisp light-stone vertical mullions, recessed dark glazing, wide dark-blue 2F/3F corporate banner board,
         landscaped pine forecourt lawn, and 3 ground-floor lobby showroom bays (`storefront.display(..., clear_depth=2.25)`).
       - North-east multi-wing cream-beige gridded headquarters complex (`wy in [-9385, -9220], Z = 44..52 m`).
    2. West Side (`X < -14149`, Hanwei International glass-box tower cluster):
       - Roadside dark-purple temporary construction hoarding & green dust-mesh earth mound (`wy in [-9508, -9405]`).
       - Foreground-left ice-silver glass box office tower #W1 (`wy in [-9526, -9490], Z = 42.0 m`).
       - Midground-left dark charcoal-blue glass cube office tower #W2 (`wy in [-9465, -9425], Z = 38.5 m`).
       - Far-left 22-story horizontal-banded high-rise landmark slab #W3 (`wy in [-9325, -9250], Z = 76.0 m`).
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, w2l


def _palette(ir):
    return {
        "fin_stone": ir.mat("FK_L_FinLightStone", "#cfccc4", kind="stone", rough=0.56),
        "fin_trim": ir.mat("FK_L_FinDarkTrim", "#3b4047", kind="metal", rough=0.38, metal=0.45),
        "office_glass_dk": ir.mat("FK_L_OfficeDarkGlass", "#212e3a", kind="facade_glass", rough=0.07),
        "cube_glass_ice": ir.mat("FK_L_IceSilverGlass", "#677987", kind="facade_glass", rough=0.06, metal=0.32),
        "cube_glass_char": ir.mat("FK_L_CharcoalGlass", "#1e2933", kind="facade_glass", rough=0.06, metal=0.28),
        "cube_mullion": ir.mat("FK_L_SilverMullion", "#aeb5bc", kind="metal", rough=0.32, metal=0.62),
        "hq_beige": ir.mat("FK_L_HqCreamStone", "#d4cbbe", kind="stone", rough=0.66),
        "hq_beige_dk": ir.mat("FK_L_HqWarmShadow", "#9c9386", kind="stone", rough=0.72),
        "banner_navy": ir.mat("FK_L_BannerNavy", "#23345c", kind="paint", rough=0.44),
        "banner_white": ir.mat("FK_L_BannerWhite", "#e8ecf2", kind="paint", rough=0.38),
        "hoard_purple": ir.mat("FK_L_HoardPurple", "#38293a", kind="paint", rough=0.62),
        "mesh_green": ir.mat("FK_L_DustMeshGreen", "#3e6e53", kind="plain", rough=0.84),
        "earth_soil": ir.mat("FK_L_MoundSoil", "#594b3b", kind="plain", rough=0.92),
        "lawn_turf": ir.mat("FK_L_ForecourtTurf", "#7e7657", kind="plain", rough=0.88),
        "plinth_granite": ir.mat("FK_L_PlinthGranite", "#56585c", kind="stone", rough=0.74),
        "lobby_glass": ir.mat("FK_L_LobbyClearGlass", "#3f5563", kind="glass", rough=0.07),
        "lobby_wall": ir.mat("FK_L_LobbyInteriorWall", "#343230", kind="plain", rough=0.78),
        "lobby_light": ir.mat("FK_L_LobbyWarmLight", "#f2e2c6", kind="plain", rough=0.38, emit=0.52),
        "lobby_shelf": ir.mat("FK_L_LobbyDeskStone", "#c5bdb0", kind="plain", rough=0.60),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-14999.0, min(wx0, wx1)) - OX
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


def _build_vertical_fin_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float, with_banner: bool = False, shop_base: int = 0):
    """Build signature Fengke Rd East modern office tower with dense light-stone vertical fins (`S18_axis` right!)."""
    z_pod = 4.60
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, 0.55, p["plinth_granite"])
    if shop_base > 0:
        # Recessed ground-floor lobby core 3.2 m behind `wx0` so 3 `storefront.display` bays are 100% clear!
        _box_w(root, wx0 + 3.20, wx1, wy0, wy1, 0.55, z_pod, p["lobby_wall"])
        _box_w(root, wx0, wx0 + 3.20, wy0, wy1, z_pod - 0.25, z_pod, p["plinth_granite"])
        _quad_v_w(root, wx0 + 0.30, wy1 - 1.2, wx0 + 0.30, wy0 + 1.2, 0.22, z_pod - 0.28, p["lobby_glass"])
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

    # Dark recessed glass curtain core (`Z = z_pod .. z_top - 1.1`) + stone cornice frame
    _box_w(root, wx0 + 0.40, wx1 - 0.40, wy0 + 0.40, wy1 - 0.40, z_pod, z_top - 0.9, p["office_glass_dk"])
    _box_w(root, wx0 - 0.15, wx1 + 0.15, wy0 - 0.15, wy1 + 0.15, z_top - 0.9, z_top, p["fin_stone"])

    # Dense vertical light-stone fins along West (`wx0`) & South (`wy0`) facades (`竖框幕墙`, `S18_axis` right!)
    n_fins_y = max(6, int((wy1 - wy0) / 2.35))
    for kf in range(n_fins_y + 1):
        fy = wy0 + kf * ((wy1 - wy0) / n_fins_y)
        z_lo = 0.55 if (kf in (0, n_fins_y) or kf % 4 == 0) else z_pod
        _box_w(root, wx0 - 0.12, wx0 + 0.48, fy - 0.22, fy + 0.22, z_lo, z_top - 0.85, p["fin_stone"])
    n_fins_x = max(6, int((wx1 - wx0) / 2.45))
    for kf in range(n_fins_x + 1):
        fx = wx0 + kf * ((wx1 - wx0) / n_fins_x)
        _box_w(root, fx - 0.22, fx + 0.22, wy0 - 0.12, wy0 + 0.48, z_pod, z_top - 0.85, p["fin_stone"])

    # Horizontal floor spandrel bands recessed behind the vertical stone fins
    n_fl = max(4, int((z_top - z_pod) / 3.8))
    fh = (z_top - 0.9 - z_pod) / n_fl
    for fi in range(1, n_fl):
        fz = z_pod + fi * fh
        _box_w(root, wx0 + 0.22, wx1 - 0.22, wy0 + 0.22, wy1 - 0.22, fz - 0.16, fz + 0.16, p["fin_trim"])

    if with_banner:
        # Wide dark-navy 2F/3F corporate banner frame on the West street-facing facade (`S18_axis` right!)
        by_a, by_b = wy0 + 5.5, wy1 - 7.5
        _box_w(root, wx0 - 0.34, wx0 - 0.14, by_a, by_b, 6.20, 13.40, p["fin_stone"])
        _box_w(root, wx0 - 0.42, wx0 - 0.30, by_a + 0.6, by_b - 0.6, 6.70, 12.90, p["banner_navy"])
        bx_l, by_l = w2l(wx0 - 0.44, 0.5 * (by_a + by_b))
        root.text_3d("科技创新 · 智慧园区商务中心", (bx_l, by_l, 9.80), 0.72, p["banner_white"], local_yaw=-math.pi * 0.5, max_width=(by_b - by_a - 3.0), bold=True, depth=0.05)


def _build_glass_cube_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float, glass_mat: int):
    """Build West-side sleek all-glass curtain-wall office cube with silver aluminum mullion grid (`S18_axis` left!)."""
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, 0.60, p["plinth_granite"])
    _box_w(root, wx0 + 0.08, wx1 - 0.08, wy0 + 0.08, wy1 - 0.08, 0.60, z_top, glass_mat)
    _box_w(root, wx0, wx1, wy0, wy1, z_top - 0.35, z_top + 0.15, p["cube_mullion"])

    for ky in range(int((wy1 - wy0) / 3.0) + 1):
        my = wy0 + ky * ((wy1 - wy0) / max(1, int((wy1 - wy0) / 3.0)))
        _box_w(root, wx1 - 0.16, wx1 + 0.04, my - 0.07, my + 0.07, 0.60, z_top, p["cube_mullion"])
    for kx in range(int((wx1 - wx0) / 3.0) + 1):
        mx = wx0 + kx * ((wx1 - wx0) / max(1, int((wx1 - wx0) / 3.0)))
        _box_w(root, mx - 0.07, mx + 0.07, wy0 - 0.04, wy0 + 0.16, 0.60, z_top, p["cube_mullion"])
    n_fl = max(5, int(z_top / 3.9))
    for fi in range(1, n_fl):
        fz = fi * (z_top / n_fl)
        _box_w(root, wx0 - 0.02, wx1 + 0.02, wy0 - 0.02, wy1 + 0.02, fz - 0.09, fz + 0.09, p["cube_mullion"])


def _build_gridded_hq_block(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float):
    """Build cream-beige stone-grid high-rise headquarters complex (`S18_axis` right-center horizon!)."""
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, z_top, p["hq_beige"])
    _box_w(root, wx0 - 0.2, wx1 + 0.2, wy0 - 0.2, wy1 + 0.2, z_top, z_top + 0.55, p["hq_beige_dk"])
    n_fl = max(6, int(z_top / 3.7))
    fh = (z_top - 3.6) / n_fl
    n_cx = max(5, int((wx1 - wx0) / 4.2))
    n_cy = max(5, int((wy1 - wy0) / 4.2))
    for fi in range(n_fl):
        gz0, gz1 = 3.6 + fi * fh + 0.5, 3.6 + (fi + 1) * fh - 0.5
        if fi % 2 == 0:
            for ci in range(n_cy):
                ya = wy0 + 1.2 + ci * ((wy1 - wy0 - 2.4) / n_cy)
                yb = ya + 0.62 * ((wy1 - wy0 - 2.4) / n_cy)
                _quad_v_w(root, wx0 - 0.05, yb, wx0 - 0.05, ya, gz0, gz1, p["office_glass_dk"])
            for ci in range(n_cx):
                xa = wx0 + 1.2 + ci * ((wx1 - wx0 - 2.4) / n_cx)
                xb = xa + 0.62 * ((wx1 - wx0 - 2.4) / n_cx)
                _quad_v_w(root, xa, wy0 - 0.05, xb, wy0 - 0.05, gz0, gz1, p["office_glass_dk"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)

    # 1. East Side (`X > -14096`): Landscaped forecourt lawn + Jinfeng / Noble vertical-fin office buildings (`S18_axis` right!)
    _box_w(root, -14096.5, -14030.0, -9555.0, -9432.0, 0.14, 0.22, p["lawn_turf"])
    # Immediate right-edge office wing (`wy in [-9548, -9508]`, visible at far-right edge of `S18_axis`!)
    _build_vertical_fin_tower(root, p, -14084.0, -14032.0, -9548.0, -9508.0, z_top=41.0, with_banner=False, shop_base=0)
    # Hero 10-story vertical-fin office building with dark-navy banner (`wy in [-9496, -9444]`, `S18_axis` prominent right!)
    _build_vertical_fin_tower(root, p, -14084.0, -14030.0, -9496.0, -9444.0, z_top=39.5, with_banner=True, shop_base=1)

    # Receding North-East cream-beige gridded headquarters towers (`wy in [-9385, -9190]`, `S18_axis` right-center horizon!)
    _build_gridded_hq_block(root, p, -14078.0, -14012.0, -9382.0, -9348.0, z_top=38.0)
    _build_gridded_hq_block(root, p, -14075.0, -14008.0, -9322.0, -9272.0, z_top=48.0)
    _build_gridded_hq_block(root, p, -14038.0, -14003.0, -9256.0, -9202.0, z_top=52.0)

    # 2. West Side (`X < -14149`): Roadside purple hoarding & green dust-mesh earth mound + Hanwei glass-box towers (`S18_axis` left!)
    _box_w(root, -14154.0, -14151.0, -9512.0, -9395.0, 0.15, 2.55, p["hoard_purple"])
    for idx_m, (my0, my1, mh) in enumerate(((-9512.0, -9488.0, 4.4), (-9488.0, -9458.0, 5.1), (-9458.0, -9422.0, 3.8))):
        _box_w(root, -14166.0, -14153.5, my0, my1, 0.15, mh - 0.35, p["earth_soil"])
        _box_w(root, -14164.5, -14153.2, my0 + 0.4, my1 - 0.4, mh - 1.4, mh, p["mesh_green"] if idx_m < 2 else p["earth_soil"])

    # Foreground-left ice-silver glass box tower #W1 (`wy in [-9526, -9490]`, left edge of `S18_axis`!)
    _build_glass_cube_tower(root, p, -14218.0, -14168.0, -9526.0, -9490.0, z_top=43.0, glass_mat=p["cube_glass_ice"])
    # Midground-left dark charcoal-blue glass cube tower #W2 (`wy in [-9466, -9426]`, left-center of `S18_axis`!)
    _build_glass_cube_tower(root, p, -14216.0, -14166.0, -9466.0, -9426.0, z_top=38.5, glass_mat=p["cube_glass_char"])
    # Mid-far dark podium (`wy in [-9408, -9356]`) & Tall 22-story landmark tower #W3 (`wy in [-9325, -9265], Z = 76.0 m`!)
    _build_glass_cube_tower(root, p, -14222.0, -14164.0, -9408.0, -9356.0, z_top=19.5, glass_mat=p["cube_glass_char"])
    _build_glass_cube_tower(root, p, -14218.0, -14162.0, -9324.0, -9268.0, z_top=76.0, glass_mat=p["cube_glass_ice"])

    # 3. Southern Fengke / Waihuan West Rd Business Park Blocks (`wy in [-9965, -9700]`, framing the real Waihuan T-junction!)
    for bx0, bx1, by0, by1, bh in (
        (-14250.0, -14198.0, -9957.0, -9924.0, 26.5),
        (-14258.0, -14177.0, -9862.0, -9834.0, 28.0),
        (-14238.0, -14187.0, -9784.0, -9752.0, 26.5),
        (-14038.0, -14002.0, -9858.0, -9752.0, 32.0),
        (-14670.0, -14630.0, -9866.0, -9837.0, 25.0),
        (-14492.0, -14452.0, -9870.0, -9841.0, 25.0),
    ):
        _build_gridded_hq_block(root, p, bx0, bx1, by0, by1, z_top=bh)
