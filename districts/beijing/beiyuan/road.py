"""Beiyuan Rd corridor & parallel Metro Line 5 viaduct + sound barrier for BJ03 B08 beiyuan.

Unified local metric ENU frame: `origin = (-3875.3, 9715.3, 0.0)`, `rotation_deg = 0.0`
(+X = East, +Y = North, +Z = Up).
  - Roadway asphalt datum (Beiyuan Rd SB & NB carriageways): Z = 0.00 m
  - West/East sidewalks & viaduct median bed: Z = +0.15 m
  - Parallel Metro Line 5 box-girder viaduct soffit: Z = +8.25 m (deck Z = +10.38 m,
    white glazed acoustic sound barrier Z = +10.38..+13.05 m)
HARD TILE [-4, 9] BOUNDS: world [-4000, 9000, -3000, 10000] -> local x in [-124.7, +875.3],
y in [-715.3, +284.7]. Every vertex here stays strictly inside `x in [-32.0, +42.0]` and
`y in [-142.0, +281.0]`.
"""

from __future__ import annotations

import math
from random import Random
from beijing_assets.road import worn_tracks, iron_cover


def _dashed_y(
    root,
    x: float,
    y_start: float,
    y_end: float,
    dash: float,
    gap: float,
    width: float,
    z: float,
    mat: int,
) -> None:
    """North-South dashed lane marking along constant x."""
    period = dash + gap
    y = y_start
    while y < y_end - 0.3:
        ya = y
        yb = min(y + dash, y_end)
        root.box((x, 0.5 * (ya + yb), z - 0.001), (width, yb - ya, 0.002), mat)
        y += period


def _pavement_arrow_ns(root, xc: float, yc: float, z: float, mat: int, dir_sign: float = -1.0) -> None:
    """Southbound (-1.0, pointing -Y toward Main camera) or Northbound (+1.0) straight arrow."""
    y_tail = yc - dir_sign * 2.50
    y_neck = yc + dir_sign * 0.72
    y_tip = yc + dir_sign * 2.55
    ya, yb = min(y_tail, y_neck), max(y_tail, y_neck)
    root.quad((xc - 0.10, ya, z), (xc + 0.10, ya, z), (xc + 0.10, yb, z), (xc - 0.10, yb, z), mat)
    if dir_sign < 0:
        root.poly3d(((xc - 0.36, y_neck + 0.08, z), (xc + 0.36, y_neck + 0.08, z), (xc, y_tip, z)), mat)
    else:
        root.poly3d(((xc + 0.36, y_neck - 0.08, z), (xc - 0.36, y_neck - 0.08, z), (xc, y_tip, z)), mat)


def _round_u_arch_guardrail_y(
    root,
    x_c: float,
    y0: float,
    y1: float,
    z_base: float,
    white_mat: int,
    foot_mat: int,
) -> None:
    """Continuous white round-top U-arch steel roadside guardrail along Y (Z = 0..1.06 m)."""
    bay = 2.80
    n_bays = max(1, int(round((y1 - y0) / bay)))
    step = (y1 - y0) / n_bays
    for i in range(n_bays + 1):
        py = y0 + i * step
        root.box((x_c, py, z_base + 0.030), (0.36, 0.24, 0.060), foot_mat)
        root.box((x_c, py, z_base + 0.54), (0.076, 0.076, 0.98), white_mat)
        root.box((x_c, py, z_base + 1.05), (0.094, 0.094, 0.042), white_mat)
        if i == n_bays:
            break
        ym = py + 0.5 * step
        root.box((x_c, ym, z_base + 0.91), (0.050, step, 0.046), white_mat)
        root.box((x_c, ym, z_base + 0.16), (0.046, step, 0.042), white_mat)
        n_loops = 9 if -46.<ym<91. else 6
        pitch = (step - 0.18) / n_loops
        for k in range(n_loops):
            ya = py + 0.12 + k * pitch
            yb = ya + pitch * 0.66
            yc = 0.5 * (ya + yb)
            root.box((x_c, ya, z_base + 0.56), (0.026, 0.024, 0.76), white_mat)
            root.box((x_c, yb, z_base + 0.56), (0.026, 0.024, 0.76), white_mat)
            if not -46.<ym<91.:
                continue
            root.beam((x_c, ya, z_base + 0.95), (x_c, yc - 0.024, z_base + 1.03), 0.026, 0.024, white_mat)
            root.beam((x_c, yc - 0.024, z_base + 1.03), (x_c, yc + 0.024, z_base + 1.03), 0.026, 0.024, white_mat)
            root.beam((x_c, yc + 0.024, z_base + 1.03), (x_c, yb, z_base + 0.95), 0.026, 0.024, white_mat)


