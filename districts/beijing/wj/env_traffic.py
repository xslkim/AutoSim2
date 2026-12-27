"""Street furniture, seasonal foliage (`beijing_assets.foliage`) & grounded traffic (`beijing_assets.traffic`) for BJ04 C05 `wj`.

Covers both separated sectors without conflation:
  1. Wangjing St Sector (Winter 2023-01, `WJ_04_facade`, `WJ_04_axis`, `WJ_detail_03`, `C05-F`, `C05-R`):
     - SW directional signboard with 3D rear galvanized truss & vertical C-channel ribs facing -Y (`Main`, `Offset`,
       `Ref_WJ_04_facade`, `Ref_WJ_detail_03`, `C05-R`) and authentic 3-column blue front face (`阜安西路 / 望京街 / 阜通西大街`)
       facing +Y (`C05-F`), positioned behind the SW transit bus shelter.
     - SW traffic-camera cantilever mast, 3-panel + kiosk Beijing bus shelters, CCTV dome streetlights,
       NE `宏昌路 HONGCHANG Rd / 宏昌路口` signal & sign gantry, and distant 3-arrow lane sign.
     - `beijing_assets.foliage.winter_street_tree` (`fine_branches=True, trunk_sides=14` near cameras),
       `evergreen_cypress`, and `hedge_fringe` in the NE green verge & SW courtyard.
     - `beijing_assets.traffic` (`palette`, `car`, `pedestrian(..., winter=True)`, `cycle`) plus the signature
       green-and-white Beijing electric city bus in the right NWbound lane (`WJ_04_axis`).
  2. Futong West St Sector (Summer 2017-07, `Ref_WJ_04_bikelane`):
     - Foreground concrete utility pole with dual electrical boxes, long transit bus shelter row on the raised
       left island (keeping the 4.4 m dedicated bikeway 100% unobstructed), curved twin-arm streetlight,
       lush July `summer_sophora` green canopy, curb-parked `traffic.car` sedans/hatchbacks, ridden `traffic.cycle`
       bicycles & e-bikes, parked shared bikes, and summer sidewalk pedestrians.
"""

from __future__ import annotations

from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, summer_sophora, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import FT_ORIGIN, FT_YAW


def _rear_truss_cantilever_sign(root, galv_mat, alum_back, dark_clamp, sign_blue, sign_white):
    """Signature SW-curb directional signboard with 3D rear steel truss (-Y) & 3-lane blue front (+Y)."""
    # Stands on SW sidewalk curb edge at lx = -14.95, ly = 24.8 (behind the SW bus shelter!)
    g = root.child((-14.95, 24.8, 0.15))
    g.box((0.0, 0.0, 0.04), (0.58, 0.58, 0.08), galv_mat)
    g.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 7.35), 0.185, galv_mat, 14, r2=0.15)
    z_lo, z_hi = 5.38, 6.72
    for za in (z_lo, z_hi):
        g.cylinder((0.0, 0.0, za), (6.20, 0.0, za), 0.092, galv_mat, 12)
        g.box((0.20, 0.0, za), (0.28, 0.34, 0.28), dark_clamp)
    for k in range(4):
        xa = 0.55 + k * 1.35
        xb = xa + 1.35
        g.beam((xa, 0.0, z_lo), (xb, 0.0, z_hi), 0.048, 0.048, galv_mat)
        g.beam((xb, 0.0, z_lo), (xb, 0.0, z_hi), 0.052, 0.052, galv_mat)

    bw, bh, zc = 4.20, 2.32, 6.05
    # Aluminum back skin (-Y toward Main/Offset/WJ_detail_03) + blue front face (+Y toward C05-F!)
    g.box((4.15, 0.135, zc), (bw, 0.026, bh), alum_back)
    g.box((4.15, 0.158, zc), (bw + 0.04, 0.014, bh + 0.04), sign_white)
    g.box((4.15, 0.170, zc), (bw - 0.08, 0.016, bh - 0.08), sign_blue)
    for zs in (zc - 0.56, zc, zc + 0.56):
        g.box((4.15, 0.118, zs), (bw + 0.02, 0.016, 0.032), dark_clamp)
    for xr in (2.30, 3.22, 4.15, 5.08, 6.00):
        g.box((xr, 0.082, zc), (0.075, 0.088, bh + 0.06), galv_mat)
        for za in (z_lo, z_hi):
            g.box((xr, 0.045, za), (0.14, 0.15, 0.16), dark_clamp)

    # Authentic 3-column front legend facing +Y (local_yaw = pi, non-mirrored from NW looking SE as in C05-F!)
    for div_x in (2.78, 5.52):
        if 2.15 < div_x < 6.15:
            g.box((div_x, 0.182, zc), (0.035, 0.010, bh - 0.16), sign_white)
    for col_x, title, sub, turn in (
        (5.50, "阜安西路", "宏昌路", 0.28),
        (4.15, "望京街", "(南湖渠)", 0.0),
        (2.80, "阜通西大街", "北四环", -0.28),
    ):
        g.text_3d(title, (col_x, 0.184, zc + 0.72), 0.24, sign_white, local_yaw=pi, max_width=1.22, depth=0.018)
        g.text_3d(sub, (col_x, 0.184, zc + 0.36), 0.17, sign_white, local_yaw=pi, max_width=1.15, depth=0.016)
        g.box((col_x, 0.184, zc - 0.42), (0.10, 0.012, 0.68), sign_white)
        if abs(turn) > 0.01:
            g.beam((col_x, 0.184, zc - 0.12), (col_x + turn, 0.184, zc + 0.06), 0.09, 0.014, sign_white)
        else:
            g.box((col_x, 0.184, zc - 0.02), (0.22, 0.012, 0.16), sign_white)


