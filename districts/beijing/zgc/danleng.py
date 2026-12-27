"""Independent Danleng Street commercial canyon (ZGC_03_axis & ZGC_03_facade).

Georeferenced at ENU (-12608.6, 7433.6), i.e. local (-129.8, -493.0, 0.0) relative
to the Zhongguancun bridge origin (-12478.8, 7926.6, 0.0), rotated +3.98 deg CCW
from East to match heading 86.02 deg. Kept physically separate from Zhongguancun Ave
frontages (x_local in [-240, -63.7], y_local in [-561, -426]) with zero facade gluing.
"""
from math import cos, pi, radians, sin, tau
from random import Random


def _winter_tree(scope, rng, bark, twig):
    """Deciduous winter sophora/ash street tree matching Feb 2019 Danleng St photos."""
    h_trunk = rng.uniform(2.6, 3.3)
    lean_x = rng.uniform(-0.14, 0.14)
    lean_y = rng.uniform(-0.14, 0.14)
    scope.cylinder((0, 0, 0.15), (lean_x * 0.4, lean_y * 0.4, 1.35), 0.16, bark, 8, r2=0.13)
    crotch = (lean_x, lean_y, h_trunk)
    scope.cylinder((lean_x * 0.4, lean_y * 0.4, 1.35), crotch, 0.13, bark, 8, r2=0.105)
    n_limbs = 5
    base_a = rng.random() * tau
    for i in range(n_limbs):
        a = base_a + i * tau / n_limbs + rng.uniform(-0.22, 0.22)
        r1 = rng.uniform(1.15, 1.75)
        z1 = h_trunk + rng.uniform(1.55, 2.35)
        p1 = (crotch[0] + r1 * cos(a), crotch[1] + r1 * sin(a), z1)
        scope.cylinder(crotch, p1, 0.072, bark, 6, r2=0.042)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.35, 0.78)
            r2 = rng.uniform(0.85, 1.45)
            p2 = (p1[0] + r2 * cos(b), p1[1] + r2 * sin(b), z1 + rng.uniform(0.95, 1.65))
            scope.cylinder(p1, p2, 0.038, twig, 5, r2=0.016)
            c_ang = b + rng.uniform(-0.4, 0.4)
            p3 = (p2[0] + 0.65 * cos(c_ang), p2[1] + 0.65 * sin(c_ang), p2[2] + 0.72)
            scope.cylinder(p2, p3, 0.016, twig, 4, r2=0.007)


def _planter_strip(dl, u0, u1, v_sign, mats, seed):
    """Signature Danleng St bike-lane divider planters: dark-green shrub wraps & red flower troughs."""
    rng = Random(seed)
    v = v_sign * 7.55
    face_v = v - v_sign * 0.385
    u = u0
    idx = 0
    while u + 3.4 < u1:
        kind = idx % 3
        if kind == 0:
            # Dark-green winter canvas-wrapped hedge box (2.55m) on embossed charcoal plinth
            dl.box((u + 1.28, v, 0.14), (2.52, 0.76, 0.28), mats["slate_pot"])
            for m_k in (-0.75, 0.0, 0.75):
                dl.box((u + 1.28 + m_k, face_v, 0.14), (0.16, 0.015, 0.12), mats["pale_pot"])
            dl.box((u + 1.28, v, 0.59), (2.46, 0.72, 0.62), mats["wrap_green"])
            dl.box((u + 1.28, v, 0.91), (2.50, 0.75, 0.035), mats["iron"])
            u += 2.72
        elif kind == 1:
            # Pale grey cube planter with winter foliage (0.92m)
            dl.box((u + 0.46, v, 0.30), (0.88, 0.70, 0.60), mats["pale_pot"])
            for k in range(5):
                du = (k - 2) * 0.15
                dv = rng.uniform(-0.14, 0.14)
                dl.box((u + 0.46 + du, v + dv, 0.66), (0.24, 0.28, 0.18), mats["sage_leaf"])
            u += 1.06
        else:
            # Long charcoal planter trough filled with crimson-red winter flowers (3.10m)
            dl.box((u + 1.55, v, 0.25), (3.06, 0.74, 0.50), mats["slate_pot"])
            for m_k in (-0.95, 0.0, 0.95):
                dl.box((u + 1.55 + m_k, face_v, 0.24), (0.18, 0.015, 0.14), mats["pale_pot"])
            dl.box((u + 1.55, v, 0.51), (2.92, 0.62, 0.08), mats["dark_leaf"])
            for k in range(11):
                fu = u + 0.24 + k * 0.26 + rng.uniform(-0.04, 0.04)
                for sv in (-0.15, 0.14):
                    col = mats["red_flower"] if (k + idx) % 3 else mats["crimson_flower"]
                    dl.box((fu, v + sv + rng.uniform(-0.04, 0.04), 0.60 + rng.uniform(-0.02, 0.04)),
                           (0.24, 0.25, 0.15), col)
            u += 3.26
        idx += 1