def _chamfered_ring(xc: float, yc: float, hx: float, hy: float, ch: float, z: float) -> list[tuple[float, float, float]]:
    """8-vertex CCW chamfered rectangle ring at elevation z."""
    return [
        (xc + hx - ch, yc - hy, z),
        (xc + hx, yc - hy + ch, z),
        (xc + hx, yc + hy - ch, z),
        (xc + hx - ch, yc + hy, z),
        (xc - hx + ch, yc + hy, z),
        (xc - hx, yc + hy - ch, z),
        (xc - hx, yc - hy + ch, z),
        (xc - hx + ch, yc - hy, z),
    ]


def _loft_rings(root, ring0: list[tuple[float, float, float]], ring1: list[tuple[float, float, float]], mat: int) -> None:
    """Loft side quads + caps between two equal-length CCW rings."""
    n = len(ring0)
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    root.mesh(ring0 + ring1, faces, mat)


def _parallel_viaduct_pier(
    root,
    xc: float,
    yc: float,
    z_ground: float,
    mats: dict[str, int],
) -> None:
    """Massive chamfered architectural concrete pier (2.25 x 2.55 m, Z = +0.15..+8.25 m)."""
    # Base granite/concrete plinth collar on median bed
    r_pl0 = _chamfered_ring(xc, yc, 1.28, 1.44, 0.26, z_ground)
    r_pl1 = _chamfered_ring(xc, yc, 1.24, 1.40, 0.25, z_ground + 0.30)
    _loft_rings(root, r_pl0, r_pl1, mats["pier_groove"])

    # Main chamfered rectangular concrete shaft (2.25 m X x 2.55 m Y, Z = 0.45..6.82 m)
    r_sh0 = _chamfered_ring(xc, yc, 1.125, 1.275, 0.24, z_ground + 0.30)
    r_sh1 = _chamfered_ring(xc, yc, 1.125, 1.275, 0.24, 6.82)
    _loft_rings(root, r_sh0, r_sh1, mats["pier_beige"])

    # Twin vertical architectural reveal grooves on West (road-facing) & South/North faces
    for dy_g in (-0.38, 0.38):
        root.box((xc - 1.122, yc + dy_g, 3.68), (0.035, 0.11, 6.05), mats["pier_groove"])
    for dx_g in (-0.34, 0.34):
        root.box((xc + dx_g, yc - 1.272, 3.68), (0.11, 0.035, 6.05), mats["pier_groove"])
        root.box((xc + dx_g, yc + 1.272, 3.68), (0.11, 0.035, 6.05), mats["pier_groove"])

    # Black and ochre striping at the bases in B08-F is visible in the
    # southward view. Stop the marking short of the vertical chamfers.
    if yc<50.:
        for side in (-1.,1.):
            panel=root.child((xc,yc+side*1.282,.485),math.pi if side>0 else 0.)
            panel.box((0.,0.,.35),(1.75,.045,.70),mats["dark_metal"])
            for u in (-.84,-.41,.02,.45):
                panel.quad((u,-.028,.027),(u+.195,-.028,.027),
                           (u+.411,-.028,.671),(u+.216,-.028,.671),mats["ochre"])
    # Subtle flared capital (Z = 6.82..8.14 m) widening to support the 5.4 m girder soffit
    r_cp0 = _chamfered_ring(xc, yc, 1.14, 1.28, 0.24, 6.82)
    r_cp1 = _chamfered_ring(xc, yc, 1.88, 1.42, 0.30, 7.86)
    r_cp2 = _chamfered_ring(xc, yc, 2.12, 1.46, 0.32, 8.14)
    _loft_rings(root, r_cp0, r_cp1, mats["pier_beige"])
    _loft_rings(root, r_cp1, r_cp2, mats["girder_cornice"])

    # Dark elastomeric bridge bearing pads (Z = 8.14..8.25 m)
    for dx_b in (-1.32, 1.32):
        root.box((xc + dx_b, yc, 8.195), (0.86, 1.04, 0.11), mats["dark_metal"])

    # Grey PVC drainage downspout strapped along East/North pier corner
    px_d, py_d = xc + 1.06, yc + 1.08
    root.cylinder((px_d, py_d, z_ground + 0.05), (px_d, py_d, 6.85), 0.068, mats["pvc_pipe"], 8)
    root.cylinder((px_d, py_d, 6.85), (xc + 2.15, py_d, 8.26), 0.068, mats["pvc_pipe"], 8)
    for zs in (1.4, 2.8, 4.2, 5.6, 6.7):
        root.box((px_d - 0.04, py_d - 0.04, zs), (0.18, 0.18, 0.04), mats["dark_metal"])