def _sw_camera_mast(root, galv_mat, dark_mat, cam_white):
    """SW sidewalk horizontal enforcement camera arm (`WJ_04_axis` left & `C05-R` foreground-left)."""
    c = root.child((-14.95, 7.2, 0.15))
    c.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.15, galv_mat, 12, r2=0.125)
    c.cylinder((0.0, 0.0, 5.95), (6.40, 0.0, 5.95), 0.085, galv_mat, 10)
    for xc in (3.1, 4.6, 6.0):
        c.box((xc, 0.0, 6.18), (0.24, 0.34, 0.20), cam_white)
        c.box((xc, 0.18, 6.18), (0.18, 0.06, 0.14), dark_mat)


def _ne_hongchang_signal_sign(root, galv_mat, sign_blue, sign_white, dark_mat, amber_emit, red_emit):
    """NE-curb overhead traffic signal & blue '宏昌路 HONGCHANG Rd / 宏昌路口' gantry (`WJ_04_axis` upper-right)."""
    s = root.child((9.10, 10.6, 0.15))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.45), 0.18, galv_mat, 12, r2=0.145)
    for za in (5.48, 6.82):
        s.cylinder((0.0, 0.0, za), (-6.8, 0.0, za), 0.085, galv_mat, 10)
    bw, bh, zc = 3.75, 2.24, 6.12
    s.box((-3.35, -0.11, zc), (bw + 0.08, 0.05, bh + 0.08), dark_mat)
    s.box((-3.35, -0.145, zc), (bw, 0.03, bh), sign_white)
    s.box((-3.35, -0.168, zc), (bw - 0.10, 0.02, bh - 0.10), sign_blue)
    s.text_3d("宏昌路", (-4.25, -0.185, zc + 0.68), 0.34, sign_white, local_yaw=0.0, max_width=1.45, depth=0.024)
    s.text_3d("HONGCHANG Rd", (-4.25, -0.185, zc + 0.35), 0.14, sign_white, local_yaw=0.0, max_width=1.55, depth=0.018)
    s.text_3d("(广顺北大街)", (-4.25, -0.185, zc + 0.08), 0.16, sign_white, local_yaw=0.0, max_width=1.45, depth=0.018)
    s.text_3d("宏昌路", (-2.45, -0.185, zc + 0.68), 0.34, sign_white, local_yaw=0.0, max_width=1.45, depth=0.024)
    s.text_3d("HONGCHANG Rd", (-2.45, -0.185, zc + 0.35), 0.14, sign_white, local_yaw=0.0, max_width=1.55, depth=0.018)
    s.text_3d("(宏泰西街)", (-2.45, -0.185, zc + 0.08), 0.16, sign_white, local_yaw=0.0, max_width=1.45, depth=0.018)
    s.text_3d("宏昌路口", (-3.35, -0.185, zc - 0.74), 0.25, sign_white, local_yaw=0.0, max_width=1.65, depth=0.022)
    s.box((-3.35, -0.185, zc - 0.24), (1.35, 0.018, 0.10), sign_white)
    s.box((-3.35, -0.185, zc - 0.42), (0.11, 0.018, 0.32), sign_white)
    for xs in (-5.55, -1.25):
        s.box((xs, -0.16, 6.92), (0.34, 0.26, 0.88), dark_mat)
        s.cylinder((xs, -0.29, 7.16), (xs, -0.32, 7.16), 0.095, red_emit, 12)
        s.cylinder((xs, -0.29, 6.92), (xs, -0.32, 6.92), 0.095, amber_emit, 12)


