"""Zhongguancun Avenue urban frontages, podiums, storefronts and horizon blocks.

Authored in local metric ENU coordinates relative to the Zhongguancun pedestrian
overpass frame:
  +X = East (LEFT in south-facing Main view)
  -X = West (RIGHT in south-facing Main view)
  -Y = South (down-avenue vanishing direction)
  Z  = +0.15 m sidewalk/apron datum (0.00 m carriageway datum)

Key spatial & architectural invariants:
  1. Bridge & stair clearance: for y in [-20, +20], west <= -30.5 m, east >= +31.0 m;
     outside [-20, +20], west <= -20.5 m, east >= +26.5 m down to y = -555 m.
  2. Open Haidian Street cross-road gap: on west (x < -11), y in [-123, -101] is
     completely open, physically separating Kemao Mall (y >= -100) and Dinghao DH3
     (y <= -124) with zero facade gluing.
  3. Danleng Street exclusion: zero geometry in x < -62 when y < -385, and open
     west T-junction mouth around y in [-505, -471] so Danleng Street views look
     cleanly across Zhongguancun Avenue.
  4. Non-coplanar glazing: clear `glass` storefronts and the Dinghao DH3 corner
     atrium are backed by recessed dark interior cavities, floor slabs, columns,
     and display counters rather than coplanar opaque walls.
"""

from math import cos, hypot, pi, sin
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.60, metal=0.0, emit=0.0):
        return ir.mat(
            "ZGC_W_" + name,
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Stones, concretes & recessed interior backing materials
        "granite_dark": make("granite_dark", "#4c4e50", rough=0.74),
        "granite_mid": make("granite_mid", "#696a66", rough=0.72),
        "concrete_lt": make("concrete_lt", "#bab9b2", rough=0.71),
        "concrete_cast": make("concrete_cast", "#95948f", rough=0.77),
        "sand_warm": make("sand_warm", "#c4b49b", rough=0.69),
        "sand_trim": make("sand_trim", "#d7cab5", rough=0.65),
        "ivory_stone": make("ivory_stone", "#d1ccc0", rough=0.66),
        "warm_interior": make("warm_interior", "#22262d", rough=0.84),
        "atrium_core": make("atrium_core", "#1d2329", rough=0.82),
        "floor_slab": make("floor_slab", "#3a3f47", rough=0.75),
        "wood_counter": make("wood_counter", "#7d6046", rough=0.61),
        "blind_linen": make("blind_linen", "#a7a194", rough=0.78),
        "soffit_dark": make("soffit_dark", "#242830", rough=0.75),
        # Architectural metals
        "alloy": make("alloy", "#a4a9ac", "metal", 0.34, 0.64),
        "cap_bright": make("cap_bright", "#cacfd2", "metal", 0.26, 0.69),
        "charcoal_louver": make("charcoal_louver", "#2f3339", "metal", 0.43, 0.47),
        "charcoal_deep": make("charcoal_deep", "#1f2227", "plain", 0.78, 0.0),
        "iron": make("iron", "#3c4147", "metal", 0.42, 0.48),
        "bronze": make("bronze", "#7c604d", "metal", 0.38, 0.56),
        # Painted commercial fascias, trims & signage
        "kemao_green": make("kemao_green", "#198554", "paint", 0.35, 0.08),
        "kemao_green_dk": make("kemao_green_dk", "#12623d", "paint", 0.40, 0.08),
        "kemao_yellow": make("kemao_yellow", "#efc242", "paint", 0.31, 0.14, emit=0.14),
        "banner_red": make("banner_red", "#a82328", "paint", 0.35, 0.08),
        "burgundy": make("burgundy", "#7d242c", "paint", 0.39, 0.10),
        "sign_navy": make("sign_navy", "#1d3d64", "paint", 0.36, 0.12),
        "sign_teal": make("sign_teal", "#1b6970", "paint", 0.38, 0.10),
        "sign_white": make("sign_white", "#ece9e0", "plain", 0.33, 0.0, emit=0.28),
        "sign_gold": make("sign_gold", "#e8be66", "metal", 0.30, 0.48, emit=0.16),
        "cove_lamp": make("cove_lamp", "#f7e5ba", "plain", 0.34, 0.0, emit=0.92),
        "poster_cool": make("poster_cool", "#7c93a6", "plain", 0.40, 0.0, emit=0.16),
        "poster_warm": make("poster_warm", "#c4a892", "plain", 0.40, 0.0, emit=0.15),
        "poster_rose": make("poster_rose", "#d798a6", "plain", 0.40, 0.0, emit=0.16),
        "terracotta_mull": make("terracotta_mull", "#7a4a36", "paint", 0.46, 0.18),
        "hoard_green": make("hoard_green", "#1e593d", "paint", 0.52, 0.08),
        # Semi-transparent architectural glass (backed by recessed dark cavities)
        "shop_glass": make("shop_glass", "#8db0b8", "glass", 0.10, 0.06),
        "atrium_glass": make("atrium_glass", "#729a9e", "glass", 0.09, 0.08),
        "balustrade_glass": make("balustrade_glass", "#9cb8c0", "glass", 0.12, 0.06),
    }

    for key, colors in (
        ("ocean", ("#4d697d", "#5c7a8f", "#537186", "#476275")),
        ("cyan", ("#436c7b", "#527d8c", "#4b7483", "#3e6473")),
        ("slate", ("#3e4c57", "#475662", "#4d5c68", "#3a4752")),
        ("jade", ("#456468", "#507073", "#4c6a6c", "#405c5f")),
    ):
        p[key] = [
            make(f"{key}_{i}", tone, "facade_glass", 0.14 + 0.018 * i, 0.34)
            for i, tone in enumerate(colors)
        ]
    return p


def _pane(scope, x, y, z, width, height, mat):
    """Outward vertical quad in scope XZ plane facing local -Y."""
    a, b = x - width * 0.5, x + width * 0.5
    scope.quad((a, y, z), (b, y, z), (b, y, z + height), (a, y, z + height), mat)


def _office_tower(
    root,
    p,
    x,
    y,
    width,
    depth,
    floors,
    skin,
    *,
    base=0.15,
    stone=None,
    step=3.84,
    coarse=False,
    seed=0,
):
    """Office slab or curtain-wall tower with recessed dark core and zero coplanar glass."""
    rng = Random(seed)
    h = floors * step
    block = root.child((x, y, base))

    # Recessed dark interior core (inset 0.32 m from nominal facade plane so glass never z-fights)
    core_mat = p["warm_interior"]
    block.box((0.0, 0.0, h * 0.5), (max(2.0, width - 0.64), max(2.0, depth - 0.64), h - 0.08), core_mat)

    # Interior floor slab plates visible as subtle horizontal depth bands
    slab_step = 2 if coarse else 1
    for fl in range(0, floors, slab_step):
        zf = fl * step + 0.12
        block.box((0.0, 0.0, zf), (max(2.2, width - 0.28), max(2.2, depth - 0.28), 0.22), p["floor_slab"])

    wall_mat = p[stone] if stone else p["iron"]
    trim_mat = p["sand_trim"] if stone == "sand_warm" else (p["ivory_stone"] if stone else p["alloy"])

    sides = (
        (0.0, -depth * 0.5, width),
        (width * 0.5, 0.0, depth),
        (0.0, depth * 0.5, width),
        (-width * 0.5, 0.0, depth),
    )
    for face, (dx, dy, span) in enumerate(sides):
        side = block.child((dx, dy, 0.0), face * pi * 0.5)
        outward = face in (2, 1 if x < 0.0 else 3)
        fine = outward and not coarse

        if stone:
            mod_target = 3.45 if not coarse else 4.6
            n = max(3, round(span / mod_target))
            module = span / n
            win_w = module * 0.56
            pier_w = module - win_w
            z0 = 0.92
            win_h = step - 1.64

            # Continuous horizontal stone spandrel bands (outer face at y = -0.02, inner at +0.20)
            for fl in range(floors):
                zb = fl * step
                side.box((0.0, 0.09, zb + z0 * 0.5), (span, 0.22, z0), wall_mat)
                zt = zb + z0 + win_h
                top_h = (fl + 1) * step - zt
                side.box((0.0, 0.09, zt + top_h * 0.5), (span, 0.22, top_h), wall_mat)
                if fine and (fl % 3 == 2):
                    side.box((0.0, -0.05, (fl + 1) * step - 0.12), (span + 0.08, 0.12, 0.22), trim_mat)

            # Full-height vertical stone piers between recessed punched windows (inset 0.01 m from spandrels)
            for j in range(n + 1):
                if j == 0:
                    px, pw = -span * 0.5 + pier_w * 0.25, pier_w * 0.5
                elif j == n:
                    px, pw = span * 0.5 - pier_w * 0.25, pier_w * 0.5
                else:
                    px, pw = -span * 0.5 + j * module, pier_w
                side.box((px, 0.10, h * 0.5), (pw, 0.20, h - 0.02), wall_mat)

            # Corner quoins / vertical pilasters
            if fine:
                for sgn in (-1.0, 1.0):
                    side.box((sgn * (span * 0.5 - 0.32), -0.04, h * 0.5), (0.64, 0.12, h), trim_mat)

            # Deeply recessed window panes at y = +0.16 (0.18 m behind outer stone face!)
            for j in range(n):
                u = (j + 0.5) * module - span * 0.5
                tint = rng.randrange(4)
                for fl in range(floors):
                    if rng.random() < 0.22:
                        tint = rng.randrange(4)
                    zw0 = fl * step + z0
                    _pane(side, u, 0.16, zw0, win_w - 0.02, win_h, p[skin][tint])
                    if fine:
                        side.box((u, 0.03, zw0 - 0.05), (win_w + 0.12, 0.24, 0.10), trim_mat)
                        side.box((u, 0.13, zw0 + win_h * 0.5), (0.05, 0.06, win_h), p["iron"])
                        if rng.random() < 0.16:
                            drop = win_h * rng.uniform(0.18, 0.52)
                            _pane(side, u, 0.20, zw0 + win_h - drop, win_w - 0.08, drop, p["blind_linen"])
        else:
            mod_target = 1.85 if fine else (3.1 if not coarse else 4.4)
            n = max(3, round(span / mod_target))
            module = span / n
            spandrel_h = 0.78
            win_h = step - spandrel_h - 0.04

            # Non-overlapping horizontal spandrel ribbons at y = +0.04
            for fl in range(floors):
                zb = fl * step
                side.box((0.0, 0.04, zb + spandrel_h * 0.5), (span - 0.02, 0.14, spandrel_h), p["iron"])
                side.box((0.0, -0.04, zb + spandrel_h - 0.07), (span, 0.12, 0.13), p["alloy"])
                if fine and (fl % 5 == 4):
                    side.box((0.0, -0.11, (fl + 1) * step - 0.16), (span + 0.06, 0.22, 0.14), p["cap_bright"])

            # Curtain-wall glass panes at y = 0.00 (0.32 m proud of dark core, clear of spandrels)
            for j in range(n):
                u = (j + 0.5) * module - span * 0.5
                if fine or (j % 2 == 0):
                    mull_mat = p["cap_bright"] if (j % 4 == 0) else p["alloy"]
                    side.box((u - module * 0.5, -0.05, h * 0.5), (0.065, 0.18, h), mull_mat)
                tint = rng.randrange(4)
                for fl in range(floors):
                    if rng.random() < 0.20:
                        tint = rng.randrange(4)
                    zw0 = fl * step + spandrel_h + 0.02
                    _pane(side, u, 0.0, zw0, module - 0.06, win_h, p[skin][tint])
                    if fine and rng.random() < 0.14:
                        drop = win_h * rng.uniform(0.15, 0.48)
                        _pane(side, u, 0.08, zw0 + win_h - drop, module - 0.14, drop, p["blind_linen"])
            side.box((span * 0.5, -0.05, h * 0.5), (0.07, 0.18, h), p["alloy"])

    # Roof cornice, parapet & mechanical penthouse
    block.box((0.0, 0.0, h + 0.18), (width + 0.36, depth + 0.36, 0.36), trim_mat)
    block.box((0.0, 0.0, h + 0.66), (max(1.5, width - 0.36), max(1.5, depth - 0.36), 0.60), wall_mat)
    roof_h = 2.1 + 0.35 * (seed % 4)
    block.box((0.06 * width, -0.06 * depth, h + 0.96 + roof_h * 0.5), (width * 0.54, depth * 0.48, roof_h), p["concrete_cast"])
    if not coarse:
        for k in range(3):
            block.box(((k - 1) * width * 0.12, depth * 0.26, h + 1.48), (width * 0.09, 2.2, 1.1), p["iron"])


