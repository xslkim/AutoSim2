"""BJ09 C13 `jinchan` landmarks — Overpass, Happy Valley, South Parking Entrance & Northward Red Coaster / Wonder Mountain Vista (`C13-JN`).

BJ09 revisions:
  1. Preserves Happy Valley Mediterranean 3-arch pedestrian overpass (`yc = 495.8`), entrance colonnade,
     3 `storefront.display` bays (`0/3` blocked), and north `Y = -5000` 4-lane clearance.
  2. Removes the view-blocking salmon box at `(-368, 275)` and models the open **Happy Valley South Surface
     Parking Lot Entrance** (`lx in [-355, -324], ly in [208, 240]`): automatic barrier gate arms, glass toll
     booth, red-and-white safety water barriers/cones, `P` parking signage, and two slender white cellular
     telecom monopoles (`(-331, 274)` & `(-321, 338)`), matching `BD_005 C13-JN-R`.
  3. Exposes & extends the southern **crimson steel lattice roller-coaster double-camelback arch (`红轨`)** and
     **golden-ochre Wonder Mountain peaks (`奇观假山`)** across `lx in [-408, -366], ly in [318, 374]` (`Z = 10..31.8 m`)
     so `Audit_C13_JN` (`[3212, -5315]` looking `355°`) clearly views both rising above the NW evergreen pines
     without altering `Ref_E14_facade` (`ly = 410.7` looking `283.8°`).
  4. Distinguishes Jinchan South Rd (`C13-JN`) from Jinchan North Rd (`C14-JB`):
     - NE corner: 3–4F warm cream/terracotta pitched-roof dining/retail village (`麦当劳 · 华侨城南商业坊`)
       backed by a 9F residential apartment block with angled dark-blue rooftop solar collectors (`C13-JN-R` right).
     - SE quadrant: festive red-and-white community wall + greenbelt in front of tall 20–22F warm ochre/brown
       articulated residential towers (`华侨城A区2号院`, `C13-JN-F` left).
     - SW quadrant: open dark-green wire-mesh park fence + utility monopole (`C13-JN-F` right).
  5. Keeps OCT Grand Theatre strictly out of `C13` `core` (only previewed in `C13` `context`).
"""
from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import PLAZA_Z


def _palette(ir):
    return {
        "ovp_cream": ir.mat("JC_L_OvpCream", "#e5d3a7", kind="plain", rough=0.64),
        "ovp_ochre": ir.mat("JC_L_OvpOchre", "#d4b475", kind="plain", rough=0.66),
        "ovp_coral": ir.mat("JC_L_OvpCoral", "#cf7f63", kind="plain", rough=0.66),
        "ovp_pier": ir.mat("JC_L_OvpPierStone", "#b89f7d", kind="plain", rough=0.72),
        "ovp_roof": ir.mat("JC_L_OvpTerracottaRoof", "#884331", kind="plain", rough=0.70),
        "ovp_trim": ir.mat("JC_L_OvpTrimWhite", "#efeae0", kind="plain", rough=0.56),
        "ovp_soffit": ir.mat("JC_L_OvpSoffit", "#6e6559", kind="plain", rough=0.80),
        "ovp_glass": ir.mat("JC_L_OvpWindow", "#293842", kind="facade_glass", rough=0.10),
        "ovp_iron": ir.mat("JC_L_OvpIron", "#24272b", kind="metal", rough=0.40, metal=0.55),
        "sign_blue": ir.mat("JC_L_TrafficBlue", "#1a57ab", kind="paint", rough=0.34),
        "sign_white": ir.mat("JC_L_SignWhite", "#f4f4f0", kind="paint", rough=0.32, emit=0.30),
        "sign_gold": ir.mat("JC_L_SignGold", "#f0c243", kind="plain", rough=0.35, emit=0.42),
        "coaster_red": ir.mat("JC_L_CoasterCrimson", "#d12323", kind="paint", rough=0.26, metal=0.36),
        "coaster_col": ir.mat("JC_L_CoasterSupport", "#7d726a", kind="metal", rough=0.44, metal=0.48),
        "rock_gold": ir.mat("JC_L_WonderRockGold", "#c2965c", kind="plain", rough=0.82),
        "rock_mid": ir.mat("JC_L_WonderRockMid", "#9e7748", kind="plain", rough=0.85),
        "rock_dark": ir.mat("JC_L_WonderRockShadow", "#755636", kind="plain", rough=0.88),
        "gate_dark": ir.mat("JC_L_GateSteel", "#2a3036", kind="metal", rough=0.38, metal=0.48),
        "gate_glass": ir.mat("JC_L_GateCanopyGlass", "#2c404e", kind="facade_glass", rough=0.11, metal=0.24),
        "tent_green": ir.mat("JC_L_SecurityTentGreen", "#1f5b42", kind="plain", rough=0.62),
        "mesh_green": ir.mat("JC_L_ParkMeshGreen", "#263d2b", kind="metal", rough=0.46, metal=0.32),
        "inox": ir.mat("JC_L_TurnstileInox", "#bcc2c7", kind="metal", rough=0.28, metal=0.76),
        "mast_white": ir.mat("JC_L_TelecomWhite", "#e4e7ea", kind="metal", rough=0.34, metal=0.45),
        "solar_blue": ir.mat("JC_L_SolarCollector", "#1c2d42", kind="facade_glass", rough=0.14, metal=0.35),
        "fest_red": ir.mat("JC_L_FestiveRed", "#c92825", kind="paint", rough=0.42, emit=0.18),
        "fest_pink": ir.mat("JC_L_FestivePink", "#d96a8c", kind="paint", rough=0.46),
        "fest_cyan": ir.mat("JC_L_FestiveCyan", "#2e7ab8", kind="paint", rough=0.44),
        "flag_silver": ir.mat("JC_L_FlagSilver", "#c5cbd0", kind="metal", rough=0.26, metal=0.75),
        "oct_silver": ir.mat("JC_L_OctSilverShell", "#b9bfc5", kind="metal", rough=0.32, metal=0.58),
        "oct_silver_dk": ir.mat("JC_L_OctSilverRib", "#848b93", kind="metal", rough=0.38, metal=0.52),
        "oct_fly_white": ir.mat("JC_L_OctFlyWhite", "#e4e3de", kind="plain", rough=0.58),
        "oct_glass": ir.mat("JC_L_OctCurtainGlass", "#263847", kind="facade_glass", rough=0.09, metal=0.28),
        "oct_green": ir.mat("JC_L_OctLogoGreen", "#2e8b47", kind="paint", rough=0.36, emit=0.20),
        "oct_navy": ir.mat("JC_L_OctLogoNavy", "#1b3668", kind="paint", rough=0.36),
        "east_tower_dk": ir.mat("JC_L_EastTowerBrown", "#59483e", kind="plain", rough=0.66),
        "east_tower_ochre": ir.mat("JC_L_EastTowerOchre", "#9c7c58", kind="plain", rough=0.67),
        "east_tower_warm": ir.mat("JC_L_EastTowerSand", "#c2b29c", kind="plain", rough=0.68),
        "east_tower_lt": ir.mat("JC_L_EastCornerStone", "#dcd4c4", kind="plain", rough=0.66),
        "east_tower_gl": ir.mat("JC_L_EastTowerGlass", "#2e4252", kind="facade_glass", rough=0.10, metal=0.22),
        "shop_glass": ir.mat("JC_L_EastShopGlass", "#24333d", kind="glass", rough=0.06),
        "shop_warm": ir.mat("JC_L_EastShopWarm", "#dfae68", kind="plain", rough=0.48, emit=0.28),
    }


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _hip_roof(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int, ridge_ratio: float = 0.36) -> None:
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    if wx >= wy:
        rx0, rx1 = cx - 0.5 * wx * ridge_ratio, cx + 0.5 * wx * ridge_ratio
        pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (rx0, cy, z1), (rx1, cy, z1)]
        faces = ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4))
    else:
        ry0, ry1 = cy - 0.5 * wy * ridge_ratio, cy + 0.5 * wy * ridge_ratio
        pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (cx, ry0, z1), (cx, ry1, z1)]
        faces = ((0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5))
    scope.mesh(pts, faces, mat)


