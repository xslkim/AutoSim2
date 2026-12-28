"""Landmarks for BJ06 C12 `guangqu` — Sub-Site A (`E13_axis` Viaduct) & Sub-Site B (`E13_facade` Yanhai Silo City Lofts).

Sub-Site A (`E13_axis` around `(22.0, -479.0)`):
  - Guangqu Expressway (`广渠快速路`) continuous multi-rib concrete box-girder viaduct (`ly in [-475.8, -456.0]`,
    soffit `Z = 6.65 m`, ribbed longitudinal girders, top parapet `Z = 10.15 m`) supported on chamfered rectangular
    under-bridge piers (`ly = -470.2`) AND the signature **transverse haunched concrete portal bent (`横向变截面门式横梁`,
    `lx = +2.0`, 20 m ahead of camera!)** extending south across the carriageway to its tall hammerhead pier
    (`(2.0, -486.6)`), joined by the **steel-railed pedestrian overpass walkway (`人行天桥`, `Z = 6.8..8.3 m`)**!
  - Left-ahead white high-rise gridded office tower (`lx in [-88, -32], ly in [-499.6, -489.5]` in core, continuing south in context)
    and receding western commercial towers.

Sub-Site B (`E13_facade` around `(97.3, +15.1)`):
  - **Yanhai Silo City (`沿海赛洛城`) Minimalist White-and-Grey Stepped Geometric Loft Apartment & Retail Block**
    (`lx in [115.0, 206.0], ly in [-29.0, -6.2], Z = 0.75..32.2 m`): alternating stark white cubic projecting frames,
    slate-grey recessed bays, muted terracotta-rose balcony spandrels, 4 `storefront.display` neighborhood shops,
    yellow-and-white vertical community pylon (`lx = 116.5, ly = -2.2`), foreground burgundy-brown pavilion (`SPA`),
    and opposite north-side 18F beige tower (`w1318092978`) + 10F peach-ochre stepped apartments!
"""
from __future__ import annotations

from beijing_assets.storefront import display as storefront_display
from street import LOFT_TERRACE_Z