def _storefront_bay(bay, p, pitch, idx, label, fascia_key, *, z_base=0.15):
    """Detailed ground-floor commercial bay with clear glass, dark room, counters & signage.

    Local frame of `bay`:
      X = horizontal advance along frontage (`-pitch/2 .. +pitch/2`)
      -Y = outward toward street; +Y = inward into shop interior
      Z = world elevation (grounded at `z_base = 0.15 m`)
    """
    half = pitch * 0.5
    room_h = 4.02

    # Recessed dark interior cavity (+0.35 m .. +3.45 m) — zero coplanar overlap with glass at y=0.12
    bay.box((0.0, 3.35, z_base + room_h * 0.5), (pitch - 0.24, 0.22, room_h), p["warm_interior"])
    bay.box((0.0, 1.85, z_base + 0.04), (pitch - 0.24, 3.10, 0.08), p["floor_slab"])
    bay.box((0.0, 1.82, z_base + room_h - 0.06), (pitch - 0.24, 3.15, 0.12), p["soffit_dark"])
    bay.box((0.0, 1.05, z_base + room_h - 0.14), (pitch * 0.68, 0.22, 0.06), p["cove_lamp"])

    # Dividing granite piers & interior side partitions
    for sgn in (-1.0, 1.0):
        px = sgn * (half - 0.17)
        bay.box((px, 1.55, z_base + room_h * 0.5), (0.32, 3.35, room_h), p["granite_dark"])
        bay.box((px, -0.16, z_base + room_h * 0.5), (0.28, 0.08, room_h), p["alloy"])

        # Left & right show-window granite knee wall + brushed sill + clear shop_glass
        wx = sgn * (half * 0.5 + 0.44)
        ww = max(0.95, half - 1.26)
        bay.box((wx, 0.16, z_base + 0.26), (ww, 0.34, 0.52), p["granite_dark"])
        bay.box((wx, 0.04, z_base + 0.54), (ww + 0.04, 0.22, 0.06), p["alloy"])
        _pane(bay, wx, 0.12, z_base + 0.57, ww, 3.28, p["shop_glass"])
        bay.box((wx, 0.09, z_base + 2.21), (0.05, 0.10, 3.28), p["iron"])

        # Interior display counter & merchandise shelves visible through clear glass
        bay.box((wx, 1.55, z_base + 0.48), (ww * 0.78, 0.56, 0.88), p["wood_counter"])
        bay.box((wx, 1.55, z_base + 0.94), (ww * 0.82, 0.60, 0.05), p["sign_white"])
        for sh in range(3):
            zs = z_base + 0.95 + sh * 0.72
            bay.box((wx, 2.75, zs), (ww * 0.84, 0.36, 0.06), p["alloy"])
            bay.box(
                (wx + sgn * 0.14, 2.72, zs + 0.18),
                (ww * 0.42, 0.24, 0.28),
                p[("sign_navy", "bronze", "iron")[(idx + sh) % 3]],
            )

        # Central recessed double glass entrance door frames & pull handles
        bay.box((sgn * 0.98, 0.42, z_base + 1.92), (0.08, 0.76, 3.84), p["iron"])
        _pane(bay, sgn * 0.48, 0.74, z_base + 0.04, 0.91, 2.68, p["shop_glass"])
        bay.box((sgn * 0.04, 0.71, z_base + 1.38), (0.05, 0.08, 2.68), p["alloy"])
        bay.box((sgn * 0.14, 0.64, z_base + 1.22), (0.04, 0.06, 0.64), p["cap_bright"])

    # Transom glass above double doors
    bay.box((0.0, 0.40, z_base + 2.76), (1.96, 0.74, 0.09), p["alloy"])
    _pane(bay, 0.0, 0.12, z_base + 2.81, 1.90, 1.04, p["shop_glass"])

    # Projecting fascia signboard cassette (Z = 4.18 .. 5.18 m)
    bay.box((0.0, -0.10, z_base + 4.52), (pitch - 0.05, 0.42, 1.04), p["iron"])
    bay.box((0.0, -0.33, z_base + 4.52), (pitch - 0.10, 0.06, 0.94), p[fascia_key])
    for dz in (4.02, 5.02):
        bay.box((0.0, -0.34, z_base + dz), (pitch - 0.06, 0.12, 0.05), p["cap_bright"])
    if label:
        txt_mat = p["sign_gold"] if (idx % 3 == 1) else p["sign_white"]
        bay.text_3d(
            label,
            (0.0, -0.38, z_base + 4.51),
            0.52,
            txt_mat,
            local_yaw=0.0,
            max_width=pitch * 0.80,
            depth=0.035,
        )


def _double_sided_blade(scope, p, u, y_out, z_mid, text, bg_key):
    """Perpendicular projecting blade sign with non-mirrored 3D text on both faces."""
    scope.box((u, y_out, z_mid), (0.14, 1.16, 1.82), p["iron"])
    scope.box((u, y_out, z_mid), (0.17, 1.06, 1.68), p[bg_key])
    for dz in (-0.52, 0.52):
        scope.box((u, y_out + 0.55, z_mid + dz), (0.08, 0.45, 0.07), p["alloy"])
    glyphs = text[:2]
    # Local +X side of blade (yaw = +pi/2 so local -Y faces +X)
    face_pos = scope.child((u + 0.10, y_out, 0.0), pi * 0.5)
    # Local -X side of blade (yaw = -pi/2 so local -Y faces -X)
    face_neg = scope.child((u - 0.10, y_out, 0.0), -pi * 0.5)
    for k, ch in enumerate(glyphs):
        zg = z_mid + 0.36 - k * 0.72
        face_pos.text_3d(ch, (0.0, -0.01, zg), 0.48, p["sign_white"], local_yaw=0.0, max_width=0.78, depth=0.024)
        face_neg.text_3d(ch, (0.0, -0.01, zg), 0.48, p["sign_white"], local_yaw=0.0, max_width=0.78, depth=0.024)


