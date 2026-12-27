"""Anli Rd BRT Central-Island Station (Huizhong Beili) & corridor for BJ03 B06 anli.

Unified local metric ENU frame: `origin = (-4691.4, 10219.2, 0.0)`, `rotation_deg = 0.0`
(+X = East, +Y = North, +Z = Up).
  - Roadway asphalt datum: Z = 0.00 m
  - West & East sidewalks / podium apron: Z = +0.15 m
  - Enclosed Sky-Blue BRT Island Station platform deck: Z = +0.36 m
All vertices stay strictly inside `x in [-28.8, +30.2]` and `y in [-146.0, +336.0]`.
"""

from __future__ import annotations

import math
from random import Random
from beijing_assets.road import worn_tracks,iron_cover


def _dashed_y(
    root,
    x: float,
    y_start: float,
    y_end: float,
    dash: float,
    gap: float,
    width: float,
    z: float,
    mat: int,
    skip_ranges: tuple[tuple[float, float], ...] = (),
) -> None:
    """North-South dashed lane line along constant x."""
    period = dash + gap
    y = y_start
    while y < y_end - 0.3:
        ya = y
        yb = min(y + dash, y_end)
        ym = 0.5 * (ya + yb)
        if not any(lo <= ym <= hi for lo, hi in skip_ranges):
            root.box((x, ym, z - 0.001), (width, yb - ya, 0.002), mat)
        y += period


def _pavement_arrow_ns(root, xc: float, yc: float, z: float, mat: int, dir_sign: float = -1.0) -> None:
    """Southbound (-1.0) or Northbound (+1.0) elongated straight pavement arrow."""
    y_tail = yc - dir_sign * 2.45
    y_neck = yc + dir_sign * 0.70
    y_tip = yc + dir_sign * 2.50
    ya, yb = min(y_tail, y_neck), max(y_tail, y_neck)
    root.quad((xc - 0.09, ya, z), (xc + 0.09, ya, z), (xc + 0.09, yb, z), (xc - 0.09, yb, z), mat)
    if dir_sign < 0:
        root.poly3d(((xc - 0.34, y_neck + 0.08, z), (xc + 0.34, y_neck + 0.08, z), (xc, y_tip, z)), mat)
    else:
        root.poly3d(((xc + 0.34, y_neck - 0.08, z), (xc - 0.34, y_neck - 0.08, z), (xc, y_tip, z)), mat)


def _round_u_arch_divider(
    root,
    x_c: float,
    y0: float,
    y1: float,
    z_base: float,
    white_mat: int,
    foot_mat: int,
) -> None:
    """Signature Beijing white round-top U-arch central steel divider fence (Z = 0..1.10 m)."""
    bay = 2.80
    n_bays = max(1, int(round((y1 - y0) / bay)))
    step = (y1 - y0) / n_bays
    for i in range(n_bays + 1):
        py = y0 + i * step
        # Heavy dark trapezoidal base saddle resting flush on asphalt + white post
        root.box((x_c, py, z_base + 0.032), (0.38, 0.24, 0.064), foot_mat)
        root.box((x_c, py, z_base + 0.56), (0.078, 0.078, 1.02), white_mat)
        root.box((x_c, py, z_base + 1.09), (0.096, 0.096, 0.045), white_mat)
        if i == n_bays:
            break
        ym = py + 0.5 * step
        # Upper & lower horizontal tie rails
        root.box((x_c, ym, z_base + 0.94), (0.052, step, 0.046), white_mat)
        root.box((x_c, ym, z_base + 0.17), (0.048, step, 0.044), white_mat)
        # 9 dense vertical white round-top U-arch loops per bay rising to Z = +1.07 m
        n_loops = 9 if -68.<ym<98. else 5
        pitch = (step - 0.18) / n_loops
        for k in range(n_loops):
            ya = py + 0.12 + k * pitch
            yb = ya + pitch * 0.66
            yc = 0.5 * (ya + yb)
            root.box((x_c, ya, z_base + 0.58), (0.028, 0.024, 0.80), white_mat)
            root.box((x_c, yb, z_base + 0.58), (0.028, 0.024, 0.80), white_mat)
            if not -68.<ym<98.:
                continue
            # Chamfered round-arch crown protruding above the 0.94 m upper rail
            root.beam((x_c, ya, z_base + 0.98), (x_c, yc - 0.025, z_base + 1.06), 0.028, 0.024, white_mat)
            root.beam((x_c, yc - 0.025, z_base + 1.06), (x_c, yc + 0.025, z_base + 1.06), 0.028, 0.024, white_mat)
            root.beam((x_c, yc + 0.025, z_base + 1.06), (x_c, yb, z_base + 0.98), 0.028, 0.024, white_mat)


