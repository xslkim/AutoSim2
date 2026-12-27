"""Zhichun Road Line 13 viaduct portal walls & south aging residential-retail blocks.

Authored in local metric ENU coordinates relative to `origin = (-10519.5, 7159.9, 0.0)`:
  +X = East (along Zhichun Rd view axis in `Main` and `Offset`)
  +Y = North (left of `Main`), -Y = South (right of `Main`), +Z = Up

Two spatially separated reference sectors (no fake facades across `x in [-172, -46]`):
  1. East Viaduct Sector (`x in [-44.5, +156.0]`, `ZGC_04_axis` & `ZGC_detail_02`):
     - Two-tier stepped precast concrete south retaining wall with Z = 4.10 m winter
       tree terrace, upper parapet & corner white safety railing, keeping the sky above
       all 7 Line 13 barrel vaults completely clear.
     - Sunlit eastern post-bridge rising underpass portal walls and distant corridor blocks.
  2. West Old-Building Sector (`x in [-348.0, -172.0]`, `ZGC_04_facade` & `ZGC_detail_03`):
     - Estimated positions. The two original views share a panorama. Independent
       April 2021 views constrain the order of the corner, gate and rear block.
     - 9F aging off-white ceramic-tile mixed building (`x in [-300.5, -258.1]`,
       `y in [-46.0, -17.2]`) with rounded 1F-3F NE corner, fine-course 3D peeling
       tile runs exposing mottled recessed dark cement mortar, `"中国茶叶"` storefront,
       cream-stone lobby portal with cantilevered steel-and-glass flat rain canopy,
       and clipped courtyard boxwood hedge with `hedge_fringe`.
     - 12F cream-yellow & terracotta-red residential slab (`x in [-246.5, -209.5]`,
       `y in [-48.0, -15.2]`) exposing its broad 3-column cream West end-wall studded
       with 3D AC condensers (`外挂机`) & window grilles, plus a second stepped 11F
       east residential block (`x in [-203.0, -172.0]`), gated courtyard guard booth,
       and overhead heating-pipe portal frame.
"""
from math import pi, sin, cos
from random import Random

from beijing_assets.foliage import hedge_fringe
from beijing_assets.storefront import display as storefront_display


def _palette(ir):
    def make(name, color, kind="plain", rough=0.65, metal=0.0, emit=0.0):
        return ir.mat(
            "ZC_B_" + name,
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        "precast_lt": make("precast_lt", "#bcbdb8", rough=0.74),
        "precast_mid": make("precast_mid", "#a3a5a0", rough=0.77),
        "precast_joint": make("precast_joint", "#70726e", rough=0.82),
        "portal_sunlit": make("portal_sunlit", "#d4d5cf", rough=0.68),
        "granite_curb": make("granite_curb", "#7c7b76", rough=0.76),
        "rustic_stone": make("rustic_stone", "#8a877e", rough=0.80),
        "winter_soil": make("winter_soil", "#52483c", rough=0.92),
        "hedge_twig": make("hedge_twig", "#47412f", rough=0.86),
        "hedge_dark": make("hedge_dark", "#253b23", kind="leaf", rough=0.76),
        "hedge_mid": make("hedge_mid", "#334d2c", kind="leaf", rough=0.74),
        "hedge_top": make("hedge_top", "#466338", kind="leaf", rough=0.72),
        # Aging ceramic tile courses & exposed recessed cement-mortar substrate
        "tile_a": make("tile_a", "#d6d5cf", rough=0.46),
        "tile_b": make("tile_b", "#cccbc4", rough=0.50),
        "tile_c": make("tile_c", "#c1bfb7", rough=0.54),
        "mortar_base": make("mortar_base", "#53514b", rough=0.89),
        "mortar_damp": make("mortar_damp", "#3f3e39", rough=0.91),
        "mortar_stain": make("mortar_stain", "#625f58", rough=0.87),
        # Residential cream precast, terracotta red brick & background masonry
        "res_cream": make("res_cream", "#cec19d", rough=0.71),
        "res_cream_dk": make("res_cream_dk", "#beb08c", rough=0.74),
        "res_red": make("res_red", "#964636", rough=0.73),
        "res_red_dk": make("res_red_dk", "#7a372a", rough=0.76),
        "balcony_white": make("balcony_white", "#d6d7d2", rough=0.52),
        "cream_portal": make("cream_portal", "#d9d2c3", rough=0.62),
        "ochre_rear": make("ochre_rear", "#c8b282", rough=0.73),
        "inst_stone": make("inst_stone", "#c2bcb0", rough=0.69),
        # Interior backing, wood shelves & curtains
        "interior_dark": make("interior_dark", "#1e2228", rough=0.84),
        "floor_slab": make("floor_slab", "#3a3e45", rough=0.76),
        "tea_wood": make("tea_wood", "#6b4a33", rough=0.62),
        "tea_tin": make("tea_tin", "#d8c288", rough=0.42, metal=0.26),
        "tea_green": make("tea_green", "#49613a", rough=0.55),
        "curtain_warm": make("curtain_warm", "#aca493", rough=0.79),
        # Metals, window frames, utility pipes & AC condensers
        "frame_dark": make("frame_dark", "#2f3237", "metal", 0.44, 0.45),
        "iron_rust": make("iron_rust", "#3c3936", "metal", 0.54, 0.42),
        "alloy": make("alloy", "#a6abaf", "metal", 0.34, 0.62),
        "rail_white": make("rail_white", "#dcdfd9", "paint", 0.36, 0.18),
        "ac_body_a": make("ac_body_a", "#d6d4cc", "paint", 0.45, 0.16),
        "ac_body_b": make("ac_body_b", "#c3c0b6", "paint", 0.49, 0.18),
        "ac_fan": make("ac_fan", "#25272b", "metal", 0.52, 0.36),
        # Storefront signage & lamps
        "tea_red": make("tea_red", "#9a2124", "paint", 0.37, 0.08),
        "tea_gold": make("tea_gold", "#e5bc62", "metal", 0.30, 0.50, emit=0.14),
        "sign_blue": make("sign_blue", "#1f4c82", "paint", 0.38, 0.10),
        "sign_white": make("sign_white", "#eae7de", "plain", 0.34, 0.0, emit=0.24),
        "warm_lamp": make("warm_lamp", "#f4e0b4", "plain", 0.35, 0.0, emit=0.82),
        # Glazing
        "shop_glass": make("shop_glass", "#7d9ca4", "glass", 0.10, 0.06),
        "canopy_glass": make("canopy_glass", "#94b4ba", "glass", 0.13, 0.06),
    }
    for key, tones in (
        ("win_dark", ("#35424c", "#3e4d58", "#455460", "#303b44")),
        ("office_blue", ("#4d677a", "#587488", "#516d80", "#465f70")),
    ):
        p[key] = [
            make(f"{key}_{i}", c, "facade_glass", 0.14 + 0.02 * i, 0.34)
            for i, c in enumerate(tones)
        ]
    return p