def _west_kemao_complex(root, p):
    """West bridge-back 2F elevated concourse, green signboard band, Kemao podium & twin towers.

    Coordinates strictly respect:
      - Bridge clearance y in [-20, +20] -> x <= -30.5 m
      - Outside [-20, +20] -> x <= -20.5 m (outer edge at x = -21.2 m, columns at x = -22.2 m)
      - Open Haidian Street cross-road gap y in [-123, -101] -> south end terminates at y = -99.8 m
    """
    # -------------------------------------------------------------------------
    # 1. Kemao Commercial Podium (x in [-72.0, -30.6], y in [-99.8, +16.0], Z = 0.15..16.25 m)
    # -------------------------------------------------------------------------
    podium_y0, podium_y1 = -99.8, 16.0
    podium_ym = 0.5 * (podium_y0 + podium_y1)
    podium_span = podium_y1 - podium_y0  # 115.8 m
    podium_h = 16.10  # top at Z = 16.25 m

    # Deep podium mass (recessed behind 1F/2F storefront cavities at x <= -34.6)
    root.box((-53.3, podium_ym, 0.15 + podium_h * 0.5), (37.4, podium_span, podium_h), p["granite_mid"])
    # Dark interior backing behind 2F-4F facade (x in [-34.8, -31.6])
    root.box((-33.2, podium_ym, 0.15 + 5.20 + 5.45), (3.1, podium_span - 0.6, 10.90), p["warm_interior"])
    for z_fl in (5.35, 9.15, 12.70):
        root.box((-32.8, podium_ym, z_fl), (3.2, podium_span - 0.4, 0.26), p["floor_slab"])

    # East-facing Kemao podium facade scope at x = -31.25 (yaw = +pi/2: local +X -> +Y, local -Y -> +X East)
    # Ensures all projecting fascias, trims & lightboxes stay strictly x <= -30.55 across y in [-20, +20]!
    km = root.child((-31.25, -58.5, 0.0), pi * 0.5)
    shops = (
        ("科贸南入口", "sign_navy"),
        ("数码维修", "iron"),
        ("DIY装机馆", "sign_teal"),
        ("芯片元器件", "burgundy"),
        ("精品咖啡", "bronze"),
        ("办公设备", "sign_navy"),
        ("智能手机汇", "kemao_green_dk"),
        ("摄影器材城", "iron"),
        ("品牌笔记本", "sign_teal"),
        ("科贸数码港", "burgundy"),
    )
    pitch = 8.15
    n_shops = len(shops)
    shop_span = pitch * n_shops  # 81.5 m -> y in [-99.25, -17.75]
    for i, (label, f_key) in enumerate(shops):
        u = (i + 0.5) * pitch - 0.5 * shop_span
        _storefront_bay(km.child((u, 0.0, 0.0)), p, pitch, i, label, f_key)
        if i in (1, 4, 7):
            _double_sided_blade(km, p, u + pitch * 0.46, -0.72, 3.85, label, f_key)

    # Northern 1F colonnade bays behind bridge pier zone (y in [-17.75, +15.6], strictly x <= -30.65)
    north_shops = (("智能穿戴", "sign_navy"), ("音频体验", "iron"), ("数码配件", "sign_teal"), ("图文快印", "bronze"))
    for i, (label, f_key) in enumerate(north_shops):
        u = 0.5 * shop_span + (i + 0.5) * pitch
        _storefront_bay(km.child((u, 0.0, 0.0)), p, pitch, i + 10, label, f_key)

    # 2F Concourse-level mall storefronts & 3F-4F horizontal curtain-wall ribbon (Z = 5.35..16.25 m)
    full_u0 = -0.5 * shop_span - 0.4
    full_u1 = 0.5 * shop_span + len(north_shops) * pitch + 0.3
    n_mull = 42
    du = (full_u1 - full_u0) / n_mull
    for k in range(n_mull):
        uc = full_u0 + (k + 0.5) * du
        # 2F plaza-facing clear glass showroom windows (Z = 5.55..8.85 m)
        _pane(km, uc, 0.08, 5.55, du - 0.10, 3.25, p["shop_glass"])
        # 3F & 4F ribbon facade glass (Z = 9.45..12.35 m and 12.95..15.80 m)
        _pane(km, uc, -0.02, 9.45, du - 0.08, 2.88, p["jade"][k % 4])
        _pane(km, uc, -0.02, 12.95, du - 0.08, 2.82, p["ocean"][(k + 1) % 4])
        km.box((uc - 0.5 * du, -0.07, 10.85), (0.09, 0.22, 10.75), p["alloy"] if k % 3 else p["cap_bright"])
        if k % 7 == 2:
            # Vertical illuminated brand lightbox poster on upper Kemao podium
            km.box((uc, -0.16, 12.60), (du * 1.65, 0.14, 5.60), p["iron"])
            km.box((uc, -0.24, 12.60), (du * 1.48, 0.05, 5.32), p["poster_cool" if k % 2 else "poster_warm"])

    u_mid = 0.5 * (full_u0 + full_u1)
    u_len = full_u1 - full_u0
    for z_band, h_band, m_key in (
        (5.32, 0.36, "alloy"),
        (9.15, 0.52, "concrete_lt"),
        (12.65, 0.48, "alloy"),
        (16.08, 0.42, "cap_bright"),
    ):
        km.box((u_mid, -0.10, z_band), (u_len, 0.32, h_band), p[m_key])

    # Kemao South Return Facade facing Haidian Street cross-road (y = -99.8, facing -Y South, yaw = 0)
    hs_ret = root.child((-51.3, -99.8, 0.0), 0.0)
    hs_ret.box((0.0, 0.12, 8.20), (41.2, 0.24, 16.10), p["granite_dark"])
    for c in range(8):
        xc = -17.5 + c * 5.0
        _pane(hs_ret, xc, -0.04, 5.60, 4.45, 3.25, p["jade"][c % 4])
        _pane(hs_ret, xc, -0.04, 9.50, 4.45, 5.80, p["ocean"][(c + 2) % 4])
        hs_ret.box((xc - 2.5, -0.09, 10.60), (0.14, 0.22, 10.60), p["alloy"])
    hs_ret.box((2.0, -0.22, 4.45), (22.0, 0.36, 1.15), p["kemao_green"])
    hs_ret.text_3d("科贸电子城  KEMAO PLAZA", (2.0, -0.43, 4.45), 0.62, p["sign_white"], local_yaw=0.0, max_width=19.5)

    # -------------------------------------------------------------------------
    # 2. Elevated 2F Pedestrian/Plaza Viaduct Deck (Z = 5.35 m) & Sloped South Ramp
    # -------------------------------------------------------------------------
    # Main avenue-side viaduct deck (x in [-31.25, -21.20], y in [-84.0, -20.3])
    deck_x0, deck_x1 = -31.25, -21.20
    deck_xm, deck_w = 0.5 * (deck_x0 + deck_x1), deck_x1 - deck_x0  # -26.225, 10.05 m
    deck_y0, deck_y1 = -84.0, -20.3
    deck_ym, deck_len = 0.5 * (deck_y0 + deck_y1), deck_y1 - deck_y0  # -52.15, 63.7 m

    root.box((deck_xm, deck_ym, 5.14), (deck_w, deck_len, 0.42), p["concrete_lt"])
    root.box((deck_xm - 0.35, deck_ym, 4.88), (deck_w - 0.90, deck_len - 0.4, 0.10), p["soffit_dark"])
    # Longitudinal precast edge girder with dark drip groove (visible along right side of ZGC_02_axis)
    root.box((-21.62, deck_ym, 5.06), (0.84, deck_len, 0.64), p["concrete_lt"])
    root.box((-21.17, deck_ym, 4.98), (0.06, deck_len, 0.08), p["iron"])

    # Concrete supporting columns at x = -22.25 with transverse cantilevered pier caps
    col_stations = (-83.4, -75.6, -67.8, -60.0, -52.2, -44.4, -36.6, -28.8, -21.2)
    for cy in col_stations:
        root.box((-22.25, cy, 0.32), (0.94, 1.02, 0.34), p["granite_dark"])
        root.box((-22.25, cy, 2.52), (0.78, 0.86, 4.06), p["concrete_cast"])
        root.box((-26.15, cy, 4.68), (9.20, 0.92, 0.34), p["concrete_cast"])

    # Vertical-ribbed precast concrete parapet & balustrade along x = -21.32 (Z = 5.35..6.58 m)
    root.box((-21.32, deck_ym, 5.50), (0.24, deck_len, 0.30), p["concrete_lt"])
    n_fins = int(deck_len / 0.92)
    dy_fin = deck_len / n_fins
    for f_i in range(n_fins + 1):
        fy = deck_y0 + f_i * dy_fin
        root.box((-21.30, fy, 6.06), (0.24, 0.19, 0.86), p["concrete_lt"])
        if f_i < n_fins:
            _pane(
                root.child((-21.38, fy + 0.5 * dy_fin, 0.0), pi * 0.5),
                0.0,
                0.0,
                5.66,
                dy_fin - 0.21,
                0.76,
                p["balustrade_glass"],
            )
    root.box((-21.30, deck_ym, 6.54), (0.30, deck_len + 0.12, 0.11), p["cap_bright"])

    # North step-back return at y = -20.3 and recessed plaza continuation behind bridge piers
    # (y in [-20.3, +14.5], x in [-35.4, -31.05] -> strictly x <= -30.5 for y in [-20, +20]!)
    ret_w = -21.20 - (-31.05)
    root.box((-26.125, -20.42, 5.50), (ret_w, 0.24, 0.30), p["concrete_lt"])
    root.box((-26.125, -20.42, 6.54), (ret_w + 0.1, 0.28, 0.11), p["cap_bright"])
    for r_i in range(10):
        rx = -30.8 + r_i * 1.02
        root.box((rx, -20.42, 6.06), (0.19, 0.24, 0.86), p["concrete_lt"])

    n_ym, n_len = -2.9, 34.8  # y in [-20.3, +14.5]
    root.box((-33.2, n_ym, 5.14), (4.30, n_len, 0.42), p["concrete_lt"])
    root.box((-31.18, n_ym, 5.50), (0.24, n_len, 0.30), p["concrete_lt"])
    root.box((-31.18, n_ym, 6.54), (0.30, n_len, 0.11), p["cap_bright"])
    for f_i in range(36):
        root.box((-31.16, -19.8 + f_i * 0.96, 6.06), (0.24, 0.19, 0.86), p["concrete_lt"])
    for cy in (-19.2, -11.5, -3.8, 3.9, 11.6):
        root.box((-31.75, cy, 2.52), (0.74, 0.82, 4.74), p["concrete_cast"])

    # Sloped South Concrete Ramp (y in [-99.4, -84.0], x in [-26.2, -21.2], Z: 5.35 -> 0.15 m)
    ry0, ry1 = -99.4, -84.0
    rz0, rz1 = 0.15, 5.35
    rx0, rx1 = -26.20, -21.20
    rxm, rw = 0.5 * (rx0 + rx1), rx1 - rx0
    ramp_steps = 14
    for s_i in range(ramp_steps):
        t0, t1 = s_i / ramp_steps, (s_i + 1) / ramp_steps
        ya, yb = ry1 + (ry0 - ry1) * t0, ry1 + (ry0 - ry1) * t1
        za, zb = rz1 + (rz0 - rz1) * t0, rz1 + (rz0 - rz1) * t1
        ym_s = 0.5 * (ya + yb)
        zm_s = 0.5 * (za + zb)
        dy_s = abs(yb - ya)
        # Stepped/sloped ramp treads & structural slab soffit
        thick = min(0.42, max(0.14, zm_s - 0.15))
        root.box((rxm, ym_s, zm_s - thick * 0.45), (rw, dy_s + 0.04, thick), p["concrete_lt"])
        # Side parapet posts on east & west ramp cheeks
        for sx in (rx1 - 0.12, rx0 + 0.12):
            root.box((sx, ym_s, zm_s + 0.52), (0.20, 0.20, 1.04), p["concrete_lt"])
    for sx in (rx1 - 0.12, rx0 + 0.12):
        root.beam((sx, ry1, rz1 + 1.12), (sx, ry0, rz0 + 1.05), 0.24, 0.12, p["cap_bright"])
        root.beam((sx, ry1, rz1 + 0.22), (sx, ry0, rz0 + 0.18), 0.22, 0.34, p["concrete_lt"])
    for py, ph in ((-87.5, 3.85), (-91.8, 2.35)):
        root.box((rxm, py, 0.15 + ph * 0.5), (rw - 0.9, 0.72, ph), p["concrete_cast"])

    # -------------------------------------------------------------------------
    # 3. Signature Green Overhead Fascia Signboard Band ("中关村广场 · 科贸电子城" at Z ≈ 8.12 m)
    # -------------------------------------------------------------------------
    sg_y0, sg_y1 = -82.5, -20.8
    sg_ym, sg_len = 0.5 * (sg_y0 + sg_y1), sg_y1 - sg_y0
    # Dark portal columns on 2F deck supporting overhead canopy & green fascia
    for py in (-81.2, -73.0, -64.8, -56.6, -48.4, -40.2, -32.0, -23.8):
        root.box((-24.55, py, 6.38), (0.42, 0.46, 2.06), p["iron"])
    # Overhead plaza canopy connecting green signboard back to Kemao 2F facade
    root.box((-27.15, sg_ym, 7.42), (7.10, sg_len, 0.20), p["soffit_dark"])
    root.box((-24.55, sg_ym, 8.12), (1.72, sg_len, 1.44), p["kemao_green_dk"])
    # Vivid green East-facing signboard fascia at x = -23.66 with yellow & white horizontal trims
    root.box((-23.67, sg_ym, 8.12), (0.08, sg_len - 0.10, 1.24), p["kemao_green"])
    for z_trim in (7.44, 8.80):
        root.box((-23.63, sg_ym, z_trim), (0.14, sg_len, 0.11), p["kemao_yellow"])
    for z_sub in (7.54, 8.70):
        root.box((-23.64, sg_ym, z_sub), (0.11, sg_len - 0.16, 0.055), p["sign_white"])
    # Vertical yellow/white accent dividers along the green band
    for y_div in (-82.3, -61.5, -36.5, -21.0):
        root.box((-23.62, y_div, 8.12), (0.12, 0.22, 1.32), p["kemao_yellow"])

    # Outward East-facing (yaw = +pi/2) 3D lettering on the green fascia
    root.text_3d(
        "中关村广场  ·  科贸电子城",
        (-23.60, -49.0, 8.12),
        0.84,
        p["kemao_yellow"],
        local_yaw=pi * 0.5,
        max_width=23.0,
        depth=0.055,
    )
    root.text_3d(
        "科贸数字生活广场",
        (-23.60, -28.6, 8.12),
        0.70,
        p["sign_white"],
        local_yaw=pi * 0.5,
        max_width=13.2,
        depth=0.048,
    )
    root.text_3d(
        "KEMAO DIGITAL",
        (-23.60, -71.8, 8.12),
        0.64,
        p["sign_white"],
        local_yaw=pi * 0.5,
        max_width=17.5,
        depth=0.045,
    )
    # South end cap of green fascia facing Haidian St approach (yaw = 0.0)
    root.text_3d("科贸", (-24.55, -82.54, 8.12), 0.68, p["kemao_yellow"], local_yaw=0.0, max_width=1.45, depth=0.04)

    # -------------------------------------------------------------------------
    # 4. Twin 13F & 16F Blue-Grey Glass Office Towers above Kemao Podium + NW Annex
    # -------------------------------------------------------------------------
    _office_tower(root, p, -49.5, -39.0, 30.0, 30.0, 13, "slate", base=16.25, step=3.82, seed=105)
    _office_tower(root, p, -51.5, -78.5, 33.0, 34.0, 16, "ocean", base=16.25, step=3.85, seed=108)

    # North-West commercial annex north of bridge stair (y in [+16.2, +41.0], x in [-64.5, -31.35])
    nw = root.child((-31.35, 28.6, 0.0), pi * 0.5)
    nw.box((0.0, 16.5, 5.65), (24.6, 32.8, 11.0), p["granite_mid"])
    nw.box((0.0, 16.4, 11.32), (25.0, 33.2, 0.34), p["alloy"])
    for i, (nm, fk) in enumerate((("图文设计", "sign_navy"), ("便利超市", "kemao_green_dk"), ("药房健康", "burgundy"))):
        u = (i - 1.0) * 8.1
        _storefront_bay(nw.child((u, 0.0, 0.0)), p, 8.1, i, nm, fk)
        for m_i in range(3):
            _pane(nw, u + (m_i - 1) * 2.55, -0.04, 5.65, 2.35, 4.65, p["jade"][(i + m_i) % 4])
    _office_tower(root, p, -47.5, 28.6, 26.0, 22.0, 9, "jade", base=11.49, step=3.75, seed=112)


