"""798 Art Zone (C01 art798) — Multi-Sector Street, Multi-Step Brick Terrace & Guardrails.

Local coordinate frame (`origin = (2894.0, 8257.0, 0.0)`, `rotation_deg = 0.0`):
  Tile bounds `bounds_xy_m = [2000, 8000, 3000, 9000]` -> local `lx in [-894.0, +106.0]`,
  `ly in [-257.0, +743.0]`.

Three georeferenced, spatially separated street sectors inside the 1 km tile:
  1. Sector A (`706北一街 / 797路` & Enjoy Art Museum forecourt, `Main` / `Offset` / `Ref_ART_03_798Bauhaus`):
     - Multi-step red-brick terrace platform (`PLAZA_Z = 0.34 m`, 3 red-brick risers along south & SE edge),
       low white tubular U-arch guardrail (`低矮白色拱栏`), 7.4 m unmarked north-going gallery alley,
       bolted black-yellow rubber speed bump (`ly = 7.38 m`), and `beijing_assets.road` wear/covers.
  2. Sector B (`798路` UCCA front gallery pedestrian street, `Ref_ART_04_798GallerySt`, target `C01-UC`):
     - Child scope `uc` at `(-100.3, -200.1, 0.0)`, `yaw = radians(178.37)` (`+U` WNW along 798 Rd).
     - Permanent gallery walk boundaries: 6.2 m slow carriageway, twin low white U-arch guardrails,
       left UCCA clay-brick promenade, and right stacked-stone raised planter terrace walls (zero umbrellas).
  3. Sector C (`酒仙桥北路` 798 north outer street cross-section, `Ref_ART_01_axis`, target `C01-JX`):
     - Child scope `jx` at `(-235.2, +204.6, 0.0)`, `yaw = radians(181.40)` (`+U` West along Jiuxianqiao N Rd).
     - Bidirectional urban collector road with flat double yellow centerline (`v = +3.76, +3.96 m` at `Z = 0.003`),
       central white steel median fence, south non-motorized lane barrier broken at the 798 North vehicular
       gate (`车行口`, `u in [14.2, 27.8]`), bike corral, and north tree verge + segregated bike/slow lane (`慢行带`).
"""

from __future__ import annotations

import math
from math import pi, radians
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

PLAZA_Z = 0.34
SECTOR_B_ORIGIN = (-100.3, -200.1, 0.0)
SECTOR_B_YAW = radians(178.37)
SECTOR_C_ORIGIN = (-235.2, 204.6, 0.0)
SECTOR_C_YAW = radians(181.40)


def _arched_guardrail(
    scope,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    z_ground: float,
    n_bays: int,
    rail_white: int,
    rail_collar: int,
    rail_shoe: int,
    rail_reflect: int,
    *,
    include_start_post: bool = True,
    include_end_post: bool = True,
    detailed: bool = True,
) -> None:
    """798 Art Zone signature low white tubular U-arch guardrail on cast-iron shoes."""
    dx_tot = x1 - x0
    dy_tot = y1 - y0
    run_len = math.hypot(dx_tot, dy_tot)
    if run_len < 0.3 or n_bays < 1:
        return
    ux, uy = dx_tot / run_len, dy_tot / run_len
    yaw = math.atan2(uy, ux)
    bay_len = run_len / n_bays

    z_rail_lo = z_ground + 0.068
    z_rail_mid = z_ground + 0.124
    z_arch_spring = z_ground + 0.385
    r_arch = 0.112
    angles = [pi * k / (10.0 if detailed else 7.0) for k in range((10 if detailed else 7) + 1)]
    t_segs = 8 if detailed else 6

    for b in range(n_bays + 1):
        if (b == 0 and not include_start_post) or (b == n_bays and not include_end_post):
            continue
        px = x0 + ux * (b * bay_len)
        py = y0 + uy * (b * bay_len)
        scope.box((px, py, z_ground + 0.018), (0.15, 0.25, 0.036), rail_shoe, local_yaw=yaw)
        scope.box((px, py, z_ground + 0.046), (0.09, 0.11, 0.020), rail_collar, local_yaw=yaw)
        scope.box((px, py, z_ground + 0.290), (0.054, 0.054, 0.455), rail_white, local_yaw=yaw)
        scope.box((px, py, z_ground + 0.525), (0.066, 0.066, 0.016), rail_white, local_yaw=yaw)
        if b in (0, n_bays):
            scope.box((px, py, z_ground + 0.44), (0.058, 0.058, 0.040), rail_reflect, local_yaw=yaw)

    for b in range(n_bays):
        s_a = b * bay_len + 0.028
        s_b = (b + 1) * bay_len - 0.028
        if s_b - s_a < 0.20:
            continue
        ax, ay = x0 + ux * s_a, y0 + uy * s_a
        bx, by = x0 + ux * s_b, y0 + uy * s_b
        scope.cylinder((ax, ay, z_rail_lo), (bx, by, z_rail_lo), 0.016, rail_white, t_segs)
        scope.cylinder((ax, ay, z_rail_mid), (bx, by, z_rail_mid), 0.013, rail_white, t_segs)
        span = s_b - s_a
        n_hoops = max(1, int(round(span / 0.31)))
        pitch = span / n_hoops
        for h in range(n_hoops):
            sc = s_a + (h + 0.5) * pitch
            for leg_s in (sc - r_arch, sc + r_arch):
                lx_a, ly_a = x0 + ux * leg_s, y0 + uy * leg_s
                scope.cylinder((lx_a, ly_a, z_rail_lo), (lx_a, ly_a, z_arch_spring), 0.0145, rail_white, t_segs)
            prev_pt = None
            for ang in angles:
                s_pt = sc + math.cos(ang) * r_arch
                z_pt = z_arch_spring + math.sin(ang) * r_arch
                cur_pt = (x0 + ux * s_pt, y0 + uy * s_pt, z_pt)
                if prev_pt is not None:
                    scope.cylinder(prev_pt, cur_pt, 0.0145, rail_white, t_segs)
                prev_pt = cur_pt


