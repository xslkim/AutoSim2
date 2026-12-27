"""Chengfu Road north-clipped tech-park/institutional blocks & south academic street wall.

Authored in local metric ENU coordinates relative to `origin = (-11293.0, 8965.1, 0.0)`:
  +X = East (along Chengfu Road), +Y = North, +Z = Up (sidewalk datum = +0.15 m)

CRITICAL NEAR-BOUNDARY CLIP INVARIANT:
  North tile edge `Y_enu = 9000.0 m` lies at `y_local = +34.90 m`.
  Every northern building back is explicitly constructed as a watertight flush rear
  facade at `y_local <= +34.58 m` (zero overhanging north cornices or ledges), keeping
  100% of vertices strictly below `y_local <= +34.60 m`!

Spatial exclusions honored:
  - TusPark Qidi Towers landmark plot (`x in [-19.0, +51.0], y >= +15.5`) left open.
  - Full Chengfu Road carriageway, medians, tree rows & sidewalks (`y in [-11.6, +17.6]`)
    left open across all `x in [-102.0, +142.0]`.
"""

from math import pi
from random import Random

_MAX_NORTH_Y = 34.48


def _palette(ir):
    def make(name, color, kind="plain", rough=0.63, metal=0.0, emit=0.0):
        return ir.mat(
            "CF_B_" + name,
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Architectural stones, masonry & concrete
        "ivory_stone": make("ivory_stone", "#d2cec3", rough=0.65),
        "pale_precast": make("pale_precast", "#c5c6c0", rough=0.68),
        "warm_sand": make("warm_sand", "#c6b59c", rough=0.69),
        "sand_trim": make("sand_trim", "#d8ccb7", rough=0.64),
        "acad_terra": make("acad_terra", "#934b3d", rough=0.72),
        "granite_dark": make("granite_dark", "#494c50", rough=0.73),
        "granite_mid": make("granite_mid", "#6c6e6a", rough=0.72),
        "concrete_roof": make("concrete_roof", "#949590", rough=0.77),
        # Interior backing cavities, floor slabs & counters
        "interior_dark": make("interior_dark", "#21252c", rough=0.84),
        "floor_slab": make("floor_slab", "#3a3f47", rough=0.75),
        "wood_shelf": make("wood_shelf", "#785a42", rough=0.62),
        "blind_linen": make("blind_linen", "#aaa496", rough=0.78),
        # Metals
        "alloy": make("alloy", "#a4a9ad", "metal", 0.33, 0.64),
        "silver_panel": make("silver_panel", "#b9bfc3", "metal", 0.29, 0.66),
        "iron_dark": make("iron_dark", "#373c42", "metal", 0.43, 0.48),
        "bronze": make("bronze", "#7a5e4b", "metal", 0.38, 0.56),
        # Commercial signage & interior lighting
        "sign_navy": make("sign_navy", "#1d3e66", "paint", 0.36, 0.12),
        "sign_burgundy": make("sign_burgundy", "#82252d", "paint", 0.38, 0.10),
        "sign_teal": make("sign_teal", "#1c676d", "paint", 0.38, 0.10),
        "sign_forest": make("sign_forest", "#1f593f", "paint", 0.39, 0.08),
        "sign_white": make("sign_white", "#ece9e0", "plain", 0.34, 0.0, emit=0.26),
        "sign_gold": make("sign_gold", "#e7bd64", "metal", 0.30, 0.50, emit=0.16),
        "cove_lamp": make("cove_lamp", "#f6e3b6", "plain", 0.34, 0.0, emit=0.90),
        # Semi-transparent storefront glass (backed by recessed dark cavities)
        "shop_glass": make("shop_glass", "#8bb0b8", "glass", 0.10, 0.06),
    }
    for key, tones in (
        ("silver_glass", ("#6c8291", "#7a909f", "#738998", "#647a88")),
        ("slate_glass", ("#3d4c58", "#465663", "#4c5c69", "#384651")),
        ("cyan_glass", ("#456b7a", "#537b8a", "#4c7382", "#3f6371")),
    ):
        p[key] = [
            make(f"{key}_{i}", c, "facade_glass", 0.14 + 0.018 * i, 0.35)
            for i, c in enumerate(tones)
        ]
    return p


