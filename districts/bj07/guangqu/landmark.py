"""BJ07 C12 `guangqu` landmark upgrade — Curtain-wall rhythm on left white tower, grounded overpass stair & Loft setbacks.

Direct BJ07 improvements from comparing `E13_axis` & `E13_facade` against BJ06 renders:
  1. Left White Office High-Rise (`给左侧白墙补有依据的幕墙节奏`, `lx in [-76, -28], ly in [-499.8, -491.5]`):
     replaces the huge blank white east wall in `BJ06 · Ref_E13_axis` with a realistic Beijing white precast-fin &
     recessed dark-glass modular office facade across BOTH the east (`+X`) and north (`+Y`) elevations, complete
     with vertical pilasters every 2.6 m, floor spandrels, 2F dark-granite corner lobby colonnade, and red rooftop signage!
  2. Viaduct Beam-to-Pier Layering & Grounded Overpass Stairway (`明确过街梯道落脚和梁柱分层`, `禁向南格硬接`):
     - Adds explicit concrete bearing pedestals & dark elastomeric bridge bearing pads (`支座垫石与橡胶支座`) separating
       every transverse pier cap beam from the 6 longitudinal box-girder ribs, plus pier chamfer bases & drainage pipes.
     - Replaces the ambiguous cross-border ramp stub with a self-contained **grounded pedestrian overpass stair flight
       & intermediate resting landing (`lx in [4.8, 22.8], ly = -494.0, Z = 0.15 -> 7.45 m`)** landing cleanly on the
       south sidewalk inside `core` (`Y >= -3000`, zero forced south-cell mainline hookup!).
     - Replaces the flat bright-red box on the far right (`(-24, -441)`) with a fenestrated multi-story commercial building.
  3. Baiziwan South 1st Rd Setbacks & Ground-Floor Retail (`百子湾南一路另做退台、首层和停车`):
     adds upper-floor stepped terrace setbacks (`退台`) with glass railings & cantilevered loggia frames on Yanhai Silo City,
     projecting shop awnings, blade signs & recessed doorways (`首层`), plus ground-floor retail fenestration on the opposite
     north-side 18F beige tower (`w1318092978`, replacing its flat blue podium wall!).
"""
from __future__ import annotations

from beijing_assets.storefront import display as storefront_display
from street import LOFT_TERRACE_Z