def _bus_shelter(root, dark_steel, roof_glass, ad_green, ad_cream, ad_red, bench_metal, x_pos, y_center, yaw_rot=pi * 0.5):
    """Beijing transit bus stop shelter with 3-bay lightbox panels (`WJ_04_axis`, `C05-R` & `WJ_04_bikelane`)."""
    b = root.child((x_pos, y_center, 0.15), yaw_rot)
    span = 7.6
    b.box((0.0, 0.15, 2.86), (span, 1.65, 0.10), dark_steel)
    b.box((0.0, 0.10, 2.93), (span - 0.16, 1.55, 0.04), roof_glass)
    for sx in (-3.45, -1.12, 1.18, 3.45):
        b.cylinder((sx, 0.55, 0.0), (sx, 0.55, 2.84), 0.062, dark_steel, 10)
    for bx, col in ((-2.28, ad_green), (0.02, ad_cream), (2.30, ad_red)):
        b.box((bx, 0.55, 1.42), (1.86, 0.14, 1.96), dark_steel)
        b.box((bx, 0.46, 1.42), (1.70, 0.03, 1.78), col)
    b.box((0.0, 0.22, 0.46), (3.8, 0.38, 0.06), bench_metal)
    for lx_leg in (-1.45, 0.0, 1.45):
        b.box((lx_leg, 0.22, 0.23), (0.08, 0.30, 0.46), dark_steel)


def _cctv_streetlamp(root, pole_mat, lamp_mat, dark_mat, x, y, arm_dir=1.0):
    """Tall silver streetlamp with mid-height security CCTV dome camera arm (`WJ_04_facade` & `WJ_detail_03`)."""
    p = root.child((x, y, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.6), 0.13, pole_mat, 10, r2=0.072)
    p.beam((0.0, 0.0, 10.2), (arm_dir * 2.15, 0.0, 11.25), 0.065, 0.065, pole_mat)
    p.box((arm_dir * 2.32, 0.0, 11.26), (0.56, 0.24, 0.10), pole_mat)
    p.box((arm_dir * 2.32, 0.0, 11.20), (0.46, 0.18, 0.024), lamp_mat)
    p.box((0.0, -0.14, 2.45), (0.32, 0.22, 0.54), pole_mat)
    p.beam((0.0, 0.0, 4.45), (arm_dir * 0.72, 0.0, 4.45), 0.04, 0.04, pole_mat)
    p.cylinder((arm_dir * 0.70, 0.0, 4.45), (arm_dir * 0.70, 0.0, 4.26), 0.075, pole_mat, 10)
    p.cylinder((arm_dir * 0.70, 0.0, 4.26), (arm_dir * 0.70, 0.0, 4.18), 0.065, dark_mat, 10, r2=0.02)


def _distant_lane_arrow_sign(root, galv_mat, sign_blue, sign_white, dark_mat):
    """Distant overhead blue 3-arrow lane-direction sign gantry around ly = 118 (`WJ_04_axis` depth cue)."""
    s = root.child((9.10, 118.0, 0.15))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.15), 0.16, galv_mat, 10, r2=0.13)
    for za in (5.45, 6.65):
        s.cylinder((0.0, 0.0, za), (-8.4, 0.0, za), 0.08, galv_mat, 8)
    s.box((-5.4, -0.09, 6.05), (3.4, 0.05, 1.65), dark_mat)
    s.box((-5.4, -0.13, 6.05), (3.3, 0.025, 1.55), sign_white)
    s.box((-5.4, -0.15, 6.05), (3.18, 0.02, 1.43), sign_blue)
    for dx, turn in ((-0.95, -0.32), (0.0, 0.0), (0.95, 0.32)):
        ax = -5.4 + dx
        s.box((ax, -0.17, 5.92), (0.11, 0.015, 0.78), sign_white)
        if abs(turn) > 0.01:
            s.beam((ax, -0.17, 6.26), (ax + turn, -0.17, 6.46), 0.10, 0.018, sign_white)
        else:
            s.box((ax, -0.17, 6.38), (0.24, 0.015, 0.18), sign_white)


def _tree_pit(scope, soil, kerb):
    scope.box((0.0, 0.0, 0.012), (1.18, 1.18, 0.024), soil)
    for s in (-1.0, 1.0):
        scope.box((s * 0.62, 0.0, 0.03), (0.08, 1.26, 0.06), kerb)
        scope.box((0.0, s * 0.62, 0.03), (1.12, 0.08, 0.06), kerb)


