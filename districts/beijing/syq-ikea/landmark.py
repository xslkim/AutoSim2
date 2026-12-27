"""Siyuanqiao Interchange & IKEA Beijing Siyuanqiao Megastore Landmarks (C04 syq-ikea).

Delegates the entire IKEA megabox, golden-yellow corner entrance hall, 4 showroom
`storefront.display` bays, and forecourt parking facilities to the standalone
`ikea_mall.py` module (single-load ready for cross-tile `w996319871` city merge),
while preserving C04 single-tile preview compatibility for `Main` and `Offset`
and keeping the NE sightline from `Ref_SYQ_01_facade` unobstructed by false curb slabs.
"""

from __future__ import annotations

from random import Random

from ikea_mall import build_ikea_mall, ikea_palette
from street import IKEA_PREVIEW_ANCHOR_XY


def _palette(ir):
    p = ikea_palette(ir, prefix="SYQIKEA_LM_")

    def make(name, color, kind="plain", rough=0.75, metal=0.0, emit=0.0):
        return ir.mat(
            f"SYQIKEA_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p.update(
        {
            "res_cream": make("res_cream", "#d0c9bb", rough=0.76),
            "park_wall": make("park_wall", "#8d8981", rough=0.82),
            "charcoal_tower": make("charcoal_tower", "#2f363f", "metal", rough=0.44, metal=0.44),
            "charcoal_rib": make("charcoal_rib", "#505964", "metal", rough=0.38, metal=0.52),
            "sand_office": make("sand_office", "#c4b9a8", rough=0.77),
            "cool_office": make("cool_office", "#cbcfd3", rough=0.76),
            "warm_brick": make("warm_brick", "#966a5a", rough=0.82),
        }
    )
    p["fglass_res"] = [
        make(f"fglass_res_{i}", col, "facade_glass", rough=0.15 + 0.015 * i, metal=0.32)
        for i, col in enumerate(("#3c474f", "#495660", "#343e46", "#52606a"))
    ]
    p["fglass_dark"] = [
        make(f"fglass_dark_{i}", col, "facade_glass", rough=0.13 + 0.015 * i, metal=0.40)
        for i, col in enumerate(("#28323b", "#303b47", "#222b33", "#374451"))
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


def _residential_highrise(scope, p, x0, x1, y0, y1, h, seed=0):
    """Articulated Beijing pale-cream high-rise residential tower with stepped double-pediment roof crown."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0

    scope.box((cx, cy, 0.5 * h), (w, d, h), p["res_ivory"])
    scope.box((cx, cy, 0.20), (w + 0.20, d + 0.20, 0.40), p["plinth"])
    scope.box((cx, y0 - 0.08, 0.5 * h), (w * 0.26, 0.20, h), p["res_cream"])
    for sx in (-1.0, 1.0):
        scope.box((cx + sx * (0.5 * w - 0.65), y0 - 0.10, 0.5 * h), (1.30, 0.24, h), p["res_ivory"])
        scope.box((x1 + 0.08, cy + sx * (0.5 * d - 0.65), 0.5 * h), (0.20, 1.30, h), p["res_cream"])

    scope.box((cx, cy, h + 0.18), (w + 0.36, d + 0.36, 0.36), p["res_trim"])
    scope.box((cx, cy, h + 0.95), (w * 0.52, d * 0.54, 1.30), p["res_cream"])
    scope.box((cx, cy, h + 1.70), (w * 0.58, d * 0.60, 0.22), p["res_trim"])
    for sx in (-0.30, 0.30):
        scope.box((cx + sx * w, y0 + 0.55, h + 0.78), (w * 0.24, 1.10, 0.95), p["res_ivory"])
        scope.box((cx + sx * w, y0 + 0.55, h + 1.34), (w * 0.28, 1.25, 0.16), p["res_trim"])

    fl_h = 2.35
    n_fl = max(5, int((h - 1.1) // fl_h))
    n_wx = max(4, int(w // 2.2))
    step_x = w / n_wx
    for fl in range(n_fl):
        zf0 = 1.05 + fl * fl_h
        if zf0 + 1.48 > h - 0.22:
            continue
        scope.box((cx, y0 - 0.06, zf0 - 0.09), (w + 0.08, 0.12, 0.12), p["res_trim"])
        for kw in range(n_wx):
            wx = x0 + (kw + 0.5) * step_x
            scope.box((wx, y0 - 0.04, zf0 + 0.68), (step_x * 0.64, 0.08, 1.36), p["mullion_dark"])
            _quad_y(
                scope,
                wx - step_x * 0.28,
                wx + step_x * 0.28,
                y0 - 0.09,
                zf0 + 0.06,
                zf0 + 1.30,
                p["fglass_res"][(fl + kw + rng.randrange(2)) % 4],
                face_south=True,
            )

    n_wy = max(3, int(d // 2.4))
    step_y = d / n_wy
    for fl in range(n_fl):
        zf0 = 1.05 + fl * fl_h
        if zf0 + 1.48 > h - 0.22:
            continue
        for kw in range(n_wy):
            wy = y0 + (kw + 0.5) * step_y
            scope.box((x1 + 0.04, wy, zf0 + 0.68), (0.08, step_y * 0.62, 1.36), p["mullion_dark"])
            _quad_x(
                scope,
                x1 + 0.09,
                wy - step_y * 0.27,
                wy + step_y * 0.27,
                zf0 + 0.06,
                zf0 + 1.30,
                p["fglass_res"][(fl + kw) % 4],
                face_east=True,
            )


def horizon_urban_building(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, face_dir="sw", seed=0):
    """Articulated low/mid-rise urban context building placed strictly outside road corridors."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.16), (w + 0.16, d + 0.16, 0.32), p["plinth"])
    scope.box((cx, cy, h + 0.14), (w + 0.22, d + 0.22, 0.28), p[trim_k])

    fl_pitch = 2.90
    n_fl = max(2, int((h - 0.8) // fl_pitch))
    if face_dir in ("sw", "ne"):
        y_face = y0 if face_dir == "sw" else y1
        sgn_y = -1.0 if face_dir == "sw" else 1.0
        n_b = max(3, int(w // 2.8))
        step_x = w / n_b
        for kb in range(n_b):
            wx = x0 + (kb + 0.5) * step_x
            for fl in range(n_fl):
                wz0 = 0.85 + fl * fl_pitch
                if wz0 + 1.45 < h - 0.25:
                    scope.box((wx, y_face + sgn_y * 0.035, wz0 + 0.72), (step_x * 0.58, 0.07, 1.44), p["mullion_dark"])
                    _quad_y(
                        scope,
                        wx - step_x * 0.25,
                        wx + step_x * 0.25,
                        y_face + sgn_y * 0.08,
                        wz0 + 0.06,
                        wz0 + 1.38,
                        p["fglass_res"][(kb + fl + rng.randrange(2)) % 4],
                        face_south=(face_dir == "sw"),
                    )
    else:
        n_b = max(3, int(d // 2.8))
        step_y = d / n_b
        for kb in range(n_b):
            wy = y0 + (kb + 0.5) * step_y
            for fl in range(n_fl):
                wz0 = 0.85 + fl * fl_pitch
                if wz0 + 1.45 < h - 0.25:
                    scope.box((x0 - 0.035, wy, wz0 + 0.72), (0.07, step_y * 0.58, 1.44), p["mullion_dark"])
                    _quad_x(
                        scope,
                        x0 - 0.08,
                        wy - step_y * 0.25,
                        wy + step_y * 0.25,
                        wz0 + 0.06,
                        wz0 + 1.38,
                        p["fglass_res"][(kb + fl + rng.randrange(2)) % 4],
                        face_east=False,
                    )


def _build_peripheral_skyline(root, p):
    """3 staggered pale residential towers behind IKEA, dark office high-rise & SW outer blocks."""
    scope = root

    # 1. Three Staggered High-Rise Pale Residential Towers behind IKEA's blue-yellow roof (SYQ_01_facade!)
    _residential_highrise(scope, p, -26.8, -16.2, 66.8, 80.0, 25.4, seed=101)
    _residential_highrise(scope, p, -12.0, -1.6, 67.6, 80.2, 22.8, seed=102)
    _residential_highrise(scope, p, 2.0, 11.6, 69.0, 80.4, 19.6, seed=103)

    _residential_highrise(scope, p, -74.0, -58.0, 56.0, 76.0, 27.5, seed=104)
    _residential_highrise(scope, p, -108.0, -86.0, 54.0, 77.0, 31.0, seed=105)

    # Low park/compound wall behind IKEA SE parking court (lx in [10.4, 34.0], ly = 56.5, Z = 0..2.65 m)
    # Keeps wide winter sky open between IKEA's yellow SE corner and Siyuan West Bridge!
    scope.box((22.2, 56.5, 1.30), (23.6, 0.46, 2.60), p["park_wall"])
    scope.box((22.2, 56.5, 2.68), (23.8, 0.62, 0.16), p["res_trim"])

    # 2. Distant Center-Right Dark Charcoal Modernist Office High-Rise (lx in [76.5, 86.8], ly in [65.0, 78.5], Z=0..20.4)
    tx0, tx1 = 76.5, 86.8
    ty0, ty1 = 65.0, 78.5
    tcx, tcy = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
    th = 20.4
    tw, td = tx1 - tx0, ty1 - ty0
    scope.box((tcx, tcy, 0.5 * th), (tw, td, th), p["charcoal_tower"])
    scope.box((tcx, tcy, th + 0.16), (tw + 0.18, td + 0.18, 0.32), p["charcoal_rib"])
    scope.box((tcx, tcy, th + 0.72), (tw * 0.54, td * 0.50, 0.90), p["charcoal_tower"])
    for fl in range(10):
        zf0 = 0.80 + fl * 1.90
        _quad_x(scope, tx0 - 0.05, ty0 + 0.3, ty1 - 0.3, zf0, zf0 + 1.35, p["fglass_dark"][fl % 4], face_east=False)
        _quad_y(scope, tx0 + 0.3, tx1 - 0.3, ty0 - 0.05, zf0, zf0 + 1.35, p["fglass_dark"][(fl + 1) % 4], face_south=True)
    for k_rib in range(12):
        ry = ty0 + td * k_rib / 11.0
        scope.box((tx0 - 0.07, ry, 0.5 * th), (0.12, 0.08, th), p["charcoal_rib"])
    for k_rib in range(9):
        rx = tx0 + tw * k_rib / 8.0
        scope.box((rx, ty0 - 0.07, 0.5 * th), (0.08, 0.12, th), p["charcoal_rib"])

    scope.box((82.0, 58.9, 5.70), (11.6, 11.4, 11.40), p["charcoal_tower"])
    scope.box((82.0, 58.9, 11.52), (11.8, 11.6, 0.24), p["charcoal_rib"])

    # Note: Do NOT place curb-hugging office slabs in lx in [88..135], ly in [50..100]!
    # That NE corridor is the true sightline from Ref_SYQ_01_facade (-56.8, 7120.2) across the winter
    # greenbelt & Yiju South Rd (`w60065807`) toward the cross-tile IKEA footprint `w996319871`.

    # 3. SW Outer Ring-Road Context ONLY south-west of SW sidewalk (ly in [-27.5, -13.5], road 100% open!)
    for idx, (bx0, bx1, bh, wk) in enumerate(
        (
            (-122.0, -68.0, 17.5, "cool_office"),
            (-62.0, -10.0, 15.2, "sand_office"),
            (-4.0, 50.5, 18.6, "res_cream"),
            (76.5, 124.0, 16.8, "cool_office"),
            (128.0, 164.0, 15.4, "sand_office"),
        )
    ):
        horizon_urban_building(scope, p, bx0, bx1, -27.5, -13.5, bh, wk, "res_trim", face_dir="ne", seed=400 + idx)


def build_landmark(ir, root):
    """Build C04 syq-ikea IKEA megastore (via standalone `ikea_mall.py`) & flanking urban skyline."""
    p = _palette(ir)
    build_ikea_mall(
        ir,
        root,
        anchor_xy=IKEA_PREVIEW_ANCHOR_XY,
        yaw_rad=0.0,
        sw_width=32.15,
        se_depth=14.20,
        wall_height=13.55,
        include_annex=True,
        include_pavement=False,
        include_facilities=True,
        include_vehicles=False,
        shop_index_base=0,
        palette=p,
    )
    _build_peripheral_skyline(root, p)