def _palette(ir):
    return {
        "via_conc_lt": ir.mat("GQ_L_ViaductConcLt", "#a6a298", kind="plain", rough=0.76),
        "via_conc_mid": ir.mat("GQ_L_ViaductConcMid", "#868279", kind="plain", rough=0.80),
        "via_soffit_dk": ir.mat("GQ_L_ViaductSoffit", "#585650", kind="plain", rough=0.84),
        "via_bearing": ir.mat("GQ_L_BridgeBearing", "#25272a", kind="plain", rough=0.72),
        "via_rail": ir.mat("GQ_L_OverpassRail", "#b5bbc1", kind="metal", rough=0.32, metal=0.68),
        "office_white": ir.mat("GQ_L_OfficeWhite", "#e4e3de", kind="plain", rough=0.58),
        "office_fin": ir.mat("GQ_L_OfficeFin", "#cfcdc6", kind="plain", rough=0.62),
        "office_base": ir.mat("GQ_L_OfficeBaseDark", "#2f343b", kind="plain", rough=0.54),
        "office_glass": ir.mat("GQ_L_OfficeGlass", "#293f52", kind="facade_glass", rough=0.085, metal=0.26),
        "red_accent": ir.mat("GQ_L_NorthRedBldg", "#8f322e", kind="plain", rough=0.68),
        "loft_white": ir.mat("GQ_L_LoftWhite", "#e1e0db", kind="plain", rough=0.60),
        "loft_slate": ir.mat("GQ_L_LoftSlateGrey", "#767d86", kind="plain", rough=0.66),
        "loft_charcoal": ir.mat("GQ_L_LoftShadow", "#282e36", kind="plain", rough=0.76),
        "loft_pink": ir.mat("GQ_L_LoftRoseAccent", "#b67e7b", kind="plain", rough=0.64),
        "loft_glass": ir.mat("GQ_L_LoftGlass", "#273b4b", kind="facade_glass", rough=0.08, metal=0.20),
        "balcony_glass": ir.mat("GQ_L_BalconyGlass", "#4c6675", kind="glass", rough=0.10),
        "shop_glass": ir.mat("GQ_L_ShopGlass", "#23323c", kind="glass", rough=0.06),
        "shop_soffit": ir.mat("GQ_L_ShopWarm", "#dfae66", kind="plain", rough=0.48, emit=0.30),
        "sign_red": ir.mat("GQ_L_SignRed", "#c22f29", kind="paint", rough=0.44, emit=0.22),
        "sign_blue": ir.mat("GQ_L_SignBlue", "#22589c", kind="paint", rough=0.42, emit=0.18),
        "sign_green": ir.mat("GQ_L_SignGreen", "#266e46", kind="paint", rough=0.44, emit=0.16),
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
    """Sub-Site A (`E13_axis`): Layered Box-Girder & Bearings, Grounded Overpass Stairway, and Fenestrated Left Office Tower."""
    x0, x1 = -248.0, 132.0
    xm, xspan = 0.5 * (x0 + x1), x1 - x0
    rib_ys = (-474.8, -471.4, -468.0, -464.4, -460.8, -457.2)

    # 1. Main Continuous Elevated Multi-Rib Box-Girder Viaduct (`Z = 7.30..10.25 m` — distinct 0.25 m bearing gap above pier caps!)
    root.box((xm, -466.0, 9.02), (xspan, 20.8, 0.48), p["via_conc_lt"])
    root.box((xm, -476.15, 9.74), (xspan, 0.50, 1.02), p["via_conc_lt"])
    root.box((xm, -455.85, 9.74), (xspan, 0.50, 1.02), p["via_conc_lt"])
    # Transverse expansion-joint dark seams on deck fascia every 34 m
    for ry_rib in rib_ys:
        root.box((xm, ry_rib, 8.05), (xspan, 1.32, 1.48), p["via_conc_mid"])
    root.box((xm, -466.0, 8.70), (xspan - 0.2, 19.6, 0.22), p["via_soffit_dk"])

    # 2. Regular Under-Viaduct Piers, Cross-Beams (`Z = 5.55..7.05 m`) & Explicit Bridge Bearing Pads (`Z = 7.05..7.31 m`!)
    for px in (-202.0, -168.0, -134.0, -100.0, -66.0, -32.0, 36.0, 70.0, 104.0):
        # Chamfered lower plinth (`Z = 0..1.05 m`), shaft (`Z = 1.05..5.55 m`) & neck reveal
        root.box((px, -470.2, 0.58), (2.55, 2.85, 1.02), p["via_conc_lt"])
        root.box((px, -470.2, 3.30), (2.12, 2.42, 4.45), p["via_conc_mid"])
        root.box((px, -470.2, 5.48), (2.28, 2.58, 0.18), p["via_soffit_dk"])
        root.box((px, -460.2, 0.58), (2.40, 2.70, 1.02), p["via_conc_lt"])
        root.box((px, -460.2, 3.30), (2.02, 2.32, 4.45), p["via_conc_mid"])
        # Transverse pier cap beam (`Z = 5.55..7.05 m`) + 6 Elastomeric Bearing Pads under each longitudinal girder rib!
        root.box((px, -466.0, 6.30), (2.38, 19.4, 1.50), p["via_conc_lt"])
        for ry_b in rib_ys:
            root.box((px, ry_b, 7.12), (0.95, 1.05, 0.14), p["via_conc_lt"])
            root.box((px, ry_b, 7.25), (0.76, 0.86, 0.13), p["via_bearing"])
        # Vertical PVC drainage downspout along pier flank
        root.cylinder((px + 1.12, -471.3, 0.18), (px + 1.12, -471.3, 8.85), 0.075, p["via_soffit_dk"], 8)

    # 3. Foreground Haunched Portal Bent (`lx = +3.5`) with Bearing Pads & Grounded South-Sidewalk Stairway (`明确过街梯道落脚`!)
    px_h = 3.5
    root.box((px_h, -470.2, 0.58), (2.62, 2.92, 1.05), p["via_conc_lt"])
    root.box((px_h, -470.2, 3.18), (2.24, 2.54, 4.18), p["via_conc_mid"])
    root.box((px_h, -470.2, 5.22), (2.42, 2.72, 0.16), p["via_soffit_dk"])
    # Left sidewalk/bike-lane hammerhead pier (`(3.5, -486.6)`) with distinct base plinth, shaft & bearing cap!
    root.box((px_h, -486.6, 0.52), (1.82, 1.92, 0.90), p["via_conc_lt"])
    root.box((px_h, -486.6, 3.45), (1.52, 1.62, 5.00), p["via_conc_mid"])
    root.box((px_h, -486.6, 6.12), (1.98, 2.58, 0.42), p["via_conc_lt"])
    root.box((px_h, -486.6, 6.36), (1.40, 1.80, 0.12), p["via_bearing"])

    haunch_pts = [
        (-487.8, 6.42), (-478.5, 6.42), (-474.0, 5.25), (-456.2, 5.25),
        (-456.2, 7.06), (-487.8, 7.06),
    ]
    hv = [(px_h - 1.18, y, z) for y, z in haunch_pts] + [(px_h + 1.18, y, z) for y, z in haunch_pts]
    n_h = len(haunch_pts)
    hf = [tuple(range(n_h)), tuple(reversed(range(n_h, 2 * n_h)))]
    for i in range(n_h):
        j = (i + 1) % n_h
        hf.append((i, n_h + i, n_h + j, j))
    root.mesh(hv, hf, p["via_conc_lt"])
    # Explicit bearing blocks between haunched portal beam (`Z = 7.06`) and main viaduct ribs (`Z = 7.31`)!
    for ry_b in rib_ys:
        root.box((px_h, ry_b, 7.13), (1.02, 1.08, 0.14), p["via_conc_lt"])
        root.box((px_h, ry_b, 7.25), (0.82, 0.88, 0.13), p["via_bearing"])

    # Transverse Overpass Walkway (`lx = 3.5, ly in [-494.6, -476.0], Z = 7.06..7.68 m`) extending cleanly to South Sidewalk Stair Head!
    root.box((px_h, -485.3, 7.37), (2.56, 18.6, 0.62), p["via_conc_lt"])
    # South stair-head support column grounded on south sidewalk (`(3.5, -494.0)`, clear of red bike lane & tactile strip!)
    root.box((px_h, -494.0, 0.48), (1.15, 1.15, 0.66), p["via_conc_lt"])
    root.cylinder((px_h, -494.0, 0.80), (px_h, -494.0, 7.10), 0.42, p["via_conc_mid"], 14)
    for side_x in (-1.18, 1.18):
        root.box((px_h + side_x, -485.3, 8.72), (0.06, 18.5, 0.06), p["via_rail"])
        for ky_r in range(35):
            ry_p = -494.2 + ky_r * 0.52
            root.box((px_h + side_x, ry_p, 8.20), (0.035, 0.035, 1.04), p["via_rail"])

    # Complete Grounded Pedestrian Overpass Stairway along South Sidewalk (`lx in [4.7, 23.2], ly = -494.0, Z = 0.15 -> 7.38 m` inside `core`!)
    #   - Upper stair flight (`lx: 4.7 -> 12.7, Z: 7.38 -> 3.85 m`)
    #   - Intermediate resting landing (`lx in [12.7, 15.1], Z = 3.85 m`) supported on twin steel/concrete columns (`lx = 13.9`)
    #   - Lower stair flight (`lx: 15.1 -> 23.1, Z: 3.85 -> 0.15 m`) with grounded concrete landing pad at `(23.6, -494.0, Z = 0.15 m)`!
    root.beam((4.7, -494.0, 7.22), (12.7, -494.0, 3.72), 2.15, 0.36, p["via_conc_lt"])
    root.box((13.9, -494.0, 3.72), (2.50, 2.20, 0.36), p["via_conc_lt"])
    root.cylinder((13.9, -494.0, 0.15), (13.9, -494.0, 3.58), 0.34, p["via_conc_mid"], 12)
    root.beam((15.1, -494.0, 3.72), (23.1, -494.0, 0.22), 2.15, 0.36, p["via_conc_lt"])
    root.box((23.6, -494.0, 0.22), (1.80, 2.30, 0.16), p["via_conc_lt"])
    # Individual stepped stair treads & continuous twin steel handrails + vertical balusters!
    for st_k in range(14):
        u_hi = (st_k + 0.5) / 14.0
        root.box((4.7 + u_hi * 8.0, -494.0, 7.38 - u_hi * 3.53), (0.60, 2.04, 0.14), p["via_conc_mid"])
        root.box((15.1 + u_hi * 8.0, -494.0, 3.85 - u_hi * 3.62), (0.60, 2.04, 0.14), p["via_conc_mid"])
    for sy_r in (-1.04, 1.04):
        yy_r = -494.0 + sy_r
        root.beam((4.7, yy_r, 8.42), (12.7, yy_r, 4.90), 0.055, 0.055, p["via_rail"])
        root.beam((12.7, yy_r, 4.90), (15.1, yy_r, 4.90), 0.055, 0.055, p["via_rail"])
        root.beam((15.1, yy_r, 4.90), (23.3, yy_r, 1.18), 0.055, 0.055, p["via_rail"])
        for kb_p in range(19):
            xb_p = 5.0 + kb_p * 1.0
            zb_p = 7.35 - (xb_p - 4.7) * 0.44 if xb_p < 12.7 else (3.85 if xb_p <= 15.1 else 3.85 - (xb_p - 15.1) * 0.45)
            root.cylinder((xb_p, yy_r, max(0.15, zb_p)), (xb_p, yy_r, max(1.15, zb_p + 1.02)), 0.022, p["via_rail"], 6)

    root.box((-112.0, -481.5, 7.10), (2.2, 14.0, 1.25), p["via_conc_lt"])
    root.box((-112.0, -488.0, 3.30), (1.5, 1.6, 6.4), p["via_conc_mid"])

    # 4. Articulated Left White High-Rise Gridded Curtain-Wall Office Tower (`给左侧白墙补有依据的幕墙节奏`!)
    #    Full modular curtain-wall fenestration, vertical fins & spandrels across BOTH East (`wx1 = -28.0`) AND North (`wy1 = -491.5`)!
    wx0, wx1 = -76.0, -28.0
    wy0, wy1 = -499.55, -491.50
    # 2-story dark-granite & glass corner lobby colonnade (`Z = 0.0..6.8 m`)
    root.box((0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1), 3.4), (wx1 - wx0 - 0.6, wy1 - wy0 - 0.4, 6.8), p["office_base"])
    for cx_col in range(-74, -26, 6):
        root.box((float(cx_col), wy1 - 0.25, 3.4), (0.68, 0.58, 6.8), p["office_white"])
    root.box((-28.25, wy0 + 1.5, 3.4), (0.58, 0.68, 6.8), p["office_white"])
    root.box((-34.0, wy1 + 0.55, 6.85), (14.5, 1.4, 0.36), p["office_base"])  # Corner lobby canopy

    # Upper modular white precast & dark-glass curtain wall (`Z = 6.8..56.0 m`)
    root.box((0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1), 31.4), (wx1 - wx0, wy1 - wy0, 49.2), p["office_white"])
    root.box((0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1), 56.35), (wx1 - wx0 + 0.5, wy1 - wy0 + 0.5, 0.70), p["office_fin"])
    # Vertical projecting precast fins on North face (`every 3.0 m`) & East face (`every 2.5 m` — eliminates blank white east wall!)
    for bx_i in range(16):
        fx_n = wx0 + 1.5 + bx_i * 3.0
        root.box((fx_n, wy1 + 0.10, 31.4), (0.42, 0.24, 49.2), p["office_fin"])
    for by_e in range(4):
        fy_e = wy0 + 0.6 + by_e * 2.45
        root.box((wx1 + 0.10, fy_e, 31.4), (0.24, 0.42, 49.2), p["office_fin"])
    for fz in range(7, 55, 3):
        root.box((0.5 * (wx0 + wx1), wy1 + 0.06, float(fz) - 0.2), (wx1 - wx0 + 0.15, 0.14, 0.35), p["office_white"])
        root.box((wx1 + 0.06, 0.5 * (wy0 + wy1), float(fz) - 0.2), (0.14, wy1 - wy0 + 0.15, 0.35), p["office_white"])
        for bx_i in range(15):
            bx_c = wx0 + 3.0 + bx_i * 3.0
            _quad_v(root, bx_c + 1.08, wy1 + 0.04, bx_c - 1.08, wy1 + 0.04, float(fz) + 0.15, float(fz) + 2.35, p["office_glass"])
        for by_e in range(3):
            by_c = wy0 + 1.82 + by_e * 2.45
            _quad_v(root, wx1 + 0.04, by_c - 0.85, wx1 + 0.04, by_c + 0.85, float(fz) + 0.15, float(fz) + 2.35, p["office_glass"])
    # Rooftop crimson corporate emblem visible at top-left edge of `E13_axis`!
    root.text_3d("金长安大厦", (-27.82, -495.5, 54.4), 1.35, p["sign_red"], local_yaw=1.5707963, max_width=7.5, bold=True, depth=0.10)

    # Receding western commercial tower & detailed north-side terracotta commercial building (replacing flat red block!)
    root.box((-136.0, -495.6, 23.0), (48.0, 8.2, 46.0), p["res_beige"])
    for fz_w in range(6, 44, 4):
        _quad_v(root, -111.95, -498.8, -111.95, -492.2, float(fz_w), float(fz_w) + 2.4, p["office_glass"])

    # North-right commercial block (`lx in [-42, -6], ly in [-443, -429], Z = 0..19.5 m`, visible under girder on right of `E13_axis`!)
    root.box((-24.0, -436.0, 9.75), (36.0, 14.0, 19.5), p["red_accent"])
    root.box((-24.0, -443.1, 2.2), (36.4, 0.4, 4.4), p["office_base"])
    for fz_r in (5.6, 9.4, 13.2, 16.8):
        root.box((-24.0, -443.1, fz_r - 0.25), (36.4, 0.3, 0.32), p["res_trim"])
        for rx_w in range(-39, -8, 5):
            _quad_v(root, float(rx_w) + 3.4, -443.08, float(rx_w), -443.08, fz_r, fz_r + 2.3, p["office_glass"])
    root.box((-92.0, -440.0, 18.0), (54.0, 16.0, 36.0), p["office_white"])