def _palette(ir):
    return {
        # Sub-Site A: Guangqu Elevated Viaduct & Office Context
        "via_conc_lt": ir.mat("GQ_L_ViaductConcLt", "#a6a298", kind="plain", rough=0.76),
        "via_conc_mid": ir.mat("GQ_L_ViaductConcMid", "#88847b", kind="plain", rough=0.80),
        "via_soffit_dk": ir.mat("GQ_L_ViaductSoffit", "#5d5b55", kind="plain", rough=0.84),
        "via_rail": ir.mat("GQ_L_OverpassRail", "#b5bbc1", kind="metal", rough=0.34, metal=0.66),
        "office_white": ir.mat("GQ_L_OfficeWhite", "#e3e2dd", kind="plain", rough=0.60),
        "office_glass": ir.mat("GQ_L_OfficeGlass", "#2d4356", kind="facade_glass", rough=0.09, metal=0.24),
        "red_accent": ir.mat("GQ_L_NorthRedBldg", "#9e302c", kind="plain", rough=0.66),
        # Sub-Site B: Yanhai Silo City White-Grey Geometric Lofts & Baiziwan Retail
        "loft_white": ir.mat("GQ_L_LoftWhite", "#dfded9", kind="plain", rough=0.62),
        "loft_slate": ir.mat("GQ_L_LoftSlateGrey", "#787f88", kind="plain", rough=0.66),
        "loft_charcoal": ir.mat("GQ_L_LoftShadow", "#2a3038", kind="plain", rough=0.76),
        "loft_pink": ir.mat("GQ_L_LoftRoseAccent", "#b57e7b", kind="plain", rough=0.64),
        "loft_glass": ir.mat("GQ_L_LoftGlass", "#283c4c", kind="facade_glass", rough=0.08, metal=0.20),
        "shop_glass": ir.mat("GQ_L_ShopGlass", "#23323c", kind="glass", rough=0.06),
        "shop_soffit": ir.mat("GQ_L_ShopWarm", "#dfae66", kind="plain", rough=0.48, emit=0.30),
        "sign_red": ir.mat("GQ_L_SignRed", "#c22f29", kind="paint", rough=0.44, emit=0.22),
        "sign_blue": ir.mat("GQ_L_SignBlue", "#22589c", kind="paint", rough=0.42, emit=0.18),
        "sign_yellow": ir.mat("GQ_L_PylonYellow", "#e2b62c", kind="paint", rough=0.38, emit=0.24),
        "sign_white": ir.mat("GQ_L_SignWhite", "#f3f3ef", kind="plain", rough=0.34, emit=0.35),
        "burgundy_pav": ir.mat("GQ_L_BurgundyPav", "#5a2e38", kind="plain", rough=0.62),
        "res_beige": ir.mat("GQ_L_ResBeige", "#d4c7b4", kind="plain", rough=0.68),
        "res_peach": ir.mat("GQ_L_ResPeachOchre", "#c99b7c", kind="plain", rough=0.68),
        "res_trim": ir.mat("GQ_L_ResTrim", "#ece8df", kind="plain", rough=0.58),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_site_a_viaduct_and_towers(root, p) -> None:
    """Sub-Site A (`E13_axis`): Guangqu Continuous Box-Girder Viaduct, Haunched Portal Bent & Pedestrian Overpass."""
    x0, x1 = -248.0, 132.0
    xm, xspan = 0.5 * (x0 + x1), x1 - x0

    # 1. Main Continuous Elevated Multi-Rib Box-Girder Viaduct (`ly in [-476.4, -455.6], Z = 6.55..10.20 m`, `E13_axis` upper-right!)
    # Upper deck slab & crash parapets (`Z = 8.75..10.20 m`)
    root.box((xm, -466.0, 8.95), (xspan, 20.8, 0.48), p["via_conc_lt"])
    root.box((xm, -476.15, 9.68), (xspan, 0.50, 1.02), p["via_conc_lt"])
    root.box((xm, -455.85, 9.68), (xspan, 0.50, 1.02), p["via_conc_lt"])
    # 6 Longitudinal Precast/Box Girder Ribs underneath (`Z = 7.15..8.75 m`, producing the exact parallel underside ribs in `E13_axis`!)
    for ry_rib in (-474.8, -471.4, -468.0, -464.4, -460.8, -457.2):
        root.box((xm, ry_rib, 7.95), (xspan, 1.35, 1.60), p["via_conc_mid"])
    # Recessed dark soffit shadow troughs between ribs (`Z = 8.58 m`)
    root.box((xm, -466.0, 8.66), (xspan - 0.2, 19.6, 0.22), p["via_soffit_dk"])

    # 2. Regular Under-Viaduct Piers & Transverse Cross-Beams every 34 m (`lx = -202, -168, -134, -100, -66, -32, +36, +70, +104`)
    for px in (-202.0, -168.0, -134.0, -100.0, -66.0, -32.0, 36.0, 70.0, 104.0):
        # Heavy rectangular pier column on median island (`ly = -470.2`) + north companion pier (`ly = -460.5`)
        root.box((px, -470.2, 0.55), (2.45, 2.75, 0.90), p["via_conc_lt"])
        root.box((px, -470.2, 3.35), (2.15, 2.45, 4.90), p["via_conc_mid"])
        root.box((px, -460.2, 3.35), (2.05, 2.35, 5.10), p["via_conc_mid"])
        # Transverse pier cap beam (`Z = 5.65..7.15 m`) spanning under the longitudinal ribs!
        root.box((px, -466.0, 6.40), (2.35, 19.2, 1.50), p["via_conc_lt"])

    # 3. Signature Foreground Haunched Cantilevered Portal Bent & Pedestrian Overpass (`lx = +3.5`, `18.5 m` ahead of `Ref_E13_axis`!)
    # Look at `E13_axis`:
    #   - Right pier at `(3.5, -470.2)` (`Z = 0..5.6 m`)
    #   - Left hammerhead pier at `(3.5, -486.6)` (`Z = 0..6.5 m`, standing between red bike lane & sidewalk!)
    #   - Haunched concrete portal beam (`变截面横梁`) arching smoothly across the carriageway (`ly in [-487.5, -456.0], Z = 5.55..7.25 m`)!
    px_h = 3.5
    # Right main pier (`ly = -470.2`)
    root.box((px_h, -470.2, 0.55), (2.55, 2.85, 0.95), p["via_conc_lt"])
    root.box((px_h, -470.2, 3.15), (2.25, 2.55, 4.40), p["via_conc_mid"])
    # Left sidewalk/bike-lane hammerhead pier (`ly = -486.6`, prominent on left of `E13_axis`!)
    root.box((px_h, -486.6, 3.10), (1.55, 1.65, 6.10), p["via_conc_lt"])
    root.box((px_h, -486.6, 6.35), (1.95, 2.55, 0.78), p["via_conc_mid"])
    # Haunched portal cross-beam: deeper (`Z = 5.25..7.25 m`) over `-476..-456`, tapering smoothly up to `Z = 6.25..7.25 m` across `-487..-476`!
    haunch_pts = [
        (-487.6, 6.30), (-478.5, 6.30), (-474.0, 5.25), (-456.2, 5.25),
        (-456.2, 7.22), (-487.6, 7.22),
    ]
    # Build closed 3D haunched beam from `px_h - 1.15` to `px_h + 1.15`
    hv = [(px_h - 1.15, y, z) for y, z in haunch_pts] + [(px_h + 1.15, y, z) for y, z in haunch_pts]
    n_h = len(haunch_pts)
    hf = [tuple(range(n_h)), tuple(reversed(range(n_h, 2 * n_h)))]
    for i in range(n_h):
        j = (i + 1) % n_h
        hf.append((i, n_h + i, n_h + j, j))
    root.mesh(hv, hf, p["via_conc_lt"])

    # Pedestrian Overpass Deck & Steel Balustrade (`人行天桥`, `E13_axis` upper-left!):
    #   1) Transverse walkway atop the haunched beam (`lx = px_h, ly in [-487.4, -476.0], Z = 7.22..7.78 m`)
    #   2) Longitudinal south-side overpass ramp extending SE (`lx in [3.5, 23.5], ly in [-499.8, -486.6], Z = 7.22..7.65 m`, clipped at `ly = -499.8`!)
    root.box((px_h, -481.7, 7.50), (2.55, 11.6, 0.56), p["via_conc_lt"])
    for side_x in (-1.18, 1.18):
        root.box((px_h + side_x, -481.7, 8.82), (0.06, 11.5, 0.06), p["via_rail"])
        for ky_r in range(22):
            ry_p = -487.2 + ky_r * 0.52
            root.box((px_h + side_x, ry_p, 8.30), (0.035, 0.035, 1.04), p["via_rail"])
    # Skewed south-east pedestrian bridge span (`(3.5, -486.6)` -> `(19.5, -498.1)` inside `core`!)
    root.beam((3.5, -486.6, 7.45), (19.5, -498.1, 7.45), 2.50, 0.58, p["via_conc_lt"])
    for off_n in (-1.15, 1.15):
        root.beam((3.5 + off_n * 0.58, -486.6 + off_n * 0.81, 8.75), (19.5 + off_n * 0.58, -498.1 + off_n * 0.81, 8.75), 0.07, 0.07, p["via_rail"])

    # Second distant pedestrian/ramp cross-girder ahead (`lx = -112.0`, visible in `E13_axis` center-horizon!)
    root.box((-112.0, -481.5, 7.10), (2.2, 14.0, 1.25), p["via_conc_lt"])
    root.box((-112.0, -488.0, 3.30), (1.5, 1.6, 6.4), p["via_conc_mid"])

    # 4. Left-Ahead Tall White Gridded High-Rise Office Building (`E13_axis` upper-left!)
    # Clipped cleanly at `ly = -499.80` inside `core` (`lx in [-76.0, -28.0], ly in [-499.80, -491.5], Z = 0..56.0 m`),
    # with its southern body (`ly in [-532.0, -499.80]`) seamlessly completed in `context.py`!
    wx0, wx1 = -76.0, -28.0
    wy0, wy1 = -499.80, -491.50
    root.box((0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1), 28.0), (wx1 - wx0, wy1 - wy0, 56.0), p["office_white"])
    for fz in range(4, 55, 3):
        for bx_i in range(14):
            bx_c = wx0 + 2.0 + bx_i * 3.25
            _quad_v(root, bx_c + 1.1, wy1 + 0.05, bx_c - 1.1, wy1 + 0.05, float(fz), float(fz) + 2.1, p["office_glass"])
            _quad_v(root, wx1 + 0.05, wy0 + 1.2, wx1 + 0.05, wy1 - 0.6, float(fz), float(fz) + 2.1, p["office_glass"])
    # Receding office towers further west (`lx in [-165, -108], ly in [-499.8, -491.5]`) & north-side red retail accent (`E13_axis` far right!)
    root.box((-136.0, -495.6, 23.0), (48.0, 8.2, 46.0), p["res_beige"])
    root.box((-24.0, -441.0, 9.5), (36.0, 14.0, 19.0), p["red_accent"])
    root.box((-92.0, -440.0, 18.0), (54.0, 16.0, 36.0), p["office_white"])


