"""Independent Danleng Street commercial canyon (ZGC_03_axis & ZGC_03_facade).

The two registered 2019 views share one camera. The BD_002 reverse views
constrain occlusion order only. The right lane offset, mall setbacks, planters
and residential massing are visual estimates, not surveyed measurements.
"""
from math import pi, radians, tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.storefront import display as storefront_display
from beijing_assets.traffic import (
    car as shared_car,
    cycle as shared_cycle,
    palette as traffic_palette,
    pedestrian as shared_pedestrian,
)


def _curved_streetlight(dl, u, v, dir_v, pole_mat, head_mat, lens_mat):
    """Tall curved single-arm galvanized streetlight arching over Danleng St (`ZGC_03_axis` left!)."""
    dl.cylinder((u, v, 0.15), (u, v, 0.30), 0.17, head_mat, 10)
    dl.cylinder((u, v, 0.30), (u, v, 8.20), 0.115, pole_mat, 12, r2=0.070)
    pts = (
        (u, v, 8.15),
        (u, v + dir_v * 0.32, 8.95),
        (u, v + dir_v * 0.96, 9.58),
        (u, v + dir_v * 1.82, 9.98),
        (u, v + dir_v * 2.68, 10.16),
    )
    rads = (0.068, 0.058, 0.048, 0.040, 0.034)
    for i in range(len(pts) - 1):
        dl.cylinder(pts[i], pts[i + 1], rads[i], pole_mat, 10, r2=rads[i + 1])
    lv = v + dir_v * 2.94
    dl.box((u, lv, 10.18), (0.28, 0.62, 0.10), head_mat)
    dl.box((u, lv, 10.13), (0.22, 0.48, 0.02), lens_mat)


def _planter_strip(dl, u0, u1, v_sign, mats, seed):
    """Signature Danleng St bike-lane divider planters: dark-green winter wraps & red floral troughs."""
    rng = Random(seed)
    v = v_sign * 7.55
    face_v = v - v_sign * 0.385
    u = u0
    idx = 0
    while u + (2.72, 1.06, 3.26)[idx % 3] <= u1:
        kind = idx % 3
        if kind == 0:
            # Dark-green winter canvas-wrapped hedge box (2.55m) on embossed charcoal plinth
            dl.box((u + 1.28, v, 0.14), (2.52, 0.76, 0.28), mats["slate_pot"])
            for m_k in (-0.75, 0.0, 0.75):
                dl.box((u + 1.28 + m_k, face_v, 0.14), (0.16, 0.018, 0.12), mats["pale_pot"])
            dl.box((u + 1.28, v, 0.59), (2.46, 0.72, 0.62), mats["wrap_green"])
            # Folded winter covers with an irregular stitched diagonal.
            for j in range(6):
                x = u + 0.08 + j * .40
                bottom = (x, v - v_sign*.363, .305)
                tip = (x + .29, v - v_sign*rng.uniform(.388, .408), .79)
                top = (x + .39, v - v_sign*.363, .895)
                p = (bottom, tip, top, (x+.395, v-v_sign*.363, .31))
                dl.quad(*(p[::-1] if v_sign > 0 else p), mats["wrap_fold"])
            dl.box((u + 1.28, v, 0.91), (2.50, 0.75, 0.035), mats["wrap_green"])
            u += 2.72
        elif kind == 1:
            # Pale grey cube planter with winter foliage sprigs (0.92m)
            dl.box((u + 0.46, v, 0.30), (0.88, 0.70, 0.60), mats["pale_pot"])
            dl.box((u + 0.46, v, 0.63), (0.74, 0.56, 0.14), mats["sage_leaf"])
            hedge_fringe(
                dl.child((u + 0.08, v, 0.58), 0.0),
                rng,
                mats["twig"],
                (mats["sage_leaf"], mats["dark_leaf"]),
                0.76,
                0.54,
                0.18,
            )
            u += 1.06
        else:
            # Long charcoal planter trough filled with crimson-red winter flowers (3.10m)
            dl.box((u + 1.55, v, 0.25), (3.06, 0.74, 0.50), mats["slate_pot"])
            for m_k in (-0.95, 0.0, 0.95):
                dl.box((u + 1.55 + m_k, face_v, 0.24), (0.18, 0.018, 0.14), mats["pale_pot"])
            dl.box((u + 1.55, v, 0.51), (2.92, 0.62, 0.08), mats["dark_leaf"])
            hedge_fringe(
                dl.child((u + 0.12, v, 0.48), 0.0),
                rng,
                mats["twig"],
                (mats["red_flower"], mats["crimson_flower"], mats["dark_leaf"]),
                2.86,
                0.58,
                0.20,
            )
            u += 3.26
            for j in range(24):
                x = u - 3.14 + j*.123
                for side in (-1, 1):
                    y = v + side*rng.uniform(.07, .246)
                    h = rng.uniform(.605, .74)
                    dl.cylinder((x, y, .545), (x, y, h), .075,
                                mats[rng.choice(("red_flower", "crimson_flower"))], 6, r2=.048)
        width = (2.52, .88, 3.06)[kind]
        cx = u - (1.44, .60, 1.71)[kind]
        dl.box((cx, v, (.275, .58, .49)[kind]), (width+.035, .77, .048), mats["granite"])
        idx += 1


def _taxi(dl, u, v, yaw, tp, upper_mat, decal_mat):
    """Beijing dual-tone Hyundai taxi using shared `beijing_assets.traffic.car` + glowing roof dome."""
    sc = dl.child((u, v, 0.0), yaw)
    shared_car(sc, tp, upper_mat, taxi_gold=tp["sun"])
    for sv in (-0.885, 0.885):
        sc.box((0.10, sv, 0.54), (0.58, 0.015, 0.15), decal_mat)


