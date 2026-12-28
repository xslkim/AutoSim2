"""Arterial cross-section landmarks, transit bus shelters & west residential blocks for F05 `xingong` (`S17_axis`).

Strictly obeys `BJ06.md` & `BJ06-ports.md`:
  1. Models the 18-story high-rise residential apartment towers & white traditional-coping compound wall on the WEST
     side of Huaifang West Rd (`绿光小筑` / west residential skyline in `S17_axis` left!).
  2. Models the 3-bay stainless-steel transit bus stop shelters (`右侧公交候车亭`, explicitly modeled as surface bus shelters
     and NOT misidentified as subway exit close-ups, per `BJ06-ports.md`!) + green transit information kiosk + roadside
     neighborhood convenience pavilion (3 `beijing_assets.storefront.display(..., clear_depth=2.15)` bays, `0` blocked!)
     set back behind the east tree belt & white guardrails (`S17_axis` right!).
  3. Keeps Huaifang Wanda Plaza (`w705955724`) un-extruded inside `core` (avoiding cross-tile truncation at `X = -8000` or
     conflict translation toward `S17_facade`), delegating Wanda's single-load placement to `wanda_proposal.py`.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import HF_EAST_CX, HF_WEST_CX, OX, OY, W_CARRIAGE, interp_hf, w2l


def _palette(ir):
    return {
        "res_cream": ir.mat("XG_L_ResCream", "#ded8cc", kind="plain", rough=0.70),
        "res_terracotta": ir.mat("XG_L_ResTerracotta", "#8e5144", kind="plain", rough=0.74),
        "res_trim": ir.mat("XG_L_ResTrim", "#b4aea2", kind="plain", rough=0.76),
        "res_plinth": ir.mat("XG_L_ResPlinth", "#5a5854", kind="stone", rough=0.80),
        "res_glass": ir.mat("XG_L_ResGlass", "#374957", kind="facade_glass", rough=0.10),
        "wall_white": ir.mat("XG_L_CompoundWhite", "#e5e3dc", kind="plain", rough=0.68),
        "wall_cap": ir.mat("XG_L_CompoundGreyCap", "#4a4e54", kind="stone", rough=0.72),
        "shelter_inox": ir.mat("XG_L_ShelterInox", "#9aa1a8", kind="metal", rough=0.32, metal=0.72),
        "shelter_roof": ir.mat("XG_L_ShelterDarkRoof", "#43484e", kind="metal", rough=0.40, metal=0.52),
        "shelter_poster": ir.mat("XG_L_ShelterPoster", "#d8d5cc", kind="plain", rough=0.45, emit=0.18),
        "kiosk_green": ir.mat("XG_L_BusKioskGreen", "#3a7d54", kind="paint", rough=0.44),
        "pav_terracotta": ir.mat("XG_L_EastPavTerracotta", "#9b5642", kind="plain", rough=0.62),
        "pav_silver": ir.mat("XG_L_EastPavSilver", "#b8bfc7", kind="metal", rough=0.38, metal=0.52),
        "pav_glass": ir.mat("XG_L_EastPavGlass", "#4d6473", kind="facade_glass", rough=0.09),
        "shop_glass": ir.mat("XG_L_ShopClearGlass", "#3f5664", kind="glass", rough=0.07),
        "shop_wall": ir.mat("XG_L_ShopRearWall", "#37332f", kind="plain", rough=0.80),
        "shop_light": ir.mat("XG_L_ShopWarmLight", "#f2e1c2", kind="plain", rough=0.38, emit=0.52),
        "shop_shelf": ir.mat("XG_L_ShopShelf", "#c8beb0", kind="plain", rough=0.64),
        "canopy_teal": ir.mat("XG_L_AwningTeal", "#3d766e", kind="plain", rough=0.68),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-8999.0, min(wx0, wx1)) - OX
    xb = min(-8000.5, max(wx0, wx1)) - OX
    ya = max(-10999.5, min(wy0, wy1)) - OY
    yb = min(-10000.5, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_v_w(scope, wx0: float, wy0: float, wx1: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    x0, y0 = w2l(wx0, wy0)
    x1, y1 = w2l(wx1, wy1)
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_stainless_bus_shelter(root, p, wx: float, wy: float, face_west: bool = True):
    """3-bay arched-roof stainless-steel Beijing bus shelter (`S17_axis` prominent right foreground anchor!)."""
    lx, ly = w2l(wx, wy)
    yaw = (-math.pi * 0.5 + 0.115) if face_west else (math.pi * 0.5 + 0.115)
    s = root.child((lx, ly, 0.15), yaw)
    # 10.6 m long x 1.65 m deep curved-brow metal canopy + 4 paired stainless columns + 3 framed public-service lightboxes
    s.box((0.0, 0.0, 2.74), (10.6, 1.68, 0.12), p["shelter_roof"])
    s.box((0.0, -0.15, 2.82), (10.4, 1.25, 0.08), p["shelter_inox"])
    for px in (-4.8, -1.6, 1.6, 4.8):
        s.cylinder((px, 0.42, 0.0), (px, 0.42, 2.72), 0.065, p["shelter_inox"], 10)
        s.cylinder((px, -0.45, 2.52), (px, 0.42, 2.68), 0.038, p["shelter_inox"], 8)
    for bx, bw in ((-3.2, 2.75), (0.0, 2.15), (3.2, 2.75)):
        s.box((bx, 0.42, 1.44), (bw, 0.14, 1.76), p["shelter_inox"])
        s.box((bx, 0.34, 1.44), (bw - 0.22, 0.03, 1.54), p["shelter_poster"])
    # Green vertical transit route schedule totem (`绿色公交站牌亭`, `S17_axis` ahead of main shelter!)
    s.box((-7.6, 0.15, 1.32), (1.05, 0.24, 2.42), p["kiosk_green"])
    s.box((-7.6, 0.15, 2.32), (1.12, 0.30, 0.36), p["wall_white"])


def _build_highrise_residential_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, n_floors: int = 18):
    """Build 18-story cream & terracotta vertical-stripe high-rise residential slab (`S17_axis` left skyline!)."""
    fh = 2.95
    z_base = 3.20
    z_top = z_base + n_floors * fh
    _box_w(root, wx0, wx1, wy0, wy1, 0.14, z_base, p["res_plinth"])
    _box_w(root, wx0, wx1, wy0, wy1, z_base, z_top, p["res_cream"])
    # Vertical terracotta brick recessed bands on East & South facades (`S17_axis` upper-left tower detail!)
    xm, ym = 0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1)
    _box_w(root, wx1 - 1.2, wx1 + 0.08, wy0 + 3.2, wy1 - 3.2, z_base, z_top - 0.5, p["res_terracotta"])
    _box_w(root, xm - 3.5, xm + 3.5, wy0 - 0.08, wy0 + 1.2, z_base, z_top - 0.5, p["res_terracotta"])
    _box_w(root, wx0 - 0.20, wx1 + 0.20, wy0 - 0.20, wy1 + 0.20, z_top, z_top + 0.65, p["res_trim"])

    n_cx = max(4, int((wx1 - wx0) / 4.5))
    for fi in range(0, n_floors, 2):
        fz0 = z_base + fi * fh
        _box_w(root, wx0 - 0.08, wx1 + 0.08, wy0 - 0.08, wy1 + 0.08, fz0 + fh - 0.18, fz0 + fh, p["res_trim"])
        for ci in range(n_cx):
            cx_w = wx0 + 1.6 + (ci + 0.5) * ((wx1 - wx0 - 3.2) / n_cx)
            _quad_v_w(root, cx_w - 1.1, wy0 - 0.10, cx_w + 1.1, wy0 - 0.10, fz0 + 0.5, fz0 + 2.2, p["res_glass"])
        for wy_e in (wy0 + 1.8, ym, wy1 - 1.8):
            _quad_v_w(root, wx1 + 0.10, wy_e - 0.9, wx1 + 0.10, wy_e + 0.9, fz0 + 0.5, fz0 + 2.2, p["res_glass"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)

    # 1. West Side (`X < -8355`): White compound perimeter wall with grey coping (`S17_axis` left!) + 18-story residential towers
    for wy_w0, wy_w1 in ((-10980.0, -10735.0), (-10712.0, -10540.0)):
        n_seg = int((wy_w1 - wy_w0) / 16.0)
        for ks in range(n_seg):
            ya = wy_w0 + ks * ((wy_w1 - wy_w0) / n_seg)
            yb = wy_w0 + (ks + 1) * ((wy_w1 - wy_w0) / n_seg) - 0.2
            wx_wall = interp_hf(HF_WEST_CX, 0.5 * (ya + yb)) - 0.5 * W_CARRIAGE - 6.2
            _box_w(root, wx_wall - 0.36, wx_wall, ya, yb, 0.14, 2.85, p["wall_white"])
            _box_w(root, wx_wall - 0.48, wx_wall + 0.12, ya - 0.08, yb + 0.08, 2.85, 3.12, p["wall_cap"])
            for kp in (0.25, 0.75):
                yp = ya + kp * (yb - ya)
                _box_w(root, wx_wall + 0.02, wx_wall + 0.10, yp - 1.6, yp + 1.6, 1.05, 2.35, p["wall_cap"])

    # High-rise 18-story residential slabs aligned to OSM west residential parcel footprints (`S17_axis` left skyline!)
    for wx0, wx1, wy0, wy1, n_fl in (
        (-8448.0, -8392.0, -10852.0, -10834.0, 18),
        (-8456.0, -8398.0, -10796.0, -10778.0, 18),
        (-8462.0, -8404.0, -10700.0, -10682.0, 16),
        (-8468.0, -8410.0, -10612.0, -10594.0, 16),
        (-8442.0, -8388.0, -10972.0, -10954.0, 15),
    ):
        _build_highrise_residential_tower(root, p, wx0, wx1, wy0, wy1, n_floors=n_fl)

    # 2. Roadside Stainless-Steel Transit Bus Stop Shelters (`公交站棚断面`, `S17_axis` right!)
    wx_sh_e = interp_hf(HF_EAST_CX, -10862.0) + 0.5 * W_CARRIAGE + 1.55
    _build_stainless_bus_shelter(root, p, wx_sh_e, -10852.0, face_west=True)
    wx_sh_w = interp_hf(HF_WEST_CX, -10845.0) - 0.5 * W_CARRIAGE - 1.55
    _build_stainless_bus_shelter(root, p, wx_sh_w, -10845.0, face_west=False)

    # 3. East Roadside Transit-Transfer & Convenience Service Pavilion (`wx in [-8278, -8256], wy in [-10845, -10808]`)
    #    Sits west of the reserved Wanda `w705955724` boundary (`X = -8214`), providing the low terracotta/glass commercial
    #    backdrop & teal market canopy glimpsed behind the right tree belt in `S17_axis` without touching Wanda's disputed polygon!
    px0, px1 = -8278.0, -8256.0
    py0, py1 = -10846.0, -10808.0
    _box_w(root, px0 + 3.10, px1, py0, py1, 0.15, 4.40, p["shop_wall"])
    _box_w(root, px0, px1, py0, py1, 4.40, 9.60, p["pav_terracotta"])
    _box_w(root, px0 - 0.20, px1 + 0.20, py0 - 0.20, py1 + 0.20, 9.60, 11.40, p["pav_silver"])
    _quad_v_w(root, px0 + 0.28, py1 - 1.0, px0 + 0.28, py0 + 1.0, 0.20, 4.20, p["shop_glass"])
    _quad_v_w(root, px0 - 0.04, py1 - 2.0, px0 - 0.04, py0 + 2.0, 5.10, 9.10, p["pav_glass"])
    # Teal outdoor market/bicycle sun-awning in front of south courtyard (`S17_axis` far-right behind bus shelter!)
    _box_w(root, -8284.5, -8278.5, -10862.0, -10848.0, 2.75, 2.95, p["canopy_teal"])
    for cx_a in (-8284.2, -8278.8):
        for cy_a in (-10861.5, -10848.5):
            lx_a, ly_a = w2l(cx_a, cy_a)
            root.cylinder((lx_a, ly_a, 0.15), (lx_a, ly_a, 2.75), 0.045, p["shelter_inox"], 6)

    tones = (p["pav_terracotta"], p["pav_silver"], p["kiosk_green"], p["wall_white"])
    for bi in range(3):
        by_c = py0 + 7.0 + bi * 11.5
        dx_l, dy_l = w2l(px0 + 0.56, by_c)
        storefront_display(
            root.child((dx_l, dy_l, 0.16), -math.pi * 0.5),
            3.20,
            bi + 1,
            p["shelter_roof"],
            p["shop_light"],
            p["shop_shelf"],
            tones,
            clear_depth=2.15,
        )

    # 4. North-of-Huaifang-South-Rd Residential Apartment Blocks (`OSM w1467917211 / w1467917222 / w1467917214`, `Y in [-10700, -10580]`)
    for bx0, bx1, by0, by1 in (
        (-8085.0, -8042.0, -10700.5, -10685.0),
        (-8084.0, -8054.5, -10636.5, -10622.0),
        (-8084.0, -8054.8, -10583.4, -10569.0),
        (-8053.0, -8023.6, -10611.9, -10597.0),
    ):
        _build_highrise_residential_tower(root, p, bx0, bx1, by0, by1, n_floors=11)