def _pane(scope, x, y, z, width, height, mat):
    """Outward vertical quad in scope XZ plane facing local -Y."""
    a, b = x - width * 0.5, x + width * 0.5
    scope.quad((a, y, z), (b, y, z), (b, y, z + height), (a, y, z + height), mat)


def _shopfront(bay, p, pitch, idx, title, fascia_key, *, z_base=0.15):
    """Ground-floor university-avenue shopfront with clear glass, dark room, shelves & sign."""
    half = pitch * 0.5
    room_h = 3.92

    # Recessed dark interior cavity (+0.32..+3.10 m) — zero coplanar overlap with glass at y=0.12
    bay.box((0.0, 3.00, z_base + room_h * 0.5), (pitch - 0.24, 0.20, room_h), p["interior_dark"])
    bay.box((0.0, 1.65, z_base + 0.04), (pitch - 0.24, 2.80, 0.08), p["floor_slab"])
    bay.box((0.0, 1.62, z_base + room_h - 0.06), (pitch - 0.24, 2.85, 0.12), p["iron_dark"])
    bay.box((0.0, 0.95, z_base + room_h - 0.14), (pitch * 0.66, 0.20, 0.05), p["cove_lamp"])

    for sgn in (-1.0, 1.0):
        px = sgn * (half - 0.17)
        bay.box((px, 1.42, z_base + room_h * 0.5), (0.32, 3.05, room_h), p["granite_dark"])
        bay.box((px, -0.14, z_base + room_h * 0.5), (0.26, 0.06, room_h), p["alloy"])

        wx = sgn * (half * 0.5 + 0.42)
        ww = max(0.90, half - 1.22)
        bay.box((wx, 0.15, z_base + 0.24), (ww, 0.32, 0.48), p["granite_dark"])
        bay.box((wx, 0.04, z_base + 0.50), (ww + 0.04, 0.20, 0.05), p["alloy"])
        _pane(bay, wx, 0.12, z_base + 0.53, ww, 3.18, p["shop_glass"])

        # Interior wooden bookshelves / display tables visible through clear shop_glass
        bay.box((wx, 1.45, z_base + 0.46), (ww * 0.76, 0.52, 0.84), p["wood_shelf"])
        for sh in range(3):
            zs = z_base + 0.92 + sh * 0.70
            bay.box((wx, 2.48, zs), (ww * 0.82, 0.32, 0.05), p["wood_shelf"])
            bay.box(
                (wx + sgn * 0.12, 2.45, zs + 0.17),
                (ww * 0.44, 0.22, 0.26),
                p[("sign_navy", "bronze", "sign_burgundy")[(idx + sh) % 3]],
            )

        # Recessed double glass entrance doors
        bay.box((sgn * 0.94, 0.38, z_base + 1.86), (0.075, 0.70, 3.72), p["iron_dark"])
        _pane(bay, sgn * 0.46, 0.68, z_base + 0.04, 0.87, 2.60, p["shop_glass"])
        bay.box((sgn * 0.13, 0.60, z_base + 1.20), (0.04, 0.05, 0.58), p["silver_panel"])

    _pane(bay, 0.0, 0.12, z_base + 2.72, 1.82, 1.00, p["shop_glass"])
    bay.box((0.0, 0.36, z_base + 2.68), (1.88, 0.68, 0.08), p["alloy"])

    # Short, asymmetric canopies and display cases separate adjacent premises.
    if idx % 4 == 1 and title in ("科技支行网点", "智能技术展厅", "智能硬件馆", "外文学术书社"):
        bay.box((0,-.55,z_base+3.82),(pitch-.56,1.14,.10),p["iron_dark"])
        bay.box((0,-1.10,z_base+3.76),(pitch-.60,.063,.14),p[fascia_key])
        for u in (-half+1.,half-1.):
            bay.cylinder((u,-.99,z_base+3.88),(u,-.32,z_base+4.73),.021,p["alloy"],6)
    if idx % 3 != 2:
        x = .31*pitch
        bay.box((x,.062,z_base+1.9),(1.16,.06,1.52),p["iron_dark"])
        bay.box((x,.02,z_base+1.9),(1.04,.04,1.4),p["blind_linen"])
        for j in range(4):
            bay.box((x-.09,-.015,z_base+1.45+.22*j),(.77-.06*j,.035,.081),p[fascia_key])

    # Outward fascia signboard cassette (`y = -0.32`, local_yaw=0 always faces scope's outward -Y!)
    bay.box((0.0, -0.08, z_base + 4.40), (pitch - 0.05, 0.38, 0.98), p["iron_dark"])
    bay.box((0.0, -0.29, z_base + 4.40), (pitch - 0.10, 0.05, 0.88), p[fascia_key])
    for dz in (3.93, 4.87):
        bay.box((0.0, -0.30, z_base + dz), (pitch - 0.06, 0.10, 0.05), p["silver_panel"])
    if title:
        t_mat = p["sign_gold"] if (idx % 3 == 1) else p["sign_white"]
        bay.text_3d(
            title,
            (0.0, -0.34, z_base + 4.39),
            0.48,
            t_mat,
            local_yaw=0.0,
            max_width=pitch * 0.80,
            depth=0.032,
        )


