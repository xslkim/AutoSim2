"""Siyuanqiao Interchange & IKEA Beijing Siyuanqiao Megastore Landmarks (C04 syq-ikea).

Authored in the rotated local metric frame:
  origin = (-135.0, 7191.0, 0.0), rotation_deg = -42.0
  +X = SE (132 deg) along North 4th Ring Rd toward Siyuanqiao overpass
  +Y = NE (42 deg) across the ring road toward IKEA Siyuanqiao megabox.

Strictly stays within safe local bounds lx in [-150.0, +94.0], ly in [-30.0, +82.0]
so all world coordinates remain >= 12 m inside [-1000, 7000, 0, 8000] (wx <= -12.0 < 0).
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.72, metal=0.0, emit=0.0):
        return ir.mat(
            f"SYQIKEA_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Signature IKEA Cobalt-Blue & Golden-Yellow Cladding (close satin panel tones)
        "ikea_blue": make("ikea_blue", "#1353b5", "metal", rough=0.45, metal=0.18),
        "ikea_blue_dk": make("ikea_blue_dk", "#0f469c", "metal", rough=0.48, metal=0.20),
        "ikea_blue_lt": make("ikea_blue_lt", "#185bc0", "metal", rough=0.43, metal=0.16),
        "ikea_yellow": make("ikea_yellow", "#f2c316", "plain", rough=0.52, metal=0.04),
        "ikea_yellow_dk": make("ikea_yellow_dk", "#c99e0c", "plain", rough=0.58, metal=0.05),
        "alu_coping": make("alu_coping", "#c6cbd0", "metal", rough=0.34, metal=0.58),
        "mullion_dark": make("mullion_dark", "#262b31", "metal", rough=0.42, metal=0.52),
        "mullion_silver": make("mullion_silver", "#9fa6ad", "metal", rough=0.36, metal=0.60),
        # High-rise residential backdrop, park walls & Siyuanqiao office towers
        "res_ivory": make("res_ivory", "#ded9ce", rough=0.74),
        "res_cream": make("res_cream", "#cfc8ba", rough=0.76),
        "res_trim": make("res_trim", "#b5aea0", rough=0.79),
        "park_wall": make("park_wall", "#8a867e", rough=0.82),
        "horizon_embank": make("horizon_embank", "#595c61", rough=0.85),
        "charcoal_tower": make("charcoal_tower", "#2c323a", "metal", rough=0.44, metal=0.44),
        "charcoal_rib": make("charcoal_rib", "#4d555f", "metal", rough=0.38, metal=0.52),
        "sand_office": make("sand_office", "#c2b7a6", rough=0.77),
        "cool_office": make("cool_office", "#c9cdd1", rough=0.76),
        "warm_brick": make("warm_brick", "#946858", rough=0.82),
        "plinth": make("plinth", "#56585b", rough=0.82),
        "roof_dark": make("roof_dark", "#44474b", rough=0.84),
        # Glazing & deep recessed interiors (zero coplanar opaque walls!)
        "glass_showroom": make("glass_showroom", "#7f9ba8", "glass", rough=0.09, metal=0.05),
        "glass_office": make("glass_office", "#455d70", "glass", rough=0.10, metal=0.08),
        "interior_dark": make("interior_dark", "#171b21", rough=0.84),
        "interior_wall": make("interior_wall", "#3a3936", rough=0.78),
        "interior_floor": make("interior_floor", "#4d4c48", rough=0.70),
        "interior_warm": make("interior_warm", "#eddcb9", rough=0.42, emit=0.55),
    }
    p["fglass_res"] = [
        make(f"fglass_res_{i}", col, "facade_glass", rough=0.15 + 0.015 * i, metal=0.32)
        for i, col in enumerate(("#3a454d", "#47545e", "#323c44", "#505e68"))
    ]
    p["fglass_dark"] = [
        make(f"fglass_dark_{i}", col, "facade_glass", rough=0.13 + 0.015 * i, metal=0.40)
        for i, col in enumerate(("#252f38", "#2d3844", "#202830", "#34414e"))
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


def _build_ikea_megabox(root, p):
    """Iconic Blue-and-Yellow IKEA Beijing Siyuanqiao Megastore behind the NE tree belt.

    Extended west to x0 = -19.50 and sleek horizontal height z_top = 13.45 m:
      - Closes the left edge of Main.png cleanly without an awkward edge slit
      - Bold yellow 3D 'IKEA' & '宜家家居' letters centered at lx = -9.4 (non-mirrored, local_yaw=0)
      - Golden-yellow right corner portal at lx in [+3.5, +9.68], Z = 0..9.85 wrapping SE return for Offset!
    """
    rng = Random(40401)
    scope = root

    x0, x1 = -19.50, 9.60
    y0, y1 = 52.00, 65.80
    z_ground = 4.20
    z_top = 13.45
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0

    # 1. Ground-Floor Recessed Showroom & Entrance Canopy Zone (Z = 0.0..4.20)
    scope.box((0.5 * (x0 - 6.4), cy, 0.5 * z_ground), (-6.4 - x0, d, z_ground), p["ikea_blue_dk"])
    scope.box((cx, cy, 0.16), (w + 0.2, d + 0.2, 0.32), p["plinth"])

    # Deep recessed showroom interior room behind ground glass (lx in [-6.4, +9.4], ly in [52.4, 65.6])
    scope.box((1.50, 59.0, 0.14), (15.6, 13.0, 0.28), p["interior_floor"])
    scope.box((1.50, 59.0, 4.08), (15.6, 13.0, 0.24), p["interior_wall"])
    scope.box((1.50, 65.5, 2.12), (15.8, 0.30, 3.96), p["interior_dark"])
    scope.box((1.50, 57.6, 2.12), (15.4, 0.24, 3.90), p["interior_wall"])
    for vx in (-4.2, -0.8, 2.4, 6.2):
        scope.box((vx, 55.4, 3.84), (2.10, 1.80, 0.07), p["interior_warm"])
        scope.box((vx, 56.8, 1.30), (1.85, 0.45, 2.05), p["res_ivory"])

    _quad_y(scope, -6.30, 3.45, y0 + 0.28, 0.28, 3.95, p["glass_showroom"], face_south=True)
    for mx in (-6.30, -4.35, -2.40, -0.45, 1.50, 3.45):
        scope.box((mx, y0 + 0.22, 2.12), (0.09, 0.14, 3.74), p["mullion_dark"])
    scope.box((-1.42, y0 + 0.22, 2.86), (9.75, 0.12, 0.08), p["mullion_dark"])
    scope.box((-1.42, y0 - 0.55, 4.10), (10.1, 1.35, 0.22), p["alu_coping"])
    scope.box((-1.42, y0 - 1.18, 4.12), (10.15, 0.12, 0.26), p["ikea_blue"])

    # 2. Upper Saturated Cobalt-Blue Panelized Megabox Volume (Z = 4.20..13.45)
    scope.box((cx, cy, 0.5 * (z_ground + z_top)), (w, d, z_top - z_ground), p["ikea_blue"])
    scope.box((6.50, 61.2, 0.5 * z_ground), (6.20, 9.20, z_ground), p["ikea_blue_dk"])

    panel_w = 1.72
    n_px = int(round(w / panel_w))
    actual_pw = w / n_px
    blue_tones = (p["ikea_blue"], p["ikea_blue_lt"], p["ikea_blue_dk"])
    for i in range(n_px + 1):
        px = x0 + i * actual_pw
        z_rib_lo = 0.28 if px < -6.35 else z_ground
        if px < 3.48 or z_rib_lo >= z_ground:
            scope.box((px, y0 - 0.025, 0.5 * (z_rib_lo + z_top)), (0.055, 0.06, z_top - z_rib_lo), p["ikea_blue_dk"])
        if i < n_px:
            pcx = px + 0.5 * actual_pw
            for hz_idx, hz0 in enumerate((4.30, 6.60, 8.90, 11.20)):
                if rng.random() < 0.35:
                    scope.box(
                        (pcx, y0 - 0.010, hz0 + 1.08),
                        (actual_pw - 0.10, 0.020, 2.16),
                        blue_tones[(i + hz_idx) % 3],
                    )
    for z_seam in (6.55, 8.85, 11.15):
        scope.box((cx, y0 - 0.02, z_seam), (w + 0.04, 0.045, 0.045), p["ikea_blue_dk"])
        scope.box((x1 + 0.02, cy, z_seam), (0.045, d + 0.04, 0.045), p["ikea_blue_dk"])

    n_py = int(round(d / 1.80))
    for j in range(n_py + 1):
        py = y0 + d * j / n_py
        scope.box((x1 + 0.025, py, 0.5 * (z_ground + z_top)), (0.06, 0.055, z_top - z_ground), p["ikea_blue_dk"])
    _quad_x(scope, x1 - 0.24, 56.6, 64.2, 0.28, 3.92, p["glass_showroom"], face_east=True)
    for my_r in (56.6, 59.1, 61.6, 64.2):
        scope.box((x1 - 0.18, my_r, 2.10), (0.14, 0.09, 3.70), p["mullion_dark"])

    # Silver-Grey Aluminum Roof Parapet Coping
    scope.box((cx, cy, z_top + 0.13), (w + 0.24, d + 0.24, 0.26), p["alu_coping"])
    scope.box((cx, cy, z_top + 0.04), (w - 0.4, d - 0.4, 0.09), p["roof_dark"])
    for hx_u in (-12.0, -3.5, 4.0):
        scope.box((hx_u, 59.8, z_top + 0.65), (3.2, 2.6, 1.00), p["mullion_silver"])

    # 3. Signature Golden-Yellow Right Corner Portal / Accent Volume (lx in [+3.50, +9.68], ly in [51.68, 56.40])
    yx0, yx1 = 3.50, 9.68
    yy0, yy1 = 51.68, 56.40
    yz_top = 9.85
    ycx, ycy = 0.5 * (yx0 + yx1), 0.5 * (yy0 + yy1)
    scope.box((ycx, ycy, 0.5 * (4.00 + yz_top)), (yx1 - yx0, yy1 - yy0, yz_top - 4.00), p["ikea_yellow"])
    scope.box((yx0 + 0.55, ycy, 2.08), (1.10, yy1 - yy0, 3.88), p["ikea_yellow"])
    scope.box((yx1 - 0.55, ycy, 2.08), (1.10, yy1 - yy0, 3.88), p["ikea_yellow"])
    for yz_s in (5.45, 6.90, 8.35):
        scope.box((ycx, yy0 - 0.02, yz_s), (yx1 - yx0 + 0.04, 0.045, 0.045), p["ikea_yellow_dk"])
        scope.box((yx1 + 0.02, ycy, yz_s), (0.045, yy1 - yy0 + 0.04, 0.045), p["ikea_yellow_dk"])
    for yx_s in (5.05, 6.60, 8.15):
        scope.box((yx_s, yy0 - 0.02, 0.5 * (4.00 + yz_top)), (0.045, 0.045, yz_top - 4.00), p["ikea_yellow_dk"])
    _quad_y(scope, yx0 + 1.10, yx1 - 1.10, yy0 + 0.42, 0.24, 3.96, p["glass_showroom"], face_south=True)
    for dmx in (5.30, 6.59, 7.88):
        scope.box((dmx, yy0 + 0.36, 2.10), (0.08, 0.12, 3.74), p["mullion_dark"])

    # 4. Signature Giant Golden-Yellow 3D 'IKEA' & '宜家家居' Channel Letters on Upper-Left Blue Facade!
    # Centered at lx = -9.45, ly = 51.94, facing -Y (local_yaw = 0.0, non-mirrored!)
    scope.text_3d(
        "IKEA",
        (-9.42, y0 - 0.03, 11.18),
        1.82,
        p["ikea_yellow_dk"],
        local_yaw=0.0,
        max_width=8.20,
        bold=True,
        depth=0.08,
    )
    scope.text_3d(
        "IKEA",
        (-9.45, y0 - 0.10, 11.20),
        1.80,
        p["ikea_yellow"],
        local_yaw=0.0,
        max_width=8.15,
        bold=True,
        depth=0.10,
    )
    scope.text_3d(
        "宜家家居",
        (-9.42, y0 - 0.03, 8.82),
        1.52,
        p["ikea_yellow_dk"],
        local_yaw=0.0,
        max_width=7.95,
        bold=True,
        depth=0.07,
    )
    scope.text_3d(
        "宜家家居",
        (-9.45, y0 - 0.09, 8.84),
        1.50,
        p["ikea_yellow"],
        local_yaw=0.0,
        max_width=7.90,
        bold=True,
        depth=0.09,
    )

    # Secondary NW warehouse annex set back west of lx=-29.5 (lx in [-54.0, -29.5], ly in [66.5, 79.5], Z=0..12.2)
    scope.box((-41.75, 73.0, 6.10), (24.5, 13.0, 12.20), p["ikea_blue_dk"])
    scope.box((-41.75, 73.0, 12.32), (24.7, 13.2, 0.24), p["alu_coping"])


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


def _horizon_urban_building(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, face_dir="sw", seed=0):
    """Articulated low/mid-rise urban context building with cornice and recessed windows closing distant gaps."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.16), (w + 0.16, d + 0.16, 0.32), p["plinth"])
    scope.box((cx, cy, h + 0.14), (w + 0.22, d + 0.22, 0.28), p[trim_k])

    fl_pitch = 2.90
    n_fl = max(2, int((h - 0.8) // fl_pitch))
    if face_dir == "sw":
        n_b = max(2, int(w // 3.4))
        step_x = w / n_b
        for kb in range(n_b):
            wx = x0 + (kb + 0.5) * step_x
            for fl in range(n_fl):
                wz0 = 0.85 + fl * fl_pitch
                if wz0 + 1.55 < h - 0.25:
                    scope.box((wx, y0 - 0.035, wz0 + 0.78), (step_x * 0.62, 0.07, 1.56), p["mullion_dark"])
                    _quad_y(
                        scope,
                        wx - step_x * 0.27,
                        wx + step_x * 0.27,
                        y0 - 0.08,
                        wz0 + 0.06,
                        wz0 + 1.50,
                        p["fglass_res"][(kb + fl + rng.randrange(2)) % 4],
                        face_south=True,
                    )
    else:
        n_b = max(2, int(d // 3.4))
        step_y = d / n_b
        for kb in range(n_b):
            wy = y0 + (kb + 0.5) * step_y
            for fl in range(n_fl):
                wz0 = 0.85 + fl * fl_pitch
                if wz0 + 1.55 < h - 0.25:
                    scope.box((x0 - 0.035, wy, wz0 + 0.78), (0.07, step_y * 0.62, 1.56), p["mullion_dark"])
                    _quad_x(
                        scope,
                        x0 - 0.08,
                        wy - step_y * 0.27,
                        wy + step_y * 0.27,
                        wz0 + 0.06,
                        wz0 + 1.50,
                        p["fglass_res"][(kb + fl + rng.randrange(2)) % 4],
                        face_east=False,
                    )


def _build_peripheral_skyline_and_context(root, p):
    """3 staggered pale residential towers behind IKEA, distant dark office tower & 100% horizon gap closure."""
    scope = root

    # 1. Three Staggered High-Rise Pale Residential Towers rising behind IKEA's left/center roof (SYQ_01_facade!)
    _residential_highrise(scope, p, -26.8, -16.2, 66.2, 79.5, 25.4, seed=101)
    _residential_highrise(scope, p, -12.0, -1.6, 67.2, 79.8, 22.8, seed=102)
    _residential_highrise(scope, p, 2.0, 11.6, 68.8, 80.0, 19.6, seed=103)

    # Additional NW residential & commercial context blocks (lx in [-118.0, -56.0], ly in [52.0, 79.5])
    _residential_highrise(scope, p, -74.0, -58.0, 56.0, 76.0, 27.5, seed=104)
    _residential_highrise(scope, p, -108.0, -86.0, 54.0, 77.0, 31.0, seed=105)

    # Low park/compound wall behind the winter tree belt right of IKEA (lx in [9.7, 31.5], ly = 56.5, Z = 0..3.15 m)
    # Replaces the artificial Z=9.2m cube so wide blue sky opens between IKEA's yellow corner and the sloped ramp!
    scope.box((20.6, 56.5, 1.52), (21.8, 0.55, 3.04), p["park_wall"])
    scope.box((20.6, 56.5, 3.12), (22.0, 0.72, 0.16), p["res_trim"])
    for px_p in range(11, 32, 4):
        scope.box((float(px_p), 56.45, 1.58), (0.52, 0.70, 3.16), p["res_cream"])

    # 2. CONTINUOUS DISTANT HORIZON SEAL #1: Under White-Railed Sloped Ramp & Curved Ramp (lx in [12.0, 76.5], ly in [73.5, 81.2])
    # North of curved ramp (30.5, 76.0) -> (58.0, 55.5): seals 100% of ground-to-sky gaps between ramp piers!
    # Low continuous perimeter/retaining base across lx in [12.0, 76.5], ly in [78.6, 81.2], Z = 0..3.85 (under Z_soffit=3.95!)
    scope.box((44.25, 79.9, 1.92), (64.5, 2.60, 3.84), p["horizon_embank"])
    scope.box((44.25, 78.65, 3.90), (64.5, 0.35, 0.18), p["res_trim"])
    # Varied articulated low/mid-rise urban buildings north of the curved ramp
    _horizon_urban_building(scope, p, 12.2, 26.8, 74.5, 81.0, 8.6, "sand_office", "res_trim", face_dir="sw", seed=201)
    _horizon_urban_building(scope, p, 27.2, 36.8, 79.5, 81.4, 9.2, "cool_office", "res_trim", face_dir="sw", seed=202)
    _horizon_urban_building(scope, p, 37.2, 46.2, 74.2, 81.2, 10.6, "warm_brick", "res_trim", face_dir="sw", seed=203)
    _horizon_urban_building(scope, p, 46.6, 55.2, 73.2, 81.2, 12.4, "sand_office", "res_trim", face_dir="sw", seed=204)
    # Bridge north-end approach embankment & flank building (lx in [55.3, 76.4], ly in [78.9, 81.4])
    scope.box((64.0, 80.15, 3.70), (17.4, 2.50, 7.40), p["horizon_embank"])
    _horizon_urban_building(scope, p, 72.8, 76.4, 71.5, 81.0, 11.2, "cool_office", "res_trim", face_dir="sw", seed=205)

    # 3. Scaled Distant Center-Right Dark Charcoal Modernist Office High-Rise (lx in [76.5, 86.8], ly in [65.0, 78.5], Z=0..19.8)
    # Finer 10-floor mullion grid so it reads as a distant high-rise silhouette above the overpass bridge!
    tx0, tx1 = 76.5, 86.8
    ty0, ty1 = 65.0, 78.5
    tcx, tcy = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
    th = 19.8
    tw, td = tx1 - tx0, ty1 - ty0
    scope.box((tcx, tcy, 0.5 * th), (tw, td, th), p["charcoal_tower"])
    scope.box((tcx, tcy, th + 0.16), (tw + 0.18, td + 0.18, 0.32), p["charcoal_rib"])
    scope.box((tcx, tcy, th + 0.72), (tw * 0.54, td * 0.50, 0.90), p["charcoal_tower"])

    n_fl_d = 10
    dfl_h = 1.86
    for fl in range(n_fl_d):
        zf0 = 0.80 + fl * dfl_h
        _quad_x(scope, tx0 - 0.05, ty0 + 0.3, ty1 - 0.3, zf0, zf0 + 1.32, p["fglass_dark"][fl % 4], face_east=False)
        _quad_y(scope, tx0 + 0.3, tx1 - 0.3, ty0 - 0.05, zf0, zf0 + 1.32, p["fglass_dark"][(fl + 1) % 4], face_south=True)
    for k_rib in range(12):
        ry = ty0 + td * k_rib / 11.0
        scope.box((tx0 - 0.07, ry, 0.5 * th), (0.12, 0.08, th), p["charcoal_rib"])
    for k_rib in range(9):
        rx = tx0 + tw * k_rib / 8.0
        scope.box((rx, ty0 - 0.07, 0.5 * th), (0.08, 0.12, th), p["charcoal_rib"])

    # Lower companion dark podium block SW of tower (lx in [76.2, 87.8], ly in [53.2, 64.6], Z=0..11.4)
    scope.box((82.0, 58.9, 5.70), (11.6, 11.4, 11.40), p["charcoal_tower"])
    scope.box((82.0, 58.9, 11.52), (11.8, 11.6, 0.24), p["charcoal_rib"])

    # 4. CONTINUOUS DISTANT HORIZON SEAL #2: Under Right Span of Upper Overpass (lx in [76.2, 92.4], ly in [-27.5, +78.5])
    # Completely closes the empty wedge ly in [26.0, 53.5] AND far SE road horizon past lx=91.0 road end & lx=87.8 ramp!
    # Far SE perimeter highway embankment / abutment backdrop across ALL ly in [-27.5, +78.5] at lx in [91.15, 92.55]
    scope.box((91.85, 25.5, 2.85), (1.40, 106.0, 5.70), p["horizon_embank"])
    scope.box((91.85, 25.5, 5.82), (1.55, 106.2, 0.24), p["res_trim"])
    # Articulated mid-rise commercial/office blocks sealing the wedge ly in [27.5, 53.5] at lx in [88.8, 92.4] (clear of lx=87.8 ramp!)
    _horizon_urban_building(scope, p, 88.85, 92.4, 41.8, 53.4, 13.2, "cool_office", "res_trim", face_dir="nw", seed=301)
    _horizon_urban_building(scope, p, 88.85, 92.4, 27.8, 41.6, 9.6, "warm_brick", "res_trim", face_dir="nw", seed=302)
    _horizon_urban_building(scope, p, 87.2, 92.4, 53.5, 78.2, 13.8, "sand_office", "res_trim", face_dir="nw", seed=303)

    # Siyuanqiao SE Under-Bridge Commercial Blocks (lx in [76.2, 91.2], ly in [-27.5, +28.2] — continuous with zero gap!)
    _horizon_urban_building(scope, p, 76.2, 91.2, -27.5, 0.2, 15.6, "sand_office", "res_trim", face_dir="nw", seed=304)
    _horizon_urban_building(scope, p, 76.4, 91.2, 0.2, 28.2, 16.8, "cool_office", "res_trim", face_dir="nw", seed=305)

    # 5. SW Outer Ring-Road Context behind Cameras (ly in [-28.0, -13.2], lx in [-125.0, +51.5])
    sw_blocks = (
        (-122.0, -68.0, -27.5, -13.5, 17.5, "cool_office", "res_trim"),
        (-62.0, -10.0, -27.5, -13.5, 15.2, "sand_office", "res_trim"),
        (-4.0, 50.5, -27.5, -13.5, 18.6, "res_cream", "res_trim"),
    )
    for idx, (bx0, bx1, by0, by1, bh, wk, tk) in enumerate(sw_blocks):
        bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
        scope.box((bcx, bcy, 0.5 * bh), (bx1 - bx0, by1 - by0, bh), p[wk])
        scope.box((bcx, bcy, bh + 0.16), (bx1 - bx0 + 0.2, by1 - by0 + 0.2, 0.32), p[tk])
        n_bx = max(4, int((bx1 - bx0) // 4.8))
        step_x = (bx1 - bx0) / n_bx
        for kb in range(n_bx):
            wx = bx0 + (kb + 0.5) * step_x
            for fl in range(int((bh - 1.2) // 3.4)):
                wz0 = 1.15 + fl * 3.4
                _quad_y(
                    scope,
                    wx - step_x * 0.28,
                    wx + step_x * 0.28,
                    by1 + 0.06,
                    wz0,
                    wz0 + 1.80,
                    p["fglass_res"][(idx + kb + fl) % 4],
                    face_south=False,
                )


def build_landmark(ir, root):
    """Build all C04 syq-ikea IKEA megastore and Siyuanqiao peripheral urban architecture."""
    p = _palette(ir)
    _build_ikea_megabox(root, p)
    _build_peripheral_skyline_and_context(root, p)