def _sedan_greenhouse(scope, len_b, len_t, wid_b, wid_t, z0, z1, body_mat, glass_mat, inner_mat):
    """Tapered sedan cabin greenhouse with sloped windshield/backlight, pillars and dark interior."""
    hb, ht = len_b * 0.5, len_t * 0.5
    wb, wt = wid_b * 0.5, wid_t * 0.5
    # Recessed opaque dark cabin interior core
    ib, it, iwb, iwt = hb - 0.16, ht - 0.14, wb - 0.13, wt - 0.13
    iv = ((-ib, -iwb, z0), (ib, -iwb, z0), (ib, iwb, z0), (-ib, iwb, z0),
          (-it, -iwt, z1 - 0.05), (it, -iwt, z1 - 0.05), (it, iwt, z1 - 0.05), (-it, iwt, z1 - 0.05))
    scope.mesh(iv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)), inner_mat)
    # Sloped glass windshield, rear window & side window panes
    gv = ((-hb, -wb, z0), (hb, -wb, z0), (hb, wb, z0), (-hb, wb, z0),
          (-ht, -wt, z1), (ht, -wt, z1), (ht, wt, z1), (-ht, wt, z1))
    scope.mesh(gv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), glass_mat)
    # Roof panel & A/B/C pillars
    scope.box((-0.04, 0.0, z1 + 0.025), (len_t + 0.04, wid_t + 0.04, 0.055), body_mat)
    for sv in (-1, 1):
        scope.beam((hb, sv * wb, z0), (ht, sv * wt, z1), 0.075, 0.075, body_mat)
        scope.beam((-hb, sv * wb, z0), (-ht, sv * wt, z1), 0.085, 0.075, body_mat)
        scope.beam((-0.05, sv * (wb - 0.02), z0), (-0.05, sv * (wt - 0.01), z1), 0.08, 0.05, body_mat)


def _beijing_taxi(scope, mats, upper_mat):
    """Iconic Beijing dual-tone (dark green/navy top + golden yellow belt) Hyundai taxi."""
    # Lower golden-yellow body + dark underbody chassis + upper dark green/navy hood/trunk belt
    scope.box((0.0, 0.0, 0.22), (4.36, 1.66, 0.12), mats["iron"])
    scope.box((0.0, 0.0, 0.45), (4.52, 1.78, 0.44), mats["taxi_gold"])
    scope.box((0.0, 0.0, 0.73), (4.44, 1.74, 0.15), upper_mat)
    # Slightly raised sculpted hood & rear decklid in dark upper livery
    scope.box((1.48, 0.0, 0.81), (1.36, 1.56, 0.06), upper_mat)
    scope.box((-1.68, 0.0, 0.82), (0.96, 1.54, 0.07), upper_mat)
    # White side taxi door emblem decals
    for sv in (-0.896, 0.896):
        scope.box((0.12, sv, 0.52), (0.64, 0.014, 0.17), mats["white_line"])
    # Tapered sedan greenhouse with sloped windshield & pillars
    _sedan_greenhouse(scope, 2.48, 1.56, 1.58, 1.36, 0.80, 1.41,
                      upper_mat, mats["car_glass"], mats["soffit_dark"])
    # Side mirrors
    for sv in (-0.95, 0.95):
        scope.box((0.78, sv, 0.88), (0.16, 0.15, 0.10), upper_mat)
    # Iconic Beijing blue-and-white roof taxi dome light
    scope.box((-0.02, 0.0, 1.51), (0.28, 0.76, 0.12), mats["white_emit"])
    scope.box((-0.02, 0.0, 1.515), (0.30, 0.26, 0.13), mats["blue_sign"])
    # Bumpers, chrome grille slats, blue license plate, headlamps & tail lamps
    scope.box((2.26, 0.0, 0.35), (0.09, 1.68, 0.26), mats["taxi_gold"])
    scope.box((-2.26, 0.0, 0.41), (0.09, 1.68, 0.30), mats["taxi_gold"])
    scope.box((2.28, 0.0, 0.55), (0.05, 0.82, 0.20), mats["iron"])
    scope.box((2.30, 0.0, 0.59), (0.03, 0.76, 0.035), mats["alloy"])
    scope.box((2.30, 0.0, 0.34), (0.03, 0.44, 0.13), mats["blue_sign"])
    for sv in (-0.64, 0.64):
        scope.box((2.26, sv, 0.59), (0.08, 0.36, 0.14), mats["white_emit"])
        scope.box((-2.26, sv, 0.64), (0.08, 0.38, 0.16), mats["red_tail"])
    # Tires grounded cleanly at Z = 0.00m (center Z = 0.33, radius = 0.33)
    for ux in (-1.34, 1.36):
        for sv in (-0.86, 0.86):
            scope.cylinder((ux, sv - 0.10, 0.33), (ux, sv + 0.10, 0.33), 0.33, mats["tire"], 18)
            scope.cylinder((ux, sv - 0.11, 0.33), (ux, sv + 0.11, 0.33), 0.20, mats["alloy"], 14)