def _dinghao_dh3(root, p):
    """Southwest Dinghao Plaza DH3 across the open Haidian St gap (y in [-188, -124.2]).

    Matches ZGC_02_facade_DinghaoPlaza_DH3.png:
      - Dramatic cantilevered North-East triangular roof hood over 24.6 m green-tinted
        semi-transparent corner glass atrium (with visible interior slabs & columns).
      - Dark charcoal horizontal-louvered bowed/rounded-corner upper mass.
      - Sweeping S-curved lower soffit wave canopy over ground-floor colonnade.
      - Recessed beveled silver-framed multi-panel rectangular screen & media wall.
    """
    # Core dark mass set well behind the glazed atrium and outer louvered skin
    # (strictly inside x in [-78.0, -25.6], y in [-187.8, -135.5])
    root.box((-53.0, -162.5, 14.45), (48.0, 50.0, 28.60), p["atrium_core"])
    root.box((-62.5, -133.5, 14.45), (29.0, 8.5, 28.60), p["atrium_core"])

    # -------------------------------------------------------------------------
    # 1. Tall Glazed North-East Corner Atrium (x in [-48.0, -23.6], y in [-145.5, -129.6])
    # -------------------------------------------------------------------------
    ax1, ay1 = -23.65, -129.65  # North-East glazed corner vertex
    ax0, ay0 = -47.65, -145.65
    atrium_top = 24.75

    # Ground-floor granite podium apron & recessed atrium floor
    root.box((-35.6, -137.6, 0.24), (24.4, 16.4, 0.18), p["granite_dark"])

    # Interior atrium balcony floor slabs & round interior structural columns (visible through glass!)
    for fl in range(1, 6):
        zf = 0.15 + fl * 4.08
        root.box((-36.8, -138.6, zf), (21.6, 13.4, 0.30), p["floor_slab"])
        root.box((-36.8, -131.85, zf), (21.6, 0.14, 0.34), p["alloy"])
        root.box((-25.95, -138.6, zf), (0.14, 13.4, 0.34), p["alloy"])
    for cx, cy in ((-27.2, -133.0), (-34.0, -133.0), (-41.0, -133.0), (-27.2, -139.8)):
        root.cylinder((cx, cy, 0.15), (cx, cy, atrium_top), 0.36, p["concrete_lt"], 14)

    # Warm atrium lobby ceiling strip & 1F glass entrance doors
    root.box((-35.5, -134.2, 24.42), (18.0, 6.5, 0.12), p["soffit_dark"])
    root.box((-35.5, -133.2, 24.34), (15.5, 0.32, 0.06), p["cove_lamp"])

    # North Atrium Curtain Wall (y = -129.65, facing +Y North onto Haidian Street, yaw = pi)
    north_cw = root.child((-35.65, ay1, 0.0), pi)
    n_cols_n = 12
    cw_w_n = ax1 - ax0  # 24.0 m
    mod_n = cw_w_n / n_cols_n
    for c in range(n_cols_n):
        uc = (c + 0.5) * mod_n - 0.5 * cw_w_n
        for r in range(6):
            zr = 0.25 + r * 4.06
            _pane(north_cw, uc, -0.02, zr, mod_n - 0.08, 3.96, p["atrium_glass"])
        north_cw.box((uc - 0.5 * mod_n, -0.06, atrium_top * 0.5), (0.08, 0.20, atrium_top), p["charcoal_louver"])
    for r in range(1, 6):
        north_cw.box((0.0, -0.05, 0.20 + r * 4.06), (cw_w_n, 0.16, 0.10), p["charcoal_louver"])

    # East Atrium Curtain Wall (x = -23.65, facing +X East onto Zhongguancun Ave, yaw = +pi/2)
    east_cw = root.child((ax1, -137.65, 0.0), pi * 0.5)
    n_cols_e = 8
    cw_w_e = ay1 - ay0  # 16.0 m
    mod_e = cw_w_e / n_cols_e
    for c in range(n_cols_e):
        uc = (c + 0.5) * mod_e - 0.5 * cw_w_e
        for r in range(6):
            zr = 0.25 + r * 4.06
            _pane(east_cw, uc, -0.02, zr, mod_e - 0.08, 3.96, p["atrium_glass"])
        east_cw.box((uc - 0.5 * mod_e, -0.06, atrium_top * 0.5), (0.08, 0.20, atrium_top), p["charcoal_louver"])
    for r in range(1, 6):
        east_cw.box((0.0, -0.05, 0.20 + r * 4.06), (cw_w_e, 0.16, 0.10), p["charcoal_louver"])

    # Silver vertical portal frame columns flanking the glazed atrium
    root.box((ax0 - 0.28, ay1 - 0.25, atrium_top * 0.5 + 0.15), (0.58, 0.92, atrium_top), p["alloy"])
    root.box((ax1 - 0.25, ay0 - 0.28, atrium_top * 0.5 + 0.15), (0.92, 0.58, atrium_top), p["alloy"])
    root.box((ax1 - 0.08, ay1 - 0.08, atrium_top * 0.5 + 0.15), (0.24, 0.24, atrium_top), p["charcoal_louver"])

    # -------------------------------------------------------------------------
    # 2. Dramatic Cantilevered North-East Triangular Roof Hood (Z = 24.75..25.72 m)
    #    Overhangs sharply to (-21.15, -124.25), staying strictly south of y = -124.0!
    # -------------------------------------------------------------------------
    hood_pts = [
        (-49.2, -127.8),   # North-west tip of atrium hood
        (-21.15, -124.25), # Dramatic cantilevered North-East sharp apex!
        (-21.55, -146.4),  # South-east return into dark louvered wall
        (-30.5, -146.4),
        (-49.2, -135.8),
    ]
    root.prism(hood_pts, 24.82, 25.46, p["charcoal_louver"], cap_bottom=True, cap_top=True)
    # Bright chamfered silver-aluminum perimeter fascia edge along the cantilevered hood
    hood_outer = [(-49.2, -127.8), (-21.15, -124.25), (-21.55, -146.4)]
    for (xa, ya), (xb, yb) in zip(hood_outer, hood_outer[1:]):
        root.beam((xa, ya, 25.18), (xb, yb, 25.18), 0.28, 0.68, p["cap_bright"])
        root.beam((xa, ya, 24.80), (xb, yb, 24.80), 0.42, 0.14, p["alloy"])
    # Radiating soffit ribs under the cantilevered triangular hood
    for t_r in (0.22, 0.48, 0.74):
        rx = -48.0 + t_r * 24.0
        root.beam((rx, -134.5, 24.78), (-21.5, -124.6 - t_r * 15.0, 24.78), 0.18, 0.10, p["alloy"])

    # -------------------------------------------------------------------------
    # 3. Dark Charcoal Horizontal-Louvered Bowed Facade & Sweeping S-Wave Canopy
    # -------------------------------------------------------------------------
    # Smooth centerline path wrapping from West-North Haidian St flank, around a rounded
    # corner beside the atrium, and south along Zhongguancun Avenue (y down to -187.8)
    path_pts = []
    # Segment A: North Haidian St wing (x: -77.5 -> -50.2, y ≈ -128.7)
    for k in range(10):
        t = k / 9.0
        px = -77.5 + t * 27.3
        py = -128.9 + 0.35 * sin(t * pi)
        path_pts.append((px, py))
    # Segment B: East Zhongguancun Avenue bowed facade (y: -145.6 -> -187.6, x ≈ -22.35)
    east_pts = []
    for k in range(23):
        t = k / 22.0
        py = -145.6 - t * 42.0
        px = -22.75 + 0.65 * sin(t * pi)
        east_pts.append((px, py))

    def _build_louvered_wing(pts, outward_sign_fn, wave_phase):
        n_seg = len(pts) - 1
        total_s = 0.0
        arclen = [0.0]
        for i in range(n_seg):
            total_s += hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            arclen.append(total_s)

        for i in range(n_seg):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            seg_l = hypot(dx, dy)
            if seg_l < 1e-4:
                continue
            nx, ny = outward_sign_fn(dx / seg_l, dy / seg_l)
            sa, sb = arclen[i] / max(1.0, total_s), arclen[i + 1] / max(1.0, total_s)

            # Sweeping S-curved lower soffit wave canopy (Z_toe undulates 6.0..8.8 m)
            za = 6.55 + 1.55 * sin(sa * 2.1 * pi + wave_phase) - 0.35 * cos(sa * 3.2 * pi)
            zb = 6.55 + 1.55 * sin(sb * 2.1 * pi + wave_phase) - 0.35 * cos(sb * 3.2 * pi)
            ca = 28.55 + 0.75 * sin(sa * pi)
            cb = 28.55 + 0.75 * sin(sb * pi)

            # Recessed dark backing skin (0.16 m behind louver blades)
            bx0, by0 = x0 - nx * 0.16, y0 - ny * 0.16
            bx1, by1 = x1 - nx * 0.16, y1 - ny * 0.16
            root.quad((bx0, by0, za), (bx1, by1, zb), (bx1, by1, cb), (bx0, by0, ca), p["charcoal_deep"])

            # Pale silver-grey curved lower soffit canopy return (2.6 m deep into ground arcade)
            sx0, sy0 = x0 - nx * 2.65, y0 - ny * 2.65
            sx1, sy1 = x1 - nx * 2.65, y1 - ny * 2.65
            root.quad((x0, y0, za), (sx0, sy0, za - 0.25), (sx1, sy1, zb - 0.25), (x1, y1, zb), p["concrete_lt"])
            # Bright curved silver edge fascia trim following the sweeping S-wave
            root.beam((x0 + nx * 0.08, y0 + ny * 0.08, za + 0.14), (x1 + nx * 0.08, y1 + ny * 0.08, zb + 0.14), 0.18, 0.30, p["cap_bright"])
            root.beam((x0 + nx * 0.06, y0 + ny * 0.06, za + 0.56), (x1 + nx * 0.06, y1 + ny * 0.06, zb + 0.56), 0.14, 0.10, p["alloy"])
            root.beam((x0, y0, ca), (x1, y1, cb), 0.32, 0.26, p["alloy"])

            # Ground-floor arcade glass & silver colonnade columns underneath the wave canopy
            gx0, gy0 = x0 - nx * 2.35, y0 - ny * 2.35
            gx1, gy1 = x1 - nx * 2.35, y1 - ny * 2.35
            gh = min(za, zb) - 0.45
            root.quad((gx0, gy0, 0.15), (gx1, gy1, 0.15), (gx1, gy1, gh), (gx0, gy0, gh), p["shop_glass"])
            if i % 3 == 1:
                cx_c, cy_c = 0.5 * (x0 + x1) - nx * 1.15, 0.5 * (y0 + y1) - ny * 1.15
                root.cylinder((cx_c, cy_c, 0.15), (cx_c, cy_c, 0.5 * (za + zb) - 0.12), 0.34, p["alloy"], 12)

            # Dense horizontal dark charcoal metal louvers (every 0.40 m from wave toe to crown)
            z_lo = max(za, zb) + 0.82
            z_hi = min(ca, cb) - 0.28
            z_cur = z_lo
            while z_cur < z_hi:
                root.beam(
                    (x0 + nx * 0.03, y0 + ny * 0.03, z_cur),
                    (x1 + nx * 0.03, y1 + ny * 0.03, z_cur),
                    0.14,
                    0.085,
                    p["charcoal_louver"],
                )
                z_cur += 0.40

    # North wing outward normal points +Y: for +X tangent (tx=1, ty=0), (-ty, tx) = (0, +1)
    _build_louvered_wing(path_pts, lambda tx, ty: (-ty, tx), 0.35)
    # East wing outward normal points +X: for -Y tangent (tx=0, ty=-1), (-ty, tx) = (+1, 0)
    _build_louvered_wing(east_pts, lambda tx, ty: (-ty, tx), -0.55)

    # Rounded vertical charcoal-louvered cheek pillar beside North-West atrium edge (x ≈ -49.2, y ≈ -129.0)
    for k in range(52):
        zk = 7.4 + k * 0.40
        root.cylinder((-49.4, -129.4, zk), (-49.4, -129.4, zk + 0.10), 1.25, p["charcoal_louver"], 14)

    # -------------------------------------------------------------------------
    # 4. Recessed Beveled Silver-Framed Multi-Panel Screen Wall (Z = 10.8..23.8 m)
    # -------------------------------------------------------------------------
    def _framed_screen(scope, span, title_a, title_b):
        z_bot, z_top = 10.8, 23.8
        z_mid, h_scr = 0.5 * (z_bot + z_top), z_top - z_bot
        # Projecting beveled silver-aluminum picture frame
        for z_bar in (z_bot, z_top):
            scope.box((0.0, -0.26, z_bar), (span + 1.30, 0.56, 0.76), p["alloy"])
            scope.box((0.0, -0.52, z_bar), (span + 1.36, 0.10, 0.62), p["cap_bright"])
        for sgn in (-1.0, 1.0):
            scope.box((sgn * (span * 0.5 + 0.32), -0.26, z_mid), (0.72, 0.56, h_scr + 0.76), p["alloy"])
            scope.box((sgn * (span * 0.5 + 0.32), -0.52, z_mid), (0.58, 0.10, h_scr + 0.62), p["cap_bright"])
        scope.box((0.0, -0.24, z_mid), (0.46, 0.50, h_scr), p["alloy"])

        # Left half: multi-panel metallic-grid dark glass LED media screen (8x8 sub-cassettes)
        half_w = span * 0.5 - 0.35
        u_left = -span * 0.25 - 0.08
        for c in range(8):
            cw = half_w / 8.0
            uc = u_left - 0.5 * half_w + (c + 0.5) * cw
            for r in range(8):
                rh = (h_scr - 0.6) / 8.0
                zr = z_bot + 0.3 + (r + 0.5) * rh
                _pane(scope, uc, -0.10, zr - 0.46 * rh, cw - 0.07, rh * 0.92, p["slate"][(c + r) % 4])
            scope.box((uc - 0.5 * cw, -0.16, z_mid), (0.07, 0.18, h_scr - 0.5), p["alloy"])
        for r in range(1, 8):
            zr = z_bot + 0.3 + r * ((h_scr - 0.6) / 8.0)
            scope.box((u_left, -0.15, zr), (half_w, 0.14, 0.06), p["iron"])

        # Right half: light architectural promotional branding wall + crisp 3D metallic typography
        u_right = span * 0.25 + 0.08
        scope.box((u_right, -0.08, z_mid), (half_w, 0.16, h_scr - 0.5), p["ivory_stone"])
        scope.box((u_right + half_w * 0.24, -0.17, z_mid), (half_w * 0.42, 0.05, h_scr - 1.4), p["poster_warm"])
        scope.text_3d(
            title_a,
            (u_right - half_w * 0.22, -0.20, z_mid + 1.55),
            2.15,
            p["charcoal_louver"],
            local_yaw=0.0,
            max_width=half_w * 0.50,
            depth=0.11,
        )
        scope.text_3d(
            title_b,
            (u_right - half_w * 0.22, -0.20, z_mid - 1.25),
            0.88,
            p["iron"],
            local_yaw=0.0,
            max_width=half_w * 0.50,
            depth=0.08,
        )

    # Main East avenue screen wall (x = -22.25, y in [-182.5, -150.5], yaw = +pi/2)
    _framed_screen(root.child((-22.25, -166.5, 0.0), pi * 0.5), 31.0, "鼎好 DH3", "中关村科创中心")
    # North Haidian-St screen wall (y = -128.65, x in [-74.5, -52.5], yaw = pi)
    _framed_screen(root.child((-63.5, -128.65, 0.0), pi), 21.0, "鼎好广场", "DINGHAO PLAZA")

    # -------------------------------------------------------------------------
    # 5. Taller Cyan-Blue Glass Tower rising behind DH3 (matching ZGC_02_facade & ZGC_02_axis!)
    # -------------------------------------------------------------------------
    _office_tower(root, p, -55.0, -166.0, 34.0, 32.0, 12, "cyan", base=28.75, step=3.88, seed=121)
    _office_tower(root, p, -49.0, -214.0, 36.0, 38.0, 16, "ocean", base=0.15, step=3.86, seed=124)
    _office_tower(root, p, -98.0, -164.0, 32.0, 38.0, 15, "jade", base=0.15, coarse=True, seed=127)