def _parallel_box_girder_span(
    root,
    xc: float,
    ya: float,
    yb: float,
    mats: dict[str, int],
) -> None:
    """Curved-belly trapezoidal concrete box-girder span (Z = +8.25..+10.38 m)."""
    ym = 0.5 * (ya + yb)
    span = yb - ya
    # Flat dark-shaded underside soffit (width 5.4 m: x in [8.9, 14.3] @ Z = 8.25 m)
    root.box((xc, ym, 8.31), (5.40, span, 0.12), mats["girder_soffit"])
    # Upper cantilevered deck cornice slab (width 9.8 m: x in [6.7, 16.5] @ Z = 9.98..10.38 m)
    root.box((xc, ym, 10.18), (9.80, span, 0.40), mats["girder_cornice"])

    if -54.<ym<100.:
        # Longitudinal drip mould and recessed edge joint beneath the barrier.
        for sign in (-1.,1.):
            root.box((xc+sign*4.84,ym,9.976),(.10,span,.057),mats["girder_web"])
            root.box((xc+sign*4.90,ym,10.30),(.04,span,.048),mats["pier_groove"])
        for i in range(1,12):
            root.box((xc,ya+i*span/12.,8.25),(5.32,.016,.012),mats["pier_groove"])

    # Cambered lower haunch + outward-sloping trapezoidal webs + cantilever drip soffits
    for side in (-1.0, 1.0):
        x0 = xc + side * 2.70  # Z = 8.25
        x1 = xc + side * 3.12  # Z = 8.52 curved haunch
        x2 = xc + side * 4.58  # Z = 9.94 web top
        x3 = xc + side * 4.90  # Z = 9.98 cornice toe
        # Wind from the soffit outward, so the sloped web faces down.
        if side > 0:
            root.quad((x0, ya, 8.25), (x0, yb, 8.25), (x1, yb, 8.52), (x1, ya, 8.52), mats["girder_soffit"])
            root.quad((x1, ya, 8.52), (x1, yb, 8.52), (x2, yb, 9.94), (x2, ya, 9.94), mats["girder_web"])
            root.quad((x2, ya, 9.94), (x2, yb, 9.94), (x3, yb, 9.98), (x3, ya, 9.98), mats["girder_soffit"])
        else:
            root.quad((x0, yb, 8.25), (x0, ya, 8.25), (x1, ya, 8.52), (x1, yb, 8.52), mats["girder_soffit"])
            root.quad((x1, yb, 8.52), (x1, ya, 8.52), (x2, ya, 9.94), (x2, yb, 9.94), mats["girder_web"])
            root.quad((x2, yb, 9.94), (x2, ya, 9.94), (x3, ya, 9.98), (x3, yb, 9.98), mats["girder_soffit"])