def _north_clipped_building(
    root,
    p,
    x0,
    x1,
    y_south,
    floors,
    wall_key,
    glass_key,
    shops,
    *,
    curtain_wall=False,
    step=3.76,
    seed=0,
):
    """Build a north-side building strictly clipped with a watertight flush back at `_MAX_NORTH_Y`.

    Guarantees ZERO vertex exceeds `y = _MAX_NORTH_Y + 0.02 = 34.58 m <= 34.65 m`!
    """
    rng = Random(seed)
    y_north = _MAX_NORTH_Y
    w = x1 - x0
    d = y_north - y_south
    xc = 0.5 * (x0 + x1)
    yc = 0.5 * (y_south + y_north)
    z_base = 0.15
    podium_h = 5.05
    total_h = podium_h + (floors - 1) * step

    # Recessed dark interior core (`y_max = y_north - 0.24`) & floor slabs
    root.box(
        (xc, yc + 0.6, z_base + podium_h + 0.5 * (total_h - podium_h)),
        (w - 0.64, d - 1.50, total_h - podium_h - 0.08),
        p["interior_dark"],
    )
    for fl in range(1, floors):
        zf = z_base + podium_h + (fl - 1) * step + 0.12
        root.box((xc, yc + 0.4, zf), (w - 0.30, d - 1.10, 0.22), p["floor_slab"])

    # Watertight Clipped North Rear Wall at `y in [y_north - 0.24, y_north]` (NO north overhang!)
    root.box((xc, y_north - 0.12, z_base + total_h * 0.5), (w, 0.24, total_h), p[wall_key])
    # Flush rear parapet cap (`y_max = y_north = 34.56 m`)
    root.box((xc, y_north - 0.16, z_base + total_h + 0.22), (w, 0.32, 0.44), p[wall_key])

    # 1F South-Facing Storefront Colonnade (`y = y_south`, facing -Y South toward Chengfu Rd, yaw = 0.0)
    sf = root.child((xc, y_south, 0.0), 0.0)
    n_sh = len(shops)
    pitch = w / n_sh
    for i, (sh_name, fk) in enumerate(shops):
        u = (i + 0.5) * pitch - 0.5 * w
        _shopfront(sf.child((u, 0.0, 0.0)), p, pitch, i, sh_name, fk, z_base=z_base)
    # 1F deep rear mass behind 3.1m shop cavities (`y in [y_south + 3.15, y_north - 0.24]`)
    rear_d = (y_north - 0.24) - (y_south + 3.15)
    if rear_d > 0.5:
        root.box((xc, y_south + 3.15 + 0.5 * rear_d, z_base + podium_h * 0.5), (w - 0.2, rear_d, podium_h), p["granite_mid"])
    sf.box((0.0, -0.12, z_base + podium_h - 0.08), (w + 0.30, 0.36, 0.26), p["silver_panel"])

    # Upper Floors (`2F..floors`) on South (`y = y_south`), West (`x = x0`), and East (`x = x1`) faces
    faces = (
        (xc, y_south, w, 0.0),
        (x0, yc, d, -pi * 0.5),
        (x1, yc, d, pi * 0.5),
    )
    for f_idx, (fx, fy, span, fyaw) in enumerate(faces):
        side = root.child((fx, fy, 0.0), fyaw)
        # Note: for West/East faces (`f_idx in (1, 2)`), local X runs along Y; keep cornice/mullions <= y_north!
        mod_t = 2.15 if curtain_wall else 3.35
        n_c = max(3, round(span / mod_t))
        mod = span / n_c

        for fl in range(1, floors):
            zb = z_base + podium_h + (fl - 1) * step
            if curtain_wall:
                sp_h = 0.84
                win_h = step - sp_h - 0.04
                side.box((0.0, 0.05, zb + sp_h * 0.5), (span - 0.04, 0.14, sp_h), p["iron_dark"])
                side.box((0.0, -0.06, zb + sp_h - 0.08), (span - 0.02, 0.16, 0.14), p["silver_panel"])
                for c_i in range(n_c):
                    uc = (c_i + 0.5) * mod - 0.5 * span
                    _pane(side, uc, 0.0, zb + sp_h + 0.02, mod - 0.07, win_h, p[glass_key][rng.choice((0, 0, 1, 2, 2, 3))])
                    if rng.random() < 0.16:
                        drop = win_h * rng.uniform(0.18, 0.48)
                        _pane(side, uc, -0.012, zb + sp_h + 0.02 + win_h - drop, mod - 0.16, drop, p["blind_linen"])
            else:
                sp_bot, win_h = 0.88, step - 1.48
                top_h = step - sp_bot - win_h
                # Horizontal stone ribbon spandrel ledges (`WDK_01_facade` right horizon signature!)
                side.box((0.0, 0.08, zb + sp_bot * 0.5), (span - 0.02, 0.22, sp_bot), p[wall_key])
                side.box((0.0, -0.05, zb + sp_bot - 0.07), (span, 0.14, 0.14), p["sand_trim"])
                side.box((0.0, 0.08, zb + sp_bot + win_h + top_h * 0.5), (span - 0.02, 0.22, top_h), p[wall_key])
                for c_i in range(n_c):
                    uc = (c_i + 0.5) * mod - 0.5 * span
                    _pane(side, uc, 0.14, zb + sp_bot, mod * 0.78, win_h, p[glass_key][rng.choice((0, 0, 1, 2, 2, 3))])
                    if c_i > 0:
                        side.box((uc - 0.5 * mod, 0.09, zb + sp_bot + win_h * 0.5), (mod * 0.22, 0.18, win_h), p[wall_key])

        # Vertical mullions / corner stone pilasters
        if curtain_wall:
            for c_i in range(n_c + 1):
                um = -0.5 * span + c_i * mod
                if f_idx in (1, 2) and abs(um) > 0.5 * span - 0.08:
                    continue
                side.box(
                    (um, -0.06, z_base + podium_h + 0.5 * (total_h - podium_h)),
                    (0.075, 0.18, total_h - podium_h),
                    p["silver_panel" if c_i % 3 == 0 else "alloy"],
                )
        for sgn in (-1.0, 1.0):
            # Keep corner pilaster flush on north edge so y never exceeds y_north!
            if (f_idx == 1 and sgn < 0) or (f_idx == 2 and sgn > 0):
                continue
            side.box((sgn * (0.5 * span - 0.35), -0.03, z_base + total_h * 0.5), (0.68, 0.14, total_h), p[wall_key])

    # Roof Cornice Overhang on South, West & East ONLY (flush at `y_north` on the North!)
    oh = 0.32
    cornice_y0 = y_south - oh
    cornice_y1 = y_north  # STRICTLY FLUSH AT NORTH CLIP PLANE!
    root.box(
        (xc, 0.5 * (cornice_y0 + cornice_y1), z_base + total_h + 0.16),
        (w + 2.0 * oh, cornice_y1 - cornice_y0, 0.32),
        p["silver_panel" if curtain_wall else "sand_trim"],
    )
    # Recessed rooftop mechanical penthouse safely south of `y_north - 2.2 m`
    ph_y0, ph_y1 = y_south + 3.2, min(y_north - 2.2, y_south + d * 0.68)
    if ph_y1 > ph_y0 + 1.5:
        root.box(
            (xc + 0.05 * w, 0.5 * (ph_y0 + ph_y1), z_base + total_h + 1.25),
            (w * 0.46, ph_y1 - ph_y0, 1.90),
            p["concrete_roof"],
        )


