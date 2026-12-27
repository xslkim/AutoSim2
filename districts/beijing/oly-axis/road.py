"""National Stadium North Rd, Olympic Central Axis Promenade & Ice-Crack Plaza for BJ03 B05 oly-axis.

Unified local metric ENU frame: `origin = (-5950.0, 9560.0, 0.0)`, `rotation_deg = 0.0`
(+X = East, +Y = North, +Z = Up).
  - Roadway datum (National Stadium North Rd): Z = 0.00 m
  - Olympic Promenade & Bird's Nest Forecourt Plaza datum: Z = +0.15 m
HARD TILE [-6, 9] BOUNDS: world [-6000, 9000, -5000, 10000] -> local x in [-50, +950],
y in [-560, +440]. Every vertex here stays strictly inside `x in [-48.2, +365.0]` and
`y in [-556.0, +115.0]`.
"""

from __future__ import annotations

import math
from random import Random

import shapely
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.geometry import box as shapely_box


def _dashed_x(
    root,
    x_start: float,
    x_end: float,
    y: float,
    dash: float,
    gap: float,
    width: float,
    z: float,
    mat: int,
) -> None:
    """East-West dashed white lane divider along constant y."""
    period = dash + gap
    x = x_start
    while x < x_end - 0.3:
        xa = x
        xb = min(x + dash, x_end)
        root.box((0.5 * (xa + xb), y, z - 0.001), (xb - xa, width, 0.002), mat)
        x += period


def _pavement_arrow_ew(root, xc: float, yc: float, z: float, mat: int, dir_sign: float = 1.0) -> None:
    """Eastbound (+1) or Westbound (-1) straight-ahead pavement arrow."""
    x_tail = xc - dir_sign * 2.40
    x_neck = xc + dir_sign * 0.70
    x_tip = xc + dir_sign * 2.45
    xa, xb = min(x_tail, x_neck), max(x_tail, x_neck)
    root.quad((xa, yc - 0.09, z), (xb, yc - 0.09, z), (xb, yc + 0.09, z), (xa, yc + 0.09, z), mat)
    if dir_sign > 0:
        root.poly3d(((x_neck - 0.08, yc - 0.34, z), (x_tip, yc, z), (x_neck - 0.08, yc + 0.34, z)), mat)
    else:
        root.poly3d(((x_neck + 0.08, yc + 0.34, z), (x_tip, yc, z), (x_neck + 0.08, yc - 0.34, z)), mat)