def _brt_screen_wall_run(
    root,
    x_edge: float,
    y0: float,
    y1: float,
    z_deck: float,
    mats: dict[str, int],
) -> None:
    """Alternating sky-blue mechanism cabinets, paired sliding screen doors & blue picket bays."""
    mod = 3.80
    n_mods = max(1, int(round((y1 - y0) / mod)))
    step = (y1 - y0) / n_mods
    for i in range(n_mods):
        ya = y0 + i * step
        # 1. Solid sky-blue sheet-metal equipment cabinet (1.16 m x 0.25 m x 1.16 m, Z = 0.36..1.52 m)
        yc_cab = ya + 0.58
        root.box((x_edge, yc_cab, z_deck + 0.56), (0.25, 1.16, 1.12), mats["brt_blue"])
        root.box((x_edge, yc_cab, z_deck + 1.14), (0.27, 1.18, 0.05), mats["brt_light_blue"])
        for k in (-1,1):
            root.box((x_edge,yc_cab+.44*k,z_deck+.97),(.267,.035,.035),mats["charcoal"])
            root.box((x_edge,yc_cab+.55*k,z_deck+.56),(.263,.028,1.08),mats["brt_col_blue"])

        # 2. Paired dark-charcoal-framed sliding screen-door panels (1.36 m opening)
        for leaf_off in (1.51, 2.17):
            # Clear aperture and grating. The former glazing was buried in a solid leaf.
            for k in (-1,1):
                root.box((x_edge,ya+leaf_off+.299*k,z_deck+.55),(.10,.043,1.1),mats["charcoal"])
                root.box((x_edge,ya+leaf_off,z_deck+.76+k*.30),(.10,.61,.063),mats["charcoal"])
            for k in range(-2,3):
                root.box((x_edge,ya+leaf_off+.09*k,z_deck+.76),(.06,.021,.58),mats["soffit_grey"])
            root.box((x_edge, ya + leaf_off, z_deck + 0.24), (0.095, 0.56, 0.42), mats["brt_light_blue"])
            root.box((x_edge, ya + leaf_off, z_deck + 0.76), (0.045, 0.54, 0.56), mats["door_glass"])

        # 3. Sky-blue vertical-picket safety railing sub-bay (remaining span)
        yr_0 = ya + 2.52
        yr_1 = ya + step
        yr_m = 0.5 * (yr_0 + yr_1)
        r_span = max(0.3, yr_1 - yr_0)
        root.box((x_edge, yr_m, z_deck + 1.10), (0.065, r_span, 0.052), mats["brt_blue"])
        root.box((x_edge, yr_m, z_deck + 0.58), (0.058, r_span, 0.033), mats["brt_col_blue"])
        root.box((x_edge, yr_m, z_deck + 0.14), (0.055, r_span, 0.045), mats["brt_blue"])
        root.box((x_edge, yr_1 - 0.04, z_deck + 0.57), (0.085, 0.085, 1.14), mats["brt_blue"])
        for p in range(1, 7):
            py_p = yr_0 + r_span * (p / 7.0)
            root.box((x_edge, py_p, z_deck + 0.62), (0.032, 0.028, 0.92), mats["brt_light_blue"])


def _brt_canopy_shelter(
    root,
    y0: float,
    y1: float,
    col_ys: tuple[float, ...],
    z_deck: float,
    mats: dict[str, int],
) -> None:
    """Flat cantilevered dark-charcoal BRT canopy shelter (Z = +0.36..+3.34 m) with amber fascia trim."""
    ym = 0.5 * (y0 + y1)
    span_y = y1 - y0
    # Paired sky-blue steel columns (clear of scene.py waiting passengers) & longitudinal roof girders
    for cy in col_ys:
        for cx in (-9.15, -6.65):
            root.box((cx, cy, z_deck + 0.04), (0.28, 0.28, 0.08), mats["charcoal"])
            root.box((cx, cy, z_deck + 1.38), (0.16, 0.18, 2.68), mats["brt_col_blue"])
        root.box((-7.90, cy, 3.06), (4.85, 0.20, 0.14), mats["charcoal"])

    root.box((-9.15, ym, 3.04), (0.16, span_y - 0.6, 0.14), mats["charcoal"])
    root.box((-6.65, ym, 3.04), (0.16, span_y - 0.6, 0.14), mats["charcoal"])

    # Sleek flat dark-charcoal canopy roof (x in [-10.45, -5.35], Z = +3.12..+3.34 m)
    root.box((-7.90, ym, 3.23), (5.10, span_y, 0.22), mats["charcoal"])
    root.box((-7.90, ym, 3.11), (4.76, span_y - 0.30, 0.025), mats["soffit_grey"])
    # Thin warm amber-gold horizontal accent trim strip around canopy fascia perimeter
    root.box((-5.335, ym, 3.23), (0.03, span_y + 0.02, 0.048), mats["amber_trim"])
    root.box((-10.465, ym, 3.23), (0.03, span_y + 0.02, 0.048), mats["amber_trim"])
    root.box((-7.90, y0 - 0.01, 3.23), (5.12, 0.03, 0.048), mats["amber_trim"])
    root.box((-7.90, y1 + 0.01, 3.23), (5.12, 0.03, 0.048), mats["amber_trim"])

    # Suspended red/navy BRT route map & timetable lightbox panels underneath canopy
    for ly_lb in (y0 + 0.28 * span_y, y0 + 0.72 * span_y):
        for dy in (-.8,.8):
            root.box((-7.9,ly_lb+dy,2.945),(.052,.065,.30),mats["soffit_grey"])
        root.box((-7.90, ly_lb, 2.38), (0.14, 2.45, 0.92), mats["charcoal"])
        root.box((-7.90, ly_lb, 2.32), (0.16, 2.32, 0.72), mats["lightbox"])
        root.box((-7.90, ly_lb, 2.74), (0.165, 2.32, 0.14), mats["crimson_ad"])
        root.box((-7.90, ly_lb, 1.90), (0.165, 2.32, 0.10), mats["brt_col_blue"])
        for step in range(-6,7):
            root.box((-7.9,ly_lb+.15*step,2.26),(.174,.032,.18+.045*(step%3)),mats["soffit_grey"])
        root.box((-7.9,ly_lb,2.52),(.175,2.04,.028),mats["crimson_ad"])