def _build_site_b_silo_city_lofts(root, p) -> None:
    """Sub-Site B (`E13_facade`): Yanhai Silo City Upper Setbacks (`退台`), Rich 1F Shopfronts (`首层`) & Opposite Retail Podium."""
    bz = LOFT_TERRACE_Z  # 0.75 m

    # 1. Hero Yanhai Silo City Geometric Loft Apartment Building (`lx in [116.5, 206.0], ly in [-26.0, -6.2]`)
    root.box((161.2, -18.1, 2.95), (89.5, 15.8, 4.45), p["loft_charcoal"])
    root.box((161.2, -7.2, 5.05), (90.6, 4.6, 0.62), p["loft_white"])
    # Structural 1F stone piers separating the shop bays (`首层柱廊纵深`)
    for px_col in (117.2, 131.0, 145.8, 161.5, 178.5, 196.2, 205.4):
        root.box((px_col, -6.15, 2.85), (0.85, 0.75, 4.20), p["loft_white"])
    _quad_v(root, 205.5, -6.25, 117.0, -6.25, bz + 0.05, 4.72, p["shop_glass"])

    shop_specs = (
        (124.0, 11.8, p["sign_blue"], "精选房产 · 社区服务"),
        (138.4, 13.2, p["sign_red"], "赛洛城私房牛肉面"),
        (153.6, 13.6, p["sign_green"], "鲜果生活超市 · 烘焙"),
        (170.0, 14.2, p["sign_red"], "京味家常菜 · 烤鸭"),
        (187.4, 15.2, p["sign_blue"], "百子湾阳光药房"),
    )
    disp_tones = (p["sign_red"], p["sign_yellow"], p["sign_white"], p["sign_blue"])
    for idx, (sx_c, sw, s_mat, s_txt) in enumerate(shop_specs):
        # Projecting illuminated 1F fascia box + sloped shop awning + double-sided perpendicular blade sign!
        root.box((sx_c, -5.85, 4.38), (sw - 0.5, 0.48, 0.86), s_mat)
        root.box((sx_c, -5.25, 3.68), (sw - 1.4, 1.15, 0.14), s_mat)
        root.box((sx_c + 0.42 * sw, -5.10, 3.15), (0.14, 0.95, 0.75), p["sign_yellow"] if idx % 2 == 0 else s_mat)
        root.text_3d(s_txt, (sx_c, -5.56, 4.38), 0.35, p["sign_white"], local_yaw=3.14159265, max_width=sw - 1.3, bold=True, depth=0.04)
        if idx < 4:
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

    # Vertical White-and-Yellow Community Monument Pylon (`(116.2, -1.8)`) + Community Directory Stand (`(111.5, 4.2)`)
    root.box((116.2, -1.8, 4.4), (1.85, 1.85, 7.3), p["loft_white"])
    root.box((116.2, -1.8, 4.8), (1.94, 1.94, 1.98), p["sign_yellow"])
    root.text_3d("赛洛城", (115.18, -1.8, 6.9), 0.42, p["loft_charcoal"], local_yaw=-1.5707963, max_width=1.6, bold=True, depth=0.03)
    root.box((111.5, 4.2, bz + 1.15), (1.35, 0.22, 1.65), p["sign_green"])

    # Upper Geometric Bauhaus Loft Massing with Explicit Stepped Upper-Floor Setbacks (`退台`!) & Glass Terrace Balustrades
    loft_modules = (
        # (x0, x1, y_front, z_mid_setback, z_top, mat_key, has_pink_balcony)
        (117.0, 128.5, -6.4, 24.8, 29.2, "loft_white", False),
        (128.5, 138.0, -7.4, 28.0, 32.8, "loft_white", False),
        (138.0, 149.0, -8.3, 24.6, 30.2, "loft_slate", True),
        (149.0, 160.5, -6.6, 27.8, 32.0, "loft_white", False),
        (160.5, 171.0, -7.8, 22.8, 27.8, "loft_slate", True),
        (171.0, 183.5, -6.5, 25.6, 30.8, "loft_white", False),
        (183.5, 194.5, -7.6, 23.2, 28.4, "loft_slate", True),
        (194.5, 205.5, -6.6, 25.2, 30.0, "loft_white", False),
    )
    for mx0, mx1, yf, z_sb, zt, m_key, pink_acc in loft_modules:
        mcx, mwx = 0.5 * (mx0 + mx1), mx1 - mx0
        # Main lower/mid Loft body up to `z_sb`
        root.box((mcx, 0.5 * (yf - 24.5), 0.5 * (5.10 + z_sb)), (mwx, yf + 24.5, z_sb - 5.10), p[m_key])
        # Recessed upper-tier setback volume (`退台`, `y_setback = yf - 2.6 m`, `Z = z_sb..zt`) + glass terrace railing!
        yf_sb = yf - 2.6
        root.box((mcx, 0.5 * (yf_sb - 24.5), 0.5 * (z_sb + zt)), (mwx - 0.8, yf_sb + 24.5, zt - z_sb), p[m_key])
        root.box((mcx, yf - 1.3, z_sb + 0.12), (mwx + 0.16, 2.7, 0.24), p["res_trim"])
        _quad_v(root, mx1 - 0.2, yf + 0.02, mx0 + 0.2, yf + 0.02, z_sb + 0.24, z_sb + 1.25, p["balcony_glass"])
        # Open cubic Bauhaus frame crown (`E13_facade` stepped geometric roofline!)
        if m_key == "loft_white":
            root.box((mcx - 0.10 * mwx, yf_sb - 2.0, zt + 1.15), (0.66 * mwx, 4.2, 2.30), p["loft_white"])
            _quad_v(root, mcx + 0.14 * mwx, yf_sb + 0.08, mcx - 0.34 * mwx, yf_sb + 0.08, zt + 0.40, zt + 1.95, p["loft_glass"])

        n_fl = int((z_sb - 5.10) // 3.25)
        for fi in range(n_fl):
            fz0 = 5.30 + fi * 3.25
            for col_off in (-0.25 * mwx, 0.23 * mwx):
                wx_c = mcx + col_off
                root.box((wx_c, yf + 0.22, fz0 + 1.25), (2.32, 0.46, 2.32), p["loft_white"] if m_key == "loft_white" else p["loft_slate"])
                _quad_v(root, wx_c + 0.94, yf + 0.46, wx_c - 0.94, yf + 0.46, fz0 + 0.28, fz0 + 2.20, p["loft_glass"])
            if pink_acc and fi % 2 == 1:
                root.box((mcx + 0.22 * mwx, yf + 0.52, fz0 + 0.55), (2.68, 0.62, 0.92), p["loft_pink"])

        # Upper setback floor windows
        for wx_sb in (mcx - 0.22 * mwx, mcx + 0.22 * mwx):
            _quad_v(root, wx_sb + 0.88, yf_sb + 0.08, wx_sb - 0.88, yf_sb + 0.08, z_sb + 0.65, zt - 0.65, p["loft_glass"])

        if mx0 < 118.0:
            for fi in range(n_fl):
                fz0 = 5.30 + fi * 3.25
                for wy_w in (-9.8, -14.6, -19.4):
                    _quad_v(root, mx0 - 0.05, wy_w - 1.0, mx0 - 0.05, wy_w + 1.0, fz0 + 0.35, fz0 + 2.15, p["loft_glass"])

    # Foreground Right Burgundy-Brown 2F Retail Pavilion (`SPA`, `lx in [99.5, 112.5], ly in [-14.0, -4.2]`) with glazed corner & awning!
    root.box((106.0, -9.1, 4.55), (12.8, 9.8, 7.6), p["burgundy_pav"])
    root.box((106.0, -3.55, 4.15), (13.6, 1.9, 0.48), p["burgundy_pav"])
    _quad_v(root, 112.2, -4.15, 99.8, -4.15, bz + 0.1, 3.85, p["shop_glass"])
    root.box((103.2, -2.4, 2.35), (0.92, 0.26, 2.50), p["sign_red"])
    root.text_3d("SPA", (103.2, -2.22, 2.45), 0.36, p["sign_white"], local_yaw=3.14159265, max_width=0.72, bold=True, depth=0.03)

    for rx0, rx1, zt in ((214.0, 260.0, 28.5), (268.0, 316.0, 29.5)):
        root.box((0.5 * (rx0 + rx1), -17.5, 0.5 * zt), (rx1 - rx0, 20.0, zt), p["res_peach"])
        for fz in range(4, int(zt) - 1, 3):
            root.box((0.5 * (rx0 + rx1), -7.4, float(fz)), (rx1 - rx0 + 0.2, 0.25, 0.24), p["res_trim"])

    # 2. North Side (`+Y`, Left of `E13_facade`) Articulated Ground-Floor Retail & Stepped Apartments!
    #    Replaces the flat solid blue box at the base of the 18F beige tower (`w1318092978`) with stone columns, shop glass & bank/convenience signs!
    root.box((110.5, 44.8, 27.5), (35.0, 26.5, 55.0), p["res_beige"])
    root.box((110.5, 31.4, 2.35), (35.2, 1.8, 4.7), p["loft_charcoal"])
    _quad_v(root, 93.4, 30.45, 127.6, 30.45, 0.16, 3.85, p["shop_glass"])
    for cx_n in range(94, 129, 6):
        root.box((float(cx_n), 30.5, 2.35), (0.65, 0.65, 4.7), p["res_trim"])
    root.box((103.5, 30.15, 4.25), (14.5, 0.35, 0.85), p["sign_blue"])
    root.text_3d("社区便民超市", (103.5, 29.92, 4.25), 0.38, p["sign_white"], local_yaw=0.0, max_width=8.5, bold=True, depth=0.04)
    root.box((119.5, 30.15, 4.25), (14.0, 0.35, 0.85), p["sign_red"])
    for fz in range(6, 53, 3):
        root.box((110.5, 31.4, float(fz)), (35.2, 0.24, 0.22), p["res_trim"])
        for bx_l in range(96, 126, 5):
            _quad_v(root, float(bx_l), 31.42, float(bx_l) + 2.6, 31.42, float(fz) + 0.35, float(fz) + 2.2, p["loft_glass"])

    # Left-midground Stepped Peach-Ochre Apartment Block (`w1318092977`) with 3-tier top setback (`E13_facade` mid-left!)
    root.box((173.0, 43.8, 13.5), (50.0, 24.5, 27.0), p["res_peach"])
    root.box((167.0, 43.8, 29.2), (34.0, 22.0, 4.4), p["res_peach"])
    root.box((161.0, 43.8, 33.2), (20.0, 20.0, 3.6), p["res_peach"])
    root.box((173.0, 31.2, 2.2), (50.2, 0.8, 4.4), p["loft_charcoal"])
    _quad_v(root, 148.5, 30.75, 197.5, 30.75, 0.16, 3.75, p["shop_glass"])
    for fz in range(5, 27, 3):
        root.box((173.0, 31.4, float(fz)), (50.2, 0.28, 0.24), p["res_trim"])
        for bx_m in range(151, 196, 6):
            _quad_v(root, float(bx_m), 31.42, float(bx_m) + 2.8, 31.42, float(fz) + 0.35, float(fz) + 2.2, p["loft_glass"])

    root.box((242.0, 45.0, 24.0), (44.0, 24.0, 48.0), p["res_beige"])
    root.box((292.0, 45.0, 23.0), (38.0, 24.0, 46.0), p["loft_white"])
    root.box((28.0, -20.0, 14.0), (64.0, 22.0, 28.0), p["loft_slate"])
    root.box((26.0, 44.0, 18.0), (66.0, 24.0, 36.0), p["res_beige"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_site_a_viaduct_and_towers(root, p)
    _build_site_b_silo_city_lofts(root, p)