def _east_frontage(root, p):
    """East side of Zhongguancun Avenue (LEFT in Main view).

    Includes:
      1. Foreground 2-3F warm-stone & glass retail storefronts (y in [-58.5, +24.0]),
         stepped cleanly back to x >= +31.6 inside [-20, +20] and x = +27.2 south of -20.2,
         with navy-blue & burgundy fascia and rooftop signs.
      2. Mid-ground 10F warm sand/beige punched-window slab building (x in [+29.0, +63.0],
         y in [-112.5, -62.0]) with vertical crimson-red corner banner visible above trees!
      3. Projecting 5F blue-cyan glass tech podium + stepped 13F-16F cyan/ocean towers
         further south (y in [-250, -118]).
    """
    # -------------------------------------------------------------------------
    # 1A. Foreground South-East 2-3F Retail Strip (y in [-58.5, -20.2], x in [+27.2, +53.2])
    #     Visible directly behind the red-and-white bus and yellow articulated bus!
    # -------------------------------------------------------------------------
    se_shops = (
        ("中关村图书", "sign_navy"),
        ("光学眼镜城", "burgundy"),
        ("数码快印", "sign_navy"),
        ("科技便利店", "sign_teal"),
        ("连锁大药房", "burgundy"),
    )
    se_pitch = 7.64
    se_span = se_pitch * len(se_shops)  # 38.2 m -> y in [-58.75, -20.55]
    se_ym = -39.65
    se_h = 10.25  # top at Z = 10.40 m

    # Scope facing West (-X) into Zhongguancun Avenue: yaw = -pi/2 (local +X -> -Y South, local -Y -> -X West)
    se = root.child((27.85, se_ym, 0.0), -pi * 0.5)
    se.box((0.0, 14.5, 0.15 + se_h * 0.5), (se_span, 22.8, se_h), p["ivory_stone"])
    se.box((0.0, 1.85, 7.65), (se_span - 0.4, 2.9, 4.8), p["warm_interior"])
    se.box((0.0, 12.9, se_h + 0.30), (se_span + 0.4, 26.2, 0.32), p["sand_trim"])

    for i, (label, f_key) in enumerate(se_shops):
        u = (i + 0.5) * se_pitch - 0.5 * se_span
        _storefront_bay(se.child((u, 0.0, 0.0)), p, se_pitch, i, label, f_key)
        # 2F warm cut-stone piers & recessed dark punched windows (Z = 5.65..8.55 m)
        se.box((u, -0.05, 5.42), (se_pitch - 0.04, 0.34, 0.36), p["sand_trim"])
        for w_i in (-1.0, 1.0):
            uw = u + w_i * se_pitch * 0.24
            _pane(se, uw, 0.14, 5.75, se_pitch * 0.34, 2.55, p["slate"][(i + (w_i > 0)) % 4])
            se.box((uw, -0.02, 5.68), (se_pitch * 0.38, 0.22, 0.12), p["sand_trim"])
        se.box((u - 0.5 * se_pitch, -0.04, 7.75), (0.58, 0.26, 4.95), p["ivory_stone"])
        se.box((u, -0.08, 9.75), (se_pitch - 0.04, 0.38, 0.72), p["ivory_stone"])
        if i in (1, 3):
            # Blade sign projecting to x = 27.25 - 0.62 = 26.63 (>= +26.5!)
            _double_sided_blade(se, p, u + se_pitch * 0.45, -0.58, 3.85, label, f_key)

    # Authentic Rooftop Steel Signboard Frame on 2-3F East Retail (matches dark blue/red roof signs in ZGC_02_axis!)
    for idx_r, (u_r, w_r, col_k, title_r) in enumerate((
        (-9.2, 12.8, "sign_navy", "中关村科技商务中心"),
        (7.8, 11.4, "burgundy", "海淀图书数码城"),
    )):
        se.box((u_r, 0.25, se_h + 1.18), (w_r, 0.28, 1.52), p["iron"])
        se.box((u_r, 0.08, se_h + 1.18), (w_r - 0.16, 0.08, 1.38), p[col_k])
        se.box((u_r, 0.07, se_h + 1.90), (w_r, 0.14, 0.08), p["cap_bright"])
        se.text_3d(title_r, (u_r, 0.01, se_h + 1.18), 0.64, p["sign_white"], local_yaw=0.0, max_width=w_r * 0.86, depth=0.04)

    # -------------------------------------------------------------------------
    # 1B. North-East Stepped-Back Retail Strip (y in [-19.8, +23.8], x in [+31.65, +54.5])
    #     Strictly x >= +31.0 across the entire bridge & east-stair zone [-20, +20]!
    # -------------------------------------------------------------------------
    ne_shops = (
        ("商务快餐", "burgundy"),
        ("文具办公", "sign_navy"),
        ("精品烘焙", "bronze"),
        ("通讯营业厅", "sign_teal"),
        ("便民超市", "sign_navy"),
    )
    ne_pitch = 8.68
    ne_span = ne_pitch * len(ne_shops)  # 43.4 m -> y in [-19.8, +23.6]
    ne = root.child((31.65, 1.9, 0.0), -pi * 0.5)
    ne.box((0.0, 12.2, 4.95), (ne_span, 20.6, 9.60), p["ivory_stone"])
    ne.box((0.0, 11.4, 9.92), (ne_span + 0.4, 22.8, 0.32), p["sand_trim"])
    for i, (label, f_key) in enumerate(ne_shops):
        u = (i + 0.5) * ne_pitch - 0.5 * ne_span
        _storefront_bay(ne.child((u, 0.0, 0.0)), p, ne_pitch, i + 5, label, f_key)
        for w_i in (-1.0, 1.0):
            _pane(ne, u + w_i * ne_pitch * 0.23, -0.04, 5.75, ne_pitch * 0.34, 2.50, p["slate"][(i + 1) % 4])
    # Colorful commercial graphic billboard behind east bridge stair (`ZGC_detail_01` far-left!)
    ne.box((6.5, -0.36, 4.35), (8.2, 0.12, 3.65), p["sign_white"])
    ne.box((8.8, -0.42, 4.35), (2.8, 0.06, 3.45), p["banner_red"])
    ne.cylinder((4.6, -0.40, 4.95), (4.6, -0.45, 4.95), 0.92, p["sign_navy"], 16)

    # -------------------------------------------------------------------------
    # 2. Mid-Ground 10F Warm Sand/Beige Punched-Window Slab Building (y in [-112.5, -62.0])
    #    Visible prominently above the green street trees on the left of ZGC_02_axis!
    # -------------------------------------------------------------------------
    _office_tower(
        root,
        p,
        46.0,
        -87.2,
        33.6,
        50.4,
        10,
        "slate",
        base=0.15,
        stone="sand_warm",
        step=3.86,
        seed=203,
    )
    # Signature Vertical Red-and-White Corner Banner on NW corner of beige slab building
    # Placed at (x = +28.45, y = -63.6, Z = 6.8..16.2 m) so it sits cleanly between the
    # street tree crowns and the bridge soffit cut-off in Main (ZGC_02_axis) & ZGC_detail_01!
    bx, by, bz_mid, bh = 28.45, -63.6, 11.5, 9.2
    root.box((bx + 0.42, by, bz_mid), (0.65, 0.14, bh - 1.2), p["iron"])
    root.box((bx, by, bz_mid), (0.34, 1.42, bh), p["banner_red"])
    for dz_b in (-bh * 0.5 + 0.42, bh * 0.5 - 0.42):
        root.box((bx - 0.02, by, bz_mid + dz_b), (0.38, 1.46, 0.68), p["sign_white"])
    # Vertical characters on West face (yaw = -pi/2) & North face (yaw = pi)
    for k, ch in enumerate("科春大厦招商"):
        zc = bz_mid + 3.05 - k * 1.22
        root.text_3d(ch, (bx - 0.20, by, zc), 0.86, p["sign_white"], local_yaw=-pi * 0.5, max_width=1.15, depth=0.04)
    for k, ch in enumerate("科春大厦"):
        zc = bz_mid + 2.35 - k * 1.52
        root.text_3d(ch, (bx, by + 0.74, zc), 0.28, p["sign_white"], local_yaw=pi, max_width=0.28, depth=0.02)

    # -------------------------------------------------------------------------
    # 3. Projecting 5F Cyan-Glass Tech Showroom Box + Stepped Cyan/Ocean Tech Towers
    #    (y in [-250.0, -118.0], matching left-center skyline of ZGC_02_axis!)
    # -------------------------------------------------------------------------
    # Projecting 5F reflective blue-cyan glass podium (x in [+27.6, +53.6], y in [-155.0, -118.5])
    _office_tower(root, p, 40.6, -136.8, 26.0, 36.4, 5, "cyan", base=0.15, step=4.05, seed=206)
    # Taller 16F light-ivory & ocean glass tower rising right behind it
    _office_tower(root, p, 54.0, -158.0, 34.0, 38.0, 16, "ocean", base=0.15, stone="ivory_stone", step=3.88, seed=209)
    # Stepped blue-cyan glass tech towers further south (y in [-250, -184])
    _office_tower(root, p, 46.5, -202.0, 35.0, 32.0, 13, "cyan", base=0.15, step=3.85, seed=212)
    _office_tower(root, p, 50.0, -236.0, 38.0, 28.0, 15, "ocean", base=0.15, step=3.85, seed=215)

    # Second-row east urban blocks adding depth in Offset view
    _office_tower(root, p, 98.0, -104.0, 34.0, 36.0, 15, "slate", stone="ivory_stone", coarse=True, seed=218)
    _office_tower(root, p, 102.0, -158.0, 36.0, 42.0, 18, "ocean", coarse=True, seed=221)
    _office_tower(root, p, 106.0, -225.0, 38.0, 42.0, 12, "jade", stone="ivory_stone", coarse=True, seed=224)