def _median_picket_fence(
    scope,
    u0: float,
    u1: float,
    v_pos: float,
    z0: float,
    height: float,
    fence_white: int,
    base_rubber: int,
    reflect_red: int,
    *,
    bay_len: float = 3.10,
) -> None:
    """Beijing municipal white tubular steel road median / bike-lane isolation fence."""
    total = u1 - u0
    if total < 0.8:
        return
    n_bays = max(1, int(round(total / bay_len)))
    step = total / n_bays
    z_lo = z0 + 0.16
    z_hi = z0 + height - 0.08
    for i in range(n_bays + 1):
        pu = u0 + i * step
        # Transverse dark rubber sleeper foot resting on asphalt above Z=0.006 (clear of Z=0.003 lines)
        scope.box((pu, v_pos, z0 + 0.036), (0.20, 0.64, 0.056), base_rubber)
        scope.box((pu, v_pos, z0 + 0.5 * height + 0.03), (0.062, 0.062, height), fence_white)
        scope.box((pu, v_pos, z0 + height + 0.04), (0.076, 0.076, 0.024), fence_white)
        if i in (0, n_bays) or i % 4 == 0:
            scope.box((pu, v_pos, z0 + height - 0.12), (0.066, 0.066, 0.055), reflect_red)
    for i in range(n_bays):
        sa = u0 + i * step + 0.035
        sb = u0 + (i + 1) * step - 0.035
        um = 0.5 * (sa + sb)
        w = sb - sa
        scope.box((um, v_pos, z_lo), (w, 0.036, 0.038), fence_white)
        scope.box((um, v_pos, z_hi), (w, 0.036, 0.042), fence_white)
        n_pickets = max(4, int(round(w / 0.21)))
        p_step = w / n_pickets
        for k in range(1, n_pickets):
            ku = sa + k * p_step
            scope.box((ku, v_pos, 0.5 * (z_lo + z_hi) + 0.02), (0.022, 0.024, z_hi - z_lo + 0.06), fence_white)


def _storm_grate(scope, cx: float, cy: float, along_y: bool, iron: int, pit: int, collar: int) -> None:
    """Clean 8-bar recessed cast-iron storm-drain grate along road curb."""
    w, l = (0.36, 0.76) if along_y else (0.76, 0.36)
    scope.box((cx, cy, 0.002), (w + 0.08, l + 0.08, 0.004), collar)
    scope.box((cx, cy, 0.004), (w, l, 0.005), pit)
    for k in range(7):
        off = -0.27 + k * 0.09
        if along_y:
            scope.box((cx, cy + off, 0.0075), (w - 0.04, 0.024, 0.004), iron)
        else:
            scope.box((cx + off, cy, 0.0075), (0.024, l - 0.04, 0.004), iron)