def _municipal_dual_streetlight(
    root,
    x: float,
    y: float,
    z_base: float,
    road_dir: float,
    pole_mat: int,
    dark_mat: int,
    lens_mat: int,
) -> None:
    """10.8 m curved dual-arm silver municipal streetlight & trolleybus span mast."""
    root.cylinder((x, y, z_base), (x, y, z_base + 0.14), 0.25, dark_mat, 10)
    root.cylinder((x, y, z_base + 0.14), (x, y, z_base + 1.05), 0.19, dark_mat, 10, r2=0.16)
    root.cylinder((x, y, z_base + 1.05), (x, y, 10.15), 0.152, pole_mat, 10, r2=0.082)
    # Long roadway arm (+road_dir) & shorter sidewalk arm (-road_dir)
    for side, reach, z_tip in ((road_dir, 2.85, 10.80), (-road_dir, 1.35, 9.45)):
        p0 = (x + side * 0.05, y, z_tip - 0.95)
        p1 = (x + side * 0.52 * reach, y, z_tip - 0.24)
        p2 = (x + side * reach, y, z_tip)
        root.beam(p0, p1, 0.072, 0.080, pole_mat)
        root.beam(p1, p2, 0.060, 0.066, pole_mat)
        root.box((x + side * (reach + 0.18), y, z_tip + 0.02), (0.64, 0.28, 0.10), dark_mat)
        root.box((x + side * (reach + 0.20), y, z_tip - 0.03), (0.48, 0.20, 0.024), lens_mat)