def _pane(scope, x, y, z, width, height, mat):
    """Outward vertical quad in scope XZ plane facing local -Y."""
    a, b = x - width * 0.5, x + width * 0.5
    scope.quad((a, y, z), (b, y, z), (b, y, z + height), (a, y, z + height), mat)


def _ac_unit(scope, p, u, y_wall, z_bot, rng):
    """3D exterior split-AC condenser box (`外挂机`) on L-brackets facing local -Y."""
    body_m = p["ac_body_a"] if rng.random() < 0.62 else p["ac_body_b"]
    w, d, h = 0.84, 0.33, 0.55
    yc = y_wall - d * 0.5 - 0.05
    zc = z_bot + h * 0.5

    for sgn in (-0.31, 0.31):
        scope.box((u + sgn, y_wall - 0.02, z_bot + 0.18), (0.04, 0.04, 0.42), p["iron_rust"])
        scope.box((u + sgn, yc, z_bot - 0.02), (0.04, d + 0.08, 0.04), p["iron_rust"])

    scope.box((u, yc, zc), (w, d, h), body_m)
    scope.box((u, yc, z_bot + h + 0.015), (w + 0.02, d + 0.02, 0.03), p["alloy"])

    fan_u = u - 0.14
    y_front = yc - d * 0.5
    scope.cylinder((fan_u, y_front + 0.01, zc), (fan_u, y_front - 0.018, zc), 0.21, p["ac_fan"], 14)
    for g_i in (-0.11, 0.0, 0.11):
        scope.box((fan_u, y_front - 0.022, zc + g_i), (0.38, 0.012, 0.018), p["alloy"])
    scope.box((u + 0.27, y_front - 0.008, zc), (0.18, 0.015, 0.42), p["precast_mid"])
    scope.beam((u + 0.42, yc + 0.04, zc - 0.08), (u + 0.52, y_wall, zc + 0.22), 0.045, 0.045, p["iron_rust"])


def _security_grille(scope, p, u, y_wall, z0, w, h):
    """Projecting dark-iron residential window security cage (`防盗窗`) on lower floors."""
    d = 0.20
    yc = y_wall - d * 0.5
    for zz in (z0 + 0.04, z0 + h - 0.04):
        scope.box((u, yc, zz), (w + 0.06, d, 0.03), p["iron_rust"])
    bars = max(4, round(w / 0.16))
    for i in range(bars + 1):
        bx = u - w * 0.5 + i * (w / bars)
        scope.box((bx, y_wall - d, z0 + h * 0.5), (0.018, 0.018, h - 0.06), p["iron_rust"])


def _midrise_block(root, p, x, y, w, d, floors, skin, wall_key, *, base=0.15, step=3.55, seed=0):
    """Clean background/portal mid-rise block with recessed dark core, mullions & cornice."""
    rng = Random(seed)
    h = floors * step
    blk = root.child((x, y, base))
    blk.box((0.0, 0.0, h * 0.5), (max(2.0, w - 0.90), max(2.0, d - 0.90), h - 0.10), p["interior_dark"])
    for fl in range(0, floors):
        blk.box((0.0, 0.0, fl * step + 0.12), (max(2.2, w - 0.55), max(2.2, d - 0.55), 0.22), p["floor_slab"])

    sides = ((0.0, -d * 0.5, w), (w * 0.5, 0.0, d), (0.0, d * 0.5, w), (-w * 0.5, 0.0, d))
    for face, (dx, dy, span) in enumerate(sides):
        side = blk.child((dx, dy, 0.0), face * pi * 0.5)
        n = max(3, round(span / 3.8))
        mod = span / n
        win_w = mod * 0.62
        pier_w = mod - win_w
        z0, win_h = 0.86, step - 1.48
        for fl in range(floors):
            zb = fl * step
            side.box((0.0, 0.08, zb + z0 * 0.5), (span, 0.20, z0), p[wall_key])
            zt = zb + z0 + win_h
            th = (fl + 1) * step - zt
            side.box((0.0, 0.08, zt + th * 0.5), (span, 0.20, th), p[wall_key])
            side.box((0.0, -0.02, zb + z0 - 0.03), (span + 0.06, 0.08, 0.06), p["precast_lt"])
        for j in range(n + 1):
            px = -span * 0.5 + (pier_w * 0.25 if j == 0 else (span - pier_w * 0.25 if j == n else j * mod))
            pw = pier_w * 0.5 if j in (0, n) else pier_w
            side.box((px, 0.07, h * 0.5), (pw, 0.22, h - 0.02), p[wall_key])
        for j in range(n):
            uc = (j + 0.5) * mod - span * 0.5
            for fl in range(floors):
                _pane(side, uc, 0.20, fl * step + z0, win_w - 0.02, win_h, p[skin][rng.randrange(4)])
                side.box((uc, 0.16, fl * step + z0 + win_h * 0.5), (0.05, 0.08, win_h), p["frame_dark"])
    blk.box((0.0, 0.0, h + 0.18), (w + 0.42, d + 0.42, 0.36), p["precast_lt"])
    blk.box((0.06 * w, -0.04 * d, h + 1.10), (w * 0.38, d * 0.36, 1.55), p["precast_mid"])