def _painted_band(root, x0: float, y0: float, x1: float, y1: float, width: float, z: float, mat: int) -> None:
    """Flat stone/paint inlaid ribbon quad at elevation z."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return
    nx, ny = -dy / length * (width * 0.5), dx / length * (width * 0.5)
    root.quad(
        (x0 - nx, y0 - ny, z),
        (x1 - nx, y1 - ny, z),
        (x1 + nx, y1 + ny, z),
        (x0 + nx, y0 + ny, z),
        mat,
    )


def _traffic_cone(root, x: float, y: float, z_base: float, orange_mat: int, white_mat: int, dark_mat: int) -> None:
    """0.72 m orange-and-white reflective rubber traffic cone."""
    root.box((x, y, z_base + 0.018), (0.38, 0.38, 0.036), dark_mat)
    bands = (
        (0.036, 0.22, 0.145, 0.112, orange_mat),
        (0.22, 0.35, 0.112, 0.090, white_mat),
        (0.35, 0.47, 0.090, 0.070, orange_mat),
        (0.47, 0.59, 0.070, 0.050, white_mat),
        (0.59, 0.72, 0.050, 0.032, orange_mat),
    )
    for za, zb, r1, r2, bm in bands:
        root.cylinder((x, y, z_base + za), (x, y, z_base + zb), r1, bm, 12, r2=r2)


def _u_arch_median_guardrail(
    root,
    x0: float,
    x1: float,
    y_c: float,
    z_base: float,
    white_mat: int,
    foot_mat: int,
) -> None:
    """Beijing white U-arch central median steel guardrail."""
    bay = 2.65
    n_bays = max(1, int(round((x1 - x0) / bay)))
    step = (x1 - x0) / n_bays
    for i in range(n_bays + 1):
        px = x0 + i * step
        root.box((px, y_c, z_base + 0.025), (0.16, 0.26, 0.05), foot_mat)
        root.box((px, y_c, z_base + 0.48), (0.075, 0.075, 0.90), white_mat)
        root.box((px, y_c, z_base + 0.95), (0.095, 0.095, 0.045), white_mat)
        if i == n_bays:
            break
        xm = px + 0.5 * step
        root.box((xm, y_c, z_base + 0.87), (step, 0.055, 0.052), white_mat)
        root.box((xm, y_c, z_base + 0.16), (step, 0.050, 0.046), white_mat)
        # U-arch vertical pickets & upper arch bridge bars
        n_u = 6
        u_pitch = (step - 0.18) / n_u
        for k in range(n_u):
            ux_a = px + 0.12 + k * u_pitch
            ux_b = ux_a + u_pitch * 0.68
            ux_m = 0.5 * (ux_a + ux_b)
            root.box((ux_a, y_c, z_base + 0.49), (0.026, 0.032, 0.62), white_mat)
            root.box((ux_b, y_c, z_base + 0.49), (0.026, 0.032, 0.62), white_mat)
            root.box((ux_m, y_c, z_base + 0.80), (u_pitch * 0.72, 0.032, 0.030), white_mat)


def _olympic_branch_lamp(scope, mats: dict[str, int]) -> None:
    """Signature 17.6 m sculptured silver multi-stem tree-branch Olympic Promenade lamp.

    Authored relative to plaza datum Z = +0.15 m (`scope` grounded at `(x, y, 0.15)`),
    with bold bundled silver tubular stems and wide flared trapezoidal wing petals.
    """
    scope.cylinder((0.0, 0.0, 0.00), (0.0, 0.0, 0.16), 0.56, mats["pedestal_stone"], 8, smooth=False)
    scope.cylinder((0.0, 0.0, 0.16), (0.0, 0.0, 0.78), 0.48, mats["pedestal_stone"], 8, r2=0.40, smooth=False)
    scope.cylinder((0.0, 0.0, 0.78), (0.0, 0.0, 0.90), 0.42, mats["metal_dark"], 8, smooth=False)

    for z_col in (2.8, 5.8, 8.8):
        scope.cylinder((0.0, 0.0, z_col), (0.0, 0.0, z_col + 0.18), 0.34, mats["metal_dark"], 12)

    # 4 bundled silver shafts rising to staggered heights (world Z = 13.2, 14.8, 16.3, 17.6 m)
    branches = (
        (math.radians(38.0), 9.6, 13.05, 2.35),
        (math.radians(128.0), 10.6, 14.65, 2.60),
        (math.radians(218.0), 11.6, 16.15, 2.85),
        (math.radians(308.0), 12.4, 17.45, 3.05),
    )
    for az, z_peel, z_tip, reach in branches:
        ca, sa = math.cos(az), math.sin(az)
        bx, by = 0.165 * ca, 0.165 * sa
        scope.cylinder((bx, by, 0.88), (bx, by, z_peel), 0.125, mats["branch_silver"], 10, r2=0.112)
        dz = z_tip - z_peel
        p0 = (bx, by, z_peel)
        p1 = (bx + 0.30 * reach * ca, by + 0.30 * reach * sa, z_peel + 0.44 * dz)
        p2 = (bx + 0.68 * reach * ca, by + 0.68 * reach * sa, z_peel + 0.80 * dz)
        p3 = (bx + reach * ca, by + reach * sa, z_tip)
        scope.cylinder(p0, p1, 0.112, mats["branch_silver"], 9, r2=0.098)
        scope.cylinder(p1, p2, 0.098, mats["branch_silver"], 9, r2=0.086)
        scope.cylinder(p2, p3, 0.086, mats["branch_silver"], 8, r2=0.076)

        # Bold flared trapezoidal Olympic floodlight wing petal (2.65 m x 1.35 m) silhouetted against sky
        petal = scope.child((bx + (reach + 0.78) * ca, by + (reach + 0.78) * sa, z_tip + 0.10), az)
        v_pet = [
            (-1.05, -0.34, -0.14), (1.35, -0.68, 0.12), (1.35, 0.68, 0.12), (-1.05, 0.34, -0.14),
            (-0.95, -0.26, 0.10), (1.25, -0.56, 0.34), (1.25, 0.56, 0.34), (-0.95, 0.26, 0.10),
        ]
        petal.mesh(
            v_pet,
            [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)],
            mats["metal_dark"],
        )
        petal.box((0.18, 0.0, 0.26), (2.25, 0.96, 0.10), mats["branch_silver"])
        petal.box((0.16, 0.0, -0.02), (1.85, 0.78, 0.03), mats["petal_lens"])


def _ice_crack_voronoi_band(
    root,
    waypoints: tuple[tuple[float, float], ...],
    width: float,
    clip_region: Polygon,
    z_mortar: float,
    z_top: float,
    mortar_mat: int,
    stone_mats: tuple[int, ...],
    border_mat: int,
    rng: Random,
    near_y_cutoff: float = -385.0,
    near_step: float = 1.04,
    far_step: float = 1.68,
) -> None:
    """Build a genuine 3D Voronoi irregular-polygon ice-crack granite paving band."""
    line = LineString(waypoints)
    outer_band = line.buffer(width * 0.5, cap_style="flat", join_style="mitre").intersection(clip_region)
    inner_band = line.buffer(width * 0.5 - 0.34, cap_style="flat", join_style="mitre").intersection(clip_region)
    if outer_band.is_empty or inner_band.is_empty:
        return

    # Dressed granite border kerbs along outer edges + dark mortar bed across inner mosaic
    border_strip = shapely.set_precision(outer_band.difference(inner_band), grid_size=0.02)
    inner_clean = shapely.set_precision(inner_band, grid_size=0.02)
    root.paint_shapely(border_strip, z_top - 0.001, border_mat, skirt_z=z_mortar - 0.001, skirt_mat=mortar_mat)
    root.paint_shapely(inner_clean, z_mortar, mortar_mat)

    # Generate jittered 2D seed points inside expanded envelope of inner_band
    seed_env = inner_band.buffer(1.8)
    minx, miny, maxx, maxy = seed_env.bounds
    seeds: list[tuple[float, float]] = []
    y = miny
    row = 0
    while y <= maxy:
        step = near_step if y <= near_y_cutoff else far_step
        x = minx + (0.5 * step if row % 2 else 0.0)
        while x <= maxx:
            jx = x + rng.uniform(-0.34, 0.34) * step
            jy = y + rng.uniform(-0.34, 0.34) * step
            if seed_env.contains(Point(jx, jy)):
                seeds.append((jx, jy))
            x += step
        y += step * 0.88
        row += 1

    if len(seeds) < 4:
        return

    vor = shapely.voronoi_polygons(MultiPoint(seeds), extend_to=seed_env.buffer(2.5))
    for idx, cell in enumerate(shapely.get_parts(vor)):
        clipped = cell.intersection(inner_band)
        if clipped.is_empty or clipped.area < 0.08:
            continue
        # Inset by 0.022 m over mortar bed to form crisp 4.4 cm ice-crack mortar joints
        slab = clipped.buffer(-0.022, join_style="mitre").simplify(0.025, preserve_topology=True)
        slab = shapely.set_precision(slab, grid_size=0.025)
        if slab.is_empty or slab.area < 0.05:
            continue
        smat = stone_mats[(idx * 7 + int(abs(slab.centroid.x * 3.1 + slab.centroid.y * 1.7))) % len(stone_mats)]
        root.paint_shapely(slab, z_top, smat, skirt_z=z_mortar, skirt_mat=mortar_mat)


def build_road(ir, root) -> None:
    """Build National Stadium North Rd, Olympic Central Axis Promenade, and Ice-Crack Forecourt."""
    rng = Random(20260701)

    # --- Materials ---
    sub_base = ir.mat("OA_R_SubBase", "#575651", kind="concrete", rough=0.90)

    # Central Axis Granite-Slab Intersection stones & dark mortar bed
    inter_mortar = ir.mat("OA_R_InterMortar", "#33363a", kind="stone", rough=0.88)
    inter_slabs = (
        ir.mat("OA_R_InterGranite0", "#595c60", kind="stone", rough=0.75),
        ir.mat("OA_R_InterGranite1", "#63676b", kind="stone", rough=0.74),
        ir.mat("OA_R_InterGranite2", "#515458", kind="stone", rough=0.77),
    )
    slab_wear = ir.mat("OA_R_SlabWear", "#494c50", kind="stone", rough=0.68)

    asphalt_main = ir.mat("OA_R_AsphaltMain", "#43474d", kind="asphalt", rough=0.82)
    asphalt_dark = ir.mat("OA_R_AsphaltDark", "#393d43", kind="asphalt", rough=0.85)
    asphalt_polish = ir.mat("OA_R_AsphaltPolish", "#3c4046", kind="asphalt", rough=0.69)

    paint_white = ir.mat("OA_R_PaintWhite", "#e2dfd5", kind="paint", rough=0.45)
    paint_yellow = ir.mat("OA_R_PaintYellow", "#dca034", kind="paint", rough=0.44)
    cone_orange = ir.mat("OA_R_ConeOrange", "#e85a1c", kind="paint", rough=0.36)

    kerb_a = ir.mat("OA_R_GraniteKerbA", "#959590", kind="stone", rough=0.68)
    kerb_b = ir.mat("OA_R_GraniteKerbB", "#858580", kind="stone", rough=0.72)

    # Northern Promenade pale-warm grey granite & Southern Bird's Nest dark cobble plaza
    prom_light = (
        ir.mat("OA_R_PromStone0", "#9fa19d", kind="stone", rough=0.73),
        ir.mat("OA_R_PromStone1", "#939591", kind="stone", rough=0.75),
        ir.mat("OA_R_PromStone2", "#a7a9a4", kind="stone", rough=0.72),
    )
    prom_grid = ir.mat("OA_R_PromGrid", "#b3b5b0", kind="stone", rough=0.68)

    south_cobble = (
        ir.mat("OA_R_SouthCobble0", "#626568", kind="stone", rough=0.78),
        ir.mat("OA_R_SouthCobble1", "#585b5e", kind="stone", rough=0.80),
    )
    south_joint = ir.mat("OA_R_SouthJoint", "#abaead", kind="stone", rough=0.70)

    # Signature 2 Ice-Crack Irregular Granite Mosaic palette
    ice_mortar = ir.mat("OA_R_IceMortar", "#3d4043", kind="stone", rough=0.88)
    ice_stones = (
        ir.mat("OA_R_IceStone0", "#8a8c88", kind="stone", rough=0.72),
        ir.mat("OA_R_IceStone1", "#969893", kind="stone", rough=0.72),
        ir.mat("OA_R_IceStone2", "#7e807c", kind="stone", rough=0.73),
        ir.mat("OA_R_IceStone3", "#a1a39d", kind="stone", rough=0.71),
    )
    ice_border = ir.mat("OA_R_IceBorder", "#abada8", kind="stone", rough=0.70)

    barrier_brown = ir.mat("OA_R_PlanterBrown", "#473930", kind="stone", rough=0.74)
    parapet_charcoal = ir.mat("OA_R_ParapetDark", "#43464a", kind="stone", rough=0.72)
    pedestal_stone = ir.mat("OA_R_PedestalDark", "#4b4e52", kind="stone", rough=0.68)

    branch_silver = ir.mat("OA_R_BranchSilver", "#b6bec5", kind="metal", rough=0.34, metal=0.68)
    metal_dark = ir.mat("OA_R_MetalDark", "#2b3037", kind="metal", rough=0.42, metal=0.58)
    pole_white = ir.mat("OA_R_PoleWhite", "#eeede8", kind="paint", rough=0.28, metal=0.24)
    petal_lens = ir.mat("OA_R_PetalLens", "#f3efe3", kind="glass", rough=0.14, emit=0.24)

    sign_blue = ir.mat("OA_R_SignBlue", "#1d5296", kind="paint", rough=0.34, metal=0.10)
    sign_white = ir.mat("OA_R_SignWhite", "#f0eee8", kind="paint", rough=0.30, metal=0.06)
    sig_red = ir.mat("OA_R_SigRed", "#de2b22", kind="paint", rough=0.22, emit=0.80)
    sig_amber = ir.mat("OA_R_SigAmber", "#d8921e", kind="paint", rough=0.26, emit=0.25)
    sig_green = ir.mat("OA_R_SigGreen", "#2ca65a", kind="paint", rough=0.22, emit=0.65)
    cast_iron = ir.mat("OA_R_CastIron", "#35383c", kind="metal", rough=0.56, metal=0.66)

    lamp_mats = {
        "pedestal_stone": pedestal_stone,
        "branch_silver": branch_silver,
        "metal_dark": metal_dark,
        "petal_lens": petal_lens,
    }

    # =========================================================================
    # 0. CONTINUOUS GROUND SUB-BASE (x in [-48.2, +365.0], y in [-556.0, +115.0], top Z = -0.03 m)
    # =========================================================================
    gx_cuts = (-48.2, 55.0, 160.0, 265.0, 365.0)
    gy_cuts = (-556.0, -415.0, -270.0, -135.0, 0.0, 115.0)
    for xa, xb in zip(gx_cuts[:-1], gx_cuts[1:]):
        for ya, yb in zip(gy_cuts[:-1], gy_cuts[1:]):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), -0.15), (xb - xa, yb - ya, 0.24), sub_base)

    # =========================================================================
    # 1. NATIONAL STADIUM NORTH RD (x in [-48.2, +360.0], y in [-16.0, +25.0])
    # =========================================================================
    # 1a. Central Axis Granite-Slab Intersection (x in [-48.2, +44.0], y in [-16.0, +20.0], Z = 0.00 m)
    root.box((-2.10, 2.00, -0.019), (92.20, 36.00, 0.030), inter_mortar)
    slab_dx, slab_dy = 1.42, 0.76
    n_rows_inter = int(round(36.0 / slab_dy))
    for r_i in range(n_rows_inter):
        yc = -16.0 + (r_i + 0.5) * (36.0 / n_rows_inter)
        stag = 0.5 * slab_dx if (r_i % 2 == 1) else 0.0
        x_cur = -48.15 + stag
        if stag > 0.05:
            # Left edge half-slab keeping x strictly >= -48.18
            hw_e = 0.5 * stag - 0.016
            if hw_e > 0.08:
                root.box((-48.15 + 0.5 * stag, yc, -0.002), (2.0 * hw_e, slab_dy - 0.012, 0.004), inter_slabs[r_i % 3])
        col_i = 0
        while x_cur + 0.08 < 44.0:
            xb = min(44.0, x_cur + slab_dx)
            w_s = xb - x_cur - 0.014
            if w_s > 0.12:
                xm = 0.5 * (x_cur + xb)
                s_mat = inter_slabs[(r_i * 5 + col_i * 3 + rng.randrange(3)) % 3]
                root.box((xm, yc, -0.002), (w_s, slab_dy - 0.012, 0.004), s_mat)
            x_cur += slab_dx
            col_i += 1

    # Subtle E-W tire wear tracks across granite intersection & recessed cast-iron chamber covers
    from beijing_assets.road import worn_tracks, crack_seals
    worn_tracks(root,-45.,43.,(-4.2,-.6,5.8,9.2),slab_wear,seed=543)
    crack_seals(root.child((0.,0.,.0017)),((53.,-8.,59.,1.),(62.,14.,64.,9.),
                         (66.,-7.,86.,-6.8)),asphalt_dark,seed=762)
    for m_x, m_y in ((14.0, -3.05), (15.35, -3.35)):
        root.box((m_x, m_y, 0.0015), (1.06, 0.86, 0.003), kerb_b)
        root.box((m_x, m_y, 0.0035), (0.92, 0.72, 0.003), cast_iron)
        root.box((m_x, m_y, 0.0052), (0.86, 0.03, 0.002), inter_mortar)

    # 1b. East Asphalt Dual Carriageway (x in [+44.0, +360.0], y in [-16.0, +20.0], Z = 0.00 m)
    n_e_seg = 10
    e_dx = (360.0 - 44.0) / n_e_seg
    for i in range(n_e_seg):
        xm = 44.0 + (i + 0.5) * e_dx
        root.box((xm, 2.00, -0.03), (e_dx, 36.00, 0.06), asphalt_main)
        if i % 2 == 0:
            root.box((xm, -1.8, 0.0008), (e_dx * 0.65, 3.2, 0.0016), asphalt_dark)
            root.box((xm + 3.0, 9.2, 0.0008), (e_dx * 0.58, 3.2, 0.0016), asphalt_polish)

    # Double yellow centerline (y = +4.0), lane dashes, stop line & straight pavement arrows
    root.box((202.0, 3.88, 0.0034), (314.0, 0.13, 0.0020), paint_yellow)
    root.box((202.0, 4.12, 0.0034), (314.0, 0.13, 0.0020), paint_yellow)
    for y_d in (-4.3, -0.1, 8.1, 12.3):
        _dashed_x(root, 46.5, 357.0, y_d, 4.0, 6.0, 0.15, 0.0044, paint_white)
    for y_ed in (-8.35, -12.35, 16.35):
        root.box((202.0, y_ed, 0.0034), (315.0, 0.16, 0.0020), paint_white)
    root.box((44.6, 10.2, 0.0034), (0.38, 11.8, 0.0020), paint_white)

    for ax in (58.0, 95.0):
        _pavement_arrow_ew(root, ax, -2.2, 0.0052, paint_white, dir_sign=1.0)
        _pavement_arrow_ew(root, ax, -6.3, 0.0052, paint_white, dir_sign=1.0)
        _pavement_arrow_ew(root, ax + 4.0, 10.2, 0.0052, paint_white, dir_sign=-1.0)

    # White U-arch central median steel guardrail (y = +4.0, x in [+48.5, +345.0])
    _u_arch_median_guardrail(root, 48.5, 345.0, 4.00, 0.00, pole_white, metal_dark)
    # Preceding orange-white reflective post & blue circular Keep-Right arrow sign at x = +47.5
    root.cylinder((47.5, 4.00, 0.00), (47.5, 4.00, 0.96), 0.095, cone_orange, 12)
    root.cylinder((47.5, 4.00, 0.30), (47.5, 4.00, 0.48), 0.098, sign_white, 12)
    root.cylinder((47.5, 4.00, 0.64), (47.5, 4.00, 0.80), 0.098, sign_white, 12)
    root.cylinder((47.62, 4.00, 0.95), (47.62, 4.00, 1.48), 0.042, metal_dark, 10)
    root.cylinder((47.54, 4.00, 1.42), (47.58, 4.00, 1.42), 0.35, sign_white, 18)
    root.cylinder((47.51, 4.00, 1.42), (47.55, 4.00, 1.42), 0.31, sign_blue, 18)
    # Diagonal down-right (-Y, -Z) Keep-Right white arrow on West-facing blue disc
    root.quad((47.50, 4.14, 1.56), (47.50, 4.08, 1.61), (47.50, 3.87, 1.38), (47.50, 3.93, 1.33), sign_white)
    root.poly3d(((47.50, 3.81, 1.25), (47.50, 3.83, 1.45), (47.50, 4.01, 1.29)), sign_white)

    # Raised granite planter kerbs cradling scene.py trimmed evergreen hedges + North Sidewalk (Z = +0.15 m)
    def _planter_kerb_box(x0: float, x1: float, y0: float, y1: float) -> None:
        xm, ym = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        lx, ly = x1 - x0, y1 - y0
        root.box((xm, ym, 0.09), (lx - 0.30, ly - 0.30, 0.18), sub_base)
        root.box((xm, y0 + 0.11, 0.105), (lx, 0.22, 0.21), kerb_a)
        root.box((xm, y1 - 0.11, 0.105), (lx, 0.22, 0.21), kerb_a)
        root.box((x0 + 0.11, ym, 0.105), (0.22, ly, 0.21), kerb_b)
        root.box((x1 - 0.11, ym, 0.105), (0.22, ly, 0.21), kerb_b)

    # West median kerb (x in [-47.8, -6.5], y in [+11.3, +14.3] -> cradles scene.py hedge @ y=+12.8)
    _planter_kerb_box(-47.8, -6.5, 11.3, 14.3)
    # SW foreground corner kerb (x in [+19.0, +36.5], y in [-12.85, -10.15] -> cradles hedge @ y=-11.5)
    _planter_kerb_box(19.0, 36.5, -12.85, -10.15)
    # East avenue North & South green median planter kerbs (y in [16.7, 19.7] & y in [-11.8, -9.1])
    _planter_kerb_box(45.2, 356.0, 16.7, 19.7)
    _planter_kerb_box(45.5, 356.0, -11.8, -9.1)

    # North sidewalk (x in [-48.2, +360.0], y in [+19.7, +25.2], top Z = +0.15 m)
    root.box((155.9, 22.45, 0.075), (408.2, 5.50, 0.150), prom_light[0])
    for kx_i in range(204):
        kx = -47.2 + kx_i * 2.0
        root.box((kx, 19.82, 0.076), (1.96, 0.24, 0.152), kerb_a if kx_i % 2 == 0 else kerb_b)

    # 1c. Foreground Pedestrian Signals, L-Frame Signal Gantry, 5 Traffic Cones & 21 m Road Masts
    # Foreground dark-charcoal pedestrian signal posts: (-5.8, +10.2) & (+17.2, -8.2)
    for px_s, py_s, zb_s, face_yaw in ((-5.8, 10.2, 0.00, -0.35), (17.2, -8.2, 0.00, 2.35)):
        sc_sig = root.child((px_s, py_s, zb_s), face_yaw)
        sc_sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.14), 0.19, metal_dark, 8, smooth=False)
        sc_sig.cylinder((0.0, 0.0, 0.14), (0.0, 0.0, 3.52), 0.095, metal_dark, 8, smooth=False)
        # Dual pedestrian LED box at Z = 2.58..3.32 m with glowing red standing-man aspect
        sc_sig.box((0.0, -0.14, 2.95), (0.34, 0.26, 0.74), metal_dark)
        sc_sig.box((0.0, -0.28, 3.13), (0.24, 0.02, 0.24), sig_red)
        sc_sig.box((0.0, -0.28, 2.77), (0.24, 0.02, 0.24), inter_mortar)
        sc_sig.box((0.0, -0.30, 3.27), (0.28, 0.14, 0.025), metal_dark)
        sc_sig.box((0.0, -0.30, 2.91), (0.28, 0.14, 0.025), metal_dark)

    # Black steel L-frame overhead traffic signal cantilever gantry at (x = +43.5, y = -9.2) -> y = +2.5 @ Z = 6.3 m
    gx_l, gy_l = 43.5, -9.2
    root.cylinder((gx_l, gy_l, 0.00), (gx_l, gy_l, 0.20), 0.34, metal_dark, 8, smooth=False)
    root.cylinder((gx_l, gy_l, 0.20), (gx_l, gy_l, 6.72), 0.21, metal_dark, 8, r2=0.17, smooth=False)
    root.cylinder((gx_l, gy_l, 6.30), (gx_l, 2.55, 6.30), 0.125, metal_dark, 8, smooth=False)
    root.beam((gx_l, gy_l + 0.15, 5.55), (gx_l, -6.2, 6.30), 0.08, 0.08, metal_dark)
    # Horizontal 3-aspect signal head + blue road-name sign ("国家体育场北路") facing West (-X)
    root.box((gx_l - 0.18, -1.6, 6.30), (0.28, 1.32, 0.42), metal_dark)
    for dy_l, l_mat in ((-0.40, sig_red), (0.0, sig_amber), (0.40, sig_green)):
        root.cylinder((gx_l - 0.33, -1.6 + dy_l, 6.30), (gx_l - 0.30, -1.6 + dy_l, 6.30), 0.13, l_mat, 14)
    root.box((gx_l - 0.16, -5.0, 6.30), (0.05, 2.90, 0.78), sign_blue)
    root.box((gx_l - 0.19, -5.0, 6.65), (0.02, 2.78, 0.04), sign_white)
    root.box((gx_l - 0.19, -5.0, 5.95), (0.02, 2.78, 0.04), sign_white)
    root.text_3d("国家体育场北路", (gx_l - 0.184, -5.0, 6.30), 0.28, sign_white, local_yaw=-0.5 * math.pi, max_width=2.55, depth=0.02)

    # Row of 5 orange-and-white reflective traffic cones along roadway edge (x = +8.0..+41.0, Z = 0..0.72 m)
    # Placed at y = -9.65 (just north of the y in [-12.6, -10.4] corner hedge so all 5 stand in full open view!)
    for cx_cone in (8.0, 16.5, 25.0, 33.5, 41.0):
        _traffic_cone(root, cx_cone, -9.65, 0.00, cone_orange, sign_white, metal_dark)

    # Tall white tapered steel road high-mast lamps (Z = 21.0 m with 4-luminaire crown ring) at y = +18.4
    for hx in (-4.0, 52.0, 110.0, 170.0):
        root.cylinder((hx, 18.4, 0.0), (hx, 18.4, 1.10), 0.30, metal_dark, 10, r2=0.25)
        root.cylinder((hx, 18.4, 1.10), (hx, 18.4, 21.00), 0.24, pole_white, 12, r2=0.105)
        # Circular 4-luminaire crown ring at Z = 20.68 m
        n_cr = 12
        for k_c in range(n_cr):
            a0 = 2.0 * math.pi * k_c / n_cr
            a1 = 2.0 * math.pi * (k_c + 1) / n_cr
            root.beam(
                (hx + 1.12 * math.cos(a0), 18.4 + 1.12 * math.sin(a0), 20.68),
                (hx + 1.12 * math.cos(a1), 18.4 + 1.12 * math.sin(a1), 20.68),
                0.06,
                0.06,
                pole_white,
            )
        for k_l in range(4):
            al = (k_l + 0.5) * 0.5 * math.pi
            lx_c, ly_c = hx + 1.18 * math.cos(al), 18.4 + 1.18 * math.sin(al)
            root.beam((hx, 18.4, 20.68), (lx_c, ly_c, 20.68), 0.05, 0.05, pole_white)
            root.box((lx_c, ly_c, 20.66), (0.46, 0.34, 0.16), metal_dark)
            root.box((lx_c, ly_c, 20.57), (0.36, 0.26, 0.025), petal_lens)

    # =========================================================================
    # 2. OLYMPIC CENTRAL AXIS PROMENADE & DIAGONAL ICE-CRACK GRANITE PLAZA (Z = +0.15 m)
    # =========================================================================
    # 2a. Northern Promenade (y in [-270.0, -16.0], x in [-48.2, +345.0], Z = -0.20..+0.150 m)
    np_x_edges = (-48.2, 48.0, 146.0, 245.0, 345.0)
    np_y_edges = (-270.0, -206.0, -142.0, -78.0, -16.0)
    for ix, (xa, xb) in enumerate(zip(np_x_edges[:-1], np_x_edges[1:])):
        for iy, (ya, yb) in enumerate(zip(np_y_edges[:-1], np_y_edges[1:])):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), -0.025), (xb - xa, yb - ya, 0.350), prom_light[(ix + iy) % 3])

    # Crisp 6 m ceremonial expansion grid bands across Northern Promenade axis (x in [-30, +150], y in [-258, -16])
    for gx_b in range(-24, 150, 6):
        root.box((float(gx_b), -137.0, 0.1508), (0.28, 242.0, 0.0016), prom_grid)
    for gy_b in range(-256, -16, 6):
        root.box((60.0, float(gy_b), 0.1508), (180.0, 0.28, 0.0016), prom_grid)

    # South roadside granite curb (y = -16.0), stone bollards (x in [-4.0, +34.0]), & brown planter barrier wall
    for kx_i in range(196):
        kx = -47.2 + kx_i * 2.0
        root.box((kx, -16.12, 0.076), (1.96, 0.24, 0.152), kerb_a if kx_i % 2 == 0 else kerb_b)
    bx_bol = -4.0
    while bx_bol <= 34.2:
        root.cylinder((bx_bol, -16.35, 0.15), (bx_bol, -16.35, 0.76), 0.14, kerb_b, 12)
        root.cylinder((bx_bol, -16.35, 0.76), (bx_bol, -16.35, 0.81), 0.11, kerb_a, 12, r2=0.07)
        bx_bol += 2.9

    # Low dark-brown rectangular planter/crowd barrier wall along y = -18.5, x in [+38.0, +72.0] (Z = +0.15..+1.05 m)
    root.box((55.0, -18.5, 0.58), (34.0, 1.35, 0.86), barrier_brown)
    root.box((55.0, -18.5, 1.03), (34.3, 1.50, 0.06), kerb_a)
    for nb_x in (43.5, 55.0, 66.5):
        root.box((nb_x, -17.78, 1.34), (1.45, 0.08, 0.62), sign_blue)
        root.box((nb_x, -17.73, 1.34), (1.30, 0.02, 0.48), sign_white)

    # Retain the low winter planters, separating access and planting runs.
    for i in range(22):
        x = 38.2+1.53*i
        root.box((x,-17.816,.61),(.053,.044,.79),pedestal_stone)
        for z in (.25,.95):
            root.box((x,-17.775,z),(.027,.019,.028),branch_silver)
    for x in (43.5,55.,66.5):
        root.box((x,-17.845,1.25),(.08,.09,.59),metal_dark)

    # 2b. Southern Bird's Nest Forecourt (y in [-556.0, -270.0], x in [-48.2, +320.0], top Z = +0.150 m)
    sp_x_edges = (-48.2, 44.0, 136.0, 228.0, 320.0)
    sp_y_edges = (-556.0, -484.5, -413.0, -341.5, -270.0)
    for ix, (xa, xb) in enumerate(zip(sp_x_edges[:-1], sp_x_edges[1:])):
        for iy, (ya, yb) in enumerate(zip(sp_y_edges[:-1], sp_y_edges[1:])):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), -0.025), (xb - xa, yb - ya, 0.350), south_cobble[(ix + iy) % 2])

    # Hand-set dark forecourt pavers surrounding the irregular granite inset.
    # Flush tops sit below the expansion ribbons and ice-crack mortar.
    for row in range(141):
        y = -491. + row*.24
        xa,xb = max(-47.,-32.+.74*(y+480.)-14.), -19.+1.23*(y+480.)
        x = xa + (row%2)*.155
        while x+.31 < xb:
            m = rng.choice(south_cobble)
            root.quad((x,y,.15075),(x+.303,y,.15075),(x+.303,y+.231,.15075),
                      (x,y+.231,.15075),m)
            x += .31

    # Crisp light-stone diagonal survey / expansion joint lines across the dark cobble forecourt
    for d_off in range(-90, 165, 22):
        x0_j = max(-47.5, -36.0 + d_off)
        x1_j = min(220.0, 82.0 + d_off)
        if x1_j - x0_j > 20.0:
            _painted_band(root, x0_j, -525.0, x1_j, -310.0, 0.20, 0.1512, south_joint)
    for y_tr_j in range(-510, -310, 24):
        _painted_band(root, -47.0, float(y_tr_j), 190.0, float(y_tr_j + 28.0), 0.18, 0.1512, south_joint)

    # 2c. SIGNATURE 2 — Diagonal Ice-Crack Irregular Polygon Granite Paving Bands (Shapely Voronoi)
    plaza_clip = shapely_box(-47.8, -554.0, 316.0, -272.0)
    # Primary ~8.4 m wide diagonal band sweeping from bottom-left across Offset foreground toward Bird's Nest!
    _ice_crack_voronoi_band(
        root,
        ((-44., -501.), (-32.5, -478.0), (13., -437.0), (110.0, -372.0)),
        width=8.4,
        clip_region=plaza_clip,
        z_mortar=0.152,
        z_top=0.158,
        mortar_mat=ice_mortar,
        stone_mats=ice_stones,
        border_mat=ice_border,
        rng=Random(20260711),
        near_y_cutoff=-385.0,
        near_step=.53,
        far_step=1.65,
    )
    # Secondary transverse ice-crack granite ribbon along Bird's Nest stadium perimeter apron
    _ice_crack_voronoi_band(
        root,
        ((10.0, -408.0), (75.0, -396.0), (165.0, -388.0)),
        width=6.8,
        clip_region=plaza_clip,
        z_mortar=0.152,
        z_top=0.158,
        mortar_mat=ice_mortar,
        stone_mats=ice_stones,
        border_mat=ice_border,
        rng=Random(20260712),
        near_y_cutoff=-300.0,
        near_step=1.72,
        far_step=1.85,
    )

    # 2d. SW Sunken Ramp Parapet Wall (OLY_01_facade far-left: x in [-47.8, -40.5], y in [-456.0, -422.0])
    # Strictly keeps x >= -47.80 > -48.5!
    root.box((-40.75, -439.0, 0.68), (0.50, 34.0, 1.06), parapet_charcoal)
    root.box((-40.75, -439.0, 1.24), (0.58, 34.2, 0.07), ice_border)
    root.box((-47.55, -439.0, 0.68), (0.50, 34.0, 1.06), parapet_charcoal)
    root.box((-47.55, -439.0, 1.24), (0.58, 34.2, 0.07), ice_border)
    root.box((-44.15, -422.25, 0.68), (7.30, 0.50, 1.06), parapet_charcoal)
    root.box((-44.15, -422.25, 1.24), (7.38, 0.58, 0.07), ice_border)
    # Black tubular steel top handrail reaching Z = +1.55 m
    root.box((-40.75, -439.0, 1.52), (0.06, 34.0, 0.05), metal_dark)
    root.box((-44.15, -422.25, 1.52), (7.30, 0.06, 0.05), metal_dark)
    for py_r in range(-455, -421, 3):
        root.box((-40.75, float(py_r), 1.39), (0.05, 0.05, 0.26), metal_dark)

    # =========================================================================
    # 3. SIGNATURE 1 — MULTI-PETAL TREE-BRANCH OLYMPIC PROMENADE HIGH-MAST LAMPS
    # =========================================================================
    # Hero foreground-midground lamp right in front of Linglong Tower + west promenade row
    for px_w, py_w in ((34.5, -23.0), (38.0, -58.0), (41.5, -96.0), (41.5, -134.0), (41.5, -172.0)):
        _olympic_branch_lamp(root.child((px_w, py_w, 0.15), 0.18), lamp_mats)

    # Prominent receding right-side promenade row in front of Bird's Nest in OLY_01_axis!
    for px_e, py_e in ((86.0, -42.0), (100.0, -79.0), (98.0, -110.0), (104.0, -144.0), (108.0, -178.0)):
        _olympic_branch_lamp(root.child((px_e, py_e, 0.15), -0.22), lamp_mats)

    # Outer eastern avenue masts
    for py_o in (-64.0, -104.0, -144.0, -184.0):
        _olympic_branch_lamp(root.child((114.0, py_o, 0.15), 0.05), lamp_mats)


build = build_road