def _covered_tricycle(scope, tp, body_mat, glass_mat):
    """Sculpted maroon covered 3-wheel electric scooter along south bike lane (`ZGC_03_axis` right!)."""
    r_w = 0.22
    scope.cylinder((0.86, -0.05, r_w), (0.86, 0.05, r_w), r_w, tp["rubber"], 16)
    scope.cylinder((0.86, -0.055, r_w), (0.86, 0.055, r_w), r_w * 0.55, tp["alloy"], 12)
    for sv in (-0.47, 0.47):
        scope.cylinder((-0.78, sv - 0.05, r_w), (-0.78, sv + 0.05, r_w), r_w, tp["rubber"], 16)
        scope.cylinder((-0.78, sv - 0.055, r_w), (-0.78, sv + 0.055, r_w), r_w * 0.55, tp["alloy"], 12)
    scope.box((-0.06, 0.0, 0.48), (2.06, 1.02, 0.40), body_mat)
    scope.box((-0.18, 0.0, 0.86), (1.28, 0.84, 0.34), tp["cabin"])
    gv = (
        (-0.98, -0.49, 0.68), (0.58, -0.46, 0.68), (0.58, 0.46, 0.68), (-0.98, 0.49, 0.68),
        (-0.92, -0.46, 1.32), (0.36, -0.43, 1.32), (0.36, 0.43, 1.32), (-0.92, 0.46, 1.32),
    )
    scope.mesh(gv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), glass_mat)
    scope.box((-0.24, 0.0, 1.35), (1.58, 1.00, 0.07), body_mat)
    scope.box((-0.24, 0.0, 1.40), (1.42, 0.92, 0.04), tp["bone"])
    for sv in (-1.0, 1.0):
        scope.beam((0.58, sv * 0.46, 0.68), (0.36, sv * 0.43, 1.32), 0.05, 0.05, body_mat)
        scope.beam((-0.98, sv * 0.49, 0.68), (-0.92, sv * 0.46, 1.32), 0.06, 0.05, body_mat)
        scope.box((-1.08, sv * 0.34, 0.56), (0.05, 0.18, 0.12), tp["tail"])
    scope.box((-1.09, 0.0, 0.40), (0.03, 0.28, 0.12), tp["sun"])


def _stepped_residential_slab(dl, mats):
    """Shift the estimated flats downstreet to clear sky east of the mall."""
    sections = (66.5, 80.8, 95.1, 109.4)
    st = 2.95
    for s_i, uc in enumerate(sections):
        fls = (5, 6, 7, 8)[s_i]
        h = fls * st
        vc = 25.1 + (3 - s_i)*3.7
        w_s, d_s = 14.3, 12.6
        dl.box((uc, vc, 0.15 + h * 0.5), (w_s, d_s, h), mats["res_cream"])
        dl.box((uc, vc, 0.15 + h + 0.25), (w_s + 0.4, d_s + 0.4, 0.45), mats["res_brown"])
        dl.box((uc - 1.5, vc + 0.4, 0.15 + h + 1.55), (5.8, 6.4, 2.35), mats["res_cream"])
        dl.box((uc - 1.5, vc + 0.4, 0.15 + h + 2.82), (6.2, 6.8, 0.24), mats["res_brown"])
        v_front = vc - d_s * 0.5
        for bx_off in (-3.9, 1.8):
            dl.box((uc + bx_off, v_front - 0.08, 0.15 + h * 0.5), (2.2, 0.28, h - 0.4), mats["res_brown"])
        # Projecting enclosed balconies break the west gable. Their piers
        # alternate across sections, avoiding rows of identical square holes.
        xw = uc - w_s*.5
        bay_y = vc + (-2.55 if s_i % 2 else 2.55)
        dl.box((xw-.51, bay_y, .15+h*.5), (1.04, 5.44, h), mats["res_brown"])
        for side in (-1, 1):
            dl.box((xw-.66, bay_y + 2.62*side, .15+h*.5), (1.44, .32, h), mats["res_trim"])
        for fl in range(fls):
            zf = 1.85 + fl * st
            dl.box((xw-1.10, bay_y, zf-1.06), (.45, 5.3, .41), mats["res_cream"])
            for k in range(3):
                dl.box((xw-1.11, bay_y+1.59*(k-1), zf), (.18, 1.48, 1.62),
                       mats["tower_glass_a" if (fl+2*k+s_i)%5 else "poster_warm"])
            dl.box((uc, v_front - 0.06, zf - 1.05), (w_s - 0.4, 0.18, 0.22), mats["res_trim"])
            for wx_off in (-5.85, -2.0, 5.0):
                dl.box((uc + wx_off, v_front - 0.04, zf), (2.3, 0.14, 1.56), mats["facade_dark"])
                dl.box((uc + wx_off, v_front - 0.10, zf), (0.08, 0.16, 1.56), mats["res_cream"])
            for wv_off in (-4.8, -1.6, 1.6, 4.8):
                if abs(vc+wv_off-bay_y) < 3.0:
                    continue
                dl.box((uc - w_s * 0.5 - 0.04, vc + wv_off, zf), (0.14, 1.85, 1.52), mats["facade_dark"])


def _link_plaza_north(dl, mats, rng):
    """Georeferenced Link Plaza Zhongguancun / ECMall (`ZGC_03_facade` & `ZGC_03_axis`)."""
    # Accessible gap between the paired beds. The two BD_002 views
    # reverse the occlusion of the planter end, kerb, spheres and corner.
    for a, b in ((-38., -29.), (-20., 10.8), (22., 49.), (51., 89.)):
        c = .5*(a+b)
        dl.box((c, 16.1, .41), (b-a, 5.2, .52), mats["granite"])
        dl.box((c, 16.1, .67), (b-a-.1, 4.95, .12), mats["dark_leaf"])
        for row, material in ((14.15, "sage_leaf"), (17.9, "dark_leaf")):
            dl.box((c, row, .775), (b-a-.22, .88, .16), mats[material])
            hedge_fringe(dl.child((a+.12, row, .77)), rng, mats["twig"],
                         (mats[material], mats["dark_leaf"]), b-a-.24, .88, .30)
    for i in range(7):
        x = 11.6+i*1.57
        dl.cylinder((x, 13.66, .15), (x, 13.66, .24), .157, mats["granite"], 12)
        for j in range(-3, 4):
            z = .43 + .062*j
            ra = (.23**2 - ((j-.5)*.062)**2)**.5
            rb = (.23**2 - ((j+.5)*.062)**2)**.5
            dl.cylinder((x, 13.66, z-.031), (x, 13.66, z+.031), ra, mats["concrete"], 12, r2=rb)
    for x in (-30., -18., -11., -4., 4., 9., 23., 29., 38., 46.):
        winter_street_tree(dl.child((x, 19.4, .15), rng.random()*tau),
                           rng, mats["bark"], mats["twig"], scale=rng.uniform(.95, 1.21),
                           fine_branches=True)
    _mall_shell(dl.child((-6.2, 4.8, 0.)), mats)
    _mall_east(dl, mats, rng)