def _punched_windows_4sides(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, fh: float, bay: float, ww: float, wh: float, gm: int, sm: int | None = None) -> None:
    wx, wy = x1 - x0, y1 - y0
    nx = max(2, int((wx - 1.6) // bay))
    ny = max(2, int((wy - 1.6) // bay))
    z = z0
    ri = 0
    while z + wh + 0.3 <= z1:
        if sm is not None and ri % 2 == 0:
            scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), z - 0.10), (wx + 0.14, wy + 0.14, 0.14), sm)
        for ix in range(nx):
            cx = x0 + (0.30 if ix == 0 else 0.70) * wx if nx == 2 else x0 + 1.2 + ix * (wx - 2.4) / (nx - 1)
            _quad_v(scope, cx - 0.5 * ww, y0 - 0.05, cx + 0.5 * ww, y0 - 0.05, z, z + wh, gm)
            _quad_v(scope, cx + 0.5 * ww, y1 + 0.05, cx - 0.5 * ww, y1 + 0.05, z, z + wh, gm)
        for iy in range(ny):
            cy = y0 + (0.30 if iy == 0 else 0.70) * wy if ny == 2 else y0 + 1.2 + iy * (wy - 2.4) / (ny - 1)
            _quad_v(scope, x0 - 0.05, cy + 0.5 * ww, x0 - 0.05, cy - 0.5 * ww, z, z + wh, gm)
            _quad_v(scope, x1 + 0.05, cy - 0.5 * ww, x1 + 0.05, cy + 0.5 * ww, z, z + wh, gm)
        z += fh
        ri += 1


def _build_themed_pedestrian_overpass(root, p) -> None:
    """Happy Valley Mediterranean 3-Arch Themed Pedestrian Overpass (`yc = 495.8, Z_clear = 5.45 m`), piers clear of all 4 seam lanes!"""
    yc = 495.8
    wy_span = 5.8
    z_clear = 5.45

    for px_pier, pw_x in ((-310.85, 1.55), (-295.02, 2.50), (-279.32, 1.50), (-263.50, 2.20)):
        root.box((px_pier, yc, 0.5 * z_clear), (pw_x, 4.6, z_clear), p["ovp_pier"])
        root.box((px_pier, yc, z_clear - 0.18), (pw_x + 0.36, 5.0, 0.36), p["ovp_trim"])

    root.box((-289.2, yc, 5.62), (65.6, wy_span - 0.3, 0.34), p["ovp_soffit"])
    root.box((-289.2, yc, 6.04), (66.0, wy_span, 0.62), p["ovp_cream"])
    root.box((-289.2, yc, 6.38), (66.4, wy_span + 0.35, 0.16), p["ovp_trim"])

    wx_c, wy_c = -325.6, 495.4
    for dx_p in (-4.4, -1.5, 1.5, 4.4):
        for dy_p in (-3.6, 3.6):
            root.box((wx_c + dx_p, wy_c + dy_p, 2.6), (1.15, 1.15, 4.9), p["ovp_ochre"])
    root.box((wx_c, wy_c, 4.65), (10.2, 8.2, 1.10), p["ovp_ochre"])
    root.box((wx_c, wy_c, 7.58), (10.0, 8.0, 4.75), p["ovp_cream"])
    root.box((wx_c, wy_c, 9.95), (10.6, 8.6, 0.28), p["ovp_trim"])
    for wx_win in (-3.0, 0.0, 3.0):
        root.box((wx_c + wx_win, wy_c - 4.04, 7.65), (1.45, 0.12, 2.05), p["ovp_glass"])
    for wy_win in (-2.0, 2.0):
        root.box((wx_c + 5.04, wy_c + wy_win, 7.65), (0.12, 1.45, 2.05), p["ovp_glass"])
    pav_roof = [
        (wx_c - 5.6, wy_c - 4.6, 10.08), (wx_c + 5.6, wy_c - 4.6, 10.08),
        (wx_c + 5.6, wy_c + 4.6, 10.08), (wx_c - 5.6, wy_c + 4.6, 10.08),
        (wx_c - 1.8, wy_c, 11.55), (wx_c + 1.8, wy_c, 11.55),
    ]
    root.mesh(pav_roof, ((0, 3, 4), (1, 5, 2), (0, 4, 5, 1), (3, 2, 5, 4)), p["ovp_roof"])

    closed_bays = (
        (-320.4, -314.6, 9.65, "ovp_coral", True),
        (-314.6, -308.6, 9.95, "ovp_ochre", False),
        (-295.8, -286.6, 10.15, "ovp_cream", False),
        (-286.6, -279.6, 10.35, "ovp_coral", True),
        (-279.6, -257.5, 9.25, "ovp_cream", False),
    )
    for bx0, bx1, zt, m_k, has_hip in closed_bays:
        bcx, bwx = 0.5 * (bx0 + bx1), bx1 - bx0
        root.box((bcx, yc, 0.5 * (6.35 + zt)), (bwx, wy_span - 0.3, zt - 6.35), p[m_k])
        root.box((bcx, yc, zt + 0.14), (bwx + 0.3, wy_span + 0.15, 0.28), p["ovp_trim"])
        n_w = max(1, int(bwx // 3.4))
        for wi in range(n_w):
            xw_c = bx0 + (wi + 0.5) * (bwx / n_w)
            root.box((xw_c, yc - 0.5 * wy_span + 0.08, 7.95), (1.25, 0.14, 1.55), p["ovp_glass"])
            root.box((xw_c, yc + 0.5 * wy_span - 0.08, 7.95), (1.25, 0.14, 1.55), p["ovp_glass"])
        if has_hip:
            root.box((bcx, yc, zt + 0.52), (bwx - 0.4, wy_span - 0.4, 0.48), p["ovp_roof"])

    ax0, ax1 = -308.6, -295.8
    acx, awx = 0.5 * (ax0 + ax1), ax1 - ax0
    root.box((acx, yc, 9.70), (awx, wy_span - 0.2, 1.30), p["ovp_cream"])
    root.box((acx, yc, 10.42), (awx + 2.2, wy_span + 0.3, 0.26), p["ovp_trim"])
    arch_xs = [ax0 + k * (awx / 3.0) for k in range(4)]
    for px_a in arch_xs:
        for side_y in (-1.0, 1.0):
            root.box((px_a, yc + side_y * 2.55, 7.70), (0.88, 0.65, 2.70), p["ovp_cream"])
    for k_a in range(3):
        cx_a = 0.5 * (arch_xs[k_a] + arch_xs[k_a + 1])
        for side_y in (-1.0, 1.0):
            yy = yc + side_y * 2.55
            root.box((cx_a, yy, 8.88), (3.4, 0.55, 0.36), p["ovp_ochre"])
            root.box((cx_a, yy, 6.92), (3.3, 0.06, 0.95), p["ovp_iron"])

    root.text_3d("北京欢乐谷 · 欢天喜地", (acx + 2.0, yc - 2.85, 11.05), 0.78, p["sign_gold"], local_yaw=0.0, max_width=13.5, bold=True, depth=0.08)
    root.box((-272.2, yc - 3.05, 8.55), (5.2, 0.14, 2.25), p["sign_white"])
    root.box((-272.2, yc - 3.13, 8.55), (4.96, 0.08, 2.02), p["sign_blue"])
    root.text_3d("↑ ↑ ↑ ↱", (-272.2, yc - 3.20, 8.55), 0.95, p["sign_white"], local_yaw=0.0, max_width=4.5, bold=True, depth=0.04)


def _peaked_security_tent(root, p, cx: float, cy: float, bz: float) -> None:
    for dx in (-2.1, 2.1):
        for dy in (-2.1, 2.1):
            root.cylinder((cx + dx, cy + dy, bz), (cx + dx, cy + dy, bz + 2.55), 0.05, p["inox"], 6)
    root.box((cx, cy, bz + 2.68), (4.5, 4.5, 0.28), p["tent_green"])
    v = [
        (cx - 2.3, cy - 2.3, bz + 2.82),
        (cx + 2.3, cy - 2.3, bz + 2.82),
        (cx + 2.3, cy + 2.3, bz + 2.82),
        (cx - 2.3, cy + 2.3, bz + 2.82),
        (cx, cy, bz + 3.95),
    ]
    root.mesh(v, ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)), p["tent_green"])


def _oct_residential_tower(root, p, cx: float, cy: float, wx: float, wy: float, zt: float, wall_m: int, accent_m: int) -> None:
    """Articulated Beijing OCT residential tower (`北京华侨城A区2号院`) with 4-sided discrete punched windows & balcony bays."""
    x0, x1, y0, y1 = cx - 0.5 * wx, cx + 0.5 * wx, cy - 0.5 * wy, cy + 0.5 * wy
    root.box((cx, cy, 1.9), (wx + 0.3, wy + 0.3, 3.8), p["gate_dark"])
    root.box((cx, cy, 0.5 * (3.8 + zt)), (wx, wy, zt - 3.8), wall_m)
    for frac in (-0.28, 0.0, 0.28):
        if wx >= 30.0:
            root.box((cx + frac * wx, y0 - 0.35, 0.5 * (4.0 + zt - 1.0)), (4.2, 0.70, zt - 5.0), accent_m)
            root.box((cx + frac * wx, y1 + 0.35, 0.5 * (4.0 + zt - 1.0)), (4.2, 0.70, zt - 5.0), accent_m)
    _punched_windows_4sides(root, x0, y0, x1, y1, 4.4, zt - 0.8, 2.95, 4.2, 1.9, 1.75, p["east_tower_gl"], p["ovp_trim"])
    root.box((cx, cy, zt + 0.35), (wx + 0.65, wy + 0.65, 0.70), p["ovp_trim"])
    root.box((cx, cy, zt + 1.65), (0.42 * wx, 0.55 * wy, 1.90), accent_m)
    root.box((cx, cy, zt + 2.75), (0.45 * wx, 0.58 * wy, 0.35), p["ovp_trim"])


def _telecom_monopole(root, p, cx: float, cy: float, z_top: float) -> None:
    """Slender white 3-sector cellular telecom monopole mast visible behind NW pines in `BD_005 C13-JN-R`."""
    root.cylinder((cx, cy, 0.15), (cx, cy, z_top), 0.38, p["mast_white"], 12, r2=0.18)
    for z_pl in (z_top - 4.2, z_top - 1.6):
        root.cylinder((cx, cy, z_pl - 0.10), (cx, cy, z_pl + 0.10), 0.95, p["inox"], 12)
        for ang_d in (0, 120, 240):
            ar = math.radians(ang_d)
            root.box((cx + 0.88 * math.cos(ar), cy + 0.88 * math.sin(ar), z_pl), (0.28, 0.28, 1.85), p["mast_white"])


def _build_happy_valley_plaza_and_south_corridor(root, p) -> None:
    bz = PLAZA_Z  # 0.16 m

    # 1. Articulated South-West Visitor Service & Ticket Building (`lx in [-378, -337], ly in [365, 401]`)
    root.box((-353.0, 388.0, 4.5), (26.0, 20.0, 8.7), p["ovp_cream"])
    root.box((-353.0, 388.0, 8.95), (26.8, 20.8, 0.35), p["ovp_trim"])
    root.box((-348.5, 391.5, 11.4), (13.5, 12.0, 4.6), p["ovp_ochre"])
    root.box((-348.5, 391.5, 13.8), (14.2, 12.6, 0.32), p["ovp_roof"])
    for wy_f in (381.5, 387.5, 393.5):
        _quad_v(root, -339.92, wy_f - 1.6, -339.92, wy_f + 1.6, 5.2, 7.8, p["ovp_glass"])
        _quad_v(root, -339.92, wy_f - 1.4, -339.92, wy_f + 1.4, 1.3, 3.8, p["ovp_glass"])
    for wx_n in (-362.0, -355.0, -348.0, -342.5):
        _quad_v(root, wx_n + 1.5, 398.08, wx_n - 1.5, 398.08, 5.2, 7.8, p["ovp_glass"])
    root.box((-344.2, 397.9, 1.75), (2.2, 0.4, 3.1), p["gate_dark"])
    for st_i in range(4):
        root.box((-344.2, 399.2 + st_i * 0.45, bz + 0.14 * (4 - st_i)), (4.4, 0.45, 0.28), p["ovp_trim"])
    for kz_s, m_st in enumerate(("fest_red", "sign_gold", "fest_cyan", "fest_red", "sign_gold")):
        root.box((-375.5, 375.0, 1.6 + kz_s * 1.85), (20.0, 32.0, 1.55), p[m_st])
    root.box((-375.5, 375.0, 11.2), (21.2, 33.2, 0.55), p["gate_dark"])

    # 2. Happy Valley Entrance Colonnade, Canopy Wing & Security/Ticket Forecourt (`preserved`)
    root.box((-404.0, 416.0, 4.9), (18.0, 34.0, 9.5), p["gate_dark"])
    _quad_v(root, -394.9, 400.0, -394.9, 432.0, 1.2, 8.8, p["gate_glass"])
    for ky_m in range(400, 434, 3):
        root.box((-394.7, float(ky_m), 5.2), (0.32, 0.18, 9.2), p["oct_silver_dk"])
    root.box((-403.0, 416.0, 10.05), (20.4, 35.6, 0.65), p["gate_dark"])
    root.box((-393.2, 416.0, 10.45), (1.8, 36.0, 0.35), p["oct_silver"])

    root.box((-386.8, 451.0, 6.45), (13.6, 44.0, 0.85), p["gate_dark"])
    root.box((-386.5, 451.0, 7.05), (14.4, 44.8, 0.38), p["oct_silver"])
    root.box((-380.2, 450.0, 7.65), (1.2, 22.0, 2.35), p["fest_red"])
    root.box((-379.8, 450.0, 8.95), (1.5, 23.2, 0.36), p["sign_gold"])
    root.text_3d("北京欢乐谷 HAPPY VALLEY", (-379.4, 450.0, 7.68), 1.08, p["sign_gold"], local_yaw=1.5707963, max_width=20.2, bold=True, depth=0.10)

    for col_y in range(431, 473, 5):
        fcy = float(col_y)
        for cx_p in (-381.2, -391.5):
            root.box((cx_p, fcy, bz + 0.55), (0.92, 0.92, 1.10), p["ovp_pier"])
            root.cylinder((cx_p, fcy, bz + 1.10), (cx_p, fcy, 6.10), 0.34, p["gate_dark"], 12)
        if col_y < 469:
            root.box((-385.8, fcy + 2.5, bz + 1.35), (2.4, 1.6, 2.5), p["ovp_cream"])
            _quad_v(root, -384.55, fcy + 1.8, -384.55, fcy + 3.2, bz + 1.0, bz + 2.4, p["gate_glass"])
            for dy_ts in (-0.9, 0.0, 0.9):
                root.box((-382.4, fcy + 2.5 + dy_ts, bz + 0.52), (1.35, 0.16, 0.96), p["inox"])

    for ty_tent in (413.5, 421.5, 429.5):
        _peaked_security_tent(root, p, -374.5, ty_tent, bz)
    for qy in range(434, 462, 4):
        root.box((-373.5, float(qy), bz + 0.50), (5.6, 0.06, 0.92), p["inox"])
    for ky_k in (436.0, 461.0):
        root.box((-371.0, ky_k, bz + 1.55), (2.2, 2.4, 2.9), p["fest_red"])
        root.box((-371.0, ky_k, bz + 3.12), (2.6, 2.8, 0.24), p["sign_gold"])

    # 3A. Northern Wonder Mountain & Crimson Roller-Coaster Track (`preserved` for `E14_facade`!)
    for mx, my, r_base, r_top, z_pk, rk_m in (
        (-422.0, 445.5, 9.8, 1.9, 27.8, "rock_gold"),
        (-420.2, 449.2, 7.6, 2.2, 22.0, "rock_mid"),
        (-424.2, 440.8, 8.2, 2.4, 23.4, "rock_gold"),
        (-418.0, 443.0, 6.8, 2.5, 17.5, "rock_dark"),
        (-425.8, 451.0, 7.4, 2.6, 18.8, "rock_mid"),
        (-423.0, 435.5, 6.5, 2.8, 14.8, "rock_dark"),
    ):
        root.cylinder((mx, my, bz), (mx, my, z_pk), r_base, p[rk_m], segments=7, r2=r_top, smooth=False)

    n_seg = 26
    prev_sp = prev_l = prev_r = None
    for i in range(n_seg + 1):
        u = i / n_seg
        ang = (u - 0.5) * 2.25
        cx_t = -431.0 + 10.5 * math.sin(ang)
        cy_t = 425.5 + 29.0 * (u - 0.5)
        cz_t = 8.4 + 21.8 * (math.cos(ang * 0.68) ** 1.55)
        spine = (cx_t, cy_t, cz_t)
        rail_l = (cx_t + 0.62, cy_t - 0.42, cz_t + 0.62)
        rail_r = (cx_t + 0.62, cy_t + 0.42, cz_t + 0.62)
        if prev_sp is not None:
            root.cylinder(prev_sp, spine, 0.26, p["coaster_red"], 8)
            root.cylinder(prev_l, rail_l, 0.12, p["coaster_red"], 6)
            root.cylinder(prev_r, rail_r, 0.12, p["coaster_red"], 6)
            root.beam(spine, rail_l, 0.11, 0.11, p["coaster_red"])
            root.beam(spine, rail_r, 0.11, 0.11, p["coaster_red"])
            root.beam(prev_l, rail_r, 0.07, 0.07, p["coaster_red"])
        if i in (5, 9, 13, 17, 21):
            root.cylinder((cx_t - 2.6, cy_t, 6.0), spine, 0.30, p["coaster_col"], 8)
            root.cylinder((cx_t + 2.2, cy_t, 6.0), spine, 0.26, p["coaster_col"], 8)
            if cz_t > 18.0:
                root.beam((cx_t - 1.6, cy_t, 15.5), (cx_t + 1.4, cy_t, 15.5), 0.18, 0.18, p["coaster_col"])
        prev_sp, prev_l, prev_r = spine, rail_l, rail_r

    prev_b = None
    for j in range(13):
        v_u = j / 12.0
        pt_b = (-438.0 + 7.0 * math.sin(v_u * math.pi), 452.0 + 20.0 * v_u, 7.8 + 7.6 * math.sin(v_u * math.pi))
        if prev_b is not None:
            root.cylinder(prev_b, pt_b, 0.20, p["coaster_red"], 8)
        prev_b = pt_b

    # 3B. Southern Double-Camelback Crimson Roller-Coaster Loop (`红轨`) & Atlantis Wonder Mountain (`假山`)
    #     (`lx in [-414, -366], ly in [310, 368]`, outside `E14_facade` `[241°..327°]` frustum, prominently visible
    #     above the NW evergreen pines in `Audit_C13_JN` `[3212, -5315]` looking `355°`, matching `BD_005 C13-JN-R`!)
    for mx_s, my_s, rb_s, rt_s, zp_s, rm_s in (
        (-376.0, 348.0, 9.5, 1.8, 28.6, "rock_gold"),
        (-372.5, 343.0, 7.8, 2.0, 23.5, "rock_mid"),
        (-381.0, 353.5, 8.4, 2.2, 25.2, "rock_gold"),
        (-370.0, 351.0, 6.8, 2.4, 18.8, "rock_dark"),
        (-383.5, 344.5, 7.2, 2.5, 19.6, "rock_mid"),
    ):
        root.cylinder((mx_s, my_s, bz), (mx_s, my_s, zp_s), rb_s, p[rm_s], segments=7, r2=rt_s, smooth=False)

    n_sc = 36
    p_sp2 = p_l2 = p_r2 = None
    for i2 in range(n_sc + 1):
        u2 = i2 / n_sc
        # Double camelback crest (`two bold arches` matching `C13-JN-R` left-horizon silhouette!)
        cx2 = -408.0 + 20.0 * u2
        cy2 = 314.0 + 48.0 * u2
        hump1 = math.exp(-((u2 - 0.30) / 0.17) ** 2)
        hump2 = 0.78 * math.exp(-((u2 - 0.74) / 0.16) ** 2)
        cz2 = 9.5 + 22.8 * max(hump1, hump2 * 0.96 + 0.12)
        sp2 = (cx2, cy2, cz2)
        rl2 = (cx2 - 0.48, cy2 + 0.45, cz2 + 0.72)
        rr2 = (cx2 + 0.48, cy2 - 0.45, cz2 + 0.72)
        if p_sp2 is not None:
            root.cylinder(p_sp2, sp2, 0.36, p["coaster_red"], 8)
            root.cylinder(p_l2, rl2, 0.16, p["coaster_red"], 6)
            root.cylinder(p_r2, rr2, 0.16, p["coaster_red"], 6)
            root.beam(sp2, rl2, 0.14, 0.14, p["coaster_red"])
            root.beam(sp2, rr2, 0.14, 0.14, p["coaster_red"])
            root.beam(p_l2, rr2, 0.10, 0.10, p["coaster_red"])
        if i2 in (5, 11, 17, 23, 29):
            root.cylinder((cx2 - 2.8, cy2 - 1.5, 4.0), sp2, 0.30, p["coaster_col"], 8)
            root.cylinder((cx2 + 2.4, cy2 + 1.5, 4.0), sp2, 0.26, p["coaster_col"], 8)
        p_sp2, p_l2, p_r2 = sp2, rl2, rr2

    for px_bg, py_bg, wx_bg, wy_bg, zt_bg, mk_bg in (
        (-462.0, 396.0, 24.0, 38.0, 15.5, "ovp_ochre"),
        (-468.0, 436.0, 26.0, 42.0, 14.2, "ovp_coral"),
        (-458.0, 476.0, 24.0, 34.0, 16.4, "ovp_cream"),
    ):
        root.box((px_bg, py_bg, 0.5 * zt_bg), (wx_bg, wy_bg, zt_bg), p[mk_bg])
        root.box((px_bg, py_bg, zt_bg + 0.6), (wx_bg + 1.6, wy_bg + 1.6, 1.2), p["ovp_roof"])

    root.box((-344.0, 468.0, bz + 0.45), (14.0, 22.0, 0.90), p["fest_red"])
    root.box((-344.0, 468.0, bz + 0.94), (14.4, 22.4, 0.10), p["sign_gold"])
    root.cylinder((-342.5, 467.0, bz + 2.35), (-340.2, 467.0, bz + 2.35), 1.65, p["fest_red"], 14)
    root.cylinder((-342.6, 467.0, bz + 2.35), (-342.5, 467.0, bz + 2.35), 1.50, p["sign_gold"], 14)
    for sy_m, col_m in ((458.5, "fest_pink"), (463.0, "fest_cyan"), (472.5, "sign_gold"), (476.5, "fest_cyan")):
        root.cylinder((-341.0, sy_m, bz + 0.90), (-341.0, sy_m, bz + 2.85), 1.05, p[col_m], 10, r2=0.72)
        root.cylinder((-341.0, sy_m, bz + 2.85), (-341.0, sy_m, bz + 3.75), 0.65, p[col_m], 10, r2=0.45)
    for fy_fl in (456.0, 464.5, 473.0, 481.5):
        root.cylinder((-333.5, fy_fl, bz), (-333.5, fy_fl, bz + 19.2), 0.14, p["flag_silver"], 10, r2=0.055)
    root.box((-425.0, 496.5, bz + 0.35), (86.0, 6.0, 0.70), p["ovp_trim"])

    # 4. East Side Commercial Pavilion (3 `storefront.display` bays, `0/3` blocked) & Northern Street-Mouth Corner (`preserved`)
    root.box((-242.0, 435.0, 4.2), (12.0, 42.0, 8.4), p["ovp_cream"])
    root.box((-250.0, 435.0, 6.3), (4.1, 42.0, 4.2), p["ovp_cream"])
    root.quad((-252.05, 416.0, 0.16), (-252.05, 454.0, 0.16), (-252.05, 454.0, 4.2), (-252.05, 416.0, 4.2), p["shop_glass"])
    disp_tones = (p["fest_red"], p["sign_gold"], p["sign_white"], p["fest_cyan"])
    for idx_s, sy_s in enumerate((423.0, 435.0, 447.0)):
        storefront_display(
            root.child((-251.8, sy_s, 0.16), -1.5707963),
            3.40,
            idx_s + 1,
            p["gate_dark"],
            p["sign_gold"],
            p["ovp_ochre"],
            disp_tones,
            clear_depth=2.60,
        )
    root.box((-250.0, 466.5, 6.2), (18.0, 14.0, 12.4), p["east_tower_lt"])
    for fz_c in (2.2, 5.8, 9.2):
        _quad_v(root, -259.05, 460.5, -259.05, 472.5, fz_c, fz_c + 2.1, p["east_tower_gl"])

    # 5. West Side at Jinchan South Rd (`C13-JN`): Open Surface Parking Lot Entrance, Toll Booth, Barrier Gates, Cones & Telecom Masts!
    #    - Toll booth & dual automatic barrier gate arms (`lx = -334.5, ly in [210, 224]`, open sky above so red coaster & Wonder Mountain shine!)
    root.box((-335.0, 217.2, 1.35), (2.4, 3.2, 2.5), p["ovp_trim"])
    _quad_v(root, -333.75, 215.9, -333.75, 218.5, 1.1, 2.3, p["gate_glass"])
    root.box((-335.0, 217.2, 2.70), (2.8, 3.6, 0.22), p["gate_dark"])
    for gy_arm, arm_dy in ((214.8, -4.2), (219.8, 4.2)):
        root.box((-333.2, gy_arm, 0.58), (0.38, 0.38, 1.12), p["fest_red"])
        root.beam((-333.2, gy_arm, 0.96), (-333.2, gy_arm + arm_dy, 1.04), 0.08, 0.08, p["sign_white"])
    # Red & white water-filled road barriers / cones lining the parking entrance flare (`C13-JN-R` center-left!)
    for kb, (bx_c, by_c) in enumerate(((-338.0, 225.2), (-336.3, 225.5), (-330.5, 226.4), (-328.8, 226.8), (-324.5, 228.5))):
        root.box((bx_c, by_c, 0.38), (1.35, 0.45, 0.72), p["fest_red" if kb % 2 == 0 else "sign_white"])
    # Blue `P 欢乐谷停车场` sign post at NW parking entrance (`(-325.2, 232.0)`)
    root.cylinder((-325.2, 232.0, 0.16), (-325.2, 232.0, 3.6), 0.075, p["inox"], 10)
    root.box((-325.2, 232.0, 3.15), (0.12, 1.35, 1.55), p["sign_blue"])
    root.text_3d("P 停车场", (-325.08, 232.0, 3.18), 0.28, p["sign_white"], local_yaw=1.5707963, max_width=1.2, bold=True, depth=0.03)

    # Two slender white 3-sector telecom monopoles behind NW pines (`C13-JN-R` center-left!)
    _telecom_monopole(root, p, -330.5, 274.0, 29.5)
    _telecom_monopole(root, p, -321.5, 338.0, 27.5)

    # Low open dark-green wire-mesh park fence along SW side (`ly in [32, 202]`, `C13-JN-F` right!) + utility monopole & shelter
    sw_y0, sw_y1 = 32.0, 201.5
    sw_len = sw_y1 - sw_y0
    root.box((-323.5, 0.5 * (sw_y0 + sw_y1), bz + 0.16), (0.36, sw_len, 0.28), p["ovp_pier"])
    root.beam((-323.5, sw_y0, bz + 1.72), (-323.5, sw_y1, bz + 1.72), 0.05, 0.05, p["mesh_green"])
    root.beam((-323.5, sw_y0, bz + 0.96), (-323.5, sw_y1, bz + 0.96), 0.04, 0.04, p["mesh_green"])
    for ksw in range(0, int(sw_len), 4):
        root.box((-323.5, sw_y0 + float(ksw), bz + 0.94), (0.10, 0.10, 1.60), p["mesh_green"])
    # SW utility/telecom monopole + equipment cabinet (`lx = -325.2, ly = 166.0`, visible on right of `C13-JN-F`!)
    root.cylinder((-324.8, 166.0, bz), (-324.8, 166.0, 24.5), 0.44, p["inox"], 10, r2=0.22)
    root.box((-327.2, 162.5, bz + 1.25), (3.4, 4.6, 2.5), p["ovp_trim"])

    # 6. East Side around Jinchan South Rd (`C13-JN`): Distinct Architecture vs `C14-JB`!
    # A) Mid-block commercial strip (`ly in [296, 360]`): 2F warm sandstone retail + setback residential slab
    root.box((-248.0, 326.0, 4.6), (18.0, 56.0, 9.2), p["east_tower_warm"])
    root.box((-248.0, 326.0, 9.45), (18.6, 56.6, 0.5), p["ovp_trim"])
    _punched_windows_4sides(root, -257.0, 298.0, -239.0, 354.0, 5.1, 8.6, 3.2, 4.4, 2.1, 1.9, p["east_tower_gl"])
    _quad_v(root, -257.06, 301.0, -257.06, 351.0, 0.2, 3.8, p["shop_glass"])

    # B) NE Corner of Jinchan South Rd (`ly in [228, 286], lx in [-261, -228]`, `C13-JN-R` right!):
    #    3–4F Warm Butter-Cream & Terracotta Pitched-Roof Dining/Retail Village (`麦当劳 · 华侨城南商业坊`)!
    ne_vols = (
        (-261.0, 228.5, -242.0, 250.5, 11.2, "ovp_cream", "麦当劳 McDonald's"),
        (-259.0, 251.5, -239.0, 276.5, 13.6, "ovp_ochre", "金蝉南路美食汇"),
        (-241.5, 230.0, -222.0, 252.0, 12.8, "ovp_coral", ""),
    )
    for x0_n, y0_n, x1_n, y1_n, z_n, mk_n, stxt_n in ne_vols:
        cx_n, cy_n = 0.5 * (x0_n + x1_n), 0.5 * (y0_n + y1_n)
        wx_n, wy_n = x1_n - x0_n, y1_n - y0_n
        # Dark charcoal 1F retail plinth + warm upper stucco floors + terracotta pitched hip roof!
        root.box((cx_n, cy_n, 2.1), (wx_n, wy_n, 4.2), p["gate_dark"])
        root.box((cx_n, cy_n, 0.5 * (4.2 + z_n)), (wx_n - 0.15, wy_n - 0.15, z_n - 4.2), p[mk_n])
        _punched_windows_4sides(root, x0_n, y0_n, x1_n, y1_n, 4.9, z_n - 0.5, 3.2, 4.0, 1.85, 1.95, p["east_tower_gl"], p["ovp_trim"])
        _hip_roof(root, x0_n - 0.5, y0_n - 0.5, x1_n + 0.5, y1_n + 0.5, z_n, z_n + 2.4, p["ovp_roof"])
        _quad_v(root, x0_n - 0.06, y0_n + 1.5, x0_n - 0.06, y1_n - 1.5, 0.22, 3.65, p["shop_glass"])
        _quad_v(root, x0_n + 1.5, y0_n - 0.06, x1_n - 1.5, y0_n - 0.06, 0.22, 3.65, p["shop_glass"])
        root.box((x0_n + 0.6, cy_n, 1.95), (0.8, wy_n - 3.2, 3.1), p["shop_warm"])
        if stxt_n:
            root.box((x0_n - 0.22, cy_n, 4.05), (0.28, min(11.5, 0.72 * wy_n), 0.78), p["fest_red"])
            root.text_3d(stxt_n, (x0_n - 0.38, cy_n, 4.05), 0.38, p["sign_gold"], local_yaw=-1.5707963, max_width=10.5, bold=True, depth=0.04)
    # Golden `M` arch sign on the South face of the NE corner McDonald's facing `Audit_C13_JN` (`C13-JN-R` right!)
    root.box((-251.5, 228.25, 4.05), (7.5, 0.28, 0.82), p["gate_dark"])
    root.text_3d("M 麦当劳", (-251.5, 228.08, 4.05), 0.44, p["sign_gold"], local_yaw=0.0, max_width=6.8, bold=True, depth=0.04)

    # 9F Stepped Residential Block with Rooftop Angled Solar Collectors directly behind NE Village (`C13-JN-R` upper right!)
    sx0, sy0, sx1, sy1, szt = -232.0, 256.0, -176.0, 276.0, 28.5
    root.box((0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1), 0.5 * szt), (sx1 - sx0, sy1 - sy0, szt), p["east_tower_lt"])
    _punched_windows_4sides(root, sx0, sy0, sx1, sy1, 3.6, szt - 0.8, 3.0, 4.2, 1.9, 1.75, p["east_tower_gl"], p["ovp_trim"])
    _hip_roof(root, sx0 - 0.4, sy0 - 0.4, sx1 + 0.4, sy1 + 0.4, szt, szt + 2.5, p[" gate_dark"] if " gate_dark" in p else p["gate_dark"])
    # Angled dark-blue solar water-heater collector arrays along the south roof slope (`C13-JN-R` upper right!)
    for k_sol in range(8):
        x_sol = sx0 + 4.5 + k_sol * 6.4
        root.quad((x_sol, sy0 + 0.6, szt + 0.4), (x_sol + 4.6, sy0 + 0.6, szt + 0.4),
                  (x_sol + 4.6, sy0 + 3.2, szt + 2.1), (x_sol, sy0 + 3.2, szt + 2.1), p["solar_blue"])

    # C) SE Quadrant (`ly in [32, 202]`, `C13-JN-F` left!): Festive Red-and-White Community Estate Wall + Setback 20–22F Ochre Towers!
    for wy0_e, wy1_e in ((122.0, 201.0), (34.0, 108.0)):
        wym_e, wysp_e = 0.5 * (wy0_e + wy1_e), wy1_e - wy0_e
        root.box((-262.8, wym_e, 1.35), (0.38, wysp_e, 2.40), p["ovp_trim"])
        for kw_p in range(0, int(wysp_e), 8):
            py_ep = wy0_e + float(kw_p) + 2.5
            if py_ep + 3.5 <= wy1_e:
                root.box((-262.95, py_ep, 1.45), (0.16, 4.4, 1.45), p["fest_red"])
    # Real OSM Beijing OCT Residential High-Rises (`华侨城A区2号院`, `C13-JN-F` left prominent warm ochre/brown towers!)
    _oct_residential_tower(root, p, -192.0, 465.0, 56.0, 17.0, 54.0, p["east_tower_dk"], p["east_tower_warm"])
    _oct_residential_tower(root, p, -192.0, 398.5, 56.0, 17.0, 54.0, p["east_tower_warm"], p["east_tower_lt"])
    _oct_residential_tower(root, p, -172.0, 329.0, 82.0, 17.0, 52.0, p["east_tower_dk"], p["east_tower_warm"])
    _oct_residential_tower(root, p, -214.0, 168.0, 62.0, 22.0, 62.0, p["east_tower_ochre"], p["east_tower_warm"])  # Prominent SE corner tower in `C13-JN-F`!
    _oct_residential_tower(root, p, -206.0, 112.0, 74.0, 22.0, 60.0, p["east_tower_dk"], p["east_tower_ochre"])
    _oct_residential_tower(root, p, -202.0, 52.0, 78.0, 22.0, 56.0, p["east_tower_ochre"], p["east_tower_warm"])


