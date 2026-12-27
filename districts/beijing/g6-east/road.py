"""G6 East Service Rd & Red Star Macalline roadside/forecourt corridor for BJ03 B03 g6-east.

Unified axis-aligned local metric ENU frame: `origin = (-7940.0, 10032.0, 0.0)`,
`rotation_deg = 0.0` (+X = East, +Y = North, +Z = Up, service road datum Z = 0.0 m).
Inside this frame, the G6 East Service Road runs NNW at +24.0 deg CCW from +Y:
  Forward unit vector F = (-sin 24°, cos 24°) = (-0.406737, +0.913545)  [coordinate s]
  Right   unit vector R = ( cos 24°, sin 24°) = (+0.913545, +0.406737)  [coordinate u]
Every single vertex is clipped/clamped strictly inside `x in [-58.5, +195.0]` and
`y in [-30.5, +245.0]` (well within hard tile bounds `[-58.8, +210.0] x [-30.8, +260.0]`).
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon
from shapely.geometry import box as shapely_box

YAW_COR = math.radians(24.0)
C24 = math.cos(YAW_COR)
S24 = math.sin(YAW_COR)

X_MIN, Y_MIN, X_MAX, Y_MAX = -58.45, -30.45, 195.0, 245.0
CLIP_BOX = shapely_box(X_MIN, Y_MIN, X_MAX, Y_MAX)


def _uv_to_xy(u: float, s: float) -> tuple[float, float]:
    """Convert diagonal corridor coordinates (u=Right, s=Forward) to local ENU (x, y)."""
    return (C24 * u - S24 * s, S24 * u + C24 * s)


def _in_clip(u: float, s: float, pad: float = 1.0) -> bool:
    """Return True if corridor point (u, s) has >= pad meters clearance inside CLIP_BOX."""
    x, y = _uv_to_xy(u, s)
    return (X_MIN + pad <= x <= X_MAX - pad) and (Y_MIN + pad <= y <= Y_MAX - pad)


def _cor_poly(u0: float, u1: float, s0: float, s1: float) -> Polygon:
    """Clipped Shapely polygon for corridor rectangle [u0, u1] x [s0, s1]."""
    pts = (_uv_to_xy(u0, s0), _uv_to_xy(u1, s0), _uv_to_xy(u1, s1), _uv_to_xy(u0, s1))
    return Polygon(pts).intersection(CLIP_BOX)


def _z_retaining(s: float) -> float:
    """Smooth G6 retaining-wall top coping height: +2.85 m @ s=-25 -> +4.45 m @ s=+105."""
    t = max(0.0, min(1.0, (s - (-25.0)) / 130.0))
    return 2.85 + t * (4.45 - 2.85)


def _bike_symbol_cor(cor, uc: float, sc: float, z: float, mat: int) -> None:
    """Baked white non-motorized bicycle pavement symbol oriented along +s in cor scope."""
    if not _in_clip(uc, sc, 2.2):
        return
    for sy in (sc - 0.60, sc + 0.60):
        n = 12
        r_out, r_in = 0.37, 0.29
        for i in range(n):
            a0 = 2.0 * math.pi * i / n
            a1 = 2.0 * math.pi * (i + 1) / n
            cor.quad(
                (uc + r_in * math.cos(a0), sy + r_in * math.sin(a0), z),
                (uc + r_out * math.cos(a0), sy + r_out * math.sin(a0), z),
                (uc + r_out * math.cos(a1), sy + r_out * math.sin(a1), z),
                (uc + r_in * math.cos(a1), sy + r_in * math.sin(a1), z),
                mat,
            )
    # Bicycle diamond frame & forward directional arrow
    cor.beam((uc, sc - 0.60, z), (uc + 0.22, sc - 0.06, z), 0.075, 0.002, mat)
    cor.beam((uc, sc - 0.60, z), (uc - 0.32, sc - 0.22, z), 0.075, 0.002, mat)
    cor.beam((uc + 0.22, sc - 0.06, z), (uc - 0.32, sc - 0.22, z), 0.075, 0.002, mat)
    cor.beam((uc - 0.32, sc - 0.22, z), (uc - 0.30, sc + 0.40, z), 0.075, 0.002, mat)
    cor.beam((uc + 0.22, sc - 0.06, z), (uc - 0.30, sc + 0.40, z), 0.075, 0.002, mat)
    cor.beam((uc - 0.38, sc + 0.42, z), (uc, sc + 0.60, z), 0.075, 0.002, mat)
    cor.box((uc, sc + 1.75, z - 0.001), (0.12, 1.05, 0.002), mat)
    cor.poly3d(((uc - 0.26, sc + 2.22, z), (uc + 0.26, sc + 2.22, z), (uc, sc + 2.88, z)), mat)


def _slotted_ped_railing(cor, u_c: float, s0: float, s1: float, z_base: float, rail_mat: int, foot_mat: int) -> None:
    """Low grey metallic slotted pedestrian/bike separator railing (H = 0.92 m)."""
    bay = 2.45
    n_bays = max(1, int(round((s1 - s0) / bay)))
    step = (s1 - s0) / n_bays
    for i in range(n_bays + 1):
        ps = s0 + i * step
        if not _in_clip(u_c, ps, 0.9):
            continue
        cor.box((u_c, ps, z_base + 0.025), (0.20, 0.14, 0.05), foot_mat)
        cor.box((u_c, ps, z_base + 0.47), (0.072, 0.072, 0.88), rail_mat)
        cor.box((u_c, ps, z_base + 0.93), (0.092, 0.092, 0.04), rail_mat)
        if i == n_bays:
            break
        sm = ps + 0.5 * step
        if not _in_clip(u_c, sm, 1.4):
            continue
        cor.box((u_c, sm, z_base + 0.84), (0.052, step, 0.050), rail_mat)
        cor.box((u_c, sm, z_base + 0.16), (0.048, step, 0.045), rail_mat)
        for k in range(1, 11):
            ks = ps + step * (k / 11.0)
            cor.box((u_c, ks, z_base + 0.50), (0.030, 0.024, 0.63), rail_mat)


def _waving_flag(
    cor,
    u_pole: float,
    s_pole: float,
    z_bot: float,
    z_top: float,
    length: float,
    amp: float,
    mat_main: int,
    mat_band: int | None = None,
) -> None:
    """Sculpted double-sided 3D sinusoidal waving flag flying ENE (+u) from flagpole."""
    n_cols = 8
    du = length / n_cols
    z_mid_lo = z_bot + 0.36 * (z_top - z_bot)
    z_mid_hi = z_bot + 0.64 * (z_top - z_bot)

    pts = []
    for i in range(n_cols + 1):
        t = i / n_cols
        uu = u_pole + 0.06 + i * du
        ss = s_pole + amp * math.sin(2.1 * math.pi * t) * (0.25 + 0.75 * t)
        droop = -0.08 * (t ** 1.4)
        pts.append((uu, ss, droop))

    for i in range(n_cols):
        u0, s0, d0 = pts[i]
        u1, s1, d1 = pts[i + 1]
        if mat_band is None:
            for th in (-0.008, 0.008):
                p0 = (u0, s0 + th, z_bot + d0)
                p1 = (u1, s1 + th, z_bot + d1)
                p2 = (u1, s1 + th, z_top + d1)
                p3 = (u0, s0 + th, z_top + d0)
                if th > 0:
                    cor.quad(p0, p1, p2, p3, mat_main)
                else:
                    cor.quad(p3, p2, p1, p0, mat_main)
        else:
            bands = (
                (z_bot, z_mid_lo, mat_main),
                (z_mid_lo, z_mid_hi, mat_band),
                (z_mid_hi, z_top, mat_main),
            )
            for za, zb, bm in bands:
                for th in (-0.008, 0.008):
                    p0 = (u0, s0 + th, za + d0)
                    p1 = (u1, s1 + th, za + d1)
                    p2 = (u1, s1 + th, zb + d1)
                    p3 = (u0, s0 + th, zb + d0)
                    if th > 0:
                        cor.quad(p0, p1, p2, p3, bm)
                    else:
                        cor.quad(p3, p2, p1, p0, bm)


def build_road(ir, root) -> None:
    """Build the G6 East Service Rd, elevated retaining wall, and Macalline forecourt streetscape."""
    rng = Random(20260501)
    wear = Random(20260502)
    cor = root.child((0.0, 0.0, 0.0), YAW_COR)

    # --- Materials ---
    sub_base = ir.mat("G6E_R_SubBase", "#595752", kind="concrete", rough=0.90)
    asphalt_main = ir.mat("G6E_R_AsphaltMain", "#464a50", kind="asphalt", rough=0.81)
    asphalt_dark = ir.mat("G6E_R_AsphaltDark", "#3c4046", kind="asphalt", rough=0.84)
    asphalt_light = ir.mat("G6E_R_AsphaltLight", "#52565d", kind="asphalt", rough=0.85)
    asphalt_polish = ir.mat("G6E_R_AsphaltPolish", "#3e4248", kind="asphalt", rough=0.68)
    asphalt_sanded = ir.mat("G6E_R_AsphaltSanded", "#50545b", kind="asphalt", rough=0.76)
    tar_seam = ir.mat("G6E_R_TarSeam", "#24272b", kind="asphalt", rough=0.62)

    paint_white = ir.mat("G6E_R_WhiteLine", "#c8c6be", kind="plain", rough=0.45)
    paint_yellow = ir.mat("G6E_R_PaintYellow", "#dfa034", kind="paint", rough=0.44)
    warn_black = ir.mat("G6E_R_WarnBlack", "#25282c", kind="paint", rough=0.52)

    wall_conc = ir.mat("G6E_R_RetainWall", "#6c7073", kind="concrete", rough=0.82)
    wall_panel = ir.mat("G6E_R_RetainPanel", "#626669", kind="concrete", rough=0.84)
    wall_stain = ir.mat("G6E_R_RetainStain", "#53575a", kind="concrete", rough=0.88)
    wall_coping = ir.mat("G6E_R_WallCoping", "#8c8f92", kind="concrete", rough=0.74)
    wall_fence = ir.mat("G6E_R_WallFence", "#2b3d35", kind="metal", rough=0.44, metal=0.48)
    glare_green = ir.mat("G6E_R_GlareGreen", "#21563e", kind="paint", rough=0.46, metal=0.08)

    kerb_a = ir.mat("G6E_R_KerbA", "#93918b", kind="stone", rough=0.68)
    kerb_b = ir.mat("G6E_R_KerbB", "#85837d", kind="stone", rough=0.72)
    plaza_tiles = (
        ir.mat("G6E_R_Plaza0", "#a6a39d", kind="stone", rough=0.73),
        ir.mat("G6E_R_Plaza1", "#9c9993", kind="stone", rough=0.76),
        ir.mat("G6E_R_Plaza2", "#afaca5", kind="stone", rough=0.72),
    )
    plinth_granite = ir.mat("G6E_R_PlinthGranite", "#7b7974", kind="stone", rough=0.62)
    tactile_yellow = ir.mat("G6E_R_TactileYellow", "#c59b3a", kind="stone", rough=0.65)

    galv_steel = ir.mat("G6E_R_GalvSteel", "#959ca2", kind="metal", rough=0.40, metal=0.62)
    galv_dark = ir.mat("G6E_R_GalvDark", "#4f565d", kind="metal", rough=0.46, metal=0.56)
    ped_rail_grey = ir.mat("G6E_R_PedRailGrey", "#8b9298", kind="metal", rough=0.38, metal=0.54)

    sign_green = ir.mat("G6E_R_SignGreen", "#1a6342", kind="paint", rough=0.35, metal=0.10)
    sign_white = ir.mat("G6E_R_SignWhite", "#efede7", kind="paint", rough=0.30, metal=0.06)

    booth_blue = ir.mat("G6E_R_BoothBlue", "#2b7ec2", kind="paint", rough=0.32, metal=0.18)
    booth_white = ir.mat("G6E_R_BoothWhite", "#ecebe6", kind="paint", rough=0.30, metal=0.10)
    booth_glass = ir.mat("G6E_R_BoothGlass", "#233642", kind="glass", rough=0.09, metal=0.12)
    boom_red = ir.mat("G6E_R_BoomRed", "#c93028", kind="paint", rough=0.32, metal=0.10)

    shelter_dark = ir.mat("G6E_R_ShelterDark", "#333940", kind="metal", rough=0.38, metal=0.58)
    shelter_glass = ir.mat("G6E_R_ShelterGlass", "#394e59", kind="glass", rough=0.10, metal=0.10)
    lightbox_white = ir.mat("G6E_R_Lightbox", "#f2f0ea", kind="paint", rough=0.26, emit=0.22)
    transit_blue = ir.mat("G6E_R_TransitBlue", "#2464a8", kind="paint", rough=0.34)

    pole_white = ir.mat("G6E_R_FlagpoleWhite", "#f0efe9", kind="paint", rough=0.24, metal=0.28)
    finial_gold = ir.mat("G6E_R_FinialGold", "#d4a843", kind="metal", rough=0.26, metal=0.78)
    flag_red = ir.mat("G6E_R_FlagRed", "#d62828", kind="paint", rough=0.52)
    flag_corp_white = ir.mat("G6E_R_FlagWhite", "#ecebe5", kind="paint", rough=0.52)
    flag_corp_blue = ir.mat("G6E_R_FlagBlue", "#2672b8", kind="paint", rough=0.50)

    util_conc = ir.mat("G6E_R_UtilPole", "#807e78", kind="concrete", rough=0.82)
    cable_black = ir.mat("G6E_R_CableBlack", "#222529", kind="metal", rough=0.55, metal=0.35)
    lamp_lens = ir.mat("G6E_R_LampLens", "#e7eef3", kind="glass", rough=0.16, emit=0.14)
    cast_iron = ir.mat("G6E_R_CastIron", "#36393d", kind="metal", rough=0.56, metal=0.65)

    # =========================================================================
    # 1. CONTINUOUS CLIPPED GROUND SUB-BASE & EAST SERVICE ROAD ASPHALT (Z = 0.0 m)
    # =========================================================================
    gx_cuts = (X_MIN, -10.0, 40.0, 92.0, 144.0, X_MAX)
    gy_cuts = (Y_MIN, 25.0, 80.0, 135.0, 190.0, Y_MAX)
    for xa, xb in zip(gx_cuts[:-1], gx_cuts[1:]):
        for ya, yb in zip(gy_cuts[:-1], gy_cuts[1:]):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), -0.14), (xb - xa, yb - ya, 0.24), sub_base)

    # Clipped diagonal East Service Road asphalt (u in [-10.5, +6.5], s in [-30.0, +225.0], Z = 0.0 m)
    s_road_steps = tuple(range(-30, 230, 20))
    for sa, sb in zip(s_road_steps[:-1], s_road_steps[1:]):
        poly = _cor_poly(-10.5, 6.55, float(sa), float(sb))
        if not poly.is_empty and poly.area > 0.2:
            root.extrude_shapely(poly, -0.08, 0.0, wall_mat=asphalt_main, top_mat=asphalt_main)

    # Tonal asphalt repair overlays & longitudinal cold-joints
    for uc, sc, uw, sl, pmat in (
        (-4.8, 12.0, 3.2, 16.0, asphalt_dark),
        (-1.2, 34.0, 3.4, 19.0, asphalt_light),
        (3.8, 22.0, 4.2, 15.0, asphalt_dark),
        (-8.2, 52.0, 3.3, 21.0, asphalt_light),
        (-4.7, 84.0, 3.3, 22.0, asphalt_dark),
        (-1.2, 118.0, 3.4, 24.0, asphalt_light),
    ):
        if _in_clip(uc, sc, max(uw, sl) * 0.55):
            cor.box((uc, sc, 0.0007), (uw, sl, 0.0014), pmat)

    for u_seam in (-6.5, -3.0, 1.2):
        for s_j in range(-18, 165, 18):
            if _in_clip(u_seam, s_j, 9.5) and rng.random() < 0.76:
                cor.box((u_seam + 0.12, float(s_j), 0.0009), (0.032, 16.2, 0.0014), asphalt_dark)

    from beijing_assets.road import worn_tracks
    worn_tracks(cor.child((0.,0.,.0008),math.pi/2), -19., 107.,
                (7.82,4.78,1.07), asphalt_polish, seed=703)

    # Bitumen tar-sealed cracks in camera foreground (s in [2..48])
    for pu, ps, du, ds, steps in (
        (-2.2, 6.0, 0.02, 0.50, 26),
        (2.4, 8.0, -0.02, 0.46, 24),
        (-5.6, 18.0, 0.025, 0.52, 28),
        (-1.8, 16.0, 0.34, 0.02, 10),
    ):
        for _ in range(steps):
            qu = pu + du + wear.uniform(-0.04, 0.04)
            qs = ps + ds + wear.uniform(-0.045, 0.045)
            if _in_clip(qu, qs, 1.0):
                cor.beam((pu, ps, 0.0022), (qu, qs, 0.0022), wear.uniform(0.015, 0.028), 0.0012, tar_seam)
            pu, ps = qu, qs

    # Lane Markings: left white gutter line, dashed motor lines (u = -6.5, -3.0), double white bike separator (u = +1.2)
    for s_seg in range(-22, 178, 10):
        sm = s_seg + 1.8
        for u_d in (-6.5, -3.0):
            if _in_clip(u_d, sm, 2.5):
                cor.box((u_d, sm, 0.0034), (0.15, 3.6, 0.0020), paint_white)
        if _in_clip(-9.06, s_seg + 5.0, 5.5):
            cor.box((-9.06, s_seg + 5.0, 0.0034), (0.16, 10.0, 0.0020), paint_white)
        # Double white motor/bike separator around u = +1.2 (dashed across driveway throat s in [10..28])
        if 8 <= s_seg <= 24:
            if _in_clip(1.20, s_seg + 2.0, 2.5):
                cor.box((1.20, s_seg + 2.0, 0.0034), (0.18, 2.2, 0.0020), paint_white)
                cor.box((1.20, s_seg + 6.8, 0.0034), (0.18, 2.2, 0.0020), paint_white)
        elif _in_clip(1.20, s_seg + 5.0, 5.5):
            cor.box((1.06, s_seg + 5.0, 0.0034), (0.11, 10.0, 0.0020), paint_white)
            cor.box((1.34, s_seg + 5.0, 0.0034), (0.11, 10.0, 0.0020), paint_white)

    # White bicycle pavement symbols in wide right bike/turn lane (u = +3.8)
    for bs in (12.0, 62.0, 112.0):
        _bike_symbol_cor(cor, 3.80, bs, 0.0052, paint_white)

    # =========================================================================
    # 2. SIGNATURE 1 — LEFT ELEVATED G6 RETAINING WALL (u in [-16.5, -10.5], s in [-25..+105])
    # =========================================================================
    s_wall_steps = tuple(range(-25, 110, 5))
    for idx, (sa, sb) in enumerate(zip(s_wall_steps[:-1], s_wall_steps[1:])):
        za, zb = _z_retaining(float(sa)), _z_retaining(float(sb))
        zm = 0.5 * (za + zb)
        sm = 0.5 * (sa + sb)

        # Clipped upper G6 embankment core & upper asphalt deck behind wall (Z = zm - 0.55 m)
        emb_poly = _cor_poly(-16.5, -10.53, float(sa), float(sb))
        if not emb_poly.is_empty and emb_poly.area > 0.15:
            root.extrude_shapely(emb_poly, -0.04, zm - 0.62, wall_mat=wall_conc, top_mat=wall_conc)
            root.extrude_shapely(emb_poly, zm - 0.62, zm - 0.54, wall_mat=asphalt_dark, top_mat=asphalt_dark)

        # Retaining wall vertical face, recessed relief panel, pilaster rib, toe curb & sloped coping
        if _in_clip(-10.5, sm, 2.8):
            # Continuous sloped retaining wall face quad (u = -10.50)
            cor.quad((-10.50, sa, 0.0), (-10.50, sb, 0.0), (-10.50, sb, zb - 0.22), (-10.50, sa, za - 0.22), wall_conc)
            # Recessed panel inset & vertical expansion pilaster rib every 5.0 m
            cor.quad(
                (-10.47, sa + 0.32, 0.32),
                (-10.47, sb - 0.32, 0.32),
                (-10.47, sb - 0.32, zb - 0.38),
                (-10.47, sa + 0.32, za - 0.38),
                wall_panel,
            )
            cor.box((-10.45, float(sa), 0.5 * (za - 0.20)), (0.14, 0.24, za - 0.20), wall_coping)
            # Concrete crash/splash toe curb (Z = 0..0.26 m)
            cor.box((-10.42, sm, 0.13), (0.28, 4.96, 0.26), kerb_b)
            if idx % 3 == 1:
                cor.box((-10.46, float(sa) + 0.18, 0.55 * za), (0.03, 0.26, 0.72 * za), wall_stain)
                cor.box((-10.06, sm, 0.004), (0.34, 0.68, 0.006), cast_iron)

            # Irregular groups of narrow runoff trails below joints.
            if idx%4 in (0,1):
                for _ in range(rng.randint(3,7)):
                    y=sa+rng.uniform(.49,1.85)
                    z=za-.26
                    w=rng.uniform(.036,.126)
                    bottom=za*rng.uniform(.26,.78)
                    cor.quad((-10.44,y,bottom),(-10.44,y+w*.27,bottom+.09),
                             (-10.44,y+w,z),(-10.44,y-.01,z),wall_stain)
            # Projecting 0.45 m wide sloped concrete coping beam at Z_top
            cor.beam((-10.48, sa, za - 0.11), (-10.48, sb, zb - 0.11), 0.46, 0.22, wall_coping)

            # Continuous dark-green/charcoal steel handrail & anti-glare slats atop coping (Z_top..Z_top+0.65 m)
            cor.beam((-10.46, sa, za + 0.62), (-10.46, sb, zb + 0.62), 0.075, 0.065, wall_fence)
            cor.beam((-10.46, sa, za + 0.16), (-10.46, sb, zb + 0.16), 0.055, 0.048, wall_fence)
            for ps_off in (0.0, 2.5):
                ps_cur = sa + ps_off
                zp_cur = _z_retaining(ps_cur)
                cor.box((-10.46, ps_cur, zp_cur + 0.33), (0.085, 0.085, 0.66), wall_fence)
            for k_slat in range(1, 10):
                if k_slat == 5:
                    continue
                t_s = k_slat / 10.0
                sl_s = sa + 5.0 * t_s
                sl_z = za + (zb - za) * t_s
                cor.box((-10.46, sl_s, sl_z + 0.39), (0.028, 0.12, 0.42), glare_green, local_yaw=0.28)

    # Northern continuation curb/fence beyond s = +105 staying strictly inside x >= -58.4
    for s_ext in range(105, 132, 5):
        if _in_clip(-10.45, s_ext + 2.5, 2.6):
            cor.box((-10.45, s_ext + 2.5, 2.22), (0.32, 5.0, 4.45), wall_conc)
            cor.box((-10.45, s_ext + 2.5, 4.56), (0.45, 5.0, 0.22), wall_coping)

    # Upper-level G6 Green Highway Direction Signboard (#1a6342) at (s = +64.0, u = -11.5)
    z_w64 = _z_retaining(64.0)
    for u_post in (-12.55, -10.85):
        cor.cylinder((u_post, 64.15, z_w64 - 0.55), (u_post, 64.15, z_w64 + 2.95), 0.095, galv_steel, 10)
    cor.box((-11.70, 64.04, z_w64 + 1.85), (2.56, 0.06, 2.10), galv_dark)
    cor.box((-11.70, 63.99, z_w64 + 1.85), (2.52, 0.03, 2.06), sign_green)
    # White sign frame & 3D highway labels facing -s (toward Main & Offset cameras)
    sf_s = 63.968
    cor.box((-11.70, sf_s, z_w64 + 2.80), (2.36, 0.014, 0.048), sign_white)
    cor.box((-11.70, sf_s, z_w64 + 0.90), (2.36, 0.014, 0.048), sign_white)
    cor.box((-12.86, sf_s, z_w64 + 1.85), (0.048, 0.014, 1.92), sign_white)
    cor.box((-10.54, sf_s, z_w64 + 1.85), (0.048, 0.014, 1.92), sign_white)
    cor.text_3d("G6 京藏高速", (-11.70, sf_s + 0.004, z_w64 + 2.34), 0.30, sign_white, local_yaw=0.0, max_width=2.15, depth=0.022)
    cor.text_3d("清河  北沙滩", (-11.70, sf_s + 0.004, z_w64 + 1.52), 0.32, sign_white, local_yaw=0.0, max_width=2.18, depth=0.022)

    # Tall upper highway light poles at s = +28 and s = +74, u = -11.8 (H = 11.2 m above upper deck)
    for s_hl in (28.0, 74.0):
        zb_hl = _z_retaining(s_hl) - 0.54
        cor.cylinder((-11.80, s_hl, zb_hl), (-11.80, s_hl, zb_hl + 10.6), 0.145, galv_steel, 10, r2=0.078)
        for arm_dir in (-1.0, 1.0):
            cor.beam((-11.80, s_hl, zb_hl + 10.3), (-11.80 + arm_dir * 2.35, s_hl, zb_hl + 11.2), 0.07, 0.075, galv_steel)
            cor.box((-11.80 + arm_dir * 2.50, s_hl, zb_hl + 11.22), (0.68, 0.30, 0.10), galv_dark)
            cor.box((-11.80 + arm_dir * 2.52, s_hl, zb_hl + 11.16), (0.50, 0.22, 0.025), lamp_lens)

    # =========================================================================
    # 3. SIGNATURE 2 — CURB, MALL FORECOURT PLAZA, TOLL BOOTH, BUS SHELTER & FLAGPOLES
    # =========================================================================
    # Broad light-grey granite tiled Sidewalk & Mall Forecourt Plaza (u in [+6.5, +27.5], Z = +0.14 m)
    s_plaza_steps = (-26.0, -8.0, 9.4, 28.6, 48.0, 72.0, 98.0, 126.0, 158.0, 195.0)
    for idx, (sa, sb) in enumerate(zip(s_plaza_steps[:-1], s_plaza_steps[1:])):
        # Leave u in [6.5, 8.6] at s in [9.4, 28.6] for the sloped driveway ramp!
        u_start = 8.60 if (sa >= 9.0 and sb <= 29.0) else 6.50
        poly = _cor_poly(u_start, 27.5, sa, sb)
        if not poly.is_empty and poly.area > 0.2:
            tmat = plaza_tiles[idx % 3]
            root.extrude_shapely(poly, -0.02, 0.140, wall_mat=kerb_a, top_mat=tmat)

    # Dropped-curb sloped mall parking entrance/exit ramp (s in [9.4, 28.6], u in [5.5, 8.6], Z: 0.00 -> +0.14 m)
    # The turning vehicle remains on the lower apron in this static frame.
    cor.quad((5.55,9.4,.002),(8.60,9.4,.140),(8.60,28.6,.140),(5.55,28.6,.002),kerb_b)
    cor.poly3d(((5.55, 9.4, 0.002), (8.62, 9.4, 0.140), (6.50, 8.2, 0.140)), kerb_a)
    cor.poly3d(((5.55, 28.6, 0.002), (6.50, 29.8, 0.140), (8.62, 28.6, 0.140)), kerb_a)

    # Roadside granite curb (u = +6.5, Z = 0..+0.142 m) + yellow-black warning curb throats
    for s_k in range(-24, 188, 2):
        sk_m = s_k + 1.0
        if 9.0 < sk_m < 29.0 or not _in_clip(6.62, sk_m, 1.2):
            continue
        if (6.5 <= sk_m <= 9.5) or (28.5 <= sk_m <= 31.5):
            for sub_i in range(4):
                sub_s = s_k + 0.25 + sub_i * 0.5
                cor.box((6.60, sub_s, 0.072), (0.24, 0.48, 0.144), paint_yellow if sub_i % 2 == 0 else warn_black)
        else:
            cor.box((6.60, sk_m, 0.071), (0.24, 1.96, 0.142), kerb_a if (s_k // 2) % 2 == 0 else kerb_b)
            if (s_k // 2) % 9 == 4:
                cor.box((6.28, sk_m, 0.004), (0.36, 0.70, 0.006), cast_iron)

    # Tactile yellow blind-path along u = +9.05 (clear of u = +7.4 trees & u = +8.2 bus shelter)
    for ts0, ts1 in ((-22.0, 8.8), (29.4, 178.0)):
        n_t = int((ts1 - ts0) / 1.5)
        for i in range(n_t):
            ts = ts0 + (i + 0.5) * 1.5
            if _in_clip(9.05, ts, 1.0):
                cor.box((9.05, ts, 0.1425), (0.40, 1.44, 0.003), tactile_yellow)

    # White perpendicular forecourt parking bay stripes (Z = +0.144 m)
    # Row 1: u in [13.2, 18.2], s in [-2.4..19.2] framing scene.py SUVs at s = 4.8, 9.0, 12.6, 16.2
    for idx_p in range(7):
        ps_line = -3.6 + idx_p * 3.6
        if _in_clip(15.7, ps_line, 3.0):
            cor.box((15.70, ps_line, 0.143), (5.0, 0.12, 0.003), paint_white)
    cor.box((18.15, 7.2, 0.143), (0.12, 21.8, 0.003), paint_white)

    # Row 2: u in [18.8, 24.0], s in [30.0..52.0] framing scene.py cars at u = 21.2, s = 34.0, 38.5, 43.0
    for idx_p2 in range(6):
        ps_line2 = 31.75 + idx_p2 * 4.5
        if _in_clip(21.4, ps_line2, 3.0):
            cor.box((21.40, ps_line2, 0.143), (5.1, 0.12, 0.003), paint_white)
    cor.box((23.90, 43.0, 0.143), (0.12, 22.8, 0.003), paint_white)

    # Wheel stops on the actual parking apron, clear of the through driveway.
    for y in (-1.8,1.8,5.4,9.,12.6,16.2):
        for sign in (-1.,1.):
            cor.box((17.57,y+sign*.69,.207),(.21,.57,.134),warn_black)
            cor.box((17.57,y+sign*.69,.276),(.212,.22,.013),paint_yellow)
    for i in range(24):
        cor.box((12.84,-3.35+.7*i,.181),(.157,.684,.082),warn_black if i%2 else paint_yellow)
    # Shared-bike yellow painted parking box at s in [-2.0, +7.5], u in [+9.5, +12.5]
    cor.box((11.00, -1.94, 0.143), (3.00, 0.12, 0.003), paint_yellow)
    cor.box((11.00, 7.44, 0.143), (3.00, 0.12, 0.003), paint_yellow)
    cor.box((9.56, 2.75, 0.143), (0.12, 9.50, 0.003), paint_yellow)
    cor.box((12.44, 2.75, 0.143), (0.12, 9.50, 0.003), paint_yellow)

    # 3b. Blue-and-White Parking Entrance Toll Booth & Boom Barrier at (s = +21.5, u = +11.8, Z = +0.14 m)
    bu, bs = 11.8, 21.5
    cor.box((bu, bs - 0.15, 0.19), (2.26, 3.30, 0.10), kerb_b)
    # Booth body: 1.80 m (u) x 2.40 m (s) x 2.35 m height above 0.24 m pad
    cor.box((bu, bs, 0.68), (1.80, 2.40, 0.88), booth_blue)
    cor.box((bu, bs, 1.06), (1.83, 2.43, 0.10), booth_white)
    cor.box((bu, bs, 1.72), (1.74, 2.34, 1.22), booth_glass)
    # Interior desk & crisp white corner/window mullions
    cor.box((bu, bs - 0.45, 0.96), (1.40, 0.65, 0.45), galv_dark)
    for du_c in (-0.87, 0.87):
        for ds_c in (-1.17, 0.0, 1.17):
            cor.box((bu + du_c, bs + ds_c, 1.72), (0.09, 0.09, 1.24), booth_white)
    # Projecting flat white overhang roof + blue rooftop header band
    cor.box((bu, bs, 2.42), (2.14, 2.76, 0.18), booth_white)
    cor.box((bu, bs, 2.54), (1.96, 2.58, 0.08), booth_blue)
    cor.box((bu + 0.25, bs + 0.45, 2.68), (0.72, 0.54, 0.22), galv_steel)
    cor.text_3d("停车收费", (bu - 0.92, bs, 2.42), 0.15, booth_blue, local_yaw=-0.5 * math.pi, max_width=1.8, depth=0.015)

    # Yellow crash-protector bollard & raised red-white parking boom barrier arm
    cor.cylinder((bu - 0.98, bs - 1.58, 0.24), (bu - 0.98, bs - 1.58, 1.12), 0.085, paint_yellow, 12)
    cor.cylinder((bu - 0.98, bs - 1.58, 0.72), (bu - 0.98, bs - 1.58, 0.92), 0.088, warn_black, 12)
    cor.box((bu - 0.76, bs - 1.48, 0.77), (0.36, 0.36, 1.06), booth_blue)
    cor.box((bu - 0.76, bs - 1.48, 1.26), (0.38, 0.38, 0.10), booth_white)
    # Raised boom arm angled upward (~40 deg) across entrance throat toward -s
    p_hinge = (bu - 0.88, bs - 1.48, 1.14)
    n_boom = 6
    for b_i in range(n_boom):
        t0, t1 = b_i / n_boom, (b_i + 1) / n_boom
        q0 = (p_hinge[0] - 0.35 * t0, p_hinge[1] - 2.65 * t0, p_hinge[2] + 2.15 * t0)
        q1 = (p_hinge[0] - 0.35 * t1, p_hinge[1] - 2.65 * t1, p_hinge[2] + 2.15 * t1)
        cor.beam(q0, q1, 0.045, 0.085, boom_red if b_i % 2 == 0 else booth_white)

    # 3c. Grey Slotted Pedestrian/Bike Guardrails & Dual-Bay Glass Bus Stop Shelter
    _slotted_ped_railing(cor, 6.62, 30.0, 42.4, 0.14, ped_rail_grey, galv_dark)
    _slotted_ped_railing(cor, 6.62, 64.0, 115.0, 0.14, ped_rail_grey, galv_dark)

    # Modern Dual-Bay Bus Shelter at (s = +48.0, u = +8.2, Z = +0.14 m, length 9.5 m, height 2.95 m)
    sh_u, sh_s = 8.20, 48.0
    for col_s in (sh_s - 4.45, sh_s - 1.50, sh_s + 1.50, sh_s + 4.45):
        cor.box((sh_u + 0.38, col_s, 1.58), (0.14, 0.14, 2.88), shelter_dark)
        cor.beam((sh_u + 0.42, col_s, 2.96), (sh_u - 0.98, col_s, 3.02), 0.12, 0.10, shelter_dark)
    # Flat cantilevered dark-grey canopy roof (top Z = 3.10 m) & white ceiling soffit
    cor.box((sh_u - 0.24, sh_s, 3.05), (1.76, 9.54, 0.10), shelter_dark)
    cor.box((sh_u - 0.24, sh_s, 2.99), (1.58, 9.30, 0.025), lightbox_white)
    # Center tempered glass wind-screen & two flanking illuminated white lightbox cabinets
    cor.box((sh_u + 0.38, sh_s, 1.55), (0.04, 2.78, 2.22), shelter_glass)
    for lb_s in (sh_s - 2.98, sh_s + 2.98):
        cor.box((sh_u + 0.38, lb_s, 1.56), (0.18, 2.66, 2.26), shelter_dark)
        cor.box((sh_u + 0.28, lb_s, 1.56), (0.03, 2.42, 2.02), lightbox_white)
        cor.box((sh_u + 0.265, lb_s, 2.34), (0.015, 2.36, 0.34), transit_blue)
        for row in range(4):
            cor.box((sh_u+.25,lb_s-.31,1.92-row*.29),(.024,1.44-.15*row,.073),galv_steel)
        cor.box((sh_u+.25,lb_s+.73,1.37),(.024,.69,1.20),booth_blue)
    # Stainless-steel passenger waiting bench & bus route totem flag post
    cor.box((sh_u - 0.05, sh_s, 0.58), (0.44, 3.60, 0.06), galv_steel)
    for leg_s in (sh_s - 1.4, sh_s, sh_s + 1.4):
        cor.box((sh_u - 0.05, leg_s, 0.36), (0.34, 0.08, 0.40), shelter_dark)
    cor.box((6.95, sh_s + 5.35, 1.46), (0.10, 0.48, 2.64), shelter_dark)
    cor.box((6.95, sh_s + 5.35, 2.32), (0.12, 0.44, 0.72), transit_blue)
    cor.box((6.95, sh_s + 5.35, 1.54), (0.12, 0.44, 0.80), lightbox_white)

    # 3d. Three Tall White Tapered Flagpoles with Red & Corporate Flags (Z = +0.14..+16.0 m)
    # Stepped granite plinth placed at u = +18.55, s = +9.5, +13.0, +16.5 (directly behind parked SUVs @ u=15.8)
    fp_u = 19.06
    cor.box((fp_u, 13.0, 0.24), (1.10, 9.20, 0.20), plinth_granite)
    cor.box((fp_u, 13.0, 0.38), (0.78, 8.60, 0.14), kerb_a)
    for idx_fp, fp_s in enumerate((9.5, 13.0, 16.5)):
        is_center = idx_fp == 1
        z_tip = 16.10 if is_center else 15.45
        cor.cylinder((fp_u, fp_s, 0.45), (fp_u, fp_s, 1.05), 0.155, galv_steel, 12, r2=0.132)
        cor.cylinder((fp_u, fp_s, 1.05), (fp_u, fp_s, z_tip), 0.128, pole_white, 14, r2=0.050)
        cor.cylinder((fp_u, fp_s, z_tip), (fp_u, fp_s, z_tip + 0.16), 0.085, finial_gold, 12, r2=0.03)
        if is_center:
            _waving_flag(cor, fp_u, fp_s, 14.25, 15.85, 2.28, 0.22, flag_red, None)
        else:
            _waving_flag(cor, fp_u, fp_s, 13.85, 15.20, 1.92, 0.18 * (1 if idx_fp == 0 else -1), flag_corp_white, flag_corp_blue)

    # 3e. Foreground-Right Concrete Utility Pole (s = -3.5, u = +8.2, Z = 0.14..9.8 m) & Overhead Wires
    util_ss = (-21.0, -3.5, 36.5, 73.2)
    wire_us = (7.72, 8.04, 8.36, 8.68)
    for idx_u, us in enumerate(util_ss):
        if not _in_clip(8.20, us, 1.2):
            continue
        cor.cylinder((8.20, us, 0.14), (8.20, us, 9.80), 0.175, util_conc, 12, r2=0.105)
        for z_arm in (8.95, 9.52):
            cor.box((8.20, us, z_arm), (1.32, 0.08, 0.09), galv_dark)
            for wu in wire_us:
                cor.cylinder((wu, us, z_arm + 0.04), (wu, us, z_arm + 0.15), 0.035, pole_white, 8)
        # Roadway luminaire bracket reaching toward service road (-u)
        cor.beam((8.15, us, 8.15), (6.45, us, 8.68), 0.06, 0.065, galv_steel)
        cor.box((6.30, us, 8.70), (0.52, 0.24, 0.09), galv_dark)
        cor.box((6.28, us, 8.65), (0.38, 0.18, 0.02), lamp_lens)

    for sa_w, sb_w in zip(util_ss[:-1], util_ss[1:]):
        for wu in wire_us:
            for z_w, sag in ((9.65, 0.34), (9.08, 0.30)):
                for k_w in range(4):
                    t0, t1 = k_w / 4.0, (k_w + 1) / 4.0
                    s0_w = sa_w + (sb_w - sa_w) * t0
                    s1_w = sa_w + (sb_w - sa_w) * t1
                    if not (_in_clip(wu, s0_w, 0.8) and _in_clip(wu, s1_w, 0.8)):
                        continue
                    z0_w = z_w - 4.0 * sag * t0 * (1.0 - t0)
                    z1_w = z_w - 4.0 * sag * t1 * (1.0 - t1)
                    cor.beam((wu, s0_w, z0_w), (wu, s1_w, z1_w), 0.020, 0.020, cable_black)
        if _in_clip(8.12, sa_w, 0.8) and _in_clip(8.12, sb_w, 0.8):
            cor.beam((8.12, sa_w, 7.35), (8.12, sb_w, 7.35), 0.030, 0.030, cable_black)

    # 3f. Distant East Service Road Blue Cantilever Gantry (s = +108.0 m) & Upper G6 Sound/Parapet Screen
    cor.cylinder((7.15, 108.0, 0.14), (7.15, 108.0, 6.45), 0.19, galv_steel, 12)
    cor.box((0.2, 108.0, 6.05), (14.2, 0.36, 0.38), galv_steel)
    cor.box((-2.2, 107.76, 6.10), (6.4, 0.10, 1.85), transit_blue)
    cor.text_3d("G6 辅路 · 清河桥", (-2.2, 107.68, 6.15), 0.38, sign_white, local_yaw=0.0, max_width=5.8, depth=0.025)


build = build_road