def _glazed_sound_barrier_run(
    root,
    x_edge: float,
    inward_dir: float,
    y0: float,
    y1: float,
    mats: dict[str, int],
) -> None:
    """Continuous white-framed glazed Metro Line 5 acoustic sound barrier (Z = +10.38..+13.05 m)."""
    span = y1 - y0
    ym = 0.5 * (y0 + y1)

    # Continuous lower white acoustic cassette panels (Z = 10.38..11.15 m) + micro-seam
    root.box((x_edge, ym, 10.765), (0.09, span, 0.77), mats["barrier_cassette"])
    root.box((x_edge - inward_dir * 0.05, ym, 10.76), (0.015, span, 0.03), mats["pier_groove"])

    # Continuous middle ribbon of dark-gasketed translucent blue-sky acoustic windows (Z = 11.15..12.25 m)
    root.box((x_edge, ym, 11.17), (0.10, span, 0.055), mats["gasket_dark"])
    root.box((x_edge, ym, 12.23), (0.10, span, 0.055), mats["gasket_dark"])
    root.box((x_edge, ym, 11.70), (0.035, span - 0.10, 1.02), mats["acoustic_glass"])

    # Upper white acoustic fascia (Z = 12.25..12.72 m) & inward-angled top deflector hood (Z = 12.72..13.05 m)
    root.box((x_edge, ym, 12.485), (0.09, span, 0.47), mats["barrier_white"])
    x_hood_in = x_edge + inward_dir * 0.36
    if inward_dir > 0:
        # West barrier (x = +6.82, curving East +X).
        root.quad((x_edge - 0.04, y0, 12.72), (x_edge - 0.04, y1, 12.72), (x_hood_in, y1, 13.05), (x_hood_in, y0, 13.05), mats["barrier_white"])
        root.quad((x_edge + 0.04, y1, 12.70), (x_edge + 0.04, y0, 12.70), (x_hood_in + 0.04, y0, 13.02), (x_hood_in + 0.04, y1, 13.02), mats["barrier_cassette"])
    else:
        root.quad((x_edge + 0.04, y1, 12.72), (x_edge + 0.04, y0, 12.72), (x_hood_in, y0, 13.05), (x_hood_in, y1, 13.05), mats["barrier_white"])
        root.quad((x_edge - 0.04, y0, 12.70), (x_edge - 0.04, y1, 12.70), (x_hood_in - 0.04, y1, 13.02), (x_hood_in - 0.04, y0, 13.02), mats["barrier_cassette"])

    # Crisp off-white steel H-posts every 2.80 m curving inward at the top hood + dark gasket mullions
    bay = 2.80
    n_bays = max(1, int(round(span / bay)))
    step = span / n_bays
    for i in range(n_bays + 1):
        py = y0 + i * step
        root.box((x_edge, py, 11.55), (0.18, 0.18, 2.34), mats["barrier_white"])
        root.box((x_edge - inward_dir * .069, py, 11.70), (.062,.042,1.12), mats["gasket_dark"])
        root.beam((x_edge, py, 12.70), (x_hood_in, py, 13.05), 0.16, 0.14, mats["barrier_white"])


