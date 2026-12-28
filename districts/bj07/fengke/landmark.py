"""BJ07 upgraded office towers, articulated corner curtain walls & northern skyline closure for F03 `fengke`.

Enhancements over BJ06 (`BJ07.md`):
  1. Corner Curtain Walls (`转角幕墙`):
     - East Jinfeng / Noble vertical-fin towers (`#E0`, `#E1`) feature chamfered/recessed full-height glazed SW/NW
       corner curtain-wall bays with horizontal aluminum transoms and projecting ground-floor glass entrance canopies,
       while keeping all 3 ground-floor `storefront.display` showroom bays (`0 / 3` blocked) completely clear.
     - West Hanwei International glass-box towers (`#W1`, `#W2`) gain stepped recessed SE/NE glazed corner reveals,
       dark spandrel shadow-box bands, double-height lobby portals, and rooftop mechanical screen crowns.
  2. Mid- & Far-ground Tower Layering (`中远景塔楼层次`):
     - Tall 78 m landmark tower `#W3` (`wy in [-9326, -9266]`) upgraded to an L-shaped horizontal-ribbon spandrel
       high-rise with a 54 m companion wing and 22 m glazed corner atrium podium (`S18_axis` left horizon!).
     - North-East headquarters complex (`wy in [-9385, -9200]`) upgraded to full every-floor fenestration (fixing BJ06's
       every-other-floor blank bands), stepped street-wall podiums, and corner glass slots.
     - Far-north Fengke Rd skyline (`wy in [-9182, -9006]`) closed on both East and West sides with 46–68 m layered
       headquarters/commercial towers so the boulevard vanishing point has zero bare horizon gap.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, w2l


def _palette(ir):
    return {
        "fin_stone": ir.mat("FK_L_FinLightStone", "#cfccc4", kind="stone", rough=0.55),
        "fin_trim": ir.mat("FK_L_FinDarkTrim", "#383e46", kind="metal", rough=0.38, metal=0.46),
        "office_glass_dk": ir.mat("FK_L_OfficeDarkGlass", "#202d39", kind="facade_glass", rough=0.07),
        "corner_glass": ir.mat("FK_L_CornerCurtainGlass", "#334b5e", kind="facade_glass", rough=0.05, metal=0.26),
        "cube_glass_ice": ir.mat("FK_L_IceSilverGlass", "#667988", kind="facade_glass", rough=0.06, metal=0.32),
        "cube_glass_char": ir.mat("FK_L_CharcoalGlass", "#1d2833", kind="facade_glass", rough=0.06, metal=0.28),
        "spandrel_dk": ir.mat("FK_L_SpandrelShadow", "#182028", kind="metal", rough=0.34, metal=0.42),
        "ribbon_alum": ir.mat("FK_L_RibbonAlum", "#c9cfd5", kind="metal", rough=0.30, metal=0.58),
        "cube_mullion": ir.mat("FK_L_SilverMullion", "#aeb5bc", kind="metal", rough=0.32, metal=0.62),
        "hq_beige": ir.mat("FK_L_HqCreamStone", "#d4cbbe", kind="stone", rough=0.65),
        "hq_beige_dk": ir.mat("FK_L_HqWarmShadow", "#978e81", kind="stone", rough=0.72),
        "hq_terracotta": ir.mat("FK_L_HqWarmTerra", "#b59681", kind="stone", rough=0.68),
        "banner_navy": ir.mat("FK_L_BannerNavy", "#23345c", kind="paint", rough=0.44),
        "banner_white": ir.mat("FK_L_BannerWhite", "#e8ecf2", kind="paint", rough=0.38),
        "hoard_purple": ir.mat("FK_L_HoardPurple", "#38293a", kind="paint", rough=0.62),
        "hoard_frame": ir.mat("FK_L_HoardFrame", "#cfd3d8", kind="metal", rough=0.46, metal=0.35),
        "mesh_green": ir.mat("FK_L_DustMeshGreen", "#3e6e53", kind="plain", rough=0.84),
        "earth_soil": ir.mat("FK_L_MoundSoil", "#594b3b", kind="plain", rough=0.92),
        "lawn_turf": ir.mat("FK_L_ForecourtTurf", "#7e7657", kind="plain", rough=0.88),
        "plaza_stone": ir.mat("FK_L_ForecourtStone", "#9e9a92", kind="stone", rough=0.72),
        "plinth_granite": ir.mat("FK_L_PlinthGranite", "#55585c", kind="stone", rough=0.74),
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
    """East-side modern vertical-fin office tower with articulated SW/NW glazed corner curtain wall (`转角幕墙`)."""
    z_pod = 4.60
    corner_span = 6.20
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, 0.55, p["plinth_granite"])
    if shop_base > 0:
        # Keep ground-floor showroom bays (`wy0 + 9.0 + bi*11.5`) 100% clear (`clear_depth=2.25`, `0 / 3` blocked)!
        _box_w(root, wx0 + 3.25, wx1, wy0, wy1, 0.55, z_pod, p["lobby_wall"])
        _box_w(root, wx0, wx0 + 3.25, wy0, wy1, z_pod - 0.26, z_pod, p["plinth_granite"])
        _quad_v_w(root, wx0 + 0.30, wy1 - 1.2, wx0 + 0.30, wy0 + 1.2, 0.22, z_pod - 0.28, p["lobby_glass"])
        # High-mounted glass entrance canopy above Z = 4.62 m (above showroom clearance rays!)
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

    # Main recessed dark glass core + articulated SW & NW full-glass corner curtain-wall bays (`转角幕墙`)
    _box_w(root, wx0 + 0.42, wx1 - 0.40, wy0 + 0.42, wy1 - 0.42, z_pod, z_top - 0.9, p["office_glass_dk"])
    # SW & NW corner frameless/slim-mullion glass curtain-wall volumes flush to outer envelope
    _box_w(root, wx0 + 0.06, wx0 + corner_span, wy0 + 0.06, wy0 + corner_span, z_pod, z_top + 0.45, p["corner_glass"])
    _box_w(root, wx0 + 0.06, wx0 + corner_span, wy1 - corner_span, wy1 - 0.06, z_pod, z_top - 0.35, p["corner_glass"])
    # Rooftop stone cornice & setback mechanical penthouse
    _box_w(root, wx0 - 0.15, wx1 + 0.15, wy0 + corner_span - 0.2, wy1 - 0.15, z_top - 0.9, z_top, p["fin_stone"])
    _box_w(root, wx0 + 4.5, wx1 - 5.0, wy0 + 7.0, wy1 - 7.0, z_top, z_top + 2.8, p["fin_trim"])
    _box_w(root, wx0 + 4.2, wx1 - 4.7, wy0 + 6.7, wy1 - 6.7, z_top + 2.6, z_top + 3.05, p["fin_stone"])

    # Dense vertical light-stone fins along West & South facades (pausing across the SW/NW glazed corner curtain wall!)
    n_fins_y = max(6, int((wy1 - wy0) / 2.25))
    for kf in range(n_fins_y + 1):
        fy = wy0 + kf * ((wy1 - wy0) / n_fins_y)
        if fy < wy0 + corner_span - 0.2 or fy > wy1 - corner_span + 0.2:
            # Slim silver aluminum vertical mullions inside corner curtain wall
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

    # Horizontal floor spandrel bands + corner curtain-wall silver transoms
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


def _build_glass_cube_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float, glass_mat: int):
    """West-side Hanwei International curtain-wall tower with recessed glazed SE/NE corner notches & crown."""
    c_notch = 4.6
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, 0.60, p["plinth_granite"])
    # Main curtain-wall shaft + recessed bright corner glass notches at street-facing SE (`wx1, wy0`) & NE (`wx1, wy1`) corners
    _box_w(root, wx0 + 0.08, wx1 - 1.35, wy0 + 0.08, wy1 - 0.08, 0.60, z_top, glass_mat)
    _box_w(root, wx1 - 1.45, wx1 - 0.08, wy0 + c_notch, wy1 - c_notch, 0.60, z_top + 0.55, glass_mat)
    _box_w(root, wx1 - 2.20, wx1 - 0.95, wy0 + 0.25, wy0 + c_notch + 0.2, 0.60, z_top - 0.8, p["corner_glass"])
    _box_w(root, wx1 - 2.20, wx1 - 0.95, wy1 - c_notch - 0.2, wy1 - 0.25, 0.60, z_top - 0.8, p["corner_glass"])
    # Projecting East lobby portal canopy facing Fengke Rd
    mid_y = 0.5 * (wy0 + wy1)
    _box_w(root, wx1 - 0.10, wx1 + 2.20, mid_y - 4.8, mid_y + 4.8, 4.40, 4.75, p["ribbon_alum"])
    _box_w(root, wx1 - 0.10, wx1 + 1.80, mid_y - 4.2, mid_y + 4.2, 0.55, 4.40, p["lobby_glass"])

    # Rooftop aluminum crown + louver screen penthouse
    _box_w(root, wx0, wx1 - 1.25, wy0, wy1, z_top - 0.35, z_top + 0.22, p["ribbon_alum"])
    _box_w(root, wx1 - 1.50, wx1 + 0.05, wy0 + c_notch - 0.1, wy1 - c_notch + 0.1, z_top + 0.35, z_top + 0.85, p["ribbon_alum"])
    _box_w(root, wx0 + 4.5, wx1 - 5.5, wy0 + 5.5, wy1 - 5.5, z_top + 0.2, z_top + 2.6, p["spandrel_dk"])

    # Vertical silver aluminum mullions & horizontal dark spandrel shadow bands
    ny = max(4, int((wy1 - wy0 - 2 * c_notch) / 2.8))
    for ky in range(ny + 1):
        my = wy0 + c_notch + ky * ((wy1 - wy0 - 2 * c_notch) / ny)
        _box_w(root, wx1 - 0.22, wx1 + 0.04, my - 0.065, my + 0.065, 0.60, z_top + 0.55, p["cube_mullion"])
    nx = max(5, int((wx1 - wx0) / 2.9))
    for kx in range(nx + 1):
        mx = wx0 + kx * ((wx1 - wx0) / nx)
        _box_w(root, mx - 0.065, mx + 0.065, wy0 - 0.04, wy0 + 0.18, 0.60, z_top, p["cube_mullion"])
    n_fl = max(5, int(z_top / 3.85))
    for fi in range(1, n_fl):
        fz = fi * (z_top / n_fl)
        _box_w(root, wx0 + 0.02, wx1 - 0.02, wy0 + 0.02, wy1 - 0.02, fz - 0.24, fz + 0.12, p["spandrel_dk"])
        _box_w(root, wx0 - 0.03, wx1 + 0.03, wy0 - 0.03, wy1 + 0.03, fz + 0.10, fz + 0.22, p["cube_mullion"])


def _build_landmark_ribbon_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float):
    """Tall 78 m horizontal-ribbon curtain-wall landmark slab `#W3` + stepped 54 m wing & 20 m corner atrium (`S18_axis` left horizon!)."""
    # 1. Stepped street-front 20 m glazed corner podium (`wx1 .. wx1 + 10`)
    _box_w(root, wx1 - 2.0, wx1 + 10.5, wy0 - 8.0, wy0 + 18.0, 0.14, 19.8, p["cube_glass_char"])
    _box_w(root, wx1 - 2.2, wx1 + 10.7, wy0 - 8.2, wy0 + 18.2, 19.5, 20.2, p["ribbon_alum"])
    for fp in range(1, 5):
        _box_w(root, wx1 - 2.1, wx1 + 10.6, wy0 - 8.1, wy0 + 18.1, fp * 3.9 - 0.14, fp * 3.9 + 0.14, p["ribbon_alum"])

    # 2. Companion 54 m secondary wing (`wy1 - 4 .. wy1 + 22`) for layered skyline depth
    _box_w(root, wx0 + 6.0, wx1 + 3.0, wy1 - 2.0, wy1 + 22.0, 0.14, 54.0, p["office_glass_dk"])
    _box_w(root, wx0 + 5.8, wx1 + 3.2, wy1 - 2.2, wy1 + 22.2, 53.4, 54.6, p["ribbon_alum"])
    for fw in range(1, 14):
        z_w = fw * 3.85
        _box_w(root, wx0 + 5.85, wx1 + 3.15, wy1 - 2.1, wy1 + 22.1, z_w - 0.25, z_w + 0.25, p["ribbon_alum"])

    # 3. Main 78 m tall tower with crisp light-aluminum horizontal spandrel bands + SE corner glass reveal
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, z_top, p["office_glass_dk"])
    _box_w(root, wx1 - 5.8, wx1 + 0.35, wy0 - 0.35, wy0 + 7.5, 0.60, z_top + 1.4, p["corner_glass"])
    n_fl = 20
    fh = (z_top - 2.0) / n_fl
    for fi in range(1, n_fl + 1):
        fz = 2.0 + fi * fh
        _box_w(root, wx0 - 0.18, wx1 + 0.18, wy0 - 0.18, wy1 + 0.18, fz - 0.36, fz + 0.18, p["ribbon_alum"])
    # Architectural sky-crown frame
    _box_w(root, wx0 - 0.35, wx1 + 0.45, wy0 - 0.35, wy1 + 0.35, z_top, z_top + 1.6, p["ribbon_alum"])
    _box_w(root, wx0 + 5.0, wx1 - 4.0, wy0 + 6.0, wy1 - 6.0, z_top + 1.6, z_top + 4.8, p["spandrel_dk"])
    _box_w(root, wx0 + 4.6, wx1 - 3.6, wy0 + 5.6, wy1 - 5.6, z_top + 4.5, z_top + 5.2, p["ribbon_alum"])


def _build_gridded_hq_block(root, p, wx0: float, wx1: float, wy0: float, wy1: float, z_top: float, stone_key: str = "hq_beige", podium_h: float = 0.0):
    """Multi-story stone-grid HQ tower with EVERY-floor fenestration, corner glass curtain wall & optional podium."""
    stone_m = p[stone_key]
    if podium_h > 4.0:
        px0 = wx0 - 5.5 if wx0 > -14110.0 else wx0
        px1 = wx1 + 5.5 if wx0 < -14110.0 else wx1
        _box_w(root, px0, px1, wy0 - 3.0, wy1 + 3.0, 0.14, podium_h, stone_m)
        _box_w(root, px0 - 0.2, px1 + 0.2, wy0 - 3.2, wy1 + 3.2, podium_h - 0.35, podium_h + 0.25, p["hq_beige_dk"])
        _box_w(root, px0 + 0.4, px0 + 5.2, wy0 - 2.8, wy0 + 4.2, 0.55, podium_h - 0.35, p["corner_glass"])

    _box_w(root, wx0, wx1, wy0, wy1, 0.14, z_top, stone_m)
    _box_w(root, wx0 - 0.25, wx1 + 0.25, wy0 - 0.25, wy1 + 0.25, z_top - 0.2, z_top + 0.65, p["hq_beige_dk"])
    _box_w(root, wx0 + 3.5, wx1 - 3.5, wy0 + 3.5, wy1 - 3.5, z_top + 0.65, z_top + 2.8, p["hq_beige_dk"])

    # Corner vertical glass curtain-wall slot facing Fengke Rd (`转角幕墙`)
    face_west = wx0 > -14115.0
    cx_a, cx_b = (wx0 - 0.08, wx0 + 4.8) if face_west else (wx1 - 4.8, wx1 + 0.08)
    _box_w(root, cx_a, cx_b, wy0 - 0.08, wy0 + 5.2, 0.60, z_top - 0.3, p["corner_glass"])

    n_fl = max(5, int((z_top - 3.6) / 3.65))
    fh = (z_top - 4.0) / n_fl
    n_cx = max(5, int((wx1 - wx0) / 3.8))
    n_cy = max(5, int((wy1 - wy0) / 3.8))
    face_x = wx0 - 0.06 if face_west else wx1 + 0.06
    for fi in range(n_fl):
        gz0, gz1 = 3.8 + fi * fh + 0.42, 3.8 + (fi + 1) * fh - 0.48
        # Horizontal shadow cornice every 4th floor for architectural hierarchy
        if fi > 0 and fi % 4 == 0:
            _box_w(root, wx0 - 0.14, wx1 + 0.14, wy0 - 0.14, wy1 + 0.14, gz0 - 0.32, gz0 - 0.08, p["hq_beige_dk"])
        for ci in range(n_cy):
            ya = wy0 + 1.4 + ci * ((wy1 - wy0 - 2.8) / n_cy)
            yb = ya + 0.64 * ((wy1 - wy0 - 2.8) / n_cy)
            if ya < wy0 + 5.0:
                continue
            if face_west:
                _quad_v_w(root, face_x, yb, face_x, ya, gz0, gz1, p["office_glass_dk"])
            else:
                _quad_v_w(root, face_x, ya, face_x, yb, gz0, gz1, p["office_glass_dk"])
        for ci in range(n_cx):
            xa = wx0 + 1.4 + ci * ((wx1 - wx0 - 2.8) / n_cx)
            xb = xa + 0.64 * ((wx1 - wx0 - 2.8) / n_cx)
            if (face_west and xa < wx0 + 4.8) or ((not face_west) and xb > wx1 - 4.8):
                continue
            _quad_v_w(root, xa, wy0 - 0.06, xb, wy0 - 0.06, gz0, gz1, p["office_glass_dk"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)

    # 1. East Side (`X > -14096`): Forecourt lawn & stone entry + Jinfeng / Noble vertical-fin office buildings (`S18_axis` right!)
    _box_w(root, -14096.2, -14030.0, -9555.0, -9506.5, 0.14, 0.21, p["lawn_turf"])
    _box_w(root, -14096.2, -14030.0, -9497.5, -9441.8, 0.14, 0.21, p["lawn_turf"])
    _box_w(root, -14095.8, -14083.8, -9480.0, -9466.0, 0.14, 0.22, p["plaza_stone"])

    _build_vertical_fin_tower(root, p, -14084.0, -14032.0, -9548.0, -9508.0, z_top=41.5, with_banner=False, shop_base=0)
    _build_vertical_fin_tower(root, p, -14084.0, -14030.0, -9496.0, -9444.0, z_top=40.0, with_banner=True, shop_base=1)

    # 2. North-East Layered Headquarters Complex (`wy in [-9384, -9198]`, stepped podiums + full fenestration!)
    _build_gridded_hq_block(root, p, -14078.0, -14014.0, -9384.0, -9356.0, z_top=39.0, stone_key="hq_beige", podium_h=12.5)
    _build_gridded_hq_block(root, p, -14074.0, -14008.0, -9328.0, -9274.0, z_top=49.5, stone_key="hq_beige", podium_h=15.0)
    _build_gridded_hq_block(root, p, -14056.0, -14004.0, -9256.0, -9202.0, z_top=55.0, stone_key="hq_terracotta", podium_h=14.0)

    # 3. West Side (`X < -14149`): Detailed purple construction hoarding + Hanwei International curtain-wall towers (`S18_axis` left!)
    _box_w(root, -14154.0, -14151.2, -9512.0, -9395.0, 0.15, 2.55, p["hoard_purple"])
    _box_w(root, -14154.1, -14151.0, -9512.2, -9394.8, 2.50, 2.66, p["hoard_frame"])
    for wy_post in range(-9512, -9394, 6):
        _box_w(root, -14154.15, -14151.05, float(wy_post) - 0.10, float(wy_post) + 0.10, 0.15, 2.66, p["hoard_frame"])
    for idx_m, (my0, my1, mh) in enumerate(((-9512.0, -9488.0, 4.4), (-9488.0, -9458.0, 5.1), (-9458.0, -9422.0, 3.8))):
        _box_w(root, -14166.0, -14153.5, my0, my1, 0.15, mh - 0.35, p["earth_soil"])
        _box_w(root, -14164.5, -14153.2, my0 + 0.4, my1 - 0.4, mh - 1.4, mh, p["mesh_green"] if idx_m < 2 else p["earth_soil"])

    _build_glass_cube_tower(root, p, -14218.0, -14168.0, -9526.0, -9490.0, z_top=43.5, glass_mat=p["cube_glass_ice"])
    _build_glass_cube_tower(root, p, -14216.0, -14166.0, -9466.0, -9426.0, z_top=39.5, glass_mat=p["cube_glass_char"])
    _build_glass_cube_tower(root, p, -14222.0, -14164.0, -9408.0, -9364.0, z_top=21.0, glass_mat=p["cube_glass_char"])
    _build_landmark_ribbon_tower(root, p, -14220.0, -14164.0, -9326.0, -9268.0, z_top=78.0)

    # 4. Far-North Skyline Closure (`wy in [-9182, -9006]` on both East & West of Fengke Rd — closes empty boulevard horizon!)
    _build_gridded_hq_block(root, p, -14072.0, -14010.0, -9178.0, -9122.0, z_top=52.0, stone_key="hq_beige", podium_h=14.0)
    _build_gridded_hq_block(root, p, -14068.0, -14006.0, -9096.0, -9012.0, z_top=64.0, stone_key="hq_terracotta", podium_h=16.0)
    _build_glass_cube_tower(root, p, -14216.0, -14154.0, -9188.0, -9132.0, z_top=58.0, glass_mat=p["cube_glass_char"])
    _build_gridded_hq_block(root, p, -14212.0, -14148.0, -9104.0, -9014.0, z_top=66.0, stone_key="hq_beige", podium_h=16.5)

    # 5. Southern Fengke / Waihuan West Rd Business Park Blocks (`wy in [-9965, -9700]`, framing real Waihuan T-junction!)
    for bx0, bx1, by0, by1, bh in (
        (-14250.0, -14196.0, -9957.0, -9922.0, 28.0),
        (-14258.0, -14175.0, -9862.0, -9832.0, 30.0),
        (-14238.0, -14185.0, -9784.0, -9750.0, 27.5),
        (-14042.0, -14004.0, -9858.0, -9752.0, 34.0),
        (-14670.0, -14630.0, -9866.0, -9837.0, 26.0),
        (-14492.0, -14452.0, -9870.0, -9841.0, 26.0),
        (-14860.0, -14810.0, -9862.0, -9832.0, 25.5),
    ):
        _build_gridded_hq_block(root, p, bx0, bx1, by0, by1, z_top=bh)