def _south_ensemble(
    root,
    p,
    x0,
    x1,
    y_front,
    depth,
    podium_floors,
    shops,
    towers,
    podium_wall,
    seed,
):
    """Articulated South-Side Chengfu Rd commercial podium + upper academic/office slabs.

    `y_front` (e.g. `-12.25 m`) faces `+Y` North toward Chengfu Road (`yaw = pi`), keeping
    all projecting fascias and blade signs strictly `y <= -11.80 m < -11.60 m`!
    """
    rng = Random(seed)
    w = x1 - x0
    xc = 0.5 * (x0 + x1)
    yc = y_front - 0.5 * depth
    z_base = 0.15
    pod_h = 4.95 + (podium_floors - 1) * 3.70

    # Podium backing mass & recessed dark interior behind 2F windows
    root.box((xc, yc - 1.5, z_base + pod_h * 0.5), (w, depth - 3.0, pod_h), p[podium_wall])
    if podium_floors >= 2:
        root.box((xc, y_front - 1.7, z_base + 4.95 + 0.5 * (pod_h - 4.95)), (w - 0.4, 2.8, pod_h - 4.95), p["interior_dark"])

    # North-facing 1F Storefronts (`yaw = pi`: local -Y -> +Y North toward Chengfu Road!)
    nf = root.child((xc, y_front, 0.0), pi)
    n_sh = len(shops)
    pitch = w / n_sh
    for i, (sh_name, fk) in enumerate(shops):
        u = (i + 0.5) * pitch - 0.5 * w
        _shopfront(nf.child((u, 0.0, 0.0)), p, pitch, i, sh_name, fk, z_base=z_base)
        if podium_floors >= 2:
            for sub in (-0.25, 0.25):
                _pane(nf, u + sub * pitch, 0.12, z_base + 5.45, pitch * 0.40, 2.45, p["slate_glass"][(i + (sub > 0)) % 4])
            nf.box((u - 0.5 * pitch, 0.04, z_base + 6.75), (0.52, 0.22, 3.60), p[podium_wall])
        # Subtle perpendicular blade sign (`y_front + 0.38 <= -12.25 + 0.42 = -11.83 < -11.60`!)
        if i % 3 == 1:
            ub = u + pitch * 0.46
            nf.box((ub, -0.22, z_base + 3.65), (0.12, 0.42, 1.45), p[fk])

    nf.box((0.0, -0.10, z_base + pod_h - 0.10), (w + 0.32, 0.34, 0.28), p["sand_trim"])

    # Upper Academic / Tech Office Slabs above Podium
    for t_idx, (tx0, tx1, ty0, ty1, fls, wall_k, glass_k, is_cw) in enumerate(towers):
        tw, td = tx1 - tx0, ty1 - ty0
        txc, tyc = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
        step = 3.72
        th = fls * step
        zb_t = z_base + pod_h
        blk = root.child((txc, tyc, zb_t))
        blk.box((0.0, 0.0, th * 0.5), (tw - 0.60, td - 0.60, th - 0.08), p["interior_dark"])
        for fl in range(0, fls, 2):
            blk.box((0.0, 0.0, fl * step + 0.12), (tw - 0.28, td - 0.28, 0.22), p["floor_slab"])

        sides = ((0.0, -td * 0.5, tw), (tw * 0.5, 0.0, td), (0.0, td * 0.5, tw), (-tw * 0.5, 0.0, td))
        for f_i, (dx, dy, sp) in enumerate(sides):
            sd = blk.child((dx, dy, 0.0), f_i * pi * 0.5)
            nc = max(3, round(sp / (2.3 if is_cw else 3.5)))
            md = sp / nc
            for fl in range(fls):
                zf = fl * step
                if is_cw:
                    sd.box((0.0, 0.04, zf + 0.40), (sp - 0.02, 0.14, 0.80), p["iron_dark"])
                    sd.box((0.0, -0.05, zf + 0.76), (sp, 0.14, 0.12), p["alloy"])
                    for c_i in range(nc):
                        uc = (c_i + 0.5) * md - 0.5 * sp
                        _pane(sd, uc, 0.0, zf + 0.82, md - 0.07, step - 0.86, p[glass_k][rng.choice((0, 1, 2, 2, 3))])
                else:
                    sd.box((0.0, 0.08, zf + 0.44), (sp, 0.20, 0.88), p[wall_k])
                    sd.box((0.0, 0.08, zf + step - 0.32), (sp, 0.20, 0.64), p[wall_k])
                    for c_i in range(nc):
                        uc = (c_i + 0.5) * md - 0.5 * sp
                        _pane(sd, uc, 0.15, zf + 0.88, md * 0.60, step - 1.52, p[glass_k][rng.choice((0, 1, 2, 2, 3))])
                        if rng.random() < 0.15:
                            _pane(sd, uc, 0.131, zf + 1.65, md * 0.54, step - 2.32, p["blind_linen"])
            if is_cw:
                for c_i in range(nc + 1):
                    sd.box((-0.5 * sp + c_i * md, -0.05, th * 0.5), (0.07, 0.16, th), p["alloy"])
            else:
                pw = md * 0.40
                for c_i in range(nc + 1):
                    px = -0.5 * sp + (pw * 0.25 if c_i == 0 else (sp - pw * 0.25 if c_i == nc else c_i * md))
                    sd.box((px, 0.09, th * 0.5), (pw * 0.5 if c_i in (0, nc) else pw, 0.18, th - 0.02), p[wall_k])

        blk.box((0.0, 0.0, th + 0.16), (tw + 0.34, td + 0.34, 0.32), p["sand_trim" if not is_cw else "silver_panel"])
        blk.box((0.06 * tw, -0.05 * td, th + 1.15), (tw * 0.46, td * 0.44, 1.75), p["concrete_roof"])