def build_env(ir, root):
    """Build street furniture and seasonal `beijing_assets.foliage` across both separated `wj` sectors."""
    galv = ir.mat("WJ_E_Galv", "#b7bdc2", kind="metal", rough=0.33, metal=0.70)
    alum_back = ir.mat("WJ_E_SignAlumBack", "#8d9399", kind="metal", rough=0.40, metal=0.58)
    dark_clamp = ir.mat("WJ_E_DarkSteel", "#2b3036", kind="metal", rough=0.46, metal=0.52)
    sign_blue = ir.mat("WJ_E_SignBlue", "#1b54a2", kind="paint", rough=0.32)
    sign_white = ir.mat("WJ_E_SignWhite", "#f2f3ef", kind="paint", rough=0.34)
    roof_glass = ir.mat("WJ_E_BusGlass", "#5d7c86", kind="glass", rough=0.14)
    ad_green = ir.mat("WJ_E_AdGreen", "#739c79", rough=0.42, emit=0.22)
    ad_cream = ir.mat("WJ_E_AdCream", "#eae3cf", rough=0.38, emit=0.30)
    ad_red = ir.mat("WJ_E_AdRed", "#9e2b2b", kind="paint", rough=0.36, emit=0.22)
    lamp_emit = ir.mat("WJ_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    amber_emit = ir.mat("WJ_E_Amber", "#f5a623", rough=0.24, emit=1.10)
    red_emit = ir.mat("WJ_E_RedSig", "#d62828", rough=0.24, emit=0.85)
    conc_pole = ir.mat("WJ_E_ConcPole", "#8b8982", rough=0.82)
    rust_box = ir.mat("WJ_E_RustBox", "#7b5a42", kind="metal", rough=0.68, metal=0.35)

    bark = ir.mat("WJ_E_Bark", "#554c42", rough=0.89)
    twig = ir.mat("WJ_E_Twig", "#494239", rough=0.85)
    soil = ir.mat("WJ_E_Soil", "#443c32", rough=0.94)
    kerb = ir.mat("WJ_E_Kerb", "#8e8c86", rough=0.78)
    pine_mats = tuple(
        ir.mat(f"WJ_E_Pine_{i}", c, kind="leaf", rough=0.78)
        for i, c in enumerate(("#243b2c", "#2f4733", "#3b5437"))
    )
    hedge_mats = tuple(
        ir.mat(f"WJ_E_Hedge_{i}", c, kind="leaf", rough=0.75)
        for i, c in enumerate(("#36482b", "#455a36", "#536940"))
    )
    summer_leaves = tuple(
        ir.mat(f"WJ_E_SumLeaf_{i}", c, kind="leaf", rough=0.72)
        for i, c in enumerate(("#335526", "#446c2f", "#568238", "#699644"))
    )

    # =========================================================================
    # SECTOR 1: WANGJING ST (WINTER 2023-01)
    # =========================================================================
    _rear_truss_cantilever_sign(root, galv, alum_back, dark_clamp, sign_blue, sign_white)
    _sw_camera_mast(root, galv, dark_clamp, sign_white)
    _ne_hongchang_signal_sign(root, galv, sign_blue, sign_white, dark_clamp, amber_emit, red_emit)
    _distant_lane_arrow_sign(root, galv, sign_blue, sign_white, dark_clamp)

    # SW transit bus stop shelters: foreground pair (-8.0, +2.2) + timetable kiosk (+8.2) & next stop (+84.0, C05-F!)
    _bus_shelter(root, dark_clamp, roof_glass, ad_green, ad_cream, ad_red, galv, -15.65, 2.2)
    _bus_shelter(root, dark_clamp, roof_glass, ad_cream, ad_red, ad_green, galv, -15.65, -8.2)
    # Single-panel timetable kiosk at ly = +8.2 (visible bottom-left of WJ_04_facade & left of WJ_04_axis!)
    kiosk = root.child((-15.55, 8.2, 0.15))
    kiosk.box((0.0, 0.0, 1.38), (0.20, 1.65, 2.15), dark_clamp)
    kiosk.box((0.09, 0.0, 1.38), (0.04, 1.48, 1.88), ad_cream)
    kiosk.box((0.0, 0.0, 2.52), (0.85, 1.90, 0.08), dark_clamp)
    _bus_shelter(root, dark_clamp, roof_glass, ad_cream, ad_green, ad_red, galv, -15.65, 84.0)

    # CCTV dome streetlamps
    _cctv_streetlamp(root, galv, lamp_emit, dark_clamp, -14.85, 18.2, arm_dir=1.0)
    for yl in (-26.0, 56.0, 96.0, 136.0, 176.0):
        _cctv_streetlamp(root, galv, lamp_emit, dark_clamp, -14.85, yl, arm_dir=1.0)
    for yr in (-14.0, 34.0, 76.0, 116.0, 158.0):
        _cctv_streetlamp(root, galv, lamp_emit, dark_clamp, 9.20, yr, arm_dir=-1.0)

    # Shared `beijing_assets.foliage.winter_street_tree` along SW & NE sidewalks (fine_branches=True near cameras!)
    sw_trees = (-52.0, -38.0, -24.0, -14.5, 11.2, 16.8, 22.4, 28.8, 35.6, 42.8, 50.2, 57.8, 65.8, 74.5, 92.0, 108.0, 126.0, 146.0)
    for idx, ty in enumerate(sw_trees):
        t_sc = root.child((-15.75, ty, 0.15))
        _tree_pit(t_sc, soil, kerb)
        close = -18.0 <= ty <= 68.0
        winter_street_tree(
            t_sc,
            Random(90410 + idx),
            bark,
            twig,
            scale=0.96 if close else 0.92,
            fine_branches=close,
            trunk_sides=14 if close else 9,
        )

    # Courtyard winter trees & evergreen cypress accents behind the low community wall (ly in [68, 156])
    for idx, ty in enumerate(range(68, 158, 10)):
        tx = -23.8 - (idx % 2) * 3.4
        rng_c = Random(90520 + idx)
        if idx in (2, 6):
            evergreen_cypress(root.child((tx - 1.5, float(ty), 0.15)), rng_c, bark, pine_mats, height=7.4, radius=1.45)
        else:
            winter_street_tree(root.child((tx, float(ty), 0.15)), rng_c, bark, twig, scale=1.04)

    ne_trees = (-46.0, -30.0, -16.0, -3.5, 14.5, 28.0, 42.0, 56.0, 72.0, 90.0, 110.0, 132.0, 152.0)
    for idx, ty in enumerate(ne_trees):
        t_sc = root.child((9.55, ty, 0.15))
        _tree_pit(t_sc, soil, kerb)
        winter_street_tree(t_sc, Random(90460 + idx), bark, twig, scale=0.95, fine_branches=(-6.0 <= ty <= 45.0))

    # Clipped winter boxwood hedge along NE green verge strip (lx = +13.9, ly in [-24, 154])
    root.box((13.90, 65.0, 0.50), (0.76, 176.0, 0.56), hedge_mats[0])
    hedge_fringe(root.child((13.90, 153.0, 0.23), -pi * 0.5), Random(90601), twig, hedge_mats, 176.0, 0.78, 0.58)

    # =========================================================================
    # SECTOR 2: FUTONG WEST ST BIKE-LANE SECTOR (SUMMER 2017-07, `WJ_04_bikelane`)
    # =========================================================================
    ft = root.child(FT_ORIGIN, FT_YAW)

    # 1. Foreground left-island concrete utility pole, rusted secondary post & dual control boxes (`WJ_04_bikelane` left!)
    ft.cylinder((5.45, 2.70, 0.15), (5.45, 2.70, 7.60), 0.165, conc_pole, 14, r2=0.135)
    ft.cylinder((4.68, 2.58, 0.15), (4.68, 2.58, 3.85), 0.068, sign_white, 10)
    ft.box((4.52, 2.66, 2.42), (0.28, 0.34, 0.64), ad_cream)
    ft.box((5.32, 2.52, 1.92), (0.34, 0.26, 0.52), rust_box)
    ft.box((2.15, 3.55, 1.35), (0.90, 1.45, 2.38), rust_box)

    # 2. Long dark-steel & glass transit bus shelter row on raised left island (v = +3.35, u in [7.2, 28.5])
    #    Placed cleanly on the Z = 0.15 m island so the 4.4 m bike lane has zero column encroachment!
    for sh_u in (11.2, 19.6, 27.6):
        _bus_shelter(ft, dark_clamp, roof_glass, ad_cream, ad_green, ad_red, galv, sh_u, 3.45, yaw_rot=0.0)

    # 3. Curved twin-arm silver streetlight mast rising between the summer tree canopies (`WJ_04_bikelane` top-center!)
    sl = ft.child((29.8, 3.25, 0.15))
    sl.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.20), 0.13, galv, 10, r2=0.08)
    for sv in (-1.0, 1.0):
        sl.beam((0.0, 0.0, 8.95), (0.0, sv * 1.95, 10.15), 0.055, 0.055, galv)
        sl.beam((0.0, 0.0, 8.35), (0.0, sv * 0.95, 9.50), 0.032, 0.032, galv)
        sl.box((0.0, sv * 2.12, 10.18), (0.24, 0.48, 0.09), dark_clamp)
        sl.box((0.0, sv * 2.12, 10.13), (0.18, 0.38, 0.02), lamp_emit)

    # 4. Lush July Summer Sophora street-tree canopy arching over Futong West St bikeway (wx <= 997 m!)
    for idx, pit_u in enumerate((-11.5, -2.5, 6.5, 15.5, 24.5, 32.2)):
        summer_sophora(
            ft.child((pit_u, -5.85, 0.15)),
            Random(91400 + idx),
            bark,
            twig,
            summer_leaves,
            scale=1.02 if pit_u >= 6.0 else 0.94,
        )
    # Left-island summer Sophora trees beyond the bus shelter row (u = 33.5, 42.5, 50.5 -> v = +3.55 -> wx <= 995 m!)
    for idx, isl_u in enumerate((33.5, 42.5, 50.5)):
        summer_sophora(
            ft.child((isl_u, 3.55, 0.15)),
            Random(91450 + idx),
            bark,
            twig,
            summer_leaves,
            scale=1.05,
        )