def _build_sector_a_706(root, m: dict[str, int], rng: Random) -> None:
    """Sector A: 706 North 1st St / 797 Rd, multi-step red-brick terrace, low arch rail & narrow alley."""
    # Sub-datum base skirt & industrial block aprons (lx in [-145, +94], ly in [-65, +226])
    root.box((-25.5, 80.5, -0.20), (239.0, 291.0, 0.32), m["mortar_bed"])
    root.box((-85.5, 122.5, 0.07), (119.0, 205.0, 0.14), m["lot_apron"])
    root.box((-90.0, 11.0, 0.07), (110.0, 18.4, 0.14), m["lot_apron"])
    root.box((49.5, 114.0, 0.07), (87.0, 220.0, 0.14), m["lot_apron"])
    root.box((-25.5, -40.5, 0.07), (239.0, 49.0, 0.14), m["lot_apron"])

    # Asphalt carriageways at Z = 0.00 m: E-W 797 Rd / 706 North 1st St & N-S narrow gallery alley
    root.box((-25.5, -5.10, -0.06), (239.0, 13.80, 0.12), m["asphalt"])
    root.box((0.60, 110.90, -0.06), (7.40, 218.20, 0.12), m["asphalt"])

    # Concrete gutter strips & repair patches
    root.box((-3.00, 108.4, 0.001), (0.22, 213.2, 0.002), m["gutter_conc"])
    root.box((4.20, 108.4, 0.001), (0.22, 213.2, 0.002), m["gutter_conc"])
    root.box((-74.0, 1.68, 0.001), (141.6, 0.24, 0.002), m["gutter_conc"])
    root.box((48.5, 1.68, 0.001), (88.4, 0.24, 0.002), m["gutter_conc"])
    root.box((-25.5, -11.88, 0.001), (239.0, 0.24, 0.002), m["gutter_conc"])

    for px, py, pw, pl in (
        (-0.90, 9.8, 2.8, 1.5),
        (1.35, 23.2, 3.6, 1.8),
        (-0.40, 41.0, 3.1, 2.6),
        (1.85, 0.6, 2.8, 1.3),
        (-6.20, -2.8, 5.4, 2.1),
        (6.40, -3.5, 6.2, 2.0),
    ):
        root.box((px, py, 0.0012), (pw, pl, 0.002), m["asphalt_patch"])

    # Shared `beijing_assets.road` tire-polish tracks, bitumen crack seals & cast-iron manhole covers
    worn_tracks(root, -135.0, 88.0, (-8.5, -2.2), m["asphalt_polish"], seed=79801)
    alley_road = root.child((0.0, 0.0, 0.0), pi * 0.5)
    worn_tracks(alley_road, 2.2, 195.0, (-1.55, 0.85), m["asphalt_polish"], seed=79802)
    crack_seals(
        root,
        (
            (-2.1, 2.0, -1.4, 16.5),
            (1.35, 4.5, 0.85, 24.0),
            (-1.85, 13.4, 2.65, 13.9),
            (-9.2, -1.6, 6.8, -1.1),
            (-2.4, -5.2, 12.0, -5.6),
        ),
        m["tar_seam"],
        seed=79803,
    )
    for mx, my in ((2.15, -2.35), (-8.9, -5.4), (0.75, 16.8), (-0.85, 46.5), (1.35, 86.0)):
        iron_cover(root, mx, my, m["cast_iron"], m["cast_iron_rib"])

    for dy_pos in (11.5, 28.5, 52.0, 82.0, 124.0):
        _storm_grate(root, -2.92, dy_pos, True, m["cast_iron_rib"], m["drain_pit"], m["gutter_conc"])
    for dy_pos in (5.8, 22.5, 44.5, 74.0, 116.0):
        _storm_grate(root, 4.12, dy_pos, True, m["cast_iron_rib"], m["drain_pit"], m["gutter_conc"])
    for dx_pos in (-64.0, -38.0, -16.0, 8.5, 28.5):
        _storm_grate(root, dx_pos, 1.62, False, m["cast_iron_rib"], m["drain_pit"], m["gutter_conc"])
        _storm_grate(root, dx_pos + 2.0, -11.82, False, m["cast_iron_rib"], m["drain_pit"], m["gutter_conc"])

    # E-W 797 Rd / 706 North 1st St white lane dashes & east/west zebra crosswalks (C01-R foreground!)
    for k in range(14):
        cx = -126.0 + k * 6.5
        if cx + 3.2 < -34.0:
            root.box((cx + 1.6, -5.10, 0.0028), (3.2, 0.14, 0.003), m["paint_white"])
    for k in range(11):
        cx = 21.0 + k * 6.5
        if cx + 3.2 < 89.0:
            root.box((cx + 1.6, -5.10, 0.0028), (3.2, 0.14, 0.003), m["paint_white"])
    for zx_c in (-31.0, 15.6):
        for s_idx in range(9):
            sy = -10.8 + s_idx * 1.36
            root.box((zx_c, sy, 0.0028), (3.4, 0.56, 0.003), m["paint_white" if s_idx % 2 == 0 else "paint_worn"])

    # Bolted Black-Yellow Rubber Speed Bump across N-S narrow alley mouth (ly = 7.38 m, ART_03!)
    bump_y = 7.38
    seg_w = 0.25
    n_bump = 26
    for idx in range(n_bump):
        xm = -2.60 + (idx + 0.5) * seg_w
        bmat = m["rubber_yellow"] if idx % 2 == 1 else m["rubber_black"]
        root.box((xm, bump_y, 0.022), (seg_w - 0.006, 0.36, 0.044), bmat)
        root.box((xm, bump_y, 0.048), (seg_w - 0.008, 0.20, 0.020), bmat)
        for by_off in (-0.10, 0.10):
            root.cylinder((xm, bump_y + by_off, 0.046), (xm, bump_y + by_off, 0.056), 0.014, m["rail_collar"], 6)

    # =========================================================================
    # MULTI-STEP RED-BRICK FORECOURT TERRACE PLATFORM (厂房前多级红砖台阶平台, Z = 0.34 m)
    # Reconciles C01-F / C01-R 3-riser red-brick stepped terrace with ART_03 winter plaza & arch rail!
    # =========================================================================
    # Main raised terrace core slab (lx in [-34.0, -3.28], ly in [2.10, 20.00], Z = 0.00..0.334 m)
    root.box((-18.64, 11.05, 0.167), (30.72, 17.90, 0.334), m["mortar_bed"])

    # 3 stepped red-brick terrace risers along South edge (ly = 1.08..2.10) & wrapping SE corner
    steps_spec = (
        (0.000, 0.114, 1.08, -2.86),  # Step 1 (lowest street riser)
        (0.114, 0.228, 1.42, -2.98),  # Step 2 (middle riser)
        (0.228, 0.340, 1.76, -3.10),  # Step 3 (upper terrace nosing)
    )
    step_mats = (m["step_brick0"], m["step_brick1"], m["step_brick2"], m["step_brick3"])
    for s_i, (z0, z1, y_front, x_east) in enumerate(steps_spec):
        # Continuous dark mortar riser backing from x = -34.0 to x_east, y_front to 2.16
        w_st = x_east - (-34.0)
        d_st = 2.18 - y_front
        root.box((-34.0 + 0.5 * w_st, y_front + 0.5 * d_st, 0.5 * (z0 + z1)), (w_st, d_st, z1 - z0 - 0.004), m["mortar_bed"])
        # Modular 0.48 m multi-tone red-brick soldier nosing blocks along South step face
        x_cur = -34.0
        b_i = s_i
        while x_cur < x_east - 0.02:
            xn = min(x_east, x_cur + 0.48)
            if not (-31.6 <= x_cur <= -28.8):
                bm = step_mats[b_i % len(step_mats)]
                root.box((0.5 * (x_cur + xn), y_front + 0.17, 0.5 * (z0 + z1)), (xn - x_cur - 0.010, 0.33, z1 - z0), bm)
            x_cur = xn
            b_i += 1
        # Wrap the 3 red-brick steps around the SE corner onto the narrow alley mouth (ly in [y_front, 3.85])
        y_cur = y_front
        while y_cur < 3.85:
            yn = min(3.88, y_cur + 0.46)
            bm = step_mats[b_i % len(step_mats)]
            root.box((x_east - 0.16, 0.5 * (y_cur + yn), 0.5 * (z0 + z1)), (0.31, yn - y_cur - 0.010, z1 - z0), bm)
            y_cur = yn
            b_i += 1

    # West barrier-free brick ramp notch (lx in [-31.6, -28.8], ly in [1.08, 2.60], Z = 0.02 -> 0.34 m)
    ramp_pts = (
        (-31.6, 1.08, 0.02), (-28.8, 1.08, 0.02), (-28.8, 2.60, PLAZA_Z), (-31.6, 2.60, PLAZA_Z),
        (-31.6, 1.08, 0.00), (-28.8, 1.08, 0.00), (-28.8, 2.60, 0.00), (-31.6, 2.60, 0.00),
    )
    root.mesh(ramp_pts, ((0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)), m["curb_granite"])

    # East narrow-alley red-brick & granite retaining curb (lx in [-3.34, -3.10], ly in [3.88, 20.00], Z = 0..0.342 m)
    y_c = 3.88
    ck = 0
    while y_c < 19.98:
        yn = min(20.00, y_c + 0.60)
        root.box((-3.22, 0.5 * (y_c + yn), 0.171), (0.24, yn - y_c - 0.008, 0.342),
                 m["curb_granite"] if ck % 3 == 0 else step_mats[ck % 4])
        y_c = yn
        ck += 1

    # NE plaza corner stepped red-brick pedestal block (lx in [-3.12, -2.42], ly in [17.55, 19.58], ART_03!)
    root.box((-2.77, 18.56, 0.215), (0.70, 2.03, 0.43), m["step_brick1"])
    root.box((-2.77, 18.56, 0.438), (0.74, 2.07, 0.024), m["step_brick0"])

    # Multi-tone weathered clay-brick running-bond terrace paving bands at Z = 0.340 m (clean, lean face count!)
    plaza_tones = (m["plaza_brick0"], m["plaza_brick1"], m["plaza_brick2"], m["plaza_brick3"])
    band_w = 0.72
    x_p = -33.92
    col_i = 0
    while x_p < -3.38:
        xe = min(-3.36, x_p + band_w - 0.012)
        stagger = 0.55 if (col_i % 2 == 1) else 0.0
        y_p = 2.14
        row_i = 0
        while y_p < 19.96:
            step_l = 0.55 if (row_i == 0 and stagger > 0) else 1.12
            ye = min(19.98, y_p + step_l - 0.012)
            # Leave open soil pit around hero platform tree (-9.60, +2.65)!
            xm, ym = 0.5 * (x_p + xe), 0.5 * (y_p + ye)
            if not (-10.35 <= xm <= -8.85 and 2.10 <= ym <= 3.35):
                bm = plaza_tones[(col_i + row_i + rng.randrange(2)) % len(plaza_tones)]
                root.box((xm, ym, PLAZA_Z - 0.004), (xe - x_p, ye - y_p, 0.008), bm)
            y_p += step_l
            row_i += 1
        x_p += band_w
        col_i += 1

    # Two detailed cast-iron plaza manholes on Z = PLAZA_Z (ART_03 foreground left!)
    plaza_scope = root.child((0.0, 0.0, PLAZA_Z))
    iron_cover(plaza_scope, -5.60, 4.50, m["cast_iron"], m["cast_iron_rib"])
    iron_cover(plaza_scope, -13.60, 11.40, m["cast_iron"], m["cast_iron_rib"])

    # Brick-kerbed tree pit on the platform at (-9.60, +2.65, PLAZA_Z) + far-west grey-brick bamboo planter
    root.box((-9.60, 2.72, PLAZA_Z + 0.005), (1.36, 1.22, 0.014), m["soil_dark"])
    for dx_k in (-0.72, 0.72):
        root.box((-9.60 + dx_k, 2.72, PLAZA_Z + 0.035), (0.10, 1.38, 0.07), m["step_brick2"])
    for dy_k in (-0.64, 0.64):
        root.box((-9.60, 2.72 + dy_k, PLAZA_Z + 0.035), (1.34, 0.10, 0.07), m["step_brick2"])

    root.box((-31.10, 16.60, PLAZA_Z + 0.18), (5.45, 1.50, 0.36), m["grey_brick"])
    root.box((-31.10, 16.60, PLAZA_Z + 0.38), (5.56, 1.60, 0.05), m["curb_granite"])
    root.box((-31.10, 16.60, PLAZA_Z + 0.33), (5.10, 1.20, 0.08), m["soil_dark"])

    # Signature 2016 Winter Low White U-Arch Guardrail along East alley terrace rim & SE return (ART_03!)
    _arched_guardrail(
        root, -3.22, 2.24, -3.22, 17.55, PLAZA_Z, 6,
        m["rail_white"], m["rail_collar"], m["rail_shoe"], m["rail_reflect"],
        include_start_post=True, include_end_post=True, detailed=True,
    )
    _arched_guardrail(
        root, -8.65, 2.24, -3.22, 2.24, PLAZA_Z, 2,
        m["rail_white"], m["rail_collar"], m["rail_shoe"], m["rail_reflect"],
        include_start_post=True, include_end_post=False, detailed=True,
    )
    _arched_guardrail(
        root, -27.8, -12.16, -5.2, -12.16, 0.15, 8,
        m["rail_white"], m["rail_collar"], m["rail_shoe"], m["rail_reflect"],
        detailed=False,
    )
    _arched_guardrail(
        root, 6.5, -12.16, 32.5, -12.16, 0.15, 9,
        m["rail_white"], m["rail_collar"], m["rail_shoe"], m["rail_reflect"],
        detailed=False,
    )

    # Sidewalks & 0.15 m granite curbs around Sector A
    # Alley West apron north of Enjoy Art Museum south gable (lx in [-4.02, -3.10], ly in [20.0, 215.0])
    root.box((-3.22, 117.5, 0.077), (0.24, 195.0, 0.154), m["curb_granite"])
    root.box((-3.68, 117.5, 0.075), (0.68, 195.0, 0.150), m["paver_grey"])

    # Alley East curb & sidewalk (lx in [+4.30, +6.45], ly in [1.80, 215.0]) + 2 brick hedge planter beds
    root.box((4.42, 108.4, 0.077), (0.24, 213.2, 0.154), m["curb_granite"])
    root.box((5.50, 108.4, 0.075), (1.92, 213.2, 0.150), m["paver_grey"])
    for hy0, hy1 in ((6.40, 14.30), (16.10, 34.10)):
        ym = 0.5 * (hy0 + hy1)
        hl = hy1 - hy0
        root.box((4.55, ym, 0.18), (0.10, hl, 0.06), m["grey_brick"])
        root.box((5.35, ym, 0.18), (0.10, hl, 0.06), m["grey_brick"])
        root.box((4.95, hy0 + 0.05, 0.18), (0.90, 0.10, 0.06), m["grey_brick"])
        root.box((4.95, hy1 - 0.05, 0.18), (0.90, 0.10, 0.06), m["grey_brick"])
        root.box((4.95, ym, 0.165), (0.72, hl - 0.16, 0.03), m["soil_dark"])

    # E-W North-East sidewalk (lx in [4.30, 92.0], ly in [1.80, 4.60], under East bent-pipe gantry!)
    root.box((48.15, 1.92, 0.077), (87.7, 0.24, 0.154), m["curb_granite"])
    root.box((49.10, 3.32, 0.075), (85.8, 2.56, 0.150), m["paver_warm"])
    root.box((49.10, 3.95, 0.154), (84.0, 0.34, 0.005), m["tactile"])
    # Brick-edged hedge planter curb under the East-side industrial bent-pipe gantry (C01-R right foreground!)
    root.box((16.8, 2.52, 0.24), (21.6, 0.96, 0.18), m["step_brick2"])
    root.box((16.8, 2.52, 0.34), (21.7, 1.04, 0.04), m["curb_granite"])
    root.box((16.8, 2.52, 0.32), (21.3, 0.80, 0.04), m["soil_dark"])

    # E-W North-West & South sidewalks
    root.box((-88.0, 1.92, 0.077), (108.0, 0.24, 0.154), m["curb_granite"])
    root.box((-88.0, 3.62, 0.075), (108.0, 3.16, 0.150), m["paver_grey"])
    root.box((-88.0, 3.20, 0.154), (106.0, 0.34, 0.005), m["tactile"])

    root.box((-25.5, -12.12, 0.077), (239.0, 0.24, 0.154), m["curb_granite"])
    root.box((-25.5, -14.22, 0.075), (239.0, 3.96, 0.150), m["paver_grey"])
    root.box((-25.5, -13.55, 0.154), (236.0, 0.34, 0.005), m["tactile"])