def build_blocks(ir, root):
    """Assemble Chengfu Road north-clipped tech/campus wings and south street wall."""
    p = _palette(ir)

    # =========================================================================
    # 1. East North-Side Institutional & Commercial Street Wall (`x in [+52.0, +137.5]`)
    #    Strictly clipped at `y <= +34.58 m`; visible on far right horizon of `WDK_01_facade`!
    # =========================================================================
    _north_clipped_building(
        root,
        p,
        52.2,
        94.0,
        24.6,
        3,
        "ivory_stone",
        "slate_glass",
        (
            ("清华科技园商务", "sign_navy"),
            ("科技支行网点", "sign_forest"),
            ("咖啡书屋", "bronze"),
            ("数码图文中心", "sign_teal"),
            ("便利生活超市", "sign_burgundy"),
        ),
        curtain_wall=False,
        step=3.74,
        seed=101,
    )
    _north_clipped_building(
        root,
        p,
        97.5,
        137.5,
        23.8,
        4,
        "pale_precast",
        "cyan_glass",
        (
            ("创新孵化空间", "sign_navy"),
            ("智能技术展厅", "sign_teal"),
            ("校园书店文具", "sign_burgundy"),
            ("轻食简餐", "bronze"),
            ("连锁药房", "sign_forest"),
        ),
        curtain_wall=True,
        step=3.76,
        seed=102,
    )

    # =========================================================================
    # 2. West North-Side Tech Park Annex & Campus Research Blocks (`x in [-97.5, -20.0]`)
    #    Strictly clipped at `y <= +34.58 m`; frames left edge of `WDK_01_facade` & `Offset`!
    # =========================================================================
    _north_clipped_building(
        root,
        p,
        -52.0,
        -20.0,
        18.5,
        10,
        "pale_precast",
        "silver_glass",
        (
            ("便利店", "sign_forest"),
            ("智能硬件馆", "sign_navy"),
            ("启迪创业咖啡", "bronze"),
            ("科技金融", "sign_teal"),
        ),
        curtain_wall=True,
        step=3.80,
        seed=201,
    )
    _north_clipped_building(
        root,
        p,
        -97.5,
        -55.5,
        19.0,
        7,
        "warm_sand",
        "slate_glass",
        (
            ("办公用品", "sign_navy"),
            ("外文学术书社", "sign_burgundy"),
            ("图文快印", "sign_teal"),
            ("茶点烘焙", "bronze"),
            ("便民服务", "sign_forest"),
        ),
        curtain_wall=False,
        step=3.72,
        seed=202,
    )

    # =========================================================================
    # 3. South-Side Chengfu Road Commercial & Academic Street Wall (`y in [-45.5, -11.83]`)
    #    Articulated into 3 ensembles separated by two open courtyard side-lanes!
    # =========================================================================
    # 3A. South-West Academic Publishing & Retail Ensemble (`x in [-97.5, -25.5]`)
    _south_ensemble(
        root,
        p,
        -97.5,
        -25.5,
        -12.25,
        29.0,
        2,
        (
            ("成府路书店", "sign_burgundy"),
            ("清华文创馆", "sign_navy"),
            ("光学眼镜", "iron_dark"),
            ("图文设计", "sign_teal"),
            ("烘焙工坊", "bronze"),
            ("健康大药房", "sign_forest"),
            ("数码快修", "sign_navy"),
            ("咖啡书吧", "sign_burgundy"),
        ),
        (
            (-96.5, -62.5, -39.5, -14.5, 5, "acad_terra", "slate_glass", False),
            (-59.5, -26.5, -38.5, -14.0, 4, "warm_sand", "slate_glass", False),
        ),
        "ivory_stone",
        seed=301,
    )

    # 3B. South-Central University Commercial & Tech Slabs (`x in [-15.0, +42.5]`, opposite TusPark!)
    _south_ensemble(
        root,
        p,
        -15.0,
        42.5,
        -12.25,
        30.5,
        2,
        (
            ("人文学术书园", "sign_navy"),
            ("手冲精品咖啡", "bronze"),
            ("数码旗舰体验", "iron_dark"),
            ("24H便利超市", "sign_forest"),
            ("商业银行支行", "sign_navy"),
            ("鲜果点心", "sign_burgundy"),
            ("国际教育咨询", "sign_teal"),
        ),
        (
            (-14.0, 12.5, -40.5, -14.2, 6, "warm_sand", "cyan_glass", True),
            (15.5, 41.5, -41.5, -14.8, 7, "ivory_stone", "slate_glass", False),
        ),
        "ivory_stone",
        seed=302,
    )

    # 3C. South-East Incubator & University Apartment Ensemble (`x in [+53.0, +137.5]`)
    _south_ensemble(
        root,
        p,
        53.0,
        137.5,
        -12.25,
        31.0,
        2,
        (
            ("青年科创空间", "sign_teal"),
            ("商务简餐料理", "sign_burgundy"),
            ("通讯营业厅", "sign_navy"),
            ("运动户外生活", "iron_dark"),
            ("书报便利店", "sign_forest"),
            ("眼镜视光中心", "bronze"),
            ("打印装订社", "sign_navy"),
            ("茗香生活馆", "sign_burgundy"),
            ("社区银行", "sign_teal"),
        ),
        (
            (54.5, 92.5, -40.5, -14.2, 4, "ivory_stone", "cyan_glass", True),
            (96.5, 136.0, -42.0, -15.0, 6, "acad_terra", "slate_glass", False),
        ),
        "warm_sand",
        seed=303,
    )

    # Side-lane courtyard stone bollards & rear courtyard closure blocks (`y in [-45.5, -30.0]`)
    for lx in (-20.2, 47.8):
        for dx_b in (-2.4, 0.0, 2.4):
            root.cylinder((lx + dx_b, -12.35, 0.15), (lx + dx_b, -12.35, 0.82), 0.13, p["granite_dark"], 10)
        root.box((lx, -38.5, 9.2), (12.0, 13.0, 18.1), p["warm_sand"])