def build_road(ir, root) -> None:
    """Build Beiyuan Rd carriageway, sidewalks, and parallel Metro Line 5 viaduct + sound barrier."""
    wear = Random(20261002)

    # --- Materials ---
    sub_base = ir.mat("BY_R_SubBase", "#585752", kind="concrete", rough=0.90)
    asphalt_main = ir.mat("BY_R_AsphaltMain", "#43474d", kind="asphalt", rough=0.82)
    asphalt_dark = ir.mat("BY_R_AsphaltDark", "#3d4044", kind="asphalt", rough=0.85)
    asphalt_light = ir.mat("BY_R_AsphaltLight", "#474a50", kind="asphalt", rough=0.85)
    asphalt_polish = ir.mat("BY_R_AsphaltPolish", "#3c4046", kind="asphalt", rough=0.68)
    asphalt_sanded = ir.mat("BY_R_AsphaltSanded", "#4d5158", kind="asphalt", rough=0.76)
    tar_seam = ir.mat("BY_R_TarSeam", "#23262a", kind="asphalt", rough=0.62)

    paint_white = ir.mat("BY_R_PaintWhite", "#ceccc3", kind="paint", rough=0.44)

    kerb_a = ir.mat("BY_R_GraniteKerbA", "#95948e", kind="stone", rough=0.68)
    kerb_b = ir.mat("BY_R_GraniteKerbB", "#85847e", kind="stone", rough=0.72)
    walk_tiles = (
        ir.mat("BY_R_Walk0", "#a6a49d", kind="stone", rough=0.73),
        ir.mat("BY_R_Walk1", "#9b9992", kind="stone", rough=0.76),
        ir.mat("BY_R_Walk2", "#afada6", kind="stone", rough=0.72),
    )
    tactile_yellow = ir.mat("BY_R_TactileYellow", "#c59b39", kind="stone", rough=0.65)
    median_grass = ir.mat("BY_R_MedianGrass", "#4c5c38", kind="leaf", rough=0.88)

    fence_white = ir.mat("BY_R_FenceWhite", "#eceae4", kind="paint", rough=0.30, metal=0.18)
    iron_black = ir.mat("BY_R_ParkIron", "#24282e", kind="metal", rough=0.42, metal=0.60)
    pole_silver = ir.mat("BY_R_PoleSilver", "#acb3ba", kind="metal", rough=0.35, metal=0.66)
    dark_metal = ir.mat("BY_R_DarkMetal", "#2d3239", kind="metal", rough=0.42, metal=0.58)
    lamp_lens = ir.mat("BY_R_LampLens", "#ebf1f5", kind="glass", rough=0.14, emit=0.16)

    # Signature 1 Parallel Metro Line 5 Viaduct & Glazed Sound Barrier Materials
    pier_beige = ir.mat("BY_R_PierBeige", "#cbc6b9", kind="concrete", rough=0.74)
    pier_groove = ir.mat("BY_R_PierGroove", "#a9a498", kind="concrete", rough=0.78)
    girder_soffit = ir.mat("BY_R_GirderSoffit", "#73716b", kind="concrete", rough=0.84)
    girder_web = ir.mat("BY_R_GirderWeb", "#9d9a92", kind="concrete", rough=0.78)
    girder_cornice = ir.mat("BY_R_GirderCornice", "#bab6ab", kind="concrete", rough=0.73)
    pvc_pipe = ir.mat("BY_R_PvcPipe", "#8d8b84", kind="metal", rough=0.48, metal=0.22)

    barrier_white = ir.mat("BY_R_BarrierWhite", "#e8e7e2", kind="paint", rough=0.30, metal=0.18)
    barrier_cassette = ir.mat("BY_R_BarrierCassette", "#d8d7d1", kind="paint", rough=0.34, metal=0.22)
    gasket_dark = ir.mat("BY_R_GasketDark", "#343a40", kind="metal", rough=0.46, metal=0.40)
    acoustic_glass = ir.mat("BY_R_AcousticGlass", "#7d9cb2", kind="glass", rough=0.09, metal=0.10)

    sign_blue = ir.mat("BY_R_SignBlue", "#1e5398", kind="paint", rough=0.34, metal=0.10)
    sign_back = ir.mat("BY_R_SignBack", "#888f96", kind="metal", rough=0.42, metal=0.58)
    cast_iron = ir.mat("BY_R_CastIron", "#36393d", kind="metal", rough=0.56, metal=0.65)

    viaduct_mats = {
        "ochre":ir.mat("BY_R_bands","#d4ae53",rough=.61),
        "pier_beige": pier_beige,
        "pier_groove": pier_groove,
        "girder_soffit": girder_soffit,
        "girder_web": girder_web,
        "girder_cornice": girder_cornice,
        "pvc_pipe": pvc_pipe,
        "dark_metal": dark_metal,
        "barrier_white": barrier_white,
        "barrier_cassette": barrier_cassette,
        "gasket_dark": gasket_dark,
        "acoustic_glass": acoustic_glass,
    }

    y0_cor, y1_cor = -142.0, 281.0
    cor_len = y1_cor - y0_cor
    cor_ym = 0.5 * (y0_cor + y1_cor)
    n_seg = 15
    dy_seg = cor_len / n_seg

    # =========================================================================
    # 0. CONTINUOUS SUB-BASE & SEGMENTED SOUTHBOUND / NORTHBOUND ASPHALT (Z = 0.00 m)
    # =========================================================================
    for i in range(n_seg):
        ym = y0_cor + (i + 0.5) * dy_seg
        # Ground sub-base across x in [-30.0, +41.0], y in [-142.0, +281.0], top Z = -0.03 m
        root.box((5.50, ym, -0.125), (71.00, dy_seg, 0.19), sub_base)
        # West Southbound main carriageway: x in [-12.8, +6.55], Z = 0.00 m
        root.box((-3.125, ym, -0.03), (19.35, dy_seg, 0.06), asphalt_main)
        # East Northbound carriageway: x in [+19.2, +30.5], Z = 0.00 m
        root.box((24.85, ym, -0.03), (11.30, dy_seg, 0.06), asphalt_main)

    # The brick pavilion and residential block share a forecourt. A single
    # flush approach from the curb serves the parked SUV at the white return.
    root.box((-19.65,-66.3,.075),(13.7,151.4,.15),walk_tiles[0])
    root.box((-19.65,12.9,.075),(13.70,7.0,.15),walk_tiles[1])
    # North bays

    n_nw_seg = 10
    dy_nw = (281.0 - 16.4) / n_nw_seg
    for i in range(n_nw_seg):
        ym_nw = 16.4 + (i + 0.5) * dy_nw
        root.box((-19.65, ym_nw, 0.075), (13.70, dy_nw, 0.150), walk_tiles[i % 3])

    # Break in the roadside stone kerb south of the gym entrance.
    for ky_i in range(-141, 281, 2):
        ky = ky_i + 0.5
        if -9.7<ky<-4.:
            continue
        root.box((-12.92, ky, 0.076), (0.24, 1.96, 0.152), kerb_a if (ky_i // 2) % 2 == 0 else kerb_b)
        if (ky_i // 2) % 10 == 4:
            root.box((-12.58, ky, 0.004), (0.34, 0.68, 0.006), cast_iron)

    # Tactile yellow blind-path along x = -16.2 & stone square parking-blocker bollards (TYG_01_facade left!)
    root.box((-16.20,69.5,.1525),(.38,422.,.003),tactile_yellow)
    for by_sq in (-18.,-14.5,-11.1,-4.1,1.38,3.46):
        root.box((-13.60, by_sq, 0.42), (0.30, 0.30, 0.54), kerb_a)
        root.box((-13.60, by_sq, 0.71), (0.24, 0.24, 0.05), kerb_b)

    # Parking area separated from the pedestrian strip. The low bronze edge
    # along the residential shops is broken at the entrance paths.
    for y in (-23.,-16.,-9.,-2.,5.,12.,19.):
        root.box((-20.93,y,.153),(4.81,.094,.006),paint_white)
    bronze=ir.mat("BY_R_frontage","#986f45",rough=.69)
    for y,run in ((24.,9.),(37.,11.),(50.,8.),(62.,11.),(74.,8.)):
        root.box((-17.73,y,.44),(.44,run,.58),bronze)
        root.box((-17.73,y,.75),(.50,run+.1,.058),kerb_a)
        for a in range(int(run//2)):
            root.box((-17.49,y-run*.5+1.+a*2.,.44),(.072,.10,.57),kerb_b)
    # Curved silver municipal streetlights along West sidewalk (x = -13.65, Z = 10.5 m, clear of all trees!)
    for ly_w in (-62.0, -29.0, 13.5, 49.0, 87.0, 132.0, 167.0, 207.0, 252.0):
        root.cylinder((-13.65, ly_w, 0.15), (-13.65, ly_w, 1.05), 0.18, dark_metal, 10, r2=0.15)
        root.cylinder((-13.65, ly_w, 1.05), (-13.65, ly_w, 9.85), 0.145, pole_silver, 10, r2=0.078)
        root.beam((-13.60, ly_w, 9.65), (-12.20, ly_w, 10.22), 0.07, 0.075, pole_silver)
        root.beam((-12.20, ly_w, 10.22), (-10.85, ly_w, 10.50), 0.058, 0.062, pole_silver)
        root.box((-10.65, ly_w, 10.52), (0.62, 0.28, 0.10), dark_metal)
        root.box((-10.62, ly_w, 10.46), (0.48, 0.20, 0.024), lamp_lens)

    # =========================================================================
    # 2. WEST SOUTHBOUND MULTI-LANE CARRIAGEWAY, ARROWS, MANHOLES & SIGN GANTRY
    # =========================================================================
    # Tonal asphalt repair patches, tire-rut polish bands & bitumen crack seams
    for px, py, pw, pl, pmat in (
        (-7.4, -22.0, 3.2, 20.0, asphalt_dark),
        (-1.6, 22.0, 3.1, 24.0, asphalt_light),
        (1.9, 52.0, 3.0, 22.0, asphalt_dark),
        (4.8, 30.0, 2.4, 21.0, asphalt_light),
        (-4.4, 78.0, 3.1, 25.0, asphalt_dark),
        (-1.6, 128.0, 3.1, 26.0, asphalt_light),
    ):
        root.box((px, py, 0.0007), (pw, pl, 0.0014), pmat)

    worn_tracks(root.child((0.,0.,.0007),math.pi/2),-84.,215.,
                (7.4,4.4,1.6,-1.9,-4.85,-21.,-25.),asphalt_polish,seed=308)

    for px, py, dx, dy, steps in (
        (-2.5, 1.5, 0.018, 0.50, 28),
        (0.8, 3.0, -0.016, 0.48, 26),
        (-5.2, 8.0, 0.020, 0.52, 24),
        (-0.8, 7.6, 0.32, 0.02, 9),
    ):
        for _ in range(steps):
            qx = px + dx + wear.uniform(-0.04, 0.04)
            qy = py + dy + wear.uniform(-0.04, 0.04)
            root.beam((px, py, 0.0022), (qx, qy, 0.0022), wear.uniform(0.014, 0.026), 0.0012, tar_seam)
            px, py = qx, qy

    # Foreground left manhole at (-3.8, +5.6) (between red Buick & dark Audi!) + corridor manholes
    for mx, my in ((-3.8, 5.6), (0.6, 23.5), (-6.8, 39.0), (2.8, 61.0), (-2.4, -14.0)):
        iron_cover(root,mx,my,cast_iron,dark_metal)

    # Lane lines aligned cleanly between all scene.py traffic streams (-10.6, -4.2, -1.6, +1.95, +4.85)
    root.box((-12.48, cor_ym, 0.0034), (0.15, cor_len - 2.0, 0.0020), paint_white)
    for x_dash in (-9.00, -5.85, -3.00, 0.22):
        _dashed_y(root, x_dash, -140.0, 279.0, 4.0, 6.0, 0.15, 0.0044, paint_white)
    # Double white solid + dashed priority lane line at x = +3.45 / +3.65 + right edge line at x = +6.15
    root.box((3.45, cor_ym, 0.0034), (0.12, cor_len - 2.0, 0.0020), paint_white)
    _dashed_y(root, 3.66, -140.0, 279.0, 4.0, 6.0, 0.12, 0.0044, paint_white)
    root.box((6.14, cor_ym, 0.0034), (0.15, cor_len - 2.0, 0.0020), paint_white)

    # Southbound White Straight-Ahead Pavement Arrows (pointing -Y toward Main camera!)
    # Foreground bottom arrows at y = +4.2 (right arrow placed at y = +9.8 so it isn't covered by car @ (4.85, 4.4)!)
    _pavement_arrow_ns(root, -1.55, 4.2, 0.0052, paint_white, dir_sign=-1.0)
    _pavement_arrow_ns(root, 1.85, 4.2, 0.0052, paint_white, dir_sign=-1.0)
    _pavement_arrow_ns(root, 4.90, 9.8, 0.0052, paint_white, dir_sign=-1.0)
    for ay_rep in (78.0, 165.0):
        for ax_rep in (-4.4, -1.55, 1.85, 4.90):
            _pavement_arrow_ns(root, ax_rep, ay_rep, 0.0052, paint_white, dir_sign=-1.0)

    # Overhead silver steel L/F-frame traffic direction sign gantry on West side (x = -13.2, y = +61.2 -> x = -4.5)
    gx_w, gy_w = -13.2, 61.2
    root.cylinder((gx_w, gy_w, 0.15), (gx_w, gy_w, 6.65), 0.19, pole_silver, 10, r2=0.16)
    for z_ch in (5.52, 6.22):
        root.cylinder((gx_w, gy_w, z_ch), (-4.45, gy_w, z_ch), 0.095, pole_silver, 10)
    for tx_w in range(-12, -4):
        root.beam((float(tx_w), gy_w, 5.52), (float(tx_w), gy_w, 6.22), 0.045, 0.045, pole_silver)
    # Grey aluminum backplate facing -Y (southbound sign faces +Y toward oncoming traffic!)
    root.box((-8.20, gy_w + 0.12, 5.88), (5.40, 0.05, 1.96), sign_back)
    root.box((-8.20, gy_w + 0.16, 5.88), (5.36, 0.025, 1.92), sign_blue)
    for r_bar in (5.25, 5.88, 6.50):
        root.box((-8.20, gy_w + 0.07, r_bar), (5.44, 0.06, 0.07), pole_silver)

    # =========================================================================
    # 3. RIGHT-EDGE WHITE U-ARCH GUARDRAIL & PARALLEL VIADUCT MEDIAN BELT
    # =========================================================================
    _round_u_arch_guardrail_y(root, 6.38, -141.0, 280.0, 0.00, fence_white, dark_metal)

    # Raised granite median kerbs (x = +6.65 & +19.2, Z = 0..+0.18 m) + green median bed (Z = +0.15 m)
    for i in range(n_seg):
        ym = y0_cor + (i + 0.5) * dy_seg
        root.box((12.925, ym, 0.075), (12.55, dy_seg, 0.150), median_grass)
    for k in range(211):
        ky = -141.0 + k * 2.0
        km = kerb_a if k % 2 == 0 else kerb_b
        root.box((6.76, ky, 0.09), (0.22, 1.96, 0.18), km)
        root.box((19.09, ky, 0.09), (0.22, 1.96, 0.18), km)

    # 1.35 m-tall black wrought-iron picket park fence along east median edge (x = +18.96)
    root.box((18.96, cor_ym, 1.44), (0.055, cor_len - 1.0, 0.048), iron_black)
    root.box((18.96, cor_ym, 0.34), (0.050, cor_len - 1.0, 0.044), iron_black)
    n_pf = int(round((cor_len - 2.0) / 2.8))
    step_pf = (cor_len - 2.0) / n_pf
    for i in range(n_pf + 1):
        fy = -141.0 + i * step_pf
        root.box((18.96, fy, 0.84), (0.09, 0.09, 1.36), iron_black)
        if i < n_pf:
            for pk in range(1, 10):
                root.box((18.96, fy + step_pf * (pk / 10.0), 0.88), (0.026, 0.026, 1.18), iron_black)

    # =========================================================================
    # 4. SIGNATURE 1 — PARALLEL METRO LINE 5 VIADUCT, PIERS & WHITE GLAZED SOUND BARRIER
    # =========================================================================
    vx_c = 11.60
    # Fit the near pier against the eastern tree break from the registered
    # driving view while retaining the nominal 28 m span and track alignment.
    pier_ys = tuple(float(i) for i in range(-114,279,28))
    for py_m in pier_ys:
        _parallel_viaduct_pier(root, vx_c, py_m, 0.15, viaduct_mats)

    span_knots = (-142.0, *pier_ys, 281.0)
    for ya_v, yb_v in zip(span_knots[:-1], span_knots[1:]):
        _parallel_box_girder_span(root, vx_c, ya_v + 0.03, yb_v - 0.03, viaduct_mats)
        if yb_v < 280.5:
            root.box((vx_c, yb_v, 10.17), (9.74, 0.06, 0.36), girder_soffit)

    # Continuous White-Framed Glazed Metro Acoustic Sound Barrier Wall (Z = +10.38..+13.05 m)
    _glazed_sound_barrier_run(root, 6.82, 1.0, -141.8, 280.8, viaduct_mats)
    _glazed_sound_barrier_run(root, 16.38, -1.0, -141.8, 280.8, viaduct_mats)

    # =========================================================================
    # 5. EAST NORTHBOUND BEIYUAN RD CARRIAGEWAY & EAST SIDEWALK (x in [+19.5, +36.5])
    # =========================================================================
    _dashed_y(root, 23.1, -140.0, 279.0, 4.0, 6.0, 0.15, 0.0044, paint_white)
    _dashed_y(root, 26.8, -140.0, 279.0, 4.0, 6.0, 0.15, 0.0044, paint_white)
    root.box((30.22, cor_ym, 0.0034), (0.15, cor_len - 2.0, 0.0020), paint_white)

    for i in range(n_seg):
        ym = y0_cor + (i + 0.5) * dy_seg
        root.box((33.50, ym, 0.075), (6.00, dy_seg, 0.150), walk_tiles[(i + 1) % 3])
    for k in range(211):
        ky = -141.0 + k * 2.0
        root.box((30.62, ky, 0.076), (0.24, 1.96, 0.152), kerb_a if k % 2 == 0 else kerb_b)


build = build_road