def _build_east_viaduct_sector(root, p):
    """East Viaduct Sector (`x in [-44.0, +155.0]`, `ZGC_04_axis` & `ZGC_detail_02`).

    Keeps the sky above all 7 Line 13 barrel vaults completely open (matching ZGC_04_axis!).
    """
    wx0, wx1 = -35.0, 24.3
    wxm, wlen = 0.5 * (wx0 + wx1), wx1 - wx0

    # Tier-1 roadside precast concrete retaining wall (front face at y = -7.28)
    root.box((wxm, -7.52, 2.04), (wlen, 0.48, 3.82), p["precast_lt"])
    n_bays = 19
    db = wlen / n_bays
    for k in range(n_bays + 1):
        xk = wx0 + k * db
        root.box((xk, -7.265, 2.02), (0.065, 0.04, 3.74), p["precast_joint"])
        if 0 < k < n_bays:
            root.box((xk - 0.5 * db, -7.27, 2.02), (db - 0.15, 0.024, 3.66),
                     p["precast_lt" if k % 2 else "portal_sunlit"])
    # Projecting precast horizontal coping ledge (top at Z = 4.10 m) & lower granite kick-base
    root.box((wxm, -7.435, 4.02), (wlen + 0.06, 0.45, 0.16), p["portal_sunlit"])
    root.box((wxm, -7.28, 0.25), (wlen, 0.12, 0.22), p["granite_curb"])

    # Tier-1 Upper Winter Soil / Planter Terrace at Z = 4.10 m (y in [-10.65, -7.45])
    root.box((wxm, -9.05, 2.12), (wlen, 3.20, 3.96), p["winter_soil"])

    # Tier-2 Set-Back Upper Concrete Parapet Wall (y = -10.65, Z = 4.10..5.52 m)
    n_up = 15
    du_p = (23.8 - wx0) / n_up
    for k in range(n_up):
        xa = wx0 + k * du_p
        xb = xa + du_p
        xm_u = 0.5 * (xa + xb)
        z_top = 5.05 + 0.52 * ((k + 0.5) / n_up)
        h_u = z_top - 4.05
        root.box((xm_u, -10.68, 4.05 + h_u * 0.5), (du_p - 0.03, 0.34, h_u), p["precast_mid"])
        root.box((xm_u, -10.66, z_top + 0.05), (du_p + 0.02, 0.42, 0.10), p["precast_lt"])

    # White vertical-picket safety guardrail at east corner of Tier-1 terrace (x in [20.4, 24.22])
    for rx, ry, rlen, rot in ((22.3, -7.36, 3.75, 0.0), (24.18, -8.95, 3.15, pi * 0.5)):
        r_sc = root.child((rx, ry, 4.10), rot)
        r_sc.box((0.0, 0.0, 0.96), (rlen, 0.05, 0.05), p["rail_white"])
        r_sc.box((0.0, 0.0, 0.14), (rlen, 0.04, 0.04), p["rail_white"])
        bars = max(3, int(rlen / 0.16))
        for b_i in range(bars + 1):
            bx = -0.5 * rlen + b_i * (rlen / bars)
            r_sc.box((bx, 0.0, 0.54), (0.026, 0.026, 0.86), p["rail_white"])

    root.box((24.22, -11.6, 2.15), (0.16, 8.70, 4.00), p["precast_mid"])
    root.box((-6.75, -28.4, 2.52), (56.5, 35.2, 4.86), p["precast_mid"])
    # Low set-back south terrace building kept west/south so sky behind station vaults stays clean!
    _midrise_block(root, p, -16.0, -35.5, 38.0, 22.0, 4, "win_dark", "inst_stone", base=4.95, step=3.35, seed=11)
    # West-behind-camera north block (x < -18 so it does NOT poke above the 7 Line 13 vaults in Main!)
    _midrise_block(root, p, -28.0, 48.0, 34.0, 24.0, 6, "office_blue", "inst_stone", base=0.15, step=3.50, seed=14)

    # Sunlit Post-Bridge Eastern Rising Portal Walls & Distant Flanking Blocks (`x in [+68.0, +155.0]`)
    ep_x0, ep_x1 = 68.0, 154.0
    ep_xm, ep_len = 0.5 * (ep_x0 + ep_x1), ep_x1 - ep_x0
    root.box((ep_xm, -9.65, 2.05), (ep_len, 4.65, 4.50), p["portal_sunlit"])
    root.box((ep_xm, -7.42, 4.36), (ep_len + 0.1, 0.36, 0.16), p["precast_lt"])
    for k in range(22):
        xk = ep_x0 + k * (ep_len / 21.0)
        root.box((xk, -7.30, 2.05), (0.08, 0.05, 4.40), p["precast_joint"])
        root.box((xk, -7.42, 4.88), (0.05, 0.05, 0.92), p["iron_rust"])
    root.box((ep_xm, -7.42, 5.32), (ep_len, 0.05, 0.05), p["iron_rust"])

    root.box((ep_xm, 26.5, 1.85), (ep_len, 3.60, 4.75), p["portal_sunlit"])
    root.box((ep_xm, 24.75, 4.28), (ep_len, 0.34, 0.16), p["precast_lt"])

    # Distant eastern blocks set far enough east (x >= 112) & splayed in Y so sky above vaults stays clear!
    _midrise_block(root, p, 118.0, -27.5, 42.0, 23.0, 6, "office_blue", "portal_sunlit", base=4.25, step=3.50, seed=21)
    _midrise_block(root, p, 146.0, -28.5, 28.0, 24.0, 9, "win_dark", "inst_stone", base=4.25, step=3.60, seed=22)
    _midrise_block(root, p, 122.0, 45.0, 44.0, 25.0, 7, "office_blue", "inst_stone", base=0.15, step=3.55, seed=23)
    _midrise_block(root, p, 147.0, 46.0, 28.0, 26.0, 10, "office_blue", "portal_sunlit", base=0.15, step=3.60, seed=24)