def _covered_tricycle(scope, mats):
    """Maroon covered 3-wheel electric scooter along south planter strip (ZGC_03_axis right!)."""
    scope.box((0.0, 0.0, 0.48), (2.25, 1.06, 0.44), mats["crimson_flower"])
    scope.box((-0.15, 0.0, 0.98), (1.58, 0.98, 0.58), mats["car_glass"])
    scope.box((-0.12, 0.0, 1.30), (1.72, 1.04, 0.08), mats["crimson_flower"])
    scope.box((-1.13, 0.0, 0.56), (0.04, 0.72, 0.14), mats["red_tail"])
    scope.cylinder((0.86, -0.05, 0.23), (0.86, 0.05, 0.23), 0.23, mats["tire"], 14)
    for sv in (-0.48, 0.48):
        scope.cylinder((-0.78, sv - 0.05, 0.23), (-0.78, sv + 0.05, 0.23), 0.23, mats["tire"], 14)


def _winter_pedestrian(scope, coat_mat, trouser_mat, hair_mat, skin_mat, shoe_mat):
    """Grounded winter pedestrian with shoes planted on datum Z=0.0 of local scope."""
    for sv in (-0.09, 0.09):
        scope.box((0.02, sv, 0.035), (0.24, 0.10, 0.07), shoe_mat)
        scope.cylinder((0.0, sv, 0.07), (0.0, sv, 0.82), 0.068, trouser_mat, 8)
    scope.box((0.0, 0.0, 1.12), (0.26, 0.42, 0.64), coat_mat)
    for sv in (-0.24, 0.24):
        scope.cylinder((0.0, sv, 1.36), (0.03, sv * 1.05, 0.86), 0.052, coat_mat, 7)
    scope.cylinder((0.0, 0.0, 1.45), (0.0, 0.0, 1.65), 0.095, skin_mat, 10)
    scope.cylinder((0.0, 0.0, 1.56), (0.0, 0.0, 1.68), 0.102, hair_mat, 10)


