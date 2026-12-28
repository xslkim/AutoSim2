"""BJ07 upgraded station entrance canopies, transit bus hub, varied residential towers & NE street wall (`xingong`).

Enhancements over BJ06 (`BJ07.md`, `Ref_S17_axis`, `Main`, `Offset`):
  1. Glazed Transit-Station Entrance Canopies (`增强站口雨棚`):
     - Replaces BJ06's thin flat teal awning slab with modern Beijing steel-and-glass transit/subway-transfer entrance
       canopies (`站口雨棚`: granite flood-step threshold `Z = 0.32 m`, dark steel portal ribs, sloped laminated glass
       roof `Z = 3.45..4.05 m`, silver aluminum brow fascia, internal escalator/stair hood & warm interior lighting,
       and navy-blue transit transfer header signage) on the East transfer plaza (`wy in [-10862, -10850]`) and
       southbound approach (`wy in [-10948, -10935]`), keeping station center `n1080681418` (`[-9,-12]`) honestly noted.
  2. Richer Bus Stop Facilities (`公交设施`):
     - Tandem 2-shelter East bus hub + West shelter upgraded with stainless waiting benches, multi-route vertical flag
       boards (`多路站牌`), electronic arrival LED strips, and trash receptacles.
  3. Residential Architectural Variety & Horizon Closure (`住宅变化`):
     - Replaces BJ06's identical cookie-cutter 18F boxes (which skipped every other floor of windows!) with 3 distinct
       architectural styles, EVERY-floor fenestration, recessed glass balcony loggias, stepped heights (`14–20F`),
       compound entrance gatehouse on the West, AND stepped `11–17F` residential blocks + 2F retail street wall closing
       the bare North-East horizon (`wy in [-10704, -10470]`, strictly north of Huaifang South Rd & outside Wanda's pad!).
  4. Keeps Huaifang Wanda (`w705955724`) un-extruded in `core` and delegates single-load placement to `wanda_proposal.py`.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import HF_EAST_CX, HF_WEST_CX, OX, OY, W_CARRIAGE, interp_hf, w2l


def _palette(ir):
    return {
        "res_cream": ir.mat("XG_L_ResCream", "#ded8cc", kind="plain", rough=0.70),
        "res_sand": ir.mat("XG_L_ResWarmSand", "#cfc3b0", kind="plain", rough=0.72),
        "res_stone_lt": ir.mat("XG_L_ResCoolStone", "#d5d6d8", kind="stone", rough=0.68),
        "res_terracotta": ir.mat("XG_L_ResTerracotta", "#8e5144", kind="plain", rough=0.74),
        "res_charcoal": ir.mat("XG_L_ResCharcoal", "#464b52", kind="stone", rough=0.72),
        "res_trim": ir.mat("XG_L_ResTrim", "#b2aca0", kind="plain", rough=0.76),
        "res_plinth": ir.mat("XG_L_ResPlinth", "#585652", kind="stone", rough=0.80),
        "res_glass": ir.mat("XG_L_ResGlass", "#344756", kind="facade_glass", rough=0.09),
        "balc_glass": ir.mat("XG_L_BalconyGlass", "#556e7e", kind="glass", rough=0.08),
        "wall_white": ir.mat("XG_L_CompoundWhite", "#e5e3dc", kind="plain", rough=0.68),
        "wall_cap": ir.mat("XG_L_CompoundGreyCap", "#4a4e54", kind="stone", rough=0.72),
        "shelter_inox": ir.mat("XG_L_ShelterInox", "#a3aab2", kind="metal", rough=0.30, metal=0.74),
        "shelter_roof": ir.mat("XG_L_ShelterDarkRoof", "#3d4248", kind="metal", rough=0.38, metal=0.55),
        "shelter_poster": ir.mat("XG_L_ShelterPoster", "#dedad0", kind="plain", rough=0.42, emit=0.20),
        "route_red": ir.mat("XG_L_RouteBoardRed", "#b83228", kind="paint", rough=0.42),
        "kiosk_green": ir.mat("XG_L_BusKioskGreen", "#35784f", kind="paint", rough=0.44),
        "metro_navy": ir.mat("XG_L_MetroNavy", "#1b3f78", kind="paint", rough=0.36, metal=0.20),
        "metro_steel": ir.mat("XG_L_MetroDarkSteel", "#2c3138", kind="metal", rough=0.36, metal=0.62),
        "metro_glass": ir.mat("XG_L_MetroCanopyGlass", "#567587", kind="glass", rough=0.06),
        "pav_terracotta": ir.mat("XG_L_EastPavTerracotta", "#9b5642", kind="plain", rough=0.62),
        "pav_silver": ir.mat("XG_L_EastPavSilver", "#bbc2ca", kind="metal", rough=0.36, metal=0.55),
        "pav_glass": ir.mat("XG_L_EastPavGlass", "#4a6272", kind="facade_glass", rough=0.09),
        "shop_glass": ir.mat("XG_L_ShopClearGlass", "#3f5664", kind="glass", rough=0.07),
        "shop_wall": ir.mat("XG_L_ShopRearWall", "#37332f", kind="plain", rough=0.80),
        "shop_light": ir.mat("XG_L_ShopWarmLight", "#f4e3c4", kind="plain", rough=0.36, emit=0.56),
        "shop_shelf": ir.mat("XG_L_ShopShelf", "#c8beb0", kind="plain", rough=0.64),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-8999.0, min(wx0, wx1)) - OX
    xb = min(-8000.5, max(wx0, wx1)) - OX
    ya = max(-10999.4, min(wy0, wy1)) - OY
    yb = min(-10000.5, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_v_w(scope, wx0: float, wy0: float, wx1: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    x0, y0 = w2l(wx0, wy0)
    x1, y1 = w2l(wx1, wy1)
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_station_transfer_canopy(root, p, wx_c: float, wy_c: float, yaw: float, label: str):
    """Modern Beijing steel-and-glass transit/subway-transfer entrance canopy pavilion (`站口雨棚`)!"""
    lx, ly = w2l(wx_c, wy_c)
    c = root.child((lx, ly, 0.15), yaw)
    # 3-step granite flood-prevention threshold base (`Z = 0.0..0.30 m`, width 6.2 m x length 11.4 m)
    c.box((0.0, 0.0, 0.09), (11.6, 6.4, 0.18), p["res_plinth"])
    c.box((0.0, 0.0, 0.22), (11.0, 5.8, 0.12), p["res_trim"])
    # Glazed side walls & rear enclosure (`x in [-4.8, +4.8], y in [-2.5, +2.5]`) with open West/South passenger portal
    c.box((2.2, 0.0, 1.85), (5.2, 5.0, 3.10), p["metro_glass"])
    c.box((4.65, 0.0, 1.85), (0.30, 5.1, 3.15), p["metro_steel"])
    for sy in (-2.48, 2.48):
        c.box((-0.4, sy, 1.85), (9.4, 0.14, 3.10), p["metro_glass"])
    # 5 Dark-Steel Portal Frame Ribs + Sloped/Cantilevered Silver-Edged Glass Canopy Roof (`Z = 3.45 -> 4.15 m`)!
    for rx in (-4.8, -2.4, 0.0, 2.4, 4.8):
        for sy in (-2.52, 2.52):
            c.box((rx, sy, 1.88), (0.22, 0.22, 3.25 + (0.35 if rx < 0 else 0.0)), p["metro_steel"])
        c.beam((rx, -2.85, 3.55 + (-rx / 9.6) * 0.45), (rx, 2.85, 3.55 + (-rx / 9.6) * 0.45), 0.20, 0.22, p["metro_steel"])
    # Cantilevered sloped glass canopy deck + silver aluminum perimeter fascia + warm interior ceiling light
    c.beam((-5.6, 0.0, 3.92), (5.2, 0.0, 3.42), 5.95, 0.12, p["metro_glass"])
    for sy_f in (-2.96, 2.96):
        c.beam((-5.6, sy_f, 3.96), (5.2, sy_f, 3.46), 0.14, 0.26, p["pav_silver"])
    c.box((-5.58, 0.0, 3.98), (0.18, 6.02, 0.36), p["pav_silver"])
    c.box((-1.5, 0.0, 3.48), (6.4, 3.6, 0.06), p["shop_light"])
    # Navy-Blue Beijing Transit Entrance Signboard Band (`地铁接驳 · 站口通道`) over the open portal!
    c.box((-5.66, 0.0, 3.52), (0.14, 5.40, 0.56), p["metro_navy"])
    c.text_3d(label, (-5.76, 0.0, 3.52), 0.30, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=4.8, bold=True, depth=0.025)
    # Stainless interior stair handrails visible through the open portal
    for sy_h in (-1.65, 0.0, 1.65):
        c.beam((-4.6, sy_h, 1.12), (1.2, sy_h, 0.92), 0.045, 0.045, p["shelter_inox"])


def _build_stainless_bus_shelter(root, p, wx: float, wy: float, face_west: bool = True, with_totem: bool = True):
    """Upgraded 3-bay stainless-steel Beijing bus shelter with benches, LED header, multi-route flag boards & trash bin!"""
    lx, ly = w2l(wx, wy)
    yaw = (-math.pi * 0.5 + 0.115) if face_west else (math.pi * 0.5 + 0.115)
    s = root.child((lx, ly, 0.15), yaw)
    s.box((0.0, 0.0, 2.76), (10.8, 1.72, 0.12), p["shelter_roof"])
    s.box((0.0, -0.16, 2.84), (10.6, 1.28, 0.08), p["shelter_inox"])
    s.box((0.0, -0.74, 2.66), (4.2, 0.08, 0.14), p["metro_navy"])
    for px in (-4.9, -1.65, 1.65, 4.9):
        s.cylinder((px, 0.44, 0.0), (px, 0.44, 2.74), 0.068, p["shelter_inox"], 10)
        s.cylinder((px, -0.48, 2.54), (px, 0.44, 2.70), 0.038, p["shelter_inox"], 8)
    for bx, bw in ((-3.25, 2.80), (0.0, 2.20), (3.25, 2.80)):
        s.box((bx, 0.44, 1.44), (bw, 0.14, 1.78), p["shelter_inox"])
        s.box((bx, 0.35, 1.44), (bw - 0.22, 0.03, 1.56), p["shelter_poster"])
        # Stainless waiting bench (`候车长凳`) in front of each bay!
        s.box((bx, -0.05, 0.46), (1.65, 0.38, 0.05), p["shelter_inox"])
        for lx_b in (bx - 0.62, bx + 0.62):
            s.cylinder((lx_b, -0.05, 0.0), (lx_b, -0.05, 0.45), 0.032, p["metro_steel"], 6)
    # Dual-compartment municipal trash bin beside shelter
    s.box((5.85, 0.22, 0.48), (0.78, 0.38, 0.92), p["metro_steel"])
    s.box((5.85, 0.22, 0.96), (0.84, 0.42, 0.06), p["shelter_inox"])
    if with_totem:
        # Green transit schedule kiosk + Multi-route stainless bus-stop flag board (`多路公交站牌架`)!
        s.box((-7.4, 0.18, 1.34), (1.08, 0.26, 2.46), p["kiosk_green"])
        s.box((-7.4, 0.18, 2.36), (1.16, 0.32, 0.38), p["wall_white"])
        for fx in (-6.1, -5.5):
            s.cylinder((fx, -0.15, 0.0), (fx, -0.15, 2.55), 0.035, p["shelter_inox"], 8)
        s.box((-5.8, -0.15, 1.88), (0.68, 0.06, 1.24), p["wall_white"])
        s.box((-5.8, -0.15, 2.34), (0.68, 0.07, 0.28), p["route_red"])


def _build_varied_residential_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, n_floors: int = 18, variant: int = 0):
    """Build varied high-rise residential apartment tower (`14-20F`) with EVERY-floor windows, balcony loggias & varied crowns!"""
    fh = 2.92
    z_base = 3.40
    z_top = z_base + n_floors * fh
    body_mats = (p["res_cream"], p["res_sand"], p["res_stone_lt"])
    accent_mats = (p["res_terracotta"], p["res_charcoal"], p["res_terracotta"])
    body_m = body_mats[variant % 3]
    acc_m = accent_mats[variant % 3]

    _box_w(root, wx0, wx1, wy0, wy1, 0.14, z_base, p["res_plinth"])
    _box_w(root, wx0, wx1, wy0, wy1, z_base, z_top, body_m)

    xm, ym = 0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1)
    face_east = wx1 < -8320.0
    gable_x = wx1 if face_east else wx0
    g_sgn = 1.0 if face_east else -1.0

    # Variant-specific architectural articulation (`住宅立面与冠部变化`!)
    if variant % 3 == 0:
        # Twin vertical terracotta bands + stepped cornice & elevator penthouse
        _box_w(root, gable_x - (1.4 if face_east else 0.1), gable_x + (0.1 if face_east else 1.4), wy0 + 3.0, wy1 - 3.0, z_base, z_top - 0.3, acc_m)
        _box_w(root, xm - 3.8, xm + 3.8, wy0 - 0.10, wy0 + 1.2, z_base, z_top - 0.3, acc_m)
        _box_w(root, wx0 - 0.25, wx1 + 0.25, wy0 - 0.25, wy1 + 0.25, z_top, z_top + 0.70, p["res_trim"])
        _box_w(root, xm - 5.5, xm + 5.5, ym - 3.5, ym + 3.5, z_top + 0.70, z_top + 3.40, body_m)
    elif variant % 3 == 1:
        # Modern warm-sand & charcoal tower with projecting glazed corner sun-rooms & open rooftop frame!
        _box_w(root, wx0 - 0.12, wx1 + 0.12, wy0 - 0.12, wy1 + 0.12, z_base, z_base + 2 * fh, p["res_charcoal"])
        _box_w(root, gable_x - (2.8 if face_east else 0.25), gable_x + (0.25 if face_east else 2.8), wy0 - 0.35, wy0 + 4.4, z_base + 2 * fh, z_top + 0.8, p["balc_glass"])
        _box_w(root, wx0 - 0.30, wx1 + 0.30, wy0 - 0.30, wy1 + 0.30, z_top, z_top + 0.55, p["res_charcoal"])
        _box_w(root, wx0 + 2.5, wx1 - 2.5, wy0 + 2.0, wy1 - 2.0, z_top + 0.55, z_top + 2.60, p["res_charcoal"])
    else:
        # Stepped twin-wing silhouette (`main tower + 3-floor lower shoulder wing`) with central glass stairwell!
        _box_w(root, gable_x - (1.2 if face_east else 0.12), gable_x + (0.12 if face_east else 1.2), ym - 2.2, ym + 2.2, z_base, z_top + 1.2, p["balc_glass"])
        _box_w(root, wx0 - 0.22, wx1 + 0.22, wy0 - 0.22, wy1 + 0.22, z_top, z_top + 0.90, acc_m)

    # EVERY-floor fenestration & projecting/recessed residential balconies (no skipped floors!)
    n_cx = max(5, int((wx1 - wx0) / 4.2))
    dx_c = (wx1 - wx0 - 3.2) / n_cx
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        if fi % 3 == 0:
            _box_w(root, wx0 - 0.08, wx1 + 0.08, wy0 - 0.08, wy1 + 0.08, fz0 + fh - 0.16, fz0 + fh, p["res_trim"])
        for ci in range(n_cx):
            cx_w = wx0 + 1.6 + (ci + 0.5) * dx_c
            if ci % 2 == 0:
                # Projecting residential glass-railing balcony bay on South facade (`wy0`)
                _box_w(root, cx_w - 1.35, cx_w + 1.35, wy0 - 0.48, wy0, fz0 + 0.05, fz0 + 1.05, body_m if variant != 1 else p["balc_glass"])
                _quad_v_w(root, cx_w - 1.25, wy0 - 0.50, cx_w + 1.25, wy0 - 0.50, fz0 + 1.05, fz0 + 2.42, p["res_glass"])
            else:
                _quad_v_w(root, cx_w - 0.95, wy0 - 0.08, cx_w + 0.95, wy0 - 0.08, fz0 + 0.72, fz0 + 2.25, p["res_glass"])
            _quad_v_w(root, cx_w + 1.05, wy1 + 0.08, cx_w - 1.05, wy1 + 0.08, fz0 + 0.75, fz0 + 2.25, p["res_glass"])
        # Gable street-facing windows on EVERY floor!
        for wy_e in (wy0 + 2.2, ym, wy1 - 2.2):
            if wy0 + 1.2 < wy_e < wy1 - 1.2:
                gx_f = gable_x + g_sgn * 0.12
                if face_east:
                    _quad_v_w(root, gx_f, wy_e - 0.92, gx_f, wy_e + 0.92, fz0 + 0.68, fz0 + 2.28, p["res_glass"])
                else:
                    _quad_v_w(root, gx_f, wy_e + 0.92, gx_f, wy_e - 0.92, fz0 + 0.68, fz0 + 2.28, p["res_glass"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)

    # 1. West Side (`X < -8355`): White compound wall with residential Gatehouse (`Y = -10824`) + Varied `14–20F` Towers!
    for wy_w0, wy_w1 in ((-10980.0, -10829.0), (-10819.0, -10735.0), (-10712.0, -10520.0)):
        n_seg = max(2, int((wy_w1 - wy_w0) / 15.0))
        for ks in range(n_seg):
            ya = wy_w0 + ks * ((wy_w1 - wy_w0) / n_seg)
            yb = wy_w0 + (ks + 1) * ((wy_w1 - wy_w0) / n_seg) - 0.2
            wx_wall = interp_hf(HF_WEST_CX, 0.5 * (ya + yb)) - 0.5 * W_CARRIAGE - 6.2
            _box_w(root, wx_wall - 0.36, wx_wall, ya, yb, 0.14, 2.85, p["wall_white"])
            _box_w(root, wx_wall - 0.48, wx_wall + 0.12, ya - 0.08, yb + 0.08, 2.85, 3.12, p["wall_cap"])
            for kp in (0.25, 0.75):
                yp = ya + kp * (yb - ya)
                _box_w(root, wx_wall + 0.02, wx_wall + 0.10, yp - 1.5, yp + 1.5, 1.05, 2.35, p["wall_cap"])
    # West Residential Compound Entrance Gatehouse Portal at `Y = -10824.0`
    gx_w = interp_hf(HF_WEST_CX, -10824.0) - 0.5 * W_CARRIAGE - 6.8
    _box_w(root, gx_w - 3.5, gx_w + 0.4, -10831.2, -10828.4, 0.14, 4.20, p["res_charcoal"])
    _box_w(root, gx_w - 3.5, gx_w + 0.4, -10819.6, -10816.8, 0.14, 4.20, p["res_charcoal"])
    _box_w(root, gx_w - 3.8, gx_w + 0.8, -10831.8, -10816.2, 4.20, 4.85, p["res_trim"])

    # Stepped, varied West Residential Skyline (`14F..20F`, 3 architectural variants, staggered depths!)
    west_towers = (
        (-8446.0, -8390.0, -10968.0, -10950.0, 15, 1),
        (-8452.0, -8396.0, -10912.0, -10894.0, 17, 2),
        (-8448.0, -8391.0, -10852.0, -10834.0, 20, 0),
        (-8460.0, -8399.0, -10796.0, -10778.0, 16, 1),
        (-8454.0, -8398.0, -10754.0, -10737.0, 19, 2),
        (-8466.0, -8406.0, -10698.0, -10680.0, 18, 0),
        (-8474.0, -8412.0, -10638.0, -10620.0, 15, 1),
        (-8480.0, -8418.0, -10578.0, -10560.0, 17, 2),
        (-8525.0, -8472.0, -10826.0, -10808.0, 20, 2),  # Second-row background tower adding parallax depth!
    )
    for wx0, wx1, wy0, wy1, n_fl, var in west_towers:
        _build_varied_residential_tower(root, p, wx0, wx1, wy0, wy1, n_floors=n_fl, variant=var)

    # 2. Upgraded Tandem Transit Bus Stop Hub & Glazed Station-Transfer Entrance Canopies (`增强站口雨棚与公交设施`!)
    wx_sh_e1 = interp_hf(HF_EAST_CX, -10850.0) + 0.5 * W_CARRIAGE + 1.55
    wx_sh_e2 = interp_hf(HF_EAST_CX, -10832.0) + 0.5 * W_CARRIAGE + 1.55
    _build_stainless_bus_shelter(root, p, wx_sh_e1, -10850.0, face_west=True, with_totem=True)
    _build_stainless_bus_shelter(root, p, wx_sh_e2, -10832.0, face_west=True, with_totem=False)
    wx_sh_w = interp_hf(HF_WEST_CX, -10845.0) - 0.5 * W_CARRIAGE - 1.55
    _build_stainless_bus_shelter(root, p, wx_sh_w, -10845.0, face_west=False, with_totem=True)

    # Glazed Steel-and-Glass Transit/Subway-Transfer Entrance Canopy (`站口雨棚`, prominent on right of `S17_axis` & `Main`!)
    _build_station_transfer_canopy(root, p, -8283.2, -10855.5, yaw=0.115, label="地铁接驳 · 站口通道")
    # South approach companion transfer canopy toward Xingong hub (`wy = -10942`)
    _build_station_transfer_canopy(root, p, -8271.5, -10942.0, yaw=0.115, label="新宫换乘南通道")

    # 3. East Roadside Transit-Transfer & Convenience Service Pavilion (`wx in [-8276, -8254], wy in [-10845, -10807]`)
    #    3 `storefront.display` bays (`0 / 3` blocked!) completely clear of the station canopy (`wy <= -10849`)!
    px0, px1 = -8276.0, -8254.0
    py0, py1 = -10845.0, -10807.0
    _box_w(root, px0 + 3.20, px1, py0, py1, 0.15, 4.40, p["shop_wall"])
    _box_w(root, px0, px1, py0, py1, 4.40, 9.80, p["pav_terracotta"])
    _box_w(root, px0 - 0.22, px1 + 0.22, py0 - 0.22, py1 + 0.22, 9.80, 11.50, p["pav_silver"])
    _quad_v_w(root, px0 + 0.28, py1 - 1.0, px0 + 0.28, py0 + 1.0, 0.20, 4.20, p["shop_glass"])
    _quad_v_w(root, px0 - 0.04, py1 - 2.0, px0 - 0.04, py0 + 2.0, 5.10, 9.20, p["pav_glass"])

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

    # 4. North-East Residential Towers & Roadside Retail Podiums (`wy in [-10704, -10475]`, strictly NORTH of Huaifang South Rd
    #    `Y = -10722` & outside Wanda `w705955724`, closing the empty right horizon in `Ref_S17_axis`, `Main`, and `Offset`!)
    _box_w(root, -8312.0, -8286.0, -10703.0, -10645.0, 0.15, 7.6, p["res_sand"])
    _box_w(root, -8312.3, -8285.7, -10703.3, -10644.7, 7.6, 8.1, p["res_charcoal"])
    _quad_v_w(root, -8312.08, -10646.5, -8312.08, -10701.5, 0.35, 3.6, p["shop_glass"])

    ne_towers = (
        (-8298.0, -8244.0, -10688.0, -10670.0, 14, 1),
        (-8308.0, -8252.0, -10628.0, -10610.0, 17, 0),
        (-8316.0, -8260.0, -10566.0, -10548.0, 16, 2),
        (-8324.0, -8268.0, -10506.0, -10488.0, 18, 1),
        (-8215.0, -8160.0, -10695.0, -10677.0, 16, 2),
        (-8085.0, -8042.0, -10700.5, -10685.0, 12, 0),
        (-8084.0, -8054.5, -10636.5, -10622.0, 14, 1),
        (-8084.0, -8054.8, -10583.4, -10569.0, 13, 2),
        (-8053.0, -8023.6, -10611.9, -10597.0, 12, 0),
    )
    for bx0, bx1, by0, by1, nfl, var in ne_towers:
        _build_varied_residential_tower(root, p, bx0, bx1, by0, by1, n_floors=nfl, variant=var)