def _build_sector_b_ucca(root, m: dict[str, int]) -> None:
    """Sector B (`uc`): 798 Rd UCCA front gallery pedestrian street (`Ref_ART_04_798GallerySt`, C01-UC)."""
    uc = root.child(SECTOR_B_ORIGIN, SECTOR_B_YAW)

    # Sub-grade base pad strictly inside South tile limit (v <= +40 m -> ly >= -241 > -257)
    uc.box((86.0, 2.0, -0.18), (218.0, 68.0, 0.28), m["mortar_bed"])

    # 6.2 m slow carriageway asphalt at Z = 0.00 m (u in [-20, +192], v in [-3.10, +3.10])
    uc.box((86.0, 0.0, -0.06), (212.0, 6.20, 0.12), m["asphalt"])
    worn_tracks(uc, -16.0, 185.0, (-1.15, 1.15), m["asphalt_polish"], seed=79814)
    crack_seals(uc, ((3.5, -0.8, 28.0, -0.4), (14.0, 1.1, 46.0, 0.7)), m["tar_seam"], seed=79815)
    iron_cover(uc, 12.5, -1.45, m["cast_iron"], m["cast_iron_rib"])
    # Transverse speed bump ahead at u = +42.5 m (visible behind oncoming yellow taxi in ART_04!)
    for idx in range(22):
        vm = -2.65 + (idx + 0.5) * 0.24
        uc.box((42.5, vm, 0.022), (0.34, 0.23, 0.044), m["rubber_yellow" if idx % 2 else "rubber_black"])

    # Twin permanent low white U-arch guardrails bounding both edges of 798 Rd (ART_04 left & right!)
    _arched_guardrail(
        uc, -10.0, 3.18, 44.0, 3.18, 0.15, 18,
        m["rail_white"], m["rail_collar"], m["rail_shoe"], m["rail_reflect"],
        detailed=True,
    )
    _arched_guardrail(
        uc, -10.0, -3.18, 68.0, -3.18, 0.15, 26,
        m["rail_white"], m["rail_collar"], m["rail_shoe"], m["rail_reflect"],
        detailed=True,
    )

    # Left (+V, South): UCCA clay-brick pedestrian promenade & permanent outdoor terrace floor (Z = 0.15 m)
    uc.box((86.0, 3.22, 0.077), (212.0, 0.24, 0.154), m["curb_granite"])
    uc.box((86.0, 6.40, 0.075), (212.0, 6.16, 0.150), m["plaza_brick1"])
    for k in range(26):
        uk = -14.0 + k * 7.8
        uc.box((uk, 6.40, 0.152), (0.28, 6.00, 0.004), m["curb_granite"])
    uc.box((86.0, 22.0, 0.07), (212.0, 25.0, 0.14), m["lot_apron"])

    # Right (-V, North): Stone-paved gallery walk & permanent stacked-slate raised planter beds (ART_04 right!)
    uc.box((86.0, -3.22, 0.077), (212.0, 0.24, 0.154), m["curb_granite"])
    uc.box((86.0, -7.65, 0.075), (212.0, 8.65, 0.150), m["paver_warm"])
    uc.box((86.0, -21.0, 0.07), (212.0, 18.0, 0.14), m["lot_apron"])

    for pu0, pu1 in ((-8.0, 11.4), (20.6, 38.4), (45.6, 78.0)):
        um = 0.5 * (pu0 + pu1)
        ul = pu1 - pu0
        # Stacked-slate masonry planter wall (v in [-5.65, -3.62], Z = 0.15..0.68 m) + stone coping overhang
        uc.box((um, -4.64, 0.40), (ul, 2.02, 0.50), m["slate_wall"])
        for course_z in (0.24, 0.36, 0.48, 0.60):
            uc.box((um, -3.61, course_z), (ul + 0.02, 0.04, 0.035), m["grey_brick"])
        uc.box((um, -4.64, 0.68), (ul + 0.14, 2.14, 0.065), m["curb_granite"])
        uc.box((um, -4.64, 0.66), (ul - 0.36, 1.64, 0.04), m["soil_dark"])


