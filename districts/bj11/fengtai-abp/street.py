"""BJ11 F04 `fengtai-abp` — Relocated visitor parking stalls, recessed campus gate queuing throats & 14 m Waihuan seam.

Key BJ11 Revisions (`docs/parallel/BJ11.md` & `outputs/beijing_local/BJ10/acceptance.md`, checked against `BD_007 F04-MG-F/R` & `BD_004 F04-AB-F/R`):
  1. Preserves exact 1:1 `X = -15000.0, Y = -9861.688` two-way `14.00 m` Waihuan West Rd (`w1193270374`) seam with F03
     `fengke` (`Y_curbs = [-9868.819, -9854.557]`, `4.20 m` North & South granite sidewalks at `Z = 0.15 m`, tactile
     strips, `±4.55 / ±6.55 m` non-motorized lane stripes, and `14 m` tree-pit rhythm).
  2. Relocates all campus forecourt visitor parking stall markings TOGETHER with their parked vehicles (`车位和车辆一起移`)
     onto level continuous paving (`Z = 0.15 m` granite courtyard in NE forecourt of `5区1号` `ABP 总部大厦` for `BJ11_F04_01`;
     `Z = 0.135 m` concrete apron in Zone 7 & Zone 8 forecourts for `BJ11_F04_02`), leaving `>= 2.3–4.2 m` clear pedestrian
     walkway in front of every building plinth, entrance step, column, and recessed glass lobby.
  3. Reconciles campus gate throats, slow-traffic separation & off-street queuing space with `BD_007 F04-MG-F` & `F04-MG-R` (`2019-02`):
       - Widens Zone 7 (`-15096.0`) and Zone 8 (`-15075.0`) campus gate throats (`11.6 m` dual-lane entry/exit width) with
         `6.5 m` recessed queuing space between the outer sidewalk ramp and the center-island red-cornice guard booth,
         yellow-black painted warning curb noses, rubber speed bumps, and white pedestrian/cycle channelizing guardrails.
"""

from __future__ import annotations

import math
from random import Random

import shapely as sh
from shapely.geometry import Point, Polygon

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -15130.5, -9834.6

WAIHUAN_ABP_PTS = (
    (-15562.595, -9613.499),
    (-15369.517, -9723.102),
    (-15232.300, -9803.169),
    (-15176.798, -9826.964),
    (-15103.912, -9841.632),
    (-15090.856, -9844.097),
    (-15041.570, -9853.623),
    (-15000.000, -9861.688),
)
W_WAIHUAN = 14.00

GC_S2_PTS = (
    (-15218.744, -10000.000),
    (-15218.442, -9928.861),
    (-15211.226, -9896.494),
    (-15196.574, -9865.393),
    (-15176.798, -9826.964),
    (-15131.825, -9742.355),
    (-15068.834, -9635.628),
    (-15012.368, -9534.842),
)
W_GC_S2 = 15.00

GC_S3_PTS = (
    (-15467.224, -10000.000),
    (-15464.801, -9912.050),
    (-15453.077, -9879.117),
    (-15440.252, -9855.322),
    (-15369.517, -9723.102),
    (-15250.000, -9510.000),
)
W_GC_S3 = 13.00