def build_oct_theatre_world(ir, world_root) -> None:
    """World-coordinate preview constructor for OCT Grand Theatre (`华侨城大剧院 w630718939`).

    Called ONLY in `C13` preview `context` (disabled during multi-tile joint loading).
    """
    p = _palette(ir)
    shells = (
        (3082.0, -4964.0, 58.0, 48.0, 22.8),
        (3052.0, -4950.0, 52.0, 44.0, 24.2),
        (3104.0, -4980.0, 30.0, 32.0, 17.6),
    )
    for sx, sy, wx, wy, zt in shells:
        pts_b = [
            (sx - 0.5 * wx, sy - 0.5 * wy, 0.2),
            (sx + 0.5 * wx, sy - 0.5 * wy, 0.2),
            (sx + 0.5 * wx, sy + 0.5 * wy, 0.2),
            (sx - 0.5 * wx, sy + 0.5 * wy, 0.2),
            (sx - 0.44 * wx, sy - 0.43 * wy, zt),
            (sx + 0.54 * wx, sy - 0.44 * wy, zt - 1.2),
            (sx + 0.48 * wx, sy + 0.46 * wy, zt),
            (sx - 0.46 * wx, sy + 0.46 * wy, zt),
        ]
        world_root.mesh(pts_b, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)), p["oct_silver"])
        world_root.box((sx + 0.50 * wx - 0.3, sy, 3.6), (0.8, 0.72 * wy, 6.2), p["oct_glass"])
        world_root.box((sx, sy - 0.50 * wy + 0.3, 3.6), (0.72 * wx, 0.8, 6.2), p["oct_glass"])
        for rz in (8.5, 13.5, 18.5):
            if rz < zt - 1.5:
                world_root.box((sx + 0.51 * wx, sy, rz), (0.35, 0.85 * wy, 0.22), p["oct_silver_dk"])
                world_root.box((sx, sy - 0.51 * wy, rz), (0.85 * wx, 0.35, 0.22), p["oct_silver_dk"])

    world_root.box((3064.0, -4954.0, 27.8), (34.0, 30.0, 12.0), p["oct_fly_white"])
    world_root.box((3082.0, -4954.0, 31.2), (6.0, 29.6, 5.2), p["oct_silver_dk"])
    world_root.text_3d("OCT", (3084.0, -4988.4, 15.2), 1.45, p["oct_green"], local_yaw=0.45, max_width=6.0, bold=True, depth=0.12)
    world_root.text_3d("华侨城·大剧院", (3095.5, -4983.0, 14.8), 1.55, p["oct_navy"], local_yaw=0.45, max_width=16.5, bold=True, depth=0.12)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_themed_pedestrian_overpass(root, p)
    _build_happy_valley_plaza_and_south_corridor(root, p)