def _build_site_b_silo_city_lofts(root, p) -> None:
    """Sub-Site B (`E13_facade`): Yanhai Silo City (`沿海赛洛城`) Minimalist White-Grey Stepped Geometric Lofts & Retail."""
    bz = LOFT_TERRACE_Z  # 0.75 m

    # 1. Hero Yanhai Silo City Geometric Loft Apartment Building (`lx in [116.5, 206.0], ly in [-26.0, -6.2], Z = 0.75..32.4 m`)
    # Ground-floor retail podium (`Z = 0.75..5.10 m`) with rear solid wall at `ly = -10.2` (3.7 m behind `ly = -6.5` displays!)
    root.box((161.2, -18.1, 2.95), (89.5, 15.8, 4.45), p["loft_charcoal"])
    root.box((161.2, -7.8, 4.95), (90.0, 3.4, 0.55), p["loft_white"])
    _quad_v(root, 205.5, -6.25, 117.0, -6.25, bz + 0.05, 4.68, p["shop_glass"])

    # Colorful neighborhood 1F shop fascias (`家常菜 / 链家 / 牛肉面 / 便利店`) + 4 `storefront.display` bays!
    shop_specs = (
        (124.0, 11.5, p["sign_blue"], "精选房产 · 社区服务"),
        (138.5, 13.0, p["sign_red"], "赛洛城私房牛肉面"),
        (154.0, 13.5, p["loft_charcoal"], "鲜果超市 · 烘焙坊"),
        (170.5, 14.0, p["sign_red"], "京味家常菜 · 烤鸭"),
        (188.0, 15.0, p["sign_blue"], "百子湾生活药房"),
    )
    disp_tones = (p["sign_red"], p["sign_yellow"], p["sign_white"], p["sign_blue"])
    for idx, (sx_c, sw, s_mat, s_txt) in enumerate(shop_specs):
        root.box((sx_c, -6.02, 4.35), (sw - 0.4, 0.24, 0.82), s_mat)
        # Facing North (`+Y`, toward Baiziwan South 1st Rd) => `local_yaw = pi`!
        root.text_3d(s_txt, (sx_c, -5.85, 4.35), 0.34, p["sign_white"], local_yaw=3.14159265, max_width=sw - 1.2, bold=True, depth=0.04)
        if idx < 4:
            # `storefront.display` probes along local `+Y` into shop!
            # Since shop interior is to the South (`-Y`), `local_yaw = pi` points local `+Y` South (`-Y`) toward `ly = -10.2` (3.7 m clear!)
            storefront_display(
                root.child((sx_c, -6.50, bz), 3.14159265),
                3.40,
                idx + 1,
                p["loft_charcoal"],
                p["shop_soffit"],
                p["loft_white"],
                disp_tones,
                clear_depth=2.45,
            )

    # Signature Vertical White-and-Yellow Community Monument Pylon at NW Corner (`(116.2, -1.8)`, prominent in `E13_facade` center!)
    root.box((116.2, -1.8, 4.4), (1.85, 1.85, 7.3), p["loft_white"])
    root.box((116.2, -1.8, 4.8), (1.92, 1.92, 1.95), p["sign_yellow"])
    root.text_3d("赛洛城", (115.18, -1.8, 6.9), 0.42, p["loft_charcoal"], local_yaw=-1.5707963, max_width=1.6, bold=True, depth=0.03)

    # Upper Geometric Bauhaus Loft Apartment Massing (`Z = 5.10..32.4 m`):
    # Alternating projecting crisp white cubic modules & recessed cool slate-grey modules with stepped roofline & rose-pink balcony accents!
    loft_modules = (
        # (x0, x1, y_front, z_top, mat_key, has_pink_balcony)
        (117.0, 128.5, -6.4, 28.8, "loft_white", False),
        (128.5, 138.0, -7.4, 32.4, "loft_white", False),
        (138.0, 149.0, -8.3, 30.2, "loft_slate", True),
        (149.0, 160.5, -6.6, 31.8, "loft_white", False),
        (160.5, 171.0, -7.8, 27.6, "loft_slate", True),
        (171.0, 183.5, -6.5, 30.6, "loft_white", False),
        (183.5, 194.5, -7.6, 28.4, "loft_slate", True),
        (194.5, 205.5, -6.6, 29.8, "loft_white", False),
    )
    for mx0, mx1, yf, zt, m_key, pink_acc in loft_modules:
        mcx, mwx = 0.5 * (mx0 + mx1), mx1 - mx0
        root.box((mcx, 0.5 * (yf - 24.5), 0.5 * (5.10 + zt)), (mwx, -yf + 24.5 - 31.0 if False else (yf - (-24.5)), zt - 5.10), p[m_key])
        # Geometric rooftop cubic penthouse frame (`E13_facade` signature stepped Bauhaus skyline!)
        if m_key == "loft_white":
            root.box((mcx - 0.12 * mwx, yf - 2.4, zt + 1.15), (0.68 * mwx, 4.8, 2.30), p["loft_white"])
            _quad_v(root, mcx + 0.12 * mwx, yf - 0.05, mcx - 0.36 * mwx, yf - 0.05, zt + 0.45, zt + 1.95, p["loft_glass"])

        n_fl = int((zt - 5.10) // 3.25)
        for fi in range(n_fl):
            fz0 = 5.30 + fi * 3.25
            for col_off in (-0.25 * mwx, 0.23 * mwx):
                wx_c = mcx + col_off
                # Projecting geometric white window hood / box surround
                root.box((wx_c, yf + 0.16, fz0 + 1.25), (2.25, 0.36, 2.28), p["loft_white"] if m_key == "loft_white" else p["loft_slate"])
                _quad_v(root, wx_c + 0.92, yf + 0.35, wx_c - 0.92, yf + 0.35, fz0 + 0.30, fz0 + 2.18, p["loft_glass"])
            # Muted terracotta-rose balcony spandrel panels (`E13_facade` middle & right bays!)
            if pink_acc and fi % 2 == 1:
                root.box((mcx + 0.22 * mwx, yf + 0.42, fz0 + 0.55), (2.60, 0.52, 0.88), p["loft_pink"])

        # West end facade windows (`mx0 = 117.0`, visible on left return of Loft building in `E13_facade`!)
        if mx0 < 118.0:
            for fi in range(n_fl):
                fz0 = 5.30 + fi * 3.25
                for wy_w in (-10.0, -14.8, -19.6):
                    _quad_v(root, mx0 - 0.05, wy_w - 1.0, mx0 - 0.05, wy_w + 1.0, fz0 + 0.35, fz0 + 2.15, p["loft_glass"])

    # Foreground Right Burgundy-Brown 2F Retail Pavilion (`SPA`, `lx in [99.5, 112.5], ly in [-14.0, -4.2], Z = 0.75..8.4 m`, `E13_facade` far right!)
    root.box((106.0, -9.1, 4.55), (12.8, 9.8, 7.6), p["burgundy_pav"])
    root.box((106.0, -3.8, 4.25), (13.2, 1.4, 0.55), p["burgundy_pav"])
    root.box((103.2, -2.5, 2.35), (0.85, 0.25, 2.45), p["sign_red"])
    root.text_3d("SPA", (103.2, -2.32, 2.45), 0.36, p["sign_white"], local_yaw=3.14159265, max_width=0.72, bold=True, depth=0.03)

    # Receding Warm-Ochre 9F Apartments further east on south side (`lx in [214.0, 315.0], ly in [-28.0, -7.0]`, `E13_facade` center-horizon!)
    for rx0, rx1, zt in ((214.0, 260.0, 28.5), (268.0, 316.0, 29.5)):
        root.box((0.5 * (rx0 + rx1), -17.5, 0.5 * zt), (rx1 - rx0, 20.0, zt), p["res_peach"])
        for fz in range(4, int(zt) - 1, 3):
            root.box((0.5 * (rx0 + rx1), -7.4, float(fz)), (rx1 - rx0 + 0.2, 0.25, 0.24), p["res_trim"])

    # 2. North Side (`+Y`, Left of `E13_facade`) High-Rise & Stepped Residential Blocks!
    # Immediate-left 18F Beige Residential Tower (`w1318092978`, `lx in [93.0, 128.0], ly in [31.5, 58.0], Z = 0..55.0 m`, `E13_facade` far left!)
    root.box((110.5, 44.8, 27.5), (35.0, 26.5, 55.0), p["res_beige"])
    root.box((110.5, 30.6, 2.4), (35.4, 2.2, 4.8), p["sign_blue"])
    for fz in range(6, 53, 3):
        root.box((110.5, 31.4, float(fz)), (35.2, 0.24, 0.22), p["res_trim"])
        for bx_l in range(96, 126, 5):
            _quad_v(root, float(bx_l), 31.42, float(bx_l) + 2.6, 31.42, float(fz) + 0.35, float(fz) + 2.2, p["loft_glass"])

    # Left-midground 11F Stepped Peach-Ochre Apartment Block (`w1318092977`, `lx in [148.0, 198.0], ly in [31.5, 56.0], Z = 0..33.0 m`, `E13_facade` mid-left!)
    root.box((173.0, 43.8, 15.0), (50.0, 24.5, 30.0), p["res_peach"])
    root.box((166.0, 43.8, 31.8), (26.0, 22.0, 3.6), p["res_peach"])
    for fz in range(5, 29, 3):
        root.box((173.0, 31.4, float(fz)), (50.2, 0.28, 0.24), p["res_trim"])
        for bx_m in range(151, 196, 6):
            _quad_v(root, float(bx_m), 31.42, float(bx_m) + 2.8, 31.42, float(fz) + 0.35, float(fz) + 2.2, p["loft_glass"])

    # Distant left 16F Cream Residential Towers (`lx in [212.0, 312.0], ly in [32.0, 58.0]`)
    root.box((242.0, 45.0, 24.0), (44.0, 24.0, 48.0), p["res_beige"])
    root.box((292.0, 45.0, 23.0), (38.0, 24.0, 46.0), p["loft_white"])

    # Behind-camera west blocks (`lx in [-48.0, +72.0]`) so `Baiziwan_Offset` & reflections are sealed
    root.box((28.0, -20.0, 14.0), (64.0, 22.0, 28.0), p["loft_slate"])
    root.box((26.0, 44.0, 18.0), (66.0, 24.0, 36.0), p["res_beige"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_site_a_viaduct_and_towers(root, p)
    _build_site_b_silo_city_lofts(root, p)