# Coordinated Campus Forecourt Visitor Parking Stalls: `(wx, wy, z_ground, yaw_rad)`
# Shared 1:1 between `street.py` (white stall lines) and `env_traffic.py` (parked visitor sedans/SUVs)!
VISITOR_FORECOURT_STALLS = (
    # NE Forecourt in front of `5区1号` (`ABP 总部大厦`, `yaw = -24 deg`), moved 3.5 m SW out of the recessed lobby onto flat Z=0.150 granite (`BJ11_F04_01`)
    (-15155.46, -9805.93, 0.150, math.radians(-24.0)),
    (-15150.16, -9808.29, 0.150, math.radians(-24.0)),
    # Zone 7 North Forecourt (`7区8号`), moved south to Y=-9826.8..-9828.0 on flat Z=0.135 apron (>= 3.6 m clear of south travertine piers!)
    (-15073.50, -9826.80, 0.135, math.radians(-10.98)),
    (-15065.50, -9828.30, 0.135, math.radians(-10.98)),
    # Zone 8 South Forecourt (`8区3号` & `8区6号`), moved north out of north lobby walls onto flat Z=0.135 apron (`BJ11_F04_02`!)
    (-15115.50, -9877.20, 0.135, math.radians(-10.98)),
    (-15044.50, -9885.80, 0.135, math.radians(-10.98)),
)


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def interp_abp_wh_y(wx: float) -> float:
    if wx <= WAIHUAN_ABP_PTS[0][0]:
        return WAIHUAN_ABP_PTS[0][1]
    if wx >= WAIHUAN_ABP_PTS[-1][0]:
        return WAIHUAN_ABP_PTS[-1][1]
    for i in range(len(WAIHUAN_ABP_PTS) - 1):
        x0, y0 = WAIHUAN_ABP_PTS[i]
        x1, y1 = WAIHUAN_ABP_PTS[i + 1]
        if x0 <= wx <= x1:
            t = (wx - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return WAIHUAN_ABP_PTS[-1][1]


def _strip_polygon(
    pts: tuple[tuple[float, float], ...],
    off_left: float,
    off_right: float,
    *,
    clip_x_max: float | None = None,
    clip_y_min: float | None = None,
) -> Polygon:
    work_pts = list(pts)
    if clip_x_max is not None and abs(work_pts[-1][0] - clip_x_max) < 1e-3:
        x0, y0 = work_pts[-2]
        x1, y1 = work_pts[-1]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        work_pts.append((x1 + 15.0 * dx / ln, y1 + 15.0 * dy / ln))
    if clip_y_min is not None and abs(work_pts[0][1] - clip_y_min) < 1e-3:
        x0, y0 = work_pts[0]
        x1, y1 = work_pts[1]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        work_pts.insert(0, (x0 - 15.0 * dx / ln, y0 - 15.0 * dy / ln))

    edge_l, edge_r = [], []
    n = len(work_pts)
    for i, (px, py) in enumerate(work_pts):
        if i == 0:
            dx, dy = work_pts[1][0] - px, work_pts[1][1] - py
        elif i == n - 1:
            dx, dy = px - work_pts[i - 1][0], py - work_pts[i - 1][1]
        else:
            dx, dy = work_pts[i + 1][0] - work_pts[i - 1][0], work_pts[i + 1][1] - work_pts[i - 1][1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        edge_l.append(w2l(px + nx * off_left, py + ny * off_left))
        edge_r.append(w2l(px + nx * off_right, py + ny * off_right))
    poly = Polygon(edge_l + list(reversed(edge_r))).buffer(0)
    xmax_c = (clip_x_max if clip_x_max is not None else -14900.0) - OX
    ymin_c = (clip_y_min if clip_y_min is not None else -10100.0) - OY
    return poly.intersection(sh.box(-16100.0 - OX, ymin_c, xmax_c, -8900.0 - OY))


def polyline_strip(
    scope,
    pts: tuple[tuple[float, float], ...],
    off_left: float,
    off_right: float,
    z0: float,
    z1: float,
    mat: int,
    *,
    clip_x_max: float | None = None,
    clip_y_min: float | None = None,
) -> Polygon:
    poly = _strip_polygon(pts, off_left, off_right, clip_x_max=clip_x_max, clip_y_min=clip_y_min)
    scope.extrude_shapely(poly, z0, z1, mat, top_mat=mat)
    return poly


def _box_poly_w(wx0: float, wx1: float, wy0: float, wy1: float) -> Polygon:
    xa, xb = max(-15999.0, min(wx0, wx1)) - OX, min(-15000.0, max(wx0, wx1)) - OX
    ya, yb = max(-10000.0, min(wy0, wy1)) - OY, min(-9001.0, max(wy0, wy1)) - OY
    return sh.box(xa, ya, xb, yb)


def _rect_bollard(root, dark_stone: int, cap_stone: int, refl_white: int, wx: float, wy: float, yaw: float = -0.20, z_base: float = 0.15) -> None:
    """Dark rectangular granite bollard with chamfered cap & twin white reflector studs (`BD_004 F04-AB-F & F04-AB-R`!)."""
    lx, ly = w2l(wx, wy)
    b = root.child((lx, ly, z_base), yaw)
    b.box((0.0, 0.0, 0.30), (0.23, 0.23, 0.60), dark_stone)
    b.box((0.0, 0.0, 0.615), (0.19, 0.19, 0.03), cap_stone)
    for sz in (0.37, 0.49):
        for sgn in (-1.0, 1.0):
            b.box((sgn * 0.118, 0.045, sz), (0.012, 0.038, 0.038), refl_white)
            b.box((sgn * 0.118, -0.045, sz), (0.012, 0.038, 0.038), refl_white)


def build_street(ir, root) -> None:
    rng = Random(290404)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"ABP_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#53565b", rough=0.83, kind="asphalt")
    asphalt_lane = mat("AsphaltCampus", "#5a5d63", rough=0.84, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#8a463d", rough=0.80, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#44464b", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3d3f44", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#262729", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7c7973", rough=0.85)
    campus_turf = mat("CampusSoilTurf", "#6a6850", rough=0.90)
    sidewalk_paver = mat("SidewalkPaver", "#9a968f", rough=0.76)
    courtyard_paver = mat("CourtyardGranite", "#8c8881", rough=0.75)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    curb_warn_yel = mat("CurbWarnYellow", "#d4a12a", rough=0.62, kind="paint")
    curb_warn_blk = mat("CurbWarnBlack", "#25272b", rough=0.68)
    bollard_dark = mat("BollardDarkGranite", "#313337", rough=0.58, kind="stone")
    bollard_cap = mat("BollardCapGranite", "#484b50", rough=0.52, kind="stone")
    soil_pit = mat("TreePitSoil", "#4b4237", rough=0.92)
    paint_white = mat("PaintWhite", "#e5e2d8", rough=0.58, kind="paint")
    paint_faded = mat("PaintZebraFaded", "#cfccc2", rough=0.64, kind="paint")
    paint_yellow = mat("PaintDividerYellow", "#daa834", rough=0.56, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1d1e20", rough=0.90)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-15999.0, min(wx0, wx1)) - OX
        xb = min(-15000.0, max(wx0, wx1)) - OX
        ya = max(-10000.0, min(wy0, wy1)) - OY
        yb = min(-9001.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    # 1. Subgrade base strictly below road datum (`Z in [-0.36, -0.008]`)
    box_w(-15600.0, -15000.0, -9998.0, -9520.0, -0.36, -0.008, subgrade)

    # 2. Unified 2D Shapely Road Network (`Z = 0.00 m`)
    tile_clip = _box_poly_w(-15999.0, -15000.0, -10000.0, -9001.0)
    apron_clip = _box_poly_w(-15998.5, -15000.35, -9999.5, -9001.5)

    p_waihuan = _strip_polygon(WAIHUAN_ABP_PTS, 0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN, clip_x_max=-15000.0).intersection(tile_clip)
    p_gcs2 = _strip_polygon(GC_S2_PTS, 0.5 * W_GC_S2, -0.5 * W_GC_S2, clip_y_min=-10000.0).intersection(tile_clip)
    p_gcs3 = _strip_polygon(GC_S3_PTS, 0.5 * W_GC_S3, -0.5 * W_GC_S3, clip_y_min=-10000.0).intersection(tile_clip)

    ix_c, iy_c = w2l(-15176.80, -9826.96)
    p_junc = Point(ix_c, iy_c).buffer(22.4, quad_segs=16).intersection(tile_clip)
    ix3_c, iy3_c = w2l(-15369.52, -9723.10)
    p_junc3 = Point(ix3_c, iy3_c).buffer(17.5, quad_segs=12).intersection(tile_clip)

    p_lane1 = _box_poly_w(-15066.0, -15002.0, -9814.0, -9806.0)
    p_lane2 = _box_poly_w(-15064.0, -15056.0, -9846.0, -9735.0)
    # West gate throat stops cleanly at Y=-9816.2 so the NE granite courtyard in front of `5区1号` (`ABP 总部大厦`) is 100% level!
    p_gate_w = Polygon([w2l(-15153.2, -9830.5), w2l(-15145.6, -9832.1), w2l(-15144.2, -9816.2), w2l(-15151.6, -9815.5)])
    # Widened dual-lane campus gate throats with 6.5 m off-street queuing setback (`BD_007 F04-MG-F & F04-MG-R`!)
    p_gate_en = _box_poly_w(-15101.6, -15090.4, -9844.0, -9825.8)
    p_gate_es = _box_poly_w(-15080.6, -15069.4, -9871.5, -9846.0)

    main_road_poly = sh.union_all([p_waihuan, p_gcs2, p_gcs3, p_junc, p_junc3]).intersection(tile_clip)
    campus_road_poly = sh.union_all([p_lane1, p_lane2, p_gate_w, p_gate_en, p_gate_es]).difference(main_road_poly).intersection(tile_clip)
    road_union = sh.union_all([main_road_poly, campus_road_poly]).intersection(tile_clip)

    root.extrude_shapely(main_road_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(campus_road_poly, -0.045, 0.0, asphalt_lane, top_mat=asphalt_lane)

    # 3. Unified `4.20 m` North & South Sidewalks (`matching F03 1:1 across X = -15000.0!`) & Seamless Corner/Forecourt Plazas (`Z = 0.15 m`)
    p_wh_sw_n = _strip_polygon(WAIHUAN_ABP_PTS, 0.5 * W_WAIHUAN + 4.2, 0.5 * W_WAIHUAN, clip_x_max=-15000.0)
    p_wh_sw_s = _strip_polygon(WAIHUAN_ABP_PTS, -0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN - 4.2, clip_x_max=-15000.0)
    p_gc_sw_e = _strip_polygon(GC_S2_PTS, 0.5 * W_GC_S2 + 3.8, 0.5 * W_GC_S2, clip_y_min=-10000.0)
    p_gc_sw_w = _strip_polygon(GC_S2_PTS, -0.5 * W_GC_S2, -0.5 * W_GC_S2 - 3.8, clip_y_min=-10000.0)

    sw_union = sh.union_all([p_wh_sw_n, p_wh_sw_s, p_gc_sw_e, p_gc_sw_w]).difference(road_union.buffer(0.05)).intersection(tile_clip)
    root.extrude_shapely(sw_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    tactile_union = sh.union_all([
        _strip_polygon(WAIHUAN_ABP_PTS, 0.5 * W_WAIHUAN + 2.30, 0.5 * W_WAIHUAN + 1.95, clip_x_max=-15000.0),
        _strip_polygon(WAIHUAN_ABP_PTS, -0.5 * W_WAIHUAN - 1.95, -0.5 * W_WAIHUAN - 2.30, clip_x_max=-15000.0),
    ]).intersection(sw_union.buffer(-0.20))
    root.extrude_shapely(tactile_union, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    # Expand NE granite plaza cleanly across the entire `5区1号` (`ABP 总部大厦`) forecourt so visitor stalls have zero elevation step!
    p_ne_forecourt = Polygon([
        w2l(-15166.0, -9816.5), w2l(-15126.0, -9824.0), w2l(-15122.0, -9786.0), w2l(-15168.0, -9782.0),
    ]).buffer(0)
    plaza_raws = [
        Point(*w2l(-15154.5, -9846.5)).buffer(11.2, quad_segs=16),
        sh.union_all([Point(*w2l(-15158.0, -9812.0)).buffer(13.0, quad_segs=16), Point(*w2l(-15185.0, -9801.0)).buffer(16.0, quad_segs=16), p_ne_forecourt]),
        Point(*w2l(-15206.0, -9834.0)).buffer(15.0, quad_segs=16),
    ]
    plaza_polys = []
    for raw_p in plaza_raws:
        p_plz = raw_p.difference(road_union.buffer(0.06)).difference(sw_union).intersection(tile_clip)
        if not p_plz.is_empty:
            root.extrude_shapely(p_plz, -0.01, 0.15, courtyard_paver, top_mat=courtyard_paver)
            plaza_polys.append(p_plz)

    for gp in (p_gate_w, p_gate_en, p_gate_es):
        lip = gp.intersection(p_wh_sw_n.union(p_wh_sw_s)).intersection(tile_clip)
        if not lip.is_empty:
            root.extrude_shapely(lip, -0.01, 0.018, curb_granite, top_mat=curb_granite)

    # Yellow-and-black painted warning curb noses & across-lane rubber speed bumps at campus gate queuing throats (`BD_007 F04-MG-F/R`!)
    for gx_c, sgn_g in ((-15096.0, 1.0), (-15075.0, -1.0)):
        yc_curb = interp_abp_wh_y(gx_c) + sgn_g * 7.2
        yc_bump = interp_abp_wh_y(gx_c) + sgn_g * 12.6
        for side_g in (-5.75, 5.75):
            for ks_c in range(4):
                cx_k = gx_c + side_g + (ks_c - 1.5) * 0.45 * (-1.0 if side_g > 0 else 1.0)
                lx_k, ly_k = w2l(cx_k, yc_curb)
                root.box((lx_k, ly_k, 0.085), (0.44, 0.24, 0.15), curb_warn_yel if ks_c % 2 == 0 else curb_warn_blk, local_yaw=-0.19)
        for lane_dx in (-2.75, 2.75):
            for kb_s in range(8):
                bx_s = gx_c + lane_dx - 1.6 + kb_s * 0.46
                lx_b, ly_b = w2l(bx_s, yc_bump)
                root.box((lx_b, ly_b, 0.022), (0.44, 0.34, 0.044), curb_warn_yel if kb_s % 2 == 0 else curb_warn_blk)

    # 4. Subtracted Parcel Aprons & Landscaped Campus Setback Strips (`0.0 m2` road overlap, clear of visitor stalls!)
    raw_apron = _box_poly_w(-15550.0, -15000.4, -9995.0, -9540.0)
    clean_apron = raw_apron.difference(sh.union_all([road_union.buffer(0.18), sw_union.buffer(0.04), *plaza_polys])).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.135, apron_conc, top_mat=apron_conc)
    # Narrow perimeter hedge planting strips immediately behind the campus fences (leaving open paved courtyard aisles for visitor parking!)
    green_beds = sh.union_all([
        _box_poly_w(-15126.0, -15004.0, -9839.5, -9831.5),
        _box_poly_w(-15146.0, -15004.0, -9871.5, -9863.5),
        _box_poly_w(-15295.0, -15215.0, -9885.0, -9755.0),
    ]).intersection(clean_apron.buffer(-0.6))
    if not green_beds.is_empty:
        root.extrude_shapely(green_beds, 0.135, 0.152, campus_turf, top_mat=campus_turf)

    # Marked Campus Forecourt Visitor Parking Stalls (`5.20 x 2.50 m` parallel boxes + wheel-stops, moved 1:1 with `VISITOR_FORECOURT_STALLS`!)
    for px_s, py_s, pz_s, pyaw_s in VISITOR_FORECOURT_STALLS:
        st = root.child((*w2l(px_s, py_s), pz_s + 0.003), pyaw_s)
        for dy_s in (-1.24, 1.24):
            st.box((0.0, dy_s, 0.0), (5.25, 0.10, 0.003), paint_white)
        for dx_s in (-2.60, 2.60):
            st.box((dx_s, 0.0, 0.0), (0.10, 2.58, 0.003), paint_white)
        st.box((-2.05, 0.0, 0.045), (0.16, 1.75, 0.09), curb_warn_yel)

    # 5. Symmetrical Granite Tree Pits (`14 m` spacing matching F03!) & Corner + Gate Granite Bollards (`F04-AB-F & F04-AB-R`!)
    east_tree_pits = []
    for wx_tp in range(-15120, -15004, 14):
        xf = float(wx_tp)
        yc = interp_abp_wh_y(xf)
        if not (-15104.5 <= xf <= -15087.5):
            east_tree_pits.append((xf, yc + 8.15))
        if not (-15083.5 <= xf <= -15066.5):
            east_tree_pits.append((xf, yc - 8.15))

    for tx_w, ty_w in (
        (-15135.5, -9828.2), (-15142.0, -9826.9), (-15156.2, -9823.5),
        (-15163.0, -9821.2), (-15142.0, -9841.8), (-15160.5, -9846.0),
        (-15166.0, -9786.0), (-15156.0, -9768.0), (-15182.0, -9792.0), (-15172.0, -9774.0),
        *east_tree_pits,
    ):
        lx_t, ly_t = w2l(tx_w, ty_w)
        p_t = root.child((lx_t, ly_t, 0.15), -0.19)
        p_t.box((0.0, 0.0, 0.012), (1.24, 1.24, 0.024), soil_pit)
        for s in (-1.0, 1.0):
            p_t.box((s * 0.64, 0.0, 0.028), (0.08, 1.32, 0.056), curb_granite)
            p_t.box((0.0, s * 0.64, 0.028), (1.16, 0.08, 0.056), curb_granite)

    for bx_w, by_w in (
        (-15146.4, -9841.0), (-15148.1, -9841.4), (-15149.8, -9841.9), (-15151.5, -9842.9),
        (-15153.2, -9844.2), (-15155.1, -9845.6), (-15157.0, -9847.2), (-15159.0, -9849.0),
    ):
        _rect_bollard(root, bollard_dark, bollard_cap, paint_white, bx_w, by_w, yaw=-0.55)
    for k_n in range(11):
        ang = math.radians(196.0 + k_n * 10.5)
        bx_n = -15169.5 + 11.2 * math.cos(ang)
        by_n = -9802.0 + 11.2 * math.sin(ang)
        _rect_bollard(root, bollard_dark, bollard_cap, paint_white, bx_n, by_n, yaw=ang)
    for k_b in range(9):
        _rect_bollard(root, bollard_dark, bollard_cap, paint_white, -15197.0 - k_b * 1.75, -9830.4 + k_b * 0.50, yaw=0.25)
    for k_nw in range(9):
        _rect_bollard(root, bollard_dark, bollard_cap, paint_white, -15182.8 - k_nw * 1.70, -9808.2 + k_nw * 0.85, yaw=0.45)

    for gx_b, gy_b in (
        (-15154.6, -9820.2), (-15155.8, -9820.0), (-15143.6, -9822.1), (-15142.4, -9822.4),
        (-15103.0, interp_abp_wh_y(-15103.0) + 9.6), (-15104.3, interp_abp_wh_y(-15104.3) + 9.6),
        (-15089.0, interp_abp_wh_y(-15089.0) + 9.6), (-15087.7, interp_abp_wh_y(-15087.7) + 9.6),
        (-15082.0, interp_abp_wh_y(-15082.0) - 9.6), (-15083.3, interp_abp_wh_y(-15083.3) - 9.6),
        (-15068.0, interp_abp_wh_y(-15068.0) - 9.6), (-15066.7, interp_abp_wh_y(-15066.7) - 9.6),
    ):
        _rect_bollard(root, bollard_dark, bollard_cap, paint_white, gx_b, gy_b, yaw=-0.19, z_base=0.14)

    # 6. Brick-Red Non-Motorized Bike Waiting Boxes, Roadside Parallel Parking Bays (`F04-AB-F` & `F04-MG-F/R`!), Crosswalks & Seam Stripes
    wb_yaw = math.radians(90.0 - 280.98)
    road_wb = root.child((*w2l(-15130.5, -9836.28), 0.0), wb_yaw)

    for sy_red in (-5.55, 5.75):
        road_wb.box((1.2, sy_red, 0.0008), (12.8, 2.05, 0.0016), asphalt_bike_red)
        for dw in (-0.42, 0.42):
            road_wb.cylinder((5.2 + dw, sy_red, 0.0018), (5.2 + dw, sy_red, 0.0032), 0.28, paint_white, 10)
        road_wb.box((5.2, sy_red, 0.0026), (0.75, 0.08, 0.0016), paint_white)

    gc_n = root.child((*w2l(-15165.0, -9804.6), 0.0), math.radians(61.8))
    for sy_g in (-5.8, 5.8):
        gc_n.box((6.5, sy_g, 0.0008), (9.5, 2.05, 0.0016), asphalt_bike_red)
    for ks_p in range(4):
        sx_p = 45.5 + ks_p * 7.2
        for sgn_p in (-1.0, 1.0):
            gc_n.box((sx_p, sgn_p * 4.15, 0.0022), (6.4, 0.10, 0.0032), paint_white)
            gc_n.box((sx_p - 3.2, sgn_p * 5.25, 0.0022), (0.10, 2.20, 0.0032), paint_white)

    for sy_yel in (-6.88, 6.88):
        road_wb.box((3.0, sy_yel, 0.0022), (16.0, 0.14, 0.0036), paint_yellow)

    worn_tracks(road_wb, -132.0, 155.0, (-3.4, -1.6, 1.6, 3.4), asphalt_wear, seed=27047)
    crack_seals(
        road_wb,
        ((3.5, -1.2, 17.5, -1.4), (2.0, 2.2, 15.0, 1.9), (-24.0, 1.5, 12.0, 1.3), (-95.0, -2.1, -35.0, -1.8)),
        tar_seam,
        seed=27048,
    )
    for _ in range(22):
        sx = rng.uniform(-125.0, 130.0)
        sy = rng.uniform(-5.2, 5.2)
        if sx > -128.0:
            road_wb.box((sx, sy, 0.0006), (rng.uniform(2.2, 5.5), rng.uniform(0.9, 2.0), 0.0012), asphalt_patch)

    for wx_m, wy_m in ((-15137.4, -9832.8), (-15149.2, -9837.5), (-15192.0, -9816.5), (-15072.0, -9849.5), (-15028.0, -9857.8)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    road_wb.box((7.90, 0.35, 0.0020), (0.44, 12.4, 0.0040), paint_faded)
    road_wb.box((4.40, 0.15, 0.0020), (6.80, 0.22, 0.0040), paint_yellow)
    for kz in range(10):
        zy_off = -5.5 + kz * 1.22
        road_wb.box((14.6, zy_off, 0.0020), (4.80, 0.56, 0.0040), paint_faded)
    for kz in range(10):
        off_w = -5.4 + kz * 1.20
        zx, zy = w2l(-15196.2 - off_w * 0.38, -9817.8 + off_w * 0.92)
        root.box((zx, zy, 0.0020), (4.4, 0.54, 0.0040), paint_faded, local_yaw=0.40)
    for kz in range(10):
        off_n = -5.6 + kz * 1.24
        zx, zy = w2l(-15167.8 + off_n * 0.88, -9809.8 + off_n * 0.46)
        root.box((zx, zy, 0.0020), (0.54, 4.4, 0.0040), paint_faded, local_yaw=0.48)
    for kz in range(10):
        off_s = -5.6 + kz * 1.24
        zx, zy = w2l(-15186.5 + off_s * 0.88, -9845.2 + off_s * 0.46)
        root.box((zx, zy, 0.0020), (0.54, 4.4, 0.0040), paint_faded, local_yaw=0.48)

    east_pts = WAIHUAN_ABP_PTS[4:]
    for iw in range(len(east_pts) - 1):
        x0, y0 = east_pts[iw]
        x1, y1 = east_pts[iw + 1]
        seg_l = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / seg_l, (y1 - y0) / seg_l
        nx_w, ny_w = -uy, ux
        s = 1.5
        while s + 4.2 < seg_l - 0.8:
            xa, ya = w2l(min(-15000.3, x0 + ux * s), y0 + uy * s)
            xb, yb = w2l(min(-15000.3, x0 + ux * (s + 4.2)), y0 + uy * (s + 4.2))
            root.beam((xa, ya, 0.0034), (xb, yb, 0.0034), 0.15, 0.003, paint_yellow)
            for side_s in (-6.55, -4.55, 4.55, 6.55):
                px0 = min(-15000.3, x0 + ux * s + nx_w * side_s)
                px1 = min(-15000.3, x0 + ux * min(seg_l - 0.5, s + 7.5) + nx_w * side_s)
                ea = w2l(px0, y0 + uy * s + ny_w * side_s)
                eb = w2l(px1, y0 + uy * min(seg_l - 0.5, s + 7.5) + ny_w * side_s)
                root.beam((*ea, 0.0032), (*eb, 0.0032), 0.12, 0.003, paint_white)
            s += 9.0

    ave_wnw = root.child((*w2l(-15232.30, -9803.17), 0.0), math.radians(150.5))
    ave_wnw.box((14.0, -5.55, 0.0008), (11.5, 2.05, 0.0016), asphalt_bike_red)
    for k_w in range(22):
        sw_d = -18.0 + k_w * 9.2
        ave_wnw.box((sw_d, 0.0, 0.0020), (4.2, 0.16, 0.0040), paint_yellow)
        for off_l in (-3.45, 3.45):
            ave_wnw.box((sw_d, off_l, 0.0020), (3.6, 0.14, 0.0040), paint_white)