def _link_plaza_north(dl, mats):
    """Link Plaza Zhongguancun / ECMall (ZGC_03_facade): canted beige stone & 5 projecting fins.

    Positioned at u in [-6.0, +48.5] so the Danleng camera captures the full ECMall canted
    terracotta facade, diamond emblem, LED screen, 5 horizontal fins, and 1F storefronts
    on the left half of the canyon while remaining strictly inside x_local <= -63.7m.
    """
    # Landscaped winter green berm along north sidewalk (u in [-12, +52], v in [13.4, 17.4])
    dl.box((20.0, 15.4, 0.46), (64.0, 3.9, 0.62), mats["granite"])
    dl.box((20.0, 15.4, 0.84), (63.2, 3.5, 0.22), mats["dark_leaf"])
    for k in range(20):
        dl.box((-9.5 + k * 3.1, 14.05, 0.88), (2.35, 0.72, 0.36), mats["sage_leaf"])

    # Main mall podium backing hull (u in [-6.0, +48.5], v in [18.9, 48.5], Z = 0.15..27.4m)
    dl.box((21.25, 33.7, 13.75), (54.5, 29.6, 27.2), mats["iron"])

    # Ground floor (1F, Z = 0.15..5.15m) distinct branded storefronts facing south (-V, yaw=0.0)
    shops = (
        (-0.5, 10.2, "steel_dark", "时尚精品", "gold"),
        (10.0, 10.2, "bronze_dark", "GODIVA", "gold"),
        (19.8, 9.0, "iron", "TSL 谢瑞麟", "white_emit"),
        (29.4, 9.8, "pink_awning", "ETUDE", "white_emit"),
        (41.2, 13.0, "bronze_dark", "领展购物广场", "gold"),
    )
    for uc, w, fascia_key, title, txt_key in shops:
        dl.box((uc, 19.45, 2.65), (w - 0.35, 1.10, 4.95), mats["deep_glass"])
        dl.box((uc, 19.95, 2.25), (w - 1.5, 0.16, 3.25), mats["shop_glow"])
        dl.box((uc, 19.55, 0.85), (w * 0.45, 0.55, 1.10), mats["bronze_dark"])
        dl.box((uc, 18.78, 4.35), (w - 0.20, 0.55, 1.15), mats[fascia_key])
        # Flush-mounted on south fascia face (v = 18.78 - 0.275 = 18.505)
        dl.text_3d(title, (uc, 18.505, 4.32), 0.44, mats[txt_key],
                   local_yaw=0.0, max_width=w * 0.78, depth=0.035)
        for sd in (-1, 1):
            dl.box((uc + sd * (w * 0.5 - 0.18), 18.95, 2.65), (0.34, 0.85, 5.0), mats["granite"])
            dl.box((uc + sd * (w * 0.22), 18.86, 1.95), (w * 0.38, 0.08, 3.55), mats["shop_glass"])

    # 2F continuous glass showroom ribbon (Z = 5.25..9.85m) with dark mullions & warm lit interior slabs
    dl.box((21.25, 18.92, 7.55), (53.6, 0.36, 4.45), mats["shop_glass"])
    for k in range(15):
        uk = -4.8 + k * 3.72
        dl.box((uk, 18.76, 7.55), (0.11, 0.42, 4.52), mats["alloy"])
        if k % 2 == 0 and uk + 1.8 < 47.0:
            dl.box((uk + 1.8, 19.95, 7.45), (2.9, 0.20, 3.25), mats["shop_glow"])

    # Bold orange-red architectural soffit return & west frame (ZGC_03_facade left!)
    dl.box((3.6, 18.15, 10.18), (19.2, 2.05, 0.92), mats["ec_orange"])
    dl.box((-5.45, 18.22, 18.7), (1.15, 2.10, 17.8), mats["ec_orange"])
    dl.box((1.5, 18.38, 18.8), (12.6, 1.25, 16.9), mats["beige_stone"])

    # Recessed structural ladder slot (u in [+8.0, +12.2], Z = 10.6..27.1m)
    dl.box((10.1, 18.85, 18.8), (4.2, 1.35, 16.5), mats["soffit_dark"])
    for f in range(5):
        zf = 11.8 + f * 3.35
        dl.box((10.1, 18.15, zf), (4.1, 1.15, 0.36), mats["concrete"])

    # Signature canted warm cream-beige terracotta stone wall (u in [+12.2, +37.6], Z = 10.4..27.1m)
    # Tilts outward toward top (-0.75m in V) so full diamond emblem & top cornice sit inside Danleng frame
    u_a, u_b = 12.2, 37.6
    cols = 13
    rows = 9
    du = (u_b - u_a) / cols
    for r in range(rows):
        za = 10.4 + r * 1.85
        zb = za + 1.79
        va = 18.35 - (r / rows) * 0.75
        vb = 18.35 - ((r + 1) / rows) * 0.75
        for c in range(cols):
            ua = u_a + c * du + 0.03
            ub = ua + du - 0.06
            tone = mats["beige_stone"] if (r + c * 2) % 5 else mats["beige_warm"]
            dl.quad((ua, va, za), (ub, va, za), (ub, vb, zb), (ua, vb, zb), tone)
    dl.box((24.9, 18.08, 27.20), (25.8, 1.65, 0.42), mats["beige_stone"])

    # Central LED poster screen (Z = 12.4..16.3m) embedded flush into canted wall (v_wall ~ 18.15)
    dl.box((25.0, 18.15, 14.35), (9.2, 0.62, 3.90), mats["iron"])
    dl.box((25.0, 17.82, 14.35), (8.5, 0.06, 3.45), mats["screen_dark"])
    for k in range(5):
        dl.box((21.8 + k * 1.6, 17.78, 14.35), (1.15, 0.04, 2.75), mats["poster_tint"])

    # Tilted red-orange & silver 3D diamond emblem (Z = 20.3..23.7m, v_wall ~ 17.80) + "ECMall 欧美汇"
    pts_d = ((24.8, 17.72, 23.7), (26.5, 17.78, 22.0), (25.2, 17.84, 20.3), (23.4, 17.78, 22.1))
    for i in range(4):
        dl.beam(pts_d[i], pts_d[(i + 1) % 4], 0.32, 0.36, mats["ec_orange"] if i < 2 else mats["alloy"])
        dl.box(pts_d[i], (0.22, 0.42, 0.22), mats["iron"])
    dl.text_3d("ECMall 欧美汇", (25.0, 17.92, 18.75), 1.20, mats["iron"],
               local_yaw=0.0, max_width=12.2, depth=0.16)

    # Right wing (u in [+37.6, +48.5]): 5 stacked projecting horizontal fins over dark glass
    dl.box((43.05, 18.85, 18.8), (10.9, 0.65, 16.9), mats["facade_dark"])
    for m_i in range(5):
        dl.box((38.0 + m_i * 2.55, 18.45, 18.8), (0.13, 0.85, 16.9), mats["alloy"])
    for f in range(5):
        zf = 12.6 + f * 3.35
        dl.box((43.1, 17.62, zf), (11.4, 2.35, 0.30), mats["alloy"])
        dl.box((43.1, 16.48, zf), (11.4, 0.12, 0.20), mats["cap"])

    # East low pavilion & cream-yellow residential background block (u <= 61.5, ZGC_03_facade right!)
    dl.box((54.8, 21.5, 2.35), (10.4, 7.2, 4.4), mats["concrete"])
    dl.box((54.8, 21.5, 4.62), (11.0, 7.8, 0.24), mats["alloy"])
    for w_i in range(3):
        dl.box((51.6 + w_i * 3.2, 17.86, 2.35), (2.2, 0.10, 2.1), mats["facade_dark"])

    # 12-storey cream-yellow residential tower peeking past Link Plaza's east corner (u in [49.5, 61.5])
    dl.box((55.5, 39.0, 19.2), (12.0, 16.0, 38.0), mats["res_cream"])
    dl.box((55.5, 39.0, 38.4), (12.5, 16.5, 0.45), mats["res_brown"])
    dl.box((49.45, 39.0, 19.2), (0.18, 3.2, 38.0), mats["res_brown"])
    for fl in range(12):
        zfl = 2.4 + fl * 3.05
        for col in (-3.6, 0.0, 3.6):
            dl.box((55.5 + col, 30.94, zfl), (2.1, 0.14, 1.72), mats["facade_dark"])
        for rv in (-4.8, 0.0, 4.8):
            dl.box((49.44, 39.0 + rv, zfl), (0.14, 2.0, 1.72), mats["facade_dark"])
        dl.box((55.5, 30.96, zfl - 1.08), (11.6, 0.12, 0.20), mats["res_brown"])

    # Western background mall/office continuation (u in [-54, -6])
    dl.box((-30.0, 32.0, 13.5), (47.5, 25.0, 26.7), mats["beige_warm"])
    for k in range(8):
        dl.box((-50.0 + k * 5.8, 19.42, 14.5), (3.8, 0.18, 18.0), mats["facade_dark"])