def build_road(ir, root) -> None:
    """Build Anli Rd BRT corridor, Huizhong Beili sky-blue island station, and trolleybus wires."""
    wear = Random(20260802)

    # --- Materials ---
    sub_base = ir.mat("AN_R_SubBase", "#585752", kind="concrete", rough=0.90)
    asphalt_main = ir.mat("AN_R_AsphaltMain", "#43474d", kind="asphalt", rough=0.82)
    asphalt_dark = ir.mat("AN_R_AsphaltDark", "#404247", kind="asphalt", rough=0.85)
    asphalt_light = ir.mat("AN_R_AsphaltLight", "#494d52", kind="asphalt", rough=0.85)
    asphalt_polish = ir.mat("AN_R_AsphaltPolish", "#3e4248", kind="asphalt", rough=0.68)
    asphalt_sanded = ir.mat("AN_R_AsphaltSanded", "#4d5158", kind="asphalt", rough=0.76)
    tar_seam = ir.mat("AN_R_TarSeam", "#23262a", kind="asphalt", rough=0.62)

    brt_terracotta = ir.mat("AN_R_BrtLineRed", "#c87a61", kind="paint", rough=0.46)
    paint_white = ir.mat("AN_R_PaintWhite", "#e8e6df", kind="paint", rough=0.44)
    paint_yellow = ir.mat("AN_R_PaintYellow", "#dfa032", kind="paint", rough=0.44)

    kerb_a = ir.mat("AN_R_GraniteKerbA", "#96958f", kind="stone", rough=0.68)
    kerb_b = ir.mat("AN_R_GraniteKerbB", "#86857f", kind="stone", rough=0.72)
    sidewalk_tiles = (
        ir.mat("AN_R_Walk0", "#a5a49e", kind="stone", rough=0.73),
        ir.mat("AN_R_Walk1", "#9a9993", kind="stone", rough=0.76),
        ir.mat("AN_R_Walk2", "#aeadb6" if False else "#aeada7", kind="stone", rough=0.72),
    )
    platform_deck = ir.mat("AN_R_PlatformDeck", "#9e9f9a", kind="stone", rough=0.72)
    tactile_yellow = ir.mat("AN_R_TactileYellow", "#c69c39", kind="stone", rough=0.64)

    # Signature 1 Sky-Blue BRT Station & White U-Arch Fence palette
    brt_blue = ir.mat("AN_R_BrtSkyBlue", "#3c99d6", kind="paint", rough=0.28, metal=0.14)
    brt_light_blue = ir.mat("AN_R_BrtLightBlue", "#4ea9e4", kind="paint", rough=0.28, metal=0.12)
    brt_col_blue = ir.mat("AN_R_BrtColBlue", "#2978b5", kind="paint", rough=0.30, metal=0.20)
    cabin_cream = ir.mat("AN_R_CabinCream", "#dcd9d0", kind="paint", rough=0.38, metal=0.10)
    cabin_rib = ir.mat("AN_R_CabinRib", "#c8c5bc", kind="paint", rough=0.42, metal=0.12)
    charcoal = ir.mat("AN_R_CharcoalSteel", "#2d3239", kind="metal", rough=0.38, metal=0.58)
    soffit_grey = ir.mat("AN_R_SoffitGrey", "#4a5058", kind="metal", rough=0.42, metal=0.48)
    amber_trim = ir.mat("AN_R_AmberTrim", "#95805b", kind="paint", rough=0.30, metal=0.22)
    hazard_yellow = ir.mat("AN_R_HazardYellow", "#e5b52b", kind="paint", rough=0.32)
    door_glass = ir.mat("AN_R_ScreenGlass", "#21323d", kind="glass", rough=0.09, metal=0.12)

    fence_white = ir.mat("AN_R_FenceWhite", "#d4d2ce", kind="paint", rough=0.30, metal=0.18)
    pole_silver = ir.mat("AN_R_PoleSilver", "#a9b0b7", kind="metal", rough=0.36, metal=0.66)
    wire_dark = ir.mat("AN_R_TrolleyWire", "#22252a", kind="metal", rough=0.48, metal=0.55)
    lamp_lens = ir.mat("AN_R_LampLens", "#ebf1f5", kind="glass", rough=0.14, emit=0.16)

    sign_blue = ir.mat("AN_R_SignBlue", "#1d549c", kind="paint", rough=0.34, metal=0.10)
    sign_white = ir.mat("AN_R_SignWhite", "#f1efe9", kind="paint", rough=0.28, metal=0.06)
    crimson_ad = ir.mat("AN_R_CrimsonAd", "#9c2228", kind="paint", rough=0.32, emit=0.12)
    lightbox = ir.mat("AN_R_Lightbox", "#f0eee8", kind="paint", rough=0.26, emit=0.20)
    cast_iron = ir.mat("AN_R_CastIron", "#36393d", kind="metal", rough=0.56, metal=0.65)

    brt_mats = {
        "brt_blue": brt_blue,
        "brt_light_blue": brt_light_blue,
        "brt_col_blue": brt_col_blue,
        "charcoal": charcoal,
        "soffit_grey": soffit_grey,
        "amber_trim": amber_trim,
        "hazard_yellow": hazard_yellow,
        "door_glass": door_glass,
        "crimson_ad": crimson_ad,
        "lightbox": lightbox,
    }

    y0_cor, y1_cor = -145.0, 335.0
    cor_len = y1_cor - y0_cor
    cor_ym = 0.5 * (y0_cor + y1_cor)
    n_seg = 16
    dy_seg = cor_len / n_seg

    # =========================================================================
    # 0. CONTINUOUS SUB-BASE & SEGMENTED CARRIAGEWAY ASPHALT (Z = 0.00 m)
    # =========================================================================
    for i in range(n_seg):
        ym = y0_cor + (i + 0.5) * dy_seg
        root.box((0.90, ym, -0.14), (58.80, dy_seg, 0.24), sub_base)
        # Continuous Z = 0.00 m asphalt across x in [-20.5, +21.5]
        root.box((0.50, ym, -0.03), (42.00, dy_seg, 0.06), asphalt_main)

    # Tonal asphalt repair patches, longitudinal joints, tire ruts & manhole lids
    for px, py, pw, pl, pmat in (
        (-15.5, -18.0, 3.4, 22.0, asphalt_dark),
        (-3.4, 18.0, 3.2, 24.0, asphalt_light),
        (0.0, 32.0, 3.3, 21.0, asphalt_dark),
        (3.4, 62.0, 3.2, 22.0, asphalt_light),
        (-0.2, 108.0, 3.4, 25.0, asphalt_dark),
        (8.1, 28.0, 3.2, 22.0, asphalt_dark),
        (11.5, 74.0, 3.2, 24.0, asphalt_light),
    ):
        root.box((px, py, 0.0007), (pw, pl, 0.0014), pmat)

    worn_tracks(root.child((0.,0.,.0007),math.pi/2),-90.,203.,
                (15.8,3.56,0.,-3.6,-8.,-11.5,-14.4),asphalt_polish,seed=306)

    for px, py, dx, dy, steps in (
        (-1.4, 4.0, 0.020, 0.52, 30),
        (1.6, 12.0, -0.018, 0.48, 28),
        (-3.2, -2.0, 0.022, 0.50, 24),
        (0.6, 22.0, 0.32, 0.02, 10),
    ):
        for _ in range(steps):
            qx = px + dx + wear.uniform(-0.04, 0.04)
            qy = py + dy + wear.uniform(-0.04, 0.04)
            root.beam((px, py, 0.0022), (qx, qy, 0.0022), wear.uniform(0.014, 0.028), 0.0012, tar_seam)
            px, py = qx, qy

    for mx, my in ((-1.2, 8.5), (2.1, 37.0), (-2.4, 78.0), (9.8, 34.0), (-14.2, 16.0)):
        iron_cover(root,mx,my,cast_iron,asphalt_dark)

    # =========================================================================
    # 1. WEST SIDEWALK & PODIUM APRON (x in [-28.5, -20.5], Z = +0.15 m)
    # =========================================================================
    for i in range(n_seg):
        ym = y0_cor + (i + 0.5) * dy_seg
        root.box((-24.50, ym, 0.075), (8.00, dy_seg, 0.150), sidewalk_tiles[i % 3])
    for k in range(240):
        ky = y0_cor + (k + 0.5) * 2.0
        root.box((-20.62, ky, 0.076), (0.24, 1.96, 0.152), kerb_a if k % 2 == 0 else kerb_b)
        if k % 11 == 4:
            root.box((-20.28, ky, 0.004), (0.34, 0.68, 0.006), cast_iron)
    root.box((-22.80, cor_ym, 0.1525), (0.38, cor_len - 1.0, 0.003), tactile_yellow)

    # =========================================================================
    # 2. WEST BRT / AUXILIARY SOUTHBOUND CARRIAGEWAY (x in [-20.5, -10.3], Z = 0.00 m)
    # =========================================================================
    xwalk_skips = ((-41.0, -35.5), (83.5, 89.0))
    root.box((-20.15, cor_ym, 0.0034), (0.15, cor_len - 1.0, 0.0020), paint_white)
    root.box((-10.60, cor_ym, 0.0034), (0.16, cor_len - 1.0, 0.0020), brt_terracotta)
    _dashed_y(root, -15.35, -142.0, 332.0, 4.0, 6.0, 0.18, 0.0044, brt_terracotta, xwalk_skips)

    # =========================================================================
    # 3. SIGNATURE 1 — ENCLOSED SKY-BLUE BRT ISLAND STATION (HUIZHONG BEILI)
    # =========================================================================
    # Elevated granite platform base: x in [-10.3, -5.5] (4.8 m wide), y in [-31.0, +79.0], deck Z = +0.36 m
    z_brt = 0.36
    root.box((-7.90, 24.0, 0.18), (4.80, 110.0, 0.36), platform_deck)
    for ky_p in range(-30, 79, 2):
        km = kerb_a if (ky_p // 2) % 2 == 0 else kerb_b
        root.box((-5.60, ky_p + 0.5, 0.181), (0.20, 1.96, 0.362), km)
        root.box((-10.20, ky_p + 0.5, 0.181), (0.20, 1.96, 0.362), km)
    # Yellow tactile platform safety strips behind screen doors
    root.box((-6.24, 24.0, z_brt + 0.0025), (0.36, 106.0, 0.003), tactile_yellow)
    root.box((-9.56, 24.0, z_brt + 0.0025), (0.36, 106.0, 0.003), tactile_yellow)

    # Sloped pedestrian entry ramps at North (y in [+79.0, +84.0]) & South (y in [-36.0, -31.0]) ends
    for y,ramp_end in ((79.,84.),(-31.,-36.)):
        for x in (-10.2,-5.6):
            root.quad((x,y,.001),(x,ramp_end,.001),(x,ramp_end,.02),(x,y,z_brt),kerb_b)
    root.quad((-10.2, 79.0, z_brt), (-5.6, 79.0, z_brt), (-5.6, 84.0, 0.02), (-10.2, 84.0, 0.02), platform_deck)
    root.quad((-5.6, -31.0, z_brt), (-10.2, -31.0, z_brt), (-10.2, -36.0, 0.02), (-5.6, -36.0, 0.02), platform_deck)
    for rx_r in (-10.05, -5.75):
        for y in (-35.8,-31.,79.,83.8):
            h=1.31 if y in (-31.,79.) else .97
            root.box((rx_r,y,h-.49),(.068,.068,.99),brt_blue)
        root.beam((rx_r, 79.0, z_brt + 0.95), (rx_r, 83.8, 0.97), 0.05, 0.05, brt_blue)
        root.beam((rx_r, -31.0, z_brt + 0.95), (rx_r, -35.8, 0.97), 0.05, 0.05, brt_blue)

    # Transverse zebra crosswalks connecting BRT north/south ramps across carriageways
    for y_xw in (-38.2, 86.2):
        for zx_i in range(-19, 21, 2):
            if zx_i == 5 or (y_xw<0 and zx_i>=15):
                continue
            root.box((float(zx_i), y_xw, 0.0044), (0.55, 3.60, 0.0020), paint_white)

    # North & South median continuation (x in [-10.0, -5.8], y in [+88.8, +335.0] & [-145.0, -40.8])
    for ym_c, len_c in ((211.9, 246.2), (-92.9, 104.2)):
        root.box((-7.90, ym_c, 0.08), (4.20, len_c, 0.16), kerb_a)
        _round_u_arch_divider(root, -7.90, ym_c - 0.5 * len_c + 0.8, ym_c + 0.5 * len_c - 0.8, 0.16, fence_white, charcoal)

    # Southern cantilever seen between the west BRT rail and the bank in B06-R.
    # Back is ribbed bare metal, blue lane indication faces southbound traffic.
    arm=root.child((-8.97,-46.,.16))
    arm.cylinder((0.,0.,0.),(0.,0.,7.85),.186,pole_silver,14,r2=.116)
    arm.box((0.,0.,.064),(.62,.61,.13),charcoal)
    arm.box((4.39,.18,6.74),(4.29,.12,2.19),pole_silver)
    arm.box((4.39,.258,6.74),(4.25,.042,2.16),sign_blue)
    for i in range(9):
        arm.box((2.32+i*.51,.084,6.74),(.053,.086,2.12),soffit_grey)
    for z in (6.05,7.33):
        arm.cylinder((-.08,0.,z),(6.52,0.,z),.081,soffit_grey,10)
        arm.cylinder((0.,0.,z-.107),(0.,0.,z+.107),.192,pole_silver,10)
    for x in (2.86,3.89,4.91,5.92):
        arm.box((x,.30,6.59),(.13,.06,1.21),sign_white)
        for k in (-1,1):
            arm.beam((x,.3,7.41),(x+.23*k,.3,7.1),.086,.076,sign_white)

    # Separate east stop only south of the main photo. Its full extent is an
    # estimate from B06-R. Keep the central white separator and taxi lanes open.
    root.box((17.44,-47.,.16),(3.14,55.,.32),platform_deck)
    _brt_screen_wall_run(root,16.09,-73.,-20.,.32,brt_mats)
    for y in range(-70,-25,6):
        root.box((17.86,y,1.70),(.19,.18,2.76),brt_col_blue)
        root.box((17.44,y,3.055),(3.21,.16,.11),soffit_grey)
    root.box((17.44,-49.,3.17),(3.22,44.8,.16),charcoal)
    for z in (.65,1.4):
        root.box((18.9,-47.,z),(.066,54.6,.062),brt_blue)
    for y in range(-74,-19,2):
        root.box((18.90,y,.87),(.065,.075,1.10),brt_blue)

    # Modular Sky-Blue Steel Waist Enclosures & Paired Sliding Screen Doors along BOTH x = -5.68 & x = -10.12
    for x_sw in (-5.68, -10.12):
        _brt_screen_wall_run(root, x_sw, -30.0, -16.6, z_brt, brt_mats)
        _brt_screen_wall_run(root, x_sw, -6.1, 69.9, z_brt, brt_mats)

    # Enclosed Station Ticket/Attendant Cabin (y in [-16.5, -6.2], x in [-10.0, -5.8], Z = +0.36..+2.92 m)
    cy_cab = -11.35
    cl_cab = 10.30
    root.box((-7.90, cy_cab, 1.44), (4.20, cl_cab, 2.16), cabin_cream)
    # Corrugated vertical wall ribs, dark attendant windows & service door
    for ry_rib in range(18):
        yy_r = -16.1 + ry_rib * 0.56
        root.box((-5.78, yy_r, 1.42), (0.03, 0.10, 2.04), cabin_rib)
        root.box((-10.02, yy_r, 1.42), (0.03, 0.10, 2.04), cabin_rib)
    root.box((-5.77, -9.2, 1.62), (0.05, 1.85, 1.05), door_glass)
    root.box((-5.77, -13.8, 1.38), (0.05, 0.96, 1.98), charcoal)
    root.box((-10.03, -11.35, 1.62), (0.05, 2.20, 1.05), door_glass)

    # Bold Sky-Blue Overhanging Fascia Sign (Z = +2.48..+2.95 m) + white 3D text facing East (+X)
    root.box((-7.90, cy_cab, 2.715), (4.52, cl_cab + 0.36, 0.47), brt_blue)
    root.box((-7.90, cy_cab, 2.94), (4.60, cl_cab + 0.44, 0.05), sign_white)
    root.box((-7.90, cy_cab, 2.49), (4.56, cl_cab + 0.40, 0.04), amber_trim)
    root.text_3d(
        "慧忠北里公共汽车站",
        (-5.642, cy_cab, 2.72),
        0.30,
        sign_white,
        local_yaw=0.5 * math.pi,
        max_width=8.60,
        depth=0.026,
    )
    root.text_3d(
        "慧忠北里公共汽车站",
        (-10.158, cy_cab, 2.72),
        0.30,
        sign_white,
        local_yaw=-0.5 * math.pi,
        max_width=8.60,
        depth=0.026,
    )

    # Two white AC outdoor condenser units mounted on the flat cabin roof (Z = +2.96..+3.48 m)
    for ac_y in (-13.2, -9.4):
        root.box((-6.55, ac_y, 3.22), (0.38, 0.86, 0.52), sign_white)
        root.cylinder((-6.34, ac_y - 0.14, 3.23), (-6.37, ac_y - 0.14, 3.23), 0.18, charcoal, 14)

    # Two Long Flat Cantilevered Dark-Charcoal BRT Canopy Shelters (Z = +0.36..+3.34 m)
    _brt_canopy_shelter(root, -4.5, 30.0, (-2.0, 8.8, 21.2, 28.2), z_brt, brt_mats)
    _brt_canopy_shelter(root, 36.0, 68.0, (38.2, 48.0, 57.8, 66.2), z_brt, brt_mats)

    # North-end compact white-and-blue station security/dispatch booth (y in [+70.0, +76.5], Z = +0.36..+2.85 m)
    root.box((-7.90, 73.25, 1.05), (3.70, 6.40, 1.38), cabin_cream)
    root.box((-7.90, 73.25, 2.12), (3.62, 6.32, 0.88), door_glass)
    root.box((-7.90, 73.25, 2.70), (3.96, 6.68, 0.30), brt_blue)
    root.box((-7.90, 73.25, 2.84), (4.02, 6.74, 0.05), sign_white)

    # =========================================================================
    # 4. MAIN SOUTHBOUND 3-LANE CARRIAGEWAY (x in [-5.5, +5.5], Z = 0.00 m)
    # =========================================================================
    # Left lane line (x = -1.85): terra-cotta orange-red BRT dashed lane line (#c87a61)
    _dashed_y(root, -1.85, -142.0, 332.0, 4.0, 6.0, 0.17, 0.0044, brt_terracotta, xwalk_skips)
    # Right lane line (x = +1.85): crisp white dashed lane line (#e8e6df)
    _dashed_y(root, 1.85, -142.0, 332.0, 4.0, 6.0, 0.15, 0.0044, paint_white, xwalk_skips)
    root.box((-5.28, cor_ym, 0.0034), (0.15, cor_len - 1.0, 0.0020), brt_terracotta)

    # Southbound straight-ahead white pavement arrows (pointing -Y) at y = +55.0 & +125.0
    for ay_sb in (55.0, 125.0):
        for ax_sb in (-3.6, 0.0, 3.6):
            _pavement_arrow_ns(root, ax_sb, ay_sb, 0.0052, paint_white, dir_sign=-1.0)

    # =========================================================================
    # 5. CENTRAL WHITE ROUND-TOP U-ARCH STEEL DIVIDER FENCE (x = +5.55)
    # =========================================================================
    root.box((5.40, cor_ym, 0.0034), (0.13, cor_len - 1.0, 0.0020), paint_yellow)
    root.box((5.70, cor_ym, 0.0034), (0.13, cor_len - 1.0, 0.0020), paint_yellow)
    for ya_f, yb_f in ((-144.0, -40.8), (-35.6, 83.6), (88.8, 334.0)):
        _round_u_arch_divider(root, 5.55, ya_f, yb_f, 0.00, fence_white, charcoal)

    # =========================================================================
    # 6. MAIN NORTHBOUND 3-LANE CARRIAGEWAY, EAST MEDIAN & DIRECTION SIGN
    # =========================================================================
    _dashed_y(root, 9.85, -142.0, 332.0, 4.0, 6.0, 0.15, 0.0044, paint_white, xwalk_skips)
    _dashed_y(root, 13.15, -142.0, 332.0, 4.0, 6.0, 0.15, 0.0044, paint_white, xwalk_skips)
    root.box((15.65, cor_ym, 0.0034), (0.15, cor_len - 1.0, 0.0020), paint_white)
    root.box((21.22, cor_ym, 0.0034), (0.15, cor_len - 1.0, 0.0020), paint_white)

    # East planted median kerb (x in [+15.8, +17.6], y in [+28.0, +330.0]) + white bike-lane fence
    root.box((16.70, 179.0, 0.08), (1.80, 302.0, 0.16), kerb_a)
    for fy_b in range(30, 326, 3):
        if 83 <= fy_b <= 89:
            continue
        root.box((17.52, float(fy_b), 0.56), (0.06, 0.06, 0.80), fence_white)
        root.box((17.52, fy_b + 1.5, 0.88), (0.04, 3.0, 0.04), fence_white)
        root.box((17.52, fy_b + 1.5, 0.28), (0.04, 3.0, 0.04), fence_white)

    # Blue Multi-Lane Direction Sign Board at (x = +15.8, y = +56.0, Z = +4.8..+6.1 m) on silver post
    root.cylinder((16.45, 56.12, 0.16), (16.45, 56.12, 6.18), 0.125, pole_silver, 12)
    root.box((15.55, 56.02, 5.45), (2.72, 0.06, 1.32), pole_silver)
    root.box((15.55, 55.98, 5.45), (2.68, 0.025, 1.28), sign_blue)
    yf_ml = 55.96
    root.box((15.55, yf_ml, 6.04), (2.56, 0.015, 0.04), sign_white)
    root.box((15.55, yf_ml, 4.86), (2.56, 0.015, 0.04), sign_white)
    # 4 white lane dividers & upward/turn lane arrows facing -Y
    for idx_ln, lx_a in enumerate((14.58, 15.22, 15.88, 16.52)):
        root.box((lx_a, yf_ml, 5.38), (0.09, 0.016, 0.62), sign_white)
        root.poly3d(((lx_a - 0.18, yf_ml, 5.66), (lx_a + 0.18, yf_ml, 5.66), (lx_a, yf_ml, 5.92)), sign_white)
        if idx_ln == 0:
            root.box((lx_a - 0.14, yf_ml, 5.56), (0.24, 0.016, 0.08), sign_white)
        elif idx_ln == 3:
            root.box((lx_a + 0.14, yf_ml, 5.56), (0.24, 0.016, 0.08), sign_white)
        if idx_ln < 3:
            root.box((lx_a + 0.32, yf_ml, 5.14), (0.03, 0.015, 0.32), sign_white)

    # =========================================================================
    # 7. EAST SIDEWALK & DARK STAINLESS BUS STOP SHELTER (x in [+21.5, +29.5], Z = +0.15 m)
    # =========================================================================
    for i in range(n_seg):
        ym = y0_cor + (i + 0.5) * dy_seg
        root.box((25.50, ym, 0.075), (8.00, dy_seg, 0.150), sidewalk_tiles[(i + 1) % 3])
    for k in range(240):
        ky = y0_cor + (k + 0.5) * 2.0
        root.box((21.62, ky, 0.076), (0.24, 1.96, 0.152), kerb_a if k % 2 == 0 else kerb_b)
    root.box((24.80, cor_ym, 0.1525), (0.38, cor_len - 1.0, 0.003), tactile_yellow)

    # Dark charcoal-steel & glass East Bus Stop Shelter (x = +22.8, y in [+11.0, +23.5], Z = +0.15..+2.90 m)
    es_x, es_y = 22.80, 17.25
    for cy_e in (11.3, 15.3, 19.3, 23.2):
        root.box((es_x + 0.45, cy_e, 1.50), (0.13, 0.13, 2.70), charcoal)
        root.beam((es_x + 0.48, cy_e, 2.82), (es_x - 0.95, cy_e, 2.88), 0.11, 0.09, charcoal)
    root.box((es_x - 0.22, es_y, 2.88), (1.72, 12.50, 0.10), charcoal)
    # Deep crimson-red advertising lightbox panel (prominent on far-right of YYC_01_axis!) + glass back
    root.box((es_x + 0.44, 13.3, 1.48), (0.18, 3.60, 2.16), charcoal)
    root.box((es_x + 0.34, 13.3, 1.48), (0.03, 3.36, 1.94), crimson_ad)
    root.box((es_x + 0.325, 13.3, 2.12), (0.015, 2.90, 0.26), lightbox)
    root.box((es_x + 0.44, 17.3, 1.48), (0.04, 3.70, 2.12), door_glass)
    root.box((es_x + 0.44, 21.2, 1.48), (0.18, 3.50, 2.16), charcoal)
    root.box((es_x + 0.34, 21.2, 1.48), (0.03, 3.26, 1.94), lightbox)
    root.box((es_x + 0.05, 17.3, 0.56), (0.42, 3.40, 0.06), pole_silver)

    # =========================================================================
    # 8. OVERHEAD TROLLEYBUS TWIN CONTACT WIRES & DUAL-ARM SILVER STREETLIGHTS
    # =========================================================================
    # Streetlight & span-mast pairs placed strictly in gaps between scene.py trees & bus shelters
    span_ys = (-68.0, -43.0, -15.0, 31.0, 69.0, 101.0, 136.0, 186.0)
    for sy_p in span_ys:
        _municipal_dual_streetlight(root, -20.95, sy_p, 0.15, 1.0, pole_silver, charcoal, lamp_lens)
        _municipal_dual_streetlight(root, 22.05, sy_p, 0.15, -1.0, pole_silver, charcoal, lamp_lens)
        # Transverse suspension span cable at Z = +6.42 m & insulator droppers to Z = +6.15 m contact wires
        root.beam((-20.90, sy_p, 6.42), (22.00, sy_p, 6.42), 0.018, 0.018, wire_dark)
        for wx_t in (-13.2, -12.5, -3.8, -3.1, 7.6, 8.3):
            root.beam((wx_t, sy_p, 6.42), (wx_t, sy_p, 6.15), 0.024, 0.024, charcoal)

    # Longitudinal twin trolleybus overhead contact wires at Z = +6.15 m (y in [-68.0, +186.0])
    for ya_w, yb_w in zip(span_ys[:-1], span_ys[1:]):
        for wx_t in (-13.2, -12.5, -3.8, -3.1, 7.6, 8.3):
            ym_w = 0.5 * (ya_w + yb_w)
            root.beam((wx_t, ya_w, 6.15), (wx_t, ym_w, 6.11), 0.022, 0.022, wire_dark)
            root.beam((wx_t, ym_w, 6.11), (wx_t, yb_w, 6.15), 0.022, 0.022, wire_dark)


build = build_road