def _build_peeling_tile_building(root, p):
    """West Sector 9F Aging Off-White Ceramic-Tile Mixed Building (`ZGC_04_facade` & `ZGC_detail_03`).

    Estimated footprint: `x in [-300.5, -258.1], y in [-46.0, -17.2], Z = 0.15..31.0 m`.
    """
    rng = Random(4041)

    # 1. Courtyard Rusticated Stone Curb & Lush Clipped Boxwood Hedge (`y in [-8.35, -7.35]`)
    hx0, hx1 = -300.0, -257.8
    hxm, hlen = 0.5 * (hx0 + hx1), hx1 - hx0
    root.box((hxm, -7.85, 0.34), (hlen, 0.94, 0.38), p["rustic_stone"])
    for k in range(34):
        xk = hx0 + 0.65 + k * 1.24
        root.box((xk, -7.37, 0.34), (0.04, 0.03, 0.36), p["precast_joint"])
    root.box((hxm, -7.85, 0.88), (hlen - 0.18, 0.82, 0.72), p["hedge_dark"])
    # Organic clipped leaf shoots via shared foliage.hedge_fringe (facing +Y North -> yaw = pi, start at hx1!)
    hedge_fringe(
        root.child((hx1 - 0.10, -7.85, 0.52), pi),
        rng,
        p["hedge_twig"],
        (p["hedge_dark"], p["hedge_mid"], p["hedge_top"]),
        hlen - 0.20,
        0.84,
        0.74,
    )

    # 2. Core Backing Mass & Rounded NE 1F-3F Podium Corner (`Z = 0.15..11.20 m`)
    # Split the street-facing skins at the podium soffit. The ground-floor
    # structure ends at local depth 3.20, behind the individual back walls.
    root.box((-280.4, -33.0, 15.55), (39.6, 25.2, 30.80), p["tile_b"])
    root.box((-280.4, -19.10, 17.85), (39.0, 3.10, 26.0), p["interior_dark"])
    for fl in range(2, 9):
        root.box((-280.4, -18.7, 0.15 + fl * 3.40), (39.2, 2.65, 0.24), p["floor_slab"])

    # Rounded cylindrical NE corner for 1F-3F podium: center (-260.2, -19.30), R = 2.10 m
    # Sweeps smoothly from North face (y = -17.20) around to East courtyard flank (x = -258.10)!
    rcx, rcy, rr = -260.20, -19.30, 2.10
    # Keep the return in its quadrant, clear of the first window bay.
    root.cylinder((rcx, rcy, 4.80), (rcx, rcy, 7.45), rr - 0.14, p["interior_dark"], 20)
    root.cylinder((rcx, rcy, 7.45), (rcx, rcy, 11.22), rr - 0.03, p["mortar_base"], 20)
    for row_z in range(22):
        zc = 7.55 + row_z * 0.165
        t_mat = p["tile_a"] if row_z % 3 else p["tile_b"]
        root.cylinder((rcx, rcy, zc - 0.068), (rcx, rcy, zc + 0.068), rr, t_mat, 20)
    root.cylinder((rcx, rcy, 11.16), (rcx, rcy, 11.30), rr + 0.05, p["precast_lt"], 20)

    n_arc = 7
    for a_i in range(n_arc):
        th0 = (a_i / n_arc) * (pi * 0.5)
        th1 = ((a_i + 1) / n_arc) * (pi * 0.5)
        x0, y0 = rcx + rr * sin(th0), rcy + rr * cos(th0)
        x1, y1 = rcx + rr * sin(th1), rcy + rr * cos(th1)
        root.quad((x1, y1, 0.15), (x0, y0, 0.15), (x0, y0, 0.65), (x1, y1, 0.65), p["granite_curb"])
        root.quad((x1, y1, 4.62), (x0, y0, 4.62), (x0, y0, 5.02), (x1, y1, 5.02), p["tile_b"])
        root.beam((x0, y0, 0.64), (x0, y0, 3.48), .06, .06, p["frame_dark"])
        root.quad((x1, y1, 0.65), (x0, y0, 0.65), (x0, y0, 3.45), (x1, y1, 3.45), p["shop_glass"])
        root.quad((x1, y1, 3.52), (x0, y0, 3.52), (x0, y0, 4.62), (x1, y1, 4.62), p["tea_red"])
        root.quad((x1, y1, 5.02), (x0, y0, 5.02), (x0, y0, 7.38), (x1, y1, 7.38), p["win_dark"][a_i % 4])
        root.beam((x0, y0, 3.49), (x1, y1, 3.49), 0.12, 0.08, p["alloy"])
        root.beam((x0, y0, 4.64), (x1, y1, 4.64), 0.14, 0.09, p["alloy"])
        root.beam((x0, y0, 7.42), (x1, y1, 7.42), 0.14, 0.10, p["frame_dark"])
    root.box((-259.15, -19.36, 2.49), (2.10, .16, 4.68), p["interior_dark"])
    root.box((-259.15, -30.5, 5.68), (2.10, 22.4, 11.05), p["tile_b"])

    # 3. North Facade Scope (origin (-280.35, -17.20, 0.0), yaw = pi -> local -Y faces +Y North!)
    #    world_x = -280.35 - u:
    #      u = -20.15 -> world_x = -260.20 (meets rounded NE corner!)
    #      u = -19.15 -> world_x = -261.20 (east step-back edge of 4F-9F tower!)
    #      u = +20.05 -> world_x = -300.40 (west edge of building!)
    nf = root.child((-280.35, -17.20, 0.0), pi)

    # Individually enclosed shop bays. The display origins are d=.22/.24,
    # and the nearest back is d=2.08, providing at least 1.84 m clear.
    # The office hall has a separate deeper return and a high soffit.
    for ua, ub, back, wall in ((-20.15, -10.15, 2.08, "tea_wood"),
                               (-10.15, 1.85, 2.68, "interior_dark"),
                               (1.85, 10.95, 2.16, "curtain_warm"),
                               (10.95, 20.05, 2.16, "interior_dark")):
        center = (ua + ub) * .5
        nf.box((center, back + .08, 2.47), (ub - ua, .16, 4.64), p[wall])
        nf.box((center, 1.63, .155), (ub - ua, 3.20, .05), p["rustic_stone"])
        nf.box((center, 1.64, 4.82), (ub - ua, 3.28, .16), p["floor_slab"])
        if ua != -10.15:
            nf.box((center, back * .5 + .06, 3.65), (ub - ua, back, .16), p["curtain_warm"])
    for jamb in (-20.15, -10.15, 1.85, 10.95, 20.05):
        nf.box((jamb, 1.64, 2.48), (.17, 3.22, 4.66), p["cream_portal"])

    # ---- A. Ground Floor Retail & Office Portal (`Z = 0.15..4.82 m`) ----
    # Left Bay (East, u in [-20.15, -10.15] -> world_x in [-270.2, -260.2]): "中国茶叶" Storefront!
    tea_u0, tea_u1 = -20.15, -10.15
    tea_um, tea_w = 0.5 * (tea_u0 + tea_u1), tea_u1 - tea_u0
    nf.box((tea_um, 0.22, 0.40), (tea_w, 0.38, 0.50), p["granite_curb"])
    _pane(nf, tea_um, 0.16, 0.65, tea_w - 0.26, 2.82, p["shop_glass"])
    for m_k in range(6):
        uk = tea_u0 + 0.13 + m_k * ((tea_w - 0.26) / 5.0)
        nf.box((uk, 0.12, 2.06), (0.07, 0.12, 2.84), p["frame_dark"])
    # Shared storefront.display interior tea displays behind window glass (+Y into shop!)
    for d_idx, du_s in enumerate((-17.6, -12.8)):
        storefront_display(
            nf.child((du_s, 0.22, 0.18)),
            4.2,
            d_idx + 1,
            p["tea_wood"],
            p["warm_lamp"],
            p["tea_wood"],
            (p["tea_tin"], p["tea_red"], p["tea_green"], p["cream_portal"]),
            clear_depth=2.08 - .22,
        )
    # Crimson-red `"中国茶叶"` signboard cassette (Z = 3.49..4.64 m)
    nf.box((tea_um, -0.04, 4.06), (tea_w, 0.24, 1.15), p["tea_red"])
    for zb in (3.47, 4.65):
        nf.box((tea_um, -0.10, zb), (tea_w + 0.08, 0.34, 0.08), p["alloy"])
    nf.text_3d("中国茶叶", (tea_um + 0.15, -0.18, 4.07), 0.68, p["tea_gold"], local_yaw=0.0, max_width=5.2, depth=0.045)
    nf.text_3d("中茶茗品", (tea_u0 + 1.65, -0.17, 4.05), 0.28, p["tea_gold"], local_yaw=0.0, max_width=2.1, depth=0.025)
    nf.text_3d("特供名茶", (tea_u1 - 1.65, -0.17, 4.05), 0.28, p["tea_gold"], local_yaw=0.0, max_width=2.1, depth=0.025)

    # Center-Right Bay (u in [-10.15, +1.85] -> world_x in [-282.2, -270.2]):
    # Projecting Cream-Stone Portal Frame & Cantilevered Steel-and-Glass Flat Rain Canopy!
    pt_u0, pt_u1 = -10.15, 1.85
    pt_um, pt_w = 0.5 * (pt_u0 + pt_u1), pt_u1 - pt_u0
    nf.box((pt_um, -0.18, 4.36), (pt_w, 0.48, 1.28), p["cream_portal"])
    for s_end in (pt_u0 + 0.72, pt_u1 - 0.72):
        nf.box((s_end, -0.18, 1.92), (1.44, 0.48, 3.55), p["cream_portal"])
    _pane(nf, pt_um, 0.28, 0.20, pt_w - 2.88, 3.50, p["shop_glass"])
    nf.box((pt_um, 1.50, 3.71), (pt_w - 3.00, 2.50, 0.19), p["curtain_warm"])
    for u in (pt_um - 2.2, pt_um + 2.2):
        nf.box((u, 1.50, 3.59), (1.70, .16, .06), p["warm_lamp"])
    for sh_lobby in (-6.2, -2.1):
        nf.box((sh_lobby, 1.85, 1.45), (2.4, 0.45, 2.2), p["cream_portal"])
    for d_i in range(5):
        ud = (pt_u0 + 1.44) + d_i * ((pt_w - 2.88) / 4.0)
        nf.box((ud, 0.22, 1.95), (0.085, 0.16, 3.52), p["frame_dark"])
    nf.box((pt_um, 0.22, 2.70), (pt_w - 2.88, 0.14, 0.085), p["frame_dark"])

    # Cantilevered Steel-and-Glass Flat Rain Canopy at Z = 3.82 m
    can_w = pt_w - 1.30
    nf.box((pt_um, -1.16, 3.82), (can_w, 1.80, 0.04), p["canopy_glass"])
    nf.box((pt_um, -2.06, 3.82), (can_w + 0.12, 0.10, 0.12), p["frame_dark"])
    for s_c in (-1.0, 1.0):
        nf.box((pt_um + s_c * can_w * 0.5, -1.16, 3.82), (0.085, 1.82, 0.11), p["frame_dark"])
    for b_k in range(5):
        ub = pt_um + (b_k - 2) * (can_w / 4.2)
        nf.box((ub, -1.12, 3.77), (0.065, 1.74, 0.075), p["frame_dark"])
        nf.beam((ub, -0.38, 4.30), (ub, -1.82, 3.86), 0.028, 0.028, p["alloy"])

    # West Retail Bays (u in [+1.85, +20.05] -> world_x in [-300.4, -282.2]) with real interior displays!
    for w_idx, (wu0, wu1) in enumerate(((1.85, 10.95), (10.95, 20.05))):
        wum, ww_b = 0.5 * (wu0 + wu1), wu1 - wu0
        nf.box((wum, -0.06, 4.18), (ww_b - 0.08, 0.28, 1.12), p["precast_lt"])
        nf.box((wum, -0.21, 4.18), (ww_b - 0.26, 0.04, 0.94), p["alloy"])
        nf.box((wum, 0.20, 0.36), (ww_b, 0.34, 0.42), p["granite_curb"])
        _pane(nf, wum, 0.18, 0.58, ww_b - 0.70, 3.00, p["shop_glass"])
        for mk in range(4):
            nf.box((wu0 + 0.35 + mk * ((ww_b - 0.70) / 3.0), 0.14, 2.08), (0.075, 0.14, 3.02), p["frame_dark"])
        storefront_display(
            nf.child((wum, 0.24, 0.18)),
            ww_b - 1.2,
            w_idx + 5,
            p["frame_dark"],
            p["warm_lamp"],
            p["cream_portal"],
            (p["sign_blue"], p["tea_tin"], p["res_cream"]),
            clear_depth=2.16 - .24,
        )

    # ---- B. 2F Dark Multi-Pane Casement Ribbon Windows (`Z = 5.02..7.40 m`) ----
    nf.box((-0.05, 0.04, 4.86), (40.2, 0.24, 0.32), p["tile_b"])
    win2_bays = (-17.4, -12.4, -6.7, -1.5, 5.2, 14.2)
    for idx_w, uw in enumerate(win2_bays):
        ww = 4.25 if idx_w < 4 else 5.10
        _pane(nf, uw, 0.16, 5.04, ww, 2.34, p["win_dark"][idx_w % 4])
        nf.box((uw, 0.05, 5.00), (ww + 0.14, 0.22, 0.08), p["alloy"])
        nf.box((uw, 0.11, 6.36), (ww, 0.12, 0.075), p["frame_dark"])
        for c_m in range(5):
            um = uw - 0.5 * ww + c_m * (ww / 4.0)
            nf.box((um, 0.10, 6.21), (0.07, 0.14, 2.36), p["frame_dark"])
        if idx_w == 0:
            sash = nf.child((uw + ww * 0.375, 0.12, 5.08))
            sash.beam((-0.48, -0.22, 0.05), (0.48, -0.22, 0.05), 0.05, 0.06, p["frame_dark"])
            sash.quad((-0.48, -0.22, 0.05), (0.48, -0.22, 0.05), (0.48, 0.0, 1.22), (-0.48, 0.0, 1.22), p["win_dark"][1])
    for up_p, wp_p in ((-19.85, 0.65), (-14.9, 0.75), (-9.55, 1.45), (-4.1, 0.95), (1.85, 1.65), (9.7, 3.85), (18.4, 3.30)):
        nf.box((up_p, 0.04, 6.21), (wp_p, 0.20, 2.38), p["tile_a"])

    # ---- C. Fine-Course 3D Peeling Ceramic-Tile Wall (`3F` Z=7.44..11.20 m & `4F-9F` Z=11.26..30.80 m) ----
    p3_u0, p3_u1 = -20.15, 20.05
    p3_z0, p3_z1 = 7.44, 11.18
    nf.box((0.5 * (p3_u0 + p3_u1), 0.08, 0.5 * (p3_z0 + p3_z1)), (p3_u1 - p3_u0, 0.12, p3_z1 - p3_z0), p["mortar_base"])
    # Patches follow the window heads. The broad failed lower course breaks
    # up into slanted narrow tongues and isolated pockets along grout lines.
    # Positions are estimated from the two April 2021 side views.
    fronts = (
        (-17.0, 1.65, .91, .27), (-12.5, 1.81, 1.20, .10),
        (-6.5, 2.08, 1.42, -.18), (-1.3, 2.01, 1.24, .28),
        (5.0, 2.53, 1.14, -.30), (13.9, 2.68, 1.47, -.16),
    )
    cracks = ((-19.1, .27, 2.78, -.30), (-15.0, .10, 2.65, -.20),
              (-11.8, .23, 2.94, -.31), (-9.5, .14, 2.65, .24),
              (-6.5, .32, 2.43, -.31), (-3.9, .17, 2.86, -.21),
              (-2.0, .25, 3.09, .21), (1.5, .24, 2.61, -.35),
              (3.8, .19, 2.25, .33), (7.2, .32, 3.08, -.24),
              (11.3, .19, 2.68, -.42), (15.3, .36, 2.44, -.34),
              (17.6, .23, 3.12, -.18))

    def lost(u, h):
        edge = .14 * sin(u * 9.3) + .09 * cos(u * 4.1 + 2 * h)
        for x, w, rise, slope in fronts:
            d = abs(u - x - slope * h) / w
            if d < 1.0 + edge and h < rise * (1 - .52 * d**2) + edge + .22 * sin(4 * u):
                return True
        for x, w, top, slope in cracks:
            if h < top and abs(u - x - slope * h + .16 * sin(6 * h + x)) < w + edge * .6:
                return True
        return False

    cw_3, ch_3 = 0.24, 0.14
    nc_3 = int((p3_u1 - p3_u0) / cw_3)
    nr_3 = int((p3_z1 - p3_z0) / ch_3)
    tiles_cycle = (p["tile_a"], p["tile_b"], p["tile_a"], p["tile_c"])
    for r_i in range(nr_3):
        zc = p3_z0 + (r_i + 0.5) * ch_3
        t_mat = tiles_cycle[r_i % 4]
        run_start = None
        for c_i in range(nc_3 + 1):
            intact = False
            if c_i < nc_3:
                uc = p3_u0 + (c_i + 0.5) * cw_3
                intact = not lost(uc, zc - p3_z0)
                if not intact:
                    # Exposed adhesive ridges sit behind the remaining glaze.
                    stain = sin(uc * 3.28 + zc * 5.86) + .52 * cos(uc * 12 - zc)
                    if abs(stain) > .52:
                        tone = "mortar_stain" if stain > 0 else "mortar_damp"
                        nf.box((uc, .017, zc), (cw_3 - .006, .009, ch_3 - .005), p[tone])
            if intact and run_start is None:
                run_start = c_i
            elif not intact and run_start is not None:
                ua_r = p3_u0 + run_start * cw_3
                ub_r = p3_u0 + c_i * cw_3
                nf.box((0.5 * (ua_r + ub_r), -0.002, zc), (ub_r - ua_r - 0.006, 0.044, ch_3 - 0.012), t_mat)
                run_start = None
    nf.box((0.5 * (p3_u0 + p3_u1), -0.03, 11.22), (p3_u1 - p3_u0 + 0.10, 0.18, 0.10), p["precast_lt"])

    # 4F-9F Step-Back Upper Tiled Tower (`u in [-19.10, +20.05]`, `Z = 11.28..30.78 m`)
    t_u0, t_u1 = -19.10, 20.05
    t_z0, t_z1 = 11.28, 30.78
    upper_cols = (
        (-17.0, 1.35, 1),
        (-12.3, 3.25, 2),
        (-6.6, 3.25, 2),
        (-0.9, 3.25, 2),
        (5.4, 3.45, 3),
        (13.8, 3.45, 3),
    )
    win_rects_up = []
    rng_up = Random(404)
    for fl in range(6):
        zw0 = 12.26 + fl * 3.16
        zw1 = zw0 + 1.56
        for uc_w, ww_u, panes in upper_cols:
            win_rects_up.append((uc_w - 0.5 * ww_u, uc_w + 0.5 * ww_u, zw0, zw1))
            _pane(nf, uc_w, 0.50, zw0, ww_u - 0.04, 1.54, p["office_blue"][rng_up.randrange(4)])
            # Outer recessed aluminum window frame, sill, and visible multi-pane mullions
            nf.box((uc_w, 0.41, zw0 - 0.04), (ww_u + 0.12, 0.18, 0.08), p["precast_lt"])
            nf.box((uc_w, 0.44, zw1 - 0.03), (ww_u + 0.04, 0.12, 0.06), p["alloy"])
            nf.box((uc_w, 0.45, zw0 + 1.02), (ww_u, 0.10, 0.065), p["alloy"])
            for p_i in range(panes + 1):
                up_m = uc_w - 0.5 * ww_u + p_i * (ww_u / panes)
                nf.box((up_m, 0.45, 0.5 * (zw0 + zw1)), (0.068, 0.11, 1.56), p["alloy" if 0 < p_i < panes else "frame_dark"])
            if rng_up.random() < 0.38:
                _pane(nf, uc_w - 0.18 * ww_u, 0.56, zw0 + 0.06, ww_u * 0.46, 1.42, p["curtain_warm"])

    cw_u, ch_u = 0.30, 0.18
    nc_u = int((t_u1 - t_u0) / cw_u)
    nr_u = int((t_z1 - t_z0) / ch_u)
    patches_up = (
        # Prominent 4F L-shaped mortar patch below 2nd window column (seen in ZGC_04_facade & detail_03!)
        (-13.2, -11.4, 11.28, 11.88), (-12.3, -11.4, 11.88, 12.24),
        (-7.4, -6.1, 11.28, 11.78),
        (-1.8, -0.5, 11.28, 11.76),
        (-13.5, -12.4, 14.88, 15.36),
        (-5.8, -4.8, 18.02, 18.50),
        (4.8, 5.9, 14.85, 15.35),
        (-17.5, -16.5, 14.82, 15.28),
    )

    for r_i in range(nr_u):
        zc = t_z0 + (r_i + 0.5) * ch_u
        t_mat = tiles_cycle[(r_i + 1) % 4]
        m_start = None
        t_start = None
        for c_i in range(nc_u + 1):
            is_win = True
            is_patch = False
            if c_i < nc_u:
                uc = t_u0 + (c_i + 0.5) * cw_u
                is_win = any(wa <= uc <= wb and za_w <= zc <= zb_w for (wa, wb, za_w, zb_w) in win_rects_up)
                if not is_win:
                    is_patch = any(pa <= uc <= pb and za_p <= zc <= zb_p for (pa, pb, za_p, zb_p) in patches_up)
            has_mortar = (c_i < nc_u) and (not is_win)
            has_tile = has_mortar and (not is_patch)

            if has_mortar and m_start is None:
                m_start = c_i
            elif not has_mortar and m_start is not None:
                ua_m, ub_m = t_u0 + m_start * cw_u, t_u0 + c_i * cw_u
                nf.box((0.5 * (ua_m + ub_m), 0.42, zc), (ub_m - ua_m, 0.12, ch_u + 0.004), p["mortar_base"])
                m_start = None

            if has_tile and t_start is None:
                t_start = c_i
            elif not has_tile and t_start is not None:
                ua_t, ub_t = t_u0 + t_start * cw_u, t_u0 + c_i * cw_u
                nf.box((0.5 * (ua_t + ub_t), 0.348, zc), (ub_t - ua_t - 0.006, 0.024, ch_u - 0.012), t_mat)
                t_start = None

    ef = root.child((-261.3, -31.5, 0.0), pi * 0.5)
    ef.box((0.0, 0.15, 21.0), (28.6, 0.30, 19.50), p["tile_b"])
    for fl in range(6):
        _pane(ef, 10.5, -0.02, 12.26 + fl * 3.16, 1.50, 1.54, p["win_dark"][fl % 4])
    nf.box((0.45, 0.55, 30.90), (39.3, 0.55, 0.24), p["precast_lt"])