def _mall_shell(dl, mats):
    # Main Link Plaza / ECMall podium mass (`u in [-27.0, +20.2], v_wall = 24.6m`)
    # CRITICAL: Recess 1F-2F backing core to `v >= v_wall + 3.2m` so clear glass & displays transmit!
    v_wall = 24.60
    dl.box((-3.4, 39.9, 13.8), (47.2, 24.2, 27.3), mats["iron"])
    dl.box((-3.4, 38.3, 18.8), (47.2, 27.4, 17.3), mats["iron"])

    # Ground floor (1F, Z = 0.15..5.15m) branded clear-glass storefronts facing South (`-V`, yaw=0.0)
    shops = (
        (-21.9, 9.8, "steel_dark", "时尚精品", "gold"),
        (-12.1, 9.6, "bronze_dark", "GODIVA", "gold"),
        (-2.6, 9.2, "iron", "TSL 谢瑞麟", "white_emit"),
        (6.9, 9.6, "iron", "珠宝", "gold"),
        (15.9, 8.4, "pink_awning", "ETUDE HOUSE", "white_emit"),
    )
    for idx_s, (uc, w, fascia_key, title, txt_key) in enumerate(shops):
        # Floor, reveals and ceiling bound each display without filling it.
        dl.box((uc, v_wall + 1.49, .166), (w-.12, 3.08, .032), mats["white_stone"])
        dl.box((uc, v_wall + 1.49, 4.99), (w-.12, 3.08, .16), mats["concrete"])
        for side in (-1, 1):
            dl.box((uc + side*(w*.5-.12), v_wall+1.60, 2.57), (.23, 3.20, 4.84), mats["granite"])
        dl.box((uc, v_wall + 2.95, 2.65), (w - 0.30, 0.30, 4.95), mats["soffit_dark"])
        dl.box((uc, v_wall + 1.35, 4.55), (w - 0.90, 1.60, 0.08), mats["shop_glow"])
        storefront_display(
            dl.child((uc, v_wall + 0.42, 0.18), 0.0),
            min(5.8, w - 1.1),
            idx_s + 1,
            mats["iron"],
            mats["shop_glow"],
            mats["beige_stone"],
            (mats["ec_orange"], mats["pink_awning"], mats["blue_sign"], mats["white_stone"]),
        )
        dl.box((uc, v_wall - 0.16, 4.38), (w - 0.18, 0.48, 1.12), mats[fascia_key])
        dl.text_3d(title, (uc, v_wall - 0.42, 4.36), 0.44, mats[txt_key],
                   local_yaw=0.0, max_width=w * 0.80, bold=True, depth=0.035)
        for sd in (-1, 1):
            x_edge = uc + sd*(w*.5-1.03)
            dl.box((x_edge, v_wall+1.32, .49), (1.28, 1.0, .60), mats["white_stone"])
            dl.box((x_edge, v_wall+1.4, 1.66), (.82, .18, 1.79),
                   mats[("poster_warm", "poster_tint", "shop_glow")[idx_s%3]])
            for x in (uc + sd*.94, uc + sd*2.49):
                dl.box((x, v_wall + .045, 2.), (.062, .14, 3.7), mats["steel_dark"])
            dl.box((uc + sd*.14, v_wall-.026, 1.46), (.04, .14, .73), mats["alloy"])
            dl.box((uc + sd * (w * 0.5 - 0.18), v_wall + 0.35, 2.65), (0.34, 0.85, 5.0), mats["granite"])
            dl.box((uc + sd * (w-.55) * .25, v_wall + 0.06, 1.95), ((w-.55)*.5, 0.05, 3.55), mats["shop_glass"])

    # 2F continuous glass showroom ribbon (`Z = 5.25..9.85m`) with dark mullions & bright lit displays
    dl.box((-3.4, v_wall + 0.08, 7.55), (46.4, 0.06, 4.45), mats["shop_glass"])
    dl.box((-3.4, v_wall + 2.65, 7.55), (45.6, 0.25, 4.40), mats["deep_glass"])
    dl.box((-3.4, v_wall + 1.35, 5.30), (45.8, 2.50, 0.22), mats["concrete"])
    dl.box((-3.4, v_wall + 1.25, 9.58), (44.0, 1.40, 0.08), mats["shop_glow"])
    for k in range(14):
        uk = -25.7 + k * 3.42
        dl.box((uk, v_wall + 0.02, 7.55), (0.11, 0.32, 4.52), mats["alloy"])
        if k % 2 == 0 and uk + 1.7 < 19.0:
            dl.box((uk + 1.7, v_wall + 2.25, 7.45), (2.7, 0.18, 3.15), mats["poster_warm" if k % 4 else "shop_glow"])

    # Bold orange-red architectural soffit return & west frame (`u in [-27.0, -7.5]`, `ZGC_03_facade` left!)
    dl.box((-17.2, v_wall - 0.75, 10.18), (19.6, 2.05, 0.92), mats["ec_orange"])
    dl.box((-26.5, v_wall - 0.68, 18.7), (1.15, 2.10, 17.8), mats["ec_orange"])
    dl.box((-17.2, v_wall - 0.42, 18.8), (18.8, 1.25, 16.9), mats["beige_stone"])
    # Framed red-heart poster on far-left wall (`ZGC_03_facade` left!)
    dl.box((-14.2, v_wall - 1.12, 14.4), (7.6, 0.18, 4.1), mats["white_stone"])
    dl.box((-14.2, v_wall - 1.24, 14.4), (6.9, 0.06, 3.5), mats["poster_warm"])
    dl.cylinder((-13.9, v_wall - 1.26, 14.4), (-13.9, v_wall - 1.30, 14.4), 1.05, mats["ec_orange"], 14)

    # Recessed structural ladder slot (`u in [-7.6, -3.5], Z = 10.6..27.1m`, `19%` X in `ZGC_03_facade`!)
    dl.box((-5.55, v_wall + 0.15, 18.8), (4.1, 1.35, 16.5), mats["soffit_dark"])
    for f in range(5):
        zf = 11.8 + f * 3.35
        dl.box((-5.55, v_wall - 0.55, zf), (4.0, 1.15, 0.36), mats["concrete"])

    # Signature canted warm cream-beige terracotta stone wall (`u in [-3.5, +11.6], Z = 10.4..27.2m`)
    u_a, u_b = -3.5, 11.6
    cols, rows = 10, 9
    du = (u_b - u_a) / cols
    for r in range(rows):
        za = 10.4 + r * 1.86
        zb = za + 1.80
        va = (v_wall - 0.35) - (r / rows) * 0.72
        vb = (v_wall - 0.35) - ((r + 1) / rows) * 0.72
        for c in range(cols):
            ua = u_a + c * du + 0.03
            ub = ua + du - 0.06
            tone = mats["beige_stone"] if (r + c * 2) % 5 else mats["beige_warm"]
            dl.quad((ua, va, za), (ub, va, za), (ub, vb, zb), (ua, vb, zb), tone)
    dl.box((4.05, v_wall - 0.65, 27.25), (15.5, 1.65, 0.42), mats["beige_stone"])

    # Central dark monochrome LED poster screen (`u = +4.0, Z = 12.2..16.2m`, `ZGC_03_facade`!)
    dl.box((4.0, v_wall - 0.55, 14.20), (8.4, 0.58, 3.85), mats["iron"])
    dl.box((4.0, v_wall - 0.88, 14.20), (7.8, 0.06, 3.40), mats["screen_dark"])
    for k in range(4):
        dl.box((1.6 + k * 1.6, v_wall - 0.92, 14.20), (1.05, 0.04, 2.70), mats["poster_tint"])

    # Tilted red-orange & silver 3D diamond emblem (`u = +4.0, Z = 20.3..23.7m`) + "ECMall 欧美汇"
    vd = v_wall - 0.96
    pts_d = ((3.8, vd - 0.06, 23.7), (5.5, vd, 22.0), (4.2, vd + 0.06, 20.3), (2.4, vd, 22.1))
    for i in range(4):
        dl.beam(pts_d[i], pts_d[(i + 1) % 4], 0.32, 0.36, mats["ec_orange"] if i < 2 else mats["alloy"])
        dl.box(pts_d[i], (0.22, 0.42, 0.22), mats["iron"])
    dl.text_3d("ECMall 欧美汇", (4.0, vd + 0.08, 18.75), 1.18, mats["iron"],
               local_yaw=0.0, max_width=11.6, bold=True, depth=0.16)

    # Four inset storeys behind a pale stone column. The projecting fins
    # extend through the stone outline and return around the corner.
    for f in range(4):
        z = 10.32 + 4.2*f
        dl.box((15.9, v_wall-.27, z+2.1), (8.55, .30, 4.16), mats["facade_dark"])
        dl.box((17.0, v_wall-.9, z+2.1), (1.48, 1.60, 4.21), mats["beige_stone"])
        for k in range(6):
            x = 11.72 + k*1.66
            dl.box((x, v_wall-.47, z+2.1), (.073, .18, 4.08), mats["steel_dark"])
            if k < 5:
                dl.box((x+.75, v_wall-.45, z+1.23), (1.50, .13, .084), mats["alloy"])
            if k < 5 and (k+2*f)%3:
                dl.box((x+.80, v_wall-.44, z+.69), (1.52, .044, .96), mats["tower_glass_b"])
        for j in range(5):
            y = v_wall+1.05+j*2.45
            dl.box((20.27, y, z+2.1), (.12, 2.46, 4.2), mats["facade_dark"])
            dl.box((20.35, y-1.15, z+2.1), (.12, .08, 4.15), mats["steel_dark"])
            dl.box((20.38, y, z+1.2), (.12, 2.45, .10), mats["alloy"])
        if f == 3:
            dl.box((14.4, v_wall-1.06, z+3.34), (5.97, 1.12, 1.58), mats["beige_stone"])
        dl.box((15.75, v_wall-1.24, z), (11.7, 2.69, .25), mats["concrete"])
        dl.box((15.75, v_wall-2.61, z), (11.75, .10, .22), mats["beige_stone"])
        dl.box((20.88, v_wall+6.1, z), (1.54, 12., .25), mats["concrete"])
        if f:
            for x, w in ((-1.8, 3.55), (9.64, 4.3)):
                dl.box((x, v_wall-.96, z), (w, 1.39, .23), mats["beige_stone"])
    dl.box((15.9, v_wall-.36, 27.21), (8.6, 1.26, .52), mats["beige_stone"])

    # Return the glazed corner into the east elevation, facing the open court.
    for j in range(6):
        y = v_wall + 1.5 + j*3.0
        dl.box((20.28, y, 5.11), (.12, 2.98, 9.9), mats["facade_dark"])
        dl.box((20.39, y-1.48, 5.11), (.18, .10, 9.9), mats["steel_dark"])
        for z in (3.92, 5.20, 8.94):
            dl.box((20.39, y, z), (.18, 3., .12), mats["steel_dark"])
    # Separate the tall pale entrance wing from the recessed orange soffit.
    dl.box((-47.6, 37., 13.5), (40.4, 25., 26.7), mats["beige_warm"])
    for j in range(5):
        x = -38.7 + j*2.2
        dl.box((x, 24.34, 11.8), (2.12, .26, 23.3), mats["tower_glass_b"])
        dl.box((x-1.08, 24.07, 11.8), (.15, .66, 23.3), mats["white_stone"])
    for j in range(6):
        dl.box((-34.3, 24.02, 4.2+j*3.85), (11., .8, .24), mats["white_stone"])