def _build_sector_c_jiuxianqiao(root, m: dict[str, int]) -> None:
    """Sector C (`jx`): Jiuxianqiao North Rd 798 north outer street section (`Ref_ART_01_axis`, C01-JX)."""
    jx = root.child(SECTOR_C_ORIGIN, SECTOR_C_YAW)

    # Sub-grade base pad (u in [-32, +308], v in [-52, +44])
    jx.box((138.0, -4.0, -0.18), (340.0, 96.0, 0.28), m["mortar_bed"])

    # Full bidirectional asphalt carriageway (u in [-30, +304], v in [-5.80, +13.60], Z = 0.00 m)
    jx.box((137.0, 3.90, -0.06), (334.0, 19.40, 0.12), m["asphalt"])
    worn_tracks(jx, -26.0, 285.0, (-4.2, -1.15, 2.10, 5.55, 8.80), m["asphalt_polish"], seed=79831)
    crack_seals(
        jx,
        ((2.0, -0.85, 34.0, -0.95), (6.5, 1.65, 42.0, 1.40), (15.0, -2.4, 16.5, 2.2)),
        m["tar_seam"],
        seed=79832,
    )
    # Foreground-right cast-iron manhole cover visible in ART_01_axis bottom-right!
    iron_cover(jx, 4.85, -1.68, m["cast_iron"], m["cast_iron_rib"])
    iron_cover(jx, 26.5, -2.10, m["cast_iron"], m["cast_iron_rib"])

    # =========================================================================
    # LAYERED ROAD MARKINGS (no z-fighting; clean flat double-yellow centerline at Z = 0.003 m!)
    # Camera `Ref_ART_01_axis` is at (u=0, v=0) looking along +U (West, heading 268.60 deg):
    #   Double yellow centerline at v = +3.76 m and v = +3.96 m -> camera is +3.86 m on RIGHT (`右侧`).
    # =========================================================================
    u_line0, u_line1 = -28.0, 262.0
    for vy_c in (3.76, 3.96):
        hw = 0.06  # total strip width = 0.12 m (in [0.05, 0.22]), length = 290 m (> 6 m), flat at Z = 0.003
        jx.quad(
            (u_line0, vy_c - hw, 0.003),
            (u_line1, vy_c - hw, 0.003),
            (u_line1, vy_c + hw, 0.003),
            (u_line0, vy_c + hw, 0.003),
            m["yellow_line"],
        )

    # Westbound dashed white lane divider at v = +0.48 m (right under 东/西 arrow in ART_01_axis!)
    for k in range(32):
        du0 = -24.0 + k * 8.6
        jx.box((du0 + 1.8, 0.48, 0.0035), (3.6, 0.13, 0.003), m["paint_white"])
        jx.box((du0 + 1.8, 7.18, 0.0035), (3.6, 0.13, 0.003), m["paint_worn"])

    # Westbound right curb/taxi lane solid white line (v = -2.75 m, broken slightly by wear) & eastbound bike line
    jx.box((118.0, -2.75, 0.0035), (292.0, 0.13, 0.003), m["paint_white"])
    jx.box((-3.0, 10.35, 0.0035), (34.0, 0.12, 0.003), m["paint_worn"])
    jx.box((146.0, 10.35, 0.0035), (236.0, 0.12, 0.003), m["paint_worn"])

    # Continuous central white steel median barrier fence along v = +3.86 m (ART_01_axis foreground left!)
    _median_picket_fence(
        jx, -24.0, 248.0, 3.86, 0.004, 1.04,
        m["rail_white"], m["rubber_black"], m["rail_reflect"], bay_len=3.15,
    )

    # South non-motorized bike-lane white barrier fence along v = +10.45 m, BROKEN at 798 North vehicular gate!
    _median_picket_fence(
        jx, -18.0, 14.2, 10.45, 0.004, 0.86,
        m["rail_white"], m["rubber_black"], m["rail_reflect"], bay_len=3.20,
    )
    _median_picket_fence(
        jx, 27.8, 220.0, 10.45, 0.004, 0.86,
        m["rail_white"], m["rubber_black"], m["rail_reflect"], bay_len=3.20,
    )

    # Left (+V, South): 798 Art Zone north sidewalk & non-motorized apron, interrupted by 车行口 [14.8, 27.4]
    jx.box((-9.1, 13.72, 0.077), (47.8, 0.24, 0.154), m["curb_granite"])
    jx.box((-9.1, 16.50, 0.075), (47.8, 5.40, 0.150), m["paver_grey"])
    jx.box((165.7, 13.72, 0.077), (276.6, 0.24, 0.154), m["curb_granite"])
    jx.box((165.7, 16.50, 0.075), (276.6, 5.40, 0.150), m["paver_grey"])
    # Flush asphalt vehicular entrance driveway apron (`车行口`, u in [14.8, 27.4], v in [13.6, 22.0])
    jx.box((21.1, 17.80, 0.015), (12.6, 8.40, 0.030), m["asphalt_patch"])
    jx.box((137.0, 31.0, 0.07), (334.0, 24.0, 0.14), m["lot_apron"])

    # Foreground-left galvanized U-hoop bicycle parking corral (u in [2.5, 13.6], v in [14.2, 16.2], ART_01_axis!)
    for hu in (2.8, 4.4, 6.0, 7.6, 9.2, 10.8, 12.4):
        jx.cylinder((hu, 14.35, 0.15), (hu, 14.35, 0.92), 0.022, m["rail_collar"], 8)
        jx.cylinder((hu, 15.65, 0.15), (hu, 15.65, 0.92), 0.022, m["rail_collar"], 8)
        jx.cylinder((hu, 14.35, 0.92), (hu, 15.65, 0.92), 0.022, m["rail_collar"], 8)

    # Right (-V, North): 0.15 m granite curb, winter tree verge, segregated bike/slow lane & outer sidewalk
    jx.box((137.0, -5.92, 0.077), (334.0, 0.24, 0.154), m["curb_granite"])
    jx.box((137.0, -7.15, 0.075), (334.0, 2.24, 0.150), m["winter_turf"])
    jx.box((137.0, -8.35, 0.077), (334.0, 0.18, 0.154), m["curb_granite"])
    # Segregated North Non-Motorized Bike/Slow Path (`慢行带`, v in [-11.30, -8.44], Z = 0.13 m)
    jx.box((137.0, -9.87, 0.065), (334.0, 2.86, 0.130), m["asphalt_patch"])
    jx.box((11.5, -9.87, 0.132), (8.5, 2.65, 0.004), m["bike_green"])
    # Outer pedestrian sidewalk up to North perimeter fence wall (`v = -14.0`)
    jx.box((137.0, -12.65, 0.075), (334.0, 2.70, 0.150), m["paver_warm"])
    jx.box((137.0, -12.20, 0.154), (330.0, 0.32, 0.005), m["tactile"])
    jx.box((137.0, -33.0, 0.07), (334.0, 38.0, 0.14), m["lot_apron"])