# ---------------------------------------------------------------------------
# Grounded Beijing Green-White Electric Bus + Shared `beijing_assets.traffic`
# ---------------------------------------------------------------------------

def _shell(scope, mat, rows, corners=5):
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, w, front, rear, r) in enumerate(rows):
        for j, (x, y) in enumerate(((w - r, rear - r), (r - w, rear - r), (r - w, front + r), (w - r, front + r))):
            for k in range(corners + 1):
                phi = (j + k / corners) * pi / 2.0
                points.append((x + r * cos(phi), y + r * sin(phi), z))
        if i:
            for j in range(n):
                a = (i - 1) * n + j
                c = (i - 1) * n + (j + 1) % n
                faces.append((a, c, c + n, a + n))
                smooth.append(True)
    faces += [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    scope.mesh(points, faces, mat, smooth=smooth + [False, False])


def _bus_wheel(scope, m, x_out, y_axle, radius=0.49, width=0.25, side=1):
    n = 24
    angles = sorted([tau * i / n for i in range(n)] + [1.5 * pi - 0.13, 1.5 * pi + 0.13])
    n = len(angles)

    def pt(a, rho, recess):
        return side * (x_out - recess), y_axle + rho * cos(a), max(0.0, radius - 0.004 + rho * sin(a))

    profile = ((0.60, 1.0), (0.90, 1.02), (1.0, 0.80), (1.0, 0.18), (0.90, 0.02), (0.60, 0.03))
    pts = [pt(a, radius * rr, gap * width) for rr, gap in profile for a in angles]
    faces = []
    for j in range(len(profile) - 1):
        for k in range(n):
            a = j * n + k
            c = j * n + (k + 1) % n
            f = (a, c, c + n, a + n)
            faces.append(f if side > 0 else f[::-1])
    scope.mesh(pts, faces, m["rubber"], smooth=True)
    scope.cylinder(pt(0.0, 0.0, width * 0.85), pt(0.0, 0.0, 0.018), radius * 0.58, m["alloy"], 16)
    scope.cylinder(pt(0.0, 0.0, 0.02), pt(0.0, 0.0, 0.004), radius * 0.22, m["bright"], 12)


def _green_electric_bus(scope, m, bus_green, bus_white, plate_ev):
    """Grounded green-white-black Beijing electric city bus with interior floor deck & diagonal flash (`WJ_04_axis`)."""
    w, half, r_w = 1.24, 5.75, 0.49
    axles = (-3.15, 2.85)
    cut = r_w + 0.07
    scope.box((0.0, 0.0, 0.68), (1.98, 11.1, 0.88), m["liner"])
    scope.box((0.0, 0.0, 0.38), (2.32, 11.2, 0.08), m["cabin"])
    scope.box((0.0, 0.1, 1.52), (2.10, 9.8, 0.48), m["seat"])
    for side in (-1, 1):
        for ya in axles:
            _bus_wheel(scope, m, w - 0.03, ya, r_w, width=0.25, side=side)
        knots = sorted(
            [-half + 0.16, axles[0] - cut - 0.04, axles[0] + cut + 0.04, axles[1] - cut - 0.04, axles[1] + cut + 0.04, half - 0.16]
            + [ya + cut * cos(pi * j / 14.0) for ya in axles for j in range(15)]
        )
        verts, faces = [], []
        for idx, yy in enumerate(knots):
            d_ax = min(abs(yy - ya) for ya in axles)
            z_arch = (r_w + 0.01 + (max(0.0, cut * cut - d_ax * d_ax) ** 0.5)) if d_ax <= cut + 1e-4 else 0.27
            verts.extend(((side * (w - 0.24), yy, z_arch), (side * (w - 0.01), yy, z_arch + 0.01), (side * w, yy, 1.18)))
            if idx:
                k = (idx - 1) * 3
                f1, f2 = (k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)
                faces.extend((f1, f2) if side > 0 else (f1[::-1], f2[::-1]))
        scope.mesh(verts, faces, bus_green, smooth=True)
        scope.quad(
            (side * (w + 0.006), -2.45, 0.30),
            (side * (w + 0.006), 0.85, 0.30),
            (side * (w + 0.006), 1.95, 1.16),
            (side * (w + 0.006), -1.45, 1.16),
            bus_white,
        )
        for lv in range(7):
            scope.box((side * (w + 0.008), half - 1.35, 1.26 + lv * 0.065), (0.016, 1.85, 0.035), m["liner"])
            scope.box((side * (w + 0.008), half - 0.85, 0.45 + lv * 0.095), (0.016, 0.92, 0.045), m["liner"])

    for end_s in (-1, 1):
        scope.box((0.0, end_s * (half - 0.06), 0.72), (2.36, 0.12, 0.90), bus_green)
    scope.box((0.0, half - 0.02, 1.48), (2.32, 0.08, 0.62), bus_green)
    for lv in range(8):
        scope.box((0.0, half + 0.025, 0.46 + lv * 0.085), (1.72, 0.03, 0.042), m["liner"])
    _shell(scope, m["windshield"], ((1.18, w - 0.01, -half + 0.02, half - 0.02, 0.18), (2.82, w - 0.04, -half + 0.10, half - 0.04, 0.20)))
    _shell(scope, bus_green, ((2.82, w - 0.03, -half + 0.08, half - 0.05, 0.19), (3.12, w - 0.12, -half + 0.22, half - 0.18, 0.22)))
    scope.box((0.0, 0.4, 3.22), (1.58, 4.6, 0.22), bus_white)
    for side in (-1, 1):
        for i in range(8):
            yp = -half + 0.35 + i * 1.52
            scope.beam((side * (w - 0.02), yp, 1.18), (side * (w - 0.05), yp, 2.84), 0.07, 0.09, m["liner"])
        scope.box((side * 0.98, half + 0.01, 0.88), (0.16, 0.06, 0.62), m["tail"])
        scope.box((side * 0.92, -half + 0.03, 0.74), (0.28, 0.08, 0.22), m["lamp"])
    scope.box((0.0, half + 0.025, 0.38), (0.44, 0.03, 0.14), plate_ev)


def build_traffic(ir, root):
    """Place grounded `beijing_assets.traffic` vehicles, cyclists, and pedestrians in both `wj` sectors."""
    m = traffic_palette(ir, prefix="WJ_T_")
    bus_green = ir.mat("WJ_T_bus_green", "#62a82c", kind="paint", rough=0.26, metal=0.18)
    bus_white = ir.mat("WJ_T_bus_white", "#ecece6", kind="paint", rough=0.28, metal=0.12)
    plate_ev = ir.mat("WJ_T_plate_ev", "#38a852", kind="paint", rough=0.32, metal=0.12)
    espresso = ir.mat("WJ_T_espresso", "#362823", kind="paint", rough=0.24, metal=0.34)
    bike_cyan = ir.mat("WJ_T_bike_cyan", "#2d89c8", kind="paint", rough=0.30, metal=0.18)

    # =========================================================================
    # SECTOR 1: WANGJING ST TRAFFIC (WINTER)
    # Note: `traffic.car`, `pedestrian`, `cycle` face local +X!
    #   - Facing SE (-Y on Wangjing St): yaw = -pi / 2
    #   - Facing NW (+Y on Wangjing St): yaw = +pi / 2
    # =========================================================================
    se_yaw = -pi * 0.5
    nw_yaw = pi * 0.5

    # 1. SW curbside parallel-parked & double-parked fleet (`WJ_04_facade`, `WJ_detail_03`, `C05-F`, `C05-R`)
    car(root.child((-10.15, 7.4, 0.0), se_yaw + 0.05), m, espresso, tall=False)
    car(root.child((-13.10, 9.8, 0.0), se_yaw + 0.02), m, m["pearl"], tall=False)
    car(root.child((-12.85, 14.2, 0.0), se_yaw), m, m["bone"], tall=True)
    car(root.child((-10.55, 16.6, 0.0), se_yaw - 0.04), m, m["slate"], tall=True)
    car(root.child((-12.85, 22.4, 0.0), se_yaw), m, m["pearl"], tall=True)
    car(root.child((-12.95, 28.8, 0.0), se_yaw), m, m["bone"], tall=False)
    car(root.child((-13.00, 35.6, 0.0), se_yaw), m, m["pearl"], tall=True)
    car(root.child((-13.05, 42.4, 0.0), se_yaw), m, m["silver_warm"], tall=False)
    car(root.child((-13.05, 49.4, 0.0), se_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((-13.05, 56.6, 0.0), se_yaw), m, m["champagne"], tall=False)
    car(root.child((-13.05, 64.0, 0.0), se_yaw), m, m["pearl"], tall=True)

    # 2. NE-side NWbound traffic (`WJ_04_axis`: green-white electric bus in right lane + white car in middle lane!)
    _green_electric_bus(root.child((3.85, 9.2, 0.0), pi), m, bus_green, bus_white, plate_ev)
    car(root.child((0.15, 23.5, 0.0), nw_yaw), m, m["pearl"], tall=False)
    car(root.child((-3.35, 34.0, 0.0), nw_yaw), m, m["champagne"], tall=False)
    car(root.child((-3.40, 68.0, 0.0), nw_yaw), m, m["charcoal_car"], tall=False)
    # Moving SEbound sedan in inner SW lane (`C05-F`)
    car(root.child((-6.80, 54.0, 0.0), se_yaw), m, m["charcoal_car"], tall=False)

    # 3. NE dedicated bike-lane winter e-bike delivery/commuter riders & SW sidewalk winter pedestrians (Z = 0.15)
    cycle(root.child((6.95, 26.0, 0.0), nw_yaw), m, m["charcoal_car"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((7.15, 48.0, 0.0), nw_yaw), m, m["blue"], electric=False, rider=m["sage"], summer=False)
    # Parked e-bikes near 7-Eleven convenience store sidewalk (`WJ_detail_03`)
    for eb_i, eb_y in enumerate((13.4, 15.1)):
        cycle(root.child((-18.7, eb_y, 0.15), 0.25 - 0.18 * eb_i), m, m["pearl" if eb_i else "slate"], electric=True)

    pedestrian(root.child((-15.3, -1.8, 0.15), 0.10), m, m["sage"], m["denim"], index=0, winter=True)
    pedestrian(root.child((-17.9, 19.8, 0.15), nw_yaw), m, m["ink"], m["ink"], index=1, winter=True)
    pedestrian(root.child((-18.2, 33.5, 0.15), se_yaw), m, m["clay"], m["denim"], index=2, winter=True)
    pedestrian(root.child((-17.6, 52.0, 0.15), nw_yaw), m, m["sand"], m["ink"], index=4, winter=True)

    # =========================================================================
    # SECTOR 2: FUTONG WEST ST BIKE-LANE TRAFFIC (SUMMER, `Ref_WJ_04_bikelane`)
    # In `ft` frame, +X is forward (40.55 deg NE), Z = 0.0 on road, Z = 0.15 on sidewalk.
    # =========================================================================
    ft = root.child(FT_ORIGIN, FT_YAW)

    # 1. Right-curb parallel-parked cars matching `WJ_04_bikelane.png` right foreground:
    #    maroon/red sedan nose (u = 4.3), silver hatchback/MPV (u = 10.6), black sedan (u = 19.8), distant sedan (u = 31.5)
    car(ft.child((4.25, -3.50, 0.0), 0.0), m, m["maroon"], tall=False)
    car(ft.child((10.65, -3.52, 0.0), 0.0), m, m["silver_warm"], tall=True)
    car(ft.child((19.85, -3.52, 0.0), 0.0), m, m["charcoal_car"], tall=False)
    car(ft.child((31.50, -3.52, 0.0), 0.0), m, m["bone"], tall=False)

    # Main-carriageway background vehicles visible through the left island gap (`WJ_04_bikelane` far-left!)
    car(ft.child((13.5, 11.1, 0.0), 0.0), m, m["pearl"], tall=False)
    car(ft.child((28.0, 7.6, 0.0), 0.0), m, m["slate"], tall=True)

    # 2. Ridden bicycles & e-bikes cruising NE along the dedicated bike lane (`WJ_04_bikelane` center!)
    cycle(ft.child((12.4, -0.55, 0.0), 0.02), m, m["charcoal_car"], electric=False, rider=m["ink"], summer=True)
    cycle(ft.child((17.8, 1.35, 0.0), -0.03), m, m["blue"], electric=False, rider=m["sky_shirt"], summer=True)
    cycle(ft.child((23.6, 0.15, 0.0), 0.0), m, m["pearl"], electric=True, rider=m["cotton"], summer=True)
    cycle(ft.child((34.0, -0.25, 0.0), 0.0), m, m["sun"], electric=False, rider=m["olive"], summer=True)

    # 3. Neat row of parked blue/white shared bicycles on right sidewalk (`WJ_04_bikelane` bottom-right!)
    for sb_i in range(6):
        cycle(
            ft.child((7.2 + sb_i * 0.78, -6.35, 0.15), pi * 0.52),
            m,
            bike_cyan if sb_i % 2 == 0 else m["pearl"],
            electric=False,
            rider=None,
            basket=True,
        )

    # 4. Summer sidewalk pedestrians
    pedestrian(ft.child((22.5, -8.15, 0.15), 0.0), m, m["cotton"], m["denim"], index=3, winter=False)
    pedestrian(ft.child((16.2, 3.10, 0.15), 0.0), m, m["sky_shirt"], m["ink"], index=5, winter=False)