def _south_canyon_wall(dl, mats):
    """Metropolis Tower, HEYTEA podium & foreground dark granite annex (ZGC_03_axis right!)."""
    # Stepped granite podium terrace along south sidewalk (u in [-26, +59], v in [-16.5, -13.6])
    for step_i in range(3):
        dl.box((16.5, -14.1 - step_i * 0.45, 0.22 + step_i * 0.13),
               (85.0, 2.6 - step_i * 0.7, 0.14), mats["granite"])

    # Colorful vertical promotional sidewalk banner totems along south curb (ZGC_03_axis right!)
    banner_cols = (mats["white_emit"], mats["teal_banner"], mats["blue_sign"], mats["ec_orange"])
    for k in range(6):
        bu = 7.5 + k * 7.2
        dl.cylinder((bu, -13.3, 0.15), (bu, -13.3, 4.45), 0.045, mats["alloy"], 8)
        dl.box((bu + 0.34, -13.3, 2.85), (0.62, 0.04, 2.75), banner_cols[k % 4])

    # Foreground-Right Dark-Grey Granite Commercial Annex (u in [-22.0, +14.6], Z = 0.60..12.6m)
    dl.box((-3.7, -28.0, 6.6), (36.6, 23.6, 12.4), mats["granite"])
    dl.box((-3.7, -16.12, 12.65), (37.0, 0.82, 0.44), mats["alloy"])
    for k in range(5):
        uk = -18.5 + k * 7.4
        dl.box((uk, -16.25, 2.85), (5.8, 0.24, 4.4), mats["shop_glass"])
        dl.box((uk, -17.35, 2.55), (5.2, 0.18, 3.6), mats["shop_glow"])
        dl.box((uk, -16.18, 8.85), (6.0, 0.20, 6.2), mats["facade_dark"])
    # Rooftop red channel signage on foreground annex (visible in top-right corner of Danleng.png!)
    dl.box((11.4, -16.30, 13.65), (6.2, 0.32, 1.75), mats["iron"])
    dl.text_3d("金隅商业", (11.4, -16.14, 13.68), 1.08, mats["red_emit"],
               local_yaw=pi, max_width=5.6, depth=0.12)

    # Midground-Right Podium (u in [+15.0, +60.0], v in [-45.5, -16.3]): HEYTEA 1F + 2F-3F lightboxes
    dl.box((37.5, -30.9, 6.85), (45.0, 29.2, 13.1), mats["iron"])
    # 1F sleek white stone storefront bays (HEYTEA & modern cafes, Z = 0.60..5.10m)
    for b_i in range(5):
        ub = 19.5 + b_i * 8.8
        dl.box((ub, -16.35, 4.72), (8.55, 0.55, 0.92), mats["white_stone"])
        dl.box((ub - 4.25, -16.35, 2.85), (0.48, 0.62, 4.55), mats["white_stone"])
        dl.box((ub, -16.72, 2.45), (7.9, 0.12, 3.72), mats["shop_glass"])
        dl.box((ub, -17.85, 2.35), (7.3, 0.20, 3.35), mats["shop_glow"])
        dl.box((ub, -17.30, 0.95), (3.8, 0.55, 0.95), mats["white_stone"])
        title = ("HEYTEA 喜茶", "精品咖啡", "数码旗舰", "轻食料理", "智能出行")[b_i]
        # Flush-mounted on north fascia face (-16.35 + 0.275 = -16.075), yaw=pi faces +V cleanly
        dl.text_3d(title, (ub, -16.075, 4.68), 0.44, mats["iron"],
                   local_yaw=pi, max_width=6.6, depth=0.035)
    dl.box((59.4, -16.35, 2.85), (0.52, 0.62, 4.55), mats["white_stone"])

    # 2F-3F recessed dark mullions with tall illuminated fashion lightbox posters (Z = 5.35..12.9m)
    for b_i in range(8):
        ub = 17.8 + b_i * 5.6
        dl.box((ub, -16.45, 9.15), (5.1, 0.35, 7.10), mats["facade_dark"])
        dl.box((ub - 2.70, -16.28, 9.15), (0.34, 0.55, 7.35), mats["white_stone"])
        if b_i % 2 == 0:
            dl.box((ub, -16.24, 9.15), (4.4, 0.08, 6.20),
                   mats["poster_warm" if b_i % 4 == 0 else "poster_tint"])
    dl.box((37.5, -16.18, 13.15), (45.4, 0.72, 0.42), mats["white_stone"])

    # High-rise light-grey stone & narrow-window vertical-grid Office Tower (Z = 13.4..58.2m, 12 floors)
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
    # West return wall of high-rise tower (prominently visible in Danleng & ZGC_03_axis perspective!)
    for row_v in range(7):
        vc = -18.6 - row_v * 3.7
        for fl in range(12):
            zf = 15.1 + fl * 3.65
            dl.box((15.38, vc, zf), (0.12, 2.60, 2.82), mats["tower_glass_a"])
            dl.box((15.34, vc, zf - 1.54), (0.20, 2.75, 0.26), mats["alloy"])
    dl.box((37.5, -30.8, 58.45), (44.8, 29.0, 0.55), mats["alloy"])


