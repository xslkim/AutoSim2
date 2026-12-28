"""BJ08 F04 `fengtai-abp` — Unified X=-15000 seam cross-section, clean Guangchang S 2nd Rd junction & eastbound corridor.

Key BJ08 Fixes & Enhancements (`docs/parallel/BJ08.md` & `assignment.json`):
  1. Unifies the shared `X = -15000.0, Y = -9861.688` two-way `14.00 m` Waihuan West Rd (`w1193270374`) seam 1:1 with
     F03 `fengke`:
       - Extends `WAIHUAN_ABP_PTS` 15 m east of `X = -15000.0` along exact `100.98 deg` bearing (`(-14897.110, -9881.650)`)
         before offsetting & clipping to `X <= -15000.0` so `Y_curbs = [-9868.819, -9854.557]`, `4.20 m` North & South
         granite sidewalks (`Z = 0.15 m`), yellow tactile strips (`±[8.95, 9.30] m`), yellow dashed centerline, and
         `±4.55 / ±6.55 m` white non-motorized lane edge lines match F03 `fengke` to < 1 mm!
  2. Fixes the BJ07 crosswalk curb-block artifact (`bj07-final/fengtai-abp/Main.png` & `Offset.png`): removes the two
     `0.13 m` granite blocks that intruded onto the foreground east zebra crosswalk, placing flush `Z = 0.018 m`
     dropped-curb lips strictly outside `road_union`!
  3. Adds a south-side ABP campus entrance driveway throat (`X = -15075`) & north-side east campus gate throat (`X = -15096`)
     along `X in [-15145, -15000]` for diagnostic camera `Route_01` (`[-15145, -9835, 101 deg]`).
"""

from __future__ import annotations

import math
from random import Random

import shapely as sh
from shapely.geometry import Point, Polygon

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -15130.5, -9834.6

# Waihuan West Rd (`w1193270374`) exact OSM polyline from NW ABP edge to X = -15000.000 East seam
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