def _build_ac_residential_and_gate(root, p):
    """West Sector 12F Cream & Terracotta-Red AC Residential Slab + 2nd East Block + Gate.

    Primary 12F slab: `x in [-246.5, -209.5], y in [-29.0, -15.2], Z = 0.15..38.0 m`.
    Exposes its broad 3-column cream West End-Wall (`x = -246.5, y in [-29.0, -15.2]`)
    across `121°..136°` in `ZGC_04_facade` & `ZGC_detail_03`, leaving the sunny green
    courtyard gap at `136°..140°` right beside `"中国茶叶"` (`140°..158°`)!
    """
    rng = Random(204)
    floors = 12
    step = 3.08
    h = floors * step

    # Core backing + south L-wing
    root.box((-228.0, -22.1, 0.15 + h * 0.5), (36.2, 13.4, h - 0.10), p["interior_dark"])
    root.box((-220.0, -38.5, 0.15 + h * 0.5), (21.0, 19.5, h - 0.10), p["res_cream_dk"])
    for fl in range(floors):
        root.box((-228.0, -22.1, 0.15 + fl * step + 0.12), (36.5, 13.6, 0.22), p["floor_slab"])

    # 1. Cream-Yellow West End-Wall (`x = -246.5, y in [-29.0, -15.2]`, facing -X West, yaw = -pi/2)
    wf = root.child((-246.5, -22.1, 0.0), -pi * 0.5)
    w_span = 13.8
    col_u = (-4.1, 0.0, 3.9)
    win_w, win_h = 1.75, 1.56
    for fl in range(floors):
        zb = 0.15 + fl * step
        zw0 = zb + 0.88
        wf.box((0.0, 0.08, zb + 0.44), (w_span, 0.20, 0.86), p["res_cream"])
        top_z = zw0 + win_h
        top_h = (zb + step) - top_z
        wf.box((0.0, 0.08, top_z + top_h * 0.5), (w_span, 0.20, top_h - 0.02), p["res_cream"])
        wf.box((0.0, -0.015, zb + step - 0.02), (w_span, 0.03, 0.03), p["res_cream_dk"])

    for pu, pw in ((-5.95, 1.95), (-2.05, 2.35), (1.95, 2.15), (5.85, 2.15)):
        wf.box((pu, 0.09, 0.15 + h * 0.5), (pw, 0.18, h - 0.02), p["res_cream"])
    wf.box((-6.55, 0.05, 0.15 + h * 0.5), (0.72, 0.22, h), p["res_red"])
    for v_seam in (-5.1, -2.05, 1.95, 5.0):
        wf.box((v_seam, -0.015, 0.15 + h * 0.5), (0.035, 0.03, h), p["res_cream_dk"])

    for fl in range(floors):
        zw0 = 0.15 + fl * step + 0.88
        for c_idx, uc in enumerate(col_u):
            _pane(wf, uc, 0.16, zw0, win_w, win_h, p["win_dark"][(fl + c_idx) % 4])
            wf.box((uc, 0.04, zw0 - 0.04), (win_w + 0.14, 0.22, 0.08), p["precast_lt"])
            wf.box((uc, 0.11, zw0 + win_h * 0.5), (0.06, 0.10, win_h), p["frame_dark"])
            wf.box((uc, 0.11, zw0 + win_h * 0.68), (win_w, 0.09, 0.055), p["frame_dark"])
            if rng.random() < 0.36:
                _pane(wf, uc + 0.36, 0.22, zw0 + 0.05, win_w * 0.45, win_h - 0.10, p["curtain_warm"])
            if fl <= 3 or (fl == 4 and c_idx == 2):
                _security_grille(wf, p, uc, -0.02, zw0, win_w, win_h)
            if (fl + c_idx * 2) % 4 != 3:
                du_ac = -0.44 if ((fl + c_idx) % 2 == 0) else 0.44
                dz_ac = zw0 - 0.66 if (fl > 0 or c_idx != 1) else zw0 + 0.15
                _ac_unit(wf, p, uc + du_ac, -0.02, dz_ac, rng)
                if fl in (3, 6, 9) and c_idx == 1:
                    _ac_unit(wf, p, uc - du_ac - 0.12, -0.02, zw0 - 0.66, rng)

    # Blue municipal building number plate on 2F south-west corner (`ZGC_detail_03`!)
    wf.box((5.65, -0.04, 5.15), (0.86, 0.04, 0.54), p["sign_blue"])
    wf.text_3d("16号楼", (5.65, -0.07, 5.15), 0.24, p["sign_white"], local_yaw=0.0, max_width=0.74, depth=0.02)

    # 2. North Main Facade (`y = -15.2, x in [-246.5, -209.5]`, facing +Y North, yaw = pi)
    rnf = root.child((-228.0, -15.2, 0.0), pi)
    rn_span = 37.0
    n_bays_r = 7
    bay_w = rn_span / n_bays_r
    for b_i in range(n_bays_r):
        ub = -0.5 * rn_span + (b_i + 0.5) * bay_w
        is_balcony = (b_i % 2 == 0)
        rnf.box((ub - 0.5 * bay_w, 0.06, 0.15 + h * 0.5), (0.92, 0.24, h), p["res_red"])
        for fl in range(floors):
            zb = 0.15 + fl * step
            if is_balcony and fl >= 1:
                rnf.box((ub, -0.26, zb + 0.50), (bay_w - 0.90, 0.56, 0.96),
                        p["res_red_dk" if b_i == 6 else "balcony_white"])
                _pane(rnf, ub, -0.52, zb + 1.00, bay_w - 1.02, step - 1.12, p["win_dark"][(fl + b_i) % 4])
                for m_b in (-1.0, 0.0, 1.0):
                    rnf.box((ub + m_b * (bay_w - 1.02) * 0.33, -0.54, zb + 1.94),
                            (0.06, 0.08, step - 1.10), p["balcony_white"])
                rnf.box((ub, -0.28, zb + step - 0.06), (bay_w - 0.86, 0.60, 0.12), p["balcony_white"])
            else:
                rnf.box((ub, 0.08, zb + 0.46), (bay_w - 0.90, 0.20, 0.90), p["res_red"])
                rnf.box((ub, 0.08, zb + step - 0.29), (bay_w - 0.90, 0.20, 0.56), p["res_red"])
                _pane(rnf, ub, 0.16, zb + 0.92, bay_w - 1.50, 1.58, p["win_dark"][(fl + b_i) % 4])
                if fl >= 1 and (fl + b_i) % 2 == 0:
                    _ac_unit(rnf, p, ub + 0.72, -0.02, zb + 0.24, rng)
    rnf.box((0.5 * rn_span - 0.45, 0.06, 0.15 + h * 0.5), (0.90, 0.24, h), p["res_red"])
    root.box((-228.0, -22.1, 0.15 + h + 0.18), (37.4, 14.4, 0.34), p["precast_lt"])
    root.box((-239.5, -21.2, 0.15 + h + 1.60), (8.2, 6.6, 2.65), p["res_cream"])
    root.box((-239.5, -21.2, 0.15 + h + 3.00), (8.7, 7.0, 0.22), p["res_red"])

    # 3. Second Stepped 11F Residential Block further East (`x in [-203.0, -172.0]`, ZGC_04_facade far-left!)
    _midrise_block(root, p, -187.5, -23.5, 31.0, 15.5, 11, "win_dark", "res_cream", base=0.15, step=3.05, seed=55)
    root.box((-199.5, -22.0, 0.15 + 11 * 3.05 + 1.4), (6.5, 6.0, 2.4), p["res_cream"])

    # 4. Gated Courtyard Entrance, Guard Booth (`门卫岗亭`) & Overhead Utility Pipe Frame
    for py in (-28.2, -23.8, -19.5, -15.4):
        root.cylinder((-247.45, py, 0.15), (-247.45, py, 4.30), 0.065, p["iron_rust"], 8)
        root.beam((-246.5, py, 4.27), (-247.6, py, 4.27), 0.09, 0.09, p["iron_rust"])
    root.cylinder((-247.42, -28.8, 4.37), (-247.42, -15.0, 4.37), 0.115, p["alloy"], 10)
    root.beam((-247.45, -17.2, 4.27), (-258.1, -17.2, 4.27), 0.10, 0.12, p["iron_rust"])
    root.cylinder((-257.4, -17.2, 0.15), (-257.4, -17.2, 4.27), 0.07, p["iron_rust"], 8)

    gb = root.child((-243.8, -11.8, 0.15), pi)
    gb.box((0.0, 0.0, 0.52), (2.50, 2.20, 1.04), p["res_cream"])
    gb.box((0.0, 0.0, 1.72), (2.30, 2.00, 1.36), p["shop_glass"])
    for sx in (-1.15, 1.15):
        for sy in (-0.98, 0.98):
            gb.box((sx, sy, 1.45), (0.16, 0.16, 2.86), p["res_cream"])
    gb.box((0.0, 0.0, 2.48), (2.90, 2.60, 0.18), p["cream_portal"])
    gb.box((0.0, 0.0, 2.60), (2.70, 2.40, 0.08), p["res_red"])
    _ac_unit(gb, p, -0.35, -0.15, 2.64, rng)

    ec = root.child((-237.6, -13.8, 0.0), pi)
    ec.box((0.0, -0.55, 4.05), (9.00, 2.35, 0.72), p["alloy"])
    ec.box((-3.0, -0.60, 4.05), (3.00, 2.45, 0.76), p["tea_red"])
    ec.text_3d("知春路16号院", (1.20, -1.75, 4.05), 0.42, p["frame_dark"], local_yaw=0.0, max_width=5.2, depth=0.03)
    for px_c in (-4.0, 4.0):
        ec.box((px_c, -1.52, 1.95), (0.34, 0.34, 3.60), p["rustic_stone"])

    # Blue community bulletin board (`宣传栏`) & wrought-iron courtyard fence (`y = -11.4`)
    root.box((-248.2, -11.4, 1.45), (2.10, 0.12, 1.22), p["sign_blue"])
    root.box((-248.2, -11.4, 2.10), (2.26, 0.24, 0.10), p["alloy"])
    for fx in (-249.1, -247.3):
        root.cylinder((fx, -11.4, 0.15), (fx, -11.4, 2.08), 0.045, p["alloy"], 8)
    for k in range(16):
        xk = -257.6 + k * 0.48
        root.box((xk, -12.1, 0.82), (0.03, 0.03, 1.32), p["frame_dark"])
    root.box((-254.0, -12.1, 1.42), (7.4, 0.05, 0.05), p["frame_dark"])

    # 5. Rear Ochre Courtyard Building & West Background Context Block
    _midrise_block(root, p, -254.5, -51.0, 26.0, 17.0, 8, "win_dark", "ochre_rear", base=0.15, step=3.20, seed=51)
    _midrise_block(root, p, -326.0, -30.0, 42.0, 25.0, 9, "win_dark", "res_cream", base=0.15, step=3.30, seed=52)


def build_blocks(ir, root):
    """Assemble both separated Zhichun Road sectors in the caller's TransformScope."""
    p = _palette(ir)
    _build_east_viaduct_sector(root, p)
    _build_peeling_tile_building(root, p)
    _build_ac_residential_and_gate(root, p)