def _south_horizon_blocks(root, p):
    """Mid-south avenue walls and far-south horizon masses (y in [-664, -256]).

    Strictly enforces:
      - Carriageway + verges x in [-20.5, +26.5] completely open down to y = -555 m.
      - Danleng Street exclusion: ZERO geometry in x < -62.0 for y < -385.0!
      - Far-south blocks (y in [-665, -390]) strictly inside x in [-58.0, +125.0],
        with an open west T-junction mouth y in [-506, -470] for Danleng Street!
    """
    masses = (
        # Mid-south corridor (y in [-380, -258], north of y = -385)
        (-44.0, -280.0, 36.0, 38.0, 10, "jade", None),
        (50.0, -282.0, 38.0, 42.0, 11, "slate", "sand_warm"),
        (-96.0, -294.0, 34.0, 34.0, 16, "ocean", None),
        (102.0, -290.0, 36.0, 40.0, 13, "ocean", "ivory_stone"),
        (-45.0, -338.0, 36.0, 42.0, 7, "jade", None),
        (54.0, -338.0, 42.0, 44.0, 9, "cyan", None),
        # Far-south avenue corridor (y in [-552, -395], strictly x in [-56.0, +116.0])
        # Leaves y in [-506, -420] open on west for Danleng St 11F residential slab, and
        # y in [-496, -460] open on east for Danleng centerline sky notch + 14F cream/brown tower!
        (-39.5, -384.0, 32.0, 28.0, 5, "slate", "sand_warm"),
        (52.0, -412.0, 40.0, 36.0, 8, "jade", "concrete_cast"),
        (48.0, -482.0, 24.0, 16.0, 2, "ocean", None),
        (45.0, -505.0, 20.0, 21.0, 14, "slate", "sand_warm"),
        (98.0, -426.0, 36.0, 34.0, 11, "slate", "ivory_stone"),
        (-39.5, -530.0, 32.0, 36.0, 14, "ocean", None),
        (54.0, -536.0, 38.0, 34.0, 10, "ocean", "ivory_stone"),
        # Horizon closure blocks south of y = -555 (y in [-662, -568], x in [-55.5, +74.0])
        (-37.0, -588.0, 35.0, 36.0, 11, "ocean", "ivory_stone"),
        (4.0, -605.0, 42.0, 32.0, 5, "slate", "sand_warm"),
        (52.0, -588.0, 40.0, 38.0, 12, "slate", None),
        (-34.0, -640.0, 36.0, 36.0, 15, "cyan", None),
        (4.0, -644.0, 28.0, 32.0, 8, "jade", "concrete_cast"),
        (44.0, -642.0, 36.0, 36.0, 11, "ocean", "ivory_stone"),
        # Inferred warm mid-rise at the far left of the Danleng T junction.
        (57.0, -453.0, 36.0, 28.0, 9, "slate", "sand_warm"),
    )
    for idx, (mx, my, mw, md, fls, skin, stone) in enumerate(masses):
        _office_tower(
            root,
            p,
            mx,
            my,
            mw,
            md,
            fls,
            skin,
            base=0.15,
            stone=stone,
            coarse=True,
            seed=300 + idx,
        )