def build_danleng(ir, root):
    """Build the independent 172m Danleng Street commercial canyon around (-129.8, -493.0)."""
    def mat(name, color, kind="plain", rough=.62, metal=0., emit=0.):
        return ir.mat("ZGC_DL_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "asphalt": mat("Asphalt", "#43464b", "asphalt", .84),
        "asphalt_wear": mat("Wear", "#3a3d42", "asphalt", .73),
        "curb": mat("Curb", "#8d8d88", "plain", .77),
        "paver": mat("Paver", "#9a9791", "plain", .74),
        "tactile": mat("Tactile", "#c59a32", "plain", .68),
        "white_line": mat("WhiteLine", "#dedad0", "plain", .62),
        "yellow_line": mat("YellowLine", "#d99b38", "plain", .60),
        "slate_pot": mat("SlatePot", "#3b3f45", "metal", .48, .22),
        "pale_pot": mat("PalePot", "#b8bab6", "plain", .66),
        "wrap_green": mat("WrapGreen", "#213c30", "plain", .82),
        "dark_leaf": mat("DarkLeaf", "#273d26", "leaf", .74),
        "sage_leaf": mat("SageLeaf", "#667f54", "leaf", .72),
        "red_flower": mat("RedFlower", "#b82329", "leaf", .64),
        "crimson_flower": mat("CrimsonFlower", "#961c22", "leaf", .66),
        "bark": mat("Bark", "#584f44", "plain", .90),
        "twig": mat("Twig", "#6a6155", "plain", .86),
        "granite": mat("Granite", "#555759", "plain", .72),
        "concrete": mat("Concrete", "#95948f", "plain", .76),
        "white_stone": mat("WhiteStone", "#c8c6c0", "plain", .64),
        "beige_stone": mat("BeigeStone", "#cbb99d", "plain", .66),
        "beige_warm": mat("BeigeWarm", "#bfa98b", "plain", .68),
        "warm_wall": mat("WarmWall", "#cfc2ab", "plain", .74),
        "shop_glow": mat("ShopGlow", "#e6d3b3", "plain", .55, emit=.30),
        "red_emit": mat("RedEmit", "#c7282b", "paint", .34, emit=.25),
        "ec_orange": mat("ECOrange", "#c9492c", "paint", .38, .12),
        "pink_awning": mat("PinkAwning", "#c57a8a", "paint", .46, .05),
        "bronze_dark": mat("BronzeDark", "#4a382e", "metal", .38, .48),
        "steel_dark": mat("SteelDark", "#343940", "metal", .40, .50),
        "iron": mat("Iron", "#32363c", "metal", .44, .42),
        "alloy": mat("Alloy", "#a2a7aa", "metal", .34, .64),
        "cap": mat("Cap", "#c5c9cb", "metal", .28, .66),
        "soffit_dark": mat("SoffitDark", "#23262b", "plain", .78),
        "shop_glass": mat("ShopGlass", "#88a8b0", "glass", .12, .06),
        "deep_glass": mat("DeepGlass", "#222d34", "plain", .72),
        "facade_dark": mat("FacadeDark", "#3a4954", "facade_glass", .16, .35),
        "tower_glass_a": mat("TowerGlassA", "#526878", "facade_glass", .15, .38),
        "tower_glass_b": mat("TowerGlassB", "#465b6a", "facade_glass", .18, .34),
        "screen_dark": mat("ScreenDark", "#282c34", "plain", .44),
        "poster_tint": mat("PosterTint", "#7e8ea2", "plain", .42, emit=.18),
        "poster_warm": mat("PosterWarm", "#b89c8a", "plain", .42, emit=.18),
        "gold": mat("Gold", "#e5be6b", "metal", .30, .55, emit=.15),
        "white_emit": mat("WhiteEmit", "#eceae2", "plain", .34, emit=.38),
        "blue_sign": mat("BlueSign", "#1f4f8c", "paint", .38, .12),
        "teal_banner": mat("TealBanner", "#267478", "paint", .44, .06),
        "taxi_gold": mat("TaxiGold", "#d5921b", "paint", .31, .20),
        "taxi_green": mat("TaxiGreen", "#1f4d3b", "paint", .30, .22),
        "taxi_navy": mat("TaxiNavy", "#25344d", "paint", .30, .24),
        "car_white": mat("CarWhite", "#e4e2dc", "paint", .30, .16),
        "car_glass": mat("CarGlass", "#283c46", "glass", .09, .10),
        "red_tail": mat("RedTail", "#b62420", "paint", .24, .12, emit=.22),
        "tire": mat("Tire", "#222426", "plain", .80),
        "res_cream": mat("ResCream", "#d4c8a8", "plain", .72),
        "res_brown": mat("ResBrown", "#7a5b47", "plain", .74),
        "skin": mat("Skin", "#c9a387", "plain", .68),
        "coat_yellow": mat("CoatYellow", "#c89b2b", "plain", .74),
    }

    dl = root.child((-129.8, -493.0, 0.0), radians(3.98))
    rng = Random(303)

    # 172m Danleng Street asphalt deck (u in [-110, +62], v in [-11.0, +11.0], Z_top = 0.0m)
    dl.box((-24.0, 0.0, -0.08), (172.0, 22.0, 0.16), mats["asphalt"])
    for lane_v in (-5.4, -2.0, 2.0, 5.4):
        dl.box((-24.0, lane_v - 0.75, 0.0015), (168.0, 0.36, 0.002), mats["asphalt_wear"])
        dl.box((-24.0, lane_v + 0.75, 0.0015), (168.0, 0.36, 0.002), mats["asphalt_wear"])

    # Raised sidewalks & urban plot pads on North and South sides (Z_top = +0.15m)
    dl.box((-24.0, 36.5, 0.0), (172.0, 51.0, 0.30), mats["paver"])
    dl.box((-24.0, -35.5, 0.0), (172.0, 49.0, 0.30), mats["paver"])
    for sv in (-1, 1):
        dl.box((-24.0, sv * 11.12, 0.08), (172.0, 0.24, 0.16), mats["curb"])
        dl.box((-24.0, sv * 12.85, 0.153), (166.0, 0.38, 0.006), mats["tactile"])

    # Center double-yellow lines + narrow raised median curb strip (ZGC_03_axis center!)
    dl.box((-24.0, 0.0, 0.045), (164.0, 0.20, 0.09), mats["curb"])
    for sv in (-0.28, 0.28):
        dl.box((-24.0, sv, 0.004), (166.0, 0.12, 0.004), mats["yellow_line"])
    for sv in (-7.12, 7.12, -10.85, 10.85):
        dl.box((-24.0, sv, 0.004), (166.0, 0.12, 0.004), mats["white_line"])

    # Dashed white motor lane dividers (v = +-3.72)
    for sv in (-3.72, 3.72):
        for k in range(20):
            dl.box((-102.0 + k * 8.4, sv, 0.004), (3.8, 0.14, 0.004), mats["white_line"])

    # White diamond pavement deceleration/crosswalk warning symbols (prominent in ZGC_03!)
    for u_d in (5.0, 23.5, 41.0):
        for lv in (-5.35, -2.05, 2.05, 5.35):
            pts = ((u_d - 1.45, lv, 0.005), (u_d, lv - 0.58, 0.005),
                   (u_d + 1.45, lv, 0.005), (u_d, lv + 0.58, 0.005))
            for i in range(4):
                dl.beam(pts[i], pts[(i + 1) % 4], 0.13, 0.005, mats["white_line"])

    # Crosswalk stripes at east & west ends of the canyon
    for u_cw in (-68.0, 55.0):
        for k in range(11):
            dl.box((u_cw, -9.5 + k * 1.9, 0.005), (3.6, 0.55, 0.004), mats["white_line"])

    # Signature North & South planter divider strips (v = +-7.55)
    _planter_strip(dl, -66.0, 51.0, +1.0, mats, seed=81)
    _planter_strip(dl, -66.0, 51.0, -1.0, mats, seed=82)

    # Curved single-arm galvanized streetlights & winter deciduous trees
    for k in range(13):
        ut = -82.0 + k * 11.2
        for sv in (-1, 1):
            vt = sv * 12.15
            dl.box((ut, vt, 0.16), (1.25, 1.25, 0.04), mats["granite"])
            _winter_tree(dl.child((ut, vt, 0.0)), rng, mats["bark"], mats["twig"])
        if k % 2 == 0 and ut + 4.5 < 58.0:
            dl.cylinder((ut + 4.5, 11.35, 0.15), (ut + 4.5, 11.35, 8.8), 0.11, mats["alloy"], 10, r2=0.065)
            dl.beam((ut + 4.5, 11.35, 8.65), (ut + 4.5, 8.85, 9.55), 0.09, 0.10, mats["alloy"])
            dl.box((ut + 4.5, 8.65, 9.56), (0.34, 0.78, 0.10), mats["iron"])

    # Blue municipal directional road sign "中关村大街" on south curb looking East (ZGC_03_axis!)
    dl.cylinder((47.5, -11.4, 0.15), (47.5, -11.4, 4.85), 0.09, mats["alloy"], 10)
    dl.cylinder((47.5, -13.1, 0.15), (47.5, -13.1, 4.85), 0.09, mats["alloy"], 10)
    dl.box((47.5, -12.25, 4.15), (0.10, 2.85, 1.55), mats["blue_sign"])
    dl.box((47.44, -12.25, 4.15), (0.02, 2.73, 1.43), mats["white_line"])
    dl.box((47.42, -12.25, 4.15), (0.02, 2.63, 1.33), mats["blue_sign"])
    dl.text_3d("中关村大街", (47.41, -12.25, 4.38), 0.35, mats["white_emit"],
               local_yaw=-pi * 0.5, max_width=2.3, depth=0.025)
    # White directional intersection stem graphic on lower blue sign panel
    dl.box((47.40, -12.25, 3.76), (0.018, 1.55, 0.08), mats["white_emit"])
    dl.box((47.40, -12.25, 3.82), (0.018, 0.10, 0.34), mats["white_emit"])

    # Dense rows of parked shared bikes on North curb (ZGC_03_facade) & scooters on South curb
    bike_mats = (mats["blue_sign"], mats["taxi_gold"], mats["teal_banner"])
    for k in range(52):
        bu = -4.0 + k * 0.92
        bm = bike_mats[k % 3]
        for dv in (-0.34, 0.34):
            dl.cylinder((bu - 0.02, 11.55 + dv, 0.42), (bu + 0.02, 11.55 + dv, 0.42), 0.27, mats["tire"], 12)
        dl.beam((bu, 11.22, 0.44), (bu, 11.62, 0.78), 0.03, 0.035, bm)
        dl.beam((bu, 11.22, 0.46), (bu, 11.20, 0.96), 0.028, 0.028, mats["alloy"])
    for k in range(28):
        su = 1.5 + k * 1.45
        sm = mats["iron"] if k % 2 else mats["blue_sign"]
        dl.box((su, -11.75, 0.52), (0.42, 1.18, 0.42), sm)
        dl.box((su, -11.35, 0.88), (0.34, 0.22, 0.44), mats["iron"])
        for dv in (-0.44, 0.44):
            dl.cylinder((su - 0.04, -11.75 + dv, 0.32), (su + 0.04, -11.75 + dv, 0.32), 0.17, mats["tire"], 10)

    # Grounded winter pedestrians on south commercial terrace & north Link Plaza walkway
    for pu, pv, pyaw, coat in (
        (6.8, -13.5, 0.15, mats["coat_yellow"]),
        (11.4, -15.3, pi - 0.2, mats["iron"]),
        (12.2, -15.1, pi - 0.1, mats["steel_dark"]),
        (23.5, -15.4, 0.05, mats["taxi_navy"]),
        (16.5, 13.1, -0.1, mats["iron"]),
        (28.0, 13.2, pi, mats["crimson_flower"]),
    ):
        pz = 0.55 if pv < -14.8 else 0.15
        _winter_pedestrian(dl.child((pu, pv, pz), pyaw), coat, mats["iron"],
                           mats["soffit_dark"], mats["skin"], mats["tire"])

    # Iconic Beijing taxis & street vehicles matching ZGC_03_axis and ZGC_03_facade!
    _beijing_taxi(dl.child((-2.6, 2.05, 0.0), pi), mats, mats["taxi_navy"])
    _beijing_taxi(dl.child((8.2, 5.25, 0.0), pi), mats, mats["taxi_green"])
    _covered_tricycle(dl.child((12.8, -5.55, 0.0), 0.0), mats)

    # White sedan ahead heading East (ZGC_03_axis center) + distant oncoming dark sedan
    for cu, cv, cyaw, body_m in ((30.5, -2.05, 0.0, mats["car_white"]),
                                 (46.5, 2.05, pi, mats["steel_dark"])):
        car = dl.child((cu, cv, 0.0), cyaw)
        car.box((0, 0, 0.22), (4.36, 1.66, 0.12), mats["iron"])
        car.box((0, 0, 0.48), (4.52, 1.80, 0.48), body_m)
        _sedan_greenhouse(car, 2.42, 1.52, 1.56, 1.36, 0.72, 1.36,
                          body_m, mats["car_glass"], mats["soffit_dark"])
        for sv in (-0.64, 0.64):
            car.box((-2.26, sv, 0.60), (0.06, 0.38, 0.15), mats["red_tail"])
            car.box((2.26, sv, 0.55), (0.06, 0.34, 0.13), mats["white_emit"])
        for ux in (-1.35, 1.35):
            for sv in (-0.86, 0.86):
                car.cylinder((ux, sv - 0.09, 0.33), (ux, sv + 0.09, 0.33), 0.33, mats["tire"], 16)
                car.cylinder((ux, sv - 0.10, 0.33), (ux, sv + 0.10, 0.33), 0.19, mats["alloy"], 12)

    # North & South Commercial Canyon Architecture
    _link_plaza_north(dl, mats)
    _south_canyon_wall(dl, mats)
