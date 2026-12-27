"""Zhichun Road Line 13 viaduct portal walls & south aging residential-retail blocks.

Authored in local metric ENU coordinates relative to `origin = (-10519.5, 7159.9, 0.0)`:
  +X = East (along Zhichun Rd view axis in `Main` and `Offset`)
  +Y = North (left of `Main`), -Y = South (right of `Main`), +Z = Up

Two spatially separated reference sectors (no hard-glued facades across `x in [-192, -46]`):
  1. East Viaduct Sector (`x in [-44.5, +156.0]`, `ZGC_04_axis`):
     - Two-tier stepped precast concrete south retaining wall (`x in [-35.0, +24.3]`,
       `y in [-16.0, -7.24]`) with `Z = 4.10 m` winter-tree planter terrace, upper
       parapet & corner white picket railing, and set-back south terrace office block.
     - Sunlit eastern post-bridge rising underpass portal walls and flanking mid-rise
       urban blocks (`x in [+68.0, +155.0]`), keeping `y in [-7.2, +24.5]` open.
  2. West Old-Building Sector (`x in [-344.0, -195.0]`, `ZGC_04_facade` & `ZGC_detail_03`):
     - 9F aging off-white ceramic-tile mixed building (`x in [-285.0, -242.2]`,
       `y in [-45.0, -12.6]`) with rounded 1F-3F NE corner, run-length 3D peeling
       tile courses exposing recessed 24 mm dark grey-brown cement mortar patches,
       crimson-red `"中国茶叶"` storefront, cream-stone lobby portal with cantilevered
       steel-and-glass rain canopy, and clipped courtyard boxwood hedge (`y <= -7.05`).
     - 12F cream-yellow & terracotta-red residential slab (`x in [-234.0, -196.0]`,
       `y in [-52.0, -14.2]`) with enclosed North balconies, dozens of 3D split-AC
       condenser units (`外挂机`) on brackets, overhead utility pipe frame, and gated
       courtyard security booth (`门卫岗亭`) between the two buildings.
"""

