"""Siyuanqiao North — Jingmi Rd (G101) & Airport Express Curved Viaduct Urban Skyline Landmarks.

Authored in the rotated local metric frame:
  origin = (859.2, 7035.6, 0.0), rotation_deg = -40.23
  +Y = NE outbound Jingmi Rd (40.23 deg bearing), +X = SE (viaduct side), -X = NW (left side).

Includes:
  - Huajiadi South St corner 2F auto-service commercial building with glazed ground-floor shopfronts
    using `beijing_assets.storefront.display(..., clear_depth=1.80)` (recessed solid back walls >= 2.5 m)
  - 12-story off-white stepped hotel/office tower & NW urban blocks along Jingmi Rd (leaving roads open!)
  - SE curved white-and-brown horizontal-ribbon high-rise apartments, cylindrical drum tower & navy glass office
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.storefront import display as shop_display


def _palette(ir):
    def make(name, color, kind="plain", rough=0.76, metal=0.0, emit=0.0):
        return ir.mat(
            f"JINGMI_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        "hotel_ivory": make("hotel_ivory", "#e3dfd6", rough=0.72),
        "hotel_cream": make("hotel_cream", "#d5cfc3", rough=0.75),
        "hotel_trim": make("hotel_trim", "#bdb6a8", rough=0.78),
        "podium_granite": make("podium_granite", "#7a5e52", rough=0.76),
        "sand_stone": make("sand_stone", "#c8bda9", rough=0.77),
        "cool_stucco": make("cool_stucco", "#d0d3d6", rough=0.76),
        "warm_grey": make("warm_grey", "#9e9b95", rough=0.80),
        "shed_grey": make("shed_grey", "#888c91", rough=0.78),
        "shed_dark": make("shed_dark", "#5d6167", rough=0.81),
        "brick_weathered": make("brick_weathered", "#936757", rough=0.83),
        "plinth": make("plinth", "#5a5c5f", rough=0.82),
        "roof_felt": make("roof_felt", "#4c4f53", rough=0.85),
        # Commercial auto-service storefront signage & display materials
        "sign_navy": make("sign_navy", "#1e4b85", "paint", rough=0.36),
        "sign_crimson": make("sign_crimson", "#a9352f", "paint", rough=0.38),
        "sign_letter": make("sign_letter", "#f1efe9", "paint", rough=0.32),
        "shop_shelf": make("shop_shelf", "#7d766c", rough=0.68),
        "shop_tone0": make("shop_tone0", "#2f5d8c", "paint", rough=0.44),
        "shop_tone1": make("shop_tone1", "#c58a2b", "paint", rough=0.46),
        "shop_tone2": make("shop_tone2", "#b8433a", "paint", rough=0.45),
        "shop_tone3": make("shop_tone3", "#d8d5cd", rough=0.62),
        # Right SE skyline: dark blue-grey glass tower, curved white-ribbon apartments & drum tower
        "ribbon_white": make("ribbon_white", "#eae6dd", rough=0.68),
        "ribbon_shadow": make("ribbon_shadow", "#c7c1b6", rough=0.74),
        "apt_brown": make("apt_brown", "#55443b", rough=0.76),
        "drum_crown": make("drum_crown", "#7e4b3d", rough=0.72),
        "mullion_silver": make("mullion_silver", "#b4bac0", "metal", rough=0.35, metal=0.64),
        "mullion_dark": make("mullion_dark", "#2e343c", "metal", rough=0.42, metal=0.52),
        "spandrel_navy": make("spandrel_navy", "#283746", "metal", rough=0.40, metal=0.46),
        # Glazing & deep recessed interiors (zero coplanar opaque walls on glass!)
        "glass_office": make("glass_office", "#4a667c", "glass", rough=0.09, metal=0.08),
        "glass_clear": make("glass_clear", "#879fa9", "glass", rough=0.09, metal=0.05),
        "interior_dark": make("interior_dark", "#191e24", rough=0.84),
        "interior_wall": make("interior_wall", "#3a3e44", rough=0.79),
        "interior_slab": make("interior_slab", "#505357", rough=0.72),
        "interior_glow": make("interior_glow", "#eadec7", rough=0.42, emit=0.50),
    }
    p["fglass_navy"] = [
        make(f"fglass_navy_{i}", col, "facade_glass", rough=0.12 + 0.015 * i, metal=0.40)
        for i, col in enumerate(("#2f4253", "#384d60", "#2a3b4a", "#40566a"))
    ]
    p["fglass_warm"] = [
        make(f"fglass_warm_{i}", col, "facade_glass", rough=0.15 + 0.015 * i, metal=0.32)
        for i, col in enumerate(("#3e3d3b", "#4b4743", "#36393d", "#55504a"))
    ]
    return p


def _quad_x(scope, x, y0, y1, z0, z1, mat, face_east=True):
    if face_east:
        scope.quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), mat)
    else:
        scope.quad((x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1), mat)


def _quad_y(scope, x0, x1, y, z0, z1, mat, face_south=True):
    if face_south:
        scope.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), mat)
    else:
        scope.quad((x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), mat)


def build_stepped_ivory_tower(
    scope,
    p,
    hx0: float = -43.8,
    hx1: float = -30.5,
    hy0: float = 88.0,
    hy1: float = 122.0,
    podium_h: float = 5.30,
    n_upper: int = 10,
    fl_step: float = 2.66,
    seed: int = 70101,
) -> None:
    """12-story off-white stepped hotel / commercial tower (reusable for NW Main & Renji Plaza horizon)."""
    rng = Random(seed)
    tower_top = podium_h + n_upper * fl_step
    tcx, tcy = 0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1)
    tw, td = hx1 - hx0, hy1 - hy0
    pod_cx = hx1 - 8.3
    pod_cy = tcy - 0.2
    pod_w = tw + 5.1
    pod_d = td + 1.6

    scope.box((pod_cx, pod_cy, 0.5 * podium_h), (pod_w, pod_d, podium_h), p["podium_granite"])
    scope.box((pod_cx, pod_cy, 0.18), (pod_w + 0.3, pod_d + 0.3, 0.36), p["plinth"])
    scope.box((pod_cx, pod_cy, podium_h + 0.14), (pod_w + 0.5, pod_d + 0.5, 0.28), p["hotel_trim"])
    scope.box((hx1 + 1.4, tcy - 1.5, 3.65), (1.40, min(10.5, td * 0.35), 0.24), p["hotel_ivory"])
    for k_lob in range(5):
        py_lob = hy0 + 4.0 + k_lob * ((td - 11.0) / 4.0)
        scope.box((hx1 + 0.95, py_lob, 1.95), (0.12, 3.60, 3.10), p["mullion_dark"])
        _quad_x(scope, hx1 + 1.03, py_lob - 1.65, py_lob + 1.65, 0.45, 3.45, p["fglass_warm"][1], face_east=True)

    rear_top = tower_top - 1.30
    scope.box((hx0 - 2.1, tcy - 1.15, 0.5 * (podium_h + rear_top)), (4.2, td - 4.7, rear_top - podium_h), p["hotel_cream"])
    scope.box((hx0 - 2.1, tcy - 1.15, rear_top + 0.14), (4.4, td - 4.5, 0.28), p["hotel_trim"])
    for fl in range(n_upper - 1):
        zf = podium_h + 0.75 + fl * fl_step
        scope.box((hx0 - 2.1, hy0 + 1.14, zf + 0.72), (2.10, 0.10, 1.44), p["mullion_dark"])
        _quad_y(scope, hx0 - 3.05, hx0 - 1.15, hy0 + 1.07, zf + 0.06, zf + 1.38, p["fglass_warm"][fl % 4], face_south=True)

    scope.box((tcx, tcy, 0.5 * (podium_h + tower_top)), (tw - 0.52, td - 0.52, tower_top - podium_h), p["interior_dark"])
    for px_c in (hx0 + 0.48, hx1 - 0.48):
        for py_c in (hy0 + 0.48, hy1 - 0.48):
            scope.box((px_c, py_c, 0.5 * (podium_h + tower_top)), (0.96, 0.96, tower_top - podium_h), p["hotel_ivory"])

    n_sw_cols = 5
    sw_pitch = (tw - 1.36) / n_sw_cols
    for ci in range(n_sw_cols + 1):
        px = (hx0 + 0.68) + ci * sw_pitch
        scope.box((px, hy0 + 0.15, 0.5 * (podium_h + tower_top)), (0.62, 0.30, tower_top - podium_h), p["hotel_ivory"])
    for fl in range(n_upper):
        zf0 = podium_h + fl * fl_step
        scope.box((tcx, hy0 + 0.15, zf0 + 0.42), (tw, 0.30, 0.84), p["hotel_ivory"])
        scope.box((tcx, hy0 + 0.04, zf0 + 0.84), (tw - 0.3, 0.12, 0.08), p["hotel_trim"])
        for ci in range(n_sw_cols):
            wx = (hx0 + 0.68) + (ci + 0.5) * sw_pitch
            ww = sw_pitch - 0.62
            _quad_y(
                scope,
                wx - 0.5 * ww,
                wx + 0.5 * ww,
                hy0 + 0.25,
                zf0 + 0.84,
                zf0 + fl_step,
                p["fglass_warm"][(fl + ci + rng.randrange(2)) % 4],
                face_south=True,
            )
            scope.box((wx, hy0 + 0.22, zf0 + 1.75), (0.055, 0.055, fl_step - 0.84), p["mullion_dark"])
    scope.box((tcx, hy0 + 0.13, tower_top + 0.30), (tw + 0.20, 0.38, 0.60), p["hotel_ivory"])
    scope.box((tcx, hy1 - 0.15, 0.5 * (podium_h + tower_top)), (tw, 0.32, tower_top - podium_h), p["hotel_cream"])

    n_se_cols = 9
    se_pitch = (td - 1.60) / n_se_cols
    for ci in range(n_se_cols + 1):
        py = (hy0 + 0.80) + ci * se_pitch
        scope.box((hx1 - 0.15, py, 0.5 * (podium_h + tower_top)), (0.30, 0.68, tower_top - podium_h), p["hotel_ivory"])
    for fl in range(n_upper):
        zf0 = podium_h + fl * fl_step
        scope.box((hx1 - 0.15, tcy, zf0 + 0.42), (0.30, td, 0.84), p["hotel_ivory"])
        scope.box((hx1 - 0.04, tcy, zf0 + 0.84), (0.12, td - 0.3, 0.08), p["hotel_trim"])
        for ci in range(n_se_cols):
            wy = (hy0 + 0.80) + (ci + 0.5) * se_pitch
            ww = se_pitch - 0.68
            _quad_x(
                scope,
                hx1 - 0.25,
                wy - 0.5 * ww,
                wy + 0.5 * ww,
                zf0 + 0.84,
                zf0 + fl_step,
                p["fglass_warm"][(fl + ci) % 4],
                face_east=True,
            )
            scope.box((hx1 - 0.22, wy, zf0 + 1.75), (0.055, 0.055, fl_step - 0.84), p["mullion_dark"])
    scope.box((hx1 - 0.13, tcy, tower_top + 0.30), (0.38, td + 0.20, 0.60), p["hotel_ivory"])
    scope.box((hx0 + 0.16, tcy, 0.5 * (podium_h + tower_top)), (0.32, td, tower_top - podium_h), p["hotel_cream"])
    scope.box((tcx, tcy, tower_top + 0.10), (tw, td, 0.20), p["roof_felt"])

    # Stepped penthouse crown
    scope.box((tcx - 1.05, hy0 + 7.8, tower_top + 1.25), (8.2, 13.6, 2.50), p["hotel_ivory"])
    scope.box((tcx - 1.05, hy0 + 7.8, tower_top + 2.60), (8.6, 14.0, 0.26), p["hotel_trim"])
    scope.box((tcx + 1.35, hy0 + 19.0, tower_top + 0.90), (7.0, 12.6, 1.80), p["hotel_cream"])


def _build_huajiadi_auto_commercial_and_nw_hotel(root, p):
    """NW side: Huajiadi South St open junction, 2F auto-care commercial block, & 12F stepped white hotel."""
    scope = root

    # 1. SW corner building south of Huajiadi South St (ly in [-6.0, 6.5], leaving ly in [8.0, 22.5] OPEN!)
    scope.box((-44.0, 0.25, 3.10), (24.0, 12.5, 6.20), p["brick_weathered"])
    scope.box((-44.0, 0.25, 0.16), (24.3, 12.8, 0.32), p["plinth"])
    scope.box((-44.0, 0.25, 6.30), (24.4, 12.9, 0.22), p["hotel_trim"])

    # Set-back industrial plant building north of Huajiadi South St corridor (lx in [-82.0, -58.0], ly in [24.0, 44.0])
    scope.box((-70.0, 34.0, 5.80), (24.0, 20.0, 11.60), p["warm_grey"])
    scope.box((-68.5, 33.5, 12.35), (9.5, 9.0, 1.50), p["shed_dark"])

    # 2. Huajiadi South St NE Corner 2-Story Auto-Service & Retail Commercial Building (C03-R left background!)
    # Footprint: lx in [-45.5, -26.85], ly in [24.4, 58.0], Z = 0.0 .. 7.45 m
    # Ground floor (Z = 0.16 .. 3.72 m) has 3 genuine recessed commercial glass bays at ly = 28.4, 33.6, 38.8
    # so `shop_checks.json` probes have >= 2.55 m unobstructed interior depth (`clear_depth=1.80`).
    bx0, bx1 = -45.50, -26.85
    by0, by1 = 24.40, 58.00
    # Upper 2nd floor solid mass (Z = 3.78 .. 7.40 m) & rear solid core (lx in [-45.50, -29.85], Z = 0.0 .. 3.78 m)
    scope.box((0.5 * (bx0 + bx1), 0.5 * (by0 + by1), 5.59), (bx1 - bx0, by1 - by0, 3.62), p["shed_grey"])
    scope.box((0.5 * (bx0 - 29.85), 0.5 * (by0 + by1), 1.89), (-29.85 - bx0, by1 - by0, 3.78), p["shed_grey"])
    # Solid ground-floor northern service bays (ly in [41.6, 58.0], lx in [-29.85, -26.85])
    scope.box((-28.35, 49.8, 1.89), (3.00, 16.4, 3.78), p["shed_grey"])
    # Dark interior room backing, floor slab (Z <= 0.16) & ceiling slab (Z >= 3.62) for the 3 glazed shop bays (ly in [24.4, 41.6])
    scope.box((-28.40, 33.0, 0.08), (2.95, 17.1, 0.16), p["interior_slab"])
    scope.box((-28.40, 33.0, 3.70), (2.95, 17.1, 0.16), p["interior_slab"])
    scope.box((-29.74, 33.0, 1.89), (0.22, 17.0, 3.50), p["interior_wall"])
    # Masonry corner/divider piers outside the 3.8 m display bays (at ly = 25.1, 31.0, 36.2, 41.3)
    for py_p, pw_y in ((25.10, 1.40), (31.00, 0.64), (36.20, 0.64), (41.30, 0.60)):
        scope.box((-27.15, py_p, 1.89), (0.60, pw_y, 3.50), p["shed_dark"])
    # South gable wall facing Huajiadi South St (ly = 24.4)
    scope.box((-28.35, 24.52, 1.89), (3.00, 0.24, 3.50), p["shed_grey"])

    tones = [p["shop_tone0"], p["shop_tone1"], p["shop_tone2"], p["shop_tone3"]]
    shop_specs = (
        (28.20, 3.80, "汽车装饰服务", p["sign_navy"], 0),
        (33.60, 3.80, "车险定损服务", p["sign_crimson"], 1),
        (38.75, 3.70, "轮胎保养中心", p["sign_navy"], 2),
    )
    for wy_s, bw_s, title, s_mat, s_idx in shop_specs:
        # Clear storefront glass at x = -26.86 (facing +X road) + slim top/bottom frames
        _quad_x(scope, -26.86, wy_s - 0.5 * bw_s, wy_s + 0.5 * bw_s, 0.22, 3.48, p["glass_clear"], face_east=True)
        scope.box((-26.84, wy_s, 0.19), (0.10, bw_s, 0.06), p["mullion_dark"])
        scope.box((-26.84, wy_s, 3.54), (0.12, bw_s, 0.12), p["mullion_dark"])
        # Storefront display: delta_yaw = +pi/2 maps bay +X -> street +Y and bay +Y -> interior -X!
        bay = scope.child((-27.08, wy_s, 0.16), math.pi * 0.5)
        shop_display(
            bay,
            bw_s,
            s_idx,
            p["mullion_dark"],
            p["interior_glow"],
            p["shop_shelf"],
            tones,
            clear_depth=1.80,
        )
        # Commercial fascia signboard above ground-floor shopfront (Z = 3.65 .. 4.42 m, visible in C03-R!)
        scope.box((-26.76, wy_s, 4.04), (0.16, bw_s + 0.45, 0.76), s_mat)
        scope.text_3d(
            title,
            (-26.66, wy_s, 4.04),
            0.34,
            p["sign_letter"],
            local_yaw=math.pi * 0.5,
            max_width=bw_s - 0.35,
            bold=True,
            depth=0.025,
        )

    # 2nd-floor horizontal window strip & roof coping along the auto-service building
    scope.box((0.5 * (bx0 + bx1), 0.5 * (by0 + by1), 7.48), (bx1 - bx0 + 0.24, by1 - by0 + 0.24, 0.18), p["shed_dark"])
    for k in range(6):
        wy = 27.2 + k * 5.2
        scope.box((-26.80, wy, 5.75), (0.10, 3.55, 1.24), p["mullion_dark"])
        _quad_x(scope, -26.73, wy - 1.65, wy + 1.65, 5.20, 6.30, p["fglass_warm"][k % 4], face_east=True)

    # 3. Mid-NW Setback Office/Residential Blocks (ly in [80.0, 110.0], Z = 16.2..18.6 m)
    _articulated_urban_block(scope, p, -92.0, -72.0, 84.0, 110.0, 18.6, "cool_stucco", "hotel_trim", "fglass_navy", seed=11)
    _articulated_urban_block(scope, p, -69.5, -53.5, 80.0, 104.0, 16.2, "sand_stone", "hotel_trim", "fglass_warm", seed=12)

    # 4. HERO LEFT LANDMARK FOR MAIN: 12-Story Off-White Stepped Hotel / Office Tower
    build_stepped_ivory_tower(scope, p, -43.8, -30.5, 88.0, 122.0, podium_h=5.30, n_upper=10, fl_step=2.66, seed=70101)

    # Sister wing & continuous NW urban frontage up to ly = 228 m (strictly inside wx <= 999.5, leaving ly=[173,185] open!)
    _articulated_urban_block(scope, p, -46.5, -31.0, 123.5, 139.0, 25.8, "sand_stone", "hotel_trim", "fglass_warm", seed=15)
    nw_far_blocks = (
        (-54.0, -28.5, 142.0, 156.5, 15.8, "cool_stucco", "hotel_trim", "fglass_navy"),
        (-56.0, -28.5, 158.5, 171.0, 12.4, "sand_stone", "hotel_trim", "fglass_warm"),
        (-88.0, -60.0, 118.0, 152.0, 18.5, "warm_grey", "hotel_trim", "fglass_navy"),
        # Low grey workshop buildings past the ly=[173,185] opening, matching SYQ_01_axis open left sky at ly=190.4!
        (-46.0, -27.2, 187.5, 224.0, 5.4, "shed_grey", "shed_dark", "fglass_warm"),
        (-78.0, -54.0, 194.0, 222.0, 6.2, "warm_grey", "hotel_trim", "fglass_navy"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, gk) in enumerate(nw_far_blocks):
        _articulated_urban_block(scope, p, x0, x1, y0, y1, h, wk, tk, gk, seed=20 + idx)


def build_curved_ribbon_apartment(scope, p, x_front, x_back, y0, y1, floors=13, fl_h=1.88, seed=31):
    """Curved white-and-brown horizontal-ribbon high-rise apartment block behind Airport Express viaduct."""
    rng = Random(seed)
    n_arc = 14
    ymid = 0.5 * (y0 + y1)
    yhalf = 0.5 * (y1 - y0)
    bulge_d = min(3.4, max(1.8, (x_back - x_front) * 0.48))
    arc_pts = []
    for i in range(n_arc + 1):
        ang = -0.5 * math.pi + math.pi * i / n_arc
        py = ymid + yhalf * math.sin(ang)
        bulge = math.cos(ang) ** 0.72
        px = (x_front + bulge_d) - bulge_d * bulge
        arc_pts.append((px, py))

    total_h = 0.85 + floors * fl_h
    for i in range(n_arc):
        ax, ay = arc_pts[i]
        bx, by = arc_pts[i + 1]
        dx, dy = bx - ax, by - ay
        seg_len = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / seg_len, dx / seg_len

        c_ax, c_ay = ax - 0.26 * nx, ay - 0.26 * ny
        c_bx, c_by = bx - 0.26 * nx, by - 0.26 * ny
        scope.quad((c_bx, c_by, 0.0), (c_ax, c_ay, 0.0), (c_ax, c_ay, total_h), (c_bx, c_by, total_h), p["apt_brown"])

        rib_h = fl_h * 0.44
        for fl in range(floors):
            z_rib0 = 0.65 + fl * fl_h
            z_rib1 = z_rib0 + rib_h
            z_win0 = z_rib1
            z_win1 = z_rib0 + fl_h
            scope.quad((bx, by, z_rib0), (ax, ay, z_rib0), (ax, ay, z_rib1), (bx, by, z_rib1), p["ribbon_white"])
            scope.quad((ax, ay, z_rib0), (bx, by, z_rib0), (c_bx, c_by, z_rib0), (c_ax, c_ay, z_rib0), p["ribbon_shadow"])
            scope.quad((c_ax, c_ay, z_rib1), (c_bx, c_by, z_rib1), (bx, by, z_rib1), (ax, ay, z_rib1), p["ribbon_white"])
            g_ax, g_ay = ax - 0.19 * nx, ay - 0.19 * ny
            g_bx, g_by = bx - 0.19 * nx, by - 0.19 * ny
            gmat = p["fglass_warm"][(fl + i + rng.randrange(2)) % 4]
            scope.quad(
                (g_bx, g_by, z_win0 + 0.02),
                (g_ax, g_ay, z_win0 + 0.02),
                (g_ax, g_ay, z_win1 - 0.02),
                (g_bx, g_by, z_win1 - 0.02),
                gmat,
            )
            scope.box((g_ax + 0.02 * nx, g_ay + 0.02 * ny, 0.5 * (z_win0 + z_win1)), (0.06, 0.06, z_win1 - z_win0), p["mullion_dark"])

        scope.quad((bx, by, total_h - 0.08), (ax, ay, total_h - 0.08), (ax, ay, total_h + 0.72), (bx, by, total_h + 0.72), p["ribbon_white"])

    rear_x0 = x_front + bulge_d - 0.15
    if x_back > rear_x0 + 0.3:
        scope.box(
            (0.5 * (rear_x0 + x_back), ymid, 0.5 * (total_h + 0.6)),
            (x_back - rear_x0, y1 - y0 - 0.4, total_h + 0.6),
            p["ribbon_shadow"],
        )
    poly_top = [(px, py, total_h + 0.65) for px, py in reversed(arc_pts)] + [
        (x_back, y0 + 0.2, total_h + 0.65),
        (x_back, y1 - 0.2, total_h + 0.65),
    ]
    scope.poly3d(poly_top, p["roof_felt"])


def build_navy_glass_office(scope, p, ox0, ox1, oy0, oy1, oh=24.6):
    """Dark navy-blue reflective glass office building with 1.25 m silver mullions & recessed interior slabs."""
    ocx, ocy = 0.5 * (ox0 + ox1), 0.5 * (oy0 + oy1)
    ofl_h = 2.95
    n_ofl = max(4, int((oh - 0.6) // ofl_h))
    depth_room = min(4.2, (ox1 - ox0) * 0.45)

    scope.box((0.5 * (ox0 + depth_room + ox1), ocy, 0.5 * oh), (ox1 - (ox0 + depth_room), oy1 - oy0, oh), p["spandrel_navy"])
    scope.box((ox0 + depth_room - 0.12, ocy, 0.5 * oh), (0.22, oy1 - oy0 - 0.3, oh - 0.2), p["interior_dark"])
    for fl in range(n_ofl + 1):
        zf = min(oh - 0.15, 0.20 + fl * ofl_h)
        scope.box((ox0 + 0.5 * depth_room, ocy, zf), (depth_room - 0.15, oy1 - oy0 - 0.2, 0.20), p["interior_slab"])
        if fl < n_ofl and fl % 2 == 1:
            scope.box((ox0 + 0.45 * depth_room, ocy, zf + ofl_h - 0.30), (1.40, oy1 - oy0 - 2.4, 0.05), p["interior_glow"])

    for fl in range(n_ofl):
        z0 = 0.30 + fl * ofl_h
        z_gl1 = min(oh - 0.45, z0 + ofl_h - 0.48)
        _quad_x(scope, ox0 + 0.06, oy0 + 0.12, oy1 - 0.12, z0, z_gl1, p["glass_office"], face_east=False)
        _quad_y(scope, ox0 + 0.12, ox0 + depth_room, oy0 + 0.06, z0, z_gl1, p["glass_office"], face_south=True)
        scope.box((ox0 + 0.08, ocy, z_gl1 + 0.24), (0.16, oy1 - oy0, 0.48), p["spandrel_navy"])
        scope.box((ox0 + 0.5 * depth_room, oy0 + 0.08, z_gl1 + 0.24), (depth_room, 0.16, 0.48), p["spandrel_navy"])

    n_ym = max(6, int(round((oy1 - oy0) / 1.25)))
    for mi in range(n_ym + 1):
        my = oy0 + (oy1 - oy0) * mi / n_ym
        scope.box((ox0 + 0.02, my, 0.5 * oh), (0.11, 0.065, oh), p["mullion_silver"])
    n_xm = max(3, int(round(depth_room / 1.25)))
    for mj in range(n_xm + 1):
        mx = ox0 + depth_room * mj / n_xm
        scope.box((mx, oy0 + 0.02, 0.5 * oh), (0.065, 0.11, oh), p["mullion_silver"])
    scope.box((ocx, ocy, oh + 0.18), (ox1 - ox0 + 0.16, oy1 - oy0 + 0.16, 0.36), p["spandrel_navy"])


def build_drum_tower(scope, p, dx_c: float, dy_c: float, r_drum: float = 4.50, drum_h: float = 22.4):
    """Cylindrical dark-glass & warm-crown commercial drum tower behind Airport Express."""
    n_seg = 24
    scope.cylinder((dx_c, dy_c, 0.0), (dx_c, dy_c, drum_h), r_drum - 0.28, p["interior_dark"], segments=n_seg)
    ring_xy = [
        (dx_c + r_drum * math.cos(2.0 * math.pi * i / n_seg), dy_c + r_drum * math.sin(2.0 * math.pi * i / n_seg))
        for i in range(n_seg)
    ]
    n_fl = max(4, int((drum_h - 0.4) // 2.20))
    for fl in range(n_fl):
        zf0 = 0.35 + fl * 2.20
        zf1 = zf0 + 1.66
        scope.cylinder((dx_c, dy_c, zf1), (dx_c, dy_c, zf0 + 2.20), r_drum + 0.05, p["mullion_dark"], segments=n_seg)
        for i in range(n_seg):
            ax, ay = ring_xy[i]
            bx, by = ring_xy[(i + 1) % n_seg]
            scope.quad((bx, by, zf0), (ax, ay, zf0), (ax, ay, zf1), (bx, by, zf1), p["fglass_warm"][(fl + i) % 4])
    for ax, ay in ring_xy:
        scope.box((ax, ay, 0.5 * drum_h), (0.075, 0.075, drum_h), p["mullion_silver"])
    scope.cylinder((dx_c, dy_c, drum_h), (dx_c, dy_c, drum_h + 1.18), r_drum + 0.12, p["drum_crown"], segments=n_seg)
    scope.cylinder((dx_c, dy_c, drum_h + 1.18), (dx_c, dy_c, drum_h + 1.40), r_drum + 0.20, p["hotel_trim"], segments=n_seg)


def _build_se_viaduct_backdrop_skyline(root, p):
    """Right (SE) urban skyline behind curving viaduct (strictly inside wx <= 999.5, wy >= 7000.5)."""
    scope = root
    build_navy_glass_office(scope, p, 28.8, 39.6, 20.0, 44.0, oh=24.6)
    build_curved_ribbon_apartment(scope, p, 30.8, 39.8, 48.0, 77.5, floors=13, fl_h=1.88, seed=31)
    build_drum_tower(scope, p, 34.8, 84.5, r_drum=4.50, drum_h=22.4)
    build_curved_ribbon_apartment(scope, p, 32.0, 39.8, 91.5, 115.0, floors=11, fl_h=1.85, seed=32)
    _articulated_urban_block(scope, p, 30.2, 39.4, 120.0, 149.0, 19.2, "cool_stucco", "hotel_trim", "fglass_navy", seed=41)


def _articulated_urban_block(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, glass_k, seed=0):
    """Articulated Beijing urban commercial/office block with non-coplanar recessed window grids."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.16), (w + 0.14, d + 0.14, 0.32), p["plinth"])
    scope.box((cx, cy, h + 0.14), (w + 0.20, d + 0.20, 0.28), p[trim_k])
    if h >= 10.0:
        scope.box((cx, cy, h + 0.85), (w * 0.40, d * 0.38, 1.20), p[wall_k])

    fl_pitch = 2.80 if h >= 9.0 else 2.55
    n_fl = max(1, int((h - 0.8) // fl_pitch))
    fx = x1 if cx < 0.0 else x0
    sgn_x = 1.0 if cx < 0.0 else -1.0
    face_e = cx < 0.0

    n_by = max(2, int(d // 4.0))
    step_y = d / n_by
    for kb in range(n_by):
        wy = y0 + (kb + 0.5) * step_y
        scope.box((fx + sgn_x * 0.05, wy - 0.5 * step_y, 0.5 * h), (0.10, 0.24, h), p[trim_k])
        for fl in range(n_fl):
            wz0 = (0.95 if h >= 9.0 else 2.95) + fl * fl_pitch
            if wz0 + 1.45 < h - 0.28:
                scope.box((fx + sgn_x * 0.035, wy, wz0 + 0.72), (0.07, step_y * 0.64, 1.44), p["mullion_dark"])
                _quad_x(
                    scope,
                    fx + sgn_x * 0.08,
                    wy - step_y * 0.29,
                    wy + step_y * 0.29,
                    wz0 + 0.06,
                    wz0 + 1.38,
                    p[glass_k][(kb + fl + rng.randrange(2)) % 4],
                    face_east=face_e,
                )

    n_bx = max(2, int(w // 3.8))
    step_x = w / n_bx
    for kb in range(n_bx):
        wx = x0 + (kb + 0.5) * step_x
        for fl in range(n_fl):
            wz0 = (0.95 if h >= 9.0 else 2.95) + fl * fl_pitch
            if wz0 + 1.45 < h - 0.28:
                scope.box((wx, y0 - 0.035, wz0 + 0.72), (step_x * 0.64, 0.07, 1.44), p["mullion_dark"])
                _quad_y(
                    scope,
                    wx - step_x * 0.29,
                    wx + step_x * 0.29,
                    y0 - 0.08,
                    wz0 + 0.06,
                    wz0 + 1.38,
                    p[glass_k][(kb + fl) % 4],
                    face_south=True,
                )


def build_landmark(ir, root):
    """Build all C03 jingmi roadside buildings and Beijing urban skyline massing (zero road blockage!)."""
    p = _palette(ir)
    _build_huajiadi_auto_commercial_and_nw_hotel(root, p)
    _build_se_viaduct_backdrop_skyline(root, p)