def _garden_edge(dl, mats):
    """Estimated winter planting along the sides of the open court.

    The stone posts remain porous. Leave the walk from the street to
    the east return clear of display furniture and retain both views.
    """
    rng = Random(7194)
    for i in range(13):
        x = 10.85 + 1.38*i
        dl.box((x, 23.14, .152), (.036, 18.8, .004), mats["paving_joint"])
    for j in range(15):
        y = 13.81+1.27*j
        dl.box((19.12, y, .1525), (16.6, .036 if j%4 else .17, .004), mats["paving_joint"])

    # A narrow seat wall and staggered planting close the plaza at the
    # back rather than blocking the foreground kerb with one long hedge.
    for x, y, length, h in ((22.2, 24.65, 5.6, .63), (24.3, 27.05, 4.8, 1.04),
                             (17.1, 34.8, 9.7, .81), (26.8, 38.6, 13.3, 1.1),
                             (38.2, 34.05, 9.3, .79), (47.5, 32.6, 8.7, 1.24)):
        dl.box((x+length*.5, y, .37), (length, 1.72, .44), mats["granite"])
        dl.box((x+length*.5, y, .60), (length+.08, 1.77, .08), mats["beige_stone"])
        dl.box((x+length*.5, y+.23, .63+.33*h), (length-.16, .88, .66*h), mats["dark_leaf"])
        hedge_fringe(dl.child((x+.12, y+.23, .64)), rng, mats["twig"],
                     (mats["dark_leaf"], mats["sage_leaf"]), length-.24, .97, h*.8)
        hedge_fringe(dl.child((x+.12, y-.51, .64)), rng, mats["twig"],
                     (mats["rust_leaf"], mats["dark_leaf"]), length-.24, .39, .23)
    for x, y, sc in ((22.50, 31.5, 1.31), (28.9, 34.7, .98), (29.9, 43., 1.51),
                     (35.7, 40.7, 1.17), (43.4, 38., 1.32), (48.2, 48., 1.56),
                     (52.5, 36.8, 1.08), (55., 29.5, 1.23), (62.7, 24.9, 1.11),
                     (69.7, 21.6, 1.36), (86., 19.8, 1.03)):
        winter_street_tree(dl.child((x, y, .15), rng.random()*tau), rng,
                           mats["bark"], mats["twig"], sc, fine_branches=(x<46.))
    for x, y, h in ((24.2, 42., 6.0), (26.9, 40.8, 4.7), (31.8, 36.2, 5.4),
                    (43.2, 33.8, 3.9), (45.8, 29.7, 5.8), (51.2, 30.3, 4.2)):
        evergreen_cypress(dl.child((x, y, .15)), rng, mats["bark"],
                          (mats["dark_leaf"], mats["sage_leaf"]), h, 1.47)