def build_street(ir, root) -> None:
    rng = Random(798201)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"A798_S_{name}", color, kind=kind, rough=rough, metal=metal)

    materials = {
        "asphalt": mat("AsphaltBase", "#525355", rough=0.84, kind="asphalt"),
        "asphalt_patch": mat("AsphaltPatch", "#47484a", rough=0.79, kind="asphalt"),
        "asphalt_polish": mat("AsphaltPolish", "#414346", rough=0.66, kind="asphalt"),
        "tar_seam": mat("BitumenSeal", "#282827", rough=0.45),
        "gutter_conc": mat("GutterConc", "#7b7872", rough=0.82),
        "mortar_bed": mat("MortarBed", "#3b3632", rough=0.91),
        "lot_apron": mat("LotApron", "#73706b", rough=0.85),
        "plaza_brick0": mat("PlazaBrick0", "#8c7266", rough=0.83),
        "plaza_brick1": mat("PlazaBrick1", "#7f6b61", rough=0.85),
        "plaza_brick2": mat("PlazaBrick2", "#957c6f", rough=0.82),
        "plaza_brick3": mat("PlazaBrick3", "#74635c", rough=0.86),
        "step_brick0": mat("StepBrick0", "#8f5845", rough=0.82),
        "step_brick1": mat("StepBrick1", "#7c4c3c", rough=0.85),
        "step_brick2": mat("StepBrick2", "#9a634f", rough=0.81),
        "step_brick3": mat("StepBrick3", "#6b4336", rough=0.87),
        "grey_brick": mat("GreyBrick", "#6c6964", rough=0.85),
        "slate_wall": mat("SlateWall", "#7a756c", rough=0.84),
        "curb_granite": mat("CurbGranite", "#8c8881", rough=0.76),
        "paver_grey": mat("PaverGrey", "#97948d", rough=0.78),
        "paver_warm": mat("PaverWarm", "#a19c93", rough=0.77),
        "tactile": mat("TactileStrip", "#c89932", rough=0.65, kind="paint"),
        "winter_turf": mat("WinterTurf", "#7a7058", rough=0.88),
        "bike_green": mat("BikePathGreen", "#3e6e58", rough=0.72, kind="paint"),
        "paint_white": mat("PaintWhite", "#dcd8cc", rough=0.62, kind="paint"),
        "paint_worn": mat("PaintWorn", "#b9b5aa", rough=0.70, kind="paint"),
        # Registered centerline slot recognized by `beijing_view_checks.py` (`*YellowLine`)
        "yellow_line": mat("YellowLine", "#b69546", rough=0.64, kind="paint"),
        "rubber_black": mat("RubberBlack", "#212224", rough=0.83),
        "rubber_yellow": mat("RubberSpeedBump", "#dcae2a", rough=0.58, kind="paint"),
        "rail_white": mat("RailWhite", "#e4e7e9", rough=0.32, metal=0.20, kind="paint"),
        "rail_collar": mat("RailCollar", "#bcc3c8", rough=0.36, metal=0.45, kind="metal"),
        "rail_shoe": mat("RailShoe", "#46494e", rough=0.52, metal=0.50, kind="metal"),
        "rail_reflect": mat("RailReflect", "#c43829", rough=0.34, metal=0.14, kind="paint"),
        "cast_iron": mat("CastIron", "#484441", rough=0.58, metal=0.54, kind="metal"),
        "cast_iron_rib": mat("CastIronRib", "#5b5651", rough=0.52, metal=0.60, kind="metal"),
        "drain_pit": mat("DrainPit", "#1c1d1f", rough=0.92),
        "soil_dark": mat("SoilDark", "#3c342c", rough=0.92),
    }

    _build_sector_a_706(root, materials, rng)
    _build_sector_b_ucca(root, materials)
    _build_sector_c_jiuxianqiao(root, materials)