def _haidian_west_dinghao_dh3(root, p):
    """Georeferenced Haidian Street NW Dinghao Plaza DH3 sector (`Ref_ZGC_02_facade`).

    Served camera: `eye_local = (-108.3, -75.1, 2.5)`, `heading = 318.41 deg` (NW),
    `pitch = +6.49 deg`, `hfov = 86 deg`. All geometry stays strictly inside
    `x in [-242.0, -83.0], y in [-59.5, +46.0]` (inside core `y <= +73.4` and hidden
    behind `_west_kemao_complex` from `Main` & `Offset`).
    """
    # -------------------------------------------------------------------------
    # 1. Foreground-Right NE Corner Terracotta-Mullioned Curtain-Wall Office Building
    #    (`x in [-111.2, -84.0], y in [-56.5, -16.5], Z = 0.15..38.8 m`, `ZGC_02_facade` right!)
    # -------------------------------------------------------------------------
    rx0, rx1 = -111.2, -84.0
    ry0, ry1 = -56.5, -16.5
    rxm, rw = 0.5 * (rx0 + rx1), rx1 - rx0
    rym, rd = 0.5 * (ry0 + ry1), ry1 - ry0
    rh = 38.4
    root.box((rxm, rym, 0.15 + rh * 0.5), (rw - 0.6, rd - 0.6, rh - 0.1), p["warm_interior"])
    root.box((rxm, rym, 0.72), (rw, rd, 1.14), p["granite_dark"])
    for fl in range(10):
        zf = 1.30 + fl * 3.70
        root.box((rxm, rym, zf + 0.12), (rw - 0.3, rd - 0.3, 0.22), p["floor_slab"])
    # South & West curtain-wall faces with prominent terracotta-brown pilasters (`ZGC_02_facade` right!)
    for fx, fy, fsp, fyaw in ((rxm, ry0, rw, 0.0), (rx0, rym, rd, -pi * 0.5)):
        fs = root.child((fx, fy, 0.0), fyaw)
        n_m = max(6, round(fsp / 2.25))
        dm = fsp / n_m
        for k in range(n_m + 1):
            uk = -0.5 * fsp + k * dm
            mw = 0.62 if k in (0, n_m) else (0.42 if k % 3 == 0 else 0.12)
            mm = p["terracotta_mull"] if (k in (0, n_m) or k % 3 == 0) else p["iron"]
            fs.box((uk, -0.08, 0.15 + rh * 0.5), (mw, 0.28, rh), mm)
        for k in range(n_m):
            uc = (k + 0.5) * dm - 0.5 * fsp
            for fl in range(10):
                zb = 1.30 + fl * 3.70
                _pane(fs, uc, 0.02, zb, dm - 0.14, 3.44, p["cyan"][(k + fl) % 4])
                fs.box((uc, -0.03, zb + 3.54), (dm - 0.04, 0.16, 0.20), p["iron"])

    # -------------------------------------------------------------------------
    # 2. Hero Center Landmark: Dinghao Plaza DH3 (`鼎好大厦 DH3`, NW Corner across Intersection)
    #    SE Bowed Dark-Charcoal Louvered Corner at `(-141.5, -51.0)`, Left Cantilevered
    #    Triangular Roof Hood & 24.6m Atrium (`x in [-180, -151]`), Right Framed Grid/Ad Wall
    #    & Sweeping S-Wave Canopy (`x = -136.5, y in [-47, +4]`).
    # -------------------------------------------------------------------------
    root.box((-156.5, -24.5, 14.3), (38.0, 52.0, 28.2), p["atrium_core"])

    # 2A. Left Wing (`x in [-177.5, -151.0], y in [-53.8, -36.5]`): 24.6m Green-Tinted Glass Atrium!
    ax0, ax1 = -177.5, -151.0
    ay0 = -53.8
    at_h = 24.55
    for fl in range(1, 6):
        zf = 0.15 + fl * 4.05
        root.box((-164.2, -45.5, zf), (24.5, 15.0, 0.28), p["floor_slab"])
    for cx_a in (-155.0, -161.5, -168.0, -174.0):
        root.cylinder((cx_a, -50.8, 0.15), (cx_a, -50.8, at_h), 0.36, p["concrete_lt"], 14)

    # South & West glazed atrium curtain walls
    at_s = root.child((-164.25, ay0, 0.0), 0.0)
    aw_s = ax1 - ax0
    nm_s = 12
    dm_s = aw_s / nm_s
    for c in range(nm_s):
        uc = (c + 0.5) * dm_s - 0.5 * aw_s
        for r in range(6):
            _pane(at_s, uc, 0.0, 0.25 + r * 4.02, dm_s - 0.08, 3.92, p["atrium_glass"])
        at_s.box((uc - 0.5 * dm_s, -0.05, at_h * 0.5), (0.08, 0.18, at_h), p["charcoal_louver"])
    at_w = root.child((ax0, -45.2, 0.0), -pi * 0.5)
    for c in range(8):
        uc = (c - 3.5) * 2.15
        for r in range(6):
            _pane(at_w, uc, 0.0, 0.25 + r * 4.02, 2.06, 3.92, p["atrium_glass"])
        at_w.box((uc - 1.07, -0.05, at_h * 0.5), (0.08, 0.18, at_h), p["charcoal_louver"])
    root.box((ax1 + 0.24, ay0 - 0.15, at_h * 0.5 + 0.15), (0.58, 0.85, at_h), p["alloy"])

    # Dramatic Cantilevered South-West Triangular Roof Hood overhanging to `(-182.5, -61.2, 25.4)`!
    hood_nw = [
        (-150.6, -54.4),
        (-182.5, -61.2),   # Sharp cantilevered triangular apex (`ZGC_02_facade` upper-left!)
        (-179.0, -35.8),
        (-150.6, -38.5),
    ]
    root.prism(hood_nw, 24.72, 25.38, p["charcoal_louver"], cap_bottom=True, cap_top=True)
    for (xa, ya), (xb, yb) in zip(hood_nw[:3], hood_nw[1:3]):
        root.beam((xa, ya, 25.10), (xb, yb, 25.10), 0.30, 0.66, p["cap_bright"])
        root.beam((xa, ya, 24.70), (xb, yb, 24.70), 0.44, 0.14, p["alloy"])
    for tr_i in (0.22, 0.48, 0.74):
        root.beam((-151.5, -52.0 + tr_i * 11.0, 24.68), (-181.8, -60.6 + tr_i * 16.0, 24.68), 0.18, 0.10, p["alloy"])

    # 2B. Bowed Dark-Charcoal Horizontal-Louvered SE Corner & East Wing (`ZGC_02_facade` center!)
    louver_pts = [(-150.8, -54.0), (-145.0, -53.2), (-140.4, -51.6), (-137.4, -48.6), (-136.5, -44.2)]
    for k in range(12):
        t = (k + 1) / 12.0
        louver_pts.append((-136.5 - 0.35 * sin(t * pi), -44.2 + t * 47.5))
    n_lp = len(louver_pts) - 1
    tot_l = sum(hypot(louver_pts[i + 1][0] - louver_pts[i][0], louver_pts[i + 1][1] - louver_pts[i][1]) for i in range(n_lp))
    acc_l = 0.0
    for i in range(n_lp):
        (x0, y0), (x1, y1) = louver_pts[i], louver_pts[i + 1]
        seg = hypot(x1 - x0, y1 - y0)
        if seg < 1e-4:
            continue
        # Outward normal pointing SE / East (`+dy/seg, -dx/seg` for counter-clockwise West->East->North trace!)
        nx, ny = (y1 - y0) / seg, -(x1 - x0) / seg
        sa, sb = acc_l / tot_l, (acc_l + seg) / tot_l
        acc_l += seg
        # Sweeping S-curved lower soffit wave (`Z` rises over the right arcade as in ZGC_02_facade!)
        za = 6.35 + 1.85 * sin(max(0.0, sa - 0.25) * 2.4 * pi)
        zb = 6.35 + 1.85 * sin(max(0.0, sb - 0.25) * 2.4 * pi)
        # Sloped roof crown: peaks at 29.4m on the SE charcoal corner, slopes gently north to 23.2m!
        ca = 29.35 - 6.10 * max(0.0, (sa - 0.20) / 0.80)
        cb = 29.35 - 6.10 * max(0.0, (sb - 0.20) / 0.80)

        bx0, by0 = x0 - nx * 0.16, y0 - ny * 0.16
        bx1, by1 = x1 - nx * 0.16, y1 - ny * 0.16
        root.quad((bx0, by0, za), (bx1, by1, zb), (bx1, by1, cb), (bx0, by0, ca), p["charcoal_deep"])
        sx0, sy0 = x0 - nx * 2.60, y0 - ny * 2.60
        sx1, sy1 = x1 - nx * 2.60, y1 - ny * 2.60
        root.quad((x0, y0, za), (sx0, sy0, za - 0.22), (sx1, sy1, zb - 0.22), (x1, y1, zb), p["concrete_lt"])
        root.beam((x0 + nx * 0.08, y0 + ny * 0.08, za + 0.14), (x1 + nx * 0.08, y1 + ny * 0.08, zb + 0.14), 0.18, 0.30, p["cap_bright"])
        root.beam((x0, y0, ca), (x1, y1, cb), 0.30, 0.24, p["alloy"])

        gx0, gy0 = x0 - nx * 2.30, y0 - ny * 2.30
        gx1, gy1 = x1 - nx * 2.30, y1 - ny * 2.30
        gh = min(za, zb) - 0.40
        root.quad((gx0, gy0, 0.15), (gx1, gy1, 0.15), (gx1, gy1, gh), (gx0, gy0, gh), p["shop_glass"])
        if i % 2 == 1:
            cx_c, cy_c = 0.5 * (x0 + x1) - nx * 1.15, 0.5 * (y0 + y1) - ny * 1.15
            root.cylinder((cx_c, cy_c, 0.15), (cx_c, cy_c, 0.5 * (za + zb) - 0.10), 0.32, p["alloy"], 12)

        zc = max(za, zb) + 0.72
        z_top_l = min(ca, cb) - 0.24
        while zc < z_top_l:
            root.beam((x0 + nx * 0.03, y0 + ny * 0.03, zc), (x1 + nx * 0.03, y1 + ny * 0.03, zc), 0.14, 0.085, p["charcoal_louver"])
            zc += 0.38

    # 2C. Recessed Beveled Silver-Framed Multi-Panel Grid & Commercial Ad Wall on East Wing
    #     (`x = -136.4, y in [-43.5, -6.5], Z = 10.6..22.4 m`, facing +X East, yaw = +pi/2!)
    fw = root.child((-136.35, -25.0, 0.0), pi * 0.5)
    f_span = 36.0
    fz0, fz1 = 10.6, 22.4
    fzm, fh = 0.5 * (fz0 + fz1), fz1 - fz0
    for zb_f in (fz0, fz1):
        fw.box((0.0, -0.26, zb_f), (f_span + 1.2, 0.54, 0.72), p["alloy"])
        fw.box((0.0, -0.52, zb_f), (f_span + 1.3, 0.10, 0.58), p["cap_bright"])
    for sg_f in (-1.0, 1.0):
        fw.box((sg_f * (f_span * 0.5 + 0.30), -0.26, fzm), (0.68, 0.54, fh + 0.72), p["alloy"])
    fw.box((-2.0, -0.24, fzm), (0.44, 0.48, fh), p["alloy"])
    # Left/South half (`u in [-17.6, -2.3]`): 6x8 metallic dark glass louver grid!
    gw_l = 15.2
    u_gl = -9.9
    for c in range(6):
        cw = gw_l / 6.0
        uc = u_gl - 0.5 * gw_l + (c + 0.5) * cw
        for r in range(8):
            rh_g = (fh - 0.6) / 8.0
            zr = fz0 + 0.3 + (r + 0.5) * rh_g
            _pane(fw, uc, -0.10, zr - 0.46 * rh_g, cw - 0.07, rh_g * 0.92, p["slate"][(c + r) % 4])
        fw.box((uc - 0.5 * cw, -0.16, fzm), (0.08, 0.18, fh - 0.5), p["alloy"])
    # Right/North half (`u in [-1.7, +17.6]`): bright white & rose-pink commercial ad mural (`ZGC_02_facade`!)
    fw.box((7.9, -0.08, fzm), (19.0, 0.16, fh - 0.5), p["ivory_stone"])
    fw.box((13.4, -0.17, fzm), (7.4, 0.05, fh - 1.2), p["poster_rose"])
    fw.text_3d("Z  鼎好 DH3", (3.6, -0.20, fzm + 1.5), 1.85, p["concrete_cast"], local_yaw=0.0, max_width=9.8, depth=0.08)
    fw.text_3d("中关村科创中心", (3.6, -0.20, fzm - 1.4), 0.92, p["iron"], local_yaw=0.0, max_width=9.4, depth=0.06)

    # 2D. 2023-01 Dark-Green Ground Construction Hoarding (`施工围挡`, `Z = 0.15..2.55 m`)
    hoard_segs = ((-182.0, -59.5, -152.0, -58.8), (-152.0, -58.8, -135.8, -55.8), (-135.8, -55.8, -135.4, -32.0))
    for hx0, hy0, hx1, hy1 in hoard_segs:
        root.beam((hx0, hy0, 1.35), (hx1, hy1, 1.35), 0.14, 2.40, p["hoard_green"])
        root.beam((hx0, hy0, 2.58), (hx1, hy1, 2.58), 0.18, 0.08, p["cap_bright"])
    root.box((-144.8, -57.2, 1.45), (5.2, 0.18, 1.15), p["poster_cool"])

    # Vertical terracotta-brown stairwell stripes & stepped crown on the 14F residential tower `(45, -505)` (`ZGC_03_axis`!)
    for sy_r in (-4.8, 4.8):
        root.box((34.92, -505.0 + sy_r, 27.1), (0.28, 2.4, 53.6), p["terracotta_mull"])
    root.box((45.0, -505.0, 56.2), (8.4, 9.2, 3.2), p["sand_trim"])

    # -------------------------------------------------------------------------
    # 3. Sinosteel Plaza (`中钢国际大厦`) Curved/Angled Cyan-Blue Glass Tower behind DH3
    #    (`x in [-156.0, -124.0], y in [+8.0, +42.0], Z = 0.15..52.5 m`, strictly `y <= +42 < +73.4`!)
    # -------------------------------------------------------------------------
    _office_tower(root.child((-141.0, 24.0, 0.0), 0.34), p, 0.0, 0.0, 34.0, 30.0, 13, "cyan", base=0.15, step=3.95, seed=412)

    # -------------------------------------------------------------------------
    # 4. Far-Left Midrise West-Zone Commercial Block (`x in [-232.0, -190.0], y in [-56.0, -24.0]`)
    # -------------------------------------------------------------------------
    _office_tower(root, p, -211.0, -40.0, 42.0, 32.0, 5, "slate", base=0.15, stone="ivory_stone", step=3.80, seed=415)
    _office_tower(root, p, -230.0, -8.0, 32.0, 32.0, 11, "cyan", base=0.15, coarse=True, seed=418)


def build_blocks(ir, root):
    """Assemble Zhongguancun Avenue urban frontages in the caller's TransformScope."""
    p = _palette(ir)
    _west_kemao_complex(root, p)
    _dinghao_dh3(root, p)
    _haidian_west_dinghao_dh3(root, p)
    _east_frontage(root, p)
    _south_horizon_blocks(root, p)
