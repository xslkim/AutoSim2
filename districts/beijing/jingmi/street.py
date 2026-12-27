"""Siyuanqiao North — Jingmi Rd (G101) & Curving Capital Airport Express Twin-Box Viaduct.

Local coordinate frame (`origin = (859.2, 7035.6, 0.0)`, `rotation_deg = -40.23`):
  +Y = NE outbound along Jingmi Rd G101 (heading 40.23 deg), +X = SE right viaduct side.
  Roadway datum Z = 0.00 m (shared with C04 `syq-ikea`); curbs/sidewalks Z = +0.15 m;
  central raised median planter Z = +0.38 m; Airport Express twin-box girder soffit Z = +7.72 m,
  track deck Z = +9.40 m, parapet coping Z = +10.36 m.

All core geometry is clipped strictly inside world tile bounds [0, 7000, 1000, 8000].
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon, box as sbox

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN_XY = (859.2, 7035.6)
ROT_RAD = math.radians(-40.23)
_COS_R = math.cos(ROT_RAD)
_SIN_R = math.sin(ROT_RAD)


def world_to_local(wx: float, wy: float) -> tuple[float, float]:
    dx = wx - ORIGIN_XY[0]
    dy = wy - ORIGIN_XY[1]
    return (_COS_R * dx + _SIN_R * dy, -_SIN_R * dx + _COS_R * dy)


def local_to_world(lx: float, ly: float) -> tuple[float, float]:
    return (
        ORIGIN_XY[0] + _COS_R * lx - _SIN_R * ly,
        ORIGIN_XY[1] + _SIN_R * lx + _COS_R * ly,
    )


def world_rect_poly(wx0: float, wy0: float, wx1: float, wy1: float) -> Polygon:
    return Polygon(
        [
            world_to_local(wx0, wy0),
            world_to_local(wx1, wy0),
            world_to_local(wx1, wy1),
            world_to_local(wx0, wy1),
        ]
    )


# Exact core safe polygon (0.35 m inset inside [0, 7000, 1000, 8000])
CORE_SAFE_POLY = world_rect_poly(0.35, 7000.35, 999.65, 7999.65)


def x_viaduct(y: float) -> float:
    """Smooth eastward curve of the Capital Airport Express viaduct along Jingmi Rd.

    Matches the S-bend out of Siyuanqiao across core piers (y <= 199.4), then eases
    smoothly parallel to Jingmi Rd G101 (xv -> 13.96 m) so distant NE spans converge
    naturally toward the road axis vanishing point instead of peeling off eastward.
    """
    if y <= 12.0:
        return 12.0
    if y <= 162.0:
        t = (y - 12.0) / 150.0
        return 12.0 + 1.58 * (t * t * (3.0 - 2.0 * t))
    if y <= 199.4:
        dy = y - 162.0
        return 13.58 + 0.000135 * dy * dy
    # At y = 199.4: x = 13.7688, slope m0 = 0.010098. Ease slope smoothly to 0 over L = 38.0 m.
    x199 = 13.58 + 0.000135 * (37.4 * 37.4)
    m0 = 0.00027 * 37.4
    L = 38.0
    if y <= 199.4 + L:
        u = (y - 199.4) / L
        return x199 + m0 * L * (u - 0.5 * u * u)
    return x199 + 0.5 * m0 * L


def dx_viaduct(y: float) -> float:
    if y <= 12.0:
        return 0.0
    if y <= 162.0:
        t = (y - 12.0) / 150.0
        return 1.58 * (6.0 * t * (1.0 - t)) / 150.0
    if y <= 199.4:
        return 0.00027 * (y - 162.0)
    m0 = 0.00027 * 37.4
    L = 38.0
    if y <= 199.4 + L:
        return m0 * (1.0 - (y - 199.4) / L)
    return 0.0


def clip_poly3d_max_wx(
    pts: list[tuple[float, float, float]],
    max_wx: float,
) -> list[tuple[float, float, float]]:
    """Clip a 3D polygon in local coordinates against world half-plane wx <= max_wx."""
    if not pts:
        return []

    def eval_f(pt: tuple[float, float, float]) -> float:
        wx, _ = local_to_world(pt[0], pt[1])
        return max_wx - wx

    out: list[tuple[float, float, float]] = []
    n = len(pts)
    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        fa = eval_f(a)
        fb = eval_f(b)
        if fa >= 0.0:
            if not out or math.dist(out[-1], a) > 1e-4:
                out.append(a)
        if (fa >= 0.0 and fb < 0.0) or (fa < 0.0 and fb >= 0.0):
            denom = fa - fb
            if abs(denom) > 1e-9:
                t = fa / denom
                ip = (
                    a[0] + t * (b[0] - a[0]),
                    a[1] + t * (b[1] - a[1]),
                    a[2] + t * (b[2] - a[2]),
                )
                if not out or math.dist(out[-1], ip) > 1e-4:
                    out.append(ip)
    if len(out) >= 2 and math.dist(out[0], out[-1]) <= 1e-4:
        out.pop()
    return out if len(out) >= 3 else []


def viaduct_frame(yv: float) -> tuple[float, float, float, float]:
    xv = x_viaduct(yv)
    d = dx_viaduct(yv)
    inv = 1.0 / math.hypot(1.0, d)
    # Right (+X / SE) unit normal perpendicular to viaduct tangent (d, 1)
    return xv, yv, inv, -d * inv


def viaduct_palette(ir, prefix: str = "JM_V_") -> dict[str, int]:
    """Daylight physically-calibrated concrete, bearing, rail & PVC pipe materials."""

    def mat(name: str, color: str, rough: float = 0.78, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"{prefix}{name}", color, kind=kind, rough=rough, metal=metal)

    return {
        "soffit": mat("ViaductSoffit", "#85898e", rough=0.81),
        "soffit_slot": mat("ViaductInnerSlot", "#64686d", rough=0.85),
        "web": mat("ViaductWeb", "#a1a5aa", rough=0.75),
        "fascia": mat("ViaductFascia", "#b2b6bb", rough=0.72),
        "groove": mat("ViaductGroove", "#55595e", rough=0.84),
        "pier": mat("ViaductPier", "#989ca1", rough=0.77),
        "pier_flute": mat("ViaductPierFlute", "#878b90", rough=0.80),
        "cap_top": mat("ViaductCapTop", "#a8acb1", rough=0.74),
        "cap_under": mat("ViaductCapUnder", "#82868b", rough=0.81),
        "pedestal": mat("BearingPedestal", "#b5b8bc", rough=0.73),
        "bearing": mat("ElastomericBearing", "#34373b", rough=0.74, metal=0.12),
        "stain": mat("PierWeatherStain", "#5c6066", rough=0.86),
        "stain_soft": mat("PierWeatherSoft", "#72767c", rough=0.83),
        "pvc": mat("DownspoutPVC", "#9fa5ab", rough=0.38, metal=0.10),
        "hdpe": mat("ScupperLeader", "#4c5157", rough=0.46, metal=0.15),
        "clamp": mat("PipeClampGalv", "#585e64", rough=0.42, metal=0.65, kind="metal"),
        "track_bed": mat("TrackSlab", "#6d7074", rough=0.85),
        "rail": mat("TrackRail", "#7e8388", rough=0.36, metal=0.76, kind="metal"),
    }


def build_viaduct_spans_and_piers(
    root,
    vm: dict[str, int],
    span_ranges: list[tuple[float, float]],
    pier_ys: tuple[float, ...],
    max_wx: float | None = None,
    ground_z_fn=None,
) -> None:
    """Build twin parallel trapezoidal concrete box girders, cut-corner T-caps, bearing pads & downspouts.

    Shared between `street.py` (core) and `context.py` (+80 m continuation) so elevation and
    structural detail are 100% continuous across the X = 1000 m tile boundary.
    When `max_wx` is set, girder faces and rails are cleanly clipped to `wx <= max_wx`.
    """
    # Twin parallel trapezoidal box-girder cross-section (u perpendicular to curve, z elevation):
    # - Left box girder soffit: u in [-2.68, -0.44] at Z = 7.72 m; outer web to (-3.32, 9.06), inner web to (-0.18, 8.98)
    # - Central recessed longitudinal gap between twin girders: u in [-0.18, +0.18] at Z = 8.98 m
    # - Right box girder soffit: u in [+0.44, +2.68] at Z = 7.72 m; inner web to (+0.18, 8.98), outer web to (+3.32, 9.06)
    # - Cantilever deck wings: u = +/-3.32 (9.06) -> +/-3.96 (9.16..9.42), drip reveal & parapet coping Z = 10.36 m.
    girder_ring = (
        (-2.68, 7.72),   # 0: left girder outer soffit
        (-0.44, 7.72),   # 1: left girder inner soffit
        (-0.18, 8.98),   # 2: twin-girder central slot left top
        (0.18, 8.98),    # 3: twin-girder central slot right top
        (0.44, 7.72),    # 4: right girder inner soffit
        (2.68, 7.72),    # 5: right girder outer soffit
        (3.32, 9.06),    # 6: right outer web top
        (3.96, 9.16),    # 7: right cantilever wing drip toe
        (3.96, 9.42),    # 8: right wing fascia top
        (3.88, 9.47),    # 9: right recessed shadow groove
        (3.92, 9.53),    # 10: right parapet lower
        (3.92, 10.24),   # 11: right parapet upper
        (3.98, 10.27),   # 12: right coping lip
        (3.98, 10.36),   # 13: right coping outer top
        (3.66, 10.36),   # 14: right coping inner top
        (3.66, 9.40),    # 15: right deck inner wall
        (-3.66, 9.40),   # 16: left deck inner wall
        (-3.66, 10.36),  # 17: left coping inner top
        (-3.98, 10.36),  # 18: left coping outer top
        (-3.98, 10.27),  # 19: left coping lip
        (-3.92, 10.24),  # 20: left parapet upper
        (-3.92, 9.53),   # 21: left parapet lower
        (-3.88, 9.47),   # 22: left recessed shadow groove
        (-3.96, 9.42),   # 23: left wing fascia top
        (-3.96, 9.16),   # 24: left cantilever wing drip toe
        (-3.32, 9.06),   # 25: left outer web top
    )
    edge_mats = (
        vm["soffit"],       # 0->1 left soffit
        vm["soffit_slot"],  # 1->2 left inner web
        vm["soffit_slot"],  # 2->3 central slot ceiling
        vm["soffit_slot"],  # 3->4 right inner web
        vm["soffit"],       # 4->5 right soffit
        vm["web"],          # 5->6 right outer sloped web
        vm["soffit"],       # 6->7 right wing soffit
        vm["fascia"],       # 7->8 right wing fascia
        vm["groove"],       # 8->9 right groove
        vm["groove"],       # 9->10 right groove
        vm["web"],          # 10->11 right parapet
        vm["fascia"],       # 11->12 right coping soffit
        vm["fascia"],       # 12->13 right coping face
        vm["fascia"],       # 13->14 right coping top
        vm["web"],          # 14->15 right inner wall
        vm["track_bed"],    # 15->16 track deck slab (Z = 9.40 m)
        vm["web"],          # 16->17 left inner wall
        vm["fascia"],       # 17->18 left coping top
        vm["fascia"],       # 18->19 left coping face
        vm["fascia"],       # 19->20 left coping soffit
        vm["web"],          # 20->21 left parapet
        vm["groove"],       # 21->22 left groove
        vm["groove"],       # 22->23 left groove
        vm["fascia"],       # 23->24 left wing fascia
        vm["soffit"],       # 24->25 left wing soffit
        vm["web"],          # 25->0 left outer sloped web
    )
    n_gr = len(girder_ring)

    for ya, yb in span_ranges:
        if yb - ya < 0.4:
            continue
        n_steps = max(1, int(round((yb - ya) / 3.8)))
        ys = [ya + (yb - ya) * k / n_steps for k in range(n_steps + 1)]
        g_verts = []
        for yv in ys:
            xv, _, nx, ny = viaduct_frame(yv)
            for u_off, z_off in girder_ring:
                g_verts.append((xv + nx * u_off, yv + ny * u_off, z_off))
        g_faces = []
        g_mats = []
        for sk in range(len(ys) - 1):
            ba = sk * n_gr
            bb = (sk + 1) * n_gr
            ym = 0.5 * (ys[sk] + ys[sk + 1])
            near_joint = any(abs(ym - py) < 1.35 for py in pier_ys)
            for ei in range(n_gr):
                ej = (ei + 1) % n_gr
                g_faces.append((ba + ei, ba + ej, bb + ej, bb + ei))
                if near_joint and ei in (5, 25):
                    g_mats.append(vm["stain_soft"])
                else:
                    g_mats.append(edge_mats[ei])
        # End-diaphragm bulkheads at transverse expansion joints (横向梁缝封端隔板)
        for end_idx, rev in ((0, True), (len(ys) - 1, False)):
            b0 = end_idx * n_gr
            left_end = (b0 + 0, b0 + 1, b0 + 2, b0 + 16, b0 + 25)
            right_end = (b0 + 4, b0 + 5, b0 + 6, b0 + 15, b0 + 3)
            for poly_f in (left_end, right_end):
                g_faces.append(tuple(reversed(poly_f)) if rev else poly_f)
                g_mats.append(vm["groove"])
        if max_wx is None:
            root.mesh(g_verts, g_faces, g_mats)
        else:
            for face_idx, mat_id in zip(g_faces, g_mats):
                pts_f = [g_verts[vi] for vi in face_idx]
                c_pts = clip_poly3d_max_wx(pts_f, max_wx)
                if len(c_pts) >= 3:
                    root.poly3d(c_pts, mat_id)

        # Standard-gauge steel running rails on twin track beds (Z = 9.46 m)
        for sk in range(len(ys) - 1):
            x0, y0, nx0, ny0 = viaduct_frame(ys[sk])
            x1, y1, nx1, ny1 = viaduct_frame(ys[sk + 1])
            for ru in (-2.26, -0.84, 0.84, 2.26):
                pa = (x0 + nx0 * ru, y0 + ny0 * ru, 9.46)
                pb = (x1 + nx1 * ru, y1 + ny1 * ru, 9.46)
                if max_wx is not None:
                    wxa, _ = local_to_world(pa[0], pa[1])
                    wxb, _ = local_to_world(pb[0], pb[1])
                    if wxa > max_wx - 0.12 and wxb > max_wx - 0.12:
                        continue
                    if wxb > max_wx - 0.12 and wxb > wxa + 1e-6:
                        t_c = ((max_wx - 0.12) - wxa) / (wxb - wxa)
                        if t_c <= 0.08:
                            continue
                        pb = (pa[0] + t_c * (pb[0] - pa[0]), pa[1] + t_c * (pb[1] - pa[1]), 9.46)
                if math.hypot(pb[0] - pa[0], pb[1] - pa[1]) > 0.20:
                    root.beam(pa, pb, 0.075, 0.12, vm["rail"])

    # T-shaped chamfered pier columns, cut-corner trapezoidal T-caps, twin-girder bearings & PVC downspouts
    for py_st in pier_ys:
        xv, yv, _, _ = viaduct_frame(py_st)
        p_yaw = -math.atan(dx_viaduct(py_st))
        ps = root.child((xv, yv, 0.0), delta_yaw=p_yaw)
        gz = float(ground_z_fn(py_st)) if ground_z_fn is not None else 0.0
        z_base = max(0.24, gz + 0.24)

        # Grounded concrete footing plinth (adapts to distant crest grade when ground_z_fn is provided)
        ps.box((0.0, 0.0, gz + 0.11), (2.42, 1.72, 0.30), vm["soffit"])

        # Chamfered rectangular concrete pier column (2.12 m x 1.44 m, 0.28 m corner chamfers, Z = z_base..6.18 m)
        hu, hv, ch = 1.06, 0.72, 0.28
        col_ring = (
            (-hu + ch, -hv),
            (hu - ch, -hv),
            (hu, -hv + ch),
            (hu, hv - ch),
            (hu - ch, hv),
            (-hu + ch, hv),
            (-hu, hv - ch),
            (-hu, -hv + ch),
        )
        nc = len(col_ring)
        c_verts = [(u, v, z_base) for u, v in col_ring] + [(u, v, 6.18) for u, v in col_ring]
        c_faces = [(i, (i + 1) % nc, nc + (i + 1) % nc, nc + i) for i in range(nc)]
        c_mats = [vm["pier_flute"] if i in (1, 3, 5, 7) else vm["pier"] for i in range(nc)]
        ps.mesh(c_verts, c_faces, c_mats, smooth=False)

        # Vertical recessed architectural flute on narrow NW (-u) & SE (+u) faces
        col_h = max(1.0, 6.12 - z_base)
        for s_u in (-1.0, 1.0):
            ps.box((s_u * (hu - 0.015), 0.0, z_base + 0.5 * col_h), (0.045, 0.38, col_h), vm["pier_flute"])

        # Subtle physically realistic daylight rainwater weathering streaks on pier shaft
        for su, sv, sw, sh, sm, sy_w in (
            (-0.44, -hv - 0.004, 0.26, 3.6, vm["stain"], 0.012),
            (0.18, -hv - 0.004, 0.30, 4.1, vm["stain_soft"], 0.012),
            (-hu - 0.004, -0.22, 0.012, 4.2, vm["stain"], 0.24),
            (-hu + 0.12, -hv + 0.14, 0.14, 3.8, vm["stain_soft"], 0.14),
        ):
            ps.box((su, sv, 6.18 - sh * 0.5), (sw, sy_w, sh), sm)

        # Cut-corner trapezoidal cantilever T-cap (上宽下窄斜腹切角盖梁, Z = 6.18 .. 7.54 m)
        # Level A (Z = 6.18): column neck (-1.08..+1.08, -0.75..+0.75)
        # Level B (Z = 7.18): wide cantilever knuckle (-3.06..+3.06, -0.88..+0.88)
        # Level C (Z = 7.54): cut-corner top seat (-2.82..+2.82, -0.85..+0.85)
        def oct_ring(ru: float, rv: float, rc: float, zv: float) -> list[tuple[float, float, float]]:
            return [
                (-ru + rc, -rv, zv),
                (ru - rc, -rv, zv),
                (ru, -rv + rc, zv),
                (ru, rv - rc, zv),
                (ru - rc, rv, zv),
                (-ru + rc, rv, zv),
                (-ru, rv - rc, zv),
                (-ru, -rv + rc, zv),
            ]

        cap_v = oct_ring(1.08, 0.75, 0.22, 6.18) + oct_ring(3.06, 0.88, 0.18, 7.18) + oct_ring(2.82, 0.85, 0.16, 7.54)
        cap_f = [tuple(reversed(range(8))), tuple(range(16, 24))]
        cap_m = [vm["cap_under"], vm["cap_top"]]
        for i in range(8):
            j = (i + 1) % 8
            # Lower sloped trapezoidal soffit & front/back cheeks (6.18 -> 7.18)
            cap_f.append((i, j, 8 + j, 8 + i))
            cap_m.append(vm["cap_under"] if i in (1, 2, 3, 5, 6, 7) else vm["pier"])
            # Upper cut-corner end chamfer & top bevel (7.18 -> 7.54)
            cap_f.append((8 + i, 8 + j, 16 + j, 16 + i))
            cap_m.append(vm["fascia"] if i in (2, 6) else vm["cap_top"])
        ps.mesh(cap_v, cap_f, cap_m)

        # Daylight rainwater drip streaks on T-cap sloped soffit & front cheek (matching SYQ_01_closeup & C03-D)
        for u_st, v_st, w_st, m_st in (
            (-2.70, -0.54, 0.24, vm["stain"]),
            (-2.30, -0.10, 0.30, vm["stain_soft"]),
            (-2.55, 0.32, 0.22, vm["stain"]),
        ):
            ps.beam((u_st, v_st, 7.06), (-1.06, v_st * 0.90, 6.19), w_st, 0.018, m_st)
        for u_st, m_st in ((-1.90, vm["stain"]), (-1.10, vm["stain_soft"]), (-0.38, vm["stain"]), (1.15, vm["stain_soft"])):
            ps.beam((u_st * 1.15, -0.875, 7.16), (u_st * 0.68, -0.755, 6.20), 0.22, 0.016, m_st)

        # Dark recessed transverse joint diaphragm shadow bar above T-cap between adjacent spans (横向梁缝暗部)
        for gu in (-1.56, 1.56):
            ps.box((gu, 0.0, 8.35), (2.18, 0.14, 1.24), vm["groove"])

        # Twin-girder concrete bearing pedestals (支座垫石) & elastomeric bearings (Z = 7.54 .. 7.72 m)
        for bu in (-2.18, -0.94, 0.94, 2.18):
            for bv in (-0.38, 0.38):
                ps.box((bu, bv, 7.595), (0.54, 0.42, 0.11), vm["pedestal"])
                ps.box((bu, bv, 7.685), (0.40, 0.32, 0.07), vm["bearing"])

        # 1) Narrow-side grey PVC vertical drainage downspout & steel clamps (桥墩窄侧抱箍垂直灰色排水立管, C03-D!)
        nw_pipe = (
            (-2.85, -0.24, 9.10),  # outer deck wing scupper
            (-2.88, -0.16, 7.52),  # drops through cut-corner shoulder
            (-3.11, -0.14, 7.16),  # hugs outer cut-corner knuckle
            (-1.14, -0.14, 6.14),  # follows trapezoidal T-cap soffit slope
            (-1.14, -0.14, z_base),  # straight vertical drop along NW narrow face of pier column
        )
        for pa, pb in zip(nw_pipe, nw_pipe[1:]):
            ps.cylinder(pa, pb, 0.078, vm["pvc"], segments=12)
        for cz_n in (7.16, 6.16, 5.20, 4.15, 3.10, 2.05, 1.00):
            if cz_n < z_base + 0.30:
                continue
            ux_c = -3.08 if cz_n > 7.0 else -1.12
            ps.cylinder((ux_c - 0.02, -0.14, cz_n - 0.03), (ux_c - 0.02, -0.14, cz_n + 0.03), 0.098, vm["clamp"], segments=10)
            ps.box((ux_c + 0.05, -0.14, cz_n), (0.10, 0.24, 0.048), vm["clamp"])

        # 2) Front-cheek PVC downspout descending from central twin-girder slot (SYQ_01_closeup!)
        sw_pipe = (
            (-0.18, -0.78, 8.85),
            (-0.18, -0.94, 7.18),
            (-0.18, -0.80, 6.18),
            (-0.18, -0.79, z_base),
        )
        for pa, pb in zip(sw_pipe, sw_pipe[1:]):
            ps.cylinder(pa, pb, 0.076, vm["pvc"], segments=12)
        for cz_b, vy_b in ((7.18, -0.92), (6.18, -0.80), (5.15, -0.77), (4.10, -0.77), (3.05, -0.77)):
            if cz_b < z_base + 0.30:
                continue
            ps.cylinder((-0.18, vy_b - 0.02, cz_b - 0.03), (-0.18, vy_b - 0.02, cz_b + 0.03), 0.096, vm["clamp"], segments=10)
            ps.box((-0.18, vy_b + 0.04, cz_b), (0.24, 0.09, 0.048), vm["clamp"])


def build_hoarding_run(
    root,
    mats: dict[str, int],
    pts_xy: list[tuple[float, float]],
    face_sign: float,
    start_idx: int = 0,
    allow_red: bool = False,
) -> None:
    """Build green corrugated temporary construction hoarding with 3D yellow-black chevron skirt & plaques."""
    oct_angles = [math.pi * (0.125 + 0.25 * k) for k in range(8)]

    def add_octagon_plaque(cx: float, cy: float, cz: float, nx: float, ny: float, tx: float, ty: float, is_red: bool) -> None:
        for rad, off_n, p_mat in (
            (0.55, 0.010, mats["plaque_border"]),
            (0.51, 0.014, mats["plaque_red"] if is_red else mats["plaque_white"]),
        ):
            pts = [
                (
                    cx + nx * off_n + tx * (math.cos(a) * rad),
                    cy + ny * off_n + ty * (math.cos(a) * rad),
                    cz + math.sin(a) * rad,
                )
                for a in oct_angles
            ]
            root.poly3d(pts, p_mat)
        if not is_red:
            g_pts = [
                (cx + nx * 0.017 + tx * u, cy + ny * 0.017 + ty * u, cz + w)
                for u, w in ((-0.41, -0.18), (0.41, -0.18), (0.36, -0.34), (0.19, -0.45), (-0.19, -0.45), (-0.36, -0.34))
            ]
            root.poly3d(g_pts, mats["plaque_green"])
            for bar_w, bar_z, bar_h, b_mat in (
                (0.18, 0.30, 0.055, mats["plaque_red"]),
                (0.62, 0.11, 0.055, mats["plaque_teal"]),
                (0.52, -0.02, 0.042, mats["plaque_teal"]),
            ):
                hw, hh = bar_w * 0.5, bar_h * 0.5
                root.poly3d(
                    [
                        (cx + nx * 0.018 - tx * hw, cy + ny * 0.018 - ty * hw, cz + bar_z - hh),
                        (cx + nx * 0.018 + tx * hw, cy + ny * 0.018 + ty * hw, cz + bar_z - hh),
                        (cx + nx * 0.018 + tx * hw, cy + ny * 0.018 + ty * hw, cz + bar_z + hh),
                        (cx + nx * 0.018 - tx * hw, cy + ny * 0.018 - ty * hw, cz + bar_z + hh),
                    ],
                    b_mat,
                )
        else:
            for bar_w, bar_z in ((0.56, 0.08), (0.42, -0.08)):
                hw, hh = bar_w * 0.5, 0.048
                root.poly3d(
                    [
                        (cx + nx * 0.018 - tx * hw, cy + ny * 0.018 - ty * hw, cz + bar_z - hh),
                        (cx + nx * 0.018 + tx * hw, cy + ny * 0.018 + ty * hw, cz + bar_z - hh),
                        (cx + nx * 0.018 + tx * hw, cy + ny * 0.018 + ty * hw, cz + bar_z + hh),
                        (cx + nx * 0.018 - tx * hw, cy + ny * 0.018 - ty * hw, cz + bar_z + hh),
                    ],
                    mats["plaque_white"],
                )

    for idx, ((x0, y0), (x1, y1)) in enumerate(zip(pts_xy, pts_xy[1:])):
        bay_idx = start_idx + idx
        dx, dy = x1 - x0, y1 - y0
        blen = math.hypot(dx, dy)
        if blen < 0.25:
            continue
        tx, ty = dx / blen, dy / blen
        nx, ny = (ty * face_sign, -tx * face_sign)
        yaw = math.atan2(dy, dx)
        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)

        g_mat = mats["greens"][bay_idx % len(mats["greens"])]
        root.box((mx - nx * 0.035, my - ny * 0.035, 1.59), (blen - 0.02, 0.07, 2.08), g_mat, local_yaw=yaw)
        root.box((mx - nx * 0.035, my - ny * 0.035, 2.65), (blen, 0.11, 0.05), mats["trim"], local_yaw=yaw)
        root.box((x0 - nx * 0.035, y0 - ny * 0.035, 1.40), (0.07, 0.09, 2.50), mats["trim"], local_yaw=yaw)
        root.box((x0 - nx * 0.11, y0 - ny * 0.11, 1.39), (0.08, 0.08, 2.48), mats["steel"], local_yaw=yaw)

        root.box((mx - nx * 0.04, my - ny * 0.04, 0.35), (blen, 0.08, 0.40), mats["haz_black"], local_yaw=yaw)
        stripe_w = 0.17
        shear = 0.26
        n_st = int(blen / stripe_w) + 2
        for k in range(-1, n_st):
            if k % 2 != 0:
                continue
            s_bot0 = max(0.0, min(blen, k * stripe_w))
            s_bot1 = max(0.0, min(blen, (k + 1) * stripe_w))
            s_top0 = max(0.0, min(blen, k * stripe_w - shear))
            s_top1 = max(0.0, min(blen, (k + 1) * stripe_w - shear))
            if (s_bot1 - s_bot0) < 0.015 and (s_top1 - s_top0) < 0.015:
                continue
            pts = []
            for sv, zv in ((s_bot0, 0.155), (s_bot1, 0.155), (s_top1, 0.545), (s_top0, 0.545)):
                px = x0 + tx * sv + nx * 0.008
                py = y0 + ty * sv + ny * 0.008
                if not pts or math.hypot(px - pts[-1][0], py - pts[-1][1]) > 1e-4 or abs(zv - pts[-1][2]) > 1e-4:
                    pts.append((px, py, zv))
            if len(pts) >= 3:
                root.poly3d(pts if face_sign < 0 else list(reversed(pts)), mats["haz_yellow"])

        if blen >= 2.5:
            tx_p, ty_p = (-tx, -ty) if face_sign < 0 else (tx, ty)
            add_octagon_plaque(mx, my, 1.56, nx, ny, tx_p, ty_p, is_red=(allow_red and bay_idx % 4 == 2))


def hoarding_palette(ir, prefix: str = "JM_H_") -> dict:
    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"{prefix}{name}", color, kind=kind, rough=rough, metal=metal)

    return {
        "greens": [
            mat("Green0", "#27503d", rough=0.83),
            mat("Green1", "#234736", rough=0.84),
            mat("Green2", "#2d5844", rough=0.82),
        ],
        "trim": mat("Trim", "#1d3a2c", rough=0.80),
        "steel": mat("BackSteel", "#878d92", rough=0.42, metal=0.64, kind="metal"),
        "haz_yellow": mat("HazardYellow", "#ddb02c", rough=0.54, kind="paint"),
        "haz_black": mat("HazardBlack", "#232524", rough=0.76),
        "plaque_border": mat("PlaqueBorder", "#c9ddd4", rough=0.55),
        "plaque_white": mat("PlaqueWhite", "#e9efed", rough=0.52),
        "plaque_red": mat("PlaqueRed", "#bd4d45", rough=0.54),
        "plaque_green": mat("PlaqueParkGreen", "#4f9265", rough=0.58),
        "plaque_teal": mat("PlaqueTextTeal", "#2e5e5a", rough=0.55),
    }


def build_street(ir, root) -> None:
    rng = Random(20301)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JM_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Daylight physically-calibrated roadway, median & curb materials
    asphalt = mat("AsphaltMain", "#595a5c", rough=0.84, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#535457", rough=0.85, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#4d4e50", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#68655e", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#464749", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#2e2e2d", rough=0.54)
    gutter_conc = mat("GutterConc", "#827f79", rough=0.82)
    subgrade = mat("Subgrade", "#47443f", rough=0.92)
    lot_apron = mat("LotApron", "#78756f", rough=0.85)
    grove_earth = mat("GroveEarth", "#5d554a", rough=0.90)
    median_soil = mat("MedianSoil", "#695d4f", rough=0.90)
    median_mesh = mat("MedianGreenMesh", "#62867b", rough=0.86)

    curb_conc = mat("CurbConc", "#96928b", rough=0.76)
    curb_conc_alt = mat("CurbConcAlt", "#89857e", rough=0.79)
    sw_pavers = [
        mat("Sidewalk0", "#99958e", rough=0.79),
        mat("Sidewalk1", "#8e8a83", rough=0.81),
        mat("Sidewalk2", "#a29e97", rough=0.78),
    ]
    paint_white = mat("PaintWhiteLine", "#e4e1d6", rough=0.60, kind="paint")
    tactile_yellow = mat("TactilePaving", "#d6a436", rough=0.64, kind="paint")
    white_rail = mat("MainAuxGuardrail", "#e8ebed", rough=0.35, metal=0.16, kind="paint")
    bollard_stone = mat("CornerBollard", "#aba79f", rough=0.72)
    cast_iron = mat("CastIron", "#4a4643", rough=0.58, metal=0.54, kind="metal")
    drain_pit = mat("DrainPit", "#222325", rough=0.90)

    def clip_extrude(poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None) -> None:
        clipped = CORE_SAFE_POLY.intersection(poly)
        if not clipped.is_empty and clipped.area > 0.02:
            root.extrude_shapely(clipped, z0, z1, wall_mat=wall_m, top_mat=top_m or wall_m)

    def clip_paint(poly: Polygon, z: float, m: int) -> None:
        clipped = CORE_SAFE_POLY.intersection(poly)
        if not clipped.is_empty and clipped.area > 0.005:
            root.paint_shapely(clipped, z, m)

    def in_core(lx: float, ly: float, margin: float = 0.6) -> bool:
        wx, wy = local_to_world(lx, ly)
        return margin <= wx <= 1000.0 - margin and 7000.0 + margin <= wy <= 8000.0 - margin

    # -------------------------------------------------------------------------
    # 1. FULL CORE GROUND SEAL, URBAN APRONS & HUAJIADI SOUTH ST / SE SERVICE RD
    # -------------------------------------------------------------------------
    clip_extrude(sbox(-135.0, -35.0, 58.0, 260.0), -0.36, -0.045, subgrade)

    # NW urban lot aprons on either side of Huajiadi South St (ly in [8.0, 22.5]) & minor alley (ly in [173.0, 185.0])
    clip_extrude(sbox(-130.0, -20.0, -20.6, 8.0), -0.04, 0.14, lot_apron)
    clip_extrude(sbox(-130.0, 22.5, -20.6, 173.0), -0.04, 0.14, lot_apron)
    clip_extrude(sbox(-130.0, 185.0, -20.6, 255.0), -0.04, 0.14, lot_apron)

    # Huajiadi South St (花家地南街口, ly in [8.0, 22.5]) & NW cross-street (ly in [173.0, 185.0]) asphalt mouths
    clip_extrude(sbox(-82.0, 8.0, -19.8, 22.5), -0.045, 0.0, asphalt_service)
    clip_extrude(sbox(-72.0, 173.0, -19.8, 185.0), -0.045, 0.0, asphalt_service)

    # SE under-viaduct reserve earth, SE auxiliary/service road (lx in [16.4, 22.8]), & SE urban building apron
    clip_extrude(sbox(9.6, -15.0, 16.4, 210.0), -0.04, 0.11, grove_earth)
    clip_extrude(sbox(16.4, -15.0, 22.8, 200.0), -0.045, 0.0, asphalt_service)
    clip_extrude(sbox(22.8, -15.0, 56.0, 200.0), -0.04, 0.14, lot_apron)
    # Paved cross-access aprons through the SE hoarding openings (ly in [66.0, 77.5] and [163.5, 172.5])
    clip_extrude(sbox(8.6, 66.0, 16.5, 77.5), -0.045, 0.002, asphalt_service)
    clip_extrude(sbox(8.6, 163.5, 16.5, 172.5), -0.045, 0.002, asphalt_service)

    # -------------------------------------------------------------------------
    # 2. JINGMI RD (G101) MAIN & AUXILIARY CARRIAGEWAYS (Z = 0.00 m) & MEDIAN
    # -------------------------------------------------------------------------
    # Outbound NE carriageway (3 main motor lanes + outer non-motor/service lane): lx in [-5.40, +8.60]
    clip_extrude(sbox(-5.40, -25.0, 8.60, 230.0), -0.045, 0.0, asphalt)
    # Inbound SW carriageway (3 main motor lanes + outer non-motor/service lane): lx in [-19.80, -7.60]
    clip_extrude(sbox(-19.80, -25.0, -7.60, 250.0), -0.045, 0.0, asphalt)

    # Concrete gutter strips along median & outer curbs
    for gx0, gx1 in ((8.32, 8.60), (-5.40, -5.15), (-7.85, -7.60), (-19.80, -19.52)):
        clip_paint(sbox(gx0, -18.0, gx1, 238.0), 0.0012, gutter_conc)

    # Subtle tire-path dust oxidation bands & non-uniform asphalt repair patches
    for ox0, ox1 in ((1.95, 3.25), (5.55, 8.15), (-19.35, -17.30)):
        clip_paint(sbox(ox0, -10.0, ox1, 220.0), 0.0008, asphalt_dust)
    for _ in range(32):
        py = rng.uniform(0.0, 198.0)
        px = rng.choice((rng.uniform(-4.8, 8.0), rng.uniform(-19.1, -8.1)))
        pw = rng.uniform(0.7, 2.1)
        pl = rng.uniform(2.2, 8.0)
        clip_paint(sbox(px - pw * 0.5, py - pl * 0.5, px + pw * 0.5, py + pl * 0.5), 0.0014, asphalt_patch)

    # Shared `beijing_assets.road.worn_tracks` (oriented along +Y via delta_yaw = +pi/2 -> local_y = -lx)
    road_along_y = root.child((0.0, 0.0, 0.0), math.pi * 0.5)
    worn_tracks(
        road_along_y,
        0.0,
        202.0,
        [-lx for lx in (-3.45, 0.0, 3.45, 6.95, -9.40, -12.90, -16.25)],
        asphalt_wear,
        seed=20302,
    )

    # Shared `beijing_assets.road.crack_seals` & `iron_cover` manholes
    crack_seals(
        root,
        [
            (-2.35, 5.0, -1.85, 24.5),
            (1.55, 9.0, 1.25, 31.0),
            (3.75, 18.2, 7.20, 18.8),
            (-0.75, 36.0, -0.35, 55.0),
            (-10.6, 14.0, -10.1, 34.0),
            (0.95, 192.5, 1.35, 206.0),
            (-2.10, 194.0, -1.75, 208.0),
        ],
        tar_seam,
        seed=20303,
    )
    for mx, my in ((6.85, 15.5), (2.20, 47.0), (-3.10, 82.0), (6.95, 196.5), (-12.5, 29.0), (19.4, 71.5)):
        if in_core(mx, my, 1.0):
            iron_cover(root, mx, my, cast_iron, drain_pit)

    # Layered roadway paint markings (Z = 0.0032 m, zero Z-fighting above tracks/seals)
    for solid_x in (-5.14, 5.26, -7.86, -16.95):
        clip_paint(sbox(solid_x - 0.075, -18.0, solid_x + 0.075, 238.0), 0.0032, paint_white)
    for dash_x in (-1.70, 1.75, -10.90, -13.95):
        yd = -12.0
        while yd < 232.0:
            clip_paint(sbox(dash_x - 0.075, yd, dash_x + 0.075, yd + 4.0), 0.0032, paint_white)
            yd += 10.0

    # Crosswalk & stop line across Huajiadi South St mouth (lx = -20.8, ly in [8.8, 21.7])
    clip_paint(sbox(-23.2, 8.6, -22.75, 15.2), 0.0032, paint_white)
    zy = 9.0
    while zy + 0.45 <= 21.6:
        clip_paint(sbox(-22.1, zy, -20.1, zy + 0.45), 0.0032, paint_white)
        zy += 0.95

    # Note: Real SYQ_01_axis, C03-R, C03-D & C03-F have NO metal guardrail on the outbound roadway;
    # the 3 motor lanes and right outer shoulder are separated solely by the solid white line at lx = +5.26 m.

    # Central raised concrete median planter: lx in [-7.60, -5.40], Z = 0.00 .. 0.38 m
    ym = -16.0
    mi = 0
    while ym < 224.0:
        yn = ym + 1.60
        cm = curb_conc if mi % 2 == 0 else curb_conc_alt
        clip_extrude(sbox(-5.74, ym + 0.006, -5.40, yn - 0.006), -0.01, 0.22, cm)
        clip_extrude(sbox(-5.74, ym + 0.006, -5.45, yn - 0.006), 0.22, 0.38, cm)
        clip_extrude(sbox(-7.60, ym + 0.006, -7.26, yn - 0.006), -0.01, 0.22, cm)
        clip_extrude(sbox(-7.55, ym + 0.006, -7.26, yn - 0.006), 0.22, 0.38, cm)
        ym = yn
        mi += 1
    clip_extrude(sbox(-7.26, -16.0, -5.74, 224.0), -0.01, 0.33, median_soil)
    for k_mesh in range(36):
        ym0 = -12.0 + k_mesh * 6.4
        clip_extrude(sbox(-7.22, ym0, -5.78, ym0 + rng.uniform(3.6, 5.6)), 0.33, 0.342, median_mesh)

    # Roadside Z = 0.15 m curbs & sidewalks (leaving clean openings at Huajiadi South St & SE cross-accesses!)
    se_sidewalk_runs = ((-14.0, 66.0), (77.5, 163.5), (172.5, 206.0))
    nw_sidewalk_runs = ((-14.0, 8.0), (22.5, 173.0), (185.0, 240.0))

    for ya, yb in se_sidewalk_runs:
        ys = ya
        si = 0
        while ys < yb - 0.05:
            yn = min(yb, ys + 1.60)
            cm = curb_conc if si % 2 == 0 else curb_conc_alt
            xh_mid = x_viaduct(0.5 * (ys + yn)) - 2.55
            clip_extrude(sbox(8.60, ys + 0.005, 8.86, yn - 0.005), -0.01, 0.154, cm)
            clip_extrude(sbox(8.865, ys + 0.005, xh_mid + 0.25, yn - 0.005), -0.01, 0.150, sw_pavers[si % 3])
            ys = yn
            si += 1
        clip_extrude(sbox(9.12, ya + 0.4, 9.44, yb - 0.4), 0.148, 0.155, tactile_yellow)

    for ya, yb in nw_sidewalk_runs:
        ys = ya
        si = 0
        while ys < yb - 0.05:
            yn = min(yb, ys + 1.60)
            cm = curb_conc if si % 2 == 0 else curb_conc_alt
            clip_extrude(sbox(-20.06, ys + 0.005, -19.80, yn - 0.005), -0.01, 0.154, cm)
            clip_extrude(sbox(-26.85, ys + 0.005, -20.065, yn - 0.005), -0.01, 0.150, sw_pavers[(si + 1) % 3])
            ys = yn
            si += 1
        clip_extrude(sbox(-21.65, ya + 0.5, -21.33, yb - 0.5), 0.148, 0.155, tactile_yellow)

    # Huajiadi South St NE corner stone bollards along sidewalk apron (C03-R left foreground detail!)
    for bx, by in ((-20.15, 22.8), (-20.15, 24.3), (-20.15, 25.8), (-21.5, 22.7), (-23.2, 22.7), (-24.9, 22.7)):
        root.cylinder((bx, by, 0.14), (bx, by, 0.62), 0.11, bollard_stone, segments=10)

    # Curb storm-drain grates along outbound & inbound gutters
    for dy_s in (4.0, 26.0, 48.0, 90.0, 132.0, 194.0):
        for sx in (8.44, -19.64):
            if in_core(sx, dy_s, 1.0):
                root.box((sx, dy_s, -0.01), (0.30, 0.68, 0.026), drain_pit)
                for k in range(7):
                    root.box((sx, dy_s - 0.24 + k * 0.08, 0.006), (0.26, 0.024, 0.008), cast_iron)

    # -------------------------------------------------------------------------
    # 3. TEMPORARY CONSTRUCTION HOARDINGS WITH JUNCTION OPENINGS & CORNER RETURNS
    # -------------------------------------------------------------------------
    hm = hoarding_palette(ir)

    # Right (SE) viaduct hoarding with clean cross-openings at ly in [66.0, 77.5] & [163.5, 172.5]
    for seg_i, (ya, yb) in enumerate(((-2.0, 66.0), (77.5, 163.5), (172.5, 200.0))):
        pts_r = []
        yh = ya
        while yh < yb - 0.1:
            yn = min(yb, yh + 4.10)
            if in_core(x_viaduct(yn) - 2.55, yn, 0.55):
                if not pts_r:
                    pts_r.append((x_viaduct(yh) - 2.55, yh))
                pts_r.append((x_viaduct(yn) - 2.55, yn))
            yh = yn
        if len(pts_r) >= 2:
            build_hoarding_run(root, hm, pts_r, face_sign=-1.0, start_idx=seg_i * 19, allow_red=True)
    # 90-degree hoarding end returns framing the SE under-viaduct road opening (ly = 66.0 & 77.5)
    for y_ret, f_sgn in ((66.0, 1.0), (77.5, -1.0)):
        xh0 = x_viaduct(y_ret) - 2.55
        build_hoarding_run(root, hm, [(xh0, y_ret), (xh0 + 3.4, y_ret)], face_sign=f_sgn, start_idx=5)

    # Left (NW) hoarding with signature 90-degree corner turn into Huajiadi South St (ly = 23.0) & opening at [173, 185]
    build_hoarding_run(root, hm, [(-20.60, -2.0), (-20.60, 3.8), (-20.60, 7.6), (-28.50, 7.6)], face_sign=1.0, start_idx=0, allow_red=True)
    # Signature Huajiadi South St NE corner hoarding return (C03-R & C03-F anchor2!)
    nw_main_pts = [(-31.80, 23.10), (-26.20, 23.10), (-20.60, 23.10)]
    yh = 23.10
    while yh < 172.9:
        yn = min(173.0, yh + 4.25)
        nw_main_pts.append((-20.60, yn))
        yh = yn
    nw_main_pts.append((-28.20, 173.0))
    build_hoarding_run(root, hm, nw_main_pts, face_sign=1.0, start_idx=4, allow_red=True)

    # Resume NW hoarding past the second opening (ly = 185.0 .. 236.0, all strictly inside wx <= 999.5!)
    nw_far_pts = [(-28.20, 185.2), (-20.60, 185.2)]
    yh = 185.2
    while yh < 235.5:
        yn = min(235.6, yh + 4.20)
        if in_core(-20.60, yn, 0.65):
            nw_far_pts.append((-20.60, yn))
        yh = yn
    if len(nw_far_pts) >= 2:
        build_hoarding_run(root, hm, nw_far_pts, face_sign=1.0, start_idx=44, allow_red=True)

    # -------------------------------------------------------------------------
    # 4. CURVING CAPITAL AIRPORT EXPRESS TWIN-BOX VIADUCT & T-PIERS (ly in [-2.0, 195.8])
    # -------------------------------------------------------------------------
    vm = viaduct_palette(ir)
    core_piers = (14.0, 38.0, 62.0, 86.0, 110.0, 134.0, 158.0, 178.0)
    # Individual simply-supported / continuous spans split by 0.12 m physical transverse expansion joints (横向梁缝)
    joint_cuts = [-2.0, *[p for p in core_piers], 195.8]
    core_spans = []
    for idx_s, (sa, sb) in enumerate(zip(joint_cuts, joint_cuts[1:])):
        ya_s = sa if idx_s == 0 else sa + 0.06
        yb_s = sb if idx_s == len(joint_cuts) - 2 else sb - 0.06
        core_spans.append((ya_s, yb_s))
    build_viaduct_spans_and_piers(root, vm, core_spans, core_piers)