from math import cos, pi, sin
from random import Random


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
        # Precast retaining walls, stone curbs & earth
        "precast_lt": make("precast_lt", "#bcbdb8", rough=0.74),
        "precast_mid": make("precast_mid", "#a3a5a0", rough=0.77),
        "precast_joint": make("precast_joint", "#747672", rough=0.82),
        "portal_sunlit": make("portal_sunlit", "#d4d5cf", rough=0.68),
        "granite_curb": make("granite_curb", "#7c7b76", rough=0.76),
        "rustic_stone": make("rustic_stone", "#8b8880", rough=0.80),
        "winter_soil": make("winter_soil", "#544a3e", rough=0.92),
        "hedge_dark": make("hedge_dark", "#2a4228", kind="leaf", rough=0.75),
        "hedge_top": make("hedge_top", "#3a5632", kind="leaf", rough=0.72),
        # Aging ceramic tile courses & exposed recessed cement-mortar substrate
        "tile_a": make("tile_a", "#d4d3cd", rough=0.47),
        "tile_b": make("tile_b", "#cbc9c2", rough=0.50),
        "tile_c": make("tile_c", "#c2c0b8", rough=0.53),
        "mortar_base": make("mortar_base", "#55534d", rough=0.88),
        "mortar_damp": make("mortar_damp", "#46443f", rough=0.90),
        # Residential cream precast, terracotta red brick & background masonry
        "res_cream": make("res_cream", "#cfc29f", rough=0.71),
        "res_cream_dk": make("res_cream_dk", "#bfb18e", rough=0.74),
        "res_red": make("res_red", "#944535", rough=0.73),
        "res_red_dk": make("res_red_dk", "#783629", rough=0.76),
        "balcony_white": make("balcony_white", "#d6d7d2", rough=0.52),
        "cream_portal": make("cream_portal", "#d7d0c0", rough=0.63),
        "ochre_rear": make("ochre_rear", "#c9b382", rough=0.73),
        "inst_stone": make("inst_stone", "#c2bcb0", rough=0.69),
        # Interior backing, wood shelves & curtains
        "interior_dark": make("interior_dark", "#21252b", rough=0.84),
        "floor_slab": make("floor_slab", "#3a3e45", rough=0.76),
        "tea_wood": make("tea_wood", "#6f4e37", rough=0.62),
        "tea_tin": make("tea_tin", "#d8c38a", rough=0.44, metal=0.25),
        "curtain_warm": make("curtain_warm", "#aba392", rough=0.79),
        # Metals, window frames, utility pipes & AC condensers
        "frame_dark": make("frame_dark", "#32353a", "metal", 0.44, 0.45),
        "iron_rust": make("iron_rust", "#3e3b38", "metal", 0.54, 0.42),
        "alloy": make("alloy", "#a6abae", "metal", 0.34, 0.62),
        "rail_white": make("rail_white", "#dcdfd9", "paint", 0.36, 0.18),
        "ac_body_a": make("ac_body_a", "#d6d4cc", "paint", 0.45, 0.16),
        "ac_body_b": make("ac_body_b", "#c5c3ba", "paint", 0.49, 0.18),
        "ac_fan": make("ac_fan", "#27292d", "metal", 0.52, 0.36),
        # Storefront signage & lamps
        "tea_red": make("tea_red", "#9d2326", "paint", 0.37, 0.08),
        "tea_gold": make("tea_gold", "#e5bc63", "metal", 0.30, 0.50, emit=0.14),
        "sign_blue": make("sign_blue", "#1f4c82", "paint", 0.38, 0.10),
        "sign_white": make("sign_white", "#eae7de", "plain", 0.34, 0.0, emit=0.24),
        "warm_lamp": make("warm_lamp", "#f5e1b5", "plain", 0.35, 0.0, emit=0.85),
        # Glazing
        "shop_glass": make("shop_glass", "#89abb2", "glass", 0.11, 0.06),
        "canopy_glass": make("canopy_glass", "#9dbbc0", "glass", 0.14, 0.06),
    }
    for key, tones in (
        ("win_dark", ("#38454f", "#41505b", "#475661", "#344049")),
        ("office_blue", ("#4d677a", "#587488", "#516d80", "#465f70")),
    ):
        p[key] = [
            make(f"{key}_{i}", c, "facade_glass", 0.15 + 0.02 * i, 0.32)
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

    # Two dark-iron wall mounting L-brackets
    for sgn in (-0.31, 0.31):
        scope.box((u + sgn, y_wall - 0.02, z_bot + 0.18), (0.04, 0.04, 0.42), p["iron_rust"])
        scope.box((u + sgn, yc, z_bot - 0.02), (0.04, d + 0.08, 0.04), p["iron_rust"])

    # Main sheet-metal condenser housing + top lip
    scope.box((u, yc, zc), (w, d, h), body_m)
    scope.box((u, yc, z_bot + h + 0.015), (w + 0.02, d + 0.02, 0.03), p["alloy"])

    # Recessed dark circular fan shroud on left + grille bars + refrigerant hose stub on right
    fan_u = u - 0.14
    y_front = yc - d * 0.5
    scope.cylinder((fan_u, y_front + 0.01, zc), (fan_u, y_front - 0.018, zc), 0.21, p["ac_fan"], 14)
    for g_i in (-0.11, 0.0, 0.11):
        scope.box((fan_u, y_front - 0.022, zc + g_i), (0.38, 0.012, 0.018), p["alloy"])
    scope.box((u + 0.27, y_front - 0.008, zc), (0.18, 0.015, 0.42), p["precast_mid"])
    scope.beam((u + 0.42, yc + 0.04, zc - 0.08), (u + 0.52, y_wall, zc + 0.22), 0.045, 0.045, p["iron_rust"])


def _midrise_block(root, p, x, y, w, d, floors, skin, wall_key, *, base=0.15, step=3.55, seed=0):
    """Clean background/portal mid-rise block with recessed dark core and non-coplanar glass."""
    rng = Random(seed)
    h = floors * step
    blk = root.child((x, y, base))
    blk.box((0.0, 0.0, h * 0.5), (max(2.0, w - 0.60), max(2.0, d - 0.60), h - 0.08), p["interior_dark"])
    for fl in range(0, floors, 2):
        blk.box((0.0, 0.0, fl * step + 0.12), (max(2.2, w - 0.30), max(2.2, d - 0.30), 0.22), p["floor_slab"])

    sides = ((0.0, -d * 0.5, w), (w * 0.5, 0.0, d), (0.0, d * 0.5, w), (-w * 0.5, 0.0, d))
    for face, (dx, dy, span) in enumerate(sides):
        side = blk.child((dx, dy, 0.0), face * pi * 0.5)
        n = max(3, round(span / 3.6))
        mod = span / n
        win_w = mod * 0.58
        pier_w = mod - win_w
        z0, win_h = 0.88, step - 1.52
        for fl in range(floors):
            zb = fl * step
            side.box((0.0, 0.08, zb + z0 * 0.5), (span, 0.20, z0), p[wall_key])
            zt = zb + z0 + win_h
            th = (fl + 1) * step - zt
            side.box((0.0, 0.08, zt + th * 0.5), (span, 0.20, th), p[wall_key])
        for j in range(n + 1):
            px = -span * 0.5 + (pier_w * 0.25 if j == 0 else (span - pier_w * 0.25 if j == n else j * mod))
            pw = pier_w * 0.5 if j in (0, n) else pier_w
            side.box((px, 0.09, h * 0.5), (pw, 0.18, h - 0.02), p[wall_key])
        for j in range(n):
            uc = (j + 0.5) * mod - span * 0.5
            for fl in range(floors):
                _pane(side, uc, 0.16, fl * step + z0, win_w - 0.02, win_h, p[skin][rng.randrange(4)])
    blk.box((0.0, 0.0, h + 0.16), (w + 0.34, d + 0.34, 0.32), p["precast_lt"])
    blk.box((0.05 * w, -0.05 * d, h + 1.15), (w * 0.45, d * 0.42, 1.70), p["precast_mid"])


def _build_east_viaduct_sector(root, p):
    """East Viaduct Sector (`x in [-44.0, +155.0]`, `ZGC_04_axis`).

    Exclusions strictly honored:
      - `y in [-7.2, +24.5]` completely clear of `blocks.py` geometry.
      - `landmark.py` zone `x in [+22.0, +64.0], y in [-30.0, +48.0]` clear except the
        south retaining wall right up to `x = +24.3` (`y in [-16.0, -7.24]`) as specified
        to meet `landmark.py`'s station entrance stairs at `x = +24.5`.
    """
    # -------------------------------------------------------------------------
    # 1. Foreground South Two-Tier Stepped Precast Concrete Retaining Wall
    #    (x in [-35.0, +24.3], y in [-16.0, -7.22], Z = 0.15..5.55 m)
    # -------------------------------------------------------------------------
    wx0, wx1 = -35.0, 24.3
    wxm, wlen = 0.5 * (wx0 + wx1), wx1 - wx0  # -5.35, 59.3 m

    # Tier-1 roadside precast retaining wall (front face at y = -7.28, coping lip at y = -7.21)
    root.box((wxm, -7.52, 2.04), (wlen, 0.48, 3.82), p["precast_lt"])
    # Vertical recessed expansion joints & pilaster panels every ~3.12 m (matching ZGC_04_axis right!)
    n_bays = 19
    db = wlen / n_bays
    for k in range(n_bays + 1):
        xk = wx0 + k * db
        root.box((xk, -7.265, 2.02), (0.075, 0.04, 3.74), p["precast_joint"])
        if 0 < k < n_bays:
            # Subtle precast panel face relief
            root.box((xk - 0.5 * db, -7.27, 2.02), (db - 0.16, 0.025, 3.66), p["precast_lt" if k % 2 else "portal_sunlit"])
    # Projecting precast horizontal coping ledge (top at Z = 4.10 m, y in [-7.66, -7.21])
    root.box((wxm, -7.435, 4.02), (wlen + 0.06, 0.45, 0.16), p["portal_sunlit"])
    root.box((wxm, -7.28, 0.25), (wlen, 0.12, 0.22), p["granite_curb"])

    # Tier-1 Upper Winter Soil / Planter Bench at Z = 4.10 m (y in [-10.65, -7.45])
    # Supports corridor.py's bare winter branching tree at (x = +18.2, y = -9.0, Z = 4.10 m)!
    root.box((wxm, -9.05, 2.12), (wlen, 3.20, 3.96), p["winter_soil"])

    # Tier-2 Set-Back Upper Concrete Parapet Wall (y = -10.65, Z = 4.10..5.48 m)
    # Rises slightly eastward matching the upper concrete parapet behind the tree in ZGC_04_axis!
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
    # Clearly visible right next to the winter tree trunk & yellow girder in ZGC_04_axis!
    for rx, ry, rlen, rot in ((22.3, -7.36, 3.75, 0.0), (24.18, -8.95, 3.15, pi * 0.5)):
        r_sc = root.child((rx, ry, 4.10), rot)
        r_sc.box((0.0, 0.0, 0.96), (rlen, 0.05, 0.05), p["rail_white"])
        r_sc.box((0.0, 0.0, 0.14), (rlen, 0.04, 0.04), p["rail_white"])
        bars = max(3, int(rlen / 0.16))
        for b_i in range(bars + 1):
            bx = -0.5 * rlen + b_i * (rlen / bars)
            r_sc.box((bx, 0.0, 0.54), (0.026, 0.026, 0.86), p["rail_white"])

    # East abutment cheek closing the retaining wall cleanly at x = +24.28 next to station stairs
    root.box((24.22, -11.6, 2.15), (0.16, 8.70, 4.00), p["precast_mid"])

    # Upper south terrace ground pad (x in [-35.0, +21.5], y in [-46.0, -10.8], Z_top = 4.95 m)
    root.box((-6.75, -28.4, 2.52), (56.5, 35.2, 4.86), p["precast_mid"])
    # Set-back 6F institutional/office building on upper south terrace (x in [-28.0, +18.0], y in [-42.0, -17.0])
    _midrise_block(root, p, -5.0, -29.5, 45.0, 24.0, 6, "win_dark", "inst_stone", base=4.95, step=3.52, seed=11)

    # North-west background urban blocks before viaduct (x in [-36.0, +18.0], y in [+26.5, +56.0])
    _midrise_block(root, p, -9.0, 41.0, 52.0, 27.0, 8, "office_blue", "inst_stone", base=0.15, step=3.65, seed=14)

    # -------------------------------------------------------------------------
    # 2. Sunlit Post-Bridge Eastern Rising Portal Walls & Mid-Rise Flanking Blocks
    #    (x in [+68.0, +155.0], seen in bright sunlight through the twin viaduct portal!)
    # -------------------------------------------------------------------------
    # South sunlit portal retaining wall & upper railing (y in [-12.0, -7.28], x in [+68.0, +154.0])
    ep_x0, ep_x1 = 68.0, 154.0
    ep_xm, ep_len = 0.5 * (ep_x0 + ep_x1), ep_x1 - ep_x0
    root.box((ep_xm, -9.65, 2.05), (ep_len, 4.65, 4.50), p["portal_sunlit"])
    root.box((ep_xm, -7.42, 4.36), (ep_len + 0.1, 0.36, 0.16), p["precast_lt"])
    for k in range(22):
        xk = ep_x0 + k * (ep_len / 21.0)
        root.box((xk, -7.30, 2.05), (0.08, 0.05, 4.40), p["precast_joint"])
        root.box((xk, -7.42, 4.88), (0.05, 0.05, 0.92), p["iron_rust"])
    root.box((ep_xm, -7.42, 5.32), (ep_len, 0.05, 0.05), p["iron_rust"])

    # North sunlit underpass exit retaining wall (y in [+24.65, +28.5], x in [+68.0, +154.0])
    root.box((ep_xm, 26.5, 1.85), (ep_len, 3.60, 4.75), p["portal_sunlit"])
    root.box((ep_xm, 24.75, 4.28), (ep_len, 0.34, 0.16), p["precast_lt"])

    # Sunlit mid-rise blocks framing the distant eastern Zhichun Road corridor
    _midrise_block(root, p, 96.0, -24.5, 44.0, 23.0, 7, "office_blue", "portal_sunlit", base=4.25, step=3.60, seed=21)
    _midrise_block(root, p, 138.0, -25.5, 32.0, 24.0, 10, "win_dark", "inst_stone", base=4.25, step=3.65, seed=22)
    _midrise_block(root, p, 98.0, 42.0, 46.0, 25.0, 9, "office_blue", "inst_stone", base=0.15, step=3.70, seed=23)
    _midrise_block(root, p, 140.0, 43.0, 30.0, 26.0, 12, "office_blue", "portal_sunlit", base=0.15, step=3.70, seed=24)


def _build_peeling_tile_building(root, p):
    """West Sector 9F Aging Off-White Ceramic-Tile Mixed Building (`ZGC_04_facade` & `ZGC_detail_03`).

    Footprint: `x in [-285.0, -242.3], y in [-45.0, -12.35], Z = 0.15..31.0 m`.
    Features:
      - Low rusticated stone curb & dense clipped boxwood hedge along `y in [-8.05, -7.08]`.
      - Rounded NE 1F-3F podium corner (`x ≈ -244.4, y ≈ -14.9, R = 2.10 m`), stepping back
        cleanly at `Z = 11.35 m` to the 4F-9F main tiled tower (`x in [-284.6, -245.4]`).
      - True 3D run-length ceramic tile courses (`24 mm` proud of dark grey-brown cement
        mortar substrate) with stepped jagged decay patches over 3F spandrels & 4F-7F sills.
      - 1F crimson-red `"中国茶叶"` storefront with gold North-facing 3D calligraphy & interior
        tea shelves; center-right cream-stone portal with cantilevered steel-and-glass rain canopy.
    """
    # -------------------------------------------------------------------------
    # 1. Courtyard Apron Pad & Clipped Boxwood Hedge (`y in [-8.05, -7.08]`, strictly < -6.8!)
    # -------------------------------------------------------------------------
    hx0, hx1 = -284.5, -242.4
    hxm, hlen = 0.5 * (hx0 + hx1), hx1 - hx0
    # Rusticated 3-course stone block low retaining curb (Z = 0.15..0.52 m)
    root.box((hxm, -7.56, 0.335), (hlen, 0.94, 0.37), p["rustic_stone"])
    for k in range(28):
        root.box((hx0 + 0.75 + k * 1.50, -7.09, 0.335), (0.04, 0.03, 0.36), p["precast_joint"])
    # Clipped flat-top evergreen boxwood hedge (Z = 0.52..1.32 m)
    root.box((hxm, -7.56, 0.90), (hlen - 0.16, 0.84, 0.76), p["hedge_dark"])
    for k in range(34):
        xk = hx0 + 0.65 + k * 1.22
        root.box((xk, -7.56 + (k % 2 - 0.5) * 0.06, 1.28), (1.10, 0.78, 0.10), p["hedge_top"])

    # -------------------------------------------------------------------------
    # 2. Core Backing Mass & Rounded NE 1F-3F Podium Corner (`Z = 0.15..11.35 m`)
    # -------------------------------------------------------------------------
    # Deep rear building core (`y in [-44.5, -16.2]`)
    root.box((-265.0, -30.2, 15.55), (39.2, 28.2, 30.80), p["tile_b"])
    # Dark interior backing behind North facade windows (y in [-16.2, -13.35])
    root.box((-265.0, -14.8, 15.55), (38.6, 2.60, 30.60), p["interior_dark"])
    for fl in range(1, 9):
        root.box((-265.0, -14.6, 0.15 + fl * 3.42), (38.8, 2.75, 0.24), p["floor_slab"])

    # Rounded cylindrical NE corner for 1F-3F podium (center (-244.45, -14.90), R = 2.10 m)
    # Sweeps smoothly from North face (y = -12.80) around to East courtyard flank (x = -242.35)!
    rcx, rcy, rr = -244.45, -14.90, 2.10
    root.cylinder((rcx, rcy, 0.15), (rcx, rcy, 4.95), rr - 0.14, p["interior_dark"], 20)
    root.cylinder((rcx, rcy, 7.52), (rcx, rcy, 11.35), rr - 0.03, p["mortar_base"], 20)
    # Curved white tile courses on 3F NE rounded corner (Z = 7.55..11.25 m)
    for row_z in range(14):
        zc = 7.66 + row_z * 0.26
        t_mat = p["tile_a"] if row_z % 3 else p["tile_b"]
        root.cylinder((rcx, rcy, zc - 0.11), (rcx, rcy, zc + 0.11), rr, t_mat, 20)
    root.cylinder((rcx, rcy, 11.26), (rcx, rcy, 11.42), rr + 0.06, p["precast_lt"], 20)

    # Curved 1F crimson-red tea signboard & 2F curved casement window around the NE corner
    n_arc = 7
    for a_i in range(n_arc):
        th0 = (a_i / n_arc) * (pi * 0.5)
        th1 = ((a_i + 1) / n_arc) * (pi * 0.5)
        x0, y0 = rcx + rr * sin(th0), rcy + rr * cos(th0)
        x1, y1 = rcx + rr * sin(th1), rcy + rr * cos(th1)
        root.quad((x1, y1, 0.65), (x0, y0, 0.65), (x0, y0, 3.48), (x1, y1, 3.48), p["shop_glass"])
        root.quad((x1, y1, 3.55), (x0, y0, 3.55), (x0, y0, 4.66), (x1, y1, 4.66), p["tea_red"])
        root.quad((x1, y1, 5.05), (x0, y0, 5.05), (x0, y0, 7.45), (x1, y1, 7.45), p["win_dark"][a_i % 4])
        root.beam((x0, y0, 3.52), (x1, y1, 3.52), 0.12, 0.08, p["alloy"])
        root.beam((x0, y0, 4.68), (x1, y1, 4.68), 0.14, 0.09, p["alloy"])
        root.beam((x0, y0, 7.48), (x1, y1, 7.48), 0.14, 0.10, p["frame_dark"])
    # East flank return of 1F-3F podium facing courtyard (x = -242.35, y in [-38.0, -14.9])
    root.box((-243.4, -26.5, 5.75), (2.10, 23.2, 11.20), p["tile_b"])

    # -------------------------------------------------------------------------
    # 3. North Facade Scope (facing +Y North toward Zhichun Rd: yaw = pi)
    #    Origin at (-264.7, -12.80, 0.0): local +X points West (-X_world)!
    #    Wait: with yaw = pi, local +X -> -X_world (West, RIGHT in Facade view!),
    #          local -X -> +X_world (East, LEFT in Facade view!),
    #          local -Y -> +Y_world (North, OUTWARD toward camera!).
    # -------------------------------------------------------------------------
    nf = root.child((-264.7, -12.80, 0.0), pi)
    # Check world X mapping: world_x = -264.7 - u!
    #   u = -20.25 -> world_x = -244.45 (meets curved NE corner!)
    #   u = -19.30 -> world_x = -245.40 (east edge of 4F-9F step-back tower!)
    #   u = +19.90 -> world_x = -284.60 (west edge of building!)

    # ---- A. Ground Floor & 2F Commercial Podium (`Z = 0.15..7.52 m`) ----
    # Left Bay (East, u in [-20.25, -6.80] -> world_x in [-257.9, -244.45]): "中国茶叶" Tea Shop!
    tea_u0, tea_u1 = -20.25, -6.80
    tea_um, tea_w = 0.5 * (tea_u0 + tea_u1), tea_u1 - tea_u0  # -13.525, 13.45 m
    nf.box((tea_um, 0.22, 0.40), (tea_w, 0.38, 0.50), p["granite_curb"])
    _pane(nf, tea_um, 0.16, 0.65, tea_w - 0.30, 2.84, p["shop_glass"])
    for m_k in range(7):
        uk = tea_u0 + 0.15 + m_k * ((tea_w - 0.30) / 6.0)
        nf.box((uk, 0.12, 2.07), (0.07, 0.12, 2.86), p["frame_dark"])
    # Interior wooden tea-canister shelves & warm shop ceiling visible through clear glass!
    nf.box((tea_um, 1.45, 3.35), (tea_w - 0.8, 2.2, 0.08), p["warm_lamp"])
    for sh_u in (-17.5, -13.5, -9.6):
        nf.box((sh_u, 2.15, 1.75), (3.10, 0.36, 2.55), p["tea_wood"])
        for r_t in range(4):
            zt = 0.85 + r_t * 0.54
            nf.box((sh_u, 1.94, zt), (2.92, 0.08, 0.05), p["tea_wood"])
            for c_t in range(5):
                nf.box((sh_u - 1.12 + c_t * 0.56, 1.98, zt + 0.18), (0.26, 0.18, 0.28), p["tea_tin"])

    # Crimson-red `"中国茶叶"` signboard cassette (Z = 3.52..4.68 m) — local_yaw=0 in yaw=pi faces +Y North!
    nf.box((tea_um, -0.04, 4.10), (tea_w, 0.24, 1.16), p["tea_red"])
    for zb in (3.50, 4.70):
        nf.box((tea_um, -0.10, zb), (tea_w + 0.08, 0.34, 0.08), p["alloy"])
    nf.text_3d("中国茶叶", (tea_um + 0.25, -0.18, 4.10), 0.72, p["tea_gold"], local_yaw=0.0, max_width=6.2, depth=0.045)
    nf.text_3d("中茶茗品", (tea_u0 + 2.15, -0.17, 4.08), 0.34, p["tea_gold"], local_yaw=0.0, max_width=2.8, depth=0.03)
    nf.text_3d("普洱白茶", (tea_u1 - 2.15, -0.17, 4.08), 0.34, p["tea_gold"], local_yaw=0.0, max_width=2.8, depth=0.03)

    # Center-Right Bay (u in [-6.80, +8.80] -> world_x in [-273.5, -257.9]):
    # Projecting Cream-Stone Portal Frame & Cantilevered Steel-and-Glass Flat Rain Canopy (Z = 3.85 m)!
    pt_u0, pt_u1 = -6.80, 8.80
    pt_um, pt_w = 0.5 * (pt_u0 + pt_u1), pt_u1 - pt_u0  # +1.00, 15.60 m
    # Top cream-stone lintel & flanking stone piers projecting 0.42 m outward (to y = -0.42)
    nf.box((pt_um, -0.18, 4.40), (pt_w, 0.48, 1.32), p["cream_portal"])
    for s_end in (pt_u0 + 0.85, pt_u1 - 0.85):
        nf.box((s_end, -0.18, 1.95), (1.70, 0.48, 3.60), p["cream_portal"])
    # Recessed dark-framed 4-bay glass office lobby inside the cream portal
    _pane(nf, pt_um, 0.28, 0.20, pt_w - 3.40, 3.52, p["shop_glass"])
    nf.box((pt_um, 1.55, 3.58), (pt_w - 3.80, 2.10, 0.08), p["warm_lamp"])
    for d_i in range(5):
        ud = (pt_u0 + 1.70) + d_i * ((pt_w - 3.40) / 4.0)
        nf.box((ud, 0.22, 1.96), (0.09, 0.16, 3.55), p["frame_dark"])
    nf.box((pt_um, 0.22, 2.72), (pt_w - 3.40, 0.14, 0.09), p["frame_dark"])

    # Cantilevered Steel-and-Glass Flat Rain Canopy at Z = 3.84 m (overhanging 1.85 m to y = -2.10!)
    can_w = pt_w - 1.60
    nf.box((pt_um, -1.18, 3.84), (can_w, 1.84, 0.04), p["canopy_glass"])
    nf.box((pt_um, -2.10, 3.84), (can_w + 0.12, 0.10, 0.13), p["frame_dark"])
    for s_c in (-1.0, 1.0):
        nf.box((pt_um + s_c * can_w * 0.5, -1.18, 3.84), (0.09, 1.86, 0.12), p["frame_dark"])
    for b_k in range(5):
        ub = pt_um + (b_k - 2) * (can_w / 4.2)
        nf.box((ub, -1.15, 3.79), (0.07, 1.78, 0.08), p["frame_dark"])
        nf.beam((ub, -0.38, 4.32), (ub, -1.85, 3.88), 0.03, 0.03, p["alloy"])

    # Far-Right West Bay (u in [+8.80, +19.90] -> world_x in [-284.6, -273.5]): Silver Fascia Shop
    fw_u0, fw_u1 = 8.80, 19.90
    fw_um, fw_w = 0.5 * (fw_u0 + fw_u1), fw_u1 - fw_u0
    nf.box((fw_um, -0.08, 4.22), (fw_w, 0.30, 1.12), p["precast_lt"])
    nf.box((fw_um, -0.24, 4.22), (fw_w - 0.16, 0.04, 0.96), p["alloy"])
    _pane(nf, fw_um, 0.18, 0.25, fw_w - 0.60, 3.40, p["shop_glass"])
    nf.box((fw_um, 0.14, 2.05), (0.09, 0.14, 3.40), p["frame_dark"])

    # ---- B. 2F Dark Multi-Pane Casement Ribbon Windows (`Z = 5.06..7.48 m`) ----
    # Continuous concrete belt band between 1F fascias and 2F windows
    nf.box((-0.15, 0.04, 4.90), (40.1, 0.24, 0.34), p["tile_b"])
    win2_bays = (-16.7, -10.3, -2.5, 4.5, 13.8)
    for idx_w, uw in enumerate(win2_bays):
        ww = 5.20 if idx_w in (2, 3, 4) else 5.05
        # Recessed dark casement glass at y = +0.16
        _pane(nf, uw, 0.16, 5.08, ww, 2.38, p["win_dark"][idx_w % 4])
        # Dark outer frame + 4-column x 2-row casement mullions
        nf.box((uw, 0.05, 5.04), (ww + 0.16, 0.22, 0.09), p["alloy"])
        nf.box((uw, 0.11, 6.42), (ww, 0.12, 0.08), p["frame_dark"])
        for c_m in range(5):
            um = uw - 0.5 * ww + c_m * (ww / 4.0)
            nf.box((um, 0.10, 6.27), (0.075, 0.14, 2.40), p["frame_dark"])
        # Tilted-open awning sash detail on leftmost 2F bay (seen in ZGC_detail_03!)
        if idx_w == 0:
            sash = nf.child((uw + ww * 0.375, 0.12, 5.12))
            sash.beam((-0.58, -0.22, 0.05), (0.58, -0.22, 0.05), 0.05, 0.06, p["frame_dark"])
            sash.quad((-0.58, -0.22, 0.05), (0.58, -0.22, 0.05), (0.58, 0.0, 1.25), (-0.58, 0.0, 1.25), p["win_dark"][1])
    # Solid tiled piers between 2F window bays
    for up_pier, wp_pier in ((-19.75, 1.0), (-13.5, 1.35), (-6.4, 2.55), (1.0, 1.80), (8.65, 3.10), (18.15, 3.45)):
        nf.box((up_pier, 0.04, 6.27), (wp_pier, 0.20, 2.42), p["tile_a"])

    # ---- C. Signature 3D Peeling Ceramic-Tile Wall (`3F` Z=7.52..11.35 m & `4F-9F` Z=11.35..30.90 m) ----
    # Note the authentic 3F->4F left corner step-back:
    #   3F podium spans u in [-20.25, +19.90]; 4F-9F tower spans u in [-19.25, +19.90] (recessed 0.32 m to y=+0.32)!
    # First: build the 3F Spandrel Wall (u in [-20.25, +19.90], Z = 7.52..11.35 m, tile front at y = -0.024)
    p3_u0, p3_u1 = -20.25, 19.90
    p3_z0, p3_z1 = 7.52, 11.32
    # Continuous recessed dark grey-brown cement-mortar substrate at y = +0.02 (24 mm behind tile face!)
    nf.box((0.5 * (p3_u0 + p3_u1), 0.08, 0.5 * (p3_z0 + p3_z1)), (p3_u1 - p3_u0, 0.12, p3_z1 - p3_z0), p["mortar_base"])
    # Darker damp-weathered lower mortar bands right above the 2F window lintels
    for uw in win2_bays:
        nf.box((uw, 0.015, 8.25), (4.60, 0.012, 1.35), p["mortar_damp"])

    # Define jagged castle-stepped missing-tile patches on 3F `(u_min, u_max, z_bot, z_top)`
    patches_3f = (
        # Patch 1 above leftmost 2F tea-shop window (ZGC_detail_03 center-right!)
        (-18.6, -14.8, 7.52, 9.25), (-17.2, -14.8, 9.25, 9.75), (-16.1, -15.1, 9.75, 10.05),
        # Patch 2 above right tea-shop window (stepped jagged turret profile in ZGC_detail_03!)
        (-12.8, -7.9, 7.52, 9.35), (-11.6, -8.3, 9.35, 9.90), (-10.2, -8.9, 9.90, 10.30),
        # Patch 3 above left portal window (ZGC_04_facade center-right!)
        (-5.1, -0.1, 7.52, 9.45), (-4.4, -0.6, 9.45, 9.98), (-2.1, -0.7, 9.98, 10.35),
        # Patch 4 above right portal window
        (1.9, 7.1, 7.52, 9.50), (2.5, 6.4, 9.50, 10.05), (4.6, 6.2, 10.05, 10.38),
        # Patch 5 above far-right 2F window
        (11.2, 16.5, 7.52, 9.40), (12.1, 15.6, 9.40, 9.92),
    )

    cw_3, ch_3 = 0.36, 0.25
    nc_3 = int((p3_u1 - p3_u0) / cw_3)
    nr_3 = int((p3_z1 - p3_z0) / ch_3)
    tiles_cycle = (p["tile_a"], p["tile_b"], p["tile_a"], p["tile_c"])
    for r_i in range(nr_3):
        za = p3_z0 + r_i * ch_3
        zc = za + ch_3 * 0.5
        t_mat = tiles_cycle[r_i % 4]
        run_start = None
        for c_i in range(nc_3 + 1):
            intact = False
            if c_i < nc_3:
                uc = p3_u0 + (c_i + 0.5) * cw_3
                intact = not any(ua <= uc <= ub and z0p <= zc <= z1p for (ua, ub, z0p, z1p) in patches_3f)
            if intact and run_start is None:
                run_start = c_i
            elif not intact and run_start is not None:
                ua_r = p3_u0 + run_start * cw_3
                ub_r = p3_u0 + c_i * cw_3
                # 24 mm proud of mortar substrate, with 12 mm horizontal tile-course groove!
                nf.box((0.5 * (ua_r + ub_r), -0.002, zc), (ub_r - ua_r - 0.008, 0.044, ch_3 - 0.014), t_mat)
                run_start = None
    # 3F podium coping ledge at Z = 11.35 m
    nf.box((0.5 * (p3_u0 + p3_u1), -0.03, 11.36), (p3_u1 - p3_u0 + 0.10, 0.18, 0.12), p["precast_lt"])

    # Second: build the 4F-9F Step-Back Upper Tiled Tower (`u in [-19.15, +19.90]`, `Z = 11.42..30.92 m`)
    # Stepped back 0.34 m south (`y_mortar = +0.36`, `y_tile_front = +0.336`) matching ZGC_04_facade notch!
    t_u0, t_u1 = -19.15, 19.90
    t_z0, t_z1 = 11.42, 30.92
    # Upper window columns: 1 narrow single window on left (`u = -16.8`) + 4 wide 3-bay windows
    upper_cols = (
        (-16.8, 1.45, 1),
        (-10.5, 3.65, 3),
        (-2.6, 3.65, 3),
        (5.3, 3.65, 3),
        (13.4, 3.65, 3),
    )
    win_rects_up = []
    rng_up = Random(404)
    for fl in range(6):  # 4F..9F
        zw0 = 12.42 + fl * 3.18
        zw1 = zw0 + 1.68
        for uc_w, ww_u, panes in upper_cols:
            win_rects_up.append((uc_w - 0.5 * ww_u, uc_w + 0.5 * ww_u, zw0, zw1))
            # Recessed window glass at y = +0.52 (18 cm deeper than upper tile face!)
            _pane(nf, uc_w, 0.52, zw0, ww_u - 0.04, 1.66, p["win_dark"][rng_up.randrange(4)])
            nf.box((uc_w, 0.42, zw0 - 0.04), (ww_u + 0.12, 0.18, 0.08), p["precast_lt"])
            nf.box((uc_w, 0.48, zw0 + 1.12), (ww_u, 0.10, 0.065), p["frame_dark"])
            for p_i in range(panes + 1):
                up_m = uc_w - 0.5 * ww_u + p_i * (ww_u / panes)
                nf.box((up_m, 0.48, 0.5 * (zw0 + zw1)), (0.065, 0.11, 1.68), p["frame_dark"])
            if rng_up.random() < 0.25:
                _pane(nf, uc_w, 0.58, zw0 + 0.85, ww_u - 0.16, 0.78, p["curtain_warm"])

    # Mortar backing strips around upper windows (at y_mortar = +0.36, never blocking window glass at +0.52!)
    cw_u, ch_u = 0.39, 0.26
    nc_u = int((t_u1 - t_u0) / cw_u)
    nr_u = int((t_z1 - t_z0) / ch_u)
    # Scattered 4F-7F peeling mortar scars (including the prominent 4F L-patch under bay 2 in ZGC_04_facade!)
    patches_up = (
        (-11.4, -9.5, 11.42, 12.15), (-10.6, -9.5, 12.15, 12.42),
        (-3.9, -2.5, 11.42, 12.05),
        (4.1, 5.6, 11.42, 11.95),
        (-11.9, -10.8, 15.10, 15.62),
        (-1.8, -0.7, 18.25, 18.78),
        (5.8, 6.9, 15.05, 15.58),
        (-17.4, -16.2, 14.95, 15.48),
        (12.2, 13.5, 21.40, 21.92),
    )

    for r_i in range(nr_u):
        zc = t_z0 + (r_i + 0.5) * ch_u
        t_mat = tiles_cycle[(r_i + 1) % 4]
        # Build mortar run (everything except window openings) AND outer tile run (except windows + patches)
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
                nf.box((0.5 * (ua_t + ub_t), 0.348, zc), (ub_t - ua_t - 0.008, 0.024, ch_u - 0.014), t_mat)
                t_start = None

    # East return flank of 4F-9F step-back tower (`x = -245.55`, facing +X East across courtyard)
    ef = root.child((-245.55, -28.5, 0.0), pi * 0.5)
    ef.box((0.0, 0.15, 21.15), (30.6, 0.30, 19.50), p["tile_b"])
    for fl in range(6):
        _pane(ef, 11.5, -0.02, 12.42 + fl * 3.18, 1.55, 1.66, p["win_dark"][fl % 4])
    # Roof parapet coping
    nf.box((0.35, 0.55, 31.02), (39.3, 0.55, 0.24), p["precast_lt"])


def _build_ac_residential_and_gate(root, p):
    """West Sector 12F Cream & Terracotta-Red Residential Slab with AC Units + Courtyard Gate.

    Footprint: `x in [-234.0, -196.0], y in [-52.0, -14.2], Z = 0.15..39.8 m`.
    Matches left half of `ZGC_04_facade` and `ZGC_detail_03`:
      - Cream-yellow 3-column West End-Wall (`x = -234.0, y in [-31.6, -14.3]`) facing the
        `Facade` camera, studded with dozens of 3D exterior split-AC condensers (`外挂机`)!
      - North Main Facade (`y = -14.3, x in [-234.0, -196.0]`) with terracotta-red brick
        corner piers/bands and projecting white-framed enclosed glass balconies!
      - Gated residential courtyard entrance (`x in [-242.0, -223.0], y in [-15.5, -9.8]`):
        security guard booth (`门卫岗亭`), red-and-silver entry canopy, blue notice board,
        and slender dark-iron overhead utility pipe frame along the 1F base!
    """
    rng = Random(204)
    floors = 12
    step = 3.12
    h = floors * step  # 37.44 m (top at Z = 37.59 m)

    # Recessed dark interior core (`x in [-233.6, -196.4], y in [-31.2, -14.7]`) + south L-wing
    root.box((-215.0, -22.95, 0.15 + h * 0.5), (37.2, 16.4, h - 0.10), p["interior_dark"])
    root.box((-208.0, -41.5, 0.15 + h * 0.5), (23.0, 20.5, h - 0.10), p["res_cream_dk"])
    for fl in range(floors):
        root.box((-215.0, -22.95, 0.15 + fl * step + 0.12), (37.5, 16.7, 0.22), p["floor_slab"])

    # -------------------------------------------------------------------------
    # 1. Cream-Yellow West End-Wall (`x = -234.0, y in [-31.5, -14.3]`, facing -X West, yaw = -pi/2)
    #    Directly faces `Facade` camera (`ZGC_04_facade` center-left & `ZGC_detail_03` left!)
    # -------------------------------------------------------------------------
    wf = root.child((-234.0, -22.9, 0.0), -pi * 0.5)
    w_span = 17.2  # local u in [-8.6, +8.6]; +u -> -Y South (right on screen), -u -> +Y North (left corner!)

    # Vertical & horizontal precast cream panel grid + terracotta-red NW corner edge band!
    col_u = (-4.8, 0.0, 4.6)
    win_w, win_h = 2.05, 1.62
    for fl in range(floors):
        zb = 0.15 + fl * step
        zw0 = zb + 0.92
        # Spandrel bands below and above window rows (outer face at y = -0.02)
        wf.box((0.0, 0.08, zb + 0.46), (w_span, 0.20, 0.90), p["res_cream"])
        top_z = zw0 + win_h
        top_h = (zb + step) - top_z
        wf.box((0.0, 0.08, top_z + top_h * 0.5), (w_span, 0.20, top_h - 0.02), p["res_cream"])
        # Subtle recessed horizontal precast panel seam every floor
        wf.box((0.0, -0.015, zb + step - 0.02), (w_span, 0.03, 0.03), p["res_cream_dk"])

    # Full-height cream vertical piers between the 3 window columns + terracotta-red NW corner trim
    for pu, pw in ((-7.45, 2.30), (-2.40, 2.75), (2.30, 2.55), (7.15, 3.05)):
        wf.box((pu, 0.09, 0.15 + h * 0.5), (pw, 0.18, h - 0.02), p["res_cream"])
    # Terracotta-red corner quoin return at NW corner (`u = -8.15`, matching red corner in ZGC_04_facade!)
    wf.box((-8.22, 0.05, 0.15 + h * 0.5), (0.78, 0.22, h), p["res_red"])
    for v_seam in (-6.3, -2.4, 2.3, 6.1):
        wf.box((v_seam, -0.015, 0.15 + h * 0.5), (0.035, 0.03, h), p["res_cream_dk"])

    # Recessed 3x12 residential casement windows + Dense 3D Split-AC Condenser Units (`外挂机`)!
    for fl in range(floors):
        zw0 = 0.15 + fl * step + 0.92
        for c_idx, uc in enumerate(col_u):
            _pane(wf, uc, 0.16, zw0, win_w, win_h, p["win_dark"][(fl + c_idx) % 4])
            wf.box((uc, 0.04, zw0 - 0.04), (win_w + 0.14, 0.22, 0.08), p["precast_lt"])
            wf.box((uc, 0.11, zw0 + win_h * 0.5), (0.06, 0.10, win_h), p["frame_dark"])
            wf.box((uc, 0.11, zw0 + win_h * 0.68), (win_w, 0.09, 0.055), p["frame_dark"])
            if rng.random() < 0.34:
                _pane(wf, uc + 0.42, 0.22, zw0 + 0.05, win_w * 0.46, win_h - 0.10, p["curtain_warm"])

            # Mount realistic 3D AC condenser units under/beside ~78% of windows (matching ZGC_detail_03!)
            if fl >= 0 and ((fl + c_idx * 2) % 4 != 3):
                du_ac = -0.52 if ((fl + c_idx) % 2 == 0) else 0.52
                dz_ac = zw0 - 0.68 if (fl > 0 or c_idx != 1) else zw0 + 0.15
                _ac_unit(wf, p, uc + du_ac, -0.02, dz_ac, rng)
                # Occasional double-unit household installation on middle floors
                if fl in (3, 6, 9) and c_idx == 1:
                    _ac_unit(wf, p, uc - du_ac - 0.15, -0.02, zw0 - 0.68, rng)

    # Blue municipal building number plate on 2F south-west corner (`ZGC_detail_03` center-left!)
    wf.box((6.75, -0.04, 5.25), (0.92, 0.04, 0.58), p["sign_blue"])
    wf.text_3d("16号楼", (6.75, -0.07, 5.25), 0.26, p["sign_white"], local_yaw=0.0, max_width=0.78, depth=0.02)

    # -------------------------------------------------------------------------
    # 2. North Main Facade (`y = -14.3, x in [-234.0, -196.0]`, facing +Y North, yaw = pi)
    #    Terracotta-red brick piers/spandrels + enclosed white-framed balconies + AC units!
    # -------------------------------------------------------------------------
    rnf = root.child((-215.0, -14.3, 0.0), pi)
    rn_span = 38.0  # local u in [-19.0, +19.0]; +u -> -X West (corner at u = +19.0 -> x = -234.0!)
    n_bays_r = 7
    bay_w = rn_span / n_bays_r
    for b_i in range(n_bays_r):
        ub = -0.5 * rn_span + (b_i + 0.5) * bay_w
        is_balcony = (b_i % 2 == 0)
        # Terracotta-red vertical brick piers separating bays
        rnf.box((ub - 0.5 * bay_w, 0.06, 0.15 + h * 0.5), (0.95, 0.24, h), p["res_red"])
        for fl in range(floors):
            zb = 0.15 + fl * step
            if is_balcony and fl >= 1:
                # Projecting enclosed white-framed residential balcony (`y = -0.55..0.0`)
                rnf.box((ub, -0.26, zb + 0.52), (bay_w - 0.92, 0.56, 0.98), p["res_red_dk" if b_i == 6 else "balcony_white"])
                _pane(rnf, ub, -0.52, zb + 1.02, bay_w - 1.04, step - 1.14, p["win_dark"][(fl + b_i) % 4])
                for m_b in (-1.0, 0.0, 1.0):
                    rnf.box((ub + m_b * (bay_w - 1.04) * 0.33, -0.54, zb + 1.98), (0.06, 0.08, step - 1.12), p["balcony_white"])
                rnf.box((ub, -0.28, zb + step - 0.06), (bay_w - 0.88, 0.60, 0.12), p["balcony_white"])
            else:
                rnf.box((ub, 0.08, zb + 0.48), (bay_w - 0.92, 0.20, 0.92), p["res_red"])
                rnf.box((ub, 0.08, zb + step - 0.30), (bay_w - 0.92, 0.20, 0.58), p["res_red"])
                _pane(rnf, ub, 0.16, zb + 0.94, bay_w - 1.55, 1.62, p["win_dark"][(fl + b_i) % 4])
                if fl >= 1 and (fl + b_i) % 2 == 0:
                    _ac_unit(rnf, p, ub + 0.75, -0.02, zb + 0.24, rng)
    rnf.box((0.5 * rn_span - 0.45, 0.06, 0.15 + h * 0.5), (0.90, 0.24, h), p["res_red"])

    # Roof cornice & stepped elevator/stair tower penthouse (top-left silhouette in ZGC_04_facade!)
    root.box((-215.0, -22.9, 0.15 + h + 0.18), (38.4, 17.6, 0.34), p["precast_lt"])
    root.box((-226.5, -21.5, 0.15 + h + 1.65), (8.5, 7.2, 2.75), p["res_cream"])
    root.box((-226.5, -21.5, 0.15 + h + 3.12), (9.0, 7.6, 0.22), p["res_red"])

    # -------------------------------------------------------------------------
    # 3. Gated Courtyard Entrance, Guard Booth (`门卫岗亭`) & Utility Pipe Frame
    #    (`x in [-242.2, -222.0], y in [-31.5, -9.8]`, strictly y < -6.8!)
    # -------------------------------------------------------------------------
    # Slender dark-iron overhead heating/utility pipe portal frame along 1F cream wall & alley
    for py in (-30.5, -25.2, -19.8, -14.6):
        root.cylinder((-234.95, py, 0.15), (-234.95, py, 4.35), 0.065, p["iron_rust"], 8)
        root.beam((-234.0, py, 4.32), (-235.1, py, 4.32), 0.09, 0.09, p["iron_rust"])
    root.cylinder((-234.92, -31.2, 4.42), (-234.92, -14.2, 4.42), 0.12, p["alloy"], 10)
    root.beam((-234.95, -15.6, 4.32), (-242.3, -15.6, 4.32), 0.10, 0.12, p["iron_rust"])
    root.cylinder((-241.8, -15.6, 0.15), (-241.8, -15.6, 4.32), 0.07, p["iron_rust"], 8)

    # Security Guard Booth (`门卫岗亭`, x = -230.8, y = -11.2, Z = 0.15..3.05 m)
    gb = root.child((-230.8, -11.2, 0.15), pi)
    gb.box((0.0, 0.0, 0.52), (2.55, 2.25, 1.04), p["res_cream"])
    gb.box((0.0, 0.0, 1.72), (2.35, 2.05, 1.36), p["shop_glass"])
    for sx in (-1.18, 1.18):
        for sy in (-1.02, 1.02):
            gb.box((sx, sy, 1.45), (0.16, 0.16, 2.86), p["res_cream"])
    gb.box((0.0, 0.0, 2.48), (2.95, 2.65, 0.18), p["cream_portal"])
    gb.box((0.0, 0.0, 2.60), (2.75, 2.45, 0.08), p["res_red"])
    # Rooftop AC unit on the guard booth (visible in ZGC_04_facade left!)
    _ac_unit(gb, p, -0.35, -0.15, 2.64, rng)

    # Red-and-silver residential lobby/entry canopy behind guard booth (`x = -225.0, y = -13.1`)
    ec = root.child((-225.0, -13.2, 0.0), pi)
    ec.box((0.0, -0.55, 4.05), (9.20, 2.40, 0.72), p["alloy"])
    ec.box((-3.1, -0.60, 4.05), (3.10, 2.50, 0.76), p["tea_red"])
    ec.text_3d("知春路16号院", (1.25, -1.78, 4.05), 0.44, p["frame_dark"], local_yaw=0.0, max_width=5.4, depth=0.03)
    for px_c in (-4.1, 4.1):
        ec.box((px_c, -1.55, 1.95), (0.34, 0.34, 3.60), p["rustic_stone"])

    # Blue community bulletin board (`宣传栏`) & wrought-iron courtyard fence (`y = -10.8`)
    root.box((-234.8, -10.85, 1.45), (2.15, 0.12, 1.25), p["sign_blue"])
    root.box((-234.8, -10.85, 2.12), (2.30, 0.24, 0.10), p["alloy"])
    for fx in (-235.75, -233.85):
        root.cylinder((fx, -10.85, 0.15), (fx, -10.85, 2.10), 0.045, p["alloy"], 8)
    for k in range(14):
        xk = -241.8 + k * 0.46
        root.box((xk, -11.35, 0.82), (0.03, 0.03, 1.32), p["frame_dark"])
    root.box((-238.8, -11.35, 1.42), (6.2, 0.05, 0.05), p["frame_dark"])

    # -------------------------------------------------------------------------
    # 4. Rear Ochre Courtyard Building & West Background Context Block
    #    (Clear of `corridor.py`'s spring courtyard tree at (-240, -32)!)
    # -------------------------------------------------------------------------
    _midrise_block(root, p, -239.0, -49.5, 26.0, 17.0, 8, "win_dark", "ochre_rear", base=0.15, step=3.25, seed=51)
    _midrise_block(root, p, -316.0, -28.0, 46.0, 26.0, 10, "win_dark", "res_cream", base=0.15, step=3.35, seed=52)


def build_blocks(ir, root):
    """Assemble both separated Zhichun Road sectors in the caller's TransformScope."""
    p = _palette(ir)
    _build_east_viaduct_sector(root, p)
    _build_peeling_tile_building(root, p)
    _build_ac_residential_and_gate(root, p)