def build_street(ir, root) -> None:
    rng = Random(280404)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"ABP_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#53565b", rough=0.83, kind="asphalt")
    asphalt_lane = mat("AsphaltCampus", "#5a5d63", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#44464b", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3d3f44", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#262729", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7c7973", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#96928b", rough=0.78)
    courtyard_paver = mat("CourtyardGranite", "#89857e", rough=0.76)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    soil_pit = mat("TreePitSoil", "#4b4237", rough=0.92)
    bollard_stone = mat("BollardStone", "#9e9b94", rough=0.72, kind="stone")
    paint_white = mat("PaintWhite", "#e3e0d6", rough=0.60, kind="paint")
    paint_faded = mat("PaintZebraFaded", "#cbc8bf", rough=0.66, kind="paint")
    paint_yellow = mat("PaintDividerYellow", "#d8a636", rough=0.58, kind="paint")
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

    # Internal ABP Campus Drives + Symmetrical North & South Campus Entrance Throats along `Route_01` (`X = -15150 .. -15000`)!
    p_lane1 = _box_poly_w(-15066.0, -15002.0, -9816.0, -9808.0)
    p_lane2 = _box_poly_w(-15064.0, -15056.0, -9846.0, -9735.0)
    p_gate_w = Polygon([w2l(-15153.2, -9830.5), w2l(-15145.6, -9832.1), w2l(-15142.2, -9814.0), w2l(-15149.8, -9812.5)])
    p_gate_en = _box_poly_w(-15100.5, -15091.5, -9844.0, -9824.0)
    p_gate_es = _box_poly_w(-15079.5, -15070.5, -9870.0, -9846.0)

    main_road_poly = sh.union_all([p_waihuan, p_gcs2, p_gcs3, p_junc, p_junc3]).intersection(tile_clip)
    campus_road_poly = sh.union_all([p_lane1, p_lane2, p_gate_w, p_gate_en, p_gate_es]).difference(main_road_poly).intersection(tile_clip)
    road_union = sh.union_all([main_road_poly, campus_road_poly]).intersection(tile_clip)

    root.extrude_shapely(main_road_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(campus_road_poly, -0.045, 0.0, asphalt_lane, top_mat=asphalt_lane)

    # 3. Unified `4.20 m` North & South Sidewalks (`matching F03 1:1 across X = -15000.0!`) & Corner Plazas (`Z = 0.15 m`)
    p_wh_sw_n = _strip_polygon(WAIHUAN_ABP_PTS, 0.5 * W_WAIHUAN + 4.2, 0.5 * W_WAIHUAN, clip_x_max=-15000.0)
    p_wh_sw_s = _strip_polygon(WAIHUAN_ABP_PTS, -0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN - 4.2, clip_x_max=-15000.0)
    p_gc_sw_e = _strip_polygon(GC_S2_PTS, 0.5 * W_GC_S2 + 3.8, 0.5 * W_GC_S2, clip_y_min=-10000.0)
    p_gc_sw_w = _strip_polygon(GC_S2_PTS, -0.5 * W_GC_S2, -0.5 * W_GC_S2 - 3.8, clip_y_min=-10000.0)

    sw_union = sh.union_all([p_wh_sw_n, p_wh_sw_s, p_gc_sw_e, p_gc_sw_w]).difference(road_union.buffer(0.05)).intersection(tile_clip)
    root.extrude_shapely(sw_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    # Yellow tactile paving (`± [8.95, 9.30] m` from Waihuan centerline — 100% aligned with F03 across X = -15000.0!)
    tactile_union = sh.union_all([
        _strip_polygon(WAIHUAN_ABP_PTS, 0.5 * W_WAIHUAN + 2.30, 0.5 * W_WAIHUAN + 1.95, clip_x_max=-15000.0),
        _strip_polygon(WAIHUAN_ABP_PTS, -0.5 * W_WAIHUAN - 1.95, -0.5 * W_WAIHUAN - 2.30, clip_x_max=-15000.0),
    ]).intersection(sw_union.buffer(-0.20))
    root.extrude_shapely(tactile_union, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    plaza_polys = []
    for cx_w, cy_w, rad_c in (
        (-15154.5, -9846.5, 8.5),
        (-15157.5, -9814.0, 9.2),
        (-15187.0, -9802.5, 13.5),
        (-15206.0, -9834.0, 14.0),
    ):
        px_l, py_l = w2l(cx_w, cy_w)
        p_plz = Point(px_l, py_l).buffer(rad_c, quad_segs=14).difference(road_union.buffer(0.06)).difference(sw_union).intersection(tile_clip)
        root.extrude_shapely(p_plz, -0.01, 0.15, courtyard_paver, top_mat=courtyard_paver)
        plaza_polys.append(p_plz)

    # Flush dropped-curb driveway transition lips (`Z = 0.018 m` ONLY across gate throats — ZERO raised blocks on crosswalk!)
    for gp in (p_gate_w, p_gate_en, p_gate_es):
        lip = gp.intersection(p_wh_sw_n.union(p_wh_sw_s)).intersection(tile_clip)
        if not lip.is_empty:
            root.extrude_shapely(lip, -0.01, 0.018, curb_granite, top_mat=curb_granite)

    # 4. Subtracted Parcel Aprons (`ABP_S_LotApron`, `0.0 m2` road overlap!)
    raw_apron = _box_poly_w(-15550.0, -15000.4, -9995.0, -9540.0)
    clean_apron = raw_apron.difference(sh.union_all([road_union.buffer(0.18), sw_union.buffer(0.04), *plaza_polys])).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.135, apron_conc, top_mat=apron_conc)

    # 5. Symmetrical Granite Tree Pits (`±8.15 m` at `14 m` spacing matching F03 across X=-15000!) & Corner Stone Bollards
    east_tree_pits = []
    for wx_tp in range(-15120, -15004, 14):
        xf = float(wx_tp)
        yc = interp_abp_wh_y(xf)
        if not (-15103.0 <= xf <= -15089.0):
            east_tree_pits.append((xf, yc + 8.15))
        if not (-15082.0 <= xf <= -15068.0):
            east_tree_pits.append((xf, yc - 8.15))

    for tx_w, ty_w in (
        (-15135.5, -9828.2), (-15142.0, -9826.9), (-15156.2, -9823.5),
        (-15163.0, -9821.2), (-15142.0, -9841.8), (-15160.5, -9846.0),
        *east_tree_pits,
    ):
        lx_t, ly_t = w2l(tx_w, ty_w)
        p_t = root.child((lx_t, ly_t, 0.15), -0.19)
        p_t.box((0.0, 0.0, 0.012), (1.24, 1.24, 0.024), soil_pit)
        for s in (-1.0, 1.0):
            p_t.box((s * 0.64, 0.0, 0.028), (0.08, 1.32, 0.056), curb_granite)
            p_t.box((0.0, s * 0.64, 0.028), (1.16, 0.08, 0.056), curb_granite)

    for bx_w, by_w in ((-15150.2, -9842.0), (-15151.6, -9843.0), (-15153.2, -9844.1), (-15155.0, -9845.2)):
        lx_b, ly_b = w2l(bx_w, by_w)
        root.cylinder((lx_b, ly_b, 0.15), (lx_b, ly_b, 0.72), 0.16, bollard_stone, segments=12)
    for k_b in range(7):
        lx_w, ly_w = w2l(-15198.0 - k_b * 1.9, -9830.5 + k_b * 0.5)
        root.cylinder((lx_w, ly_w, 0.15), (lx_w, ly_w, 0.58), 0.15, bollard_stone, segments=10)
    for k_n in range(6):
        lx_n, ly_n = w2l(-15181.0 - k_n * 1.8, -9809.5 + k_n * 0.85)
        root.cylinder((lx_n, ly_n, 0.15), (lx_n, ly_n, 0.56), 0.14, curb_granite, segments=10)

    # 6. Ground-Level (`Z = 0.00 m`) Road Wear, Manholes, Clean 4-Arm Zebra Crosswalks & Unified Seam Lane Stripes!
    wb_yaw = math.radians(90.0 - 280.98)
    road_wb = root.child((*w2l(-15130.5, -9836.28), 0.0), wb_yaw)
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

    # Clean, unobstructed East, West, North & South zebra crosswalks + stop lines at Guangchang S 2nd Rd!
    road_wb.box((7.90, 0.35, 0.0020), (0.44, 12.4, 0.0040), paint_faded)
    road_wb.box((4.40, 0.15, 0.0020), (6.80, 0.22, 0.0040), paint_faded)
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

    # Exact `±4.55 / ±6.55 m` white non-motorized edge lines & yellow dashed centerline along `X = -15135 -> -15000`
    # matching F03 `fengke` 1:1 across the `X = -15000.0` seam (`Route_01` eastbound vista!)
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
    for k_w in range(22):
        sw_d = -18.0 + k_w * 9.2
        ave_wnw.box((sw_d, 0.0, 0.0020), (4.2, 0.16, 0.0040), paint_yellow)
        for off_l in (-3.45, 3.45):
            ave_wnw.box((sw_d, off_l, 0.0020), (3.6, 0.14, 0.0040), paint_white)
