"""Wangjing St (望京街) & Futong West St (阜通西大街辅路) separated street sections for BJ04 C05 `wj`.

Two spatially separated, non-conflated street sectors inside tile [0, 9000, 1000, 10000]:
  1. Wangjing St Sector (Winter 2023-01, `WJ_04_facade`, `WJ_04_axis`, `WJ_detail_03`, `C05-F`, `C05-R`):
     - Local origin = (908.5, 9661.8, 0.0), rotation_deg = 50.57 (+Y = 309.43 deg NW along Wangjing St).
     - Calibrated 6-lane + SW curb parking + NE dedicated bike lane & green verge cross-section:
       * SW commercial sidewalk & 2-step granite shop threshold plinths: lx in [-20.55, -14.50], Z = 0.15..0.52 m
       * SW curb parallel parking / bus pull-in lane: lx in [-14.50, -11.90]
       * SW 2 SEbound driving lanes: lx in [-11.90, -5.10] (dashed white line at lx = -8.50)
       * Double-yellow centerline: lx = -5.10 (flat Z = 0.0036 m strips `WJ_S_PaintDoubleYellow`)
       * NE 3 NWbound driving lanes: lx in [-5.10, +5.20] (camera at lx = 0.00 in middle NWbound lane;
         dashed white lines at lx = -1.70 and +1.70; green electric bus lane at lx = +3.55..+3.95)
       * Continuous white Beijing bike-lane guardrail at lx = +5.42 + dedicated red-coated bike lane [+5.60, +8.45]
       * NE granite curb (lx = +8.50), paver sidewalk & planted green verge strip [+8.50, +14.80], Z = 0.15 m
  2. Futong West St Auxiliary Bike-Lane Sector (Summer 2017-07, `WJ_04_bikelane`):
     - Anchored at ENU (964.9, 9313.5, 0.0) -> local (-233.2057, -264.7810, 0.0), heading 40.55 deg NE
       (delta_yaw = -1.12 deg from local +X).
     - Core geometry clipped with >= 1.5 m margin inside X_world <= 1000.0 m and continued seamlessly in `context.py`.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

# Futong West St (`Ref_WJ_04_bikelane`) local anchor in `wj` frame
FT_ORIGIN = (-233.2057, -264.7810, 0.0)
FT_YAW = math.radians(-1.12)  # 49.45 deg CCW world - 50.57 deg root = -1.12 deg


def _white_bike_guardrail(scope, x_line: float, y0: float, y1: float, rail_mat: int, shoe_mat: int, along_x: bool = False) -> None:
    """Beijing municipal white arched-top tubular bike/motor-lane separator guardrail."""
    span = y1 - y0
    if span < 0.8:
        return
    step = 2.50
    t = y0
    while t < y1 - 0.15:
        tn = min(y1, t + step)
        if along_x:
            scope.box((t, x_line, 0.028), (0.16, 0.24, 0.056), shoe_mat)
            scope.box((t, x_line, 0.43), (0.06, 0.06, 0.76), rail_mat)
            scope.cylinder((t + 0.04, x_line, 0.16), (tn - 0.04, x_line, 0.16), 0.018, rail_mat, segments=8)
            scope.cylinder((t + 0.04, x_line, 0.76), (tn - 0.04, x_line, 0.76), 0.022, rail_mat, segments=8)
            n_pk = max(3, int(round((tn - t) / 0.30)))
            for pk in range(1, n_pk):
                px = t + (tn - t) * (pk / n_pk)
                scope.cylinder((px, x_line, 0.16), (px, x_line, 0.75), 0.013, rail_mat, segments=6)
        else:
            scope.box((x_line, t, 0.028), (0.24, 0.16, 0.056), shoe_mat)
            scope.box((x_line, t, 0.43), (0.06, 0.06, 0.76), rail_mat)
            scope.cylinder((x_line, t + 0.04, 0.16), (x_line, tn - 0.04, 0.16), 0.018, rail_mat, segments=8)
            scope.cylinder((x_line, t + 0.04, 0.76), (x_line, tn - 0.04, 0.76), 0.022, rail_mat, segments=8)
            n_pk = max(3, int(round((tn - t) / 0.30)))
            for pk in range(1, n_pk):
                py = t + (tn - t) * (pk / n_pk)
                scope.cylinder((x_line, py, 0.16), (x_line, py, 0.75), 0.013, rail_mat, segments=6)
        t = tn
    if along_x:
        scope.box((y1, x_line, 0.028), (0.16, 0.24, 0.056), shoe_mat)
        scope.box((y1, x_line, 0.43), (0.06, 0.06, 0.76), rail_mat)
    else:
        scope.box((x_line, y1, 0.028), (0.24, 0.16, 0.056), shoe_mat)
        scope.box((x_line, y1, 0.43), (0.06, 0.06, 0.76), rail_mat)


def _build_wangjing_st_sector(root, mats: dict, rng: Random) -> None:
    """Sector 1: Winter Wangjing St carriageway, bikeway, curbs, and stepped shop thresholds."""

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa, xb = min(x0, x1), max(x0, x1)
        ya, yb = min(y0, y1), max(y0, y1)
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def flat_strip_y(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        """Single flat upward-facing quad at elevation z (zero duplicate faces, clean lane check)."""
        root.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)

    # 1. Subgrade & residential compound ground aprons (keeping lx <= +15.5 when ly < -40 so wx <= 975 m!)
    box_xy(-142.0, 15.5, -72.0, 212.0, -0.35, -0.006, mats["subgrade"])
    box_xy(15.5, 55.0, -40.0, 212.0, -0.35, -0.006, mats["subgrade"])

    # SW Wangjing Xiyuan Zone 4 residential & podium apron (lx in [-141.0, -20.5], Z = 0.140)
    box_xy(-141.0, -20.5, -71.5, 211.0, -0.005, 0.140, mats["lot_apron"])
    # NE Wangjing Xiyuan Zone 3 residential apron (lx in [+14.6, +54.5], ly in [-39.5, 211.0], split at Hongchang Rd)
    box_xy(14.6, 54.5, -39.5, 162.0, -0.005, 0.140, mats["lot_apron"])
    box_xy(14.6, 54.5, 176.0, 211.0, -0.005, 0.140, mats["lot_apron"])

    # 2. Wangjing St Carriageway (Z = 0.0): lx in [-14.50, +8.50], ly in [-71.5, +211.0]
    box_xy(-14.50, 8.50, -71.5, 211.0, -0.050, 0.0, mats["asphalt"])
    # Far NW Hongchang Rd (宏昌路口) T-junction east branch mouth: lx in [8.50, 54.5], ly in [162.0, 176.0]
    box_xy(8.50, 54.5, 162.0, 176.0, -0.050, 0.0, mats["asphalt"])

    # Dedicated NE Non-Motorized Bike Lane red-oxide coat (lx in [+5.62, +8.26])
    box_xy(5.62, 8.26, -71.0, 156.5, 0.0, 0.0012, mats["bikelane_red"])
    box_xy(5.62, 8.26, 177.0, 210.5, 0.0, 0.0012, mats["bikelane_red"])

    # Concrete gutter aprons hugging SW (-14.50) & NE (+8.50) curbs
    box_xy(-14.50, -14.22, -71.0, 210.5, 0.0, 0.0013, mats["gutter_conc"])
    box_xy(8.26, 8.50, -71.0, 161.5, 0.0, 0.0013, mats["gutter_conc"])
    box_xy(8.26, 8.50, 176.5, 210.5, 0.0, 0.0013, mats["gutter_conc"])

    # Curb-parking dust strip & non-uniform asphalt repair patches
    box_xy(-14.22, -11.90, -68.0, 198.0, 0.0, 0.0008, mats["asphalt_dust"])
    for _ in range(34):
        py = rng.uniform(-62.0, 196.0)
        px = rng.uniform(-11.4, 5.0)
        pw = rng.uniform(0.80, 2.35)
        pl = rng.uniform(2.4, 8.6)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0010, mats["asphalt_patch"])

    # Shared beijing_assets.road.worn_tracks & crack_seals along +Y (child yaw = +pi/2: child +X = root +Y, child +Y = -lx)
    road_along_y = root.child((0.0, 0.0, 0.0), math.pi * 0.5)
    # 5 main driving lane centers: lx = (-10.20, -6.80, -3.40, 0.00, +3.45) -> child y = -lx
    worn_tracks(road_along_y, -66.0, 204.0, (10.20, 6.80, 3.40, 0.00, -3.45), mats["asphalt_wear"], seed=20502)
    crack_seals(
        root,
        (
            (-3.4, -12.0, -3.1, 18.0),
            (0.65, -8.5, 0.42, 24.0),
            (-7.2, 6.0, -6.8, 36.0),
            (2.4, 14.0, 2.7, 46.0),
            (-2.2, 16.5, 1.4, 17.8),
            (-9.6, 28.0, -5.8, 29.1),
        ),
        mats["tar_seam"],
        seed=20503,
    )

    # 3. Calibrated Road Markings: Double-Yellow Centerline at lx = -5.10 (Z = 0.0036 m, no z-fighting)
    for y_seg0, y_seg1 in ((-70.5, -34.5), (-28.8, 156.5), (176.8, 210.0)):
        box_xy(-5.38, -4.82, y_seg0, y_seg1, 0.0, 0.0015, mats["center_dust"])
        flat_strip_y(-5.29, -5.15, y_seg0, y_seg1, 0.0036, mats["paint_yellow"])
        flat_strip_y(-5.05, -4.91, y_seg0, y_seg1, 0.0036, mats["paint_yellow"])

    # Dashed white lane dividers: SW SEbound (-8.50) & NE NWbound (-1.70, +1.70)
    for dash_x, p_mat in ((-8.50, mats["paint_faded"]), (-1.70, mats["paint_white"]), (1.70, mats["paint_white"])):
        yd = -68.0
        while yd + 3.8 <= 152.0:
            if not (-35.0 <= yd <= -28.0):
                flat_strip_y(dash_x - 0.075, dash_x + 0.075, yd, yd + 3.8, 0.0034, p_mat)
            yd += 9.4
        yd = 179.0
        while yd + 3.8 <= 208.0:
            flat_strip_y(dash_x - 0.075, dash_x + 0.075, yd, yd + 3.8, 0.0034, p_mat)
            yd += 9.4

    # Solid white outer lane lines & NE dedicated bike-lane edge lines
    for solid_x in (-11.90, -14.20, 5.20, 5.62, 8.24):
        flat_strip_y(solid_x - 0.07, solid_x + 0.07, -70.0, 156.5, 0.0034, mats["paint_white"])
        flat_strip_y(solid_x - 0.07, solid_x + 0.07, 177.0, 210.0, 0.0034, mats["paint_white"])

    # Dashed bike-lane sub-divider along lx = +6.95
    yb_d = -66.0
    while yb_d + 2.2 <= 154.0:
        if not (-35.0 <= yb_d <= -28.0):
            flat_strip_y(6.89, 7.01, yb_d, yb_d + 2.2, 0.0035, mats["paint_white"])
        yb_d += 6.2

    # SW Roadside Parallel Parking Bay Stall Markings (lx in [-14.20, -11.90], 6.20 m bays, pausing for bus stop [-6.5, +13.5])
    for y_run0, y_run1 in ((-67.0, -36.0), (-27.6, -7.2), (14.2, 155.0)):
        yp = y_run0
        while yp + 6.10 <= y_run1 + 0.05:
            yp_n = min(y_run1, yp + 6.20)
            flat_strip_y(-14.20, -11.90, yp - 0.06, yp + 0.06, 0.0035, mats["paint_white"])
            flat_strip_y(-14.20, -11.90, yp_n - 0.06, yp_n + 0.06, 0.0035, mats["paint_white"])
            flat_strip_y(-12.00, -11.88, yp, min(yp_n, yp + 0.85), 0.0036, mats["paint_white"])
            flat_strip_y(-12.00, -11.88, max(yp, yp_n - 0.85), yp_n, 0.0036, mats["paint_white"])
            yp += 6.20

    # Yellow dashed bus-stop pull-in zone markings in front of SW bus shelters (ly in [-6.5, +13.5])
    yb_bus = -6.0
    while yb_bus + 1.4 <= 13.4:
        flat_strip_y(-11.92, -11.78, yb_bus, yb_bus + 1.4, 0.0035, mats["tactile_yellow"])
        yb_bus += 2.6
    flat_strip_y(-14.18, -11.80, -6.20, -6.06, 0.0035, mats["tactile_yellow"])
    flat_strip_y(-14.18, -11.80, 13.34, 13.48, 0.0035, mats["tactile_yellow"])

    # Stop bars, zebra crosswalks (ly = -33.8..-29.8 & +157.5..+161.5) & directional lane arrows (including C05-R SW arrow!)
    flat_strip_y(-4.85, 5.20, 156.2, 156.55, 0.0035, mats["paint_white"])
    flat_strip_y(-11.90, -5.35, -28.6, -28.25, 0.0035, mats["paint_white"])
    for y_cw in (-33.6, 157.6):
        cx_z = -13.6
        while cx_z + 0.58 <= 7.9:
            flat_strip_y(cx_z, cx_z + 0.58, y_cw, y_cw + 3.9, 0.0035, mats["paint_white"])
            cx_z += 1.25

    for ay_arr in (34.0, 142.0):
        for ax_arr in (-3.40, 0.00, 3.45):
            flat_strip_y(ax_arr - 0.14, ax_arr + 0.14, ay_arr - 1.5, ay_arr + 1.2, 0.0035, mats["paint_white"])
            root.poly3d(
                [(ax_arr - 0.44, ay_arr + 1.15, 0.0036), (ax_arr + 0.44, ay_arr + 1.15, 0.0036), (ax_arr, ay_arr + 2.35, 0.0036)],
                mats["paint_white"],
            )
    # SEbound inner-lane directional white arrow visible in C05-R foreground left of double-yellow!
    for ay_se in (-8.0, 48.0):
        for ax_se in (-6.80, -10.20):
            flat_strip_y(ax_se - 0.14, ax_se + 0.14, ay_se - 1.2, ay_se + 1.5, 0.0035, mats["paint_faded"])
            root.poly3d(
                [(ax_se - 0.44, ay_se - 1.15, 0.0036), (ax_se + 0.44, ay_se - 1.15, 0.0036), (ax_se, ay_se - 2.35, 0.0036)],
                mats["paint_faded"],
            )

    # Shared beijing_assets.road.iron_cover manholes (including (+0.95, +15.8) visible in WJ_04_axis foreground!) & storm grates
    for mx, my in ((0.95, 15.8), (-6.85, 8.4), (2.45, 44.0), (-9.2, 72.0), (-0.4, 108.0)):
        iron_cover(root, mx, my, mats["cast_iron"], mats["drain_pit"])
    for dy_s in range(-56, 204, 22):
        if 161 <= dy_s <= 177:
            continue
        for sx in (-14.33, 8.35):
            box_xy(sx - 0.15, sx + 0.15, dy_s - 0.36, dy_s + 0.36, -0.025, 0.004, mats["drain_pit"])
            for k in range(8):
                by = dy_s - 0.245 + k * 0.07
                box_xy(sx - 0.14, sx + 0.14, by - 0.012, by + 0.012, 0.004, 0.010, mats["cast_iron"])

    # 4. Continuous White Beijing Bike-Lane Separator Guardrail (lx = +5.42)
    for y_g0, y_g1 in ((-69.0, -34.8), (-28.0, 155.5), (177.5, 209.0)):
        _white_bike_guardrail(root, 5.42, y_g0, y_g1, mats["white_rail"], mats["rail_shoe"], along_x=False)

    # 5. Wide SW Commercial Sidewalk (lx in [-20.55, -14.50], Z = 0.15 m) & 2-Step Granite Shop Threshold Plinths!
    box_xy(-20.58, -14.50, -71.0, 210.5, -0.02, 0.144, mats["subgrade"])
    yc = -70.8
    idx = 0
    while yc < 210.2:
        yn = min(210.3, yc + 1.25)
        cm = mats["curb_granite"] if idx % 2 == 0 else mats["curb_granite_alt"]
        is_ramp = (-33.7 <= yc <= -29.6) or (157.5 <= yc <= 161.6)
        zc = 0.032 if is_ramp else 0.154
        box_xy(-14.76, -14.50, yc + 0.005, yn - 0.005, -0.01, zc, cm)
        box_xy(-17.15, -14.765, yc + 0.006, yn - 0.006, 0.143, 0.150, mats["sw_pavers"][idx % 4])
        box_xy(-19.55, -17.155, yc + 0.006, yn - 0.006, 0.143, 0.150, mats["sw_pavers"][(idx + 2) % 4])
        box_xy(-20.56, -19.555, yc + 0.005, yn - 0.005, 0.143, 0.151, mats["shop_apron_stone"])
        yc = yn
        idx += 1

    # Continuous 2-step + landing dark-granite storefront threshold stairs along the 2F Koreatown podium
    # (ly in [-29.70, +65.50], rising Z = 0.15 -> 0.28 -> 0.40 -> 0.52 m, visible in C05-F right & WJ_detail_03!)
    box_xy(-20.85, -19.52, -29.70, 65.50, 0.148, 0.280, mats["shop_step_dark"])
    box_xy(-20.85, -19.86, -29.70, 65.50, 0.280, 0.400, mats["shop_apron_stone"])
    box_xy(-20.92, -20.18, -29.70, 65.50, 0.400, 0.520, mats["shop_step_dark"])
    # Subtle step-nosing highlight strips & bay divider cheek blocks every 6.80 m
    for step_x, step_z in ((-19.54, 0.281), (-19.88, 0.401), (-20.20, 0.521)):
        box_xy(step_x - 0.03, step_x, -29.68, 65.48, step_z - 0.015, step_z + 0.003, mats["curb_granite"])
    for b_i in range(15):
        by_cheek = -29.70 + b_i * 6.80
        box_xy(-20.55, -19.48, by_cheek - 0.18, by_cheek + 0.18, 0.150, 0.540, mats["curb_granite_alt"])

    # Brushed-steel passenger queue guardrails at SW bus stop curb edge (lx = -14.82, ly in [-4.5, -0.6] & [1.2, 5.4])
    for qy0, qy1 in ((-4.50, -0.60), (1.20, 5.40)):
        for qp in (qy0, 0.5 * (qy0 + qy1), qy1):
            root.cylinder((-14.82, qp, 0.15), (-14.82, qp, 0.95), 0.024, mats["inox_rail"], segments=8)
        root.cylinder((-14.82, qy0, 0.95), (-14.82, qy1, 0.95), 0.024, mats["inox_rail"], segments=8)
        root.cylinder((-14.82, qy0, 0.28), (-14.82, qy1, 0.28), 0.018, mats["inox_rail"], segments=8)
        yk = qy0 + 0.22
        while yk < qy1 - 0.15:
            root.cylinder((-14.82, yk, 0.28), (-14.82, yk, 0.94), 0.012, mats["inox_rail"], segments=6)
            yk += 0.22

    # 6. NE Sidewalk & Winter Green Verge Strip (lx in [+8.50, +14.65], Z = 0.15 m)
    for ny_seg0, ny_seg1 in ((-70.5, 162.0), (176.0, 210.0)):
        box_xy(8.50, 14.65, ny_seg0, ny_seg1, -0.02, 0.144, mats["subgrade"])
        yc = ny_seg0
        while yc < ny_seg1 - 0.05:
            yn = min(ny_seg1, yc + 1.50)
            cm = mats["curb_granite"] if idx % 2 == 0 else mats["curb_granite_alt"]
            is_ramp = (-33.7 <= yc <= -29.6) or (157.5 <= yc <= 161.6)
            box_xy(8.50, 8.76, yc + 0.005, yn - 0.005, -0.01, 0.032 if is_ramp else 0.154, cm)
            box_xy(8.765, 13.10, yc + 0.006, yn - 0.006, 0.143, 0.150, mats["sw_pavers"][idx % 4])
            yc = yn
            idx += 1
        # Planted green-verge soil & granite edging bed between NE sidewalk and Zone 3 compound (lx in [13.12, 14.62])
        box_xy(13.12, 13.24, ny_seg0 + 0.5, ny_seg1 - 0.5, 0.145, 0.255, mats["curb_granite"])
        box_xy(13.24, 14.58, ny_seg0 + 0.5, ny_seg1 - 0.5, 0.145, 0.235, mats["verge_soil"])

    # Hongchang Rd T-junction return curbs along ly = 162.0 and ly = 176.0 (lx in [8.76, 54.2])
    box_xy(8.76, 54.2, 161.74, 162.00, -0.01, 0.154, mats["curb_granite"])
    box_xy(8.76, 54.2, 176.00, 176.26, -0.01, 0.154, mats["curb_granite"])

    # Continuous Unbroken Yellow Tactile Paving (盲道: SW at lx = -16.80, NE at lx = +10.65)
    def build_tactile_y(xc_t: float, ya_t: float, yb_t: float) -> None:
        box_xy(xc_t - 0.19, xc_t + 0.19, ya_t, yb_t, 0.148, 0.155, mats["tactile_yellow"])
        for rx in (-0.11, -0.036, 0.036, 0.11):
            box_xy(xc_t + rx - 0.013, xc_t + rx + 0.013, ya_t + 0.04, yb_t - 0.04, 0.155, 0.158, mats["tactile_yellow"])

    build_tactile_y(-16.80, -70.0, 209.4)
    build_tactile_y(10.65, -70.0, 161.4)
    build_tactile_y(10.65, 176.6, 209.4)


def _build_futong_west_bikelane_sector(root, mats: dict) -> None:
    """Sector 2: Separate Futong West St (阜通西大街辅路) bikeway section for `Ref_WJ_04_bikelane`.

    Local child frame `ft`: origin = (964.9, 9313.5, 0.0), +X = 40.55 deg NE along Futong West St,
    +Y = NW (left of camera: transit island & main road), -Y = SE (right of camera: parked cars & sidewalk).
    Every strip's max +X is clipped to `u_max(v_min) <= 51.5 + 1.168 * v_min` so `X_world <= 998.5 m`!
    """
    ft = root.child(FT_ORIGIN, FT_YAW)

    def ft_box(u0: float, u1: float, v0: float, v1: float, z0: float, z1: float, m: int) -> None:
        va, vb = min(v0, v1), max(v0, v1)
        u_cap = 51.4 + 1.168 * va
        ua, ub = max(-36.0, min(u0, u1)), min(u_cap, max(u0, u1))
        if ub - ua < 0.05 or vb - va < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        ft.box(((ua + ub) * 0.5, (va + vb) * 0.5, (z0 + z1) * 0.5), (ub - ua, vb - va, abs(z1 - z0)), m)

    # Subgrade & urban parcel pads (left across main road v in [25.0, 56.0], right residential compound v in [-38.0, -10.0])
    ft_box(-34.0, 90.0, 24.5, 56.0, -0.25, 0.145, mats["lot_apron"])
    ft_box(-34.0, 58.0, 5.80, 24.5, -0.25, -0.005, mats["subgrade"])
    ft_box(-34.0, 50.0, -12.0, 5.80, -0.25, -0.005, mats["subgrade"])
    ft_box(-34.0, 12.0, -37.0, -12.0, -0.25, 0.145, mats["lot_apron"])

    # 1. Futong West St Main Carriageway on Left (v in [+5.80, +24.5], Z = 0.0 m)
    ft_box(-33.0, 57.5, 5.80, 24.50, -0.05, 0.0, mats["asphalt"])
    worn_tracks(ft, -28.0, 56.0, (7.6, 11.1, 14.5), mats["asphalt_wear"], seed=20511)
    # Dashed white lane dividers & white central median guardrail on main carriageway (visible left of WJ_04_bikelane!)
    for lv in (9.35, 12.85, 18.20, 21.60):
        ud = -28.0
        while ud + 3.6 <= 56.0:
            ft_box(ud, ud + 3.6, lv - 0.07, lv + 0.07, 0.0, 0.0034, mats["paint_white"])
            ud += 9.0
    _white_bike_guardrail(ft, 15.55, -28.0, 65.0, mats["white_rail"], mats["rail_shoe"], along_x=True)

    # 2. Left Raised Pedestrian / Bus-Stop Separator Island (v in [+2.15, +5.80], Z = 0.15 m)
    # Keeps all shelter columns & poles strictly on v >= +2.55 so the bikeway v in [-2.25, +2.15] is 100% clear!
    ft_box(-32.0, 53.5, 2.15, 5.80, -0.02, 0.145, mats["subgrade"])
    uc = -31.5
    k_i = 0
    while uc < 53.0:
        un = min(53.4, uc + 1.40)
        cm = mats["curb_granite"] if k_i % 2 == 0 else mats["curb_granite_alt"]
        ft_box(uc + 0.005, un - 0.005, 2.15, 2.38, -0.01, 0.154, cm)
        ft_box(uc + 0.005, un - 0.005, 5.57, 5.80, -0.01, 0.154, cm)
        ft_box(uc + 0.006, un - 0.006, 2.385, 5.565, 0.144, 0.151, mats["sw_pavers"][k_i % 4])
        uc = un
        k_i += 1
    # Brushed-steel railing on outer edge of transit island at foreground gap (u in [1.8, 6.4], v = +5.48, WJ_04_bikelane left!)
    for up_r in (1.80, 4.10, 6.40):
        ft.cylinder((up_r, 5.48, 0.15), (up_r, 5.48, 0.96), 0.025, mats["inox_rail"], segments=8)
    ft.cylinder((1.80, 5.48, 0.96), (6.40, 5.48, 0.96), 0.025, mats["inox_rail"], segments=8)
    ft.cylinder((1.80, 5.48, 0.26), (6.40, 5.48, 0.26), 0.018, mats["inox_rail"], segments=8)
    ur_b = 2.04
    while ur_b < 6.25:
        ft.cylinder((ur_b, 5.48, 0.26), (ur_b, 5.48, 0.95), 0.012, mats["inox_rail"], segments=6)
        ur_b += 0.22

    # 3. Dedicated Auxiliary Bikeway & Right-Curb Parallel Parking Strip (v in [-4.85, +2.15], Z = 0.0 m)
    ft_box(-32.0, 45.6, -4.85, 2.15, -0.05, 0.0, mats["asphalt"])
    ft_box(-31.5, 45.4, 1.92, 2.15, 0.0, 0.0012, mats["gutter_conc"])
    ft_box(-31.5, 45.4, -4.85, -4.60, 0.0, 0.0012, mats["gutter_conc"])
    ft_box(-31.0, 45.2, -4.60, -2.30, 0.0, 0.0008, mats["asphalt_dust"])
    worn_tracks(ft, -26.0, 44.5, (0.65, -1.05), mats["asphalt_wear"], seed=20512)
    crack_seals(
        ft,
        ((-4.0, 0.35, 16.5, 0.18), (6.2, -1.75, 24.0, -1.55), (11.0, -0.2, 12.2, 1.65)),
        mats["tar_seam"],
        seed=20513,
    )

    # Bike-lane center white dashes (v = -0.10, visible ahead of white arrow in WJ_04_bikelane!)
    ub_dash = 11.5
    while ub_dash + 2.4 <= 45.0:
        ft_box(ub_dash, ub_dash + 2.4, -0.17, -0.03, 0.0, 0.0035, mats["paint_white"])
        ub_dash += 6.2
    # Right-curb parallel parking stall lines (v in [-4.68, -2.32], 6.0 m bays, WJ_04_bikelane right!)
    ft_box(-28.0, 45.0, -2.38, -2.26, 0.0, 0.0034, mats["paint_faded"])
    up_st = 1.2
    while up_st + 5.9 <= 44.0:
        ft_box(up_st - 0.05, up_st + 0.05, -4.68, -2.30, 0.0, 0.0034, mats["paint_faded"])
        up_st += 6.0

    # 4. Right Sidewalk, Curb Tree Pits & Tactile Strip (v in [-11.5, -4.85], Z = 0.15 m)
    ft_box(-31.0, 38.0, -11.50, -4.85, -0.02, 0.145, mats["subgrade"])
    uc = -30.5
    while uc < 37.5:
        un = min(37.8, uc + 1.40)
        cm = mats["curb_granite"] if k_i % 2 == 0 else mats["curb_granite_alt"]
        ft_box(uc + 0.005, un - 0.005, -5.09, -4.85, -0.01, 0.154, cm)
        ft_box(uc + 0.006, un - 0.006, -10.20, -5.095, 0.144, 0.151, mats["sw_pavers"][(k_i + 1) % 4])
        uc = un
        k_i += 1
    ft_box(-29.0, 37.0, -7.55, -7.17, 0.149, 0.156, mats["tactile_yellow"])

    # Tree pits along right sidewalk curb line (v = -5.85) without intruding into bikeway or tactile path
    for pit_u in (-11.5, -2.5, 6.5, 15.5, 24.5, 32.5):
        ft.box((pit_u, -5.85, 0.148), (1.26, 1.18, 0.016), mats["verge_soil"])
        for su in (-0.66, 0.66):
            ft.box((pit_u + su, -5.85, 0.160), (0.08, 1.30, 0.026), mats["curb_granite"])
        for sv in (-0.62, 0.62):
            ft.box((pit_u, -5.85 + sv, 0.160), (1.24, 0.08, 0.026), mats["curb_granite"])


def build_street(ir, root) -> None:
    rng = Random(20501)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"WJ_S_{name}", color, kind=kind, rough=rough, metal=metal)

    mats = {
        "asphalt": mat("AsphaltMain", "#515458", rough=0.84, kind="asphalt"),
        "asphalt_patch": mat("AsphaltPatch", "#46494c", rough=0.80, kind="asphalt"),
        "asphalt_dust": mat("AsphaltDust", "#62605b", rough=0.88, kind="asphalt"),
        "asphalt_wear": mat("AsphaltWear", "#404347", rough=0.73, kind="asphalt"),
        "bikelane_red": mat("BikeLaneRedCoat", "#6e463e", rough=0.83, kind="asphalt"),
        "center_dust": mat("DoubleYellowBed", "#685f4f", rough=0.86, kind="asphalt"),
        "tar_seam": mat("TarSeam", "#292a2b", rough=0.58),
        "gutter_conc": mat("GutterConc", "#7b7872", rough=0.83),
        "subgrade": mat("Subgrade", "#423f3b", rough=0.92),
        "lot_apron": mat("LotApron", "#726f69", rough=0.86),
        "verge_soil": mat("VergeSoil", "#4a4136", rough=0.93),
        "curb_granite": mat("CurbGranite", "#8c8881", rough=0.76),
        "curb_granite_alt": mat("CurbGraniteAlt", "#7e7a74", rough=0.79),
        "shop_apron_stone": mat("ShopThresholdGranite", "#636260", rough=0.72),
        "shop_step_dark": mat("ShopStepDarkGranite", "#4f4e4c", rough=0.70),
        "sw_pavers": [
            mat("SidewalkPaver0", "#948f88", rough=0.80),
            mat("SidewalkPaver1", "#89857f", rough=0.82),
            mat("SidewalkPaver2", "#9d968e", rough=0.79),
            mat("SidewalkPaver3", "#827e79", rough=0.83),
        ],
        "paint_white": mat("PaintWhite", "#dcd9ce", rough=0.62, kind="paint"),
        "paint_faded": mat("PaintWhiteWorn", "#bfbcb2", rough=0.69, kind="paint"),
        "paint_yellow": mat("PaintDoubleYellow", "#d8a436", rough=0.60, kind="paint"),
        "tactile_yellow": mat("TactileYellow", "#d3a132", rough=0.64, kind="paint"),
        "white_rail": mat("WhiteBikeGuardrail", "#e4e7e9", rough=0.35, metal=0.16, kind="paint"),
        "rail_shoe": mat("GuardrailShoe", "#46494c", rough=0.55, metal=0.46, kind="metal"),
        "inox_rail": mat("BusStopInoxRail", "#a6acb0", rough=0.34, metal=0.72, kind="metal"),
        "cast_iron": mat("CastIron", "#474340", rough=0.60, metal=0.52, kind="metal"),
        "drain_pit": mat("DrainPit", "#1e1f20", rough=0.90),
    }

    _build_wangjing_st_sector(root, mats, rng)
    _build_futong_west_bikelane_sector(root, mats)