def _mall_east(dl, mats, rng):
    _garden_edge(dl, mats)
    # Open Winter Park Courtyard & Low 1F White Service Pavilion east of Link Plaza (`u in [+24, +52]`)
    dl.box((36.5, 25.0, 1.85), (12.4, 5.6, 3.40), mats["white_stone"])
    dl.box((36.5, 25.0, 3.68), (13.2, 6.2, 0.24), mats["granite"])
    for i in range(3):
        dl.box((30.27, 23.25+1.78*i, 1.85), (.11, 1.59, 2.10), mats["facade_dark"])
    for w_i in range(4):
        dl.box((32.0 + w_i * 3.0, 22.16, 1.85), (2.1, 0.10, 1.85), mats["facade_dark"])
    for pt_u, pt_v, sc_p in ((23.5, 22.5, 0.92), (29.5, 28.0, 0.88), (43.0, 27.5, 0.95), (51.5, 22.5, 0.90)):
        winter_street_tree(dl.child((pt_u, pt_v, 0.15), rng.random() * tau),
                           rng, mats["bark"], mats["twig"], scale=sc_p, fine_branches=True)

    # Long 4-section stepped cream-yellow & brown residential slab (`ZGC_03_axis` left skyline!)
    _stepped_residential_slab(dl, mats)


def _south_canyon_wall(dl, mats):
    """Metropolis Tower, HEYTEA podium & foreground dark granite annex (`ZGC_03_axis` right!)."""
    # Stepped granite podium terrace along south sidewalk (`u in [-26, +59], v in [-16.5, -13.6]`)
    for step_i in range(3):
        dl.box((16.5, -14.1 - step_i * 0.45, 0.22 + step_i * 0.13),
               (85.0, 2.6 - step_i * 0.7, 0.14), mats["granite"])

    # Vertical white/colorful promotional pole banners along south terrace (`ZGC_03_axis` right!)
    banner_cols = (mats["white_emit"], mats["teal_banner"], mats["blue_sign"], mats["ec_orange"])
    for k in range(6):
        bu = 7.2 + k * 7.2
        dl.cylinder((bu, -13.3, 0.15), (bu, -13.3, 4.55), 0.045, mats["alloy"], 8)
        dl.box((bu + 0.34, -13.3, 2.95), (0.64, 0.04, 2.80), banner_cols[k % 4])

    # Foreground-Right Dark-Grey Granite Commercial Annex (`u in [-22.0, +14.6], Z = 0.60..12.6m`)
    # Recess 1F backing core to `v <= -19.4` so clear 1F glass & `storefront_display` transmit!
    dl.box((-3.7, -29.6, 6.6), (36.6, 20.4, 12.4), mats["granite"])
    dl.box((-3.7, -28.0, 9.2), (36.6, 23.6, 7.2), mats["granite"])
    dl.box((-3.7, -16.12, 12.65), (37.0, 0.82, 0.44), mats["alloy"])
    for k in range(5):
        uk = -18.5 + k * 7.4
        dl.box((uk - 3.65, -16.35, 2.85), (0.65, 0.65, 4.6), mats["granite"])
        dl.box((uk, -16.25, 2.65), (5.8, 0.06, 4.1), mats["shop_glass"])
        dl.box((uk, -17.65, 4.35), (5.2, 1.40, 0.08), mats["shop_glow"])
        storefront_display(
            dl.child((uk, -16.55, 0.55), pi),
            4.8,
            k + 10,
            mats["iron"],
            mats["shop_glow"],
            mats["white_stone"],
            (mats["ec_orange"], mats["blue_sign"], mats["teal_banner"]),
        )
        dl.box((uk, -16.18, 8.85), (6.0, 0.20, 6.2), mats["facade_dark"])
    # Rooftop red channel signage on foreground annex (`ZGC_03_axis` upper-right!)
    dl.box((11.4, -16.30, 13.65), (6.2, 0.32, 1.75), mats["iron"])
    dl.text_3d("金隅商业", (11.4, -16.12, 13.68), 1.08, mats["red_emit"],
               local_yaw=pi, max_width=5.6, bold=True, depth=0.12)

    # Midground-Right Podium (`u in [+15.0, +60.0], v in [-45.5, -16.3]`): HEYTEA 1F + 2F-3F lightboxes
    # Recess 1F backing core to `v <= -19.6` so clear `HEYTEA 喜茶` glass & displays transmit!
    dl.box((37.5, -32.5, 6.85), (45.0, 26.0, 13.1), mats["iron"])
    dl.box((37.5, -30.9, 9.30), (45.0, 29.2, 8.2), mats["iron"])
    for b_i in range(5):
        ub = 19.5 + b_i * 8.8
        dl.box((ub, -16.35, 4.72), (8.55, 0.55, 0.92), mats["white_stone"])
        dl.box((ub - 4.25, -16.35, 2.85), (0.48, 0.62, 4.55), mats["white_stone"])
        dl.box((ub, -16.46, 2.45), (7.9, 0.06, 3.72), mats["shop_glass"])
        dl.box((ub, -17.85, 4.18), (7.2, 1.50, 0.08), mats["shop_glow"])
        storefront_display(
            dl.child((ub, -16.80, 0.55), pi),
            6.2,
            b_i + 20,
            mats["iron"],
            mats["shop_glow"],
            mats["white_stone"],
            (mats["ec_orange"], mats["white_stone"], mats["teal_banner"]),
        )
        title = ("HEYTEA 喜茶", "精品咖啡", "数码旗舰", "轻食料理", "智能出行")[b_i]
        dl.text_3d(title, (ub, -16.06, 4.68), 0.44, mats["iron"],
                   local_yaw=pi, max_width=6.6, bold=True, depth=0.035)
    dl.box((59.4, -16.35, 2.85), (0.52, 0.62, 4.55), mats["white_stone"])

    # 2F-3F recessed dark mullions with tall illuminated fashion lightbox posters (`Z = 5.35..12.9m`)
    for b_i in range(8):
        ub = 17.8 + b_i * 5.6
        dl.box((ub, -16.45, 9.15), (5.1, 0.35, 7.10), mats["facade_dark"])
        dl.box((ub - 2.70, -16.28, 9.15), (0.34, 0.55, 7.35), mats["white_stone"])
        if b_i % 2 == 0:
            dl.box((ub, -16.24, 9.15), (4.4, 0.08, 6.20),
                   mats["poster_warm" if b_i % 4 == 0 else "poster_tint"])
    dl.box((37.5, -16.18, 13.15), (45.4, 0.72, 0.42), mats["white_stone"])

    # High-rise light-grey stone & narrow-window vertical-grid Office Tower (`Z = 13.4..58.2m`, 12 floors)
    tower_h = 44.8
    dl.box((37.5, -30.8, 13.4 + tower_h * 0.5), (44.2, 28.4, tower_h), mats["white_stone"])
    for col in range(14):
        uc = 16.9 + col * 3.16
        dl.box((uc - 1.58, -16.44, 13.4 + tower_h * 0.5), (0.44, 0.32, tower_h), mats["white_stone"])
        for fl in range(12):
            zf = 15.1 + fl * 3.65
            glass_m = mats["tower_glass_a"] if (col + fl) % 3 else mats["tower_glass_b"]
            dl.box((uc, -16.32, zf), (2.46, 0.10, 2.82), glass_m)
            dl.box((uc, -16.40, zf - 1.54), (2.72, 0.22, 0.28), mats["alloy"])
    for row_v in range(7):
        vc = -18.6 - row_v * 3.7
        for fl in range(12):
            zf = 15.1 + fl * 3.65
            dl.box((15.38, vc, zf), (0.12, 2.60, 2.82), mats["tower_glass_a"])
            dl.box((15.34, vc, zf - 1.54), (0.20, 2.75, 0.26), mats["alloy"])
    dl.box((37.5, -30.8, 58.45), (44.8, 29.0, 0.55), mats["alloy"])


def build_danleng(ir, root):
    """Build the independent 172m Danleng Street commercial canyon around (-129.8, -493.0)."""
    tp = traffic_palette(ir, "ZGC_DLT_")

    def mat(name, color, kind="plain", rough=.62, metal=0., emit=0.):
        return ir.mat("ZGC_DL_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "asphalt": mat("Asphalt", "#43464b", "asphalt", .84),
        "asphalt_wear": mat("Wear", "#4c5057", "asphalt", .76),
        "crack": mat("Crack", "#272a2f", "plain", .85),
        "curb": mat("Curb", "#8d8d88", "plain", .77),
        "paver": mat("Paver", "#9a9791", "plain", .74),
        "curb_gold": mat("CurbGold", "#ba883b"),
        "paving_joint": mat("PavingJoint", "#65635f", rough=.82),
        "rust_leaf": mat("RustLeaf", "#86422b", "leaf", .78),
        "tactile": mat("Tactile", "#c59a32", "plain", .68),
        "white_line": mat("WhiteLine", "#dedad0", "plain", .62),
        "faded_arrow": mat("FadedArrow", "#cfcbc0", "plain", .66),
        "yellow_line": mat("AmberLine", "#d99b38", "plain", .60),
        "slate_pot": mat("SlatePot", "#3b3f45", "metal", .48, .22),
        "pale_pot": mat("PalePot", "#b8bab6", "plain", .66),
        "wrap_green": mat("WrapGreen", "#213c30", "plain", .82),
        "wrap_fold": mat("WrapFold", "#294739", "plain", .78),
        "dark_leaf": mat("DarkLeaf", "#2d442b", "leaf", .74),
        "sage_leaf": mat("SageLeaf", "#667f54", "leaf", .72),
        "red_flower": mat("RedFlower", "#c4242b", "leaf", .62),
        "crimson_flower": mat("CrimsonFlower", "#981c22", "leaf", .66),
        "bark": mat("Bark", "#6a6156", "plain", .89),
        "twig": mat("Twig", "#82786c", "plain", .85),
        "granite": mat("Granite", "#555759", "plain", .72),
        "concrete": mat("Concrete", "#95948f", "plain", .76),
        "white_stone": mat("WhiteStone", "#c8c6c0", "plain", .64),
        "beige_stone": mat("BeigeStone", "#cbb99d", "plain", .66),
        "beige_warm": mat("BeigeWarm", "#bfa98b", "plain", .68),
        "shop_glow": mat("ShopGlow", "#ede0c5", "plain", .42, emit=.45),
        "red_emit": mat("RedEmit", "#c7282b", "paint", .34, emit=.25),
        "ec_orange": mat("ECOrange", "#c9492c", "paint", .38, .12),
        "pink_awning": mat("PinkAwning", "#c87b8c", "paint", .46, .05),
        "bronze_dark": mat("BronzeDark", "#4a382e", "metal", .38, .48),
        "steel_dark": mat("SteelDark", "#343940", "metal", .40, .50),
        "iron": mat("Iron", "#32363c", "metal", .44, .42),
        "alloy": mat("Alloy", "#a2a7aa", "metal", .34, .64),
        "cap": mat("Cap", "#c5c9cb", "metal", .28, .66),
        "soffit_dark": mat("SoffitDark", "#23262b", "plain", .78),
        "shop_glass": mat("ShopGlass", "#88a8b0", "glass", .10, .06),
        "deep_glass": mat("DeepGlass", "#222d34", "plain", .72),
        "facade_dark": mat("FacadeDark", "#3a4954", "facade_glass", .16, .35),
        "tower_glass_a": mat("TowerGlassA", "#526878", "facade_glass", .15, .38),
        "tower_glass_b": mat("TowerGlassB", "#465b6a", "facade_glass", .18, .34),
        "screen_dark": mat("ScreenDark", "#282c34", "plain", .44),
        "poster_tint": mat("PosterTint", "#7e8ea2", "plain", .42, emit=.18),
        "poster_warm": mat("PosterWarm", "#c4a390", "plain", .42, emit=.18),
        "gold": mat("Gold", "#e5be6b", "metal", .30, .55, emit=.15),
        "white_emit": mat("WhiteEmit", "#eceae2", "plain", .32, emit=.36),
        "blue_sign": mat("BlueSign", "#1f4f8c", "paint", .38, .12),
        "teal_banner": mat("TealBanner", "#267478", "paint", .44, .06),
        "taxi_green": mat("TaxiGreen", "#1f4e3c", "paint", .25, .28),
        "taxi_navy": mat("TaxiNavy", "#24324c", "paint", .25, .28),
        "res_cream": mat("ResCream", "#d8cca9", "plain", .70),
        "res_trim": mat("ResTrim", "#e4dcc2", "plain", .68),
        "res_brown": mat("ResBrown", "#7a5b47", "plain", .74),
        "box_yellow": mat("BoxYellow", "#dca424", "paint", .36, .10),
    }

    # Keep the registered eye fixed. All road fittings and both frontages
    # inherit this translation, putting the eye inside the eastbound lane.
    dl = root.child((-129.8, -493.0, 0.0), radians(3.98)).child((0., 2.70, 0.))
    rng = Random(303)

    # 178m Danleng Street asphalt deck (`u in [-110, +68], v in [-11.0, +11.0], Z_top = 0.0m`)
    dl.box((-21.0, 0.0, -0.08), (178.0, 22.0, 0.16), mats["asphalt"])
    worn_tracks(dl, -96.0, 64.0, (-5.4, -2.0, 2.0, 5.4), mats["asphalt_wear"], seed=311)
    crack_seals(
        dl,
        ((2.5, -3.4, 11.2, -2.6), (8.0, 1.4, 18.5, 2.3), (22.0, -1.5, 31.0, -2.1)),
        mats["crack"],
        seed=312,
    )
    for mu, mv in ((7.8, -3.6), (24.5, 3.4), (-3.8, -1.8)):
        iron_cover(dl, mu, mv, mats["alloy"], mats["iron"])

    # Raised sidewalks & urban plot pads on North and South sides (`Z_top = +0.15m`, `x_local <= -12.5m`)
    dl.box((3.5, 41.5, 0.0), (227.0, 61.0, 0.30), mats["paver"])
    dl.box((-21.0, -35.5, 0.0), (178.0, 49.0, 0.30), mats["paver"])
    for sv in (-1, 1):
        dl.box((-21.0, sv * 11.12, 0.08), (178.0, 0.24, 0.16), mats["curb"])
        dl.box((-21.0, sv * 12.85, 0.153), (172.0, 0.38, 0.006), mats["tactile"])

    # Cover the narrow residual seam between the road-aligned north
    # apron and the grid-aligned back plots, below both paving levels.
    root.box((-112., -408., .007), (110., 38., .122), mats["concrete"])
    # Center double-yellow lines + narrow raised median curb strip (`ZGC_03_axis` center!)
    dl.box((-21.0, 0.0, 0.012), (170.0, 0.18, 0.024), mats["curb"])
    for sv in (-0.19, 0.19):
        dl.box((-21.0, sv, 0.0035), (172.0, 0.12, 0.0035), mats["yellow_line"])
    for sv in (-7.12, 7.12, -10.85, 10.85):
        dl.box((-21.0, sv, 0.0035), (172.0, 0.12, 0.0035), mats["white_line"])

    # Dashed white motor lane dividers (`v = +-3.72`)
    for sv in (-3.72, 3.72):
        for k in range(21):
            dl.box((-102.0 + k * 8.4, sv, 0.0035), (3.8, 0.14, 0.0035), mats["white_line"])

    # White diamond pavement deceleration warning symbols (`ZGC_03_axis` & `ZGC_03_facade`!)
    for u_d in (5.5, 14.5):
        for lv in (2.05, 5.35):
            pts = ((u_d - 1.45, lv, 0.004), (u_d, lv - 0.58, 0.004),
                   (u_d + 1.45, lv, 0.004), (u_d, lv + 0.58, 0.004))
            for i in range(4):
                dl.beam(pts[i], pts[(i + 1) % 4], 0.13, 0.004, mats["faded_arrow"])

    # Crosswalk stripes at east & west ends of the canyon
    for u_cw in (-68.0, 56.0):
        for k in range(11):
            dl.box((u_cw, -9.5 + k * 1.9, 0.004), (3.6, 0.55, 0.0035), mats["white_line"])

    # Signature North & South planter divider strips (`v = +-7.55`)
    # Finish at the lamp by the plaza and leave the stone bollards accessible.
    for k, (start, end) in enumerate(((-66., -22.4), (-21.65, 11.), (21.6, 43.1), (43.9, 53.))):
        _planter_strip(dl, start, end, +1.0, mats, seed=81+k)
    dl.box((16.5, 11.00, .084), (10.7, .032, .135), mats["curb_gold"])
    _planter_strip(dl, -66.0, 53.0, -1.0, mats, seed=82)

    # Signature Foreground-Left Curved Galvanized Streetlight (`u = +11.4, v = +7.55`, `ZGC_03_axis`!)
    for lu in (-22.0, 11.4, 43.5):
        dl.box((lu, 7.55, .075), (.58, .72, .15), mats["concrete"])
        _curved_streetlight(dl, lu, 7.55, -1.0, mats["alloy"], mats["iron"], mats["white_emit"])
    for lu in (-6.0, 27.5):
        _curved_streetlight(dl, lu, -11.35, 1.0, mats["alloy"], mats["iron"], mats["white_emit"])

    # Fine-branched bare winter deciduous street trees (`winter_street_tree`) along both curbs
    for k in range(15):
        ut = -66.0 + k * 9.2
        for sv in (-1, 1):
            if sv > 0 and 10.0 < ut < 22.0:
                continue
            vt = sv * 12.25
            dl.box((ut, vt, 0.158), (1.18, 1.18, 0.02), mats["granite"])
            sc_t = rng.uniform(0.84, 0.98)
            winter_street_tree(dl.child((ut, vt, 0.15), rng.random() * tau),
                               rng, mats["bark"], mats["twig"], scale=sc_t, fine_branches=(ut > -24.0))

    # Blue municipal directional road sign "中关村大街" on south curb looking East (`ZGC_03_axis`!)
    dl.cylinder((47.5, -11.4, 0.15), (47.5, -11.4, 4.85), 0.09, mats["alloy"], 10)
    dl.cylinder((47.5, -13.1, 0.15), (47.5, -13.1, 4.85), 0.09, mats["alloy"], 10)
    dl.box((47.5, -12.25, 4.15), (0.10, 2.85, 1.55), mats["blue_sign"])
    dl.box((47.44, -12.25, 4.15), (0.02, 2.73, 1.43), mats["white_emit"])
    dl.box((47.42, -12.25, 4.15), (0.02, 2.63, 1.33), mats["blue_sign"])
    dl.text_3d("中关村大街", (47.40, -12.25, 4.38), 0.36, mats["white_emit"],
               local_yaw=-pi * 0.5, max_width=2.3, bold=True, depth=0.025)
    dl.box((47.39, -12.25, 3.76), (0.018, 1.55, 0.08), mats["white_emit"])
    dl.box((47.39, -12.25, 3.82), (0.018, 0.10, 0.34), mats["white_emit"])

    # Dense rows of realistic parked shared bicycles on North curb (`ZGC_03_facade`) & delivery e-bikes on South curb
    bike_paints = (tp["blue"], tp["sun"], mats["teal_banner"], tp["silver_warm"])
    for k in range(52):
        bu = -14.0 + k * 0.92
        if 10.25 < bu < 22.1 or abs((bu + 66.0)/9.2 - round((bu + 66.0)/9.2)) < .071:
            continue
        shared_cycle(dl.child((bu, 11.98, 0.15), pi * 0.5 + rng.uniform(-0.07, 0.07)),
                     tp, bike_paints[k % 4], electric=False)
    eb_paints = (tp["charcoal_car"], tp["blue"], tp["maroon"], tp["pearl"], tp["slate"])
    for k in range(32):
        su = 1.5 + k * 1.42
        if abs((su + 66.0)/9.2 - round((su + 66.0)/9.2)) < .074 or abs(su - 27.5) < .68:
            continue
        eb_s = dl.child((su, -12.0, 0.15), -pi * 0.5 + rng.uniform(-0.09, 0.09))
        shared_cycle(eb_s, tp, eb_paints[k % 5], electric=True)
        if k % 3 != 1:
            eb_s.box((-0.56, 0.0, 0.84), (0.34, 0.36, 0.28), mats["box_yellow"] if k % 2 == 0 else mats["blue_sign"])

    # Grounded winter pedestrians & yellow-jacket delivery courier (`shared_pedestrian`)
    for idx_p, (pu, pv, pyaw, ck, tk) in enumerate((
        (9.2, -10.42, 0.2, "sun", "ink"),
        (13.8, -14.6, pi - 0.2, "ink", "denim"),
        (14.9, -14.4, pi - 0.1, "charcoal_car", "ink"),
        (24.5, -15.2, 0.1, "slate", "denim"),
        (32.0, -14.9, pi, "clay", "ink"),
        (-3.5, 13.0, 0.15, "ink", "ink"),
        (6.4, 12.9, pi - 0.1, "maroon", "ink"),
        (19.5, 12.94, 0.05, "sand", "denim"),
        (17.8, 18.35, 1.71, "ink", "denim"),
        (18.85, 18.92, 1.82, "clay", "ink"),
        (16.38, 26.30, -1.11, "slate", "ink"),
    )):
        pz = .55 if pv < -14.2 else (0.0 if pv < 0 else .15)
        shared_pedestrian(dl.child((pu, pv, pz), pyaw), tp, tp[ck], tp[tk], index=idx_p + 1, winter=True)

    # Estimated oncoming taxi positions shared by `Ref_ZGC_03_axis` & `Ref_ZGC_03_facade`!
    _taxi(dl, 5.75, 2.12, pi, tp, mats["taxi_navy"], mats["white_emit"])
    _taxi(dl, 3.35, 5.18, pi, tp, mats["taxi_green"], mats["white_emit"])
    shared_car(dl.child((-5.85, 2.08, 0.), pi), tp, tp["slate"], tall=True)
    _covered_tricycle(dl.child((14.2, -5.45, 0.0), 0.0), tp, mats["crimson_flower"], mats["shop_glass"])

    # Eastbound white sedan ahead (`ZGC_03_axis` center!) & distant oncoming dark sedan
    shared_car(dl.child((34.0, -4.66, 0.0), .025), tp, tp["pearl"], tall=True)
    shared_car(dl.child((51.0, 2.05, 0.0), pi), tp, tp["charcoal_car"])

    # Distant low traffic breaks up the long unoccupied junction approach.
    for u, v, yaw, paint in ((41., 5.15, pi, "silver_warm"), (61., -2., 0., "slate"),
                             (84., 2.1, pi, "pearl"), (91., -2.1, 0., "charcoal_car")):
        shared_car(dl.child((u, v, 0.), yaw), tp, tp[paint], tall=u in (41.,91.))

    # Receding light standards and verge trees frame the T-junction.
    for x, y in ((73., 13.0), (85., 15.3), (103., 13.6), (110., 16.6)):
        winter_street_tree(dl.child((x, y, .15)), Random(round(x*47)),
                           mats["bark"], mats["twig"], scale=.85)
    _curved_streetlight(dl, 88., 12.05, -1., mats["alloy"], mats["iron"], mats["white_emit"])

    # North & South Commercial Canyon Architecture
    _link_plaza_north(dl, mats, rng)
    _south_canyon_wall(dl, mats)
